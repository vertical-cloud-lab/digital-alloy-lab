#!/bin/bash
# Submit the DEME runs to ORC, one L40S job per case. Run on an ORC login node, from anywhere:
#   bash submit_all.sh smoke         # one short hopper slice (0.25 mm, 10 ms) and the 0.4 mm cord stroke: try first
#   bash submit_all.sh hopper        # the hopper slices, W = 1 mm (and t3_12V at 2 mm: the mirror-wall check)
#   bash submit_all.sh spread        # the spreading cases on the 0.4 mm strip, and cord/HSS/brush across the plate
#   bash submit_all.sh all
#   TEST=1 bash submit_all.sh all    # sbatch --test-only: checks each request, submits nothing
# From the environment: QOS (none by default: ORC puts GPU jobs on m13l with QOS gpu), TIME (overrides each job's
# --time), GPUS (default l40s:1), EXCLUDE (default cs-1-2,dw-1-5,dw-2-4, the A100 nodes; set EXCLUDE= to allow them).
set -eo pipefail
ORC_HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$ORC_HERE/env.sh"
EXCLUDE="${EXCLUDE-cs-1-2,dw-1-5,dw-2-4}"
mkdir -p "$WORK/logs"
cd "$WORK"

submit() {  # submit <sbatch> <extra exports>
    local out
    out="$(sbatch ${TEST:+--test-only} --parsable ${QOS:+--qos="$QOS"} ${TIME:+--time="$TIME"} \
        --gpus="${GPUS:-l40s:1}" ${EXCLUDE:+--exclude="$EXCLUDE"} \
        --export="ALL,ORC_HERE=$ORC_HERE,$2" "$ORC_HERE/$1" 2>&1)" || { echo "$1 $2: $out"; return 1; }
    echo "$1 $2: ${out##*$'\n'}"
}

hopper() {
    for c in t3_12V t3_off t3_7.5V t3_6V t3_9V t3_12V_s2.4 t3_off_s2.4 d40_12V d40_off t3_12V__W=2e-3 t3_12V__t_off=0.3__t_end=0.6 \
             t3_12V__t_end=3.6__l=2 t3_12V__t_off=0.3__t_end=3.6__l=2; do
        submit hopper.sbatch "CASE=$c"
    done
}

spread() {
    for c in cord_g40 cord_g30 cord_g50 cord_g40_12V cord_g40_7.5V cord_g40_6V hss_g40 hss_g30 hss_g50 brush_g40 \
             cord_g40_small cord_g40_E5 cord_g40_dry cord_g40_wet; do
        submit spread.sbatch "CASE=$c,WIDTH=0.0004"
    done
    for c in cord_g40 cord_g40_12V hss_g40 brush_g40; do
        submit spread.sbatch "CASE=$c,WIDTH=0.112"
    done
}

case "${1:-}" in
    smoke) TIME="${TIME:-01:00:00}" submit hopper.sbatch "CASE=t3_12V,SMOKE=1"
           TIME="${TIME:-01:00:00}" submit spread.sbatch "CASE=cord_g40,WIDTH=0.0004" ;;
    hopper) hopper ;;
    spread) spread ;;
    all) hopper; spread ;;
    *) sed -n 2,10p "$0"; exit 2 ;;
esac
echo "watch: squeue --me; logs in ${WORK/#"$HOME"/\~}/logs"
