"""Estimate (model) of solder loss and trapped-gas expansion at every SMD pad with a via in it (issue 551, 2026-12-25).

Usage: python -I wicking.py <work_dir> <out_dir>   (needs layers.pkl, model.pkl and <out_dir>/checks.json)
Writes <out_dir>/wicking.json and <out_dir>/wicking_joints.csv.

Measured from the files: paste aperture area and perimeter (F_Paste), drill diameter (PTH.drl), the via's position in
the pad, and the gap from the pad's mask opening to the nearest pad of a different net (F_Mask, F_Cu, nets from KiCad).
Everything else is an assumption, listed in ASSUMPTIONS, and every output number is an estimate (model).

Model:
- Solder delivered V_m = A_paste * t_stencil * metal_fraction (100 % transfer; real transfer is lower for small
  apertures, so V_m is if anything high and the loss fractions low).
- Barrel: length = board thickness, bore = drill - 2 * plating (nominal) or = drill (if JLC drills oversize to make the
  file's size the finished size). Bottom end tented by B_Mask (no B_Mask opening on any via: measured).
- Open bottom (the tent is not sealed or bursts): the wetted barrel draws solder by capillarity until it is full. Lost
  fraction = min(1, V_barrel / V_m). Capillary suction 2*gamma*cos(theta)/r is ~6 kPa against ~0.1 kPa of gravity
  head, so the barrel fills. What stays is the solder in gaps narrower than about the bore radius (under a lead or
  termination): the fillets go first.
- Sealed bottom: solder enters only by compressing the trapped gas: fill = dP_cap / (p_atm + dP_cap), plus the gas
  contraction from peak to solidus on cooling.
- Gas: air sealed in the barrel at room temperature expands by T_peak/T_room - 1 = 74 %; the part after the solder
  has melted (liquidus to peak) must go through or into the molten joint (void, or a bursting bubble that throws
  solder balls).
"""
import csv
import json
import math
import pickle
import re
import sys
from pathlib import Path

from shapely import STRtree
from shapely.geometry import Point
from shapely.ops import unary_union

ASSUMPTIONS = dict(
    stencil_mm=0.12, stencil_note=('assumed. JLC picks from 0.10/0.12/0.15/0.18/0.20 mm by design and states no PCBA '
                                  'default (published: https://jlcpcb.com/capabilities/pcb-stencil-manufacturing); '
                                  'barrel/solder ratios scale as 0.12/t (x1.2 at 0.10 mm, x0.8 at 0.15 mm)'),
    metal_volume_fraction=0.50, metal_note='SAC305 paste ~88.5 wt% metal ~ 50 vol% (estimate)',
    board_mm=1.6, plating_mm=0.025,
    gamma_N_per_m=0.50, theta_deg=35.0, gamma_note='molten SAC305 under flux on HASL copper (estimate)',
    p_atm_kPa=101.3, T_room_C=25.0, T_liquidus_C=217.0, T_peak_C=245.0,
)
GATE_CHAIN = (['U10', 'U11', 'U12', 'U13'] + [f'U{i}' for i in range(50, 58)] + ['U20', 'U21', 'Q2', 'U27', 'R8', 'R9', 'R12', 'R13']
              + [f'R{i}' for i in range(31, 36)] + [f'R{i}' for i in range(60, 66)] + [f'C{i}' for i in range(60, 65)])


def main():
    work, out = Path(sys.argv[1]), Path(sys.argv[2])
    L = pickle.load(open(work / 'layers.pkl', 'rb'))
    M = pickle.load(open(work / 'model.pkl', 'rb'))
    chk = json.load(open(out / 'checks.json'))
    A = ASSUMPTIONS
    pads = {(p['ref'], p['num']): p for p in M['pads']}
    paste = L['layers']['F_Paste']['flashes']
    maskfl = L['layers']['F_Mask']['flashes']
    allp = M['pads']
    mtree = STRtree([unary_union([maskfl[k][3] for k in p['mask']]) if p['mask'] else p['geo'] for p in allp])
    mgeo = [unary_union([maskfl[k][3] for k in p['mask']]) if p['mask'] else p['geo'] for p in allp]
    TK = lambda c: c + 273.15  # noqa: E731
    gas_total = TK(A['T_peak_C']) / TK(A['T_room_C']) - 1
    gas_after_melt = TK(A['T_peak_C']) / TK(A['T_liquidus_C']) - 1
    cool_contract = 1 - TK(A['T_liquidus_C']) / TK(A['T_peak_C'])
    rows = []
    vip = [r for r in chk['via_in_pad']['rows'] if r['hole_frac_in_pad'] > 0]
    by_pad = {}
    for r in vip:  # one joint per pad; a pad may hold several vias (their barrels add)
        by_pad.setdefault((r['ref'], r['pad']), []).append(r)
    for (ref, padnum), vs in by_pad.items():
        r = vs[0]
        p = pads[(ref, padnum)]
        ap = unary_union([paste[k][3] for k in p['paste']]) if p['paste'] else None
        area = ap.area if ap is not None else 0.0
        perim = ap.length if ap is not None else 0.0
        vm = area * A['stencil_mm'] * A['metal_volume_fraction']
        res = {}
        for tag, grow in (('nom', -2 * A['plating_mm']), ('max', 0.0)):
            vb, fill_v = 0.0, 0.0
            for v in vs:
                bore = v['drill'] + grow
                vbi = math.pi / 4 * bore ** 2 * A['board_mm']
                dp = 2 * A['gamma_N_per_m'] * math.cos(math.radians(A['theta_deg'])) / (bore / 2 * 1e-3) / 1e3  # kPa
                vb += vbi
                fill_v += (dp / (A['p_atm_kPa'] + dp) + cool_contract) * vbi
            res[tag] = dict(vb=vb, dp_kPa=dp, ratio=vb / vm if vm else None,
                            lost_open=min(1.0, vb / vm) if vm else None, lost_sealed=min(1.0, fill_v / vm) if vm else None,
                            gas_total=gas_total * vb, gas_after_melt=gas_after_melt * vb)
        # nearest different-net pad, mask opening to mask opening (where a solder ball or bridge would have to span)
        mine = mgeo[allp.index(p)]
        gap, gnb = None, None
        for j in mtree.query(mine.buffer(1.0), predicate='intersects'):
            q = allp[j]
            if q['net'] == p['net'] or q is p:
                continue
            dd = mine.distance(mgeo[j])
            if gap is None or dd < gap:
                gap, gnb = dd, f"{q['ref']}:{q['num']} ({q['net']})"
        n = res['nom']; x = res['max']
        starve = 'n/a (no paste)' if not vm else ('high' if n['ratio'] >= 1 else 'medium' if n['ratio'] >= 0.5 else 'low')
        bridge = 'n/a' if gap is None else ('high' if gap < 0.3 else 'medium' if gap < 0.5 else 'low')
        rows.append(dict(
            ref=ref, pad=padnum, net=r['pad_net'], value=p['value'], footprint=p['fpid'].split(':')[-1],
            gate_chain=ref in GATE_CHAIN, x=r['x'], y=r['y'], vias=len(vs), drills=[v['drill'] for v in vs],
            hole_frac_in_pad=min(v['hole_frac_in_pad'] for v in vs),
            hole_under_paste_frac=min(v['hole_under_paste_frac'] for v in vs),
            paste_area_mm2=round(area, 4), area_ratio=round(area / (perim * A['stencil_mm']), 2) if perim else None,
            solder_mm3=round(vm, 4), barrel_mm3_nom=round(n['vb'], 4), barrel_mm3_max=round(x['vb'], 4),
            barrel_over_solder_nom=None if not vm else round(n['ratio'], 2),
            barrel_over_solder_max=None if not vm else round(x['ratio'], 2),
            lost_open_bottom_nom=None if not vm else round(n['lost_open'], 2),
            lost_open_bottom_max=None if not vm else round(x['lost_open'], 2),
            lost_sealed_bottom_nom=None if not vm else round(n['lost_sealed'], 3),
            lost_sealed_bottom_max=None if not vm else round(x['lost_sealed'], 3),
            capillary_kPa_nom=round(n['dp_kPa'], 1),
            gas_room_to_peak_mm3=round(n['gas_total'], 4), gas_room_to_peak_mm3_max=round(x['gas_total'], 4),
            gas_after_melt_mm3=round(n['gas_after_melt'], 5),
            gas_after_melt_sphere_mm=round((6 * n['gas_after_melt'] / math.pi) ** (1 / 3), 3),
            gas_after_melt_over_solder=None if not vm else round(n['gas_after_melt'] / vm, 2),
            gap_to_other_net_mm=None if gap is None else round(gap, 3), nearest_other_net=gnb,
            starve_risk=starve, bridge_consequence=bridge))
    order = {'high': 0, 'medium': 1, 'low': 2}
    rows.sort(key=lambda q: (order.get(q['starve_risk'], 3), -(q['barrel_over_solder_nom'] or 0),
                             q['gap_to_other_net_mm'] if q['gap_to_other_net_mm'] is not None else 9))
    for i, q in enumerate(rows, 1):
        q['rank'] = i
    summ = dict(
        joints=len(rows), vias=sum(q['vias'] for q in rows), with_paste=sum(1 for q in rows if q['solder_mm3']),
        starve_high=sum(q['starve_risk'] == 'high' for q in rows), starve_medium=sum(q['starve_risk'] == 'medium' for q in rows),
        starve_low=sum(q['starve_risk'] == 'low' for q in rows),
        bridge_high=sum(q['bridge_consequence'] == 'high' for q in rows),
        high_and_high=sum(q['starve_risk'] == 'high' and q['bridge_consequence'] == 'high' for q in rows),
        gas_expansion_room_to_peak=round(gas_total, 3), gas_expansion_liquidus_to_peak=round(gas_after_melt, 4),
        cooling_contraction_peak_to_liquidus=round(cool_contract, 4))
    gate = [q for q in rows if q['gate_chain']]
    json.dump(dict(label='estimate (model); inputs measured from the released files', assumptions=A, summary=summ,
                   gate_chain_refs=GATE_CHAIN, joints=rows), open(out / 'wicking.json', 'w'), indent=1)
    keys = ['rank', 'ref', 'pad', 'net', 'gate_chain', 'footprint', 'vias', 'paste_area_mm2', 'area_ratio', 'solder_mm3',
            'barrel_mm3_nom', 'barrel_over_solder_nom', 'lost_open_bottom_nom', 'lost_sealed_bottom_nom',
            'gas_room_to_peak_mm3', 'gas_after_melt_over_solder', 'hole_frac_in_pad', 'gap_to_other_net_mm',
            'nearest_other_net', 'starve_risk', 'bridge_consequence', 'x', 'y']
    with open(out / 'wicking_joints.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(summ))
    print('gate chain joints:', len(gate))
    for q in gate:
        print(f"{q['rank']:3d} {q['ref']:4s}:{q['pad']:2s} {q['net']:12s} A={q['paste_area_mm2']:.3f} AR={q['area_ratio']} "
              f"Vm={q['solder_mm3']:.4f} Vb/Vm={q['barrel_over_solder_nom']}-{q['barrel_over_solder_max']} "
              f"sealed={q['lost_sealed_bottom_nom']} gas/Vm={q['gas_after_melt_over_solder']} in={q['hole_frac_in_pad']} "
              f"gap={q['gap_to_other_net_mm']} {q['nearest_other_net']} {q['starve_risk']}/{q['bridge_consequence']}")


if __name__ == '__main__':
    main()
