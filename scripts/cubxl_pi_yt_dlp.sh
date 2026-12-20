#!/usr/bin/env bash
# Install or update yt-dlp on the CubXL Pi, with Deno for YouTube's player challenges (issue 159).
# Runs on the Pi, in user space (no sudo). From a runner on the tailnet:
#
#   ssh -o BatchMode=yes -o LogLevel=ERROR "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" 'bash -s' < scripts/cubxl_pi_yt_dlp.sh
#   ssh ... 'bash -s -- of5-LhkX_VQ' < scripts/cubxl_pi_yt_dlp.sh    # then list one video's formats as a check
#
# It updates the venv ~/.venvs/ytframes in place, so anything that calls ~/.venvs/ytframes/bin/yt-dlp gets the
# new version. byu-vcl PR 268 made that venv on 2026-10-09. Current yt-dlp needs a JavaScript runtime to solve YouTube's
# player challenges. The `pin-deno` extra installs Deno from PyPI into the venv's bin/, which is where yt-dlp
# looks first, so it needs no PATH change or config file. `pin` and `pin-deno` hold every dependency at the
# versions that yt-dlp release was built with.
#
# 2026-12-20: yt-dlp 2026.08.19 (no JavaScript runtime) -> 2026.12.12, with deno 2.9.8 and yt-dlp-ejs 0.9.0.
# The install took 24 s and the venv is now 143 MB. Then, from the Pi itself: listing the formats of
# of5-LhkX_VQ (the Oct 2 atomizer video) showed no sign-in check. Deno solved the challenges, and 23 formats
# were listed, the best 1280x720 at 30 fps. A 2 s clip of format 136 (--download-sections) downloaded as
# H.264 1280x720. yt-dlp's largest process peaked at about 320 MB, with about 450 MB of RAM free.
# Undo:  ~/.venvs/ytframes/bin/pip install "yt-dlp[default]==2026.8.19" && ~/.venvs/ytframes/bin/pip uninstall -y deno
#
# The Pi has 1 GB of RAM and also runs a livestream, and its /tmp is a RAM disk of about 500 MB. So pip's
# temporary files (the Deno wheel is 41 MB) go on the SD card, and the install runs at low priority.
# Nothing here prints a hostname, a username or a home path. Don't print this Pi's process arguments
# (ps aux, pgrep -a): the livestream's ffmpeg carries its stream key in them.
set -euo pipefail
VERSION=${YTDLP_VERSION:-2026.12.12}
VENV=$HOME/.venvs/ytframes
TMP=$HOME/.cache/ytframes-pip-tmp

python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))' || { echo "yt-dlp $VERSION needs Python 3.11+"; exit 1; }
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
before=$("$VENV/bin/yt-dlp" --version 2>/dev/null || echo none)

mkdir -p "$TMP"
trap 'rm -rf "$TMP"' EXIT
# --only-binary: never compile on the Pi. pip resolves and downloads everything before it installs anything,
# so a failure here leaves the venv as it was.
TMPDIR=$TMP nice -n 10 "$VENV/bin/pip" install --quiet --disable-pip-version-check --no-cache-dir \
    --only-binary=:all: --upgrade "yt-dlp[pin,pin-deno]==$VERSION"

echo "yt-dlp: $before -> $("$VENV/bin/yt-dlp" --version)"
"$VENV/bin/deno" --version | head -1
"$VENV/bin/yt-dlp" -v --ignore-config 2>&1 | grep -E '^\[debug\] (yt-dlp version|JS runtimes|Optional libraries)' || true
"$VENV/bin/pip" freeze --disable-pip-version-check | tr '\n' ' '; echo
echo "venv size: $(du -sh "$VENV" | cut -f1)"

# Optional check: list one video's formats, once. Stop at a sign-in check: don't retry, switch Pis or pass
# cookies (CLAUDE.md, bot checks). Media URLs carry the Pi's public IP, so they are cut from the output.
if [ -n "${1:-}" ]; then
    out=$("$VENV/bin/yt-dlp" --ignore-config --no-cache-dir -v -F "https://www.youtube.com/watch?v=$1" 2>&1) || true
    out=$(sed -E -e 's#https?://[^ "]+#<url>#g' -e 's#[0-9]{1,3}(\.[0-9]{1,3}){3}#<ip>#g' <<<"$out")
    if grep -qiE 'sign in to confirm|not a bot' <<<"$out"; then
        grep -iE 'error|warning|sign in' <<<"$out" | head -5
        echo "Stopped at a sign-in check. Don't retry around it."
        exit 1
    fi
    grep -E '^\[youtube\]|^\[debug\] \[youtube\]|^WARNING|^ERROR|jsc' <<<"$out" | head -15 || true
    echo "formats listed: $(grep -cE '^[0-9a-z-]+ +(mp4|webm|m4a|mhtml|3gp)' <<<"$out")"
    grep -E '^[0-9]+ +mp4 +[0-9]+x[0-9]+' <<<"$out" | tail -3 || true
fi
