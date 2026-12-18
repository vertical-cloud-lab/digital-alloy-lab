# M109 howitzer specialist tool (hex socket wrench), cold-spray printed in Al 6061 at Project Convergence 2022: reconstruction

Special tool the US Army asked for at Project Convergence 2022 to remove a large hex fastener on an M109 self-propelled howitzer's road-wheel hub (S1). The tool, not a vehicle part, is what was printed: designed in 9 minutes, printed in 30 and heat treated in under two hours.

Catalog row `spee3d-pc22-m109-specialist-bolt-tool` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D WarpSPEE3D), heat treated, material Al 6061. **Fidelity C**: shape and size read from SPEE3D's photo of the tool held over the fastener, scaled from the hand in the frame (+-15 %), with the thickness set by the stated 600 g print weight; the parts-table photo agrees on the length.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `spee3d-pc22-m109-specialist-bolt-tool.step` and `spee3d-pc22-m109-specialist-bolt-tool.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SPEE3D chosen by the British Army for the US Army's Project Convergence exercise](https://www.spee3d.com/spee3d-chosen-by-the-british-army-for-the-us-armys-project-convergence-exercise/) (SPEE3D, 2022-11) | copyrighted, cited only (photos kept out of the repo) | caption 'Aluminium 6061 M109 specialist tool printed on WarpSPEE3D. Print time: 30 minutes. Print weight: 600g/1.3lbs.'; photo of the tool held in two hands over the hex fastener (scale from the hand); photo 'M109 Bolt that needed to be removed with specialty tool' (a large hex on a road-wheel hub); designed in 9 minutes, heat treated in just under two hours |
| S2 | [Additive manufacturing technology demonstrated at US Army Project Convergence exercise](https://www.defenseadvancement.com/news/additive-manufacturing-technology-demonstrated-at-us-army-project-convergence-exercise/) (Defense Advancement, 2022-11) | copyrighted, cited only | second account of the same parts |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 shows the tool held in two hands over the fastener; the thumb (about 21 mm across) sets the scale: the tool is
   about 245 mm long, its ring about 108 mm across and its hex opening about 64 mm across flats.
2. The thickness (20 mm) follows from the stated 600 g in Al 6061 (222 cm3) over the planform.
3. The handle ends in a cylindrical knob across its width, as in S1.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 245 mm | S1 photo: the tool spans about 730 px; an adult thumb (about 21 mm wide) spans about 62 px — cross-checked with the parts-table photo (two such wrenches, 220-250 mm) | +-15 % |
| `ring_od` | 108 mm | S1, the socket ring is about 0.44 of the tool length across | +-15 % |
| `hex_af` | 64 mm | S1, the hex opening (the fastener sits in it) is about 0.26 of the tool length across flats | +-15 % |
| `thick` | 20 mm | from the stated 600 g print weight in Al 6061 (222 cm3) over the tool's planform (about 11,000 mm2) | +-25 % |
| `handle_w` | 36 mm | S1, the handle is about 0.33 of the ring diameter wide | +-15 % |
| `knob_d` | 40 mm | S1, a cylindrical knob across the handle end, about 1.1x the handle width | +-20 % |

## What the evidence pins down

- a ring wrench with a hexagonal opening for a large fastener, a straight handle and a cylindrical knob across the end (S1)
- aluminum 6061, 600 g, printed in 30 minutes and heat treated in under two hours, designed in 9 minutes (S1)

## Still guessed

- the hex size, which must match the fastener
- thickness (from the mass)
- **Plausible, not from evidence:** a straight hex (the as-sprayed opening in S1 is near-net)
- **Plausible, not from evidence:** edge rounds

## Model and FT-1

- Bounding box 244.9 × 107.9 × 40.0 mm, volume 250.7 cm³ (676.9 g in Al 6061 by handbook density; 669.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.275x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.275 (up axis z, height 40.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.144 (up axis z, height 40.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0848 (up axis y, height 107.88 mm)
- Fine features: none flagged
- Full-size section that fits: the hex ring alone: about 108 x 108 x 11 mm slices; whole tool at 0.44x on T3

## Printing it on FT-1

At about 245 x 108 x 20 mm the whole tool fits the T3 plate at about 0.44x lying flat (11 mm build height). A
full-size print of the ring needs a larger bed; an 11 mm slice of the ring at full size spans 108 mm and just fits the
T3 plate's length but not its 47 mm width, so print the ring at 0.43x or a 47 mm wide chord of it.
