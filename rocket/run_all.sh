#!/usr/bin/env bash
# Re-run everything in dependency order. Needs Python 3.12 with requirements.txt installed, CalculiX ccx 2.21,
# ffmpeg, libglu1-mesa (for gmsh) and xvfb-run. Times are on a 4-core GitHub runner.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python}
XV='xvfb-run -a -s "-screen 0 3300x1300x24"'

$PY engine/design.py                       # Cantera equilibrium, O/F sweep, nozzle contour (seconds)
$PY cad/build.py                           # 52-part CadQuery model, cache, STEP, mass properties (~3.5 min)
$PY am/assess.py                           # metal-AM scores and build-envelope fit (seconds)
$PY cad/interference.py                    # static pairs + install-path sweep + cold state (~1 min)
$PY analysis/handcalcs.py                  # tank wall, bulkhead, bolt joints, pressurant budget
$PY analysis/regen.py                      # regen-cooling march and channel-layout search (~15 s)
$PY analysis/flight.py                     # RocketPy 6-DOF (seconds)
eval "$XV $PY analysis/fea_thrust_structure.py"   # gmsh + CalculiX, 3 alloys (~1.5 min)
$PY cad/export.py                          # decimated STLs + STEP of the AM candidates
eval "$XV $PY viz/render.py"               # stills
eval "$XV $PY viz/animate.py"              # assembly, turntable and flight animations (~2 min)
echo done
