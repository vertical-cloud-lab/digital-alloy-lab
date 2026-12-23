"""Narration and caption text for the six cross-field parts (caption text; ``SAY`` rewrites it for the TTS voice).

Every number here is from the part's catalog record (the field threads' ``part.yaml`` files), this thread's vane
rebuild (``../vane/``), or the notes in thread 3's test matrix (``qualification/cross-field/test_matrix.csv`` on
issue 638's branch; ``../test_order.csv`` names the commit). The test lines follow that matrix's order and are keyed
by its row ids. See ``../README.md`` for links.
"""
import re

INTRO = ("Six metal printed parts from outside aerospace: a hydrogen burner injector and a cooled turbine vane from "
         "gas turbines, a spinal fusion cage and a jaw reconstruction plate from surgery, and a fuel-assembly debris "
         "filter and an irradiation capsule from nuclear reactors. For each one: where it sits, and the tests it "
         "goes through, in thread 3's order. Everything around the parts is rebuilt from public sources and graded "
         "A to D. The anatomy is a reference body, not a patient. These are draft renders.")
OUTRO = ("Test order: thread 3's test matrix for issue 569. Every image is credited in the repository. The "
         "assemblies are reconstructions, not the makers' CAD, and the anatomy is the BodyParts3D reference body, "
         "not a patient.")

PARTS = {
    "e1_burner": dict(
        assembly=("Part one is the University of Stuttgart's micro-tube injector for hydrogen: one printed piece of "
                  "IN718, 87 millimeters long, with 19 micro-tubes and 342 holes of 250 micrometers. Here it is the "
                  "center injector of a hydrogen burner face, in one can of a 501F-class combustor, upstream of the "
                  "first turbine vanes."),
        exploded=("Around it: the head-end cover and fuel inlets, the fuel plenum and lances, a burner face of 61 "
                  "nozzles with a porous pilot ring, the liner, the flow sleeve, the igniter, and the transition "
                  "duct to the turbine. The injector is grade B, from the Stuttgart paper. The burner layout and the "
                  "can are grade D: plausible, not any one engine. The two vanes the duct feeds are part two's "
                  "grade C rebuild."),
        tests={
            "E1-T02": ("First, CT and dimensional inspection of every injector: all 342 holes and 19 bores open and "
                       "to size, and no trapped powder."),
            "E1-T03": "Proof and a helium leak test of the fuel circuit.",
            "E1-T04": "Flow calibration of each circuit: its effective area and the hole-to-hole uniformity.",
            "E1-T09": "One injector is cut up for metallography of the holes, the tube walls and the joints.",
            "E1-T05": ("Then an atmospheric combustion rig: flashback margin from natural gas to pure hydrogen, lean "
                       "blowout, emissions, dynamics and tip temperature. Stuttgart ran this injector on 80 percent "
                       "hydrogen and 20 percent methane, at an equivalence ratio of 0.55."),
            "E1-T06": "A high-pressure single-burner rig, at engine pressure and preheat, on hydrogen blends to 100 percent.",
            "E1-T07": "After the rigs: CT, dimensions and metallography of the hot tip, for oxidation, cracks and hole erosion.",
            "E1-T08": ("Then an engine test: printed burners in the maker's test engine or a site engine, on hydrogen "
                       "blends. The run is the engine maker's; this plan covers only the part's instruments and data."),
            "E1-T10": ("And field validation: a lead set in a customer engine, borescoped at intervals and inspected "
                       "on removal after about 8,000 equivalent hours. Siemens Energy's printed SGT-700 burner ran "
                       "more than 8,000 hours at Philippsthal from 2017."),
        },
        evidence=("The Stuttgart paper is openly licensed, but its publisher's site refused our download, so it is "
                  "linked, not shown. Shown instead: NASA's 1998 multipoint injector array and laminated injector, "
                  "the same many-small-jets idea before printing, and the catalog reconstruction."),
    ),
    "e2_vane": dict(
        assembly=("Part two is the first-stage turbine vane of a 501F-class gas turbine, the part PSM's GTOP7 "
                  "upgrade prints in its own nickel superalloy. Thirty-two of them turn the hot gas leaving the "
                  "combustor onto the first row of blades. This thread rebuilt it to grade C."),
        exploded=("The rebuild takes the flow path and the count from EPRI's public report on the 501FC's first "
                  "stage: a 166 millimeter span, and a 247 millimeter chord digitized from its mean section. Around "
                  "the vane: the other 31, the exits of the 16 transition ducts, the inner casing and vane carrier, "
                  "the first blades and disc, the ring segments and the turbine casing, all grade D."),
        tests={
            "E2-T02": "CT and dimensional inspection: cooling channels open, wall thickness, no trapped powder.",
            "E2-T03": ("A water flow test of the cooling circuit, and hot-air thermography of the channels, as "
                       "Siemens Energy did for its printed vane."),
            "E2-T04": "One vane is cut up: the channel walls, the grain structure, any defects.",
            "E2-T05": "The test vanes are coated, bond coat and thermal barrier, and the coating inspected.",
            "E2-T06": ("Then the maker's full-load engine test, read by thermocouples and thermo-crystals on the "
                       "printed vanes."),
            "E2-T07": ("And field validation: a lead row-1 set in a customer engine, borescoped at intervals. PSM's "
                       "printed vanes passed 25,000 hours on two SGT6-5000F units, against a planned life of about "
                       "32,000."),
        },
        evidence=("EPRI's report is a free download but copyrighted, so it is linked. Shown: an internally cooled "
                  "nozzle guide vane from a V2500 aero engine, then the grade C rebuild beside the earlier grade D "
                  "envelope, which had less than half its chord."),
    ),
    "i1_cage": dict(
        assembly=("Part three is Stryker's Tritanium PL cage: printed Ti-6Al-4V, 9 by 28 millimeters and 10 tall, "
                  "with 6 degrees of lordosis and a porous lattice for bone to grow into. Two of them go in from "
                  "behind, between the L4 and L5 vertebrae, in a lumbar fusion."),
        exploded=("The anatomy is BodyParts3D, a reference adult body shared under CC BY, not a patient: L3 to L5, "
                  "their discs and the sacrum. The L4-L5 disc is taken out, and four pedicle screws and two rods "
                  "hold the level, grade D. The cage is grade B, from FDA records."),
        tests={
            "I1-T02": "CT and dimensional inspection of the test cages: residual powder, strut size, lattice defects.",
            "I1-T03": ("Then ASTM F2077, on the worst-case construct: static axial compression first. The FDA asks "
                       "for at least six per static test."),
            "I1-T04": "Static compression-shear, on a 45 degree fixture.",
            "I1-T05": "Static torsion.",
            "I1-T06": ("Then the same three loads in fatigue, to five million cycles: axial compression first, with "
                       "at least two constructs at the runout load."),
            "I1-T07": "Dynamic compression-shear.",
            "I1-T08": "Dynamic torsion. The fluid from all three fatigue series is kept for the wear debris check.",
            "I1-T09": "Subsidence: how far the cage sinks into polyurethane foam blocks, ASTM F2267.",
            "I1-T10": "Expulsion: the force that pushes the cage back out from between the blocks.",
            "I1-T11": "Impaction: the cage driven in with its inserter, then checked for lattice damage and loose particles.",
            "I1-T12": "And the wear debris from the three fatigue series: particle count, size and shape.",
        },
        evidence=("Stryker's photos are copyrighted, so they are linked, with the FDA's 510(k) summary that gives "
                  "the cage's sizes and its testing. Shown: the catalog reconstruction and its lattice."),
    ),
    "i3_plate": dict(
        assembly=("Part four is a KLS Martin patient-specific jaw plate: Ti-6Al-4V, about 100 millimeters long, "
                  "8 wide and 2.5 thick, printed for one patient by laser powder bed fusion; the machined version is "
                  "commercially pure titanium. It bridges a gap cut out of the mandible's angle, which two segments of "
                  "the patient's fibula fill."),
        exploded=("The anatomy is BodyParts3D, a reference body, not a patient. A real plate is designed on the "
                  "patient's CT and follows the bone exactly; here the catalog's plate, grade B from the FDA "
                  "summary, is fitted to the reference jaw. The fibula segments and the 2 millimeter screws are "
                  "grade D."),
        tests={
            "I3-T02": "Dimensional inspection of the test plates against their CAD: the envelope first, then a whole-plate 3D scan.",
            "I3-T03": ("Static four-point bending of the worst-case plate, ASTM F382, beside the machined predicate: "
                       "six of each."),
            "I3-T04": ("Bending fatigue, the same way. In the FDA summary, the printed plates were equivalent to or "
                       "better than the machined predicate."),
            "I3-T08": ("Then, for every patient, a lot of one: the design checked against the validated envelope, "
                       "the surgeon's sign-off, a build with witness coupons, a 3D scan against the plan, cleaning, "
                       "marking and release."),
        },
        evidence=("KLS Martin's photos are copyrighted and linked, with the FDA's 510(k) summary. No patient images "
                  "are used. Shown: the catalog reconstruction."),
    ),
    "n1_nozzle": dict(
        assembly=("Part five is Westinghouse's printed debris-filtering bottom nozzle, the AMBN: Alloy 718, 214 "
                  "millimeters square, with fine printed filter layers that catch debris before it reaches the fuel "
                  "rods. It sits at the foot of a 17 by 17 PWR fuel assembly, on the lower core plate."),
        exploded=("Around it: the core plate with its flow holes and pins, 24 guide thimbles and their screws, 264 "
                  "fuel rods, the bottom and first mixing grids, and the neighboring assemblies, ghosted. The lattice "
                  "is grade B, from public benchmark sizes. The nozzle is grade C, scaled from public figures."),
        tests={
            "N1-T02": "CT and dimensional inspection of each nozzle: strut diameters within about 10 percent, and the mesh openings.",
            "N1-T03": "Dye penetrant and visual inspection, and the microstructure of a witness section at 50 times.",
            "N1-T04": "Mechanical tests: axial load for handling and holddown, lateral bending, and the thimble-screw joint.",
            "N1-T05": ("Pressure drop in a hydraulic flow loop, at PWR Reynolds numbers. The AMBN traps particles up "
                       "to 13 times smaller at the same pressure drop as the standard nozzle."),
            "N1-T06": ("Debris capture with standard debris sets. In Westinghouse's tests, debris resistance rose "
                       "from 65 to 96 percent."),
            "N1-T07": ("Full-assembly flow endurance: vibration and fretting wear of the rods at the nozzle. Debris "
                       "fretting caused about a third of identified PWR fuel failures from 2011 to 2015."),
            "N1-T08": ("The GSI-191 in-vessel test: head loss from fibrous and particulate debris at the core inlet, "
                       "coordinated with the NRC. A finer filter has to show that it still meets the debris-load limit "
                       "that 46 owners-group tests set for Westinghouse fuel."),
            "N1-T10": "Then lead use assemblies go into a reactor: eight AMBNs at two US utilities from spring 2024.",
            "N1-T11": "And poolside inspection at refueling outages: four were examined in fall 2025 and reinserted.",
        },
        evidence=("Westinghouse's photos of the AMBN are copyrighted and linked. Shown: two drawings from its public "
                  "patent on printed debris filters, the assembly on the core plate and the filter's fine struts, "
                  "and the catalog reconstruction."),
    ),
    "n2_capsule": dict(
        assembly=("Part six is Oak Ridge's printed 316H rabbit capsule: 64 millimeters long and 11 across, with a "
                  "0.55 millimeter wall and two printed end caps. It carries test specimens through the hydraulic "
                  "tube into the flux trap at the center of the High Flux Isotope Reactor."),
        exploded=("Around it: the specimen holder and bend bars inside, eight more rabbits in the stack, the "
                  "hydraulic tube, the target basket, the inner and outer fuel elements, the control cylinder and "
                  "the beryllium reflector, cut away toward the camera. The capsule is grade B, from ORNL's public "
                  "report. The reactor is grade D, its sizes approximate."),
        tests={
            "N2-T02": "Dimensions of every component: the bore 9.520 millimeters, counterbores 10.00, cap diameter 9.95.",
            "N2-T03": ("CT of housings and caps: wall thickness, and porosity in the rupture wall. ORNL's scans found "
                       "pores in some burst walls."),
            "N2-T04": ("Out-of-pile burst tests of sample capsules, with water. ORNL's capsules burst at 5,270 psi "
                       "with monolithic caps and 4,764 psi with welded ones, below the capsule's yield pressure of about "
                       "6,250 to 6,500 psi."),
            "N2-T05": "A hydrostatic test of each welded capsule for insertion. ORNL took its 316H capsules to 6,000 psi.",
            "N2-T06": ("A helium leak test of each sealed capsule. In ORNL's 2026 round robin, 3 of 8 welded capsules "
                       "failed it at first and were rebuilt, so the plan builds spares."),
            "N2-T09": ("Then a first irradiation: two capsules for one HFIR cycle, about 1 dpa. ORNL's two printed "
                       "capsules came out intact after about 1 and 2 dpa."),
            "N2-T10": ("And post-irradiation examination in a hot cell: visual, swelling, a leak check, then cut open "
                       "to retrieve the specimens."),
        },
        evidence=("Shown: ORNL's printed 316H capsule housing with an end cap; HFIR's core in plan, with the target "
                  "bundle in the flux trap at its center; one of its fuel elements, rings of curved plates; and the "
                  "catalog reconstruction. ORNL's qualification report, with the burst, CT and irradiation results, "
                  "is linked."),
    ),
}

# spoken forms for the TTS voice (captions keep the written form); whole tokens only, longest first
SAY = [
    ("Ti-6Al-4V", "titanium six four"), ("IN718", "I N seven eighteen"), ("Alloy 718", "alloy seven eighteen"),
    ("316H", "three sixteen H"), ("ABD-900AM", "A B D nine hundred A M"), ("GTOP7", "G top seven"),
    ("SGT6-5000F", "S G T six five thousand F"), ("SGT-700", "S G T seven hundred"),
    ("501F-class", "five oh one F class"), ("501FC's", "five oh one F C's"), ("V2500", "V twenty-five hundred"),
    ("ASTM F2077", "A S T M F twenty seventy-seven"), ("ASTM F2267", "A S T M F twenty-two sixty-seven"),
    ("ASTM F382", "A S T M F three eighty-two"), ("GSI-191", "G S I one ninety-one"), ("510(k)", "five ten K"),
    ("L4-L5", "L four L five"), ("L3", "L three"), ("L4", "L four"), ("L5", "L five"), ("BodyParts3D", "Body Parts 3 D"),
    ("CC BY", "C C BY"), ("KLS", "K L S"), ("AMBNs", "A M B Ns"), ("AMBN", "A M B N"), ("PWR", "P W R"),
    ("NRC", "N R C"), ("HFIR", "H F I R"), ("ORNL's", "O R N L's"), ("ORNL", "O R N L"), ("PSM's", "P S M's"),
    ("EPRI's", "E P R I's"), ("CT", "C T"), ("CAD", "cad"), ("FDA's", "F D A's"), ("FDA", "F D A"), ("psi", "P S I"),
    ("dpa", "D P A"), ("3D", "3 D"), ("9.520", "nine point five two zero"), ("10.00", "ten point zero zero"),
    ("9.95", "nine point nine five"), ("0.55", "zero point five five"), ("5,270", "fifty-two seventy"),
    ("4,764", "forty-seven sixty-four"), ("6,250", "sixty-two fifty"), ("6,500", "sixty-five hundred"),
    ("6,000", "six thousand"), ("8,000", "eight thousand"), ("25,000", "twenty-five thousand"),
    ("32,000", "thirty-two thousand"), ("row-1", "row one"),
]
_SAY_RE = re.compile("|".join(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])" for a, _ in sorted(SAY, key=lambda x: -len(x[0]))))
_SAY_MAP = dict(SAY)


def spoken(text):
    return _SAY_RE.sub(lambda m: _SAY_MAP[m.group(0)], text)
