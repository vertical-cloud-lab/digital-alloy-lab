"""Hub and blade carriers of a chemical tanker's ZF controllable-pitch propeller, rebuilt by MarineShaft: the hub's
blade seal areas with two layers of bronze and the blade carriers with Inconel 625, both by laser cladding, then
machined; the final measurements were witnessed by an ABS surveyor (case note of 10 November 2022). Grade D:
the source (S1) gives no size for the hub or the carriers. The only stated size is the new shaft coupling's
(Ø750/510 x 650 mm), so the hub is sized from its 510 mm bore with typical proportions. Issue 574. Run with the
CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "MarineShaft Repaired Propeller Equipment for Chemical Tanker", "Ship Technology (MarineShaft press release)",
           "undated (images uploaded 2022-11)",
           "https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/marineshaft-repaired-propeller-equipment/",
           "copyrighted, cited only",
           "a chemical tanker's ZF controllable-pitch propeller: the shaft's hydraulic coupling had rotated and seized; a new coupling in 28Mn6, "
           "'Ø750/510×650 mm'; the shaft cone's damage MAG-welded under ABS rules, heat treated and machined, NDT by FORCE Technology; "
           "'We used laser cladding to rebuild the hub's blade seal areas to their original size. Two layers of bronze cladding was applied.'; "
           "'The blade carriers were welded up by laser cladding and machined to fit the new dimension of the hub. For this, we used Inconel 625 "
           "material.'; blade feet and bolt areas machined clean; new sliding blocks from the maker; final measurements witnessed by an ABS surveyor"),
    Source("S2", "A chemical tanker incident required a new coupling and repair of the propeller equipment in a hurry",
           "Cyprus Shipping News (MarineShaft's case note)", "2022-11-10",
           "https://cyprusshippingnews.com/2022/11/10/a-chemical-tanker-incident-required-a-new-coupling-and-repair-of-the-propeller-equipment-in-a-hurry/",
           "copyrighted, cited only",
           "the same case, dated: an unplanned docking at a Swedish shipyard; the new coupling made in 12 working days; '2 layers of "
           "bronze cladding was applied.'; 'For this, we used Inconel 625 material.'; 'LPI test carried out accordingly'"),
]
d = {
    "shaft_d": Dim(510.0, "S1 stated: the new shaft coupling is Ø750/510 x 650 mm, so the shaft is 510 mm where the coupling grips it "
                          "(used only to size the hub)", "+-0 (stated, coupling bore)"),
    "hub_d": Dim(1450.0, "est.: about 2.8 times the shaft diameter, typical of controllable-pitch hubs", "+-25 %"),
    "hub_len": Dim(1500.0, "est.: about equal to the hub diameter", "+-25 %"),
    "Z": Dim(4, "est.: four blades, the usual number on a controllable-pitch propeller (not stated)", "3 to 5", unit="count"),
    "port_d": Dim(700.0, "est.: blade port, about 0.48 of the hub diameter", "+-20 %"),
    "seat_d": Dim(860.0, "est.: machined seat around each port, the blade seal area that was clad", "+-20 %"),
    "seat_depth": Dim(35.0, "est.: seat sunk below the hub's crown", "+-50 %"),
    "wall": Dim(165.0, "est.: hub wall around the central cavity (cavity radius 560 mm)", "+-30 %"),
    "fwd_d": Dim(1040.0, "est.: forward face that bolts to the shaft flange, about 2 shaft diameters", "+-20 %"),
    "aft_d": Dim(900.0, "est.: aft end where the hub cap fits", "+-25 %"),
    "carrier_d": Dim(690.0, "est.: blade carrier, 5 mm radial clearance in the port", "+-20 %"),
    "carrier_t": Dim(130.0, "est.: blade carrier from the seat down to the cavity", "+-30 %"),
    "n_bolts": Dim(8, "est.: blade bolts on each carrier", "6 to 10", unit="count"),
    "bolt_d": Dim(56.0, "est.: blade bolt holes (about M52)", "+-20 %"),
    "bolt_circle": Dim(560.0, "est.", "+-15 %"),
    "pin_d": Dim(130.0, "est.: crank pin that the crosshead's sliding block drives", "+-30 %"),
    "pin_len": Dim(120.0, "est.", "+-30 %"),
    "pin_offset": Dim(200.0, "est.: crank pin's offset from the blade axis", "+-30 %"),
    "layer_t": Dim(0.8, "est.: 0.8 mm per layer, MarineShaft's figure in other case notes (two bronze layers on the seal areas)", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
R = v("hub_d") / 2
r_cav = R - v("wall")  # 560
hl = v("hub_len") / 2
x_cyl = 520.0  # the crown is cylindrical from -x_cyl to +x_cyl; the ports and seats lie inside it

# hub: one revolved wall profile about the X axis (x, radius), hollow, with a pull-rod bore forward and the cap opening aft
prof = [(-hl, 150.0), (-hl, v("fwd_d") / 2), (-650.0, v("fwd_d") / 2), (-x_cyl, R), (x_cyl, R), (hl, v("aft_d") / 2),
        (hl, 300.0), (x_cyl + 40.0, 300.0), (x_cyl + 40.0, r_cav), (-500.0, r_cav), (-500.0, 150.0)]
hub = cq.Workplane("XY").polyline(prof).close().revolve(360.0, (0, 0, 0), (1, 0, 0))

r_seat = R - v("seat_depth")  # seat plane, distance from the axis
carriers = []
for i in range(int(v("Z"))):
    ang = 360.0 * i / int(v("Z"))
    # blade port and seat cut along +Z, then turned about X to the blade's angle
    port = cq.Workplane("XY").workplane(offset=0.0).circle(v("port_d") / 2).extrude(R + 50)
    seat = cq.Workplane("XY").workplane(offset=r_seat).circle(v("seat_d") / 2).extrude(R)
    cut = port.union(seat).rotate((0, 0, 0), (1, 0, 0), ang)
    hub = hub.cut(cut)
    # blade carrier: disc from the cavity's crown to the seat plane, bolt holes, crank pin into the cavity
    z0 = r_seat - v("carrier_t")
    car = cq.Workplane("XY").workplane(offset=z0).circle(v("carrier_d") / 2).extrude(v("carrier_t"))
    pts = [(v("bolt_circle") / 2 * math.cos(2 * math.pi * (k + 0.5) / v("n_bolts")),
            v("bolt_circle") / 2 * math.sin(2 * math.pi * (k + 0.5) / v("n_bolts"))) for k in range(int(v("n_bolts")))]
    car = car.cut(cq.Workplane("XY").workplane(offset=z0 - 1).pushPoints(pts).circle(v("bolt_d") / 2).extrude(v("carrier_t") + 2))
    pin = (cq.Workplane("XY").workplane(offset=z0 - v("pin_len")).center(v("pin_offset"), 0)
           .circle(v("pin_d") / 2).extrude(v("pin_len") + 5))
    car = car.union(pin).rotate((0, 0, 0), (1, 0, 0), ang)
    carriers.append(car.val())

SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound([hub.val()] + carriers))

part = Part(
    slug="marineshaft-abs-zf-cpp-hub-blade-carriers-bronze-in625", sources=S, dims=d,
    name="Controllable-pitch propeller hub and blade carriers (ZF) of a chemical tanker: blade seal areas rebuilt with bronze and "
         "carriers with Inconel 625 by laser cladding (ABS surveyor, 2022)",
    catalog_id="marineshaft-abs-zf-cpp-hub-blade-carriers-bronze-in625",
    material="NAB (C95800)",
    process="Powder laser cladding (DED): two layers of bronze on the hub's blade seal areas and Inconel 625 on the blade carriers; machined",
    grade="D",
    grade_reason="S1 names the parts and the cladding but gives no size for the hub or the carriers; the only stated size, the new "
                 "coupling's 510 mm bore, sets the shaft diameter, and the hub is drawn with typical proportions (a plausible shape).",
    plausible=["hub 1,450 mm across and 1,500 mm long, about 2.8 times the 510 mm shaft (not stated)",
               "four blades (not stated), each port 700 mm with an 860 mm machined seat (the seal area)",
               "a hollow hub with a 1,120 mm central cavity; the crosshead, sliding blocks, hub cap and blades are not drawn",
               "blade carriers as 690 mm discs with eight bolt holes and a crank pin, set in the ports with 5 mm clearance",
               "hub and carriers drawn in nickel-aluminum bronze (7.64 g/cm3); neither metal is stated"],
    pins_down=["a ZF controllable-pitch propeller on a chemical tanker (S1)",
               "the hub's blade seal areas rebuilt with two layers of bronze, and the blade carriers with Inconel 625, by laser cladding (S1)",
               "the new shaft coupling is Ø750/510 x 650 mm in 28Mn6 (S1); LPI test (S2); final measurements witnessed by an ABS surveyor (S1)"],
    still_guessed=["every size of the hub and the carriers", "the number of blades", "the hub's and carriers' metals",
                   "where on the carriers the Inconel 625 went (S1 says they were machined to fit the hub's new size)"],
    min_wall=35.0, min_hole=56.0,
    section_axis="y", section_at=0.0, view=(0.6, -1.0, 0.6),
    role="Hub of a controllable-pitch propeller, which holds the blades and turns them to change pitch, and the blade carriers that "
         "each blade bolts to (S1). The seal areas keep seawater out of the oil-filled hub.",
    method="A hollow hub revolved about the shaft axis, with four blade ports and a machined seat around each (the clad seal areas), and "
           "a blade carrier in each port: a disc with eight bolt holes and a crank pin into the cavity. All sizes are estimates scaled "
           "from the stated 510 mm shaft (S1). The cladding, two layers of bronze of about 0.8 mm each, was machined back to the original "
           "size, so it lies within the drawn surfaces and is not marked. The hub and the four carriers are five separate solids.",
    section_suggestion="the hub is 1.45 m across; a full-size 11 mm slab through a seat's clad rim (bronze over the hub metal, about 100 x 40 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of a clad seal area (two bronze layers on the hub metal) or of a "
               "carrier's Inconel 625 layer, up to 110 x 49 x 11 mm, fits T3; the parts themselves are a laser-cladding repair.",
    notes="The same job made a new shaft coupling (28Mn6, machined), MAG-welded the propeller shaft's cone under ABS rules, and fitted new "
          "sliding blocks from the maker (S1); none of those is additive, so they are not cataloged.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
