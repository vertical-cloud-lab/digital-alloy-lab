"""Sulzer printed stainless-steel impeller for the condensate pump (Dutch OEM origin, closed-loop condensate system) of a large LNG
plant in Southeast Asia: reverse-engineered with no drawings, printed by selective laser melting in place of a cast-iron
impeller that wore by corrosion and erosion, then heat-treated and finish-machined, and shipped in 8 weeks. Reconstruction
for issue 578 (grade D): S1 gives the service, the materials, the process and the lead times, but no dimensions. The model
is a plausible closed condensate-pump impeller. Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from impeller import closed_pump_impeller  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'Reducing critical spare replacement lead time (case study)', 'Sulzer', 'n.d.', 'https://www.sulzer.com/en/shared/case-studies/reducing-critical-spare-replacement-lead-time', 'copyrighted, cited only', 'condensate pump of Dutch OEM origin in a closed-loop condensate system at a large LNG plant in Southeast Asia; one impeller reverse-engineered (no drawings) and printed by SLM in stainless steel (up to 99.9% relative density) to replace a low-grade cast-iron impeller worn by corrosion and erosion; heat treatment and finish machining; shipped within 8 weeks, 12 weeks faster than casting, turnaround 40% shorter'),
]
d = {
    'od': Dim(200.0, 'est.: impeller of a condensate pump of its class (S1 gives no size)', '+-50'),
    'eye': Dim(90.0, 'est.', '+-18'),
    'hub': Dim(60.0, 'est.', '+-10'),
    'bore': Dim(40.0, 'est.', '+-8'),
    'hub_len': Dim(50.0, 'est.', '+-12'),
    'b2': Dim(14.0, 'est.', '+-5'),
    'b1': Dim(34.0, 'est.', '+-8'),
    'shroud_t': Dim(4.5, 'est.', '+-1.5'),
    'n_vanes': Dim(6, 'est.', '+-2', unit='count'),
    'vane_t': Dim(4.0, 'est.', '+-1.5'),
    'wrap': Dim(95.0, 'est.', '+-25', unit='deg'),
    'r_in': Dim(48.0, 'est.', '+-8'),
    'ring_od': Dim(104.0, 'est.: front wear-ring land', '+-12'),
}
v = {k: float(x.value) for k, x in d.items()}
body = closed_pump_impeller(v["od"], v["eye"], v["hub"], v["bore"], v["hub_len"], v["b2"], v["b1"], v["shroud_t"],
                            v["n_vanes"], v["vane_t"], v["wrap"], v["r_in"], v["ring_od"])

part = Part(
    slug='sulzer-lng-plant-slm-condensate-pump-impeller',
    name='Sulzer SLM stainless-steel condensate pump impeller for an LNG plant (reverse-engineered, replaces cast iron)',
    catalog_id='sulzer-lng-plant-slm-condensate-pump-impeller',
    material='Steel (grade not stated)',
    process='LPBF (selective laser melting), heat treatment, finish machining',
    grade="D",
    grade_reason='S1 gives the service, the materials, the process chain and the lead times, but no dimensions, vane count or photo of the part. The model is a plausible closed condensate-pump impeller.',
    sources=S,
    dims=d,
    plausible=['200 mm closed impeller with a 90 mm eye', 'six backward-swept 4 mm vanes, 95 degrees of wrap, 14 mm outlet width', '4.5 mm shrouds, wear-ring land, keyed 40 mm bore'],
    pins_down=['condensate pump impeller (closed-loop condensate system) at a large LNG plant in Southeast Asia (S1)', 'reverse-engineered with no drawings and printed by SLM in stainless steel in place of cast iron; heat-treated and finish-machined; 8 weeks, 40% faster turnaround (S1)'],
    still_guessed=['every dimension', 'the vane count and shape', 'the stainless grade', 'the number of stages in the pump'],
    min_wall=v["shroud_t"],
    min_hole=v["bore"],
    section_axis="y",
    section_at=0.3,
    view=(1.0, -1.1, 1.0),
    role="Impeller of the condensate pump in an LNG plant's closed condensate loop. The cast-iron original wore fast by corrosion and erosion; the printed stainless one has no pattern or mold, so it came in 8 weeks instead of 20 (S1).",
    method="""
1. S1 gives the service, the materials and the process chain; no dimension is public.
2. The model uses this folder's closed-impeller generator (`_lib/impeller.py`): a 200 mm back shroud with hub, a conical front shroud with a wear-ring land, six backward-swept vanes and a keyed bore.
""",
    section_suggestion='a full-size 11 mm slab through the hub and one vane passage on T3; or a 0.18x scale model on D40',
    print_note="""
The impeller is about 200 mm across: on FT-1 a 0.18x model on D40, or a full-size slab on T3 through the hub, both shrouds and a vane passage. FT-1's second powder, 316L, is the right family for this part's stainless steel, so the slab is also a material match.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
