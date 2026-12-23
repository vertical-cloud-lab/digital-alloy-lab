"""Spacebus Neo antenna deployment and pointing mechanism (ADPM) bracket, aluminum version (Thales Alenia Space,
printed in AlSi7Mg0.6 by LISI Aerospace Additive Manufacturing; 16 per platform, 4 aluminum and 12 titanium, 2019).
Reconstruction for issue 430: the "mechanism bracket" of EUCASS 2019 paper (S2): a tilted cylindrical band with a
bolted flange (the interface to the mechanism's deployment arm), six legs to six tubular bosses (the screwed
interfaces to the satellite structure) and an integrated connector tab, scaled from the 250 mm EOS M290 build plate
in the paper's Fig. 12.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Thales Alenia Space takes 3D printing into series production (press release)",
           "Thales Alenia Space / Thales Group", "2019-03-21",
           "https://www.thalesgroup.com/en/news-centre/press-releases/thales-alenia-space-takes-3d-printing-series-production",
           "copyrighted, cited only (read through the lab network 2026-12-13)",
           "16 ADPM brackets per Spacebus Neo (4 aluminum, 12 titanium); orientation angles and interfaces adjusted "
           "per position; connector and cable fittings printed in"),
    Source("S2", "Additive manufacturing of Scalmalloy satellite parts (EUCASS 2019, DOI 10.13009/EUCASS2019-677)",
           "CNES, Thales Alenia Space France, LISI Aerospace Additive Manufacturing", "2019",
           "https://www.eucass.eu/doi/EUCASS2019-0677.pdf", "copyrighted (authors), cited only (figures kept in the "
           "private cache)",
           "Sec. 4.1 and Figs. 10-16: the Spacebus Neo mechanism bracket made in series in AlSi7Mg0.6 by LISI AM: six "
           "screwed interface points to the satellite structure, one large cylindrical interface to the mechanism "
           "deployment arm, post-machined interfaces, fits an EOS M290 (250 x 250 x 300 mm); Fig. 12 shows it on the "
           "M290 plate (scale), Fig. 10 the series with connector tabs, Figs. 14-15 the part"),
]
PX = 0.685  # mm/px in S2 Fig. 12: the M290 plate (250 mm) spans the 365 px image; +-5 %
d = {
    "flange_od": Dim(round(185 * PX, 1), "S2 Fig. 12, ring flange 185 px across on the 250 mm plate", "+-5 %"),
    "flange_id": Dim(round(145 * PX, 1), "S2 Fig. 12, 145 px", "+-5 %"),
    "flange_t": Dim(6.0, "est.: machined flange thickness", "+-2 mm"),
    "flange_holes": Dim(10, "S2 Fig. 12, about ten small holes round the flange", "+-2", unit="count"),
    "flange_hole": Dim(3.4, "S2 Fig. 12, holes about 5 px (read as M3 clearance)", "+-0.6 mm"),
    "band_od": Dim(118.0, "S2 Figs. 12, 15: band just inside the flange rim", "+-5 mm"),
    "band_t": Dim(3.0, "est.: thin band wall with diamond windows (S2 Figs. 13-15)", "+-1 mm"),
    "band_h": Dim(55.0, "S2 Fig. 15, band height about 0.45 x its diameter", "+-10 mm"),
    "boss_od": Dim(round(30 * PX, 1), "S2 Fig. 12, tubular bosses about 30 px across", "+-10 %"),
    "boss_hole": Dim(5.5, "S2 Fig. 12, boss bores about 8 px (read as M5 clearance)", "+-1 mm"),
    "boss_len": Dim(18.0, "est.: S2 Figs. 14-15, short tubular bosses", "+-5 mm"),
    "boss_plane_z": Dim(100.0, "est.: boss faces about 100 mm above the flange (part fits the 300 mm M290 height)",
                        "+-30 mm"),
    "boss_plane_tilt": Dim(24.0, "est.: angle between the satellite interface plane and the flange (S1: varies "
                                 "with position)", "+-15 deg", unit="deg"),
    "leg_r0": Dim(5.0, "S2 Fig. 12, legs about 14 px wide at the bosses", "+-1.5 mm"),
    "leg_r1": Dim(3.5, "est.: legs thinning toward the band", "+-1.5 mm"),
    "tab_w": Dim(34.0, "S2 Fig. 10: connector tab with a rectangular window on top of the band", "+-8 mm"),
}
# six boss centers in the plate plane relative to the ring center (S2 Fig. 12, px -> mm; y toward the bosses)
BOSS_PX = [(-32, 197), (28, 187), (3, 147), (123, 127), (103, 92), (173, 97)]
V = cq.Vector
fo, fi, ft = d["flange_od"].value, d["flange_id"].value, d["flange_t"].value
bo, bt, bh = d["band_od"].value, d["band_t"].value, d["band_h"].value
tilt = math.radians(d["boss_plane_tilt"].value)


def strut(p0, p1, ra, rb_=None):
    v = V(*p1) - V(*p0)
    if rb_ is None or abs(rb_ - ra) < 1e-6:
        return cq.Solid.makeCylinder(ra, v.Length, V(*p0), v.normalized())
    return cq.Solid.makeCone(ra, rb_, v.Length, V(*p0), v.normalized())


def ball(p, r):
    return cq.Solid.makeSphere(r, V(*p), angleDegrees1=-90, angleDegrees2=90)


# ring: flange on the plate (Z = 0 .. ft), band up to bh, eight diamond windows, flange holes
ring = (cq.Workplane("XY").circle(fo / 2).circle(fi / 2).extrude(ft)
        .union(cq.Workplane("XY").circle(bo / 2).circle(bo / 2 - bt).extrude(bh)))
hole_r = (fi / 2 + bo / 2 - bt) / 2  # on the flange, inside the band
hole_pts = [(hole_r * math.cos(math.radians(18 + 36 * k)), hole_r * math.sin(math.radians(18 + 36 * k)))
            for k in range(int(d["flange_holes"].value))]
ring = ring.cut(cq.Workplane("XY").pushPoints(hole_pts).circle(d["flange_hole"].value / 2).extrude(ft))
for k in range(8):
    win = (cq.Workplane("YZ").rect(13.0, 13.0).extrude(12.0).translate((bo / 2 - 6.0, 0, 0))
           .rotate((0, 0, 0), (1, 0, 0), 45).translate((0, 0, ft + (bh - ft) / 2))
           .rotate((0, 0, 0), (0, 0, 1), 22.5 + 45 * k))
    ring = ring.cut(win)
# satellite interface plane: z = z0 + (y - 120) * tan(tilt); bosses' axes along its normal
z0 = d["boss_plane_z"].value
nrm = V(0, -math.sin(tilt), math.cos(tilt))
solids = [ring.val()]
bores = []  # cut after the fuse so the leg roots do not plug them
rim = [(bo / 2 * math.cos(math.radians(a)), bo / 2 * math.sin(math.radians(a)), bh - 2.0) for a in range(0, 360, 30)]
for bx_, by_ in BOSS_PX:
    x, y = bx_ * PX, by_ * PX
    top = (x, y, z0 + (y - 120.0) * math.tan(tilt))
    L = d["boss_len"].value
    base = (top[0] - nrm.x * L, top[1] - nrm.y * L, top[2] - nrm.z * L)
    solids.append(cq.Solid.makeCylinder(d["boss_od"].value / 2, L, V(*base), nrm))
    bores.append(cq.Solid.makeCylinder(d["boss_hole"].value / 2, L + 12, V(*base) - nrm * 6.0, nrm))
    # two legs from the boss's lower end to the two nearest rim nodes (Y-shaped as in S2 Fig. 12)
    near = sorted(rim, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)[:2]
    foot = (base[0] + nrm.x * 4, base[1] + nrm.y * 4, base[2] + nrm.z * 4)
    for p in near:
        solids.append(strut(foot, p, d["leg_r0"].value, d["leg_r1"].value))
# connector tab standing on the band rim, on the side away from the bosses
tw_ = d["tab_w"].value
tab = (cq.Workplane("XZ").rect(tw_, 26.0).extrude(-3.0)
       .cut(cq.Workplane("XZ").center(0, 3).rect(20.0, 10.0).extrude(-3.0))
       .translate((0, -(bo / 2 - bt / 2) - 1.5, bh + 8.0)))  # straddles the band wall, 5 mm into it
solids.append(tab.val())
body = solids[0].fuse(*solids[1:]).clean()
body = body.cut(*bores).clean()
sols = body.Solids()
body = max(sols, key=lambda s_: s_.Volume()) if len(sols) > 1 else sols[0]

part = Part(
    slug="thales-spacebus-neo-adpm-brackets",
    name="Spacebus Neo ADPM ('mechanism') bracket, aluminum version (Thales Alenia Space / LISI Aerospace AM, LPBF "
         "AlSi7Mg0.6, 2019)",
    catalog_id="thales-spacebus-neo-adpm-brackets",
    material="F357",
    process="LPBF (LISI Aerospace Additive Manufacturing)",
    grade="C",
    grade_reason="topology from the EUCASS 2019 paper's figures of the Spacebus Neo mechanism bracket (S2): banded "
                 "ring with a bolted flange, six legs to six tubular bosses, connector tab; sizes scaled from the 250 "
                 "mm EOS M290 plate in its Fig. 12 (+-5 % in plan); heights and the interface-plane tilt are "
                 "estimates. Identifying this bracket as the ADPM bracket of S1 is our reading (S2 calls it a "
                 "mechanism bracket with one cylindrical interface to the mechanism deployment arm).",
    sources=S,
    dims=d,
    plausible=["the height of the bosses above the flange (100 mm) and the tilt of their plane (24 deg); S1 says the "
               "angles differ between positions", "leg paths drawn straight from each boss to the two nearest band "
               "nodes", "eight diamond windows of equal size (S2 shows two staggered rows)",
               "the titanium versions (12 of 16) may differ in shape"],
    pins_down=["six screwed interfaces to the satellite structure and one large cylindrical interface to the deployment "
               "arm, post-machined (S2 Sec. 4.1)", "ring about 127 mm across, bosses about 20 mm with M5-size bores, "
               "plan layout of the six bosses (S2 Fig. 12 on the 250 mm plate)",
               "fits an EOS M290 build volume, 250 x 250 x 300 mm (S2)", "AlSi7Mg0.6 for the aluminum series (S2)"],
    still_guessed=["heights and tilt", "flange thickness and hole count", "band wall thickness"],
    min_wall=d["band_t"].value, min_hole=d["flange_hole"].value,
    section_axis="x", section_at=0.0, view=(1.0, -1.3, 0.9),
    role="Bracket that carries an antenna deployment and pointing mechanism (ADPM) on Thales Alenia Space's Spacebus "
         "Neo platform: the mechanism's rotary drive sits in the banded ring and its deployment arm bolts to the "
         "flange, while six tubular bosses screw to the satellite structure. Sixteen per platform (four aluminum, "
         "printed in series in AlSi7Mg0.6 by LISI Aerospace AM; twelve titanium), each with orientation angles and "
         "interfaces tailored to its position and connector fittings printed in (S1, S2). CNES, TAS and LISI used "
         "the same bracket as the first Scalmalloy demonstrator (S2).",
    method="""
1. S2 (EUCASS 2019) describes the Spacebus Neo mechanism bracket made in series by LISI AM in AlSi7Mg0.6: six screwed
   interface points to the satellite, one large cylindrical interface to the mechanism deployment arm, size within an
   EOS M290 (250 x 250 x 300 mm). Its Fig. 10 shows the series (banded rings on six legs, connector tabs), Fig. 12 the
   CAD on the M290 plate, Figs. 14-15 the printed part. S1's ADPM brackets (16 per platform, connector fittings
   integrated) match this description; the identification is ours.
2. Scale: the M290 plate (250 mm) spans Fig. 12's 365 px image, 0.685 mm/px.
3. Read off Fig. 12: flange 185 px OD and 145 px ID (127, 99 mm), bosses 30 px (21 mm) with 8 px bores (M5), and the
   plan positions of the six bosses relative to the ring center.
4. Heights are not visible in a plan view: the boss faces are placed on a plane 100 mm above the flange, tilted
   24 deg, so the part stays inside the M290's 300 mm height. Band height (55 mm) from Fig. 15's proportions.
""",
    section_suggestion="one tubular boss with its two leg roots (about 30 x 30 x 11 mm) or a 60 deg sector of the "
                       "ring flange with two holes (about 65 x 30 x 11 mm) on the T3 plate",
    print_note="""
At about 0.14 x 0.2 x 0.12 m the bracket is larger than FT-1's beds; it fits whole only at about 0.08x. Full-size
sections that fit: a ring sector with its flange holes and a diamond window (T3 plate, 11 mm slice) or a boss with
its leg roots (D40 plate). AlSi7Mg0.6 is close to FT-1's AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body), HERE, tol=0.05, angtol=0.25)
