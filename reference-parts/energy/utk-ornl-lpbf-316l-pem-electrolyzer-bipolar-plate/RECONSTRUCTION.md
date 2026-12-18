# UTK/ORNL LPBF 316L PEM-electrolyzer cathode bipolar plate, parallel flow field, 5 cm2 active area: reconstruction

Cathode bipolar plate of a 5 cm2 PEM water-electrolyzer test cell: it feeds water and carries away hydrogen and current. The LPBF plate replaced a graphite plate and copper distributor nearly four times as thick and reached 83.4 % efficiency at 2 A/cm2 (S1).

Catalog row `utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate` in [`../catalog.md`](../catalog.md). Process LPBF (Renishaw AM250), material 316L. **Fidelity B**: S1 states the plate's size (60.7 x 60.7 x 5.4 mm), its 147.5 g and the 5 cm2 active area; S2 and S3 state 1 mm wide, 1 mm deep channels. The flow-field layout and the four holes are measured from the plate photos in S2 and S3, scaled to the stated plate width. The photos show 13-14 channels at about 1.57 mm pitch, finer than the stated land widths (1.5 mm in S2, 1 mm in S3) allow; the model follows the photos for the count and pitch and the text for the channel width, so its lands are 0.57 mm.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate.step`](utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate.step), [`utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate.stl`](utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufactured bipolar plate for high-efficiency hydrogen production in proton exchange membrane electrolyzer cells (Yang et al.)](https://doi.org/10.1016/j.ijhydene.2017.04.100) (Int. J. Hydrogen Energy 42:14734-14740 (accepted manuscript OSTI 1361233), 2017) | copyrighted, cited only | polished AM plate 147.5 g and 5.4 x 60.7 x 60.7 mm, against 21.0 x 76.2 x 76.2 mm for the graphite plate and copper distributor it replaces; 5 cm2 active area; cell clamped by eight 1/4-20 bolts through the end plates, not the AM plate; 316L on a Renishaw AM250 (200 W, 50 um layers); 2.0 A/cm2 at 1.779 V, 83.4 % at 80 C |
| S2 | [Fully printed and integrated electrolyzer cells with additive manufacturing for high-efficiency water splitting (Yang et al.)](https://doi.org/10.1016/j.apenergy.2018.02.001) (Applied Energy 215 (accepted manuscript OSTI 1424892), 2018) | copyrighted, cited only | plates 0.5 x 6.0 x 6.0 cm with a 5 cm2 active area; parallel channels 1 mm wide, lands 1.5 mm wide and 1 mm high; pin and integrated pin + LGDL variants, about 148 g each, three plates in about 1.6 h; Fig. 3 photos of the polished plates (20 mm scale bar) |
| S3 | [Bipolar plate development with additive manufacturing and protective coating for durable and high-efficiency hydrogen production (Yang et al.)](https://doi.org/10.1016/j.jpowsour.2018.06.078) (Journal of Power Sources (accepted manuscript OSTI 1458817), 2018) | copyrighted, cited only | the same 0.5 x 6.0 x 6.0 cm plate, 5 cm2; channels 1 mm wide, lands 1 mm wide and 1 mm high; Fig. 3 photos of the as-printed, polished and gold-coated plate (1 cm scale bars) |
| S4 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](../edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the polished plate's size (60.7 x 60.7 x 5.4 mm) and mass (147.5 g) and the 5 cm2 active area; S2 and S3
   state channels 1 mm wide and lands 1 mm high (1.5 mm wide in S2, 1 mm in S3).
2. Photos of the parallel plate in S2 (Fig. 3) and S3 (Fig. 3) show a field about 21.5 mm square with 13-14
   channels at about 1.57 mm pitch (scaled to the 60.7 mm plate; the papers' scale bars read 7-14 % larger), two
   1.3 mm distribution slots along opposite edges that run 5 mm past the field in opposite directions, and four
   holes of about 3 mm at the edge midpoints.
3. The model takes 14 channels of the stated 1 mm width at the photographed pitch, 1 mm deep, between the slots; a
   1.3 mm through-port at each slot's far end is a guess. Its mass is in the dimension table.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_w` | 60.7 mm | S1 (stated: 5.4 x 60.7 x 60.7 mm; S2 and S3 round it to 6.0 cm) | +-0.3 |
| `plate_t` | 5.4 mm | S1 (stated; S2 and S3 give 0.5 cm) | +-0.2 |
| `mass` | 147.5 g | S1 (stated, polished plate) | +-1 |
| `active_area` | 5 cm2 | S1, S2, S3 (stated) | 0 |
| `chan_w` | 1 mm | S2, S3 (stated: channels 1 mm wide) | +-0.2 |
| `chan_d` | 1 mm | S2, S3 (stated: lands 1 mm high) | +-0.1 |
| `n_chan` | 14 count | S2 Fig. 3d and S3 Fig. 3b (13-14 channels counted in photos of the parallel plate); the stated 1.5 mm lands (S2) would allow only about 9 in the field | +-1 |
| `chan_pitch` | 1.57 mm | S3 Fig. 3b (14 channels and 13 lands over 161 px, scaled to the 60.7 mm plate; the 1 cm bar gives 1.80 mm); S2 Fig. 3d gives 1.5-1.6 mm. The stated widths give 2.0-2.5 mm | +-0.15 |
| `field` | 21.5 mm | S2 Fig. 3, S3 Fig. 3 (field about 21-22 mm square, scaled to the 60.7 mm plate; 5 cm2) | +-1 |
| `slot_w` | 1.3 mm | S2 Fig. 3 (inlet and outlet distribution slots along two edges of the field) | +-0.3 |
| `slot_ext` | 5 mm | S2 Fig. 3 (each slot runs about 5 mm past the field, one down and one up: a Z layout) | +-1.5 |
| `hole_d` | 3 mm | S2 Fig. 3e (four holes at the edge midpoints, about 3.0 mm; S3 gives about 3.3 mm) | +-0.4 |
| `hole_in` | 5 mm | S2 Fig. 3e (hole centers about 5 mm in from the edges, a 50 mm diamond) | +-1 |
| `port_d` | 1.3 mm | plausible: a through-hole at the far end of each slot; the papers show no port | unknown |
| `model_mass` | 154.7 g | computed: the model in 316L at 7.99 g/cm3 (S1 states 147.5 g for the polished plate) | - |

## What the evidence pins down

- 60.7 x 60.7 x 5.4 mm and 147.5 g polished, replacing a 21.0 x 76.2 x 76.2 mm graphite plate and copper distributor (S1)
- 5 cm2 active area; channels 1 mm wide and 1 mm deep (S1, S2, S3)
- about 14 parallel channels at about 1.57 mm pitch in a field about 21.5 mm square, fed by Z-type edge slots; four holes of about 3 mm at the edge midpoints, 5 mm in (S2, S3 photos)
- 316L on a Renishaw AM250, 200 W, 50 um layers; 2.0 A/cm2 at 1.779 V, 83.4 % at 80 C (S1)

## Still guessed

- the split between channel and land at the photographed pitch
- the ports
- the back face
- **Plausible, not from evidence:** a 1.3 mm through-port at the far end of each slot (the papers show none)
- **Plausible, not from evidence:** square field and slots with sharp corners

## Model and FT-1

- Bounding box 60.7 × 60.7 × 5.4 mm, volume 19.4 cm³ (153.9 g in 316L by handbook density; 51.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.774x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.774 (up axis z, height 5.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.417 (up axis z, height 5.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.247 (up axis x, height 60.7 mm)
- Fine features: none flagged
- Full-size section that fits: a 46 mm square of the plate through the flow field and slots, full size on T3 (5.4 mm tall)

## Printing it on FT-1

The plate is 60.7 x 60.7 x 5.4 mm, wider than T3's usable 47 mm, so print a 46 mm square through the flow field (the
four edge holes fall outside it) or the whole plate at about 0.77x. 1 mm channels with 0.57 mm lands, 1 mm deep, are
within FT-1's resolution; print flat with the grooves up. 316L is the original's alloy and an FT-1 powder.
