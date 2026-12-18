"""Tip of the Imperial College (Hamlyn Centre) 3 mm wristed robotic grasper with SLM 316 links (Seneci-group IROS 2016 paper).
Stated: 3 mm shaft OD / 2.5 mm ID, 0.35 mm tendons, joint radii 10.3 and 8 mm, jaw tendon 8 mm from the jaw pivot. The link
lengths and jaw shape are scaled or estimated (the paper's figures were not available). Straight pose, non-assembly: four
separate bodies with clearance, tendon channels in each. Reconstruction for digital-alloy-lab issue 580.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design of a Smart 3D-printed Wristed Robotic Surgical Instrument with Embedded Force Sensing and Modularity",
           "Imperial College London (Hamlyn Centre), IEEE/RSJ IROS 2016", "2016", "https://doi.org/10.1109/IROS.2016.7759542",
           "copyrighted (accepted manuscript on Imperial Spiral), cited only",
           "sec. III-IV and figs. 7-8 as extracted in the catalog row: shaft OD 3 mm / ID 2.5 mm, tendons 0.35 mm, wrist tendons "
           "about 0.5 mm from the joint axis, jaw tendon about 8 mm from the jaw pivot, actuation cantilever about 0.8 mm; "
           "grasper links, tendon separator and couplings SLM stainless steel 316; ABS base by FDM"),
]
d = {
    "od": Dim(3.0, "S1 sec. III (stated): shaft OD 3 mm; the SLM tip links are sized to the shaft", "stated"),
    "tendon_d": Dim(0.35, "S1 sec. III (stated): 0.35 mm 7x7 stainless strand", "stated"),
    "channel_d": Dim(0.6, "est.: tendon channel = 0.35 mm strand plus 0.25 mm clearance for powder removal", "+-0.1 mm"),
    "channel_r": Dim(1.0, "est.: channel circle radius from the axis (1.5 mm wall minus 0.5 mm)", "+-0.2 mm"),
    "wrist_axis_off": Dim(0.5, "S1 sec. IV (stated): wrist tendons about 0.5 mm from the joint rotation axis", "+-0.1 mm"),
    "base_len": Dim(6.0, "est.: scaled from S1 fig. 8 against the 3 mm shaft", "+-1.5 mm"),
    "link_len": Dim(5.0, "est.: scaled from S1 fig. 8 against the 3 mm shaft", "+-1.5 mm"),
    "jawlink_len": Dim(5.0, "est.: body of the fixed grasper link", "+-1.5 mm"),
    "jaw_len": Dim(8.0, "est.: jaw beyond the pivot; S1 puts the jaw tendon about 8 mm from the pivot", "+-2 mm"),
    "pin_d": Dim(0.8, "est.: pivot pin", "+-0.2 mm"),
    "clevis_slot": Dim(1.2, "est.: slot for the next link's 0.9 mm tongue plus clearance", "+-0.2 mm"),
    "tongue_t": Dim(0.9, "est.: tongue thickness", "+-0.2 mm"),
    "gap": Dim(0.15, "est.: print-in-place clearance, as the Delft non-assembly grasper (0.15 mm)", "+-0.05 mm"),
}
v = lambda k: float(d[k].value)
R, cr, chr_, pin = v("od") / 2, v("channel_d") / 2, v("channel_r"), v("pin_d") / 2
slot, tg, gap = v("clevis_slot"), v("tongue_t"), v("gap")
CH = [(chr_, 0), (-chr_, 0), (0, chr_), (0, -chr_)]


def seg(z0, L, twist_deg, tongue=True, clevis=True):
    """Cylinder from z0 to z0+L with a proximal tongue (3 mm long, behind z0) and a distal clevis slot (3 mm deep)."""
    b = cq.Workplane("XY").workplane(offset=z0).circle(R).extrude(L)
    if clevis:
        b = b.cut(cq.Workplane("XY").box(slot, 2 * R + 1, 3.0, centered=(True, True, False)).translate((0, 0, z0 + L - 3.0)))
        b = b.cut(cq.Workplane("YZ").circle(pin).extrude(2 * R + 1, both=True).translate((0, 0, z0 + L - 1.5)))
    if tongue:
        t = cq.Workplane("XY").box(tg, 2.4, 3.0 - gap, centered=(True, True, False)).translate((0, 0, z0 - 3.0 + gap))
        b = b.union(t)
        b = b.cut(cq.Workplane("YZ").circle(pin).extrude(2 * R + 1, both=True).translate((0, 0, z0 - 1.5)))
    b = b.cut(cq.Workplane("XY").workplane(offset=z0 - 3.0).pushPoints(CH).circle(cr).extrude(L + 3.0))
    return b.rotate((0, 0, 0), (0, 0, 1), twist_deg)


bl, ll, jl, jw = v("base_len"), v("link_len"), v("jawlink_len"), v("jaw_len")
z = 0.0
base = seg(z, bl, 0.0, tongue=False)
z += bl + gap
link = seg(z, ll, 90.0)          # joint 2 axis turned 90 deg to joint 1
z += ll + gap
gl = seg(z, jl, 0.0, clevis=False)  # fixed grasper link, tongue into the wrist link's clevis (rotated 90 deg there)
# fixed jaw (half-round bar with 0.6 mm teeth) and the moving jaw hinge slot
fixed = (cq.Workplane("XY").workplane(offset=z + jl).center(0, -0.7).rect(2.4, 1.4).extrude(jw)
         .edges("|Z").fillet(0.2))
for i in range(int(jw / 1.0)):
    fixed = fixed.cut(cq.Workplane("XY").box(2.4, 0.3, 0.5, centered=(True, False, False)).translate((0, -0.1, z + jl + 1.0 + i * 1.0)))
gl = gl.union(cq.Workplane("XY").workplane(offset=z + jl - 0.01).circle(R).extrude(0.01 + 0.0)).union(fixed)
# moving jaw: separate body with a pivot hole, mirror of the fixed jaw, 0.15 mm above it
mj = (cq.Workplane("XY").workplane(offset=z + jl).center(0, 0.7 + gap).rect(2.4, 1.4).extrude(jw).edges("|Z").fillet(0.2))
mj = mj.cut(cq.Workplane("YZ").circle(pin).extrude(2 * R, both=True).translate((0, 0, z + jl + 1.0)))
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([base.val(), link.val(), gl.val(), mj.val()]))
for b in (base, link, gl, mj):
    assert b.val().isValid()

part = Part(
    slug="imperial-hamlyn-slm-316-wristed-grasper",
    name="SLM 316 tip of a 3 mm wristed robotic grasper (Imperial College Hamlyn Centre), straight pose",
    catalog_id="imperial-hamlyn-slm-316-wristed-grasper", material="316L", process="SLM (LPBF)",
    grade="D",
    grade_reason="Stated in S1 (via the catalog row): the 3 mm shaft OD, 0.35 mm tendons and the joint offsets. The link and jaw "
                 "lengths, tongue and clevis details, jaw teeth and channel diameters are estimates, because the figures "
                 "were not available to scale; most of the geometry is therefore estimated.",
    sources=S, dims=d,
    plausible=["link lengths", "clevis-and-tongue joints at 90 deg to each other (S1's joints are tendon-driven rolling or pin joints)",
               "0.6 mm tendon channels in four places", "fixed and moving jaws as 2.4 x 1.4 mm bars with 1 mm teeth",
               "316L for the 316 SLM stainless steel"],
    pins_down=["3 mm outer diameter links on a 3 mm / 2.5 mm shaft, 0.35 mm tendons (S1)", "SLM 316 stainless links (S1)"],
    still_guessed=["every length, the actual joint form (S1 gives radii 10.3 and 8 mm for the rolling surfaces)", "jaw profile"],
    min_wall=0.9, min_hole=v("channel_d"), section_axis="x", view=(1, -1.1, 0.8),
    role="The distal wrist and jaw of a tendon-driven 3 mm surgical instrument whose links were printed in one go, with force "
         "sensing built into the printed structure.",
    method="""
1. S1 states the 3 mm shaft OD and 0.35 mm tendons, so every link is a 3 mm cylinder with four 0.6 mm channels at 1 mm radius (est.).
2. Wrist base, wrist link and fixed grasper link are 5-6 mm each, linked by clevis slots and tongues with 0.8 mm pins, joint 2
   turned 90 deg to joint 1 (est.). A fixed jaw and a separate moving jaw 8 mm long follow, with 0.15 mm clearance.
3. Drawn straight, as four separate bodies in one file.
""",
    section_suggestion="the whole tip (about 24 mm long, 3 mm across) at full size on the D40 plate or T3",
    print_note="""
The tip is about 24 mm long and 3 mm across, so it fits the D40 and T3 beds lying flat, or the D25 sleeve standing up (15 mm tall
means a 15 mm section or a tilt). The 0.6 mm channels are below FT-1's 0.8 mm hole line (near the limit) and the 0.15 mm gaps and 0.9 mm tongues are the real
test of print-in-place resolution. Print the four bodies separately if the gaps fuse.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
