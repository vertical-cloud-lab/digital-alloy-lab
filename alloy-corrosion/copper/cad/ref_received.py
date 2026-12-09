"""The reference that arrived (B19, 2026-12-09) against the bent cap, and how the Pt coil is held on the v2 carrier.

Ben measured the electrode on #264 (2026-12-09), each leg from its end to the outer edge of the other leg:
- the leg the silver wire leaves from: 16 mm. We asked for 6 mm (5 to 7);
- the tip leg, under the red cap: 9 mm. We asked for 17.0 +/- 0.5 mm.

This script puts that electrode in the cap with ref_bent90.py's own geometry and checks:
- A: seated in electrode_cap_bent90's slot, as the cap is drawn. Where the tip ends up, against the liquid's top;
- B: with its tip 3.0 mm above the metal, where the cap needs it. What the 16 mm leg then runs through;
- C: the highest the tip can be with the leg clear of the carrier's plug.

Ben also asked (same comment) what keeps the Pt coil on the carrier. The second half measures the v2 carrier's hold:
what holds the coil in each direction, the room a tail would need to hook a leg, and the coil's own stiffness.

Writes ref_received.json and ref-received.png. CadQuery 2.8, matplotlib.

    python ref_received.py        # about 30 s
"""

from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

import cadquery as cq
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("ref_bent90", HERE / "ref_bent90.py")
b90 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b90)
cc, P = b90.cc, b90.P
cyl, boxs = cc.cyl, cc.boxs

RECEIVED = {"tip_leg": 9.0, "leg": 16.0, "how": "Ben on #264, 2026-12-09: each leg from its end to the outer edge of the other leg",
            "label": "LF-2-22-BENT, 2 mm OD, 22 mm Barrel"}
ASKED = b90.CUSTOM                                    # tip leg 17.0 +/- 0.5, other leg 6 (5 to 7)
LIQUID_TOP_W = json.loads((HERE / "carrier_check.json").read_text())["liquid_top_w"]["v2"]   # 5.18: cap seated on 150 uL
CARRIER = json.loads((HERE / "carrier_check.json").read_text())["fits"]["v2"]
STEP_TOP_W = 2.0                                      # the v2 lid's ledge under the bore (../../bom/cad/cad_build_parts.py)
G_PT, RHO_PT = 61.0e3, 21.45e-3                       # N/mm2 (shear modulus) and g/mm3, platinum


def vol(a, b):
    try:
        return round(a.intersect(b).Volume(), 3)
    except Exception:
        return None


def w(z_c):
    """C z (cap seated) to height above the metal."""
    return round(z_c + P["lid_top"], 3)


def reference_checks():
    p = P
    D = p["ref_d"]
    ref_b, _, g_b = b90.bent_ref(RECEIVED["tip_leg"], RECEIVED["leg"])          # B: tip at 3.0 above the metal, leg toward -x
    g_c = b90.bent_ref(ASKED["tip_leg"], ASKED["leg"])[2]
    cap_b90, floor = b90.cap_bent(g_c["z_centreline"], g_c["x_leg_end"])        # electrode_cap_bent90 as drawn
    up = g_c["z_bottom"] - g_b["z_bottom"]                                      # A: the leg down on the slot's floor
    ref_a = ref_b.translate(cq.Vector(0, 0, up))
    cap0 = cc.cap_body("clearance")[0]
    carrier = cc.electrode_carrier()
    _, _, coil, pins, _ = cc.electrodes()
    lid = cc.well_lid().translate(cq.Vector(0, 0, -p["lid_top"]))
    ref_b_y = ref_b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90.0)        # B with the leg toward -y, between the pins
    plug_top = p["ceiling_z"] + p["socket_h"]
    tip_a = b90.TIP_C + up
    r_end = -g_b["x_leg_end"]
    out = {
        "received": RECEIVED,
        "asked_for": {"tip_leg_mm": ASKED["tip_leg"], "tol_mm": ASKED["tol"], "other_leg_mm": ASKED["leg"], "other_leg_range_mm": [5.0, 7.0]},
        "liquid_top_above_metal_mm": LIQUID_TOP_W,
        "A_in_the_bent_cap": {
            "how": "the leg down on electrode_cap_bent90's slot floor, which is what sets the tip's height",
            "leg_C_z": [round(g_b["z_bottom"] + up, 2), round(g_b["z_top"] + up, 2)],
            "tip_above_metal_mm": w(tip_a),
            "tip_above_liquid_top_mm": round(w(tip_a) - LIQUID_TOP_W, 2),
            "leg_end_from_axis_mm": round(r_end, 2),
            "slot_ends_at_mm": round(-(g_c["x_leg_end"] - 1.0), 2),
            "leg_past_the_flange_mm": round(r_end - p["flange_d"] / 2, 2),
            "leg_vs_bent_cap_mm3": vol(ref_a, cap_b90),
            "below_magnet_face_mm": [round(p["cap_top"] - (g_b["z_top"] + up), 2), round(p["cap_top"] - (g_b["z_bottom"] + up), 2)],
            "note": "0.2-6 mm under the magnet face is the capper's IR beam band (ref_bent90.json)",
        },
        "B_tip_at_3mm": {
            "leg_C_z": [round(g_b["z_bottom"], 2), round(g_b["z_top"], 2)],
            "boss_top_C_z": p["boss_h"], "cap_ceiling_C_z": p["ceiling_z"], "carrier_plug_C_z": [p["ceiling_z"], plug_top],
            "leg_end_from_axis_mm": round(r_end, 2),
            "past_the_cap_body_mm": round(r_end - p["cap_d"] / 2, 2),
            "overlap_mm3_leg_toward_minus_x": {"cap": vol(ref_b, cap0), "carrier": vol(ref_b, carrier), "spring_pins": vol(ref_b, pins),
                                               "lid": vol(ref_b, lid), "coil": vol(ref_b, coil)},
            "overlap_mm3_leg_toward_minus_y": {"cap": vol(ref_b_y, cap0), "carrier": vol(ref_b_y, carrier), "spring_pins": vol(ref_b_y, pins),
                                               "lid": vol(ref_b_y, lid), "coil": vol(ref_b_y, coil)},
            "gap_leg_to_boss_top_mm": round(g_b["z_bottom"] - p["boss_h"], 3),
        },
        "C_highest_tip_with_the_leg_over_the_plug": {
            "leg_bottom_C_z": plug_top, "tip_above_metal_mm": w(plug_top + D - RECEIVED["tip_leg"]),
            "tip_above_liquid_top_mm": round(w(plug_top + D - RECEIVED["tip_leg"]) - LIQUID_TOP_W, 2),
            "note": "with no plastic at all between the leg and the plug's top",
        },
        "tip_legs_the_bent_cap_takes_mm": {"for_tip_2.5_to_3.5_above_metal": [round(g_c["z_top"] + p["lid_top"] - 3.5, 2),
                                                                             round(g_c["z_top"] + p["lid_top"] - 2.5, 2)],
                                           "longest_under_the_disc": round(floor - b90.TIP_C, 2)},
    }
    return out, dict(ref_a=ref_a, ref_b=ref_b, cap_b90=cap_b90, cap0=cap0, carrier=carrier, coil=coil, pins=pins, lid=lid,
                     g_b=g_b, up=up)


def coil_checks():
    p = P
    d, Dm, n = p["coil_wire"], 2 * p["coil_r"], len(p["coil_z_w"])
    k = G_PT * d ** 4 / (8 * Dm ** 3 * n)                     # N/mm, the five turns as a close-wound spring
    mass = n * math.pi * Dm * math.pi / 4 * d ** 2 * RHO_PT   # g, the turns only
    gap_half = 60.0 - p["leg_half"]                           # the 0 deg gap, each side of the lead
    bottom_w = p["coil_z_w"][0] - d / 2
    return {
        "held_up_by": "the 45 deg seats, on the top turn (W z 4.0-4.4)",
        "held_sideways_by": f"the three legs, {CARRIER['coil_clearance_along_the_legs_mm']} mm a side",
        "held_down_by": "the lead only: taut through the carrier's and the cap's 0.6 mm holes, soldered at the recess floor",
        "room_for_a_tail_mm": {"between_the_coil_and_a_leg": CARRIER["coil_clearance_along_the_legs_mm"],
                               "under_a_leg_to_the_v2_lid_ledge": CARRIER["gap_mm"]["ledge"], "wire": d,
                               "verdict": "a 0.25 mm tail can't pass inside a leg or under one, so the coil can't be tied to a v2 leg"},
        "lead_gap_deg_each_side": gap_half,
        "lead_gap_clear_mm_at_coil_r": CARRIER["lead"]["clear_mm_at_r_2.625"],
        "coil_bottom_above_metal_mm": round(bottom_w, 3),
        "legs_end_above_metal_mm": p["leg_bottom_w"],
        "coil_bottom_above_legs_end_mm": round(bottom_w - p["leg_bottom_w"], 3),
        "coil_turns_mass_g": round(mass, 3), "coil_weight_mN": round(mass * 9.81, 2),
        "coil_axial_stiffness_N_per_mm": round(k, 4),
        "sag_mm_per_mN_hanging_from_the_lead_alone": round(1e-3 / k, 3),
        "note": "k = G d^4 / (8 D^3 n), G 61 GPa for Pt, D the mean diameter 5.25 mm, n 5: the coil as a spring pulled at its bottom turn",
    }


def draw(ax, items, xlim, zlim, title):
    for shape, col, z in items:
        polys = b90.section_polys(shape)
        if polys:
            ax.add_collection(PolyCollection(polys, facecolors=col, edgecolors=col, linewidths=0.3, zorder=z))
    ax.set_xlim(*xlim)
    ax.set_ylim(*zlim)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=9.5, loc="left")
    ax.tick_params(labelsize=7)
    ax.grid(alpha=0.25, lw=0.5)


def main():
    p = P
    ref, s = reference_checks()
    coil = coil_checks()
    out = {"reference": ref, "coil_on_the_v2_carrier": coil,
           "frame": "C: cap frame, origin at the centre of the skirt underside, z up; seated, the metal is at C z -6. Sections at y 0"}
    (HERE / "ref_received.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))

    C = {"cap": "#c9c4b6", "lid": "#b9cfe0", "ref": "#e8dcc0", "carrier": "#d9d3c3", "coil": "#7a7f86", "pin": "#c9a227",
         "water": "#dceefa", "bad": "#d1495b", "tail": "#2a6f97"}
    r_b = p["bore_d"] / 2
    lt_c = LIQUID_TOP_W - p["lid_top"]

    def water(ax):
        ax.add_patch(plt.Rectangle((-r_b, -p["lid_top"] + p["throat_top"]), 2 * r_b, LIQUID_TOP_W - p["throat_top"],
                                   color=C["water"], zorder=0, lw=0))
        ax.axhline(lt_c, color="#4a90c2", lw=0.6, ls=":")

    fig = plt.figure(figsize=(14.0, 9.4), layout="constrained")
    gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.25], width_ratios=[1.0, 1.0, 0.62])
    axa, axb, axc = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, :])
    axt = fig.add_subplot(gs[0, 2])
    common = [(s["lid"], C["lid"], 1), (s["carrier"], C["carrier"], 3), (s["coil"], C["coil"], 4), (s["pins"], C["pin"], 4)]

    A = ref["A_in_the_bent_cap"]
    water(axa)
    draw(axa, [(s["cap_b90"], C["cap"], 2)] + common + [(s["ref_a"], C["bad"], 6)], (-17, 27), (-8, 21),
         "A. In the bent cap, its leg on the slot's floor")
    axa.annotate(f"tip {A['tip_above_metal_mm']:.0f} mm above the metal,\n{A['tip_above_liquid_top_mm']:.1f} mm above the liquid",
                 xy=(0.3, b90.TIP_C + s["up"]), xytext=(15.0, 3.5), fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.5, color="#555"))
    axa.annotate(f"16 mm leg: {A['leg_past_the_flange_mm']:.0f} mm past the flange,\nthrough the cap beyond the 7 mm slot",
                 xy=(-14.6, 14.0), xytext=(-16.5, 18.0), fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.5, color="#555"))
    axa.text(15.0, lt_c - 1.6, "liquid's top (dotted)", fontsize=7, color="#4a90c2")
    axa.text(15.0, -6.4, "metal at C z -6", fontsize=7)

    B = ref["B_tip_at_3mm"]
    water(axb)
    draw(axb, [(s["cap0"], C["cap"], 2)] + common + [(s["ref_b"], C["bad"], 6)], (-17, 27), (-8, 21),
         "B. Its tip 3.0 mm above the metal, where it belongs")
    axb.annotate(f"the leg runs through the\ncarrier's plug and the -x\nspring pin, then {B['past_the_cap_body_mm']:.1f} mm out\n"
                 "of the cap's side. Turned\nto -y it misses the pin,\nnot the rest",
                 xy=(-6.0, 5.6), xytext=(15.0, 9.5), fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.5, color="#555"))
    axb.annotate("tip 3.0 mm above the metal", xy=(0.3, b90.TIP_C), xytext=(15.0, -4.5), fontsize=7.5,
                 arrowprops=dict(arrowstyle="-", lw=0.5, color="#555"))
    axb.annotate("the leg lies right on\nthe lid's boss top", xy=(6.0, 4.0), xytext=(15.0, 3.0), fontsize=7.5,
                 arrowprops=dict(arrowstyle="-", lw=0.5, color="#555"))

    # C: the coil on the v2 carrier, x-z section at y 0: the lead's gap at +x, a leg at -x
    lid_w = cc.well_lid()
    ledge = cyl(p["bore_d"], p["throat_top"], STEP_TOP_W).cut(cyl(4.0, 0, 3))
    to_w = lambda sh: sh.translate(cq.Vector(0, 0, p["lid_top"]))
    zt = p["coil_z_w"][-1]
    tail = cyl(p["coil_wire"], p["coil_z_w"][0], zt + 0.35, p["coil_r"] + p["coil_wire"], 0.0)
    twist = cyl(0.55, zt + 0.25, zt + 1.35, p["coil_r"] + 0.12, 0.0)
    _, ref_straight, coil_s, _, _ = cc.electrodes()
    items = [(lid_w.intersect(boxs(-5.0, -5.0, -1.0, 5.0, 5.0, 11.0)), C["lid"], 1), (ledge, C["lid"], 1), (to_w(s["carrier"]), C["carrier"], 3), (to_w(coil_s), C["coil"], 4),
             (to_w(ref_straight), C["ref"], 2), (tail, C["tail"], 5), (twist, C["tail"], 5)]
    axc.add_patch(plt.Rectangle((-r_b, p["throat_top"]), 2 * r_b, LIQUID_TOP_W - p["throat_top"], color=C["water"], zorder=0, lw=0))
    draw(axc, items, (-13.5, 13.5), (0.0, 10.6), "C. The Pt coil on the v2 carrier (cut through the lead's gap at +x and the leg at -x)")
    k = dict(fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.5, color="#555"))
    axc.annotate("45° seat: stops the\ncoil going up", xy=(-2.65, 4.15), xytext=(-13.2, 5.4), **k)
    axc.annotate(f"{coil['room_for_a_tail_mm']['between_the_coil_and_a_leg']} mm between coil and leg:\nno room to tie a tail round it",
                 xy=(-2.78, 3.2), xytext=(-13.2, 7.6), **k)
    axc.annotate(f"{coil['room_for_a_tail_mm']['under_a_leg_to_the_v2_lid_ledge']} mm under the leg to the lid's\nledge: "
                 "a 0.25 mm tail won't fit", xy=(-3.05, 2.1), xytext=(-13.2, 1.0), **k)
    axc.annotate("the lead: the only thing that\nstops the coil sliding down.\nHook it at the top of the cap's\nhole, then solder it taut",
                 xy=(p["coil_r"], 8.0), xytext=(6.0, 7.6), **k)
    axc.annotate("new: the bottom end, brought\nup the outside of the coil and\ntwisted round the lead, so\nthe coil can't stretch down",
                 xy=(p["coil_r"] + 0.3, zt + 0.8), xytext=(6.0, 3.9), **k)
    axc.annotate(f"coil's bottom {coil['coil_bottom_above_metal_mm']:.2f} above the metal,\nlevel with the legs' ends (2.2)",
                 xy=(2.4, 2.25), xytext=(6.0, 1.0), **k)
    axc.set_xlabel("x (mm)", fontsize=8)
    axc.set_ylabel("above the metal (mm), cap seated", fontsize=8)

    axt.axis("off")
    rows = [("", "asked for", "arrived"),
            ("tip leg (red cap)", f"{ASKED['tip_leg']:.1f} ± {ASKED['tol']:.1f}", f"{RECEIVED['tip_leg']:.0f}"),
            ("wire leg", "6 (5–7)", f"{RECEIVED['leg']:.0f}"),
            ("tip above metal, bent cap", "2.5–3.5", f"{A['tip_above_metal_mm']:.0f}"),
            ("liquid's top", f"{LIQUID_TOP_W:.1f}", f"{LIQUID_TOP_W:.1f}")]
    tb = axt.table(cellText=[r[1:] for r in rows[1:]], rowLabels=[r[0] for r in rows[1:]], colLabels=list(rows[0][1:]),
                   loc="upper center", cellLoc="center", colWidths=[0.32, 0.32])
    tb.auto_set_font_size(False)
    tb.set_fontsize(8)
    tb.scale(1.0, 1.5)
    axt.set_title("B19's legs, mm (each to the other leg's outer edge)", fontsize=9.5, loc="left")
    axt.text(0.0, 0.22, "Highest tip with the leg clear of the carrier's\nplug: "
             f"{ref['C_highest_tip_with_the_leg_over_the_plug']['tip_above_metal_mm']:.1f} mm, still "
             f"{ref['C_highest_tip_with_the_leg_over_the_plug']['tip_above_liquid_top_mm']:.1f} mm above the liquid.\n"
             "The bent cap takes a tip leg of "
             f"{ref['tip_legs_the_bent_cap_takes_mm']['for_tip_2.5_to_3.5_above_metal'][0]:.1f}–"
             f"{ref['tip_legs_the_bent_cap_takes_mm']['for_tip_2.5_to_3.5_above_metal'][1]:.1f} mm.",
             fontsize=8, va="top", transform=axt.transAxes)

    fig.suptitle("B19 as it arrived, in the cap; and what holds the Pt coil on the v2 carrier (sections at y = 0)", fontsize=11)
    fig.savefig(HERE / "ref-received.png", dpi=130, bbox_inches="tight")
    print("wrote ref-received.png")


if __name__ == "__main__":
    main()
