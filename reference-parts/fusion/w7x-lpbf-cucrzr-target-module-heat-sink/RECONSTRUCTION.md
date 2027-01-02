# W7-X tungsten divertor: small-scale LPBF CuCrZr heat sink with the target module's cooling design (146 x 57 x 26 mm, JUDITH-2 tested): reconstruction

Test article for the water-cooled CuCrZr heat sink of W7-X's next tungsten divertor target, one printed part instead of many welded elements.

Catalog row `w7x-lpbf-cucrzr-target-module-heat-sink` in [`../catalog.md`](../catalog.md). Process LPBF, material CuCrZr. **Fidelity C**: the 146 x 57 x 26 mm envelope, the 2.6-4 mm channel diameter and the 5 mm channel pitch are stated in S1's text; the channel direction and integrated manifold follow S1 fig. 1's sketch of the full module; header, skin and port sizes are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `w7x-lpbf-cucrzr-target-module-heat-sink.step` and `w7x-lpbf-cucrzr-target-module-heat-sink.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Actively cooled plasma facing components design for W7-X and JT-60SA in support of the ITER divertor (IAEA FEC 2025 pre-print, IAEA-CN-316/3023)](https://conferences.iaea.org/event/392/contributions/35734/) (CEA IRFM, CEA LITEN, IPP, FZJ, F4E and partners, 2025) | copyrighted, cited only | sec. 2.1: single CuCrZr heat sink with integrated manifold, one inlet and one outlet; parallel circular channels, one every 5 mm toroidally, 2.6 to 4 mm diameter; 1 l/s per 100 mm toroidal length, 10 bar static, pressure drop under 15 bar; fig. 1 sketch of the module (about 0.4 x 0.6 m x 50 mm); sec. 2.3: small-scale LPBF CuCrZr heat sinks 146 x 57 x 26 mm tested in JUDITH-2 (below 370 C at 10 MW/m2 and 0.5 l/s; 24 MW/m2 without CHF; 1.6 bar measured vs 1.7 bar modeled at 0.5 l/s); fig. 2 printed samples and heat sinks |
| S2 | [Technological developments for the W7-X and JT-60SA metallic actively cooled divertors (slides)](https://conferences.iaea.org/event/381/contributions/32162/attachments/18250/30759/2024_10_IAEA%20LONG%20pulse_WPDIV_final_share.pdf) (CEA IRFM for EUROfusion WPDIV, 2024-10-15) | copyrighted, cited only | LPBF CuCrZr mock-up 280 x 280 mm; 99.8 % dense |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

CuCrZr block 146 x 57 x 26 mm. Eleven 3 mm circular channels at 5 mm pitch run along the block, 2 mm under the heated face, between two transverse 9 mm headers near the ends. The inlet and the outlet are 8 mm bores from the back face into the headers, through printed tube stubs.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 146 mm | S1 sec. 2.3: small-scale heat sink 146 x 57 x 26 mm (length taken along the channels) | +-0 |
| `wid` | 57 mm | S1 sec. 2.3: 57 mm (taken as the toroidal width: 0.5 l/s matches S1's 1 l/s per 100 mm) | +-0 |
| `hgt` | 26 mm | S1 sec. 2.3: 26 mm | +-0 |
| `ch_d` | 3 mm | S1 sec. 2.1: circular channels of 2.6 to 4 mm diameter (3.0 taken) | +-0.7 |
| `ch_pitch` | 5 mm | S1 sec. 2.1: one channel every 5 mm in the toroidal direction | +-0 |
| `ch_n` | 11 count | est.: as many 5 mm pitches as fit the 57 mm width with 3.5 mm side walls | +-1 |
| `skin` | 2 mm | est.: CuCrZr between the heated face and the channel crowns (a W armor up to 4 mm and a ~1 mm Cu interlayer go on top in the module, S1) | +-1 |
| `hdr_d` | 9 mm | est.: transverse header at each end of the channel field (S1 fig. 1 shows the manifold inside the part) | +-3 |
| `hdr_in` | 10 mm | est.: header center inset from each end face | +-3 |
| `port_d` | 8 mm | est.: inlet and outlet bores from the back face into the headers | +-2 |
| `stub_od` | 12 mm | est.: printed tube stubs, as on the samples in S1 fig. 2 | +-3 |
| `stub_len` | 20 mm | est. | +-10 |

## What the evidence pins down

- small-scale LPBF CuCrZr heat sinks 146 x 57 x 26 mm with the module's cooling design (S1)
- parallel circular channels, one every 5 mm toroidally, 2.6-4 mm diameter (S1)
- JUDITH-2: no damage, below 370 C at 10 MW/m2 and 0.5 l/s, 24 MW/m2 without critical heat flux; pressure drop 1.6 bar measured vs 1.7 bar modeled at 0.5 l/s (S1)

## Still guessed

- which way the channels run in the small sink
- header and port layout
- the channel depth under the face
- **Plausible, not from evidence:** 11 straight channels along the 146 mm length
- **Plausible, not from evidence:** one transverse header at each end, fed from the back
- **Plausible, not from evidence:** printed tube stubs on the back face
- **Plausible, not from evidence:** flat heated face (the module's face is curved toward the pumping gap, S1 fig. 1)

## Model and FT-1

- Bounding box 146.0 × 57.0 × 46.0 mm, volume 200.9 cm³ (1786.4 g in CuCrZr by handbook density; 536.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.239x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.239 (up axis z, height 46.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.239 (up axis y, height 57.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.139 (up axis y, height 57.0 mm)
- Fine features: smallest channel/hole 0.717 mm at 0.239 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 100 x 45 x 11 mm slab of the top layer with the channel row

## Printing it on FT-1

Fits FT-1's T3 plate only scaled (146 mm long). Print a full-size 11 mm slab of the top layer (the 2 mm skin over the 3 mm channels at 5 mm pitch), channels horizontal: it tests closed 3 mm channels and the thin skin over them without supports.
