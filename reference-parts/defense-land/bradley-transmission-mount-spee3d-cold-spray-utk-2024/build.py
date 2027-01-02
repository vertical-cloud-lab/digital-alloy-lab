"""Bradley Fighting Vehicle transmission mount cap, cold-spray printed in Al 6061 on a SPEE3D WarpSPEE3D by a
Tennessee Army National Guard soldier during DEVCOM ARL's August 2024 field demonstration, then heat treated and
machined. Reconstruction for issue 575 from SPEE3D's photos (original cast part beside printed and machined copies,
the machined part alone, and the as-sprayed part on its substrate), scaled to the stated 3.9 kg of Al 6061 printed.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "SPEE3D successfully participates in the Army Research Lab advanced additive manufacturing "
                 "demonstration in Tennessee", "SPEE3D", "2024-10-03",
           "https://www.spee3d.com/spee3d-successfully-participates-in-the-army-research-lab-advanced-additive-manufacturing-demonstration-in-tennessee/",
           "copyrighted, cited only (photos kept out of the repo)",
           "photo 'Bradley Fighting Vehicle's transmission mount (before and after)' (1536 x 1026 px): the painted "
           "original and six cold-spray copies (as-sprayed, machined aluminum, one bronze-colored) standing on a "
           "table; shape and proportions are read from the original in front"),
    Source("S2", "U.S. Army successfully tests SPEE3D's additive manufacturing technology in field conditions",
           "3D Printing Industry", "2024",
           "https://3dprintingindustry.com/news/u-s-army-successfully-tests-spee3ds-additive-manufacturing-technology-in-field-conditions-232954/",
           "copyrighted, cited only", "the field test by the 278th Armored Cavalry Regiment"),
    Source("S3", "DEVCOM Sees SPEE3D 3D Print Transmission Mount for Bradley Fighting Vehicle", "3DPrint.com",
           "2024-09-19",
           "https://3dprint.com/313003/devcom-sees-spee3d-3d-print-transmission-mount-for-bradley-fighting-vehicle/",
           "copyrighted, cited only", "the mount's function (isolates the chassis from engine vibration)"),
    Source("S4", "New Ground (Tennessee Guard cold spray demonstration)", "NGAUS National Guard magazine", "2024-12",
           "https://www.ngaus.org/magazine/new-ground", "copyrighted, cited only",
           "'a critical part, a transmission mount cap'; about two hours to print; brief heat treatment and machining"),
    Source("S5", "BFV Transmission Mount (CSAM application case study)", "SPEE3D", "2024",
           "https://page.spee3d.com/hubfs/SPEE3D%20WEBSITE%20FILES/Application%20case%20studies/BradleyTransmissionMount_CaseStudy.pdf",
           "copyrighted, cited only (photos kept out of the repo)",
           "'Print: 2.5 hours, Aluminum 6061, 3.9kg of material'; 'Cook: 11.5 hours' (air furnace heat treatment); "
           "'Cut: 2 hours, critical surfaces machined on a CNC'; the OEM part is BAE-produced 'typically made from "
           "cast steel', two per vehicle; photos of the machined part, the print path (the arch printed lying on its "
           "side) and the as-sprayed part on its square substrate; an engine-bay photo marks the SPEE3D and OEM "
           "mounts fitted side by side"),
]
# No dimension is published and nothing of known size is in any frame. Proportions are read from S1's original (in
# front, its foot end face 165 px wide, foot 260 px tall seen about 24 deg from horizontal, counterbore 100 px and
# hole 50 px) and the as-sprayed plan view in S5; every length is a multiple of the cap's axial width w, and w is set
# so the finished volume (about 82 % of the 3.9 kg printed, S5) is about 1190 cm3 of Al 6061.
w = 50.0
d = {
    "width": Dim(w, "sized so the model's volume (9.6 w^3) is about 82 % of the stated 3.9 kg of Al 6061 printed (S5), "
                    "the rest taken as machining allowance", "+-20 %", note="sets the scale of the rest"),
    "foot_h": Dim(1.7 * w, "S1, foot height about 1.7 widths (260 px over 165 px, corrected for the 24 deg view)",
                  "+-15 %"),
    "band": Dim(0.7 * w, "S1/S5, the arch band's radial thickness about 0.7 of its axial width", "+-20 %"),
    "r_in": Dim(1.9 * w, "S1, the opening rises about 1.9 foot heights above the table and the arch about 2.3 (inner "
                         "radius about 1.9 widths)", "+-20 %"),
    "center_h": Dim(1.4 * w, "S1/S5, the inner faces run straight up to about 1.4 widths before the arch turns "
                             "(rise to chord about 0.6 in S5's plan view)", "+-25 %"),
    "foot_l": Dim(0.8 * w, "S1, each foot reaches about 0.8 widths beyond the arch's outer face", "+-25 %"),
    "hole": Dim(0.29 * w, "S1, hole about 0.3 of the end-face width; 9/16 in clearance for a 1/2 in bolt (est.)",
                "+-25 %"),
    "cbore": Dim(0.58 * w, "S1, counterbore about 0.6 of the end-face width", "+-25 %"),
    "cbore_depth": Dim(10.0, "est.: shallow spot face or counterbore (S1, S5 machined photo)", "+-5 mm"),
    "notch_h": Dim(15.0, "S1/S5, a step at the bottom of each leg's inner face (size est.)", "+-50 %"),
    "notch_d": Dim(6.0, "S1/S5, depth of that step (est.)", "+-50 %"),
}
v = lambda k: float(d[k].value)
hf, b, ri, c, lf = v("foot_h"), v("band"), v("r_in"), v("center_h"), v("foot_l")
ro = ri + b
X = ro + lf  # half chord to the foot's outer end

# x along the chord, z up (feet seat at z = 0), y along the cap's axis (the arch is w wide)
feet = cq.Workplane("XZ").center(0, hf / 2).rect(2 * X, hf).extrude(w / 2, both=True)
legs = cq.Workplane("XZ").center(0, c / 2).rect(2 * ro, c).extrude(w / 2, both=True)
crown = cq.Workplane("XZ").center(0, c).circle(ro).extrude(w / 2, both=True)
crown = crown.intersect(cq.Workplane("XZ").center(0, c + ro / 2).rect(2 * ro + 2, ro).extrude(w, both=True))
body = feet.union(legs).union(crown)
opening = (cq.Workplane("XZ").center(0, c / 2 - 1).rect(2 * ri, c + 2).extrude(w, both=True)
           .union(cq.Workplane("XZ").center(0, c).circle(ri).extrude(w, both=True)))
body = body.cut(opening)
for sx in (-1, 1):
    body = body.cut(cq.Workplane("XZ").center(sx * (ri + v("notch_d") / 2), v("notch_h") / 2 - 1)
                    .rect(v("notch_d"), v("notch_h") + 2).extrude(w, both=True))
    xc = sx * (ro + lf / 2)
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(xc, 0).circle(v("hole") / 2).extrude(hf + 2))
    body = body.cut(cq.Workplane("XY").workplane(offset=hf - v("cbore_depth")).center(xc, 0)
                    .circle(v("cbore") / 2).extrude(v("cbore_depth") + 1))
try:
    body = body.edges("|Z").edges(">X or <X").fillet(3.0)
except Exception:
    pass

part = Part(
    slug="bradley-transmission-mount-spee3d-cold-spray-utk-2024",
    name="Bradley Fighting Vehicle transmission mount cap, cold-spray printed in Al 6061 (DEVCOM ARL demonstration, 2024)",
    catalog_id="bradley-transmission-mount-spee3d-cold-spray-utk-2024", material="Al 6061",
    process="Cold spray AM (SPEE3D WarpSPEE3D), heat treated and machined",
    grade="D",
    grade_reason="shape read from SPEE3D's photos (S1: the cast original beside printed copies; S5: the machined "
                 "part and the as-sprayed part on its substrate): a semicircular arch band with straight legs and "
                 "two foot blocks, each with a vertical counterbored bolt hole. No dimension is published and no "
                 "object of known size is in any frame, so the scale is set from the stated 3.9 kg of Al 6061 "
                 "printed (S5), taking about 82 % as the finished part (+-20 % on every length); the hole then reads "
                 "as a 1/2 in bolt clearance, which is consistent. Alloy stated (S5).",
    sources=S, dims=d,
    plausible=["the step at the bottom of each leg's inner face (size)", "counterbore depth",
               "the straight legs below the arch's center", "edge rounds"],
    pins_down=["an arch-shaped cap: semicircular band of rectangular section, straight legs and two outward foot "
               "blocks, each with a vertical counterbored bolt hole (S1, S5)",
               "Al 6061, 3.9 kg of material printed in 2.5 hours, 11.5 hours heat treatment, 2 hours machining of "
               "critical surfaces (S5)", "the OEM part is cast steel, two per vehicle (S5)",
               "printed lying on its side, the arch's axis vertical (S5 print path and as-sprayed photo)"],
    still_guessed=["absolute size (from the mass)", "the inner radius, which must match the mount it clamps",
                   "bolt size and counterbore", "the original's raised rib along the crown (left off: the printed "
                   "and machined copies in S1 and S5 are plain)"],
    min_wall=v("band"), min_hole=v("hole"), section_axis="y", view=(1.0, -1.6, 0.8),
    role="Cap that clamps one of the two mounts holding the Bradley's transmission in the hull; the mounts isolate "
         "the chassis from powertrain vibration and keep the powerpack from shifting into the frame (S3, S5). The "
         "OEM part is BAE-produced cast steel and has been scarce since about 2012 (S5). In August 2024 a 278th "
         "Armored Cavalry Regiment soldier trained within a week printed it in Al 6061 on a WarpSPEE3D at the "
         "Livingston armory; after heat treatment and machining it was fitted beside an OEM mount and driven through "
         "the regiment's field test area, and showed no degradation (S1, S2, S5).",
    method="""
1. S1 shows the painted cast original in front of six cold-spray copies; S5 adds the machined part alone, the print
   path (the arch lies on its side, its axis vertical) and the as-sprayed part on its square substrate.
2. Ratios read from the original (end face 165 px wide, foot 260 px tall at about 24 deg elevation, counterbore 100
   px, hole 50 px) and from S5's plan view (rise about 0.6 of the chord), in units of the axial width w: foot
   height 1.7 w, band 0.7 w, inner radius 1.9 w with straight legs up to 1.4 w, feet reaching 0.8 w past the arch.
3. Scale: the model's volume is 9.6 w^3; with about 82 % of the stated 3.9 kg of Al 6061 left after machining (1190
   cm3), w = 50 mm, so the cap is about 340 mm across the feet and 200 mm tall, and the hole reads as a 1/2 in bolt
   clearance.
""",
    section_suggestion="one foot with its counterbored hole and the leg's inner step, about 70 x 50 mm, sliced to 11 mm builds",
    print_note="""
At about 340 x 50 x 200 mm the cap does not fit FT-1's beds whole; a 0.22x copy fits the T3 plate lying on its side
(as SPEE3D printed it, arch axis vertical). Full-size pieces: a foot block with its counterbored hole and the leg's
inner step, about 70 x 50 mm, in 11 mm slices; or a 47 mm-wide arc of the band lying flat (11 mm of its 50 mm
width). The real part is cold-sprayed Al 6061; AlSi10Mg is the LPBF stand-in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
