# The largest LPBF parts ever made

**Status: in progress (started 2026-12-14 20:45 UTC).** For [issue #442](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/442),
feeding [issue #441](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/441)'s question "is LPBF too slow for large parts?".

The question: what are the largest parts made by laser powder bed fusion so far, by size (envelope and height), by
mass and by build time, with machine, material, maker and year, and how does build time scale with part size?

This folder will hold:

| File | What it is |
|---|---|
| `parts.csv` | one row per part: dimensions, mass, lasers, layer thickness, build time and rate, post-processing, one piece or joined, verification, source and date |
| `README.md` | the answer, the top-10 table, the scaling fit and what limits size |
| `fit_and_plot.py` | the build time against volume fit and the plot |
| `edison/` | Edison literature and precedent tasks, with their full results |

Every number carries a source link or the label "estimate".
