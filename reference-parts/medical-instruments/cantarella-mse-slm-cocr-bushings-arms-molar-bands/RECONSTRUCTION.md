# Digitally planned CoCr maxillary skeletal expander with printed bushings, arms and molar bands (Cantarella et al. 2021; Mediloy S-Co, Mysint 100): reconstruction

A skeletal rapid palatal expander for patients whose palatal bone is thin (under 2 mm in case 1): the body's four bushings guide 1.8 mm miniscrews into the palate and the arms and molar bands add tooth support. Printing the bushings with the arms lets the miniscrew angle and depth be planned digitally.

Catalog row `cantarella-mse-slm-cocr-bushings-arms-molar-bands` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity D**: S1 states the 1.8 mm miniscrew diameter and the 11 and 13 mm lengths and shows the components in figures (fig. 4, 6, 15) without a scale. The full text was not read by this run, so the bushing, wing, arm and band sizes are estimates from a comparable printed ring and the group's other expanders, and the layout is a plausible MSE arrangement (four bushings flanking the screw body, arms to the first molar bands). Most numbers are estimates, so D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cantarella-mse-slm-cocr-bushings-arms-molar-bands.step`](cantarella-mse-slm-cocr-bushings-arms-molar-bands.step), [`cantarella-mse-slm-cocr-bushings-arms-molar-bands.stl`](cantarella-mse-slm-cocr-bushings-arms-molar-bands.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Digital planning and manufacturing of maxillary skeletal expander for patients with thin palatal bone (Med Devices Evid Res 14:299-311)](https://doi.org/10.2147/MDER.S331127) (Cantarella D, Karanxha L, Zanata P, Moschik C, Torres A, Savio G, Del Fabbro M, Moon W, 2021-10-07) | CC BY-NC 3.0 (cited only; no figure reproduced) | Text as summarized in the catalog row: miniscrews 1.8 mm diameter, 11 mm (MSE) or 13 mm (extra) long; palatal bone under 2 mm at the insertion sites in case 1; Mediloy S-Co (Bego) on a Mysint 100 (Sisma) LPBF machine; fig. 4 bushing and miniscrew design, fig. 6 CAD components (MSE body, bushing, pin, arms, molar band), figs. 14-15 anterior bushing and finished appliance. The full text was not available to this run, so bushing, arm and band sizes are estimates from the catalog's notes and a comparable ring for 2.0 mm miniscrews |
| S2 | [Efficacy of miniscrew-assisted rapid palatal expansion (MARPE) in late adolescents and adults with the Dutch Maxillary Expansion Device (Clin Oral Investig 26:6253-6263)](https://doi.org/10.1007/s00784-022-04577-9) (Kapetanovic A, Odrosslij BMMJ, Baan F, Berge SJ, Noverraz RRM, Schols JGJH, Xi T, 2022) | CC BY 4.0 (cited only; no figure reproduced) | analog only: printed CoCr connector ring for 2.0 mm miniscrews, ID 2.2 mm, OD 3.6 mm, 1.8 mm tall |
| S3 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean crown sizes (MAX_TEETH, MAND_TEETH in _lib/dental.py) used to place and size the rings |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the miniscrew size (1.8 mm, 11 or 13 mm) and the component list: body, bushings, pins, arms, molar bands.
2. A mean adult arch (S3, 56 x 39 mm) places the first molar bands (0.6 mm wall, 4 mm tall).
3. A plain screw body sits between the premolars and molars on the palatal vault; four wing plates carry 3.6/2.0 mm
   bushings (size from the D-MED printed ring, S2) at about 7.5 mm either side of the suture.
4. 1.5 mm arms run from the rear wings down the palatal slope to the bands.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `screw_dia` | 1.8 mm | S1 text (stated): miniscrews 1.8 mm in diameter | exact |
| `screw_len` | 11 mm | S1 text (stated): 11 mm miniscrews (13 mm for the extra ones); not part of the appliance | exact |
| `bushing_od` | 3.6 mm | est.: same role as the D-MED connector ring (S2, OD 3.6 mm); not stated in S1 | +-30 % |
| `bushing_id` | 2 mm | est.: clears a 1.8 mm miniscrew by 0.1 mm a side | +-10 % |
| `bushing_h` | 3 mm | est.: bushing seat height above the body wing (S1 fig. 4 shows a short cylinder) | +-1 mm |
| `arm_dia` | 1.5 mm | est.: printed round arm, as in the other printed expanders (S1 gives none) | +-40 % |
| `ring_t` | 0.6 mm | est.: printed molar band 0.5-0.7 mm | +-0.2 mm |
| `bond_gap` | 0.05 mm | est.: usual printed bonding gap of the group's other appliances (not stated) | +-0.03 mm |
| `ring_h` | 4 mm | est.: molar band height | +-1 mm |
| `ring_z0` | 1.5 mm | est.: band starts 1.5 mm below the crown tip | +-1 mm |
| `arch_w` | 56 mm | est.: adult maxillary arch width (mean 60 mm, S3, scaled 0.93) | +-4 mm |
| `arch_d` | 39 mm | est.: adult arch depth (42 mm scaled 0.93) | +-3 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent | +-0.3 |
| `body_w` | 11 mm | est.: closed MSE screw body, transverse (bought screw, drawn as a block) | +-25 % |
| `body_l` | 7 mm | est.: screw body front to back | +-25 % |
| `body_t` | 3.5 mm | est.: screw body thickness | +-25 % |
| `body_y` | 12 mm | est.: body at the second premolar to first molar level of the posterior palate | +-3 mm |
| `body_zc` | 13 mm | est.: body sits on the thin (under 2 mm) palatal vault about 15 mm above the occlusal plane | +-2 mm |
| `wing_x` | 7.5 mm | est.: miniscrew axes about 7.5 mm either side of the suture, two per side (4 miniscrews) | +-1.5 mm |
| `wing_dy` | 4.5 mm | est.: the two miniscrews of a side about 9 mm apart front to back | +-1.5 mm |
| `wing_t` | 1.5 mm | est.: wing plate thickness | +-0.5 mm |

## What the evidence pins down

- four miniscrew bushings for 1.8 mm screws, arms and molar bands printed in CoCr and joined to an MSE screw body (S1)

## Still guessed

- bushing, wing, arm and band dimensions
- the body's size and position in the palate
- the patient's arch (scaled mean arch)
- **Plausible, not from evidence:** the screw body as a plain 11 x 7 x 3.5 mm block (a bought MSE screw)
- **Plausible, not from evidence:** four wing plates and 3.6/2.0 mm bushings flanking the body (positions estimated)
- **Plausible, not from evidence:** 1.5 mm arms from the rear wings to the first molar bands; elliptical 0.6 mm bands
- **Plausible, not from evidence:** the anterior bushing of S1's figs. 14-15 (a later variant) is not drawn

## Model and FT-1

- Bounding box 62.0 × 13.7 × 13.2 mm, volume 0.6 cm³ (5.1 g in CoCr by handbook density; 1.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.83x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.83 (up axis z, height 13.25 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.577 (up axis z, height 13.25 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.336 (up axis z, height 13.25 mm)
- Fine features: none flagged
- Full-size section that fits: one wing with its bushing and the body end (about 12 x 10 x 7 mm), at full size

## Printing it on FT-1

The appliance is about 56 mm wide, so it does not fit the D40 plate at full size and is taller than T3's 11 mm; print
one bushing wing and a part of the body at full size on the D40 plate, or the whole at about 0.7 scale flat on T3. The
0.8 mm bushing wall and 2.0 mm bore are above FT-1's limits, but a 2.0 mm bore will close up a bit as printed: ream it.
316L or 17-4PH stand in for CoCr.
