"""ArianeGroup all-in-one (AiO) injector head of a future upper-stage propulsion module (Vinci class, LOX/LH2):
122 coaxial injection elements, face and base plates, distribution dome and feed pipes printed as one IN718
component on EOS machines (M 290 pilots, M 400-4 production). Reconstruction for issue 430; every number is a
Dim with its source. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Future Ariane Propulsion Module: Simplified by Additive Manufacturing (success story)", "EOS",
           "2017", "https://uk.eos.info/01_parts-and-applications/case_studies_applications_parts/_case_studies_pdf/en_cases/cs_m_aerospace_arianegroup_en.pdf",
           "copyrighted, cited only",
           "122 injection elements; 248 parts to 1; over 8,000 cross holes in copper sleeves in the old design; "
           "'the 122 injection nozzles, the base and front plates, and the distribution dome with the corresponding "
           "feed pipes' printed as one; IN718; EOS M 290 pilots then M 400-4; 65 h (M 400) and 35 h (M 400-4)"),
    Source("S3", "Design and testing of liquid rocket engine injectors for additive manufacturing (EUCASS2017-306)",
           "Airbus Safran Launchers (Soller et al.)", "2017", "https://www.eucass.eu/doi/EUCASS2017-306.pdf",
           "copyrighted, cited only",
           "Fig. 9 Vinci injector cartridge; Fig. 10 manifold studies for an expander-engine injector; Fig. 11 the "
           "full-scale integral expander-engine injector printed on an EOS M400 (bell-shaped dome, a side lug with "
           "two teardrop ports)"),
    Source("S4", "Vinci (rocket engine)", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/Vinci_(rocket_engine)",
           "CC BY-SA 4.0 text, cited only", "180 kN vacuum thrust, 60.8 bar chamber pressure, LOX/LH2 expander cycle"),
]
d = {
    "elements": Dim(122, "S1 (stated)", "exact", unit="count"),
    "thrust": Dim(180.0, "S4: Vinci vacuum thrust; the head is taken to be Vinci-class (press links it to the Ariane 6 "
                         "upper stage; S3 Figs. 9-11 are the Vinci / expander-engine injector work)", "+-5 %", unit="kN"),
    "pc": Dim(60.8, "S4 (stated for Vinci)", "+-1 bar", unit="bar"),
    "isp": Dim(457.0, "S4: Vinci vacuum Isp about 457 s", "+-8 s", unit="s"),
    "cstar": Dim(2270.0, "est.: LOX/LH2 at MR 5.8, 99 % of theoretical", "+-3 %", unit="m/s"),
    "contraction": Dim(2.6, "est.: expander-engine chamber", "+-0.4", unit="-"),
    "face_t": Dim(8.0, "est.: front (face) plate", "+-3 mm"),
    "h2_cav_h": Dim(22.0, "est.: hydrogen manifold between face and base plates", "+-8 mm"),
    "base_t": Dim(10.0, "est.: base plate", "+-4 mm"),
    "dome_h": Dim(105.0, "S3 Fig. 11 proportions (dome height about 0.4 x the flange width), scaled from the "
                         "estimated face diameter", "+-25 %"),
    "dome_top_frac": Dim(0.45, "S3 Fig. 11 (flat top about 0.45 x the base width)", "+-0.1", unit="-"),
    "dome_wall": Dim(5.0, "est.: dome wall (S1: wall thickness 'reduced considerably' versus the casting)", "+-2 mm"),
    "flange_w": Dim(32.0, "est.: radial width of the mounting flange", "+-10 mm"),
    "flange_t": Dim(14.0, "est.", "+-5 mm"),
    "bolts": Dim(32, "est.: flange bolt count (M10)", "+-8", unit="count"),
    "lox_post_od": Dim(6.5, "est.: LOX post outer diameter of a coax shear element", "+-1.5 mm"),
    "lox_bore": Dim(3.6, "est.: LOX post bore", "+-1 mm"),
    "h2_annulus_od": Dim(8.6, "est.: hydrogen sleeve bore around the post (annulus 1.05 mm)", "+-1.5 mm"),
    "port_d": Dim(42.0, "S3 Fig. 11, two ports in one side lug, each about 0.14 x the base width (est.)", "+-30 %"),
}
mdot = d["thrust"].value * 1e3 / (d["isp"].value * 9.80665)
At = mdot * d["cstar"].value / (d["pc"].value * 1e5) * 1e6  # mm2, At = mdot c* / Pc
Rt = math.sqrt(At / math.pi)
Rc = Rt * math.sqrt(d["contraction"].value)  # face radius = chamber radius
tf, hh, tb = d["face_t"].value, d["h2_cav_h"].value, d["base_t"].value
Hd, wd = d["dome_h"].value, d["dome_wall"].value
r_fl = Rc + d["flange_w"].value
z_base = tf + hh + tb

# element layout: center + rings of 6, 12, 18, 24, 30, 31 = 122 (count stated, layout est.)
rings = [6, 12, 18, 24, 30, 31]
pitch = (Rc - 9.0) / len(rings)
pts = [(0.0, 0.0)]
for i, n in enumerate(rings, start=1):
    off = math.pi / n if i % 2 else 0.0
    pts += [(i * pitch * math.cos(2 * math.pi * j / n + off), i * pitch * math.sin(2 * math.pi * j / n + off)) for j in range(n)]
assert len(pts) == int(d["elements"].value)

# body: face plate + H2 manifold + base plate (one disk), mounting flange, LOX distribution dome
body = cq.Workplane("XY").circle(Rc + 12).extrude(z_base)
body = body.union(cq.Workplane("XY").workplane(offset=tf).circle(r_fl).extrude(d["flange_t"].value))
rt_top = d["dome_top_frac"].value * (Rc + 12)
dome = (cq.Workplane("XZ").moveTo(0, z_base).lineTo(Rc + 12, z_base)
        .spline([(0.80 * (Rc + 12), z_base + 0.55 * Hd), (rt_top, z_base + Hd)], includeCurrent=True)
        .lineTo(0, z_base + Hd).close().revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.union(dome)
# side lug with two inlet ports on the dome flank (S3 Fig. 11)
pd_ = d["port_d"].value
lug = (cq.Workplane("YZ").rect(2.6 * pd_, 1.5 * pd_).extrude(40).translate((0.80 * (Rc + 12) - 8, 0, z_base + 0.5 * Hd)))
body = body.union(lug)
# radial hydrogen feed pipe into the H2 manifold, opposite the lug, between two flange bolts
h2_ang = 180 + 180 / d["bolts"].value
body = body.union(cq.Workplane("YZ").circle(15).extrude(r_fl + 30 - Rc).translate((Rc, 0, tf + hh / 2))
                  .rotate((0, 0, 0), (0, 0, 1), h2_ang))
# cavities: LOX dome, H2 manifold minus the LOX posts crossing it
dome_cav = (cq.Workplane("XZ").moveTo(0, z_base).lineTo(Rc + 12 - wd - 6, z_base)
            .spline([(0.80 * (Rc + 12) - wd, z_base + 0.55 * Hd), (rt_top - wd, z_base + Hd - wd)], includeCurrent=True)
            .lineTo(0, z_base + Hd - wd).close().revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.cut(dome_cav)
h2_cav = cq.Workplane("XY").workplane(offset=tf).circle(Rc + 4).extrude(hh)
posts = cq.Workplane("XY").workplane(offset=tf - 1).pushPoints(pts).circle(d["lox_post_od"].value / 2).extrude(hh + 2)
body = body.cut(h2_cav.cut(posts))
# ports: the two lug ports feed the oxygen dome; the radial pipe feeds the hydrogen manifold
for y in (-0.65 * pd_, 0.65 * pd_):
    body = body.cut(cq.Workplane("YZ").center(y, z_base + 0.5 * Hd).circle(pd_ / 2 - 4).extrude(75)
                    .translate((0.80 * (Rc + 12) - 30, 0, 0)))
body = body.cut(cq.Workplane("YZ").circle(10).extrude(r_fl + 40 - Rc).translate((Rc - 6, 0, tf + hh / 2))
                .rotate((0, 0, 0), (0, 0, 1), h2_ang))
# elements: H2 annulus through the face plate around each post, LOX bore from the dome through the post
ann = (cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(d["h2_annulus_od"].value / 2)
       .circle(d["lox_post_od"].value / 2 - 0.0).extrude(tf + 2))
body = body.cut(ann)
bores = cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(d["lox_bore"].value / 2).extrude(z_base + 3)
body = body.cut(bores)
body = body.cut(cq.Workplane("XY").workplane(offset=tf - 1).polarArray(Rc + 0.6 * d["flange_w"].value + 6, 0, 360,
                                                                        int(d["bolts"].value)).circle(5.5).extrude(d["flange_t"].value + 2))
head = body  # face plate down at z = 0, dome up

part = Part(
    slug="arianegroup-eos-injector-head-122-element",
    name="ArianeGroup all-in-one injector head, 122 coaxial elements (LOX/LH2 upper stage, IN718, EOS M 400-4)",
    catalog_id="arianegroup-eos-injector-head-122-element",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="topology from EOS's description (122 elements, face and base plates, distribution dome, feed pipes "
                 "in one piece, S1) and the outline of the full-scale demonstrator in S3 Fig. 11; the size is set "
                 "by a Vinci-class throat from S4's thrust and pressure, so all dimensions are estimates.",
    sources=S,
    dims=d,
    plausible=["element layout (center plus rings of 6, 12, 18, 24, 30 and 31) and coax shear element sizes",
               "a hydrogen manifold between the face and base plates crossed by the LOX posts; the LOX dome above",
               "the side lug with two oxygen ports into the dome (S3 Fig. 11 shows two teardrop ports; which "
               "propellant each carries is not stated), the radial hydrogen pipe into the manifold, the 32-bolt flange"],
    pins_down=["122 elements, one-piece IN718 (S1)",
               f"face diameter about {2 * Rc:.0f} mm: Vinci-class mass flow {mdot:.1f} kg/s (180 kN / 457 s) gives "
               f"At = mdot c* / Pc = {At:.0f} mm^2 (Dt {2 * Rt:.0f} mm) and a contraction ratio of 2.6 (est.)",
               "the head fits the EOS M 400-4's 400 x 400 x 400 mm envelope, consistent with S1"],
    still_guessed=["which engine the head belongs to (S1 says only 'a future upper stage propulsion module')",
                   "every dimension", "the internal manifold routing (S3 Fig. 10 shows radial-spoke and ring studies)"],
    min_wall=round((d["h2_annulus_od"].value - d["lox_post_od"].value) / 2, 2),
    min_hole=d["lox_bore"].value,
    section_axis="y",
    view=(1.0, -1.0, 0.7),
    role="Injector head of an ArianeGroup upper-stage LOX/LH2 engine (a future Ariane upper-stage propulsion module, "
         "Vinci class): 122 coaxial elements mix hydrogen with oxygen at the top of the thrust chamber. The printed "
         "IN718 head replaces 248 parts, including copper sleeves with over 8,000 drilled cross holes, and is fed "
         "through its own distribution dome and feed pipes (S1).",
    method=f"""
1. Stated (S1): 122 elements; face plate, base plate, distribution dome and feed pipes in one IN718 part; EOS M 400-4.
2. Size (est.): taken as Vinci-class (S4: 180 kN, 60.8 bar, 457 s). Mass flow {mdot:.1f} kg/s, c* 2270 m/s (est.),
   At = mdot c* / Pc = {At:.0f} mm^2; face = chamber diameter at contraction ratio 2.6: {2 * Rc:.0f} mm.
3. Layout (est.): elements on a center plus six rings ({pitch:.1f} mm ring pitch), coax shear elements (LOX post
   {d['lox_post_od'].value} mm OD, {d['lox_bore'].value} mm bore, hydrogen annulus to {d['h2_annulus_od'].value} mm).
4. Outline (S3 Fig. 11, est. scale): a bell-shaped dome about 0.4 x the flange width tall with a flat top, a side
   lug with two ports.
""",
    section_suggestion="a 36 mm-diameter, 15 mm-tall core of the face and base plates with 7 elements on the D40 plate",
    print_note="""
At about 0.3 m across the head is far beyond FT-1. The useful full-size test is a 36 mm core of the face plate,
hydrogen manifold and base plate with seven elements (1.05 mm hydrogen annuli, 3.6 mm LOX bores) on the D40 plate:
it checks that the annuli print open and concentric, which is the point of the one-piece design.
""",
)

if __name__ == "__main__":
    finish(part, head, HERE, tol=0.08, angtol=0.25)
