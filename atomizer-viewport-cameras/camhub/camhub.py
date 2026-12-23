#!/usr/bin/env python3
"""camhub: one program that owns a Pi's cameras and feeds its screen, YouTube and local vision code at the same time.

Each camera runs once, in one picamera2 instance with two outputs from the ISP:
- lores, the size of its tile on the screen: the full-screen live view (Qt, straight to the display through DRM/KMS
  when run by kiosk.sh's service, or in a desktop window).
- main, the full field of view at full size (HQ 2028 x 1520, Module 3 2304 x 1296): shared with any program on the Pi
  through frameshare.py, copied only while someone reads it. Vision code reads the newest frame from there, and so
  does each YouTube stream.
The YouTube streams (ytstream.py: face blurring, timestamp, ffmpeg, the lab's streaming Lambda) run in a child
process that this program starts and restarts, a thread per stream. It reads frames like any other program, so a stream, the network or
YouTube failing can never stop the cameras or the screen.

Settings (cameras, screen, streams) are in a TOML file; see front.toml. On the Pi, kiosk.sh runs this as a system
service. By hand, with the service stopped:
    python3 camhub.py --settings front.toml
    QT_QPA_PLATFORM=offscreen python3 camhub.py --settings front.toml --fake --screenshot shot.png   # no camera
"""
import argparse
import os
import signal
import subprocess
import sys
import threading
import time

try:
    import tomllib
except ImportError:  # Python < 3.11
    import tomli as tomllib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import frameshare  # noqa: E402

STALE_S = 3.0  # a tile says "no frames" once its camera has been silent this long
RESTART_S = 30.0  # a camera that failed or has been silent this long makes the program exit, so systemd restarts it
BOOT_S = 120.0  # this soon after boot, a camera that fails to start makes the program exit at once (see main)


def log(msg):
    print(msg, flush=True)


# ---------------------------------------------------------------- settings
def load_settings(path):
    with open(path, "rb") as f:
        s = tomllib.load(f)
    screen = {"rotate": 0, "labels": True, "cpus": [], **s.get("screen", {})}
    if screen["rotate"] not in (0, 90, 180, 270):
        raise SystemExit(f"screen.rotate {screen['rotate']!r}: use 0, 90, 180 or 270")
    cams = []
    for i, c in enumerate(s.get("camera", [])):
        c = {"name": f"cam{i}", "sensor": None, "label": None, "fps": 30.0, "mode": None, "rot180": False,
             "controls": {}, **c}
        if not c["name"].replace("-", "").replace("_", "").isalnum():
            raise SystemExit(f"camera name {c['name']!r}: letters, digits, - and _ only")
        cams.append(c)
    if not cams:
        raise SystemExit("no [[camera]] in the settings")
    yt = {"lambda_url": "", "privacy": "unlisted", "stream": [], **s.get("youtube", {})}
    if not yt["lambda_url"]:  # kept out of the settings, readable by the service only (kiosk.sh: LoadCredential)
        for f in (yt.get("lambda_url_file"), os.path.join(os.environ.get("CREDENTIALS_DIRECTORY", "/nonexistent"),
                                                          "lambda-url")):
            if f and os.path.isfile(f):
                with open(f) as fh:
                    yt["lambda_url"] = fh.read().strip()
                break
    names = {c["name"] for c in cams}
    for st in yt["stream"]:
        if st.get("camera") not in names:
            raise SystemExit(f"youtube stream {st.get('title')!r}: camera {st.get('camera')!r} isn't a [[camera]]")
        if "atomizer" in (st.get("title", "") + st.get("cam_name", "")).lower():
            raise SystemExit("never put 'atomizer' in a stream's name: the room camera's 'end' would end it")
    return {"screen": screen, "camera": cams, "youtube": yt, "path": os.path.abspath(path)}


# ---------------------------------------------------------------- layout and sensor modes (as viewer.py)
def tiles(width, height, n):
    """Split a width x height canvas into n equal tiles: columns if landscape, rows if portrait."""
    if width >= height:
        w = width // n
        return [(i * w, 0, w, height) for i in range(n)]
    h = height // n
    return [(0, i * h, width, h) for i in range(n)]


def fit(aspect, box_w, box_h):
    """Largest even-sized w x h with the given aspect ratio that fits in the box."""
    w, h = box_w, round(box_w / aspect)
    if h > box_h:
        w, h = round(box_h * aspect), box_h
    return max(2, w // 2 * 2), max(2, h // 2 * 2)


def pick_mode(modes, pixel_array, fps, want=None):
    """The sensor mode: the one named in the settings ("2028:1520"), else the whole field of view at fps or more,
    with as many pixels as possible (HQ 2028 x 1520, Module 3 2304 x 1296)."""
    if want:
        w, h = (int(v) for v in str(want).split(":"))
        named = [m for m in modes if tuple(m["size"]) == (w, h)]
        if named:
            return max(named, key=lambda m: m["bit_depth"])
        log(f"no sensor mode {want}; picking one")
    W, H = pixel_array
    full = [m for m in modes if m["crop_limits"][2] >= 0.98 * W and m["crop_limits"][3] >= 0.98 * H]
    fast = [m for m in full if m["fps"] >= fps - 0.5]
    if fast:
        return max(fast, key=lambda m: m["size"][0] * m["size"][1])
    if full:
        return max(full, key=lambda m: m["fps"])
    return max(modes, key=lambda m: m["size"][0] * m["size"][1])


def pixel_array_size(props):
    """The active pixels' width and height: PixelArraySize before libcamera 0.8, PixelArrayActiveAreas from it."""
    return tuple(props.get("PixelArraySize") or props["PixelArrayActiveAreas"][0][-2:])


# ---------------------------------------------------------------- cameras
class Camera:
    """One camera: its newest small frame for the screen, and its full-size frames shared through frameshare."""

    def __init__(self, cfg, label=None):
        self.name, self.label = cfg["name"], label or cfg.get("label") or cfg.get("sensor") or cfg["name"]
        self.frame, self.t_last, self.count, self.error = None, None, 0, None
        self.retry = True  # False for a camera that isn't there at all: restarting won't find it
        self.pub = None

    def put(self, frame):
        self.frame, self.t_last = frame, time.monotonic()
        self.count += 1

    def stop(self):
        if self.pub:
            self.pub.close()


class PiCamera(Camera):
    def __init__(self, cfg, info, box):
        from libcamera import Transform
        from picamera2 import MappedArray, Picamera2
        super().__init__(cfg, cfg.get("label") or info["Model"])
        self.MappedArray = MappedArray
        self.cam = Picamera2(info["Num"])
        fps = float(cfg["fps"])
        mode = pick_mode(self.cam.sensor_modes, pixel_array_size(self.cam.camera_properties), fps, cfg["mode"])
        mw, mh = mode["size"][0] // 2 * 2, mode["size"][1] // 2 * 2
        aspect = mw / mh
        w = max(32, fit(aspect, *box)[0] // 32 * 32)  # a width the ISP needn't pad, so the aspect stays exact
        lores = (w, round(w / aspect) // 2 * 2)
        rot = int(bool(cfg["rot180"]))
        config = self.cam.create_video_configuration(
            main={"size": (mw, mh), "format": "YUV420"},
            lores={"size": lores, "format": "XRGB8888"},
            sensor={"output_size": mode["size"], "bit_depth": mode["bit_depth"]},
            controls={"FrameRate": fps, **cfg["controls"]},
            transform=Transform(hflip=rot, vflip=rot),
            buffer_count=4)
        self.cam.configure(config)
        main = self.cam.camera_config["main"]
        self.w, self.h = main["size"]
        self.stride = main["stride"]
        self.pub = frameshare.Publisher(self.name, self.w, self.h)
        self.cam.post_callback = self.on_request
        self.cam.start()
        log(f"camera {info['Num']} {info['Model']} as '{self.name}': sensor mode {mode['size'][0]}x{mode['size'][1]} "
            f"({mode['fps']:.0f} fps max); screen {lores[0]}x{lores[1]}; shared full size {self.w}x{self.h}; "
            f"{fps:g} fps{', turned 180' if rot else ''}")

    def on_request(self, request):
        try:
            self.put(request.make_array("lores"))
            if self.pub.wanted():
                w, h, s = self.w, self.h, self.stride
                with self.MappedArray(request, "main", reshape=False, write=False) as m:
                    flat = np.asarray(m.array).reshape(-1)  # I420: Y with row stride s, then U and V with s / 2
                    cs, ch = s // 2, h // 2
                    y = flat[:h * s].reshape(h, s)[:, :w]
                    u = flat[h * s:h * s + ch * cs].reshape(ch, cs)[:, :w // 2]
                    v = flat[h * s + ch * cs:h * s + 2 * ch * cs].reshape(ch, cs)[:, :w // 2]
                    self.pub.publish_i420(y, u, v)
                    del flat, y, u, v  # no views of the camera's buffer may outlive the mapping
        except Exception as e:  # never let one bad frame stop the camera
            self.error = f"frame failed: {e}"
            log(f"{self.name}: {self.error}")

    def stop(self):
        try:
            self.cam.stop()
        finally:
            self.cam.close()
            super().stop()


class FakeCamera(Camera):
    """Moving color bars at a camera's aspect ratio, from a thread, like a real camera's callback (testing)."""

    def __init__(self, cfg, n, box):
        super().__init__(cfg, cfg.get("label") or f"fake {cfg['name']}")
        aspect = (4 / 3, 16 / 9)[n % 2]
        self.w, self.h = (2028, 1520) if n % 2 == 0 else (2304, 1296)
        self.sw, self.sh = fit(aspect, *box)
        self.fps, self.running = float(cfg["fps"]), True
        self.pub = frameshare.Publisher(self.name, self.w, self.h)
        threading.Thread(target=self.run, daemon=True).start()

    def run(self):
        bars = np.array([[255, 255, 255], [0, 255, 255], [255, 255, 0], [0, 255, 0],
                         [255, 0, 255], [0, 0, 255], [255, 0, 0], [0, 0, 0]], np.uint8)  # B, G, R
        x = np.arange(self.sw)
        yuv_y = np.zeros((self.h, self.w), np.uint8)
        uv = np.full((self.h // 2, self.w // 2), 128, np.uint8)
        while self.running:
            shift = self.count * 4
            img = np.zeros((self.sh, self.sw, 4), np.uint8)
            img[:, :, :3] = bars[((x + shift) * 8 // self.sw) % 8][None, :, :]
            img[self.sh // 3:self.sh // 3 + 8, :, :3] = 128
            self.put(img)
            if self.pub.wanted():
                yuv_y[:] = (np.arange(self.w)[None, :] + shift) % 256
                self.pub.publish_i420(yuv_y, uv, uv)
            time.sleep(1 / self.fps)

    def stop(self):
        self.running = False
        time.sleep(2 / self.fps)
        super().stop()


def resolve_cameras(cams, infos):
    """Match each [[camera]]'s sensor (a model name or a camera number) to libcamera's list, in settings order."""
    out, taken = [], set()
    for c in cams:
        spec = str(c["sensor"]) if c["sensor"] is not None else None
        found = [i for i in infos if i["Num"] not in taken and (
            spec is None or (spec.isdigit() and i["Num"] == int(spec)) or
            (not spec.isdigit() and spec.lower() in i["Model"].lower()))]
        if found:
            taken.add(found[0]["Num"])
        out.append(found[0] if found else None)
    return out


# ---------------------------------------------------------------- YouTube streams: child processes
class Child:
    """The stream worker (ytstream.py, a thread per stream): started, and restarted with a growing delay if it exits."""

    def __init__(self, settings, cameras):
        self.name = "streams " + ", ".join(cameras)
        venv = os.path.join(HERE, "venv", "bin", "python")
        py = venv if os.path.exists(venv) else sys.executable
        self.cmd = [py, "-u", os.path.join(HERE, "ytstream.py"), "--settings", settings["path"]]
        for c in cameras:
            self.cmd += ["--camera", c]
        self.proc, self.next_start, self.delay, self.started = None, 0.0, 10.0, 0.0
        self.restarts = 0

    def poll(self):
        now = time.monotonic()
        if self.proc is not None:
            code = self.proc.poll()
            if code is None:
                return
            ran = now - self.started
            self.delay = 10.0 if ran > 600 else min(300.0, self.delay * 2)
            log(f"stream '{self.name}' exited with code {code} after {ran:.0f} s; starting it again in "
                f"{self.delay:.0f} s")
            self.proc, self.next_start = None, now + self.delay
            self.restarts += 1
        if now >= self.next_start:
            try:
                self.proc = subprocess.Popen(self.cmd, stdin=subprocess.DEVNULL)
                self.started = now
            except OSError as e:
                log(f"stream '{self.name}' failed to start: {e}")
                self.next_start = now + 60

    def stop(self):
        if self.proc is not None and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()


# ---------------------------------------------------------------- the numbers logged once a minute
class Stats:
    def __init__(self):
        self.cpu = self.read_cpu()

    @staticmethod
    def read_cpu():
        with open("/proc/stat") as f:
            v = [int(x) for x in f.readline().split()[1:]]
        idle = v[3] + v[4]
        return sum(v), idle

    def cpu_percent(self):
        total, idle = self.read_cpu()
        dt, di = total - self.cpu[0], idle - self.cpu[1]
        self.cpu = (total, idle)
        return 100.0 * (dt - di) / dt if dt else 0.0

    @staticmethod
    def mem_available_mb():
        with open("/proc/meminfo") as f:
            d = dict(line.split(":", 1) for line in f)
        return int(d["MemAvailable"].split()[0]) / 1024

    @staticmethod
    def temp_c():
        try:
            with open("/sys/class/thermal/thermal_zone0/temp") as f:
                return int(f.read()) / 1000
        except OSError:
            return float("nan")

    @staticmethod
    def pss_mb(pid):
        """Proportional set size of a process and all its descendants, in MB."""
        total = 0
        try:
            with open(f"/proc/{pid}/smaps_rollup") as f:
                total += sum(int(line.split()[1]) for line in f if line.startswith("Pss:"))
            with open(f"/proc/{pid}/task/{pid}/children") as f:
                kids = [int(k) for k in f.read().split()]
        except (OSError, ValueError):
            return 0.0
        return total / 1024 + sum(Stats.pss_mb(k) for k in kids)

    @staticmethod
    def throttled():
        try:
            r = subprocess.run(["vcgencmd", "get_throttled"], capture_output=True, text=True, timeout=5)
            return r.stdout.strip().split("=")[-1] or "?"
        except (OSError, subprocess.TimeoutExpired):
            return "?"


# ---------------------------------------------------------------- Qt
def load_qt():
    try:
        from PyQt5 import QtCore, QtGui, QtWidgets
    except ImportError:
        from PyQt6 import QtCore, QtGui, QtWidgets
    return QtCore, QtGui, QtWidgets


def flags(*values):
    """OR Qt flags of different types: PyQt5's are ints, PyQt6's are enums with .value."""
    out = 0
    for v in values:
        out |= int(getattr(v, "value", v))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--settings", required=True, help="TOML settings file (see front.toml)")
    p.add_argument("--fake", action="store_true", help="synthetic cameras instead of real ones (testing)")
    p.add_argument("--no-streams", action="store_true", help="don't start the YouTube streams")
    p.add_argument("--size", help="window size WxH instead of full screen (testing)")
    p.add_argument("--screenshot", metavar="PNG", help="save the window after --run-s seconds and quit (testing)")
    p.add_argument("--run-s", type=float, default=3.0)
    args = p.parse_args(argv)
    settings = load_settings(args.settings)
    screen = settings["screen"]
    if screen["cpus"]:  # keep the cameras and the screen on their own cores, away from the face detectors
        os.sched_setaffinity(0, set(screen["cpus"]))
    xdg = os.environ.get("XDG_RUNTIME_DIR")
    if xdg and not os.path.isdir(xdg):  # the service's runtime folder is shared (0755); Qt wants its own (0700)
        os.makedirs(xdg, mode=0o700, exist_ok=True)

    QtCore, QtGui, QtWidgets = load_qt()
    app = QtWidgets.QApplication(sys.argv[:1])
    Qt = QtCore.Qt
    if args.size:
        sw, sh = (int(v) for v in args.size.lower().split("x"))
    else:
        geo = app.primaryScreen().geometry()
        sw, sh = geo.width(), geo.height()
    rotate = screen["rotate"]
    lw, lh = (sh, sw) if rotate in (90, 270) else (sw, sh)  # the canvas before rotating onto the screen
    log(f"screen {sw}x{sh} through Qt's {app.platformName()} platform; frames shared in {frameshare.DIR}")

    cams_cfg = settings["camera"]
    boxes = tiles(lw, lh, len(cams_cfg))
    cameras = []
    if args.fake:
        cameras = [FakeCamera(c, n, boxes[n][2:]) for n, c in enumerate(cams_cfg)]
    else:
        from picamera2 import Picamera2
        infos = Picamera2.global_camera_info()
        log("cameras found: " + (", ".join(f"{i['Num']} {i['Model']}" for i in infos) or "none"))
        for n, (c, info) in enumerate(zip(cams_cfg, resolve_cameras(cams_cfg, infos))):
            if info is None:
                cam = Camera(c)
                cam.error, cam.retry = f"no camera '{c['sensor']}' found", False
            else:
                try:
                    cam = PiCamera(c, info, boxes[n][2:])
                except Exception as e:  # show it on the screen, keep the other camera going
                    cam = Camera(c, c.get("label") or info["Model"])
                    cam.error = f"camera {info['Num']} failed: {e}"
            if cam.error:
                log(cam.error)
            cameras.append(cam)

    # Right after boot, the Pi 5's camera receiver sometimes refuses a camera's first start ("rp1-cfe: Failed to start
    # media pipeline: -32", on the front Pi at 3 of 5 boots on 23 December), and every retry in the same process fails
    # too, while a new process a few seconds later starts it. So exit now: systemd starts camhub again in 5 s.
    failed = [c for c in cameras if c.error and c.retry]
    uptime = time.clock_gettime(time.CLOCK_BOOTTIME)
    if failed and uptime < BOOT_S and not args.fake:
        log(f"{failed[0].label}: {failed[0].error}, {uptime:.0f} s after boot; exiting so that it starts again")
        for c in cameras:
            try:
                c.stop()
            except Exception as e:
                log(f"{c.label}: {e}")
        return 1

    children = []
    if not args.no_streams and settings["youtube"]["stream"]:
        if settings["youtube"]["lambda_url"]:
            live = [st["camera"] for st in settings["youtube"]["stream"]
                    if any(c.name == st["camera"] and c.pub for c in cameras)]
            children = [Child(settings, live)] if live else []
        else:
            log("youtube.lambda_url isn't set: no streams")

    class View(QtWidgets.QWidget):
        def paintEvent(self, event):
            p = QtGui.QPainter(self)
            p.fillRect(self.rect(), Qt.GlobalColor.black)
            p.setRenderHint(QtGui.QPainter.RenderHint.SmoothPixmapTransform)
            cw, ch = (self.height(), self.width()) if rotate in (90, 270) else (self.width(), self.height())
            if rotate:  # turn the canvas (lw x lh) clockwise onto the widget
                p.translate(*{90: (self.width(), 0), 180: (self.width(), self.height()),
                              270: (0, self.height())}[rotate])
                p.rotate(rotate)
            font = p.font()
            font.setPixelSize(max(12, min(cw, ch) // 24))
            p.setFont(font)
            now = time.monotonic()
            for cam, (x, y, w, h) in zip(cameras, tiles(cw, ch, len(cameras))):
                frame, msg = cam.frame, cam.error
                if frame is not None:
                    fh, fw = frame.shape[:2]
                    img = QtGui.QImage(frame.data, fw, fh, frame.strides[0], QtGui.QImage.Format.Format_RGB32)
                    dw, dh = fit(fw / fh, w, h)
                    p.drawImage(QtCore.QRectF(x + (w - dw) / 2, y + (h - dh) / 2, dw, dh), img)
                if not msg and (cam.t_last is None or now - cam.t_last > STALE_S):
                    msg = "waiting for the camera" if cam.t_last is None else \
                        f"no frames for {now - cam.t_last:.0f} s"
                if screen["labels"]:
                    self.caption(p, x + 6, y + 6, cam.label)
                if msg:
                    p.setPen(QtGui.QColor(255, 80, 80))
                    p.drawText(QtCore.QRectF(x, y, w, h), flags(Qt.AlignmentFlag.AlignCenter, Qt.TextFlag.TextWordWrap),
                               msg)
            p.end()

        def caption(self, p, x, y, text):
            r = p.fontMetrics().boundingRect(text)
            p.fillRect(QtCore.QRectF(x, y, r.width() + 10, r.height() + 6), QtGui.QColor(0, 0, 0, 160))
            p.setPen(QtGui.QColor(255, 255, 255))
            p.drawText(QtCore.QRectF(x + 5, y + 3, r.width() + 2, r.height()), flags(Qt.AlignmentFlag.AlignLeft), text)

    view = View()
    view.setWindowTitle("camhub")
    view.setCursor(Qt.CursorShape.BlankCursor)
    seen = [None] * len(cameras)
    shown = [0] * len(cameras)  # frames put on the screen, per camera
    t_start = time.monotonic()

    def tick():  # repaint when any camera has a new frame, and at least once a second for the "no frames" note
        now = time.monotonic()
        counts = [c.count for c in cameras]
        if counts != seen or int(now) != tick.second:
            for i, (a, b) in enumerate(zip(counts, seen)):
                shown[i] += a != b
            seen[:] = counts
            tick.second = int(now)
            view.update()
        for c in cameras:  # a camera that failed or stalled: exit, and systemd starts the program again
            silent = now - (c.t_last or t_start)
            if c.retry and silent > RESTART_S:
                log(f"{c.label}: {c.error or 'no frames'} for {silent:.0f} s; exiting so that it restarts")
                app.exit(1)
                return
        for ch in children:
            ch.poll()
    tick.second = 0
    fps_max = max(float(c["fps"]) for c in cams_cfg)
    timer = QtCore.QTimer()
    timer.timeout.connect(tick)
    timer.start(max(5, int(1000 / fps_max / 2)))

    stats = Stats()
    last = {"t": time.monotonic(), "counts": [0] * len(cameras), "shown": [0] * len(cameras),
            "pub": [0] * len(cameras)}

    def log_stats():  # once a minute in the journal
        t = time.monotonic()
        dt = t - last["t"]
        cam_fps = [(c.count - n) / dt for c, n in zip(cameras, last["counts"])]
        scr_fps = [(s - n) / dt for s, n in zip(shown, last["shown"])]
        pubs = [c.pub.published if c.pub else 0 for c in cameras]
        pub_fps = [(p - n) / dt for p, n in zip(pubs, last["pub"])]
        parts = [f"{c.name} camera {a:.1f} screen {b:.1f} shared {s:.1f}"
                 for c, a, b, s in zip(cameras, cam_fps, scr_fps, pub_fps)]
        me = Stats.pss_mb(os.getpid())
        kids = [Stats.pss_mb(ch.proc.pid) if ch.proc and ch.proc.poll() is None else 0.0 for ch in children]
        log(f"fps: {'; '.join(parts)}")
        log(f"stats: cpu {stats.cpu_percent():.0f}% of {os.cpu_count()} cores, memory available "
            f"{Stats.mem_available_mb():.0f} MB, PSS camhub {me - sum(kids):.0f} MB"
            + "".join(f" + {ch.name} {k:.0f} MB" for ch, k in zip(children, kids))
            + f", {Stats.temp_c():.1f} C, throttled {Stats.throttled()}"
            + (f", stream restarts {sum(ch.restarts for ch in children)}" if children else ""))
        last.update(t=t, counts=[c.count for c in cameras], shown=list(shown), pub=pubs)
    stats_timer = QtCore.QTimer()
    stats_timer.timeout.connect(log_stats)
    stats_timer.start(60_000)

    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: app.quit())
    if args.size:
        view.resize(sw, sh)
        view.show()
    else:
        view.setGeometry(app.primaryScreen().geometry())  # in case no window manager handles full screen
        view.showFullScreen()
    if args.screenshot:
        def shoot():
            view.grab().save(args.screenshot)
            app.quit()
        QtCore.QTimer.singleShot(int(args.run_s * 1000), shoot)
    code = app.exec() if hasattr(app, "exec") else app.exec_()
    for ch in children:
        ch.stop()
    for cam in cameras:
        try:
            cam.stop()
        except Exception as e:  # a camera that has gone away; still close the others
            log(f"{cam.label}: {e}")
    return code


if __name__ == "__main__":
    sys.exit(main())
