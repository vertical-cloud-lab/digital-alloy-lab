#!/usr/bin/env bash
# Build the Python environments used in this exploration, with CPU-only PyTorch.
# Needs uv (https://docs.astral.sh/uv/). On the GitHub runner all of this took
# under ten minutes.
#
# The potentials are split over two environments because their e3nn pins
# conflict; atomate2 splits its own dependency groups the same way.
set -u
export PATH="$HOME/.local/bin:$PATH"
ROOT="${EXPLORE_ROOT:-/tmp/explore}"
E="$ROOT/envs"; L="$ROOT/logs"; S="$ROOT/src"
mkdir -p "$E" "$L" "$S"

mk() { # name, then packages
  local name=$1; shift
  uv venv -q --python 3.12 "$E/$name" && \
  uv pip install -q --python "$E/$name/bin/python" --torch-backend cpu "$@" >"$L/install_$name.log" 2>&1
  echo "$name exit=$? $(date -u +%H:%M:%S)" >> "$L/install_status.txt"
}
mk edison edison-client &
mk calphad pycalphad espei scheil matplotlib pandas &
mk a2-mace "atomate2[phonons,ase,mp,strict-forcefields-e3nn-limited]" torch matplotlib pandas seekpath &
mk a2-generic "atomate2[phonons,ase,mp]" chgnet==0.4.2 sevenn==0.13.0 mattersim orb-models torch matplotlib pandas &
wait

# AtomisticSkills: its own launcher builds its environments (cpu 2.5 GB, mlip 6.6 GB;
# the mlip one installs a CUDA build of PyTorch even on a machine with no GPU).
if [ ! -d "$S/atomisticskills" ]; then
  git clone --depth 1 -q https://github.com/learningmatter-mit/AtomisticSkills.git "$S/atomisticskills"
fi
(cd "$S/atomisticskills" && venv/run --setup cpu >"$L/as_setup_cpu.log" 2>&1 && venv/run --setup mlip >"$L/as_setup_mlip.log" 2>&1)
echo "atomisticskills exit=$? $(date -u +%H:%M:%S)" >> "$L/install_status.txt"

# MatClaw (the Rice one), from its lockfile. pytest is not in the lockfile.
if [ ! -d "$S/matclaw-cz2014" ]; then
  git clone --depth 1 -q https://github.com/cz2014/MatClaw.git "$S/matclaw-cz2014"
fi
(cd "$S/matclaw-cz2014" && UV_TORCH_BACKEND=cpu uv sync --project code >"$L/matclaw_sync.log" 2>&1 \
  && uv pip install -q --python code/.venv/bin/python pytest pytest-asyncio pytest-timeout)
echo "matclaw exit=$? $(date -u +%H:%M:%S)" >> "$L/install_status.txt"
# GPAW (open-source DFT) from conda-forge, for dft_al3zr_gap.py. About 1 GB, one minute.
if [ ! -x "$E/gpaw/bin/gpaw" ]; then
  mkdir -p "$ROOT/mamba" && (cd "$ROOT/mamba" && curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xj bin/micromamba)
  MAMBA_ROOT_PREFIX="$ROOT/mamba/root" "$ROOT/mamba/bin/micromamba" create -y -q -p "$E/gpaw" -c conda-forge python=3.12 gpaw gpaw-data ase >"$L/gpaw_install.log" 2>&1
fi
echo "gpaw exit=$? $(date -u +%H:%M:%S)" >> "$L/install_status.txt"
echo "all done $(date -u +%H:%M:%S)" >> "$L/install_status.txt"
