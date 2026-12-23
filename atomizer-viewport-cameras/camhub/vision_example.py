#!/usr/bin/env python3
"""Read a camera's newest full-size frame while camhub keeps the screen and the streams going.

Any program on the Pi can do this, as any user: frameshare.py needs only numpy (OpenCV makes it faster). Copy
frameshare.py next to your code, or add camhub's folder to the path as below.

    python3 vision_example.py hq           # the front unit's HQ camera; "wide" is the Module 3
"""
import sys
import time

sys.path.insert(0, "/usr/local/lib/viewport-viewer")  # where kiosk.sh installs camhub and frameshare.py
from frameshare import Reader, feeds  # noqa: E402

name = sys.argv[1] if len(sys.argv) > 1 else "hq"
print("feeds on this Pi:", ", ".join(feeds()) or "none")
cam = Reader(name)

frame = cam.read()  # the newest frame: H x W x 3 uint8, B, G, R (OpenCV's order)
print(f"{name}: {frame.shape[1]}x{frame.shape[0]}, frame {cam.meta['seq']}, {cam.meta['age_s'] * 1000:.0f} ms old")

gray = cam.read(fmt="gray")  # the Y plane: grayscale for free
print(f"mean brightness {gray.mean():.1f} of 255")

meta = cam.still(f"/tmp/{name}-still.jpg")  # a still on request, from the running camera
print(f"saved /tmp/{name}-still.jpg (frame {meta['seq']})")

t0, n = time.monotonic(), 0
while time.monotonic() - t0 < 5:  # a vision loop: every read is a frame newer than the last
    frame = cam.read()
    n += 1
print(f"{n / (time.monotonic() - t0):.1f} frames per second read for 5 s")
