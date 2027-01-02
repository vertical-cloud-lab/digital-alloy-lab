# MK-25 T3 heater plate: shop folder

The T3 bed's heater plate, 112 x 51 x 24 mm 6061. 117 EB plans it in Mastercam from the STEP and drawing here
(simulation only so far, per the shop's Dec 31 reply in shop-exchange issue 1). **Redrawn Jan 1 2027** for audit 4's
H-1 and the shop's Dec 31 notes (`from-shop/MK-25/PLAN-NOTES.md`). Nothing is cut or ordered.

| File | What it is |
|---|---|
| [`MK-25.pdf`](MK-25.pdf) | The drawing (the same file as [`../../fab/drawings/MK-25.pdf`](../../fab/drawings/MK-25.pdf)) |
| [`MK-25.step`](MK-25.step) | The finished piece: 112 x 51 x 24, 337 g. Part frame as in the fab pack: the plate's center is at (0, 8.5), the set screw's face at y −17, the underside z 0 |
| [`mk25.py`](mk25.py) | Makes both from [`../../fab/parts.py`](../../fab/parts.py)'s `mk25()`, and [`checks.json`](checks.json) |
| [`sensor_plate.py`](sensor_plate.py), [`sensor_plate.json`](sensor_plate.json) | What each thermocouple reads (plate-only FE) |
| [`heater_fit.py`](heater_fit.py), [`heater_fit.json`](heater_fit.json) | The heater holes' fit against the cartridge |

## What changed (copy to shop-exchange)

1. **A second Ø2.00 x 21 hole, B2, for the over-temperature limit's thermocouple.** Hole B is now 2 x: B1 (the
   loop's probe, unchanged) at (0, 21.5) and **B2 at (12.0, 21.5)** in the STEP's frame, that is 12.0 mm from B1
   toward +x on the same row, 13.0 mm behind the plate's center. Same depth and drill as B1 (the shop's #47,
   0.0785 in., pecked, is within ISO 2768-m).
2. **A sixth lead groove, 7.0 x 3.5 deep,** from the rod socket straight to B2 (60.8° from +x), cut like the other
   five with the 1/4 in. end mill.
3. **Every hole is drilled before any groove or the socket is milled** (the shop's rule): in the setup labels and the
   tolerance block.
4. **The rope groove's note is for the shop's T-slot cutter,** 0.078 in. (1.98 mm) thick and 1.266 in. in diameter.
   The groove is 3.0 wide (z 17 to 20) and 3.0 deep, so the cutter takes two heights, z 17.00-18.98 and then
   18.02-20.00 (0.96 mm overlap), each 3.0 deep. To reach 3.0 deep its neck must be under 1.266 − 2 x 0.118 = 1.03 in.
   (26.2 mm), less some clearance: the shop's "about 1.02 in." Cut it in the top-up setup after the outline and the
   dowel holes. (It said "a 3/4 x 1/8 in. keyseat cutter, two radial passes" before; 1/8 in. is wider than the groove.)
5. **Heater holes A: Ø6.10 +0.10/0** (were +0.05/0), so the shop's letter C drill (0.242 in.) cuts them. Letter B
   and a 0.241 in. reamer, if there is one, is still the better fit ([below](#the-heater-holes-letter-c)).

Nothing else on the piece moved: `checks.json` compares the new solid with the old STEP, and the only difference is
400 mm³ removed between x 3.5 and 13.9, y 6.2 and 22.5, z 0 and 21.6: the new hole and its groove.

## Where the second hole goes, and why there

- **It reads the plate as the first one does.** B1 sits between the two back cartridges on the plate's center line.
  B2 is on the same row, 12 mm over, 24 mm from the nearest cartridge, at the same depth (its tip 3 mm under the top
  face). In the plate-only model ([`sensor_plate.json`](sensor_plate.json)) it reads **0.07 K above B1** at the set
  point (the substrate's top center at 200 °C, the plate group at 30 W), so PR 508's check 11 (plate, block and limit
  probes within ±5 K at 200 °C) has plenty of room.
- **It still works if the first probe fails.** Its own hole, its own groove, its own probe and its own wire to the
  CN708. If B1's probe backs out, the loop reads low and drives the plate group at its full 200 W. The bed then heats
  at about 0.4 K/s, and B2 reads the plate at 0.5 K *above* where B1 would (it is a little nearer the cartridges), so
  the CN708 trips about 100 s after the fault, with the hottest metal (at the cartridges) 7 K over B2's reading:
  about 247 °C at a 240 °C trip. Audit 4's two-mass model has it trip at 240 °C in every heater fault it ran, as long
  as the limit has its own hole; sharing B1's hole or sheath is what lets the bed reach about 380 °C.
- **It is clear of everything** (`checks.json`, "walls_mm"; the heater holes taken at their new 6.20 max):

  | From B2 to | Wall (mm) |
  |---|---|
  | B1 | 10.0 |
  | the nearest heater hole | 19.9 |
  | the rod socket's wall (Ø12.95 x 8 from below) | 17.1 |
  | the nearest of the other five grooves (B1's) | 7.5 |
  | the M3 counterbores, the dowel holes | 34.2, 37.2 |
  | the rope groove (z 17-20) and the back face | 8.5, 11.5 |
  | the top face, over a 21 mm hole (under a 118° drill point) | 3.0 (2.4) |
  | its own groove to B1, and to the nearest heater hole | 6.0, 17.4 |

- **Room for its lead, above and below.** It opens only on the underside, like B1, so nothing changes above (the
  substrate, its four M3s and two dowels). Below, its probe bends into its own groove, as B1's does, and reaches the
  rod at the socket. The rod's five 7.0 mm notches already open one window round the socket's mouth, 51° to 309°
  from the set-screw dimple, and the new groove arrives at 117° to 184°, inside it, so **MK-06c (the rod) is
  unchanged**. The rod now carries 12 wires (8 heater, two thermocouple pairs) where its note says 10.
- Why not elsewhere: in front of the socket the groove would arrive outside the rod's window and need a new notch in
  MK-06c; between the two +x cartridges (36, 0.5) it reads 0.45 K high at the set point and crowds two heater
  grooves; at 18 mm along the row its groove runs close beside the +x back heater's. At 12 mm it sits midway between
  B1's groove and that heater's.

## Wiring and the cutoff setting

- **Probes:** two ungrounded type K, 1/16 in. sheath, one in each hole. The 24 V cartridges' maker says "Use
  ungrounded thermocouples only". The Jan 4 list carries one plate probe and one block probe, so the **second plate
  probe is still to be added to the order** (audit 4 H-1), and the bed's plug or terminal block needs a **third type K
  pair** (PR 562's module plug has two).
- **B1 to the plate's PID controller** (io-list T-05). **B2 straight to the CN708** (T-06), which drops K2 and cuts
  the heaters, latching, with a manual reset.
- **Keep the CN708 at 240 °C.** B2 reads within 0.1 K of B1 at the set point, so 240 is about 39 K over the plate's
  normal reading and 15 K over ftctl's 225 °C software fault, and it trips about 100 s into a stuck-on plate heater.
  The CN708 is ±1 % of full scale, so 240 means 230 to 250 °C. Set `P5` to `tch` (type K): left on type J it trips
  near 315 °C. Also `d0` Hi, `r3` hoL, `c2` Off, `c3` No (audit 4, from Omega's Bulletin E-90-CN700). Audit 4's
  "near 210 °C" is for the tall module's FKM seals (PR 562), not this bed.
- The proof is PR 508's check 12: with the CN708 set to 100 °C, K2 trips at 100 ± 5 °C on B2's own probe.

## The heater holes (letter C)

The shop asked whether holes A can be a little looser than Ø6.10 +0.05/0, so the letter C drill (0.242 in.,
6.147 mm) cuts them. **Yes: Ø6.10 +0.10/0.** The numbers ([`heater_fit.json`](heater_fit.json)):

- **The cartridge:** LulzBot KT-CP0013, 24 V 50 W, Ø6 x 20 mm (Jan 4 list, line L281). LulzBot publishes no
  diameter tolerance; industrial 6 mm cartridges are made 0.03 to 0.06 under (Misumi) or ±0.05 (Tempco), so
  5.94 to 6.00 mm is assumed until one is measured. **Measure one when they arrive**: one over 6.05 wouldn't go in.
- **The heat it passes:** 6 to 8 W a cartridge at the set point (the group's 24 to 31 W), and 50 W (13.3 W/cm²,
  86 W/in²) at full power: the warm-up, about 9 minutes, and any time the loop saturates.
- **What the fit changes:** only how hot the cartridge's sheath runs above the plate, which the controller holds
  either way. The gap is argon. With the cartridge centered in its hole (the worst case) or leaning on one side (the
  usual case):

  | Hole | Fit (5.94 to 6.00 cartridge) | At the set point, 8 W | At full power, 50 W |
  |---|---|---|---|
  | 6.10 to 6.15 (the old band) | 0.10 to 0.21 | +38 to 79 K centered, +16 to 24 K leaning | +235 to 494 K centered, +102 to 151 K leaning |
  | letter B + 0.241 in. reamer (6.12) | 0.12 to 0.18 | +45 to 68 K, +18 to 22 K | +281 to 424 K, +113 to 139 K |
  | letter C, drilled up to 6.20 (the new band) | 0.15 to 0.26 | +55 to 97 K, +20 to 27 K | +344 to 609 K, +125 to 167 K |

  At the set point the looser band adds at most 18 K to a sheath at about 220 to 300 °C: nothing. At full power it
  adds 17 K to a leaning cartridge, or up to 115 K to a centered one, on top of a rise that is already large in either
  band. So the fit matters much less than that each cartridge leans on its wall (its leads, bent into the groove, do
  that) and how long it spends at full power. Letter B and the reamer is the closer fit if the shop has the reamer.

## Older files (not this piece)

- `../../fab/out/xometry/step/current/MK-25.step` (the STEP shop-exchange has as `to-shop/MK-25/MK-25.step`) and the
  old `../../fab/drawings/MK-25.pdf` (shop-exchange's `to-shop/MK-25/MK-25.pdf`, now replaced here): one thermocouple
  hole, five grooves. The xometry file stays where it is because it is what Xometry quoted.
- `../../fab/gcode/MK-25_A.ngc`, `_B.ngc`, `_C.ngc`, and MK-25's sections of `../../fab/out/setup-sheets.md`: the old
  FreeCAD programs. Each now ends (M30) before any motion, and the sheets say so.
- `../../flat/out/step-machined/MK-25-OUTDATED.step` (renamed from `MK-25.step`): the flat study's older copy, with
  3.0 x 2.5 grooves and no +x relief.
- PR 504's Haas posts of MK-25, if any are used: the old piece too (not edited here; that is PR 504's branch).

## Not changed here (the edit is kept to MK-25)

- `../../cad/ft_model.py` (the assembly model) still draws one thermocouple; MK-06c's note still says 10 wires.
- MK-04, the bought Ø40 plate, needs its own second hole by hand (audit 4); the order's second probe and the third
  thermocouple pair at the plug are the wiring and order threads' job.
- M-10's socket-floor callout is still not drawn.
- `../../fab/out/pieces.json` and what the FreeCAD CAM pipeline writes from it (hours, sim, setup sheets) were not
  re-run; PRs 680 and 684 also change `fab/parts.py`.
