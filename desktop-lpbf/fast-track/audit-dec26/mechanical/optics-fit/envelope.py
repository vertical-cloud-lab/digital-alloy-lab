"""Beam envelope through the window stack, the lid, the beam tube and the collar, level and with the head tilted about
the bed. Independent of the repo's process/optics_t3.py and shop/duck/ (not opened).

Frame: mm, origin on the powder plane, +y to the back, +z up. Lens axis at (0, -30). Chief rays are straight lines
from the image-space pivot (the exit pupil, H above the focus on the lens axis) to the field point. H is not on the
maker's sheet; bounds used here:
  H_lo 293  thin-lens limit f^2/(f - p), p = 33.5 mm from the pupil to the first vertex
  H_mid 394.3  the repo's value (the mirrors' physical place; ft_model.py P['pivot'])
  H_hi 460  the most the Ø104 protective-glass seat allows for the 157 x 157 field's corner with a 20 mm beam
Beam radius (1/e^2) at air-equivalent height h above the focus: (D/2) h / 254.4, D = 5.0 or 7.5 mm at the lens.
Envelope = chief ray + K * w, K = 1.5.
Tilt: the head turns by t about the x axis through (0, -30, 0); traced downward the lens axis leans toward +y, so the
pivot moves to y = -30 - H sin t.
"""
import csv, json, math, pathlib

OUT = pathlib.Path(__file__).parent
EFL, N_FS = 254.4, 1.4496
AX = (0.0, -30.0)
K = 1.5
Z_SLIDE = (130.0, 131.0)            # cover slide, model
Z_WIN = (167.72, 172.72)            # window, model (Saginaw lid; the Wiegmann's is 0.85 lower)


def h_air(z):
    """Air-equivalent height above the focus of physical height z (glass counted t/n)."""
    h = z
    for z0, z1 in (Z_SLIDE, Z_WIN):
        if z > z0:
            h -= (min(z, z1) - z0) * (1 - 1 / N_FS)
    return h


FIELDS = {
    "T3 blanks 104 x 45": [(x, y) for x in (-52, 0, 52) for y in (-14.0, 8.5, 31.0)],
    "T3 plate 112 x 51": [(x, y) for x in (-56, 0, 56) for y in (-17.0, 8.5, 34.0)],
    "D40 disc": [(20 * math.cos(a), 20 * math.sin(a)) for a in [k * math.pi / 12 for k in range(24)]],
}

# name, z0, z1, (cx, cy), radius, moves_with_head, source
APS = [
    ("cover-slide holder Ø92 (MK-02d/e)", 125.5, 157.82, (0.0, -3.0), 46.0, False),
    ("inner clamp ring Ø90 (MK-02c)", 157.82, 163.82, (0.0, -6.5), 45.0, False),
    ("lid hole Ø94", 163.82, 165.72, (0.0, -6.5), 47.0, False),
    ("window ring Ø90 (MK-02a) = window CA 90, bottom", 165.72, 167.72, (0.0, -6.5), 45.0, False),
    ("window top face, CA Ø90", 172.72, 172.72, (0.0, -6.5), 45.0, False),
    ("flange and spigot Ø88 (MK-02b)", 173.22, 182.22, (0.0, -10.0), 44.0, False),
    ("beam tube bore Ø88 (MK-10a; stock ID 88.9)", 179.22, 288.09, (0.0, -10.0), 44.0, False),
    ("collar spigot and floor Ø80 (MK-10c)", 285.09, 294.09, (0.0, 20.0), 40.0, True),   # center in the head frame
    ("lens exit, protective glass CA Ø100 (est.)", 298.09, 298.09, (0.0, 0.0), 50.0, True),
]


def pivot(H, t):
    return (AX[0], AX[1] - H * math.sin(t), H * math.cos(t))


def chief(B, H, t, z):
    """Chief ray's (x, y) at physical height z for the field point B on the bed."""
    P = pivot(H, t)
    f = h_air(z) / P[2]
    return (B[0] + (P[0] - B[0]) * f, B[1] + (P[1] - B[1]) * f)


def head_point(c, z, t):
    """World (x, y) of a point fixed to the head: c from the lens axis, at the model's level height z."""
    # the head turns about x through (0, -30, 0): y' = -30 + c_y cos t - z sin t
    return (AX[0] + c[0], AX[1] + c[1] * math.cos(t) - z * math.sin(t))


rows = []
for D in (5.0, 7.5):
    for H in (293.0, 394.3, 460.0):
        for tdeg in (0.0, 1.0, 1.5):
            t = math.radians(tdeg)
            for name, z0, z1, c, r, moves in APS:
                for fname, pts in FIELDS.items():
                    worst = None
                    for z in sorted({z0, z1}):
                        cc = head_point(c, z, t) if moves else c
                        w = D / 2 * h_air(z) / EFL
                        need = max(math.hypot(q[0] - cc[0], q[1] - cc[1]) for q in (chief(B, H, t, z) for B in pts))
                        m = r - (need + K * w)
                        if worst is None or m < worst[0]:
                            worst = (m, z, need, w)
                    rows.append(dict(beam_mm=D, pivot_mm=H, tilt_deg=tdeg, aperture=name, field=fname,
                                     z=worst[1], chief_r=round(worst[2], 2), w=round(worst[3], 2),
                                     margin=round(worst[0], 2)))

with open(OUT / "envelope.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    wr.writeheader()
    wr.writerows(rows)

# printed summary: worst margin over the three fields
for D in (5.0, 7.5):
    print(f"\n== beam {D} mm at the lens; margin (mm) = aperture radius - (chief + {K} w); worst of T3 blanks, T3 plate, D40")
    print("%-52s" % "aperture" + "".join("  H%3.0f t%.1f" % (H, td) for H in (293.0, 394.3, 460.0) for td in (0, 1, 1.5)))
    for name, *_ in APS:
        line = "%-52s" % name[:52]
        for H in (293.0, 394.3, 460.0):
            for td in (0.0, 1.0, 1.5):
                ms = [r["margin"] for r in rows if r["beam_mm"] == D and r["pivot_mm"] == H and r["tilt_deg"] == td
                      and r["aperture"] == name]
                line += "  %8.1f" % min(ms)
        print(line)

# where the envelope's center sits against each fixed aperture's center (T3 blanks, 5 mm, H 394.3)
print("\n== center of the T3-blank footprint (y) at each level, H 394.3 / 460, tilt 0 / 1 / 1.5")
for name, z0, z1, c, r, moves in APS:
    z = (z0 + z1) / 2
    s = "%-52s z %6.1f" % (name[:52], z)
    for H in (394.3, 460.0):
        for td in (0.0, 1.0, 1.5):
            t = math.radians(td)
            ys = [chief(B, H, t, z)[1] for B in FIELDS["T3 blanks 104 x 45"]]
            cc = head_point(c, z, t) if moves else c
            s += "  %6.1f(%+.1f)" % ((min(ys) + max(ys)) / 2, (min(ys) + max(ys)) / 2 - cc[1])
    print(s)

# the collar's spigot against the tube under tilt
print("\n== collar (on the lens) against the tube (on the lid) when the head tilts about the bed")
for td in (0.0, 1.0, 1.5):
    t = math.radians(td)
    sp = head_point((0.0, 20.0), 288.09, t)
    print("tilt %.1f: spigot center y %.2f (tube center -10.00): offset %.2f mm; radial play 0.95 (tube ID 88.9) or 0.5 "
          "(Ø88); wedge across Ø95.25 %.2f mm; lens exit moves %.2f mm; head bottom %.2f mm; cross-beam top %.2f mm"
          % (td, sp[1], sp[1] + 10.0, 95.25 * math.tan(t), 298.09 * math.tan(t), 351.29 * math.tan(t),
             456.29 * math.tan(t)))
json.dump(dict(K=K, fields={k: v for k, v in FIELDS.items()}, apertures=[a[:5] for a in APS]),
          open(OUT / "envelope_inputs.json", "w"), indent=1)
