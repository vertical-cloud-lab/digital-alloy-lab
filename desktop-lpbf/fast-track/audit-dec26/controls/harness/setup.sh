#!/usr/bin/env bash
# Recreate what the audit's rig needs, from a clone of vertical-cloud-lab/digital-alloy-lab (issue 666, audit 7 of 8).
# It reads the pull requests at the commits the audit used and changes nothing in them:
#   - work trees of PR 556, PR 510, PR 653 and PR 562 under /tmp/wt (only desktop-lpbf/fast-track is checked out),
#   - a Python environment in /tmp/venv,
#   - /tmp/rigbuild/librig.so: rig.c with PR 556's firmware core, compiled for this computer,
#   - /tmp/joined510: PR 510's ftctl joined with PR 556's, made by PR 556's own tests/pr510_join.py.
# Run:  bash setup.sh        (about a minute; needs git, gcc and python3 with venv)
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(git -C "$HERE" rev-parse --show-toplevel)
WT=${WT:-/tmp/wt}

declare -A HEADS=(
  [pr556]=6b4855a301330012117f0a473487f684f5bb51d6   # firmware, host driver, supervisor steps for the scan controller
  [pr510]=bda5bdc4b10640a3dc3d488ec1bd880942f4d211   # hold, resume, state file, stepper piston
  [pr653]=43c39a4ef7f65bf918864cceb0aa2072256bebb6   # the scan controller board, round 6 (design/spec.md)
  [pr562]=85ab45593b01e49cfca1073aeed597a49a20014c   # build modules: the --no-pct mode (no_pct_vent.py only)
)
for name in "${!HEADS[@]}"; do
  sha=${HEADS[$name]}
  if [ ! -d "$WT/$name" ]; then
    git -C "$REPO" cat-file -e "$sha^{commit}" 2>/dev/null || git -C "$REPO" fetch -q origin "refs/pull/${name#pr}/head"
    git -C "$REPO" worktree add -q --detach --no-checkout "$WT/$name" "$sha"
    git -C "$WT/$name" sparse-checkout set desktop-lpbf/fast-track
    git -C "$WT/$name" checkout -q --detach "$sha"
  fi
  echo "$name at $(git -C "$WT/$name" rev-parse --short HEAD)"
done

[ -x /tmp/venv/bin/python ] || python3 -m venv /tmp/venv
/tmp/venv/bin/pip -q install numpy pyserial pytest pytest-xdist gpiozero minimalmodbus zaber_motion matplotlib h5py

FW=$WT/pr556/desktop-lpbf/fast-track/control/xy2-100/firmware
mkdir -p /tmp/rigbuild /tmp/rigout
gcc -std=c11 -O2 -Wall -Wextra -ffp-contract=off -fPIC -fsanitize=undefined -fsanitize-trap=undefined \
    -I"$FW/core" -I"$FW/pico" -shared -o /tmp/rigbuild/librig.so "$HERE/rig.c" "$FW/core/xy2_core.c" -lm
echo "built /tmp/rigbuild/librig.so"

rm -rf /tmp/joined510
/tmp/venv/bin/python - "$HERE" <<'EOF'
import sys
sys.path.insert(0, sys.argv[1])
import rig
print("joined PR 510 with PR 556 in /tmp/joined510:", rig.join_pr510("/tmp/joined510"))
EOF
