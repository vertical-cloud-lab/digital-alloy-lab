"""Experimental 3D-printed PWR fuel assembly components (stainless steel and nickel-based alloy; parts not named) (Framatome). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', '3D-printed fuel parts complete initial irradiation cycle', 'World Nuclear News', '2020-11-05',
           'https://world-nuclear-news.org/articles/3d-printed-fuel-parts-complete-initial-irradiation',
           'copyrighted, cited only', 'installation 2019, five-cycle program, materials, Erlangen lab'),
    Source('S2', 'Framatome press release on the Gosgen first irradiation cycle', 'Framatome', '2020-11-04',
           'https://www.framatome.com/medias/?p=2792',
           'copyrighted, cited only', "NOT OPENED: refused the runner, and on 2026-12-18 the lab's network too (403, 'Maintenance en cours')"),
    Source('S3', '3D-printed fuel parts complete initial irradiation cycle', 'World Nuclear News', '2020-11-05',
           'https://www.world-nuclear-news.org/articles/3d-printed-fuel-parts-complete-initial-irradiation',
           'copyrighted, cited only', "same article as S1 under the www host, read through the lab's network on 2026-12-18: installed in 2019 for a five-cycle program in a qualification project; stainless steel and nickel-based alloy components; Erlangen prototyping lab since 2015; EU and US DOE program support"),
    Source('S4', "A successful irradiation for Framatome's 3D-printed nuclear fuel elements", 'European Nuclear Society', '2020',
           'https://www.euronuclear.org/news/framatome-3d-nuclear-fuel-elements/',
           'copyrighted, cited only', 'experimental stainless and nickel-based components, 2019, five cycles'),
    Source('S5', 'Framatome Additive Manufacturing Overview: Applications, Challenges and Progress (US NRC Advanced Manufacturing Technologies Workshop), ADAMS ML20342A033', 'Framatome / US NRC', '2020-12-07',
           'https://www.nrc.gov/docs/ML2034/ML20342A033.pdf',
           'copyrighted, cited only', 'material program from 2016 on 316L and Alloy 718: selective laser melting samples in Material Test Rods (MTRs) in the active region of a commercial plant, three segment types (Standard, Cylinder, Universal), multiple segments in multiple rods; inserted 2019, sample sets removed after 1, 3 and 5 cycles (2020, 2022, 2024) for hot-cell examination; the plant is not named'),
    Source('S6', 'BEAVRS: Benchmark for Evaluation and Validation of Reactor Simulations, specification rev. 2.0.2 (Westinghouse 4-loop PWR, 17x17 assemblies)', 'MIT Computational Reactor Physics Group', '2018',
           'https://github.com/mit-crpg/BEAVRS',
           'MIT license (benchmark repository)', 'typical PWR fuel rod: cladding inner radius 0.40005 cm, outer radius 0.45720 cm'),
]
d = {
    'clad_id': Dim(8.001, 'S6 (cladding inner radius 0.40005 cm, stated for a 17x17 rod); Goesgen\'s own rod size is not in the opened sources', '+-0.01', note='inner diameter of a typical PWR fuel-rod cladding (the segment must slide in)'),
    'clad_od': Dim(9.144, 'S6 (cladding outer radius 0.45720 cm, stated)', '+-0.01', note='cladding outer diameter (context)'),
    'seg_d': Dim(7.8, 'est.: 0.2 mm diametral clearance inside the cladding', '+-0.2', note='segment diameter'),
    'seg_len': Dim(40.0, 'est.: segment length not stated (S5 shows multiple segments per rod)', '+-15', note='segment length'),
    'shoulder_len': Dim(10.0, 'est.', '+-4', note='end shoulder length'),
    'gauge_d': Dim(3.0, 'est.: miniature round tensile gauge (S5 lists mechanical testing)', '+-1', note='gauge diameter'),
    'fillet_r': Dim(2.0, 'est.: largest fillet that fits between the 3 mm gauge and the 7.8 mm shoulder', '+-0.5', note='shoulder fillet radius'),
    'spigot_d': Dim(4.0, 'est.: stacking spigot so segments line up end to end in the rod', '+-1', note='stacking spigot diameter'),
    'spigot_h': Dim(2.0, 'est.', '+-1', note='spigot height (socket 0.2 mm deeper)'),
    'flat_depth': Dim(0.8, 'est.: a flat on one shoulder for surface-condition and dimensional checks (S5 lists both)', '+-0.4', note='reference flat depth'),
}
v = lambda k: float(d[k].value)

# ---- geometry: one representative SLM sample segment, built along z (z = 0 .. seg_len), then laid along x ----
R, Lg, Ls, rg, rf = v('seg_d') / 2, v('seg_len'), v('shoulder_len'), v('gauge_d') / 2, v('fillet_r')
# half profile in XZ (x = radius): shoulder, fillet down to the gauge, gauge, fillet up, shoulder
N = 12
prof = [(0, 0), (R, 0), (R, Ls)]
for k in range(1, N + 1):  # quarter-circle fillet from the shoulder face to the gauge
    a = math.pi / 2 * k / N
    prof.append((rg + rf - rf * math.sin(a), Ls + rf - rf * math.cos(a)))
prof += [(rg, Lg - Ls - rf)]
for k in range(1, N + 1):
    a = math.pi / 2 * k / N
    prof.append((rg + rf - rf * math.cos(a), Lg - Ls - rf + rf * math.sin(a)))
prof += [(R, Lg - Ls), (R, Lg), (0, Lg)]
assert rg + rf < R
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
sp, sh = v('spigot_d') / 2, v('spigot_h')
body = body.union(cq.Workplane("XY").workplane(offset=Lg - 0.01).circle(sp).extrude(sh + 0.01).faces(">Z").edges().chamfer(0.4))
body = body.cut(cq.Workplane("XY").workplane(offset=-0.01).circle(sp + 0.1).extrude(sh + 0.2))
body = body.cut(cq.Workplane("XY").center(R - v('flat_depth') + 5, 0).rect(10, 2 * R + 2).extrude(Ls - 2.0).translate((0, 0, 1.0)))
body = body.rotate((0, 0, 0), (0, 1, 0), 90)  # lay the segment along x for the renders (axis = x)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='framatome-am-fuel-assembly-components-goesgen', sources=S, dims=d,
    name='Experimental 3D-printed PWR fuel assembly components at Goesgen: representative SLM material test segment (Framatome; parts not named)',
    catalog_id='framatome-am-fuel-assembly-components-goesgen',
    material='316L',
    process='SLM (selective laser melting, S5); the components are stainless steel and nickel-based alloy (S1), i.e. 316L and Alloy 718 (S5)',
    grade='D',
    grade_reason='No public source names or shows the parts installed at Goesgen. This is a representative part, not a reconstruction: Framatome\'s 2020 NRC deck (S5) describes SLM 316L and Alloy 718 samples in Material Test Rods, inserted in 2019 in the active region of an unnamed commercial plant and pulled after 1, 3 and 5 cycles, which matches the dates, cycle count and alloys of the Goesgen program (S1); the segment shape and every size are drawn as plausible.',
    plausible=['the whole part: one round sample segment of a Material Test Rod, sized to slide into a typical PWR cladding (S6), with a miniature tensile gauge, a reference flat and a stacking spigot and socket',
               'the identification of the Goesgen components with the MTR samples of S5 (matching dates, cycles and alloys; the deck does not name the plant)'],
    pins_down=['experimental fuel assembly components in stainless steel and nickel-based alloy, installed at Goesgen in 2019 for a five-cycle program; first cycle completed in 2020 (S1)',
               'Framatome\'s in-reactor material program: SLM 316L and Alloy 718 samples in Material Test Rods, three segment types (Standard, Cylinder, Universal), sample sets after 1, 3 and 5 cycles (2020, 2022, 2024) with hot-cell exams (S5)'],
    still_guessed=['what the Goesgen parts are', 'segment shapes and sizes', 'the rod and cladding size used at Goesgen'],
    min_wall=1.9,
    min_hole=None,
    section_axis='y',
    section_at=0.0,
    view=(0.35, -1, 0.6),
    role='Material test sample carried inside a fuel rod position of a PWR fuel assembly, to measure how printed 316L and Alloy 718 behave under irradiation in coolant (S5); representative of the unnamed Goesgen components (S1).',
    method='The parts at Goesgen are not named in any opened source (S1; S2 could not be opened). The NRC-hosted Framatome deck (S5) is the only public description of Framatome printed items in a commercial core in 2019-2024: SLM samples in segments of Material Test Rods (Standard, Cylinder and Universal types), with the same insertion year, five-cycle plan and alloys as Goesgen. The model is one plausible segment: a 7.8 mm round bar that slides into a typical PWR cladding (8.00 mm inside, S6), with a 3 mm miniature tensile gauge between 10 mm shoulders, a reference flat on one shoulder and a stacking spigot and socket. It stands in for the class; it is not the Framatome part.',
    section_suggestion='the whole segment fits FT-1 lying down on T3 (42 x 7.8 x 7.8 mm)',
    print_note='The segment is 42 x 7.8 x 7.8 mm and fits T3 full size lying down, or D25 standing (15 mm cut). Print it in 316L standing up as an SLM test bar would be, or lying down to compare orientations (S5 shows samples placed at several orientations in a segment). The 3 mm gauge is easy for LPBF.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.2)
