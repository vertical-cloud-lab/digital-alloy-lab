# Old code against new: PR 468's refactor check (2027-01-02)

PR 468 rewrote the function network code for review. It added `saas_network.py` and `eifn_lpbf.py`,
rewrote `pkgfn_lpbf.py`, and moved the extras into `batch/`, `port/` and `extras/`. This folder checks
that the rewrite gives the same numbers as the code before it, commit
[`f1db2f28`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/f1db2f287043/benchmarks/partial_kgfn).

Old and new ran side by side on ORC, on the same node type and the same thread count: `zen3` (AMD EPYC
7763), 1 thread unless noted, with the Python environment of the stored runs (its `pip freeze` has the
same sha256). Each job ran one command, with one version's snapshot on `PYTHONPATH`
([`refactor_check.sbatch`](refactor_check.sbatch)). The old code is `f1db2f28`. The new code is:

- for EIFN, `12a38f01` (the first rewrite) and `814eb801` (the final one, with the search and the choice
  split out of the loop into `next_evaluation`);
- for pKGFN and the saved states, `78eb65d2`.

Later commits, up to `8278b836`, changed only docstrings, comments and import paths, and removed two
unused names (`lpbf_problem.GROUPS` and `LPBFNetwork.group_costs`). [`same_code.py`](same_code.py)
checks this: the four modules at `8278b836` have the same syntax trees as the commits that ran. After
it, PR 468 shortened `pkgfn_lpbf.py` without changing a number ([`../refactor_check2/`](../refactor_check2/)),
then made three small fixes to EIFN and pKGFN, which do change them.

**What was compared.** Every number both versions write, apart from timings:

- **Replayed campaigns.**
  - EIFN over the full budget, in all three arms, for seeds 0, 21 and 47 ([`submit_eifn.sh`](submit_eifn.sh), [`submit_final.sh`](submit_final.sh)). The old code runs the new-powder arm through `step3.py --family eifn`, as the stored runs did.
  - pKGFN's first 12 steps, options (a) and (d), for the same seeds ([`submit_pk.sh`](submit_pk.sh)). Also option (a) at 2 threads, the stored runs' count, for 6 steps ([`submit_pk_t2.sh`](submit_pk_t2.sh)).
  - Compared with [`compare_runs.py`](compare_runs.py): every history entry, and the steps or records.
- **Saved states** ([`saved_state.py`](saved_state.py), [`submit_ss.sh`](submit_ss.sh), [`submit_ss2.sh`](submit_ss2.sh), [`submit_ss3.sh`](submit_ss3.sh), compared with [`compare_states.py`](compare_states.py)). At an early, a middle and a late step of a stored run, each version rebuilds the state from the stored evaluations and refits the nodes as the run did. It then writes:
  - the NUTS draws of every node;
  - node and objective samples at 8 fixed points, from fixed normals;
  - the log expected improvement at 64 fixed candidates;
  - the incumbent and the recommended and refined points;
  - the next evaluation (EIFN), or the inner set, its plug-in means and variances, and the next 1 to 3 steps with their refits (pKGFN).

  The states are EIFN's new-powder arm at steps 0, 12 and 23 of seed 21, the reuse arm at 0, 16 and 32 of seed 21, the choice arm at 0, 16 and 31 of seed 0, pKGFN (a) at 44, 171 and 286 of seed 0, and pKGFN (d) at 30, 146 and 267 of seed 21.

[`summarize.py`](summarize.py) makes this table from `out/`. "As stored" says whether the new code also
repeats the stored run, over the same steps.

| check | values compared | different | largest difference | as stored |
|---|---|---|---|---|
| EIFN `new`, full budget, seeds 0, 21, 47 (new code 12a38f01) | 2,727 | 0 | 0 | yes |
| EIFN `reuse`, full budget, seeds 0, 21, 47 (new code 12a38f01) | 96,852 | 0 | 0 | yes |
| EIFN `choice`, full budget, seeds 0, 21, 47 (new code 12a38f01) | 98,357 | 0 | 0 | yes |
| EIFN `new`, full budget, seeds 0, 21, 47 (new code 814eb801) | 2,727 | 0 | 0 | yes |
| EIFN `reuse`, full budget, seeds 0, 21, 47 (new code 814eb801) | 96,852 | 0 | 0 | yes |
| EIFN `choice`, full budget, seeds 0, 21, 47 (new code 814eb801) | 98,357 | 0 | 0 | yes |
| pKGFN (a), first 12 steps, seeds 0, 21, 47, 1 thread | 7,773 | 0 | 0 |  |
| pKGFN (d), first 12 steps, seeds 0, 21, 47, 1 thread | 7,833 | 0 | 0 | yes |
| pKGFN (a), first 6 steps, seeds 0 and 21, 2 threads | 4,331 | 0 | 0 | yes |
| saved state: EIFN `choice`, seed 0, step 0 | 74,492 | 0 | 0 | yes |
| saved state: EIFN `choice`, seed 0, step 16 | 74,498 | 0 | 0 | yes |
| saved state: EIFN `choice`, seed 0, step 31 | 74,498 | 0 | 0 | yes |
| saved state: EIFN `new`, seed 21, step 0 | 45,704 | 0 | 0 | yes |
| saved state: EIFN `new`, seed 21, step 12 | 45,704 | 0 | 0 | yes |
| saved state: EIFN `new`, seed 21, step 23 | 45,704 | 0 | 0 | yes |
| saved state: pKGFN (a), seed 0, step 44 | 29,033 | 0 | 0 | no |
| saved state: pKGFN (a), seed 0, step 171 | 28,773 | 0 | 0 | no |
| saved state: pKGFN (a), seed 0, step 286 | 28,645 | 0 | 0 | no |
| saved state: pKGFN (a), seed 0, step 44, 2 threads | 29,000 | 0 | 0 | yes |
| saved state: pKGFN (a), seed 0, step 171, 2 threads | 28,773 | 0 | 0 | yes |
| saved state: pKGFN (a), seed 0, step 286, 2 threads | 28,745 | 0 | 0 | yes |
| saved state: pKGFN (d), seed 21, step 30 | 6,700 | 0 | 0 | yes |
| saved state: pKGFN (d), seed 21, step 146 | 6,628 | 0 | 0 | yes |
| saved state: pKGFN (d), seed 21, step 267 | 6,583 | 0 | 0 | yes |
| saved state: EIFN `reuse`, seed 21, step 0 | 74,478 | 0 | 0 | yes |
| saved state: EIFN `reuse`, seed 21, step 16 | 74,478 | 0 | 0 | yes |
| saved state: EIFN `reuse`, seed 21, step 32 | 74,478 | 0 | 0 | yes |

- **pKGFN (a) and the stored runs.** The stored (a) runs used 2 threads, and NUTS gives different draws
  at a different thread count. So the 1-thread rows can't repeat them. At 2 threads they do: the first 6
  steps of seed 0 repeat its stored run exactly, and the three saved states, rerun at 2 threads
  (`ss3/`, jobs 17025647-52, `saved_state.py --threads 2`), repeat its next steps. Seed 21's stored run
  was resumed with `--replay-log` after it died at ORC's file quota; all its values match apart from the
  replay-only `by_group` fields. `--threads` was added to `saved_state.py` for that rerun; the earlier
  jobs ran it without the option, at 1 thread.
- **The EIFN new-powder states were run twice.** The first harness evaluated the stored design as one
  batch. `LPBFNetwork.evaluate` on a batch can differ in the last bit from the same rows one at a time
  (2 of 40 rows, about 1e-16), and the runs evaluate one row at a time. At step 23 the state then missed
  the stored next step, though old and new still agreed. `saved_state.py` now evaluates row by row, and
  the rerun (`ss2/`, jobs 17023665-70) repeats the stored next step at all three steps. The table shows
  the rerun; the first run is in `ss/`.
- **Batch selection (q = 2)**, on the runner rather than ORC, 1 thread, one batch and its refits
  (`out/runner_batch/`): `step3.py run --family eifn --method pending --q 2 --seed 0 --evals 2
  --restarts 2 --raw 32`, with `--problem lpbf --n-init 16` on the stored initial design, and on the
  batch benchmark's own problem after `step3.py init --seeds 0`. Old and new are identical: 110 values
  on the LPBF network, and 76 on the batch problem (with Wilson's check) apart from one timing, plus its
  152-value initial fit.

**Files.** [`fetch.py`](fetch.py) brought everything back over the open connection, checked each
sha256 against ORC's, and scrubbed the logs. [`MANIFEST.csv`](MANIFEST.csv) lists every file with its
size and sha256 on ORC and its committed copy. [`PROVENANCE.json`](PROVENANCE.json) lists every job: code
commit, command, node CPU, start, end, exit code, wall time and peak memory. `out/jobs.txt` is the
submission log. The first old-code batch (17022720-28) failed at import because the snapshot lacked
`benchmarks/bofn_expanded_demo.py`. The file was added and the batch resubmitted as 17023063-71.
