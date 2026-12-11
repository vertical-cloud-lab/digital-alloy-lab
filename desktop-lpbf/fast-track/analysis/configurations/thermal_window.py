#!/usr/bin/env python
"""Window and cover-slide heating and thermal lens per laser power (configuration comparison, PR 294, 2026-12-11).

Re-uses the thermal-lens model in process/optics.py (imported, not edited): solve_disc (steady r-z conduction in a
fused-silica disc, rim at the mount temperature, faces losing 10 W/m2K), fit_defocus (Gaussian-weighted paraboloid
fit of the optical path over the beam) and focus_shift_mm (dz = h^2 D / (1 + h D), h the air-equivalent height of
the element above the focus). Two stacks:

  d50.8  Ø50.8 x 9.53 window + Ø50 x 1 cover slide: the Ø40 bed in the box (FT-0, FT-1 with the Ø40 or Ø25 bed) and
         in the cube (FT-1V). Heights from process/out/optics_v2.json (CAD v2).
  d100   Ø100 x 5 window + Ø101.6 x 1.0 cover slide: FT-1T3. Heights from process/optics_t3.py's stack_t3() on the
         CAD as checked out (falls back to process/out/ft1t3-optics.json if that import fails).

Two beams:
  parked    the beam held still on the element until it is steady: a bound (process/README.md 1.4), computed here for
            each laser power;
  scanning  the largest shift while a layer of the build scans: process/out/optics_v2.json (thermal_transient) and
            ft1t3-optics.json (scanned_lens), which were run at the build program's 255 W hatch power; scaled here
            with the absorbed share and with P / 255 (the models are linear in the absorbed power).

    python thermal_window.py        # writes analysis/out/configurations/thermal/window_lens.json and prints a table
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
OUT = FT / "analysis" / "out" / "configurations" / "thermal"
PROC = FT / "process"
sys.path.insert(0, str(PROC))
import optics as O  # noqa: E402

POWERS = (200.0, 255.0, 300.0, 400.0, 500.0)
D_BEAM = 5.0                      # mm, collimated 1/e2 beam into the scan head (process/optics.py)
ZR = O.z_rayleigh(D_BEAM)         # 3.88 mm
ABS_BULK = 20e-6                  # per cm, fused silica at 1070 nm (process/optics.py, after PR 266)
# absorbed share of the beam by case: (label, coating or soot absorption in all, where it is deposited)
WINDOW_CASES = (("clean, 200 ppm a face (plausible)", 2 * 200e-6, "bottom"),
                ("clean, 0.1 % a face (bound)", 2 * 1e-3, "bottom"))
SLIDE_CASES = (("clean, 200 ppm a face (plausible)", 2 * 200e-6, "bottom"),
               ("clean, 0.1 % a face (bound)", 2 * 1e-3, "bottom"),
               ("contaminated, 1 % at the lower face", 0.01, "bottom"),
               ("contaminated, 2 % at the lower face", 0.02, "bottom"))


def stacks():
    """Heights above the bed (mm) of each stack's slide and window, the radius each is held at, and where the heights
    come from."""
    v2 = json.loads((PROC / "out" / "optics_v2.json").read_text())
    t3j = json.loads((PROC / "out" / "ft1t3-optics.json").read_text())
    S = {}
    for key, cfgs in (("box", ["FT-0", "FT-1-d40"]), ("cube", ["FT-1V"])):
        st = v2["stacks"][key]
        S[f"d50.8-{key}"] = dict(configs=cfgs, slide=tuple(st["slide"]), window=tuple(st["window"]),
                                 R_window=22.0, R_slide=v2["cs_id"] / 2.0,
                                 window_name="window Ø50.8 x 9.53", slide_name="cover slide Ø50 x 1",
                                 source="process/out/optics_v2.json:stacks." + key)
    try:
        sys.path.append("/tmp/cfg-thermal/pydeps")
        import optics_t3 as OT
        st3, src = dict(OT.ST), "process/optics_t3.py:stack_t3() on cad/ft_model.py as checked out"
        r_slide = OT.P["win_t3"]["cs_id"] / 2.0
    except Exception as e:  # noqa: BLE001
        st3, src = t3j["stack"], f"process/out/ft1t3-optics.json:stack (optics_t3 import failed: {type(e).__name__})"
        r_slide = 46.0
    S["d100-t3"] = dict(configs=["FT-1T3"], slide=tuple(st3["slide"]), window=tuple(st3["window"]), R_window=50.0,
                        R_slide=r_slide, window_name="window Ø100 x 5", slide_name="cover slide Ø101.6 x 1.0", source=src,
                        committed_window=tuple(t3j["stack"]["window"]))
    return S, v2, t3j


def parked(st, element, a_face, where, P):
    """Steady lens of one element under a parked beam of P W: absorbed W, center temperature rise, focus shift."""
    a, b = st[element]
    t = (b - a) * 1e-3
    R = st["R_window" if element == "window" else "R_slide"] * 1e-3
    h = O.air_height(st, a)
    w = O.w_at(D_BEAM, h) * 1e-3
    a_bulk = ABS_BULK * t * 100.0
    r, opd_b, Tb = O.solve_disc(R, t, w, a_bulk * P, where="bulk", nr=300)
    r, opd_c, Tc = O.solve_disc(R, t, w, a_face * P, where=where, nr=300)
    Dp = O.fit_defocus(r, opd_b + opd_c, w)
    dz = float(O.focus_shift_mm(h, Dp))
    return dict(a_tot=a_bulk + a_face, P_abs_W=(a_bulk + a_face) * P, h_air_mm=h, w_mm=w * 1e3, dT_center_K=Tb + Tc,
                lens_power_per_m=float(Dp), focus_shift_mm=dz, x_zR=dz / ZR)


def scanning_refs(v2, t3j):
    """The repo's scanning runs, per unit of absorbed share at the build program's 255 W: the largest focus shift
    while layer 1 scans (mm) and the element's hottest point (K)."""
    ref = {}
    for r in v2["thermal_transient"]:
        ref.setdefault((f"d50.8-{r['state']}", r["element"]), dict(dz_per_a=r["max_dz_mm"] / r["a_tot"], T_per_a=r["T_max_K"] / r["a_tot"],
                                                                   source="process/out/optics_v2.json:thermal_transient"))
    sl = t3j["scanned_lens"]
    w, s = sl["window, bound: 0.1 % a face (est.)"], sl["slide, 1 % soot"]
    ref[("d100-t3", "window")] = dict(dz_per_a=w["transient_max_mm"] / w["a_tot"], T_per_a=w["T_max_K"] / w["a_tot"],
                                      source="process/out/ft1t3-optics.json:scanned_lens")
    ref[("d100-t3", "slide")] = dict(dz_per_a=s["transient_max_mm"] / s["a_tot"], T_per_a=s["T_max_K"] / s["a_tot"],
                                     source="process/out/ft1t3-optics.json:scanned_lens")
    return ref


def compute(powers=POWERS):
    S, v2, t3j = stacks()
    ref = scanning_refs(v2, t3j)
    rows = []
    for key, st in S.items():
        for element, cases in (("window", WINDOW_CASES), ("slide", SLIDE_CASES)):
            for label, a_face, where in cases:
                for P in powers:
                    pk = parked(st, element, a_face, where, P)
                    rf = ref[(key, element)]
                    f = P / 255.0
                    rows.append(dict(stack=key, configs=st["configs"], element=element, element_name=st[f"{element}_name"],
                                     case=label, laser_W=P, a_tot=pk["a_tot"], P_abs_W=pk["P_abs_W"], h_air_mm=pk["h_air_mm"],
                                     w_mm=pk["w_mm"], parked_dT_center_K=pk["dT_center_K"], parked_focus_shift_mm=pk["focus_shift_mm"],
                                     parked_x_zR=pk["x_zR"], scanning_max_focus_shift_mm=rf["dz_per_a"] * pk["a_tot"] * f,
                                     scanning_x_zR=rf["dz_per_a"] * pk["a_tot"] * f / ZR, scanning_T_max_K=rf["T_per_a"] * pk["a_tot"] * f,
                                     scanning_source=rf["source"]))
    # check against the repo: optics.py's own static case (20 ppm/cm bulk + 0.1 % in all, in the bulk) at 400 W
    chk = []
    saved = O.STACKS
    try:
        O.STACKS = {k_: dict(v, apertures=[]) for k_, v in v2["stacks"].items()}
        mine = O.thermal_lens(D_BEAM)
    finally:
        O.STACKS = saved
    for a_, b_ in zip(mine, v2["thermal_static"]):
        chk.append(dict(state=a_["state"], element=a_["element"], absorption=a_["absorption"],
                        focus_shift_mm_here=float(a_["focus_shift_mm"]), focus_shift_mm_repo=b_["focus_shift_mm"]))
    return dict(rows=rows, z_rayleigh_mm=ZR, beam_d_mm=D_BEAM, check_against_repo=chk,
                stacks={k: {a: b for a, b in v.items()} for k, v in S.items()},
                note="parked: computed here with process/optics.py's solve_disc; scanning: the repo's layer-1 runs at 255 W, scaled")


def main():
    res = compute()
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "window_lens.tmp"
    tmp.write_text(json.dumps(res, indent=1, default=float))
    os.replace(tmp, OUT / "window_lens.json")
    print(f"z_R {res['z_rayleigh_mm']:.2f} mm; stacks:")
    for k, v in res["stacks"].items():
        print(f"  {k}: slide {v['slide']}, window {v['window']} ({v['source']})")
    print("check against the repo (optics.py's static case at 400 W): max difference "
          f"{max(abs(c['focus_shift_mm_here'] - c['focus_shift_mm_repo']) for c in res['check_against_repo']):.4f} mm")
    print(f"{'stack':11s} {'element':7s} {'case':38s} " + " ".join(f"{p:>7.0f}W" for p in POWERS) + "   (parked dz mm | scanning max dz mm)")
    seen = {}
    for r in res["rows"]:
        seen.setdefault((r["stack"], r["element"], r["case"]), []).append(r)
    for (s, e, c), rr in seen.items():
        print(f"{s:11s} {e:7s} {c:38s} " + " ".join(f"{x['parked_focus_shift_mm']:8.2f}" for x in rr) + "  | "
              + " ".join(f"{x['scanning_max_focus_shift_mm']:7.3f}" for x in rr))


if __name__ == "__main__":
    main()
