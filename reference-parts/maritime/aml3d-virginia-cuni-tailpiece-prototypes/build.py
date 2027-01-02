"""Copper-nickel tailpiece prototypes by AML3D wire arc AM for in-service trials on a Virginia-class submarine (January
2025). Grade D: the sources give neither a picture, a size nor a system; one article puts the tailpiece at the rear of the
boat (doubtful), 'tailpiece' is also a valve end fitting, and copper-nickel is a seawater-piping alloy, so this is a typical
flanged valve tailpiece. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import ASME_B16_5_CL150, PIPE_OD, flange  # noqa: E402

S = [
    Source("S1", "AML3D delivers AM components for testing on US Virginia-class nuclear submarines", "Metal AM magazine", "2025-01-06",
           "https://www.metal-am.com/aml3d-delivers-am-components-for-testing-on-us-virginia-class-nuclear-submarines/", "copyrighted, cited only",
           "prototype copper-nickel tailpiece components, WAM, under five weeks against a 17-month conventional lead time; no size or photo"),
    Source("S2", "AML3D is fast-tracking 3D printed parts for U.S. Navy submarines", "3DPrint.com", "2025-01-08",
           "https://3dprint.com/315514/aml3d-is-fast-tracking-3d-printed-parts-for-u-s-navy-submarines/", "copyrighted, cited only",
           "says the tailpiece is at the rear of the submarine and supports the propeller or rudder (doubtful; see notes)"),
    Source("S3", "ASME B16.5 Class 150 flange table and ASME B36.10 pipe OD (standard tables, as coded in _lib/marine_shapes.py)", "ASME", "n/a",
           "https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard",
           "copyrighted, cited only", "NPS 3 flange and pipe dimensions"),
]
fl = ASME_B16_5_CL150[3.0]
d = {
    "flange_od": Dim(fl[0], "S3 ASME B16.5 Cl 150, NPS 3 (est. class size; S1 gives none)", "typical"),
    "flange_t": Dim(fl[1], "S3 ASME B16.5 Cl 150, NPS 3", "typical"),
    "bc": Dim(fl[2], "S3 ASME B16.5 Cl 150, NPS 3", "typical"),
    "n_bolts": Dim(fl[3], "S3 ASME B16.5 Cl 150, NPS 3", "exact for the standard (the flange class is assumed)", unit="-"),
    "hole": Dim(fl[4], "S3 ASME B16.5 Cl 150, NPS 3", "typical"),
    "pipe_od": Dim(PIPE_OD[3.0], "S3 ASME B36.10, NPS 3", "typical"),
    "wall": Dim(7.0, "est.: heavy-wall copper-nickel tail for a valve end", "+-2 mm"),
    "tail_len": Dim(130.0, "est.: tailpiece long enough to weld to the piping run", "+-40 mm"),
    "bevel": Dim(30.0, "est.: standard 37.5 deg weld bevel, rounded", "+-7 deg", unit="deg"),
    "boss_od": Dim(110.0, "est.: thickened collar behind the flange where the valve end seats", "+-15 mm"),
    "boss_len": Dim(28.0, "est.", "+-10 mm"),
}
v = lambda k: float(d[k].value)
fo, ft, po, w, L = v("flange_od"), v("flange_t"), v("pipe_od"), v("wall"), v("tail_len")
fb = flange(fo, po - 2 * w, ft, v("bc"), int(v("n_bolts")), v("hole"), raised_face_d=127.0, rf_h=1.6)
collar = cq.Workplane("XY").workplane(offset=ft).circle(v("boss_od") / 2).workplane(offset=v("boss_len")).circle(po / 2 + 4).loft()
tube = cq.Workplane("XY").workplane(offset=ft).circle(po / 2).extrude(v("boss_len") + L)
body = fb.union(collar).union(tube)
body = body.cut(cq.Workplane("XY").workplane(offset=-3).circle(po / 2 - w).extrude(ft + v("boss_len") + L + 6))
# weld bevel on the tail end (outside diameter chamfered toward the bore)
top = ft + v("boss_len") + L
body = body.faces(">Z").edges(cq.selectors.RadiusNthSelector(1)).chamfer(w * 0.6, w * 0.4)
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="aml3d-virginia-cuni-tailpiece-prototypes", sources=S, dims=d,
    name="Copper-nickel tailpiece prototypes (AML3D, wire arc AM), Virginia-class submarine: typical flanged valve tailpiece, NPS 3",
    catalog_id="aml3d-virginia-cuni-tailpiece-prototypes",
    material="CuNi 70/30 (C71500)",
    process="Wire arc additive manufacturing (AML3D ARCEMY), S1",
    grade="D",
    grade_reason="S1 and S2 give the process, the alloy family, the lead time and the order but no photo, size or system; the "
                 "model is a typical NPS 3 Class 150 flanged tailpiece, estimated throughout.",
    plausible=["NPS 3 Class 150 flange and a 7 mm wall tail", "a valve-end collar behind the flange", "70/30 copper-nickel (S1: 'copper-nickel')"],
    pins_down=["copper-nickel tailpiece components, WAM, built in under five weeks instead of about 17 months (S1)",
               "prototypes for testing and in-service trials aboard a Virginia-class submarine, January 2025 (S1)"],
    still_guessed=["what the tailpiece is (valve end fitting here; S2 says rear of the boat, which seems doubtful)", "size, class and every dimension", "alloy grade"],
    min_wall=7.0, min_hole=19.1,
    section_axis="y", section_at=0.0, view=(1, -1, 0.8),
    role="Tailpiece (end fitting) of a seawater piping valve, read from the part name and the alloy; S2's 'rear of the submarine' reading is not used.",
    method="Nothing about the shape is published. A flanged tailpiece stands in: ASME B16.5 Class 150 NPS 3 flange with a raised face, "
           "a short collar, a 7 mm wall tail with a weld bevel and a straight bore.",
    section_suggestion="the whole tailpiece (190 x 190 x 180 mm) is too big for T3; a full-size 100 x 45 mm half-wall slice through the flange, collar and tail, 11 mm thick, fits T3",
    print_note="190.5 x 190.5 x about 183 mm: too big for FT-1 at full size; it fits D40 only at about 0.08x. Print a full-size radial slice "
               "(flange, collar, tail wall, weld bevel) to test copper-nickel LPBF, or the whole tailpiece at about 0.08x on D40.",
    notes="Order value and delivery details are in S1; Austal's later order for three large CuNi fluid control components is a separate row.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
