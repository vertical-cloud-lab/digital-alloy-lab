# Xavier's function network code (copy of 2027-01-02)

Written by **Xavier Zaitzeff**. It is Xavier's working copy of the p-KGFN and EIFN code, based on
[`frazier-lab/partial_kgfn`](https://github.com/frazier-lab/partial_kgfn) (MIT license, copied here as
[`LICENSE_partial_kgfn_upstream`](LICENSE_partial_kgfn_upstream)). It is kept here, unreviewed and
unchanged, so that anyone can read it next to the lab's own port in [`../partial_kgfn/`](../partial_kgfn/).

- **Source:** Xavier's `BOFN` project folder in the lab's group directory on BYU's supercomputer (ORC), the only copy
  found (issue 464's search of 2027-01-02). It is not a git checkout, so it has no commit.
- **Copied:** 2027-01-02 at 03:07 UTC, read-only. The files matched the search's list of 02:50 UTC, and
  every copied file's sha256 matched the original's (table below).
- **Upstream:** `frazier-lab/partial_kgfn` at `501924b` (`main`). `vertical-cloud-lab/partial_kgfn` (`main` and
  `testing`) has the same package files.
- **Environment it ran in** (the group's conda environment that its Slurm logs point to): Python 3.13.15,
  BoTorch 0.8.4, GPyTorch 1.15.2, linear_operator 0.6.1, PyTorch 2.11.0, Pyro 1.9.1, NumPy 2.5.0, SciPy 1.18.0.
  BoTorch 0.8.4 was released for GPyTorch 1.10 and linear_operator 0.4.0. The lab's port runs BoTorch 0.17.2.

## What was changed for publication

Only the placeholders below. Everything else is byte for byte as Xavier wrote it: no reformatting and no
fixes.

| Placeholder | Stands for | Where |
|---|---|---|
| `XAVIER_EMAIL` | Xavier's e-mail address in Slurm's `--mail-user` | line 8 of `EIFN_test.sh`, `debug_pKGFN.sh`, `flaime_test.sh`, `pKGFN_test.sh` |
| `LAB_GROUP` | the lab's group name in Python import paths (`groups.LAB_GROUP.BOFN...`) | `test_multi_1.py` and `test_multi_2.py` lines 1-2, `run_NEHVI_trial.py` line 51 |

**Licenses.** The package is MIT-licensed upstream code plus Xavier's changes. `utils/multi_qEHVI.py` is
mostly BoTorch's `qExpectedHypervolumeImprovement`, and parts of `acquisition/partial_kgfn.py` also come from
BoTorch (MIT, Meta Platforms): its license is in [`LICENSE_botorch`](LICENSE_botorch). The docstring of
`test_functions/flaime_surrogate.py` cites this repo's
[issue 265](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/265) ("Synthetic Test for EIFN"),
where that test problem was first written.

Nothing was withheld as licensed or vendor data. `tc_test.py` calls the Thermo-Calc Python API but holds no
Thermo-Calc data, and `flaime_surrogate.py` is built from literature test functions.

## Left out

- **Caches:** the `__pycache__` folders.
- **Logs:** 26 Slurm logs (`slurm-*.out`, 2026-12-31 to 2027-01-01) and `first_run_withupdated_pkgfn.out`.
- **Results:** `results/MultiTest2_1_45/EIFN/` (4 `.pt` files; `viz_correcter.ipynb` loads one of them) and
  `flaime_results/` (one empty subfolder).
- **Figures:** 10 PNGs (`qEHI_pareto_front.png`, `testing_pKGFN_pareto_1.png` to `_9.png`).

## Not checked

- None of this code was run or reviewed for correctness here. The repo's `conftest.py` and `ruff.toml` keep
  pytest and ruff out of this folder; its `test_*.py` files are drivers that start runs, not tests.
- **Two possible bugs, unconfirmed** (found by reading the code, not by running it):
  - In `partial_kgfn/models/saasbo_multi_gp_network.py` (lines 459 and 496),
    output `j` of a node takes base samples `col:col+j` instead of its own column `col+j:col+j+1`. The first
    output would get an empty slice and the second would reuse the first's column (issue 464's search). The job
    running on 2027-01-01 used the previous save of this file.
  - `partial_kgfn/run_flaime_trial.py` line 361 adds to `gen_x_fantasies_count`, which that function never sets
    (`run_one_trial.py` sets it at line 394), so a run would stop at the end of its first loop.

## Files

"Against upstream" compares each file in `partial_kgfn/` with `frazier-lab/partial_kgfn` at `501924b`: 26 the
same, 8 changed, 9 new. The 14 files next to the package are Xavier's drivers, Slurm scripts and notebook. The
sha256 is of the original; the 7 files with a placeholder differ from it only there.

| File | Bytes | Modified (UTC) | Original sha256 | Against upstream | Placeholder |
|---|---:|---|---|---|---|
| `EIFN_test.sh` | 595 | 2026-12-09 17:07 | `db7edb16773dab2d9994cd4191540ea42a3bf90f02dc641e664ca6f467c05b9e` | new (next to the package) | XAVIER_EMAIL (line 8) |
| `debug_pKGFN.sh` | 576 | 2026-12-08 20:11 | `13ae98b9474beadb2f278ce0a76a157ffedd89d4c4140eca4669306797a3674a` | new (next to the package) | XAVIER_EMAIL (line 8) |
| `flaime_test.sh` | 583 | 2026-12-07 18:06 | `10df02ed889d0386a2645059dbed2b7b8733a597dae1904b4bf304acddd4c023` | new (next to the package) | XAVIER_EMAIL (line 8) |
| `pKGFN_test.sh` | 590 | 2026-11-01 00:46 | `ff108a026a508b6e820ba3bb3771cf080c718255557612f98a4a7db7f65d84bc` | new (next to the package) | XAVIER_EMAIL (line 8) |
| `partial_kgfn/__init__.py` | 149 | 2026-10-28 22:43 | `6007098335565d3b17ee476c1dbfccedb59c89c5cb08901165bdaefc0ff7cef0` | same |  |
| `partial_kgfn/acquisition/FN_realization.py` | 3,277 | 2026-10-28 22:43 | `06e7bd3e9568d67e4c0b9a6c87d467bbe950570a24fad4607ec8de3e1bc27d68` | changed |  |
| `partial_kgfn/acquisition/__init__.py` | 149 | 2026-10-28 22:43 | `6007098335565d3b17ee476c1dbfccedb59c89c5cb08901165bdaefc0ff7cef0` | same |  |
| `partial_kgfn/acquisition/full_kgfn.py` | 6,812 | 2026-10-30 15:26 | `0192c2aab8f92ee68591a2d30ad2eaeb6a0463f40fab37b4e75365c22d535e69` | same |  |
| `partial_kgfn/acquisition/partial_kgfn.py` | 23,555 | 2026-10-28 22:43 | `50d91b753581b62d197dab4c7fb7d12037a977beb24af31416eb8ba5de086be3` | changed |  |
| `partial_kgfn/acquisition/tsfn.py` | 4,079 | 2026-10-28 22:43 | `28aa18ee725b266a7f0aa5f0ecde97d86105a0534380a8eae6d036a3564546f4` | changed |  |
| `partial_kgfn/experiments/GPs1_runner.py` | 1,882 | 2026-10-30 15:27 | `6f7b83422c45a5b4948d01630f91249fb21dfb015c8baee809cbed129c483de6` | same |  |
| `partial_kgfn/experiments/GPs2_runner.py` | 1,846 | 2026-10-30 15:27 | `0d8f3dde43c24f44961fee2c7c905358fbd4c9c07af48fff489256948e9faad4` | same |  |
| `partial_kgfn/experiments/__init__.py` | 149 | 2026-10-28 22:43 | `6007098335565d3b17ee476c1dbfccedb59c89c5cb08901165bdaefc0ff7cef0` | same |  |
| `partial_kgfn/experiments/ackleyS_runner.py` | 2,054 | 2026-10-30 15:27 | `c4c2b7e350d13d56aa650f2848c7adb3e62a7fa62d10336f950213486fae5555` | same |  |
| `partial_kgfn/experiments/ackmat_runner.py` | 2,118 | 2026-10-30 15:27 | `25a23e32f2dbb2ac7f95340a7ae116e8bc1a13d7b7405193f4e46f1cdead3c6d` | same |  |
| `partial_kgfn/experiments/freesolv3_runner.py` | 2,437 | 2026-10-30 15:27 | `1ed15f1cd647f4da14f56fbf0f7dd43798fe8ad8f0e373f027fbe684915d8a08` | same |  |
| `partial_kgfn/experiments/manufacturing_runner.py` | 2,259 | 2026-10-30 15:27 | `295ddc6ce89145532ede40ddf530ed93ae0dc4a7bc356ed9b257b59c8f1a3ae8` | same |  |
| `partial_kgfn/experiments/pharmaceutical_runner.py` | 2,032 | 2026-10-30 15:28 | `a5ce720e8d450be78b9f3a231211a0595d6d43ea6fc53b7083b3d82b8c7e854a` | same |  |
| `partial_kgfn/models/__init__.py` | 149 | 2026-10-28 22:43 | `6007098335565d3b17ee476c1dbfccedb59c89c5cb08901165bdaefc0ff7cef0` | same |  |
| `partial_kgfn/models/dag.py` | 722 | 2026-10-28 22:43 | `a38349202d09d07231db7340e1f9c15504ad74d974c06b0031ba7a0f92c2bf4c` | same |  |
| `partial_kgfn/models/decoupled_gp_network.py` | 21,989 | 2026-12-08 20:14 | `e08445912a867bd2b9974b5a81055c7fbd95b117e572d30761c362c1dd1ecfe2` | changed |  |
| `partial_kgfn/models/multi_gp_network.py` | 23,692 | 2026-12-08 20:19 | `6365f7455fbbfed4af0e679c02b4a5d823c8760879e2c411fcd8736f1787ef42` | new |  |
| `partial_kgfn/models/saasbo_multi_gp_network.py` | 24,800 | 2027-01-01 23:48 | `1d45209d991767f3334c4d206a9cf3dd5f82a90c2ce6c09e0f578367acb8c238` | new |  |
| `partial_kgfn/optim/__init__.py` | 149 | 2026-10-28 22:43 | `6007098335565d3b17ee476c1dbfccedb59c89c5cb08901165bdaefc0ff7cef0` | same |  |
| `partial_kgfn/optim/discrete_kgfn_optim.py` | 10,156 | 2026-10-30 15:28 | `49a7a96459a27d182569618cfb71df6e415dcd3beed6a7be2140de86050c9379` | same |  |
| `partial_kgfn/run_flaime_trial.py` | 20,799 | 2027-01-01 23:41 | `03c04f45e17056f04de3e8df9fccee80361cdf45761dcb07377febfa4248e2ab` | new |  |
| `partial_kgfn/run_one_trial.py` | 52,925 | 2026-12-31 23:55 | `c4f6a620ccbd1f58849dc76a3d27e08150d6196df46b44e0a6bc4536b251fb5c` | changed |  |
| `partial_kgfn/test_functions/GPs1.py` | 3,958 | 2026-10-30 15:28 | `319a828c29b35517d0d793cb6023463c785cc6ebd31c7862fc5609f5fddc714e` | same |  |
| `partial_kgfn/test_functions/GPs2.py` | 5,312 | 2026-10-30 15:28 | `dc41aaf9441b9d86423ee3d6172ccd2d82a3791236a83276d92c6f0d19ba3c8c` | same |  |
| `partial_kgfn/test_functions/__init__.py` | 149 | 2026-10-28 22:43 | `6007098335565d3b17ee476c1dbfccedb59c89c5cb08901165bdaefc0ff7cef0` | same |  |
| `partial_kgfn/test_functions/ack_mat.py` | 3,507 | 2026-10-30 15:28 | `f22b0a57112047b3b6ce22c5f6ae1f85a47c26e76160e5f81f575542d464b82f` | same |  |
| `partial_kgfn/test_functions/ackley_sin.py` | 3,474 | 2026-10-30 15:28 | `919ec20028c9eaf13665fc9617462ba111a928e67a78486c5dc037955dca8aa2` | same |  |
| `partial_kgfn/test_functions/flaime_prob.py` | 3,507 | 2026-10-30 15:28 | `f22b0a57112047b3b6ce22c5f6ae1f85a47c26e76160e5f81f575542d464b82f` | new |  |
| `partial_kgfn/test_functions/flaime_surrogate.py` | 28,178 | 2027-01-01 23:18 | `80aa949ce080e4d6587a5d45b1f8ed0277c9aa6aeaac7f4587dd80724f882119` | new |  |
| `partial_kgfn/test_functions/freesolv3.py` | 5,342 | 2026-10-30 15:28 | `f13dd120bbdbeacee3ea5de9642c3b2743f92be9775c7dc1b224ed31ee37ceae` | same |  |
| `partial_kgfn/test_functions/freesolv_NN_rep3dim.csv` | 44,376 | 2026-10-28 22:43 | `7ce0cda75b7ccff5d28040207114d7d675ba3af592131ce4ed920b092523c302` | same |  |
| `partial_kgfn/test_functions/manufacter_gp.py` | 6,016 | 2026-10-30 15:28 | `00bb3a020f72489e6158f9e72cbe5dd24916051aa93c4a0b5fa54b6f41638a25` | same |  |
| `partial_kgfn/test_functions/multi_test_problem.py` | 6,112 | 2026-11-17 16:47 | `e37c528e16acb1a2990dcb64b3c7dad713cd52b36fcbafcd687ed5d325d77187` | new |  |
| `partial_kgfn/test_functions/multi_test_problem_2.py` | 6,325 | 2026-11-17 17:27 | `d70eaf0b8393b2a5d3376dd1f2ceb3bf8066b868caebc8f753d598939776d180` | new |  |
| `partial_kgfn/test_functions/multi_test_problem_3.py` | 6,326 | 2026-10-30 15:29 | `d6ae1919b0f9e9b828a81c867193cc5b5dccf70a0638e988c3ac2f8c70858e7c` | new |  |
| `partial_kgfn/test_functions/pharmaceutical.py` | 6,687 | 2026-10-30 15:29 | `1f0c75d2460c66c1ee45421416c42461ed00dd9e53832398c3e946e0e57452cc` | same |  |
| `partial_kgfn/utils/EIFN_optimize_acqf.py` | 2,982 | 2026-11-17 00:48 | `c30d9ff40e76130306b6187bca2841c39cf402e545a9657b1484d9d1286760d4` | changed |  |
| `partial_kgfn/utils/__init__.py` | 149 | 2026-10-28 22:43 | `6007098335565d3b17ee476c1dbfccedb59c89c5cb08901165bdaefc0ff7cef0` | same |  |
| `partial_kgfn/utils/construct_obs_set.py` | 2,895 | 2026-11-17 03:11 | `c8edb6bd177f013b9a12de2575089ff3294f6c2e1b04f89f28dc508d3823f380` | same |  |
| `partial_kgfn/utils/gen_batch_x_fantasies.py` | 8,432 | 2026-10-30 15:29 | `5cf4bbb57c26646f341681aa160be0bb3f7d4c6fb4c16ac6e0cfb5db99306150` | changed |  |
| `partial_kgfn/utils/multi_qEHVI.py` | 11,531 | 2026-10-28 22:43 | `6f735d54088199a673108837ee521072989d9a5de4d3bb29b8eacd1ba432a7e3` | new |  |
| `partial_kgfn/utils/posterior_mean.py` | 1,687 | 2026-12-31 22:29 | `cb10c0fb8ec1cf15be76137c5071dc735a043aba78d568788e126e0afe1585d7` | changed |  |
| `run_NEHVI_trial.py` | 3,635 | 2026-10-28 22:43 | `8971c7c5eb9b6e3a4eb8841ef598fece00b38f09a04c19b68c4bf367b8841409` | new (next to the package) | LAB_GROUP (line 51) |
| `tc_test.py` | 7,230 | 2026-10-28 22:43 | `4e447f3deaf36ad39c5315f6e2ca2f75908eead2ffc23867d09f5f2fed3b81e9` | new (next to the package) |  |
| `test_flaime.py` | 311 | 2027-01-01 23:28 | `b825189717db9afe7672a6a7805bab4fe2b6891c325302070f46ab7a6c5f0d36` | new (next to the package) |  |
| `test_multi_1.py` | 331 | 2026-10-28 22:43 | `854ebeae97bed9fb817e98265ac0c3d234682d62e6e50517fb514cc7ad2e8d81` | new (next to the package) | LAB_GROUP (lines 1-2) |
| `test_multi_2.py` | 336 | 2026-10-28 22:43 | `12ad1b7861aadfe1fbca88c612ccab759fc813e5527a7463b03e556436062c0b` | new (next to the package) | LAB_GROUP (lines 1-2) |
| `test_multi_3.py` | 273 | 2027-01-01 01:53 | `529471b88de7320cffb6692e0eb5a3190a22378eb2b4fdca4af2fe5ac4b318fd` | new (next to the package) |  |
| `test_multi_4.py` | 265 | 2026-11-01 00:21 | `eb018c9a1b945f8d07ad0a54e9752a2eed529a0401b006db240500d3099e0dfb` | new (next to the package) |  |
| `test_multi_5_pkgn.py` | 259 | 2026-11-16 19:26 | `1ba4260e7c08a47426bee077034e8c2fe97af8cf0ee1b3f6961136426c9b0fdb` | new (next to the package) |  |
| `viz_correcter.ipynb` | 64,618 | 2027-01-01 22:50 | `81f890f03e01be2bdd62b9b8ff6d3adceade01dd50276a083c395d44b36877e7` | new (next to the package) |  |
| `viz_pareto_front.py` | 904 | 2026-11-06 16:49 | `c24cb57bf6fc4efad29117f9d40eeffbad4ff4b55f64cfdc1e1674d33b1a3d89` | new (next to the package) |  |
