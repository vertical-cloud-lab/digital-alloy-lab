"""Schedule, critical path, totals and Gantt figures from qualification/cross-field/test_matrix.csv.

    python qualification/cross-field/plan.py

Adapted from the aerospace wave's qualification/plan.py (DAL issue 572, PR 590): the same scheduling, the same
outputs and the same figure styles, with this wave's six parts and gate meanings.

Reads test_matrix.csv (made by build_matrix.py) and writes:
  schedule.csv  start and end day of each row in the low, mid and high cases, and whether it is on the
                critical path
  summary.csv   per part: total cost, total calendar time (critical path), BYU share, critical path
  gates.csv     per part and gate (G1-G5): the day the gate is reached and the cost spent to reach it
  figures/gantt_<part_id>.png, figures/overview.png, figures/who_runs_it.png

Scheduling is a plain forward pass: a row starts when every row in its depends_on has finished, and
rows run in parallel otherwise (unlimited lab capacity, no funding gaps). The low case uses days_low
everywhere, the high case days_high, and the mid case the midpoint of the two, so the low and high
cases bracket the calendar time; none of the three is a probability. Costs add up over all rows.
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FixedLocator, NullLocator  # noqa: E402

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
CASES = ("low", "mid", "high")

# Categorical slots 1-3 of the reference palette (validated together; contrast relief is the row labels
# and the CSV table). Text stays in the ink colors.
LEVEL_COLOR = {"material": "#257de0", "process": "#f47230", "part": "#00b894"}
INK, INK2, GRID, AXIS, SURFACE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
WHO_COLOR = {"BYU": "#1757ac", "BYU+outside": "#84b9f3", "outside": "#c2c2c2"}  # one hue, dark = in-house
WHO_LABEL = {"BYU": "BYU", "BYU+outside": "BYU + outside", "outside": "outside"}
NAMES = {
    "E1-h2-burner": "hydrogen-ready premix burner tip; stand-in: Stuttgart micro-injector (IN718)",
    "I1-interbody-cage": "porous titanium interbody fusion cage; stand-in: Stryker Tritanium PL (Ti-6Al-4V)",
    "E2-cooled-vane": "cooled first-stage vane; stand-in: Siemens SGT-800 vane 1 (nickel superalloy)",
    "N2-irradiation-capsule": "irradiation-test capsule; stand-in: ORNL LPBF 316H HFIR rabbit",
    "I3-patient-specific": "patient-specific implant; stand-in: KLS Martin IPS mandible plate (Ti-6Al-4V)",
    "N1-debris-filter": "debris-filtering bottom nozzle; stand-in: Westinghouse AMBN (IN718)",
}
GATES = {
    "G1": "feedstock accepted",
    "G2": "process locked (machine or line, parameters, heat treatment, cleaning)",
    "G3": "design values in hand",
    "G4": "part qualified (qualification-article tests passed)",
    "G5": "approved for service (FDA clearance; experiment authorization and first irradiation; lead use; OEM release)",
}
GATE_SHORT = {"G2": "G2 process locked", "G3": "G3 design values", "G4": "G4 part qualified", "G5": "G5 approved for service"}
# What "approved for service" (G5) means for each part, for gates.csv.
G5_ACT = {
    "E1-h2-burner": "approved for service (OEM release after engine and field validation)",
    "I1-interbody-cage": "approved for service (FDA 510(k) clearance)",
    "E2-cooled-vane": "approved for service (OEM release after engine and field validation; long rupture tests run on)",
    "N2-irradiation-capsule": "approved for service (experiment authorization, first irradiation, PIE and acceptance for routine use)",
    "I3-patient-specific": "approved for service (FDA 510(k) clearance, then each patient's device released)",
    "N1-debris-filter": "approved for service (50.59 evaluation, lead use assemblies and region-reload review)",
}


def load():
    rows = list(csv.DictReader(open(HERE / "test_matrix.csv")))
    for r in rows:
        r["deps"] = [d.strip() for d in r["depends_on"].split(";") if d.strip()]
        for key in ("cost_low_usd", "cost_high_usd", "days_low", "days_high"):
            r[key] = float(r[key])
        r["days_mid"] = (r["days_low"] + r["days_high"]) / 2
        r["cost_mid_usd"] = (r["cost_low_usd"] + r["cost_high_usd"]) / 2
    return rows


def schedule(rows):
    """Forward pass per case; returns {row_id: {start_<case>, end_<case>}}."""
    by_id = {r["row_id"]: r for r in rows}
    out = {}

    def finish(rid, case):
        key = f"end_{case}"
        if rid in out and key in out[rid]:
            return out[rid][key]
        r = by_id[rid]
        start = max((finish(d, case) for d in r["deps"]), default=0.0)
        out.setdefault(rid, {})[f"start_{case}"] = start
        out[rid][key] = start + r[f"days_{case}"]
        return out[rid][key]

    for case in CASES:
        for rid in by_id:
            finish(rid, case)
    return out


def critical_path(rows, sched, case):
    by_id = {r["row_id"]: r for r in rows}
    last = max(rows, key=lambda r: sched[r["row_id"]][f"end_{case}"])
    path = [last["row_id"]]
    while by_id[path[-1]]["deps"]:
        deps = by_id[path[-1]]["deps"]
        path.append(max(deps, key=lambda d: sched[d][f"end_{case}"]))
    return list(reversed(path))


def money(x, tex=True):
    """Compact dollars; escaped for matplotlib so $...$ is not read as math."""
    if x >= 1e6:
        v = f"{x / 1e6:.1f}M"
    elif x >= 1e4:
        v = f"{x / 1e3:.0f}k"
    else:
        v = f"{x / 1e3:.1f}k"
    return (r"\$" if tex else "$") + v


def gate_days(rows, sched, case):
    out = {}
    for g in GATES:
        members = [r for r in rows if r["gate"] <= g]
        if members:
            out[g] = max(sched[r["row_id"]][f"end_{case}"] for r in members)
    return out


def style_axis(a):
    a.grid(axis="x", color=GRID, linewidth=0.6)
    a.set_axisbelow(True)
    for side in ("top", "right", "left"):
        a.spines[side].set_visible(False)
    a.spines["bottom"].set_color(AXIS)
    a.tick_params(axis="x", labelsize=8, colors=INK2)
    a.tick_params(axis="y", length=0)


def gantt(part, rows, sched, crit, totals):
    rows = sorted(rows, key=lambda r: (sched[r["row_id"]]["start_mid"], sched[r["row_id"]]["end_mid"], r["row_id"]))
    n = len(rows)
    by_id = {r["row_id"]: r for r in rows}
    long_ids = {r["row_id"] for r in rows if r["days_mid"] > 300}

    def downstream(rid):
        return any(d in long_ids or downstream(d) for d in by_id[rid]["deps"])

    main = [r for r in rows if r["row_id"] not in long_ids and not downstream(r["row_id"])]
    x_main = max(sched[r["row_id"]]["end_mid"] for r in main) * 1.06
    x_all = max(sched[r["row_id"]]["end_mid"] for r in rows) * 1.03
    broken = x_all > 1.5 * x_main
    height_in = 0.3 * n + 2.4
    fig = plt.figure(figsize=(14, height_in), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    if broken:
        gs = fig.add_gridspec(1, 2, width_ratios=[4.3, 1.2], wspace=0.05)
        ax = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1], sharey=ax)
        axes = [(ax, 0, x_main), (ax2, x_main + (x_all - x_main) * 0.0, x_all)]
        tail_start = min(sched[r]["start_mid"] for r in long_ids)
        axes[1] = (ax2, max(x_main, tail_start - 30), x_all)
    else:
        ax = fig.add_subplot(111)
        ax2 = None
        axes = [(ax, 0, x_main)]
    gdays = gate_days(rows, sched, "mid")
    for a, x0, x1 in axes:
        for i, r in enumerate(rows):
            sc = sched[r["row_id"]]
            y = n - 1 - i
            on_crit = r["row_id"] in crit
            a.barh(y, max(sc["end_mid"] - sc["start_mid"], 0.8), left=sc["start_mid"], height=0.62,
                   color=LEVEL_COLOR[r["level"]], edgecolor=INK if on_crit else SURFACE,
                   linewidth=1.3 if on_crit else 0.6)
        for g, d in gdays.items():
            if g == "G1" or not (x0 <= d <= x1):
                continue
            a.axvline(d, color=INK2, linewidth=0.8, linestyle=(0, (4, 3)), zorder=0.5)
        a.set_xlim(x0, x1)
        style_axis(a)
    # gate labels above the bars, one line per gate (G2 lowest), so they never collide
    placed = []
    for g in ("G2", "G3", "G4", "G5"):
        d = gdays.get(g)
        if d is None:
            continue
        target = next(((a, x0, x1) for a, x0, x1 in axes if x0 <= d <= x1), None)
        if target is None:
            continue
        a, x0, x1 = target
        frac = (d - x0) / (x1 - x0)
        level = len(placed)
        placed.append((a, frac, level))
        a.text(d, n - 0.45 + 0.55 * level, f" {GATE_SHORT[g]}, day {d:,.0f} ", fontsize=7, color=INK2,
               ha="right" if frac > 0.6 else "left", va="bottom")
    top_pad = 0.55 * (1 + max((lv for _, _, lv in placed), default=0))
    last = axes[-1][0]
    for i, r in enumerate(rows):
        last.text(1.01, n - 1 - i,
                  f"{WHO_LABEL[r['byu_or_outside']]}  ·  {money(r['cost_low_usd'])}-{money(r['cost_high_usd'])}"
                  f"  ·  {r['days_low']:.0f}-{r['days_high']:.0f} d",
                  transform=last.get_yaxis_transform(), va="center", ha="left", fontsize=7.2, color=INK2)
    labels = []
    for r in rows:
        t = r["test"]
        t = t if len(t) <= 66 else t[:64].rstrip(" ,;:(") + "..."
        labels.append(f"{r['row_id']}  {t}")
    ax.set_yticks(range(n - 1, -1, -1))
    ax.set_yticklabels(labels, fontsize=7.4, color=INK)
    for lab, r in zip(ax.get_yticklabels(), rows):
        if r["row_id"] in crit:
            lab.set_fontweight("bold")
    ax.set_ylim(-0.7, n - 0.4 + top_pad)
    if ax2 is not None:
        plt.setp(ax2.get_yticklabels(), visible=False)
        ax2.spines["left"].set_visible(True)
        ax2.spines["left"].set_color(AXIS)
        ax2.spines["left"].set_linestyle((0, (3, 3)))
        ax2.set_xlabel("axis broken: long tests, lead use or field validation", fontsize=7.5, color=INK2)
    ax.set_xlabel("days from program start (estimate, mid case)", fontsize=8.5, color=INK2)
    head = 1.25
    fig.text(0.012, 1 - 0.28 / height_in, f"{part}: {NAMES.get(part, '')}", fontsize=11.5, color=INK, va="top")
    fig.text(0.012, 1 - 0.62 / height_in,
             f"Qualification schedule, estimates (method in README). Mid case {totals['days_mid']:,.0f} days and "
             f"{money(totals['cost_mid'])}; low to high {totals['days_low']:,.0f}-{totals['days_high']:,.0f} days and "
             f"{money(totals['cost_low'])}-{money(totals['cost_high'])}.\n"
             "Bars: mid-case schedule (each test takes the midpoint of its low and high days). Bold and outlined: "
             "critical path. Right: who runs it, cost and days, low to high.",
             fontsize=8, color=INK2, va="top")
    handles = [Patch(facecolor=LEVEL_COLOR[lv], label=f"{lv} level") for lv in ("material", "process", "part")]
    handles += [Patch(facecolor=SURFACE, edgecolor=INK, linewidth=1.3, label="critical path"),
                Line2D([0], [0], color=INK2, linewidth=0.8, linestyle=(0, (4, 3)), label="gate reached")]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.985, 1 - 0.18 / height_in), ncol=5,
               fontsize=7.5, frameon=False, handlelength=1.6, columnspacing=1.4)
    fig.subplots_adjust(left=0.33, right=0.80, top=1 - head / height_in, bottom=0.55 / height_in)
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / f"gantt_{part}.png", facecolor=fig.get_facecolor())
    plt.close(fig)


def overview(summary):
    parts = [s["part_id"] for s in summary][::-1]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 3.8), dpi=150, sharey=True)
    fig.patch.set_facecolor(SURFACE)
    panels = [("days", "calendar time to approval for service (days, critical path)", False),
              ("cost", "qualification cost (2026 USD, log scale)", True)]
    for ax, (key, label, logx) in zip(axes, panels):
        for i, p in enumerate(parts):
            s = next(x for x in summary if x["part_id"] == p)
            lo, mid, hi = s[f"{key}_low"], s[f"{key}_mid"], s[f"{key}_high"]
            ax.plot([lo, hi], [i, i], color="#84b9f3", linewidth=5, solid_capstyle="round", zorder=2)
            ax.plot([mid], [i], marker="o", markersize=8, color="#257de0", markeredgecolor=SURFACE,
                    markeredgewidth=2, zorder=3)
            txt = (f"{lo:,.0f} / {mid:,.0f} / {hi:,.0f}" if not logx
                   else f"{money(lo)} / {money(mid)} / {money(hi)}")
            ax.text(hi, i + 0.24, txt, fontsize=7.5, color=INK, ha="right", va="bottom")
        ax.set_xlabel(label, fontsize=8.5, color=INK2)
        if logx:
            ax.set_xscale("log")
            # Fixed round ticks; matplotlib's default minor labels on a log axis overlap.
            ticks = [1e5, 2e5, 5e5, 1e6, 2e6, 5e6]
            ax.xaxis.set_major_locator(FixedLocator(ticks))
            ax.xaxis.set_minor_locator(NullLocator())
            ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: money(v)))
        style_axis(ax)
        ax.tick_params(axis="both", labelsize=8, colors=INK2, length=0)
    axes[0].set_yticks(range(len(parts)))
    axes[0].set_yticklabels(parts, fontsize=9, color=INK)
    axes[0].set_ylim(-0.6, len(parts) - 0.15)
    handles = [Line2D([0], [0], color="#84b9f3", linewidth=5, label="low to high case"),
               Line2D([0], [0], marker="o", color="#257de0", linestyle="none", markersize=7,
                      markeredgecolor=SURFACE, markeredgewidth=1.5, label="mid case")]
    fig.legend(handles=handles, loc="upper right", ncol=2, fontsize=8, frameon=False, bbox_to_anchor=(0.99, 0.99))
    fig.suptitle("Six anchor parts outside aerospace: qualification time and cost (estimates; labels read low / mid / high)",
                 x=0.01, ha="left", fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIG / "overview.png", facecolor=SURFACE)
    plt.close(fig)


def who_runs_it(rows, parts):
    """Mid-case cost per part split by who runs each test, as shares of the part's total."""
    fig, ax = plt.subplots(figsize=(11, 3.4), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    order = ("BYU", "BYU+outside", "outside")
    for i, p in enumerate(parts[::-1]):
        pr = [r for r in rows if r["part_id"] == p]
        tot = sum(r["cost_mid_usd"] for r in pr)
        left = 0.0
        for w in order:
            sub = [r for r in pr if r["byu_or_outside"] == w]
            share = sum(r["cost_mid_usd"] for r in sub) / tot
            if share > 0:
                ax.barh(i, share, left=left, height=0.6, color=WHO_COLOR[w], edgecolor=SURFACE, linewidth=2)
                if share >= 0.06:
                    ax.text(left + share / 2, i, f"{len(sub)} tests, {share:.0%}", ha="center", va="center",
                            fontsize=7.2, color=SURFACE if w == "BYU" else INK)
            left += share
    ax.set_yticks(range(len(parts)))
    ax.set_yticklabels(parts[::-1], fontsize=9, color=INK)
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.set_xlabel("share of the part's mid-case qualification cost", fontsize=8.5, color=INK2)
    style_axis(ax)
    handles = [Patch(facecolor=WHO_COLOR[w], label=WHO_LABEL[w]) for w in order]
    fig.legend(handles=handles, loc="upper right", ncol=3, fontsize=8, frameon=False, bbox_to_anchor=(0.99, 0.99))
    fig.suptitle("Who runs the tests: BYU, BYU for screening with an accredited lab for the record, or outside only",
                 x=0.01, ha="left", fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(FIG / "who_runs_it.png", facecolor=SURFACE)
    plt.close(fig)


def md_money(x):
    return money(x, tex=False)


def plural(unit, n):
    """'specimen' -> 'specimens' when the count is not 1."""
    try:
        one = float(n) == 1
    except ValueError:
        one = False
    return unit if one or unit.endswith("s") else unit + "s"


def short(text, n=48):
    """A test name cut at a natural break or a word boundary, lowercased at the start for running text."""
    for sep in (": ", "; ", " (", ", "):
        i = text.find(sep)
        if 0 < i <= n:
            text = text[:i]
            break
    if len(text) > n:
        text = text[:n].rsplit(" ", 1)[0] + "..."
    return text[0].lower() + text[1:] if text[:2] != text[:2].upper() else text


def readme_blocks(rows, summary, gates_by_part=None):
    gates_by_part = gates_by_part or {}
    """Markdown blocks that README.md carries between <!-- BEGIN generated: key --> and <!-- END generated: key -->."""
    blocks = {}
    lines = ["| Part | Rows (BYU / BYU + outside / outside) | Calendar time, days: low / mid / high | Cost: low / mid / high | "
             "Mid-case cost run by BYU or BYU + outside | Critical path (mid case) |",
             "|---|---|---|---|---|---|"]
    for s in summary:
        byu_share = (s["cost_mid_byu"] + s["cost_mid_byu_outside"]) / s["cost_mid"]
        lines.append(
            f"| `{s['part_id']}` | {s['rows']} ({s['rows_byu']} / {s['rows_byu_outside']} / {s['rows_outside']}) | "
            f"{s['days_low']:,.0f} / {s['days_mid']:,.0f} / {s['days_high']:,.0f} | "
            f"{md_money(s['cost_low'])} / {md_money(s['cost_mid'])} / {md_money(s['cost_high'])} | {byu_share:.0%} | "
            f"{' > '.join(s['critical_path_mid'].split(' > '))} |")
    blocks["totals"] = "\n".join(lines)
    for p in dict.fromkeys(r["part_id"] for r in rows):
        mat = [r for r in rows if r["part_id"] == p and r["level"] == "material" and r["kind"] == "test"]
        t = ["| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |",
             "|---|---|---|---|---|---|---|---|"]
        for r in mat:
            t.append(f"| {r['row_id']} | {r['test']} | {r['route']} | {r['specimens']} {plural(r['specimens_unit'], r['specimens'])} | "
                     f"{r['specimens_a_basis']} | {r['specimens_b_basis']} | {r['specimens_reduced']} | "
                     f"{WHO_LABEL[r['byu_or_outside']]} |")
        blocks[f"specimens {p}"] = "\n".join(t)
        s = next(x for x in summary if x["part_id"] == p)
        pr = sorted((r for r in rows if r["part_id"] == p), key=lambda r: -r["cost_mid_usd"])
        top = "; ".join(f"{r['row_id']} {short(r['test'])} "
                        f"({md_money(r['cost_mid_usd'])}, {r['cost_mid_usd'] / s['cost_mid']:.0%})" for r in pr[:3])
        g = {x["gate"]: x for x in gates_by_part.get(p, [])}
        gate_txt = ", ".join(f"{k} day {g[k]['day_mid']:,.0f}" for k in ("G1", "G2", "G3", "G4", "G5") if k in g)
        blocks[f"drivers {p}"] = (
            f"**Mid case: {s['days_mid']:,.0f} days and {md_money(s['cost_mid'])}** (low {s['days_low']:,.0f} days and "
            f"{md_money(s['cost_low'])}; high {s['days_high']:,.0f} days and {md_money(s['cost_high'])}). "
            f"Gates in the mid case: {gate_txt}. Largest costs: {top}.\n\n"
            f"![Gantt chart of {p}](figures/gantt_{p}.png)")
    return blocks


ENGINE_FIELD = ("(R-ENGINE-PART)", "(R-FIELD)")


def engine_field_block(rows):
    """Totals with and without the engine-validation and field-validation rows (README, Engine and field tests).

    The aerospace wave (PR 590) left engine-level campaigns out of its totals; this wave keeps the part's own share
    of the engine run and the field-validation inspections in, and this table shows both so the waves compare."""
    lines = ["| Part | Rows set aside | With them: days low / mid / high | With them: cost low / mid / high | "
             "Without them: days low / mid / high | Without them: cost low / mid / high |",
             "|---|---|---|---|---|---|"]
    for p in dict.fromkeys(r["part_id"] for r in rows):
        pr = [r for r in rows if r["part_id"] == p]
        ids = {r["row_id"] for r in pr if any(k in r["estimate_method"] for k in ENGINE_FIELD)}
        if not ids:
            continue
        stripped = []
        for r in pr:
            q = dict(r)
            if q["row_id"] in ids:
                for k in ("days_low", "days_mid", "days_high", "cost_low_usd", "cost_mid_usd", "cost_high_usd"):
                    q[k] = 0.0
            stripped.append(q)
        out = []
        for subset in (pr, stripped):
            sc = schedule(subset)
            d = [max(sc[r["row_id"]][f"end_{c}"] for r in subset) for c in CASES]
            m = [sum(r[f"cost_{c}_usd"] for r in subset) for c in CASES]
            out.append((" / ".join(f"{x:,.0f}" for x in d), " / ".join(md_money(x) for x in m)))
        lines.append(f"| `{p}` | {', '.join(sorted(ids))} | {out[0][0]} | {out[0][1]} | {out[1][0]} | {out[1][1]} |")
    return "\n".join(lines)


# The aerospace wave's qualification thread (issue 572, PR 590): mid-case calendar days and cost per part, copied from
# its summary.csv at commit 0270678 so the two waves can be read side by side (README, Results at a glance).
AERO_590_SHA = "0270678da69721d73c7b0a1a928796b9d20801d1"
AERO_590 = [("P1-injector", 552, 1100800), ("P2-tank", 360, 725330), ("P3-fuelnozzle", 525, 2579580),
            ("P4-pylonbracket", 319, 481760), ("P5-kickbracket", 1595, 290180), ("P6-horn", 184, 119780)]


def waves_block(summary):
    """Both waves' parts sorted by mid-case calendar time."""
    both = [(p, "aerospace (PR 590)", d, c) for p, d, c in AERO_590]
    both += [(s["part_id"], "outside aerospace (here)", s["days_mid"], s["cost_mid"]) for s in summary]
    both.sort(key=lambda t: t[2])
    lines = ["| Part | Wave | Calendar days, mid case | Cost, mid case |", "|---|---|---|---|"]
    lines += [f"| `{p}` | {w} | {d:,.0f} | {md_money(c)} |" for p, w, d, c in both]
    return "\n".join(lines)


def inject_readme(blocks):
    path = HERE / "README.md"
    if not path.exists():
        return
    text = path.read_text()
    for key, body in blocks.items():
        begin, end = f"<!-- BEGIN generated: {key} -->", f"<!-- END generated: {key} -->"
        if begin in text and end in text:
            head, rest = text.split(begin, 1)
            _, tail = rest.split(end, 1)
            text = f"{head}{begin}\n{body}\n{end}{tail}"
    path.write_text(text)


def main():
    rows = load()
    sched = schedule(rows)
    parts = list(dict.fromkeys(r["part_id"] for r in rows))
    sched_rows, summary, gate_rows = [], [], []
    for p in parts:
        pr = [r for r in rows if r["part_id"] == p]
        crit = {c: critical_path(pr, sched, c) for c in CASES}
        totals = dict(part_id=p, rows=len(pr))
        for c in CASES:
            totals[f"cost_{c}"] = sum(r[f"cost_{c}_usd"] for r in pr)
            totals[f"days_{c}"] = max(sched[r["row_id"]][f"end_{c}"] for r in pr)
        totals.update(
            rows_byu=sum(r["byu_or_outside"] == "BYU" for r in pr),
            rows_byu_outside=sum(r["byu_or_outside"] == "BYU+outside" for r in pr),
            rows_outside=sum(r["byu_or_outside"] == "outside" for r in pr),
            cost_mid_byu=sum(r["cost_mid_usd"] for r in pr if r["byu_or_outside"] == "BYU"),
            cost_mid_byu_outside=sum(r["cost_mid_usd"] for r in pr if r["byu_or_outside"] == "BYU+outside"),
            cost_mid_outside=sum(r["cost_mid_usd"] for r in pr if r["byu_or_outside"] == "outside"),
            critical_path_low=" > ".join(crit["low"]), critical_path_mid=" > ".join(crit["mid"]),
            critical_path_high=" > ".join(crit["high"]),
        )
        summary.append(totals)
        for r in pr:
            s = sched[r["row_id"]]
            row = dict(part_id=p, row_id=r["row_id"], level=r["level"], gate=r["gate"], test=r["test"])
            for c in CASES:
                row[f"start_{c}"] = round(s[f"start_{c}"])
                row[f"end_{c}"] = round(s[f"end_{c}"])
            for c in CASES:
                row[f"critical_{c}"] = r["row_id"] in crit[c]
            sched_rows.append(row)
        gantt(p, pr, sched, set(crit["mid"]), totals)
        gd = {c: gate_days(pr, sched, c) for c in CASES}
        for g in GATES:
            members = [r for r in pr if r["gate"] <= g]
            gate_rows.append(dict(
                part_id=p, gate=g, description=G5_ACT.get(p, GATES[g]) if g == "G5" else GATES[g],
                rows=";".join(r["row_id"] for r in pr if r["gate"] == g),
                day_low=round(gd["low"][g]), day_high=round(gd["high"][g]),
                cost_to_gate_low=round(sum(r["cost_low_usd"] for r in members)),
                cost_to_gate_high=round(sum(r["cost_high_usd"] for r in members)),
                day_mid=round(gd["mid"][g]),
                cost_to_gate_mid=round(sum(r["cost_mid_usd"] for r in members)),
            ))
    with open(HERE / "gates.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(gate_rows[0]))
        w.writeheader()
        w.writerows(gate_rows)
    with open(HERE / "schedule.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sched_rows[0]))
        w.writeheader()
        w.writerows(sched_rows)
    with open(HERE / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        for s in summary:
            w.writerow({kk: (round(v) if isinstance(v, float) else v) for kk, v in s.items()})
    overview(summary)
    who_runs_it(rows, parts)
    gates_by_part = {}
    for g in gate_rows:
        gates_by_part.setdefault(g["part_id"], []).append(g)
    blocks = readme_blocks(rows, summary, gates_by_part)
    blocks["engine"] = engine_field_block(rows)
    blocks["waves"] = waves_block(summary)
    inject_readme(blocks)
    for s in summary:
        print(f"{s['part_id']:24s} {s['days_low']:5.0f}/{s['days_mid']:5.0f}/{s['days_high']:5.0f} d  "
              f"{money(s['cost_low'], False)}/{money(s['cost_mid'], False)}/{money(s['cost_high'], False)}  "
              f"BYU {s['rows_byu']}, BYU+out {s['rows_byu_outside']}, out {s['rows_outside']}  crit(mid): {s['critical_path_mid']}")


if __name__ == "__main__":
    main()
