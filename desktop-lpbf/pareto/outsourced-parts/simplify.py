"""Simplified versions of the machined pieces, for outsourcing (issue 391, task 1).

Each variant is built by fab/parts.py's own builder with some features left out (Piece.hole, Piece.setup patched
for that piece only), so it is the as-drawn piece less exactly what moves to BYU or to a bought fit. What moves is
drill-press or hand work (a radial set-screw tap, side heater holes, a clamp-screw hole): BYU's "at most minor
machining". Callouts are relaxed only where a bought fit, a split clamp or a gasket takes the slack. Each variant
keeps its piece's function; the reason is in WHY below and in out/simplified.md.

For each variant this writes:
  out/step/<vid>.step       the finished solid, for the instant quote
  out/drawings/<vid>.pdf    a drawing sheet from fab/drawings.py (same kernel and layout as the fab drawings)
  /tmp/pareto-fab/          BREPs and pieces.json for FreeCAD CAM (cam_variants.py)
  out/simplified.json       the piece record (features, setups, holes, tolerances), the changes, BYU's steps, the
                            Xometry configuration and the quantities to quote

    python desktop-lpbf/pareto/outsourced-parts/simplify.py
"""
from __future__ import annotations

import contextlib
import copy
import json
import pathlib
import sys

import cadquery as cq

from common import FAB, FT, HERE, OUT

sys.path.insert(0, str(FAB))
sys.path.insert(0, str(FT / "cad"))
import parts as PT  # noqa: E402
import drawings as DR  # noqa: E402

SCR = pathlib.Path("/tmp/pareto-fab")
MANIFEST = {r["pid"]: r for r in json.load(open(FAB / "out" / "xometry" / "manifest.json"))}


def base_cfg(pid: str) -> dict:
    """PR 379's Xometry settings for the as-drawn piece (fab/out/xometry/manifest.json)"""
    r = MANIFEST[pid]
    return dict(tight=r.get("tight"), tight_n=r.get("tight_n"), rough_uin=r.get("rough_uin"), rough_n=r.get("rough_n"),
                threads=r.get("threads"), finish=r.get("finish"), set_material=r.get("set_material"),
                set_process=r.get("set_process"), notes=r.get("notes", ""))


# vid: base piece, builder, what is left out, callout changes, BYU's steps (what, minutes), quantities, why
VARIANTS = [
    dict(vid="MK-03-S", base="MK-03", build=lambda: PT.mk03()[0], drop_holes={"A", "B"}, drop_setups={"-X"},
         cfg=dict(),
         byu=[("drill the 4 heater holes 6.10 x 21 and the thermocouple hole 2.0 x 15 into the -X face on the drill "
               "press (vise, fence, depth stop); a 6.1 drill holds 6.10 +0.05/0", 30)],
         qty=[1],
         why="The third mill setup only drilled the -X face's 5 holes; they are drill-press work (the flat study's "
             "simplest version). The 40 H7 bore and the powder-plane top keep their callouts: they are the piston's "
             "fit and the layer reference."),
    dict(vid="MK-04-S", base="MK-04", build=PT.mk04, drop_holes={"D"}, drop_setups={"+Y"},
         cfg=dict(threads=3),
         byu=[("drill 2.5 and tap the radial M3 set-screw hole in a V-block on the drill press, after fitting the rod",
               15)],
         qty=[1],
         why="The side setup only drilled and tapped the radial M3 set-screw hole: drill-press work in a V-block. The "
             "39.80 OD keeps its callout: it guides the plate in the 40 H7 bore."),
    dict(vid="MK-05-S", base="MK-05", build="mk05_d39.6", drop_holes=set(), drop_setups=set(),
         cfg=dict(tight="±.001″", tight_n=1, threads=0),
         tol=["OD 39.60 +-0.13 (it no longer guides: the heater plate MK-04 does, and the disc only has to stay inside "
              "the 40 H7 bore: 0.07-0.33 a side)", "thickness 6.00 +-0.03; top face flatness 0.02 (powder layer "
              "reference)", "top face: as faced Ra 1.6"],
         byu=[],
         qty=[10, 20],
         why="The OD's 0/-0.025 fit was a second guide; the flat study showed the heater plate guides and the disc "
             "only has to clear the bore (drawn 39.60 so a laser-cut edge still clears). The OD drops to the standard "
             "tolerance; the top face (thickness and flatness, the powder reference) keeps ±.001. Discs wear: "
             "quoted at 10 and 20."),
    dict(vid="MK-06a-S", base="MK-06a", build=lambda: PT.mk06("box"), drop_holes=set(), drop_setups=set(),
         cfg=dict(tight=None, tight_n=None, rough_uin=16, rough_n=1, threads=0),
         byu=[("pot the lead plug: vacuum epoxy in the lower end (as drawn)", 30)],
         qty=[1, 2],
         why="Every dimension of the rod holds at the standard ±.005 (0.13) except the OD, which is the bought "
             "tube's (seamless 304, ASTM A269) and is not machined; the gland zone keeps its 16 uin polish (Parker's "
             "10-20 uin for a rod seal). Rods wear on the seals: quoted at 1 and 2."),
    dict(vid="MK-06a-S2", base="MK-06a", build="mk06_plain", drop_holes=set(), drop_setups=set(),
         cfg=dict(tight=None, tight_n=None, rough_uin=16, rough_n=1, threads=0),
         tol=["OD as bought: seamless 304 tube 1/2 x 0.035 in. (ASTM A269), measured 12.62-12.73; gland zone polished "
              "to 16 RMS", "length 84.6 +-0.1; ends square within 0.05; 0.5 x 15 deg lead-in chamfer at the top end"],
         byu=[("cut the 3 lead notches 7 x 6.5 through one wall with a slitting disc and file, from marked lines, and "
               "drill the 2.5 set-screw dimple in a V-block (the flat study's simplest version)", 45),
              ("pot the lead plug: vacuum epoxy in the lower end (as drawn)", 30)],
         qty=[1, 2],
         why="The vendor only cuts, faces and polishes the tube; the notches and the dimple are hand work (flat "
             "study). Quoted at 1 and 2 (rods wear)."),
    dict(vid="MK-10a-S", base="MK-10a", build=lambda: PT.mk10_tube("long"), drop_holes=set(), drop_setups=set(),
         cam_solid=True, cfg=dict(tight=None, tight_n=None),
         tol=["length 108.9 +-0.13; ends square within 0.1", "lower end's counterbore Ø92.0 x 3.5 at the standard "
              "±.005: it takes the flange's Ø91 spigot (0.5 a side)"],
         byu=[("slit both seams with a 0.8 mm slitting saw (tube in a fixture), deburr (as PR 379: the quoted solid "
               "is the tube before slitting)", 35), ("bond the 0.5 mm light-baffle strip along one half's seams", 10)],
         qty=[1],
         why="Its ±.002 callouts (length, counterbore) hold at the standard ±.005: the counterbore takes a Ø91 spigot "
             "with 0.5 a side, and the length's +-0.2 is wider than ±.005. Same solid as PR 379's quote."),
    dict(vid="MK-10c-S", base="MK-10c", build=lambda: PT.mk10_collar("box"), drop_holes={"A", "B"},
         drop_setups={"+X"}, cfg=dict(threads=0),
         byu=[("drill and tap the 2 x M3 interlock-switch holes and the 2 x M4 set-screw holes, radial, with the "
               "collar in a V-block on the drill press (the flat study's simplest version)", 25)],
         qty=[1],
         why="The on-its-side setup only made 4 radial tapped holes: drill-press work. The lens bore and the spigot "
             "keep their callouts."),
    dict(vid="MK-15c-S", base="MK-15c", build=PT.mk15_clamp, drop_holes={"B", "C"}, drop_setups={"+X"},
         cfg=dict(threads=0),
         byu=[("drill 3.3 across the slit and c'bore 8 x 4.5, tap the far half M4; drill and tap the M3 for the AE "
               "hold-down, on the drill press with the block on its +X face", 20)],
         qty=[1],
         why="The +X setup only made the clamp-screw hole and one M3: drill-press work. The rod bore (12.95 +0.05/0, "
             "square within 0.02) and the AE face keep their callouts."),
    dict(vid="MK-22b-S", base="MK-22b", build=PT.mk22_adapter, drop_holes={"B", "C"}, drop_setups={"+Y"},
         cfg=dict(tight="±.002″", tight_n=1, threads=0),
         tol=["bore 27.10 at the standard ±.005: the split sleeve's clamp screw closes it on the collimator (its Ø27 "
              "is from photos)", "plate face flat within 0.05 (it seats on the input plate; ±.002 entered)",
              "holes A on Ø70.0 +-0.1"],
         byu=[("drill 3.3 through both halves across the slit, tap M4, open the +y half to 4.5 (drill press)", 15)],
         qty=[1],
         why="The side setup only made the clamp-screw hole. The bore is a split clamp, so its +0.05/0 fit goes to "
             "the standard tolerance: the screw takes up the slack, and the collimator's diameter is only known from "
             "photos anyway. The plate face keeps a ±.002 flatness."),
    dict(vid="MK-24-S", base="MK-24", build=lambda: PT.mk24()[0], drop_holes={"A", "B", "C"},
         drop_setups={"-X", "+X"}, cfg=dict(),
         byu=[("drill the 4 heater holes 6.10 x 21 (2 from each end) and the thermocouple hole into the block's ends on "
               "the drill press", 35)],
         qty=[1],
         why="The two end setups only drilled heater and thermocouple holes: drill-press work. The EDM bore and the "
             "powder-plane top keep their callouts."),
    dict(vid="MK-25-S", base="MK-25", build=PT.mk25, drop_holes={"E"}, drop_setups={"-Y"}, cfg=dict(),
         byu=[("drill 2.5 and tap the M3 set-screw hole into the socket from the front face (drill press)", 15)],
         qty=[1],
         why="The front-face setup only made the rod's set-screw tap: drill-press work."),
    dict(vid="MK-29c-S", base="MK-29c", build="mk29c", drop_holes={"D"}, drop_setups={"+X"}, cfg=dict(),
         byu=[("drill 2.5 and tap the radial M3 set-screw hole in a V-block (drill press)", 15)],
         qty=[1],
         why="The side setup only made the radial set-screw tap: drill-press work."),
]


@contextlib.contextmanager
def patched(pid: str, drop_holes: set, drop_setups: set):
    """Piece.hole and Piece.setup skip what the variant leaves out, for that piece only"""
    hole0, setup0 = PT.Piece.hole, PT.Piece.setup

    def hole(self, hid, *a, **k):
        if self.pid == pid and hid in drop_holes:
            return None
        return hole0(self, hid, *a, **k)

    def setup(self, up, **k):
        if self.pid == pid and up in drop_setups:
            return None
        return setup0(self, up, **k)
    PT.Piece.hole, PT.Piece.setup = hole, setup
    try:
        yield
    finally:
        PT.Piece.hole, PT.Piece.setup = hole0, setup0


def build(v: dict):
    b = v["build"]
    with patched(v["base"], v["drop_holes"], v["drop_setups"]):
        if b == "mk05_d39.6":
            d0 = PT.P["plate_d"]
            PT.P["plate_d"] = 39.6
            try:
                pc = PT.mk05()
            finally:
                PT.P["plate_d"] = d0
        elif b == "mk06_plain":
            pc = PT.mk06("box")
            pc.solid = pc.pre
            pc.cam_solid = None
            pc.features, pc.holes, pc.setups = [], [], []
        elif b == "mk29c":
            pc = next(p for p in PT.mk29() if p.pid == "MK-29c")
        else:
            pc = b()
    if v.get("cam_solid") and pc.cam_solid is not None:
        pc.solid = pc.cam_solid
    pc.pid = v["vid"]
    for su in pc.setups:
        su["name"] = v["vid"] + su["name"][len(v["base"]):]
    if v.get("tol"):
        pc.tol = list(v["tol"])
    pc.name = pc.name + " (simplified for outsourcing)"
    return pc


def main():
    (OUT / "step").mkdir(exist_ok=True)
    (OUT / "drawings").mkdir(exist_ok=True)
    (SCR / "pieces").mkdir(parents=True, exist_ok=True)
    (SCR / "drawings").mkdir(exist_ok=True)
    DR.SCR = SCR
    recs, out = [], []
    for v in VARIANTS:
        pc = build(v)
        rec = pc.record()
        cs = pc.cam_solid if pc.cam_solid is not None else pc.solid
        cs.exportBrep(str(SCR / "pieces" / (pc.pid + ".brep")))
        pc.solid.exportBrep(str(SCR / "pieces" / (pc.pid + "_draw.brep")))
        start = pc.pre if pc.pre is not None else (PT.blank_solid(pc.blank) if pc.blank else None)
        if start is not None:
            start.exportBrep(str(SCR / "pieces" / (pc.pid + "_start.brep")))
            rec["start_volume_cm3"] = round(start.Volume() / 1000, 2)
        cq.exporters.export(cq.Workplane().add(pc.solid), str(OUT / "step" / f"{pc.pid}.step"))
        DR.sheet(rec, OUT / "drawings" / f"{pc.pid}.pdf")
        cfg = base_cfg(v["base"])
        cfg.update(v["cfg"])
        # the thread count entered at Xometry is the tapped holes left on the model (the base pieces' manifest
        # counts equal their modelled taps; a dropped tapped hole must come off the count too)
        n_tap = sum(len(f.get("pts") or []) for f in rec.get("features", []) if f.get("hole_kind") == "tap")
        if cfg.get("threads") != n_tap:
            print(f"{pc.pid}: threads {cfg.get('threads')} -> {n_tap} (modelled tapped holes)")
        cfg["threads"] = n_tap
        moved = [f"{s[0]} ({s[1]} min)" for s in v["byu"]]
        cfg["notes"] = (f"Simplified {v['base']} ({pc.pid}): " + v["why"] + " Tolerances: " + "; ".join(pc.tol)
                        + (" Left to the buyer: " + "; ".join(s[0] for s in v["byu"]) if v["byu"] else ""))[:1000]
        recs.append(rec)
        out.append(dict(vid=pc.pid, base=v["base"], why=v["why"], byu=v["byu"], byu_min=sum(s[1] for s in v["byu"]),
                        moved=moved, qty=v["qty"], xometry=cfg, record=rec,
                        dropped_holes=sorted(v["drop_holes"]), dropped_setups=sorted(v["drop_setups"])))
        print(f"{pc.pid}: {rec['volume_cm3']} cm3, {len(pc.setups)} mill setups, {pc.n_holes()} holes; "
              f"BYU {sum(s[1] for s in v['byu'])} min")
    (SCR / "pieces.json").write_text(json.dumps(dict(made="issue 391", pieces=recs), indent=1))
    json.dump(out, open(OUT / "simplified.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
