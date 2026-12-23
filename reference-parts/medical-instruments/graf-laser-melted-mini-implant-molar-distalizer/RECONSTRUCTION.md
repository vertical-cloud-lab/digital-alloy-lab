# Laser-melted mini-implant-anchored upper molar distalizer (Graf, Vasudavan and Wilmes 2020): reconstruction

Moves the upper first molars back (to correct a Class II molar relation or gain space) using two mini-implants in the anterior palate as anchorage, so the front teeth do not move forward in reaction. Coil springs on the guide rods push the molars' palatal sheaths distally. Printing the frame replaces bent wire and lab-welded parts and fits the implants planned digitally (S2).

Catalog row `graf-laser-melted-mini-implant-molar-distalizer` in [`../catalog.md`](../catalog.md). Process LPBF (laser melting), material CoCr (est.). **Fidelity D**: S1 (JCO 2020) could be read only as an abstract: a laser-melted, mini-implant anchored upper molar distalizer, no sizes. The layout follows the same authors' mini-implant distalizer (S2: two paramedian 2 x 9 mm palatal mini-implants, guide wires to the first molars, NiTi springs) and their 2018 printed appliance (S3: 1.2 mm wires, flat rings on the implant necks). Every size is that analog or an estimate: D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`graf-laser-melted-mini-implant-molar-distalizer.step`](graf-laser-melted-mini-implant-molar-distalizer.step), [`graf-laser-melted-mini-implant-molar-distalizer.stl`](graf-laser-melted-mini-implant-molar-distalizer.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [CAD/CAM metallic printing of a skeletally anchored upper molar distalizer (J Clin Orthod 54(3):140-150)](https://www.jco-online.com/archive/2020/03/140-cadcam-metallic-printing-of-a-skeletally-anchored-upper-molar-distalizer/) (Graf S, Vasudavan S, Wilmes B, 2020-03) | copyrighted, cited only (abstract read; full text is for subscribers) | a skeletally (mini-implant) anchored upper molar distalizer made by laser melting; the editor's note in the same issue describes it as anchored by miniscrews |
| S2 | [CAD-CAM-fabricated mini-implant insertion guides for the delivery of a distalization appliance in a single appointment (Am J Orthod Dentofacial Orthop 156(1):148-156)](https://doi.org/10.1016/j.ajodo.2018.12.017) (Wilmes B, Vasudavan S, Drescher D, 2019) | copyrighted, cited only | the same group's mini-implant distalizer (Beneslider): two paramedian mini-implants, 2 x 9 mm (Benefit system), in the anterior palate; circumferential bands on the upper first molars; guide wires whose angle can be changed to add intrusion; a 240 g NiTi spring per side; 10 months of distalization |
| S3 | [CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod Dentofacial Orthop 154(6):877-882)](https://doi.org/10.1016/j.ajodo.2018.07.013) (Graf S, Vasudavan S, Wilmes B, 2018) | copyrighted, cited only | the same group's laser-melted mini-implant appliance: 1.2 mm connecting wires, flat rings on the mini-implant necks, 2 x 9 mm mini-implants; used as the analog for the printed sizes |
| S4 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary crown sizes (MAX_TEETH in _lib/dental.py), used to place the molars and the implant site |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives only that the distalizer is laser melted and anchored by mini-implants. The layout is taken from the same
   authors' distalizer (S2) and printed appliance (S3).
2. Teeth are mean maxillary crowns (S4) on a 60 x 42 mm arch with exponent 2.6. The two 2 mm mini-implants sit 3.5 mm
   either side of the midline at the first premolars' level, with the palate 12 mm above the occlusal plane.
3. The abutment plate is a 1.2 mm bridge joining two 5 mm flat rings (2.3 mm bores) on the implant necks.
4. A 1.2 mm guide rod (S3's wire) runs from each ring down and back to the first molar's palatal side and then
   straight back, parallel to the occlusal plane at 6.5 mm, for 8 mm of travel past the molar; a 2 mm collar marks
   the spring stop.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `rod_dia` | 1.2 mm | S3 (stated for the same group's printed appliance): 1.2 mm wires | +-0.3 mm |
| `mi_dia` | 2 mm | S2 (stated): 2 x 9 mm mini-implants | exact |
| `mi_spacing` | 7 mm | est.: paramedian mini-implants 3.5 mm either side of the midline (S2: paramedian, anterior palate) | +-2 mm |
| `ring_od` | 5 mm | est.: flat ring on each mini-implant neck (S3 names the rings, no size) | +-1 mm |
| `ring_id` | 2.3 mm | est.: ring bore for the 2 mm implant's neck/abutment | +-0.3 mm |
| `plate_t` | 1.2 mm | est.: abutment plate thickness | +-0.4 mm |
| `plate_w` | 5 mm | est.: plate width front to back (the rings' diameter) | +-1 mm |
| `mi_z` | 12 mm | est.: palatal surface 12 mm above the occlusal plane at the implant site (anterior palate, first premolar level) | +-2 mm |
| `rod_z` | 6.5 mm | est.: guide rods run parallel to the occlusal plane at 6.5 mm, level with the molars' palatal sheaths | +-1.5 mm |
| `slide_len` | 8 mm | est.: rods run 8 mm past the molars' mesial contact for the sliding range (about the distalization of a Class II half to full step) | +-3 mm |
| `stop_dia` | 2 mm | est.: spring stop collar on each rod (the spring sits between it and the molar sheath) | +-0.5 mm |
| `stop_len` | 1.5 mm | est.: stop collar length | +-0.5 mm |
| `arch_w` | 60 mm | est.: mean maxillary arch across the tooth centers (S4 sizes) | +-4 mm |
| `arch_d` | 42 mm | est.: mean maxillary arch depth | +-3 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent | +-0.3 |

## What the evidence pins down

- a printed distalizer anchored on palatal mini-implants rather than teeth (S1)
- the anchorage: two paramedian 2 x 9 mm mini-implants in the anterior palate (S2)

## Still guessed

- the printed part's real outline, sections and alloy
- where the rods run and how long they are
- whether the molar attachments were printed too
- **Plausible, not from evidence:** the whole layout is an analog: an abutment plate with two rings on paramedian mini-implants and two guide rods running back past the first molars (S2's distalizer, printed as in S3)
- **Plausible, not from evidence:** the rods parallel to the occlusal plane at 6.5 mm with an 8 mm sliding length
- **Plausible, not from evidence:** spring stop collars on the rods
- **Plausible, not from evidence:** the molar sheaths and bands are not drawn (separate parts)
- **Plausible, not from evidence:** the alloy: the same group printed in Remanium Star CoCr

## Model and FT-1

- Bounding box 42.2 × 25.1 × 6.5 mm, volume 0.1 cm³ (None g in CoCr (est.) by handbook density; 0.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.69 (up axis z, height 6.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.835 (up axis z, height 6.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.493 (up axis y, height 25.07 mm)
- Fine features: none flagged
- Full-size section that fits: the abutment plate with the first 10 mm of each rod (about 15 x 12 x 6 mm), at full size on the D25 sleeve

## Printing it on FT-1

The frame is about 45 x 30 mm in plan and 7 mm tall, so it fits FT-1's T3 plate lying flat at full size. The rods are
long, thin overhangs (1.2 mm), so they need supports, and the 2.3 mm ring bores must stay round for the implant
heads. The abutment plate with its two rings is also a good small test of hole accuracy on the D25 sleeve. The
real alloy is likely CoCr (the same group's devices); 316L or 17-4PH are FT-1's stand-ins.
