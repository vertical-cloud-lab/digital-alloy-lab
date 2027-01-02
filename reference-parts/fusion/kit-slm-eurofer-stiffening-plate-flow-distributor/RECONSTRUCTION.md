# KIT HCPB stiffening-plate flow distributor: SLM EUROFER-composition quarter-disc segment with internal channels: reconstruction

Internal coolant flow distributor of a helium-cooled pebble bed (HCPB) breeding blanket stiffening plate.

Catalog row `kit-slm-eurofer-stiffening-plate-flow-distributor` in [`../catalog.md`](../catalog.md). Process LPBF, material Eurofer97. **Fidelity C**: the outline, band and stubs are scaled from the ruler in S1 fig. 3 and the 200 x 200 x 20 mm envelope is stated in S2; the internal manifold and channel layout are plausible only.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kit-slm-eurofer-stiffening-plate-flow-distributor.step` and `kit-slm-eurofer-stiffening-plate-flow-distributor.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fabrication of HCPB breeding blanket components using the additive manufacturing processes of selective laser melting and cold spray (Fusion Eng. Des. 160 (2020) 112026; KIT postprint)](https://doi.org/10.1016/j.fusengdes.2020.112026) (Karlsruhe Institute of Technology (KIT) with BKL Lasertechnik, Rosswag and TU Braunschweig, 2020) | CC BY-NC-ND 4.0, cited only | fig. 3: SLM flow distributor (EUROFER-composition mixed powder, fully penetrated by cavities and channels, void about 30 %) EB welded to an EDM straight segment, weld checked by CT; cm ruler in the photo; three inlet stubs; channels 1 to a few mm with walls of the same order |
| S2 | [Status of the EU DEMO breeding blanket manufacturing R&D activities (SOFT 2018; EUROfusion preprint WPBB-CPR(18) 21155)](https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/WPBBCPR18_21155_submitted-3.pdf) (CEA, KIT and EUROfusion WPBB, 2018) | EUROfusion preprint, cited only | HCPB BB relevant SP segment about 200 x 200 x 20 mm, cavities for channels above 50 %, fig. 7 left (cooling plate made by laser PBF); hybrid SP of PBF lateral parts and a conventionally made segment with parallel channels; maximum dimensional deviation below 0.5 mm; strength within 20 % of EUROFER |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Quarter disc of radius 178 mm centered on the weld corner, a raised 20 mm band along the arc holding an internal manifold fed by three stubs, and 15 parallel 5 x 9 mm channels running from the manifold to the welded edge.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `R` | 178 mm | S1 fig. 3: the SLM part's straight edge runs about 178 mm along the cm ruler (S2: about 200 x 200 mm segment) | +-10 |
| `t_band` | 20 mm | S2: about 200 x 200 x 20 mm segment (the raised manifold band taken as the 20 mm) | +-2 |
| `t_plate` | 15 mm | est.: the flat channel region steps down from the band in S1 fig. 3 | +-3 |
| `band_w` | 55 mm | S1 fig. 3: the raised band is about 55-60 mm wide at the inlet end (ruler) | +-8 |
| `band_end` | 110 deg | est.: the band ends short of the top edge (S1 fig. 3), modeled as a radial end at 110 deg | +-10 |
| `stub_od` | 8.5 mm | S1 fig. 3: inlet stubs about 8-9 mm OD (ruler) | +-1 |
| `stub_id` | 5.5 mm | est. | +-1 |
| `stub_len` | 25 mm | S1 fig. 3: stubs stand about 25 mm off the edge (ruler, foreshortened); est. | +-5 |
| `stub_pitch` | 17 mm | S1 fig. 3: about 17 mm between stubs (ruler) | +-2 |
| `stub_x0` | 11 mm | S1 fig. 3: first stub about 11 mm from the left end (ruler) | +-3 |
| `man_h` | 12 mm | est.: manifold height inside the 20 mm band | +-3 |
| `man_w` | 40 mm | est.: manifold radial width inside the band | +-10 |
| `ch_w` | 5 mm | est.: parallel channel width (S1: channels of 1 to a few mm, walls of the same order) | +-2 |
| `ch_h` | 9 mm | est.: parallel channel height | +-2 |
| `ch_pitch` | 9 mm | est.: channel pitch (S2: cavities above 50 % of the segment) | +-2 |

## What the evidence pins down

- SLM part of EUROFER-composition powder, fully penetrated by cavities and channels (S1)
- EB welded to an EDM straight segment with parallel channels; weld checked by CT (S1, S2)
- about 200 x 200 x 20 mm, channel cavities above 50 %, deviation below 0.5 mm (S2)

## Still guessed

- the real channel layout (not published)
- inlet bore size
- **Plausible, not from evidence:** the manifold inside the band and the parallel channels (count, size, pitch)
- **Plausible, not from evidence:** the 15 mm plate thickness
- **Plausible, not from evidence:** where the raised band ends at the top

## Model and FT-1

- Bounding box 178.0 × 203.0 × 20.0 mm, volume 275.2 cm³ (2132.5 g in Eurofer97 by handbook density; 734.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.264x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.264 (up axis z, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.135 (up axis z, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0843 (up axis x, height 178.0 mm)
- Fine features: none flagged
- Full-size section that fits: the inlet corner of the band, 11 mm slab at stub height

## Printing it on FT-1

178 mm across: print the inlet corner on T3, a full-size 11 mm slab cut through the band at the stub height, so it carries the three stubs, the manifold and the channel starts.
