# Video and transcripts

**Contents:** [1. Footage](#1-get-the-footage) · [2. Transcribe](#2-transcribe) · [3. Displays](#3-read-displays-frame-by-frame) · [4. One clock for two cameras](#4-put-two-cameras-on-one-clock) · [5. The scripts](#5-run-the-scripts) · [In the worked example](#in-the-worked-example)

Use this only when the run was filmed. Each step can produce convincing but wrong evidence, so each comes with a check.

**Tools** (all on CPU; versions weren't recorded): `ffmpeg`, `curl`, `yt-dlp` with Node.js (for `--js-runtimes node`,
which runs YouTube's player JavaScript), Python with `faster-whisper`, `numpy` and `Pillow`, and `tesseract`.

## 1. Get the footage

The useful set: video of the bad run, ideally from a camera worn on the operator's body; video of the good run; and
a fixed camera with a clock burned into each frame, which becomes the reference clock. Ask operators to say the clock
time on camera when they start, and to wear the camera rather than hold it: a hand-held close-up is hard to time.

- **Download only the window you need,** the run plus a margin, not a whole broadcast.
- **Some video sites refuse cloud machines** (YouTube answers "Sign in to confirm you're not a bot"). Route the
  download through a machine on an ordinary campus or home network, for example over an SSH SOCKS tunnel
  (`ssh -N -D 127.0.0.1:1080 <user>@<machine>`, then `yt-dlp --proxy socks5://127.0.0.1:1080 ...`), which needs
  nothing installed on that machine. Fetch the media segments through the same proxy too, with the headers yt-dlp
  reports and no User-Agent of your own; they failed otherwise. Only do this for video your lab owns or may download.
- **A broadcast that had just ended offered only DASH** (numbered 2 s fragments: `dash_frags.py`); once archived, it
  served HLS, which `hls_window_par.py` cuts by time.

## 2. Transcribe

Run `large-v3-turbo` on everything, and re-check every passage you will quote with `large-v3`. Settings that ran:
faster-whisper, int8, beam 5, CPU, English, no VAD. On a small CPU-only machine `large-v3` ran about 4× slower than
real time; `large-v3-turbo` ran about 4× faster than real time with the machine to itself, 2× or less when sharing it.

```python
# Untested as written: reconstructed from the recorded settings.
from faster_whisper import WhisperModel
model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")   # "large-v3" for re-checks only
segments, info = model.transcribe("video.m4a", language="en", beam_size=5, vad_filter=False, word_timestamps=True)
for s in segments:
    print(f"{s.start:8.1f}  {s.text.strip()}")
```

The full-length script decoded audio with `ffmpeg -v error -i <file> -f f32le -ac 1 -ar 16000 -`, used
`BatchedInferencePipeline` (`batch_size=8`, word timestamps) and re-cut segments at sentence ends or every 12 s.
Re-checks decoded each short window again, unbatched, with beam 5 and beam 1 as a second opinion.

- **Agreement between the two models is a screen, not proof.** `large-v3-turbo` is `large-v3` with the decoder pruned
  from 32 layers to 4 and fine-tuned (809 M against 1,550 M parameters, about 8× faster, "minor quality degradation"
  per its model card), so the two share failure modes and can disagree on the words that carry a sentence's meaning.
  For a quote the answer rests on, listen to the audio or mark it uncertain, and label every quote with its model.
- **Without VAD, Whisper invents stock lines in silence** ("Thank you.", "Let's go."): drop them and say so. VAD isn't
  a free fix, since it dropped whole stretches of speech under machine noise. `large-v3` produced text on 40.3 % of
  non-speech clips, near zero after Silero VAD plus removal of stock phrases and loops (Barański et al. 2025,
  doi:10.1109/ICASSP49660.2025.10890105); invented phrases appeared in about 1 % of transcripts, 38 % of them harmful
  (Koenecke et al. 2024, doi:10.1145/3630106.3658996).
- **Domain words come out as everyday words.** Untested fixes: an `initial_prompt` with the instrument's vocabulary,
  `condition_on_previous_text=False`, and faster-whisper's `hallucination_silence_threshold`.
- **Output:** a table of video time (linked into the video), common-clock time and speech, under a header giving the
  model, the settings, the known mis-hearings and the lines dropped.

## 3. Read displays frame by frame

Read every display in view at the moments that matter, and the scene itself. Crop and save each frame you cite, named
after its reading (`<run>-<display>-<reading>-<time into step>.jpg`); where the notes and a display disagree, report
both. One frame, as PNG on stdout (from `stream_sync.py`'s `grab()`):
`ffmpeg -v error -ss <t> -i <file> -frames:v 1 -vf scale=W:H:flags=<f> -f image2pipe -vcodec png -`.
`stream_sync.py sheet` makes contact sheets (the whole video every 150 s, the critical step every 10 s) whose tiles
carry the video time, the common-clock time and an inset of the reference camera; the inset's clock must match.

## 4. Put two cameras on one clock

Video on a sharing site may carry no recording time. A fixed camera with a burned-in clock does, and it sees the
operator move whenever a body-worn camera's picture moves, so read the clock, then match the motion:

1. **Check the reference clock.** Crop the overlay every 30 s, upscale it 4×, invert and threshold it, and run
   `tesseract --psm 7` with a digit whitelist. Each read implies a start time (clock reading minus position in the
   file); if the reads agree, the stream has no gaps or jumps.
2. **Motion series:** mean absolute frame difference at 2 samples/s, then `log1p` and a 2 s moving average; the
   reference on a 4×4 grid below the overlay (summed), the body-worn camera on the whole picture at 64×36.
3. **Correlate:** Pearson r of the body-worn series against every window of the reference. The offset is the peak;
   the runner-up is the best r more than 60 s from it.
4. **Halves:** align each half on its own within ±20 min of the peak; both must give the same offset (a drift check).
5. **Accept only a clear peak** well above the runner-up, at a plausible lag (the video can't end after its upload),
   confirmed by independent anchors: a time spoken on camera, the inset clocks on a contact sheet. No published
   threshold for r was found; in particle image velocimetry a first-to-second peak ratio above about 1.2 is the usual
   cut, and about 2 rejects spurious matches (Xue et al. 2014, doi:10.1088/0957-0233/25/11/115301). Untested:
   calibrating a threshold on clips with known offsets.
6. **Without a clear peak, leave the video untimed** and say so; don't force it.

## 5. Run the scripts

The three scripts in `scripts/` are copied unchanged from the worked example. `dash_frags.py` and `hls_window_par.py`
are YouTube-specific and hard-code the proxy `socks5h://127.0.0.1:1080`, the local end of the SSH tunnel; edit it for
another port or no proxy.

```bash
yt-dlp --proxy socks5://127.0.0.1:1080 --js-runtimes node -J "https://www.youtube.com/watch?v=<id>" > fmt.json
python scripts/dash_frags.py fmt.json <format_id> frags/ <first> <last>     # just-ended broadcast; fragment N starts ~2N s in
python scripts/hls_window_par.py <id> <format_id> <start_s> <end_s> out.ts  # archived; prints t0, where out.ts starts
python scripts/stream_sync.py clock  stream.mp4 clock-ocr.csv               # prints the implied start, HH:MM:SS
python scripts/stream_sync.py motion stream.mp4 stream.npy --grid
python scripts/stream_sync.py motion <id>.mp4 <id>.npy
python scripts/stream_sync.py align  stream.npy <start> <id>.npy --out alignment.json
python scripts/stream_sync.py sheet  run.json <id> 10 <from_s> <to_s> sheet.jpg   # a tile every 10 s
```

- The `-J` call is inferred from the fields `dash_frags.py` reads; how the fragments were joined into one file wasn't
  recorded. `dash_frags.py` skips fragments it already has.
- `align` reports the offset, r, runner-up r, the halves' offsets and the start and end on the reference clock, keyed
  by the motion file's name up to the first `_` or `.`, so name that file after the video.
- `sheet` reads `run.json`: `{"stream_file": ..., "stream_start": "HH:MM:SS", "videos": {"<id>": {"file": ..., "stream_offset_s": ...}}}`.
- Adapt `stream_sync.py` to your overlay: the clock crop (190×28 at 2,2), the clock regex (`YYYY-MM-DD_HH-MM-SS`),
  the 24 overlay rows `motion --grid` skips, and the 256×144, 2 fps stream it assumes. `sheet` needs DejaVu Sans Bold.
- Save every script that makes evidence, with tool versions printed into its output.

## In the worked example

The operator's collar-camera video matched the room camera at r = 0.76 against a runner-up of 0.18 (ratio about 4.3),
with both halves, the spoken start time and the inset clocks agreeing; the good run's hand-held video peaked at
r ≈ 0.43–0.45 several times, its best match ending after the upload, and it was left untimed.

Source scripts: [`transcribe.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/tools/transcribe.py) (its audio fetch is lab-specific), [`recheck_clips.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/tools/recheck_clips.py)
