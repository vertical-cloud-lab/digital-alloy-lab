# ORNL/Siemens wire-arc AM L-1R low-pressure steam turbine blade (17-4PH), finished shape: reconstruction

Rotating blade of the L-1 (next-to-last) stage of a low-pressure steam turbine. Siemens and ORNL printed two by wire-arc AM in 17-4PH and machined them, to show that large blades can be made near net shape without forging dies (S1, S2).

Catalog row `ornl-siemens-waam-steam-turbine-blade` in [`../catalog.md`](../catalog.md). Process WAAM (wire arc AM) at ORNL, then machining, material 17-4PH. **Fidelity C**: Siemens' DOE report (S2) states the blade's length, the root height and the root's 34.1 deg arc, and its Fig. 37 (scale bars of 75 and 15 mm) gives the finished blade's spanwise section, the three-serration fir-tree root and one airfoil section, measured here. The twist, the camber change along the span and the root's length are estimates, and the 425 mm is read as the airfoil length (the figure's scale bar gives about 500 mm overall).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-siemens-waam-steam-turbine-blade.step`](ornl-siemens-waam-steam-turbine-blade.step), [`ornl-siemens-waam-steam-turbine-blade.stl`](ornl-siemens-waam-steam-turbine-blade.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal steam turbine blade shows cutting-edge potential for critical, large 3D-printed parts](https://www.ornl.gov/news/metal-steam-turbine-blade-shows-cutting-edge-potential-critical-large-3d-printed-parts) (ORNL news release, 2023-12-12) | copyrighted, cited only | a large rotating steam turbine blade printed with Siemens Technology by wire-arc AM in a steel alloy, then machined; 12 h print, about two weeks to finish; more than 25 lb; photos |
| S2 | [Ensemble Manufacturing Techniques for Steam Turbine Components Across Length Scales (final technical report, DOE FECM)](https://www.osti.gov/biblio/2328579) (Siemens Corporation with ORNL and EPRI (OSTI 2328579, doi 10.2172/2328579), 2024-03-31) | contractor report; copyrighted, cited only | p. 30-31: two full L-1R turbine blades built in WAAM cells at ORNL from CAD modified for machining, printed -1 to +3 mm against it and at least 5 mm oversize against the final blade (Figs. 36-38); p. 45: about 425 mm long, root about 82.5 mm high along the blade axis, root curvature subtending 34.1 deg; 17-4PH for large-area AM of last-stage blades (p. 7, Figs. 21-27); Fig. 37: final-blade section along the span with the fir-tree root (75 mm scale bar) and an airfoil section (15 mm scale bar), measured by us |
| S3 | [Edison literature search: geothermal, hydro and plant spares](../) (this repository, edison/geothermal-hydro-plant-spares/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 (p. 45) gives about 425 mm length, a root about 82.5 mm high and a root curve subtending 34.1 deg. Its Fig. 37
   has a spanwise section of the finished blade with a 75 mm scale bar: about 500 mm overall with an 80 mm root, so
   the 425 mm is read as the airfoil above the root.
2. From the same figure: the root is a fir-tree with three serrations, 68 mm wide at the shoulder and 56, 39 and
   26 mm at the serrations; the airfoil is 40 mm thick just above the root, 27 mm at mid-span and 13 mm near the tip.
   An airfoil section with a 15 mm bar is 138 mm in chord and strongly curved.
3. The airfoil is lofted through root, mid and tip sections of 138 mm chord with those thicknesses; the twist (40 deg)
   and the camber change are estimates. The root profile is swept along a 175 mm arc subtending 34.1 deg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 425 mm | S2 p. 45 (stated: about 425 mm long), read as the airfoil above the root: S2 Fig. 37 gives about 420 mm with its scale bar | +-10 |
| `root_h` | 82.5 mm | S2 p. 45 (stated: about 82.5 mm along the blade axis); 80 mm in S2 Fig. 37 | +-3 |
| `root_arc` | 34.1 deg | S2 p. 45 (stated: the root's curvature subtends 34.1 deg) | 0 |
| `root_len` | 175 mm | est. from ORNL photos (root block 150-160 mm when scaled to 425 mm overall, so about 175-190 mm at the 500 mm the scale bar gives) | +-20 |
| `root_top_w` | 68 mm | S2 Fig. 37, measured: widest shoulder at the top of the root | +-4 |
| `lobe_w` | 56 mm | S2 Fig. 37, measured: first serration; then 39 and 26 mm | +-4 |
| `neck_w` | 38 mm | S2 Fig. 37, measured: blade width just above the root in the spanwise section | +-3 |
| `chord` | 138 mm | S2 Fig. 37, measured against the 15 mm bar (one airfoil section; ORNL photos show little taper) | +-8 |
| `t_root` | 40 mm | S2 Fig. 37, measured: spanwise section 39-41 mm thick just above the root | +-4 |
| `t_mid` | 27 mm | S2 Fig. 37, measured at mid-span (25-30 mm) | +-4 |
| `t_tip` | 13 mm | S2 Fig. 37, measured: 12.6-13.7 mm near the tip | +-2 |
| `camber_root` | 100 deg | S2 Fig. 37 airfoil section, measured roughly (turning of a strongly curved section) | +-20 |
| `camber_tip` | 35 deg | est. | +-15 |
| `twist` | 40 deg | est.: stagger change root to tip (not measurable from the photos) | +-15 |
| `stock` | 5 mm | S2 p. 31 (stated: at least 5 mm of excess material on the print, machined off) | 0 |

## What the evidence pins down

- two full L-1R blades built in ORNL's WAAM cells, printed at least 5 mm oversize and machined (S2)
- about 425 mm long; root about 82.5 mm high, its curve subtending 34.1 deg (S2)
- fir-tree root with three serrations, 68 mm at the shoulder narrowing to 26 mm; airfoil 40 mm thick above the root and 13 mm near the tip; one section 138 mm in chord (S2 Fig. 37, measured)
- 12 h print, about two weeks to finish; more than 25 lb (S1)

## Still guessed

- twist and section shapes along the span
- root length and slot position
- whether the 425 mm includes the root
- the exact alloy of these two blades (S2 names 17-4PH for large-area AM blades)
- **Plausible, not from evidence:** 40 deg twist and camber easing from 100 to 35 deg, root to tip
- **Plausible, not from evidence:** the airfoil lofted through three sections of constant 138 mm chord
- **Plausible, not from evidence:** a 175 mm root, curved to the stated 34.1 deg arc
- **Plausible, not from evidence:** no platform beyond the root's 68 mm shoulder (none shows in S2 Fig. 37)

## Model and FT-1

- Bounding box 119.9 × 192.4 × 507.5 mm, volume 1760.6 cm³ (13732.3 g in 17-4PH by handbook density; 4700.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0918x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0918 (up axis x, height 119.87 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0702 (up axis y, height 192.37 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0408 (up axis y, height 192.37 mm)
- Fine features: none flagged
- Full-size section that fits: print/midspan-slab-0p75x, an 11 mm slab of the airfoil at mid-span (about 139 x 32 mm in full, longer than T3's 108 mm), at 0.75x on T3

## Printing it on FT-1

At about 500 mm the blade is far beyond FT-1. An 11 mm slab of the airfoil fits the T3 plate at full size, and so does
an 11 mm slice of the fir-tree root (about 68 x 83 mm). The blade is a wire-arc part machined from 5 mm of stock: LPBF
is a stand-in, and 17-4PH is not an FT-1 alloy yet.
