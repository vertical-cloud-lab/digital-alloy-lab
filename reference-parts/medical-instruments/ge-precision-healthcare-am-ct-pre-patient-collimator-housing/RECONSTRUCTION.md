# AM CT pre-patient collimator housing (GE Precision Healthcare, US 11998372; 3.5 mm walls, ribs, beam opening): reconstruction

The housing of a CT scanner's pre-patient collimator: it surrounds the x-ray tube's fan and, with the aperture plate inside, defines the beam. GE's design makes the walls shielding themselves (no lead sheets) and prints the housing as one piece, lighter and smaller than a cast one.

Catalog row `ge-precision-healthcare-am-ct-pre-patient-collimator-housing` in [`../catalog.md`](../catalog.md). Process DMLS (LPBF), material W. **Fidelity D**: the patent states the wall (about 3.5 mm) and the housing mass (about 3.3 kg) and describes the features in words, but its drawing figures were only seen as thumbnails. Outline, rib sizes, opening and boss positions are estimated. The material is not named (S1: lead-free, DMLS); tungsten is assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-precision-healthcare-am-ct-pre-patient-collimator-housing.step`](ge-precision-healthcare-am-ct-pre-patient-collimator-housing.step), [`ge-precision-healthcare-am-ct-pre-patient-collimator-housing.stl`](ge-precision-healthcare-am-ct-pre-patient-collimator-housing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [US 11998372 B2, Pre-patient collimator having a self-shielding design and additively manufactured components](https://patents.google.com/patent/US11998372) (GE Precision Healthcare LLC, 2024-06-04) | US patent (cited only; no figure reproduced) | text: housing of four walls (first wall faces the x-ray source and has a beam opening, second and third flank it, fourth between them), a structural rib along each wall edge (mounting surface for covers), ribs around the beam opening and fastener structures on the first wall's inside, receptacles, solid and lattice wall portions; wall about 3.5 mm; housing about 3.3 kg, 23.5 % of a typical housing; lead-free metal made by direct metal laser sintering |
| S2 | [21 CFR 892.1750 Computed tomography x-ray system](https://www.ecfr.gov/current/title-21/section-892.1750) (eCFR / US FDA, 2025) | US-gov public domain | classification (Class II) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states a wall of about 3.5 mm and a four-wall housing with edge ribs, a rib frame around the beam opening and
   fastener structures on the source-side (first) wall.
2. The size (180 x 100 x 70 mm) is estimated for a CT collimator.
3. The box is shelled to 3.5 mm, open on the cover side with a flange rib ring, a beam slot with a rib frame and four
   bosses, and stiffening ribs on the long walls. Lattice zones are not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wall` | 3.5 mm | S1 text (stated): wall approximately 3.5 mm | +-10 % |
| `L` | 180 mm | est.: a CT pre-patient collimator spans the fan width along the detector arc plus margin | +-30 % |
| `W` | 100 mm | est.: along the patient axis, with the tube-side flange | +-30 % |
| `H` | 70 mm | est.: depth from the tube-side first wall to the open cover face | +-30 % |
| `opening_l` | 60 mm | est.: beam opening in the first wall, a slot around the focal spot's fan | +-40 % |
| `opening_w` | 16 mm | est.: beam opening width | +-40 % |
| `rib_w` | 7 mm | est.: structural rib width along the wall edges (S1 states the ribs, not a size) | +-40 % |
| `rib_h` | 3.5 mm | est.: rib projection beyond the wall | +-40 % |
| `boss_d` | 12 mm | est.: fastener structures on the first wall's inside, for coupling to the x-ray source | +-40 % |
| `mass_stated` | 3.3 kg | S1 text (stated): approximately 3.3 kg | approx. |

## What the evidence pins down

- a four-walled, single-piece housing with 3.5 mm walls, edge ribs, a rib frame around the beam opening and fastener structures on the source-side wall (S1)
- a housing mass of about 3.3 kg (S1)

## Still guessed

- the overall size
- which wall portions are lattice and the lattice cell
- the alloy and the receptacle shapes
- the housing's real outline
- **Plausible, not from evidence:** a plain rectangular box outline
- **Plausible, not from evidence:** the opening, rib and boss sizes and positions
- **Plausible, not from evidence:** solid walls throughout (S1 makes some portions lattice to save weight; not drawn)
- **Plausible, not from evidence:** tungsten as the alloy (the stated 3.3 kg mass cannot be checked against it)

## Model and FT-1

- Bounding box 187.0 × 107.0 × 70.0 mm, volume 218.2 cm³ (4211.4 g in W by handbook density; 582.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.166x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis z, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.166 (up axis z, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.106 (up axis y, height 107.0 mm)
- Fine features: smallest channel/hole 0.665 mm at 0.166 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 100 x 45 mm corner of the housing (walls, ribs and boss) on the T3 plate, at 11 mm height

## Printing it on FT-1

The housing is 180 x 100 x 70 mm, larger than FT-1's beds. Print a corner of it: a 100 x 45 mm piece of the first wall,
its 3.5 mm side wall, the flange rib and one boss, lying on its side so no more than 11 mm is built tall. The 3.5 mm
wall is far above FT-1's 0.4 mm line. Tungsten is the likely alloy; 316L stands in.
