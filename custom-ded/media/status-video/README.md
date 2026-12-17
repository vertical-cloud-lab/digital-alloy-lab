# Video: the copper DED study's answer, narrated for the PIs (issue 524, ping 12)

A narrated status video of the copper DED study ([issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469),
[PR 471](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/471)) for the PIs, made for
[issue 524](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/524). It gives the study's answer (build
the aluminum LPBF first and the copper DED second, and start the DED's slow steps now), the leading design CuDED-1,
its cost, what 1 kW of IR prints, safety, why the DED is the better discovery machine, the fast track, and what would
move the DED to first. It ends with seven numbered questions for students and PIs, so the answers can come back as
timestamped comments and become the next pings.

**It reflects the study as merged in PR 471** (`main` at `920f77c4`). The CAD and Pareto children started after
PR 471 are changing the design in parallel; none of their work is in this cut.

**On YouTube:** https://www.youtube.com/watch?v=cHQ6MMo9KQU (unlisted, a preliminary cut, subscribers not
notified; uploaded 2026-12-17). The questions start at [6:31](https://www.youtube.com/watch?v=cHQ6MMo9KQU&t=391s);
[`questions.md`](questions.md) links each one. The captions ([`captions.en.srt`](captions.en.srt)) are not attached
on YouTube yet: the upload token lacks the captions scope (`out/youtube.json`), so they need the full-control token
or YouTube Studio.

## How the numbers are checked

Every number in the video comes from the committed study, and four checks hold it there:

1. **Against the study** ([`factcheck.py`](factcheck.py)). Each spoken number is a *fact* in
   [`scenes.py`](scenes.py): the words as spoken, the study file, and the exact text in that file. Each number a
   slide draws is a fact in [`onscreen.py`](onscreen.py). The check reads every quote at commit `920f77c4` with
   `git show`, so later edits on other branches can't make a stale number pass. It also fails if the narration
   speaks a number that no fact covers. Result: [`out/factcheck.json`](out/factcheck.json).
2. **Against the voice** ([`narrate.py`](narrate.py) `check`). faster-whisper transcribes each passage back. Two
   scores come back: the word match after both sides are put in one form, and every number in the passage as a value
   (so "$73,500" and "seventy-three and a half thousand dollars" agree), with any number the voice swallowed or said
   wrong. Result: [`out/narration_check.json`](out/narration_check.json).
3. **Against the captions** ([`captions.py`](captions.py) `check`). Captions show numerals ("$73,500"); each
   numeral form is checked to carry the same values as the words the voice speaks.
4. **In the finished cut** ([`verify_cut.py`](verify_cut.py)). Whisper hears the uploaded MP4 once, start to end:
   every scene's numbers are heard inside that scene (109 of 109), and every caption's numbers while that
   caption is up (68 of 68). Frames from each scene match its own slide, and the clip scenes show the right
   seconds of the animation. Result: [`out/cut_check.json`](out/cut_check.json).

The committed figures shown whole (the melt-pool summary, the campaign twin, the Pareto fronts) carry their own
numbers, as committed.

## What is here

| File | What it is |
|---|---|
| [`scenes.py`](scenes.py) | the scene list: chapter, title, visual, narration, question, and the source of every spoken number |
| [`script.md`](script.md) | the script, one paragraph a scene with what is on screen and its sources (written by `scenes.py`) |
| [`onscreen.py`](onscreen.py) | every number the slides draw, with its source |
| [`factcheck.py`](factcheck.py) | checks the spoken and on-screen numbers against the study at `920f77c4` |
| [`narrate.py`](narrate.py) | Kokoro-82M narration (voice `af_heart`), cached by text; `check` is the Whisper round trip |
| [`slides.py`](slides.py) | one 1920 x 1080 picture a scene: charts, the committed figures, CAD renders, question cards |
| [`compose.py`](compose.py) | cuts the video with ffmpeg (stills, and clips of the animation under a title band), normalizes the sound to −16 LUFS, writes `chapters.txt` and `out/timeline.json` |
| [`captions.py`](captions.py) | writes `captions.en.srt`, timed by Whisper's word times and the narration's pauses |
| [`describe.py`](describe.py) | writes `description.md` and `title.txt` (questions with timestamps, chapters, sources pinned to commits), and `questions.md` |
| [`questions.md`](questions.md) | Q1–Q7 as asked, each with the decision it settles, the ping it feeds and a link to its time in the video |
| [`verify_cut.py`](verify_cut.py) | checks the final MP4 end to end: format and length, loudness; a Whisper pass over the whole cut that hears every scene's numbers inside its scene and every caption's numbers while it is up; and frames that show each scene's own slide, with the animation at the right moment in the clip scenes. Result: `out/cut_check.json` |
| [`publish.py`](publish.py) | after the upload: records the video id and file hash (`out/youtube.json`), tries the caption upload and sets the thumbnail |
| [`captions.en.srt`](captions.en.srt), [`chapters.txt`](chapters.txt), [`description.md`](description.md) | the captions, chapters and description as uploaded |
| `out/` | `factcheck.json`, `narration.json` (each passage's length), `narration_check.json` (the round trip), `timeline.json` (scene times, loudness, file size), `cut_check.json` (the end-to-end check), `youtube.json` (the upload) |

The video, the narration audio and the slides stay out of git: they are written to `/tmp/cuv/`.

## Rebuild

```bash
python3 -m venv /tmp/venv312 && /tmp/venv312/bin/pip install kokoro-onnx soundfile numpy scipy matplotlib pillow faster-whisper
# Kokoro's model files (Apache-2.0): kokoro-v1.0.onnx and voices-v1.0.bin from
#   https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0, in /tmp/kokoro/
# apt: ffmpeg, espeak-ng, fonts-inter
cd custom-ded/media/status-video
python3 scenes.py                              # script.md, and the scene checks
/tmp/venv312/bin/python factcheck.py           # every number against the study at 920f77c4
/tmp/venv312/bin/python narrate.py tts         # narration, about 2 min on the 4-core runner (cached by text)
/tmp/venv312/bin/python narrate.py check       # Whisper round trip, about 2 min
/tmp/venv312/bin/python slides.py              # pictures, about 30 s
/tmp/venv312/bin/python compose.py             # /tmp/cuv/cuded-status.mp4, about 3.5 min
/tmp/venv312/bin/python captions.py check      # caption numerals carry the spoken values
/tmp/venv312/bin/python captions.py            # captions.en.srt, about 1.5 min
/tmp/venv312/bin/python verify_cut.py          # the final MP4 end to end, about 2 min
python3 describe.py                            # description.md, after pushing (links pinned to HEAD)
pip install -r ../../../youtube/requirements.txt
python ../../../youtube/yt_service.py upload /tmp/cuv/cuded-status.mp4 --title "$(cat title.txt)" \
    --description "$(cat description.md)" --privacy unlisted
/tmp/venv312/bin/python publish.py record <video-id>     # out/youtube.json
/tmp/venv312/bin/python publish.py captions <video-id>   # refused by the upload-only token (see publish.py)
/tmp/venv312/bin/python publish.py thumbnail <video-id>  # the title card
python3 describe.py                            # again, so questions.md links each question to its time
```

## Look and sound

As in the desktop LPBF's $35,000 video (`desktop-lpbf/media/35k-options/` on PR 294's branch):

- Type: Inter. Titles 64 px; all other text at least 48 px on the 1080p frame (the slide helpers refuse smaller).
- Colors: the dataviz skill's reference palette on white, checked with its `validate_palette.js` (`--pairs all`:
  worst color-vision-deficiency ΔE 12.6, normal-vision floor 23.0). The DED is blue #257de0 and the LPBF orange
  #f47230, as in the study's own twin figure. Orange is under 3:1 on white, so every mark in it carries a label in
  ink, and text is never in a series color.
- The animation is the study's text-free `custom-ded/media/cuded1-assembly-run.mp4` (0–26.5 s, 28–54 s and
  74–101.5 s), at its own speed, scaled under the title and labeled "Animation, illustrative". Renders are labeled as
  renders, and model results as "Model".
- Narration: Kokoro `af_heart` at speed 1.08, about 170 words a minute (the LPBF video used 1.0; this one is
  faster to stay under 8 minutes). Acronyms are spelled out for the voice (`narrate.SAY`): "DED" alone is read
  as "dead". Nothing on screen is read aloud word for word.
- Each passage has 0.4 s of quiet before it and 0.5 s after. Question cards hold 1.5 s longer than the narration
  so a viewer can pause. Scenes dip to white for 0.25 s.
