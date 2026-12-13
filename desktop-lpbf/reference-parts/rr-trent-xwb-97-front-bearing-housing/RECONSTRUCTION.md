# Rolls-Royce Trent XWB-97 front bearing housing (envelope with 48 aerofoils): reconstruction

Front bearing housing of the Trent XWB-97 (A350-1000): 48 aerofoils carry the load from the front bearing out through the airflow to the case; the largest AM part flown on a Rolls-Royce engine at the time (S1).

Catalog row `rr-trent-xwb-97-front-bearing-housing` in [`../catalog.md`](../catalog.md). Process EBM, material titanium (Ti-6Al-4V not confirmed). **Fidelity D**: outer diameter, depth and aerofoil count are stated (S1), but the ring, hub and aerofoil sizes are plausible; no drawing or scaled photo is committed. B for the envelope, D for the rest.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rr-trent-xwb-97-front-bearing-housing.step`](rr-trent-xwb-97-front-bearing-housing.step), [`rr-trent-xwb-97-front-bearing-housing.stl`](rr-trent-xwb-97-front-bearing-housing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Rolls-Royce to fly largest 3D printed part ever flown](https://3dprintingindustry.com/news/rolls-royce-to-fly-largest-3d-printed-part-ever-flown-42795/) (3D Printing Industry, 2015-02-19) | copyrighted, cited only | 1.5 m across, 0.5 m thick, 48 aerofoils (stated); photo (not committed) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Outer diameter, depth and the 48 aerofoils are stated in S1. Ring and hub proportions and the lens-shaped aerofoil sections are plausible stand-ins (grade D); copyrighted photos are not committed.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ring_od` | 1500 mm | S1 (stated 1.5 m across) | +-50 mm |
| `depth` | 500 mm | S1 (stated 0.5 m thick) — taken as the axial depth of the whole housing, hub included | +-25 mm |
| `n_aerofoils` | 48 count | S1 (stated 48 aerofoils) | exact |
| `ring_wall` | 12 mm | est.: plausible for this part type, not published | +-5 mm |
| `ring_len` | 300 mm | est.: plausible for this part type, not published — outer ring shorter than the hub's full 500 mm depth | +-100 mm |
| `hub_od` | 520 mm | est.: plausible for this part type, not published | +-100 mm |
| `hub_wall` | 10 mm | est.: plausible for this part type, not published | +-5 mm |
| `chord` | 140 mm | est.: plausible for this part type, not published | +-60 mm |
| `thk` | 16 mm | est.: plausible for this part type, not published | +-6 mm |

## What the evidence pins down

- 1.5 m outer diameter, 0.5 m depth, 48 aerofoils (stated)

## Still guessed

- hub and ring dimensions
- aerofoil sections
- bosses, flanges, oil and service passages
- **Plausible, not from evidence:** hub diameter, ring length and wall thicknesses
- **Plausible, not from evidence:** hollow aerofoils (2.5 mm wall), chord, thickness and lens section (the real ones are cambered and may vary in section)

## Model and FT-1

- Bounding box 1510.9 × 1500.0 × 503.6 mm, volume 37833.2 cm³ (None g in titanium (Ti-6Al-4V not confirmed) by handbook density; 101014.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0239x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.022 (up axis z, height 500.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0239 (up axis z, height 500.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0139 (up axis z, height 500.0 mm)
- Fine features: smallest wall 0.0598 mm at 0.0239 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a single aerofoil with 15 mm of hub and ring wall on the T3 plate at full size

## Printing it on FT-1

At 1.5 m across the housing is about 70x beyond FT-1's plate; a whole-part model would need a scale of about 0.03. Print one aerofoil (22 mm x 180 mm chord, shortened) with stubs of the hub and ring walls at full size.
