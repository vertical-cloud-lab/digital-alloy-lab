"""Replay stored runs with the stored code and record what the stored JSON lacks.

The stored code reproduces the stored runs bit for bit (see ../repro/), so a
replay *is* the stored run. For every purchase it records the stage, whether the
EI-per-dollar fallback fired (pKGFN), the best KG per stage from the stored
estimator and the chosen node input; it saves the data before chosen iterations
so the old and new searches can be compared on exactly the states the stored
planner visited.

    python check/replay_old.py <kind> <kappa> <seeds> <out_dir> [save_its]
    e.g. python check/replay_old.py pkgfn 1.0 0-19 check/replay 5,15,30

Writes <out_dir>/k<kappa>/<kind>_s<seed>.json and, for save_its, the state files
<out_dir>/k<kappa>/states/<kind>_s<seed>_it<k>.pt (Data before decision k).
"""

import copy
import json
import os
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parent))
os.environ.setdefault("BOFN_NO_REC", "1")

import torch  # noqa: E402

torch.set_num_threads(1)
import bofn_alloy as BA  # noqa: E402
import policies as PO  # noqa: E402
from bofn_alloy import Network  # noqa: E402

cap = {"buf": {}, "iters": [], "save": set(), "states": {}}
_orig_kg = Network.kg
_orig_rec = PO.Recorder.__call__


def kg_wrapper(self, group, Z, Xi, eps, w, ww, chunk=4):
    val = _orig_kg(self, group, Z, Xi, eps, w, ww, chunk)
    kgc = val.clamp_min(0)
    j = int(kgc.argmax())
    # pkgfn_free scores its atomize-and-print lookahead first, as an "L" fantasy before "C"
    key = "A+L" if (group == "L" and "C" not in cap["buf"]) else group
    cap["buf"][key] = {"kg": float(kgc[j]), "z": [round(float(v), 6) for v in Z[j]], "n_cand": int(Z.shape[0]), "m_inner": int(Xi.shape[0]),
                       "n_zero": int((kgc <= 1e-12).sum())}
    return val


def rec_wrapper(self, net, it, action):
    _orig_rec(self, net, it, action)
    if it > 0:
        cap["iters"].append({"it": it, "action": action, "spent": self.d.spent, "kg": cap["buf"]})
    cap["buf"] = {}
    if it + 1 in cap["save"]:
        cap["states"][it + 1] = copy.deepcopy(self.d)


Network.kg = kg_wrapper
PO.Recorder.__call__ = rec_wrapper


def save_state(path, d, it):
    st = {"it": it, "obs": {n: (torch.stack(X) if X else None, torch.tensor(y)) for n, (X, y) in d.obs.items()},
          "calphad": dict(d.calphad), "lots": [{"c": L["c"], "a": L["a"], "q": L["q"]} for L in d.lots],
          "builds": [dict(B) for B in d.builds], "full": list(d.full), "spent": d.spent, "log": list(d.log)}
    torch.save(st, path)


def main():
    kind, kappa, seeds, out = sys.argv[1], float(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
    save_its = {int(v) for v in sys.argv[5].split(",")} if len(sys.argv) > 5 else set()
    lo, _, hi = seeds.partition("-")
    for seed in range(int(lo), int(hi or lo) + 1):
        path = out / f"k{kappa:g}" / f"{kind}_s{seed}.json"
        if path.exists():
            continue
        cap.update(buf={}, iters=[], save=save_its, states={})
        t0 = time.time()
        res = PO.run(kind, kappa, seed, 100_000)
        stored = json.loads((HERE.parents[1] / "results" / f"k{kappa:g}" / f"{kind}_s{seed}.json").read_text())
        same = [r["action"] for r in res["rows"]] == [r["action"] for r in stored["rows"]] and all(
            abs(a["best_validated"] - b["best_validated"]) < 1e-12 for a, b in zip(res["rows"], stored["rows"]))
        for row, itr in zip(res["rows"][1:], cap["iters"]):
            itr["fallback"] = bool(row.get("fallback", False))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"kind": kind, "kappa": kappa, "seed": seed, "identical_to_stored": same,
                                    "n_fallback": sum(i.get("fallback", False) for i in cap["iters"]), "n_iters": len(cap["iters"]),
                                    "iters": cap["iters"], "wall_s": time.time() - t0}))
        for it, d in cap["states"].items():
            sp = out / f"k{kappa:g}" / "states" / f"{kind}_s{seed}_it{it:03d}.pt"
            sp.parent.mkdir(parents=True, exist_ok=True)
            save_state(sp, d, it)
        print(f"{kind} s{seed}: identical {same}, fallback {sum(i.get('fallback', False) for i in cap['iters'])}/{len(cap['iters'])}, {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
