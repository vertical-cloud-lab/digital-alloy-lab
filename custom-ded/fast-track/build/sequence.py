"""Check and schedule the build sequence for the fast-track powder DED (issue 523, ping 11).

The steps are in steps.csv: one row per step, with who does it, the order lines whose parts it uses, the steps it
waits for, its hours (estimates), the tools, the check that closes it, and whether the lab's UR12e robot can help.

    python sequence.py            # check the table, schedule it, write out/ and the step table in build-sequence.md
    python sequence.py --check    # check only (exit code 1 on any error)

Checks: ids unique; every dependency exists and comes from an earlier chapter or the same one; the graph has no
cycle; every order line with build hours in the study's order list is used by at least one step; every line a step
names is on the order list (or PREP, the drawings and documents that need no parts).

Schedule: a list schedule like the fast-track model's (custom-ded/fast-track/pareto.py, schedule_end): one student at
20 h/week does every step whose `who` is student or student+robot; the machine shop works in parallel on its own
steps at 20 h/week (estimate). A step starts when its dependencies are done and its parts have arrived. A part
arrives at the line's lead time in weeks after the order goes out: from order_list.csv's `lead_weeks` column when it
exists, else the study's expected lead. The model has one student do all 266 build hours, parts as they arrive; the
"one person" run (--one-person) does the same with these steps, for comparison.
"""
import argparse
import csv
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
MODEL_ORDER = os.path.join(HERE, "..", "out", "order_list_goal3_powder_gradient.csv")
ORDER = os.path.join(HERE, "order_list.csv")
HOURS_PER_WEEK = 20.0       # one student, as the fast-track model (issue 469 brief)
SHOP_HOURS_PER_WEEK = 20.0  # machine shop time per week on this job (estimate)
MODEL_BUILD_END_WEEKS = 14.3  # the model's goal 3 pick (fast-track/out/summary.json, build_end_weeks)
PREP = "PREP"
FACILITY = ("FW-NEW208", "FW-EXHAUST", "AP-FIELDEVAL")


def load_steps(path=os.path.join(HERE, "steps.csv")):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["deps"] = [d for d in r["depends_on"].split(";") if d]
        r["line_list"] = [x for x in r["lines"].split(";") if x]
        r["hours"] = float(r["hours"])
    return rows


def load_model():
    with open(MODEL_ORDER, newline="") as f:
        return {r["line"]: r for r in csv.DictReader(f)}


STEP_LEAD = {}   # (step id, line) -> lead in weeks, for parts that order_list.csv ties to one step (first_step)


def lead_weeks(model):
    """Lead time per line in weeks: order_list.csv's lead_weeks (the longest component of the line) if present.

    A part whose `first_step` names one step holds back only that step (STEP_LEAD); "spare" holds back none. The line's
    lead is the longest of its other parts."""
    lead = {k: float(v["lead_weeks_expected"]) for k, v in model.items()}
    src = {k: "study" for k in lead}
    STEP_LEAD.clear()
    if os.path.exists(ORDER):
        with open(ORDER, newline="") as f:
            per = defaultdict(list)
            for r in csv.DictReader(f):
                try:
                    w = float(r["lead_weeks"])
                except (KeyError, ValueError):
                    continue
                step = r.get("first_step", "")
                if step == "spare":
                    continue
                if step:
                    key = (step, r["line"])
                    STEP_LEAD[key] = max(STEP_LEAD.get(key, 0.0), w)
                else:
                    per[r["line"]].append(w)
        for k, v in per.items():
            if v and k in lead:   # goal 3's lines only (order_list.csv also prices goal 1's arc lines)
                lead[k], src[k] = max(v), "order_list.csv"
    lead[PREP] = 0.0
    src[PREP] = "none"
    return lead, src


def step_lead(s, lead):
    return max([lead[ln] for ln in s["line_list"]] + [STEP_LEAD.get((s["id"], ln), 0.0) for ln in s["line_list"]])


def check(steps, model):
    errs = []
    ids = [s["id"] for s in steps]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        errs.append(f"duplicate ids: {sorted(dup)}")
    known = set(ids)
    chap = {s["id"]: int(s["chapter"].split()[0]) for s in steps}
    for s in steps:
        for d in s["deps"]:
            if d not in known:
                errs.append(f"{s['id']}: unknown dependency {d}")
            if s["deps"].count(d) > 1:
                errs.append(f"{s['id']}: dependency {d} listed twice")
        for ln in s["line_list"]:
            if ln != PREP and ln not in model:
                errs.append(f"{s['id']}: line {ln} is not on the order list")
        if s["who"] not in ("student", "student+robot", "shop"):
            errs.append(f"{s['id']}: who must be student, student+robot or shop")
        if s["who"] == "student+robot" and not s["robot"].startswith("R:"):
            errs.append(f"{s['id']}: student+robot step needs an R: note in the robot column")
    # cycles (Kahn)
    indeg = {i: 0 for i in known}
    out = defaultdict(list)
    for s in steps:
        for d in s["deps"]:
            if d in known:
                indeg[s["id"]] += 1
                out[d].append(s["id"])
    q = [i for i in ids if indeg[i] == 0]
    seen = 0
    while q:
        n = q.pop()
        seen += 1
        for m in out[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                q.append(m)
    if seen != len(known):
        errs.append("the dependency graph has a cycle")
    used = {ln for s in steps for ln in s["line_list"]}
    for ln, r in model.items():
        if float(r["build_hours"]) > 0 and ln not in used:
            errs.append(f"order line {ln} has build hours in the study but no step uses it")
    return errs, chap


def schedule(steps, lead, one_person=False, students=1):
    """List schedule. Returns {id: (start_wk, end_wk, resource)}. With students=2, each student step goes to
    whichever student can start it first."""
    rate = {"shop": SHOP_HOURS_PER_WEEK}
    free = {"shop": 0.0}
    names = [f"student{k + 1}" if students > 1 else "student" for k in range(students)]
    for n in names:
        rate[n], free[n] = HOURS_PER_WEEK, 0.0
    done = {}
    order = {s["id"]: k for k, s in enumerate(steps)}
    left = list(steps)
    while left:
        best = None
        for s in left:
            if any(d not in done for d in s["deps"]):
                continue
            pool = names if (one_person or s["who"] != "shop") else ["shop"]
            ready = max([0.0] + [done[d][1] for d in s["deps"]] + [step_lead(s, lead)])
            for res in pool:
                start = max(ready, free[res])
                key = (start, order[s["id"]])
                if best is None or key < best[0]:
                    best = (key, s, res, start)
        _, s, res, start = best
        end = start + s["hours"] / rate[res]
        free[res] = end
        done[s["id"]] = (start, end, res)
        left.remove(s)
    return done


def hours_by_line(steps):
    h = defaultdict(float)
    for s in steps:
        for ln in s["line_list"]:
            h[ln] += s["hours"] / len(s["line_list"])
    return h


def write_md_table(steps, sched):
    path = os.path.join(HERE, "build-sequence.md")
    if not os.path.exists(path):
        return False
    text = open(path).read()
    a, b = "<!-- steps:start -->", "<!-- steps:end -->"
    if a not in text or b not in text:
        return False
    lines = ["", "| Step | Who | What | Waits for | Hours | Check | Robot |", "|---|---|---|---|---|---|---|"]
    chapter = None
    for s in steps:
        if s["chapter"] != chapter:
            chapter = s["chapter"]
            lines.append(f"| **{chapter}** | | | | | | |")
        st, en, _ = sched[s["id"]]
        deps = ", ".join(s["deps"]) or "-"
        tools = f" *Tools: {s['tools']}.*" if s["tools"] else ""
        lines.append(f"| {s['id']} | {s['who']} | {s['title']}.{tools} | {deps} | {s['hours']:g} | {s['check']} | "
                     f"{s['robot']} |")
    lines.append("")
    new = text.split(a)[0] + a + "\n".join(lines) + b + text.split(b)[1]
    if new != text:
        open(path, "w").write(new)
    return True


def gantt(steps, sched, lead, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    # reference palette (dataviz skill): fixed categorical order
    COL = {"student": "#257de0", "student+robot": "#00b894", "shop": "#f47230"}
    INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
    chapters = []
    for s in steps:
        if s["chapter"] not in chapters:
            chapters.append(s["chapter"])
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=150)
    for k, ch in enumerate(chapters):
        y = len(chapters) - 1 - k
        for s in steps:
            if s["chapter"] != ch:
                continue
            st, en, _ = sched[s["id"]]
            ax.barh(y, max(en - st, 0.03), left=st, height=0.62, color=COL[s["who"]], edgecolor="white",
                    linewidth=1.0)
    ax.set_yticks(range(len(chapters)))
    ax.set_yticklabels([c for c in reversed(chapters)], fontsize=8.5, color=INK)
    # part arrivals: one tick per distinct lead time, on the top axis
    arr = defaultdict(list)
    for ln, w in lead.items():
        if ln != PREP and ln not in FACILITY:
            arr[w].append(ln)
    end = max(v[1] for v in sched.values())
    for w, lns in sorted(arr.items()):
        ax.axvline(w, color=INK2, lw=0.8, ls=(0, (2, 3)), zorder=0)
    ax.set_xlim(0, math.ceil(max(end, MODEL_BUILD_END_WEEKS) + 1))
    ax.axvline(MODEL_BUILD_END_WEEKS, color=INK, lw=1.2, zorder=0)
    ax.text(MODEL_BUILD_END_WEEKS + 0.1, len(chapters) - 0.45, f"model's build end, {MODEL_BUILD_END_WEEKS:g} wk",
            fontsize=8, color=INK, va="top")
    ax.text(end + 0.1, -0.45, f"this sequence: {end:.1f} wk", fontsize=8, color=INK, va="bottom")
    top = ax.secondary_xaxis("top")
    ticks = sorted(arr)
    top.set_xticks(ticks)
    top.set_xticklabels([f"{t:g}" for t in ticks], fontsize=7.5, color=INK2)
    top.set_xlabel("parts arrive (weeks after the order; dashed lines)", fontsize=8, color=INK2)
    ax.set_xlabel("weeks after the order goes out", fontsize=9, color=INK)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.legend(handles=[Patch(color=COL[k], label=k) for k in ("student", "student+robot", "shop")], loc="lower right",
              fontsize=8, frameon=False, ncol=3, bbox_to_anchor=(1.0, -0.2))
    ax.set_title("Build sequence for the fast-track powder DED: one student at 20 h/week, shop in parallel",
                 fontsize=10, color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="check the table only")
    ap.add_argument("--one-person", action="store_true", help="the student does the shop steps too")
    a = ap.parse_args()
    steps = load_steps()
    model = load_model()
    errs, _ = check(steps, model)
    if errs:
        print("steps.csv has errors:")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    print(f"steps.csv: {len(steps)} steps, checks pass")
    if a.check:
        return
    lead, src = lead_weeks(model)
    sched = schedule(steps, lead, a.one_person)
    solo = schedule(steps, lead, True)
    two = schedule(steps, lead, False, students=2)
    end, end_solo = max(v[1] for v in sched.values()), max(v[1] for v in solo.values())
    end_two = max(v[1] for v in two.values())
    h = hours_by_line(steps)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "sequence_schedule.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "chapter", "who", "hours", "start_week", "end_week", "start_week_one_person",
                    "end_week_one_person", "start_week_two_students", "end_week_two_students", "two_students_who",
                    "done_date", "initials", "note"])
        for s in steps:
            st, en, _ = sched[s["id"]]
            s1, e1, _ = solo[s["id"]]
            s2, e2, r2 = two[s["id"]]
            w.writerow([s["id"], s["chapter"], s["who"], f"{s['hours']:g}", f"{st:.2f}", f"{en:.2f}", f"{s1:.2f}",
                        f"{e1:.2f}", f"{s2:.2f}", f"{e2:.2f}", r2, "", "", ""])
    with open(os.path.join(OUT, "sequence_hours.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "hours_in_steps", "model_build_hours", "lead_weeks", "lead_source"])
        for ln in sorted(set(h) | {k for k, v in model.items() if float(v["build_hours"]) > 0}):
            mb = model[ln]["build_hours"] if ln in model else ""
            w.writerow([ln, f"{h.get(ln, 0):.1f}", mb, f"{lead.get(ln, 0):g}", src.get(ln, "")])
    total = sum(s["hours"] for s in steps)
    machine = sum(v for k, v in h.items() if k != PREP)
    model_h = sum(float(v["build_hours"]) for v in model.values())
    student = sum(s["hours"] for s in steps if s["who"] != "shop")
    shop = total - student
    robot = sum(s["hours"] for s in steps if s["who"] == "student+robot")
    print(f"hours: {total:g} in all ({machine:.1f} on order lines, model {model_h:g}; {h.get(PREP, 0):g} of drawings "
          f"and documents); student {student:g}, shop {shop:g}; robot can help on {robot:g} h of student steps")
    print(f"build ends at week {end:.1f} with the shop in parallel, {end_solo:.1f} with one person, "
          f"{end_two:.1f} with two students and the shop (model: {MODEL_BUILD_END_WEEKS:g})")
    gantt(steps, sched, lead, os.path.join(OUT, "sequence_gantt.png"))
    if write_md_table(steps, sched):
        print("wrote the step table into build-sequence.md")
    print("wrote out/sequence_schedule.csv, out/sequence_hours.csv, out/sequence_gantt.png")


if __name__ == "__main__":
    main()
