"""Three small checks on the head's joints, from the makers' sheets and the repo's tables (no file of the repo changed).
1. MK-09a's four M6 (fab/out/pieces.json, 'PATTERN EST.') against SCANLAB's entrance-face pattern as the repo's own
   vendor table reads it off SCANLAB's drawing (cad/vendor/laser-optics/lo_parts.py HS25_ENTRANCE).
2. The Y mirror against the lens's first surface: SCANLAB's input axis 30.0 above the housing's bottom face plus the
   4.6 objective plate, against LINOS's nose (20.5 above flange A), first vertex (m2 - m2m = 4.5 below the nose's
   edge) and recommended distances m2 23.0 / m2m 18.5.
3. The scan field the T3 blanks need against SCANLAB's typical angles (2003 sheet: +-0.26 and +-0.40 rad).
"""
import json, math, pathlib
OUT = pathlib.Path(__file__).parent
HB, LAY = 351.29, -30.0
Y_IN, Z_IN = LAY - 29.88, HB + 30.0
# (b along +z, c along +y) from the input axis
M6 = [(34.93, 57.15), (34.93, -38.1), (119.93, -38.1)]
H7 = [(0.0, 57.15), (0.0, -38.1)]
M4 = [(b, c) for b in (-13.0, 13.0) for c in (-25.0, 25.0)]
w = lambda bc: (round(Y_IN + bc[1], 2), round(Z_IN + bc[0], 2))
mk09a = [(40.0, 10.0), (112.0, 10.0), (50.0, 70.0), (100.0, 70.0)]          # part x = world y + 135.85, part y = world z - 356.29
mk09a_w = [(round(x - 135.85, 2), round(y + 356.29, 2)) for x, y in mk09a]
res = dict(scanlab_M6_world_yz=[w(p) for p in M6], scanlab_6H7_world_yz=[w(p) for p in H7],
           scanlab_M4_world_yz=[w(p) for p in M4], mk09a_holes_A_world_yz=mk09a_w, mk09a_plate_z=(356.29, 456.29))
print("SCANLAB 3 x M6 (y, z):", res["scanlab_M6_world_yz"], " 2 x 6H7:", res["scanlab_6H7_world_yz"])
print("MK-09a holes A (y, z):", mk09a_w, " plate z 356.29 to 456.29")
for p in res["scanlab_M6_world_yz"]:
    d = min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in mk09a_w)
    print("   head M6 at %s: nearest MK-09a hole %.1f mm away%s" % (p, d, "; above the plate's top edge" if p[1] > 456.29 else ""))
# POWER IN socket (DE-9) on the entrance face against the fab plate (no window in fab's piece)
yc, zc = LAY + 60.12 - 31.0, HB + 100.9
print("POWER IN (DE-9) center y %.2f z %.2f, its shell about z %.1f to %.1f: under fab's MK-09a (to z 456.29) by %.1f mm"
      % (yc, zc, zc - 15.4, zc + 15.4, 456.29 - (zc - 15.4)))

# 2. mirror against lens
axis_above_A = 30.0 + 4.6
nose, vertex = 20.5, 20.5 - (23.0 - 18.5)
print("\nY mirror axis above flange A: %.1f (LINOS asks %.1f); to the nose's edge %.1f (asks 18.5); to the first vertex %.1f (asks 23.0)"
      % (axis_above_A, 18.5 + nose, axis_above_A - nose, axis_above_A - vertex))
rows = []
for Lh in (20.0, 23.0, 25.0):                    # mirror half-length along its tilt direction (est.; 22.6 passes 25 mm at 33.5 deg)
    for beta in (45.0, 45.0 + 11.46, 45.0 + 20.0):   # rest, full optical 0.40 rad, an unpowered mirror against a +-20 deg stop (est.)
        dz, r = Lh * math.sin(math.radians(beta)), Lh * math.cos(math.radians(beta))
        glass = vertex + r * r / (2 * 100.0)     # concave first surface, R about 100 (scaled off the sheet's sketch, est.)
        tip = axis_above_A - dz
        rows.append(dict(half_length=Lh, mirror_angle=beta, tip_above_A=round(tip, 1), tip_radius=round(r, 1),
                         glass_above_A=round(glass, 1), clearance=round(tip - glass, 1),
                         clearance_with_LINOS_m2=round(tip + (18.5 + nose - axis_above_A) - glass, 1)))
        print("   mirror half-length %.0f at %.1f deg: tip %.1f above A at r %.1f; glass there %.1f: clearance %+.1f mm (%+.1f with a 4.4 mm ring)"
              % (Lh, beta, tip, r, glass, tip - glass, rows[-1]["clearance_with_LINOS_m2"]))
res["mirror_lens"] = rows

# 3. field
f = 254.4
a1, a2 = 0.26 * f, 0.40 * f
corner = (52.0, 61.0)
e = (corner[0] / a1) ** 2 + (corner[1] / a2) ** 2
print("\nfield semi-axes at f 254.4: +-%.1f (along the entrance beam, x) by +-%.1f (y; the lens gives +-78.5); T3 far corner %s from the lens"
      " axis: ellipse sum %.3f (1 = the edge), x allowed at y 61: +-%.1f" % (a1, a2, corner, e, a1 * math.sqrt(1 - (61 / a2) ** 2)))
res["field"] = dict(semi_x=a1, semi_y=a2, corner=corner, ellipse_sum=e)
json.dump(res, open(OUT / "head_checks.json", "w"), indent=1)
