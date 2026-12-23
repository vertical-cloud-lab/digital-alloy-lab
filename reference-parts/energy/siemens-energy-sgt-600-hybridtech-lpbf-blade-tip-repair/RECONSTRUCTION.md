# Siemens Energy HybridTech: LPBF tip printed onto a cast turbine blade, with internal tip cooling (SGT-600 class; tip region): reconstruction

Rotor blade tip of an SGT-600-class turbine, restored after burn-off widened the gap to the ring segment, and upgraded with internal tip cooling printed in the same step (S1).

Catalog row `siemens-energy-sgt-600-hybridtech-lpbf-blade-tip-repair` in [`../catalog.md`](../catalog.md). Process LPBF onto an existing cast blade (HybridTech repair), material Ni-based (alloy not stated). **Fidelity D**: S1 describes the repair chain and the integrated tip cooling and shows photos, with no dimensions. The blade, the cut-down plane, the printed height, the squealer and the cooling channel layout are a plausible cooled turbine blade tip.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-energy-sgt-600-hybridtech-lpbf-blade-tip-repair.step`](siemens-energy-sgt-600-hybridtech-lpbf-blade-tip-repair.step), [`siemens-energy-sgt-600-hybridtech-lpbf-blade-tip-repair.stl`](siemens-energy-sgt-600-hybridtech-lpbf-blade-tip-repair.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Siemens Energy uses L-PBF to repair turbine blades with new 3D printing MRO tech](https://3dprintingindustry.com/news/siemens-energy-uses-l-pbf-to-repair-turbine-blades-with-new-3d-printing-mro-tech-183510/) (3D Printing Industry, 2021-01-31) | copyrighted, cited only | HybridTech LPBF repair: blue-light scan of each tip, build adapted per blade, damaged blades nested in the powder bed and printed on; intricate internal tip cooling channels to reduce cracking; first set of hybrid blades with integrated cooling made, standard repair being converted; tip burn-off widens the gap to the ring segment; caption names SGT-600 blades |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the repair chain (scan, adapted build, LPBF on blades nested in the powder bed) and the integrated tip cooling; no dimension is public.
2. The cast blade is a NACA-thickness airfoil on a circular-arc camber line with two internal passages, kept up to a cut-down plane 30 mm above the model's base.
3. The printed tip adds 8 mm: a 2.4 mm cap, a squealer rim and a 0.8 mm chordwise channel inside the cap region, fed from both passages and venting through the cap and the trailing edge.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chord` | 48 mm | est.: turbine blade of a 25 MW class machine (S1's caption names the SGT-600) | +-15 |
| `tmax` | 0.24 ratio | est.: max thickness / chord near the tip | +-0.06 |
| `turning` | 60 deg | est.: rotor camber | +-15 |
| `te_thk` | 1 mm | est. | +-0.4 |
| `span_kept` | 30 mm | est.: cast blade height kept below the cut-down plane (the model starts there) | +-15 |
| `tip_h` | 8 mm | est.: height printed by HybridTech (burned-off tip plus cap and squealer) | +-4 |
| `wall` | 1.5 mm | est.: cast airfoil wall | +-0.5 |
| `cap` | 2.4 mm | est.: printed tip cap thickness | +-1 |
| `rim_t` | 1 mm | est.: squealer rim wall | +-0.4 |
| `rim_h` | 3 mm | est.: squealer rim height | +-1.5 |
| `chan_d` | 0.8 mm | est.: internal tip cooling channel ('intricate', S1) | +-0.3 |
| `vent_d` | 0.6 mm | est.: vents through the cap | +-0.3 |

## What the evidence pins down

- tips printed by LPBF directly on cast blades nested in the powder bed, after a blue-light scan of each tip, with the build adapted per blade (S1)
- new internal tip cooling channels to reduce cracking; first set made, standard repair being converted (S1)
- SGT-600-class blades (S1's caption)

## Still guessed

- every dimension
- which stage
- the cooling layout
- the alloy
- **Plausible, not from evidence:** 48 mm chord, 24% thick, 60 degree camber airfoil; 30 mm of cast span kept
- **Plausible, not from evidence:** 8 mm printed tip: 2.4 mm cap, 3 mm squealer rim 1 mm thick
- **Plausible, not from evidence:** a 0.8 mm channel along the camber line in the printed tip, fed from both cast passages, venting through three 0.6 mm cap holes and out at the trailing edge

## Model and FT-1

- Bounding box 42.1 × 28.9 × 38.0 mm, volume 8.4 cm³ (68.6 g in Ni-based (alloy not stated) by handbook density; 22.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.519x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.381 (up axis y, height 28.9 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.519 (up axis y, height 28.9 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.395 (up axis z, height 38.0 mm)
- Fine features: smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.311 mm at 0.519 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the top 11 mm (the printed tip and the cut-down plane, 42 x 29 mm) on T3 at full size; or the whole tip region at about 0.5x on D40

## Printing it on FT-1

The modeled tip region is about 42 x 29 x 38 mm. Its top 11 mm (the cut-down plane, the printed cap with the 0.8 mm channel
and the 1 mm squealer rim) fits T3 at full size; it is too wide for D40's 35.8 mm circle, where the whole region fits at about 0.5x. On FT-1 this tests printing a thin cooled cap and rim; the
HybridTech step of registering a print on an existing part would need a fixture holding a cast stub in the bed.
