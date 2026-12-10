"""Optical checks of the monitoring parts against their real geometry (issue 353): writes out/optics.json and prints
a summary.

1. Layer camera (MON1): rays from the field's corners and edges to the real lens's entrance pupil (mon_parts.
   camera_stack: the pupil is an estimate, LENS[...]['pupil']) through every aperture in front of it: the door's Ø28
   bore (the cube: its top plate's Ø26 bore along the axis), MK-19b's Ø23 bore, the FESH1000's Ø21.1 clear aperture
   and its SM1RR in MK-19b, the lens's front aperture. Each ray is a cone from the point to the pupil's f/2.8 disc;
   the margin is the aperture's radius less the cone's offset from the aperture's axis and its radius where it
   crosses (negative: vignetted).
2. Raking lights (MON2, MON3): the share of the field the LED reaches as drawn (on an SM1T2 in MK-21a, no
   condenser), a point source at its emitter through every aperture on its axis; and, for comparison, the Ø22
   collimated beam of PR 294's ACL2520U.
3. Coaxial photodiode (MON4): the pinhole's field on the plate through the f-theta (f 254.4) and the AC254-050-B, the
   dichroic's clear aperture against the 5 mm beam, and the spot the cone from the pinhole leaves on the PDA36A2's
   3.6 mm die (the foil 2.69 in front of it, the P500K in the PDA's own SM1 adapter).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import ft_model as M  # noqa: E402
import mon_parts as MP  # noqa: E402

N_CAM = 2.8


def field_points(state, bed):
    dz = M.levels(state)["dz"]
    if M.bed_of(state, bed) == "t3":
        x0, x1, y0, y1 = M.field_rect(state, bed)
        xs, ys = np.linspace(x0, x1, 9), np.linspace(y0, y1, 5)
        pts = [(x, y) for x in xs for y in (y0, y1)] + [(x, y) for y in ys for x in (x0, x1)]
    else:
        pts = [(19.0 * math.cos(a), 19.0 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)]
    return [np.array((x, y, dz)) for x, y in pts], ("the blanks' 104 x 45 outline" if M.bed_of(state, bed) == "t3"
                                                    else "the Ø38 plate edge")


def _cross_plane(Q, P, c, n):
    """Where the segment from Q to P crosses the plane (c, n): the point and the fraction t from P (0) to Q (1)."""
    d = Q - P
    den = float(np.dot(d, n))
    if abs(den) < 1e-9:
        return None, None
    t = float(np.dot(c - P, n)) / den
    return P + t * d, t


def camera(state, bed=None):
    cam = M.camera_geometry(state, bed)
    st = MP.camera_stack(cam)
    W, u = np.array(cam["W"]), np.array(cam["u"])
    pu = np.array(MP.port_axis(cam))
    L = M.levels(state)
    Pp = W + st["s_pupil"] * u
    r_ep = cam["f_mm"] / N_CAM / 2
    zv = np.array((0.0, 0.0, 1.0))
    lens = MP.LENS[st["model"]]
    z_in = W + (L["roof_in"] - W[2]) * zv
    s_w = st["s_window"]
    s_f = s_w + MP.MK19["slide"][1] + MP.MK19["win"][1]
    # (name, plane point, plane normal, aperture axis point, axis direction, radius)
    if state == "FT-1V":
        ap = [("top plate's tilted bore Ø26, inner face", z_in, zv, W, pu, 13.0),
              ("top plate's tilted bore Ø26, outer face", W, zv, W, pu, 13.0)]
    else:
        ap = [("door bore Ø28, inner face", z_in, zv, W, zv, 14.0),
              ("door bore Ø28, outer face", W, zv, W, zv, 14.0)]
    ap += [("MK-19b bore Ø23, on the face", W, zv, W, pu, MP.MK19B["bore"] / 2),
           ("MK-19b bore Ø23, at the seat floor", W + s_w * pu, pu, W, pu, MP.MK19B["bore"] / 2),
           ("FESH1000 clear aperture Ø21.1, front", W + s_f * pu, pu, W, pu, 10.55),
           ("FESH1000 clear aperture Ø21.1, back", W + (s_f + 3.5) * pu, pu, W, pu, 10.55),
           ("SM1RR bore Ø22.9", W + (s_f + 3.5 + MP.SM1["ring_t"]) * pu, pu, W, pu, MP.SM1["ring_bore"] / 2),
           (f"lens front aperture Ø{lens['front_ap']:g}", W + st["s_lens"] * u, u, W, u, lens["front_ap"] / 2)]
    pts, what = field_points(state, bed)
    rows = []
    for name, c, n, c0, ax, r in ap:
        worst = None
        for Q in pts:
            X, t = _cross_plane(Q, Pp, c, n)
            if X is None:
                continue
            v = X - c0
            off = np.linalg.norm(v - np.dot(v, ax) * ax)
            m = r - off - r_ep * (1 - t)
            if worst is None or m < worst[0]:
                worst = (m, Q)
        rows.append(dict(aperture=name, radius_mm=round(r, 2), worst_margin_mm=round(worst[0], 2),
                         worst_point=[round(v, 1) for v in worst[1][:2]], vignetted=bool(worst[0] < 0)))
    return dict(state=state, bed=M.bed_of(state, bed), lens=st["model"], f_mm=cam["f_mm"],
                tilt_deg=round(cam["tilt_deg"], 1), port_tilt_deg=round(st["port_tilt_deg"], 1),
                off_port_axis_deg=round(st["off_port_deg"], 2), pupil_above_port_mm=round(st["s_pupil"], 1),
                pupil_d_f2_8_mm=round(2 * r_ep, 2), field=what, apertures=rows)


def light(state, key, bed=None):
    """The LED as drawn (a point source at its emitter, on the SM1T2 in MK-21a) against every aperture on its axis: the
    block's Ø22 bore where it meets the wall's face and at the seat floor, the FESH1000's Ø21.1 and its SM1RR, the
    SM1T2's Ø24 bore, and the wall's own hole (box: Ø28 along the wall's normal; cube: Ø24 along the light's axis).
    Before (PR 294's light): the ACL2520U collimating the LED into a Ø22 beam along the axis."""
    lg = M.light_geometry(state)[key]
    wall_t = M.P["cube_plate_t"] if state == "FT-1V" else M.P["box_t"]
    n = np.array((-1.0, 0.0, 0.0) if lg["n"] == "-x" else (0.0, -1.0, 0.0))
    u, p = np.array(lg["u"]), np.array(lg["port_in"])
    O = p + u * (wall_t + 1.0) / float(np.dot(u, n))
    s_w, s_end = MP.mk21a_stations(lg["el"])
    s_f = s_w + MP.MK19["slide"][1] + MP.MK19["win"][1]
    E = np.array(MP.light_emitter(lg, wall_t))
    aps = [("MK-21a bore Ø22, on the wall's face", O, n, O, u, MP.MK21["bore"] / 2),
           ("MK-21a bore Ø22, at the seat floor", O + s_w * u, u, O, u, MP.MK21["bore"] / 2),
           ("FESH1000 clear aperture Ø21.1", O + (s_f + 3.5) * u, u, O, u, 10.55),
           ("SM1RR bore Ø22.9", O + (s_f + 3.5 + MP.SM1["ring_t"]) * u, u, O, u, MP.SM1["ring_bore"] / 2),
           ("SM1T2 bore Ø24", O + (s_end + MP.SM1T2["ring_t"]) * u, u, O, u, MP.SM1T2["bore"] / 2)]
    if state == "FT-1V":
        aps += [("cube plate's Ø24 bore, inner face", O - wall_t * n, n, O, u, 12.0)]
    else:
        aps += [("box wall's Ø28 hole, inner face", O - wall_t * n, n, O, n, 14.0)]
    pts, what = field_points(state, bed)
    reached, limits, before = 0, {}, 0
    for Q in pts:
        ok = True
        for name, c, nn, c0, ax, r in aps:
            X, _ = _cross_plane(Q, E, c, nn)
            v = X - c0
            if np.linalg.norm(v - np.dot(v, ax) * ax) > r:
                ok = False
                limits[name] = limits.get(name, 0) + 1
        reached += ok
        w = Q - O
        before += np.linalg.norm(w - np.dot(w, u) * u) <= MP.MK21["bore"] / 2
    half = math.degrees(math.atan(MP.MK21["bore"] / 2 / float(np.dot(E - O, u) - s_w)))
    return dict(state=state, light=key, elevation_deg=lg["el"], field=what,
                emitter_to_field_center_mm=round(float(np.linalg.norm(E - np.mean(pts, axis=0))), 1),
                as_drawn=dict(what="MCWHL7 on an SM1T2 in MK-21a, no condenser", cone_half_angle_deg=round(half, 1),
                              field_reached_pct=round(100.0 * reached / len(pts), 1),
                              points_cut_by={k: v for k, v in sorted(limits.items(), key=lambda kv: -kv[1])}),
                before=dict(what="ACL2520U collimating the LED in an SM1L10: a Ø22 beam",
                            field_reached_pct=round(100.0 * before / len(pts), 1)))


def photodiode():
    efl, f_d, pin = 254.4, 50.0, MP.P5K["pin"]
    beam = M.P["beam_d"]
    ca = 0.9 * 25.4                                            # DMSP1000 clear aperture: >90 % of the diameter
    _, st = MP.photodiode_branch()
    gap = st["foil_to_detector"]
    die = 3.6                                                  # the PDA36A2's 3.6 x 3.6 mm photodiode

    def spot(d_ret):                                           # the cone from the pinhole, at the die
        return pin + 2.0 * gap * d_ret / 2.0 / f_d

    rows = []
    for what, d in (("the return as wide as 1.5 x the laser beam", 1.5 * beam),
                    ("the filters' clear aperture (Ø21.1)", 21.1), ("the doublet's full Ø25.4 (f/2)", 25.4)):
        rows.append(dict(return_beam=what, d_mm=round(d, 1),
                         cone_half_angle_deg=round(math.degrees(math.atan(d / 2 / f_d)), 1),
                         spot_on_die_mm=round(spot(d), 2), fits_die=spot(d) <= die))
    old_gap = 6.56 + 0.65                                      # 3f8aefc: the PDA 6.56 behind the mount's face
    return dict(field_on_plate_mm=round(pin * efl / f_d, 2), field_note="Ø500 µm pinhole at the AC254-050-B's focus, "
                "through the LINOS f-theta (EFL 254.4) for a collimated return",
                dichroic_clear_ellipse_mm=[round(ca, 1), round(ca * math.cos(math.radians(45)), 1)],
                laser_beam_d_mm=beam, beam_margin_mm=round(ca * math.cos(math.radians(45)) / 2 - 1.5 * beam / 2, 1),
                filters="FESH1000 and FBH700-40 in the collimated return, ahead of the doublet (normal incidence)",
                pinhole_foil_to_die_mm=round(gap, 2), die_mm=die, spots=rows,
                before=dict(what="this branch's first draw (3f8aefc): the P500K in the ST1XY-S, the PDA36A2 behind a "
                            "4 mm stub that is not a real part, the filters in the f/2 cone after the doublet, the focus "
                            "on the mount's face (the foil is 0.65 in)", foil_to_die_mm=old_gap,
                            spot_on_die_f2_mm=round(pin + 2.0 * old_gap * 25.4 / 2 / f_d, 2)),
                stations_mm={k: (round(v, 2) if isinstance(v, float) else [round(x, 2) for x in v]) for k, v in st.items()})


def main():
    out = dict(camera=[camera("FT-0"), camera("FT-1", "t3"), camera("FT-1", "d40"), camera("FT-1V")],
               lights=[light(s, k, b) for s, b in (("FT-0", None), ("FT-1", "t3"), ("FT-1", "d40"), ("FT-1V", None))
                       for k in ("MON2", "MON3")],
               photodiode=photodiode())
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / "optics.json", "w"), indent=1)
    for c in out["camera"]:
        print(f"{c['state']} {c['bed']} {c['lens']}: port {c['port_tilt_deg']} deg, camera {c['off_port_axis_deg']} deg "
              f"off it; pupil {c['pupil_above_port_mm']} mm above the port, f/2.8 pupil Ø{c['pupil_d_f2_8_mm']}")
        for r in c["apertures"]:
            print(f"   {r['aperture']:42s} margin {r['worst_margin_mm']:7.2f} mm{'  VIGNETTED' if r['vignetted'] else ''}")
    for lg in out["lights"]:
        print(lg["state"], lg["light"], "as drawn", lg["as_drawn"]["field_reached_pct"], "%",
              lg["as_drawn"]["points_cut_by"], "; before (collimated)", lg["before"]["field_reached_pct"], "%")
    print(out["photodiode"])


if __name__ == "__main__":
    main()
