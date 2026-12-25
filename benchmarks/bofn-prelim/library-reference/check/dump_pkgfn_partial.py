"""Write the rows of unfinished pKGFN runs from their saved states, for the per-seed table.

A pKGFN run writes `results/k<kappa>/pkgfn_ref_s<seed>.json` only when it finishes. This
reads `ckpt/k<kappa>/pkgfn_ref_s<seed>/latest.pt` (saved after every step) of every run that
hasn't finished and writes its rows so far to `out/partial/k<kappa>/pkgfn_ref_s<seed>.json`.
Run it in the pKGFN environment (the state holds the authors' model objects):

    /tmp/pkgfn-venv/bin/python check/dump_pkgfn_partial.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import pkgfn_authors  # noqa: E402,F401  (puts the authors' code and ../ on the path for unpickling)
import torch  # noqa: E402


def is_running(kappa: str, seed: str) -> bool:
    """True if a python process is running this cell (`common.py pkgfn_ref <kappa> <seed>`)."""
    for cmd in Path("/proc").glob("[0-9]*/cmdline"):
        try:
            argv = cmd.read_bytes().split(b"\0")
        except OSError:
            continue
        argv = [a.decode(errors="replace") for a in argv if a]
        if argv and argv[0].endswith(("python", "python3")) and argv[-4:] == ["common.py", "pkgfn_ref", kappa, seed]:
            return True
    return False


for st_path in sorted((HERE / "ckpt").glob("k*/pkgfn_ref_s*/latest.pt")):
    kap, cell = st_path.parent.parent.name, st_path.parent.name
    if (HERE / "results" / kap / f"{cell}.json").exists():
        continue
    st = torch.load(st_path, weights_only=False)
    out = HERE / "out" / "partial" / kap / f"{cell}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = st["rows"]
    seed = cell.rsplit("_s", 1)[1]
    status = "running" if is_running(kap[1:], seed) else "stopped"
    out.write_text(json.dumps({"kind": "pkgfn_ref", "kappa": float(kap[1:]), "seed": int(seed),
                               "partial": True, "status": status, "it": st["it"], "spent": rows[-1]["spent"],
                               "wall_s": st.get("wall_s"), "rows": rows}, indent=1))
    print(out.relative_to(HERE), "it", st["it"], "spent", rows[-1]["spent"], status)
