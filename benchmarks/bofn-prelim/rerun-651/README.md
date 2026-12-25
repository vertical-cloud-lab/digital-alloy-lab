# `bofn-prelim` rerun with optimized acquisition functions (issue 651)

Work in progress. The stored planners (`policies.py`) score fixed candidate lists. This folder
holds planners that optimize each acquisition function over the continuous 7-D design space,
beside the old ones, with everything else unchanged: truth functions, network, GPs, costs,
starting data, seeds, the $100k budget and the scoring.

- `repro/`: seed 0 of every stored `kappa = 1` planner, re-run with BoTorch 0.19 and torch 2.16,
  reproduces the stored runs exactly (same purchases, same spend, same best-validated curve).

Results, the search-quality checks and the report will be added here as they finish.
