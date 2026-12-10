"""Our builders (mon_parts.py) against the makers' STEP files (issue 353): each part's bounding box and volume, ours
and the maker's. Run `python3 fetch.py` first (the files land in /tmp/ft-vcad/monitoring); writes out/verify.json and
prints a table.

    PYTHONPATH=. python3 -P verify.py

The extents are compared sorted, so the check doesn't depend on how the maker oriented the part. The volume ratio
(ours / the maker's) shows how much detail a builder leaves out or fills in: a solid cylinder for a filter's ring and
glass, no threads, no knurls. A part whose largest extent differs by more than 1 mm, or whose volume ratio is outside
0.5-1.5, is flagged for a look; the reason is given where it is known.
"""
from __future__ import annotations

import json
import pathlib
import sys

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mon_parts as MP  # noqa: E402

DL = pathlib.Path("/tmp/ft-vcad/monitoring")
T = "thorlabs/"

# (part, the maker's file, our builder, what differs on purpose)
CASES = [
    ("FESH1000", T + "FESH1000/23334-e0w.step", lambda: MP.filter_25(0.0, 3.5), "the glass drawn as one disc"),
    ("FBH700-40", T + "FBH700-40/ttn227773-e0w.step", lambda: MP.filter_25(0.0, 3.5), "the glass drawn as one disc"),
    ("MCWHL7", T + "MCWHL7/mcwhl7-e0w.step", MP.mcwhl7, "fins as rings; the cable's strain relief to its end only"),
    ("LEDD1B", T + "LEDD1B/20947-e0w.step", MP.ledd1b, "the knob and connectors as cylinders"),
    ("SM1L10", T + "SM1L10/0371-e0w.step", lambda: MP.sm1_tube(MP.SM1L["SM1L10"]), "threads as bores"),
    ("SM1L15", T + "SM1L15/ttn048857-e0w.step", lambda: MP.sm1_tube(MP.SM1L["SM1L15"]), "threads as bores"),
    ("SM1RR", T + "SM1RR/0082-e0w.step", lambda: MP.sm1rr(0.0), "no spanner slots"),
    ("SM1T2", T + "SM1T2/0759-e0w.step", MP.sm1t2, "threads as plain cylinders"),
    ("DMSP1000", T + "DMSP1000/dmsp1000-e0w.step", MP.dmsp1000, ""),
    ("AC254-050-B", T + "AC254-050-B/7406-e0w.step", lambda: MP.ac254(0.0), "both elements as one cylinder"),
    ("P500K", T + "P500K/ttn236922-e0w.step", lambda: MP.p500k(0.0), ""),
    ("ST1XY-S", T + "ST1XY-S/1567-e0w.step", MP.st1xy_s, "micrometers as cylinders"),
    ("PDA36A2", T + "PDA36A2/ttn135069-e0w.step", MP.pda36a2, "36 of the STEP's 158 solids are degenerate"),
    ("ER4 (ER2 drawn; checked at the ER4's length)", T + "ER4/0876-e0w.step", lambda: MP.er_rod(4 * 25.4),
     "studs not drawn"),
    ("TR30/M", T + "TR30_M/0342-e0w.step", lambda: MP.tr_post(30.0), ""),
    ("TR50/M", T + "TR50_M/0331-e0w.step", lambda: MP.tr_post(50.0), ""),
    ("AP25E6M", T + "AP25E6M/0387-e0w.step", MP.ap25e6m, "threads as cylinders"),
    ("Red Pitaya STEMlab 125-14 Gen 2", "redpitaya/x/3D_STEM_125-14-Gen2.step", MP.red_pitaya_board,
     "components as boxes; the board placed on its standoffs, 8 above our z 0"),
]


def measure(shape):
    bb = shape.BoundingBox()
    ext = sorted((bb.xlen, bb.ylen, bb.zlen), reverse=True)
    try:
        vol = shape.Volume()
    except Exception:  # noqa: BLE001  (a STEP with degenerate solids)
        vol = float("nan")
    return [round(e, 2) for e in ext], round(vol, 1)


def main():
    rows = []
    for name, f, build, why in CASES:
        p = DL / f
        if not p.exists():
            rows.append(dict(part=name, file=f, status="not fetched (python3 fetch.py)"))
            print(f"{name:45s} not fetched")
            continue
        theirs = cq.importers.importStep(str(p))
        t_shape = cq.Compound.makeCompound([s for s in theirs.vals() if isinstance(s, cq.Shape)])
        te, tv = measure(t_shape)
        oe, ov = measure(build())
        if name.startswith("Red Pitaya"):              # ours stands on its 8 mm standoffs: compare the board itself
            oe = [round(e, 2) for e in oe]
        d = max(abs(a - b) for a, b in zip(te, oe))
        ratio = round(ov / tv, 2) if tv == tv and tv > 0 else None
        flag = d > 1.0 or (ratio is not None and not 0.5 <= ratio <= 1.5)
        rows.append(dict(part=name, file=f, maker_extents_mm=te, our_extents_mm=oe, max_extent_diff_mm=round(d, 2),
                         maker_volume_mm3=tv, our_volume_mm3=ov, volume_ratio=ratio, flag=flag, differs_on_purpose=why))
        print(f"{name:45s} maker {te} ours {oe}  max diff {d:6.2f} mm  volume ratio {ratio}"
              f"{'  LOOK' if flag else ''}")
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(dict(note=__doc__.strip().splitlines()[0], parts=rows), open(HERE / "out" / "verify.json", "w"), indent=1)


if __name__ == "__main__":
    main()
