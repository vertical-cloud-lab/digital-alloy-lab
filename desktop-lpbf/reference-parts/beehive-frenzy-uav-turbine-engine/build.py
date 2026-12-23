"""Beehive Industries Frenzy 8 small turbojet (200 lbf class, additively enabled; U.S. Air Force program), the
Frenzy family's most mature engine. Reconstruction for issue 430: grade D. The model is the engine's static
structure as one printable solid (casing with intake struts, an integral diffuser vane ring, shaft tunnel, an
integral nozzle-guide-vane ring and exhaust cone) at the 8 in family diameter. Every number is a Dim with its source.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufacturing in defense: applications and implementation framework for smaller nations",
           "Journal of Manufacturing and Materials Processing 10:428", "2026", "https://doi.org/10.3390/jmmp10100428",
           "CC BY 4.0 (text only used)", "the catalog row: Frenzy low-cost turbine family, AM used extensively"),
    Source("S2", "Beehive's 100 lbf Frenzy 6 turbojet completes first engine test", "3D Printing Industry", "2025",
           "https://3dprintingindustry.com/news/beehives-100-lbf-frenzy-6-turbojet-completes-first-engine-test-256184/",
           "copyrighted, cited only",
           "Frenzy 6 (100 lbf, 80,000 rpm, first firing September 23, flight demonstration targeted for 2027) and "
           "Frenzy 8 (200 lbf, high-altitude tests at a government facility in Ohio); $29.7 million U.S. Air Force "
           "contract; production system for more than 8,000 engines a year; 'additively enabled'"),
    Source("S3", "AFA 2025: Beehive Industries brings 3D-printed engines to missile, UAV market (search summary)",
           "Janes", "2025-09",
           "https://www.janes.com/osint-insights/defence-news/defence/afa-2025-beehive-industries-brings-3d-printed-engines-to-missile-uav-market",
           "copyrighted, cited only",
           "Frenzy family: 5 to 8 in diameter, 100 to 300 lbf thrust; Frenzy 8 altitude testing to 35,000 ft "
           "simulated, incl. starts (search summary)"),
]
EST = "est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value"
d = {
    "thrust": Dim(890, "S2 (stated): 200 lbf", "", unit="N"),
    "case_od": Dim(203.0, "S3 (stated): the Frenzy family spans 5 to 8 in diameter; the Frenzy 8 is taken as 8 in", "+-10 %"),
    "length": Dim(480.0, EST + "; about 2.4 diameters, like other turbojets of the class", "+-25 %"),
    "wall": Dim(1.0, EST + "; thin printed casing wall", "+-0.4"),
    "inlet_hub_d": Dim(54.0, EST + "; front bearing housing", "+-25 %"),
    "n_inlet_struts": Dim(4, EST, "", unit="-"),
    "diff_r_in": Dim(70.0, EST + "; diffuser vane ring inner radius (compressor tip about 64 mm)", "+-20 %"),
    "n_diff_vanes": Dim(21, EST, "", unit="-"),
    "vane_t": Dim(1.2, EST, "+-0.4"),
    "tunnel_d": Dim(48.0, EST + "; shaft tunnel", "+-25 %"),
    "ngv_r_in": Dim(46.0, EST, "+-20 %"),
    "ngv_r_out": Dim(76.0, EST + "; turbine tip about 75 mm radius", "+-20 %"),
    "n_ngv": Dim(17, EST, "", unit="-"),
    "nozzle_exit_d": Dim(142.0, EST, "+-20 %"),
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
    slug="beehive-frenzy-uav-turbine-engine",
    name="Beehive Industries Frenzy 8 small turbojet, 200 lbf class (static structure as one printable solid)",
    catalog_id="beehive-frenzy-uav-turbine-engine",
    material="IN718",
    process="LPBF (not stated; 'additively enabled')",
    grade="D",
    grade_reason="only thrust (200 lbf), the family's 5 to 8 in diameter range and test facts are published (S2, "
                 "S3); the casing, vane rings and their sizes are a generic turbojet of that class at 8 in.",
    sources=S,
    dims=d,
    plausible=["the layout and every size except the 8 in diameter: 480 mm long, 1.0 mm walls, 4 intake struts, a "
               "21-vane diffuser ring, a 17-vane NGV ring, exhaust cone on 4 struts",
               "which parts are printed: not published; a one-piece casing with integral vane rings is drawn",
               "IN718 and LPBF: not published"],
    pins_down=["200 lbf thrust (Frenzy 8) and the family's 5 to 8 in diameters and 100 to 300 lbf (S2, S3)"],
    still_guessed=["length and every internal size", "the combustor and the rotating parts (not drawn)", "alloys"],
    min_wall=v("wall"), min_hole=None,
    section_axis="y", section_at=0.0, view=(-0.8, -1.2, 0.6),
    role="Low-cost, additively enabled small turbojets for swarm-class drones, cruise missiles and munitions, made by "
         "Beehive Industries under U.S. Air Force contracts. The 200 lbf Frenzy 8 passed high-altitude testing to "
         "35,000 ft simulated at a government facility in Ohio and is funded for vehicle integration, flight testing "
         "and qualification ($29.7 million, 2025); the 100 lbf Frenzy 6 first ran in September 2025 (S2, S3).",
    method="""
1. S2 and S3 give the thrust (200 lbf for the Frenzy 8) and the family's 5 to 8 in diameters; nothing else is
   dimensioned, and no printed part is named.
2. The static structure of a generic 200 lbf single-spool turbojet is drawn as one solid at 8 in (203 mm) diameter
   and 480 mm long, with the same layout as the AECC and Alloyed reconstructions (catalog rows
   aecc-3d-printed-turbojet-drone, alloyed-300n-turbojet) scaled to this class.
""",
    section_suggestion="a 60-degree sector of the diffuser vane ring, or an 11 mm slice of the NGV ring (about 156 mm "
                       "across, so a sector), full size on the T3 plate",
    print_note="""
At about 210 x 210 x 480 mm the structure is far larger than FT-1's beds; print a full-size 11 mm sector of a vane
ring (1.2 to 1.8 mm vanes, 1.0 mm walls) on the T3 plate.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.15, angtol=0.25)
