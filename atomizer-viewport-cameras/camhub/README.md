# camhub: one program for a Pi's cameras, its screen, YouTube and vision code

`camhub.py` owns a Pi's cameras (one or two) and feeds three kinds of consumer at the same time, without any of
them interrupting the others:

- **the unit's screen:** the full-screen live view, drawn straight to the display through DRM/KMS with no desktop
  (`../viewer/kiosk.sh` runs it as `viewport-viewer.service`). On the front unit it's picture-in-picture: the wide
  camera fills the screen and the HQ close-up is an inset, enlarged by a tap ([The screen](#the-screen-picture-in-picture));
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
| `locate.py` | Finds where a narrow camera's picture sits inside a wide one's, for the rectangle on the screen. Generic |
| `touch.py` | Reads taps from touchscreens, and nothing else. Generic |
| `ytstream.py` | The stream worker: shared frames to face blur, timestamp, ffmpeg and RTMP, a thread per stream |
| `vision_example.py` | A short example of reading frames and stills |
| `front.toml` | Settings for the front viewport unit (HQ + Module 3 Wide, 5 in 800 × 480 HDMI panel) |
| `melt.toml` | Settings for the melt chamber unit (one Module 3, 720 × 1280 Touch Display 2) |
| `requirements*.txt` | The stream worker's venv: OpenCV and deface, the same versions as the panel Pi's stream |
| `images/` | The screen's layout, rendered on a CI runner with test patterns and the housings' CAD renders |

## How it works

```
                      ┌ lores (screen size, XRGB) ──> the screen, 30 fps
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

## The screen: picture-in-picture

With `layout = "pip"` in `[screen]` (`front.toml`), the wide camera fills the 800 × 480 panel and the HQ close-up is
an inset. Rendered on a CI runner with the housings' CAD model of the 8 October set-up standing in for both cameras
(no camera pictures here, since the repo is public):

![The wide camera's view fills the screen; the HQ close-up is an inset at the bottom left, and a cyan rectangle on the wide picture marks what the close-up shows, around the landing spot](images/pip_layout_cad.png)

- **The wide picture fills the width, whole and undistorted:** 800 × 450 (16:9). It sits at the top, and the 30
  spare rows go under it, on the inset's side, so the inset covers as little picture as it can.
- **The HQ inset** is 240 × 180 in the bottom-left corner, 6 px from the edges (`corner`, `size` and `margin` in
  `[pip]`). Its border is a 2 px cyan line with a dark pixel on each side, which shows on a white or orange melt as
  well as in the dark ([check](images/outline_check.png)).
- **The rectangle** on the wide picture marks what the close-up shows, in the same color and style. Where it goes
  is found by matching the two pictures ([below](#placing-the-rectangle)).
- **Tap the inset** and the close-up fills the screen (640 × 480: its whole picture, 1:1), for focusing its lens by
  hand. A focus bar at the bottom shows how sharp the middle half is, against the sharpest since the tap: turn the
  lens for the longest bar. Tap anywhere to go back. After 3 minutes (`enlarge_s`) it goes back by itself.
- **If one camera fails** or stops sending frames, the other fills the screen with a short red note
  ([both cases](images/pip_one_camera_failed.png)). As before, a camera that stays failed for 30 s makes camhub exit,
  and systemd restarts it.
- **Unchanged:** each YouTube stream still sends its own camera's full picture, with no inset or rectangle. With
  one camera (`melt.toml`), or `layout = "tiles"`, the screen is as before: one camera fills it, two share it.

With test patterns, the inset's border against moving color bars; there is nothing to match, so no rectangle:

![Color bars fill the screen, and smaller color bars fill the inset at the bottom left](images/pip_layout_bars.png)

| The close-up enlarged by a tap | One camera failed |
|---|---|
| [![](images/pip_enlarged.png)](images/pip_enlarged.png) | [![](images/pip_one_camera_failed.png)](images/pip_one_camera_failed.png) |

### Bottom-left or bottom-right

![The three stack set-ups' wide views with the inset bottom-left (left column) and bottom-right (right column)](images/pip_corners.png)

This is each stack set-up in the [housings README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-147-20261222-2314/atomizer-viewport-cameras/housings/README.md#what-the-cameras-see),
with the inset in either corner. The positions of the landing spot, the plate's center and ends and the upper
sonotrode's end come from that model's `front_views.json`.

- **Neither corner covers the landing spot.** It is 99, 183 and 216 px from the bottom-left inset (8 Oct, training,
  6 Oct set-ups), and 204, 284 and 311 px from the bottom-right one. Neither covers the plate or the upper
  sonotrode's end.
- **Bottom-left covers the lower end of the stack** (the titanium booster and its flange) in all three set-ups.
- **Bottom-right covers only the chamber's floor and its ribs,** and the corner that the LED ring already cuts off
  (the housings README: "nothing there matters").

So bottom-right hides less. `corner = "bottom-right"` in `front.toml` moves it there; it stays bottom-left until
someone has compared the real picture.

### Placing the rectangle

`locate.py` finds where the HQ's picture sits inside the wide one. It shrinks the HQ picture and slides it over the
wide picture (at 400 × 225), at 9 sizes from 0.8 to 1.25 times `scale` (0.167: the HQ with its 16 mm lens shows a
sixth of the wide camera's width), and scores each place by zero-mean normalized cross-correlation, so the two
cameras' different exposure and white balance don't matter. numpy's FFT does the sliding.

- **When:** 3 s after start (once both cameras' exposure has settled), every minute (`match_every_s`), and 1.5 s
  after the HQ's picture changes and then holds still, as when its tilt is moved. A match took 0.09 s of one core
  on the runner, in a background thread at nice 10, so the screen and the cameras go first.
- **Only a confident match shows:** a score of at least 0.6 (`min_score`), at least 0.08 better than anywhere half
  a rectangle or more away (a blank or repeating scene scores the same in many places), and enough detail in the
  HQ's picture (a contrast of at least 4 of 255: a dark chamber has less). A best match at the smallest or largest
  size tried is rejected too, since then `scale` is wrong or the match is. A new place must be found twice, a second
  apart, before the rectangle moves there.
- **Otherwise the rectangle is hidden,** or the box set by hand is shown: `box = [x, y, w, h]` in `[pip]`, as
  fractions of the wide picture. With `marker = "auto"` the box shows whenever matching isn't confident; with
  `"manual"` it always shows, and nothing is matched. `/run/camhub/marker.json` holds the last match, its box
  included, so a good match can be copied into the settings before a run makes matching hard (a glowing melt).
- **Tested on the CAD renders** of the three set-ups: confident in all three (scores 0.92, 0.76 and 0.83).
  Through the rectangle, the landing spot falls 5, 11 and 3 px from where it really is on the 800 px picture. Also
  rejected, as they should be: a dark or blank HQ picture, noise, the HQ picture upside down, and the color bars
  above. Pairing the HQ picture of one set-up with the wide picture of another, 5 of 6 pairs were rejected; the
  sixth matched a plate that looks alike. A real pair always shows the same scene.

### How far off the rectangle can be

The two cameras sit side by side, 24 mm apart (the HQ's lens 13 mm toward 9 o'clock, the Wide's 11 mm toward
3 o'clock), so each sees things at a different distance shifted by a different amount. The rectangle is right for
the distance of what the match locked onto, normally the plate and the stream around the landing spot, which fill
the close-up. Anything nearer or farther sits sideways from where the rectangle puts it by f × b × |1/Z − 1/Z_match|,
with f ≈ 341 px per radian (the Wide's 2.75 mm lens on the 800 px picture) and b = 24 mm:

| Set-up (HQ to landing spot) | 25 mm nearer | 25 mm farther | 50 mm nearer | 50 mm farther | far away |
|---|---|---|---|---|---|
| 8 Oct (231 mm) | 4 px | 3.5 px | 10 px | 6 px | 35 px |
| Training (165 mm) | 9 px | 6.5 px | 22 px | 11.5 px | 50 px |
| 6 Oct (158 mm) | 10 px | 7 px | 24 px | 12.5 px | 52 px |

- The rectangle is 126 to 158 px wide, so within 25 mm of the landing spot it is off by less than 10 px, under a
  tenth of its width.
- **It is off most if the match locks onto something far behind the landing spot** (the chamber's back wall, if
  the plate is dark): up to 35 to 52 px, about a third of its width.
- Tilting the HQ also moves its lens up or down by a few millimeters, which adds up to about a third of these
  numbers vertically at the steepest tilts.
- A box set by hand is right only at the distance it was set for, in the same way.

### Touch

- **camhub reads taps itself** (`touch.py`), straight from `/dev/input`; the service has the `input` group for
  it. It opens only touchscreens (absolute X and Y, a touch button, and not a touchpad), never a keyboard or a
  mouse. Qt's own input stays off (`QT_QPA_EGLFS_DISABLE_INPUT=1`) and tty1's keyboard stays muted, so a keyboard
  still reaches nothing.
- **A tap is a touch shorter than 0.8 s that moves less than 5 % of the screen.** Resting a finger or a palm on the
  screen, or wiping it, does nothing, and taps within 0.4 s of a change are ignored. Only the two taps above do
  anything: on the inset (with a finger's width to spare), and anywhere on the enlarged close-up.
- **The front Pi's touch panel** is a `QDtech MPI5001` on USB. If taps land in the wrong place, `touch_swap_xy`,
  `touch_invert_x` and `touch_invert_y` in `[screen]` turn its axes.
- **Tested on the runner** with a virtual touchscreen and keyboard (uinput): a tap came through at the right
  place; a long press, a swipe and key presses did nothing; unplugging the touchscreen was noticed.

### On the front Pi, 23 December

Installed at 02:12 UTC with `kiosk.sh install --mode 800x480 --settings ../camhub/front.toml`, after the restart
tests above, with both streams on. camhub found the touch panel (`touch: reading taps from QDtech MPI5001`), which
reports 0 to 800 by 0 to 480, the panel's own pixels.

| | Side by side (before) | Picture-in-picture (after) |
|---|---|---|
| Live view, HQ | 27.9–28.8 fps (camera 28.1–29.1) | 29.5–29.7 fps (camera 29.9–30.0) |
| Live view, wide | 28.6–29.0 fps (camera 29.0–29.5) | 29.7 fps (camera 29.9) |
| camhub (screen and cameras) | 53 % of one core, 105–115 MB | 61 % of one core, 110–111 MB |
| Whole Pi | 45–46 % of 4 cores | 47 % of 4 cores |
| Memory available | 208–213 MB | 196–217 MB |
| Temperature | 56–57 °C, not throttled | 56–57 °C, not throttled |

Both are minutes from the same boot, with the streams at 1 fps. The cameras ran a little under 30 fps before
because the lab was dark: in low light the cameras lengthen their exposure. Memory is camhub's PSS, from its own
log.

- **At first the inset showed only 24 to 25 of the HQ's 30 frames a second,** because only the wide camera's
  frames repainted the screen and the HQ's arrive in between. Now either camera's new frame repaints it: 29.5 to
  29.7 fps for both. That costs camhub 61 % of one core instead of 47 %.
- **With the close-up enlarged**, camhub took 42 % of one core and showed 29.8 of the HQ's 30 frames a second.
- **Taps, injected into the touch panel's input device over SSH** (nobody was at the Pi): a tap on the inset
  enlarged the close-up, a tap on it went back, and taps elsewhere did nothing. The close-up went back by itself
  180 s after a tap. A finger on the panel hasn't been tried yet, so it's still unconfirmed that its axes match the
  screen's (if not, see the touch settings above).
- **A match took 0.38 to 0.45 s** on the screen's two cores at nice 10, with everything running (the CAD pictures
  above, copied to the Pi; same results as on the runner). Once a minute, that is under 1 % of a core.
- **Real pictures couldn't be matched yet:** both cameras saw a dark lab (mean brightness 16 of 255, at 19:12
  local time), so matching said "too little detail" and the rectangle stayed hidden, as it should. Check it with
  the chamber lit: `/run/camhub/marker.json` and the `marker:` lines in the journal say what it found.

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
- **A restart goes back to the same broadcast** if a frame went out less than 10 minutes before and YouTube doesn't
  say it has ended, so the link keeps working through a reboot. The broadcast, with its stream key, is kept in
  `/var/lib/private/viewport-viewer/broadcast-<camera>.json` (mode 600). Past 10 minutes, or if the broadcast has
  ended or keeps failing, it ends it and starts a new one. See [below](#is-the-broadcast-still-live).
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

### Is the broadcast still live?

YouTube can end a broadcast while video still reaches it, and nothing on the Pi's side shows it. On 23 December
every live broadcast on the streaming channel ended, the front and panel Pis' three at 08:22:19 to 08:22:23 UTC, and
the Pis went on sending video to them with healthy logs. So [`ytlive.py`](ytlive.py) reads the broadcast's public
watch page from the Pi, as a browser does. That needs no credentials and no change to the Lambda, uses none of
the channel's API quota, and works for unlisted broadcasts (not private ones: their page needs a login).

| The page says | `ytlive.check()` | The stream |
|---|---|---|
| `isLive`, or `isLiveNow` in `liveBroadcastDetails` | live | keeps it |
| an `endTimestamp` | ended | replaces it, if a second check 30 s later agrees |
| "unavailable", and oEmbed answers 404 | ended (gone) | the same |
| `isUpcoming` | waiting | keeps it: it's waiting for video |
| anything else: no network, an HTTP error, a "confirm you're not a bot" page, a private video | unknown | keeps it |

- **Before going back to a saved broadcast** after a restart, the stream checks it. A failed check keeps it.
- **While streaming,** a thread checks every 3 minutes (`live_check_sec`). When two answers in a row, 30 s apart,
  say it has ended, the stream stops sending to it and asks the Lambda for a new broadcast. The screen and the
  shared frames come from camhub, another process, so they carry on. The log says
  `Replaced broadcast <old>, which had ended, with broadcast <new>`.
- **Requests for new broadcasts are spaced out** (`ytlive.Pacer`). A request the Lambda refuses, or one whose
  broadcast ends within an hour, makes the next request wait 10 min, then 20, 40 and 80, then every 2 h
  (`create_retry_sec`, `create_retry_max_sec`). The count is kept in `pacer-<camera>.json` next to the broadcast
  state, so restarts don't reset it. Delete that file and restart the stream to ask again at once. A request that
  never reached the Lambda (no network) doesn't count, and is tried again within 30 s to 5 min. Before, a refused
  stream asked every 5 min. Each `create` makes four write calls to YouTube's API (a stream key, a broadcast,
  binding the two, a playlist entry), against the channel's shared daily quota.
- **What a check costs:** one page, 333 kB over gzip (1.3 MB unpacked), in 0.6 to 0.9 s. With two streams that's
  about 0.3 GB a day for the front Pi. Parsing it left the stream worker 27 MB larger on the front Pi until
  `ytlive.py` gave glibc's freed memory back after each check (`malloc_trim`).
- **From a GitHub runner** the same page asks the visitor to sign in to prove it isn't a bot, which reads as
  unknown, so only check from the Pis.
- **No Lambda change is needed.** If one is wanted later, a `status` action that returns the broadcast's
  `lifeCycleStatus` from `liveBroadcasts.list` would be the authoritative answer, and would cover private broadcasts
  too, but every check would then cost quota.

`ytlive.py` uses only the standard library and has nothing rePowder-specific in it. The panel Pi's `device.py` uses
it through [`../panel-stream/device-live-check.patch`](../panel-stream/README.md). To check broadcasts by hand on a
Pi: `python3 ytlive.py VIDEO_ID ...`. Tests, off the Pi: `python3 test_ytlive.py` (the `ytstream.py` cases need
numpy, OpenCV and requests).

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
`labels`, `cpus`, `layout` (`"tiles"` or `"pip"`), `touch` and the touch panel's axes (`touch_swap_xy`,
`touch_invert_x`, `touch_invert_y`). Picture-in-picture, `[pip]`: `main` and `inset` (camera names), `corner`, `size`,
`margin`, `color`, `marker` (`"auto"`, `"manual"` or `"off"`), `box`, `scale`, `match_every_s`, `min_score` and
`enlarge_s`. YouTube: `privacy`, `resolution`, `fps`, `bitrate`, `cv_threads`, `cpus`, the face detectors'
sizes and thresholds, `mask_rects` and `strict_rects` (as in robot-arms' `my_secrets_example.py`), the broadcast
check (`live_check_sec`, 180, or 0 for none; `live_confirm_sec`, 30; `create_retry_sec`, 600;
`create_retry_max_sec`, 7200), and one `[[youtube.stream]]` per camera with `camera`, `title` and `cam_name` (and
`rotation` for a camera on its side).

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

`--fake-image wide=wide.png --fake-image hq=hq.png` shows still pictures instead of color bars (the rectangle needs
pictures that match), and `--tap 2:0.15,0.8` acts as if the screen were tapped 2 s in, 15 % across and 80 % down
(the inset). `images/make_images.py` makes the pictures in `images/` this way, from the housings' CAD renders.
