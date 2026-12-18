# A quick local check of the twin for P6

*Part of the [synthesis of DAL issue 568](../README.md). The results and what they mean are in
[CONSISTENCY.md, C5](../CONSISTENCY.md#a-quick-local-check-for-p6).*

Thread 5's twin checks the horn's tensile properties, fatigue and thermal conductivity before it accepts design
values (G3). Thread 3's qualification of the horn tests tensile properties against ASTM F3318 (P6-M02), and neither
of the others. This folder reruns thread 5's engine for P6 with each set of checks, to see whether the twin's results
would change.

**This is not the rerun that CONSISTENCY.md asks thread 5 for.** It changes only P6, runs seeds 0-11 for the
vertical lab's three arms where the benchmark runs 24, and was run on this PR's runner, not in byu-vcl. The engine
is thread 5's, unchanged, at byu-vcl `4cd5c94`. The only change is the horn's `needs`, set to `("tensile",)` in
[`check.py`](check.py) before each campaign.

**Reproducibility.** With the reported checks, the conventional lab's 24 campaigns are identical to thread 5's log:
the same day for every gate and the same failure counts. The optimizer arms are not identical on another machine.
Their Gaussian-process fits differ in the last digits and some campaigns then take another path: 9 of 12 BOFN seeds
and 10 of 12 standard-GP seeds match the log. Each arm's two rows in the results table were therefore run on the
same machine, with the same seeds.

| File | What it holds |
|---|---|
| [`check.py`](check.py) | The driver: setup, the command and the one change |
| `runs/thread5_P6.jsonl` | Thread 5's 96 P6 campaigns, from `vertical-lab/out/parts6/runs/runs.jsonl` at `4cd5c94` (sha256 `f17cc932dd3e4716...` for the whole file), with only the part, arm, seed, gate days, final counts and CPU seconds kept |
| `runs/conventional_base.jsonl`, `runs/conventional_t3.jsonl` | The conventional lab, seeds 0-23, with the reported checks and with thread 3's |
| `runs/bo_base.jsonl`, `runs/bo_t3.jsonl` | BOFN and the standard GP, seeds 0-11, both sets of checks |
| `runs/pkgfn_base.jsonl`, `runs/pkgfn_t3.jsonl` | pKGFN, seeds 0-11, both sets of checks |

Each line is one campaign: the gate days, the counts at D2, G3 and G5 and at the end, the number of decisions, the
sources the engine read (thread 1 at `8d87766` and thread 3 at `a92010e`, from the twin's own copies) and the CPU
seconds. `consistency.py` builds the table in CONSISTENCY.md from these files.
