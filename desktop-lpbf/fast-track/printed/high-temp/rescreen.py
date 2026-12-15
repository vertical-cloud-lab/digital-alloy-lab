"""Rescreen of FT-1's 62 pieces (59 made, 3 bought) for printing on the lab's Bambu Lab H2D with high-temperature grades (issue 445).

Starts from the issue 260 study's verdicts (../out/screen.csv, written by ../screen.py) and asks, piece by piece,
whether any of the ways around its six reasons changes the answer:

  R1 heat at the 200 C blocks       nothing printable on the H2D holds a clamp at 200 C: PPS-CF's Tg is 100 C, and
                                    its 235 C HDT at 1.8 MPa is a short ramp test: unchanged, except weakened for
                                    the T3 slot nozzle on its PEEK plate (MK-27a, nozzle rerun)
  R2 scattered 1070 nm light        a clean aluminum-tape or white skin keeps a printed arm at ~60 C mean, 70 C max
                                    (fea_coated.py), under PPS-CF's and PPA-CF's Tg; fouled, 78 / 95 C: weakened
  R3 stiffness at the blade         at 60 C a PPS-CF arm and bracket still let the blade move 13x as far as 6061 and
                                    the first mode falls from 78 to 23 Hz; PPS-GF20 is 17x, taped or bare
                                    (fea_coated.py): unchanged
  R4 the beam enclosure             IEC 60825-4 wants a guard to survive the beam it can see: unchanged
  R5 aluminum powder                conductive and grounded (NFPA 484); H2D-printable ESD grades exist, but the
                                    pieces in powder are $1-23 bent sheet: unchanged in practice
  R6 seals and the argon            PPS-CF takes up 0.05 % water against 1.3-2.6 % for the nylons; FDM still isn't
                                    gas-tight: weakened for non-sealing pieces, unchanged for seals

Then it prices the bill lines that change for PR 436's designs B, K and C (../../../pareto/byu-built/bom/), in
purchase dollars only (BYU time is not counted), and writes:

  out/rescreen.csv, out/rescreen.md      the 62 pieces: the issue 260 verdict, the reasons that still stand, the new one
  out/bill_changes.csv, out/bill_changes.md   the lines that change, low / expected / high, for B, K and C

    python3 desktop-lpbf/fast-track/printed/high-temp/rescreen.py
"""
from __future__ import annotations

import csv
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
PRINTED = HERE.parent
BYU = PRINTED.parent.parent / "pareto" / "byu-built"
OUT = HERE / "out"

REASONS = {
    "R1": "heat at the 200 C blocks",
    "R2": "scattered 1070 nm light",
    "R3": "stiffness or precision",
    "R4": "the beam enclosure (laser guard)",
    "R5": "aluminum powder (conductive, grounded)",
    "R6": "seal or gas-tightness",
}
# what the rescreen found for each reason: "stands" or "weakened" (with the condition)
STATUS = {
    "R1": ("stands", "no H2D grade holds a clamp at 200 C: PPS-CF's Tg is 100 C and printed grades creep above it; "
                     "its HDT, 235 C at 1.8 MPa without annealing, comes from a 2 K/min ramp test"),
    "R2": ("weakened", "a clean aluminum-tape or white skin keeps a printed arm at about 60 C mean, 70 C max "
                       "(fea_coated.py); fouled by process condensate, 78 / 95 C"),
    "R3": ("stands", "at 60 C a PPS-CF arm still lets the blade move 13x as far as 6061 (19 against 1.5 um/N), "
                     "and f1 falls from 78 to 23 Hz; PPS-GF20 is 17x, taped or bare (fea_coated.py)"),
    "R4": ("stands", "a printed polymer can't be a guard for a 400 W beam (IEC 60825-4)"),
    "R5": ("stands", "conductive grades exist, but the pieces in powder are $1-23 bent sheet, so nothing to gain"),
    "R6": ("stands for seals", "PPS-CF's 0.05 % water uptake helps non-sealing pieces; FDM still leaks at a seal"),
}

# Reasons the rescreen weakens for one piece only. Heat: the nozzle rerun (fea_coated.py, MK-27a on its PEEK plate)
# keeps a taped or white body under PPS-CF's HDT (exit face 129-150 C, body up to 158 C, lowest 2 mm 74-107 C), but
# above its 100 C Tg, so heat is weakened for MK-27a, not lifted. MK-11a bolts straight onto the 200 C well block and
# wasn't rerun, nor were the collectors (MK-11b, MK-27c), so heat still stands for them.
WEAKENED_HERE = {"MK-27a": {"R1"}}

# Each piece: (reasons from the issue 260 study, other blockers, new verdict, note). Verdict "unchanged" keeps the
# issue 260 verdict; anything else replaces it.
P = {
    "MK-01": (["R3", "R6"], "306 x 245 deck: flatness under the stage; 0.07 m2 in the argon", "unchanged", ""),
    "MK-02a": (["R4", "R6"], "window seat", "unchanged", ""),
    "MK-02b": (["R4"], "", "unchanged", ""),
    "MK-02c": (["R4"], "takes up to ~340 W of a polished plate's return", "unchanged", ""),
    "MK-02d": (["R4"], "", "unchanged", ""),
    "MK-02e": (["R4"], "", "unchanged", ""),
    "MK-03": (["R1"], "H7 bore", "unchanged", ""),
    "MK-03s": (["R1", "R3"], "~25 MPa clamp at the hot end", "unchanged", ""),
    "MK-04": (["R1"], "", "unchanged", ""),
    "MK-05": (["R1"], "the alloy is melted onto it", "unchanged", ""),
    "MK-06a": (["R6", "R3"], "sliding O-ring seal", "unchanged", ""),
    "MK-06c": (["R6", "R3"], "sliding O-ring seal", "unchanged", ""),
    "MK-06d": (["R6", "R3"], "sliding O-ring seal", "unchanged", ""),
    "MK-07": (["R6"], "two O-ring glands, rough vacuum later", "unchanged", ""),
    "MK-08a": (["R5"], "already $3.74 of bent sheet", "unchanged", ""),
    "MK-08b": (["R5"], "already $2.59 of bent sheet", "unchanged", ""),
    "MK-08c": (["R2", "R5", "R3"], "holds the blade cord at the brightest scatter", "unchanged", ""),
    "MK-08d": (["R3", "R2"], "", "unchanged", "R2 lifts with a skin; R3 stands (rerun at 60 C)"),
    "MK-08e": (["R3", "R2"], "", "unchanged", "as MK-08d"),
    "MK-09a": (["R3"], "gantry mode 61.6 Hz against 60 Hz", "unchanged", ""),
    "MK-09c": (["R3"], "", "unchanged", ""),
    "MK-09d": (["R3"], "", "unchanged", ""),
    "MK-09e": (["R3"], "", "unchanged", ""),
    "MK-09f": (["R3"], "", "unchanged", ""),
    "MK-10a": (["R4"], "the slide's ghosts focus on its wall", "unchanged", ""),
    "MK-10c": (["R4", "R3"], "clamps the lens", "unchanged", ""),
    "MK-11a": (["R2", "R6", "R1"], "spatter on the exit face; the 4 mm slot sets the gas sheet", "unchanged",
               "sits on the 200 C well block, which the nozzle rerun didn't cover, so heat still stands; in B, K "
               "and C it is a $9.31 laser-cut piece, and B and K also buy the redrawn Ø40 nozzle as line GZD40, a "
               "$131.50-248.95 laser-cut stack that isn't among the 62"),
    "MK-11b": (["R2", "R6", "R1"], "swallows fume and spatter", "unchanged",
               "not in the nozzle rerun, so heat still stands; in B, K and C a $7.43 laser-cut piece"),
    "MK-12": (["R5", "R2"], "powder falls on it; $22.68 bent 304", "unchanged", ""),
    "MK-15a": (["R3"], "", "unchanged", ""),
    "MK-15b": (["R3"], "7.5-40x softer printed under the rod's O-ring friction", "unchanged", ""),
    "MK-15c": (["R3"], "the AE sensor needs a metal path", "unchanged", ""),
    "MK-16": (["R5", "R2"], "$1.23 bent sheet", "unchanged", ""),
    "MK-17": ([], "bought", "unchanged", ""),
    "MK-17b": ([], "", "unchanged", "already printed in PC, $0 in B, K and C"),
    "MK-18a": ([], "", "unchanged", "already printed in PC, $0 in B, K and C"),
    "MK-18b": (["R4"], "the anodized target itself", "unchanged", ""),
    "MK-19": (["R4", "R6"], "window seat in the enclosure wall; monitoring, not in B, K or C", "unchanged", ""),
    "MK-20a": ([], "", "unchanged", "already a print; monitoring, deferred in B, K and C"),
    "MK-20c": ([], "", "unchanged", "already a print; monitoring, deferred in B, K and C"),
    "MK-22a": (["R3", "R2"], "photodiode alignment; dichroic leak; monitoring, not in B, K or C", "unchanged", ""),
    "MK-22b": (["R3"], "holds the 400 W collimator: pointing and heat", "unchanged", ""),
    "MK-24": (["R1"], "", "unchanged", ""),
    "MK-24s": (["R1", "R3"], "", "unchanged", ""),
    "MK-25": (["R1"], "", "unchanged", ""),
    "MK-26": (["R1"], "the alloy is melted onto them", "unchanged", ""),
    "MK-27a": (["R2", "R6", "R1"], "spatter; 30 Ø1.5 holes; the slot sets the gas sheet", "unchanged",
               "the nozzle rerun keeps a taped PPS-CF body under its HDT but above its Tg, so heat is weakened, not "
               "lifted; spatter and the gas sheet still rule it out. A printed copy could still serve cold-flow tests"),
    "MK-27b": (["R1"], "197-199 C under the nozzle", "unchanged", ""),
    "MK-27c": (["R2", "R6", "R1"], "takes the fume and spatter", "unchanged",
               "not in the nozzle rerun, so heat still stands"),
    "MK-27d": (["R1"], "", "unchanged", ""),
    "MK-27e": ([], "bought", "unchanged", ""),
    "MK-27f": ([], "bought", "unchanged", ""),
    "MK-28a": (["R5"], "", "unchanged", ""),
    "MK-28b": (["R5"], "", "unchanged", ""),
    "MK-28c": (["R2", "R5", "R3"], "", "unchanged", ""),
    "MK-28d": (["R3", "R2"], "", "unchanged", "R2 lifts with a skin; R3 stands (rerun at 60 C)"),
    "MK-28e": (["R3", "R2"], "", "unchanged", "as MK-28d"),
    "MK-29a": (["R1"], "", "unchanged", ""),
    "MK-29b": (["R1"], "", "unchanged", ""),
    "MK-29c": (["R1"], "", "unchanged", ""),
    "MK-29d": (["R5", "R3"], "sets the 30 mm dose width in the powder", "unchanged", ""),
    "MK-30": (["R5", "R2"], "$1.39 bent sheet", "unchanged", ""),
}

# --------------------------------------------------------------------------------------------------------------------
# Bill lines. Low / high in dollars; "exp" is the midpoint unless a line says otherwise. Negative = saved.
# Each scenario applies to B, K and C alike: the lines named are in all three bills (checked in main()).
# --------------------------------------------------------------------------------------------------------------------
SCENARIOS = {
    "high-temp inside the box": {
        "what": "print PPS-CF pieces inside the box with a reflective skin, where R2 was the deciding reason; the "
                "filament dried on the H2D's own bed (Bambu's drying guide), not annealed",
        "lines": [
            # (bill line, description, low, high, source)
            ("RC-B", "part of the BYU-built recoater stage's $40 of bracket stock (motor plate, idler block) "
                     "printed instead (the carriage adapter stays metal: it sets the blade)", -25.0, -10.0,
             "estimate; ../../../pareto/byu-built/research/stage_parts.csv group A1 prices the brackets at $40"),
            ("new", "PPS-CF filament, one 0.75 kg spool (Bambu Lab)", 0.0, 0.0, "PRICE:Bambu PPS-CF"),
            ("new", "aluminum foil tape and a can of high-temperature white paint", 20.0, 45.0, "estimate"),
            ("new", "M3 heat-set inserts (100)", 8.0, 15.0, "estimate"),
        ],
    },
    "high-temp, annealed in a bought oven": {
        "what": "as above, and annealed (Bambu's TDS: PPS-CF 180-220 C for 6-12 h), in an oven bought for it",
        "lines": [
            ("RC-B", "bracket stock printed instead (as above)", -25.0, -10.0, "estimate"),
            ("new", "PPS-CF filament, one 0.75 kg spool (Bambu Lab)", 0.0, 0.0, "PRICE:Bambu PPS-CF"),
            ("new", "aluminum foil tape and a can of high-temperature white paint", 20.0, 45.0, "estimate"),
            ("new", "M3 heat-set inserts (100)", 8.0, 15.0, "estimate"),
            ("new", "a small forced-air lab oven to 250 C for annealing: none in the inventory", 300.0, 700.0,
             "estimate; ../../../pareto/byu-built/inventory.csv lists no oven"),
        ],
    },
    "ordinary prints outside the box": {
        "what": "not high-temperature: PC or PETG on the H2D where nothing is hot, lit or in powder",
        "lines": [
            ("B4", "laser chocks printed in PC instead of cut 6061 angle (they only stop the chassis sliding)",
             -80.0, -40.0, "the bill's B4 line"),
            ("new", "PC filament for them (~150 g of a 1 kg spool)", 0.0, 0.0, "PRICE:Bambu PC:0.15"),
        ],
    },
    "coupon test now": {
        "what": "the coupons in the README, so a test decides the close calls before anything is committed",
        "lines": [
            ("new", "PPS-CF filament, one 0.75 kg spool (PC and PETG assumed on hand; inventory.csv lists no "
                    "filament)", 0.0, 0.0, "PRICE:Bambu PPS-CF"),
            ("new", "PPS-GF20 filament (gray and glass-filled, to test whether a lighter PPS absorbs less), one "
                    "0.5 kg spool", 0.0, 0.0, "PRICE:Polymaker Fiberon PPS-GF20"),
            ("new", "aluminum foil tape, high-temperature white paint, M3 heat-set inserts", 30.0, 60.0, "estimate"),
            ("new", "a solar power meter (to set a halogen lamp to 1-4 suns, 0.1-0.4 W/cm2) and four type K "
                    "thermocouples", 40.0, 80.0, "estimate"),
            ("new", "a 500 W halogen work light", 20.0, 40.0, "estimate"),
        ],
    },
}


def load_prices():
    """sources/filaments-h2d.csv: each product's sale price (low) and typical price (high), with its store and date"""
    path = HERE / "sources" / "filaments-h2d.csv"
    prices = {}
    def f(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return None
    for r in csv.DictReader(open(path)):
        lo = f(r.get("price_usd"))
        if lo is not None:
            hi = f(r.get("price_typical_usd")) or lo
            prices[r["product"]] = (lo, hi, f(r.get("spool_kg")) or 1.0, r["store"], r["price_date"],
                                    r["product_url"])
    return prices


def price_line(src, prices):
    """a filament line's low / high: "PRICE:<product>[:<fraction of the spool>]" """
    if not src.startswith("PRICE:"):
        return None
    parts = src.split(":")
    name, frac = parts[1], float(parts[2]) if len(parts) > 2 else 1.0
    lo, hi, kg, store, date, url = prices[name]
    return (round(lo * frac, 2), round(hi * frac, 2),
            (f"{store}, {date}: ${lo:.2f} on sale, ${hi:.2f} typical, for {kg:g} kg ({url})" if hi != lo else
             f"{store}, {date}: ${lo:.2f} for {kg:g} kg ({url})")
            + (f"; {frac:g} of a spool" if frac != 1 else ""))


def sd(v, nd=0):
    """signed dollars: +$363, −$54"""
    return f"{'+' if v >= 0 else '−'}${abs(v):,.{nd}f}"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    old = {r["piece"]: r for r in csv.DictReader(open(PRINTED / "out" / "screen.csv"))}
    assert set(old) == set(P), sorted(set(old) ^ set(P))
    rows = []
    for pid, r in sorted(old.items()):
        reasons, other, new, note = P[pid]
        here = WEAKENED_HERE.get(pid, set())
        standing = [k for k in reasons if STATUS[k][0] != "weakened" and k not in here]
        lifted = [k for k in reasons if STATUS[k][0] == "weakened" or k in here]
        verdict = r["verdict"] if new == "unchanged" else new
        rows.append(dict(piece=pid, name=r["name"], state=r["state"], verdict_issue260=r["verdict"],
                         reasons_issue260="; ".join(REASONS[k] for k in reasons) or "-",
                         reasons_weakened="; ".join(REASONS[k] for k in lifted) or "-",
                         reasons_standing="; ".join(REASONS[k] for k in standing) or ("-" if reasons else "none"),
                         other=other, verdict_now=verdict, changed="yes" if verdict != r["verdict"] else "no",
                         note=note))
    with open(OUT / "rescreen.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    flips = [x for x in rows if x["changed"] == "yes"]
    only_r2 = [x for x in rows if x["reasons_weakened"] != "-" and x["reasons_standing"] in ("-", "none")]
    md = ["# Rescreen of the 62 pieces (issue 445)", "",
          "Written by [`rescreen.py`](../rescreen.py) from the issue 260 verdicts ([`../../out/screen.csv`]"
          "(../../out/screen.csv)).", "",
          f"**Verdicts that change: {len(flips)} of {len(rows)}.** Pieces whose only remaining reason was one the "
          f"rescreen weakens: {len(only_r2)}.", "",
          "| Reason (issue 260) | Now | Why |", "|---|---|---|"]
    for k, v in REASONS.items():
        md.append(f"| {k} {v} | {STATUS[k][0]} | {STATUS[k][1]} |")
    md += ["", "| Piece | Issue 260 verdict | Reasons that still stand | Weakened | Other | Verdict now | Note |",
           "|---|---|---|---|---|---|---|"]
    for x in rows:
        md.append(f"| {x['piece']} | {x['verdict_issue260']} | {x['reasons_standing']} | {x['reasons_weakened']} | "
                  f"{x['other']} | **{x['verdict_now']}** | {x['note']} |")
    (OUT / "rescreen.md").write_text("\n".join(md) + "\n")

    # ---- bills ----
    prices = load_prices()
    bills = {}
    for f in sorted((BYU / "bom").glob("*.csv")):
        design = "B" if "L1v2" in f.name else ("C" if "d40_then_t3" in f.name else "K")
        bills[design] = {r["id"]: r for r in csv.DictReader(open(f))}
    expected = {"B": 34847.0, "K": 34034.0, "C": 36947.0}          # ../../../pareto/byu-built/README.md
    out_rows = []
    summary = {}
    for scen, d in SCENARIOS.items():
        lo_t = hi_t = 0.0
        for (line, desc, lo, hi, src) in d["lines"]:
            if src.startswith("PRICE:"):
                lo, hi, src = price_line(src, prices)
            for design, bill in bills.items():
                assert line == "new" or line in bill, (line, design)
            out_rows.append(dict(scenario=scen, line=line, what=desc, low_usd=round(lo, 2), high_usd=round(hi, 2),
                                 expected_usd=round((lo + hi) / 2, 2), source=src))
            lo_t += lo
            hi_t += hi
        summary[scen] = dict(what=d["what"], low=round(lo_t, 2), high=round(hi_t, 2), exp=round((lo_t + hi_t) / 2, 2),
                             **{f"{k}_after": round(v + (lo_t + hi_t) / 2, 0) for k, v in expected.items()})
    with open(OUT / "bill_changes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)
    md = ["# Bill changes for B, K and C (issue 445)", "",
          "Purchases only, as PR 436 counts them (BYU time is not counted). Each scenario is the same for B, K and C: "
          "every line named is in all three bills. Negative is saved. Written by [`rescreen.py`](../rescreen.py).", "",
          "| Scenario | Change, low / expected / high | B after (from $34,847) | K after ($34,034) | C after ($36,947) |",
          "|---|---|---:|---:|---:|"]
    for scen, s in summary.items():
        md.append(f"| {scen}: {s['what']} | {sd(s['low'])} / {sd(s['exp'])} / {sd(s['high'])} | "
                  f"${s['B_after']:,.0f} | ${s['K_after']:,.0f} | ${s['C_after']:,.0f} |")
    md += ["", "| Scenario | Line | What | Low | High | Source |", "|---|---|---|---:|---:|---|"]
    for x in out_rows:
        md.append(f"| {x['scenario']} | {x['line']} | {x['what']} | {sd(x['low_usd'], 2)} | {sd(x['high_usd'], 2)} | "
                  f"{x['source']} |")
    (OUT / "bill_changes.md").write_text("\n".join(md) + "\n")
    (OUT / "rescreen.json").write_text(json.dumps(dict(flips=len(flips), pieces=len(rows), summary=summary),
                                                  indent=1))
    print("\n".join(md[:12]))
    print(f"verdict changes: {len(flips)} of {len(rows)}")


if __name__ == "__main__":
    main()
