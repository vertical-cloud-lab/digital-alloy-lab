"""Airbus Eurostar Neo Ku-band waveguide switch-assembly network (multi-waveguide block with switch cavities),
LPBF AlSi10Mg (3D Systems LaserForm). Only the family size (100-300 mm) and material are published; this is a
plausible two-layer WR-75 manifold. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402


# ---- waveguide helpers (H-plane polylines in the XY plane, guide height b along Z) -------------------------------
def _seg(p, q, w, h, z0):
    L = math.dist(p, q)
    ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    bx = cq.Workplane("XY").box(L, w, h, centered=(False, True, False)).translate((0, 0, z0))
    return bx.rotate((0, 0, 0), (0, 0, 1), ang).translate((p[0], p[1], 0))


def guide_path(pts, w, h, z0=0.0):
    """Union of rectangular segments w wide (in XY) and h tall (Z), with round fills at the joints."""
    sol = None
    for p, q in zip(pts[:-1], pts[1:]):
        s = _seg(p, q, w, h, z0)
        sol = s if sol is None else sol.union(s)
    for p in pts[1:-1]:
        sol = sol.union(cq.Workplane("XY").workplane(offset=z0).center(*p).circle(w / 2).extrude(h))
    return sol


def flange(center, ang_deg, size, thk, hole_d, hole_off, z_mid):
    f = cq.Workplane("XY").box(thk, size, size).translate((-thk / 2, 0, 0))
    f = f.cut(cq.Workplane("YZ").pushPoints([(hole_off, hole_off), (-hole_off, hole_off), (hole_off, -hole_off), (-hole_off, -hole_off)])
              .circle(hole_d / 2).extrude(-thk * 2).translate((thk, 0, 0)))
    return f.rotate((0, 0, 0), (0, 0, 1), ang_deg).translate((center[0], center[1], z_mid))

S = [
    Source("S1", "Large-scale 3D printing goes to space on Airbus' Eurostar Neo satellites", "Airbus", "2021-02",
           "https://www.airbus.com/en/newsroom/stories/2021-02-large-scale-3d-printing-goes-to-space-on-airbus-eurostar-neo-satellites",
           "copyrighted, cited only", "about 500 printed RF parts for two satellites, more than 100 waveguide designs, "
           "parts from about 100 to about 300 mm, AlSi10Mg by selective laser melting"),
    Source("S2", "Airbus deploys additive manufacturing for RF components with help from 3D Systems",
           "Digital Engineering 24/7", "2021-02",
           "https://www.digitalengineering247.com/article/airbus-deploys-additive-manufacturing-for-rf-components-with-help-from-3d-systems/Additive-Manufacturing",
           "copyrighted, cited only", "switch assembly networks printed in LaserForm AlSi10Mg on DMP Factory 350 machines; "
           "thin walls with large mass concentrations"),
    Source("S3", "WR-75 rectangular waveguide, standard inner size 19.05 x 9.525 mm", "industry standard", "n/a",
           "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)", "standard dimensions (cited only)", "assumed guide"),
]
d = {
    "wr_a": Dim(19.05, "WR-75 inner width (standard, Ku band assumed)", "assumed"),
    "wr_b": Dim(9.525, "WR-75 inner height", "assumed"),
    "block_len": Dim(150.0, "S1 (family spans about 100-300 mm); mid value chosen", "+-60"),
    "block_w": Dim(64.0, "plausible, from four guides side by side", "+-15"),
    "wall": Dim(1.5, "plausible", "+-0.5"),
    "layers": Dim(2, "plausible, avoids crossing guides in one plane", "unknown", unit="count"),
    "switch_cavity_dia": Dim(22.0, "plausible for a coaxial/waveguide R-switch seat", "+-4"),
    "mount_ear_hole": Dim(4.5, "plausible", "+-1"),
}
a, b, L, W, w = (d[k].value for k in ("wr_a", "wr_b", "block_len", "block_w", "wall"))
H = 2 * b + 3 * w
z1, z2 = w, 2 * w + b
box = cq.Workplane("XY").box(L, W, H, centered=(False, True, False))
paths = []
# layer A (z1): two inputs from the left merge toward one output on the right; layer B (z2) mirrored
for z0, sg in ((z1, 1), (z2, -1)):
    p1 = [(-1, 11 * sg + 11), (40, 11 * sg + 11), (62, 0), (L / 2, 0)]
    p2 = [(-1, 11 * sg - 11), (40, 11 * sg - 11), (62, 0)]
    p3 = [(L / 2, 0), (L + 1, 0)]
    for p in (p1, p2, p3):
        paths.append(guide_path(p, a, b, z0))
    paths.append(cq.Workplane("XY").workplane(offset=z0).center(L / 2, 0).circle(d["switch_cavity_dia"].value / 2).extrude(b))
void = paths[0]
for p in paths[1:]:
    void = void.union(p)
solid = box.cut(void)
# switch seat bolt holes and mounting ears
for z0 in (z1, z2):
    pass
solid = solid.cut(cq.Workplane("XY").pushPoints([(L / 2 + dx, dy) for dx in (-14, 14) for dy in (-14, 14)])
                  .circle(1.6).extrude(H))
ears = cq.Workplane("XY").pushPoints([(20, W / 2 + 6), (20, -W / 2 - 6), (L - 20, W / 2 + 6), (L - 20, -W / 2 - 6)]).circle(6).extrude(5)
ears = ears.cut(cq.Workplane("XY").pushPoints([(20, W / 2 + 6), (20, -W / 2 - 6), (L - 20, W / 2 + 6), (L - 20, -W / 2 - 6)])
                .circle(d["mount_ear_hole"].value / 2).extrude(5))
solid = solid.union(ears)

part = Part(
    slug="airbus-eurostar-neo-waveguide-switch-networks",
    name="Airbus Eurostar Neo waveguide switch-assembly network (plausible two-layer WR-75 manifold)",
    catalog_id="airbus-eurostar-neo-waveguide-switch-networks",
    material="AlSi10Mg", process="LPBF", grade="D",
    grade_reason="Only the material, the process and a 100-300 mm size range are published (S1, S2); the channel "
                 "layout is a plausible stand-in for a multi-waveguide block with switch seats.",
    sources=S, dims=d,
    plausible=["WR-75 guide, two layers, the junction layout, switch seats, ears: all drawn, none published"],
    pins_down=["AlSi10Mg LaserForm on a DMP Factory 350 (S2); parts from about 100 to about 300 mm (S1)"],
    still_guessed=["the band, channel layout, flanges, wall thickness, switch type and seat"],
    min_wall=w, min_hole=3.2, section_axis="z", section_at=z1 + b / 2, view=(0.7, -1.2, 0.9),
    role="Passive RF manifold of a telecom payload (Eurostar Neo, Eutelsat Hotbird): waveguide channels and the seats "
         "of coaxial switches, printed as one block instead of many machined and brazed pieces.",
    method="""
1. Size picked from the published range (150 mm of the 100-300 mm family); AlSi10Mg per S1, S2.
2. Plausible layout: a WR-75 manifold in two layers (z = wall and 2 walls + b) so that guides do not cross; each layer
   merges two inputs into one output through a round switch seat, with four bolt holes.
3. Four mounting ears; walls 1.5 mm.
""",
    section_suggestion="a 60 x 40 mm block around one switch seat, cut at the lower layer's mid-height, on the T3 plate",
    print_note=f"""
The block is {L:.0f} x {W + 24:.0f} x {H:.0f} mm: is 150 mm long and 23.6 mm tall, so the T3 plate (11 mm builds) takes it only at
about 0.45 scale (the build height limits it). At 0.45 scale the guide is 8.9 x 4.4 mm and the 1.5 mm walls
become 0.7 mm: workable for FT-1. Full-size alternative: one switch-seat junction cropped to 100 x 47 mm, which checks
the guide size, the round seat and the layer stacking. Horizontal guides 9.5 mm tall are a large overhang
(ceiling 19 mm wide): print on edge, or print the roof with a rounded or teardrop profile as the real parts do.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
