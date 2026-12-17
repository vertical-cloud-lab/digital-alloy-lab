# Laser-melted CoCr hybrid hyrax on two palatal mini-implants and the first molars (Graf, Vasudavan and Wilmes 2018; Remanium Star, Concept Laser): reconstruction

A tooth- and bone-borne rapid palatal expander: turning the welded-in screw pushes the two halves apart, one half anchored on a paramedian palatal mini-implant and a first molar each side, so the force goes to the bone as well as the teeth. S1 printed the whole frame (rings, arms, implant connections) in one laser-melting job from an intraoral scan with scan bodies on the implants, with no impression or model.

Catalog row `graf-vasudavan-wilmes-cocr-hybrid-hyrax-mini-implant` in [`../catalog.md`](../catalog.md). Process LPBF (laser melting), material CoCr. **Fidelity D**: the elements' sizes are stated in S1 (1.2 mm wires, a 0.7 mm circumferential molar ring 0.05 mm off the tooth, 2 x 9 mm mini-implants, a 12 mm screw) and so is the 6 x 3 x 2 cm envelope per appliance, but not the layout: the ring positions come from mean tooth sizes on an arch scaled to the stated 60 mm width, and the implant and screw positions, the screw body, the ring height, the neck-ring size (taken from another printed appliance, S2) and the arms' paths are estimated. Most numbers are estimates, so D, with stated cross-sections. Fig. 3B (a low-resolution close-up) was viewed but has no scale.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`graf-vasudavan-wilmes-cocr-hybrid-hyrax-mini-implant.step`](graf-vasudavan-wilmes-cocr-hybrid-hyrax-mini-implant.step), [`graf-vasudavan-wilmes-cocr-hybrid-hyrax-mini-implant.stl`](graf-vasudavan-wilmes-cocr-hybrid-hyrax-mini-implant.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod Dentofacial Orthop 154(6):877-882)](https://doi.org/10.1016/j.ajodo.2018.07.013) (Graf S, Vasudavan S, Wilmes B, 2018) | copyrighted, cited only | Methods (read through the pocketdentistry.com mirror): 2 PSM mini-implants 2 mm x 9 mm in the anterior hard palate; neck connections 'a round flat ring with the same height and diameter as the neck of the implant'; connecting wires 1.2 mm between bonding site, implant head and screw; molar bands replaced by a circumferential ring 0.7 mm thick, 0.05 mm bonding space, extended palatally with an arm to the second premolar and the second molar; Forestadent screw, 12 mm, 0.9 mm/turn, welded in; Remanium Star CoCr on a Concept Laser unit (9 x 9 x 8 cm, 110 W, 25 um layers); 'a build volume of 6 x 3 x 2 cm' per appliance. Fig. 3A as built with support sticks, 3B before and after polishing |
| S2 | [Efficacy of miniscrew-assisted rapid palatal expansion (MARPE) in late adolescents and adults with the Dutch Maxillary Expansion Device (Clin Oral Investig 26:6253-6263)](https://doi.org/10.1007/s00784-022-04577-9) (Kapetanovic A, Odrosslij BMMJ, Baan F, Berge SJ, Noverraz RRM, Schols JGJH, Xi T, 2022) | CC BY 4.0 (cited only; no figure reproduced) | analog only: the printed CoCr connector ring of another appliance for 2.0 mm PSM miniscrews, ID 2.2 mm, OD 3.6 mm, 1.8 mm tall, used as the estimate for the implant-neck rings |
| S3 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary crown sizes (MAX_TEETH in _lib/dental.py) used to place and size the rings |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the elements: 1.2 mm wires joining bonding sites, implant heads and screw; a circumferential ring
   0.7 mm thick, 0.05 mm off the first molar, in place of a band, extended palatally by an arm to the second premolar
   and the second molar; flat rings on the necks of two 2 x 9 mm mini-implants in the anterior palate; a Forestadent
   12 mm screw welded in; a build volume of 6 x 3 x 2 cm per appliance.
2. The teeth are mean maxillary crowns (S3) placed on a p = 2.6 arch. The adult 60 x 42 mm arch is scaled by 0.9
   (54 x 38 mm) so the two molar rings span the stated 60 mm.
3. The implants are placed paramedian (+-4 mm) in the anterior palate so the frame is about 30 mm long, as stated.
   The neck rings use the size of another printed ring for 2.0 mm PSM miniscrews (S2: 2.2/3.6 mm, 1.8 mm tall).
4. The screw body is a plain block in the midpalate (est. size, about 2 mm below the vault). Arms run from its four
   corners to the molar rings' palatal faces (down the palatal slope) and to the neck rings, as 1.2 mm wires.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wire_dia` | 1.2 mm | S1 Methods (stated): connecting wires 1.2 mm | +-0.05 mm |
| `ring_t` | 0.7 mm | S1 Methods (stated): circumferential molar ring 0.7 mm thick | +-0.05 mm |
| `bond_gap` | 0.05 mm | S1 Methods (stated): ring 0.05 mm (bonding space) from the tooth | +-0.01 mm |
| `ring_h` | 3.5 mm | est.: occluso-gingival height of the molar ring, like a narrow molar band (not stated) | +-1.0 mm |
| `ring_z0` | 2 mm | est.: ring's occlusal edge 2 mm above the occlusal plane, in the middle third of the crown | +-1.0 mm |
| `arch_w` | 54 mm | est.: mean adult maxillary arch (60 mm across the tooth centers, S3 sizes) scaled by 0.9 so the molar rings span the stated 60 mm of S1's 6 x 3 x 2 cm envelope | +-3 mm |
| `arch_d` | 38 mm | est.: mean adult arch depth (42 mm) scaled by 0.9 with the width | +-3 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent (rounder front than a parabola) | +-0.3 |
| `implant_dia` | 2 mm | S1 Methods (stated): mini-implants 2 mm diameter | exact |
| `implant_len` | 9 mm | S1 Methods (stated): mini-implants 9 mm long (not part of the printed appliance) | exact |
| `implant_x` | 4 mm | est.: paramedian, one implant each side of the suture (a hyrax must split them), about 4 mm from the midline | +-1.5 mm |
| `implant_y` | 27 mm | est.: anterior palate at the canine to first premolar level (the 'T-zone'), set so the appliance is about 30 mm long as S1's envelope states | +-3 mm |
| `neck_ring_id` | 2.2 mm | est.: S1 says the ring matches the implant neck; ID taken from S2's printed ring for 2.0 mm PSM miniscrews | +-0.3 mm |
| `neck_ring_od` | 3.6 mm | est.: from S2's printed ring (OD 3.6 mm) | +-0.5 mm |
| `neck_ring_h` | 1.8 mm | est.: from S2's printed ring (1.8 mm tall); S1: 'same height ... as the neck' | +-0.5 mm |
| `neck_ring_z0` | 13 mm | est.: implant necks about 1-2 mm above the anterior palatal mucosa, which is about 11-12 mm above the occlusal plane at the canine to premolar level | +-2 mm |
| `screw_stroke` | 12 mm | S1 Methods (stated): Forestadent screw, 12 mm expansion, 0.9 mm per turn | exact |
| `screw_w` | 11 mm | est.: closed body of a 12 mm hyrax-type screw, transverse (bought part, drawn as a block) | +-25 % |
| `screw_l` | 8 mm | est.: screw body front to back | +-25 % |
| `screw_t` | 3.6 mm | est.: screw body thickness | +-25 % |
| `screw_y` | 17 mm | est.: screw centered in the midpalate between the implants and the first molars | +-3 mm |
| `screw_zc` | 13.5 mm | est.: screw center about 2 mm below a palatal vault about 17 mm above the occlusal plane at the molars | +-2 mm |

## What the evidence pins down

- 1.2 mm round wires, a 0.7 mm molar ring 0.05 mm off the tooth, palatal extension arms to the second premolar and second molar, two neck rings for 2 mm mini-implants in the anterior palate and a welded-in 12 mm screw (S1)
- the size class: about 60 x 30 mm in plan (S1's 6 x 3 x 2 cm build volume per appliance)

## Still guessed

- the patient's arch (mean tooth sizes on a 54 x 38 mm arch) and the palatal vault height
- where exactly the mini-implants sit and how far the neck rings stand above the mucosa
- the screw body's size and height above the occlusal plane
- whether the envelope's 2 cm height includes the support sticks; the model is 13.3 mm tall
- the real ring and arm outlines: S1 fig. 3B shows them following the tooth and palate contours with irregular, organic edges, where the model uses plain ellipses and straight wires
- **Plausible, not from evidence:** the screw body as a plain 11 x 8 x 3.6 mm block (a bought Forestadent part, welded in; drawn only to join the halves and show its size)
- **Plausible, not from evidence:** the paths of the four 1.2 mm arms (screw to rings, screw to implant necks)
- **Plausible, not from evidence:** the implant-neck rings as plain 2.2/3.6 mm rings, 1.8 mm tall
- **Plausible, not from evidence:** the molar ring as an elliptical band of mean molar size, 3.5 mm tall

## Model and FT-1

- Bounding box 61.2 × 31.0 × 13.3 mm, volume 0.6 cm³ (4.9 g in CoCr by handbook density; 1.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.827x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.827 (up axis z, height 13.3 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.585 (up axis z, height 13.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.34 (up axis z, height 13.3 mm)
- Fine features: none flagged
- Full-size section that fits: one molar ring with its two palatal arms and the arm's root (about 14 x 18 x 5 mm), or the neck ring and front arm, at full size on the D40 plate

## Printing it on FT-1

The whole frame is about 61 x 31 mm in plan and 13 mm tall, so it does not fit FT-1 at full size (the T3 plate is
only 11 mm tall and the D40 plate 36 mm across). Print one side's molar ring with its two palatal extension arms and
the start of the back arm at full size (about 14 x 18 x 5 mm, ring axis vertical) on the D40 plate, or the frame at
about 0.8 scale on T3 (lying flat, 11 mm tall) for a shape check. The 0.7 mm ring wall and 1.2 mm wires are well above FT-1's limits; the
wires are long thin overhangs and need supports: S1 fig. 3A shows four frames on one plate in a forest of support sticks. CoCr is the real alloy; 316L or 17-4PH
are FT-1's stand-ins.
