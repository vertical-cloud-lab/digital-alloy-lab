"""F-22 Raptor cockpit kick-panel bracket, LPBF titanium (Hill AFB, installed December 2018). Reconstruction for
issue 430, redrawn from the U.S. Air Force photo of the installed part (190116-F-OD616-0001, public domain).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PX = 0.102  # mm per pixel in the 2000 px photo, from the assumed 1/4 in hole (62 px across); +-25 %
S = [
    Source("S1", "First metallic 3D printed part installed on F-22", "U.S. Air Force, 75th Air Base Wing Public Affairs",
           "2019-01-17",
           "https://www.af.mil/News/Article-Display/Article/1734558/first-metallic-3d-printed-part-installed-on-f-22/",
           "U.S. government work (public domain); read through the lab network 2026-12-13",
           "the part (a bracket in the cockpit kick panel assembly, replacing a corrosion-prone aluminum part), "
           "process (laser powder bed fusion, titanium), installation (December 2018), validation plan"),
    Source("S2", "Photo 190116-F-OD616-0001: the printed part beside the aluminum part it replaces", "U.S. Air Force",
           "2019-01-16", "https://media.defense.gov/2019/Jan/17/2002080684/2000/2000/0/190116-F-OD616-0001.JPG",
           "U.S. Air Force photo, public domain (committed, downsized to 1200 px)",
           "plan-view shape: flat top pad with a through hole, concave sloped wings, chamfered front; all sizes "
           "scaled from the hole"),
    Source("S3", "F-22 Raptor fitted with 3D printed titanium part", "3D Printing Industry", "2019-01-18",
           "https://3dprintingindustry.com/news/f-22-raptor-fitted-with-3d-printed-titanium-part-147384/",
           "copyrighted, cited only", "names the part as a cockpit kick panel bracket"),
]
d = {
    "hole_dia": Dim(6.35, "assumed 1/4 in fastener clearance; 62 px in S2", "+-1.5 mm",
                    note="sets the photo scale (0.102 mm/px)"),
    "length": Dim(760 * PX, "S2, 760 px end to end (plan view)", "+-25 %"),
    "width": Dim(375 * PX, "S2, 375 px from the back face to the front edge", "+-25 %"),
    "pad_len": Dim(275 * PX, "S2, flat top pad 275 px long", "+-25 %"),
    "pad_wid": Dim(225 * PX, "S2, flat top pad 225 px deep", "+-25 %"),
    "height": Dim(18.0, "est.: the 150 px front chamfer read as 45 deg, plus a 3 mm vertical land", "+-6 mm"),
    "end_height": Dim(4.0, "est.: the wings run down to a low land at each end", "+-2 mm"),
    "wing_radius": Dim(30.0, "S2, the concave shading of each wing (est. radius)", "+-10 mm"),
}
L, W, H = d["length"].value, d["width"].value, d["height"].value
pl, pw = d["pad_len"].value, d["pad_wid"].value
he = d["end_height"].value
# side profile (x along the length, z up): flat pad in the middle, wings sloping to a low land at each end
prof = (cq.Workplane("XZ")
        .moveTo(-L / 2, 0).lineTo(L / 2, 0).lineTo(L / 2, he)
        .threePointArc((pl / 2 + (L / 2 - pl / 2) * 0.45, he + (H - he) * 0.35), (pl / 2, H))
        .lineTo(-pl / 2, H)
        .threePointArc((-(pl / 2 + (L / 2 - pl / 2) * 0.45), he + (H - he) * 0.35), (-L / 2, he))
        .close())
body = prof.extrude(-W)  # XZ workplane normal is -Y; extrude toward +Y from the back face at y = 0
# front chamfer: a 45 deg cut from the pad's front edge down to a 3 mm land at the front
ch = W - pw
cutter = (cq.Workplane("YZ").moveTo(pw, H + 1).lineTo(W + 1, H + 1).lineTo(W + 1, 3.0).lineTo(W, 3.0)
          .lineTo(pw, H).close().extrude(L + 2).translate((-(L + 2) / 2, 0, 0)))
body = body.cut(cutter)
body = body.cut(cq.Workplane("XY").center(0, pw / 2).circle(d["hole_dia"].value / 2).extrude(H + 2))

part = Part(
    slug="f22-cockpit-kick-panel-bracket",
    name="F-22 Raptor cockpit kick-panel bracket (LPBF titanium, Hill AFB, 2018)",
    catalog_id="f22-cockpit-kick-panel-bracket",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="C",
    grade_reason="plan-view shape and proportions from a public-domain U.S. Air Force photo of the installed part "
                 "(S2), scaled from an assumed 1/4 in hole (+-25 %); the height and the wing curvature are estimates.",
    sources=S,
    dims=d,
    plausible=["the height (18 mm) and the 3 mm front land: the photo is a near plan view and does not show them",
               "Ti-6Al-4V: S1 says titanium powder, not the grade"],
    pins_down=["the topology: a flat pad with one through hole between two concave sloped wings, a chamfered front, "
               "a flat back face against the kick-panel structure", "length to width to pad proportions (S2, +-3 %)"],
    still_guessed=["absolute scale (hinges on the hole being 1/4 in)", "height and any features on the hidden back "
                   "and bottom faces", "whether the hole is countersunk"],
    min_wall=3.0, min_hole=d["hole_dia"].value,
    section_axis="x", view=(0.6, 1.0, 0.8),
    role="A small secondary bracket in the F-22's cockpit kick-panel assembly. The aluminum original corroded and was "
         "replaced in 80 % of depot visits; the printed titanium one was the first metal AM part installed on an "
         "operational F-22 (December 2018), to be monitored in service before fleet-wide use (S1).",
    method="""
1. S2 is a near plan view (the floor's fastener heads are round), so the bracket's outline is read straight off
   the photo: 760 x 375 px overall, a 275 x 225 px flat pad, a 62 px hole.
2. The scale comes from assuming the hole is a 1/4 in fastener clearance (6.35 mm): 0.102 mm/px, +-25 %. The pin
   beside it (about 60 px) is consistent with a 1/4 in pin.
3. Heights are not visible in a plan view. The front chamfer's 150 px band is read as a 45 deg face, which with a
   3 mm land gives about 18 mm; the wings are drawn as concave arcs down to a 4 mm land at each end, following
   their shading.
""",
    section_suggestion="the whole bracket at 0.6x on the T3 plate, or a full-size 11 mm-tall slice of the pad and one wing",
    print_note="""
At about 78 x 38 x 18 mm the bracket is 7 mm too tall for the T3 plate's 11 mm builds. Print it at 0.6x lying as
installed, or full size as an 11 mm slice through the pad and one wing; both keep the concave wing, which builds
without supports up to about 45 deg. In AlSi10Mg it is a shape check only; the real part is titanium.
""",
    images=[("ref-usaf-190116-F-OD616-0001.jpg", "S2", "U.S. Air Force photo, public domain",
             "the printed bracket installed in the kick panel (plan view), downsized to 1200 px")],
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
