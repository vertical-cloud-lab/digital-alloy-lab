"""Delavan additively manufactured nozzle tip (nozzle body 125) for a dual-fuel gas turbine fuel injector, patent
application US 2014/0367494 A1 (filed 2013-06-14, Delavan Inc., now Collins Engine Nozzles; abandoned). The prior
art it replaces is the Allison 501-K injector. Reconstruction for issue 430, drawn from the patent's FIG. 2-4
(US patent drawings, public domain). Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "US 2014/0367494 A1, Additively manufactured nozzle tip for fuel injector (M. R. Donovan)",
           "Delavan Inc. (USPTO application 13/918,437)", "2014-12-18",
           "https://patents.google.com/patent/US20140367494A1/en",
           "US patent (public domain drawings)",
           "FIG. 2 (whole injector: feed arm, inlet fittings, nozzle tip 116), FIG. 3 (section of the monolithic nozzle "
           "body 125), FIG. 4 (body with the pressure atomizer 162); text: circuits, ports, vanes, DMLS, 0.02 mm layers, "
           "Co-Cr or Ni-base powders, prior art for the Allison 501-K"),
]

# Scale: FIG. 2 shows the gas inlet fitting 118 as a male flared tube fitting. Read as a -8 AN/MS fitting
# (3/4-16 UNF thread, 19.05 mm), its thread is 280 px across against 500 px for the shroud OD at the tip
# (perpendicular to each axis, full-resolution sheet 2), so the shroud OD is about 1.79 x 19.05 = 34 mm.
FIT_THREAD = 0.75 * IN
d = {
    "fitting_thread_ref": Dim(FIT_THREAD, "assumed: fitting 118 in S1 FIG. 2 read as a -8 AN fitting (3/4-16 UNF)",
                              "a -6 or -10 fitting would scale everything by 0.75 or 1.17"),
    "shroud_od": Dim(round(FIT_THREAD * 500 / 280, 1), "S1 FIG. 2, 500 px vs 280 px for the fitting thread",
                     "+-25 % (scale assumption) and +-5 % (reading)"),
    "tip_length": Dim(37.0, "S1 FIG. 2, shroud lip to the start of the stem about 1.1 x the shroud OD", "+-25 %"),
    "shroud_wall": Dim(2.0, "S1 FIG. 2-3, hatched shroud wall about 0.06 x OD", "+-0.7"),
    "gas_slot": Dim(1.4, "S1 FIG. 2-3, outer gas passage 144 drawn as a narrow slot about 0.04 x OD", "+-0.5"),
    "sleeve_wall": Dim(2.4, "S1 FIG. 2-3, outer sleeve 142 about 0.07 x OD", "+-0.7"),
    "lip_exit_r": Dim(9.0, "S1 FIG. 3, air lip 152 converges to about 0.53 x the shroud radius", "+-1.5"),
    "lip_len": Dim(4.0, "S1 FIG. 3", "+-1.5"),
    "swirler_od": Dim(15.0, "S1 FIG. 2-4, air swirler 145 about 0.45 x the shroud OD", "+-2"),
    "pilot_bore": Dim(8.0, "S1 FIG. 4, pilot air channel 170 holding the pressure atomizer 162, about 0.24 x OD",
                      "+-1.5"),
    "fuel_annulus_r": Dim(5.7, "S1 FIG. 3, liquid fuel transfer annulus 155 midway through the swirler wall", "+-0.8"),
    "fuel_annulus_w": Dim(0.6, "S1 FIG. 3, drawn as a thin slot", "+-0.3"),
    "conic_len": Dim(4.0, "S1 FIG. 3, fuel conic 160 at the forward end of the inner air sleeve 154", "+-1.5"),
    "conic_tip_r": Dim(5.0, "S1 FIG. 3", "+-1"),
    "conic_proud": Dim(1.0, "S1 FIG. 2, the conic stands slightly proud of the air lip", "+-1"),
    "vane_count": Dim(8, "est.: S1 FIG. 3 shows 3 vanes 148 on the near half", "+-2", unit="count"),
    "vane_angle": Dim(40.0, "est.: typical swirl vane angle; S1 FIG. 3 shows inclined vanes", "+-10 deg", unit="deg"),
    "vane_thk": Dim(1.0, "est.", "+-0.3"),
    "vane_len": Dim(6.0, "S1 FIG. 3, about 0.18 x OD axially", "+-2"),
    "gas_port_count": Dim(8, "est.: S1 says 'a plurality of circumferentially disposed gas exit ports 150'", "+-4",
                          unit="count"),
    "gas_port_dia": Dim(1.0, "S1 FIG. 3, round port 150 about 0.03 x OD", "+-0.4"),
    "fuel_port_count": Dim(8, "est.: 'a plurality of radially outwardly extending fuel exit ports 158'", "+-4",
                           unit="count"),
    "fuel_port_dia": Dim(0.6, "est.: not resolved in S1 FIG. 3", "+-0.3"),
    "stem_angle": Dim(27.0, "S1 FIG. 2, feed arm 112 axis to nozzle tip axis", "+-5 deg", unit="deg"),
    "stem_od": Dim(18.0, "S1 FIG. 3, stem about 0.55-0.7 x the shroud OD (perspective)", "+-4"),
    "stem_len": Dim(34.0, "S1 FIG. 3, stem about 1 x the shroud OD long beyond the shell", "+-8"),
    "stem_gas_bore": Dim(3.0, "est.: bore carrying gas from the feed arm's passage 122 into passage 144", "+-1.5"),
    "strut_count": Dim(3, "plausible: back struts carrying the swirler (not shown in S1)", "unknown", unit="count"),
    "liquid_socket_dia": Dim(2.0, "est.: socket for the main liquid feed tube 124 at fuel inlet 156", "+-0.8"),
}
R0 = d["shroud_od"].value / 2
L = d["tip_length"].value
r_sh_in = R0 - d["shroud_wall"].value
r_gas_in = r_sh_in - d["gas_slot"].value
r_slv_in = r_gas_in - d["sleeve_wall"].value
r_sw = d["swirler_od"].value / 2
r_bore = d["pilot_bore"].value / 2
r_lip = d["lip_exit_r"].value


def revolve(pts):
    """Closed (r, z) polygon revolved about the global Z axis."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


# ---- outer shell: shroud 140 + outer sleeve 142 bridged at both ends, air lip 152 at the exit
shell = revolve([(r_slv_in, 0), (R0, 0), (R0, L - 1.0), (R0 - 1.0, L), (r_lip, L),
                 (r_slv_in, L - d["lip_len"].value)])

# ---- stem toward the feed arm 112, tilted by stem_angle, on the -X side
a = math.radians(d["stem_angle"].value)
dv = cq.Vector(-math.sin(a), 0, -math.cos(a))
B = cq.Vector(-8.0, 0, 0)  # stem axis crosses the back plane here (est., so the stem's outer edge meets the shroud OD)
p_top = B - dv * 10.0
stem = cq.Workplane(cq.Plane(origin=p_top, xDir=cq.Vector(0, 1, 0), normal=dv)).circle(d["stem_od"].value / 2) \
    .extrude(10.0 + d["stem_len"].value)
body = shell.union(stem)
# air cavity: everything inside the sleeve bore, open at the back (the stem is left as a trough)
body = body.cut(cq.Workplane("XY").workplane(offset=-60).circle(r_slv_in).extrude(60 + L - d["lip_len"].value))
body = body.cut(revolve([(0, L - d["lip_len"].value - 0.01), (r_slv_in, L - d["lip_len"].value - 0.01),
                         (r_lip, L + 0.5), (0, L + 0.5)]))
# outer gas passage 144: annular slot between shroud and sleeve
body = body.cut(revolve([(r_gas_in, 2.0), (r_sh_in, 2.0), (r_sh_in, L - 7.0), (r_gas_in, L - 7.0)]))
# stem gas bore from the arm joint up into passage 144
g0 = cq.Vector(-(r_gas_in + r_sh_in) / 2 - 0.3, 0, 0)
g_top = g0 - dv * (2.6 / math.cos(a))
body = body.cut(cq.Workplane(cq.Plane(origin=g_top, xDir=cq.Vector(0, 1, 0), normal=dv))
                .circle(d["stem_gas_bore"].value / 2).extrude(60))
# gas exit ports 150: radial holes through the sleeve, upstream of the vanes
z_gp = L - 15.0
for i in range(int(d["gas_port_count"].value)):
    ang = 360.0 / d["gas_port_count"].value * (i + 0.5)
    port = (cq.Workplane("YZ").workplane(offset=r_slv_in - 1.0).center(0, z_gp)
            .circle(d["gas_port_dia"].value / 2).extrude((r_gas_in + 0.6) - (r_slv_in - 1.0)))
    body = body.cut(port.rotate((0, 0, 0), (0, 0, 1), ang))

# ---- air swirler 145 with the inner air sleeve 154 and fuel conic 160
z_sw0 = 5.0
z_tip = L + d["conic_proud"].value
cl = d["conic_len"].value
sw = revolve([(r_bore, z_sw0), (r_sw, z_sw0), (r_sw, z_tip - cl), (d["conic_tip_r"].value, z_tip), (r_bore, z_tip)])
# swirl vanes 148 between the swirler and the sleeve
vt, vl, va = d["vane_thk"].value, d["vane_len"].value, math.radians(d["vane_angle"].value)
r_v0, r_v1 = r_sw - 0.9, r_slv_in + 0.7
z_v = L - 8.0
for i in range(int(d["vane_count"].value)):
    v = (cq.Workplane("XY").box(r_v1 - r_v0, vt, vl / math.cos(va))
         .rotate((0, 0, 0), (1, 0, 0), d["vane_angle"].value)
         .translate(((r_v0 + r_v1) / 2, 0, z_v))
         .rotate((0, 0, 0), (0, 0, 1), 360.0 / d["vane_count"].value * i))
    sw = sw.union(v)
# back struts (plausible) tying the swirler to the sleeve
for i in range(int(d["strut_count"].value)):
    s_ = (cq.Workplane("XY").box(r_slv_in + 0.5 - (r_sw - 0.5), 2.0, 6.0)
          .translate(((r_sw - 0.5 + r_slv_in + 0.5) / 2, 0, z_sw0 + 3.0))
          .rotate((0, 0, 0), (0, 0, 1), 60.0 + 120.0 * i))
    sw = sw.union(s_)
body = body.union(sw)
# pilot air channel 170 (the pressure atomizer 162 is a separate part and is not drawn)
body = body.cut(cq.Workplane("XY").workplane(offset=z_sw0 - 1).circle(r_bore).extrude(z_tip - z_sw0 + 2))
# liquid fuel transfer annulus 155
rf, wf = d["fuel_annulus_r"].value, d["fuel_annulus_w"].value
body = body.cut(revolve([(rf - wf / 2, 9.0), (rf + wf / 2, 9.0), (rf + wf / 2, z_tip - cl - 0.6),
                         (rf - wf / 2, z_tip - cl - 0.6)]))
# fuel inlet 156: socket for the main liquid tube 124, from the back face of the swirler into the annulus
body = body.cut(cq.Workplane("XY").workplane(offset=z_sw0 - 0.5).center(-rf, 0)
                .circle(d["liquid_socket_dia"].value / 2).extrude(5.5))
# fuel exit ports 158: radial holes from the annulus out to the air mixing channel, just upstream of the conic
z_fp = z_tip - cl - 1.2
for i in range(int(d["fuel_port_count"].value)):
    ang = 360.0 / d["fuel_port_count"].value * (i + 0.25)
    port = (cq.Workplane("YZ").workplane(offset=rf - 0.1).center(0, z_fp)
            .circle(d["fuel_port_dia"].value / 2).extrude(r_sw - rf + 1.0))
    body = body.cut(port.rotate((0, 0, 0), (0, 0, 1), ang))

part = Part(
    slug="delavan-am-nozzle-tip-us20140367494",
    name="Delavan additively manufactured dual-fuel nozzle tip (nozzle body 125, US 2014/0367494 A1)",
    catalog_id="delavan-am-nozzle-tip-us20140367494",
    material="IN625",
    process="LPBF (DMLS)",
    grade="C",
    grade_reason="topology and proportions from the patent's sectioned FIG. 2-4 (public domain); absolute scale from "
                 "reading the gas inlet fitting 118 as a -8 AN fitting (+-25 %); vane, port and strut counts are "
                 "estimates; no dimension is stated anywhere in S1.",
    sources=S,
    dims=d,
    plausible=["three back struts carrying the air swirler (S1 only shows the vanes 148 joining it to the sleeve)",
               "vane count (8), angle (40 deg) and flat-plate shape; gas and liquid port counts (8 each)",
               "the socket for liquid feed tube 124 at fuel inlet 156, and the stem's gas bore joining passage 144",
               "the stem cut away by the open back (S1 FIG. 3 shows a hollow stem; how air enters the body is not "
               "described), material IN625 (S1 says Co-Cr or Ni-base powders)"],
    pins_down=["one monolithic body with: outer shroud 140 and outer sleeve 142 bridged at the ends with the gas "
               "passage 144 between them; air swirler 145 with radial vanes 148 to the sleeve; integral inner air "
               "sleeve 154 with the liquid annulus 155, exit ports 158 and fuel conic 160; air lip 152; central "
               "pilot air channel 170 for a separate pressure atomizer 162 (S1 text and FIG. 3-4)",
               "gas ports 150 upstream of the vanes; liquid ports 158 downstream; stem at about 27 deg to the tip axis",
               "proportions relative to the shroud OD (+-5-10 % reading error on a sectioned perspective drawing)"],
    still_guessed=["absolute scale: hinges on the fitting size (a -6 or -10 fitting gives a 26 or 40 mm shroud)",
                   "the hidden half (S1 shows half sections only), vane twist, port sizes",
                   "the feed arm 112, inlet fittings and pressure atomizer are not drawn (not part of the AM body)"],
    min_wall=d["vane_thk"].value,
    min_hole=d["fuel_port_dia"].value,
    section_axis="y",
    view=(1.0, -1.3, 0.5),
    role="Nozzle tip of an industrial dual-fuel (gas and liquid) fuel injector for a gas turbine combustor; S1 "
         "redesigns the brazed seven-piece tip of an Allison 501-K injector (shroud, sleeve, end ring, cast swirler, "
         "air lip, inner air sleeve, atomizer) as one DMLS body. Gas from the feed arm's central passage runs in the "
         "shroud wall and jets into the swirled air; main liquid fuel films off the fuel conic; a separate pressure "
         "atomizer in the central air channel is the pilot.",
    method="""
1. S1 (Google Patents, read 2026-12-13) gives the circuit layout in words and in sectioned FIG. 2-4, with no
   dimensions. Proportions were read off the full-resolution sheets relative to the shroud OD.
2. Scale: the gas inlet fitting 118 at the top of the feed arm (FIG. 2) is a male flared fitting. Read as a -8 AN
   fitting (3/4-16 UNF, 19.05 mm thread), its 280 px against the tip's 500 px gives a 34 mm shroud OD (+-25 %).
3. Radial stack from the drawing: shroud wall 2.0, gas slot 1.4, sleeve wall 2.4, air mixing channel to a 15 mm
   swirler, 8 mm pilot bore, 0.6 mm liquid annulus; lip converging to r 9 over 4 mm; conic 1 mm proud.
4. Stem at 27 deg (FIG. 2, feed arm to tip axis), its outer edge meeting the shroud OD. The back of the body is
   left open for the air and the feed tubes, which leaves the stem as a trough where it joins the shell.
5. Counts (8 vanes at 40 deg, 8 gas and 8 liquid ports, 3 struts) are estimates.
""",
    section_suggestion="the exit end of the tip (lip, vanes, conic, ports), 34 mm across and 15 mm tall, full size on the D40 plate",
    print_note="""
The whole body (about 50 x 34 x 76 mm with the stem) is too tall for FT-1, but the business end is not: a 15 mm
slice of the tip from the exit face down (shroud, gas slot, vanes, swirler, liquid annulus and conic) is 34 mm
across and fits the D40 plate at full size, exit face up. That keeps the features that matter for an AM nozzle:
the 0.6 mm annulus and ports (near FT-1's limit for powder removal), 1 mm vanes at 40 deg, and the converging lip
(a 30 deg-from-horizontal overhang that needs a check). Print in 316L or IN625 if available; AlSi10Mg for a shape
check.
""",
    images=[("ref-us20140367494-fig3.png", "S1", "US patent drawing (public domain)",
             "S1 FIG. 3, section of the monolithic nozzle body 125 with reference numerals, downsized to 1200 px")],
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
