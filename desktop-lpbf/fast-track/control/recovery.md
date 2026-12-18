# Getting the controls back: disk images, a read-only Pi and the spares (issue 490)

Chapter 8 of the every-step video ([YouTube](https://youtu.be/fHOmK-BAYaE), beat 8.0059, "Software stops: diagnose
and fix") lists what FT-1 lacked when a computer stops: no image of the PC's disk or the Pi's SD card, no read-only
root on the Pi, no spare Pi. This is the procedure for each. The reliability study asks for the same things
([`../../reliability/maintenance-plan.md`](../../reliability/maintenance-plan.md): "if software changed: a fresh disk
image of the PC and the Pi's SD card", 15 min; the Pi's root read-only with a cloned spare card), and its Edison
review gives the reasons: the Pi boots from its card, the card's flash wears with every write, and corruption stops
it booting ([`answer.md`](../../reliability/edison/component-reliability/answer.md) §9, citing NASA/JPL's Raspberry
Pi guideline).

Nothing here has been done on the machine yet: the Pi isn't bought. Times are estimates.

## What runs where

Under the $35,000 cap there is no PC (`budget-35k/`, as merged on 2026-12-17). The Pi 5 runs `ftctl` itself, and
drives the head through issue 551's scan controller board (add A30), the board form of
[issue 549](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/549)'s Pico 2 XY2-100 controller. Its
driver is [PR 556](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/556)'s `hw/xy2.py`, still open on
2026-12-18. A Windows PC with the RTC4 is the fallback: C1, a `later` line, bought only if the controller misses
its Jan 12 bench gate.

| Computer | What it runs | What it keeps |
|---|---|---|
| The Pi 5 (C2) | Raspberry Pi OS (64-bit); `ftctl`, and its I/O node `python -m ftctl.hw.pinode` as a systemd service (the supervisor reaches the node at 127.0.0.1:5055); MCC's `daqhats`; NUT if a UPS is fitted; `teensy_loader_cli` | every build's log, state file and HDF5 (`ftctl`'s output folder), on a drive of their own (§3.1). The rest of the card can be read-only (§3) |
| The scan controller (A30) | issue 549's firmware on its Pico 2 | nothing |
| The Teensy 4.1 (the screw piston's controller, `budget-35k` add A11) | [`firmware/steppiston/steppiston.ino`](firmware/steppiston/steppiston.ino) | nothing |
| The fallback PC (C1, `later`) | Windows (SCANLAB's RTC DLL is Windows-only), Python and `ftctl`, the RTC4's driver, the Zaber and serial drivers, Teensy Loader | the build data, if it runs the builds; the Pi is then only the I/O node, as before the cap |

## 1. When to image

- After commissioning, before the first build.
- After any software change: `ftctl`, a driver, a package on the Pi. The overlay (§3) means a change only lasts if
  someone turns it off to make it, so changes only happen when someone means them to. On the fallback PC, keep
  Windows from updating on its own (Windows Pro's update policy: pause or defer, and set active hours) for the same
  reason.
- Label each image with the date and the `ftctl` commit it runs (`git rev-parse --short HEAD` where `ftctl` runs),
  and keep the last two. Write the same two lines in the machine's log book.

Where the images go: the lab's shared drive, or a USB SSD kept in the cabinet drawer. The maintenance plan's spare SSD
for this ($50-100, an estimate) is a `later` line under the cap.

## 2. The Pi's SD card

**Image it** (15 min, the maintenance plan's figure; most of it is the copy):

1. Image it between builds, never during one. `sudo poweroff` on the Pi, wait for the green LED to stop,
   then take the card out. The data drive (§3.1) stays plugged in: it isn't part of the image.
2. On a Linux machine (or the Pi's spare, booted from another card), with the card in a USB reader:
   ```bash
   lsblk                                                     # find the card, e.g. /dev/sdb; check its size
   sudo dd if=/dev/sdb of=ft1-pi-$(date +%F)-<commit>.img bs=4M status=progress conv=fsync
   xz -T0 -v ft1-pi-*.img                                    # a 32 GB card with a few GB used compresses well
   ```
   On a Windows machine, Win32 Disk Imager's *Read* does the same.
3. Put the card back and boot the Pi. Before the next build, check that the node answers and that the data drive
   is mounted (`findmnt /srv/ft1`, §3.1).

**Make the spare card** from that image with Raspberry Pi Imager (*Choose OS* > *Use custom*, the `.img.xz`). Label
it with the image's name and keep it in the cabinet in an antistatic bag.

**Restore**: swap in the spare card, or write the latest image to a new card the same way. The image carries the
Pi's network settings, its systemd unit, the data drive's line in `/etc/fstab`, NUT's configuration and the overlay
setting, so the builds' data on the drive are still there after the swap.

## 3. A read-only root on the Pi

Raspberry Pi OS has an overlay file system built in: with it on, every write goes to RAM and is gone at the next
boot, so the card is only read. Under the cap the Pi also runs `ftctl`, whose logs and state files must outlive a
power cut, so they go on a drive the overlay leaves alone (§3.1). Set that drive up first.

raspi-config turns the overlay on by writing `overlayroot=tmpfs` into `/boot/firmware/cmdline.txt`. With that
setting, overlayroot makes every file system in `/etc/fstab` read-only too, and so the data drive; `recurse=0` limits
it to the root (overlayroot's `overlayroot.conf`, and raspi-config's bookworm source, both read 2026-12-18):

```bash
sudo raspi-config nonint do_overlayfs 0      # on (raspi-config: Performance Options > Overlay File System); it
                                             # installs the overlayroot package the first time, so it needs the
                                             # network once
sudo sed -i 's/^overlayroot=tmpfs /overlayroot=tmpfs:recurse=0 /' /boot/firmware/cmdline.txt
sudo reboot
findmnt /                                    # the root is "overlayroot" (type overlay)
findmnt /srv/ft1                             # the data drive: ext4, rw, not overlay
```

Also in that menu, make the boot partition read-only. Before turning it on, put the journal in RAM
(`Storage=volatile` in `/etc/systemd/journald.conf`) so the Pi's own messages don't fill the overlay over a long
build.

To change anything on the Pi, turn the overlay off, reboot, make the change, turn it on again as above, reboot, then
make a new image (§2). raspi-config's own off switch (`do_overlayfs 1`) removes only the plain `overlayroot=tmpfs `
and misses the `recurse=0` form, so turn it off by hand:

```bash
sudo mount -o remount,rw /boot/firmware      # if the boot partition is read-only
sudo sed -i 's/overlayroot=tmpfs:recurse=0 //' /boot/firmware/cmdline.txt
sudo reboot
```

A change made with the overlay on is lost at the next boot. That catches people out, so write the overlay's state
on the label by the Pi.

### 3.1 A drive for the build data

`ftctl` writes each build's log, its `<name>-state.json` after every layer and its HDF5 into its output folder
(`--out`). `python -m ftctl resume` needs that state file after a power cut, so the folder must be on a drive that
keeps its writes: not the overlay, which is RAM. A USB stick or SSD from the lab's stock does it ($0; about $10 new,
an estimate). The data are small: a log row and a state file a layer, with no camera or PicoScope under the cap. The
maintenance plan's SSD for the images (§5) is a separate drive. With the overlay off (§3):

```bash
lsblk -f                                     # find the drive, e.g. /dev/sda; check its size and that it's the stick
sudo parted -s /dev/sda mklabel gpt mkpart ft1data ext4 0% 100%
sudo mkfs.ext4 -L ft1data /dev/sda1
sudo mkdir -p /srv/ft1
echo 'LABEL=ft1data /srv/ft1 ext4 defaults,noatime,nofail,x-systemd.device-timeout=10s 0 2' | sudo tee -a /etc/fstab
sudo mount /srv/ft1 && sudo chown "$USER": /srv/ft1
```

Then run every build and every resume with `--out /srv/ft1/builds`. `nofail` lets the Pi boot without the drive, so
the node still comes up (its outputs start off), but `/srv/ft1` is then a bare folder on the overlay, and a state
file written there is gone at the next boot. So add one line to the start-of-day checks: `findmnt /srv/ft1` names
the drive. Copy the builds' folders off the drive after each build; it isn't a backup.

## 4. The fallback PC's disk

Only if the fallback PC (C1) is bought and runs the builds. **Image it** with Clonezilla Live (free; from a USB
stick):

1. Boot the PC from the stick (F12 on a Dell for the boot menu).
2. *device-image* > the USB SSD or the network share > *savedisk*, the whole disk. Let it check the image when it
   offers.
3. Name it `ft1-pc-<date>-<commit>`. A refurbished tower's 256 GB disk with Windows and the tools on it takes about
   20-40 min (estimate).

**Restore**: Clonezilla's *restoredisk*, onto the PC's disk or a replacement at least as large. Then check the scan
card's driver sees the card and run `python -m ftctl simulate --layers 2` once before a build.

Write down the BIOS settings once, after commissioning: the boot order, the power-on behavior after a power cut, and
that the PCIe slot holding the scan card is enabled. A restored disk doesn't bring them back.

## 5. The spares

| Spare | Why | Swap time (estimate) | Cost | Phase under the $35,000 cap |
|---|---|---|---|---|
| A second SD card, written from the latest image | the card is the Pi's commonest failure | 5 min | $22 (the BOM's 32 GB card, B0360) | later; the cheapest to bring forward |
| A second Pi 5 (4 GB) | a dead board, or a damaged GPIO | 20-25 min: move the two MCC HATs and their standoffs, the GPIO lead, the RS-485 adapter, the network cable, the card, the data drive (§3.1) and the USB cables of the scan controller and the Teensy | $110 (the BOM's board-only line, B0358) | later (maintenance plan: $100-140 with a card) |
| A second Teensy 4.1, flashed | the piston's controller | 10 min: four plug-in leads and the USB cable; `teensy_loader_cli` from the Pi (§6) | $31.50 (add A11) | later |
| A second scan controller board | the head's controller | 10 min: its cables, and its firmware from the Pi | none: A30 buys five assembled boards | now |
| The USB SSD for the images | somewhere to keep them | - | $50-100 | later, unless the lab has a drive |

The MCC HATs keep their calibration on the HAT itself, so it moves with them (check this on the first swap: read a
thermocouple at room temperature before and after). `daqhats` reads each HAT's EEPROM into `/etc/mcc/hats` once
(`sudo daqhats_read_eeproms`); the image already holds it for these two HATs, so a spare Pi needs nothing, but a
replacement HAT does, and with the overlay on that write is lost at the next boot: turn it off first (§3).

## 6. When the software stops (8.0059)

1. **The supervisor stopped with a fault:** read the fault and the last events in the build's log. If the build was
   held, it is waiting: `python -m ftctl resume` once the cause is fixed (§14.1 of the [README](README.md)).
2. **The node doesn't answer** (IO_LINK_LOST): its watchdog has already dropped the heaters, the vibrator and the
   LEDs. If only the node's service stopped, systemd restarts it. If the whole Pi doesn't answer, power-cycle it; if
   it doesn't boot, swap in the spare card (§2); if it still doesn't, the spare Pi (§5).
3. **The Pi hung, crashed or lost power** (under the cap it runs `ftctl` too, so the build stopped with it): restart
   it, check `findmnt /srv/ft1` (§3.1), then `python -m ftctl resume --out /srv/ft1/builds --name <the build>` takes the
   build up from its state file if it was inside the hold limits (10 h). On the fallback route, the same for the PC; a
   disk that doesn't boot is restored from its image (§4).
   - A hung Pi keeps its outputs where they were, and its node's watchdog hangs with it. So turn on the Pi's
     hardware watchdog (with the overlay off, §3): `RuntimeWatchdogSec=15` in `/etc/systemd/system.conf`, then
     reboot, and check that `/dev/watchdog0` exists. A hung kernel then resets the Pi within about 15 s, and a reset
     returns the GPIO pins to inputs, which drops the outputs (to check on the bench: hang the Pi with
     `echo c | sudo tee /proc/sysrq-trigger` and watch HEAT_EN). The CN708 over-temperature limits stay the heaters'
     backstop.
4. **The piston's controller doesn't answer:** unplug and replug its USB. If it still doesn't, flash the firmware again
   from the Pi: `teensy_loader_cli --mcu=TEENSY41 -s -w -v steppiston.ino.hex` (Debian's `teensy-loader-cli` package;
   `-s` asks the running sketch to reboot into the loader, and the Teensy's button does it if that fails). Keep the
   built `.hex` beside the card's image. Or swap in the spare Teensy.
5. After any of these, before the next build: the start-up homes both stages, and on the used X-LSM150A it reads the
   drift first.

## 7. Setting up the Pi's services

Do these with the overlay off (§3), then turn it on and make a new image (§2).

### 7.0 The node as a service

The node runs whenever the Pi is up, and systemd restarts it if it stops; a hold waits 300 s for it
(`Hold.link_wait_s`). Under the cap, with no input module, no room sensor, no loop SOLO and no camera (§15 of the
[README](README.md)):

```ini
# /etc/systemd/system/ft1-node.service
[Unit]
Description=FT-1 I/O node (ftctl.hw.pinode)
After=network-online.target

[Service]
User=<the lab's account on the Pi>
WorkingDirectory=<the repo's checkout>/desktop-lpbf/fast-track/control
ExecStart=/usr/bin/python3 -m ftctl.hw.pinode --host 127.0.0.1 --port 5055 --no-di --no-sht45 --no-loop-solo --no-camera
Restart=on-failure
RestartSec=2

[Install]
WantedBy=multi-user.target
```

`sudo systemctl enable --now ft1-node`, then `systemctl status ft1-node`. Drop each `--no-...` when its part is
fitted. `--host 127.0.0.1` keeps the node off the network: `ftctl` runs on the same Pi. On the fallback route the
node listens on the Pi's address on the direct link to the PC instead.

### 7.1 NUT, for a UPS on the controls (a `later` line under the cap; README §14.2)

With the UPS's USB cable in one of the Pi's USB-A ports:

```bash
sudo apt install nut
echo 'MODE=standalone' | sudo tee /etc/nut/nut.conf
sudo tee -a /etc/nut/ups.conf <<'CONF'
[eaton]
    driver = usbhid-ups
    port = auto
    desc = "FT-1 controls"
CONF
echo 'LISTEN 127.0.0.1 3493' | sudo tee /etc/nut/upsd.conf
sudo systemctl restart nut-driver-enumerator nut-server
upsc eaton@127.0.0.1 ups.status          # OL on mains; pull the UPS's plug: OB, and LB near the end
```

Then start the Pi node with `--ups-nut eaton@127.0.0.1` (`hw/nut.py` reads `ups.status` through `upsd`). NUT's
`usbhid-ups` covers Eaton's USB models and has a device report for the 5PX; check the G2 with `upsc` when it arrives.
`upsmon` isn't needed: the supervisor decides when a build ends on battery (`Ups.shutdown_after_s`).

### 7.2 The input module's address (io-list P-10, a `later` line under the cap)

The Waveshare Modbus RTU IO 8CH ships as address 1, which is the plate SOLO's. Set it to 3 with it alone on the
RS-485 bus (unplug the SOLOs' pair from the adapter), at its default 9600 baud 8N1; its address register is 0x4000,
written with function 06 (Waveshare's wiki, read 2026-12-17):

```python
import minimalmodbus
m = minimalmodbus.Instrument("/dev/ttyUSB0", 1)       # its default address
m.serial.baudrate = 9600
m.write_register(0x4000, 3, functioncode=6)
m = minimalmodbus.Instrument("/dev/ttyUSB0", 3)       # check it answers at 3: its eight inputs
print(m.read_bits(0, 8, functioncode=2))
```

Every device on that bus must use one serial format. `ftctl` opens it at 9600 baud, 8 data bits, no parity and 1 stop
bit, Modbus RTU (`SoloPid` and `DiModule` in `hw/pinode.py`). The module ships that way; set each SOLO's communication
menu to match when it is commissioned, and check its manual for its own defaults (controllers of the SOLO's kind often
ship set to Modbus ASCII, 7 data bits, even parity).

Plug the SOLOs back in and start the Pi node without `--no-di`. With no module (under the cap), start it with
`--no-di --no-sht45`: WATER_OK and LID_CLOSED are then on GPIO 2 and 3, as before issue 490.
