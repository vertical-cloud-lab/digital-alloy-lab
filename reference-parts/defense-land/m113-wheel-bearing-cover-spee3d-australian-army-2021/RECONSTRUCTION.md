# M113 road-wheel bearing cover (hub cap), cold-spray printed in the field at Exercise Koolendong 2021: reconstruction

Cap over the outer end of an M113 road-wheel hub, keeping dirt and water out of the wheel bearing. The Australian Army reported it as often damaged by trees when the vehicle drives through bushland (S1). During Exercise Koolendong 2021 at the Bradshaw Field Training Area, the 1st Combat Service Support Battalion printed it on a WarpSPEE3D moved 600 km into the field (29 minutes, 2 kg), and SPEE3D's photos show it being bolted onto an M113 road wheel (S2, S4).

Catalog row `m113-wheel-bearing-cover-spee3d-australian-army-2021` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D WarpSPEE3D), flange machined, material CP copper. **Fidelity C**: shape read from SPEE3D's close-up of the cover being bolted onto an M113 road-wheel hub (S2) and sized from SPEE3D's wide photo of the same fitting with the whole 610 mm road wheel in view (S4). The two photos disagree on size (about 87 mm from the wheel, about 130 mm from the finger and bolt heads in the close-up), so the 110 mm flange carries +-20 %. The alloy is not published: copper is assumed from the pink-mauve as-sprayed boss and the dark, pink-speckled look of the exhaust pipe printed in the same exercise; the stated 2 kg (as printed, 29 minutes at up to 100 g/min) also points to a copper-density alloy, since the finished model is about 1.1 kg in copper but only 0.3 kg in aluminum. Aluminum bronze is the other candidate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`m113-wheel-bearing-cover-spee3d-australian-army-2021.step`](m113-wheel-bearing-cover-spee3d-australian-army-2021.step), [`m113-wheel-bearing-cover-spee3d-australian-army-2021.stl`](m113-wheel-bearing-cover-spee3d-australian-army-2021.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Australian military 3D prints over a dozen armoured vehicle parts in the field](https://3dprint.com/286608/australian-military-3d-prints-over-a-dozen-armoured-vehicle-parts-in-the-field/) (3DPrint.com, 2021-11-09) | copyrighted, cited only | 'One of the parts created was a wheel bearing cover, which is often damaged by trees when driven through bushland'; 'The two-kilogram component was printed in just 29 minutes' |
| S2 | [Australian Army pushes SPEE3D 3D printer to the limit with latest field test](https://3dprintingindustry.com/news/australian-army-pushes-spee3d-3d-printer-to-the-limit-with-latest-field-test-198827/) (3D Printing Industry, 2021-11-01) | copyrighted, cited only (photo kept out of the repo) | close-up photo 'A 3D printed wheel bearing cover installed on the M113. Photo via SPEE3D.' (1536 x 1024 px): a hand holds the cover against the road-wheel hub while its four corner bolts are run in; shape and proportions are read from it |
| S3 | [Australian Army succeeds in producing AM armoured vehicle parts in the field](https://www.metal-am.com/australian-army-succeeds-in-producing-am-armoured-vehicle-parts-in-the-field/) (Metal AM, 2021-11) | copyrighted, cited only | second account (exhaust pipe and the 2 kg wheel bearing cover, 29 minutes) |
| S4 | [Australian Army trial proves metal armored vehicle parts can be 3D printed and certified in the field (media release and photos)](https://www.spee3d.com/australian-army-trial-proves-metal-armored-vehicle-parts-can-be-3d-printed-and-certified-in-the-field/) (SPEE3D, 2021-11-01) | copyrighted, cited only (photo kept out of the repo) | 'The two-kilogram wheel bearing cover was printed in just 29 minutes'; parts were printed, heat treated, machined, tested and validated in the field; wide photo (1920 x 1280 px) of a soldier fitting the cover with the whole 610 mm road wheel in view, used for scale |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 shows the cover held against the hub while its four corner bolts are run in (the heads still stand off the
   flange). Read there as ratios of the flange (315 px): bolt pattern 0.72, raised boss 0.69, corner radius about 0.2.
2. Size: in S4 the whole road wheel is in view (610 mm tire, about 780 px across); the flange's sides span 110-127 px,
   about 87 mm at the cover. S2's index finger (about 18 mm over 43 px) and bolt heads give about 130 mm, but with
   strong perspective. A 110 mm flange is drawn (+-20 %): bolts on a 78 mm square, a 76 mm boss 14 mm tall, a 7 mm
   flange.
3. The underside recess is assumed (a cap must clear the bearing nut). The finished model is about 1.1 kg in copper;
   the stated 2 kg is read as the as-printed mass, with the cold-spray machining allowance still on.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_w` | 110 mm | S4 wide photo against the 610 mm road wheel gives about 87 mm; S2 close-up (finger, bolt heads) about 130 mm; taken between them — sets the scale of the rest | +-20 % |
| `corner_r` | 22 mm | S2, generously rounded flange corners (about 0.2 of the flange width) | +-30 % |
| `flange_t` | 7 mm | S2, the flange's side face shows about 17 px wide at about 64 deg obliquity | +-40 % |
| `bolt_sq` | 78 mm | S2, the bolts sit 227 px apart over a 315 px flange (0.72; square pattern assumed) | +-20 % |
| `bolt_hole` | 8.5 mm | est.: clearance for the 1/4-5/16 in hex bolts seen in S2 (heads about 11-14 mm across corners at this scale) | +-2 mm |
| `boss_w` | 76 mm | S2, the as-sprayed raised boss spans about 0.69 of the flange, its corners clear of the bolt heads | +-20 % |
| `boss_r` | 20 mm | S2, the boss corners are rounded clear of the bolts | +-40 % |
| `boss_h` | 14 mm | S2, the boss's lit side wall reads about 13-19 mm at this scale | +-40 % |
| `pocket_d` | 58 mm | est.: a round recess under the boss to clear the hub's bearing nut and spindle end (not visible) | +-25 % |
| `roof` | 7 mm | est.: wall left over the recess | +-50 % |

## What the evidence pins down

- a rounded-square flange with four corner bolts and a raised, rounded-square boss left as-sprayed while the flange is machined (S2)
- about 90-130 mm across, bolted to the end of the road-wheel hub inside the ring of wheel nuts, beside the hub's plug (S2, S4)
- 2 kg, printed in 29 minutes (S1, S3, S4)
- printed, heat treated, machined, tested and validated in the field (S4)

## Still guessed

- the alloy (copper assumed)
- thicknesses (flange, boss, roof)
- bolt size and pattern (square assumed from three visible bolts)
- any spigot or gasket groove on the seating face
- **Plausible, not from evidence:** the round recess under the boss and its depth (the inside is not visible)
- **Plausible, not from evidence:** the boss height
- **Plausible, not from evidence:** edge breaks and the boss's top fillet

## Model and FT-1

- Bounding box 110.0 × 110.0 × 21.0 mm, volume 118.2 cm³ (1059.4 g in CP copper by handbook density; 315.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.427x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.427 (up axis z, height 21.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.261 (up axis z, height 21.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.151 (up axis z, height 21.0 mm)
- Fine features: none flagged
- Full-size section that fits: one flange corner with its bolt hole and the boss edge, about 55 x 47 mm, sliced to 11 mm, flat on the T3 plate

## Printing it on FT-1

At about 110 x 110 x 21 mm the cover does not fit FT-1's beds at full size; a 0.43x copy fits the T3 plate lying
flat. The useful full-size piece is a flange corner with its bolt hole, the corner radius and the foot of the boss,
about 55 x 47 mm and 11 mm tall, flat on the T3 plate. The real part is cold-sprayed (copper assumed); an LPBF copy
in a copper alloy (CuCrZr, GRCop) or AlSi10Mg tests the geometry, not the process.
