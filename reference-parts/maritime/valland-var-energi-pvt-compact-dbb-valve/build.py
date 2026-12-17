"""Valland PVT compact double block and bleed valve body (Var Energi), LPBF super duplex F55 on an EOS M 290.
Grade C: the faceted body, its five bosses and the 1/2 in NPT male inlet are scaled from the maker's two renders
on S1, using the inlet thread (21.3 mm OD) as the scale; channel routing and bores are plausible. Only the printed
body is modeled: the needle valves, bleed plug and fittings are bought parts. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Compact Double Block & Bleed Valve for Safe Depressurization in Oil & Gas Applications", "EOS GmbH", "n.d. (read 2026-12)",
           "https://www.eos.info/industries/customer-success-stories/energy/compact-double-block-bleed-valve",
           "copyrighted, cited only",
           "text: F55 super duplex on an EOS M 290, four channels in 35 mm, 1/2 in NPT interface, DNV-ST-B203; two renders "
           "('valland-bleed-valve-side', 'valland-bleed-valve-above') used to scale the body from the inlet thread"),
]
d = {
    "npt_od": Dim(21.3, "standard: 1/2 in NPT male thread OD (0.840 in), the interface stated in S1", "+-0.2 mm"),
    "npt_len": Dim(19.0, "S1 side render: thread about 68 px at 0.277 mm/px; 1/2 in NPT is 14 TPI", "+-3 mm"),
    "scale": Dim(0.277, "S1 side render (downscaled to 800 px): the thread spans 77 px = 21.3 mm", "+-8 %", unit="mm/px"),
    "neck_d": Dim(24.0, "S1 side render: neck about 58-62 px wide above the thread (wrench flats not drawn)", "+-4 mm"),
    "neck_h": Dim(16.0, "S1 side render: about 60 px", "+-4 mm"),
    "hub_af": Dim(74.0, "S1 side render: faceted hub about 270 px across between the bosses", "+-8 mm"),
    "hub_h": Dim(44.0, "S1 side render: about 160 px from the hub's underside to the top face", "+-6 mm"),
    "overall": Dim(110.0, "S1 side render: about 400 px from the drain boss to the OUT port face (check value, not an input)", "+-10 mm"),
    "valve_boss_d": Dim(30.0, "S1 renders: needle-valve bosses about 105-110 px across", "+-4 mm"),
    "valve_tilt": Dim(45.0, "S1 side render: both needle valves lean about 45 deg from the inlet axis", "+-8", unit="deg"),
    "port_boss_d": Dim(28.0, "S1 renders: OUT and DRAIN bosses about 100 px across", "+-4 mm"),
    "bonnet_bore": Dim(18.0, "est.: female thread for a needle-valve bonnet of an instrument valve (about M20 or 1/2 in)", "+-3 mm"),
    "port_bore": Dim(18.6, "standard: tap drill for a 1/2 in NPT female outlet (est. that OUT is 1/2 in NPT)", "+-2 mm"),
    "drain_bore": Dim(11.4, "standard: tap drill for a 1/4 in NPT drain (est.)", "+-2 mm"),
    "plug_bore": Dim(14.5, "est.: 3/8 in NPT-sized bleed-plug port under the top hex plug", "+-3 mm"),
    "chan_d": Dim(4.0, "est.: internal channels of an instrument DBB (orifice 4-5 mm)", "+-1 mm"),
    "inlet_bore": Dim(8.0, "est.: inlet bore through the 1/2 in NPT nipple", "+-2 mm"),
}
v = lambda k: float(d[k].value)


def ray(az_deg, tilt_deg):
    """Unit vector at azimuth az (deg from +X) tilted tilt (deg) from vertical."""
    a, t = math.radians(az_deg), math.radians(tilt_deg)
    return cq.Vector(math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))


H, AF = v("hub_h"), v("hub_af")
hub = cq.Workplane("XY").polygon(8, AF / math.cos(math.pi / 8)).extrude(H).edges(">Z").chamfer(9.0)
neck = cq.Workplane("XY").workplane(offset=-v("neck_h")).circle(v("neck_d") / 2).extrude(v("neck_h") + 1)
nipple = cq.Workplane("XY").workplane(offset=-v("neck_h") - v("npt_len")).circle(v("npt_od") / 2).extrude(v("npt_len") + 0.5)
body = hub.union(neck).union(nipple)

# bosses: (name, origin, direction, boss diameter, length from origin, bore diameter, bore depth)
c0 = cq.Vector(0, 0, H * 0.55)
bosses = [
    ("barrier 1 (needle valve)", c0, ray(120, v("valve_tilt")), v("valve_boss_d"), 50.0, v("bonnet_bore"), 22.0),
    ("barrier 2 (needle valve)", c0, ray(-50, v("valve_tilt")), v("valve_boss_d"), 50.0, v("bonnet_bore"), 22.0),
    ("OUT", cq.Vector(0, 0, H * 0.45), ray(10, 90), v("port_boss_d"), 54.0, v("port_bore"), 18.0),
    ("DRAIN", cq.Vector(0, 0, H * 0.45), ray(190, 72), v("port_boss_d"), 54.0, v("drain_bore"), 16.0),
]
for _, o, dv, bd, L, _, _ in bosses:
    body = body.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(bd / 2, L, o, dv)))
# bores from each boss face inward, then a channel to the hub core
cuts = []
for _, o, dv, bd, L, bore, depth in bosses:
    face = o + dv * L
    cuts.append(cq.Solid.makeCylinder(bore / 2, depth + 1, face + dv * 1.0, dv * -1))
    cuts.append(cq.Solid.makeCylinder(v("chan_d") / 2, L - depth + 2, face - dv * depth, dv * -1))
# top bleed-plug port and its channel, inlet bore and the cross channels (routing plausible)
cuts.append(cq.Solid.makeCylinder(v("plug_bore") / 2, 16.0, cq.Vector(0, 0, H + 1), cq.Vector(0, 0, -1)))
cuts.append(cq.Solid.makeCylinder(v("chan_d") / 2, H * 0.6, cq.Vector(0, 0, H - 14.0), cq.Vector(0, 0, -1)))
z_in = -v("neck_h") - v("npt_len") - 1
cuts.append(cq.Solid.makeCylinder(v("inlet_bore") / 2, v("neck_h") + v("npt_len") + 6, cq.Vector(0, 0, z_in), cq.Vector(0, 0, 1)))
for o, dv in ((bosses[0][1], bosses[0][2]), (bosses[1][1], bosses[1][2])):
    cuts.append(cq.Solid.makeCylinder(v("chan_d") / 2, 14.0, o, dv))
for c in cuts:
    body = body.cut(cq.Workplane("XY").add(c))
SHAPE = body

part = Part(
    slug="valland-var-energi-pvt-compact-dbb-valve", sources=S, dims=d,
    name="Valland PVT compact double block and bleed valve body for Var Energi (LPBF super duplex F55)",
    catalog_id="valland-var-energi-pvt-compact-dbb-valve",
    material="Super duplex F55 (S32760)",
    process="LPBF (EOS M 290), heat treated (Valland3D in-house parameters)",
    grade="C",
    grade_reason="body outline, boss layout and sizes scaled from the maker's two renders (S1) using the stated 1/2 in "
                 "NPT inlet (21.3 mm OD) as the scale; bores, ports and channel routing are plausible.",
    plausible=["octagonal hub with a chamfered top standing in for the faceted, as-printed body",
               "bonnet, outlet and drain bores (thread sizes guessed); threads drawn as plain bores and a plain nipple",
               "internal channel routing (four channels per S1, paths guessed)"],
    pins_down=["1/2 in NPT male inlet that screws into the main valve's existing port (S1)",
               "two needle-valve barriers leaning about 45 deg, a top bleed plug, OUT and DRAIN ports (S1 renders, labels on the body)",
               "F55 super duplex, EOS M 290, DNV-ST-B203 AMC level 2, in service with Var Energi (S1)"],
    still_guessed=["internal channels and seat geometry", "port thread sizes", "the exact facet pattern of the body"],
    min_wall=3.0, min_hole=4.0,
    section_axis="y", section_at=0.0, view=(1.0, -0.8, 0.7),
    role="Accessory valve screwed into a cavity port of a main (double expanding gate) valve offshore: two needle-valve "
         "barriers with a bleed between them, to vent and monitor the main valve's cavity without hydrate trouble.",
    method="Both S1 images are maker's renders of the assembled valve. In the side render (downscaled to 800 x 600 px) "
           "the 1/2 in NPT male inlet thread spans 77 px, so 21.3 mm / 77 px = 0.277 mm/px. With that scale the dark "
           "printed body measures about 400 px (110 mm) from the DRAIN boss to the OUT face, the faceted hub about "
           "270 px (75 mm) across and about 160 px (44 mm) tall, the needle-valve bosses about 105-110 px (30 mm) across. "
           "The hub is drawn as an octagonal prism with a chamfered top; the two needle-valve bosses lean 45 deg from the "
           "inlet axis on opposite sides (azimuths 120 and -50 deg), the OUT boss is horizontal and the DRAIN boss rises "
           "about 18 deg, as in the renders. Bores are cut from each boss face with a 4 mm channel to the core, a top "
           "bleed-plug port, and an 8 mm inlet bore up the nipple. S1's 'four independent internal channels within 35 mm "
           "of length' does not match the scaled body (about 60 mm from the inlet shoulder to the top): it may describe "
           "the channel block between the barriers rather than the whole body.",
    section_suggestion="full size does not fit (about 110 x 100 x 80 mm); print a 0.4x whole body on T3, or a full-size 11 mm slice through the hub and two bosses (about 105 x 47 mm, trimmed) on T3",
    notes="The bought parts seen in the renders (two T-handle needle valves, a hex bleed plug, a capped drain fitting, an "
          "Allen-head plug) are not modeled. The material key has no handbook density in refpart.py; super duplex is "
          "about 7.8 g/cm3.",
    print_note="The real body is an LPBF part already (EOS M 290), so a scaled copy is a fair FT-1 test: at about 0.4x it "
               "fits T3 with the inlet axis vertical. A full-size 11 mm slice through the hub and the two valve bosses "
               "shows the internal channels (4 mm) and the bonnet bores, and checks F55-like duplex powder for channel "
               "clearing.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
