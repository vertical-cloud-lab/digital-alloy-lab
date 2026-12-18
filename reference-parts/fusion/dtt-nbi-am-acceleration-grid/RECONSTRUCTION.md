# 5 x 17-beamlet LPBF CuCrZr acceleration-grid prototype for the DTT neutral beam injector: reconstruction

Water-cooled copper-alloy grid that accelerates the negative-ion beamlets in a neutral beam injector.

Catalog row `dtt-nbi-am-acceleration-grid` in [`../catalog.md`](../catalog.md). Process LPBF, material CuCrZr. **Fidelity C**: the 13 mm apertures and the 15 mm thickness are stated (S2 fig. 10, S1); the plate, pitches and lugs are scaled from the photo in S2 fig. 1 against the apertures; the channel follows its CT slice.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `dtt-nbi-am-acceleration-grid.step` and `dtt-nbi-am-acceleration-grid.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Implementation of the additive manufacturing for metals approach: the production of the acceleration grids for the DTT neutral beam injector (IPAC 2023, TUPM018)](https://doi.org/10.18429/JACoW-IPAC2023-TUPM018) (Consorzio RFX, INFN Padova and partners, 2023) | CC BY 4.0 (JACoW); cited only | AMCM 4K (450 x 450 x 1000 mm build) printed a 5 x 17-beamlet CuCrZr prototype, fully machined; CT showed the internal channels formed; full grid 810 x 860 mm as four 440 x 840 mm elements; grids thickened from 11 to 15 mm so the thinnest wall at the cooling inlets and outlets grows from 1.5 to 3 mm; spherical faces; conformal cooling channels |
| S2 | [The implementation of the metal additive manufacturing for the DTT experiment: NBI and ECRH components (Fusion Eng. Des. 115238)](https://doi.org/10.1016/j.fusengdes.2025.115238) (Consorzio RFX and partners, 2025) | copyrighted, cited only | figures read from the publisher's image files (text not read): fig. 1 photo of the printed 5 x 17-beamlet plate with eight lugs on each long edge and a CT slice of wavy channels wrapped round every other aperture column; fig. 10 aperture drawing: 13 mm diameter, grid 7.5 + 7.5 mm thick, one half straight and one tapered; figs. 2-3 straight and 'duned' channel samples |
| S3 | [Laser powder bed fusion of CuCrZr for nuclear fusion acceleration components (IPAC 2023, THPM024)](https://doi.org/10.18429/jacow-ipac2023-thpm024) (INFN Padova, Consorzio RFX, University of Padova, 2023) | CC BY 4.0 (JACoW); cited only | EOS M280, 400 W fiber laser, N2; >99 % dense; 550 C / 60 min age: 165 HV0.3, ~320 W/(m K); fig. 3 an earlier reduced 'Hyperlens' grid with tube stubs |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 347 x 168 x 15 mm CuCrZr plate scaled from the photo in S2 fig. 1, with 5 rows of 17 apertures (13 mm straight through the front 7.5 mm, flaring to 15 mm at the back) at 19.0 x 17.7 mm pitch. A 2 x 3 mm channel is wrapped round each aperture of every other column with a 1 mm wall; the rings overlap into one wavy band per column, as in the CT slice, and each band runs on to both long edges and up into a 6 mm hole in a lug. 1 mm grooves frame each aperture's square cell on the front face, and two corner tabs carry the alignment marks.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ap_d` | 13 mm | S2 fig. 10: aperture diameter 13 mm | +-0 |
| `t` | 15 mm | S1: grids thickened from 11 to 15 mm; S2 fig. 10: 7.5 + 7.5 mm (that this prototype is 15 mm thick is est.) | +-0 |
| `taper_d` | 15 mm | est.: back-face diameter of the tapered half (S2 fig. 10 shows one half straight, one flared) | +-2 |
| `nx` | 17 count | S1, S2 fig. 1: 17 beamlet columns | +-0 |
| `ny` | 5 count | S1, S2 fig. 1: 5 beamlet rows | +-0 |
| `px` | 19 mm | est.: column pitch, scaled from S2 fig. 1 against the 13 mm apertures (94 px pitch, 64.5 px holes) | +-1 |
| `py` | 17.7 mm | est.: row pitch, scaled the same way (88 px) | +-1.5 |
| `w` | 347 mm | est.: plate width, scaled from S2 fig. 1 (1720 px) | +-15 |
| `h` | 168 mm | est.: plate height without the lugs, scaled from S2 fig. 1 (832 px) | +-10 |
| `lug_w` | 14 mm | est.: lug width, scaled from S2 fig. 1 | +-2 |
| `lug_l` | 14 mm | est.: lug length beyond the plate edge, scaled from S2 fig. 1 | +-2 |
| `lug_hole` | 6 mm | est.: water connection hole in each lug | +-2 |
| `ch_w` | 2 mm | est.: radial width of the channel wrapped round each aperture (CT slice in S2 fig. 1) | +-1 |
| `ch_h` | 3 mm | est.: channel height | +-1 |
| `ch_wall` | 1 mm | est.: wall between aperture and channel | +-0.5 |
| `groove` | 1 mm | est.: width and depth of the grooves that frame each aperture's square cell on the front face | +-0.5 |

## What the evidence pins down

- 5 x 17 beamlets, printed in CuCrZr on an AMCM 4K and fully machined; CT confirmed the internal channels (S1, S2 fig. 1)
- 13 mm apertures, grid 7.5 + 7.5 mm thick, one half straight and one tapered (S2 fig. 10)
- full grids are 810 x 860 mm, printed as four 440 x 840 mm elements (S1)
- the earlier reduced 'Hyperlens' prototype was printed on an EOS M280, > 99 % dense, 165 HV0.3 and ~320 W/(m K) after a 550 C / 60 min age (S3)

## Still guessed

- the plate's exact size and the pitches (scaled, about 5 %)
- the channel cross-section and depth
- what the lug holes connect to
- the aperture offsets that steer each beamlet (S2 fig. 10 gives angles of 0.105 and 0.19 degrees)
- **Plausible, not from evidence:** a flat 347 x 168 x 15 mm plate (the full grid's faces are spherical; the prototype looks flat)
- **Plausible, not from evidence:** eight lugs on each long edge, one per channel, each with a 6 mm water hole
- **Plausible, not from evidence:** the channels as 2 x 3 mm annuli wrapped round the apertures of every other column, merging into one wavy band per column
- **Plausible, not from evidence:** the tapered back half flaring to 15 mm
- **Plausible, not from evidence:** 1 mm grooves framing each aperture's cell

## Model and FT-1

- Bounding box 347.0 × 196.0 × 15.0 mm, volume 711.4 cm³ (6324.5 g in CuCrZr by handbook density; 1899.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.24x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.24 (up axis z, height 15.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0921 (up axis z, height 15.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0599 (up axis y, height 196.0 mm)
- Fine features: smallest wall 0.24 mm at 0.24 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.48 mm at 0.24 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: one wet column, 24 x 90 mm, the front 11 mm

## Printing it on FT-1

Does not fit FT-1 whole (347 x 196 mm with lugs). Two full-size pieces are cut (print/): one wet column with its five apertures and the wavy channel, the front 11 mm on T3, and one aperture cell at the full 15 mm thickness on the 40 mm plate; the channels are open at the cut faces for flushing.
