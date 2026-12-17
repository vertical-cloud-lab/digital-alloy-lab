# Video: FT-1's scan controller board (issue 551)

A narrated video for the students building FT-1. It walks through the custom scan controller board: what it does in
place of the RTC4 card and its Windows PC, its four isolated domains and the fail-safe rule, the layout part by part
(the connector edge, the isolation gaps, the head, laser, field and logic blocks, the gate permit, the 24 V entry,
test points and LEDs), what the simulations show, the enclosure and its place in the cabinet, the interference
picture, and what the board costs from JLC.

**Status: uploaded, unlisted: <https://youtu.be/SeodDh1bAXo>** (9:55, 31 scenes, 2026-12-17). This is the second cut,
made after the pinout review ([`../README.md`](../README.md#found-by-the-pinout-review-fixed-on-this-board)):
the renders show the corrected board, the head scene says five transceivers are fitted, the closing scene says
what the review found, and the prices are the re-priced ones. It also has the deck audit's re-run numbers (13.9 µs
settling, below 1 V 1.9 µs after ARM drops, the surge at C1's 1 Ω ESR). Every number is read from the results at build
time ([`results.py`](results.py)). The cut was built from commit `b2c577b8`, and the description's links are
pinned to it. The captions ([`captions.en.srt`](captions.en.srt)) are in the repository, not yet on YouTube: the
upload token can't add captions or playlist entries, so that needs YouTube Studio or the full-control token.

The first cut, <https://youtu.be/XVwDMyWYKVA> (9:49, built from `961b0ee9`), is superseded. It quoted $389 and
$555, said six transceivers, showed the three surge diodes the old way round, and had the 0-10 V numbers from decks
without C44 (12.9 µs, 1.1 µs). The upload token can't delete it; YouTube Studio can.

## What is simulated and what is an estimate

Nothing on the board has been built or measured. Every number in the video is one of these, and the slide's tag line
says which:
- **Simulated:** ngspice (the RS-422 eye, the 0-10 V output, the watchdog's timing, the 24 V input, the isolated
  supplies), the 2D field solver (on-board signal integrity), the field model of the cabinet (interference), the
  thermal model.
- **Model / estimate:** the board's dissipation, the shielding numbers, the air around the box (44 °C, a bounding case), the sources' currents and edges in the interference model, the cable
  transients, JLC's assembled and delivered totals (built from live reads) and the lead time.
- **Data sheet or protocol:** part ratings, XY2-100's 2 MHz clock and 100 kHz position rate, the laser's 100 µs
  analog response (IPG's guide).
- **Quoted:** JLC's bare-board price and shipping, read live on its site.

## How it is made

Python 3.12 (`/tmp/venv312`) with numpy, scipy, matplotlib, pillow, kokoro-onnx, soundfile and faster-whisper, plus
ffmpeg and the Inter font (`fonts-inter`). Scratch files (narration, slides, clips, the MP4) go to `$SCV_SCRATCH`
(default `/tmp/scv`). The scripts and the small outputs are committed; the MP4 goes to YouTube.

| Step | Script | Writes |
|---|---|---|
| The numbers, read at build time from the results (`sim/*/out/*.json`, `enclosure/out/`, `kicad/out/jlc_*.json`); a missing one reads TODO | [`results.py`](results.py) | |
| Scene list: 31 scenes in 7 chapters, each with its narration, visual, assets and sources | [`scenes.py`](scenes.py) | [`script.md`](script.md) |
| KiCad 3D renders of the routed board (top, bottom, perspective), cached by the hash of the board and the module model | [`renders.py`](renders.py) | PNGs and `renders.json` in scratch |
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
/tmp/venv312/bin/python build.py             # the final cut: refuses a missing picture or a TODO number
```

Each scene names its pictures in `scenes.py` as globs under `scan-controller/` (the first match is used):
`sim/spice/img/video/`, `sim/si/img/video/`, `sim/fields/img/video/` and `sim/thermal/img/video/` for the plots,
`enclosure/img/video/` for the enclosure. A folder of two or more PNG frames becomes a clip. A plot loses its own
title band (the slide's headline and tag replace it) and fills the frame below the headline. The layout scenes crop
`renders.py`'s top render by board coordinates: the block stays bright, the rest is dimmed, and each part the
narration names gets a box from its KiCad footprint (`board.py`) and a label, with a locator of the whole board
beside it. The render is made from a copy of the routed board in scratch, with the DC-DC modules' 3D model from
`kicad/lib/3d/` beside it.

Text uses US spelling, and the narration spells names out for the voice ("F T one", "S P thirty-four eighty-five",
"X Y two one hundred"). The captions show the written form.
