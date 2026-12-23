"""Valve obturator (closure plug/disc) for an auxiliary-circuit valve, printed replacement (EDF Nuclear Production Division (DPN), Operational Technical Unit (UTO), with EDF R&D (PROFI project) [S1]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', "Le parc nucleaire a l'heure de la fabrication additive (R&D : la fabrication additive, un atout pour le nucleaire)", 'EDF Group (interview with a DPN/UTO specialist in innovative manufacturing)', '2026-06-17',
           'https://www.edf.fr/groupe-edf/inventer-l-avenir-de-l-energie/r-d-un-savoir-faire-mondial/pepites-r-d/fabrication-additive/laboratoires-dedies/benefices-production',
           'copyrighted, cited only', 'Belleville-sur-Loire rusted valve obturator replaced by an SLM part; auxiliary circuits only; Blayais valve yoke via printed mold (page metadata date; interview likely from about 2021)'),
    Source('S2', 'La fabrication additive au service de la maintenance et de la surete des installations', 'EDF Group (EDF R&D)', '2026-06-17',
           'https://www.edf.fr/groupe-edf/inventer-l-avenir-de-l-energie/r-d-un-savoir-faire-mondial/pepites-r-d/fabrication-additive/revolution-modes-production',
           'copyrighted, cited only', 'for the nuclear fleet EDF works on valve spare parts by rapid casting or SLM; cold spray and laser cladding for repairs; WAAM lab at Chatou (page metadata date)'),
]
d = {
    'obturator_diameter': Dim(60, 'est.: small auxiliary-circuit valve plug that fits typical SLM build volumes; no size published', '+-40', unit='mm', note='obturator diameter'),
}
v = lambda k: float(d[k].value)

MAT = 'not stated (stainless steel assumed; 316L density used)'
refpart.DENSITY.setdefault(MAT, 7.95)
# EDF publishes no size, photo or drawing (S1): a generic globe-valve plug (obturator) with a conical seat face and a
# threaded, pinned stem connection
d.update({
    'plug_h': Dim(22.0, 'est.: plug body height for a ~60 mm auxiliary-circuit valve plug', '+-8', note='plug body height'),
    'seat_angle': Dim(45.0, 'est.: common conical seat angle (half-angle) of globe-valve plugs', '+-15', unit='deg', note='seat cone half-angle'),
    'seat_drop': Dim(8.0, 'est.: axial length of the conical seating face', '+-4', note='seat cone length'),
    'boss_d': Dim(30.0, 'est.: stem boss on top of the plug', '+-8', note='stem boss diameter'),
    'boss_h': Dim(15.0, 'est.', '+-6', note='stem boss height'),
    'stem_bore': Dim(14.0, 'est.: tapped bore for an M16 stem end (tap drill ~14 mm)', '+-3', note='stem bore (tap drill)'),
    'stem_bore_depth': Dim(24.0, 'est.', '+-8', note='stem bore depth'),
    'pin_hole': Dim(5.0, 'est.: cross pin locking the stem', '+-1.5', note='cross pin hole'),
})

# ---- geometry ----
D, h = v('obturator_diameter'), v('plug_h')
drop = v('seat_drop')
r_tip = D / 2.0 - drop * math.tan(math.radians(v('seat_angle')))
# revolve the plug profile: conical seat at the bottom, cylinder, stem boss on top
prof = [(0, 0), (r_tip, 0), (D / 2.0, drop), (D / 2.0, h), (v('boss_d') / 2.0, h), (v('boss_d') / 2.0, h + v('boss_h')), (0, h + v('boss_h'))]
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
top = h + v('boss_h')
body = body.cut(cq.Workplane("XY").workplane(offset=top - v('stem_bore_depth')).circle(v('stem_bore') / 2.0).extrude(v('stem_bore_depth') + 1))
body = body.cut(cq.Workplane("YZ").workplane(offset=-v('boss_d')).center(0, h + v('boss_h') / 2.0).circle(v('pin_hole') / 2.0).extrude(2 * v('boss_d')))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='edf-slm-valve-obturator-belleville-sur-loire', sources=S, dims=d,
    name='Valve obturator (closure plug/disc) for an auxiliary-circuit valve, printed replacement',
    catalog_id='edf-slm-valve-obturator-belleville-sur-loire',
    material=MAT,
    process='LPBF (SLM)',
    grade='D',
    grade_reason='EDF states only that a rusted valve obturator on an auxiliary circuit at Belleville-sur-Loire was replaced by an SLM-printed part (S1); no size, photo or drawing is published. The model is a generic 60 mm globe-valve plug.',
    plausible=['the whole geometry: a 60 mm plug with a 45 deg conical seat face, a stem boss with a tapped bore and a cross pin hole'],
    pins_down=['a valve obturator (closure element) printed by SLM to replace a rusted original on an auxiliary circuit at Belleville-sur-Loire (S1)'],
    still_guessed=['valve type (globe plug, gate disc or butterfly disc), size and stem connection', 'alloy', 'installation date'],
    min_wall=8.0,
    min_hole=5.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Closure element of an auxiliary-circuit valve, printed to replace a rusted original at Belleville-sur-Loire [S1]',
    method='EDF\'s interview (S1) reports the replacement but gives no geometry; EDF R&D says its fleet AM work targets valve spare parts (S2). The obturator is drawn as a typical globe-valve plug of the researcher\'s estimated 60 mm diameter: a revolved profile with a 45 deg conical seating face, a 22 mm body and a 30 mm stem boss with a tapped stem bore and a cross pin hole. Treat every number as a placeholder for the class of part.',
    section_suggestion='the whole plug at about 0.4x on D40, or a full-size 11 mm slice through the seat cone and stem bore (60 x 37 mm) on T3',
    print_note='A 60 mm plug is just too wide for the D40 plate and too tall for T3 at full size; the seat cone and stem bore can be printed as a full-size axial slice on T3, which is the useful check (seat-face surface and the tapped bore).',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
