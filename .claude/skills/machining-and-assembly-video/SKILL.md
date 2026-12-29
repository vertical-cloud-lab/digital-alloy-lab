---
name: machining-and-assembly-video
description: Rules for videos that show parts being machined or assembled. Machining clips are 3-D renders of the posted program on the real machine with the real tool, holder, vise or fixture, stock and part, checked first for collisions, reach and leftover material (machining/render.py). Assembly animations show every step on a checked path with measured visibility. Use before making or revising any machining, build or assembly video.
---

# Machining and assembly videos

Real renders are easier to give feedback on, and making them catches mistakes. The flat top-view clips in
the every-step video never showed that MK-22b's slot couldn't be cut as drawn (issue 670).

## Machining clips

- **Show the posted program** (the file the shop will run) on the machine that runs it: the DM-1, VF-4 or
  ST-25Y in 117 EB, with its table or chuck, the vise or fixture, the stock, and the tool in its holder at
  the program's stick-out. Material comes off as the tool cuts it. Don't use flat toolpath plots or
  stand-in tools.
- **Use the maker's CAD** (the job's `models`) only where its license allows publishing renders of it.
  `vendor-cache/` files are for fit and fidelity checks: never commit them, and don't publish a clip that
  shows one unless the maker's terms allow it. Haas's machine models don't. Anything built from published
  dimensions is labeled approximate on screen.
- **Check before rendering**, and put every problem in the reply as well as in the clip:
  `python machining/render.py <job> --check`. It checks for holder, shank and arbor hits, rapids into
  material, clearance to jaws and parallels, machine travel, and material left on or cut from the finished
  part, compared with its STEP.
- **Steps with no program**, such as a saw cut, get a short program in the job's `inputs/`. Its header
  says it was written for the render. It is checked like any other op (see MK-22b's blank and slot).
- **Order:** a contact sheet first (`--stills 4`), then the clips, then `--result` (the finished part
  against the model).
- **Run:** `xvfb-run -a python machining/render.py machining/jobs/<part>/job.json`. For a new part, copy
  `machining/jobs/MK-22b/job.json` (mills and saws) or `jobs/MK-04-lathe/job.json` (ST-25Y). The README
  lists what isn't simulated yet.

## Assembly animations

The full rules and the reference code are on the fast-track branch:
[`.github/skills/assembly-animation`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65bc2260c943da29b41b5f57f18acf0be961796f/.github/skills/assembly-animation/SKILL.md).
In short:

- **Draw** every part from the model's own meshes, in assembly order: after what it mounts on, internals
  before their lid, a line after both of its fittings.
- **Paths:** every move follows a checked path. Plan it by taking the model apart and reversing that,
  checked with python-fcl. The frame audit must find no part passing into another. Doors swing on their
  hinges, and lines grow along their spine. Nothing fades in place to dodge a path.
- **Each step:** the active part and its mates are in full color, installed parts are muted, and parts in
  front are at 10-30 % opacity. Cut a section for steps inside something.
- **Camera:** pick the best-scoring camera and move it smoothly. While the joint is made, the active part
  must be at least 70 % visible and each mating feature at least 90 %. Measure that on an ID buffer and
  report it.

## Both

- **Rendering:** stills before every frame. Render offscreen under `xvfb-run` in the foreground and push
  each finished piece. Draw text with PIL on the frame. Hear narration back with faster-whisper.
- **Uploading:** use `youtube/yt_service.py`. A finished cut goes up public without notifying subscribers,
  and a test or partial cut goes up unlisted. Then post the one line the `lpbf-slack` skill describes.
- **The README** says which clips weren't redone after the last change.
