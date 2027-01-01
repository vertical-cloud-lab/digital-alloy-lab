"""Body options for the skin-temperature conflict, each run through both heat-flow routes on the candidate design
(in-tube plugs, 700 mm tube, uncooled flanges, 12 ohm heater). Writes results/body_options.json and results/body_options.md."""
import copy, json, os, sys
import yaml
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from thermal2d import FurnaceModel
import hand
from furnace_check import wire
ROOT = os.path.dirname(HERE)
a0 = yaml.safe_load(open(os.path.join(HERE, 'assumptions.yaml')))
base = yaml.safe_load(open(os.path.join(HERE, 'proposed', 'furnace_params_v0.4-candidate.yaml')))
w = wire(base, a0)
P_low = (a0['line_voltage_V']['low']) ** 2 / w['R_hot']
DW = 'double wall, 25 mm fan-ventilated gap'
opts = [
    ('v0.3 body: 50 mm board, single wall', 50, 'single wall, painted steel', {}, {}),
    ('50 mm board + 25 mm fan-cooled gap, low-e gap faces (candidate)', 50, DW, {'gap_face_emissivity': 0.2}, {}),
    ('same, fan stopped', 50, DW, {'gap_face_emissivity': 0.2}, {'fan_flow_L_per_s': 1.5, 'h_gap_W_per_m2K': 3}),
    ('50 mm board + 25 mm fan-cooled gap, painted gap faces', 50, DW, {}, {}),
    ('100 mm board, single wall', 100, 'single wall, painted steel', {}, {}),
    ('100 mm board + 25 mm fan-cooled gap, painted (v0.2 body)', 100, DW, {}, {}),
    ('165 mm board, single wall', 165, 'single wall, painted steel', {}, {}),
]
rows = []
for name, t, sh, shell_extra, dw in opts:
    p = copy.deepcopy(base)
    p['insulation']['radial_thickness_mm'] = t
    p['shell'] = {'construction': sh, 'emissivity': 0.9, **shell_extra}
    a = copy.deepcopy(a0); a['double_wall'].update(dw)
    res = {}
    for Ta in (a0['ambient_C']['nominal'], a0['ambient_C']['worst']):
        rB = FurnaceModel(p, a, ambient_C=Ta).solve(T_set=1100.)
        rA = hand.total_loss(p, a, 1100., Ta)
        res[Ta] = (rB, rA)
    rB, rA = res[a0['ambient_C']['nominal']]
    od = 100 + 2 * t + (2 * 25 if 'double' in sh else 0) + 2 * 1.2 * (2 if 'double' in sh else 1)
    rows.append(dict(option=name, od_mm=od, touch_B=rB['skin_touch_max_C'], touch_A=rA['T_touch_C'],
                     touch_B_worst=res[a0['ambient_C']['worst']][0]['skin_touch_max_C'],
                     loss_B=rB['heater_power_W'], loss_A=rA['total_W'], ratio_low=P_low / max(rB['heater_power_W'], rA['total_W'])))
mp = {200: 0.022, 400: 0.027, 600: 0.034, 800: 0.040}
pm = copy.deepcopy(base); pm['shell'] = {'construction': 'single wall', 'emissivity': 0.9}
r2 = hand.radial_two_layer(pm, a0, 1100., 25., 25, 25, sorted(mp.items()))
r2w = hand.radial_two_layer(pm, a0, 1100., 35., 25, 25, sorted(mp.items()))
rows.append(dict(option='25 mm board + 25 mm microporous panel, single wall (hand route only; typical microporous k)', od_mm=r2['od_mm'] + 2.4,
                 touch_B=None, touch_A=r2['T_shell_C'], touch_B_worst=None, touch_A_worst=r2w['T_shell_C'], loss_B=None, loss_A=None, ratio_low=None,
                 note=f"board/microporous interface {r2['T_interface_C']:.0f} C (microporous limit ~1000 C)"))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
json.dump(dict(P_low_W=P_low, rows=rows), open(os.path.join(HERE, 'results', 'body_options.json'), 'w'), indent=1)
L = ['| Body option | OD, mm | Skin, 25 C room (2D / hand) | Skin, 35 C room (2D) | Loss at 1100 C (2D / hand) | Heater margin at 114 V |', '|---|---|---|---|---|---|']
f = lambda v, fmt='{:.0f}': '-' if v is None else fmt.format(v)
for r in rows:
    L.append(f"| {r['option']} | {r['od_mm']:.0f} | {f(r['touch_B'])} / {f(r['touch_A'])} C | {f(r['touch_B_worst'] if r['touch_B_worst'] is not None else r.get('touch_A_worst'))} C | {f(r['loss_B'])} / {f(r['loss_A'])} W | {f(r['ratio_low'], '{:.2f}')} |")
open(os.path.join(HERE, 'results', 'body_options.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
