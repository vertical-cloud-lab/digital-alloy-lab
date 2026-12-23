"""Process-trial plan for copper DED on Mines' and Utah's machines (issue 513).

    python custom-ded/trials/plan.py        # about 1-2 minutes on one core

Runs the PR 471 melt-pool model (../sim/meltpool/analytic.py and materials.py, imported unchanged) at each laser
machine's spot size, travel speed and layer height, then writes:

  out/model_thresholds.csv   fusion, over-melt and keyhole powers per machine x alloy x preheat x speed x feed, for a
                             plate (thick substrate) and a one-bead wall; plus the CuDED-1 reference geometry
  matrix.csv                 every planned test: single tracks, one-bead walls, the 60 x 10 x 30 mm walls, density
                             cubes, the X2 two-feeder Cu-Ni gradient, the X2 feeder run-down, CMT ERCuNiAl beads and
                             walls, and TIG pure-Cu beads and walls
  powder_budget.csv          powder (laser) or wire (arc) per test block at 30, 50 and 70 % catchment
  lots.csv                   each lot's need against what is on hand or to be bought
  out/plan_summary.md        the tables quoted in README.md

Machine numbers come from machines.csv (each with a source, a proxy or the label estimate). The model's limits are
in ../sim/meltpool/README.md; the most important is that absorptance is uncertain by about a factor of 2 at IR,
which is what the trial measures. Powder bookkeeping follows ../lab-fit/feedstock_use.py (same densities,
catchment levels, purge and heel estimates).
"""
from __future__ import annotations

import csv
import math
import os
import sys
from collections import OrderedDict, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sim", "meltpool"))
import analytic as an  # noqa: E402  (PR 471 model, unchanged)
from materials import ALLOYS  # noqa: E402

OUT = os.path.join(HERE, "out")

# ---------------------------------------------------------------------------------------------------------------
# Constants and their sources
# ---------------------------------------------------------------------------------------------------------------
CE_LEVELS = (0.30, 0.50, 0.70)  # powder catchment levels, as in ../lab-fit/feedstock_use.py
CE_NOMINAL = 0.50  # "catches about half of the powder fed" (Mines X2, ONR YIP Facilities attachment @b553306)
# Published IR walls ran at about 44-76 % of the model's liquid-pool fusion power (../sim/meltpool/README.md,
# validation V2 and V3). This is the band the trial is designed to resolve.
BAND = (0.44, 0.76)
PURGE_MIN = 2.0  # min of feed stabilization per feed change (estimate, as in feedstock_use.py)
HEEL_G = 30.0  # g left in a small hopper, returned to the jar (estimate, as in feedstock_use.py)
X2_FILL_G = 2000.0  # g of each powder to fill an X2 hopper (ONR YIP Facilities attachment @b553306)
RUNIN_MM = 5.0  # mm of run-in and run-out per track (estimate)
POSITION_S = 10.0  # s to move to the next track (estimate)
PLATE_CHANGE_MIN = {"X2": 25.0, "MX": 15.0}  # min to swap a plate and purge (estimate; X2 chamber to < 100 ppm)
FINE_STEP_W = {"X2": 20.0, "MX": 10.0}  # fine-ladder step (estimate: about 2 % of the threshold)
DWELL_S_PER_LAYER = 15.0  # s of interlayer dwell for small laser walls and cubes (estimate)

# Deposit densities (g/cm3), as in ../lab-fit/feedstock_use.csv: NAB C95800 7.64 (Concast); CuNi 8.94 (Aviva);
# Cu 8.96 (materials.py). The lab's lot is C63000 (7.58 g/cm3, https://www.concast.com/c63000.php), within 1 %.
RHO = {"NAB": 7.64, "CuNi90": 8.94, "CuNi70": 8.94, "Cu": 8.96, "ERCuNiAl": 7.58}

# Feedstocks. "status" says whether the lab has it, must buy it, or must make it.
FEEDSTOCKS = OrderedDict([
    ("NAB", dict(label="lab C63000 NAB powder (lot k7m2q9 and later runs)", model="NAB", kind="powder")),
    ("CuNi", dict(label="bought gas-atomized CuNi powder: 90/10 (C70600) if a maker supplies it, else 70/30 (C71500)",
                  model="CuNi90", kind="powder")),
    ("Cu", dict(label="bought gas-atomized pure Cu powder (gradient end only)", model="Cu", kind="powder")),
    ("C71500", dict(label="bought gas-atomized CuNi 70/30 powder (gradient end; Continuum stocks a 45-106 um cut)",
                    model="CuNi70", kind="powder")),
    ("ERCuNiAl", dict(label="ERCuNiAl wire, 1.2 mm (AWS A5.7, C63280)", model=None, kind="wire")),
    ("Cu9999", dict(label="99.99 % Cu wire, 1.0 mm (Williams 2019 used 99.99 % electrical wire; specify oxygen-free C10100)", model=None, kind="wire")),
])

# Laser machines: geometry for the model. sigma = 1/e^2 diameter / 4. Bead width w: the X2 is taken as its spot
# (as the PR 471 model does for its 1 mm spot); the MX-Lab's 0.4 mm spot lays a bead of about 0.5 mm (estimate).
# Feed is set per speed to hold the layer height (h_levels, at 50 % catchment), so speed and layer height are
# separate factors. X2 layers 0.4 and 0.7 mm (estimate, about a third and a half of the bead); MX-Lab 0.12 and
# 0.20 mm (its datasheet layer is 0.15 +- 0.05 mm). P_min is the lowest power used (estimate). The X2 track ladder
# starts at 500 W because the model puts the cold-plate band at 0.85-1.5 kW for its 1.2 mm spot; its one-bead walls
# go lower. wall_feed: X2 5 g/min (backed out of Mines' session figure, machines.csv); MX-Lab at a 0.15 mm layer.
MACHINES = OrderedDict([
    ("X2", dict(label="Mines FormAlloy X2", P_max=1000.0, P_min=100.0, spot=1.2e-3, w=1.2e-3,
                speeds=(5.0, 10.0, 15.0), h_levels=(0.4e-3, 0.7e-3), ladder=tuple(range(500, 1001, 100)),
                track_mm=30.0, wall_feed=5.0, cube_mm=12.0, wall_mm=(60.0, 10.0, 30.0))),
    ("MX", dict(label="Utah InssTek MX-Lab", P_max=500.0, P_min=50.0, spot=0.4e-3, w=0.5e-3,
                speeds=(5.0, 10.0, 15.0), h_levels=(0.12e-3, 0.20e-3), ladder=tuple(range(150, 501, 50)),
                track_mm=20.0, wall_feed=None, cube_mm=8.0, wall_mm=(30.0, 5.0, 10.0))),
])
# CuDED-1 reference geometry (the PR 471 model's own: 1 mm spot, 1 mm bead, 0.5 mm layer) for the transfer check.
REF = dict(label="CuDED-1 reference (PR 471 model geometry)", spot=1.0e-3, w=1.0e-3, h=0.5e-3)
T0S_C = (25, 200, 400)


def feed_for(h, v_mm_s, w, rho_g_cm3, ce=CE_NOMINAL):
    """Feed (g/min) that lays a parabolic bead of height h (m) and width w (m) at speed v and catchment ce."""
    area_mm2 = 2.0 / 3.0 * w * 1e3 * h * 1e3
    return area_mm2 * v_mm_s * rho_g_cm3 / 1000.0 * 60.0 / ce


def layer_h(feed_g_min, v_mm_s, w, rho_g_cm3, ce=CE_NOMINAL):
    """Layer height (m) of a parabolic bead (area 2/3 w h) from feed, speed and catchment."""
    dep_mm3_s = ce * feed_g_min / 60.0 / rho_g_cm3 * 1000.0  # g/s -> mm3/s (1 g/cm3 = 1 mg/mm3)
    area_mm2 = dep_mm3_s / v_mm_s
    return area_mm2 / (2.0 / 3.0 * w * 1e3) * 1e-3


# ---------------------------------------------------------------------------------------------------------------
# Model at machine geometry (same criteria as ../sim/meltpool/windows.py)
# ---------------------------------------------------------------------------------------------------------------
_PROF = {}


def profiles(akey, sigma, T0, v_mm, w):
    key = (akey, sigma, T0, v_mm, w)
    if key not in _PROF:
        a = ALLOYS[akey]
        v = v_mm * 1e-3
        k, alpha, rc = a.k_avg(T0), a.alpha_avg(T0), a.rho * a.c_avg(T0)
        dmax = max(3e-3, 12 * sigma)
        pe = an.profiles("et3d", v, sigma, k, alpha, rc, dmax)
        pw = an.profiles("wall2d", v, sigma, k, alpha, rc, dmax, t_wall=w)
        _PROF[key] = (pe, pw)
    return _PROF[key]


def thresholds(akey, sigma, w, h, T0_C, v_mm):
    """Delivered powers (W) for the fusion, over-melt and keyhole criteria of windows.py, at IR (1070 nm)."""
    a = ALLOYS[akey]
    T0 = T0_C + 273.15
    pe, pw = profiles(akey, sigma, T0, v_mm, w)
    dT = a.Tl - T0
    v = v_mm * 1e-3
    P_powder = a.rho * (2.0 / 3.0) * w * h * v * a.melt_enthalpy(T0)
    fus_p = max(an.power_for(pe, "g_depth", 0.5 * h, dT), an.power_for(pe, "g_width", 0.5 * w, dT))
    over_p = min(an.power_for(pe, "g_depth", 3 * h, dT), an.power_for(pe, "g_width", 1.25 * w, dT))
    fus_w = an.power_for(pw, "g_depth", 0.5 * h, dT)
    over_w = an.power_for(pw, "g_depth", 4 * h, dT)
    h_s = a.rho * a.c_avg(298.15) * a.Tl
    r_b = 2 * sigma
    kh = (np.pi * a.Tb / a.Tl) * np.pi * h_s * np.sqrt(a.alpha_avg(T0) * v * r_b**3)
    (s_pol, s_ox), (lo, base, hi) = a.A["IR1070"]
    out = dict(P_powder_W=P_powder)
    for geo, fus, over in (("plate", fus_p, over_p), ("wall", fus_w, over_w)):
        out[f"P_fusion_{geo}"] = (fus + P_powder) / base
        out[f"P_fusion_{geo}_powderA"] = (fus + P_powder) / hi
        out[f"P_fusion_{geo}_lowA"] = (fus + P_powder) / lo
        out[f"P_overmelt_{geo}"] = (over + P_powder) / base
        out[f"P_band_lo_{geo}"] = BAND[0] * out[f"P_fusion_{geo}"]
        out[f"P_band_hi_{geo}"] = BAND[1] * out[f"P_fusion_{geo}"]
    out["P_keyhole"] = (kh + P_powder) / base
    out["A_pool_base"], out["A_pool_powder"] = base, hi
    return out


def call(P, th, geo):
    """What the model expects at delivered power P (W) for a plate or one-bead wall."""
    lo, hi = th[f"P_band_lo_{geo}"], th[f"P_band_hi_{geo}"]
    if P >= min(th[f"P_overmelt_{geo}"], th["P_keyhole"]):
        return "over-melt at base coupling"
    if P >= th[f"P_fusion_{geo}"]:
        return "fused at base coupling"
    if P >= hi:
        return "above the published-IR band"
    if P >= lo:
        return "in the published-IR band"
    return "below the band (expect no fusion)"


def round_to(x, step):
    return step * round(x / step)


# ---------------------------------------------------------------------------------------------------------------
# Matrix
# ---------------------------------------------------------------------------------------------------------------
ROWS = []


def add(**kw):
    base = OrderedDict(test_id="", site="", machine="", block="", feedstock="", specimen="", n=1, power_W="",
                       current_A="", speed_mm_s="", feed_g_min="", wire_feed_m_min="", preheat_C=25, tilt_deg=0,
                       atmosphere="", layer_h_mm="", geometry_mm="", model_P_fusion_W="", model_band_W="",
                       model_call="", length_mm="", deposit_g="", fed_g_ce50="", beam_min="", machine_min="", plan="base",
                       conditional="",
                       measure="", feeds_decision="", basis="")
    base.update(kw)
    ROWS.append(base)


MEAS = {
    "track": "top photo (continuity, balling); one cross-section cut across the plate: width, height, depth, dilution",
    "thin wall": "mass gain over powder fed (catchment); width and layer height; one cross-section",
    "wall": "Archimedes density; polished section (porosity by image analysis); HV traverse; eddy-current %IACS; "
            "O and N by inert-gas fusion (one per feedstock); chemistry (ICP-MS or XRF)",
    "cube": "Archimedes density; polished section; HV; eddy-current %IACS on a machined face",
    "gradient": "EDS line scan every 0.5 mm along the build; HV traverse; %IACS per step; catchment",
    "rundown": "feed rate every 2 min while the hopper empties; mass left when the rate drops by 10 %",
    "bead": "top photo; cross-section: width, height, penetration; spatter",
}


def laser_blocks(mkey, fkey, thr_rows):
    m = MACHINES[mkey]
    fs = FEEDSTOCKS[fkey]
    akey = fs["model"]
    rho = RHO[akey]
    sigma, w = m["spot"] / 4.0, m["w"]
    site = "Mines" if mkey == "X2" else "Utah"
    tid = f"{mkey}-{fkey}"
    v_mid = m["speeds"][1]
    h_lo = m["h_levels"][0]
    f_lo = feed_for(h_lo, v_mid, w, rho)
    wall_feed = m["wall_feed"] or feed_for(0.15e-3, v_mid, w, rho)
    # --- single tracks: ladder x speed x layer height at 25 C; ladder x speed at the low layer on a 400 C plate
    for T0 in (25, 400):
        hs = m["h_levels"] if T0 == 25 else (h_lo,)
        for v in m["speeds"]:
            for h in hs:
                f = feed_for(h, v, w, rho)
                th = thresholds(akey, sigma, w, h, T0, v)
                thr_rows.append(dict(machine=mkey, alloy=akey, T0_C=T0, v_mm_s=v, feed_g_min=round(f, 2),
                                     h_mm=h * 1e3, **th))
                for P in m["ladder"]:
                    t_s = (m["track_mm"] + 2 * RUNIN_MM) / v
                    fed = f * t_s / 60.0
                    add(test_id=f"{tid}-T{'H' if T0 == 400 else ''}", site=site, machine=mkey,
                        block="single tracks, 400 C plate" if T0 == 400 else "single tracks",
                        feedstock=fkey, specimen="single track on a same-alloy plate", power_W=P, speed_mm_s=v,
                        feed_g_min=f"{f:.2f}", preheat_C=T0, atmosphere="machine chamber",
                        layer_h_mm=f"{h * 1e3:.2f}", geometry_mm=f"{m['track_mm']:.0f} long",
                        model_P_fusion_W=f"{th['P_fusion_plate']:.0f}",
                        model_band_W=f"{th['P_band_lo_plate']:.0f}-{th['P_band_hi_plate']:.0f}",
                        model_call=call(P, th, "plate"), length_mm=m["track_mm"],
                        deposit_g=f"{CE_NOMINAL * fed:.2f}", fed_g_ce50=f"{fed:.2f}",
                        beam_min=f"{t_s / 60:.3f}", machine_min=f"{(t_s + POSITION_S) / 60:.3f}",
                        conditional="needs a 400 C plate heater (ask)" if T0 == 400 else "",
                        plan="option" if T0 == 400 else "base", measure=MEAS["track"],
                        feeds_decision="laser power; preheat" if T0 == 400 else "laser power (absorptance)",
                        basis="ladder spans the published-IR band where the machine reaches it; feed set to hold "
                              "the layer height across speeds")
    # --- fine ladder, set on the day: five tracks across the bracket the coarse ladder found (mid speed, low layer)
    th = thresholds(akey, sigma, w, h_lo, 25, v_mid)
    fstep = FINE_STEP_W[mkey]
    center = min(m["P_max"] - 2 * fstep, max(m["P_min"] + 2 * fstep,
                 round_to(0.5 * (th["P_band_lo_plate"] + th["P_band_hi_plate"]), fstep)))
    for k in (-2, -1, 0, 1, 2):
        P = center + k * fstep
        t_s = (m["track_mm"] + 2 * RUNIN_MM) / v_mid
        fed = f_lo * t_s / 60.0
        add(test_id=f"{tid}-TF", site=site, machine=mkey, block="single tracks, fine ladder", feedstock=fkey,
            specimen="single track on a same-alloy plate",
            power_W=f"{P:.0f} (placeholder: the coarse threshold {k:+d} x {fstep:.0f} W, set on the day)",
            speed_mm_s=v_mid, feed_g_min=f"{f_lo:.2f}", preheat_C=25, atmosphere="machine chamber",
            layer_h_mm=f"{h_lo * 1e3:.2f}", geometry_mm=f"{m['track_mm']:.0f} long",
            model_P_fusion_W=f"{th['P_fusion_plate']:.0f}",
            model_band_W=f"{th['P_band_lo_plate']:.0f}-{th['P_band_hi_plate']:.0f}",
            model_call=call(P, th, "plate"), length_mm=m["track_mm"], deposit_g=f"{CE_NOMINAL * fed:.2f}",
            fed_g_ce50=f"{fed:.2f}", beam_min=f"{t_s / 60:.3f}", machine_min=f"{(t_s + POSITION_S) / 60:.3f}",
            plan="base", measure=MEAS["track"],
            feeds_decision="laser power (absorptance to a few percent; which side of the 1 kW cutoff)",
            basis="run after reading the coarse tracks under a stereo microscope. If nothing fused at the "
                  "machine's maximum, run it on the 400 C plate if there is one, else skip it")
    # --- head tilt: 3 and 6 degrees (head axis if the machine has one, else wedge plates machined at BYU)
    h = h_lo
    th = thresholds(akey, sigma, w, h, 25, v_mid)
    step = m["ladder"][1] - m["ladder"][0]
    rungs = [P for P in m["ladder"] if P >= th["P_band_lo_plate"]]
    tilt_powers = (rungs if len(rungs) >= 3 else list(m["ladder"]))[-3:] if mkey == "X2" else \
        sorted({min(m["P_max"], round_to(0.5 * (th["P_band_lo_plate"] + th["P_band_hi_plate"]) * s_, step))
                for s_ in (0.8, 1.0, 1.25)})
    for tilt in (3, 6):
        for P in tilt_powers:
            t_s = (m["track_mm"] + 2 * RUNIN_MM) / v_mid
            fed = f_lo * t_s / 60.0
            add(test_id=f"{tid}-TT", site=site, machine=mkey, block="single tracks, tilted", feedstock=fkey,
                specimen="single track, tilted head or wedge plate", power_W=P, speed_mm_s=v_mid,
                feed_g_min=f"{f_lo:.2f}",
                tilt_deg=tilt, atmosphere="machine chamber", layer_h_mm=f"{h * 1e3:.2f}",
                geometry_mm=f"{m['track_mm']:.0f} long", model_P_fusion_W=f"{th['P_fusion_plate']:.0f}",
                model_band_W=f"{th['P_band_lo_plate']:.0f}-{th['P_band_hi_plate']:.0f}",
                model_call=call(P, th, "plate"), length_mm=m["track_mm"], deposit_g=f"{CE_NOMINAL * fed:.2f}",
                fed_g_ce50=f"{fed:.2f}", beam_min=f"{t_s / 60:.3f}", machine_min=f"{(t_s + POSITION_S) / 60:.3f}",
                plan="base", measure=MEAS["track"] + "; bead symmetry",
                feeds_decision="head tilt (back reflection)",
                basis="compare with the 0 degree tracks at the same power, speed and feed")
    # --- one-bead walls: 4 powers across the wall band at mid speed, low feed
    n_layers = 20 if mkey == "X2" else 40
    wall_len = m["track_mm"]
    pw_pts = []
    for s in (0.40, 0.55, 0.75, 1.0):
        P = min(m["P_max"], max(m["P_min"], round_to(s * th["P_fusion_wall"], step / 2)))
        if P not in pw_pts:
            pw_pts.append(P)
    for P in pw_pts:
        H = n_layers * h
        dep = wall_len * w * 1e3 * H * 1e3 * rho / 1000.0  # g (rectangular stack)
        fed = dep / CE_NOMINAL
        add(test_id=f"{tid}-TW", site=site, machine=mkey, block="one-bead walls", feedstock=fkey,
            specimen=f"one-bead wall, {n_layers} layers", power_W=P, speed_mm_s=v_mid, feed_g_min=f"{f_lo:.2f}",
            atmosphere="machine chamber", layer_h_mm=f"{h * 1e3:.2f}",
            geometry_mm=f"{wall_len:.0f} x {w * 1e3:.1f} x {H * 1e3:.1f}",
            model_P_fusion_W=f"{th['P_fusion_wall']:.0f}",
            model_band_W=f"{th['P_band_lo_wall']:.0f}-{th['P_band_hi_wall']:.0f}", model_call=call(P, th, "wall"),
            length_mm=wall_len, deposit_g=f"{dep:.2f}", fed_g_ce50=f"{fed:.2f}",
            beam_min=f"{fed / f_lo:.1f}", machine_min=f"{fed / f_lo + n_layers * DWELL_S_PER_LAYER / 60:.1f}",
            plan="base", measure=MEAS["thin wall"],
            feeds_decision="laser power (the 0.4-0.7 kW wall claim)",
            basis="powers at 0.40, 0.55, 0.75 and 1.0 x the model's base wall power")
    # --- the 60 x 10 x 30 mm wall (X2) or the reduced wall (MX), and cubes
    L, W, Hh = m["wall_mm"]
    p_rule = min(m["P_max"], round_to(BAND[1] * th["P_fusion_plate"], step))
    walls = [("chamber", "machine chamber", "")]
    if mkey == "X2" and fkey == "CuNi":
        walls.append(("local", "local shielding only (chamber not purged)",
                      "if Mines allows a build with the chamber unpurged (ask)"))
    for tag, atm, cond in walls:
        vol = L * W * Hh / 1000.0
        dep = vol * rho
        fed = dep / CE_NOMINAL
        ff = wall_feed
        hw = layer_h(ff, v_mid, w, rho)
        n_lay = Hh / (hw * 1e3)
        add(test_id=f"{tid}-W{'L' if tag == 'local' else ''}", site=site, machine=mkey,
            block="wall, local shielding" if tag == "local" else "wall", feedstock=fkey,
            specimen=f"{L:.0f} x {W:.0f} x {Hh:.0f} mm wall" + (" (reduced; the full wall is optional)" if mkey == "MX" else ""),
            power_W=f"{p_rule:.0f} (set on the day: 1.3 x the measured plate threshold, at most {m['P_max']:.0f})",
            speed_mm_s=v_mid, feed_g_min=f"{ff:.2f}", atmosphere=atm, layer_h_mm=f"{hw * 1e3:.2f}",
            geometry_mm=f"{L:.0f} x {W:.0f} x {Hh:.0f}", model_P_fusion_W=f"{th['P_fusion_plate']:.0f}",
            model_band_W=f"{th['P_band_lo_plate']:.0f}-{th['P_band_hi_plate']:.0f}",
            model_call=call(p_rule, th, "plate"), length_mm=L, deposit_g=f"{dep:.1f}", fed_g_ce50=f"{fed:.1f}",
            beam_min=f"{fed / ff:.0f}", machine_min=f"{fed / ff + n_lay * DWELL_S_PER_LAYER / 60:.0f}",
            conditional=cond, plan="option" if cond else "base", measure=MEAS["wall"],
            feeds_decision="local shielding against the chamber" if tag == "local" else "laser power; density",
            basis="plate physics: a 10 mm wide wall is many overlapping tracks, so each pool sees a thick substrate")
    if mkey == "MX":
        L2, W2, H2 = 60.0, 10.0, 30.0
        vol = L2 * W2 * H2 / 1000.0
        dep = vol * rho
        fed = dep / CE_NOMINAL
        add(test_id=f"{tid}-WF", site=site, machine=mkey, block="wall, full size (optional)", feedstock=fkey,
            specimen="60 x 10 x 30 mm wall", power_W=f"{p_rule:.0f} (set on the day)", speed_mm_s=v_mid,
            feed_g_min=f"{wall_feed:.2f}", atmosphere="machine chamber",
            layer_h_mm=f"{layer_h(wall_feed, v_mid, w, rho) * 1e3:.2f}",
            geometry_mm="60 x 10 x 30", model_P_fusion_W=f"{th['P_fusion_plate']:.0f}",
            model_band_W=f"{th['P_band_lo_plate']:.0f}-{th['P_band_hi_plate']:.0f}",
            model_call=call(p_rule, th, "plate"), length_mm=L2, deposit_g=f"{dep:.1f}", fed_g_ce50=f"{fed:.1f}",
            beam_min=f"{fed / wall_feed:.0f}", machine_min=f"{vol / 1.5 * 60:.0f}", plan="option",
            conditional="only with an unattended or overnight run at 1.5 cm3/h (MX-Lab datasheet), and if powder is left",
            measure=MEAS["wall"], feeds_decision="laser power; density",
            basis="MX-Lab build rate 1.5 cm3/h (datasheet) makes this an all-night build")
    c = m["cube_mm"]
    # energy per gram of powder fed is the variable; at the machine's maximum power the feed drops instead
    hi_P = 1.15 * p_rule
    hi = (hi_P, wall_feed) if hi_P <= m["P_max"] else (m["P_max"], wall_feed * m["P_max"] / hi_P)
    cube_specs = [("at the wall power", p_rule, wall_feed), ("0.85 x the wall's energy per gram", 0.85 * p_rule, wall_feed),
                  ("1.15 x the wall's energy per gram" + (" (feed cut, power at the maximum)" if hi_P > m["P_max"] else ""),
                   hi[0], hi[1]),
                  ("6 degree tilt at the wall power", p_rule, wall_feed)]
    if mkey == "MX":
        cube_specs = cube_specs[:3]
    for label, P, ff in cube_specs:
        vol = c**3 / 1000.0
        dep = vol * rho
        fed = dep / CE_NOMINAL
        hc = layer_h(ff, v_mid, w, rho) * 1e3
        add(test_id=f"{tid}-C", site=site, machine=mkey, block="density cubes", feedstock=fkey,
            specimen=f"{c:.0f} mm cube ({label})", power_W=f"{P:.0f}", speed_mm_s=v_mid,
            feed_g_min=f"{ff:.2f}", tilt_deg=6 if "tilt" in label else 0, atmosphere="machine chamber",
            layer_h_mm=f"{hc:.2f}",
            geometry_mm=f"{c:.0f} x {c:.0f} x {c:.0f}", model_P_fusion_W=f"{th['P_fusion_plate']:.0f}",
            model_band_W=f"{th['P_band_lo_plate']:.0f}-{th['P_band_hi_plate']:.0f}",
            model_call=call(P, th, "plate"), length_mm=c, deposit_g=f"{dep:.1f}", fed_g_ce50=f"{fed:.1f}",
            beam_min=f"{fed / ff:.0f}",
            machine_min=f"{fed / ff + c / hc * DWELL_S_PER_LAYER / 60:.0f}",
            plan="base", measure=MEAS["cube"],
            feeds_decision="laser power; density; head tilt" if "tilt" in label else "laser power; density",
            basis="12 mm cubes as in ../lab-fit/feedstock_use.csv (machined to 10 mm); 8 mm at Utah for build time. "
                  "Cold-plate call; heat builds up in a cube, so it is the conservative case")
    return th


def cuni_blend(ni_wt):
    """A Cu-Ni alloy between pure Cu, CuNi 90/10 and CuNi 70/30 for the model (estimate), registered in ALLOYS.

    Solidus, liquidus, latent heat, density, c(T) and absorptance are interpolated linearly in wt% Ni between
    materials.py's Cu (0), CuNi90 (10) and CuNi70 (30). Conductivity uses the Wiedemann-Franz law with a
    Nordheim residual resistivity, rho = rho_Cu(T) + A y (1 - y) (y = Ni atomic fraction), A = 173 uOhm cm, the
    mean of the values that reproduce C70600 (181) and C71500 (166) at 20 C from their %IACS (materials.py),
    plus the 10 W/m K lattice term materials.py uses for CuNi. rho_Cu(T) = L0 T / k_Cu(T)."""
    from materials import Alloy, L0, _T_a
    key = f"CuNi_{ni_wt:g}"
    if key in ALLOYS:
        return key
    cu, n90, n70 = ALLOYS["Cu"], ALLOYS["CuNi90"], ALLOYS["CuNi70"]
    if ni_wt <= 10:
        a, b, t = cu, n90, ni_wt / 10.0
    else:
        a, b, t = n90, n70, (ni_wt - 10) / 20.0

    def lin(x0, x1):
        return (1 - t) * x0 + t * x1
    y = (ni_wt / 58.69) / (ni_wt / 58.69 + (100 - ni_wt) / 63.55)
    d_rho = 173e-8 * y * (1 - y)  # Ohm m
    T = _T_a
    rho_cu = L0 * T / np.interp(T, *cu.kT)
    k = L0 * T / (rho_cu + d_rho) + (10.0 if ni_wt > 0 else 0.0)
    Tc = np.linspace(293, 1550, 30)
    c = lin(np.interp(Tc, *a.cT), np.interp(Tc, *b.cT))
    A = {}
    for src in a.A:
        (sp0, so0), (l0, b0, h0) = a.A[src]
        (sp1, so1), (l1, b1, h1) = b.A[src]
        A[src] = ((lin(sp0, sp1), lin(so0, so1)), (lin(l0, l1), lin(b0, b1), lin(h0, h1)))
    ALLOYS[key] = Alloy(name=f"Cu-{ni_wt:g}Ni blend (estimate)", key=key, Ts=lin(a.Ts, b.Ts), Tl=lin(a.Tl, b.Tl),
                        Tb=2835.0, rho=lin(a.rho, b.rho), L=lin(a.L, b.L), kT=(T, k), k_liq=lin(a.k_liq, b.k_liq),
                        cT=(Tc, c), c_liq=lin(a.c_liq, b.c_liq), A=A)
    return key


def gradient_block(thr_rows):
    """X2 two-feeder Cu-Ni gradient: one-bead graded wall from 100 % C71500 at the bottom to 100 % Cu at the top.

    The model is run at every step with cuni_blend() (estimate between the end members) to show where 1 kW stops
    reaching the published-IR band on a cold wall. The real wall warms as it grows, which helps the Cu-rich top."""
    m = MACHINES["X2"]
    w, sigma = m["w"], m["spot"] / 4.0
    v = 5.0
    h = m["h_levels"][0]
    ni_steps = (30, 25, 20, 15, 10, 7.5, 5, 2.5, 0)
    step_mm = 4.0
    out = []
    for ni in ni_steps:
        x70 = ni / 30.0
        akey = {30: "CuNi70", 10: "CuNi90", 0: "Cu"}.get(ni) or cuni_blend(ni)
        rho = ALLOYS[akey].rho / 1000.0
        f = feed_for(h, v, w, rho)
        th = thresholds(akey, sigma, w, h, 25, v)
        thr_rows.append(dict(machine="X2 gradient", alloy=akey, T0_C=25, v_mm_s=v, feed_g_min=round(f, 2),
                             h_mm=h * 1e3, **th))
        dep = 60.0 * w * 1e3 * step_mm * rho / 1000.0
        fed = dep / CE_NOMINAL
        n_lay = step_mm / (h * 1e3)
        P_plan = min(m["P_max"], round_to(BAND[1] * th["P_fusion_wall"], 50))
        reach = "1 kW reaches the band" if th["P_band_lo_wall"] <= m["P_max"] else "1 kW is below the band"
        out.append((ni, th, P_plan))
        add(test_id="X2-G1", site="Mines", machine="X2", block="two-feeder Cu-Ni gradient", feedstock="Cu + C71500",
            specimen=f"step {ni:g} wt% Ni ({x70 * 100:.0f} % C71500 by mass)",
            power_W=f"{P_plan:.0f} (top of the band; on the day 1.3 x the measured threshold, at most 1000)",
            speed_mm_s=v, feed_g_min=f"{f:.2f} total ({f * x70:.2f} C71500 + {f * (1 - x70):.2f} Cu)",
            atmosphere="machine chamber", layer_h_mm=f"{h * 1e3:.2f}",
            geometry_mm=f"60 x {w * 1e3:.1f} x {step_mm:.0f}", model_P_fusion_W=f"{th['P_fusion_wall']:.0f}",
            model_band_W=f"{th['P_band_lo_wall']:.0f}-{th['P_band_hi_wall']:.0f}",
            model_call=f"{call(min(m['P_max'], P_plan), th, 'wall')}; {reach}", length_mm=60.0,
            deposit_g=f"{dep:.2f}", fed_g_ce50=f"{fed:.2f}", beam_min=f"{fed / f:.1f}",
            machine_min=f"{fed / f + n_lay * DWELL_S_PER_LAYER / 60 + PURGE_MIN:.1f}", plan="base",
            measure=MEAS["gradient"], feeds_decision="feeder count (in-head blending); laser power vs Ni content",
            basis="Cu at the top so the hardest steps land on a warm wall; the 10 wt% Ni step is CuNi 90/10 made in "
                  "the head; intermediate steps use cuni_blend() (estimate)")
    return out


def rundown_block():
    add(test_id="X2-FR", site="Mines", machine="X2", block="feeder run-down", feedstock="CuNi",
        specimen="feed into a catch can (beam off) until the rate falls", feed_g_min=3.0,
        atmosphere="machine chamber", conditional="at the end of the CuNi day, on the powder left in the hopper",
        measure=MEAS["rundown"], feeds_decision="feeder count; small-lot feeder (CuDED-1 decision 5)",
        basis="ONR YIP: about 2 kg to fill an X2 hopper; CuDED-1 is designed for 0.5 kg lots", deposit_g="0",
        fed_g_ce50="0", beam_min="0", machine_min="30", plan="base")


def cmt_blocks():
    """ERCuNiAl on the Mines Fronius CMT cobot. Starting point: Kim et al. 2020 (Fronius CMT, 1.2 mm ERCuNiAl,
    WFS 7 m/min, 163-165 A, 5 mm/s, Ar 15 L/min, CTWD 15 mm; ../survey/cu-ded-record.csv W21)."""
    wire_area_mm2 = math.pi * 0.6**2
    rho = RHO["ERCuNiAl"]
    for wfs in (5.0, 7.0, 9.0):
        for v in (5.0, 7.5, 10.0):
            t_s = 100.0 / v
            wire_g = wfs * 1000 / 60 * t_s * wire_area_mm2 * rho / 1000
            add(test_id="CMT-NAB-B", site="Mines", machine="CMT", block="beads on plate", feedstock="ERCuNiAl",
                specimen="100 mm bead on a C63000 or NAB plate", speed_mm_s=v, wire_feed_m_min=wfs,
                atmosphere="Ar 15 L/min at the torch", geometry_mm="100 long", length_mm=100.0,
                deposit_g=f"{wire_g:.1f}", fed_g_ce50=f"{wire_g:.1f}", beam_min=f"{t_s / 60:.2f}",
                machine_min=f"{t_s / 60 + 3:.1f}", plan="base",
                measure=MEAS["bead"], feeds_decision="arc baseline for NAB walls",
                basis="3 x 3 around Kim et al. 2020 (WFS 7 m/min, 5 mm/s), doi:10.3390/met10091164")
    for ang in (-10, 10):
        t_s = 100.0 / 5.0
        wire_g = 7.0 * 1000 / 60 * t_s * wire_area_mm2 * rho / 1000
        add(test_id="CMT-NAB-BA", site="Mines", machine="CMT", block="beads, torch angle", feedstock="ERCuNiAl",
            specimen=f"100 mm bead, torch {'push' if ang < 0 else 'drag'} {abs(ang)} degrees", speed_mm_s=5.0,
            wire_feed_m_min=7.0, tilt_deg=ang, atmosphere="Ar 15 L/min at the torch", geometry_mm="100 long",
            length_mm=100.0, deposit_g=f"{wire_g:.1f}", fed_g_ce50=f"{wire_g:.1f}", beam_min=f"{t_s / 60:.2f}",
            machine_min=f"{t_s / 60 + 3:.1f}", plan="base",
            measure=MEAS["bead"], feeds_decision="head tilt (arc analog; bead shape only)",
            basis="the arc route's version of head tilt")
    for ip in (150, 300):
        vol = 100 * 12 * 35 / 1000.0  # built 100 mm long, machined to 60 x 10 x 30
        wire_g = vol * rho * 1.05
        add(test_id="CMT-NAB-W", site="Mines", machine="CMT", block="wall", feedstock="ERCuNiAl",
            specimen=f"60 x 10 x 30 mm wall, built 100 x 12 x 35 mm, interpass {ip} C", speed_mm_s=5.0,
            wire_feed_m_min=7.0, preheat_C=ip, atmosphere="Ar 15 L/min at the torch",
            geometry_mm="100 x 12 x 35 built", length_mm=100.0, deposit_g=f"{vol * rho:.0f}",
            fed_g_ce50=f"{wire_g:.0f}", beam_min=f"{wire_g / (7000 * wire_area_mm2 * rho / 1000):.1f}",
            machine_min="45" if ip == 150 else "30", plan="base",
            measure=MEAS["wall"] + "; two 10 mm cubes cut from the middle",
            feeds_decision="preheat (interpass); density baseline",
            basis="interpass 150 C (Maleta 2024, doi:10.3390/ma17010050) and 300 C (Wang 2021 tested 100-300 C, "
                  "doi:10.3389/fmats.2021.739542); arc start and stop ends cut off")


def tig_blocks():
    """99.99 % Cu wire by TIG, after Williams et al., RAPDASA 2019 (Table 4: 125-150 A DCEN, 2 mm/s,
    WFS/TS 10-12, 1 mm wire, electrode-work distance 4.5 mm, enclosure < 600-800 ppm O2, mild steel 12 mm)."""
    wire_area = math.pi * 0.5**2
    rho = 8.96
    for I in (125, 140, 150):
        t_s = 100 / 2.0
        wfs = 22.0  # mm/s (WFS/TS = 11)
        wire_g = wfs * t_s * wire_area * rho / 1000
        add(test_id="TIG-Cu-B", site="Mines or BYU", machine="TIG", block="beads in the tent", feedstock="Cu9999",
            specimen="100 mm bead on mild steel, in the argon tent", current_A=I, speed_mm_s=2.0,
            wire_feed_m_min=f"{wfs * 60 / 1000:.2f}", atmosphere="argon tent < 800 ppm O2",
            geometry_mm="100 long", length_mm=100.0, deposit_g=f"{wire_g:.1f}", fed_g_ce50=f"{wire_g:.1f}",
            beam_min=f"{t_s / 60:.1f}", machine_min=f"{t_s / 60 + 3:.1f}", plan="base",
            conditional="needs a TIG torch and cold-wire feeder on the cobot (ask), "
            "or a TIG set at BYU", measure=MEAS["bead"], feeds_decision="pure-Cu route (decision 4)",
            basis="Williams 2019 Table 4")
    specs = [("W1", "argon tent < 800 ppm O2", "mild steel 12 mm", 25, "60 x 8 x 50 (built 100 long)", 100 * 8 * 50),
             ("W2", "local torch shield only, Ar 15 L/min", "mild steel 12 mm", 25, "60 x 8 x 50 (built 100 long)",
              100 * 8 * 50),
             ("W3", "argon tent < 800 ppm O2", "Cu plate (C11000) 12 mm, preheated", 300,
              "60 x 10 x 30 (built 100 long)", 100 * 10 * 30)]
    for tag, atm, sub, T0, geo, vol_mm3 in specs:
        dep = vol_mm3 / 1000 * rho
        add(test_id=f"TIG-Cu-{tag}", site="Mines or BYU", machine="TIG",
            block="wall, local shielding" if "local" in atm else "wall", feedstock="Cu9999",
            specimen=f"wall on {sub}", current_A=150, speed_mm_s=2.0, wire_feed_m_min="1.32", preheat_C=T0,
            atmosphere=atm, geometry_mm=geo, length_mm=100.0, deposit_g=f"{dep:.0f}",
            fed_g_ce50=f"{dep * 1.05:.0f}", beam_min=f"{dep * 1.05 / (22.0 * wire_area * rho * 60 / 1000):.0f}",
            machine_min="90" if tag != "W3" else "70", plan="base",
            conditional="needs the tent (the lab brings it) and a TIG cold-wire setup (ask)",
            measure="%IACS with a 13 mm eddy-current probe at 15, 30 and 45 mm above the base (Williams measured "
                    "102 % at 45 mm); four-wire resistivity on a 2 x 2 x 50 mm bar; O by inert-gas fusion; section",
            feeds_decision="local shielding against the chamber (pure Cu); pure-Cu route",
            basis="W1 repeats Williams' 102 % IACS wall; W2 repeats their local-shield case; W3 tests a Cu plate "
                  "with preheat, as CuDED-1 would use")


# ---------------------------------------------------------------------------------------------------------------
# Powder and wire bookkeeping
# ---------------------------------------------------------------------------------------------------------------
def psd_fraction(lo, hi, d=(45.8, 103.7, 208.5), upper=250.0):
    """Split-lognormal mass fraction of the lab's C63000 powder in [lo, hi] um, as a share of the < upper powder
    (same model as ../lab-fit/feedstock_use.py, SEM PSD of lot k7m2q9)."""
    z90 = 1.2815515655446004
    d10, d50, d90 = d
    s_lo, s_hi = math.log(d50 / d10) / z90, math.log(d90 / d50) / z90

    def cdf(x):
        z = math.log(x / d50)
        return 0.5 * (1 + math.erf(z / (s_lo if z < 0 else s_hi) / math.sqrt(2)))
    return (cdf(hi) - cdf(lo)) / cdf(upper)


def budget():
    """Powder or wire per (site, machine, feedstock, block, plan) at each catchment, with feed-change purges.

    Tracks: powder fed = feed rate x time, whatever the catchment. Walls, cubes, gradient: deposit / catchment.
    Purges: PURGE_MIN at each distinct feed setting (tracks on two plates per feedstock: 25 C and tilted or 400 C)."""
    blocks = OrderedDict()
    for r in ROWS:
        if r["block"] == "feeder run-down":
            continue
        wire = r["machine"] in ("CMT", "TIG")
        key = (r["site"], r["machine"], r["feedstock"], r["block"], r["plan"])
        b = blocks.setdefault(key, dict(n=0, dep=0.0, fed=defaultdict(float), feeds=set(), wire=wire))
        b["n"] += 1
        dep = float(r["deposit_g"] or 0)
        b["dep"] += dep
        if wire:
            for ce in CE_LEVELS:
                b["fed"][ce] += float(r["fed_g_ce50"] or 0)
            continue
        f = str(r["feed_g_min"]).split()
        b["feeds"].add(float(f[0]) if f else 0.0)
        for ce in CE_LEVELS:
            b["fed"][ce] += float(r["fed_g_ce50"]) if r["block"].startswith("single tracks") else dep / ce
    out = []
    for (site, mach, fkey, block, plan), b in blocks.items():
        purge = 0.0 if b["wire"] else PURGE_MIN * sum(b["feeds"])
        row = OrderedDict(site=site, machine=mach, feedstock=fkey, block=block, plan=plan, n_specimens=b["n"],
                          deposit_g=round(b["dep"], 1), purge_g=round(purge, 1))
        for ce in CE_LEVELS:
            row[f"used_g_ce{int(ce * 100)}"] = round(b["fed"][ce] + purge, 1)
        row["unit"] = "g of wire" if b["wire"] else "g of powder"
        out.append(row)
    return out


ATOMIZER_RUN_G = 0.6316 * 1079.886  # g of 45-150 um powder per run at the Oct 27 yield (feedstock_use.csv)


def lots(budget_rows):
    """(1) Each site's need per feedstock against its lot: Utah works from 0.5 kg; an X2 hopper needs about 2 kg on
    hand. (2) Each feedstock's total need against what the lab holds, and what to buy or atomize."""
    need = OrderedDict()
    for r in budget_rows:
        fks = ["Cu", "C71500"] if r["feedstock"] == "Cu + C71500" else [r["feedstock"]]
        for fk in fks:
            k = (r["site"], r["machine"], fk)
            d = need.setdefault(k, {p: {ce: 0.0 for ce in CE_LEVELS} for p in ("base", "option")})
            share = 0.5 if r["feedstock"] == "Cu + C71500" else 1.0  # the graded wall is about half each
            for ce in CE_LEVELS:
                d[r["plan"]][ce] += share * r[f"used_g_ce{int(ce * 100)}"]
    site_rows = []
    for (site, mach, fk), d in need.items():
        wire = mach in ("CMT", "TIG")
        for scope in ("base", "with options"):
            used = {ce: d["base"][ce] + (d["option"][ce] if scope == "with options" else 0.0) for ce in CE_LEVELS}
            if wire:
                on_hand = {ce: used[ce] * 1.25 for ce in CE_LEVELS}  # 25 % spare for threading and test runs
                lot, basis = float("nan"), "wire: used plus 25 % for threading and test runs (estimate)"
            elif mach == "MX":
                on_hand = {ce: used[ce] + HEEL_G for ce in CE_LEVELS}
                lot, basis = 500.0, "the 0.5 kg Utah lot (ONR YIP Facilities; issue 219)"
            else:
                on_hand = {ce: max(X2_FILL_G, used[ce] + HEEL_G) for ce in CE_LEVELS}
                lot, basis = X2_FILL_G, "about 2 kg on hand to fill an X2 hopper (ONR YIP Facilities)"
            r = OrderedDict(site=site, machine=mach, feedstock=fk, scope=scope)
            for ce in CE_LEVELS:
                r[f"used_g_ce{int(ce * 100)}"] = round(used[ce])
            for ce in CE_LEVELS:
                r[f"on_hand_g_ce{int(ce * 100)}"] = round(on_hand[ce])
            r["lot_g"] = lot
            r["fits_lot_ce50"] = "" if wire else ("yes" if on_hand[0.5] <= lot + 1e-6 else "no")
            r["fits_lot_ce30"] = "" if wire else ("yes" if on_hand[0.3] <= lot + 1e-6 else "no")
            r["basis"] = basis
            site_rows.append(r)
    # totals per feedstock (base plan, 50 % catchment; on-hand amounts, since hopper fills come back to the jar)
    stock = dict(NAB=psd_fraction(45, 150) * 1015.036)
    stock_basis = dict(NAB="model: 1,015 g of pooled < 250 um Oct 27-28 powder (provenance of lot k7m2q9) x the "
                           "45-150 um share of the SEM size distribution")
    totals = []
    for fk in FEEDSTOCKS:
        rows = [r for r in site_rows if r["feedstock"] == fk]
        if not rows:
            continue
        for scope in ("base", "with options"):
            sel = [r for r in rows if r["scope"] == scope]
            tot = {ce: sum(r[f"on_hand_g_ce{int(ce * 100)}"] for r in sel) for ce in CE_LEVELS}
            have = stock.get(fk, 0.0)
            short = max(0.0, tot[0.5] - have)
            if fk == "NAB":
                action = (f"atomize {math.ceil(short / ATOMIZER_RUN_G)} more runs of about 1.08 kg "
                          f"({ATOMIZER_RUN_G:.0f} g of 45-150 um powder each at the Oct 27 yield), "
                          f"or none if the X2 can run from a small charge (summary section 8)") if short else "none"
            elif fk == "ERCuNiAl":
                action = ("buy one spool: the smallest 1.2 mm ERCuNiAl spool found is 30 lb (13.6 kg) "
                          "(Zoro listing, search snippet, not verified), or use Mines' stock (question M8)")
            elif fk == "Cu9999":
                kg = math.ceil(tot[0.5] / 1000.0)
                length_m = kg * 1000.0 / (RHO["Cu"] * math.pi * 0.05**2) / 100.0  # 1.0 mm wire, g / (g/cm3 x cm2)
                action = f"buy {kg} kg of 1.0 mm oxygen-free C10100 wire (about {length_m:.0f} m, model)"
            else:
                action = f"buy {math.ceil(tot[0.5] / 500.0) * 0.5:.1f} kg" if FEEDSTOCKS[fk]["kind"] == "powder" \
                    else f"buy {math.ceil(tot[0.5] / 1000.0):.0f} kg"
            totals.append(OrderedDict(feedstock=fk, label=FEEDSTOCKS[fk]["label"], scope=scope,
                                      on_hand_need_g_ce30=round(tot[0.3]), on_hand_need_g_ce50=round(tot[0.5]),
                                      on_hand_need_g_ce70=round(tot[0.7]), lab_has_g=round(have),
                                      shortfall_g_ce50=round(short), action=action,
                                      basis=stock_basis.get(fk, "bought for the trial")))
    return site_rows, totals, stock


# ---------------------------------------------------------------------------------------------------------------
def write_csv(path, rows):
    with open(path, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in r.items()})


def block_times():
    """Machine minutes per block: beam or arc time plus positioning and dwell (rows), one plate change and purge per
    block, and a purge at each feed setting (laser); 20 min setup per arc block, 30 min more to purge the TIG tent
    (all estimates)."""
    agg = OrderedDict()
    for r in ROWS:
        k = (r["site"], r["machine"], r["feedstock"], r["block"], r["plan"])
        a = agg.setdefault(k, dict(n=0, beam=0.0, mach=0.0, feeds=set()))
        a["n"] += 1
        a["beam"] += float(r["beam_min"] or 0)
        a["mach"] += float(r["machine_min"] or 0)
        f = str(r["feed_g_min"]).split()
        if f:
            a["feeds"].add(f[0])
    out = []
    for (site, mach, fk, block, plan), a in agg.items():
        if mach in ("X2", "MX") and block == "single tracks, fine ladder":
            over = 10.0  # the coarse-track plate goes back in at the same feed setting (estimate)
        elif mach in ("X2", "MX"):
            over = PLATE_CHANGE_MIN[mach] + PURGE_MIN * len(a["feeds"])
        else:
            over = 20.0 + (30.0 if mach == "TIG" and "tent" in block + str(a) else 0.0)
        out.append(OrderedDict(site=site, machine=mach, feedstock=fk, block=block, plan=plan, n=a["n"],
                               beam_min=round(a["beam"], 1), machine_min=round(a["mach"] + over, 0)))
    return out


# ---------------------------------------------------------------------------------------------------------------
# Decision thresholds: the effective absorptance at which CuDED-1 makes pads or walls with a 1 or 1.5 kW laser,
# and the threshold the X2 and the MX would show at that absorptance
# ---------------------------------------------------------------------------------------------------------------
DELIVERED_W = {"1 kW": 900.0, "1.5 kW": 1350.0}  # at the work after about 10 % optics loss (estimate)
MARGIN = 1.3  # process power over the fusion threshold, the same rule as the walls (estimate)


def decision_thresholds():
    rows = []
    for akey in ("NAB", "CuNi90"):
        for v in (5.0, 10.0):
            for geo, T0 in (("plate", 25), ("plate", 400), ("wall", 25)):
                ref = thresholds(akey, REF["spot"] / 4, REF["w"], REF["h"], T0, v)
                x2 = thresholds(akey, MACHINES["X2"]["spot"] / 4, MACHINES["X2"]["w"], MACHINES["X2"]["h_levels"][0], T0, v)
                mx = thresholds(akey, MACHINES["MX"]["spot"] / 4, MACHINES["MX"]["w"], MACHINES["MX"]["h_levels"][0], T0, v)
                A0 = ref["A_pool_base"]
                band_eta = (A0 / BAND[1], A0 / BAND[0])
                for laser, Pd in DELIVERED_W.items():
                    eta = MARGIN * ref[f"P_fusion_{geo}"] * A0 / Pd
                    where = ("below the band" if eta < band_eta[0] else
                             "above the band" if eta > band_eta[1] else
                             f"{(eta - band_eta[0]) / (band_eta[1] - band_eta[0]) * 100:.0f} % up the band")
                    rows.append(OrderedDict(
                        alloy=akey, v_mm_s=v, case=f"{geo}, {T0} C", laser=laser,
                        cuded1_fusion_base_W=round(ref[f"P_fusion_{geo}"]),
                        eta_needed=round(eta, 3), published_band_eta=f"{band_eta[0]:.3f}-{band_eta[1]:.3f}",
                        eta_vs_band=where,
                        x2_threshold_at_or_below_W=round(x2[f"P_fusion_{geo}"] * A0 / eta),
                        mx_threshold_at_or_below_W=round(mx[f"P_fusion_{geo}"] * A0 / eta)))
    return rows


# ---------------------------------------------------------------------------------------------------------------
# Substrates and fixtures (layouts and sizes are estimates; tracks at 3-4 bead widths of pitch)
# ---------------------------------------------------------------------------------------------------------------
PLATE_RHO = {"NAB plate (C63000, or the nearest stocked Al bronze)": 7.58, "CuNi 90/10 plate (C70600)": 8.94,
             "mild steel plate (A36)": 7.85, "Cu plate (C10100)": 8.94, "aluminum (6061) wedge stock": 2.70}
SUBSTRATES = [
    # site, machine, material, thickness mm, (L, W) mm, count, purpose, plan
    ("Mines", "X2", "NAB plate (C63000, or the nearest stocked Al bronze)", 12, (100, 100), 1, "NAB tracks and fine ladder: two rows of 40 mm tracks at 4 mm pitch", "base"),
    ("Mines", "X2", "NAB plate (C63000, or the nearest stocked Al bronze)", 12, (100, 50), 3, "NAB one-bead walls; the 60 x 10 x 30 mm wall; four cubes", "base"),
    ("Mines", "X2", "NAB plate (C63000, or the nearest stocked Al bronze)", 12, (50, 50), 2, "NAB tilted tracks, on the 3 and 6 degree wedges", "base"),
    ("Mines", "X2", "NAB plate (C63000, or the nearest stocked Al bronze)", 12, (100, 50), 1, "NAB tracks on the 400 C heater", "option"),
    ("Mines", "X2", "CuNi 90/10 plate (C70600)", 12, (100, 100), 1, "CuNi tracks and fine ladder", "base"),
    ("Mines", "X2", "CuNi 90/10 plate (C70600)", 12, (100, 50), 4, "CuNi one-bead walls; wall; cubes; the Cu-Ni gradient", "base"),
    ("Mines", "X2", "CuNi 90/10 plate (C70600)", 12, (50, 50), 2, "CuNi tilted tracks", "base"),
    ("Mines", "X2", "CuNi 90/10 plate (C70600)", 12, (100, 50), 2, "CuNi tracks on the 400 C heater; the local-shielding wall", "option"),
    ("Utah", "MX", "NAB plate (C63000, or the nearest stocked Al bronze)", 10, (75, 75), 1, "NAB tracks and fine ladder: two rows of 30 mm tracks at 2 mm pitch", "base"),
    ("Utah", "MX", "NAB plate (C63000, or the nearest stocked Al bronze)", 10, (75, 50), 1, "NAB one-bead walls, the reduced wall and three cubes", "base"),
    ("Utah", "MX", "NAB plate (C63000, or the nearest stocked Al bronze)", 10, (30, 30), 2, "NAB tilted tracks", "base"),
    ("Utah", "MX", "NAB plate (C63000, or the nearest stocked Al bronze)", 10, (100, 50), 1, "the full 60 x 10 x 30 mm NAB wall", "option"),
    ("Utah", "MX", "NAB plate (C63000, or the nearest stocked Al bronze)", 10, (50, 50), 1, "NAB tracks on a 400 C heater", "option"),
    ("Utah", "MX", "CuNi 90/10 plate (C70600)", 10, (75, 75), 1, "CuNi tracks and fine ladder", "base"),
    ("Utah", "MX", "CuNi 90/10 plate (C70600)", 10, (75, 50), 1, "CuNi one-bead walls, the reduced wall and three cubes", "base"),
    ("Utah", "MX", "CuNi 90/10 plate (C70600)", 10, (30, 30), 2, "CuNi tilted tracks", "base"),
    ("Utah", "MX", "CuNi 90/10 plate (C70600)", 10, (100, 50), 1, "the full CuNi wall", "option"),
    ("Utah", "MX", "CuNi 90/10 plate (C70600)", 10, (50, 50), 1, "CuNi tracks on a 400 C heater", "option"),
    ("Mines", "CMT", "mild steel plate (A36)", 12, (300, 150), 1, "eleven ERCuNiAl beads, 100 mm long at 25 mm pitch", "base"),
    ("Mines", "CMT", "mild steel plate (A36)", 12, (200, 100), 2, "the two ERCuNiAl walls", "base"),
    ("Mines or BYU", "TIG", "mild steel plate (A36)", 12, (210, 50), 3, "Cu beads; walls W1 and W2 (Williams 2019 used 210 x 50 x 12 mm mild steel)", "base"),
    ("Mines or BYU", "TIG", "Cu plate (C10100)", 12, (150, 50), 1, "wall W3 on Cu, preheated to 300 C", "base"),
    ("BYU", "fixtures", "aluminum (6061) wedge stock", 25, (60, 60), 2, "3 and 6 degree wedges for the X2's 50 mm coupons", "base"),
    ("BYU", "fixtures", "aluminum (6061) wedge stock", 15, (40, 40), 2, "3 and 6 degree wedges for the MX's 30 mm coupons", "base"),
]


def substrates():
    out = []
    for site, mach, mat, t, (a, b), n, purpose, plan in SUBSTRATES:
        area = a * b * n / 1e6
        out.append(OrderedDict(site=site, machine=mach, material=mat, thickness_mm=t, size_mm=f"{a} x {b}", count=n,
                               purpose=purpose, plan=plan, area_m2=round(area, 4),
                               mass_kg=round(area * t / 1000 * PLATE_RHO[mat] * 1000, 2),
                               basis="estimate (layout in plan.py)"))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    thr_rows = []
    # CuDED-1 reference: the PR 471 geometry, to check that this script reproduces process_windows.csv
    for akey in ("NAB", "CuNi90"):
        for v in (5.0, 10.0):
            th = thresholds(akey, REF["spot"] / 4, REF["w"], REF["h"], 25, v)
            thr_rows.append(dict(machine="CuDED-1 ref", alloy=akey, T0_C=25, v_mm_s=v, feed_g_min="", h_mm=0.5, **th))
    for mkey in MACHINES:
        for fkey in ("NAB", "CuNi"):
            laser_blocks(mkey, fkey, thr_rows)
    grad = gradient_block(thr_rows)
    rundown_block()
    cmt_blocks()
    tig_blocks()
    # sensitivity: the X2 spot is a proxy (Purdue's 1.2 mm); a 2 mm spot with a 2 mm bead, 10 mm/s, 0.4 mm layer
    for akey, fkey in (("NAB", "NAB"), ("CuNi90", "CuNi")):
        for T0 in (25, 400):
            w2 = 2.0e-3
            f2 = feed_for(0.4e-3, 10.0, w2, RHO[akey])
            th = thresholds(akey, w2 / 4, w2, 0.4e-3, T0, 10.0)
            thr_rows.append(dict(machine="X2, 2 mm spot (sensitivity)", alloy=akey, T0_C=T0, v_mm_s=10.0,
                                 feed_g_min=round(f2, 2), h_mm=0.4, **th))
    write_csv(os.path.join(OUT, "model_thresholds.csv"), thr_rows)
    dec = decision_thresholds()
    write_csv(os.path.join(OUT, "decision_thresholds.csv"), dec)
    write_csv(os.path.join(HERE, "matrix.csv"), ROWS)
    b = budget()
    write_csv(os.path.join(HERE, "powder_budget.csv"), b)
    site_rows, totals, stock = lots(b)
    write_csv(os.path.join(HERE, "lots.csv"), site_rows)
    write_csv(os.path.join(HERE, "feedstock_totals.csv"), totals)
    times = block_times()
    write_csv(os.path.join(OUT, "block_times.csv"), times)
    subs = substrates()
    write_csv(os.path.join(HERE, "substrates.csv"), subs)
    summary(thr_rows, b, site_rows, totals, times, grad, dec)
    print(f"{len(ROWS)} matrix rows, {len(b)} budget blocks; NAB on hand in 45-150 um {stock['NAB']:.0f} g (model)")


def summary(thr_rows, b, site_rows, totals, times, grad, dec):
    L = ["# Plan summary (written by plan.py; do not edit by hand)", ""]
    L += ["## 1. Model thresholds at 25 C (delivered W; base = liquid-pool absorptance; band = 0.44-0.76 x base)",
          "", "| Machine | Alloy | v (mm/s) | feed (g/min) | layer (mm) | plate fusion | plate band | wall fusion | "
          "wall band | plate, powder-assisted |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in thr_rows:
        if r["T0_C"] != 25:
            continue
        L.append(f"| {r['machine']} | {r['alloy']} | {r['v_mm_s']:g} | {r['feed_g_min']} | {r['h_mm']:.2f} | "
                 f"{r['P_fusion_plate']:.0f} | {r['P_band_lo_plate']:.0f}-{r['P_band_hi_plate']:.0f} | "
                 f"{r['P_fusion_wall']:.0f} | {r['P_band_lo_wall']:.0f}-{r['P_band_hi_wall']:.0f} | "
                 f"{r['P_fusion_plate_powderA']:.0f} |")
    # transfer factors: the CuDED-1 reference thresholds over each machine's, at the same speed (low layer)
    ref = {(r["alloy"], r["v_mm_s"]): r for r in thr_rows if r["machine"] == "CuDED-1 ref"}
    L += ["", "## 1b. Transfer factors: CuDED-1 power = factor x the power measured on each machine (model, 25 C)", "",
          "| Machine | Alloy | v (mm/s) | plate factor | one-bead wall factor |", "|---|---|---|---|---|"]
    for r in thr_rows:
        k = (r["alloy"], r["v_mm_s"])
        if r["machine"] in MACHINES and r["T0_C"] == 25 and k in ref and abs(r["h_mm"] - MACHINES[r["machine"]]["h_levels"][0] * 1e3) < 1e-6:
            L.append(f"| {r['machine']} | {r['alloy']} | {r['v_mm_s']:g} | "
                     f"{ref[k]['P_fusion_plate'] / r['P_fusion_plate']:.2f} | {ref[k]['P_fusion_wall'] / r['P_fusion_wall']:.2f} |")
    sens = [r for r in thr_rows if r["machine"].startswith("X2, 2 mm")]
    base = {(r["alloy"], r["T0_C"]): r for r in thr_rows if r["machine"] == "X2" and r["v_mm_s"] == 10.0
            and abs(r["h_mm"] - 0.4) < 1e-6}
    L += ["", "## 1c. Sensitivity: the X2 with a 2 mm spot instead of 1.2 mm (model, 10 mm/s, 0.4 mm layer)", "",
          "| Alloy | Plate | plate fusion, 1.2 mm | plate fusion, 2 mm | ratio | wall fusion, 1.2 mm | wall fusion, 2 mm | ratio |",
          "|---|---|---|---|---|---|---|---|"]
    for r in sens:
        bx = base.get((r["alloy"], r["T0_C"]))
        if bx:
            L.append(f"| {r['alloy']} | {r['T0_C']} C | {bx['P_fusion_plate']:.0f} | {r['P_fusion_plate']:.0f} | "
                     f"{r['P_fusion_plate'] / bx['P_fusion_plate']:.2f} | {bx['P_fusion_wall']:.0f} | "
                     f"{r['P_fusion_wall']:.0f} | {r['P_fusion_wall'] / bx['P_fusion_wall']:.2f} |")
    L += ["", "## 2. 400 C plate (if a heater is available), low layer", "",
          "| Machine | Alloy | v (mm/s) | plate fusion | plate band | ratio to 25 C |", "|---|---|---|---|---|---|"]
    base25 = {(r["machine"], r["alloy"], r["v_mm_s"], r["h_mm"]): r["P_fusion_plate"] for r in thr_rows
              if r["T0_C"] == 25}
    for r in thr_rows:
        if r["T0_C"] == 400:
            k = (r["machine"], r["alloy"], r["v_mm_s"], r["h_mm"])
            L.append(f"| {r['machine']} | {r['alloy']} | {r['v_mm_s']:g} | {r['P_fusion_plate']:.0f} | "
                     f"{r['P_band_lo_plate']:.0f}-{r['P_band_hi_plate']:.0f} | {r['P_fusion_plate'] / base25[k]:.2f} |")
    L += ["", "## 3. Gradient steps on a cold one-bead wall, X2, 5 mm/s (model; intermediate steps estimated)", "",
          "| wt% Ni | wall fusion (base) | band | planned power | where 1 kW sits in the band |", "|---|---|---|---|---|"]
    for ni, th, P in grad:
        lo, hi = th["P_band_lo_wall"], th["P_band_hi_wall"]
        pos = "above it" if 1000 >= hi else ("below it" if 1000 < lo else f"{(1000 - lo) / (hi - lo) * 100:.0f} % of the way up")
        L.append(f"| {ni:g} | {th['P_fusion_wall']:.0f} | {lo:.0f}-{hi:.0f} | {P:.0f} | {pos} |")
    L += ["", "## 4. Matrix by block", "", "| Site | Machine | Feedstock | Block | Plan | Specimens | Beam or arc min | "
          "Machine min (estimate) |", "|---|---|---|---|---|---|---|---|"]
    for t in times:
        L.append(f"| {t['site']} | {t['machine']} | {t['feedstock']} | {t['block']} | {t['plan']} | {t['n']} | "
                 f"{t['beam_min']:.0f} | {t['machine_min']:.0f} |")
    per_site = defaultdict(float)
    for t in times:
        per_site[(t["site"], t["machine"], t["plan"])] += t["machine_min"]
    L += ["", "Machine hours by site and plan: " + "; ".join(
        f"{k[0]} {k[1]} {k[2]} {v / 60:.1f} h" for k, v in per_site.items()), ""]
    L += ["## 5. Powder and wire by block (g)", "",
          "| Site | Machine | Feedstock | Block | Plan | Specimens | Deposit | Used at 30 % | 50 % | 70 % |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in b:
        L.append(f"| {r['site']} | {r['machine']} | {r['feedstock']} | {r['block']} | {r['plan']} | "
                 f"{r['n_specimens']} | {r['deposit_g']:.0f} | {r['used_g_ce30']:.0f} | {r['used_g_ce50']:.0f} | "
                 f"{r['used_g_ce70']:.0f} |")
    L += ["", "## 6. Each site's need against its lot (g; catchment 30 / 50 / 70 %)", "",
          "| Site | Feedstock | Scope | Used | On hand needed | Lot | Fits at 50 % | at 30 % |", "|---|---|---|---|---|---|---|---|"]
    for r in site_rows:
        lot = "" if r["lot_g"] != r["lot_g"] else f"{r['lot_g']:.0f}"
        L.append(f"| {r['site']} ({r['machine']}) | {r['feedstock']} | {r['scope']} | {r['used_g_ce30']} / "
                 f"{r['used_g_ce50']} / {r['used_g_ce70']} | {r['on_hand_g_ce30']} / {r['on_hand_g_ce50']} / "
                 f"{r['on_hand_g_ce70']} | {lot} | {r['fits_lot_ce50']} | {r['fits_lot_ce30']} |")
    L += ["", "## 7. Feedstock totals (on hand needed, g) and what to buy or make", "",
          "| Feedstock | Scope | At 30 / 50 / 70 % | Lab has | Short at 50 % | Action |", "|---|---|---|---|---|---|"]
    for r in totals:
        L.append(f"| {r['feedstock']} | {r['scope']} | {r['on_hand_need_g_ce30']} / {r['on_hand_need_g_ce50']} / "
                 f"{r['on_hand_need_g_ce70']} | {r['lab_has_g']} | {r['shortfall_g_ce50']} | {r['action']} |")
    # scenario: the X2 runs NAB from a small charge instead of a 2 kg fill
    nab_x2 = next(r for r in site_rows if r["site"] == "Mines" and r["feedstock"] == "NAB" and r["scope"] == "base")
    nab_mx = next(r for r in site_rows if r["site"] == "Utah" and r["feedstock"] == "NAB" and r["scope"] == "base")
    have = next(r for r in totals if r["feedstock"] == "NAB")["lab_has_g"]
    L += ["", "## 8. NAB if the X2 can run from a small charge (heel 100 g, estimate) instead of a 2 kg fill", "",
          "| Catchment | X2 used + heel | Utah on hand | Total | Lab has | Covered? |", "|---|---|---|---|---|---|"]
    for ce in CE_LEVELS:
        x2 = nab_x2[f"used_g_ce{int(ce * 100)}"] + 100
        mx = nab_mx[f"on_hand_g_ce{int(ce * 100)}"]
        L.append(f"| {ce:.0%} | {x2:.0f} | {mx:.0f} | {x2 + mx:.0f} | {have} | {'yes' if x2 + mx <= have else 'no'} |")
    # eddy-current skin depth: where a %IACS reading needs at least ~3 skin depths of metal under the probe
    iacs = {"Cu (99.99 %)": 101.0, "CuNi 90/10": 9.07, "NAB": 8.02, "CuNi 70/30": 4.6}  # materials.py / CDA
    L += ["", "## 9. Eddy-current skin depth (model: delta = 503 sqrt(rho / f), rho from %IACS in ../sim/meltpool/materials.py)", "",
          "| Alloy | %IACS | delta at 60 kHz (mm) | 3 x delta at 60 kHz | delta at 960 kHz | 3 x delta at 960 kHz |",
          "|---|---|---|---|---|---|"]
    for name, pct in iacs.items():
        rho_e = 1.7241e-8 * 100.0 / pct
        d60, d960 = (503.3 * np.sqrt(rho_e / f) * 1e3 for f in (60e3, 960e3))
        L.append(f"| {name} | {pct:g} | {d60:.2f} | {3 * d60:.1f} | {d960:.2f} | {3 * d960:.1f} |")
    L += ["", "## 10. Decision thresholds: the effective absorptance CuDED-1 needs, and what the X2 and MX would show "
          f"(model; process power = {MARGIN} x fusion; 900 W or 1,350 W at the work for a 1 or 1.5 kW laser, estimate)", "",
          "| Alloy | v (mm/s) | Case | Laser | CuDED-1 fusion at base A (W) | eta needed | published band | where | "
          "X2 threshold at or below (W) | MX threshold at or below (W) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in dec:
        L.append(f"| {r['alloy']} | {r['v_mm_s']:g} | {r['case']} | {r['laser']} | {r['cuded1_fusion_base_W']} | "
                 f"{r['eta_needed']:.2f} | {r['published_band_eta']} | {r['eta_vs_band']} | "
                 f"{r['x2_threshold_at_or_below_W']} | {r['mx_threshold_at_or_below_W']} |")
    # resolution: prior odds over the published band (uniform in P*/P_base on 0.44-0.76, an assumption), and whether
    # each machine can see the threshold
    def frac_le(x):  # P(r <= x) for r uniform on BAND
        return min(1.0, max(0.0, (x - BAND[0]) / (BAND[1] - BAND[0])))
    L += ["", "## 11a. Prior odds of each laser outcome (model; uniform over the published band, an assumption)", "",
          "| Alloy | v (mm/s) | Case | P(1 kW suffices) | P(1.5 kW suffices) |", "|---|---|---|---|---|"]
    seen = set()
    for r in dec:
        k = (r["alloy"], r["v_mm_s"], r["case"])
        if k in seen:
            continue
        seen.add(k)
        pr = {}
        for laser in DELIVERED_W:
            eta = next(d["eta_needed"] for d in dec if (d["alloy"], d["v_mm_s"], d["case"], d["laser"]) == (*k, laser))
            A0 = ALLOYS[r["alloy"]].A["IR1070"][1][1]
            pr[laser] = frac_le(A0 / eta)
        L.append(f"| {k[0]} | {k[1]:g} | {k[2]} | {pr['1 kW']:.0%} | {pr['1.5 kW']:.0%} |")
    L += ["", "## 11b. Can each machine see the threshold? (model; same prior)", "",
          "| Machine | Alloy | v (mm/s) | Case | P(threshold above the machine's maximum) | eta resolution, coarse ladder | "
          "fine ladder |", "|---|---|---|---|---|---|---|"]
    for mkey, m in MACHINES.items():
        step = m["ladder"][1] - m["ladder"][0]
        for akey in ("NAB", "CuNi90"):
            for v in (5.0, 10.0):
                for geo, T0 in (("plate", 25), ("plate", 400), ("wall", 25)):
                    th = thresholds(akey, m["spot"] / 4, m["w"], m["h_levels"][0], T0, v)
                    Pb = th[f"P_fusion_{geo}"]
                    p_cens = 1.0 - frac_le(m["P_max"] / Pb)
                    Pc = min(m["P_max"], 0.5 * (BAND[0] + BAND[1]) * Pb)
                    cstep = step if geo == "plate" else 0.15 * Pb  # one-bead walls: 0.40/0.55/0.75/1.0 x base
                    L.append(f"| {mkey} | {akey} | {v:g} | {geo}, {T0} C | {p_cens:.0%} | +-{0.5 * cstep / Pc:.0%} | "
                             f"{'+-' + format(0.5 * FINE_STEP_W[mkey] / Pc, '.0%') if geo == 'plate' and T0 == 25 else 'n/a'} |")
    tot = OrderedDict()
    for r in substrates():
        k = (r["material"], r["thickness_mm"])
        a = tot.setdefault(k, {"base": [0, 0.0], "option": [0, 0.0]})
        a[r["plan"]][0] += r["count"]
        a[r["plan"]][1] += r["mass_kg"]
    L += ["", "## 12. Substrate and fixture stock (estimate; pieces and kg, base / with options)", "",
          "| Material | Thickness (mm) | Pieces | kg |", "|---|---|---|---|"]
    for (mat, t), a in tot.items():
        L.append(f"| {mat} | {t} | {a['base'][0]} / {a['base'][0] + a['option'][0]} | "
                 f"{a['base'][1]:.1f} / {a['base'][1] + a['option'][1]:.1f} |")
    with open(os.path.join(OUT, "plan_summary.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
