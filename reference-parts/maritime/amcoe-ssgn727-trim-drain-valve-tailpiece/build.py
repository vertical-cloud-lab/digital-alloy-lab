"""Tailpiece for a trim and drain valve of USS Michigan (SSGN 727), made by the Navy's Additive Manufacturing Center of
Excellence by laser powder bed fusion and wire arc AM; the corroded original had no manufacturer left, so digital design files
were made. Grade D: no photo, size or alloy is published, so this is a typical union-end tailpiece (flange end, union
shoulder end) for a 2 in seawater valve. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import ASME_B16_5_CL150, PIPE_OD, flange  # noqa: E402

S = [
    Source("S1", "Interview: why 3D printing is poised to accelerate US Navy shipbuilding", "3D Printing Industry", "2025-06-19",
           "https://3dprintingindustry.com/news/interview-why-3d-printing-is-poised-to-accelerate-u-s-navy-shipbuilding-240965/", "copyrighted, cited only",
           "USS Michigan's corroded trim and drain valves; the tail piece made by LPBF and WAM; digital design files created; no geometry"),
    Source("S2", "AML3D lands US Navy contract for obsolete submarine components", "3D Printing Industry", "2026-03-31",
           "https://3dprintingindustry.com/news/aml3d-lands-us-navy-contract-for-obsolete-submarine-components-250387/", "copyrighted, cited only",
           "repeats the USS Michigan trim and drain valve story"),
    Source("S3", "ASME B16.5 Class 150 flange table and ASME B36.10 pipe OD (standard tables, as coded in _lib/marine_shapes.py)", "ASME", "n/a",
           "https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard",
           "copyrighted, cited only", "NPS 2 flange and pipe dimensions"),
]
fl = ASME_B16_5_CL150[2.0]
d = {
    "flange_od": Dim(fl[0], "S3 ASME B16.5 Cl 150, NPS 2 (est. class size; S1 gives none)", "typical"),
    "flange_t": Dim(fl[1], "S3 ASME B16.5 Cl 150, NPS 2", "typical"),
    "bc": Dim(fl[2], "S3 ASME B16.5 Cl 150, NPS 2", "typical"),
    "n_bolts": Dim(fl[3], "S3 ASME B16.5 Cl 150, NPS 2", "exact for the standard (the flange class is assumed)", unit="-"),
    "hole": Dim(fl[4], "S3 ASME B16.5 Cl 150, NPS 2", "typical"),
    "pipe_od": Dim(PIPE_OD[2.0], "S3 ASME B36.10, NPS 2", "typical"),
    "bore": Dim(48.0, "est.: full-port bore of a 2 in valve", "+-4 mm"),
    "tail_len": Dim(70.0, "est.: neck between flange and union shoulder", "+-25 mm"),
    "shoulder_od": Dim(82.0, "est.: union shoulder where the valve's union nut bears", "+-10 mm"),
    "shoulder_t": Dim(14.0, "est.", "+-4 mm"),
    "thread_od": Dim(70.0, "est.: union thread land on the valve side", "+-8 mm"),
    "thread_len": Dim(22.0, "est.", "+-6 mm"),
}
v = lambda k: float(d[k].value)
ft, po, bore, L = v("flange_t"), v("pipe_od"), v("bore"), v("tail_len")
body = flange(v("flange_od"), bore, ft, v("bc"), int(v("n_bolts")), v("hole"), raised_face_d=92.0, rf_h=1.6)
neck = cq.Workplane("XY").workplane(offset=ft).circle(po / 2 + 3).extrude(L)
sh = cq.Workplane("XY").workplane(offset=ft + L).circle(v("shoulder_od") / 2).extrude(v("shoulder_t"))
th = cq.Workplane("XY").workplane(offset=ft + L + v("shoulder_t")).circle(v("thread_od") / 2).extrude(v("thread_len"))
body = body.union(neck).union(sh).union(th)
Ltot = ft + L + v("shoulder_t") + v("thread_len")
body = body.cut(cq.Workplane("XY").workplane(offset=-3).circle(bore / 2).extrude(Ltot + 6))
# seal groove on the union face
body = body.cut(cq.Workplane("XY").workplane(offset=Ltot - 2).circle(bore / 2 + 6).circle(bore / 2 + 3.5).extrude(3))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="amcoe-ssgn727-trim-drain-valve-tailpiece", sources=S, dims=d,
    name="Trim and drain valve tailpiece, USS Michigan (SSGN 727): typical NPS 2 flanged union-end tailpiece (size est.)",
    catalog_id="amcoe-ssgn727-trim-drain-valve-tailpiece",
    material="CuNi 70/30 (C71500)",
    process="Laser powder bed fusion and wire arc additive manufacturing (S1)",
    grade="D",
    grade_reason="S1 and S2 name the part (tail piece of a trim and drain valve) and the processes but publish no photo, "
                 "dimension or alloy; the model is a typical NPS 2 flange-and-union tailpiece.",
    plausible=["NPS 2 Class 150 flange end, union shoulder and thread land on the valve end", "seal groove on the union face",
               "copper-nickel as the alloy (S1 gives none; chosen as the usual seawater alloy)"],
    pins_down=["a tail piece of a trim and drain valve of USS Michigan, whose corroded valves had no original manufacturer left (S1)",
               "made by LPBF and WAM, with digital design files created (S1)"],
    still_guessed=["every dimension", "alloy and which process made which piece", "the end connections"],
    min_wall=5.0, min_hole=47.0,
    section_axis="y", section_at=0.0, view=(1, -1, 0.8),
    role="End connection (tailpiece) of a trim and drain valve in the non-nuclear trim and drain system of an Ohio-class guided missile submarine (S1).",
    method="Nothing about the shape is published. A typical tailpiece stands in: a Class 150 NPS 2 flange with a raised face, a neck, a "
           "union shoulder and thread land on the valve side, a full-port bore and a seal groove on the union face.",
    section_suggestion="the whole tailpiece (152 x 152 x 125 mm) is too wide for T3; a full-size 90 x 45 mm half-wall slice through flange, neck and union shoulder, 11 mm thick, fits T3",
    print_note="152 x 152 x 125 mm: too big for FT-1 at full size. Print a full-size wall slice (flange, neck, shoulder, seal groove) in "
               "copper-nickel or 316L, or the whole part at about 0.12x on D40.",
    notes="A placeholder until the Navy publishes the design files' drawing. Individuals named in the interview are omitted.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.3)
