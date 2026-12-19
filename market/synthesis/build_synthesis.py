"""Synthesis of DAL issue 568's five threads: one picture per anchor part.

Two steps:

    python market/synthesis/build_synthesis.py fetch   # re-read the five threads' files at the pinned commits
    python market/synthesis/build_synthesis.py         # build everything in market/synthesis/ from inputs/

``fetch`` reads each thread's files from GitHub at the commit pinned in ``PINS`` (both repositories are public), records
each file's sha256 in ``inputs/sources.json`` and writes small extracts to ``inputs/``. Nothing from the child branches
is merged here; the extracts keep only the columns this synthesis uses, so every number on the pages can be traced to
a thread file and a commit. The build step reads only ``inputs/`` and writes:

- ``summary.csv`` and ``summary.png``: one row per part;
- ``ranking.csv``, ``sensitivity.csv`` and ``sensitivity.png``: the ranking rule and how it holds up;
- ``P1-injector.md`` ... ``P6-horn.md``: one page per part, same layout;
- the generated blocks in ``README.md`` and ``CONSISTENCY.md`` (between ``<!-- BEGIN generated: x -->`` markers).
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import statistics
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
INP = HERE / "inputs"

DAL = "vertical-cloud-lab/digital-alloy-lab"
BYU = "vertical-cloud-lab/byu-vcl"

# The final PR of each thread and the commit read (issue 568's synthesis comment names the PRs; the heads after the
# last round of fixes from CONSISTENCY.md, as listed in PR 629's final refresh request of 19 December).
PINS = {
    "t1": dict(repo=DAL, pr=591, issue=570, branch="claude/issue-570-20261217-2131",
               commit="ecbe7c8e0902d4ab54fa1796ecb23cedf3e2af27", title="Thread 1: customers and market volumes"),
    "t2": dict(repo=DAL, pr=598, issue=571, branch="claude/issue-571-20261217-2131",
               commit="83c8b68346952dcb8288368a8ae2b9af053dd502", title="Thread 2: assemblies and test renders"),
    "t3": dict(repo=DAL, pr=590, issue=572, branch="claude/retry-issue-572-20261217-2207",
               commit="0270678da69721d73c7b0a1a928796b9d20801d1", title="Thread 3: qualification"),
    "t4": dict(repo=DAL, pr=626, issue=573, branch="claude/retry-issue-573-20261218-1534",
               commit="03bc3867862862693a870d981d749dd024118a1c", title="Thread 4: letters of intent"),
    "t5": dict(repo=BYU, pr=580, issue=579, branch="claude/issue-579-20261217-2131",
               commit="27ca4d1aa7c2228a5e23807f2126937c450b6b03", title="Thread 5: twin campaigns"),
    # earlier commits, used only by CONSISTENCY.md and the "before the fixes" scenarios. Thread 3 before its P3 fix
    # (a92010e): what threads 1, 2 and 5 read in the second round. Thread 1 before its C1 and C4 fixes (8d87766): what
    # thread 5 read until its P3 rerun. Thread 1 at the second round's head (1fa0c42): what thread 5's P3 rerun read.
    "t3_prev": dict(repo=DAL, pr=590, issue=572, branch="claude/retry-issue-572-20261217-2207",
                    commit="a92010e16296af06452385784465d8bce1ec8ca3",
                    title="Thread 3 before the P3 fix (read by threads 1, 2 and 5 in the second round)"),
    "t1_prev": dict(repo=DAL, pr=591, issue=570, branch="claude/issue-570-20261217-2131",
                    commit="8d8776629c996e4cd09d6052139b1fd93646607f",
                    title="Thread 1 before the C1 and C4 fixes (read by thread 5 until its P3 rerun)"),
    "t1_r2": dict(repo=DAL, pr=591, issue=570, branch="claude/issue-570-20261217-2131",
                  commit="1fa0c42aabb7791353d774131aeba5d6abdef9a5",
                  title="Thread 1 at the second round's head (read by thread 5's P3 rerun)"),
}

PARTS = ["P1-injector", "P2-tank", "P3-fuelnozzle", "P4-pylonbracket", "P5-kickbracket", "P6-horn"]
NAMES = {
    "P1-injector": "NASA 1.2K LOX/GH2 shear-coax injector PC020",
    "P2-tank": "SDL / Velo3D half-ESPA propellant tank",
    "P3-fuelnozzle": "GE LEAP fuel nozzle tip",
    "P4-pylonbracket": "Arconic A350 XWB pylon bracket",
    "P5-kickbracket": "F-22 cockpit kick-panel bracket",
    "P6-horn": "PolarCube 118.75 GHz corrugated feed horn",
}
SHORT = {"P1-injector": "LOX/H2 main injector", "P2-tank": "Ti propellant tank", "P3-fuelnozzle": "LEAP fuel nozzle tip",
         "P4-pylonbracket": "A350 pylon bracket", "P5-kickbracket": "F-22 kick-panel bracket",
         "P6-horn": "mm-wave feed horn (Al)"}
MATERIAL = {"P1-injector": "Inconel 625", "P2-tank": "Ti-6Al-4V", "P3-fuelnozzle": "CoCr (Co-28Cr-6Mo)",
            "P4-pylonbracket": "Ti-6Al-4V", "P5-kickbracket": "titanium (Ti-6Al-4V assumed), replacing aluminum",
            "P6-horn": "AlSi10Mg"}
ARMS = ["pkgfn", "bofn", "gp", "conventional"]
ARM_LABEL = {"pkgfn": "pKGFN (vertical lab)", "bofn": "BOFN (vertical lab)", "gp": "standard GP (vertical lab)",
             "conventional": "conventional lab"}
GATES = ["D1", "D2", "D3", "G1", "G2", "G3", "G4", "G5"]
DAYS_PER_MONTH = 30.44          # thread 1's conversion
HORIZON = 1826                  # thread 5's five-year horizon, days
REGIONAL = ("utah", "intermountain-west")
STRONG = 12                     # thread 4's likelihood x value; 12 and up is its upper tier

# Thread 2's media. The per-part cuts are assets of a draft release (visible to repository members only); the full
# cut is on YouTube, unlisted, with these chapter times (six-parts-full-cut.chapters.txt on that draft release, sha256
# d6a09f8d98440..., as listed in the release's SHA256SUMS; the full cut re-spliced on 18 December without P3's engine
# scene, 10:02).
YOUTUBE = "https://www.youtube.com/watch?v=sNtYsQkBKns"
T2_MEDIA = {
    "P1-injector": (27, "0:27", "the injector at the head of the chamber"),
    "P2-tank": (138, "2:18", "the tank on the propulsion deck"),
    "P3-fuelnozzle": (284, "4:44", "the tip in its swirler cup"),
    "P4-pylonbracket": (370, "6:10", "the bracket on a pylon rib, holding a harness clamp"),
    "P5-kickbracket": (441, "7:21", "the bracket on the floor against the left kick panel"),
    "P6-horn": (509, "8:29", "the horn on the receiver, facing the reflector"),
}
T2_RELEASE = f"https://github.com/{DAL}/releases"


# ------------------------------------------------------------------------------------------------- helpers
def url_blob(key: str, path: str) -> str:
    p = PINS[key]
    return f"https://github.com/{p['repo']}/blob/{p['commit']}/{path}"


def url_raw(key: str, path: str) -> str:
    p = PINS[key]
    return f"https://raw.githubusercontent.com/{p['repo']}/{p['commit']}/{path}"


def url_pr(key: str) -> str:
    p = PINS[key]
    return f"https://github.com/{p['repo']}/pull/{p['pr']}"


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], cols: list[str] | None = None) -> None:
    cols = cols or list(rows[0].keys())
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def num(x, default=None):
    try:
        if x is None or str(x).strip() == "":
            return default
        return float(str(x).replace(",", ""))
    except ValueError:
        return default


def money(x, digits=3) -> str:
    """$47.2M, $725K, $9,500. Three significant figures by default."""
    if x is None:
        return "n/a"
    x = float(x)
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1e9:
        return f"{sign}${x / 1e9:.{max(0, digits - 1 - int(math.log10(x / 1e9)))}f}B"
    if x >= 1e6:
        v = x / 1e6
        return f"{sign}${v:.{max(0, digits - 1 - int(math.log10(v)))}f}M"
    if x >= 1e4:
        v = x / 1e3
        if abs(v - round(v)) < 1e-9:
            return f"{sign}${v:,.0f}K"
        return f"{sign}${v:.{max(0, digits - 1 - int(math.log10(v)))}f}K"
    return f"{sign}${x:,.0f}"


def n0(x) -> str:
    return "n/a" if x is None else f"{float(x):,.0f}"


def months(days) -> float:
    return days / DAYS_PER_MONTH


def replace_block(text: str, name: str, body: str) -> str:
    """Replace the text between <!-- BEGIN generated: name --> and <!-- END generated: name -->."""
    pat = re.compile(rf"(<!-- BEGIN generated: {re.escape(name)} -->\n).*?(<!-- END generated: {re.escape(name)} -->)",
                     re.S)
    if not pat.search(text):
        raise KeyError(f"no generated block '{name}'")
    return pat.sub(lambda m: m.group(1) + body.rstrip("\n") + "\n" + m.group(2), text)


# ------------------------------------------------------------------------------------------------- fetch
def _get(key: str, path: str) -> bytes:
    req = urllib.request.Request(url_raw(key, path), headers={"User-Agent": "dal-synthesis"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def fetch() -> None:
    INP.mkdir(exist_ok=True)
    srcs: dict = {}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")

    def take(key, path):
        data = _get(key, path)
        srcs.setdefault(key, dict(PINS[key], files={}))["files"][path] = dict(
            sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), read_utc=now, url=url_blob(key, path))
        return data

    def rows_of(data: bytes) -> list[dict]:
        return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))

    # thread 1: market/part_volumes.csv (every row, the columns used here)
    t1 = rows_of(take("t1", "market/part_volumes.csv"))
    t1_cols = ["part_id", "part_short", "counted_short", "part", "market_family", "scope", "customer_type", "role",
               "counts_in_total", "example_buyers", "material", "incumbent_supplier_process", "unit_counted",
               "units_low", "units_mid", "units_high", "price_am_usd_low", "price_am_usd_mid", "price_am_usd_high",
               "price_conv_usd_low", "price_conv_usd_mid", "price_conv_usd_high", "lead_am_weeks_low",
               "lead_am_weeks_high", "lead_conv_weeks_low", "lead_conv_weeks_high", "annual_spend_usd_low",
               "annual_spend_usd_mid", "annual_spend_usd_high", "am_savings_vs_conv_usd_per_yr_mid",
               "qual_difficulty_1to5", "qual_cost_usd_low", "qual_cost_usd_high", "qual_time_months_low",
               "qual_time_months_high", "benefit_usd_per_yr_mid", "value_per_month_earlier_usd_mid",
               "faster_qual_value_usd_mid", "status"]
    write_csv(INP / "t1_part_volumes.csv", t1, t1_cols)
    take("t1", "market/README.md")
    take("t1", "market/build_part_volumes.py")

    # thread 2: test order and visibility; the stills are linked, not copied
    write_csv(INP / "t2_test_order.csv", rows_of(take("t2", "assemblies/test_order.csv")))
    vis = [r for r in rows_of(take("t2", "assemblies/visibility_summary.csv")) if r["shot"] == "assembly"]
    write_csv(INP / "t2_visibility_assembly.csv", vis)
    take("t2", "assemblies/README.md")
    take("t2", "assemblies/scripts/narration.py")

    # thread 3: summary, gates and the test matrix (the columns used here)
    s3 = rows_of(take("t3", "qualification/summary.csv"))
    write_csv(INP / "t3_summary.csv", s3, [c for c in s3[0] if not c.startswith("critical_path_")] + ["critical_path_mid"])
    write_csv(INP / "t3_gates.csv", rows_of(take("t3", "qualification/gates.csv")))
    tm_cols = ["part_id", "row_id", "level", "kind", "gate", "sequence", "test", "standard", "specimens",
               "specimens_unit", "route", "cost_low_usd", "cost_high_usd", "days_low", "days_high", "byu_or_outside",
               "lab", "depends_on"]
    write_csv(INP / "t3_tests.csv", rows_of(take("t3", "qualification/test_matrix.csv")), tm_cols)
    take("t3", "qualification/README.md")
    # thread 3 before its P3 fix (a92010e), which threads 1, 2 and 5 read: the summary, and the part-level tests in
    # order with their days and dollars (P3-T09, the engine row, is among them)
    p3 = rows_of(take("t3_prev", "qualification/test_matrix.csv"))
    write_csv(INP / "t3_prev_sequence.csv", [r for r in p3 if r["sequence"]],
              ["part_id", "row_id", "gate", "sequence", "test", "cost_low_usd", "cost_high_usd", "days_low",
               "days_high", "depends_on"])
    write_csv(INP / "t3_prev_summary.csv", rows_of(take("t3_prev", "qualification/summary.csv")),
              ["part_id", "rows", "cost_low", "cost_mid", "cost_high", "days_low", "days_mid", "days_high"])
    # thread 1 before its C1 and C4 fixes (8d87766), which thread 5 read: the six total rows
    write_csv(INP / "t1_prev_totals.csv",
              [r for r in rows_of(take("t1_prev", "market/part_volumes.csv")) if r["customer_type"] == "all (total)"],
              ["part_id", "price_am_usd_mid", "annual_spend_usd_mid", "benefit_usd_per_yr_mid",
               "value_per_month_earlier_usd_mid", "lead_am_weeks_low", "lead_am_weeks_high", "qual_cost_usd_low",
               "qual_cost_usd_high", "qual_time_months_low", "qual_time_months_high"])

    # thread 1 at the second round's head (1fa0c42), which thread 5's P3 rerun copied: only its sha256 is used (C3)
    take("t1_r2", "market/part_volumes.csv")

    # thread 4: the ranked targets, without named people or e-mail drafts
    t4 = rows_of(take("t4", "market/loi_targets.csv"))
    write_csv(INP / "t4_targets.csv", t4,
              ["rank", "score", "part_id", "part_rank", "target", "unit_or_program", "location", "region",
               "target_type", "sector", "relation_to_part", "role_to_approach", "gain", "letter_volume",
               "letter_qualification_route", "letter_they_provide", "likelihood", "value", "confidence"])
    take("t4", "market/LOI_README.md")
    take("t4", "market/loi_letters.md")

    # thread 5: summary.json flattened for its three runs (the head, with P3 rerun on thread 3 at 0270678; the run
    # reported at 394e5fa, kept in before-394e5fa/; and the run before the property checks, kept in before-4cd5c94/),
    # the P3 campaigns of the head, of 394e5fa and of the control (P3 on a92010e on the rerun's runner), the inputs it
    # copied, and its network definitions
    def flatten(s5, tag):
        gates, parts = [], []
        for pid, arms in s5["parts"].items():
            for arm, a in arms.items():
                for g, d in a["gates"].items():
                    gates.append(dict(part_id=pid, arm=arm, gate=g, n=d["n"], reached=d["reached"],
                                      median=d["median"], p25=d["p25"], p75=d["p75"], min=d["min"], max=d["max"],
                                      usd_median=d["usd_median"]))
                parts.append(dict(part_id=pid, arm=arm,
                                  **{k: v for k, v in a.items() if k not in ("gates", "value_source")}))
        write_csv(INP / f"t5{tag}_gates.csv", gates)
        write_csv(INP / f"t5{tag}_arms.csv", parts)
    flatten(json.loads(take("t5", "vertical-lab/out/parts6/summary.json")), "")
    flatten(json.loads(take("t5", "vertical-lab/out/parts6/before-394e5fa/summary.json")), "_r2")
    flatten(json.loads(take("t5", "vertical-lab/out/parts6/before-4cd5c94/summary.json")), "_before")

    def p3_runs(path, out):
        rows = []
        for line in take("t5", path).decode().splitlines():
            r = json.loads(line) if line.strip() else None
            if r and r["part"] == "P3-fuelnozzle":
                g4 = r["gates_counts"].get("G4") or {}
                rows.append(dict(arm=r["arm"], seed=r["seed"], q_theta=r["q_theta"], G3=r["gates_d"].get("G3"),
                                 G4=r["gates_d"].get("G4"), G5=r["gates_d"].get("G5"),
                                 programs=r["counts"]["programs"], qual_fail=r["counts"]["qual_fail"],
                                 g4_programs=g4.get("programs", ""), g4_qual_fail=g4.get("qual_fail", ""),
                                 spend_qual_usd=r["spend_usd"].get("qual"), tag=r.get("tag", ""),
                                 matrix=r["sources"]["gates"]["commit"][:7]))
        write_csv(INP / out, sorted(rows, key=lambda r: (r["arm"], r["seed"])))
    p3_runs("vertical-lab/out/parts6/runs/runs.jsonl", "t5_p3_runs.csv")
    p3_runs("vertical-lab/out/parts6/before-394e5fa/runs.jsonl", "t5_r2_p3_runs.csv")
    p3_runs("vertical-lab/out/parts6/runs/p3_control_a92010e.jsonl", "t5_p3_control.csv")
    for p in ("vertical-lab/out/parts6/sources/sources.json", "vertical-lab/out/parts6/sources/part_volumes.csv",
              "vertical-lab/out/parts6/sources/test_matrix.csv", "vertical-lab/out/parts6/tables.md",
              "vertical-lab/out/parts6/compare.md", "vertical-lab/out/parts6/README.md",
              "vertical-lab/out/parts6/before-394e5fa/README.md", "vertical-lab/out/parts6/runs/env_p3_rerun.json",
              "vertical-lab/out/parts6/why_conventional_p6.md", "vertical-lab/out/parts6/why_conventional_p3.md",
              "vertical-lab/twin/parts6/network.py", "vertical-lab/twin/parts6/sources_map.py",
              "vertical-lab/twin/parts6/engine.py", "vertical-lab/twin/parts6/compare.py"):
        take("t5", p)
    (INP / "sources.json").write_text(json.dumps(srcs, indent=1) + "\n")
    print("fetched", sum(len(v["files"]) for v in srcs.values()), "files")


# ------------------------------------------------------------------------------------------------- load
def load() -> dict:
    t1 = read_csv(INP / "t1_part_volumes.csv")
    D = dict(
        t1=t1,
        t1_total={r["part_id"]: r for r in t1 if r["customer_type"] == "all (total)"},
        t2_order=read_csv(INP / "t2_test_order.csv"),
        t2_vis={r["part_id"]: r for r in read_csv(INP / "t2_visibility_assembly.csv")},
        t3_sum={r["part_id"]: r for r in read_csv(INP / "t3_summary.csv")},
        t3_gates=read_csv(INP / "t3_gates.csv"),
        t3_tests=read_csv(INP / "t3_tests.csv"),
        t3_prev_seq=read_csv(INP / "t3_prev_sequence.csv"),
        t3_prev_sum={r["part_id"]: r for r in read_csv(INP / "t3_prev_summary.csv")},
        t1_prev={r["part_id"]: r for r in read_csv(INP / "t1_prev_totals.csv")},
        t4=read_csv(INP / "t4_targets.csv"),
        t5_gates=read_csv(INP / "t5_gates.csv"),
        t5_arms={(r["part_id"], r["arm"]): r for r in read_csv(INP / "t5_arms.csv")},
        t5_r2_gates=read_csv(INP / "t5_r2_gates.csv"),
        t5_r2_arms={(r["part_id"], r["arm"]): r for r in read_csv(INP / "t5_r2_arms.csv")},
        t5_before_gates=read_csv(INP / "t5_before_gates.csv"),
        t5_before_arms={(r["part_id"], r["arm"]): r for r in read_csv(INP / "t5_before_arms.csv")},
        t5_p3_runs=read_csv(INP / "t5_p3_runs.csv"),
        t5_r2_p3_runs=read_csv(INP / "t5_r2_p3_runs.csv"),
        t5_p3_control=read_csv(INP / "t5_p3_control.csv"),
        sources=json.loads((INP / "sources.json").read_text()),
    )
    D["t5"] = {(r["part_id"], r["arm"], r["gate"]): r for r in D["t5_gates"]}
    D["t5_r2"] = {(r["part_id"], r["arm"], r["gate"]): r for r in D["t5_r2_gates"]}
    D["t5_before"] = {(r["part_id"], r["arm"], r["gate"]): r for r in D["t5_before_gates"]}
    return D


def t5_cell(D, pid, arm, gate, which="t5") -> dict:
    """One gate of one arm on one part: thread 5's head ("t5"), the run reported at 394e5fa ("t5_r2") or the run at
    4cd5c94, before the property checks ("t5_before")."""
    r = D[which][(pid, arm, gate)]
    n, reached = int(r["n"]), int(r["reached"])
    med = num(r["median"])
    return dict(n=n, reached=reached, median=med, p25=num(r["p25"]), p75=num(r["p75"]),
                usd=num(r["usd_median"]), hit=med is not None and med <= HORIZON)


def fmt_cell(c: dict) -> str:
    def d(x):
        return "not reached" if x is None or x > HORIZON else f"{x:,.0f}"
    head = f"**{d(c['median'])}**"
    band = d(c["p25"]) if d(c["p25"]) == d(c["p75"]) == "not reached" else f"{d(c['p25'])}-{d(c['p75'])}"
    return f"{head} ({band}; {c['reached']}/{c['n']})"


def targets_of(D, pid) -> list[dict]:
    return sorted([r for r in D["t4"] if r["part_id"] == pid], key=lambda r: int(r["part_rank"]))


# ------------------------------------------------------------------------------------------------- summary
def summary_rows(D) -> list[dict]:
    out = []
    for pid in PARTS:
        t1 = D["t1_total"][pid]
        s3 = D["t3_sum"][pid]
        tg = targets_of(D, pid)
        reg = [r for r in tg if r["region"] in REGIONAL]
        vert = {a: t5_cell(D, pid, a, "G5") for a in ("pkgfn", "bofn", "gp")}
        conv = t5_cell(D, pid, "conventional", "G5")
        g4p, g4c = t5_cell(D, pid, "pkgfn", "G4"), t5_cell(D, pid, "conventional", "G4")
        vmeds = [c["median"] for c in vert.values() if c["hit"]]
        out.append(dict(
            part_id=pid, part=NAMES[pid], material=MATERIAL[pid],
            units_counted=t1["counted_short"],
            units_low=n0(num(t1["units_low"])).replace(",", ""), units_mid=n0(num(t1["units_mid"])).replace(",", ""),
            units_high=n0(num(t1["units_high"])).replace(",", ""),
            price_am_usd_mid=n0(num(t1["price_am_usd_mid"])).replace(",", ""),
            annual_value_usd_low=t1["annual_spend_usd_low"], annual_value_usd_mid=t1["annual_spend_usd_mid"],
            annual_value_usd_high=t1["annual_spend_usd_high"],
            benefit_new_alloy_usd_per_yr_mid=t1["benefit_usd_per_yr_mid"],
            qual_cost_usd_low=s3["cost_low"], qual_cost_usd_mid=s3["cost_mid"], qual_cost_usd_high=s3["cost_high"],
            qual_months_low=f"{months(num(s3['days_low'])):.1f}", qual_months_mid=f"{months(num(s3['days_mid'])):.1f}",
            qual_months_high=f"{months(num(s3['days_high'])):.1f}",
            qual_rows=s3["rows"], qual_rows_byu=s3["rows_byu"], qual_rows_byu_outside=s3["rows_byu_outside"],
            qual_cost_share_byu_mid=f"{(num(s3['cost_mid_byu']) + num(s3['cost_mid_byu_outside'])) / num(s3['cost_mid']):.2f}",
            twin_g5_days_vertical_pkgfn=f"{vert['pkgfn']['median']:.0f}" if vert["pkgfn"]["hit"] else "",
            twin_g5_days_vertical_pkgfn_p25=f"{vert['pkgfn']['p25']:.0f}" if vert["pkgfn"]["p25"] else "",
            twin_g5_days_vertical_pkgfn_p75=(f"{vert['pkgfn']['p75']:.0f}" if vert["pkgfn"]["p75"] and
                                             vert["pkgfn"]["p75"] <= HORIZON else ""),
            twin_g5_seeds_vertical_pkgfn=f"{vert['pkgfn']['reached']}/{vert['pkgfn']['n']}",
            twin_g5_days_vertical_fastest_arm=f"{min(vmeds):.0f}" if vmeds else "",
            twin_g5_vertical_fastest_arm=min(vert, key=lambda a: vert[a]["median"] if vert[a]["hit"] else 1e9),
            twin_g5_days_vertical_slowest_arm=f"{max(vmeds):.0f}" if vmeds else "",
            twin_g5_days_conventional=f"{conv['median']:.0f}" if conv["hit"] else "",
            twin_g5_seeds_conventional=f"{conv['reached']}/{conv['n']}",
            twin_g4_days_vertical_pkgfn=f"{g4p['median']:.0f}" if g4p["hit"] else "",
            twin_g4_days_conventional=f"{g4c['median']:.0f}" if g4c["hit"] else "",
            loi_targets_ranked=len(tg), loi_targets_utah=sum(r["region"] == "utah" for r in tg),
            loi_targets_intermountain_west=len(reg),
            loi_targets_regional_score12=sum(int(r["score"]) >= STRONG for r in reg),
            loi_top_target=tg[0]["target"], loi_top_score=tg[0]["score"],
        ))
    return out


# ------------------------------------------------------------------------------------------------- ranking
RULE = ("Score = annual value (units x printed price, mid) / qualification cost (mid) x letter-of-intent targets in "
        "Utah and the rest of the Intermountain West; pursue the highest score first.")


def rank_order(scores: dict) -> list[str]:
    return sorted(scores, key=lambda p: -scores[p])


def score_parts(inp: dict) -> dict:
    return {p: inp[p]["value"] / inp[p]["cost"] * inp[p]["targets"] for p in inp}


def base_inputs(D) -> dict:
    out = {}
    for p in PARTS:
        t1, s3 = D["t1_total"][p], D["t3_sum"][p]
        tg = targets_of(D, p)
        reg = [r for r in tg if r["region"] in REGIONAL]
        out[p] = dict(
            value=num(t1["annual_spend_usd_mid"]), value_low=num(t1["annual_spend_usd_low"]),
            value_high=num(t1["annual_spend_usd_high"]),
            cost=num(s3["cost_mid"]), cost_low=num(s3["cost_low"]), cost_high=num(s3["cost_high"]),
            targets=len(reg), targets_low=sum(int(r["score"]) >= STRONG for r in reg), targets_high=len(tg),
            benefit=num(t1["benefit_usd_per_yr_mid"]), share=len(reg) / len(tg),
            g5_years=t5_cell(D, p, "pkgfn", "G5")["median"] / 365.25,
            units=num(t1["units_mid"]), price=num(t1["price_am_usd_mid"]),
        )
    return out


def ranking(D) -> tuple[list[dict], list[dict]]:
    base = base_inputs(D)
    s0 = score_parts(base)
    order0 = rank_order(s0)
    rows = []
    for i, p in enumerate(order0, 1):
        b = base[p]
        rows.append(dict(rank=i, part_id=p, score=f"{s0[p]:.1f}", annual_value_usd_mid=f"{b['value']:.0f}",
                         qual_cost_usd_mid=f"{b['cost']:.0f}", value_per_qual_dollar=f"{b['value'] / b['cost']:.2f}",
                         loi_targets_intermountain_west=b["targets"]))

    scen = []

    def add(sid, group, what, inp, part="", inp_name="", level=""):
        sc = score_parts(inp)
        order = rank_order(sc)
        scen.append(dict(scenario=sid, group=group, description=what, part_moved=part, input=inp_name, level=level,
                         order=" > ".join(o.split("-")[0] for o in order),
                         top1_holds=order[0] == order0[0], top3_holds=set(order[:3]) == set(order0[:3]),
                         order_holds=order == order0,
                         **{f"rank_{p.split('-')[0]}": order.index(p) + 1 for p in PARTS},
                         **{f"score_{p.split('-')[0]}": f"{sc[p]:.1f}" for p in PARTS}))

    add("base", "base", "every input at its mid estimate", base)
    labels = dict(value="annual value (thread 1 low or high)", cost="qualification cost (thread 3 low or high)",
                  targets="regional targets (low: only those scoring 12 or more; high: every target, any region)")
    for p in PARTS:
        for key in ("value", "cost", "targets"):
            for lev in ("low", "high"):
                inp = {q: dict(base[q]) for q in PARTS}
                inp[p][key] = base[p][f"{key}_{lev}"]
                add(f"oat-{p.split('-')[0]}-{key}-{lev}", "one at a time",
                    f"{p} {labels[key].split(' (')[0]} at its {lev} estimate", inp, p, key, lev)
    # every input of one part at its end least favorable to that part, then most favorable
    for p in PARTS:
        for lev, (v, c, t) in (("worst", ("value_low", "cost_high", "targets_low")),
                               ("best", ("value_high", "cost_low", "targets_high"))):
            inp = {q: dict(base[q]) for q in PARTS}
            inp[p].update(value=base[p][v], cost=base[p][c], targets=base[p][t])
            add(f"joint-{p.split('-')[0]}-{lev}", "all three inputs of one part",
                f"{p}: annual value, qualification cost and regional targets all at the end {lev} for it", inp, p,
                "all", lev)
    # variants of the rule
    inp = {q: dict(base[q], value=base[q]["benefit"]) for q in PARTS}
    add("rule-benefit", "rule variant", "value = thread 1's yearly benefit of a qualified new alloy or process, "
        "instead of the annual value", inp)
    inp = {q: dict(base[q], targets=base[q]["share"]) for q in PARTS}
    add("rule-share", "rule variant", "weight = share of the part's targets that are regional, instead of their "
        "count", inp)
    inp = {q: dict(base[q], targets=base[q]["targets_low"]) for q in PARTS}
    add("rule-strong", "rule variant", "weight = regional targets scoring 12 or more only (every part at once)", inp)
    inp = {q: dict(base[q], cost=base[q]["cost"] * base[q]["g5_years"]) for q in PARTS}
    add("rule-time", "rule variant", "also divide by the twin's years to G5 (pKGFN median seed)", inp)
    # the inputs as they were before the fixes of CONSISTENCY.md landed, each on its own and then both: what moved
    prev2 = num(D["t1_prev"]["P2-tank"]["annual_spend_usd_mid"])
    inp = {q: dict(base[q]) for q in PARTS}
    inp["P2-tank"]["value"] = prev2
    add("prefix-P2-price", "before the fixes", f"P2 at thread 1's earlier mid price of $40,000 a tank (annual value "
        f"{money(prev2)}, as at {PINS['t1_prev']['commit'][:7]}), instead of SDL's 2025 $60,000 (C4)", inp, "P2-tank",
        "value", "before")
    prev3 = num(D["t3_prev_sum"]["P3-fuelnozzle"]["cost_mid"])
    inp = {q: dict(base[q]) for q in PARTS}
    inp["P3-fuelnozzle"]["cost"] = prev3
    add("prefix-P3-engine", "before the fixes", f"P3 with the engine tests (P3-T09) still in its qualification cost, "
        f"{money(prev3)} mid as at {PINS['t3_prev']['commit'][:7]}, instead of {money(base['P3-fuelnozzle']['cost'])} (C9)",
        inp, "P3-fuelnozzle", "cost", "before")
    inp = {q: dict(base[q]) for q in PARTS}
    inp["P2-tank"]["value"] = prev2
    inp["P3-fuelnozzle"]["cost"] = prev3
    add("prefix-both", "before the fixes", "both: the order this synthesis reported before the fixes", inp, "",
        "value, cost", "before")
    return rows, scen


# ------------------------------------------------------------------------------------------------- figures
def fig_summary(rows: list[dict], rank: list[dict], path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    matplotlib.rcParams["text.parse_math"] = False      # dollar signs are text, not math
    TXT, TXT2, RULE_C, ZEBRA, ACC = "#191919", "#666666", "#d9d9d9", "#f5f5f5", "#257de0"
    rk = {r["part_id"]: r["rank"] for r in rank}
    cols = [("Part", 0.0, "left"), ("Annual value\nunits \u00d7 price, mid", 0.315, "right"),
            ("Qualification cost\nmid (range)", 0.43, "right"), ("Months to qualify\nmid (range)", 0.555, "right"),
            ("Twin: days to G5\nvertical lab (pKGFN)", 0.68, "right"), ("Twin: days to G5\nconventional lab", 0.795, "right"),
            ("Letter targets\nranked / regional", 0.905, "right"), ("Rank", 0.97, "right")]
    fig = plt.figure(figsize=(13.6, 5.6), dpi=150)
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0.0, 0.975, "Six anchor parts, five threads: the summary", fontsize=15, color=TXT, weight="bold", va="top")
    ax.text(0.0, 0.915, "Market (thread 1), qualification (thread 3), simulated campaigns on the twin (thread 5) and "
            "letters of intent (thread 4). Days count from the day the money arrives.", fontsize=9.5, color=TXT2,
            va="top")
    top, row_h = 0.80, 0.105
    for name, x, ha in cols:
        ax.text(x + (0.0 if ha == "left" else 0.0), top, name, fontsize=9, color=TXT2, ha=ha, va="bottom",
                linespacing=1.25)
    ax.plot([0, 0.975], [top - 0.012, top - 0.012], color="#bdbdbd", lw=0.8)
    for i, r in enumerate(sorted(rows, key=lambda r: rk[r["part_id"]])):
        y = top - 0.012 - (i + 0.5) * row_h
        if i % 2 == 1:
            ax.add_patch(plt.Rectangle((0, y - row_h / 2), 0.975, row_h, color=ZEBRA, lw=0, zorder=0))
        first = rk[r["part_id"]] == 1
        ax.text(0.0, y + 0.017, r["part_id"], fontsize=10.5, color=TXT, weight="bold", va="center")
        ax.text(0.0, y - 0.022, SHORT[r["part_id"]] + ", " + r["material"].split(" (")[0].split(",")[0],
                fontsize=8.5, color=TXT2, va="center")
        conv = r["twin_g5_days_conventional"]
        conv_txt = f"{int(conv):,}" if conv else f"> {HORIZON:,}"
        conv_sub = f"{r['twin_g5_seeds_conventional']} seeds"
        cells = [
            (money(num(r["annual_value_usd_mid"])), f"{int(r['units_mid']):,} \u00d7 {money(num(r['price_am_usd_mid']))}"),
            (money(num(r["qual_cost_usd_mid"])),
             f"{money(num(r['qual_cost_usd_low']))}-{money(num(r['qual_cost_usd_high']))}"),
            (f"{float(r['qual_months_mid']):.0f}", f"{float(r['qual_months_low']):.0f}-{float(r['qual_months_high']):.0f}"),
            (f"{int(r['twin_g5_days_vertical_pkgfn']):,}", f"{r['twin_g5_seeds_vertical_pkgfn']} seeds"),
            (conv_txt, conv_sub),
            (f"{r['loi_targets_ranked']} / {r['loi_targets_intermountain_west']}",
             f"{r['loi_targets_utah']} in Utah"),
            (f"{rk[r['part_id']]}", ""),
        ]
        for (name, x, ha), (main, sub) in zip(cols[1:], cells):
            ax.text(x, y + 0.017, main, fontsize=10.5, color=ACC if (first and name == "Rank") else TXT, ha=ha,
                    va="center", weight="bold" if name == "Rank" else "normal")
            if sub:
                ax.text(x, y - 0.022, sub, fontsize=8, color=TXT2, ha=ha, va="center")
    yb = top - 0.012 - 6 * row_h
    ax.plot([0, 0.975], [yb, yb], color=RULE_C, lw=0.8)
    ax.text(0.0, yb - 0.03, "Rank: " + RULE.replace(" x ", " × ").replace(" / ", " ÷ ") +
            "\nRegional = Utah plus the rest of the Intermountain West (thread 4's region column). Qualification: "
            "thread 3's mid case; twin: median seed of 24, five-year horizon (1,826 days). Every number is an estimate "
            "or a simulation.\n\"> 1,826\": the median seed did not reach G5 within the five years; P5's G5 includes thread 3's "
            "in-service evaluation (365-2,190 days).\nP3's twin days come from thread 5's rerun without the engine tests, "
            "on another machine than the other five parts (CONSISTENCY.md, C10).", fontsize=8.3, color=TXT2, va="top", linespacing=1.35)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


def fig_sensitivity(scen: list[dict], rank: list[dict], path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    matplotlib.rcParams["text.parse_math"] = False
    TXT, TXT2, GRID, RANGE, ACC = "#191919", "#666666", "#e6e6e6", "#b6d5f8", "#257de0"
    order = [r["part_id"] for r in rank]
    use = [s for s in scen if s["group"] in ("one at a time", "all three inputs of one part")]
    fig, ax = plt.subplots(figsize=(8.6, 4.2), dpi=150)
    for i, p in enumerate(order):
        k = f"rank_{p.split('-')[0]}"
        rs = [s[k] for s in use]
        oat = [s[k] for s in use if s["group"] == "one at a time"]
        y = len(order) - 1 - i
        ax.plot([min(rs), max(rs)], [y, y], color=RANGE, lw=7, solid_capstyle="round", zorder=1)
        ax.plot([min(oat), max(oat)], [y, y], color="#6aabf1", lw=7, solid_capstyle="round", zorder=2)
        ax.scatter([i + 1], [y], s=90, color=ACC, zorder=3, edgecolors="white", linewidths=2)
        ax.text(0.45, y, f"{p}", ha="right", va="center", fontsize=10, color=TXT)
        n_same = sum(s[k] == i + 1 for s in use if s["group"] == "one at a time")
        ax.text(6.55, y, f"same rank in {n_same} of 36", ha="left", va="center", fontsize=8.5, color=TXT2)
    ax.set_xlim(-0.9, 8.1)
    ax.set_ylim(-0.7, len(order) - 0.3)
    ax.set_xticks(range(1, 7))
    ax.set_xticklabels([f"{i}" for i in range(1, 7)], color=TXT2, fontsize=9)
    ax.set_yticks([])
    for x in range(1, 7):
        ax.axvline(x, color=GRID, lw=0.8, zorder=0)
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel("rank (1 = pursue first)", color=TXT2, fontsize=9)
    ax.set_title("How the ranking holds when inputs move to their low or high estimates", loc="left", fontsize=11,
                 color=TXT)
    fig.text(0.05, 0.035, "Dot: rank at the mid estimates. Dark band: ranks across the 36 one-at-a-time moves (one "
             "input of one part to its low or high).\nLight band: also the 12 joint moves (all three inputs of one "
             "part at the end worst, then best, for it).", fontsize=8, color=TXT2, va="bottom")
    fig.subplots_adjust(left=0.05, right=0.98, top=0.9, bottom=0.3)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


# ------------------------------------------------------------------------------------------------- markdown
def md_summary(rows: list[dict], rank: list[dict]) -> str:
    rk = {r["part_id"]: r["rank"] for r in rank}
    L = ["| Rank | Part | Annual value, mid (units \u00d7 printed price) | Qualification cost, mid (low-high) | "
         "Months to qualify, mid (low-high) | Twin: days to G5, vertical lab (pKGFN) | Twin: days to G5, "
         "conventional lab | Letter targets: ranked / Utah + Intermountain West / Utah |",
         "|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: rk[r["part_id"]]):
        pid = r["part_id"]
        conv = r["twin_g5_days_conventional"]
        conv_txt = (f"{int(conv):,}" if conv else f"not reached by day {HORIZON:,}") + \
            f" ({r['twin_g5_seeds_conventional']} seeds reach it)"
        L.append(
            f"| {rk[pid]} | [`{pid}`]({pid}.md) {SHORT[pid]} | {money(num(r['annual_value_usd_mid']))} "
            f"({int(r['units_mid']):,} \u00d7 {money(num(r['price_am_usd_mid']))}) | "
            f"{money(num(r['qual_cost_usd_mid']))} ({money(num(r['qual_cost_usd_low']))}-"
            f"{money(num(r['qual_cost_usd_high']))}) | {float(r['qual_months_mid']):.0f} "
            f"({float(r['qual_months_low']):.0f}-{float(r['qual_months_high']):.0f}) | "
            f"{int(r['twin_g5_days_vertical_pkgfn']):,} ({r['twin_g5_seeds_vertical_pkgfn']} seeds) | {conv_txt} | "
            f"{r['loi_targets_ranked']} / {r['loi_targets_intermountain_west']} / {r['loi_targets_utah']} |")
    return "\n".join(L) + "\n"


def _per_dollar(v: float) -> str:
    return f"${v:.0f}" if v >= 10 else f"${v:.1f}"


def md_ranking(rank: list[dict], scen: list[dict], base: dict) -> str:
    """The ranking table, with how often each part keeps its rank in the sensitivity scenarios."""
    oat = [x for x in scen if x["group"] == "one at a time"]
    both = [x for x in scen if x["group"] in ("one at a time", "all three inputs of one part")]
    L = [f"**Rule.** {RULE}", "",
         "| Rank | Part | Annual value, mid | Qualification cost, mid | Annual value per qualification dollar | "
         "Regional letter targets (of all ranked) | Score | Same rank in the 36 one-at-a-time moves | "
         "Rank range: one at a time; also moving all three inputs of a part |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rank:
        pid = r["part_id"]
        k = f"rank_{pid.split('-')[0]}"
        same = sum(x[k] == r["rank"] for x in oat)
        r1 = (min(x[k] for x in oat), max(x[k] for x in oat))
        r2 = (min(x[k] for x in both), max(x[k] for x in both))
        L.append(f"| {r['rank']} | [`{pid}`]({pid}.md) {SHORT[pid]} | {money(num(r['annual_value_usd_mid']))} | "
                 f"{money(num(r['qual_cost_usd_mid']))} | {_per_dollar(float(r['value_per_qual_dollar']))} | "
                 f"{r['loi_targets_intermountain_west']} ({base[pid]['targets_high']}) | {r['score']} | "
                 f"{same} of 36 | {r1[0]}-{r1[1]}; {r2[0]}-{r2[1]} |")
    return "\n".join(L) + "\n"


def _moved(x: dict, base: dict) -> str:
    """Say what a scenario moved, with the amounts."""
    p, key, lev = x["part_moved"], x["input"], x["level"]
    if x["group"] == "one at a time":
        v = base[p][f"{key}_{lev}"]
        mid = base[p][key]
        f = money if key in ("value", "cost") else (lambda n: f"{n:.0f}")
        what = {"value": "annual value", "cost": "qualification cost", "targets": "regional targets"}[key]
        extra = {"targets": {"low": " (only those scoring 12 or more)", "high": " (every target, any region)"}[lev]
                 } .get(key, "")
        return f"{p} {what} at its {lev} estimate, {f(v)}{extra} instead of {f(mid)}"
    if x["group"] == "all three inputs of one part":
        ends = (("value_low", "cost_high", "targets_low") if lev == "worst" else ("value_high", "cost_low", "targets_high"))
        b = base[p]
        return (f"{p} at its {lev}: annual value {money(b[ends[0]])}, qualification cost {money(b[ends[1]])}, "
                f"{b[ends[2]]:.0f} targets")
    return x["description"]


def md_sensitivity(scen: list[dict], base: dict) -> str:
    groups = [("one at a time", "One input of one part to its low or high estimate (6 parts x 3 inputs x 2 ends)"),
              ("all three inputs of one part", "All three inputs of one part at once, at the ends worst and best for it"),
              ("rule variant", "Other versions of the rule"),
              ("before the fixes", "The two inputs the fixes moved, set back to their values before the fixes")]
    b0 = [x for x in scen if x["group"] == "base"][0]
    L = [f"Base order, every input at its mid estimate: **{b0['order']}**.", "",
         "| Test | Scenarios | First place holds | Top three hold | Whole order holds |", "|---|---|---|---|---|"]
    for g, label in groups:
        xs = [x for x in scen if x["group"] == g]
        L.append(f"| {label} | {len(xs)} | {sum(bool(x['top1_holds']) for x in xs)} | "
                 f"{sum(bool(x['top3_holds']) for x in xs)} | {sum(bool(x['order_holds']) for x in xs)} |")
    L += ["", "Every move that changes first place or the top three:", "",
          "| Scenario | What moves | Order |", "|---|---|---|"]
    for x in scen:
        if x["group"] in ("one at a time", "all three inputs of one part") and not (x["top1_holds"] and x["top3_holds"]):
            L.append(f"| `{x['scenario']}` | {_moved(x, base)} | {x['order']} |")
    L += ["", "The rule variants, and the inputs before the fixes:", "", "| Scenario | What changes | Order |",
          "|---|---|---|"]
    for x in scen:
        if x["group"] in ("rule variant", "before the fixes"):
            L.append(f"| `{x['scenario']}` | {x['description']} | {x['order']} |")
    return "\n".join(L) + "\n"


def md_sources(D) -> str:
    """One row per thread: the PR, the commit read and every file read (sha256 in inputs/sources.json)."""
    L = ["| Thread | PR | Commit read | Files read |", "|---|---|---|---|"]
    keys = [k for k in ("t1", "t2", "t3", "t4", "t5", "t1_r2", "t1_prev", "t3_prev") if k in D["sources"]]
    for key in keys + [k for k in D["sources"] if k not in keys]:
        src = D["sources"][key]
        pin = PINS[key]
        repo = "byu-vcl " if pin["repo"] == BYU else ""
        files = ", ".join(f"[`{f}`]({v['url']})" for f, v in src["files"].items())
        L.append(f"| {pin['title']} | [{repo}PR {pin['pr']}]({url_pr(key)}) | `{pin['commit'][:7]}` | {files} |")
    return "\n".join(L) + "\n"


def fill(path: Path, blocks: dict) -> None:
    text = path.read_text()
    for k, v in blocks.items():
        text = replace_block(text, k, v)
    path.write_text(text)


# ------------------------------------------------------------------------------------------------- build
def build() -> None:
    D = load()
    rows = summary_rows(D)
    write_csv(HERE / "summary.csv", rows)
    rank, scen = ranking(D)
    write_csv(HERE / "ranking.csv", rank)
    write_csv(HERE / "sensitivity.csv", scen)
    fig_summary(rows, rank, HERE / "summary.png")
    fig_sensitivity(scen, rank, HERE / "sensitivity.png")
    import consistency
    import pages
    pages.write_all(D, rows, rank, scen)
    if (HERE / "CONSISTENCY.md").exists():
        consistency.write(D)
    base = base_inputs(D)
    blocks = {"summary": md_summary(rows, rank), "ranking": md_ranking(rank, scen, base),
              "sensitivity": md_sensitivity(scen, base), "sources": md_sources(D)}
    fill(HERE / "README.md", blocks)
    print("built", len(rows), "rows;", len(scen), "scenarios")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    if len(sys.argv) > 1 and sys.argv[1] == "fetch":
        fetch()
    else:
        build()
