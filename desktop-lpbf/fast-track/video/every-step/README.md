# Every-step video of FT-1 (issue #476)

A multi-hour, narrated video of FT-1 that shows every step, from the first order to routine maintenance, for the
build team's in-depth feedback reviews. Each reviewer can work through it chapter by chapter and leave timestamped
YouTube comments.

<!-- results -->
**The video:** https://youtu.be/fHOmK-BAYaE (unlisted, 3:18:52). **Each chapter on its own:** 5 of 8 chapters are also up as their own unlisted videos (column *On its own*), with their sections as YouTube chapters.

| Starts at | Chapter (storyboard) | On its own | Beats | Length | Gap banners |
|---|---|---|---|---|---|
| [0:00:00](https://youtu.be/fHOmK-BAYaE?t=0) | [How to review this video](ch0/STORYBOARD.md) |  | 7 | 1.7 min | 1 |
| [0:01:40](https://youtu.be/fHOmK-BAYaE?t=100) | [1. Ordering](ch1/STORYBOARD.md) | [youtu.be/FB8Au08WB_A](https://youtu.be/FB8Au08WB_A) | 123 | 23.2 min | 31 |
| [0:24:50](https://youtu.be/fHOmK-BAYaE?t=1490) | [2. Making parts](ch2/STORYBOARD.md) | [youtu.be/KRh8RKszbUo](https://youtu.be/KRh8RKszbUo) | 134 | 28.8 min | 26 |
| [0:53:39](https://youtu.be/fHOmK-BAYaE?t=3219) | [3. Assembly, step by step](ch3/STORYBOARD.md) | [youtu.be/GeLlwi_VQ54](https://youtu.be/GeLlwi_VQ54) | 193 | 38.0 min | 51 |
| [1:31:40](https://youtu.be/fHOmK-BAYaE?t=5500) | [4. Wiring and gas](ch4/STORYBOARD.md) | [youtu.be/YZkfC2Dk3hQ](https://youtu.be/YZkfC2Dk3hQ) | 101 | 26.2 min | 33 |
| [1:57:53](https://youtu.be/fHOmK-BAYaE?t=7073) | [5. Installation in CB 154](ch5/STORYBOARD.md) | [youtu.be/DMCBY7Cisfc](https://youtu.be/DMCBY7Cisfc) | 71 | 13.2 min | 40 |
| [2:11:04](https://youtu.be/fHOmK-BAYaE?t=7864) | [6. Testing and commissioning](ch6/STORYBOARD.md) | not yet | 84 | 27.5 min | 37 |
| [2:38:34](https://youtu.be/fHOmK-BAYaE?t=9514) | [7. Operation](ch7/STORYBOARD.md) | not yet | 83 | 21.6 min | 28 |
| [3:00:11](https://youtu.be/fHOmK-BAYaE?t=10811) | [8. Maintenance and failure recovery](ch8/STORYBOARD.md) | not yet | 90 | 18.7 min | 29 |
| | **Total** | | **886** | **3.31 h** | **276** |

Captions: [`out/every-step.srt`](out/every-step.srt) (one caption per sentence, timed from the narration). Chapter list: [`out/every-step-chapters.txt`](out/every-step-chapters.txt).
Captions for each chapter's own video: [`out/chapters/`](out/chapters/) (not on YouTube yet: the upload token can't add captions).
<!-- /results -->

## How to review

- Work through one chapter at a time. When a step is missing, wrong or out of order, pause and leave a YouTube
  comment with the time stamp.
- Every number on screen carries a label: **source** (read from a file, a datasheet, a quote or a manual), **model**
  (computed by a script or model in the repository), **estimate** (a judgment, an allowance or a mock value) or
  **gap** (not known or not designed yet).
- A red **GAP** banner marks a step that isn't designed yet, a value nobody has, or a question still open with
  Facilities, EHS, the laser safety officer or a vendor. The steps still appear; they are where a review helps most.
  [`GAPS.md`](GAPS.md) lists every banner with its time in the video.
- Nothing has been bought or built yet. Arrival dates are mock, made parts are shown from their programs and
  drawings, and the motion comes from the assembly model (video v4). The narration is a synthetic voice
  (Kokoro-82M, voice af_heart).
- To read instead of watch: each chapter's `STORYBOARD.md` has every beat (what is on screen, what is said, the
  panel, and its time in the video), and its `README.md` has the sources, the gaps and every value tagged estimate
  or gap. [`out/every-step-beats.csv`](out/every-step-beats.csv) maps a time in the video to its beat, so a
  timestamped comment leads straight to the storyboard line to fix.

## How it is made

Each chapter is a `storyboard.json` of *beats* ([`SPEC.md`](SPEC.md)). A beat is one step: a picture (a CAD still,
a drawn card, a table, a list, or a clip cut from the v4 assembly animation or from a G-code toolpath animation), a
short spoken passage, and a panel of parts, tools, settings, checks and time. Each chapter's `build_storyboard.py`
writes its storyboard from the repository's own files (parts lists, the full BOM of PR 473, the shop plan of PR 466,
video v4's 1,383-step procedure, `ftctl`'s config, the reliability study), so a number on screen traces to a file.
The chapters were written by eight agents in parallel, one per chapter, then narrated and rendered centrally.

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
```

Some clips need scratch files that the chapter scripts regenerate (chapter 2's G-code animations:
`ch2/gcode_anim.py`; chapter 1's PR 473 extract). The MP4s are not committed; the video is on YouTube.

## Each chapter on its own (issue 496)

Chapters 1-8 also go up as their own unlisted videos, so a reviewer can open just the chapter they review. Each is
the chapter MP4 that `es.py render` writes, re-rendered from the storyboards as committed at
[`4582bad`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/4582bad38f8d4946c6c43651b4e2181570aef328/desktop-lpbf/fast-track/video/every-step)
(after PR 477), and `publish.py check-chapters` confirms that its beats start and end on the same frames as in the
full video. A time in a chapter's video plus the chapter's start in the full video (the table above) is the time in
[`out/every-step-beats.csv`](out/every-step-beats.csv); `out/chN.json` has the same beats timed from the chapter's
own start. Each description lists the chapter's sections as YouTube chapters and links the full video at the
chapter's start.

```bash
V=desktop-lpbf/fast-track/video/every-step
python $V/ch2/gcode_anim.py --all             # chapter 2's G-code clips, to /tmp/es/ch2/
# chapter 7's PR 474 clip: ch7/build_storyboard.py's media_474() (sequence_t3_piston.gif played twice)
python $V/es.py tts 1 2 3 4 5 6 7 8 && python $V/es.py render 1 2 3 4 5 6 7 8   # /tmp/es/out/chN.mp4
python $V/publish.py check-chapters           # same timing as the full video's chapters?
python $V/publish.py describe-chapters        # out/youtube_chapters.json: titles and descriptions
python $V/publish.py upload-chapter 1         # unlisted, via youtube/yt_service.py; recorded in out/youtube_upload.json
python $V/publish.py collect-chapters && python $V/publish.py readme
```

Each upload costs 1,600 units of the lab's shared YouTube API quota (10,000 a day, reset at 08:00 UTC), so at most
five chapters go up a day. Captions aren't on YouTube for the chapter videos yet (the upload token can't add them):
`out/chapters/chN.srt` has each chapter's captions, timed to its own video, for a run with the full-control token.

**Still to upload: chapters 6, 7 and 8** (chapters 1-5 went up on Dec 17, 08:01 UTC). Their MP4s were only on that
run's runner, so a follow-up run renders them again from the storyboards at `4582bad`, not from later commits: issue
493's fixes (PR 509) changed chapters 3-8's storyboards after the full video was made, and the chapter videos must keep
its timing. Then it uploads after 08:00 UTC:

```bash
git worktree add /tmp/es-src 4582bad38f8d4946c6c43651b4e2181570aef328 && W=/tmp/es-src/$V
# chapter 7's PR 474 clip: the GIF (sha256 bf923bc5...) played twice
mkdir -p /tmp/es/ch7 && git show HEAD:desktop-lpbf/fast-track/feed-piston/out/mujoco/sequence_t3_piston.gif > /tmp/es/ch7/sequence_t3_piston.gif
ffmpeg -v error -y -stream_loop 1 -i /tmp/es/ch7/sequence_t3_piston.gif -movflags faststart -pix_fmt yuv420p \
  -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" /tmp/es/ch7/feed_piston_t3_x2.mp4
python $W/es.py tts 6 7 8 && python $W/es.py render 6 7 8   # renders from the worktree: /tmp/es/out/ch6.mp4 ...
python $V/publish.py check-chapters 6 7 8     # must print "same timing" for each
python $V/publish.py upload-chapter 6         # then 7 and 8; then collect-chapters 6 7 8 and readme
```

## Folders

| Path | What |
|---|---|
| `ch0/` | the opening: how to review |
| `ch1/` … `ch8/` | one chapter each: `build_storyboard.py`, `storyboard.json`, `assets/`, `README.md`, `STORYBOARD.md` |
| `out/` | captions (`every-step.srt`), chapter list, beat timings, `every-step-beats.csv`, the YouTube record |
| `GAPS.md` | every gap banner, in playing order |
| `FOLLOWUPS.md` | drafted follow-up requests |
