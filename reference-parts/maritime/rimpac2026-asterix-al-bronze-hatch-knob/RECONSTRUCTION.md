# Hatch knob (T-handle of a deck hatch dog), MV Asterix at RIMPAC 2026: aluminum bronze, cold spray printed at sea: reconstruction

Handle that turns a dog (clamp) of a weathertight deck hatch; the original is a ball-ended cast handle.

Catalog row `rimpac2026-asterix-al-bronze-hatch-knob` in [`../catalog.md`](../catalog.md). Process cold spray (SPEE3D XSPEE3D, part of CAMRE NPS's Expeditionary Manufacturing Unit, aboard MV Asterix), machined (S1, S2), material CuAl8 (C61000). **Fidelity D**: the shape is read from two SPEE3D photos (S2, S3), but nothing of known size is beside the knob, so every dimension is an estimate (+-30 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `rimpac2026-asterix-al-bronze-hatch-knob.step` and `rimpac2026-asterix-al-bronze-hatch-knob.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SPEE3D joint-force partners use cold spray to produce parts at sea](https://www.spee3d.com/spee3d-joint-force-partners-use-cold-spray-to-produce-parts-at-sea/) (SPEE3D, 2026-08-25) | copyrighted, cited only | eight parts printed at sea aboard MV Asterix on the EMU; captions: the aluminium bronze hatch knob printed with CAMRE NPS's XSPEE3D on MV Asterix, and CAMRE NPS and TNARNG making it on board |
| S2 | [Photo: CAMRE NPS and TNARNG manufacture an aluminium bronze hatch knob on MV Asterix](https://www.spee3d.com/wp-content/uploads/2026/08/CAMRE-NPS-and-TNARNG-manufacture-Aluminium-Bronze-Hatch-Knob-on-MV-Asterix-1200x904.jpeg) (SPEE3D, 2026-08) | copyrighted, cited only | the machined knob fitted on a deck hatch's dog pad beside an original ball-ended handle (Marine Link's caption: 'Left: original. Right: SPEE3D EMU version.') |
| S3 | [Photo: aluminium bronze hatch knob printed with the CAMRE NPS XSPEE3D on MV Asterix](https://www.spee3d.com/wp-content/uploads/2026/08/Aluminium-Bronze-Hatch-Knob-printed-with-CAMRE-NPS-XSPEE3D-on-the-MV-Asterix-at-RIMPAC-2026-1200x904.jpeg) (SPEE3D, 2026-08) | copyrighted, cited only | the knob as sprayed on the build plate inside the printer, the T-bar flat on the plate and the hub standing up from it |
| S4 | [Cold spray metal 3D printing goes to sea](https://www.marinelink.com/news/cold-spray-metal-d-printing-goes-sea-542225) (Marine Link, 2026-08-19) | copyrighted, cited only | the photos with captions; 29 of the 32 parts were heat treated and machined |
| S5 | [SPEE3D takes cold spray printing to sea](https://www.metaltechnews.com/story/2026/09/02/tech-bytes/spee3d-takes-cold-spray-printing-to-sea/2934.html) (Metal Tech News, 2026-08-28) | copyrighted, cited only | the knob was manufactured directly aboard the vessel while it was underway |
| S6 | [Aluminum Bronze (material page)](https://www.spee3d.com/material/cual8-2/) (SPEE3D, accessed 2026-12-18) | copyrighted, cited only | Al 7-8 %, Cu balance; heat treated properties |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S2 shows the printed knob on a hatch dog's square pad beside an original ball-ended handle: a round hub rising from the pad, with two tapered rectangular arms at the top, flush with the hub's top, and a small hole in the middle of the top. S3 shows it as sprayed on the build plate, T-bar down. The hub is about 67 px across and each arm reaches about 167 px from the hub axis; with no part of known size beside it, the scale is taken as about 0.45 mm/px (a hand behind the hatch, fingers about 30 px, read as 18 mm at about 1.3 times the distance), giving a 150 mm span.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 150 mm | S2 photo: arm about 167 px from the hub axis at an estimated 0.45 mm/px | +-30 % |
| `hub_d` | 30 mm | S2 photo: about 67 px, est. 0.45 mm/px | +-30 % |
| `hub_h` | 34 mm | S2 photo: hub height about half the arm length; est. | +-30 % |
| `arm_h_root` | 18 mm | S2 photo: arm depth at the hub about 0.6 of the hub width | +-30 % |
| `arm_t_root` | 16 mm | S2 photo: arm thickness at the hub; est. | +-30 % |
| `arm_h_tip` | 13 mm | S2 photo: the arms taper toward the tips | +-30 % |
| `arm_t_tip` | 13 mm | S2 photo: the arms taper toward the tips; est. | +-30 % |
| `bore_d` | 16 mm | est.: socket for the hatch dog's spindle (not visible) | +-4 mm |
| `bore_depth` | 22 mm | est.: socket depth | +-6 mm |
| `top_hole` | 7 mm | S2 photo: small hole in the top of the hub (a screw or pin into the spindle; est.) | +-2 mm |

## What the evidence pins down

- a round hub with a T-bar of two tapered arms, flush on top, and a small hole in the top (S2)
- printed with the T-bar flat on the build plate and the hub standing up (S3)
- aluminum bronze, printed at sea aboard MV Asterix during RIMPAC 2026 (S1, S5), shown fitted on a hatch dog pad (S2)

## Still guessed

- every dimension (+-30 %)
- the socket and how it is fixed to the spindle
- the alloy's exact grade
- **Plausible, not from evidence:** 150 mm span, 30 mm hub, 34 mm tall
- **Plausible, not from evidence:** a 16 mm spindle socket and a 7 mm screw hole through the top
- **Plausible, not from evidence:** CuAl8 (C61000) as the density key: S1 says 'aluminium bronze', and SPEE3D's aluminum bronze is Al 7-8 %, Cu balance (S6)

## Model and FT-1

- Bounding box 150.0 × 30.0 × 34.0 mm, volume 45.9 cm³ (357.0 g in CuAl8 (C61000) by handbook density; 122.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.367x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis y, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.238 (up axis z, height 34.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.138 (up axis z, height 34.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm-thick slice through the hub axis and one arm (75 x 34 mm) fits T3 at full size

## Printing it on FT-1

150 x 30 x 34 mm (est.): too long for FT-1 at full size. Print it scaled to fit T3 with the T-bar flat, as S3 shows it was sprayed, or a full-size slice of the hub and one arm.

## Notes

Earlier runs screened this knob out because its installation was not stated; S2 shows it fitted on the hatch. The cover box made for the same ship by reachback ashore is cataloged separately.
