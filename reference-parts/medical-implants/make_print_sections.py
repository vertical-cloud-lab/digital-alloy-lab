"""Cut the FT-1 print pieces for the parts in PRINT_FIRST.md out of their reconstructions.

Copied from vertical-cloud-lab/aerospace-am-reference-parts at commit 561a5fa56a93718f6a9e7147e54f46e1080f60ee;
only the SECTIONS table is this field's (medical implants). The code below it is unchanged.

    python make_print_sections.py <slug> [<slug> ...]     (CadQuery env; one part per call keeps memory bounded)

For each slug in SECTIONS this imports `<slug>/<slug>.step`, keeps the part inside a box or cylinder given in the
model's own coordinates (or the whole part), scales it if asked, and writes `<slug>/print/<name>.step`, `.stl`, a
preview `.png` and `<name>.json` (size, FT-1 bed and fit, fine features). The pieces are geometry for test prints:
cut faces are flat and open any internal channels they cross, which is what lets the powder out of a coupon.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import _vtk_render, ft1_fit  # noqa: E402

# name, kind ("whole" | "box" | "cyl"), params (model mm), scale, what it tests.
# Medical-implant pieces (issue 579). Coordinates come from each reconstruction's STL bounds: acetabular shells have
# their opening at z = 0 and the pole at z = -R; tibial trays have their top at z = +3 with the keel below z = 0.
POLE = ("the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on "
        "the dense wall, the apical hole and the edges of the nearest screw holes")
TRAY = ("the whole tray at full size with the root {} mm of its keel and pegs (cut flat there): the plate, its "
        "porous underside and the junction where the keel meets the plate")
SECTIONS = {
    "stryker-trident-ii-tritanium-acetabular-shell": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-27.33, z1=-11.93), 1.0, POLE),
    ],
    "zimmer-biomet-g7-osseoti-acetabular-shell": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-27.33, z1=-11.93), 1.0, POLE),
    ],
    "exactech-novation-crown-cup-integrip": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-27.33, z1=-11.93), 1.0, POLE),
    ],
    "limacorporate-delta-tt-acetabular-cup": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-29.32, z1=-13.92), 1.0, POLE),
    ],
    "medacta-mpact-3d-metal-acetabular-shell": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-29.5, z1=-14.1), 1.0, POLE),
    ],
    "smith-nephew-redapt-conceloc-porous-acetabular-shell-and-augments": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-28.34, z1=-12.94), 1.0, POLE),
    ],
    "implantcast-epore-xo-acetabular-cup": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-28.34, z1=-12.94), 1.0, POLE),
    ],
    "adler-ortho-fixa-ti-por-acetabular-cup": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-26.33, z1=-10.93), 1.0, POLE),
    ],
    "ak-medical-3d-act-acetabular-cup": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-29.34, z1=-13.94), 1.0, POLE),
    ],
    "am-tantalum-hip-joint-prosthesis-dalian-2024": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-25.32, z1=-9.92), 1.0, POLE),
    ],
    "stryker-triathlon-tritanium-tibial-baseplate": [
        ("tray-and-keel-root-11mm", "box", dict(x0=-37.5, x1=37.5, y0=-23.2, y1=23.6, z0=-7.9, z1=3.1), 1.0,
         TRAY.format(7.9) + "; the 48.5 mm depth is trimmed to 46.8 mm"),
    ],
    "zimmer-biomet-persona-osseoti-keel-tibia": [
        ("tray-and-keel-root-11mm", "box", dict(x0=-36.5, x1=36.5, y0=-23.2, y1=23.6, z0=-7.9, z1=3.1), 1.0,
         TRAY.format(7.9)),
    ],
    "smith-nephew-legion-conceloc-porous-tibia-baseplate-and-patella": [
        ("tray-and-keel-root-11mm", "box", dict(x0=-36.5, x1=36.5, y0=-23.2, y1=23.6, z0=-7.9, z1=3.1), 1.0,
         TRAY.format(7.9)),
    ],
    "depuy-synthes-attune-cementless-tibial-base-affixium-3dp": [
        ("tray-and-keel-root-11mm", "box", dict(x0=-35.5, x1=35.5, y0=-23.0, y1=23.5, z0=-7.9, z1=3.1), 1.0,
         TRAY.format(7.9)),
    ],
    "stryker-triathlon-tritanium-cone-augments": [
        ("half-ring-11mm", "box", dict(x0=-38.5, x1=38.5, y0=0.0, y1=33.5, z0=-0.1, z1=10.8), 1.0,
         "half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces"),
    ],
    "zimmer-biomet-oss-osseoti-sleeves-and-augments": [
        ("ring-slice-11mm", "box", dict(x0=-19.5, x1=19.5, y0=-16.5, y1=16.5, z0=-0.1, z1=10.8), 1.0,
         "the sleeve's bottom 10.9 mm ring at full size: the porous outer wall and the stem bore"),
    ],
    "stryker-triathlon-tritanium-metal-backed-patella": [
        ("back-and-pegs", "box", dict(x0=-19.99, x1=20.0, y0=-18.0, y1=18.0, z0=-7.09, z1=3.11), 1.0,
         "the three pegs and the 3 mm metal back at full size, without the molded polyethylene dome: the part "
         "that is printed"),
    ],
    "additive-orthopaedics-patient-specific-talus-spacer": [
        ("lower-slab-11mm", "box", dict(x0=-25.06, x1=25.91, y0=-19.47, y1=19.42, z0=-14.77, z1=-3.87), 1.0,
         'a 10.9 mm slab of the talus body at full size, printed flat: the curved underside that faces the calcaneus'),
    ],
    "restor3d-total-talus-replacement": [
        ("lower-slab-11mm", "box", dict(x0=-27.03, x1=27.95, y0=-19.47, y1=19.42, z0=-14.28, z1=-3.38), 1.0,
         'a 10.9 mm slab of the talus body at full size, printed flat: the curved underside that faces the calcaneus'),
    ],
    "anatomics-csiro-titanium-calcaneus-2014": [
        ("lower-slab-11mm", "box", dict(x0=-0.5, x1=80.5, y0=-17.14, y1=25.74, z0=-22.84, z1=-11.94), 1.0,
         'the bottom 10.9 mm of the calcaneus at full size, printed flat (heel to front)'),
    ],
    "4web-medical-ankle-truss-system": [
        ("lower-truss-layer-11mm", "box", dict(x0=-21.4, x1=21.4, y0=-21.4, y1=21.4, z0=-13.0, z1=-2.1), 1.0,
         'the bottom 10.9 mm of the truss cage at full size: struts and nodes cut open at the top face'),
    ],
    "additive-orthopaedics-patient-specific-3d-printed-bone-segments": [
        ("ring-slice-11mm", "box", dict(x0=-11.0, x1=11.0, y0=-11.0, y1=11.0, z0=-0.1, z1=10.8), 1.0,
         'a 10.9 mm long ring of the shaft segment at full size, with its intramedullary bore'),
    ],
    "restor3d-kinos-axiom-total-ankle-tibial-implant": [
        ("tray-and-stem-root-11mm", "box", dict(x0=-14.5, x1=14.5, y0=-19.5, y1=19.5, z0=-0.1, z1=10.8), 1.0,
         'the tibial tray with the root of its stem at full size'),
    ],
    "paragon-28-apex-3d-total-ankle": [
        ("tray-and-pegs-11mm", "box", dict(x0=-18.94, x1=18.94, y0=-17.0, y1=17.0, z0=-0.1, z1=10.8), 1.0,
         'the tibial tray with the roots of its pegs at full size'),
    ],
    "renovis-kyocera-tesera-cages": [
        ("lower-half-11mm", "box", dict(x0=-25.5, x1=25.5, y0=-9.5, y1=9.5, z0=-10.1, z1=0.8), 1.0,
         'the lower half of the cage at full size: the porous endplate, teeth and graft window'),
    ],
    "spinal-elements-ventana-a": [
        ("lower-half-11mm", "box", dict(x0=-19.0, x1=19.0, y0=-15.0, y1=15.0, z0=-8.1, z1=2.8), 1.0,
         'the lower 10.9 mm of the cage at full size: the endplate, teeth and graft window'),
    ],
    "4web-lateral-posterior-cervical-truss-systems": [
        ("lower-11mm", "box", dict(x0=-20.5, x1=20.5, y0=-9.5, y1=9.5, z0=-6.2, z1=4.7), 1.0,
         'the lower 10.9 mm of the truss cage at full size'),
    ],
    "kls-martin-ips-implants-mandibular-reconstruction": [
        ("whole-part", "whole", {}, 1.0, 'the whole plate at full size, flat: 2.5 mm bar, screw holes and the curved outline'),
    ],
    "materialise-trumatch-cmf-titanium-3d-printed-implant": [
        ("whole-part", "whole", {}, 1.0, 'the whole plate at full size'),
    ],
    "meticuly-patient-specific-titanium-mesh-implants": [
        ("whole-part", "whole", {}, 1.0, 'the whole curved mesh at full size: its thin bars and open cells'),
    ],
    "si-bone-ifuse-3d": [
        ("whole-part", "whole", {}, 1.0, 'the whole implant at full size, lying on a flat face: the triangular rod, its porous skin and cannulation'),
    ],
    "stryker-tritanium-pl-cage": [
        ("whole-part", "whole", {}, 1.0, 'the whole cage at full size, lying on its side: windows, teeth and the inserter thread boss'),
    ],
    "k2m-cascadia-tl-3d-interbody": [
        ("whole-part", "whole", {}, 1.0, "the whole cage at full size: banana outline, graft windows and teeth"),
    ],
    "4web-anterior-spine-truss-system-asts": [
        ("whole-part", "whole", {}, 1.0, "the whole truss cage at full size: open struts between two endplate rims"),
    ],
    "depuy-synthes-3d-additive-triflange-acetabular-cup": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-33.5, z1=-18.1), 1.0, POLE),
    ],
    "onkos-surgical-my3d-personalized-pelvic-reconstruction": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-27.5, z1=-12.1), 1.0, POLE),
    ],
    "materialise-amace-acetabular-implant": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-26.5, z1=-11.1), 1.0, POLE),
    ],
    "limacorporate-delta-revision-tt-cup-cage": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-27.33, z1=-11.93), 1.0, POLE),
    ],
    "limacorporate-promade-custom-acetabular-pelvic-implant": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-31.03, z1=-15.63), 1.0, POLE),
    ],
    "corin-trinity-plus-acetabular-shell": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-24.31, z1=-8.91), 1.0, POLE),
    ],
    "corin-trinity-evo-acetabular-shell": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-27.33, z1=-11.93), 1.0, POLE),
    ],
    "restor3d-velora-acetabular-system": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-27.33, z1=-11.93), 1.0, POLE),
    ],
    "fan-2015-ebm-titanium-limb-salvage-prostheses": [
        ("pole-cap-36mm", "cyl", dict(r=17.85, z0=-26.5, z1=-11.1), 1.0, POLE),
    ],
    "medacta-gmk-3d-metal-tibial-tray": [
        ("tray-and-keel-root-11mm", "box", dict(x0=-35.5, x1=35.5, y0=-22.6, y1=23.0, z0=-7.9, z1=3.1), 1.0, TRAY.format(7.9)),
    ],
    "exactech-truliant-porous-tibial-tray": [
        ("tray-and-keel-root-11mm", "box", dict(x0=-36.0, x1=36.0, y0=-23.1, y1=23.5, z0=-7.9, z1=3.1), 1.0, TRAY.format(7.9)),
    ],
    "microport-biofoam-additive-manufacturing-tibial-base-and-acetabular-shell": [
        ("tray-and-keel-root-11mm", "box", dict(x0=-35.5, x1=35.5, y0=-22.6, y1=23.0, z0=-7.9, z1=3.1), 1.0, TRAY.format(7.9)),
    ],
    "restor3d-itotal-identity-cr-3dp-porous-knee": [
        ("tray-and-keel-root-11mm", "box", dict(x0=-35.5, x1=35.5, y0=-22.7, y1=23.5, z0=-7.9, z1=3.1), 1.0, TRAY.format(7.9)),
    ],
    "medacta-3dmetal-tibial-and-femoral-cones": [
        ("half-ring-11mm", "box", dict(x0=-34.5, x1=34.5, y0=0.0, y1=29.5, z0=-0.1, z1=10.8), 1.0,
         "half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces"),
    ],
    "limacorporate-amf-revision-tt-cones": [
        ("half-ring-11mm", "box", dict(x0=-35.5, x1=35.5, y0=0.0, y1=30.5, z0=-0.1, z1=10.8), 1.0,
         "half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces"),
    ],
    "link-trabeculink-tibial-and-femoral-cones": [
        ("half-ring-11mm", "box", dict(x0=-36.5, x1=36.5, y0=0.0, y1=31.5, z0=-0.1, z1=10.8), 1.0,
         "half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces"),
    ],
    "exactech-optetrak-logic-metaphyseal-cones": [
        ("half-ring-11mm", "box", dict(x0=-35.5, x1=35.5, y0=0.0, y1=30.5, z0=-0.1, z1=10.8), 1.0,
         "half of the cone's bottom 10.9 mm at full size: the porous wall on its dense inner skin, cut flat on both faces"),
    ],
    "zimmer-biomet-vanguard-360-osseoti-tibial-sleeve-augment": [
        ("ring-slice-11mm", "box", dict(x0=-19.5, x1=19.5, y0=-16.5, y1=16.5, z0=-0.1, z1=10.8), 1.0,
         "the sleeve's bottom 10.9 mm ring at full size: the porous outer wall and the stem bore"),
    ],
    "k2m-cascadia-lateral-3d-interbody": [
        ("half-length", "box", dict(x0=-0.1, x1=27.6, y0=-11.5, y1=11.5, z0=-7.5, z1=7.5), 1.0,
         'half of the lateral cage at full size and full height: both toothed endplates, the graft window and the lattice walls'),
    ],
    "depuy-synthes-conduit-interbody-cages": [
        ("lower-11mm", "box", dict(x0=-23.0, x1=23.0, y0=-11.5, y1=11.5, z0=-8.1, z1=2.8), 1.0,
         'the lower 10.9 mm of the cage at full size: the porous endplate, teeth and graft window'),
    ],
    "globus-hedron-a-ia-alif-spacers": [
        ("lower-11mm", "box", dict(x0=-17.98, x1=17.98, y0=-12.5, y1=12.5, z0=-6.6, z1=4.3), 1.0,
         'the lower 10.9 mm of the cage at full size: the porous endplate, teeth and graft window'),
    ],
    "nexxt-spine-matrixx": [
        ("lower-11mm", "box", dict(x0=-30.5, x1=30.5, y0=-11.5, y1=11.5, z0=-6.1, z1=4.8), 1.0,
         'the lower 10.9 mm of the cage at full size: the lattice endplate and graft window'),
    ],
    "si-bone-ifuse-bedrock-granite": [
        ("end-15mm", "box", dict(x0=-6.0, x1=6.0, y0=-6.0, y1=6.0, z0=-0.1, z1=14.8), 1.0,
         'the first 14.9 mm of the implant from its z = 0 end at full size, standing on end: the thread or porous sleeve section'),
    ],
    "peking-university-third-hospital-3d-printed-c2-vertebral-body": [
        ("lower-15mm", "box", dict(x0=-11.5, x1=11.5, y0=-9.0, y1=9.0, z0=-0.1, z1=14.8), 1.0,
         'the lower 14.9 mm of the vertebral body at full size: its endplate and central channel'),
    ],
    "choicespine-hawkeye-vbr-titanium": [
        ("end-slice-15mm", "box", dict(x0=-8.5, x1=8.5, y0=-7.5, y1=7.5, z0=-28.1, z1=-13.2), 1.0,
         'a 14.9 mm end slice of the vertebral body replacement at full size: the serrated end face and one row of windows'),
    ],
    "limacorporate-smr-tt-metal-back-glenoid": [
        ("plate-and-peg-root-11mm", "box", dict(x0=-20.5, x1=20.5, y0=-20.5, y1=20.5, z0=-6.9, z1=4.1), 1.0,
         'the whole baseplate at full size with the root 6.9 mm of its central peg'),
    ],
    "limacorporate-enovis-promade-custom-glenoid-baseplate": [
        ("plate-and-augment-14mm", "box", dict(x0=-14.5, x1=14.5, y0=-14.5, y1=14.5, z0=-7.0, z1=7.0), 1.0,
         'the plate and its patient-specific augment at full size, with the peg and boss cut off'),
    ],
    "limacorporate-artt-augments-and-buttresses": [
        ("mid-slab-11mm", "box", dict(x0=12.0, x1=44.5, y0=-29.5, y1=29.5, z0=-5.45, z1=5.45), 1.0,
         'an 11 mm slab through the middle of the augment at full size: the crescent and both screw holes'),
    ],
    "restor3d-tidal-fusion-cage-ttc": [
        ("mid-slab-11mm", "box", dict(x0=-20.5, x1=20.5, y0=-20.5, y1=20.5, z0=-5.45, z1=5.45), 1.0,
         'an 11 mm mid-height slab of the fusion cage at full size: the nail bore, windows and webs'),
    ],
    "bioarchitects-patient-specific-cranial-craniofacial-plate": [
        ("middle-strip-47mm", "box", dict(x0=-23.5, x1=23.5, y0=-30.5, y1=30.5, z0=-12.5, z1=0.5), 1.0,
         'a 47 mm strip across the middle of the curved cranial plate at full size (9 mm of dome rise)'),
    ],
    "chest-wall-dynamic-titanium-copy-prosthesis-aragon": [
        ("plate-middle-108mm", "box", dict(x0=-0.5, x1=46.5, y0=-54.0, y1=54.0, z0=-5.9, z1=5.05), 1.0,
         'the middle 108 mm of the sternal hemiplate at full size, with the roots of the rib arms cut flat'),
    ],
    "anatomics-csiro-titanium-sternum-and-rib-cage-2015": [
        ("plate-middle-108mm", "box", dict(x0=-23.5, x1=23.5, y0=-54.0, y1=54.0, z0=-8.95, z1=2.05), 1.0,
         'the middle 108 mm of the sternal body at full size, with the roots of the rib rods cut flat'),
    ],
    "layerwise-xilloc-total-mandible-2012": [
        ("chin-slab-11mm", "box", dict(x0=-54.0, x1=54.0, y0=-78.0, y1=-31.0, z0=-0.1, z1=10.9), 1.0,
         "the chin and front of the jaw at full size, the lower 10.9 mm of the body, flat on its lower border"),
    ],
    "carlsmed-aprevo-personalized-interbody": [
        ("lower-slab-11mm", "box", dict(x0=-18.5, x1=18.5, y0=-14.0, y1=14.0, z0=-6.1, z1=4.9), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "corelink-foundation-3d-f3d-interbody": [
        ("lower-slab-11mm", "box", dict(x0=-18.0, x1=18.0, y0=-14.0, y1=14.0, z0=-6.1, z1=4.9), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "corelink-f3d-corpectomy": [
        ("end-15mm", "box", dict(x0=-8.5, x1=8.5, y0=-7.0, y1=7.0, z0=-23.1, z1=-8.1), 1.0,
         'the lower 14.9 mm of the corpectomy cage at full size: its end teeth, open core and side windows'),
    ],
    "degen-medical-solar-and-psi": [
        ("lower-slab-11mm", "box", dict(x0=-17.5, x1=17.5, y0=-13.5, y1=13.5, z0=-8.1, z1=2.9), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "innovasis-txti-axti-titanium-ibf": [
        ("lower-slab-11mm", "box", dict(x0=-18.5, x1=18.5, y0=-14.0, y1=14.0, z0=-6.1, z1=4.9), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "mirus-3d-printed-interbody-family": [
        ("lower-slab-11mm", "box", dict(x0=-20.5, x1=20.5, y0=-15.5, y1=15.5, z0=-7.1, z1=3.9), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "pro-surgical-proam": [
        ("lower-slab-11mm", "box", dict(x0=-19.5, x1=19.5, y0=-14.0, y1=14.0, z0=-6.1, z1=4.9), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "choicespine-triton-si-joint-fixation": [
        ("tip-end-15mm", "box", dict(x0=-6.5, x1=6.5, y0=-6.5, y1=6.5, z0=-0.1, z1=14.9), 1.0,
         'the leading 14.9 mm of the screw at full size, printed standing on its cut face: the tapered tip, the ring teeth and the cannula'),
    ],
    "nexxt-spine-trelloss": [
        ("lower-slab-11mm", "box", dict(x0=-23.0, x1=23.0, y0=-11.5, y1=11.5, z0=-7.1, z1=3.9), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "cutting-edge-spine-t-fix-3dsi": [
        ("tip-end-15mm", "box", dict(x0=-6.25, x1=6.25, y0=-6.25, y1=6.25, z0=-0.1, z1=14.9), 1.0,
         'the leading 14.9 mm of the screw at full size, printed standing on its cut face: the tapered tip, the ring teeth and the cannula'),
    ],
    "acuity-surgical-align-family": [
        ("lower-slab-11mm", "box", dict(x0=-20.5, x1=20.5, y0=-11.5, y1=11.5, z0=-6.6, z1=4.4), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "xenix-medical-si-fixation-and-solace": [
        ("tip-end-15mm", "box", dict(x0=-6.5, x1=6.5, y0=-6.5, y1=6.5, z0=-0.1, z1=14.9), 1.0,
         'the leading 14.9 mm of the screw at full size, printed standing on its cut face: the tapered tip, the ring teeth and the cannula'),
    ],
    "medtronic-titan-endoskeleton-am": [
        ("lower-slab-11mm", "box", dict(x0=-28.0, x1=28.0, y0=-13.5, y1=13.5, z0=-6.1, z1=4.9), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "paradigm-spine-fortilink-tiplus": [
        ("lower-slab-11mm", "box", dict(x0=-18.5, x1=18.5, y0=-14.0, y1=14.0, z0=-10.6, z1=0.4), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "promethean-dynamis-si": [
        ("tip-end-15mm", "box", dict(x0=-6.75, x1=6.75, y0=-6.75, y1=6.75, z0=-0.1, z1=14.9), 1.0,
         'the leading 14.9 mm of the screw at full size, printed standing on its cut face: the tapered tip, the ring teeth and the cannula'),
    ],
    "renovis-kyocera-s-series-cages": [
        ("lower-slab-11mm", "box", dict(x0=-18.5, x1=18.5, y0=-14.0, y1=14.0, z0=-6.1, z1=4.9), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "shanghai-iatrical-interbody-lumbar": [
        ("lower-slab-11mm", "box", dict(x0=-18.5, x1=18.5, y0=-14.0, y1=14.0, z0=-6.1, z1=4.9), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "shanghai-sanyou-am-lumbar-cages": [
        ("lower-slab-11mm", "box", dict(x0=-18.5, x1=18.5, y0=-14.0, y1=14.0, z0=-6.1, z1=4.9), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "nuvasive-modulus-interbody-family": [
        ("lower-slab-11mm", "box", dict(x0=-17.5, x1=17.5, y0=-14.5, y1=14.5, z0=-6.57, z1=4.43), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
    "restor3d-tidal-lumbar-interbody-fusion-system": [
        ("lower-slab-11mm", "box", dict(x0=-18.0, x1=18.0, y0=-14.5, y1=14.5, z0=-7.59, z1=3.41), 1.0,
         'the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls'),
    ],
}


def cut_piece(slug, name, kind, p, scale):
    shape = cq.importers.importStep(str(HERE / slug / f"{slug}.step"))
    if kind == "box":
        tool = cq.Workplane("XY").box(p["x1"] - p["x0"], p["y1"] - p["y0"], p["z1"] - p["z0"], centered=False) \
            .translate((p["x0"], p["y0"], p["z0"]))
        shape = shape.intersect(tool)
    elif kind == "cyl":
        tool = cq.Workplane("XY").workplane(offset=p["z0"]).circle(p["r"]).extrude(p["z1"] - p["z0"])
        shape = shape.intersect(tool)
    solid = shape.val()
    if abs(scale - 1.0) > 1e-9:
        solid = solid.scale(scale)
    return cq.Workplane("XY").add(solid)


def main(slugs):
    import trimesh
    import yaml
    for slug in slugs:
        meta = yaml.safe_load((HERE / slug / "part.yaml").read_text())
        import re
        ff = " ".join(meta.get("ft1", {}).get("fine_features", []))
        mw = re.search(r"smallest wall ([0-9.]+) mm full size", ff)
        mh = re.search(r"smallest channel/hole ([0-9.]+) mm full size", ff)
        mw, mh = (float(mw.group(1)) if mw else None), (float(mh.group(1)) if mh else None)
        out = HERE / slug / "print"
        out.mkdir(exist_ok=True)
        for name, kind, p, scale, what in SECTIONS[slug]:
            piece = cut_piece(slug, name, kind, p, scale)
            step, stl, png = out / f"{name}.step", out / f"{name}.stl", out / f"{name}.png"
            cq.exporters.export(piece, str(step))
            bb = piece.val().BoundingBox()
            tol = max(0.01, max(bb.xlen, bb.ylen, bb.zlen) / 4000)
            cq.exporters.export(piece, str(stl), tolerance=tol, angularTolerance=0.15)
            m = trimesh.load(stl, force="mesh")
            if not m.is_watertight:  # fillets meeting at a point can leave zero-area triangles; drop them
                m.merge_vertices()
                m.update_faces(m.nondegenerate_faces(height=1e-9))
                m.remove_unreferenced_vertices()
                m.merge_vertices()
                if m.is_watertight:
                    m.export(stl)
            fit = ft1_fit(m.vertices, mw * scale if mw else None, mh * scale if mh else None)
            img, _ = _vtk_render(stl, (1.0, -1.2, 0.9), size=(520, 420))
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(figsize=(5.2, 4.4), dpi=100)
            ax.imshow(img)
            ax.set_axis_off()
            ext = (m.bounds[1] - m.bounds[0]).round(1).tolist()
            ax.set_title(f"{slug}\n{name}: {ext[0]} x {ext[1]} x {ext[2]} mm; {fit['verdict'][:60]}", fontsize=7)
            fig.tight_layout()
            fig.savefig(png, facecolor="white")
            plt.close(fig)
            rec = {"slug": slug, "piece": name, "scale": scale, "tests": what, "extent_mm": ext,
                   "volume_mm3": round(float(piece.val().Volume()), 1), "watertight": bool(m.is_watertight),
                   "ft1_verdict": fit["verdict"], "ft1_best_bed": fit["best_bed"],
                   "fits_full_size_on": fit["fits_full_size_on"], "fine_features": fit["fine_features"],
                   "cut": {"kind": kind, **p}}
            (out / f"{name}.json").write_text(json.dumps(rec, indent=1))
            print(slug, name, ext, "watertight" if m.is_watertight else "NOT watertight", "|", fit["verdict"])


if __name__ == "__main__":
    main(sys.argv[1:] or list(SECTIONS))
