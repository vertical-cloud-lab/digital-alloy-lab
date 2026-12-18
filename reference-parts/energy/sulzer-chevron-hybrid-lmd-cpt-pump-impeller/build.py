"""Sulzer hybrid-manufactured impeller for a Chevron CPT process pump in corrosive service: a forging machined into the impeller
core, then laser metal deposition (50-100 um powder) alternating with 5-axis milling in one cell until the impeller is
complete; tested at Sulzer, installed in 2019, and found in excellent condition when removed and inspected.
Reconstruction for issue 578 (grade D): S1 gives the pump, the process and the history, but no dimensions or alloy. The
model is a plausible closed CPT-class impeller. Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from impeller import closed_pump_impeller  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'Chevron: hybrid machining (case study)', 'Sulzer', 'n.d.', 'https://www.sulzer.com/en/shared/case-studies/chevron-hybrid-machining', 'copyrighted, cited only', 'Sulzer CPT pump in corrosive service; a forging machined to the impeller core, then laser metal deposition of 50-100 um powder alternating with 5-axis CNC milling in one cell; built in days (a casting takes 15-20 weeks); tested at Sulzer, installed on site in 2019; dimensional and metallurgical inspection after removal found it in excellent condition'),
    Source('S2', 'Sulzer creates hybrid AM process for Chevron', 'Turbomachinery International', 'n.d.', 'https://www.turbomachinerymag.com/sulzer-creates-hybrid-am-process-for-chevron/', 'copyrighted, cited only', 'read: same project; the eye and core are 5-axis machined from a forging, then material is added by laser metal deposition (50-100 um powder) and finish-machined in the same hybrid cell, repeated until the impeller is complete; days against 15-20 weeks for a casting; no dimensions'),
]
d = {
    'od': Dim(250.0, 'est.: impeller of a CPT-class chemical process pump (S1 gives no size)', '+-80'),
    'eye': Dim(105.0, 'est.', '+-20'),
    'hub': Dim(70.0, 'est.', '+-12'),
    'bore': Dim(45.0, 'est.', '+-10'),
    'hub_len': Dim(58.0, 'est.', '+-15'),
    'b2': Dim(16.0, 'est.', '+-6'),
    'b1': Dim(40.0, 'est.', '+-10'),
    'shroud_t': Dim(5.0, 'est.', '+-1.5'),
    'n_vanes': Dim(6, 'est.', '+-2', unit='count'),
    'vane_t': Dim(5.0, 'est.', '+-1.5'),
    'wrap': Dim(90.0, 'est.', '+-25', unit='deg'),
    'r_in': Dim(56.0, 'est.', '+-10'),
    'ring_od': Dim(125.0, 'est.: front wear-ring land', '+-15'),
}
v = {k: float(x.value) for k, x in d.items()}
body = closed_pump_impeller(v["od"], v["eye"], v["hub"], v["bore"], v["hub_len"], v["b2"], v["b1"], v["shroud_t"],
                            v["n_vanes"], v["vane_t"], v["wrap"], v["r_in"], v["ring_od"])

part = Part(
    slug='sulzer-chevron-hybrid-lmd-cpt-pump-impeller',
    name='Sulzer / Chevron CPT process-pump impeller built by laser metal deposition and 5-axis milling on a forged core',
    catalog_id='sulzer-chevron-hybrid-lmd-cpt-pump-impeller',
    material='Steel (grade not stated)',
    process='Hybrid: forged core, then powder laser metal deposition alternating with 5-axis milling',
    grade="D",
    grade_reason='S1 gives the pump, the process chain and the service history, with photos of trials but no dimensions, vane count or alloy. The model is a plausible closed CPT-class impeller; which features came from the forging and which were deposited is not drawn.',
    sources=S,
    dims=d,
    plausible=['250 mm closed impeller with a 105 mm eye', 'six backward-swept 5 mm vanes, 90 degrees of wrap, 16 mm outlet width', '5 mm shrouds, wear-ring land, keyed 45 mm bore'],
    pins_down=['impeller of a Sulzer CPT pump in corrosive service for Chevron (S1)', 'forged core, then laser metal deposition of 50-100 um powder alternating with 5-axis milling in one cell; built in days against 15-20 weeks for a casting (S1)', 'installed 2019; excellent condition at the post-removal dimensional and metallurgical inspection (S1)'],
    still_guessed=['every dimension', 'the vane count and shape', 'the alloy', 'how much of the impeller is forging and how much is deposit'],
    min_wall=v["shroud_t"],
    min_hole=v["bore"],
    section_axis="y",
    section_at=0.3,
    view=(1.0, -1.1, 1.0),
    role='Impeller of a refinery process pump handling a corrosive fluid. Built from a forged core by laser deposition and milling in days instead of the 15-20 weeks a casting takes, it ran in service and passed inspection afterwards (S1).',
    method="""
1. S1 gives the pump, the hybrid process and the history; no dimension is public.
2. The model uses this folder's closed-impeller generator (`_lib/impeller.py`): a 250 mm back shroud with hub, a conical front shroud with a wear-ring land, six backward-swept vanes and a keyed bore. In the real part, the hub and back shroud would come from the machined forging and the vanes and front shroud from the deposit (our reading of S1).
""",
    section_suggestion='a full-size 11 mm slab through the hub and one vane passage on T3; or a 0.14x scale model on D40',
    print_note="""
The impeller is about 250 mm across: a 0.14x model on D40 or a full-size slab through a vane passage on T3. FT-1 cannot reproduce the hybrid deposit-and-mill route, but the slab shows the closed passage that the deposition had to build between milling passes.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
