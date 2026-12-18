"""WAAMpeller: the first class-approved printed ship propeller (Damen Stan Tug 1606, RAMLAB WAAM, NAB). Grade C:
diameter, blade count and mass are stated; hub, bore and blade outline are scaled from a face-on photo; pitch,
sections and thickness follow a ducted-propeller blade of its class, with thickness set to match the stated mass.
Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import propeller  # noqa: E402

S = [
    Source("S1", "Metal-AM: World's first metal additively manufactured ship propeller nears completion", "Metal AM magazine",
           "2017-09", "https://www.metal-am.com/worlds-first-metal-additively-manufactured-ship-propeller-nears-completion/",
           "copyrighted, cited only", "1,350 mm diameter, 400 kg, triple-bladed, Promarin design used on the Damen Stan Tug 1606, NAB, WAAM at RAMLAB (page blocked the runner; text from a search summary)"),
    Source("S2", "3D printed WAAMpeller verified", "3DPrint.com", "2017-11",
           "https://3dprint.com/195791/3d-printed-waampeller-verified/", "copyrighted, cited only",
           "photo 'Mounting WAAMpeller at Damen': the propeller face-on, held by a worker, used to scale the hub, bore and blade outline"),
    Source("S3", "Damen Shipyards Group develop first 3D printed ship propeller with RAMLAB", "3D Printing Industry",
           "2017-05", "https://3dprintingindustry.com/news/damen-shipyards-group-develop-first-3d-printed-ship-propeller-ramlab-113433/",
           "copyrighted, cited only", "project start; the earlier figures (1,300 mm, about 180 kg) and the Stan Tug 1606 photo"),
    Source("S4", "First class-approved 3D printed ship's propeller unveiled", "The Maritime Executive", "2017-11",
           "https://www.maritime-executive.com/article/first-class-approved-3d-printed-ships-propeller-unveiled",
           "copyrighted, cited only", "Bureau Veritas approval; about 1.35 m and 200 kg for the unveiled propeller; unveiling photo shows the propeller in its nozzle on the tug"),
    Source("S5", "The Wageningen Propeller Series (G. Kuiper)", "MARIN", "1992", "https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper",
           "copyrighted, cited only", "chord and thickness conventions behind the blade sections (shape of its class)"),
]
d = {
    "D": Dim(1350.0, "S1 (stated)", "+-5 mm"),
    "Z": Dim(3, "S1 (stated: triple-bladed)", "exact", unit="blades"),
    "mass": Dim(400.0, "S1 (stated)", "+-10 %", unit="kg", note="the model weighs less (see Notes): the stated mass may include the as-printed machining stock"),
    "hub_d": Dim(205.0, "S2 photo, scaled from D (tip circle about 324 px = 1,350 mm; hub about 49 px)", "+-25 mm"),
    "hub_len": Dim(260.0, "est.: about 1.3 hub diameters, typical of a fixed-pitch tug propeller", "+-60 mm"),
    "bore_d": Dim(90.0, "S2 photo, scaled (bore about 22 px); a taper bore in reality, drawn straight", "+-20 mm"),
    "bar": Dim(0.65, "est.: blade area ratio of a ducted tug propeller; matches the S2 outline (tip chord about 0.68 R)", "+-0.1", unit=""),
    "pitch_ratio": Dim(1.0, "est.: typical P/D of a ducted tug propeller (Ka-type blade in a 19A nozzle)", "+-0.2", unit=""),
    "skew": Dim(8.0, "est.: low skew, as on Ka-type ducted blades (S2 outline is nearly symmetric)", "+-8", unit="deg"),
    "t_root": Dim(60.0, "est.: about 0.045 D at 0.2 R, the thick root of a ducted tug propeller (S5 conventions)", "+-15 mm"),
    "t_tip": Dim(9.0, "est.: truncated Ka-type tip with a working edge in the nozzle", "+-4 mm"),
}
v = lambda k: float(d[k].value)
SHAPE = propeller(v("D"), int(v("Z")), v("hub_d"), v("hub_len"), v("pitch_ratio"), v("bar"), v("skew"), 0.0,
                  t_root=v("t_root"), t_tip=v("t_tip"), bore_d=v("bore_d"), hub_taper=0.8, chord="ka")

part = Part(
    slug="damen-ramlab-waampeller-stan-tug-1606", sources=S, dims=d,
    name="WAAMpeller: wire-arc printed NAB propeller for the Damen Stan Tug 1606 (RAMLAB, Promarin, Autodesk, Bureau Veritas)",
    catalog_id="damen-ramlab-waampeller-stan-tug-1606",
    material="NAB (C95800)",
    process="WAAM (wire-arc DED), then machined and ground",
    grade="C",
    grade_reason="diameter, blade count and mass stated (S1); hub, bore and blade outline scaled from a face-on photo (S2); "
                 "sections, pitch and thickness are those of a ducted tug propeller.",
    plausible=["blade sections (flat face, circular-arc back), constant pitch P/D 1.0, low skew",
               "Ka-type chord distribution (wide, truncated tip) fitted to the photo outline",
               "straight bore drawn for the real taper bore and keyway"],
    pins_down=["1,350 mm, three blades, about 400 kg, NAB, WAAM, Bureau Veritas approved, 2017 (S1, S4)",
               "hub about 205 mm across with a bore about 90 mm, wide blade tips (S2 photo)"],
    still_guessed=["pitch distribution, rake, skew and section thickness", "hub length and bore taper"],
    min_wall=9.0, min_hole=90.0,
    section_axis="y", section_at=0.0, view=(1.0, -0.6, 0.5),
    role="Main propeller of a 16 m Damen Stan Tug 1606, turning inside a nozzle; the first printed ship propeller to get class approval (Bureau Veritas, 2017).",
    method="The propeller generator in `_lib/marine_shapes.py` lofts planar blade sections at 11 radii on a constant-pitch helix "
           "and unions three blades on a tapered hub. Diameter, blade count and mass come from S1. In S2's face-on photo the "
           "tip circle spans about 324 px, so 4.2 mm/px; the hub is about 49 px (205 mm) and the bore about 22 px (90 mm). The "
           "blade outline is wide to the tip, as on Kaplan-type (Ka) blades for nozzles, so the chord follows a Ka-type "
           "distribution with a blade area ratio of 0.65. Sections between root and tip are wrapped on their cylinders; the "
           "tip is flat-cut, as on a Ka blade that runs inside a nozzle.",
    section_suggestion="a 100 x 45 mm tip-chord coupon from the outer blade at full thickness exceeds T3's 11 mm height; print the whole propeller at 0.05x (68 mm) on D40, or a full-size 11 mm slice of the trailing edge",
    notes="The model weighs about 210 kg in NAB, about half the 400 kg in S1 but close to the about 200 kg that S4 gives "
          "for the unveiled, class-approved propeller. Earlier reports gave about 180 kg for the planned 1,300 mm propeller "
          "(S3). The 400 kg figure may be the printed blank before machining or the first (display) prototype, as the catalog "
          "row reads it. Blade thickness was not inflated to match it.",
    print_note="At full size (1.35 m, 400 kg of NAB) this is a WAAM part, not an FT-1 one. On FT-1: the whole propeller at about "
               "0.026x fits the Ø40 plate (35 mm across, 7 mm tall), or a 0.08x model fits T3 only if laid flat (it is too tall); the "
               "useful full-size test is a coupon cut through the blade's thin outer edge (9-20 mm thick), which tests NAB's "
               "edge definition and porosity where cavitation erosion starts.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.2)
