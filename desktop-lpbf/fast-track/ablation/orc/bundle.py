#!/usr/bin/env python3
"""Build scrubbed, deterministic tar.zst bundles of ORC outputs (issue 558 ablation study).

Runs on ORC, in the run folder ($ABL_RUN).  Usage:  bundle.py SPEC.json [--only NAME ...]

SPEC.json is a list of {"campaign", "name", "roots": [paths relative to the run folder],
"exclude": [fnmatch patterns on the relative path, optional]}.  Each bundle is written to
bundles/<campaign>/<name>.tar.zst with, next to it, <name>.files.csv (member, size, sha256
after scrubbing) and <name>.meta.json (Slurm job ids, member count, sizes, sha256).

Scrubbing (text members only: under 600 MB and valid UTF-8): the home path becomes "~", the
username "<user>", the numeric uid "<uid>", ORC node and login host names "<host>", and
e-mail addresses "<email>".  Binary members are copied unchanged.  Symlinks are stored as
symlinks with a scrubbed target.  The tar is deterministic (sorted names, mtime 0, root
owner), so its sha256 is stable.  Nothing outside bundles/ is modified.
"""
import csv, fnmatch, getpass, hashlib, io, json, os, re, socket, subprocess, sys, tarfile
from pathlib import Path

RUN = Path(os.environ.get('ABL_RUN') or os.getcwd()).resolve()
MAX_BYTES = 5 * 10**9
TEXT_LIMIT = 600 * 10**6  # large logs (OpenFOAM log.solve, 100-200 MB) are scrubbed too
DEFAULT_EXCLUDE = ['*/venv/*', '*/cache/*', '*/__pycache__/*', '*/.git/*', '*.pyc']


def build_scrubber():
    user = os.environ.get('USER') or getpass.getuser()
    home = os.path.expanduser('~')
    uid = str(os.getuid())
    pats = []   # (regex, replacement, needle): a regex runs only on text that contains its literal needle (None: always)
    nb = os.path.join(home, 'nobackup')
    for h, rep in sorted([(nb, '~/nobackup'), (os.path.realpath(nb), '~/nobackup'), (home, '~'),
                          (os.path.realpath(home), '~')], key=lambda t: -len(t[0])):
        pats.append((re.compile(re.escape(h)), rep, h))
    pats.append((re.compile(r'(?<![\w.-])' + re.escape(user) + r'(?![\w.-])'), '<user>', user))
    pats.append((re.compile(re.escape(user)), '<user>', user))
    pats.append((re.compile(r'(?<![\w.])' + re.escape(uid) + r'(?![\w.])'), '<uid>', uid))
    host = socket.gethostname()
    hosts = {host, host.split('.')[0]}
    for h in sorted(hosts, key=len, reverse=True):
        if h:
            pats.append((re.compile(re.escape(h)), '<host>', h))
    pats.append((re.compile(r'\b[\w.-]+\.(?:rc\.)?byu\.edu\b'), '<host>', 'byu.edu'))
    pats.append((re.compile(r'\b(?:[mngl]\d{1,2}[a-z]?|phys)-\d+-\d+\b'), '<host>', None))  # m12-.., m9g-.., phys-.. (physics2)
    pats.append((re.compile(r'\blogin\d*(?:\.[\w.-]+)?\b(?=[\s:"\']|$)'), '<host>', 'login'))
    pats.append((re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+'), '<email>', '@'))

    def scrub(s):
        # The literal check is C-speed; the backtracking regexes (byu.edu, e-mail) were what made multi-GB OpenFOAM
        # field text take hours. Skipping a regex whose needle is absent cannot change the output.
        for rx, rep, needle in pats:
            if needle is None or needle in s:
                s = rx.sub(rep, s)
        return s
    return scrub


SCRUB = build_scrubber()


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 22), b''):
            h.update(blk)
    return h.hexdigest()


def walk(roots, excludes):
    out = []
    for r in roots:
        base = RUN / r
        if base.is_file() or base.is_symlink():
            out.append(r)
            continue
        for dp, dn, fn in os.walk(base):
            for f in fn:
                out.append(str((Path(dp) / f).relative_to(RUN)))
    keep = []
    for rel in sorted(set(out)):
        probe = '/' + rel
        if any(fnmatch.fnmatch(probe, e) or fnmatch.fnmatch(rel, e) for e in excludes):
            continue
        keep.append(rel)
    return keep


def jobs_from(members, prov_ids):
    ids = set(prov_ids)
    for m in members:
        for x in re.findall(r'(?<![\d])(1[0-9]{7})(?![\d])', os.path.basename(m)):
            ids.add(x)
    return sorted(ids)


def build(spec):
    campaign, name = spec['campaign'], spec['name']
    excludes = DEFAULT_EXCLUDE + spec.get('exclude', [])
    files = walk(spec['roots'], excludes)
    outdir = RUN / 'bundles' / campaign
    outdir.mkdir(parents=True, exist_ok=True)
    final = outdir / (name + '.tar.zst')
    tmp = outdir / (name + '.tar.zst.tmp')
    rows, prov_ids, nscrubbed = [], [], 0
    with open(tmp, 'wb') as fo:
        z = subprocess.Popen(['zstd', '-T8', '-10', '-q', '-c'], stdin=subprocess.PIPE, stdout=fo)
        tf = tarfile.open(fileobj=z.stdin, mode='w|', format=tarfile.GNU_FORMAT)
        for rel in files:
            p = RUN / rel
            ti = tarfile.TarInfo(rel)
            ti.mtime, ti.uid, ti.gid, ti.uname, ti.gname = 0, 0, 0, '', ''
            if p.is_symlink():
                ti.type = tarfile.SYMTYPE
                ti.linkname = SCRUB(os.readlink(p))
                ti.mode = 0o777
                tf.addfile(ti)
                rows.append((rel, 0, 'symlink->' + ti.linkname))
                continue
            st = p.stat()
            ti.mode = 0o755 if st.st_mode & 0o100 else 0o644
            data = None
            if st.st_size < TEXT_LIMIT:
                raw = p.read_bytes()
                try:
                    txt = raw.decode('utf-8')
                    if '\x00' in txt:
                        raise UnicodeDecodeError('utf-8', b'', 0, 1, 'nul')
                    new = SCRUB(txt).encode('utf-8')
                    if new != raw:
                        nscrubbed += 1
                    data = new
                except UnicodeDecodeError:
                    data = raw
            if data is not None:
                ti.size = len(data)
                tf.addfile(ti, io.BytesIO(data))
                digest = sha256_bytes(data)
                if os.path.basename(rel) == 'PROVENANCE.json':
                    try:
                        j = json.loads(data)
                        for k in ('slurm_job_id', 'slurm_array_job_id'):
                            if j.get(k):
                                prov_ids.append(str(j[k]))
                    except ValueError:
                        pass
                rows.append((rel, len(data), digest))
            else:
                ti.size = st.st_size
                h = hashlib.sha256()
                with open(p, 'rb') as f:
                    class Tee:
                        def read(self, n=-1):
                            b = f.read(n)
                            h.update(b)
                            return b
                    tf.addfile(ti, Tee())
                rows.append((rel, st.st_size, h.hexdigest()))
        tf.close()
        z.stdin.close()
        if z.wait() != 0:
            raise RuntimeError('zstd failed for ' + name)
    size = tmp.stat().st_size
    if size > MAX_BYTES:
        tmp.unlink()
        raise RuntimeError('%s is %d bytes, over the 5 GB limit' % (name, size))
    os.replace(tmp, final)
    with open(outdir / (name + '.files.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['member', 'size_bytes', 'sha256'])
        w.writerows(rows)
    meta = dict(campaign=campaign, name=name, jobs=jobs_from(files, prov_ids), n_files=len(rows),
                size_bytes=size, sha256=sha256_file(final), n_text_scrubbed=nscrubbed,
                uncompressed_bytes=sum(r[1] for r in rows))
    (outdir / (name + '.meta.json')).write_text(json.dumps(meta, indent=1))
    print('built', campaign, name, size, meta['sha256'][:12], len(rows), 'files', flush=True)


def main():
    args = sys.argv[1:]
    specs = json.load(open(args[0]))
    only = set(args[args.index('--only') + 1:]) if '--only' in args else None
    for s in specs:
        if only and s['name'] not in only:
            continue
        build(s)


if __name__ == '__main__':
    main()
