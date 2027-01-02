# Reading guide

This guide covers the three methods: the SAAS network model with aligned draws (option (a)),
EIFN on new or reused powder, and pKGFN. Their code is the four modules at this level, about 1,450
lines, read in the order below. Nothing in the subfolders is needed to follow them.
[`BACKGROUND.md`](BACKGROUND.md) gives the reasons behind the choices, and
[`MCMC_DIMENSION.md`](MCMC_DIMENSION.md) compares option (a) with the other ways of handling the
MCMC draws.

| # | file | lines | what it does |
|---|---|---|---|
| 1 | [`lpbf_problem.py`](lpbf_problem.py) | 292 | The test network: 13 inputs in [0, 1], 10 nodes, the noise, and the objective (yield strength minus the process-window violation). Read [`LPBFNetwork`](lpbf_problem.py#L159-L223), and [`violation` and `window_objective`](lpbf_problem.py#L112-L126). |
| 2 | [`saas_network.py`](saas_network.py) | 267 | One SAAS GP per node, fitted with NUTS. Samples of the network with aligned draws, its log expected improvement, and the recommendation. |
| 3 | [`eifn_lpbf.py`](eifn_lpbf.py) | 338 | EIFN, one evaluation at a time, in three arms: a new powder every time (`new`), one of the 16 design powders (`reuse`), or whichever is better per dollar (`choice`). |
| 4 | [`pkgfn_lpbf.py`](pkgfn_lpbf.py) | 561 | pKGFN: each step runs the one group of experiments with the largest knowledge gradient per unit cost. |
| 5 | [`test_eifn_lpbf.py`](test_eifn_lpbf.py), [`test_pkgfn_lpbf.py`](test_pkgfn_lpbf.py) | 654 | What each piece is expected to do, on small settings. |
| 6 | [`orc/reuse_eifn.py`](orc/reuse_eifn.py), [`orc/step3.py`](orc/step3.py) | | The command lines: `reuse_eifn.py --arm new\|reuse\|choice` runs EIFN, and `step3.py run --problem lpbf --family pkgfn` runs pKGFN. |

## The key lines

**SAAS network, option (a)** ([`saas_network.py`](saas_network.py))
- [`fit_node`](saas_network.py#L48-L64): a node's GP is a batch of 8 GPs, one per NUTS draw (64 samples, thinned by 8).
- [`sample_nodes`](saas_network.py#L127-L147) is the heart of option (a). It goes node by node, parents first. A node's input is its own inputs plus its parents' samples, which carry the configuration dimension `C` (L135-L140). [L143](saas_network.py#L143) evaluates draw c of the node on configuration c's inputs. [L146](saas_network.py#L146) turns fixed standard normals into samples (mean plus Cholesky factor times normals), so the samples are smooth in the inputs.
- [`NetworkLogEI.forward`](saas_network.py#L199-L207): fixed Sobol normals (L202), objective samples (L203), smoothed log improvement (L204), smoothed maximum over the q points (L205), then the mean over samples and configurations, taken in log space (L206-L207). It is BoTorch's qLogEI applied to the network's samples.
- [`incumbent`](saas_network.py#L242-L245) and [`refine_recommendation`](saas_network.py#L248-L267) score points by the objective of the plug-in node means ([`plugin_means`](saas_network.py#L215-L226)), averaged over the configurations.

**EIFN, new and reused powder** ([`eifn_lpbf.py`](eifn_lpbf.py))
- There are two networks. [`full_network`](eifn_lpbf.py#L80-L82) has all 13 inputs. [`powder_network`](eifn_lpbf.py#L85-L87) has only the six nodes downstream of the powder, with its measured D50 and apparent density as inputs. Its wiring is at [L75-L77](eifn_lpbf.py#L75-L77).
- [`search_new`](eifn_lpbf.py#L108-L120) runs BoTorch's `optimize_acqf` over all 13 inputs, with raw samples around the best points.
- [`search_reuse`](eifn_lpbf.py#L123-L173) searches over the powders already made:
  - raw process points for every powder (L133-L146);
  - one L-BFGS-B start per powder, plus the 4 best raw points overall (L148-L154);
  - BoTorch's `FixedFeatureAcquisitionFunction`, which holds each start's powder fixed while the process inputs move (L156-L160).
- [`next_evaluation`](eifn_lpbf.py#L222-L242) runs the searches the arm can afford. `choice` takes the larger log EI minus log cost ([L237-L241](eifn_lpbf.py#L237-L241)).
- [`run`](eifn_lpbf.py#L245-L338) is the loop:
  - a reuse keeps the powder's readings from when it was made ([L278-L280](eifn_lpbf.py#L278-L280)), and only the downstream nodes get new rows (L284-L292);
  - the nodes that got a row are refitted ([L311-L313](eifn_lpbf.py#L311-L313)).

  On a first reading, skip the resume branches (L267-L270, L301-L309).

**pKGFN** ([`pkgfn_lpbf.py`](pkgfn_lpbf.py))
- The groups, their nodes, new inputs and costs are at [L63-L68](pkgfn_lpbf.py#L63-L68) and [`group_costs`](pkgfn_lpbf.py#L71-L75). The module docstring has them as a table.
- [`Lineages`](pkgfn_lpbf.py#L83-L180) holds every partial evaluation as a record whose parent is the record that made its material. [`node_input`](pkgfn_lpbf.py#L139-L145) builds a GP input from the parent's lineage.
- [`group_candidates`](pkgfn_lpbf.py#L196-L235) gives each group's candidates, half global and half local. [`inner_set`](pkgfn_lpbf.py#L238-L255) is the discrete set over which the inner maximum is taken.
- [`lpbf_group_kg`](pkgfn_lpbf.py#L349-L377) is the heart of pKGFN:
  - the current value is the configuration-averaged objective, maximized over the inner set (L359-L360);
  - the group's nodes are conditioned on fantasies (L366-L369, [`mixture_fantasy_condition`](pkgfn_lpbf.py#L323-L346)); fantasy f is drawn from configuration f mod C (L337);
  - only the nodes downstream of the group are propagated again (L361-L362, L370);
  - the fantasy-averaged inner maximum (L375), minus the current value, is the knowledge gradient (L377).
- [`pkgfn_step`](pkgfn_lpbf.py#L385-L424):
  - fixed normals for the fantasies (L394-L396) and for the process window (L398);
  - the inner set (L401) and each group's candidates (L407);
  - the knowledge gradient per unit cost (L414-L415), and the best over every group.
- [`run_pkgfn_lpbf`](pkgfn_lpbf.py#L470-L561) is the loop: step (L524), evaluate the group (L529), add the record and the training rows (L531-L534), refit the group's nodes (L538, [`fit_group`](pkgfn_lpbf.py#L458-L467)), and record the regrets (L540). Option (d) replaces each node by the median of its draws (L479-L480, L465-L466). The replay of a logged run ([`read_replay_log`](pkgfn_lpbf.py#L431-L443), [`replay_check`](pkgfn_lpbf.py#L446-L455), the `rp` branches) can be skipped.

## What you can skip

- `batch/`: the batch (q > 1) benchmark, and options (b) to (d) and moment matching for the MCMC draws. `orc/lpbf.py` adapts it to the LPBF network. Batch runs of EIFN (`step3.py --family eifn`) still go through it.
- `port/`: the port of frazier-lab/partial_kgfn to current BoTorch.
- `extras/`: probes, plots and one-off analyses.
- `orc/`: the supercomputer runs, apart from the two command lines above. It holds their analyses and results (`RESULTS.md` is the log).
- `video/`, `figures/`, `results/`.
- `utils.py` and `dag.py`: small helpers from the port. `saas_network.node_data` calls `utils.construct_obs_set`.
