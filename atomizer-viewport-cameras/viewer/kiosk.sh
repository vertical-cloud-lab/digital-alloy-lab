#!/usr/bin/env bash
# Run viewer.py as a system service that owns the unit's display from boot: no desktop, nobody logged in.
#
# The viewer draws straight to the display through DRM/KMS (Qt's eglfs platform), so no compositor runs. It runs as
# a throwaway unprivileged user (systemd's DynamicUser) on tty1, in place of tty1's login prompt. It brings tty1 to the
# front and Qt switches tty1's keyboard off, so a keyboard plugged into the Pi can't switch to another console or
# reach a shell or the desktop. Qt reads no input at all (QT_QPA_EGLFS_DISABLE_INPUT=1); camhub reads taps from
# touchscreens itself (camhub/touch.py, with the input group), and never opens a keyboard.
# The service stops the desktop (lightdm) and tty1's login prompt when it starts, and keeps them from starting at
# boot. Automatic login is raspi-config's business, not this script's. Run on the Pi with sudo, viewer.py next to it:
#
#   sudo bash kiosk.sh install --mode 800x480 --settings ../camhub/front.toml   # camhub: screen, YouTube, frames
#   sudo bash kiosk.sh install --mode 800x480 --cameras imx477 imx708   # viewer.py only: just the screen
#   sudo bash kiosk.sh install --cameras imx708 --rotate 90             # options other than --mode go to viewer.py
#
# With --settings, the service runs ../camhub/camhub.py instead of viewer.py: it owns the cameras and feeds the
# screen, a YouTube stream per camera and any program that reads the shared frames (camhub/README.md). Its venv
# (OpenCV, deface) and the YuNet face model are set up here. The lab's streaming Lambda URL goes in
# /etc/viewport-viewer/lambda-url (mode 600; see camhub/README.md), never in the settings file.
#
# install copies this script to /usr/local/sbin/viewport-kiosk, so afterwards, over SSH:
#   sudo viewport-kiosk desktop            # back to the desktop, now and at every boot (the kiosk stays installed)
#   sudo viewport-kiosk kiosk              # the live view again, now and at every boot
#   sudo viewport-kiosk test-card [WxH]    # a test card (default 800x480) instead of the cameras, until live or reboot
#   sudo viewport-kiosk live
#   sudo viewport-kiosk capture out.png    # save the picture the Pi is sending to the display
#   sudo viewport-kiosk status             # the service, the display mode, and camhub's last numbers
#   sudo viewport-kiosk uninstall          # remove it all and start the desktop and tty1's login prompt again
set -euo pipefail
NAME=viewport-viewer
UNIT=/etc/systemd/system/$NAME.service
LIB=/usr/local/lib/$NAME
ETC=/etc/$NAME
BIN=/usr/local/sbin/viewport-kiosk
DROPIN=/run/systemd/system/$NAME.service.d   # /run: a test card never outlives a reboot
CARD=/run/viewport-testcard.png
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
YUNET_URL=https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
YUNET_SHA=8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4

[ "$(id -u)" = 0 ] || { echo "run it with sudo" >&2; exit 1; }
cmd=${1:-status}
shift || true

device() { python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["device"])' "$ETC/kms.json"; }

network_check() {  # nobody logs in at boot any more, so the network must not wait for a login
  command -v nmcli >/dev/null || return 0
  local bad=0 uuid type dev perms flags
  while IFS=: read -r uuid type dev; do
    case $type in loopback|tun|wireguard|bridge) continue ;; esac
    perms=$(nmcli -g connection.permissions connection show "$uuid" 2>/dev/null || true)
    flags=$(nmcli -g 802-11-wireless-security.psk-flags connection show "$uuid" 2>/dev/null || true)
    if [ -n "$perms" ] || { [ -n "$flags" ] && [ "${flags%% *}" != 0 ]; }; then
      echo "the $type connection on $dev (uuid $uuid) is for one user only, or keeps its Wi-Fi password in a" \
           "user's keyring, so it only comes up once that user logs in: with this service the Pi would boot off" \
           "the network. Make it system-wide first, e.g. sudo nmcli connection modify $uuid" \
           "connection.permissions '' 802-11-wireless-security.psk-flags 0 802-11-wireless-security.psk <password>" >&2
      bad=1
    fi
  done < <(nmcli -t -f UUID,TYPE,DEVICE connection show --active)
  return $bad
}

desktop_back() {  # what boot would start without the kiosk
  systemctl start getty@tty1.service
  if systemctl is-enabled -q display-manager.service 2>/dev/null && [ "$(systemctl get-default)" = graphical.target ]; then
    systemctl start display-manager.service
  fi
}

case $cmd in
install)
  MODE=""
  FORCE=0
  SETTINGS=""
  ARGS=()
  while [ $# -gt 0 ]; do
    case $1 in
      --mode) MODE=$2; shift 2 ;;
      --settings) SETTINGS=$2; shift 2 ;;   # run camhub.py with these settings instead of viewer.py
      --force) FORCE=1; shift ;;   # install even if network_check fails
      *) ARGS+=("$1"); shift ;;
    esac
  done
  network_check || [ $FORCE = 1 ] || { echo "not installed (--force overrides)" >&2; exit 1; }
  [ -f "$HERE/viewer.py" ] || { echo "viewer.py isn't next to kiosk.sh" >&2; exit 1; }
  python3 -c "import picamera2, numpy" || { echo "needs python3-picamera2" >&2; exit 1; }
  python3 -c "import PyQt5.QtWidgets" 2>/dev/null || python3 -c "import PyQt6.QtWidgets" ||
    { echo "needs PyQt5 or PyQt6 (sudo apt install python3-pyqt5)" >&2; exit 1; }
  ls /usr/lib/*/qt5/plugins/platforms/libqeglfs.so /usr/lib/*/qt6/plugins/platforms/libqeglfs.so >/dev/null 2>&1 ||
    { echo "Qt's eglfs plugin is missing" >&2; exit 1; }
  if [ -n "$SETTINGS" ]; then
    CAMHUB=$(cd "$HERE/../camhub" && pwd)
    [ -f "$CAMHUB/camhub.py" ] || { echo "camhub.py isn't in ../camhub" >&2; exit 1; }
    python3 - "$CAMHUB" "$SETTINGS" <<'EOF'
import sys
sys.path.insert(0, sys.argv[1])
import camhub
camhub.load_settings(sys.argv[2])
EOF
  else
    python3 - "$HERE/viewer.py" "${ARGS[@]}" <<'EOF'
import importlib.util, sys
spec = importlib.util.spec_from_file_location("viewer", sys.argv[1])
viewer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(viewer)
viewer.parse_args(sys.argv[2:])
EOF
  fi
  # The display: the DRM card with a connected output, by its stable by-path name. Qt names outputs HDMI2, DSI1...
  conn=""
  for s in /sys/class/drm/card*-*/status; do
    [ "$(cat "$s")" = connected ] && { conn=$(basename "$(dirname "$s")"); break; }
  done
  [ -n "$conn" ] || { echo "no display is connected" >&2; exit 1; }
  card=${conn%%-*}
  dev=/dev/dri/$card
  for l in /dev/dri/by-path/*-card; do [ "$(readlink -f "$l")" = "$dev" ] && dev=$l; done
  out=${conn#*-}; out=${out/HDMI-A-/HDMI}; out=${out/HDMI-B-/HDMI}; out=${out//-/}
  outputs=""
  if [ -n "$MODE" ]; then
    grep -qx "$MODE" "/sys/class/drm/$conn/modes" ||
      echo "warning: $conn doesn't list $MODE (for the 5 in panel, video=HDMI-A-2:800x480M@60 in cmdline.txt adds it)" >&2
    outputs=", \"outputs\": [ { \"name\": \"$out\", \"mode\": \"$MODE\" } ]"
  fi

  install -d -m 755 "$LIB" "$ETC"
  install -m 644 "$HERE/viewer.py" "$LIB/viewer.py"
  for t in "$HERE/testcard.py" "$HERE/../bench/2026-11-13-display/testcard.py"; do
    [ -f "$t" ] && { install -m 644 "$t" "$LIB/testcard.py"; break; }
  done
  install -m 755 "${BASH_SOURCE[0]}" "$BIN"
  echo "{ \"device\": \"$dev\", \"hwcursor\": false$outputs }" > "$ETC/kms.json"
  EXEC=""
  for a in "${ARGS[@]}"; do   # quote each argument for systemd: \ and " escaped, % and $ doubled
    a=${a//\\/\\\\}; a=${a//\"/\\\"}; a=${a//%/%%}; a=${a//\$/\$\$}
    EXEC+=" \"$a\""
  done
  PROGRAM="$LIB/viewer.py$EXEC"
  GROUPS_="video render"
  if [ -n "$SETTINGS" ]; then
    GROUPS_="video render input"   # input: camhub reads taps from the touchscreen (touch.py), never a keyboard
    for f in camhub.py frameshare.py locate.py touch.py ytstream.py ytlive.py vision_example.py requirements.txt \
             requirements-deface.txt; do
      install -m 644 "$CAMHUB/$f" "$LIB/$f"
    done
    install -m 644 "$SETTINGS" "$ETC/camhub.toml"
    [ -e "$ETC/lambda-url" ] || install -m 600 /dev/null "$ETC/lambda-url"   # empty: no streams until it's set
    chmod 600 "$ETC/lambda-url"
    # ytstream.py's venv: OpenCV and deface from PyPI; numpy, picamera2 and requests from Raspberry Pi OS
    [ -x "$LIB/venv/bin/python" ] || python3 -m venv --system-site-packages "$LIB/venv"
    "$LIB/venv/bin/pip" install -q --disable-pip-version-check -r "$LIB/requirements.txt"
    "$LIB/venv/bin/pip" install -q --disable-pip-version-check --no-deps --require-hashes -r "$LIB/requirements-deface.txt"
    model=$LIB/face_detection_yunet_2023mar.onnx
    if ! echo "$YUNET_SHA  $model" | sha256sum -c --status 2>/dev/null; then
      curl -fsSL "$YUNET_URL" -o "$model.tmp"
      echo "$YUNET_SHA  $model.tmp" | sha256sum -c --status || { rm -f "$model.tmp"; echo "YuNet: wrong sha256" >&2; exit 1; }
      mv "$model.tmp" "$model"
      chmod 644 "$model"
    fi
    "$LIB/venv/bin/python" -c "import cv2, deface.centerface" || { echo "the venv can't load OpenCV or deface" >&2; exit 1; }
    PROGRAM="$LIB/camhub.py --settings $ETC/camhub.toml"
  fi
  [ -e "$ETC/lambda-url" ] || install -m 600 /dev/null "$ETC/lambda-url"   # the unit loads it either way
  cat > "$UNIT" <<EOF
[Unit]
Description=rePowder viewport cameras: full-screen live view, without the desktop
Documentation=https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/main/atomizer-viewport-cameras/viewer
# Takes over tty1 and the display at boot instead of tty1's login prompt and the desktop. Undo with
# "sudo viewport-kiosk desktop" (desktop at every boot) or "sudo viewport-kiosk uninstall".
Conflicts=getty@tty1.service display-manager.service
# Not After=plymouth-quit-wait: at boot, lightdm's Conflicts=plymouth-quit.service can drop plymouth-quit from
# the boot even though lightdm itself is dropped, and then the splash never ends. So end it here, as display
# managers do.
After=getty@tty1.service display-manager.service systemd-user-sessions.service plymouth-start.service
StartLimitIntervalSec=0

[Service]
DynamicUser=yes
SupplementaryGroups=$GROUPS_
# /run/camhub: camhub's shared frames, which every program on the Pi may read (frameshare.py), and Qt's own folder
RuntimeDirectory=camhub
RuntimeDirectoryMode=0755
# /var/lib/private/$NAME: each stream's broadcast, so that a restart goes back to it (it holds the stream key)
StateDirectory=$NAME
StateDirectoryMode=0700
# the streaming Lambda's URL, readable by this service only
LoadCredential=lambda-url:$ETC/lambda-url
Environment=QT_QPA_PLATFORM=eglfs QT_QPA_EGLFS_INTEGRATION=eglfs_kms QT_QPA_EGLFS_KMS_CONFIG=$ETC/kms.json
Environment=QT_QPA_EGLFS_DISABLE_INPUT=1 HOME=%t/camhub/qt XDG_RUNTIME_DIR=%t/camhub/qt XDG_CACHE_HOME=%t/camhub/qt
# tty1 as stdin, brought to the front: Qt mutes its keyboard, so Ctrl+Alt+F2-F6 and Ctrl+Alt+Del do nothing while
# the viewer runs. ("+": plymouth and chvt need root; the viewer itself doesn't get it.)
ExecStartPre=-+/usr/bin/plymouth quit
ExecStartPre=+/usr/bin/chvt 1
ExecStart=/usr/bin/python3 -u $PROGRAM
TTYPath=/dev/tty1
StandardInput=tty-force
StandardOutput=journal
StandardError=journal
TTYReset=yes
TTYVHangup=yes
Restart=always
RestartSec=5
# camhub stops in about a second: don't let a stuck stream hold a shutdown or a reboot up for minutes
TimeoutStopSec=20

[Install]
WantedBy=multi-user.target
EOF
  systemctl daemon-reload
  systemctl enable $NAME.service
  systemctl restart $NAME.service   # stops the desktop and tty1's login prompt now
  echo "installed $UNIT, $LIB, $ETC/kms.json and $BIN"
  echo "kms.json: $(cat "$ETC/kms.json")"
  grep '^ExecStart' "$UNIT"
  sleep 8
  systemctl --no-pager --lines=0 status $NAME.service | head -4 || true
  journalctl -u $NAME.service -n 10 --no-pager -o cat | grep -v '^\[' || true
  ;;
desktop)
  systemctl disable --now $NAME.service
  desktop_back
  echo "the live view is off and won't start at boot; 'sudo viewport-kiosk kiosk' turns it back on"
  ;;
kiosk)
  network_check || [ "${1:-}" = --force ] || { echo "kiosk not turned on (--force overrides)" >&2; exit 1; }
  systemctl enable --now $NAME.service   # stops the desktop and tty1's login prompt
  ;;
test-card)
  size=${1:-800x480}
  python3 "$LIB/testcard.py" "$CARD" "${size%x*}" "${size#*x}"
  chmod 644 "$CARD"
  mkdir -p "$DROPIN"
  printf '[Service]\nExecStart=\nExecStart=/usr/bin/python3 -u %s/viewer.py --image %s\n' "$LIB" "$CARD" > "$DROPIN/test-card.conf"
  systemctl daemon-reload
  systemctl restart $NAME.service
  echo "showing a $size test card until 'sudo viewport-kiosk live' or the next boot"
  ;;
live)
  rm -f "$DROPIN/test-card.conf" "$CARD"
  rmdir "$DROPIN" 2>/dev/null || true
  systemctl daemon-reload
  systemctl restart $NAME.service
  ;;
capture)
  outfile=${1:?usage: viewport-kiosk capture out.png}
  for f in bgr0 rgb565le; do   # the viewer's XRGB8888, or the console's RGB565
    if ffmpeg -hide_banner -loglevel quiet -device "$(device)" -f kmsgrab -i - -frames:v 1 \
         -vf "hwdownload,format=$f" -y "$outfile"; then
      echo "saved $outfile"; exit 0
    fi
  done
  echo "capture failed (needs ffmpeg, and something on the display)" >&2; exit 1
  ;;
status)
  for u in $NAME display-manager getty@tty1; do
    printf '%-16s %-9s %s\n' "$u" "$(systemctl is-enabled $u 2>/dev/null || true)" "$(systemctl is-active $u 2>/dev/null || true)"
  done
  echo "boot target: $(systemctl get-default)"
  grep -q '^autologin-user=' /etc/lightdm/lightdm.conf 2>/dev/null && echo "desktop autologin: on" || echo "desktop autologin: off"
  [ -e /etc/systemd/system/getty@tty1.service.d/autologin.conf ] && echo "console autologin: on" || echo "console autologin: off"
  [ -e "$DROPIN/test-card.conf" ] && echo "showing: the test card" || echo "showing: the cameras"
  if grep -q camhub.py "$UNIT" 2>/dev/null; then
    echo "program: camhub, $([ -s "$ETC/lambda-url" ] && echo "with the Lambda URL" || echo "no Lambda URL, so no streams")"
  fi
  if [ -e "$ETC/kms.json" ]; then
    d=$(readlink -f "$(device)")
    awk '/^crtc\[/ {c=$0} /enable=1/ {on=1} /^\tmode:/ {if (on) print c, $0; on=0}' "/sys/kernel/debug/dri/${d##*card}/state" 2>/dev/null
  fi
  journalctl -u $NAME.service -n 300 --no-pager -o cat | grep -v -E "^\[[0-9]|WARN|INFO" | tail -8 || true
  ;;
uninstall)
  systemctl disable --now $NAME.service 2>/dev/null || true
  rm -rf "$UNIT" "$DROPIN" "$CARD" "$LIB" "$ETC" "/var/lib/$NAME" "/var/lib/private/$NAME"   # state: stream keys
  systemctl daemon-reload
  desktop_back
  rm -f "$BIN"
  echo "removed $NAME; the desktop and tty1's login prompt are back, with automatic login as raspi-config left it"
  ;;
*)
  sed -n '2,21p' "${BASH_SOURCE[0]}"; exit 1 ;;
esac
