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

Pot, empty, with puck, liner, collar and ring: **2.84 kg**; lid 0.59 kg; fingertips 0.28 kg the pair (6061); the adapter that stays on the machine 0.71 kg.

## Seated and locked: overlaps between parts

None: every cup part against every other and against the machine (the pins pressed into their holes are left out).

## The remove-and-refit sweep

99 states, 0 with an overlap. At the machine: the tool comes in open and 4.5 mm low, lifts its ribs into the collar's notches and closes; the collar turns 45 → 0° while the helix lowers the pot 6 mm; the pot drops to 18.5 mm below seated; it slides out to y = -260. Each state checks the pot, collar, ring, puck, liner, fingertips, 2F-85, tool changer and wrist against the adapter, its pins and O-ring, the cone, the KF hardware and side port, the couplings, rails, cabinet, chamber and floor, and the tool against the pot it carries. The same states run at the lid fork, and then the lidded pot leaves it: up 0.5 mm and out to y = -260 with the lid and its check valve, against the fork's plates and dowel. Refit is the same states backwards.

The lid sitting in its fork, against the fork's plates and dowel (its pins pressed into their holes left out): no overlaps.

| At | Step | Collar (°) | Pot dz | Pot dy | Tool yaw | Tool dy | Tool dz | Gap | Overlaps |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| machine | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -260.0 | -4.5 | 85.0 | none |
| machine | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -227.5 | -4.5 | 85.0 | none |
| machine | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -195.0 | -4.5 | 85.0 | none |
| machine | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -162.5 | -4.5 | 85.0 | none |
| machine | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -130.0 | -4.5 | 85.0 | none |
| machine | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -97.5 | -4.5 | 85.0 | none |
| machine | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -65.0 | -4.5 | 85.0 | none |
| machine | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -32.5 | -4.5 | 85.0 | none |
| machine | tool in | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | -4.5 | 85.0 | none |
| machine | tool up | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | -3.0 | 85.0 | none |
| machine | tool up | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | -1.5 | 85.0 | none |
| machine | tool up | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | 0.0 | 85.0 | none |
| machine | unlock | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 42.5 | 0.84 | 0.0 | 20.0 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 40.0 | 0.99 | 0.0 | 17.5 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 37.5 | 0.56 | 0.0 | 15.0 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 35.0 | 0.12 | 0.0 | 12.5 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 32.5 | -0.32 | 0.0 | 10.0 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 30.0 | -0.75 | 0.0 | 7.5 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 27.5 | -1.19 | 0.0 | 5.0 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 25.0 | -1.63 | 0.0 | 2.5 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 22.5 | -2.07 | 0.0 | 0.0 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 20.0 | -2.5 | 0.0 | -2.5 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 17.5 | -2.94 | 0.0 | -5.0 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 15.0 | -3.38 | 0.0 | -7.5 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 12.5 | -3.81 | 0.0 | -10.0 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 10.0 | -4.25 | 0.0 | -12.5 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 7.5 | -4.69 | 0.0 | -15.0 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 5.0 | -5.13 | 0.0 | -17.5 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 2.5 | -5.56 | 0.0 | -20.0 | 0.0 | 0.0 | 79.0 | none |
| machine | unlock | 0.0 | -6.0 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | drop | 0.0 | -8.08 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | drop | 0.0 | -10.17 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | drop | 0.0 | -12.25 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | drop | 0.0 | -14.33 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | drop | 0.0 | -16.42 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | drop | 0.0 | -18.5 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | slide out | 0.0 | -18.5 | -32.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | slide out | 0.0 | -18.5 | -65.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | slide out | 0.0 | -18.5 | -97.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | slide out | 0.0 | -18.5 | -130.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | slide out | 0.0 | -18.5 | -162.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | slide out | 0.0 | -18.5 | -195.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | slide out | 0.0 | -18.5 | -227.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| machine | slide out | 0.0 | -18.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -260.0 | -4.5 | 85.0 | none |
| lid fork | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -227.5 | -4.5 | 85.0 | none |
| lid fork | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -195.0 | -4.5 | 85.0 | none |
| lid fork | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -162.5 | -4.5 | 85.0 | none |
| lid fork | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -130.0 | -4.5 | 85.0 | none |
| lid fork | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -97.5 | -4.5 | 85.0 | none |
| lid fork | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -65.0 | -4.5 | 85.0 | none |
| lid fork | tool in | 45.0 | 0.0 | 0.0 | 22.5 | -32.5 | -4.5 | 85.0 | none |
| lid fork | tool in | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | -4.5 | 85.0 | none |
| lid fork | tool up | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | -3.0 | 85.0 | none |
| lid fork | tool up | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | -1.5 | 85.0 | none |
| lid fork | tool up | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | 0.0 | 85.0 | none |
| lid fork | unlock | 45.0 | 0.0 | 0.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 42.5 | 0.84 | 0.0 | 20.0 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 40.0 | 0.99 | 0.0 | 17.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 37.5 | 0.56 | 0.0 | 15.0 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 35.0 | 0.12 | 0.0 | 12.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 32.5 | -0.32 | 0.0 | 10.0 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 30.0 | -0.75 | 0.0 | 7.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 27.5 | -1.19 | 0.0 | 5.0 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 25.0 | -1.63 | 0.0 | 2.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 22.5 | -2.07 | 0.0 | 0.0 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 20.0 | -2.5 | 0.0 | -2.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 17.5 | -2.94 | 0.0 | -5.0 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 15.0 | -3.38 | 0.0 | -7.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 12.5 | -3.81 | 0.0 | -10.0 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 10.0 | -4.25 | 0.0 | -12.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 7.5 | -4.69 | 0.0 | -15.0 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 5.0 | -5.13 | 0.0 | -17.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 2.5 | -5.56 | 0.0 | -20.0 | 0.0 | 0.0 | 79.0 | none |
| lid fork | unlock | 0.0 | -6.0 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | drop | 0.0 | -8.08 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | drop | 0.0 | -10.17 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | drop | 0.0 | -12.25 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | drop | 0.0 | -14.33 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | drop | 0.0 | -16.42 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | drop | 0.0 | -18.5 | 0.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | slide out | 0.0 | -18.5 | -32.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | slide out | 0.0 | -18.5 | -65.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | slide out | 0.0 | -18.5 | -97.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | slide out | 0.0 | -18.5 | -130.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | slide out | 0.0 | -18.5 | -162.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | slide out | 0.0 | -18.5 | -195.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | slide out | 0.0 | -18.5 | -227.5 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | slide out | 0.0 | -18.5 | -260.0 | -22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | lidded pot out | 45.0 | 0.5 | 0.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | lidded pot out | 45.0 | 0.5 | -32.5 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | lidded pot out | 45.0 | 0.5 | -65.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | lidded pot out | 45.0 | 0.5 | -97.5 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | lidded pot out | 45.0 | 0.5 | -130.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | lidded pot out | 45.0 | 0.5 | -162.5 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | lidded pot out | 45.0 | 0.5 | -195.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | lidded pot out | 45.0 | 0.5 | -227.5 | 22.5 | 0.0 | 0.0 | 79.0 | none |
| lid fork | lidded pot out | 45.0 | 0.5 | -260.0 | 22.5 | 0.0 | 0.0 | 79.0 | none |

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
