"""3D-printed tungsten photon minibeam collimator (Royal Marsden / ICR; Carver et al., Phys Med Biol 2024). Only the
abstract is public, so this is a grade D model: a slit-array tungsten block of a typical minibeam design.
Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design and characterisation of a minibeam collimator utilising Monte Carlo simulation and a clinical "
           "linear accelerator", "Carver A, Baker C, Dumbill J, Horton J, Green S (Phys Med Biol)", "2024",
           "https://doi.org/10.1088/1361-6560/ad4d52", "copyrighted, cited only",
           "abstract only: a 3D printed tungsten minibeam collimator for peak-to-valley dose ratios of 7-10 with a 1 MV "
           "bremsstrahlung photon beam; measured on an Elekta VersaHD (6 MV unflattened) and an orthovoltage unit; "
           "design from a Monte Carlo study of slit designs. No dimensions in the abstract"),
    Source("S2", "21 CFR 892.5710 Radiation therapy beam-shaping block", "eCFR / US FDA", "2025",
           "https://www.ecfr.gov/current/title-21/section-892.5710", "US-gov public domain", "classification (Class II)"),
]
d = {
    "slit_w": Dim(0.5, "est.: minibeam widths are 0.3-0.7 mm; 0.5 mm is typical of minibeam collimators", "+-0.2 mm"),
    "pitch": Dim(1.5, "est.: a center-to-center spacing of 3 slit widths is typical of minibeam designs", "+-0.5 mm"),
    "thickness": Dim(40.0, "est.: enough tungsten to attenuate a 1-6 MV beam in the valleys; a Monte Carlo PVDR design "
                           "would use 3-5 cm", "+-30 %"),
    "field": Dim(50.0, "est.: slit field width, a small-animal / 5 cm field", "+-40 %"),
    "frame_w": Dim(8.0, "est.: solid frame carrying the lamellae and the mounting holes", "+-50 %"),
    "block_y": Dim(60.0, "est.: slit length, lamella depth along the slit", "+-40 %"),
    "mount_d": Dim(4.0, "est.: mounting hole diameter in the frame", "+-50 %"),
}
v = lambda k: float(d[k].value)
sw, p, T, F, fw, Ly = (v(k) for k in ("slit_w", "pitch", "thickness", "field", "frame_w", "block_y"))
Lx = F + 2 * fw
body = cq.Workplane("XY").box(Lx, Ly, T, centered=(True, True, False))
n = int(F / p)
slits = []
x0 = -(n - 1) * p / 2
for i in range(n):
    slits.append(cq.Workplane("XY").center(x0 + i * p, 0).rect(sw, Ly - 2 * fw).extrude(T))
cutter = slits[0]
for s in slits[1:]:
    cutter = cutter.union(s)
body = body.cut(cutter)
for sx in (-1, 1):
    for sy in (-1, 1):
        body = body.cut(cq.Workplane("XY").center(sx * (Lx / 2 - fw / 2), sy * (Ly / 2 - fw / 2))
                        .circle(v("mount_d") / 2).extrude(T))
part = Part(
    slug="royal-marsden-3d-printed-tungsten-photon-minibeam-collimator",
    name=f"3D-printed tungsten photon minibeam collimator ({n} slits of 0.5 mm, Royal Marsden / ICR; typical-design model)",
    catalog_id="royal-marsden-3d-printed-tungsten-photon-minibeam-collimator", material="W", process="LPBF",
    grade="D",
    grade_reason="S1's abstract names the device (a 3D printed tungsten minibeam collimator, PVDR design target 7-10) "
                 "but gives no dimensions; the full text is paywalled. Slit width, pitch, thickness, field and frame "
                 "are estimated from typical minibeam designs.",
    sources=S, dims=d,
    plausible=["parallel slits (not focused or pinholes) in a rectangular frame", "0.5 mm slits at 1.5 mm pitch",
               "40 mm thickness", "four mounting holes (none known)", f"{n} slits"],
    pins_down=["tungsten, 3D printed, a minibeam collimator for a clinical linac and orthovoltage unit (S1)"],
    still_guessed=["slit width, pitch, count, thickness and outer size", "whether slits or holes", "mounting features"],
    min_wall=p - sw, min_hole=sw, section_axis="y", view=(1, -1.1, 0.9),
    role="A spatially fractionating collimator: it cuts a clinical beam into thin parallel minibeams so the dose in "
         "the skin or normal tissue alternates between peaks and valleys, which tissue tolerates better. Printed in "
         "tungsten, it can be made quickly for a research beam line.",
    method="""
1. S1's abstract gives the device type only.
2. A 66 x 60 x 40 mm tungsten block is drawn with 33 parallel 0.5 mm through-slits at 1.5 mm pitch inside an 8 mm solid
   frame (so the 1.0 mm lamellae stay joined), with four mounting holes. All sizes are estimates.
""",
    section_suggestion="the whole collimator reduced to 11 mm thickness (66 x 60 x 11 mm), slits vertical, on the T3 plate",
    print_note="""
At 66 x 60 x 40 mm it exceeds the T3 plate's 47 mm depth and 11 mm height. Print a 66 x 40 x 11 mm cut with slits
vertical: the 1.0 mm lamellae stand 11 mm tall, and the 0.5 mm slits are narrower than FT-1's 0.8 mm 'near the
limit' hole line, so powder may sinter into them. Treat it as a hard test. 316L stands in for tungsten.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.2)
