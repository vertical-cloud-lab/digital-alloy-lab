# Ball screw actuator output tube, machined for the cold spray chromium-replacement repair (Letterkenny Army Depot with ARL): reconstruction

Linear actuator from equipment overhauled at Letterkenny Army Depot (the end system is not named). Its chromium-plated wear and seal surface was damaged; instead of replating, ARL machined the damage out and built the surface back with high-pressure cold spray, then machined it to size (S1, 2020). LEAD set up its own on-site cold spray cell around 2022 (S2). Approval: LEAD engineering with ARL's process qualification (lug shear and metallography); the end-item route is not stated.

Catalog row `letterkenny-ball-screw-actuator-cold-spray-repair` in [`../catalog.md`](../catalog.md). Process High-pressure cold spray repair (WIP-BC1 bond coat, WIP-C1 top coat) on a machined steel tube, material 4340. **Fidelity D**: the end system and the actuator's size are not published (S1 names a 'Letterkenny Ball Screw Actuator' with an unscaled photo), so the tube is a typical part of its class with estimated size; the groove length, depth and fillet come from an unlabeled inch sketch on S1 slide 13, which may show a test specimen rather than the part. Useful as a cold spray repair-geometry example, not as a copy.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`letterkenny-ball-screw-actuator-cold-spray-repair.step`](letterkenny-ball-screw-actuator-cold-spray-repair.step), [`letterkenny-ball-screw-actuator-cold-spray-repair.stl`](letterkenny-ball-screw-actuator-cold-spray-repair.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Cold Spray Technology and Experience in Army Applications (briefing, Distribution A)](https://www.nrc.gov/docs/ML2033/ML20339A653.pdf) (CCDC Army Research Laboratory (posted by the US NRC as ML20339A653), 2020-12-07) | US-gov public domain | slide 12 'Letterkenny Ball Screw Actuator': photo of the actuator with the damaged Cr plating machined off; slide 13: cross-section micrograph (complete bonding, porosity 0.44 +- 0.13 %) and an unlabeled sketch dimensioned in inches (0.9-1.0, 2.9-3.1, 1.0-1.5, 0.5, 0.375, R0.0625, '0.125 nominal or 0.5X deposit width minimum', '0.25 nominal, machine to square edge'); substrate taken as close to 4340 at 40-44 HRC. Transcribed by this PR's research pass; the PDF refused later fetches from the runner, so the numbers were not re-read |
| S2 | [Cold spray technology enhances Army depot's capabilities](https://www.army.mil/article/255245) (US Army (army.mil, Letterkenny Army Depot public affairs), 2022-03-31) | US-gov public domain | LEAD's on-site cold spray cell; no part dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The tube is a typical part of its class: a 44 mm hollow output tube, 450 mm long, with a solid end and rod eye
   (all estimates; S1's photo has no scale).
2. The repair groove is cut 76 mm long and 3.2 mm deep with square shoulders and 1.6 mm bottom fillets, from the
   '2.9-3.1', '0.125 nominal' and 'R0.0625' callouts of S1's unlabeled slide 13 sketch.
3. The model shows the tube as prepared for spraying; after the repair the groove is filled and machined back to
   the tube diameter.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tube_od` | 44 mm | est.: a typical output tube for a vehicle-size ball screw actuator; S1's photo is not scaled | +-40 % |
| `tube_id` | 30 mm | est.: hollow to clear the ball screw | +-40 % |
| `tube_l` | 450 mm | est.: typical stroke-length output tube | +-50 % |
| `groove_l` | 76.2 mm | S1 slide 13 sketch, '2.9-3.1' in (taken as the machined repair length; the sketch is unlabeled and may show a test specimen instead) | +-0.1 in, and +-50 % if it is not the part |
| `groove_depth` | 3.175 mm | S1 slide 13 sketch, '0.125 nominal' (taken as the groove depth) | +-50 % |
| `groove_fillet` | 1.5875 mm | S1 slide 13 sketch, 'R0.0625' fillet (taken as the groove-bottom fillet) | +-50 % |
| `groove_z` | 200 mm | est.: where along the tube the damage was; not stated | +-100 mm |
| `eye_bore` | 20 mm | est.: rod-end eye bore | +-40 % |

## What the evidence pins down

- a ball screw actuator whose chromium-plated surface was damaged; the plating was machined off and replaced by a cold spray WIP-BC1 bond coat and WIP-C1 top coat, with minimal masking (S1 slide 12)
- the deposit bonded completely with 0.44 +- 0.13 % porosity (S1 slide 13)
- substrate close to 4340 steel at 40-44 HRC (S1)

## Still guessed

- the actuator's size and end system
- whether the slide 13 sketch is this part's repair groove
- **Plausible, not from evidence:** the tube's diameter, bore and length
- **Plausible, not from evidence:** the rod-end eye
- **Plausible, not from evidence:** where the repair sits along the tube

## Model and FT-1

- Bounding box 495.0 × 50.0 × 44.0 mm, volume 405.7 cm³ (3185.1 g in 4340 by handbook density; 1083.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.227x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.227 (up axis z, height 44.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0722 (up axis z, height 44.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0419 (up axis z, height 44.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 mm length of tube around the repair groove, scaled to fit the T3 plate

## Printing it on FT-1

The whole tube is a scaled print only. A short length around the groove (about 100 mm, here a 0.4x scale on T3) is
the useful piece: it is a repair-substrate coupon for cold spray or DED trials, which is closer to what the depot
cares about than the printed part itself.
