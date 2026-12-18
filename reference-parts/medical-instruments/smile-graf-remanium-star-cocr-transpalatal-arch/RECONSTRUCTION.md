# Laser-melted Remanium Star CoCr transpalatal arch with palatal bonding pads (Graf 2017): reconstruction

A transpalatal arch holds the two upper first molars together across the palate, as anchorage while the front teeth are moved (here canine retraction and alignment, incisor torque, then a bonded retainer). S1's printed version is bonded to the molars' palatal surfaces instead of using cemented bands, so fixed treatment can start at the same visit.

Catalog row `smile-graf-remanium-star-cocr-transpalatal-arch` in [`../catalog.md`](../catalog.md). Process LPBF (laser melting), material CoCr. **Fidelity D**: S1 states the layout (palatal-only bonding sites on the first molars, one connector between them, de-bonding buttons) and the alloy and process, and shows the appliance in figs. 12-16, but gives no size and no scale. The connector and pad sizes are the same group's 2018 values (S2), the arch is a mean maxillary arch (S3 sizes) and the connector's course is estimated: D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`smile-graf-remanium-star-cocr-transpalatal-arch.step`](smile-graf-remanium-star-cocr-transpalatal-arch.step), [`smile-graf-remanium-star-cocr-transpalatal-arch.stl`](smile-graf-remanium-star-cocr-transpalatal-arch.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Direct printed metal devices - the next level of computer-aided design and computer-aided manufacturing applications in the orthodontic care (APOS Trends Orthod 7(6):253-259)](https://doi.org/10.4103/apos.apos_115_17) (Graf S, 2017) | CC BY-NC-SA 3.0 (cited only; no figure reproduced) | Clinical application, trans palatal arch, figs. 12-16: the bonding site on the molars is designed 'not completely circular, but only palatal', allowing an immediate start of fixed treatment; part or all of the connector may be replaced by a springy (NiTi) wire, or the TPA laser sintered in Rematitan with a longer connector. Materials and methods: Trios 2 scan, 3Shape appliance designer, Concept Laser, Remanium Star CL (Co 60.5, Cr 28, W 9, Si 1.5 wt%; yield 635 MPa, UTS 1030 MPa, E 230 GPa, 8.6 g/cm3), cleaned of powder and polished, bonding sites sandblasted; 'no undercut below the equator of the tooth'; a thinner section on the molar band as an 'emergency exit' and small de-bonding spikes or buttons |
| S2 | [CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod Dentofacial Orthop 154(6):877-882)](https://doi.org/10.1016/j.ajodo.2018.07.013) (Graf S, Vasudavan S, Wilmes B, 2018) | copyrighted, cited only | same group and process: 1.2 mm connecting wires, 0.7 mm molar ring, 0.05 mm bonding space; used as the analog for the sizes S1 does not state |
| S3 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary crown sizes (MAX_TEETH in _lib/dental.py): first molar 10.0 mm mesiodistal, 11.0 mm buccolingual, 7.5 mm tall |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the layout: bonding sites only on the palatal surfaces of the first molars and one connector between
   them; no sizes. Teeth are mean maxillary crowns (S3) on a 60 x 42 mm arch with exponent 2.6.
2. Each pad is the palatal half of a 0.7 mm ring (S2's ring thickness) with S2's 0.05 mm bonding space, 4 mm tall,
   starting 1.5 mm from the occlusal plane, so it stays above the height of contour (S1: no undercut below the
   equator). A 1.2 mm button on each pad stands for S1's de-bonding buttons.
3. The 1.2 mm connector (S2's wire) leaves the middle of each pad, climbs the palatal slope and crosses the vault
   about 2 mm below a 15 mm-high palate (a smooth spline through five points per side).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wire_dia` | 1.2 mm | S2 Methods (stated for the same group's printed appliance): connecting wires 1.2 mm; S1 gives no connector size | +-0.3 mm |
| `pad_t` | 0.7 mm | S2 Methods (stated for the same group's printed appliance): ring 0.7 mm thick; used for the palatal pad | +-0.2 mm |
| `bond_gap` | 0.05 mm | S2 (stated for the same group's appliance): 0.05 mm bonding space | +-0.02 mm |
| `pad_h` | 4 mm | est.: pad height, occlusal to gingival, on the palatal surface above the height of contour (S1: no undercut below the equator) | +-1.0 mm |
| `pad_z0` | 1.5 mm | est.: pad's occlusal edge 1.5 mm from the occlusal plane, clear of the palatal cusps' tips | +-0.7 mm |
| `pad_keep` | 0.5 ratio | S1 (stated): palatal only; drawn as the palatal half of a ring (mesiopalatal to distopalatal line angle) | +-0.1 |
| `button_dia` | 1.2 mm | est.: S1 names de-bonding buttons, no size; a 1.2 mm dome on each pad | +-0.5 mm |
| `arch_w` | 60 mm | est.: mean maxillary arch across the tooth centers (S3 sizes on the same arch as the hyrax reconstruction, unscaled for this permanent-dentition case) | +-4 mm |
| `arch_d` | 42 mm | est.: mean maxillary arch depth, incisors to the end of the arch | +-3 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent (rounder front than a parabola) | +-0.3 |
| `vault_z` | 15 mm | est.: palatal vault about 15 mm above the occlusal plane at the first molars | +-2 mm |
| `clearance` | 2 mm | est.: connector stands about 2 mm off the palatal mucosa, as a usual TPA | +-1 mm |

## What the evidence pins down

- a one-piece printed TPA: palatal-only bonded pads on both upper first molars joined by one connector across the palate (S1)
- Remanium Star CL CoCr, laser melted on a Concept Laser machine, polished, bonding faces sandblasted (S1)

## Still guessed

- the patient's arch, molar size and palatal vault
- the connector's diameter and course
- pad height and outline
- the button's size and place
- **Plausible, not from evidence:** the connector as a plain 1.2 mm bar about 2 mm off the vault (a usual TPA; no loop is drawn since S1 describes none)
- **Plausible, not from evidence:** the pads as the palatal half of a 0.7 mm ring, 4 mm tall
- **Plausible, not from evidence:** one 1.2 mm de-bonding button per pad
- **Plausible, not from evidence:** the mean maxillary arch and a 15 mm vault height

## Model and FT-1

- Bounding box 55.2 × 11.2 × 11.6 mm, volume 0.2 cm³ (1.3 g in CoCr by handbook density; 0.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.98x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.98 (up axis y, height 11.23 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.649 (up axis z, height 11.59 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.377 (up axis z, height 11.59 mm)
- Fine features: none flagged
- Full-size section that fits: one pad with the first 15 mm of connector at full size (about 12 x 15 x 8 mm), on the D40 plate

## Printing it on FT-1

The whole arch is about 45 mm across the molars, 12 mm front to back and 12 mm tall, so it does not fit FT-1's beds at
full size (T3 is 11 mm tall; D40 is 36 mm across). A pad with the start of the connector fits the D40 plate at full
size, and the whole appliance fits T3 lying on its side at about 0.8 scale. The 0.7 mm pad and 1.2 mm bar are above
FT-1's thresholds; the bar's span across the vault is a long overhang and needs supports, as S1's appliances had.
CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
