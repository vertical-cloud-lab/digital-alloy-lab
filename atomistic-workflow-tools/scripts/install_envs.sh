#!/usr/bin/env bash
# Build the Python environments used in this exploration. CPU-only PyTorch.
set -u
export PATH="$HOME/.local/bin:$PATH"
E=/tmp/explore/envs; L=/tmp/explore/logs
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
echo "all done $(date -u +%H:%M:%S)" >> "$L/install_status.txt"
