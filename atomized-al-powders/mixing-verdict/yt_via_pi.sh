#!/usr/bin/env bash
# Fetch a time window of a lab YouTube video with yt-dlp on the runner, with all of its traffic
# (the page, the player API and the media) leaving through a lab Pi over an SSH SOCKS tunnel.
# Nothing is installed or written on the Pi; it only relays traffic.
#
#   bash yt_via_pi.sh <video_id> <start> <end> <out_dir>      e.g.  of5-LhkX_VQ 23:20 27:40 /tmp/yt
#
# The Pi defaults to the room camera Pi (ROOM_CAM_USERNAME / ROOM_CAM_HOSTNAME); set PI_USER and
# PI_HOST for another one. Needs ffmpeg and node on the runner. Never prints a hostname or an IP.
#
# It makes one yt-dlp call to list formats and stops if YouTube asks for a sign-in ("Sign in to
# confirm you're not a bot"): don't retry, switch Pis or pass cookies (CLAUDE.md, bot checks).
#
# Dec 20, 2026 (issue 159): of5-LhkX_VQ through the room camera Pi listed its formats with no check
# (best: 1280x720, 30 fps). 23:20-27:40 as format 232 (HLS, H.264, 2.4 Mb/s) took 54 s and 53 MiB.
# The room camera Pi and the CubXL Pi leave BYU's network from the same public IP.
set -euo pipefail
VID=$1 START=$2 END=$3 OUT=$4
PI_USER=${PI_USER:-$ROOM_CAM_USERNAME} PI_HOST=${PI_HOST:-$ROOM_CAM_HOSTNAME}
SOCKS=1081 BRIDGE=8118 RATE=${RATE:-1200000}   # bytes/s; the room camera Pi also carries a livestream
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT" /tmp/ytv

[ -x /tmp/ytv/bin/yt-dlp ] || { python3 -m venv /tmp/ytv && /tmp/ytv/bin/pip install -q -U "yt-dlp[default]"; }

# 1. SOCKS tunnel through the Pi (LogLevel=ERROR keeps the known-hosts line, which names the host, out of the log)
CTL=/tmp/yt_via_pi_$SOCKS.sock
ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o LogLevel=ERROR -o ExitOnForwardFailure=yes \
    -o ServerAliveInterval=15 -M -S "$CTL" -f -N -D 127.0.0.1:$SOCKS "$PI_USER@$PI_HOST"
# 2. HTTP CONNECT bridge to it, so ffmpeg (no SOCKS support) uses the tunnel too: the media URLs are
#    tied to the IP that asked for them
python3 -I "$HERE/connect2socks.py" $BRIDGE $SOCKS "$RATE" > "$OUT/bridge.log" 2>&1 &
BRIDGE_PID=$!
cleanup() { kill $BRIDGE_PID 2>/dev/null || true; ssh -S "$CTL" -O exit x 2>/dev/null || true; }
trap cleanup EXIT
python3 -c "import time; time.sleep(2)"
curl -s --max-time 20 -x http://127.0.0.1:$BRIDGE https://ipinfo.io/json |
    python3 -I -c "import json, sys; print('exit network:', json.load(sys.stdin).get('org'))"

YTDLP=(/tmp/ytv/bin/yt-dlp --ignore-config --no-cache-dir --proxy http://127.0.0.1:$BRIDGE --js-runtimes node)
URL="https://www.youtube.com/watch?v=$VID"

# 3. One call to list the formats; stop at a sign-in check
if ! "${YTDLP[@]}" -F "$URL" > "$OUT/formats.log" 2>&1 || grep -qiE "sign in to confirm|not a bot" "$OUT/formats.log"; then
    grep -iE "error|sign in" "$OUT/formats.log" | sed -E 's#https?://[^ ]+#<url>#g' | head -5
    echo "Stopped: no formats (see above). Don't retry around a sign-in check."; exit 1
fi
grep -E '^(ID|[0-9]{2,3} )' "$OUT/formats.log" | tail -4

# 4. The window, as the best 720p H.264 stream (video only), stream-copied: clip time 0 = START
"${YTDLP[@]}" -f "232/136/398" --download-sections "*$START-$END" \
    -o "$OUT/${VID}_%(format_id)s_${START//:/}-${END//:/}.%(ext)s" "$URL" > "$OUT/download.log" 2>&1
ls -la "$OUT"/*.mp4
