#!/bin/bash
# Run once on the ORC login node (it has network access): pulls the solver images into ~/dal_hpc/containers
# and records their sha256. Usage: bash custom-ded/sim/cluster/common/prepare.sh [of2406] [of10]
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
load_apptainer
want=${*:-of2406 of10}
for w in $want; do
    case $w in
        of2406) ensure_sif "$OF_IMAGE" "$OF_SIF" ;;
        of10) ensure_sif "$OF10_IMAGE" "$OF10_SIF" ;;
        *) echo "unknown image $w" >&2; exit 1 ;;
    esac
done
ls -l "$SIF_DIR"/*.sif | awk '{print $5, $NF}' | sed "s#$HOME#~#"
cat "$SIF_DIR"/*.sha256
