"""Mast ball printed by Renishaw for INEOS TEAM UK's T5 test boat (36th America's Cup campaign, 2019-2021). Grade D: Renishaw
says the mast ball (the mast step) carries the rig's load into the foiling hull and was made lighter and stronger by AM,
but gives no size or material, so this is a typical mast step ball for a 28-foot test boat: a hollow ball on a spigot into
the mast heel, seated in a cup in the hull. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "INEOS TEAM UK innovates structural components with additive manufacturing (case study video page)", "Renishaw", "2019-2020",
           "https://www.renishaw.com/en/ineos-team-uk-innovates-structural-components-with-additive-manufacturing--45058",
           "copyrighted, cited only",
           "the T5 mast ball transmits power from the rig into the foiling hull and was built lighter and stronger by Renishaw using its "
           "AM technology; Renishaw helped optimize parts such as the mast step, a structural component for the team's test boat"),
    Source("S2", "Renishaw brings AM expertise to INEOS Britannia America's Cup team", "Renishaw", "2024",
           "https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395", "copyrighted, cited only",
           "T5 is a 28-foot test boat; the team's 2024 Renishaw parts were Ti6Al4V ELI-406 on the RenAM 500Q"),
    Source("S3", "Applications of AM (Godec et al.), Springer Tracts in Additive Manufacturing", "Springer", "2022",
           "https://doi.org/10.1007/978-3-031-05863-9_6", "copyrighted, cited only",
           "as summarized by Edison (edison/propulsors-pumps-valves/answer.md): Renishaw developed further AM parts, including a mast "
           "ball, for INEOS TEAM UK in the 2021 America's Cup"),
]
d = {
    "ball_d": Dim(90.0, "est.: ball for the mast heel of a 28-foot foiling test boat (S2 gives the boat's length)", "+-30 mm"),
    "shell_t": Dim(6.0, "est.: hollow ball, since S1 says it was made lighter", "+-3 mm"),
    "spigot_d": Dim(50.0, "est.: spigot into the mast heel", "+-15 mm"),
    "spigot_l": Dim(55.0, "est.", "+-20 mm"),
    "flange_d": Dim(80.0, "est.: collar the mast heel sits on", "+-20 mm"),
    "flange_t": Dim(8.0, "est.", "+-3 mm"),
    "rib_t": Dim(4.0, "est.: internal ribs carrying the load from the spigot into the ball", "+-2 mm"),
    "bolt_d": Dim(8.5, "est.: cross-bolt through the spigot", "+-2 mm"),
}
v = lambda k: float(d[k].value)
Rb, ts = v("ball_d") / 2, v("shell_t")
ball = cq.Workplane("XY").sphere(Rb).cut(cq.Workplane("XY").sphere(Rb - ts))
# internal cross ribs (two orthogonal plates) inside the hollow ball
ribs = (cq.Workplane("XY").box(2 * Rb, v("rib_t"), 2 * Rb).union(cq.Workplane("XY").box(v("rib_t"), 2 * Rb, 2 * Rb))
        .intersect(cq.Workplane("XY").sphere(Rb - ts / 2)))
body = ball.union(ribs)
zf = Rb * 0.78
collar = cq.Workplane("XY").workplane(offset=zf).circle(v("flange_d") / 2).extrude(v("flange_t"))
spigot = cq.Workplane("XY").workplane(offset=zf + v("flange_t")).circle(v("spigot_d") / 2).circle(v("spigot_d") / 2 - ts).extrude(v("spigot_l"))
neck = cq.Workplane("XY").workplane(offset=Rb * 0.5).circle(v("spigot_d") / 2).extrude(zf - Rb * 0.5)
body = body.union(neck).union(collar).union(spigot)
zb = zf + v("flange_t") + v("spigot_l") / 2
body = body.cut(cq.Solid.makeCylinder(v("bolt_d") / 2, v("spigot_d") + 4, cq.Vector(-v("spigot_d") / 2 - 2, 0, zb), cq.Vector(1, 0, 0)))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="ineos-team-uk-t5-mast-ball", sources=S, dims=d,
    name="Mast ball (mast step), INEOS TEAM UK T5 test boat: printed by Renishaw, material not stated (typical hollow mast step ball, size est.)",
    catalog_id="ineos-team-uk-t5-mast-ball",
    material="Ti-6Al-4V",
    process="Metal AM by Renishaw (LPBF, est.); material not stated (S1); modeled in Ti-6Al-4V, the alloy of the team's 2024 Renishaw parts (S2)",
    grade="D",
    grade_reason="S1 names the part and its job but gives no dimension, material or part photo; the form is a typical mast step ball for "
                 "a 28-foot test boat, made hollow because S1 says AM made it lighter.",
    plausible=["a 90 mm hollow ball with 6 mm walls and internal cross ribs", "a collar and a 50 mm spigot into the mast heel with a cross-bolt",
               "Ti-6Al-4V as the material"],
    pins_down=["a mast ball that transmits the rig's load into the foiling hull of the T5 test boat, made lighter and stronger by AM (S1)"],
    still_guessed=["every dimension and the form", "the material"],
    min_wall=4.0, min_hole=8.5,
    section_axis="y", section_at=12.0, view=(1.0, -1.0, 0.6),
    role="Mast step: the ball at the mast's heel that sits in a cup in the hull, letting the mast rotate while it carries the rig's "
         "compression into the hull (S1).",
    method="Only the purpose is published. A hollow ball with internal cross ribs carries a collar and a spigot that plugs into the "
           "mast's heel; a cross-bolt fixes the spigot.",
    section_suggestion="none cut: a guessed shape (grade D); an 11 mm slab through the hollow ball's center (shell and ribs) would fit T3 at about 0.5x",
    print_note="90 x 90 x 143 mm: the whole part fits FT-1 only at 0.17x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.",
    notes="T5 was the team's 28-foot test boat (S2). Renishaw has supported the team since its 2017 challenge; see also the Land Rover "
          "BAR hydraulic manifold in this catalog.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
