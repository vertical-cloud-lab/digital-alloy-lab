"""Where the window's (and the cover slide's) first- and second-surface reflections go, level and with the head tilted
1 and 1.5 degrees about the bed. Straight rays above the ghost focus (the lens's upper elements are not modeled: its
prescription isn't published), so "at the mirror" is the unrefracted line. Own geometry; the repo's back-reflection
study and shop/duck/ were not opened.

A flat level surface at height zm returns the converging beam to a ghost focus at the mirror image of the focus it was
heading for: same (x, y), height 2 zm - zf (glass counted t/n). The reflected chief ray keeps its sideways slope, so
going up it keeps moving away from the lens axis; tilting the head by t adds 2 t to that slope in the head's frame.
"""
import csv, math, pathlib

OUT = pathlib.Path(__file__).parent
EFL, N = 254.4, 1.4496
AX = (0.0, -30.0)
SHIFT = 6.0 * (1 - 1 / N)             # 1.86: the focus without the 5 + 1 mm of glass would be this much higher
WIN_TOP, WIN_T, SL_TOP, SL_T = 172.72, 5.0, 131.0, 1.0

# surface -> (apparent mirror height seen from above, ghost-focus height), air above the window
def surfaces():
    s = {}
    f_air = WIN_TOP - SHIFT                                  # air-equivalent distance from the window's top to the focus
    s["window top"] = (WIN_TOP, WIN_TOP + f_air)
    s["window bottom"] = (WIN_TOP - WIN_T / N, WIN_TOP + f_air - 2 * WIN_T / N)
    # the slide's ghosts come back up through the window (5 mm of glass lifts their focus by 1.55)
    f_sl = SL_TOP - SL_T * (1 - 1 / N)                       # air-equivalent distance from the slide's top to the focus
    up = WIN_T * (1 - 1 / N)
    s["slide top"] = (SL_TOP, SL_TOP + f_sl + up)
    s["slide bottom"] = (SL_TOP - SL_T / N, SL_TOP + f_sl - 2 * SL_T / N + up)
    return s


POINTS = {
    "T3 near edge, mid (0, -14)": (0.0, -14.0),
    "T3 near corner (52, -14)": (52.0, -14.0),
    "T3 center (0, 8.5)": (0.0, 8.5),
    "T3 far corner (52, 31)": (52.0, 31.0),
    "D40 nearest (0, -20)": (0.0, -20.0),
    "D40 center (0, 0)": (0.0, 0.0),
    "D40 far (0, 20)": (0.0, 20.0),
    "galvo zero, parked (0, -30)": (0.0, -30.0),
    "15 mm keep-out edge (0, -15)": (0.0, -15.0),
}
LEVELS = dict(collar_floor=288.09, lens_exit=298.09, nose_top=367.19, y_mirror=381.29)
MIRROR_HALF = (20.0, 16.0)            # est.: Y mirror's projected half-size (x, y) for a 25 mm aperture head
R_TUBE, C_TUBE = 44.0, (0.0, -10.0)
R_EXIT, R_NOSE, R_COLLAR_BORE = 50.0, 35.0, 40.0


def run(H, tdeg, D=5.0):
    t = math.radians(tdeg)
    P = (AX[0], AX[1] - H * math.sin(t), H * math.cos(t))
    rows = []
    for sname, (zm, zg) in surfaces().items():
        for pname, B in POINTS.items():
            V = (B[0], B[1], SHIFT)                                    # the virtual focus seen from above the glass
            sl = ((V[0] - P[0]) / (P[2] - V[2]), (V[1] - P[1]) / (P[2] - V[2]))   # sideways slope of the chief ray

            def at(z):
                x, y = V[0] + sl[0] * (z - zg), V[1] + sl[1] * (z - zg)
                return x - AX[0], y - (AX[1] - z * math.tan(t))       # from the lens axis at that height

            def w(z):
                return max(0.038, D / 2 / EFL * abs(z - zg))

            # does it stay inside the tube's bore up to the collar?
            hit = None
            for z in [179.22 + k for k in range(0, 109)]:
                if z <= zm:
                    continue
                x, y = V[0] + sl[0] * (z - zg), V[1] + sl[1] * (z - zg)
                if math.hypot(x - C_TUBE[0], y - C_TUBE[1]) > R_TUBE:
                    hit = ("tube wall", z)
                    break
            if hit is None:
                x, y = at(LEVELS["collar_floor"])
                if math.hypot(x, y - 20.0) > R_COLLAR_BORE:
                    hit = ("collar floor (underside)", LEVELS["collar_floor"])
            if hit is None:
                x, y = at(LEVELS["lens_exit"])
                if math.hypot(x, y) > R_EXIT:
                    hit = ("lens bottom ring", LEVELS["lens_exit"])
            if hit is None:
                x, y = at(LEVELS["nose_top"])
                if zg < LEVELS["lens_exit"]:
                    hit = ("into the lens from below, diverging (focus %.0f below its exit)" % (LEVELS["lens_exit"] - zg),
                           LEVELS["lens_exit"])
                elif math.hypot(x, y) > R_NOSE:
                    hit = ("inside the lens barrel (focus inside the lens)", zg)
                else:
                    x, y = at(LEVELS["y_mirror"])
                    on = abs(x) <= MIRROR_HALF[0] and abs(y) <= MIRROR_HALF[1]
                    hit = ("Y mirror (est. footprint)" if on else "head cavity, beside the Y mirror", LEVELS["y_mirror"])
            xm, ym = at(LEVELS["y_mirror"])
            xe, ye = at(LEVELS["lens_exit"])
            zl = hit[1]
            rows.append(dict(pivot=H, tilt=tdeg, surface=sname, point=pname, ghost_focus_z=round(zg, 1),
                             lands=hit[0], at_z=round(zl, 1), w_there=round(w(zl), 3),
                             r_at_lens_exit=round(math.hypot(xe, ye), 1), x_at_mirror=round(xm, 1),
                             y_at_mirror=round(ym, 1)))
    return rows


allrows = []
for H in (394.3, 460.0):
    for td in (0.0, 1.0, 1.5):
        allrows += run(H, td)
with open(OUT / "ghosts.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(allrows[0].keys()))
    wr.writeheader()
    wr.writerows(allrows)

for H in (394.3,):
    for sname in ("window top", "window bottom", "slide top"):
        print(f"\n== {sname}, pivot {H}: where the ghost lands; (x, y) from the lens axis at the Y mirror's height, unrefracted")
        print("%-30s" % "field point" + "".join("  | tilt %.1f: %-34s" % (td, "") for td in (0.0, 1.0, 1.5)))
        for pname in POINTS:
            line = "%-30s" % pname
            for td in (0.0, 1.0, 1.5):
                r = [q for q in allrows if q["pivot"] == H and q["tilt"] == td and q["surface"] == sname and q["point"] == pname][0]
                line += "  | %-28s (%5.1f,%5.1f) w%.2f" % (r["lands"][:28], r["x_at_mirror"], r["y_at_mirror"], r["w_there"])
            print(line)
print()
for sname, (zm, zg) in surfaces().items():
    print("%-14s apparent mirror z %.2f, ghost focus z %.2f" % (sname, zm, zg))

# power and irradiance
P0 = 400.0
for label, R in (("NIR II, 1.0 % abs. max a face", 0.010), ("NIR II, 0.7 % average", 0.007), ("uncoated fused silica, 3.37 %", 0.0337),
                 ("uncoated, 4 % (the audit's round figure)", 0.04)):
    pg = P0 * R
    print("%-42s %.1f W a face; at a 76 um ghost focus %.0f kW/cm2 peak; 20 mm past it (w 0.20 mm) %.1f kW/cm2 peak"
          % (label, pg, 2 * pg / (math.pi * 0.0038 ** 2) / 1e3, 2 * pg / (math.pi * 0.020 ** 2) / 1e3))
