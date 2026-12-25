#!/usr/bin/env python3
"""One YouTube stream: a camera's shared frames -> face blur, timestamp -> ffmpeg (libx264) -> RTMP -> YouTube.

camhub.py starts one of these for all the streams, a thread each, and restarts it if it exits. It reads the camera's newest full-size frame
through frameshare.py like any other program on the Pi, so nothing it does (the Lambda, the network, ffmpeg) can
hold the camera or the screen up.

Face blurring, the timestamp, ffmpeg's settings and the broadcast handling (the lab's streaming Lambda's
create/end, and going back to the broadcast that was live after a restart) come from robot-arms' livestream/device.py
(vertical-cloud-lab/robot-arms PR 81, b45ba0e), with its rule kept: a frame that wasn't blurred is never sent. If a
face detector can't load, this exits before going live; if blurring a frame fails, that frame is dropped.

YouTube can end a broadcast while video still reaches it, so ytlive.py checks the broadcast's public page before
going back to it and every few minutes while streaming, and a new broadcast replaces one that has ended. An unclear
answer keeps the broadcast. Requests for new broadcasts are spaced out when they're refused (ytlive.Pacer).

Settings: the [youtube] table and its [[youtube.stream]] entries in camhub's TOML file (see front.toml). The Lambda
creates a broadcast titled "<title> stream <cam_name>, <time>" and its "end" ends every live broadcast whose title
contains <title>, so no stream's title may appear inside another's.

    ytstream.py --settings front.toml --camera hq --camera wide    # run by camhub.py: a thread per stream
    ytstream.py --settings front.toml --camera hq --preview a.jpg  # one frame as it would be sent; no Lambda
"""
import argparse
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

import cv2
import numpy as np
import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import frameshare  # noqa: E402
import ytlive  # noqa: E402
from camhub import load_settings  # noqa: E402

RESOLUTION_MAP = {"144p": (256, 144), "240p": (426, 240), "360p": (640, 360), "480p": (854, 480),
                  "720p": (1280, 720), "1080p": (1920, 1080)}
ROTATIONS = {0: None, 90: cv2.ROTATE_90_CLOCKWISE, 180: cv2.ROTATE_180, 270: cv2.ROTATE_90_COUNTERCLOCKWISE}
CLOCK_SYNCED = Path("/run/systemd/timesync/synchronized")  # exists once systemd-timesyncd has set the clock

DEFAULTS = {
    "privacy": "unlisted", "resolution": "720p", "fps": 5, "bitrate": "1500k", "rotation": 0, "timestamp": True,
    # face detectors run on every frame sent; their boxes are pooled (device.py's defaults)
    "face_detectors": ["centerface", "yunet"],
    "centerface_width": 640, "centerface_threshold": 0.2,
    "yunet_model": str(HERE / "face_detection_yunet_2023mar.onnx"), "yunet_width": 960, "yunet_threshold": 0.5,
    "face_box_margin": 0.6, "face_hold_frames": 8,
    "mask_rects": [], "strict_rects": [], "strict_thresholds": {},
    "cv_threads": 2, "cpus": [], "snapshot_sec": 30, "broadcast_reuse_sec": 600,
    # Is the broadcast still live? Checked on its public page (ytlive.py) this often while streaming; 0: never.
    "live_check_sec": 180, "live_confirm_sec": 30,
    # A refused request for a new broadcast, or a broadcast that ends within an hour, makes the next request wait:
    # create_retry_sec, then twice that each time, up to create_retry_max_sec. Kept across restarts.
    "create_retry_sec": 600, "create_retry_max_sec": 7200,
}


def log(msg):
    print(f"[{S.cam}] {msg}", flush=True)


class Settings:
    """[youtube] with one [[youtube.stream]] laid over it."""

    def __init__(self, path, camera):
        s = load_settings(path)
        yt = s["youtube"]
        streams = [st for st in yt["stream"] if st["camera"] == camera]
        if not streams:
            raise SystemExit(f"no [[youtube.stream]] for camera {camera!r}")
        merged = {**DEFAULTS, **{k: v for k, v in yt.items() if k != "stream"}, **streams[0]}
        self.__dict__.update(merged)
        self.cam = camera
        self.title = merged.get("title") or camera  # the Lambda's workflow_name
        self.cam_name = merged.get("cam_name") or camera
        state = os.environ.get("STATE_DIRECTORY") or os.path.expanduser("~/.local/state/camhub")
        self.state_path = Path(state.split(":")[0]) / f"broadcast-{camera}.json"
        self.pacer_path = self.state_path.with_name(f"pacer-{camera}.json")
        self.snapshot_path = merged.get("snapshot_path") or os.path.join(frameshare.DIR, f"stream-{camera}.jpg")
        self.strict = {"centerface": 0.6, "yunet": 0.7, **merged["strict_thresholds"]}
        if self.resolution not in RESOLUTION_MAP:
            raise SystemExit(f"resolution {self.resolution!r}: use one of {', '.join(RESOLUTION_MAP)}")
        if self.rotation not in ROTATIONS:
            raise SystemExit(f"rotation {self.rotation!r}: use 0, 90, 180 or 270")
        if not isinstance(self.fps, int) or self.fps <= 0:
            raise SystemExit(f"fps {self.fps!r}: a whole number of frames per second")


# ---------------------------------------------------------------- the Lambda and the broadcast (device.py)
class Unreachable(RuntimeError):
    """The request never reached the Lambda: nothing was made, so trying again soon costs nothing."""


class Refused(RuntimeError):
    """The Lambda answered with an error, or no answer came back in time: YouTube may have been asked."""


def call_lambda(action, privacy_status="private"):
    payload = {"action": action, "cam_name": S.cam_name, "workflow_name": S.title, "privacy_status": privacy_status}
    log(f"Sending to Lambda: {payload}")
    try:
        response = requests.post(S.lambda_url, json=payload, timeout=(15, 60))
    except requests.exceptions.ConnectionError as e:  # includes ConnectTimeout; the message would hold the URL
        raise Unreachable(f"Lambda request failed: {type(e).__name__}")
    except requests.exceptions.RequestException as e:  # a read timeout: the Lambda may have acted
        raise Refused(f"Lambda request failed: {type(e).__name__}")
    log(f"Lambda status code: {response.status_code}")
    if not response.ok:
        raise Refused(f"Lambda HTTP {response.status_code}: {response.text[:300]}")
    try:
        result = response.json()
    except ValueError:
        return response.text
    if isinstance(result, dict) and "statusCode" in result and "body" in result:
        return result["body"]
    return result


def save_broadcast(state):
    """Write the broadcast state atomically, readable by its owner only (it holds the stream key)."""
    S.state_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = S.state_path.with_name(S.state_path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(state, f)
    os.replace(tmp, S.state_path)


def saved_broadcast(pacer):
    """The broadcast this stream was sending to, if a frame went out less than broadcast_reuse_sec ago. One that
    is too old to go back to is retired here."""
    if not S.broadcast_reuse_sec:
        return None
    # After a power cut the clock starts near the old time until NTP sets it, which would make an old broadcast
    # look recent: wait for the sync.
    for _ in range(60):
        if CLOCK_SYNCED.exists():
            break
        time.sleep(1)
    else:
        log("Clock not synchronized; starting a new broadcast")
        return None
    try:
        state = json.loads(S.state_path.read_text())
        age = time.time() - float(state["last_sent"])
        ok = (state["workflow_name"] == S.title and state["privacy_status"] == S.privacy
              and str(state["ffmpeg_url"]).startswith("rtmp"))
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if ok and 0 <= age < S.broadcast_reuse_sec:
        return state
    retire(state, pacer)
    return None


def retire(state, pacer):
    """A broadcast that won't be sent to again: tell the pacer how long it lasted, and keep its file as .ended."""
    pacer.lasted(state.get("created"))
    try:
        os.replace(S.state_path, S.state_path.with_name(S.state_path.name + ".ended"))
    except OSError:
        pass


def checkable():
    """Whether the broadcast's liveness is checked: a private broadcast's page needs a login."""
    return bool(S.live_check_sec) and S.privacy != "private"


def thread_log():
    """log() for another thread: S is this thread's."""
    cam = S.cam
    return lambda msg: print(f"[{cam}] {msg}", flush=True)


def create_broadcast(pacer):
    """The broadcast to send to: the saved one, unless YouTube says it has ended, or else a new one."""
    state = saved_broadcast(pacer)
    if state:
        age = time.time() - state["last_sent"]
        status, detail = (ytlive.confirmed(state.get("video_id"), S.live_confirm_sec, log) if checkable()
                          else ("not checked", "live_check_sec = 0, or a private broadcast"))
        if status != ytlive.ENDED:
            log(f"Going back to broadcast {state.get('video_id')} (last frame sent {age:.0f} s ago; YouTube: "
                f"{status}, {detail}), so its link keeps working")
            state["reused"] = True
            return state
        log(f"Not going back to broadcast {state.get('video_id')}: it has ended on YouTube ({detail}), though a "
            f"frame went to it {age:.0f} s ago. Starting a new one")
        retire(state, pacer)
    wait = pacer.wait()
    if wait > 0:
        log(f"Waiting {ytlive.span(wait)} before asking for a new broadcast ({pacer.why()})")
        time.sleep(wait)
    try:
        call_lambda("end")
    except RuntimeError as e:
        log(f"Could not end previous broadcast; continuing: {e}")
    try:
        body = call_lambda("create", privacy_status=S.privacy)
        result = json.loads(body) if isinstance(body, str) else body
        ffmpeg_url = result["result"]["ffmpeg_url"]
    except Refused:
        pacer.refused()
        raise
    except (KeyError, TypeError, ValueError) as e:
        pacer.refused()
        raise Refused(f"ffmpeg_url not in Lambda response: {type(e).__name__} {e}"[:300])
    pacer.created()
    info = {k: v for k, v in result["result"].items() if k != "ffmpeg_url"}  # never log the stream key
    log(f"Broadcast: {info}")
    state = {"ffmpeg_url": ffmpeg_url, "video_id": info.get("video_id"), "workflow_name": S.title,
             "privacy_status": S.privacy, "created": time.time(), "last_sent": time.time()}
    if S.broadcast_reuse_sec:
        try:
            save_broadcast(state)
        except OSError as e:
            log(f"Could not save the broadcast state: {e}")
    state["reused"] = False
    return state


# ---------------------------------------------------------------- face blurring (device.py)
class CenterFaceDetector:
    """deface's detector: the CenterFace model and decoder from ``deface`` (pip install --no-deps deface)."""

    name = "centerface"

    def __init__(self, width, height):
        try:
            from deface.centerface import CenterFace, default_onnx_path
        except ImportError as e:
            raise SystemExit(f"deface is not installed ({e}); refusing to stream")
        if not Path(default_onnx_path).exists():
            raise SystemExit(f"CenterFace model missing: {default_onnx_path}; refusing to stream")
        self.scale = min(1.0, S.centerface_width / max(width, height))
        self.size = (int(round(width * self.scale)), int(round(height * self.scale)))
        self.net = CenterFace(in_shape=self.size, backend="opencv")
        self.net(np.zeros((self.size[1], self.size[0], 3), np.uint8))  # fail here, not live

    def __call__(self, frame):
        small = frame if self.scale == 1.0 else cv2.resize(frame, self.size, interpolation=cv2.INTER_AREA)
        dets, _ = self.net(cv2.cvtColor(small, cv2.COLOR_BGR2RGB), threshold=S.centerface_threshold)
        k = 1 / self.scale
        return [(x0 * k, y0 * k, (x1 - x0) * k, (y1 - y0) * k, float(s)) for x0, y0, x1, y1, s in dets]


class YuNetDetector:
    """OpenCV's YuNet (opencv_zoo, face_detection_yunet_2023mar.onnx)."""

    name = "yunet"

    def __init__(self, width, height):
        if not Path(S.yunet_model).exists():
            raise SystemExit(f"Face model missing: {S.yunet_model}; refusing to stream")
        self.scale = min(1.0, S.yunet_width / max(width, height))
        self.size = (int(round(width * self.scale)), int(round(height * self.scale)))
        self.net = cv2.FaceDetectorYN.create(S.yunet_model, "", self.size, S.yunet_threshold, 0.3, 5000)

    def __call__(self, frame):
        small = frame if self.scale == 1.0 else cv2.resize(frame, self.size)
        _, faces = self.net.detect(small)
        if faces is None:
            return []
        return [(*(f[:4] / self.scale).tolist(), float(f[-1])) for f in faces]


DETECTORS = {"centerface": CenterFaceDetector, "yunet": YuNetDetector}


class FaceBlur:
    def __init__(self, width, height):
        if not S.face_detectors or set(S.face_detectors) - set(DETECTORS):
            raise SystemExit(f"face_detectors must name some of {sorted(DETECTORS)}, not {S.face_detectors!r}; "
                             "refusing to stream")
        base = {"centerface": S.centerface_threshold, "yunet": S.yunet_threshold}
        if any(S.strict[k] < v for k, v in base.items()):
            raise SystemExit(f"strict_thresholds {S.strict} is below the base thresholds {base}; refusing to stream")
        self.width, self.height = width, height
        self.detectors = [DETECTORS[name](width, height) for name in S.face_detectors]
        self.counts = {d.name: 0 for d in self.detectors}
        self.held = []  # [(x0, y0, x1, y1, frames_left)]
        self.masks = [self.to_pixels(r) for r in S.mask_rects]
        self.strict_px = [self.to_pixels(r) for r in S.strict_rects]

    def to_pixels(self, rect):
        x0, y0, x1, y1 = rect
        if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
            raise SystemExit(f"Bad rectangle {rect!r}: want (x0, y0, x1, y1) fractions; refusing to stream")
        return int(x0 * self.width), int(y0 * self.height), int(x1 * self.width), int(y1 * self.height)

    def describe(self):
        base = {"centerface": S.centerface_threshold, "yunet": S.yunet_threshold}
        return ", ".join(f"{d.name} at {d.size[0]}x{d.size[1]} (threshold {base[d.name]})" for d in self.detectors)

    def summary(self):
        s = ", ".join(f"{k} {v}" for k, v in self.counts.items())
        self.counts = dict.fromkeys(self.counts, 0)
        return s

    def keep(self, name, box):
        """False for a box centered in a strict rectangle that scores below its detector's strict threshold."""
        x, y, w, h, score = box
        cx, cy = x + w / 2, y + h / 2
        return score >= S.strict[name] or not any(x0 <= cx < x1 and y0 <= cy < y1
                                                  for x0, y0, x1, y1 in self.strict_px)

    def detect(self, frame):
        boxes = []
        for det in self.detectors:
            found = [b for b in det(frame) if not self.strict_px or self.keep(det.name, b)]
            self.counts[det.name] += len(found)
            for x, y, w, h, _ in found:
                mx, my = w * S.face_box_margin, h * S.face_box_margin
                boxes.append((max(0, int(x - mx)), max(0, int(y - my * 1.3)),  # extra room for hair
                              min(self.width, int(x + w + mx)), min(self.height, int(y + h + my))))
        return boxes

    @staticmethod
    def pixelate(frame, x0, y0, x1, y1, block=12):
        roi = frame[y0:y1, x0:x1]
        if roi.size == 0:
            return
        h, w = roi.shape[:2]
        small = cv2.resize(roi, (max(1, w // block), max(1, h // block)), interpolation=cv2.INTER_AREA)
        frame[y0:y1, x0:x1] = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)

    def __call__(self, frame):
        new = self.detect(frame)
        # Hold every box for a few frames, so a face the detector misses for a frame or two stays covered.
        self.held = [(*b, S.face_hold_frames) for b in new] + [(*b[:4], b[4] - 1) for b in self.held if b[4] > 1]
        for x0, y0, x1, y1, _ in self.held:
            self.pixelate(frame, x0, y0, x1, y1, block=max(6, (x1 - x0) // 5))
        for x0, y0, x1, y1 in self.masks:
            self.pixelate(frame, x0, y0, x1, y1, block=24)
        return len(new)


class View:
    """Where the camera's picture goes in the out_w x out_h frame sent: its own shape, as large as fits, after
    rotation, with black bars around it if its shape differs from the stream's (a 4:3 HQ picture in a 16:9 stream)."""

    def __init__(self, out_w, out_h, cam_w, cam_h):
        if S.rotation in (90, 270):
            cam_w, cam_h = cam_h, cam_w
        pw, ph = fit_even(cam_w / cam_h, out_w, out_h)
        self.out, self.picture = (out_w, out_h), (pw, ph)
        left, top = (out_w - pw) // 2, (out_h - ph) // 2
        self.border = (top, out_h - ph - top, left, out_w - pw - left)

    def turn(self, frame):
        if ROTATIONS[S.rotation] is not None:
            frame = cv2.rotate(frame, ROTATIONS[S.rotation])
        if frame.shape[1::-1] != self.picture:
            frame = cv2.resize(frame, self.picture, interpolation=cv2.INTER_AREA)
        return frame

    def place(self, picture):
        if not any(self.border):
            return picture
        return cv2.copyMakeBorder(picture, *self.border, cv2.BORDER_CONSTANT, value=(0, 0, 0))


def fit_even(aspect, box_w, box_h):
    w, h = box_w, round(box_w / aspect)
    if h > box_h:
        w, h = round(box_h * aspect), box_h
    return w // 2 * 2, h // 2 * 2


def draw_timestamp(frame):
    text = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    scale = frame.shape[0] / 720 * 0.8
    thick = max(1, int(round(scale * 2)))
    (tw, th), base = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thick)
    x, y = frame.shape[1] - tw - 12, 12 + th
    cv2.rectangle(frame, (x - 6, y - th - 6), (x + tw + 6, y + base + 4), (0, 0, 0), -1)
    cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), thick, cv2.LINE_AA)


def render(yuv, view, blur):
    """A shared I420 frame -> (the frame to send, face boxes found). Raises if anything fails, so that a frame that
    was not blurred is never sent."""
    picture = view.turn(cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR_I420))
    faces = blur(picture)
    out = view.place(picture)
    if S.timestamp:
        draw_timestamp(out)
    return out, faces


def ffmpeg_cmd(ffmpeg_url, width, height):
    gop = str(S.fps * 2)
    return [
        "ffmpeg", "-hide_banner", "-loglevel", "warning", "-nostats",
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        "-thread_queue_size", "64", "-use_wallclock_as_timestamps", "1",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{width}x{height}", "-i", "pipe:0",
        "-map", "1:v", "-map", "0:a",
        "-c:v", "libx264", "-preset", "ultrafast", "-tune", "zerolatency", "-threads", "2",
        "-pix_fmt", "yuv420p", "-r", str(S.fps), "-fps_mode", "cfr",
        "-g", gop, "-keyint_min", gop, "-sc_threshold", "0",
        "-b:v", S.bitrate, "-maxrate", S.bitrate, "-bufsize", "3000k",
        "-c:a", "aac", "-b:a", "64k",
        # End when the video does. The silent audio never ends, so without this an ffmpeg whose worker has gone
        # (main's os._exit) keeps encoding it at full speed, a core's worth, and holds the stream key.
        "-shortest",
        "-f", "flv", ffmpeg_url,
    ]


def wait_for_frames(reader):
    """Block until the camera's frames are shared, before the Lambda is touched, so a camera that isn't there neither
    ends the broadcast that is live nor opens one that never gets video."""
    t0 = time.monotonic()
    while True:
        try:
            yuv = reader.read("i420", timeout=10)
            return yuv
        except (TimeoutError, OSError, RuntimeError) as e:
            if time.monotonic() - t0 > 60:
                log(f"still no frames from camera '{S.cam}' ({e}); waiting")
                t0 = time.monotonic()


def stream_once(state, view, blur, reader, ended):
    """One ffmpeg session, until ffmpeg exits, the camera stops sharing frames or the broadcast has ended."""
    enc = subprocess.Popen(ffmpeg_cmd(state["ffmpeg_url"], *view.out), stdin=subprocess.PIPE)
    n, faces, t0, slow, dropped = 0, 0, time.monotonic(), 0.0, 0
    last_snap = last_beat = 0.0
    period, next_t = 1.0 / S.fps, time.monotonic()
    try:
        while enc.poll() is None and not ended.is_set():
            try:
                yuv = reader.read("i420", timeout=5)
            except (TimeoutError, OSError, RuntimeError) as e:
                log(f"Camera stopped sharing frames ({e})")
                break
            t = time.monotonic()
            try:
                frame, found = render(yuv, view, blur)
            except Exception as e:  # never send a frame that was not blurred
                log(f"Frame dropped, blur failed: {e}")
                dropped += 1
                continue
            faces += found
            slow = max(slow, time.monotonic() - t)
            enc.stdin.write(frame.tobytes())
            n += 1
            now = time.monotonic()
            if S.snapshot_sec and now - last_snap >= S.snapshot_sec:  # the last frame sent, already blurred
                last_snap = now
                tmp = S.snapshot_path + ".tmp.jpg"
                cv2.imwrite(tmp, frame)
                os.replace(tmp, S.snapshot_path)
            if S.broadcast_reuse_sec and now - last_beat >= 30:
                last_beat = now
                state["last_sent"] = time.time()
                try:
                    save_broadcast({k: v for k, v in state.items() if k != "reused"})
                except OSError as e:
                    log(f"Could not save the broadcast state: {e}")
            if now - t0 >= 60:
                log(f"{n / (now - t0):.1f} fps out, {faces} face boxes ({blur.summary()}), slowest frame "
                    f"{slow * 1000:.0f} ms" + (f", {dropped} dropped" if dropped else ""))
                n, faces, t0, slow, dropped = 0, 0, now, 0.0, 0
            next_t += period
            if next_t < now - period:  # fell behind: don't try to catch up
                next_t = now
            time.sleep(max(0.0, next_t - time.monotonic()))
    except BrokenPipeError:
        log("ffmpeg closed its input")
    finally:
        if enc.poll() is None:
            try:
                enc.stdin.close()
            except OSError:
                pass
            enc.terminate()
        try:
            enc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            enc.kill()


def run_stream(settings_path, camera, preview=None):
    """One stream, in its own thread: its settings are this thread's S."""
    _local.s = Settings(settings_path, camera)
    reader = frameshare.Reader(S.cam)
    yuv = wait_for_frames(reader)
    w, h = reader.meta["width"], reader.meta["height"]
    view = View(*RESOLUTION_MAP[S.resolution], w, h)
    blur = FaceBlur(*view.picture)  # load before going live: fail closed
    log(f"{S.title!r}: {S.resolution} {view.out[0]}x{view.out[1]} at {S.fps} fps from the shared {w}x{h} frames, "
        f"picture {view.picture[0]}x{view.picture[1]}, face detection: {blur.describe()}, "
        f"{len(S.mask_rects)} fixed masks, {S.privacy}")
    if preview:
        frame, faces = render(yuv, view, blur)
        cv2.imwrite(preview, frame)
        log(f"Saved {preview}: {faces} face boxes")
        return
    if not S.lambda_url:
        raise SystemExit("youtube.lambda_url isn't set")
    pacer = ytlive.Pacer(S.pacer_path, S.create_retry_sec, S.create_retry_max_sec, log=log)
    if not checkable():
        log("Not checking whether the broadcast is live: " + ("a private broadcast's page needs a login"
                                                              if S.live_check_sec else "live_check_sec = 0"))
    delay, replacing = 30, None
    while True:
        try:
            state = create_broadcast(pacer)
        except Unreachable as e:  # nothing was made: try again soon; the other streams carry on
            log(f"Could not reach the Lambda ({e}); trying again in {delay} s")
            time.sleep(delay)
            delay = min(300, delay * 2)
            continue
        except Refused as e:  # YouTube may have been asked: the pacer spaces the next request out
            log(f"No new broadcast ({e}); asking again in {ytlive.span(pacer.wait())}")
            continue
        delay = 30
        if replacing and not state["reused"]:
            log(f"Replaced broadcast {replacing}, which had ended, with broadcast {state.get('video_id')}")
        replacing = None
        watch = ytlive.Watch(state.get("video_id"), every=S.live_check_sec, first=min(60, S.live_check_sec),
                             confirm=S.live_confirm_sec, log=thread_log())
        if checkable():
            watch.start()
        quick = 0
        try:
            while True:
                if watch.ended.is_set():
                    log(f"Stopped sending to broadcast {state.get('video_id')}, which has ended; starting a new one")
                    replacing = state.get("video_id")
                    retire(state, pacer)
                    break
                log("Starting stream")
                t = time.monotonic()
                stream_once(state, view, blur, reader, watch.ended)
                if watch.ended.is_set():
                    continue
                if state["reused"]:
                    # A broadcast gone back to that keeps failing within a minute was probably ended (in YouTube
                    # Studio, say): forget it and start a new one.
                    quick = quick + 1 if time.monotonic() - t < 60 else 0
                    if quick >= 3:
                        retire(state, pacer)
                        log("The broadcast gone back to failed 3 times within a minute; starting a new one")
                        break
                    if time.monotonic() - t >= 60:
                        state["reused"] = False
                log("Stream ended; retrying in 5 s")
                watch.ended.wait(5)
        finally:
            watch.stop()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--settings", required=True)
    ap.add_argument("--camera", required=True, action="append",
                    help="a camera's name in the settings (its feed's name); repeat it for several streams")
    ap.add_argument("--preview", metavar="JPG", help="save one frame as it would be sent and exit; no Lambda")
    args = ap.parse_args()
    _local.s = Settings(args.settings, args.camera[0])
    try:  # the screen comes first: the kernel kills the streams before the camera program, and they yield the CPU
        with open("/proc/self/oom_score_adj", "w") as f:
            f.write("500")
        os.nice(10)
        if S.cpus:  # the cores the streams may use (ffmpeg inherits them), so the screen keeps the others
            os.sched_setaffinity(0, set(S.cpus))
    except OSError:
        pass
    cv2.setNumThreads(S.cv_threads)
    if args.preview:
        run_stream(args.settings, args.camera[0], args.preview)
        return 0
    # One process, one thread per stream: a second Python with OpenCV and two more face models would cost the
    # 1 GB Pi about 100 MB. OpenCV lets go of the GIL while it works, so the streams still run side by side.
    failed = []

    def guard(camera):
        try:
            run_stream(args.settings, camera)
        except BaseException as e:  # a stream that can't run at all (a face model missing): end the process
            failed.append(f"{camera}: {e}")
            os.kill(os.getpid(), signal.SIGTERM)

    stop = threading.Event()

    def on_term(*_):  # systemd and camhub may both send SIGTERM: act on the first
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        stop.set()

    signal.signal(signal.SIGTERM, on_term)
    threads = [threading.Thread(target=guard, args=(c,), name=c, daemon=True) for c in args.camera]
    for t in threads:
        t.start()
    while not stop.is_set() and any(t.is_alive() for t in threads):
        stop.wait(1)
    if failed:
        print("; ".join(failed), flush=True)
    # Exit at once, threads and all: each ffmpeg sees its input close and ends its stream cleanly.
    os._exit(1 if failed or not stop.is_set() else 0)


class _Proxy:
    """S.<setting> is the calling thread's stream's setting."""

    def __getattr__(self, name):
        return getattr(_local.s, name)


_local = threading.local()
S = _Proxy()
if __name__ == "__main__":
    sys.exit(main())
