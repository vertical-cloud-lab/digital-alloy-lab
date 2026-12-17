# Every-step video: the storyboard format and the shared renderer

Each chapter is a list of **beats**. A beat is one step on screen: a picture (a still, a card, a table, or a short
clip), a short spoken passage, and a panel of facts. The shared renderer [`es.py`](es.py) turns every chapter's
`storyboard.json` into narration (Kokoro-82M, voice af_heart), 1080p30 segments, a chapter MP4, its SRT and its
beat timings, then stitches the chapters.

## Folders

```
every-step/
  SPEC.md, es.py, README.md        shared: this format, the renderer, the results
  chN/                             one folder per chapter, N = 1..8
    build_storyboard.py            writes storyboard.json from the repo's files (so every number traces to a file)
    storyboard.json                the beats
    assets/                        small committed visuals (PNG, JPG; a clip only if under 10 MB)
    README.md                      sources read, gaps found, what is an estimate
```

Large generated files (frames, long clips, audio) go under `/tmp/es/chN/`, are never committed, and must be
regenerable by the chapter's own script. All paths in a storyboard are either relative to the repository root
(`desktop-lpbf/...`) or absolute under `/tmp/es/`.

## `storyboard.json`

```json
{
  "chapter": 3,
  "title": "Assembly, step by step",
  "beats": [
    {
      "id": "3.0001",
      "section": "S1 · the frame",
      "heading": "Bottom rails into the corner brackets",
      "say": "Two 400 millimeter rails go into the corner brackets first. Each takes four M5 cap screws into T-nuts, finger tight for now.",
      "visual": {"type": "image", "path": "desktop-lpbf/fast-track/video/every-step/ch3/assets/s1-001.png"},
      "facts": [
        {"k": "Parts", "v": "2 × 2020 rail, 400 mm (F1)", "tag": "source"},
        {"k": "Fasteners", "v": "8 × M5×10 SHCS + T-nut", "tag": "source"},
        {"k": "Tool", "v": "4 mm hex key"},
        {"k": "Torque", "v": "finger tight, then 4.5 N·m", "tag": "estimate"},
        {"k": "Check", "v": "rails flush at the corners"},
        {"k": "Time", "v": "6 min", "tag": "estimate"}
      ],
      "gap": "",
      "min_s": 5
    }
  ]
}
```

- `id`: `"<chapter>.<4 digits>"`, unique, in playing order.
- `section`: the sub-part of the chapter (shown small, top left). Short.
- `heading`: the step, in at most about 48 characters (shown large).
- `say`: what Kokoro says. Plain sentences, US spelling, no Markdown, no URLs, no part-number strings it would spell
  out badly (the panel carries those). Units are fine (`mm`, `W`, `N·m`, `°C`, `L/min`, `ppm`): `es.py` speaks them.
  Prices over $1,000 rounded to the nearest $500.
- `visual`: one of
  - `{"type": "title", "text": "...", "sub": "..."}`: a title card (chapter or section opener). No panel.
  - `{"type": "image", "path": "...", "caption": "optional, one short line"}`: a still, fitted into the picture area.
  - `{"type": "list", "title": "...", "rows": [{"text": "...", "value": "...", "tag": "source"}]}`: up to 9 rows.
  - `{"type": "table", "title": "...", "cols": ["...", "..."], "rows": [["...", "..."]], "tags": ["source", "..."]}`:
    up to 10 rows; `tags` (optional) is one tag per row.
  - `{"type": "clip", "path": "...mp4", "t0": 0.0, "t1": 12.0, "speed": 1.0, "caption": "..."}`: a stretch of a
    video, fitted into the picture area; held on its last frame if the narration runs longer.
  - add `"full": true` to an image, list, table or clip to use the whole width (no panel).
- `facts`: the panel, at most 6 rows. `k` is the label (Parts, Fasteners, Tool, Torque, Setting, Check, Pass if,
  Time, Who, Arrives, Cost...), `v` the value, short. `tag` is required on any row that has a number:
  - `source`: read from a file, a datasheet, a quote or a manual (say which in the chapter's README);
  - `model`: computed by a model or script in the repo (CAD, FEA, CFD, DEM, the schedule);
  - `estimate`: a judgment, an allowance, or a mock value;
  - `gap`: not known or not designed yet.
- `gap`: if set, a red banner across the bottom of the picture, e.g. `"Not designed yet: the fiber mast's base plate"`,
  `"Open with Facilities: the 208 V circuit"`. Show gaps; don't skip steps because they're unknown.
- `min_s`: hold the beat at least this long (for a dense table, ~1 s per row). The beat lasts
  max(narration + 0.8 s, `min_s`, clip length).

## Screen layout (1920 × 1080)

- Top band (0-110 px): chapter and section, small; the heading, large.
- Picture area with panel: x 40-1340, y 120-1000 (1300 × 880). Without panel (`full`): x 40-1880.
- Panel: x 1370-1880, y 120-1000; each row a small label over a large value with its tag as a colored word
  (source green, model blue, estimate amber, gap red).
- Gap banner: y 930-1000 over the picture area.
- Keep the bottom 80 px clear: YouTube's captions sit there.

Draw your own stills at **1300 × 880** (or 1840 × 880 for `full`), dark background `#0d1117`, light text, large
type (labels at least 28 px at that size), so they need no scaling.

## Renderer commands

```bash
ES=desktop-lpbf/fast-track/video/every-step/es.py
/tmp/venv/bin/python $ES check 3            # schema, paths, tags, estimated length; fast
/tmp/venv/bin/python $ES preview 3 --n 6    # PNG frames of 6 spread beats to /tmp/es/preview/ch3/; fast
/tmp/venv/bin/python $ES tts 3              # narration for every beat (heavy: waits for a render slot)
/tmp/venv/bin/python $ES render 3           # /tmp/es/out/ch3.mp4 + .srt + .json (heavy: waits for a slot)
/tmp/venv/bin/python $ES stitch             # all chapters -> /tmp/es/out/every-step.mp4, .srt, chapters.txt
```

Pass `--root <worktree>` to run against another checkout. **At most two heavy jobs run at once on this runner**:
anything that renders 3D, encodes video, or synthesizes speech takes a slot first, with

```python
import sys; sys.path.insert(0, "desktop-lpbf/fast-track/video/every-step")
from es import heavy_slot
with heavy_slot("ch3 cad stills"):
    ...
```
