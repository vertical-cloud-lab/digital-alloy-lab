# Chapter 7: what changed since v1

- **The first build** is now on the shallow Ø40 build module carried by the BYU-built screw drive (PR 562), as PR
  505's procedures and PR 511's hopper write it: five 15 mm coupons, 500 layers of 30 µm. The steps keep v1's order
  (the day before, powder into the hopper, the dose, the plate, the recipe and the purge, heat, home and arm, one
  layer, 500 layers, cool and vent, open and depowder, part and plate), with v2's numbers.
- **ftctl's runs are simulated on PR 562's ftctl** (`sim_v2.py` → `sim-v2.json`): the first build as bought, the
  tall module's start-up and flush, the module checks.
- **New: normal operation with tensile bars in both orientations** (PR 562): three upright sub-size ASTM E8 bars a
  build in the tall Ø40 (about 10.6 h a build, past a working day) and flat bars in the T3; the powder each build
  needs against each module's hopper, and the argon each build takes against FT-1's one cylinder (PR 561).
- **New: swapping build modules, step by step:** cool down and clear the bed, release from above and below, lift
  out, the next module in, the plug that names it (the ID resistor and ftctl's module registry, `MODULE_MISMATCH`
  before anything moves), the tall module's 200 °C seal limit, home, purge and flush.
- **Depowdering and the part off the plate** follow PR 505 (the glove bag, sieving, reuse limits, waste under oil).
- **The robot:** FT-1 still has no robot step; the chapter says so in three beats instead of four.
- **Gap banners: 27 → 30.** Closed by open PRs: the hopper's capacity (511), the depowdering and reuse procedures
  (505), hold and resume (510). New ones come from the new steps: the tall module's MK-41 hopper isn't drawn, PR 562
  pauses the tall build overnight while PR 505 allows no overnight build, a cylinder header for two cylinders, the
  bench's opening isn't cut, and ftctl has no backend for the BYU screw piston yet.
