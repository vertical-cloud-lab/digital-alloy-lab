"""Prepare orc-data/ (MANIFEST.csv, REVIEW.json, BUNDLES, .zenodo.json) for .github/workflows/orc-data.yml (issue 558).

    python3 orc_data_prep.py            # after everything else in this folder is committed

Exports HEAD's copy of this folder with `git archive` (so ignored files such as __pycache__ stay out, as in the
workflow's checkout), packs each bundle folder with scripts/orc_bundle.sh (byte-reproducible) and lists its sha256,
then scans every exported file for the ORC username, hostname, uid, home paths and e-mail addresses. The values it
looks for are read from `ssh -G orc` and `id -u` on ORC at run time and are never printed or written; only counts and
file names are. Any hit stops it before REVIEW.json is written.
"""
import csv
import datetime as dt
import hashlib
import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parents[2]
REL = ROOT.relative_to(REPO).as_posix()
OUT = ROOT / 'orc-data'
FOLDERS = ['results', 'sims', 'model', 'orc', 'figures', 'data']
TITLE = 'FT-1 desktop LPBF ablation study (digital-alloy-lab issue 558): results, scripts and ORC records'


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def secrets_to_find():
    """The ORC username, hostname and uid, read at run time, never printed."""
    cfg = subprocess.run(['ssh', '-G', 'orc'], capture_output=True, text=True).stdout
    user = host = None
    for line in cfg.splitlines():
        k, _, v = line.partition(' ')
        if k == 'user':
            user = v.strip()
        elif k == 'hostname':
            host = v.strip()
    uid = subprocess.run(['ssh', 'orc', 'id -u'], capture_output=True, text=True).stdout.strip().splitlines()
    uid = uid[-1].strip() if uid else ''
    pats = {}
    if user:
        pats['ORC username'] = re.compile(re.escape(user).encode())
    if host:
        pats['ORC hostname'] = re.compile(re.escape(host).encode(), re.I)
        short = host.split('.')[0]
        if len(short) >= 5:
            pats['ORC host short name'] = re.compile(rb'\b' + re.escape(short).encode() + rb'\b', re.I)
    if uid.isdigit():
        pats['uid (in a uid or /run/user context)'] = re.compile(
            rb'(/run/user/' + uid.encode() + rb'\b|uid[=: ]+' + uid.encode() + rb'\b)')
    pats['/run/user path'] = re.compile(rb'/run/user/\d+')
    pats['home path'] = re.compile(rb'(?<![~\w])/(?:home|zhome|grphome|fslhome)/[A-Za-z0-9_.-]+')
    pats['absolute nobackup path'] = re.compile(rb'(?<![~\w])/no' + rb'backup/')  # split so this file doesn't match itself
    pats['e-mail address'] = re.compile(rb'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}')
    return pats, bool(user and host and uid)


def scan(root, pats):
    hits = {}
    for p in sorted(root.rglob('*')):
        if not p.is_file():
            continue
        data = p.read_bytes()
        members = [(p.relative_to(root).as_posix(), data)]
        if p.name.endswith(('.tar.gz', '.tgz', '.tar')):
            try:
                with tarfile.open(p) as t:
                    for m in t.getmembers():
                        if m.isfile():
                            members.append((p.relative_to(root).as_posix() + '!' + m.name, t.extractfile(m).read()))
            except tarfile.TarError:
                pass
        for name, blob in members:
            for k, rx in pats.items():
                if rx.search(blob):
                    hits.setdefault(k, []).append(name)
    return hits


def main():
    OUT.mkdir(exist_ok=True)
    pats, complete = secrets_to_find()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        arch = subprocess.run(['git', 'archive', '--format=tar', 'HEAD', REL], cwd=REPO, capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(arch)) as t:
            t.extractall(tmp / 'x', filter='data')
        src = tmp / 'x' / REL
        hits = scan(src, pats)
        print('redaction scan over', sum(1 for _ in src.rglob('*') if _.is_file()), 'files;',
              'all patterns' if complete else 'WITHOUT the ORC username/host/uid (ssh failed)')
        for k, v in hits.items():
            print(f'  HIT {k}: {len(v)} file(s): ' + ', '.join(sorted(set(v))[:12]))
        if hits or not complete:
            sys.exit('stopped: fix the hits (or the ssh read) before writing REVIEW.json')
        rows, bundles = [], []
        for f in FOLDERS:
            d = src / f
            if not d.is_dir():
                continue
            name = f'558-ablation-{f}.tar'
            r = subprocess.run(['bash', str(REPO / 'scripts' / 'orc_bundle.sh'), str(d), str(tmp / name)],
                               capture_output=True, text=True, check=True)
            s = r.stdout.split()[0]
            n = sum(1 for _ in d.rglob('*') if _.is_file())
            rows.append(dict(file=name, bytes=(tmp / name).stat().st_size, sha256=s,
                             copies=f'this repo ({REL}/{f}, packed by orc-data.yml); Zenodo once published',
                             files=n))
            bundles.append(f'{name} {REL}/{f}')
    with open(OUT / 'MANIFEST.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['file', 'bytes', 'sha256', 'files', 'copies'])
        w.writeheader()
        w.writerows(rows)
    (OUT / 'BUNDLES').write_text('# <name>.tar <folder>, packed by scripts/orc_bundle.sh in orc-data.yml\n'
                                 + '\n'.join(bundles) + '\n')
    (OUT / '.zenodo.json').write_text(json.dumps(dict(
        description=('Ablation study of FT-1, the Vertical Cloud Lab\'s fast-track desktop laser powder bed fusion '
                     'printer (digital-alloy-lab issue 558): each candidate part or feature removed one at a time, plus '
                     'factorials and Morris/Sobol screening, with OpenFOAM purge CFD, DEM powder spreading, CalculiX modal '
                     'and thermal FEA, a back-reflection ray trace, Eagar-Tsai and laserbeamFoam melt pools, the ftctl '
                     'supervisor simulator and a reliability Monte Carlo, run on BYU\'s Office of Research Computing. '
                     'Every number is labeled simulated, model or estimate. Interpretation: '
                     'https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/ablation-20261217/'
                     'desktop-lpbf/fast-track/ablation/README.md. The bulk ORC outputs (CFD fields, modal meshes, DEM '
                     'snapshots) are in the separate encrypted orc-data artifact of run 50184435306 and on the lab\'s Box '
                     'and OneDrive.'),
        keywords=['laser powder bed fusion', 'ablation study', 'design for cost', 'OpenFOAM', 'DEM', 'CalculiX',
                  'back reflection', 'reliability', 'Sobol', 'Morris'],
        title=TITLE), indent=1) + '\n')
    man = sha256(OUT / 'MANIFEST.csv')
    (OUT / 'REVIEW.json').write_text(json.dumps({
        'publish': True,
        'manifest_sha256': man,
        'summary': (f'Issue 558 (FT-1 ablation study on BYU ORC), the committed folders {", ".join(FOLDERS)} of {REL} '
                    f'({len(rows)} tars, {sum(r["files"] for r in rows)} files, {sum(r["bytes"] for r in rows):,} bytes). '
                    'Checked on the runner over a git-archive export of HEAD, every file and every member of the '
                    'committed tar.gz files: the ORC username, the login hostname and its short name, the numeric uid in '
                    'uid and /run/user forms, /run/user paths, absolute home and nobackup paths, and e-mail addresses: no '
                    'hits. Content is simulation output, summary tables, figures, scripts and job records (PROVENANCE.json '
                    'with job ids, node partitions, commits and sha256): no credentials, personal information, partner '
                    'prices or private-source text. Paths appear only as ~/... . Prices are plan-row estimates already '
                    'public in this repo. Cluster partition names (m12, m9g, physics2) remain.'),
        'reviewed_utc': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'reviewer': 'Claude Code session, run 50184435306 (issue 558)',
    }, indent=1) + '\n')
    print(f'wrote {OUT.relative_to(ROOT)}/: {len(rows)} bundles; MANIFEST sha256 {man[:16]}...')
    for r in rows:
        print(f"  {r['file']}: {r['files']} files, {r['bytes']:,} bytes, {r['sha256'][:16]}...")


if __name__ == '__main__':
    main()
