"""Alloyed 300 N, 3 kg drone turbojet (UK; designed and bench-tested 2025, deliveries 2026). Reconstruction for issue
430: grade D. The model is the engine's static structure as one printable solid (casing with intake struts, an
integral diffuser vane ring, shaft tunnel, an integral nozzle-guide-vane ring and exhaust cone), sized for the
stated thrust and mass. Every number is a Dim with its source. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "U.K. startup eyes faster design and production process for turbojet drone engines",
           "Aerospace America (AIAA)", "2026-10-22",
           "https://aerospaceamerica.aiaa.org/u-k-startup-eyes-faster-design-production-process-for-turbojet-drone-engines/",
           "copyrighted, cited only",
           "3 kg, 300 N engine with a compressor, combustion chamber and turbine, ramping to higher-rate production; "
           "1,100 N variant in testing; digital modeling, 3D printing and CNC machining; proprietary aluminum, "
           "nickel, niobium and magnesium alloys; first engine fired within 10 weeks in early 2025; deliveries began "
           "2026; flight tests from an airfield near Oxford; MGI Engineering's SkyShark drone (2.5 m) is a customer"),
]
EST = "est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value"
d = {
    "thrust": Dim(300, "S1 (stated)", "", unit="N"),
    "mass": Dim(3.0, "S1 (stated): whole engine", "", unit="kg"),
    "case_od": Dim(132.0, EST, "+-15 %"),
    "length": Dim(350.0, EST, "+-20 %"),
    "wall": Dim(0.8, "est.: thin printed casing wall consistent with a 3 kg engine (see method)", "+-0.3"),
    "inlet_hub_d": Dim(36.0, EST + "; front bearing housing", "+-25 %"),
    "n_inlet_struts": Dim(4, EST, "", unit="-"),
    "diff_r_in": Dim(46.0, EST + "; diffuser vane ring inner radius (compressor tip about 42 mm)", "+-20 %"),
    "n_diff_vanes": Dim(19, EST, "", unit="-"),
    "vane_t": Dim(1.0, EST, "+-0.3"),
    "tunnel_d": Dim(32.0, EST + "; shaft tunnel", "+-25 %"),
    "ngv_r_in": Dim(30.0, EST, "+-20 %"),
    "ngv_r_out": Dim(50.0, EST + "; turbine tip about 49 mm radius", "+-20 %"),
    "n_ngv": Dim(15, EST, "", unit="-"),
    "nozzle_exit_d": Dim(92.0, EST, "+-20 %"),
}
v = lambda k: float(d[k].value)

def turbojet_static(dd, cq):
    """Static printed structure of a small single-spool turbojet as one solid: bellmouth casing, intake struts and
    front bearing hub, diffuser vane ring, shaft tunnel, nozzle-guide-vane ring, exhaust cone on struts.
    Axial stations are fractions of the length; all sizes come from dd (mm)."""
    R, Lt, t = dd["case_od"] / 2, dd["length"], dd["wall"]
    rx = dd["nozzle_exit_d"] / 2
    lip = 0.022 * Lt
    outer = [(0, R + 0.045 * R), (0.6 * lip, R + 0.015 * R), (1.5 * lip, R), (Lt * 0.72, R), (Lt, rx)]
    inner = [(Lt, rx - t), (Lt * 0.72, R - t), (1.5 * lip, R - t), (0.6 * lip, R - t - 0.02 * R), (0, R + 0.045 * R - 2 * t)]
    case = cq.Workplane("XY").polyline(outer + inner).close().revolve(360, (0, 0, 0), (1, 0, 0))
    parts = [case]
    clip_pts = [(-1, 0), (-1, R + 0.045 * R - 1.5 * t), (0.6 * lip, R - 0.5 * t - 0.02 * R), (1.5 * lip, R - 0.5 * t),
                (Lt * 0.72, R - 0.5 * t), (Lt + 1, rx - 0.5 * t), (Lt + 1, 0)]
    clip = cq.Workplane("XY").polyline(clip_pts).close().revolve(360, (0, 0, 0), (1, 0, 0))
    hub_r = dd["inlet_hub_d"] / 2
    parts.append(cq.Workplane("YZ").circle(hub_r).circle(hub_r - 3 * t).extrude(0.10 * Lt).translate((0.025 * Lt, 0, 0)))
    n = int(dd["n_inlet_struts"])
    sw = max(2.0 * t, 0.012 * R * 2)
    for i in range(n):
        a = 360.0 / n * i + 45
        s_ = (cq.Workplane("XY").box(0.05 * Lt, sw, R - hub_r + 2, centered=(False, True, False))
              .translate((0.04 * Lt, 0, hub_r - 1)))
        parts.append(s_.rotate((0, 0, 0), (1, 0, 0), a).intersect(clip))
    x0, x1 = 0.18 * Lt, 0.24 * Lt
    ri = dd["diff_r_in"]
    parts.append(cq.Workplane("YZ").circle(ri + 2).circle(ri - 2 * t).extrude(x1 - x0).translate((x0, 0, 0)))
    for i in range(int(dd["n_diff_vanes"])):
        a = 360.0 / dd["n_diff_vanes"] * i
        vane = (cq.Workplane("XY").box(x1 - x0, dd["vane_t"], R - ri + 1, centered=(False, True, False))
                .rotate((0, 0, 0), (0, 0, 1), 25).translate((x0, 0, ri)))
        parts.append(vane.rotate((0, 0, 0), (1, 0, 0), a).intersect(clip))
    tr = dd["tunnel_d"] / 2
    g0, g1 = 0.71 * Lt, 0.75 * Lt
    parts.append(cq.Workplane("YZ").circle(tr).circle(tr - 2 * t).extrude(g1 - x1 + 2).translate((x1 - 2, 0, 0)))
    parts.append(cq.Workplane("YZ").circle(ri).circle(tr - 2 * t + 0.5).extrude(3 * t).translate((x1 - 3 * t, 0, 0)))
    gi, go = dd["ngv_r_in"], dd["ngv_r_out"]
    parts.append(cq.Workplane("YZ").circle(gi).circle(tr - 2 * t + 0.5).extrude(g1 - g0).translate((g0, 0, 0)))
    parts.append(cq.Workplane("YZ").circle(go + 2 * t).circle(go).extrude(g1 - g0).translate((g0, 0, 0)))
    parts.append(cq.Workplane("YZ").circle(R - t + 0.3).circle(go).extrude(3 * t).translate((g0 - 3 * t, 0, 0)))
    for i in range(int(dd["n_ngv"])):
        a = 360.0 / dd["n_ngv"] * i
        vane = (cq.Workplane("XY").box(g1 - g0, dd["vane_t"] * 1.5, go - gi + 1, centered=(False, True, False))
                .rotate((0, 0, 0), (0, 0, 1), 40).translate((g0, 0, gi - 0.5)))
        vane = vane.intersect(cq.Workplane("YZ").circle(go + t).extrude(Lt))
        parts.append(vane.rotate((0, 0, 0), (1, 0, 0), a))
    c0 = 0.775 * Lt
    cone = (cq.Workplane("XY").polyline([(c0, 0), (c0, gi - 0.06 * gi), (Lt - 0.05 * Lt, 0.1 * gi), (Lt - 0.05 * Lt, 0)])
            .close().revolve(360, (0, 0, 0), (1, 0, 0)))
    cone = cone.cut(cq.Workplane("XY").polyline([(c0 - 1, 0), (c0 - 1, gi - 0.06 * gi - 2 * t),
                                                 (Lt - 0.055 * Lt, 0.05 * gi), (Lt - 0.055 * Lt, 0)])
                    .close().revolve(360, (0, 0, 0), (1, 0, 0)))
    parts.append(cone)
    for i in range(4):
        a = 90.0 * i + 45
        st = (cq.Workplane("XY").box(0.04 * Lt, max(2 * t, 2.0), R, centered=(False, True, False))
              .translate((c0 + 0.015 * Lt, 0, 0.3 * gi)))
        parts.append(st.rotate((0, 0, 0), (1, 0, 0), a).intersect(clip))
    body = parts[0]
    for p in parts[1:]:
        body = body.union(p)
    return body

body = turbojet_static({k: float(x.value) for k, x in d.items()}, cq)

part = Part(
    slug="alloyed-300n-turbojet",
    name="Alloyed 300 N, 3 kg drone turbojet (static structure as one printable solid)",
    catalog_id="alloyed-300n-turbojet",
    material="IN718",
    process="LPBF (not stated; 3D printing plus CNC machining)",
    grade="D",
    grade_reason="only thrust (300 N), mass (3 kg), the engine's sections and the production route (3D printing plus "
                 "CNC machining) are published (S1); the casing, vane rings and their sizes are a generic turbojet of "
                 "that class.",
    sources=S,
    dims=d,
    plausible=["the layout and every size: 132 mm x 350 mm casing with 0.8 mm walls, 4 intake struts, a 19-vane "
               "diffuser ring, a 15-vane NGV ring, exhaust cone on 4 struts",
               "which parts are printed: S1 does not say; a one-piece casing with integral vane rings is drawn as the "
               "kind of part a printed small turbojet consolidates",
               "IN718: Alloyed develops its own alloys (S1); the hot-section alloy is not named"],
    pins_down=["300 N thrust and 3 kg mass (S1)", "compressor, combustion chamber and turbine; printed and CNC-machined "
               "parts (S1)"],
    still_guessed=["every dimension", "the combustor (not drawn) and the rotating parts (not drawn)", "alloys"],
    min_wall=v("wall"), min_hole=None,
    section_axis="y", section_at=0.0, view=(-0.8, -1.2, 0.6),
    role="A small turbojet for 2.5 m-class drones (MGI Engineering's SkyShark among the customers), made by the UK "
         "startup Alloyed with its own digital design and alloy work, 3D printing and CNC machining. The 300 N, 3 kg "
         "engine was designed and bench-tested in 2025, flight-tested from an airfield near Oxford and began "
         "deliveries in 2026, with a 1,100 N variant in testing (S1).",
    method="""
1. S1 gives thrust (300 N) and mass (3 kg) and names the compressor, combustion chamber and turbine, plus the route
   (3D printing and CNC machining); nothing is dimensioned.
2. The static structure of a generic 300 N single-spool centrifugal turbojet is drawn as one solid: a 132 mm casing
   350 mm long, 0.8 mm walls, intake struts and bearing hub, a diffuser vane ring, the shaft tunnel, an NGV ring and
   an exhaust cone, with the same layout as the AECC 160 kgf reconstruction (catalog row
   aecc-3d-printed-turbojet-drone) scaled to this class.
3. Mass check: the drawn static structure is 272 cm3, 2.2 kg in IN718, which would leave too little of the stated
   3 kg for the rotor, combustor and accessories; the real cold-section casing is probably aluminum (Alloyed works
   with aluminum alloys, S1) or thinner, so treat the walls as upper bounds.
""",
    section_suggestion="an 11 mm ring slice through the diffuser vane ring (132 mm across) does not fit the 108 mm T3 "
                       "plate; print a 60-degree sector of it, or the NGV ring (about 104 mm across) as a ring slice",
    print_note="""
At about 138 x 138 x 350 mm the structure is larger than FT-1's beds. The NGV ring (about 104 mm across, 14 mm deep)
nearly fits the T3 plate as an 11 mm slice; a 60-degree sector of the diffuser ring fits easily. Both test 1.0 to
1.5 mm vanes and 0.8 mm walls at full size.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.1, angtol=0.25)
