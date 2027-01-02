# Quick calculations for the materials audit

Made by `calcs.py`. Inputs and their sources are printed with each result; README.md cites the data sheets. These are hand checks against limits, not FE runs; the temperatures are the FE's own (thermal.md, thermal_t3.md).

## 1. The plate in its bore: clearance left at the worst FE case

Same alloy (6061) for plate and block, so only their temperature difference closes the gap. The FE's worst closures are taken against the smallest clearance the drawings allow.

| Bed | Smallest clearance a side (drawings) | Worst FE closure | Left | FE case |
|---|---:|---:|---:|---|
| Ø40 (MK-04 in MK-03) | 100 µm | 54 µm | **46 µm** | 90 W of laser heat, heaters off (thermal.md) |
| T3 (MK-25 in MK-24), along x | 100 µm | 61 µm | **39 µm** | 125 W of laser heat, no dwell (thermal_t3.md) |

Drawings: MK-03 bore 40.000 +0.025/0, MK-04 OD 39.80 0/-0.025; MK-24 bore 112.20 x 51.20 +0.03/0, MK-25 112.00 x 51.00 0/-0.03. So 100-125 µm a side on the Ø40 and 100-130 µm on the T3.

**Both stay open only if the plate starts centered, and nothing in the drawings centers it.** The rod is 1/2 in. tube, 12.70 ± 0.13 mm (ASTM A269), in a 12.95 +0.05/0 socket in the plate, and the plate's M3 dog-point set screw pushes from one side. So the plate sits off the rod's axis by half the socket clearance: 0.06-0.21 mm, as much as the whole gap. Add the bore's form and the stage's line-up with the bore, and the plate can touch cold. The rod is 100-300 N/mm stiff sideways, so the rope can't center it. If the plate touches, it is 6061 on 6061 at 200 °C, a pair that galls. Two fixes, both cheap:

1. Bore each plate's socket to its own rod, measured, plus 0.02-0.04 mm. That brings the offset under 0.02 mm.
2. Line up the stage with the plate in the bore, cold, and the set screw tight, then check by hand that the plate moves the full 20 mm without touching. Check again at 200 °C.

With the plate centered, the worst FE case leaves 46 µm (Ø40) and 39 µm (T3). That is less than one or two fine powder particles, so a particle that works past the rope can still be pinched in a hot no-dwell build.

## 2. The wiper rope's squeeze, cold and hot

| Radial gap | Squeeze cold (1/8 in. rope in a 3.0 deep groove) | Hot, glass rope | Hot, PTFE braid (ΔT 180 K) |
|---:|---:|---:|---:|
| 0.100 mm | 75 µm | 78 µm | 144 µm |
| 0.125 mm | 50 µm | 53 µm | 119 µm |

The squeeze is light either way (2-5 % of the rope), so the contact pressure on the bore is small whichever rope is used. Across its section a PTFE braid squeezes about twice as hard when hot, then cold-flows and takes a set. Along its length it matters more: solid PTFE grows about 2.2 % from 20 to 200 °C (6061 grows 0.44 %), so a ring cut to fit cold in the Ø40's groove (about 116 mm round) comes out about 2 mm too long hot. It then buckles, or pushes up to about 0.3 mm into the bore. A braid of drawn or expanded PTFE yarn may shrink instead. Only a heat test on a plate shows which, and how to cut it. Glass doesn't grow, but its binder burns off and the rope loses loft. The thermal effect of any swap is nil: the rope carries about 0.006 W/K as glass and 0.017 W/K as PTFE, against the 0.83 W/K of the gap and rope together (thermal.md), because the 0.1 mm argon gap carries almost all of it.

## 3. How hot the well block's leads run, and where the lacing and splices sit

A lead leaving a 200 °C block is a fin: its excess temperature falls as exp(−x/λ), λ = √(kA / hP). Inputs: copper k 400 W/mK; a 22 AWG conductor (0.33 mm², est.: LulzBot doesn't state the gauge; 50 W at 24 V is 2.1 A); the fiberglass braid's 1.86 mm OD (mp_leads.py). h is shown two ways: 10 W/m²K (est.) and 23 W/m²K (the reviewer's: Churchill-Chu for a Ø1.86 mm wire in argon, about 15, plus about 8 of radiation). In a laced bundle each wire sheds less heat, so λ is longer: a bundle factor of 2 is used.

Bundle λ: 67 mm at h 10, 44 mm at h 23.

| Distance from the block | Bundle, fan (39 °C box), h 10 | h 23 | Bundle, still air (71 °C box), h 10 | h 23 |
|---:|---:|---:|---:|---:|
| 20 mm | 159 °C | 142 °C | 167 °C | 153 °C |
| 50 mm | 116 °C | 91 °C | 132 °C | 113 °C |
| 100 mm | 75 °C | 56 °C | 100 °C | 85 °C |
| 150 mm | 56 °C | 44 °C | 85 °C | 75 °C |
| 200 mm | 47 °C | 41 °C | 78 °C | 72 °C |

So lacing within about 100 mm of the block sits at roughly 55-160 °C, where a microcrystalline wax (melting near 60-90 °C) softens, wicks along the braid and can drip into the gap under the block. It does not evaporate onto the optics in any amount that matters: its vapor pressure is about 10^-3 Pa or less at 150 °C. The splices' polyolefin heat-shrink (125 °C class) is fine at 150 mm or more (under 100 °C even in still air). The PTFE extensions (200 °C) are fine anywhere on this path.

## 4. Screw clamp force when the cassette heats

Change in a joint's clamp force from 20 °C to its running temperature, from the stack's and the screw's different growth (ΔF ≈ δ · k_b·k_j/(k_b+k_j), k_j about 2.1 k_b from a pressure-cone model, est.). A positive δ tightens the joint. Screw CTEs: 316 16.2 and 18-8 17.8 µm/m·K (AK Steel's means to 315 °C). Proof loads are A2/A4-70's 450 MPa on the stress area, 80 % of that at 200 °C (est.).

| Joint | δ (µm) | Change in clamp | Preload (est.) | Hot clamp | Screw proof at 200 °C | Note |
|---|---:|---:|---:|---:|---:|---|
| M2 316 flat head: MK-05 disc on MK-04 (200 °C) | +7.2 | +303 N | 500 N | 803 N | 745 N | preload 500 N is about 0.2 N·m (K 0.2, est.) |
| M3 316 x 25: deck + Macor standoff into MK-03 | -7.6 | -229 N | 1500 N | 1271 N | 1811 N | deck 37 °C, Macor mean 118 °C, screw mean 90 °C (est.) |
| M2 18-8 x 16: MK-27c on its PEEK plate into MK-24 | +6.1 | +90 N | 400 N | 490 N | 745 N | collector body 79 °C (thermal_t3.md), PEEK mean 141 °C (added below), screw mean 110 °C (est.) |
| M3 316 x 14: MK-11a on MK-03 (200 °C) | +8.0 | +625 N | 1500 N | 2125 N | 1811 N | nozzle foot 190 °C, screw 195 °C (est.) |

- **The M2 substrate screws tighten by about 300 N when hot, and the aluminum is the weak link, not the screw.** The screw can't stretch far: its share of δ is under 0.1 % strain, so at worst it takes a few µm of set (up to about 200 N of cold preload) and stops. The thread is the problem. An M2 x 8 flat head through the 6.00 disc reaches only about 2.1 mm into MK-04's 3.0 mm tap, and hot and overaged that thread holds about 0.77 kN (section 5): no more than the hot clamp. The thread and the 90° countersink (about 100 MPa bearing) both creep at 200 °C, so the clamp relaxes hot and comes back low when cold. Dry stainless into aluminum has K 0.25-0.35, not 0.2, so a torque gives about 30 % less preload than the table assumes. Torque them to about 0.15 N·m, retorque after the first heats, and fit M2 stainless helical inserts from the start. The tap can't go deeper: the rope groove is 0.5 mm under its drill point.
- **The Macor standoffs' screws lose about 15 % of their clamp** as the stack heats, because Macor grows less than the screw. The block sits on four of them with nothing pulling it sideways: fine. (Section 9 is their sideways misfit.)
- **The M3 screws of the Ø40 nozzle and collector (MK-11a, MK-11b) tighten by about 600 N** at 200 °C, because the 6061 under their heads grows more than the stainless. As with the M2s, the screw can only take a small set, so they won't come back loose. Set them at about 0.6 N·m and check them once after the first heat.
- **The PEEK joints barely change on the way up, then relax a little once hot.** The PEEK's face on the block runs at 197-199 °C, above its 143 °C Tg. 400 N spread through 10 mm of aluminum is only 2-5 MPa on the PEEK. The hot millimeter compresses 5-15 µm plus creep, and the RTV film in the same stack (L378) is softer still. That is large next to the M2's 14 µm stretch at 400 N, so much of the clamp goes, but the slot's 4.00 moves 15 µm or less against its ± 50 µm. The bigger issue with these joints is sideways (section 9), and the fit recommended there (light torque, heads free to slide) doesn't rely on clamp, so GF30 PEEK isn't needed.

## 5. 6061-T6 hot: how much strength is left in the cassette's threads

6061-T6 after up to 10,000 h at temperature: UTS 310 → 130 MPa and yield 276 → 103 MPa at 204-205 °C (Matmatch's elevated-temperature data for 6061-T6). Shear strength taken as 0.6 UTS.

| Thread | Engaged | Stripping load at 20 °C | at 204 °C (overaged) | Screw proof (A2/A4-70) at 200 °C |
|---|---:|---:|---:|---:|
| M2 | 2.1 mm | 1.8 kN | 0.8 kN | 0.75 kN |
| M2 | 3.0 mm | 2.6 kN | 1.1 kN | 0.75 kN |
| M3 | 5.7 mm | 7.5 kN | 3.1 kN | 1.81 kN |
| M3 | 6.0 mm | 7.9 kN | 3.3 kN | 1.81 kN |

Engagements: M2 2.1 mm is an M2 x 8 flat head through the 6.00 disc (MK-05, MK-29b) into the plate; 3.0 mm is the tap's full depth; M3 5.7 mm is the standoffs' M3 x 25, and 6.0 mm the nozzle's. The M3 threads hold: the screw gives before the overaged aluminum does. **The M2 substrate threads don't have that margin.** At 2.1 mm, hot and overaged, they hold about the same as the hot clamp (section 4), and every substrate change runs a steel screw through a thread that has lost about half its hardness. They will be the first things to wear out. M2 stainless helical inserts, fitted from the start, put a steel thread in the plate and spread the load over a larger diameter in the aluminum.

## 6. Oxygen through hoses, tubes and seals

Permeation J = P · (2πL) · Δp / ln(r_o/r_i) for a tube and P · (L·t/w) · Δp for a flat gasket, with Δp the 0.21 atm of oxygen in room air (15.96 cmHg). 1 barrer = 1e-10 cm³(STP)·cm/(cm²·s·cmHg).

| Path | Gas flow past it (L/min) | O2 added (ppm) |
|---|---:|---:|
| PTFE sample tube L234, 25 ft, 1/4 x 0.047 in. (P 4.5-5.9, PFA/FEP values) | 1 | 4.4-5.7 |
| PTFE sample tube L234, 25 ft, 1/4 x 0.047 in. (P 4.5-5.9, PFA/FEP values) | 0.5 | 8.7-11 |
| PTFE sample tube L234, 25 ft, 1/4 x 0.047 in. (P 4.5-5.9, PFA/FEP values) | 0.15 | 29-38 |
| EPDM hose L298, 12.5 ft, 1/4 in. ID, about 13.5 mm OD (P about 20, est.) | 86 | 0.071 |
| EPDM hose L298, 12.5 ft, 1/4 in. ID, about 13.5 mm OD (P about 20, est.) | 5 | 1.2 |
| FKM window gaskets, two, Ø105 x 0.8 x 5 mm (P about 1.5) | 86 | 1.8e-05 |

- The PTFE sample line adds 4-38 ppm at the analyzer's 0.15-1 L/min, and it adds it to the reading, not to the box: the analyzer reads high, which is the safe direction. It matters only if the analyzer is run below about 100 ppm, where 25 ft of L299's 316 tube, or a shorter PTFE run, takes it away.
- Only the length of sample tube outside the box counts, and the compression fittings on a PTFE tube usually let in more than its wall does: check the analyzer's zero with its inlet capped before trusting a low reading.
- The EPDM supply hose and the FKM seals add nothing that matters against 86 L/min. In flow-through mode the box's oxygen is set by the purge and by leaks through gaps, not by permeation through any elastomer here.

## 7. Water that the T3's PEEK plates give off on their first heat

About 19 g of PEEK holding about 0.2 % water (est.; Victrex gives 0.5 % saturated) is 38 mg. Given up over the first hour at 200 °C into 86 L/min of argon, that is about 9 ppm of water: a one-time bake-out, done before the first build.

## 8. Dissimilar metals (anodic index, in volts, from MIL-F-14072's table as reprinted in Machinery's Handbook)

Limits in the same guidance: 0.15 V in harsh (wet, salty) service, 0.25 V in normal indoor service, 0.50 V where temperature and humidity are controlled. Zinc is electroplated zinc's 1.25 V (hot-dip galvanized is 1.20).

| Pair | Difference | Where | Verdict |
|---|---:|---|---|
| 6061 and other wrought aluminum (not 2000 series) / 18 % Cr stainless (304, 316, passive) | 0.40 V | screws in the cassette; dry argon | fine dry (the argon box is dry) |
| 6061 and other wrought aluminum (not 2000 series) / brass and bronze | 0.50 V | any aluminum wetted in the chiller loop with its brass barbs and bronze reliefs | too far apart for water; in a shared loop, copper from the brass plates out on aluminum and pits it even without contact, so isolating the joint doesn't help: no wetted aluminum, or an inhibited coolant |
| 18 % Cr stainless (304, 316, passive) / brass and bronze | 0.10 V | the loop's 316 strainer and Procon pump with brass | fine in water |
| 6061 and other wrought aluminum (not 2000 series) / 12 % Cr stainless (416) | 0.30 V | MK-27f in MK-27a, dry argon | fine dry (the argon box is dry) |
| 6061 and other wrought aluminum (not 2000 series) / zinc plate, galvanized | 0.35 V | the L285 clamp's band on the deck | fine dry (the argon box is dry) |

## 9. Screws that tie a hot block to a cooler part: the sideways misfit

Section 4 is the clamp along each screw. This is the other direction. When a block at 200 °C is screwed to something cooler, the block grows more across the screw pattern, so each screw's thread (in the block) moves sideways against its head (on the cooler part). The head stays put as long as friction under it holds, so the screw bends as a beam fixed at both ends: it yields at δ_y = σ_y·L²/(3·E·d) and pushes with F = 12·E·I·δ/L³. Both are taken on the thread's minor diameter. σ_y is 360 MPa, A2/A4-70 at about 80 % of 450 MPa when warm (est.). μ under the head is 0.15 (est.). The block grows about the pattern's center. Temperatures are the FE's.

| Joint | Misfit at each screw | Screw yields at | Misfit / yield | Sideways force at yield (plastic) | Friction under the head | What gives |
|---|---:|---:|---:|---:|---:|---|
| T3 nozzle MK-27a on its PEEK plate into MK-24 (M2 x 16 at x ±64) | 240 µm | 55 µm | 4.3 | 21 N (36 N) | 60 N | the screw bends past yield each heat (the head holds) |
| T3 collector MK-27c on its PEEK plate into MK-24 (M2 x 16 at x ±64.5) | 191 µm | 65 µm | 2.9 | 19 N (33 N) | 60 N | the screw bends past yield each heat (the head holds) |
| Ø40 block MK-03 on its Macor standoffs (M3 x 25 at ±33, ±33) | 187 µm | 97 µm | 1.9 | 50 N (85 N) | 191 N | the screw bends past yield each heat (the head holds) |
| T3 block MK-24 on its Macor standoffs (M3 x 25 at x ±48, 80 apart in y) | 250 µm | 97 µm | 2.6 | 50 N (85 N) | 191 N | the screw bends past yield each heat (the head holds) |

Free lengths: T3 nozzle MK-27a on its PEEK plate into MK-24: 9.6 of MK-27a under the counterbore + 2.0 of PEEK; body mean 46 °C, PEEK's block face 197-199 °C (thermal_t3.md); T3 collector MK-27c on its PEEK plate into MK-24: 10.6 of MK-27c under the counterbore + 2.0 of PEEK; collector body mean 79 °C (thermal_t3.md; 63 °C is the argon leaving it); Ø40 block MK-03 on its Macor standoffs: 6.6 of deck under the counterbore + 12.7 of Macor; deck 37 °C; hot clamp from section 4; T3 block MK-24 on its Macor standoffs: as the Ø40 (MK-01 holes A2).

The model, checked by the second reviewer: fixed-guided is right while the head grips (the clamp resists the head tipping with about 0.76 N·m, against the M2's plastic moment of 0.23 N·m). Allowing some give at both ends (effective length L + 0.5-1 d) takes the nozzle's ratio to about 3.5-4. Slip at the PEEK face, in the RTV or through the PEEK runs alongside the screws, not in line with them, so it spares them nothing: only the head sliding, or the shank reaching its hole wall, relieves a screw.

- **The T3 nozzle and collector are the ones that matter.** Their two M2 screws sit 128-129 mm apart, and the block under them runs about 120-150 K hotter than the bodies above the PEEK, which is there to keep them cool. So each screw is pushed about 0.19-0.24 mm sideways, about 3-4.3 times its elastic limit. The shank then sits 0.20-0.22 mm off its axis where it leaves the body, and a Ø2.4 hole leaves only 0.21-0.25 mm a side round an M2 thread. A screw fitted centered, or toward the outside, touches the wall. Then it kinks over the 2 mm of PEEK at the block face, with about 230 N carried by the hole wall.
- **The PEEK tears its own RTV seal first.** The PEEK (mean about 124 °C, CTE 47 ppm/K or more) grows about 0.31 mm at x = ±64, and the body 0.04 mm, so the RTV between them (L378) shears about 0.27 mm at the plate's ends every heat: 150-300 % strain in a 0.1-0.2 mm film. The gas channels' seal is the likely first failure.
- **The nozzle's screw is longer than its thread.** An M2 x 16 seated in MK-27a's counterbore reaches 4.4 mm into MK-24, whose tap E has 4.0 mm of full thread in a 6.0 mm drill. It runs onto the tap's incomplete threads and can jam before it clamps. The collector's reaches 3.4 mm: fine. Fixed on the branch as thread 5 deep. MK-24-S comes from Xometry with the old 4.0, so run an M2 bottoming tap to 5.0 at BYU when its holes A to C are drilled.
- **What works, and what doesn't.**
  - Retightening after each heat works against itself. The screw yields only while the clamp stays above about 270 N. Creep in the PEEK and RTV should drop it below that within a few heats, after which the heads slide on their own, and retightening forces another bend.
  - Fit the screws at the inner edge of their holes, which leaves about 0.4 mm of travel. Then either torque them lightly (a clamp of about 100-150 N keeps the head's friction under the M2's roughly 20 N elastic limit, so the heads slide) or fix one end and let the other float in a slot.
  - A DIN 6796 conical spring washer for M2 is Ø5 and won't fit the Ø4.4 counterbores. The collector's counterbores sit 0.8 mm from the body's ends, so they can't be opened up.
  - If there is headroom, an M2 x 30 over a 13 mm sleeve yields at about 250 µm, which matches the misfit, and doubles the screw's stretch margin against creep.
  - A pin at x = 0 can't go there (that is the slot channel and the collector's opening) and isn't needed: 0.24 mm on a 120 mm slot over a 112 mm plate.
- **The Macor standoffs' screws bend too, less (about 2-2.6 times), and they are what locate the block.** So uneven slip can walk the bore tens of µm against a 100-130 µm gap. And on the T3, even without slip, the plate grows about its rod, 8.5 mm off the plate's center (ft_model: plate center y 8.5, rod y 0), while the block grows about its standoffs' center (y 8.5). At 200 °C that moves the plate 37 µm toward +y in its bore. Locate the blocks on the rod axis with radial pins and slots when they are next drawn. Until then, check the gap all round at 200 °C after the first few heats, and center the T3 plate hot, not cold.
- Parts that run at the block's own temperature (MK-05 on MK-04, MK-11a and b on MK-03) see only the build's 40-106 K at the substrate over a short span: a few µm, nothing.

## 10. The cartridge heaters in their Ø6.10 bores, in argon

MK-03, MK-04, MK-24 and MK-25 take Ø6 x 20 mm, 24 V 50 W cartridges in Ø6.10 plain bores (MK-03's is 'drill 6.1 x 21'; MK-25's tolerance is +0.05/0), with no paste. Centered, a 6.00 cartridge has 0.05 mm of gas round it. Argon conducts only about 65-75 % as well as air (0.0266 against 0.0407 W/mK at 500 K, 0.0305 against 0.0469 at 600 K; Lemmon and Jacobsen for argon, Incropera A.4 for air). At full power the film averages about 600 K, so k is taken there. Radiation across the gap is small next to conduction (about 4 W/m²K). The heated length is 17 of 20 mm (est.).

| Power | Bore and cartridge | Heat flux (kW/m²) | Sheath over the bore wall |
|---|---|---:|---:|
| full power (end of a warm-up, or a step up) | Ø6.10 bore, centered | 156 | 256 K |
| full power (end of a warm-up, or a step up) | Ø6.15, the drawing's largest, centered | 156 | 384 K |
| the Ø40's hold, about 12 W each (thermal.md) | Ø6.10 bore, centered | 39 | 73 K |
| the Ø40's hold, about 12 W each (thermal.md) | Ø6.15, the drawing's largest, centered | 39 | 109 K |

- **A cartridge that lies against one side is not half as hot.** This was first estimated as "about half". The reviewer's ring model, with conduction round the sheath and its MgO core, gives 45-80 K on the touching side but 160-290 K on the far side, about 215 K as a middle estimate at full power. So the hottest line drops about 15 %, not 50 %. The T3 block's horizontal bores put every cartridge in that case.
- So at full power the sheath's hottest line reaches about 415-565 °C once the block nears 200 °C, and about 270-305 °C on hold. That is within an Incoloy or stainless sheath's rating, and argon keeps the coil from oxidizing, but it shortens heater life. The leads leave from the hot end: the sleeve over their first 41 mm has to be glass (it is).
- MK-03 and MK-04 are already at Xometry with 6.10 bores: leave them. The pieces BYU still drills (MK-24's heater holes A, then MK-25) can be reamed instead. Measure the cartridges first and ream to their largest OD plus 0.03-0.05, which cuts the full-power rise to about 130 K. Boron nitride paste is the other way (bake its binder out). Nickel anti-seize (L169) would help the heat but bakes its grease out into the argon.
