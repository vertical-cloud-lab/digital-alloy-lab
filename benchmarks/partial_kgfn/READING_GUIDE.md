# Reading guide

This guide covers the three methods: the SAAS network model with aligned draws (option (a)),
EIFN on new or reused powder, and pKGFN. Their code is the four modules at this level, about 1,470
lines, read in the order below.

To read the methods, only one thing in the subfolders is needed: the initial design's NUTS
draws, which every run starts from. They are in `orc/results_followup/c_lpbf/`, with
`optimum.json`, the best value of the noiseless objective. The draws were fitted once for issue
343's benchmark. The "c" stands for that benchmark's item C; it has nothing to do with `C`, the
number of configurations. Running pKGFN's command line also goes through `orc/step3.py`,
`orc/lpbf.py` and the batch code in `batch/`.

**The published runs used the code before three fixes** (2027-01-02): EIFN's refined
recommendation now also starts from the last one, as pKGFN's does; the `reuse` and `choice` arms'
incumbent scores the observed points with their measured D50 and apparent density, as their search
does; and pKGFN stops when the step it chose costs more than what is left, instead of passing the
budget. The last commit that reproduces every stored result is `7cdb8e8e`.
[`orc/fix_check/`](orc/fix_check/) shows what each fix changes.

[`BACKGROUND.md`](BACKGROUND.md) gives the reasons behind the choices.
[`MCMC_DIMENSION.md`](MCMC_DIMENSION.md) compares option (a) with the other ways of handling the
MCMC draws.

| # | file | lines | what it does |
|---|---|---|---|
| 1 | [`lpbf_problem.py`](lpbf_problem.py) | 288 | The test network: 13 inputs in [0, 1], 10 nodes, the noise, and the objective (yield strength minus the process-window violation). The node functions are those of `benchmarks/bofn_expanded_demo.py`, and the graph is a `dag.DAG`. Read [`LPBFNetwork`](lpbf_problem.py#L156-L219), and [`violation` and `window_objective`](lpbf_problem.py#L109-L123). |
| 2 | [`saas_network.py`](saas_network.py) | 281 | One SAAS GP per node, fitted with NUTS. Samples of the network with aligned draws, their log expected improvement, and the recommendation. |
| 3 | [`eifn_lpbf.py`](eifn_lpbf.py) | 354 | EIFN, one evaluation at a time, in three arms: a new powder every time (`new`), one of the 16 design powders (`reuse`), or whichever is better per dollar (`choice`). |
| 4 | [`pkgfn_lpbf.py`](pkgfn_lpbf.py) | 546 | pKGFN: each step runs the one group of experiments with the largest knowledge gradient per unit cost. |
| 5 | [`test_eifn_lpbf.py`](test_eifn_lpbf.py), [`test_pkgfn_lpbf.py`](test_pkgfn_lpbf.py), [`test_lpbf_problem.py`](test_lpbf_problem.py) | 793 | What each piece is expected to do, on small settings. The last two also import the batch code in `batch/`. Some of their tests use it as a reference; others test it, `orc/lpbf.py` or `orc/step3.py`'s file writing rather than the modules above. Skip those at first. |

**Running them.** EIFN's command line is
`python -m benchmarks.partial_kgfn.orc.reuse_eifn --arm new|reuse|choice --seed S --out OUT`, with
the settings in `eifn_lpbf.SETTINGS`.

pKGFN runs through `orc/step3.py`, which hands it to `run_pkgfn_lpbf` through
[`orc/lpbf.py`'s `install_lpbf`](orc/lpbf.py#L144-L175) (its last lines). The stored runs used:

```
python -m benchmarks.partial_kgfn.orc.step3 run --out OUT --problem lpbf --n-init 16 --no-wilson \
    --grid 128 --inner-local 128 --sab-sigma 0.025 --n-cand 16 --window-draws 16 \
    --family pkgfn --method pending --q 1 --seed S --chunk 2 --max-seconds 172800
    # option (d): --nodes point --chunk 8 --max-seconds 32400
```

The long runs' time caps, 48 h for (a) and 9 h for (d), stopped one (d) run short of the budget;
without `--max-seconds`, `step3.py`'s 3.5 h default stops most runs short of it.

`OUT` must hold `init/seed{S}.json` and `optimum.json`, copied from `orc/results_followup/c_lpbf/`.
Everything else is `step3.py`'s default: 8 fantasies, a budget of 16 + 24 full evaluations' cost
(`--evals 24`), NUTS with 128 warmup steps and 64 samples thinned by 8, and 3 starts for the
recommendation. On this path `--method` and `--q` only name the result file, and `--no-wilson`
does nothing (Wilson's check is for batch EIFN). `pkgfn_lpbf.SETTINGS` holds the same settings,
without the time cap, for calling `run_pkgfn_lpbf` directly.

## The key lines

**SAAS network, option (a)** ([`saas_network.py`](saas_network.py))
- [`fit_node`](saas_network.py#L48-L64): a node's GP is a batch of 8 GPs, one per NUTS draw (64 samples, thinned by 8).
- [`sample_nodes`](saas_network.py#L141-L161) is the heart of option (a):
  - it goes node by node, parents first;
  - a node's input is its own inputs plus its parents' samples, which carry the configuration dimension `C` (L149-L154);
  - [L157](saas_network.py#L157) evaluates draw c of the node on configuration c's inputs;
  - [L160](saas_network.py#L160) turns fixed standard normals into samples (mean plus Cholesky factor times normals), so the samples are smooth in the inputs.
- [`NetworkLogEI.forward`](saas_network.py#L213-L221) is BoTorch's qLogEI applied to the network's samples:
  - fixed Sobol normals (L216), objective samples (L217);
  - the smoothed log improvement (L218), and a smoothed maximum over the q points (L219);
  - the mean over samples and configurations, taken in log space (L220-L221).
- [`incumbent`](saas_network.py#L256-L259) and [`refine_recommendation`](saas_network.py#L262-L281) score points with [`plugin_objective`](saas_network.py#L243-L248): the objective of the plug-in node means ([`plugin_means`](saas_network.py#L229-L240)), averaged over the configurations.

**EIFN, new and reused powder** ([`eifn_lpbf.py`](eifn_lpbf.py))
- There are two networks. [`full_network`](eifn_lpbf.py#L84-L86) has all 13 inputs. [`powder_network`](eifn_lpbf.py#L89-L91) has only the six nodes downstream of the powder, with its measured D50 and apparent density as inputs. Its wiring is at [L79-L81](eifn_lpbf.py#L79-L81).
- [`search_new`](eifn_lpbf.py#L124-L136) runs BoTorch's `optimize_acqf` over all 13 inputs, with raw samples around the best points.
- [`search_reuse`](eifn_lpbf.py#L139-L189) searches over the powders already made:
  - raw process points for every powder, scored by the log EI (L149-L162);
  - one L-BFGS-B start per powder (its best raw point), plus the 4 best of the other raw points (L164-L170);
  - BoTorch's `FixedFeatureAcquisitionFunction`, which holds each start's powder fixed while the process inputs move (L172-L176).
- [`next_evaluation`](eifn_lpbf.py#L240-L260) runs the searches the arm can afford. Their incumbent ([L245](eifn_lpbf.py#L245)) is the largest plug-in objective at the observed points: in `reuse` and `choice`, with each point's measured D50 and apparent density ([`measured_incumbent`](eifn_lpbf.py#L94-L103)), as `search_reuse` scores a powder; in `new`, with the full network's means ([`incumbent`](saas_network.py#L256-L259)). When both searches can be afforded, `choice` takes the larger log EI minus log cost ([L255-L257](eifn_lpbf.py#L255-L257)); otherwise it takes the one it can afford (L258-L259).
- [`run`](eifn_lpbf.py#L263-L354) is the loop:
  - a reuse keeps the powder's readings from when it was made ([L296-L298](eifn_lpbf.py#L296-L298)), and only the downstream nodes get new rows (L301-L310);
  - the nodes that got a row are refitted ([L326-L328](eifn_lpbf.py#L326-L328)), and [`regrets`](eifn_lpbf.py#L197-L215) refines the recommendation from the grid, the observed points and the last refined recommendation (L331-L333).

  On a first reading, skip the resume branches (L285-L288, L319-L324).

**pKGFN** ([`pkgfn_lpbf.py`](pkgfn_lpbf.py))
- The groups, their nodes and new inputs are at [L63-L68](pkgfn_lpbf.py#L63-L68), and their costs come from [`group_costs`](pkgfn_lpbf.py#L87-L91). The module docstring has them as a table. [`SETTINGS`](pkgfn_lpbf.py#L71-L84) holds the stored runs' settings.
- [`Lineages`](pkgfn_lpbf.py#L99-L194) holds every partial evaluation as a record whose parent is the record that made its material. [`node_input`](pkgfn_lpbf.py#L151-L157) builds a GP input from the parent's lineage.
- [`group_candidates`](pkgfn_lpbf.py#L210-L250) gives each group's candidates: half global and half local for the groups with new inputs, and for density and mech (no new inputs) the best records of the previous group that have no child there yet. [`inner_set`](pkgfn_lpbf.py#L253-L270) is the discrete set over which the inner maximum is taken.
- The inner value: [`propagate_mean_var`](pkgfn_lpbf.py#L287-L329) gives every node's plug-in mean at the inner set, and the variance of melt-pool width and depth; its docstring works through the shapes for one group. [`expected_objective`](pkgfn_lpbf.py#L332-L351) is yield strength minus the window violation, averaged over draws of width and depth.
- [`lpbf_group_kg`](pkgfn_lpbf.py#L384-L405) is the heart of pKGFN:
  - the current value is the configuration-averaged objective, maximized over the inner set (L393-L394);
  - the group's nodes are conditioned on fantasies (L398-L401, [`mixture_fantasy_condition`](pkgfn_lpbf.py#L354-L381)); fantasy f is drawn from configuration f mod C ([L421](pkgfn_lpbf.py#L421), used at L377);
  - only the group's nodes and those downstream of them are propagated again; the others keep their current means (L395-L396, L402);
  - each fantasy's inner maximum is averaged over the fantasies (L404), and the current value is subtracted to give the knowledge gradient (L405).
- [`step_setup`](pkgfn_lpbf.py#L413-L431) draws what a step fixes from its seed: normals for the fantasies (L419-L421) and for the process window (L422-L424), the inner set (L427), and each group's candidates (L428-L430). [`pkgfn_step`](pkgfn_lpbf.py#L434-L453) then scores each group's candidates by knowledge gradient per unit cost (L443-L444) and keeps the best over every group.
- [`run_pkgfn_lpbf`](pkgfn_lpbf.py#L468-L546) is the loop, while the cost is below the budget (L516). Each pass:
  - chooses a step (L522), and ends the run if that step costs more than what is left (L524-L527);
  - evaluates the group (L528), and adds the record and the training rows (L530-L533);
  - refits the group's nodes (L537, [`fit_group`](pkgfn_lpbf.py#L456-L465)) and records the regrets (L539); the refined recommendation also starts from the last one (L499).

  Option (d) replaces each node by the median of its draws (L481-L482, L463-L464). The replay of a logged run, which hands `run_pkgfn_lpbf` its own `choose_step`, is in [`orc/pkgfn_replay.py`](orc/pkgfn_replay.py) and can be skipped.

## What you can skip

- `batch/`: the batch (q > 1) benchmark, and options (b) to (d) and moment matching for the MCMC draws. `orc/lpbf.py` adapts it to the LPBF network. Batch runs of EIFN (`step3.py --family eifn`) still go through it.
- `port/`: the port of frazier-lab/partial_kgfn to current BoTorch.
- `extras/`: probes, plots and one-off analyses.
- `orc/`: the supercomputer runs and their command lines, analyses and results. `RESULTS.md` is the log. `refactor_check/` and `refactor_check2/` check this code against the code before it, and `fix_check/` shows what the three fixes change.
- `video/`, `figures/`, `results/`.
- `utils.py` and `dag.py`: small helpers from the port. `saas_network.node_data` calls `utils.construct_obs_set`.
