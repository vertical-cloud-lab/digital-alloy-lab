# KSB printed condensate pump impeller for EAM's Göttingen CHP plant (reverse-engineered from fragments, 2020): reconstruction

Impeller of the turbine-condensate pump of a 1960s CHP plant: with no spares available, KSB re-modeled it from fragments of the old one and printed it, saving three quarters of the cost (S1).

Catalog row `ksb-eam-goettingen-condensate-pump-impellers` in [`../catalog.md`](../catalog.md). Process LPBF (laser beam on metal powder, KSB Pegnitz), material Steel (grade not stated). **Fidelity D**: S1 describes the pump, the reverse engineering and the redesign, and shows a photo of a printed impeller, but gives no dimension, vane count or alloy. The model is a plausible closed condensate-pump impeller.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ksb-eam-goettingen-condensate-pump-impellers.step`](ksb-eam-goettingen-condensate-pump-impellers.step), [`ksb-eam-goettingen-condensate-pump-impellers.stl`](ksb-eam-goettingen-condensate-pump-impellers.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [KSB SupremeServ and 3D printing for EAM Natur Energie GmbH](https://www.ksb.com/en-at/magazine/news-on-applications/ksb-supremeserv-and-3d-printing-for-eam-energie-gmbh) (KSB, 2025-07-24 (project 2020)) | copyrighted, cited only | 1967 Halberg vertical centrifugal pump for turbine condensate at HKW Göttingen; the two impellers no longer available were re-modeled in CAD from fragments, with vane curvature, vane count and outlet width redesigned to the nameplate duty; laser powder bed printing at KSB Pegnitz (TÜV-certified for PED parts); procurement in a few days; three quarters of the cost saved |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the pump, the reverse engineering from fragments and the redesigned vane curvature, vane count and outlet width; no dimensions.
2. The model uses this folder's closed-impeller generator (`_lib/impeller.py`): a 240 mm back shroud with hub, a conical front shroud with a wear-ring land, seven backward-swept vanes, a keyed bore and a balancing recess.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 240 mm | est.: impeller of a vertical condensate pump for a CHP plant (S1 gives no size) | +-60 |
| `eye` | 110 mm | est.: about 0.45 x OD for a low-NPSH condensate first stage | +-20 |
| `hub` | 70 mm | est. | +-12 |
| `bore` | 45 mm | est. | +-10 |
| `hub_len` | 60 mm | est. | +-15 |
| `b2` | 18 mm | est.: outlet width (S1: redesigned, value not given) | +-6 |
| `b1` | 42 mm | est.: inlet width | +-10 |
| `shroud_t` | 5 mm | est. | +-1.5 |
| `n_vanes` | 7 count | est. (S1: vane count redesigned, value not given) | +-2 |
| `vane_t` | 5 mm | est. | +-1.5 |
| `wrap` | 100 deg | est.: vane wrap angle (S1: curvature redesigned) | +-25 |
| `r_in` | 58 mm | est.: vane leading-edge radius | +-10 |
| `ring_od` | 130 mm | est.: front wear-ring land | +-15 |

## What the evidence pins down

- two impellers of a 1967 Halberg vertical condensate pump at HKW Göttingen, re-modeled from fragments, with vane curvature, vane count and outlet width redesigned to the nameplate duty (S1)
- laser powder bed printing at KSB Pegnitz; three quarters of the cost saved; procurement in a few days (S1)

## Still guessed

- every dimension
- the vane count and shape
- the alloy
- **Plausible, not from evidence:** 240 mm closed impeller with a 110 mm eye
- **Plausible, not from evidence:** seven backward-swept 5 mm vanes with 100 degrees of wrap
- **Plausible, not from evidence:** 18 mm outlet width, 5 mm shrouds, front wear-ring land, keyed 45 mm bore

## Model and FT-1

- Bounding box 239.9 × 239.9 × 84.8 mm, volume 819.7 cm³ (6434.8 g in Steel (grade not stated) by handbook density; 2188.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.149x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.13 (up axis z, height 84.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.149 (up axis z, height 84.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0867 (up axis z, height 84.8 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through the hub and one vane passage (104 x 47 mm) on T3; or a 0.15x scale model on D40

## Printing it on FT-1

The impeller is about 240 mm across, so on FT-1 it is a 0.15x model on D40 or a full-size slab on T3 through the hub, both shrouds
and a vane passage. The closed passages are what make printing worthwhile: they need no core and no casting pattern, which is why a
one-off spare for a 1967 pump was affordable.
