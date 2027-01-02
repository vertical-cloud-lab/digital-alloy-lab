"""IMI Critical Engineering choke-valve trim (cage) with a DRAG multi-stage flow path, LPBF Inconel 718 on a Velo3D
Sapphire at Knust-Godwin, first printed in November 2020, two per build, to API 20S AMSL 3; two first articles went to
an operator field trial (December 2021). Reconstruction for issue 578 (grade C): Velo3D's case study (S3) states the part
as 106 mm diameter x 150 mm tall, and Velo3D's photo of the two finished trims (S4, Image 4b) gives the profile: a
perforated top barrel, a castellated collar with U-slots, a grooved spigot and the outlet-hole pattern, scaled radially
from the 106 mm and axially from the 150 mm. The bore and the internal DRAG path are plausible. Run through the build
wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Laying the groundwork for industrial 3D-printed parts", "Laser Focus World", "2021-12-21",
           "https://www.laserfocusworld.com/industrial-laser-solutions/article/14213498/laying-the-groundwork-for-industrial-3d-printed-parts",
           "copyrighted, cited only",
           "IMI Critical choke-valve cage with a DRAG flow path, Inconel 718, Velo3D Sapphire at Knust-Godwin, API 20S AMSL 3, two first articles in an operator field trial (December 2021)"),
    Source("S2", "API Specification 20S, Additively Manufactured Metallic Components for Use in the Petroleum and Natural Gas Industries",
           "American Petroleum Institute", "2021", "https://www.api.org/products-and-services/standards/important-standards-announcements/api-20s",
           "copyrighted, cited only", "AMSL 3 is the highest specification level"),
    Source("S3", "Print and repeat: validating metal AM part repeatability and scalability (case study)", "Velo3D", "2023",
           "https://web.archive.org/web/20240919181958/https://velo3d.com/wp-content/uploads/2023/09/Print-and-Repeat-Validating-Metal-AM-Part-Repeatability-Scalability-Final.pdf",
           "copyrighted, cited only (read from the Internet Archive copy; the original URL now refuses)",
           "part table: choke valve trim, Inconel 718, laser powder bed fusion, 106 mm diameter x 150 mm height; first printed November 2020 on a Sapphire at Knust-Godwin; the same print file then built six times, two trims per build, in six locations, each build tested twice in XY and twice in Z for UTS and yield per API 20S AMSL 3"),
    Source("S4", "Industrial 3D-printed parts for oil and gas field service applications (case study)", "Velo3D (copy hosted by GoEngineer)", "2021",
           "https://cdn.goengineer.com/velo3d-imi-critical-engineering-case-study-goengineer.pdf",
           "copyrighted; photos measured, not copied",
           "Image 4a: two trims on the Sapphire build plate; Image 4b: the two trims after finishing, side on (left trim measured from the PDF's image mask: barrel 220 px, collar 280 px, spigot 203-213 px across, 379 px tall), marked API20S-3"),
]
d = {
    "od_max": Dim(106.0, "S3: 106 mm diameter (stated); the widest feature in S4 Image 4b is the collar, 280 px", "+-0.5"),
    "height": Dim(150.0, "S3: 150 mm height (stated); 379 px in S4 Image 4b between the top and bottom face centers", "+-0.5"),
    "barrel_od": Dim(83.4, "S4 Image 4b: 220 px of the collar's 280 px", "+-3"),
    "collar_z0": Dim(56.1, "S4 Image 4b: collar underside 237 px below the top face (0.396 mm/px)", "+-3"),
    "collar_z1": Dim(95.4, "S4 Image 4b: lug tops 138 px below the top face", "+-3"),
    "collar_chamfer": Dim(6.0, "S4 Image 4b: the lug tops read 95 mm across (250 px) against the collar's 106", "+-2"),
    "lugs": Dim(6, "S4 Image 4b: three lugs and two notches show on the near half", "+-1", unit="count"),
    "notch_w": Dim(14.0, "S4 Image 4b (scaled)", "+-3"),
    "notch_depth": Dim(15.0, "S4 Image 4b (scaled)", "+-3"),
    "uslot_w": Dim(9.0, "S4 Image 4b: U-slot in a lug (scaled); two of the six lugs carry one (est.)", "+-2"),
    "spigot_od": Dim(80.7, "S4 Image 4b: 213 px", "+-3"),
    "tail_od": Dim(77.0, "S4 Image 4b: 203 px", "+-3"),
    "grooves": Dim(3, "S4 Image 4b: three seal grooves on the spigot", "exact", unit="count"),
    "groove_z": Dim(36.7, "S4 Image 4b: grooves at about 31, 37 and 43 mm from the bottom (middle one given)", "+-3"),
    "hole_rows": Dim(11, "S4 Image 4b: eleven rows of outlet holes", "+-1", unit="count"),
    "hole_cols": Dim(36, "S4 Image 4b: about 15 columns across the near half, 6.9 mm apart at the front, staggered", "+-6", unit="count"),
    "hole_pitch_z": Dim(3.6, "S4 Image 4b: 9.2 px between rows", "+-0.5"),
    "hole_band_z0": Dim(99.7, "S4 Image 4b: the lowest row just above the collar", "+-3"),
    "hole_dia": Dim(1.0, "S4 Image 4b: holes about 2.5 px across (est.)", "+-0.3"),
    "bore": Dim(60.0, "plausible: plug diameter, not visible in S4", "+-8"),
    "channel": Dim(2.0, "plausible: one 2 mm square mid-wall channel behind each hole column (the DRAG turns)", "+-1"),
    "inner_port": Dim(1.6, "plausible: three inner ports per channel, between the outlet rows", "+-0.5"),
}
RM, H = d["od_max"].value / 2, d["height"].value
RB, RS, RT, RI = d["barrel_od"].value / 2, d["spigot_od"].value / 2, d["tail_od"].value / 2, d["bore"].value / 2
zc0, zc1, cch = d["collar_z0"].value, d["collar_z1"].value, d["collar_chamfer"].value
NL, nw, nd, uw = int(d["lugs"].value), d["notch_w"].value, d["notch_depth"].value, d["uslot_w"].value
gz = d["groove_z"].value
NR, NC, pz, z0h, hd = int(d["hole_rows"].value), int(d["hole_cols"].value), d["hole_pitch_z"].value, d["hole_band_z0"].value, d["hole_dia"].value
ch, ipd = d["channel"].value, d["inner_port"].value
V = cq.Vector

# revolved profile (r, z), bottom at z = 0: chamfered tail, grooved spigot, chamfer up to the collar, collar with a
# chamfered top, barrel with a chamfered rim; three 3 mm x 2.5 mm seal grooves at gz - 6, gz, gz + 6
gw, gd = 3.0, 2.5
pts = [(RI, 0.0), (RT - 1.5, 0.0), (RT, 1.5), (RT, 26.0), (RS, 28.0)]
for zg in (gz - 6.0, gz, gz + 6.0):
    pts += [(RS, zg - gw / 2), (RS - gd, zg - gw / 2), (RS - gd, zg + gw / 2), (RS, zg + gw / 2)]
pts += [(RS, zc0 - 4.0), (RM, zc0), (RM, zc1 - cch), (RM - cch, zc1), (RB, zc1), (RB, H - 1.5), (RB - 1.5, H), (RI, H)]
body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))

# castellations: NL notches through the collar's outer ring from its top, and a U-slot in every third lug; the cutters
# stop at the collar's top face so they don't touch the barrel above it
cut = []
for k in range(NL):
    a = 360.0 * (k + 0.5) / NL
    cut.append(cq.Solid.makeBox(RM - RB + 3.0, nw, nd, V(RB - 0.5, -nw / 2, zc1 - nd)).rotate(V(0, 0, 0), V(0, 0, 1), a))
ud = 17.0  # U-slot depth from the lug top (S4, scaled)
for k in range(0, NL, 3):
    a = 360.0 * k / NL
    zb = zc1 - ud + uw / 2
    u = cq.Solid.makeBox(RM - RB + 3.0, uw, zc1 - zb, V(RB - 0.5, -uw / 2, zb)).fuse(
        cq.Solid.makeCylinder(uw / 2, RM - RB + 3.0, V(RB - 0.5, 0, zb), V(1, 0, 0)))
    cut.append(u.rotate(V(0, 0, 0), V(0, 0, 1), a))
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(cut)))

# DRAG path (plausible): one 2 mm mid-wall channel behind each column of outlet holes, then three inner ports per channel
# into the bore between the outlet rows, so the flow turns twice on its way in
rc = (RI + RB) / 2 + 0.5
z_top = z0h + (NR - 1) * pz + pz / 2
chans, outs, ins = [], [], []
for c in range(NC):
    a = 360.0 * c / NC
    ar = math.radians(a)
    u = V(math.cos(ar), math.sin(ar), 0)
    chans.append(cq.Solid.makeBox(ch, ch, z_top - z0h + ch, V(rc - ch / 2, -ch / 2, z0h - ch / 2)).rotate(V(0, 0, 0), V(0, 0, 1), a))
    stag = pz / 2 if c % 2 else 0.0
    for r_ in range(NR):
        z = z0h + r_ * pz + stag
        if z > z_top:
            continue
        outs.append(cq.Solid.makeCylinder(hd / 2, RB + 1.0 - (rc - 0.2), V((rc - 0.2) * u.x, (rc - 0.2) * u.y, z), u))
    for j in range(3):
        z = z0h + pz * (1.25 + 4 * j) + stag
        ins.append(cq.Solid.makeCylinder(ipd / 2, rc + 0.2 - (RI - 1.0), V((RI - 1.0) * u.x, (RI - 1.0) * u.y, z), u))
for group in (chans, outs, ins):
    body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(group)))

part = Part(
    slug="imi-critical-in718-choke-valve-cage",
    name="IMI Critical Engineering LPBF Inconel 718 choke-valve trim (cage) with a DRAG multi-stage flow path (API 20S AMSL 3)",
    catalog_id="imi-critical-in718-choke-valve-cage",
    material="IN718",
    process="LPBF (Velo3D Sapphire)",
    grade="C",
    grade_reason="Velo3D's case study (S3) states the trim as 106 mm diameter x 150 mm tall, and Velo3D's side-on photo of the two "
                 "finished trims (S4) gives the profile, scaled radially from the 106 mm and axially from the 150 mm: the perforated "
                 "barrel and its eleven rows of outlet holes, the castellated collar with U-slots, and the spigot with three seal "
                 "grooves. The bore and the DRAG path inside the wall are not visible and are plausible.",
    sources=S,
    dims=d,
    plausible=["60 mm bore", "the DRAG path inside the wall: a 2 mm channel behind each of the 36 hole columns, with three 1.6 mm inner "
               "ports per channel between the outlet rows", "U-slots in two of the six lugs", "1 mm outlet holes"],
    pins_down=["106 mm diameter x 150 mm height, Inconel 718, laser powder bed fusion; first printed November 2020 on a Velo3D Sapphire "
               "at Knust-Godwin; then built six times, two per build, in six locations (S3)",
               "built and tested to API 20S at AMSL 3 (marked API20S-3), flow-tested at IMI Critical; two first articles in a December "
               "2021 field trial (S1, S3, S4)",
               "profile from S4's photo: 83 mm barrel with eleven rows of small outlet holes, a 106 mm castellated collar with six lugs, "
               "an 81 mm spigot with three grooves and a 77 mm tail"],
    still_guessed=["the bore", "the internal DRAG labyrinth", "the hole size and column count (to about 6)", "U-slot count",
                   "feature heights to about 3 mm (the photo is taken from slightly above)"],
    min_wall=round(min(RB - (rc + ch / 2), (rc - ch / 2) - RI), 1),
    min_hole=hd,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.2, 0.7),
    role="Trim (cage) of a choke valve in oil and gas production: its DRAG multi-stage path cuts the pressure drop in steps so "
         "erosion and noise stay low. Printed in Inconel 718 to API 20S AMSL 3 for an operator field trial (S1, S3).",
    method="""
1. S3 states the trim as 106 mm diameter x 150 mm tall, Inconel 718 by laser powder bed fusion on a Velo3D Sapphire.
2. S4 Image 4b (the two finished trims, side on) is measured from the PDF's image mask: the widest feature, the collar, is
   280 px (106 mm, 0.379 mm/px across), and the trim is 379 px between its top and bottom face centers (150 mm, 0.396 mm/px
   along the axis; the camera is slightly above, so the two scales differ by about 4%).
3. Profile: 83.4 mm barrel from 95 mm to the top, with eleven staggered rows of about 36 one-millimeter outlet holes from
   100 mm up; a 106 mm collar from 56 to 95 mm with a 6 mm chamfer, six lugs, notches 14 mm wide and 15 mm deep and U-slots;
   an 80.7 mm spigot with three 3 mm seal grooves; a 77 mm tail.
4. The bore (60 mm) and the DRAG path in the wall (a channel behind each hole column, inner ports between the outlet rows,
   so the flow turns twice) are plausible: S4 shows neither.
""",
    section_suggestion="an 11 mm axial slab through the wall, 23.5 x 106.5 mm on T3 (print/wall-slab-11mm): one hole column with its channel and inner ports, a lug with its U-slot and the top seal groove",
    print_note="""
The trim is 150 mm tall and 106 mm across, so it does not fit FT-1 whole. The print piece is an 11 mm axial slab through
the wall, 23.5 x 11 x 106.5 mm lying on its side on T3 (print/wall-slab-11mm): a column of eleven 1 mm outlet holes, the
2 mm channel behind it and its three inner ports, a castellation lug with its U-slot, and the top seal groove. The 1 mm
holes are near FT-1's small-hole limit: print them, but expect them to need reaming, as the real part's finishing would.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
