# Twist-collar cup: CAD checks

Written by `robot/cad_r.py` from `robot/params_r.py`.

## Masses

| Part | Material | Mass (kg) |
|---|---|---:|
| adapter (316L, from 4 in bar) | 316L | 0.702 |
| adapter pins (3) | 416 | 0.007 |
| radial O-ring AS568-235 (FKM) | FKM | 0.004 |
| pot body (spigot ring + tube + end cap) | 316L | 1.089 |
| retaining ring (carbon spring steel, R10) | steel | 0.014 |
| catch puck | 304 | 0.736 |
| liner | 304 | 0.375 |
| twist collar | C95400 | 0.601 |
| lid (6061) | 6061 | 0.481 |
| lid pins (3) | 416 | 0.007 |
| lid O-ring AS568-235 (FKM) | FKM | 0.004 |
| check valve R11 (envelope) | 316 | 0.099 |
| lid station: fork's lower plate and dowel | 6061 | 0.292 |
| lid station: fork's top plate | 6061 | 0.459 |
| lid station: fork's back plate | 6061 | 0.092 |
| lid station: arm and gusset | 6061 | 0.293 |
| lid station: post | 6061 | 1.192 |
| lid station: foot | 6061 | 1.080 |
| pot stand 0 | 6061 | 2.851 |
| pot stand 1 | 6061 | 0.202 |
| pot stand 2 | 6061 | 0.020 |
| pot stand 3 | 6061 | 0.202 |
| pot stand 4 | 6061 | 0.020 |
| pot stand 5 | 6061 | 0.009 |

Pot, empty, with puck, liner, collar and ring: **2.84 kg**; lid 0.59 kg; fingertips 0.28 kg the pair (6061); the adapter that stays on the machine 0.71 kg.

## Seated and locked: overlaps between parts

None: every cup part against every other and against the machine (the pins pressed into their holes are left out).

## The remove-and-refit sweeps (fixed arm, lid station at the machine)

129 states, 0 with an overlap. **At the cone:** the tool comes in open and 4.5 mm low, lifts its ribs into the collar's notches and closes; the collar turns 45 → 0° while the helix lowers the pot 6 mm; the pot drops to 18.5 mm below seated; it slides out to y = -260, under the lid station (its lid's axis at y = -260, 180 mm above the adapter's frame). Each state checks the pot, collar, ring, puck, liner, fingertips, 2F-85, tool changer and wrist against the adapter, its pins and O-ring, the cone, the KF hardware and side port, the couplings, rails, cabinet, chamber, floor and the station with a lid in it, and the tool against the pot it carries. **Cone to lid:** the pot rises 180 mm under the lid. **At the lid station:** it rises into the lid and the collar turns 0 → 45°; then the lidded pot lifts 0.5 mm and slides 170 mm out of the fork with its valve. **Refit lane:** the clean pot comes down 170 mm in front of the station and slides in under it; from y = -260 on, refit is the cone's states backwards. **160 mm case:** slide out 125 mm, rise 115 mm, go forward under the station, rise to the lid; refit comes in under the station at that height, drops in front of the cone and slides in; all against a low obstacle from y = -190 forward, 65 mm tall (a guess until measuring-sheet item 1 is taken). **Pot stand:** the full lidded pot goes down into one nest, the clean pot comes up out of the other.

In the 160 mm case the closest the pot, collar or tool comes to the obstacle is 10.0 mm (UR wrist 3, short: slide out); the normal 260 mm slide would run catch puck, liner, pot body (spigot ring + tube + end cap) into it.

The lid sitting in its station, against the fork's plates and dowel (its pins pressed into their holes left out): no overlaps.

| At | Step | Collar (°) | Pot dz | Pot dy | Tool yaw | Tool dy | Tool dz | Gap | Overlaps |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| cone | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -260.0 | -4.5 | 85.0 | none |
| cone | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -227.5 | -4.5 | 85.0 | none |
| cone | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -195.0 | -4.5 | 85.0 | none |
| cone | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -162.5 | -4.5 | 85.0 | none |
| cone | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -130.0 | -4.5 | 85.0 | none |
| cone | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -97.5 | -4.5 | 85.0 | none |
| cone | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -65.0 | -4.5 | 85.0 | none |
| cone | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -32.5 | -4.5 | 85.0 | none |
| cone | tool in | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | -4.5 | 85.0 | none |
| cone | tool up | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | -3.0 | 85.0 | none |
| cone | tool up | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | -1.5 | 85.0 | none |
| cone | tool up | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | 0.0 | 85.0 | none |
| cone | unlock | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 42.5 | 0.84 | 0.0 | 20.0 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 40.0 | 0.99 | 0.0 | 17.5 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 37.5 | 0.56 | 0.0 | 15.0 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 35.0 | 0.12 | 0.0 | 12.5 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 32.5 | -0.32 | 0.0 | 10.0 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 30.0 | -0.75 | 0.0 | 7.5 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 27.5 | -1.19 | 0.0 | 5.0 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 25.0 | -1.63 | 0.0 | 2.5 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 22.5 | -2.07 | 0.0 | 0.0 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 20.0 | -2.5 | 0.0 | -2.5 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 17.5 | -2.94 | 0.0 | -5.0 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 15.0 | -3.38 | 0.0 | -7.5 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 12.5 | -3.81 | 0.0 | -10.0 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 10.0 | -4.25 | 0.0 | -12.5 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 7.5 | -4.69 | 0.0 | -15.0 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 5.0 | -5.13 | 0.0 | -17.5 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 2.5 | -5.56 | 0.0 | -20.0 | 0.0 | 0.0 | 79.0 | none |
| cone | unlock | 0.0 | -6.0 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | drop | 0.0 | -8.08 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | drop | 0.0 | -10.17 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | drop | 0.0 | -12.25 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | drop | 0.0 | -14.33 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | drop | 0.0 | -16.42 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | drop | 0.0 | -18.5 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | slide out | 0.0 | -18.5 | -32.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | slide out | 0.0 | -18.5 | -65.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | slide out | 0.0 | -18.5 | -97.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | slide out | 0.0 | -18.5 | -130.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | slide out | 0.0 | -18.5 | -162.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | slide out | 0.0 | -18.5 | -195.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | slide out | 0.0 | -18.5 | -227.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone | slide out | 0.0 | -18.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone to lid | rise to the lid | 0.0 | 1.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone to lid | rise to the lid | 0.0 | 21.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone to lid | rise to the lid | 0.0 | 41.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone to lid | rise to the lid | 0.0 | 61.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone to lid | rise to the lid | 0.0 | 81.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone to lid | rise to the lid | 0.0 | 101.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone to lid | rise to the lid | 0.0 | 121.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone to lid | rise to the lid | 0.0 | 141.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| cone to lid | rise to the lid | 0.0 | 161.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | up into the lid | 0.0 | -18.5 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | up into the lid | 0.0 | -16.42 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | up into the lid | 0.0 | -14.33 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | up into the lid | 0.0 | -12.25 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | up into the lid | 0.0 | -10.17 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | up into the lid | 0.0 | -8.08 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 0.0 | -6.0 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 2.5 | -5.56 | 0.0 | -20.0 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 5.0 | -5.13 | 0.0 | -17.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 7.5 | -4.69 | 0.0 | -15.0 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 10.0 | -4.25 | 0.0 | -12.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 12.5 | -3.81 | 0.0 | -10.0 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 15.0 | -3.38 | 0.0 | -7.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 17.5 | -2.94 | 0.0 | -5.0 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 20.0 | -2.5 | 0.0 | -2.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 22.5 | -2.07 | 0.0 | 0.0 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 25.0 | -1.63 | 0.0 | 2.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 27.5 | -1.19 | 0.0 | 5.0 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 30.0 | -0.75 | 0.0 | 7.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 32.5 | -0.32 | 0.0 | 10.0 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 35.0 | 0.12 | 0.0 | 12.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 37.5 | 0.56 | 0.0 | 15.0 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 40.0 | 0.99 | 0.0 | 17.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 42.5 | 0.84 | 0.0 | 20.0 | 0.0 | 0.0 | 79.0 | none |
| lid station | lock the lid | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lidded pot out | 45.0 | 0.5 | 0.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lidded pot out | 45.0 | 0.5 | -21.2 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lidded pot out | 45.0 | 0.5 | -42.5 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lidded pot out | 45.0 | 0.5 | -63.8 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lidded pot out | 45.0 | 0.5 | -85.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lidded pot out | 45.0 | 0.5 | -106.2 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lidded pot out | 45.0 | 0.5 | -127.5 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lidded pot out | 45.0 | 0.5 | -148.8 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid station | lidded pot out | 45.0 | 0.5 | -170.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| refit lane | refit: down in front | 0.0 | 260.0 | -430.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| refit lane | refit: down in front | 0.0 | 213.58 | -430.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| refit lane | refit: down in front | 0.0 | 167.17 | -430.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| refit lane | refit: down in front | 0.0 | 120.75 | -430.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| refit lane | refit: down in front | 0.0 | 74.33 | -430.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| refit lane | refit: down in front | 0.0 | 27.92 | -430.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| refit lane | refit: down in front | 0.0 | -18.5 | -430.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| refit lane | refit: in under the station | 0.0 | -18.5 | -387.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| refit lane | refit: in under the station | 0.0 | -18.5 | -345.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| refit lane | refit: in under the station | 0.0 | -18.5 | -302.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| refit lane | refit: in under the station | 0.0 | -18.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: slide out | 0.0 | -18.5 | -25.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: slide out | 0.0 | -18.5 | -50.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: slide out | 0.0 | -18.5 | -75.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: slide out | 0.0 | -18.5 | -100.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: slide out | 0.0 | -18.5 | -125.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: rise | 0.0 | 10.25 | -125.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: rise | 0.0 | 39.0 | -125.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: rise | 0.0 | 67.75 | -125.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: rise | 0.0 | 96.5 | -125.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: forward | 0.0 | 96.5 | -158.8 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: forward | 0.0 | 96.5 | -192.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: forward | 0.0 | 96.5 | -226.2 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: forward | 0.0 | 96.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: rise to the lid | 0.0 | 118.17 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: rise to the lid | 0.0 | 139.83 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short: rise to the lid | 0.0 | 161.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short refit: in under the station | 0.0 | 96.5 | -430.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short refit: in under the station | 0.0 | 96.5 | -387.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short refit: in under the station | 0.0 | 96.5 | -345.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| 160 mm case | short refit: in under the station | 0.0 | 96.5 | -302.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| pot stand | full pot: into its nest | 45.0 | 60.0 | 0.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| pot stand | full pot: into its nest | 45.0 | 45.0 | 0.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| pot stand | full pot: into its nest | 45.0 | 30.0 | 0.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| pot stand | full pot: into its nest | 45.0 | 15.0 | 0.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| pot stand | full pot: into its nest | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| pot stand | clean pot: out of its nest | 0.0 | 0.0 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| pot stand | clean pot: out of its nest | 0.0 | 15.0 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| pot stand | clean pot: out of its nest | 0.0 | 30.0 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| pot stand | clean pot: out of its nest | 0.0 | 45.0 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| pot stand | clean pot: out of its nest | 0.0 | 60.0 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |

## Clearances (mm)

```json
{
 "along_the_path_mm": {
  "pins_to_collar": 0.18,
  "collar_to_adapter": 0.5,
  "pot_to_floor": 7.5,
  "tool_to_couplings": 6.06,
  "tool_to_floor": 75.0
 },
 "seated_mm": {
  "collar_OD_to_couplings_radial": 6.5,
  "pot_bottom_to_floor": 26.0,
  "pot_bottom_to_floor_while_sliding_out": 7.5,
  "spigot_top_to_adapter_bottom_while_sliding": 3.04,
  "collar_top_to_pin_bottom_while_sliding": 4.5,
  "seat_gap_hanging": 1.0,
  "shoulder_to_adapter_bottom": 1.54,
  "collar_wall_to_pin_band_radial": 0.5,
  "ledge_to_retaining_ring_radial": 1.35,
  "pad_to_tube_radial": 1.4
 },
 "slot": {
  "mean_r": 53.0,
  "helix_end_deg": 40.03,
  "dwell_end_deg": 42.03,
  "pocket_deg": 45.0,
  "helix_angle_deg": 10.71,
  "depth_helix_start": 5.0,
  "depth_helix_end": 12.0,
  "depth_seated": 11.0,
  "drop_needed_spigot": 15.46,
  "drop_needed_collar": 14.0,
  "drop_used": 18.5
 }
}
```
