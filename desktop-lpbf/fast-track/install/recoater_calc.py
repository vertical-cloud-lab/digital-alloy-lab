"""The recoater's breakaway cord flap, the brush seal over the stage, and the stall-force limit (issue 494; the
every-step video's beat 8.0080; reliability study rows R1-R3).

Every input carries its basis: 'source' (a datasheet, named), 'model' (the repo's CAD or another calculation, named)
or 'estimate'.

Run:  python desktop-lpbf/fast-track/install/recoater_calc.py     # writes install/out/recoater.json and
                                                                  # install/out/recoater-sketch.png
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
G = 9.81

# ---- the stage and the geometry (model: cad/ft_model.py T3, RC150; fab/parts.py mk28) ----
STAGE = dict(thrust_n=25.0, pitch_nm=4.0, speed_mm_s=104.0,
             basis="source: Zaber X-LSM datasheet as recorded in cad/ft_vendor.py (X-LSM100B: 25 N continuous "
                   "thrust, 4 N m pitch; the X-LSM150B is the same family with a longer channel)")
GEOM = dict(stage_y=106.0, bed_y=8.5, dz_cord_over_guide=30.0, cord_z=1.5, v_top_z=30.0, hopper_top_z=95.0,
            clamp_top_z=42.0, wall_t=0.79, clamp_t=4.0, blade_len=57.0,
            basis="model: cad/ft_model.py (RC150 y 106; T3 c y 8.5; hopper 30 x 57 x 95, V below z 30; the cord Ø3 "
                  "at z 1.5); fab/parts.py mk28 (304 walls 0.79 mm; MK-28c 4 x 57 up to z 42); "
                  "the 30 mm from the carriage's guide to the cord is an estimate (well block 40 on the deck, "
                  "carriage top 21 over the deck)")

# ---- the vibrator, which shakes the hopper while it doses at the park ----
VIB = dict(rpm=11000.0, weight_r_mm=9.0, weight_l_mm=7.2, rho_g_cm3=7.5,
           basis="source: parts.csv M3 (QFF-130DHVZ-12290: 11,000 rpm, an R9 x 7.2 eccentric weight); the weight's "
                 "density (brass or zinc alloy) and the half-cylinder shape are estimates")
HOPPER_MOVING_KG = (0.30, 0.45)   # estimate: hopper, arm, bracket and ~120 g of powder at ~1 g/cm3 loose

# ---- the flap (MK-28g, proposed) ----
FLAP = dict(hinge_z=66.0, magnet_z=33.0, stop_gap_mm=1.0, stub_above_hinge_mm=4.0, mass_g=(25.0, 30.0),
            centroid_below_hinge_mm=32.0, target_release_n=6.0,
            basis="proposal (this note): the clamp extended up wall A to z 70 and lightened with two windows, "
                  "hinged on two M2 pins at z 66, two magnets at z 33 on a 430 striker; mass from 6061 at "
                  "4 x 57 x 70 less the windows (estimate)")
SPREAD_DRAG_N = (0.1, 1.0)        # estimate: the cord leveling a dose of a few tenths of a gram on the plate
BRUSH_DRAG_N = (0.2, 2.0)         # estimate: two strip brushes parted by the 8 mm upright (measure on day 1)
ACCEL_N = 0.45 * 2.0              # estimate: the moving mass at 2 m/s2


def main() -> dict:
    g_ = GEOM
    # the vibrator's rotating force: a half-cylinder weight, centroid 4R/3pi off the shaft
    r = VIB["weight_r_mm"] / 1000.0
    m_w = 0.5 * math.pi * (VIB["weight_r_mm"] / 10) ** 2 * (VIB["weight_l_mm"] / 10) * VIB["rho_g_cm3"] / 1000.0
    e = 4 * r / (3 * math.pi)
    w = VIB["rpm"] * 2 * math.pi / 60
    f_vib = m_w * e * w ** 2
    acc = [f_vib / m for m in HOPPER_MOVING_KG]                # the hopper's acceleration amplitude (rigid, estimate)

    # the flap: release by rotation about the hinge
    L_c = FLAP["hinge_z"] - g_["cord_z"]                        # hinge to the cord's center
    d_m = FLAP["hinge_z"] - FLAP["magnet_z"]                    # hinge to the magnets
    n_need = FLAP["target_release_n"] * L_c / d_m               # magnet pull at the seated gap for the target
    # the vibrator's inertial moment on the flap about the hinge, against the magnets' holding moment
    m_flap = max(FLAP["mass_g"]) / 1000.0
    m_inertia = m_flap * max(acc) * FLAP["centroid_below_hinge_mm"] / 1000.0
    m_hold = n_need * d_m / 1000.0
    # the stop: the 4 mm stub above the hinge meets wall A across the 1 mm gap
    th_stop = math.degrees(math.asin(FLAP["stop_gap_mm"] / FLAP["stub_above_hinge_mm"]))
    lift = L_c * (1 - math.cos(math.radians(th_stop)))
    back = L_c * math.sin(math.radians(th_stop))

    # the stage: moments on the carriage from a force at the cord, at the stall and at a lowered limit
    dy = (g_["stage_y"] - g_["bed_y"]) / 1000.0
    dz = g_["dz_cord_over_guide"] / 1000.0
    limits = []
    for f in (STAGE["thrust_n"], 10.0, FLAP["target_release_n"]):
        limits.append(dict(force_n=f, yaw_nm=round(f * dy, 2), pitch_nm=round(f * dz, 2),
                           yaw_vs_pitch_rating=round(f * dy / STAGE["pitch_nm"], 2)))
    need_n = max(SPREAD_DRAG_N) + max(BRUSH_DRAG_N) + ACCEL_N
    R = dict(stage=STAGE, geom=GEOM, vib=dict(VIB, weight_g=round(m_w * 1000, 1), ecc_mm=round(e * 1000, 2),
                                                 force_n=round(f_vib, 1), hopper_acc_m_s2=[round(a) for a in acc]),
             flap=dict(FLAP, lever_cord_mm=L_c, lever_magnet_mm=d_m, magnet_pull_needed_n=round(n_need, 1),
                       vib_moment_nmm=round(m_inertia * 1000, 1), hold_moment_nmm=round(m_hold * 1000, 1),
                       hold_over_vib=round(m_hold / m_inertia, 1), stop_deg=round(th_stop, 1),
                       lift_at_stop_mm=round(lift, 2), back_at_stop_mm=round(back, 1),
                       release_over_spread_drag=round(FLAP["target_release_n"] / max(SPREAD_DRAG_N), 1)),
             stage_moments=limits,
             thrust_needed_n=dict(value=round(need_n, 1), parts=dict(spread=SPREAD_DRAG_N, brushes=BRUSH_DRAG_N,
                                                                     accel=ACCEL_N),
                                  basis="estimates; the stall limit proposed is 10 N, 2.6 x this"))
    OUT.mkdir(exist_ok=True)
    (OUT / "recoater.json").write_text(json.dumps(R, indent=1))
    sketch(R)
    print(f"vibrator: {m_w*1000:.1f} g at {e*1000:.2f} mm, {f_vib:.0f} N rotating; hopper {acc[0]:.0f}-{acc[1]:.0f} m/s2")
    print(f"flap: cord lever {L_c} mm, magnet lever {d_m} mm -> {n_need:.1f} N of magnet pull for "
          f"{FLAP['target_release_n']} N at the cord; hold/vibration {m_hold/m_inertia:.1f}; stop {th_stop:.1f} deg, "
          f"cord lifts {lift:.2f} mm and moves back {back:.1f} mm")
    for x in limits:
        print(f"stage at {x['force_n']} N: yaw {x['yaw_nm']} N m, pitch {x['pitch_nm']} N m "
              f"({x['yaw_vs_pitch_rating']:.0%} of the 4 N m pitch rating)")
    print(f"thrust a stroke needs: {need_n:.1f} N (estimate)")
    return R


def sketch(R):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle, Polygon, FancyArrowPatch

    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 6.6), gridspec_kw=dict(width_ratios=[1.0, 1.15]))
    INK, STEEL, ALU, MAG, CORD = "#333333", "#9aa5b1", "#c9d3dc", "#b2182b", "#2166ac"
    f = R["flap"]
    lab = dict(fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.6, color="#555555"))
    # --- (a) section through the hopper's wall A: x across (out of the hopper is left), z up from the powder plane
    a.add_patch(Rectangle((-0.79, 30), 0.79, 65, fc=STEEL, ec=INK, lw=0.8))                    # wall A, z 30..95
    a.add_patch(Polygon([(-0.79, 30), (0, 30), (13.5, 1.0), (12.7, 1.0)], closed=True, fc=STEEL, ec=INK, lw=0.8))
    a.text(2.0, 78, "wall A\n(304, 0.79)", fontsize=8, color=INK)
    a.text(9.0, 14, "V lip", fontsize=8, color=INK, rotation=-64)
    a.add_patch(Rectangle((-1.79, 29), 1.0, 8, fc="#7f8c8d", ec=INK, lw=0.6))                  # 430 striker
    fx0, fx1 = -1.79 - 4.0, -1.79
    hx, hz = (fx0 + fx1) / 2, f["hinge_z"]
    a.add_patch(Rectangle((fx0, 0.0), 4.0, 70.0, fc=ALU, ec=INK, lw=0.9))                      # the flap
    for z0, z1 in ((40, 58), (8, 26)):                                                          # windows
        a.add_patch(Rectangle((fx0 + 0.9, z0), 2.2, z1 - z0, fc="white", ec=INK, lw=0.5, ls="--"))
    a.add_patch(Circle((hx, 1.5), 1.5, fc=CORD, ec=INK, lw=0.6))                               # cord
    a.add_patch(Rectangle((fx1 - 1.2, 31.5), 1.2, 3.0, fc=MAG, ec=INK, lw=0.6))                # magnet
    a.add_patch(Circle((hx, hz), 1.5, fc="white", ec=INK, lw=0.9))                             # hinge sleeve
    a.plot([hx, 1.6], [hz, hz], color=INK, lw=1.4)                                              # M2 through the wall
    a.annotate("flap MK-28g: 6061, 4 x 57 x 70, two windows;\nreplaces MK-28c", (fx0, 68), (-62, 92), **lab)
    a.annotate("hinge (z 66): M2 x 8 SHCS from inside the hopper,\nØ3 sleeve, washer, nyloc nut", (hx - 1, hz),
               (-62, 78), **lab)
    a.annotate("2 magnets, Ø8 x 3 SmCo, bonded\nin the flap (z 33)", (fx1 - 0.6, 33), (-62, 44), **lab)
    a.annotate("430 striker 57 x 8 x 1.0,\nbonded to wall A (z 29-37)", (-1.3, 30), (-62, 28), **lab)
    a.annotate("silicone cord Ø3 in its slot\n(z 1.5, RTV), as MK-28c", (hx - 1.2, 1.5), (-62, 10), **lab)
    th = math.radians(f["stop_deg"])                                                          # swung to the stop
    pts = [(-2.0, 4.0), (2.0, 4.0), (2.0, -66.0), (-2.0, -66.0)]
    rot = [(hx + px * math.cos(th) + pz * math.sin(th), hz - px * math.sin(th) + pz * math.cos(th)) for px, pz in pts]
    a.add_patch(Polygon(rot, closed=True, fill=False, ec=CORD, lw=1.0, ls=":"))
    a.add_artist(FancyArrowPatch((hx - 1.0, 4.0), (hx - f["back_at_stop_mm"], 4.0 + f["lift_at_stop_mm"]),
                                 arrowstyle="-|>", mutation_scale=9, color=CORD, lw=1.0))
    a.axhline(0, color="#999999", lw=0.6, ls="--")
    a.text(14.5, 1.0, "powder\nplane", fontsize=7, color="#777777")
    a.text(-62, -11, f"A crash pushes the cord back (the stroke runs to +x, the right). The flap swings out to its "
           f"stop (about {f['stop_deg']:.0f}°, dotted),\nlifting the cord about {f['lift_at_stop_mm']:.0f} mm, then "
           f"falls back onto its magnets. Release: {f['target_release_n']:.0f} N at the cord, set with shims.",
           fontsize=7.5, color=CORD)
    a.set_xlim(-63, 20); a.set_ylim(-14, 100); a.set_aspect("equal"); a.axis("off")
    a.set_title("(a) Breakaway cord flap: section through wall A (mm)", fontsize=10)

    # --- (b) section across the stage shield MK-12 at the carriage: y across (the bed is left), z up from the shield
    b.add_patch(Polygon([(-25, 0), (-24, 0), (-24, 1), (-26, 1), (-26, -29), (-25, -29)], closed=True, fc=STEEL,
                        ec=INK, lw=0.8))                                                      # skirt and its rim
    b.add_patch(Rectangle((-12, 0), 37, 1.0, fc=STEEL, ec=INK, lw=0.8))                       # shield, yr-12..+25
    b.add_patch(Rectangle((-22.5, -29), 45, 21, fc="#f2e6c9", ec=INK, lw=0.6))                # stage channel
    b.text(8, -20, "X-LSM150B channel\n(45 wide)", fontsize=8, ha="center")
    b.add_patch(Rectangle((-22, -8), 40, 6, fc=ALU, ec=INK, lw=0.6))                          # foot on the carriage
    b.add_patch(Rectangle((-22, -2), 8, 24, fc=ALU, ec=INK, lw=0.8))                          # upright
    b.text(-18, 23.5, "carriage bracket's\nupright (8 thick)", fontsize=8, ha="center")
    b.add_patch(Rectangle((-5.5, 1.0), 6.4, 6.4, fc="#555555", ec=INK, lw=0.6))               # brush backing
    for k in range(6):                                                                          # bristles
        zz = 1.8 + k * 1.0
        b.plot([-5.5, -24.6], [zz, zz - 0.25 * k / 5], color="#2b2b2b", lw=0.6)
    b.annotate("strip brush on its side, 3/4 in. trim, conductive fill:\nbristles across the whole 12 mm slot, "
               "their tips\non the skirt's rim (the upright parts them)", (-3, 7.4), (-30, 32), **lab)
    b.annotate("MK-12 shield (304): slot yr-24 to yr-12", (12, 1.0), (4, 12), **lab)
    b.annotate("skirt and rim", (-25.5, -12), (-48, -6), **lab)
    b.text(-48, -40, "The brush's backing sits on the shield's top, 6 mm back from the slot, held in an aluminum "
           "angle riveted\nto the shield. It stands about 7 mm proud, so powder sliding on the shield can't reach "
           "the slot.\nIts drag on the upright is an estimate (0.2-2 N): measure it on day 1 from the stage's current.",
           fontsize=7.5)
    b.set_xlim(-50, 30); b.set_ylim(-44, 42); b.set_aspect("equal"); b.axis("off")
    b.set_title("(b) Brush-sealed slot over the recoater stage: section across y (mm)", fontsize=10)
    fig.suptitle("FT-1 recoater: breakaway cord flap and stage cover (issue 494; a proposal, not yet in the CAD)",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / "recoater-sketch.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
