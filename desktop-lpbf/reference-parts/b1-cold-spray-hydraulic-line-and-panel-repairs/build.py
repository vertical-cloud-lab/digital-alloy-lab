"""B-1 bomber cold-spray repairs of hydraulic lines and forward equipment bay (FEB) panels. Grade D, topology from
US Air Force photos: the 28th Bomb Wing's poster (DVIDS 2398159) shows the FEB panel repair as worn, elongated
countersunk fastener holes (steel fasteners in an aluminum panel) filled with cold-spray deposit, ground flush and
re-drilled to OEM size, and DVIDS 2398157 shows a row of countersunk edge holes being sprayed. No photo has a usable
scale, so sizes are estimates. The hydraulic tube with a sprayed band is unchanged. Issue 430.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'Army researchers develop cold-spray system, transition to industry', 'US Army', '2015-05',
           'https://www.army.mil/article/148465/Army_researchers_develop_cold_spray_system__transition_to_industry/',
           'US-gov public domain', 'B-1 repairs (hydraulic lines and panels) in service about 3,000 flight hours; text only, no certification'),
    Source('S3', 'Cold War technology savior for aging B-1s', '28th Bomb Wing Public Affairs (US Air Force, via DVIDS)', '2016-02-11',
           'https://www.dvidshub.net/news/188640/cold-war-technology-savior-aging-b-1s',
           'US-gov public domain', '28th Maintenance Group at Ellsworth AFB repairs B-1 parts by cold spray with SDSMT; about $225,000 saved per equipment bay panel; text only'),
    Source('S4', 'Cold War technology savior for aging B-1s [Image 2 of 2] (VIRIN 160120-F-SE307-034)', 'US Air Force (28th Bomb Wing, via DVIDS)', '2016-01-25',
           'https://www.dvidshub.net/image/2398159/cold-war-technology-savior-aging-b-1s',
           'US-gov public domain (U.S. Air Force photo)', '28th Bomb Wing poster: FEB panel photo, "Typical Damage on FEB Fastener Holes" (chafing wear from repeated opening and closing, steel fastener in an aluminum panel; damaged elongated countersunk hole) and "Repaired Surface" (deposited material ground flush, hole filled and re-drilled back to OEM specifications)'),
    Source('S5', 'Cold War technology savior for aging B-1s [Image 1 of 2] (VIRIN 130131-F-FM358-013)', 'US Air Force (via DVIDS)', '2013-01-31',
           'https://www.dvidshub.net/image/2398157/cold-war-technology-savior-aging-b-1s',
           'US-gov public domain (U.S. Air Force photo)', 'cold spray of an aircraft panel at SDSMT: a row of countersunk holes along a primed panel edge, each with an abraded prep area, one with a fresh deposit ring'),
]
d = {
    # hydraulic tube (unchanged; no photo found)
    'tube_od': Dim(19.05, 'est.: 3/4 in hydraulic tube', '+-6 mm', unit='mm', note=''),
    'tube_wall': Dim(1.2, 'est.', '+-0.5 mm', unit='mm', note=''),
    'tube_len': Dim(120.0, 'est.', '+-40 mm', unit='mm', note=''),
    'sleeve_len': Dim(30.0, 'est.: sprayed repair band', '+-15 mm', unit='mm', note=''),
    'sleeve_thk': Dim(1.0, 'est.', '+-0.6 mm', unit='mm', note=''),
    # FEB panel edge coupon: topology from S4 and S5, sizes estimated
    'panel_l': Dim(100.0, 'est.: coupon along the fastener row (three holes), sized to fit the T3 plate', '+-30 mm', unit='mm', note='the real FEB panel is a large curved skin (S4 photo); its curvature is ignored over a coupon'),
    'panel_w': Dim(45.0, 'est.: coupon width from the edge', '+-15 mm', unit='mm', note=''),
    'panel_t': Dim(3.2, 'est.: 0.125 in aluminum skin, thick enough for a flush countersink', '+-1 mm', unit='mm', note=''),
    'hole_d': Dim(6.6, 'est.: clearance for a 1/4 in steel fastener (S4 says steel fasteners)', '+-1.5 mm', unit='mm', note=''),
    'csk_d': Dim(12.7, 'est.: 100 deg flush countersink for a 1/4 in head', '+-2 mm', unit='mm', note=''),
    'csk_angle': Dim(100.0, 'est.: standard aircraft flush-head countersink', '+-0', unit='deg', note=''),
    'pitch': Dim(35.0, 'est.: perimeter fastener pitch (S5 shows evenly spaced edge holes; no scale)', '+-15 mm', unit='mm', note=''),
    'edge': Dim(13.0, 'est.: 2D edge distance for a 1/4 in fastener', '+-4 mm', unit='mm', note=''),
    'blend_d': Dim(20.0, 'est.: worn, elongated countersink area blended out before spraying (S4 close-ups, S5 prep areas)', '+-6 mm', unit='mm', note=''),
    'blend_depth': Dim(1.5, 'est.: blend depth below the skin surface', '+-0.8 mm', unit='mm', note=''),
}
v = lambda k: d[k].value

# ---- hydraulic tube with a sprayed band (as before) ----
Ro = v("tube_od") / 2
tube = cq.Workplane("YZ").circle(Ro).circle(Ro - v("tube_wall")).extrude(v("tube_len")).translate((-v("tube_len") / 2, 0, 0))
band = cq.Workplane("YZ").circle(Ro + v("sleeve_thk")).circle(Ro + 0.15).extrude(v("sleeve_len")).translate((-v("sleeve_len") / 2, 0, 0))

# ---- FEB panel edge coupon: three countersunk fastener holes; the middle one is the cold-spray repair ----
L, W, T = v('panel_l'), v('panel_w'), v('panel_t')
z0 = -15.0  # coupon sits below and beside the tube in the assembly view
y_edge = 25.0  # free edge of the coupon (fastener row runs along X, 'edge' mm in from it)
panel = cq.Workplane("XY").box(L, W, T, centered=(True, False, False)).translate((0, y_edge, z0))
yh = y_edge + v('edge')
xs = [-v('pitch'), 0.0, v('pitch')]
hd, cd = v('hole_d'), v('csk_d')
csk_depth = (cd - hd) / 2 / math.tan(math.radians(v('csk_angle') / 2))


def csk_tool(x):
    """Countersunk hole: cone from the top face down to the bore, plus the through bore."""
    top = z0 + T
    cone = cq.Solid.makeCone(hd / 2, cd / 2 + 0.01, csk_depth + 0.01, pnt=cq.Vector(x, yh, top - csk_depth), dir=cq.Vector(0, 0, 1))
    bore = cq.Solid.makeCylinder(hd / 2, T + 2, pnt=cq.Vector(x, yh, z0 - 1), dir=cq.Vector(0, 0, 1))
    return cq.Workplane("XY").add(cone.fuse(bore))


# blended pocket round the middle hole (the worn countersink removed), then all three holes drilled
bd, bdep = v('blend_d'), v('blend_depth')
panel = panel.cut(cq.Workplane("XY").workplane(offset=z0 + T - bdep).center(0, yh).circle(bd / 2).extrude(bdep + 1))
# cold-spray deposit: fills the blend, ground flush with the skin (separate solid, 0.1 mm gap so it stays distinct)
deposit = cq.Workplane("XY").workplane(offset=z0 + T - bdep + 0.1).center(0, yh).circle(bd / 2 - 0.1).extrude(bdep - 0.1)
for x in xs:
    panel = panel.cut(csk_tool(x))
deposit = deposit.cut(csk_tool(0.0))  # re-drilled and re-countersunk to the OEM size through the deposit

SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound([tube.val(), band.val(), panel.val(), deposit.val()]))

part = Part(
    slug='b1-cold-spray-hydraulic-line-and-panel-repairs', sources=S, dims=d,
    name='B-1 cold-spray repairs: hydraulic tube sleeve and FEB panel fastener-hole repair coupon',
    catalog_id='b1-cold-spray-hydraulic-line-and-panel-repairs',
    material='Aluminum panel with steel fasteners (S4); hydraulic tube alloy not stated; aluminum stand-in',
    process='Cold spray (repair)',
    grade='D',
    grade_reason=('The panel repair\'s topology is now from US Air Force photos: the 28th Bomb Wing poster (S4) shows worn and '
                  'elongated countersunk fastener holes in the aluminum forward equipment bay (FEB) panel, repaired by filling with '
                  'cold-spray deposit, grinding flush and re-drilling to OEM size, and S5 shows a row of countersunk edge holes being '
                  'sprayed. Neither photo has a scale that can be trusted (the only hand is a glove well in front of the panel), so '
                  'every size is an estimate. The hydraulic tube repair has no photo.'),
    plausible=['1/4 in countersunk fasteners at 35 mm pitch, 13 mm from the edge', '3.2 mm skin', 'a 20 mm x 1.5 mm blend round the repaired hole',
               'the whole hydraulic tube coupon (3/4 in tube, 30 mm sprayed band)'],
    pins_down=['FEB panel damage is chafing wear and elongation of countersunk fastener holes, from steel fasteners in an aluminum panel opened and closed repeatedly (S4)',
               'the repair fills the hole with cold-spray deposit, grinds it flush with the surface and re-drills the hole to OEM size (S4)',
               'about $225,000 saved per FEB panel repaired (S3, S4)',
               'B-1 hydraulic line and panel repairs flew about 3,000 hours (S1)'],
    still_guessed=['every dimension', 'panel curvature (ignored)', 'tube size and band length'],
    min_wall=0.85,
    min_hole=6.6,
    section_axis='x',
    view=(1, -1, 0.8),
    role=('Cold-spray repairs on B-1B bombers at Ellsworth AFB (28th Maintenance Group, with the South Dakota School of Mines and '
          'Technology): worn countersunk fastener holes in the aluminum forward equipment bay panels are filled with deposited '
          'aluminum, ground flush and re-drilled, saving about $225,000 per panel (S3, S4); hydraulic lines are also restored '
          '(S1). The repairs flew about 3,000 hours without formal certification (S1).'),
    method="""
1. S4 (poster in a public-domain US Air Force photo) gives the panel repair's topology: a countersunk fastener hole worn
   oval by a steel fastener, then filled with cold-spray deposit, ground flush with the surface and re-drilled to OEM
   size. S5 shows evenly spaced countersunk holes along a primed panel edge, each with an abraded prep area.
2. Neither photo has a scale: S4's close-ups are cropped, and in S5 the gloved hand is well in front of the panel, so
   the two possible readings (from the glove and from a 1/4 in fastener hole) differ by about 2x. Sizes are therefore
   estimates: a 100 x 45 x 3.2 mm aluminum edge coupon with three 1/4 in countersunk holes (6.6 mm bore, 100 deg x
   12.7 mm countersink) at 35 mm pitch, 13 mm from the edge.
3. The middle hole is the repair: a 20 mm x 1.5 mm blend round the worn countersink, filled by the deposit (a separate
   solid, ground flush), re-drilled and re-countersunk to the original size.
4. The hydraulic tube coupon (3/4 in tube with a 30 mm sprayed band) is unchanged; no photo of a tube repair was found.
""",
    section_suggestion='the panel coupon (100 x 45 x 3.2 mm) whole on the T3 plate, flat',
    print_note=("The panel coupon is 100 x 45 x 3.2 mm and fits the T3 plate whole; the tube coupon is 120 mm long (too long for "
                "T3; cut it to 100 mm). The countersinks leave a 0.6 mm cylindrical land under a 2.6 mm cone in a 3.2 mm skin, "
                "a good check of thin features. Printed in AlSi10Mg it is a shape and fit check; the real repair is cold-sprayed "
                "aluminum on a wrought panel."),
    images=[("ref-usaf-160120-F-SE307-034-feb-panel-poster.jpg", "S4", "U.S. Air Force photo, public domain",
             "28th Bomb Wing cold-spray poster: FEB panel, typical fastener-hole damage and the repaired surface (downsized to 1200 px)"),
            ("ref-usaf-130131-F-FM358-013-panel-spray.jpg", "S5", "U.S. Air Force photo, public domain",
             "cold spray of countersunk edge holes on an aircraft panel at SDSMT (downsized to 1200 px)")],
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
