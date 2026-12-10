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

WATCHING
