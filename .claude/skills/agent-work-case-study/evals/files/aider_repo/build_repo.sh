#!/usr/bin/env bash
# Builds the tcal repository used in this exercise: bash build_repo.sh <target-dir>
set -euo pipefail
T="${1:?target dir}"; mkdir -p "$T"; cd "$T"; git init -q -b main
git config user.name "Mina Okafor"; git config user.email "mina.okafor@univ-example.edu"
c() { GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git -c user.name="$2" commit -q -am "$3" ${4:+--allow-empty}; }
cat > tcal.py <<'PY'
"""tcal: fit thermocouple readings against a reference RTD."""
import csv, numpy as np
def load(path):
    rows = list(csv.DictReader(open(path)))
    return np.array([float(r["t_ref"]) for r in rows]), np.array([float(r["mv"]) for r in rows])
def fit(t_ref, mv):
    return np.polyfit(mv, t_ref, 1)
PY
git add tcal.py; c "2026-11-04T10:20:00-06:00" "Mina Okafor (aider)" "Initial tcal: load CSV, linear fit of t_ref vs mV"
cat >> tcal.py <<'PY'
def fit_poly(t_ref, mv, deg=3):
    return np.polyfit(mv, t_ref, deg)
def residuals(coef, t_ref, mv):
    return t_ref - np.polyval(coef, mv)
PY
c "2026-11-04T10:41:00-06:00" "Mina Okafor (aider)" "Add cubic polynomial fit and residuals"
cat > test_tcal.py <<'PY'
import numpy as np, tcal
def test_fit_poly():
    mv = np.linspace(0, 40, 20); t = np.polyval(tcal.fit_poly(np.linspace(0, 1000, 20), mv), mv)
    assert np.allclose(np.polyval(tcal.fit_poly(t, mv), mv), t)
PY
git add test_tcal.py; c "2026-11-04T11:05:00-06:00" "Mina Okafor (aider)" "Add tests for fit_poly"
cat >> tcal.py <<'PY'
from scipy.interpolate import CubicSpline
def fit_spline(t_ref, mv):
    return CubicSpline(mv, t_ref)
PY
c "2026-11-05T09:30:00-06:00" "Mina Okafor (aider)" "Use cubic spline for interpolation between calibration points"
git revert --no-edit HEAD >/dev/null
GIT_COMMITTER_DATE="2026-11-06T16:10:00-06:00" git commit -q --amend --no-edit --date="2026-11-06T16:10:00-06:00" \
  -m 'Revert "Use cubic spline for interpolation between calibration points"' \
  -m "Bench check at the ice point and in boiling water: spline gives 0.1 C at the calibration points but swings 2.3 C between 100 and 200 C. Back to the cubic polynomial."
sed -i 's|"""tcal: fit thermocouple readings against a reference RTD."""|"""tcal: fit thermocouple readings against a reference RTD.\n\nReadings are corrected for the cold junction before fitting."""|' tcal.py
c "2026-11-07T10:02:00-06:00" "Mina Okafor (aider)" "Add cold-junction compensation"
cat >> tcal.py <<'PY'
def cjc(mv, t_cj, seebeck_uV_per_C=40.6):
    """Add the cold-junction voltage (linear type K approximation near room temperature)."""
    return mv + t_cj * seebeck_uV_per_C / 1000.0
PY
c "2026-11-07T15:40:00-06:00" "Mina Okafor" "Actually add cjc(): previous commit only changed the docstring" 
c "2026-11-10T11:00:00-06:00" "Mina Okafor" "Ice-point check after CJC: reads +0.06 C (was +1.2 C). Boiling water 99.1 C at 86.0 kPa (expected 95.6 C... see notes)" yes
c "2026-11-10T14:25:00-06:00" "Mina Okafor" "Correct last message: boiling point at 86.0 kPa is 95.4 C; tcal reads 95.5 C. The 99.1 was the uncorrected channel." yes
git tag v0.1
echo "built $(git rev-list --count HEAD) commits in $T"
