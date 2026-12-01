#!/usr/bin/env bash
# Run a command under a memory cap (cgroup), so a runaway job is killed alone
# and the machine survives. Needs sudo and systemd.
# Usage: capped.sh <max, e.g. 6G> <command...>
max=$1; shift
exec sudo systemd-run --quiet --scope --collect -p MemoryMax="$max" -p MemorySwapMax=1G \
  --uid="$(id -u)" --gid="$(id -g)" \
  --setenv=HOME="$HOME" --setenv=PATH="$PATH" --setenv=OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}" \
  --setenv=A2_SCRATCH="${A2_SCRATCH:-/tmp/explore/work/a2_scratch}" \
  --setenv=XDG_CACHE_HOME="${XDG_CACHE_HOME:-$HOME/.cache}" \
  "$@"
