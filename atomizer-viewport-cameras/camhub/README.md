# camhub: one program for a Pi's cameras, its screen, YouTube and vision code

`camhub.py` owns a Pi's cameras (one or two) and feeds three kinds of consumer at the same time, without any of
them interrupting the others:

- **the unit's screen:** the full-screen live view, drawn straight to the display through DRM/KMS with no desktop
  (`../viewer/kiosk.sh` runs it as `viewport-viewer.service`);
- **YouTube:** one unlisted stream per camera, with every frame face-blurred on the Pi before it's encoded
  (`ytstream.py`);
- **local vision code:** any program on the Pi, as any user, reads the newest full-size frame or saves a still
  (`frameshare.py`).

It builds on option A of [borysgroup/streamingLambda PR 10](https://github.com/borysgroup/streamingLambda/pull/10)
([`option_a.py`](https://github.com/borysgroup/streamingLambda/blob/a560e92/experiments/frame-buffering/scripts/option_a.py)):
one picamera2 instance per camera, whose two ISP outputs serve everything. The face blurring, the timestamp, the
ffmpeg settings and the broadcast handling come from `livestream/device.py` on
[robot-arms PR 81](https://github.com/vertical-cloud-lab/robot-arms/pull/81) (`b45ba0e`).

| File | What it is |
|---|---|
| `camhub.py` | The program: cameras, screen, shared frames, and it starts and restarts the stream worker |
| `frameshare.py` | Shares a camera's newest frame through shared memory. Generic: nothing in it is about rePowder |
| `ytstream.py` | The stream worker: shared frames to face blur, timestamp, ffmpeg and RTMP, a thread per stream |
| `vision_example.py` | A short example of reading frames and stills |
| `front.toml` | Settings for the front viewport unit (HQ + Module 3 Wide, 5 in 800 × 480 HDMI panel) |
| `melt.toml` | Settings for the melt chamber unit (one Module 3, 720 × 1280 Touch Display 2) |
| `requirements*.txt` | The stream worker's venv: OpenCV and deface, the same versions as the panel Pi's stream |

## How it works

```
                      ┌ lores (tile size, XRGB) ──> the screen, 30 fps
camera ─> picamera2 ──┤
  (ISP)               └ main (full field, full size, YUV420) ─> /run/camhub/<name>.frames ─┬─> ytstream.py ─> YouTube
                                                    copied only while someone reads it     └─> your vision code
```

- **Each camera runs once,** at 30 fps in the sensor mode with its whole field of view (HQ 2028 × 1520, Module 3
  2304 × 1296), with two outputs from the ISP. The small one goes to the screen. The full-size one is copied into
  shared memory, but only while a program is reading it, so an idle feed costs nothing.
- **The streams are a separate process.** `camhub.py` starts `ytstream.py` (one process, a thread per stream) and
  restarts it, after 10 s, then longer, if it exits. It reads frames like any other program, so the Lambda, the
  network, YouTube or ffmpeg failing can never hold up a camera or the screen. A camera that fails or goes silent
  for 30 s makes `camhub.py` exit, and systemd starts it again. In the first 2 minutes after boot, a camera that
  fails to start makes it exit at once. The Pi 5 sometimes refuses a camera's first start after boot, and only a
  new process gets past that ([viewer README](../viewer/README.md#on-the-front-pi-23-december-camhub-and-the-restarts)).
- **The screen comes first.** On the front Pi, `camhub.py` runs on cores 0 and 1 (`screen.cpus`) and the streams
  on cores 2 and 3 (`youtube.cpus`), at nice 10 and with a higher OOM score, so the kernel's out-of-memory killer
  takes a stream before the screen.

## Reading frames from your own code

`frameshare.py` needs only numpy; with OpenCV it's much faster at turning frames into BGR. Any user can read.

```python
import sys
sys.path.insert(0, "/usr/local/lib/viewport-viewer")   # where kiosk.sh installs it; or copy frameshare.py
from frameshare import Reader

cam = Reader("hq")                  # the camera's name in the settings: front.toml has "hq" and "wide"
frame = cam.read()                  # the newest full-size frame, H x W x 3 uint8, B G R (OpenCV's order)
gray = cam.read(fmt="gray")         # the Y plane: grayscale, no conversion at all
print(cam.meta)                     # seq, time_ns (wall clock), width, height, age_s
cam.still("/tmp/hq.jpg")            # a still, from the running camera
```

Or from a shell: `python3 /usr/local/lib/viewport-viewer/frameshare.py hq still.jpg`.
`vision_example.py` does all of this and times a loop.

- **`read()` returns a frame taken after you asked** (it waits at most one camera frame, 33 ms), so a loop gets
  every frame up to 30 per second. `read(fresh=False)` returns the newest one already shared, without waiting.
- **Frames are the full field of view at the sensor mode's size, not the full 12 MP.** A 12 MP still would need the
  camera to switch modes, which would stop the screen and the streams, so camhub doesn't do it.
- **Speed on the front Pi:** with OpenCV (`/usr/local/lib/viewport-viewer/venv/bin/python`, or
  `sudo apt install python3-opencv`), BGR frames come at the camera's 30 fps. With numpy alone, BGR comes at about
  5 fps; the Y plane (`fmt="gray"`) at 30.
- **How it's safe to share:** `/run/camhub/<name>.frames` holds a header and three slots, each one whole frame in
  packed I420. camhub writes a frame into a slot nobody is reading, under a lock it never waits for, so a stuck
  reader can't hold the camera up. A reader holds a slot's lock only while it copies, and the kernel drops it if
  the reader dies. Readers ask for frames by writing the time into `/run/camhub/<name>.want`.
- **Reusing it elsewhere** (robot-arms, say): `frameshare.py` is self-contained. Call
  `Publisher(name, width, height).publish_i420(y, u, v)` from your camera loop when `wanted()` is true, and read
  with `Reader(name)` as above. Set `FRAMESHARE_DIR` if `/run/camhub` doesn't suit.

## YouTube streams

Each `[[youtube.stream]]` in the settings is one broadcast, made through the lab's streaming Lambda
(`vertical-cloud-lab/streamingLambda`) with the same `create` and `end` calls as robot-arms' `device.py`:

- **Titles:** the Lambda titles a broadcast `<title> stream <cam_name>, <time>` and files it in the playlist
  `<title> Livestreams Playlist`. Its `end` ends every live broadcast whose title contains `<title>`, so no title
  may appear inside another device's. The front unit's are `rePowder front HQ cam` and `rePowder front wide cam`.
  camhub refuses any name containing "atomizer", since the room camera's `end` would end it.
- **Unlisted** to start with (`youtube.privacy`).
- **A frame that wasn't blurred is never sent.** Two face detectors (deface's CenterFace and OpenCV's YuNet) check
  every frame sent, and whatever either finds is pixelated. If a detector can't load, the stream doesn't start; if
  blurring a frame fails, the frame is dropped. Detection isn't perfect. OpenCV's sample photos `lena.jpg` and
  `messi5.jpg` were run through the same path as a camera frame. Both detectors found and pixelated the main face in
  each, about 250 and 64 pixels tall in the 720p picture. YuNet also flagged one patch with no face in it. The faces
  in the distant crowd behind, 10 to 15 pixels tall, weren't found. People walking past a viewport are much closer
  than that.
- **A restart goes back to the same broadcast** if a frame went out less than 10 minutes before, so the link keeps
  working through a reboot. The broadcast, with its stream key, is kept in
  `/var/lib/private/viewport-viewer/broadcast-<camera>.json` (mode 600). Past 10 minutes, or if the broadcast keeps
  failing, it ends it and starts a new one.
- **The Lambda's URL** is in `/etc/viewport-viewer/lambda-url` (mode 600, root), which systemd hands to the service
  as a credential. It isn't in the settings, so the settings can be committed and reinstalled freely. To set it,
  pipe it in without printing it, e.g. from the panel Pi's robot-arms settings:

  ```bash
  { printf '%s\n' "$FRONT_CAM_PASSWORD"
    ssh panel-pi 'cd ~/picam-stream && python3 -c "import my_secrets_panel as s; print(s.LAMBDA_FUNCTION_URL)"'
  } | ssh front-pi "sudo -S -k -p '' sh -c 'umask 077; cat > /etc/viewport-viewer/lambda-url'"
  sudo systemctl restart viewport-viewer
  ```
- **The last frame sent** (blurred) is saved every 30 s as `/run/camhub/stream-<camera>.jpg`, to check over SSH.

### What the Pi 5 can afford

Face detection, not encoding, is what costs. On the front Pi (1 GB Pi 5), measured with nothing else running, one
HQ frame (960 × 720 picture) takes 248 ms of CPU in CenterFace and 115 ms in YuNet; a wide one (1280 × 720) about
0.27 s in all. With both cameras on the screen at 30 fps:

| Streams | Screen (each camera) | Streams sent | CPU (4 cores) | Memory available |
|---|---|---|---|---|
| none (viewer.py, before camhub) | 30.0 fps | – | 7 % | 561 MB |
| 5 fps, a process per stream | 18 fps | 1.5–1.9 fps | 95 % | 205 MB |
| 2 fps, one process, cores 2–3 | 27 fps | 1.4–1.7 fps | 68 % | 174 MB |
| **1 fps, one process, cores 2–3** | **29.8 fps** | **1.0 fps** | **43 %** | **182 MB** |

The last row is the mean of an hour with everything running (23 December, 00:43 to 01:44 UTC). Over that hour the
live view never fell below 29.4 fps, and memory available never below 145 MB. So the front unit streams 720p at 1 fps per camera (`front.toml`). A Pi with one camera, or more memory, can stream
faster: the panel Pi streams one camera at 1080p, 3 fps. To trade the other way, lower `resolution` (the
detectors then work on a smaller picture), or the detectors' sizes (`centerface_width`, `yunet_width`, which find
smaller faces the larger they are).

## Settings

See `front.toml`. Per camera: `name` (the feed's name), `sensor` (model or number), `label`, `fps`, `mode`
(sensor mode, `"2028:1520"`), `rot180`, `controls` (libcamera controls). Screen: `rotate` (for a panel on its side),
`labels`, `cpus`. YouTube: `privacy`, `resolution`, `fps`, `bitrate`, `cv_threads`, `cpus`, the face detectors'
sizes and thresholds, `mask_rects` and `strict_rects` (as in robot-arms' `my_secrets_example.py`), and one
`[[youtube.stream]]` per camera with `camera`, `title` and `cam_name` (and `rotation` for a camera on its side).

## Installing

On the Pi, from a checkout (or a copy of `atomizer-viewport-cameras/`):

```bash
cd atomizer-viewport-cameras/viewer
sudo bash kiosk.sh install --mode 800x480 --settings ../camhub/front.toml   # the front unit
```

This installs camhub into `/usr/local/lib/viewport-viewer/` with a venv (OpenCV and deface from PyPI, the rest from
Raspberry Pi OS) and the YuNet model (checked against its sha256), the settings as
`/etc/viewport-viewer/camhub.toml`, and `viewport-viewer.service`. `sudo viewport-kiosk status` shows the service
and camhub's last numbers; the [viewer README](../viewer/README.md) has the rest (back to the desktop, test card,
uninstalling). camhub logs once a minute: each camera's frame rate on the screen and shared, CPU, memory (PSS of
camhub and of the streams), temperature and throttling; the stream worker logs each stream's frame rate.

Testing without a camera, on any machine with PyQt5 or PyQt6:

```bash
QT_QPA_PLATFORM=offscreen FRAMESHARE_DIR=/tmp/fs python3 camhub.py --settings front.toml --fake --size 800x480 --screenshot shot.png
```
