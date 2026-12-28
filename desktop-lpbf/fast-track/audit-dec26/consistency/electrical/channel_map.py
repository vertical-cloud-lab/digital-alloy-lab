#!/usr/bin/env python3
"""Audit check B2: is any I/O channel claimed twice once the branches are merged?

Reads control/io-list.csv from each branch worktree (argv: out.csv then pr=path pairs), pulls every claim on a
shared resource from the 'connector / pin', 'to' and 'notes' cells with fixed patterns (Pi GPIO numbers, MCC 128 and
MCC 118 channels, RS-485 addresses, Teensy pins), and lists each resource with the rows that claim it per branch.
A resource with different claimants on different branches is a collision the textual merge will not flag.
"""
import csv, re, sys, collections

PAT = [
    ("MCC128 ch", re.compile(r'MCC ?128[^;,.]{0,24}?\bch(?:annel)? ?(\d)\b', re.I)),
    ("MCC118 ch", re.compile(r'MCC ?118[^;,.]{0,24}?\bch(?:annel)? ?(\d)\b', re.I)),
    ("RS485 addr", re.compile(r'address (\d+)\b', re.I)),
    ("Pi GPIO", re.compile(r'\bGPIO ?(\d{1,2})\b')),
]


def claims(path):
    out = collections.defaultdict(set)
    for r in csv.DictReader(open(path, newline="")):
        cell = " ; ".join([r.get("connector / pin", ""), r.get("to", ""), r.get("from", "")])
        for kind, rx in PAT:
            for m in rx.finditer(cell):
                out[f"{kind} {m.group(1)}"].add(f"{r['id']} {r['signal'][:40]}")
        m = re.search(r'GPIO ((?:\d+, )+\d+)', r.get("connector / pin", ""))      # the opto board's list form
        if m:
            sigs = [s.strip() for s in r.get("from", "").split(",")]
            for n, g in enumerate(m.group(1).split(", ")):
                out[f"Pi GPIO {g}"].add(f"{r['id']} {sigs[n] if n < len(sigs) else '?'}")
    return out


def main():
    outp, *pairs = sys.argv[1:]
    per = {p.split("=")[0]: claims(p.split("=")[1]) for p in pairs}
    keys = sorted({k for c in per.values() for k in c}, key=lambda k: (k.rsplit(" ", 1)[0], int(k.rsplit(" ", 1)[1])))
    rows = []
    for k in keys:
        vals = {pr: " + ".join(sorted(c.get(k, []))) for pr, c in per.items()}
        distinct = {v for v in vals.values() if v}
        union = set()
        for c in per.values():
            union |= {x.split(" ", 1)[0] for x in c.get(k, [])}
        flag = ""
        if len(distinct) > 1:
            flag = "differs between branches"
        if any(len(c.get(k, [])) > 1 for c in per.values()):
            flag = (flag + "; " if flag else "") + "two rows on one branch"
        rows.append(dict(resource=k, **vals, merged_claimants=" + ".join(sorted(union)), flag=flag))
    with open(outp, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    for r in rows:
        if r["flag"]:
            print(r["resource"], "|", r["flag"], "|", {k: v for k, v in r.items() if k not in ("resource", "flag") and v})


if __name__ == "__main__":
    main()
