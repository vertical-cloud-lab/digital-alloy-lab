#!/usr/bin/env bash
# Run viewer.py as a system service that owns the unit's display from boot: no desktop, nobody logged in.
#
# The viewer draws straight to the display through DRM/KMS (Qt's eglfs platform), so no compositor runs. It runs as
# a throwaway unprivileged user (systemd's DynamicUser) on tty1, in place of tty1's login prompt. It brings tty1 to the
# front and Qt switches tty1's keyboard off, so a keyboard plugged into the Pi can't switch to another console or
# reach a shell or the desktop.
# The service stops the desktop (lightdm) and tty1's login prompt when it starts, and keeps them from starting at
# boot. Automatic login is raspi-config's business, not this script's. Run on the Pi with sudo, viewer.py next to it:
#
#   sudo bash kiosk.sh install --mode 800x480 --cameras imx477 imx708   # the front unit (5 in HDMI panel)
#   sudo bash kiosk.sh install --cameras imx708 --rotate 90             # options other than --mode go to viewer.py
#
# install copies this script to /usr/local/sbin/viewport-kiosk, so afterwards, over SSH:
#   sudo viewport-kiosk desktop            # back to the desktop, now and at every boot (the kiosk stays installed)
#   sudo viewport-kiosk kiosk              # the live view again, now and at every boot
#   sudo viewport-kiosk test-card [WxH]    # a test card (default 800x480) instead of the cameras, until live or reboot
#   sudo viewport-kiosk live
#   sudo viewport-kiosk capture out.png    # save the picture the Pi is sending to the display
#   sudo viewport-kiosk status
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
  ARGS=()
  while [ $# -gt 0 ]; do
    case $1 in
      --mode) MODE=$2; shift 2 ;;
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
  python3 - "$HERE/viewer.py" "${ARGS[@]}" <<'EOF'
import importlib.util, sys
spec = importlib.util.spec_from_file_location("viewer", sys.argv[1])
viewer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(viewer)
viewer.parse_args(sys.argv[2:])
EOF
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
SupplementaryGroups=video render
RuntimeDirectory=$NAME
RuntimeDirectoryMode=0700
Environment=QT_QPA_PLATFORM=eglfs QT_QPA_EGLFS_INTEGRATION=eglfs_kms QT_QPA_EGLFS_KMS_CONFIG=$ETC/kms.json
Environment=QT_QPA_EGLFS_DISABLE_INPUT=1 HOME=%t/$NAME XDG_RUNTIME_DIR=%t/$NAME XDG_CACHE_HOME=%t/$NAME
# tty1 as stdin, brought to the front: Qt mutes its keyboard, so Ctrl+Alt+F2-F6 and Ctrl+Alt+Del do nothing while
# the viewer runs. ("+": plymouth and chvt need root; the viewer itself doesn't get it.)
ExecStartPre=-+/usr/bin/plymouth quit
ExecStartPre=+/usr/bin/chvt 1
ExecStart=/usr/bin/python3 -u $LIB/viewer.py$EXEC
TTYPath=/dev/tty1
StandardInput=tty-force
StandardOutput=journal
StandardError=journal
TTYReset=yes
TTYVHangup=yes
Restart=always
RestartSec=5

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
  if [ -e "$ETC/kms.json" ]; then
    d=$(readlink -f "$(device)")
    awk '/^crtc\[/ {c=$0} /enable=1/ {on=1} /^\tmode:/ {if (on) print c, $0; on=0}' "/sys/kernel/debug/dri/${d##*card}/state" 2>/dev/null
  fi
  journalctl -u $NAME.service -n 8 --no-pager -o cat | grep -v '^\[' || true
  ;;
uninstall)
  systemctl disable --now $NAME.service 2>/dev/null || true
  rm -rf "$UNIT" "$DROPIN" "$CARD" "$LIB" "$ETC"
  systemctl daemon-reload
  desktop_back
  rm -f "$BIN"
  echo "removed $NAME; the desktop and tty1's login prompt are back, with automatic login as raspi-config left it"
  ;;
*)
  sed -n '2,21p' "${BASH_SOURCE[0]}"; exit 1 ;;
esac
