"""Provenance records and bundles for issue 502's ORC run folder (CLAUDE.md, "ORC provenance and archiving").

    python archive.py RUN_DIR [--bundle] [--threads 8]

1. env/: the conda environment's explicit lock (`conda list --explicit`), `module list` and their sha256.
2. s3d/<case>/PROVENANCE.json for every case that has stopped (finished, diverged, cancelled or superseded): the Slurm
   job, task, node, GPU and UTC start/end read from the job logs, the case's command line, the code version (the
   commit and repo_overlay.txt's sha256), the env lock's sha256, and every file's size and sha256.
3. With --bundle --tag TAG: bundles/502_<TAG>_<group>.tar.zst (zstd -3, at most ~5 GB each) of
     s3d           the stopped case folders (with their PROVENANCE.json) not already in an earlier bundle,
     records       logs/, jobs/, env/, repo_overlay.txt, snap/, render/, hopper/ (all of it, every tag),
     hopper_<k>    deme/hopper/'s case folders (the hopper runs' npz dumps) not already bundled, in groups,
   with bundles/SHA256SUMS and bundles/MANIFEST.csv (bundle, path, size, sha256 and scrubbed, for every file in every
   bundle) carried over from earlier tags. The tar is written by Python's tarfile with the owner's name and ids
   blanked, and text files are scrubbed on the way in: home paths, the username, the numeric uid's /run/user, uid= and
   (uid) forms, and full *.byu.edu hostnames (as the coupled study's provenance.py does). A scrubbed file's size and
   sha256 in MANIFEST.csv are of the bundled text. --scan only reports which bundled files would be scrubbed.
   Not bundled, recorded in bundles/NOT_BUNDLED.txt: deme/post/ (LAMMPS text dumps, ~58 GB, that hopper_deme.py post
   writes from deme/hopper/'s npz dumps, plus links), cache/ (DEME's and CUDA's JIT caches) and repo/ (the code: the
   commit plus repo_overlay.txt). Running cases are left for a later bundle.
Paths in the records are relative to RUN_DIR; nothing here names the user or the home folder.
"""
import argparse
import csv
import getpass
import glob
import hashlib
import io
import json
import os
import re
import subprocess
import tarfile
import time

COMMIT = "1877f4f9"


def sha256(path, buf=1 << 22):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(buf)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def files_of(root, base):
    out = []
    for dp, dn, fn in os.walk(root):
        dn.sort()
        for f in sorted(fn):
            p = os.path.join(dp, f)
            if os.path.islink(p) or not os.path.isfile(p):
                continue
            out.append(dict(path=os.path.relpath(p, base), size=os.path.getsize(p), sha256=sha256(p)))
    return out


class Scrub:
    def __init__(self):
        home, user, uid = os.path.expanduser("~"), getpass.getuser(), str(os.getuid())
        subs = [(re.escape(home), "~"), (r"/home/[^/\s]+", "~"), (r"/run/user/" + uid + r"\b", "/run/user/<uid>"),
                (r"\buid=" + uid + r"\b", "uid=<uid>"), (r"\(" + uid + r"\)", "(<uid>)"),
                (r"\b([A-Za-z0-9-]+)(?:\.[A-Za-z0-9-]+)*\.byu\.edu\b", r"\1")]
        if len(user) >= 3:
            subs.append((r"\b" + re.escape(user) + r"\b", "<user>"))
        self.rx = [(re.compile(a.encode()), b.encode()) for a, b in subs]

    def __call__(self, data):
        for rx, b in self.rx:
            data = rx.sub(b, data)
        return data

    def hits(self, path):
        with open(path, "rb") as f:
            if b"\0" in f.read(8192):
                return False
            f.seek(0)
            return any(self(ln) != ln for ln in f)


class HashReader:
    def __init__(self, f):
        self.f, self.h = f, hashlib.sha256()

    def read(self, n=-1):
        b = self.f.read(n)
        self.h.update(b)
        return b


def entries(run, p):
    """(full path, archive name) for p and everything under it, sorted, directories first in each folder."""
    full = os.path.join(run, p)
    if not os.path.isdir(full) or os.path.islink(full):
        return [(full, p)]
    out = []
    for dp, dn, fn in os.walk(full):
        dn.sort()
        out.append((dp, os.path.relpath(dp, run)))
        out += [(os.path.join(dp, f), os.path.relpath(os.path.join(dp, f), run)) for f in sorted(fn)]
    return out


def write_bundle(out, paths, run, threads, scrub, scan_only=False):
    """Write paths (relative to run) to out as tar.zst; return MANIFEST rows [path, size, sha256, scrubbed]."""
    rows = []
    if scan_only:
        for p in paths:
            for full, arc in entries(run, p):
                if os.path.isfile(full) and not os.path.islink(full) and scrub.hits(full):
                    rows.append([arc, os.path.getsize(full), "", "yes"])
        return rows
    part = out + ".part"
    with open(part, "wb") as fo:
        z = subprocess.Popen(["zstd", "-3", f"-T{threads}", "-q", "-c"], stdin=subprocess.PIPE, stdout=fo)
        with tarfile.open(fileobj=z.stdin, mode="w|", format=tarfile.PAX_FORMAT) as tf:
            for p in paths:
                for full, arc in entries(run, p):
                    ti = tf.gettarinfo(full, arcname=arc)
                    ti.uid = ti.gid = 0
                    ti.uname = ti.gname = ""
                    if not ti.isfile():
                        tf.addfile(ti)
                        continue
                    if scrub.hits(full):
                        data = scrub(open(full, "rb").read())
                        ti.size = len(data)
                        tf.addfile(ti, io.BytesIO(data))
                        rows.append([arc, len(data), hashlib.sha256(data).hexdigest(), "yes"])
                    else:
                        with open(full, "rb") as f:
                            hr = HashReader(f)
                            tf.addfile(ti, hr)
                        rows.append([arc, ti.size, hr.h.hexdigest(), ""])
        z.stdin.close()
        if z.wait():
            raise SystemExit(f"zstd failed on {out}")
    os.replace(part, out)
    return rows


def env_lock(run):
    d = os.path.join(run, "env")
    os.makedirs(d, exist_ok=True)
    sh = ("module purge >/dev/null 2>&1; module load miniforge3 >/dev/null 2>&1; eval \"$(conda shell.bash hook)\"; "
          "conda activate dal-deme; conda list --explicit; echo '# pip freeze'; pip freeze 2>/dev/null")
    lock = subprocess.run(["bash", "-lc", sh], capture_output=True, text=True).stdout
    lock = re.sub(r"/home/[^/\s]+/", "~/", lock)
    open(os.path.join(d, "dal-deme.explicit.txt"), "w").write(lock)
    mods = subprocess.run(["bash", "-lc", "module load miniforge3 >/dev/null 2>&1; module list 2>&1"],
                          capture_output=True, text=True).stdout
    open(os.path.join(d, "module_list.txt"), "w").write(re.sub(r"/home/[^/\s]+/", "~/", mods))
    return sha256(os.path.join(d, "dal-deme.explicit.txt"))


def parse_logs(run):
    """case name -> dict(job, task, node, gpu, start, end, rc, wall_s) from the s3d job logs."""
    info = {}
    for p in sorted(glob.glob(os.path.join(run, "logs", "s3d-*.out"))):
        txt = open(p, errors="replace").read()
        m = re.search(r"job (\d+) task (\d+) on (\S+): ([^;]+); start (\S+)", txt)
        if not m:
            continue
        job, task, node, gpu, start = m.groups()
        end = re.search(r"all done (\S+)", txt)
        for rc in re.finditer(r"^(\S+) exit (\d+)$", txt, re.M):
            name = rc.group(1)
            w = re.search(r"^" + re.escape(name) + r": ([0-9.]+) s wall", txt, re.M)
            info[name] = dict(log=os.path.relpath(p, run), job=job, array_task=int(task), node=node, gpu=gpu.strip(),
                              start_utc=start, end_utc=end.group(1) if end else None, exit=int(rc.group(2)),
                              wall_s=float(w.group(1)) if w else None)
    return info


def case_lines(run):
    out = {}
    for p in sorted(glob.glob(os.path.join(run, "jobs", "cases_*.txt"))):
        for ln in open(p):
            ln = ln.strip()
            if ln:
                out.setdefault(ln.split(" ", 1)[0], []).append(dict(file=os.path.relpath(p, run), line=ln))
    return out


def stopped(cdir):
    name = os.path.basename(cdir)
    if "." in name or name.startswith(("ft_", "cn_", "cn2_")) or re.match(r"b\d_", name):
        return True
    return os.path.exists(os.path.join(cdir, "wall.json"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--bundle", action="store_true")
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--tag", default="b1", help="batch name in the bundle names (b1, b2, ...)")
    ap.add_argument("--groups", default="", help="only these groups (s3d, records, hopper)")
    ap.add_argument("--scan", action="store_true", help="only report the text files that would be scrubbed")
    a = ap.parse_args()
    run = os.path.abspath(os.path.expanduser(a.run))
    env_sha = env_lock(run)
    overlay_sha = sha256(os.path.join(run, "repo_overlay.txt"))
    logs, lines = parse_logs(run), case_lines(run)
    cases = sorted(d for d in glob.glob(os.path.join(run, "s3d", "*")) if os.path.isdir(d))
    done = [d for d in cases if stopped(d)]
    for d in done:
        name = os.path.basename(d)
        base = name.split(".")[0]
        meta = json.load(open(os.path.join(d, "meta.json"))) if os.path.exists(os.path.join(d, "meta.json")) else {}
        prov = dict(case=name, issue=502, engine=meta.get("engine"), job=logs.get(name) or logs.get(base),
                    command_lines=lines.get(base, []), commit=COMMIT,
                    code_note="the ORC worktree at the commit plus the files copied from the runner, as listed with "
                              "times in repo_overlay.txt (its sha256 below); the matching commits are on PR 539's branch",
                    repo_overlay_sha256=overlay_sha, env_lock="env/dal-deme.explicit.txt", env_lock_sha256=env_sha,
                    state=("diverged" if name.endswith(".div1") else "failed" if name.endswith(".fail1") else
                           "superseded" if name.endswith(".old1") else
                           "finished" if os.path.exists(os.path.join(d, "wall.json")) else "stopped"),
                    written_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        prov["files"] = [f for f in files_of(d, run) if not f["path"].endswith("PROVENANCE.json")]
        json.dump(prov, open(os.path.join(d, "PROVENANCE.json"), "w"), indent=1)
    print(f"{len(done)} stopped cases of {len(cases)} have PROVENANCE.json; env lock {env_sha[:16]}", flush=True)
    if not (a.bundle or a.scan):
        return
    bd = os.path.join(run, "bundles")
    os.makedirs(bd, exist_ok=True)
    man_p, sums_p = os.path.join(bd, "MANIFEST.csv"), os.path.join(bd, "SHA256SUMS")
    old = list(csv.reader(open(man_p))) if os.path.exists(man_p) else []
    if old and old[0][:4] == ["bundle", "path", "size", "sha256"]:
        old = [r + [""] * (5 - len(r)) for r in old[1:]]
    else:
        old = []
    prefix = f"502_{a.tag}_"
    old = [r for r in old if not r[0].startswith(prefix)] if a.bundle else old
    done_before = {r[1].split("/")[0] + "/" + r[1].split("/")[1] for r in old
                   if r[1].startswith(("s3d/", "deme/")) and r[1].count("/") >= 1} | \
                  {"/".join(r[1].split("/")[:3]) for r in old if r[1].startswith("deme/hopper/")}
    s3d_new = [os.path.relpath(d, run) for d in done if os.path.relpath(d, run) not in done_before]
    groups = {"s3d": s3d_new,
              "records": [p for p in ("logs", "jobs", "env", "repo_overlay.txt", "snap", "render", "hopper")
                          if os.path.exists(os.path.join(run, p))]}
    hop = sorted(os.path.relpath(d, run) for d in glob.glob(os.path.join(run, "deme", "hopper", "*"))
                 if os.path.isdir(d) and os.path.relpath(d, run) not in done_before)
    sizes = {h: sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fn in os.walk(os.path.join(run, h)) for f in fn)
             for h in hop}
    k, cur, acc = 1, [], 0
    for h in hop:
        if cur and acc + sizes[h] > 4.5e9:
            groups[f"hopper_{k}"] = cur
            k, cur, acc = k + 1, [], 0
        cur.append(h)
        acc += sizes[h]
    if cur:
        groups[f"hopper_{k}"] = cur
    if a.groups:
        groups = {g: v for g, v in groups.items() if g in a.groups.split(",") or g.split("_")[0] in a.groups.split(",")}
    scrub = Scrub()
    if a.scan:
        for g, paths in groups.items():
            rows = write_bundle(None, paths, run, a.threads, scrub, scan_only=True)
            print(f"{g}: {len(paths)} items, {len(rows)} text files to scrub", flush=True)
        return
    sums = [ln for ln in (open(sums_p).read().splitlines() if os.path.exists(sums_p) else [])
            if ln.strip() and not ln.split()[-1].startswith(prefix)]
    for g, paths in groups.items():
        if not paths:
            continue
        out = os.path.join(bd, f"{prefix}{g}.tar.zst")
        rows = write_bundle(out, paths, run, a.threads, scrub)
        old += [[os.path.basename(out)] + r for r in rows]
        with open(man_p, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["bundle", "path", "size", "sha256", "scrubbed"])
            w.writerows(old)
        sums.append(f"{sha256(out)}  {os.path.basename(out)}")
        open(sums_p, "w").write("\n".join(sums) + "\n")
        n_s = sum(1 for r in rows if r[3])
        print(f"{os.path.basename(out)}: {os.path.getsize(out) / 1e9:.2f} GB, {len(paths)} items, "
              f"{len(rows)} files, {n_s} scrubbed", flush=True)
    open(os.path.join(bd, "NOT_BUNDLED.txt"), "w").write(
        "deme/post/: LAMMPS text dumps (~58 GB) that hopper_deme.py post writes from deme/hopper/'s npz dumps (bundled), "
        "plus links; dropped for size, rebuilt by `python hopper_deme.py post --case <case>`.\n"
        "cache/: DEME's and CUDA's JIT kernel caches (~3.3 GB); rebuilt on the next run.\n"
        "repo/: the code; commit 1877f4f9 plus the files copied from the runner, listed with times in repo_overlay.txt "
        "(bundled in records); the same code is committed on PR 539's branch.\n"
        "s3d/ cases still running when the bundles were made (no wall.json yet): left for the next tag's bundle.\n")
    print("bundles in", bd, flush=True)


if __name__ == "__main__":
    main()
