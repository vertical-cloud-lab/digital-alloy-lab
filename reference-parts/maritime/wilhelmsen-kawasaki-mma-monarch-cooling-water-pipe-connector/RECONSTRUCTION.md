# Cooling water pipe connector, Kawasaki engine on an MMA Offshore vessel (Wilhelmsen printed spare): reconstruction

Joins a cooling-water line to the engine's casing with a two-bolt flange and an O-ring spigot; an obsolete part replaced by a printed one (S1, S3).

Catalog row `wilhelmsen-kawasaki-mma-monarch-cooling-water-pipe-connector` in [`../catalog.md`](../catalog.md). Process AM, metal (process not stated; the as-built flange and machined spigot suggest laser powder bed fusion), material 316L. **Fidelity D**: the photo (S1) gives the form and its proportions as ratios, but nothing in it has a known size and no dimension, material or process is published, so the absolute size (a DN25 spigot) is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `wilhelmsen-kawasaki-mma-monarch-cooling-water-pipe-connector.step` and `wilhelmsen-kawasaki-mma-monarch-cooling-water-pipe-connector.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Kawasaki's 3D printed spare part flown to ship via drone](https://3dprint.com/281008/kawasakis-3d-printed-spare-part-flown-to-ship-via-drone/) (3DPrint.com, 2021-04-27) | copyrighted, cited only | photo 'The 3D printed cooling water pipe connector' (credit Wilhelmsen, 1000 x 750 px): an oval two-bolt flange, a round spigot with two O-ring grooves near its machined end and a small hole in the end face, on a white surface; no dimensions and no object of known size |
| S2 | [Wilhelmsen: 3D printing, a stronger and more resilient supply chain for spare parts](https://www.wilhelmsen.com/marine-products/digital-ventures-mp/3d-printing-Offering-A-Stronger-and-More-Resilient-Supply-Chain-for-Spare-Parts/) (Wilhelmsen, 2021-04-22) | copyrighted, cited only | photo captioned '3D Printed Cooling Water Pipe Connector' |
| S3 | [Wilhelmsen, On-demand manufacturing of spare parts (NAMC 2023 slides)](https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf) (Wilhelmsen / SINTEF, 2023) | copyrighted, cited only | slide 3: obsolete legacy part with a 135-day lead time |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery from ratios read off S1's photo: an oval two-bolt flange 1.9 spigot diameters long, a spigot of 0.9 diameters with two O-ring grooves near its end, and a small end-face hole. No object of known size is in the photo, so the spigot is set at DN25 (33.7 mm); every length scales with it. An earlier version drew a DN50 four-bolt flanged tube that the photo contradicts.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `spigot_d` | 33.7 mm | est.: DN25 pipe OD (ASME B36.10) as the size of a small engine cooling-water connection; S1 gives no scale | +-40 % |
| `flange_l` | 63 mm | S1 photo: flange length about 1.9 x the spigot diameter (perspective-reduced) | +-40 % |
| `boss_d` | 15.5 mm | S1 photo: bolt boss about 0.46 x the spigot diameter | +-40 % |
| `hole_d` | 7.4 mm | S1 photo: bolt hole about 0.22 x the spigot diameter | +-40 % |
| `flange_t` | 7 mm | S1 photo: flange thickness about 0.2 x the spigot diameter | +-40 % |
| `spigot_len` | 30 mm | S1 photo: spigot stands about 0.9 x its diameter off the flange face | +-40 % |
| `groove_w` | 2.4 mm | S1 photo: two O-ring grooves, each about 0.07 x the spigot diameter wide | +-40 % |
| `groove_depth` | 1.8 mm | S1 photo: groove depth, shallow | +-50 % |
| `end_hole` | 5.4 mm | S1 photo: small hole in the end face, about 0.16 x the spigot diameter | +-40 % |

## What the evidence pins down

- a printed cooling water pipe connector, a legacy part with a 135-day lead time, delivered by drone to a vessel in 2021 (S1, S3)
- oval two-bolt flange, a round spigot with two O-ring grooves and a small hole in its end face (S1 photo)

## Still guessed

- absolute size
- material and process
- the inside (bore, how the end-face hole connects)
- **Plausible, not from evidence:** a DN25-class spigot of 33.7 mm
- **Plausible, not from evidence:** the blind end-face hole depth and whether it opens into the part
- **Plausible, not from evidence:** stainless steel 316L (the surface looks like stainless; not stated)
- **Plausible, not from evidence:** flange thickness and the fillets between flange and spigot

## Model and FT-1

- Bounding box 63.0 × 41.7 × 37.0 mm, volume 36.6 cm³ (290.8 g in 316L by handbook density; 97.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.405x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.297 (up axis z, height 37.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.405 (up axis z, height 37.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.33 (up axis z, height 37.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole connector (63 x 42 x 37 mm) fits D40 only at about 0.4x; a full-size 11 mm slice through the flange and the spigot base fits T3

## Printing it on FT-1

About 63 x 42 x 37 mm if the DN25 estimate is right: standing on its flange it fits D40 at about 0.4x (the 15 mm height is the limit) and T3 at about 0.3x; a full-size 11 mm slab through the flange and spigot base fits T3. The 5.4 mm end hole and 1.8 mm grooves are the fine features to check.

## Notes

Earlier versions drew a DN50 four-bolt tube; the photo (S1) shows an oval two-bolt flange with an O-ring spigot. The row's note that the material may not be metal still stands: the part in the photo is silvery, likely stainless.
