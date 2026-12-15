# Video: Desktop LPBF on a $35,000 equipment budget (issue 445)

A narrated walk-through of how the lab could build its desktop LPBF machine on $35,000 of purchases: designs B, K and
C from [PR 436](../../pareto/byu-built/README.md), the laser options, coupons first or E8 bars, what the lab already
owns, make or buy, printed high-temperature parts ([`../../fast-track/printed/high-temp/`](../../fast-track/printed/high-temp/README.md)),
and the questions BYU has to answer. It asks viewers seven numbered questions to answer in the comments.

**Counted:** parts, materials, outside work, tax and shipping. **Not counted:** student and shop time at BYU, which
the video never shows as a cost. Prices over $1,000 are rounded to the nearest $500 on screen and in the narration.

**On YouTube:** [youtu.be/OiqsvLdS9lY](https://youtu.be/OiqsvLdS9lY), uploaded 2026-12-15, public without notifying subscribers; 9:54 long, 26 scenes, 9 chapters ([`chapters.txt`](chapters.txt)) and 7 question cards. Playlist placement, and uploading [`captions.en.srt`](captions.en.srt) in place of YouTube's automatic captions, are left to a session with the channel's full token: a plain run's token is upload-only.

## What is here

| File | What it is |
|---|---|
| [`scenes.py`](scenes.py) | the scene list: chapter, on-screen title, visual, narration, question and sources for each of the 26 scenes |
| [`script.md`](script.md) | the script, one paragraph a scene with what is on screen (written by `scenes.py`) |
| [`facts.py`](facts.py) | every number the slides draw, read from the bills, PR 436's README and the CalculiX results; writes `out/facts.json` |
| [`slides.py`](slides.py) | one 1920 × 1080 picture a scene: charts drawn from `facts.json`, the repo's CAD renders (labeled "Render"), question cards |
| [`narrate.py`](narrate.py) | Kokoro-82M narration (voice `af_heart`), cached by text; `check` transcribes it back with whisper |
| [`compose.py`](compose.py) | cuts the video with ffmpeg and normalizes the sound to −16 LUFS; writes `chapters.txt` and `out/timeline.json` |
| [`describe.py`](describe.py) | writes `description.md` (questions with timestamps, chapters, sources pinned to a commit) |
| [`captions.py`](captions.py) | writes `captions.en.srt`: the script as captions, timed by whisper's word times and the narration's pauses |
| [`chapters.txt`](chapters.txt) | the chapter list |
| [`description.md`](description.md) | the YouTube description as uploaded; the upload helper added one last line linking the request in issue 445 |
| [`captions.en.srt`](captions.en.srt) | 167 caption cues, two lines of at most 42 characters, acronyms written as on screen |
| `out/` | `facts.json`, `narration.json` (each passage's length), `narration_check.json` (the whisper check), `timeline.json` |

The video and its pictures stay out of git: they are written to `/tmp/35k/`.

## Rebuild

```bash
python3 -m venv /tmp/venv312 && /tmp/venv312/bin/pip install kokoro-onnx soundfile numpy scipy matplotlib pillow faster-whisper
# Kokoro's model files: kokoro-v1.0.onnx and voices-v1.0.bin from the kokoro-onnx releases, in /tmp/kokoro/
# fonts: Inter (Debian/Ubuntu package fonts-inter); ffmpeg and espeak-ng from apt
cd desktop-lpbf/media/35k-options
/tmp/venv312/bin/python scenes.py          # script.md
/tmp/venv312/bin/python narrate.py tts     # narration, about 1 min a changed passage on two cores
/tmp/venv312/bin/python slides.py          # pictures
/tmp/venv312/bin/python compose.py         # /tmp/35k/35k-options.mp4
/tmp/venv312/bin/python narrate.py check   # optional: transcribe it back
/tmp/venv312/bin/python captions.py        # captions.en.srt (about 1 min)
python3 describe.py                        # description.md, after pushing (its links are pinned to HEAD)
```

## Look and sound

- Type: Inter. Titles 64 px; all other text at least 48 px on the 1080p frame (the slide helpers refuse smaller).
- Colors: the dataviz skill's reference palette on white, checked with its `validate_palette.js` (blue #257de0,
  orange #f47230, aqua #00b894; worst color-vision-deficiency ΔE 12.6). Orange and aqua are under 3:1 on white, so
  every mark in them carries a text label in ink.
- One axis a chart, no dual axes; the $35,000 line is drawn on every chart of totals.
- Narration: Kokoro `af_heart` at speed 1.0, about 170 words a minute. Acronyms are spelled out for the voice
  (`narrate.SAY`), and nothing on screen is read aloud word for word.
- Question cards hold 2 s longer than the narration so a viewer can pause.
