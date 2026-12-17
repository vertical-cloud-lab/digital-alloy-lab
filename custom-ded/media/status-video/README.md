# Video: the copper DED study's answer, narrated for the PIs (issue 524, ping 12)

A narrated status video of the copper DED study ([issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469),
[PR 471](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/471)) for the PIs, made for
[issue 524](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/524). It gives the study's answer (build
the aluminum LPBF first and the copper DED second, and start the DED's slow steps now), the leading design CuDED-1,
its cost, what 1 kW of IR prints, safety, why the DED is the better discovery machine, the fast track, and what would
move the DED to first. It ends with seven numbered questions for students and PIs, so the answers can come back as
timestamped comments and become the next pings.

**It reflects the study as merged in PR 471** (`main` at `920f77c4`). The CAD and Pareto children started after
PR 471 are changing the design in parallel; none of their work is in this cut. **[`since-the-video.md`](since-the-video.md)**
is a checked snapshot of what they had found by 07:10 UTC on 2026-12-17 that bears on the video: the fiber
bend rule, a taller head, the laser's real power draw, a larger tilt against back reflection, and the trial's
dates and powder. It also says what each finding means for Q1–Q7, where two children now disagree, and which
scenes a v3 should redo.

**On YouTube:** https://www.youtube.com/watch?v=R2FNKfitGIg (v2, 7:59; unlisted, a preliminary cut, subscribers
not notified; uploaded 2026-12-17). The questions start at [6:41](https://www.youtube.com/watch?v=R2FNKfitGIg&t=401s);
[`questions.md`](questions.md) links each one, [`transcript.md`](transcript.md) is the narration to read instead, and [`contact-sheet.jpg`](contact-sheet.jpg) shows every scene at a glance. The same cut is committed here as
[`cuded-status-v2.mp4`](cuded-status-v2.mp4) (32 MB). The captions ([`captions.en.srt`](captions.en.srt)) are not
attached on YouTube yet: the upload token lacks the captions scope (`out/youtube.json`), so they need the
full-control token or YouTube Studio. v1 is superseded; see [Versions](#versions-and-errata-for-v1).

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
   every scene's numbers are heard inside that scene (110 of 110), and every caption's numbers while that
   caption is up (67 of 67). Frames from each scene match its own slide, and the clip scenes show the right
   seconds of the animation. Result: [`out/cut_check.json`](out/cut_check.json).

The committed figures shown whole (the melt-pool summary, the campaign twin, the Pareto fronts) carry their own
numbers, as committed. The brief named `custom-ded/pareto/` for the Pareto figures, but at `920f77c4` that folder
holds only the option tables (`README.md`, `options.csv`); the fronts drawn from those options are
`custom-ded/fast-track/img/cost_vs_weeks_fronts.png`, which is the one shown. The weeks, cost and feeder charts are
redrawn from the study's numbers (each one a fact in `onscreen.py`), and the CAD stills are the study's own renders
(`custom-ded/cad/out/`).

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
| [`transcript.md`](transcript.md) | the narration as the captions show it, one paragraph per scene, each linked to its time in the video (written by `describe.py`) |
| [`since-the-video.md`](since-the-video.md) | what the 11 child PRs had found by 07:10 UTC on 2026-12-17 that bears on the video, each number checked against the child's file or comment at the commit read and then by an independent reviewer; what it means for each question, where two children disagree, and the scenes a v3 should redo |
| [`stale.py`](stale.py) | before a v3: re-reads every fact's quote at `origin/main` or at each open custom-ded PR's head (`--prs`) and lists the facts whose quote changed, with their scene's time. Snapshot: [`out/stale.md`](out/stale.md) |
| [`answers.py`](answers.py) | collects the answers: reads the comments on issue 524 and PR 527 (and on both uploads when `YOUTUBE_API_KEY` is set), sorts each under its question by its number or by the question on screen at its timestamp (rounded down, as viewers see times), lists everything else as unsorted so nothing is dropped, and drafts a comment for each ping issue the question feeds. Quote-replies, bots and the channel's own comments don't count. Writes `/tmp/cuv/answers.md`; posts nothing. `--selftest` checks the sorting offline (39 cases) |
| [`contact-sheet.jpg`](contact-sheet.jpg), [`sheet.py`](sheet.py) | one frame from the middle of each scene of the uploaded cut, with its time and title, to see the whole video at a glance |
| [`verify_cut.py`](verify_cut.py) | checks the final MP4 end to end: format and length, loudness; a Whisper pass over the whole cut that hears every scene's numbers inside its scene and every caption's numbers while it is up; and frames that show each scene's own slide, with the animation at the right moment in the clip scenes. Result: `out/cut_check.json` |
| [`publish.py`](publish.py) | after the upload: records the video id and file hash (`out/youtube.json`), tries the caption upload and sets the thumbnail; `status` records a later look (privacy, processing, captions, views, comments) as `latest_check` |
| [`captions.en.srt`](captions.en.srt), [`chapters.txt`](chapters.txt), [`description.md`](description.md) | the captions, chapters and description as uploaded |
| [`cuded-status-v2.mp4`](cuded-status-v2.mp4) | the cut as uploaded (v2), 1920 x 1080, 30 fps, 7:59, -16 LUFS |
| `out/` | `factcheck.json`, `narration.json` (each passage's length), `narration_check.json` (the round trip), `timeline.json` (scene times, loudness, file size), `cut_check.json` (the end-to-end check), `youtube.json` (the upload; v1's is `youtube_v1.json`, and its timeline `timeline_v1.json`, for timestamps on v1), `check_all.md` (`custom-ded/check_all.py` on this branch) |

The uploaded cut is committed as `cuded-status-v2.mp4` (32 MB, under the 50 MB limit; its sha256 is in `out/youtube.json`). The narration audio, the slides and working copies of the video stay out of git: they are written to `/tmp/cuv/`.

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
/tmp/venv312/bin/python publish.py status <video-id>     # later: still unlisted and processed? captions, views, comments
python3 describe.py                            # again, so questions.md links each question to its time
/tmp/venv312/bin/python sheet.py               # contact-sheet.jpg, from the committed cut
GH_TOKEN=$DEFAULT_WORKFLOW_TOKEN python3 answers.py   # later: the answers so far, sorted, with drafts for the ping issues
python3 stale.py --prs --out out/stale.md     # later: which of the video's facts the children change
```

## Look and sound

As in the desktop LPBF's $35,000 video (`desktop-lpbf/media/35k-options/` on PR 294's branch):

- Type: Inter. Titles 64 px; all other text at least 48 px on the 1080p frame (the slide helpers refuse smaller).
- Colors: the dataviz skill's reference palette on white, checked with its `validate_palette.js` (`--pairs all`:
  worst color-vision-deficiency ΔE 12.6, normal-vision floor 23.0). The DED is blue #257de0 and the LPBF orange
  #f47230, as in the study's own twin figure. Orange is under 3:1 on white, so every mark in it carries a label in
  ink, and text is never in a series color.
- The animation is the study's text-free `custom-ded/media/cuded1-assembly-run.mp4` (0–26.5 s, 28–54 s and
  74.5–100.5 s), at its own speed, scaled under the title and labeled "Animation, illustrative". Renders are labeled as
  renders, and model results as "Model".
- Narration: Kokoro `af_heart` at speed 1.09, about 170 words a minute (the LPBF video used 1.0; this one is
  faster to stay under 8 minutes). Acronyms are spelled out for the voice (`narrate.SAY`): "DED" alone is read
  as "dead". Nothing on screen is read aloud word for word.
- Each passage has 0.4 s of quiet before it and 0.5 s after. Question cards hold 1 s longer than the narration
  so a viewer can pause. Scenes dip to white for 0.25 s.

## Versions, and errata for v1

v1 (https://www.youtube.com/watch?v=cHQ6MMo9KQU, 7:54, uploaded 2026-12-17 05:22 UTC, unlisted) is superseded by
v2 (https://www.youtube.com/watch?v=R2FNKfitGIg, 7:59, uploaded 2026-12-17 06:19 UTC, unlisted). The upload token
can't delete or edit a video, so v1 stays up, unlisted; its record is [`out/youtube_v1.json`](out/youtube_v1.json),
and v2's description links back to it with a one-line note on what changed. Before v1 went up, an independent read-only review found eight places
where the first draft said more or less than the study, all fixed. After the upload, a second independent review
found no wrong numbers in v1, but the places below where it left out what the study says. Each was checked against
the study at `920f77c4` and is fixed in v2. Times are v1's.

| v1 | What v1 said | What the study says | Source at `920f77c4` |
|---|---|---|---|
| 0:16 | "start the DED's slow steps now, not after the LPBF is running", and nothing on when to build it | start building the DED "when the LPBF prints its first bars or the ONR YIP is funded, whichever comes first" | `compare/README.md`, section 1 |
| 1:46 | building chilled water is enough "if the supply proves cold enough, with flow to spare" | "near 7 °C with 2–4 L/min to spare (both unconfirmed)" | `README.md` |
| 2:40 | the baseline's height and mass, and a rack variant under 2 m | the baseline leaves "only a 67 mm fiber bend" with the real laser's connectors (estimate); the rack variant has a 200 mm bend; decision 10 suggests taking it | `cad/README.md`, `decisions.md` |
| 3:01 | the DED's cost "will likely rise: about six to eight thousand dollars of known items aren't in its bill of materials yet" | the $6,000–8,000 is missing from the audited BOM; the return photodiode is already in the $73,500 | `README.md` |
| 3:24 | "Published walls used less power, so the model is conservative." | only for IR: "Published IR walls ran at about 44–76 % of the model's liquid-pool power, so the IR numbers are conservative" | `README.md` |
| 4:22 | the twin's 540 against 33, with no caveat on screen | a blended feed lifts the LPBF to 158 a year; characterization time is an estimate and decides the DED's count | `compare/README.md`, sections 3 and 7 |
| 5:09 | pulsed MIG "for any copper alloy" | goal 1 is "Any dense Cu-alloy wall (NAB or CuNi wire)"; decision 9 suggests skipping the arc fast track | `README.md`, `decisions.md` |
| 5:43 | the do-now steps, each "drafted" | pings 1–11 were already open as issues 512–516 and 518–523 (posted 2026-12-17 03:57 UTC) | GitHub |
| 6:00 | a funded ONR YIP "would argue for starting the DED in parallel" | "in parallel with the LPBF if a third student is funded" | `compare/README.md`, section 5 |
| 6:49 | Q3 asked the PIs to choose the panel or a new circuit | decision 2 suggests asking Facilities for both in one request (ping 1) first; v2 asks which to fund once both are priced | `decisions.md` |
| 7:33 | Q7: "Which of the six DED subsystems would you take on?", the six not named | the six CAD children: laser and fiber, head, feeders and gas, motion, enclosure, lower bay | `pings/README.md` |

A third, focused check read only the v2 changes before upload. It found no wrong numbers and asked for one
caption change: the twin slide had said "A DED pad counts as much as an LPBF coupon", which reads as a claim; it now
uses the study's own words, "It counts a DED pad and an LPBF coupon the same, though they answer different
questions." Its smaller notes (the safety line's "mirror image off polished copper", Q3's interlock wording on the
card, the CAD children's link in the description) also went in.

v2 also speaks "eight hundred and ten" (the voice paused inside "eight hundred ten" at the new speed, and the round
trip heard "800, 10"), and merges a caption shorter than 0.8 s into the next one.

