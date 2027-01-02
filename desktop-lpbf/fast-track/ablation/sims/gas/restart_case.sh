#!/bin/bash
# restart_case.sh <src task> <from_t> <end_t> <maxCo> <np>   (inside jobwrap, cwd = new task folder)
# Copies <src>'s case up to <from_t> (fields and function-object logs truncated there) and continues rhoReactingBuoyantFoam.
set -uo pipefail
SRC=$ABL_RUN/out/gas-purge/$1; FROM=$2; END=$3; CO=$4; NP=$5
module load apptainer 2>/dev/null
W=$(readlink -f .); CASE=$W/case; mkdir -p $CASE
cd $SRC/case
for x in constant system 0 case.foam case_meta.json postProcessing; do cp -r $x $CASE/; done
for d in */; do d=${d%/}; [[ $d =~ ^[0-9.]+$ ]] && [ "$d" != 0 ] && python3 -c "import sys;sys.exit(0 if float('$d')<=float('$FROM') else 1)" && cp -r $d $CASE/; done
cd $CASE; ls | tr '\n' ' '; echo
$ABL_PY - <<PY
import pathlib
for f in pathlib.Path("postProcessing").rglob("*.dat"):
    L = f.read_text().splitlines(); keep = [l for l in L if l.startswith("#") or float(l.split()[0]) <= $FROM]
    f.write_text("\n".join(keep) + "\n")
PY
apptainer exec --bind $W:$W $OF_SIF bash -c '. /usr/lib/openfoam/openfoam2506/etc/bashrc; export TMPDIR=/tmp OMPI_MCA_btl_vader_single_copy_mechanism=none; cd '$CASE'
foamDictionary -entry endTime -set '$END' system/controlDict >/dev/null; foamDictionary -entry maxCo -set '$CO' system/controlDict >/dev/null
foamDictionary -entry numberOfSubdomains -set '$NP' system/decomposeParDict >/dev/null
decomposePar -force -latestTime > log.decomposePar 2>&1
mpirun --oversubscribe -np '$NP' rhoReactingBuoyantFoam -parallel > log.solve 2>&1
reconstructPar -newTimes > log.reconstructPar 2>&1; rm -rf processor*'
echo done rc=$?
