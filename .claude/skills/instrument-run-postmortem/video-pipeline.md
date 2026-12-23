# Video pipeline: pull, transcribe, read frames, align to a second camera

**Contents:** [The footage](#the-footage) · [1. Pull](#1-pull) · [2. Transcribe](#2-transcribe) · [3. Frames and displays](#3-frames-and-displays) · [4. Put the operator video on the lab clock](#4-put-the-operator-video-on-the-lab-clock) · [5. Literature check (2026-12-02)](#5-literature-check-2026-12-02)

This is what ran in the Oct 29, 2026 session
([run 40803396076](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/40803396076)). The
workflow hid the session's tool output ("Running Claude Code via SDK (full output hidden for security)" in the
log), so the exact commands and versions are not in the log. What follows comes from the committed files on
[PR 230](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28),
the progress versions of the answer comment, and the training-video tools the session reused from
[PR 173](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/tools).

Shorthand: `README` below means
[`atomizer-runs/2026-10-28/README.md` at 413e717](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/README.md).

## The footage

| Role | In the record | Notes |
|---|---|---|
| Operator video of the bad run | Gage's 55-min YouTube upload `NZWmk5PqQhg`, from a phone worn on his collar ("head camera") | He opens with "Alright. Claude, this is for you. Your time right now is 4.07." |
| Operator video of the last good run | The 12-min Oct 27 pour video `2brsz-90seg`, mostly a hand-held close-up of the ports | Used for the displays and the operator's words. It could not be timed. |
| Fixed room camera | The lab's room livestream on YouTube: the afternoon broadcast `FYp3AgZ9UDU`, 13:00–21:00 MDT, 256×144 at 2 fps, with the lab clock burned into every frame as `YYYY-MM-DD_HH-MM-SS` | The reference clock |

## 1. Pull

The README: "YouTube refuses CI runners ("Sign in to confirm you're not a bot")". What worked was an SSH SOCKS tunnel to a machine on the lab's campus network (in the record, a Raspberry Pi). Nothing
was installed or changed on that machine. The two command fragments are from the README:

```bash
ssh -N -D 127.0.0.1:1080 <user>@<machine-on-a-campus-or-home-network>   # leave it running while you download
yt-dlp --proxy socks5://127.0.0.1:1080 --js-runtimes node <url>          # plus your format and output flags
```

The record doesn't say how the tunnel was kept open, or which yt-dlp format and output flags were used.
`--js-runtimes node` tells yt-dlp to use Node.js for YouTube's player JavaScript.

Two more lessons, verbatim from the README:
- "The googlevideo segment URLs only worked through the same proxy, and without a custom User-Agent."
- "A broadcast that has just ended offers only DASH, so [`tools/dash_frags.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/tools/dash_frags.py) fetches
  `&sq=N` fragments (2 s each from the start). An archived one serves HLS, which
  [`tools/hls_window_par.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/tools/hls_window_par.py) cuts by time."

The room stream was needed while it was still live. At 02:25 UTC the progress comment noted "the afternoon broadcast
becomes an archive at 03:00 UTC".

The two scripts that ran are copied, unchanged, into [`scripts/`](scripts/). Both have the proxy hard-coded as
`socks5h://127.0.0.1:1080`.

```bash
# The input is yt-dlp's JSON for the broadcast. The script reads formats[].url and formats[].http_headers.
# The -J command itself is an inference from those fields; it isn't recorded.
yt-dlp --proxy socks5://127.0.0.1:1080 --js-runtimes node -J "https://www.youtube.com/watch?v=<id>" > fmt.json
python scripts/dash_frags.py fmt.json 160 frags/ 5350 7400   # what ran: format 160 (256x144), fragments 5350-7400 = 15:59:46-17:08 MDT
python scripts/hls_window_par.py <id> <format> <start_s> <end_s> out.ts   # archived broadcast: a time window of the HLS stream
```

How the 2,051 fragments were joined into one file for `stream_sync.py` isn't recorded.

## 2. Transcribe

**What ran.** The transcript headers say: "Whisper `large-v3-turbo` (faster-whisper, int8, beam 5, CPU), English, no
VAD. Full `large-v3` ran about four times slower than real time on the 4-core runner, so it was used only to re-check
short passages"
([transcript-oct28-video1.md](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/transcript-oct28-video1.md)).
For `large-v3-turbo`, the training-video work measured "about 4× realtime when it has the machine to itself, 2× or less
when sharing it with renders"
([PR 173 README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/README.md)).
So the two models differ by roughly 8 to 16×. In this session, the progress comment said transcription was "running now"
at 02:16 UTC and "about half done" at 02:25, and the 55-min transcript was committed at 02:38.

**The script.** The session's transcription script wasn't committed. The closest committed ones use the same model:
- [`transcribe.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/tools/transcribe.py):
  `WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=os.cpu_count())` with
  `BatchedInferencePipeline`, `batch_size=8` and word timestamps. Segments are re-cut at sentence ends or every
  12 s. VAD is off for "machine noise with speech underneath, which the voice-activity filter drops whole". Its
  audio fetch uses lab-specific environment variables, so replace that part.
- [`recheck_clips.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/tools/recheck_clips.py):
  short windows decoded again, not batched, no VAD, word timestamps, beam 5 (beam 1 as a second opinion).

Here are the recorded settings as one call. This is **untested** as written; it's reconstructed from the transcript
header:

```python
from faster_whisper import WhisperModel
model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")   # "large-v3" for re-checks only
segments, info = model.transcribe("video.m4a", language="en", beam_size=5, vad_filter=False, word_timestamps=True)
for s in segments:
    print(f"{s.start:8.1f}  {s.text.strip()}")
# transcribe.py instead decodes with `ffmpeg -v error -i <file> -f f32le -ac 1 -ar 16000 -` and passes the array.
```

**Output format.** The committed transcript is a table with three columns: Video | Lab time (MDT) | Speech. Each video
time links into the video (`https://youtu.be/<id>?t=<seconds>`), and the lab time is the video time plus the offset
from section 4. The header gives the model, the settings and the known mis-hearings: "graining" comes out as
"burning", "printing" or "Grandpush", and "boron nitride" as "boron nitrate" or "forearm headshot". The header also
says "Lines Whisper invents in silent stretches ("Thank you.", "Let's go.") are dropped." Whisper's `initial_prompt`
with the instrument's vocabulary might cut the mis-hearings. That is **untested**.

**Which passages got `large-v3`.** The answer says the re-check "changed a few words in Gage's post-pour remarks".
Those words carried the meaning:

| Source | Video 51:44–51:54 |
|---|---|
| `large-v3-turbo`, as committed in the transcript | "I don't know, but I guess maybe I should have." / "I just kept everything the same because that worked really well, I don't know what the" / "deal is." |
| Quoted in the README and the answer, after the `large-v3` re-check | "Maybe I should have just kept everything the same because that worked really well." |

The answer says "both versions are noted in the README". In the files, though, the README has only the second
version and the transcript only the first, and neither says which model produced which. Re-check every line you
quote, and label each quote with its model.

## 3. Frames and displays

- **Displays read frame by frame.** On both videos the session read the induction generator (temperature, power,
  crucible pressure, minutes into the pour), the ultrasonic HMI (scan frequency, amplitude, running frequency, power)
  and the viewport. It cropped the five frames the answer cites into
  [`frames/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/frames),
  named after what they show, for example `oct27-generator-1.48bar-2.6min-grain.jpg` and
  `oct28-hmi-ultrasonic-at-start.jpg`. The crop commands weren't committed. For a single frame, `stream_sync.py`'s
  `grab()` does `ffmpeg -v error -ss <t> -i <file> -frames:v 1 -vf scale=W:H:flags=<f> -f image2pipe -vcodec png -`.
- **Contact sheets with the room camera inset.** `stream_sync.py sheet` built two sheets: the whole video every 150 s,
  and the pour every 10 s. Each tile is labelled with the video time and the lab time, and the inset's burned-in clock
  has to match the label
  ([`room-stream/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/room-stream)).
- PR 173's [`keyframes.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/tools/keyframes.py)
  (scene changes plus a frame every 2 min) was used on the training videos. There's no record of it being used in
  this session.

## 4. Put the operator video on the lab clock

**Why it's needed.** The phone videos carry no recording time on YouTube. `stream_sync.py`'s docstring says "no
creation time in fileDetails, recordingDetails empty". The room stream does carry the time, and the room camera sees
the operator move whenever the collar camera's picture moves.

**What ran.** The README says "Matching the head camera's motion against the room's motion (`stream_sync.py align`
from PR #173) puts the video's start at **16:07:42 MDT**." The script is copied into
[`scripts/stream_sync.py`](scripts/stream_sync.py). Its subcommands are below; the file names and the sheet window
are examples:

```bash
python scripts/stream_sync.py clock  stream.mp4 stream-clock-ocr.csv     # OCR the clock every 30 s; prints the implied start
python scripts/stream_sync.py motion stream.mp4 stream.npy --grid        # room: change per 0.5 s on a 4x4 grid under the overlay
python scripts/stream_sync.py motion phone.mp4  phone.npy                # phone: change per 0.5 s of the whole picture (64x36)
python scripts/stream_sync.py align  stream.npy 15:59:46 phone.npy --out alignment.json
python scripts/stream_sync.py sheet  run.json <video_id> 10 2820 3060 pour-every-10s.jpg   # 47:00-51:00 every 10 s
```

**The method, as coded:**
1. **Clock check.** Crop the overlay every 30 s, upscale it 4×, invert it, threshold it and run `tesseract --psm 7`
   on it with a digit whitelist. Each read gives an implied start (overlay time minus offset). In the record 125 of 137
   crops read cleanly, and all gave 15:59:46, so the stream had no gaps or steps in that window
   ([`stream-clock-ocr.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/room-stream/stream-clock-ocr.csv)).
2. **Motion series.** Take the mean absolute frame difference at 2 samples/s, apply `log1p`, and smooth with a 2 s
   moving average.
3. **Correlate.** Sum the room's 16 grid cells into one series, then compute the Pearson r of the phone series
   against every window of it. The best offset is the peak, and the runner-up is the best r more than 60 s away from
   it.
4. **Halves check.** Align each half of the phone series on its own within ±20 min of the peak. Both halves must give
   the same offset.
5. **Result** ([`alignment.json`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/room-stream/alignment.json)):
   `"stream_offset_s": 476.0, "r": 0.764, "runner_up_r": 0.177, "halves_offset_s": [476.0, 476.0]`, which puts the
   start at 16:07:42 and the end at 17:03:14. It also agreed with Gage's spoken "4.07" and with the inset clocks on the
   sheets.

**When to reject a match.** The Oct 27 video was rejected. The README says: "the best peaks were all r ≈ 0.43–0.45,
and the overall best would end after the video was uploaded (17:26 MDT)" and "most of that video is a hand-held
close-up of the ports." "So the Oct 27 pour isn't timed here." A month later the provenance record still says "The
run's clock time isn't known" for that run
([Nov 25 answer](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-7175740917)).
Ask operators to say the clock time on camera, and to keep the camera on their body rather than in their hand.

**What the room camera added as evidence:**
- "the room camera shows you bending down at 16:56:26", in support of a question about whether the plate was moved
  mid-pour;
- "Gage stays at the machine for the whole pour."

**Adapting it.** The overlay crop (190×28 at 2,2), the clock regex and the 24 skipped rows in `motion --grid` fit that
stream's overlay. Change them for yours. The script needs `ffmpeg`, `tesseract`, `numpy`, `Pillow` and the DejaVu
Sans Bold font, and runs on CPU. The record doesn't say how long the alignment took.

## 5. Literature check (2026-12-02)

From Edison's `postmortem_methods` answer ([`edison-trajectories/skills-pr312-check/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/issue-310-20261202-0409/edison-trajectories/skills-pr312-check)) and a manual search on 2026-12-02. Every DOI below was checked against Crossref.

- **Without VAD, Whisper invents text on non-speech.** Barański et al. 2025
  ([10.1109/ICASSP49660.2025.10890105](https://doi.org/10.1109/ICASSP49660.2025.10890105)) measured hallucinations
  caused by non-speech audio. `large-v3` produced text on 40.3 % of the non-speech clips. Silero VAD, then removal of
  stock phrases (a "bag of hallucinations") and of loops, brought that near zero. Koenecke et al. 2024
  ([10.1145/3630106.3658996](https://doi.org/10.1145/3630106.3658996)) found whole invented phrases in about 1 % of
  transcripts, 38 % of them harmful, more often for speakers with long non-vocal stretches. They didn't test VAD as a
  fix. The record kept VAD off because VAD dropped speech under machine noise.
  If you do the same, delete stock lines and loops and say so, as the record did with "Thank you." and "Let's go."
- **A second Whisper model isn't independent.** `large-v3-turbo` is `large-v3` pruned from 32 decoder layers to 4
  and fine-tuned: 809 M parameters against 1,550 M, about 8× faster, with "minor quality degradation" (its model
  card, https://huggingface.co/openai/whisper-large-v3-turbo). The two share training data and failure modes. Their agreement is a screen, not proof. Listen to any quote the answer rests
  on.
- **Untested:** `condition_on_previous_text=False`, an `initial_prompt` holding the instrument's vocabulary, and
  faster-whisper's `hallucination_silence_threshold`. No controlled study of these on noisy lab speech was found.
- **Sync acceptance.** Published methods use audio or visual events, clocks in view, or motion and geometric
  consistency. None gives a threshold for Pearson's r. Accept an offset on a unique peak, a plausible lag and
  agreement between independent anchors; here those were both halves, the spoken time and the inset clocks.
  - The nearest published acceptance rule comes from PIV. There, a first-to-second correlation peak ratio above about
    1.2 is the usual cut, and about 2 rejects spurious matches (Xue et al. 2014,
    [10.1088/0957-0233/25/11/115301](https://doi.org/10.1088/0957-0233/25/11/115301)).
  - The record's 0.764 / 0.177 ≈ 4.3 passes easily. The rejected video's several peaks at 0.43–0.45 give a ratio near 1.
  - Calibrate on clips with known offsets before trusting any threshold. For a long
  recording, check drift as well as offset, which the halves check does.
