"""SLM CoCrW three-unit posterior bridge (FDP) framework, maxillary first premolar to first molar (Dentaurum
remanium star on a Concept Laser Mlab), from the fit study of Pekkan et al. 2025. Reconstruction for
digital-alloy-lab issue 580 (medical instruments, dental and other devices). S1 built this group from the same design
as its DMLS (EOS) group, so the geometry repeats eos-sp2-dmls-3-unit-fdp-framework: the framework design numbers
(0.5 mm copings, 70 um cement space from 0.5 mm above the margin, 7 mm2 connectors, chamfer preparations with 6 deg
convergence and the stated reductions) are from the paper; the abutment and pontic sizes are the stated reductions
applied to mean crown sizes from a standard dental-anatomy table.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "Comparison of the overall fit of three-unit posterior fixed dental prostheses fabricated with laser "
           "sintering and conventional casting methods (Clin Oral Investig 29(3):153)",
           "Pekkan G, Degirmenci K, Tuna SH, Hekimoglu C, Saridag S", "2025-02-24",
           "https://doi.org/10.1007/s00784-025-06221-8", "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods: maxillary master model (PA12, EOS Formiga P 110) with the right first premolar and first molar "
           "prepared (1.5-2 mm occlusal, 1-1.5 mm axial reduction, chamfer, about 6 deg convergence); copings 0.5 mm; "
           "70 um cement space on the whole inner surface except the 0.5 mm marginal band; connectors 7 mm2; the SLM "
           "group followed 'the same design procedure as in the DMLS group' and was built on a ConceptLaser Mlab. "
           "Fig. 1 master model, Fig. 2 the frameworks of all five groups"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown "
           "sizes of the permanent maxillary teeth)", "Nelson SJ (Elsevier)", "2015",
           "https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2",
           "copyrighted, cited only",
           "mean crown mesiodistal and buccolingual widths and cervico-occlusal heights of the maxillary first and "
           "second premolar and first molar (also in _lib/dental.py MAX_TEETH)"),
    Source("S3", "GUDID device record: remanium star CL (Dentaurum)", "US NLM AccessGUDID", "2019-11-20",
           "https://accessgudid.nlm.nih.gov/devices/J011102403890", "US-gov public domain",
           "record read on 2026-12-18: remanium star CL, model 102-403-89, product code EJH, exempt from premarket "
           "submission; remanium star is Dentaurum's "
           "Co-Cr-W crown and bridge alloy (S1)"),
]
d = {
    # abutment and pontic teeth: S2 mean crown sizes
    "pm1_md": Dim(7.0, "S2 table (mean): maxillary first premolar crown, mesiodistal", "+-0.5 mm"),
    "pm1_bl": Dim(9.0, "S2 table (mean): maxillary first premolar crown, buccolingual", "+-0.5 mm"),
    "pm1_h": Dim(8.5, "S2 table (mean): maxillary first premolar crown height (cervical line to buccal cusp)",
                 "+-0.7 mm"),
    "pm2_md": Dim(7.0, "S2 table (mean): maxillary second premolar (the pontic) crown, mesiodistal", "+-0.7 mm"),
    "pm2_bl": Dim(9.0, "S2 table (mean): maxillary second premolar crown, buccolingual", "+-0.5 mm"),
    "pm2_h": Dim(8.5, "S2 table (mean): maxillary second premolar crown height", "+-0.7 mm"),
    "m1_md": Dim(10.0, "S2 table (mean): maxillary first molar crown, mesiodistal", "+-0.5 mm"),
    "m1_bl": Dim(11.0, "S2 table (mean): maxillary first molar crown, buccolingual", "+-0.5 mm"),
    "m1_h": Dim(7.5, "S2 table (mean): maxillary first molar crown height", "+-0.7 mm"),
    # preparation (S1)
    "axial_red": Dim(1.25, "S1 Methods (stated range 1-1.5 mm axial reduction; midpoint)", "+-0.25 mm"),
    "occlusal_red": Dim(1.75, "S1 Methods (stated range 1.5-2 mm occlusal reduction; midpoint)", "+-0.25 mm"),
    "convergence_total_deg": Dim(6.0, "S1 Methods (stated): approximately 6 deg convergence", "+-2 deg", unit="deg"),
    "cusp_relief": Dim(1.0, "est.: the die is drawn flat-topped; its top sits 1 mm below the reduced cusp tips, half "
                            "a premolar or molar cusp height, so it stands for an occlusal surface that follows the "
                            "cusps (S1 Fig. 1 shows the premolar die taller than the molar die)", "+-0.5 mm"),
    "die_top_round": Dim(1.0, "est.: rounded occlusal line angles of the prepared dies (not stated)", "+-0.5 mm"),
    # framework design (S1)
    "wall": Dim(0.5, "S1 Methods (stated): copings 0.5 mm thick", "+-0.02 mm"),
    "cement_gap": Dim(0.07, "S1 Methods (stated): 70 um cement space on the inner surface", "+-0.01 mm"),
    "gap_starts_above": Dim(0.5, "S1 Methods (stated): the cement space spares the 0.5 mm marginal band", "+-0.1 mm"),
    "connector_area": Dim(7.0, "S1 Methods (stated): connector areas set to 7 mm2", "exact", unit="mm2"),
    "connector_h_over_w": Dim(1.2, "est.: posterior connectors are drawn a little taller (occluso-gingival) than "
                                   "wide (buccolingual); S1 states only the area", "+-0.3", unit="ratio"),
    "connector_z": Dim(3.2, "est.: connector center 3.2 mm above the margin plane, in the middle third of the "
                            "abutments, clear of the gingival embrasure", "+-0.8 mm"),
    "pontic_cutback": Dim(1.5, "est.: the pontic is a reduced core that leaves about 1.5 mm for veneering porcelain "
                               "on each side and on top (S1 Fig. 2 shows a pontic smaller than both copings)",
                          "+-0.5 mm"),
    "pontic_md": Dim(5.6, "est.: pontic core length between the copings (S2's 7 mm tooth width less the contact "
                          "areas taken by the connectors)", "+-0.7 mm"),
    "pontic_lift": Dim(0.5, "est.: the pontic core's lowest point 0.5 mm above the abutment margin plane, leaving "
                            "room for ridge-lap porcelain", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)
g, w, band = v("cement_gap"), v("wall"), v("gap_starts_above")
taper = v("convergence_total_deg") / 2
top_r = v("die_top_round")


def abutment(crown_md, crown_bl, crown_h, xc):
    """Outer coping body (solid) and inner cavity (die plus cement space) for one abutment centered at x = xc."""
    md = crown_md - 2 * v("axial_red")
    bl = crown_bl - 2 * v("axial_red")
    h = crown_h - v("occlusal_red") - v("cusp_relief")
    die = dental.prep_stump(md, bl, h, taper, top_r)
    die_gap = dental.prep_stump(md + 2 * g, bl + 2 * g, h + g, taper, top_r)
    above = cq.Workplane("XY").box(4 * crown_md, 4 * crown_bl, 4 * crown_h, centered=(True, True, False)) \
        .translate((0, 0, band))
    skirt = cq.Workplane("XY").workplane(offset=-1.0).ellipse(md / 2, bl / 2).extrude(1.0 + 1e-3)
    inner = die.union(die_gap.intersect(above)).union(skirt)
    outer = dental.prep_stump(md + 2 * (g + w), bl + 2 * (g + w), h + g + w, taper, top_r + 0.5 * w)
    return outer.translate((xc, 0, 0)), inner.translate((xc, 0, 0)), (md, bl, h)


# tooth centers along a straight posterior segment, from the S2 widths: 14 at x = 0, pontic (15), 16
x14 = 0.0
x15 = v("pm1_md") / 2 + v("pm2_md") / 2
x16 = x15 + v("pm2_md") / 2 + v("m1_md") / 2
out14, in14, die14 = abutment(v("pm1_md"), v("pm1_bl"), v("pm1_h"), x14)
out16, in16, die16 = abutment(v("m1_md"), v("m1_bl"), v("m1_h"), x16)

# pontic core: a reduced second premolar (S2 size less the cut-back), an ovoid with a rounded (ovate) underside
# and a small occlusal table, lofted through ellipses (fractions of height, length and width)
pon_md, pon_bl = v("pontic_md"), v("pm2_bl") - 2 * v("pontic_cutback")
pon_h = v("pm2_h") - 2 * v("pontic_cutback") - v("pontic_lift")
z0 = v("pontic_lift")
pontic = dental._ellipse_loft([(z0 + f * pon_h, a * pon_md, b * pon_bl) for f, a, b in
                               ((0.0, 0.45, 0.45), (0.12, 0.82, 0.82), (0.45, 1.0, 1.0), (0.82, 0.92, 0.9),
                                (1.0, 0.62, 0.58))]).translate((x15, 0, 0))

# connectors: elliptical rods with the stated 7 mm2 section, axis to axis (the dies are cut out afterwards)
area = v("connector_area")
cw = math.sqrt(4 * area / math.pi / v("connector_h_over_w"))
ch = cw * v("connector_h_over_w")
zc = v("connector_z")
con_a = dental.connector((x14, 0), (x15, 0), cw, ch, zc)
con_b = dental.connector((x15, 0), (x16, 0), cw, ch, zc)

frame = out14.union(out16).union(pontic).union(con_a).union(con_b)
frame = frame.cut(in14).cut(in16)
frame = frame.intersect(cq.Workplane("XY").box(200, 200, 100, centered=(True, True, False)))
shape = cq.Workplane("XY").add(frame.val())

part = Part(
    slug="dentaurum-remanium-mlab-3-unit-fdp-framework",
    name="SLM CoCrW three-unit posterior bridge framework, maxillary first premolar to first molar (Dentaurum "
         "remanium star, Concept Laser Mlab; in-vitro fit study)",
    catalog_id="dentaurum-remanium-mlab-3-unit-fdp-framework", material="CoCrW", process="SLM (LPBF)",
    grade="B",
    grade_reason="the framework design is stated in S1's Methods: 0.5 mm copings, a 70 um cement space sparing the "
                 "0.5 mm marginal band, 7 mm2 connectors, and chamfer preparations of the first premolar and first "
                 "molar with 1-1.5 mm axial and 1.5-2 mm occlusal reduction and about 6 deg convergence. The tooth "
                 "sizes are not in S1: the dies are those reductions applied to mean crown sizes from a standard "
                 "dental-anatomy table (S2), so the overall size is good to about +-1 mm. Estimated: the connector's "
                 "height-to-width ratio and height, the pontic core's cut-back and form, the 1 mm cusp relief and "
                 "the rounding of the dies. S1 built this group from the same design as its DMLS group.",
    sources=S, dims=d,
    plausible=["the dies drawn as flat-topped elliptical frustums (real preparations follow the cusps)",
               "the pontic core drawn as a smooth ovoid with a small flat occlusal table (no cusps)",
               "elliptical connectors 1.2 times taller than wide, centered 3.2 mm above the margin plane",
               "the three units on a straight line (the posterior arch curves slightly) with the margins in one "
               "plane",
               "a flat 0.57 mm margin ring on the finish-line plane rather than a metal edge following the chamfer"],
    pins_down=["copings 0.5 mm thick over a 70 um cement space that starts 0.5 mm above the margin (S1)",
               "7 mm2 connectors between two abutment copings and a pontic: a premolar-pontic-molar framework (S1)",
               "the preparations: chamfer, about 6 deg convergence, 1-1.5 mm axial and 1.5-2 mm occlusal reduction "
               "(S1)", "the build: Concept Laser Mlab with Dentaurum remanium star (S1)"],
    still_guessed=["the actual die sizes of S1's PA12 master model (the paper gives none), so the overall length "
                   "(about 22.6 mm) is good to +-1.5 mm",
                   "the connector's shape, height and position (only the 7 mm2 area is stated)",
                   "the Mlab's layer thickness and parameters (S1 gives none for this group)",
                   "the pontic core's size and form", "the build orientation and supports (not stated)"],
    min_wall=w, min_hole=None, section_axis="y", view=(1, -1.3, 0.9),
    role="The metal substructure of a three-unit porcelain-fused-to-metal bridge that replaces a missing maxillary "
         "second premolar: two copings cemented on the prepared first premolar and first molar carry a pontic "
         "through two connectors, and veneering porcelain is fired over all of it. S1 built it by SLM on a Concept "
         "Laser Mlab in Dentaurum's Co-Cr-W remanium star, from the same design as its DMLS group, and measured "
         "59-68 um marginal gaps (DMLS 37-61 um, cast 85-116 um).",
    method="""
0. S1's SLM frameworks use the same design as its DMLS group; this build repeats that geometry.
1. S1 prepares the maxillary right first premolar and first molar with chamfer finish lines, 1-1.5 mm axial and
   1.5-2 mm occlusal reduction and about 6 deg convergence, but gives no tooth sizes. Each die is an elliptical
   frustum (dental.prep_stump): its base is the mean crown width from S2 less twice the 1.25 mm axial reduction
   (premolar 4.5 x 6.5 mm, molar 7.5 x 8.5 mm), its height the mean crown height less the 1.75 mm occlusal
   reduction and a 1 mm cusp relief (premolar 5.75 mm, molar 4.75 mm), with 3 deg taper per side.
2. Each coping is the die grown by S1's 70 um cement space (none in the 0.5 mm band at the margin) inside and by
   S1's 0.5 mm wall outside.
3. The teeth sit side by side along a straight line by their S2 widths (centers at 0, 7.0 and 15.5 mm). The pontic
   is a reduced second premolar (an ovoid core 5.6 x 6.0 x 5.0 mm, the S2 tooth less a 1.5 mm porcelain cut-back,
   with a rounded underside 0.5 mm above the margin plane) and the connectors are
   elliptical rods of S1's 7 mm2 (2.7 mm wide, 3.3 mm tall) at 3.2 mm above the margin plane.
4. The copings, connectors and pontic are united and the two dies (with their cement space) cut out.
""",
    section_suggestion="the whole framework at full size: about 22.6 x 9.6 x 6.3 mm, on the D25 sleeve, D40 or T3 "
                       "plate",
    print_note="""
The framework is about 22.6 x 9.6 x 6.3 mm, so it fits FT-1 whole at full size on all three beds (on the D25
sleeve's 20.8 mm circle only stood on end or tilted; flat on the D40 or T3 plate). Dental labs build bridge
frameworks tilted about 45 deg with the copings' open margins facing up or sideways so that the coping roofs and
the pontic underside get supports; flat with the margins on the plate, the coping roofs bridge 4.5-7.5 mm over the
cavities and need internal supports. The 0.5 mm coping wall is above FT-1's 0.40 mm 'near the limit' line and
the 7 mm2 connectors are solid, so it is a fair test of a real dental framework. CoCr is the real alloy; 316L or
17-4PH are FT-1's stand-ins until a CoCr powder is run. The Mlab that built S1's frameworks is itself a
small-platform machine, close in scale to FT-1.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
