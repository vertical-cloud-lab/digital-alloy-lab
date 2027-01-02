# Huisman's first WAAM offshore crane hook: a two-horn prototype that passed an 80 t load test (2018): reconstruction

Load-bearing hook for Huisman's offshore cranes; the first WAAM crane hook, made with RAMLAB and load tested to 80 t before the 36 t hook installed on OOS Serooskerke in 2019 (S1, S2).

Catalog row `huisman-waam-offshore-crane-hook-80t-prototype` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), material HSLA steel. **Fidelity D**: the outline (two horns, T-shaped body, round shank) is traced from S1's photo of the hook in its load-test rig, but no dimension is published and nothing in the photo has a known size; the scale comes from taking the nut on the shank as M64.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `huisman-waam-offshore-crane-hook-80t-prototype.step` and `huisman-waam-offshore-crane-hook-80t-prototype.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Huisman applies 3D printing technique to crane hook](https://offshore-mag.com/articles/2018/01/huisman-applies-3d-printing-technique-to-crane-hook.html) (Offshore magazine, 2018-01-16) | copyrighted, cited only | 'the world's first 3D printed offshore crane hook', which 'has passed its 80-metric ton load test'; its photo ('Huisman 3D printed offshore crane hook', 600 x 800 px) shows the hook upside down in a load-test rig, pulled by two round-bar slings through its horns, with the shank held by a yoke and a nut: a two-horn hook with a T-shaped body, printed as a flat profile (its front face shows contour-parallel weld beads). Every proportion is traced from this photo; the text's 'large four-prong hook, with a printed weight close to 1,000 kg' is a different hook, the consortium's hollow hook (cataloged separately) |
| S2 | [Huisman installs first 3D printed crane hook on offshore vessel](https://3dprintingindustry.com/news/huisman-installs-first-3d-printed-crane-hook-on-offshore-vessel-155154/) (3D Printing Industry, 2019-05-09) | copyrighted, cited only | 'a smaller 10 ton prototype version of its WAAM 3D printed hook, managing to take a load of 80 tons' (January 2018); photo of a hollow prong's cross-section from 'one of the prototype WAAM hooks' (not this one) |
| S3 | [Huisman and RAMLAB initiate consortium to produce world's heaviest 3D printed steel crane hook](https://jpt.spe.org/huisman-and-ramlab-initiate-consortium-produce-worlds-heaviest-3d-printed-steel-crane-hook) (JPT / SPE, 2018-06-10) | copyrighted, cited only | 'successfully load-tested a 3D-printed offshore crane hook with an SWL of 80 metric tons' (S2 says a 10 t hook took 80 t); the rendering there is of the consortium's later hollow hook |
| S4 | [Possible applications of additive manufacturing technologies in shipbuilding: a review (Ziolkowski and Dyl), Machines 8(4):84](https://doi.org/10.3390/machines8040084) (MDPI, 2020-11-27) | CC BY 4.0 | section 4.1: a RAMLAB hook for Huisman with 'four arms with a span of 1 m' and a weight of 1 t, hollow inside: the four-prong consortium hook, not this one (used only to tell the two apart) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The outline was read from S1's photo on a 10 px grid at 4x zoom and drawn as splines through 22 points per side (outer contour, horn tip, inner contour through the saddle), mirrored about the center line. The flat profile is extruded 90 mm, and a revolved round shank with a threaded end is joined on. Photo pixels become millimeters at 2.0 mm/px, from the nut assumed to be M64.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `px` | 2 mm/px | est.: mm per photo pixel, from the nut on the shank taken as M64 (95 mm across flats; it spans about 50 px seen across two faces), a common thread for hooks of this size | +-30 % |
| `span` | 426 mm | S1 photo: 213 px across the horns, times px | +-30 % |
| `tip_rise` | 246 mm | S1 photo: 123 px from the body's flat edge to the horn tips, times px | +-30 % |
| `saddle` | 114 mm | S1 photo: 57 px from the body's flat edge to the saddle (the inner contour's nearest point), times px | +-30 % |
| `mouth` | 84 mm | S1 photo: about 42 px from a horn's inner edge to the shank, times px (drawn, not set) | +-30 % |
| `shank_d` | 82 mm | S1 photo: 41 px, times px | +-30 % |
| `shank_top` | 464 mm | est.: the shank is visible to 179 px from the body's flat edge, where it enters the rig's yoke; it is drawn to 232 px, where the washer and nut begin | +-30 % |
| `thread_d` | 64 mm | est.: M64, the nut assumed for the scale | +-30 % |
| `thread_top` | 556 mm | S1 photo: the nut's far face, 278 px from the body's flat edge, times px | +-30 % |
| `depth` | 90 mm | est.: thickness of the flat profile (the photo shows only its front face); a little more than the shank | +-30 % |

## What the evidence pins down

- the first WAAM offshore crane hook, which passed an 80 t load test and its quality checks (S1, January 2018; S3)
- two horns curling back toward a round shank on a T-shaped body, printed as a flat profile (S1 photo)
- every proportion: span, tip rise, saddle height, mouth and shank width (S1 photo)
- rating: a 10 t prototype (S2); S3 gives an SWL of 80 t

## Still guessed

- the absolute size
- the profile thickness
- the shank's length and thread
- the steel grade (S1: high grade tensile steel)
- **Plausible, not from evidence:** the overall size (about 0.43 m across the horns), from the assumed M64 nut
- **Plausible, not from evidence:** the profile's 90 mm thickness, which the photo does not show
- **Plausible, not from evidence:** the shank above the rig's yoke and its threaded end
- **Plausible, not from evidence:** a flat, as-printed profile with square edges (the beads are not modeled)
- **Plausible, not from evidence:** solid section (S2's hollow prong is from another prototype)

## Model and FT-1

- Bounding box 426.3 × 90.0 × 556.0 mm, volume 7861.8 cm³ (61715.3 g in HSLA steel by handbook density; 20991.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.115x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.115 (up axis y, height 90.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0607 (up axis y, height 90.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0353 (up axis y, height 90.0 mm)
- Fine features: none flagged
- Full-size section that fits: a slab through the saddle and one horn shows the horn's taper from about 90 mm to its tip

## Printing it on FT-1

Full size is about 0.43 x 0.09 x 0.56 m. The flat profile prints well lying on its face: on FT-1 print the whole hook scaled to fit T3 as a shape demonstrator.

## Notes

S1 names the load-tested device 'the world's first 3D printed offshore crane hook' and shows it in the rig; in the same text Huisman says it also prints 'a large four-prong hook, with a printed weight close to 1,000 kg', which a 2020 review gives as four arms spanning 1 m and 1 t (S4). It matches the consortium's hollow hook (SWL 325 t, over 1 x 1 m, almost 1,000 kg), a separate row; earlier versions of this model merged the two and drew it. The rating differs between sources: 10 t (S2) or an SWL of 80 t (S3). The scale rests on the nut being M64, a size for a hook of about 10 t; if the SWL was 80 t, the hook is larger than drawn. The later 36 t hook is a separate row too.
