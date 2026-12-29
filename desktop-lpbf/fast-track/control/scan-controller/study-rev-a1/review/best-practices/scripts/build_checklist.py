"""Build CHECKLIST.md, checklist.csv and out/checklist_counts.json from checklist/*.yaml and sources/*.jsonl.

Usage: python3 scripts/build_checklist.py        (run from the best-practices folder)

A source ID is the first letter of its file in sources/ plus the row's line number, counted from 0
(A24 = row 24 of A-community.jsonl).  Each checklist item lists the IDs it was merged from.

Round 3 is a circuit only.  Where an item gives no round 3 result: layout and file items (scope L, F) are
"not laid out"; circuit and process items (scope C, P) carry round 2's result, because round 3 changes only
the gate and permit logic and every item it touches has its own round 3 entry.
"""
import collections
import csv
import glob
import json
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIND = {"standard": ("S", "standard"), "manufacturer": ("M", "part maker's data sheet or application note"),
        "fab": ("F", "the fabricator's and assembler's own pages (JLCPCB)"), "vendor-guide": ("G", "a company's design guide (Altium, Sierra Circuits and others)"),
        "educator": ("E", "a teacher's or reviewer's article, talk or checklist"), "forum": ("Q", "forum post or thread")}
ORDER = ["S", "M", "F", "G", "E", "Q"]
SCOPE = {"C": "circuit", "L": "layout", "F": "files", "P": "process"}
WORD = {"pass": "pass", "fail": "**fail**", "na": "n/a", "unknown": "can't tell"}


def load_sources():
    src = {}
    for path in sorted(glob.glob(os.path.join(HERE, "sources", "*.jsonl"))):
        letter = os.path.basename(path)[0]
        for i, line in enumerate(open(path, encoding="utf-8")):
            if line.strip():
                src[f"{letter}{i:02d}"] = json.loads(line)
    return src


def short(title, n=46):
    t = re.sub(r"\s+", " ", title or "").strip().replace("|", "/").replace("[", "(").replace("]", ")")
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


def cell(text):
    return re.sub(r"\s+", " ", text or "").replace("|", "\\|").strip()


def main():
    src = load_sources()
    items, used, problems = [], collections.Counter(), []
    for path in sorted(glob.glob(os.path.join(HERE, "checklist", "*.yaml"))):
        for area in yaml.safe_load(open(path, encoding="utf-8")):
            for it in area["items"]:
                it["area"] = area["area"]
                for s in it["src"]:
                    if s not in src:
                        problems.append(f"{it['id']}: unknown source {s}")
                    used[s] += 1
                if it["r2"] not in WORD or it.get("r3", "pass") not in WORD or it["scope"] not in SCOPE:
                    problems.append(f"{it['id']}: bad result or scope")
                if "r3" not in it:
                    if it["scope"] in "LF":
                        it["r3"], it["n3"] = "na", "Not laid out."
                    else:
                        it["r3"], it["n3"] = it["r2"], "As round 2: round 3 does not change this."
                it.setdefault("n3", "")
                items.append(it)
    ids = [it["id"] for it in items]
    problems += [f"duplicate id {i}" for i, n in collections.Counter(ids).items() if n > 1]
    unused = sorted(k for k in src if k not in used)
    if problems:
        sys.exit("\n".join(problems))

    kinds_all = collections.Counter(KIND[r["source_kind"]][0] for r in src.values())
    urls = {r["source_url"] for r in src.values()}
    counts = {"items": len(items), "source_rows": len(src), "source_rows_cited": len(src) - len(unused), "distinct_pages": len(urls),
              "rows_by_kind": {KIND[k][1]: kinds_all[KIND[k][0]] for k in KIND},
              "round2": dict(collections.Counter(it["r2"] for it in items)), "round3": dict(collections.Counter(it["r3"] for it in items)),
              "items_with_disagreement": sum(1 for it in items if it.get("dis")), "by_area": {}}
    for it in items:
        a = counts["by_area"].setdefault(it["area"], {"round2": collections.Counter(), "round3": collections.Counter()})
        a["round2"][it["r2"]] += 1
        a["round3"][it["r3"]] += 1

    out = ["# Checklist: what experienced board designers check, held against the FT-1 scan controller", "",
           "Built by `scripts/build_checklist.py` from `checklist/*.yaml` (the items and results) and `sources/*.jsonl` (one row per",
           "source statement, summarized in our own words). Edit those, not this file.", "",
           f"**{len(items)} items** merged from {len(src)} source rows on {len(urls)} pages. "
           f"Round 2 board: {counts['round2'].get('pass', 0)} pass, {counts['round2'].get('fail', 0)} fail, "
           f"{counts['round2'].get('unknown', 0)} can't tell, {counts['round2'].get('na', 0)} don't apply. "
           f"Round 3 circuit: {counts['round3'].get('pass', 0)} pass, {counts['round3'].get('fail', 0)} fail, "
           f"{counts['round3'].get('unknown', 0)} can't tell, {counts['round3'].get('na', 0)} don't apply "
           "(round 3 has no layout, so every layout and file item is n/a there).", "",
           "**Source kinds**, shown as a letter after each link: " + "; ".join(f"**{KIND[k][0]}** {KIND[k][1]}" for k in KIND) + ".",
           "The task asked for standard, manufacturer or forum: S is a standard, M and F are manufacturers (of parts, and of the board),",
           "Q is a forum, and G and E are the guides and teachers in between.", "",
           "**Scope:** circuit (the schematic), layout (the copper), files (what is sent to the fabricator), process (ordering, bench, firmware).",
           "**Results:** pass, **fail**, can't tell (needs a bench, an order form, firmware or the enclosure), n/a.", "",
           "| Area | Items | Round 2: pass / fail / can't tell / n/a | Round 3: pass / fail / can't tell / n/a |", "|---|---|---|---|"]
    for a, c in counts["by_area"].items():
        r2, r3 = c["round2"], c["round3"]
        out.append(f"| {a} | {sum(r2.values())} | {r2['pass']} / {r2['fail']} / {r2['unknown']} / {r2['na']} | {r3['pass']} / {r3['fail']} / {r3['unknown']} / {r3['na']} |")
    out.append("")
    rows = []
    area = None
    for it in items:
        if it["area"] != area:
            area = it["area"]
            out += ["", f"## {area}", "", "| ID | Check | Sources | Round 2 board | Round 3 circuit |", "|---|---|---|---|---|"]
        seen, links, letters = set(), [], set()
        for s in sorted(it["src"], key=lambda k: (ORDER.index(KIND[src[k]["source_kind"]][0]), k)):
            r = src[s]
            if r["source_url"] in seen:
                continue
            seen.add(r["source_url"])
            k = KIND[r["source_kind"]][0]
            letters.add(k)
            links.append(f"[{short(r['source_title'])}]({r['source_url']}) {k}")
        check = cell(it["check"]) + (f" *Sources disagree: {cell(it['dis'])}*" if it.get("dis") else "")
        out.append(f"| {it['id']} | {check} ({SCOPE[it['scope']]}) | {'; '.join(links)} | {WORD[it['r2']]}. {cell(it.get('n2', ''))} | {WORD[it['r3']]}. {cell(it['n3'])} |")
        rows.append([it["id"], it["area"], SCOPE[it["scope"]], it["check"], "".join(k for k in ORDER if k in letters), " ".join(sorted(seen)), it.get("dis", ""),
                     it["r2"], it.get("n2", ""), it["r3"], it["n3"], " ".join(it["src"])])
    # ---- mistakes people report having made (rows flagged regret), with the item each maps to and its round 2 result
    cite = collections.defaultdict(list)
    for it in items:
        for s in it["src"]:
            cite[s].append(it)
    reg = [k for k in sorted(src) if src[k].get("regret") is True]
    tally = collections.Counter()
    out += ["", "## Mistakes people report having made", "",
            f"{len(reg)} of the source rows describe a mistake someone made and paid for, not a rule. Each is listed with the item it was merged into and that",
            "item's round 2 result. A row from a page that asks not to be copied shows its topic only.", "",
            "| What happened to them | Source | Item | Round 2 |", "|---|---|---|---|"]
    for k in reg:
        r = src[k]
        what = r["support"]
        if what.startswith("Subreddit wiki or moderator post"):
            what = r["topic"]
        what = cell(what)
        if len(what) > 260:
            cut = what[:260]
            what = (cut[: cut.rfind(". ") + 1] if cut.rfind(". ") > 120 else cut.rstrip() + "…")
        its = cite.get(k, [])
        for it in its:
            tally[it["r2"]] += 1
        out.append(f"| {what} | [{short(r['source_title'], 40)}]({r['source_url']}) {KIND[r['source_kind']][0]} | {', '.join(i['id'] for i in its) or 'not in the checklist'} | "
                   f"{', '.join(WORD[i['r2']] for i in its) or '-'} |")
    counts["regret_rows"] = len(reg)
    counts["regret_rows_round2"] = dict(tally)
    open(os.path.join(HERE, "CHECKLIST.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    with open(os.path.join(HERE, "checklist.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "area", "scope", "check", "source_kinds", "source_urls", "disagreement", "round2", "round2_evidence", "round3", "round3_evidence", "source_ids"])
        w.writerows(rows)
    counts["uncited_source_rows"] = unused
    json.dump(counts, open(os.path.join(HERE, "out", "checklist_counts.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in counts.items() if k not in ("by_area",)}, indent=1))


if __name__ == "__main__":
    main()
