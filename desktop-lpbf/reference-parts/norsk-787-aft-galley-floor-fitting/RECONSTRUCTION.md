# 787 aft galley floor fitting, about 33 cm (diagonal strut fitting with clevis ends): reconstruction

787 aft galley floor fitting: ties the galley floor to the airframe and carries structural loads; one of Norsk Titanium's first serial RPD parts for Boeing.

Catalog row `norsk-787-aft-galley-floor-fitting` in [`../catalog.md`](../catalog.md). Process DED-wire-plasma, material Ti-6Al-4V. **Fidelity C**: the length (about 33 cm) is stated in S1; the section and ends are plausible. A second source calls it a galley floor diagonal fitting, so a clevis-ended web strut is drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`norsk-787-aft-galley-floor-fitting.step`](norsk-787-aft-galley-floor-fitting.step), [`norsk-787-aft-galley-floor-fitting.stl`](norsk-787-aft-galley-floor-fitting.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Making 3D printed parts for Boeing 787s](https://aerospaceamerica.aiaa.org/departments/making-3d-printed-parts-for-boeing-787s/) (Aerospace America (AIAA), 2018-08-31) | copyrighted, cited only | context and stated facts only; no image committed |
| S2 | [Norsk Titanium to deliver FAA-approved 3D printed structural titanium components to Boeing](https://3dprint.com/170652/norsk-titanium-boeing-aircraft/) (3DPrint.com, 2017-04-10) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 330 mm I-section strut (45 mm web, 22 mm flange) with clevis lugs (38 mm OD, 16 mm bore) at both ends, built about the stated 33 cm length. The 1.6 mm wire diameter indicates the preform has 3 to 5 mm-wide beads, not LPBF resolution.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 330 mm | S1 (stated, about 33 cm) | +-10 mm |
| `web_h` | 45 mm | est.: plausible, no published value | +-40 % |
| `web_t` | 6 mm | est.: plausible, no published value | +-50 % |
| `flange_w` | 22 mm | est.: plausible, no published value | +-40 % |
| `flange_t` | 6 mm | est.: plausible, no published value | +-50 % |
| `lug_od` | 38 mm | est.: plausible, no published value | +-30 % |
| `lug_t` | 14 mm | est.: plausible, no published value | +-40 % |
| `lug_bore` | 16 mm | est.: plausible, no published value | +-30 % |
| `lug_gap` | 26 mm | est.: plausible, no published value | +-40 % |

## What the evidence pins down

- length about 33 cm (stated); RPD with 1.6 mm Ti-6Al-4V wire, made in Oslo and Plattsburgh (S1); the ResearchGate paper calls it a 787-9 galley diagonal fitting

## Still guessed

- every dimension but the length
- **Plausible, not from evidence:** section, lug size and end form
- **Plausible, not from evidence:** web pierced lightening pockets are not drawn

## Model and FT-1

- Bounding box 330.0 × 54.1 × 45.0 mm, volume 201.5 cm³ (892.9 g in Ti-6Al-4V by handbook density; 538.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.244x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.244 (up axis z, height 45.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.108 (up axis y, height 54.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.063 (up axis y, height 54.0 mm)
- Fine features: none flagged
- Full-size section that fits: an end clevis pair (two 14 mm leaves, 38 mm OD, 16 mm bore) at full size on T3, 11 mm tall when printed lying on a leaf

## Printing it on FT-1

At 330 mm long the strut needs a scale of about 0.24 on T3 (the 45 mm web height must also fit 11 mm), where the 6 mm webs become 1.5 mm. Print a single clevis leaf (38 mm OD, 14 mm thick, 16 mm bore) at full size on a plate whose height is 14 mm (D40, 15 mm builds), or on T3 as a 11 mm-thick slice.
