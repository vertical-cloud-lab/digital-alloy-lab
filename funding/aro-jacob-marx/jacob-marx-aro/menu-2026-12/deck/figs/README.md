# Figures in the Dec 2026 menu deck

| File | Kind | Source | Notes |
|---|---|---|---|
| `fig_idea1_ccurves.png` | **Schematic** of the hypothesis | `../make_figures.py` | Curve shapes are illustrative. The cooling rates in the labels come from the lab's droplet model (simulation): `vertical-cloud-lab/digital-alloy-lab`, branch `claude/feedstock-prelim-20261215` at 89247340e, [`feedstock-mechanisms/data/droplet_model.csv`](../../../../../../feedstock-mechanisms/data/droplet_model.csv). For NAB at 0.5 m/s and 20 ppm O₂ the rate at liquidus is 3.7×10⁵ K/s (20 µm), 3.9×10⁴ K/s (63 µm) and 3.2×10³ K/s (250 µm) |
| `fig_idea2_fatemap.png` | **Schematic** of the hypothesis | `../make_figures.py` | Route positions are illustrative; placing them is the proposed measurement |
| `fig_idea3_field.png` | **Calculation** | `../make_figures.py` | J(B)/J(0) = sinh(x)/x, x = n*·μ·B/kT, with μ = 1.5 μB per Co atom and 600 °C assumed (classical nucleation theory to first order; nucleus as one free moment). At 9 T: ×1.05 (50 atoms), ×1.46 (150), ×11.5 (450) |
| `fig_idea4_tolerance.png` | **Schematic** of the hypothesis | `../make_figures.py` | Boundaries are illustrative. The 0.35 wt % Fe line is the 6063 specification limit. The sieve-cut bar (2×10³ to 2.2×10⁵ K/s) is the lab droplet model for 6063 at 20–250 µm ([`droplet_model.csv`](../../../../../../feedstock-mechanisms/data/droplet_model.csv), 0.5 m/s) |
| `real_k7m2q9_two_cuts.jpg` | Photo (lab) | DAL commit 9b20cd0, the k7m2q9 sieved-jars photo | Cropped to the two powder cuts (left: under 63 µm; middle jar: 64–250 µm). The third jar (>250 µm, mostly flakes) is cropped out |
| `real_k7m2q9_particle_sem.jpg` | SEM (lab) | DAL commit 52ec842, `near-term-submissions/onr-yip/figures-src/img/cu-lot-2026-10-27/sem_2548x_particle.png` (BYU Apreo, 2,548x, 0.0531 µm/px) | Resized to 1000 px; 20 µm scale bar drawn from the stated pixel size |
| `real_k7m2q9_run_composite.jpg` | Composite (lab) | DAL commit 52ec842, `near-term-submissions/onr-yip/figures-cu-ded/cu_prelim.pdf` | Rendered at 2600 px wide. Panels: melt and stream frames, the jar, an SEM field, one particle, EDS (standards-free; the C peak is the mounting tape) |

Run facts on slide 6 (k7m2q9, Oct 27, 2026): 1,079.886 g charge (DAL issue 219); SEM count of
5,937 particles with number-weighted D50 46.9 µm and median circularity (form factor) 0.987 (DAL
commit 80f3fa5, `atomizer-runs/2026-10-27-nab-k7m2q9/psd/`; PR 457's [evidence table](../../../../../../feedstock-mechanisms/README.md#evidence-table)). The caption's "~91 % under 250 µm" and
"89 % with aspect ratio ≥ 0.9" are from DAL issue 456, [figure D](../../../../../../feedstock-mechanisms/README.md#d-yield-and-shape-without-a-parameter-study-against-published-powder) (branch
`claude/feedstock-prelim-20261215` at f47c103, unchanged by the corrections at 75bf07b; [`feedstock-mechanisms/figures/fig_d_yield_sphericity.png`](../../../../../../feedstock-mechanisms/figures/fig_d_yield_sphericity.png)).
The yield is approximate because the Oct 27 and Oct 28 runs were sieved together, and the aspect ratio
is the minor-to-major axis ratio of fitted ellipses for particles of 32–250 µm.

Slide 3's caption ("a patchy skin, not yet identified") follows DAL issue 456, [figure B](../../../../../../feedstock-mechanisms/README.md#b-phase-selection-predicted-for-each-powder-observed-only-at-the-surface-so-far), panel B4: "a bright,
patchy surface layer (not identified: oxide or condensate)". An earlier version said the skin was
nanometers thick, which the image doesn't show.
