"""Aluminum bronze hatch knob (the T-handle of a deck hatch dog) made at sea aboard MV Asterix during RIMPAC 2026 by the
Naval Postgraduate School's CAMRE and the Tennessee Army National Guard on a SPEE3D XSPEE3D cold spray printer.
Grade D: a SPEE3D photo shows the printed knob fitted on a hatch beside an original one ("Left: original. Right: SPEE3D
EMU version."), and another shows it as sprayed on the build plate. The shape (a round hub with a T-bar of two tapered
arms, flush on top, and a small hole in the top) is read from the photos; nothing of known size is beside it, so the size
is estimated (+-30 %). Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PHOTO = "https://www.spee3d.com/wp-content/uploads/2026/08/"
S = [
    Source("S1", "SPEE3D joint-force partners use cold spray to produce parts at sea", "SPEE3D", "2026-08-25",
           "https://www.spee3d.com/spee3d-joint-force-partners-use-cold-spray-to-produce-parts-at-sea/", "copyrighted, cited only",
           "eight parts printed at sea aboard MV Asterix on the EMU; captions: the aluminium bronze hatch knob printed with CAMRE NPS's "
           "XSPEE3D on MV Asterix, and CAMRE NPS and TNARNG making it on board"),
    Source("S2", "Photo: CAMRE NPS and TNARNG manufacture an aluminium bronze hatch knob on MV Asterix", "SPEE3D", "2026-08",
           PHOTO + "CAMRE-NPS-and-TNARNG-manufacture-Aluminium-Bronze-Hatch-Knob-on-MV-Asterix-1200x904.jpeg", "copyrighted, cited only",
           "the machined knob fitted on a deck hatch's dog pad beside an original ball-ended handle (Marine Link's caption: "
           "'Left: original. Right: SPEE3D EMU version.')"),
    Source("S3", "Photo: aluminium bronze hatch knob printed with the CAMRE NPS XSPEE3D on MV Asterix", "SPEE3D", "2026-08",
           PHOTO + "Aluminium-Bronze-Hatch-Knob-printed-with-CAMRE-NPS-XSPEE3D-on-the-MV-Asterix-at-RIMPAC-2026-1200x904.jpeg",
           "copyrighted, cited only", "the knob as sprayed on the build plate inside the printer, the T-bar flat on the plate and the hub "
           "standing up from it"),
    Source("S4", "Cold spray metal 3D printing goes to sea", "Marine Link", "2026-08-19",
           "https://www.marinelink.com/news/cold-spray-metal-d-printing-goes-sea-542225", "copyrighted, cited only",
           "the photos with captions; 29 of the 32 parts were heat treated and machined"),
    Source("S5", "SPEE3D takes cold spray printing to sea", "Metal Tech News", "2026-08-28",
           "https://www.metaltechnews.com/story/2026/09/02/tech-bytes/spee3d-takes-cold-spray-printing-to-sea/2934.html",
           "copyrighted, cited only", "the knob was manufactured directly aboard the vessel while it was underway"),
    Source("S6", "Aluminum Bronze (material page)", "SPEE3D", "accessed 2026-12-18",
           "https://www.spee3d.com/material/cual8-2/", "copyrighted, cited only", "Al 7-8 %, Cu balance; heat treated properties"),
]
# S2 (1200 x 904 px): hub about 67 px across, right arm about 167 px from the hub axis, arm about 27 px tall at the hub;
# the only hand in the frame stands behind the hatch, so the scale is a guess of about 0.45 mm/px (fingers 30 px read as
# 18 mm at about 1.3 times the knob's distance).
d = {
    "span": Dim(150.0, "S2 photo: arm about 167 px from the hub axis at an estimated 0.45 mm/px", "+-30 %"),
    "hub_d": Dim(30.0, "S2 photo: about 67 px, est. 0.45 mm/px", "+-30 %"),
    "hub_h": Dim(34.0, "S2 photo: hub height about half the arm length; est.", "+-30 %"),
    "arm_h_root": Dim(18.0, "S2 photo: arm depth at the hub about 0.6 of the hub width", "+-30 %"),
    "arm_t_root": Dim(16.0, "S2 photo: arm thickness at the hub; est.", "+-30 %"),
    "arm_h_tip": Dim(13.0, "S2 photo: the arms taper toward the tips", "+-30 %"),
    "arm_t_tip": Dim(13.0, "S2 photo: the arms taper toward the tips; est.", "+-30 %"),
    "bore_d": Dim(16.0, "est.: socket for the hatch dog's spindle (not visible)", "+-4 mm"),
    "bore_depth": Dim(22.0, "est.: socket depth", "+-6 mm"),
    "top_hole": Dim(7.0, "S2 photo: small hole in the top of the hub (a screw or pin into the spindle; est.)", "+-2 mm"),
}
v = lambda k: float(d[k].value)
half, hub_r, hh = v("span") / 2, v("hub_d") / 2, v("hub_h")
hub = cq.Workplane("XY").circle(hub_r).extrude(hh)
# arms: lofted from a root section inside the hub to a smaller tip section, tops flush with the hub top (z = hh)
x0 = 0.6 * hub_r
arm = (cq.Workplane("YZ").workplane(offset=x0).center(0, hh - v("arm_h_root") / 2).rect(v("arm_t_root"), v("arm_h_root"))
       .workplane(offset=half - x0).center(0, (v("arm_h_root") - v("arm_h_tip")) / 2).rect(v("arm_t_tip"), v("arm_h_tip")).loft())
arm = arm.edges("|Z and >X").chamfer(2.0)
knob = hub.union(arm).union(arm.mirror("YZ"))
knob = knob.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore_d") / 2).extrude(v("bore_depth") + 1))
knob = knob.cut(cq.Workplane("XY").workplane(offset=v("bore_depth") - 1).circle(v("top_hole") / 2).extrude(hh))
SHAPE = cq.Workplane("XY").add(knob.val())
part = Part(
    slug="rimpac2026-asterix-al-bronze-hatch-knob", sources=S, dims=d,
    name="Hatch knob (T-handle of a deck hatch dog), MV Asterix at RIMPAC 2026: aluminum bronze, cold spray printed at sea",
    catalog_id="rimpac2026-asterix-al-bronze-hatch-knob",
    material="CuAl8 (C61000)",
    process="cold spray (SPEE3D XSPEE3D, part of CAMRE NPS's Expeditionary Manufacturing Unit, aboard MV Asterix), machined (S1, S2)",
    grade="D",
    grade_reason="the shape is read from two SPEE3D photos (S2, S3), but nothing of known size is beside the knob, so every dimension is "
                 "an estimate (+-30 %).",
    plausible=["150 mm span, 30 mm hub, 34 mm tall", "a 16 mm spindle socket and a 7 mm screw hole through the top",
               "CuAl8 (C61000) as the density key: S1 says 'aluminium bronze', and SPEE3D's aluminum bronze is Al 7-8 %, Cu balance (S6)"],
    pins_down=["a round hub with a T-bar of two tapered arms, flush on top, and a small hole in the top (S2)",
               "printed with the T-bar flat on the build plate and the hub standing up (S3)",
               "aluminum bronze, printed at sea aboard MV Asterix during RIMPAC 2026 (S1, S5), shown fitted on a hatch dog pad (S2)"],
    still_guessed=["every dimension (+-30 %)", "the socket and how it is fixed to the spindle", "the alloy's exact grade"],
    min_wall=5.0, min_hole=7.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.8),
    role="Handle that turns a dog (clamp) of a weathertight deck hatch; the original is a ball-ended cast handle.",
    method="S2 shows the printed knob on a hatch dog's square pad beside an original ball-ended handle: a round hub rising from the pad, "
           "with two tapered rectangular arms at the top, flush with the hub's top, and a small hole in the middle of the top. S3 shows it "
           "as sprayed on the build plate, T-bar down. The hub is about 67 px across and each arm reaches about 167 px from the hub axis; "
           "with no part of known size beside it, the scale is taken as about 0.45 mm/px (a hand behind the hatch, fingers about 30 px, "
           "read as 18 mm at about 1.3 times the distance), giving a 150 mm span.",
    section_suggestion="an 11 mm-thick slice through the hub axis and one arm (75 x 34 mm) fits T3 at full size",
    print_note="150 x 30 x 34 mm (est.): too long for FT-1 at full size. Print it scaled to fit T3 with the T-bar flat, as S3 shows it was "
               "sprayed, or a full-size slice of the hub and one arm.",
    notes="Earlier runs screened this knob out because its installation was not stated; S2 shows it fitted on the hatch. The cover box "
          "made for the same ship by reachback ashore is cataloged separately.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.15)
