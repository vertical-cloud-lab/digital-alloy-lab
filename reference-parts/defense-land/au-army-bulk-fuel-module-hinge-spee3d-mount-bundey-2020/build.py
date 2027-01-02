"""Bulk fuel support module hinge (the manual fuel pump's mounting bracket), designed by the Australian Army's 1st
Combat Service Support Battalion and cold-spray printed in aluminum bronze on a SPEE3D WarpSPEE3D during the 2020
field trial at Mount Bundey. Reconstruction for issue 575 from SPEE3D's case-study photo of the finished two-piece
hinge (S2) and its field photo of the lower clevis on the module (S1), scaled so the model's mass in aluminum bronze
equals the stated 700 g. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import DENSITY, Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Australian Army proves metal 3D printing can strengthen sovereign capability", "SPEE3D",
           "2020-09-04",
           "https://www.spee3d.com/australian-army-proves-metal-3d-printing-can-strengthen-sovereign-capability/",
           "copyrighted, cited only (photos kept out of the repo)",
           "'an essential metal mounting bracket on the bulk fuel support module which was not in the field supply "
           "inventory', printed in thirty minutes; field photo IMG_1559 ('A 3D printed bracket being installed on the "
           "Bulk Fuel Module', 800 x 600 px): the lower clevis on the module's round top beside a brass fitting, read "
           "for the base plate, the lugs and the web between them"),
    Source("S2", "Case study: Bulk Fuel Module Hinge", "SPEE3D", "2021-05",
           "https://www.spee3d.com/wp-content/uploads/2021/05/SPEE3D_Bulk-Fuel-Module-Hinge-A4-2.pdf",
           "copyrighted, cited only (photo kept out of the repo)",
           "'PRINT TIME 10 MINUTES', 'MATERIAL ALUMINIUM BRONZE', 'WEIGHT 700 G', 'PRINT COST $35 (USD)'; studio "
           "photo of the assembled hinge in three-quarter view: base plate with four corner holes, two upright lugs, "
           "cross pin with a gray end cap, a tongue pivoting between the lugs and a square top flange with four corner "
           "holes and a central bore holding a seal; every proportion is read from it"),
]

TARGET_G = 700.0  # S2, the assembled hinge (both parts and the pin)
RHO = DENSITY["Aluminum bronze"]

# Proportions as fractions of the base plate's length along the pin axis (L), read from S2's photo (base plate
# about 370 px, lugs about 150 px to the pin axis, pin cap about 90 px, top flange about 0.65 L) and checked against
# S1's field photo of the lower clevis.
P = {
    "base_w": 0.78, "base_t": 0.10, "hole": 0.10, "hole_in": 0.11,
    "lug_t": 0.15, "gap": 0.32, "lug_d": 0.42, "pin_z": 0.52, "pin_d": 0.15, "cap_d": 0.24, "cap_t": 0.06,
    "web_lo": 0.07, "web_hi": 0.20,
    "tongue_top": 0.90, "flange": 0.65, "flange_t": 0.11, "fhole": 0.085, "fhole_in": 0.095,
    "seal_d": 0.30, "seal_depth": 0.07, "bore_d": 0.17, "bore_depth": 0.14,
}


def make(L):
    k = {n: f * L for n, f in P.items()}
    bw, bt = k["base_w"], k["base_t"]
    # lower clevis: base plate (pin axis along x), lugs either side of the gap, a ramped web between them
    body = cq.Workplane("XY").box(L, bw, bt).translate((0, 0, bt / 2)).edges("|Z").fillet(0.06 * L)
    for sx in (-1, 1):
        for sy in (-1, 1):
            body = body.cut(cq.Workplane("XY").center(sx * (L / 2 - k["hole_in"]), sy * (bw / 2 - k["hole_in"]))
                            .circle(k["hole"] / 2).extrude(bt + 2).translate((0, 0, -1)))
    zp, d, g, lt = k["pin_z"], k["lug_d"], k["gap"], k["lug_t"]
    for sx in (-1, 1):
        x0 = sx * (g / 2 + lt / 2)
        lug = (cq.Workplane("YZ").workplane(offset=x0 - lt / 2)
               .moveTo(-d / 2, bt - 0.5).lineTo(d / 2, bt - 0.5).lineTo(d / 2, zp)
               .threePointArc((0, zp + d / 2), (-d / 2, zp)).close().extrude(lt))
        body = body.union(lug)
    web = (cq.Workplane("YZ").workplane(offset=-g / 2 - 0.5)
           .polyline([(-d / 2, bt - 0.5), (d / 2, bt - 0.5), (d / 2, bt + k["web_hi"]), (-d / 2, bt + k["web_lo"])])
           .close().extrude(g + 1))
    body = body.union(web)
    # upper part: a tongue rounded about the pin axis between the lugs, carrying the square top flange
    tw = g - 0.03 * L
    zt = k["tongue_top"]
    tongue = (cq.Workplane("YZ").workplane(offset=-tw / 2)
              .moveTo(-d / 2, zt).lineTo(-d / 2, zp).threePointArc((0, zp - d / 2), (d / 2, zp)).lineTo(d / 2, zt)
              .close().extrude(tw))
    F, ft = k["flange"], k["flange_t"]
    flange = cq.Workplane("XY").workplane(offset=zt - 0.5).rect(F, F).extrude(ft + 0.5).edges("|Z").fillet(0.05 * L)
    upper = tongue.union(flange)
    for sx in (-1, 1):
        for sy in (-1, 1):
            upper = upper.cut(cq.Workplane("XY").workplane(offset=zt - 1).center(sx * (F / 2 - k["fhole_in"]),
                                                                                   sy * (F / 2 - k["fhole_in"]))
                              .circle(k["fhole"] / 2).extrude(ft + 2))
    top = zt + ft
    upper = upper.cut(cq.Workplane("XY").workplane(offset=top - k["seal_depth"]).circle(k["seal_d"] / 2)
                      .extrude(k["seal_depth"] + 1))
    upper = upper.cut(cq.Workplane("XY").workplane(offset=top - k["seal_depth"] - k["bore_depth"])
                      .circle(k["bore_d"] / 2).extrude(k["bore_depth"] + 1))
    # the pin bore through lugs and tongue, then the pin with its end cap on the +x side
    span = g + 2 * lt
    bore = cq.Workplane("YZ").workplane(offset=-span / 2 - 1).center(0, zp).circle(k["pin_d"] / 2 + 0.2).extrude(span + 2)
    body = body.cut(bore)
    upper = upper.cut(bore)
    pin = (cq.Workplane("YZ").workplane(offset=-span / 2).center(0, zp).circle(k["pin_d"] / 2).extrude(span)
           .union(cq.Workplane("YZ").workplane(offset=span / 2).center(0, zp).circle(k["cap_d"] / 2)
                  .extrude(k["cap_t"])))
    return body.union(upper).union(pin)


# Solve for the length that gives the stated mass in aluminum bronze (volume scales with L^3)
L0 = 80.0
V0 = make(L0).val().Volume()
L = round(L0 * (TARGET_G / RHO * 1000 / V0) ** (1 / 3), 1)
shape = make(L)
f = lambda n: round(P[n] * L, 1)

d = {
    "base_l": Dim(L, "set so the model weighs the stated 700 g in aluminum bronze (S2; 7.64 g/cm3, handbook); S1's "
                     "field photo agrees within its scale (a brass fitting and fingers)", "+-12 %",
                  note="sets the scale of the rest; the 700 g may include machining allowance or not"),
    "base_w": Dim(f("base_w"), "S2, 0.78 of the base length", "+-15 %"),
    "base_t": Dim(f("base_t"), "S2 and S1, plate edge about 0.10 of the base length", "+-30 %"),
    "base_hole": Dim(f("hole"), "S2 and S1, four corner holes about 0.10 of the base length", "+-25 %"),
    "lug_t": Dim(f("lug_t"), "S1, each lug about 0.15 of the base length thick", "+-25 %"),
    "lug_gap": Dim(f("gap"), "S2, the tongue fills a gap about 0.32 of the base length", "+-20 %"),
    "lug_depth": Dim(f("lug_d"), "S2 and S1, lug depth about 0.42 of the base length, tops rounded about the pin",
                     "+-20 %"),
    "pin_axis_z": Dim(f("pin_z"), "S2, pin axis about 150 px above the plate's lower edge over a 370 px plate",
                      "+-15 %"),
    "pin_d": Dim(f("pin_d"), "est.: a pin about 0.6 of the cap (the pin itself is hidden)", "+-30 %"),
    "pin_cap_d": Dim(f("cap_d"), "S2, gray end cap about 90 px over a 370 px plate", "+-20 %"),
    "web_height": Dim(f("web_hi"), "S1, a ramped web between the lugs, higher at the back (dark machined face)",
                      "+-40 %"),
    "tongue_top_z": Dim(f("tongue_top"), "S2, the flange sits about 0.9 of the base length above the plate's "
                                         "underside when upright", "+-20 %"),
    "flange": Dim(f("flange"), "S2, square top flange about 0.65 of the base length", "+-20 %"),
    "flange_t": Dim(f("flange_t"), "S2, flange edge thickness", "+-30 %"),
    "flange_hole": Dim(f("fhole"), "S2, four corner holes", "+-25 %"),
    "seal_bore_d": Dim(f("seal_d"), "S2, central bore with a seal or bushing, about 0.30 of the base length", "+-25 %"),
}

part = Part(
    slug="au-army-bulk-fuel-module-hinge-spee3d-mount-bundey-2020",
    name="Bulk fuel support module hinge (manual fuel pump mounting bracket), cold-spray printed in aluminum bronze "
         "by the Australian Army's 1CSSB, Mount Bundey 2020",
    catalog_id="au-army-bulk-fuel-module-hinge-spee3d-mount-bundey-2020", material="Aluminum bronze",
    process="Cold spray AM (SPEE3D WarpSPEE3D), faces and bores machined",
    grade="C",
    grade_reason="shape read from SPEE3D's case-study photo of the finished two-piece hinge (S2) and its field photo of "
                 "the lower clevis being installed (S1); size set so the model weighs the stated 700 g in aluminum "
                 "bronze (S2), as the Finnish MT-LB fastener was sized to its stated volume. Nothing is dimensioned, "
                 "so every length carries the mass's uncertainty (+-12 % in length for about +-30 % in volume) on top "
                 "of its own ratio error.",
    sources=S, dims=d,
    plausible=["the ramp of the web between the lugs", "the seal recess and blind bore under the top flange (the "
               "flange's far side is not shown)", "a plain pin with one end cap (the other end is hidden)",
               "solid lugs and tongue (no pockets)"],
    pins_down=["a two-piece clevis hinge: a base plate with four corner holes and two upright lugs, and a tongue that "
               "pivots between them on a cross pin, carrying a square flange with four corner holes and a central "
               "seal bore (S2)", "the lower clevis bolts to the round top of the module's pump or filter housing (S1)",
               "aluminum bronze, 700 g, printed in 10 minutes for $35 (S2)"],
    still_guessed=["every absolute size (scaled from the mass)", "the pin and hole diameters",
                   "the tongue's travel and stops", "whether the 700 g is as printed or finished"],
    min_wall=f("base_t"), min_hole=f("fhole"), section_axis="x", view=(1.2, -1.0, 0.9),
    role="Hinged mounting bracket for the manual fuel pump on the Australian Army's bulk fuel support module: the "
         "lower clevis bolts to the module's housing and the upper flange carries the pump fitting, so the pump can "
         "be swung into place. The part was not in the field supply inventory; 1CSSB designed it, printed it in "
         "aluminum bronze on the WarpSPEE3D and fitted it during the 2020 field trial at Mount Bundey (S1, S2).",
    method=f"""
1. S2's studio photo gives the parts and their proportions, all as fractions of the base plate's length along the
   pin axis: base 0.78 wide, lugs 0.15 thick either side of a 0.32 gap, pin axis 0.52 up, pin cap 0.24 across,
   top flange 0.65 square with a 0.30 seal bore. S1's field photo of the lower clevis on the module confirms the
   base plate, the lugs and the ramped web between them.
2. Scale: the model is built at a trial size, its volume measured, and the length solved so that the volume times
   aluminum bronze's 7.64 g/cm3 equals the stated 700 g. That gives a base plate {L} mm long. The pin is included;
   the seal and any fasteners are not.
3. The hinge is drawn upright (flange level). In S2 the upper part is swung about 20 deg toward the camera.
""",
    section_suggestion=f"the top flange with its four corner holes and seal bore, about {f('flange')} mm square and 11 mm tall, on the T3 plate",
    print_note=f"""
Assembled, the hinge is about {L} x {f('base_w')} x {round(f('tongue_top') + f('flange_t'), 1)} mm, too tall for
FT-1's beds (11 or 15 mm builds). Two full-size pieces carry its features: the top flange with its four corner holes,
seal recess and the root of the tongue (about {f('flange')} mm square, 11 mm tall, on the T3 plate), and a strip of
the base plate with two corner holes and the feet of both lugs and the web (about {L} x 47 x 11 mm, T3). The real
hinge is cold-sprayed aluminum bronze and machined; an LPBF copy in a copper alloy or 316L tests the geometry and
the hole positions, not the cold spray process.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.04, angtol=0.2)
