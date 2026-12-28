#!/usr/bin/env python3
"""Row-keyed diff of one CSV across branch worktrees. usage: csvdiff.py <relpath> <keycol> <base_pr> <pr>..."""
import csv, sys, os
rel, key, base, *prs = sys.argv[1:]
def load(pr):
    p=f'/tmp/ft/{pr}/desktop-lpbf/fast-track/{rel}'
    if not os.path.exists(p): return None, []
    rows=list(csv.DictReader(open(p, newline='')))
    return {r[key]: r for r in rows}, list(rows[0].keys()) if rows else []
b, bcols = load(base)
print('base', base, 'rows', len(b), 'cols', bcols)
for pr in prs:
    d, cols = load(pr)
    if d is None: print(pr, 'absent'); continue
    add=[k for k in d if k not in b]; rem=[k for k in b if k not in d]
    chg=[(k,c,b[k].get(c),d[k].get(c)) for k in d if k in b for c in cols if b[k].get(c)!=d[k].get(c)]
    print(f'\n=== PR {pr}: +{len(add)} rows, -{len(rem)} rows, {len(chg)} changed cells; new cols {[c for c in cols if c not in bcols]}')
    for k in add: print('  ADD', k, '|', ' | '.join(f'{c}={v}' for c,v in d[k].items() if v and c!=key)[:700])
    for k in rem: print('  DEL', k)
    for k,c,o,n in chg: print(f'  CHG {k}.{c}:\n      was: {str(o)[:500]}\n      now: {str(n)[:500]}')
