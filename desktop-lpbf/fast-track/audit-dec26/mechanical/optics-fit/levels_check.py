"""Written by the comparison helper of the Dec 26 mechanical audit (issue 661), after the cold findings were pushed.
The Dec 18 review's paraxial two-pivot aperture rule (shop/duck/window_cone.py: rays_paraxial and margins), evaluated
at (a) that review's opening heights and (b) the heights in cad/out/checks.md (Dec 17) and optics-fit/envelope.py.
The helper's own code; numbers typed from those files. Prints margins in mm (beam to 2w unless stated); output in
levels_check_out.txt."""
import math
F, TH0, N = 254.4, 2.5 / 254.4, 1.4496
AX = (0.0, -30.0)

def outline(xh, y0, y1, nx=27, ny=10):
    pts = []
    for i in range(nx):
        x = -xh + 2 * xh * i / (nx - 1)
        for j in range(ny):
            y = y0 + (y1 - y0) * j / (ny - 1)
            if i in (0, nx - 1) or j in (0, ny - 1):
                pts.append((x, y))
    return pts

FIELDS = dict(blanks=outline(52.0, -14.0, 31.0), plate=outline(56.0, -17.0, 34.0))

DUCK = dict(zwin=152.025, opens=[
    ("holder under slide", 125.5, 130.0, 92.0, (0.0, -3.0)),
    ("holder over slide", 131.0, 142.1, 92.0, (0.0, -3.0)),
    ("MK-02c clamp ring", 142.1, 148.1, 90.0, (0.0, -6.5)),
    ("door bore", 148.1, 150.0, 94.0, (0.0, -6.5)),
    ("window ring ledge", 150.0, 152.0, 90.0, (0.0, -6.5)),
    ("window CA", 152.0, 157.0, 90.0, (0.0, -6.5)),
    ("MK-02b flange bore", 157.5, 163.5, 88.0, (0.0, -10.0)),
    ("MK-02b spigot", 163.5, 166.5, 88.0, (0.0, -10.0)),
    ("beam tube", 166.5, 285.1, 88.0, (0.0, -10.0)),
    ("lens collar", 285.1, 294.1, 80.0, (0.0, -10.0)),
])
CAD = dict(zwin=167.72, opens=[
    ("holder under slide", 125.5, 130.0, 92.0, (0.0, -3.0)),
    ("holder over slide", 131.0, 157.82, 92.0, (0.0, -3.0)),
    ("MK-02c clamp ring", 157.82, 163.82, 90.0, (0.0, -6.5)),
    ("door bore", 163.82, 165.72, 94.0, (0.0, -6.5)),
    ("window ring ledge", 165.72, 167.72, 90.0, (0.0, -6.5)),
    ("window CA", 167.72, 172.72, 90.0, (0.0, -6.5)),
    ("MK-02b flange bore", 173.22, 179.22, 88.0, (0.0, -10.0)),
    ("MK-02b spigot", 179.22, 182.22, 88.0, (0.0, -10.0)),
    ("beam tube", 182.22, 285.1, 88.0, (0.0, -10.0)),
    ("lens collar", 285.1, 294.1, 80.0, (0.0, -10.0)),
])

def at(z, k1, k2, xy, zwin):
    h = z
    if z > 130.0:
        h -= min(z - 130.0, 1.0) * (1 - 1 / N)
    if z > zwin:
        h -= min(z - zwin, 5.0) * (1 - 1 / N)
    return [(AX[0] + (x - AX[0]) * (1 - k1 * h / F), AX[1] + (y - AX[1]) * (1 - k2 * h / F)) for x, y in xy]

def margins(S, k1, k2, field, tilt=0.0, kw=2.0, opens=None):
    tt = math.tan(math.radians(tilt))
    out = {}
    for nm, z0, z1, D, c in (opens or S["opens"]):
        worst = 1e9
        for z in (z0, z1):
            q = at(z, k1, k2, FIELDS[field], S["zwin"])
            need = max(math.hypot(x - c[0], y - z * tt - c[1]) for x, y in q) + kw * TH0 * z
            worst = min(worst, D / 2 - need)
        out[nm] = round(worst, 2)
    return out

def show(title, m):
    print(title)
    print("   " + "; ".join(f"{k} {v:+.2f}" for k, v in m.items()))

for field in ("blanks", "plate"):
    for k2 in (0.58, 0.60, 0.65):
        k1 = k2 - 29.88 / F
        show(f"[{field}] two-k k2 {k2} (k1 {k1:.3f}), 2w, DUCK levels", margins(DUCK, k1, k2, field))
        show(f"[{field}] two-k k2 {k2} (k1 {k1:.3f}), 2w, CAD levels ", margins(CAD, k1, k2, field))
# one pivot, the audit's rule (1.5 w), pivot 394.3 and 460
for H in (394.3, 460.0):
    k = F / H
    for field in ("blanks", "plate"):
        show(f"[{field}] one pivot H {H} (k {k:.3f}), 1.5w, CAD levels", margins(CAD, k, k, field, kw=1.5))
# tilt, blanks, k2 0.60, two-k: both level sets
for tilt in (0.0, 1.0, 1.5):
    k2 = 0.60; k1 = k2 - 29.88 / F
    show(f"[blanks] k2 0.60 tilt {tilt}: DUCK levels", margins(DUCK, k1, k2, "blanks", tilt))
    show(f"[blanks] k2 0.60 tilt {tilt}: CAD levels ", margins(CAD, k1, k2, "blanks", tilt))
# holder variants at the CAD's holder height (125.5 to 157.82)
for tilt in (0.0, 1.0, 1.5):
    for D, cy in ((92.0, -3.0), (94.0, -5.0)):
        for S, nm, ztop in ((DUCK, "DUCK", 142.1), (CAD, "CAD", 157.82)):
            ops = [("holder under", 125.5, 130.0, D, (0.0, cy)), ("holder over", 131.0, ztop, D, (0.0, cy))]
            k2 = 0.60; k1 = k2 - 29.88 / F
            m = margins(S, k1, k2, "blanks", tilt, opens=ops)
            print(f"holder Ø{D:.0f} at y {cy} tilt {tilt} {nm} top {ztop}: {m}")
