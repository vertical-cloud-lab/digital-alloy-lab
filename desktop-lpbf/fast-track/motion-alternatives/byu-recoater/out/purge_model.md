# Purge with a recoater in the box (purge_model.py)

0-D, linear, from air, at FT-1's 20 L/min start-up purge through the low diffuser (Gas.purge_flow_Lpm, Gas.purge_mixing_factor 0.48). Box average O₂. Dead volumes and exchange rates are estimates; the analyzer on the first real purge measures the sum.

## O₂: time to 1000 and 100 ppm

| case | box gas (L) | to 1000 ppm (min) | to 100 ppm (min) | the stage's voids still add, at 10 / 30 / 60 min (ppm at 20 L/min) |
|---|---:|---:|---:|---|
| box alone (the CFD's box; no stage voids) | 23.6 | 3.0 | 4.4 | 0 / 0 / 0 |
| Zaber, good case: 15 cm3 in its body, tau 5 min | 23.6 | 3.1 | 4.5 | 4.81 / 0.0881 / 0.000219 |
| Zaber, bad case: 50 cm3 in its body, tau 60 min | 23.6 | 3.1 | 4.5 | 7.46 / 5.34 / 3.24 |
| BYU, no covers (crevices only) | 23.3 | 3.0 | 4.3 | 1.52 / 0.174 / 0.0712 |
| BYU, covered, tight lips and fitted covers | 22.3 | 2.9 | 7.8 | 95.2 / 78.1 / 57.9 |
| BYU, covered, loose covers | 22.3 | 3.7 | 25.0 | 408 / 56.7 / 3.04 |
| BYU, covered, vented: 5 mm gap under the back cover | 22.3 | 3.9 | 6.5 | 4.18 / 0.196 / 0.0751 |
| BYU, covered, swept: 1.5 L/min of the purge argon into the pocket | 22.3 | 3.2 | 4.7 | 1.77 / 0.181 / 0.0726 |

The box alone reaches 1000 ppm in 3.0 min (CFD 3.1) and 100 ppm in 4.4 min (CFD ≈ 4.9, its own exponential tail). The differences between rows are what the stage costs.

What the stage's voids add, divided by a lower flow, is the floor they hold after the purge: ×4 at the 5 L/min idle, ×10 at a 2 L/min bleed, ×0.23 at the T3's 86 L/min.

The pocket's exchange is the largest unknown. Across it (covered, no sweep):

| exchange with the box (L/min) | τ (min) | to 1000 ppm (min) | to 100 ppm (min) |
|---:|---:|---:|---:|
| 0.005 | 200 | 2.9 | 4.5 |
| 0.01 | 100 | 2.9 | 7.8 |
| 0.02 | 50 | 3.0 | 39.2 |
| 0.033 | 30 | 3.1 | 39.5 |
| 0.05 | 20 | 3.2 | 34.8 |
| 0.1 | 10 | 3.7 | 25.0 |
| 0.2 | 5 | 4.9 | 16.7 |
| 0.5 | 2 | 4.6 | 9.5 |
| 1 | 1 | 3.9 | 6.5 |
| 1.5 | 1 | 3.6 | 5.5 |
| 2 | 0 | 3.5 | 5.1 |
| 4 | 0 | 3.3 | 4.7 |

The worst is a pocket that empties in 20-50 min: about 35-40 min to 100 ppm. A tighter one stays just under 100 ppm at 20 L/min but holds tens of ppm for hours; a looser one empties sooner.

### The vent, buoyant (model, estimates)

T3 passes run B if it reaches 1000 ppm within 1.3 times run A's time: 3.94 min, with the box alone here as A. The vented case above meets that only because it assumes 1 L/min. Searched over 0.5-10 L/min, a constant exchange needs at least 0.99 L/min. A very slow one also meets it, because the pocket hardly joins the box (at 0.1 L/min, 1000 ppm in 3.7 min), but then holds air: 100 ppm takes 25 min (the scan above). What drives a vent is buoyancy: argon is 38 % denser than air, so it flows in through the gap at the bottom, and the exchange slows with the air left in the pocket (q falls with the square root of the contrast):

| how the pocket exchanges | at full contrast (L/min) | to 1000 ppm (min) | to 100 ppm (min) | the pocket adds at 30 min: 20 / 5 L/min (ppm) |
|---|---:|---:|---:|---|
| the gap alone, the pocket's gas mixed | 2.48 | 3.6 | 6.5 | 0.83 / 3.3 |
| through the top cover's lips, 10 mm² of gaps (the argon layered under the air; indicative) | 0.22 | 4.4 | 18.3 | 31 / 124 |
| through the top cover's lips, 50 mm² of gaps (the argon layered under the air; indicative) | 1.12 | 4.0 | 8.8 | 2.7 / 11 |
| through the top cover's lips, 100 mm² of gaps (the argon layered under the air; indicative) | 2.24 | 3.7 | 6.7 | 0.94 / 3.8 |

**So the vent isn't a remedy to count on.** If the pocket's gas stays mixed, the 5 × 330 mm gap alone exchanges about 2.5 L/min and passes. But once the argon inside rises past a gap at the pocket's bottom, the lighter air above can only leave through the top cover's lipped slot, and the lips' gaps, which aren't known within a factor of ten, set the time: 3.7-4.4 min across 10-100 mm², against the 3.94 min mark. The swept case (1.5 L/min of the purge argon into the pocket) is forced flow and doesn't depend on any of this.

The lips' rows are indicative: they take the flow from a layered pocket but then treat the pocket's gas as mixed to get its O₂. A separate check with the air displaced instead (the second review's, not in this script) gave 2.9-5.7 min across the same gaps, which still straddles the mark, so the conclusion stands.

Inputs (estimates unless marked):

- Pocket: 1.0 L of gas (about 330 × 65 × 62 mm less the parts in it); box gas with the BYU module = 23.6 + 0.27 (the Zaber out) − 0.6 (the module's metal) − the pocket.
- Pocket exchange: tight lips and fitted covers: 0.01 L/min; loose covers: 0.1 L/min; vented: 5 mm gap under the back cover: 1 L/min; swept: 1.5 L/min of the purge argon into the pocket: 0.01 L/min, sweep 1.5 L/min.
- Crevices: 40 blind tapped holes with screws, 0.03 cm3 each: 1.2 cm³, τ 40 min; voids in the blocks, nut and bearings (not grease-filled): 4 cm³, τ 5 min.
- Zaber: body voids as in the rows; the gap under the MK-12 shield 0.1 L, τ 0.2 min.

## H₂O: what the recoater's polymers and cables add (quasi-steady, estimates)

| source | water held at 50 % RH (mg) | at 1 h: 20 / 86 / 5 / 2 L/min (ppm) | at 4 h | at 24 h | of which cables, any time, at 20 L/min (ppm) |
|---|---:|---|---|---|---:|
| BYU as bought | 183 | 10 / 2.4 / 42 / 105 | 5.7 / 1.3 / 23 / 57 | 2.2 / 0.52 / 9 / 22 | 1.3 |
| BYU substituted | 2 | 0.083 / 0.019 / 0.33 / 0.83 | 0.054 / 0.013 / 0.22 / 0.54 | 0.037 / 0.0086 / 0.15 / 0.37 | 0.025 |
| Zaber X-LSM150A | 147 | 11 / 2.6 / 44 / 111 | 8 / 1.9 / 32 / 80 | 6.2 / 1.5 / 25 / 62 | 5 |
| powder and box in a build (Gas.h2o_src_mL_min 0.14 mL/min) | – | 7 / 1.6 / 28 / 70 | same | same | – |
| argon 5.0 itself | – | 3 at any flow | | | – |

- Each polymer part gives up water by diffusion (half thickness and D in the script); after the first day only the thick, slow parts still give. Cables that run out through a gland have room air in their core, so their jackets pass water at a steady rate (the last column). The BYU module's PVC cordsets are 12 % of 'as bought' at 1 h, 22 % at 4 h and 56 % at 24 h (PVC's upper end, 2,500 Barrer; at its lower end, 500, a fifth of that). They leave through the box's existing M20 gland, so no new gland is counted.
- With the loop's dryer (option K/L), the dryer takes the whole flow and these sources hardly show; they matter once-through and at low flow.
- Room air for the cable cores at 40 % RH and 22 °C (1056 Pa of water vapor, estimate).
