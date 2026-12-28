"""TF33-P103 anti-ice gasket, reverse engineered and printed in metal by the Oklahoma City Air Logistics Complex
(Tinker AFB) in 2020: the first additively manufactured metal part tested on a US Air Force aircraft engine.
A flat metal ring with a conical (beveled) sealing face. Reconstruction for issue 430, scaled from a US Air Force
photo of two printed gaskets lying on a printed legal-size form (grade C). Every number is a Dim with its source;
run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Tinker AFB units produce first 3D printed engine component", "US Air Force (72nd Air Base Wing "
           "Public Affairs), af.mil", "2020-08-03",
           "https://www.af.mil/News/Article-Display/Article/2298254/tinker-afb-units-produce-first-3d-printed-engine-component/",
           "US government work, public domain",
           "OC-ALC (76th PMXG, REACT lab, AFLCMC Propulsion Sustainment Division) printed an anti-ice gasket for the "
           "TF33-P103 (E-3, B-52, E-8); 30 printed; engine acceptance test run passed; lead time 120-136 to 14-21 "
           "days; 'a basic component'"),
    Source("S2", "Photo 200612-F-FT183-003, printed anti-ice gaskets on a table (in S1)",
           "Oklahoma City Air Logistics Complex courtesy photo, via media.defense.gov", "2020-06-12",
           "https://media.defense.gov/2020/Jul/31/2002469546/-1/-1/0/200612-F-FT183-003.JPG",
           "U.S. Air Force photo, public domain (committed)",
           "two printed gaskets lying on a printed 8.5 x 14 in form, the scale for the reconstruction"),
]

# Scale: the form's four edges were fitted with straight lines (one corner off the frame, extrapolated) and the
# photo was mapped onto the paper plane. Only legal paper (355.6 x 215.9 mm) makes both rings round: on letter
# (279.4 mm) they come out 67 x 85 mm ellipses, on legal 85.4 x 85.8 mm (the 0.4 mm includes the ring's height).
d = {
    "paper": Dim(355.6, "S2, legal paper 8.5 x 14 in: the only common size that makes the rings round after "
                        "mapping the photo onto the paper plane", "+-0 (identification)",
                 note="letter would give 67 x 85 mm ellipses"),
    "od": Dim(85.5, "S2, both rings 85.4-85.8 mm across on the paper plane (legal-size scale)", "+-3 %"),
    "id": Dim(69.8, "S2, top inner edge 69.8 mm across", "+-4 %"),
    "h_inner": Dim(7.4, "S2, the bore seen through the far side of the front ring is about 31 px tall at 5.36 px/mm "
                        "and a 38.5 deg view (cos 0.78)", "+-20 %"),
    "h_outer": Dim(2.7, "S2, thin cylindrical band at the outer edge, about 11 px at the near side", "+-35 %"),
}
RO, RI = d["od"].value / 2, d["id"].value / 2
HI, HO = d["h_inner"].value, d["h_outer"].value
# flat bottom, cylindrical bore, cylindrical outer band, conical sealing face from the bore down to the outer band
prof = [(RI, 0.0), (RO, 0.0), (RO, HO), (RI, HI)]
ring = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))

part = Part(
    slug="tf33-anti-ice-gasket",
    name="TF33-P103 anti-ice gasket, printed metal (OC-ALC, Tinker AFB)",
    catalog_id="tf33-anti-ice-gasket",
    material="alloy not published",
    process="metal AM",
    grade="C",
    grade_reason="outer and inner diameters are scaled from a US Air Force photo of two printed gaskets on a legal-size "
                 "form, mapped onto the paper plane (about +-3-4 %); the heights of the bore and the outer band are "
                 "read off the same photo at an angle (+-20-35 %).",
    sources=S,
    dims=d,
    plausible=["a pure cone for the sealing face (the photo shows one wide bevel; a narrow land at the bore cannot be "
               "ruled out)", "a flat bottom face"],
    pins_down=[f"a flat metal ring about {d['od'].value:.0f} mm across with a {d['id'].value:.0f} mm bore (S2)",
               "a wide conical (beveled) top face from a tall bore down to a thin outer band, blued with layout dye "
               "for inspection (S2)",
               "30 printed for the TF33-P103, engine acceptance test run passed (S1)"],
    still_guessed=["the alloy and the AM process (S1 says only 'additively manufactured metal')",
                   "surface finish and any machining after printing (the faces look machined in S2)",
                   "tolerances of the sealing face"],
    min_wall=d["h_outer"].value,
    min_hole=d["id"].value,
    section_axis="y",
    view=(0.7, -1.0, 0.9),
    role="Gasket in the anti-ice air system of the TF33-P103 turbofan (E-3 AWACS, B-52, E-8 JSTARS): S1 calls it 'a "
         "critical part of safe and efficient operation of the TF33 engine'. Guidance changed from reusing the "
         "gaskets after visual inspection to discarding them, the demand caused a shortage, and OC-ALC reverse "
         "engineered and printed 30 of them; an engine acceptance test run passed in 2020 (S1).",
    method="""
1. S2 (US Air Force photo in S1) shows two printed gaskets lying on a printed form. The form's edges were fitted
   with straight lines (the bottom-right corner, off the frame, extrapolated) and the photo mapped onto the paper
   plane.
2. Legal paper (8.5 x 14 in) is the only common size that makes both rings round (85.4 x 85.8 mm); letter makes
   them 67 x 85 mm ellipses. Both rings measure 85.4-85.8 mm across and 69.8 mm at the top inner edge.
3. From the view angle (38.5 deg, from the rings' ellipses) and the local scale (5.36 px/mm): bore about 7.4 mm
   tall, outer band about 2.7 mm, with a wide conical face between them.
4. One revolved trapezoid section.
""",
    section_suggestion="a full-size half ring (86 x 43 x 7.4 mm) on the T3 plate, or the whole ring at about 0.45x on the D40 plate",
    print_note="""
At about 86 mm across and 7.4 mm tall the gasket does not fit FT-1 whole at full size (T3 is 51 mm wide, D40
39.8 mm). A full-size half ring fits the T3 plate (86 x 43 mm, 7.4 mm tall) and keeps the real section: a 7.8 mm
wide ring whose conical sealing face runs from 7.4 mm down to 2.7 mm, which tests flat, low-angle upskin surfaces
and roundness. The alloy is not published; 316L stands in for geometry.
""",
    images=[("ref-af-200612-F-FT183-003-gaskets.jpg", "S2", "U.S. Air Force photo, public domain",
             "S2: two printed TF33 anti-ice gaskets on a printed 8.5 x 14 in form (the scale used here)")],
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(ring.val()), HERE, tol=0.02, angtol=0.2)
