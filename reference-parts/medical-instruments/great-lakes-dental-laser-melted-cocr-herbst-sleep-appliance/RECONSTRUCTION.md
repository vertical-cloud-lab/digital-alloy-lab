# Laser-melted CoCr removable Herbst sleep appliance (Great Lakes Dental Technologies): upper and lower thin metal overlays with buccal pivot bosses: reconstruction

A removable mandibular advancement device for obstructive sleep apnea: upper and lower arch pieces hold the lower jaw forward through Herbst telescoping pivots on the cheek side. Making the pieces in CoCr by laser melting keeps them thin so they take little tongue space and resist bruxism.

Catalog row `great-lakes-dental-laser-melted-cocr-herbst-sleep-appliance` in [`../catalog.md`](../catalog.md). Process LPBF (laser melting), material CoCr. **Fidelity D**: the source is a trade article with photos and no stated metal dimension (only that the nylon version is under 1 mm). The model is a typical thin CoCr overlay: a 1 mm occlusal plate and lingual wall on mean arches with a pivot boss on each side. Every dimension is estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`great-lakes-dental-laser-melted-cocr-herbst-sleep-appliance.step`](great-lakes-dental-laser-melted-cocr-herbst-sleep-appliance.step), [`great-lakes-dental-laser-melted-cocr-herbst-sleep-appliance.stl`](great-lakes-dental-laser-melted-cocr-herbst-sleep-appliance.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Laser Sintering New Life into Your Sleep Appliances (Dental Sleep Practice)](https://dentalsleeppractice.com/laser-sintering-new-life-into-your-sleep-appliances/) (Great Lakes Dental Technologies (trade article), 2020-12-14) | copyrighted, cited only | text only (photos not scaled): a Herbst sleep appliance laser-melted from chrome-cobalt as a removable metal framework with the Herbst pivot hardware attached; the nylon version can be under 1 mm thick; the article says the metal design is digital and needs support removal and polishing. No metal dimension |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean crown sizes (MAX_TEETH, MAND_TEETH in _lib/dental.py) used to size the arches |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives no metal dimensions, so the shape is a typical removable overlay: an occlusal plate from 4.5 mm buccal
   to the lingual surface of the teeth, plus a 1 mm wall 6 mm tall on the lingual side.
2. Mean arches (S2: upper 60 x 42 mm, lower 56 x 38 mm, p = 2.6), plate and wall running from first molar to
   first molar, swept along the arch line.
3. A 3 mm round boss on each cheek side stands in for the Herbst pivot attachment.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_t` | 1 mm | est.: RPD-style CoCr framework thickness; S1 gives under 1 mm for the nylon version | +-0.5 mm |
| `wall_t` | 1 mm | est.: lingual wall thickness, same as the plate | +-0.5 mm |
| `wall_h` | 6 mm | est.: lingual wall height above the occlusal plane (covers the lingual crown) | +-2 mm |
| `up_w` | 60 mm | est.: mean adult maxillary arch width (S2) | +-4 mm |
| `up_d` | 42 mm | est.: mean adult maxillary arch depth (S2) | +-4 mm |
| `lo_w` | 56 mm | est.: mean adult mandibular arch width (S2) | +-4 mm |
| `lo_d` | 38 mm | est.: mean adult mandibular arch depth (S2) | +-4 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent | +-0.3 |
| `up_in` | 4.8 mm | est.: lingual wall 4.8 mm lingual of the tooth centers in the upper arch (molar buccolingual width 11 mm / 2 = 5.5, premolar 9 / 2 = 4.5) | +-0.6 mm |
| `lo_in` | 4.2 mm | est.: same for the lower arch (premolar 7.5-8, molar 10.5 mm wide) | +-0.6 mm |
| `buc_out` | 4.5 mm | est.: occlusal plate reaches 4.5 mm buccal of the tooth centers | +-0.7 mm |
| `boss_d` | 3 mm | est.: Herbst pivot boss diameter (bought pivot hardware attaches here; not stated) | +-0.8 mm |
| `boss_l` | 3 mm | est.: boss length, buccal | +-1 mm |
| `jaw_gap` | 10 mm | est.: lower piece drawn 10 mm below the upper piece (two separate printed parts) | n/a |

## What the evidence pins down

- a removable Herbst sleep appliance made as laser-melted CoCr metal pieces with pivot hardware on (S1)

## Still guessed

- every dimension, the retention (clasps, undercuts), coverage extent, wall height, the connection and position of the pivots
- **Plausible, not from evidence:** occlusal plate and lingual wall as a single 1 mm overlay from first molar to first molar
- **Plausible, not from evidence:** pivot bosses (3 mm round, buccal) in place of the bought Herbst hardware: upper at the first molar, lower at the first premolar
- **Plausible, not from evidence:** the two pieces drawn 10 mm apart (the lower one mirrored so its wall hangs down)

## Model and FT-1

- Bounding box 66.5 × 35.2 × 22.0 mm, volume 2.4 cm³ (20.2 g in CoCr by handbook density; 6.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.538x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.5 (up axis z, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.538 (up axis z, height 22.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.313 (up axis z, height 22.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 25 mm arc of one side with its boss at full size on the D40 plate

## Printing it on FT-1

Each piece is about 60-66 mm across and 35 mm deep, so neither fits the D40 plate at full size; print a half arch (about 30 x 30 mm)
standing on the plate or each piece lying flat at about 0.6 scale on T3 (11 mm tall). The 1 mm plate and wall are
well above FT-1's limits. CoCr is the real alloy; 316L or 17-4PH are FT-1 stand-ins.
