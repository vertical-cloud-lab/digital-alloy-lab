# Straight pipe tee (2 in nominal), LPBF 316L ASME Section III data-package component: reconstruction

Equal pipe tee built by Auburn University (and tee sections by Rolls-Royce) to generate the ASME Section III data package for LPBF 316L (EPRI, DOE award DE-NE0008521) [S1][S2]

Catalog row `epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: Only the envelope is stated (8-1/4 in tall x 4-1/8 in wide, S1 p.15, S2 p.22); the pipe size (NPS 2, from "2 in diameter" tee sections, S1 p.8) and the ~1/2 in wall (stated for the data-package components in general, S1 p.14) are read from slide text, and the branch length follows from the width.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package.step`](epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package.step), [`epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package.stl`](epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Qualification of Laser Powder Bed Fusion-AM for Nuclear Pressure Retaining Applications (Advanced Manufacturing for Nuclear: Applications, Techniques, Needs, and Challenges; AMM Annual Program Review)](https://www.energy.gov/sites/prod/files/2019/02/f59/ne-amm-gandy-icme-in-situ-monitoring.pdf) (EPRI (US DOE award DE-NE0008521), slides hosted by US DOE Office of Nuclear Energy, 2019) | copyrighted, cited only | PDF p.8 Rolls-Royce 2 in 316L tee sections (~67 h build); p.14 data-package scope (EOS, Renishaw, SLM machines; 5 parameter sets; 5 powder heats; components >8 in dia, ~0.5 in thick; argon and nitrogen); p.15 photos and stated dims of the three components; p.16 Westinghouse ring flange build and specimen layout; p.17 ORNL gate valve body build (6.6 days, 23.6 lb) |
| S2 | [ASME Data Package and Code Case Development, 316L Laser Powder Bed Fusion (DOE AMM Technical Review Meeting FY-20, December 2-3, 2020)](https://www.energy.gov/sites/default/files/2021/03/f83/ne-amm-marc-albert-030221.pdf) (EPRI (US DOE award DE-NE0008521), slides hosted by US DOE Office of Nuclear Energy, 2020-12-02) | copyrighted, cited only | PDF p.21 machines (EOS M280, EOS M290, Renishaw 250), 4 vendors, HIP+SA and SA-only conditions; p.22 photos with dims in inches and mm; p.23 data package contents; p.24 draft code case contents, record 20-254; p.30 heat treatments per build; p.38 fatigue data from the Rolls-Royce build; p.45-46 summary, code case submitted August 2020, EPRI report 3002018273 |
| S3 | [NRC Perspective on AMT in US Nuclear Industry (LWRS meeting slides, 17_AMT-NRC)](https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf) (US NRC, hosted by INL Light Water Reactor Sustainability program, 2025-04) | US-gov public domain | p.6: only 'a couple of components' introduced into US plants via 10 CFR 50.59; p.9: ASME special committee 316L LPBF data package and code case template, ASME PTB-13, Section III working group preparing LPBF and arc-DED code cases |
| S4 | [Qualification of Laser Powder Bed Fusion-AM for Nuclear Pressure Retaining Applications (DOE-EPRI technical report)](https://www.epri.com/research/products/000000003002018273) (EPRI, 2020) | copyrighted, cited only | full data package report cited by S2 p.46 (not read here; may hold component drawings) |
| S5 | [ASME AM codification slides (NRC Advanced Manufacturing Technologies workshop)](https://www.nrc.gov/docs/ML2332/ML23324A268.pdf) (ASME / US NRC public workshop, 2023-10-26) | US-gov public domain | p.2 photo captioned 'Tee Built using PBF, 4in Diameter x 8in Tall, about 50 lbs (Rolls-Royce)' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The 2020 slides state the straight pipe tee as 105 mm wide x 210 mm tall (S2 p.22; the 2019 slide swaps the labels, S1 p.15). The tee is drawn as an equal tee of NPS 2 pipe (60.3 mm OD, from the "2 in diameter" Rolls-Royce tee sections, S1 p.8) with the ~1/2 in wall the slides give for all data-package components (S1 p.14): a 209.6 mm vertical run (its build orientation) and a branch at mid-length whose end lies 74.6 mm from the run axis, so the run's far wall to the branch end is the stated 104.8 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `run_length` | 209.6 mm | S2 p.22 (8-1/4 in tall, 210 mm, stated) — run length (height as built) | +-2 |
| `overall_width_across_branch` | 104.8 mm | S2 p.22 (4-1/8 in wide, 105 mm, stated) — overall width across branch | +-2 |
| `pipe_od` | 60.3 mm | est.: '2 in diameter' pipe tee (S1 p.8) taken as NPS 2 (2.375 in OD) — pipe OD (run and branch) | +-10 (may be 2 in OD instead) |
| `wall_thickness` | 12.7 mm | est.: data-package components stated ~0.5 in thick (S1 p.14, S2 p.21) — wall thickness | +-4 |
| `branch_length_from_run_axis` | 74.6 mm | est.: 105 mm width minus half the run OD (30 mm) if the width is measured from the run's far wall to the branch end — branch length from run axis | +-15 |
| `rolls_royce_pbf_tee_envelope` | 101.6 mm | S5 p.2 caption (stated 4 in diameter x 8 in tall = 101.6 x 203.2 mm) — Rolls-Royce PBF tee (S5): not used for the geometry; recorded because its 4 x 8 in envelope is close to the Auburn tee's 4-1/8 x 8-1/4 in, so the two builds may share one design | +-5 (meaning of 'diameter' unclear) |
| `rolls_royce_pbf_tee_mass` | 22.7 kg | S5 p.2 caption (stated about 50 lb; conflicts with envelope, may include build plate) — Rolls-Royce PBF tee (S5), probably with its build plate; not used | +-3 |

## What the evidence pins down

- run 209.6 mm (8-1/4 in) long as built, 104.8 mm (4-1/8 in) across run and branch (S2 p.22)
- one-piece equal tee printed by LPBF in 316L, HIP+SA (S2 p.30)

## Still guessed

- pipe OD and wall (could be 2 in OD rather than NPS 2)
- how the stated width is measured
- whether the Rolls-Royce and Auburn tees share a design
- **Plausible, not from evidence:** NPS 2 (60.3 mm OD) run and branch with a 12.7 mm wall (34.9 mm bore)
- **Plausible, not from evidence:** plain cut ends, no crotch fillet

## Model and FT-1

- Bounding box 104.7 × 60.3 × 209.6 mm, volume 480.8 cm³ (3822.6 g in 316L by handbook density; 1283.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.182x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.182 (up axis y, height 60.3 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.164 (up axis y, height 60.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0954 (up axis y, height 60.3 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the run and branch axes, trimmed to 108 x 47 mm around the crotch, on the T3 plate

## Printing it on FT-1

The tee is 210 mm tall, so FT-1 takes it whole only at about 0.18x (T3, laid down). The crotch, where the branch bore breaks into the run, is the feature that matters for a pressure fitting; print it as a full-size 11 mm slab on T3 (axes in the plate plane, so the bores print as open half-channels), or the whole tee at ~0.18x.
