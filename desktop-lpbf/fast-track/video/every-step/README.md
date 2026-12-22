# Every-step video of FT-1 (issue #476)

A multi-hour, narrated video of FT-1 that shows every step a person takes with a physical part, from the first order
to running smoothly, for the build team's in-depth feedback reviews. Each reviewer can work through it chapter by
chapter and leave timestamped YouTube comments.

**Version 2.1 (Dec 22, 2026)** brings v2 up to date with the twelve orders bought on Dec 18 and the Dec 19
rubber-duck review on PR 294 (`shop/rubber-duck-dec18.md`, `budget-35k/bought.csv`, `shop/out/jan4.csv`, read at
`ef2f433`): the Kentek beam dump and its lens, a planned 1.5° head tilt, no RTC4 (a fallback, with the board's Jan 12
bench gate), port plate S in place of MK-07, loop R and the chiller pick (not bought), the laser's 15 A C13 cord, new
gap banners, and the review's middle case (first tracks about Jan 28, first coupons about Feb 8). Every beat it
changed or added carries a blue marker. Its brief is [`V21.md`](V21.md); what changed, beat by beat, is in
[`CHANGES-V21.md`](CHANGES-V21.md).

**Version 2 (Dec 18, 2026, https://youtu.be/OJ2m_4qL7kQ)** was the design as it stood that morning: the $35,000
hardware cap, the scan controller board in place of the RTC4's Windows PC, the BYU-built screw piston and its three
build modules, the once-through gas across the bed, the 208 V laser circuit and the TEYU chiller, and the return
windows with their incoming tests. Its brief, with the base commit and the open PRs it reads, is [`V2.md`](V2.md). Version 1 (Dec 16,
https://youtu.be/fHOmK-BAYaE, rendered from `4582bad`) stays up; its records are in [`out/v1/`](out/v1/).

<!-- results -->
**Rendered, not uploaded yet** (4:19:08).

| Starts at | Chapter (storyboard) | Beats | Length | Gap banners |
|---|---|---|---|---|
| 0:00:00 | [How to review this video](ch0/STORYBOARD.md) | 17 | 5.2 min | 1 |
| 0:05:13 | [1. Ordering, receiving and incoming tests](ch1/STORYBOARD.md) | 120 | 41.4 min | 20 |
| 0:46:36 | [2. Making parts](ch2/STORYBOARD.md) | 103 | 33.5 min | 29 |
| 1:20:05 | [3. Assembly, step by step](ch3/STORYBOARD.md) | 195 | 41.2 min | 31 |
| 2:01:17 | [4. Wiring and gas](ch4/STORYBOARD.md) | 107 | 33.6 min | 37 |
| 2:34:52 | [5. Installation in CB 154](ch5/STORYBOARD.md) | 62 | 19.1 min | 33 |
| 2:54:00 | [6. Testing and commissioning](ch6/STORYBOARD.md) | 96 | 32.2 min | 30 |
| 3:26:09 | [7. Operation](ch7/STORYBOARD.md) | 105 | 30.1 min | 30 |
| 3:56:16 | [8. Maintenance and failure recovery](ch8/STORYBOARD.md) | 89 | 22.9 min | 26 |
| | **Total** | **894** | **4.32 h** | **237** |

Captions: [`out/v2.1/every-step.srt`](out/v2.1/every-step.srt) (one caption per sentence, timed from the narration). Chapter list: [`out/v2.1/every-step-chapters.txt`](out/v2.1/every-step-chapters.txt).
<!-- /results -->

<!-- v2 -->
**What changed per chapter** (details in [`CHANGES-V2.md`](CHANGES-V2.md)):

| Chapter | Beats | Minutes | Gap banners | Pictures or clips | Rests on open PRs (beats) |
|---|---|---|---|---|---|
| [How to review this video](ch0/STORYBOARD.md) | 7 → 15 | 1.7 → 4.3 | 1 → 1 | 53 % | 562 (4), 561 (2), 500 (1), 556 (1), 563 (1) |
| [1. Ordering, receiving and incoming tests](ch1/STORYBOARD.md) | 123 → 112 | 23.2 → 33.3 (est.) | 31 → 16 | 71 % | 562 (68), 563 (42), 505 (15), 561 (11), 517 (10), 506 (3), 556 (3), 500 (2), 545 (2), 510 (1) |
| [2. Making parts](ch2/STORYBOARD.md) | 134 → 134 | 28.8 → 28.8 (est.) | 26 → 26 | 59 % | none |
| [3. Assembly, step by step](ch3/STORYBOARD.md) | 193 → 193 | 38.0 → 42.0 (est.) | 51 → 51 | 75 % | none |
| [4. Wiring and gas](ch4/STORYBOARD.md) | 101 → 101 | 26.2 → 30.0 (est.) | 33 → 33 | 52 % | none |
| [5. Installation in CB 154](ch5/STORYBOARD.md) | 71 → 71 | 13.2 → 15.3 (est.) | 35 → 35 | 35 % | none |
| [6. Testing and commissioning](ch6/STORYBOARD.md) | 84 → 84 | 27.5 → 31.4 (est.) | 37 → 37 | 64 % | none |
| [7. Operation](ch7/STORYBOARD.md) | 83 → 105 | 21.6 → 31.9 (est.) | 27 → 30 | 57 % | 562 (45), 505 (33), 561 (12), 510 (10), 517 (6), 511 (5), 539 (5), 498 (1), 508 (1) |
| [8. Maintenance and failure recovery](ch8/STORYBOARD.md) | 90 → 90 | 18.7 → 21.5 (est.) | 28 → 28 | 53 % | none |

**Chapters that rest on unmerged work.** A beat that uses an open PR names it in an amber marker at the top right of the screen. The PRs are read at the heads pinned in `es.OPEN_PRS` (see `V2.md`):

| Chapter | Open PRs (beats that rest on each) | Share of the chapter's beats |
|---|---|---|
| How to review this video | 562 (4), 561 (2), 556 (1), 500 (1), 563 (1) | 7 of 15 |
| 1. Ordering, receiving and incoming tests | 562 (68), 563 (42), 505 (15), 561 (11), 517 (10), 506 (3), 556 (3), 500 (2), 545 (2), 510 (1) | 98 of 112 |
| 7. Operation | 562 (45), 505 (33), 561 (12), 510 (10), 517 (6), 511 (5), 539 (5), 498 (1), 508 (1) | 84 of 105 |
<!-- /v2 -->

## How to review

- Work through one chapter at a time. When a step is missing, wrong or out of order, pause and leave a YouTube
  comment with the time stamp.
- Every number on screen carries a label: **source** (read from a file, a datasheet, a quote or a manual), **model**
  (computed by a script or model in the repository), **estimate** (a judgment, an allowance or a mock value) or
  **gap** (not known or not designed yet).
- A red **GAP** banner marks a step that isn't designed yet, a value nobody has, or a question still open with
  Facilities, EHS, the laser safety officer or a vendor. The steps still appear; they are where a review helps most.
  [`GAPS.md`](GAPS.md) lists every banner with its time in the video.
- Nothing has been built yet. Twelve orders were bought on Dec 18 and land on the vendors' estimated dates; every
  other arrival is planned. Made parts are shown from their programs, drawings and models, and the motion comes from
  the assembly model (video v4) where it still matches the design. The narration is a synthetic voice (Kokoro-82M,
  voice af_heart).
- A blue marker at the top right, *changed in v2.1* or *new in v2.1*, means v2.1 changed or added the step. To
  review only what changed since v2, skip to those; [`CHANGES-V21.md`](CHANGES-V21.md) lists them by chapter.
- An amber marker at the top right, *rests on open PR …*, means the step uses work that isn't merged yet. If that
  PR changes before it merges, the step changes with it.
- To read instead of watch: each chapter's `STORYBOARD.md` has every beat (what is on screen, what is said, the
  panel, and its time in the video), and its `README.md` has the sources, the gaps and every value tagged estimate
  or gap. [`out/v2.1/every-step-beats.csv`](out/v2.1/every-step-beats.csv) maps a time in the video to its beat, so a
  timestamped comment leads straight to the storyboard line to fix.

## How it is made

Each chapter is a `storyboard.json` of *beats* ([`SPEC.md`](SPEC.md)). A beat is one step: a picture (a CAD still,
a drawn card, a table, a list, or a clip cut from the v4 assembly animation or from a G-code toolpath animation), a
short spoken passage, and a panel of parts, tools, settings, checks and time. Each chapter's `build_storyboard.py`
writes its storyboard from the repository's own files (the $35,000 plan in `budget-35k/`, `parts.csv`, the shop
plan, the CAD, video v4's procedure, `ftctl`'s config, the reliability study, and the open PRs at the heads pinned in
`es.OPEN_PRS`, read with `es.pr_file`), so a number on screen traces to a file. In v2 the chapters were updated by
parallel agents, one per chapter in its own worktree, then narrated and rendered centrally;
[`CHANGES-V2.md`](CHANGES-V2.md) (from [`v2_changes.py`](v2_changes.py)) says what changed in each. In v2.1, chapters
0, 1, 7 and 8 got a `v21.py` overlay that each builder applies to v2's beats, and chapters 2-6 were edited in their
builders by two parallel agents; every v2.1 number reads PR 294's branch at `es.BASE21` with `es.base_file`, and
[`CHANGES-V21.md`](CHANGES-V21.md) (from [`v21_changes.py`](v21_changes.py)) lists every marked beat.

[`es.py`](es.py) does the rest: `check` (schema, paths, tags, US spelling, length), `preview` (PNG frames),
`tts` (one WAV per sentence, cached by its spoken text), `render` (1080p30 segments, one per beat, cached by
content; the chapter's audio at -16 LUFS; one caption per sentence), `stitch` (the chapters joined without
re-encoding, the SRT and the chapter list), `md` (`STORYBOARD.md`) and `gaps`. Other scripts:
[`tts_worker.py`](tts_worker.py) narrates storyboards as they are written, [`qa_hear.py`](qa_hear.py) transcribes
a sample of the narration with Whisper to catch words Kokoro says badly, [`make_readmes.py`](make_readmes.py) writes
the chapter READMEs and `GAPS.md`, and [`publish.py`](publish.py) writes the YouTube description, uploads, and
copies the captions and timings into `out/`.

```bash
V=desktop-lpbf/fast-track/video/every-step
for n in 1 2 3 4 5 6 7 8; do python $V/ch$n/build_storyboard.py; done   # storyboards (and their stills)
python $V/es.py check 0 1 2 3 4 5 6 7 8
python $V/es.py tts 0 1 2 3 4 5 6 7 8         # Kokoro-82M ONNX files in /tmp/kokoro/
python $V/es.py render 0 1 2 3 4 5 6 7 8
python $V/es.py stitch 0 1 2 3 4 5 6 7 8      # /tmp/es/out/every-step.mp4, .srt, -chapters.txt
python $V/publish.py collect && python $V/publish.py describe && python $V/make_readmes.py
python $V/v2_changes.py                        # CHANGES-V2.md and the v2 table above
python $V/v21_changes.py                       # CHANGES-V21.md (v2 -> v2.1, beat by beat)
```

Some clips need scratch files that the chapter scripts regenerate (chapter 2's G-code animations:
`ch2/gcode_anim.py`; chapter 7's ftctl runs: `ch7/sim_v2.py`). The open PRs are read from `/tmp/pr/<N>` worktrees at
their pinned heads, or with `git show` when those aren't there. The MP4s are not committed: v1 and v2 are on YouTube,
and v2.1's is attached to the draft release "Every-step video v2.1 (issue 476)" on this repo's [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (`every-step-v2.1.mp4`, 514 MB, with its captions, chapter list and `SHA256SUMS`; visible to members while it is a draft, and its link changes each time it is edited) until Sterling uploads it.

## Folders

| Path | What |
|---|---|
| `ch0/` | the opening: what FT-1 is now, what changed since v1, how to review |
| `ch1/` … `ch8/` | one chapter each: `build_storyboard.py`, `storyboard.json`, `assets/`, `README.md`, `STORYBOARD.md`, `CHANGES.md` |
| `out/v2.1/` | v2.1's captions (`every-step.srt`), chapter list, beat timings, `every-step-beats.csv`, and the YouTube title and description (`youtube.json`) |
| `out/v1/` | the same records for v1 (https://youtu.be/fHOmK-BAYaE) |
| `V2.md`, `CHANGES-V2.md` | v2's brief, and what changed per chapter |
| `V21.md`, `CHANGES-V21.md` | v2.1's brief, and every beat it changed or added |
| `GAPS.md` | every gap banner, in playing order |
| `FOLLOWUPS.md` | drafted follow-up requests |
