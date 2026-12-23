"""Thimble plugging device (thimble plug assembly) with LPBF-printed rodlets (Westinghouse Electric Company). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Westinghouse Installs First-of-a-Kind 3D-printed Fuel Component Inside Commercial Nuclear Reactor', 'Westinghouse Electric Company', '2020-05-04',
           'https://info.westinghousenuclear.com/news/westinghouse-installs-first-of-a-kind-3d-printed-fuel-component-inside-commercial-nuclear-reactor',
           'copyrighted, cited only', 'installation at Byron 1 in the spring 2020 refueling outage'),
    Source('S2', "Westinghouse unveils 'industry first' with 3D-printed component", 'World Nuclear News', '2020-05-05',
           'https://world-nuclear-news.org/articles/westinghouse-3d-printed-component-installed-in-ind',
           'copyrighted, cited only', 'photo of the 3D-printed thimble plug assembly (image credit Westinghouse); powder bed fusion program'),
    Source('S3', 'PIE of AM 316SS Thimble Plugging Device After Three Cycles of Operation in Byron Unit 1 (2025 CFA project abstract 25-34084, NSUF-2)', 'INL Nuclear Energy University Program / Westinghouse, INL, EPRI', '2026-03',
           'https://neup.inl.gov/content/uploads/14/2026/03/2025-CFA-Project-Abstract-25-34084-1.pdf',
           'US-gov public domain', 'LPBF 316L rodlets on wrought 304 base plate; inserted 2020, removed Fall 2024; ~1.8 dpa; PIE plan and deliverables'),
    Source('S4', "Westinghouse's Additive Manufacturing Innovation Improves Safety and Efficiency in Operating Nuclear Reactors", 'Westinghouse Electric Company (copy in WNE 2025 innovation awards file)', '2024-06-26',
           'https://www.world-nuclear-exhibition.com/content/dam/sitebuilder/ref/wne/wne-2025/innovation-awards/pdf%20WH1.pdf.coredownload.604566037.pdf',
           'copyrighted, cited only', 'TPD called the first-ever safety-related AM component installed in an operating commercial reactor (2020)'),
    Source('S5', 'BEAVRS: Benchmark for Evaluation and Validation of Reactor Simulations, specification rev. 2.0.2 (Westinghouse 4-loop PWR, 193 17x17 assemblies)', 'MIT Computational Reactor Physics Group', '2018',
           'https://bpb-us-e1.wpmucdn.com/sites.mit.edu/dist/9/643/files/2024/07/BEAVRS_2.0.2_spec.pdf',
           'copyrighted, cited only', 'Table 1 (17x17, 264 rods, 193 assemblies); guide tube radii 0.56134/0.60198 cm (above dashpot), 0.54610 cm OR at dashpot; assembly pitch 21.50364 cm, pin pitch 1.25984 cm; Fig. 32 axial planes (upper nozzle 423.049-431.876 cm, top of fuel rod 419.704 cm, bottom of fuel rod 35.0 cm, bottom of support plate 20.0 cm); Fig. 14 guide tube map'),
    Source('S6', 'Westinghouse AM Thimble Plugging Device / Advanced Debris Filtering Bottom Nozzle Implementation Process (US NRC Workshop on Advanced Manufacturing), ADAMS ML20344A013', 'Westinghouse Electric Company (Non-Proprietary Class 3) / US NRC', '2020-12',
           'https://www.nrc.gov/docs/ML2034/ML20344A013.pdf',
           'copyrighted, cited only', 'TPD selected Dec 2014; form-fit-function equivalence; 10 CFR 50.59; MIT-reactor irradiated AM 316 SS and Alloy 718 tensile specimens (~50 each, RT and 572 F); autoclave 2016-2018; three confirmatory builds; axial pull, lateral bending, baseplate weld tests; dye penetrant; 50x microstructure; density; ASTM E8 bars; PIE plan; AM ADFBN LTA plan (4 to 8) with GSI-191'),
    Source('S7', 'DNP-TIP-2021-08, Additively Manufactured Thimble Plugging Device at Byron Unit 1', 'Nuclear Energy Institute', '2021',
           'https://www.nei.org/resources/delivering-the-nuclear-promise/dnp-tip-2021-08-additively-manufactured-thimble-p',
           'copyrighted, cited only', 'title only; page body not retrieved'),
    Source('S8', 'Additive Manufacturing at Westinghouse (2023 NRC Workshop on AMTs for Nuclear Applications), ADAMS ML23324A243', 'Westinghouse Electric Company / US NRC', '2023-10',
           'https://www.nrc.gov/docs/ML2332/ML23324A243.pdf',
           'copyrighted, cited only', 'EOS M 290 (250 x 250 x 325 mm build volume; 718, 316L, 304, 17-4PH, MS-1); TPD installed Byron 1 March 2020, outage 25 inspection, removal expected after Cycle 27; StrongHold AM thresholds; VVER-440 AM top flow plate; AM PWR bottom nozzle (Spire) tests'),
    Source('S9', 'AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)', 'Westinghouse Electric Company / US NRC', '2007',
           'https://www.nrc.gov/docs/ML0715/ML071580895.pdf',
           'copyrighted, cited only', 'Table 4.1-1: 17x17 rod pitch 0.496 in, overall assembly dimensions 8.426 x 8.426 in, system pressure 2250 psia, inlet temperatures (AP1000 535.0 F, typical XL plant 561.2 F); section 4.1 text on bottom nozzle, top nozzle and thimble plugs'),
]
d = {
    'pitch': Dim(12.598, 'S5 (pin pitch 1.25984 cm, stated); S9 Table 4.1-1 gives 0.496 in (12.60 mm)', '+-0.01',
                 note='17x17 rod and guide-thimble pitch; fixes the rodlet positions'),
    'n_rodlets': Dim(24, 'S5 (17x17 assembly: 24 guide thimbles plus a central instrument tube) and S2 photo (24 rodlets)', '+-0',
                     unit='count', note='one rodlet per guide thimble; none at the instrument tube'),
    'gt_id': Dim(11.227, 'S5 (guide tube inner radius 0.56134 cm above the dashpot, stated)', '+-0.01',
                 note='mating bore: the rodlet must slide into it'),
    'rodlet_d': Dim(10.7, 'S2 photo: rodlet about 0.28 of the 3-pitch (37.8 mm) spacing between neighbors; capped below the 11.23 mm thimble bore', '+-0.4',
                    note='rodlet body diameter'),
    'rodlet_len': Dim(180.0, 'S2 photo: rodlets about 1.1x the frame width when the frame is scaled from the outer rodlets at +-6 pitches', '+-30',
                      note='rodlet length below the plate'),
    'tip_d': Dim(8.5, 'S2 photo: reduced section near the tip about 0.8 of the body', '+-1', note='reduced tip diameter'),
    'tip_len': Dim(28.0, 'S2 photo: the reduced section is about 1/6 of the rodlet', '+-8', note='reduced tip length (with the cone)'),
    'cone_len': Dim(12.0, 'S2 photo: conical point', '+-4', note='cone length'),
    'frame_halfwidth': Dim(75.6, 'S5 pitch x 6: the outer rodlets lie on the frame centerline (S2 photo)', '+-0.1',
                           note='frame centerline half-width'),
    'frame_corner_r': Dim(43.0, 'geometry: the corner arc that passes through the four (4,4)-type rodlets at (+-63.0, +-63.0) mm, as the photo shows', '+-3',
                          note='frame centerline corner radius'),
    'frame_w': Dim(12.0, 'S2 photo: frame strip a little wider than a rodlet', '+-3', note='frame and rib width'),
    'plate_t': Dim(12.0, 'S2 photo: plate edge about one rodlet diameter deep', '+-4', note='base plate thickness'),
    'boss_d': Dim(17.0, 'S2 photo: round bosses around each rodlet root', '+-3', note='rodlet boss diameter'),
    'hub_d': Dim(40.0, 'S2 photo: central hub ring the spring sits on', '+-8', note='central hub diameter'),
    'spring_mean_d': Dim(48.0, 'S2 photo: spring about 0.3 of the frame width', '+-8', note='holddown spring mean coil diameter'),
    'spring_wire': Dim(6.0, 'S2 photo', '+-2', note='spring wire diameter'),
    'spring_h': Dim(40.0, 'S2 photo: about 5 coils', '+-10', note='free spring height'),
    'post_d': Dim(22.0, 'S2 photo: post inside the spring', '+-5', note='central post diameter'),
    'bar_w': Dim(20.0, 'S2 photo', '+-5', note='holddown bar width'),
    'bar_t': Dim(8.0, 'S2 photo', '+-3', note='holddown bar thickness'),
    'bar_len': Dim(95.0, 'S2 photo: bar reaches about the frame half-width beyond the post', '+-20', note='holddown bar length from the post axis'),
    'bar_hook': Dim(18.0, 'S2 photo: bent end', '+-6', note='bent end height'),
}
v = lambda k: float(d[k].value)

# ---- geometry: plate at z = 0..plate_t, rodlets hang to -z, spring and holddown bar above ----
import nf_common as nfc  # noqa: E402
P = v('pitch')
pts = [nfc.lattice_xy(rc, P) for rc in nfc.GT_17x17]
a, R, w, t = v('frame_halfwidth'), v('frame_corner_r'), v('frame_w'), v('plate_t')


def rsq(half, r):
    return cq.Workplane("XY").rect(2 * half, 2 * half).extrude(t).edges("|Z").fillet(r)


plate = rsq(a + w / 2, R + w / 2).cut(rsq(a - w / 2, R - w / 2).translate((0, 0, -1)).union(rsq(a - w / 2, R - w / 2).translate((0, 0, 1))))
inner = a - w / 2 + 1.0
for x in (-3 * P, 0.0, 3 * P):
    plate = plate.union(cq.Workplane("XY").center(x, 0).rect(w, 2 * inner).extrude(t))
    plate = plate.union(cq.Workplane("XY").center(0, x).rect(2 * inner, w).extrude(t))
plate = plate.union(cq.Workplane("XY").circle(v('hub_d') / 2).extrude(t))
plate = plate.union(cq.Workplane("XY").pushPoints(pts).circle(v('boss_d') / 2).extrude(t))
# rodlets: body, reduced tip, cone
L, rt, cl = v('rodlet_len'), v('tip_len'), v('cone_len')
rod = (cq.Workplane("XY").workplane(offset=-(L - rt)).circle(v('rodlet_d') / 2).extrude(L - rt + 0.5)
       .union(cq.Workplane("XY").workplane(offset=-(L - cl)).circle(v('tip_d') / 2).extrude(rt - cl + 0.5))
       .union(cq.Solid.makeCone(0.8, v('tip_d') / 2, cl, pnt=cq.Vector(0, 0, -L), dir=cq.Vector(0, 0, 1))))
rods = None
for x, y in pts:
    r_ = rod.translate((x, y, 0))
    rods = r_ if rods is None else rods.union(r_)
body = plate.union(rods)
# spring (stacked coils), post and holddown bar
sh, sw, sd = v('spring_h'), v('spring_wire'), v('spring_mean_d')
# five coils drawn as a stack of round-section rings (a swept helix breaks the half-section boolean)
n_coils = 5
for i in range(n_coils):
    zc = t + sw / 2 + i * (sh - sw) / (n_coils - 1)
    ring = cq.Solid.makeTorus(sd / 2, sw / 2, pnt=cq.Vector(0, 0, zc), dir=cq.Vector(0, 0, 1))
    body = body.union(cq.Workplane("XY").add(ring))
    if i:  # a short link to the coil below, as the helix would have
        body = body.union(cq.Workplane("XY").workplane(offset=zc - (sh - sw) / (n_coils - 1)).center(sd / 2, 0)
                          .circle(sw / 2).extrude((sh - sw) / (n_coils - 1)))
body = body.union(cq.Workplane("XY").workplane(offset=t).circle(sd / 2 + sw / 2).circle(sd / 2 - sw / 2).extrude(sw / 2))
top = t + sh
body = body.union(cq.Workplane("XY").workplane(offset=t - 0.5).circle(v('post_d') / 2).extrude(sh + v('bar_t') + 0.5))
bar = (cq.Workplane("XY").workplane(offset=top).center(-v('bar_len') / 2 + v('post_d') / 2, 0)
       .rect(v('bar_len') + v('post_d') / 2, v('bar_w')).extrude(v('bar_t')))
bar = bar.union(cq.Workplane("XY").workplane(offset=top).center(-v('bar_len') + v('bar_t') / 2, 0)
                .rect(v('bar_t'), v('bar_w')).extrude(v('bar_t') + v('bar_hook')))
body = body.union(bar)
SHAPE = cq.Workplane("XY").add(body.val())

refpart.DENSITY.setdefault('316L (LPBF rodlets) on a wrought 304 plate', 7.95)
part = Part(
    slug='westinghouse-am-thimble-plugging-device-byron-1', sources=S, dims=d,
    name='Thimble plugging device with LPBF 316L rodlets (Westinghouse, Byron Unit 1)',
    catalog_id='westinghouse-am-thimble-plugging-device-byron-1',
    material='316L (LPBF rodlets) on a wrought 304 plate',
    process='LPBF (rodlets printed onto a wrought base plate)',
    grade='C',
    grade_reason='The 24 rodlet positions are fixed by the 17x17 lattice (S5, S9: pitch 12.598 mm) and the rodlet must fit the 11.23 mm guide-thimble bore (S5); the frame, rodlet length, tips, spring and holddown bar are scaled from Westinghouse\'s photo (S2) against that lattice. No drawing or stated dimension of the device itself is public.',
    plausible=['the inner rib web (ribs on the 3-pitch rows and columns) is a simplification of the windows in the photo',
               'spring drawn as five stacked round-wire coils joined by short links (not a helix); post and holddown bar shapes simplified'],
    pins_down=['24 rodlets on the standard 17x17 guide-thimble pattern (S5) at a 12.598 mm pitch',
               'rodlet diameter below the 11.23 mm thimble bore (S5)',
               'rounded-square frame through the outer rodlets, central coil spring and bent holddown bar (photo S2)',
               'LPBF 316L rodlets printed onto a wrought 304 plate (S3); installed March 2020, removed fall 2024 (S3, S8)'],
    still_guessed=['rodlet length (+-30 mm) and tip shape', 'plate thickness and rib layout', 'spring size and holddown bar length'],
    min_wall=8.0,
    min_hole=None,
    section_axis='y',
    section_at=0.0,
    view=(1, -1.2, -0.6),
    role='Seats on the fuel assembly top nozzle and plugs the upper ends of the 24 guide thimbles in assemblies that hold no control rods or other inserts, cutting core bypass flow; its spring is compressed by the upper core plate (S6, S8).',
    method='Rodlet centers come from the standard 17x17 guide-thimble pattern (`nf_common.GT_17x17`) at the BEAVRS pitch (S5). Westinghouse\'s photo of the printed device (S2, not committed) was scaled against that pattern: the outer rodlets sit on a rounded-square frame whose corner arc passes through the four corner-diagonal rodlets (corner radius 43 mm), an inner web of ribs carries the rest, and each rodlet has a reduced tip with a conical point. The holddown spring is drawn as five stacked round-wire coils joined by short links (not a helix, so the half section cuts cleanly) around a central post that carries the bent holddown bar. The wrought 304 plate and the printed 316L rodlets are one solid here.',
    section_suggestion='one rodlet with its boss and a 20 mm piece of frame, full size, laid on its side on T3 (about 105 x 17 x 11 mm); or a 35 mm frame corner with three rodlet stubs on D40',
    print_note='The device is about 175 mm across and 250 mm tall: far beyond FT-1. Full-size test pieces that matter: (1) a rodlet coupon, the 10.7 mm rod with its 8.5 mm reduced tip and cone, cut to 100 mm and printed lying down on T3 (watch the round underside; the real rodlets were built standing on the plate, S3); (2) a frame corner with three rodlet roots on D40, to check the boss-to-plate joint that the axial pull, bending and baseplate weld tests loaded (S6). The 316L coupon pairs with the ORNL HFIR data in `../qualification.md`.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
