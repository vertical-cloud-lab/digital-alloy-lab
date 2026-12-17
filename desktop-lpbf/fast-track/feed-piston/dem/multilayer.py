#!/usr/bin/env python
"""Twenty layers in a row on the dose-and-spread strip, with a part that melts and shrinks: a cluster job (issue 422).

dose_spread.py lays one layer (and three doses in a row with no plate). What the runner can't afford is the steady
state: a part under the layer shrinks as it melts, so each new layer is thicker than the plate step, and the chamber's
dose has to keep up layer after layer, while the hopper's pile is the same every stroke. This driver runs N layers of
dose_spread.py's "plate" strip (chamber 2.4 mm, land, plate 4.8 mm, overflow; 0.40 mm periodic across; the same
grains, contact model, cord and speed) and between layers does what the machine does:

  - melts the part: every grain whose center lies over the part's footprint (x 4.9-7.3 mm, half the plate) is removed
    and its solid volume raises a flat solid block (the part) by volume / footprint, so the part is fully dense and
    the powder over it is what the next stroke must refill (no spatter or denudation: a lower bound on the layer);
  - steps the plate down one layer (30 um): grains on the plate, the rough floor and the part move down 30 um;
  - piston: raises the chamber's grains by delta (dose factor x 30 um x plate / chamber length); hopper: puts a new
    pile of the piston's nominal dose in front of the cord, as dose_spread.py's hopper cases do;
  - returns the cord to its start (the return stroke is not simulated, as in dose_spread.py's three-dose cases).

Per layer it writes: the solid laid over the powder zone and over the part (um), the powder thickness and its packing
over the part (the effective layer), coverage, the dose delivered, and the part's height.

    # on the runner: a two-layer smoke test with the existing fills (minutes)
    python multilayer.py run --case ml_smoke --steps 300
    # on the cluster (cluster/README.md): the taller chamber fills first, then each case, one per array task
    python multilayer.py fills
    python multilayer.py run --case ml_pl_df2
    python multilayer.py post

Environment: DEPOSIT_WORK (work dir), FP_NP (MPI ranks per LAMMPS run, default 1), FP_FILL_GRAINS (grains in the
chamber fill column; 14000 settles to ~3.6 mm, enough for 20 layers at dose factor 2), FP_REP (a replicate, default 1:
other floor bumps, another tiling of the fill and other hopper piles; writes <case>_r<REP>.json). Single first layers
differ by 0.02-0.05 in packing between runs (dose_spread.py's *_r2 cases), so run each case at least twice before
comparing feeds.
"""
import argparse
import json
import math
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("DEPOSIT_WORK", "/tmp/feed-piston-dem")
import dose_spread as DS  # noqa: E402
import chamber_fill as CF  # noqa: E402

dem = DS.dem
WORK = pathlib.Path(os.environ["DEPOSIT_WORK"]) / "multilayer"
OUT = HERE.parent / "out" / "multilayer"
NP = int(os.environ.get("FP_NP", "1"))
REP = int(os.environ.get("FP_REP", "1"))      # a replicate: other floor bumps, another tiling of the fill, other piles
T1 = 30e-6                                   # the plate's step
PART = (4.9e-3, 7.3e-3)                      # the part's footprint (x); all of y (periodic)
CASES = {
    "ml_pl_df2": dict(feed="piston", fill="loose", df=2.0, layers=20),
    "ml_pt_df2": dict(feed="piston", fill="tapped", df=2.0, layers=20),
    "ml_pl_df15": dict(feed="piston", fill="loose", df=1.5, layers=20),
    "ml_h_df2": dict(feed="hopper", fill="loose", df=2.0, layers=20),
    "ml_h_df15": dict(feed="hopper", fill="loose", df=1.5, layers=20),
    "ml_smoke": dict(feed="piston", fill="loose", df=2.0, layers=2),
    "ml_smoke_h": dict(feed="hopper", fill="loose", df=2.0, layers=2),
}


def delta_for(df):
    g = DS.GEOM["plate"]
    return df * T1 * (g["x_p1"] - g["x_p0"]) / (g["x_c1"] - g["x_c0"])


def fills():
    """The chamber fills, tall enough for 20 layers: chamber_fill.py's loose and tapped columns with more grains."""
    CF.N_GRAINS = int(os.environ.get("FP_FILL_GRAINS", "14000"))
    orig = dem.run_lammps
    dem.run_lammps = lambda cdir, **kw: orig(cdir, np_=NP, **kw)
    for case in ("loose", "tapped"):
        CF.run(case, compress=False)


def stage(cdir, rows, g, x_cord, z_p, moves, settle, rest, frames, hopper, part_top, plate_floor, meta):
    """dose_spread.py's stage with the plate floor at plate_floor and the part's block (top at part_top) added."""
    cdir = pathlib.Path(dem.fresh(str(cdir)))
    (cdir / "dump").mkdir()
    DS.write_data(cdir / "init.data", rows, DS.box_for(g, 0.4e-3))
    t_l0 = DS.T_L
    DS.T_L = -plate_floor                                       # lammps_input draws the plate's top at -T_L
    try:
        txt, dt, n_mv = DS.lammps_input(g, x_cord, z_p, 0.0, moves, settle, rest, frames, hopper)
    finally:
        DS.T_L = t_l0
    if part_top > plate_floor + 1e-9:
        lines = txt.splitlines()
        k = next(i for i, ln in enumerate(lines) if ln.startswith("fix w_plate "))
        mw = lines[k].split("granular", 1)[1].rsplit("region", 1)[0].strip()
        lines[k + 1:k + 1] = [f"region part block {PART[0]:.6e} {PART[1]:.6e} -1e-3 {DS.W + 1e-3:.6e} -1.0 "
                              f"{part_top:.6e} side out",
                              f"fix w_part active wall/gran/region granular {mw} region part"]
        txt = "\n".join(lines) + "\n"
    if meta.get("steps"):                                       # smoke test: cut every run to a few hundred steps
        txt = "\n".join(f"run {min(int(ln.split()[1]), meta['steps'])}" if ln.startswith("run ") else ln
                        for ln in txt.splitlines()) + "\n"
    (cdir / "in.lmp").write_text(txt)
    meta = dict(meta, dt=dt, n_move=n_mv, x_cord=x_cord, z_piston=z_p, part_top=part_top, plate_floor=plate_floor,
                n_atoms=len(rows))
    print(cdir, "atoms", len(rows), "steps", n_mv, flush=True)
    rc, wall = dem.run_lammps(str(cdir), np_=NP)
    meta.update(rc=rc, wall_s=wall)
    (cdir / "meta.json").write_text(json.dumps(meta, indent=1, default=float))
    print(cdir, "rc", rc, "min", round(wall / 60, 1), flush=True)
    if rc != 0:
        raise SystemExit(f"{cdir}: LAMMPS returned {rc}")
    return cdir


def layer_metrics(d, g, part_top, plate_floor):
    """After a stroke: solid laid (um) over the powder zone and over the part, the powder's thickness and packing
    over the part, coverage of the part by grains."""
    typ = d["type"].astype(int)
    pw = (typ == DS.T_CH) | (typ == DS.T_PILE)
    x, z, r = d["x"], d["z"], d["radius"]
    vol = 4.0 / 3.0 * np.pi * r ** 3
    out = {}
    # the powder zone: the plate outside the part, 0.3 mm in from the plate's ends and 0.1 mm off the part
    zones = {"powder": [(g["x_p0"] + 0.3e-3, PART[0] - 0.1e-3), (PART[1] + 0.1e-3, g["x_p1"] - 0.3e-3)],
             "part": [(PART[0] + 0.1e-3, PART[1] - 0.1e-3)]}
    for nm, segs in zones.items():
        m = np.zeros(len(x), bool)
        length = 0.0
        for a, b in segs:
            m |= (x >= a) & (x < b)
            length += b - a
        m &= pw
        solid_um = vol[m].sum() / (length * DS.W) * 1e6
        top = np.percentile(z[m] + r[m], 95) if m.sum() > 10 else float("nan")
        base = part_top if nm == "part" else plate_floor
        thick = top - base
        out[nm] = dict(solid_um=round(float(solid_um), 2), top_um=round(float(top * 1e6), 1),
                       thickness_um=round(float(thick * 1e6), 1),
                       packing=round(float(solid_um * 1e-6 / thick), 3) if thick > 0 else None, n=int(m.sum()))
    # coverage of the part: fraction of 10 x 10 um cells over the footprint with a grain above the part's top
    m = pw & (x >= PART[0]) & (x < PART[1])
    nx, ny = int((PART[1] - PART[0]) / 10e-6), int(DS.W / 10e-6)
    cov = np.zeros((nx, ny), bool)
    for xi, yi, ri in zip(x[m], d["y"][m] % DS.W, r[m]):
        i0, i1 = int((xi - ri - PART[0]) / 10e-6), int((xi + ri - PART[0]) / 10e-6) + 1
        j0, j1 = int((yi - ri) / 10e-6), int((yi + ri) / 10e-6) + 1
        cov[max(i0, 0):min(i1, nx), [j % ny for j in range(j0, j1)]] = True
    out["part"]["coverage"] = round(float(cov.mean()), 3)
    return out


def pile_seeds(k):
    """The hopper pile's seeds for layer k (0: the first) of replicate REP."""
    return (DS.SEEDS[0] + 100 * (REP - 1) + k, DS.SEEDS[1] + 100 * (REP - 1) + k)


def run_case(name, steps=None):
    c = CASES[name]
    g = dict(DS.GEOM["plate"])
    delta = delta_for(c["df"])
    hopper = c["feed"] == "hopper"
    n = c["layers"]
    g["d_ch"] = (n * delta + 0.25e-3) if not hopper else 0.35e-3
    x_start = g["x_c0"] - 0.75e-3
    x_end = g["x_ovf"] + 0.2e-3
    moves = [(DS.V, (x_end - x_start) / DS.V)]
    tag = name if REP == 1 else f"{name}_r{REP}"   # single first layers differ by 0.02-0.05 in packing between runs
    base = WORK / tag
    b = DS.plate_bumps(g["x_p0"], g["x_p1"], seed=REP)
    rows = [(0, DS.T_BUMP, DS.sd.D_BUMP, bx, by, -T1 + DS.sd.Z_BUMP) for (bx, by) in b]
    pc, rc_, info = DS.chamber_grains(c["fill"], g["x_c0"], g["x_c1"], g["d_ch"] if not hopper else 0.35e-3,
                                      seed_shift=2 * (REP - 1))
    solid = info["packing_core"] * delta * (g["x_c1"] - g["x_c0"])          # the nominal dose a unit width (m2)
    if hopper:
        p, dia, pinfo = DS.hopper_pile(solid, x_start, seeds=pile_seeds(0))
        rows += [(0, DS.T_PILE, di, *pi) for pi, di in zip(p, dia)]
        z_p = 0.0
    else:
        pc = pc.copy()
        pc[:, 2] += delta
        rows += [(0, DS.T_CH, 2 * ri, *pi) for pi, ri in zip(pc, rc_)]
        z_p = -g["d_ch"] + delta
    rows = [(i + 1, *r_[1:]) for i, r_ in enumerate(rows)]
    plate_floor, part_top = -T1, -T1
    res = dict(case=name, rep=REP, **c, delta_um=delta * 1e6, nominal_solid_um_on_plate=solid / (g["x_p1"] - g["x_p0"]) * 1e6,
               chamber_packing=info["packing_core"], layers_out=[])
    meta0 = dict(case=name, steps=steps)
    next_id = len(rows) + 1
    for k in range(1, n + 1):
        cdir = stage(base / f"L{k:02d}", rows, g, x_start, z_p, moves, 0.020 if (hopper or k == 1) else 0.004, 0.004,
                     12, hopper, part_top, plate_floor, dict(meta0, layer=k))
        d = dem.read_dump(str(cdir / "final.txt"))
        typ = d["type"].astype(int)
        lm = layer_metrics(d, g, part_top, plate_floor)
        in_ch = (d["x"] >= g["x_c0"]) & (d["x"] <= g["x_c1"]) & (typ == DS.T_CH)
        # melt the part: grains over the footprint go, their solid raises the part
        over = ((typ == DS.T_CH) | (typ == DS.T_PILE)) & (d["x"] >= PART[0]) & (d["x"] < PART[1])
        v_melt = float(np.sum(4.0 / 3.0 * np.pi * d["radius"][over] ** 3))
        part_top += v_melt / ((PART[1] - PART[0]) * DS.W)
        lm.update(layer=k, part_top_um=round(part_top * 1e6, 2), melted_solid_um=round(v_melt / ((PART[1] - PART[0])
                  * DS.W) * 1e6, 2), lost_to_pit=int(np.sum(d["x"] >= g["x_ovf"])))
        res["layers_out"].append(lm)
        print(name, "layer", k, json.dumps(lm), flush=True)
        if k == n:
            break
        # the next layer: plate (grains, floor bumps and part) down one step; the dose; the cord back to its start
        keep = (d["x"] < g["x_ovf"]) & ~over
        on_plate = (d["x"] >= g["x_p0"]) & (d["x"] <= g["x_p1"]) & ~in_ch
        z = d["z"] - np.where(on_plate, T1, 0.0) + np.where(in_ch & (not hopper), delta, 0.0)
        rows = [(int(d["id"][i]), int(typ[i]), 2 * d["radius"][i], d["x"][i], d["y"][i], z[i])
                for i in np.flatnonzero(keep)]
        plate_floor -= T1
        part_top -= T1
        if hopper:
            p, dia, _ = DS.hopper_pile(solid, x_start, seeds=pile_seeds(k))   # a new pile each layer
            occupied = [(r_[3], r_[5], r_[2] / 2) for r_ in rows if r_[3] < g["x_p0"]]
            for pi, di in zip(p, dia):
                if all((pi[0] - ox) ** 2 + (pi[2] - oz) ** 2 > (di / 2 + orr) ** 2 for ox, oz, orr in occupied[:2000]):
                    rows.append((next_id, DS.T_PILE, di, *pi))
                    next_id += 1
        else:
            z_p += delta
    out = OUT if not steps else base                              # smoke tests stay in the work dir
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{tag}.json").write_text(json.dumps(res, indent=1, default=float))
    return res


def post():
    rows = []
    for f in sorted(OUT.glob("ml_*.json")):
        r = json.loads(f.read_text())
        for lm in r["layers_out"]:
            rows.append((r["case"] + (f" (run {r['rep']})" if r.get("rep", 1) > 1 else ""), r["feed"], r["fill"], r["df"], lm["layer"], lm["powder"]["solid_um"],
                         lm["part"]["thickness_um"], lm["part"]["packing"], lm["part"]["coverage"], lm["part_top_um"]))
    L = ["# Many layers on the dose-and-spread strip (multilayer.py)", "",
         "| Case | Feed | Fill | DF | Layer | Solid over powder (um) | Powder over the part (um) | Its packing | "
         "Part coverage | Part top (um) |", "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    L += ["| " + " | ".join(str(v) for v in row) + " |" for row in rows]
    (OUT / "multilayer.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fills", "run", "post"])
    ap.add_argument("--case")
    ap.add_argument("--steps", type=int, default=None, help="smoke test: cap every LAMMPS run at this many steps")
    a = ap.parse_args()
    if a.cmd == "fills":
        fills()
    elif a.cmd == "run":
        run_case(a.case, a.steps)
    else:
        post()


if __name__ == "__main__":
    main()
