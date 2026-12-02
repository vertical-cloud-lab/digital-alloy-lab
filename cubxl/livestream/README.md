# CubXL deck camera livestream

The CubXL's wide-angle deck camera (camera 0, a Camera Module 3 Wide, `imx708_wide`) streams to
YouTube around the clock from the CubXL Pi ([#314](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/314)).

**Watch:** [CubXL deck cam Livestreams Playlist](https://www.youtube.com/playlist?list=PLb_VmuQE5kgA)
on the BYU VCL Hardware Streams channel. Link the playlist rather than a single broadcast: every
restart (one every 8 h, plus any after a fault) ends the broadcast and starts a new one, and the
new one is filed in the playlist. The first broadcast, from 2026-12-02 14:57 UTC, was
[`nKPeHGhsPIc`](https://www.youtube.com/watch?v=nKPeHGhsPIc).

![A frame pulled back from the live YouTube broadcast, 2026-12-02 14:59:40 UTC](img/2026-12-02-youtube-frame.jpg)

*A frame pulled back from the YouTube broadcast itself (itag 232, 1280x720) with yt-dlp on the Pi,
on 2026-12-02. The burned-in clock is lab time (MST); it was fetched 8 s after the clock's time.*

## How it works

The framework is the lab's picam stream, in its newest form: the OT-2 lid camera's Pi 5 variant
from [byu-vcl PR #234](https://github.com/vertical-cloud-lab/byu-vcl/pull/234), with the watchdog
from [streamingLambda](https://github.com/vertical-cloud-lab/streamingLambda/tree/876cf33/pi).

- `device.service` runs `device.py` (the Acceleration Consortium's
  [picam client](https://github.com/AccelerationConsortium/ac-training-lab/tree/main/src/ac_training_lab/picam)
  with the lab's changes). At start it asks the
  [streaming Lambda](https://github.com/vertical-cloud-lab/streamingLambda) to end the previous
  "CubXL deck cam" broadcast and create a new one, then streams to it.
- `picam_source.py` owns camera 0. It sends the 1280x720 frames raw (yuv420) to ffmpeg, which
  does the only H.264 encode (libx264; the Pi 5 has no hardware encoder) and pushes RTMP to
  YouTube. While it runs it also serves, on `127.0.0.1:8081` only: `/still` (2304x1296 JPEG, the
  full field of view), `/frame.jpg` (the latest stream frame) and `/status` (JSON: frames,
  drops, fps, focus scores, exposure).
- `deckcam.service` (the CubXL's MJPEG viewer on `127.0.0.1:8743`) used to open camera 0 itself
  while someone watched. Now, while the stream runs, it takes its frames from the stream:
  `/stream.mjpg`, `/snapshot.jpg` and `/still.jpg` all work, and `/status` shows
  `"source": "stream"`. With the stream stopped it opens the camera itself, as before.
- `stream-watchdog.timer` runs `stream-watchdog.sh` every minute. It restarts the stream if the
  RTMP socket's `bytes_acked` stops growing or the unit has failed (at most 6 restarts a day), and
  turns Wi-Fi off and on after 10 min without a connection. On this Pi it **never reboots**
  (`MAX_REBOOTS_PER_DAY=0` in `/etc/default/stream-watchdog`).
- `stream-rotate.timer` restarts the stream (not the Pi) at 05:00, 13:00 and 21:00 lab time, so
  every broadcast stays well inside YouTube's 12 h archive limit.

## Files

| File | Source | Changed for the CubXL |
|---|---|---|
| `device.py`, `picam_source.py`, `device.service.in`, `my_secrets_example.py` | byu-vcl `e420ee3`, `ot2-overhead-camera/lid-mount/camera/stream/` | `CAMERA_NUM`, `LENS_POSITION`, `X264_THREADS`; `/frame.jpg`; `Nice=5`, `OOMScoreAdjust=500`; the CubXL's settings |
| `stream-rotate.service`, `.timer` | byu-vcl `dab3d0d`, same folder | restarts `device.service` instead of rebooting |
| `stream-watchdog.sh`, `.service`, `.timer` | streamingLambda `876cf33`, `pi/` | unchanged; `stream-watchdog.default` sets no reboots |
| `deckcam/deckcam.py` | byu-vcl `e40753a`, `cubos/deck-camera/` | follows the stream (`--stream-url`, `/still.jpg`); `deckcam/stream.conf` sets the URL |
| `no-ipv4-acd.conf` | streamingLambda `876cf33`, `pi/` (byu-vcl has the same) | applies to `wlan0` only (eth0 and eth1 are the EZstat and OT-2 links) |
| `wifi-powersave-off.conf` | new | Wi-Fi power save off on `wlan0` |
| `install.sh` | new | installs all of the above on the Pi |
| `offair_test.py`, `focus_sweep.py` | new | the checks run before going live |

Commit `5fadbf5` holds the copied files unchanged, so `git diff 5fadbf5 -- cubxl/livestream`
shows exactly what changed for the CubXL.

## Settings, and why

All are in `my_secrets.py` on the Pi (`my_secrets_example.py` here, with a comment on each):

- **Camera 0, the whole deck**, the same view as deckcam. Camera 1, beside the capper, stays free
  for the run tools.
- **720p at 10 fps, x264 `veryfast`, capped at 2.5 Mbit/s, 2 encoder threads.** The Pi has 1 GB of
  RAM and also runs CubOS, the OT-2 link and the EZstat link. It averages about 0.9 Mbit/s.
- **Sensor mode 2304:1296**: the full field of view, 2x2 binned. Without it, libcamera can pick the
  1536x864 mode, which is a centre crop.
- **Fixed focus at 1.0 dioptre** (about 1 m). A sweep over the deck on 2026-12-02 scored
  sharpest at 0.5 to 1.0 (71.0 and 68.7), falling to 55 at 2.0 and 38 at 6.0; 1.0 favours the
  vial caps, which stand above the deck. Fixed, so the lens doesn't hunt when the gantry passes.
- **Public**, like the lab's other stream cams, and **lab-time clock** burned in, top left.

## Operating it

On the CubXL Pi. The unit's journal contains the stream key: the `Streaming to:` line and the
Lambda's `create` response. Never paste journal lines into an issue, PR or Actions log without
masking it:

```bash
systemctl status device.service --no-pager -n 0          # state only, no journal lines
journalctl -u device.service -o cat -n 40 --no-pager | sed -E 's#rtmps?://[^ "]*#<rtmp>#g'
curl -s http://127.0.0.1:8081/status                     # frames, drops, fps, focus, exposure
cat /run/stream-watchdog.state                           # "<RTMP bytes acked> <stalled checks>"
```

**Stills of camera 0 while it streams.** `rpicam-still --camera 0` fails with "Device or resource
busy" (the stream holds the camera), so take them from the stream instead:

```bash
curl -s -o still.jpg http://127.0.0.1:8081/still        # 2304x1296, about 0.1 s
curl -s -o frame.jpg http://127.0.0.1:8081/frame.jpg    # 1280x720, the stream frame
curl -s -o still.jpg http://127.0.0.1:8743/still.jpg    # via deckcam; works with the stream stopped too
```

From a runner, `ssh <pi> 'curl -s http://127.0.0.1:8081/still' > still.jpg`.

**Change a setting:** edit `~/ac-training-lab/src/ac_training_lab/picam/my_secrets.py` (keep it
mode 600), then `sudo systemctl restart device.service`. That ends the broadcast and starts a new
one in the playlist. To stream unlisted, set `PRIVACY_STATUS = "unlisted"`; earlier broadcasts keep
their privacy until changed in YouTube Studio.

**Stop for a while:** `sudo systemctl stop device.service`. The watchdog and the rotation leave a
stopped unit alone, and it starts again at the next boot. `sudo systemctl disable --now
device.service` keeps it off across reboots. A stop doesn't end the YouTube broadcast (it shows
as offline); the next start ends it.

**Update or reinstall:** copy this folder to the Pi, then from a runner
`printf '%s\n' "$CUBXL_PI_PASSWORD" | ssh <pi> 'bash <folder>/install.sh'` (on the Pi itself,
`bash install.sh` and type the sudo password). It is idempotent, backs up any file it replaces
to `<file>.bak-<date>`, and starts nothing except a deckcam restart. Then
`sudo systemctl restart device.service`.

## Known limitations

- **Camera 0 is busy while streaming.** The byu-vcl run tools' per-step stills on camera 0
  (`rpicam-still --camera 0` in `run_with_camera_capture.py`) will fail. They don't stop a run,
  and camera 1 still works (checked live). Either stop `device.service` for the run, or change
  the tool to fetch `http://127.0.0.1:8081/still` when it answers. That change belongs in byu-vcl
  and wasn't made here.
- **Memory.** The stream uses about 270 MB (ffmpeg 150, `picam_source.py` 83, `device.py` 31) of
  the Pi's 990 MB. This kernel boots with `cgroup_disable=memory`, so a systemd `MemoryMax=`
  would do nothing. Instead `OOMScoreAdjust=500` makes the kernel kill the stream before CubOS if
  memory runs out, and the stream then restarts on its own.
- **The broadcast changes at every restart**, three times a day and after any fault: link the
  playlist.
- **During a Wi-Fi outage over 20 min** the watchdog logs "reboot budget exhausted ... holding off"
  every minute instead of rebooting. That is deliberate on this Pi.
- **Fixed focus.** Things much nearer the lens than half a metre, such as the gantry head, are
  soft. `LENS_POSITION = "continuous"` switches to autofocus, which may hunt.

## Set-up record, 2026-12-02 (UTC)

- **Survey.** Read every issue, PR and comment about live streaming in this repo and byu-vcl, and
  the streamingLambda Pi scripts. The newest framework is the Pi 5 picam variant on byu-vcl PR
  #234: raw yuv420 to one libx264 encode, `picam_source.py` holding the camera
  ([borysgroup/streamingLambda#9](https://github.com/borysgroup/streamingLambda/issues/9), option
  A), and the streamingLambda watchdog.
- **The Pi before:** Pi 5, 1 GB, Debian 13 (trixie). Two `imx708_wide` cameras, deckcam on
  camera 0 (idle), no stream units, Wi-Fi only.
- **14:43, packages.** `apt-get install ffmpeg python3-picamera2 fonts-dejavu-core git
  python3-venv` installed ffmpeg 7.1.5, python3-picamera2 0.3.39, python3-simplejpeg 1.8.1 and
  libcamera0.8, and upgraded libcamera-ipa 0.7.1 → 0.8.0, libpisp 1.5.0 → 1.8.0 and
  rpicam-apps 1.12.0 → 1.15.0. deckcam and camera 1 were checked again after the upgrade.
- **Client.** Sparse clone of `AccelerationConsortium/ac-training-lab` (picam folder only) into
  `~/ac-training-lab`; `device.py` and `picam_source.py` replaced by this folder's copies (the
  upstream `device.py` is kept as `~/device.py.bak-2026-12-02`); venv with `requests`.
- **Lambda URL.** Copied into `my_secrets.py` (mode 600) Pi to Pi from the atomizer-room stream
  cam's `my_secrets.py`, through an SSH pipe, without printing it.
- **Focus sweep** (`focus_sweep.py`): results above.
- **Off-air tests** (`offair_test.py`: the real pipeline into a local file, no broadcast), 30 s:

  | x264 threads | camera process | ffmpeg | frames, dropped | fps | upload |
  |---|---|---|---|---|---|
  | default (6) | 0.32 cores, 86 MB | 0.55 cores, 203 MB | 286, 2 | 10.02 | 0.81 Mbit/s |
  | 2 | 0.27 cores, 86 MB | 0.38 cores, 155 MB | 285, 0 | 9.97 | 0.83 Mbit/s |

  `/still` took 0.09 s (675 kB) and `/frame.jpg` 0.006 s; the SoC was at 48 °C.
- **Installed** with `install.sh`; deckcam patched (backup `~/deckcam/deckcam.py.bak-2026-12-02`).
- **14:57, live.** The first start created `nKPeHGhsPIc` and the new
  "CubXL deck cam Livestreams Playlist". The YouTube API reported it live and public from
  14:57:26.
- **Checked live, 14:59 to 15:02:**
  - A frame pulled from YouTube (above).
  - One RTMP socket, `bytes_acked` growing about 0.95 Mbit/s, and the watchdog's state agreeing,
    with 0 stalls.
  - 1665 frames, 0 dropped, 10.0 fps.
  - The whole unit used 0.62 of one core (of 4). Load 0.9, SoC 46 °C, not throttled, 452 MB
    available.
  - deckcam's MJPEG, snapshot and still came from the stream.
  - `rpicam-still --camera 1` worked; `--camera 0` was busy, as expected.

## Changes on the Pi, and rollback

Installed by `install.sh`:

- `/etc/systemd/system/`: `device.service`, `stream-watchdog.{service,timer}`,
  `stream-rotate.{service,timer}` (all enabled), `deckcam.service.d/stream.conf`
- `/usr/local/bin/stream-watchdog.sh`, `/etc/default/stream-watchdog`
- `/etc/NetworkManager/conf.d/no-ipv4-acd.conf`, `wifi-powersave-off.conf`
- `~/ac-training-lab` (picam client, venv, `my_secrets.py`), `~/deckcam/deckcam.py`
- packages: see the set-up record

To undo it all (the packages can stay):

```bash
sudo systemctl disable --now device.service stream-watchdog.timer stream-rotate.timer
cd /etc/systemd/system && sudo rm device.service stream-watchdog.service stream-watchdog.timer \
  stream-rotate.service stream-rotate.timer deckcam.service.d/stream.conf
sudo rm /usr/local/bin/stream-watchdog.sh /etc/default/stream-watchdog
sudo rm /etc/NetworkManager/conf.d/no-ipv4-acd.conf /etc/NetworkManager/conf.d/wifi-powersave-off.conf
sudo nmcli general reload conf
cp ~/deckcam/deckcam.py.bak-2026-12-02 ~/deckcam/deckcam.py
sudo systemctl daemon-reload && sudo systemctl restart deckcam.service
```
