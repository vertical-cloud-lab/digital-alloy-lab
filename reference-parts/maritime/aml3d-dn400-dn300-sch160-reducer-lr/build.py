"""AML3D WAAM concentric reducer, DN400 x DN300 Schedule 160, tested under Lloyd's Register (35 MPa, 60 min). Grade B: S1
states the envelope (850 mm long, 450 mm diameter, 41 mm wall); the pipe end sizes come from ASME B36.10 (NPS 16 and 12). Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Review of wire arc additive manufacturing (Materials 19(21):4631)", "MDPI Materials", "2026-10",
           "https://doi.org/10.3390/ma19214631", "CC BY 4.0", "AML3D reducer, 940 kg, 850 x 450 mm, 41 mm wall, 35 MPa for 60 min, LR witnessed"),
    Source("S2", "Edison Scientific search summary (this repo)", "Edison Scientific", "2026-12-17",
           "edison/navy-surface-submarine/answer.md", "search summary (this repo)", "table row on the AML3D reducer"),
    Source("S3", "ASME B36.10M welded and seamless wrought steel pipe (standard tables)", "ASME", "2018", "https://www.asme.org/codes-standards/find-codes-standards/b36-10-welded-seamless-wrought-steel-pipe",
           "copyrighted, cited only", "NPS 16 OD 406.4 mm, Sch 160 wall 40.5 mm; NPS 12 OD 323.9 mm, Sch 160 wall 33.3 mm"),
]
d = {
    "L": Dim(850.0, "S1 text: 850 mm long", "stated"),
    "D_big": Dim(450.0, "S1 text: 450 mm diameter (read as the large-end outside diameter, bigger than the 406.4 mm NPS 16 pipe: weld stock)", "stated"),
    "wall": Dim(41.0, "S1 text: 41 mm wall", "stated"),
    "D_small": Dim(340.0, "S3: NPS 12 OD 323.9 mm plus 8 mm stock per side, so that a 41 mm wall leaves the NPS 12 Sch 160 bore (257.4 mm)", "+-3 mm"),
    "L_end_big": Dim(100.0, "est.: straight length at the large end, a weld-end land", "+-30 mm"),
    "L_end_small": Dim(100.0, "est.: straight length at the small end", "+-30 mm"),
    "bevel": Dim(37.5, "ASME B16.25 standard weld bevel angle", "+-2.5", unit="deg"),
    "mass": Dim(940.0, "S1 text: 940 kg (stated; see notes: the stated envelope gives about a third of it)", "stated", unit="kg"),
}
v = lambda k: float(d[k].value)
L, Rb, Rs, w = v("L"), v("D_big") / 2, v("D_small") / 2, v("wall")
lb, ls = v("L_end_big"), v("L_end_small")
# revolve a closed profile (r, z) around Z: z = 0 big end, z = L small end
outer = [(Rb, 0), (Rb, lb), (Rs, L - ls), (Rs, L)]
inner = [(Rs - w, L), (Rs - w, L - ls), (Rb - w, lb), (Rb - w, 0)]
pts = outer + inner
prof = cq.Workplane("XZ").polyline(pts).close()
SHAPE = prof.revolve(360, (0, 0, 0), (0, 1, 0))

part = Part(
    slug="aml3d-dn400-dn300-sch160-reducer-lr", sources=S, dims=d,
    name="AML3D WAAM concentric reducer DN400 x DN300 Schedule 160 (Lloyd's Register witnessed pressure test)",
    catalog_id="aml3d-dn400-dn300-sch160-reducer-lr",
    material="Low-carbon steel",
    process="WAAM (AML3D WAM), as-deposited blank with machined weld ends",
    grade="B",
    grade_reason="S1 states length (850 mm), diameter (450 mm) and wall (41 mm), and the pipe sizes are standard (S3); the transition "
                 "contour and the straight lands are drawn as a standard concentric reducer would be.",
    plausible=["a straight conical transition with 100 mm straight lands at each end", "constant 41 mm wall (S1 gives one wall value)",
               "steel grade (S1: not published; low-carbon steel density used)", "weld bevels not drawn"],
    pins_down=["850 mm long, 450 mm diameter, 41 mm wall, DN400 to DN300 Schedule 160, 940 kg, WAAM by AML3D, tested to 35 MPa for 60 min with Lloyd's Register (S1)"],
    still_guessed=["the transition contour (concentric cone assumed)", "end-land lengths", "small-end outside diameter", "why 940 kg (see notes)"],
    min_wall=41.0, min_hole=257.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Pressure-rated pipe fitting joining a DN400 and a DN300 Schedule 160 line; the first reducer of its kind witnessed by Lloyd's Register for a WAAM part (S1).",
    method="A revolved wall profile: a 450 mm OD large-end land, a straight cone, and a small-end land at 340 mm OD, all with the stated 41 mm wall "
           "(S1). The small-end OD is the NPS 12 pipe OD (323.9 mm, S3) plus weld stock; the bore of 258 mm then matches the NPS 12 "
           "Schedule 160 bore. The model's mass is about a third of the stated 940 kg: the stated envelope and wall cannot give 940 kg "
           "as a thin-wall shell, so the printed blank is probably much thicker (machining stock) than the 41 mm finished wall.",
    section_suggestion="an 11 mm full-size ring slice (wall 41 mm, 450 mm OD) is too wide for T3 or D40; print a 41 x 11 mm wall coupon cut from the cone",
    print_note="Full size is 850 mm and about 300 kg modeled. On FT-1 print only a wall coupon (41 mm radial section, 11 mm tall, 30 mm wide) "
               "on T3 to test thick-section steel deposition, or the whole reducer at 0.05x.",
    notes="Mass mismatch: the model weighs about 300 kg against the 940 kg in S1; the difference is probably stock or a thicker wall in the "
          "as-printed blank. Row says the review cites AML3D's release; the release itself was not read.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.15)
