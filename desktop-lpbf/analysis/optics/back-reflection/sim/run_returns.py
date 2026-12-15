#!/usr/bin/env python3
"""Return into the fiber over the T3 scan field, for every surface, against plate tilt, height, the head's offset and
which galvo carries it (issue 451, second pass). Writes out/returns.json (the maps it draws go to
/tmp/returns_maps.npz for a look; figures.py draws the committed img/core_map.png from the same models).

Run: /path/to/python desktop-lpbf/analysis/optics/back-reflection/sim/run_returns.py [--quick]
(numpy, scipy, matplotlib; about 4 min, < 3 GB).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import beamline as B  # noqa: E402
import returns as RT  # noqa: E402
import surfaces as S  # noqa: E402

OUT = HERE.parent / "out"
IMG = HERE.parent / "img"
QUICK = "--quick" in sys.argv
t0 = time.time()
R = {"inputs": dict(P_laser_W=RT.P_LASER, T_lens_per_pass=RT.T_LENS, k_range=[0.58, 0.86], sources=B.SRC)}

KS = (0.58, 0.72, 0.86)
BASE = B.Config()                                   # as drawn: uncoated slide as bought
VCOAT = BASE.with_(slide_R=0.0025)                  # V-coated slide (ft1t3-optics.md §4.4)
xs, ys, XY = RT.plate_grid(2.0)
MB = RT.in_blanks(XY)
_, _, XYB = RT.plate_grid(1.0)
XYB = XYB[RT.in_blanks(XYB)]                        # the blanks at 1 mm

fam = RT.families(n_real=32, quick=QUICK)
print(f"surfaces built in {time.time() - t0:.0f} s", flush=True)
R["surfaces"] = {k: dict(name=s.name, R=s.R, note=s.note,
                         specular_share=None if s.diffuse else s.spec_share,
                         rms_slope_rad=None if s.diffuse else [float(v) for v in s.slopes]) for k, s in fam.items()}


def worst(cfg, s, pts=XYB, p99=False):
    w, geo = RT.core_watts(cfg, s, pts, p99=p99)
    i = int(np.argmax(w))
    return float(w[i]), [float(v) for v in pts[i]], float(np.mean(w))


# ---------------------------------------------------------------------------------------------------------------
# 1. Checks against the first study (polished plate, specular): the tracer's numbers next to return_model.py's
# ---------------------------------------------------------------------------------------------------------------
chk = []
for deg, fs in ((0.0, (342, 0, 0.1)), (0.25, (155, 179, 7.1)), (0.5, (14.6, 199, 129)), (1.0, (0.001, 0.24, 341))):
    o = B.specular_case(B.Config(k2=0.72, plate_tilt=(0.0, math.radians(deg))), (0.0, -30.0), n=60000)
    chk.append(dict(case=f"on the lens axis, plate tilted {deg} deg", tracer_core_W=o["core"], tracer_cladding_W=o["cladding"],
                    tracer_collimator_housing_W=o["port and collimator housing"], first_study=fs))
for k, r, fs in ((0.58, 13.0, 6.0), (0.58, 16.0, 1.7e-4)):
    o = B.specular_case(B.Config(k2=k), (0.0, -30.0 + r), n=60000)
    chk.append(dict(case=f"level plate {r:g} mm from the axis, k {k}: on the mirrors", tracer_W=o["on the Y mirror"],
                    first_study_W=fs, head_interior_W=o["head interior: missed the Y mirror"]))
R["checks"] = chk
print("checks done", flush=True)

# ---------------------------------------------------------------------------------------------------------------
# 2. Each surface: into the core at the axis, the blanks' nearest point and the worst blank point; where the rest goes
# ---------------------------------------------------------------------------------------------------------------
tab = []
for key, s in fam.items():
    for k in KS:
        for slide, cfg0 in (("uncoated", BASE), ("V-coated", VCOAT)):
            cfg = cfg0.with_(k2=k)
            w_ax, _ = RT.core_watts(cfg, s, np.array([[0.0, -30.0]]))
            w16, _ = RT.core_watts(cfg, s, np.array([[0.0, -14.0]]))
            wm, at, mean = worst(cfg, s)
            wp, atp, _ = worst(cfg, s, p99=True)
            tab.append(dict(surface=key, k=k, slide=slide, axis_W=float(w_ax[0]), nearest_W=float(w16[0]),
                            worst_blanks_W=wm, worst_at=at, worst_p99_W=wp, mean_blanks_W=mean))
R["core_by_surface"] = tab
print("core table done", flush=True)

# where the light goes at the blanks' nearest point and over the blanks (k 0.58 and 0.86, uncoated slide as bought)
bins = {}
near_pts = np.array([[0.0, -14.0], [0.0, -30.0]])
for key, s in fam.items():
    for k in (0.58, 0.86):
        cfg = BASE.with_(k2=k)
        b = RT.bins_watts(cfg, s, near_pts, n_rays=6000 if not QUICK else 1500)
        bins[f"{key} k {k}"] = {kk: [float(v) for v in vv] for kk, vv in b.items()}
R["bins_nearest_and_axis"] = bins
print("bins done", flush=True)

# full maps for the figure (k 0.72) and the head-interior / mirror maps for the polished plate
MAPS = {}
for key in ("polished", "milled_x", "ground_x", "blasted"):
    w, _ = RT.core_watts(BASE.with_(k2=0.72), fam[key], XY)
    MAPS[key] = w.reshape(len(ys), len(xs))
bp = RT.bins_watts(BASE.with_(k2=0.58), fam["polished"], XY, n_rays=300 if not QUICK else 100)
MAPS["polished_headY_k058"] = (bp["head_missY"] + bp["head_missX"]).reshape(len(ys), len(xs))
MAPS["polished_lens_k058"] = (bp["lens_inside"] + bp["lens_nose"]).reshape(len(ys), len(xs))
MAPS["polished_onY_k058"] = bp["on_Y"].reshape(len(ys), len(xs))
bp86 = RT.bins_watts(BASE.with_(k2=0.86), fam["polished"], XY, n_rays=300 if not QUICK else 100)
MAPS["polished_headY_k086"] = (bp86["head_missY"] + bp86["head_missX"]).reshape(len(ys), len(xs))
MAPS["polished_lens_k086"] = (bp86["lens_inside"] + bp86["lens_nose"]).reshape(len(ys), len(xs))
R["polished_return_destination_over_blanks"] = {
    f"k {k}": {nm: dict(max_W=float(v[MB].max()), mean_W=float(v[MB].mean()))
               for nm, v in (("head interior (missed the mirrors)", b_["head_missY"] + b_["head_missX"]),
                             ("lens interior and barrel", b_["lens_inside"] + b_["lens_nose"]),
                             ("on the Y mirror", b_["on_Y"]), ("beam tube and collar", b_["tube"]),
                             ("stack parts", b_["stack"]))}
    for k, b_ in ((0.58, bp), (0.86, bp86))}
print("maps done", flush=True)

# ---------------------------------------------------------------------------------------------------------------
# 3. Design variables: head offset, galvo, plate tilt (ladder), leveling, head tilt, plate height
# ---------------------------------------------------------------------------------------------------------------
offs = np.arange(0.0, 60.1, 2.5)
off_rows = []
for key in ("polished", "milled_x", "milled_y", "ground_x", "blasted", "powder"):
    for galvo in ("y", "x"):
        for k in (0.58, 0.86):
            vals = []
            for o in offs:
                # the axis o mm in front of the T3 plate's front edge... expressed as the axis-to-plate-centre distance
                cfg = BASE.with_(k2=k, axis=(0.0, 8.5 - (25.5 + o)), offset_galvo=galvo)
                vals.append(worst(cfg, fam[key])[0])
            off_rows.append(dict(surface=key, galvo=galvo, k=k, gap_mm=offs.tolist(), worst_W=vals))
R["offset_scan"] = dict(note="gap = distance from the lens axis to the T3 plate's front edge (as drawn: 13 mm; the blanks "
                             "start 3 mm further back); worst W into the core over the blanks", rows=off_rows)
print("offset scan done", flush=True)

# tilted ladder plates (the whole plate tilted; each point taken at focus), polished and milled, four lean directions
tilt_rows = []
for key in ("polished", "milled_x", "blasted"):
    for k in KS:
        for deg in (0.1, 0.5, 1.0, 3.0, 5.0, 10.0, 15.0):
            for lean, vec in (("toward the axis (-y)", (0.0, -1.0)), ("away from the axis (+y)", (0.0, 1.0)),
                              ("along +x", (1.0, 0.0)), ("along -x", (-1.0, 0.0))):
                t = math.radians(deg)
                cfg = BASE.with_(k2=k, plate_tilt=(t * vec[0], t * vec[1]))
                wm, at, _ = worst(cfg, fam[key], XY)
                tilt_rows.append(dict(surface=key, k=k, tilt_deg=deg, lean=lean, worst_W=wm, at=at))
R["tilted_plate"] = tilt_rows
print("tilt scan done", flush=True)

# head tilt (fallback, +-3 deg about x) and plate height (defocus) for the polished and milled plates
head_rows = []
for key in ("polished", "milled_x", "blasted"):
    for k in KS:
        for deg in (-3.0, -1.0, 0.0, 1.0, 3.0):
            cfg = BASE.with_(k2=k, head_tilt=(0.0, math.radians(deg)))
            wm, at, _ = worst(cfg, fam[key])
            head_rows.append(dict(surface=key, k=k, head_tilt_deg=deg, worst_W=wm, at=at))
R["head_tilt"] = dict(note="+: the chief ray pushed outward (the return moves further from the input axis)", rows=head_rows)

z_rows = []
for key, mk in (("polished", lambda g, r: S.gaussian_surface(g, 0.02, 5.0, 5.0, r)),
                ("milled_x", lambda g, r: S.tool_marks(g, 150.0, 800.0, 0.0, r.uniform(0, 150), 0.1, r, 3.0))):
    for z in (-2.0, -1.0, 1.0, 2.0):
        sz = RT.Surface(key, fam[key].R, mk, 1 if key == "polished" else (4 if QUICK else 16), z_um=z * 1e3)
        for k in (0.58, 0.86):
            cfg = BASE.with_(k2=k, plate_z=z)
            w_ax, _ = RT.core_watts(cfg, sz, np.array([[0.0, -30.0]]))
            wm, at, _ = worst(cfg, sz)
            z_rows.append(dict(surface=key, z_mm=z, k=k, axis_W=float(w_ax[0]), worst_blanks_W=wm, at=at))
R["plate_height"] = z_rows
print("head tilt and height done", flush=True)

OUT.mkdir(exist_ok=True)
(OUT / "returns.json").write_text(json.dumps(R, indent=1, default=float) + "\n")
np.savez_compressed("/tmp/returns_maps.npz", xs=xs, ys=ys, **MAPS)
print(f"done in {time.time() - t0:.0f} s")
