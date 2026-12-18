# The 161 mm rod and the M50C's deep end: thermal re-run (2026-12-09)

[`thermal_module.py`](../../thermal_module.py) re-run after two changes in [`cad/module_params.py`](../../../cad/module_params.py) (tensile-bars.md §10.4):

- **One rod for every module.** `ROD_L` is 161 mm, was 91, so that the M50C's rod end clears its gland plate at the +8 mm overtravel. On S25, M50 and L75 the rod, its end and the Z coupling now sit 70 mm lower: the coupling face is at z −211 with the plate at z_p 0 (was −141), 105 mm under the gland plate instead of 35.
- **The M50C**, the M50 with a 110 mm stroke. Its tube ends 2 mm below its deepest build position, at z −162 (the 40 mm modules' at −92), and its "end" cases put the plate at z_p −110, the deep end. Its plate, stack, heaters and seals are the M50's.

Everything else in the model is as before: materials, contact layers, boundary conditions and the stack-screw calibration. All 52 steady cases and 9 transients ran in 17 min (2 workers; the last run, with 41 and 7, took 24 min with 3). "Old" below is the committed thermal.json (91 mm rod), "new" this run. Chamber 25 °C and powder on the plate (ε 0.5) unless a row says otherwise. B3 is rectangular and can't be drawn in this axisymmetric model; [`b3_3d.md`](b3_3d.md) has its 3D model.

## 1. S25, M50 and L75: what the longer rod moved

**Almost nothing but the magnet.** The heater power that holds 200 °C moves by at most 0.05 W, and the losses barely shift: the longer rod sheds 0.02–0.11 W more to the air under the floor, and the module's outside and the floor that much less. The bore seal moves by 0.4 K or less, the spigot O-ring not at all, and the rod-gland O-rings run 0.2–0.8 K cooler. The coupling face, where the NdFeB pot magnet sits, runs 9–23 K cooler: it now hangs 70 mm further below the gland plate, and that extra 70 mm of 316 tube sheds heat to the air before it gets there. At the build end, its hot case, it falls from 48 to 30 °C (S25), 59 to 35 °C (M50), 57 to 35 °C (L75).

| Module, position | Heater (W) | Into the chamber (W) | Module outside under the floor (W) | Rod and coupling face (W) | Bore seal (°C) | Spigot O-ring (°C) | Rod-gland O-rings (°C) | Coupling face, magnet (°C) |
|---|---|---|---|---|---|---|---|---|
| S25, build start (z_p 0) | 44.7 → 44.7 | 42.1 → 42.1 | 2.5 → 2.5 | 0.10 → 0.13 | 69.8 → 69.8 | 39.2 → 39.2 | 44.8 → 44.4 | 36.3 → **27.5** |
| S25, build end (z_p −40) | 30.0 → 30.0 | 21.5 → 21.5 | 7.8 → 7.8 | 0.63 → 0.65 | 120.5 → 120.3 | 32.6 → 32.6 | 114.5 → 114.3 | 47.8 → **29.6** |
| M50, build start (z_p 0) | 72.9 → 72.9 | 68.3 → 68.2 | 4.4 → 4.3 | 0.25 → 0.36 | 74.5 → 74.3 | 47.7 → 47.7 | 49.7 → 48.9 | 41.6 → **30.6** |
| M50, build end (z_p −40) | 52.1 → 52.1 | 37.3 → 37.3 | 13.5 → 13.4 | 1.34 → 1.45 | 118.3 → 117.9 | 38.0 → 38.0 | 113.3 → 112.8 | 58.7 → **35.4** |
| L75, build start (z_p 0) | 98.0 → 98.0 | 92.6 → 92.6 | 5.2 → 5.1 | 0.22 → 0.32 | 69.0 → 68.9 | 56.4 → 56.4 | 46.9 → 46.3 | 39.6 → **29.9** |
| L75, build end (z_p −40) | 71.9 → 71.9 | 51.9 → 51.9 | 18.7 → 18.6 | 1.26 → 1.37 | 113.9 → 113.7 | 41.8 → 41.8 | 109.0 → 108.6 | 57.0 → **34.9** |

Heat-up from 25 °C at the installed power with the plate at z_p 0, and cool-down with the heaters off from the build-end steady state to the 50 °C door interlock (the heat-up stops counting when the plate center reaches 200 °C):

| Module | Heat-up, installed power | Block when the plate reaches 200 °C | Cool-down to 50 °C |
|---|---|---|---|
| S25 (100 W) | 1.27 → 1.27 min | 242 → 242 °C | 16.3 → 16.3 min |
| M50 (150 W) | 3.36 → 3.36 min | 211 → 211 °C | 28.9 → 28.7 min |
| L75 (250 W) | 4.06 → 4.06 min | 209 → 209 °C | 41.3 → 41.2 min |
| L75 at the suggested 150 W | 8.75 → 8.75 min | 205 → 205 °C | – |

The heat-up doesn't change: the plate, block and spigot set it, and the rod is far from them. The cool-downs are 2–9 s shorter, from the rod's extra surface.

**One conclusion in thermal.md changes.** With the gaps full of powder, the M50 at its build end put the coupling face at 74 °C with the 91 mm rod, inside 10 K of the magnet's 80 °C, and thermal.md asked for a G10 or PEEK washer under the striker or an SH-grade magnet. With the 161 mm rod it is 40 °C, so neither is needed. The rod glands in that case stay where they were (152 → 151 °C, at the 150 °C preferred limit), so the plate-rim wiper is still required. In the Tier B reserve (M50 at 500 °C) the build-end coupling face falls from 50 to 33 °C.

## 2. The M50C: build start and the deep end

| Case | Heater (W) | Into the chamber (W) | of which the floor (W) | Module outside under the floor (W) | Rod (W) | Block max (°C) | Bore seal (°C) | Spigot O-ring (°C) | Rod-gland O-rings (°C) | Coupling face, magnet (°C) | Hot plate clearance (µm) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M50, build start (z_p 0) | 72.9 | 68.2 | 57.0 | 4.3 | 0.36 | 206 | 74.3 | 47.7 | 48.9 | 30.6 | 56 |
| **M50C, build start (z_p 0)** | 72.9 | 68.1 | 56.9 | 4.7 | 0.12 | 206 | 75.2 | 47.7 | 37.5 | 33.2 | 56 |
| M50, build end (z_p −40) | 52.1 | 37.3 | 35.4 | 13.4 | 1.45 | 205 | 117.9 | 38.0 | 112.8 | 35.4 | 82 |
| **M50C, deep end (z_p −110)** | 33.0 | 9.7 | 9.2 | 21.6 | 1.69 | 203 | 130.8 | 28.4 | 125.6 | 37.0 | 97 |
| M50C, build start, 60 °C chamber | 60.7 | 51.4 | 42.2 | 9.1 | 0.20 | 205 | 93.1 | 76.7 | 44.3 | 38.0 | 68 |
| M50, build end, 60 °C chamber | 44.9 | 26.7 | 25.2 | 16.7 | 1.54 | 204 | 122.8 | 69.2 | 117.7 | 36.0 | 88 |
| M50C, deep end, 60 °C chamber | 31.2 | 3.7 | 3.5 | 25.7 | 1.71 | 203 | 132.0 | 61.4 | 126.8 | 37.1 | 99 |

| | M50 | M50C |
|---|---|---|
| Heat-up from 25 °C to 200 °C at 150 W (z_p 0) | 3.4 min | 3.4 min |
| Block when the plate reaches 200 °C | 211 °C | 211 °C |
| Cool-down to 50 °C, heaters off, from its build end (M50 z_p −40, M50C −110) | 29 min | **66 min** |

**At build start the M50C is an M50** (72.9 W, the same seals and spigot O-ring) except below the floor. Its gland plate is 70 mm further from the head, so its rod glands run 11 K cooler (37 °C), while its coupling face runs 2.6 K warmer (33 °C): its rod end is only 35 mm under its gland plate, against the M50's 105, so the rod has less length in the air to cool before the magnet.

**At the deep end (z_p −110) the heater needs less, not more:** 33 W against the M50's 52 W at its 40 mm end and 73 W at the start. The plate then sits 110 mm under the powder plane in the thin 316L tube, far from the floor: only 9 W reach the floor (M50 at −40: 35 W) and 22 W leave through the tube's outside under the floor (13 W). So the build start stays the worst case for the heater, and the M50's three 50 W cartridges are 2.06 times the M50C's worst steady power (73 W; 1.5 times is 109 W).

**The seals get warmer at the deep end, with margin.** The tube round the head is further from the cold floor, so the bore seal reaches 131 °C (132 °C with a 60 °C chamber), the warmest of any Tier A case and 72 K under the felt/PTFE seal's 204 °C. The rod-gland O-rings, with the head 2 mm above the gland plate, reach 126 °C (127 °C): 73 K under FKM's 200 °C rating and 23 K under the 150 °C preferred. The M50 at −40 has 118 and 113 °C. The coupling face reaches 37 °C, 43 K under the magnet's 80 °C. The spigot O-ring runs cool at the deep end (28 °C), since the heat stays below the floor, and the plate keeps 97 µm of hot clearance in the warm tube.

**It cools slowly.** From the deep end the plate takes 66 min to reach the 50 °C door interlock, 38 min longer than the M50 from its build end: it loses only 33 W at 200 °C, through 110 mm of powder above it and the long, thin 316L tube round it. A build that ends at the deep end waits about an hour for the door interlock; a fan on the module under the floor (the jacket section of [`laser_heat.md`](laser_heat.md) has its steady effect) or a purge of cool argon would shorten that. Not modeled here.

**Laser heat makes the deep end the hot case** ([`laser_heat.md`](laser_heat.md): the beam's time-averaged absorbed power, put into the plate). Since the M50C loses only 33 W at the deep end, its heater switches off once the laser puts in about 33 W (the M50 at −40: 51 W). Its sparse layout (25 % of the plate scanned per layer) puts in 45 W and the dense one (70 %) 81 W (108 W in keyhole mode), so near the deep end most builds push the plate past 200 °C with the heater off. Left alone, the block passes the 235 °C latching limit ([`electrical.md`](../../../electrical.md) §9.1), which also opens the laser chain, at about 39 W; the rod-gland O-rings would reach 150 °C at 42 W and FKM's 200 °C at 64 W, and the bore seal its 204 °C at about 62 W. The dense layout would settle the plate near 401 °C, the bore seal near 247 °C and the rod glands near 235 °C (an upper bound: with the plate 110 mm down, some of the heat would leave through the top of the bed instead). The scan software's dwell (electrical.md §9.1: wait at the set point + 3 K before the next layer) keeps the plate near 205 °C, but at the deep end it has to stretch a dense layer's cycle about 2.5 times (81 W in, 33 W out), against about 1.6 times for the M50 at its 40 mm end, so the last part of a dense M50C build runs at well under half speed. The cooling fix of laser_heat.md works here too: a small fan on the module under the floor raises the deep-end loss to 57 W (dwell factor 1.4; with no dwell the dense layout's plate 268 °C, bore seal 98 °C, glands 88 °C), and a water jacket on the tube to 80 W (factor 1.0: plate 206 °C with no dwell, bore seal 54 °C, glands 48 °C). Either way the three 50 W cartridges keep their headroom: with the fan or the jacket the M50C's laser-off loss is at most 80 W.

## 3. Margins against the limits the model checks

Worst over every Tier A case at 200 °C (chamber 25 and 60 °C, powder and bare plate, build start and end):

| Limit | S25 | M50 | L75 | M50C | Worst, new (old) | Margin, new (old) |
|---|---|---|---|---|---|---|
| bore seal, felt/PTFE, 204 °C | 125 | 123 | 119 | 132 | 132 (125) | 72 K (79 K) |
| spigot O-ring, FKM, 200 °C (150 preferred) | 70 | 77 | 84 | 77 | 84 (84) | 66 K to the preferred 150 (66 K) |
| rod-gland O-rings, FKM, 200 °C (150 preferred) | 119 | 118 | 114 | 127 | 127 (119) | 23 K to the preferred 150 (31 K) |
| coupling face, NdFeB magnet, 80 °C | 30 | 36 | 36 | 38 | 38 (61) | 42 K (19 K) |
| heater block, latching limit 235 °C (steady) | 221 | 206 | 204 | 206 | 221 (221) | 14 K (14 K) |
| heater headroom: installed / worst steady power (≥ 1.5) | 100 / 45 W = 2.24 | 150 / 73 W = 2.06 | 250 / 98 W = 2.55 | 150 / 73 W = 2.06 | – | all ≥ 1.5, unchanged |

The rod-gland O-rings' FKM rating (200 °C) leaves 73 K or more in every case; the table measures them against the 150 °C preferred limit. The block row is the steady state. In a full-power heat-up S25's block still reaches 242 °C by the time its plate is at 200 °C, past the 235 °C latching limit (electrical.md §9.1), as before: thermal.md's ramp limit (block capped near 225 °C) stands. The plate clearances are unchanged (start 51 / 56 / 64 µm for S25 / M50 / L75, 56 µm for the M50C).

## 4. What this re-run doesn't cover

- **The port insert.** Since 2026-12-09 the round modules' spigot sits in a 6061 port insert (a plug in the floor's rectangular port, 119 × 100 mm as of this writing, on a 6 mm flange in the floor's rebate), not in a bore in the floor itself. The model still draws the old port: the spigot in the floor with its 0.10 mm fit, and the module flange on the floor's underside. The insert adds one more interface (its flange on the rebate's ceiling, and its plug's 0.10 mm side clearance) between the module and the floor, and the module flange now bears on the insert, not the floor. Most of the build-start power goes that way (M50: 57 of 73 W). A rough hand estimate, not a model result: about 3,000 mm² of the insert flange's top face outside its seal groove at the model's 1500 W/m²K, plus the plug's argon side gap, is about 6 W/K, which would put roughly 10 K more between the M50's module and the floor at 57 W. That would lower the build-start powers here by a few watts (about 3 W on the M50) and warm the spigot and its O-ring by several kelvin. Not re-drawn, since this run changes only the rod and the strokes.
- **`plate_materials.md`** (the plate-material sweep) was not re-run. It is a build-start study, which the rod moves by 0.1 W or less.
- **B3** is in [`b3_3d.md`](b3_3d.md).
