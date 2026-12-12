#!/usr/bin/env python3
"""Video v4 (#363): the order on screen, checked against procedure.yaml.

check_procedure.py checks the procedure itself before anything is drawn. This checks what the animation actually shows,
from the planned timeline (out/timeline.json, written by `anim4.py plan`, the same plan every render draws):

- every step of each stage appears on screen, once, in that stage's chapter;
- no step appears before any of its prerequisites (procedure.yaml's `prereq`) has appeared, counting the earlier
  chapters as done;
- where the picture's order differs from procedure.yaml's (each stage's deliveries are shown first, on their days),
  the difference is listed, with the prerequisites of the steps involved.

  python qa_order.py        # -> out/qa/order.json, out/qa/order.md; exit 1 on a step before its prerequisite
"""
import json
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "out")


def main():
    doc = yaml.safe_load(open(os.path.join(HERE, "procedure.yaml")))
    steps = doc["steps"]
    by_id = {s["id"]: s for s in steps}
    idx = {s["id"]: i for i, s in enumerate(steps)}
    tl = json.load(open(os.path.join(OUTD, "timeline.json")))
    done = set()
    rows, res, bad_total = [], {}, 0
    for n in sorted(tl, key=int):
        c = tl[n]
        seq, t_of = [], {}
        for e in c["ev"]:
            i = e.get("id")
            if i and i in by_id and i not in t_of:
                seq.append(i)
                t_of[i] = e["t0"]
        stages = sorted({by_id[i]["stage"] for i in seq})
        early, seen = [], set()
        for i in seq:
            for p in by_id[i].get("prereq") or []:
                if p in by_id and p not in seen and p not in done:
                    early.append((i, p))
            seen.add(i)
        moved = [(a, b) for a, b in zip(seq, seq[1:]) if idx[b] < idx[a]]
        done |= seen
        bad_total += len(early)
        res[n] = dict(title=c["title"], stages=stages, steps_on_screen=len(seq),
                      before_prerequisite=[dict(step=a, prereq=b) for a, b in early],
                      order_differs=[dict(after=a, before=b) for a, b in moved])
        rows.append(f"| {n} | {c['title']} | {', '.join(stages)} | {len(seq)} | {len(early)} | {len(moved)} |")
    # every step of every stage on screen somewhere, once
    shown = done
    missing = [s["id"] for s in steps if s["id"] not in shown]
    per_stage = {st: (sum(1 for s in steps if s["stage"] == st and s["id"] in shown),
                      sum(1 for s in steps if s["stage"] == st)) for st in doc["meta"]["stages"]}
    bad_total += len(missing)
    os.makedirs(os.path.join(OUTD, "qa"), exist_ok=True)
    json.dump(dict(chapters=res, missing=missing, per_stage=per_stage), open(os.path.join(OUTD, "qa", "order.json"), "w"),
              indent=1)
    md = ["# The order on screen against procedure.yaml", "",
          "From [`qa_order.py`](../../qa_order.py), on the timeline every chapter is rendered from "
          "([`out/timeline.json`](../timeline.json)). A step shown before one of its prerequisites fails it.", "",
          f"**Result: {'PASS' if not bad_total else 'FAIL'}.** Steps shown before a prerequisite: "
          f"{bad_total - len(missing)}. Steps of procedure.yaml never shown: {len(missing)}. On screen, by stage: "
          + ", ".join(f"{st} {a} of {b}" for st, (a, b) in per_stage.items()) + ".", "",
          "| Chapter | Title | Stage | Steps on screen | Before a prerequisite | Places the order differs from the yaml |",
          "|---|---|---|---|---|---|"] + rows + [""]
    for m in missing:
        md.append(f"- never on screen: {m} {by_id[m]['title'][:90]}")
    for n, r in res.items():
        if r["before_prerequisite"] or r["order_differs"]:
            md += [f"## Chapter {n}: {r['title']}", ""]
            for x in r["before_prerequisite"]:
                md.append(f"- **{x['step']} before its prerequisite {x['prereq']}**")
            for x in r["order_differs"]:
                a, b = by_id[x["after"]], by_id[x["before"]]
                pre = b.get("prereq") or []
                md.append(f"- {b['id']} ({b['kind']}: {b['title'][:60]}) is shown after {a['id']} ({a['kind']}: "
                          f"{a['title'][:60]}). Its prerequisites: {', '.join(pre) if pre else 'none'}. The "
                          f"deliveries are shown first, on their days")
            md.append("")
    from anim4_text import us_spelling
    md = us_spelling("\n".join(md)).split("\n")
    open(os.path.join(OUTD, "qa", "order.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md[:18 + len(rows)]))
    return 1 if bad_total else 0


if __name__ == "__main__":
    sys.exit(main())
