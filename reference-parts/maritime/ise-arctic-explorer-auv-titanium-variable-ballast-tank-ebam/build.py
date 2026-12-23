"""Titanium variable ballast (VB) tank for International Submarine Engineering's Arctic Explorer AUV, made by Sciaky with
electron beam additive manufacturing (EBAM, wire-fed) after ISE's forging supplier closed (press release, January 2017).
It passed the same qualification testing as the forged tank. Grade D: Sciaky's photo shows the form (a machined conical
upper half with a top boss, an as-deposited band at the equator and a machined lower body), but no dimension is
published, so the size is set from the vehicle (ISE's Explorer hull is 0.74 m across) and is an estimate.
Issue 574 (Edison wave 5 lead). Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Sciaky 3D prints a titanium variable ballast tank for submarine manufacturer", "Sciaky, Inc. (press release)", "2017-01-31",
           "https://www.sciaky.com/news/press-releases/sciaky-3d-prints-a-titanium-variable-ballast-tank-for-submarine-manufacturer",
           "copyrighted, cited only",
           "titanium VB tank made by EBAM for ISE's Arctic Explorer AUV class; 16 weeks cut to 8; passed the same qualification testing as the forged tank; to be installed on a new Arctic Explorer for the University of Tasmania (spring 2017); vehicle over 7 m long and over 2,000 kg; photo of the tank (no scale)"),
    Source("S2", "Explorer AUV data sheet 2024", "International Submarine Engineering", "2024",
           "https://ise.bc.ca/wp-content/uploads/2017/12/Explorer_AUV_DataSheet_2024.pdf", "copyrighted, cited only",
           "hull diameter 0.74 m; variable ballast listed for under-ice operation"),
]
d = {
    "D": Dim(400.0, "est.: overall diameter; the tank sits inside a 0.74 m hull (S2) with the frame and other gear; the photo (S1) gives no scale", "+-100 mm"),
    "H": Dim(380.0, "est.: overall height, 0.95 x the diameter from the photo's proportions (S1)", "+-120 mm"),
    "boss_d": Dim(108.0, "S1 photo proportion: top boss 0.27 x the diameter (scale est.)", "+-40 mm"),
    "boss_h": Dim(45.0, "S1 photo proportion: boss height 0.11 x the diameter (scale est.)", "+-20 mm"),
    "cone_top_d": Dim(180.0, "S1 photo proportion: cone top 0.45 x the diameter (scale est.)", "+-60 mm"),
    "cone_h": Dim(100.0, "S1 photo proportion: machined cone 0.25 x the diameter (scale est.)", "+-40 mm"),
    "band_h": Dim(88.0, "S1 photo proportion: as-deposited band at the equator, 0.22 x the diameter (scale est.)", "+-35 mm"),
    "band_proud": Dim(3.0, "est.: as-deposited EBAM surface left proud of the machined surfaces", "+-2 mm"),
    "wall": Dim(12.0, "est.: titanium wall for external pressure at the vehicle's depth rating (S2 lists 3,000 and 6,000 m versions)", "+-6 mm"),
    "port_d": Dim(40.0, "est.: port through the top boss (a blue cap covers it in S1)", "+-15 mm"),
}
v = lambda k: float(d[k].value)
D, H = v("D"), v("H")
R = D / 2
bh, ch, nh = v("boss_h"), v("cone_h"), v("band_h")
low_h = H - bh - ch - nh  # machined lower body with a shallow domed bottom
dome = 0.35 * low_h
# outer profile (r, z), z up from the bottom
pts = [(0, 0), (R * 0.70, 0), (R * 0.93, dome * 0.55), (R * 0.97, dome), (R * 0.97, low_h),
       (R + v("band_proud"), low_h + 6), (R + v("band_proud"), low_h + nh - 6), (R * 0.96, low_h + nh),
       (v("cone_top_d") / 2, low_h + nh + ch), (v("boss_d") / 2, low_h + nh + ch), (v("boss_d") / 2, H), (0, H)]
outer = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
w = v("wall")
ipts = [(0, w), (R * 0.70 - w, w), (R * 0.93 - w, dome * 0.55 + w * 0.3), (R * 0.97 - w, dome + w * 0.3),
        (R * 0.97 - w, low_h + nh), (v("cone_top_d") / 2 - w, low_h + nh + ch - w), (0, low_h + nh + ch - w)]
inner = cq.Workplane("XZ").polyline(ipts).close().revolve(360, (0, 0, 0), (0, 1, 0))
body = outer.cut(inner)
body = body.cut(cq.Workplane("XY").workplane(offset=H - bh - w - 1).circle(v("port_d") / 2).extrude(bh + w + 2))
# small ports in the lower body (seawater in and out, est.)
for x in (-R * 0.4, R * 0.4):
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(x, 0).circle(8).extrude(w + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="ise-arctic-explorer-auv-titanium-variable-ballast-tank-ebam", sources=S, dims=d,
    name="Titanium variable ballast tank for ISE's Arctic Explorer AUV, made by EBAM (Sciaky)",
    catalog_id="ise-arctic-explorer-auv-titanium-variable-ballast-tank-ebam",
    material="Ti-6Al-4V",
    process="EBAM (electron beam wire-fed DED, Sciaky), then machined (S1)",
    grade="D",
    grade_reason="Sciaky's photo (S1) shows the form, but no dimension of the tank is published; the size is set from the "
                 "vehicle's 0.74 m hull (S2) and is an estimate.",
    plausible=["400 mm across and 380 mm tall (est.)", "12 mm wall (est.)", "a 40 mm port in the top boss and two 16 mm ports below (est.)",
               "Ti-6Al-4V as a stand-in (S1 says titanium)"],
    pins_down=["the form: machined cone and top boss, an as-deposited band at the equator, machined lower body (S1 photo)",
               "made by EBAM in 8 weeks instead of 16 (S1)", "passed the same qualification testing as the forged tank (S1)",
               "it fits inside an Explorer AUV's 0.74 m hull (S2)"],
    still_guessed=["every dimension (only the proportions come from the photo)", "wall thickness and depth rating", "the alloy", "the ports"],
    min_wall=12.0, min_hole=16.0,
    section_axis="y", section_at=0.0, view=(1, -1, 0.5),
    role="Variable ballast tank of an autonomous underwater vehicle: seawater pumped in and out trims buoyancy so the vehicle can "
         "rest on the seabed or hold itself under the ice (S1, S2).",
    method="A revolved shell: a machined lower body with a shallow domed bottom, a band at the equator left as deposited (slightly "
           "proud), a machined cone up to a top boss with a port. Proportions follow Sciaky's photo (S1); the overall size is an "
           "estimate. The black frame in the photo is not part of the printed tank.",
    section_suggestion="an 11 mm slab through the wall at the as-deposited band and the cone joint fits T3 at full size",
    print_note="400 x 400 x 380 mm: no. A full-size 11 mm slab of wall through the equatorial band and cone on T3, or the whole tank at about 0.04x on D40 (its 380 mm height against 15 mm).",
    notes="Replaced a forging whose overseas supplier had closed. ISE said it planned to print other critical titanium parts with EBAM (S1). "
          "The vehicle was for the University of Tasmania (S1).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.3)
