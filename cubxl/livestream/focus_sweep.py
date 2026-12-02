#!/usr/bin/env python3
"""Sweep the lens of a Camera Module 3 and score sharpness over a region, with the stream's config.

Run on the Pi with the system python3 while nothing else holds the camera:
    python3 focus_sweep.py --camera 0 --region 0.10,0.30,0.45,0.62
Prints one line per lens position (dioptres) and the best one. Also tries continuous AF last.
"""
import argparse, json, time
import numpy as np
from libcamera import ColorSpace, controls
from picamera2 import Picamera2

ap = argparse.ArgumentParser()
ap.add_argument("--camera", type=int, default=0)
ap.add_argument("--region", default="0.10,0.30,0.45,0.62", help="x,y,w,h as fractions of the frame")
ap.add_argument("--positions", default="0.5,1,1.5,2,2.25,2.5,2.75,3,3.25,3.5,3.75,4,4.5,5,6")
ap.add_argument("--save", default=None, help="save a JPEG at the best position here")
a = ap.parse_args()

cam = Picamera2(a.camera)
cfg = cam.create_video_configuration(main={"size": (2304, 1296), "format": "YUV420"},
                                     lores={"size": (1280, 720), "format": "YUV420"},
                                     sensor={"output_size": (2304, 1296)},
                                     colour_space=ColorSpace.Sycc(), controls={"FrameRate": 10},
                                     buffer_count=4)
cam.configure(cfg)
cam.start()
time.sleep(1.5)
x, y, w, h = (float(v) for v in a.region.split(","))

def score():
    vals = []
    for _ in range(3):
        arr = cam.capture_array("main")  # YUV420 planar: first H rows are luma
        Y = arr[:1296, :2304].astype(np.float32)
        r = Y[int(y * 1296):int((y + h) * 1296), int(x * 2304):int((x + w) * 2304)]
        gx, gy = np.diff(r, axis=1), np.diff(r, axis=0)
        vals.append(1000 * np.sqrt((np.mean(gx * gx) + np.mean(gy * gy)) / 2) / max(r.mean(), 1))
    return float(np.median(vals))

res = []
for p in (float(v) for v in a.positions.split(",")):
    cam.set_controls({"AfMode": controls.AfModeEnum.Manual, "LensPosition": p})
    time.sleep(0.6)
    md = cam.capture_metadata()
    s = score()
    res.append((s, p))
    print(f"lens {p:5.2f} dpt (reported {md.get('LensPosition', 0):.2f})  sharpness {s:7.1f}", flush=True)
best = max(res)
print(f"best: {best[1]} dpt (sharpness {best[0]:.1f})")
cam.set_controls({"AfMode": controls.AfModeEnum.Continuous})
time.sleep(4)
md = cam.capture_metadata()
print(f"continuous AF settled at {md.get('LensPosition')} dpt, AfState {md.get('AfState')}, sharpness {score():.1f}")
if a.save:
    cam.set_controls({"AfMode": controls.AfModeEnum.Manual, "LensPosition": best[1]})
    time.sleep(0.8)
    cam.capture_file(a.save, name="main")
md = cam.capture_metadata()
print(json.dumps({k: md.get(k) for k in ("ExposureTime", "AnalogueGain", "Lux", "ColourTemperature", "ScalerCrop")}, default=str))
cam.stop(); cam.close()
