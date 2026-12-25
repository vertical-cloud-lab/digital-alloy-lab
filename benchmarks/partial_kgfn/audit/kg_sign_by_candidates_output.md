# Share of steps with a positive knowledge gradient, by the number of candidates (written by `kg_sign_by_candidates.py`)

The logged value is the largest over a group's candidates. The last column is what pure noise,
symmetric around 0, would give for that many candidates.

| group | candidates at the step | steps | best knowledge gradient positive | pure noise: 1 - 2^-n |
|---|---|---|---|---|
| calphad | 16 | 12228 | 12218 (99.9%) | 100.0% |
| powder | 16 | 9248 | 8026 (86.8%) | 100.0% |
| energy | 16 (8 to 16) | 12649 | 12543 (99.2%) | 100.0% |
| scan | 13 | 25 | 25 (100.0%) | 100.0% |
| scan | 14 | 112 | 112 (100.0%) | 100.0% |
| scan | 15 | 262 | 261 (99.6%) | 100.0% |
| scan | 16 (8 to 16) | 9495 | 9401 (99.0%) | 100.0% |
| thermal | 11 | 111 | 109 (98.2%) | 100.0% |
| thermal | 12 | 306 | 303 (99.0%) | 100.0% |
| thermal | 13 | 756 | 740 (97.9%) | 100.0% |
| thermal | 14 | 1406 | 1376 (97.9%) | 100.0% |
| thermal | 15 | 1644 | 1609 (97.9%) | 100.0% |
| thermal | 16 (8 to 16) | 5157 | 5011 (97.2%) | 100.0% |
| density | 1 | 1981 | 870 (43.9%) | 50.0% |
| density | 2 | 685 | 367 (53.6%) | 75.0% |
| density | 3 | 250 | 146 (58.4%) | 87.5% |
| density | 4 | 159 | 65 (40.9%) | 93.8% |
| density | 5 | 113 | 46 (40.7%) | 96.9% |
| density | 6 | 75 | 33 (44.0%) | 98.4% |
| density | 7 | 38 | 24 (63.2%) | 99.2% |
| mech | 1 | 2248 | 1004 (44.7%) | 50.0% |
| mech | 2 | 1241 | 691 (55.7%) | 75.0% |
| mech | 3 | 713 | 393 (55.1%) | 87.5% |
| mech | 4 | 346 | 210 (60.7%) | 93.8% |
| mech | 5 | 87 | 58 (66.7%) | 96.9% |
