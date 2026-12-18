#!/bin/bash
# restart_proc.sh <src task> <from_t> <end_t> <maxCo>   (inside jobwrap, cwd = new task folder)
# Continues a decomposed case that was never reconstructed (it hit its time limit) from <from_t>, with the same
# decomposition: copies the mesh, system, 0, postProcessing (rows after <from_t> dropped) and each processor's constant
# and <from_t> folders into a new case, so the source case is left as it was.
set -uo pipefail
SRC=$ABL_RUN/out/gas-purge/$1; FROM=$2; END=$3; CO=$4
module load apptainer 2>/dev/null
W=$(readlink -f .); CASE=$W/case; mkdir -p $CASE
cd $SRC/case
for x in constant system 0 case.foam case_meta.json postProcessing; do [ -e $x ] && cp -r $x $CASE/; done
NP=0
for p in processor*; do mkdir -p $CASE/$p; cp -r $p/constant $p/$FROM $CASE/$p/; NP=$((NP+1)); done
cd $CASE; echo "np $NP from $FROM to $END maxCo $CO"
$ABL_PY - <<PY
import pathlib
for f in pathlib.Path("postProcessing").rglob("*.dat"):
    L = f.read_text().splitlines()
    keep = [l for l in L if not l.strip() or l.startswith("#") or float(l.split()[0]) <= $FROM]
    f.write_text("\n".join(keep) + "\n")
PY
apptainer exec --bind $W:$W $OF_SIF bash -c '. /usr/lib/openfoam/openfoam2506/etc/bashrc; export TMPDIR=/tmp OMPI_MCA_btl_vader_single_copy_mechanism=none; cd '$CASE'
foamDictionary -entry endTime -set '$END' system/controlDict >/dev/null; foamDictionary -entry maxCo -set '$CO' system/controlDict >/dev/null
foamDictionary -entry startFrom -set latestTime system/controlDict >/dev/null
mpirun --oversubscribe -np '$NP' rhoReactingBuoyantFoam -parallel > log.solve 2>&1
reconstructPar -newTimes > log.reconstructPar 2>&1; rm -rf processor*'
echo done rc=$?
