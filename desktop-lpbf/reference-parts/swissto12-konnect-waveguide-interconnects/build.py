"""SWISSto12 waveguide signal interconnects for the Eutelsat Konnect VHTS payload: a printed, bent and twisted-free
waveguide run with a flange at each end (aluminum). Product dimensions are not published; plausible WR-42 S-bend.
Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402


# ---- waveguide helpers (H-plane polylines in the XY plane, guide height b along Z) -------------------------------
def _seg(p, q, w, h, z0):
    L = math.dist(p, q)
    ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    bx = cq.Workplane("XY").box(L, w, h, centered=(False, True, False)).translate((0, 0, z0))
    return bx.rotate((0, 0, 0), (0, 0, 1), ang).translate((p[0], p[1], 0))


def guide_path(pts, w, h, z0=0.0):
    """Union of rectangular segments w wide (in XY) and h tall (Z), with round fills at the joints."""
    sol = None
    for p, q in zip(pts[:-1], pts[1:]):
        s = _seg(p, q, w, h, z0)
        sol = s if sol is None else sol.union(s)
    for p in pts[1:-1]:
        sol = sol.union(cq.Workplane("XY").workplane(offset=z0).center(*p).circle(w / 2).extrude(h))
    return sol


def flange(center, ang_deg, size, thk, hole_d, hole_off, z_mid):
    f = cq.Workplane("XY").box(thk, size, size).translate((-thk / 2, 0, 0))
    f = f.cut(cq.Workplane("YZ").pushPoints([(hole_off, hole_off), (-hole_off, hole_off), (hole_off, -hole_off), (-hole_off, -hole_off)])
              .circle(hole_d / 2).extrude(-thk * 2).translate((thk, 0, 0)))
    return f.rotate((0, 0, 0), (0, 0, 1), ang_deg).translate((center[0], center[1], z_mid))

S = [
    Source("S1", "SWISSto12 delivers 3D printed waveguide signal interconnects for Eutelsat Konnect VHTS program",
           "3D Printing Industry", "2021", "https://3dprintingindustry.com/news/swissto12-delivers-3d-printed-waveguide-signal-interconnects-for-eutelsat-konnect-vhts-program-177577/",
           "copyrighted, cited only (no images used)", "printed waveguide interconnects supplied for the Konnect payload"),
    Source("S2", "WR-42 rectangular waveguide, standard inner size 10.668 x 4.318 mm", "industry standard", "n/a",
           "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)", "standard dimensions (cited only)",
           "inner cross-section assumed (K/Ka band)"),
]
d = {
    "wr_a": Dim(10.668, "WR-42 inner width (standard); band of the real part not stated", "assumed"),
    "wr_b": Dim(4.318, "WR-42 inner height (standard)", "assumed"),
    "wall": Dim(1.0, "plausible printed wall", "+-0.4"),
    "span_x": Dim(90.0, "plausible: end-to-end length of one interconnect", "+-30"),
    "offset_y": Dim(30.0, "plausible: lateral offset of the two flanges (a double bend)", "+-15"),
    "flange": Dim(19.0, "assumed WR-42 flange (UG-595/U-class), about 19 mm square, 4 holes", "assumed"),
    "flange_thk": Dim(3.0, "assumed", "+-1"),
}
a, b, w = d["wr_a"].value, d["wr_b"].value, d["wall"].value
X, Y = d["span_x"].value, d["offset_y"].value
fs, ft = d["flange"].value, d["flange_thk"].value
z0 = w + 2.0
pts = [(0, 0), (X * 0.3, 0), (X * 0.7, Y), (X, Y)]
outer = guide_path(pts, a + 2 * w, b + 2 * w, z0 - w)
inner = guide_path([(-ft - 1, 0)] + pts[1:-1] + [(X + ft + 1, Y)], a, b, z0)
solid = outer.union(flange((0, 0), 0, fs, ft, 2.2, 6.0, z0 + b / 2)).union(flange((X, Y), 180, fs, ft, 2.2, 6.0, z0 + b / 2))
solid = solid.cut(inner)

part = Part(
    slug="swissto12-konnect-waveguide-interconnects",
    name="SWISSto12 Konnect waveguide interconnect (plausible WR-42 double-bend run with flanges)",
    catalog_id="swissto12-konnect-waveguide-interconnects",
    material="aluminum (assumed)", process="LPBF", grade="D",
    grade_reason="S1 shows only photos and gives no dimensions; this is a plausible double-bend WR-42 interconnect.",
    sources=S, dims=d,
    plausible=["guide size (WR-42), flange size, bend geometry, run length and offset, wall"],
    pins_down=["the part is a printed waveguide interconnect with flanges, supplied for Eutelsat Konnect VHTS (S1)"],
    still_guessed=["band, guide, geometry, material, mass"],
    min_wall=w, min_hole=b, section_axis="z", section_at=z0 + b / 2, view=(0.7, -1.2, 0.9),
    role="Short printed waveguide run linking RF equipment on a very-high-throughput satellite: a bent run replaces "
         "several straight pieces, bends and screws.",
    method="""
1. Guide assumed WR-42 (10.668 x 4.318 mm) with 19 mm square flanges and four holes (assumed).
2. Double-bend H-plane run, 90 mm long with a 30 mm sideways offset, 1 mm walls, mitered corners with round fills.
""",
    section_suggestion="the bent run without its flanges (about 90 x 41 x 6.3 mm) at full size, lying flat on the T3 plate",
    print_note=f"""
With its 19 mm flanges standing upright the part is {19:.0f} mm tall, above the 11 mm builds of the T3 plate, so it fits
only at 0.58 scale (the 4.3 mm guide becomes 2.5 mm). Better: print the bent run alone (about 90 x 41 x 6.3 mm) flat
at full size on the T3 plate, flanges left off or printed as 1 mm thin tabs. The flat roof of the 10.7 mm guide is an
overhang: use a teardrop or chamfered roof (the real parts use a rounded profile). Test powder removal from a 4 mm
bore through two bends.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
