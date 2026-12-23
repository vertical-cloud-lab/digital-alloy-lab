# Dutch Maxillary Expansion Device (D-MED): laser-melted CoCrW MARPE frame on four palatal mini-screws (Kapetanovic et al. 2022): reconstruction

A tooth- and bone-borne rapid palatal expander (MARPE) for late adolescents and adults: four mini-screws through printed rings hold a frame that carries the turn-screw, so expansion force goes to the palatal bone and the suture opens with little dental tipping. The whole frame is one laser-melted piece, with the screw holes doubling as a drill guide.

Catalog row `dmed-dutch-maxillary-expansion-device-slm-cocr-marpe` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity C**: S1 states the four connector rings (2.2 / 3.6 / 1.8 mm), the mini-screw size, the screw capacity, the bands on the first molars and the cohort's mean intermolar width (43.5 mm). Its fig. 2 is a lateral view with a millimeter ruler, which gives the mini-screw spacing, the arm spacing and the frame's height above the teeth; fig. 1, the occlusal view, scaled so the rings match (they read 3.42 mm against 3.6 mm stated), gives the ring and arm layout and the screw body. Band sections and the arms' exact path up the palate are estimates: grade C.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`dmed-dutch-maxillary-expansion-device-slm-cocr-marpe.step`](dmed-dutch-maxillary-expansion-device-slm-cocr-marpe.step), [`dmed-dutch-maxillary-expansion-device-slm-cocr-marpe.stl`](dmed-dutch-maxillary-expansion-device-slm-cocr-marpe.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Efficacy of miniscrew-assisted rapid palatal expansion (MARPE) in late adolescents and adults with the Dutch Maxillary Expansion Device: a prospective clinical cohort study (Clin Oral Investig 26(10):6253-6263)](https://doi.org/10.1007/s00784-022-04577-9) (Kapetanovic A, Odrosslij BMMJ, Baan F, Berge SJ, Noverraz RRM, Schols JGJH, Xi T, 2022) | CC BY 4.0 (text read through PMC9525423; figs. 1 and 2 measured from the publisher's image files, not reproduced) | Methods: individualized 3D-designed appliance from an intraoral scan, printed on a Concept Laser SLM machine in a Co 60.5 / Cr 28 / W 9 % alloy; supported by 4 palatal mini-screws 2.0 mm x 11 or 13 mm; connector rings ID 2.2, OD 3.6, 1.8 mm tall; Forestadent expansion screw (10 or 12 mm) soldered on, parallel to the palate at the level of the upper first molars; two bands around the upper first molars; connectors follow the palatal shelves with 3 mm clearance, screw holes 2 mm from the mucosa. Table 3: mean intermolar width 43.50 mm and palatal alveolar width 30.96 mm at M1 before expansion. Fig. 2 (lateral view with a millimeter ruler): mini-screws 19.2 mm apart, arms 10.3 mm apart rising from the band to the frame about 18.7 mm above the occlusal plane. Fig. 1 (occlusal view of the design): rings, arms and screw body, scaled at 10.45 px/mm (the rings then read 3.42 mm across against 3.6 mm stated) |
| S2 | [CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod Dentofacial Orthop 154(6):877-882)](https://doi.org/10.1016/j.ajodo.2018.07.013) (Graf S, Vasudavan S, Wilmes B, 2018) | copyrighted, cited only | analog for a laser-melted CoCr frame of the same kind: 1.2 mm wires, a 0.7 mm molar ring, 0.05 mm bonding space |
| S3 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary first molar crown, 10.0 x 11.0 mm (as in _lib/dental.py), used to size the bands |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the four connector rings (ID 2.2, OD 3.6, 1.8 mm tall) for 2.0 mm mini-screws, the 10 or 12 mm
   expansion screw at the first-molar level, bands on the first molars, and (Table 3) the cohort's mean intermolar
   width of 43.5 mm, which places the two bands.
2. Fig. 2 is a lateral view of the design with a millimeter ruler: the mini-screws stand 19.2 mm apart front to back,
   the two arms on each side 10.3 mm apart, and the rings, connectors and screw sit 17.7-20.7 mm above the occlusal
   plane. The arms leave the band 2-3.5 mm up and turn in to meet it about 5.5 mm apart.
3. Fig. 1, the occlusal view, is in perspective (the teeth are nearer the camera and look larger), so only the
   frame, all at one height, is measured there: scaled so the rings are 19.7 mm apart, close to fig. 2, the rings
   read 3.42 mm across against 3.6 mm stated. Ring centers are 5.0 mm apart across the midline, the arms run
   straight across at their front-to-back positions to beside the screw, and the closed screw body is 11.9 x 8.9 mm.
4. The 1.6 mm arms rise from the band's palatal face up the palatal shelf (an estimated curve) to the frame's height.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wire_dia` | 1.6 mm | S1 fig. 1 and 2, scaled: the arms read about 1.6 mm across in both views | +-0.2 mm |
| `band_t` | 0.6 mm | est.: between S2's 0.7 mm ring and the 0.5 mm shell of other printed bands | +-0.15 mm |
| `bond_gap` | 0.05 mm | est.: usual cement space of the design software, as in S2 | +-0.02 mm |
| `band_h` | 4 mm | est.: occluso-gingival height of a molar band | +-1.0 mm |
| `band_z0` | 2 mm | est.: band's occlusal edge 2 mm above the occlusal plane; S1 fig. 2 shows the arms joining the band about 2-3 mm up | +-1.0 mm |
| `imw` | 43.5 mm | S1 Table 3 (stated): mean intermolar width at M1 before expansion, 43.50 +- 3.08 mm (between the first molars' mesiocentral fossae); sets the band centers | +-3.1 mm (cohort SD) |
| `m1_md` | 10 mm | S3: mean maxillary first molar crown, mesiodistal | +-0.7 mm |
| `m1_bl` | 11 mm | S3: mean maxillary first molar crown, buccolingual | +-0.7 mm |
| `m1_rot` | 15 mm | est.: first molar's mesiodistal axis turned 15 deg from straight ahead along the arch | +-8 deg |
| `ring_id` | 2.2 mm | S1 text (stated): connector ring internal diameter 2.2 mm | exact |
| `ring_od` | 3.6 mm | S1 text (stated): connector ring external diameter 3.6 mm | exact |
| `ring_h` | 1.8 mm | S1 text (stated): connector ring height 1.8 mm | exact |
| `ring_x` | 2.5 mm | S1 fig. 1, scaled: ring centers 52 px (5.0 mm) apart across the midline (S1 plans the mini-screws about 2 mm paramedian) | +-0.3 mm |
| `ring_y` | 9.7 mm | S1 fig. 2 ruler: the mini-screws 19.2 mm apart front to back; fig. 1 reads 19.7 mm | +-0.4 mm |
| `frame_z` | 19.2 mm | S1 fig. 2 ruler: rings, connectors and screw at 17.7-20.7 mm above the occlusal plane (center 19.2) | +-0.8 mm |
| `arm_y` | 5.35 mm | S1 fig. 2 ruler: the two arms 10.3 mm apart front to back; fig. 1 reads 11.1 mm | +-0.4 mm |
| `arm_att_y` | 2.75 mm | S1 fig. 2 ruler: the arms' feet turn in to join the band about 5.5 mm apart | +-0.5 mm |
| `arm_z0` | 3.5 mm | S1 fig. 2 ruler: the arms leave the band about 2-3.5 mm above the occlusal plane | +-0.8 mm |
| `screw_capacity` | 12 mm | S1 text (stated): expansion screw capacity 10 or 12 mm (12 mm drawn) | exact |
| `screw_w` | 11.9 mm | S1 fig. 1, scaled: closed screw body 124 px across (guide pins not drawn) | +-0.5 mm |
| `screw_l` | 9.3 mm | S1 fig. 1, scaled: 89 px front to back (8.9 mm), drawn 0.4 mm longer so the arms that are soldered to it touch it | +-0.5 mm |
| `screw_t` | 3 mm | S1 fig. 2 ruler: the blocks where the arms meet the frame are 3.0 mm tall | +-0.5 mm |

## What the evidence pins down

- four 2.2/3.6/1.8 mm connector rings for 2.0 mm mini-screws (S1)
- bands on the first molars 43.5 mm apart (S1 Table 3, the cohort mean)
- rings 5.0 mm apart across and 19.4 mm front to back, arms 10.7 mm apart, the frame 19.2 mm above the occlusal plane (S1 figs. 1-2, the lateral view against its ruler)

## Still guessed

- each patient's arch and palate (the frame is designed per patient)
- band sections
- the arms' curve up the palate
- **Plausible, not from evidence:** the arms' path up the palatal shelf (S1: 3 mm clear of the palate; the palate is not given)
- **Plausible, not from evidence:** the 0.6 mm band, 4 mm tall, on a mean first molar
- **Plausible, not from evidence:** the Forestadent screw drawn as a plain 11.9 x 9.3 x 3.0 mm block (a bought part, soldered on; guide pins not drawn)

## Model and FT-1

- Bounding box 55.7 × 23.0 × 18.7 mm, volume 0.8 cm³ (6.4 g in CoCr by handbook density; 2.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.642x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.588 (up axis z, height 18.7 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.642 (up axis z, height 18.7 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.373 (up axis z, height 18.7 mm)
- Fine features: smallest wall 0.385 mm at 0.642 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one side's first-molar band, a connector ring and their arms at full size

## Printing it on FT-1

The frame is about 55 x 21 mm in plan and 20 mm tall, so it exceeds the beds' 11-15 mm height at full size standing
up. Print one side's band, ring and arms at full size lying on its side, or the whole frame at about 0.7 scale. The
1.6 mm arms and the 0.6 mm band are well above FT-1's limits; the rising arms need supports. CoCr is the real alloy;
316L or 17-4PH are FT-1 stand-ins.
