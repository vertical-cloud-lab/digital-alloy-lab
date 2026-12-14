# ASTRO-H ADR thermal-switch reentrant tube, DMLS Ti-6Al-4V (NASA GSFC, flight spare): reconstruction

Part of a gas-gap heat switch in the adiabatic demagnetization refrigerator of the Soft X-ray Spectrometer on ASTRO-H (Hitomi, launched 2016): the switch opens and closes the thermal link between ADR stages, and a thin reentrant titanium tube stands the switch's getter off from its heat sink so it activates on very little power (S2). GSFC's printed Ti-6Al-4V version is a flight spare, made for a tenth of the cost of the machined and welded part in two weeks instead of three months (S1).

Catalog row `nasa-gsfc-astro-h-adr-reentrant-tube` in [`../catalog.md`](../catalog.md). Process LPBF (DMLS, outside vendor), material Ti-6Al-4V. **Fidelity D**: proportions (three concentric walls, ring ratios, length 3.15 x OD) are read from NASA's photo and CT (S1 Figs. 5 and 15), but no dimension is published and the only scale is a hand, which bounds the OD to roughly 25-70 mm; a 40 mm OD is drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-gsfc-astro-h-adr-reentrant-tube.step`](nasa-gsfc-astro-h-adr-reentrant-tube.step), [`nasa-gsfc-astro-h-adr-reentrant-tube.stl`](nasa-gsfc-astro-h-adr-reentrant-tube.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Nondestructive Evaluation of Additive Manufacturing State-of-the-Discipline Report](https://ntrs.nasa.gov/citations/20140016447) (NASA (Waller, Parker, Hodges, Burke, Walker); images courtesy of GSFC, 2014-11) | US government work, NTRS PUBLIC_USE_PERMITTED | p. 8: Ti-6Al-4V reentrant tube for a cryogenic thermal switch in the ASTRO-H ADR, a flight spare, an order of magnitude cheaper and two weeks vs three months; Fig. 5 photo (end view held in a hand); Fig. 15 CT (indexing seam; half-section showing three concentric walls); Fig. 20 penetrant indications |
| S2 | [Heat Switches Providing Low-Activation Power and Quick-Switching Time for Use in Cryogenic Multi-Stage Refrigerators](https://ntrs.nasa.gov/citations/20180001194) (NASA GSFC (Kimball, Shirron), 2011-06) | US government work, NTRS GOV_PUBLIC_USE_PERMITTED | the gas-gap switch's charcoal getter is thermally stood off from the rest of the getter assembly by a thin reentrant titanium tube, so a fraction of a milliwatt activates the switch |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20140016447-fig5.jpg`](ref-ntrs-20140016447-fig5.jpg): S1 Fig. 5, the printed reentrant tube seen end-on, held in a hand (S1; US government work, public use permitted (NTRS); photo courtesy of GSFC)
- [`ref-ntrs-20140016447-fig15.jpg`](ref-ntrs-20140016447-fig15.jpg): S1 Fig. 15, CT of the indexing seam (left) and a half section showing the three walls (right) (S1; US government work, public use permitted (NTRS); images courtesy of GSFC)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 Fig. 5 (end view, 309 px image): outer ring 230 px across, middle 190 px, inner 154 px, inner bore 144 px;
   the dark gaps between the rings are open at the end face.
2. S1 Fig. 15 (right, CT half section): three walls on each side, the part 526 px long by 167 px wide (3.15 x
   the OD), walls about 3 % of the OD, a flared foot at one end and the inner tube's tabs standing proud at the
   other.
3. Absolute scale is the weak point: in Fig. 5 the tube is wider than the fingertip holding it and the cut-off
   fingertip and nail bound the OD below about 70 mm. A 40 mm OD is drawn (+-15 mm).
4. The reentrant topology needs the middle tube joined to the outer at one end and to the inner at the other;
   those joints are drawn 3 mm in from each end so both gaps look open at the end face, as in Fig. 5.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `outer_od` | 40 mm | est.: S1 Fig. 5, the tube held between thumb and index finger is wider than a fingertip and below about 70 mm (the fingertip and nail, cut by the frame, bound the scale) — sets every other size through the ratios below | +-15 mm |
| `length_ratio` | 3.15 x OD | S1 Fig. 15 right, CT half section 526 px long by 167 px wide | +-0.15 |
| `middle_od_ratio` | 0.826087 x OD | S1 Fig. 5, middle ring 190 px vs outer 230 px | +-0.02 |
| `inner_od_ratio` | 0.669565 x OD | S1 Fig. 5, inner ring 154 px vs outer 230 px | +-0.02 |
| `wall` | 1 mm | S1 Fig. 15 right, walls about 3 % of the OD in the CT; the end-face rings in Fig. 5 read 2-5 % (est.) | +-0.4 mm |
| `bridge_thk` | 2 mm | plausible end joint that folds the path (S1 Fig. 15 shows joined ends, not their size) | unknown |
| `bridge_recess` | 3 mm | plausible: joints recessed so both gaps look open at the end face, as in S1 Fig. 5 | unknown |
| `foot_od_ratio` | 1.15 x OD | S1 Fig. 15 right, walls flare into a foot at one end (est. size) | +-0.05 |
| `foot_thk` | 2 mm | est. | +-1 mm |
| `inner_overhang` | 3 mm | S1 Fig. 15 right, the inner wall's tabs stand above the outer walls | +-1.5 mm |

## What the evidence pins down

- topology: three concentric Ti-6Al-4V tubes printed as one part, giving a folded (reentrant) conduction path in a short length (S1 Figs. 5, 15; S2 explains why: thermal stand-off)
- ring ratios at the end face: middle/outer 0.83, inner/outer 0.67, inner bore about 0.62 x OD (S1 Fig. 5)
- length about 3.15 x the OD (S1 Fig. 15)
- a printing seam along the inner wall (indexing seam, S1 Figs. 15 and 20)

## Still guessed

- absolute size (OD 25-70 mm; 40 mm drawn)
- wall thickness (1.0 mm +-0.4)
- whether this is the getter's stand-off tube (S2) or another reentrant member of the switch
- **Plausible, not from evidence:** the end joints: the middle tube joined to the outer at one end and to the inner at the other, each recessed 3 mm (the topology a reentrant tube needs; S1 shows joined ends but not their form)
- **Plausible, not from evidence:** the foot flange size
- **Plausible, not from evidence:** a uniform 1.0 mm wall on all three tubes

## Model and FT-1

- Bounding box 46.0 × 46.0 × 129.0 mm, volume 40.3 cm³ (178.6 g in Ti-6Al-4V by handbook density; 107.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.266x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.239 (up axis x, height 46.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.266 (up axis x, height 46.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.155 (up axis x, height 46.0 mm)
- Fine features: smallest wall 0.266 mm at 0.266 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.567 mm at 0.266 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the bottom 11 mm of the tube (foot, three walls and the inner bridge; 46 mm OD) on the T3 plate

## Printing it on FT-1

At about 46 x 46 x 129 mm it does not fit FT-1 whole (too tall for every bed; too long for the T3 plate lying
down). The bottom 11 mm (the foot, the three 1 mm walls with 2-2.5 mm gaps and the recessed inner-to-middle
joint) fits the T3 plate at full size and tests exactly what made the part hard: thin concentric walls and narrow
annular gaps that must be cleared of powder. Ti-6Al-4V is not an FT-1 alloy yet; 316L stands in.
