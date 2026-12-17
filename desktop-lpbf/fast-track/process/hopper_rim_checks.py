"""MK-08's walls at z 60 against z 35 (issue 492): what the taller hopper touches or blocks, from the CAD.

    pip install cadquery trimesh python-fcl rtree shapely
    python desktop-lpbf/fast-track/process/hopper_rim_checks.py FT-1:d40:60      # one case -> out/hopper_rim/<case>.json
    python desktop-lpbf/fast-track/process/hopper_rim_checks.py report          # all cases -> out/hopper_rim_checks.md

Each case builds cad/ft_model.py once (FT-1 on the Ø40 bed, or FT-1V) with P["hopper_rim"] set to 35 (MK-08 as drawn
until issue 492) or 60, and then moves the recoater group rigidly along x, as the carriage does (the motor's cable,
which flexes, is left out), instead of rebuilding the model at each position as cad/ft_checks.py's recoater_sweep()
does. At each of 21 positions over the stage's travel it intersects every moving part with every fixed one (exact
OpenCascade booleans, ft_checks.common_volume) and keeps the smallest gaps. At the two parks (ft_checks.travel_needed)
it intersects the moving parts with the scanned beam's envelope (ft_model.beam_cone) and casts ft_checks.sight_lines()'s
rays from the plate to the layer camera's pupil and the raking lights. The bed swap and the lid's swing are not rerun:
the lid closes over the box's top, which the static intersection at each position covers.

Tags: model (the CAD as drawn).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "hopper_rim"
CAD = HERE.parent / "cad"
CASES = ("FT-1:d40:35", "FT-1:d40:60", "FT-1V::35", "FT-1V::60")
N_POS = 21


def run(case):
    sys.path.insert(0, str(CAD))
    import cadquery as cq  # noqa: PLC0415
    import ft_model as M  # noqa: PLC0415
    import ft_checks as FC  # noqa: PLC0415
    state, bed, rim = case.split(":")
    bed = bed or None
    M.P["hopper_rim"] = float(rim)
    t0 = time.time()
    rc = M.rc_of(state)
    hx0 = rc["x0"]
    parts = M.build(state, hx=hx0, bed=bed)
    t_build = time.time() - t0
    movers = [p for p in parts if p.group == "recoater" and not p.name.startswith("Vibration motor cable")]
    statics = [p for p in parts if p.group != "recoater"]
    sbbs = [s.shape.BoundingBox() for s in statics]
    tr = FC.travel_needed(state, bed)
    lo, hi = rc["x0"] - rc["travel"] / 2, rc["x0"] + rc["travel"] / 2
    hop = next(p for p in movers if p.name.startswith("Hopper, "))
    hbb = hop.shape.BoundingBox()

    def moved(p, hx):
        return p.shape.translate(cq.Vector(hx - hx0, 0, 0))

    clashes, gaps = [], {}
    for k in range(N_POS):
        hx = lo + (hi - lo) * k / (N_POS - 1)
        for m_ in movers:
            ms = moved(m_, hx)
            mbb = ms.BoundingBox()
            for s, sbb in zip(statics, sbbs):
                if not FC.bb_overlap(mbb, sbb, pad=15.0) or FC.joint(m_.name, s.name):
                    continue
                v = FC.common_volume(ms, s.shape)
                if v > FC.VOL_TOL:
                    clashes.append(dict(hx=round(hx, 1), mover=m_.name, part=s.name, volume_mm3=round(v, 1)))
                    continue
                if ("Well block" in s.name or "Substrate" in s.name) and ("cord" in m_.name or "Hopper" in m_.name):
                    continue                                    # the blade rides on the block: the sweep's own rule
                d = ms.distance(s.shape)
                key = (m_.name, s.name)
                if key not in gaps or d < gaps[key][0]:
                    gaps[key] = (d, hx)
    gap_rows = sorted((dict(mover=a, part=b, min_gap_mm=round(d, 2), at_hx=round(x, 1)) for (a, b), (d, x) in
                       gaps.items()), key=lambda r: r["min_gap_mm"])
    # the beam's envelope and the camera's and lights' sight lines, with the hopper at each park
    cone = M.beam_cone(state, 0.0, None, bed)
    L = M.levels(state)
    cam = M.camera_geometry(state, bed)
    pupil = tuple(cam["W"][i] + cam.get("pupil_s", 30.0) * cam["u"][i] for i in range(3))
    lights = M.light_geometry(state)
    pts = [(x, y, L["dz"]) for (x, y) in FC._plate_points()]
    excl = ("Window, ", "Cover slide", "Camera port window", "Substrate", "Layer camera", "Raking light",
            "Light port ring", "Bench top")
    static_mesh_parts = [p for p in statics if not any(k in p.name for k in excl)]
    parks = {}
    for park, hx in (("right park", M.P["hx_default"]), ("left park", tr["left_park"] - 2.0)):
        beam = []
        for m_ in movers:
            ms = moved(m_, hx)
            v = FC.common_volume(cone, ms) if FC.bb_overlap(cone.BoundingBox(), ms.BoundingBox(), pad=1.0) else 0.0
            try:
                d = cone.distance(ms)
            except Exception:  # noqa: BLE001
                d = float("nan")
            beam.append(dict(part=m_.name, in_beam_mm3=round(v, 1), clearance_mm=round(d, 2)))
        beam.sort(key=lambda r: r["clearance_mm"])
        scene = [M.Part(p.name, moved(p, hx), p.color, p.pid, p.sub, p.group, 1.0) for p in movers] \
            + static_mesh_parts
        mesh = FC._scene_mesh(scene, excl)
        f_cam, _ = FC._visible(mesh, pts, pupil)
        row = dict(hx=round(hx, 1), camera_sees_pct=round(100 * f_cam, 1), beam=beam[:4])
        for kk, lg in lights.items():
            src = lg.get("src") or tuple(lg["port_in"][i] + 30.0 * lg["u"][i] for i in range(3))
            f, _ = FC._visible(mesh, pts, src)
            row[f"{kk}_lights_pct"] = round(100 * f, 1)
        parks[park] = row
    res = dict(case=case, state=state, bed=bed, rim_mm=float(rim), hopper_z=(round(hbb.zmin, 1), round(hbb.zmax, 1)),
               hopper_name=hop.name, travel=tr, positions=N_POS, clashes=clashes, gaps=gap_rows[:12], parks=parks,
               build_s=round(t_build, 1), runtime_s=round(time.time() - t0, 1))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{case.replace(':', '_')}.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str)[:4000])


def report():
    rs = {c: json.loads((OUT / f"{c.replace(':', '_')}.json").read_text()) for c in CASES
          if (OUT / f"{c.replace(':', '_')}.json").exists()}
    md = ["# MK-08's walls at z 60 against z 35: the CAD checks (issue 492)", "",
          "Made by [`hopper_rim_checks.py`](../hopper_rim_checks.py): `cad/ft_model.py` built once per case, the "
          f"recoater group moved rigidly to {N_POS} positions over the stage's travel (exact booleans against every "
          "fixed part), the scanned beam's envelope and the camera's and lights' sight lines with the hopper at each "
          "park. All model (the CAD as drawn).", "",
          "| Case | Hopper z (mm, deck frame) | Clashes over the travel | Smallest gaps (mm, part) | Parks (x) | "
          "Beam: in it / nearest clearance (mm) | Camera sees, right / left park | Lights reach, right / left park |",
          "|---|---|---|---|---|---|---|---|"]
    for c, r in rs.items():
        g = "; ".join(f"{x['min_gap_mm']:.1f} {x['mover'].split(',')[0]} – {x['part'].split(',')[0]}"
                      for x in r["gaps"][:3])
        pk = r["parks"]
        rp, lp = pk["right park"], pk["left park"]
        beam = "; ".join(f"{p}: {sum(b['in_beam_mm3'] for b in pk[p]['beam']):.0f} mm³ / "
                         f"{min(b['clearance_mm'] for b in pk[p]['beam']):.1f}" for p in ("right park", "left park"))
        lk = [k for k in rp if k.endswith("_lights_pct")]
        lights = "; ".join(f"{k[:-11]} {rp[k]:.0f} / {lp[k]:.0f} %" for k in lk)
        md.append(f"| {c} | {r['hopper_z'][0]:.1f} to {r['hopper_z'][1]:.1f} | {len(r['clashes'])} | {g} | "
                  f"{rp['hx']:.1f} / {lp['hx']:.1f} | {beam} | {rp['camera_sees_pct']:.0f} / "
                  f"{lp['camera_sees_pct']:.0f} % | {lights} |")
    md += ["", "Clashes, if any:", ""]
    for c, r in rs.items():
        for x in r["clashes"][:12]:
            md.append(f"- {c}: at x {x['hx']}, {x['mover']} into {x['part']}, {x['volume_mm3']} mm³")
    (HERE / "out" / "hopper_rim_checks.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "report"
    if arg == "report":
        report()
    else:
        run(arg)
