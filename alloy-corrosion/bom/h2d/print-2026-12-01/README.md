# The corrosion plate on the H2D, 2026-12-01

Ben asked on [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7300400141)
for the H2D plate to be printed in white PETG. A `@claude-print` run sent it at **04:32:41 UTC**
(21:32 in Provo) from Bambu Studio, logged in to the lab account. The timeline, the checks and the
Send options are in [`print.json`](print.json); the thread's
[tracking comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7300408945)
has the progress.

| | |
| --- | --- |
| Printer | *BYU VCL H2D - Théoden*: left nozzle 0.4 mm standard (prints), right 0.6 mm TPU high flow (unused) |
| Filament | AMS slot A3: **Bambu PETG Basic, white** (from the spool's RFID tag) |
| Plate | textured PEI, 70 °C |
| File | [`../h2d-corrosion-all.gcode.3mf`](../h2d-corrosion-all.gcode.3mf) at d0af96e, re-sliced for PETG Basic in this run |
| Sent | [`sent-h2d-corrosion-all-petg.gcode.3mf`](sent-h2d-corrosion-all-petg.gcode.3mf): the same G-code (MD5 `14a534ae…`) without the meshes |
| Estimate | 15 h 12 min, 372 g; pause 1 before layer 29 (z 5.8), pause 2 before layer 224 (z 44.8) |

## The plate before Send

| 04:16:14, the first frame | 04:31:32, right before Send |
| --- | --- |
| ![](frame1-041614Z.jpg) | ![](frame2-043132Z.jpg) |

Clear in both. The four thin outlines of rectangles in the front centre are marks in the plate's
surface, not plastic: byu-vcl's frame of this H2D from 8 Oct shows the same four rectangles
(`bambu/evidence/2026-10-08/deck-h2d-studio/20261008T194651Z_h2d_camera_studio.jpg`).

## Two things this run had to work around

- **The spool was PETG Basic, not PETG HF.** The committed slice used Bambu's PETG HF profile, which
  runs up to 25 mm³/s at 245 °C; PETG Basic's profile stops at 18 mm³/s and runs 250 °C. The run set
  `FILAMENT` in [`../make_h2d_plate.py`](../make_h2d_plate.py) to *Bambu PETG Basic @BBL H2D 0.4 nozzle*
  and ran the script again. Same layout and pause layers; the script's G-code checks pass.
- **Studio wanted to slice the file again.** Opened in Studio, the sliced file loaded as a project.
  Studio asked which nozzle to use, because the H2D had a 0.4 mm and a 0.6 mm nozzle in, and after
  that it offered only *Slice plate*. Slicing in the GUI can drop the script's settings (byu-vcl's
  runbook found that on every CLI project it sent). So the run made a copy with only the G-code and
  its metadata, with [`../gcode_only_3mf.py`](../gcode_only_3mf.py). Studio opens such a file in its
  preview-only mode, and *Print plate* uploads that file as it is. The script reproduces the sent
  file byte for byte (sha256 `7ee51465…`).

## The first layer

![The first layer at 04:55 UTC](layer1-045525Z.jpg)

Layer 1 started at 04:45:22 UTC, after 12.7 min of homing, the bed check, filament change, nozzle
cleaning and bed levelling.
