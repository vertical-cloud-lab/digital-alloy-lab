#!/bin/bash
# Re-run every check on every design, in order, from the parameter files. One command after any change.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=./.venv/bin/python
$PY -I check_v0.3/test_models.py > check_v0.3/results/test_models.log
$PY -I check_v0.3/furnace_check.py furnace/furnace_params_v0.2.yaml --out check_v0.3/results/v0.2 > check_v0.3/results/v0.2.log
$PY -I check_v0.3/furnace_check.py furnace/furnace_params_v0.3.yaml --bom furnace/bom_draft.csv --reference furnace/furnace_params_v0.2.yaml --out check_v0.3/results/v0.3 > check_v0.3/results/v0.3.log
$PY -I check_v0.3/furnace_check.py check_v0.3/proposed/furnace_params_v0.4-candidate.yaml --reference furnace/furnace_params_v0.3.yaml --out check_v0.3/results/v0.4-candidate > check_v0.3/results/v0.4-candidate.log
$PY -I check_v0.3/furnace_check.py check_v0.3/proposed/furnace_params_v0.4-candidate-water.yaml --reference furnace/furnace_params_v0.3.yaml --out check_v0.3/results/v0.4-candidate-water > check_v0.3/results/v0.4-candidate-water.log
tail -n 1 check_v0.3/results/test_models.log
$PY -I check_v0.3/sweep_gradient.py > check_v0.3/results/gradient_variants.log
$PY -I check_v0.3/sweep_cooling.py > check_v0.3/results/cooling_options.log
$PY -I check_v0.3/sweep_options.py > check_v0.3/results/body_options.log
$PY -I check_v0.3/palette_check.py "#D55E00,#0072B2,#009E73,#AA3377" > check_v0.3/results/palette_check.log
$PY -I check_v0.3/plots.py > check_v0.3/results/plots.log
$PY -I check_v0.3/make_results_md.py > check_v0.3/results/make_results_md.log
