# Aluminum jack base plate used to lift a Humvee, cold-spray printed at Marine Corps ITX 4-23 (NPS CAMRE): reconstruction

Base plate that spreads a vehicle jack's load on soft ground so a Humvee can be lifted for repair in the field. During Marine Corps Integrated Training Exercise 4-23 at Twentynine Palms (summer 2023), the Naval Postgraduate School's CAMRE team printed it in aluminum on a SPEE3D WarpSPEE3D in 12 hours (31 lb), and a Marine finished it on a workbench; it was then used to lift a Humvee (S1, S3). SPEE3D's figure of a '22,000lb Humvee' is well above a Humvee's weight and is quoted as stated.

Catalog row `humvee-lift-baseplate-spee3d-usmc-itx-4-23` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D WarpSPEE3D), post-processed in the field, material Al 6061. **Fidelity C**: shape and size read from SPEE3D's photo of a Marine drilling the as-sprayed plate (S3): a ribbed disc with a raised rim, eight radial ribs and a central hub with a round socket and two lugs. Scaled from the drill's chuck and a cutting-fluid bottle in the frame (about 0.70 mm/px, +-15 %); the model then comes within about 5 % of the stated 31 lb of aluminum (S1), which sets the floor thickness. S1 says aluminum; SPEE3D's aluminum feedstock is 6061, so Al 6061 is assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`humvee-lift-baseplate-spee3d-usmc-itx-4-23.step`](humvee-lift-baseplate-spee3d-usmc-itx-4-23.step), [`humvee-lift-baseplate-spee3d-usmc-itx-4-23.stl`](humvee-lift-baseplate-spee3d-usmc-itx-4-23.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SPEE3D goes to boot camp](https://www.digitalengineering247.com/article/spee3d-goes-to-boot-camp/Additive-Manufacturing) (Digital Engineering 24/7, 2023-08-10) | copyrighted, cited only | the baseplate 'weighing in at 31 pounds and made of aluminum, was printed in 12 hours', used to lift a Humvee shortly after post-processing in the field |
| S2 | [SPEE3D successfully participates in annual US Marine Corps Integrated Training Exercise 4-23](https://www.globenewswire.com/news-release/2023/08/03/2718114/0/en/SPEE3D-SUCCESSFULLY-PARTICIPATES-IN-ANNUAL-US-MARINE-CORPS-INTEGRATED-TRAINING-EXERCISE-4-23.html) (SPEE3D (GlobeNewswire), 2023-08-03) | copyrighted, cited only | press release, read from its Internet Archive copy: WarpSPEE3D at ITX 4-23 printing broken parts 'in a matter of hours'; it does not mention the baseplate |
| S3 | [SPEE3D successfully participates in annual US Marines Corps Integrated Training Exercise 4-23](https://www.spee3d.com/spee3d-successfully-participates-in-annual-us-marines-corps-integrated-training-exercise-4-23/) (SPEE3D, 2023-08) | copyrighted, cited only (photo kept out of the repo) | photo captioned 'US Army soldier does final post-processing for base plate manufactured with WarpSPEE3D' (1920 x 2560 px; a Marine drills the as-sprayed plate on a workbench, a cordless drill, dial caliper and a bottle of cutting fluid beside it): a ribbed disc with a raised rim, eight radial ribs rising to a central hub with a round socket and two lugs on top; shape, proportions and scale are read from it; text 'This base plate was then used to lift a 22,000lb Humvee vehicle shortly after being manufactured and post-processed in the field' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3 shows the as-sprayed plate on a workbench while a Marine drills into its hub: a disc with a raised rim,
   pockets between eight radial ribs, and a central hub with a round socket and two lugs on top.
2. The drill's chuck (about 45 mm over 70 px) and the cutting-fluid bottle (about 48 mm over 60 px, farther back)
   give about 0.70 mm/px at the plate; the disc's ellipse (670 x 340 px) gives a 30 deg view.
3. At that scale: disc 470 mm, hub 170 mm at its foot and 120 mm at its top, 110 mm tall, socket 63 mm, lugs 30 mm
   tall. The floor (14 mm) is set so the volume matches the stated 31 lb of aluminum (5210 cm3).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `disc_d` | 470 mm | S3 photo, the disc spans about 670 px across at about 0.70 mm/px (drill chuck and cutting-fluid bottle for scale) — sets the scale of the rest | +-15 % |
| `floor_t` | 14 mm | S3, the floor between the ribs, thickness set so the volume matches the stated 31 lb (the edge band reads about 28 mm with the rim) | +-40 % |
| `rim_w` | 25 mm | S3, a flat raised rim about 35 px wide round the edge | +-30 % |
| `rim_h` | 12 mm | S3, the rim stands above the pocket floors (edge band about 40 px tall in all) | +-50 % |
| `hub_d0` | 170 mm | S3, the hub's foot is about 240 px across | +-20 % |
| `hub_d1` | 120 mm | S3, the hub's top about 170 px across | +-20 % |
| `hub_h` | 110 mm | S3, the hub rises about 158 px above the floor once the 30 deg view is corrected | +-20 % |
| `socket_d` | 63 mm | S3, a round socket in the hub's top about 90 px across | +-20 % |
| `socket_depth` | 80 mm | est.: socket depth (not visible) | +-40 % |
| `n_ribs` | 8 count | S3, five pockets visible over about 225 deg of the near side | +-2 |
| `rib_t` | 16 mm | S3, ribs about 20-25 px thick | +-30 % |
| `lug_h` | 30 mm | S3, two lugs stand about 40-55 px above the hub's top on either side of the socket | +-30 % |
| `lug_w` | 32 mm | S3, each lug about 0.27 of the hub's top across | +-30 % |
| `lug_t` | 15 mm | S3, lug thickness (radial) | +-40 % |
| `pin_hole` | 10 mm | est.: the Marine in S3 is drilling into the hub's top beside a lug; drawn as a cross hole through both lugs | +-4 mm |

## What the evidence pins down

- a jack base: a ribbed disc with a raised rim, eight radial ribs and a central hub with a round socket and two lugs on top (S3)
- about 470 mm across and 155 mm tall over the lugs (S3, scaled)
- aluminum, 31 lb, printed in 12 hours and post-processed in the field (S1)

## Still guessed

- thicknesses (floor set from the mass)
- the socket size, which must match the jack
- the rib count behind the hub (8 assumed)
- the alloy (Al 6061 assumed)
- **Plausible, not from evidence:** the socket depth and the cross hole through the lugs
- **Plausible, not from evidence:** the hub as a plain cone between the ribs
- **Plausible, not from evidence:** straight-sloped ribs of constant thickness
- **Plausible, not from evidence:** the underside as a flat face

## Model and FT-1

- Bounding box 469.6 × 469.8 × 154.0 mm, volume 5479.2 cm³ (14793.8 g in Al 6061 by handbook density; 14629.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0762x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0714 (up axis z, height 154.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0762 (up axis z, height 154.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0443 (up axis z, height 154.0 mm)
- Fine features: smallest channel/hole 0.762 mm at 0.0762 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: one lug and the socket's rim on the hub top, or a rib's foot at the rim with the pocket floor: about 100 x 47 mm in 11 mm slices, flat on the T3 plate

## Printing it on FT-1

At about 470 x 470 x 170 mm the plate is far too large for FT-1 (a 0.08x copy fits the D40 plate). Full-size pieces:
a rib's foot where it meets the rim and the pocket floor (about 100 x 47 mm, in 11 mm slices), or the hub's top
with one lug and part of the socket rim. The real part is cold-sprayed aluminum (6061 assumed); AlSi10Mg is the
LPBF stand-in.
