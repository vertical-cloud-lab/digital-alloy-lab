"""Fresh Xometry instant quotes for the simplified pieces (issue 391, task 3): manifest and staged files.

PR 379's route, unchanged: the Onshape rig from CLAUDE.md (headed Chrome on Xvfb, its traffic through a lab Pi's SOCKS
tunnel), signed in with the lab's Xometry login, and PR 379's own script,
desktop-lpbf/analysis/outsourcing/xometry/xometry_quote.py (batch, leads, signout). Quotes only: nothing is ordered.

Small quotes (2-3 parts), because PR 379 found a quote offers expedite only when every part on it qualifies. One
as-drawn piece (MK-22b, from today's parts.py, with its fab drawing and PR 379's settings) goes up again next to its
simplified version, to separate the simplification from any change in Xometry's prices since Dec 11.

    python desktop-lpbf/pareto/outsourced-parts/xometry_batches.py      # out/xometry/manifest.json, /tmp/xq391/<batch>/
    X="python desktop-lpbf/analysis/outsourcing/xometry/xometry_quote.py --cdp http://127.0.0.1:9222"
    $X signin
    $X batch out/xometry/manifest.json <batch> --dir /tmp/xq391/<batch> --out out/xometry/results/<batch>.json \\
        --export-control-no
    $X leads out/xometry/results/<batch>.json
    $X signout
"""
from __future__ import annotations

import json
import pathlib
import shutil
import sys

import cadquery as cq

from common import FAB, FT, OUT

BATCHES = {
    "391-a-s1s2": ["MK-22b-S", "MK-22b", "MK-10c-S"],
    "391-b-ft0": ["MK-03-S", "MK-04-S", "MK-05-S"],
    "391-c-rods": ["MK-06a-S", "MK-06a-S2"],
    "391-d-tube-rodend": ["MK-10a-S", "MK-15c-S"],
    "391-e-t3": ["MK-24-S", "MK-25-S", "MK-29c-S"],
    "391-f-ports": ["MK-19b-S", "MK-21a-S", "MK-20c-S"],      # second round: no anodize, eased flatness
}
STAGE = pathlib.Path("/tmp/xq391")


def main():
    sim = {v["vid"]: v for v in json.load(open(OUT / "simplified.json"))}
    base = {r["pid"]: r for r in json.load(open(FAB / "out" / "xometry" / "manifest.json"))}
    man = []
    for b, pids in BATCHES.items():
        d = STAGE / b
        d.mkdir(parents=True, exist_ok=True)
        for pid in pids:
            if pid in sim:
                v = sim[pid]
                c = v["xometry"]
                qty = max(v["qty"])
                rec = dict(pid=pid, name=v["record"]["name"], state=v["record"]["state"], batch=b, qty=qty,
                           qty_list=v["qty"], step=f"desktop-lpbf/pareto/outsourced-parts/out/step/{pid}.step",
                           drawing=f"desktop-lpbf/pareto/outsourced-parts/out/drawings/{pid}.pdf",
                           tight=c.get("tight"), tight_n=c.get("tight_n"), rough_uin=c.get("rough_uin"),
                           rough_n=c.get("rough_n"), threads=c.get("threads") or 0, finish=c.get("finish"),
                           set_material=c.get("set_material"), set_process=c.get("set_process"), notes=c["notes"],
                           variant_of=v["base"])
                shutil.copy(OUT / "step" / f"{pid}.step", d / f"{pid}.step")
                shutil.copy(OUT / "drawings" / f"{pid}.pdf", d / f"{pid}.pdf")
            else:                                   # the as-drawn control: today's parts.py solid, the fab drawing
                r = dict(base[pid])
                sys.path.insert(0, str(FAB))
                sys.path.insert(0, str(FT / "cad"))
                import parts as PT
                pc = {"MK-22b": PT.mk22_adapter}[pid]()
                cq.exporters.export(cq.Workplane().add(pc.solid), str(d / f"{pid}.step"))
                shutil.copy(FAB / "drawings" / f"{pid}.pdf", d / f"{pid}.pdf")
                rec = dict(r, batch=b, qty=1, qty_list=[1], variant_of=None,
                           step="fab/parts.py (exported for this quote, as drawn)",
                           drawing=f"desktop-lpbf/fast-track/fab/drawings/{pid}.pdf")
            man.append(rec)
    (OUT / "xometry").mkdir(exist_ok=True)
    json.dump(man, open(OUT / "xometry" / "manifest.json", "w"), indent=1, ensure_ascii=False)
    for b, pids in BATCHES.items():
        print(b, sorted(p.name for p in (STAGE / b).iterdir()))


if __name__ == "__main__":
    main()
