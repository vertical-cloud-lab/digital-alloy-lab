"""Narration and caption text for the six parts (caption text; ``SAY`` rewrites it for the TTS voice).

Every number here is from the catalog entry's sources or thread 3's test matrix; see ../README.md for links. The test
lines for P1, P2 and P3 follow thread 3's final matrix (PR 590). P3's follow its head, ``0270678`` (the matrix last
changed at ``155a475``), which leaves P3's engine tests to the engine program; P1's and P2's were written from
``a92010e``, whose rows for them are the same. P4, P5 and P6 were cut from its draft (``0799ca6e``), whose order for
them is the same.
"""

INTRO = ("Six metal printed parts: where each one sits in its rocket, spacecraft, engine or aircraft, and the tests "
         "each one goes through. The parts come from the lab's reference-parts catalog. Everything around them is "
         "rebuilt from public dimensions and graded A to D. These are draft renders.")
OUTRO = ("Test order: thread 3's final test matrix for issue 568. Every image is credited in the repository, and "
         "the assemblies are reconstructions, not the makers' CAD.")

PARTS = {
    "p1_injector": dict(
        assembly=("Part one is NASA Marshall's printed injector: one piece of Inconel 625 with 32 shear-coaxial "
                  "elements, feeding liquid oxygen and gaseous hydrogen into a 2.25-inch chamber at 720 psia, "
                  "about 1,200 pounds of thrust. It sits at the head of the thrust chamber."),
        exploded=("Around it are the cooled chamber and nozzle, the coolant manifolds, the torch igniter, the oxygen "
                  "and hydrogen feeds and the thrust stand. The injector is grade C, scaled from NASA photos. The "
                  "rest is grade D, sized from the stated chamber diameter, pressure and thrust."),
        tests={
            "P1-T03": "First, CT and first-article inspection of the internal passages.",
            "P1-T05": "Then proof at 1.2 times operating pressure and a helium leak test, circuit by circuit, on each "
                      "unit.",
            "P1-T06": "Water cold flow sets each circuit's flow coefficient.",
            "P1-T07": ("Then hot fire: two units, to at least twice their service life in starts and seconds. NASA's "
                       "printed copy of this injector ran more than 7,000 seconds."),
            "P1-T08": "After firing, CT again, a flow re-check, and one fired unit is sectioned.",
            "P1-T04": "The pre-production article is cut up for metallography of the posts, manifolds and face.",
            "P1-T11": ("Last, a third unit is pressurized to one and a half times operating pressure, then taken to "
                       "failure, to show the margin above proof."),
        },
        evidence=("The evidence: NASA's photos of the injector as printed and polished, its CT section, a printed "
                  "injector being readied for hot fire at Marshall, and a Marshall hot fire of printed hardware."),
    ),
    "p2_tank": dict(
        assembly=("Part two is a titanium propellant tank, printed by Velo3D for the Space Dynamics Laboratory. Its "
                  "10.5-inch square body holds 699 cubic inches, with propellant vanes printed inside. It sits on "
                  "the propulsion deck of an ESPA-class microsatellite, bolted by its eight-bolt flange."),
        exploded=("The ESPA ring is grade B, from its stated 62-inch diameter, 24-inch height and 15-inch ports. The "
                  "bus, deck, feed system and thrusters are grade D: a plausible layout, not a specific spacecraft."),
        tests={
            "P2-T03": "SDL's campaign, in order. CT first: the wall thickness, the vanes, any voids, the internal volume.",
            "P2-T04": "Proof at one and a half times the 400 psi operating pressure: 600 psi.",
            "P2-T08": "Then a hold at twice operating pressure, 800 psi, with no deformation and no leak.",
            "P2-T07": "Eighty pressure cycles from 50 to 400 psi: four times the mission's safe life.",
            "P2-T06": ("Random vibration at the GEVS qualification level, 14.1 g RMS, pressurized and 70 percent full "
                       "of water."),
            "P2-T11": "Twelve thermal cycles from -20 to 80 \u00b0C at operating pressure, read by 13 thermocouples.",
            "P2-T05": "Leak tests at operating pressure: a helium sniffer, helium vacuum, and nitrogen pressure decay.",
            "P2-T09": "CT again: no deformation or damage against the first scan. All of that was one tank, SN1.",
            "P2-T12": "A second tank, SN2, is cycled until it fails: more than 1,000 cycles, against the 80 required.",
            "P2-T13": ("And a third, SN6, is burst. It failed at 1,875 psi, 4.7 times operating pressure, with a crack "
                       "through the 0.125-inch wall: leak before burst. Then fractography."),
        },
        evidence=("SDL's paper has the full record, but its photos are copyrighted, so they are linked, not shown. "
                  "Shown instead: satellites mated to an ESPA-class ring, and a spacecraft on a Goddard shaker."),
    ),
    "p3_fuelnozzle": dict(
        assembly=("Part three is the GE LEAP fuel nozzle tip, printed in cobalt-chrome as one piece in place of about "
                  "20 brazed and welded parts. Each LEAP combustor is ringed by 18 or 19 of these nozzles; the tip "
                  "sits in its swirler cup at the dome."),
        exploded=("GE has not published the tip's geometry, so it is only grade D here, and a public Delavan patent "
                  "tip stands in as the printable proxy. The combustor around it is grade D too, scaled to a "
                  "LEAP-class core."),
        tests={
            "P3-T03": "CT and first-article inspection.",
            "P3-T04": "Proof pressure, held for a minute, and a leak test of each nozzle.",
            "P3-T05": "Flow number and spray pattern, nozzle by nozzle.",
            "P3-T11": ("Three tips are burst-tested: they must hold the greatest of 1.15 times the maximum possible "
                       "pressure, 1.5 times the maximum working pressure, or the maximum possible plus 5 psi."),
            "P3-T06": "Vibration endurance on a shaker.",
            "P3-T07": "A combustor sector rig: ignition, lean blowout, emissions and exit temperature pattern.",
            "P3-T08": ("And last, fuel coking and thermal-cycling durability. The engine tests that follow belong to "
                       "the engine program, as the injector's do."),
        },
        evidence=("GE's photos are copyrighted and linked. Shown: the Delavan patent's section drawing, and a "
                  "combustor rig at NASA's Lewis center, now Glenn."),
    ),
    "p4_pylonbracket": dict(
        assembly=("Part four is the first printed titanium part on a series-production Airbus: a bracket in the A350 "
                  "XWB engine pylon, printed by Arconic since 2017. It is not load-bearing. Here it sits on a pylon "
                  "rib, holding a harness clamp."),
        exploded=("Around it are the wing, the pylon's spars, ribs and side panels, the engine mounts and fairings, "
                  "and the Trent XWB nacelle. Its exact spot is not public, so this placement is plausible, not known. "
                  "The pylon is grade D; the bracket is grade C, scaled from Airbus photos."),
        tests={
            "P4-T03": "CT and first-article inspection.",
            "P4-T04": "A static test to limit load, with no yield, and on to one and a half times limit.",
            "P4-T05": "A part fatigue test to two or three design lives.",
            "P4-T06": "And an installation fit check on the pylon.",
        },
        evidence=("Airbus's photos of the bracket are copyrighted, so they are linked, not shown. Shown: an A350's "
                  "Trent XWB pylon at the Berlin air show, under an open license, and the catalog's reconstruction."),
    ),
    "p5_kickbracket": dict(
        assembly=("Part five is a titanium bracket in the F-22's cockpit kick panel. The aluminum original corroded "
                  "and was replaced at most depot visits. In December 2018, Hill Air Force Base installed a printed "
                  "one, the first metal printed part on an operational F-22."),
        exploded=("The canopy is grade B, from its published size, 140 by 45 by 27 inches. The rest of the cockpit is "
                  "a grade D envelope from public photos: fuselage, floor, consoles, panel, seat, pedals and kick "
                  "panels. The bracket is grade C, scaled from the Air Force photo."),
        tests={
            "P5-T01": "First-article inspection, CT and a fit check against the kick panel.",
            "P5-T02": "A static test to limit and ultimate load.",
            "P5-T03": "A durability test, if the part's category calls for it.",
            "P5-T05": "Then a trial installation on one aircraft, and monitoring in service before fleet release.",
        },
        evidence="Shown: the Air Force photo of the installed bracket, and an F-22 cockpit, both public domain.",
    ),
    "p6_horn": dict(
        assembly=("Part six is the aluminum part: PolarCube's 118.75 gigahertz corrugated feed horn, printed in "
                  "AlSi10Mg, the first powder FT-1 will run. It feeds a spinning offset reflector in a 3U CubeSat "
                  "temperature-sounding radiometer."),
        exploded=("The horn is grade B, from a dimensioned drawing. The CubeSat frame is grade B, from the CubeSat "
                  "standard. The radiometer layout around the horn is grade D."),
        tests={
            "P6-T02": "CT and a dimensional check of the corrugations and aperture.",
            "P6-T03": "Surface roughness of the bore.",
            "P6-T04": "Return loss across the WR-08 band.",
            "P6-T05": "Gain and patterns at 118.75 gigahertz. NIST measured a gain of 20.3 dB, plus or minus half a dB.",
            "P6-T06": "Random vibration at protoflight level.",
            "P6-T07": "Thermal vacuum cycling.",
            "P6-T08": "And an RF re-check after the environments.",
        },
        evidence=("The paper's figures are copyrighted and linked. Shown: NASA's TEMPEST-D CubeSat radiometer, from "
                  "the same market family, and a thermal-vacuum test at Goddard."),
    ),
}

# spoken forms for the TTS voice (captions keep the written form)
SAY = [
    ("psia", "P S I A"), ("psi", "P S I"), ("g RMS", "G R M S"), ("GEVS", "GEVS"), ("AlSi10Mg", "A L S I 10 M G"),
    ("CT ", "C T "), ("CT,", "C T,"), ("CT.", "C T."), ("3U", "three-U"), ("XWB", "X W B"), ("F-22", "F 22"),
    ("SDL's", "S D L's"), ("SDL", "S D L"), ("ESPA", "ESPA"), ("WR-08", "W R zero eight"), ("RF", "R F"),
    ("NIST", "nist"), ("dB", "D B"), ("LEAP", "leap"), ("A350", "A 350"), ("FT-1", "F T 1"), ("TEMPEST-D", "tempest D"),
    ("1,200", "twelve hundred"), ("1,005", "one thousand and five"), ("1,875", "eighteen seventy-five"),
    ("1,000", "one thousand"), ("SN1", "S N 1"), ("SN2", "S N 2"), ("SN6", "S N 6"),
    ("-20 to 80 \u00b0C", "minus twenty to eighty degrees Celsius"), ("0.125-inch", "eighth-inch"), ("1.15", "one point one five"),
    ("7,000", "seven thousand"), ("699", "six hundred ninety-nine"), ("118.75", "one eighteen point seven five"),
    ("2.25-inch", "two and a quarter inch"), ("10.5-inch", "ten and a half inch"), ("20.3", "twenty point three"),
]


def spoken(text):
    for a, b in SAY:
        text = text.replace(a, b)
    return text
