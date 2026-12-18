# Bulk fuel support module hinge (manual fuel pump mounting bracket), cold-spray printed in aluminum bronze by the Australian Army's 1CSSB, Mount Bundey 2020: reconstruction

Hinged mounting bracket for the manual fuel pump on the Australian Army's bulk fuel support module: the lower clevis bolts to the module's housing and the upper flange carries the pump fitting, so the pump can be swung into place. The part was not in the field supply inventory; 1CSSB designed it, printed it in aluminum bronze on the WarpSPEE3D and fitted it during the 2020 field trial at Mount Bundey (S1, S2).

Catalog row `au-army-bulk-fuel-module-hinge-spee3d-mount-bundey-2020` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D WarpSPEE3D), faces and bores machined, material Aluminum bronze. **Fidelity C**: shape read from SPEE3D's case-study photo of the finished two-piece hinge (S2) and its field photo of the lower clevis being installed (S1); size set so the model weighs the stated 700 g in aluminum bronze (S2), as the Finnish MT-LB fastener was sized to its stated volume. Nothing is dimensioned, so every length carries the mass's uncertainty (+-12 % in length for about +-30 % in volume) on top of its own ratio error.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`au-army-bulk-fuel-module-hinge-spee3d-mount-bundey-2020.step`](au-army-bulk-fuel-module-hinge-spee3d-mount-bundey-2020.step), [`au-army-bulk-fuel-module-hinge-spee3d-mount-bundey-2020.stl`](au-army-bulk-fuel-module-hinge-spee3d-mount-bundey-2020.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Australian Army proves metal 3D printing can strengthen sovereign capability](https://www.spee3d.com/australian-army-proves-metal-3d-printing-can-strengthen-sovereign-capability/) (SPEE3D, 2020-09-04) | copyrighted, cited only (photos kept out of the repo) | 'an essential metal mounting bracket on the bulk fuel support module which was not in the field supply inventory', printed in thirty minutes; field photo IMG_1559 ('A 3D printed bracket being installed on the Bulk Fuel Module', 800 x 600 px): the lower clevis on the module's round top beside a brass fitting, read for the base plate, the lugs and the web between them |
| S2 | [Case study: Bulk Fuel Module Hinge](https://www.spee3d.com/wp-content/uploads/2021/05/SPEE3D_Bulk-Fuel-Module-Hinge-A4-2.pdf) (SPEE3D, 2021-05) | copyrighted, cited only (photo kept out of the repo) | 'PRINT TIME 10 MINUTES', 'MATERIAL ALUMINIUM BRONZE', 'WEIGHT 700 G', 'PRINT COST $35 (USD)'; studio photo of the assembled hinge in three-quarter view: base plate with four corner holes, two upright lugs, cross pin with a gray end cap, a tongue pivoting between the lugs and a square top flange with four corner holes and a central bore holding a seal; every proportion is read from it |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2's studio photo gives the parts and their proportions, all as fractions of the base plate's length along the
   pin axis: base 0.78 wide, lugs 0.15 thick either side of a 0.32 gap, pin axis 0.52 up, pin cap 0.24 across,
   top flange 0.65 square with a 0.30 seal bore. S1's field photo of the lower clevis on the module confirms the
   base plate, the lugs and the ramped web between them.
2. Scale: the model is built at a trial size, its volume measured, and the length solved so that the volume times
   aluminum bronze's 7.64 g/cm3 equals the stated 700 g. That gives a base plate 69.5 mm long. The pin is included;
   the seal and any fasteners are not.
3. The hinge is drawn upright (flange level). In S2 the upper part is swung about 20 deg toward the camera.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_l` | 69.5 mm | set so the model weighs the stated 700 g in aluminum bronze (S2; 7.64 g/cm3, handbook); S1's field photo agrees within its scale (a brass fitting and fingers) — sets the scale of the rest; the 700 g may include machining allowance or not | +-12 % |
| `base_w` | 54.2 mm | S2, 0.78 of the base length | +-15 % |
| `base_t` | 7 mm | S2 and S1, plate edge about 0.10 of the base length | +-30 % |
| `base_hole` | 7 mm | S2 and S1, four corner holes about 0.10 of the base length | +-25 % |
| `lug_t` | 10.4 mm | S1, each lug about 0.15 of the base length thick | +-25 % |
| `lug_gap` | 22.2 mm | S2, the tongue fills a gap about 0.32 of the base length | +-20 % |
| `lug_depth` | 29.2 mm | S2 and S1, lug depth about 0.42 of the base length, tops rounded about the pin | +-20 % |
| `pin_axis_z` | 36.1 mm | S2, pin axis about 150 px above the plate's lower edge over a 370 px plate | +-15 % |
| `pin_d` | 10.4 mm | est.: a pin about 0.6 of the cap (the pin itself is hidden) | +-30 % |
| `pin_cap_d` | 16.7 mm | S2, gray end cap about 90 px over a 370 px plate | +-20 % |
| `web_height` | 13.9 mm | S1, a ramped web between the lugs, higher at the back (dark machined face) | +-40 % |
| `tongue_top_z` | 62.6 mm | S2, the flange sits about 0.9 of the base length above the plate's underside when upright | +-20 % |
| `flange` | 45.2 mm | S2, square top flange about 0.65 of the base length | +-20 % |
| `flange_t` | 7.6 mm | S2, flange edge thickness | +-30 % |
| `flange_hole` | 5.9 mm | S2, four corner holes | +-25 % |
| `seal_bore_d` | 20.8 mm | S2, central bore with a seal or bushing, about 0.30 of the base length | +-25 % |

## What the evidence pins down

- a two-piece clevis hinge: a base plate with four corner holes and two upright lugs, and a tongue that pivots between them on a cross pin, carrying a square flange with four corner holes and a central seal bore (S2)
- the lower clevis bolts to the round top of the module's pump or filter housing (S1)
- aluminum bronze, 700 g, printed in 10 minutes for $35 (S2)

## Still guessed

- every absolute size (scaled from the mass)
- the pin and hole diameters
- the tongue's travel and stops
- whether the 700 g is as printed or finished
- **Plausible, not from evidence:** the ramp of the web between the lugs
- **Plausible, not from evidence:** the seal recess and blind bore under the top flange (the flange's far side is not shown)
- **Plausible, not from evidence:** a plain pin with one end cap (the other end is hidden)
- **Plausible, not from evidence:** solid lugs and tongue (no pockets)

## Model and FT-1

- Bounding box 69.5 × 54.2 × 70.2 mm, volume 91.6 cm³ (699.7 g in Aluminum bronze by handbook density; 244.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.277x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.203 (up axis y, height 54.21 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.277 (up axis y, height 54.21 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.226 (up axis y, height 54.21 mm)
- Fine features: none flagged
- Full-size section that fits: the top flange with its four corner holes and seal bore, about 45.2 mm square and 11 mm tall, on the T3 plate

## Printing it on FT-1

Assembled, the hinge is about 69.5 x 54.2 x 70.2 mm, too tall for
FT-1's beds (11 or 15 mm builds). Two full-size pieces carry its features: the top flange with its four corner holes,
seal recess and the root of the tongue (about 45.2 mm square, 11 mm tall, on the T3 plate), and a strip of
the base plate with two corner holes and the feet of both lugs and the web (about 69.5 x 47 x 11 mm, T3). The real
hinge is cold-sprayed aluminum bronze and machined; an LPBF copy in a copper alloy or 316L tests the geometry and
the hole positions, not the cold spray process.
