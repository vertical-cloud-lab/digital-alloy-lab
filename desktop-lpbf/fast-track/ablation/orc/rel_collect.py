"""Collect the reliability array's per-task JSON into one CSV (issue 558), run on ORC.

    python3 rel_collect.py <run>/out/reliability-v2 > reliability_runs_v2.csv
"""
import csv, glob, json, os, sys

root = sys.argv[1]
w = csv.writer(sys.stdout)
w.writerow(['variant', 'seed', 'years', 'avail_mean', 'avail_p10', 'avail_p50', 'avail_p90', 'down_days_mean',
            'lost_builds_per_run_year', 'job', 'effects'])
for d in sorted(glob.glob(os.path.join(root, '*'))):
    js = glob.glob(os.path.join(d, 'reliability_*.json'))
    if not js:
        continue
    r = json.load(open(js[0]))
    p = json.load(open(os.path.join(d, 'PROVENANCE.json')))
    eff = '; '.join(f"{e[0]}.{e[1]} x{e[2]:g}" if isinstance(e, list) else str(e) for e in r.get('effects', []))
    w.writerow([r['variant'], r['seed'], r['years'], r['avail_mean'], r['avail_p10'], r['avail_p50'], r['avail_p90'],
                r['down_days_mean'], r['lost_builds_per_run_year'],
                f"{p.get('slurm_array_job_id')}_{p.get('slurm_array_task_id')}", eff])
