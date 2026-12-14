# The P02 v2 electrode carriers with supports, two of them legs-down, on the H2D, 2026-12-10

Ben asked on [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7600021576)
for the new (v2) electrode carriers to be printed with supports, and to see the slice before it was
sent. The printer had a 0.6 mm nozzle on both sides, so nothing was sent until Ben
[put the 0.2 mm nozzle back on the left](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7600406338).
He saw the slice with all four carriers plug-down, then asked to
[flip two of them so the legs are on the bed](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7600772679),
saw that slice, and [said go](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7601143549).
A `@claude-print` run sent it at **21:33:32 UTC** (14:33 in Provo) from Bambu Studio, logged in to the
lab account. The timeline, the checks and the Send options are in [`print.json`](print.json); the
thread's [tracking comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7600046890)
has the progress.

| | |
| --- | --- |
| Printer | *BYU VCL H2D - Théoden*: left nozzle 0.2 mm stainless steel, standard flow (prints); right 0.6 mm hardened steel, TPU high flow (unused) |
| Filament | AMS slot A3: white PETG, sliced with the Bambu PETG Basic profile for the 0.2 mm nozzle |
| Plate | textured PEI, 70 °C |
| File | [`../carrier-v2/h2d-carrier-v2-supports-2-legs-down-0.2.gcode.3mf`](../carrier-v2/h2d-carrier-v2-supports-2-legs-down-0.2.gcode.3mf) at 8a8cad1, from `python ../make_h2d_carrier.py --supports --legs-down 2 --nozzle 0.2` |
| Sent | that file's G-code-only copy (sha256 `e04ab61f…`, plate G-code MD5 `c3d153d9…`). It isn't committed, because [`../gcode_only_3mf.py`](../gcode_only_3mf.py) rebuilds it byte for byte from the file above |
| Pieces | four P02 v2 carriers: two turned over (plug on the bed, legs up) at the front, at x 160 and 180, y 150; two legs-down (on the legs' tips, plug up) behind them, at y 170 |
| Supports | tree (auto), 30°, everywhere, 0.2 mm top and bottom gaps: the 3 Dec reprint's settings |
| Estimate | 45 min 9 s (36 min 24 s printing, 8 min 45 s of prep), 1.28 g, 111 layers of 0.1 mm |

## The plate before Send

| 20:56:53, the first frame | 21:07:49, after the nozzle swap | 21:32:08, right before Send |
| --- | --- | --- |
| ![](frame1-205653Z.jpg) | ![](frame2-210749Z.jpg) | ![](frame3-213208Z.jpg) |

The plate is clear in all three frames. The thin outlines of rectangles in the front centre are marks
in the plate's surface, the same as in the 1 and 3 Dec frames. Compared over the plate, after blurring
and matching exposure, frame 3 differs from frame 2 by 0.7/255 on average and frame 2 from frame 1 by
2.1/255. In frame 3 someone stood at the printer's door, so the strip at its right edge is pixelated.

**The nozzles, read off the printer** (Studio's Device page, *Printer Parts*): at 20:57 both were
0.6 mm (left hardened steel, standard flow; right hardened steel, TPU high flow), so the run didn't
send and asked for a 0.2 or 0.4 mm nozzle. After Ben's swap they read left 0.2 mm stainless steel,
standard flow, at 21:07:40 and again at 21:32:44, right before Send. The right nozzle (0.6 mm) isn't
used: the file puts the one filament on the left nozzle, and the Send dialog showed nothing on the
right.

## The slice Ben approved

![Studio's preview of the G-code-only file](studio-preview-2-legs-down-0.2.png)

Studio's own preview of the file it sent (green is support; the legs-down pair at the back). One
legs-down carrier layer by layer is in [`../carrier-v2/supports-2-legs-down.png`](../carrier-v2/supports-2-legs-down.png),
and the numbers in [`../carrier-v2/plate-supports-2-legs-down.json`](../carrier-v2/plate-supports-2-legs-down.json).

- **The plug-down pair** (front) are the same as in the first slice
  ([`studio-preview-supports-0.2.png`](studio-preview-supports-0.2.png)): supports only under the flange's
  0.8 mm ring round the plug, from the bed to z 2.8, none touching the legs, the sleeve or the bore.
  Their support marks end up on the flange's plug-side face, the one that seats on the cap's ceiling.
- **The legs-down pair** (back) stand on the legs' tips only: three 0.5 × 2.7 mm arcs, about 4 mm²
  per carrier. The supports' base spreads round the tips (out to 9.6 mm from the axis) but doesn't
  hold them. Supports go up inside the legs, under the sleeve's end, to z 4.1 (about 0.6 m of
  toolpath per carrier; it has to come out between the legs, where the coil goes), and in the gaps
  between the legs and outside them, under the flange, to z 7.3. On these two the flange's plug-side
  face prints as a top surface, and the leg side carries the support marks.
- All 12 legs print whole, the plug-down pair's up to z 11.1 and the legs-down pair's from the first layer,
  each about as many lines wide as without supports.

## The printer's prep, and the first layers

After Send the printer homed (21:34:07), checked the bed for foreign objects (21:35), detected the hotend
type, changed filament (21:36), calibrated the flow (21:39), cleaned the nozzle (21:41), levelled the
bed (21:43) and ran its vibration compensation (21:44). Studio showed the G-code's layer-1 mark (15 %)
at 21:44:11, and its layer counter showed layer 1 at 21:46:39.

| Layer 1, 21:47:06 | Layer 2, 21:48:41 | Layer 20, 21:55:32 |
| --- | --- | --- |
| ![](layer1-214706Z.jpg) | ![](layer2-214841Z.jpg) | ![](layer20-215532Z.jpg) |

The bed is up at the nozzle, so the camera sees the plate edge-on. The first layer went down as four
flat white discs, the supports' bases. Layers came at the G-code's pace, give or take its whole-minute
steps: layer 20 at 21:55:27, 11.3 min after the layer-1 mark (the G-code: 11 min), and layer 39 at
22:02:55, 18.7 min after it (the G-code: 18 min).

**White curls landed on the plate beside the parts from about layer 6:** one to the left by layer 9, and
a clump to the right between layers 15 and 16, which then stayed the same size
([`layers3-18-zoom.jpg`](layers3-18-zoom.jpg), the parts zoomed at layers 3 to 18). They look like
PETG strings and blobs that the nozzle picked up and dropped. The tree supports' many small trunks
make the nozzle hop from island to island, and PETG strings on every hop. Counted in the G-code, this
file retracts about 41 times a layer through layer 28 and 34–38 times a layer from there to layer 75.
The all-plug-down supported file retracts as often through layer 28 and about 22–25 times a layer
after, and the file without supports about 10 times a layer through layer 28.

## Nozzle clumping, and the cancel

- **22:02:55, layer 39 (z 3.9): the printer's AI reported nozzle clumping and paused the print.**
  Studio's job panel said "AI detected nozzle clumping. Please check the nozzle condition. Refer to
  assistant for solutions." HMS added a warning, "Your nozzle appears to be covered with jammed or
  clogged material", and later a notice, "Front door open" ([`hms-220817Z.png`](hms-220817Z.png)).
  The left nozzle was set to 140 °C and cooled to 94 °C.
- **22:07:32: the print was resumed**, and the nozzle was back at 250 °C by 22:08:04.
- **About 22:08:10: the job was cancelled** ("The task was canceled", 0300-400C). Studio's panel showed
  it by 22:08:37, and every heater was then set to 0.

The resume and the cancel came from the printer or Bambu Handy, not from this run, which made no
printer action after Send. Closing Studio's full-screen camera view at about 22:00 stopped the camera
stream in Studio, which went unnoticed until 22:08, so there are no frames of layers 32 to 39 or of the pause.

![The plate at 22:09:28, after the cancel](after-cancel-220928Z.jpg)

The plate at 22:09:28: the four supports' bases at the centre, a few strings, and a white clump of
PETG hanging at the left of the toolhead. From the camera it can't be told whether the carriers were
still on their bases.

## The second try, restarted at the printer

**At about 22:10:35 someone started the same file again** from the printer or Bambu Handy, after
clearing the plate (this run didn't). It ran the same prep: homing 22:10:45, foreign object
detection, filament change 22:12, flow calibration 22:15, nozzle cleaning 22:18, bed leveling 22:19,
vibration compensation 22:20. Layer 1 came at 22:22:32, layer 20 at 22:31:29, layer 39 at 22:38:52
(with no alert this time) and layer 50 at 22:42:44.

| Layer 13, 22:29:03 | Layer 34, 22:36:59, zoomed |
| --- | --- |
| ![](second-layer13-222903Z.jpg) | ![](second-layer34-zoom.jpg) |

Up to layer 34 the parts looked compact, and no curls landed on the plate.
[`second-layers50-51-zoom.jpg`](second-layers50-51-zoom.jpg) has six frames from 22:43:00 to 22:43:22, with
the plug-down pair in front and the legs-down pair's tree supports behind them, under the toolhead.

**It was cancelled at about 22:45:15, on layer 57 (z 5.7),** by Ben at the printer, not by this run,
because the legs-down pair weren't staying on the plate (below). Studio showed no alert before it.

![The plate at 22:45:23, after the second cancel](second-cancel-224523Z.jpg)

![Zoomed](second-cancel-zoom.jpg)

The plate at 22:45:23 (someone's hand was at the door, so the strip on the right is pixelated): the
plug-down pair, in front, look whole, with flanges and legs. The legs-down pair sit in their tree supports,
which look tilted, as if they came loose. A tangle of PETG string hangs from the nozzle and a loop of it
lies on the plate.

## What this run learned

- **Both tries strung a lot, and the first clumped the nozzle at z 3.9.** With tree supports this file
  retracts about four times as often per layer as the carriers without supports, and the legs-down
  pair's trees keep that up to z 7.3. The all-plug-down supported file retracts as often up to z 2.8,
  then about as often as with no supports.
- **The legs-down carriers don't stay on the plate.** Ben
  [cancelled the second try](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7603086311)
  "because the two heads with the legs touching the plate were not staying on the plate (the connection
  point was too small)": about 4 mm² of leg tip per carrier. He asked for all four legs up (plug on the
  bed), which is [`../carrier-v2/h2d-carrier-v2-supports-0.2.gcode.3mf`](../carrier-v2/h2d-carrier-v2-supports-0.2.gcode.3mf),
  in a new `@claude-print` run.
- Ideas if the plug-down file clumps too, none of them tested: carriers without supports (v2 was drawn
  to print that way); normal rather than tree supports; the 0.4 mm nozzle; a dried spool.

## After this run

The watch ended at 22:45 UTC, with the second cancel. Studio was logged out and closed on the runner, and its config
folder (which holds the printers' LAN access codes) and caches were deleted. The screen recording was
deleted without being published: its login stretch shows the account's e-mail.
