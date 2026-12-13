"""SWISSto12 waveguide signal interconnect module for the Eutelsat KONNECT VHTS payload (Thales Alenia Space,
Spacebus Neo): several waveguide runs, their flanges and a mounting bracket printed as one monolithic aluminum unit,
then electroless plated. The makers state the topology (multi-run modules with flanges, brackets and thermal
features) but no dimensions, so the guide size (WR-42), run count, routing and sizes are plausible (grade D).
Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402


# ---- waveguide helpers (H-plane polylines in the XY plane, guide height along Z) --------------------------------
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


S = [
    Source("S1", "SWISSto12 delivers 3D printed waveguide signal interconnects for Eutelsat Konnect VHTS program",
           "3D Printing Industry", "2020-10-20", "https://3dprintingindustry.com/news/swissto12-delivers-3d-printed-waveguide-signal-interconnects-for-eutelsat-konnect-vhts-program-177577/",
           "copyrighted, cited only (no images used)",
           "a 'large batch' of printed, electroless-plated waveguide signal interconnects delivered to Thales Alenia "
           "Space: 'highly dense and integrated' modules that combine multiple waveguides 'along with their flanges, "
           "mechanical brackets, and thermal features' in single monolithic units, replacing tens or hundreds of parts"),
    Source("S2", "WR-42 rectangular waveguide, standard inner size 10.668 x 4.318 mm", "industry standard", "n/a",
           "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)", "standard dimensions (cited only)",
           "inner cross-section assumed (the satellite is Ka-band; the guide size is not stated)"),
    Source("S3", "3D printed RF signal interconnects from SWISSto12 delivered to Thales Alenia Space", "Satnews",
           "2020-10-01", "https://satnews.com/2020/10/01/3d-printed-rf-signal-interconnects-from-swissto12-delivered-to-thales-alenia-space/",
           "copyrighted, cited only", "first large-scale use with TAS; 'several complex waveguide runs' integrated "
           "into 'monolithically 3D printed equipment modules' that improve the waveguide routing"),
]
d = {
    "wr_a": Dim(10.668, "WR-42 inner width (standard, S2); the guide size of the real part is not stated", "assumed"),
    "wr_b": Dim(4.318, "WR-42 inner height (standard, S2)", "assumed"),
    "wall": Dim(1.0, "plausible printed wall", "+-0.4"),
    "n_runs": Dim(4, "plausible: S1 and S3 say 'multiple' or 'several' runs per module; four drawn", "unknown",
                  unit="count"),
    "span_x": Dim(100.0, "plausible: flange-to-flange length of the module", "+-40"),
    "pitch_in": Dim(20.0, "plausible: port pitch at the entry flange (dense packing)", "+-5"),
    "pitch_out": Dim(30.0, "plausible: port pitch at the exit flange (the runs fan out)", "+-10"),
    "offset_out": Dim(20.0, "plausible: sideways offset of the exit port group", "+-15"),
    "flange_t": Dim(3.0, "plausible: thickness of the common multi-port end flange", "+-1"),
    "flange_rim": Dim(6.0, "plausible: flange margin around the outermost guide walls (room for screws)", "+-2"),
    "screw_d": Dim(2.2, "plausible: flange screw holes (M2 clearance)", "+-0.5"),
    "bracket_t": Dim(2.0, "plausible: mounting bracket web under the runs", "+-1"),
    "lug_hole": Dim(3.4, "plausible: M3 clearance holes in the bracket feet", "+-0.5"),
}
a, b, w = d["wr_a"].value, d["wr_b"].value, d["wall"].value
n = int(d["n_runs"].value)
X = d["span_x"].value
p_in, p_out, off = d["pitch_in"].value, d["pitch_out"].value, d["offset_out"].value
ft, rim = d["flange_t"].value, d["flange_rim"].value
bt = d["bracket_t"].value
z0 = bt  # guide floor (inner) sits one bracket thickness plus one wall above z = 0
zi = z0 + w
y_in = [(i - (n - 1) / 2) * p_in for i in range(n)]
y_out = [off + (i - (n - 1) / 2) * p_out for i in range(n)]
runs = [[(0, yi), (X * 0.3, yi), (X * 0.7, yo), (X, yo)] for yi, yo in zip(y_in, y_out)]

outer = None
for pts in runs:
    g = guide_path(pts, a + 2 * w, b + 2 * w, z0)
    outer = g if outer is None else outer.union(g)


def end_flange(x0, ys, sign):
    """Common multi-port flange plate at x = x0, extending away from the module (sign = -1 at the entry)."""
    ylo, yhi = min(ys) - a / 2 - w - rim, max(ys) + a / 2 + w + rim
    h = b + 2 * w + 2 * rim
    zc = zi + b / 2
    f = cq.Workplane("XY").box(ft, yhi - ylo, h).translate((x0 + sign * ft / 2, (ylo + yhi) / 2, zc))
    holes = [(yy + sy * (a / 2 + w + rim / 2), zc + sz * (b / 2 + w + rim / 2)) for yy in (ys[0], ys[-1])
             for sy in (-1, 1) for sz in (-1, 1)]
    hs = None
    for yy, zz in holes:
        hcyl = (cq.Workplane("YZ").workplane(offset=x0 - 2 * ft).center(yy, zz).circle(d["screw_d"].value / 2)
                .extrude(4 * ft))
        hs = hcyl if hs is None else hs.union(hcyl)
    return f.cut(hs)


solid = outer.union(end_flange(0.0, y_in, -1)).union(end_flange(X, y_out, +1))
# mounting bracket: a web under the runs from x = 0.3 X to 0.7 X with two bolted feet (plausible)
ys_all = y_in + y_out
y_lo, y_hi = min(ys_all) - a / 2 - w, max(ys_all) + a / 2 + w
web = cq.Workplane("XY").box(X * 0.4, y_hi - y_lo, bt, centered=(False, False, False)).translate((X * 0.3, y_lo, 0))
feet = (cq.Workplane("XY").pushPoints([(X * 0.5, y_lo - 7), (X * 0.5, y_hi + 7)]).rect(16, 14).extrude(bt))
feet = feet.cut(cq.Workplane("XY").pushPoints([(X * 0.5, y_lo - 8), (X * 0.5, y_hi + 8)])
                .circle(d["lug_hole"].value / 2).extrude(bt))
solid = solid.union(web).union(feet)
# guide bores, run through both flanges
for pts in runs:
    ext = [(-ft - 1, pts[0][1])] + pts[1:-1] + [(X + ft + 1, pts[-1][1])]
    solid = solid.cut(guide_path(ext, a, b, zi))

part = Part(
    slug="swissto12-konnect-waveguide-interconnects",
    name="SWISSto12 KONNECT VHTS waveguide interconnect module (plausible four-run WR-42 module with common flanges "
         "and bracket)",
    catalog_id="swissto12-konnect-waveguide-interconnects",
    material="AlSi10Mg", process="LPBF (assumed; S1 says proprietary 3D printing) + electroless plating", grade="D",
    grade_reason="stated (S1, S3): multi-run monolithic modules that combine waveguides with their flanges, mechanical "
                 "brackets and thermal features, electroless plated, for a Ka-band satellite. No dimension, band, run "
                 "count or photo with a known size is public, so the guide (WR-42), four runs, routing, flanges and "
                 "bracket are plausible.",
    sources=S, dims=d,
    plausible=["guide size (WR-42)", "four runs per module", "run routing (parallel entry, fanned exit)", "common "
               "multi-port end flanges with M2 screws", "bracket web with two M3 feet", "1 mm walls", "no thermal "
               "feature drawn (S1 says some modules carry them)", "alloy (AlSi10Mg assumed; S1 gives none)"],
    pins_down=["the part is a monolithic printed and electroless-plated waveguide interconnect module for the Eutelsat "
               "KONNECT VHTS payload built by Thales Alenia Space (S1, S3)",
               "each module merges several waveguide runs with their flanges, mechanical brackets and thermal features, "
               "replacing tens or hundreds of conventional parts (S1)"],
    still_guessed=["band and guide size, number and routing of runs, flange type, bracket, module size, material, mass"],
    min_wall=w, min_hole=b, section_axis="z", section_at=zi + b / 2, view=(0.7, -1.2, 0.9),
    role="Waveguide routing module in the Ka-band payload of Eutelsat KONNECT VHTS (Thales Alenia Space Spacebus Neo): "
         "one printed and plated aluminum unit carries several waveguide runs between payload equipment, with their "
         "flanges and mounting bracket, where a conventional routing uses many machined guides, bends, flanges and "
         "screws (S1, S3).",
    method="""
1. Topology from S1 and S3: several waveguide runs, their flanges and a mounting bracket in one monolithic module.
2. Guide assumed WR-42 (10.668 x 4.318 mm inside, Ka band), 1.0 mm walls; four runs at a 20 mm pitch at the entry
   flange fanning out to a 30 mm pitch at the exit flange, each an H-plane double bend over a 100 mm run.
3. Common 3 mm multi-port flange plates at each end with M2 screw holes, and a 2 mm bracket web under the runs with
   two M3 feet. All sizes plausible.
""",
    section_suggestion="the innermost run's double bend without flanges (about 100 x 18 x 8.3 mm with a strip of web) "
                       "flat on the T3 plate at full size",
    print_note="""
The module is about 106 x 136 x 18 mm with its flanges, which exceeds the T3 plate's 11 mm build height standing on
its bracket. Print a full-size section instead: one or two runs with the web, flanges left off, lying flat on the T3
plate (6.3 mm tall guides). The flat roof of the 10.7 mm guide is an overhang: use a teardrop or chamfered roof (the
real parts use self-supporting profiles), and test powder removal and plating access through two bends.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
