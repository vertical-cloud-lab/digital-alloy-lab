#!/usr/bin/env bash
# Build the video from the committed runs, end to end. Run from the repo root with a Python that
# has numpy, scipy, matplotlib, soundfile and kokoro-onnx, and with ffmpeg and the Inter font:
#
#   bash benchmarks/partial_kgfn/video/build.sh            # data, narration, scenes, final mux
#   STEPS="render mux" bash benchmarks/partial_kgfn/video/build.sh
#
# Kokoro's model files: https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
# (kokoro-v1.0.onnx, voices-v1.0.bin), paths in KOKORO_MODEL and KOKORO_VOICES.
#
# data_prep.py and number_check.py read the audit's MAP rerun and outputs from git at its commit
# (645d0ad), which is on the audit branch: git fetch origin claude/issue-464-20261225-1151 first.
set -euo pipefail
PY=${PY:-python}
V=benchmarks/partial_kgfn/video
B=$V/build
STEPS=${STEPS:-"data tts render mux"}
mkdir -p "$B"

if [[ " $STEPS " == *" data "* ]]; then
  $PY -m benchmarks.partial_kgfn.video.data_prep
fi
if [[ " $STEPS " == *" tts "* ]]; then
  $PY -m benchmarks.partial_kgfn.video.tts --model "${KOKORO_MODEL:-/tmp/tts/kokoro-v1.0.onnx}" \
    --voices "${KOKORO_VOICES:-/tmp/tts/voices-v1.0.bin}"
  # each cue from the word that starts it (needs faster-whisper)
  $PY -m benchmarks.partial_kgfn.video.subtitle_align
fi
if [[ " $STEPS " == *" render "* ]]; then
  # at most two heavy renders side by side
  $PY -m benchmarks.partial_kgfn.video.render s4 s2 s6 s0 > "$B/render_a.log" 2>&1 &
  A=$!
  $PY -m benchmarks.partial_kgfn.video.render s5 s3 s1 s7 > "$B/render_b.log" 2>&1 &
  Bp=$!
  wait $A; wait $Bp
fi
if [[ " $STEPS " == *" mux "* ]]; then
  : > "$B/scenes.txt"
  for s in s0 s1 s2 s3 s4 s5 s6 s7; do echo "file 'scene_$s.mp4'" >> "$B/scenes.txt"; done
  ffmpeg -loglevel error -y -f concat -safe 0 -i "$B/scenes.txt" -c copy "$B/video_only.mp4"
  # narration (AAC) and the subtitles as a soft track; the .srt is also kept beside the video.
  # Cut at the video's own length (not -shortest, which would stop at the last subtitle cue).
  # Loudness to -16 LUFS with true peaks under -1.5 dBTP (the voice comes out near -22 LUFS).
  DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$B/video_only.mp4")
  ffmpeg -loglevel error -y -i "$B/video_only.mp4" -i "$B/narration.wav" -i "$V/subtitles.srt" \
    -map 0:v -map 1:a -map 2:s -c:v copy -c:a aac -b:a 192k -ar 48000 \
    -af "loudnorm=I=-16:TP=-1.5:LRA=11,apad" -c:s mov_text \
    -metadata:s:s:0 language=eng -metadata title="Which experiment next? Benchmarks on the lab's LPBF network (updated December 2026)" \
    -movflags +faststart -t "$DUR" "$B/pkgfn_campaigns.mp4"
  ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate \
    -of compact "$B/pkgfn_campaigns.mp4"
fi
