# Library-built reference planners for `bofn-prelim` (issue 655)

Work in progress. Planners for the MS&T benchmark built from Ax, BoTorch and the authors'
`partial_kgfn` code, beside the hand-written ones in `../policies.py` and
`../rerun-651/policies_opt.py`. Truth, costs, starting data, seeds, the $100k budget and the
scoring are the stored benchmark's (`../bofn_alloy.py`, `../policies.py`), imported unchanged.

| File | Planner |
|---|---|
| `ax_standard_bo.py` | Standard BO through Ax's public `Client` API with Ax's defaults |
| `pkgfn_authors.py` | pKGFN from `frazier-lab/partial_kgfn` (MIT) at commit `501924b`, adapted to this network |
| `network.py` | The alloy function network as a BoTorch `Model` (one `SingleTaskGP` per node) |
| `bofn_reuse.py` | BOFN with powder reuse: `qLogExpectedImprovement` + `optimize_acqf` / `optimize_acqf_mixed` |
| `common.py` | Shared starting data, run records and the resumable cell runner |

These files were first written in run 51750159689, which died before pushing; they were
rebuilt from that run's log in run 51759607811. Results and the report will be added here as
they finish.
