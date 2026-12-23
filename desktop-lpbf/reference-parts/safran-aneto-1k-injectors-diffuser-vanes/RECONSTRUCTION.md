# Safran Aneto-1K gyratory-combustor fuel injector (3D-printed; drawn by analogy with the Arrano injector): reconstruction

Fuel injector of the Aneto-1K turboshaft's gyratory (spinning-flame) reverse-flow annular combustion chamber, part of Safran's Tech 3000 technology set (S1); the Aneto-1K powers the Leonardo AW189K. Safran also prints internal parts of the engine's diffuser vanes, which are not described publicly and are not drawn here.

Catalog row `safran-aneto-1k-injectors-diffuser-vanes` in [`../catalog.md`](../catalog.md). Process LPBF (process not named by Safran), material IN625. **Fidelity D**: no image or dimension of any Aneto printed part is public; the injector copies the topology of Safran's printed spinning-flame injector (S2 Fig. 10, same combustor concept) at an estimated 1.3x scale; the diffuser-vane internals are not drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`safran-aneto-1k-injectors-diffuser-vanes.step`](safran-aneto-1k-injectors-diffuser-vanes.step), [`safran-aneto-1k-injectors-diffuser-vanes.stl`](safran-aneto-1k-injectors-diffuser-vanes.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Safran uses 3D printed parts in new 3000 shp Aneto helicopter engine](https://3dprintingindustry.com/news/safran-use-3d-printed-parts-new-3000-shaft-horse-power-helicopter-engine-122274/) (3D Printing Industry, 2017-10-05) | copyrighted, cited only | Tech 3000 parts: 'gyratory' combustion chamber with 3D-printed injectors in heat-resistant alloy, new inlet guide-vane system, diffuser vanes with 3D-printed internal components; 25 % better power-to-weight |
| S2 | [The Safran Helicopter Engine Spinning Flame Combustor Concept to Meet Customer Needs](https://dspace-erf.nlr.nl/server/api/core/bitstreams/af0d0c39-2cde-40ad-9cdf-3193f03e8251/content) (Safran Helicopter Engines, 42nd European Rotorcraft Forum, Lille, 2016) | copyrighted, cited only | Fig. 10 photo of an AM spinning-flame injector (two-bolt flange, tube with windows, dome with a tilted atomizer face); dual-circuit injectors, tangential fuel and air injection |
| S3 | [Safran Aneto](https://en.wikipedia.org/wiki/Safran_Aneto) (Wikipedia (citing Aviation Week 2017-10-03 and EASA TCDS E.009), 2026) | CC BY-SA 4.0 (text) | AM parts in the gyratory combustion chamber and the inlet guide vane system; engine layout (axial + centrifugal compressor, reverse-flow annular combustor) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. No geometry of the Aneto-1K's printed parts is public (S1, S3; Safran's Aneto page refused the research agent).
2. The Aneto uses the same spinning-flame combustor concept as the Arrano (S1, S2), so the injector copies the
   printed spinning-flame injector in S2 Fig. 10 (see the safran-arrano-fuel-injector-nozzle reconstruction).
3. Scale 1.3x the Arrano injector: the engine passes about 2.2x the air (1.8 MW against 0.85 MW), and the
   injector's linear size is taken to grow with the square root of that at a similar injector count (est.).
4. A second, 1.2 mm bore stands for the start circuit S2 says is merged into each main injector.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `scale_vs_arrano` | 1.3 - | est.: Aneto-1K about 1.8 MW against the Arrano's 0.85 MW; injector size taken to grow with the square root of the air flow at a similar injector count | +-25 % |
| `tube_od` | 36.1 mm | S2 Fig. 10 shape (Arrano injector, 27.8 mm est.) x the scale | +-35 % |
| `tube_wall` | 1.8 mm | est. | +-0.6 |
| `height` | 68 mm | S2 Fig. 10 proportions x the scale | +-35 % |
| `flange_len` | 77 mm | S2 Fig. 10 proportions x the scale | +-35 % |
| `flange_w` | 33.8 mm | est. | +-35 % |
| `flange_t` | 4 mm | est. | +-1 |
| `bolt_hole` | 6.4 mm | est.: M6 clearance (scaled from the Arrano's assumed M5) | +-1 |
| `bolt_spacing` | 57.2 mm | S2 Fig. 10 proportions x the scale | +-35 % |
| `window_count` | 4 count | S2 Fig. 10 (Arrano injector), two visible | +-1 |
| `window_h` | 15 mm | S2 Fig. 10 proportions x the scale | +-35 % |
| `window_w` | 15.6 mm | S2 Fig. 10 proportions x the scale | +-35 % |
| `window_z` | 29.2 mm | S2 Fig. 10 proportions x the scale | +-35 % |
| `face_tilt` | 40 deg | S2 Fig. 10 (tangential injection) | +-10 deg |
| `face_dia` | 25.4 mm | S2 Fig. 10 proportions x the scale | +-35 % |
| `atomizer_boss` | 12.3 mm | S2 Fig. 10 proportions x the scale | +-35 % |
| `air_annulus_od` | 19.5 mm | S2 Fig. 10 proportions x the scale | +-35 % |
| `fuel_stem` | 7 mm | plausible | unknown |
| `fuel_bore` | 2 mm | plausible | unknown |
| `start_bore` | 1.2 mm | plausible: second (start) fuel circuit; S2 says the injectors are dual-circuit | unknown |
| `orifice` | 1 mm | plausible | unknown |

## What the evidence pins down

- the Aneto-1K's gyratory combustion chamber has 3D-printed injectors (S1, S3)
- spinning-flame injectors are dual-circuit and inject fuel and air tangentially (S2)

## Still guessed

- everything dimensional
- injector count
- the 'diffuser vanes with 3D-printed internal components' (S1): neither the diffuser type nor the printed parts are described anywhere public
- **Plausible, not from evidence:** the whole shape (by analogy with the Arrano injector in S2 Fig. 10)
- **Plausible, not from evidence:** the 1.3x scale
- **Plausible, not from evidence:** the dual fuel circuit (S2: start injectors merged into the mains) drawn as a second bore
- **Plausible, not from evidence:** material IN625 (S1: 'heat resistant materials')

## Model and FT-1

- Bounding box 77.0 × 36.7 × 68.3 mm, volume 26.7 cm³ (225.4 g in IN625 by handbook density; 71.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.399x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.305 (up axis y, height 36.1 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.399 (up axis y, height 36.1 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.232 (up axis y, height 36.1 mm)
- Fine features: smallest wall 0.16 mm at 0.399 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.399 mm at 0.399 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the dome with its tilted face (36 mm across, top 15 mm) on the D40 plate

## Printing it on FT-1

At about 77 x 36 x 68 mm the injector is too big for FT-1 whole; the 15 mm dome cap (36 mm across) just fits the
D40 plate's 35.8 mm usable diameter if trimmed to 35 mm, or print it at 0.95x. It is a topology study only: no
Aneto dimension is public.
