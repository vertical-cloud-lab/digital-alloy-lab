"""The ledge over the upper inlet slot (decisions.md item 8; analysis/upper_slot_ledge.py is the hand calculation): the peak
stresses fea.py's cases 1 and 1b give in the frame above the slot, read back from their .frd files.

Case 1 puts the lid's whole vacuum load (its 1 bar over the gland's outline) on the frame's top land as a uniform pressure, so
the ledge carries its full share: the hand calculation's worst case. Case 1b fuses the lid onto the frame, so the 16 mm lid and
the ledge bend together: the best case. A real lid sits on the land and presses on it, so the truth lies between the two.

    /tmp/venv/bin/python desktop-lpbf/analysis/fea/ledge_check.py [FEA_RUN directory, default /tmp/fea-run]

On 2026-12-09 the slot as one 100 mm window failed case 1 (ledge_check_no_ribs.json: that run's output, renamed), so the
model now cuts it as three windows with two ribs (lpbf_low.UPPER_SLOT ribs); ledge_check.json is the run on that model.

Writes analysis/out/fea/ledge_check.json and prints a table. The region is the back wall above the slot (x within 55 mm of
the middle, y from the inner face to the outer, z from the slot's top to the frame's top face); within it, the peaks are given
on the whole region and on the web under the lid O-ring's groove.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "analysis" / "out" / "fea"
SY = 276.0          # MPa, 6061-T6 yield (fea.py's AL["sy"])


def nodes_from_inp(path):
    ids, xyz, on = [], [], False
    with open(path) as f:
        for line in f:
            if line.startswith("*"):
                on = line.upper().startswith("*NODE") and "OUTPUT" not in line.upper() and "PRINT" not in line.upper() \
                    and "FILE" not in line.upper()
                continue
            if on:
                p = line.split(",")
                if len(p) >= 4:
                    ids.append(int(p[0]))
                    xyz.append([float(p[1]), float(p[2]), float(p[3])])
    return np.array(ids, dtype=np.int64), np.array(xyz)


def last_block(frd, name):
    cur, last = None, None
    with open(frd) as f:
        for line in f:
            if line.startswith(" -4"):
                cur = dict(name=line.split()[1], ids=[], vals=[]) if line.split()[1] == name else None
                if cur is not None:
                    last = cur
            elif line.startswith(" -1") and cur is not None:
                n = (len(line.rstrip("\n")) - 13) // 12
                cur["ids"].append(int(line[3:13]))
                cur["vals"].append([float(line[13 + 12 * k:25 + 12 * k]) for k in range(n)])
            elif line.startswith(" -3"):
                cur = None
    return np.array(last["ids"], dtype=np.int64), np.array(last["vals"], dtype=float)


def von_mises(S):
    sxx, syy, szz, sxy, syz, szx = S.T
    return np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3 * (sxy ** 2 + syz ** 2 + szx ** 2))


def slot_numbers():
    """The slot and the frame's top from lpbf_low.py's text (no CadQuery needed)."""
    src = (ROOT / "cad" / "lpbf_low.py").read_text()
    s = src.index("UPPER_SLOT = dict(")
    m = re.search(r"half=([0-9.]+), z=\(([0-9.]+), ([0-9.]+)\), step_h=([0-9.]+)", src[s:s + 200])
    half, z0, z1, step_h = (float(v) for v in m.groups())
    return dict(half=half, z=(z0, z1), step_top=(z0 + z1) / 2 + step_h / 2)


def check(run, job, label, iy=95.0, cy=111.0, top=120.0, groove_y=(97.5, 103.0), groove_floor=117.35):
    inp, frd = run / f"{job}.inp", run / f"{job}.frd"
    if not frd.exists():
        return None
    nid, xyz = nodes_from_inp(inp)
    pos = {int(i): k for k, i in enumerate(nid)}
    ids, vals = last_block(frd, "STRESS")
    rows = np.array([pos.get(int(i), -1) for i in ids])
    ok = rows >= 0
    q, S = xyz[rows[ok]], vals[ok][:, :6]
    vm = von_mises(S)
    U = slot_numbers()
    x_lim = U["half"] + 5.0
    reg = (np.abs(q[:, 0]) <= x_lim) & (q[:, 1] >= iy - 0.01) & (q[:, 1] <= cy + 0.01) & (q[:, 2] >= U["z"][1] - 0.01) \
        & (q[:, 2] <= top + 0.01)
    web = reg & (q[:, 1] >= groove_y[0]) & (q[:, 1] <= groove_y[1]) & (q[:, 2] <= groove_floor + 0.01)
    sxx = S[:, 0]
    out = dict(case=label, job=job, nodes_in_region=int(reg.sum()), nodes_in_web=int(web.sum()))
    for tag, sel in (("region", reg), ("web", web)):
        if sel.sum():
            i = np.flatnonzero(sel)[np.argmax(vm[sel])]
            j = np.flatnonzero(sel)[np.argmax(np.abs(sxx[sel]))]
            out[tag] = dict(vm_max=float(vm[i]), vm_max_at=[round(float(v), 2) for v in q[i]],
                            sxx_absmax=float(sxx[j]), sxx_absmax_at=[round(float(v), 2) for v in q[j]],
                            vm_p99=float(np.percentile(vm[sel], 99)), sf_yield=SY / float(vm[i]))
    out["whole_body_vm_max"] = float(vm.max())
    out["whole_body_vm_max_at"] = [round(float(v), 2) for v in q[int(np.argmax(vm))]]
    return out


def main(argv):
    run = pathlib.Path(argv[0]) if argv else pathlib.Path("/tmp/fea-run")
    res = []
    for job, label in (("c1_chamber", "case 1: the lid's whole load on the top land (worst case for the ledge)"),
                       ("c1b_chamber_lid_vacuum", "case 1b: the lid fused on (best case)")):
        r = check(run, job, label)
        if r:
            res.append(r)
    print("| Case | Region peak von Mises (MPa), where | Web under the groove: peak (MPa) | Yield SF at the region's peak |")
    print("|---|---|---|---|")
    for r in res:
        g, w = r.get("region", {}), r.get("web", {})
        print(f"| {r['case']} | {g.get('vm_max', float('nan')):.1f} at {g.get('vm_max_at')} | {w.get('vm_max', float('nan')):.1f} "
              f"| {g.get('sf_yield', float('nan')):.1f} |")
    (OUT / "ledge_check.json").write_text(json.dumps(dict(source=str(run), slot=slot_numbers(), results=res), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
