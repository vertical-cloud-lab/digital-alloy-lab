# DIII-D helicon antenna: printed Inconel stripline inner-conductor section (copper plated), typical-part stand-in: reconstruction

RF feed conductor of DIII-D's 476 MHz helicon antenna, printed in Inconel and copper plated.

Catalog row `diii-d-helicon-am-inconel-stripline-inner-conductor` in [`../catalog.md`](../catalog.md). Process metal AM (process not stated), material IN718. **Fidelity D**: no dimension of the printed sections is published; the stand-in follows S1's stated topology (a flat inner conductor that splits, carried by quarter-wave shorted stubs, 157 mm at 476 MHz); every other number is estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `diii-d-helicon-am-inconel-stripline-inner-conductor.step` and `diii-d-helicon-am-inconel-stripline-inner-conductor.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The high-power helicon program at DIII-D: gearing up for first experiments (Nucl. Fusion 61, 116034)](https://doi.org/10.1088/1741-4326/ac25c0) (General Atomics and partners, 2021) | copyrighted, cited only (DOE accepted manuscript on OSTI) | sec. 2.2: in-vessel striplines, 25 ohm input, four equal outputs (0-pi-0-pi), quarter-wave shorted stubs carry the inner conductor; sections of the inner conductor printed in Inconel and copper plated; fig. 8 photo |
| S2 | [The High-Power Helicon Program at DIII-D: Gearing Up for First Experiments (28th IAEA FEC)](https://conferences.iaea.org/event/214/contributions/17147/) (General Atomics and partners, 2021) | copyrighted, cited only | antenna installed February 2020 with striplines at both ends; Inconel and steel |
| S3 | [High-power helicon system commissioning and conditioning progress on DIII-D (AIP Conf. Proc.)](https://doi.org/10.1063/5.0162682) (General Atomics and partners, 2023) | copyrighted, cited only | 2021 conditioning; multipactor heated feedthroughs and striplines; over 0.3 MW coupled |
| S4 | [First high-power helicon results from DIII-D (Nucl. Fusion)](https://doi.org/10.1088/1741-4326/ad78e8) (General Atomics and partners, 2024) | see publisher | over 0.6 MW coupled, core electron heating |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 25 x 4 mm flat conductor runs 90 mm to a Y split into two 80 mm branches 70 mm apart; a 157 mm quarter-wave stub drops from the split to a bolted foot. Stand-in geometry only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `strip_w` | 25 mm | est.: flat inner conductor of a low-impedance stripline | +-10 |
| `strip_t` | 4 mm | est. | +-2 |
| `in_len` | 90 mm | est.: input leg before the split | +-40 |
| `branch_len` | 80 mm | est.: each branch after the split | +-40 |
| `branch_sep` | 70 mm | est.: branch spacing | +-30 |
| `stub_len` | 157 mm | calc.: quarter wavelength at 476 MHz in vacuum (c / 4f); S1: the stubs are a quarter wavelength long | +-10 |
| `stub_w` | 20 mm | est. | +-8 |
| `foot` | 30 mm | est.: shorted end of the stub, bolted to the ground plane | +-10 |
| `hole` | 6.5 mm | est.: M6 clearance | +-1 |

## What the evidence pins down

- sections of the in-vessel stripline inner conductor printed in Inconel and copper plated (S1)
- 25 ohm input, four equal outputs, quarter-wave shorted stubs (S1)
- installed February 2020; over 0.6 MW coupled by 2024 (S2, S4)

## Still guessed

- which sections were printed
- all dimensions and the 3D routing along the vessel wall
- **Plausible, not from evidence:** a Y split of a 25 x 4 mm flat conductor
- **Plausible, not from evidence:** one stub at the split with a bolted foot
- **Plausible, not from evidence:** bolt holes at the ends
- **Plausible, not from evidence:** Inconel 718 (S1 says Inconel; grade not stated)

## Model and FT-1

- Bounding box 199.0 × 102.9 × 161.0 mm, volume 43.8 cm³ (358.8 g in IN718 by handbook density; 117.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.146x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.107 (up axis y, height 102.92 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.146 (up axis y, height 102.92 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0932 (up axis z, height 161.0 mm)
- Fine features: none flagged
- Full-size section that fits: the split region, flat

## Printing it on FT-1

Print a full-size piece of the split (about 100 x 45 mm, 4 mm thick) flat on T3; it checks thin flat conductors and the branch fillets, nothing specific to the real part.
