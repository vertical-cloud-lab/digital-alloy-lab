# Quick calculations for the materials audit

Made by `calcs.py`. Inputs and their sources are printed with each result; README.md cites the data sheets. These are hand checks against limits, not FE runs; the temperatures are the FE's own (thermal.md, thermal_t3.md).

## 1. The plate in its bore: clearance left at the worst FE case

Same alloy (6061) for plate and block, so only their temperature difference closes the gap. The FE's worst closures are taken against the smallest clearance the drawings allow.

| Bed | Smallest clearance a side (drawings) | Worst FE closure | Left | FE case |
|---|---:|---:|---:|---|
| Ø40 (MK-04 in MK-03) | 100 µm | 54 µm | **46 µm** | 90 W of laser heat, heaters off (thermal.md) |
| T3 (MK-25 in MK-24), along x | 85 µm | 61 µm | **24 µm** | 125 W of laser heat, no dwell (thermal_t3.md) |

Both stay open. The T3's 24 µm at worst tolerance is about one fine powder particle: a particle that has worked into the gap above the rope can be pinched there in a hot no-dwell build, which is one more reason to keep a soft wiper (PTFE) rather than a hard one.

## 2. The wiper rope's squeeze, cold and hot

| Radial gap | Squeeze cold (1/8 in. rope in a 3.0 deep groove) | Hot, glass rope | Hot, PTFE braid (ΔT 180 K) |
|---:|---:|---:|---:|
| 0.100 mm | 75 µm | 78 µm | 144 µm |
| 0.125 mm | 50 µm | 53 µm | 119 µm |

The squeeze is light either way (2-5 % of the rope). A PTFE braid squeezes about twice as hard when hot, then cold-flows and takes a set, so it should be re-seated (or replaced: it costs cents a plate) if powder starts to pass. Glass doesn't grow, but its binder burns off and the rope loses loft. The thermal effect of the swap is nil: the rope carries about 0.006 W/K as glass and 0.017 W/K as PTFE, against the 0.83 W/K of the gap and rope together (thermal.md), because the 0.1 mm argon gap carries almost all of it.

## 3. How hot the well block's leads run, and where the lacing and splices sit

A lead leaving a 200 °C block is a fin: its excess temperature falls as exp(−x/λ), λ = √(kA / hP). Inputs: copper k 400 W/mK; a 22 AWG conductor (0.33 mm², est.: LulzBot doesn't state the gauge; 50 W at 24 V is 2.1 A); the fiberglass braid's 1.86 mm OD (mp_leads.py); h = 10 W/m²K (natural convection plus radiation in argon, est., 7-15). In a laced bundle each wire sheds less heat, so λ is longer: a bundle factor of 2 is shown too.

λ = 48 mm for a lone lead, 67 mm in a bundle.

| Distance from the block | Lone lead, fan (39 °C box) | Bundle, fan | Bundle, still air (71 °C box) |
|---:|---:|---:|---:|
| 20 mm | 145 °C | 159 °C | 167 °C |
| 50 mm | 95 °C | 116 °C | 132 °C |
| 100 mm | 59 °C | 75 °C | 100 °C |
| 150 mm | 46 °C | 56 °C | 85 °C |
| 200 mm | 41 °C | 47 °C | 78 °C |

So lacing within 100 mm of the block sits at roughly 60-160 °C: past the point where a microcrystalline wax (melting near 60-90 °C) stays put. The splices' polyolefin heat-shrink (125 °C class) is fine at 150 mm or more (under 100 °C even in still air); the PTFE extensions (200 °C) are fine anywhere on this path.

## 4. Screw clamp force when the cassette heats

Change in a joint's clamp force from 20 °C to its running temperature, from the stack's and the screw's different growth (ΔF ≈ δ · k_b·k_j/(k_b+k_j), k_j taken as 4 k_b for aluminum stacks, est.). A positive δ tightens the joint. Proof loads are A2/A4-70's 450 MPa on the stress area, 80 % of that at 200 °C (est.).

| Joint | δ (µm) | Change in clamp | Preload (est.) | Hot clamp | Screw proof at 200 °C | Note |
|---|---:|---:|---:|---:|---:|---|
| M2 316 flat head: MK-05 disc on MK-04 (200 °C) | +6.0 | +302 N | 500 N | 802 N | 745 N | preload 500 N is about 0.2 N·m (K 0.2, est.) |
| M3 316 x 25: deck + Macor standoff into MK-03 | -9.3 | -334 N | 1500 N | 1166 N | 1811 N | deck 37 °C, Macor mean 118 °C, screw mean 90 °C (est.) |
| M2 18-8 x 16: MK-27c on its PEEK plate into MK-24 | +3.9 | +92 N | 400 N | 492 N | 745 N | collector body 60 °C, PEEK mean 141 °C (added below), screw mean 100 °C (est.) |
| M3 316 x 14: MK-11a on MK-03 (200 °C) | +6.6 | +612 N | 1500 N | 2112 N | 1811 N | nozzle foot 190 °C, screw 195 °C (est.) |

- **The M2 substrate screws tighten by about 300 N when hot.** From 0.2 N·m (about 500 N) that reaches the screw's estimated proof load at 200 °C, and from a full 0.35 N·m it passes it, so the screw stretches and comes out loose and longer. Torque them to about 0.15 N·m (about 375 N cold, 680 N hot) and replace them every few builds. The 6061 thread (3.5 mm engaged) is stronger than the screw even when overaged (section 5).
- **The Macor standoffs' screws lose about a fifth of their clamp** as the stack heats, because Macor grows less than the screw. The block sits on four of them with nothing pulling it sideways: fine.
- **The M3 screws of the Ø40 nozzle and collector (MK-11a, MK-11b) tighten by about 600 N** at 200 °C, because the 6061 under their heads grows more than the stainless. From a full torque they pass proof and come back loose: set them at about 0.6 N·m and check them once after the first heat.
- **The PEEK joints barely change on the way up (+90 N), but they relax once hot.** The PEEK's face on the block runs at 197-199 °C, above its 143 °C Tg, where its stiffness falls about tenfold (est.) and it creeps under the clamp. Its creep over the first hours is of the same order as the M2's stretch at 400 N (about 14 µm), so most of the clamp can go. Retighten after the first heat, and watch the slot height (its 4.00 ± 0.05 sits on the PEEK).

## 5. 6061-T6 hot: how much strength is left in the cassette's threads

6061-T6 after up to 10,000 h at temperature: UTS 310 → 130 MPa and yield 276 → 103 MPa at 204-205 °C (Matmatch's elevated-temperature data for 6061-T6). Shear strength taken as 0.6 UTS.

| Thread | Engaged | Stripping load at 20 °C | at 204 °C (overaged) | Screw proof (A2/A4-70) at 200 °C |
|---|---:|---:|---:|---:|
| M2 | 3.5 mm | 3.1 kN | 1.3 kN | 0.75 kN |
| M3 | 5.7 mm | 7.5 kN | 3.1 kN | 1.81 kN |
| M3 | 6.0 mm | 7.9 kN | 3.3 kN | 1.81 kN |

The threads hold: the screw gives before the overaged aluminum does. What overaging does cost is wear: each substrate change runs an M2 steel screw through a thread that has lost about half its hardness, so the M2 taps in MK-04 and MK-25 will be the first things to wear out. An M2 stainless helical insert restores one.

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
- The EPDM supply hose and the FKM seals add nothing that matters against 86 L/min. In flow-through mode the box's oxygen is set by the purge and by leaks through gaps, not by permeation through any elastomer here.

## 7. Water that the T3's PEEK plates give off on their first heat

About 19 g of PEEK holding about 0.2 % water (est.; Victrex gives 0.5 % saturated) is 38 mg. Given up over the first hour at 200 °C into 86 L/min of argon, that is about 9 ppm of water: a one-time bake-out, done before the first build.

## 8. Dissimilar metals (MIL-STD-889 anodic index, in volts)

Limits in MIL-STD-889's guidance: 0.15 V in harsh (wet, salty) service, 0.25 V in normal indoor service, 0.50 V where temperature and humidity are controlled.

| Pair | Difference | Where | Verdict |
|---|---:|---|---|
| 6061 and other wrought aluminum (not 2000 series) / 18 % Cr stainless (304, 316, passive) | 0.40 V | screws in the cassette; dry argon | fine dry (the argon box is dry) |
| 6061 and other wrought aluminum (not 2000 series) / brass and bronze | 0.50 V | any aluminum wetted in the chiller loop with its brass barbs and bronze reliefs | too far apart for water without an inhibitor or isolation |
| 18 % Cr stainless (304, 316, passive) / brass and bronze | 0.10 V | the loop's 316 strainer and Procon pump with brass | fine in water |
| 6061 and other wrought aluminum (not 2000 series) / 12 % Cr stainless (416) | 0.30 V | MK-27f in MK-27a, dry argon | fine dry (the argon box is dry) |
| 6061 and other wrought aluminum (not 2000 series) / zinc plate, galvanized | 0.30 V | the L285 clamp's band on the deck | fine dry (the argon box is dry) |
