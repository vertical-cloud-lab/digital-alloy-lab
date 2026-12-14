"""Norsk Titanium Rapid Plasma Deposition (RPD) Ti-6Al-4V space demonstrator bracket from ESA's GSTP contract (machined
after deposition). Reconstruction for issue 430 (grade D: layout read off ESA's one photo, scale from an assumed
fastener size). Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Direct metal deposition for titanium now feasible for space", "ESA (GSTP, with Norsk Titanium)",
           "2022-04-08",
           "https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Shaping_the_Future/Direct_metal_deposition_for_titanium_now_feasible_for_space",
           "copyrighted, cited only",
           "text: GSTP contract with Norsk Titanium on qualifying RPD titanium for space, demonstrator parts made; "
           "article photo of a machined RPD demonstrator bracket (layout and proportions used here)"),
]
d = {
    "hole_ref": Dim(6.6, "est.: base-flange holes read as M6 clearance; sets the photo scale (about 0.47 mm/px)",
                    "+-30 %"),
    "base_w": Dim(400.0, "S1 photo: base flange about 865 px wide at the front edge (scaled from the hole size)",
                  "+-30 %"),
    "base_d": Dim(150.0, "S1 photo: base depth about 0.37x its width (scaled, foreshortened)", "+-30 %"),
    "base_t": Dim(6.0, "S1 photo (scaled)", "+-3"),
    "frame_w": Dim(230.0, "S1 photo: front frame about 0.57x the base width", "+-30 %"),
    "frame_h": Dim(200.0, "S1 photo: frame height about 0.87x its width", "+-30 %"),
    "web_t": Dim(5.0, "S1 photo: machined webs (scaled)", "+-2"),
    "window1": Dim(150.0, "S1 photo: upper window about 0.65x the frame width", "+-30 %"),
    "gusset_d": Dim(170.0, "S1 photo: side gussets run back about 1.1x the base depth", "+-30 %"),
    "back_holes": Dim(4, "S1 photo: four round lightening holes in the rear web", "+-0", unit="count"),
    "back_hole_d": Dim(40.0, "S1 photo (scaled)", "+-30 %"),
    "flange_holes": Dim(8, "S1 photo: holes along the base flange (about 8 visible)", "+-2", unit="count"),
}
Wb, Db, tb = d["base_w"].value, d["base_d"].value, d["base_t"].value
Wf, Hf, tw = d["frame_w"].value, d["frame_h"].value, d["web_t"].value
Gd = d["gusset_d"].value
hole = d["hole_ref"].value

# base plate with a central cutout and a row of flange holes
base = cq.Workplane("XY").box(Wb, Db, tb).translate((0, Db / 2, tb / 2))
base = base.cut(cq.Workplane("XY").box(Wf * 0.45, Db * 0.45, tb + 2).translate((0, Db * 0.35, tb / 2)))
nfh = int(d["flange_holes"].value)
base = base.cut(cq.Workplane("XY").pushPoints([(-Wb / 2 + 12 + i * (Wb - 24) / (nfh - 1), 10.0) for i in range(nfh)])
                .circle(hole / 2).extrude(tb + 2).translate((0, 0, -1)))
# front frame with two rectangular windows (filleted corners)
frame = cq.Workplane("XY").box(Wf, tw, Hf).translate((0, 20 + tw / 2, tb + Hf / 2))
w1 = d["window1"].value
for zc_, hh in ((tb + Hf * 0.70, Hf * 0.22), (tb + Hf * 0.38, Hf * 0.26)):
    frame = frame.cut(cq.Workplane("XY").box(w1, tw + 10, hh).edges("|Y").fillet(8).translate((0, 20 + tw / 2, zc_)))
# two pairs of triangular side gussets with triangular lightening holes
part_s = base.union(frame)
for sx in (-1, 1):
    for xo in (Wf / 2 - tw / 2, Wf / 2 + 28):
        x = sx * xo
        tri = (cq.Workplane("YZ").polyline([(20, tb), (20 + Gd, tb), (20, tb + Hf)]).close().extrude(tw)
               .translate((x - tw / 2, 0, 0)))
        cut = (cq.Workplane("YZ").polyline([(38, tb + 18), (20 + Gd * 0.62, tb + 18), (38, tb + Hf * 0.62)]).close()
               .extrude(tw + 2).translate((x - tw / 2 - 1, 0, 0)))
        part_s = part_s.union(tri.cut(cut))
# rear web (leaning) with round lightening holes, and a top flange strip with holes
rear = (cq.Workplane("XZ").center(0, tb + Hf * 0.75).rect(Wb * 0.85, Hf * 0.5).extrude(-tw)
        .rotate((0, 0, tb + Hf * 0.5), (1, 0, tb + Hf * 0.5), -12).translate((0, 20 + Gd * 0.55, 0)))
nb = int(d["back_holes"].value)
rear = rear.cut(cq.Workplane("XZ").pushPoints([(-Wb * 0.3 + i * Wb * 0.6 / (nb - 1), tb + Hf * 0.75) for i in range(nb)])
                .circle(d["back_hole_d"].value / 2).extrude(-tw - 40, both=True)
                .rotate((0, 0, tb + Hf * 0.5), (1, 0, tb + Hf * 0.5), -12).translate((0, 20 + Gd * 0.55, 0)))
part_s = part_s.union(rear)
top = cq.Workplane("XY").box(Wb * 0.95, 30, tb).translate((0, 20 + Gd * 0.55 + 18, tb + Hf - tb / 2 + 2))
top = top.cut(cq.Workplane("XY").pushPoints([(-Wb * 0.42 + i * Wb * 0.84 / 5, 20 + Gd * 0.55 + 22) for i in range(6)])
              .circle(hole / 2).extrude(30).translate((0, 0, tb + Hf - 20)))
part_s = part_s.union(top)

part = Part(
    slug="esa-rpd-titanium-demonstrators-norsk",
    name="Norsk Titanium RPD Ti-6Al-4V space demonstrator bracket (ESA GSTP), as machined",
    catalog_id="esa-rpd-titanium-demonstrators-norsk",
    material="Ti-6Al-4V",
    process="DED-wire-plasma (RPD)",
    grade="D",
    grade_reason="the layout (base flange, windowed front frame, triangular gussets, rear web with round holes, top "
                 "flange) is read off the one photo in S1, but nothing in it has a known size: the scale comes from "
                 "reading the flange holes as M6 clearance, so every dimension carries about +-30 %.",
    sources=S,
    dims=d,
    plausible=["overall scale (from the assumed hole size)", "the rear web's lean and the top flange", "hidden faces"],
    pins_down=["a machined RPD titanium demonstrator bracket from ESA's GSTP contract with Norsk Titanium, published "
               "2022-04-08 (S1)", "layout: base flange with a row of holes and a central cutout, a front frame with two "
               "rounded windows, triangular gussets with triangular cut-outs, a rear web with four round holes (S1 photo)"],
    still_guessed=["all dimensions", "what the bracket mounts (not stated)", "wall thicknesses and hole sizes",
                   "the deposition preform before machining"],
    min_wall=d["web_t"].value,
    min_hole=hole,
    section_axis="x",
    view=(1.0, -1.3, 0.8),
    role="Demonstrator part from an ESA General Support Technology Programme contract in which Norsk Titanium worked "
         "toward qualifying its Rapid Plasma Deposition (wire-fed plasma-arc DED) titanium process for space: a "
         "near-net RPD Ti-6Al-4V preform machined into a bracket-type structural fitting, showing the process's "
         "potential for space structures (S1).",
    method="""
1. S1 gives no part names or sizes; its photo shows one machined demonstrator bracket.
2. The base-flange holes are read as M6 clearance (6.6 mm), which scales the photo to about 0.47 mm/px and the base
   to about 400 mm; every other dimension is a proportion read off the photo (foreshortened), so all carry +-30 %.
3. The layout (base, windowed frame, gussets, rear web, top flange) follows the photo; hidden faces are plausible.
""",
    section_suggestion="one triangular gusset with its cut-out and a strip of base, 100 mm long and 11 mm thick, "
                       "lying flat on the T3 plate",
    print_note="""
At about 400 x 230 x 210 mm the bracket is about 0.05x on FT-1. RPD is a wire-plasma DED process with a machined
finish, so the useful FT-1 print is a geometry check of one gusset-and-web corner (5 mm webs, triangular cut-out,
filleted window corner) at full size on the T3 plate.
""",
)

if __name__ == "__main__":
    finish(part, part_s, HERE, tol=0.08, angtol=0.2)
