#!/usr/bin/env bash
# Recreate the emulator's downloads in $EMU_DEPS (default /tmp/emu), each in its own new directory, and check sha256s.
# Nothing downloaded goes into this folder. Needs node >= 20, npm, git, curl, python3 (3.14 tested).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
D="${EMU_DEPS:-/tmp/emu}"
mkdir -p "$D"
check() { echo "$2  $1" | sha256sum -c --quiet - || { echo "sha256 mismatch: $1" >&2; exit 1; }; }

# 1. rp2040js 1.4.4 (MIT), npm, install scripts disabled
if [ ! -d "$D/dl-npm/node_modules/rp2040js" ]; then
  mkdir -p "$D/dl-npm-tgz" && curl -sSfL -o "$D/dl-npm-tgz/rp2040js-1.4.4.tgz" https://registry.npmjs.org/rp2040js/-/rp2040js-1.4.4.tgz
  check "$D/dl-npm-tgz/rp2040js-1.4.4.tgz" da6786cb2e84a9e8006d611d048f77dc0212b40807e62b5b2f2a861aa2f64b3f
  npm install --prefix "$D/dl-npm" --ignore-scripts --no-audit --no-fund "$D/dl-npm-tgz/rp2040js-1.4.4.tgz"
fi
# 2. the RP2040 B1 bootrom, from the rp2040js repo's demo/bootrom.ts at tag v1.4.4 (commit f51207d8), read as data
if [ ! -f "$D/lib/bootrom-b1.bin" ]; then
  git clone -q --depth 1 --branch v1.4.4 https://github.com/wokwi/rp2040js "$D/dl-rp2040js-src"
  check "$D/dl-rp2040js-src/demo/bootrom.ts" 99f8a1f813ce3aa9415884de3fb6c5b962d3c6fa0394b05413ad3c7b3c39ec62
  mkdir -p "$D/lib" && python3 -I "$HERE/extract_bootrom.py" "$D/dl-rp2040js-src/demo/bootrom.ts" "$D/lib/bootrom-b1.bin"
fi
check "$D/lib/bootrom-b1.bin" 90b31e108faedfa6bbcfcc33ba05dac61e645108cfbbdc385f8dafc71fde44ae
# 3. MicroPython v1.29.0 for the Raspberry Pi Pico (RP2040)
if [ ! -f "$D/dl-fw/RPI_PICO-20260824-v1.29.0.uf2" ]; then
  mkdir -p "$D/dl-fw" && curl -sSfL -o "$D/dl-fw/RPI_PICO-20260824-v1.29.0.uf2" https://micropython.org/resources/firmware/RPI_PICO-20260824-v1.29.0.uf2
fi
check "$D/dl-fw/RPI_PICO-20260824-v1.29.0.uf2" e1160e602e277d85920adb5fe741435edccba9ba6ecadc85fdab75252eeff4e9
# 4. littlefs-python 0.19.2 in a venv (builds the filesystem image holding main.py)
if [ ! -x "$D/venv/bin/python" ]; then
  python3 -m venv "$D/venv"
  "$D/venv/bin/pip" install -q --disable-pip-version-check littlefs-python==0.19.2
fi
echo "deps ready in $D"
