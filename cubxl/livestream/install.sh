#!/bin/bash
# Set up the CubXL deck camera's YouTube stream on the CubXL Pi (Pi 5, 1 GB).
# Run ON THE PI as the normal user, from a copy of this directory, with the sudo
# password on stdin. From a runner:
#   printf '%s\n' "$CUBXL_PI_PASSWORD" | ssh <pi> 'bash <copy>/install.sh'
# or on the Pi, `bash install.sh` and type the password at the prompt.
# Idempotent: re-running updates the files and starts or restarts nothing by
# itself, except deckcam (idle unless someone is watching it), so that it picks
# up the patched deckcam.py.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PICAM="$HOME/ac-training-lab/src/ac_training_lab/picam"
STAMP=$(date +%Y-%m-%d)
read -r -s -p "sudo password: " SUDO_PW  # the prompt shows only on a terminal
sudo_() { printf '%s\n' "$SUDO_PW" | sudo -S -k -p '' "$@"; }

echo "1/7 packages"
# python3-picamera2 brings libcamera 0.8 and rpicam-apps 1.15 with it (they
# were 0.7.1 and 1.12 on this Pi before 2026-12-02).
sudo_ sh -c 'apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends ffmpeg python3-picamera2 fonts-dejavu-core git python3-venv'

echo "2/7 picam client (upstream checkout, device.py replaced by this folder's copy)"
if [ ! -d "$HOME/ac-training-lab" ]; then
  git clone -q --filter=blob:none --sparse https://github.com/AccelerationConsortium/ac-training-lab "$HOME/ac-training-lab"
  (cd "$HOME/ac-training-lab" && git sparse-checkout set src/ac_training_lab/picam)
fi
for f in device.py picam_source.py; do
  [ -f "$PICAM/$f" ] && ! cmp -s "$HERE/$f" "$PICAM/$f" && cp -p "$PICAM/$f" "$HOME/$f.bak-$STAMP"
  cp "$HERE/$f" "$PICAM/$f"
done
[ -d "$PICAM/venv" ] || python3 -m venv "$PICAM/venv"
"$PICAM/venv/bin/pip" install -q requests
"$PICAM/venv/bin/python" -m py_compile "$PICAM/device.py"
python3 -m py_compile "$PICAM/picam_source.py"

echo "3/7 my_secrets.py"
if [ ! -f "$PICAM/my_secrets.py" ]; then
  install -m 600 "$HERE/my_secrets_example.py" "$PICAM/my_secrets.py"
  echo "   wrote $PICAM/my_secrets.py from the example: set LAMBDA_FUNCTION_URL before starting"
fi
chmod 600 "$PICAM/my_secrets.py"

echo "4/7 systemd units (stream, watchdog, 8 h rotation; no scheduled reboots)"
sed -e "s|@USER@|$(id -un)|g" -e "s|@HOME@|$HOME|g" "$HERE/device.service.in" > "$HOME/.device.service.tmp"
sudo_ install -m 644 "$HOME/.device.service.tmp" /etc/systemd/system/device.service
rm -f "$HOME/.device.service.tmp"
sudo_ install -m 755 "$HERE/stream-watchdog.sh" /usr/local/bin/stream-watchdog.sh
sudo_ install -m 644 "$HERE/stream-watchdog.default" /etc/default/stream-watchdog
for u in stream-watchdog.service stream-watchdog.timer stream-rotate.service stream-rotate.timer; do
  sudo_ install -m 644 "$HERE/$u" /etc/systemd/system/$u
done

echo "5/7 NetworkManager, Wi-Fi only (campus ARP conflicts; Wi-Fi power save)"
sudo_ install -m 644 "$HERE/no-ipv4-acd.conf" /etc/NetworkManager/conf.d/no-ipv4-acd.conf
sudo_ install -m 644 "$HERE/wifi-powersave-off.conf" /etc/NetworkManager/conf.d/wifi-powersave-off.conf
sudo_ nmcli general reload conf

echo "6/7 deckcam: frames from the stream while it holds the camera"
if [ -f "$HOME/deckcam/deckcam.py" ] && ! cmp -s "$HERE/deckcam/deckcam.py" "$HOME/deckcam/deckcam.py"; then
  cp -p "$HOME/deckcam/deckcam.py" "$HOME/deckcam/deckcam.py.bak-$STAMP"
fi
install -D -m 755 "$HERE/deckcam/deckcam.py" "$HOME/deckcam/deckcam.py"
sudo_ install -D -m 644 "$HERE/deckcam/stream.conf" /etc/systemd/system/deckcam.service.d/stream.conf

echo "7/7 enable"
sudo_ systemctl daemon-reload
sudo_ systemctl enable stream-watchdog.timer stream-rotate.timer device.service >/dev/null 2>&1
if systemctl is-enabled --quiet deckcam.service 2>/dev/null; then
  sudo_ systemctl restart deckcam.service
fi
echo "done. Start with: sudo systemctl start stream-watchdog.timer stream-rotate.timer device.service"
