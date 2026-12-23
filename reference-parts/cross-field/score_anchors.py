"""Score the 21 candidate anchors (issue 569) with one stated rule, check the picks against weight changes.

    python score_anchors.py

Inputs: anchor_inputs.py (the 21 anchors and their criteria), cross_field_catalog.csv (the representative parts),
sources.json (the commit each field was read at). Outputs in anchors/:

- anchor_inputs.csv   the inputs, flattened, with links to each field's ANCHORS.md section at its pinned commit
- anchor_scores.csv   sub-scores, weighted score, rank, pick, and how the rank moves under the weight changes
- sensitivity.csv     the six picks under each of the 10 weight changes
- judgment_check.csv  the six picks when one anchor's leverage or qualification difficulty moves one step
- value_check.csv     the six picks when one anchor's annual value moves to the low or high end of its range
- buyer_check.csv     the six picks when one anchor gains one Intermountain West buyer
- anchor_scores.png   weighted contributions per anchor, picks marked

Rule. Each criterion becomes a sub-score from 0 to 1:
  value      log10 of the middle of the annual value range (geometric mean of low and high), scaled from the
             smallest to the largest of the 21
  leverage   (leverage - 1) / 4
  lab fit    mean of three parts, each 0 to 1: alloy in the lab's Al, steel, Ni or Ti work (1/0); FT-1 prints
             the representative part whole at full size (1), a full-size piece of it (0.5) or only a scaled
             copy (0); the field file says the atomizer can make the powder (1), hedges (0.5) or calls it the
             hard case (0). See LAB_FIT in anchor_inputs.py.
  ease       (5 - qual_difficulty) / 4, so an easier route scores higher
  buyers     min(Intermountain West buyers, 3) / 3: one documented buyer is enough for a letter of intent,
             three or more is full marks
Score = sum of weight x sub-score. Picks: walk down the ranking and take an anchor unless its field already has
two picks, until six are chosen. None of the 21 is an aerospace part, so all differ from #568's P1-P6.
Sensitivity: each weight in turn times 0.5 and times 1.5, the five weights renormalized to sum to 1 (10 cases).
"""
from __future__ import annotations

import csv
import json
import math
import re
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from anchor_inputs import ANCHORS, LAB_FIT  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "anchors"
csv.field_size_limit(10**9)

WEIGHTS = {"value": 0.25, "leverage": 0.20, "lab_fit": 0.25, "ease": 0.15, "buyers": 0.15}
CRIT_LABEL = {"value": "Annual value", "leverage": "Leverage (new alloy or faster qualification)",
              "lab_fit": "Lab fit", "ease": "Qualification ease", "buyers": "Intermountain West buyers"}
N_PICKS, MAX_PER_FIELD = 6, 2
FT1_PART = {"whole part at full size": 1.0, "full-size piece cut": 0.5, "scaled whole part only": 0.0}

# aerospace anchors from #568; noted where a candidate does a similar job
AERO_NEAR = {"E1-h2-burner": "P1 (injector) and P3 (fuel-nozzle tip) are also fuel-injection hardware, in "
                             "aircraft and rocket engines under other regulators"}

# dataviz reference palette, categorical slots 1-5 (light), validated with validate_palette.js
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


def gh_slug(heading: str) -> str:
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def load_sources():
    src = json.loads((HERE / "sources.json").read_text())
    return {f["field"]: f for f in src["fields"]}


def load_catalog():
    with open(HERE / "cross_field_catalog.csv", newline="", encoding="utf-8") as fh:
        return {(r["field"], r["slug"]): r for r in csv.DictReader(fh)}


def subscores(rows):
    mids = [r["value_mid"] for r in rows]
    lo, hi = math.log10(min(mids)), math.log10(max(mids))
    for r in rows:
        r["s_value"] = (math.log10(r["value_mid"]) - lo) / (hi - lo)
        r["s_leverage"] = (r["leverage"] - 1) / 4
        r["s_lab_fit"] = (r["lab_family"] + r["lab_ft1"] + r["lab_atomizer"]) / 3
        r["s_ease"] = (5 - r["qual_difficulty"]) / 4
        r["s_buyers"] = min(r["imw"], 3) / 3


def score(rows, w):
    return {r["id"]: sum(w[k] * r[f"s_{k}"] for k in w) for r in rows}


def ranking(scores):
    # ties broken by id so the order is reproducible
    return sorted(scores, key=lambda i: (-round(scores[i], 9), i))


def pick(order, field_of):
    chosen, per = [], {}
    for i in order:
        f = field_of[i]
        if per.get(f, 0) >= MAX_PER_FIELD:
            continue
        chosen.append(i)
        per[f] = per.get(f, 0) + 1
        if len(chosen) == N_PICKS:
            break
    return chosen


def scenarios():
    yield "base", dict(WEIGHTS)
    for k in WEIGHTS:
        for f, tag in ((0.5, "half"), (1.5, "x1.5")):
            w = dict(WEIGHTS)
            w[k] *= f
            t = sum(w.values())
            yield f"{k} {tag}", {kk: v / t for kk, v in w.items()}


def main():
    OUT.mkdir(exist_ok=True)
    src, cat = load_sources(), load_catalog()
    rows = []
    for a in ANCHORS:
        r = dict(a)
        part = cat[(a["field"], a["rep_slug"])]
        s = src[a["field"]]
        if "value_override" in a:
            r["value_low"], r["value_high"] = a["value_override"]
        else:
            r["value_low"] = a["units"][0] * a["price"][0]
            r["value_high"] = a["units"][1] * a["price"][1]
        r["value_mid"] = math.sqrt(r["value_low"] * r["value_high"])
        r["rep_xf_id"], r["rep_grade"], r["rep_part"] = part["xf_id"], part["grade"], part["part"]
        r["rep_material"], r["rep_ft1_class"] = part["material_norm"], part["ft1_class"]
        r["rep_ft1_best_scale"], r["rep_url"] = part["ft1_best_scale"], part["source_url"]
        r["source_url"] = (f"https://github.com/{s['repo']}/blob/{s['commit']}/{s['path']}ANCHORS.md"
                           f"#{gh_slug(a['heading'])}")
        r["issue"], r["pr"] = s["issue"], s["pr"]
        r["near_aerospace_anchor"] = AERO_NEAR.get(a["id"], "")
        fam, atom, line, quote = LAB_FIT[a["id"]]
        r["lab_family"], r["lab_atomizer"], r["lab_atomizer_quote"] = fam, atom, quote
        r["lab_ft1"] = FT1_PART[part["ft1_class"]]
        r["lab_atomizer_url"] = f"https://github.com/{s['repo']}/blob/{s['commit']}/{s['path']}ANCHORS.md#L{line}"
        rows.append(r)
    subscores(rows)
    field_of = {r["id"]: r["field"] for r in rows}

    # inputs, flattened
    cols_in = ["id", "field", "issue", "pr", "title", "rep_xf_id", "rep_slug", "rep_part", "rep_grade", "rep_material",
               "rep_ft1_class", "rep_ft1_best_scale", "units_low", "units_high", "price_low", "price_high",
               "value_low", "value_high", "value_mid", "value_flag", "value_basis", "leverage", "leverage_why",
               "lab_family", "lab_ft1", "lab_atomizer", "lab_atomizer_quote", "lab_atomizer_url", "lab_note", "qual_difficulty", "qual_why", "imw", "imw_names", "imw_sources", "imw_watch",
               "near_aerospace_anchor", "source_url", "rep_url"]
    with open(OUT / "anchor_inputs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cols_in)
        for r in rows:
            r["units_low"], r["units_high"] = r["units"]
            r["price_low"], r["price_high"] = r["price"]
            w.writerow([round(r[c]) if c.startswith("value_") and c != "value_flag" and c != "value_basis"
                        else r[c] for c in cols_in])

    # all scenarios
    results = {}
    for name, w in scenarios():
        sc = score(rows, w)
        order = ranking(sc)
        results[name] = dict(w=w, scores=sc, rank={i: n + 1 for n, i in enumerate(order)},
                             picks=pick(order, field_of))
    base = results["base"]
    in_picks = {r["id"]: sum(r["id"] in v["picks"] for v in results.values() if v is not base) for r in rows}

    cols_sc = ["rank", "id", "field", "score", "pick"] + [f"s_{k}" for k in WEIGHTS] + \
              [f"w_{k}" for k in WEIGHTS] + ["picked_in_weight_changes", "best_rank", "worst_rank"]
    order = sorted(rows, key=lambda r: base["rank"][r["id"]])
    with open(OUT / "anchor_scores.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cols_sc)
        for r in order:
            i = r["id"]
            ranks = [v["rank"][i] for v in results.values()]
            w.writerow([base["rank"][i], i, r["field"], f"{base['scores'][i]:.3f}",
                        "yes" if i in base["picks"] else ""]
                       + [f"{r[f's_{k}']:.3f}" for k in WEIGHTS]
                       + [f"{WEIGHTS[k] * r[f's_{k}']:.3f}" for k in WEIGHTS]
                       + [f"{in_picks[i]}/10", min(ranks), max(ranks)])

    with open(OUT / "sensitivity.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["case"] + [f"w_{k}" for k in WEIGHTS] + [f"pick_{n + 1}" for n in range(N_PICKS)]
                   + ["same_as_base", "dropped", "added"])
        for name, v in results.items():
            same = len(set(v["picks"]) & set(base["picks"]))
            w.writerow([name] + [f"{v['w'][k]:.3f}" for k in WEIGHTS] + v["picks"]
                       + [f"{same}/{N_PICKS}", " ".join(sorted(set(base["picks"]) - set(v["picks"]))),
                          " ".join(sorted(set(v["picks"]) - set(base["picks"])))])

    # judged inputs: move each anchor's leverage or qualification difficulty by one step, at base weights
    flips = []
    for r in rows:
        for key, sub in (("leverage", "s_leverage"), ("qual_difficulty", "s_ease")):
            for d in (-1, 1):
                v = r[key] + d
                if not 1 <= v <= 5:
                    continue
                keep = r[sub]
                r[sub] = (v - 1) / 4 if key == "leverage" else (5 - v) / 4
                p = pick(ranking(score(rows, WEIGHTS)), field_of)
                r[sub] = keep
                flips.append([r["id"], key, f"{r[key]} -> {v}", " ".join(p),
                              " ".join(sorted(set(base["picks"]) - set(p))),
                              " ".join(sorted(set(p) - set(base["picks"])))])
    with open(OUT / "judgment_check.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["anchor", "input", "change", "picks", "dropped", "added"])
        w.writerows(flips)
    changed = [f for f in flips if f[4]]
    print(f"judged-input steps: {len(flips)} cases, {len(changed)} change the picks")
    for f in changed:
        print("   ", f[0], f[1], f[2], "| dropped:", f[4], "| added:", f[5])

    # values: move one anchor's annual value to the low or the high end of its range, at base weights
    vcases = []
    mids = {r["id"]: r["value_mid"] for r in rows}
    for r in rows:
        for end in ("value_low", "value_high"):
            keep = dict(mids)
            mids[r["id"]] = r[end]
            lo, hi = math.log10(min(mids.values())), math.log10(max(mids.values()))
            saved = {x["id"]: x["s_value"] for x in rows}
            for x in rows:
                x["s_value"] = (math.log10(mids[x["id"]]) - lo) / (hi - lo)
            p = pick(ranking(score(rows, WEIGHTS)), field_of)
            for x in rows:
                x["s_value"] = saved[x["id"]]
            mids = keep
            vcases.append([r["id"], end.replace("value_", ""), round(r[end]), " ".join(p),
                           " ".join(sorted(set(base["picks"]) - set(p))),
                           " ".join(sorted(set(p) - set(base["picks"])))])
    with open(OUT / "value_check.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["anchor", "value_end", "value_usd", "picks", "dropped", "added"])
        w.writerows(vcases)
    vchanged = [v for v in vcases if v[4]]
    print(f"value-end cases: {len(vcases)}, {len(vchanged)} change the picks")
    for v in vchanged:
        print("   ", v[0], v[1], "| dropped:", v[4], "| added:", v[5])

    # buyers: give one anchor one more Intermountain West buyer, at base weights
    bcases = []
    for r in rows:
        keep = r["s_buyers"]
        r["s_buyers"] = min(r["imw"] + 1, 3) / 3
        p = pick(ranking(score(rows, WEIGHTS)), field_of)
        r["s_buyers"] = keep
        bcases.append([r["id"], f"{r['imw']} -> {r['imw'] + 1}", " ".join(p),
                       " ".join(sorted(set(base["picks"]) - set(p))),
                       " ".join(sorted(set(p) - set(base["picks"])))])
    with open(OUT / "buyer_check.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["anchor", "imw_buyers", "picks", "dropped", "added"])
        w.writerows(bcases)
    bchanged = [b for b in bcases if b[3]]
    print(f"buyer cases: {len(bcases)}, {len(bchanged)} change the picks")
    for b in bchanged:
        print("   ", b[0], b[1], "| dropped:", b[3], "| added:", b[4])

    plot(order, base, in_picks)
    print("base picks:", base["picks"])
    for name, v in results.items():
        if name != "base":
            d = set(base["picks"]) - set(v["picks"])
            print(f"{name:16s}", " ".join(v["picks"]), "| dropped:", " ".join(sorted(d)) or "-")
    for r in order:
        i = r["id"]
        print(f"{base['rank'][i]:2d} {i:24s} {base['scores'][i]:.3f}  in picks {in_picks[i]:2d}/10  "
              + " ".join(f"{k[:4]}={r[f's_{k}']:.2f}" for k in WEIGHTS))


def plot(order, base, in_picks):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": AXIS,
                         "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
    fig, ax = plt.subplots(figsize=(9.6, 8.8), dpi=150)
    ids = [r["id"] for r in order]
    y = list(range(len(ids)))[::-1]
    left = [0.0] * len(ids)
    for k, c in zip(WEIGHTS, SERIES):
        vals = [WEIGHTS[k] * r[f"s_{k}"] for r in order]
        ax.barh(y, vals, left=left, height=0.62, color=c, edgecolor="white", linewidth=1.0,
                label=f"{CRIT_LABEL[k]} (weight {WEIGHTS[k]:.2f})")
        left = [a + b for a, b in zip(left, vals)]
    for yy, r, tot in zip(y, order, left):
        i = r["id"]
        tag = "  pick" if i in base["picks"] else ""
        last = max(base["rank"][k] for k in base["picks"])
        skip = "  (skipped: its field already has two picks)" if not tag and base["rank"][i] < last else ""
        ax.text(tot + 0.006, yy, f"{tot:.3f}   in picks {in_picks[i]}/10{tag}{skip}", va="center", ha="left",
                fontsize=8, color=INK if tag else INK2, fontweight="bold" if tag else "normal")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{base['rank'][i]:>2d}. {i}" for i in ids], fontsize=8.5)
    for lab, i in zip(ax.get_yticklabels(), ids):
        if i in base["picks"]:
            lab.set_fontweight("bold")
            lab.set_color(INK)
    ax.set_xlim(0, max(left) * 1.38)
    ax.set_xlabel("weighted score (sum of weight x sub-score, each sub-score 0 to 1)")
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.02, -0.075), ncol=2, frameon=False, fontsize=8, labelcolor=INK)
    title = "21 candidate anchors from seven fields, scored with one rule"
    sub = ("Bold: the six picks (at most two per field). 'in picks n/10': how many of the 10 weight changes "
           "(each weight halved or raised by half, then renormalized) keep the anchor among the six picks.")
    ax.set_title(title, loc="left", fontsize=11.5, color=INK, pad=26)
    ax.text(0, 1.012, "\n".join(textwrap.wrap(sub, 118)), transform=ax.transAxes, fontsize=8, color=INK2,
            va="bottom")
    fig.tight_layout()
    fig.savefig(OUT / "anchor_scores.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
