"""ISRO GSAT-19 'North West Feed Cluster': four Ku-band feed horns, their X-braced lattice, feed flanges and mounting
lugs printed as one aluminum part (SAC design, Wipro 3D on an EOS machine, flown 2017). Reconstruction for issue 430,
grade C: the height (320 mm) and the 2 mm wall are stated, and the horn profile, pitch, flanges, lugs and lattice are
read off SAC's photo of the printed cluster, scaled to that height. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "All you need to know about the country's first 3D printed functional component", "Business Today (India)",
           "2017-09-07",
           "https://businesstoday.in/technology/news/all-you-need-to-know-about-the-country-first-3d-printed-functional-component-wipro-isro-gsat-19/story/259887.html",
           "copyrighted, cited only", "'Feed Cluster', aluminum, 320 mm tall, 2 mm wall, EOS printer, flying on GSAT-19"),
    Source("S2", "3D printed components rocket with Indian satellite launch", "3D Printing Industry", "2017-09-04",
           "https://3dprintingindustry.com/news/isro-uses-3d-printed-antenna-feed-on-gsat-19-satellite-120833/",
           "copyrighted, cited only (SAC image via sac.gov.in; cached privately, not reused)",
           "'North West Feed Cluster', aluminum, Wipro with EOS, GSAT-19 launched 5 June 2017. Its SAC image, captioned "
           "'3D Printed Ku-band NW Feed cluster and final feed cluster assembly of GSAT-19 and IOT Performance "
           "Comparison', shows the printed cluster standing on its apertures (left) and the flight assembly (right)"),
]
# photo scale: the nearest horn spans 240 px from the flange face (y = 25) to the aperture plane (y = 265) in S2's
# 750 px image, so 320 mm / 240 px = 1.333 mm/px at that horn (+-12 % for perspective and the small image)
PX = 320.0 / 240.0
d = {
    "height": Dim(320.0, "S1 (stated)", "+-1 mm"),
    "wall": Dim(2.0, "S1 (stated)", "+-0.2 mm"),
    "aperture_od": Dim(80 * PX, "S2 photo: nearest horn 80 px across at its mouth, scaled to the stated height",
                       "+-12 %"),
    "od_z47": Dim(78 * PX, "S2 photo: 78 px across 47 mm above the mouth", "+-12 %"),
    "od_z87": Dim(75 * PX, "S2 photo: 75 px across 87 mm above the mouth", "+-12 %"),
    "od_z127": Dim(70 * PX, "S2 photo: 70 px across 127 mm above the mouth", "+-12 %"),
    "od_z213": Dim(52 * PX, "S2 photo: 52 px across 213 mm above the mouth", "+-15 %"),
    "neck_od": Dim(30 * PX, "S2 photo: narrowest, 30 px, 260 mm above the mouth", "+-15 %"),
    "neck_z": Dim(260.0, "S2 photo: neck 195 px above the mouth", "+-8 mm"),
    "flange_od": Dim(47 * PX, "S2 photo: flared flange head 47 px across at the top", "+-15 %"),
    "flange_t": Dim(5.0, "est.: flange plate on top of the flared head", "+-2 mm"),
    "throat_id": Dim(18.0, "est.: circular waveguide just above cutoff for Ku band (WC75 class) at the flange; the "
                           "photo shows only the outside", "+-3 mm"),
    "pitch": Dim(80 * PX - 2.0, "S2 photo: the four mouths touch and merge into one wavy base; pitch = mouth OD less "
                                "one wall so the bores keep a 2 mm web", "+-12 %"),
    "lug_z0": Dim(140.0, "S2 photo: boxy mounting lug with a triangular pocket on each horn's outer side, y = 160", "+-10 mm"),
    "lug_h": Dim(60.0, "S2 photo: lug about 45 px tall", "+-15 %"),
    "lug_w": Dim(40.0, "est.: lug width (seen edge-on)", "+-10 mm"),
    "lug_out": Dim(30.0, "S2 photo: lug stands about 22 px proud of the horn wall", "+-25 %"),
    "pocket_d": Dim(12.0, "S2 photo: four dark pockets in each flared head, about 8-10 px", "+-4 mm"),
    "strut_d": Dim(5.0, "S2 photo: lattice struts about 3-4 px wide", "+-1.5 mm"),
    "x_levels": Dim(3, "S2 photo: three X-braces stacked between adjacent horns from about 40 to 270 mm up", "+-1",
                    unit="count"),
}
H, t = d["height"].value, d["wall"].value
p = d["pitch"].value
# outer radius profile (z = 0 at the mouths, up to the neck)
prof_o = [(d["aperture_od"].value / 2, 0.0), (d["aperture_od"].value / 2, 13.0), (d["od_z47"].value / 2, 47.0),
          (d["od_z87"].value / 2, 87.0), (d["od_z127"].value / 2, 127.0), (d["od_z213"].value / 2, 213.0),
          (d["neck_od"].value / 2, d["neck_z"].value)]
zn = d["neck_z"].value
ft = d["flange_t"].value
rf = d["flange_od"].value / 2
rth = d["throat_id"].value / 2
centers = [(sx * p / 2, sy * p / 2) for sx in (-1, 1) for sy in (-1, 1)]


def revolve(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


# one horn, outer solid: profile to the neck, flared head to the flange plate
horn_o = revolve([(0, 0)] + prof_o + [(rf, H - ft), (rf, H), (0, H)])
# bore: mouth to neck follows the outside less the 2 mm wall, then a cone down to the throat bore and on through the head
prof_i = [(r - t, z) for r, z in prof_o]
horn_i = revolve([(0, -1)] + [(prof_i[0][0], -1)] + prof_i + [(rth, zn + 20.0), (rth, H + 1), (0, H + 1)])

# flared head: hollow between the throat tube (2 mm wall) and the cone wall (2 mm), opened by four pockets as the
# photo's 'trumpet' head shows (pocket size est.)
z_c0, z_c1 = zn + 22.0, H - ft
rn = d["neck_od"].value / 2


def r_head(z):
    return rn + (rf - rn) * (z - zn) / (H - ft - zn)


head_cav = revolve([(rth + t, z_c0), (r_head(z_c0) - t, z_c0), (r_head(z_c1) - t, z_c1), (rth + t, z_c1)])
for k in range(4):
    a = math.radians(45 + 90 * k)
    zc = (z_c0 + z_c1) / 2
    pk = cq.Solid.makeCylinder(d["pocket_d"].value / 2, rf + 5, cq.Vector(0, 0, zc),
                               cq.Vector(math.cos(a), math.sin(a), 0))
    head_cav = head_cav.union(cq.Workplane("XY").add(pk).cut(
        cq.Workplane("XY").circle(rth + t).extrude(H + 2)))
horn_i = horn_i.union(head_cav)

lz0, lh, lw, lo = d["lug_z0"].value, d["lug_h"].value, d["lug_w"].value, d["lug_out"].value
r_lug = d["od_z127"].value / 2 + (d["od_z213"].value - d["od_z127"].value) / 2 * ((lz0 + lh / 2 - 127) / 86)

cluster = None
for (x, y) in centers:
    h = horn_o.translate((x, y, 0))
    cluster = h if cluster is None else cluster.union(h)
# mounting lugs on each horn's outer diagonal, with a triangular pocket (S2 photo)
for (x, y) in centers:
    ang = math.degrees(math.atan2(y, x))
    lug = (cq.Workplane("XY").box(r_lug + lo - 5, lw, lh, centered=(False, True, False)).translate((5, 0, lz0)))
    tri = (cq.Workplane("XZ").polyline([(r_lug + 6, lz0 + 10), (r_lug + lo - 6, lz0 + lh / 2), (r_lug + 6, lz0 + lh - 10)])
           .close().extrude(lw / 2 + 1, both=True))
    lug = lug.cut(tri)
    cluster = cluster.union(lug.rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, 0)))
# X-braced lattice between adjacent horns (one panel per side of the 2 x 2 square)
sd = d["strut_d"].value
nl = int(d["x_levels"].value)
zs = [40.0 + i * (230.0 / nl) for i in range(nl + 1)]
pairs = [(0, 1), (1, 3), (3, 2), (2, 0)]
for a_i, b_i in pairs:
    (xa, ya), (xb, yb) = centers[a_i], centers[b_i]
    for z0, z1 in zip(zs[:-1], zs[1:]):
        for (pa, za), (pb, zb) in (((xa, ya), z0), ((xb, yb), z1)), (((xa, ya), z1), ((xb, yb), z0)):
            v = cq.Vector(pb[0] - pa[0], pb[1] - pa[1], zb - za)
            rod = cq.Solid.makeCylinder(sd / 2, v.Length, cq.Vector(pa[0], pa[1], za), v.normalized())
            cluster = cluster.union(cq.Workplane("XY").add(rod))
# flange bolt holes (4 per flange, est.) and the bores
for (x, y) in centers:
    cluster = cluster.cut(cq.Workplane("XY").workplane(offset=H - ft - 1).center(x, y)
                          .polarArray(rf - 4.0, 45, 360, 4).circle(1.7).extrude(ft + 2))
    cluster = cluster.cut(horn_i.translate((x, y, 0)))

part = Part(
    slug="isro-gsat19-ku-band-feed-cluster",
    name="ISRO GSAT-19 'North West Feed Cluster' (four Ku-band horns with lattice, flanges and lugs; one-piece LPBF "
         "aluminum, Wipro 3D / EOS, 2017)",
    catalog_id="isro-gsat19-ku-band-feed-cluster",
    material="AlSi10Mg",
    process="LPBF",
    grade="C",
    grade_reason="stated: the height (320 mm) and the 2 mm wall (S1), and the band (Ku, in the SAC caption, S2). Scaled: "
                 "the horn profile (mouth about 107 mm, neck 40 mm), the flared flange heads, the pitch (mouths "
                 "touching), the mid-height lugs and the X-braced lattice, read off SAC's photo of the printed cluster "
                 "with the stated height as the scale (+-12-15 %; small, perspective image). Estimated: the internal "
                 "throat, flange details, lug width and the bore near the neck.",
    sources=S,
    dims=d,
    plausible=["the internal throat (18 mm circular waveguide) and how the bore narrows above the neck",
               "the flared heads drawn hollow round a 2 mm throat tube, opened by four round pockets",
               "flange plates with four M3 holes", "lug pockets drawn as triangles through a solid box",
               "three X-braces per side panel on all four sides (one panel is fully visible)", "AlSi10Mg (S1 says aluminum)"],
    pins_down=["overall height 320 mm and the 2 mm wall (S1)", "Ku band, four horns in one aluminum piece (S1, S2)",
               "the horns stand on their mouths, which touch and merge into one wavy base; each narrows to a neck under "
               "a flared flange head; boxy lugs with triangular pockets sit on the outer sides at mid-height; an "
               "X-braced lattice of thin struts ties adjacent horns (S2 photo)",
               "mouth about 107 mm across (4.1 wavelengths at 12 GHz), pitch about 105 mm (S2 photo scaled to S1)"],
    still_guessed=["the internal horn profile (smooth or corrugated; drawn smooth, following the outside)",
                   "throat and flange interface", "exact lug and lattice geometry"],
    min_wall=t, min_hole=d["throat_id"].value,
    section_axis="y", section_at=p / 2, view=(1.0, -0.8, 0.45),
    role="A cluster of four Ku-band feed horns, printed as one aluminum part with its bracing lattice and mounting lugs, "
         "that illuminates the reflector of the GSAT-19 communication satellite's multibeam antenna; its flight "
         "assembly hangs the horns below a feed-network box (S2). Designed by ISRO's Space Applications Centre and "
         "printed by Wipro 3D on an EOS machine, it replaced a multi-part assembly and launched on GSAT-19 on 5 June "
         "2017; SAC compared its pattern on ground and in orbit (S1, S2).",
    method="""
1. Height 320 mm and wall 2 mm are stated (S1); the SAC caption names the band (Ku) (S2).
2. SAC's photo (S2, copyrighted, cached privately) shows the printed cluster standing on its mouths. The nearest horn
   spans 240 px from flange face to mouth, so 1.333 mm/px. Its outside diameter is read at six heights (mouth 80 px,
   then 78, 75, 70, 52 and a 30 px neck 260 mm up) and the flared head at the top (47 px).
3. The four mouths touch and merge, so the pitch is the mouth diameter less one wall (105 mm); bores follow the outside
   less the stated 2 mm wall up to the neck, then narrow to an estimated 18 mm Ku-band throat through the head.
4. Mid-height lugs (60 mm tall, 30 mm proud, triangular pockets) and three X-braces of 5 mm struts between each pair
   of adjacent horns are drawn as the photo shows them; their exact form is approximate.
""",
    section_suggestion="a full-size 11 mm slice through one horn's mouth (107 mm OD ring, 2 mm wall) on the T3 plate, "
                       "or the neck and flange head (63 mm OD, 60 mm tall) at 0.25x on the D40 plate",
    print_note="""
At about 212 x 212 x 320 mm the cluster is about 0.05x on FT-1 as a whole. The stated 2 mm walls are easy for FT-1 at
full size: an 11 mm tall ring cut from one horn mouth (107 mm OD) fits the T3 plate's 108 mm usable length only just,
so cut it to a 100 mm arc. The lattice struts (5 mm, est.) and lugs make a good 0.3x test of thin unsupported rods.
""",
)

if __name__ == "__main__":
    finish(part, cluster, HERE, tol=0.05, angtol=0.2)
