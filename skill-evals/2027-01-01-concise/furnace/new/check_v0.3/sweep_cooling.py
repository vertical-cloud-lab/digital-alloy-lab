"""Free cooling after a power cut (or a limit trip) at the setpoint, for the proposed design and the options that change
it: setpoint, in-tube plug position, end insulation, board thickness. Each row also gives the heat loss, the heater
margin at low line, the O-ring, the skin and the tube-exit bending index, so the trade-offs sit in one table.
Writes results/cooling_options.json and results/cooling_options.md."""
import copy, json, os, sys
import yaml
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from furnace_check import free_cooling, axial_metrics, wire
ROOT = os.path.dirname(HERE)
a = yaml.safe_load(open(os.path.join(HERE, 'assumptions.yaml')))
crit = yaml.safe_load(open(os.path.join(HERE, 'criteria.yaml')))
pc = yaml.safe_load(open(os.path.join(HERE, 'proposed', 'furnace_params_v0.4-candidate.yaml')))
pw = yaml.safe_load(open(os.path.join(HERE, 'proposed', 'furnace_params_v0.4-candidate-water.yaml')))
ref_idx = json.load(open(os.path.join(HERE, 'results', 'v0.2', 'results.json')))['details']['axial']['bending_index_MPa']
lim = next(v for ub, v in crit['tube_ramp']['table_C_per_min'] if pc['tube']['od_mm'] <= ub)
Ta = a['ambient_C']['nominal']
w = wire(pc, a)
P_low = a['line_voltage_V']['low'] ** 2 / w['R_hot']


def var(p, **kw):
    q = copy.deepcopy(p)
    for k, v in kw.items():
        sec, key = k.split('__'); q.setdefault(sec, {})[key] = v
    return q


def od(p):
    return p['heated_zone']['former_od_mm'] + 2 * p['insulation']['radial_thickness_mm'] + 2 * p['shell'].get('gap_mm', 0) + 2 * 1.2 * 2


cases = [('proposed (75 mm end insulation, plug 25 mm outside, 50 mm board, fan gap, no water)', pc, 1100),
         ('same with water collars', pw, 1100),
         ('same, 1050 C setpoint', pc, 1050),
         ('same, 1000 C setpoint', pc, 1000),
         ('50 mm end insulation (v0.3)', var(pc, insulation__end_plug_thickness_mm=50), 1100),
         ('plug at the hot-zone end', var(pc, tube_plugs__inner_face_from_heated_zone_mm=0), 1100),
         ('75 mm board', var(pc, insulation__radial_thickness_mm=75), 1100),
         ('100 mm board (v0.2)', var(pc, insulation__radial_thickness_mm=100), 1100)]
rows = []
for name, p, Ts in cases:
    fc = free_cooling(p, a, Ts, Ta, lim)
    r = fc['report']
    ax = axial_metrics(r, p, a)
    worst = max(fc['rate_2d_C_per_min'], fc['rate_lumped_C_per_min'])
    rows.append(dict(case=name, setpoint_C=Ts, body_od_mm=od(p), rate_2d=fc['rate_2d_C_per_min'], rate_lumped=fc['rate_lumped_C_per_min'],
                     minutes_over=fc['minutes_over_limit'], worst_over_limit_pct=100 * (worst / lim - 1), loss_W=r['heater_power_W'],
                     ratio_low=P_low / r['heater_power_W'], T_oring_C=r['T_oring_C'], skin_C=r['skin_touch_max_C'],
                     index_vs_v02=ax['bending_index_MPa'] / ref_idx))
    print(name, f"{fc['rate_2d_C_per_min']:.2f} / {fc['rate_lumped_C_per_min']:.2f}", flush=True)
L = [f'| Case | Body OD, mm | Free cooling, C/min (2D / lumped) | Over {lim} C/min for | Worst vs limit | Loss at setpoint (2D), W | Heater margin at 114 V (2D) | O-ring, C | Skin, C | Bending index vs v0.2 |',
     '|---|---|---|---|---|---|---|---|---|---|']
for r in rows:
    L.append(f"| {r['case']} | {r['body_od_mm']:.0f} | {r['rate_2d']:.1f} / {r['rate_lumped']:.1f} | {r['minutes_over']:.0f} min | {r['worst_over_limit_pct']:+.0f} % | "
             f"{r['loss_W']:.0f} | {r['ratio_low']:.2f} | {r['T_oring_C']:.0f} | {r['skin_C']:.0f} | {r['index_vs_v02']:.1f}x |")
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
json.dump(dict(limit_C_per_min=lim, P_low_W=P_low, rows=rows), open(os.path.join(HERE, 'results', 'cooling_options.json'), 'w'), indent=1)
open(os.path.join(HERE, 'results', 'cooling_options.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
