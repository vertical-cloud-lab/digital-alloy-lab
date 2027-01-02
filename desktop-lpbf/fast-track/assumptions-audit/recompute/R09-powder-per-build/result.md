# R09 result: powder per build and the hopper

All numbers come from `recompute.py` (run it to reproduce). Low / expected / high are the least, central and most powder.

## Short answer

| Quantity | Low | Expected | High |
|---|---|---|---|
| Powder fed per build, 3 tensile bars (11 mm, 367 layers) | 157 g | 198 g | 255 g |
| Powder fed per build, Ø40 cubes (4 x 10 / 4 x 12.5 / 3 x 15 mm cubes on a 3 mm base) | 31 g | 56 g | 87 g |
| Powder fed per build, Ø25 single cube | 11 g | 20 g | 33 g |
| Per layer, tensile bed | 0.43 g | 0.54 g | 0.69 g |
| Layers per 42 g, tensile bed | 98 | 78 | 61 |
| Layers per 42 g, Ø40 bed | 581 | 387 | 291 |
| Refills per tensile build (42 g loads minus 1) | 3 | 4 | 6 |
| Refills per Ø40 cube build (if the hopper were used) | 0 | 1 | 2 |
| 42 g as a fraction of the hopper's 125 cm3 (apparent density) | 28% | 24% | 22% |
| Powder to buy for 5 Ø40 + 3 tensile builds, with reuse | 0.7 kg | 0.8 kg | 1.0 kg |
| Same, no reuse | 0.7 kg | 1.0 kg | 1.3 kg |

Main findings:

1. **The hopper is badly undersized for its volume.** 125 cm3 holds about 150-190 g at apparent density and about 175-210 g at tap density. 42 g fills only about a quarter of it (about 22 mm of the 95 mm height). Filling the hopper to the brim would cover about one tensile build (198 g expected, 255 g high) with 0-1 refills, instead of 4-6.
2. **A tensile build is not "piston displacement times packing density".** Three solid bars fill 71% of the plate, and a fused layer is 1.9x denser than the powder it came from (2.67 against about 1.4 g/cm3). The bed ends the build holding 144 g (expected), not the 87 g the displacement times packing gives. The dose factor alone (1.6 x 87 = 140 g) does not even cover that. I add the densification draw, (rho_solid - rho_bed) x part volume, on top of the dose-factor supply. Without it the tensile supply would be about 140 g and the hopper would starve the part regions.
3. The Ø40 and Ø25 beds use the parked hopper, so their powder is dosed by hand and the 42 g load matters only as a scale. A Ø40 build still needs 56 g expected, more than one 42 g load.

## Assumptions, sources, bounds

Method: supply = f x (A x H x phi x rho_s) + extra first-layer dose + (rho_s - phi x rho_s) x V_part. Retained powder (bed after build) = rho_s x V_part + phi x rho_s x (A x H - V_part). Overflow = supply - retained.

- **Geometry** (given): Ø40 = 12.57 cm2, Ø25 = 4.91 cm2, 112 x 51 mm = 57.1 cm2; 30 um layers. Cube builds are my assumption, because the cube count and base are not given: 4 cubes of 10 or 12.5 mm, 3 of 15 mm (four 15 mm cubes do not fit a Ø40 plate), each on a 3 mm base like the tensile blanks, giving 433 / 517 / 600 layers. Tensile part volume 3 x 104 x 13 x 11 mm = 44.6 cm3 (119 g solid).
- **Bed packing phi = 0.45 / 0.52 / 0.60** of true density, that is 1.2 / 1.4 / 1.6 g/cm3. Gas-atomized 20-63 um AlSi10Mg has apparent density (Hall funnel / ASTM B212, B417) of about 1.2-1.5 g/cm3 and tap density (ASTM B527) of about 1.4-1.7 g/cm3; a recoated blade/roller layer reaches about 50-60% for spherical powders (reported in the LPBF powder-bed literature, e.g. Meiners / Yadroitsev-type discrete-element and measured bed density studies). I recalled these from memory and could not verify page-level citations offline; treat them as +/- 0.05 in phi. Measure the lab's powder with a Hall funnel and a tap-density cylinder to pin this down.
- **Dose factor f = 1.2 / 1.6 / 2.0**, the brief's 1.2-2 range. Commercial machines and papers commonly use 1.5-2x with a dose-piston; a vibrating slit hopper has no piston to meter exactly, so I use 1.6 as expected, not the minimum. Below about 1.2 short-feed (streaks) is common at the start of a layer; above 2 it only adds overflow.
- **First layers**: first 3 / 5 / 10 layers at 2 / 3 / 4x to level the plate and chamber edge. This is small (under 3 g).
- **Overflow** equals supply minus retained: 16.6 g (about 12 cm3 at 1.4 g/cm3) for a Ø40 build, 54 g (about 39 cm3) for tensile, expected. The overflow slot must hold at least this; it is recoverable powder.
- **Hopper tail and windrow loss** (powder left under the slit or dropped outside the bed) were not given; the 10% margin in the buy covers about 20 g per build. A hopper that runs empty on a final partial layer can leave 1-3 g.
- **Sieving loss** 3 / 5 / 10% of the reclaimed powder (out-of-cut fines, satellites and agglomerates, adherent sinter-crust powder near parts). Reclaimed loose powder, plus the overflow, is reusable after sieving at 63 um under inert gas; an oxygen/moisture limit on reuse counts of AlSi10Mg is not pinned down. Fused parts and bases are consumed (can be remelted as atomizer feedstock).
- **Campaign buy** = (largest single build + consumed parts + sieve loss + 30 g for tests) x 1.10 with reuse; = total throughput x 1.10 if nothing is reused. Expected: parts consumed 487 g (3 tensile builds are 357 g of it), throughput 876 g, buy about 0.8 kg with reuse and about 1.0 kg without.
- **Atomizer runs** need the lab's yield in the 20-63 um cut and the melt per run, which I don't have. At 0.8 kg needed: a 1 kg melt with 30% yield is about 2.7 runs, with 15% yield 5.4 runs, a 0.5 kg melt with 30% yield 5.4 runs (table in the script).

## Decision thresholds

- **Hopper size.** Refills per tensile build go to zero only if the hopper holds at least about 200 g expected (255 g high) at apparent density, which is about 140 cm3 of apparent powder (expected) to 170 cm3 (high), more than the 125 cm3 body, so a no-refill tensile build needs a hopper of about 150-190 cm3, or fewer bars or lower height. A full 125 cm3 hopper (175 g) gives 1 refill expected. If a refill costs a purge, a hopper below about 150 cm3 cannot do a tensile build in one load. At 42 g, plan for 4 (3-6) refills per tensile build, so 12 or more purges for the three tensile builds. For the Ø40 beds, 42 g is enough in the low case, not the expected (1 refill) or high (2).
- **Buy.** Under 0.7 kg is not enough even in the low case; ask for 1 kg, which covers the high with-reuse case (0.96 kg). If no reuse, 1.3 kg in the high case.
- **Atomizer runs.** The decision changes at the lab's cut yield: below about 15% yield per 1 kg melt, the 0.8 kg need takes 5 or more runs; above 50% it is 2 or fewer.

Caveat: the sizes in this answer depend most on the dose factor and the densification term for the tensile build; the densification term is my physical addition, not a value from a datasheet.
