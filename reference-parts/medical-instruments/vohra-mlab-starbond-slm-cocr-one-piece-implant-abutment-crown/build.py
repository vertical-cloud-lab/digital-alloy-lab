"""SLM CoCr one-piece implant abutment-crown on a 4.0 mm internal-connection implant (Vohra, Alsaif, Khan and Bukhari
2024, BMC Oral Health): a mandibular second premolar crown and its abutment printed as one piece in Starbond Easy
Powder 30 on a Concept Laser Mlab, screwed to a Dentium SuperLine implant with a 2 mm titanium screw at 30 Ncm.
Reconstruction for digital-alloy-lab issue 580 (medical instruments).
Stated: the implant (4.0 x 10 mm, internal connection), the 2 mm screw and that the crown is the design library's
standard mandibular second premolar. The crown's sizes are mean tooth sizes; the emergence is scaled from the paper's
Fig. 1B photo with the 4.0 mm implant as the known size, and its micro-CT (Fig. 4B) shows the internal hex: grade C.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "Comparison of misfit and roughness of CAD-CAM ZrO, selective laser sintered CoCr and preformed Ti "
           "implant abutment crowns", "BMC Oral Health 24:999 (Vohra F, Alsaif R, Khan R, Bukhari IA), DOI "
           "10.1186/s12903-024-04735-3", "2024-08-25", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11344940/",
           "CC BY 4.0",
           "Fig. 1 specimens, Fig. 4 micro-CT; methods give implant, screw, torque, machine and powder; results "
           "tables. Text: internal-connection implants 4.0 x 10 mm (Dentium); a 4.8 mm scan marker; the platform from "
           "the Dentium SuperLine library and the crown designed with standard mandibular second premolar "
           "dimensions; one-piece abutment-crowns printed on a Concept Laser Mlab cusing in Starbond Easy Powder 30 "
           "(Scheftner); a 2 mm titanium abutment screw torqued to 30 Ncm; micro-CT of the implant-abutment gap"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)", "Nelson SJ",
           "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean mandibular second premolar crown, 7.0 mm mesiodistal, 8.0 mm buccolingual, 8.0 mm tall (MAND_TEETH "
           "in _lib/dental.py)"),
]
d = {
    "implant_d": Dim(4.0, "S1 (stated): internal-connection implants 4.0 x 10 mm", "exact"),
    "screw_d": Dim(2.0, "S1 (stated): titanium abutment screw with 2 mm diameter", "exact"),
    "md": Dim(7.0, "S2 (mean mandibular second premolar; S1: the library's standard second premolar)", "+-0.5 mm"),
    "bl": Dim(8.0, "S2 (mean mandibular second premolar buccolingual width)", "+-0.5 mm"),
    "crown_h": Dim(8.0, "S2 (mean crown height); S1 fig. 1B: the crown stands about 9 mm above the platform with its "
                        "collar", "+-1 mm"),
    "neck_d": Dim(4.5, "S1 fig. 1B (scaled from the 4.0 mm implant): the neck at the platform is slightly wider than "
                       "the implant, like the stated 4.5 mm control abutments", "+-0.3 mm"),
    "collar_h": Dim(1.0, "S1 fig. 1B (scaled): a short straight collar, like the controls' stated 1 mm soft-tissue "
                         "height", "+-0.5 mm"),
    "waist": Dim(0.657, "S1 fig. 1B (scaled): the crown narrows to about 4.6 mm at the collar (0.657 of its 7.0 mm "
                        "width)", "+-0.05", unit="-"),
    "cone_d0": Dim(3.4, "est.: the internal connection's taper, 3.4 mm at the platform", "+-0.3 mm"),
    "cone_d1": Dim(2.9, "est.: and 2.9 mm at its bottom", "+-0.3 mm"),
    "cone_h": Dim(2.0, "est.: depth of the taper into the implant", "+-0.5 mm"),
    "hex_af": Dim(2.5, "est.: anti-rotation hex across flats (S1 fig. 4B micro-CT shows a hex in section)", "+-0.3 mm"),
    "hex_h": Dim(1.2, "est.: hex length below the taper", "+-0.4 mm"),
    "head_d": Dim(2.6, "est.: access channel for the screw's head and driver, through the crown", "+-0.3 mm"),
    "seat_z": Dim(0.8, "est.: the screw head's seat, 0.8 mm above the platform", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)

# z = 0 is the implant's platform; the crown is up (+z), the engaging part goes down into the implant
md, bl, ch = v("md"), v("bl"), v("crown_h")
zc = v("collar_h")
crown = dental.anatomic_crown(md, bl, ch, cusps=2, waist=v("waist")).translate((0, 0, zc))
collar = cq.Workplane("XY").circle(v("neck_d") / 2).extrude(zc + 0.3)
body = crown.union(collar)
# internal connection: a short taper and an anti-rotation hex below it
cone = cq.Workplane("XY").add(cq.Solid.makeCone(v("cone_d1") / 2, v("cone_d0") / 2, v("cone_h") + 0.3,
                                                cq.Vector(0, 0, -v("cone_h"))))
hexa = (cq.Workplane("XY").polygon(6, v("hex_af") / 0.8660254).extrude(v("hex_h") + 0.2)
        .translate((0, 0, -v("cone_h") - v("hex_h"))))
body = body.union(cone).union(hexa)
# screw channel: the 2 mm screw's shank through the engaging part, a wider channel above the seat for its head
z_bot = -v("cone_h") - v("hex_h") - 0.5
body = body.cut(cq.Workplane("XY").circle(v("screw_d") / 2 + 0.05).extrude(v("seat_z") - z_bot).translate((0, 0, z_bot)))
body = body.cut(cq.Workplane("XY").circle(v("head_d") / 2).extrude(zc + ch + 2).translate((0, 0, v("seat_z"))))
sols = body.solids().vals()
assert len(sols) == 1, f"{len(sols)} separate solids"
shape = cq.Workplane("XY").add(sols[0])

part = Part(
    slug="vohra-mlab-starbond-slm-cocr-one-piece-implant-abutment-crown",
    name="SLM CoCr one-piece implant abutment-crown, mandibular second premolar (Vohra et al. 2024)",
    catalog_id="vohra-mlab-starbond-slm-cocr-one-piece-implant-abutment-crown", material="CoCr (Starbond Easy Powder 30)",
    process="SLM (LPBF), Concept Laser Mlab cusing",
    grade="C",
    grade_reason="S1 states the implant (4.0 x 10 mm, internal connection), the 2 mm screw and that the crown is the "
                 "design library's standard mandibular second premolar on the SuperLine platform; its Fig. 1B photo "
                 "shows the printed piece (a two-cusp premolar narrowing to a short collar) and Fig. 4B's micro-CT "
                 "shows the internal hex. The crown uses mean tooth sizes (S2), the neck and collar are scaled from "
                 "Fig. 1B with the 4.0 mm implant, and the connection's taper and hex are estimates: C.",
    sources=S, dims=d,
    plausible=["a two-cusp premolar body (lofted ellipses with buccal and lingual cusps)",
               "a 4.5 mm, 1 mm tall collar at the platform", "a 3.4 to 2.9 mm internal taper and a 2.5 mm hex",
               "a 2.6 mm occlusal access channel with the screw's seat 0.8 mm above the platform"],
    pins_down=["the 4.0 mm internal-connection implant and the 2 mm screw (S1)",
               "a one-piece abutment and crown, printed in CoCr (S1)",
               "a standard mandibular second premolar crown (S1, sized from S2)"],
    still_guessed=["the SuperLine connection's real taper, hex and depths (proprietary)",
                   "the library crown's exact anatomy", "the access channel's size and the screw seat's height"],
    min_wall=(v("cone_d1") - v("screw_d")) / 2, min_hole=v("screw_d"), section_axis="x", section_at=0.0,
    view=(0.6, -1.0, 0.45),
    role="A screw-retained single-tooth restoration in one printed piece: the abutment that fits the implant's internal "
         "connection and the premolar crown above it, with a channel through the crown for the screw. Printing it in "
         "CoCr skips the separate titanium base and cemented crown. The study measured the gap at the implant "
         "interface by micro-CT: the printed CoCr pieces, left as built, fit worse than preformed titanium "
         "abutments and better than milled zirconia, and were rougher (S1).",
    method="""
1. S1 gives the implant (4.0 x 10 mm, internal connection), the 2 mm screw, the 30 Ncm torque and the design: the
   SuperLine platform from the implant library with a standard mandibular second premolar crown.
2. The crown is a two-cusp premolar body, 7.0 x 8.0 mm and 8.0 mm tall (S2's mean sizes), narrowing to about 4.6 mm
   at the collar as in Fig. 1B.
3. A 4.5 mm collar 1 mm tall sits on the platform (scaled from Fig. 1B with the 4.0 mm implant).
4. Below the platform, a 2 mm taper (3.4 to 2.9 mm) and a 2.5 mm hex 1.2 mm long engage the implant (estimates;
   Fig. 4B shows the hex).
5. A 2.1 mm hole takes the screw's shank and a 2.6 mm channel runs from its seat out through the occlusal surface.
""",
    section_suggestion="the whole abutment-crown (about 7.6 x 8.6 x 12 mm) at full size on the D25 sleeve, standing "
                       "with the crown up",
    print_note="""
The whole piece fits FT-1's D25 sleeve standing up at full size (about 12 mm tall). It is a good precision test:
S1 measured the printed pieces' fit at the implant interface by micro-CT and found them rougher and less well fitting
than preformed titanium without finishing, so the hex, the taper and the screw seat are the features to inspect.
The real alloy is a CoCr dental alloy; FT-1's 316L or 17-4PH can stand in for a fit test.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
