"""Axial temperature gradient and curvature of the tube wall at the hot-zone exit, for the proposed design and variants
of plug position, tube length and flange cooling. Also a shell-bending stress INDEX, E*alpha*R*t*|T''|/(2(1-nu^2)), used
only to compare designs with each other (v0.2 as the reference the owner accepted), not as a strength check.
Writes results/gradient_variants.json and .md."""
import copy, json, os, sys
import numpy as np
import yaml
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from thermal2d import FurnaceModel
from furnace_check import axial_metrics
ROOT = os.path.dirname(HERE)
a = yaml.safe_load(open(os.path.join(HERE, 'assumptions.yaml')))
p02 = yaml.safe_load(open(os.path.join(ROOT, 'furnace', 'furnace_params_v0.2.yaml')))
p03 = yaml.safe_load(open(os.path.join(ROOT, 'furnace', 'furnace_params_v0.3.yaml')))
pc = yaml.safe_load(open(os.path.join(HERE, 'proposed', 'furnace_params_v0.4-candidate.yaml')))
pw = yaml.safe_load(open(os.path.join(HERE, 'proposed', 'furnace_params_v0.4-candidate-water.yaml')))
def var(p, **kw):
    q = copy.deepcopy(p)
    for k, v in kw.items():
        sec, key = k.split('__'); q.setdefault(sec, {})[key] = v
    return q
cases = [('v0.2 as drawn (reference)', p02), ('v0.3 as drawn', p03),
         ('proposed: 700 mm tube, uncooled flanges, 75 mm end insulation, plug 25 mm outside the hot zone', pc),
         ('same with 50 mm end insulation (v0.3)', var(pc, insulation__end_plug_thickness_mm=50)),
         ('proposed with water collars', pw),
         ('plug right at the hot-zone end', var(pc, tube_plugs__inner_face_from_heated_zone_mm=0)),
         ('plug 50 mm outside the hot zone', var(pc, tube_plugs__inner_face_from_heated_zone_mm=50)),
         ('two 25 mm plugs 25 mm apart from the hot-zone end', var(pc, tube_plugs__inner_face_from_heated_zone_mm=0, tube_plugs__length_mm=25, tube_plugs__per_end=2, tube_plugs__spacing_mm=25)),
         ('600 mm tube (v0.3 length), uncooled flanges', var(var(pc, tube__length_mm=600), end_flanges__distance_from_heated_zone_mm=150)),
         ('800 mm tube, uncooled flanges', var(var(pc, tube__length_mm=800), end_flanges__distance_from_heated_zone_mm=250))]
rows = []
for name, p in cases:
    m = FurnaceModel(p, a); r = m.solve(T_set=1100.)
    ax = axial_metrics(r, p, a)
    rows.append(dict(case=name, grad_max_K_per_mm=ax['grad_max_K_per_mm'], z_at_grad_max_mm=ax['z_at_grad_max_mm'],
                     curv_max_K_per_mm2=ax['curv_max_K_per_mm2'], stress_index_MPa=ax['bending_index_MPa'], T_oring_C=r['T_oring_C'], P_W=r['heater_power_W'],
                     uniform5_mm=r['uniform_zone_5C_mm']))
ref = rows[0]['stress_index_MPa']
L = ['| Case | Max axial gradient, K/mm (at z, mm) | Max curvature, K/mm2 | Bending index vs v0.2 | O-ring, C | Power at 1100 C, W | +/-5 C zone, mm |', '|---|---|---|---|---|---|---|']
for r in rows:
    r['index_vs_v02'] = r['stress_index_MPa'] / ref
    L.append(f"| {r['case']} | {r['grad_max_K_per_mm']:.1f} ({r['z_at_grad_max_mm']:.0f}) | {r['curv_max_K_per_mm2']:.2f} | {r['index_vs_v02']:.1f}x | {r['T_oring_C']:.0f} | {r['P_W']:.0f} | {r['uniform5_mm']:.0f} |")
json.dump(rows, open(os.path.join(HERE, 'results', 'gradient_variants.json'), 'w'), indent=1)
open(os.path.join(HERE, 'results', 'gradient_variants.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
