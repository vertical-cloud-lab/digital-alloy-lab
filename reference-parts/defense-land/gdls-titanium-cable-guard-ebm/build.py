"""Titanium cable guard for a US ground combat vehicle, electron-beam powder-bed printed by GE Additive for General
Dynamics Land Systems (2019), replacing an 18-part welded steel guard. Reconstruction for issue 575 from GE Additive's
photos (the printed guard beside the old steel one, and both held by GDLS specialists, hands for scale).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "GE Additive and General Dynamics Land Systems collaborate on 3D printed metal part for US ground "
                 "combat vehicle", "3DPrint.com", "2019-05-24",
           "https://3dprint.com/245066/ge-additive-dynamic-land-systems-collaborate-on-3d-printed-metal-part-us-ground-combat-vehicle/",
           "copyrighted, cited only (photos kept out of the repo)",
           "'a titanium cable guard', printed at GDLS's Pittsburgh production site, to 'replace an older 18-part steel "
           "component', production on EBM Q20plus machines; GE Additive photo 'Additive specialists from GDLS "
           "demonstrating cable guard evolution' (GEADPR019, 777 x 495 px: the old steel guard and the printed guard "
           "held in hands, in front of a vehicle display marked 'M1A...'); a second GE Additive photo (764 x 436 px) "
           "of the printed guard beside the steel one on the floor, from which the shape is read"),
    Source("S2", "GE Additive to assist General Dynamics Land Systems with metal Additive Manufacturing incorporation",
           "Metal AM magazine", "2019-05",
           "https://www.metal-am.com/ge-additive-to-assist-general-dynamics-land-systems-with-metal-additive-manufacturing-incorporation/",
           "copyrighted, cited only", "second account, read from its Internet Archive copy (the site blocks the "
           "runner): replaces an 18-piece welded steel component with an 85 % weight saving; built on Arcam EBM Q20plus "
           "systems at GE Additive's Pittsburgh facility"),
]
# Scale: in S1's hand-held photo the fingers (about 18-20 mm) span about 15 px and the thumb (about 21 mm) about 13
# px, so about 1.3 mm/px (+-25 %). There the printed guard's flange spans about 63 px (about 82 mm) and its tube about
# 32 px (about 41 mm with paint and shading). The floor photo then gives the other proportions against the flange.
d = {
    "flange_w": Dim(85.0, "S1 hand-held photo, the flange spans about 63 px at about 1.3 mm/px (fingers and thumb "
                          "for scale)", "+-25 %", note="sets the scale of the rest"),
    "flange_t": Dim(5.0, "est.: thin mounting plate (S1 floor photo, edge seen at low resolution)", "+-2 mm"),
    "bolt_sq": Dim(68.0, "S1 floor photo, the four holes sit near the tab ends, about 0.8 of the flange width apart",
                   "+-15 %"),
    "bolt_hole": Dim(9.0, "est.: M8 clearance; holes about 0.1 of the flange width in the floor photo", "+-2 mm"),
    "scallop_r": Dim(18.0, "S1 floor photo, the flange edges are scalloped between the four bolt tabs", "+-40 %"),
    "tube_od": Dim(34.0, "S1 floor photo, the tube is about 0.4 of the flange width across", "+-20 %"),
    "tube_id": Dim(24.0, "est.: a hollow tube carrying the cable (wall about 5 mm)", "+-30 %"),
    "rise": Dim(25.0, "S1 floor photo, the tube leaves the flange square before bending (straight run est.)",
                "+-50 %"),
    "bend_r": Dim(45.0, "S1 floor photo, the tube turns through about 90 deg on a radius about half the flange width",
                  "+-30 %"),
    "run": Dim(40.0, "S1 floor photo, straight run after the bend before the trough", "+-40 %"),
    "trough_w": Dim(62.0, "S1 floor photo, the open V trough at the end is about 0.7 of the flange width across",
                    "+-25 %"),
    "trough_l": Dim(45.0, "S1 floor photo, trough length about half the flange width", "+-30 %"),
    "trough_t": Dim(4.0, "est.: trough wall", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
W, tf = v("flange_w"), v("flange_t")
ro, ri = v("tube_od") / 2, v("tube_id") / 2
h0, rb, run = v("rise"), v("bend_r"), v("run")
zc = h0 + rb  # tube axis height after the bend
xe = rb + run  # x at the tube's end

# flange in the XY plane (z = -tf..0), seated on the hull; the tube rises along +z, bends toward +x
flange = cq.Workplane("XY").workplane(offset=-tf).rect(W, W).extrude(tf).edges("|Z").fillet(12.0)
for (x, y) in ((W / 2 + 8, 0), (-W / 2 - 8, 0), (0, W / 2 + 8), (0, -W / 2 - 8)):
    flange = flange.cut(cq.Workplane("XY").workplane(offset=-tf - 1).center(x, y).circle(v("scallop_r")).extrude(tf + 2))
p = v("bolt_sq") / 2
for sx in (-1, 1):
    for sy in (-1, 1):
        flange = flange.cut(cq.Workplane("XY").workplane(offset=-tf - 1).center(sx * p, sy * p)
                            .circle(v("bolt_hole") / 2).extrude(tf + 2))
m = rb * (1 - 0.70710678)
path = (cq.Workplane("XZ").moveTo(0, -tf / 2).lineTo(0, h0)
        .threePointArc((m, h0 + rb * 0.70710678), (rb, zc)).lineTo(xe, zc))
tube = cq.Workplane("XY").workplane(offset=-tf / 2).circle(ro).circle(ri).sweep(path, transition="round")
body = flange.union(tube)
body = body.cut(cq.Workplane("XY").workplane(offset=-tf - 1).circle(ri).extrude(tf + 1.5))  # cable passage
# open V trough continuing from the tube end, apex down
tw, tt = v("trough_w") / 2, v("trough_t") * 1.41421356
za = zc - ro  # outer apex level with the tube's underside
top = za + tw
vprof = (cq.Workplane("YZ").workplane(offset=xe - 5).polyline(
    [(-tw, top), (0, za), (tw, top), (tw - tt, top), (0, za + tt), (-tw + tt, top)]).close()
    .extrude(v("trough_l") + 5))
body = body.union(vprof)
gusset = (cq.Workplane("XZ").polyline([(-ro + 2, 0), (-ro - 16, 0), (-ro + 2, h0 + 6)]).close()
          .extrude(2.0, both=True))
body = body.union(gusset)

part = Part(
    slug="gdls-titanium-cable-guard-ebm",
    name="Titanium cable guard for a US ground combat vehicle, EBM printed (GDLS with GE Additive, 2019)",
    catalog_id="gdls-titanium-cable-guard-ebm", material="Ti-6Al-4V",
    process="EBM (electron-beam powder bed fusion, GE Additive Arcam Q20plus)",
    grade="C",
    grade_reason="shape read from GE Additive's floor photo of the printed guard beside the 18-part steel guard (S1): "
                 "a four-hole mounting flange with scalloped edges, a hollow tube that leaves it square and turns "
                 "through about 90 deg, and an open V trough at the end. Size scaled from the hands in GE Additive's "
                 "hand-held photo (fingers and thumb, about 1.3 mm/px, +-25 %). S1 says titanium; Ti-6Al-4V (the "
                 "usual EBM alloy) is assumed.",
    sources=S, dims=d,
    plausible=["a hollow tube (the cable is taken to run inside it, as in the steel box guard)",
               "the single gusset between flange and tube", "the trough as a plain 90 deg V",
               "the tube path as one 90 deg bend (the photo shows a smoother S)"],
    pins_down=["one printed titanium part replacing an 18-part welded steel guard (S1)",
               "flange with four bolt holes, curved tubular arm, open trough at the end (S1 floor photo)",
               "about 85 mm across the flange and about 170 mm long overall (S1 hand-held photo)",
               "EBM on GE Additive Q20plus machines (S1)"],
    still_guessed=["every size to +-25 %", "wall thicknesses and whether the tube is closed", "the alloy grade",
                   "the vehicle (S1 says only 'US ground combat vehicle'; the photo was taken in front of an "
                   "Abrams-marked display)"],
    min_wall=v("trough_t"), min_hole=v("bolt_hole"), section_axis="y", view=(1.0, -1.4, 0.9),
    role="Guard that protects a cable run where it leaves the hull or a mounting face of a US ground combat vehicle "
         "(the vehicle is not named in S1; GE Additive's photo was taken in front of an Abrams display). The OEM "
         "guard was an 18-part welded steel box; GDLS and GE Additive redesigned it as one titanium part, printed "
         "by electron-beam melting, as the first metal-printed part planned for a US ground combat vehicle, with "
         "production on EBM Q20plus machines (S1); a weight reduction of about 85 % was reported (S2).",
    method="""
1. GE Additive's floor photo (S1) shows the printed guard beside the old steel guard: a four-hole flange with
   scalloped edges, a tube leaving it square and turning about 90 deg, and an open V trough at the far end. The
   steel guard is a welded box channel with a four-hole flange and a sloped end.
2. In the hand-held photo (S1) the fingers and thumb give about 1.3 mm/px: the printed guard's flange is about 82
   mm across and its tube about 34-41 mm.
3. Drawn: an 85 mm flange (holes on a 68 mm square), a 34/24 mm hollow tube rising 25 mm and bending 90 deg on a
   45 mm radius, a 40 mm straight run and a 62 mm wide V trough 45 mm long, plus one gusset.
""",
    section_suggestion="the flange with its four holes, scallops and the tube's root: about 85 x 85 mm (too wide for T3), so a 47 mm strip across the flange through two holes and the tube root, 11 mm tall",
    print_note="""
At about 172 x 85 x 92 mm the guard does not fit FT-1's beds at full size; a 0.18x copy fits the D40 plate. The
useful full-size pieces are a 47 mm-wide strip of the flange through two bolt holes and the tube's root (about 85 x
47 mm, 11 mm tall), or the V trough's end (62 mm wide, its 4 mm walls a good thin-wall test). The real part is EBM
titanium; Ti-6Al-4V by LPBF is the close stand-in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
