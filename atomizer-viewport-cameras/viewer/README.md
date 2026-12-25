# Viewport camera viewer

Puts each viewport unit's camera picture full screen on the unit's own display, from boot on, so the operator sees
the plate next to the window ([PR 189](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/189)'s design).
`viewer.py` records and streams nothing. [camhub](../camhub/README.md), which `kiosk.sh --settings` runs in its
place, also streams each camera to YouTube and shares its frames with vision code on the Pi. The front unit runs
camhub since 23 December.

- [`viewer.py`](viewer.py) shows one or two cameras with picamera2 and PyQt5 (or PyQt6). With two cameras it puts
  them side by side on a landscape panel, or one above the other on a portrait panel.
- [`kiosk.sh`](kiosk.sh) makes it a system service that owns the display from boot, with no desktop and nobody
  logged in, so automatic login can be off. See [Without the desktop](#without-the-desktop-kiosksh).
- [`install.sh`](install.sh), the older way, makes it a systemd user service inside the desktop, so it needs
  automatic login. It needs no root, installs no package, and writes only to `~/.config` and `~/.local/share`.

This is what the front unit's 5 in panel should look like, with test patterns standing in for the cameras (rendered
on a CI runner, not on the Pi):

![Two tiles on the 800 x 480 panel: the HQ at 4:3 on the left, the Module 3 Wide at 16:9 on the right](images/test_front_800x480.png)

- **Each tile shows its camera's whole field of view at 30 fps.** That means the HQ's 2028 × 1520 sensor mode and
  the Module 3's 2304 × 1296 mode. Left to choose for itself, libcamera would pick the cropped high-speed modes
  for a picture this small.
- **A tile shows a red note** if its camera is missing, fails to open, or stops sending frames.
- **It restarts itself** if a camera fails or sends nothing for 30 s: the viewer exits and systemd starts it again
  5 s later.
- **A camera that wasn't there at boot stays missing.** Cameras are only found at boot, so after plugging one in,
  power the Pi off and on again.

## Plugging in

**Power the Pi off before plugging or unplugging any ribbon cable.**

| Unit | Pi | Cameras | Display | Viewer settings |
|---|---|---|---|---|
| **Front** (round port, looks down at the plate) | `FRONT_CAM_*` (`tag:rpi-5-6ktj`, called the HMI Pi until 22 December), the one the 5 in HDMI panel is on. It already has the panel's 800 × 480 settings. | HQ Camera M12 and Camera Module 3 Wide, one in each CAM/DISP port | 5 in HDMI panel, on **HDMI1**: the micro-HDMI port further from the USB-C socket. It takes 5 V from one of the Pi's USB ports. | `--cameras imx477 imx708` (HQ on the left) |
| **Left** (door sight glass, side view of nozzle and plate) | not chosen yet | Camera Module 3 Wide in **CAM/DISP 0** | Touch Display 2 (5 in) in **CAM/DISP 1**, with its red 5 V lead on GPIO pin 2 and black on pin 6 | `--rotate 90` or `270` (the panel is 720 × 1280, portrait) |
| **Top** (furnace lid window) | not chosen yet | HQ Camera (C/CS) with the 16 mm lens in **CAM/DISP 0** | Waveshare 2.8 in DSI in **CAM/DISP 1** | `--rotate 90` or `270` (480 × 640, portrait) |

- **Cables.** The Pi 5's two CAM/DISP connectors are the narrow 22-pin kind. The cable in a camera's box is
  the 15-pin one for older Pis, so a Pi 5 needs a
  [Standard–Mini camera cable](https://www.raspberrypi.com/products/camera-cable/) (200, 300 or 500 mm). Raspberry Pi's
  [camera install guide](https://www.raspberrypi.com/documentation/accessories/camera.html#install-a-raspberry-pi-camera)
  shows which way the contacts face. The Touch Display 2 comes with its own Pi 5 cable, and Raspberry Pi's
  [guide](https://www.raspberrypi.com/documentation/accessories/touch-display-2.html) covers it and its power lead.
  A Pi 5 detects the Touch Display 2 by itself. The Waveshare panel also needs a line in `config.txt`, which the
  set-up run adds.
- **Power.** Use a 27 W (5 V, 5 A) USB-C supply for each Pi. This matters most for the front unit, which runs two
  cameras and powers the panel from a USB port. On a 3 A supply, the Pi limits all its USB ports together to 600 mA.
- **Network.** Each Pi has to be on the network. It rejoins the tailnet by itself once it boots. If you move the front
  Pi's SD card into the 4 GB Pi, the panel settings and the tailnet identity go with it.
- **Label each Pi** with its unit, and say in the PR which is which.

## Setting it up

Once the Pi is on the tailnet with its cameras in, a `@claude` run does this from CI, using the Pi's variables in
CLAUDE.md (here, `FRONT_CAM_*` for the front unit):

```bash
P="$FRONT_CAM_USERNAME@$FRONT_CAM_HOSTNAME"
ssh "$P" 'bash -s' < ../bench/2026-11-13-display/probe.sh          # cameras, display, read-only
ssh "$P" 'mkdir -p /tmp/vpv && cat > /tmp/vpv/viewer.py' < viewer.py
ssh "$P" 'cat > /tmp/vpv/install.sh' < install.sh
ssh "$P" 'bash /tmp/vpv/install.sh --cameras imx477 imx708 --labels "Plate (HQ)" "Chamber (wide)"'
ssh "$P" 'WAYLAND_DISPLAY=wayland-0 XDG_RUNTIME_DIR=/run/user/$(id -u) grim -o HDMI-A-2 -' > panel.png   # what the panel shows
```

`install.sh` copies `viewer.py` to `~/.local/share/viewport-viewer/`, so `/tmp/vpv` can go afterwards. Running it
again replaces the settings, and `bash install.sh --uninstall` removes it all. Other options:

- `--no-blanking` (for `install.sh`): stops the desktop blanking the screen after 10 minutes without input. It does
  what Raspberry Pi Configuration's *Screen Blanking: off* does for that user: it deletes the `swayidle` line from
  `~/.config/labwc/autostart`, keeping a copy of the old file. The installer reports whether blanking is on.
- `--rot180 imx708`: turns one camera's picture upside down, for a camera mounted that way.
- `--control ExposureTime=2000 --control AnalogueGain=1.0`: fixes the exposure instead of leaving it automatic,
  for example if the glow of the melt makes the picture pump.
- `python3 viewer.py --help` lists the rest.

On the Pi: `systemctl --user status viewport-viewer` shows its state, and `journalctl --user -u viewport-viewer`
shows its log, with each camera's measured frame rate once a minute. `systemctl --user stop viewport-viewer` frees
the cameras (for `rpicam-still`, say) until the next boot or `start`.

Frames from these cameras stay off the issue tracker unless someone asks for them, since this repo is public.

## Without the desktop: `kiosk.sh`

`kiosk.sh` (22 December) runs the viewer as a system service, `viewport-viewer.service`, so the panel comes back by
itself after a power cut with automatic login off:

- **Qt draws straight to the display through DRM/KMS** (its `eglfs` platform), so no desktop or compositor runs.
  Qt sets the panel's mode itself (`--mode 800x480` writes it to `/etc/viewport-viewer/kms.json`), so kanshi isn't
  needed. Everything it uses was already on the Pi: no new packages.
- **It runs as a throwaway unprivileged user** (systemd's `DynamicUser`, with the `video` and `render` groups for
  the cameras and the display).
- **A keyboard gets nowhere.** The service takes tty1 in place of its login prompt and brings it to the front, and
  Qt switches tty1's keyboard off (`K_OFF`), so Ctrl+Alt+F2–F6 and Ctrl+Alt+Del do nothing. It conflicts with
  `getty@tty1` and with the display manager (lightdm), so neither starts at boot. The serial console on the
  debug UART still asks for a password, as before.
- **Automatic login is raspi-config's job**: `sudo raspi-config nonint do_boot_behaviour B3` turns it off for
  the desktop and tty1, `B4` turns it back on. With the service on, it makes no difference to what the panel
  shows. It does matter to the network: see the check below.

```bash
P="$FRONT_CAM_USERNAME@$FRONT_CAM_HOSTNAME"
ssh "$P" 'mkdir -p /tmp/vpv'
for f in viewer.py kiosk.sh ../bench/2026-11-13-display/testcard.py; do ssh "$P" "cat > /tmp/vpv/${f##*/}" < "$f"; done
ssh "$P" "sudo -S -k -p '' bash /tmp/vpv/kiosk.sh install --mode 800x480 --cameras imx477 imx708" <<< "$FRONT_CAM_PASSWORD"
```

**For camhub** (the live view, a YouTube stream per camera and shared frames; see its
[README](../camhub/README.md)), copy both folders and give `--settings` in place of the cameras:

```bash
tar -C .. -cf - viewer camhub | ssh "$P" 'rm -rf /tmp/vp && mkdir -p /tmp/vp && tar -C /tmp/vp -xf -'
ssh "$P" "sudo -S -k -p '' bash /tmp/vp/viewer/kiosk.sh install --mode 800x480 --settings /tmp/vp/camhub/front.toml" <<< "$FRONT_CAM_PASSWORD"
```

The streams start once `/etc/viewport-viewer/lambda-url` holds the lab's streaming Lambda URL (the camhub README
says how to pipe it in without printing it). Until then camhub runs the live view and the shared frames only.

`install` also copies the script to `/usr/local/sbin/viewport-kiosk`, which then switches over SSH:

| Command (with `sudo`) | What it does |
|---|---|
| `viewport-kiosk desktop` | **The way back to the desktop**: stops the viewer, keeps it from starting at boot, and starts lightdm and tty1's login prompt. Automatic login stays as raspi-config set it. |
| `viewport-kiosk kiosk` | The live view again, now and at every boot (stops the desktop) |
| `viewport-kiosk test-card [WxH]` | A test card (800 × 480 by default) instead of the cameras, until `live` or the next boot |
| `viewport-kiosk live` | Back to the cameras |
| `viewport-kiosk capture out.png` | Saves the picture the Pi is sending to the panel (FFmpeg's `kmsgrab`) |
| `viewport-kiosk status` | The service, lightdm, tty1, automatic login, the display mode, and the viewer's log |
| `viewport-kiosk uninstall` | Removes all of it (with camhub's venv, settings, Lambda URL and stream state) and starts the desktop and tty1's login prompt again |

`journalctl -u viewport-viewer` shows the viewer's log (screen size, cameras, frame rate once a minute).

**At boot, the service ends the boot splash itself** (`plymouth quit`), as display managers do, rather than
waiting for it to end. With lightdm still enabled, lightdm's own `Conflicts=plymouth-quit.service` can keep the
usual end-of-boot `plymouth-quit` from running, so a service that waits would wait forever. The copy installed on
the front Pi on 22 December still waits; this was found after its reboot, and is untested on a Pi.

**Before installing, `kiosk.sh` checks the network.** With nobody logged in, a network connection that is set to
one user only, or keeps its Wi-Fi password in a user's keyring, never comes up. `kiosk.sh` refuses to install
then, and says how to make the connection system-wide. The check was added after the front Pi failed to come
back (below). That wasn't the reason, though: with automatic login off, the network came up after each power cycle
(23 December, below).

### Why Qt's eglfs, and not cage or linuxfb

- **cage** would need two more packages and a logind session for the user. It also uses the panel's preferred
  mode, which is 1024 × 768 here (the panel has no EDID), and has no setting to change that.
- **Qt's `linuxfb` on DRM** (`QT_QPA_FB_DRM=1`) is fixed to `/dev/dri/card0` in Qt 5.15. On a Pi 5 that is the
  V3D GPU, which has no display outputs (the display is `card1`), so it fails.
- **Qt's `linuxfb` on `/dev/fb0`** works, but in 16-bit color (the console's RGB565) with no vsync.
- **Qt's `eglfs`** works in 24-bit color with vsync, and takes the mode from `kms.json`. It costs more memory,
  since it loads Mesa's GL driver: on the front Pi, with the HQ camera at 30 fps, the viewer took 146 MB (PSS)
  and 17 % of one core, against 89 MB and 11 % with `linuxfb` on `/dev/fb0`.

### On the front Pi, 22 December

**Installed with automatic login still on, then rebooted: the Pi didn't come back.** After the reboot at
23:07:45 UTC it was still off the tailnet 20 minutes later, when this was written. Without SSH, it can't be
checked from here whether the service ran.

Before that reboot, the service worked when started by hand:

- **Display:** Qt set 800 × 480 at 60 Hz on HDMI-A-2 (pixel clock 29.73 MHz, the kernel's `video=` timing),
  XRGB8888.
- **Test card:** the picture the Pi sent to the panel ([`images/kiosk_testcard_capture_800x480.png`](images/kiosk_testcard_capture_800x480.png),
  captured with `viewport-kiosk capture`) matched `testcard.py`'s card pixel for pixel.
- **Camera:** the HQ (`imx477`) ran at 30 fps in its full-field 2028 × 1520 mode. The tile for the Module 3
  Wide (`imx708`) said it wasn't found, since it isn't plugged in.
- **Keyboard and sessions:** tty1 was in front with its keyboard off (`K_OFF`). There were no sessions on the
  Pi's seat, and the viewer ran as a dynamic user with the `video` and `render` groups.

**Memory on the 1 GB Pi:**

| State | Available (of 990 MB) | All processes (PSS) | Viewer (PSS) |
|---|---|---|---|
| Desktop with automatic login, no viewer | 484 MB | 415 MB | – |
| Desktop plus the viewer in it (Wayland), the old way | 460 MB | 491 MB | 117 MB |
| Desktop stopped, viewer on eglfs (tty1's autologin session still open) | 591 MB | not measured | 146 MB |
| Service only, after a power cycle, nobody logged in (23 December, both cameras) | 561 MB | not measured | 168 MB |
| camhub with both streams (23 December, below) | 145–196 MB | not measured | 88 MB, plus 298 MB for the stream worker |

The desktop's largest parts were labwc (63 MB), the taskbar (36 MB), xdg-desktop-portal-wlr (32 MB), Raspberry
Pi Connect's screen sharing (wayvnc, 30 MB, plus 16 MB for `rpi-connectd`), PipeWire (38 MB) and the desktop
file manager (16 MB). Without the desktop, Raspberry Pi Connect can still give a shell, but not the screen.

**What's on the Pi now** (all on the SD card): `/etc/systemd/system/viewport-viewer.service` (enabled),
`/etc/viewport-viewer/kms.json`, `/usr/local/lib/viewport-viewer/` (`viewer.py`, `testcard.py`) and
`/usr/local/sbin/viewport-kiosk`. Automatic login is still on for the desktop and tty1. Nothing else changed.

**To get the Pi back** (someone at the Pi):

1. **Look at the panel first.** The HQ camera's live picture on the left half and a red "no camera 'imx708'
   found" on the right means the service is fine and only the network is missing. The Raspberry Pi boot splash
   probably means the service is waiting for the splash to end (see "At boot" above): the copy on the Pi has
   that bug, and `kiosk.sh` here now ends the splash itself. Console text or a black panel
   means the boot stopped somewhere else.
2. **Plug in Ethernet**, if there's a port nearby. If the problem is a Wi-Fi connection that waits for a login,
   a wired connection should come up without one, and the Pi rejoins the tailnet.
3. **Or switch the service off from the SD card.** Power the Pi off, put the card in any computer, and on its
   small boot partition (`bootfs`) add ` systemd.mask=viewport-viewer.service` to the end of the one line in
   `cmdline.txt`. The Pi then boots to the desktop with automatic login, as it did before 22 December.

Then comment `@claude` in PR 258, so a run can find what kept it off the network, fix it, and take the mask out of
`cmdline.txt`.

### On the front Pi, 23 December: camhub, and the restarts

Sterling power-cycled the Pi on 22 December. It came back from both power cycles, but not from either
`systemctl reboot`. That rules out the network waiting for a login (automatic login is off now) as the cause.

**camhub runs the front unit now.** It was installed with `--settings ../camhub/front.toml`. Both cameras are on
the panel at 30 fps, and each has its own YouTube stream: `rePowder front HQ cam` and `rePowder front wide cam`,
unlisted, 720p at 1 fps, face-blurred on the Pi. Vision code on the Pi can read each camera's full-size frames.

**An hour with everything running** (00:43 to 01:44 UTC, camhub's and the stream worker's per-minute logs):

| | HQ (imx477) | Wide (imx708) |
|---|---|---|
| Camera | 29.8–30.0 fps | 29.8–30.0 fps |
| Live view | 29.5–30.0 fps, mean 29.8 | 29.4–30.0 fps, mean 29.8 |
| YouTube stream (720p) | 1.00 fps every minute; slowest frame 0.91 s | 1.00 fps every minute; slowest frame 0.99 s |

CPU use was 41–46 % of the four cores. Of the 990 MB, 145–196 MB was available: camhub took 86–96 MB (PSS) and the
stream worker 297–301 MB. The Pi ran at 55.6–60.0 °C and never throttled, and no stream restarted. At 00:53, 01:29
and 01:45 UTC, each broadcast's live playlist was gaining a 2 s segment about every 2 s. That was checked with
yt-dlp through the Pi's network, since YouTube asks the runner to sign in.

**Restarts: four `systemctl reboot`s in a row came back, each in 47 to 48 s.** Each brought back the network, the
live view and both streams (01:51 to 02:03 UTC). A bare reset at 01:45 (sysrq `b`, which skips the shutdown) came
back too. After each reboot:

- **The saved console log (ramoops) shows the kernel's whole shutdown:** all 140 devices, then
  `reboot: Restarting system`, 0.7 s after systemd's last step. The guard never had to step in.
- **Both streams went back to their broadcasts,** so their links kept working, and YouTube took them.

**So the earlier failures weren't reproduced, and their cause is unknown.** The journal was kept in RAM then, so
they left no record. Since then, automatic login has been turned off, the desktop no longer runs, and camhub has
replaced viewer.py. If a reboot hangs again:

- **In the kernel's shutdown:** the hook resets the Pi 60 s after systemd's last step, or the hardware watchdog does
  2 min after. After the next boot, the console log of the hang is in `/var/lib/systemd/pstore/`.
- **Earlier, in a service:** the persistent journal has it (`journalctl -b -1`). systemd gives up on a stuck service
  after 90 s (20 s for camhub) and carries on.
- **After the reset, in the boot firmware:** nothing can reset the Pi then, and the panel stays black. It needs a
  power cycle. The bare reset at 01:45 showed that the boot after a reset works.

**One problem found: the wide camera's first start after boot sometimes fails.** At 3 of the 5 boots on 23
December, and with viewer.py at the power-cycle boot on 22 December, the kernel refused the Module 3 Wide's first
start, 11 s after boot (`rp1-cfe 1f00128000.csi: Failed to start media pipeline: -32`). Retrying in the same
process failed every time, but a new process started it. camhub used to wait 30 s before restarting, which blanked
the wide tile and held up both streams. Now, in the first 2 minutes after boot, it exits at once and systemd starts
it again. At the fourth reboot the start failed at 11 s, and both cameras were running by 18 s.

**What changed on the Pi on 23 December, and how to undo it.** The camhub files match this branch. Copies of the
two boot files from before the change are next to them, as `*.bak-2026-12-23`.

| Change | Why | Undo |
|---|---|---|
| `/etc/systemd/journald.conf.d/60-persistent.conf`: `Storage=persistent`, `SystemMaxUse=200M` | Raspberry Pi OS keeps the journal in RAM only (`/usr/lib/systemd/journald.conf.d/40-rpi-volatile-storage.conf`), so a failed restart left no log | `sudo rm` the file, `sudo systemctl restart systemd-journald`, `sudo rm -r /var/log/journal` |
| ` watchdog.stop_on_reboot=0` at the end of `/boot/firmware/cmdline.txt` | Raspberry Pi OS already runs the hardware watchdog (systemd's `RuntimeWatchdogSec=1m`, `RebootWatchdogSec=2m`), but the kernel's reboot stops it before shutting down the devices, so a hang there never recovered. With this, the watchdog resets the Pi about 2 min after a stuck reboot. | Take the word out (or copy `cmdline.txt.bak-2026-12-23` back) and reboot |
| `dtoverlay=ramoops-pi5,total-size=0x40000,record-size=0x8000,console-size=0x20000` at the end of `/boot/firmware/config.txt` | Keeps the kernel's console log in RAM across a reset that doesn't cut the power. `systemd-pstore` saves it at the next boot, in `/var/lib/systemd/pstore/`, so a reboot that hangs in the kernel leaves evidence. | Delete the line (or copy `config.txt.bak-2026-12-23` back) and reboot |
| `/usr/lib/systemd/system-shutdown/viewport-reboot-guard` | Runs as the last step before the kernel's reboot. It logs each device's shutdown to that console log, and resets the Pi with sysrq `b` if the kernel hasn't done so 60 s later | `sudo rm` it |
| camhub: `/usr/local/lib/viewport-viewer/` (camhub's files, `venv/` with OpenCV and deface, the YuNet model), `/etc/viewport-viewer/camhub.toml`, `/etc/viewport-viewer/lambda-url` (mode 600), `/var/lib/private/viewport-viewer/` (each stream's broadcast, with its key, mode 600) and `viewport-viewer.service` | The program itself | `sudo viewport-kiosk uninstall` removes all of it. To go back to the plain live view, run `kiosk.sh install --mode 800x480 --cameras imx477 imx708` |
| Picture-in-picture (02:12 UTC): `layout = "pip"` and a `[pip]` section in `/etc/viewport-viewer/camhub.toml`, `locate.py` and `touch.py` in `/usr/local/lib/viewport-viewer/`, and the `input` group for `viewport-viewer.service` | The wide camera fills the panel with the HQ as an inset, and a tap on the inset enlarges it ([camhub README](../camhub/README.md#the-screen-picture-in-picture)). camhub reads taps from the touch panel itself and never opens a keyboard | Side by side again: `layout = "tiles"` in `/etc/viewport-viewer/camhub.toml`, then `sudo systemctl restart viewport-viewer`. No taps: `touch = false` |

Nothing else changed. Raspberry Pi Connect is still on: its shell works, but its screen sharing (`rpi-connect-wayvnc`,
a user service of the Pi's login user) restarts every few seconds, since there's no desktop left to share.
`systemctl --user disable --now rpi-connect-wayvnc` as that user would stop it.

### On the melt chamber Pi, 23 December

The melt chamber Pi (`MELT_CAM_*`, `tag:rpi-5-c3po`) is a 4 GB Pi 5 with a Camera Module 3 (`imx708`, the standard
lens) and the 5 in Touch Display 2 (720 × 1280, portrait). It runs Raspberry Pi OS trixie, with libcamera 0.8.0 and
picamera2 0.3.39. Sterling had installed `kiosk.sh` with `viewer.py` (`--labels "Melt chamber"`) and turned
automatic login off.

**libcamera 0.8.0 dropped the `PixelArraySize` property**, so `viewer.py` failed to start the camera there.
`viewer.py` and camhub now read the active area's size from `PixelArrayActiveAreas` when `PixelArraySize` is
missing (`pixel_array_size()`). Read on this Pi's IMX708:

| Property | libcamera 0.8.0 |
|---|---|
| `PixelArraySize` | gone |
| `PixelArrayActiveAreas` | `[(16, 24, 4608, 2592)]` |
| `PixelArrayArea` | `(0, 0, 4640, 2658)`: border pixels included, so not a stand-in (`pick_mode` would pick the 14 fps mode) |
| `ScalerCropMaximum` | `(0, 0, 0, 0)` until the camera is configured, then `(16, 24, 4608, 2592)` |
| Sensor modes' `crop_limits` | offset by the active area: `(16, 24, 4608, 2592)` for 2304 × 1296, where older versions give `(0, 0, …)` |

Neither program depends on `ScalerCropMaximum` or sets a crop. picamera2 0.3.39 reads each mode's `crop_limits`
from the `ScalerCrop` control after configuring that mode, and `pick_mode` compares only widths and heights. Both
pick 2304 × 1296 (56 fps max) on 0.8.0, as before. The panel Pi runs libcamera 0.7.2.

**camhub runs this Pi now, with its stream off.** It was installed with `--settings ../camhub/melt.toml`. The live
view runs at 30 fps (704 × 396, across the middle of the portrait panel), and the camera's full-size frames are
shared as `melt` (`frameshare.Reader("melt")`). The stream is `rePowder melt chamber cam`, unlisted, 720p at 1 fps.
A face-blurred frame taken through it showed no people, screens or whiteboard (the camera was facing the ceiling,
later something dark on the bench).

**The stream is off because YouTube refused it.** When the stream asked the streaming Lambda for a broadcast,
YouTube answered `403: User has too many live or scheduled broadcasts` (02:15 UTC, twice). That limit belongs to the
Lambda's channel (BYU VCL Hardware Streams, per streamingLambda's CLAUDE.md), which every lab stream shares. The
Lambda's `end` ends only live broadcasts, so broadcasts that were created but never received video stay scheduled
(powder-doser issue 226 found one camera that had made 55). Each refused attempt also leaves an unused stream key on the
channel and uses some of its shared API quota, and the stream retries every 5 minutes, so it stays off until the
channel has room. The Lambda's URL is kept on the Pi as `/etc/viewport-viewer/lambda-url.off` (mode 600). To turn
the stream on:

```bash
sudo mv /etc/viewport-viewer/lambda-url.off /etc/viewport-viewer/lambda-url
sudo systemctl restart viewport-viewer
```

**This Pi needs an Active Cooler.** It has no fan, and sits at 68–70 °C with only the live view. Since YouTube
refused the stream, the stream's whole pipeline was run into `/dev/null` instead, with the stream worker's settings,
cores (2–3) and priority (`ytstream.py`'s shared frames, two face detectors, timestamp and libx264). Nothing left the
Pi, and no frame was saved:

| On the bench, 23 December | CPU (4 cores) | Temp. | Throttled | Live view | Stream |
|---|---|---|---|---|---|
| `viewer.py`, live view only | 7 % | 68–70 °C | no | 30 fps | – |
| camhub, live view only | 7–8 % | 69–71 °C | no | 30.0 fps | – |
| camhub + the stream at 1 fps, 8 min | 21 % | 80–83 °C | not quite: 80 °C is where it starts | 29.5–29.7 fps | 1.0 fps |
| camhub + the stream at 5 fps, 4 min | 63 % | 84–87 °C | yes, within a minute: 1.5 GHz | 29.6 fps | 3.1 fps |

Memory isn't a concern: 3.6 GB of 4 GB stays available with camhub alone (camhub 176–179 MB PSS), and the stream
worker takes about 230 MB more. A frame takes about 0.26 s through the two face detectors at full clock, so even
with a cooler the stream tops out at about 3 fps. `melt.toml` streams at 1 fps until the cooler is fitted, and the
melt chamber will be warmer than the bench.

**ffmpeg now ends when its video does** (`-shortest` in `ytstream.py`). During the first run of this test, an ffmpeg
whose worker had already exited kept encoding the stream's silent audio track at full speed, taking about a core and
holding the Pi at 84–86 °C. Its video input had closed, but the silent audio never ends. The stream worker leaves
its ffmpeg that way whenever it exits with `os._exit`, and on a live stream that ffmpeg also keeps the stream key
busy. With `-shortest`, ffmpeg exits 0.2 s after its input closes.

**A `systemctl reboot` came back** (03:04:49 UTC, once the changes below were in): the Pi was off SSH for 26 s.
Afterwards `watchdog.stop_on_reboot` read 0 and ramoops was on. The journal had kept the previous boot, through
systemd's last shutdown step. camhub had the camera running 9 s after boot, and the live view was at 30 fps,
68 °C, with 3.7 GB available. The camera started on the first try.

**What changed on this Pi on 23 December, and how to undo it.** The camhub files match this branch.

| Change | Undo |
|---|---|
| camhub in place of `viewer.py`: `/usr/local/lib/viewport-viewer/` (camhub's files, `venv/` with OpenCV and deface, the YuNet model), `/etc/viewport-viewer/camhub.toml` (`melt.toml`), an empty `/etc/viewport-viewer/lambda-url`, `/etc/viewport-viewer/lambda-url.off` (the Lambda's URL, mode 600), and `viewport-viewer.service` running camhub | The plain live view again: `sudo bash kiosk.sh install --labels "Melt chamber"`. `sudo viewport-kiosk uninstall` removes all of it |
| `/etc/systemd/journald.conf.d/60-persistent.conf` (`Storage=persistent`, `SystemMaxUse=200M`), as on the front Pi | `sudo rm` it and `sudo systemctl restart systemd-journald` |
| ` watchdog.stop_on_reboot=0` at the end of `/boot/firmware/cmdline.txt`, from the next boot | Copy `cmdline.txt.bak-2026-12-23` back |
| `dtoverlay=ramoops-pi5,total-size=0x40000,record-size=0x8000,console-size=0x20000` at the end of `/boot/firmware/config.txt`, from the next boot | Copy `config.txt.bak-2026-12-23` back |
| `/usr/lib/systemd/system-shutdown/viewport-reboot-guard`, the front Pi's shutdown hook ([`reboot-guard.sh`](reboot-guard.sh)) | `sudo rm` it |

To put the same protections on another Pi: copy `reboot-guard.sh` to
`/usr/lib/systemd/system-shutdown/viewport-reboot-guard` (mode 755), and make the other three changes above.
`~/picam-stream` (robot-arms' stream, without settings) is as it was.

### All three Pis, 25 December: is the broadcast still live?

On 23 December every live broadcast on the streaming channel ended, and the front and panel Pis went on sending
video to theirs. Now each stream checks its broadcast's public page before going back to it and every 3 minutes,
and replaces one that has ended ([camhub's README](../camhub/README.md#is-the-broadcast-still-live)). The panel Pi's
`device.py` got the same change as a patch ([`../panel-stream/`](../panel-stream/README.md)).

**What changed on each Pi, and how to undo it.** The files match this branch.

| Pi | Change | Undo |
|---|---|---|
| Front | `ytlive.py` added and `ytstream.py` replaced in `/usr/local/lib/viewport-viewer/`. The old `ytstream.py`, from before `-shortest` (`4ec15fc`), is kept as `ytstream.py.bak-2026-12-25`. `/usr/local/sbin/viewport-kiosk` is this branch's `kiosk.sh` (it now installs `ytlive.py`). Only the stream worker was restarted, three times; the screen ran throughout | `cd /usr/local/lib/viewport-viewer && sudo cp ytstream.py.bak-2026-12-25 ytstream.py && sudo rm ytlive.py`, then restart the stream worker: `sudo pkill -f '^/usr/local/lib/viewport-viewer/venv/bin/python -u /usr/local/lib/viewport-viewer/ytstream.py'` (camhub starts it again 10 s later) |
| Melt chamber | The same files. Its stream is still off (`lambda-url.off`), so nothing was restarted | The same, without the restart |
| Panel | `~/picam-stream/device.py` patched (original kept as `device.py.bak-2026-12-25`) and `ytlive.py` next to it. `picam-stream@panel.service` restarted three times | `cd ~/picam-stream && cp device.py.bak-2026-12-25 device.py && rm ytlive.py`, then `sudo systemctl restart picam-stream@panel` |

New files appear when they're needed: `pacer-<camera>.json` next to each stream's broadcast state (front and melt
chamber: `/var/lib/private/viewport-viewer/`; panel: `~/picam-stream/pacer-panel.json`), after a refused request
or a broadcast that ended, and `broadcast-<camera>.json.ended` when a broadcast is retired.

**Restarting only the stream worker left two ffmpegs running on the front Pi.** Its worker dated from before
`-shortest`, so when I stopped it at 07:45 UTC, its two ffmpegs went on running without their video, as on the melt
chamber Pi on 23 December, and kept pushing to the same stream keys as the new worker's. CPU went from 45 % to
65 %, and the streams fell to 0.7 and 0.9 fps out. I stopped the two at 08:08. From the next minute both streams
sent 1.0 fps again at 43–44 % CPU. The workers started since then have `-shortest`, and stopping them left no
ffmpeg behind.

**Tested on the Pis** (25 December, 07:45 to 08:14 UTC). No live broadcast was ended except the test's own, and
nothing was deleted.

- **Front:** after each restart of the stream worker, both streams checked their saved broadcasts
  (`YouTube: live, live since 2026-12-24T01:43:4x`), went back to them, and the watch found them live 60 s later.
  The screen stayed at 29.7–30.0 fps. The two broadcasts from 23 December read as ended at 08:22:22 and 08:22:23 UTC.
- **Panel:** the same after each service restart.
- **Panel, with a second, test stream** titled `rePowder panel live-check test` (unlisted, faces blurred, 720p at
  3 fps). It borrowed the camera through `device.py`'s pause file, so the panel's own stream sent its "camera in
  use" card for those 8 minutes and its broadcast stayed live. The test title can't match any other stream's in the
  Lambda's `end`.
  1. Its saved broadcast was `UXyH7QXzEOk` (ended at 08:22:19 UTC on 23 December), "last frame sent 463 s ago",
     as the panel Pi's was that afternoon. Two checks 30 s apart said it had ended, and it asked for a new
     broadcast.
  2. Restarted while that new broadcast was still waiting for video, it went back to it (`YouTube: waiting`), and
     the broadcast went live 10 s after video started.
  3. I ended that broadcast through the Lambda's `end`, under the test title, while video still reached it. The
     watch found it ended, confirmed it 30 s later, and a new broadcast replaced it, live on YouTube 73 s after the
     first one ended.
  4. I stopped the test stream and ended its second broadcast the same way. Both test broadcasts read as ended,
     and the panel's stream took its camera back. The Lambda also made a playlist,
     `rePowder panel live-check test Livestreams Playlist`, for the two.
  5. Started at 1 fps, the test stream's camera gave no frames within `device.py`'s 5 s wait, so the test ran at the
     panel's own 3 fps. That's `device.py` as it was; the patch doesn't touch the camera.
- **Melt chamber, with nothing streamed:** `ytstream.py`'s own code against the real YouTube page and a fake Lambda
  on the Pi. A saved link to `UXyH7QXzEOk` was checked twice and replaced; with the fake Lambda refusing, the second
  request waited for the pacer (5 s in the test, so it went quickly); and with YouTube unreachable, the saved
  broadcast was kept.

**On the front Pi with everything running:**

| Front Pi, 25 December (UTC) | Screen, each camera | Streams | CPU (4 cores) | Stream worker (PSS) | Memory available |
|---|---|---|---|---|---|
| 07:21–07:41, before the change | 29.8–30.0 fps | 1.0 fps | 45–46 % | 298 MB | 216–220 MB |
| 08:09–08:10, with the check | 29.9–30.0 fps | 1.0 fps | 43–44 % | 324–325 MB | 175–179 MB |
| 08:14–08:16, with the memory fix | 28.7–29.4 fps | 1.0 fps | 37–39 % | 307–309 MB | 202–203 MB |

The extra 27 MB was memory glibc kept after parsing a page; `ytlive.py` now gives it back after each check
(`malloc_trim`). In the last row the cameras themselves ran at 29.0–29.8 fps, as they do when the lab is dark and
they lengthen their exposure. The Pi stayed at 52–55 °C, with no throttling.

## What has been tested (`install.sh`, 28 November)

Only on a CI runner, so far: no Pi, no camera and no labwc.

- **Drawing, under PyQt5 5.15 and PyQt6 6.12.** Raspberry Pi OS installs PyQt5 alongside picamera2. With test
  patterns, the layouts come out right on 800 × 480 with two cameras, 1280 × 720, 720 × 1280 with `--rotate 90`,
  480 × 640 with `--rotate 270`, and 480 × 800 with two cameras stacked.
- **The camera code, against a stand-in for picamera2.** The stand-in has the real IMX477 and IMX708 sensor-mode
  lists.
  - The viewer picks 2028 × 1520 and 2304 × 1296, and matches cameras by model in the order given.
  - A missing camera gets a note in its tile, and the viewer keeps running.
  - A camera that is busy, or stops sending frames, makes the viewer exit with status 1.
  - `SIGTERM` stops it cleanly.
- **`install.sh`, under a real systemd user manager**, with a virtual X display:
  - The service starts with no `DISPLAY` in its environment and finds the display itself.
  - Started before the display exists, it waits for it.
  - After `kill -9`, systemd starts it again.
  - Arguments with spaces, quotes, `$` and `%` reach the viewer unchanged.
  - `--uninstall` removes everything.

This run fixed one bug the test found: without a window manager the window didn't go full screen, and the second
tile was cut off. On the Pi, labwc handles full screen anyway.

**Likely snag on the Pi:** Raspberry Pi OS doesn't install Qt 5's Wayland plugin (`qtwayland5`), so PyQt5 will draw
through Xwayland. The viewer looks for both displays. If the journal says Qt can't connect to a display,
`sudo apt install qtwayland5` gives it the Wayland route.
