"""Check the FT-1 assumptions register (issue 560) and write its summary tables.

    python check_register.py            # check assumptions.csv, write out/summary.md and out/ranked.csv
    python check_register.py --strict   # also fail on warnings (a value missing near its cited line)
    python check_register.py --csv parts/LAS.csv --out /tmp/check-LAS   # check one area's rows on their own

Checks, for every row of assumptions.csv:
  - the columns are the register's, in order, and every id is unique;
  - type, check_status, consequence and confidence take one of their allowed values;
  - every `path:line` in used_in names a file in this checkout with at least that many lines.
Warnings (errors only with --strict): a used_in line on which none of the row's value tokens appear within +-3 lines.

The ranking in out/ranked.csv is a sort, not the audit's judgment: consequence (H, M, L), then confidence (L, M, H),
then check status (mismatch, inconsistent, stale, unverified, bounded, confirmed). The README's ranked lists are the
judgment; they cite rows by id.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "out"

COLUMNS = ["id", "area", "assumption", "value", "units", "conditions", "used_in", "decisions", "stated_source", "type",
           "citation_or_model", "check_status", "check_notes", "open_prs", "flip_threshold", "consequence", "confidence"]
TYPES = {"measured", "published", "vendor", "simulated", "estimate", "unsourced"}
STATUSES = ["mismatch", "inconsistent", "stale", "unverified", "bounded", "confirmed"]
LEVELS = {"H", "M", "L"}
REF = re.compile(r"^(?P<path>[^:|]+?):(?P<line>\d+)(?:-\d+)?$")


def value_tokens(value: str) -> list[str]:
    """Numbers in the value field, as they might be written in a source (e.g. '34,746' and '34746')."""
    toks = re.findall(r"\d[\d,]*(?:\.\d+)?", value)
    out = set()
    for t in toks:
        bare = t.replace(",", "")
        out.add(t)
        out.add(bare)
        whole, _, frac = bare.partition(".")
        if len(whole) > 3:  # '3189.78' is often written '3,189.78' in a source
            out.add(f"{int(whole):,}" + (f".{frac}" if frac else ""))
    return [t for t in out if len(t.replace(",", "").replace(".", "")) >= 2 or t.isdigit()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--csv", default=str(HERE / "assumptions.csv"))
    ap.add_argument("--out", default=str(OUT), help="folder for summary.md, ranked.csv and check-warnings.txt")
    a = ap.parse_args()
    out_dir = Path(a.out)

    errors: list[str] = []
    warnings: list[str] = []
    with open(a.csv, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            errors.append(f"columns are {reader.fieldnames}, expected {COLUMNS}")
            rows = []
        else:
            rows = list(reader)

    seen: set[str] = set()
    cache: dict[Path, list[str]] = {}
    for r in rows:
        rid = r["id"]
        if rid in seen:
            errors.append(f"{rid}: duplicate id")
        seen.add(rid)
        if r["type"] not in TYPES:
            errors.append(f"{rid}: type {r['type']!r} not in {sorted(TYPES)}")
        if r["check_status"] not in STATUSES:
            errors.append(f"{rid}: check_status {r['check_status']!r} not in {STATUSES}")
        for col in ("consequence", "confidence"):
            if r[col] not in LEVELS:
                errors.append(f"{rid}: {col} {r[col]!r} not in H/M/L")
        toks = value_tokens(r["value"])
        for ref in [s.strip() for s in r["used_in"].split("|") if s.strip()]:
            m = REF.match(ref)
            if not m:
                errors.append(f"{rid}: used_in entry {ref!r} is not path:line")
                continue
            p = REPO / m["path"]
            if not p.is_file():
                errors.append(f"{rid}: {m['path']} does not exist in this checkout")
                continue
            if p not in cache:
                cache[p] = p.read_text(encoding="utf-8", errors="replace").splitlines()
            lines = cache[p]
            n = int(m["line"])
            if n < 1 or n > len(lines):
                errors.append(f"{rid}: {m['path']} has {len(lines)} lines, cited line {n}")
                continue
            if toks:
                window = "\n".join(lines[max(0, n - 4): n + 3])
                if not any(t in window for t in toks):
                    warnings.append(f"{rid}: none of {sorted(toks)[:4]} within 3 lines of {ref}")

    out_dir.mkdir(parents=True, exist_ok=True)
    order = {"H": 0, "M": 1, "L": 2}
    conf = {"L": 0, "M": 1, "H": 2}
    ranked = sorted(rows, key=lambda r: (order.get(r["consequence"], 9), conf.get(r["confidence"], 9),
                                         STATUSES.index(r["check_status"]) if r["check_status"] in STATUSES else 9))
    with open(out_dir / "ranked.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rank", "id", "area", "assumption", "value", "units", "consequence", "confidence", "check_status",
                    "type", "flip_threshold"])
        for i, r in enumerate(ranked, 1):
            w.writerow([i, r["id"], r["area"], r["assumption"], r["value"], r["units"], r["consequence"],
                        r["confidence"], r["check_status"], r["type"], r["flip_threshold"]])

    def table(counter: Counter, keys) -> str:
        return " | ".join(f"{k}: {counter.get(k, 0)}" for k in keys)

    by_area = Counter(r["area"] for r in rows)
    lines = ["# Register summary (generated by check_register.py)", "",
             f"- rows: {len(rows)}",
             f"- by area: {', '.join(f'{k} {v}' for k, v in sorted(by_area.items()))}",
             f"- by type: {table(Counter(r['type'] for r in rows), sorted(TYPES))}",
             f"- by check status: {table(Counter(r['check_status'] for r in rows), STATUSES)}",
             f"- by consequence: {table(Counter(r['consequence'] for r in rows), ['H', 'M', 'L'])}",
             f"- by confidence: {table(Counter(r['confidence'] for r in rows), ['H', 'M', 'L'])}",
             f"- high consequence and low confidence: "
             f"{sum(1 for r in rows if r['consequence'] == 'H' and r['confidence'] == 'L')}",
             f"- errors: {len(errors)}; warnings (value not found near a cited line): {len(warnings)}", ""]
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out_dir / "check-warnings.txt").write_text("\n".join(warnings) + ("\n" if warnings else ""), encoding="utf-8")

    for e in errors:
        print("ERROR", e)
    print("\n".join(lines))
    if warnings:
        print(f"{len(warnings)} warnings in {out_dir / 'check-warnings.txt'}")
    return 1 if errors or (a.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
