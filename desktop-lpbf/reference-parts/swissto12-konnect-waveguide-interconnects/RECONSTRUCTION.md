# SWISSto12 KONNECT VHTS waveguide interconnect module (plausible four-run WR-42 module with common flanges and bracket): reconstruction

Waveguide routing module in the Ka-band payload of Eutelsat KONNECT VHTS (Thales Alenia Space Spacebus Neo): one printed and plated aluminum unit carries several waveguide runs between payload equipment, with their flanges and mounting bracket, where a conventional routing uses many machined guides, bends, flanges and screws (S1, S3).

Catalog row `swissto12-konnect-waveguide-interconnects` in [`../catalog.md`](../catalog.md). Process LPBF (assumed; S1 says proprietary 3D printing) + electroless plating, material AlSi10Mg. **Fidelity D**: stated (S1, S3): multi-run monolithic modules that combine waveguides with their flanges, mechanical brackets and thermal features, electroless plated, for a Ka-band satellite. No dimension, band, run count or photo with a known size is public, so the guide (WR-42), four runs, routing, flanges and bracket are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`swissto12-konnect-waveguide-interconnects.step`](swissto12-konnect-waveguide-interconnects.step), [`swissto12-konnect-waveguide-interconnects.stl`](swissto12-konnect-waveguide-interconnects.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SWISSto12 delivers 3D printed waveguide signal interconnects for Eutelsat Konnect VHTS program](https://3dprintingindustry.com/news/swissto12-delivers-3d-printed-waveguide-signal-interconnects-for-eutelsat-konnect-vhts-program-177577/) (3D Printing Industry, 2020-10-20) | copyrighted, cited only (no images used) | a 'large batch' of printed, electroless-plated waveguide signal interconnects delivered to Thales Alenia Space: 'highly dense and integrated' modules that combine multiple waveguides 'along with their flanges, mechanical brackets, and thermal features' in single monolithic units, replacing tens or hundreds of parts |
| S2 | [WR-42 rectangular waveguide, standard inner size 10.668 x 4.318 mm](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard, n/a) | standard dimensions (cited only) | inner cross-section assumed (the satellite is Ka-band; the guide size is not stated) |
| S3 | [3D printed RF signal interconnects from SWISSto12 delivered to Thales Alenia Space](https://satnews.com/2020/10/01/3d-printed-rf-signal-interconnects-from-swissto12-delivered-to-thales-alenia-space/) (Satnews, 2020-10-01) | copyrighted, cited only | first large-scale use with TAS; 'several complex waveguide runs' integrated into 'monolithically 3D printed equipment modules' that improve the waveguide routing |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology from S1 and S3: several waveguide runs, their flanges and a mounting bracket in one monolithic module.
2. Guide assumed WR-42 (10.668 x 4.318 mm inside, Ka band), 1.0 mm walls; four runs at a 20 mm pitch at the entry
   flange fanning out to a 30 mm pitch at the exit flange, each an H-plane double bend over a 100 mm run.
3. Common 3 mm multi-port flange plates at each end with M2 screw holes, and a 2 mm bracket web under the runs with
   two M3 feet. All sizes plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wr_a` | 10.668 mm | WR-42 inner width (standard, S2); the guide size of the real part is not stated | assumed |
| `wr_b` | 4.318 mm | WR-42 inner height (standard, S2) | assumed |
| `wall` | 1 mm | plausible printed wall | +-0.4 |
| `n_runs` | 4 count | plausible: S1 and S3 say 'multiple' or 'several' runs per module; four drawn | unknown |
| `span_x` | 100 mm | plausible: flange-to-flange length of the module | +-40 |
| `pitch_in` | 20 mm | plausible: port pitch at the entry flange (dense packing) | +-5 |
| `pitch_out` | 30 mm | plausible: port pitch at the exit flange (the runs fan out) | +-10 |
| `offset_out` | 20 mm | plausible: sideways offset of the exit port group | +-15 |
| `flange_t` | 3 mm | plausible: thickness of the common multi-port end flange | +-1 |
| `flange_rim` | 6 mm | plausible: flange margin around the outermost guide walls (room for screws) | +-2 |
| `screw_d` | 2.2 mm | plausible: flange screw holes (M2 clearance) | +-0.5 |
| `bracket_t` | 2 mm | plausible: mounting bracket web under the runs | +-1 |
| `lug_hole` | 3.4 mm | plausible: M3 clearance holes in the bracket feet | +-0.5 |

## What the evidence pins down

- the part is a monolithic printed and electroless-plated waveguide interconnect module for the Eutelsat KONNECT VHTS payload built by Thales Alenia Space (S1, S3)
- each module merges several waveguide runs with their flanges, mechanical brackets and thermal features, replacing tens or hundreds of conventional parts (S1)

## Still guessed

- band and guide size, number and routing of runs, flange type, bracket, module size, material, mass
- **Plausible, not from evidence:** guide size (WR-42)
- **Plausible, not from evidence:** four runs per module
- **Plausible, not from evidence:** run routing (parallel entry, fanned exit)
- **Plausible, not from evidence:** common multi-port end flanges with M2 screws
- **Plausible, not from evidence:** bracket web with two M3 feet
- **Plausible, not from evidence:** 1 mm walls
- **Plausible, not from evidence:** no thermal feature drawn (S1 says some modules carry them)
- **Plausible, not from evidence:** alloy (AlSi10Mg assumed; S1 gives none)

## Model and FT-1

- Bounding box 106.0 × 135.7 × 18.3 mm, volume 33.5 cm³ (89.5 g in AlSi10Mg by handbook density; 89.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.443x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.443 (up axis z, height 18.32 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.224 (up axis z, height 18.32 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.141 (up axis x, height 106.0 mm)
- Fine features: none flagged
- Full-size section that fits: the innermost run's double bend without flanges (about 100 x 18 x 8.3 mm with a strip of web) flat on the T3 plate at full size

## Printing it on FT-1

The module is about 106 x 136 x 18 mm with its flanges, which exceeds the T3 plate's 11 mm build height standing on
its bracket. Print a full-size section instead: one or two runs with the web, flanges left off, lying flat on the T3
plate (6.3 mm tall guides). The flat roof of the 10.7 mm guide is an overhang: use a teardrop or chamfered roof (the
real parts use self-supporting profiles), and test powder removal and plating access through two bends.
