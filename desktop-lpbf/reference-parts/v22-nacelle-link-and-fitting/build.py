"""NAVAIR V-22 Osprey engine nacelle link and fitting assembly, titanium AM (first flight of a safety-critical printed
part, 2016). Grade C for the link: redrawn from the US Navy photo 160728-N-JM744-166e (public domain) of a NAVAIR
mechanic holding the finished link before installation, scaled from his thumb. The link has a large eye with a
spherical bearing, a smaller eye at the far end and a windowed web between them. The fitting is not shown in any
photo found and stays a plausible clevis fitting. Issue 430. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'NAVAIR marks first flight with 3-D printed, safety-critical parts', 'DSIAC (reprint of US Navy article)', '2016-08-02',
           'https://dsiac.dtic.mil/articles/navair-marks-first-flight-with-3-d-printed-safety-critical-parts',
           'US-gov public domain (Navy release)', 'names the assembly: one of four that attach the engine nacelle to the primary wing structure; titanium; no dimensions'),
    Source('S2', 'NAWCAD members enable Osprey flight with 3D-printed parts', 'Joint Base McGuire-Dix-Lakehurst (US DoD)', '2016',
           'https://www.jbmdl.jb.mil/News/Article-Display/Article/883173/nawcad-members-enable-osprey-flight-with-3d-printed-parts/',
           'US-gov public domain', 'printed at NAWCAD Lakehurst; link and fitting assembly'),
    Source('S4', 'NAVAIR marks first flight with 3-D printed, safety-critical parts (NAVAIR news page with two US Navy photos)',
           'Naval Air Systems Command', '2016-07-29', 'https://www.navair.navy.mil/node/23951',
           'US-gov public domain (both photos credited "U.S. Navy photo")',
           'photo 160728-N-JM744-166e (https://navair-pub-sites.s3.amazonaws.com/160728-N-JM744-166e.jpg, 3110 x 4665 px): '
           'a NAVAIR aviation mechanic holds the printed titanium link in his right hand before fitting it to the MV-22 '
           'nacelle, July 28 2016 (caption); every link dimension here is scaled from his thumb'),
]

d = {
    # scale reference
    'thumb': Dim(21.0, 'reference: adult male thumb breadth near the nail (anthropometric, est.)', '+-3 mm', unit='mm',
                 note='82 px across in the full-resolution photo at the link, so about 0.26 mm/px (+-15 %)'),
    # link, scaled from S4 photo 166e
    'eye1_od': Dim(55.0, 'S4 photo 166e, scaled from the thumb (214 px across the large eye boss)', '+-8 mm', unit='mm'),
    'eye1_bore': Dim(42.0, 'S4 photo 166e, scaled (the polished bearing outer race, about 165 px)', '+-6 mm', unit='mm',
                     note='bore for a pressed-in spherical bearing; the bearing itself is not drawn'),
    'eye1_ball_bore': Dim(14.0, 'S4 photo 166e, scaled (dark bore of the bearing ball, about 55 px)', '+-4 mm', unit='mm',
                          note='sets the clevis pin of the fitting'),
    'eye_t': Dim(12.0, 'S4 photo 166e, scaled from the side band of the large eye (45 px, eye seen about 16 deg from edge-on)', '+-4 mm', unit='mm'),
    'eye2_od': Dim(32.0, 'S4 photo 166e, scaled; partly hidden by the index finger and thumb, perspective corrected', '+-10 mm', unit='mm'),
    'eye2_bore': Dim(20.0, 'S4 photo 166e, est. from the visible polished ring of the small eye', '+-6 mm', unit='mm'),
    'link_cc': Dim(150.0, 'S4 photo 166e: 157 px between eye centers, divided by the 0.26 foreshortening read from the large eye\'s ellipse (56/214 px)', '+-45 mm', unit='mm',
                   note='the link points away from the camera; the least certain link number'),
    'web_w1': Dim(40.0, 'S4 photo 166e, scaled across the side rails next to the large eye (about 140 px, right edge behind the thumb)', '+-8 mm', unit='mm'),
    'web_w2': Dim(26.0, 'est.: web narrows to suit the small eye', '+-8 mm', unit='mm'),
    'web_t': Dim(10.0, 'est.: web a little thinner than the eye bosses', '+-4 mm', unit='mm'),
    'win_l': Dim(35.0, 'S4 photo 166e: dark window 35 px tall between the rails, divided by the 0.26 foreshortening', '+-15 mm', unit='mm'),
    'win_w': Dim(14.0, 'S4 photo 166e, scaled between the side rails', '+-5 mm', unit='mm'),
    # fitting: no photo found
    'fit_ear_t': Dim(8.0, 'est.: clevis ear thickness', '+-3 mm', unit='mm'),
    'fit_gap': Dim(1.0, 'est.: side clearance each side of the eye', '+-1 mm', unit='mm'),
    'fit_reach': Dim(52.0, 'est.: pin center to the fitting base', '+-20 mm', unit='mm'),
    'fit_base_w': Dim(80.0, 'est.: base flange width', '+-25 mm', unit='mm'),
    'fit_base_h': Dim(70.0, 'est.: base flange height', '+-25 mm', unit='mm'),
    'fit_base_t': Dim(8.0, 'est.: base flange thickness', '+-3 mm', unit='mm'),
    'bolt': Dim(9.0, 'est.: four flange bolt holes (about 5/16 in bolts)', '+-3 mm', unit='mm'),
}
v = lambda k: d[k].value

# ---- link: large eye at the origin, small eye at +X, faces in XY (eye bores along Z) ----
L = v('link_cc')
R1, R2 = v('eye1_od') / 2, v('eye2_od') / 2
te, tw = v('eye_t'), v('web_t')
eye1 = cq.Workplane("XY").circle(R1).extrude(te).translate((0, 0, -te / 2))
eye2 = cq.Workplane("XY").center(L, 0).circle(R2).extrude(te).translate((0, 0, -te / 2))
w1, w2 = v('web_w1') / 2, v('web_w2') / 2
web = (cq.Workplane("XY").polyline([(0, -w1), (L, -w2), (L, w2), (0, w1)]).close()
       .extrude(tw).translate((0, 0, -tw / 2)))
link = eye1.union(eye2).union(web)
win = (cq.Workplane("XY").center(L / 2, 0).slot2D(v('win_l'), v('win_w'))
       .extrude(te + 2).translate((0, 0, -te / 2 - 1)))
link = link.cut(win)
link = link.cut(cq.Workplane("XY").circle(v('eye1_bore') / 2).extrude(te + 2).translate((0, 0, -te / 2 - 1)))
link = link.cut(cq.Workplane("XY").center(L, 0).circle(v('eye2_bore') / 2).extrude(te + 2).translate((0, 0, -te / 2 - 1)))

# ---- fitting (plausible): two clevis ears straddling the large eye, on a flange bolted to the wing structure ----
ta, gap, reach = v('fit_ear_t'), v('fit_gap'), v('fit_reach')
zc = te / 2 + gap + ta / 2
fit = None
for s in (-1, 1):
    ear = (cq.Workplane("XY").circle(R1).extrude(ta)
           .union(cq.Workplane("XY").center(-reach / 2, 0).rect(reach, 2 * R1).extrude(ta))
           .translate((0, 0, s * zc - ta / 2)))
    fit = ear if fit is None else fit.union(ear)
bt, bw, bh = v('fit_base_t'), v('fit_base_w'), v('fit_base_h')
base = cq.Workplane("XY").box(bt, bw, bh).translate((-reach - bt / 2, 0, 0))
fit = fit.union(base)
fit = fit.cut(cq.Workplane("XY").circle(v('eye1_ball_bore') / 2).extrude(4 * zc).translate((0, 0, -2 * zc)))
by, bz = bw / 2 - 12, bh / 2 - 12
bolts = (cq.Workplane("YZ").workplane(offset=-reach - bt - 1)
         .pushPoints([(by, bz), (-by, bz), (by, -bz), (-by, -bz)]).circle(v('bolt') / 2).extrude(bt + 2))
fit = fit.cut(bolts)

SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound([link.val(), fit.val()]))

part = Part(
    slug='v22-nacelle-link-and-fitting', sources=S, dims=d,
    name='V-22 Osprey nacelle link and fitting assembly (titanium)',
    catalog_id='v22-nacelle-link-and-fitting',
    material='Titanium (Ti-6Al-4V assumed)',
    process='Powder-bed AM (process not stated)',
    grade='C',
    grade_reason=('Link redrawn from US Navy photo 160728-N-JM744-166e [S4] (public domain), which shows the finished printed '
                  'link in a mechanic\'s hand: the large eye (55 mm), its bearing bores, the eye thickness and the web width are '
                  'scaled from his thumb (about 21 mm, +-15 %). The center distance (150 mm, +-30 %) and window length depend on '
                  'a foreshortening factor read from the large eye\'s ellipse, and the small eye is partly hidden. Nothing is '
                  'stated. The fitting appears in no photo found and is a plausible clevis fitting (grade D on its own).'),
    plausible=['the whole fitting: two clevis ears on a four-bolt flange, all sizes', 'the small eye\'s bore and the web taper toward it',
               'web thickness', 'which eye the fitting holds (drawn at the large eye)'],
    pins_down=['one of four link-and-fitting assemblies attaching the V-22 engine nacelle to the wing; titanium [S1]',
               'the link is a two-eye link: a large eye with a pressed-in spherical bearing, a smaller eye at the far end, and a windowed web between them [S4 photo 166e]',
               'large eye about 55 mm across and about 12 mm thick, bearing housing about 42 mm, bearing bore about 14 mm (scaled) [S4]'],
    still_guessed=['center distance (+-30 %)', 'small eye size (+-30 %)', 'every fitting dimension', 'web thickness'],
    min_wall=6.5,
    min_hole=9.0,
    section_axis='z',
    view=(1, -1, 0.8),
    role=('One of four link and fitting assemblies that attach a V-22 engine nacelle to the primary wing structure; printed in '
          'titanium at NAWCAD Lakehurst, and the first safety-critical printed part to fly on a Navy aircraft (MV-22B, Patuxent '
          'River, July 29 2016) [S1][S4]. The link carries nacelle loads into the fitting, which bolts to the wing structure.'),
    method="""
1. S4's photo 160728-N-JM744-166e (3110 x 4665 px, US Navy, public domain) shows the printed link in a NAVAIR mechanic's
   right hand, held about 16 deg from edge-on just before installation. The large eye's polished outer face is an
   ellipse 214 px wide and 56 px deep, so lengths along the link axis appear at 0.26 of their true size.
2. Scale: the thumb is 82 px across near the nail, taken as 21 mm (adult male, +-3 mm), giving about 0.26 mm/px. The
   hand and link are at nearly the same distance from the camera.
3. Across the image (true size): large eye boss 214 px = 55 mm; bearing outer race about 165 px = 42 mm (the housing
   bore); bearing ball bore about 55 px = 14 mm; web across the rails about 140 px = 36-40 mm; window width 14 mm.
   The eye's side band is 45 px = 12 mm thick.
4. Along the link (foreshortened): eye centers 157 px apart, so about 150 mm true (+-45 mm); window 35 px tall, so
   about 35 mm. The small eye shows about 64 px of polished ring between the fingers; with perspective it is drawn
   32 mm across with a 20 mm bore.
5. The fitting appears in neither S4 photo; it is drawn as two 8 mm clevis ears straddling the large eye on an
   80 x 70 x 8 mm flange with four 9 mm bolt holes, all estimates.
""",
    section_suggestion='the large eye with 30 mm of web (55 x 40 x 12 mm, lying flat) full size on the T3 plate, or the whole link at 0.5x',
    print_note=("The link alone is about 194 x 55 x 12 mm; the assembly with the fitting about 226 x 80 x 70 mm. Lying flat, "
                "the link is only 12 mm thick, so **the large eye and the start of the web** (55 x 40 x 12 mm) fit the T3 plate "
                "full size if trimmed to 11 mm thick, and the whole link fits at 0.5x (97 x 28 x 6 mm). It checks the 6.5 mm "
                "wall around the bearing housing and the windowed web. Titanium is not an FT-1 alloy yet."),
    images=[("ref-usn-160728-N-JM744-166-link-in-hand.jpg", "S4", "U.S. Navy photo, public domain",
             "a NAVAIR mechanic holds the printed titanium link before installing it in the MV-22 nacelle (downsized to 1200 px)"),
            ("ref-usn-160728-N-JM744-166-crop.jpg", "S4", "U.S. Navy photo, public domain",
             "full-resolution crop of the link in his hand: large eye with spherical bearing, windowed web, small eye behind the fingers")],
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
