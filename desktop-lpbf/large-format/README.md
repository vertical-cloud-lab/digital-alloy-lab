# Large-format modular LPBF: moving gantry, tracking optics, local powder dosing and inline layer checks

Curiosity study for [issue #441](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/441), started 2026-12-14.
Stacked on [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294) (`claude/desktop-lpbf-fast-track`).

**Work in progress.** This note is being written during a six-hour session; sections below are placeholders until filled in.

Funding call behind it: NASA SBIR **ENABLE.01.27A, "Hybrid Additive Manufacturing for Large-Scale Metal Components"**, closing 2027-01-20
([BW&CO's page](https://www.bwcoconsulting.com/fod/enable-01-27a),
[NASA Appendix 27A-I](https://www.nasa.gov/wp-content/uploads/2024/01/nasa2026-2027sbirsttrbaaappendix27a-isbir.pdf),
ranked list in `funding/sbir-sttr/` on `main`, issue 437).

## Planned contents

1. The subtopic and where large-format LPBF fits it, alone and with DED
2. The concept: modular gantry, tracking galvo, fiducial stitching, local powder dosing, inline checks, traveling gas shroud
3. Timing model: build rate against part size, and the per-layer split of lasing, powder handling and inline checks (`timing_model.py`)
4. Motion: gantry error budget, thermal drift, vibration and modal cases against the spot and hatch
5. Prior art: GE ATLAS, Adira tiles, large multi-laser machines, Seurat, moving-head research
6. Alternatives and a comparison table
7. Concept CAD and render
8. What a one-module demonstration at FT-1 scale needs
