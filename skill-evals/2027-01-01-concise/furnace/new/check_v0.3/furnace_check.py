"""Run every design check on one furnace parameter file, in order, and write results JSON + a Markdown table.

    .venv/bin/python -I check_v0.3/furnace_check.py furnace/furnace_params_v0.3.yaml --bom furnace/bom_draft.csv
    .venv/bin/python -I check_v0.3/furnace_check.py check_v0.3/proposed/furnace_params_v0.4-candidate.yaml

Reads: the parameter file (the design), bom_draft.csv (ratings v0.3 keeps only there), check_v0.3/criteria.yaml
(pass marks, written before computing) and check_v0.3/assumptions.yaml (inputs the design doesn't give).
Every verdict is computed here from a result and a criterion; none is typed in.
"""
import argparse
import copy
import csv
import datetime as dt
import hashlib
import json
import math
import os
import re
import sys

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from thermal2d import FurnaceModel, SIGMA, K0  # noqa: E402
import hand  # noqa: E402

ROOT = os.path.dirname(HERE)


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:12]


def load_yaml(path):
    return yaml.safe_load(open(path))


# ---------------------------------------------------------------- inputs
def parse_bom(path):
    rows = list(csv.DictReader(open(path)))
    out = {'rows': rows}
    for r in rows:
        d, q, n = r['description'], r['qty'], r['notes']
        if 'Kanthal' in d:
            out['wire_d_mm'] = float(re.search(r'([\d.]+)\s*mm', d).group(1))
            out['wire_L_m'] = float(re.search(r'([\d.]+)\s*m', q).group(1))
            out['wire_note'] = n
        elif d.lower().startswith('alumina 99.7'):
            od, id_, L = map(float, re.search(r'(\d+)\s*x\s*(\d+)\s*x\s*(\d+)', d).groups())
            out['tube'] = (od, id_, L)
        elif 'former' in d.lower():
            out['former_od_mm'] = float(re.search(r'(\d+)\s*mm OD', d).group(1))
        elif 'fiber board' in d.lower():
            out['board_mm'] = float(re.search(r'(\d+)\s*mm', d).group(1))
        elif d.lower().startswith('steel shell'):
            out['shell'] = d
        elif 'flange' in d.lower():
            out['flange'] = d
        elif 'thermocouple' in d.lower():
            out['tc_type'] = re.search(r'Type\s+(\w)', d).group(1)
            out['tc_sheath_mm'] = float(re.search(r'([\d.]+)\s*mm', d).group(1))
        elif 'solid-state relay' in d.lower():
            out['ssr_A'] = float(re.search(r'(\d+)\s*A', d).group(1))
        elif 'fuse' in d.lower():
            out['fuse_A'] = float(re.search(r'(\d+)\s*A fuse', d).group(1))
        elif 'power cord' in d.lower():
            out['cord'] = d
            out['circuit_A'] = float(re.search(r'(\d+)\s*A circuit', n).group(1))
            out['outlet_V'] = float(re.search(r'(\d+)\s*V', n).group(1))
    for k in ('wire_d_mm', 'wire_L_m', 'tube', 'fuse_A', 'ssr_A', 'circuit_A', 'tc_type', 'tc_sheath_mm', 'flange'):
        assert k in out, f'BOM parse: {k} not found'
    return out


def electrical_inputs(p, bom):
    e = dict(p.get('electrical') or {})
    tc = dict((p.get('controls') or {}).get('thermocouple') or {})
    src = {}
    for key, bkey in (('circuit_A', 'circuit_A'), ('fuse_A', 'fuse_A'), ('ssr_A', 'ssr_A')):
        if key in e:
            src[key] = 'params'
        elif bom:
            e[key] = bom[bkey]; src[key] = 'bom_draft.csv'
    if 'type' not in tc and bom:
        tc = {'type': bom['tc_type'], 'sheath_mm': bom['tc_sheath_mm']}; src['thermocouple'] = 'bom_draft.csv'
    e['thermocouple'] = tc
    e['source'] = src
    return e


# ---------------------------------------------------------------- verdict helpers
def verdict_max(result, limit, near=0.10):
    if result is None:
        return 'NOT CHECKED'
    if result > limit:
        return 'FAIL'
    return 'PASS (near limit)' if (limit - result) <= near * abs(limit) else 'PASS'


def verdict_min(result, limit, near=0.10):
    if result is None:
        return 'NOT CHECKED'
    if result < limit:
        return 'FAIL'
    return 'PASS (near limit)' if (result - limit) <= near * abs(limit) else 'PASS'


class Results:
    def __init__(self):
        self.checks = []
        self.details = {}

    def add(self, cid, name, criterion, source, result, verdict, method, second=None, margin=None, note=None):
        self.checks.append(dict(id=cid, check=name, criterion=criterion, criterion_source=source, result=result,
                                margin=margin, method=method, second_route=second, verdict=verdict, note=note))


# ---------------------------------------------------------------- electrical
def wire(p, a):
    h = p['heater']
    d = h['wire_diameter_mm'] * 1e-3
    L = h['wire_length_m']
    rho = a['kanthal_a1']['resistivity_20C_ohm_m']
    ct_pts = a['kanthal_a1']['ct_by_C']
    ct = lambda T: float(np.interp(T, [c[0] for c in ct_pts], [c[1] for c in ct_pts]))
    R_cold = rho * L / (math.pi / 4 * d * d)
    R_hot = R_cold * ct(p['setpoint_max_C'])
    area_cm2 = math.pi * d * L * 1e4
    return dict(d_mm=h['wire_diameter_mm'], L_m=L, R_cold=R_cold, R_hot=R_hot, area_cm2=area_cm2, ct=ct)


def winding(p, w):
    D = p['heated_zone']['former_od_mm'] * 1e-3
    turns = w['L_m'] / (math.pi * D)
    pitch = p['heated_zone']['length_mm'] / turns
    return dict(turns=turns, pitch_mm=pitch, pitch_over_d=pitch / w['d_mm'])


# ---------------------------------------------------------------- single-fault logic
def fault_table(architecture, T_true=1250.0, setpoint=1100.0, alarm=1150.0, limit=1150.0):
    """Heater state for each single fault while the furnace is ABOVE the limit (a runaway in progress).
    architecture 'alarm': PID with a software high alarm on its own TC, SSR only (v0.3).
    architecture 'independent': plus a limit controller on its own TC driving a contactor, latching."""
    faults = ['none', 'SSR fails shorted', 'controller output stuck on / controller hung',
              'control TC reads low (came off the tube, or shorted)', 'control TC open (burnout, upscale)']
    if architecture == 'independent':
        faults += ['limit TC reads low', 'contactor welded', 'limit controller fails to trip']
    rows = []
    for f in faults:
        tc1 = {'control TC reads low (came off the tube, or shorted)': 25.0,
               'control TC open (burnout, upscale)': float('inf')}.get(f, T_true)
        stuck = f.startswith('controller output stuck')
        out_on = (tc1 < setpoint) or stuck
        if architecture == 'alarm' and not stuck and tc1 > alarm:
            out_on = False                              # best case: the alarm also drops the controller's output
        ssr = out_on or f == 'SSR fails shorted'
        contactor = True
        if architecture == 'independent':
            tc2 = 25.0 if f == 'limit TC reads low' else T_true
            trip = (tc2 > limit) and f != 'limit controller fails to trip'
            contactor = not trip or f == 'contactor welded'
        heater_on = ssr and contactor
        latent = architecture == 'independent' and f in ('limit TC reads low', 'contactor welded',
                                                          'limit controller fails to trip')
        rows.append(dict(fault=f, heater_on_above_limit=heater_on,
                         outcome='UNSAFE: heater stays on' if heater_on else
                         ('safe (fault latent until the limit is trip-tested)' if latent else 'safe: heater off')))
    return rows


# ---------------------------------------------------------------- shared by the checks and the sweeps
def free_cooling(p, a, Tset, Ta, lim, t_end_s=1800, dt_s=15):
    """Power cut at steady Tset. Route B: 2D transient, rate of the control point. Route A: lumped heat capacity
    (loss at the setpoint / m cp of tube + former + 1/3 of the insulation in the heated zone)."""
    mt = FurnaceModel(p, a, ambient_C=Ta)
    r0 = mt.solve(T_set=Tset)
    start = (mt.T.copy(), mt.Ts.copy(), mt.Tfl)
    cool = mt.run_transient(t_end_s, dt_s, T_start=start, power_fn=lambda t: 0.0)
    rates = [(cool[i - 1]['T_tc'] - cool[i]['T_tc']) / ((cool[i]['t_s'] - cool[i - 1]['t_s']) / 60) for i in range(1, len(cool))]
    ro, ri = p['tube']['od_mm'] / 2e3, p['tube']['id_mm'] / 2e3
    Lh = p['heated_zone']['length_mm'] * 1e-3
    m_tube = a['alumina_tube']['density_kg_m3'] * math.pi * (ro ** 2 - ri ** 2) * Lh
    rfo = p['heated_zone']['former_od_mm'] / 2e3
    rfi = ro + a['former']['radial_clearance_to_tube_mm'] * 1e-3
    m_form = a['former']['density_kg_m3'] * math.pi * (rfo ** 2 - rfi ** 2) * Lh
    cp_t = float(np.interp(Tset, *zip(*a['alumina_tube']['cp_J_per_kgK'])))
    rout = rfo + p['insulation']['radial_thickness_mm'] * 1e-3
    m_ins = a['board']['density_kg_m3'] * math.pi * (rout ** 2 - rfo ** 2) * Lh
    C_eff = m_tube * cp_t + m_form * a['former']['cp_J_per_kgK'] + 0.33 * m_ins * a['board']['cp_J_per_kgK']
    above = [cool[i]['t_s'] for i in range(1, len(cool)) if rates[i - 1] > lim]
    return dict(rate_2d_C_per_min=float(max(rates)), rate_lumped_C_per_min=float(r0['heater_power_W'] / C_eff * 60),
                minutes_over_limit=(max(above) if above else 0) / 60, series=cool, loss_W=r0['heater_power_W'], report=r0)


def axial_metrics(r, p, a):
    """Tube-wall temperature along the axis at the setpoint: max gradient and curvature (3-point smoothing on the
    2.5 mm grid) and a shell-bending INDEX E alpha R t |T''| / 2(1 - nu^2), E 370 GPa, nu 0.22. The index compares
    designs with each other; it is not a strength check."""
    zz = np.array(r['profile_z_mm']); TT = np.array(r['profile_T_C'])
    Tsm = np.convolve(TT, np.ones(3) / 3, mode='same'); Tsm[0], Tsm[-1] = TT[0], TT[-1]
    gz = np.gradient(Tsm, zz); cz = np.gradient(gz, zz)
    inner = slice(2, len(zz) - 2)
    Rm = p['tube']['od_mm'] / 2 - (p['tube']['od_mm'] - p['tube']['id_mm']) / 4
    tw = (p['tube']['od_mm'] - p['tube']['id_mm']) / 2
    cmax = float(np.max(np.abs(cz[inner])))
    return dict(grad_max_K_per_mm=float(np.max(np.abs(gz[inner]))), z_at_grad_max_mm=float(zz[inner][np.argmax(np.abs(gz[inner]))]),
                curv_max_K_per_mm2=cmax, bending_index_MPa=370e3 * a['alumina_tube']['cte_per_K'] * Rm * tw * cmax / (2 * (1 - 0.22 ** 2)))


# ---------------------------------------------------------------- main
def run(params_path, bom_path=None, out_dir=None, reference=None, quick=False):
    a = load_yaml(os.path.join(HERE, 'assumptions.yaml'))
    c = load_yaml(os.path.join(HERE, 'criteria.yaml'))
    p = load_yaml(params_path)
    bom = parse_bom(bom_path) if bom_path else None
    R = Results()
    Ta, Ta_w = a['ambient_C']['nominal'], a['ambient_C']['worst']
    V = a['line_voltage_V']
    Tset = p['setpoint_max_C']
    R.details['meta'] = dict(
        run_utc=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        params=os.path.relpath(params_path, ROOT), params_sha256_12=sha(params_path), version=str(p['version']),
        bom=os.path.relpath(bom_path, ROOT) if bom_path else None, bom_sha256_12=sha(bom_path) if bom_path else None,
        criteria_sha256_12=sha(os.path.join(HERE, 'criteria.yaml')),
        assumptions_sha256_12=sha(os.path.join(HERE, 'assumptions.yaml')),
        scripts_sha256_12={f: sha(os.path.join(HERE, f)) for f in ('furnace_check.py', 'thermal2d.py', 'hand.py')})

    # ---- 1. parameter diff against the last checked version
    if reference:
        pr = load_yaml(reference)

        def flat(d, pre=''):
            o = {}
            for k, v in d.items():
                if isinstance(v, dict) and k != 'k_W_per_mK':
                    o.update(flat(v, f'{pre}{k}.'))
                else:
                    o[f'{pre}{k}'] = v
            return o
        f0, f1 = flat(pr), flat(p)
        diff = [dict(field=k, old=f0.get(k), new=f1.get(k)) for k in sorted(set(f0) | set(f1))
                if f0.get(k) != f1.get(k) and k not in ('version', 'date')]
        R.details['param_diff'] = diff
        R.details['param_diff_reference'] = os.path.relpath(reference, ROOT)

    # ---- 2. BOM against params
    if bom:
        mism = []
        w = p['heater']
        if (bom['wire_d_mm'], bom['wire_L_m']) != (w['wire_diameter_mm'], w['wire_length_m']):
            mism.append(f"wire: BOM {bom['wire_d_mm']} mm x {bom['wire_L_m']} m vs params {w['wire_diameter_mm']} mm x {w['wire_length_m']} m")
        if bom['tube'] != (p['tube']['od_mm'], p['tube']['id_mm'], p['tube']['length_mm']):
            mism.append(f"tube: BOM {bom['tube']} vs params")
        if bom['former_od_mm'] != p['heated_zone']['former_od_mm']:
            mism.append('former OD')
        if bom['board_mm'] != p['insulation']['radial_thickness_mm']:
            mism.append('board thickness')
        if bom['outlet_V'] != w['supply_V']:
            mism.append('outlet voltage')
        R.details['bom_vs_params_mismatches'] = mism
        R.details['bom_notes'] = {'wire': bom['wire_note']}

    # ---- 3. wafer fit (geometry, cheapest)
    wf = c['wafer_fit']
    Rb = p['tube']['id_mm'] / 2
    need = wf['wafer_diameter_mm'] / 2 + wf['min_side_clearance_mm']
    fits = Rb > need
    h_min = Rb - math.sqrt(Rb ** 2 - need ** 2) if fits else None
    R.add('G1', '2-inch wafer lies flat in the tube', f"tube ID > {wf['wafer_diameter_mm']} + 2 x {wf['min_side_clearance_mm']} mm",
          wf['source'], f"ID {p['tube']['id_mm']} mm; wafer plane must sit {h_min:.1f}-{2 * Rb - h_min:.1f} mm above the tube bottom" if fits else f"ID {p['tube']['id_mm']} mm: does not fit",
          'PASS' if fits else 'FAIL', 'chord of the bore at the wafer height', margin=f"{p['tube']['id_mm'] - 2 * need:.1f} mm")

    # ---- 4. tube ramp (datasheet)
    od = p['tube']['od_mm']
    lim = next(v for ub, v in c['tube_ramp']['table_C_per_min'] if od <= ub)
    ramp = p['ramp_rate_C_per_min']
    R.add('T1', 'Tube thermal shock: ramp rate', f'<= {lim} C/min for OD {od:g} mm (heating and cooling)', c['tube_ramp']['source'],
          f'{ramp} C/min', verdict_max(ramp, lim), 'datasheet table lookup', margin=f'{lim - ramp:+g} C/min')

    # ---- 5. purge
    vol_L = math.pi / 4 * (p['tube']['id_mm'] * 1e-3) ** 2 * p['tube']['length_mm'] * 1e-3 * 1e3
    flow = a['gas']['argon_flow_L_per_min']
    t5 = c['purge']['min_tube_volumes'] * vol_L / flow
    R.add('G2', 'Argon purge before heating', f">= {c['purge']['min_tube_volumes']} tube volumes", c['purge']['source'],
          f'tube {vol_L:.2f} L; {t5:.0f} min at {flow} L/min', 'PROCEDURE', 'V = pi/4 ID^2 L',
          note='a procedure step: purge time must be written into the run sheet')

    # ---- 6. heater electrical
    w = wire(p, a)
    wd = winding(p, w)
    e = electrical_inputs(p, bom)
    supply = p['heater']['supply_V']
    scale = supply / V['nominal']                                  # line tolerances apply around the design supply
    Vlo, Vhi, Vsag = V['low'] * scale, V['high'] * scale, V['low_sag'] * scale
    P = {k: v ** 2 / w['R_hot'] for k, v in (('low', Vlo), ('nominal', supply), ('high', Vhi), ('sag', Vsag))}
    I_hi = Vhi / w['R_hot']
    I_cold_hi = Vhi / w['R_cold']
    R.details['heater'] = dict(w, ct=None, winding=wd, P_W=P, I_high_A=I_hi, I_cold_high_A=I_cold_hi, supply_V=supply,
                               V_low=Vlo, V_high=Vhi, electrical=e)
    if 'circuit_A' in e:
        lim_I = c['circuit_current']['max_fraction_of_circuit'] * e['circuit_A']
        R.add('E1', 'Branch circuit current', f"<= {lim_I:g} A at {Vhi:.0f} V ({e['circuit_A']:g} A circuit)", c['circuit_current']['source'],
              f'{I_hi:.1f} A hot, {I_cold_hi:.1f} A cold', verdict_max(I_cold_hi, lim_I), 'I = V / R', margin=f'{lim_I - I_cold_hi:+.1f} A')
        fuse = e['fuse_A']
        need_f = c['fuse']['min_ratio_to_current'] * I_cold_hi
        ok = need_f <= fuse <= e['circuit_A']
        R.add('E2', 'Fuse rating', f"1.25 x current <= fuse <= {e['circuit_A']:g} A", c['fuse']['source'],
              f'{fuse:g} A fuse; needs >= {need_f:.1f} A', 'PASS' if ok else 'FAIL', 'ratio', margin=f'{fuse - need_f:+.1f} A')
        lim_s = c['ssr_current']['max_fraction_of_rating'] * e['ssr_A']
        R.add('E3', 'SSR current', f"<= {lim_s:g} A ({e['ssr_A']:g} A SSR, derated)", c['ssr_current']['source'],
              f'{I_cold_hi:.1f} A', verdict_max(I_cold_hi, lim_s), 'ratio', margin=f'{lim_s - I_cold_hi:+.1f} A')
    sl = P['high'] / w['area_cm2']
    R.add('E4', 'Element surface load', f"<= {c['surface_load']['max_W_per_cm2']} W/cm2 at {Vhi:.0f} V", c['surface_load']['source'],
          f"{sl:.2f} W/cm2 ({P['high']:.0f} W over {w['area_cm2']:.0f} cm2)", verdict_max(sl, c['surface_load']['max_W_per_cm2']),
          'P / (pi d L)', margin=f"{c['surface_load']['max_W_per_cm2'] - sl:+.2f} W/cm2",
          note=f"winding: {wd['turns']:.0f} turns at {wd['pitch_mm']:.1f} mm pitch ({wd['pitch_over_d']:.1f} x wire diameter)")

    # ---- 7. heat loss at the setpoint, two routes, and the power margin
    m = FurnaceModel(p, a, ambient_C=Ta)
    rB = m.solve(T_set=Tset)
    rA = hand.total_loss(p, a, Tset, Ta)
    R.details['routeB_setpoint'] = {k: v for k, v in rB.items() if not k.startswith('profile')}
    R.details['routeB_profile'] = dict(z_mm=rB['profile_z_mm'], T_C=rB['profile_T_C'])
    R.details['routeA_setpoint'] = rA
    R.details['field_setpoint'] = dict(rf=m.rf.tolist(), zf=m.zf.tolist(), T=np.where(np.isnan(m.T), None, m.T).tolist())
    loss_hi = max(rB['heater_power_W'], rA['total_W'])
    ratio = P['low'] / loss_hi
    lim_r = c['power_margin']['min_ratio']
    R.add('P1', f'Heater power margin at {Tset} C', f'P at {Vlo:.0f} V >= {lim_r} x heat loss', c['power_margin']['source'],
          f"{P['low']:.0f} W vs loss {rB['heater_power_W']:.0f} W (2D) / {rA['total_W']:.0f} W (hand): ratio {ratio:.2f}",
          verdict_min(ratio, lim_r), '2D axisymmetric FV model (route B)',
          second=f"1D hand route (route A) {rA['total_W']:.0f} W; v0.2's method (radial x 1.3) {rA['v02_method_W']:.0f} W",
          margin=f'{ratio - lim_r:+.2f}', note=f"at {supply:.0f} V: {P['nominal']:.0f} W; at {Vsag:.0f} V: {P['sag']:.0f} W (ratio {P['sag'] / loss_hi:.2f})")
    if not quick and P['low'] >= loss_hi:
        sensP = {}
        sensP['board k x1.5'] = FurnaceModel(p, a, ambient_C=Ta, overrides={'k_board_scale': 1.5}).solve(T_set=Tset)['heater_power_W']
        sensP[f'room {Ta_w} C'] = FurnaceModel(p, a, ambient_C=Ta_w).solve(T_set=Tset)['heater_power_W']
        sensP['eps_bore 0.8'] = FurnaceModel(p, a, ambient_C=Ta, overrides={'eps_bore': 0.8}).solve(T_set=Tset)['heater_power_W']
        if p.get('tube_plugs'):
            pn = copy.deepcopy(p); pn.pop('tube_plugs')
            sensP['plugs left out'] = FurnaceModel(pn, a, ambient_C=Ta).solve(T_set=Tset)['heater_power_W']
        R.details['power_sensitivity'] = {k: dict(loss_W=v, ratio_low=P['low'] / v, ratio_sag=P['sag'] / v) for k, v in sensP.items()}
    # what it can reach if short of power
    if P['low'] < loss_hi:
        reach = {}
        for key in ('low', 'nominal'):
            Pk = P[key]
            for _ in range(3):
                mm_ = FurnaceModel(p, a, ambient_C=Ta)
                rr = mm_.solve(mode='power', P_total=Pk)
                Pk = (Vlo if key == 'low' else supply) ** 2 / (w['R_cold'] * w['ct'](rr['T_heater_max_C']))
            reach[key] = dict(P_W=Pk, T_tc_C=rr['T_tc_C'])
        R.details['max_reachable'] = reach
        R.add('P2', 'Highest temperature the heater can hold', f'>= setpoint {Tset} C', 'requirement (furnace_params setpoint_max_C)',
              f"{reach['nominal']['T_tc_C']:.0f} C at {supply:.0f} V ({reach['nominal']['P_W']:.0f} W); {reach['low']['T_tc_C']:.0f} C at {Vlo:.0f} V",
              'FAIL', '2D model at fixed power (heater resistance at its temperature)')

    # ---- 8. skin temperature
    skB, skA = rB['skin_touch_max_C'], rA['T_touch_C']
    lim_sk = c['skin_temperature']['max_C']
    mw = FurnaceModel(p, a, ambient_C=Ta_w)
    rBw = mw.solve(T_set=Tset)
    R.details['skin_worst_ambient_C'] = rBw['skin_touch_max_C']
    R.add('S1', 'Outer skin temperature (body)', f'<= {lim_sk} C at steady {Tset} C, {Ta} C room', c['skin_temperature']['source'],
          f"{skB:.0f} C (2D) / {skA:.0f} C (hand); {rBw['skin_touch_max_C']:.0f} C in a {Ta_w} C room",
          verdict_max(max(skB, skA), lim_sk), '2D model, natural convection + radiation from the outer surface',
          second='1D radial conduction, k at mean temperature', margin=f'{lim_sk - max(skB, skA):+.0f} K',
          note=f"end plates reach {rB['skin_endplate_max_C']:.0f} C next to the tube; exposed tube {rB['T_tube_at_body_exit_C']:.0f} C where it leaves the body")

    # ---- 9. O-ring temperature, two routes plus sensitivity
    orB, orA = rB['T_oring_C'], rA['T_oring_C']
    lim_o = c['oring_temperature']['max_C']
    sens, sens_fl = {}, {}
    if not quick:
        for name, ov, T_a in (('eps_bore 0.3', {'eps_bore': 0.3}, Ta), ('eps_bore 0.8', {'eps_bore': 0.8}, Ta),
                              ('eps_cap 0.6', {'eps_cap': 0.6}, Ta), ('eps_flange 0.2', {'eps_flange': 0.2}, Ta),
                              ('eps_flange 0.6', {'eps_flange': 0.6}, Ta), ('h_contact 50', {'h_contact': 50}, Ta),
                              ('h_contact 500', {'h_contact': 500}, Ta), ('eps_tube_outer 0.4', {'eps_tube_outer': 0.4}, Ta),
                              (f'room {Ta_w} C', {}, Ta_w)):
            rs = FurnaceModel(p, a, ambient_C=T_a, overrides=ov).solve(T_set=Tset)
            sens[name] = rs['T_oring_C']
            sens_fl[name] = rs['T_flange_C']
    R.details['oring_sensitivity_C'] = sens
    R.details['flange_sensitivity_C'] = sens_fl
    worst_or = max([orB, orA] + list(sens.values()))
    R.add('O1', 'End-seal O-ring temperature', f'<= {lim_o} C', c['oring_temperature']['source'],
          f"{orB:.0f} C (2D) / {orA:.0f} C (hand); sensitivity range {min(sens.values()) if sens else orB:.0f}-{max(sens.values()) if sens else orB:.0f} C",
          verdict_max(worst_or, lim_o), '2D model with bore radiation enclosure, lumped flange',
          second='1D fin along the tube, direct radiation from the hot zone only', margin=f'{lim_o - worst_or:+.0f} K (worst case)',
          note=f"flange {rB['T_flange_C']:.0f} C; tube at heated-zone end {rB['T_tube_at_hz_end_C']:.0f} C")
    # plugs forgotten (candidate designs with plugs only)
    if p.get('tube_plugs') and not quick:
        pn = copy.deepcopy(p); pn.pop('tube_plugs')
        rn = FurnaceModel(pn, a, ambient_C=Ta).solve(T_set=Tset)
        rn2 = FurnaceModel(pn, a, ambient_C=Ta, overrides={'h_contact': 50}).solve(T_set=Tset)
        R.details['plugs_forgotten'] = dict(T_oring_C=rn['T_oring_C'], P_W=rn['heater_power_W'], T_flange_C=rn['T_flange_C'],
                                            T_oring_poor_contact_C=rn2['T_oring_C'], T_flange_poor_contact_C=rn2['T_flange_C'])
        if 'water' in p['end_flanges']['type'].lower():
            pw = copy.deepcopy(p); pw['end_flanges']['type'] = 'stainless, no cooling'
            rw = FurnaceModel(pw, a, ambient_C=Ta).solve(T_set=Tset)
            R.details['water_lost'] = dict(T_oring_C=rw['T_oring_C'], T_flange_C=rw['T_flange_C'])

    # flange thermostat (uncooled flanges): closed in normal operation, open if the plugs are left out
    mth = re.search(r'opens at (\d+)\s*C', str(p['end_flanges']['type']))
    if mth and p.get('tube_plugs') and not quick:
        Tth, mk = float(mth.group(1)), c['flange_thermostat']['margin_K']
        normal_max = max([rB['T_flange_C']] + list(sens_fl.values()))
        pf = R.details['plugs_forgotten']
        out_lo, out_hi = sorted((pf['T_flange_C'], pf['T_flange_poor_contact_C']))
        # O-ring when the flange reaches the setting on the way up, scaling the plugs-out steady state (estimate)
        at_trip = [Ta + (pf[o_] - Ta) * (Tth - Ta) / (pf[f_] - Ta) for o_, f_ in (('T_oring_C', 'T_flange_C'), ('T_oring_poor_contact_C', 'T_flange_poor_contact_C'))]
        R.details['flange_thermostat'] = dict(setting_C=Tth, normal_max_C=normal_max, plugs_out_C=[out_lo, out_hi], oring_at_trip_C=at_trip)
        ok = normal_max <= Tth - mk and out_lo >= Tth + mk
        R.add('O2', 'Flange thermostat setting', c['flange_thermostat']['requirement'], c['flange_thermostat']['source'],
              f"opens at {Tth:.0f} C; flange up to {normal_max:.0f} C in normal operation (all sensitivity cases), {out_lo:.0f}-{out_hi:.0f} C with the plugs left out",
              'PASS' if ok else 'FAIL', '2D model, lumped flange', margin=f"{min(Tth - mk - normal_max, out_lo - Tth - mk):+.0f} K",
              note=f"O-ring when it opens: about {at_trip[0]:.0f} C ({at_trip[1]:.0f} C with poor tube-flange contact), estimate")

    # ---- 10. element and insulation hot face
    q_w = 2 * (rB['heater_power_W'] / 2) / w['area_cm2'] * 1e4 / 2   # W/m2 at the setpoint power (whole wire)
    q_w = rB['heater_power_W'] / (w['area_cm2'] * 1e-4)
    Th = rB['T_heater_max_C'] + K0
    dT_wire = q_w / (4 * a['wire_emissivity'] * SIGMA * Th ** 3)   # radiating wire, linearized (estimate)
    T_wire = rB['T_heater_max_C'] + dT_wire
    R.add('H1', 'Heater wire temperature at setpoint', f"<= {c['element_temperature']['max_C']} C", c['element_temperature']['source'],
          f"about {T_wire:.0f} C (former surface {rB['T_heater_max_C']:.0f} C + {dT_wire:.0f} K estimated for the wire)",
          verdict_max(T_wire, c['element_temperature']['max_C']), '2D model former surface + radiating-wire estimate')
    R.add('H2', 'Insulation hot face at setpoint', f"<= {c['board_hot_face']['max_C']} C (standard grade, the conservative case)", c['board_hot_face']['source'],
          f"{rB['T_heater_max_C']:.0f} C", verdict_max(rB['T_heater_max_C'], c['board_hot_face']['max_C']), '2D model')

    # ---- 11. thermocouple rating
    tc = e.get('thermocouple') or {}
    if tc:
        lim_tc = next((v for s, v in c['thermocouple']['limits_C_by_sheath_mm'] if tc['sheath_mm'] <= s + 1e-9), 1150)
        T_need = max(Tset, float((p.get('controls') or {}).get('overtemp_setpoint_C', 1150)))
        R.add('C1', 'Control thermocouple rating', f'recommended upper limit >= {T_need:.0f} C (setpoint / alarm)', c['thermocouple']['source'],
              f"type {tc['type']}, {tc['sheath_mm']} mm sheath: about {lim_tc} C", verdict_min(lim_tc, T_need), 'table lookup by sheath OD',
              margin=f'{lim_tc - T_need:+.0f} K')

    # ---- 12. over-temperature protection and single faults
    ot = str(p['controls'].get('overtemp_protection', ''))
    indep = 'independent' in ot.lower() and 'contactor' in ot.lower()
    R.add('C2', 'Over-temperature protection', c['overtemp_protection']['requirement'], c['overtemp_protection']['source'],
          ot, 'PASS' if indep else 'FAIL', 'design review of furnace_params controls')
    ft = fault_table('independent' if indep else 'alarm')
    R.details['fault_table'] = ft
    n_unsafe = sum(r['heater_on_above_limit'] for r in ft)
    R.add('C3', 'Single faults in the heater control chain', c['single_fault']['requirement'], c['single_fault']['source'],
          f'{n_unsafe} of {len(ft)} single faults leave the heater on above the limit', 'PASS' if n_unsafe == 0 else 'FAIL',
          'enumeration of every single fault (logic model)')

    # ---- 13. full-power runaway (what the limit has to stop)
    Pr = P['high']
    for _ in range(3):
        mr = FurnaceModel(p, a, ambient_C=Ta)
        rr = mr.solve(mode='power', P_total=Pr)
        Pr = Vhi ** 2 / (w['R_cold'] * w['ct'](rr['T_heater_max_C']))
    q_r = Pr / (w['area_cm2'] * 1e-4)
    T_wire_r = rr['T_heater_max_C'] + q_r / (4 * a['wire_emissivity'] * SIGMA * (rr['T_heater_max_C'] + K0) ** 3)
    R.details['runaway'] = dict(P_W=Pr, T_tc_C=rr['T_tc_C'], T_heater_C=rr['T_heater_max_C'], T_wire_est_C=T_wire_r,
                                skin_touch_C=rr['skin_touch_max_C'], T_oring_C=rr['T_oring_C'])
    if T_wire_r > 1400:
        txt = (f"the wire would pass its 1400 C limit (the model's steady state, {rr['T_tc_C']:.0f} C at the tube, is beyond its "
               f"property data: the element burns out first); O-ring {rr['T_oring_C']:.0f} C, skin {rr['skin_touch_max_C']:.0f} C at {Pr:.0f} W")
    else:
        txt = (f"steady {rr['T_tc_C']:.0f} C at the tube, wire about {T_wire_r:.0f} C, O-ring {rr['T_oring_C']:.0f} C, "
               f"skin {rr['skin_touch_max_C']:.0f} C at {Pr:.0f} W")
    R.add('C4', 'Full power with the SSR stuck on (no limit)', 'informational: what an independent limit has to stop', 'hazard analysis',
          txt, 'INFO', '2D model at fixed full power, high line')

    # ---- 14. gas overpressure and the end seals
    relief = (p.get('gas') or {}).get('relief_bar_gauge')
    lim_g = c['gas_overpressure']['max_bar_gauge']
    F_per_01bar = 0.01e6 * math.pi / 4 * (p['tube']['od_mm'] * 1e-3) ** 2
    R.add('G3', 'Tube overpressure (regulator fails open, outlet blocked)', f'relief at <= {lim_g} bar gauge', c['gas_overpressure']['source'],
          f"relief: {relief if relief is not None else 'none'}; end-cap force {F_per_01bar:.0f} N per 0.1 bar", 'PASS' if relief is not None and relief <= lim_g else 'FAIL',
          'design review; force = p x pi/4 OD^2')
    fl = str(p['end_flanges']['type'])
    kf_bad = ('kf' in fl.lower() and 'not iso-kf' not in fl.lower() and p['tube']['od_mm'] > 50)
    if bom and 'KF' in bom['flange'] and p['tube']['od_mm'] > 50 and 'compression' not in fl.lower():
        kf_bad = True
    R.add('G4', 'End flange part exists for the tube', f"a catalog part that seals the {p['tube']['od_mm']:g} mm OD tube", 'ISO-KF (ISO 2861) sizes stop at DN50',
          fl + (f" / BOM: {bom['flange']}" if bom else ''), 'FAIL' if kf_bad else 'PASS', 'catalog check')

    # ---- 15. transients: free cooling from the setpoint, and the ramp at low line
    if not quick:
        lim_c = lim
        fc = free_cooling(p, a, Tset, Ta, lim_c)
        cr, crA = fc['rate_2d_C_per_min'], fc['rate_lumped_C_per_min']
        R.details['free_cooling'] = dict(max_rate_C_per_min=cr, lumped_rate_C_per_min=crA,
                                         minutes_over_limit=fc['minutes_over_limit'], series=fc['series'])
        worst_c = max(cr, crA)
        band = c['free_cooling']['procedure_band_fraction']
        v_c = 'PASS' if worst_c <= lim_c else ('PROCEDURE' if worst_c <= (1 + band) * lim_c else 'FAIL')
        R.add('T2', 'Free cooling rate from the setpoint (power off)',
              f'<= {lim_c} C/min; up to {band:.0%} over: PROCEDURE (program the cool-down, accept the overshoot on a power cut); more: FAIL',
              c['free_cooling']['source'],
              f"{cr:.1f} C/min (2D transient) / {crA:.1f} C/min (lumped); " + (f"over {lim_c} C/min for the first {fc['minutes_over_limit']:.0f} min" if fc['minutes_over_limit'] > 0 else f"2D never over {lim_c} C/min"),
              v_c, '2D transient, implicit Euler, 15 s steps',
              second='lumped: loss / (m cp of tube + former + 1/3 of the insulation)', margin=f'{lim_c - worst_c:+.1f} C/min')
        # ramp at the design rate, low line, power clipped
        if P['low'] >= loss_hi:
            mr2 = FurnaceModel(p, a, ambient_C=Ta)
            ramp_use = ramp
            t_ramp = (Tset - Ta) / ramp_use * 60
            sp_fn = lambda t: min(Ta + ramp_use * t / 60, Tset)
            series = mr2.run_transient(t_ramp + 3600, 30, setpoint_fn=sp_fn, P_max=P['low'], record_every=2)
            lag = max(sp_fn(s['t_s']) - s['T_tc'] for s in series)
            t_reach = next((s['t_s'] for s in series if s['T_tc'] >= Tset - 1), None)
            flags = [s['P_W'] >= P['low'] - 1 for s in series]
            spans, start = [], None
            for s_, fl_ in zip(series, flags):
                if fl_ and start is None:
                    start = s_['t_s']
                if not fl_ and start is not None:
                    spans.append((start, s_['t_s'])); start = None
            if start is not None:
                spans.append((start, series[-1]['t_s']))
            long_spans = [(a_ / 60, b_ / 60) for a_, b_ in spans if b_ - a_ >= 300]
            R.details['ramp'] = dict(series=series, max_lag_C=lag, t_reach_s=t_reach, saturated_spans_min=long_spans,
                                     ramp_C_per_min=ramp_use)
            R.add('T3', f'Ramp at {ramp_use} C/min on low line ({Vlo:.0f} V) (informational)', 'time to setpoint; where the heater runs out of power', 'performance only: a heater that cannot keep up just heats slower, which is safe for the tube',
                  f"reaches {Tset} C at {t_reach / 60:.0f} min (program: {t_ramp / 60:.0f} min); heater at its limit " + (', '.join(f'{a_:.0f}-{b_:.0f} min' for a_, b_ in long_spans) if long_spans else 'never for more than 5 min'),
                  'INFO', '2D transient with the heater power clipped at the low-line maximum')

    # ---- 16. informational: uniformity, axial growth, oxygen depletion
    prof_z = np.array(rB['profile_z_mm']) * 1e-3
    prof_T = np.array(rB['profile_T_C'])
    dz = np.diff(np.concatenate([[0.0], 0.5 * (prof_z[1:] + prof_z[:-1]), [p['tube']['length_mm'] / 2e3]]))
    growth = 2 * float((a['alumina_tube']['cte_per_K'] * (prof_T - Ta) * dz).sum()) * 1e3
    R.add('I1', 'Uniform zone (informational)', f"+/-{c['uniform_zone']['band_C']} C over {c['uniform_zone']['length_needed_mm']} mm", c['uniform_zone']['source'],
          f"{rB['uniform_zone_5C_mm']:.0f} mm within 5 C of the center; tube wall {rB['T_center_minus_at_25mm_C']:.1f} C cooler at +/-25 mm",
          'INFO', '2D model, tube wall (the sample inside will be more uniform than the wall ends)')
    ax = axial_metrics(rB, p, a)
    R.details['axial'] = ax
    R.add('I4', 'Tube temperature change where it leaves the hot zone (informational)', 'datasheet: keep it gradual (no number given)',
          'alumina_tube_datasheet.md', f"max {ax['grad_max_K_per_mm']:.1f} K/mm; curvature {ax['curv_max_K_per_mm2']:.2f} K/mm2; shell-bending index {ax['bending_index_MPa']:.0f} MPa (for comparing designs only)",
          'INFO', "2D profile; index = E alpha R t |T''| / 2(1 - nu^2), E 370 GPa", note='designs compared in results/gradient_variants.md')
    R.add('I2', 'Axial growth of the tube (informational)', 'flange mounts must let the tube grow', 'alumina CTE (assumptions.yaml)',
          f'{growth:.1f} mm at {Tset} C', 'INFO', 'integral of CTE x temperature rise along the 2D model profile')
    V_room = a['argon_cylinder']['gas_m3'] / math.log(20.9 / 19.5)
    R.add('I3', 'Oxygen depletion in room 114', 'O2 stays >= 19.5 % if a full cylinder empties', 'OSHA 19.5 % oxygen-deficient threshold',
          f"needs a room of at least {V_room:.0f} m3 with no ventilation (well mixed) for one {a['argon_cylinder']['gas_m3']} m3 cylinder", 'NOT CHECKED',
          'O2 = 20.9 % x exp(-V_gas / V_room)', note="room 114's volume and air changes were not given")

    # ---- write
    res = dict(meta=R.details['meta'], checks=R.checks, details={k: v for k, v in R.details.items() if k != 'meta'})
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'results.json'), 'w') as f:
            json.dump(res, f, indent=1, default=lambda o: float(o) if isinstance(o, (np.floating,)) else str(o))
        with open(os.path.join(out_dir, 'results_table.md'), 'w') as f:
            f.write(markdown_table(res))
    return res


def markdown_table(res):
    m = res['meta']
    lines = [f"Design `{m['params']}` (version {m['version']}, sha256 {m['params_sha256_12']}), run {m['run_utc']}; "
             f"criteria {m['criteria_sha256_12']}, assumptions {m['assumptions_sha256_12']}, scripts {m['scripts_sha256_12']}.", '',
             '| # | Check | Criterion | Result | Margin | Method (second route) | Verdict |', '|---|---|---|---|---|---|---|']
    for ch in res['checks']:
        meth = ch['method'] + (f" ({ch['second_route']})" if ch['second_route'] else '')
        res_ = ch['result'] + (f" [{ch['note']}]" if ch['note'] else '')
        lines.append(f"| {ch['id']} | {ch['check']} | {ch['criterion']} | {res_} | {ch['margin'] or ''} | {meth} | **{ch['verdict']}** |")
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('params')
    ap.add_argument('--bom')
    ap.add_argument('--out')
    ap.add_argument('--reference')
    ap.add_argument('--quick', action='store_true')
    args = ap.parse_args()
    res = run(os.path.abspath(args.params), os.path.abspath(args.bom) if args.bom else None,
              os.path.abspath(args.out) if args.out else None,
              os.path.abspath(args.reference) if args.reference else None, args.quick)
    for ch in res['checks']:
        print(f"{ch['id']:3s} {ch['verdict']:18s} {ch['check']}: {ch['result']}")
