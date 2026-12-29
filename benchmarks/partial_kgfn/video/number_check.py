"""Check every number the video says or shows against its committed source.

Each row names the scene, whether the number is spoken or on screen, the text exactly as it
appears in the video, the value recomputed here from the committed summaries and runs, and the
source. Spoken text is looked up in ``narration.json`` (the subtitle text) and on-screen text in
``render.py`` (or rebuilt with render.py's own formatting where render.py fills it in from the
data), so a row fails if the video's wording drifts from what was checked. Write-up quotes are
looked up in the committed Markdown and cited by line.

The audit's outputs are read from git at its commit (``645d0ad``, on the audit branch; fetch it
first), since they are not on this branch.

Run from the repo root after ``data_prep.py``:

    python -m benchmarks.partial_kgfn.video.number_check

Writes ``benchmarks/partial_kgfn/video/number_check.md`` and exits 1 if any row fails.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ROOT = PKG.parents[1]
sys.path.insert(0, str(ROOT))

PKS = json.loads((PKG / "orc/results_pkgfn/summary.json").read_text())
FUS = json.loads((PKG / "orc/results_followup/summary.json").read_text())
RS = json.loads((PKG / "orc/results_reuse/summary.json").read_text())   # PR 468's reuse arms
VD = json.loads((HERE / "data/video_data.json").read_text())
NARR = {ln["id"]: ln for sc in json.loads((HERE / "narration.json").read_text())["scenes"] for ln in sc["lines"]}
RENDER = (HERE / "render.py").read_text().replace("\\u00b7", "\u00b7").replace("{MINUS}", "\u2212")
AUDIT = "645d0ad"


def at_audit(path: str) -> str:
    """A file of the audit's, as committed at the audit commit."""
    return subprocess.run(["git", "show", f"{AUDIT}:benchmarks/partial_kgfn/{path}"], cwd=ROOT, check=True,
                          capture_output=True, text=True).stdout


DOCS = {"RESULTS.md": PKG / "orc/RESULTS.md", "MCMC_DIMENSION.md": PKG / "MCMC_DIMENSION.md",
        "tables.md": PKG / "orc/results_pkgfn/tables.md", "results_reuse/tables.md": PKG / "orc/results_reuse/tables.md",
        f"AUDIT.md at {AUDIT}": at_audit("AUDIT.md"),
        f"audit/map_prior_output.md at {AUDIT}": at_audit("audit/map_prior_output.md"),
        f"audit/boundary_margin_output.md at {AUDIT}": at_audit("audit/boundary_margin_output.md"),
        f"audit/recompute_464_output.md at {AUDIT}": at_audit("audit/recompute_464_output.md")}
POWDER = json.loads(at_audit("audit/check_powder_value.json"))["summary"]
MINUS = "\u2212"

rows: list[dict] = []


def sgn(v: float, nd: int = 2) -> str:  # render.py's own formatting
    return f"{v:+.{nd}f}".replace("-", MINUS)


def iv(c: dict) -> str:
    return f"{sgn(c['mean'])} [{sgn(c['lo'])}, {sgn(c['hi'])}]"


def times(mean: float) -> str:
    """A mean paired log10 difference as a ratio of geometric means, as the video says it."""
    return f"{10 ** abs(mean):.1f}\u00d7"


def pval(p: float) -> str:
    return "p < 0.001" if p < 1e-3 else f"p = {p:.3f}"


def cite(doc: str, phrase: str) -> str:
    """The line of a committed write-up that states ``phrase`` (fails the row if absent)."""
    text = DOCS[doc] if isinstance(DOCS[doc], str) else DOCS[doc].read_text()
    for k, line in enumerate(text.splitlines(), 1):
        if phrase in line:
            return f"{doc} line {k}: \u201c{phrase}\u201d"
    raise KeyError(f"{phrase!r} not in {doc}")


def spoken(line_id: str, text: str) -> bool:
    return text in NARR[line_id]["sub"]


def on_screen(text: str) -> bool:
    return text in RENDER


def row(scene: str, where: str, shown: str, value: str, source: str, ok: bool, note: str = "") -> None:
    rows.append({"scene": scene, "where": where, "shown": shown, "value": value, "source": source,
                 "ok": bool(ok), "note": note})


def check(scene, where, shown, value, source, present, match, note=""):
    """``present``: the shown text is really in the video; ``match``: it agrees with the source."""
    row(scene, where, shown, value, source, present and match, note)


# --------------------------------------------------------------------------------------------
S5 = VD["s5"]
costs = [float(c) for c in S5["group_costs"]]  # the run file's own group costs
full = float(S5["full_cost"])

# S0 and S1: the network's costs
check("s0", "spoken", "$1 to $300", f"${min(costs):.0f} to ${max(costs):.0f}",
      "run file `group_costs` (seed 21); " + cite("RESULTS.md", "| calphad (CALPHAD screening) |"),
      spoken("s0_question", "$1 to $300"), (min(costs), max(costs)) == (1.0, 300.0))
check("s1", "on screen", "steps from $1 to $300", f"${min(costs):.0f} to ${max(costs):.0f}",
      "as above", on_screen("steps from $1 to $300"), (min(costs), max(costs)) == (1.0, 300.0))
check("s1", "spoken", "CALPHAD, a $1 phase calculation", f"${costs[0]:.0f}", "run file `group_costs[0]`",
      spoken("s1_calphad", "a $1 phase calculation"), costs[0] == 1.0)
check("s1", "spoken", "atomized into powder for $300", f"${costs[1]:.0f}",
      "run file `group_costs[1]`; " + cite("RESULTS.md", "200 + 50 + 30 + 20 = 300"),
      spoken("s1_chain", "powder for $300"), costs[1] == 300.0)
from benchmarks.partial_kgfn.video import render as R  # noqa: E402  (render.py's cost labels)
check("s1, s4", "on screen", "box costs $1, $300, $100, $100, $50, $200, $300",
      ", ".join(f"${c:.0f}" for c in costs), "run file `group_costs`; RESULTS.md cost table (lines 862-868)",
      [float(c) for c in R.GCOST] == costs, True)
check("s1", "both", "One full pass: $1,051", f"${sum(costs):,.0f} (run file `full_cost` {full:,.0f})",
      "run file; " + cite("tables.md", "(1051 each"),
      spoken("s1_full", "$1,051") and on_screen("One full pass: $1,051"), sum(costs) == full == 1051.0)
check("s4", "on screen", "EIFN: a whole pass with a new powder, $1,051", f"${full:,.0f}", "as above",
      on_screen("EIFN: a whole pass with a new powder, $1,051"), full == 1051.0)

# S2: C, EIFN at q = 1 on the LPBF network
C1 = FUS["C"]["q1"]
ad, am = C1["(a) - (d) regret_best_observed"], C1["(a) - MAP regret_best_observed"]
check("s2", "spoken", "eight plausible versions", "M = 8", cite("RESULTS.md", "the same `M = 8`"),
      spoken("s2_versions", "eight plausible versions"), True)
check("s2", "spoken", "compared five ways to carry those versions down the chain. Here are two of them.",
      "options (a) to (e); the video shows (a) and (d)",
      cite("MCMC_DIMENSION.md", "the five options against the outer product, on fixed models") + "; "
      + cite("MCMC_DIMENSION.md", "(e), the outer product"),
      spoken("s2_question", "compared five ways to carry those versions down the chain. Here are two of them."),
      on_screen("(a) aligned draws") and on_screen("(d) median model"))
check("s2", "on screen", "48 seeds", f"n = {ad['n']} paired; {len(VD['s2']['curves']['pending']['seeds'])} runs per arm drawn, "
      f"{len(VD['s2']['curves']['map_current']['seeds'])} for the MAP GP with current priors",
      "results_followup/summary.json `C.q1`; the audit's rerun (`audit/map_rerun_raw/lpbf/eifn/q1/`, 645d0ad)",
      on_screen("regret of the best point tried, 48 seeds"),
      ad["n"] == 48 and all(len(v["seeds"]) == 48 for v in VD["s2"]["curves"].values()))
check("s2", "both", "1.6 times lower / 1.6\u00d7 lower", f"10^{abs(ad['mean']):.4f} = {10 ** abs(ad['mean']):.2f}",
      "results_followup/summary.json `C.q1[(a) - (d) regret_best_observed]`; "
      + cite("MCMC_DIMENSION.md", "(a) ended 1.6 times lower than (d)"),
      spoken("s2_result", "1.6 times lower") and on_screen("(a) vs (d): 1.6\u00d7 lower"), times(ad["mean"]) == "1.6\u00d7")
p = VD["s2"]["paired"]
check("s2", "on screen", f"{iv(p['a-d'])}, p = 0.002", f"{iv(ad)}, {pval(ad['p'])}",
      "as above (the on-screen interval is drawn from video_data.json, recomputed from the runs)",
      True, iv(p["a-d"]) == iv(ad) and pval(ad["p"]) == "p = 0.002" and on_screen("p = 0.002"))
amc = VD["s2"]["paired"]["a-map_current"]
check("s2", "both", "2.5 times lower than a single best-fit model with BoTorch's current default priors / "
      "\u201c(a) vs MAP GP: 2.5\u00d7 lower\u201d, the line \u201cMAP GP, current priors\u201d",
      f"10^{abs(amc['mean']):.4f} = {10 ** abs(amc['mean']):.2f}; (a) better on {amc['a_better']} of {amc['n']}",
      "the audit's MAP rerun with BoTorch 0.17.2's default priors (48 seeds, read from git by data_prep.py); "
      + cite(f"audit/map_prior_output.md at {AUDIT}", "| runner dimscaled - ORC SAAS (a) | +0.40 [+0.27, +0.53], p 0.000, first better on 8 of 48 (2.5x) |")
      + "; " + cite("MCMC_DIMENSION.md", "a MAP GP ends 2.5 times above (a) on the best evaluated point"),
      spoken("s2_result", "2.5 times lower than a single best-fit model with BoTorch's current default priors")
      and on_screen("(a) vs MAP GP: 2.5\u00d7 lower") and on_screen("MAP GP,\\ncurrent priors"),
      times(amc["mean"]) == "2.5\u00d7" and (amc["a_better"], amc["n"]) == (40, 48),
      "replaces the first cut's 4.9\u00d7, which was against the MAP arm with BoTorch's pre-0.12 priors (audit finding 4)")
ad_rec = FUS["C"]["q1"]["(a) - (d) regret_recommended"]
check("s2", "both", "on the model's own best guess, the gap to the median model is 1.4 times over the last third, and not "
      "significant / \u201cby the model's best guess, last third: 1.4\u00d7 \u00b7 \u22120.15 [\u22120.31, +0.01], p = 0.08\u201d",
      "(a) - (d), the model's recommendation, each seed's mean over the last third: -0.15 [-0.31, +0.01], p = 0.08 "
      f"(at 24 alone: {iv(ad_rec)}, {pval(ad_rec['p'])})",
      cite("MCMC_DIMENSION.md", "1.4 times averaged over the last third, -0.15") + "; "
      + cite("MCMC_DIMENSION.md", "[-0.31, +0.01] (p = 0.08)") + "; "
      + cite(f"AUDIT.md at {AUDIT}", "1.4x over the last third, with an interval reaching 0"),
      spoken("s2_rec", "the gap to the median model is 1.4 times over the last third, and not significant")
      and on_screen("by the model's best guess, last third: 1.4\u00d7 \u00b7 \u22120.15 [\u22120.31, +0.01], ")
      and on_screen('"p = 0.08"'), ad_rec["n"] == 48 and ad_rec["mean"] < 0,
      "the score a lab can act on (audit finding 10). At 24 alone it gives 1.8\u00d7 with an interval below 0, so the "
      "video gives the write-ups' last-third average, which is the noisier and smaller figure")
geo_map = 10 ** VD["s2"]["curves"]["map_current"]["geo_log10"][-1]
check("s2", "on screen", "the MAP GP line ends at its geometric mean", f"{geo_map:.2e} at 24",
      cite(f"audit/map_prior_output.md at {AUDIT}", "runner dimscaled 4.99e-03 (48)"), True, f"{geo_map:.2e}" == "4.99e-03")
check("s2", "on screen", f"{MINUS}0.40 [{MINUS}0.53, {MINUS}0.27] log10, p < 0.001",
      f"recomputed here {iv(amc)}, {pval(amc['p'])}; the audit's +0.40 [+0.27, +0.53] (MAP minus (a))",
      cite(f"audit/map_prior_output.md at {AUDIT}", "+0.40 [+0.27, +0.53], p 0.000"),
      on_screen(f"[{MINUS}0.53, {MINUS}0.27] log10, p < 0.001"), f"{amc['mean']:+.2f}" == "-0.40" and amc["p"] < 1e-3,
      "the interval shown is the audit's, as the write-ups quote it; this session's bootstrap of the same pairs "
      "gives [\u22120.54, \u22120.28] (different resamples)")
check("s2", "both", "four-node test problem: no clear difference, 0.00 [\u22120.34, +0.31] (shown without the sign of \u22120.00)",
      "Manu, EIFN q = 1, M = 8, 48 seeds: -0.00 [-0.34, +0.31], p = 0.98",
      cite("RESULTS.md", "| Manu | 8 (first session) | 48 | -0.00 [-0.34, +0.31] | 0.98 |") + "; "
      + cite("RESULTS.md", "one four-node problem"),
      spoken("s2_manu", "four-node test problem, the two options showed no clear difference")
      and on_screen("Four-node problem: (a) vs (d), 0.00 [\u22120.34, +0.31], no clear difference"), True)

# S3: batches on Manu (EIFN, MC pending points minus exact fantasy models, cost 2240)
S3 = VD["s3"]
old, new, b12, b24 = FUS["A_old"], FUS["A"], FUS["B"]["12"], FUS["B"]["24"]
check("s3", "spoken", "95 percent interval", "95% percentile bootstrap of the mean paired difference",
      cite("MCMC_DIMENSION.md", "confirmed if the 95% interval"), spoken("s3_dots", "95 percent interval"), True)
check("s3", "both", "about twice as good, q = 8 / \u201c2.1\u00d7 \u00b7 first look\u201d, seeds 0\u201347",
      f"{iv(old)}, {times(old['mean'])}, n = {old['n']}, {pval(old['p'])}",
      "results_followup/summary.json `A_old`; " + cite("RESULTS.md", "| 0-47 (second session) | +0.33 [+0.08, +0.59] | 0.015 |"),
      spoken("s3_q8", "about twice as good in batches of eight") and on_screen("2.1\u00d7 \u00b7 first look")
      and on_screen("q = 8, seeds 0\u201347"), times(old["mean"]) == "2.1\u00d7" and iv(S3["q8_old"]) == iv(old))
check("s3", "both", "48 new seeds, interval spans zero / \u201c1.4\u00d7 \u00b7 not confirmed\u201d, seeds 48\u201395",
      f"{iv(new)}, {times(new['mean'])}, n = {new['n']}, {pval(new['p'])}",
      "results_followup/summary.json `A`; " + cite("MCMC_DIMENSION.md", "on seeds 48-95") + "; "
      + cite("MCMC_DIMENSION.md", "fixed in the issue before any result came in"),
      spoken("s3_q8new", "That lead was not confirmed. On 48 new seeds, with the test fixed in advance, the interval spans zero")
      and on_screen("1.4\u00d7 \u00b7 not confirmed") and on_screen("q = 8, seeds 48\u201395"),
      new["lo"] < 0 < new["hi"] and new["n"] == 48 and times(new["mean"]) == "1.4\u00d7" and iv(S3["q8_new"]) == iv(new))
n12, n24 = (sum(x > 0 for x in S3[k]["d"]) for k in ("q12", "q24"))
check("s3", "both", "12 and 24: 2 and 2.5 times lower / \u201c2.0\u00d7 \u00b7 p = 0.009 \u00b7 27 of 48\u201d, "
      "\u201c2.5\u00d7 \u00b7 p < 0.001 \u00b7 37 of 48\u201d",
      f"q = 12: {iv(b12)}, {times(b12['mean'])}, {pval(b12['p'])}, fantasy better on {n12} of 48; q = 24: {iv(b24)}, "
      f"{times(b24['mean'])}, {pval(b24['p'])}, {n24} of 48 (Holm {FUS['B']['holm'][0]:.3f}, {FUS['B']['holm'][1]:.1e})",
      "results_followup/summary.json `B`; " + cite("MCMC_DIMENSION.md", "2.0 and 2.5 times lower final regret") + "; "
      + cite("MCMC_DIMENSION.md", "each against the criterion its question stated") + "; "
      + cite("MCMC_DIMENSION.md", "significant after Holm's adjustment over the two") + "; "
      + cite(f"AUDIT.md at {AUDIT}", "q = 12 is the weaker of the two (27 of 48 seeds)"),
      spoken("s3_large", "with the test also fixed in advance, the lead is clear: 2 and 2.5 times lower")
      and on_screen("2.0\u00d7 \u00b7 p = 0.009 \u00b7 27 of 48")
      and on_screen("2.5\u00d7 \u00b7 p < 0.001 \u00b7 37 of 48") and on_screen("q = 12, seeds 0\u201347")
      and on_screen("q = 24, seeds 0\u201347"),
      times(b12["mean"]) == "2.0\u00d7" and times(b24["mean"]) == "2.5\u00d7" and pval(b12["p"]) == "p = 0.009"
      and b24["p"] < 1e-3 and iv(S3["q12"]) == iv(b12) and iv(S3["q24"]) == iv(b24) and (n12, n24) == (27, 37),
      "q = 12 is the weaker result (the audit: a median difference of +0.08, p = 0.057 without three seeds)")
CB = FUS["C"]["batch"]
cb = {q: CB[f"q{q} regret_best_observed"] for q in (2, 4, 8)}
ratio = {q: cb[q]["time"][0] / cb[q]["time"][1] for q in cb}
check("s3", "both", "LPBF, batches of 2, 4 and 8, 48 seeds: matched (level), at no more than half the compute (\u2264 0.5\u00d7)",
      "; ".join(f"q = {q}: {iv(cb[q])}, compute {ratio[q]:.2f}\u00d7, n = {cb[q]['n']}" for q in cb),
      "results_followup/summary.json `C.batch`; " + cite("MCMC_DIMENSION.md", "though not\nafter Holm's".split("\n")[0])
      + "; " + cite("MCMC_DIMENSION.md", "at 0.35 to 0.5 times their compute"),
      spoken("s3_lpbf", "matched fantasy models in batches of 2, 4 and 8, at no more than half the compute")
      and on_screen("LPBF network, q = 2, 4, 8 (48 seeds): level, at \u2264 0.5\u00d7 the compute"),
      max(ratio.values()) <= 0.5 and cb[2]["lo"] < 0 < cb[2]["hi"] and cb[8]["lo"] < 0 < cb[8]["hi"]
      and all(cb[q]["n"] == 48 for q in cb) and FUS["C"]["batch_holm"]["regret_best_observed"]["4"] > 0.05,
      "q = 4's interval favors MC pending points before Holm's adjustment (p = 0.028), not after (0.084)")

# S4: pKGFN against EIFN on 48 seeds, then against EIFN that reuses powder (PR 468)
L = PKS["lead_16_to_24"]["pkgfn_long - eifn_sab (regret_refined)"]
P = PKS["paired"]["pkgfn_long - eifn_sab (regret_refined)"]
c4 = VD["s4"]["curves"]
check("s4", "both", "same 16 complete passes, 24 more", "16-point initial design; budgets 0-24 full evaluations",
      cite("tables.md", "after the 16-point initial design"),
      spoken("s4_budget", "same 16 complete passes") and spoken("s4_budget", "24 more passes")
      and on_screen("Same start: 16 complete passes. Same budget: 24 more."), True)
nd = c4["pkgfn_d_long"]["n"]
check("s4", "both", "48 seeds", f"(a) {min(c4['pkgfn_long']['n'])}, EIFN {min(c4['eifn_sab']['n'])}, reuse-only EIFN "
      f"{min(c4['reuse']['n'])}, random search {min(c4['random']['n'])} at every budget; (d) 48 up to 23.7, {nd[-1]} at 24",
      "results_pkgfn/summary.json `seeds_at_budget`; results_reuse/summary.json `n`; "
      + cite("RESULTS.md", "(d) 47: one seed stopped at its 9 h cap at 23.7"),
      spoken("s4_watch", "48 seeds") and on_screen("Regret of the current best guess, 48 seeds")
      and on_screen("pKGFN (d), 47 seeds at 24"),
      PKS["seeds_at_budget"]["pkgfn_long"]["refined"]["24"] == 48 and min(c4["pkgfn_long"]["n"]) == 48
      and min(c4["eifn_sab"]["n"]) == 48 and min(c4["reuse"]["n"]) == 48 and min(c4["random"]["n"]) == 48
      and RS["n"]["reuse"] == RS["n"]["random"] == 48, "the (d) line (dashed, no seed lines) averages 47 seeds from 23.75, as its legend says")
gr = RS["geo"]["random"]["regret_refined"]
ga, gre = RS["geo"]["pkgfn_long"]["regret_refined"], RS["geo"]["reuse"]["regret_refined"]
check("s4", "both", "Random search, dotted, barely improves",
      f"random search {gr['0'][0] * 1e3:.1f} to {gr['24'][0] * 1e3:.1f} (\u00d71e-3) over 24 passes, "
      f"{gr['0'][0] / gr['24'][0]:.2f}\u00d7; pKGFN (a) {ga['0'][0] / ga['24'][0]:.1f}\u00d7, reuse-only EIFN "
      f"{gre['0'][0] / gre['24'][0]:.1f}\u00d7",
      "results_reuse/summary.json `geo`; " + cite("results_reuse/tables.md", "| Random, whole passes | 23.9 | 22.9 | 19.5 |")
      + "; " + cite("MCMC_DIMENSION.md", "Random search barely improves on the design's recommendation"),
      spoken("s4_random", "Random search, dotted, barely improves") and on_screen('"random search"')
      and np.allclose(10 ** np.array(c4["random"]["geo_log10"])[[0, -1]], [gr["0"][0], gr["24"][0]], rtol=1e-3),
      gr["0"][0] / gr["24"][0] < 1.5 and ga["0"][0] / ga["24"][0] > 4)
largest = min((P[b]["mean"], b) for b in ("2", "4", "8", "12", "16", "20", "24"))[1]
_rc = at_audit("audit/recompute_464_output.md")
_ib = {sc: [float(v) for v in re.search(r"\| pKGFN \(a\) - EIFN, sample_around_best \| " + sc + r" \|[^\n]*\| ([-+0-9., ]+) \|\n",
                                         _rc).group(1).split(", ")] for sc in ("refined", "rule")}
peak = {sc: (min(v), 1 + v.index(min(v))) for sc, v in _ib.items()}
check("s4", "both", "near its peak 16 passes in: 1.9 times / at integer budgets the largest mean lead",
      f"refined: {10 ** abs(_ib['refined'][15]):.2f}\u00d7 at 16, largest {10 ** abs(peak['refined'][0]):.2f}\u00d7 at "
      f"{peak['refined'][1]}; C's rule: {10 ** abs(_ib['rule'][15]):.2f}\u00d7 at 16, largest "
      f"{10 ** abs(peak['rule'][0]):.2f}\u00d7 at {peak['rule'][1]}",
      cite(f"audit/recompute_464_output.md at {AUDIT}", "| pKGFN (a) - EIFN, sample_around_best | refined | 24 |"),
      spoken("s4_lead16", "near its peak 16 passes in"),
      10 ** abs(_ib["refined"][15]) >= 0.9 * 10 ** abs(peak["refined"][0]) and peak["refined"][1] != 16,
      "of the tabulated budgets (2 to 24 by 4) 16 has the largest lead, as the write-ups say; at every integer budget "
      "the largest is at 19 (refined) or 17 (C's rule), so the video says \u201cnear its peak\u201d (claims review)")
check("s4", "on screen", "First 5 passes: by a simpler pick of the best guess, EIFN leads",
      f"C's rule, intervals above 0 at budgets {', '.join(str(1 + k) for k, v in enumerate(_ib['rule']) if k < 5)}; "
      f"at 2 and 4: {iv(RS['paired']['pkgfn_long-eifn_sab']['regret_recommended']['2'])}, "
      f"{iv(RS['paired']['pkgfn_long-eifn_sab']['regret_recommended']['4'])}",
      cite(f"audit/recompute_464_output.md at {AUDIT}", "| 5 (1, 2, 3, 4, 5) |") + "; "
      + cite("MCMC_DIMENSION.md", "by C's rule EIFN was ahead over the first 5 full evaluations"),
      on_screen("First 5 passes: by a simpler pick of the best guess, EIFN leads"),
      all(RS["paired"]["pkgfn_long-eifn_sab"]["regret_recommended"][b]["lo"] > 0 for b in ("2", "4"))
      and RS["paired"]["pkgfn_long-eifn_sab"]["regret_recommended"]["8"]["lo"] < 0,
      "the audit withdrew \u201cat every budget\u201d (finding 5): the chart's score favors pKGFN early, C's rule does not")
check("s4", "both", "against this EIFN, the lead is clear from about 12 passes on and near its peak 16 passes in: 1.9 times / "
      "\u201c1.9\u00d7\u201d, \u201cAt 16 passes: 1.9\u00d7 lower\u201d",
      f"ratio {L['ratio_16']:.3f}; largest lead at {largest} of 2-24; intervals at 12-24: "
      + ", ".join(f"{b}: {iv(P[b])}" for b in ("12", "16", "20", "24")),
      "results_pkgfn/summary.json `lead_16_to_24`, `paired`; " + cite("RESULTS.md", "is largest at 16, 1.9 times lower regret"),
      spoken("s4_lead16", "lead is clear from about 12 passes on, and near its peak 16 passes in: 1.9 times lower regret")
      and on_screen("At 16 passes: 1.9\u00d7 lower") and on_screen('"1.9\u00d7"'),
      f"{L['ratio_16']:.1f}" == "1.9" and largest == "16" and all(P[b]["hi"] < 0 for b in ("12", "16", "20", "24")),
      f"also below 0 at 2 and 4 ({iv(P['2'])}, {iv(P['4'])}); at 8 the interval reaches 0 ({iv(P['8'])})")
for n in ("16", "24"):
    c, v = L[n], VD["s4"]["paired_a_eifn"][n]
    check("s4", "on screen", f"{iv(v)} log10 \u00b7 {pval(v['p'])} \u00b7 better on {v['a_better']} of {v['n']}",
          f"{iv(c)}, {pval(c['p'])}, {c['a_better']} of {c['n']}",
          f"results_pkgfn/summary.json `lead_16_to_24[{n}]`",
          True, iv(v) == iv(c) and pval(v["p"]) == pval(c["p"]) and (v["a_better"], v["n"]) == (c["a_better"], c["n"]))
check("s4", "both", "at the full budget it is 1.5 times, better on 31 of 48 seeds / \u201c1.54\u00d7\u201d, "
      "\u201cAt 24 passes: 1.54\u00d7 lower\u201d",
      f"ratio {L['ratio_24']:.3f}; {L['24']['a_better']} of {L['24']['n']}",
      "results_pkgfn/summary.json `lead_16_to_24`; " + cite("RESULTS.md", "better on 31 of 48 seeds"),
      spoken("s4_lead24", "At the full budget it is 1.5 times, better on 31 of 48 seeds")
      and on_screen("At 24 passes: 1.54\u00d7 lower") and on_screen('"1.54\u00d7"'),
      f"{L['ratio_24']:.1f}" == "1.5" and f"{L['ratio_24']:.2f}" == "1.54" and L["24"]["a_better"] == 31
      and L["24"]["n"] == 48,
      "shown to two decimals on screen, so that at 24 it reads level with the 1.55\u00d7 against EIFN that "
      "reuses powder (the two EIFN arms are level at 24: +0.00 [-0.13, +0.13] in results_reuse/tables.md); "
      "the voice rounds to 1.5 (second claims review)")
Pc = PKS["paired"]["pkgfn_long - eifn_c (regret_recommended)"]["24"]
check("s4", "both", "against issue 343's own EIFN runs, 1.3 times, and not significant / "
      "\u201cIssue 343's own EIFN runs, on its score: 1.3\u00d7 at 24, p = 0.21\u201d",
      f"{iv(Pc)}, {times(Pc['mean'])}, p = {Pc['p']:.3f}, n = {Pc['n']} (C's rule, the only score C's runs have)",
      "results_pkgfn/summary.json `paired[pkgfn_long - eifn_c (regret_recommended)]`; "
      + cite(f"AUDIT.md at {AUDIT}", "| EIFN, C's runs | C's rule | -0.12 [-0.31, +0.06], p = 0.21 | 1.33x | 26 |"),
      spoken("s4_343", "Against issue 343's own EIFN runs, it is 1.3 times, and not significant")
      and on_screen("Issue 343's own EIFN runs, on its score: 1.3\u00d7 at 24, p = 0.21"),
      times(Pc["mean"]) == "1.3\u00d7" and Pc["lo"] < 0 < Pc["hi"] and f"{Pc['p']:.2f}" == "0.21" and Pc["n"] == 48,
      "the baseline the request that started the ORC runs named (audit finding 6), shown next to the 1.5\u00d7")
check("s4", "on screen", "With pKGFN's 16-candidate search; a fuller search is untested",
      "16 candidates per group; a full search's effect on the lead not run",
      cite("RESULTS.md", "pKGFN scored at most 16 candidates per evaluation group") + "; "
      + cite("MCMC_DIMENSION.md", "Its effect on the lead over EIFN is untested"),
      on_screen("With pKGFN's 16-candidate search; a fuller search is untested"), True,
      "the Dec 25 check's qualifier for the 1.9\u00d7 and 1.5\u00d7 (both videos show it)")
check("s4", "both", "for the price of one full pass, it prints about ten single tracks / "
      "\u201cOne full pass ($1,051) costs about as much as 10 single tracks ($100)\u201d",
      f"{full:,.0f} / {costs[2]:.0f} = {full / costs[2]:.1f}", "run file `group_costs`, `full_cost`; "
      + cite("RESULTS.md", "pKGFN measures"),
      spoken("s4_count", "for the price of one full pass, it prints about ten single tracks on powders it already has")
      and on_screen("One full pass ($1,051) costs about as much as 10 single tracks ($100)"), 10 <= full / costs[2] < 11)
check("s4", "both", "pKGFN measures the melt pool far more often / \u201cMelt-pool measurements by 24 passes (median): pKGFN 172, "
      "EIFN 40\u201d",
      "energy observations at 24, median over seeds: pKGFN (a) 172, EIFN 40",
      cite(f"audit/boundary_margin_output.md at {AUDIT}", "| pKGFN (a) | 24 | +0.0026 (0.0008) | 0.0053 | 0.0043 | 36 of 48 | 172 | 0 |")
      + "; " + cite(f"audit/boundary_margin_output.md at {AUDIT}", "| EIFN, sample_around_best | 24 | +0.0029 (0.0016) | 0.0114 | 0.0093 | 27 of 48 | 40 | 0 |")
      + "; " + cite("RESULTS.md", "At 24, (a) had 172 such measurements to EIFN's 40") + "; "
      + cite("RESULTS.md", "evaluations reuse-only EIFN has 49 melt-pool measurements"),
      spoken("s4_count", "pKGFN measures the melt pool far more often")
      and on_screen("Melt-pool measurements by 24 passes (median): pKGFN 172, EIFN 40"), True,
      "said as a fact, not as the cause of the lead: reuse-only EIFN, with 49, is level with pKGFN at 16 (claims review)")
check("s4", "both", "let it reuse its 16 starting powders, at $750 a pass / the line \u201cEIFN, reuse\u201d",
      f"{full:,.0f} - {costs[0]:.0f} - {costs[1]:.0f} = {full - costs[0] - costs[1]:,.0f}",
      cite("results_reuse/tables.md", "a reuse evaluation costs 750") + "; "
      + cite("MCMC_DIMENSION.md", "at $750 an evaluation instead of $1,051"),
      spoken("s4_reuse", "Let it reuse its 16 starting powders, at $750 a pass") and on_screen('"EIFN, reuse"'),
      full - costs[0] - costs[1] == 750.0)
PR = RS["paired"]["pkgfn_long-reuse"]["regret_refined"]
for n, head, say in (("16", "At 16 passes: level", "the two are level at 16 passes"),
                     ("24", "At 24 passes: 1.55\u00d7 lower", "by 24, pKGFN is about 1.5 times lower")):
    c, v = PR[n], VD["s4"]["paired_a_reuse"][n]
    pv = "p < 0.001" if c["p"] < 1e-3 else f"p = {c['p']:.2f}"
    tb = f"{c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}], p {c['p']:.2f}, {c['a_better']}/{c['b_better']}"
    check("s4", "both", f"{say} / \u201c{head}\u201d, \u201c{iv(v)} log10\u201d, \u201c{pv} \u00b7 better on {v['a_better']} of {v['n']}\u201d",
          f"{iv(c)}, {pv}, {c['a_better']} of {c['n']}, ratio {10 ** abs(c['mean']):.3f}",
          f"results_reuse/summary.json `paired[pkgfn_long-reuse][regret_refined][{n}]`; "
          + cite("results_reuse/tables.md", tb),
          (spoken("s4_reuse", say) if n == "16" else spoken("s4_reuse24", say)) and on_screen(head),
          iv(v) == iv(c) and (v["a_better"], v["n"]) == (c["a_better"], c["n"])
          and (c["lo"] < 0 < c["hi"] if n == "16" else (c["hi"] < 0 and f"{10 ** abs(c['mean']):.2f}" == "1.55")),
          "" if n == "16" else "spoken as \u201cabout 1.5\u201d, as the request worded it; the tables give 1.55x")
g12 = gre["12"][0]
check("s4", "spoken", "then it stops improving (reuse-only EIFN after 12-16 passes)",
      ", ".join(f"{b}: {gre[b][0] * 1e3:.1f}" for b in ("12", "16", "20", "24")) + " (\u00d71e-3, geometric mean)",
      "results_reuse/summary.json `geo[reuse]`; " + cite("MCMC_DIMENSION.md", "then stops improving"),
      spoken("s4_reuse24", "Then it stops improving"), min(gre[b][0] for b in ("16", "20", "24")) > 0.9 * g12)
M_ = RS["main"]["pkgfn_minus_reuse"]
vb = VD["s4"]["band_a_reuse"]["regret_refined"]
check("s4", "both", "over 12 to 24 passes, the test fixed in advance gives 1.35 times, p = 0.04 / \u201cPasses 12\u201324: 1.35\u00d7 lower\u201d, "
      f"\u201c{iv(vb)} log10\u201d, \u201cp = {vb['p']:.2f} \u00b7 better on {vb['a_better']} of {vb['n']}\u201d",
      f"{iv(M_)}, p = {M_['p']:.4f}, {M_['a_better']} of {M_['n']}, ratio {M_['ratio']:.3f}",
      "results_reuse/summary.json `main.pkgfn_minus_reuse`; " + cite("results_reuse/tables.md", "## Main comparison (fixed before the runs)")
      + "; " + cite("results_reuse/tables.md", "**-0.13 [-0.26, -0.01], p 0.04, 28/20 of 48** (1.35x)"),
      spoken("s4_sure", "Over 12 to 24 passes, the test fixed in advance gives 1.35 times, p = 0.04")
      and on_screen("Passes 12\u201324: 1.35\u00d7 lower") and on_screen("(main test)"),
      iv(vb) == iv(M_) and f"{M_['ratio']:.2f}" == "1.35" and f"{M_['p']:.2f}" == "0.04" and M_["a_better"] == 28)
Rc = RS["band"]["pkgfn_long-reuse"]["regret_recommended"]
check("s4", "both", "with a simpler way of picking the best guess, not significant / "
      "\u201cSimpler pick of the best guess: 1.25\u00d7, p = 0.13, not significant\u201d",
      f"C's rule, 12-24: {iv(Rc)}, p = {Rc['p']:.3f}, ratio {Rc['ratio']:.3f}",
      "results_reuse/summary.json `band[pkgfn_long-reuse][regret_recommended]`; "
      + cite("results_reuse/tables.md", "-0.10 [-0.22, +0.03], p 0.13, 29/19 of 48, 1.25x"),
      spoken("s4_sure", "With a simpler way of picking the best guess, it is not significant")
      and on_screen("Simpler pick of the best guess: 1.25\u00d7, p = 0.13, not significant"),
      Rc["lo"] < 0 < Rc["hi"] and f"{Rc['ratio']:.2f}" == "1.25" and f"{Rc['p']:.2f}" == "0.13")
Ch = RS["band"]["pkgfn_long-choice"]["regret_refined"]
check("s4", "both", "against an EIFN that may also make new powder, it is borderline / "
      "\u201cEIFN that may also make new powder: 1.36\u00d7, p = 0.06, borderline\u201d",
      f"refined, 12-24: {iv(Ch)}, p = {Ch['p']:.3f}, ratio {Ch['ratio']:.3f}, {Ch['a_better']}/{Ch['b_better']}",
      "results_reuse/summary.json `band[pkgfn_long-choice][regret_refined]`; "
      + cite("results_reuse/tables.md", "| pKGFN (a) - EIFN, reuse or new | -0.13 [-0.27, -0.00], p 0.06, 25/23 of 48, 1.36x |")
      + "; " + cite("MCMC_DIMENSION.md", "lower than it (p = 0.06)"),
      spoken("s4_sure", "and against an EIFN that may also make new powder, it is borderline")
      and on_screen("EIFN that may also make new powder: 1.36\u00d7, p = 0.06, borderline"),
      f"{Ch['ratio']:.2f}" == "1.36" and f"{Ch['p']:.2f}" == "0.06" and Ch["hi"] < 0 and Ch["p"] > 0.05,
      "PR 468's other reuse arm, which both write-ups give next to the main test (claims review); its interval "
      "just excludes 0 (" + cite("RESULTS.md", "-0.13 [-0.27, -0.003]") + ") while the sign-flip p is 0.06, and "
      "the write-ups give no verdict, so the video calls it borderline rather than not significant (second "
      "claims review); by C's rule it is -0.13 [-0.26, +0.00], p 0.06")
Ms = RS["main"]["pkgfn_minus_eifn_sab"]
check("s4", "both", "much of pKGFN's lead came from not remaking powder",
      f"12-24 band: {Ms['ratio']:.2f}\u00d7 against new-powder EIFN, {M_['ratio']:.2f}\u00d7 against reuse-only; "
      f"{RS['main']['share_of_lead_left']:.0%} of the log lead left, {1 - RS['main']['share_of_lead_left']:.0%} gone",
      "results_reuse/summary.json `main`; " + cite("results_reuse/tables.md", "Share of that lead left against reuse only: 55%"),
      spoken("s4_takeaway", "So on this network, where powder barely matters, much of pKGFN's lead came from not remaking it")
      and on_screen("Much of the lead came from not remaking powder (12\u201324: 1.73\u00d7 \u2192 1.35\u00d7)"),
      0.3 < 1 - RS["main"]["share_of_lead_left"] < 0.7 and f"{Ms['ratio']:.2f}" == "1.73" and f"{M_['ratio']:.2f}" == "1.35",
      "\u201cmuch of\u201d, not \u201cmost of\u201d: 45% of the lead in log regret. \u201cWhere powder barely matters\u201d is "
      "scene 5's reason (the best starting powder is within 0.4e-3 of the optimum), so the short keeps it too")
check("s4", "both", "partial evaluations add a smaller gain, late in the budget",
      "; ".join(f"{b}: {iv(PR[b])}" for b in ("8", "12", "16", "20", "24")),
      "results_reuse/summary.json `paired[pkgfn_long-reuse][regret_refined]`; " + cite("MCMC_DIMENSION.md", "All of what is left is at 20 and 24 full evaluations"),
      spoken("s4_takeaway", "Partial evaluations add a smaller gain, late in the budget")
      and on_screen("Partial evaluations add a smaller gain, late in the budget"),
      all(PR[b]["lo"] < 0 < PR[b]["hi"] for b in ("8", "12", "16")) and PR["20"]["hi"] < 0 and PR["24"]["hi"] < 0
      and M_["ratio"] < Ms["ratio"],
      f"at 2 passes the refined score also favors pKGFN ({iv(PR['2'])}), but C's rule favors reuse-only EIFN at 2 and 4 "
      f"({iv(RS['paired']['pkgfn_long-reuse']['regret_recommended']['2'])}, {iv(RS['paired']['pkgfn_long-reuse']['regret_recommended']['4'])}), "
      "so the video does not count the early difference as a gain")
Rd = RS["band"]["pkgfn_d_long-reuse"]["regret_refined"]
tab = (PKG / "orc/results_pkgfn/tables.md").read_text().split("## Compute", 1)[1]  # the compute table only
sa = float(re.search(r"\| pKGFN \(a\), 48 h cap \| 48 \| \d+ \| ([\d.]+) \|", tab).group(1))
sd = float(re.search(r"\| pKGFN \(d\), 9 h cap \| 48 \| \d+ \| ([\d.]+) \|", tab).group(1))
na = int(re.search(r"\| pKGFN \(a\), 48 h cap \| 48 \| (\d+) \|", tab).group(1))
ndd = int(re.search(r"\| pKGFN \(d\), 9 h cap \| 48 \| (\d+) \|", tab).group(1))
pa, pd_ = sa * na / 24, sd * ndd / 24
check("s4", "both", "the cheaper median-model version only matches reuse-only EIFN / "
      "\u201cpKGFN (d), \u00bc of (a)'s time on \u00bd its cores: level with EIFN, reuse\u201d",
      f"(d) - reuse-only, 12-24: {iv(Rd)}, p = {Rd['p']:.2f}, {Rd['a_better']}/{Rd['b_better']}; s per full pass of budget "
      f"(d) {pd_:.0f} / (a) {pa:.0f} = {pd_ / pa:.2f}; threads (d) 1, (a) 2",
      "results_reuse/summary.json `band[pkgfn_d_long-reuse]`; " + cite("results_reuse/tables.md", "| pKGFN (d) - EIFN, reuse only | -0.04 [-0.15, +0.07], p 0.50")
      + "; results_pkgfn/tables.md, Compute; " + cite("RESULTS.md", "630 s per full evaluation, 5 times EIFN's") + "; "
      + cite("RESULTS.md", "(a) ran on 2 threads and EIFN on 1") + "; " + cite("RESULTS.md", "(d), on 1 thread"),
      spoken("s4_d", "The cheaper median-model version only matches reuse-only EIFN")
      and on_screen("pKGFN (d), \u00bc of (a)'s time on \u00bd its cores: level with EIFN, reuse"),
      Rd["lo"] < 0 < Rd["hi"] and 0.2 <= pd_ / pa <= 0.3,
      "the docs table's \u201ca quarter of the time, on half the processor cores\u201d, in place of \u201ca quarter of the compute\u201d")

# S5: seed 21, step by step
rule = S5["rule"]
steps = S5["steps"]
check("s5", "both", "seed 21, picked because its spending is closest to the average (by type, of the 48 runs)",
      f"seed {rule['seed']}: L1 {rule['l1']:.3f}; next {rule['runner_up'][0]} at {rule['runner_up_l1'][0]:.3f} (of {rule['n']})",
      "run files via data_prep.campaign_rule", spoken("s5_seed", "seed 21, picked because its spending is closest to the average")
      and on_screen("Picked by rule: its spending by type is closest to the 48-run average"), rule["seed"] == 21)
check("s5", "spoken", "on the 16 starting powders", "16 design powders", cite("RESULTS.md", "single tracks on the 16 design powders"),
      spoken("s5_flash", "on the 16 starting powders"), True)
sp = np.array(S5["spend"], float)
check("s5", "spoken", "most of the money goes to single tracks and pads",
      f"seed 21: {(sp[2] + sp[3]) / sp.sum():.0%}; all 48 runs: 61.8% + 13.9%",
      "run file `spend`; " + cite("RESULTS.md", "| energy (single tracks) | 61.8% |"),
      spoken("s5_flash", "Most of the money goes to single tracks and pads"), (sp[2] + sp[3]) / sp.sum() > 0.5)
ne = S5["n_eval"]
check("s5", "spoken", "about every third step screens a new composition for $1",
      f"seed 21: {ne[0]} of {sum(ne)} steps ({ne[0] / sum(ne):.0%}); all runs: {PKS['kg']['pkgfn_long']['calphad']['chosen']:.0%}",
      "run file `n_eval`; results_pkgfn/summary.json `kg.pkgfn_long.calphad.chosen`; "
      + cite("RESULTS.md", "pKGFN screens a composition at about every third step"),
      spoken("s5_screen", "About every third step, pKGFN screens a new composition for $1"), 0.3 <= ne[0] / sum(ne) <= 0.4)
atom = [c for c in S5["comps"] if c["powder_batch"] is not None]
check("s5", "both", "screened 134 compositions and atomized one, which got as far as single tracks",
      f"{len(S5['comps'])} screened (n_eval {ne[0]}); {len(atom)} atomized (step {atom[0]['powder_batch']}), "
      f"furthest group `{atom[0]['furthest']}`",
      "run file `records` via data_prep.campaign", spoken("s5_count", "screened 134 compositions and atomized one, "
                                                          "which got as far as single tracks")
      and on_screen("1 atomized; it reached single tracks"),
      len(S5["comps"]) == ne[0] == 134 and len(atom) == 1 and atom[0]["furthest"] == "energy")
check("s5", "on screen", "Step 360 of 360", f"{len(steps)} steps; sum of n_eval {sum(ne)}", "run file `history`",
      on_screen('f"Step {k} of {self.n}"'), len(steps) == sum(ne) == 360)
fin = ", ".join(f"${v:,.0f} \u00d7{n}" for v, n in zip(sp, ne))
check("s5", "on screen", "final box totals (spend, count)", fin, "run file `spend`, `n_eval` (render.py adds up the steps)",
      True, all(abs(sp[i] - ne[i] * costs[i]) < 1e-9 for i in range(7)))
check("s5", "on screen", f"budget spent: {steps[-1]['x']:.1f} of 24 passes \u00b7 scored at 24 (at the end)",
      f"last step ends at {steps[-1]['x']:.4f}, starts at {(steps[-1]['cost'] - costs[R.GROUPS.index(steps[-1]['g'])]) / full - 16:.2f}",
      "run file `history`", on_screen('" \u00b7 scored at 24" if x > 24.05'),
      steps[-1]["x"] > 24.05 and 24 > (steps[-1]["cost"] - 300) / full - 16,
      "the run's last step (a $300 tensile test) starts inside the budget and ends past it; the regret curves "
      "are read at 24, before it, as in the tables")
cal = PKS["spend"]["pkgfn_long"]["calphad"]
check("s5", "both", "6,044 of 6,100 stopped at CALPHAD: 99%",
      f"{cal['not_continued']:,} of {cal['made']:,} = {cal['not_continued_share']:.2%}",
      "results_pkgfn/summary.json `spend.pkgfn_long.calphad`; " + cite("RESULTS.md", "6044 of the 6100"),
      spoken("s5_all", "6,044 of 6,100 screened compositions stopped at CALPHAD: 99 percent")
      and on_screen("All 48 runs: 6,044 of 6,100") and on_screen("at CALPHAD: 99%"),
      (cal["not_continued"], cal["made"]) == (6044, 6100) and f"{cal['not_continued_share']:.0%}" == "99%")
check("s5", "on screen", "Roughly 97\u201399% with a full search", "a rough extrapolation from 7 states",
      cite("RESULTS.md", "97 to 99% by a rough extrapolation"),
      on_screen("Roughly 97\u201399% with a full search"), True, "the Dec 25 check's qualifier for the 99%")
bp = POWDER["best_design_powder_regret"]
gs = RS["geo"]["eifn_sab"]["regret_refined"]
check("s5", "both", "composition and powder barely matter / \u201cAll 48 runs, regret \u00d710\u207b\u00b3: best starting powder, "
      "tuned \u2264 0.4, pKGFN at 24, geometric mean 3.5, EIFN at 24, geometric mean 5.4\u201d",
      f"best design powder, process re-tuned: max {bp['max'] * 1e3:.2f}, median {bp['median'] * 1e3:.2f} (\u00d71e-3); "
      f"geometric means at 24: pKGFN (a) {ga['24'][0] * 1e3:.2f}, EIFN {gs['24'][0] * 1e3:.2f}",
      f"audit/check_powder_value.json at {AUDIT}; results_reuse/summary.json `geo`; "
      + cite("RESULTS.md", "16 design powders is within 0.4e-3 of the optimum") + "; "
      + cite("RESULTS.md", "against final regrets of 3.5e-3 for pKGFN (a) and 5.4e-3 for EIFN"),
      spoken("s5_why", "on these functions, composition and powder barely matter")
      and on_screen('("best starting powder, tuned", "\u2264 0.4")') and on_screen('("pKGFN at 24, geometric mean", "3.5")')
      and on_screen('("EIFN at 24, geometric mean", "5.4")') and on_screen("All 48 runs, regret \u00d710\u207b\u00b3"),
      bp["max"] <= 0.4e-3 and f"{ga['24'][0] * 1e3:.1f}" == "3.5" and f"{gs['24'][0] * 1e3:.1f}" == "5.4",
      "the header says all 48 runs, so the block is not read as seed 21's (which ends with EIFN lower) "
      "(second claims review); the best starting powder's value is the largest over the 48 runs")
check("s5", "both", "that also makes reusing powder look free, which may not hold for real alloys / "
      "\u201cSo reusing powder looks free here\u201d", "$301 of each EIFN pass buys a new powder, which buys almost nothing here",
      cite("MCMC_DIMENSION.md", "which buys almost nothing on this problem") + "; "
      + cite("MCMC_DIMENSION.md", "Staged screening on a problem where composition matters, and real CALPHAD data"),
      spoken("s5_why", "That also makes reusing powder look free, which may not hold for real alloys")
      and on_screen("So reusing powder looks free here"), costs[0] + costs[1] == 301.0)
pk, ei = S5["pk_curve"][-1], S5["eifn_curve"][-1]
check("s5", "both", "on this seed, EIFN ends lower; pKGFN better on 31 of the 48",
      f"seed 21 at 24: pKGFN {10 ** pk:.1e}, EIFN {10 ** ei:.1e}; {L['24']['a_better']} of {L['24']['n']}",
      "run files (`regret_refined`, read at 24 as `value_at` does); results_pkgfn/summary.json `lead_16_to_24[24]`",
      spoken("s5_seedresult", "On this seed, EIFN ends lower. pKGFN was better on 31 of the 48")
      and on_screen("Seed 21: EIFN ends lower") and on_screen("All 48 seeds: pKGFN better on 31"),
      ei < pk and L["24"]["a_better"] == 31)
check("s5", "on screen", "rank of seed 21 (stated in the reply, not the video)",
      f"final regret rank {rule['final_rank']} of {rule['n']} ({10 ** rule['final_log10']:.1e} against a median of "
      f"{10 ** rule['median_final_log10']:.1e})", "run files via data_prep.campaign_rule", True, True)

# S6 and S7
check("s6", "both", "on the four-node problem, fantasy models paid off at 12 or more", f"q = 12: {iv(b12)}; q = 24: {iv(b24)}",
      "results_followup/summary.json `B`; " + cite("MCMC_DIMENSION.md", "items A, B, D and E are on Manu only"),
      spoken("s6_batches", "on the four-node problem, fantasy models paid off at 12 or more")
      and on_screen("fantasy models at 12 or more (on the four-node problem)"), b12["lo"] > 0 and b24["lo"] > 0)
rt = RS["compute"]["reuse"]["total_seconds"][0]
check("s6", "both", "on this network, reuse powder; partial evaluations add a smaller, late gain, at about 10 times the running time, "
      "on twice the cores / \u201cat about 10\u00d7 reuse-only EIFN's running time, on 2 cores to its 1\u201d",
      f"s per full pass of budget: (a) {sa} \u00d7 {na} / 24 = {pa:.0f}; reuse-only EIFN {rt:.0f} per run / 24 = {rt / 24:.0f}; "
      f"{pa / (rt / 24):.1f}\u00d7",
      "results_pkgfn/tables.md, Compute; results_reuse/summary.json `compute.reuse.total_seconds`; "
      + cite("RESULTS.md", "That is a median of about 2700 s of wall-clock compute per full evaluation's worth of budget") + "; "
      + cite("RESULTS.md", "A reuse-only seed took a median 1.8 hours (6416 s") + "; "
      + cite("RESULTS.md", "(a) ran on 2 threads and EIFN on 1") + "; " + cite("RESULTS.md", "at most 2.0 h) on one core"),
      spoken("s6_partial", "On this network, reuse powder. Partial evaluations then add a smaller, late gain, at about 10 times "
             "the running time, on twice the cores")
      and on_screen("LPBF network: reuse powder; pKGFN (a) adds a smaller,")
      and on_screen("late gain, at about 10\u00d7 reuse-only EIFN's running time, on 2 cores to its 1"),
      round(pa / (rt / 24)) == 10, "wall-clock time, so about 20\u00d7 in core-seconds; the cores are said with it (the audit's "
      "compute note; claims review)")
check("s6", "both", "still open: whether screening and new powders pay off where composition matters; whether a fuller search "
      "changes pKGFN's lead", "open questions",
      cite("MCMC_DIMENSION.md", "Staged screening on a problem where composition matters, and real CALPHAD data") + "; "
      + cite("MCMC_DIMENSION.md", "Its effect on the lead over EIFN is untested"),
      spoken("s6_open", "whether screening and new powders pay off where composition matters")
      and spoken("s6_open", "whether a fuller search changes pKGFN's lead")
      and on_screen("Where composition matters, as in real alloys:") and on_screen("Would a fuller search change pKGFN's lead?"), True)
check("s7", "both", "pull requests 381 and 468; doi.org/10.5281/zenodo.25142878", "PR 381 (issue 343), PR 468 (issue 464); concept DOI",
      cite("MCMC_DIMENSION.md", "[10.5281/zenodo.25142878](https://doi.org/10.5281/zenodo.25142878), the concept DOI"),
      spoken("s7_end", "pull requests 381 and 468") and on_screen("doi.org/10.5281/zenodo.25142878"), True)
check("s7", "on screen", "Audit: commit 645d0ad, with scene 2's MAP rerun", "the audit commit data_prep.py reads",
      "data_prep.py (`git show 645d0ad:...map_rerun_raw/...`); " + cite("MCMC_DIMENSION.md", "[audit at `645d0ad`]"),
      on_screen('("Audit:", "commit 645d0ad, with scene 2\'s MAP rerun")'), AUDIT == "645d0ad",
      "the current-prior MAP runs are in git at that commit, not in a Zenodo bundle")


def main() -> int:
    bad = [r for r in rows if not r["ok"]]
    out = ["# Number check", "",
           "Every number the video says or shows, against its committed source. Written by",
           "[`number_check.py`](number_check.py) from `orc/results_pkgfn/summary.json`,",
           "`orc/results_followup/summary.json`, `orc/results_reuse/summary.json` (PR 468's reuse arms and",
           "random search), the audit's outputs at `645d0ad` (read from git), the write-ups and",
           "`data/video_data.json` (which",
           "[`data_prep.py`](data_prep.py) recomputes from the committed runs with the analyses' own",
           "functions). A row passes only if the text is really in the narration or on screen (looked up in",
           "`narration.json` and `render.py`) and agrees with the source.", "",
           f"**{len(rows) - len(bad)} of {len(rows)} rows pass.**", "",
           "| # | scene | where | as in the video | from the source | source | ok |", "|---|---|---|---|---|---|---|"]
    for k, r in enumerate(rows, 1):
        note = f" ({r['note']})" if r["note"] else ""
        cells = [str(k), r["scene"], r["where"], r["shown"], r["value"] + note, r["source"], "yes" if r["ok"] else "**NO**"]
        out.append("| " + " | ".join(c.replace("|", "\\|").replace("\n", " ") for c in cells) + " |")
    (HERE / "number_check.md").write_text("\n".join(out) + "\n")
    for r in bad:
        print("FAIL:", r["scene"], r["shown"], "->", r["value"])
    print(f"{len(rows) - len(bad)} of {len(rows)} pass; wrote number_check.md")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
