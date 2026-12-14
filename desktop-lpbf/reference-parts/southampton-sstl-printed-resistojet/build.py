"""University of Southampton / SSTL additively manufactured high-temperature resistojet, STAR BB-02 engineering
model: a printed pressure case (cylinder, cone and octagonal skirt) holding a monolithic concentric-tube heater
that heats xenon on its way to a nozzle at the top; Inconel 625 or tantalum heater and nozzle. Outline scaled from
the photograph in S1 Fig. 2, whose 82 mm height and 51 mm width are stated on the figure; the heater's tube count,
radii and walls are estimates checked against the heater mass in S1 Table 1 (28.4-28.6 g in In625). Issue 430.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Endurance testing of engineering model additive-manufactured high temperature resistojets made from "
                 "Inconel 625 and tantalum (Robinson, Romei, Ogunlesi et al., Materials & Design 222, 111099, 2022)",
           "University of Southampton and SSTL", "2022-10",
           "https://web.archive.org/web/20250712222032/https://eprints.soton.ac.uk/477282/1/1_s2.0_S0264127522007213_main.pdf",
           "CC BY 4.0 (stated on the article); read from the archived eprint copy",
           "Fig. 2 (BB-02 cutaway CAD and photograph, 82 mm tall and 51 mm wide as dimensioned on the photo); Fig. 1 "
           "(STAR-0 on a 58 x 58 mm plate, 107 mm tall); Table 1 (heater masses and resistances); text: HiEta, "
           "Renishaw AM250, layers, test record"),
    Source("S2", "Multiphysics Model Validation of Resistojets with Concentric Tubular Heat Exchanger (EUCASS 2017)",
           "University of Southampton and SSTL", "2017", "https://www.eucass.eu/doi/EUCASS2017-378.pdf",
           "copyrighted by the authors, published by EUCASS (cited only)",
           "concentric tubular heat exchanger resistojet concept; the J3 resistojet's conical nozzle (18 deg half angle) "
           "and tube walls (0.125-0.70 mm), used as analogs only"),
    Source("S3", "Endurance testing of the additively manufactured STAR resistojet (search summaries of the prototype)",
           "University of Southampton", "2019", "https://eprints.soton.ac.uk/417912/", "cited only; page returned 403",
           "a 16.5 mm maximum diameter quoted in a search summary (no longer used: S1 Fig. 2 shows a 26 mm case)"),
]
# Photo scale in S1 Fig. 2 (right): 82 mm = 568 px vertically (6.93 px/mm), 51 mm = 363 px horizontally (7.12 px/mm)
d = {
    "h_body": Dim(82.0, "S1 Fig. 2 (stated on the photo: top of the case to the bottom of the skirt)", "+-1"),
    "w_skirt": Dim(51.0, "S1 Fig. 2 (stated on the photo: width of the octagonal skirt), drawn across corners", "+-2"),
    "d_case": Dim(26.4, "S1 Fig. 2 photo, scaled (188 px at 7.12 px/mm)", "+-1.5"),
    "l_cone": Dim(20.2, "S1 Fig. 2 photo, scaled (140 px at 6.93 px/mm)", "+-2"),
    "h_skirt": Dim(18.5, "S1 Fig. 2 photo, scaled (128 px at 6.93 px/mm, including the dark insulation layer)", "+-2"),
    "h_legs": Dim(21.0, "S1 Fig. 2 photo, scaled (skirt bottom to the mounting flange, 147 px)", "+-3"),
    "flange_span": Dim(33.7, "S1 Fig. 2 photo, scaled (mounting flange across its two ears, 240 px)", "+-3"),
    "flange_t": Dim(4.0, "S1 Fig. 2 photo, scaled (about 28 px)", "+-1.5"),
    "hub_d": Dim(8.5, "S1 Fig. 2 photo, scaled (inlet hub below the struts, about 60 px)", "+-2"),
    "case_wall": Dim(1.0, "est.: printed In625 pressure case (S1: 'all other AM components were made from Inconel 625')", "+-0.5"),
    "n_tubes": Dim(4, "S1 Fig. 2 cutaway shows about four nested tubes (counted, approximate)", "+-1", unit="count"),
    "tube_wall": Dim(0.40, "est.: thin heater walls (S2 analog 0.125-0.70 mm); checked against the S1 Table 1 heater mass", "+-0.15"),
    "tube_pitch": Dim(2.5, "est.: radial pitch filling the 26.4 mm case, from the S1 Fig. 2 cutaway", "+-0.7"),
    "heater_mass": Dim(28.5, "S1 Table 1 (In625 heaters 28.41-28.61 g; Ta heaters 58.1-59.4 g)", "+-0.1", unit="g"),
    "throat_d": Dim(0.60, "est.: plausible for 30-60 W xenon at 3 bar supply (S1 operating point)", "+-0.3"),
    "exit_d": Dim(5.0, "S1 Fig. 2 cutaway, scaled (conical exit at the top, about 1/5 of the case)", "+-1.5"),
    "exit_half": Dim(18.0, "S2 (J3 conical nozzle, 18 deg half angle) as analog", "+-5", unit="deg"),
}
H, W = d["h_body"].value, d["w_skirt"].value
Rc, Lk, Hs = d["d_case"].value / 2, d["l_cone"].value, d["h_skirt"].value
Hl, Fs, Ft, Rh = d["h_legs"].value, d["flange_span"].value, d["flange_t"].value, d["hub_d"].value / 2
cw = d["case_wall"].value
n, tw, pitch = int(d["n_tubes"].value), d["tube_wall"].value, d["tube_pitch"].value
rt, re = d["throat_d"].value / 2, d["exit_d"].value / 2
R8 = W / 2  # octagon circumradius
r8 = R8 * math.cos(math.pi / 8)  # octagon inradius

z_sk0 = Ft + Hl  # bottom of skirt
z_sk1 = z_sk0 + Hs  # top of skirt / bottom of cone
z_cy0 = z_sk1 + Lk  # bottom of cylinder
z_top = z_sk0 + H  # top of case
L_cyl = z_top - z_cy0


def ring(r_out, r_in, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(r_out).circle(r_in).extrude(z1 - z0)


# 1) mounting flange with two ears and two bolt holes, hub column carrying the inlet
flange = (cq.Workplane("XY").slot2D(Fs, 9.0, 0).extrude(Ft)
          .union(cq.Workplane("XY").circle(Rh + 1.5).extrude(Ft)))
flange = flange.cut(cq.Workplane("XY").pushPoints([(Fs / 2 - 4.5, 0), (-Fs / 2 + 4.5, 0)]).circle(1.7).extrude(Ft))
solid = flange.union(cq.Workplane("XY").workplane(offset=Ft).circle(Rh).extrude(Hl + 1.0))
# side inlet stub (the photo's inclined tube, drawn horizontal)
solid = solid.union(cq.Workplane("YZ").workplane(offset=0).center(0, Ft + 3.0).circle(1.6).extrude(Rh + 7.0))
# 2) three struts from the hub to the skirt floor
for ang in (90, 210, 330):
    a = math.radians(ang)
    p0 = cq.Vector(0.8 * Rh * math.cos(a), 0.8 * Rh * math.sin(a), Ft + 4.0)
    p1 = cq.Vector(14.0 * math.cos(a), 14.0 * math.sin(a), z_sk0 + 0.5)
    v = p1 - p0
    solid = solid.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(1.2, v.Length, p0, v.normalized())))
# 3) octagonal skirt: hollow prism with a floor
sk_out = cq.Workplane("XY").workplane(offset=z_sk0).polygon(8, 2 * R8).extrude(Hs)
sk_in = cq.Workplane("XY").workplane(offset=z_sk0 + 1.5).polygon(8, 2 * (R8 - cw / math.cos(math.pi / 8))).extrude(Hs)
solid = solid.union(sk_out.cut(sk_in))
# 4) cone from the skirt to the cylinder, then the cylindrical case with a top plate
cone_o = cq.Solid.makeCone(r8, Rc, Lk, cq.Vector(0, 0, z_sk1), cq.Vector(0, 0, 1))
cone_i = cq.Solid.makeCone(r8 - cw, Rc - cw, Lk, cq.Vector(0, 0, z_sk1), cq.Vector(0, 0, 1))
solid = solid.union(cq.Workplane("XY").add(cone_o).cut(cq.Workplane("XY").add(cone_i)))
solid = solid.union(ring(Rc, Rc - cw, z_cy0, z_top))
solid = solid.union(cq.Workplane("XY").workplane(offset=z_top - 1.5).circle(Rc).extrude(1.5))
# 5) heater: n nested tubes, alternately standing on a bottom disk and hanging from the top plate, so the flow runs
#    up the outer channel, back and forth inward, and up the center to the nozzle (S1 text); three struts at
#    mid-height stand in for the real heater's coil and mesh links (not drawn)
z_h0, z_h1 = z_cy0 + 2.0, z_top - 1.5  # heater bottom, underside of the top plate
gap_end = 1.2  # flow turn gap at the tube ends (est.)
r_out = Rc - cw - 1.2  # outer heater tube, 1.2 mm clear of the case
radii = [r_out - i * pitch for i in range(n)]
solid = solid.union(cq.Workplane("XY").workplane(offset=z_h0).circle(radii[0]).extrude(0.8))  # bottom disk
for i, r in enumerate(radii):
    if i % 2 == 0:  # stands on the disk, stops short of the top plate
        solid = solid.union(ring(r, r - tw, z_h0, z_h1 - gap_end))
    else:  # hangs from the top plate, stops short of the disk
        solid = solid.union(ring(r, r - tw, z_h0 + 0.8 + gap_end, z_h1))
z_m = 0.5 * (z_h0 + z_h1)
for ang in (0, 120, 240):
    ln = radii[0] - radii[-1]
    st = (cq.Workplane("XY").box(ln, 1.0, 1.5).translate((radii[-1] - tw / 2 + ln / 2, 0, z_m))
          .rotate((0, 0, 0), (0, 0, 1), ang))
    solid = solid.union(st)
# nozzle boss hanging from the top plate inside the inner tube
r_in_last = radii[-1] - tw
h_boss = 8.0
solid = solid.union(cq.Workplane("XY").workplane(offset=z_h1 - h_boss).circle(radii[-1]).extrude(h_boss))
# 6) center flow path: converging into the throat, then a conical exit through the boss and the top plate
nl = (re - rt) / math.tan(math.radians(d["exit_half"].value))
z_th = z_top - nl
bore = (cq.Workplane("XZ").polyline([(0, z_h0 + 0.8), (r_in_last, z_h0 + 0.8), (r_in_last, z_h1 - h_boss),
                                     (rt, z_th - 0.5), (rt, z_th), (re, z_top + 0.01), (0, z_top + 0.01)])
        .close().revolve(360, (0, 0, 0), (0, 1, 0)))
solid = solid.cut(bore)
# inlet bore up the hub into the skirt
solid = solid.cut(cq.Workplane("XY").workplane(offset=Ft + 1.0).circle(1.0).extrude(Hl + 1.0))
solid = solid.cut(cq.Workplane("YZ").center(0, Ft + 3.0).circle(1.0).extrude(Rh + 7.5))

vol_heater = sum(2 * math.pi * (r - tw / 2) * tw * (z_h1 - z_h0 - gap_end) for r in radii)  # mm3, tubes only
m_heater = vol_heater * 8.44e-3  # g at In625 density

part = Part(
    slug="southampton-sstl-printed-resistojet",
    name="Southampton / SSTL STAR BB-02 high-temperature resistojet engineering model (case, heater and nozzle)",
    catalog_id="southampton-sstl-printed-resistojet",
    material="IN625", process="LPBF", grade="C",
    grade_reason="the outline is scaled from the photograph in S1 Fig. 2, whose 82 mm height and 51 mm width are "
                 "dimensioned on the figure (stated); the case diameter, cone and skirt heights, struts and mounting "
                 "flange are scaled from it (about +-5 %); the heater's tube count is counted from the Fig. 2 cutaway, "
                 "and its radii and walls are estimates consistent with the 28.5 g In625 heater mass in S1 Table 1 "
                 f"(the drawn tubes alone weigh about {m_heater:.0f} g); throat and exit are estimated.",
    sources=S, dims=d,
    plausible=["heater tube radii, walls and end joints (the real heater has a central coil and an outer mesh with "
               "flexible elements, S1 Fig. 2 and Fig. 17, not drawn); nozzle throat; internal skirt insulation; the "
               "inlet drawn horizontal (inclined in the photo); strut angles",
               "the heater and nozzle are separate screwed parts in BB-02 (S1); they are merged with the case here so "
               "the model is one solid"],
    pins_down=["overall height 82 mm and skirt width 51 mm (stated, S1 Fig. 2)",
               "case, cone, octagonal skirt, three struts and a two-ear mounting flange below (S1 Fig. 2)",
               "heater mass 28.4-28.6 g In625 and 58.1-59.4 g Ta (S1 Table 1); heater built by HiEta on a Renishaw "
               "AM250, In625 at 60 um layers and Ta at 30 um (S1)"],
    still_guessed=["heater internals (coil, mesh, flexible elements), tube radii and wall thickness, nozzle throat and "
                   "contour, wall thickness of the case, the screw joints between heater, nozzle and case"],
    min_wall=tw, min_hole=d["throat_d"].value, section_axis="y", view=(1.2, -1.0, 0.6),
    role="Electrothermal (resistojet) thruster for small LEO satellites (STAR, developed with SSTL as a higher-Isp "
         "successor to the T-30): an electric current through a printed concentric-tube heater heats xenon flowing "
         "inward through nested annular channels, then the gas leaves through a nozzle at the top; Isp 56.2 s at "
         "32 W and 61.6 s at 58 W with In625 (S1). The case mounts by a two-ear flange and three struts that "
         "limit heat flow to the spacecraft; propellant enters through the side inlet at the hub.",
    method=f"""
1. Scale from S1 Fig. 2 (photograph, right): the figure dimensions the body as 82 mm tall (568 px, 6.93 px/mm) and
   the octagonal skirt as 51 mm wide (363 px, 7.12 px/mm). Case diameter 26.4 mm, cone 20.2 mm, skirt 18.5 mm,
   struts 21 mm tall, flange 33.7 mm across its ears and 4 mm thick, hub 8.5 mm, all scaled (about +-5 %; the
   two pixel scales differ by 3 % from perspective).
2. Heater: {n} nested tubes counted in the Fig. 2 cutaway, {tw} mm walls on a {pitch} mm radial pitch, alternately
   standing on a bottom disk and hanging from the top plate with 1.2 mm turn gaps, so the flow runs up the outer
   channel, back and forth inward and up the center to the nozzle (S1 text); three 1 mm struts at mid-height. The drawn tubes weigh about
   {m_heater:.0f} g in In625 against 28.5 g stated for the real heater with its coil and mesh (S1 Table 1).
3. Nozzle: a {2 * rt:.1f} mm throat (est.) and an 18 deg cone (S2 analog) to a {2 * re:.0f} mm exit at the top plate.
4. Case walls 1 mm (est.); the skirt is a hollow octagon with a 1.5 mm floor (its insulation is not drawn).
""",
    section_suggestion="the heater alone (about 24 mm across, 40 mm long) as a 15 mm long full-diameter slice on the D25 sleeve, or the mounting flange and struts (34 mm) on the D40 plate",
    print_note=f"""
The whole assembly is {W:.0f} mm across the skirt and about {z_top:.0f} mm tall, beyond FT-1's beds. A 15 mm slice of
the heater (about 24 mm across) fits the D25 sleeve at full size and tests what matters: 0.4 mm concentric walls
with 2 mm annular gaps, end joints and powder removal. The 0.6 mm throat is below FT-1's resolution. Inconel 625 is
not yet an FT-1 alloy; 316L is a stand-in (the Southampton group also built a 316L prototype, S1).""",
    images=[("ref-s1-fig2-bb02-assembly.jpg", "S1", "CC BY 4.0 (Robinson et al., Materials & Design 222, 111099, 2022)",
             "Fig. 2: BB-02 cutaway CAD (left) and photograph dimensioned 82 mm tall and 51 mm wide (right)")],
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
