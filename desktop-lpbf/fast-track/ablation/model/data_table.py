"""Write the README's data section for the ablation study (issue 558).

    python3 data_table.py

Writes data/repo_files.csv (every committed file in this folder outside data/ and orc-data/, except README.md: path, bytes, sha256) and
data/data_table.md, which build_readme.py puts under "ORC jobs, provenance and data". Reads, when they exist:
- data/bundles.csv: the per-job ORC bundles and where each copy lives (from the archive step);
- data/skipped.md: what was not bundled, and why;
- data/running.csv: jobs still running when the session ended (job, name, what, state, folder).
"""
import csv
import hashlib
import subprocess
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / 'data'
RUN = '~/nobackup/archive/dal_hpc/runs/558-50184435306'


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def size(n):
    n = float(n)
    for u in ('B', 'kB', 'MB', 'GB'):
        if n < 1000 or u == 'GB':
            return f'{n:.0f} {u}' if u == 'B' else f'{n:.1f} {u}'
        n /= 1000


def committed():
    out = subprocess.run(['git', 'ls-files', '-z', '.'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    # README.md holds this table, so its own sha256 would always be one fill behind: it is left out
    return sorted(f for f in out.split('\0') if f and f != 'README.md' and not f.startswith(('data/', 'orc-data/')))


def group(path):
    parts = path.split('/')
    if parts[0] in ('results', 'sims') and len(parts) > 2:
        return '/'.join(parts[:2]) + '/'
    if len(parts) > 1:
        return parts[0] + '/'
    return '(top level)'


WHAT = {
    'results/gas/': 'purge factorial, T3 box, mesh check, leak model',
    'results/structure/': 'modal cases, spot error, H1 and H2 thermal',
    'results/recoat_control/': 'DEM layers, hopper, ftctl runs, I/O reads',
    'results/optics_melt/': 'back-reflection factorial, window cone, Eagar–Tsai, laserbeamFoam sections',
    'results/reliability/': 'Monte Carlo runs v1 and v2 (with their ORC bundles)',
    'results/screening/': 'Morris and Sobol summary, sensitivity runs',
    'results/cost/': 'cost and part counts per ablation, the lean set',
    'results/': 'effects, metrics, lookups, lean set, tables, recommended changes',
    'sims/gas/': 'scripts', 'sims/structure/': 'scripts', 'sims/recoat_control/': 'scripts',
    'sims/optics_melt/': 'scripts', 'model/': 'system model, cost model, tables, figures',
    'orc/': 'job wrapper, provenance, sbatch files, bundler, uploader', 'figures/': 'README figures',
    '(top level)': 'README, design, candidates, Slack draft',
}


def main():
    DATA.mkdir(exist_ok=True)
    rows = []
    for f in committed():
        p = ROOT / f
        if p.is_file():
            rows.append(dict(path=f, bytes=p.stat().st_size, sha256=sha256(p)))
    with open(DATA / 'repo_files.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['path', 'bytes', 'sha256'])
        w.writeheader()
        w.writerows(rows)
    groups = OrderedDict()
    for r in rows:
        g = groups.setdefault(group(r['path']), [0, 0])
        g[0] += 1
        g[1] += r['bytes']
    total = sum(r['bytes'] for r in rows)

    md = []
    md.append('Everything below is either committed here or bundled from ORC. A file counts as kept once a copy with the '
              'same sha256 is off ORC.')
    md.append('')
    md.append(f'**Committed in this repo** ({len(rows)} files, {size(total)}). The sha256 of every file but this README is in '
              '[`data/repo_files.csv`](data/repo_files.csv). [`orc-data/`](orc-data/) holds `MANIFEST.csv`, '
              '`REVIEW.json` and `BUNDLES` for `orc-data.yml`, which publishes the `results`, `sims`, `model`, `orc`, '
              '`figures` and `data` folders on Zenodo once Sterling dispatches it.')
    md.append('')
    md.append('| Folder | What | Files | Size |')
    md.append('|---|---|---:|---:|')
    for g, (n, b) in groups.items():
        md.append(f'| `{g}` | {WHAT.get(g, "")} | {n} | {size(b)} |')
    md.append('')
    md.append('Run logs (`*.log`) are ignored by this repo\'s `.gitignore`; they are in the ORC bundles below.')
    md.append('')

    bpath = DATA / 'bundles.csv'
    if bpath.exists():
        b = list(csv.DictReader(open(bpath, newline='')))

        def col(r, *names):
            for k in names:
                for kk in r:
                    if kk.strip().lower().replace(' ', '_') == k:
                        return (r[kk] or '').strip()
            return ''

        ok = lambda v: '✅' if v.lower().startswith(('uploaded', 'encrypted', 'yes', 'ok')) else ('❌' if v.lower().startswith(('fail', 'error')) else '—')
        tb = sum(int(col(r, 'size_bytes', 'bytes') or 0) for r in b)
        md.append(f'**Bundled from ORC** ({len(b)} bundles, {size(tb)}): scrubbed per-job `tar --zstd` bundles, each '
                  f'also kept on ORC under `{RUN}/bundles/`. Each campaign\'s `MANIFEST.csv` in `data/<campaign>/` '
                  'lists every member with its sha256. The encrypted copies are the Actions artifact '
                  '`orc-data-50184435306` (age, to the lab\'s ORC-data and transcript keys).')
        md.append('')
        md.append('| Bundle | Jobs | Size | sha256 | Box | OneDrive | Artifact |')
        md.append('|---|---|---:|---|:---:|:---:|:---:|')
        def jobs(v):
            ids = v.split()
            return v if len(ids) <= 4 else ' '.join(ids[:3]) + f' … ({len(ids)} jobs, all in `bundles.csv`)'

        for r in b:
            md.append(f"| `{col(r, 'bundle')}` | {jobs(col(r, 'jobs', 'jobs_(slurm_ids)'))} | {size(col(r, 'size_bytes', 'bytes') or 0)} "
                      f"| `{col(r, 'sha256')[:16]}…` | {ok(col(r, 'box'))} | {ok(col(r, 'onedrive'))} | {ok(col(r, 'artifact'))} |")
        md.append('')
    else:
        md.append('**Bundled from ORC:** not yet; see below.')
        md.append('')

    run = DATA / 'running.csv'
    if run.exists():
        rr = list(csv.DictReader(open(run, newline='')))
        if rr:
            import datetime as _dt
            when = _dt.datetime.fromtimestamp(run.stat().st_mtime, _dt.timezone.utc).strftime('%H:%M UTC')
            md.append(f'**Jobs still running at {when}** (2026-12-18), when this table was written. Their outputs are only '
                      'on ORC until a later session bundles them:')
            md.append('')
            md.append('| Job | Name | What | State | Folder on ORC |')
            md.append('|---|---|---|---|---|')
            for r in rr:
                md.append(f"| {r['job']} | `{r['name']}` | {r['what']} | {r['state']} | `{r['folder']}` |")
            md.append('')
    sk = DATA / 'skipped.md'
    if sk.exists():
        md.append('**Not bundled, and still only on ORC:** see [`data/skipped.md`](data/skipped.md).')
        md.append('')
    (DATA / 'data_table.md').write_text('\n'.join(md).rstrip() + '\n')
    print(f'{len(rows)} committed files ({size(total)}) in {len(groups)} folders; bundles: {bpath.exists()}; '
          f'running: {run.exists()}; skipped: {sk.exists()}')


if __name__ == '__main__':
    main()
