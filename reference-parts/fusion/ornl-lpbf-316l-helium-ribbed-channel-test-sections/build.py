"""ORNL helium flow loop (HFLE) test sections for helium-cooled blanket first-wall channels: LPBF 316L tubes with
internal ribs. Twelve were printed (3 smooth, 6 with transverse ribs of different profiles, 1 staggered, 1 angled, 1
rifled); this models the rifled one: a 485 mm tube, 26.3 mm bore, 5 helical ribs 1.9 x 3.0 mm turning 180 degrees every
178 mm (450 degrees over the ribbed length), plain 20 mm ends, and the 1.6 mm trough printed into the wall for the
fiber-optic temperature probe. Grade B: every dimension is stated in S1-S3 and S5. Run with the CadQuery env:
python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Preliminary assessment of additively manufactured cooling channel performance for helium-cooled "
           "blanket concepts (IEEE Trans. Plasma Sci., DOI 10.1109/TPS.2024.3388722; accepted manuscript)",
           "ORNL Fusion Energy Division", "2024", "https://www.osti.gov/servlets/purl/2429856",
           "DOE public-access manuscript, cited only",
           "GE Concept Laser M2 at ORNL's Manufacturing Demonstration Facility; two axial halves welded; hydrotest 6 MPa; "
           "OD 31.6 mm, ID 26.3 mm; He at 4.0 MPa, up to 42 kW/m2; fig. 2 build plate"),
    Source("S2", "Predicting roughness effects in additively manufactured coolant channels with helical enhancements "
           "(Fusion Eng. Des., DOI 10.1016/j.fusengdes.2026.115851; accepted manuscript)", "ORNL Fusion Energy Division",
           "2026", "https://www.osti.gov/servlets/purl/3375745",
           "DOE public-access manuscript, cited only",
           "table I: D 26.3 mm, DH 20.3 mm, L 485 mm, e 1.9 mm, w 3.0 mm, H 178 mm, 5 ribs; ribs stop 20 mm from each "
           "end; 1.6 mm semicircular trough centered on the inner wall line, passing under the ribs; fig. 2b 72 deg, "
           "71 mm; table III roughness"),
    Source("S3", "Qualification and commissioning of Helium Flow Loop Experiment for blanket design measurements "
           "(Fusion Sci. Technol., DOI 10.1080/15361055.2023.2172952; accepted manuscript)", "ORNL Fusion Energy Division",
           "2023", "https://www.osti.gov/servlets/purl/1969832",
           "DOE public-access manuscript, cited only",
           "twelve AM test sections (3 smooth, 6 transverse-rib profiles, 1 staggered, 1 angled, 1 rifled); printed in "
           "the axial direction as two 250 mm pieces welded end to end; nominal ID 26.5 / OD 31.8 mm; probe groove "
           "1.6 mm diameter, 0.8 mm deep; standard ribs 1.9 x 2.0 mm at 26 mm"),
    Source("S4", "CFD simulation of He flow loop test section (Fusion Sci. Technol., DOI 10.1080/15361055.2021.1887717; "
           "accepted manuscript)",
           "Missouri University of Science and Technology and ORNL", "2021",
           "https://www.osti.gov/servlets/purl/1839588",
           "DOE public-access manuscript, cited only", "rib profiles (fig. 1); first and last 25.4 mm unribbed"),
    Source("S5", "Optimized test section for helium flow loop experiment (report, DOI 10.2172/1896494)",
           "Missouri University of Science and Technology for ORNL", "2022-10",
           "https://www.osti.gov/servlets/purl/1896494", "DOE report, cited only",
           "table 1: rifled fin tube 0.485 m, OD 31.5 mm, ID 26.5 mm, fin 1.9 x 3.0 mm, rotation 450 deg"),
]
d = {
    "od": Dim(31.6, "S1: outer diameter 31.6 mm to mate to the HFLE pressure fittings (nominal 31.8, S3)", "+-0.1"),
    "id": Dim(26.3, "S1 and S2 table I: inner diameter 26.3 mm (nominal 26.5, S3)", "+-0.1"),
    "length": Dim(485.0, "S2 table I: AM rifled test section 485 mm (about 480 mm after trimming, S1)", "+-5"),
    "rib_e": Dim(1.9, "S2 table I: rib height e 1.9 mm", "+-0"),
    "rib_w": Dim(3.0, "S2 table I: rib width w 3.0 mm", "+-0"),
    "pitch_180": Dim(178.0, "S2 table I: pitch H 178 mm for a 180 degree turn (y = 6.77)", "+-0"),
    "n_ribs": Dim(5, "S2: 5 helical ribs (72 degrees apart, fig. 2b)", "+-0", unit="count"),
    "end_plain": Dim(20.0, "S2: the ribbed section ends 20 mm from each end of the tube", "+-0"),
    "rotation": Dim(450.0, "S5 table 1: rotation 450 deg; equals (485 - 2 x 20) / 178 x 180", "+-0", unit="deg"),
    "trough_d": Dim(1.6, "S2: 1.6 mm diameter semicircular trough, centerline on the inner wall line; S3: 0.8 mm deep",
                    "+-0"),
    "trough_angle": Dim(180.0, "est.: trough placed between two ribs at the inlet (S2 fig. 2a photo)", "+-36",
                        unit="deg"),
    "half_len": Dim(250.0, "S1, S3: printed as two pieces about 250 mm long, welded end to end (weld not modeled)", "+-10"),
}
R_o, R_i = d["od"].value / 2, d["id"].value / 2
L, e, w = d["length"].value, d["rib_e"].value, d["rib_w"].value
n, z0 = int(d["n_ribs"].value), d["end_plain"].value
L_rib = L - 2 * z0
rot = L_rib / (2 * d["pitch_180"].value) * 360.0  # 450 deg, as S5 states
assert abs(rot - d["rotation"].value) < 1.0, rot

tube = cq.Solid.makeCylinder(R_o, L).cut(cq.Solid.makeCylinder(R_i, L))
ribs = []
for k in range(n):
    # rib section: 1.9 mm high from the wall, 3.0 mm wide; it runs 0.4 mm into the wall so the fuse is robust
    prof = (cq.Workplane("XY").workplane(offset=z0)
            .polyline([(R_i - e, -w / 2), (R_i + 0.4, -w / 2), (R_i + 0.4, w / 2), (R_i - e, w / 2)]).close())
    rib = prof.twistExtrude(L_rib, rot).val()
    ribs.append(rib.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 360.0 / n * k))
body = tube.fuse(*ribs).clean()
a = math.radians(d["trough_angle"].value)
trough = cq.Solid.makeCylinder(d["trough_d"].value / 2, L + 2, cq.Vector(R_i * math.cos(a), R_i * math.sin(a), -1))
body = body.cut(trough).clean()
# lay the tube along x for the render (axis from x = 0 to 485)
body = body.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)
body = cq.Workplane("XY").add(body)

part = Part(
    slug="ornl-lpbf-316l-helium-ribbed-channel-test-sections",
    name="ORNL HFLE helium-cooled first-wall channel test sections: LPBF 316L tubes with internal ribs (rifled one modeled)",
    catalog_id="ornl-lpbf-316l-helium-ribbed-channel-test-sections", material="316L", process="LPBF", grade="B",
    grade_reason="the tube diameters, length, rib count, height, width, pitch, plain ends and probe trough are all stated "
                 "in S1-S3 and S5; only the trough's angular position and the helix hand are read from photos.",
    sources=S, dims=d,
    plausible=["the hand of the helix (right-handed here)", "the trough's angle relative to the ribs",
               "square-cut rib ends"],
    pins_down=["LPBF 316L on a GE Concept Laser M2, printed axially as two halves welded together, hydrotested to "
               "6 MPa (S1, S3)", "twelve test sections with different rib types (S3)",
               "helium at 4.0 MPa, Re up to about 190,000, wall heat flux 38-108 kW/m2 in the loop (S1-S3)"],
    still_guessed=["the weld joint at mid-length and any end preparation for the fittings",
                   "the other eleven variants' ribs (transverse, staggered, angled) are not modeled"],
    min_wall=(R_o - R_i) - d["trough_d"].value / 2, min_hole=d["trough_d"].value, section_axis="y",
    method="Tube shell with five ribs made by twist-extruding the 1.9 x 3.0 mm rib section 450 degrees over the "
           "445 mm ribbed length (CadQuery twistExtrude, a helical sweep about the tube axis), fused to the wall; a "
           "1.6 mm cylinder on the inner wall line, cut along the full length, makes the semicircular probe trough "
           "and passes under the ribs.",
    print_note="485 x 31.6 mm: no bed takes the whole tube. A 15 mm ring cut from the ribbed length, axis vertical, "
               "fits D40 at full size and shows the five rib sections and the trough; the ribs lean only about 12 "
               "degrees from the axis, so they print without supports.",
    section_suggestion="a 15 mm long ring from the ribbed length (axis vertical) on D40",
    role="Heat-transfer test article for helium-cooled blanket first-wall channels: measures how printed ribs and "
         "printed roughness change friction and heat transfer in pressurized helium.",
    view=(1.0, -0.55, 0.4),
)
finish(part, body, HERE)
