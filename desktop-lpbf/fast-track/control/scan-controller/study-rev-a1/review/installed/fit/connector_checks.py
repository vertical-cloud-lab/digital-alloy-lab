#!/usr/bin/env python3
"""Installed-fit review of the FT-1 scan controller (issue 551): checks B (connector openings), C (under the hood)
and F (strain relief). Writes connectors.json and hood_section.png next to this file.

    python connector_checks.py            # numpy + matplotlib; CadQuery only if the KiCad models are to be re-measured

Box frame as in enclosure/scan_enclosure.py: +y across the box, connector ("front") wall at -y, +z up, board top at
z = 12.1, board connector edge at y = -55.12. Here u = distance outward from the board edge plane (u = -55.12 - y).

Where each number comes from (the labels used in connectors.json):
  kicad    measured here from KiCad's packages3D models (CC-BY-SA 4.0), downloaded to /tmp/vendor3d/kicad/models:
           https://gitlab.com/kicad/libraries/kicad-packages3D/-/raw/master/<lib>.3dshapes/<file>.step
  kefa     KEFA's dimensioned data sheets as LCSC serves them (fetched 2026-12-25; the PDFs stay in /tmp), and where
           a number is not dimensioned, measured from the drawing's vector lines and scaled by its own dimensions
           (+-0.15 mm):
             KF2EDGR-5.08  https://datasheet.lcsc.com/datasheet/pdf/50dc2d683fb501b638dea6cde12ab25d.pdf
             KF2EDGR-3.81  https://datasheet.lcsc.com/datasheet/pdf/11686e49efb193cb1c7cfe22ba6039ad.pdf
             KF2EDGK-5.08  https://datasheet.lcsc.com/datasheet/pdf/976c61d45369c406685d0a029c29bc60.pdf
             KF2EDGK-3.81  https://datasheet.lcsc.com/datasheet/pdf/6b2b4ec6dd35bff36972b4b411fdee32.pdf
  hammond  the real casting's wall, measured from the vector geometry of Hammond's dimensioned drawing
           https://www.hammfg.com/files/parts/pdf/1590D.pdf (section A-A; +-0.06 mm). Hammond's STEP is behind a
           JavaScript check from the runner (HTTP 403), so no solid model was measured.
  review   review/2026-12-23/pinouts-critical/REPORT.md (CONNFLY's data sheet for J2, read there)
  model    enclosure/out/enclosure.json (the earlier CadQuery model)
  task     stated in the review request (cable types and outside diameters); the repo names no cable for J1/J3/J4
  unverified  catalog values from memory. Phoenix Contact, LAPP and TE refused the runner (HTTP 403), so these could
           not be checked against a data sheet today.
"""
from __future__ import annotations

import json
import math
import os
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[3]                                   # control/scan-controller
ENC = json.loads((SC / "enclosure" / "out" / "enclosure.json").read_text())
KICAD3D = pathlib.Path(os.environ.get("FIT_KICAD3D", "/tmp/vendor3d/kicad/models"))

Z_TOP = 12.1                                           # board top (model)
Y_EDGE = -55.12                                        # board connector edge (model)
H_RIM = 52.0                                           # body height (Hammond's drawing: the lid is 4.0 thick at its edge)

# ---------------------------------------------------------------------------------------------------------------------
# The front wall. "model" = scan_enclosure.py (straight outside at 59.75, drafted inside). "real" = Hammond's drawing:
# both faces drafted about 2 degrees, wall 2.17 (rim) to 2.24 mm (floor). An optional JSON with
# {"long_wall_in_half_mm": [[z0, y0], [z1, y1]], "long_wall_out_half_mm": [[z0, y0], [z1, y1]]} overrides the lines.
# ---------------------------------------------------------------------------------------------------------------------
WALL = dict(inside=[[2.5, 55.805], [H_RIM, 57.50]], outside=[[0.0, 57.85], [H_RIM, 59.75]],
            source="hammond: inside from the drawing's 111.61 and 115.00; outside from section A-A's vectors "
                   "(119.5 at the rim, slope 0.034-0.035, wall 2.17 mm at the rim and 2.24 mm near the floor)")
for cand in (HERE / "casting.json", HERE / "casting_real.json", pathlib.Path("/tmp/fitwork/casting.json")):
    try:
        cj = json.loads(cand.read_text())
        if "long_wall_in_half_mm" in cj and "long_wall_out_half_mm" in cj:
            WALL.update(inside=cj["long_wall_in_half_mm"], outside=cj["long_wall_out_half_mm"],
                        source=f"{cand.name} (the A check's casting measurements)")
            break
    except (OSError, ValueError):
        pass


def _lin(pts, z):
    (z0, y0), (z1, y1) = pts
    return y0 + (z - z0) * (y1 - y0) / (z1 - z0)


def y_in(z):
    """|y| of the front wall's inside face at height z."""
    return _lin(WALL["inside"], z)


def y_out(z):
    """|y| of the real front wall's outside face at height z."""
    return _lin(WALL["outside"], z)


Y_OUT_MODEL = 59.75


def u_of(absy):
    return absy + Y_EDGE                                # distance outward from the board edge plane


R = lambda v, n=2: round(float(v), n)                   # noqa: E731

# ---------------------------------------------------------------------------------------------------------------------
# KiCad models: measured values (re-measured with CadQuery when the files are there)
# ---------------------------------------------------------------------------------------------------------------------
KICAD = dict(
    dsub_female_shell=(37.92, 7.90), dsub_female_shell_depth=6.0, dsub_female_flange=(53.10, 12.50),
    dsub_male_shell=(38.60, 8.30), dsub_male_shell_depth=5.9, dsub_male_flange=(52.90, 12.30),
    hdr_mc_4=(16.63, 7.55, 9.2), hdr_mc_5=(20.44, 7.55, 9.2), hdr_mstba_2=(12.16, 8.6, 12.0),
    remeasured=False,
    files=["Connector_Dsub.3dshapes/DSUB-25_Socket_Horizontal_P2.77x2.84mm_EdgePinOffset9.90mm_Housed_"
           "MountingHolesOffset11.32mm.step (the board's J2 model)",
           "Connector_Dsub.3dshapes/DSUB-25_Pins_Vertical_P2.77x2.84mm.step (a male DB-25, for the plug's shell)",
           "Connector_Phoenix_MC.3dshapes/PhoenixContact_MC_1,5_4-G-3.81_1x04_P3.81mm_Horizontal.step",
           "Connector_Phoenix_MC.3dshapes/PhoenixContact_MC_1,5_5-G-3.81_1x05_P3.81mm_Horizontal.step",
           "Connector_Phoenix_MSTB.3dshapes/PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal.step"])


def remeasure_kicad():
    """Section the D-sub models and box the headers. Skipped quietly when CadQuery or the files are missing."""
    try:
        import cadquery as cq                                             # noqa: PLC0415
        from OCP.BRepAlgoAPI import BRepAlgoAPI_Section                   # noqa: PLC0415
        from OCP.gp import gp_Dir, gp_Pln, gp_Pnt                         # noqa: PLC0415
    except ImportError:
        return
    def sec(shape, o, n):
        s = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(gp_Pnt(*o), gp_Dir(*n)))
        s.Build()
        return cq.Shape.cast(s.Shape()).BoundingBox()
    try:
        m = cq.importers.importStep(str(KICAD3D / "DSUB-25_Pins_Vertical_P2.77x2.84mm.step")).val()
        bb = m.BoundingBox()
        b = sec(m, (0, 0, bb.zmax - 3.0), (0, 0, 1))
        KICAD["dsub_male_shell"] = (R(b.xmax - b.xmin), R(b.ymax - b.ymin))
        f = cq.importers.importStep(str(KICAD3D / ("DSUB-25_Socket_Horizontal_P2.77x2.84mm_EdgePinOffset9.90mm_"
                                                   "Housed_MountingHolesOffset11.32mm.step"))).val()
        fb = f.BoundingBox()
        b = sec(f, (0, fb.ymin + 3.0, 0), (0, 1, 0))
        KICAD["dsub_female_shell"] = (R(b.xmax - b.xmin), R(b.zmax - b.zmin))
        for key, name in (("hdr_mc_4", "PhoenixContact_MC_1,5_4-G-3.81_1x04_P3.81mm_Horizontal.step"),
                          ("hdr_mc_5", "PhoenixContact_MC_1,5_5-G-3.81_1x05_P3.81mm_Horizontal.step"),
                          ("hdr_mstba_2", "PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal.step")):
            h = cq.importers.importStep(str(KICAD3D / name)).val().BoundingBox()
            KICAD[key] = (R(h.xmax - h.xmin), R(h.zmax), R(h.ymax - h.ymin))
        KICAD["remeasured"] = True
    except Exception as e:                                                 # noqa: BLE001
        KICAD["remeasure_error"] = e.__class__.__name__


# ---------------------------------------------------------------------------------------------------------------------
# KEFA plugs and headers (the parts on the board and their own mating plugs)
# ---------------------------------------------------------------------------------------------------------------------
KEFA = {
    "3.81": dict(
        header="KF2EDGR-3.81", plug="KF2EDGK-3.81", pitch=3.81,
        hdr_w=lambda n: n * 3.81 + 0.80, hdr_h=7.00, hdr_d=9.20,            # dimensioned
        hdr_face_from_pin=7.90,                                             # 9.20 - 1.30 (dimensioned)
        hdr_cavity=(0.69, 5.09),                                            # above the board, from the vectors
        plug_w=lambda n: n * 3.81 + 0.80, plug_len=15.60, nose_len=6.70, body_h=11.10,   # dimensioned
        nose_t=4.19, nose_top_below_screw_face=2.80, nose_bottom_above_underside=4.11,   # from the vectors
        screw_behind_shoulder=3.1, screw_head_d=2.9, screw="M2 slotted, on the face away from the board",
        wire="28-16 AWG, strip 7-8 mm, entry on the rear face"),
    "5.08": dict(
        header="KF2EDGR-5.08", plug="KF2EDGK-5.08", pitch=5.08,
        hdr_w=lambda n: n * 5.08, hdr_h=8.40, hdr_d=12.20,
        hdr_face_from_pin=10.90,                                            # 12.20 - 1.30 (dimensioned)
        hdr_cavity=(1.79, 6.79),
        plug_w=lambda n: n * 5.08, plug_len=18.90, nose_len=9.5, body_h=15.10,
        nose_t=4.66, nose_top_below_screw_face=8.64, nose_bottom_above_underside=1.80,
        body_len=8.70, screw_behind_shoulder=3.7, screw_head_d=3.5,
        screw="M2.5 slotted, on the face away from the board",
        wire="24-12 AWG, strip 7-8 mm, entry on the rear face"),
}
TERMS = {"J3": ("3.81", 4, "LASER"), "J4": ("3.81", 5, "STATUS IN"), "J1": ("5.08", 2, "24 V")}
KICAD_FACE_FROM_PIN = {"3.81": 8.0, "5.08": 10.0}                           # the footprints' Phoenix models (kicad)


def terminal(ref):
    fam, n, label = TERMS[ref]
    k = KEFA[fam]
    op = ENC["openings"][ref]
    cut_z = (op["z"] - op["h"] / 2, op["z"] + op["h"] / 2)
    cut_w = op["w"]
    # the KEFA header's mating face relative to the board edge (the footprint puts the Phoenix model's face on it)
    face_u = k["hdr_face_from_pin"] - KICAD_FACE_FROM_PIN[fam]
    play = (k["hdr_cavity"][1] - k["hdr_cavity"][0] - k["nose_t"]) / 2
    nose_bot = k["hdr_cavity"][0] + play
    under = nose_bot - k["nose_bottom_above_underside"]                     # plug underside above the board top
    top = nose_bot + k["nose_t"] + k["nose_top_below_screw_face"]
    body_z = (Z_TOP + under, Z_TOP + top)
    body_len = k.get("body_len", k["plug_len"] - k["nose_len"])
    shoulder_u = face_u + (0.3 if fam == "5.08" else 0.0)     # the 5.08 nose (9.5) bottoms in its 9.2 mm cavity
    rear_u = shoulder_u + body_len
    zc = sum(body_z) / 2
    wall_in_u, wall_out_u = u_of(y_in(zc)), u_of(y_out(zc))
    in_wall = max(0.0, min(rear_u, wall_out_u) - max(shoulder_u, wall_in_u))
    w = k["plug_w"](n)
    side = (cut_w - w) / 2
    below = cut_z[0] - body_z[0]                                            # > 0: the plug hangs below the cutout
    above = body_z[1] - cut_z[1]                                            # > 0: the plug stands above the cutout
    need = (math.floor((body_z[0] - 0.5) * 10) / 10, math.ceil((body_z[1] + 0.5) * 10) / 10)
    screw_u = shoulder_u + k["screw_behind_shoulder"]
    screw_z = body_z[1]
    # a straight driver from above: the lid's edge is at |y| = 59.75; the driver's 3 mm blade needs 1.5 mm of room
    lid_u = u_of(Y_OUT_MODEL)
    tilt_lid = math.degrees(math.atan2(max(0.0, lid_u + 1.5 - screw_u), 56.0 - screw_z))
    # ... and has to clear the wall above the cutout's upper edge (the taller of today's edge and the one needed)
    z_edge = max(cut_z[1], need[1])
    tilt_edge = math.degrees(math.atan2(max(0.0, u_of(y_out(z_edge)) + 1.5 - screw_u), max(0.05, z_edge - screw_z)))
    tilt = max(tilt_lid, tilt_edge)
    return dict(
        label=label, header=f"{k['header']}-{n}P", plug=f"{k['plug']}-{n}P", basis="kefa",
        header_w_h_d=[R(k["hdr_w"](n)), k["hdr_h"], k["hdr_d"]],
        kicad_header_w_h_d=list(KICAD["hdr_mc_4" if ref == "J3" else "hdr_mc_5" if ref == "J4" else "hdr_mstba_2"]),
        header_face_beyond_board_edge_mm=R(face_u),
        plug_body_w_h_len=[R(w), k["body_h"], R(body_len)], nose_len=k["nose_len"],
        plug_body_z=[R(body_z[0]), R(body_z[1])], plug_underside_vs_board_top_mm=R(under),
        cutout_w=cut_w, cutout_z=[R(cut_z[0]), R(cut_z[1])],
        side_clearance_mm=R(side), plug_below_cutout_mm=R(below), plug_above_cutout_mm=R(above),
        body_length_inside_the_wall_zone_mm=R(in_wall),
        passes_width=side >= 0.5, passes_height=(below <= -0.3 and above <= -0.3),
        verdict="PASS" if (side >= 0.5 and below <= -0.3 and above <= -0.3) else "FAIL",
        cutout_z_needed=[need[0], need[1]], cutout_h_needed=R(need[1] - need[0], 1),
        plug_rear_u=R(rear_u), plug_rear_beyond_real_wall_mm=R(rear_u - u_of(y_out(zc))),
        clamp_screw=k["screw"], screw_axis_u=R(screw_u), screw_head_z=R(screw_z),
        screw_axis_vs_real_wall_outside_mm=R(screw_u - u_of(y_out(screw_z))),
        screw_axis_vs_lid_edge_mm=R(screw_u - lid_u), cutout_edge_above_screw_head_mm=R(z_edge - screw_z),
        driver_tilt_needed_deg=R(tilt, 1), driver_reaches_with_plug_mated=tilt <= 10.0,
        wire=k["wire"])


# ---------------------------------------------------------------------------------------------------------------------
# J2, the DB-25
# ---------------------------------------------------------------------------------------------------------------------
def dsub():
    op = ENC["openings"]["J2"]
    z = op["z"]
    top, h = op["top"], op["h"]
    side = math.tan(math.radians(10.0))
    male = dict(kicad=KICAD["dsub_male_shell"], standard_max=(38.96, 8.36))
    fit = {}
    for key, (w, hh) in male.items():
        w_at = top - 2 * (h / 2 - hh / 2) * side                           # the cutout's width at the shell's top edge
        fit[key] = dict(shell=[w, hh], side_clearance_mm=R((w_at - w) / 2), top_bottom_clearance_mm=R((h - hh) / 2))
    wall_in, wall_out = u_of(y_in(z)), u_of(y_out(z))
    t_real = wall_out - wall_in
    t_model = Y_OUT_MODEL - y_in(z)
    spot = ENC["spot_face_dsub"] if isinstance(ENC.get("spot_face_dsub"), dict) else {}
    spot_depth = float(spot.get("depth", 2.0))
    mate = KICAD["dsub_male_shell_depth"] + 0.1                             # flange to flange when fully mated
    hex_h = 4.8                                                              # jack post hex (unverified; review: 4.80)
    cases = {}
    # (1) as routed with the real CONNFLY part: flange face 1.16 mm inside the board edge (review)
    f_real = -1.16
    # (2) as the enclosure model has it: flange on the wall's inside face
    for name, f_u in (("as_routed_real_part", f_real), ("flange_on_the_wall", wall_in)):
        full = f_u + mate                                                   # the plug's flange face at full mate
        c = dict(flange_face_u=R(f_u), flange_to_wall_inside_mm=R(wall_in - f_u),
                 shell_tip_beyond_real_wall_mm=R(f_u + 5.9 - wall_out),
                 plug_flange_at_full_mate_beyond_real_wall_mm=R(full - wall_out))
        # jack posts seated on the wall's outside face, no spot face / spot face leaving a web
        for web_name, seat in (("posts_on_real_wall_no_spot_face", wall_out),
                               ("posts_in_spot_face_1mm_web", wall_in + 1.0),
                               ("posts_in_model_spot_face", wall_in + (t_model - spot_depth))):
            c[web_name + "_short_of_full_mate_mm"] = R(max(0.0, seat + hex_h - full))
        # the connector's own jack screws (hex 4.8 in front of its flange), passed through opened-up wall holes
        c["own_jack_screws_top_beyond_real_wall_mm"] = R(f_u + hex_h - wall_out)
        c["own_jack_screws_short_of_full_mate_mm"] = R(max(0.0, f_u + hex_h - full))
        cases[name] = c
    return dict(
        cutout=dict(top_w=top, h=h, side_deg=10.0, bottom_w=R(top - 2 * h * side)),
        male_shell_through_cutout=fit, male_shell_basis="kicad (38.60 x 8.30) and unverified standard maximum",
        wall_at_dsub=dict(z=z, real_thickness_mm=R(t_real), model_thickness_mm=R(t_model),
                          real_outside_is_inboard_of_model_by_mm=R(Y_OUT_MODEL - y_out(z)),
                          model_spot_face_depth_mm=spot_depth, web_left_model_mm=R(t_model - spot_depth),
                          web_left_real_mm=R(t_real - spot_depth),
                          lean_over_18mm_spot_face_mm=R(18.0 * (y_out(z + 9) - y_out(z - 9)) / 18.0)),
        full_mate_flange_to_flange_mm=R(mate), jack_post_hex_mm=hex_h, cases=cases,
        backshell=dict(est_front_w_h=[55.0, 17.0], spot_face=[62.0, 18.0], side_margin_mm=3.5, top_bottom_margin_mm=0.5,
                       basis="model's estimate of a metal hood (55 x 17 x 60); unverified",
                       note="with no spot face the backshell never meets the wall"),
        hole_to_cutout_web_if_opened_to_6p5_mm=R(op["holes_cc"] / 2 - 3.25 - (top + (top - 2 * h * side)) / 4))


# ---------------------------------------------------------------------------------------------------------------------
# USB
# ---------------------------------------------------------------------------------------------------------------------
def usb():
    u = ENC["fit_checks"]["connectors"]["USB"]
    cw, ch = ENC["openings"]["USB"]["w"], ENC["openings"]["USB"]["h"]
    spec = (10.6, 8.5)                                                      # USB micro-B overmold maximum (unverified)
    gap = 1.3                                                               # overmold face to receptacle face, seated
    in_model = u["receptacle_to_outside_face_mm"]
    in_inside = u["receptacle_to_wall_inside_mm"]
    return dict(cutout=[cw, ch], overmold_spec_max=list(spec), basis_overmold="unverified (USB micro-B plug boot limit)",
                side_clearance_mm=R((cw - spec[0]) / 2), top_bottom_clearance_mm=R((ch - spec[1]) / 2),
                center_offset_z_mm=u["center_offset_z_mm"],
                worst_top_bottom_clearance_mm=R((ch - spec[1]) / 2 - abs(u["center_offset_z_mm"])),
                receptacle_to_outside_face_model_mm=in_model, receptacle_to_wall_inside_mm=in_inside,
                overmold_straight_length_needed_mm=R(in_model - gap),
                note="the end wall is drafted like the long walls, so the real outside face is about 1.4 mm nearer "
                     "(est.; the A check has the end wall's numbers)",
                verdict="PASS for a boot within 10.6 x 8.5 mm; CAN'T TELL for the cable on the BOM (its boot was not "
                        "measured)")


# ---------------------------------------------------------------------------------------------------------------------
# Under the hood
# ---------------------------------------------------------------------------------------------------------------------
GLANDS = dict(
    M16=dict(emc_range=(4.5, 9.0), pa_range=(4.0, 10.0), af=20.0, locknut_af=19.0, locknut_t=2.8, thread_len=7.0,
             basis="ranges: the repo's BOM (published); AF, lock nut and thread length unverified"),
    M20=dict(emc_range=(7.0, 12.5), pa_range=(7.0, 13.0), af=24.0, locknut_af=24.0, locknut_t=3.0, thread_len=8.0,
             basis="unverified"),
    M25=dict(emc_range=(9.0, 16.5), pa_range=(9.0, 17.0), af=30.0, locknut_af=30.0, locknut_t=3.5, thread_len=8.0,
             basis="unverified"),
)
CABLES = dict(
    J4=dict(what="STATUS IN: 12-core 20 AWG shielded", od=(11.4, 12.4), gland="EMC", basis="task"),
    J1=dict(what="24 V: 5-core 20 AWG", od=(7.0, 8.0), gland="PA", basis="task for the type; OD unverified"),
    J3=dict(what="LASER: 2-pair shielded", od=(6.0, 8.0), gland="EMC", basis="task for the type; OD unverified"),
)


def hood(terms):
    hd = ENC["hood"]
    zg = hd["gland_z"]
    wall_u = u_of(y_out(zg))
    front_out_u = wall_u + hd["depth"]
    front_in_u = front_out_u - hd["t"]
    g = GLANDS["M16"]
    gland_inner_u = front_in_u - (g["thread_len"] - hd["t"])
    inner_h = hd["z1"] - hd["z0"] - 2 * hd["t"]
    out = dict(hood_depth=hd["depth"], hood_inner_height_mm=R(inner_h), gland_z=zg,
               gland_inner_end_from_real_wall_mm=R(gland_inner_u - wall_u),
               hood_tab_wall_thickness_mm=R(y_out(41.0) - y_in(41.0)),
               hood_tab_threads_m3=R((y_out(41.0) - y_in(41.0)) / 0.5, 1),
               wall_lean_over_hood_height_mm=R(y_out(hd["z1"]) - y_out(hd["z0"])),
               hood_front_drop_if_tab_flat_on_wall_mm=R(hd["depth"] * (y_out(hd["z1"]) - y_out(hd["z0"]))
                                                        / (hd["z1"] - hd["z0"])), plugs={})
    for ref, t in terms.items():
        fam, n, _ = TERMS[ref]
        free = gland_inner_u - t["plug_rear_u"]
        span = (n - 1) * KEFA[fam]["pitch"] / 2                             # outer terminal's offset from the axis
        dz = abs(zg - (t["plug_body_z"][0] + 4.5))                          # wire entry about 4.5 above the underside
        off = math.hypot(span, dz)
        s_bend_r = (free ** 2 + off ** 2) / (4 * off) if off > 0 else float("inf")
        out["plugs"][ref] = dict(free_core_length_mm=R(free), outer_terminal_offset_mm=R(off),
                                 s_bend_radius_mm=R(s_bend_r, 1), ok_for_20awg=s_bend_r >= 8.0,
                                 hood_top_above_screw_head_mm=R(hd["z1"] - hd["t"] - t["screw_head_z"]))
    # cables through the glands
    out["cables"] = {}
    for ref, c in CABLES.items():
        rng = g["emc_range"] if c["gland"] == "EMC" else g["pa_range"]
        fits = rng[0] <= c["od"][0] and c["od"][1] <= rng[1]
        need = None
        if not fits:
            for size in ("M20", "M25"):
                r2 = GLANDS[size]["emc_range" if c["gland"] == "EMC" else "pa_range"]
                if r2[0] <= c["od"][0] and c["od"][1] <= r2[1]:
                    need = size
                    break
        out["cables"][ref] = dict(what=c["what"], od_mm=list(c["od"]), basis=c["basis"], m16_range=list(rng),
                                  passes_m16=fits, over_m16_max_by_mm=R(max(0.0, c["od"][1] - rng[1])),
                                  smallest_gland_that_takes_it=need or "M16")
    # room for the gland sizes: spacing along x, and the lock nut inside the hood's height
    xs = {r: ENC["openings"][r]["x"] for r in ("J3", "J4", "J1")}
    hx0, hx1 = hd["x"]
    out["spacing"] = {}
    for a, b in (("J3", "J4"), ("J4", "J1")):
        pitch = abs(xs[a] - xs[b])
        for sa, sb in (("M16", "M16"), ("M20", "M16"), ("M25", "M16")) if a == "J4" else (("M16", "M16"), ("M16", "M20"), ("M16", "M25")):
            fa, fb = GLANDS[sa]["af"], GLANDS[sb]["af"]
            flats = pitch - (fa + fb) / 2
            corners = pitch - (fa + fb) / 2 / math.cos(math.radians(30))
            out["spacing"][f"{a}({sa})-{b}({sb})"] = dict(center_distance_mm=R(pitch), flat_to_flat_gap_mm=R(flats),
                                                          corner_to_corner_gap_mm=R(corners),
                                                          wrench_turns=corners > 0.5)
    out["locknut_in_hood_height"] = {s: dict(across_corners_mm=R(GLANDS[s]["locknut_af"] / math.cos(math.radians(30))),
                                             fits=GLANDS[s]["locknut_af"] / math.cos(math.radians(30)) < inner_h)
                                     for s in GLANDS}
    out["j1_gland_to_hood_side_mm"] = R((hx1 - hd["t"]) - xs["J1"] - GLANDS["M16"]["locknut_af"] / 2 / math.cos(math.radians(30)))
    out["slide_back"] = dict(travel_to_unplug_mm=[R(KEFA["3.81"]["nose_len"]), R(KEFA["5.08"]["nose_len"])],
                             travel_to_reach_plugs_mm=40.0,
                             note="the EMC glands clamp the braid at one place on each cable, so the hood cannot slide "
                                  "on those two cables; the slack has to be a loop of cores inside the hood")
    return out, dict(wall_u=wall_u, front_out_u=front_out_u, front_in_u=front_in_u, gland_inner_u=gland_inner_u)


# ---------------------------------------------------------------------------------------------------------------------
# Figure: side section through J4's axis
# ---------------------------------------------------------------------------------------------------------------------
def figure(t, hgeo, path):
    import matplotlib                                                      # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt                                        # noqa: PLC0415
    from matplotlib.patches import Polygon, Rectangle                      # noqa: PLC0415
    hd = ENC["hood"]
    fig, ax = plt.subplots(figsize=(13.5, 7.2), dpi=110)
    X = lambda u: u - Y_EDGE                                               # noqa: E731  plot x = |y| from the box center
    al, hoodc, pcb, hdrc, plugc, brass = "#b9bec5", "#8d99a6", "#2e7d32", "#5c6b73", "#3f9d6b", "#c9a227"
    cz = t["cutout_z"]
    # casting: floor, wall below and above the existing cutout, lid
    ax.add_patch(Polygon([(40, 0), (y_out(0), 0), (y_out(2.5), 2.5), (40, 2.5)], fc=al, ec="k", lw=0.6))
    for z0, z1 in ((2.5, cz[0]), (cz[1], H_RIM)):
        ax.add_patch(Polygon([(y_in(z0), z0), (y_out(z0), z0), (y_out(z1), z1), (y_in(z1), z1)], fc=al, ec="k", lw=0.6))
    ax.add_patch(Rectangle((40, H_RIM), Y_OUT_MODEL - 40, 4.0, fc=al, ec="k", lw=0.6))
    ax.plot([Y_OUT_MODEL, Y_OUT_MODEL], [0, H_RIM], color="#c62828", lw=0.9, ls=(0, (4, 3)))
    ax.text(Y_OUT_MODEL + 0.6, 1.6, "earlier model's straight outside face (red dashes)", color="#c62828",
            fontsize=7.5, va="center")
    # the cutout the plug needs
    nz = t["cutout_z_needed"]
    ax.plot([y_in(nz[0]) - 0.6, y_out(nz[0]) + 0.6], [nz[0], nz[0]], color="#1565c0", lw=1.2, ls="--")
    ax.plot([y_in(nz[1]) - 0.6, y_out(nz[1]) + 0.6], [nz[1], nz[1]], color="#1565c0", lw=1.2, ls="--")
    # board and header
    ax.add_patch(Rectangle((40, Z_TOP - 1.6), -Y_EDGE - 40, 1.6, fc=pcb, ec="k", lw=0.6))
    k = KEFA["3.81"]
    ax.add_patch(Rectangle((-Y_EDGE - k["hdr_d"], Z_TOP), k["hdr_d"], k["hdr_h"], fc=hdrc, ec="k", lw=0.6, alpha=0.85))
    # plug: nose in the header, body outside the board edge
    nb = Z_TOP + k["hdr_cavity"][0] + 0.1
    ax.add_patch(Rectangle((-Y_EDGE - k["nose_len"], nb), k["nose_len"], k["nose_t"], fc=plugc, ec="k", lw=0.6))
    bz = t["plug_body_z"]
    blen = t["plug_body_w_h_len"][2]
    ax.add_patch(Rectangle((-Y_EDGE, bz[0]), blen, bz[1] - bz[0], fc=plugc, ec="k", lw=0.8))
    sx = X(t["screw_axis_u"])
    ax.add_patch(Rectangle((sx - 1.45, bz[1] - 1.8), 2.9, 1.8, fc="#d7d7d7", ec="k", lw=0.5))
    ax.plot([sx, sx], [bz[1], 62], color="#6a1b9a", lw=0.8, ls=":")
    # hood, lock nut, gland, cable
    wu, fo, fi, gi = (X(hgeo[kk]) for kk in ("wall_u", "front_out_u", "front_in_u", "gland_inner_u"))
    zg = hd["gland_z"]
    ax.add_patch(Polygon([(y_out(hd["z1"]), hd["z1"] - hd["t"]), (fo, hd["z1"] - hd["t"]), (fo, hd["z1"]),
                          (y_out(hd["z1"]), hd["z1"])], fc=hoodc, ec="k", lw=0.6))
    ax.add_patch(Polygon([(y_out(hd["z0"]), hd["z0"]), (fo, hd["z0"]), (fo, hd["z0"] + hd["t"]),
                          (y_out(hd["z0"]), hd["z0"] + hd["t"])], fc=hoodc, ec="k", lw=0.6))
    for z0, z1 in ((hd["z0"], zg - 8.15), (zg + 8.15, hd["z1"])):
        ax.add_patch(Rectangle((fi, z0), hd["t"], z1 - z0, fc=hoodc, ec="k", lw=0.6))
    ax.add_patch(Polygon([(y_out(hd["z1"]), hd["z1"]), (y_out(hd["z1"]) + hd["t"], hd["z1"]),
                          (y_out(hd["z1"] + hd["tab"]) + hd["t"], hd["z1"] + hd["tab"]),
                          (y_out(hd["z1"] + hd["tab"]), hd["z1"] + hd["tab"])], fc=hoodc, ec="k", lw=0.6))
    g = GLANDS["M16"]
    ax.add_patch(Rectangle((gi, zg - 8.0), fo - gi, 16.0, fc=brass, ec="k", lw=0.6))
    ax.add_patch(Rectangle((fi - g["locknut_t"], zg - g["locknut_af"] / 2), g["locknut_t"], g["locknut_af"], fc=brass,
                           ec="k", lw=0.6))
    ax.add_patch(Rectangle((fo, zg - g["af"] / 2), 23.5, g["af"], fc=brass, ec="k", lw=0.6))
    ax.add_patch(Rectangle((gi, zg - 4.5), fo + 23.5 - gi, 9.0, fc="white", ec="k", lw=0.5))
    od = sum(CABLES["J4"]["od"]) / 2
    ax.add_patch(Rectangle((fo + 23.5, zg - od / 2), 16.0, od, fc="#37474f", ec="k", lw=0.6))
    # cores
    ze = bz[0] + 4.5
    for dz in (-1.2, 0.0, 1.2):
        ax.plot([X(t["plug_rear_u"]), X(t["plug_rear_u"]) + 6, gi - 5, gi + 2], [ze, ze, zg + dz, zg + dz],
                color="#ef6c00", lw=1.3)
    # notes
    kw = dict(fontsize=8.2, ha="left", va="center")
    ax.annotate("existing cutout: z %.1f to %.1f.\nThe plug's body hangs %.1f mm below its lower edge" % (
        cz[0], cz[1], t["plug_below_cutout_mm"]), xy=(y_out(cz[0]) - 0.8, cz[0] - 1.0), xytext=(69, -6.5),
        arrowprops=dict(arrowstyle="->", lw=0.8), **kw)
    ax.annotate("cutout the plug needs:\nz %.1f to %.1f (blue dashes)" % (nz[0], nz[1]), xy=(y_in(nz[1]) - 0.7, nz[1]),
                xytext=(41, 27.5), color="#1565c0", arrowprops=dict(arrowstyle="->", lw=0.8, color="#1565c0"), **kw)
    ax.annotate("clamp screw axis: %.1f mm %s the wall's\noutside face, %.1f mm inside the lid's edge" % (
        abs(t["screw_axis_vs_real_wall_outside_mm"]),
        "inside" if t["screw_axis_vs_real_wall_outside_mm"] < 0 else "outside",
        -t["screw_axis_vs_lid_edge_mm"]), xy=(sx, 50), xytext=(66, 52), arrowprops=dict(arrowstyle="->", lw=0.8), **kw)
    free = hgeo["gland_inner_u"] - t["plug_rear_u"]
    ax.annotate("", xy=(X(t["plug_rear_u"]), 27.5), xytext=(gi, 27.5), arrowprops=dict(arrowstyle="<->", lw=0.9))
    ax.text((X(t["plug_rear_u"]) + gi) / 2, 29.0, "%.1f mm for the cores" % free, fontsize=8.2, ha="center")
    ax.annotate("M16 EMC gland: clamps 4.5 to 9 mm.\nThe 12-core cable is %.1f to %.1f mm" % CABLES["J4"]["od"],
                xy=(fo + 23.5, zg + 5.5), xytext=(fo + 3, 41), arrowprops=dict(arrowstyle="->", lw=0.8), **kw)
    ax.text(fo - 15.5, hd["z1"] + 1.3, "hood, 1.5 mm aluminum", fontsize=8)
    ax.text(41, Z_TOP - 0.85, "board", color="white", fontsize=7.5, va="center")
    ax.text(47.2, Z_TOP + 6.0, "header", color="white", fontsize=7.5, va="center")
    ax.text(-Y_EDGE + 0.5, bz[0] + 1.4, "plug body", color="white", fontsize=7.5, va="center")
    ax.text(41, 55.0, "lid", fontsize=7.5, va="center")
    ax.text(41, 1.2, "floor", fontsize=7.5, va="center")
    ax.annotate("wall: %.1f mm thick,\n2° draft on both faces" % (y_out(40) - y_in(40)), xy=(y_in(40) + 0.3, 40),
                xytext=(41, 41), arrowprops=dict(arrowstyle="->", lw=0.8), **kw)
    ax.set_xlim(40, 132)
    ax.set_ylim(-10, 64)
    ax.set_aspect("equal")
    ax.set_xlabel("distance from the box's center line toward the connector side, mm")
    ax.set_ylabel("height above the box's underside, mm")
    ax.set_title("Section through STATUS IN (J4): real 1590D wall (Hammond drawing), KEFA KF2EDGR/KF2EDGK-3.81 "
                 "(data sheet), hood and M16 gland (earlier model)", fontsize=9.5)
    ax.grid(True, lw=0.3, alpha=0.5)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main():
    remeasure_kicad()
    terms = {r: terminal(r) for r in TERMS}
    hd, hgeo = hood(terms)
    out = dict(
        what="Installed-fit checks B, C and F for the FT-1 scan controller's enclosure (issue 551)",
        frame="box frame of enclosure/scan_enclosure.py; u = distance outward from the board's connector edge",
        wall=dict(source=WALL["source"], inside_half_width_mm=WALL["inside"], outside_half_width_mm=WALL["outside"],
                  thickness_at_z={str(z): R(y_out(z) - y_in(z)) for z in (5, 12.1, 18.35, 20, 30, 41, 52)},
                  outside_inboard_of_model_at_z={str(z): R(Y_OUT_MODEL - y_out(z)) for z in (5, 12.1, 18.35, 20, 41)}),
        kicad_models=KICAD, B_dsub=dsub(), B_terminals=terms, B_usb=usb(), C_hood=hd,
        F_strain_relief=[
            dict(cable="XY2-100 (DB-25)", held_by="two 4-40 jackscrews; the backshell clamps the cable",
                 gap="as routed J2's flange is 2.2-2.4 mm behind the wall, so plug loads go into J2's solder joints "
                     "and board locks unless a spacer clamps the flange to the wall",
                 smallest_fix="a 2.3 mm conductive spacer frame between flange and wall (also the shell's bond)"),
            dict(cable="USB micro-B", held_by="the receptacle's latch springs only",
                 gap="no strain relief; a pull or a knock goes into the Pico's receptacle",
                 smallest_fix="an adhesive or screwed tie mount on the end wall or bench within 100 mm of the plug"),
            dict(cable="LASER, STATUS IN", held_by="the EMC glands (jacket and braid), if the cable's OD is in range",
                 gap="the 12-core STATUS IN cable is too big for M16, so as specified it is not held at all",
                 smallest_fix="a 5- or 7-core shielded cable of 9 mm or less, or an M20 gland and a wider hood"),
            dict(cable="24 V", held_by="the polyamide gland", gap="none if the cable is 4-10 mm",
                 smallest_fix="none"),
            dict(cable="all three hood cables", held_by="the hood's three M3 screws tapped in the casting",
                 gap="the wall is %.1f mm there (about %.0f threads), not 2.7 mm" % (
                     hd["hood_tab_wall_thickness_mm"], hd["hood_tab_threads_m3"]),
                 smallest_fix="M3 screws through clearance holes with nuts and tooth washers inside"),
            dict(cable="PE bond", held_by="ring lug on the M5 stud", gap="none", smallest_fix="none"),
        ])
    (HERE / "connectors.json").write_text(json.dumps(out, indent=1) + "\n")
    figure(terms["J4"], hgeo, HERE / "hood_section.png")
    for r, t in terms.items():
        print(r, t["verdict"], "body z", t["plug_body_z"], "cutout z", t["cutout_z"], "below", t["plug_below_cutout_mm"],
              "above", t["plug_above_cutout_mm"], "side", t["side_clearance_mm"], "need", t["cutout_z_needed"])
    print("dsub", json.dumps(out["B_dsub"]["cases"], indent=1))
    print("hood", json.dumps({k: v for k, v in hd.items() if k != "spacing"}, indent=1))
    print("spacing", json.dumps(hd["spacing"], indent=1))


if __name__ == "__main__":
    main()
