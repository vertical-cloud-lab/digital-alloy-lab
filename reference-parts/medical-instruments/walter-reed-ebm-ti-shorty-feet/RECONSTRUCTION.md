# Shorty Feet: one-piece EBM titanium short prosthetic foot (Walter Reed; typical shape, sizes estimated): reconstruction

A short prosthetic foot that bolts to a below-knee socket through a standard pyramid, so a bilateral amputee can stand and walk at a lower height without full-length prostheses (usually a step in gait training). Walter Reed's 3D printing lab designed it in CAD and printed it in one piece in titanium.

Catalog row `walter-reed-ebm-ti-shorty-feet` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity D**: S1 states the concept (designed in CAD, one piece, EBM titanium alloy, bonded soles, attached to the sockets by pyramids) and shows photos without a scale; no dimension is given. The rocker sole plate, the vented column and the pyramid are a plausible short-foot layout with estimated sizes.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`walter-reed-ebm-ti-shorty-feet.step`](walter-reed-ebm-ti-shorty-feet.step), [`walter-reed-ebm-ti-shorty-feet.stl`](walter-reed-ebm-ti-shorty-feet.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Using computed tomography and 3D printing to construct custom prosthetics attachments and devices (3D Print Med 3:15)](https://doi.org/10.1186/s41205-017-0016-1) (Liacouras P, et al., Walter Reed National Military Medical Center, 2017) | CC BY 4.0 (cited only; no figure reproduced) | fig. 1 and its caption: Shorty Feet, designed in CAD and printed as one piece on an electron beam melting machine from titanium alloy; soles bonded to the bottom surface afterwards; attached to the sockets via pyramids; they let bilateral amputees walk without full prostheses. The paper reports safety factors above 2.5 for its titanium attachments. No dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the concept and photos, no sizes; every size here is estimated for a short adult rocker foot.
2. The sole plate is a 170 x 75 mm foot outline, 4 mm thick, curved to a 350 mm rocker radius, so
   the toe and heel rise 10.5 mm.
3. A hollow column with a 3 mm wall lofts from a 100 x 58 mm ellipse on the plate, set
   12 mm toward the heel, to a 42 mm circle 42 mm up; four side openings vent it.
4. On top, a 40 mm disc carries a male pyramid 9 mm tall, widening from
   14 to 20 mm square.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `foot_l` | 170 mm | est.: a short rocker foot, shorter than an adult foot (fig. 1 shows a compact foot) | +-40 mm |
| `foot_w` | 75 mm | est.: foot width | +-20 mm |
| `sole_t` | 4 mm | est.: titanium sole plate thickness under the bonded rubber sole | +-1.5 mm |
| `rocker_r` | 350 mm | est.: radius of the rocker bottom, so the toe and heel rise about 10 mm | +-150 mm |
| `col_base_a` | 100 mm | est.: column footprint on the sole plate, along the foot | +-25 mm |
| `col_base_b` | 58 mm | est.: column footprint across the foot | +-15 mm |
| `col_top_d` | 42 mm | est.: column top, matched to the pyramid adapter's base | +-8 mm |
| `col_h` | 42 mm | est.: column height from the sole plate to the pyramid base | +-15 mm |
| `col_x` | -12 mm | est.: column set back toward the heel, under the residual limb | +-15 mm |
| `wall` | 3 mm | est.: column wall | +-1 mm |
| `vent_d` | 22 mm | est.: side openings in the column, which also let the EBM powder out | +-8 mm |
| `pyr_base_d` | 40 mm | est.: pyramid adapter base disc (common modular adapters are about 40 mm across) | +-5 mm |
| `pyr_base_h` | 5 mm | est.: base disc height | +-2 mm |
| `pyr_small` | 14 mm | est.: male pyramid's square at its root | +-3 mm |
| `pyr_large` | 20 mm | est.: male pyramid's square at its free end (it widens away from the root so the receiver's four set screws clamp it) | +-3 mm |
| `pyr_h` | 9 mm | est.: male pyramid height | +-2 mm |

## What the evidence pins down

- one-piece EBM titanium alloy foot, with a sole bonded to its bottom and a pyramid to attach it to the socket (S1)
- titanium attachments analyzed with safety factors above 2.5 (S1)

## Still guessed

- every dimension
- the real internal structure (solid, ribbed or hollow)
- the titanium grade (S1: titanium alloy)
- **Plausible, not from evidence:** a rocker sole plate of constant thickness
- **Plausible, not from evidence:** a hollow lofted column with side vents
- **Plausible, not from evidence:** a standard male pyramid on a 40 mm disc
- **Plausible, not from evidence:** all sizes

## Model and FT-1

- Bounding box 170.0 × 75.0 × 58.8 mm, volume 80.7 cm³ (357.4 g in Ti-6Al-4V by handbook density; 215.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.21x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.187 (up axis z, height 58.79 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.21 (up axis z, height 58.79 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.122 (up axis y, height 75.0 mm)
- Fine features: none flagged
- Full-size section that fits: the pyramid and the top of the column (about 42 x 42 x 15 mm, on D40 at 0.85 scale), or a 47 mm wide cut of the sole plate on T3

## Printing it on FT-1

At about 170 x 75 x 65 mm the foot exceeds FT-1's beds. The pyramid adapter and the top of the column make a useful
piece (a standard modular interface whose angled faces take the receiver's set screws); a strip of the rocker sole
plate lies flat on T3. Ti-6Al-4V EBM is the real route; FT-1 stand-ins are 316L or 17-4PH.
