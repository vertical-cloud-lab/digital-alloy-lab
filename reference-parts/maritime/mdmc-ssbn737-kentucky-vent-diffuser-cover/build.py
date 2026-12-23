"""Louvered ventilation cover (diffuser) for the Ohio-class submarine USS Kentucky (SSBN 737), aluminum LPBF at Marine
Depot Maintenance Command's Production Plant Barstow (EOS), 2022-2023. Grade D: the layout (one solid half, one half
of concentric arc louvers, a center hub with a tapped hole, a web across the middle) follows the USMC photo (S3, read
from a Wayback copy); nothing in it has a known size, so the 5-6 in size is the catalog row's estimate.
Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "Depot tackles supply chain issues with advanced manufacturing", "Marine Corps Logistics Command (via Seapower Magazine)",
           "2023-09-06", "https://seapowermagazine.org/depot-tackles-supply-chain-issues-with-advanced-manufacturing/",
           "copyrighted (reprint of a USMC release)",
           "cover for a ventilation system on USS Kentucky; drawings re-engineered for printing; aluminum, EOS '400-1'; the "
           "catalog row describes USMC photo 221024-M-ML346-001 (about 13 covers on a table), which is no longer on this page"),
    Source("S2", "Depot tackles supply chain issues with advanced manufacturing", "US Marine Corps Logistics Command", "2023-10-24",
           "https://www.logcom.marines.mil/News/Article/3566744/depot-tackles-supply-chain-issues-with-advanced-manufacturing/",
           "US-gov public domain", "the same release (text only on this page)"),
    Source("S3", "Photo 221024-M-ML346-001: aluminum covers printed by MDMC Production Plant Barstow for USS Kentucky", "US Marine Corps (media.defense.gov)",
           "2023-10-24", "https://www.logcom.marines.mil/News/Article/3566744/depot-tackles-supply-chain-issues-with-advanced-manufacturing/",
           "US-gov public domain", "13 covers on a desk mat, one standing face-up (read for layout; no object of known size)"),
    Source("S4", "Bunkroom ventilation louvre/diffusers (one-page slide)", "Marine Depot Maintenance Command",
           "2024-12-05 (file date)", "https://www.logcom.marines.mil/Portals/184/Docs/Sites/mdmc/files/AM%20SITE/VENT.pdf",
           "US-gov public domain",
           "names the part: 'Aluminum bunkroom ventilation louvre/diffusers printed by Marine Depot Maintenance Command's "
           "Production Plant Barstow using an EOS 400-1 machine for the USS Kentucky'; the same photo as S3, no dimensions"),
]
d = {
    "od": Dim(5.5 * IN, "est.: catalog row reads the photo as about 5-6 in across (not scaled here)", "+-15 mm"),
    "height": Dim(18.0, "est.: shallow louver depth of a ceiling diffuser cover", "+-6 mm"),
    "rim_w": Dim(7.0, "est.", "+-3 mm"),
    "plate_t": Dim(3.0, "est.: solid half", "+-1 mm"),
    "n_louvers": Dim(4, "est.: row: concentric arc-shaped louvers on one half", "+-2", unit="louvers"),
    "louver_t": Dim(2.5, "est.: horizontal thickness of a 45 deg louver (about 1.8 mm normal to it)", "+-0.8 mm"),
    "louver_slant": Dim(10.0, "est.: radial offset from bottom to top edge, so the louvers overlap in plan", "+-4 mm"),
    "hub_d": Dim(20.0, "est.: row: center hub with a tapped hole", "+-5 mm"),
    "tap": Dim(5.0, "est.: tap drill for an M6 mounting screw", "+-1 mm"),
    "web_t": Dim(3.0, "est.: row: radial web across the middle", "+-1 mm"),
}
v = lambda k: float(d[k].value)
R, H = v("od") / 2, v("height")
ri = R - v("rim_w")
rim = cq.Workplane("XY").circle(R).circle(ri).extrude(H)
hub = cq.Workplane("XY").circle(v("hub_d") / 2).extrude(H)
web = cq.Workplane("XY").center(0, 0).rect(2 * ri + 1, v("web_t")).extrude(H)
half_plate = (cq.Workplane("XY").workplane(offset=H - v("plate_t")).circle(ri + 0.5).extrude(v("plate_t"))
              .intersect(cq.Workplane("XY").center(0, -R).rect(2 * R + 2, 2 * R).extrude(H)))
body = rim.union(hub).union(web).union(half_plate)
# louvers: slanted strips revolved through the +Y half (0-180 deg), ends landing on the web
n, lt, sl = int(v("n_louvers")), v("louver_t"), v("louver_slant")
r0s = [v("hub_d") / 2 + 4 + k * (ri - v("hub_d") / 2 - 4 - sl) / (n - 0.6) for k in range(n)]
for r0 in r0s:
    prof = (cq.Workplane("XZ").polyline([(r0, 1.0), (r0 + lt, 1.0), (r0 + lt + sl, H - 1.0), (r0 + sl, H - 1.0)]).close()
            .revolve(180, (0, 0, 0), (0, 1, 0)))
    body = body.union(prof)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("tap") / 2).extrude(H + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="mdmc-ssbn737-kentucky-vent-diffuser-cover", sources=S, dims=d,
    name="Louvered ventilation cover (diffuser), USS Kentucky (SSBN 737): aluminum LPBF, MDMC Production Plant Barstow",
    catalog_id="mdmc-ssbn737-kentucky-vent-diffuser-cover",
    material="AlSi10Mg",
    process="LPBF (EOS, written '400-1'; likely an EOS M 400-1)",
    grade="D",
    grade_reason="the layout follows the USMC photo 221024-M-ML346-001 (S3), which shows nothing of known size, so the "
                 "size is the catalog's 5-6 in estimate; every dimension is an estimate.",
    plausible=["140 mm OD, 18 mm deep, 7 mm rim", "four 45 deg concentric louvers on one half, a 3 mm solid plate on the other",
               "M6 tapped hole in a 20 mm hub; 3 mm web", "AlSi10Mg (S1: aluminum)"],
    pins_down=["round aluminum cover with a solid half and a half of concentric arc louvers, a center hub with a tapped hole and "
               "a radial web; about 13 printed (row's reading of the USMC photo)",
               "printed by MDMC Barstow on an EOS machine from re-engineered drawings; the first AM metal part to fix a supply "
               "problem on Ohio-class submarines (S1)"],
    still_guessed=["every dimension", "louver count, angle and thickness", "how the cover mounts (the hub screw is assumed)"],
    min_wall=1.8, min_hole=5.0,
    section_axis="x", section_at=0.0, view=(0.6, -1.0, 1.1),
    role="Louvered diffuser cover on a bunkroom ventilation outlet of an Ohio-class ballistic missile submarine (S1, S2, S4).",
    method="No dimension is published and the photo the catalog row describes was not on the source pages when this was "
           "built (the Seapower reprint now shows a stock photo). The model follows the row's description: a round cover "
           "with a rim, a solid half-plate, concentric arc louvers on the other half, a center hub with a tapped hole and a "
           "web across the middle. The louvers are drawn at 45 deg and overlap in plan, as on a directional diffuser.",
    section_suggestion="the whole cover (140 mm) is too wide for T3; a full-size 100 x 45 mm segment of the louvered half (11 mm of its 18 mm depth, or the full depth at 0.6x) fits T3",
    print_note="140 x 140 x 18 mm: wider than T3 and taller than its 11 mm. The whole cover fits only at about 0.34x on T3 "
               "or 0.26x on D40 (the 51 mm plate width sets the scale); a full-size segment of the louvered half tests 1.8 mm "
               "louvers at 45 deg, printable without supports if the louvers are oriented toward the build direction.",
    notes="Re-checked 2026-12-18: the USMC photo (221024-M-ML346-001, S3) is retrievable from a Wayback copy of the media.defense.gov file. It shows "
          "13 covers fanned out on a desk mat, with one standing face-up: a round cover with a rim, three to four concentric stepped arc louvers, "
          "a solid sector, a radial rib and a central hub with a threaded hole, matching the model's layout. Nothing in it has a known size (the "
          "desk mat's printed seal is of unknown diameter, no hand or ruler), so the grade stays D. A known size for the mat or the hub screw would fix the scale. "
          "MDMC's own one-page slide (S4, read through the lab's network) names the part a bunkroom ventilation louvre/diffuser and "
          "shows the same photo, again with no dimensions.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
