# Pelagus 3D / Kawasaki return oil standpipe for the RoRo TYSLA main engine (stainless powder bed fusion): reconstruction

Small standpipe tank on the hydraulic cylinder unit (HCU) drain of an electronically controlled two-stroke main engine: it holds the return oil at a set level so injection timing stays right; a failure trips HCU drain-leak and fuel-plunger alarms.

Catalog row `pelagus-wallenius-wilhelmsen-tysla-return-oil-standpipe` in [`../catalog.md`](../catalog.md). Process laser powder bed fusion (reported as 'selective laser sintering'), ports machined, material 316L. **Fidelity C**: overall shape and size from S1's photo, scaled from the hands holding it (about 0.85 mm/px), with details from S2's close-up; the model's mass is checked against the stated 8 kg. Internal routing guessed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `pelagus-wallenius-wilhelmsen-tysla-return-oil-standpipe.step` and `pelagus-wallenius-wilhelmsen-tysla-return-oil-standpipe.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D Printed Spare Part Cuts Downtime](https://www.marinelink.com/news/d-printed-spare-part-cuts-downtime-509303) (MarineLink, 2023-11-08) | copyrighted, cited only | photo (credit Pelagus) of the printed standpipe held in two hands next to the old Kawasaki part: overall shape and scale; about 8 kg vs 75 kg, 10 parts into 1, smooth channels, delivered at Kobe for TYSLA |
| S2 | [Pelagus: reclaiming the aftermarket for OEMs](https://www.wilhelmsen.com/media-news-and-events/news/2026/pelagus-reclaiming-the-aftermarket-for-oems/) (Wilhelmsen, 2026-05-19) | copyrighted, cited only | close-up photo 'return-oil-standpipe-2': base plate, bolt lugs, thin gusset ribs and rounded tubes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

In S1's photo (536 x 720 px) the part is held with one hand under its base; taking the hand as about 85 mm across (about 100 px) gives about 0.85 mm/px, so about 280 mm from the base to the top tube and about 230 mm across the lugs. The legs are about 60-65 px (54 mm) wide, the top tube slightly larger, the side port boss about 52 px (44 mm). S2's close-up shows the base plate, raised bolt lugs and thin fins. The legs are drawn as straight 54/40 mm tubes from the feet to a 58 mm top tube; fins are 4 mm plates. The model weighs about 6.2 kg in 316L (part.yaml), 22 % under the stated 8 kg: within the scale uncertainty, and the real walls may be thicker.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass` | 8 kg | S1 (stated: about 8 kg) — check value: compare part.yaml's mass | +-15 % |
| `scale` | 0.85 mm/px | S1 photo (536 x 720 px): the hand under the base, about 85 mm across, spans about 100 px | +-25 % |
| `height` | 280 mm | S1 photo: base to the top tube about 325 px x 0.85 | +-25 % |
| `base_w` | 230 mm | S1 photo: lug to lug about 255 px plus lug radius | +-25 % |
| `base_d` | 80 mm | S2 photo: base plate about a third of its width deep (est.) | +-25 mm |
| `base_t` | 10 mm | S2 photo: plate about a fifth of the tube diameter | +-4 mm |
| `leg_od` | 54 mm | S1 photo: legs about 60-65 px wide | +-10 mm |
| `leg_id` | 40 mm | est.: 7 mm wall, enough for the stated 8 kg | +-8 mm |
| `apex_dx` | 30 mm | S1 photo: the legs nearly meet under the top tube | +-15 mm |
| `top_od` | 58 mm | S1 photo: top cross tube slightly larger than the legs | +-10 mm |
| `top_len` | 90 mm | S1 photo: top tube about 105 px long | +-20 mm |
| `port_od` | 44 mm | S1 photo: side port boss about 52 px across | +-8 mm |
| `port_id` | 26 mm | S1 photo: port bore about 0.6 of the boss | +-5 mm |
| `lug_d` | 24 mm | S2 photo: lug bosses about 2.2 x their holes | +-5 mm |
| `lug_hole` | 11 mm | est.: M10 clearance | +-2 mm |
| `rib_t` | 4 mm | S2 photo: thin gusset fins, about a twelfth of the tube diameter | +-1.5 mm |

## What the evidence pins down

- A-frame of two tubular legs on a ribbed base with bolt lugs, a top cross tube and a side port (S1, S2 photos)
- about 8 kg against 75 kg for the 10-part original; delivered November 2023 for TYSLA (S1)

## Still guessed

- absolute scale (+-25 %, from a hand)
- internal channels, wall thickness and port threads
- the stainless grade (316L assumed)
- **Plausible, not from evidence:** legs as straight tubes meeting under a closed top tube; the real channels are smooth curves (S1)
- **Plausible, not from evidence:** fin layout simplified to a few triangular gussets
- **Plausible, not from evidence:** five bolt lugs; port and bore sizes guessed

## Model and FT-1

- Bounding box 250.0 × 90.0 × 282.4 mm, volume 785.3 cm³ (6243.3 g in 316L by handbook density; 2096.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.122x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.122 (up axis y, height 90.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.109 (up axis y, height 90.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0633 (up axis y, height 90.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole part (about 230 x 80 x 280 mm) does not fit; print a full-size 11 mm slab of the base with a lug and fin roots (about 108 x 47 mm) on T3, or the whole part at 0.04x

## Printing it on FT-1

An LPBF part in reality (stainless, about 8 kg), but too big for FT-1 at full size. Print a full-size 11 mm slab of the base with a bolt lug and the roots of two 4 mm fins on T3 to check thin fins and lugs, or a 0.04x whole-part model (11 mm tall) on T3.

## Notes

The old Kawasaki part beside it in S1 is a machined block assembly (10 parts, about 75 kg).
