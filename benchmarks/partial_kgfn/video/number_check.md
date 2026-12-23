# Number check

Every number the video says or shows, against its committed source. Written by
[`number_check.py`](number_check.py) from `orc/results_pkgfn/summary.json`,
`orc/results_followup/summary.json`, the write-ups and `data/video_data.json` (which
[`data_prep.py`](data_prep.py) recomputes from the committed runs with the analyses' own
functions). A row passes only if the text is really in the narration or on screen (looked up in
`narration.json` and `render.py`) and agrees with the source.

**49 of 49 rows pass.**

| # | scene | where | as in the video | from the source | source | ok |
|---|---|---|---|---|---|---|
| 1 | s0 | spoken | $1 to $300 | $1 to $300 | run file `group_costs` (seed 21); RESULTS.md line 862: “\| calphad (CALPHAD screening) \|” | yes |
| 2 | s1 | on screen | steps from $1 to $300 | $1 to $300 | as above | yes |
| 3 | s1 | spoken | CALPHAD, a $1 phase calculation | $1 | run file `group_costs[0]` | yes |
| 4 | s1 | spoken | atomized into powder for $300 | $300 | run file `group_costs[1]`; RESULTS.md line 863: “200 + 50 + 30 + 20 = 300” | yes |
| 5 | s1, s4 | on screen | box costs $1, $300, $100, $100, $50, $200, $300 | $1, $300, $100, $100, $50, $200, $300 | run file `group_costs`; RESULTS.md cost table (lines 862-868) | yes |
| 6 | s1 | both | One full pass: $1,051 | $1,051 (run file `full_cost` 1,051) | run file; tables.md line 3: “(1051 each” | yes |
| 7 | s4 | on screen | EIFN: a whole pass, $1,051 each | $1,051 | as above | yes |
| 8 | s2 | spoken | eight plausible versions | M = 8 | RESULTS.md line 684: “the same `M = 8`” | yes |
| 9 | s2 | spoken | compared five ways to carry those versions down the chain. Here are two of them. | options (a) to (e); the video shows (a) and (d) | MCMC_DIMENSION.md line 226: “the five options against the outer product, on fixed models”; MCMC_DIMENSION.md line 69: “(e), the outer product” | yes |
| 10 | s2 | both | 48 seeds | n = 48 paired; 48 runs per arm drawn | results_followup/summary.json `C.q1` | yes |
| 11 | s2 | both | 1.6 times lower / 1.6× lower | 10^0.1998 = 1.58 | results_followup/summary.json `C.q1[(a) - (d) regret_best_observed]`; MCMC_DIMENSION.md line 619: “(a) ended 1.6 times lower than (d)” | yes |
| 12 | s2 | on screen | −0.20 [−0.32, −0.09], p = 0.002 | −0.20 [−0.32, −0.09], p = 0.002 | as above (the on-screen interval is drawn from video_data.json, recomputed from the runs) | yes |
| 13 | s2 | both | 4.9 times lower / 4.9× lower | 10^0.6949 = 4.953 (the write-up's 4.9; unrounded 4.95, and 10^0.69 (the shown mean) is 4.90) | results_followup/summary.json `C.q1[(a) - MAP regret_best_observed]`; MCMC_DIMENSION.md line 619: “and 4.9 times” | yes |
| 14 | s2 | on screen | −0.69 [−0.82, −0.56], p < 0.001 | −0.69 [−0.82, −0.56], p < 0.001 | as above | yes |
| 15 | s2 | both | four-node test problem: no clear difference, 0.00 [−0.34, +0.31] (shown without the sign of −0.00) | Manu, EIFN q = 1, M = 8, 48 seeds: -0.00 [-0.34, +0.31], p = 0.98 | RESULTS.md line 796: “\| Manu \| 8 (first session) \| 48 \| -0.00 [-0.34, +0.31] \| 0.98 \|”; RESULTS.md line 165: “one four-node problem” | yes |
| 16 | s3 | spoken | 95 percent interval | 95% percentile bootstrap of the mean paired difference | MCMC_DIMENSION.md line 586: “confirmed if the 95% interval” | yes |
| 17 | s3 | both | about twice as good, q = 8 / “2.1× · first look”, seeds 0–47 | +0.33 [+0.08, +0.59], 2.1×, n = 48, p = 0.015 | results_followup/summary.json `A_old`; RESULTS.md line 634: “\| 0-47 (second session) \| +0.33 [+0.08, +0.59] \| 0.015 \|” | yes |
| 18 | s3 | both | 48 new seeds, interval spans zero / “1.4× · not confirmed”, seeds 48–95 | +0.16 [−0.09, +0.41], 1.4×, n = 48, p = 0.232 | results_followup/summary.json `A`; MCMC_DIMENSION.md line 585: “on seeds 48-95”; MCMC_DIMENSION.md line 584: “fixed in the issue before any result came in” | yes |
| 19 | s3 | both | 12 and 24: 2 and 2.5 times lower / “2.0× · p = 0.009”, “2.5× · p < 0.001” | q = 12: +0.29 [+0.08, +0.49], 2.0×, p = 0.009; q = 24: +0.39 [+0.23, +0.57], 2.5×, p < 0.001 (Holm 0.009, 2.2e-05) | results_followup/summary.json `B`; MCMC_DIMENSION.md line 595: “2.0 and 2.5 times lower final regret”; MCMC_DIMENSION.md line 575: “each against the criterion its question stated”; MCMC_DIMENSION.md line 596: “significant after Holm's adjustment over the two” | yes |
| 20 | s3 | both | LPBF, batches of 2, 4 and 8, 48 seeds: matched (level), at no more than half the compute (≤ 0.5×) | q = 2: +0.05 [−0.07, +0.18], compute 0.49×, n = 48; q = 4: −0.17 [−0.33, −0.03], compute 0.38×, n = 48; q = 8: −0.00 [−0.13, +0.14], compute 0.36×, n = 48 (q = 4's interval favors MC pending points before Holm's adjustment (p = 0.028), not after (0.084)) | results_followup/summary.json `C.batch`; MCMC_DIMENSION.md line 627: “though not”; MCMC_DIMENSION.md line 79: “at 0.35 to 0.5 times their compute” | yes |
| 21 | s4 | both | same 16 complete passes, 24 more | 16-point initial design; budgets 0-24 full evaluations | tables.md line 3: “after the 16-point initial design” | yes |
| 22 | s4 | both | 48 seeds | (a) 48, EIFN 48 at every budget; (d) 48 up to 23.7, 47 at 24 (the (d) line (dashed, no seed lines) averages 47 seeds from 23.75) | results_pkgfn/summary.json `seeds_at_budget`; RESULTS.md line 7: “(d) 47: one seed stopped at its 9 h cap at 23.7” | yes |
| 23 | s4 | both | lead largest 16 passes into the budget: 1.9 times / “1.9×”, “At 16 passes: 1.9× lower” | ratio 1.895; largest lead at 16 of 2-24 | results_pkgfn/summary.json `lead_16_to_24`, `paired`; RESULTS.md line 8: “is largest at 16, 1.9 times lower regret” | yes |
| 24 | s4 | on screen | −0.28 [−0.43, −0.13] log10 · p < 0.001 · better on 31 of 48 | −0.28 [−0.43, −0.13], p < 0.001, 31 of 48 | results_pkgfn/summary.json `lead_16_to_24[16]` | yes |
| 25 | s4 | on screen | −0.19 [−0.34, −0.05] log10 · p = 0.015 · better on 31 of 48 | −0.19 [−0.34, −0.05], p = 0.015, 31 of 48 | results_pkgfn/summary.json `lead_16_to_24[24]` | yes |
| 26 | s4 | both | still 1.5 times lower, better on 31 of 48 / “1.5×” | ratio 1.541; 31 of 48 | results_pkgfn/summary.json `lead_16_to_24`; RESULTS.md line 10: “better on 31 of 48 seeds” | yes |
| 27 | s4 | both | whether EIFN closes the gap is unclear: a third on average, none to three quarters / “32% of the lead on average (interval: none to ¾)” | 32.4% of the lead at 16; change +0.09 [−0.03, +0.21] = -12% to 76% of it, p = 0.15 | results_pkgfn/summary.json `lead_16_to_24.change`, `lead_gone`; MCMC_DIMENSION.md line 116: “with an interval from none of it to three quarters”; RESULTS.md line 991: “the 48 seeds don't show that EIFN closes the gap at all” | yes |
| 28 | s4 | both | an early look at the first 25 seeds to finish had suggested 60%; the easier seeds, it overstated | 25 seeds: 2.4× at 16 to 1.4× at 24, so 1 - log 1.4 / log 2.4 = 62% closed | RESULTS.md line 12: “not the 60% that the 25 seeds finished before suggested”; RESULTS.md line 993: “overstated the closing: they were the easier seeds” | yes |
| 29 | s4 | both | issue 343's own EIFN runs, set up a little differently: a smaller lead at 24, 1.3 times, not significant / “1.3× at 24, interval spans 0” | −0.12 [−0.30, +0.06], 1.3×, p = 0.206, n = 48 (C's rule, the only score C's runs have) | results_pkgfn/summary.json `paired[pkgfn_long - eifn_c (regret_recommended)]`; RESULTS.md line 13: “1.3 times at 24 (interval reaching 0)” | yes |
| 30 | s4 | both | (d) level with (a) from 4 to 16 passes; later trails a little, not significant by 24 | 4: −0.04 [−0.19, +0.10]; 8: +0.04 [−0.14, +0.23]; 12: −0.02 [−0.16, +0.14]; 16: −0.06 [−0.23, +0.10]; 20: −0.18 [−0.37, −0.01], p = 0.04; 24: −0.10 [−0.28, +0.08] (n = 47) | results_pkgfn/summary.json `paired[pkgfn_long - pkgfn_d_long]`; RESULTS.md line 997: “it is level with (a) from 4 to 16” | yes |
| 31 | s4 | both | at a quarter of the compute / “at ¼ of the compute” | median s per step 48.8 / 186.2 = 0.26; per full evaluation 630 / 2700 s = 0.23 | results_pkgfn/tables.md, Compute (the full-budget arms); RESULTS.md line 1121: “630 s per full evaluation” | yes |
| 32 | s5 | both | seed 21, closest to the 48-run average spend by type | seed 21: L1 0.049; next 38 at 0.052 (of 48) | run files via data_prep.campaign_rule | yes |
| 33 | s5 | spoken | on the 16 starting powders | 16 design powders | RESULTS.md line 1055: “single tracks on the 16 design powders” | yes |
| 34 | s5 | spoken | most of the money goes to single tracks and pads | seed 21: 77%; all 48 runs: 61.8% + 13.9% | run file `spend`; RESULTS.md line 1029: “\| energy (single tracks) \| 61.8% \|” | yes |
| 35 | s5 | spoken | about every third step screens a new composition for $1 | seed 21: 134 of 360 steps (37%); all runs: 34% | run file `n_eval`; results_pkgfn/summary.json `kg.pkgfn_long.calphad.chosen`; RESULTS.md line 1044: “pKGFN screens a composition at about every third step” | yes |
| 36 | s5 | both | screened 134 compositions and atomized one, which got as far as single tracks | 134 screened (n_eval 134); 1 atomized (step 251), furthest group `energy` | run file `records` via data_prep.campaign | yes |
| 37 | s5 | on screen | Step 360 of 360 | 360 steps; sum of n_eval 360 | run file `history` | yes |
| 38 | s5 | on screen | final box totals (spend, count) | $134 ×134, $300 ×1, $15,400 ×154, $4,100 ×41, $500 ×10, $2,000 ×10, $3,000 ×10 | run file `spend`, `n_eval` (render.py adds up the steps) | yes |
| 39 | s5 | on screen | budget spent: 24.2 of 24 passes (at the end) | last step ends at 24.1998, starts at 23.91 (the run's last step (a $300 tensile test) starts inside the budget and ends past it; the regret curves are read at 24, before it, as in the tables) | run file `history` | yes |
| 40 | s5 | both | 6,044 of 6,100 stopped at CALPHAD: 99% | 6,044 of 6,100 = 99.08% | results_pkgfn/summary.json `spend.pkgfn_long.calphad`; RESULTS.md line 1045: “6044 of the 6100” | yes |
| 41 | s5 | on screen | CALPHAD screen 1.4×10⁻⁷; atomization 6.5×10⁻⁹; 21× over | 1.36e-07; 6.54e-09; ratio 20.8 | results_pkgfn/summary.json `kg.pkgfn_long`; RESULTS.md line 1080: “beats atomization 21 times over” | yes |
| 42 | s5 | spoken | screening a new composition for $1 beats atomizing a screened one for $300 | $1 against $300 (per dollar, as above) | run file `group_costs` | yes |
| 43 | s5 | both | on this seed, EIFN ends lower; pKGFN better on 31 of the 48 | seed 21 at 24: pKGFN 7.0e-03, EIFN 3.9e-03; 31 of 48 | run files (`regret_refined`, read at 24 as `value_at` does); results_pkgfn/summary.json `lead_16_to_24[24]` | yes |
| 44 | s5 | on screen | rank of seed 21 (stated in the reply, not the video) | final regret rank 35 of 48 (7.0e-03 against a median of 4.1e-03) | run files via data_prep.campaign_rule | yes |
| 45 | s6 | both | on the four-node problem, fantasy models paid off at 12 or more | q = 12: +0.29 [+0.08, +0.49]; q = 24: +0.39 [+0.23, +0.57] | results_followup/summary.json `B`; MCMC_DIMENSION.md line 821: “items A, B, D and E are on Manu only” | yes |
| 46 | s6 | both | at 5 to 21 times the compute of EIFN / “at 5–21× its compute” | s per full pass of budget: (a) 186.2 × 348 / 24 = 2700, (d) 48.8 × 320 / 24 = 651, EIFN 128.5; 5.1× and 21.0× | results_pkgfn/tables.md, Compute (median steps and s per step); RESULTS.md line 1120: “2700 s of compute per full evaluation's worth of budget, 21 times”; RESULTS.md line 1121: “630 s per full evaluation, 5 times EIFN's” | yes |
| 47 | s6 | both | partial evaluations ahead at 16 and 24 passes; (d) cheaper through 16, (a) safer to 24 | 16: −0.28 [−0.43, −0.13]; 24: −0.19 [−0.34, −0.05] (at 8 passes the lead's interval reaches 0 (-0.12 [-0.29, +0.05]), so the video does not say 'at every budget') | results_pkgfn/summary.json `lead_16_to_24`; MCMC_DIMENSION.md line 117: “(d) is”; MCMC_DIMENSION.md line 120: “(a) is the safer one” | yes |
| 48 | s6 | both | open: whether a rule that looks further ahead would screen better; what real CALPHAD data are worth | open question | MCMC_DIMENSION.md line 964: “Staged screening with a less myopic rule, and real CALPHAD data” | yes |
| 49 | s7 | both | pull requests 381 and 468; doi.org/10.5281/zenodo.25142878 | PR 381 (issue 343), PR 468 (issue 464); concept DOI | MCMC_DIMENSION.md line 1024: “[10.5281/zenodo.25142878](https://doi.org/10.5281/zenodo.25142878), the concept DOI” | yes |
