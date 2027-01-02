"""Progress of every s3d case under S3D_WORK (issue 502): layers done, wall time per layer, a rough finish estimate.
Reads only the text files s3d.py writes as it goes (meta.json, layers.tsv, force.tsv, wall.json).

    python status.py S3D_WORK [PREFIX ...]
"""
import glob
import json
import os
import sys
import time


def rows(path):
    try:
        lines = open(path).read().splitlines()
    except OSError:
        return []
    if len(lines) < 2:
        return []
    head = lines[0].split("\t")
    return [dict(zip(head, ln.split("\t"))) for ln in lines[1:] if ln.strip()]


def main(work, prefixes):
    now = time.time()
    out = []
    for d in sorted(glob.glob(os.path.join(work, "*"))):
        name = os.path.basename(d)
        if not os.path.isdir(d) or "." in name or (prefixes and not name.startswith(tuple(prefixes))):
            continue
        mp = os.path.join(d, "meta.json")
        if not os.path.exists(mp):
            out.append((name, "no meta", "", "", "", ""))
            continue
        m = json.load(open(mp))
        nl = int(m.get("layers", 0))
        done = os.path.exists(os.path.join(d, "wall.json"))
        lay = rows(os.path.join(d, "layers.tsv"))
        frc = rows(os.path.join(d, "force.tsv"))
        age = now - os.path.getmtime(mp)
        last = max([os.path.getmtime(os.path.join(d, f)) for f in ("force.tsv", "layers.tsv", "progress.tsv")
                    if os.path.exists(os.path.join(d, f))] + [os.path.getmtime(mp)])
        nd = len(lay)
        per = None
        if nd >= 2:
            per = (float(lay[-1]["wall_s"]) - float(lay[0]["wall_s"])) / (nd - 1)
        elif nd == 1:
            per = float(lay[0]["wall_s"])
        cur = f"L{frc[-1]['layer']} t={float(frc[-1]['t_stroke']):.3f}s" if frc else "-"
        state = "done" if done else ("stale" if now - last > 1800 else "run")
        eta = "" if done or per is None else f"{(nl - nd) * per / 3600:.1f}"
        out.append((name, state, f"{nd}/{nl}", cur, f"{age / 3600:.2f}", "" if per is None else f"{per / 60:.0f}", eta))
    print("case\tstate\tlayers\tnow\twall_h\tmin_per_layer\teta_h")
    for r in out:
        print("\t".join(str(v) for v in r))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
