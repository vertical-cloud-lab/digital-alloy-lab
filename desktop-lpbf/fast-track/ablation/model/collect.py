"""Merge the streams' results into the system model's inputs and the ablation table (issue 558).

Reads results/reliability/reliability_runs.csv and the stream rows that model/picks.json names, keeps the
one-at-a-time effect of each ablation on each metric, copies the full factorials picks.json lists into
results/lookups.csv (read whole by the system model, so their interactions are exact), and writes
results/effects.csv and results/metrics.csv for system_model.py.

    python3 desktop-lpbf/fast-track/ablation/model/collect.py
"""
import csv, json, statistics as st
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE.parent / 'results'

PICKS = json.loads((HERE / 'picks.json').read_text())
METRICS = PICKS['metrics']


def stream_rows(name):
    return list(csv.DictReader(open(RES / name / f'{name}_results.csv')))


def reliability():
    redo = set()
    rows = list(csv.DictReader(open(RES / 'reliability' / 'reliability_runs.csv')))
    v2p = RES / 'reliability' / 'reliability_runs_v2.csv'
    if v2p.exists():  # v2 reran the variants whose cause changes were revised from the streams' results
        v2 = list(csv.DictReader(open(v2p)))
        redo = {r['variant'] for r in v2} - {'baseline'}
        rows = [r for r in rows if r['variant'] not in redo] + [r for r in v2 if r['variant'] != 'baseline']
    base = {r['seed']: r for r in rows if r['variant'] == 'baseline'}
    acc = defaultdict(lambda: defaultdict(list))
    for r in rows:
        b = base[r['seed']]
        acc[r['variant']]['availability_pct'].append(100 * (float(r['avail_mean']) - float(b['avail_mean'])))
        acc[r['variant']]['lost_builds_per_year'].append(float(r['lost_builds_per_run_year']) - float(b['lost_builds_per_run_year']))
    out = []
    for v, d in acc.items():
        if v == 'baseline':
            continue
        for m, xs in d.items():
            if m in METRICS and abs(st.mean(xs)) > 1e-9:
                job = '16499867, v2' if v in redo else '16498051'
                out.append(dict(ablation_id=v, metric=m, delta=st.mean(xs), label='model',
                                source=f'reliability Monte Carlo (job {job}), mean of 5 seeds, on estimated cause changes'))
    return out


def picks():
    out, cache = [], {}
    for p in PICKS['picks']:
        rows = cache.setdefault(p['file'], stream_rows(p['file']))
        sel = [r for r in rows if r['ablation_id'] == p['stream_ablation'] and r['metric'] == p['stream_metric']]
        row = next(r for r in sel if r['variant'] == p['variant'])
        if p.get('baseline_variant'):
            b = float(next(r for r in sel if r['variant'] == p['baseline_variant'])['value'])
        else:
            b = float(row['baseline_value'])
        out.append(dict(ablation_id=p['ablation'], metric=p['metric'], delta=float(row['value']) - b, label=row['label'],
                        source=f"{p['file']}: {p['stream_ablation']}/{p['variant']} {p['stream_metric']} ({row.get('job_id', '')})".replace(' ()', '')))
    return out


def lookups():
    out = []
    for t in PICKS['lookups']:
        rows = [r for r in stream_rows(t['file']) if r['metric'] == t['stream_metric']]
        for v, lv in t['levels'].items():
            r = next(x for x in rows if x['variant'] == v)
            out.append(dict(factors='|'.join(t['factors']), levels='|'.join(map(str, lv)), metric=t['metric'],
                            value=r['value'], label=r['label'], source=f"{t['file']}: {v} {t['stream_metric']}"))
    return out


def main():
    eff = reliability() + picks() + [dict(ablation_id=x['ablation'], metric=x['metric'], delta=x['delta'], label=x['label'],
                                          source=x['source']) for x in PICKS.get('direct', [])]
    keep = {(e['ablation_id'], e['metric']): e for e in eff}
    rows = [dict(ablation_id=a, **{'with': ''}, metric=m, delta=round(e['delta'], 6), label=e['label'], source=e['source'])
            for (a, m), e in sorted(keep.items())]
    lk = lookups()
    with open(RES / 'lookups.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['factors', 'levels', 'metric', 'value', 'label', 'source'])
        w.writeheader()
        w.writerows(lk)
    inter = RES / 'interactions.csv'
    if inter.exists():
        rows += list(csv.DictReader(open(inter)))
    with open(RES / 'effects.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['ablation_id', 'with', 'metric', 'delta', 'label', 'source'])
        w.writeheader()
        w.writerows(rows)
    with open(RES / 'metrics.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['metric', 'unit', 'baseline', 'limit', 'sense', 'label', 'credit', 'source'])
        w.writeheader()
        for m, d in METRICS.items():
            row = {k: ('' if d[k] is None else d[k]) for k in ('unit', 'baseline', 'limit', 'sense', 'label', 'source')}
            w.writerow(dict(metric=m, credit='false' if d.get('credit') is False else 'true', **row))
    print(f'{len(lk)} lookup rows; {len(rows)} effects over {len({r["ablation_id"] for r in rows})} ablations and {len(METRICS)} metrics')


if __name__ == '__main__':
    main()
