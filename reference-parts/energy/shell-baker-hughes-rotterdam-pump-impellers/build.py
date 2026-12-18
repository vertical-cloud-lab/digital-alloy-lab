"""Printed impellers that Shell put into a centrifugal pump at its Energy and Chemicals Park Rotterdam, made with Baker Hughes
(reported May 2022), as part of a digital, print-on-demand spares effort (Shell puts the cost of holding spares at about
$100,000 per pump). Reconstruction for issue 578 (grade D): S1 gives the service and the partner, with no dimensions,
alloy, process or count. The model is a plausible closed refinery process-pump impeller. Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from impeller import closed_pump_impeller  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'Shell 3D prints impellers for pump for its Dutch refinery', '3DPrint.com', '2022-05-10', 'https://3dprint.com/291155/shell-3d-prints-impellers-for-pump-for-its-dutch-refinery/', 'copyrighted, cited only', 'printed impellers in a centrifugal pump at the Shell Energy and Chemicals Park Rotterdam, with Baker Hughes (qualified by Shell to supply its Italian oil operations); a digital impeller portfolio and a repeatable vendor qualification process as goals; spares holding about $100,000 per pump; no size, alloy, process or count'),
]
d = {
    'od': Dim(280.0, 'est.: impeller of an API 610 refinery process pump (S1 gives no size)', '+-100'),
    'eye': Dim(120.0, 'est.', '+-25'),
    'hub': Dim(80.0, 'est.', '+-15'),
    'bore': Dim(55.0, 'est.', '+-12'),
    'hub_len': Dim(70.0, 'est.', '+-15'),
    'b2': Dim(20.0, 'est.', '+-8'),
    'b1': Dim(48.0, 'est.', '+-10'),
    'shroud_t': Dim(6.0, 'est.', '+-2'),
    'n_vanes': Dim(6, 'est.', '+-2', unit='count'),
    'vane_t': Dim(5.5, 'est.', '+-1.5'),
    'wrap': Dim(90.0, 'est.', '+-25', unit='deg'),
    'r_in': Dim(64.0, 'est.', '+-10'),
    'ring_od': Dim(140.0, 'est.: front wear-ring land', '+-15'),
}
v = {k: float(x.value) for k, x in d.items()}
body = closed_pump_impeller(v["od"], v["eye"], v["hub"], v["bore"], v["hub_len"], v["b2"], v["b1"], v["shroud_t"],
                            v["n_vanes"], v["vane_t"], v["wrap"], v["r_in"], v["ring_od"])

part = Part(
    slug='shell-baker-hughes-rotterdam-pump-impellers',
    name='Shell / Baker Hughes printed centrifugal pump impeller, Shell Energy and Chemicals Park Rotterdam (2022)',
    catalog_id='shell-baker-hughes-rotterdam-pump-impellers',
    material='Steel (grade not stated)',
    process='Metal AM (process not stated)',
    grade="D",
    grade_reason='S1 gives the site, the pump type and the partner, with two uncaptioned photos and no dimensions, alloy, process or count. The model is a plausible closed refinery process-pump impeller.',
    sources=S,
    dims=d,
    plausible=['280 mm closed impeller with a 120 mm eye', 'six backward-swept 5.5 mm vanes, 90 degrees of wrap, 20 mm outlet width', '6 mm shrouds, wear-ring land, keyed 55 mm bore'],
    pins_down=['printed impellers running in a centrifugal pump at the Shell Energy and Chemicals Park Rotterdam, made with Baker Hughes (S1)', 'spares holding of about $100,000 per pump, the cost a digital impeller portfolio aims to cut (S1)'],
    still_guessed=['every dimension', 'the vane count and shape', 'the alloy and process', 'how many impellers'],
    min_wall=v["shroud_t"],
    min_hole=v["bore"],
    section_axis="y",
    section_at=0.3,
    view=(1.0, -1.1, 1.0),
    role='Impeller of a refinery centrifugal pump. Printing on demand from a digital inventory replaces holding a spare (about $100,000 per pump, per Shell) and a long casting lead time (S1).',
    method="""
1. S1 gives the site, the pump type and the partner; nothing about the geometry is public.
2. The model uses this folder's closed-impeller generator (`_lib/impeller.py`): a 280 mm back shroud with hub, a conical front shroud with a wear-ring land, six backward-swept vanes and a keyed bore.
""",
    section_suggestion='a full-size 11 mm slab through the hub and one vane passage on T3; or a 0.13x scale model on D40',
    print_note="""
The impeller is about 280 mm across: a 0.13x model on D40, or a full-size slab on T3 through the hub, both shrouds and a vane passage. Its value to the lab is less the geometry than the qualification route: Shell and Baker Hughes aimed for a repeatable way to qualify printed-impeller vendors.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
