"""Merge the streams' results into the system model's inputs and the ablation table (issue 558).

Reads results/cost/cost_parts.csv, results/reliability/reliability_runs.csv and each stream's
results/<stream>/<stream>_results.csv, keeps the one-at-a-time effect of each ablation on each metric (and the
two-way interaction terms the factorials measured, from results/interactions.csv), and writes
results/effects.csv and results/metrics.csv for system_model.py.

    python3 desktop-lpbf/fast-track/ablation/model/collect.py
"""
import csv, json, statistics as st
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE.parent / 'results'

# metric -> unit, baseline, limit, sense (max: must stay below; min: must stay above), label, source.
# Baselines and limits are filled from the streams' READMEs; see the README's metric table.
METRICS = json.loads((HERE / 'metrics.json').read_text())

# stream metric names -> system-model metric names
ALIASES = json.loads((HERE / 'aliases.json').read_text()) if (HERE / 'aliases.json').exists() else {}


def reliability():
    rows = list(csv.DictReader(open(RES / 'reliability' / 'reliability_runs.csv')))
    base = {r['seed']: r for r in rows if r['variant'] == 'baseline'}
    acc = defaultdict(lambda: defaultdict(list))
    for r in rows:
        b = base[r['seed']]
        acc[r['variant']]['availability_pct'].append(100 * (float(r['avail_mean']) - float(b['avail_mean'])))
        acc[r['variant']]['lost_builds_per_year'].append(float(r['lost_builds_per_run_year']) - float(b['lost_builds_per_run_year']))
        acc[r['variant']]['down_days_per_year'].append(float(r['down_days_mean']) - float(b['down_days_mean']))
    out = []
    for v, d in acc.items():
        if v == 'baseline':
            continue
        for m, xs in d.items():
            if abs(st.mean(xs)) > 1e-9:
                out.append(dict(ablation_id=v, metric=m, delta=st.mean(xs), label='model',
                                source='reliability Monte Carlo (job 16498051) on estimated cause changes'))
    return out


def streams():
    out = []
    for p in sorted(RES.glob('*/*_results.csv')):
        for r in csv.DictReader(open(p)):
            if r.get('variant', '') == 'baseline' or not r.get('ablation_id'):
                continue
            m = ALIASES.get(f"{r['ablation_id']}:{r['metric']}", ALIASES.get(r['metric'], r['metric']))
            if m not in METRICS:
                continue
            try:
                d = float(r['delta']) if r.get('delta', '') not in ('', 'nan', 'NA') else float(r['value']) - float(r['baseline_value'])
            except ValueError:
                continue
            out.append(dict(ablation_id=r['ablation_id'], metric=m, delta=d, label=r.get('label', 'estimate'),
                            source=f"{p.parent.name}: {r.get('source', '')} {r.get('job_id', '')}".strip(), variant=r.get('variant', '')))
    return out


def main():
    eff = reliability() + streams()
    keep = {}
    for e in eff:  # one effect per (ablation, metric): the OAT variant named in aliases.json, else the first seen
        key = (e['ablation_id'], e['metric'])
        pick = ALIASES.get('variant:' + e['ablation_id'])
        if key not in keep or (pick and e.get('variant') == pick):
            keep[key] = e
    rows = [dict(ablation_id=a, **{'with': ''}, metric=m, delta=round(e['delta'], 6), label=e['label'], source=e['source'])
            for (a, m), e in sorted(keep.items())]
    inter = RES / 'interactions.csv'
    if inter.exists():
        rows += list(csv.DictReader(open(inter)))
    with open(RES / 'effects.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['ablation_id', 'with', 'metric', 'delta', 'label', 'source'])
        w.writeheader()
        w.writerows(rows)
    with open(RES / 'metrics.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['metric', 'unit', 'baseline', 'limit', 'sense', 'label', 'source'])
        w.writeheader()
        for m, d in METRICS.items():
            w.writerow(dict(metric=m, **d))
    print(f'{len(rows)} effects over {len({r["ablation_id"] for r in rows})} ablations and {len(METRICS)} metrics')


if __name__ == '__main__':
    main()
