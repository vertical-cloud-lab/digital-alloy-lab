# Dutch Maxillary Expansion Device (D-MED): laser-melted CoCrW MARPE frame on four palatal mini-screws (Kapetanovic et al. 2022): reconstruction

A tooth- and bone-borne rapid palatal expander (MARPE) for late adolescents and adults: four mini-screws through printed rings hold a frame that carries the turn-screw, so expansion force goes to the palatal bone and the suture opens with little dental tipping. The whole frame is one laser-melted piece, with the screw holes doubling as a drill guide.

Catalog row `dmed-dutch-maxillary-expansion-device-slm-cocr-marpe` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity D**: S1 states only the four connector-ring dimensions (2.2 / 3.6 / 1.8 mm), the mini-screw size, the screw capacity, that bands and connectors are printed in one piece and that the screw sits at the first-molar level. The arch, band size, arm diameter (1.5 mm, taken from similar frames), arm paths, ring positions and screw body are estimates, so D with stated ring dimensions.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`dmed-dutch-maxillary-expansion-device-slm-cocr-marpe.step`](dmed-dutch-maxillary-expansion-device-slm-cocr-marpe.step), [`dmed-dutch-maxillary-expansion-device-slm-cocr-marpe.stl`](dmed-dutch-maxillary-expansion-device-slm-cocr-marpe.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Efficacy of miniscrew-assisted rapid palatal expansion (MARPE) in late adolescents and adults with the Dutch Maxillary Expansion Device: a prospective clinical cohort study (Clin Oral Investig 26(10):6253-6263)](https://doi.org/10.1007/s00784-022-04577-9) (Kapetanovic A, Odrosslij BMMJ, Baan F, Berge SJ, Noverraz RRM, Schols JGJH, Xi T, 2022) | CC BY 4.0 (cited only; no figure reproduced) | Methods: individualized 3D-designed appliance from an intraoral scan, printed on a Concept Laser SLM machine in a Co 60.5 / Cr 28 / W 9 % alloy; supported by 4 palatal mini-screws 2.0 mm x 11 or 13 mm; connector rings ID 2.2, OD 3.6, 1.8 mm tall; Forestadent expansion screw (10 or 12 mm) soldered on, parallel to the palate at the level of the upper first molars; molar bands and connectors. Figs. 1-2 (occlusal view of the design, mini-screw positions) were not scaled: no usable scale in the figures |
| S2 | [CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod Dentofacial Orthop 154(6):877-882)](https://doi.org/10.1016/j.ajodo.2018.07.013) (Graf S, Vasudavan S, Wilmes B, 2018) | copyrighted, cited only | analog for a laser-melted CoCr frame of the same kind: 1.2 mm wires, a 0.7 mm molar ring, 0.05 mm bonding space |
| S3 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary crown sizes (MAX_TEETH in _lib/dental.py) used to place and size the bands |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the four connector rings (ID 2.2, OD 3.6, 1.8 mm tall) for 2.0 mm mini-screws, the 10 or 12 mm
   expansion screw at the first-molar level, and the printed alloy; it shows the layout only in unscaled figures.
2. Mean maxillary crowns (S3) are placed on a 60 x 42 mm arch; bands (0.6 mm, 0.05 mm gap) go on first molars and
   first premolars.
3. The screw body is a block in the midline at the first-molar level; 1.5 mm wires run from its ends to each
   band's palatal face and to each ring; rings sit paramedian, 9 mm in front of and behind the screw.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wire_dia` | 1.5 mm | est.: frame arm diameter not stated in S1; printed frames of this kind use 1.2-1.5 mm (S2) | +-0.3 mm |
| `band_t` | 0.6 mm | est.: between S2's 0.7 mm ring and the 0.5 mm shell of other printed bands | +-0.15 mm |
| `bond_gap` | 0.05 mm | est.: usual cement space of the design software, as in S2 | +-0.02 mm |
| `band_h` | 4 mm | est.: occluso-gingival height of a molar/premolar band | +-1.0 mm |
| `band_z0` | 2 mm | est.: band's occlusal edge 2 mm above the occlusal plane (middle third of the crown) | +-1.0 mm |
| `arch_w` | 60 mm | est.: mean adult maxillary arch width across tooth centers (S3) | +-4 mm |
| `arch_d` | 42 mm | est.: mean adult maxillary arch depth (S3) | +-4 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent (rounder front than a parabola) | +-0.3 |
| `ring_id` | 2.2 mm | S1 text (stated): connector ring internal diameter 2.2 mm | exact |
| `ring_od` | 3.6 mm | S1 text (stated): connector ring external diameter 3.6 mm | exact |
| `ring_h` | 1.8 mm | S1 text (stated): connector ring height 1.8 mm | exact |
| `ring_z0` | 12 mm | est.: connector ring base about 1 mm above a palatal mucosa 11 mm above the occlusal plane | +-2 mm |
| `ms_dia` | 2 mm | S1 text (stated): mini-screw diameter 2.0 mm (not printed; sets the ring bore) | exact |
| `ms_x` | 5 mm | est.: paramedian, either side of the midpalatal suture | +-1.5 mm |
| `ms_dy` | 9 mm | est.: the four mini-screws sit 9 mm in front of and behind the expansion screw (S1: four screws around a screw at the first-molar level) | +-3 mm |
| `screw_capacity` | 12 mm | S1 text (stated): expansion screw capacity 10 or 12 mm (12 mm drawn) | exact |
| `screw_w` | 11 mm | est.: closed body of a 12 mm Forestadent-type screw (bought, drawn as a block) | +-25 % |
| `screw_l` | 8 mm | est.: screw body front to back | +-25 % |
| `screw_t` | 3.6 mm | est.: screw body thickness | +-25 % |
| `screw_zc` | 13 mm | est.: screw center about 2 mm below the palatal vault at the first molars (S1: parallel to the palate) | +-2 mm |

## What the evidence pins down

- four 2.2/3.6/1.8 mm connector rings for 2.0 mm mini-screws, an expansion screw at the first-molar level, printed bands and connectors in CoCrW (S1)

## Still guessed

- the patient's arch and palatal vault height
- arm cross-sections and routes
- band outlines
- the screw body's real size
- **Plausible, not from evidence:** bands on the first molars and first premolars (S1 says only 'bands and connectors')
- **Plausible, not from evidence:** arms as straight 1.5 mm round wires from the screw ends to band and ring
- **Plausible, not from evidence:** the Forestadent screw drawn as a plain 11 x 8 x 3.6 mm block (a bought part, soldered on)
- **Plausible, not from evidence:** the four mini-screws 5 mm either side of the midline and 9 mm in front of and behind the screw

## Model and FT-1

- Bounding box 63.6 × 29.0 × 12.8 mm, volume 0.8 cm³ (6.6 g in CoCr by handbook density; 2.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.859x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.859 (up axis z, height 12.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.563 (up axis z, height 12.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.327 (up axis z, height 12.8 mm)
- Fine features: none flagged
- Full-size section that fits: one side's first-molar band, a connector ring and their arms at full size on the D40 plate

## Printing it on FT-1

The frame is about 64 x 29 mm in plan and 13 mm tall, so it exceeds both the T3 plate's 11 mm height and the D40
plate's 36 mm circle at full size. Print one side's band, ring and arms at full size on the D40 plate, or the whole
frame at about 0.85 scale lying flat on T3. The 1.5 mm arms and 0.6 mm band are well above FT-1's limits; the long
arms need supports. CoCr is the real alloy; 316L or 17-4PH are FT-1 stand-ins.
