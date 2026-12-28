#!/usr/bin/env python3
"""Row-and-field merge of the keyed ledgers, in the proposed order, as a careful person would do it by hand.

Git sees parts.csv, budget-35k/adds.csv and budget-35k/decisions.csv as text, and budget.py rewrites parts.csv's
phase columns on every row, so each PR conflicts on nearly the whole file. Here each PR's own changes (against its
merge base with PR 294) are applied row by row and field by field onto the accumulated ledger:
  - parts.csv's generated columns (phase, phase_when, phase_note, price_status) are left for budget.py to rewrite;
  - a field the PR changed and nobody else did takes the PR's value;
  - a field the PR and the accumulated ledger both changed, differently, is a real conflict: listed, accumulated kept;
  - a row the PR added under an id that is already taken by a different row is an ID collision: listed, and the PR's
    row is renumbered to the next free id so the scripts can run (every reference to the old id in that PR's text,
    BOM lines and notes then needs the same renumbering by hand: also listed).
Writes out/smart/<ledger> (not committed: rerun to get them) and out/smart-merge-log.csv. Standard library only.

    python3 smart_merge.py --order 649,653,... [--apply /tmp/ft/merged]
"""
import argparse, collections, csv, io, os, re, subprocess

REPO = "/home/runner/work/digital-alloy-lab/digital-alloy-lab"
FT = "desktop-lpbf/fast-track/"
B294 = "499a3a404085bf0d3cb539993836958cab500517"
HEADS = {"506": "2837a3a", "500": "7fdcf98", "556": "6b4855a", "510": "bda5bdc", "505": "59cf1d8", "504": "cf54bf0",
         "562": "85ab455", "517": "4395741", "498": "fe653cc", "508": "c7437d4", "511": "cc3a034", "649": "24ce205",
         "653": "43c39a4"}
LEDGERS = {"parts.csv": (["id"], {"phase", "phase_when", "phase_note", "price_status"}),
           "budget-35k/adds.csv": (["add_id"], set()),
           "budget-35k/decisions.csv": (["key", "match", "action"], set())}


def show(commit, path):
    r = subprocess.run(["git", "-C", REPO, "show", f"{commit}:{FT}{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def load(txt, keycols):
    rd = csv.DictReader(io.StringIO(txt, newline=""))
    rows = collections.OrderedDict()
    for r in rd:
        k = "|".join((r.get(c) or "").strip() for c in keycols)
        while k in rows:
            k += "#dup"
        rows[k] = r
    return rows, rd.fieldnames


def next_free(cur, prefix="A"):
    n = max([int(m.group(1)) for k in cur for m in [re.fullmatch(prefix + r"(\d+)", k)] if m] + [0])
    return n + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--order", required=True)
    ap.add_argument("--apply", default="")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "out", "smart")
    os.makedirs(out, exist_ok=True)
    log = []
    for path, (keycols, generated) in LEDGERS.items():
        cur, cols = load(show(B294, path), keycols)
        crlf = "\r\n" in show(B294, path)
        for pr in a.order.split(","):
            head = subprocess.run(["git", "-C", REPO, "rev-parse", HEADS[pr]], capture_output=True, text=True).stdout.strip()
            mb = subprocess.run(["git", "-C", REPO, "merge-base", B294, head], capture_output=True, text=True).stdout.strip()
            bt, ht = show(mb, path), show(head, path)
            if ht is None or bt is None or bt == ht:
                continue
            base, _ = load(bt, keycols)
            br, bcols = load(ht, keycols)
            for c in bcols:
                if c not in cols:
                    cols.append(c)
                    log.append([path, pr, "", c, "column added by the PR", "", "", ""])
            for k, x in br.items():
                b = base.get(k)
                if b is None:  # a row the PR added
                    if k not in cur:
                        cur[k] = dict(x)
                        log.append([path, pr, k, "", "row added", "", (x.get("item") or x.get("cut") or "")[:140], ""])
                    elif {f: v for f, v in cur[k].items() if f not in generated} == {f: v for f, v in x.items() if f not in generated}:
                        pass  # the same row is already there
                    else:
                        if path.endswith("adds.csv"):
                            new = f"A{next_free(cur):02d}"
                            y = dict(x)
                            y["add_id"] = new
                            cur[new] = y
                            log.append([path, pr, k, "add_id", "ID COLLISION: renumbered for the trial",
                                        (cur[k].get("item") or "")[:140], (x.get("item") or "")[:140], new])
                        else:
                            cur[k + f" (PR {pr})"] = dict(x)
                            log.append([path, pr, k, "", "KEY COLLISION: both rows kept; a person merges them",
                                        (cur[k].get("cut") or cur[k].get("item") or "")[:140],
                                        (x.get("cut") or x.get("item") or "")[:140], ""])
                    continue
                c = cur.get(k)
                if c is None:
                    if x != b:
                        log.append([path, pr, k, "", "CONFLICT: PR changed a row that is gone", "", "", ""])
                    continue
                for f in bcols:
                    if f in generated:
                        continue
                    bv, xv, cv = b.get(f) or "", x.get(f) or "", c.get(f) or ""
                    if xv == bv or xv == cv:
                        continue
                    if cv == bv:
                        c[f] = xv
                        log.append([path, pr, k, f, "field changed by the PR", bv[:140], xv[:140], ""])
                    else:
                        log.append([path, pr, k, f, "CONFLICT: both changed this field; accumulated value kept",
                                    cv[:200], xv[:200], ""])
            for k, b in base.items():
                if k not in br and k in cur:
                    if {f: v for f, v in cur[k].items() if f not in generated} == {f: v for f, v in b.items() if f not in generated}:
                        del cur[k]
                        log.append([path, pr, k, "", "row deleted by the PR", (b.get("item") or b.get("cut") or "")[:140], "", ""])
                    else:
                        log.append([path, pr, k, "", "CONFLICT: PR deleted a row that changed since; kept",
                                    "", "", ""])
        dst = os.path.join(out, path.replace("/", "__"))
        with open(dst, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\r\n" if crlf else "\n")
            w.writeheader()
            for r in cur.values():
                w.writerow({c: r.get(c, "") for c in cols})
        if a.apply:
            import shutil
            shutil.copy(dst, os.path.join(a.apply, FT, path))
    with open(os.path.join(here, "out", "smart-merge-log.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["ledger", "pr", "row", "field", "what", "was_or_other_side", "pr_value", "new_id"])
        w.writerows(log)
    c = collections.Counter((r[0], r[4].split(":")[0]) for r in log)
    for k, n in sorted(c.items()):
        print(f"{k[0]:28s} {k[1]:50s} {n}")
    for r in log:
        if r[4].startswith(("CONFLICT", "ID COLLISION", "KEY COLLISION")):
            print(" !", r[0], "PR", r[1], r[2], r[3], "|", r[4], "|", r[5][:90], "||", r[6][:90], "|", r[7])


if __name__ == "__main__":
    main()
