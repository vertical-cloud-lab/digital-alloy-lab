"""Laser-hazard numbers at 300 W through FT-1's optics, for the box and for a bought enclosure (issue #386, task 3).

    python desktop-lpbf/pareto/safety/nhz.py        # writes out/nhz-300w.md and out/nhz-300w.csv

Method: PR 266's desktop-lpbf/safety_calcs.py (§1 the Z136.1 MPE via the NIU manual, NOHD, OD; §2 the guard
burn-through screening) with FT-1's inputs from day0/lso_numbers.py, changed to the 300 W IPG YLR-300-AC (5 mm
affixed collimator, M² < 1.1; fast-track/sourcing/2026-12-11-120v-lasers.md). Geometry of the box from FT-1's CAD
(fast-track/cad/README.md, process/out/ft1t3-optics.md). Every number is a screening estimate for the design
study; the LSO's evaluation and an IEC 60825-4 burn test decide.
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gate  # noqa: E402

P = 300.0
LAM = 1070e-9
M2 = 1.1
D_COL = 5e-3
F = 0.254
PI = math.pi
W_IN = D_COL / 2
W0 = M2 * LAM * F / (PI * W_IN)
HALF = W_IN / F                        # rad: half-angle of the focused cone, also its divergence past the focus

# FT-1's box geometry (CAD v2 and the T3 optics notes)
BOX = {
    "window_over_bed_mm": 167.7,       # cad/README.md: the box's window sits 167.7 mm over the bed (real box and lid)
    "window_clear_mm": 90.0,           # ft1t3-optics.md: window clear aperture Ø90 at 152-157 mm
    "window_clear_z_mm": 152.0,
    "window_offset_mm": 11.0,          # ft_model.py win_c box (0, -11): the window stack centre off the lens axis
    "pupil_mm": (296.0, 439.0),        # ft1t3-optics.md: exit pupil F/k, k 0.86 ... 0.58, above the focus
    "card_field_mm": 88.9,             # ±32,767 bits at 368.6 bits/mm (ft1t3-optics.md §6): the most the RTC4 can command
    "lens_field_mm": 78.5,             # LINOS flat field ±78.5 mm an axis (±17.7°)
    "deck_below_bed_mm": 52.7,         # ft_model.py: powder plane 62.7 mm above the floor, deck 10 mm thick
    "deck_front_edge_y_mm": -77.5,     # cad/README.md: the box's deck starts at y -77.5
    "feed_tube_y_mm": -88.0,           # cad/README.md: the 3/8 in. argon feed tube runs along y -88
    "wall_y_mm": -150.5,               # 12 in. box inside, about ±150 mm (P['box_in'])
    "lid_over_bed_mm": 163.8,
}
# A bought enclosure around the chamber and head (a Class 1 cabinet or a panel kit): distances from the focus
CABINET = {"wall_near_m": 0.30, "wall_far_m": 0.60, "roof_m": 0.60}

# Burn-through screening (PR 266 safety_calcs.py §2): rho, c, Tmelt, L, k, a_cold, a_hot, thickness
MATS = {
    # absorptances as gate.GUARD_METALS (1.8): 304 cold-rolled 0.37 (Bergström et al. 2007), hot 0.60 (PR 266)
    "304 stainless 1.9 mm (Saginaw box wall and floor)": (8000, 500, 1400, 270e3, 16, 0.37, 0.60, 1.9e-3),
    "304 tube wall 0.9 mm (3/8 in. argon feed tube)": (8000, 500, 1400, 270e3, 16, 0.37, 0.60, 0.89e-3),
    "6061 9.5 mm (FT-1's deck, MK-01)": (2700, 900, 600, 397e3, 167, 0.08, 0.40, 9.525e-3),
    "6061 6.35 mm (beam-catch plate)": (2700, 900, 600, 397e3, 167, 0.08, 0.40, 6.35e-3),
    # mild steel: 0.52 cold-rolled, 0.86 with scale or oxide (Bergström et al. 2007; gate 1.8)
    "cold-rolled steel 1.2 mm (typical cabinet panel)": (7850, 490, 1500, 270e3, 50, 0.52, 0.86, 1.2e-3),
}
T0 = 20.0
R_SINK = 0.25


def w_at(z_m: float) -> float:
    """1/e² beam radius (m) at distance z from the focus."""
    zr = PI * W0 ** 2 / (M2 * LAM)
    return W0 * math.sqrt(1 + (z_m / zr) ** 2)


def peak(power_w: float, z_m: float) -> float:
    """Peak irradiance in W/cm² at z from the focus."""
    w = w_at(z_m) * 100
    return 2 * power_w / (PI * w ** 2)


def burn(name: str, z_m: float, power_w: float = P):
    rho, c, tm, lat, k, a_c, a_h, d = MATS[name]
    w = w_at(z_m)
    e = 2 * power_w / (PI * w ** 2)
    t1d = rho * (c * (tm - T0) + lat) * d / (a_h * e)          # s, lower bound: no conduction, hot absorptance
    a_eff = max(w, d)
    f = (math.log(R_SINK / a_eff) + 0.5) / (2 * PI * k * d)
    dtc, dth = a_c * power_w * f, a_h * power_w * f
    verdict = ("melts at cold absorptance" if T0 + dtc > tm else
               "melts once absorptance rises" if T0 + dth > tm else "does not melt (steady state)")
    return {"w_mm": w * 1e3, "E_W_cm2": e / 1e4, "t1d_s": t1d, "dT_cold_K": dtc, "dT_hot_K": dth, "verdict": verdict}


def reach_mm(pupil_mm: float, z_below_bed_mm: float = 0.0, side: int = -1) -> float:
    """How far from the lens axis (along y, the window's offset side if side=-1) a beam can land, at depth z below
    the powder plane: the smaller of the window's chief-ray limit and the card's full-scale field."""
    rw = BOX["window_clear_mm"] / 2 + (BOX["window_offset_mm"] if side < 0 else -BOX["window_offset_mm"])
    hw = BOX["window_clear_z_mm"]
    at_bed_window = rw * pupil_mm / (pupil_mm - hw)
    at_bed = min(at_bed_window, BOX["card_field_mm"])
    return at_bed * (pupil_mm + z_below_bed_mm) / pupil_mm


def window_od_needed(distance_m: float, sees: str) -> float:
    """OD for Class 1 behind a window at distance_m from the focus: the power through a 7 mm aperture there."""
    if sees == "diffuse":
        return gate.od_diffuse(P, distance_m)
    w = w_at(distance_m)                                     # m
    frac = 1 - math.exp(-2 * (3.5e-3 / w) ** 2)              # fraction of a Gaussian inside the 7 mm aperture
    pw = (0.9 if sees == "specular" else 1.0) * P * frac
    return math.log10(pw / gate.AEL_CLASS1_W)


def main():
    n = gate.laser_numbers(P)
    rows: list[tuple[str, str, str, str]] = []   # section, quantity, value, basis

    def add(sec, q, v, b):
        rows.append((sec, q, v, b))

    s = "A. Hazard numbers at 300 W (for the LSO)"
    add(s, "MPE, eye, t >= 10 s", f"{n['mpe_eye_w_cm2'] * 1e3:.1f} mW/cm²", "Z136.1 via the NIU manual (PR 266)")
    add(s, "MPE, skin, t >= 10 s", f"{n['mpe_skin_w_cm2']:.1f} W/cm²", "same")
    add(s, "Class 1 accessible emission limit (MPE x 7 mm pupil)", f"{n['ael_class1_w'] * 1e3:.2f} mW",
        "derived; IEC 60825-1:2014 gives 1.95 mW at 1070 nm")
    add(s, "Focused spot (1/e² diameter), Rayleigh range", f"{n['spot_diameter_um']:.0f} µm, {n['rayleigh_mm']:.1f} mm", "Gaussian, M² 1.1")
    add(s, "Peak irradiance at focus", f"{n['peak_irradiance_w_cm2']:.1e} W/cm²", "same")
    e_note = "1/e² angle ÷ √2 = the 1/e angle Z136.1's formula takes (gate 1.6; 1.0-1.5 and day0/lso_numbers.py used 1/e², √2 short)"
    add(s, "NHZ, collimated 5 mm beam (head off)", f"{n['nhz_collimated_m'] / 1e3:.1f} km",
        f"divergence 0.30 mrad full at 1/e²; {e_note}")
    add(s, "NHZ, direct beam through the f-theta, from the focus", f"{n['nhz_direct_from_focus_m']:.0f} m",
        f"{n['full_angle_after_lens_mrad']:.1f} mrad full angle at 1/e²; {e_note}")
    add(s, "NHZ, specular off a bare Al plate (R 0.9)", f"{n['nhz_specular_m']:.0f} m", "from the focus, as above")
    add(s, "NHZ, fiber end if the collimator came off", f"{n['nhz_bare_fiber_m']:.0f} m",
        "140 mrad full angle (taken as 1/e²); the YLR-300-AC's collimator is affixed, so this needs a broken fiber")
    add(s, "NHZ, diffuse off powder (rho 0.5 / rho 1)", f"{n['nhz_diffuse_rho_0p5_m']:.2f} / {n['nhz_diffuse_rho_1_m']:.2f} m",
        "Lambertian, normal viewing")
    add(s, "Eyewear OD, direct 300 W / specular 270 W", f">= {n['od_eyewear_direct']:.1f} / >= {gate.od_needed(270):.1f}",
        "OD = log10(H0/MPE), 7 mm pupil")
    for pw, lab in ((30.0, "alignment at 30 W (10 %)"), (3.0, "alignment at 3 W (1 %)")):
        add(s, f"Eyewear OD, {lab}", f">= {gate.od_needed(pw):.1f}", "same; IPG states no minimum stable power on the sheet read")
    for t_ms, lab in ((1, "RTC /STOP via K3 and the laser gate"), (15, "G9SE outputs open (15 ms)"),
                      (500, "laser removes diode power (IPG guide, 500 ms)")):
        add(s, f"Energy on a stationary spot before the beam stops: {lab}", f"{P * t_ms / 1e3:.1f} J", "P x t")

    s = "B. What a stalled beam can reach in the box"
    for k, pup in (("0.86", BOX["pupil_mm"][0]), ("0.58", BOX["pupil_mm"][1])):
        add(s, f"Reach from the lens axis toward the front (-y), powder plane, k {k}", f"{reach_mm(pup):.0f} mm",
            "chief ray through the Ø90 window's edge (offset 11 mm to -y), capped by the card's ±88.9 mm")
        add(s, f"Reach toward the front (-y) at the deck/floor, 52.7 mm lower, k {k}",
            f"{reach_mm(pup, BOX['deck_below_bed_mm']):.0f} mm", "same ray, continued")
    add(s, "Deck's front edge / argon feed tube / box wall (y)", f"{BOX['deck_front_edge_y_mm']:.1f} / {BOX['feed_tube_y_mm']:.0f} / "
        f"{BOX['wall_y_mm']:.0f} mm", "cad/README.md; P['box_in']")
    add(s, "Reading", "the beam can reach past the deck's front edge, onto the feed tube and the 1.9 mm floor, unless the "
        "well block, nozzle or hopper shadow it", "check with the CAD's beam-hit test over the card's full field")
    for name in MATS:
        if "cabinet" in name:
            continue
        b = burn(name, BOX["deck_below_bed_mm"] / 1e3)
        add(s, f"{name}, 52.7 mm past focus (w {b['w_mm']:.2f} mm, {b['E_W_cm2']:.0f} W/cm²)",
            f"t_1D >= {b['t1d_s']:.2g} s; {b['verdict']}", "PR 266 §2 screening: t_1D a lower bound, steady state at cold/hot absorptance")
    b = burn("304 stainless 1.9 mm (Saginaw box wall and floor)", BOX["lid_over_bed_mm"] / 1e3, 0.9 * P)
    add(s, f"Lid underside, specular 0.9 x 300 W from a flat plate, 164 mm up (w {b['w_mm']:.2f} mm, {b['E_W_cm2']:.0f} W/cm²)",
        f"t_1D >= {b['t1d_s']:.2g} s; {b['verdict']}", "the specular return goes back up through the window into the "
        "watched beam tube; the lid sees it only at the window's edge")
    e_d = 0.5 * P / (PI * 15.0 ** 2)
    add(s, "Box walls, diffuse (rho 0.5) at 150 mm", f"{e_d * 1e3:.0f} mW/cm²", "harmless to steel; this is what a viewing window sees")

    s = (f"B2. Beam-catch screening at the laser's power (gate {gate.GATE_VERSION}, guard_screen; Edison task d071c346 "
         "in sources.md)")
    z = BOX["deck_below_bed_mm"] / 1e3
    al = gate.GUARD_METALS["aluminum"]
    for pw in (300.0, 400.0, 500.0):
        g = gate.guard_screen(pw, "aluminum", 6.35)
        e_kw = peak(pw, z) / 1e3
        p_over_d = pw / 1e3 / (2 * w_at(z) * 1e3)            # kW/mm, with the 1/e² diameter
        add(s, f"1/4 in. aluminum beam catch, {pw:.0f} W, 52.7 mm past focus ({e_kw:.0f} kW/cm², P/d {p_over_d:.2f} kW/mm)",
            f"{'holds' if g['pass'] else 'fails'} (to {g['p_max_w']:,.0f} W): plate +{g['sheet_rise_hot_k']:.0f} K, "
            f"melt pool {g['melt_pool_mm']:.2f} mm",
            f"the gate's aluminum envelope (k {al[4]} W/mK as 5083, solidus {al[2]} °C as 7075; FT-1's 6061 bar holds to "
            f"~2.2 kW), hot absorptance {al[6]:.2f}; conduction mode (aluminum keyhole needs P/d of about 3-4 kW/mm, "
            "Guo et al. 2020)")
    for mat, t, pw in (("stainless", 3.0, 300.0), ("stainless", 4.8, 300.0), ("stainless", 6.0, 300.0),
                       ("steel", 3.0, 300.0), ("steel", 3.0, 500.0)):
        g = gate.guard_screen(pw, mat, t)
        a_hot = gate.GUARD_METALS[mat][6]
        basis = (f"hot absorptance {a_hot:.2f} (PR 266); cold-rolled 304 measures 0.37 and hot-rolled 0.56 (Bergström et "
                 "al. 2007)" if mat == "stainless" else
                 f"hot absorptance {a_hot:.2f}: mild steel with mill scale or oxide (Bergström et al. 2007; cold-rolled "
                 "0.52)")
        add(s, f"{t:g} mm {'304 stainless' if mat == 'stainless' else 'mild steel'}, {pw:.0f} W",
            f"{'holds' if g['pass'] else 'fails'} (to {g['p_max_w']:,.0f} W)", basis)
    p_kh = 300.0 * 100e3 / peak(300.0, z)
    add(s, "Steel keyhole threshold vs the stalled beam at 52.7 mm", f"{peak(300.0, z) / 1e3:.0f} kW/cm² at 300 W, "
        f"{peak(500.0, z) / 1e3:.0f} kW/cm² at 500 W", f"about 100 kW/cm² for steels at 1 µm (Kleine 2010): a steel catch "
        f"above ~{p_kh:.0f} W at this distance is outside the screening's conduction model")

    s = "C. Window OD: the box and a bought enclosure"
    for lab, dist, sees in (("Box camera port, sees the direct or specular beam, 0.17 m", 0.17, "direct"),
                            ("Box camera port behind a baffle, diffuse only, 0.17 m", 0.17, "diffuse"),
                            ("Bought enclosure window, direct beam, 0.3 m", 0.30, "direct"),
                            ("Bought enclosure window, direct beam, 0.6 m", 0.60, "direct"),
                            ("Bought enclosure window, diffuse only, 0.5 m", 0.50, "diffuse")):
        add(s, lab, f"OD >= {window_od_needed(dist, sees):.1f}", "7 mm aperture behind the window; Lambertian rho 1 for diffuse")
    for lab, dist in (("Irradiance on a window in the direct beam at 0.17 m (box)", 0.17),
                      ("... at 0.3 m (bought enclosure)", 0.30), ("... at 0.6 m (bought enclosure)", 0.60)):
        add(s, lab, f"{peak(P, dist):.0f} W/cm²", "peak, Gaussian; a polymer laser window rated for diffuse light burns through "
            "at this level, so it must not see the beam")

    s = "D. A bought enclosure whose walls can see the beam (no window aperture in the way)"
    for dist in (CABINET["wall_near_m"], CABINET["wall_far_m"]):
        for name in ("cold-rolled steel 1.2 mm (typical cabinet panel)", "304 stainless 1.9 mm (Saginaw box wall and floor)"):
            b = burn(name, dist)
            add(s, f"{name} at {dist:.1f} m (w {b['w_mm']:.1f} mm, {b['E_W_cm2']:.0f} W/cm²)",
                f"t_1D >= {b['t1d_s']:.2g} s; {b['verdict']}", "PR 266 §2 screening")
    add(s, "Reading", "a cabinet's sheet-steel walls hold a stationary 300 W beam for seconds at most by this screen, so a "
        "bought enclosure counts as a passive guard only with the maker's IEC 60825-4 rating at >= 300 W, or with the "
        "beam held inside an inner opaque chamber (as in the box)", "estimate")

    s = (f"D2. Rated panels and windows with the EN 12254 beam-size factor (gate {gate.GATE_VERSION}, "
         "rating_irradiance_w_cm2; PR 419's method)")
    for dist in (0.17, 0.3, 0.5, 0.86, 1.16, 1.63, 2.14):
        d_1e = (2 ** 0.5) * w_at(dist) * 1e3
        add(s, f"Stalled 300 W beam at {dist:g} m past the focus (1/e diameter {d_1e:.1f} mm)",
            f"{gate.rating_irradiance_w_cm2(P, dist):,.0f} W/cm² as a 1 mm equivalent (peak {peak(P, dist):,.0f} W/cm², "
            f"factor {gate.beam_size_factor(d_1e):.1f})",
            "power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, "
            "via PR 419); an estimate for panels and windows")

    def holds_from(rating, test_mm=1.0):
        lo, hi = 0.01, 20.0
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if gate.rating_irradiance_w_cm2(P, mid, test_mm) > rating else (lo, mid)
        return hi
    for lab, rating, test_mm in (("LSI hardwall sheet, 4,000 W/cm² for 100 s (1 mm test beam)", 4000, 1.0),
                                 ("Lasermet Laser Castle panel, 17,000 W/cm² (170 MW/m²) for 100 s (tested on 4 mm², "
                                  "taken as 1 mm)", 17000, 1.0),
                                 ("NoIR YAGW125 or Kentek ACR-A5151G window, 300 W/cm² for 100 s", 300, 1.0),
                                 ("EN 12254 D AB6 curtain or panel, 2,500 W/cm² as PR 419 reads it", 2500, 1.0)):
        add(s, f"{lab}: holds a stalled 300 W beam from", f"{holds_from(rating, test_mm):.2f} m past the focus",
            "the gate's LAS-13 and LAS-03 check (1.13); a rating tested with a wider beam would hold closer")
    lo, hi = 1.0, 15.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gate.rating_irradiance_w_cm2(P, 0.3, mid) > 4000 else (lo, mid)
    add(s, "LSI hardwall at 0.3 m: the test beam its rating would need", f">= {hi:.2f} mm (1/e)",
        "solved with rating_irradiance_w_cm2(300, 0.3, d) = 4,000 W/cm²; day0/requests.md asks LSI")

    def holds_from_uncapped(rating):
        lo, hi = 0.01, 200.0
        for _ in range(100):
            mid = (lo + hi) / 2
            d = (2 ** 0.5) * w_at(mid) * 1e3
            lo, hi = (mid, hi) if peak(P, mid) * max(1.0, d) ** gate.BEAM_SIZE_EXP > rating else (lo, mid)
        return hi
    add(s, "Sensitivity: if F(d) kept growing past 15 mm, the same barriers would hold a stalled 300 W beam from",
        "; ".join(f"{lab} {holds_from_uncapped(r):.2f} m" for lab, r in (
            ("LSI hardwall 4,000 W/cm²", 4000), ("D AB6 2,500 W/cm² (PR 419's reading)", 2500),
            ("window 300 W/cm²", 300))),
        "not the gate's rule: the gate holds F at its 15 mm value, as PR 419 does. In 100 s heat spreads only a few mm "
        "in a plastic, so a wider beam plausibly adds little (our reading); nothing at 0.17-0.86 m changes, because "
        "the beam there is under 15 mm")

    s = "E. Argon in CB 154 (well mixed, no fresh-air credit)"
    spaces = {"CB 154, 9 ft ceiling (assumed)": gate.CB154_FLOOR_M2 * 2.74,
              "CB 154, 12 ft ceiling": gate.CB154_FLOOR_M2 * 3.66,
              "containment enclosure (~1,300 ft³)": gate.CB154_CONTAINMENT_M3}
    releases = {"machine inventory, 24 L": 0.024, "size-80 cylinder, 2.3 m³": 2.27, "size-300 cylinder, 9.5 m³": 9.5,
                "two size-300 on one manifold, 19 m³": 19.0, "one build's purge vented in, 86 L/min x 4.1 h": 86 * 60 * 4.1 / 1000,
                "180 L liquid cylinder, ~143 m³": 143.0}
    for sp, v in spaces.items():
        for rel, g in releases.items():
            add(s, f"{sp} ({v:.0f} m³): {rel}", f"{gate.o2_after_release(g, v):.1f} % O₂", "20.9 exp(-V_gas/V_space)")
    for sp, v in spaces.items():
        t = v / (86 * 60 / 1000) * math.log(20.9 / 19.5)
        add(s, f"{sp}: time to 19.5 % with 86 L/min going into it", f"{t:.1f} h", "no ventilation")

    out = HERE / "out"
    out.mkdir(exist_ok=True)
    with open(out / "nhz-300w.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["section", "quantity", "value", "basis"])
        w.writerows(rows)
    lines = ["# Laser and argon numbers at 300 W (`nhz.py`)", "",
             "Inputs: IPG YLR-300-AC, 300 W CW at 1070 nm, M² 1.1, 5 mm affixed collimator, LINOS f = 254 mm. Method: "
             "PR 266's `safety_calcs.py` §1–3 and FT-1's `day0/lso_numbers.py`. Screening estimates; the LSO's evaluation "
             "and a burn test decide.", ""]
    cur = None
    for sec, q, v, b in rows:
        if sec != cur:
            lines += ["", f"## {sec}", "", "| Quantity | Value | Basis |", "|---|---|---|"]
            cur = sec
        lines.append(f"| {q} | {v} | {b} |")
    (out / "nhz-300w.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
