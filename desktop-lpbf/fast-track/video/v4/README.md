# Fast-track progression video, version 4 (#363)

The whole assembly of the desktop LPBF fast track, S1 to FT-1V, step by step, as a person at the bench would do it:
the boxes arriving (drawn see-through), each part unpacked and set on the staging tables, the frame built from bare
extrusion, every fastener driven with its tool, each module built on the assembly table from an exploded view, and
close-ups of the lasing to scale. It supersedes [version 3](https://youtu.be/FVzxie8CCY8).

## The video

**[https://youtu.be/bifBarWd_Pw](https://youtu.be/bifBarWd_Pw)**: public, 1 h 13 min, 1080p, published without notifying subscribers. A 720p copy of each chapter is in
[`out/chapters/`](out/chapters/). The chapters (from [`out/chapters.txt`](out/chapters.txt); [`out/compose.json`](out/compose.json)
has each chapter's parts and frame counts):

| Starts at | Chapter |
|---|---|
| [0:00](https://youtu.be/bifBarWd_Pw?t=0) | 0. Day 0: the orders go out |
| [1:03](https://youtu.be/bifBarWd_Pw?t=63) | 1. S1: the boxes arrive and are unpacked |
| [3:49](https://youtu.be/bifBarWd_Pw?t=229) | 2. S1: the frame, from bare extrusion |
| [11:09](https://youtu.be/bifBarWd_Pw?t=669) | 3. S1: the laser, the cabinet and the optics |
| [18:55](https://youtu.be/bifBarWd_Pw?t=1135) | 4. S2: the box closed around the beam |
| [24:41](https://youtu.be/bifBarWd_Pw?t=1481) | 5. FT-0: the cassette, the gas and the first tracks |
| [37:24](https://youtu.be/bifBarWd_Pw?t=2244) | FT-0 close-up: the first single tracks |
| [38:02](https://youtu.be/bifBarWd_Pw?t=2282) | 6. FT-1: the piston, the recoater and the first coupons |
| [45:15](https://youtu.be/bifBarWd_Pw?t=2715) | FT-1 close-up: the dose, the spread and the coupons |
| [46:19](https://youtu.be/bifBarWd_Pw?t=2779) | 7. FT-1T3: the three-bar plate |
| [50:36](https://youtu.be/bifBarWd_Pw?t=3036) | FT-1T3 close-up: the T3 dose and three bars |
| [51:37](https://youtu.be/bifBarWd_Pw?t=3097) | 8. FT-1V: the same cassette in a vacuum cube |
| [1:10:56](https://youtu.be/bifBarWd_Pw?t=4256) | FT-1V close-up: the coupons in the cube |
| [1:11:59](https://youtu.be/bifBarWd_Pw?t=4319) | 9. Milestones, and what the fast track cost |

## How it is made

Everything on screen comes from files in this repository; nothing is placed by hand.

| Step | File | What it does |
|---|---|---|
| 1. Procedure | [`procedure4.py`](procedure4.py) → [`procedure.yaml`](procedure.yaml), [`PROCEDURE.md`](PROCEDURE.md) | Every step in build order, generated from the merged CAD model (`../../cad/ft_model.py`): unpack, stage, frame, square, level, then the bench, optics, box, electrical and gas. Each step has its prerequisites, tool, fasteners (type, size, count, torque where the manual gives one) and a source or "estimate". Order comes from a dependency graph: support and contact from python-fcl (1 mm), a tool-reach check (a 120 mm hex-key axis), and cables and hoses only after both of their ends |
| 2. Check (the render gate) | [`check_procedure.py`](check_procedure.py) → [`out/check.md`](out/check.md), [`out/check.json`](out/check.json) | Fails the render if any part is placed before its prerequisites, its support, or a part that would block access to it; if a part is placed twice or never; or if a line goes in before its ends. The 19 accepted access items, each with a reason, are in [`out/access_known.md`](out/access_known.md) |
| 3. Review | [`out/edison/`](out/edison/), [`out/edison_fixes.md`](out/edison_fixes.md) | Edison's critique of the order (task `ec9a8515`, all artifacts kept); the fixes applied and those left open |
| 4. Animation | [`anim4.py`](anim4.py) (with [`units4.py`](units4.py)) | Reads `procedure.yaml` and renders each chapter (PyVista, offscreen). It won't render unless the check passes. The camera plans each shot around the work, at a person's height for bench work, with what's between the eye and the work drawn see-through. The first fastener of each kind is driven in full, the rest faster, none skipped. The panel names each part (what it is, maker and model, why it sits there, what holds it up) and flags anything the model doesn't support as an open item |
| 5. Close-ups | [`closeup4.py`](closeup4.py) | The lasing, to scale, from the real scan programs (`../../process/out/*.npz`) with their RTC timing: FT-0's single tracks, FT-1's and FT-1V's coupons, FT-1T3's bars. Spot from the optics model; melt pool width, length and depth from `../../process/meltpool.py`. Before each layer, the dose as PR 418 (#413) runs it on the Ø40, and the T3's moving pulse. Estimates are labeled on screen |
| 6. Cards | [`cards4.py`](cards4.py) | Day 0 (the mock orders and the Gantt chart, `../../orders/out/`) and the milestones at the end |
| 7. Narration | [`narration4.py`](narration4.py) → [`out/narration_cues.json`](out/narration_cues.json), `out/narration.json`, `out/narration_check.json` | Short passages cued to the picture's own events (`out/timeline.json`). Kokoro-82M (voice af_heart, as in v3), each chapter at -16 LUFS, heard back with faster-whisper |
| 8. Assembly | [`assemble4.py`](assemble4.py) → `out/chapters.txt`, `out/compose.json` | Joins each chapter's parts and its close-up, mixes the narration to each chapter's own length, and writes the chapter list |
| 9. QA | [`qa_order.py`](qa_order.py), [`qa_staging.py`](qa_staging.py), [`qa4.py`](qa4.py) → `out/qa/` | The order on screen against `procedure.yaml`; staging (every part on a table top, a lower shelf or the floor, held up, and at its place by the chapter's end); `video_qa.py` (PR 266's camera gate on the finished file); a still every 2 s from 0:00 to 3:00 and from each chapter's first 30 s in contact sheets, reviewed against `PROCEDURE.md` in [`out/qa/review.md`](out/qa/review.md) |
| 10. Upload | [`describe4.py`](describe4.py) → `out/youtube.json`; [`upload4.py`](upload4.py) → [`out/youtube_upload.json`](out/youtube_upload.json) | The title and description (chapters, sources, "Supersedes version 3"); the upload, public without notifying subscribers, refusing to run twice |

```bash
# from this folder, with the venv used for the fast-track CAD (cadquery, pyvista, python-fcl, kokoro-onnx, ...)
python procedure4.py && python procedure_md.py && python check_procedure.py
python anim4.py plan                              # out/timeline.json
xvfb-run -a python anim4.py render 2              # one chapter; long ones in parts: render 8 0 570
python closeup4.py render ft0 ft1 t3 ft1v
python cards4.py render 0 9
python narration4.py cues && python narration4.py tts
python assemble4.py build                         # $FT_VIDEO/v4.mp4
python qa_order.py && python qa_staging.py && python qa4.py $FT_VIDEO/v4.mp4
python video_qa.py $FT_VIDEO/v4.mp4 --compose-json out/compose.json --out out/qa/video_qa.json   # PR 266's
python describe4.py && python upload4.py $FT_VIDEO/v4.mp4
```

## QA

| Check | Result | Report |
|---|---|---|
| Render gate: order, parts placed twice or never, lines before their ends, tool access | **PASS** (0 hard findings). Open items that don't stop the render: 3 refits, 24 parts with nothing within 1 mm in the model, 19 accepted access items | [`out/check.md`](out/check.md), [`out/gate.json`](out/gate.json) |
| The order on screen against `procedure.yaml` | **PASS**: 0 steps before a prerequisite; all 1,383 steps on screen | [`out/qa/order.md`](out/qa/order.md) |
| Staging: every staged part on a table top, a lower shelf or the floor, held up by its group, and every part put in at its place by the chapter's end | **PASS** in all 8 chapters | [`out/qa/staging.md`](out/qa/staging.md) |
| Camera (PR 266's `video_qa.py` on the finished file) | **PASS** on the uploaded file (72.9 min): 4.7 cuts a minute (limit 10), 0.3% jump frames (limit 3%), median shot 6.0 s (at least 4 s), no shots under 2 s, p95 camera speed 0.015 frame widths a second (limit 0.143). Each chapter on its own also passes (3.6–5.4 cuts a minute, median shot 6.0–8.0 s) | [`out/qa/video_qa.json`](out/qa/video_qa.json) |
| Stills: one every 2 s from 0:00 to 3:00 and from each chapter's first 30 s, checked against `PROCEDURE.md` | See the review | [`out/qa/review.md`](out/qa/review.md), [`sheet-00.jpg`](out/qa/sheet-00.jpg) (0:00–3:00) to `sheet-10.jpg` |
| Narration heard back (faster-whisper base.en) | 51 passages; word match median 0.91, lowest 0.57 (numbers and part names, read back as digits or split words) | [`out/narration_check.json`](out/narration_check.json) |

### Fixed after reviewing the first full render

- **Staged parts floated.** When the staging tables' tops were full, parts sat 160 mm above them with nothing under
  them (S1 and FT-1V). They now go on each table's lower shelf. They slide out sideways and then lift clear of the
  table, both when they're unpacked onto the shelf and when they're taken off it.
- **Loose pieces were staged at their assembled height:** the cabinet stand's tie bars, and the argon stand's
  bracket and panel while its uprights were staged on their own. They're now set down on what is under them.
- **Pieces carried together from different places ended in the wrong place.** A part of the argon header and the
  regulator stayed up to 0.85 m from where it belongs until the end of chapters 5 and 6. Each piece now ends at its
  own place.
- **FT-1V's bellows hose** was laid at its staging place on the floor. It's now laid where it goes.
- **The calendar went backwards** at the start of chapters 4, 5, 6 and 8. Boxes that came during an earlier stage
  showed their delivery day. The day now never comes before the stage starts and never goes back within a chapter.
  The panel's "why" still gives the day each box came. In chapter 1, the panel counts the boxes as they come, from
  Mon Dec 14 (1 box) on.

## What changed from version 3, and why

| Feedback on v3 | In v4 |
|---|---|
| Around 1:00: poor camera perspective, wrong and unrealistic order | The order is generated from the dependency graph and checked before rendering; the camera is planned per shot around the part being worked on, at bench height for bench work, with slower moves and a hold on each finished step |
| Show the frames built piece by piece | Chapter 2: each extrusion, bracket, T-nut and screw in turn, then squaring (both diagonals) and leveling (both rails, shims) before the feet are screwed down |
| Boxes transparent near the beginning; unpacking, each part set where it goes | Chapter 1 (and each stage's own boxes later): see-through boxes on their mock delivery days, each opened, its packing removed, and every part set on the staging tables before it is installed. OSH Cut's flat set is collected in Spanish Fork on its ship day |
| Every fastener on screen with the right tool | Hex keys, drivers and a torque wrench where a torque is given; the first of each kind in full, then faster; counts match `parts.csv` |
| Zoom in on the lasing (~4:00) | A close-up at the end of FT-0, FT-1, FT-1T3 and FT-1V, to scale with a scale bar, the beam on the real scan program, and the spot, melt pool and track width from the process numbers |
| "What is that hanging cylinder?" Explain every part | Every part is named on screen: what it is, maker and model, what it's for and why it is there, and what holds it up. Parts with nothing holding them in the model are flagged as open items |
| Build each module step by step | Each module (cassettes, piston, hopper, window stack, gas panel, cabinet panel, braces, the cube) is built on the assembly table from an exploded view, one part at a time, each step named |

YouTube comments on v3 (`FVzxie8CCY8`) and v2.1 (`id9v5olBjk0`): there were none, so the feedback above is from issue #363.

## Not done, or estimated

- **Fastener geometry** is the model's own (ISO-proportioned solids from `ft_model.py`), not vendor CAD: the vendor
  STEP files in `vendor-cache/` may not be rendered or published.
- **19 tool-access items** remain where the model puts a hex key's axis through a part already in place (15 of them
  FT-1V's KF U-clamp screws behind the centering rings). They're accepted with reasons in `out/access_known.md`, to
  be checked on the real parts.
- **24 parts** have nothing within 1 mm in the model; the panel flags each one as an open item.
- **The hopper fix** (PR 418, #413) hadn't merged when this was rendered: the assembly chapters show the current Ø40
  hopper, and the close-ups show the dose as the fix runs it.
- **Estimates:** the spot (optics model), the melt pools (calibrated model), the dose (DEM), the build times, and
  the mock schedule's dates and costs (rounded to $500).
- **12 unpacks have no box drawn** (chapter 1: McMaster F1, the chiller; 4: Adafruit C2, Digilent C3; 5: Alpha
  Omega G8, Cleatech P1; 6: McMaster H4b G3b G10c; 7: five, from MON1b to M5). None of the model's parts come in
  them, so the camera holds on the work while the panel names what they hold.
- **Tall parts that aren't extrusions are staged standing up**, such as the argon stand's 1.8 m uprights on the
  floor behind the tables. Only extrusions are laid down for staging and stood up as they go in.
- **The calendar compresses some builds.** Each stage's boxes are opened at its start, and the day never goes back.
  So when a stage's last box comes late (S2's on Wed Jan 6), the build that follows is shown on the days after it.
