"""Stainless steel sprocket bushing for the reverse osmosis (RO) pump drive aboard USS Somerset (LPD 25), printed and machined
aboard during RIMPAC 2024 on Snowbird Technologies' hybrid wire DED machine (SAMM Tech: a Meltio wire-laser head with a CNC),
embarked in a 10 ft container by the Naval Postgraduate School's CAMRE team, after a component of the RO pump shattered.
Grade D: public-domain photos show the part as printed (a short cylinder on its baseplate), being fitted into the center of
a large toothed sprocket, and installed (NPS photo 240718-M-M0302-1003): a split taper bushing face with three screw holes and
a central bore. The size is scaled from the fingers beside it in an 800 px photo (+-25 %); the taper, length and bore are
estimates. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D printer solves engineering challenges onboard USS Somerset", "US Navy via DVIDS", "2024-07-19",
           "https://www.dvidshub.net/news/476635/3d-printer-solves-engineering-challenges-onboard-uss-somerset", "US-gov public domain",
           "a critical component of the reverse osmosis pump shattered; metal hybrid machine; no dimensions"),
    Source("S2", "Sailor and Marine adjust final fitting of 3D printed component aboard USS Somerset (DVIDS image 8537212)", "US Navy via DVIDS", "2024-07-16",
           "https://www.dvidshub.net/image/8537212/sailor-and-marine-adjust-final-fitting-3d-printed-component-aboard-uss-somerset", "US-gov public domain",
           "the printed part fitted into the center of a large toothed sprocket; also images 8537198 (cutting the baseplate) and 8537207"),
    Source("S3", "Impact at RIMPAC: NPS students enhance fleet readiness with 3D printing technology", "Naval Postgraduate School", "2024-08-16",
           "https://nps.edu/-/impact-at-rimpac-nps-students-enhance-fleet-readiness-with-3d-printing-technology", "US-gov public domain",
           "caption of photo 240718-M-M0302-1003: a 3D-printed stainless steel reverse osmosis pump sprocket bushing being installed; the "
           "Snowbird hybrid wire DED machine embarked on Somerset in a 10 ft container"),
    Source("S4", "USS Somerset employs Meltio's metal 3D printing to overcome mission challenge", "3DPrint.com", "2024-12-12",
           "https://3dprint.com/315190/uss-somerset-employs-meltios-metal-3d-printing-to-overcome-mission-challenge/", "copyrighted, cited only",
           "SAMM Tech combines Meltio's wire-laser deposition with a CNC platform for post-processing; photo of the new part installed"),
    Source("S5", "Edison literature search: dimensions of valves, piping and repairs (wave 9)", "Edison Scientific (this repo)", "2026-12-18",
           "../edison/dimensions-valves-piping-repairs/answer.md", "search output",
           "no published dimension; a 2026 NPS symposium paper places the part on SAMM Tech (Meltio wire-DED head, FANUC-controlled CNC)"),
]
# Scale (S3 photo, 800 x 480 px): the bushing face is about 63 px across and the fingers turning a screw in it about 11 px
# wide, read as 17 mm, so about 1.55 mm/px and a face about 100 mm across (+-25 %).
d = {
    "d_face": Dim(100.0, "S3 photo: face about 63 px across beside fingers about 11 px wide (17 mm)", "+-25 %"),
    "taper": Dim(8.0, "est.: included angle of a standard split taper bushing (Taper-Lock type)", "+-2", unit="deg"),
    "len": Dim(76.0, "S2 (8537198): the printed cylinder stands about as tall as it is wide; est. after machining", "+-20 mm"),
    "bore": Dim(32.0, "S3 photo: the central bore is about 0.3 of the face", "+-8 mm"),
    "key_w": Dim(10.0, "est.: ISO key for a 30-38 mm shaft", "+-2 mm"),
    "key_d": Dim(3.3, "est.: hub keyway depth for a 10 mm key", "+-1 mm"),
    "split": Dim(1.5, "S3 photo: a radial split line through the face (saw cut); width est.", "+-1 mm"),
    "holes": Dim(3, "S3 photo: three screw holes in the face", "+-1", unit="-"),
    "hole_d": Dim(9.0, "est.: about a tenth of the face", "+-3 mm"),
    "hole_pcd": Dim(68.0, "S3 photo: holes at about two thirds of the face diameter", "+-10 mm"),
}
v = lambda k: float(d[k].value)
r1, L = v("d_face") / 2, v("len")
r2 = r1 - L * math.tan(math.radians(v("taper") / 2))
# small end at z = 0, large end (the face seen in S3, flush with the sprocket hub) on top at z = L
body = cq.Workplane("XY").add(cq.Solid.makeCone(r2, r1, L))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore") / 2).extrude(L + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(v("bore") / 2 + v("key_d") / 2 - 0.5, 0)
                .rect(v("key_d") + 1, v("key_w")).extrude(L + 2))
# split along the full length, at 150 deg (S3 shows it up and to the left of the bore)
split = (cq.Workplane("XY").workplane(offset=-1).center((r1 + v("bore") / 2 - 1) / 2, 0).rect(r1 - v("bore") / 2 + 7, v("split"))
         .extrude(L + 2).rotate((0, 0, 0), (0, 0, 1), 150))
body = body.cut(split)
pts = [(v("hole_pcd") / 2 * math.cos(math.radians(t)), v("hole_pcd") / 2 * math.sin(math.radians(t))) for t in (40, 220, 300)]
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(v("hole_d") / 2).extrude(L + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="lpd25-ro-pump-drive-bushing", sources=S, dims=d,
    name="Reverse osmosis pump sprocket bushing, USS Somerset (LPD 25): stainless steel, printed and machined aboard on a hybrid wire DED machine",
    catalog_id="lpd25-ro-pump-drive-bushing",
    material="316L",
    process="laser-wire DED on Snowbird Technologies' SAMM Tech (Meltio head with a CNC), cut from its baseplate and machined aboard (S1-S4)",
    grade="D",
    grade_reason="the form (a split taper bushing with three screw holes and a keyed bore, in a toothed sprocket) is read from public-domain photos "
                 "(S2, S3), but the only scale is a hand in an 800 px photo (+-25 %); the taper, length, bore and key are estimates.",
    plausible=["8 deg included taper (Taper-Lock type) and a 76 mm length", "32 mm bore with a 10 mm key", "three 9 mm through holes on a 68 mm circle",
               "316L as the density key: S3 says stainless steel, and 316L is the usual stainless wire for wire-laser DED"],
    pins_down=["a stainless steel sprocket bushing for the RO pump drive, printed and machined aboard during RIMPAC 2024 (S1, S3)",
               "a split face with three screw holes and a central bore, set in the hub of a large toothed sprocket (S3 photo)",
               "made on a hybrid wire DED machine (Snowbird Technologies' SAMM Tech, a Meltio wire-laser head with a CNC) (S3, S4)"],
    still_guessed=["face diameter (+-25 %)", "taper, length, bore and key", "hole size and positions", "alloy grade"],
    min_wall=6.0, min_hole=1.5,
    section_axis="y", section_at=0.4, view=(1, -1, 0.8),
    images=[("ref-installed.jpg", "S3", "US-gov public domain (US Marine Corps photo 240718-M-M0302-1003, cropped to the bushing)",
             "the installed bushing's face in the sprocket hub: the split, the screw holes and the bore, with fingers for scale")],
    role="Split taper bushing that locks the large toothed sprocket of the reverse osmosis pump drive to its shaft; the pump makes the crew's drinking water (S1, S3).",
    method="S3's photo of the installed part shows a round face set in the hub of a large spoked sprocket, with a radial split line, three screw holes and "
           "a central bore, which is the face of a split taper bushing. The face is about 63 px across and the fingers turning a screw in it about 11 px "
           "wide (17 mm), so about 100 mm. S2's photos show the printed cylinder about as tall as it is wide on its baseplate. A standard 8 deg taper, a "
           "keyed bore and three through holes are drawn.",
    section_suggestion="the bushing (100 x 100 x 76 mm) is too big for FT-1; an 11 mm slice of the face end, with the split, the keyway and the holes, fits D40 at 0.4x or T3 as a half",
    print_note="100 x 100 x 76 mm: no. Print an 11 mm slice of the large end at about 0.4x on D40, or half of it at full size on T3.",
    notes="Earlier versions drew a flanged insert of estimated size in an unstated metal; the NPS article (S3) names it a stainless steel sprocket "
          "bushing. Individuals named in the captions are omitted.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
