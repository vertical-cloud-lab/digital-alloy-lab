"""Port dive plane operating rod of USS Virginia (SSN 774), restored by the Navy's first SUBSAFE-certified cold spray repair
(Maritime Industrial Base program, reported October 2025; 30 to 45 days saved). This is an additive repair of an existing part,
not a newly printed one. Ship control for the dive planes is a non-nuclear system. Grade D: no photo or dimension is published,
so this is a typical hydraulic-ram-style operating rod with a clevis end and a cold-sprayed repair band. Issue 574. Run with the
CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Navy's MIB Program celebrates year of focused effort to strengthen maritime industrial capability and capacity", "Maritime Industrial Base Program via DVIDS", "2025-10-02",
           "https://www.dvidshub.net/news/549872/navys-mib-program-celebrates-year-focused-effort-strengthen-maritime-industrial-capability-and-capacity",
           "US-gov public domain", "the first SUBSAFE-certified cold spray repair, on the port dive plane operating rod of USS Virginia; saved 30 to 45 days; no geometry"),
]
d = {
    "rod_d": Dim(65.0, "est.: operating rod of a dive plane actuator", "+-20 mm"),
    "rod_len": Dim(600.0, "est.: stroke plus ends", "+-200 mm"),
    "bore": Dim(20.0, "est.: axial lubrication or sensor bore", "+-8 mm"),
    "clevis_w": Dim(90.0, "est.: clevis head width", "+-20 mm"),
    "clevis_len": Dim(90.0, "est.: clevis head length", "+-20 mm"),
    "pin_d": Dim(32.0, "est.: clevis pin hole", "+-8 mm"),
    "slot_w": Dim(34.0, "est.: clevis slot width", "+-8 mm"),
    "repair_len": Dim(110.0, "est.: worn or corroded zone restored by cold spray (S1 does not say where)", "+-50 mm"),
    "repair_t": Dim(1.5, "est.: build-up before the repair is machined back to size", "+-1 mm"),
    "repair_at": Dim(250.0, "est.: position of the repair zone from the clevis end", "+-150 mm"),
}
v = lambda k: float(d[k].value)
R, Lr = v("rod_d") / 2, v("rod_len")
rod = cq.Workplane("XY").circle(R).extrude(Lr)
head = cq.Workplane("XY").workplane(offset=Lr).rect(v("clevis_w"), v("clevis_w") * 0.85).extrude(v("clevis_len"))
head = head.edges("|Z").fillet(10.0)
body = rod.union(head)
body = body.cut(cq.Workplane("XY").workplane(offset=Lr + 20).rect(v("slot_w"), v("clevis_w") + 2).extrude(v("clevis_len")))
body = body.cut(cq.Workplane("YZ").workplane(offset=-v("clevis_w")).center(0, Lr + v("clevis_len") * 0.55).circle(v("pin_d") / 2).extrude(2 * v("clevis_w")))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore") / 2).extrude(Lr - 20))
ra = v("repair_at")
band = cq.Workplane("XY").workplane(offset=ra).circle(R + v("repair_t")).circle(R - 0.01).extrude(v("repair_len"))
body = body.union(band)
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="pnsy-ssn774-dive-plane-operating-rod-cold-spray-repair", sources=S, dims=d,
    name="Port dive plane operating rod, USS Virginia (SSN 774): typical clevis-end rod with a cold-spray repair band (repair, not a new part)",
    catalog_id="pnsy-ssn774-dive-plane-operating-rod-cold-spray-repair",
    material="17-4PH",
    process="Cold spray additive repair of an existing rod, SUBSAFE certified (S1)",
    grade="D",
    grade_reason="S1 says only that a port dive plane operating rod was restored by cold spray; every dimension, the alloy and the "
                 "repaired zone are estimates, and the model is a typical operating rod.",
    plausible=["65 mm x 600 mm rod with a clevis head and a pin hole", "a 110 mm repair band with a 1.5 mm build-up (drawn proud; the real repair is machined flush)", "an axial bore", "17-4PH as a stand-in (not stated)"],
    pins_down=["the part is the port dive plane operating rod of USS Virginia, in the non-nuclear ship control system", "restored by cold spray, the first SUBSAFE-certified cold spray repair, saving 30 to 45 days (S1)"],
    still_guessed=["every dimension and the rod's form", "alloy", "where on the rod the damage and repair were"],
    min_wall=22.0, min_hole=20.0,
    section_axis="y", section_at=0.0, view=(1, -1, 0.5),
    role="Operating rod that moves the port dive plane of a Virginia-class submarine (est. from the name); an existing part kept in service by cold spray (S1).",
    method="Nothing about the shape is published. A typical operating rod stands in: a round rod with an axial bore, a clevis head with a pin hole, and a cold-sprayed band 1.5 mm proud of the surface (the as-sprayed state; the repair is machined back).",
    section_suggestion="the whole rod (65 x 90 x 690 mm) is far too long for FT-1; a full-size 40 mm-diameter ring cut from the repair zone, 11 mm long, with the 1.5 mm sprayed layer, fits D40",
    print_note="65 x 85 x 690 mm: no. A cold spray repair is not an LPBF process, so the useful FT-1 piece is a full-size 39 mm ring-sector coupon of "
               "rod wall with a 1.5 mm layer on it (the interface the repair relies on), or a clevis head at 0.4x.",
    notes="An additive repair of an existing part. The model draws the repair band as a separate layer fused to the rod.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.3)
