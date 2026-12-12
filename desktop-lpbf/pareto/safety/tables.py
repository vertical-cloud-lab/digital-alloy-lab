"""Refresh the generated blocks in README.md (between <!-- BEGIN x --> and <!-- END x --> markers).

    python desktop-lpbf/pareto/safety/tables.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gate  # noqa: E402


def as_drawn() -> str:
    r = gate.check(gate.ft1_as_drawn())
    rows = ["| Rule | Why FT-1 as drawn fails | Fix in `baseline()` (option id) |", "|---|---|---|"]
    for a in r["areas"].values():
        for f in a["failed"]:
            rows.append(f"| {f['rule']} | {f['why']} | {gate.BASELINE_FIXES.get(f['rule'], '')} |")
    b = gate.check(gate.baseline())
    rows += ["", f"`baseline()`: **{'PASS' if b['pass'] else 'FAIL'}**. Approvals it still needs (all estimates, weeks "
                 "low / expected / high):", "", "| Need | Who | Weeks | When |", "|---|---|---|---|"]
    for n in b["needs"]:
        rows.append(f"| {n['what']} | {n['who']} | {' / '.join(str(x) for x in n['weeks'])} | "
                    f"{'in parallel with ordering and assembly' if n['when'] == 'parallel' else 'after assembly (in series)'} |")
    aw = b["approval_weeks"]
    rows += ["", f"The longest approval track runs {aw['parallel'][1]} weeks (range {aw['parallel'][0]}–"
                 f"{aw['parallel'][2]}) alongside ordering and assembly; after assembly the steps add "
                 f"{aw['after_assembly'][1]} weeks (range {aw['after_assembly'][0]}–{aw['after_assembly'][2]})."]
    return "\n".join(rows)


def numbers() -> str:
    md = (HERE / "out" / "nhz-300w.md").read_text().splitlines()
    keep, out = False, []
    for line in md:
        if line.startswith("## A."):
            keep = True
        if keep:
            out.append(line.replace("## ", "### "))
    return "\n".join(out).strip()


ROLE_ORDER = {"baseline": 0, "fix": 1, "have": 2, "alt": 3, "other_area": 4}
ROLE_WORD = {"baseline": "FT-1", "fix": "fix", "have": "**have**", "alt": "alt", "other_area": "other area"}


def _money(x: str) -> str:
    v = float(x)
    return "$0" if v == 0 else f"${v:,.0f}"


def options_table() -> str:
    """options.csv by group: FT-1's item, the gate's fix, what CB 154 already has, then the alternatives."""
    import csv
    import json
    rows = list(csv.DictReader(open(HERE / "options.csv", newline="")))
    for r in rows:
        m = json.loads(r["function_metrics"])
        r["_group"], r["_role"] = m["group"], m["role"]
    first = {}
    for i, r in enumerate(rows):
        first.setdefault(r["_group"], i)
    rows.sort(key=lambda r: (first[r["_group"]], ROLE_ORDER[r["_role"]]))
    out = ["| Option | Group | Role | What | Vendor, part | Cost, expected (range) | Lead days, expected (range) | Gate | Price from |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        cost = f"{_money(r['cost_exp_usd'])} ({_money(r['cost_low_usd'])}–{_money(r['cost_high_usd'])})"
        lead = f"{r['lead_days_exp']} ({r['lead_days_low']}–{r['lead_days_high']})"
        src = f"[{r['status']}, {r['read_utc'][:10]}]({r['source_url']})" if r["source_url"] else \
            f"{r['status']}{', ' + r['read_utc'][:10] if r['read_utc'] else ''}"
        gate_word = {"yes": "pass", "no": "**fail**", "na": "n/a"}[r["safety_pass"]]
        out.append(f"| {r['option_id']} | {r['_group']} | {ROLE_WORD[r['_role']]} | {r['description']} | {r['vendor']}: "
                   f"{r['part_numbers']} | {cost} | {lead} | {gate_word} | {src} |")
    return "\n".join(out)


def blocked_table() -> str:
    """Read rows with no usable price: the site blocked the read, hid the price, or sells by quote."""
    import csv
    out = ["| Category | Vendor | Part | Why no price |", "|---|---|---|---|"]
    for name in ("laser", "interlock", "gas_powder", "misc", "rig", "second_pass"):
        if not (HERE / "reads" / f"{name}.csv").exists():
            continue
        for r in csv.DictReader(open(HERE / "reads" / f"{name}.csv", newline="")):
            if r["unit_price_usd"].strip():
                continue
            why = r["read_method"].replace("|", "/")
            if name == "second_pass":       # the reason is in the read itself (discontinued, 403, no price)
                why = f"{r['read_method']}: {r['stock_or_lead_text'] or r['price_text']}".replace("|", "/")
            if "aggregator" in why:
                why = "aggregator: price range only"
            elif why.strip() in ("WebFetch", "WebFetch (rendered)"):
                why = "page read; no price shown"
            out.append(f"| {r['category']} | {r['vendor']} | {r['part_number'] or '(search)'} | {why[:90]} |")
    return "\n".join(out)


def routes() -> str:
    """Approval weeks and weeks to first print for the assembled and bought routes (all estimates)."""
    cases = [
        ("Assembled (FT-1 with the fixes); field evaluation requested after assembly", gate.baseline()),
        ("Assembled; field evaluation booked during procurement",
         gate.with_changes({"powder": {"field_eval_prebooked": True}})),
        ("Bought, listed to UL 2011, Class 1 certified by its maker (interlock PL d, window OD 7 documented)",
         gate.bought_machine("listed", listed_ul2011=True, class1_certified=True, interlock_pl="d", window_od_1070=7.0)),
        ("Bought, not listed, maker documents Class 1, PL d and window OD; field evaluation booked during procurement",
         gate.bought_machine("unlisted, documented", class1_certified=True, interlock_pl="d", window_od_1070=7.0,
                             field_eval_prebooked=True)),
        ("Bought, not listed, nothing documented", gate.bought_machine("unlisted, undocumented")),
    ]
    log = []
    out = ["| Route | Gate | Approvals alongside ordering and assembly, weeks | After assembly, in series, weeks | "
           "First print, weeks, if the build or delivery takes 3 / 4 / 6 weeks |", "|---|---|---|---|---|"]
    fmt = lambda w: "none: fails the gate" if w is None else f"{w[1]:g} ({w[0]:g}–{w[2]:g})"
    for name, d in cases:
        r = gate.check(d)
        aw = r["approval_weeks"]
        verdict = "pass" if r["pass"] else "**fail** " + ", ".join(r["failed_rules"])
        fp = gate.first_print_weeks(d, [3, 4, 6])
        out.append(f"| {name} | {verdict} | {fmt(aw['parallel'])} | {fmt(aw['after_assembly'])} | {fmt(fp)} |")
        log.append({"route": name, "pass": r["pass"], "failed_rules": r["failed_rules"],
                    "approval_weeks": {k: aw[k] for k in ("parallel", "after_assembly")},
                    "first_print_weeks_if_build_3_4_6": fp, "needs": [n.get("variant", n["key"]) for n in r["needs"]]})
    import json
    with open(HERE / "out" / "routes.json", "w") as fh:
        json.dump({"gate_version": gate.GATE_VERSION, "note": "all weeks are estimates; holidays not counted; "
                   "first_print_weeks is null for a route that fails the gate (gate 1.6)",
                   "routes": log}, fh, indent=1)
    return "\n".join(out)


def chambers() -> str:
    """The chamber run's architectures through the gate (siblings.py; also writes out/sibling-chamber-gate.json)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("safety_siblings", HERE / "siblings.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.main()
    return mod.table()


BLOCKS = {"rules": gate.rules_markdown, "asdrawn": as_drawn, "numbers": numbers, "options": options_table,
          "blocked": blocked_table, "routes": routes, "chambers": chambers}


def main():
    p = HERE / "README.md"
    s = p.read_text()
    for name, fn in BLOCKS.items():
        pat = re.compile(rf"(<!-- BEGIN {name} -->\n).*?(<!-- END {name} -->)", re.S)
        if not pat.search(s):
            raise SystemExit(f"README.md has no {name} block")
        s = pat.sub(lambda m: m.group(1) + fn() + "\n" + m.group(2), s)
    p.write_text(s)
    print("README.md blocks refreshed:", ", ".join(BLOCKS))


if __name__ == "__main__":
    main()
