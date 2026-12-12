# Fast-track progression video, version 4 (#363)

The whole assembly of the desktop LPBF fast track, S1 to FT-1V, step by step, as a person at the bench would do it:
the boxes arriving (drawn see-through), each part unpacked and set on the staging tables, the frame built from bare
extrusion, every fastener driven with its tool, each module built on the assembly table from an exploded view, and
close-ups of the lasing to scale. It supersedes [version 3](https://youtu.be/FVzxie8CCY8).

**Video:** VIDEO_LINK (CHAPTER_TABLE below).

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
| 9. QA | `out/qa/` | `video_qa.py` (PR 266's camera gate on the finished file); a still every 2 s from 0:00 to 3:00 and from each chapter's first 30 s, checked against `PROCEDURE.md`, in contact sheets |

```bash
# from this folder, with the venv used for the fast-track CAD (cadquery, pyvista, python-fcl, kokoro-onnx, ...)
python procedure4.py && python procedure_md.py && python check_procedure.py
python anim4.py plan                              # out/timeline.json
xvfb-run -a python anim4.py render 2              # one chapter; long ones in parts: render 8 0 570
python closeup4.py render ft0 ft1 t3 ft1v
python cards4.py render 0 9
python narration4.py cues && python narration4.py tts
python assemble4.py build                         # $FT_VIDEO/v4.mp4
```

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
