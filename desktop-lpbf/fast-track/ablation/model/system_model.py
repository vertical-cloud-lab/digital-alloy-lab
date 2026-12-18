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
                              sense=r['sense'], label=r['label'], source=r['source'],
                              credit=r.get('credit', 'true') != 'false')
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


def load_lookups(metrics):
    """Full-factorial tables (results/lookups.csv: factors 'G1|G2|Gq', levels '1|0|1', metric, value, label): where a
    factorial measured every combination, the metric is read from the table instead of added up."""
    path = RES / 'lookups.csv'
    tabs = {}
    if not path.exists():
        return []
    for r in csv.DictReader(open(path)):
        if r['metric'] not in metrics:
            continue
        key = (r['factors'], r['metric'])
        t = tabs.setdefault(key, dict(factors=r['factors'].split('|'), metric=r['metric'], table={},
                                      s=SPREAD.get(r['label'], 0.6)))
        t['table'][tuple(int(x) for x in r['levels'].split('|'))] = float(r['value'])
    return list(tabs.values())


class System:
    def __init__(self, factors=None):
        self.metrics = load_metrics()
        self.main, self.inter = load_effects(self.metrics)
        self.lookups = load_lookups(self.metrics)
        covered = {(f, t['metric']) for t in self.lookups for f in t['factors']}
        self.main = [e for e in self.main if (e['a'], e['metric']) not in covered]
        self.inter = [e for e in self.inter if (e['a'], e['metric']) not in covered]
        used = sorted({e['a'] for e in self.main} | {e['a'] for e in self.inter} | {e['b'] for e in self.inter}
                      | {f for t in self.lookups for f in t['factors']})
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
            d = e['delta']
            if not self.metrics[e['metric']]['credit']:
                # no credit for improvements: they don't stack (the welded frame makes the braces moot), so only
                # the adverse changes add up
                good = d < 0 if self.metrics[e['metric']]['sense'] == 'max' else d > 0
                d = 0.0 if good else d
            Y[e['metric']] += X[:, i] * d * (1.0 + e['s'] * (2.0 * U[:, i] - 1.0))
        for t in self.lookups:
            idx = [self.ix[f] for f in t['factors']]
            base = t['table'][tuple(0 for _ in idx)]
            lv = X[:, idx].astype(int)
            val = np.array([t['table'].get(tuple(row), base) for row in map(tuple, lv)])
            un = U[:, idx].mean(axis=1)
            Y[t['metric']] += (val - base) * (1.0 + t['s'] * (2.0 * un - 1.0))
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
                pv = None
            else:
                pv = float((Y[m] > d['limit'] if d['sense'] == 'max' else Y[m] < d['limit']).mean())
            out[m] = dict(p_violate=pv, p50=float(np.median(Y[m])), p10=float(np.percentile(Y[m], 10)),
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


def judged(v, p_max):
    return all(x['p_violate'] is None or x['p_violate'] <= p_max for x in v.values())


CAPABILITY = {'B1': 'dropping the Ø40 bed leaves only T3 (4.5x the powder a layer) for first coupons and commissioning'}
# Removals the metrics pass but that take out a function no metric covers (engineering judgment, stated in the README)
FUNCTION = {
    'G4': 'the rotameter is the only argon flow reading (G1b is a pressure regulator): it is how the purge and '
          'cross-flow are set, even though ftctl never reads it',
    'G5': 'the solenoids let ftctl vent only below a 60 C plate (hot condensate meets air slowly) and keep the trace '
          'cell isolated above 1.5 % O2; manual valves hand both to the operator',
    'S2': 'the fender washers are what clamps the M6 screws over the cabinet\'s 11.1 mm foot holes; without them '
          'the heads pull through',
    'M5': 'the structure stream\'s H2 run puts the recoater stage at 64-67 C in still air, over its 50 C rating: give '
          'the stage thermocouple a trip instead of removing it',
}
ARGON_USD_PER_L = 130.0 / 9400  # lean/prices.csv argon_refill: $110-150 for a size-300 cylinder, 9.3-9.5 std m3
PURGES = 100                    # estimate: about two builds a week for a year


def lean(out, p_max=0.10, limits=None):
    """The lean FT-1: OAT check of every candidate (now) and deferred (later) ablation, then the largest set that
    passes jointly. Rules, in order: (1) every judged metric inside its limit with probability >= 1 - p_max;
    (2) the ablation must save money or pieces (a change that costs more, like the welded frame, is a trade, not
    a removal); (3) the argon it adds over PURGES purges must not cost more than it saves; (4) candidates are tried
    by `now` saving per unit of headroom used alone, then deferred items by `later` saving per unit of headroom, each
    on top of the set so far, and everything rejected
    is tried once more at the end, since a factorial interaction can make a pair pass where one alone fails.
    Ablations with no modeled effect pass by default; the README lists them as unmodeled, not as proven free."""
    cand = {r['id']: r for r in csv.DictReader(open(HERE.parent / 'candidates.csv'))}
    cost = {r['id']: r for r in csv.DictReader(open(RES / 'cost' / 'cost_parts.csv'))}
    status = {i: r['status'] for i, r in cand.items()}
    ids = [i for i, s_ in status.items() if s_ in ('candidate', 'deferred')]
    sysm = System(factors=sorted(set(System().factors) | set(ids)))
    for m, v in (limits or {}).items():
        sysm.metrics[m]['limit'] = v
    oat = {f: sysm.violation_p([f]) for f in sysm.factors}
    now = {i: float(cost[i]['d_now_usd']) for i in ids}
    later = {i: float(cost[i]['d_later_usd']) for i in ids}
    pieces = {i: float(cost[i]['d_pieces']) for i in ids}
    # a removal must save money; a change that costs more but cuts pieces (the welded frame) is a trade, and a
    # capability (the Ø40 bed: the cheap path to first coupons, a quarter of T3's powder a layer) is the plan's call
    saves = [i for i in ids if now[i] + later[i] > 0 and i not in CAPABILITY and i not in FUNCTION]
    def used(i):  # the most headroom the ablation uses alone on any judged metric (its claim on the shared limits)
        u = 0.0
        for m, x in oat[i].items():
            L = sysm.metrics[m]['limit']
            b = sysm.metrics[m]['baseline']
            if L is None or L == b:
                continue
            u = max(u, (x['p50'] - b) / (L - b))
        return max(u, 0.02)
    # most saving per unit of headroom first, so a large saving that eats the shared availability budget doesn't
    # crowd out several that barely touch it
    order = sorted([i for i in saves if status[i] == 'candidate'], key=lambda i: -now[i] / used(i)) + \
        sorted([i for i in saves if status[i] == 'deferred'], key=lambda i: -later[i] / used(i))
    why, chosen = {}, []

    def argon(sel):
        return sysm.violation_p(sel, n=2000, seed=11)['argon_per_purge_L']['p50'] if 'argon_per_purge_L' in sysm.metrics else 0.0

    def attempt(f):
        trial = chosen + [f]
        v = sysm.violation_p(trial, seed=len(trial))
        if not judged(v, p_max):
            bad = [m for m, x in v.items() if x['p_violate'] is not None and x['p_violate'] > p_max]
            return False, 'fails ' + ', '.join(bad)
        extra = (argon(trial) - argon(chosen)) * ARGON_USD_PER_L * PURGES
        if extra > now[f] + later[f]:
            return False, f'its extra argon (${extra:,.0f} over {PURGES} purges) outweighs the ${now[f] + later[f]:,.0f} it saves'
        return True, ''

    for f in order:
        ok, w = attempt(f)
        if ok:
            chosen.append(f)
        else:
            why[f] = w
    for f in [f for f in order if f not in chosen]:  # second pass: interactions
        ok, w = attempt(f)
        if ok:
            chosen.append(f)
            why[f] = 'passes only with the set: ' + why[f]
        else:
            why[f] = w
    for i in ids:
        if i in FUNCTION:
            bad = [m for m, x in oat[i].items() if x['p_violate'] is not None and x['p_violate'] > p_max]
            why[i] = 'keep for a function the metrics miss: ' + FUNCTION[i] + ('; alone it also fails ' + ', '.join(bad) if bad else '; passes the metrics alone')
        elif i in CAPABILITY:
            bad = [m for m, x in oat[i].items() if x['p_violate'] is not None and x['p_violate'] > p_max]
            why[i] = 'capability, not a removal: ' + CAPABILITY[i] + ('; alone it fails ' + ', '.join(bad) if bad else '; passes alone')
        elif i not in saves:
            bad = [m for m, x in oat[i].items() if x['p_violate'] is not None and x['p_violate'] > p_max]
            why[i] = ('saves nothing (a rule or operating change)' if now[i] + later[i] == 0 and pieces[i] <= 0
                      else 'costs more than it saves (a trade)') + ('; alone it fails ' + ', '.join(bad) if bad else '; passes alone')
    joint = sysm.violation_p(chosen, n=20000, seed=7)
    modeled = sorted({e['a'] for e in sysm.main} | {f for t in sysm.lookups for f in t['factors']})
    Path(out).write_text(json.dumps(dict(p_max=p_max, limits={m: d['limit'] for m, d in sysm.metrics.items()},
                                         argon_usd_per_L=ARGON_USD_PER_L, purges=PURGES, status=status,
                                         modeled=modeled, oat=oat, lean=chosen, rejected=why, lean_joint=joint), indent=1))
    print('lean set:', chosen)
    for f, w in why.items():
        print(f'  not {f}: {w}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['screen', 'lean'])
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--out', default='out.json')
    ap.add_argument('--limit', action='append', default=[], help='metric=value, to test a limit (sensitivity)')
    a = ap.parse_args()
    lim = {k: float(v) for k, v in (x.split('=') for x in a.limit)}
    screen(a.seed, a.out) if a.cmd == 'screen' else lean(a.out, limits=lim)
