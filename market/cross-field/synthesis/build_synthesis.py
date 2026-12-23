"""Synthesis of the anchor wave outside aerospace (DAL issue 569): one picture per anchor part.

The five threads of the wave PR 630 planned (DAL issues 636-639 and byu-vcl issue 588), read together, in the layout
of issue 568's synthesis (DAL PR 629, ``market/synthesis/``), so the two waves line up column for column.

Two steps:

    python market/cross-field/synthesis/build_synthesis.py fetch   # re-read the threads' files at the pinned commits
    python market/cross-field/synthesis/build_synthesis.py         # build everything here from inputs/

``fetch`` reads each thread's files from GitHub at the commit pinned in ``PINS`` (both repositories are public),
records each file's sha256 in ``inputs/sources.json`` and writes small extracts to ``inputs/``. Nothing from the child
branches is merged here; the extracts keep only the columns this synthesis uses, so every number on the pages can be
traced to a thread file and a commit. The build step reads only ``inputs/`` and writes:

- ``summary.csv`` and ``summary.png``: one row per part, with PR 629's columns (and a few added at the end);
- ``ranking.csv``, ``sensitivity.csv`` and ``sensitivity.png``: PR 629's ranking rule and how it holds up;
- ``ranking12.csv`` and ``ranking12.png``: all twelve parts of both waves under the same rule;
- ``E1-h2-burner.md`` ... ``N1-debris-filter.md``: one page per part, same layout;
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

# The final PR of each thread and the commit read: the heads after the threads made the fixes in REQUESTS.md (the
# refresh asked for on PR 645, 23 December 2026), the first round's commits (``*_r1``, for what moved), and the
# earlier commits other threads read.
PINS = {
    "t1": dict(repo=DAL, pr=643, issue=636, branch="claude/issue-636-20261223-0210",
               commit="0aeda12ea59962399725d05c03c7294fa5b679a7", title="Thread 1: customers and market volumes"),
    "t2": dict(repo=DAL, pr=641, issue=637, branch="claude/issue-637-20261223-0210",
               commit="b2f263bb8120b120e9e8946f065a5579f53d881d", title="Thread 2: assemblies and test animations"),
    "t3": dict(repo=DAL, pr=642, issue=638, branch="claude/issue-638-20261223-0210",
               commit="0e7478f7c8b9fe336e364455639be52d3470636d", title="Thread 3: qualification"),
    "t4": dict(repo=DAL, pr=640, issue=639, branch="claude/issue-639-20261223-0210",
               commit="ce06ab744415d8991e180540f4a4b5d48bed277e", title="Thread 4: letters of intent"),
    "t5": dict(repo=BYU, pr=589, issue=588, branch="claude/issue-588-parts6-beyond",
               commit="97ef29c1775e0f57e897828a2c1b1081dc5ecbdf", title="Thread 5: twin campaigns"),
    # the first round of this synthesis read these (the heads named on issue 569 before the fixes)
    "t1_r1": dict(repo=DAL, pr=643, issue=636, branch="claude/issue-636-20261223-0210",
                  commit="9eb8c200386b84157374a731f85f7fec931ff743", title="Thread 1, first round (9eb8c20)"),
    "t2_r1": dict(repo=DAL, pr=641, issue=637, branch="claude/issue-637-20261223-0210",
                  commit="95775afb9b9c4d86c3dd5d40c7f387c3ce348623", title="Thread 2, first round (95775af)"),
    "t3_r1": dict(repo=DAL, pr=642, issue=638, branch="claude/issue-638-20261223-0210",
                  commit="2a570c9a42ebc022858e589a2c8776bf6e7ee71f", title="Thread 3, first round (2a570c9)"),
    "t4_r1": dict(repo=DAL, pr=640, issue=639, branch="claude/issue-639-20261223-0210",
                  commit="0b9c9e1970ddb586b867f463224af2328071cc81", title="Thread 4, first round (0b9c9e1)"),
    "t5_r1": dict(repo=BYU, pr=589, issue=588, branch="claude/issue-588-parts6-beyond",
                  commit="e64cc79c7550ac3c104ecbab771260380581996d", title="Thread 5, first round (e64cc79)"),
    # what thread 5's campaigns read (its sources/sources.json): thread 1 at ae11b5c for the campaign records (the
    # values are re-read at report time at 9eb8c20) and thread 3 at 2b3bc42 for the gates
    "t1_twin": dict(repo=DAL, pr=643, issue=636, branch="claude/issue-636-20261223-0210",
                    commit="ae11b5ce82a8c8b6bfdf788e1f8f3a9f38b2bf69",
                    title="Thread 1 when thread 5's campaigns ran (ae11b5c)"),
    "t3_twin": dict(repo=DAL, pr=642, issue=638, branch="claude/issue-638-20261223-0210",
                    commit="2b3bc42ece7bf1bb6dcacd0663eb3575282b9b0a",
                    title="Thread 3 when thread 5's campaigns ran (2b3bc42)"),
    # the aerospace wave's synthesis, for the twelve-part table, and the cross-field synthesis that chose the anchors
    "aero": dict(repo=DAL, pr=629, issue=568, branch="claude/issue-568-20261218-1747",
                 commit="389bc1652b5c177b71ab9443d6eb05f9f0725954", title="Issue 568's synthesis (aerospace wave)"),
    "x630": dict(repo=DAL, pr=630, issue=569, branch="claude/issue-569-20261218-1747",
                 commit="91b692d0dceb76131b19117168876cff6c68d691", title="Cross-field synthesis (the anchor picks)"),
    # the energy field thread's catalog (PR 618), for C2's sizes of the SGT-800 vane 1 and PSM's earlier vane model
    "energy": dict(repo=DAL, pr=618, issue=0, branch="", commit="74b8cb1f3d0e4de1631658f0802a3a323307c8c7", title="Energy field thread's catalog (PR 618)"),
}

PARTS = ["E1-h2-burner", "I1-interbody-cage", "E2-cooled-vane", "N2-irradiation-capsule", "I3-patient-specific",
         "N1-debris-filter"]
AERO = ["P1-injector", "P2-tank", "P3-fuelnozzle", "P4-pylonbracket", "P5-kickbracket", "P6-horn"]
NAMES = {
    "E1-h2-burner": "hydrogen-ready premix burner tip (stand-in: University of Stuttgart micro-injector pilot)",
    "I1-interbody-cage": "porous titanium interbody fusion cage (stand-in: Stryker Tritanium PL)",
    "E2-cooled-vane": "cooled first-stage turbine vane (stand-ins: Siemens SGT-800 vane 1; PSM's 501F-class row-1 vane)",
    "N2-irradiation-capsule": "irradiation-test capsule (stand-in: ORNL's LPBF 316H HFIR rabbit)",
    "I3-patient-specific": "patient-specific implant (stand-in: KLS Martin IPS mandible reconstruction plate)",
    "N1-debris-filter": "debris-filtering bottom nozzle (stand-in: Westinghouse AMBN)",
}
SHORT = {"E1-h2-burner": "H2 burner tip", "I1-interbody-cage": "porous Ti interbody cage",
         "E2-cooled-vane": "cooled row-1 vane", "N2-irradiation-capsule": "irradiation capsule",
         "I3-patient-specific": "patient-specific jaw plate", "N1-debris-filter": "debris-filter bottom nozzle"}
FIELD = {"E1-h2-burner": "energy", "I1-interbody-cage": "medical implants", "E2-cooled-vane": "energy",
         "N2-irradiation-capsule": "nuclear fission", "I3-patient-specific": "medical implants",
         "N1-debris-filter": "nuclear fission"}
MATERIAL = {"E1-h2-burner": "IN718", "I1-interbody-cage": "Ti-6Al-4V ELI",
            "E2-cooled-vane": "nickel superalloy (PSM's own, not public; C1)",
            "N2-irradiation-capsule": "316H stainless", "I3-patient-specific": "Ti-6Al-4V (printed; CP Ti when machined)",
            "N1-debris-filter": "Alloy 718"}
# Can FT-1 print the part's own alloy today? FT-1's powders are AlSi10Mg, then 316L (thread 5's README and PR 629).
FT1_ALLOY = {"E1-h2-burner": "no (IN718)", "I1-interbody-cage": "no (Ti-6Al-4V)",
             "E2-cooled-vane": "no (nickel superalloy)", "N2-irradiation-capsule": "near (316L, not 316H)",
             "I3-patient-specific": "no (titanium)", "N1-debris-filter": "no (Alloy 718)"}
ARMS = ["pkgfn", "bofn", "gp", "conventional"]
ARM_LABEL = {"pkgfn": "pKGFN (vertical lab)", "bofn": "BOFN (vertical lab)", "gp": "standard GP (vertical lab)",
             "conventional": "conventional lab"}
GATES = ["D1", "D2", "D3", "G1", "G2", "G3", "G4", "G5"]
DAYS_PER_MONTH = 30.44          # thread 1's conversion
HORIZON = 1826                  # thread 5's five-year horizon, days
REGIONAL = ("utah", "intermountain-west")
STRONG = 12                     # thread 4's likelihood x value; 12 and up is its upper tier

# Thread 2's media: the per-part cuts and the full cut are assets of its draft release (visible to repository members
# until it is published); the chapter times are from cross-field-six-parts-full-cut.chapters.txt on that release as
# replaced on 23 December at 08:20 UTC with the re-voiced E2 and I3 openings (sha256 0623428db069..., as in the
# release's SHA256SUMS; the first round read 8974fd92f9a7...). The E2 cut is now 1:54 and the I3 cut 1:37.
T2_RELEASE_TAG = "anchors-cross-field-assemblies"
T2_RELEASE = f"https://github.com/{DAL}/releases"
T2_MEDIA = {
    "E1-h2-burner": ("0:42", "2:46", "the injector at the center of a hydrogen burner face in one can of a 501F-class "
                     "combustor"),
    "E2-cooled-vane": ("3:28", "1:54", "the vane in the first turbine stage of a 501F-class gas turbine"),
    "I1-interbody-cage": ("5:22", "2:05", "the cage in the L4-L5 disc space, beside its twin, with pedicle screws and "
                          "rods"),
    "I3-patient-specific": ("7:28", "1:37", "the plate bridging a segmental defect at the angle of the jaw, with a "
                            "fibula flap"),
    "N1-debris-filter": ("9:05", "2:34", "the nozzle at the lower end of a 17x17 PWR fuel assembly on the core plate"),
    "N2-irradiation-capsule": ("11:39", "2:53", "the capsule in its specimen holder in HFIR's flux trap"),
}


# ------------------------------------------------------------------------------------------------- helpers
def url_blob(key: str, path: str) -> str:
    p = PINS[key]
    return f"https://github.com/{p['repo']}/blob/{p['commit']}/{path}"


def url_tree(key: str, path: str) -> str:
    p = PINS[key]
    return f"https://github.com/{p['repo']}/tree/{p['commit']}/{path}"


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
        v = x / 1e9
        return f"{sign}${v:.{max(0, digits - 1 - int(math.log10(v)))}f}B"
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
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


# Thread 2's files whose captions, labels and narration name E2's alloy (C1 lists every line). Thread 2 renamed the
# vane's folder from vane/psm-gtop7-abd900-am-row1-vane/ (first round) to vane/psm-gtop7-row1-vane/ in d6950748.
T2_VANE = "assemblies/cross-field/vane/psm-gtop7-row1-vane/"
T2_TEXT = ["assemblies/cross-field/README.md", "assemblies/cross-field/scripts/narration.py",
           "assemblies/cross-field/scripts/e2_vane.py", "assemblies/cross-field/scripts/e1_burner.py",
           "assemblies/cross-field/scripts/compose.py", "assemblies/cross-field/scripts/tests.py",
           "assemblies/cross-field/scripts/stations.py", "assemblies/cross-field/scripts/lib.py",
           "assemblies/cross-field/scripts/gt.py", "assemblies/cross-field/scripts/revoice.py",
           "assemblies/cross-field/scripts/summary.py", "assemblies/cross-field/scripts/bundle.py",
           "assemblies/cross-field/evidence_credits.csv",
           T2_VANE + "part.yaml", T2_VANE + "RECONSTRUCTION.md", T2_VANE + "build.py", T2_VANE + "section_mean.json"]
# Thread 5's file whose labels C1, C2 and C8 check.
T5_TEXT = ["vertical-lab/twin/parts6/beyond.py"]
# Files in which C6 looks for what each thread says about FT-1 and the part's alloy.
FT1_TEXT = {"t1": ["market/cross-field/README.md", "market/cross-field/part_volumes.csv"],
            "t2": ["assemblies/cross-field/README.md", "assemblies/cross-field/scripts/narration.py"],
            "t3": ["qualification/cross-field/README.md", "qualification/cross-field/test_matrix.csv"],
            "t4": ["market/cross-field/loi_targets.csv", "market/cross-field/loi/README.md",
                   "market/cross-field/loi/template_energy.md", "market/cross-field/loi/template_medical.md",
                   "market/cross-field/loi/template_nuclear.md", "market/cross-field/loi/outreach.md"],
            "x630": ["reference-parts/cross-field/ANCHORS_NEXT.md", "reference-parts/cross-field/anchors/anchor_inputs.csv"]}


def fetch() -> None:
    INP.mkdir(exist_ok=True)
    srcs: dict = {}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    cache: dict = {}

    def take(key, path):
        if (key, path) not in cache:
            data = _get(key, path)
            cache[(key, path)] = data
            srcs.setdefault(key, dict(PINS[key], files={}))["files"][path] = dict(
                sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), read_utc=now, url=url_blob(key, path))
        return cache[(key, path)]

    def rows_of(data: bytes) -> list[dict]:
        return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))

    # thread 1: market/cross-field/part_volumes.csv (every row, the columns used here), and the I1 makers by state
    t1_cols = ["part_id", "part_short", "counted_short", "part", "market_family", "scope", "customer_type", "role",
               "counts_in_total", "example_buyers", "material", "incumbent_supplier_process", "unit_counted",
               "units_low", "units_mid", "units_high", "price_am_usd_low", "price_am_usd_mid", "price_am_usd_high",
               "price_conv_usd_low", "price_conv_usd_mid", "price_conv_usd_high", "lead_am_weeks_low",
               "lead_am_weeks_high", "lead_conv_weeks_low", "lead_conv_weeks_high", "annual_spend_usd_low",
               "annual_spend_usd_mid", "annual_spend_usd_high", "am_savings_vs_conv_usd_per_yr_mid",
               "qual_difficulty_1to5", "qual_route", "qual_cost_usd_low", "qual_cost_usd_high",
               "qual_time_months_low", "qual_time_months_high", "benefit_usd_per_yr_mid",
               "value_per_month_earlier_usd_mid", "faster_qual_value_usd_mid", "status"]
    t1 = rows_of(take("t1", "market/cross-field/part_volumes.csv"))
    write_csv(INP / "t1_part_volumes.csv", t1, t1_cols)
    write_csv(INP / "t1_i1_cage_by_state.csv", rows_of(take("t1", "market/cross-field/data/i1_cage_by_state.csv")))
    makers = rows_of(take("t1", "market/cross-field/data/i1_cage_510k.csv"))
    write_csv(INP / "t1_i1_cage_510k.csv", makers)
    for p in ("market/cross-field/README.md", "market/cross-field/build_part_volumes.py",
              "market/cross-field/i1_cage_makers.py", "market/cross-field/sources.csv"):
        take("t1", p)
    # thread 1 when thread 5's campaigns ran: the six total rows
    tot_cols = ["part_id", "units_mid", "price_am_usd_mid", "annual_spend_usd_mid", "benefit_usd_per_yr_mid",
                "value_per_month_earlier_usd_mid", "qual_cost_usd_low", "qual_cost_usd_high", "qual_time_months_low",
                "qual_time_months_high"]
    write_csv(INP / "t1_twin_totals.csv",
              [r for r in rows_of(take("t1_twin", "market/cross-field/part_volumes.csv"))
               if r["customer_type"] == "all (total)"], tot_cols)

    # thread 2: test order and visibility; the stills are linked, not copied; the text files for C1 and C6
    write_csv(INP / "t2_test_order.csv", rows_of(take("t2", "assemblies/cross-field/test_order.csv")))
    vis = [r for r in rows_of(take("t2", "assemblies/cross-field/visibility_summary.csv")) if r["shot"] == "assembly"]
    write_csv(INP / "t2_visibility_assembly.csv", vis)
    for p in T2_TEXT:
        take("t2", p)

    # thread 3: summary, gates and the test matrix (the columns used here); the matrix thread 5 read
    s3 = rows_of(take("t3", "qualification/cross-field/summary.csv"))
    write_csv(INP / "t3_summary.csv", s3, [c for c in s3[0] if not c.startswith("critical_path_")] +
              ["critical_path_mid"])
    write_csv(INP / "t3_gates.csv", rows_of(take("t3", "qualification/cross-field/gates.csv")))
    tm_cols = ["part_id", "row_id", "level", "kind", "gate", "sequence", "test", "standard", "specimens",
               "specimens_unit", "route", "cost_low_usd", "cost_high_usd", "days_low", "days_high", "byu_or_outside",
               "lab", "depends_on"]
    write_csv(INP / "t3_tests.csv", rows_of(take("t3", "qualification/cross-field/test_matrix.csv")), tm_cols)
    write_csv(INP / "t3_twin_tests.csv", rows_of(take("t3_twin", "qualification/cross-field/test_matrix.csv")),
              tm_cols)
    take("t3", "qualification/cross-field/README.md")

    # thread 4: the ranked targets, without named people, e-mail hooks or notes
    t4 = rows_of(take("t4", "market/cross-field/loi_targets.csv"))
    write_csv(INP / "t4_targets.csv", t4,
              ["rank", "score", "part_id", "part_rank", "target", "unit_or_program", "location", "region",
               "target_type", "sector", "relation_to_part", "role_to_approach", "gain", "letter_volume", "letter_part",
               "letter_qualification_route", "letter_they_provide", "likelihood", "value", "confidence"])
    for p in ("market/cross-field/loi/README.md", "market/cross-field/loi/coverage.md",
              "market/cross-field/loi/template_energy.md", "market/cross-field/loi/template_medical.md",
              "market/cross-field/loi/template_nuclear.md", "market/cross-field/loi/outreach.md"):
        take("t4", p)

    # thread 5: summary.json flattened, every campaign's counts, the inputs it copied, its tables and network code
    s5 = json.loads(take("t5", "vertical-lab/out/parts6-beyond/summary.json"))
    gates, parts = [], []
    for pid, arms in s5["parts"].items():
        for arm, a in arms.items():
            for g, d in a["gates"].items():
                gates.append(dict(part_id=pid, arm=arm, gate=g, n=d["n"], reached=d["reached"], median=d["median"],
                                  p25=d["p25"], p75=d["p75"], min=d["min"], max=d["max"], usd_median=d["usd_median"]))
            parts.append(dict(part_id=pid, arm=arm,
                              **{k: v for k, v in a.items() if k not in ("gates", "value_source", "own")}))
    write_csv(INP / "t5_gates.csv", gates)
    write_csv(INP / "t5_arms.csv", parts)
    runs = []
    for line in take("t5", "vertical-lab/out/parts6-beyond/runs/runs.jsonl").decode().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        c = r["counts"]
        g = r["gates_d"]
        g3c = r["gates_counts"].get("G3") or {}
        runs.append(dict(part_id=r["part"], arm=r["arm"], seed=r["seed"], q_theta=r["q_theta"],
                         **{k: g.get(k) for k in GATES},
                         programs=c["programs"], fa=c["fa"], fa_fail=c["fa_fail"], dv_fail=c["dv_fail"],
                         qual=c["qual"], qual_fail=c["qual_fail"], q_lots=c["q_lots"], bars=c["bars"],
                         coupons=c["coupons"], lots=c["lots"], stopped=c["stopped"],
                         g3_programs=g3c.get("programs", ""), g3_dv_fail=g3c.get("dv_fail", ""),
                         creep_censored=r.get("creep_censored"), best_measured=r.get("best_measured"),
                         best_true_tested=r.get("best_true_tested"), spend_total=r.get("spend_total"),
                         tag=r.get("tag", ""), values_commit=r["sources"]["values"]["commit"][:7],
                         gates_commit=r["sources"]["gates"]["commit"][:7]))
    write_csv(INP / "t5_runs.csv", sorted(runs, key=lambda r: (r["part_id"], r["arm"], r["seed"])))
    for p in ("vertical-lab/out/parts6-beyond/sources/sources.json",
              "vertical-lab/out/parts6-beyond/sources/part_volumes.csv",
              "vertical-lab/out/parts6-beyond/sources/test_matrix.csv",
              "vertical-lab/out/parts6-beyond/sources/polls.md",
              "vertical-lab/out/parts6-beyond/tables.md", "vertical-lab/out/parts6-beyond/README.md",
              "vertical-lab/out/parts6-beyond/stations.md", "vertical-lab/out/parts6-beyond/runs/env.json",
              "vertical-lab/twin/parts6/beyond.py", "vertical-lab/twin/parts6/sources_map.py",
              "vertical-lab/twin/parts6/compare_beyond.py"):
        take("t5", p)

    # thread 5's labeled variants (variants.md at the head): every campaign's gate days and counts, flattened as above;
    # E2's ten-year campaigns twice, at ten years and as reported at day 1,826 (at_draw_d)
    var_rows = []
    for fname, variant in (("i1_pkgfn_tg.jsonl", "i1_variant"), ("i1_pkgfn_runner.jsonl", "i1_control"),
                           ("e2_ten_years.jsonl", "e2_ten_years")):
        for line in take("t5", f"vertical-lab/out/parts6-beyond/runs/{fname}").decode().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            reports = [("full", r)] + ([("day_1826", r["at_draw_d"])] if r.get("at_draw_d") else [])
            for report, x in reports:
                c, g = x["counts"], x["gates_d"]
                var_rows.append(dict(variant=variant, report=report, part_id=r["part"], arm=r["arm"], seed=r["seed"],
                                     horizon_days=x.get("days", r.get("days")), **{k: g.get(k) for k in GATES},
                                     programs=c["programs"], fa=c["fa"], fa_fail=c["fa_fail"], dv_fail=c["dv_fail"],
                                     qual=c["qual"], qual_fail=c["qual_fail"], stopped=c["stopped"], bars=c["bars"],
                                     spend_total=x.get("spend_total"), tag=r.get("tag", ""),
                                     values_commit=r["sources"]["values"]["commit"][:7],
                                     gates_commit=r["sources"]["gates"]["commit"][:7]))
    write_csv(INP / "t5_variants.csv", var_rows)
    for p in ("vertical-lab/out/parts6-beyond/variants.md", "vertical-lab/out/parts6-beyond/runs/env_variants.json",
              "vertical-lab/twin/parts6/variants.py", "vertical-lab/twin/parts6/policies.py"):
        take("t5", p)

    # the first round's inputs (the commits this synthesis read before the threads' fixes), for what moved
    write_csv(INP / "r1_t1_totals.csv",
              [r for r in rows_of(take("t1_r1", "market/cross-field/part_volumes.csv"))
               if r["customer_type"] == "all (total)"],
              tot_cols + ["annual_spend_usd_low", "annual_spend_usd_high", "benefit_usd_per_yr_mid"][:2])
    r1s3 = rows_of(take("t3_r1", "qualification/cross-field/summary.csv"))
    write_csv(INP / "r1_t3_summary.csv", r1s3, [c for c in r1s3[0] if not c.startswith("critical_path_")] +
              ["critical_path_mid"])
    write_csv(INP / "r1_t3_gates.csv", rows_of(take("t3_r1", "qualification/cross-field/gates.csv")))
    write_csv(INP / "r1_t3_tests.csv", rows_of(take("t3_r1", "qualification/cross-field/test_matrix.csv")), tm_cols)
    write_csv(INP / "r1_t4_targets.csv", rows_of(take("t4_r1", "market/cross-field/loi_targets.csv")),
              ["rank", "score", "part_id", "part_rank", "target", "location", "region", "likelihood", "value"])
    for p in ("vertical-lab/out/parts6-beyond/summary.json", "vertical-lab/out/parts6-beyond/runs/runs.jsonl"):
        take("t5_r1", p)      # sha256 only: the grid was not rerun, so these match the head's
    # C2's sizes: the energy catalog's SGT-800 vane 1 and its earlier grade D model of PSM's vane
    for p in ("reference-parts/energy/siemens-sgt-800-am-vane-1/part.yaml",
              "reference-parts/energy/psm-gtop7-abd900-am-row1-vane/part.yaml"):
        take("energy", p)

    # the aerospace wave (PR 629): its summary and ranking, for the twelve-part table
    write_csv(INP / "aero_summary.csv", rows_of(take("aero", "market/synthesis/summary.csv")))
    write_csv(INP / "aero_ranking.csv", rows_of(take("aero", "market/synthesis/ranking.csv")))
    take("aero", "market/synthesis/README.md")

    # PR 630: the anchors' inputs (what the field threads and the synthesis said about each part)
    write_csv(INP / "x630_anchor_inputs.csv",
              rows_of(take("x630", "reference-parts/cross-field/anchors/anchor_inputs.csv")))
    take("x630", "reference-parts/cross-field/ANCHORS_NEXT.md")

    # the lines C1 and C6 check: every mention of E2's printed alloy and of FT-1 in the threads' text files, with
    # the file, line (or CSV row and column) and a snippet; the files themselves are not copied
    mentions = []
    pats = {"e2_alloy": re.compile(r"ABD[- ]?900|abd900|potential candidate", re.I),
            "ft1": re.compile(r"FT-1|FT1\b"),
            "e2_size": re.compile(r"full-size slice|trailing-edge coupon|SGT-800 vane 1|501F-class", re.I),
            "i3_alloy": re.compile(r"commercially pure|CP Ti\b|CP titanium", re.I)}
    skip_cols = {"public_speaker", "public_speaker_source", "email_hook", "notes", "outreach_email"}
    for key, paths in [("t2", T2_TEXT)] + [(k, v) for k, v in FT1_TEXT.items()] + [("t5", T5_TEXT)]:
        for path in paths:
            text = take(key, path).decode("utf-8", "replace")
            if path.endswith(".csv"):
                for i, row in enumerate(csv.DictReader(io.StringIO(text)), start=2):
                    rid = row.get("row_id") or row.get("target") or row.get("id") or row.get("customer_type") or ""
                    for col, val in row.items():
                        if col in skip_cols or not val:
                            continue
                        for kind, pat in pats.items():
                            for m in pat.finditer(val):
                                a, b = max(0, m.start() - 150), min(len(val), m.end() + 150)
                                mentions.append(dict(key=key, path=path, line=i, part_id=row.get("part_id", ""),
                                                     row=rid, column=col, kind=kind, match=m.group(0),
                                                     snippet=val[a:b].replace("\n", " ")))
            else:
                for i, line in enumerate(text.splitlines(), start=1):
                    for kind, pat in pats.items():
                        for m in pat.finditer(line):
                            a, b = max(0, m.start() - 150), min(len(line), m.end() + 150)
                            mentions.append(dict(key=key, path=path, line=i, part_id="", row="", column="", kind=kind,
                                                 match=m.group(0), snippet=line[a:b].strip()))
    seen, uniq = set(), []
    for m in mentions:
        k = (m["key"], m["path"], m["line"], m["column"], m["kind"], m["snippet"])
        if k not in seen:
            seen.add(k)
            uniq.append(m)
    write_csv(INP / "mentions.csv", uniq, ["key", "path", "line", "part_id", "row", "column", "kind", "match",
                                           "snippet"])
    (INP / "sources.json").write_text(json.dumps(srcs, indent=1) + "\n")
    print("fetched", sum(len(v["files"]) for v in srcs.values()), "files")


# ------------------------------------------------------------------------------------------------- load
def load() -> dict:
    t1 = read_csv(INP / "t1_part_volumes.csv")
    D = dict(
        t1=t1,
        t1_total={r["part_id"]: r for r in t1 if r["customer_type"] == "all (total)"},
        t1_twin={r["part_id"]: r for r in read_csv(INP / "t1_twin_totals.csv")},
        t1_states=read_csv(INP / "t1_i1_cage_by_state.csv"),
        t1_510k=read_csv(INP / "t1_i1_cage_510k.csv"),
        t2_order=read_csv(INP / "t2_test_order.csv"),
        t2_vis={r["part_id"]: r for r in read_csv(INP / "t2_visibility_assembly.csv")},
        t3_sum={r["part_id"]: r for r in read_csv(INP / "t3_summary.csv")},
        t3_gates=read_csv(INP / "t3_gates.csv"),
        t3_tests=read_csv(INP / "t3_tests.csv"),
        t3_twin_tests=read_csv(INP / "t3_twin_tests.csv"),
        t4=read_csv(INP / "t4_targets.csv"),
        t5_gates=read_csv(INP / "t5_gates.csv"),
        t5_arms={(r["part_id"], r["arm"]): r for r in read_csv(INP / "t5_arms.csv")},
        t5_runs=read_csv(INP / "t5_runs.csv"),
        t5_var=read_csv(INP / "t5_variants.csv") if (INP / "t5_variants.csv").exists() else [],
        r1_t1={r["part_id"]: r for r in read_csv(INP / "r1_t1_totals.csv")},
        r1_t3_sum={r["part_id"]: r for r in read_csv(INP / "r1_t3_summary.csv")},
        r1_t3_gates=read_csv(INP / "r1_t3_gates.csv"),
        r1_t3_tests=read_csv(INP / "r1_t3_tests.csv"),
        r1_t4=read_csv(INP / "r1_t4_targets.csv"),
        aero=read_csv(INP / "aero_summary.csv"),
        aero_rank=read_csv(INP / "aero_ranking.csv"),
        x630={r.get("anchor_id", r.get("id", "")): r for r in read_csv(INP / "x630_anchor_inputs.csv")},
        sources=json.loads((INP / "sources.json").read_text()),
    )
    D["t5"] = {(r["part_id"], r["arm"], r["gate"]): r for r in D["t5_gates"]}
    return D


def t5_cell(D, pid, arm, gate) -> dict:
    """One gate of one arm on one part, from thread 5's head."""
    r = D["t5"][(pid, arm, gate)]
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


def days_txt(c: dict) -> str:
    return f"{c['median']:,.0f}" if c["hit"] else f"not reached by day {HORIZON:,}"


# ------------------------------------------------------------------------------------------------- summary
SUMMARY_COLS = [  # PR 629's columns, in its order
    "part_id", "part", "material", "units_counted", "units_low", "units_mid", "units_high", "price_am_usd_mid",
    "annual_value_usd_low", "annual_value_usd_mid", "annual_value_usd_high", "benefit_new_alloy_usd_per_yr_mid",
    "qual_cost_usd_low", "qual_cost_usd_mid", "qual_cost_usd_high", "qual_months_low", "qual_months_mid",
    "qual_months_high", "qual_rows", "qual_rows_byu", "qual_rows_byu_outside", "qual_cost_share_byu_mid",
    "twin_g5_days_vertical_pkgfn", "twin_g5_days_vertical_pkgfn_p25", "twin_g5_days_vertical_pkgfn_p75",
    "twin_g5_seeds_vertical_pkgfn", "twin_g5_days_vertical_fastest_arm", "twin_g5_vertical_fastest_arm",
    "twin_g5_days_vertical_slowest_arm", "twin_g5_days_conventional", "twin_g5_seeds_conventional",
    "twin_g4_days_vertical_pkgfn", "twin_g4_days_conventional", "loi_targets_ranked", "loi_targets_utah",
    "loi_targets_intermountain_west", "loi_targets_regional_score12", "loi_top_target", "loi_top_score"]
EXTRA_COLS = [  # added here, after PR 629's columns
    "wave", "field", "twin_g4_days_vertical_fastest_arm", "twin_g4_vertical_fastest_arm",
    "twin_g4_seeds_vertical_best", "twin_g4_seeds_conventional", "twin_g5_seeds_vertical_best",
    "ft1_prints_part_alloy_today"]


def _best_seeds(cells: dict) -> str:
    """The most seeds any of the given arms gets to the gate, as 'reached/n'."""
    c = max(cells.values(), key=lambda c: c["reached"])
    return f"{c['reached']}/{c['n']}"


def summary_rows(D) -> list[dict]:
    out = []
    for pid in PARTS:
        t1 = D["t1_total"][pid]
        s3 = D["t3_sum"][pid]
        tg = targets_of(D, pid)
        reg = [r for r in tg if r["region"] in REGIONAL]
        vert = {a: t5_cell(D, pid, a, "G5") for a in ("pkgfn", "bofn", "gp")}
        vert4 = {a: t5_cell(D, pid, a, "G4") for a in ("pkgfn", "bofn", "gp")}
        conv = t5_cell(D, pid, "conventional", "G5")
        g4p, g4c = t5_cell(D, pid, "pkgfn", "G4"), t5_cell(D, pid, "conventional", "G4")
        vmeds = [c["median"] for c in vert.values() if c["hit"]]
        v4 = [c["median"] for c in vert4.values() if c["hit"]]
        fastest = min((a for a in vert if vert[a]["hit"]), key=lambda a: vert[a]["median"], default="")
        fastest4 = min((a for a in vert4 if vert4[a]["hit"]), key=lambda a: vert4[a]["median"], default="")
        out.append(dict(
            part_id=pid, part=NAMES[pid], material=MATERIAL[pid],
            units_counted=t1["counted_short"],
            units_low=f"{num(t1['units_low']):.0f}", units_mid=f"{num(t1['units_mid']):.0f}",
            units_high=f"{num(t1['units_high']):.0f}",
            price_am_usd_mid=f"{num(t1['price_am_usd_mid']):.0f}",
            annual_value_usd_low=t1["annual_spend_usd_low"], annual_value_usd_mid=t1["annual_spend_usd_mid"],
            annual_value_usd_high=t1["annual_spend_usd_high"],
            benefit_new_alloy_usd_per_yr_mid=t1["benefit_usd_per_yr_mid"],
            qual_cost_usd_low=s3["cost_low"], qual_cost_usd_mid=s3["cost_mid"], qual_cost_usd_high=s3["cost_high"],
            qual_months_low=f"{months(num(s3['days_low'])):.1f}", qual_months_mid=f"{months(num(s3['days_mid'])):.1f}",
            qual_months_high=f"{months(num(s3['days_high'])):.1f}",
            qual_rows=s3["rows"], qual_rows_byu=s3["rows_byu"], qual_rows_byu_outside=s3["rows_byu_outside"],
            qual_cost_share_byu_mid=f"{(num(s3['cost_mid_byu']) + num(s3['cost_mid_byu_outside'])) / num(s3['cost_mid']):.2f}",
            twin_g5_days_vertical_pkgfn=f"{vert['pkgfn']['median']:.0f}" if vert["pkgfn"]["hit"] else "",
            twin_g5_days_vertical_pkgfn_p25=(f"{vert['pkgfn']['p25']:.0f}" if vert["pkgfn"]["p25"] and
                                             vert["pkgfn"]["p25"] <= HORIZON else ""),
            twin_g5_days_vertical_pkgfn_p75=(f"{vert['pkgfn']['p75']:.0f}" if vert["pkgfn"]["p75"] and
                                             vert["pkgfn"]["p75"] <= HORIZON else ""),
            twin_g5_seeds_vertical_pkgfn=f"{vert['pkgfn']['reached']}/{vert['pkgfn']['n']}",
            twin_g5_days_vertical_fastest_arm=f"{min(vmeds):.0f}" if vmeds else "",
            twin_g5_vertical_fastest_arm=fastest,
            twin_g5_days_vertical_slowest_arm=f"{max(vmeds):.0f}" if len(vmeds) == 3 else "",
            twin_g5_days_conventional=f"{conv['median']:.0f}" if conv["hit"] else "",
            twin_g5_seeds_conventional=f"{conv['reached']}/{conv['n']}",
            twin_g4_days_vertical_pkgfn=f"{g4p['median']:.0f}" if g4p["hit"] else "",
            twin_g4_days_conventional=f"{g4c['median']:.0f}" if g4c["hit"] else "",
            loi_targets_ranked=len(tg), loi_targets_utah=sum(r["region"] == "utah" for r in tg),
            loi_targets_intermountain_west=len(reg),
            loi_targets_regional_score12=sum(int(r["score"]) >= STRONG for r in reg),
            loi_top_target=tg[0]["target"], loi_top_score=tg[0]["score"],
            wave="outside aerospace", field=FIELD[pid],
            twin_g4_days_vertical_fastest_arm=f"{min(v4):.0f}" if v4 else "",
            twin_g4_vertical_fastest_arm=fastest4,
            twin_g4_seeds_vertical_best=_best_seeds(vert4),
            twin_g4_seeds_conventional=f"{g4c['reached']}/{g4c['n']}",
            twin_g5_seeds_vertical_best=_best_seeds(vert),
            ft1_prints_part_alloy_today=FT1_ALLOY[pid],
        ))
    return out


# ------------------------------------------------------------------------------------------------- ranking
RULE = ("Score = annual value (units x printed price, mid) / qualification cost (mid) x letter-of-intent targets in "
        "Utah and the rest of the Intermountain West; pursue the highest score first.")


def rank_order(scores: dict) -> list[str]:
    return sorted(scores, key=lambda p: -scores[p])


def score_parts(inp: dict) -> dict:
    return {p: inp[p]["value"] / inp[p]["cost"] * inp[p]["targets"] for p in inp}


def g5_years(D, p, arm="pkgfn"):
    """The twin's years to G5 at the median seed, or None when the median seed misses the horizon."""
    c = t5_cell(D, p, arm, "G5")
    return c["median"] / 365.25 if c["hit"] else None


def base_inputs(D) -> dict:
    out = {}
    for p in PARTS:
        t1, s3 = D["t1_total"][p], D["t3_sum"][p]
        tg = targets_of(D, p)
        reg = [r for r in tg if r["region"] in REGIONAL]
        g4 = {a: t5_cell(D, p, a, "G4") for a in ARMS}
        out[p] = dict(
            value=num(t1["annual_spend_usd_mid"]), value_low=num(t1["annual_spend_usd_low"]),
            value_high=num(t1["annual_spend_usd_high"]),
            cost=num(s3["cost_mid"]), cost_low=num(s3["cost_low"]), cost_high=num(s3["cost_high"]),
            targets=len(reg), targets_low=sum(int(r["score"]) >= STRONG for r in reg), targets_high=len(tg),
            benefit=num(t1["benefit_usd_per_yr_mid"]), share=len(reg) / len(tg),
            g5_years=g5_years(D, p),
            g5_share=t5_cell(D, p, "pkgfn", "G5")["reached"] / t5_cell(D, p, "pkgfn", "G5")["n"],
            g4_share_best=max(g4[a]["reached"] / g4[a]["n"] for a in ("pkgfn", "bofn", "gp")),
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
    # variants of the rule, as in PR 629
    inp = {q: dict(base[q], value=base[q]["benefit"]) for q in PARTS}
    add("rule-benefit", "rule variant", "value = thread 1's yearly benefit of a qualified new alloy or process, "
        "instead of the annual value", inp)
    inp = {q: dict(base[q], targets=base[q]["share"]) for q in PARTS}
    add("rule-share", "rule variant", "weight = share of the part's targets that are regional, instead of their "
        "count", inp)
    inp = {q: dict(base[q], targets=base[q]["targets_low"]) for q in PARTS}
    add("rule-strong", "rule variant", "weight = regional targets scoring 12 or more only (every part at once)", inp)
    # PR 629's rule-time variant divides by the twin's years to G5 (pKGFN median seed). Four of these six parts have no
    # such number: pKGFN's median seed misses G5 within five years. Two stand-ins, each labeled.
    inp = {q: dict(base[q], cost=base[q]["cost"] * (base[q]["g5_years"] or HORIZON / 365.25)) for q in PARTS}
    add("rule-time-floor", "rule variant (twin)", "PR 629's rule-time, with a part whose pKGFN median seed misses G5 "
        "given five years (the horizon), the least it could take; this favors those parts", inp)
    inp = {q: dict(base[q], value=base[q]["value"] * base[q]["g5_share"]) for q in PARTS}
    add("rule-time-share", "rule variant (twin)", "annual value times the share of pKGFN's 12 seeds that reach G5 "
        "within five years (the twin's chance of approval)", inp)
    inp = {q: dict(base[q], value=base[q]["value"] * base[q]["g4_share_best"]) for q in PARTS}
    add("rule-g4-share", "rule variant (twin)", "annual value times the best vertical-lab arm's share of seeds that "
        "reach G4 (part qualified) within five years", inp)
    return rows, scen


# ------------------------------------------------------------------------------------------------- twelve parts
def aero_inputs(D) -> dict:
    """The aerospace six from PR 629's summary.csv: the same three inputs, same low and high ends."""
    out = {}
    for r in D["aero"]:
        p = r["part_id"]
        out[p] = dict(value=num(r["annual_value_usd_mid"]), value_low=num(r["annual_value_usd_low"]),
                      value_high=num(r["annual_value_usd_high"]), cost=num(r["qual_cost_usd_mid"]),
                      cost_low=num(r["qual_cost_usd_low"]), cost_high=num(r["qual_cost_usd_high"]),
                      targets=int(r["loi_targets_intermountain_west"]),
                      targets_low=int(r["loi_targets_regional_score12"]), targets_high=int(r["loi_targets_ranked"]),
                      benefit=num(r["benefit_new_alloy_usd_per_yr_mid"]),
                      g5_years=num(r["twin_g5_days_vertical_pkgfn"]) / 365.25
                      if r["twin_g5_days_vertical_pkgfn"] else None)
    return out


def ranking12(D) -> tuple[list[dict], list[dict]]:
    base = {**aero_inputs(D), **base_inputs(D)}
    allp = AERO + PARTS
    s0 = score_parts({p: base[p] for p in allp})
    order0 = rank_order(s0)
    rows = []
    for i, p in enumerate(order0, 1):
        b = base[p]
        rows.append(dict(rank=i, part_id=p, wave="aerospace" if p in AERO else "outside aerospace",
                         score=f"{s0[p]:.1f}", annual_value_usd_mid=f"{b['value']:.0f}",
                         qual_cost_usd_mid=f"{b['cost']:.0f}", value_per_qual_dollar=f"{b['value'] / b['cost']:.2f}",
                         loi_targets_intermountain_west=b["targets"], loi_targets_ranked=b["targets_high"]))
    scen = []

    def add(sid, group, what, inp, part="", inp_name="", level=""):
        sc = score_parts(inp)
        order = rank_order(sc)
        scen.append(dict(scenario=sid, group=group, description=what, part_moved=part, input=inp_name, level=level,
                         order=" > ".join(o.split("-")[0] for o in order),
                         top1=order[0].split("-")[0], top3=" ".join(o.split("-")[0] for o in order[:3]),
                         best_aero_rank=min(order.index(p) + 1 for p in AERO),
                         **{f"rank_{p.split('-')[0]}": order.index(p) + 1 for p in allp}))
    add("base", "base", "every input at its mid estimate", base)
    for p in allp:
        for key in ("value", "cost", "targets"):
            for lev in ("low", "high"):
                inp = {q: dict(base[q]) for q in allp}
                inp[p][key] = base[p][f"{key}_{lev}"]
                add(f"oat-{p.split('-')[0]}-{key}-{lev}", "one at a time", f"{p} {key} at its {lev} estimate", inp,
                    p, key, lev)
    inp = {q: dict(base[q], value=base[q]["benefit"]) for q in allp}
    add("rule-benefit", "rule variant", "value = thread 1's yearly benefit of a qualified new alloy or process", inp)
    inp = {q: dict(base[q], cost=base[q]["cost"] * (base[q]["g5_years"] or HORIZON / 365.25)) for q in allp}
    add("rule-time-floor", "rule variant (twin)", "also divide by the twin's years to G5 (pKGFN median seed), five "
        "years where the median seed misses G5", inp)
    # each wave's values on its own market definition: cap every part's value at its printed-only or addressable row?
    # (no such column is common to both waves; see README)
    return rows, scen


# ------------------------------------------------------------------------------------------------- what moved
def round1_data(D) -> dict:
    """D with the first round's ranking inputs (thread 1 at 9eb8c20, thread 3 at 2a570c9, thread 4 at 0b9c9e1); the
    twin's inputs are the same in both rounds (the grid was not rerun)."""
    t1 = {p: dict(D["t1_total"][p], **{k: v for k, v in D["r1_t1"][p].items() if v != ""}) for p in PARTS}
    return dict(D, t1_total=t1, t3_sum=D["r1_t3_sum"], t4=D["r1_t4"])


def md_round(D) -> str:
    """What moved between the first round and the heads: thread 3's rows, the ranking inputs, the scores and ranks."""
    D1 = round1_data(D)
    rank0, scen0 = ranking(D1)
    rank, scen = ranking(D)
    r12_0, _ = ranking12(D1)
    r12, _ = ranking12(D)
    b0, b = base_inputs(D1), base_inputs(D)
    rk0 = {r["part_id"]: r for r in rank0}
    rk = {r["part_id"]: r for r in rank}
    k0 = {r["part_id"]: r["rank"] for r in r12_0}
    k = {r["part_id"]: r["rank"] for r in r12}
    c1, c = PINS["t3_r1"]["commit"][:7], PINS["t3"]["commit"][:7]
    old = {r["row_id"]: r for r in D["r1_t3_tests"]}
    new = {r["row_id"]: r for r in D["t3_tests"]}
    L = [f"Thread 3's rows that changed between the first round (`{c1}`) and its head (`{c}`):", "",
         "| Row | What it is | Cost, first round | Cost, now | Days, first round | Days, now |", "|---|---|---|---|---|---|"]
    for rid in sorted(set(old) | set(new)):
        a, z = old.get(rid), new.get(rid)
        if not a or not z or all(a[x] == z[x] for x in ("specimens", "cost_low_usd", "cost_high_usd", "days_low",
                                                          "days_high")):
            continue
        L.append(f"| `{rid}` | {z['test'].split(':')[0].split(' (')[0]} ({z['specimens']} {z['specimens_unit']}) | "
                 f"{money(num(a['cost_low_usd']))}-{money(num(a['cost_high_usd']))} | "
                 f"{money(num(z['cost_low_usd']))}-{money(num(z['cost_high_usd']))} | {a['days_low']}-{a['days_high']} | "
                 f"{z['days_low']}-{z['days_high']} |")
    g0 = {(r["part_id"], r["gate"]): r for r in D["r1_t3_gates"]}
    moved = [f"{p} {g}" for (p, g), r in {(r["part_id"], r["gate"]): r for r in D["t3_gates"]}.items()
             if any(r[x] != g0[(p, g)][x] for x in ("day_low", "day_mid", "day_high"))]
    L += ["", ("No gate day moved in thread 3's low, mid or high case." if not moved else
               "Gate days that moved: " + ", ".join(moved) + "."), "",
          "| Part | Qualification cost, mid: first round | Now (low-high) | Annual value, mid | Regional targets | Score: "
          "first round | Now | Rank of 6: first round, now | Rank of 12: first round, now |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in rank:
        p = r["part_id"]
        L.append(f"| [`{p}`]({p}.md) | {money(b0[p]['cost'])} | {money(b[p]['cost'])} ({money(b[p]['cost_low'])}-"
                 f"{money(b[p]['cost_high'])}) | {money(b[p]['value'])}"
                 f"{'' if b0[p]['value'] == b[p]['value'] else ' (was ' + money(b0[p]['value']) + ')'} | "
                 f"{b[p]['targets']}{'' if b0[p]['targets'] == b[p]['targets'] else ' (was ' + str(b0[p]['targets']) + ')'}"
                 f" | {float(rk0[p]['score']):,.1f} | {float(r['score']):,.1f} | {rk0[p]['rank']}, {r['rank']} | "
                 f"{k0[p]}, {k[p]} |")

    def tally(sc):
        out = {}
        for g in ("one at a time", "all three inputs of one part", "rule variant", "rule variant (twin)"):
            xs = [x for x in sc if x["group"] == g]
            out[g] = (len(xs), sum(bool(x["top1_holds"]) for x in xs), sum(bool(x["top3_holds"]) for x in xs),
                      sum(bool(x["order_holds"]) for x in xs))
        return out
    t0, t = tally(scen0), tally(scen)
    L += ["", "| Sensitivity test | Scenarios | First place holds: first round, now | Top three hold | Whole order holds |",
          "|---|---|---|---|---|"]
    for g in t:
        L.append(f"| {g} | {t[g][0]} | {t0[g][1]}, {t[g][1]} | {t0[g][2]}, {t[g][2]} | {t0[g][3]}, {t[g][3]} |")
    same = [x["order"] for x in scen0 if x["scenario"] == "base"] == [x["order"] for x in scen if x["scenario"] == "base"]
    L += ["", f"Base order, first round: **{[x['order'] for x in scen0 if x['scenario'] == 'base'][0]}**; now: "
              f"**{[x['order'] for x in scen if x['scenario'] == 'base'][0]}**"
              f"{' (unchanged)' if same else ''}. Twelve parts, first round: "
              f"{' > '.join(x['part_id'].split('-')[0] for x in r12_0)}; now: "
              f"{' > '.join(x['part_id'].split('-')[0] for x in r12)}."]
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------------------------------------- variants
def _vcell(rows: list[dict], gate: str, horizon: float) -> dict:
    ds = sorted((num(r[gate]) if num(r[gate]) is not None and num(r[gate]) <= horizon else math.inf) for r in rows)
    reached = sum(d < math.inf for d in ds)
    med = statistics.median(ds) if ds else math.inf
    return dict(n=len(ds), reached=reached, median=None if med == math.inf else med)


def _vtxt(c: dict) -> str:
    return (f"**{c['median']:,.0f}** ({c['reached']}/{c['n']})" if c["median"] is not None else
            f"not reached ({c['reached']}/{c['n']})")


def md_variants(D) -> str:
    """Thread 5's two labeled variants, beside the grid (simulated)."""
    V = D["t5_var"]
    if not V:
        return "(no variant runs read)\n"
    grid = [r for r in D["t5_runs"] if r["part_id"] == "I1-interbody-cage" and r["arm"] == "pkgfn"]
    ctrl = [r for r in V if r["variant"] == "i1_control" and r["report"] == "full"]
    var = [r for r in V if r["variant"] == "i1_variant" and r["report"] == "full"]
    bofn = [r for r in D["t5_runs"] if r["part_id"] == "I1-interbody-cage" and r["arm"] == "bofn"]
    cols = [("grid", grid), ("ctrl", ctrl), ("var", var), ("bofn", bofn)]
    L = ["**I1, pKGFN whose acquisition knows that a set failing its tensile screen yields no downstream data** "
         "(variant `pkgfn_tg`, 12 seeds paired with the grid's; the control is the grid's pKGFN rerun on the variant's "
         "runner, which lacks AVX-512):", "",
         "| Gate or count | pKGFN, the grid | pKGFN, control (same runner as the variant) | **Variant** | BOFN, the grid |",
         "|---|---|---|---|---|"]
    for g, name in (("D2", "D2 coupon screen"), ("G3", "G3 design values"), ("G4", "G4 part qualified"),
                    ("G5", "G5 approved")):
        L.append(f"| {name}: median day (seeds) | " + " | ".join(_vtxt(_vcell(x, g, HORIZON)) for _, x in cols) + " |")
    for key, name in (("programs", "qualification programs started"), ("fa", "first articles"),
                      ("fa_fail", "first articles failed"), ("dv_fail", "design-value sets failed")):
        L.append(f"| {name} | " + " | ".join(f"{sum(num(r[key], 0) for r in x):,.0f}" for _, x in cols) + " |")
    q = lambda rows: {int(r["seed"]) for r in rows if num(r["G4"]) is not None and num(r["G4"]) <= HORIZON}
    qc, qv = q(ctrl), q(var)
    L += ["", f"Paired by seed, G4 within five years: both qualify {len(qc & qv)} seeds "
              f"({', '.join(map(str, sorted(qc & qv)))}), only the variant {len(qv - qc)} "
              f"({', '.join(map(str, sorted(qv - qc)))}), only the control {len(qc - qv)} "
              f"({', '.join(map(str, sorted(qc - qv)))}), neither {12 - len(qc | qv)}.", ""]
    E = [r for r in V if r["variant"] == "e2_ten_years"]
    L += ["**E2 with a ten-year horizon** (3,652 days, the same seeds 0-11; each campaign is the five-year one on "
          "the same runner until day 1,826. Where day 1,826 differs from the grid, in pKGFN and two of BOFN's "
          "seeds, it is the runner: the grid ran on an AVX-512 runner, and thread 5 reran four of those campaigns "
          "for five years on this one and got the day-1,826 report exactly):", "",
          "| Arm | G4 seeds: the grid, five years | G4 seeds: day 1,826 of these runs | G4 seeds: ten years | G4, median "
          "seed in ten years | G5 seeds: ten years | Programs started: day 1,826, ten years | Design-value sets failed "
          "in ten years | Campaigns ending at G2 |", "|---|---|---|---|---|---|---|---|---|"]
    for arm in ARMS:
        g5y = [r for r in D["t5_runs"] if r["part_id"] == "E2-cooled-vane" and r["arm"] == arm]
        d18 = [r for r in E if r["arm"] == arm and r["report"] == "day_1826"]
        t10 = [r for r in E if r["arm"] == arm and r["report"] == "full"]
        c4 = _vcell(t10, "G4", 3652)
        lastg2 = sum(1 for r in t10 if num(r["G2"]) is not None and num(r["G3"]) is None)
        L.append(f"| {ARM_LABEL[arm].split(' (')[0]} | {_vcell(g5y, 'G4', HORIZON)['reached']}/12 | "
                 f"{_vcell(d18, 'G4', HORIZON)['reached']}/12 | {c4['reached']}/12 | "
                 f"{'day ' + format(c4['median'], ',.0f') if c4['median'] is not None else 'not reached'} | "
                 f"{_vcell(t10, 'G5', 3652)['reached']}/12 | {sum(num(r['programs'], 0) for r in d18):,.0f}, "
                 f"{sum(num(r['programs'], 0) for r in t10):,.0f} | {sum(num(r['dv_fail'], 0) for r in t10):,.0f} | "
                 f"{lastg2} |")
    L += ["", f"Source: thread 5's [`variants.md`]({url_blob('t5', 'vertical-lab/out/parts6-beyond/variants.md')}) and "
              f"its run files `i1_pkgfn_tg.jsonl`, `i1_pkgfn_runner.jsonl` and `e2_ten_years.jsonl` (byu-vcl PR 589, "
              f"`{PINS['t5']['commit'][:7]}`). Like the grid, the variants read thread 3 at `2b3bc42`. Simulated."]
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------------------------------------- figures
def _style():
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams["text.parse_math"] = False      # dollar signs are text, not math
    matplotlib.rcParams["font.family"] = "DejaVu Sans"
    import matplotlib.pyplot as plt
    return plt


def fig_summary(rows: list[dict], rank: list[dict], path: Path) -> None:
    plt = _style()
    TXT, TXT2, RULE_C, ZEBRA, ACC = "#191919", "#666666", "#d9d9d9", "#f5f5f5", "#257de0"
    rk = {r["part_id"]: r["rank"] for r in rank}
    cols = [("Part", 0.0, "left"), ("Annual value\nunits × price, mid", 0.33, "right"),
            ("Qualification cost\nmid (range)", 0.445, "right"), ("Months to qualify\nmid (range)", 0.565, "right"),
            ("Twin: days to G4\nbest vertical arm", 0.685, "right"), ("Twin: days to G4\nconventional lab", 0.795, "right"),
            ("Letter targets\nranked / regional", 0.905, "right"), ("Rank", 0.97, "right")]
    fig = plt.figure(figsize=(13.6, 5.9), dpi=150)
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0.0, 0.975, "Six anchor parts outside aerospace, five threads: the summary", fontsize=15, color=TXT,
            weight="bold", va="top")
    ax.text(0.0, 0.92, "Market (thread 1), qualification (thread 3), simulated campaigns on the twin (thread 5) and "
            "letters of intent (thread 4). Days count from the day the money arrives.", fontsize=9.5, color=TXT2,
            va="top")
    top, row_h = 0.81, 0.10
    for name, x, ha in cols:
        ax.text(x, top, name, fontsize=9, color=TXT2, ha=ha, va="bottom", linespacing=1.25)
    ax.plot([0, 0.975], [top - 0.012, top - 0.012], color="#bdbdbd", lw=0.8)
    for i, r in enumerate(sorted(rows, key=lambda r: rk[r["part_id"]])):
        y = top - 0.012 - (i + 0.5) * row_h
        if i % 2 == 1:
            ax.add_patch(plt.Rectangle((0, y - row_h / 2), 0.975, row_h, color=ZEBRA, lw=0, zorder=0))
        first = rk[r["part_id"]] == 1
        ax.text(0.0, y + 0.017, r["part_id"], fontsize=10.5, color=TXT, weight="bold", va="center")
        ax.text(0.0, y - 0.022, SHORT[r["part_id"]] + ", " + r["material"].split(" (")[0], fontsize=8.5, color=TXT2,
                va="center")
        v4 = r["twin_g4_days_vertical_fastest_arm"]
        v4_txt = f"{int(v4):,}" if v4 else f"> {HORIZON:,}"
        arm = {"pkgfn": "pKGFN", "bofn": "BOFN", "gp": "standard GP", "": "none"}[r["twin_g4_vertical_fastest_arm"]]
        c4 = r["twin_g4_days_conventional"]
        c4_txt = f"{int(c4):,}" if c4 else f"> {HORIZON:,}"
        cells = [
            (money(num(r["annual_value_usd_mid"])), f"{int(r['units_mid']):,} × {money(num(r['price_am_usd_mid']))}"),
            (money(num(r["qual_cost_usd_mid"])),
             f"{money(num(r['qual_cost_usd_low']))}-{money(num(r['qual_cost_usd_high']))}"),
            (f"{float(r['qual_months_mid']):.0f}", f"{float(r['qual_months_low']):.0f}-{float(r['qual_months_high']):.0f}"),
            (v4_txt, f"{arm} · best {r['twin_g4_seeds_vertical_best']}" if arm == "none" else
             f"{arm} · {r['twin_g4_seeds_vertical_best']} seeds"),
            (c4_txt, f"{r['twin_g4_seeds_conventional']} seeds"),
            (f"{r['loi_targets_ranked']} / {r['loi_targets_intermountain_west']}", f"{r['loi_targets_utah']} in Utah"),
            (f"{rk[r['part_id']]}", ""),
        ]
        for (name, x, ha), (main, sub) in zip(cols[1:], cells):
            ax.text(x, y + 0.017, main, fontsize=10.5, color=ACC if (first and name == "Rank") else TXT, ha=ha,
                    va="center", weight="bold" if name == "Rank" else "normal")
            if sub:
                ax.text(x, y - 0.022, sub, fontsize=8, color=TXT2, ha=ha, va="center")
    yb = top - 0.012 - 6 * row_h
    ax.plot([0, 0.975], [yb, yb], color=RULE_C, lw=0.8)
    ax.text(0.0, yb - 0.025, "Rank: " + RULE.replace(" x ", " × ").replace(" / ", " ÷ ") +
            "\nRegional = Utah plus the rest of the Intermountain West (thread 4's region column). Qualification: "
            "thread 3's mid case; twin: median seed of 12, five-year horizon (1,826 days). Every number is an estimate "
            "or a simulation.\nG4 is shown because the median seed of every arm misses G5 within five years for E1, E2 "
            "and N1, and of pKGFN for I1 too; G5 days are in summary.csv and on each page.\nAnnual values count "
            "different things per part (thread 1's unit_counted): all US metal cages for I1, every row-1 vane segment "
            "made worldwide for E2.\nSo the rank measures market per qualification dollar: not readiness (the twin's "
            "columns) and not the share a new supplier would win.", fontsize=8.3, color=TXT2, va="top",
            linespacing=1.35)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


def fig_sensitivity(scen: list[dict], rank: list[dict], path: Path) -> None:
    plt = _style()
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
    ax.set_xlim(-1.6, 8.1)
    ax.set_ylim(-0.7, len(order) - 0.3)
    ax.set_xticks(range(1, 7))
    ax.set_xticklabels([f"{i}" for i in range(1, 7)], color=TXT2, fontsize=9)
    ax.set_yticks([])
    for x in range(1, 7):
        ax.axvline(x, color=GRID, lw=0.8, zorder=0)
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel("rank (1 = pursue first)", color=TXT2, fontsize=9)
    ax.set_title("How the ranking of the six holds when inputs move to their low or high estimates", loc="left",
                 fontsize=11, color=TXT)
    fig.text(0.05, 0.035, "Dot: rank at the mid estimates. Dark band: ranks across the 36 one-at-a-time moves (one "
             "input of one part to its low or high).\nLight band: also the 12 joint moves (all three inputs of one "
             "part at the end worst, then best, for it).", fontsize=8, color=TXT2, va="bottom")
    fig.subplots_adjust(left=0.05, right=0.98, top=0.9, bottom=0.3)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


def fig_ranking12(rows12: list[dict], path: Path) -> None:
    """The twelve parts' scores on a log scale, colored by wave."""
    plt = _style()
    from matplotlib.patches import Patch
    from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter
    TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
    C_AERO, C_NEW = "#9aa0a6", "#257de0"
    fig, ax = plt.subplots(figsize=(9.2, 5.4), dpi=150)
    n = len(rows12)
    ys, labels = [], []
    for i, r in enumerate(rows12):
        y = n - 1 - i
        s = float(r["score"])
        col = C_AERO if r["wave"] == "aerospace" else C_NEW
        ax.barh(y, s, color=col, height=0.62, zorder=2)
        ax.text(s * 1.12, y, f"{s:,.0f}", va="center", fontsize=8.5, color=TXT2)
        ys.append(y)
        labels.append(f"{r['rank']}. {r['part_id']}")
    ax.set_yticks(ys)
    ax.set_yticklabels(labels, fontsize=9.5, color=TXT)
    ax.tick_params(axis="y", length=0, pad=6)
    ax.set_xscale("log")
    ax.set_xlim(5, max(float(r["score"]) for r in rows12) * 4)
    ax.xaxis.set_major_locator(LogLocator(base=10))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#bdbdbd")
    ax.tick_params(axis="x", colors=TXT2, labelsize=8.5)
    ax.set_xlabel("score = annual value ÷ qualification cost × regional letter targets (log scale)", color=TXT2,
                  fontsize=9)
    ax.legend(handles=[Patch(color=C_NEW, label="outside aerospace (issue 569)"),
                       Patch(color=C_AERO, label="aerospace (issue 568)")], loc="lower right", frameon=False,
              fontsize=8.5)
    fig.text(0.02, 0.97, "Twelve anchor parts, both waves, under PR 629's rule", fontsize=11.5, color=TXT, va="top")
    fig.text(0.02, 0.925, "Estimates, mid case. The cage's and the vane's markets are 100-180 times the feed horn's.",
             fontsize=8.5, color=TXT2, va="top")
    fig.subplots_adjust(left=0.25, right=0.97, top=0.87, bottom=0.12)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


# ------------------------------------------------------------------------------------------------- markdown
def md_summary(rows: list[dict], rank: list[dict]) -> str:
    rk = {r["part_id"]: r["rank"] for r in rank}
    L = ["| Rank | Part | Annual value, mid (units × printed price) | Qualification cost, mid (low-high) | "
         "Months to qualify, mid (low-high) | Twin: days to G4, best vertical-lab arm (seeds) | Twin: days to G4, "
         "conventional lab (seeds) | Twin: days to G5, pKGFN / conventional (seeds) | Letter targets: ranked / Utah + "
         "Intermountain West / Utah |",
         "|---|---|---|---|---|---|---|---|---|"]
    lab = {"pkgfn": "pKGFN", "bofn": "BOFN", "gp": "standard GP", "": ""}
    for r in sorted(rows, key=lambda r: rk[r["part_id"]]):
        pid = r["part_id"]
        v4 = r["twin_g4_days_vertical_fastest_arm"]
        v4t = (f"{int(v4):,} ({lab[r['twin_g4_vertical_fastest_arm']]}; {r['twin_g4_seeds_vertical_best']} at best)"
               if v4 else f"not reached ({r['twin_g4_seeds_vertical_best']} at best)")
        c4 = r["twin_g4_days_conventional"]
        c4t = f"{int(c4):,} ({r['twin_g4_seeds_conventional']})" if c4 else \
            f"not reached ({r['twin_g4_seeds_conventional']})"
        g5p = r["twin_g5_days_vertical_pkgfn"]
        g5c = r["twin_g5_days_conventional"]
        g5t = (f"{int(g5p):,}" if g5p else "not reached") + f" ({r['twin_g5_seeds_vertical_pkgfn']}) / " + \
            (f"{int(g5c):,}" if g5c else "not reached") + f" ({r['twin_g5_seeds_conventional']})"
        L.append(
            f"| {rk[pid]} | [`{pid}`]({pid}.md) {SHORT[pid]} | {money(num(r['annual_value_usd_mid']))} "
            f"({int(r['units_mid']):,} × {money(num(r['price_am_usd_mid']))}) | "
            f"{money(num(r['qual_cost_usd_mid']))} ({money(num(r['qual_cost_usd_low']))}-"
            f"{money(num(r['qual_cost_usd_high']))}) | {float(r['qual_months_mid']):.0f} "
            f"({float(r['qual_months_low']):.0f}-{float(r['qual_months_high']):.0f}) | {v4t} | {c4t} | {g5t} | "
            f"{r['loi_targets_ranked']} / {r['loi_targets_intermountain_west']} / {r['loi_targets_utah']} |")
    return "\n".join(L) + "\n"


def _per_dollar(v: float) -> str:
    return f"${v:,.0f}" if v >= 10 else f"${v:.1f}"


def md_ranking(rank: list[dict], scen: list[dict], base: dict) -> str:
    """The ranking table, with how often each part keeps its rank in the sensitivity scenarios."""
    oat = [x for x in scen if x["group"] == "one at a time"]
    both = [x for x in scen if x["group"] in ("one at a time", "all three inputs of one part")]
    L = [f"**Rule (PR 629's).** {RULE}", "",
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
                 f"{r['loi_targets_intermountain_west']} ({base[pid]['targets_high']}) | {float(r['score']):,.1f} | "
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
                 }.get(key, "")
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
              ("rule variant", "PR 629's other versions of the rule, without the twin"),
              ("rule variant (twin)", "Versions that use the twin (see the note below the table)")]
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
    L += ["", "The rule variants:", "", "| Scenario | What changes | Order |", "|---|---|---|"]
    for x in scen:
        if x["group"].startswith("rule variant"):
            L.append(f"| `{x['scenario']}` | {x['description']} | {x['order']} |")
    return "\n".join(L) + "\n"


def md_ranking12(rows12: list[dict], scen12: list[dict]) -> str:
    oat = [x for x in scen12 if x["group"] == "one at a time"]
    L = ["| Rank | Part | Wave | Annual value, mid | Qualification cost, mid | Annual value per qualification "
         "dollar | Regional letter targets (of all ranked) | Score | Rank range in the 72 one-at-a-time moves |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows12:
        pid = r["part_id"]
        k = f"rank_{pid.split('-')[0]}"
        lo, hi = min(x[k] for x in oat), max(x[k] for x in oat)
        link = f"[`{pid}`]({pid}.md)" if pid in PARTS else f"[`{pid}`]({url_blob('aero', f'market/synthesis/{pid}.md')})"
        L.append(f"| {r['rank']} | {link} | {r['wave']} | {money(num(r['annual_value_usd_mid']))} | "
                 f"{money(num(r['qual_cost_usd_mid']))} | {_per_dollar(float(r['value_per_qual_dollar']))} | "
                 f"{r['loi_targets_intermountain_west']} ({r['loi_targets_ranked']}) | {float(r['score']):,.1f} | "
                 f"{lo}-{hi} |")
    vs = [x for x in scen12 if x["group"] != "one at a time"]
    L += ["", "| Scenario | What changes | Order (top six) | Best aerospace rank |", "|---|---|---|---|"]
    for x in vs:
        L.append(f"| `{x['scenario']}` | {x['description']} | {' > '.join(x['order'].split(' > ')[:6])} | "
                 f"{x['best_aero_rank']} |")
    return "\n".join(L) + "\n"


def md_sources(D) -> str:
    """One row per thread: the PR, the commit read and every file read (sha256 in inputs/sources.json)."""
    L = ["| Thread | PR | Commit read | Files read |", "|---|---|---|---|"]
    keys = [k for k in ("t1", "t2", "t3", "t4", "t5", "t1_twin", "t3_twin", "aero", "x630") if k in D["sources"]]
    for key in keys + [k for k in D["sources"] if k not in keys]:
        src = D["sources"][key]
        pin = PINS[key]
        repo = "byu-vcl " if pin["repo"] == BYU else ""
        files = ", ".join(f"[`{f.split('/')[-1] if len(src['files']) > 6 else f}`]({v['url']})"
                          for f, v in src["files"].items())
        L.append(f"| {pin['title']} | [{repo}PR {pin['pr']}]({url_pr(key)}) | `{pin['commit'][:7]}` | {files} |")
    return "\n".join(L) + "\n"


def fill(path: Path, blocks: dict) -> None:
    text = path.read_text()
    for k, v in blocks.items():
        if f"BEGIN generated: {k} -->" in text:
            text = replace_block(text, k, v)
    path.write_text(text)


# ------------------------------------------------------------------------------------------------- build
def build() -> None:
    D = load()
    rows = summary_rows(D)
    write_csv(HERE / "summary.csv", rows, SUMMARY_COLS + EXTRA_COLS)
    rank, scen = ranking(D)
    write_csv(HERE / "ranking.csv", rank)
    write_csv(HERE / "sensitivity.csv", scen)
    rows12, scen12 = ranking12(D)
    write_csv(HERE / "ranking12.csv", rows12)
    write_csv(HERE / "sensitivity12.csv", scen12)
    fig_summary(rows, rank, HERE / "summary.png")
    fig_sensitivity(scen, rank, HERE / "sensitivity.png")
    fig_ranking12(rows12, HERE / "ranking12.png")
    try:
        import pages
        pages.write_all(D, rows, rank, scen)
    except ImportError:
        pass
    if (HERE / "CONSISTENCY.md").exists():
        import consistency
        consistency.write(D)
    base = base_inputs(D)
    extra = {}
    if (HERE / "CONSISTENCY.md").exists():
        extra = consistency.readme_blocks(D)
    blocks = {**extra, "summary": md_summary(rows, rank), "ranking": md_ranking(rank, scen, base),
              "sensitivity": md_sensitivity(scen, base), "ranking12": md_ranking12(rows12, scen12),
              "sources": md_sources(D), "round": md_round(D), "variants": md_variants(D)}
    if (HERE / "README.md").exists():
        fill(HERE / "README.md", blocks)
    print("built", len(rows), "rows;", len(scen), "scenarios;", len(scen12), "twelve-part scenarios")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    if len(sys.argv) > 1 and sys.argv[1] == "fetch":
        fetch()
    else:
        build()
