"""8 in valve body printed by gas metal arc DED in ER316LSi (replacement for a 316L valve body) (EPRI with Lincoln Electric). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'ASME Additive Manufacturing Codification (Workshop on Advanced Manufacturing Technologies for Nuclear Applications, Rockville, MD)', 'GBR Consulting and Lincoln Electric for the ASME Special Committee on AM; hosted by US NRC (ADAMS ML23324A268)', '2023-10-26',
           'https://www.nrc.gov/docs/ML2332/ML23324A268.pdf',
           'copyrighted, cited only', "p.2 photo captioned 'Valve Built Using Gas Metal Arc DED, 8in Valve ~1000 lbs (EPRI/Lincoln Electric)' and photo of a PBF tee (Rolls-Royce); p.13 code status: Section III balloted DED and LPBF code cases for 316L; Section I issued a PBF code case for relief valve parts"),
    Source('S2', 'DED - Wire (aka Welding) Use Case Update (NRC Workshop)', 'Lincoln Electric; hosted by US NRC (ADAMS ML23324A242)', '2023-10',
           'https://www.nrc.gov/docs/ML2332/ML23324A242.pdf',
           'copyrighted, cited only', "p.20 'Replacement for 316L Valve Body - Project between Lincoln Electric & EPRI'; p.21 'ER316LSi Qualification': GMAAM PQR data summary (ASME BPVC-IX and Code Case 3020), beads per layer, layer width, thin/thick walls, tensile, side bends, CVN at -320 F; p.22 'ASME IX Qualification, 316LSi Printed Valve Body' with photo and tensile min/max/average; p.15 ASME research project specimen counts"),
    Source('S3', 'Quick Insight Brief: Directed Energy Deposition-Additive Manufacturing (3002019764)', 'EPRI', '2020-09',
           'https://restservice.epri.com/publicdownload/000000003002019764/0/Product',
           'copyrighted, cited only', 'DED-AM suited to 50-500 lb nuclear parts (valves, fittings, pump housings); DED not yet ASME-qualified; EPRI developing a 316L DED data package and code case'),
    Source('S4', 'NRC Perspective on AMT in US Nuclear Industry (LWRS meeting slides, 17_AMT-NRC)', 'US NRC, hosted by INL Light Water Reactor Sustainability program', '2025-04',
           'https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf',
           'US-gov public domain', 'p.9: Arc DED data package and code case template; Section III working group preparing arc-DED and LPBF code cases'),
]
d = {
    'nominal_valve_size': Dim(203, "S1 p.2 ('8in valve', stated nominal); bore taken as 8 in (est.)", '+-25 (nominal size, not measured bore)', unit='mm', note='nominal valve size (bore)'),
    'mass_as_printed': Dim(454, 'S1 p.2 (~1000 lb, stated approximate)', '+-50', unit='kg', note='mass as printed'),
    'thick_wall_layer_width': Dim(78.7, 'S2 p.21 (3.1 in, 9 beads per layer, stated for the slow-cooling, high-heat-input qualification wall)', '+-2; wall of the valve itself not stated', unit='mm', note='thick-wall layer width (PQR)'),
    'thin_wall_layer_width': Dim(15.2, 'S2 p.21 (0.6 in, 1 bead per layer, stated for the slow-cooling, high-heat-input qualification wall)', '+-1', unit='mm', note='thin-wall layer width (PQR)'),
    'body_wall_thickness': Dim(40, 'est.: mass 454 kg of steel (~57 L) around an NPS 8 run with a bonnet neck implies a thick near-net wall of ~30-50 mm before machining', '+-15', unit='mm', note='body wall thickness'),
    'end_to_end_length': Dim(500, 'est.: NPS 8 Class 300-600 gate/globe valve face-to-face ~420-660 mm (ASME B16.10 range)', '+-150', unit='mm', note='end-to-end length'),
}
v = lambda k: float(d[k].value)

MAT = 'ER316LSi (deposited 316LSi stainless steel; 316L density used)'
refpart.DENSITY.setdefault(MAT, 7.95)
d['body_wall_thickness'].note = 'researcher estimate, not used: with a typical neck a 40 mm wall gives only ~300 kg, so the model uses the 3.1 in PQR thick-wall width instead (see body_wall)'
d.update({
    'body_wall': Dim(78.7, 'S2 p.21: the PQR thick wall (3.1 in, 9 beads per layer), assumed here to be the wall the body was deposited with; it reaches the stated ~1000 lb with a modest neck', '+-25', note='as-deposited wall thickness (run, neck)'),
    'gate_cavity_d': Dim(250.0, 'est.: gate cavity about 1.2 x the 8 in bore, typical of NPS 8 gate valves', '+-30', note='gate (bonnet) cavity diameter'),
    'top_flange_od': Dim(500.0, 'est.: bonnet flange around the neck, as on NPS 8 Class 300-600 gate valves', '+-60', note='bonnet flange outer diameter'),
    'top_flange_t': Dim(60.0, 'est.: bonnet flange thickness with machining stock', '+-20', note='bonnet flange thickness'),
    'neck_top_z': Dim(435.0, 'est.: set so the model weighs ~454 kg (S1 p.2, ~1000 lb) with the walls above', '+-80', note='top of the bonnet flange above the run axis'),
    'pocket_depth': Dim(20.0, 'est.: gate pocket below the bore', '+-10', note='gate pocket depth below the bore'),
})

# ---- geometry ----
b, wall, L = v('nominal_valve_size'), v('body_wall'), v('end_to_end_length')
Dc = v('gate_cavity_d')
ztop, tf = v('neck_top_z'), v('top_flange_t')
body = cq.Workplane("YZ").workplane(offset=-L / 2.0).circle(b / 2.0 + wall).extrude(L)
body = body.union(cq.Workplane("XY").circle(Dc / 2.0 + wall).extrude(ztop - tf))
body = body.union(cq.Workplane("XY").workplane(offset=ztop - tf).circle(v('top_flange_od') / 2.0).extrude(tf))
body = body.cut(cq.Workplane("YZ").workplane(offset=-L / 2.0 - 1).circle(b / 2.0).extrude(L + 2))
zp = -b / 2.0 - v('pocket_depth')
body = body.cut(cq.Workplane("XY").workplane(offset=zp).circle(Dc / 2.0).extrude(ztop - zp + 1))
SHAPE = cq.Workplane("XY").add(body.val())
print('mass check: %.0f kg (stated ~454 kg, ~1000 lb)' % (SHAPE.val().Volume() / 1e6 * 7.95))

part = Part(
    slug='epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body', sources=S, dims=d,
    name='8 in valve body printed by gas metal arc DED in ER316LSi (replacement for a 316L valve body)',
    catalog_id='epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body',
    material=MAT,
    process='WAAM (gas metal arc DED, spray transfer)',
    grade='D',
    grade_reason='Only the nominal size (8 in) and the approximate mass (~1000 lb) are stated (S1 p.2), with a photo without scale; valve type, pressure class, ends and walls are not. The model is a generic NPS 8 gate valve body preform whose wall is taken from the qualification thick wall (S2 p.21) and whose neck height is set by the mass.',
    plausible=['gate-valve layout: straight run with a central bonnet neck and a bonnet flange (type not stated)',
               '78.7 mm as-deposited wall (the PQR thick-wall width), 250 mm gate cavity, 500 mm end to end, plain ends',
               'smooth surfaces (the real preform has the stepped, rippled bead surface)'],
    pins_down=['8 in valve, about 1000 lb as printed (S1 p.2)', 'GMA-DED (spray transfer) in ER316LSi, qualified to ASME IX with thin (0.6 in) and thick (3.1 in, 9-bead) PQR walls (S2 p.21, p.22)',
               'replacement for a 316L valve body, EPRI and Lincoln Electric (S2 p.20)'],
    still_guessed=['valve type (gate or globe), pressure class and end connections', 'wall thickness, end-to-end length and neck height', 'where the original valve served'],
    min_wall=78.7,
    min_hole=203.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Near-net wire-arc DED preform for an 8 in 316L valve body replacement, built to qualify GMA-DED under ASME IX and the Section III arc-DED code case [S1][S2][S4]',
    method='The NRC workshop slide shows the printed body captioned "8in Valve ~1000 lbs (EPRI/Lincoln Electric)" (S1 p.2); Lincoln Electric\'s slides give the qualification walls: one bead (0.6 in) and nine beads (3.1 in) per layer at slow cooling and high heat input (S2 p.21). The body is drawn as a generic NPS 8 gate valve preform: an 8 in bore run 500 mm end to end (mid-range of ASME B16.10 face-to-face for NPS 8, est.), a 250 mm gate cavity rising into a neck and a 500 mm bonnet flange, all with the 3.1 in thick-wall width as the as-deposited wall. The neck height is set so the model weighs about the stated 1000 lb (printed by build.py).',
    section_suggestion='a full-size 79 x 47 x 11 mm block across the as-deposited wall (the thick PQR wall), on the T3 plate',
    print_note='At about half a meter in every direction this is the largest part in the set; FT-1 can only take a ~0.03x shape model. A wire-arc preform is not an LPBF part: the useful FT-1 print is a full-size block across the 79 mm wall, to compare LPBF 316L with the GMA-DED wall\'s properties.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
