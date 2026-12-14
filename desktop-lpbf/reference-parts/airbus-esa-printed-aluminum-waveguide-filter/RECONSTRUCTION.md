# Airbus / ESA monolithic printed aluminum waveguide filter (outline scaled from ESA's photo; interior plausible): reconstruction

Passive RF waveguide filter in a telecom satellite's payload: one printed piece replaces two machined halves plus screws and has half the mass (S1). It bolts into the waveguide run by its end flanges; interior walls are silver plated after printing.

Catalog row `airbus-esa-printed-aluminum-waveguide-filter` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity C**: the outline is scaled from ESA's photo of the printed filter beside a UK 2-pound coin (28.40 mm, S3, S4): length 130 mm (+-10 %), bar about 17 x 17 mm and flanges about 27 mm square and 7 mm thick (+-15-25 %, perspective); the band, guide size, cavity count and iris windows are not published and are drawn as a plausible WR-51 iris-coupled filter that fits inside the measured bar.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`airbus-esa-printed-aluminum-waveguide-filter.step`](airbus-esa-printed-aluminum-waveguide-filter.step), [`airbus-esa-printed-aluminum-waveguide-filter.stl`](airbus-esa-printed-aluminum-waveguide-filter.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal 3D printed waveguides proven for telecom satellites](https://www.esa.int/articles/metal-3d-printed-waveguides-proven-for-telecom-satellites) (ESA, 2017-08-21) | copyrighted, cited only | monolithic aluminum filter printed by Airbus (UK) on a 3D Systems machine in Belgium; mass cut by 50 %; three aluminum variants passed vibration, vacuum and temperature tests; the best was silver plated |
| S2 | [WR-51 and WR-75 rectangular waveguides, standard inner sizes (EIA)](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard, n/a) | standard dimensions (cited only) | WR-51 inner 12.954 x 6.477 mm, the standard guide that fits inside the measured bar |
| S3 | [3D-printed filter (photo on the S1 page: the printed filter beside a UK 2-pound coin)](https://media.esa.int/legacy/web/images/esa_multimedia/images/2017/08/3d-printed_filter/17117406-2-eng-GB/203201/image-thumb__203201__fit_large/3D-printed_filter~-~media--92aa2fb2--query.7ebd7726.webp) (ESA, 2017-08) | copyrighted, cited only (copy in the private cache) | straight square-section bar with a rectangular bolt flange at each end and an embossed part number; the coin gives the scale |
| S4 | [UK 2-pound coin specification (bimetallic, 28.40 mm diameter)](https://www.royalmint.com/discover/uk-coins/coin-design-and-specifications/two-pound-coin/) (The Royal Mint, n/a) | cited only | coin diameter 28.40 mm, the scale reference in S3 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Scale from ESA's photo on the S1 page (S3): the coin is a round bimetallic UK 2-pound coin (28.40 mm, S4), 119 px
   across, so 4.19 px/mm at its depth; its ellipse (104/119 px) puts the camera about 29 deg from straight down.
2. Flange face to flange face: 543 px after correcting the image-vertical component for the tilt, so 130 mm
   (+-10 %; the coin sits near the filter's mid-depth). Bar: top face 70-74 px wide and side face 35 px tall near
   the coin's depth, so about 17 x 17 mm. Flanges about 1.6x the bar (27 mm square) and 7 mm thick.
3. Interior (plausible): WR-51 (12.954 x 6.477 mm), the largest standard guide that fits the bar with 2 mm walls; at an
   assumed 19 GHz, cutoff 11.57 GHz and guide wavelength 19.9 mm give 9.95 mm half-wave
   cavities; 8 of them with 1.5 mm irises fill the body, with 18.5 mm input and output guides.
4. Eight tapped holes per flange (about eight are seen around the far flange in S3).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `coin` | 28.4 mm | S4 (UK 2-pound coin diameter; round, bimetallic, 'TWO POUNDS' on the ring in S3) | exact |
| `length` | 130 mm | S3 photo scaled from the coin: flange face to flange face 543 px after tilt correction | +-13 |
| `bar_w` | 17 mm | S3 photo scaled from the coin: top face of the bar near the coin's depth, 70-74 px | +-3 |
| `bar_h` | 17 mm | S3 photo scaled from the coin: side face 35 px at about 29 deg view (projection 0.485) | +-4 |
| `flange` | 27 mm | S3 photo: flange about 1.6x the bar in the same view, drawn square | +-4 |
| `flange_thk` | 7 mm | S3 photo: flange top face about 31 px along the axis | +-2 |
| `wr_a` | 12.954 mm | S2: WR-51 inner width; the real filter's band is not stated (WR-51 is the largest standard guide that fits the measured bar with walls of 2 mm) | assumed |
| `wr_b` | 6.477 mm | S2: WR-51 inner height | assumed |
| `f0` | 19 GHz | assumed center frequency for WR-51 (Ka-band downlink range) | assumed |
| `n_cav` | 8 count | plausible: fills the scaled body length with half-wave cavities | unknown |
| `iris_thk` | 1.5 mm | plausible | +-0.5 |
| `hole_d` | 2.5 mm | plausible tapped holes (eight seen around the far flange in S3, approximate) | +-0.5 |

## What the evidence pins down

- one straight monolithic aluminum bar with an integral bolt flange at each end, no tuning screws or bosses on the outside (S3 photo); about 130 mm long, 17 mm square (scaled from the coin, S3, S4)
- printed by Airbus (UK) on a 3D Systems machine in Belgium; half the mass of the two-part machined filter; the best variant was silver plated (S1)

## Still guessed

- band and guide size, filter order and irises, wall thickness, flange pattern
- **Plausible, not from evidence:** the interior: guide (WR-51), center frequency, eight half-wave cavities, iris windows and thickness
- **Plausible, not from evidence:** flange hole count, size and positions; the embossed part number on the bar is not drawn

## Model and FT-1

- Bounding box 130.0 × 27.0 × 27.0 mm, volume 33.0 cm³ (88.0 g in AlSi10Mg by handbook density; 88.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.407x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.407 (up axis y, height 27.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.27 (up axis y, height 27.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.157 (up axis y, height 27.0 mm)
- Fine features: none flagged
- Full-size section that fits: the middle four cavities (about 50 mm long), cut at the guide's mid-height, as a 5 mm slab on the T3 plate

## Printing it on FT-1

The filter is about 130 mm long with 27 mm square flanges: too long for FT-1's beds at full size. A full-size
slab through the guide's mid-plane (5 mm thick, about 50 mm of the middle cavities) fits the T3 plate (112 x 51 mm,
11 mm builds) and shows the 1.5 mm iris walls and 4-7 mm windows at 1:1; it checks iris resolution, not RF
performance. As-printed aluminum is rough (about 5-10 um Ra); flight filters are silver plated or smoothed.
