"""Channel fastener (fuel assembly bracket) for ATRIUM 10XM BWR fuel (Framatome (fuel supplier) with Oak Ridge National Laboratory and TVA). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import nf_common  # noqa: E402
refpart = nf_common.setup()
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'TVA and Framatome to load first 3D-printed fuel assembly bracket in commercial reactor', 'Oak Ridge National Laboratory', '2020-12-01',
           'https://www.ornl.gov/?p=43479',
           'US-gov public domain', 'four brackets, Browns Ferry 2, spring 2021 load, six years, digital build data'),
    Source('S2', 'TVA Installs 3D-printed Fuel Assembly Brackets in a Commercial Reactor', 'US DOE Office of Nuclear Energy', '2021-08-23',
           'https://www.energy.gov/node/4811894',
           'US-gov public domain', 'first safety-related 3D-printed components in a commercial reactor; MDF; TCR'),
    Source('S3', '3D-printed components in service at TVA reactor', 'World Nuclear News', '2021-08-10',
           'https://world-nuclear-news.org/articles/3d-printed-components-in-service-at-tva-reactor',
           'copyrighted, cited only', 'function; castings replaced; Richland installation on ATRIUM 10XM; outage ended 22 April; photo'),
    Source('S4', "3D printed channel fasteners for Framatome's boiling water reactor fuel assembly (image)", 'EurekAlert / ORNL (credit Framatome)', '2021',
           'https://www.eurekalert.org/multimedia/781508',
           'CC BY 4.0', 'photo of one fastener'),
    Source('S5', '3D-printed fuel component installed at Swedish reactor', 'World Nuclear News', '2022-09-21',
           'https://world-nuclear-news.org/articles/3d-printed-fuel-component-installed-at-swedish-rea',
           'copyrighted, cited only', 'states the Browns Ferry part is a 3D-printed stainless steel channel fastener'),
    Source('S6', 'Quality Procedures for TCR Metal Core Structure Advanced Manufacturing Processes Report (ORNL/TM-2020/1736), section 4', 'Oak Ridge National Laboratory', '2020-09',
           'https://info.ornl.gov/sites/publications/Files/Pub147089.pdf',
           'US-gov public domain', "main body section 4 only: part-specific plan TCR-AM-PLAN-001 'TCR Framatome Fuel Assembly Bracket Fabrication and Test Plan' (design, build, heat treat, machine, test, characterize, clean, inspect); job traveler with hold points; 18 qualified personnel incl. EDM/machining and heat-treatment technicians. Appendix K (the plan itself) is marked 'NOT AVAILABLE FOR VIEWING, REFERENCE ONLY' and was not used"),
    Source('S7', 'Framatome release on the Browns Ferry channel fasteners', 'Framatome', '2021',
           'https://www.framatome.com/medias/?p=2063',
           'copyrighted, cited only', 'NOT OPENED (server refused); search summary: PBF-LB on a Concept Laser M2, PIE plan from 2023 with poolside visual exams after each cycle'),
    Source('S8', 'US 5,519,746 A, Large BWR fuel channel design (background)', 'General Electric Co.', '1996-05-21',
           'https://patents.google.com/patent/US5519746A/en',
           'US patent (public domain drawings)', 'background: typical BWR fuel assembly (channel) size 5.518 x 5.518 in square by 166.9 in long'),
    Source('S9', 'Framatome Additive Manufacturing Overview: Applications, Challenges and Progress (US NRC Advanced Manufacturing Technologies Workshop), ADAMS ML20342A033', 'Framatome / US NRC', '2020-12-07',
           'https://www.nrc.gov/docs/ML2034/ML20342A033.pdf',
           'copyrighted, cited only', 'channel fastener slides: design modified for direct metal laser melting (powder bed fusion); built from 316L powder on a solid base plate, then secondary machining and heat treatment; four fasteners for Browns Ferry 2, Cycle 22, three cycles; full pre-irradiation dimensional, mechanical, chemical and NDE characterization'),
]
d = {
    'overall_length': Dim(75, 'est.: photo [S4] shows body ~5-6x the bolt head diameter; bolt head est. ~13 mm', '+-20', unit='mm', note='overall length of the printed body'),
    'overall_width': Dim(35, 'est. from photo [S4] (across the rear wings)', '+-10', unit='mm', note='overall width'),
    'overall_height': Dim(30, 'est. from photo [S4]', '+-10', unit='mm', note='overall height with the leaf spring (the spring is not modeled)'),
    'bolt_nominal_diameter': Dim(10, 'est. from photo [S4]', '+-3', unit='mm', note='bolt nominal diameter'),
    'typical_bwr_assembly_channel_outer_width': Dim(140.16, "S8 (5.518 in, stated as typical for BWR assemblies; not specific to this plant's fuel)", '+-1', unit='mm', note='typical BWR assembly / channel outer width (context)'),
    'channel_inner_width': Dim(134.5, 'est.: 140.16 mm outer [S8] minus two walls of ~2.5-3 mm', '+-2', unit='mm', note='channel inner width (est., context)'),
    'bolt_hole': Dim(10.5, 'est.: clearance for the 10 mm bolt', '+-0.5', note='bolt bore diameter'),
    'front_len': Dim(22.0, 'est.: S4 photo, front block about 1.7 bolt-head diameters long', '+-6', note='front (bolt) block length'),
    'front_w': Dim(26.0, 'est.: S4 photo, front block about 2 bolt-head diameters wide', '+-6', note='front block width'),
    'front_h': Dim(24.0, 'est.: overall height 30 mm less the spring strip and its arch', '+-6', note='front block height'),
    'bolt_z': Dim(13.0, 'est.: S4 photo, bolt axis a little above mid-height of the front block', '+-3', note='bolt axis height above the base'),
    'base_w': Dim(22.0, 'est.: S4 photo, body narrower than the front block behind it', '+-6', note='beam base width'),
    'base_t': Dim(6.0, 'est.: S4 photo, flat base strip', '+-2', note='beam base thickness'),
    'ridge_w': Dim(10.0, 'est.: S4 photo, raised ridge along the top that the spring rests on', '+-3', note='ridge width'),
    'ridge_h_front': Dim(20.0, 'est.: wedge-like side view (S4): ridge top falls from the front block toward the back', '+-5', note='ridge top height at the front block'),
    'ridge_h_back': Dim(10.0, 'est.: wedge-like side view (S4)', '+-4', note='ridge top height at the back end'),
    'wing_x0': Dim(45.0, 'est.: S4 photo, wings start a little past mid-length', '+-8', note='wing start from the front face'),
    'wing_len': Dim(27.0, 'est.: S4 photo', '+-8', note='wing length'),
    'wing_drop': Dim(6.0, 'est.: S4 photo, wings flare down below the base', '+-3', note='wing tip below the base'),
    'wing_t': Dim(3.0, 'est.: S4 photo', '+-1', note='wing plate thickness'),
    'lip_len': Dim(6.0, 'est.: S4 photo, step below the bolt at the front', '+-3', note='front lip length'),
    'lip_h': Dim(5.0, 'est.: S4 photo', '+-2', note='front lip height'),
    'spring_groove_w': Dim(14.0, 'est.: S4 photo, the leaf spring is about as wide as the ridge plus its edges', '+-4', note='spring groove width on the front block'),
    'spring_groove_d': Dim(1.5, 'est.: leaf spring thickness', '+-0.5', note='spring groove depth'),
}
v = lambda k: float(d[k].value)

# ---- geometry: printed body only (the leaf spring, bolt and locking cup are conventional parts, not modeled) ----
# x along the length (front face with the bolt head at x = 0), y across, z up from the flat base
L, fl, fw, fh = v('overall_length'), v('front_len'), v('front_w'), v('front_h')
front = cq.Workplane("XY").box(fl, fw, fh, centered=(False, True, False)).edges("|X and >Z").fillet(3.0)
front = front.cut(cq.Workplane("XY").workplane(offset=fh - v('spring_groove_d')).center(fl / 2, 0)
                  .rect(fl + 1, v('spring_groove_w')).extrude(5))
base = cq.Workplane("XY").box(L - fl + 1, v('base_w'), v('base_t'), centered=(False, True, False)).translate((fl - 1, 0, 0))
h0, h1, rw = v('ridge_h_front'), v('ridge_h_back'), v('ridge_w')
ridge = (cq.Workplane("XZ").polyline([(fl - 1, 0), (L, 0), (L, h1), (fl - 1, h0)]).close()
         .extrude(rw / 2, both=True))
body = front.union(base).union(ridge)
# rear wings flaring down (triangular side plates)
x0, wl, wd, wt, W = v('wing_x0'), v('wing_len'), v('wing_drop'), v('wing_t'), v('overall_width')
for sgn in (1, -1):
    wing = (cq.Workplane("XZ").polyline([(x0, v('base_t')), (x0 + wl, v('base_t')), (x0 + wl, -wd), (x0 + wl - 6.0, -wd)]).close()
            .extrude(wt / 2, both=True).translate((0, sgn * (W / 2 - wt / 2), 0)))
    web = cq.Workplane("XY").box(wl, W / 2 - v('base_w') / 2, v('base_t'), centered=(False, False, False))
    web = web.translate((x0, 0 if sgn > 0 else -(W / 2 - v('base_w') / 2), 0)).translate((0, sgn * v('base_w') / 2 if sgn > 0 else -v('base_w') / 2 + 0, 0))
    body = body.union(wing).union(web)
# front lip (the step below the bolt head)
body = body.union(cq.Workplane("XY").box(v('lip_len') + 1, fw - 8, v('lip_h'), centered=(False, True, False)).translate((-v('lip_len'), 0, 0)))
# bolt bore along the length through the front block
bz = v('bolt_z')
body = body.cut(cq.Workplane("YZ").workplane(offset=-v('lip_len') - 1).center(0, bz).circle(v('bolt_hole') / 2).extrude(fl + v('lip_len') + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='ornl-framatome-am-channel-fastener-browns-ferry-2', sources=S, dims=d,
    name='Channel fastener (fuel assembly bracket) for ATRIUM 10XM BWR fuel, LPBF 316L (ORNL / Framatome, Browns Ferry Unit 2)',
    catalog_id='ornl-framatome-am-channel-fastener-browns-ferry-2',
    material='316L',
    process='LPBF (direct metal laser melting, powder bed fusion; S9), then machining and heat treatment (S6, S9)',
    grade='D',
    grade_reason='No dimension is public. The shape follows one photo (S4) with no scale object; sizes are scaled from an estimated 13 mm bolt head. Only the printed body is modeled; its underside and the bolt seat are not visible in any source.',
    plausible=['the underside, the length of the bolt bore and the front lip', 'rear wings drawn as flat triangular side plates', 'the ridge drawn as a straight wedge from the front block to the back'],
    pins_down=['an elongated, non-symmetric printed body with a flat base, a raised ridge, rear side wings and a front block that carries the bolt (S3, S4)',
               'a conventional bent leaf spring over the top, clamped at the front by the bolt with a locking cup (photo S4)',
               '316L, built by laser powder bed fusion on a base plate, then machined and heat treated (S6, S9)',
               'four fasteners on ATRIUM 10XM assemblies, loaded at Browns Ferry 2 in spring 2021 (S2, S3, S9)'],
    still_guessed=['every size (+-30 % on length, width and height)', 'bolt size and bore position', 'wing and ridge shapes'],
    min_wall=3.0,
    min_hole=10.5,
    section_axis='y',
    section_at=0.0,
    view=(-1, -1.3, 0.8),
    role='Bolts the fuel channel to the upper tie plate of a BWR fuel assembly and carries the leaf spring that sets the assembly against its neighbors in the core cell (S3).',
    method='Drawn from the Framatome photo (S4, CC BY; not committed): a front block that carries the bolt along the length of the part, a flat base strip with a raised wedge-shaped ridge under the leaf spring, two triangular wings that flare down at the back, and a short lip under the bolt head. Proportions are scaled from the bolt head, estimated at 13 mm across. Only the printed bracket is modeled; the spring, bolt and locking cup are conventional parts.',
    section_suggestion='the whole part fits FT-1 only at reduced scale; a full-size front block with the bolt bore (22 x 26 x 24 mm) fits D40 standing on its base',
    print_note='The bracket is about 81 x 35 x 30 mm: it fits T3 lying on its side at about 0.37 scale, or full size as a front-block section on D40. Print it standing on the flat base; the bolt bore is then a horizontal hole, best printed drop-shaped or undersize and machined afterwards (the real part was built up from a solid base plate, then machined and heat treated, S6, S9).',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
