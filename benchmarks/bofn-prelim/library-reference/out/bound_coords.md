| Planner | `kappa` | purchases | purchases with a setting on a bound | chosen settings on the optimum's bound | chosen settings on another bound | purchases with a setting on another bound | new alloys at a pure corner |
|---|---|---|---|---|---|---|---|
| Standard BO (Ax defaults) | 1 | 460 | 75% | 11% | 16% | 59% | 12 of 460 |
| Tiered screening (BoTorch) | 1 | 502 | 63% | 11% | 29% | 49% | – |
| BOFN + powder reuse (BoTorch) | 1 | 498 | 61% | 17% | 9% | 25% | 0 of 221 |
| Standard BO (651, `TinyGP` with its 0.25 floor) | 1 | 220 | 91% | 15% | 29% | 81% | 15 of 194 |
| Tiered screening (651, with the floor) | 1 | 274 | 82% | 13% | 44% | 69% | – |
| Tiered screening (651, floor removed) | 1 | 115 | 48% | 7% | 18% | 36% | – |
| BOFN + powder reuse (651, with the floor) | 1 | 300 | 70% | 19% | 14% | 40% | 0 of 149 |
| pKGFN (651; builds only, each with the settings chosen for it) | 1 | 298 | 8% | 2% | 2% | 4% | 0 of 27 |
| pKGFN (authors' code, runs so far; every node input) | 1 | 49 | 18% | 5% | 1% | 2% | – |
| Standard BO (Ax defaults) | 0.5 | 276 | 84% | 12% | 28% | 68% | 26 of 276 |
| Tiered screening (BoTorch) | 0.5 | 308 | 66% | 10% | 33% | 53% | – |
| Standard BO (Ax defaults) | 0 | 276 | 88% | 20% | 31% | 78% | 49 of 276 |
| Tiered screening (BoTorch) | 0 | 303 | 75% | 16% | 31% | 57% | – |
