"""AECC 'minimalist lightweight' micro turbojet for target drones, mostly additively manufactured (160 kgf thrust class;
flights 2025). Reconstruction for issue 430: grade D. The model is the engine's static printed structure as one
solid: casing with intake struts, an integral diffuser vane ring, the shaft tunnel, an integral nozzle-guide-vane
ring and the exhaust cone, sized for the stated thrust class. Every number is a Dim with its source.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Chinese 3D printed turbojet engine offers new power option for military drones", "South China "
           "Morning Post", "2025", "https://scmp.com/news/china/science/article/3332792/chinese-3d-printed-turbojet-engine-offers-new-power-option-military-drones",
           "copyrighted, cited only", "the catalog row: flight on a target drone, 30 min to 6,000 m at Mach 0.75"),
    Source("S2", "China's 3D-printed micro turbojet engine completes flight test (Xinhua)", "China Daily", "2025-11-14",
           "https://www.chinadaily.com.cn/a/202511/14/WS69168e89a310d6866eb297a0.html", "copyrighted, cited only",
           "160 kg thrust class; all rotating parts and components making up over three quarters of the engine's "
           "weight are 3D printed; 30 min flight to 6,000 m at Mach 0.75 (search summary)"),
    Source("S3", "A 3D printed micro turbojet takes to the skies in China", "3Dnatives", "2025-07",
           "https://www.3dnatives.com/en/a-3d-printed-micro-turbojet-takes-to-the-skies-in-china-100720254/",
           "copyrighted, cited only",
           "'Minimalist Lightweight Micro Turbojet', maiden flight in Inner Mongolia to 4,000 m, maximum thrust 160 kg, "
           "topology optimization used; process and material not disclosed"),
    Source("S4", "PBS TJ150 jet engine (reference engine of the same thrust class)", "PBS Aerospace", "c. 2024",
           "https://www.pbs.cz/en/Aerospace/Aircraft-Engines/Jet-Engine-PBS-TJ150", "copyrighted, cited only",
           "class reference only: 1,500 N, 272 mm outer diameter, 520 to 636 mm long and 17.1 to 19.6 kg depending on "
           "variant (PBS pages and data sheet, via search summary)"),
]
EST = "est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value"
d = {
    "thrust": Dim(1569, "S2, S3 (stated): 160 kgf thrust class", "", unit="N"),
    "printed_share": Dim(0.75, "S2 (stated): over three quarters of the weight printed, incl. all rotating parts", "",
                         unit="-"),
    "case_od": Dim(270.0, "est.: same class as the PBS TJ150 (S4, 272 mm)", "+-20 %"),
    "length": Dim(620.0, EST + "; the PBS TJ150 (S4) is 520 to 636 mm long", "+-25 %"),
    "wall": Dim(1.5, EST + "; printed nickel-alloy casing wall", "+-0.5"),
    "inlet_hub_d": Dim(70.0, EST + "; front bearing housing", "+-25 %"),
    "n_inlet_struts": Dim(4, EST, "", unit="-"),
    "diff_r_in": Dim(92.0, EST + "; diffuser vane ring inner radius (compressor tip about 85 mm)", "+-20 %"),
    "n_diff_vanes": Dim(23, EST, "", unit="-"),
    "vane_t": Dim(1.6, EST, "+-0.5"),
    "tunnel_d": Dim(64.0, EST + "; shaft tunnel", "+-25 %"),
    "ngv_r_in": Dim(62.0, EST + "; nozzle guide vanes, turbine tip about 100 mm radius", "+-20 %"),
    "ngv_r_out": Dim(102.0, EST, "+-20 %"),
    "n_ngv": Dim(17, EST, "", unit="-"),
    "nozzle_exit_d": Dim(190.0, EST, "+-20 %"),
}
v = lambda k: float(d[k].value)


def turbojet_static(dd):
    R, Lt, t = dd["case_od"] / 2, dd["length"], dd["wall"]
    # casing: revolve a closed wall profile (x axial, r radial) about the x axis; bellmouth lip at the front
    rx = dd["nozzle_exit_d"] / 2
    outer = [(0, R + 6), (8, R + 2), (20, R), (Lt * 0.72, R), (Lt, rx)]
    inner = [(Lt, rx - t), (Lt * 0.72, R - t), (20, R - t), (8, R - t - 3), (0, R + 6 - t * 2)]
    prof = outer + inner
    case = (cq.Workplane("XY").polyline([(x, r) for x, r in prof]).close()
            .revolve(360, (0, 0, 0), (1, 0, 0)))
    parts = [case]
    # clip region for vanes and struts: the gas path inside the casing's inner surface, plus 0.5 t into the wall
    clip_pts = [(-1, 0), (-1, R + 6 - t * 1.5), (8, R - t * 0.5 - 3), (20, R - t * 0.5), (Lt * 0.72, R - t * 0.5),
                (Lt + 1, rx - t * 0.5), (Lt + 1, 0)]
    clip = cq.Workplane("XY").polyline(clip_pts).close().revolve(360, (0, 0, 0), (1, 0, 0))
    # intake: front bearing hub with radial struts
    hub_r = dd["inlet_hub_d"] / 2
    parts.append(cq.Workplane("YZ").circle(hub_r).circle(hub_r - 3 * t).extrude(60).translate((15, 0, 0)))
    n = int(dd["n_inlet_struts"])
    for i in range(n):
        a = 360.0 / n * i + 45
        s_ = cq.Workplane("XY").box(30, 4.0, R - hub_r + 2, centered=(False, True, False)).translate((25, 0, hub_r - 1))
        parts.append(s_.rotate((0, 0, 0), (1, 0, 0), a).intersect(clip))
    # diffuser vane ring behind the compressor: inclined flat vanes between a backplate ring and the casing
    x0, x1 = 110.0, 150.0
    ri = dd["diff_r_in"]
    parts.append(cq.Workplane("YZ").circle(ri + 2).circle(ri - 2 * t).extrude(x1 - x0).translate((x0, 0, 0)))
    for i in range(int(dd["n_diff_vanes"])):
        a = 360.0 / dd["n_diff_vanes"] * i
        vane = (cq.Workplane("XY").box(x1 - x0, dd["vane_t"], R - ri + 1, centered=(False, True, False))
                .rotate((0, 0, 0), (0, 0, 1), 25).translate((x0, 0, ri)))
        parts.append(vane.rotate((0, 0, 0), (1, 0, 0), a).intersect(clip))
    # shaft tunnel from the diffuser ring to the NGV ring
    tr = dd["tunnel_d"] / 2
    parts.append(cq.Workplane("YZ").circle(tr).circle(tr - 2 * t).extrude(300).translate((x1 - 10, 0, 0)))
    parts.append(cq.Workplane("YZ").circle(ri).circle(tr - 2).extrude(3 * t).translate((x1 - 3 * t, 0, 0)))
    # NGV ring
    g0, g1 = 440.0, 466.0
    gi, go = dd["ngv_r_in"], dd["ngv_r_out"]
    parts.append(cq.Workplane("YZ").circle(gi).circle(tr - 2).extrude(g1 - g0).translate((g0, 0, 0)))
    parts.append(cq.Workplane("YZ").circle(go + 2 * t).circle(go).extrude(g1 - g0).translate((g0, 0, 0)))
    parts.append(cq.Workplane("YZ").circle(R - t + 0.5).circle(go).extrude(3 * t).translate((g0 - 3 * t, 0, 0)))
    for i in range(int(dd["n_ngv"])):
        a = 360.0 / dd["n_ngv"] * i
        vane = (cq.Workplane("XY").box(g1 - g0, dd["vane_t"] * 1.5, go - gi + 1, centered=(False, True, False))
                .rotate((0, 0, 0), (0, 0, 1), 40).translate((g0, 0, gi - 0.5)))
        vane = vane.intersect(cq.Workplane("YZ").circle(go + t).extrude(Lt))
        parts.append(vane.rotate((0, 0, 0), (1, 0, 0), a))
    # exhaust cone on four struts
    cone = (cq.Workplane("XY").polyline([(480, 0), (480, gi - 4), (Lt - 30, 6), (Lt - 30, 0)]).close()
            .revolve(360, (0, 0, 0), (1, 0, 0)))
    cone = cone.cut(cq.Workplane("XY").polyline([(479, 0), (479, gi - 4 - 2 * t), (Lt - 34, 3), (Lt - 34, 0)]).close()
                    .revolve(360, (0, 0, 0), (1, 0, 0)))
    parts.append(cone)
    for i in range(4):
        a = 90.0 * i + 45
        st = cq.Workplane("XY").box(24, 3.0, R - 20, centered=(False, True, False)).translate((490, 0, 25))
        parts.append(st.rotate((0, 0, 0), (1, 0, 0), a).intersect(clip))
    body = parts[0]
    for p in parts[1:]:
        body = body.union(p)
    return body


body = turbojet_static({k: float(x.value) for k, x in d.items()})

part = Part(
    slug="aecc-3d-printed-turbojet-drone",
    name="AECC minimalist lightweight micro turbojet, 160 kgf class, mostly printed (static structure)",
    catalog_id="aecc-3d-printed-turbojet-drone",
    material="IN718",
    process="metal AM (process not disclosed; LPBF assumed)",
    grade="D",
    grade_reason="only the thrust class (160 kgf), the printed share (all rotating parts and over 3/4 of the weight) "
                 "and flight data are published (S2, S3); the engine is drawn as a generic single-spool turbojet "
                 "of that class, sized from a commercial engine of the same thrust (S4).",
    sources=S,
    dims=d,
    plausible=["the whole layout: bellmouth casing, four intake struts and front bearing hub, 23-vane diffuser ring, "
               "shaft tunnel, 17-vane nozzle-guide-vane ring, exhaust cone on four struts",
               "IN718 and LPBF: AECC has not disclosed the process or the alloy (S3)",
               "the rotating parts (compressor wheel, turbine wheel, shaft), which S2 says are printed, are not drawn"],
    pins_down=["160 kgf thrust class (S2, S3)", "over 3/4 of the engine's weight printed, including every rotating "
               "part (S2)", "topology optimization used (S3)"],
    still_guessed=["every dimension (about 270 mm x 620 mm, from the PBS TJ150's class)", "the compressor type and "
                   "stage counts", "alloys",
                   "wall and ring thicknesses: the drawn static structure is 1.89 L, 15.5 kg in IN718, against 17 to "
                   "20 kg for a whole 1.5 kN engine (S4), so the real printed walls are likely thinner or partly "
                   "lighter alloys"],
    min_wall=v("wall"), min_hole=None,
    section_axis="y", section_at=0.0, view=(-0.8, -1.2, 0.6),
    role="A small expendable-class turbojet for target drones (and, AECC suggests, other military drones), developed "
         "by the Aero Engine Corporation of China with most of its mass printed: all rotating parts and components "
         "making up over three quarters of its weight (S2). It first flew in Inner Mongolia to 4,000 m in mid-2025 (S3) "
         "and later powered a target drone for 30 minutes at 6,000 m and Mach 0.75 (S1, S2).",
    method="""
1. The sources give the thrust class (160 kgf, about 1.57 kN), the printed share and flight data, and say topology
   optimization was used; no dimension, process or alloy is public.
2. The engine is drawn as the static printed structure of a generic single-spool centrifugal turbojet of that class:
   270 mm casing (like the 1.5 kN PBS TJ150, S4), 620 mm long, 1.5 mm walls, a 23-vane diffuser ring, a 17-vane
   nozzle-guide-vane ring, intake and exhaust struts, all one solid as a printed casing could be.
3. The rotating parts are left out (they would be separate solids). Treat the model as the right class of part.
""",
    section_suggestion="one sector of the diffuser vane ring (about 40 mm axial, 3 vanes) or an 11 mm ring slice through "
                       "the NGVs, both full size on the T3 plate",
    print_note="""
At about 280 x 280 x 620 mm the engine is far beyond FT-1. Print a full-size 11 mm-tall sector of a vane ring (vanes
1.6 to 2.4 mm thick between 1.5 mm walls) on the T3 plate to test thin-vane quality; a whole engine at FT-1 scale
would make every wall sub-resolution.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.2, angtol=0.25)
