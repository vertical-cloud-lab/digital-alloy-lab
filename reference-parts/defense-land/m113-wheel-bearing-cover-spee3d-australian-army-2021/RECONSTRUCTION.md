# M113 road-wheel bearing cover (hub cap), cold-spray printed in the field at Exercise Koolendong 2021: reconstruction

Cap over the outer end of an M113 road-wheel hub, keeping dirt and water out of the wheel bearing. The Australian Army reported it as often damaged by trees when the vehicle drives through bushland (S1). During Exercise Koolendong 2021 at the Bradshaw Field Training Area, the 1st Combat Service Support Battalion printed it on a WarpSPEE3D moved 600 km into the field (29 minutes, 2 kg), and SPEE3D's photo shows it being bolted onto an M113 road wheel (S2).

Catalog row `m113-wheel-bearing-cover-spee3d-australian-army-2021` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D WarpSPEE3D), flange machined, material CP copper. **Fidelity C**: shape and size read from SPEE3D's photo of the cover being bolted onto an M113 road-wheel hub (S2), scaled from the hand and the cover's bolt heads (about 0.40 mm/px, +-15 %) and checked against the wheel nuts and hub of the 610 mm road wheel. The alloy is not published: copper is assumed from the pink-mauve as-sprayed boss and the dark, pink-speckled copper look of the exhaust pipe printed in the same exercise; the stated 2 kg also needs a copper-density alloy (the model is about 1.5 kg in copper; in aluminum it would be about 0.45 kg, a quarter of the stated mass). Aluminum bronze is the other candidate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`m113-wheel-bearing-cover-spee3d-australian-army-2021.step`](m113-wheel-bearing-cover-spee3d-australian-army-2021.step), [`m113-wheel-bearing-cover-spee3d-australian-army-2021.stl`](m113-wheel-bearing-cover-spee3d-australian-army-2021.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Australian military 3D prints over a dozen armoured vehicle parts in the field](https://3dprint.com/286608/australian-military-3d-prints-over-a-dozen-armoured-vehicle-parts-in-the-field/) (3DPrint.com, 2021-11-09) | copyrighted, cited only | 'One of the parts created was a wheel bearing cover, which is often damaged by trees when driven through bushland'; 'The two-kilogram component was printed in just 29 minutes' |
| S2 | [Australian Army pushes SPEE3D 3D printer to the limit with latest field test](https://3dprintingindustry.com/news/australian-army-pushes-spee3d-3d-printer-to-the-limit-with-latest-field-test-198827/) (3D Printing Industry, 2021-11-01) | copyrighted, cited only (photo kept out of the repo) | photo 'A 3D printed wheel bearing cover installed on the M113. Photo via SPEE3D.' (1536 x 1024 px): a hand holds the cover against the road-wheel hub while its four corner bolts are run in; shape, proportions and scale are read from it (the hand, the bolt heads, and the wheel nuts and hub of the 610 mm road wheel) |
| S3 | [Australian Army succeeds in producing AM armoured vehicle parts in the field](https://www.metal-am.com/australian-army-succeeds-in-producing-am-armoured-vehicle-parts-in-the-field/) (Metal AM, 2021-11) | copyrighted, cited only | second account (exhaust pipe and the 2 kg wheel bearing cover, 29 minutes) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 shows the cover held against the hub while its four corner bolts are run in (the heads still stand off the
   flange). The cover's face is seen about 64 deg off its axis: its bolt pattern spans 100 px across and 227 px up
   and down.
2. Scale at the cover from the index finger (about 18 mm over 50 px) and the bolt heads (about 16 mm across corners
   over 32-40 px): about 0.40 mm/px. The wheel nuts (about 26 mm across flats) and the hub (about 160 mm) at that
   scale fit the 610 mm road wheel, whose rim runs off the frame.
3. Read at that scale: flange about 130 mm square with large corner radii, bolts on a 91 mm square, a raised boss
   about 90 mm square between them, flange about 8 mm thick.
4. The underside recess is assumed (a cap must clear the bearing nut); the boss height is set so the model lands
   near the stated 2 kg in copper (about 1.5 kg finished; cold spray prints carry a machining allowance).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_w` | 130 mm | S2 photo, the flange spans about 328 px top to bottom at about 0.40 mm/px — sets the scale of the rest | +-15 % |
| `corner_r` | 28 mm | S2, generously rounded flange corners (about 0.2 of the flange width) | +-30 % |
| `flange_t` | 8 mm | S2, the flange's side face shows about 17 px wide at about 64 deg obliquity | +-40 % |
| `bolt_sq` | 91 mm | S2, the bolts sit 227 px apart top to bottom (square pattern assumed) | +-15 % |
| `bolt_hole` | 10 mm | est.: clearance for the 5/16-3/8 in hex bolts seen in S2 | +-2 mm |
| `boss_w` | 90 mm | S2, the as-sprayed raised boss spans about the bolt spacing, its corners clear of the bolt heads | +-15 % |
| `boss_r` | 24 mm | S2, the boss corners are rounded clear of the bolts | +-40 % |
| `boss_h` | 14 mm | est.: the boss's side wall reads about 5-15 mm in S2; chosen so the mass check lands near the stated 2 kg | +-50 % |
| `pocket_d` | 72 mm | est.: a round recess under the boss to clear the hub's bearing nut and spindle end (not visible in S2) | +-25 % |
| `roof` | 8 mm | est.: wall left over the recess | +-50 % |

## What the evidence pins down

- a rounded-square flange with four corner bolts and a raised, rounded-square boss left as-sprayed while the flange is machined (S2)
- about 130 mm across, bolted to the end of the road-wheel hub inside the ring of wheel nuts (S2)
- 2 kg, printed in 29 minutes (S1, S3)

## Still guessed

- the alloy (copper assumed)
- thicknesses (flange, boss, roof)
- bolt size and pattern (square assumed from three visible bolts)
- any spigot or gasket groove on the seating face
- **Plausible, not from evidence:** the round recess under the boss and its depth (the inside is not visible)
- **Plausible, not from evidence:** the boss height
- **Plausible, not from evidence:** edge breaks and the boss's top fillet

## Model and FT-1

- Bounding box 130.0 × 130.0 × 22.0 mm, volume 175.6 cm³ (1573.0 g in CP copper by handbook density; 468.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.361x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.361 (up axis z, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.223 (up axis z, height 22.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.13 (up axis z, height 22.0 mm)
- Fine features: none flagged
- Full-size section that fits: one flange corner with its bolt hole and the boss edge, about 65 x 47 mm, sliced to 11 mm, flat on the T3 plate

## Printing it on FT-1

At about 130 x 130 x 22 mm the cover does not fit FT-1's beds at full size; a 0.36x copy fits the T3 plate lying
flat (its height then drops to about 8 mm). The useful full-size piece is a flange corner with its bolt hole, the
corner radius and the foot of the boss, about 65 x 47 mm and 11 mm tall, flat on the T3 plate. The real part is
cold-sprayed (copper assumed); an LPBF copy in a copper alloy (CuCrZr, GRCop) or AlSi10Mg tests the geometry, not
the process.
