# Rescreen of the 62 pieces (issue 445)

Written by [`rescreen.py`](../rescreen.py) from the issue 260 verdicts ([`../../out/screen.csv`](../../out/screen.csv)).

**Verdicts that change: 0 of 62.** Pieces whose only remaining reason was one the rescreen weakens: 0.

| Reason (issue 260) | Now | Why |
|---|---|---|
| R1 heat at the 200 C blocks | stands | no H2D grade holds a clamp at 200 C: PPS-CF's Tg is 100 C and printed grades creep above it; its HDT, 235 C at 1.8 MPa without annealing, comes from a 2 K/min ramp test |
| R2 scattered 1070 nm light | weakened | a clean aluminum-tape or white skin keeps a printed arm at about 60 C mean, 70 C max (fea_coated.py); fouled by process condensate, 78 / 95 C |
| R3 stiffness or precision | stands | at 60 C a PPS-CF arm still lets the blade move 13x as far as 6061 (19 against 1.5 um/N), and f1 falls from 78 to 23 Hz; PPS-GF20 is 17x, taped or bare (fea_coated.py) |
| R4 the beam enclosure (laser guard) | stands | a printed polymer can't be a guard for a 400 W beam (IEC 60825-4) |
| R5 aluminum powder (conductive, grounded) | stands | conductive grades exist, but the pieces in powder are $1-23 bent sheet, so nothing to gain |
| R6 seal or gas-tightness | stands for seals | PPS-CF's 0.05 % water uptake helps non-sealing pieces; FDM still leaks at a seal |

| Piece | Issue 260 verdict | Reasons that still stand | Weakened | Other | Verdict now | Note |
|---|---|---|---|---|---|---|
| MK-01 | flat (metal) | stiffness or precision; seal or gas-tightness | - | 306 x 245 deck: flatness under the stage; 0.07 m2 in the argon | **flat (metal)** |  |
| MK-02a | keep metal | the beam enclosure (laser guard); seal or gas-tightness | - | window seat | **keep metal** |  |
| MK-02b | keep metal | the beam enclosure (laser guard) | - |  | **keep metal** |  |
| MK-02c | keep metal | the beam enclosure (laser guard) | - | takes up to ~340 W of a polished plate's return | **keep metal** |  |
| MK-02d | keep metal | the beam enclosure (laser guard) | - |  | **keep metal** |  |
| MK-02e | keep metal | the beam enclosure (laser guard) | - |  | **keep metal** |  |
| MK-03 | keep metal | heat at the 200 C blocks | - | H7 bore | **keep metal** |  |
| MK-03s | keep metal | heat at the 200 C blocks; stiffness or precision | - | ~25 MPa clamp at the hot end | **keep metal** |  |
| MK-04 | keep metal | heat at the 200 C blocks | - |  | **keep metal** |  |
| MK-05 | keep metal | heat at the 200 C blocks | - | the alloy is melted onto it | **keep metal** |  |
| MK-06a | keep metal | seal or gas-tightness; stiffness or precision | - | sliding O-ring seal | **keep metal** |  |
| MK-06c | keep metal | seal or gas-tightness; stiffness or precision | - | sliding O-ring seal | **keep metal** |  |
| MK-06d | keep metal | seal or gas-tightness; stiffness or precision | - | sliding O-ring seal | **keep metal** |  |
| MK-07 | keep metal | seal or gas-tightness | - | two O-ring glands, rough vacuum later | **keep metal** |  |
| MK-08a | flat (metal) | aluminum powder (conductive, grounded) | - | already $3.74 of bent sheet | **flat (metal)** |  |
| MK-08b | flat (metal) | aluminum powder (conductive, grounded) | - | already $2.59 of bent sheet | **flat (metal)** |  |
| MK-08c | keep metal | aluminum powder (conductive, grounded); stiffness or precision | scattered 1070 nm light | holds the blade cord at the brightest scatter | **keep metal** |  |
| MK-08d | flat (metal) | stiffness or precision | scattered 1070 nm light |  | **flat (metal)** | R2 lifts with a skin; R3 stands (rerun at 60 C) |
| MK-08e | flat (metal) | stiffness or precision | scattered 1070 nm light |  | **flat (metal)** | as MK-08d |
| MK-09a | flat (metal) | stiffness or precision | - | gantry mode 61.6 Hz against 60 Hz | **flat (metal)** |  |
| MK-09c | keep metal | stiffness or precision | - |  | **keep metal** |  |
| MK-09d | flat (metal) | stiffness or precision | - |  | **flat (metal)** |  |
| MK-09e | flat (metal) | stiffness or precision | - |  | **flat (metal)** |  |
| MK-09f | flat (metal) | stiffness or precision | - |  | **flat (metal)** |  |
| MK-10a | keep metal | the beam enclosure (laser guard) | - | the slide's ghosts focus on its wall | **keep metal** |  |
| MK-10c | keep metal | the beam enclosure (laser guard); stiffness or precision | - | clamps the lens | **keep metal** |  |
| MK-11a | keep metal | seal or gas-tightness; heat at the 200 C blocks | scattered 1070 nm light | spatter on the exit face; the 4 mm slot sets the gas sheet | **keep metal** | sits on the 200 C well block, which the nozzle rerun didn't cover, so heat still stands; in B, K and C it is a $9.31 laser-cut piece, and B and K also buy the redrawn Ø40 nozzle as line GZD40, a $131.50-248.95 laser-cut stack that isn't among the 62 |
| MK-11b | keep metal | seal or gas-tightness; heat at the 200 C blocks | scattered 1070 nm light | swallows fume and spatter | **keep metal** | not in the nozzle rerun, so heat still stands; in B, K and C a $7.43 laser-cut piece |
| MK-12 | flat (metal) | aluminum powder (conductive, grounded) | scattered 1070 nm light | powder falls on it; $22.68 bent 304 | **flat (metal)** |  |
| MK-15a | flat (metal) | stiffness or precision | - |  | **flat (metal)** |  |
| MK-15b | keep metal | stiffness or precision | - | 7.5-40x softer printed under the rod's O-ring friction | **keep metal** |  |
| MK-15c | keep metal | stiffness or precision | - | the AE sensor needs a metal path | **keep metal** |  |
| MK-16 | flat (metal) | aluminum powder (conductive, grounded) | scattered 1070 nm light | $1.23 bent sheet | **flat (metal)** |  |
| MK-17 | buy | none | - | bought | **buy** |  |
| MK-17b | print | none | - |  | **print** | already printed in PC, $0 in B, K and C |
| MK-18a | print | none | - |  | **print** | already printed in PC, $0 in B, K and C |
| MK-18b | keep metal | the beam enclosure (laser guard) | - | the anodized target itself | **keep metal** |  |
| MK-19 | flat (metal) | the beam enclosure (laser guard); seal or gas-tightness | - | window seat in the enclosure wall; monitoring, not in B, K or C | **flat (metal)** |  |
| MK-20a | print | none | - |  | **print** | already a print; monitoring, deferred in B, K and C |
| MK-20c | print | none | - |  | **print** | already a print; monitoring, deferred in B, K and C |
| MK-22a | keep metal | stiffness or precision | scattered 1070 nm light | photodiode alignment; dichroic leak; monitoring, not in B, K or C | **keep metal** |  |
| MK-22b | keep metal | stiffness or precision | - | holds the 400 W collimator: pointing and heat | **keep metal** |  |
| MK-24 | keep metal | heat at the 200 C blocks | - |  | **keep metal** |  |
| MK-24s | keep metal | heat at the 200 C blocks; stiffness or precision | - |  | **keep metal** |  |
| MK-25 | keep metal | heat at the 200 C blocks | - |  | **keep metal** |  |
| MK-26 | keep metal | heat at the 200 C blocks | - | the alloy is melted onto them | **keep metal** |  |
| MK-27a | keep metal | seal or gas-tightness | scattered 1070 nm light; heat at the 200 C blocks | spatter; 30 Ø1.5 holes; the slot sets the gas sheet | **keep metal** | the nozzle rerun keeps a taped PPS-CF body under its HDT but above its Tg, so heat is weakened, not lifted; spatter and the gas sheet still rule it out. A printed copy could still serve cold-flow tests |
| MK-27b | keep metal | heat at the 200 C blocks | - | 197-199 C under the nozzle | **keep metal** |  |
| MK-27c | keep metal | seal or gas-tightness; heat at the 200 C blocks | scattered 1070 nm light | takes the fume and spatter | **keep metal** | not in the nozzle rerun, so heat still stands |
| MK-27d | keep metal | heat at the 200 C blocks | - |  | **keep metal** |  |
| MK-27e | buy | none | - | bought | **buy** |  |
| MK-27f | buy | none | - | bought | **buy** |  |
| MK-28a | flat (metal) | aluminum powder (conductive, grounded) | - |  | **flat (metal)** |  |
| MK-28b | flat (metal) | aluminum powder (conductive, grounded) | - |  | **flat (metal)** |  |
| MK-28c | keep metal | aluminum powder (conductive, grounded); stiffness or precision | scattered 1070 nm light |  | **keep metal** |  |
| MK-28d | flat (metal) | stiffness or precision | scattered 1070 nm light |  | **flat (metal)** | R2 lifts with a skin; R3 stands (rerun at 60 C) |
| MK-28e | flat (metal) | stiffness or precision | scattered 1070 nm light |  | **flat (metal)** | as MK-28d |
| MK-29a | keep metal | heat at the 200 C blocks | - |  | **keep metal** |  |
| MK-29b | keep metal | heat at the 200 C blocks | - |  | **keep metal** |  |
| MK-29c | keep metal | heat at the 200 C blocks | - |  | **keep metal** |  |
| MK-29d | keep metal | aluminum powder (conductive, grounded); stiffness or precision | - | sets the 30 mm dose width in the powder | **keep metal** |  |
| MK-30 | flat (metal) | aluminum powder (conductive, grounded) | scattered 1070 nm light | $1.39 bent sheet | **flat (metal)** |  |
