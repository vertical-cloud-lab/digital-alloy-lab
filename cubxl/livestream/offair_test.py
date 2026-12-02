#!/usr/bin/env python3
"""Run the stream's whole pipeline off-air, into a local file, and measure it.

device.py's own start_stream() with the settings in my_secrets.py, but writing
FLV to a file instead of YouTube, so nothing calls the Lambda and no broadcast
is made. Meanwhile it reads picam_source.py's /status, takes a /still and a
/frame.jpg, and samples CPU and memory. Run on the Pi, with device.service
stopped (it needs the camera), using the picam venv:

    cd ~/ac-training-lab/src/ac_training_lab/picam
    venv/bin/python /path/to/offair_test.py --seconds 30 --out /tmp/offair
"""
import argparse
import json
import os
import sys
import time
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--seconds", type=float, default=30)
ap.add_argument("--out", default="/tmp/offair")
ap.add_argument("--picam", default=os.path.expanduser("~/ac-training-lab/src/ac_training_lab/picam"))
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
sys.path.insert(0, a.picam)
os.chdir(a.picam)
import device as d  # noqa: E402  (reads my_secrets.py; calls nothing)

if d.RESOLUTION in d.RESOLUTION_MAP:
    w, h = d.RESOLUTION_MAP[d.RESOLUTION]
else:
    w, h = (int(v) for v in d.RESOLUTION.split("x"))
flv = os.path.join(a.out, "offair.flv")
p1, p2 = d.start_stream(
    flv, w, h, d.CAMERA_ROTATION, d.FRAME_RATE, d.TIMESTAMP_OVERLAY,
    sensor_mode=d.SENSOR_MODE, pixelate_blocks=d.PIXELATE_BLOCKS, bitrate=d.BITRATE,
    codec=d.CAMERA_CODEC, x264_preset=d.X264_PRESET, max_bitrate=d.MAX_BITRATE,
    camera_source=d.CAMERA_SOURCE, still_port=d.STILL_PORT, still_size=d.STILL_SIZE,
    setup_overlay=d.SETUP_OVERLAY, setup_box=d.SETUP_BOX,
)
base = f"http://127.0.0.1:{d.STILL_PORT}"
tick = os.sysconf("SC_CLK_TCK")


def cpu_rss(pid):
    with open(f"/proc/{pid}/stat") as f:
        fields = f.read().rsplit(")", 1)[1].split()
    cpu = (int(fields[11]) + int(fields[12])) / tick  # utime + stime, s
    with open(f"/proc/{pid}/status") as f:
        rss = next(int(l.split()[1]) for l in f if l.startswith("VmRSS")) / 1024
    return cpu, rss


def fetch(path, dest=None, timeout=20):
    t = time.time()
    with urllib.request.urlopen(base + path, timeout=timeout) as r:
        body = r.read()
    if dest:
        with open(os.path.join(a.out, dest), "wb") as f:
            f.write(body)
    return body, time.time() - t


report = {"settings": {"size": f"{w}x{h}", "fps": d.FRAME_RATE, "camera": d.CAMERA_NUM,
                       "lens_position": d.LENS_POSITION, "sensor_mode": d.SENSOR_MODE,
                       "preset": d.X264_PRESET, "max_bitrate": d.MAX_BITRATE}}
try:
    time.sleep(8)  # camera start, exposure, and ffmpeg's first frames
    c0 = {p.pid: cpu_rss(p.pid) for p in (p1, p2)}
    t0 = time.time()
    still, ts = fetch("/still", "still.jpg")
    frame, tf = fetch("/frame.jpg", "frame.jpg")
    report["still"] = {"bytes": len(still), "seconds": round(ts, 2)}
    report["frame_jpg"] = {"bytes": len(frame), "seconds": round(tf, 3)}
    time.sleep(max(0.0, a.seconds - 8 - (time.time() - t0)))
    c1 = {p.pid: cpu_rss(p.pid) for p in (p1, p2)}
    dt = time.time() - t0
    for name, p in (("camera", p1), ("ffmpeg", p2)):
        report[name] = {"cpu_cores": round((c1[p.pid][0] - c0[p.pid][0]) / dt, 2),
                        "rss_mb": round(c1[p.pid][1])}
    status = json.loads(fetch("/status")[0])
    report["source_status"] = {k: status.get(k) for k in ("frames", "dropped", "fps", "stills",
                                                          "frame_jpegs", "meta")}
    with open("/sys/class/thermal/thermal_zone0/temp") as f:
        report["soc_c"] = int(f.read()) / 1000
finally:
    p2.terminate()
    p1.terminate()
    p2.wait(10)
    p1.wait(10)
size = os.path.getsize(flv) if os.path.exists(flv) else 0
report["flv"] = {"bytes": size, "mbit_s_over_run": round(8 * size / a.seconds / 1e6, 2)}
print(json.dumps(report, indent=1, default=str))
