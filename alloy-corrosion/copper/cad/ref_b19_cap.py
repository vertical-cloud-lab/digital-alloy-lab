"""The cap for the bent reference that came on 2026-12-14 (B19's replacement), drawn to Ben's measurements.

Ben measured it on #264 (2026-12-14): the tip leg (the reference end, under the red cap) is 16 mm, from the tip to
the outer edge of the other leg, and the leg the silver wire leaves from is 6.7 mm, from the outer edge of the tip
leg to where the wire comes out. electrode_cap_bent90 as drawn on 2026-11-11 (ref_bent90.py) wanted 17.0 +- 0.5 mm
and 6 mm (7 at most). The wire leg fits its slot; the tip leg is 1 mm short, so in that cap the tip would sit 4.0 mm
above the metal, not 3.0. This script redraws the cap for the electrode as it is:

- the leg's seat goes 1.0 mm lower, so the 16 mm tip leg puts the tip 3.0 mm above the metal again;
- the slot reaches 1 mm past the 6.7 mm leg's end, so it takes a wire leg up to 7.7 mm;
- under the bend, the slot is 1.5 mm deeper from the seat to the reference bore, so a bend looser than the
  photo's (up to 2.5 mm on the centreline, 3.5 mm outside) still lets the leg down onto its seat;
- past the seat, the floor drops 0.5 mm, so a leg bent a few degrees short of 90 deg rests on its root, not its
  end, and the tip stays where the 16 mm puts it.
Every new cut opens upward into the slot, so the cap still prints skirt down with no support in the slot.

Writes electrode_cap_bent90.step/.stl (this cap; it replaces the 2026-11-11 one, which no electrode fits),
ag_agcl_ref_bent90.step/.stl (the electrode as measured, seated, with a 0.5 mm wire), ref_b19_cap.json (the
checks) and ref-b19-cap.png. ref_bent90.py keeps the 2026-11-11 cap for the record, and ref_received.py the first
B19 (2026-12-09) against it. CadQuery 2.8, matplotlib.

    python ref_b19_cap.py        # about 40 s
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


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


b90 = _load("ref_bent90")
cc = b90.cc
P = cc.P
cyl, boxs = cc.cyl, cc.boxs
D = b90.D                    # 2.0 mm barrel
TIP_C = b90.TIP_C            # the tip 3.0 mm above the metal (C z -3.0)
SLOT_W = b90.SLOT_W          # 2.2 mm slot for the 2.0 mm leg

# Ben on #264, 2026-12-14: each leg from its end to the other leg's outer edge
MEASURED = {"tip_leg": 16.0, "leg": 6.7, "who": "Ben, calipers",
            "comment": "https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264 (2026-12-14)",
            "how": "tip leg: the tip to the outer edge of the wire leg; wire leg: the outer edge of the tip leg to "
                   "where the wire comes out (the method asked for on 2026-12-14)"}
ASKED = {"tip_leg": 17.0, "tol": 0.5, "leg": 6.0}

SLOT_PAST_END = 1.0          # the slot reaches this far past the leg's end: room for a wire leg up to 7.7 mm
SEAT = (-4.0, -2.6)          # x range of the seat the leg's straight underside rests on
BEND_RELIEF_DEPTH = 1.5      # under the bend, from the seat's inner edge to the slot's +x end
DROP = 0.5                   # the floor past the seat, under the leg's end
RC_RANGE = (1.05, 1.2, 1.8, 2.5)  # bend centreline radii checked: a sharp inside corner (1.05) to looser than the photo's
LIQUID_TOP_W = json.loads((HERE / "carrier_check.json").read_text())["liquid_top_w"]["v2"]   # 5.18, 150 uL, v2 carrier
PETG_G_CM3 = 1.27


def geometry(tip_leg, leg):
    z_h = TIP_C + tip_leg - D / 2           # the leg's centreline when seated
    return {"z_centreline": z_h, "z_seat": z_h - D / 2, "z_top": z_h + D / 2, "x_leg_end": D / 2 - leg,
            "x_slot_end": D / 2 - leg - SLOT_PAST_END}


def cap_for(tip_leg, leg):
    """electrode_cap with a slot for a bent leg of these lengths, toward -x (the reference pin's side)."""
    cap, floor, _ = cc.cap_body("clearance")
    g = geometry(tip_leg, leg)
    zs, x0 = g["z_seat"], g["x_slot_end"]
    x1 = D / 2 + 0.1
    slot = boxs(x0, -SLOT_W / 2, zs, x1, SLOT_W / 2, floor + 0.01)
    bend = boxs(SEAT[1], -SLOT_W / 2, zs - BEND_RELIEF_DEPTH, x1, SLOT_W / 2, zs + 0.01)
    drop = boxs(x0, -SLOT_W / 2, zs - DROP, SEAT[0], SLOT_W / 2, zs + 0.01)
    wire = boxs(-P["pin_r"], -0.6, g["z_centreline"] - 0.6, x0 + 0.1, 0.6, floor + 0.01)   # the -x groove, deepened
    cuts = {"slot": slot, "bend": bend, "drop": drop, "wire": wire}
    return cap.cut(cc.union(slot, bend, drop, wire)).clean(), cuts, floor, g


def electrode(tip_leg, leg, rc):
    """The bent electrode seated (tip at C z -3.0), with its bend at centreline radius rc."""
    old = b90.RC
    b90.RC = rc
    try:
        body, _, g = b90.bent_ref(tip_leg, leg)
    finally:
        b90.RC = old
    return body, g


def main():
    p = P
    lid = cc.well_lid().translate(cq.Vector(0, 0, -p["lid_top"]))
    pads, _, _ = cc.lid_extras()
    f_oring = cc.face_oring()[0].translate(cq.Vector(0, 0, -p["lid_top"]))
    cpn = cc.coupon().translate(cq.Vector(0, 0, -p["lid_top"]))
    cap0, _, _ = cc.cap_body("clearance")
    carrier = cc.electrode_carrier()
    disc, _, coil, pins, _ = cc.electrodes()

    t, L = MEASURED["tip_leg"], MEASURED["leg"]
    cap, cuts, floor, g = cap_for(t, L)
    ref, _ = electrode(t, L, b90.RC)
    wire = b90.silver_wire(g["z_centreline"], g["x_leg_end"])
    cq.exporters.export(cq.Workplane().add(cap), str(HERE / "electrode_cap_bent90.step"))
    cq.exporters.export(cq.Workplane().add(cap), str(HERE / "electrode_cap_bent90.stl"), tolerance=0.02, angularTolerance=0.25)
    ref_w = cc.union(ref, wire)
    cq.exporters.export(cq.Workplane().add(ref_w), str(HERE / "ag_agcl_ref_bent90.step"))
    cq.exporters.export(cq.Workplane().add(ref_w), str(HERE / "ag_agcl_ref_bent90.stl"), tolerance=0.01, angularTolerance=0.2)

    # ---- the 2026-11-11 cap, for comparison: where this electrode's tip would sit in it
    g_old = b90.bent_ref(ASKED["tip_leg"], ASKED["leg"])[2]
    old_seat = g_old["z_bottom"]

    slot_all = cc.union(cuts["slot"], cuts["bend"], cuts["drop"])
    coil_hole = cyl(0.6, p["ceiling_z"], floor, p["coil_r"], 0.0)
    pin_hole = cyl(1.6, p["pin_top_c"], floor, -p["pin_r"], 0.0)
    socket_top = p["ceiling_z"] + p["socket_h"]
    r_out = p["cap_d"] / 2

    bends = {}
    for rc in RC_RANGE:
        e, _ = electrode(t, L, rc)
        bends[f"{rc:g}"] = {"outside_radius_mm": round(rc + D / 2, 1),
                              "interference_mm3": {"cap": b90.vol(e, cap), "carrier": b90.vol(e, carrier), "disc": b90.vol(e, disc),
                                                   "coil": b90.vol(e, coil), "lid": b90.vol(e, lid)},
                              "to_cap_mm": round(e.distance(cap), 3)}
    # a bend short of 90 deg tips the leg's end down: it rests on the seat's outer edge until its end meets the drop
    lever_end = SEAT[0] - g["x_leg_end"]
    lever_root = -SEAT[0] - D / 2
    rot = {
        "leg_end_past_seat_mm": round(lever_end, 2),
        "most_deg_short_of_90_before_the_end_touches": round(math.degrees(math.atan(DROP / lever_end)), 1),
        "tip_rises_mm_per_deg_short_of_90": round(lever_root * math.tan(math.radians(1)), 3),
        "most_deg_past_90_before_the_end_touches_the_disc": round(math.degrees(math.atan((floor - g["z_top"]) / (SEAT[1] - g["x_leg_end"]))), 1),
    }
    tip_w = lambda tl: round(g["z_top"] - tl + p["lid_top"], 2)
    out = {
        "measured": MEASURED,
        "asked_for": ASKED,
        "in_the_2026_11_11_cap": {"seat_C_z": round(old_seat, 3), "tip_above_metal_mm": round(old_seat + D - t + p["lid_top"], 2),
                                  "liquid_over_the_tip_mm": round(LIQUID_TOP_W - (old_seat + D - t + p["lid_top"]), 2),
                                  "wire_leg_fits_its_slot": g_old["x_leg_end"] - 1.0 <= g["x_leg_end"]},
        "seated_C_mm": {k: round(v, 3) for k, v in g.items()},
        "tip_above_metal_mm": tip_w(t),
        "tip_above_metal_if_tip_leg_is_mm": {f"{v:.1f}": tip_w(v) for v in (t - 1.0, t - 0.5, t + 0.5, t + 1.0)},
        "liquid_top_above_metal_mm": round(LIQUID_TOP_W, 2),
        "liquid_over_the_tip_mm": round(LIQUID_TOP_W - tip_w(t), 2),
        "wire_leg_the_slot_takes_mm": round(D / 2 - g["x_slot_end"], 2),
        "leg_top_below_recess_floor_mm": round(floor - g["z_top"], 3),
        "leg_top_below_disc_mm": round(floor + p["glue_t"] - g["z_top"], 3),
        "wire_from_leg_end_to_pin_hole_mouth_mm": round(g["x_leg_end"] - (-p["pin_r"] + 0.8), 2),
        "slot": {"width": SLOT_W, "x": [round(g["x_slot_end"], 2), round(D / 2 + 0.1, 2)], "seat_x": list(SEAT),
                 "seat_C_z": round(g["z_seat"], 3), "seat_below_recess_floor": round(floor - g["z_seat"], 3),
                 "seat_lower_than_2026_11_11_mm": round(old_seat - g["z_seat"], 3),
                 "bend_relief": {"x": [SEAT[1], round(D / 2 + 0.1, 2)], "C_z_floor": round(g["z_seat"] - BEND_RELIEF_DEPTH, 3)},
                 "drop": {"x": [round(g["x_slot_end"], 2), SEAT[0]], "C_z_floor": round(g["z_seat"] - DROP, 3)},
                 "wire_groove_C_z_floor": round(g["z_centreline"] - 0.6, 3)},
        "walls_mm": {"slot_to_coil_lead_hole": round(slot_all.distance(coil_hole), 3),
                     "slot_to_minus_x_pin_hole": round(slot_all.distance(pin_hole), 3),
                     "wire_groove_floor_above_minus_x_pin_hole_bottom": round(g["z_centreline"] - 0.6 - p["pin_top_c"], 3),
                     "bend_relief_to_carrier_socket_top": round(g["z_seat"] - BEND_RELIEF_DEPTH - socket_top, 3),
                     "slot_to_cap_side": round(r_out - max(abs(g["x_slot_end"]), D / 2 + 0.1), 3)},
        "bend_radius_check": bends,
        "bend_angle_check": rot,
        "clearances_mm": {"reference_to_coil": round(ref.distance(coil), 3), "reference_to_disc": round(ref.distance(disc), 3),
                          "wire_to_disc": round(wire.distance(disc), 3), "reference_to_carrier": round(ref.distance(carrier), 3)},
        "interference_mm3": {"reference_vs_cap": b90.vol(ref, cap), "reference_vs_carrier": b90.vol(ref, carrier),
                             "reference_vs_disc": b90.vol(ref, disc), "reference_vs_coil": b90.vol(ref, coil),
                             "reference_vs_lid": b90.vol(ref, lid), "wire_vs_cap": b90.vol(wire, cap), "wire_vs_disc": b90.vol(wire, disc),
                             "carrier_vs_cap": b90.vol(carrier, cap), "coil_vs_cap": b90.vol(coil, cap)},
        "cap": {"volume_mm3": round(cap.Volume(), 1), "removed_vs_electrode_cap_mm3": round(cap0.Volume() - cap.Volume(), 2),
                "mass_g_petg_solid": round(cap.Volume() * PETG_G_CM3 / 1000, 2),
                "solids": len(cq.Workplane().add(cap).solids().vals()),
                "disc_glue_area_lost_pct": round(100 * ((D / 2 + 0.1 - g["x_slot_end"]) * SLOT_W
                                                         + (g["x_slot_end"] + p["pin_r"]) * 1.2) / (math.pi / 4 * p["recess_d"] ** 2), 1),
                "prints": "skirt down, as electrode_cap: every new cut opens upward into the slot"},
        "frame": "C: cap frame, origin at the centre of the skirt underside, z up; seated on a lid, C = W + (0, 0, 6); the metal is at C z -6",
    }
    for rc, b in bends.items():
        assert all(v == 0.0 for v in b["interference_mm3"].values()), (rc, b)
    assert all(v == 0.0 for v in out["interference_mm3"].values()), out["interference_mm3"]
    assert out["cap"]["solids"] == 1
    (HERE / "ref_b19_cap.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))

    # ---- figure
    C = {"cap": "#c9c4b6", "lid": "#b9cfe0", "coupon": "#c58b5a", "ref": "#e8dcc0", "ref_edge": "#8a7a55", "pin": "#c9a227",
         "disc": "#7d8187", "coil": "#9aa0a6", "carrier": "#d9d3c3", "wire": "#a8a9ad", "pads": "#b87333", "water": "#dceefa",
         "oring": "#5a3d2b"}

    def sec(ax, shape, col, z, ec=None):
        polys = b90.section_polys(shape)
        if polys:
            ax.add_collection(PolyCollection(polys, facecolors=col, edgecolors=ec or col, linewidths=0.3, zorder=z))

    fig = plt.figure(figsize=(13.5, 7.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1.0], height_ratios=[1.0, 1.0], wspace=0.14, hspace=0.3)
    ax1 = fig.add_subplot(gs[:, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, 1])

    r_b = p["bore_d"] / 2
    ax1.add_patch(plt.Rectangle((-r_b, -p["lid_top"] + p["throat_top"]), 2 * r_b, LIQUID_TOP_W - p["throat_top"], color=C["water"], zorder=0, lw=0))
    for shape, col, z in ((lid, C["lid"], 1), (cpn, C["coupon"], 1), (f_oring, C["oring"], 2),
                          (pads.translate(cq.Vector(0, 0, -p["lid_top"])), C["pads"], 2), (cap, C["cap"], 2), (carrier, C["carrier"], 3),
                          (coil, C["coil"], 4), (disc, C["disc"], 3), (pins, C["pin"], 4), (ref, C["ref"], 5), (wire, C["wire"], 6)):
        sec(ax1, shape, col, z)
    ax1.axhline(LIQUID_TOP_W - p["lid_top"], xmin=0.36, xmax=0.64, color="#3a7fc0", lw=0.8, ls="--")
    ax1.text(4.3, LIQUID_TOP_W - p["lid_top"] + 0.25, f"liquid {LIQUID_TOP_W:.1f}", fontsize=7.5, color="#2a5f90")
    ax1.annotate("", xy=(0.0, -p["lid_top"]), xytext=(0.0, TIP_C), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax1.text(0.35, -4.9, "3.0", fontsize=8, ha="left")
    ax1.annotate("", xy=(3.2, TIP_C), xytext=(3.2, g["z_top"]), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax1.annotate(f"tip leg {t:.0f} (Ben),\ntip to the leg's top", xy=(3.3, 7.0), xytext=(14.6, 7.0), fontsize=8, va="center",
                 arrowprops=dict(arrowstyle="-", lw=0.5, color="#555"))
    ax1.annotate("", xy=(D / 2, 17.4), xytext=(g["x_leg_end"], 17.4), arrowprops=dict(arrowstyle="<->", lw=0.8))
    for xx in (D / 2, g["x_leg_end"]):
        ax1.plot([xx, xx], [g["z_top"], 17.7], color="#555", lw=0.4, ls=":")
    ax1.text((D / 2 + g["x_leg_end"]) / 2, 17.9, f"wire leg {L:.1f} (Ben)", fontsize=8, ha="center")
    ax1.annotate("silver wire to the\n−x (RE) pin's hole", xy=(-8.0, g["z_centreline"]), xytext=(-27.5, 8.5), fontsize=8,
                 arrowprops=dict(arrowstyle="-", lw=0.5, color="#555"))
    ax1.text(-9.5, -11.1, "metal (coupon)", fontsize=8)
    ax1.set_xlim(-28, 25)
    ax1.set_ylim(-12.5, 19.5)
    ax1.set_aspect("equal")
    ax1.grid(alpha=0.25, lw=0.5)
    ax1.tick_params(labelsize=7)
    ax1.set_xlabel("x in the cap (mm); the reference pin is at x −11", fontsize=8)
    ax1.set_title(f"A. Seated on a lid: the tip {out['tip_above_metal_mm']:.1f} mm above the metal,\n"
                  f"{out['liquid_over_the_tip_mm']:.1f} mm under the liquid (150 µL)", fontsize=10, loc="left")

    # B: the slot, zoomed, with the leg drawn at the bend radii checked
    sec(ax2, cap, C["cap"], 1)
    sec(ax2, carrier, C["carrier"], 2)
    sec(ax2, disc, C["disc"], 2)
    cols = {1.05: "#8a4f2a", 1.2: "#222222", 1.8: "#3f6fb0", 2.5: "#b03a3a"}
    for rc in RC_RANGE:
        e, _ = electrode(t, L, rc)
        for poly in b90.section_polys(e):
            ax2.fill(*zip(*poly), facecolor=C["ref"] if rc == b90.RC else "none", edgecolor="none", zorder=3)
        sl = cq.Workplane("XY").add(e.translate(cq.Vector(0, 0, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90)).section(0.0)
        for edge in sl.edges().vals():
            pts = [edge.positionAt(k / 30) for k in range(31)]
            ax2.plot([q.x for q in pts], [q.y for q in pts], color=cols[rc], lw=0.9 if rc == b90.RC else 0.7, zorder=4)
        ax2.plot([], [], color=cols[rc], lw=0.9, label=f"bend r {rc:g}" + (" (drawn)" if rc == b90.RC else ""))
    ax2.axhline(g["z_seat"], xmin=0.0, xmax=1.0, color="#555", lw=0.4, ls=":")
    ax2.text(-9.8, g["z_seat"] + 0.12, f"seat z {g['z_seat']:.1f} (was {old_seat:.1f})", fontsize=7.5)
    ax2.annotate("drop 0.5: the leg's\nend hangs free", xy=(-5.4, g["z_seat"] - 0.3), xytext=(-9.8, 8.2), fontsize=7.5,
                 arrowprops=dict(arrowstyle="-", lw=0.5, color="#555"))
    ax2.annotate("1.5 deeper under the bend:\na looser bend still seats", xy=(-1.8, g["z_seat"] - 1.2), xytext=(1.8, 8.0), fontsize=7.5,
                 arrowprops=dict(arrowstyle="-", lw=0.5, color="#555"))
    ax2.legend(fontsize=7, loc="upper right", frameon=False)
    ax2.set_xlim(-10, 6.5)
    ax2.set_ylim(7.0, 16.3)
    ax2.set_aspect("equal")
    ax2.grid(alpha=0.25, lw=0.5)
    ax2.tick_params(labelsize=7)
    ax2.set_title("B. The slot (section at y 0), the leg seated with four bend radii", fontsize=10, loc="left")

    # C: top view at the leg's centreline
    top = []
    for f in cq.Workplane("XY").add(cap).section(g["z_centreline"]).faces().vals():
        verts, tris = f.tessellate(0.03)
        top += [[(verts[i].x, verts[i].y) for i in tri] for tri in tris]
    ax3.add_collection(PolyCollection(top, facecolors=C["cap"], edgecolors=C["cap"], linewidths=0.3, zorder=1))
    rt = []
    for f in cq.Workplane("XY").add(ref_w).section(g["z_centreline"]).faces().vals():
        verts, tris = f.tessellate(0.02)
        rt += [[(verts[i].x, verts[i].y) for i in tri] for tri in tris]
    ax3.add_collection(PolyCollection(rt, facecolors=C["ref"], edgecolors=C["ref_edge"], linewidths=0.2, zorder=3))
    th = [2 * math.pi * k / 120 for k in range(121)]
    for r, ls in ((p["recess_d"] / 2, "--"), (p["flange_d"] / 2, "-")):
        ax3.plot([r * math.cos(a) for a in th], [r * math.sin(a) for a in th], color="#555", lw=0.7, ls=ls)
    for ang in p["pin_angles"]:
        x, y = cc.polar(p["pin_r"], ang)
        ax3.text(x, y - 2.6, "RE pin" if ang == 180 else "CE pin", ha="center", fontsize=7.5)
    ax3.set_xlim(-15, 15)
    ax3.set_ylim(-15, 15)
    ax3.set_aspect("equal")
    ax3.grid(alpha=0.25, lw=0.5)
    ax3.tick_params(labelsize=7)
    ax3.set_title(f"C. Cut at the leg's centreline (z {g['z_centreline']:.1f}), disc off", fontsize=10, loc="left")
    ax3.text(1.06, 0.5, f"The slot is {SLOT_W} mm wide,\nfrom x {g['x_slot_end']:.1f} to {D / 2 + 0.1:.1f}:\nit takes a wire leg\nup to "
             f"{out['wire_leg_the_slot_takes_mm']:.1f} mm.\n\n{out['walls_mm']['slot_to_coil_lead_hole']:.2f} mm of wall\nto the "
             f"coil's lead hole;\n{out['walls_mm']['slot_to_minus_x_pin_hole']:.1f} mm to the\nRE pin's hole", fontsize=7.5,
             transform=ax3.transAxes, va="center")
    fig.suptitle("The cap for B19's replacement (bent; tip leg 16 mm, wire leg 6.7 mm, Ben 2026-12-14): electrode_cap_bent90, "
                 "redrawn", fontsize=11, y=0.995)
    fig.savefig(HERE / "ref-b19-cap.png", dpi=130, bbox_inches="tight")
    print("wrote ref-b19-cap.png")


if __name__ == "__main__":
    main()
