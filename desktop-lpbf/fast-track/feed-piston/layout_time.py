#!/usr/bin/env python
"""Where a dose chamber fits on FT-1, how deep it must be, and what it does to the layer time (issue 422).

Geometry, along x from the plate's center (mm), from the CAD (cad/ft_model.py: T3, P) and ftctl (control/ftctl/
config.py: PARKS, Motion):

- The chamber sits on the -x side, where the hopper doses today: from the plate's edge outward, a land, then the
  chamber's front lip, the chamber, its back lip. The cord starts each stroke S_BACK behind the back lip (its front
  clear of the raised dose) and ends it 1.5 mm into today's overflow slot, as it does now.
- The cord no longer rides behind a hopper, so it can be clamped anywhere on the carriage: the stroke only has to fit
  the stage's travel. That sets the longest chamber, along x, each stage allows.
- Across the stroke (y) the chamber is a little narrower than the cord, so the cord's ends sweep past its side walls:
  T3 52 mm (plate 51, cord 57); Ø40 42 mm (plate 40, the Ø40 hopper's 46).

The dose factor DF is powder raised a layer over the layer's volume (t x plate area), both at the chamber's
packing: the piston rises delta = DF t A_plate / A_chamber. In the steady state a melted layer has shrunk, so each
new layer has to supply a layer's thickness of solid over the parts and phi_L of it over loose powder
(solid need = t (A_parts + phi_L (A_plate - A_parts))); the dose supplies DF t A_plate phi_chamber. Their ratio is
the margin the far edge and the scatter have to live on.

Layer time: PR 425's layer_time.py timed today's recoat part by part with ftctl's own trapezoid_time() and Motion.
The piston's layer is the same sequence with a longer stroke (the chamber and its land), no hopper dose, and the
piston's step (it can only rise once the cord is back behind the chamber, or the cord would push the dose off the
back). The per-build table reuses PR 425's builds, laser set and heat limits.

    python layout_time.py           # out/layout.md, out/layout.json, out/layer_time.md, out/layer_time.csv
"""
import csv
import importlib.util
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
sys.path.insert(0, str(FT / "control"))
from ftctl.config import Config  # noqa: E402
from ftctl.supervisor import trapezoid_time  # noqa: E402

spec = importlib.util.spec_from_file_location("lt425", FT / "two-sided-recoat" / "layer_time.py")
lt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lt)

CORD_R = 1.5
S_BACK = 1.5          # cord's lowest point behind the back lip at the start: its front clears a 0.25 mm dose
LAND = 4.0            # plate edge to the chamber's front lip (the T3 block has 12 mm there today, the hopper doses at 8)
WALL = 3.0            # chamber wall between the pocket and the block's end
T_LAYER = 0.030
PHI_CH = {"loose": 0.52, "tapped": 0.56}   # Kraner et al. 2020: apparent 1.40, tapped 1.50 g/cm3 of 2.68 (powder-deposit.md)
PHI_L = 0.50          # spread layer over loose powder, steady state (estimate; PR 266's budgets use 50 %)
RHO = 2.68            # g/cm3 AlSi10Mg

BEDS = {
    # plate half-length p (x), plate area, cord end (1.5 into the slot), chamber width (y), today's parks
    "t3": dict(label="T3 plate, 112 x 51", p=56.0, area=112.0 * 51.0 - 4 * (1 - math.pi / 4) * 4.9 ** 2,
               x_end=59.5, w_ch=52.0, parks=(-64.0, 76.5), cord_off=-17.0, block_x=68.0),
    "d40": dict(label="Ø40 bed", p=20.0, area=math.pi * 19.9 ** 2, x_end=23.5, w_ch=42.0, parks=(-31.1, 35.5),
                cord_off=-12.0, block_x=40.0),
}
STAGES = {"X-LSM150B (FT-1)": 152.4, "X-LSM100B (FT-1V)": 101.6, "X-LSM200B (option)": 203.2}
# builds: plate, layers of 30 um, part area (mm2) a layer: the T3's three 104 x 13 blanks (PR 339); the Ø40's first
# coupons, 3 x 10 mm and 2 x 5 mm cubes (process_model.BUILDS): 350 mm2 to 5 mm, 300 above
BUILDS = {
    "t3": dict(bed="t3", label="three tensile bars (11 mm, 366 layers)", layers=366, parts=3 * 104.0 * 13.0),
    "d40_10": dict(bed="d40", label="first coupons (10 mm, 333 layers)", layers=333, parts=(350 * 167 + 300 * 166) / 333),
    "d40_15": dict(bed="d40", label="a 15 mm build (500 layers, the bed piston's limit)", layers=500, parts=300.0),
}


def max_chamber(bed, travel):
    b = BEDS[bed]
    return travel - b["x_end"] - b["p"] - LAND - S_BACK


def chamber(bed, L_c, build, df, fill="loose"):
    b = BEDS[bed]
    bu = BUILDS[build]
    A_ch = L_c * b["w_ch"]
    v_layer = df * T_LAYER * b["area"]                          # mm3 at the chamber's packing
    v_build = v_layer * bu["layers"]
    delta = v_layer / A_ch
    need = T_LAYER * (bu["parts"] + PHI_L * (b["area"] - bu["parts"]))
    supply = v_layer * PHI_CH[fill]
    return dict(A_ch_mm2=A_ch, delta_mm=delta, v_build_cm3=v_build / 1e3, depth_mm=v_build / A_ch + 5.0,
                powder_g=v_build * PHI_CH[fill] * RHO / 1e3, solid_ratio=supply / need,
                df_min=need / (T_LAYER * b["area"] * PHI_CH[fill]), dose_g_layer=supply * RHO / 1e3,
                need_g_layer=need * RHO / 1e3)


def layout():
    rows = []
    for bed, b in BEDS.items():
        for st, travel in STAGES.items():
            if bed == "t3" and "100B" in st:
                continue
            Lmax = max_chamber(bed, travel)
            rows.append(dict(bed=bed, stage=st, travel=travel, L_max=Lmax))
    return rows


def recoat_piston(bed, L_c, delta_mm, motion=None):
    """The piston's recoat, part by part (s), on ftctl's Motion for the bed: stroke = today's + the chamber and land
    beyond today's dose point; no hopper dose; the dose piston's step after the cord is back (at the bed piston's
    5 mm/s and 200 mm/s2, plus its 0.10 s settle), overlapped with the plate step."""
    mo = motion or Config().for_state("FT-1", bed).motion
    b = BEDS[bed]
    x_start = -(b["p"] + LAND + L_c + S_BACK)
    d = b["x_end"] - x_start
    a = mo.recoater_accel
    step_bed = trapezoid_time(mo.layer_mm, mo.piston_step_speed, mo.piston_accel) + mo.settle_s
    step_dose = trapezoid_time(delta_mm, mo.piston_step_speed, mo.piston_accel) + mo.settle_s
    return dict(stroke_mm=d, ret=trapezoid_time(d, mo.return_speed, a), step=step_bed, dose=step_dose,
                spread=trapezoid_time(d, mo.spread_speed, a), host=lt.HOST_S)


def main():
    OUT.mkdir(exist_ok=True)
    lay = layout()
    res = dict(layout=lay, chambers=[], recoat=[], builds=[])
    # the concept chambers: T3 30 mm (fits the X-LSM150B), and 50 / 80 mm (X-LSM200B); Ø40 30 mm
    concepts = [("t3", 30.0), ("t3", 50.0), ("t3", 80.0), ("d40", 30.0)]
    for bed, L_c in concepts:
        for build in [k for k, v in BUILDS.items() if v["bed"] == bed]:
            for df in (1.5, 2.0, 2.5):
                for fill in ("loose", "tapped"):
                    c = chamber(bed, L_c, build, df, fill)
                    res["chambers"].append(dict(bed=bed, L_c=L_c, build=build, df=df, fill=fill, **c))
    # recoat per layer: today's (PR 425's recoat_parts) against the piston
    for bed, L_c in (("t3", 30.0), ("t3", 50.0), ("d40", 30.0)):
        today = lt.recoat_parts(bed)
        delta = chamber(bed, L_c, "t3" if bed == "t3" else "d40_10", 2.0)["delta_mm"]
        pis = recoat_piston(bed, L_c, delta)
        one_today = today["ret"] + today["step"] + today["dose"] + today["spread"] + today["host"]
        one_pis = pis["ret"] + max(pis["step"], pis["dose"]) + pis["spread"] + pis["host"]   # two axes: overlapped
        res["recoat"].append(dict(bed=bed, L_c=L_c, delta_mm=delta, today=today, piston=pis, recoat_today_s=one_today,
                                  recoat_piston_s=one_pis))
    # per build, with PR 425's scan list, laser set and heat limits
    for key, bdef in lt.BUILDS.items():
        if key == "d25":
            continue
        bed = bdef["bed"]
        rr = next(r for r in res["recoat"] if r["bed"] == bed and r["L_c"] == 30.0)
        th = lt.THERMAL["P10_W"][bdef["thermal"]]
        on_ref = bdef["E_J"] / lt.P_REF
        overhead = bdef["list_s"] - on_ref
        for alloy in ("AlSi10Mg", "316L"):
            ls = lt.laser_set(alloy)
            t_on = on_ref * lt.RATE_REF / ls["area_rate"]
            lst = t_on + overhead
            E = ls["P_W"] * t_on
            for heat, P10 in (("block at set point", th["setpoint"]), ("block 20 K low", th["minus20K"]),
                              ("block unheated", th["cold"])):
                for A in (0.30, 0.45, 0.60):
                    lim = A * E / P10
                    l_t = max(lst + rr["recoat_today_s"], lim)
                    l_p = max(lst + rr["recoat_piston_s"], lim)
                    n = bdef["layers"]
                    res["builds"].append(dict(build=key, alloy=alloy, heat=heat, A=A, layers=n, scan_s=lst,
                                              heat_limit_s=lim, layer_today_s=l_t, layer_piston_s=l_p,
                                              build_today_h=n * l_t / 3600, build_piston_h=n * l_p / 3600,
                                              delta_min=n * (l_p - l_t) / 60))
    (OUT / "layout.json").write_text(json.dumps(res, indent=1, default=float))
    with open(OUT / "layer_time.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res["builds"][0]))
        w.writeheader()
        w.writerows(res["builds"])
    write_md(res)
    return res


def write_md(res):
    L = ["# Dose chamber on FT-1: where it fits, how deep, and the layer time (issue 422)", "",
         "Written by `layout_time.py`. Lengths in mm along the stroke (x) unless stated.", "",
         "## Longest chamber each stage allows", "",
         f"Stroke = cord end (1.5 mm into the overflow slot) to {S_BACK} mm behind the chamber's back lip; land "
         f"{LAND} mm between the plate and the front lip; the cord re-clamped on the carriage as needed.", "",
         "| Bed | Stage | Travel | Longest chamber |", "|---|---|---:|---:|"]
    for r in res["layout"]:
        L.append(f"| {r['bed']} | {r['stage']} | {r['travel']:g} | {r['L_max']:.1f} |")
    L += ["", "## Chamber depth and dose for each build", "",
          "Depth = the build's dose volume over the chamber's area, plus 5 mm for the first fill's levelling. "
          "Solid ratio = what a dose supplies over what a steady-state layer takes (parts at full density, loose "
          f"powder at {PHI_L}). Chamber packing: loose {PHI_CH['loose']}, tapped {PHI_CH['tapped']} (Kraner 2020's "
          "apparent and tapped densities).", "",
          "| Bed | Chamber (x by y) | Build | DF | Fill | Step a layer (mm) | Depth (mm) | Powder (g) | g a layer, dosed / needed | Solid ratio | DF for ratio 1 |",
          "|---|---|---|---:|---|---:|---:|---:|---|---:|---:|"]
    for c in res["chambers"]:
        if c["fill"] == "tapped" and c["df"] != 2.0:
            continue
        L.append(f"| {c['bed']} | {c['L_c']:g} x {BEDS[c['bed']]['w_ch']:g} | {BUILDS[c['build']]['label']} | "
                 f"{c['df']:g} | {c['fill']} | {c['delta_mm']:.3f} | {c['depth_mm']:.0f} | {c['powder_g']:.0f} | "
                 f"{c['dose_g_layer']:.3f} / {c['need_g_layer']:.3f} | {c['solid_ratio']:.2f} | {c['df_min']:.2f} |")
    L += ["", "## Recoat a layer (s): today's hopper against the dose chamber", "",
          "| Bed | Chamber (mm) | Stroke today / piston (mm) | Return | Plate step | Dose: hopper / piston step | Spread | Host | Recoat today | Recoat piston |",
          "|---|---:|---|---:|---:|---|---:|---:|---:|---:|"]
    for r in res["recoat"]:
        t, p = r["today"], r["piston"]
        L.append(f"| {r['bed']} | {r['L_c']:g} | {t['stroke_mm']:.1f} / {p['stroke_mm']:.1f} | {t['ret']:.2f} / {p['ret']:.2f} | "
                 f"{t['step']:.2f} | {t['dose']:.2f} / {p['dose']:.2f} | {t['spread']:.2f} / {p['spread']:.2f} | "
                 f"{t['host']:.2f} | **{r['recoat_today_s']:.2f}** | **{r['recoat_piston_s']:.2f}** |")
    L += ["", "The plate step and the piston's step run together after the return (two axes; the piston may rise only "
          "once the cord is back behind the chamber), as ftctl steps the plate today and as mujoco/sequence.py plays "
          "it; each includes the 0.10 s settle.", "",
          "## Per build (h), PR 425's scan list, 300 W laser's set and heat limits", "",
          "| Build | Alloy | Plate heat | A | Layer today / piston (s) | Build today / piston (h) | Piston minus today (min) |",
          "|---|---|---|---:|---|---|---:|"]
    for b in res["builds"]:
        L.append(f"| {b['build']} | {b['alloy']} | {b['heat']} | {b['A']:.2f} | {b['layer_today_s']:.1f} / "
                 f"{b['layer_piston_s']:.1f} | {b['build_today_h']:.2f} / {b['build_piston_h']:.2f} | {b['delta_min']:+.1f} |")
    (OUT / "layout.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
