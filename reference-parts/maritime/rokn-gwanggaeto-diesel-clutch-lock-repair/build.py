"""Clutch locking device of a diesel engine of the Republic of Korea Navy destroyer Gwanggaeto the Great, repaired by robotic
laser-wire DED (KITECH, Navy Logistics Command Maintenance Depot, April 2023). Grade D: the news reports give only that
the device acts as a reducer in the diesel engine and that the damaged area was narrow and thin; the part is drawn as a
plausible toothed locking ring with a thin rim, with the repaired sector as part of the solid. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Navy ship engine parts repaired by metal 3D printing (The Asia Business Daily)", "The Asia Business Daily", "2023-04-10",
           "https://www.asiae.co.kr/en/article/2023041014093163595", "copyrighted, cited only",
           "clutch locking device, a reducer in the diesel engine; worn; replacement takes more than 3 months; laser-wire DED repair"),
    Source("S2", "Navy engine part repaired by metal wire 3D printing (Financial News)", "Financial News (fnnews)", "2023-04-10",
           "https://www.fnnews.com/news/202304100929066510", "copyrighted, cited only",
           "robot arm, wire feeder and laser; damaged area narrow and thin; photos of the repair and the installation; no dimensions"),
]
d = {
    "od": Dim(180.0, "est.: a clutch lock ring of a medium-speed marine diesel gear, no size published", "+-40 %"),
    "bore": Dim(110.0, "est.: bore of the lock ring on its hub", "+-40 %"),
    "length": Dim(48.0, "est.: axial length of the toothed section", "+-40 %"),
    "n_teeth": Dim(30, "est.: external lock teeth", "+-10", unit="count"),
    "tooth_h": Dim(9.0, "est.: tooth height", "+-3 mm"),
    "rim_t": Dim(3.0, "S1/S2: damaged area narrow and thin; est. a 3 mm thin retaining rim at one end", "+-1.5 mm"),
    "rim_h": Dim(14.0, "est.: radial height of the rim above the tooth root", "+-5 mm"),
    "repair_arc": Dim(50.0, "est.: sector of the rim rebuilt by DED (S1/S2: narrow area)", "+-30 deg", unit="deg"),
    "n_holes": Dim(6, "est.: lubrication/lock holes through the web", "+-2", unit="count"),
    "hole_d": Dim(7.0, "est.: hole diameter", "+-2 mm"),
}
v = lambda k: float(d[k].value)
Ro, Ri, L = v("od") / 2, v("bore") / 2, v("length")
nt, th = int(d["n_teeth"].value), v("tooth_h")
Rr = Ro - th  # tooth root radius
core = cq.Workplane("XY").circle(Rr).circle(Ri).extrude(L)
tw = 2 * math.pi * Rr / nt * 0.45
teeth = None
for k in range(nt):
    a = 360.0 * k / nt
    t = cq.Workplane("XY").add(cq.Solid.makeBox(th + 1.5, tw, L, cq.Vector(Rr - 1.5, -tw / 2, 0))).rotate((0, 0, 0), (0, 0, 1), a)
    teeth = t if teeth is None else teeth.union(t)
body = core.union(teeth)
# thin retaining rim at the end face, standing up above the tooth tips
rim = cq.Workplane("XY").workplane(offset=L).circle(Ro + v("rim_h") - th).circle(Rr - 4).extrude(v("rim_t"))
body = body.union(rim)
# web holes through the rim-core overlap
bc = (Rr + Ri) / 2
nh = int(d["n_holes"].value)
pts = [(bc * math.cos(2 * math.pi * i / nh), bc * math.sin(2 * math.pi * i / nh)) for i in range(nh)]
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(v("hole_d") / 2).extrude(L + v("rim_t") + 2))
SHAPE = cq.Workplane("XY").add(body.val())
Vdep = math.radians(v("repair_arc")) / 2 * ((Ro + v("rim_h") - th) ** 2 - (Rr - 4) ** 2) * v("rim_t") / 1e3  # cm3

part = Part(
    slug="rokn-gwanggaeto-diesel-clutch-lock-repair", sources=S, dims=d,
    name="Clutch locking device of a diesel engine, destroyer Gwanggaeto the Great (ROKN), worn part rebuilt by laser-wire DED",
    catalog_id="rokn-gwanggaeto-diesel-clutch-lock-repair",
    material="AISI 4340",
    process="Laser-wire DED repair (robot arm, wire feeder and laser; KITECH), then machining",
    grade="D",
    grade_reason="S1 and S2 name the part, its job, its process and that the damaged area was narrow and thin, but give no dimensions and the photos "
                 "show no scale; it is drawn as a plausible toothed locking ring with a thin rim.",
    plausible=["the whole form: toothed ring with a thin end rim and web holes", "all dimensions", "AISI 4340 as the steel (S1, S2: material not stated)",
               "the repaired sector: a 50 deg arc of the thin rim"],
    pins_down=["a clutch locking device that acts as a reducer in the diesel engine (S1)", "repaired by laser-wire DED with a robot, wire feeder and laser; "
               "a made-to-order replacement takes more than three months (S1, S2)", "the damaged area was narrow and thin (S1, S2)"],
    still_guessed=["form and size of the whole part", "alloy", "where on the part the damage was"],
    min_wall=3.0, min_hole=7.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.9),
    role="Locking device in the clutch train of a diesel engine of a destroyer; worn, it is out of service until rebuilt, and a new one takes over three months (S1).",
    method=f"A repair part: the repaired thin rim is part of the solid. A toothed ring of 180 mm outside diameter and 110 mm bore with 30 teeth, a thin rim "
           f"(3 mm) at the end face and 6 web holes. The sector rebuilt by DED is taken as 50 deg of the rim, about {Vdep:.1f} cm3 deposited. Since "
           f"the sources describe the repair and not the part, this is a stand-in of the right class.",
    section_suggestion="the ring is about 190 mm across and 51 mm tall; a full-size 11 mm slice through three teeth and the thin rim (about 50 x 40 mm) fits T3",
    print_note="About 190 x 190 x 51 mm: too wide for FT-1 at full size. A full-size slice of a few teeth with the 3 mm rim tests the narrow, thin feature that was "
               "damaged and repaired; the whole ring at about 0.21x fits T3.",
    notes="A repair: the damaged volume is a narrow, thin region; the deposited volume in the model is the 50 deg sector of the 3 mm rim. The part's real design is not public.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
