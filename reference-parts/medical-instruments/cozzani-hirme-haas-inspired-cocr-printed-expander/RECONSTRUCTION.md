# Haas-inspired rapid maxillary expander (HIRME), all laser-melted CoCr with a metal palatal shield (Cozzani et al. 2020): reconstruction

A rapid maxillary expander for a child in the primary or early mixed dentition: turning the split screw opens the midpalatal suture, and the Haas-type shield spreads part of the force onto the palate as well as the teeth. S1 replaces Haas's acrylic pads with a printed metal shield so the whole device is one polished CoCr piece, which is more hygienic.

Catalog row `cozzani-hirme-haas-inspired-cocr-printed-expander` in [`../catalog.md`](../catalog.md). Process DMLS/SLM (LPBF), material CoCr. **Fidelity D**: S1 states the layout (a shield, support splints on the primary canines and first and second primary molars, arms between them, a Forestadent type S split screw welded to support surfaces on the shield), the 1.2 mm buccal tubes, the alloy and the process, and shows the CAD steps in fig. 2 without a scale. No other size is given: the shield, splints, arms and screw body are estimated on a mean primary arch (S2 crown sizes), so D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cozzani-hirme-haas-inspired-cocr-printed-expander.step`](cozzani-hirme-haas-inspired-cocr-printed-expander.step), [`cozzani-hirme-haas-inspired-cocr-printed-expander.stl`](cozzani-hirme-haas-inspired-cocr-printed-expander.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A new proposal: a digital flow for the construction of a Haas-inspired rapid maxillary expander (HIRME) (Materials 13(13):2898)](https://doi.org/10.3390/ma13132898) (Cozzani M, Nucci L, Lupini D, Dolatshahizand H, Fazeli D, Barzkar E, Naeini E, Jamilian A, 2020) | CC BY 4.0 (cited only; no figure reproduced) | a sintered metal device (DMLS/SLM) made completely of cobalt-chrome; fig. 2: (a) shield design, (b) support structures built on the deciduous teeth (second and first deciduous molars and deciduous canines), (c) arms connecting the shield to the support structures, (d) shield with support surfaces for the screw, (e) final device; Forestadent palatal split screw type 'S' 169-1323 laser-welded at its designed site; optional hooks on the deciduous canines and 1.2 mm-diameter buccal tubes on the deciduous second molars; splints cemented with glass ionomer; finished with cutters and rubber points and polished; the authors suggest a future shield be less extensive and bulky |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (primary-teeth measurement table)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary primary crowns (mesiodistal x labiolingual x crown height, mm): central incisor 6.5 x 5.0 x 6.0, lateral 5.1 x 4.0 x 5.6, canine 7.0 x 7.0 x 6.5, first molar 7.3 x 8.5 x 5.1, second molar 8.2 x 10.0 x 5.7 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the layout and the screw but no sizes. The primary teeth are S2's mean crowns on a 44 x 26 mm arch.
2. The palate is drawn from the teeth's palatal gingival margins (6.5 mm above the occlusal plane) rising 8 mm to the
   midline. Each half-shield is a 1.0 mm plate lofted through seven sections that follow it 0.3 mm off, from 1.5 mm
   beside the midline to 3 mm short of the teeth, from the canine to behind the second primary molar.
3. Each supported tooth (c, d, e) carries a splint: a 0.8 mm palatal pad 3.5 mm tall and an occlusal cover, over a
   0.1 mm cement space. A 1.5 mm arm joins each pad to the shield's edge.
4. The screw is a 10 x 7 x 3.5 mm block across the midline gap at the first primary molars, just under the shields.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `shield_t` | 1 mm | est.: shield thickness (S1 gives none; it calls the first design bulky) | +-50 % |
| `shield_gap` | 0.3 mm | est.: shield stands 0.3 mm off the palatal mucosa (Haas-type: it bears on the palate) | +-0.3 mm |
| `mid_gap` | 3 mm | est.: gap between the half-shields at the midline, opened by the screw | +-1 mm |
| `shield_margin` | 3 mm | est.: shield edge 3 mm short of the teeth's palatal gingival margin, bridged by arms | +-1 mm |
| `arm_dia` | 1.5 mm | est.: arm diameter (S1 gives none) | +-40 % |
| `splint_t` | 0.8 mm | est.: support splint wall thickness, palatal and occlusal | +-0.3 mm |
| `splint_gap` | 0.1 mm | est.: cement space under the splints (glass ionomer, S1) | +-0.05 mm |
| `splint_h` | 3.5 mm | est.: palatal splint height from the occlusal plane | +-1 mm |
| `screw_w` | 10 mm | est.: screw body width across the midline (Forestadent type S 169-1323; size not stated) | +-25 % |
| `screw_l` | 7 mm | est.: screw body front to back | +-25 % |
| `screw_t` | 3.5 mm | est.: screw body thickness | +-25 % |
| `arch_w` | 44 mm | est.: primary maxillary arch across the tooth centers (S2 crown sizes; intermolar about 40-44 mm) | +-4 mm |
| `arch_d` | 26 mm | est.: primary arch depth | +-3 mm |
| `arch_p` | 2.4 - | est.: arch-form exponent | +-0.3 |
| `gm_z` | 6.5 mm | est.: palatal gingival margin 6.5 mm above the occlusal plane | +-1 mm |
| `vault_h` | 8 mm | est.: palatal vault 8 mm above the gingival margins at the midline (a child's palate) | +-2 mm |

## What the evidence pins down

- a one-piece printed CoCr Haas-type expander: shield, supports on c, d and e, arms, screw site (S1)
- screw: Forestadent palatal split screw type S 169-1323, laser-welded (S1)

## Still guessed

- every size of the shield, splints and arms
- the child's arch and palate
- **Plausible, not from evidence:** the palate (a 6.5 mm gingival margin and an 8 mm vault) and the shield following it 0.3 mm off
- **Plausible, not from evidence:** the shield's outline: two halves 3 mm apart at the midline, from the primary canine to behind the second primary molar, ending 3 mm short of the teeth
- **Plausible, not from evidence:** one 1.5 mm arm per supported tooth
- **Plausible, not from evidence:** the splints as palatal pads with occlusal covers, 0.8 mm thick
- **Plausible, not from evidence:** the screw body as a 10 x 7 x 3.5 mm block under the shields
- **Plausible, not from evidence:** the optional buccal tubes and canine hooks are not drawn

## Model and FT-1

- Bounding box 51.1 × 22.9 × 14.9 mm, volume 1.1 cm³ (9.4 g in CoCr by handbook density; 3.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.737x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.737 (up axis z, height 14.92 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.701 (up axis z, height 14.92 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.407 (up axis z, height 14.92 mm)
- Fine features: none flagged
- Full-size section that fits: one half (shield, three splints and arms) at full size, about 22 x 25 x 15 mm, on the D40 plate

## Printing it on FT-1

The device is about 45 mm across, 26 mm front to back and 15 mm tall, so it does not fit an FT-1 bed at full size;
one half fits the D40 plate (35.8 mm circle, 15 mm tall) standing on its splints. The 1.0 mm shield and 0.8 mm splints
are above FT-1's thresholds. The shield is a broad, thin, curved plate, a good warping test, and needs supports
under it. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
