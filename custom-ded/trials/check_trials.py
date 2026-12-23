"""Checks for the copper DED process-trial plan (issue 513). Exit status 1 if any check fails.

    python custom-ded/trials/check_trials.py

1. plan.py's outputs are current (re-runs plan.py and compares the files);
2. every laser power is inside its machine's range;
3. the CuDED-1 reference reproduces PR 471's process_windows.csv;
4. each Utah base lot fits 0.5 kg at 30 and 50 % catchment;
5. the 60 x 10 x 30 mm wall masses match ../lab-fit/feedstock_use.csv;
6. every matrix row says what to measure and which decision it feeds; every option says when it runs;
7. every cold-plate track ladder has a rung below the band, and one in it where the machine reaches the band;
8. every question number cited in the plan exists in outreach/;
9. the figures quoted in the README, schedule and decision map match the outputs;
10. no e-mail addresses or phone numbers (../../scripts/edison_redact.py --check);
11. results/ingest.py recovers the absorptance of a synthetic trial within 5 %, and results/example is current.
"""

import csv
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CDED = HERE.parent
ROOT = CDED.parent
PY = sys.executable
OUTPUTS = ["matrix.csv", "powder_budget.csv", "lots.csv", "feedstock_totals.csv", "out/model_thresholds.csv",
           "out/block_times.csv", "out/decision_thresholds.csv", "out/plan_summary.md"]
LIMITS = {"X2": (100.0, 1000.0), "MX": (50.0, 500.0)}  # W, as MACHINES in plan.py (P_min estimate, P_max sourced)

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def rows(rel):
    with open(HERE / rel, newline="") as fh:
        return list(csv.DictReader(fh))


def lead_number(s):
    m = re.match(r"\s*([0-9]+(?:\.[0-9]+)?)", str(s))
    return float(m.group(1)) if m else None


# 1. outputs current
before = {p: (HERE / p).read_bytes() if (HERE / p).exists() else b"" for p in OUTPUTS}
r = subprocess.run([PY, str(HERE / "plan.py")], cwd=HERE, capture_output=True, text=True)
check("plan.py runs", r.returncode == 0, (r.stderr or "").strip()[-300:])
stale = [p for p in OUTPUTS if (HERE / p).read_bytes() != before[p]]
check("outputs were current", not stale, f"regenerated: {', '.join(stale)}" if stale else "")

matrix = rows("matrix.csv")

# 2. powers inside machine limits
bad = []
for m in matrix:
    if m["machine"] in LIMITS and m["power_W"]:
        P = lead_number(m["power_W"])
        lo, hi = LIMITS[m["machine"]]
        if P is None or not lo <= P <= hi:
            bad.append(f"{m['test_id']} {m['power_W']}")
check("laser powers within machine limits", not bad, "; ".join(bad[:5]))

# 3. CuDED-1 reference against PR 471
pw = {(x["alloy"], float(x["v_mm_s"])): x for x in csv.DictReader(open(CDED / "sim/meltpool/process_windows.csv"))
      if x["source"] == "IR1070" and x["T0_C"] == "25"}
devs = []
for t in rows("out/model_thresholds.csv"):
    if t["machine"] != "CuDED-1 ref":
        continue
    ref = pw[(t["alloy"], float(t["v_mm_s"]))]
    for mine, theirs in (("P_fusion_plate", "P_fusion_thick"), ("P_fusion_wall", "P_fusion_wall")):
        d = abs(float(t[mine]) / float(ref[theirs]) - 1)
        if d > 0.01:
            devs.append(f"{t['alloy']} {t['v_mm_s']} mm/s {mine}: {float(t[mine]):.0f} vs {float(ref[theirs]):.0f}")
check("CuDED-1 reference reproduces process_windows.csv (within 1 %)", not devs, "; ".join(devs))

# 4. Utah lots
utah = [x for x in rows("lots.csv") if x["site"] == "Utah" and x["scope"] == "base"]
check("Utah base plan fits 0.5 kg lots at 30 and 50 % catchment",
      utah and all(x["fits_lot_ce50"] == "yes" and x["fits_lot_ce30"] == "yes" for x in utah),
      "; ".join(f"{x['feedstock']} {x['on_hand_g_ce30']}/{x['on_hand_g_ce50']} g" for x in utah))

# 5. wall masses against feedstock_use.csv
fu = {}
for x in csv.DictReader(open(CDED / "lab-fit/feedstock_use.csv")):
    if x["item"] == "test wall 60x10x30 mm" and x["quantity"] == "deposited mass":
        if x["case"].startswith("NAB") or x["case"].startswith("CuNi"):
            fu["NAB" if x["case"].startswith("NAB") else "CuNi"] = float(x["value"])
mine = {m["feedstock"]: float(m["deposit_g"]) for m in matrix if m["test_id"] in ("X2-NAB-W", "X2-CuNi-W")}
check("60 x 10 x 30 mm wall masses match feedstock_use.csv",
      fu and all(abs(mine[k] - fu[k]) < 0.2 for k in fu), f"plan {mine}, feedstock_use {fu}")

# 6. completeness
missing = [m["test_id"] for m in matrix if not m["measure"] or not m["feeds_decision"] or m["plan"] not in ("base", "option")
           or (m["plan"] == "option" and not m["conditional"])]
check("every row has a measurement, a decision and (options) a condition", not missing, ", ".join(sorted(set(missing))[:8]))

# 7. ladders bracket the band
gaps = []
groups = {}
for m in matrix:
    if m["block"] == "single tracks" and m["machine"] in LIMITS:
        groups.setdefault((m["machine"], m["feedstock"], m["speed_mm_s"], m["layer_h_mm"]), []).append(m)
for k, g in groups.items():
    calls = [m["model_call"] for m in g]
    band_lo = float(g[0]["model_band_W"].split("-")[0])
    if not any(c.startswith("below") for c in calls):
        gaps.append(f"{k}: no rung below the band")
    if band_lo <= LIMITS[k[0]][1] and not any(c.startswith("in the published") for c in calls):
        gaps.append(f"{k}: band reachable but no rung in it")
check("track ladders bracket the published-IR band", not gaps, "; ".join(gaps[:4]))

# 8. question numbers
qre = re.compile(r"(?<![A-Za-z0-9])([MU](?:10|[1-9])|[ERS][1-6])(?![0-9A-Za-z])")
defined = set()
for p in (HERE / "outreach").glob("*.md"):
    defined |= set(re.findall(r"\*\*([MUERS]\d+)\.", p.read_text()))
cited = {}
for p in [*HERE.glob("*.md"), HERE / "machines.csv", *(HERE / "outreach").glob("*.md")]:
    for q in qre.findall(p.read_text()):
        cited.setdefault(q, p.name)
undefined = sorted(q for q in cited if q not in defined)
check("every cited question exists in outreach/", not undefined,
      ", ".join(f"{q} ({cited[q]})" for q in undefined))

# 9. quoted figures match the outputs
readme = (HERE / "README.md").read_text()
sched = (HERE / "schedule.md").read_text()
dmap = (HERE / "decision-map.md").read_text()
summary = (HERE / "out/plan_summary.md").read_text()
hours = {k: float(re.search(pat + r" base ([0-9.]+) h", summary).group(1))
         for k, pat in (("X2", "Mines X2"), ("MX", "Utah MX"), ("CMT", "Mines CMT"), ("TIG", "Mines or BYU TIG"))}
want = {f"{hours['X2']:.1f} machine hours": readme, f"{hours['MX']:.1f} h": readme,
        f"({hours['CMT']:.1f} h)": readme, f"({hours['TIG']:.1f} h)": readme,
        f"X2 ({hours['X2']:.1f} h base)": sched, f"({hours['MX']:.1f} machine hours base)": sched,
        f"{len(matrix)} specimens": readme}
dec = rows("out/decision_thresholds.csv")
x2_1kw = [float(d["x2_threshold_at_or_below_W"]) for d in dec if d["laser"] == "1 kW" and d["case"].startswith("plate")]
want[f"about {round(sum(x2_1kw) / len(x2_1kw), -1):.0f} W"] = dmap
lots = {(x["site"], x["feedstock"], x["scope"]): x for x in rows("lots.csv")}
for site, fk in (("Utah", "NAB"), ("Utah", "CuNi"), ("Mines", "NAB"), ("Mines", "CuNi")):
    x = lots[(site, fk, "base")]
    want[f"| {x['used_g_ce30']} / {x['used_g_ce50']} / {x['used_g_ce70']} |"] = readme
small = re.search(r"\| 50% \| [0-9]+ \| [0-9]+ \| ([0-9]+) \|", summary).group(1)
want[f"{small} g needed at 50 % catchment"] = readme
absent = [k for k, doc in want.items() if k not in doc]
check("figures quoted in the docs match the outputs", not absent, "; ".join(absent))

# 11. the ingest script recovers a synthetic trial, and the committed example is current
ex = sorted((HERE / "results" / "example").rglob("*.*"))
ex_before = {p: p.read_bytes() for p in ex}
r = subprocess.run([PY, str(HERE / "results" / "ingest.py"), "--make-example"], cwd=HERE, capture_output=True, text=True)
check("ingest.py recovers the synthetic absorptance within 5 %", r.returncode == 0,
      (r.stdout.strip().splitlines() or [""])[-1] + (r.stderr.strip()[-200:] if r.returncode else ""))
ex_stale = [p.name for p in ex if p.read_bytes() != ex_before[p]]
check("results/example is current", ex and not ex_stale, ", ".join(ex_stale))

# 10. contacts
red = ROOT / "scripts" / "edison_redact.py"
r = subprocess.run([PY, str(red), "--check", str(HERE)], capture_output=True, text=True)
check("no e-mail addresses or phone numbers", r.returncode == 0, (r.stdout + r.stderr).strip()[:300])

width = max(len(n) for n, _, _ in results)
for name, ok, detail in results:
    print(f"{'pass' if ok else 'FAIL'}  {name.ljust(width)}  {detail}")
failed = [n for n, ok, _ in results if not ok]
print(f"{len(results) - len(failed)} of {len(results)} checks pass")
sys.exit(1 if failed else 0)
