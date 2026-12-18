"""Savings side of each FT-1 ablation (issue 558): unique parts, pieces, `now` and `later` dollars, assembly hours.

Reads bom-full/bom-full.csv (quantities, spares, categories) and budget-35k/out/plan-rows.csv (each row's
`now` and `later` dollars after the $35,000 plan's trims and substitutions), and ablations.py.
Part counts follow bom_full.py: a unique part is a row with an FT-1 quantity that is not a charge; pieces
are the quantities of rows counted by the piece. Assembly hours are an ESTIMATE: minutes per piece by
category (ASSY_MIN below) plus each ablation's commissioning hours. Writes results/cost/cost_parts.csv and
../candidates.csv.

    python3 desktop-lpbf/fast-track/ablation/model/cost_parts.py
    python3 desktop-lpbf/fast-track/ablation/model/cost_parts.py --set G3,S1,S2 results/cost/lean_set.json
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from ablations import A  # noqa: E402

COUNTABLE = {"each", "pair", "set", "pack", "kit", "roll", "box", "bottle", "tube", "can", "spool", "bag"}
# minutes to fit one piece (or one length row), by category: an estimate, see the README
ASSY_MIN = {'screw': 1.0, 'ferrule': 1.5, 't-nut': 0.5, 'washer': 0.25, 'terminal': 2.0, 'tie': 0.5, 'bracket': 2.0,
            'nut': 0.5, 'fitting': 6.0, 'valve': 12.0, 'safety': 20.0, 'relay': 4.0, 'optic': 15.0, 'optic mount': 6.0,
            'connector': 8.0, 'sensor': 20.0, 'seal': 5.0, 'gland': 5.0, 'heater': 10.0, 'made part': 10.0,
            'made part (outside)': 10.0, 'other': 10.0, 'insert': 3.0, 'anchor': 6.0, 'clamp': 4.0, 'controller': 30.0,
            'power supply': 20.0, 'instrument': 40.0, 'din rail': 5.0, 'cable': 5.0, 'rivet': 1.5, 'label': 2.0,
            'enclosure': 30.0, 'major': 120.0, 'standoff': 1.0, 'breaker': 5.0, 'computer': 30.0, 'furniture': 60.0,
            'pin': 2.0, 'hose': 10.0, 'fan': 10.0, 'motion': 45.0, 'gas': 10.0, 'regulator': 20.0, 'camera': 20.0,
            'extrusion': 15.0}
LEN_ROW_MIN = {'wire': 20.0, 'cable': 15.0, 'tube': 20.0, 'extrusion': 30.0, 'hose': 10.0, 'seal': 5.0, 'din rail': 5.0}
LOW_LOAD = {'Control cabinet and wiring', 'Monitoring', 'Safety chain', 'Lab safety equipment', 'Beam dump and cooling water'}


def f(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def load():
    rows = {r['bom_id']: r for r in csv.DictReader(open(FT / 'bom-full' / 'bom-full.csv'))}
    plan = {}
    for r in csv.DictReader(open(FT / 'budget-35k' / 'out' / 'plan-rows.csv')):
        if r['bom_id']:
            p = plan.setdefault(r['bom_id'], {'now': 0.0, 'later': 0.0})
            p['now'] += f(r['cost_now'])
            p['later'] += f(r['cost_later'])
    return rows, plan


def is_charge(r):
    return r['category'] == 'service' or (r['category'] == 'extrusion cut' and r['unit'] in COUNTABLE)


def live(r):
    return f(r['qty_FT-1']) > 0 and not is_charge(r)


def assy_min(r, share):
    if not live(r):
        return 0.0
    if r['unit'] in COUNTABLE:
        return ASSY_MIN.get(r['category'], 5.0) * f(r['qty_FT-1']) * share
    return LEN_ROW_MIN.get(r['category'], 10.0) * share


def special(name, rows):
    """Removal sets defined by a rule rather than a list."""
    out = {}
    for bid, r in rows.items():
        if not live(r) and name != '__later_cooling__':
            continue
        subs = set(r['subassembly'].split(' | '))
        if name == '__later_cooling__' and 'Beam dump and cooling water' in subs and r['phase'] == 'later':
            out[bid] = 1.0
        elif name == '__fewer_screws__' and r['category'] in ('screw', 'washer', 'nut') and subs <= LOW_LOAD:
            out[bid] = 0.5
        elif name == '__frame_8020__' and subs == {'Scan-head frame'} and r['category'] in (
                'bracket', 't-nut', 'extrusion', 'extrusion cut', 'screw', 'washer', 'nut'):
            out[bid] = 1.0
        elif name == '__d40_bed__' and bid in ('B0216', 'B0217'):
            out[bid] = 1.0
    if name == '__d40_bed__':
        out.update({'B0149': 1 / 3, 'B0181': 0.5})
    return out


def score(a, rows, plan):
    rem = a['remove'] if isinstance(a['remove'], dict) else special(a['remove'], rows)
    d = dict(d_unique=0, d_pieces=0.0, d_pieces_spares=0.0, d_now=0.0, d_later=0.0, d_assy_h=0.0, bom_rows=[])
    for bid, share in rem.items():
        r = rows.get(bid)
        if r is None:
            continue
        p = plan.get(bid, {'now': 0.0, 'later': 0.0})
        d['d_now'] += p['now'] * share
        d['d_later'] += p['later'] * share
        if live(r):
            d['bom_rows'].append(bid)
            if share >= 0.999:
                d['d_unique'] += 1
            if r['unit'] in COUNTABLE:
                d['d_pieces'] += f(r['qty_FT-1']) * share
                d['d_pieces_spares'] += (f(r['qty_FT-1']) + f(r['spares_FT-1'])) * share
            d['d_assy_h'] += assy_min(r, share) / 60.0
    for x in a['add']:
        cost = x['qty'] * x['unit_usd']
        d['d_now' if x['phase'] == 'now' else 'd_later'] -= cost
        if x['cat'] != 'service':
            d['d_unique'] -= 1
            d['d_pieces'] -= x['qty']
            d['d_pieces_spares'] -= x['qty']
            d['d_assy_h'] -= ASSY_MIN.get(x['cat'], 5.0) * x['qty'] / 60.0
    d['d_assy_h'] += a['commission_h']
    return d


def combined(ids, rows, plan):
    """A set of ablations at once: each BOM row is removed by the largest share any of them takes (not added up, so
    overlapping removals are not counted twice); additions and commissioning hours add."""
    by = {a['id']: a for a in A}
    rem = {}
    for i in ids:
        a = by[i]
        r_ = a['remove'] if isinstance(a['remove'], dict) else special(a['remove'], rows)
        for bid, share in r_.items():
            rem[bid] = max(rem.get(bid, 0.0), share)
    merged = dict(remove=rem, add=[x for i in ids for x in by[i]['add']], commission_h=sum(by[i]['commission_h'] for i in ids))
    return score(merged, rows, plan)


def lean_set(ids, out):
    rows, plan = load()
    base = json.loads((FT / 'ablation' / 'results' / 'cost' / 'baseline.json').read_text())
    budget = json.load(open(FT / 'budget-35k' / 'out' / 'summary.json'))
    d = combined(ids, rows, plan)
    tax_share = budget['now_sales_tax'] / budget['now_hardware']  # the plan's tax per hardware dollar, applied pro rata
    res = dict(ids=ids, removed=dict(unique=d['d_unique'], pieces=round(d['d_pieces'], 1),
                                     pieces_with_spares=round(d['d_pieces_spares'], 1), now_usd=round(d['d_now'], 2),
                                     later_usd=round(d['d_later'], 2), assembly_h=round(d['d_assy_h'], 1),
                                     bom_rows=d['bom_rows']),
               baseline=base,
               lean=dict(unique_parts=base['unique_parts'] - d['d_unique'], pieces=round(base['pieces'] - d['d_pieces']),
                         pieces_with_spares=round(base['pieces_with_spares'] - d['d_pieces_spares']),
                         now_hardware_usd=round(base['plan_rows_now_usd'] - d['d_now'], 2),
                         now_total_usd_estimate=round(budget['now_total'] - d['d_now'] * (1 + tax_share), 2),
                         later_hardware_usd=round(base['plan_rows_later_usd'] - d['d_later'], 2),
                         assembly_h_estimate=round(base['assembly_h_estimate'] - d['d_assy_h'], 1)),
               notes='now_total_usd_estimate takes the plan\'s sales tax off pro rata (estimate); shipping unchanged.')
    Path(out).write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ('removed', 'lean')}, indent=1))


def main():
    if len(sys.argv) > 2 and sys.argv[1] == '--set':
        return lean_set(sys.argv[2].split(','), sys.argv[3] if len(sys.argv) > 3 else 'lean_set.json')
    rows, plan = load()
    tot = dict(unique=sum(1 for r in rows.values() if live(r)),
               pieces=sum(f(r['qty_FT-1']) for r in rows.values() if live(r) and r['unit'] in COUNTABLE),
               pieces_spares=sum(f(r['qty_FT-1']) + f(r['spares_FT-1']) for r in rows.values() if live(r) and r['unit'] in COUNTABLE),
               now=sum(p['now'] for p in plan.values()), later=sum(p['later'] for p in plan.values()),
               assy_h=sum(assy_min(r, 1.0) for r in rows.values()) / 60.0)
    budget = json.load(open(FT / 'budget-35k' / 'out' / 'summary.json'))
    out_dir = FT / 'ablation' / 'results' / 'cost'
    out_dir.mkdir(parents=True, exist_ok=True)
    cols = ['id', 'key', 'subsystem', 'status', 'title', 'd_unique', 'd_pieces', 'd_pieces_spares', 'd_now_usd',
            'd_later_usd', 'd_assembly_h', 'io_freed', 'bom_rows', 'stream', 'methods', 'change', 'note']
    res = []
    for a in A:
        d = score(a, rows, plan)
        res.append(dict(id=a['id'], key=a['key'], subsystem=a['subsystem'], status=a['status'], title=a['title'],
                        d_unique=d['d_unique'], d_pieces=round(d['d_pieces'], 1), d_pieces_spares=round(d['d_pieces_spares'], 1),
                        d_now_usd=round(d['d_now'], 2), d_later_usd=round(d['d_later'], 2), d_assembly_h=round(d['d_assy_h'], 1),
                        io_freed=a['io'], bom_rows=' '.join(d['bom_rows']), stream=a['stream'], methods=a['methods'],
                        change=a['change'], note=a['note']))
    with open(out_dir / 'cost_parts.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(res)
    with open(FT / 'ablation' / 'candidates.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['id', 'key', 'subsystem', 'status', 'title', 'change', 'stream', 'methods', 'bom_rows', 'note'])
        w.writeheader()
        for r in res:
            w.writerow({k: r[k] for k in w.fieldnames})
    base = dict(unique_parts=tot['unique'], pieces=int(tot['pieces']), pieces_with_spares=int(tot['pieces_spares']),
                plan_rows_now_usd=round(tot['now'], 2), plan_rows_later_usd=round(tot['later'], 2),
                budget_now_total_usd=budget['now_total'], budget_now_hardware_usd=budget['now_hardware'],
                budget_later_hardware_usd=budget['later_hardware'], assembly_h_estimate=round(tot['assy_h'], 1))
    (out_dir / 'baseline.json').write_text(json.dumps(base, indent=1))
    print(json.dumps(base))
    for r in res:
        print(f"{r['id']:3} {r['status']:9} {r['key']:22} uniq {r['d_unique']:4} pcs {r['d_pieces']:6} now ${r['d_now_usd']:8.0f} later ${r['d_later_usd']:8.0f} assy {r['d_assembly_h']:5}h io {r['io_freed']}")


if __name__ == '__main__':
    main()
