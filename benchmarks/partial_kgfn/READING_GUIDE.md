# Reading guide

This guide covers the three methods: the SAAS network model with aligned draws (option (a)),
EIFN on new or reused powder, and pKGFN. Their code is the four modules at this level, about 1,430
lines, read in the order below.

Only one thing in the subfolders is needed: the initial design's NUTS draws, which every run
starts from. They are in `orc/results_followup/c_lpbf/`, with `optimum.json`, the best value of the
noiseless objective. The draws were fitted once for issue 343's benchmark. The "c" stands for
that benchmark's item C; it has nothing to do with `C`, the number of configurations.

[`BACKGROUND.md`](BACKGROUND.md) gives the reasons behind the choices.
[`MCMC_DIMENSION.md`](MCMC_DIMENSION.md) compares option (a) with the other ways of handling the
MCMC draws.

| # | file | lines | what it does |
|---|---|---|---|
| 1 | [`lpbf_problem.py`](lpbf_problem.py) | 288 | The test network: 13 inputs in [0, 1], 10 nodes, the noise, and the objective (yield strength minus the process-window violation). The node functions are those of `benchmarks/bofn_expanded_demo.py`, and the graph is a `dag.DAG`. Read [`LPBFNetwork`](lpbf_problem.py#L156-L219), and [`violation` and `window_objective`](lpbf_problem.py#L109-L123). |
| 2 | [`saas_network.py`](saas_network.py) | 268 | One SAAS GP per node, fitted with NUTS. Samples of the network with aligned draws, their log expected improvement, and the recommendation. |
| 3 | [`eifn_lpbf.py`](eifn_lpbf.py) | 338 | EIFN, one evaluation at a time, in three arms: a new powder every time (`new`), one of the 16 design powders (`reuse`), or whichever is better per dollar (`choice`). |
| 4 | [`pkgfn_lpbf.py`](pkgfn_lpbf.py) | 536 | pKGFN: each step runs the one group of experiments with the largest knowledge gradient per unit cost. |
| 5 | [`test_eifn_lpbf.py`](test_eifn_lpbf.py), [`test_pkgfn_lpbf.py`](test_pkgfn_lpbf.py), [`test_lpbf_problem.py`](test_lpbf_problem.py) | 648 | What each piece is expected to do, on small settings. The last two also import the batch code in `batch/`. Some of their tests use it as a reference; others test it, `orc/lpbf.py` or `orc/step3.py`'s file writing rather than the modules above. Skip those at first. |

**Running them.** EIFN's command line is
`python -m benchmarks.partial_kgfn.orc.reuse_eifn --arm new|reuse|choice --seed S --out OUT`, with
the settings in `eifn_lpbf.SETTINGS`.

pKGFN runs through `orc/step3.py`, which hands it to `run_pkgfn_lpbf` through
[`orc/lpbf.py`'s `install_lpbf`](orc/lpbf.py#L140-L169) (its last lines). The stored runs used:

```
python -m benchmarks.partial_kgfn.orc.step3 run --out OUT --problem lpbf --n-init 16 --no-wilson \
    --grid 128 --inner-local 128 --sab-sigma 0.025 --n-cand 16 --window-draws 16 \
    --family pkgfn --method pending --q 1 --seed S --chunk 2     # option (d): --nodes point --chunk 8
```

`OUT` must hold `init/seed{S}.json` and `optimum.json`, copied from `orc/results_followup/c_lpbf/`.
Everything else is `step3.py`'s default: 8 fantasies, a budget of 16 + 24 full evaluations' cost
(`--evals 24`), NUTS with 128 warmup steps and 64 samples thinned by 8, and 3 starts for the
recommendation. On this path `--method` and `--q` only name the result file, and `--no-wilson`
does nothing (Wilson's check is for batch EIFN). `pkgfn_lpbf.SETTINGS` holds the same settings,
for calling `run_pkgfn_lpbf` directly.

## The key lines

**SAAS network, option (a)** ([`saas_network.py`](saas_network.py))
- [`fit_node`](saas_network.py#L48-L64): a node's GP is a batch of 8 GPs, one per NUTS draw (64 samples, thinned by 8).
- [`sample_nodes`](saas_network.py#L128-L148) is the heart of option (a):
  - it goes node by node, parents first;
  - a node's input is its own inputs plus its parents' samples, which carry the configuration dimension `C` (L136-L141);
  - [L144](saas_network.py#L144) evaluates draw c of the node on configuration c's inputs;
  - [L147](saas_network.py#L147) turns fixed standard normals into samples (mean plus Cholesky factor times normals), so the samples are smooth in the inputs.
- [`NetworkLogEI.forward`](saas_network.py#L200-L208) is BoTorch's qLogEI applied to the network's samples:
  - fixed Sobol normals (L203), objective samples (L204);
  - the smoothed log improvement (L205), and a smoothed maximum over the q points (L206);
  - the mean over samples and configurations, taken in log space (L207-L208).
- [`incumbent`](saas_network.py#L243-L246) and [`refine_recommendation`](saas_network.py#L249-L268) score points with [`plugin_objective`](saas_network.py#L230-L235): the objective of the plug-in node means ([`plugin_means`](saas_network.py#L216-L227)), averaged over the configurations.

**EIFN, new and reused powder** ([`eifn_lpbf.py`](eifn_lpbf.py))
- There are two networks. [`full_network`](eifn_lpbf.py#L80-L82) has all 13 inputs. [`powder_network`](eifn_lpbf.py#L85-L87) has only the six nodes downstream of the powder, with its measured D50 and apparent density as inputs. Its wiring is at [L75-L77](eifn_lpbf.py#L75-L77).
- [`search_new`](eifn_lpbf.py#L108-L120) runs BoTorch's `optimize_acqf` over all 13 inputs, with raw samples around the best points.
- [`search_reuse`](eifn_lpbf.py#L123-L173) searches over the powders already made:
  - raw process points for every powder, scored by the log EI (L133-L146);
  - one L-BFGS-B start per powder (its best raw point), plus the 4 best of the other raw points (L148-L154);
  - BoTorch's `FixedFeatureAcquisitionFunction`, which holds each start's powder fixed while the process inputs move (L156-L160).
- [`next_evaluation`](eifn_lpbf.py#L222-L242) runs the searches the arm can afford. When both can be afforded, `choice` takes the larger log EI minus log cost ([L237-L239](eifn_lpbf.py#L237-L239)); otherwise it takes the one it can afford (L240-L241).
- [`run`](eifn_lpbf.py#L245-L338) is the loop:
  - a reuse keeps the powder's readings from when it was made ([L278-L280](eifn_lpbf.py#L278-L280)), and only the downstream nodes get new rows (L284-L292);
  - the nodes that got a row are refitted ([L311-L313](eifn_lpbf.py#L311-L313)).

  On a first reading, skip the resume branches (L267-L270, L301-L309).

**pKGFN** ([`pkgfn_lpbf.py`](pkgfn_lpbf.py))
- The groups, their nodes and new inputs are at [L63-L68](pkgfn_lpbf.py#L63-L68), and their costs come from [`group_costs`](pkgfn_lpbf.py#L87-L91). The module docstring has them as a table. [`SETTINGS`](pkgfn_lpbf.py#L71-L84) holds the stored runs' settings.
- [`Lineages`](pkgfn_lpbf.py#L99-L194) holds every partial evaluation as a record whose parent is the record that made its material. [`node_input`](pkgfn_lpbf.py#L151-L157) builds a GP input from the parent's lineage.
- [`group_candidates`](pkgfn_lpbf.py#L210-L249) gives each group's candidates: half global and half local for the groups with new inputs, and for density and mech (no new inputs) the best records of the previous group that have no child there yet. [`inner_set`](pkgfn_lpbf.py#L252-L269) is the discrete set over which the inner maximum is taken.
- The inner value: [`propagate_mean_var`](pkgfn_lpbf.py#L286-L328) gives every node's plug-in mean at the inner set, and the variance of melt-pool width and depth; its docstring works through the shapes for one group. [`expected_objective`](pkgfn_lpbf.py#L331-L348) is yield strength minus the window violation, averaged over draws of width and depth.
- [`lpbf_group_kg`](pkgfn_lpbf.py#L379-L400) is the heart of pKGFN:
  - the current value is the configuration-averaged objective, maximized over the inner set (L388-L389);
  - the group's nodes are conditioned on fantasies (L393-L396, [`mixture_fantasy_condition`](pkgfn_lpbf.py#L351-L376)); fantasy f is drawn from configuration f mod C ([L416](pkgfn_lpbf.py#L416), used at L372);
  - only the nodes downstream of the group are propagated again; the others keep their current means (L390-L391, L397);
  - each fantasy's inner maximum is averaged over the fantasies (L399), and the current value is subtracted to give the knowledge gradient (L400).
- [`step_setup`](pkgfn_lpbf.py#L408-L426) draws what a step fixes from its seed: normals for the fantasies (L414-L416) and for the process window (L417-L419), the inner set (L422), and each group's candidates (L423-L425). [`pkgfn_step`](pkgfn_lpbf.py#L429-L448) then scores each group's candidates by knowledge gradient per unit cost (L438-L439) and keeps the best over every group.
- [`run_pkgfn_lpbf`](pkgfn_lpbf.py#L463-L536) is the loop. Each step runs while the cost is below the budget (L510). It then:
  - takes a step (L516) and evaluates the group (L518);
  - adds the record and the training rows (L520-L523);
  - refits the group's nodes (L527, [`fit_group`](pkgfn_lpbf.py#L451-L460)) and records the regrets (L529).

  Option (d) replaces each node by the median of its draws (L475-L476, L458-L459). The replay of a logged run, which hands `run_pkgfn_lpbf` its own `choose_step`, is in [`orc/pkgfn_replay.py`](orc/pkgfn_replay.py) and can be skipped.

## What you can skip

- `batch/`: the batch (q > 1) benchmark, and options (b) to (d) and moment matching for the MCMC draws. `orc/lpbf.py` adapts it to the LPBF network. Batch runs of EIFN (`step3.py --family eifn`) still go through it.
- `port/`: the port of frazier-lab/partial_kgfn to current BoTorch.
- `extras/`: probes, plots and one-off analyses.
- `orc/`: the supercomputer runs and their command lines, analyses and results. `RESULTS.md` is the log, and `refactor_check/` and `refactor_check2/` check this code against the code before it.
- `video/`, `figures/`, `results/`.
- `utils.py` and `dag.py`: small helpers from the port. `saas_network.node_data` calls `utils.construct_obs_set`.
