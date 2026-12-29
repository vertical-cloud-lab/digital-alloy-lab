"""C-38 to C-42: PR 506's own drawings (wiring/make_drawings.py, 2837a3a) against PR 294's model (499a3a4).

    python3 -I pr506_drawings.py > pr506_drawings.txt

Plain arithmetic, no solid model, so it is independent of the helper's cadquery sweep it re-checks. Every input is
copied here with the line it comes from; nothing is imported from the repo.

C-38  the beam-tube switch bracket (make_drawings.py lines 356-378): where its two M4 holes land on the lens collar
      MK-10c, and the angle at which the opening door first meets the bracket's plate or its lower switch.
C-39  the window ring's two M3 taps for the temperature switches (lines 408-417) against the window flange.
C-40  the relief cap's three screw holes (lines 449-456) against the cap's own wall.
C-41  the back panel's protective-earth stud E1 (wiring/out/holes-back-panel.csv line 44) against the panel's own
      mounting studs (PR 294 desktop-lpbf/cad/vendor/electronics/catalog.py lines 33-36, enclosures.py line 76).
"""
import math

out = []


def say(s=""):
    out.append(s)


# ---------------------------------------------------------------------------------------------------------------------
# Inputs (PR 294 499a3a4 unless marked PR 506)
# ---------------------------------------------------------------------------------------------------------------------
TUBE_C = (0.0, -10.0)       # cad/ft_model.py line 281: P["win_t3"] tube_c, the beam tube's axis (world x, y)
WIN_C = (0.0, -6.5)         # line 281: P["win_t3"] c, the window stack's center
LENS_TO_TUBE = (0.0, 20.0)  # fab/parts.py line 1925: the tube's center from the lens axis (0, 20)
LENS_C = (TUBE_C[0] - LENS_TO_TUBE[0], TUBE_C[1] - LENS_TO_TUBE[1])      # (0, -30)
COLLAR_RO = 68.0            # fab/parts.py line 1932: ro = 68.0 about the lens axis
LENS_D = 119.8              # cad/ft_model.py line 133: lens_d
SPIG_R, SPIG_W = 43.5, 1.5  # ft_model.py line 290 P["win_t3"] spigot (43.5, 3.0); fab/parts.py line 598 SPIG_W
RI = LENS_D / 2 + 0.7       # fab/parts.py line 1932
BORE_R = min(SPIG_R - SPIG_W, RI - math.hypot(*LENS_TO_TUBE) - 0.6)     # fab/parts.py line 1942: the floor's tube bore
RING_OR = 60.0              # ft_model.py line 283: ring_or (window ring MK-02a, D120)
FLANGE_OR = RING_OR         # ft_model.py line 1522: fl_ = cyl(ro, ...): the flange is the ring's D120 too
TUBE_OR = 47.5              # ft_model.py line 290: tube_or (half-shells D95)
RING_H = 5.0 + 2.5          # ft_model.py line 1517: hr = wt + 2.5 (window 5 mm)
FLANGE_H = 6.0              # line 1522
SPIGOT_LO = (45.5, 3.0)     # line 292: the flange's spigot D91 x 3 about the tube's center
LENS_BOT = 298.092          # PR 294 ft_model levels("FT-1") (the helper's printout; collar floor underside = lens_bot - 10)
DOOR_OPEN_DEG = 21.0        # ft_model.py line 195: door_open_deg, the angle the bed swap opens the door to
BOXES = {                   # hinge axis (world y, z) and the door's outer face (world z)
    # door's front and back edges in world y, from checks/wiegmann_step.json door_datum: the Saginaw model's door
    # (-100.29, 194.99) and the Wiegmann's over its rolled lip (-90.18, 178.39). The Wiegmann's hinge axis and door top
    # are the first attempt's helper's measurement of the maker's STEP placed by the Dec 12 fit check's rule.
    "Saginaw (the model)": dict(hinge=(188.0, 154.6), top=165.725, door_y=(-100.29, 194.99)),   # ef-checks.json swing.box_lid; roof_out
    "Wiegmann (maker's STEP, placed as the Dec 12 fit check places it)": dict(hinge=(190.55, 143.68), top=164.854,
                                                                            door_y=(-90.18, 178.39)),
}
# PR 506 make_drawings.py, tube-switch-bracket (frame: "the tube's axis ... y up = the model's z, from the collar's
# underside z 285"): plate x -70..70, z 200..285; foot 36 long bent toward the tube; holes C1, C2 at x +-15, 26 from
# the bend, "M4 into a new M4 tap in the lens collar's underside at r 58 (MK-10)"; switch 1 at z 262, switch 2 at
# z 222, each body +-15.5 about its center in z; switch 2 spans x -30..66, switch 1 x -66..30.
PLATE_Z = (200.0, 285.0)
SW = {"switch 2 (lower)": (222.0 - 15.5, 222.0 + 15.5), "switch 1 (upper)": (262.0 - 15.5, 262.0 + 15.5)}
SW_DEPTH = 30.0             # estimate: a D4NS lying on its side stands about 30 mm off the plate (not in the drawing)
HOLE_X, HOLE_FROM_BEND, R_STATED = 15.0, 26.0, 58.0
PLATE_T = 3.0

# ---------------------------------------------------------------------------------------------------------------------
say("C-38a. The bracket's two M4 holes against the lens collar MK-10c (plan view, world x, y)")
say(f"  lens axis {LENS_C}, tube axis {TUBE_C}; collar rim r {COLLAR_RO} about the lens axis; the floor's tube bore "
    f"r {BORE_R:.2f} about the tube axis")
rim_y = LENS_C[1] + math.sqrt(COLLAR_RO ** 2 - HOLE_X ** 2)
bore_y = TUBE_C[1] + math.sqrt(BORE_R ** 2 - HOLE_X ** 2)
say(f"  at x = +-{HOLE_X:g}: metal runs from y {bore_y:.2f} (bore's edge) to y {rim_y:.2f} (rim): a band "
    f"{rim_y - bore_y:.2f} mm wide")
readings = {}
for name, c in (("r 58 about the tube axis (the drawing's own frame)", TUBE_C), ("r 58 about the lens axis (the collar's center)", LENS_C)):
    y = c[1] + math.sqrt(R_STATED ** 2 - HOLE_X ** 2)
    r_tube = math.hypot(HOLE_X - TUBE_C[0], y - TUBE_C[1])
    r_lens = math.hypot(HOLE_X - LENS_C[0], y - LENS_C[1])
    where = ("in the air, %.2f mm outside the rim" % (r_lens - COLLAR_RO)) if r_lens > COLLAR_RO else (
        ("in the bore, %.2f mm inside its edge" % (BORE_R - r_tube)) if r_tube < BORE_R else "in the metal")
    readings[name] = y
    say(f"  {name}: hole at y {y:.2f}; r {r_tube:.2f} from the tube axis, r {r_lens:.2f} from the lens axis: {where}")
mid = (bore_y + rim_y) / 2
say(f"  a hole in the middle of the band would be at y {mid:.2f} (r {math.hypot(HOLE_X, mid - TUBE_C[1]):.2f} from the "
    f"tube axis); the bend line then sits at y {mid + HOLE_FROM_BEND:.2f}")
say(f"  the collar floor's underside is at z {LENS_BOT - 10:.2f}; the drawing's 'underside z 285' is the spigot's "
    f"lower end ({LENS_BOT - 10 - 3:.2f})")
say()


# ---------------------------------------------------------------------------------------------------------------------
def rot(p, hinge, deg):
    """turn (y, z) about the hinge axis (along x) by deg, front (-y) up"""
    t = math.radians(deg)
    dy, dz = p[0] - hinge[0], p[1] - hinge[1]
    return (hinge[0] + dy * math.cos(t) + dz * math.sin(t), hinge[1] - dy * math.sin(t) + dz * math.cos(t))


def door_section(top, door_y):
    """the door and its window stack in the x = 0 section, as points on their outline (0.25 mm apart)"""
    pts = []

    def edge(a, b):
        n = max(2, int(math.dist(a, b) / 0.25))
        pts.extend((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1))
    y_front, y_back = door_y                                # the door's top face, front edge to back edge
    edge((y_front, top), (y_back, top))
    z1, z2 = top + RING_H + FLANGE_H, top + RING_H + FLANGE_H + SPIGOT_LO[1]
    ry0, ry1 = WIN_C[1] - FLANGE_OR, WIN_C[1] + FLANGE_OR    # ring and flange, D120 about the window center
    edge((ry0, top), (ry0, z1)); edge((ry0, z1), (ry1, z1)); edge((ry1, z1), (ry1, top))
    sy0, sy1 = TUBE_C[1] - SPIGOT_LO[0], TUBE_C[1] + SPIGOT_LO[0]   # the flange's spigot, D91 about the tube center
    edge((sy0, z1), (sy0, z2)); edge((sy0, z2), (sy1, z2)); edge((sy1, z2), (sy1, z1))
    return pts


def first_contact(pts, hinge, box_y, box_z, step=0.05, upto=30.0):
    d = 0.0
    while d <= upto + 1e-9:
        for p in pts:
            y, z = rot(p, hinge, d)
            if box_y[0] <= y <= box_y[1] and box_z[0] <= z <= box_z[1]:
                return round(d, 2), (round(p[0], 1), round(p[1], 2))
        d += step
    return None, None


say("C-38b. The opening door against the bracket (section at x = 0, which every piece below spans)")
say(f"  window ring and flange D{2 * FLANGE_OR:g} about y {WIN_C[1]}: +y edge at y {WIN_C[1] + FLANGE_OR:.1f}; the "
    f"bed swap opens the door to {DOOR_OPEN_DEG:g} deg")
cases = {"plate where the drawing puts it (r 58 about the tube axis)": readings["r 58 about the tube axis (the drawing's own frame)"] + HOLE_FROM_BEND,
         "plate if r 58 is about the lens axis": readings["r 58 about the lens axis (the collar's center)"] + HOLE_FROM_BEND,
         "plate with the holes moved into the collar's metal": mid + HOLE_FROM_BEND}
for bname, b in BOXES.items():
    pts = door_section(b["top"], b["door_y"])
    say(f"  {bname}: hinge axis (y {b['hinge'][0]}, z {b['hinge'][1]}), door top z {b['top']}, door from y "
        f"{b['door_y'][0]} to {b['door_y'][1]}")
    for cname, yb in cases.items():
        res = []
        a, _ = first_contact(pts, b["hinge"], (yb, yb + PLATE_T), PLATE_Z)
        res.append(f"plate {a if a is not None else '>30'} deg")
        for sname, zz in SW.items():
            a, _ = first_contact(pts, b["hinge"], (yb - SW_DEPTH, yb), zz)
            res.append(f"{sname} {a if a is not None else '>30'} deg")
        say(f"    {cname} (bend at y {yb:.1f}): first contact: " + "; ".join(res))
    # where would the switches have to go: the door assembly's highest point at 21 deg over y 30..80
    hi = {}
    for p in pts:
        y, z = rot(p, b["hinge"], DOOR_OPEN_DEG)
        k = int(y // 10) * 10
        if 30 <= k <= 80:
            hi[k] = max(hi.get(k, -1e9), z)
    say("    the door's highest point at %g deg, by 10 mm band of y: " % DOOR_OPEN_DEG
        + ", ".join(f"y {k}-{k + 10}: z {v:.1f}" for k, v in sorted(hi.items())))
    front = rot((b["door_y"][0], b["top"]), b["hinge"], DOOR_OPEN_DEG)
    say(f"    (check: the door's front edge rises {front[1] - b['top']:.1f} mm at {DOOR_OPEN_DEG:g} deg)")
    # no bracket: the door and its window stack alone against the collar's floor (r 68 about the lens axis, z 288.09 up) and its
    # spigot ring (D87 x 1.5 wall about the tube's center, z 285.09 to 288.09). The camera port, which the model says
    # binds first on the Saginaw (26 deg), is off this section and not modeled here.
    zf = LENS_BOT - 10.0
    targets = {"collar floor": ((LENS_C[1] - COLLAR_RO, LENS_C[1] + COLLAR_RO), (zf, zf + 40.0)),
               "collar spigot, front wall": ((TUBE_C[1] - SPIG_R, TUBE_C[1] - SPIG_R + SPIG_W), (zf - 3.0, zf)),
               "collar spigot, back wall": ((TUBE_C[1] + SPIG_R - SPIG_W, TUBE_C[1] + SPIG_R), (zf - 3.0, zf))}
    res = []
    for tname, (ty_, tz_) in targets.items():
        a, _ = first_contact(pts, b["hinge"], ty_, tz_, step=0.05, upto=60.0)
        res.append(f"{tname} {a if a is not None else '>60'} deg")
    say("    no bracket, the door and its window stack alone against the collar: " + "; ".join(res))
say()

# ---------------------------------------------------------------------------------------------------------------------
say("C-39. The window ring's two M3 taps for the temperature switches (PR 506 ts-window-ring)")
say(f"  ring D{2 * RING_OR:g}, flange D{2 * FLANGE_OR:g}: the annulus 'outside the retaining flange' is "
    f"{RING_OR - FLANGE_OR:.1f} mm wide")
for a in (210.0, 330.0):
    x = 54.0 * math.cos(math.radians(a)); y = WIN_C[1] + 54.0 * math.sin(math.radians(a))
    r_t = math.hypot(x - TUBE_C[0], y - TUBE_C[1])
    say(f"  tap at {a:g} deg, r 54 about the window center: (x {x:.1f}, y {y:.1f}): under the flange "
        f"(r 54 < {FLANGE_OR:g}); on the flange's top it would stand {r_t - TUBE_OR:.1f} mm outside the half-shells' "
        f"D{2 * TUBE_OR:g}, on the side the half-shells slide off (+-x)")
say()

# ---------------------------------------------------------------------------------------------------------------------
say("C-40. The relief cap's screw holes (PR 506 relief-cap; relief-body's 3 x M3 on D52)")
cup_or, cup_t, hole_r, hole_d = 28.0, 3.0, 26.0, 3.4
say(f"  cup D{2 * cup_or:g}, wall {cup_t:g} thick: r {cup_or - cup_t:g} to {cup_or:g}; holes D{hole_d} at r {hole_r:g}: "
    f"r {hole_r - hole_d / 2:.1f} to {hole_r + hole_d / 2:.1f}: the hole is wider than the wall and opens "
    f"{(cup_or - cup_t) - (hole_r - hole_d / 2):.1f} mm into the cup; the drawing shows no flange to take the screws")
say()

# ---------------------------------------------------------------------------------------------------------------------
say("C-41. The back panel's earth stud E1 against the panel's own mounting studs")
panel0, studs, stud_hole_d, nut_d = 38.89, (60.35, 549.25), 12.7, 18.9      # catalog.py: panel origin, studs, hole, nut
e1, e1_drill = (20.0, 20.0), 4.2
for sx in studs[:1]:
    s = (sx - panel0, sx - panel0)
    dist = math.dist(e1, s)
    say(f"  panel stud at panel ({s[0]:.2f}, {s[1]:.2f}) (all four are {s[0]:.2f} from both edges); E1 at {e1}: "
        f"{dist:.2f} mm apart; E1's D{e1_drill} drill reaches {dist + e1_drill / 2:.2f} mm from the stud's center, "
        f"inside the panel's own D{stud_hole_d} stud hole (r {stud_hole_d / 2:.2f}) and under its D{nut_d} flange nut")

# ---------------------------------------------------------------------------------------------------------------------
say()
say("Found consistent: the relief pallet's weight against its set point (PR 506 relief-pallet and relief-body)")
g = 9.80665
land = (32.0, 34.0)                                   # relief-body: 'land D32/D34, 2 high' under the pallet
a_mean = math.pi * (sum(land) / 2 / 2) ** 2           # the seat taken at the land's mean diameter, D33
for m_g, stated in ((130.0, 14.9), (161.0, 18.5)):
    p_mbar = m_g / 1000 * g / (a_mean * 1e-6) / 100
    say(f"  {m_g:g} g on D{sum(land) / 2:g} ({a_mean:.1f} mm2): {p_mbar:.2f} mbar; the drawing says {stated} "
        f"(and 8.7 g a mbar: {a_mean * 1e-6 * 100 / g * 1000:.2f} g)")
say("  on the bore's D32 alone it would be %.1f mbar for 161 g: the drawing uses the land's mean, which is the "
    "usual choice for a flat seat" % (0.161 * g / (math.pi * 16.0 ** 2 * 1e-6) / 100))

print("\n".join(out))
