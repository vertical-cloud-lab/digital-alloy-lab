# FT-1 ablation study: which parts and features earn their place (issue 558)

**Status: running on ORC (started 2026-12-17 08:56 UTC).** This README will open with the answer when the runs land.

Question (Sterling, [issue 558](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/558)): FT-1's full
bill of materials has 446 unique orderable parts and 1,943 pieces (2,236 with spares), and the $35,000 `now` plan
($34,746) got there by deferring, not by asking whether the design needs each thing. Which subsystems, parts and
features can come out or be simplified without hurting print quality, safety or reliability, and what does a lean
FT-1 look like?

Plan: list the ablation candidates by subsystem, run one-at-a-time removals plus a screening design over them with
the repo's simulation suite on ORC (CFD, DEM, melt pool, thermal and FEA, back-reflection trace, MuJoCo, `ftctl`,
reliability, cost and part count), and pick the set of ablations that keeps every metric inside its limit.
Safety items the LSO or EHS require are never ablated.
