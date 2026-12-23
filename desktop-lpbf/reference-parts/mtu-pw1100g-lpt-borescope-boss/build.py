"""MTU borescope boss for the PW1100G-JM (A320neo) low-pressure turbine case, nickel alloy, selective laser melting on
EOS machines. Grade D. The shape now follows the photo of the printed boss published with S2 (an internally threaded
bore in a round front collar with a notch, a faceted body, a rear spigot, and two thin flat arms with slotted holes
for the bolts to the case), but no dimension is published and the photo has no scale object; it is scaled from an
assumed 7/8 in borescope-plug thread, so every size is an estimate. Reconstruction for issue 430; run with the
CadQuery env.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

K = 22.2 / 98.0  # mm per photo pixel if the bore is a 7/8 in thread (98 px across in S2's photo): an assumption
PH = "est.: S2 photo scaled from an assumed 7/8 in (22.2 mm) borescope-plug thread (0.23 mm/px)"

S = [
    Source("S1", "Advances in aerospace applications: MTU produces A320neo borescope bosses with AM", "Metal AM", "2016",
           "https://www.metal-am.com/articles/mtu-produces-airbus-a320neo-borescope-bosses-with-3d-printing/",
           "copyrighted, cited only", "first turbine with AM borescope bosses; nickel-based alloy; EOS machines "
           "(page refuses the runner)"),
    Source("S2", "P&W to deliver first entry-into-service jet engine parts produced by AM", "3DPrint.com", "2015-04",
           "https://3dprint.com/55492/pratt-whitney-jet-engine-parts/", "copyrighted, cited only",
           "photo of the printed PW1100G-JM borescope boss (file AM_MTU_Borescope_Boss_PW1100G-JM.jpg): the shape; "
           "the LPT case gets borescope bosses for inspecting the case and blading; made by SLM (private copy, not "
           "committed)"),
]
d = {
    "thread": Dim(22.2, "est.: assumed 7/8 in UNJ borescope-plug thread (the scale reference; not published)",
                  "unknown (+-30 %)"),
    "collar_dia": Dim(round(170 * K, 1), PH + ": front collar about 170 px across", "+-30 %"),
    "collar_len": Dim(8.0, PH + ": machined front ring", "+-3 mm"),
    "notch_w": Dim(round(30 * K, 1), PH + ": anti-rotation notch in the collar's right lobe", "+-40 %"),
    "body_af": Dim(round(150 * K, 1), PH + ": faceted body across flats", "+-30 %"),
    "body_len": Dim(30.0, "est.: collar face to arm plane along the axis (foreshortened in S2's photo)", "+-10 mm"),
    "thread_depth": Dim(16.0, "est.: threaded length", "+-5 mm"),
    "port": Dim(14.0, "est.: through port for the borescope behind the thread", "+-4 mm"),
    "spigot_dia": Dim(round(90 * K, 1), PH + ": rear spigot about 90 px across", "+-30 %"),
    "spigot_len": Dim(8.0, "est.: spigot into the case hole", "+-4 mm"),
    "arm_t": Dim(round(12 * K, 1), PH + ": flat arms about 12 px thick", "+-1 mm"),
    "arm_w": Dim(round(60 * K, 1), PH + ": arm end lobes about 60 px tall", "+-30 %"),
    "span": Dim(round(470 * K), PH + ": arm end to arm end about 470 px", "+-30 %"),
    "slot_l": Dim(round(85 * K, 1), PH + ": obround bolt slots about 85 px long", "+-30 %"),
    "slot_w": Dim(round(38 * K, 1), PH + ": and 38 px wide", "+-30 %"),
}
v = {k: float(x.value) for k, x in d.items()}
Lb, ta = v["body_len"], v["arm_t"]
half = v["span"] / 2

# faceted body (hexagon prism) with the round machined collar at the front (+Z) and the spigot at the back (-Z)
body = cq.Workplane("XY").polygon(6, v["body_af"] / 0.866).extrude(Lb - v["collar_len"])
collar = cq.Workplane("XY").workplane(offset=Lb - v["collar_len"]).circle(v["collar_dia"] / 2).extrude(v["collar_len"])
lobe = cq.Workplane("XY").workplane(offset=Lb - v["collar_len"] - 6.0).center(v["collar_dia"] / 2 - 2.0, -3.0) \
    .rect(10.0, 14.0).extrude(v["collar_len"] + 6.0)
spigot = cq.Workplane("XY").workplane(offset=-v["spigot_len"]).circle(v["spigot_dia"] / 2).extrude(v["spigot_len"] + 1.0)

# two thin arms in the plane z = 0..ta, a dog-leg on the right as in the photo, rounded ends with obround slots
aw = v["arm_w"]
xr = half
arm_l = (cq.Workplane("XY").polyline([(0, aw / 2 + 2.0), (-half, aw / 2 + 6.0), (-half, -aw / 2 + 6.0),
                                      (-v["body_af"] / 2, -aw / 2 - 2.0), (0, -aw / 2 - 2.0)]).close().extrude(ta)
         .union(cq.Workplane("XY").center(-half, 6.0).circle(aw / 2).extrude(ta)))
arm_r = (cq.Workplane("XY").polyline([(0, aw / 2), (0.45 * xr, aw / 2), (0.7 * xr, -0.25 * xr + aw / 2),
                                      (xr, -0.25 * xr + aw / 2), (xr, -0.25 * xr - aw / 2),
                                      (0.65 * xr, -0.25 * xr - aw / 2), (0.4 * xr, -aw / 2), (0, -aw / 2)]).close()
         .extrude(ta).union(cq.Workplane("XY").center(xr, -0.25 * xr).circle(aw / 2).extrude(ta)))
shape = body.union(collar).union(lobe).union(spigot).union(arm_l).union(arm_r)

# slots, notch, thread bore and through port
for cx, cy, sg in ((-half, 6.0, 1.0), (xr, -0.25 * xr, -1.0)):     # slot centers 2.5 mm inboard of the lobe centers
    shape = shape.cut(cq.Workplane("XY").workplane(offset=-1.0).center(cx + 2.5 * sg, cy)
                      .slot2D(v["slot_l"] * 0.75, v["slot_w"]).extrude(ta + 2.0))
shape = shape.cut(cq.Workplane("XY").workplane(offset=Lb - v["collar_len"] + 1.0)
                  .center(v["collar_dia"] / 2 + 1.0, -3.0).rect(10.0, v["notch_w"]).extrude(v["collar_len"]))
shape = shape.cut(cq.Workplane("XY").workplane(offset=Lb - v["thread_depth"]).circle(v["thread"] / 2 * 0.93)
                  .extrude(v["thread_depth"] + 1.0))
shape = shape.cut(cq.Workplane("XY").workplane(offset=-v["spigot_len"] - 1.0).circle(v["port"] / 2).extrude(Lb + 12.0))

part = Part(
    slug="mtu-pw1100g-lpt-borescope-boss",
    name="MTU PW1100G-JM LPT borescope boss, SLM nickel alloy (shape from the published photo, size assumed)",
    catalog_id="mtu-pw1100g-lpt-borescope-boss", material="nickel-based alloy (IN718 unverified)", process="LPBF",
    grade="D",
    grade_reason="the topology follows the photo of the printed boss in S2 (threaded bore in a round collar with a "
                 "notch, faceted body, rear spigot, two flat arms with slotted holes), but no size is published and the "
                 "photo has no scale object; it is scaled from an assumed 7/8 in borescope-plug thread, so every size "
                 "is an estimate.",
    sources=S, dims=d,
    plausible=["the scale (the thread size is assumed)", "body length along the axis and the arm plane position "
               "(foreshortened in the photo)", "the hidden back and underside; the thread drawn as a plain minor-"
               "diameter bore", "the right arm's dog-leg drawn in plane (it may also step along the axis)"],
    pins_down=["a separate bolt-on boss, not part of the case: threaded borescope bore in a round collar with an "
               "anti-rotation notch, faceted body, rear spigot into the case hole, two thin arms with slotted bolt "
               "holes (S2 photo)", "SLM nickel alloy on EOS machines for the PW1100G-JM LPT case (S1, S2)"],
    still_guessed=["all dimensions (scaled from an assumed thread)", "arm angles and the bolt pattern on the case"],
    min_wall=v["arm_t"], min_hole=v["port"], section_axis="y", section_at=0.0, view=(-0.8, -1.0, 0.9),
    role="Boss on the PW1100G-JM (A320neo) low-pressure turbine case that carries a borescope port, so the case and "
         "blading can be inspected for wear and damage without teardown (S2); a bolt-on fitting whose spigot enters "
         "the case hole and whose two slotted arms bolt to the case. MTU builds it by selective laser melting in a "
         "nickel alloy on EOS machines (S1).",
    method="1. Shape from the photo published with S2: front collar with the threaded bore and a notched lobe, a "
           "faceted body behind it, a round spigot at the back, and two thin arms with obround slots. 2. Scale: the "
           "photo has none, so the bore (98 px) is taken as a 7/8 in (22.2 mm) borescope-plug thread, an "
           "assumption, giving 0.23 mm/px. 3. Other sizes are pixel measurements times that scale (+-30 %); the "
           "body length along the axis is estimated because the axis is foreshortened.",
    section_suggestion="the collar with 10 mm of the faceted body (the thread bore and notch) at full size on D40",
    print_note="About 115 x 40 x 38 mm as drawn: the whole boss fits FT-1 only at about 0.3x; better, print the arm "
               "plane (2.7 mm arms with their slots) lying flat on T3 at full size, or the collar and bore on D40.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
