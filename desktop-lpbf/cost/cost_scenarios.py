"""Machine cost under five buying strategies, from the BOM and the two sourcing tables next to this script.

Scenarios
  baseline     bom.csv as it stands (low = cheapest listed option per line, high = premium option)
  used         the big lines bought used or new-surplus (used-options.csv, rows with a `pick`)
  cheaper      McMaster/DigiKey/Thorlabs catalogue parts swapped for same-spec parts from other sources
               (cheaper-equivalents.csv, rows with counted = yes)
  both         used + cheaper; where both offer the same component, the cheaper one wins
  engraver     buy the Monport GT 200 W split MOPA engraver (~$7,500 academic, pulsed only) as a testbed and
               defer the CW optics chain (L1, L2, L3, L5, L6, C1); printed as "phase 0" spend and as the
               eventual total once the CW chain is bought too. Dropped on 2026-12-09 (decisions.md items 22 and 3:
               the engraver route is closed, and its Gztech source is a PRC-made laser, which the funds exclude), so
               it is printed only with --engraver, for the record

How a replacement is applied. Each row of the two CSVs names the component it replaces (`replaces`, e.g.
"G7:3861N11" or "L1:laser") and what that component contributes to the BOM line's low and high totals
(`base_low_usd`, `base_high_usd`; 0 means the component is not in that end of the range). For each component
and each end, the scenario uses min(base, alternative): an alternative never makes a line dearer, and a
BOM option that is already cheaper (e.g. the $60 open-source scan controller at C1's low end) stays.
So the low end of every scenario still contains the BOM's under-spec low options (a marking galvo, OPAL;
until 2026-12-09 also a PRC laser, which decisions.md item 3 took out). The at-spec table, always printed, is the like-for-like comparison: the CW optics chain at the
design's spec (new = the parts the design draws on L1, L3, L5, L6 and C1; used = the used picks) with the cheapest listed
option on every other line. Lead times are not computed here; see ../cost-scenarios.md section 4.

Two checks keep the tables on today's BOM (added 2026-12-05, after the BOM had outgrown both CSVs):
  * a cheaper-equivalents row counts only while the part it replaces is still named in its BOM line (the line's
    candidate text, or the list that rolls up into it: electrical-bom.csv, fasteners.csv, G7's rows of
    mcmaster-parts.csv). Rows that fall out are printed with --dropped;
  * the bases of the components replaced in a line may not add up to more than the line itself, at either end.
    If they do, a base value predates the BOM: the script says which line and exits 1 instead of printing totals.
A used listing with anything but "listed" in its `status` column is never picked.

Re-run (standard library only), from the repo root:
    python desktop-lpbf/cost/cost_scenarios.py            # totals table
    python desktop-lpbf/cost/cost_scenarios.py --lines    # plus every BOM line that changes
    python desktop-lpbf/cost/cost_scenarios.py --at-spec  # plus the CW chain's lines, new vs used, at spec
    python desktop-lpbf/cost/cost_scenarios.py --dropped  # plus the cheaper rows whose part is no longer in its line
"""
import csv
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
BOM = HERE.parent / "bom.csv"
USED = HERE / "used-options.csv"
CHEAP = HERE / "cheaper-equivalents.csv"
ENGRAVER_USD = 7500.0  # Monport GT 200 W split MOPA, academic price reported in the issue thread (not fetched here)
CW_CHAIN = ["L1", "L2", "L3", "L5", "L6", "C1"]


def num(x):
    try:
        return float(str(x).replace(",", "").replace("$", ""))
    except ValueError:
        return None


def read_bom():
    lines = {}
    for r in csv.DictReader(open(BOM)):
        q = float(r["qty"])
        lines[r["id"]] = {"item": r["item"], "low": q * float(r["unit_low_usd"]), "high": q * float(r["unit_high_usd"]),
                          "candidate": r["candidate"]}
    return lines


def bom_corpus(lines, line):
    """Today's part numbers for a BOM line: its candidate text plus the lists that roll up into it."""
    lpbf = HERE.parent
    text = lines[line]["candidate"] if line in lines else ""
    for r in csv.DictReader(open(lpbf / "electrical-bom.csv")):
        if (r.get("bom.csv line (replaces / adds to)") or "").split(" ")[0] == line:
            text += " " + r["part number"]
    if line == "FX":
        text += " " + " ".join(r["part_number"] for r in csv.DictReader(open(lpbf / "fasteners.csv")))
    if line == "G7":  # G7's McMaster subtotal is its mcmaster-parts.csv rows, less the 4277T52 and the 4518K73 it replaced, and
        # since 2026-12-06 less the overflow's KF-40 weld port and centering ring (5786N25, 4518K64: the bin has no KF-40 joint)
        text += " " + " ".join(r["part_number"] for r in csv.DictReader(open(lpbf / "mcmaster-parts.csv"))
                               if r["bom_line"].startswith("G7") and r["part_number"] not in ("4277T52", "4518K73", "5786N25", "4518K64"))
    # P1's low end is its alternative, McMaster 4083N11 ($1,693.76); H1 writes 3869K34 as "3869K35/34"
    return text + {"H1": " 3869K34", "P1": " 4083N11"}.get(line, "")


def read_used():
    """component -> {line, base_low, base_high, low, high}; low/high are None when no listing is picked for that end."""
    comp = {}
    for r in csv.DictReader(open(USED)):
        pick = r["pick"].strip()
        if not pick or not r["replaces"]:
            continue
        if (r.get("status") or "listed").strip().lower() != "listed":
            continue  # ended or sold since it was picked: never counted
        c = comp.setdefault(r["replaces"], {"line": r["bom_line"], "base_low": num(r["base_low_usd"]) or 0.0,
                                            "base_high": num(r["base_high_usd"]) or 0.0, "low": None, "high": None})
        cost = sum(num(r[k]) or 0.0 for k in ("price_usd", "shipping_usd", "extra_usd"))
        for end in ("low", "high"):
            if end in pick:
                c[end] = (c[end] or 0.0) + cost
    return comp


DROPPED = []  # counted cheaper-equivalents rows whose replaced part is no longer in its BOM line


def read_cheaper(lines=None):
    """component -> {line, base_low, base_high, low, high}: the cheapest counted alternative for each component whose
    replaced part is still in today's BOM line (the others go to DROPPED)."""
    comp = {}
    DROPPED.clear()
    if not CHEAP.exists():
        return comp
    for r in csv.DictReader(open(CHEAP)):
        if r.get("counted", "").strip().lower() != "yes":
            continue
        alt = num(r["alt_line_usd"])
        if alt is None:
            continue
        if lines is not None:
            line = r["bom_line"].split(",")[0].strip()
            toks = re.findall(r"\b\d{3,5}[A-Z]\d{1,4}\b|\b[A-Z0-9][A-Z0-9-]{4,}\b", r["base_part"])
            if not toks or not any(t in bom_corpus(lines, line) for t in toks):
                ends = [max(0.0, (num(r[k]) or 0.0) - alt) if (num(r[k]) or 0.0) > 0 else 0.0
                        for k in ("base_low_usd", "base_high_usd")]   # what it saved at each end when it was read
                DROPPED.append((line, r["replaces"], r["base_part"], r["alt_part_number"], ends[0], ends[1]))
                continue
        c = comp.setdefault(r["replaces"], {"line": r["bom_line"], "base_low": num(r["base_low_usd"]) or 0.0,
                                            "base_high": num(r["base_high_usd"]) or 0.0, "low": None, "high": None})
        for end in ("low", "high"):
            c[end] = alt if c[end] is None else min(c[end], alt)
    return comp


def apply(lines, *sources):
    """Return {line: [low, high]} after applying every component replacement in `sources` (min wins)."""
    out = {k: [v["low"], v["high"]] for k, v in lines.items()}
    keys = set().union(*[s.keys() for s in sources])
    for key in keys:
        entries = [s[key] for s in sources if key in s]
        line = entries[0]["line"]
        if line not in out:
            continue
        for i, end in enumerate(("low", "high")):
            base = entries[0]["base_" + end]
            if base <= 0:
                continue  # component not in this end of the BOM range
            alts = [e[end] for e in entries if e[end] is not None]
            if alts:
                out[line][i] += min([base] + alts) - base
    return out


def totals(t):
    return sum(v[0] for v in t.values()), sum(v[1] for v in t.values())


def check_bases(lines, *sources):
    """The components replaced in one line cannot be worth more than the line. Returns the lines where they are."""
    per = {}
    for s in sources:
        for key, c in s.items():
            per.setdefault(c["line"], {}).setdefault(key, c)
    bad = []
    for line, comps in sorted(per.items()):
        if line not in lines:
            continue
        for end in ("low", "high"):
            tot = sum(c["base_" + end] for c in comps.values())
            if tot > lines[line][end] + 0.01:
                bad.append(f"{line} {end}: the replaced components' bases add up to {tot:,.2f}, the line is "
                           f"{lines[line][end]:,.2f} ({', '.join(sorted(comps))})")
    return bad


def main():
    lines = read_bom()
    used, cheap = read_used(), read_cheaper(lines)
    bad = check_bases(lines, used, cheap)
    if bad:
        print("Base values that predate today's bom.csv (fix them in the CSVs):\n  " + "\n  ".join(bad))
        return 1
    n_opt = sum(1 for v in lines.values() if v["low"] == 0 and v["high"] == 0)
    print(f"bom.csv today: {len(lines)} lines, {sum(v['low'] for v in lines.values()):,.2f} - "
          f"{sum(v['high'] for v in lines.values()):,.2f} USD ({n_opt} at $0: options at qty 0 or free)\n")
    sc = {
        "Baseline, all new (bom.csv)": apply(lines),
        "Used majors": apply(lines, used),
        "Cheaper same-spec equivalents": apply(lines, cheap),
        "Both (used majors + cheaper equivalents)": apply(lines, used, cheap),
    }
    base_lo, base_hi = totals(sc["Baseline, all new (bom.csv)"])
    print("| Scenario | Low (USD) | High (USD) | vs baseline low | vs baseline high |")
    print("|---|---:|---:|---:|---:|")
    for name, t in sc.items():
        lo, hi = totals(t)
        print(f"| {name} | {lo:,.0f} | {hi:,.0f} | {lo - base_lo:+,.0f} | {hi - base_hi:+,.0f} |")
    for name in (("Baseline, all new (bom.csv)", "Both (used majors + cheaper equivalents)")
                 if "--engraver" in sys.argv else ()):
        t = sc[name]
        lo, hi = totals(t)
        cw_lo = sum(t[k][0] for k in CW_CHAIN if k in t)
        cw_hi = sum(t[k][1] for k in CW_CHAIN if k in t)
        short = "baseline" if name.startswith("Baseline") else "both"
        print(f"| Engraver testbed first, phase 0 ({short} prices, CW chain deferred) | {lo - cw_lo + ENGRAVER_USD:,.0f} "
              f"| {hi - cw_hi + ENGRAVER_USD:,.0f} | {lo - cw_lo + ENGRAVER_USD - base_lo:+,.0f} | {hi - cw_hi + ENGRAVER_USD - base_hi:+,.0f} |")
        print(f"| Engraver testbed first, then the CW chain ({short} prices) | {lo + ENGRAVER_USD:,.0f} | {hi + ENGRAVER_USD:,.0f} "
              f"| {lo + ENGRAVER_USD - base_lo:+,.0f} | {hi + ENGRAVER_USD - base_hi:+,.0f} |")
    print(f"\nCounted replacements: {len(used)} used-market components, {len(cheap)} cheaper-equivalent components; "
          f"{len(DROPPED)} cheaper rows left out because the part they replace is no longer in its BOM line.")
    if "--dropped" in sys.argv:
        print("\nCheaper rows left out. The saving is what the row gave at each end of its line when it was read; "
              "0 means the alternative cost more than the part.")
        print("\n| Line | Component | Part it replaced | Alternative | Saved, low end (USD) | Saved, high end (USD) |")
        print("|---|---|---|---|---:|---:|")
        for line, key, part, alt_part, lo, hi in DROPPED:
            print(f"| {line} | {key} | {part[:48]} | {alt_part[:40]} | {lo:,.2f} | {hi:,.2f} |")
        never = sum(1 for d in DROPPED if d[4] == 0 and d[5] == 0)
        print(f"\n{len(DROPPED)} rows, {never} of which saved nothing at either end.")

    if "--lines" in sys.argv:
        print("\n| Line | Item | Baseline | Used | Cheaper | Both |")
        print("|---|---|---:|---:|---:|---:|")
        names = list(sc)
        for k, v in lines.items():
            cells = [sc[n][k] for n in names]
            if all(abs(c[0] - cells[0][0]) < 0.005 and abs(c[1] - cells[0][1]) < 0.005 for c in cells):
                continue
            fmt = lambda c: f"{c[0]:,.0f}–{c[1]:,.0f}"
            print(f"| {k} | {v['item'][:48]} | " + " | ".join(fmt(c) for c in cells) + " |")

    # Like-for-like: the CW optics chain at the design's spec. New = what the design draws (AT_SPEC_END picks that end of
    # each line): the IPG laser quote; IPG's affixed collimator, whose price is still to come, so $0 here; SCANLAB's
    # basiCube 20 and RTC6 with its breakout, both placeholders and not quotes; the Thorlabs FTH160-1064 with two spare
    # windows. Until 2026-12-05 this took the high end of every line, which counted L3's fallback expander ($790) and L6's
    # alternative lens ($2,500) and overstated the drawn chain by about $2.0k. Used = the used picks for the same lines
    # without the min() rule (a SCANLAB card, not OPAL), plus whatever part of the line a pick does not replace (the
    # lens's spare windows, the card's breakout).
    AT_SPEC_END = {"L1": "high", "L3": "low", "L5": "high", "L6": "low", "C1": "high"}
    keymap = {"L1": "L1:laser", "L3": "L3:collimator", "L5": "L5:head", "L6": "L6:lens", "C1": "C1:controller"}
    rows, new_chain, used_lo, used_hi = [], 0.0, 0.0, 0.0
    for ln, key in keymap.items():
        end = AT_SPEC_END[ln]
        new = lines[ln][end]
        u = used.get(key)
        if u is None or (u["low"] is None and u["high"] is None):
            ulo = uhi = new                                   # no used pick: the new part stays
        else:
            keep = max(0.0, new - u["base_" + end])           # the part of the line the pick does not replace
            lo = u["low"] if u["low"] is not None else (0.0 if ln == "L3" else u["high"])   # L3: the laser's own collimator
            hi = u["high"] if u["high"] is not None else lo
            ulo, uhi = keep + lo, keep + hi
        rows.append((ln, new, ulo, uhi))
        new_chain += new; used_lo += ulo; used_hi += uhi
    print("\nAt spec: the CW optics chain (L1 laser, L3 collimator, L5 scan head, L6 lens, C1 scan card) at the design's"
          " spec, with the cheapest listed option on every other line.\n")
    print("| Build | CW chain (USD) | Machine total (USD) |")
    print("|---|---:|---:|")
    for name, label, chain in (("Baseline, all new (bom.csv)", "All new (IPG quote, SCANLAB placeholders)", (new_chain, new_chain)),
                               ("Cheaper same-spec equivalents", "All new chain + cheaper equivalents elsewhere", (new_chain, new_chain)),
                               ("Used majors", "Used CW chain + other used majors", (used_lo, used_hi)),
                               ("Both (used majors + cheaper equivalents)", "Used CW chain + used majors + cheaper equivalents", (used_lo, used_hi))):
        t = sc[name]
        rest = totals(t)[0] - sum(t[k][0] for k in CW_CHAIN if k in t)
        c = f"{chain[0]:,.0f}" if chain[0] == chain[1] else f"{chain[0]:,.0f}–{chain[1]:,.0f}"
        m = f"{rest + chain[0]:,.0f}" if chain[0] == chain[1] else f"{rest + chain[0]:,.0f}–{rest + chain[1]:,.0f}"
        print(f"| {label} | {c} | {m} |")
    if "--at-spec" in sys.argv:
        print("\n| CW chain line | New at spec (as drawn) | Used low pick | Used high pick |")
        print("|---|---:|---:|---:|")
        for ln, n, lo, hi in rows:
            print(f"| {ln} | {n:,.0f} | {lo:,.0f} | {hi:,.0f} |")
        print(f"| **Total** | **{new_chain:,.0f}** | **{used_lo:,.0f}** | **{used_hi:,.0f}** |")

    return 0


if __name__ == "__main__":
    sys.exit(main())
