"""Write the generated blocks of custom-ded/pareto/subsystems/README.md from the six studies (issue 522).

    python custom-ded/pareto/subsystems/rerun/rerun.py     # first: the fast-track re-run (about 2-3 minutes)
    python custom-ded/pareto/subsystems/rollup.py          # then: the tables in the README, from pick.json files

Reads each study's pick.json and options.csv, and rerun/out/*.json. Rewrites only the text between
<!-- BEGIN name --> and <!-- END name --> markers in README.md; the prose around them is written by hand.
"""
import csv, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDIES = [("heat-source", "Heat source"), ("feeders", "Feeders"), ("atmosphere", "Atmosphere"),
           ("motion", "Motion"), ("monitoring", "Melt-pool monitoring and height control"),
           ("controls", "Controls and interlocks")]


def money(x, signed=False):
    if x is None or x == "":
        return "-"
    v = round(float(x) / 500) * 500 if abs(float(x)) >= 1000 else round(float(x))
    s = f"${abs(v):,.0f}"
    if signed:
        return ("+" if v > 0 else "−" if v < 0 else "±") + s
    return s


def load(name):
    p = HERE / name / "pick.json"
    return json.loads(p.read_text()) if p.exists() else None


def n_options(name):
    p = HERE / name / "options.csv"
    if not p.exists():
        return 0, 0
    rows = list(csv.DictReader(p.open()))
    live = sum(1 for r in rows if "2026-12-17" in (r.get("read_utc") or ""))
    return len(rows), live


def verdict_table():
    out = ["| Subsystem | Fast track assumed | Verdict | Pick for CuDED-1 | Pick, expected (low-high) | Change against the fast track, expected | Options (read live today) |",
           "|---|---|---|---|---|---|---|"]
    for slug, title in STUDIES:
        pk = load(slug)
        n, live = n_options(slug)
        if not pk:
            out.append(f"| [{title}]({slug}/README.md) | - | not done | - | - | - | {n} ({live}) |")
            continue
        fa, p = pk.get("fast_track_assumption", {}), pk.get("pick", {})
        fa_rows = ", ".join(f"`{r}`" for r in fa.get("rows", [])) or "none"
        pk_rows = ", ".join(f"`{r}`" for r in p.get("rows", []))
        rng = f"{money(p.get('cost_expected'))} ({money(p.get('cost_low'))}-{money(p.get('cost_high'))})"
        out.append(f"| [{title}]({slug}/README.md) | {fa_rows} at {money(fa.get('cost_expected'))} | "
                   f"**{pk.get('verdict', '-')}** | {pk_rows} | {rng} | "
                   f"{money(pk.get('delta_vs_fast_track_expected_usd'), signed=True)} | {n} ({live}) |")
    return "\n".join(out)


def why_list():
    out = []
    for slug, title in STUDIES:
        pk = load(slug)
        if not pk:
            continue
        out.append(f"- **{title}: {pk.get('verdict', '-')}.** {pk.get('verdict_why', '').strip()} "
                   f"Pick: {pk.get('pick', {}).get('why', '').strip()} ([README]({slug}/README.md))")
    return "\n".join(out)


def bom_table():
    out = ["| Study | BOM line | Change | Old | New | Source |", "|---|---|---|---|---|---|"]
    k = 0
    for slug, title in STUDIES:
        pk = load(slug) or {}
        for b in pk.get("bom_changes") or []:
            k += 1
            cells = [title, b.get("line", ""), b.get("change", ""), b.get("old", ""), b.get("new", ""),
                     b.get("source", "")]
            out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in cells) + " |")
    return "\n".join(out) if k else "No study proposed a BOM change yet."


def questions():
    out = []
    for slug, title in STUDIES:
        pk = load(slug) or {}
        qs = pk.get("open_questions") or []
        if qs:
            out.append(f"- **{title}**")
            out += [f"  - {q}" for q in qs]
    return "\n".join(out) or "None yet."


def rerun_block():
    p = HERE / "rerun" / "out" / "rerun.md"
    if not p.exists():
        return "Not run yet: `python custom-ded/pareto/subsystems/rerun/rerun.py`."
    lines = p.read_text().splitlines()
    tab = [l for l in lines if l.startswith("|")]
    return "\n".join(tab)


def replace_block(text, name, body):
    pat = re.compile(rf"(<!-- BEGIN {name} -->\n).*?(<!-- END {name} -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"README has no {name} markers")
    return pat.sub(lambda m: m.group(1) + body.rstrip("\n") + "\n" + m.group(2), text)


def main():
    readme = HERE / "README.md"
    t = readme.read_text()
    for name, fn in [("verdicts", verdict_table), ("why", why_list), ("bom", bom_table),
                     ("questions", questions), ("rerun", rerun_block)]:
        if f"<!-- BEGIN {name} -->" in t:
            t = replace_block(t, name, fn())
    readme.write_text(t)
    print("README blocks written")


if __name__ == "__main__":
    main()
