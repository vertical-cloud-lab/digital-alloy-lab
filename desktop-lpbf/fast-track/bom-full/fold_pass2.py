#!/usr/bin/env python3
"""Fold the second vendor pass (2026-12-17) into the line files.

    python fold_pass2.py [--dry-run]

out/pass2-todo.csv is the list of bought rows that had no exact part number or no link when the pass started
(bom-full.csv at that time); out/pass2-proposals.csv is what the pass read for each, through the lab Pi's browser
(vendor_read.py, every page logged in reads.csv): `exact` (the part as specified), `substitute` (the closest the
vendor sells, with the difference in `note`) or `not found`. Each exact or substitute proposal updates every line
whose merge key (bom_full.key_of) matched the row: vendor, part number, link, packs and price, price source and
date; a substitute also says what changed in `notes`. Running it again changes nothing.

OVERRIDES hold the calls a person made reading the proposals: a cut-to-length minimum (so no per-foot price below
it), packs given in another unit than the line's, and proposals not taken.
"""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

import bom_full as BF
import lines as L

HERE = Path(__file__).resolve().parent
TAG = "Pass 2 (2026-12-17)"

# bom_id (pass-2 numbering) -> changes to the proposal, or "skip: why"
OVERRIDES: dict[str, dict | str] = {
    "B0043": {"alt_pack_qty": "", "alt_pack_usd": "", "why": "20 ft minimum cut"},
    "B0044": {"alt_pack_qty": "", "alt_pack_usd": "", "why": "30 ft minimum cut"},
    "B0393": {"alt_pack_qty": "", "alt_pack_usd": "", "why": "20 ft minimum cut"},
    "B0394": {"alt_pack_qty": "", "alt_pack_usd": "", "why": "20 ft minimum cut"},
    "B0395": {"alt_pack_qty": "", "alt_pack_usd": "", "why": "20 ft minimum cut"},
    "B0009": {"url": "https://boltdepot.com/Product-Details?product=4412", "why": ""},
    "B0359": {"pack_qty": "1.8288", "why": "one 6 ft length = 1.829 m"},
    "B0360": {"pack_qty": "1.8288", "why": "one 6 ft length = 1.829 m"},
    "B0145": {"pack_qty": "12.192", "alt_pack_qty": "60.96", "why": "10 sticks of 4 ft = 12.19 m; the 200 ft spool = 60.96 m"},
    "B0331": {"pack_qty": "1", "why": "one 65 ft coil covers the 10 ft line"},
    "B0479": {"alt_pack_qty": "", "alt_pack_usd": "", "why": "the $39 break applies only to larger orders"},
    "B0503": "skip: BeePlastic's selector offers only 100 x 100 mm squares, too short for MK-27b and MK-27d (135 mm "
             "long); the estimate stays until a 150 mm sheet is found",
    "B0144": "skip: AutomationDirect sells this sleeving only in 164 and 325 ft coils ($212-246) for 2.6 m; "
             "the estimate stays, buy a short length elsewhere",
    # third batch (Fastenal and AutomationDirect, 04:30-05:15Z), read by the retry run: Fastenal sells these by the
    # package, so the package is the pack and its per-piece price is not a second way to buy
    "B0042": {"pack_qty": "200", "pack_usd": "51.20", "alt_pack_qty": "", "alt_pack_usd": "",
              "why": "Fastenal sells it only by the package of 200 ($51.20)"},
    "B0047": {"pack_qty": "25", "pack_usd": "27.00", "alt_pack_qty": "", "alt_pack_usd": "",
              "why": "sold by the package of 25 ($27.00)"},
    "B0139": {"pack_qty": "50", "pack_usd": "35.62", "alt_pack_qty": "", "alt_pack_usd": "",
              "why": "sold by the package of 50 ($35.62)"},
    "B0197": {"pack_qty": "200", "pack_usd": "44.00", "alt_pack_qty": "", "alt_pack_usd": "",
              "why": "sold by the package of 200 at $0.22 each; the package price is computed, not read"},
    "B0229": {"alt_pack_qty": "", "alt_pack_usd": "", "why": "the 100-pack price read is the longer-grip SSB3-4S's"},
    "B0230": {"pack_qty": "100", "pack_usd": "8.00", "alt_pack_qty": "", "alt_pack_usd": "",
              "why": "sold by the package of 100 ($8.00)"},
    "B0243": {"pack_qty": "10", "pack_usd": "48.20", "alt_pack_qty": "", "alt_pack_usd": "",
              "why": "sold by the package of 10 ($48.20); Fastenal's single-piece listing 99131481 is $19.11"},
    "B0084": "skip: the only 6 x 4 mm polyurethane tube read is Fastenal's 100 m roll ($220.97) for the line's 5.8 m, "
             "and AutomationDirect's NITRA tube is 1/4 in., which doesn't hold in 6 mm push-in fittings; the 20 m "
             "estimate stays until a short metric coil is read",
    "B0236": "skip: Fastenal 924717751 (brass, 1/2 NPT, $24.42) doesn't state a pressure rating, and this coupling sits "
             "on the cylinder side at up to 3000 psig; the estimate stays until a coupling rated for it is read",
    "B0295": "skip: Fastenal 924716777 is 1/4 in. PTFE with a 0.031 in. wall (not the row's 0.047 in.) and costs "
             "$165.69 for 25 ft against the line's 38 in.; the Pexco estimate stays",
    "B0314": "skip: the only switch read, ProSense FSD75-AP-6H ($228), has 3/4 NPT ports and trips at 0.26 GPM or "
             "more, likely above the aperture's cooling flow; the estimate stays until the head's flow is known",
}
# glands that ship with their locknut: the separate locknut lines become part of the gland
NUT_INCLUDED = {"B0355": "B0349", "B0356": "B0350", "B0357": "B0351"}


ALIAS = {"MSC Direct": "MSC Industrial Supply", "MSC": "MSC Industrial Supply", "McMaster": "McMaster-Carr"}


def vendor_of(v: str) -> tuple[str, str]:
    """'AutomationDirect (Lapp OLFLEX 190)' -> ('AutomationDirect', 'Lapp OLFLEX 190'): the seller, as the other
    lines name it, and the maker."""
    m = re.match(r"\s*([^(]+?)\s*\((.*)\)\s*$", v)
    seller, maker = (m.group(1), m.group(2)) if m else (v.strip(), "")
    return ALIAS.get(seller, seller), maker


def site(url: str) -> str:
    u = url.split("//")[-1].split("/")[0]
    return u[4:] if u.startswith("www.") else u


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    todo = {r["bom_id"]: r for r in csv.DictReader(open(HERE / "out/pass2-todo.csv", newline=""))}
    props = list(csv.DictReader(open(HERE / "out/pass2-proposals.csv", newline="")))
    if (HERE / "out/pass2-runner.csv").exists():   # rows read straight from the runner (sites that answer it)
        runner = list(csv.DictReader(open(HERE / "out/pass2-runner.csv", newline="")))
        ids = {r["bom_id"] for r in runner}
        props = [p for p in props if p["bom_id"] not in ids] + runner
    by_key = {}
    for p in props:
        t = todo.get(p["bom_id"])
        if t is None or p["confidence"] not in ("exact", "substitute"):
            continue
        if not (p["vendor"] and p["part_number"] and p["url"] and p["pack_usd"]):
            continue
        by_key[BF.key_of(t)] = (p, t)
    # lines already folded (a re-run): their key is now the proposal's vendor and part number
    folded = {}
    for p, t in by_key.values():
        for v in (p["vendor"], vendor_of(p["vendor"])[0]):
            folded[BF.key_of({"vendor": v, "part_number": p["part_number"]})] = (p, t)
    files = sorted(L.LINES.glob("*.csv"))
    files = [f for f in files if not f.name.endswith("-holes.csv")]
    changed, skipped, seen = 0, [], set()
    for f in files:
        with open(f, newline="", encoding="utf-8") as fh:
            rd = csv.DictReader(fh)
            fields, rows = rd.fieldnames, list(rd)
        dirty = False
        for r in rows:
            hit = by_key.get(BF.key_of(r))
            if hit is None and TAG in r.get("notes", ""):
                hit = folded.get(BF.key_of(r))
            if hit is None:
                continue
            p, t = hit
            bid = p["bom_id"]
            seen.add(bid)
            ov = OVERRIDES.get(bid, {})
            if isinstance(ov, str):
                if TAG not in r.get("notes", ""):
                    r["notes"] = (r.get("notes", "") + f" {TAG}: {ov[6:]}.").strip()
                    dirty = True
                skipped.append((bid, ov))
                continue
            new = {k: p[k] for k in ("vendor", "part_number", "url", "pack_qty", "pack_usd", "alt_pack_qty", "alt_pack_usd")}
            new["vendor"], maker = vendor_of(p["vendor"])
            new.update({k: v for k, v in ov.items() if k != "why"})
            new["price_source"] = f"reads.csv {site(p['url'])} 2026-12-17 (pass 2: {p['page_title'][:70]})"
            new["price_read_utc"] = p["read_utc"]
            for k, v in new.items():
                if r.get(k, "") != v:
                    r[k] = v
                    dirty = True
            note = p["note"].strip().rstrip(".")
            if ov.get("why"):
                note += f"; {ov['why']}"
            label = "substitute" if p["confidence"] == "substitute" else "read"
            if label == "substitute":
                first = re.split(r";|\(", p["note"], maxsplit=1)[0].strip().rstrip(".,: ")
                maker = re.sub(r"\s*\(?substitute for [^)]*\)?", "", maker).strip(" ()")
                tag = (f"[substitute: {new['vendor']} {p['part_number']}" + (f" ({maker})" if maker else "")
                       + (f", {first[:100]}" if first else "") + "]")
                base = re.sub(r" \[substitute: [^\]]*\]$", "", r.get("description", ""))
                if r.get("description") != f"{base} {tag}":
                    r["description"] = f"{base} {tag}"
                    dirty = True
            if TAG not in r.get("notes", ""):
                r["notes"] = (r.get("notes", "") + f" {TAG}, {label}: {note}.").strip()
                dirty = True
            if bid in NUT_INCLUDED and r.get("count_from") != "part-of":
                r["count_from"] = "part-of"
                r["notes"] += " The glands as ordered include their locknut, so this line only claims the drawn nut."
                dirty = True
            changed += 1
        if dirty and not a.dry_run:
            with open(f, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=fields)
                w.writeheader()
                w.writerows(rows)
    missing = sorted(set(p["bom_id"] for p, _ in by_key.values()) - seen)
    print(f"{len(by_key)} proposals to fold; {changed} lines updated; skipped {len(skipped)}; no line found for {missing}")


if __name__ == "__main__":
    main()
