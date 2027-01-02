# CVR(T) main drive sprocket wheel ring, cold-spray printed in Al 6061 at Project Convergence 2022: reconstruction

Drive sprocket ring of the CVR(T) light tracked vehicle family (Scimitar, Spartan, Sultan): bolted to the final-drive hub, its teeth engage the track and drive the vehicle. SPEE3D notes it is often damaged in the field; at Project Convergence 2022 it was designed in minutes, printed in 2 h 12 min and heat treated in under two hours (S1).

Catalog row `spee3d-pc22-cvrt-main-drive-sprocket` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D WarpSPEE3D), heat treated, material Al 6061. **Fidelity C**: tooth count and proportions read from SPEE3D's photo of the as-sprayed ring (S1); the outside diameter is scaled from the standard 6 ft folding table it lies on in S1's parts photo (+-12 %), and the thickness follows from the stated 2.7 kg print weight. The hub bolt circle is not visible and is drawn as a plausible 12-bolt pattern.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `spee3d-pc22-cvrt-main-drive-sprocket.step` and `spee3d-pc22-cvrt-main-drive-sprocket.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SPEE3D chosen by the British Army for the US Army's Project Convergence exercise](https://www.spee3d.com/spee3d-chosen-by-the-british-army-for-the-us-armys-project-convergence-exercise/) (SPEE3D, 2022-11) | copyrighted, cited only (photos kept out of the repo) | caption 'Aluminium 6061 CVRT Main Drive Sprocket Wheel printed using WarpSPEE3D. Print time: 2 hours 12 minutes. Print weight: 2.7kg/6lbs.'; photo of the as-sprayed ring on its plate (tooth count, bore and tooth proportions); photo 'A small selection of dozens of armoured vehicle applications manufactured at Project Convergence' (the ring on a folding table, used for scale); 'designed in minutes', heat treated in under two hours; often damaged in the field |
| S2 | [Additive manufacturing technology demonstrated at US Army Project Convergence exercise](https://www.defenseadvancement.com/news/additive-manufacturing-technology-demonstrated-at-us-army-project-convergence-exercise/) (Defense Advancement, 2022-11) | copyrighted, cited only | second account of the same parts |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's plate photo shows the as-sprayed ring: 12 rounded trapezoidal teeth (+-1), a root circle about 0.84 and a
   bore about 0.66 of the tip circle.
2. S1's parts photo shows the same ring on a folding table; taking the table as a standard 6 ft (1829 mm) model
   (its foreshortened depth-to-length ratio fits a 30 x 72 in top) gives a tip diameter of about 486 mm.
3. The stated print weight, 2.7 kg in Al 6061 (1000 cm3), over the ring's area at those proportions (about 76,000
   mm2) gives a thickness of about 13 mm.
4. A 12-bolt circle midway between the bore and the roots is drawn as a plausible hub attachment.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `teeth` | 12 teeth | S1 plate photo, teeth counted around the ring (one or two are hidden by the plate's shading) | +-1 tooth |
| `od_tip` | 486 mm | S1 table photo: the ring spans about 270 px of the table's 1000 px front edge; a standard 6 ft (1829 mm) folding table (its depth-to-length ratio in the photo fits 30 x 72 in) gives 1.8 mm/px | +-12 % |
| `root_ratio` | 0.84 ratio | S1 plate photo, root circle about 0.84 of the tip circle | +-0.04 |
| `bore_ratio` | 0.66 ratio | S1 plate photo, bore about 0.66 of the tip circle | +-0.04 |
| `tooth_base` | 0.55 ratio | S1 plate photo, tooth width at the root about 0.55 of the tooth pitch | +-0.1 |
| `tooth_top` | 0.3 ratio | S1 plate photo, flat tooth tip about 0.30 of the tooth pitch | +-0.1 |
| `thick` | 13 mm | from the stated 2.7 kg print weight in Al 6061 (1000 cm3) over the ring's area (about 76,000 mm2 at these proportions) — as-sprayed thickness; machining removes some of it | +-25 % |
| `bolt_n` | 12 holes | est.: plausible hub bolt circle (holes are not visible on the as-sprayed ring in S1) |  |
| `bolt_d` | 13 mm | est.: 1/2 in bolts | +-3 mm |

## What the evidence pins down

- a flat toothed ring with a large bore, about 0.49 m across the tips (S1)
- aluminum 6061, 2.7 kg as printed in 2 h 12 min, then heat treated (S1)

## Still guessed

- the exact tooth form and pitch (they must match the CVR(T) track)
- the bolt pattern and any machining after spraying
- the table size used for scale (6 ft assumed)
- **Plausible, not from evidence:** the 12-hole bolt circle between the bore and the tooth roots
- **Plausible, not from evidence:** straight-flanked teeth (the as-sprayed teeth in S1 are rounded near-net shapes)

## Model and FT-1

- Bounding box 484.9 × 484.9 × 13.0 mm, volume 903.5 cm³ (2439.4 g in Al 6061 by handbook density; 2412.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0986x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0986 (up axis z, height 13.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0737 (up axis z, height 13.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0428 (up axis z, height 13.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 60 deg sector with two teeth, cut to 11 mm thick: about 108 x 47 x 11 mm on the T3 plate (or two teeth on the D40 plate at 0.6x)

## Printing it on FT-1

At about 486 mm across the ring is far larger than FT-1's beds; a whole copy fits the T3 plate only at about 0.1x.
The useful full-size piece is a sector with one or two teeth (tooth flanks, the root radius and the bore edge),
trimmed to the T3 plate's 11 mm build height. The real part is Al 6061 cold spray; AlSi10Mg on FT-1 is the closest
LPBF stand-in.
