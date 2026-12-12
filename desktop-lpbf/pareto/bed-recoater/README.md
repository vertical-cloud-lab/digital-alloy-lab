# Bed, piston and recoater from ready-made parts: Pareto study (issue 388)

The bed, the piston drive, the recoater and the powder delivery of a desktop LPBF that BYU only assembles, with each
part either bought or made by an outside shop. Each option has its price, lead time, BYU hours and function metrics.
The function metrics come from new spreading and hopper DEM, CalculiX FEA and FE-calibrated thermal scaling.

**Status (2026-12-12, 11:45 UTC): complete.** The options, live reads, spreading and hopper DEM (with the strip-width
and stiffness checks), CalculiX FEA and thermal scaling are done; what is left undone is under Limits.

All rows are in [`options.csv`](options.csv) (`area = bed_recoater`, the shared format), with one row per component
option, the combinations on the front, the per-plate picks and the repo's own designs as references. Every
combination, with its gate notes, is in [`out/combos.csv.gz`](out/combos.csv.gz); the front is in
[`out/front.md`](out/front.md) and [`out/front.csv`](out/front.csv); the picks are in [`out/picks.md`](out/picks.md).
The custom pieces each bed still needs, with every outside-shop route the repo has quoted, are in
[`out/made_pieces.md`](out/made_pieces.md).
`bed_recoater.py` writes all of them from [`reads.csv`](reads.csv), the repo's made-piece quotes, issue 391's
quotes of the simplified pieces and `sim/`.
Prices in this README are rounded; the CSVs keep them exact.

![The combinations that pass the gates, by plate: days to a ready bed against cost, the front in blue](out/front.png)

## Answer

1. **Three sub-size E8 bars a build fit on the 112 x 51 bed (FT-1T3's), and with Xometry's expedite tier on the
   simplified pieces that the outsourced-parts run (issue 391) quoted today, its bed, piston and recoater can be
   ready in about 12 days.** The made pieces set the time and the price; pick their route by the deadline:

   | | fastest | fast, cheaper piston | cheapest |
   |---|---|---|---|
   | Made pieces (well block, heater plate, substrates, rod, gland, rod-end block, cup) | Xometry expedite on issue 391's simplified pieces, OSH Cut for the flat ones: about $3,600, all in hand Dec 18 | the same, less the heater plate MK-25 (stock bar replaces it): about $2,800 | lowest-price routes, less MK-25: about $1,200, in hand Jan 5 |
   | Piston | Zaber X-VSR20A, $2,692, 1-5 days: 100 N rated, load margin 3.0 | Thorlabs KMTS50E/M, $1,986, in stock: 44 N rated, margin 1.33 | the same Thorlabs |
   | Recoater stage | Zaber X-LSM150B, $3,004, 1-5 days | the same | the same |
   | Spreader and powder | the T3 hopper as drawn with its 3 mm silicone cord: 0.60 g a stroke, 2.6 layers' worth at 30 µm | the same | the same |
   | Plate heat | well block held 20 K below the plate, a set-point change: no new parts | block left unheated, plate heated by stock bar and bought cartridges; bore drawn 0.12 mm longer | the same |
   | Bed, piston and recoater | **about $11,000, ready in about 12 days** | **about $9,000, in about 12.5 days** | **about $7,500, in about 30 days** |
   | First three E8 bars at 300 W (45 % absorbed) | 4.7 h | 4.1 h | 4.1 h |

   Rows `BR-C-T3-FAST-VSR20-LSM150-CORD-HOPT3-minus20K`, `BR-C-T3-FAST-MTS50-LSM150-CORD-HOPT3-cold` and
   `BR-C-T3-LEAST-MTS50-LSM150-CORD-HOPT3-cold` in [`options.csv`](options.csv); [`out/picks.md`](out/picks.md)
   gives the fastest and cheapest picks for each plate size. Days to a ready bed are the slowest part's arrival,
   counted from the Dec 11 quote date, plus BYU's hours at 6 a working day (estimate). The Thorlabs stage's margin
   holds only with one O-ring at 10 % squeeze (item 6).

2. **The made bed pieces set the time, not the bought stages.** The Zaber and Thorlabs stages ship in 1-5 days
   ([`reads.csv`](reads.csv), read 06:58-07:08 UTC today). Zaber's pages warn that holiday lead times may be longer
   until Jan 4. On the repo's Dec 11 quotes
   ([`fast-track/fab/out/xometry-quotes.csv`](../../fast-track/fab/out/xometry-quotes.csv)), the T3's rod MK-06c,
   heater plate MK-25 and rod-end block MK-15c all arrive Dec 30 on Xometry's fastest tier, and Jan 5 at the lowest
   price. The outsourced-parts run then quoted simplified versions of those pieces, in which a drill press or a file
   at BYU does what only one mill setup did (`MP-<piece>-S*` rows on `claude/pareto-outsourced-parts-20261212`, read
   07:22-07:40 UTC today). Their rod is the plain tube, cut, faced and polished, with the notches cut at BYU. The
   T3's and the Ø25's rods are the same tube, so they take that quote, with five notches and none. On Xometry's
   expedite tier every one of these pieces arrives Dec 18, and the T3 bed's made pieces cost about $3,600 instead of
   $1,500 (25 days) or $2,200 (by Dec 28, the `-MID` route). That route also brings the Ø40 bed to about 12 days.
   The bed rows list each piece's route ([`out/made_pieces.md`](out/made_pieces.md)); the optimizer should take the
   made pieces from issue 391's rows, not count them twice.

3. **The Ø40 hopper as drawn is off the front. The ready-made fix is the T3 hopper's slit: the same sheet shop
   re-cuts MK-08 with a 1.5 mm slit and 1.0 mm lips, the vibrator is pulsed with the stage parked beside the plate,
   and the stroke runs with the vibrator off.** As drawn, the hopper drops about 6 g a stroke, 120 layers' worth at
   30 µm (PR 355's DEM, `powder_by_config.csv`), because its 3 mm slot keeps flowing after the vibrator stops. Even
   with the stage parked, the 3 mm slot lets out 11.3 mg per mm of slot in 0.3 s (0.5 g, 10 layers' worth) before
   its own heap chokes it
   ([`hopper_d40_12V_l6_t_end0.3_z_top0.007_t_stage5.json`](sim/dem/out/hopper_d40_12V_l6_t_end0.3_z_top0.007_t_stage5.json)).
   Re-cut, the parked slit lets out 1.4 mg/mm in a 0.06 s pulse, 2.0 in 0.11 s and 3.0 in 0.3 s, and then the heap
   under it chokes it. So the pulse length sets the dose at 1.3-2.7 layers' worth at 30 µm on the Ø40 (0.06-0.14 g)
   ([`hopper_d40_12V_slit0.0015_z_lip0.001_l6_t_end0.3_z_top0.007_t_stage5.json`](sim/dem/out/hopper_d40_12V_slit0.0015_z_lip0.001_l6_t_end0.3_z_top0.007_t_stage5.json);
   PR 355 estimated 3.2 mg/mm for the same slit on the T3 hopper). The whole sequence was then run as it would be
   used: a 0.1 s pulse with the stage parked, the brake, then the stroke at 40 mm/s with the vibrator off. The
   re-cut slit lets out 1.9 mg/mm by the brake and 0.5 mg/mm more as the stage draws the heap away. Then it stops,
   2.6 mm into the stroke, and stays shut for the last 7.8 mm (0.0 mg/mm/s at the end), as PR 355 found for the
   T3's slit. That is 2.45 mg/mm: 0.11 g a stroke, 2.2 layers' worth at 30 µm on the Ø40, and 3.8 on the Ø25's
   30 mm slit ([`hopper_d40_12V_slit0.0015_z_lip0.001_l6_t_end0.4_t_off0.1_t_stage0.12_z_top0.007.json`](sim/dem/out/hopper_d40_12V_slit0.0015_z_lip0.001_l6_t_end0.4_t_off0.1_t_stage0.12_z_top0.007.json)).
   The heap rides with the bed to the cord, which sits 12 mm behind the slit and spreads it. The re-cut is the same
   flat pattern with a narrower slit, and SendCutSend quotes per part, so the price stays (estimate). A
   spring-closed shutter under the slit (`BR-D-SHUTTER`) is the backup for a free-flowing lot.

4. **The silicone cord spreads the best layer of the four tools simulated.** At both gaps it lays the most powder,
   covers the most of the strip and leaves the fewest holes, and its CV over 0.1 mm cells is the lowest. At 60 µm the
   silicone strip lays a smoother line along the stroke (CV 0.23 against 0.32), but with half the powder and twice
   the holes:

   | Tool | gap (µm) | solid laid (µm) | coverage | holes > D50 | CV along the stroke (0.1 mm) | CV over 0.1 x 0.1 mm cells | push up on the tool (N/m) | pile left ahead |
   |---|---:|---:|---:|---:|---:|---:|---:|---:|
   | 3 mm silicone cord | 40 | 11.6 | 43% | 14% | 0.35 | 0.60 | 2.78 | 95% |
   | 3 mm silicone cord | 60 | 15.2 | 54% | 8% | 0.32 | 0.54 | 1.28 | 93% |
   | 2 mm silicone strip | 40 | 7.5 | 30% | 25% | 0.46 | 0.70 | 2.37 | 97% |
   | 2 mm silicone strip | 60 | 7.8 | 33% | 17% | 0.23 | 0.56 | 0.68 | 96% |
   | HSS blade | 40 | 7.8 | 28% | 33% | 0.71 | 1.00 | 0.60 | 96% |
   | HSS blade | 60 | 8.9 | 32% | 30% | 0.58 | 0.86 | 0.12 | 95% |
   | counter-rotating Ø10 roller | 40 | 3.1 | 14% | 51% | 0.52 | 1.03 | 0.18 | 98% |
   | counter-rotating Ø10 roller | 60 | 4.7 | 20% | 36% | 0.33 | 0.70 | 0.02 | 98% |

   Each case's JSON and picture are in [`sim/dem/out/`](sim/dem/out/) (`spread_<tool>_g<gap>.json`). The front ranks
   tools by the cell CV at 40 µm, which barely depends on the strip's width (the CV along the stroke does; see the
   checks below). Ranking them by coverage or holes, at either gap, gives the same tool at the top.

   **The checks Edison's review asked for**, both at a 40 µm gap: a strip twice as wide (0.8 mm, 25,800 grains) and
   a contact five times stiffer (E = 5 MPa). Each ran about two hours on one core:

   | Tool | case | solid laid (µm) | coverage | holes > D50 | CV over 0.1 x 0.1 mm cells | CV along the stroke | push up on the tool (N/m) |
   |---|---|---:|---:|---:|---:|---:|---:|
   | 3 mm silicone cord | [0.4 mm strip, 1 MPa (as above)](sim/dem/out/spread_cord_g40.json) | 11.6 | 43% | 14% | 0.60 | 0.35 | 2.8 |
   | 3 mm silicone cord | [0.8 mm strip](sim/dem/out/spread_cord_g40_W0.0008.json) | 12.6 | 46% | 12% | 0.57 | 0.22 | 3.0 |
   | 3 mm silicone cord | [5 MPa contact](sim/dem/out/spread_cord_g40_E5e6.json) | 12.0 | 45% | 9% | 0.53 | 0.28 | 13.6 |
   | HSS blade | [0.4 mm strip, 1 MPa (as above)](sim/dem/out/spread_hss_g40.json) | 7.8 | 28% | 33% | 1.00 | 0.71 | 0.6 |
   | HSS blade | [0.8 mm strip](sim/dem/out/spread_hss_g40_W0.0008.json) | 9.3 | 33% | 26% | 0.87 | 0.29 | 0.7 |
   | HSS blade | [5 MPa contact](sim/dem/out/spread_hss_g40_E5e6.json) | 9.1 | 35% | 20% | 0.67 | 0.43 | 3.0 |

   The cord stays ahead of the HSS blade on every area measure in both checks. The cord's laid amount, coverage and
   cell CV move 3-11 %, the blade's 13-33 %. The CV along the stroke averages each 0.1 mm bin across the strip's
   width, so it falls as the strip widens (0.35 to 0.22 for the cord, 0.71 to 0.29 for the blade); that is why the
   front ranks by the cell CV. The push on the tool rises about fivefold with the contact stiffness, so the DEM's
   forces are not converged (item 5 uses both).

   One stroke at real particle size (PR 355's LAMMPS model, 20-75 µm AlSi10Mg) in a periodic 0.4 mm strip over a rough
   last layer, from a 1 mm² pile at 40 mm/s ([`sim/dem/spread_more.py`](sim/dem/spread_more.py)). This study puts
   the pile outside every tool body; PR 355's setup started it inside the HSS blade, which is why its HSS row
   (packing 0.16, coverage 38 %, CV 0.48) is better than this one. All four tools carry 95-98 % of the pile on past
   the 3.6 mm strip; the roller lays the least of what it passes. The literature agrees on both counts (Edison's
   review for this study, [`edison/pareto-bed-recoater`](../../edison/pareto-bed-recoater/answer.md)):
   - A counter-rotating roller jams below a gap of about 1.25 x D90, a blade below about 1 x D (Nan et al. 2020,
     [doi:10.1016/j.powtec.2019.12.023](https://doi.org/10.1016/j.powtec.2019.12.023)). Zhang et al. 2020 found
     rollers reach a packing of only 0.15 at gap/D90 0.69-1.04, pushing most of the powder off the platform, and
     0.52 at 2.1-2.4 ([doi:10.3390/ma13102285](https://doi.org/10.3390/ma13102285)). With this powder's D90 of
     60 µm, a 40 µm gap is 0.67 x D90, and even the steady effective layer of 30 and 40 µm layers (about 50 and
     67 µm, [`edison/followup-powder-spreading`](../../edison/followup-powder-spreading/answer.md)) is under the
     roller's 75 µm. The roller is out for this machine.
   - Compliant lips and brushes give the same density and roughness as an HSS blade (Sa 5.9, 6.2 and 6.0 µm; Horn
     et al. 2024, [doi:10.1016/j.powtec.2023.119356](https://doi.org/10.1016/j.powtec.2023.119356)), and they
     finish builds that an HSS blade has to stop when a thin wall or overhang stands proud (Reijonen et al. 2024,
     [doi:10.1007/s00170-023-12853-5](https://doi.org/10.1007/s00170-023-12853-5)). A crash notches a silicone lip
     up to 1.5 mm deep (Brenner et al. 2023,
     [doi:10.1007/s40964-023-00471-2](https://doi.org/10.1007/s40964-023-00471-2)), so the cord is a wear part:
     keep spare lengths.

   The brush is not simulated: PR 355's rigid-tuft brush combed through the pile without
   spreading it, so the brush rows fail the "spreading result" gate. Single strokes lay well under half a
   gap's worth; a steady layer packs to about 0.5 only after several layers, which these runs do not model.

5. **The hopper blade gives way under force, and a soft cord is what that design relies on.** CalculiX on the carrier
   as drawn (bracket, arm, 20 ga stainless hopper, clamp; joints bonded, carriage rigid,
   [`sim/fea/blade_fe.py`](sim/fea/blade_fe.py)) puts the blade line's lift at **11.0 µm/N (worst point 14.8) on the
   Ø40 and 16.8 µm/N (26.1) on the T3**. The T3's hopper is 95 mm tall on a 121 mm upright. So 2.0 N and 1.15 N lift
   the blade a full 30 µm layer ([`blade_d40.json`](sim/fea/out/blade_d40.json),
   [`blade_t3.json`](sim/fea/out/blade_t3.json)). Drag along the stroke pushes the blade line back 6.4 µm/N on the
   Ø40 and 19 µm/N on the T3, and moves it up or down only 0.3 and 1.6 µm/N on average (at most 0.6 and 2.0), so
   the drag itself barely changes the gap: the powder's upward push is what lifts the blade. The 3 mm silicone
   cord adds 45 µm/N over 46 mm and 36 µm/N over 57 mm (plane strain, CalculiX,
   [`cord.json`](sim/fea/out/cord.json)). The powder's push on the cord is not converged in the DEM: it is 2.8 N/m
   with the 1 MPa contact and 13.6 N/m with a 5 MPa contact (item 4's check), nearly in step with the stiffness. Allowing for the push easing as the cord rises (as it does from the 40 to the
   60 µm gap), the cord and carrier ride up about 6 µm a stroke at 1 MPa and about 18-20 µm at 5 MPa, on both beds
   (an estimate). The real contact, AlSi10Mg grains on 60A silicone, is set by the silicone and is nearer the
   second, so expect the cord to lay up to two-thirds of a 30 µm layer more than its set gap, and set the gap on
   the bench with the real cord. About 0.5 N spread along the blade lifts the cord a full layer. On the 13 mm edge
   of one bar standing proud it takes about 0.2 N (the cord gives 159 µm/N over 13 mm), so the cord rides over it
   rather than knocking the part. An HSS blade on this carrier is little stiffer:
   1.15 N lifts it a layer at the T3's worst point.

6. **One O-ring at 10 % squeeze, not two at 15 %, keeps the Thorlabs stage inside its rating.** CalculiX on the
   AS568-112 FKM rod seal (axisymmetric, Mooney-Rivlin, contact; [`sim/fea/oring_fe.py`](sim/fea/oring_fe.py))
   gives 22.2 / 39.8 / 64.5 N of contact at 10 / 15 / 20 % squeeze, within 3-6 % of the Lindley closed form
   that struct.md used ([`oring.json`](sim/fea/out/oring.json)). At a breakout friction of 0.5, one O-ring at 10 %
   adds 11.1 N. The worst piston load, stack plus breakout plus the rope seal, is then 17.4 N on the Ø25, 20.3 N on
   the Ø40 and 33.1 N on the T3. The KMTS50E/M (44 N vertical) has margins of 2.5, 2.2 and 1.33; the X-VSR20A
   (100 N) has 5.7, 4.9 and 3.0. Two O-rings at 15 % break out at 40 N on their own, so they do not fit the
   Thorlabs stage. The literature the repo gathered recommends 15-25 % squeeze for glands that see vacuum and low
   positive pressure ([`edison/followup-sealing-o2`](../../edison/followup-sealing-o2/answer.md)). FT-1's box is
   flow-purged at +5-10 mbar, so 10 % on a moving rod is low but workable. At 15 % the Thorlabs stage's margin on
   the T3 drops to 1.05, below the 1.25 gate, while the X-VSR20A keeps 2.4 at 15 %, 1.8 at 20 % and 1.6 with FT-1's
   two O-rings at 15 % (`margin_by_seal` on the `BR-Z-` rows). Only the Zaber stage leaves room for a firmer seal.
   The X-VSR20A without its encoder is $333 cheaper than the -E01, but it cannot tell when it stalls.
   A beam model of the column (rod-end block, the 12.7 x 0.89 mm tube rod, the O-ring as a 59 N/mm lateral spring
   from the O-ring FE, and the plate stack; [`sim/fea/piston_fe.py`](sim/fea/piston_fe.py),
   [`piston.json`](sim/fea/out/piston.json)) shows the stage carriage takes 97.5 % of a side push on the plate, at
   123 N·mm per N. The plate moves 3.5 µm/N, so the well's 0.1 mm clearance only takes over at 28 N. A recoater
   crash at the X-LSM's full 25 N continuous thrust would put 3.1 N·m on the carriage, just past the X-VSR's 3 N·m.
   Lowering the recoater stage's run current (the `driver.current.run` setting in Zaber's ASCII protocol,
   [manual](https://www.zaber.com/protocol-manual?protocol=ASCII)) until its thrust is about 20 N keeps a crash
   inside it; the thrust a given current gives is to be checked on the bench. The powder's own drag on the cord,
   under 0.1 N with the DEM's 1 MPa contact and about 0.4 N with the 5 MPa one, puts a negligible moment on the
   carriage.

7. **Plate heat, not the laser, sets the build time, and two levers halve it at no part cost.** Scaled from the repo's
   mesh-checked FE on its two beds ([`sim/thermal/thermal_scaling.py`](sim/thermal/thermal_scaling.py),
   [`thermal_scaling.md`](sim/thermal/out/thermal_scaling.md)), the laser heat a plate can absorb and stay within
   +10 K runs from 8.1 W (Ø25) to 45.5 W (T3) with the block at set point. With the block 20 K low it runs from
   15.1 W to 81.7 W, and with the block unheated (it settles near 155 °C) from 31.5 W to 121.5 W. At 300 W and 45 %
   absorbed, the first three E8 bars take 8.4 h with the block at set point, 4.7 h with it 20 K low and 4.1 h with
   it unheated, where the scan itself sets the pace and no dwell is needed. The unheated block makes the plate
   outgrow its bore by 118 µm end to end on the T3, against 100 µm drawn a side, so the bore must be drawn longer
   before it is ordered.

8. **The other options.**
   - The igus lead-screw stage fails the 6-week threshold (40-45 working days to ship).
   - The MISUMI LX ball-screw stages give the cheapest combinations on paper, about $4,000-$5,000. They show no price
     until configured and need their own motor, driver and controller (estimated at 14 h each), so those rows are
     estimates.
   - The fixed plate with a lifted recoater leaves out the rod, gland and rod-end block, but now that the simplified
     pieces arrive Dec 18 it saves no time and costs more. It is also only a concept: the blade must run inside a
     walled well, the scan head must ride a second lift to keep focus (the Rayleigh range is 3.9 mm), and nothing is
     drawn.
   - The doser line (PR 355's auger line) and a dose piston both lose to the hopper on cost and time. They are worth
     having only if the hopper fix fails on the bench.
   - A spring-closed shutter under the slot ($20-40) is the backup for a free-flowing lot.
   - No bought blade holder for a desktop LPBF recoater was found. EOS's store lists blades for its M 100 (an HSS
     blade 110 x 12 x 10 mm, a ceramic blade and a strip brush) but no holder, and shows no price: "Contact Sales",
     businesses only ([store.eos.info](https://store.eos.info/collections/recoater-blades), read 2026-12-12 08:15 UTC).
     A bought blade would still need a made holder, so the cord on the hopper as drawn stays the pick.

## What each option is

| Group | Options (option_id prefix) | Source of price and lead |
|---|---|---|
| Bed | Ø25 sleeve in the Ø40 well, Ø40 (FT-1), 112 x 22 one-bar, 112 x 36 two-bar, 112 x 51 three-bar (FT-1T3), each on the cheapest, by-Dec-28, fastest and bought-clamp routes (`BR-P-`, `-MID`, `-FAST`, `-CLAMP`); substrates laser-cut by OSH Cut or cut from a ground blank | the repo's Xometry, SendCutSend and OSH Cut quotes, and issue 391's quotes of the simplified pieces; the one- and two-bar beds scaled from the T3's (estimate) |
| Piston | Zaber X-VSR20A-E01, X-VSR20A, X-VSR40A; Thorlabs KMTS50E/M; Thorlabs MLJ250/M lab jack; MISUMI LX; igus drylin SHT; fixed plate with a lifted recoater (`BR-Z-`) | read live today ([`reads.csv`](reads.csv)); LX, igus and the fixed plate are estimates |
| Recoater stage | Zaber X-LSM150B, X-LSM100B; MISUMI LX (`BR-RS-`) | read live; LX an estimate |
| Spreader | silicone cord, HSS blade, silicone strip, brush, counter-rotating roller (`BR-SP-`) | Pololu gearmotor read live; the rest estimates |
| Powder delivery | Ø40 hopper as drawn, Ø40 hopper fixed, T3 hopper (and narrowed copies), shutter, doser line, dose piston (`BR-D-`) | sheet quotes; doser line from `doser-line.md` |
| Plate heat | well block at set point, block 20 K below, stock plate in an unheated block (`BR-H-`) | LulzBot cartridges read live; H5 from parts.csv |

A combination (`BR-C-<plate>-<route>-<piston>-<stage>-<spreader>-<delivery>-<heat>`) takes one of each. It is
dropped if the recoater stage is too short for the stroke (the 112 mm plates need the X-LSM150B; a dose piston needs
60 mm more). Costs are summed with Utah sales tax (7.45 %, Provo) and estimated shipping; lead is the slowest part.
The deck plate, gas nozzle and collector, enclosure, laser, optics and controls belong to other runs and are not
included.

## Gates and objectives

Each combination passes or fails these gates:

- **Safety:** every component passes, with notes. The roller's brushed gearmotor is an ignition source near
  combustible fines, so its power is interlocked to low O₂ (or a brushless motor is used). The doser line and the
  dose piston hold more powder in the box.
- **Dose:** between 1.2 and 6 layers' worth a stroke at 30 µm.
- **Spreading:** a spreading result exists for the tool.
- **Piston:** load margin of at least 1.25.
- **Time:** parts in hand within 42 days.

The objectives among the passing combinations are:

- more E8 bars a build (then more density cubes);
- lower single-stroke layer CV over 0.1 x 0.1 mm cells, at a 40 µm gap;
- fewer days to a ready bed;
- lower expected cost;
- a shorter first build at 300 W.

Combinations that fail, and why, are counted at the end of [`out/front.md`](out/front.md).

## Methods

- **Prices and lead times.**
  - Stages, heaters and the gearmotor were read live on 2026-12-12 between 06:58 and 07:13 UTC, with headless Chrome
    on the runner ([`reads.csv`](reads.csv): each URL and its UTC time).
  - Made pieces come from the repo's 2026-12-11 quotes and from the outsourced-parts run's 2026-12-12 quotes of the
    simplified pieces (issue 391). Lead days are counted from Dec 11. Xometry's expedite cards read on Dec 12 give
    Dec 18 themselves; for the Dec 11 quotes, an order placed on Monday 14 December lands about 3 days later than
    shown.
  - Each bed is priced on four routes. `least`: the date the cheapest route of every piece sets, then each piece's
    cheapest route that arrives by then. `-MID`: the same for a Dec 28 deadline. `-FAST`: the same for the earliest
    date every piece can make. `-CLAMP`: `-FAST` with a bought flange-mount shaft clamp in place of MK-15c (an
    estimate).
  - A combination that leaves pieces out (the heater plate under an unheated block, the rod pieces under a fixed
    plate) is credited their price and their BYU hours on its own route.
  - No site was logged in to, no cart was used, and nothing was ordered or requested.
  - Zoro's ground-blank pages came back empty, so their prices are search snippets (estimates).
- **Spreading DEM** ([`sim/dem/spread_more.py`](sim/dem/spread_more.py)): PR 355's `dem.py` and `spread_dem.py`
  (LAMMPS, JKR cohesion 1 mJ/m², E 1 MPa for spreading), plus a counter-rotating Ø10 roller (surface at the
  traverse speed), a 2 mm silicone strip, the force on the tool, a CV over 0.1 x 0.1 mm cells, and overrides for
  the strip's width and the contact's stiffness (the checks in item 4).
- **Hopper DEM** ([`sim/dem/hopper_fix.py`](sim/dem/hopper_fix.py)): PR 355's `hopper_dem.py` (coarse-grained,
  l = 6, vibration from MuJoCo) on the Ø40 hopper with its outlet as drawn and re-cut, the stage parked, and on the
  re-cut one through the whole sequence (a 0.1 s pulse parked, the brake, then 10 mm of stroke).
- **FEA** (CalculiX 2.21, gmsh 4.15's Python API for the meshes):
  - The blade carrier: quadratic tetrahedra, 48,000 elements on the Ø40 and 142,000 on the T3, with 1 N spread
    along the blade line, up and along the stroke in turn. The cross terms of the two load cases agree (the lift
    under 1 N of drag equals the drag-wise move under 1 N of lift, as reciprocity requires), a check on the solve.
  - The O-ring: axisymmetric CAX8R, Mooney-Rivlin from struct.md's E, surface-to-surface penalty contact with
    steel strips, squeezed to 20 %.
  - The cord: the same model in plane strain, silicone 60A.
  - The piston column: B32R beams (pipe and rectangular sections) with the gland as a spring, and a 1 N side push
    at the plate top.
- **Thermal** ([`sim/thermal/thermal_scaling.py`](sim/thermal/thermal_scaling.py)):
  - The allowed laser heat P10 is fitted as a x plate area + b x perimeter to the repo's FE on the Ø40 and the T3,
    at set point and with the block 20 K low (`fast-track/analysis/out/configurations/thermal/README.md`).
  - The plate-to-block conductance is 0.0066 and 0.0064 W/K per mm of perimeter on the two beds, so it is scaled
    by perimeter.
  - The unheated block settles where its gain from the plate equals its loss to the box (the box near the floor
    is taken as 40 °C).
  - Layer time is the longer of the no-dwell layer and A x E_layer / P10.

## Rerunning

Python 3 with numpy, matplotlib and gmsh; LAMMPS with the GRANULAR and PYTHON packages (the DEM, from PR 355's
`analysis/powder/deposit/`); CalculiX's `ccx`.

```
python bed_recoater.py            # options.csv, out/front.md, out/front.csv, out/picks.md, out/made_pieces.md, out/combos.csv.gz
python plot_front.py              # out/front.png
python sim/dem/spread_more.py run --case cord_g40            # one spreading case; overrides as __key=value (gap, E, W)
python sim/dem/spread_more.py table                         # sim/dem/out/spread_table.md
python sim/dem/hopper_fix.py run --case "d40_12V__slit=0.0015__z_lip=0.001__l=6__t_end=0.4__t_off=0.1__t_stage=0.12__z_top=0.007"
python sim/fea/blade_fe.py all && python sim/fea/oring_fe.py && python sim/fea/cord_fe.py && python sim/fea/piston_fe.py
python sim/thermal/thermal_scaling.py
```

Each spreading case took about an hour on one core, and each hopper case 40-70 minutes.

## Limits

- The spreading metrics are single strokes on a 0.4 mm strip: they rank the tools and do not predict the steady
  layer. Edison's review puts the strip (about 11 x D50) at the narrow end of published practice, and the
  1 MPa modulus at the low end; with JKR cohesion a soft contact may understate jamming forces and overstate how
  well a tool conforms ([`edison/pareto-bed-recoater`](../../edison/pareto-bed-recoater/answer.md), item 3). The
  checks in item 4 (a strip twice as wide, a contact five times stiffer, cord and HSS) keep the ranking, but the
  forces on the tools scale with the stiffness, and the roller and strip were not re-checked.
- The hopper DEM is coarse-grained (grains 6 x real size) on a 1 mm slice, as in PR 355. Both slits are far below
  the static arching width for this powder (5-20 mm by Jenike's method, Edison's estimate), so they rely on the
  vibrator to flow and on its stopping to arch. No published slot doser at this scale was found, so the pulse
  length that gives 1.5 layers has to be set on the bench with the real powder lot.
- Blade deflection comes from bonded joints on a rigid carriage, so it is a lower bound on the compliance.
- The cord's hardness (60A) is assumed.
- Thermal for the Ø25, one-bar and two-bar plates is scaled, not run; the Ø40 and T3 numbers are the repo's FE.
- BYU hours are estimates.
- The simplified pieces are issue 391's drawings and quotes, read this morning, not this study's. The T3's and the
  Ø25's rods take MK-06a-S2's quote because the shop delivers the same plain tube; neither was quoted on its own.
  Expedite cards change by the hour, so re-read them before ordering.
- The one- and two-bar beds' prices are the T3's scaled by 0.85 and 0.92.
- The MISUMI LX, the bought clamp, the fixed plate, the cord, strip, brush and shutter prices, and shipping are
  estimates. McMaster needs a login to show prices, so it was not read. Zoro's pages came back empty to the
  runner and were not retried through the lab Pi rig, so the ground blanks' prices are search snippets.
  MISUMI's LX page showed no price unconfigured at 07:00 UTC; a second try at 11:42 UTC, to price a configured part
  number, got Access Denied from MISUMI's CDN, so it was left there.
- No vendor CAD was used. The lab's cache has no models of the MTS50, X-VSR or X-LSM, so the FE takes its geometry
  from the repo's drawings.
