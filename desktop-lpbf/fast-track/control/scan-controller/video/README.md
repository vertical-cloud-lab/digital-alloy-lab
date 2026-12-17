# Video: FT-1's scan controller board (issue 551)

A narrated video for the students building FT-1. It walks through the custom scan controller board: what it does in
place of the RTC4 card and its Windows PC, its four isolated domains and the fail-safe rule, the layout part by part
(the connector edge, the isolation gaps, the head, laser, field and logic blocks, the 24 V entry, test points and
LEDs), what the simulations show, the enclosure and its place in the cabinet, the interference picture, and what the
board costs from JLC.

**Status: pipeline built; draft with placeholders (phase 1).** The final cut waits for the KiCad renders, the
simulation plots and the enclosure renders, and for the numbers marked TODO in [`scenes.py`](scenes.py).

## What is simulated and what is an estimate

Nothing on the board has been built or measured. Every number in the video is one of these, and the slide's tag line
says which:
- **Simulated:** ngspice (the RS-422 eye, the 0-10 V output, the watchdog's timing, the 24 V input, the isolated
  supplies), the 2D field solver (on-board signal integrity), the field model of the cabinet (interference), the
  thermal model.
- **Model / estimate:** the board's dissipation (about 1.5 W), the shielding numbers, the cabinet's air (44 °C, an
  upper bound from the back-reflection study), the sources' currents and edges in the interference model.
- **Data sheet or protocol:** part ratings, XY2-100's 2 MHz clock and 100 kHz position rate, the laser's 100 µs
  analog response (IPG's guide).
- **Quoted:** JLC's prices, read live on its site.

## How it is made

Python 3.12 (`/tmp/venv312`) with numpy, scipy, matplotlib, pillow, kokoro-onnx, soundfile and faster-whisper, plus
ffmpeg and the Inter font (`fonts-inter`). Scratch files (narration, slides, clips, the MP4) go to `$SCV_SCRATCH`
(default `/tmp/scv`). The scripts and the small outputs are committed; the MP4 goes to YouTube.

| Step | Script | Writes |
|---|---|---|
| Scene list: 29 scenes in 7 chapters, each with its narration, visual, assets and sources | [`scenes.py`](scenes.py) | [`script.md`](script.md) |
| Narration: Kokoro TTS, voice af_heart, speed 1.05, leveled. Cached by text | [`narrate.py`](narrate.py) | `out/narration.json`, WAVs in scratch |
| Word times: Whisper base.en hears each passage back | [`timing.py`](timing.py) | `out/words.json` |
| The board, read from its KiCad file (zones, footprints, pads) | [`board.py`](board.py) | |
| Slides: 1920 × 1080, no text under 24 pt (enforced in [`look.py`](look.py)) | [`slides.py`](slides.py) | PNGs in scratch |
| Clips from frame sequences (the board's orbit, the enclosure's assembly and cabinet views) | [`clips.py`](clips.py) | MP4s in scratch |
| The cut: lead-in, narration, tail per scene, −16 LUFS; headline and tag burned onto clips | [`compose.py`](compose.py) | the MP4, `out/timeline.json`, [`chapters.txt`](chapters.txt) |
| Captions from the written script, timed by the word times | [`captions.py`](captions.py) | [`captions.en.srt`](captions.en.srt) |
| YouTube title and description, links pinned to the pushed commit | [`describe.py`](describe.py) | `description.md` |

```bash
export SCV_SCRATCH=/tmp/scv
/tmp/venv312/bin/python build.py --draft     # placeholders where a picture is missing
/tmp/venv312/bin/python build.py             # the final cut: refuses to run with a missing picture
```

Each scene names its pictures in `scenes.py` as globs under `scan-controller/` (the first match is used):
`kicad/renders/` for the board, `sim/spice/img/video/`, `sim/si/img/video/`, `sim/fields/img/video/` and
`sim/thermal/img/video/` for the plots, `enclosure/img/` and `enclosure/img/video/` for the enclosure. A folder of
two or more PNG frames becomes a clip. The layout scenes draw the board from its KiCad file (`board.py`) and zoom
into each block, so they don't depend on the renders' framing; a close-up render, where one exists, sits beside the
drawing.

Text uses US spelling, and the narration spells names out for the voice ("F T one", "S P thirty-four eighty-five",
"X Y two one hundred"). The captions show the written form.
