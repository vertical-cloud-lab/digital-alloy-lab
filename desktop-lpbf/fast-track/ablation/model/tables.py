"""Markdown tables for the ablation README (issue 558), from results/lean.json, the cost model and metrics.csv.

    python3 tables.py > ../results/tables.md
"""
import csv, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE.parent / 'results'
PICKS = json.loads((HERE / 'picks.json').read_text())
NAME = {
    'purge_box_100ppm_s': ('Purge, box to 100 ppm', 's'), 'argon_per_purge_L': ('Argon a purge', 'L'),
    'o2_floor_bed_ppm': ('O₂ floor at the bed', 'ppm'), 'coverage_pct': ('Layer coverage', '%'),
    'holes_pct': ('Holes in the layer', '%'), 'hopper_discharge_mg_mm_s': ('Hopper discharge', 'mg/mm/s'),
    'spot_err_office_um': ('Spot error, 3σ, office floor', 'µm'), 'curl_inbuild_um': ('In-build curl', 'µm'),
    'plate_bow_um': ('Plate bow after release', 'µm'), 'build_h_t3': ('T3 build', 'h'),
    'availability_pct': ('Availability', '%'), 'lost_builds_per_year': ('Lost builds', '/yr'),
    'recoater_stage_max_C': ('Recoater stage, max', '°C'), 'tang_ft_point': ('Tang at the FT-1 point', ''),
    'fiber_core_W': ('Power into the fiber core', 'W'), 'fiber_cladding_W': ('Power into the cladding', 'W'),
    'window_margin_t3_mm': ('Window margin, T3 cone', 'mm'),
}
VERDICT = {0: 'remove', 1: 'keep', 2: 'keep', 3: 'not a removal'}
# Removals in the lean set that hold only under a condition the metrics don't carry.
CONDITION = {
    'G3': ', after a leak test: with a 30 µm gap along the whole door seam and −2 mbar of exhaust suction, the bed '
          'would reach about 1,800 ppm O₂ at a 2 L/min hold, over the 1,000 ppm start (model)',
}


def fmt(x, unit=''):
    if x is None:
        return ''
    a = abs(x)
    s = f'{x:,.0f}' if a >= 100 else (f'{x:.1f}' if a >= 10 else (f'{x:.2f}' if a >= 0.1 else f'{x:.3f}'))
    return s.replace('-', '−') + (f' {unit}' if unit and unit not in ('', '%') else ('%' if unit == '%' else ''))


def neg(x):
    return str(round(float(x))).replace('-', '−')


def money(x):
    return ('−' if x < 0 else '') + f'${abs(x):,.0f}'


def main():
    lean = json.load(open(RES / 'lean.json'))
    met = {r['metric']: r for r in csv.DictReader(open(RES / 'metrics.csv'))}
    cost = {r['id']: r for r in csv.DictReader(open(RES / 'cost' / 'cost_parts.csv'))}
    ls = json.load(open(RES / 'cost' / 'lean_set.json'))
    mod = set(lean['modeled'])
    raw = {}
    for e in csv.DictReader(open(RES / 'effects.csv')):
        raw[(e['ablation_id'], e['metric'])] = float(e['delta'])

    def plain(why):
        for m, (nm, _) in NAME.items():
            why = why.replace(m, nm[0].lower() + nm[1:] if not nm.startswith(('O₂', 'T3', 'Tang')) else nm)
        return why.replace('fails ', 'with the rest it breaks the limit on ')

    print('### Ablation table\n')
    print('Savings and assembly hours are estimates (cost model on `bom-full.csv` and `plan-rows.csv`). The metric is '
          'the one whose headroom the ablation uses most, as drawn → ablated, the system model\'s median with the '
          'stream\'s label. Verdicts: **remove** = in the lean FT-1; **keep** = breaks a limit alone; **keep** with a reason = inside every limit alone, '
          'but it removes a function no metric covers, its extra argon outweighs its saving, or the shared availability '
          'and lost-build limits were spent on better savings first; **not a removal** = a trade, rule, operating change or capability.\n')
    print('| ID | Ablation | Saves `now` | Saves `later` | Unique | Pieces | Assembly h | Worst metric: as drawn → ablated (limit) | Label | Verdict |')
    print('|---|---|---:|---:|---:|---:|---:|---|---|---|')
    order = {'Gas': 0, 'Heat': 1, 'Recoat': 2, 'Optics': 3, 'Structure': 4, 'Fasteners': 5, 'Monitoring': 6,
             'Control': 7, 'Build modules': 8}
    rows = sorted(cost.values(), key=lambda r: (order.get(r['subsystem'], 9), r['id']))
    for r in rows:
        a, st = r['id'], r['status']
        if st not in ('candidate', 'deferred'):
            continue
        oat = lean['oat'].get(a, {})
        worst, wm = -1e9, None
        for m, v in oat.items():
            L = lean['limits'].get(m)
            if L is None or v['p_violate'] is None:
                continue
            b = float(met[m]['baseline'])
            if abs(v['p50'] - b) < 1e-9:
                continue
            u = (v['p50'] - b) / (L - b) if L != b else (float('inf') if (v['p50'] - b) * (1 if met[m]['sense'] == 'max' else -1) > 0 else -float('inf'))
            if u > worst:
                worst, wm = u, m
        why = lean['rejected'].get(a, '')
        if a in lean['lean']:
            v_ = 0
        elif worst > 1 or ('fails' in why and 'passes alone' not in why and 'only with' not in why and worst > 1):
            v_ = 1
        elif 'trade' in why or 'saves nothing' in why or 'capability' in why:
            v_ = 3
        else:
            v_ = 2
        if wm:
            nm, un = NAME.get(wm, (wm, ''))
            b = float(met[wm]['baseline'])
            p = oat[wm]['p50']
            lim = lean['limits'][wm]
            sense = '≤' if met[wm]['sense'] == 'max' else '≥'
            cell = f'{nm}: {fmt(b, un)} → {fmt(p, un)} ({sense} {fmt(lim, un)})'
            lab = met[wm]['label']
        else:
            better = [(m, d) for (x, m), d in raw.items() if x == a and m in met and met[m].get('credit') == 'false'
                      and (d < 0 if met[m]['sense'] == 'max' else d > 0)]
            if better:
                m, d = better[0]
                nm, un = NAME.get(m, (m, ''))
                b = float(met[m]['baseline'])
                cell, lab = f'{nm}: {fmt(b, un)} → {fmt(b + d, un)} (better; no credit taken in the lean set)', met[m]['label']
            else:
                cell, lab = ('no modeled effect' if a not in mod else 'no change past as drawn'), ''
        note = ''
        if v_ == 3:
            note = ': ' + why.split(';')[0].replace('capability, not a removal: ', 'a capability: ')
        elif v_ == 2:
            w = plain(why)
            note = (' for' + w[len('keep for'):]) if w.startswith('keep for ') else ': ' + w
        title = r['title'] + (' (deferred item)' if st == 'deferred' else '')
        print(f"| {a} | {title} | {money(float(r['d_now_usd']))} | {money(float(r['d_later_usd']))} | {neg(r['d_unique'])} | "
              f"{neg(r['d_pieces'])} | {float(r['d_assembly_h']):.1f} | {cell} | {lab} | {VERDICT[v_]}{note}"
              f"{CONDITION.get(a, '') if v_ == 0 else ''} |")

    print('\n### Lean FT-1 against FT-1 as drawn\n')
    b, l, rm = ls['baseline'], ls['lean'], ls['removed']
    print('| | FT-1 as drawn | Lean FT-1 | Change | Label |')
    print('|---|---:|---:|---:|---|')
    print(f"| Unique parts | {b['unique_parts']} | {l['unique_parts']} | −{rm['unique']} | count from `bom-full.csv` |")
    print(f"| Pieces | {b['pieces']:,} | {l['pieces']:,} | −{rm['pieces']:.0f} | count |")
    print(f"| Pieces with spares | {b['pieces_with_spares']:,} | {l['pieces_with_spares']:,} | −{rm['pieces_with_spares']:.0f} | count |")
    print(f"| `now` hardware | ${b['plan_rows_now_usd']:,.0f} | ${l['now_hardware_usd']:,.0f} | −${rm['now_usd']:,.0f} | estimate (plan rows) |")
    print(f"| `now` with tax and shipping | ${b['budget_now_total_usd']:,.0f} | about ${l['now_total_usd_estimate']:,.0f} | | estimate |")
    print(f"| `later` hardware | ${b['plan_rows_later_usd']:,.0f} | ${l['later_hardware_usd']:,.0f} | −${rm['later_usd']:,.0f} | estimate |")
    print(f"| Assembly and commissioning hours | {b['assembly_h_estimate']:.0f} | {l['assembly_h_estimate']:.0f} | −{rm['assembly_h']:.0f} | estimate |")
    print(f"\nThe ablations in it: {', '.join(lean['lean'])}.\n")

    print('### The lean FT-1\'s metrics\n')
    print('| Metric | As drawn | Lean FT-1, median (90th percentile) | Limit | Label | Limit from |')
    print('|---|---:|---:|---:|---|---|')
    for m, v in lean['lean_joint'].items():
        nm, un = NAME.get(m, (m, ''))
        d = PICKS['metrics'][m]
        lim = d['limit']
        sense = '≤' if d['sense'] == 'max' else '≥'
        limtxt = '' if lim is None else f'{sense} {fmt(lim, un)}'
        if d.get('abs_limit') is not None:
            limtxt += f" (absolute: {fmt(d['abs_limit'], un)}, exceeded as drawn)"
        parts = re.split(r'(?i)\blimit\b', d['source'], maxsplit=1)
        src = parts[1].strip(' :;.') if (lim is not None and len(parts) > 1) else ('reported only' if lim is None else d['source'])
        for tag in ('assumed', 'estimate'):
            if src.lower().startswith(tag):
                src = tag + ': ' + src[len(tag):].strip(' :')
        print(f"| {nm} | {fmt(d['baseline'], un)} | {fmt(v['p50'], un)} ({fmt(v['p90'], un)}) | {limtxt} | {d['label']} | {src[:150]} |")


if __name__ == '__main__':
    main()
