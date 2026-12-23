"""Check every number the video says or shows against its committed source.

Each row names the scene, whether the number is spoken or on screen, the text exactly as it
appears in the video, the value recomputed here from the committed summaries and runs, and the
source. Spoken text is looked up in ``narration.json`` (the subtitle text) and on-screen text in
``render.py`` (or rebuilt with render.py's own formatting where render.py fills it in from the
data), so a row fails if the video's wording drifts from what was checked. Write-up quotes are
looked up in the committed Markdown and cited by line.

Run from the repo root after ``data_prep.py``:

    python -m benchmarks.partial_kgfn.video.number_check

Writes ``benchmarks/partial_kgfn/video/number_check.md`` and exits 1 if any row fails.
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ROOT = PKG.parents[1]
sys.path.insert(0, str(ROOT))

PKS = json.loads((PKG / "orc/results_pkgfn/summary.json").read_text())
FUS = json.loads((PKG / "orc/results_followup/summary.json").read_text())
VD = json.loads((HERE / "data/video_data.json").read_text())
NARR = {ln["id"]: ln for sc in json.loads((HERE / "narration.json").read_text())["scenes"] for ln in sc["lines"]}
RENDER = (HERE / "render.py").read_text().replace("\\u00b7", "\u00b7").replace("{MINUS}", "\u2212")
DOCS = {"RESULTS.md": PKG / "orc/RESULTS.md", "MCMC_DIMENSION.md": PKG / "MCMC_DIMENSION.md",
        "tables.md": PKG / "orc/results_pkgfn/tables.md"}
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
    for k, line in enumerate(DOCS[doc].read_text().splitlines(), 1):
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
check("s4", "on screen", "EIFN: a whole pass, $1,051 each", f"${full:,.0f}", "as above",
      on_screen("EIFN: a whole pass, $1,051 each"), full == 1051.0)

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
check("s2", "both", "48 seeds", f"n = {ad['n']} paired; {len(VD['s2']['curves']['pending']['seeds'])} runs per arm drawn",
      "results_followup/summary.json `C.q1`", spoken("s2_seeds", "48 seeds")
      and on_screen("regret of the best point tried, 48 seeds"),
      ad["n"] == 48 and all(len(v["seeds"]) == 48 for v in VD["s2"]["curves"].values()))
check("s2", "both", "1.6 times lower / 1.6\u00d7 lower", f"10^{abs(ad['mean']):.4f} = {10 ** abs(ad['mean']):.2f}",
      "results_followup/summary.json `C.q1[(a) - (d) regret_best_observed]`; "
      + cite("MCMC_DIMENSION.md", "(a) ended 1.6 times lower than (d)"),
      spoken("s2_result", "1.6 times lower") and on_screen("(a) vs (d): 1.6\u00d7 lower"), times(ad["mean"]) == "1.6\u00d7")
p = VD["s2"]["paired"]
check("s2", "on screen", f"{iv(p['a-d'])}, p = 0.002", f"{iv(ad)}, {pval(ad['p'])}",
      "as above (the on-screen interval is drawn from video_data.json, recomputed from the runs)",
      True, iv(p["a-d"]) == iv(ad) and pval(ad["p"]) == "p = 0.002" and on_screen("p = 0.002"))
check("s2", "both", "4.9 times lower / 4.9\u00d7 lower", f"10^{abs(am['mean']):.4f} = {10 ** abs(am['mean']):.3f}",
      "results_followup/summary.json `C.q1[(a) - MAP regret_best_observed]`; "
      + cite("MCMC_DIMENSION.md", "and 4.9 times"),
      spoken("s2_result", "4.9 times lower") and on_screen("(a) vs MAP GP: 4.9\u00d7 lower"),
      abs(10 ** abs(am["mean"]) - 4.9) < 0.06,
      "the write-up's 4.9; unrounded 4.95, and 10^0.69 (the shown mean) is 4.90")
check("s2", "on screen", f"{iv(p['a-map'])}, p < 0.001", f"{iv(am)}, {pval(am['p'])}", "as above",
      on_screen("p < 0.001"), iv(p["a-map"]) == iv(am) and am["p"] < 1e-3)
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
check("s3", "both", "12 and 24: 2 and 2.5 times lower / \u201c2.0\u00d7 \u00b7 p = 0.009\u201d, \u201c2.5\u00d7 \u00b7 p < 0.001\u201d",
      f"q = 12: {iv(b12)}, {times(b12['mean'])}, {pval(b12['p'])}; q = 24: {iv(b24)}, {times(b24['mean'])}, "
      f"{pval(b24['p'])} (Holm {FUS['B']['holm'][0]:.3f}, {FUS['B']['holm'][1]:.1e})",
      "results_followup/summary.json `B`; " + cite("MCMC_DIMENSION.md", "2.0 and 2.5 times lower final regret") + "; "
      + cite("MCMC_DIMENSION.md", "each against the criterion its question stated") + "; "
      + cite("MCMC_DIMENSION.md", "significant after Holm's adjustment over the two"),
      spoken("s3_large", "with the test also fixed in advance, the lead is clear: 2 and 2.5 times lower")
      and on_screen("2.0\u00d7 \u00b7 p = 0.009")
      and on_screen("2.5\u00d7 \u00b7 p < 0.001") and on_screen("q = 12, seeds 0\u201347") and on_screen("q = 24, seeds 0\u201347"),
      times(b12["mean"]) == "2.0\u00d7" and times(b24["mean"]) == "2.5\u00d7" and pval(b12["p"]) == "p = 0.009"
      and b24["p"] < 1e-3 and iv(S3["q12"]) == iv(b12) and iv(S3["q24"]) == iv(b24))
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

# S4: pKGFN against EIFN on 48 seeds
L = PKS["lead_16_to_24"]["pkgfn_long - eifn_sab (regret_refined)"]
P = PKS["paired"]["pkgfn_long - eifn_sab (regret_refined)"]
c4 = VD["s4"]["curves"]
check("s4", "both", "same 16 complete passes, 24 more", "16-point initial design; budgets 0-24 full evaluations",
      cite("tables.md", "after the 16-point initial design"),
      spoken("s4_budget", "same 16 complete passes") and spoken("s4_budget", "24 more passes")
      and on_screen("Same start: 16 complete passes. Same budget: 24 more."), True)
nd = c4["pkgfn_d_long"]["n"]
check("s4", "both", "48 seeds", f"(a) {min(c4['pkgfn_long']['n'])}, EIFN {min(c4['eifn_sab']['n'])} at every budget; "
      f"(d) 48 up to 23.7, {nd[-1]} at 24", "results_pkgfn/summary.json `seeds_at_budget`; "
      + cite("RESULTS.md", "(d) 47: one seed stopped at its 9 h cap at 23.7"),
      spoken("s4_watch", "48 seeds") and on_screen("Regret of the recommendation, 48 seeds"),
      PKS["seeds_at_budget"]["pkgfn_long"]["refined"]["24"] == 48 and min(c4["pkgfn_long"]["n"]) == 48
      and min(c4["eifn_sab"]["n"]) == 48, "the (d) line (dashed, no seed lines) averages 47 seeds from 23.75")
largest = min((P[b]["mean"], b) for b in ("2", "4", "8", "12", "16", "20", "24"))[1]
check("s4", "both", "lead largest 16 passes into the budget: 1.9 times / \u201c1.9\u00d7\u201d, \u201cAt 16 passes: 1.9\u00d7 lower\u201d",
      f"ratio {L['ratio_16']:.3f}; largest lead at {largest} of 2-24",
      "results_pkgfn/summary.json `lead_16_to_24`, `paired`; " + cite("RESULTS.md", "is largest at 16, 1.9 times lower regret"),
      spoken("s4_lead16", "largest 16 passes into the budget: 1.9 times") and on_screen("At 16 passes: 1.9\u00d7 lower"),
      f"{L['ratio_16']:.1f}" == "1.9" and largest == "16")
for n in ("16", "24"):
    c, v = L[n], VD["s4"]["paired_a_eifn"][n]
    check("s4", "on screen", f"{iv(v)} log10 \u00b7 {pval(v['p'])} \u00b7 better on {v['a_better']} of {v['n']}",
          f"{iv(c)}, {pval(c['p'])}, {c['a_better']} of {c['n']}",
          f"results_pkgfn/summary.json `lead_16_to_24[{n}]`",
          True, iv(v) == iv(c) and pval(v["p"]) == pval(c["p"]) and (v["a_better"], v["n"]) == (c["a_better"], c["n"]))
check("s4", "both", "still 1.5 times lower, better on 31 of 48 / \u201c1.5\u00d7\u201d",
      f"ratio {L['ratio_24']:.3f}; {L['24']['a_better']} of {L['24']['n']}",
      "results_pkgfn/summary.json `lead_16_to_24`; " + cite("RESULTS.md", "better on 31 of 48 seeds"),
      spoken("s4_lead24", "still 1.5 times lower, and better on 31 of 48 seeds") and on_screen("At 24 passes: 1.5\u00d7 lower"),
      f"{L['ratio_24']:.1f}" == "1.5" and L["24"]["a_better"] == 31 and L["24"]["n"] == 48)
ch, lead16 = L["change"], -L["16"]["mean"]
check("s4", "both", "whether EIFN closes the gap is unclear: a third on average, none to three quarters / "
      "\u201c32% of the lead on average (interval: none to \u00be)\u201d",
      f"{L['lead_gone']:.1%} of the lead at 16; change {iv(ch)} = {ch['lo'] / lead16:+.0%} to {ch['hi'] / lead16:.0%} of it, "
      f"p = {ch['p']:.2f}", "results_pkgfn/summary.json `lead_16_to_24.change`, `lead_gone`; "
      + cite("MCMC_DIMENSION.md", "with an interval from none of it to three quarters") + "; "
      + cite("RESULTS.md", "the 48 seeds don't show that EIFN closes the gap at all"),
      spoken("s4_closes", "Whether EIFN closes the gap by the end is unclear: a third on average")
      and spoken("s4_closes", "from none of it to three quarters")
      and on_screen("By 24, EIFN closes 32% of the lead on average (interval: none to \u00be)"),
      f"{L['lead_gone']:.0%}" == "32%" and ch["lo"] < 0 and 0.7 <= ch["hi"] / lead16 <= 0.8 and ch["p"] > 0.05)
check("s4", "both", "an early look at the first 25 seeds to finish had suggested 60%; the easier seeds, it overstated",
      "25 seeds: 2.4\u00d7 at 16 to 1.4\u00d7 at 24, so 1 - log 1.4 / log 2.4 = "
      f"{1 - math.log10(1.4) / math.log10(2.4):.0%} closed",
      cite("RESULTS.md", "not the 60% that the 25 seeds finished before suggested") + "; "
      + cite("RESULTS.md", "overstated the closing: they were the easier seeds"),
      spoken("s4_60", "An early look, at the first 25 seeds to finish, had suggested 60 percent; those were the easier seeds, and overstated it")
      and on_screen("The first 25 seeds to finish (the easier ones) overstated it: 60%"),
      round(1 - math.log10(1.4) / math.log10(2.4), 1) == 0.6)
Pc = PKS["paired"]["pkgfn_long - eifn_c (regret_recommended)"]["24"]
check("s4", "both", "issue 343's own EIFN runs, set up a little differently: a smaller lead at 24, 1.3 times, not significant / "
      "\u201c1.3\u00d7 at 24, interval spans 0\u201d",
      f"{iv(Pc)}, {times(Pc['mean'])}, {pval(Pc['p'])}, n = {Pc['n']} (C's rule, the only score C's runs have)",
      "results_pkgfn/summary.json `paired[pkgfn_long - eifn_c (regret_recommended)]`; "
      + cite("RESULTS.md", "1.3 times at 24 (interval reaching 0)"),
      spoken("s4_c", "Issue 343's own EIFN runs, set up a little differently, give a smaller lead at 24: 1.3 times, and not significant")
      and on_screen("Issue 343's EIFN runs, on its score: 1.3\u00d7 at 24, interval spans 0"),
      times(Pc["mean"]) == "1.3\u00d7" and Pc["lo"] < 0 < Pc["hi"] and Pc["p"] > 0.05 and Pc["n"] == 48)
Pd = PKS["paired"]["pkgfn_long - pkgfn_d_long (regret_refined)"]
lvl = {b: Pd[b] for b in ("4", "8", "12", "16")}
check("s4", "both", "(d) level with (a) from 4 to 16 passes; later trails a little, not significant by 24",
      "; ".join(f"{b}: {iv(c)}" for b, c in lvl.items()) + f"; 20: {iv(Pd['20'])}, p = {Pd['20']['p']:.2f}; "
      f"24: {iv(Pd['24'])} (n = {Pd['24']['n']})",
      "results_pkgfn/summary.json `paired[pkgfn_long - pkgfn_d_long]`; " + cite("RESULTS.md", "it is level with (a) from 4 to 16"),
      spoken("s4_d", "keeps pace with aligned draws from 4 to 16 passes") and spoken("s4_d", "Later it trails a little, though by 24 the gap "
                                                                 "is not significant")
      and on_screen("(d): level with (a) from 4 to 16 passes"),
      all(c["lo"] < 0 < c["hi"] for c in lvl.values()) and Pd["20"]["hi"] < 0 and Pd["24"]["lo"] < 0 < Pd["24"]["hi"])
tab = (PKG / "orc/results_pkgfn/tables.md").read_text().split("## Compute", 1)[1]  # the compute table only
sa = float(re.search(r"\| pKGFN \(a\), 48 h cap \| 48 \| \d+ \| ([\d.]+) \|", tab).group(1))
sd = float(re.search(r"\| pKGFN \(d\), 9 h cap \| 48 \| \d+ \| ([\d.]+) \|", tab).group(1))
check("s4", "both", "at a quarter of the compute / \u201cat \u00bc of the compute\u201d",
      f"median s per step {sd} / {sa} = {sd / sa:.2f}; per full evaluation 630 / 2700 s = {630 / 2700:.2f}",
      "results_pkgfn/tables.md, Compute (the full-budget arms); " + cite("RESULTS.md", "630 s per full evaluation"),
      spoken("s4_d", "at a quarter of the compute") and on_screen("at \u00bc of the compute"), 0.2 <= sd / sa <= 0.3)

# S5: seed 21, step by step
rule = S5["rule"]
steps = S5["steps"]
check("s5", "both", "seed 21, closest to the 48-run average spend by type",
      f"seed {rule['seed']}: L1 {rule['l1']:.3f}; next {rule['runner_up'][0]} at {rule['runner_up_l1'][0]:.3f} (of {rule['n']})",
      "run files via data_prep.campaign_rule", spoken("s5_seed", "seed 21")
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
check("s5", "on screen", f"budget spent: {steps[-1]['x']:.1f} of 24 passes (at the end)",
      f"last step ends at {steps[-1]['x']:.4f}, starts at {(steps[-1]['cost'] - costs[R.GROUPS.index(steps[-1]['g'])]) / full - 16:.2f}",
      "run file `history`", True, steps[-1]["x"] > 24 > (steps[-1]["cost"] - 300) / full - 16,
      "the run's last step (a $300 tensile test) starts inside the budget and ends past it; the regret curves "
      "are read at 24, before it, as in the tables")
cal = PKS["spend"]["pkgfn_long"]["calphad"]
check("s5", "both", "6,044 of 6,100 stopped at CALPHAD: 99%",
      f"{cal['not_continued']:,} of {cal['made']:,} = {cal['not_continued_share']:.2%}",
      "results_pkgfn/summary.json `spend.pkgfn_long.calphad`; " + cite("RESULTS.md", "6044 of the 6100"),
      spoken("s5_all", "6,044 of 6,100 screened compositions stopped at CALPHAD: 99 percent")
      and on_screen("All 48 runs: 6,044 of 6,100") and on_screen("at CALPHAD: 99%"),
      (cal["not_continued"], cal["made"]) == (6044, 6100) and f"{cal['not_continued_share']:.0%}" == "99%")
kc, kp = PKS["kg"]["pkgfn_long"]["calphad"], PKS["kg"]["pkgfn_long"]["powder"]
check("s5", "on screen", "CALPHAD screen 1.4\u00d710\u207b\u2077; atomization 6.5\u00d710\u207b\u2079; 21\u00d7 over",
      f"{kc['kg_per_cost_median']:.2e}; {kp['kg_per_cost_median']:.2e}; ratio {kc['kg_per_cost_median'] / kp['kg_per_cost_median']:.1f}",
      "results_pkgfn/summary.json `kg.pkgfn_long`; " + cite("RESULTS.md", "beats atomization 21 times over"),
      on_screen("CALPHAD screen  1.4\u00d710\u207b\u2077") and on_screen("atomization  6.5\u00d710\u207b\u2079")
      and on_screen("A screen wins per dollar, 21\u00d7 over"),
      f"{kc['kg_per_cost_median']:.1e}" == "1.4e-07" and f"{kp['kg_per_cost_median']:.1e}" == "6.5e-09"
      and round(kc["kg_per_cost_median"] / kp["kg_per_cost_median"]) == 21)
check("s5", "spoken", "screening a new composition for $1 beats atomizing a screened one for $300",
      "$1 against $300 (per dollar, as above)", "run file `group_costs`",
      spoken("s5_why", "screening a new composition for $1 beats atomizing a screened one for $300"), costs[:2] == [1.0, 300.0])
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
      spoken("s6_batches", "On the four-node problem, fantasy models paid off at 12 or more")
      and on_screen("fantasy models at 12 or more (on the four-node problem)"), b12["lo"] > 0 and b24["lo"] > 0)
na = int(re.search(r"\| pKGFN \(a\), 48 h cap \| 48 \| (\d+) \|", tab).group(1))
nd = int(re.search(r"\| pKGFN \(d\), 9 h cap \| 48 \| (\d+) \|", tab).group(1))
se = float(re.search(r"\| EIFN, sample_around_best \| 48 \| 24 \| ([\d.]+) \|", tab).group(1))
pa, pd_ = sa * na / 24, sd * nd / 24
check("s6", "both", "at 5 to 21 times the compute of EIFN / \u201cat 5\u201321\u00d7 its compute\u201d",
      f"s per full pass of budget: (a) {sa} \u00d7 {na} / 24 = {pa:.0f}, (d) {sd} \u00d7 {nd} / 24 = {pd_:.0f}, "
      f"EIFN {se}; {pd_ / se:.1f}\u00d7 and {pa / se:.1f}\u00d7",
      "results_pkgfn/tables.md, Compute (median steps and s per step); "
      + cite("RESULTS.md", "2700 s of compute per full evaluation's worth of budget, 21 times") + "; "
      + cite("RESULTS.md", "630 s per full evaluation, 5 times EIFN's"),
      spoken("s6_partial", "at 5 to 21 times the compute of EIFN") and on_screen("at 5\u201321\u00d7 its compute"),
      round(pd_ / se) == 5 and round(pa / se) == 21)
check("s6", "both", "partial evaluations ahead at 16 and 24 passes; (d) cheaper through 16, (a) safer to 24",
      f"16: {iv(L['16'])}; 24: {iv(L['24'])}", "results_pkgfn/summary.json `lead_16_to_24`; "
      + cite("MCMC_DIMENSION.md", "(d) is\n".split("\n")[0]) + "; " + cite("MCMC_DIMENSION.md", "(a) is the safer one"),
      spoken("s6_partial", "partial evaluations came out ahead") and on_screen("led EIFN at 16 and 24 passes,"),
      L["16"]["hi"] < 0 and L["24"]["hi"] < 0,
      "at 8 passes the lead's interval reaches 0 (-0.12 [-0.29, +0.05]), so the video does not say 'at every budget'")
check("s6", "both", "open: whether a rule that looks further ahead would screen better; what real CALPHAD data are worth",
      "open question", cite("MCMC_DIMENSION.md", "Staged screening with a less myopic rule, and real CALPHAD data"),
      spoken("s6_open", "whether a rule that looks further ahead would screen better")
      and on_screen("Would a rule that looks further ahead screen better?") and on_screen("Real CALPHAD data"), True)
check("s7", "both", "pull requests 381 and 468; doi.org/10.5281/zenodo.25142878", "PR 381 (issue 343), PR 468 (issue 464); concept DOI",
      cite("MCMC_DIMENSION.md", "[10.5281/zenodo.25142878](https://doi.org/10.5281/zenodo.25142878), the concept DOI"),
      spoken("s7_end", "pull requests 381 and 468") and on_screen("doi.org/10.5281/zenodo.25142878"), True)


def main() -> int:
    bad = [r for r in rows if not r["ok"]]
    out = ["# Number check", "",
           "Every number the video says or shows, against its committed source. Written by",
           "[`number_check.py`](number_check.py) from `orc/results_pkgfn/summary.json`,",
           "`orc/results_followup/summary.json`, the write-ups and `data/video_data.json` (which",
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
