# MTVR/LVSR steering wheel removal device (puller plate), metal binder-jet printed for the Marine Corps: reconstruction

Maintenance tool for the steering wheel of the Marine Corps' MTVR and LVSR trucks: mechanics take the wheel off to reach the column wiring when chasing lighting faults, and the issued 10-way slide hammer often cracked the column or warped the wheel (25-day lead time for a new wheel). A motor transport chief's puller, refined in polymer with 1st Supply Battalion and approved as an enterprise-wide green-bin part, is printed in metal 36 at a time (S1).

Catalog row `usmc-mtvr-lvsr-steering-wheel-removal-tool-metal-am` in [`../catalog.md`](../catalog.md). Process Metal binder jetting on an HP Metal Jet (green part, debind, sinter) at an industry partner (S5), material 17-4PH. **Fidelity C**: shape read from DVIDS's photo of four green puller plates under gloved hands (S2), scaled from the glove fingers (+-20 %) and shrunk by an assumed 14 % binder-jet sintering shrinkage. The kit's other printed pieces seen in the photo (flat bars, threaded tubes, a small collar) are not modeled. The alloy is 17-4 stainless steel (S5).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`usmc-mtvr-lvsr-steering-wheel-removal-tool-metal-am.step`](usmc-mtvr-lvsr-steering-wheel-removal-tool-metal-am.step), [`usmc-mtvr-lvsr-steering-wheel-removal-tool-metal-am.stl`](usmc-mtvr-lvsr-steering-wheel-removal-tool-metal-am.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Marines create innovative vehicle maintenance tool using additive manufacturing](https://www.dvidshub.net/news/398995/marines-create-innovative-vehicle-maintenance-tool-using-additive-manufacturing) (US Marine Corps (Marine Corps Systems Command, via DVIDS), 2021-06-15) | US-gov public domain | the story (the issued 10-way slide hammer often broke the wheel, 25-day lead time; polymer prototypes, then metal; 'yields 36 devices per batch' in about a day; green-bin approval under MCO 4700.4) and its photo 'Poppin' steering wheels off like butter' (the MTVR column with the wheel off: splined shaft and shroud) |
| S2 | [Marines create innovative vehicle maintenance tool using additive manufacturing [Image 2 of 2] (DVIDS photo 6693659)](https://www.dvidshub.net/image/6693659) (US Marine Corps (courtesy photo, via DVIDS), 2021-05-26) | US-gov public domain | caption: Marines 'stacking the green parts to prepare the items debinding and sintering at an additive manufacturing industry partner in Petaluma, California ... The end result is the final polymer-free metal steering wheel removal tool'; the photo shows four green puller plates under gloved hands (a disc with a raised hub, two tubular bosses and a center hole), plus flat bars with a hole at one end and tubes with an external thread at one end in a tray; the shape and proportions are read from it |
| S3 | [Marines create innovative vehicle maintenance tool using additive manufacturing [Image 1 of 2] (DVIDS photo 6693658)](https://www.dvidshub.net/image/6693658) (US Marine Corps (courtesy photo, via DVIDS), 2021-05-26) | US-gov public domain | caption: a Marine 'decaking the green parts from the build unit' before debinding and sintering (so the process is metal binder jetting); the plate's flat underside shows three through holes in a row |
| S4 | [Marine logistics team 3D prints a device that stops steering wheels from breaking during maintenance operations](https://www.thefabricator.com/additivereport/news/additive/marine-logistics-team-3d-prints-a-device-that-stops-steering-wheels-from-breaking-during-maintenance-operations) (The Fabricator (Additive Report), 2021) | copyrighted, cited only | second account, read from its Internet Archive copy: a reprint of the Marine Corps news release (S1) |
| S5 | [3D Printing Steers Marines toward Innovation](https://www.asme.org/Topics-Resources/Content/3D-Printing-Steers-Marines-toward-Innovation) (ASME, 2021-08-24) | copyrighted, cited only | the alloy and the printer: 'the final tool, printed using 17-4 stainless steel, popped off a steering wheel on the first try'; an HP Metal Jet at a manufacturing partner; batches of 36 a day, about $65 a tool |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 (DVIDS photo 6693659) shows four green puller plates on a sintering setter under gloved hands: a flat disc,
   a raised concentric hub, two tubular bosses about half the plate diameter apart and a smaller center hole.
   S3 (photo 6693658) shows the flat underside with the three through holes in a row and calls the parts green
   parts decaked from a build unit, so the process is metal binder jetting.
2. The green plate spans about 5.4 gloved finger widths, about 100 mm; with a typical 14 % linear sintering
   shrinkage the finished plate is about 86 mm across. Other features are ratios of the plate diameter.
3. The other pieces in the photo (flat bars with a hole at a rounded end, tubes threaded at one end, a small collar)
   are probably the rest of the puller kit; they are listed, not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `green_d` | 100 mm | S2 photo: the green plate spans about 5.4 gloved finger widths (a gloved adult finger is about 18-19 mm across), about 100 mm — the green part, before sintering; not modeled directly | +-20 % |
| `shrink` | 0.86 ratio | est.: sintered size over green size for metal binder jetting (typical linear shrinkage about 14-18 %) | +-0.04 |
| `plate_d` | 86 mm | green_d x shrink: the sintered plate about 86 mm across (3.4 in) | +-22 % |
| `flange_t` | 7 mm | S2, the flange rim reads about 0.08 of the plate diameter once its 45 deg foreshortening is corrected | +-30 % |
| `hub_d` | 62 mm | S2, a raised concentric hub about 0.72 of the plate diameter | +-15 % |
| `hub_h` | 5 mm | S2, the hub step reads a little lower than the flange rim | +-40 % |
| `boss_pitch` | 41 mm | S2, the two tubular bosses sit about 0.48 of the plate diameter apart, on either side of the center hole | +-15 % |
| `boss_od` | 17 mm | S2, boss outside diameter about 0.2 of the plate diameter | +-20 % |
| `boss_h` | 10 mm | S2, the bosses stand about 0.6 of their diameter above the hub | +-30 % |
| `bolt_hole` | 9 mm | S2, boss bore about 0.105 of the plate diameter: clearance for 5/16 in or M8 bolts into the wheel hub (est.) | +-20 % |
| `center_hole` | 8 mm | S2/S3, the center hole reads a little smaller than the boss bores | +-25 % |

## What the evidence pins down

- a round puller plate with a raised hub, two tubular bolt bosses and a center hole between them (S2, S3)
- metal binder jetting: green parts decaked from the build unit, debound and sintered at an industry partner in Petaluma, California, May 2021 (S2, S3)
- 36 devices per batch, about a day per batch (S1)
- 17-4 stainless steel on an HP Metal Jet, about $65 a tool (S5)

## Still guessed

- absolute size (glove scale and an assumed shrinkage)
- the bolt size and pitch, which must match the wheel hub's threaded holes
- how the threaded tube and flat bars complete the puller
- **Plausible, not from evidence:** plain (untapped) bores; the forcing screw or bolts may thread into the plate after sintering
- **Plausible, not from evidence:** the edge chamfers
- **Plausible, not from evidence:** a concentric hub (S2's view is oblique, about 45 deg)

## Model and FT-1

- Bounding box 86.0 × 86.0 × 22.0 mm, volume 56.8 cm³ (443.4 g in 17-4PH by handbook density; 151.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.5 (up axis z, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.416 (up axis z, height 22.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.242 (up axis z, height 22.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 47 mm wide strip through both bosses, cut at 11 mm (flange and hub), full size on the T3 plate

## Printing it on FT-1

At about 86 x 86 x 22 mm the plate does not fit FT-1 whole at full size (the T3 plate's usable width is 47 mm and
its build height 11 mm). Print a 47 mm wide strip through both boss bores and the center hole, cut at 11 mm, flat
on the T3 plate (it keeps the hole pitch, which is what fits the wheel), or the whole plate at about 0.5x. The
real part is binder-jetted and sintered; an LPBF copy tests the geometry, not the process.
