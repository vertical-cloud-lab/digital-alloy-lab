# Six metal AM parts end to end: the synthesis

**Draft, in progress (2026-12-18).** Synthesis of the five threads of
[DAL issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568). The part pages, the
consistency check and the written summary follow in later commits on this branch.

## Summary table

<!-- BEGIN generated: summary -->
| Rank | Part | Annual value, mid (units × printed price) | Qualification cost, mid (low-high) | Months to qualify, mid (low-high) | Twin: days to G5, vertical lab (pKGFN) | Twin: days to G5, conventional lab | Letter targets: ranked / Utah + Intermountain West / Utah |
|---|---|---|---|---|---|---|---|
| 1 | [`P6-horn`](P6-horn.md) mm-wave feed horn (Al) | $9.76M (2,440 × $4,000) | $120K ($51.4K-$188K) | 6 (2-10) | 527 (24/24 seeds) | not reached by day 1,826 (10/24 seeds reach it) | 15 / 12 / 3 |
| 2 | [`P1-injector`](P1-injector.md) LOX/H2 main injector | $47.2M (900 × $52.5K) | $1.10M ($354K-$1.85M) | 18 (10-27) | 866 (24/24 seeds) | 1,543 (14/24 seeds reach it) | 15 / 6 / 1 |
| 3 | [`P5-kickbracket`](P5-kickbracket.md) F-22 kick-panel bracket | $7.50M (5,000 × $1,500) | $290K ($83.1K-$497K) | 52 (17-88) | 1,310 (18/24 seeds) | 1,417 (16/24 seeds reach it) | 11 / 7 / 7 |
| 4 | [`P2-tank`](P2-tank.md) Ti propellant tank | $3.40M (85 × $40.0K) | $725K ($258K-$1.19M) | 12 (6-18) | 667 (24/24 seeds) | 792 (22/24 seeds reach it) | 14 / 9 / 1 |
| 5 | [`P3-fuelnozzle`](P3-fuelnozzle.md) LEAP fuel nozzle tip | $84.0M (42,000 × $2,000) | $13.6M ($2.87M-$24.3M) | 25 (13-38) | 1,172 (22/24 seeds) | not reached by day 1,826 (9/24 seeds reach it) | 11 / 5 / 1 |
| 6 | [`P4-pylonbracket`](P4-pylonbracket.md) A350 pylon bracket | $1.31M (530 × $2,480) | $482K ($120K-$843K) | 10 (5-16) | 563 (24/24 seeds) | 634 (22/24 seeds reach it) | 10 / 5 / 5 |
<!-- END generated: summary -->

![Summary table](summary.png)

Rebuild: `python market/synthesis/build_synthesis.py` (and `... fetch` first to re-read the threads at the pinned
commits in [`build_synthesis.py`](build_synthesis.py)).
