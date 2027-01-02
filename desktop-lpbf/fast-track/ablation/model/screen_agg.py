"""Aggregate the screening array's seeds (issue 558): mean and spread of Sobol ST/S1 and Morris mu* per ablation
and metric, for the switches only (x_), and the uncertainty multipliers' share (u_) for comparison.

    python3 screen_agg.py <dir with screen_s*.json> > ../results/screening/screen_summary.csv
"""
import csv, glob, json, os, statistics as st, sys

files = sorted(glob.glob(os.path.join(sys.argv[1], '**', 'screen_s*.json'), recursive=True))
acc = {}
for f in files:
    d = json.load(open(f))
    for m, per in d['metrics'].items():
        for a, v in per.items():
            acc.setdefault((a, m), []).append(v)
w = csv.writer(sys.stdout)
w.writerow(['ablation_id', 'metric', 'n_seeds', 'ST', 'ST_sd', 'S1', 'mu_star', 'mu_star_sd', 'ST_uncertainty', 'label'])
for (a, m), vs in sorted(acc.items()):
    g = lambda k: [v[k] for v in vs]
    sd = lambda xs: st.stdev(xs) if len(xs) > 1 else 0.0
    w.writerow([a, m, len(vs), round(st.mean(g('ST')), 4), round(sd(g('ST')), 4), round(st.mean(g('S1')), 4),
                round(st.mean(g('mu_star')), 6), round(sd(g('mu_star')), 6), round(st.mean(g('ST_unc')), 4),
                'model (system model over the streams\' effects)'])
