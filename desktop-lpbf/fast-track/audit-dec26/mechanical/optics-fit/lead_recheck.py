"""Lead run's second-way checks of the optics helper's must-fix and should-fix items.
Inputs are the two makers' sheets as the lead run read them (not the helper's tables) and the fab pack at 499a3a4:
  LINOS 4401-288-000-20 data sheet (2021.12-V4): m2 mechanical 18.5, m2 23.0, nose 20.5 above flange A,
      M85 x 1 thread 6.7 long (detail Y), FFL 344.8, WD 296.2
  SCANLAB hurrySCAN 25 sheet (06/2002): entrance face 3 x M6 and 2 x 6H7 at 34.93/85 up and 57.15/38.1 across from
      the beam axis, beam axis 30 above the bottom face and 50 from one side; beam displacement 29.88;
      aperture 25; scan angles 0.52 and 0.80 rad (optical, full)
  fab/out/pieces.json: MK-09a pos and holes A
Run: python lead_recheck.py > lead_recheck.json"""
import json, math
out = {}

# 1. head pattern: world (y, z); head bottom z 351.29, head's -y face y -109.88 (built model's bounding box)
zb, y_face = 351.29, -109.88
ya, za = y_face + 50.0, zb + 30.0                       # beam-in axis
m6 = [(ya + 57.15, za + 34.93), (ya - 38.1, za + 34.93), (ya - 38.1, za + 34.93 + 85.0)]
pins = [(ya + 57.15, za), (ya - 38.1, za)]
mk09a = [(px - 135.85, py + 356.3) for px, py in ((40.0, 10.0), (112.0, 10.0), (50.0, 70.0), (100.0, 70.0))]
near = [min(math.dist(a, b) for b in mk09a) for a in m6]
out["head_pattern"] = dict(beam_axis_yz=[round(ya, 2), round(za, 2)], scanlab_m6=[[round(v, 2) for v in p] for p in m6],
                           scanlab_pins=[[round(v, 2) for v in p] for p in pins],
                           mk09a_holes_A=[[round(v, 2) for v in p] for p in mk09a],
                           nearest_mk09a_hole_to_each_m6_mm=[round(v, 1) for v in near],
                           plate_top_z=456.3, third_m6_above_plate_top_mm=round(m6[2][1] - 456.3, 1))

# 2. Y mirror against the lens's nose
axis_above_bottom, seat_below_bottom = 30.0, 4.6       # SCANLAB; the model's plate (from photos)
nose, m2m, m2 = 20.5, 18.5, 23.0
room = axis_above_bottom + seat_below_bottom - nose     # mirror axis to the nose's rim plane
rows = []
for ap, half_scan in ((25.0, 0.80 / 4),):               # mechanical half angle of scanner 2 = optical full / 4
    for margin in (0.0, 2.0):                           # mirror longer than the bare beam footprint by this much per end
        for ang in (45.0, 45.0 + math.degrees(half_scan), 65.0):
            half_len = ap / (2 * math.cos(math.radians(45.0) + half_scan)) + margin
            drop = half_len * math.sin(math.radians(ang))
            rows.append(dict(mirror_half_length=round(half_len, 1), mirror_angle_deg=round(ang, 1),
                             lower_edge_below_axis=round(drop, 1), edge_offset_from_lens_axis=round(half_len * math.cos(math.radians(ang)), 1),
                             clearance_to_rim_plane=round(room - drop, 1), with_linos_spacing=round(m2m - drop, 1)))
out["mirror_to_lens"] = dict(axis_to_rim_plane_as_modeled=round(room, 1), linos_recommends=m2m, short_by=round(m2m - room, 1),
                             if_seat_is_the_bottom_face=round(axis_above_bottom - nose, 1), glass_vertex_below_rim=m2 - m2m,
                             thread_length=6.7, thread_left_with_a_plain_ring_of=dict(ring=round(m2m - room, 1), left=round(6.7 - (m2m - room), 1)),
                             cases=rows)

# 3. tilt about the bed point: shifts in y at each height
def shift(z, deg): return z * math.tan(math.radians(deg))
out["tilt"] = {f"{d} deg": dict(lens_exit_z298=round(shift(298.09, d), 2), collar_spigot_z288=round(shift(288.09, d), 2),
                                 lid_top_z165=round(shift(165.72, d), 2), wedge_across_tube_95=round(95.25 * math.tan(math.radians(d)), 2),
                                 back_beam_rise_over_329=round(329.2 * math.tan(math.radians(d)), 2)) for d in (1.0, 1.5)}
out["tilt"]["radial_play_tube_on_spigot"] = 0.95

# 4. dump: thin lens f -12.24 at height h above focus; Kentek face/tip/cone base depths from the helper's reading of the drawing
f, P = 12.24, 400.0
def dia(h, L): 
    s = h * f / (h - f); return 5.0 * h / 254.0 * (1 + L / s)
def peak(d): return 2 * P / (math.pi * (d / 20.0) ** 2)   # W/cm2, d = 1/e2 diameter in mm
z_face = -52.7 + 28.0 + 114.3                           # deck top + elbow fittings (est.) + body
rows = []
for name, h in (("holder in", 122.0), ("holder out", 155.0), ("lens in the window seat", 168.0)):
    L0 = h - z_face
    rows.append(dict(layout=name, lens_z=h, beam_on_lens=round(5 * h / 254, 2), at_face=round(dia(h, L0), 1), at_tip_17_in=round(dia(h, L0 + 17), 1),
                     peak_at_tip_W_cm2=round(peak(dia(h, L0 + 17))), on_a_9deg_cone=round(peak(dia(h, L0 + 17)) * math.sin(math.radians(9)))))
h = 120.0; s = h * f / (h - f); L26 = s * (26.0 / (5 * h / 254) - 1)
out["dump"] = dict(face_z=round(z_face, 1), rows=rows, readme_plan=dict(lens_z=120, target_below_lens_for_26mm=round(L26, 1), target_z=round(120 - L26, 1),
                   deck_top_z=-52.7, floor_z=-62.7, room_under_target_to_deck=round(120 - L26 + 52.7, 1), kentek_body_len=114.3))
clip = math.exp(-2 * (2.7 / (5 * 168 / 254 / 2)) ** 2) * P
out["dump"]["lens_clip_W_at_168_ca_5p4"] = round(clip, 2)

# 5. cover-slide holder's Ø92 opening at its lower lip, T3 plate's far corner, pivot heights
rows = []
for H in (394.3, 460.0):
    for zlip in (120.0, 125.5):
        k = 1 - zlip / H
        cx, cy = 56.0 * k, -30.0 + 64.0 * k
        r = math.hypot(cx - 0.0, cy + 3.0) + 1.5 * 2.5 * zlip / 254.0
        rows.append(dict(pivot=H, lip_z=zlip, margin_mm=round(46.0 - r, 1)))
out["holder_bore_92"] = rows

# 6. field: T3 corners against the head's typical field at f 254.4 (semi-axes f * optical half angle)
a, b = 254.4 * 0.52 / 2, 254.4 * 0.80 / 2
out["field"] = dict(semi_axes=[round(a, 1), round(b, 1)],
                    blank_corner=dict(xy_from_lens_axis=[52, 61], long_axis_along_y=round(math.hypot(52 / a, 61 / b), 3), long_axis_along_x=round(math.hypot(52 / b, 61 / a), 3)),
                    plate_corner=dict(xy_from_lens_axis=[56, 64], long_axis_along_y=round(math.hypot(56 / a, 64 / b), 3), long_axis_along_x=round(math.hypot(56 / b, 64 / a), 3)))
print(json.dumps(out, indent=1))
