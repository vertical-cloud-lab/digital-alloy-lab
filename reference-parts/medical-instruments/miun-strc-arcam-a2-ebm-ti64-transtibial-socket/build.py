"""EBM Ti-6Al-4V transtibial prosthetic socket (Mid Sweden University, Sports Tech Research Centre, with an orthopedic
workshop in Ostersund; master's thesis 2015, open access on DiVA): the outer socket of a below-knee prosthesis, shaped
from a scan of the user's plaster cast, with a 2 mm wall, the STRC logo cut through the front, and a male pyramid joined
by a cone, built standing on the pyramid on an Arcam A2. Reconstruction for digital-alloy-lab issue 580. The thesis
states the wall, the build, the masses and the strength, but no overall dimensions; the socket is a typical
transtibial socket, sized so its mass with a 3 mm PP inner socket comes close to the stated 527 g (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "Additive manufacturing of a transtibial prosthetic socket in titanium (master's thesis, MT020A)",
           "Mid Sweden University, Sports Tech Research Centre (STRC)", "2015",
           "https://www.diva-portal.org/smash/get/diva2:901421/FULLTEXT01.pdf",
           "open access on DiVA; copyright the author (cited only; no figure reproduced)",
           "sections 3.4-3.8 and 4.6: socket shaped from a 3D scan of the plaster cast; first design 3 mm thick with "
           "the STRC logo in the front, final design 2 mm after FEA, the logo moved to an area the stump did not need "
           "for support; male pyramid aligned from the conventional socket's scan and joined by a cone; built "
           "standing up on the pyramid on an Arcam A2, sliced at 0.05 mm; inner socket of PP about 3 mm thick; "
           "Table 4: 527 g with the inner socket (conventional socket 462 g), ultimate compressive strength over "
           "4025 N (conventional 3170 N) in a simplified ISO 10328 P5 test; manufacturing cost 3.5 times the "
           "conventional socket's (4 times at an external bureau). No overall dimensions"),
    Source("S2", "ISO 10328:2016 Prosthetics: structural testing of lower-limb prostheses", "ISO", "2016",
           "https://www.iso.org/standard/70205.html", "copyrighted, cited only",
           "the static test S1 simplified (loading level P5)"),
]
d = {
    "wall": Dim(2.0, "S1 (stated): final design's wall, 2 mm (first design 3 mm)", "+-0.3 mm"),
    "length": Dim(165.0, "est.: brim to the distal end of the cup (a typical transtibial socket); with the other "
                         "sizes it gives a mass close to S1's stated 527 g with a 3 mm PP inner socket", "+-40 mm"),
    "brim_ml": Dim(102.0, "est.: brim width, mediolateral", "+-15 mm"),
    "brim_ap": Dim(92.0, "est.: brim depth, anteroposterior", "+-15 mm"),
    "distal_ml": Dim(56.0, "est.: distal end of the cup, mediolateral", "+-12 mm"),
    "distal_ap": Dim(50.0, "est.: distal end of the cup, anteroposterior", "+-12 mm"),
    "post_trim": Dim(30.0, "est.: posterior brim trimmed 30 mm lower than the anterior for knee flexion", "+-10 mm"),
    "cone_h": Dim(22.0, "est.: cone joining the cup to the pyramid (S1 adds a conic part to bridge the gap)",
                  "+-8 mm"),
    "cone_d": Dim(30.0, "est.: cone diameter at the pyramid", "+-6 mm"),
    "floor_t": Dim(4.0, "est.: solid floor above the pyramid root", "+-2 mm"),
    "pyr_small": Dim(14.0, "est.: male pyramid's square at its root", "+-3 mm"),
    "pyr_large": Dim(20.0, "est.: male pyramid's square at its free end", "+-3 mm"),
    "pyr_h": Dim(9.0, "est.: male pyramid height", "+-2 mm"),
    "logo_h": Dim(16.0, "est.: height of the STRC letters cut through the front wall", "+-6 mm"),
    "liner_t": Dim(3.0, "S1 (stated, as an estimate in the thesis): PP inner socket about 3 mm thick all over",
                   "+-1 mm"),
    "pp_density": Dim(0.905, "handbook value for polypropylene, for the mass check only", "+-0.01", unit="g/cm3"),
    "mass_stated": Dim(527.0, "S1 Table 4 (stated): titanium socket with its inner socket", "+-1 g", unit="g"),
}
v = lambda k: float(d[k].value)
Ls, wl = v("length"), v("wall")
fr = [(0.0, 0.0), (0.15, 0.38), (0.45, 0.78), (0.8, 0.95), (1.0, 1.0)]  # (z fraction, width fraction from distal to brim)
ml = lambda f: v("distal_ml") + (v("brim_ml") - v("distal_ml")) * f
ap = lambda f: v("distal_ap") + (v("brim_ap") - v("distal_ap")) * f
outer_secs = [(-v("cone_h"), v("cone_d"), v("cone_d")), (-v("cone_h") * 0.45, 0.5 * (v("cone_d") + ml(0)),
                                                         0.5 * (v("cone_d") + ap(0)))]
outer_secs += [(zf * Ls, ml(wf), ap(wf)) for zf, wf in fr]
outer = dental._ellipse_loft(outer_secs)
zf0 = -v("cone_h") + v("floor_t")
inner_secs = [(zf0, v("cone_d") * 0.55, v("cone_d") * 0.55)]
inner_secs += [(-v("cone_h") * 0.45, 0.5 * (v("cone_d") + ml(0)) - 2 * wl - 3, 0.5 * (v("cone_d") + ap(0)) - 2 * wl - 3)]
inner_secs += [(zf * Ls, ml(wf) - 2 * wl, ap(wf) - 2 * wl) for zf, wf in fr]
inner_secs += [(Ls + 5, v("brim_ml") - 2 * wl, v("brim_ap") - 2 * wl)]
inner = dental._ellipse_loft(inner_secs)
sock = outer.cut(inner)
# posterior trim line (+y is posterior): remove a wedge from the back of the brim
pt = v("post_trim")
wedge = (cq.Workplane("YZ").polyline([(0, Ls + 1), (v("brim_ap"), Ls - pt * 1.9), (v("brim_ap"), Ls + 60),
                                      (0, Ls + 60)]).close().extrude(80, both=True))
sock = sock.cut(wedge)
# STRC letters cut through the front (-y) wall, reading from the front
z_logo = Ls * 0.55
logo_note = "the letters STRC"
try:
    txt = cq.Workplane(cq.Plane(origin=(0, -20, z_logo), xDir=(1, 0, 0), normal=(0, -1, 0))).text(
        "STRC", v("logo_h"), 45.0, kind="bold", halign="center", valign="center")
    sock_l = sock.cut(txt)
    assert sock_l.val().isValid() and sock_l.val().Volume() < sock.val().Volume()
    sock = sock_l
except Exception as exc:  # no font on the machine: cut an oval window of the same size instead
    print("text cut failed, oval window instead:", type(exc).__name__)
    logo_note = "an oval window standing in for the logo"
    win = cq.Workplane(cq.Plane(origin=(0, -20, z_logo), xDir=(1, 0, 0), normal=(0, -1, 0))).ellipse(
        v("logo_h") * 1.6, v("logo_h") / 2).extrude(45.0)
    sock = sock.cut(win)
# male pyramid below the cone, widening toward its free end; the build stands on that face
z_root = -v("cone_h")
pyr = (cq.Workplane("XY").workplane(offset=z_root + 0.3).rect(v("pyr_small"), v("pyr_small"))
       .workplane(offset=-(v("pyr_h") + 0.3)).rect(v("pyr_large"), v("pyr_large")).loft())
body = sock.union(pyr)
sols = sorted(body.solids().vals(), key=lambda so: so.Volume(), reverse=True)
# the counter of the letter R is cut free by the letters and would fall out; keep the socket itself (a stencil-style
# logo would bridge it)
assert len(sols) <= 2 and (len(sols) == 1 or sols[1].Volume() < 0.001 * sols[0].Volume()), [so.Volume() for so in sols]
shape = cq.Workplane("XY").add(sols[0])

# mass check against S1 Table 4: titanium shell plus a 3 mm PP inner socket lining the cup from z = 0 to the brim
vol_ti = shape.val().Volume()
lt = v("liner_t")
liner_o = dental._ellipse_loft([(zf * Ls, ml(wf) - 2 * wl, ap(wf) - 2 * wl) for zf, wf in fr])
liner_i = dental._ellipse_loft([(lt + zf * (Ls - lt), ml(wf) - 2 * wl - 2 * lt, ap(wf) - 2 * wl - 2 * lt)
                                for zf, wf in fr])
vol_pp = liner_o.cut(liner_i).cut(wedge).val().Volume()
m_ti, m_pp = vol_ti / 1000 * 4.43, vol_pp / 1000 * v("pp_density")
print(f"mass check: Ti {m_ti:.0f} g + PP {m_pp:.0f} g = {m_ti + m_pp:.0f} g (stated 527 g)")

part = Part(
    slug="miun-strc-arcam-a2-ebm-ti64-transtibial-socket",
    name="EBM Ti-6Al-4V transtibial prosthetic socket with an integrated male pyramid (Mid Sweden University STRC, "
         "Arcam A2, 2015)",
    catalog_id="miun-strc-arcam-a2-ebm-ti64-transtibial-socket", material="Ti-6Al-4V", process="EBM (Arcam A2)",
    grade="D",
    grade_reason="S1 states the 2 mm wall, the integrated pyramid and cone, the logo cut through the front, the build "
                 "orientation, the masses and the strength, but no overall dimensions; the shape came from one "
                 "patient's plaster cast. The cup is a typical transtibial socket of lofted ellipses, sized so the "
                 "titanium plus a 3 mm PP inner socket comes close to the stated 527 g; the other sizes are estimates.",
    sources=S, dims=d,
    plausible=["the cup as lofted ellipses in place of the patient's cast shape", "the 30 mm posterior trim",
               "the cone and pyramid sizes", f"{logo_note} (S1's logo is a graphic of unknown size)",
               "the hollow cone open into the cup"],
    pins_down=["a 2 mm Ti-6Al-4V wall (S1)", "a male pyramid joined to the socket by a cone, so the socket and adapter "
               "are one part, built standing on the pyramid on an Arcam A2 at 0.05 mm layers (S1)",
               f"the mass: this model's titanium ({m_ti:.0f} g) plus a 3 mm PP inner socket ({m_pp:.0f} g) is "
               f"{m_ti + m_pp:.0f} g, against S1's 527 g", "over 4025 N in a simplified ISO 10328 P5 static test, "
               "against 3170 N for the conventional socket (S1)"],
    still_guessed=["the socket's shape and size (patient-specific)", "the logo's real outline and size",
                   "the vacuum valve, which S1 mentions at the distal end (not drawn)"],
    min_wall=wl, min_hole=None, section_axis="x", section_at=0.0, view=(1.0, -1.1, 0.5),
    role="The rigid outer socket of a below-knee prosthesis: the residual limb in its PP inner socket sits in it, and "
         "the pyramid at its distal end connects it to the pylon and foot. S1 printed it in one piece with the pyramid, "
         "in titanium, to replace a laminated socket with a separate adapter, and tested it to the ISO 10328 static load.",
    method=f"""
1. S1 gives the 2 mm wall, the integrated cone and pyramid, the logo through the front, the build orientation and the
   mass (527 g with the inner socket), no overall sizes.
2. The cup is lofted through ellipses from {v("distal_ml"):.0f} x {v("distal_ap"):.0f} mm at its distal end to
   {v("brim_ml"):.0f} x {v("brim_ap"):.0f} mm at the brim, {Ls:.0f} mm higher, with a 2 mm wall; the posterior brim is
   trimmed about {pt:.0f} mm lower.
3. A hollow cone {v("cone_h"):.0f} mm tall narrows to {v("cone_d"):.0f} mm and closes on a {v("floor_t"):.0f} mm floor;
   below it a male pyramid {v("pyr_h"):.0f} mm tall widens from {v("pyr_small"):.0f} to {v("pyr_large"):.0f} mm square.
4. {logo_note.capitalize()}, {v("logo_h"):.0f} mm tall, are cut through the front wall.
5. Mass check: the titanium is {vol_ti / 1000:.0f} cm3, {m_ti:.0f} g; a 3 mm PP inner socket lining the cup adds about
   {m_pp:.0f} g, so {m_ti + m_pp:.0f} g against S1's stated 527 g.
""",
    section_suggestion="the pyramid, cone and distal cup (about 56 x 50 x 40 mm), or a 47 x 30 mm patch of the 2 mm "
                       "wall with part of the logo, flat on T3",
    print_note="""
At about 102 x 91 x 196 mm the socket is far beyond FT-1's beds. Two pieces are useful: the pyramid with the cone (the
load path of S1's compression test, printed standing on the pyramid as S1 did) at reduced scale on D40, and a patch of
the 2 mm wall with part of the cut letters, which lies flat on T3 (its curvature adds about 6 mm of height). Ti-6Al-4V
EBM is the real route; FT-1 stand-ins are 316L or 17-4PH.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.08, angtol=0.3)
