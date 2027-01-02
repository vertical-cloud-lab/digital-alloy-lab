# Welded frame of a Wärtsilä-Pielstick 12PC2.5V main engine of the ferry Stena Saga, 12 cylinder-hole sealing surfaces rebuilt in situ by laser cladding with Inconel 625 (2020): reconstruction

The welded frame (crankcase and cylinder block) of a ferry's medium-speed main engine; each cylinder liner seats and seals on a surface at its hole in the frame (S1, S2).

Catalog row `marineshaft-stena-saga-pielstick-engine-frame-liner-seats` in [`../catalog.md`](../catalog.md). Process Robotic powder laser cladding (DED) in situ of Inconel 625, 0.8 mm a layer, on 12 worn sealing surfaces about 6 mm under size; machined back to the original dimensions in situ, material Low-carbon steel. **Fidelity D**: The sources name the engine (a 12PC2.5V, so 12 cylinders of 400 mm bore) and the worn depth but give no size of the frame or its holes, so a typical V12 frame of that bore is drawn (a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-stena-saga-pielstick-engine-frame-liner-seats.step` and `marineshaft-stena-saga-pielstick-engine-frame-liner-seats.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Using Robotic Laser Cladding to Repair Engine Sealing Surfaces](https://maritime-executive.com/features/using-robotic-laser-cladding-to-repair-engine-sealing-surfaces) (The Maritime Executive (MarineShaft's release), 2020-03-31) | copyrighted, cited only | ferry Stena Saga, during a planned docking at Öresund Dry Docks, Sweden; one of four main engines, 'a Wärtsilä Pielstick engine'; wear at 'sealing surfaces at cylinder holes on welded frames'; 'about 6 mm under original dimension', too much for planing; filler material Inconel 625, 0.8 mm per layer; 'the 12 surfaces at the cylinder holes' machined back to the original dimensions in situ; the ship 'went out of dock as planned'; Stena Line to decide on the other three engines at later dockings. No class society is named |
| S2 | [Laser cladding repair M/F Stena Saga](https://ship-technology.com/contractors/bearings/marineshaft/pressreleases/laser-cladding-repair-m-f-stena-saga) (Ship Technology (MarineShaft's press release), n.d.) | copyrighted, cited only | the same repair: M/F Stena Saga at Öresund Dry Docks in Landskrona; 'There was wear at sealing surfaces at cylinder holes on welded frames of a Wärtsilä Pielstick engine'; about 6 mm under the original dimension; Inconel 625; 'Each layer thickness is 0.8mm'; 12 surfaces re-machined |
| S3 | [MS Stena Saga](https://en.wikipedia.org/wiki/MS_Stena_Saga) (Wikipedia, accessed 2026-12-18) | CC BY-SA 4.0 | installed power '4 × Wärtsilä-Pielstick 12PC2.5V', 22,948 kW combined; built 1981 as Silvia Regina; 166.10 m |
| S4 | [SEMT Pielstick](https://en.wikipedia.org/wiki/SEMT_Pielstick) (Wikipedia, accessed 2026-12-18) | CC BY-SA 4.0 | the PC2 'kept the same 400 mm bore' as the PC1; the PC2.3, PC2.5 and PC2.6 are its later versions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A crankcase box with two tilted bank blocks, each with six cylinder holes and a collar seat at the deck, and the crank space cut as one cylinder; every size is an estimate scaled from the stated 400 mm bore. The clad surfaces were machined back to the original size, so they are the drawn seats and are not marked. The half section cuts across the first pair of cylinders.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `n_cyl` | 12 count | S1, S3: 12 surfaces at the cylinder holes; the engines are 12PC2.5V (a V12, so one surface per cylinder) | stated |
| `worn` | 6 mm | S1 stated: about 6 mm under original dimension, rebuilt with Inconel 625 | about |
| `layer_t` | 0.8 mm | S1, S2 stated: 0.8 mm per layer | stated |
| `bore` | 400 mm | S4: the PC2 family's 400 mm bore (the liner's inside, not drawn) | stated for the PC2 family |
| `hole_d` | 540 mm | est.: the frame's cylinder hole for the liner, about 1.35 times the bore | +-15 % |
| `seat_d` | 600 mm | est.: the sealing surface (liner collar seat) around each hole | +-15 % |
| `seat_depth` | 30 mm | est.: depth of the collar seat below the deck | +-50 % |
| `pitch` | 640 mm | est.: cylinder pitch, about 1.6 times the bore | +-15 % |
| `end` | 350 mm | est.: frame beyond the end cylinders | +-40 % |
| `vee` | 45 deg | est.: angle between the two banks | +-10 deg |
| `bank_w` | 820 mm | est.: width of each bank's cylinder block across its axis | +-20 % |
| `deck_h` | 1600 mm | est.: crank axis to the top deck along a bank's axis | +-20 % |
| `case_w` | 1900 mm | est.: crankcase width | +-20 % |
| `case_top` | 750 mm | est.: crankcase top above the crank axis | +-30 % |
| `case_bot` | 900 mm | est.: sump flange below the crank axis | +-30 % |
| `crank_d` | 1300 mm | est.: crank space drawn as one cylinder around the crank axis | +-20 % |

## What the evidence pins down

- the welded frame of one of Stena Saga's four Wärtsilä-Pielstick main engines (S1, S2), 12PC2.5V (S3)
- 12 sealing surfaces at the cylinder holes, worn about 6 mm under size (S1)
- rebuilt in situ by robotic laser cladding with Inconel 625, 0.8 mm a layer, and machined to the original dimension; the ship left dock as planned (S1, S2)
- the PC2 family's 400 mm bore (S4)

## Still guessed

- every size of the frame, its holes and its seats
- the V angle and the cylinder pitch
- which face of each hole seals (drawn as the collar seat at the deck)
- the number of clad layers (about 8 for 6 mm at 0.8 mm a layer, if each surface was built up by the full depth)
- **Plausible, not from evidence:** a 4.5 m frame: two banks of six 540 mm cylinder holes at 640 mm pitch, 45 degrees apart, over a 1.9 m crankcase (not stated)
- **Plausible, not from evidence:** a 600 mm collar seat 30 mm deep around each hole, standing for the clad sealing surface
- **Plausible, not from evidence:** the banks drawn without an offset along the crank axis
- **Plausible, not from evidence:** the crank space as one 1.3 m cylinder
- **Plausible, not from evidence:** the frame drawn solid between its bores; the real welded frame is a box of plates, so the model is much heavier than the frame (whose mass is not stated)
- **Plausible, not from evidence:** welded steel drawn as low-carbon steel; not stated

## Model and FT-1

- Bounding box 4540.0 × 1982.2 × 2535.1 mm, volume 12009534.9 cm³ (94274849.1 g in Low-carbon steel by handbook density; 32065458.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0069x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0055 (up axis y, height 1982.17 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0069 (up axis y, height 1982.17 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0042 (up axis z, height 2535.11 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through a seat's clad lip (Inconel 625 over the frame steel, about 100 x 40 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of a clad seat (about 6 mm of Inconel 625 over steel, up to 110 x 49 x 11 mm) fits T3; the part itself is an in-situ laser-cladding repair.

## Notes

S1 and S2 name no class society. The ship has since been renamed and laid up (S3). The other three engines' frames were left for later dockings (S1) and are not cataloged.
