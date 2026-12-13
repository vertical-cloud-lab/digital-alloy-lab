# Airbus / ESA monolithic printed aluminum waveguide filter (plausible Ku-band WR-75, five cavities): reconstruction

Passive RF filter in a telecom satellite's payload: one printed piece replaces two machined halves plus screws and has half the mass. Interior walls are silver plated after printing.

Catalog row `airbus-esa-printed-aluminum-waveguide-filter` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: S1 gives no band, size or photo-scalable dimension; this is a plausible WR-75 iris-coupled filter of the type described (one piece, no fasteners).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`airbus-esa-printed-aluminum-waveguide-filter.step`](airbus-esa-printed-aluminum-waveguide-filter.step), [`airbus-esa-printed-aluminum-waveguide-filter.stl`](airbus-esa-printed-aluminum-waveguide-filter.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal 3D printed waveguides proven for telecom satellites](https://www.esa.int/Our_Activities/Space_Engineering_Technology/Metal_3D-printed_waveguides_proven_for_telecom_satellites) (ESA, 2017-08-21) | copyrighted, cited only (photo not used) | monolithic aluminum filter printed by Airbus (UK) on a 3D Systems machine in Belgium; mass cut by 50 %; three aluminum variants passed vibration, vacuum and temperature tests; the best was silver plated |
| S2 | [WR-75 rectangular waveguide, standard inner size 19.05 x 9.525 mm (EIA)](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard, n/a) | standard dimensions (cited only) | inner cross-section assumed for a Ku-band filter |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The ESA page names no band and gives no size, so the inner cross-section is assumed WR-75 (19.05 x 9.525 mm), the
   usual Ku-band guide; flanges assumed 38 mm square with four bolt holes.
2. Five rectangular cavities of 16.5 mm (half a guide wavelength at 12 GHz) separated by 2 mm iris walls whose windows
   narrow toward the middle (9.0, 6.5, 5.8, 5.8, 6.5, 9.0 mm), and 10 mm input and output guides.
3. 1.2 mm outer wall, a tuning-screw boss on each cavity, bolt flanges at both ends.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wr_a` | 19.05 mm | WR-75 inner width (standard); band of the real filter not stated (assumed Ku) | assumed |
| `wr_b` | 9.525 mm | WR-75 inner height (standard) | assumed |
| `n_cav` | 5 count | plausible order of a channel filter | unknown |
| `cav_len` | 16.5 mm | half a guide wavelength at 12 GHz in WR-75 (derived: lambda_g = 33.1 mm) | +-1.5 |
| `iris_thk` | 2 mm | plausible | +-0.5 |
| `iris_w` | 0 - | windows 9.0 / 6.5 / 5.8 / 5.8 / 6.5 / 9.0 mm, a typical Chebyshev pattern (plausible) | unknown |
| `end_guide` | 10 mm | plausible | +-3 |
| `wall` | 1.2 mm | plausible printed wall; real wall not published | +-0.4 |
| `flange` | 38 mm | assumed square flange for WR-75 (UBR120-like), 4 bolt holes | assumed |
| `flange_thk` | 4 mm | assumed | +-1 |

## What the evidence pins down

- the part is one piece in aluminum, printed by laser powder-bed fusion (S1)
- in WR-75 at 12 GHz a half-guide-wavelength cavity is 16.5 mm (cutoff 7.87 GHz, lambda_g = 33.1 mm)

## Still guessed

- band, guide size, order, iris pattern, wall thickness, flange and mount
- the silver plating (not modeled)
- **Plausible, not from evidence:** the band (Ku), the guide (WR-75), five cavities, iris windows, tuning bosses, flange size
- **Plausible, not from evidence:** everything except: aluminum, one monolithic piece, no fasteners, about half the mass of the machined version

## Model and FT-1

- Bounding box 122.5 × 38.0 × 38.0 mm, volume 20.1 cm³ (53.6 g in AlSi10Mg by handbook density; 53.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.289x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.289 (up axis y, height 38.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.279 (up axis z, height 38.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.162 (up axis z, height 38.0 mm)
- Fine features: smallest wall 0.347 mm at 0.289 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the middle three cavities (about 50 mm long), cut along the guide's mid-height, as a 5 mm slab on the T3 plate

## Printing it on FT-1

Whole filter is about 122 mm long, 38 mm across the flanges and 38 mm tall: it fits the T3 plate
(112 x 51 mm) lying along its length but not the 11 mm height, so print it in a rotated orientation only at about
0.3 scale (build height 11 mm: flange stack 38 mm becomes 11 mm). At 0.3 scale the WR-75 guide becomes 5.7 x 2.9 mm,
which would be an RF filter for about 40 GHz (frequency scales as 1/size), and irises 0.6 mm: at FT-1's limit.
Full-size option: a slab through the guide's mid-plane (a half-filter) 5 mm thick shows the iris geometry at 1:1 and
fits the T3 plate; it checks the iris wall resolution but is not an RF part. Aluminum as printed has about 5-10 um
Ra; real filters are silver plated or smoothed.
