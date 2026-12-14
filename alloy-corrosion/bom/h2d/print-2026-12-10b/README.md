# The P02 v2 electrode carriers with supports, all four legs up, on the H2D, 2026-12-10 (third try)

Earlier the same day, the plate with two of the four carriers standing on their legs was tried twice
and cancelled both times ([`../print-2026-12-10/`](../print-2026-12-10/README.md)). Ben
[explained the second cancel](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7603086311):
"the two heads with the legs touching the plate were not staying on the plate (the connection point was
too small)", and asked for the print again "with the legs up" on all four. That is the all-plug-down
slice he had seen at 21:08. A `@claude-print` run, approved by Ben, sent it at **22:58:44 UTC** (15:58
in Provo) from Bambu Studio, logged in to the lab account. **It finished at 23:48:13 UTC with no alert,
and all four carriers stand whole on the plate.** The timeline is in [`print.json`](print.json), and
the thread's [tracking comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7603119426)
has the progress.

| | |
| --- | --- |
| Printer | *BYU VCL H2D - Théoden*: left nozzle 0.2 mm stainless steel, standard flow (prints); right 0.6 mm hardened steel, TPU high flow (unused) |
| Filament | AMS slot A3: white PETG, sliced with the Bambu PETG Basic profile for the 0.2 mm nozzle |
| Plate | textured PEI, 70 °C |
| File | [`../carrier-v2/h2d-carrier-v2-supports-0.2.gcode.3mf`](../carrier-v2/h2d-carrier-v2-supports-0.2.gcode.3mf), unchanged since 9faeb4f, from `python ../make_h2d_carrier.py --supports --nozzle 0.2` |
| Sent | that file's G-code-only copy (sha256 `d1b078e4…`, plate G-code MD5 `59a5b711…`). It isn't committed, because [`../gcode_only_3mf.py`](../gcode_only_3mf.py) rebuilds it from the file above |
| Pieces | four P02 v2 carriers, all turned over (plug on the bed, legs up), at x 160 and 180, y 150 and 170 |
| Supports | tree (auto), 30°, 0.2 mm top and bottom gaps: only under the flange's 0.8 mm ring round the plug, from the bed to z 2.8 ([`../carrier-v2/supports.png`](../carrier-v2/supports.png)) |
| Estimate | 43 min 21 s (Studio), 1.10 g, 111 layers of 0.1 mm |

## The plate before Send

| 22:54:56, the first frame | 22:57:47, right before Send |
| --- | --- |
| ![](frame1-225456Z.jpg) | ![](frame2-225747Z.jpg) |

The plate was clear in both frames, which were taken from Studio's live view on the Device page. The thin
outlines of rectangles in the front centre are marks in the plate's surface, the same as in every earlier
frame, and the PLA/ABS/PETG label on its right edge is the textured PEI plate's. Compared over the plate,
after blurring, the two frames differ by 0.7/255 on average.

- **The first frame came first:** Studio was installed, logged in and on the H2D's Device page before
  anything about the print was prepared. The frame was committed (1f83136) and posted at the top of the
  tracking comment at 22:56:33, with the printer's state, the nozzles, the file and the plate type.
- **The printer:** idle, with no job, heaters off and cooling from the cancel (left nozzle 58 °C, bed
  54 °C). HMS showed only the two lubrication reminders it has shown since 1 Dec.
- **The nozzles, read off the printer** (*Printer Parts*, 22:55:20): left 0.2 mm, right 0.6 mm. The file
  puts its one filament on the left nozzle, and the Send dialog showed nothing on the right.
- **The wait:** nobody replied between the post at 22:56:33 and Send at 22:58:44 (2 min 11 s). The thread
  was polled at 22:56:48, 22:57:58 and 22:58:37.

Studio opened the G-code-only copy in its preview-only mode
([`studio-preview.png`](studio-preview.png): 43 min 21 s, 1.10 g, PETG on the left nozzle, layer 111 at
z 11.10), so nothing was re-sliced. On opening it, Studio suggested turning on *Enable clumping detection
by probing* (Process, Others, Advanced), which adds a small wipe tower and probes the nozzle for clumping
during the print. The file Ben had seen doesn't have it, so it was left off.

**The Send dialog:** printer *BYU VCL H2D - Théoden* (H2D 0.2/0.6 mm), textured PEI plate; filament 1
(PETG, left nozzle) to AMS A3; timelapse off (its default here); bed levelling and flow dynamics
calibration set from *Auto* to *On*, as in the earlier runs; nozzle offset calibration off. Studio sent it
by LAN first (23 % at 22:58:50), then through the cloud (79 % at 22:59:04), and the dialog had closed by
22:59:14, with the job on the Device page.

## The printer's prep

From the job panel: foreign-object check of the bed (23:00:32), hotend type detection (23:01:07), filament
change, with the left nozzle at 270 °C (23:01:18), flow calibration (23:04:22), nozzle cleaning (23:06:29),
bed levelling (23:07:50), vibration compensation (23:09:34), then printing (23:09:46). **Layer 1 started
by 23:11:52**, 13.1 min after Send; Studio's estimate allows 8 min 45 s for the prep.

## The print

| Layer 1, 23:11:52 | Layer 29, 23:25:47 |
| --- | --- |
| ![](layer1-231152Z.jpg) | ![](layer29-232547Z.jpg) |

**No dialog or HMS alert came up at any point, and the nozzle didn't clump.** The left nozzle held
250 °C and the bed 70 °C. A watcher read Studio's screen every 10 s (temperatures and the job panel by
OCR), saved a camera frame at each layer up to 40 and every 1–1.5 min after, and polled the thread every
minute. Nobody replied during the print.

- **Layers 1–28, the supports:** done by 23:25:24, 13.5 min after layer 1. This is the stretch where the
  supports make the nozzle retract about 41 times a layer, as on the first try of the legs-down plate,
  which clumped at layer 39. No curls or strings landed on the plate this time
  ([`layers10-29-zoom.jpg`](layers10-29-zoom.jpg): the parts zoomed at layers 10, 20 and 29).
- **Layer 70 (z 7.0), 23:38:41:** the four carriers stand up straight, with their sleeves and legs going up
  ([`layer70-zoom-233841Z.jpg`](layer70-zoom-233841Z.jpg)).
- **The pace kept to the G-code's**, a little ahead of its whole-minute marks:

| Layer | Seen (UTC) | Minutes after layer 1 | The G-code's |
| --- | --- | --- | --- |
| 1 | 23:11:52 | 0 | 0 |
| 10 | 23:17:19 | 5.5 | 7 |
| 20 | 23:21:45 | 9.9 | 11 |
| 29 | 23:25:47 | 13.9 | 15 |
| 40 | 23:30:07 | 18.3 | 19 |
| 70 | 23:38:41 | 26.8 | 27 |
| 111 | 23:47:27 | 35.6 | 36 |

- **The end:** layer 111 at 23:47:27, the bed set to 0 at 23:47:38, and the job panel at 100 %,
  "Finished", by 23:48:13: **49.5 min after Send** (Studio's estimate: 43 min 21 s).

## The finished plate

![The plate at 23:53:58](finished-235358Z.jpg)

Taken at 23:53:58 from Studio's live view, which had closed itself after the print and was started again.
Someone was standing behind the printer, so that part of the frame is pixelated.

![The four carriers, zoomed](finished-zoom.jpg)

All four carriers stand on their support skirts, plug down, with their three legs up. From the camera the
legs look whole and straight on all four, but that can only be confirmed by hand: break the support off the
flange's plug side, check each leg to its tip, and seat a coil
([`../../../build-log.md`](../../../build-log.md), *After the print*).

## Afterwards

At 23:55:01 the run logged Studio out (Home, the account menu, *Log out*), closed it, and deleted its config
folder (`~/.config/BambuStudio`, which holds the printers' LAN access codes), its caches and its slice
folder. The screen recording (2 fps, from 22:54:01, after the login, to 23:55) was deleted without being
published, as on 1 and 3 Dec: a person shows on the camera at the end, so it would have needed cutting
and blurring first.
