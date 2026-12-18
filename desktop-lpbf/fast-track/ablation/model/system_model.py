"""Whole-machine system model and screening for the FT-1 ablation study (issue 558).

Every ablation is a switch. Its effect on each metric comes from results/effects.csv (built by
collect_effects.py from the streams' results): an additive change, scaled by an uncertainty multiplier whose
width follows the number's label (simulated +-15 %, model +-35 %, estimate +-60 %), plus two-way interaction
terms where a factorial measured them. Morris elementary effects and Saltelli-Sobol indices run over the
switches and the uncertainty multipliers together (SALib), so the indices show which ablations drive each
metric and which ones interact. The lean-FT-1 search keeps the largest set of ablations whose combined
effect keeps every metric inside its limit with 90 % probability.

    python3 system_model.py screen --seed 1 --out screen_s1.json     # one bootstrap replicate (ORC array)
    python3 system_model.py lean --out lean.json                     # the lean FT-1 and the OAT table
"""
import argparse, csv, itertools, json, math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE.parent / 'results'
SPREAD = {'simulated': 0.15, 'model': 0.35, 'estimate': 0.60}


def load_metrics():
    m = {}
    for r in csv.DictReader(open(RES / 'metrics.csv')):
        m[r['metric']] = dict(unit=r['unit'], baseline=float(r['baseline']), limit=float(r['limit']) if r['limit'] else None,
                              sense=r['sense'], label=r['label'], source=r['source'])
    return m


def load_effects(metrics):
    main, inter = [], []
    for r in csv.DictReader(open(RES / 'effects.csv')):
        if r['metric'] not in metrics or r['delta'] in ('', 'nan'):
            continue
        e = dict(a=r['ablation_id'], b=r.get('with', '') or '', metric=r['metric'], delta=float(r['delta']),
                 s=SPREAD.get(r['label'], 0.6), label=r['label'], source=r['source'])
        (inter if e['b'] else main).append(e)
    return main, inter


class System:
    def __init__(self, factors=None):
        self.metrics = load_metrics()
        self.main, self.inter = load_effects(self.metrics)
        used = sorted({e['a'] for e in self.main} | {e['a'] for e in self.inter} | {e['b'] for e in self.inter})
        self.factors = factors or used
        self.ix = {f: i for i, f in enumerate(self.factors)}
        self.names = list(self.metrics)

    def evaluate(self, X, U):
        """X: (n, k) switches in {0, 1}; U: (n, k) uniform [0, 1] uncertainty draws -> {metric: (n,)}."""
        n = X.shape[0]
        Y = {m: np.full(n, self.metrics[m]['baseline'], dtype=float) for m in self.names}
        for e in self.main:
            i = self.ix.get(e['a'])
            if i is None:
                continue
            Y[e['metric']] += X[:, i] * e['delta'] * (1.0 + e['s'] * (2.0 * U[:, i] - 1.0))
        for e in self.inter:
            i, j = self.ix.get(e['a']), self.ix.get(e['b'])
            if i is None or j is None:
                continue
            Y[e['metric']] += X[:, i] * X[:, j] * e['delta'] * (1.0 + e['s'] * (U[:, i] + U[:, j] - 1.0))
        return Y

    def violation_p(self, switches, n=4000, seed=0):
        rng = np.random.default_rng(seed)
        k = len(self.factors)
        X = np.zeros((n, k))
        for f in switches:
            X[:, self.ix[f]] = 1
        Y = self.evaluate(X, rng.random((n, k)))
        out = {}
        for m, d in self.metrics.items():
            if d['limit'] is None:
                continue
            bad = Y[m] > d['limit'] if d['sense'] == 'max' else Y[m] < d['limit']
            out[m] = dict(p_violate=float(bad.mean()), p50=float(np.median(Y[m])), p10=float(np.percentile(Y[m], 10)),
                          p90=float(np.percentile(Y[m], 90)))
        return out


def screen(seed, out):
    from SALib.sample import morris as ms, sobol as ss
    from SALib.analyze import morris as ma, sobol as sa
    sysm = System()
    k = len(sysm.factors)
    names = [f'x_{f}' for f in sysm.factors] + [f'u_{f}' for f in sysm.factors]
    prob = {'num_vars': 2 * k, 'names': names, 'bounds': [[0, 1]] * (2 * k)}
    res = {'seed': seed, 'factors': sysm.factors, 'metrics': {}}
    Xm = ms.sample(prob, N=64, num_levels=4, seed=seed)
    Ym = sysm.evaluate((Xm[:, :k] > 0.5).astype(float), Xm[:, k:])
    Xs = ss.sample(prob, 2 ** 13, calc_second_order=False, seed=seed)
    Ys = sysm.evaluate((Xs[:, :k] > 0.5).astype(float), Xs[:, k:])
    for m in sysm.names:
        if np.ptp(Ym[m]) == 0 or np.ptp(Ys[m]) == 0:
            continue
        mo = ma.analyze(prob, Xm, Ym[m], num_levels=4, seed=seed)
        so = sa.analyze(prob, Ys[m], calc_second_order=False, seed=seed)
        res['metrics'][m] = {f: dict(mu_star=float(mo['mu_star'][i]), sigma=float(mo['sigma'][i]),
                                     S1=float(so['S1'][i]), ST=float(so['ST'][i]),
                                     S1_unc=float(so['S1'][k + i]), ST_unc=float(so['ST'][k + i]))
                             for i, f in enumerate(sysm.factors)}
    Path(out).write_text(json.dumps(res, indent=1))
    print(f'screen seed {seed}: {len(res["metrics"])} metrics, {k} factors')


def lean(out, candidates=None, p_max=0.10):
    sysm = System()
    cands = candidates or sysm.factors
    oat = {}
    for f in cands:
        oat[f] = sysm.violation_p([f])
    ok = [f for f in cands if all(v['p_violate'] <= p_max for v in oat[f].values())]
    # grow the set greedily (largest `now` saving first), checking the joint effect each time
    cost = {r['id']: float(r['d_now_usd']) + float(r['d_later_usd']) for r in csv.DictReader(open(RES / 'cost' / 'cost_parts.csv'))}
    order = sorted(ok, key=lambda f: -cost.get(f, 0.0))
    chosen = []
    for f in order:
        trial = chosen + [f]
        v = sysm.violation_p(trial, seed=len(trial))
        if all(x['p_violate'] <= p_max for x in v.values()):
            chosen = trial
    joint = sysm.violation_p(chosen, n=20000, seed=7)
    Path(out).write_text(json.dumps(dict(p_max=p_max, oat=oat, acceptable_alone=ok, lean=chosen, lean_joint=joint), indent=1))
    print('acceptable alone:', ok)
    print('lean set:', chosen)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['screen', 'lean'])
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--out', default='out.json')
    a = ap.parse_args()
    screen(a.seed, a.out) if a.cmd == 'screen' else lean(a.out)
