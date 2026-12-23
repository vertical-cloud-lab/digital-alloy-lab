#!/usr/bin/env python3
"""camhub: one program that owns a Pi's cameras and feeds its screen, YouTube and local vision code at the same time.

Each camera runs once, in one picamera2 instance with two outputs from the ISP:
- lores, the size it takes on the screen: the full-screen live view (Qt, straight to the display through DRM/KMS
  when run by kiosk.sh's service, or in a desktop window). The screen shows the cameras side by side, or (layout
  "pip", the front unit) one camera full screen with the other as an inset that a tap enlarges, and a rectangle
  marking where the inset camera looks (located by matching its picture inside the main one: locate.py).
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
    ... --fake --fake-image wide=wide.png --fake-image hq=hq.png ...   # still pictures instead of color bars
"""
import argparse
import json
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
# Picture-in-picture ([pip] in the settings; front.toml explains each)
PIP = {"main": None, "inset": None, "corner": "bottom-left", "size": [240, 180], "margin": 6, "color": "#00e5ff",
       "marker": "auto", "box": None, "scale": 0.167, "match_every_s": 60.0, "min_score": 0.6, "enlarge_s": 180.0}
CORNERS = ("bottom-left", "bottom-right", "top-left", "top-right")


def load_settings(path):
    with open(path, "rb") as f:
        s = tomllib.load(f)
    screen = {"rotate": 0, "labels": True, "cpus": [], "layout": "tiles", "touch": True, "touch_swap_xy": False,
              "touch_invert_x": False, "touch_invert_y": False, **s.get("screen", {})}
    if screen["rotate"] not in (0, 90, 180, 270):
        raise SystemExit(f"screen.rotate {screen['rotate']!r}: use 0, 90, 180 or 270")
    if screen["layout"] not in ("tiles", "pip"):
        raise SystemExit(f"screen.layout {screen['layout']!r}: use tiles or pip")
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
    pip = {**PIP, **s.get("pip", {})}
    if screen["layout"] == "pip":
        if len(cams) == 2:  # by default the second camera fills the screen and the first is the inset
            pip["main"] = pip["main"] or cams[1]["name"]
            pip["inset"] = pip["inset"] or next(c["name"] for c in cams if c["name"] != pip["main"])
            if {pip["main"], pip["inset"]} != names:
                raise SystemExit(f"pip.main {pip['main']!r} and pip.inset {pip['inset']!r}: name both cameras")
        else:  # one camera fills the screen, three or more share it
            screen["layout"] = "tiles"
        if pip["corner"] not in CORNERS:
            raise SystemExit(f"pip.corner {pip['corner']!r}: use {', '.join(CORNERS)}")
        if len(pip["size"]) != 2 or min(pip["size"]) < 32:
            raise SystemExit(f"pip.size {pip['size']!r}: [width, height] in pixels, at least 32 each")
        if pip["marker"] not in ("auto", "manual", "off"):
            raise SystemExit(f"pip.marker {pip['marker']!r}: use auto, manual or off")
        if pip["box"] is not None:
            b = pip["box"]
            if len(b) != 4 or not (0 <= b[0] < 1 and 0 <= b[1] < 1 and 0 < b[2] <= 1 and 0 < b[3] <= 1):
                raise SystemExit(f"pip.box {b!r}: [x, y, width, height] as fractions (0 to 1) of the main picture")
        elif pip["marker"] == "manual":
            raise SystemExit("pip.marker = \"manual\" needs pip.box")
    for st in yt["stream"]:
        if st.get("camera") not in names:
            raise SystemExit(f"youtube stream {st.get('title')!r}: camera {st.get('camera')!r} isn't a [[camera]]")
        if "atomizer" in (st.get("title", "") + st.get("cam_name", "")).lower():
            raise SystemExit("never put 'atomizer' in a stream's name: the room camera's 'end' would end it")
    return {"screen": screen, "pip": pip, "camera": cams, "youtube": yt, "path": os.path.abspath(path)}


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


def pip_layout(cw, ch, main_aspect, inset_aspect, pip):
    """Picture-in-picture on a cw x ch canvas, as two (x, y, w, h): the main picture as large as fits, and the inset
    in its corner. Spare rows or columns go on the inset's side, so the inset covers as little picture as it can
    (800 x 480 with a 16:9 main: the picture at the top, 800 x 450, and 30 rows of black under it)."""
    mw, mh = fit(main_aspect, cw, ch)
    left, bottom = pip["corner"].endswith("left"), pip["corner"].startswith("bottom")
    main = (cw - mw if left else 0, 0 if bottom else ch - mh, mw, mh)
    iw, ih = fit(inset_aspect, *pip["size"])
    m = int(pip["margin"])
    return main, (m if left else cw - m - iw, ch - m - ih if bottom else m, iw, ih)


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
    """Moving color bars at a camera's aspect ratio, from a thread, like a real camera's callback (testing).
    image: a still picture (H x W x 4, B, G, R, X) to show instead, at its own aspect ratio."""

    def __init__(self, cfg, n, box, image=None):
        super().__init__(cfg, cfg.get("label") or f"fake {cfg['name']}")
        aspect = image.shape[1] / image.shape[0] if image is not None else (4 / 3, 16 / 9)[n % 2]
        self.w, self.h = (2028, 1520) if n % 2 == 0 else (2304, 1296)
        self.sw, self.sh = fit(aspect, *box)
        self.image = None if image is None else image_resized(image, self.sw, self.sh)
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
            if self.image is not None:
                img = self.image.copy()
            else:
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


def image_resized(img, w, h):
    """A picture (H x W x C) resized to h x w by taking the nearest pixel (testing only)."""
    ys = (np.arange(h) * img.shape[0] // h).clip(0, img.shape[0] - 1)
    xs = (np.arange(w) * img.shape[1] // w).clip(0, img.shape[1] - 1)
    return np.ascontiguousarray(img[ys][:, xs])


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


# ---------------------------------------------------------------- picture-in-picture: where the inset camera looks
def ok(cam, now):
    """True if the camera is sending frames."""
    return cam.error is None and cam.frame is not None and now - cam.t_last <= STALE_S


def problem(cam, now):
    return cam.error or ("waiting for the camera" if cam.t_last is None else f"no frames for {now - cam.t_last:.0f} s")


def thumbnail(frame):
    """A 32-pixel-wide gray thumbnail, zero mean and unit spread: cheap to compare, blind to exposure."""
    step = max(1, frame.shape[1] // 32)
    t = frame[::step, ::step, 1].astype(np.float32)
    sd = t.std()
    return (t - t.mean()) / sd if sd > 2.0 else np.zeros_like(t)


def alike(a, b):
    """Correlation of two thumbnails: 1 the same picture, near 0 unrelated (or blank)."""
    return float((a * b).mean()) if a is not None and b is not None and a.shape == b.shape else 0.0


def same_box(a, b, tol=0.02):
    return a is not None and b is not None and all(abs(u - v) <= tol for u, v in zip(a, b))


class Marker:
    """The rectangle on the main picture that marks what the inset camera shows.

    marker = "auto": a background thread matches the inset's picture inside the main one (locate.py) 3 s after
    start, every match_every_s after that, and soon after the inset's picture changes and then holds still (its
    tilt was moved). A match moves the rectangle only once a second match a second later agrees. A match that isn't
    confident hides it, or shows the manual box if there is one. "manual": always the box from the settings. "off":
    no rectangle. self.box is what to draw: (x, y, w, h) as fractions of the main picture, or None."""

    def __init__(self, main, inset, pip, out_dir=None):
        self.main, self.inset, self.pip = main, inset, pip
        self.manual = tuple(pip["box"]) if pip["box"] else None
        self.box = self.manual if pip["marker"] != "off" else None
        self.source = "manual" if self.box else "none"
        self.last = None  # the last match's result (locate.locate's dict)
        self.matches = 0
        self.out = os.path.join(out_dir, "marker.json") if out_dir else None
        if pip["marker"] == "auto":
            threading.Thread(target=self.run, name="marker", daemon=True).start()

    def show(self, box, source, why=""):
        if box != self.box or source != self.source:
            if box is None:
                log(f"marker: hidden ({why or (self.last['why'] if self.last else 'no match')})")
            else:
                log(f"marker: {source} box x {box[0]:.3f} y {box[1]:.3f} w {box[2]:.3f} h {box[3]:.3f} of the main picture"
                    + (f" (score {self.last['score']:.2f}, next best {self.last['score'] - self.last['margin']:.2f},"
                       f" scale {self.last['scale']:.3f})" if source == "match" and self.last else ""))
        self.box, self.source = box, source

    def run(self):
        import locate  # only picture-in-picture needs it
        try:  # behind the screen and the cameras: Linux's nice value is per thread
            os.setpriority(os.PRIO_PROCESS, threading.get_native_id(), 10)
        except (AttributeError, OSError):
            pass
        every = float(self.pip["match_every_s"])
        due = time.monotonic() + 3.0  # let both cameras' exposure settle first
        ref = prev = None  # the inset's thumbnail at the last match, and half a second ago
        steady = 0
        pending = None
        while True:
            time.sleep(0.5)
            try:
                now = time.monotonic()
                a, b = self.main.frame, self.inset.frame
                if not (ok(self.main, now) and ok(self.inset, now)):
                    continue
                th = thumbnail(b)
                changed = ref is not None and alike(th, ref) < 0.85
                steady = steady + 1 if changed and alike(th, prev) > 0.95 else 0
                prev = th
                if now < due and steady < 3:  # 1.5 s still after a change
                    continue
                t0 = time.monotonic()
                m = locate.locate(a, b, float(self.pip["scale"]), min_score=float(self.pip["min_score"]))
                m["seconds"] = round(time.monotonic() - t0, 3)
                self.last, ref, steady = m, th, 0
                self.matches += 1
                due = now + every
                if not m["ok"]:
                    pending = None
                    self.show(self.manual, "manual" if self.manual else "none")
                elif self.source == "match" and same_box(m["box"], self.box):
                    pending = None  # still there: leave it, so that it doesn't jitter
                elif pending is not None and same_box(m["box"], pending):
                    pending = None
                    self.show(tuple(m["box"]), "match")
                else:  # somewhere new: check again on newer frames before moving it
                    pending = tuple(m["box"])
                    self.show(self.manual, "manual" if self.manual else "none", "checking a new match")
                    due = now + 1.0
                if self.out:
                    tmp = self.out + ".tmp"
                    with open(tmp, "w") as f:
                        json.dump({"time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "shown": self.source,
                                   "box": self.box, **{k: m[k] for k in ("ok", "score", "margin", "scale", "why",
                                                                         "seconds")},
                                   "match_box": m["box"]}, f)
                    os.replace(tmp, self.out)
            except Exception as e:  # never let matching take the screen down
                log(f"marker: {e!r}")
                due = time.monotonic() + every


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


def sharpness(frame):
    """How sharp the middle half of a picture is (mean square of the green channel's Laplacian), for focusing."""
    h, w = frame.shape[:2]
    g = frame[h // 4:3 * h // 4, w // 4:3 * w // 4, 1].astype(np.float32)
    lap = 4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float((lap * lap).mean())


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
    p.add_argument("--fake-image", action="append", default=[], metavar="NAME=PNG",
                   help="with --fake, show this picture for camera NAME instead of color bars (testing)")
    p.add_argument("--tap", action="append", default=[], metavar="S:FX,FY",
                   help="act as if the screen were tapped S seconds in, at fractions FX, FY of it (testing)")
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
    pip = settings["pip"] if screen["layout"] == "pip" else None
    # Each camera's picture for the screen is the size of its tile, or with picture-in-picture the whole screen:
    # the main camera fills it, the inset camera fills it when tapped, and either fills it if the other fails.
    boxes = [(0, 0, lw, lh)] * len(cams_cfg) if pip else tiles(lw, lh, len(cams_cfg))
    cameras = []
    if args.fake:
        images = {}
        for spec in args.fake_image:
            name, path = spec.split("=", 1)
            q = QtGui.QImage(path)
            if q.isNull():
                raise SystemExit(f"--fake-image: can't read {path}")
            q = q.convertToFormat(QtGui.QImage.Format.Format_RGB32)
            ptr = q.constBits()
            ptr.setsize(q.sizeInBytes())
            rows = np.frombuffer(ptr, np.uint8).reshape(q.height(), q.bytesPerLine())
            images[name] = rows[:, :q.width() * 4].reshape(q.height(), q.width(), 4).copy()
        cameras = [FakeCamera(c, n, boxes[n][2:], images.get(c["name"])) for n, c in enumerate(cams_cfg)]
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

    main_cam = inset_cam = marker = taps = color = None
    if pip:
        by_name = {c.name: c for c in cameras}
        main_cam, inset_cam = by_name[pip["main"]], by_name[pip["inset"]]
        marker = Marker(main_cam, inset_cam, pip, out_dir=frameshare.DIR)
        color = QtGui.QColor(pip["color"])
        if screen["touch"]:
            import touch
            taps = touch.TapReader(log=log)
    # enlarged: the inset camera full screen after a tap. mode, inset: what the screen shows now, for taps.
    state = {"enlarged": False, "until": 0.0, "toggled": 0.0, "mode": None, "inset": None,
             "sharp": 0.0, "sharp_best": 0.0, "sharp_t": 0.0}
    drawn = [None] * len(cameras)  # each camera's frame count when it was last painted
    shown = [0] * len(cameras)  # distinct frames put on the screen, per camera

    def aspect(cam, default):
        return cam.frame.shape[1] / cam.frame.shape[0] if cam.frame is not None else default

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
            if pip:
                self.paint_pip(p, cw, ch, now)
                p.end()
                return
            for i, (cam, (x, y, w, h)) in enumerate(zip(cameras, tiles(cw, ch, len(cameras)))):
                msg = cam.error
                if cam.frame is not None:
                    self.picture(p, i, x, y, w, h)
                if not msg and (cam.t_last is None or now - cam.t_last > STALE_S):
                    msg = problem(cam, now)
                if screen["labels"]:
                    self.caption(p, x + 6, y + 6, cam.label)
                if msg:
                    p.setPen(QtGui.QColor(255, 80, 80))
                    p.drawText(QtCore.QRectF(x, y, w, h), flags(Qt.AlignmentFlag.AlignCenter, Qt.TextFlag.TextWordWrap),
                               msg)
            p.end()

        def picture(self, p, i, x, y, w, h):
            """Camera i's newest frame, as large as fits in the box and centered: 1:1 if it's the box's size."""
            cam = cameras[i]
            count, frame = cam.count, cam.frame
            fh, fw = frame.shape[:2]
            img = QtGui.QImage(frame.data, fw, fh, frame.strides[0], QtGui.QImage.Format.Format_RGB32)
            dw, dh = fit(fw / fh, w, h)
            dx, dy = x + (w - dw) // 2, y + (h - dh) // 2
            if (dw, dh) == (fw, fh):
                p.drawImage(int(dx), int(dy), img)
            else:
                p.drawImage(QtCore.QRectF(dx, dy, dw, dh), img)
            if drawn[i] != count:
                drawn[i] = count
                shown[i] += 1

        def paint_pip(self, p, cw, ch, now):
            mi, ii = cameras.index(main_cam), cameras.index(inset_cam)
            m_ok, i_ok = ok(main_cam, now), ok(inset_cam, now)
            if state["enlarged"] and not i_ok:
                state["enlarged"] = False
            if state["enlarged"]:  # the close-up full screen, for focusing its lens
                self.picture(p, ii, 0, 0, cw, ch)
                left = max(0, int(state["until"] - now))
                self.caption(p, 6, 6, f"{inset_cam.label} close-up: tap to go back ({left // 60}:{left % 60:02d})")
                self.focus_bar(p, cw, ch)
                state["mode"] = "enlarged"
                return
            main_r, inset_r = pip_layout(cw, ch, aspect(main_cam, 16 / 9), aspect(inset_cam, pip["size"][0] /
                                                                                    pip["size"][1]), pip)
            if m_ok:
                x, y, w, h = main_r
                self.picture(p, mi, *main_r)
                box = marker.box if i_ok else None
                if box:
                    self.outline(p, round(x + box[0] * w), round(y + box[1] * h), round(box[2] * w),
                                 round(box[3] * h))
                if screen["labels"]:
                    self.caption(p, x + 6, y + 6, main_cam.label)
                if i_ok:
                    self.picture(p, ii, *inset_r)
                    self.outline(p, *inset_r, around=True)
                    if screen["labels"]:
                        hint = " · tap to enlarge" if taps is not None and taps.devices else ""
                        self.caption(p, inset_r[0] + 4, inset_r[1] + 4, inset_cam.label + hint, small=True)
                    state["mode"], state["inset"] = "both", inset_r
                else:  # the close-up has a problem: the main picture alone, with a note where the inset goes
                    self.note(p, inset_r, f"{inset_cam.label}: {problem(inset_cam, now)}")
                    state["mode"] = "main"
            elif i_ok:  # the main camera has a problem: the close-up fills the screen instead
                self.picture(p, ii, 0, 0, cw, ch)
                if screen["labels"]:
                    self.caption(p, 6, 6, inset_cam.label)
                fw = cw // 2
                self.note(p, (cw - fw - 6, 6, fw, ch // 5), f"{main_cam.label}: {problem(main_cam, now)}")
                state["mode"] = "inset"
            else:
                p.setPen(QtGui.QColor(255, 80, 80))
                p.drawText(QtCore.QRectF(0, 0, cw, ch), flags(Qt.AlignmentFlag.AlignCenter, Qt.TextFlag.TextWordWrap),
                           f"{main_cam.label}: {problem(main_cam, now)}\n{inset_cam.label}: {problem(inset_cam, now)}")
                state["mode"] = None

        def outline(self, p, x, y, w, h, around=False):
            """A 2-pixel line in the picture-in-picture color with a dark pixel either side, so that it shows on a
            bright melt as well as in the dark. around: just outside the box (the inset's border)."""
            r = QtCore.QRectF(x - 1.5, y - 1.5, w + 2, h + 2) if around else QtCore.QRectF(x + 0.5, y + 0.5, w - 1,
                                                                                          h - 1)
            p.setBrush(Qt.BrushStyle.NoBrush)
            for c, width in ((QtGui.QColor(0, 0, 0, 210), 4), (color, 2)):
                pen = QtGui.QPen(c)
                pen.setWidth(width)
                pen.setJoinStyle(Qt.PenJoinStyle.MiterJoin)
                p.setPen(pen)
                p.drawRect(r)

        def note(self, p, rect, text):
            x, y, w, h = rect
            f = p.font()
            small = QtGui.QFont(f)
            small.setPixelSize(max(12, f.pixelSize() * 3 // 4))
            p.setFont(small)
            r = p.fontMetrics().boundingRect(QtCore.QRect(0, 0, int(w) - 12, int(h)),
                                             flags(Qt.TextFlag.TextWordWrap), text)
            p.fillRect(QtCore.QRectF(x, y + h - r.height() - 12, r.width() + 12, r.height() + 12),
                       QtGui.QColor(0, 0, 0, 190))
            p.setPen(QtGui.QColor(255, 80, 80))
            p.drawText(QtCore.QRectF(x + 6, y + h - r.height() - 6, r.width() + 2, r.height()),
                       flags(Qt.TextFlag.TextWordWrap), text)
            p.setFont(f)

        def focus_bar(self, p, cw, ch):
            """How sharp the close-up is now, against the sharpest since it was enlarged: turn the lens for the
            longest bar."""
            best = max(state["sharp_best"], 1e-6)
            f = p.font()
            bw, bh = cw // 2, max(10, ch // 32)
            x, y = (cw - bw) // 2, ch - bh - 12
            text = "focus"
            tw = p.fontMetrics().horizontalAdvance(text) if hasattr(p.fontMetrics(), "horizontalAdvance") else \
                p.fontMetrics().width(text)
            p.fillRect(QtCore.QRectF(x - tw - 16, y - f.pixelSize() // 2, bw + tw + 22, bh + f.pixelSize()),
                       QtGui.QColor(0, 0, 0, 170))
            p.fillRect(QtCore.QRectF(x, y, bw * min(1.0, state["sharp"] / best), bh), color)
            p.setPen(QtGui.QColor(255, 255, 255))
            p.drawRect(QtCore.QRectF(x, y, bw, bh))
            p.drawText(QtCore.QRectF(x - tw - 10, y - f.pixelSize(), tw + 4, bh + 2 * f.pixelSize()),
                       flags(Qt.AlignmentFlag.AlignVCenter, Qt.AlignmentFlag.AlignLeft), text)

        def caption(self, p, x, y, text, small=False):
            f = p.font()
            if small:
                s = QtGui.QFont(f)
                s.setPixelSize(max(11, f.pixelSize() * 2 // 3))
                p.setFont(s)
            r = p.fontMetrics().boundingRect(text)
            p.fillRect(QtCore.QRectF(x, y, r.width() + 10, r.height() + 6), QtGui.QColor(0, 0, 0, 160))
            p.setPen(QtGui.QColor(255, 255, 255))
            p.drawText(QtCore.QRectF(x + 5, y + 3, r.width() + 2, r.height()), flags(Qt.AlignmentFlag.AlignLeft), text)
            p.setFont(f)

    view = View()
    view.setWindowTitle("camhub")
    view.setCursor(Qt.CursorShape.BlankCursor)
    t_start = time.monotonic()
    sim_taps = sorted((float(t), *(float(v) for v in xy.split(","))) for t, xy in (a.split(":") for a in args.tap))

    def tap(fx, fy, now):
        """A tap at fractions fx, fy of the panel. Only one thing answers it: tapping the inset enlarges the
        close-up, and any tap on the enlarged close-up goes back."""
        if not pip or now - state["toggled"] < 0.4:
            return
        if screen["touch_swap_xy"]:
            fx, fy = fy, fx
        if screen["touch_invert_x"]:
            fx = 1 - fx
        if screen["touch_invert_y"]:
            fy = 1 - fy
        W, H = view.width(), view.height()
        wx, wy = fx * W, fy * H
        cx, cy = {0: (wx, wy), 90: (wy, W - wx), 180: (W - wx, H - wy), 270: (H - wy, wx)}[rotate]
        if state["enlarged"]:
            state["enlarged"] = False
            log("touch: back to both pictures")
        elif state["mode"] == "both":
            x, y, w, h = state["inset"]
            if not (x - 20 <= cx <= x + w + 20 and y - 20 <= cy <= y + h + 20):  # a finger's width of slack
                return
            state.update(enlarged=True, until=now + float(pip["enlarge_s"]), sharp=0.0, sharp_best=0.0)
            log(f"touch: {inset_cam.label} close-up full screen, for {float(pip['enlarge_s']):.0f} s at most")
        else:
            return
        state["toggled"] = now
        view.update()

    def tick():  # repaint when a camera on show has a new frame, and at least once a second for the notes
        now = time.monotonic()
        while taps is not None and taps.queue:
            tap(*taps.queue.popleft(), now)
        while sim_taps and now - t_start >= sim_taps[0][0]:
            tap(*sim_taps.pop(0)[1:], now)
        if state["enlarged"]:
            if now >= state["until"]:
                state["enlarged"] = False
                log(f"touch: back to both pictures after {float(pip['enlarge_s']):.0f} s")
            elif now - state["sharp_t"] >= 0.2 and inset_cam.frame is not None:
                s = sharpness(inset_cam.frame)
                state["sharp"] = s if state["sharp"] == 0 else 0.5 * state["sharp"] + 0.5 * s
                state["sharp_best"] = max(state["sharp_best"], state["sharp"])
                state["sharp_t"] = now
        if not pip:
            on_show = cameras
        elif state["enlarged"] or not ok(main_cam, now):
            on_show = [inset_cam]
        elif ok(inset_cam, now):  # both pictures: either camera's new frame repaints, or the inset would skip
            on_show = [main_cam, inset_cam]  # about one frame in six (its frames come between the main one's)
        else:
            on_show = [main_cam]
        counts = [(c.name, c.count) for c in on_show]
        if counts != tick.seen or int(now) != tick.second:
            tick.seen = counts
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
    tick.seen = None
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
        if pip:
            m = marker.last
            log(f"pip: {'close-up full screen' if state['enlarged'] else 'both pictures'}; rectangle: "
                f"{marker.source}" + (f"; last match {'ok' if m['ok'] else 'not confident'}, score "
                                      f"{m['score']:.2f}, {m['seconds']:.2f} s" if m else "")
                + (f"; {taps.taps} taps" if taps is not None else ""))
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
