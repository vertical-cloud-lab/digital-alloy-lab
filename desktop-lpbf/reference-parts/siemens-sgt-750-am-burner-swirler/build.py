"""Siemens SGT-750 burner swirler (4th-generation DLE burner), made by laser powder bed fusion and in commercial
operation since 2013. Reconstruction for issue 430 (grade D): the burner architecture is published (radial main
swirler with two fuel-injection rods per vane slot, coaxial pilot swirler around the RPL core), no dimensions are.
Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Industrialization and current field experience of additively manufactured gas turbine components",
           "Siemens (conference paper, as cited in the catalog row; not read for this reconstruction)", "2018", "",
           "copyrighted, cited only", "catalog row source: swirler geometry only AM could produce; commercial "
           "operation since 2013, fleet leader about 30,000 h by 2017"),
    Source("S2", "Siemens achieves breakthrough with 3D printed combustion component for SGT-A05 (press release)",
           "Siemens, mirrored by POWER magazine", "2018-08-08",
           "https://www.powermag.com/press-releases/siemens-achieves-breakthrough-with-3d-printed-combustion-"
           "component-for-sgt-a05/", "copyrighted, cited only",
           "more than 30,000 h of commercial operation for SGT-750 burner swirlers made by AM"),
    Source("S3", "Experimental investigation of the 4th generation DLE burner concept: emissions and fuel flexibility "
           "performance at atmospheric conditions (GT2011-46387)", "Siemens Industrial Turbomachinery AB, ASME Turbo "
           "Expo 2011", "2011", "https://doi.org/10.1115/GT2011-46387", "copyrighted, cited only",
           "4G-DLE burner: Rich-Pilot-Lean (RPL) core with its own air and fuel; pilot (M3) fuel injected ahead of a "
           "coaxial swirler downstream of the RPL exit; main fuel (M1, M2) from two manifolds to injection rods "
           "around the radial swirlers, two in every slot between guide vanes; Figs. 3-4 prototype views "
           "(proportions only)"),
    Source("S4", "Experimental and numerical investigation of a combustor model (GT2011-46331)",
           "Siemens Industrial Turbomachinery AB, ASME Turbo Expo 2011", "2011",
           "https://doi.org/10.1115/GT2011-46331", "copyrighted, cited only",
           "the SGT-750 combustor has a newly designed burner with a radial swirl generator; the pilot's swirling "
           "flow affects the main swirl"),
    Source("S5", "SGT-700 DLE combustion system extended fuel capabilities (15-IAGT-101)",
           "Siemens Industrial Turbomachinery AB, IAGT Symposium", "2015",
           "https://www.eiseverywhere.com/file_uploads/59e549711e9e08aa66e5ab3e38f144ea_101Finalpaper.pdf",
           "copyrighted, cited only", "Table 1: SGT-750, 37 MW, 4th Generation DLE"),
    Source("S6", "Siemens: 3D printing for turbine repair (burner)", "EOS customer case study", "n.d.",
           "https://www.eos.info/industries/customer-success-stories/energy/siemens-3d-printing-turbine-repair-burner",
           "copyrighted, cited only", "the LPBF machine EOS customized for Siemens' burner repair (EOSINT M 280), used for the "
           "plate-size argument"),
]
d = {
    "swirler_od": Dim(230.0, "est.: sized to fit a 250 mm build plate of the 2013 LPBF machines (EOSINT M 280 "
                             "class, S6), with S3 Fig. 4 proportions", "+-30 %"),
    "vane_height": Dim(50.0, "est.: S3 Fig. 4, vane height about 0.22 of the swirler OD", "+-30 %"),
    "vanes": Dim(18, "est.: S3 Fig. 3 shows a ring of guide vanes (count not stated)", "+-6", unit="count"),
    "vane_angle": Dim(55.0, "plausible: tangential (radial-inflow) swirler, angle from radial", "+-10", unit="deg"),
    "vane_le_radius": Dim(98.0, "est.", "+-30 %"),
    "vane_te_radius": Dim(75.0, "est.", "+-30 %"),
    "injection_rods": Dim(36, "S3: two fuel-gas injection rods in every slot between guide vanes (2 x vane count)",
                          "+-12", unit="count"),
    "manifolds": Dim(2, "S3: main fuel M1 and M2 through two separate manifolds", "stated", unit="count"),
    "rod_od": Dim(5.0, "est.", "+-2"),
    "rod_bore": Dim(1.8, "plausible", "unknown"),
    "injection_hole_dia": Dim(0.8, "plausible", "unknown"),
    "outlet_dia": Dim(110.0, "est.: S3 Fig. 4, throat about 0.48 of the swirler OD", "+-30 %"),
    "pilot_sleeve_id": Dim(50.0, "est.", "+-30 %"),
    "pilot_vanes": Dim(8, "plausible: S3 says the pilot swirler is coaxial and downstream of the RPL exit (count "
                          "not stated)", "unknown", unit="count"),
    "back_plate": Dim(13.0, "plausible: thick enough for the two fuel galleries", "unknown"),
    "front_plate": Dim(8.0, "plausible", "unknown"),
}
R = d["swirler_od"].value / 2
Hv = d["vane_height"].value
tb, tf = d["back_plate"].value, d["front_plate"].value
r_out = d["outlet_dia"].value / 2
r_ps = d["pilot_sleeve_id"].value / 2
N = int(d["vanes"].value)
r_te, r_le = d["vane_te_radius"].value, d["vane_le_radius"].value
beta = math.radians(d["vane_angle"].value)
r_m2, r_m1 = 103.0, 110.0          # rod circles (plausible), one rod of each manifold per slot


def ring(r1, r2, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(r2).circle(r1).extrude(z1 - z0)


body = ring(r_ps, R, -tb, 0)                                   # back plate with the two fuel galleries
body = body.union(ring(r_out, R, Hv, Hv + tf))                 # front plate
body = body.union(ring(r_out, r_out + 6.0, Hv + tf - 0.5, Hv + tf + 15.0))   # outlet collar
body = body.union(ring(r_ps, r_ps + 4.0, -tb, 40.0))            # pilot sleeve round the RPL

# main radial swirler vanes: straight, tapered, rounded edges
c, sn = math.cos(beta), math.sin(beta)
qa, qb, qc = 1.0, 2 * r_te * c, r_te ** 2 - r_le ** 2
s = (-qb + math.sqrt(qb * qb - 4 * qa * qc)) / 2
T = (r_te, 0.0)
L = (r_te + s * c, -s * sn)
nv = (sn, c)
uv = (c, -sn)                       # chord direction, trailing edge to leading edge
pts = []
for i in range(9):                  # leading-edge nose, radius 3 (polyline, no tangent arcs)
    th = math.radians(90 - 22.5 * i)
    pts.append((L[0] + 3.0 * (math.cos(th) * uv[0] + math.sin(th) * nv[0]),
                L[1] + 3.0 * (math.cos(th) * uv[1] + math.sin(th) * nv[1])))
for i in range(7):                  # trailing-edge nose, radius 1.25
    th = math.radians(-90 + 30 * i)
    pts.append((T[0] + 1.25 * (-math.cos(th) * uv[0] + math.sin(th) * nv[0]),
                T[1] + 1.25 * (-math.cos(th) * uv[1] + math.sin(th) * nv[1])))
vane = cq.Workplane("XY").workplane(offset=-0.5).polyline(pts).close().extrude(Hv + 1.0)
v0 = vane.val()
a_mid = math.degrees(math.atan2(L[1], L[0])) + 180.0 / N   # slot center angle of the unrotated vane
# rotate the vane row so one rod pair sits on +x and one on -x (a section plane through the rod bores made
# the OCC cut fail, so the y section sits at -20 mm, between rods)
body = body.union(cq.Workplane().add([v0.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 360.0 * k / N - a_mid)
                                      for k in range(N)]))

# fuel-injection rods (two per slot), galleries and feed bosses
rods, tools = [], []
for k in range(N):
    a = math.radians(360.0 * k / N)
    t = cq.Vector(-math.sin(a), math.cos(a), 0)
    for r in (r_m2, r_m1):
        x, y = r * math.cos(a), r * math.sin(a)
        rods.append(cq.Solid.makeCylinder(d["rod_od"].value / 2, Hv + 1.5, cq.Vector(x, y, -1.0)))
        tools.append(cq.Solid.makeCylinder(d["rod_bore"].value / 2, 51.0, cq.Vector(x, y, -7.0)))
        for z in (15.0, 33.0):
            tools.append(cq.Solid.makeCylinder(d["injection_hole_dia"].value / 2, 6.4,
                                               cq.Vector(x, y, z) - t * 3.2, t))
body = body.union(cq.Workplane().add(rods))
for r, ang in ((r_m1, 90.0), (r_m2, 270.0)):
    x, y = r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))
    body = body.union(cq.Workplane("XY").workplane(offset=-25.0).center(x, y).circle(4.0).extrude(12.5))   # boss clear of the plate rim (no tangency)
    tools.append(cq.Solid.makeCylinder(1.8, 19.0, cq.Vector(x, y, -26.0)))
for r in (r_m2, r_m1):
    tools.append(ring(r - 2.0, r + 2.0, -9.0, -5.0).val())

# pilot swirler: RPL exit ring and 8 inclined vanes inside the sleeve
body = body.union(ring(10.0, 13.0, 28.0, 40.0))
pv = []
for k in range(int(d["pilot_vanes"].value)):
    b = cq.Solid.makeBox(14.0, 1.5, 10.0, cq.Vector(11.5, -0.75, 29.0))
    b = b.rotate(cq.Vector(18.5, 0, 34.0), cq.Vector(19.5, 0, 34.0), 40.0)
    pv.append(b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 45.0 * k))
body = body.union(cq.Workplane().add(pv))
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(tools)))

part = Part(
    slug="siemens-sgt-750-am-burner-swirler",
    name="Siemens SGT-750 burner swirler (4th-generation DLE burner), made by LPBF",
    catalog_id="siemens-sgt-750-am-burner-swirler",
    material="Hastelloy X",
    process="LPBF",
    grade="D",
    grade_reason="Siemens publishes no swirler geometry or dimensions; the burner architecture comes from S3 and S4 "
                 "(radial main swirler, two injection rods per vane slot, coaxial pilot swirler round the RPL core) "
                 "and every size is an estimate.",
    sources=S,
    dims=d,
    plausible=["230 mm OD, 50 mm vane height, 18 vanes at 55 deg", "rods of 5 mm with 1.8 mm bores and 0.8 mm "
               "cross holes, fed from two annular galleries in the back plate", "8-vane axial pilot swirler in a "
               "50 mm sleeve", "material Hastelloy X (S1 does not name the alloy)"],
    pins_down=["SGT-750 burner swirlers made by AM, in commercial operation since 2013, more than 30,000 h (S1, S2)",
               "the SGT-750 uses the 4th-generation DLE burner (S5), which has a radial swirl generator (S4)",
               "two fuel-gas injection rods in every slot between the radial swirler's guide vanes, fed by two "
               "manifolds (M1, M2); pilot swirler coaxial downstream of the RPL exit (S3)"],
    still_guessed=["which swirler of the burner is the AM part (main, pilot or RPL); this model draws the main radial "
                   "swirler with the pilot swirler in its center", "all sizes, the vane count and angle and the fuel "
                   "holes", "the material"],
    min_wall=1.5,
    min_hole=d["injection_hole_dia"].value,
    section_axis="y",
    section_at=-20.0,
    view=(1.0, -1.3, 0.6),
    role="Swirler of the 4th-generation DLE burner of the SGT-750 industrial gas turbine (S5). Compressor air flows "
         "radially inward through the main swirler's guide vanes and picks up natural gas from injection rods in "
         "each vane slot (two manifolds, M1 and M2), while a coaxial pilot swirler sits round the Rich-Pilot-Lean "
         "core (S3). Siemens has made the SGT-750 burner swirlers by AM since 2013, with more than 30,000 h of "
         "commercial operation by 2018 (S1, S2).",
    method="""
1. S1 and S2 establish that the SGT-750's burner swirlers have been made by AM since 2013; S5 that the SGT-750 has
   the 4th-generation DLE burner; S4 that this burner has a radial swirl generator.
2. S3 describes the 4G-DLE burner: an RPL core with its own air and fuel, pilot (M3) fuel injected ahead of a coaxial
   swirler at the RPL exit, and main fuel (M1, M2) from two manifolds to two injection rods in every slot between
   the radial swirler's guide vanes. Its Figs. 3-4 (prototype, no dimensions) give the proportions: vane height
   about 0.22 and throat about 0.48 of the swirler OD.
3. The 230 mm OD is an estimate sized to the 250 mm build plate of the 2013 LPBF machines (EOSINT M 280 class, S6).
   The 18 straight tapered vanes at 55 deg from radial, the 36 rods (5 mm, 1.8 mm bore, 0.8 mm cross holes at two
   heights) fed from two galleries in the back plate with one inlet boss each, and the 8-vane pilot swirler are
   plausible.
""",
    section_suggestion="a 40 deg sector of the vane row sliced 11 mm thick at z 28 to 39 (two vanes, four rods with "
                       "their bores and cross holes), on the T3 plate",
    print_note="""
At 230 mm across and 98 mm tall the swirler is far beyond FT-1. The useful full-size test is an 11 mm slice of a
40 deg sector through the vane row at the upper injection holes (two vanes, four rods with 1.8 mm bores and 0.8 mm
cross holes), which fits the T3 plate. The back plate with its two galleries is a second slice candidate.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.25)
