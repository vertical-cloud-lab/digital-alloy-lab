# Getting the controls back: disk images, a read-only Pi and the spares (issue 490)

Chapter 8 of the every-step video ([YouTube](https://youtu.be/fHOmK-BAYaE), beat 8.0059, "Software stops: diagnose
and fix") lists what FT-1 lacked when a computer stops: no image of the PC's disk or the Pi's SD card, no read-only
root on the Pi, no spare Pi. This is the procedure for each. The reliability study asks for the same things
([`../../reliability/maintenance-plan.md`](../../reliability/maintenance-plan.md): "if software changed: a fresh disk
image of the PC and the Pi's SD card", 15 min; the Pi's root read-only with a cloned spare card), and its Edison
review gives the reasons: the Pi boots from its card, the card's flash wears with every write, and corruption stops
it booting ([`answer.md`](../../reliability/edison/component-reliability/answer.md) §9, citing NASA/JPL's Raspberry
Pi guideline).

Nothing here has been done on the machine yet: the PC and the Pi aren't bought. Times are estimates.

## What runs where

| Computer | What it runs | What it keeps |
|---|---|---|
| The PC (under the $35,000 cap, a refurbished Dell OptiPlex 7060, `budget-35k/` cut 12) | Windows (SCANLAB's RTC DLL is Windows-only; [issue 549](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/549)'s Pico 2 XY2-100 controller, [PR 556](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/556), would take Windows out), Python and `ftctl`, the scan card's driver, the Zaber and serial drivers, Teensy Loader | every build's log, state file and HDF5 (`ftctl`'s output folder) |
| The Pi 5 I/O node (C2) | Raspberry Pi OS (64-bit), `python -m ftctl.hw.pinode` as a systemd service, MCC's `daqhats`, NUT if a UPS is fitted | nothing: the PC logs everything, so the node can be read-only |
| The Teensy 4.1 (the screw piston's controller, `budget-35k` add A11) | [`firmware/steppiston/steppiston.ino`](firmware/steppiston/steppiston.ino) | nothing |

## 1. When to image

- After commissioning, before the first build.
- After any software change on either computer: `ftctl`, a driver, Windows updates, a package on the Pi. Keep
  Windows from updating on its own (Windows Pro's update policy: pause or defer, and set active hours), so changes
  only happen when someone means them to.
- Label each image with the date and the `ftctl` commit it runs (`git rev-parse --short HEAD` on the PC), and keep the
  last two. Write the same two lines in the machine's log book.

Where the images go: the lab's shared drive, or a USB SSD kept in the cabinet drawer. The maintenance plan's spare SSD
for this ($50-100, an estimate) is a `later` line under the cap.

## 2. The Pi's SD card

**Image it** (15 min, the maintenance plan's figure; most of it is the copy):

1. Stop the build first; the node only runs during one. `sudo poweroff` on the Pi, wait for the green LED to stop,
   then take the card out.
2. On a Linux machine (or the Pi's spare, booted from another card), with the card in a USB reader:
   ```bash
   lsblk                                                     # find the card, e.g. /dev/sdb; check its size
   sudo dd if=/dev/sdb of=ft1-pi-$(date +%F)-<commit>.img bs=4M status=progress conv=fsync
   xz -T0 -v ft1-pi-*.img                                    # a 32 GB card with a few GB used compresses well
   ```
   On the Windows PC, Win32 Disk Imager's *Read* does the same.
3. Put the card back and boot the Pi; check the node answers from the PC before the next build.

**Make the spare card** from that image with Raspberry Pi Imager (*Choose OS* > *Use custom*, the `.img.xz`). Label
it with the image's name and keep it in the cabinet in an antistatic bag.

**Restore**: swap in the spare card, or write the latest image to a new card the same way. The image carries the
node's static address on the direct PC link, its systemd unit and NUT's configuration, so nothing changes on the PC.

## 3. A read-only root on the Pi

Raspberry Pi OS has an overlay file system built in: with it on, every write goes to RAM and is gone at the next
boot, so the card is only read. The node needs nothing to persist (the supervisor on the PC keeps the logs), so it
runs that way all the time.

```bash
sudo raspi-config nonint do_overlayfs 0      # on (raspi-config: Performance Options > Overlay File System);
sudo reboot                                  # it installs the overlayroot package the first time, so it needs the
                                             # network once
findmnt /                                    # after the reboot: the root is "overlayroot" (type overlay)
```

Also in that menu, make the boot partition read-only. Before turning it on, put the journal in RAM
(`Storage=volatile` in `/etc/systemd/journald.conf`) so the node's own messages don't fill the overlay over a long
build.

To change anything on the Pi: `sudo raspi-config nonint do_overlayfs 1` (off), reboot, make the change, turn it on
again, reboot, then make a new image (§2). A change made with the overlay on is lost at the next boot. That catches
people out, so write the overlay's state on the label by the Pi.

## 4. The PC's disk

**Image it** with Clonezilla Live (free; from a USB stick):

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
| A second Pi 5 (4 GB) | a dead board, or a damaged GPIO | 15-20 min: move the two MCC HATs and their standoffs, the GPIO lead, the RS-485 adapter, the network cable and the card | $110 (the BOM's board-only line, B0358) | later (maintenance plan: $100-140 with a card) |
| A second Teensy 4.1, flashed | the piston's controller | 10 min: four plug-in leads and the USB cable; Teensy Loader from the PC | $31.50 (add A11) | later |
| The USB SSD for the images | somewhere to keep them | - | $50-100 | later, unless the lab has a drive |

The MCC HATs keep their calibration on the HAT itself, so it moves with them (check this on the first swap: read a
thermocouple at room temperature before and after). `daqhats` reads each HAT's EEPROM into `/etc/mcc/hats` once
(`sudo daqhats_read_eeproms`); the image already holds it for these two HATs, so a spare Pi needs nothing, but a
replacement HAT does, and with the overlay on that write is lost at the next boot: turn it off first (§3).

## 6. When the software stops (8.0059)

1. **The supervisor stopped with a fault:** read the fault and the last events in the build's log. If the build was
   held, it is waiting: `python -m ftctl resume` once the cause is fixed (§14.1 of the [README](README.md)).
2. **The Pi doesn't answer** (IO_LINK_LOST): its watchdog has already dropped the heaters, the vibrator and the LEDs.
   Power-cycle it. If it doesn't boot, swap in the spare card (§2); if it still doesn't, the spare Pi (§5).
3. **The PC crashed or lost power:** restart it, then `python -m ftctl resume` takes the build up from its state file
   if it was inside the hold limits (10 h). A disk that doesn't boot is restored from its image (§4).
4. **The piston's controller doesn't answer:** unplug and replug its USB. If it still doesn't, flash the firmware again
   from the PC with Teensy Loader, or swap in the spare Teensy.
5. After any of these, before the next build: the start-up homes both stages, and on the used X-LSM150A it reads the
   drift first.

## 7. Setting up the Pi's services

Do these with the overlay off (§3), then turn it on and make a new image (§2).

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
