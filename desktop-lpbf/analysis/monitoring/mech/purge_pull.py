"""Can a person pull the LW purge tube out by its knob? (decisions.md item 16; checked 2026-12-06.)

The straight 1/8 in. purge tube slides 10 mm through an O-ring sliding seal in its fitting (cad/monitoring_parts.py: PURGE and
_lw). It is pulled by a knob on a Ø6 rod brazed to the needle valve, and the valve rides on the tube's riser, so the pull reaches
the tube through the riser. This script compares the force the seal needs with the force the drawn tube can carry from the knob,
and sizes a lever on a fixed pivot that would carry it instead.

Run: /tmp/venv/bin/python desktop-lpbf/analysis/monitoring/mech/purge_pull.py
Writes desktop-lpbf/analysis/out/monitoring/mech/purge_pull.{json,md}.

Method (hand calculation, no FEA):
  * Seal friction: Parker O-Ring Handbook (ORD 5700), section 5.11. Running friction of a rod seal F_C = f_c L_r, with f_c from
    its Figure 5-9 read as straight lines through the origin (1.65, 3.1 and 4.1 lb per inch of rubbing length at 25 % compression
    for 70, 80 and 90 Shore A; the handbook's own example gives 0.7 at 10 % and 70 Shore A) and L_r = 0.39 in. for a 2-006 ring
    on a 1/8 in. rod (Table 5-4). Break-out after standing: up to 3 times running (section 5.11.1, 70 durometer on an 8 micro-inch
    surface). The pressure term is nil: the tube is moved with the chamber vented. The figures are for lubricated seals; dry
    ones run higher.
  * Geometry from the model's own numbers: the tube's axis is frame_features' purge port, and the knob's centre comes from PURGE
    (the riser's x, the valve's mid-height, the knob's y). A pull P along -x at the knob is offset e from the tube's axis, so
    every section of the tube between the riser and the fitting carries a bending moment P e (the vector sum of its y and z
    parts), and the riser carries P e_y in torsion.
  * Strength: 1/8 in. x 0.028 in. 316 tube, annealed (ASTM A269 minimum yield 205 MPa; shear yield 0.577 of it).
  * Binding: the tube is guided only by the fitting's Ø3.6 bore and the wall's Ø4 passage, L_g long together. A rigid body pulled
    a distance e from its guide jams once the guide's friction coefficient reaches L_g / (2 e), the drawer rule. The 1/8 in. tube
    is far from rigid, so it bends first; the rule says that a stiffer tube alone would not cure it.
  * The lever: a pin fixed on the stop bracket, a short arm whose fork bears on the key sleeve h above the tube's axis, and a long
    arm out to a knob in front of the chamber. The tube then takes only the seal's force, at h; the pivot takes the rest.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "cad"))
sys.path.insert(0, str(ROOT / "analysis" / "monitoring" / "fab"))
OUT = ROOT / "analysis" / "out" / "monitoring" / "mech"

LBF, IN = 4.44822, 25.4
# Parker ORD 5700 Figure 5-9, read at 25 % compression (lb per inch of rubbing length); straight lines through the origin
FC_25 = {70: 1.65, 80: 3.1, 90: 4.1}
LR_2006_IN = 0.39                      # Table 5-4: 2-006, rod groove, rubbing length (in.)
BREAKOUT = 3.0                         # section 5.11.1: break-out up to 3 x running
SY_316, SHEAR = 205.0, 0.577           # MPa, ASTM A269 annealed minimum; von Mises shear yield ratio
MU = (0.1, 0.2, 0.4)                   # 316 on 316 in the fitting's bore: greased to dry (dry 316 on 316 also galls)


def fc(shore, squeeze_pct):
    """f_c in lb/in, linear in squeeze, interpolated in hardness (FKM 75A sits between the 70 and 80 lines)."""
    s = sorted(FC_25)
    if shore <= s[0]:
        k = FC_25[s[0]]
    else:
        lo = max(h for h in s if h <= shore)
        hi = min(h for h in s if h >= shore)
        k = FC_25[lo] if hi == lo else FC_25[lo] + (FC_25[hi] - FC_25[lo]) * (shore - lo) / (hi - lo)
    return k * squeeze_pct / 25.0


def tube_section(od, wall):
    di = od - 2 * wall
    I = math.pi / 64 * (od ** 4 - di ** 4)
    return dict(I_mm4=I, Z_mm3=I / (od / 2), Zp_mm3=2 * I / (od / 2))


def main():
    import frame_features as FF
    import monitoring_parts as MP
    pg = MP.PURGE
    _, info, _ = FF.lw_features(None)
    ty, tz = info["purge_port"]["yz"]                                 # the tube's axis
    x_out, x_in = -FF.OUTER["x"], -FF.INNER["x"]                      # the wall's outer and inner faces
    fit_len = 22.0                                                    # the fitting's bored body (monitoring_parts: x_out - 22 .. x_out)
    L_g = fit_len + (x_in - x_out)                                    # guide length: the fitting's bore plus the wall's passage
    x_r = pg["slot_end_x"] - pg["sleeve_od"] / 2 - 0.05               # the riser's axis (as _lw)
    z_knob = sum(pg["valve_z"]) / 2                                   # the rod's axis: the valve's mid-height
    y_knob = (pg["knob_y"], pg["knob_y"] - 20.0)                      # the knob's two faces (Ø16 x 20 from knob_y forward)
    sec = tube_section(pg["od"], pg["wall"])
    M_y = SY_316 * sec["Z_mm3"]                                       # bending moment at first yield (N mm)
    T_y = SHEAR * SY_316 * sec["Zp_mm3"]                              # torque at first yield (N mm)

    # 1. the seal
    seal = []
    for shore in (70, 75, 80):
        for sq in (10, 15, 20, 25):
            f1 = fc(shore, sq) * LR_2006_IN * LBF
            seal.append(dict(shore=shore, squeeze_pct=sq, fc_lb_in=round(fc(shore, sq), 2), per_ring_N=round(f1, 2),
                             two_rings_N=round(2 * f1, 2), breakout_two_N=round(2 * f1 * BREAKOUT, 1)))
    band = [r for r in seal if (r["shore"], r["squeeze_pct"]) in ((70, 15), (80, 25))]
    run_lo, run_hi = band[0]["per_ring_N"], band[1]["two_rings_N"]
    brk_lo, brk_hi = round(run_lo * BREAKOUT, 1), round(run_hi * BREAKOUT, 1)

    # 2. the knob as drawn
    knob = []
    for yk in y_knob:
        ey, ez = abs(yk - ty), abs(z_knob - tz)
        e = math.hypot(ey, ez)
        knob.append(dict(knob_face_y=yk, e_y_mm=round(ey, 1), e_z_mm=round(ez, 1), e_mm=round(e, 1),
                         P_bend_yield_N=round(M_y / e, 2), P_torsion_yield_N=round(T_y / ey, 2),
                         mu_jam=round(L_g / (2 * e), 3)))
    P_yield = min(min(k["P_bend_yield_N"], k["P_torsion_yield_N"]) for k in knob)
    P_yield_max = max(min(k["P_bend_yield_N"], k["P_torsion_yield_N"]) for k in knob)
    stress_at = [dict(P_N=P, sigma_MPa=round(P * knob[0]["e_mm"] / sec["Z_mm3"], 0)) for P in (run_lo, run_hi, brk_hi)]

    # 3. the lever that would replace the rod (pivot on the stop bracket, in front of the riser)
    a, b = 31.0, 90.0                                                 # pivot to the sleeve, pivot to the knob (mm)
    h = 12.0                                                          # the fork's bearing on the sleeve above the tube's axis (mm)
    F = brk_hi                                                        # the most the seal asks for
    lever = dict(a_mm=a, b_mm=b, h_mm=h, knob_travel_mm=round(pg["stroke"] * b / a, 1), sweep_deg=round(math.degrees(2 * math.asin(pg["stroke"] / 2 / a)), 1),
                 knob_force_N=round(F * a / b, 1), pivot_load_N=round(F * (1 + a / b), 1),
                 tube_sigma_MPa=round(F * h / sec["Z_mm3"], 0), tube_SF=round(M_y / (F * h), 2),
                 friction_gain_dry=round(1 / (1 - 2 * max(MU) * h / L_g), 2),
                 fork_y_slip_mm=round(a * (1 - math.cos(math.asin(pg["stroke"] / 2 / a))), 2))

    res = dict(tube=dict(od_mm=pg["od"], wall_mm=pg["wall"], **{k: round(v, 3) for k, v in sec.items()}, M_yield_Nmm=round(M_y, 0),
                         T_yield_Nmm=round(T_y, 0)),
               axis_yz=[ty, tz], knob_centre_z=z_knob, riser_x=round(x_r, 2), guide_length_mm=L_g,
               seal=seal, seal_running_N=[run_lo, run_hi], seal_breakout_N=[brk_lo, brk_hi],
               knob=knob, P_yield_N=[round(P_yield, 2), round(P_yield_max, 2)], stress_at_seal_forces=stress_at, lever=lever,
               verdict=("fails: the tube yields at a smaller pull than the seal needs" if P_yield_max < run_hi else "passes"))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "purge_pull.json").write_text(json.dumps(res, indent=1))

    k0, k1 = knob
    L = ["# Pulling the LW purge tube out by its knob (decisions.md item 16)", "",
         "Generated by `analysis/monitoring/mech/purge_pull.py` on the drawn geometry (`cad/monitoring_parts.py`, `PURGE`). "
         "A hand calculation; the method and its sources are in the script's docstring.", "",
         f"**Verdict: the drawn pull does not work.** The knob is {k0['e_y_mm']:.0f}–{k1['e_y_mm']:.0f} mm in front of the tube's axis and "
         f"{k0['e_z_mm']:.0f} mm above it, so pulling it bends the 1/8 in. tube where it leaves the fitting, and twists the riser. The tube "
         f"yields at a pull of {P_yield:.1f}–{P_yield_max:.1f} N at the knob. The O-ring seal needs {run_lo:.1f}–{run_hi:.1f} N to keep "
         f"sliding (one or two rings) and {brk_lo:.0f}–{brk_hi:.0f} N to break free after standing, so only one lightly squeezed ring that is "
         "already moving stays under the yield pull. A stiffer tube alone would not cure "
         f"it: pulled that far off its {L_g:.0f} mm guide, the tube jams once the guide's friction coefficient reaches "
         f"{min(k['mu_jam'] for k in knob):.2f}–{max(k['mu_jam'] for k in knob):.2f}, and 316 sliding in a 316 bore is 0.1 greased to "
         "0.4 or more dry. The hand check's M3.6–M3.7 pass is a path check only; it carries no force.", "",
         "## 1. The seal (Parker ORD 5700, section 5.11)", "",
         "| Shore A | Squeeze | f_c (lb/in) | One ring, running (N) | Two rings, running (N) | Two rings, break-out ×3 (N) |",
         "|---:|---:|---:|---:|---:|---:|"]
    for r in seal:
        L.append(f"| {r['shore']} | {r['squeeze_pct']} % | {r['fc_lb_in']:.2f} | {r['per_ring_N']:.1f} | {r['two_rings_N']:.1f} | {r['breakout_two_N']:.0f} |")
    L += ["", f"FKM 75A sits between the 70 and 80 lines. Rubbing length {LR_2006_IN} in. (2-006 on a 1/8 in. rod, Table 5-4). "
          f"The band used below: one ring at 70 Shore A and 15 % ({run_lo:.1f} N) to two rings at 80 Shore A and 25 % ({run_hi:.1f} N) "
          f"running, and three times the upper end to break free ({brk_hi:.0f} N).", "",
          "## 2. The knob as drawn", "",
          f"Tube: Ø{pg['od']} × {pg['wall']} mm 316, Z = {sec['Z_mm3']:.2f} mm³, first yield at {M_y:.0f} N·mm in bending and "
          f"{T_y:.0f} N·mm in torsion. Tube axis y {ty}, z {tz}; the knob's rod at z {z_knob:.2f}; guide length {L_g:.0f} mm "
          f"(the fitting's bore {fit_len:.0f} mm and the wall's passage {x_in - x_out:.0f} mm).", "",
          "| Grip at the knob's | Offset y / z / total (mm) | Pull at first yield, bending (N) | Pull at first yield, riser torsion (N) | Jams at μ ≥ |",
          "|---|---|---:|---:|---:|"]
    for k, nm in zip(knob, ("back face", "front face")):
        L.append(f"| {nm} (y {k['knob_face_y']:.0f}) | {k['e_y_mm']:.0f} / {k['e_z_mm']:.0f} / {k['e_mm']:.0f} | {k['P_bend_yield_N']:.1f} | "
                 f"{k['P_torsion_yield_N']:.1f} | {k['mu_jam']:.2f} |")
    L += ["", "Elastic bending stress at the fitting's mouth at the seal's forces (grip at the back face): " +
          ", ".join(f"{s['sigma_MPa']:,.0f} MPa at {s['P_N']:.1f} N" for s in stress_at) + f", against {SY_316:.0f} MPa yield: "
          "past the first, the tube bends for good instead of sliding.", "",
          "## 3. A lever that would carry it (sized here, not drawn)", "",
          f"A pin fixed on the stop bracket in front of the riser; a short arm of {a:.0f} mm whose fork bears on the key sleeve "
          f"{h:.0f} mm above the tube's axis (the sleeve moved down to just above the bend); a long arm of {b:.0f} mm out to a knob in front "
          "of the chamber, about where the knob is now. The pivot carries the offset, so the tube takes only the seal's force, near its "
          "axis.", "",
          "| | |", "|---|---|",
          f"| Knob travel for the {pg['stroke']:.0f} mm stroke | {lever['knob_travel_mm']:.0f} mm, sideways, the opposite way to the tube ({lever['sweep_deg']:.0f}° of swing) |",
          f"| Knob force at the seal's highest break-out ({F:.0f} N) | {lever['knob_force_N']:.0f} N |",
          f"| Pivot load | {lever['pivot_load_N']:.0f} N |",
          f"| Tube bending at the fork's height | {lever['tube_sigma_MPa']:.0f} MPa, safety factor {lever['tube_SF']:.1f} on yield |",
          f"| Seal force multiplied by the guide's friction, dry (μ {max(MU)}) | ×{lever['friction_gain_dry']:.2f}: no jam |",
          f"| The fork's slip along the sleeve over the swing | {lever['fork_y_slip_mm']:.1f} mm |", "",
          "The depth stop stays the key sleeve against the slot's closed end, and the slot still keeps the riser upright. The pin, both "
          "arms and the knob's 29 mm sweep have to fit the 58 mm gap between the chamber and the side camera's hood and the space in "
          "front of it; that is not checked here. Drawing it means a new knob path for M3.6–M3.7, a sweep of the lever against the "
          "hood and the camera, and new BOM text (M0-12).", ""]
    (OUT / "purge_pull.md").write_text("\n".join(L))
    print(res["verdict"], "| P_yield", res["P_yield_N"], "| seal", res["seal_running_N"], brk_hi, "| lever", lever)


if __name__ == "__main__":
    main()
