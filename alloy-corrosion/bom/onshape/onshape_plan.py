"""What goes into Onshape: one document per group of printed parts that are assembled together.
Transforms are in mm and degrees about z, from the repo's CAD frames (cad_parts.json, build_parts.json,
deck_keys.py's POCKETS and placed_key())."""
import math
from pathlib import Path

REPO = str(Path(__file__).resolve().parents[2])   # alloy-corrosion/
CU = REPO + "/copper/cad/"
BC = REPO + "/bom/cad/"

STATIONS_X, STATION_Y, FACE_Z, LID_TOP = (185.0, 210.0, 235.0, 260.0), 240.0, 22.0, 6.0
POCKETS = {   # deck_keys.py POCKETS: (x, y, corner_deg, underside z)
    "coupon_tray": [(187.5, 225.0, 90.0, 0.0), (262.5, 225.0, 90.0, 0.0), (187.5, 270.0, -90.0, 0.0), (262.5, 270.0, -90.0, 0.0)],
    "cup_block_3": [(37.5, 225.0, -90.0, 0.0), (87.5, 225.0, -90.0, 0.0), (37.5, 270.0, -90.0, 0.0), (87.5, 270.0, -90.0, 0.0)],
    "tube_rack_2x8": [(187.5, 45.0, -90.0, 0.0), (237.5, 45.0, -90.0, 0.0)],
    "tip_waste_cup": [(387.5, 135.0, 90.0, 0.0)],
    "tip_rack_2x15": [(262.5, 90.0, -90.0, 0.0), (262.5, 180.0, -90.0, 0.0)],
}
KEY_CORNER_DEG, KEY_BOTTOM = -90.0, -15.0   # the key STEP is printed latch end down, its nub's corner toward -Y


def key_places(part):
    """placed_key(): turn the STEP about z by (corner - CORNER_DEG), then put its deck top at the part's underside."""
    return [(x, y, z0 + KEY_BOTTOM, corner - KEY_CORNER_DEG) for x, y, corner, z0 in POCKETS[part]]


KEY = dict(file=BC + "deck_clip_key.step", tab="P19 Deck key, clip-in", name="Deck key, clip-in", pn="P19",
           desc="Clip-in deck key (byu-vcl#354): 10.4 x 24.8 mm pill, latch arms under the deck, nub 0.05 mm a side over the part's pocket. Printed latch end down.")

DOCS = [
    dict(name="Electrode cap", key="cap",
         desc=("Corrosion setup on the CubXL: the electrode cap the magnetic capper carries from well to well. "
               "P01 cap (0.12 mm clearance skirt, no O-ring; recommended), P02 carrier (reference guide and three "
               "legs for the Pt coil), P18 cap with the AS568-016 radial seal (fallback only) and the cap for the "
               "bent LF-2-Bent90 reference. Cap frame: origin at the centre of the skirt underside, z up; seated on a "
               "well lid, deck = cap + (station x, 240, 28). From github.com/vertical-cloud-lab/digital-alloy-lab, "
               "alloy-corrosion/copper/cad (PR 264), imported 2026-12-02."),
         parts={
             "cap": dict(file=CU + "electrode_cap.step", tab="P01 Electrode cap", name="Electrode cap", pn="P01",
                         desc="Electrode cap, 0.12 mm clearance skirt, no O-ring (recommended). PETG 100 %, skirt down."),
             "carrier": dict(file=CU + "electrode_carrier.step", tab="P02 Electrode carrier", name="Electrode carrier", pn="P02",
                             desc="Press-fits into the cap: reference guide and three legs for the Pt coil. PETG 100 %, flange down."),
             "cap_oring": dict(file=CU + "electrode_cap_oring.step", tab="P18 Electrode cap, O-ring (fallback)",
                               name="Electrode cap, O-ring (fallback)", pn="P18",
                               desc="Fallback cap with an AS568-016 radial seal; print only if the clearance cap loses too much water."),
             "cap_bent": dict(file=CU + "electrode_cap_bent90.step", tab="Electrode cap for the bent reference",
                              name="Electrode cap for the bent reference", pn="P01-bent",
                              desc="Cap with a slot for the custom LF-2-Bent90 reference, instead of P01 if that form is ordered."),
         },
         assemblies=[
             ("Electrode cap assembly", [("cap", (0, 0, 0, 0)), ("carrier", (0, 0, 0, 0))]),
             ("Electrode cap assembly, bent reference", [("cap_bent", (0, 0, 0, 0)), ("carrier", (0, 0, 0, 0))]),
         ]),
    dict(name="Coupon tray", key="tray",
         desc=("Corrosion setup on the CubXL: the coupon tray with its four stations, the well lids, the shims and the "
               "clip-in deck keys. Deck frame (CubOS, Ben's 2026-10-02 calibration): the tray is at deck x 170-275, "
               "y 220-275. Well lids are drawn in the well frame (origin on the well axis at the coupon face) and sit "
               "at (station x, 240, 22), stations x 185, 210, 235, 260. From "
               "github.com/vertical-cloud-lab/digital-alloy-lab (PR 264), imported 2026-12-02."),
         parts={
             "tray": dict(file=CU + "coupon_tray.step", tab="P06 Coupon tray", name="Coupon tray", pn="P06",
                          desc="Coupon tray: 4 stations, WE and pad spring pins, M3 inserts, bus channels, 4 deck-key pockets."),
             "lid006": dict(file=BC + "well_lid_v2_006.step", tab="P03 Well lid v2, AS568-006", name="Well lid v2, AS568-006", pn="P03",
                            desc="Well lid v2 for AS568-006 (main wells). PETG 100 %, pause for two 4 x 2 mm magnets."),
             "lid008": dict(file=BC + "well_lid_v2_008.step", tab="P04 Well lid v2, AS568-008", name="Well lid v2, AS568-008", pn="P04",
                            desc="Well lid v2 for AS568-008 (calibration well, 0.157 cm2)."),
             "lid010": dict(file=BC + "well_lid_v2_010.step", tab="P05 Well lid v2, AS568-010", name="Well lid v2, AS568-010", pn="P05",
                            desc="Well lid v2 for AS568-010 (calibration well, 0.289 cm2)."),
             "shim1": dict(file=CU + "shim_1mm.step", tab="P07 Shim 1 mm", name="Shim 1 mm", pn="P07-1",
                           desc="1 mm shim under a thinner piece; keeps the coupon face at deck z 22."),
             "shim3": dict(file=CU + "shim_3mm.step", tab="P07 Shim 3 mm", name="Shim 3 mm", pn="P07-3",
                           desc="3 mm shim under a thinner piece; keeps the coupon face at deck z 22."),
             "key": KEY,
         },
         assemblies=[
             ("Coupon tray assembly",
              [("tray", (0, 0, 0, 0))]
              + [("lid006", (sx, STATION_Y, FACE_Z, 0)) for sx in STATIONS_X]
              + [("key", kp) for kp in key_places("coupon_tray")]),
         ]),
    dict(name="Cup block", key="cup",
         desc=("Corrosion setup on the CubXL: the cup block (rinse 2, rinse 1 and the park cup, each with the well "
               "lid's 16 mm boss) and its four clip-in deck keys. Deck frame (CubOS): cups at deck (30/60/90, 245). "
               "From github.com/vertical-cloud-lab/digital-alloy-lab (PR 264), imported 2026-12-02."),
         parts={
             "cup": dict(file=BC + "cup_block_3.step", tab="P08 Cup block", name="Cup block", pn="P08",
                         desc="Cup block: rinse 2 (ASW), rinse 1 (DI), park cup; pause at z 44.6 for six magnets."),
             "key": KEY,
         },
         assemblies=[("Cup block assembly", [("cup", (0, 0, 0, 0))] + [("key", kp) for kp in key_places("cup_block_3")])]),
    dict(name="Tube rack", key="tube",
         desc=("Corrosion setup on the CubXL: the 2 x 8 rack for open 0.5 mL tubes, its two clip-in deck keys, and the "
               "tube fit-test strip. Deck frame (CubOS): the rack is at deck x 170-266, y 28-62. From "
               "github.com/vertical-cloud-lab/digital-alloy-lab (PR 264), imported 2026-12-02."),
         parts={
             "rack": dict(file=BC + "tube_rack_2x8.step", tab="P10 Tube rack 2 x 8", name="Tube rack 2 x 8", pn="P10",
                          desc="2 x 8 rack for open 0.5 mL tubes; set hole_d from the fit strip first."),
             "strip": dict(file=BC + "fit_strip_tube.step", tab="P12 Fit strip, tubes", name="Fit strip, tubes", pn="P12-tube",
                           desc="Tube fit test: holes 7.8 to 8.8 mm. Print on the printer and filament the rack will use."),
             "key": KEY,
         },
         assemblies=[("Tube rack assembly", [("rack", (0, 0, 0, 0))] + [("key", kp) for kp in key_places("tube_rack_2x8")])]),
    dict(name="Tip waste cup", key="waste",
         desc=("Corrosion setup on the CubXL: the 30 mm tip waste cup and its clip-in deck key, centred under it since "
               "2026-12-01. Deck frame (CubOS): copper deck (387.5, 135). From "
               "github.com/vertical-cloud-lab/digital-alloy-lab (PR 264), imported 2026-12-02."),
         parts={
             "cup": dict(file=BC + "tip_waste_cup.step", tab="P09 Tip waste cup", name="Tip waste cup", pn="P09",
                         desc="Tip waste cup, 30 mm, top z 50, one deck-key pocket under its centre."),
             "key": KEY,
         },
         assemblies=[("Tip waste cup assembly", [("cup", (0, 0, 0, 0))] + [("key", kp) for kp in key_places("tip_waste_cup")])]),
    dict(name="Tip rack 2 x 15", key="tiprack",
         desc=("Corrosion setup on the CubXL: the second 2 x 15 tip rack (138 x 20 mm), its two clip-in deck keys, and "
               "the tip fit-test strip. The BOM prefers a second copy of Ben's rack 1 (the 20uL tip rack document). "
               "Deck frame (CubOS). From github.com/vertical-cloud-lab/digital-alloy-lab (PR 264), imported 2026-12-02."),
         parts={
             "rack": dict(file=BC + "tip_rack_2x15.step", tab="P11 Tip rack 2 x 15", name="Tip rack 2 x 15", pn="P11",
                          desc="Second 2 x 15 tip rack (138 x 20 mm), two deck keys."),
             "strip": dict(file=BC + "fit_strip_tip.step", tab="P12 Fit strip, tips", name="Fit strip, tips", pn="P12-tip",
                           desc="Tip fit test: holes 4.2 to 5.4 mm. Print on the printer and filament the rack will use."),
             "key": KEY,
         },
         assemblies=[("Tip rack 2 x 15 assembly", [("rack", (0, 0, 0, 0))] + [("key", kp) for kp in key_places("tip_rack_2x15")])]),
    dict(name="Bench cell", key="bench",
         desc=("Corrosion setup: the 250 mL bench flat cell for the copper calibration (AS568-013 window, 0.92 cm2), "
               "its clamp plate and its loose cover. Cell frame: z 0 is the coupon face (the body's underside). From "
               "github.com/vertical-cloud-lab/digital-alloy-lab (PR 264), imported 2026-12-02."),
         parts={
             "body": dict(file=BC + "bench_cell_body.step", tab="P15 Bench cell body", name="Bench cell body", pn="P15",
                          desc="250 mL flat cell body, AS568-013 window in the floor. PETG 100 %, floor down."),
             "clamp": dict(file=BC + "bench_cell_clamp.step", tab="P16 Bench cell clamp", name="Bench cell clamp", pn="P16",
                           desc="Clamp plate: 20 x 20 coupon pocket, WE spring pin, 4 x M3 x 8 in 5 mm counterbores."),
             "cover": dict(file=BC + "bench_cell_cover.step", tab="P17 Bench cell cover", name="Bench cell cover", pn="P17",
                           desc="Loose cover: holes for a 10 mm graphite counter and a 6 mm reference, a spare, a vent."),
         },
         assemblies=[("Bench cell assembly", [("body", (0, 0, 0, 0)), ("clamp", (0, 0, 0, 0)), ("cover", (0, 0, 0, 0))])]),
    dict(name="Deck keys", key="keys",
         desc=("Corrosion setup on the CubXL: the clip-in deck key (byu-vcl#354) that holds each printed part to the "
               "deck's slots. P19 with the 0.05 mm nub (13 needed), and the line-to-line key in case a pocket prints "
               "tight. Print orientation: latch end on the bed, nub up. From "
               "github.com/vertical-cloud-lab/digital-alloy-lab (PR 264), imported 2026-12-02."),
         parts={
             "key": KEY,
             "key0": dict(file=BC + "deck_clip_key_0.00.step", tab="P19 Deck key, line to line", name="Deck key, line to line",
                          pn="P19-0.00", desc="Clip-in deck key with the nub line to line with the pocket, in case a pocket prints tight."),
         },
         assemblies=[]),
]


def transform(x, y, z, deg):
    """Onshape's 4 x 4 row-major transform, metres: turn about z by deg, then move by (x, y, z) mm."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    c, s = round(c, 12), round(s, 12)
    return [c, -s, 0.0, x / 1000.0, s, c, 0.0, y / 1000.0, 0.0, 0.0, 1.0, z / 1000.0, 0.0, 0.0, 0.0, 1.0]
