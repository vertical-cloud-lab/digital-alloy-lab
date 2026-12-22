# Viewport camera viewer

Puts each viewport unit's camera picture full screen on the unit's own display, from boot on, so the operator sees
the plate next to the window ([PR 189](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/189)'s design).
It records nothing and streams nothing. Streaming to YouTube is a later step.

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
  Qt switches tty1's keyboard off (`K_OFF`), so Ctrl+Alt+F1–F6 and Ctrl+Alt+Del do nothing. It conflicts with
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

`install` also copies the script to `/usr/local/sbin/viewport-kiosk`, which then switches over SSH:

| Command (with `sudo`) | What it does |
|---|---|
| `viewport-kiosk desktop` | **The way back to the desktop**: stops the viewer, keeps it from starting at boot, and starts lightdm and tty1's login prompt. Automatic login stays as raspi-config set it. |
| `viewport-kiosk kiosk` | The live view again, now and at every boot (stops the desktop) |
| `viewport-kiosk test-card [WxH]` | A test card (800 × 480 by default) instead of the cameras, until `live` or the next boot |
| `viewport-kiosk live` | Back to the cameras |
| `viewport-kiosk capture out.png` | Saves the picture the Pi is sending to the panel (FFmpeg's `kmsgrab`) |
| `viewport-kiosk status` | The service, lightdm, tty1, automatic login, the display mode, and the viewer's log |
| `viewport-kiosk uninstall` | Removes all of it and starts the desktop and tty1's login prompt again |

`journalctl -u viewport-viewer` shows the viewer's log (screen size, cameras, frame rate once a minute).

**At boot, the service ends the boot splash itself** (`plymouth quit`), as display managers do, rather than
waiting for it to end. With lightdm still enabled, lightdm's own `Conflicts=plymouth-quit.service` can keep the
usual end-of-boot `plymouth-quit` from running, so a service that waits would wait forever. The copy installed on
the front Pi on 22 December still waits; this was found after its reboot, and is untested on a Pi.

**Before installing, `kiosk.sh` checks the network.** With nobody logged in, a network connection that is set to
one user only, or keeps its Wi-Fi password in a user's keyring, never comes up. `kiosk.sh` refuses to install
then, and says how to make the connection system-wide. The check was added after the front Pi failed to come
back (below). A network that waits for a login is the most likely reason for that, but it hasn't been confirmed.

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
23:07:45 UTC it was off the tailnet for the rest of the run (at least 30 minutes). Without SSH, it can't be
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
| Service only, after a reboot, nobody logged in | not measured: the Pi didn't come back | | |

The desktop's largest parts were labwc (63 MB), the taskbar (36 MB), xdg-desktop-portal-wlr (32 MB), Raspberry
Pi Connect's screen sharing (wayvnc, 30 MB, plus 16 MB for `rpi-connectd`), PipeWire (38 MB) and the desktop
file manager (16 MB). Without the desktop, Raspberry Pi Connect can still give a shell, but not the screen.

**What's on the Pi now** (all on the SD card): `/etc/systemd/system/viewport-viewer.service` (enabled),
`/etc/viewport-viewer/kms.json`, `/usr/local/lib/viewport-viewer/` (`viewer.py`, `testcard.py`) and
`/usr/local/sbin/viewport-kiosk`. Automatic login is still on for the desktop and tty1. Nothing else changed.

**To get the Pi back** (someone at the Pi):

1. **Look at the panel first.** The HQ camera's live picture on the left half and a red "no camera 'imx708'
   found" on the right means the service is fine and only the network is missing. The Raspberry Pi boot splash
   means the service was waiting for the splash to end, which never happens with lightdm still enabled; the
   copy on the Pi has that bug, and `kiosk.sh` here now ends the splash itself. Console text or a black panel
   means the boot stopped somewhere else.
2. **Plug in Ethernet**, if there's a port nearby. If the problem is a Wi-Fi connection that waits for a login,
   a wired connection should come up without one, and the Pi rejoins the tailnet.
3. **Or switch the service off from the SD card.** Power the Pi off, put the card in any computer, and on its
   small boot partition (`bootfs`) add ` systemd.mask=viewport-viewer.service` to the end of the one line in
   `cmdline.txt`. The Pi then boots to the desktop with automatic login, as it did before 22 December.

Then comment `@claude` in PR 258, so a run can find what kept it off the network, fix it, and take the mask out of
`cmdline.txt`.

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
