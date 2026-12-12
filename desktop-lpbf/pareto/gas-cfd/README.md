# Pareto study: argon over the bed with bought or outsourced nozzles (OpenFOAM)

For [issue #389](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/389), run 2026-12-12 from 06:47 UTC,
from the planning run on PR #294. `options.csv` (rows with `area = gas`) follows the shared results format of the
Pareto runs.

## Answer

**Don't buy a jet nozzle. Have an even slot laser-cut or printed to the sweep's best shape: 128 mm wide for the T3,
55 mm wide for the Ø40. Run it 10 % over its design flow.**

- **The bought jets fail.** No stock air knife, flat-fan row or drilled-hole row gave a good sheet over the T3 bed.
  Each was worse than the current nozzle on fume, on shear, or on both.
- **The T3: the sweep's best slot.** The family that works is a slot with an even exit, which a perforated-sheet or
  porous face in a laser-cut stack, or a DMLS nozzle with a printed straightener, can make. The best found here is a
  128 × 5 mm slot with the deck as its floor, its exit 15 mm before the plate, at 100 L/min of argon:
  - it peaks at 0.079–0.083 Pa on the plate on three meshes, against the 0.118 Pa at which 63 µm powder lifts;
  - 69–82 % of the plate is at 2.5 m/s or more 3 mm up, and all the fume is caught;
  - as a laser-cut stack with a perforated face ([`GAS-T3-OPT-PERF-LASER`](options.csv)) it costs about $310 and
    takes about a week; in DMLS ([`GAS-T3-OPT-DMLS`](options.csv)) about $210 and 16 days. Both are estimates from
    the nearest quoted parts, since the parts need a new drawing.
- **The Ø40: the same recipe, 55 mm wide** ([`GAS-D40-OPT-OSHCUT`](options.csv): a 55 × 5 mm slot with the deck as
  its floor, 15 mm before the plate, 43 L/min, as a laser-cut stack like FT-1's MK-11; about $160 and a week, an
  estimate):
  - the whole plate peaks at 0.079 / 0.081 / 0.083 Pa on the coarse, medium and fine meshes (GCI 6 %; 0.087 Pa
    extrapolated), and the Ø30 build area at 0.068–0.072 Pa;
  - 92 / 97 / 99 % of the plate, and all of the build area, is at 2.5 m/s, and all the fume is caught.
- **FT-1's own flat parts are the stopgap for the Ø40** ([`GAS-D40-MK11-OSHCUT-32`](options.csv): no new drawing;
  OSH Cut's instant quote is about $110 and 5 days). Turned up from 27 to 32.4 L/min:
  - they put 91–93 % of the plate, and all of the build area, at 2.5 m/s, with 0.086–0.088 Pa over the build area;
  - but the plate's rim beside the slot's ends reaches 0.101 / 0.113 / 0.119 Pa on the coarse, medium and fine
    meshes (0.124 Pa extrapolated): the 0.118 Pa lift threshold.
- **Run either recipe 10 % over its design flow** (110 L/min on the T3, 47 L/min on the Ø40), and meter the argon.
  - Both recipes sit just over 2.5 m/s. In 2D, 10 % less argon, or the slot's floor 0.5 mm proud of the deck, slows
    the sheet 5–10 % and takes most of the plate under 2.5 m/s.
  - In 3D at the higher flows, the whole plate is at 2.5 m/s on every mesh, and the peak rises about 15 %:
    0.088–0.095 Pa on the Ø40 (0.099 Pa extrapolated) and 0.089–0.094 Pa on the T3. That is still under the lift
    threshold.

Every number below is from a study of three or four meshes in [`out/studies/`](out/studies/); the tables are in
[`out/report.md`](out/report.md).

1. **The bought jets fail.**
   - **The air knife** (EXAIR 110006SS: 6 in., 303 stainless, $589 list; at the bed 85 mm before the plate,
     25 L/min; 2D, [`KNIFE_T3`](out/studies/KNIFE_T3.json)) catches only 64 / 44 / 46 % of the fume on the three
     meshes. Its 50 m/s jet drags 17–27 times its own flow across the plate, and a collector drawing the knife's
     25 L/min can't take that. It also puts 0.139 / 0.141 / 0.154 Pa on the plate (11–17 % of the plate over
     0.118 Pa, not converged) and 2.8–3.1 Pa on the deck in front of it.
   - **A row of Ø1.5 mm holes at 3 mm pitch** (a drilled tube or a laser-cut face; 1.5 mm up, 15 mm before the
     plate, 33 L/min; one pitch of an endless row, [`HOLES_T3`](out/studies/HOLES_T3.json)): the 7.8 m/s jets
     merge into a sheet of only 2.11 m/s at 3 mm, so none of the plate is at 2.5 m/s. It puts 0.247 / 0.253 /
     0.263 Pa on the plate in streaks where neighboring jets meet (31 % of the plate over 0.118 Pa on the fine mesh), and
     catches 71 / 71 / 68 % of the fume.
   - **Flat-fan nozzles** (6 × 1.5 mm orifices fanned 40°, as Loc-Line's 1/4 in. flat nozzle, at 15 mm pitch,
     40 L/min; one pitch, [`FLAT_T3`](out/studies/FLAT_T3.json), the three lower meshes): each fan's 9.3 m/s jet
     hits the plate's front edge at 0.628 / 0.584 / 0.547 Pa (GCI 12 %), and 54 % of the plate is over 0.118 Pa.
     Only 34–38 % of the plate is at 2.5 m/s, and 58–66 % of the fume is caught. Loc-Line's acetal is also rated
     to only 170 °F, so [`GAS-T3-FLAT-LOCLINE`](options.csv) fails the safety check beside the 200 °C plate.
2. **An even slot at the current nozzle's place does a little better than the current nozzle, without its hand-cut
   screens and pin.**
   The even 120 × 4 slot, 2 mm over the deck, 7 mm before the plate, at 86 L/min
   ([`U120_T3`](out/studies/U120_T3.json)):
   - puts 0.104–0.106 Pa on the bars on all three meshes, and 0.111 / 0.119 / 0.122 Pa at the plate's side
     margins, under the slot's end vortex (GCI 2.9 %, or 11 % on Roy's conservative basis; 0.125 Pa extrapolated);
   - puts 73 / 75 / 79 % of the plate at 2.5 m/s and catches 98–99.6 % of the fume.

   A laser-cut stack with a perforated face and one layer of 100-mesh cloth makes this exit
   ([`GAS-T3-PERF-LASER`](options.csv): about $280, 7 days, 1.7 kPa supply). So does a 3 mm sintered 316L strip
   ([`GAS-T3-SINTER-FACE`](options.csv): about $770, 17 days, about 9 kPa), or a DMLS nozzle with a printed
   straightener ([`GAS-T3-EVEN-DMLS`](options.csv): about $210, 16 days). Whether a given face really makes an
   even exit is a bench check.

   **Widened to 128 mm** at the same exit speed (91.7 L/min; [`U128_T3`](out/studies/U128_T3.json)), the slot's ends
   clear the plate by 8 mm, and the peak at the margin goes:
   - the plate peaks at 0.104 / 0.106 / 0.105 Pa on the coarse, medium and fine meshes, over the bars, against
     0.111 / 0.119 / 0.122 Pa at the margin for the 120 mm slot;
   - the sheet is the same (2.62–2.65 m/s, 72 / 75 / 79 % of the plate at 2.5 m/s), and 99.0–99.8 % of the fume is
     caught;
   - as a laser-cut stack ([`GAS-T3-PERF128-LASER`](options.csv)) it costs about $300 and takes about a week (an
     estimate: a new drawing).

   Its extra-coarse mesh did not converge (pressure residual 0.028), so its study uses the coarse, medium and fine
   meshes, as the 120 mm slot's does.
3. **The sweep's best changes three things about that slot:** it lowers the exit onto the deck, sets it 8 mm
   further back (15 mm before the plate), and widens it to 128 mm so the slot's ends clear the plate. Then it runs
   it at 100 L/min (2.6 m/s at the exit) ([`OPT_T3`](out/studies/OPT_T3.json)).
   - The plate's peak falls to 0.079 / 0.082 / 0.083 Pa on the coarse / medium / fine meshes (GCI 0.9 %, or 4.1 % on
     Roy's basis; 0.083 Pa extrapolated): about a third under the even 120 mm slot, and a fifth under the 128 mm one.
     The bars see 0.073–0.076 Pa.
   - The sheet is about the same: 2.55–2.59 m/s at 3 mm and 69 / 76 / 82 % of the plate at 2.5 m/s.
   - All the fume is caught, and 4.2–4.7 % of the AlSi10Mg spatter falls back on the bars, against 5.0–5.9 % for
     the even slot.
   - The price is the deck in front of it. In the model, the deck's shear falls from 0.20–0.26 Pa 2 mm past the
     exit to 0.09 Pa at the plate's edge, against 0.14–0.18 Pa for the even slot. Keep the dose and any loose
     powder off the first 10 mm past the exit.
   - In 2D the same slot 7 mm before the plate puts 96 % of the plate at 2.5 m/s but peaks at 0.115 Pa, and
     25 mm before it gives 57 % and 0.057 Pa. 15 mm is the balance (see the sweep below).
4. **The current nozzle with fix 2 settles at 0.115 Pa over the bars.** Its measured exit profile
   ([`REF_T3`](out/studies/REF_T3.json)):
   - puts 0.1146 / 0.1156 / 0.1146 Pa on the bars on 0.20 / 0.49 / 1.18 million cells, just under the 0.118 Pa
     threshold; the plate's 99th percentile is 0.113 Pa on all three;
   - peaks on the plate at 0.140 / 0.128 / 0.132 Pa, oscillating with the mesh. That peak is a few cells on the
     plate's side margins (0.1–0.4 % of the plate over 0.118 Pa), outside the bars;
   - gives a sheet of 2.60–2.65 m/s at 3 mm, 67 / 71 / 75 % of the plate at 2.5 m/s, and catches 98–99 % of the
     fume.

   So the three-bar bed's peak, which the planning run left unsettled at 0.106–0.142 Pa, is 0.115 Pa over the bars
   and 0.13–0.14 Pa on the plate's margins. (The repo's full-CAD runs in
   [`ft1t3.md`](../../fast-track/analysis/out/cfd/ft1t3.md) give 0.103–0.109 Pa over the blanks and 0.138–0.155 Pa
   on the plate.) That holds in this reduced model, whose fix-2 sheet is 8–9 % slower than the repo's full-CAD run
   (see Limits).
5. **Other plates.**
   - **Single bar** (112 × 21 plate, one 104 × 13 blank; the sweep's best nozzle with the collector 30 mm closer;
     [`OPT_BAR1`](out/studies/OPT_BAR1.json), the three lower meshes): the whole plate is at 2.5 m/s (2.64–2.65 m/s
     mean). It peaks at 0.076 / 0.078 / 0.081 Pa, catches all the fume, and 0.5–1.3 % of the AlSi10Mg spatter falls
     back on the bar.
   - **Ø40, FT-1's flat MK-11 parts at 27 L/min** ([`U45_D40`](out/studies/U45_D40.json)):
     - 0.066–0.068 Pa over the Ø30 build area (the repo's full-CAD run: 0.064–0.070 Pa), and 0.079 / 0.082 /
       0.088 Pa at the plate's rim beside the slot's ends, rising with the mesh;
     - 96–98 % of the fume caught, and 2.3–3.0 % of the spatter back on the build area;
     - but the even exit runs at 2.46 m/s, so the sheet is 2.18–2.26 m/s and none of the plate reaches 2.5 m/s in
       this model. The repo's run of the real nozzle gives 2.63 m/s.
   - **The same parts at 32.4 L/min** ([`GAS-D40-MK11-OSHCUT-32`](options.csv); the repo's higher-flow case;
     [`U45_D40_32`](out/studies/U45_D40_32.json): the three lower meshes, then the fine one, since the rim's peak was
     still rising; the GCI uses coarse / medium / fine). Only the regulator changes:
     - the sheet is 2.70–2.71 m/s, with 91 / 92 / 93 % of the plate and all of the build area at 2.5 m/s;
     - the build area peaks at 0.086–0.088 Pa on all four meshes, under 0.094 Pa;
     - the rim reaches 0.099 / 0.101 / 0.113 / 0.119 Pa (GCI 5.9 %, or 19 % on Roy's basis; 0.124 Pa
       extrapolated), at the 0.118 Pa threshold, and 0.1 % of the plate is over it on the fine mesh;
     - 97–98 % of the fume is caught, and 1.5–1.8 % of the spatter falls back on the build area.
   - **The Ø25 sleeve in the Ø40 well**, read from the same flows over the Ø24.8 plate:
     - at 27 L/min ([`U45_D25`](out/studies/U45_D25.json)), 0.066–0.068 Pa and 98–100 % of the fume, but
       2.23–2.30 m/s;
     - at 32.4 L/min ([`U45_D25_32`](out/studies/U45_D25_32.json), four meshes), all of the plate at 2.5 m/s
       (2.72–2.75 m/s), 0.085–0.088 Pa, all the fume, and 0.3–0.7 % of the spatter back.
   - **The sweep's recipe on the Ø40** ([`GAS-D40-OPT-OSHCUT`](options.csv): a 55 × 5 slot with the deck as its
     floor, 15 mm before the plate, 43 L/min, as a new laser-cut stack; [`OPT_D40`](out/studies/OPT_D40.json): the
     three lower meshes, then the fine one, since this is the recipe for the optimizer's Ø40 machine; the GCI uses
     coarse / medium / fine):
     - the whole plate peaks at 0.076 / 0.079 / 0.081 / 0.083 Pa at its front edge (GCI 6.0 %, or 15 % on Roy's
       basis; 0.087 Pa extrapolated), and the build area at 0.065–0.072 Pa (GCI 1.2 %);
     - 87 / 92 / 97 / 99 % of the plate (96–100 % of the build area) is at 2.5 m/s, with a 2.59–2.63 m/s mean. Here
       the share converges (GCI 0.4 %), as it nears 100 %;
     - all the fume is caught, and 0.8–1.8 % of the spatter falls back on the build area.

     Over the Ø25 the same flow gives 0.063–0.067 Pa and puts the whole plate at 2.6 m/s
     ([`OPT_D25`](out/studies/OPT_D25.json)).

     For the Ø40, then, the recipe's new stack (about $160 and a week) keeps the whole plate at 0.08 Pa, at
     43 L/min. FT-1's own flat parts at 32.4 L/min need no new drawing and keep the build area at 0.088 Pa, but put
     the plate's rim at the threshold. With the Ø25 sleeve, that rim falls on the sleeve's top instead of the plate.
6. **Chambers.** The cases above sit in FT-1's Saginaw box (398 × 296 mm inside, 148 mm over the powder). Two of
   the chamber run's boxes (`claude/pareto-chamber-20261212`, `chamber/options.csv`) were checked on the three lower
   meshes, against the same case in FT-1's box on the matching meshes:
   - **The roomier stock box, CH-05** (Hubbell-Wiegmann 20 × 16 × 8 in., about 500 × 400 mm inside and 137 mm over
     the powder, the flow along its 400 mm; [`OPT_T3_CH05`](out/studies/OPT_T3_CH05.json)), with the sweep's best on
     the T3. On the coarse and medium meshes its sheet speed and shear are within 1 % of those in FT-1's box:
     - the plate peaks at 0.0789 / 0.0811 Pa against 0.0794 / 0.0817 Pa;
     - the sheet is 2.55 / 2.57 m/s in both, with 68 / 76 % of the plate at 2.5 m/s against 69 / 76 %;
     - all the fume is caught in both, and the deck sees the same 0.26 / 0.20 Pa from 2 mm past the exit;
     - only the spatter moves: 5.1 / 5.4 % of the AlSi10Mg back on the bars against 4.7 / 4.2 %.
   - **The smallest box, CH-07** (FT-1V's 12 in. cube, 289.6 mm inside, 220 mm over the powder;
     [`U45_D40_CH07`](out/studies/U45_D40_CH07.json)), with FT-1's flat parts on the Ø40 at 27 L/min. On the
     medium mesh its sheet speed and shear are within 0.5 % of those in FT-1's box:
     - the sheet is 2.25 m/s in both;
     - the plate peaks at 0.0821 Pa against 0.0825 Pa, at the same spot on the rim, and the build area at 0.067 Pa
       in both;
     - it catches 97.9 % of the fume against 97.6 %, and 3.1 % of the spatter falls back against 3.0 %.

     On the coarse mesh the plate's peaks differ by 6 % (0.074 against 0.079 Pa), but they sit on different spots:
     the rim in the cube, the plate's far edge in FT-1's box.

   Within the model, then, the sheet is set by the nozzle and the collector, 7–15 mm from the plate, and not by the
   box around them: the gas results carry over to either of the chamber run's boxes. The model's boxes are empty,
   though (see Limits).
7. **Tolerances: run the recipes 10 % over their design flow.** Each recipe was moved one factor at a time by what a
   bought part or its set-up might be off by, in 2D on the medium mesh, and read against its own 2D base
   ([`tolerance.py`](tolerance.py), [`out/tolerance.csv`](out/tolerance.csv)):
   - **The flow** moves the sheet one for one. With 10 % less argon the sheet is 10 % slower; with 10 % more it is
     10 % faster, and the peak shear rises 15 % (T3) or 19 % (Ø40).
   - **The slot's floor 0.5 or 1 mm above the deck** slows the sheet 5–8 %, and so does a slot 0.5 mm taller at the
     same flow (6–7 %). A slot 0.5 mm shorter speeds it up 6–9 %.
   - **The exit 3 mm nearer or further, or tilted 3° down,** changes the sheet by 1–4 %. The nearer or tilted exit
     raises the peak shear by up to 15 % (T3) or 25 % (Ø40).
   - **No single change takes the peak past 0.118 Pa.** The worst, a slot 0.5 mm shorter on the Ø40, adds 29 %, which
     would take the 3D fine mesh's 0.083 Pa to about 0.106 Pa.
   - **But any change that slows the sheet takes most of the plate under 2.5 m/s.** Both recipes run at a mean of
     about 2.6 m/s, just over the line, so the share falls off a cliff below it: in 2D, a 0.5 mm floor or 10 % less
     argon takes the T3's share from 52 % to 0–1 %.

   So set the argon 10 % over the design point (110 L/min on the T3, 47 L/min on the Ø40), meter it with a
   mass-flow controller or a calibrated rotameter, and keep the slot's floor flush with the deck (a 0.5 mm step
   costs 5 % of the sheet). In 3D at those flows:
   - **The Ø40 recipe at 47.3 L/min** ([`GAS-D40-OPT-OSHCUT-47`](options.csv);
     [`OPT_D40_47`](out/studies/OPT_D40_47.json), four meshes) puts the whole plate at 2.5 m/s on every mesh. The
     mean is 2.84–2.89 m/s, and the slowest point is 2.66–2.72 m/s. It peaks at 0.088 / 0.091 / 0.093 / 0.095 Pa
     (GCI 4.7 %, or 11 % on Roy's basis; 0.099 Pa extrapolated), against 0.076 / 0.079 / 0.081 / 0.083 Pa at
     43 L/min, and catches all the fume.
   - **The T3 recipe at 110 L/min** ([`GAS-T3-OPT-PERF-LASER-110`](options.csv);
     [`OPT_T3_110`](out/studies/OPT_T3_110.json), the three lower meshes) puts the whole plate at 2.5 m/s on all
     three meshes, against 69 / 76 % on the coarse and medium meshes at 100 L/min. The mean is 2.79–2.82 m/s, and the
     slowest point is 2.53–2.59 m/s. It peaks at 0.089 / 0.091 / 0.094 Pa at the plate's front corner, 15 % over
     100 L/min on the matching meshes, so the fine mesh would read about 0.095 Pa (an estimate; not run). It catches
     all the fume, and 3.9–4.4 % of the AlSi10Mg spatter falls back on the bars.

   Even a 10 % shortfall from these settings leaves the sheet at about the design point.

![Wall shear on the bed for the current slot, the even slot and the sweep's best, fine meshes](out/fig_shear_T3.png)

*Wall shear on the bed on the fine meshes, with the flow running upward from the nozzle (bottom) to the collector
(top). White areas are the nozzle and collector bodies; the dashed line is the plate, the boxes are the three bars,
the black line is 0.118 Pa, and the orange ring marks the plate's peak. The sweep's best has no 0.118 Pa contour on
the plate. The dark band in front of its exit is the deck, which falls from 0.2 Pa 2 mm past the exit to 0.09 Pa at
the plate's edge; the exit line itself is the boundary condition's leading edge (see Methods).*

**All the options** ([`options.csv`](options.csv); fine mesh, or the finest of the three for the cases added later;
prices are expected costs with Provo tax, and the rows marked `estimate` in the CSV need a new drawing):

<!-- options-table -->
| option | plate | expected cost (USD) | expected lead (days) | argon (L/min) | peak shear, plate / bars (Pa) | plate at ≥ 2.5 m/s, 3 mm up (%) | fume caught (%) | AlSi10Mg spatter back on the build area (%) | supply (kPa) | safety |
|---|---|---|---|---|---|---|---|---|---|---|
| `GAS-T3-OPT-DMLS` | T3 | 207 | 16 | 100.0 | 0.083 / 0.076 | 82 | 100.0 | 4.5 | 2.0 | yes |
| `GAS-T3-OPT-PERF-LASER` | T3 | 307 | 7 | 100.0 | 0.083 / 0.076 | 82 | 100.0 | 4.5 | 1.7 | yes |
| `GAS-T3-OPT-DMLS-110` | T3 | 207 | 16 | 110.0 | 0.094 / 0.086 | 100 | 100.0 | 4.4 | 2.4 | yes |
| `GAS-T3-OPT-PERF-LASER-110` | T3 | 307 | 7 | 110.0 | 0.094 / 0.086 | 100 | 100.0 | 4.4 | 1.7 | yes |
| `GAS-T3-PERF128-LASER` | T3 | 295 | 7 | 91.7 | 0.105 / 0.105 | 79 | 99.8 | 5.9 | 1.7 | yes |
| `GAS-T3-EVEN-DMLS` | T3 | 207 | 16 | 86.0 | 0.122 / 0.105 | 79 | 99.6 | 5.9 | 1.5 | yes |
| `GAS-T3-PERF-LASER` | T3 | 284 | 7 | 86.0 | 0.122 / 0.105 | 79 | 99.6 | 5.9 | 1.7 | yes |
| `GAS-T3-SINTER-FACE` | T3 | 766 | 17 | 86.0 | 0.122 / 0.105 | 79 | 99.6 | 5.9 | 9.1 | yes |
| `GAS-T3-REF-JLCCNC` | T3 | 179 | 16 | 86.0 | 0.132 / 0.115 | 75 | 99.0 | 5.6 | 3.4 | yes |
| `GAS-T3-REF-DMLS` | T3 | 265 | 16 | 86.0 | 0.132 / 0.115 | 75 | 99.0 | 5.6 | 3.4 | yes |
| `GAS-T3-REF-XOMETRY` | T3 | 938 | 16 | 86.0 | 0.132 / 0.115 | 75 | 99.0 | 5.6 | 3.4 | yes |
| `GAS-T3-KNIFE-EXAIR` | T3 | 788 | 16 | 25.0 | 0.154 | 68 | 46.0 | 8.4 | 4.2 | yes |
| `GAS-T3-HOLES-TUBE` | T3 | 173 | 16 | 33.0 | 0.263 / 0.217 | 0 | 68.0 | 6.6 | 0.5 | yes |
| `GAS-T3-HOLES-LASER` | T3 | 263 | 6 | 33.0 | 0.263 / 0.217 | 0 | 68.0 | 6.6 | 0.5 | yes |
| `GAS-T3-FLAT-LOCLINE` | T3 | 224 | 16 | 40.0 | 0.547 / 0.431 | 38 | 65.3 | 5.8 | 0.8 | no |
| `GAS-BAR1-OPT-DMLS` | BAR1 | 207 | 16 | 100.0 | 0.081 / 0.071 | 100 | 100.0 | 1.1 | 2.0 | yes |
| `GAS-D40-OPT-OSHCUT` | D40 | 164 | 7 | 43.0 | 0.083 / 0.072 | 99 | 100.0 | 1.7 | 1.7 | yes |
| `GAS-D40-MK11-OSHCUT` | D40 | 110 | 5 | 27.0 | 0.088 / 0.067 | 0 | 97.9 | 2.7 | 1.5 | yes |
| `GAS-D40-MK11-XOMETRY` | D40 | 540 | 10 | 27.0 | 0.088 / 0.067 | 0 | 97.9 | 2.7 | 1.5 | yes |
| `GAS-D40-OPT-OSHCUT-47` | D40 | 164 | 7 | 47.3 | 0.095 / 0.083 | 100 | 100.0 | 1.0 | 1.7 | yes |
| `GAS-D40-MK11-OSHCUT-32` | D40 | 110 | 5 | 32.4 | 0.119 / 0.087 | 93 | 98.1 | 1.8 | 2.0 | yes |
| `GAS-D25-OPT-OSHCUT` | D25 | 164 | 7 | 43.0 | 0.067 / 0.064 | 100 | 100.0 | 0.4 | 1.7 | yes |
| `GAS-D25-MK11-OSHCUT` | D25 | 110 | 5 | 27.0 | 0.067 / 0.066 | 0 | 100.0 | 0.9 | 1.5 | yes |
| `GAS-D25-MK11-OSHCUT-32` | D25 | 110 | 5 | 32.4 | 0.087 / 0.086 | 100 | 100.0 | 0.7 | 2.0 | yes |
<!-- /options-table -->

## The bought and outsourced hardware

From [`vendor/vendor_reads.csv`](vendor/vendor_reads.csv) (live reads, 2026-12-12 07:04–07:23 UTC) unless a row says
otherwise:

- **Air knives.** EXAIR's 6 in. Super Air Knife lists at $322 (aluminum, 110006), $589 (303 stainless, 110006SS)
  and $869 (316, 110006SS-316; $829 at Global Industrial, ships in 3 business days). Aluminum with plastic shims is
  rated to 180 °F, stainless with stainless shims to 800 °F, so only the stainless ones can sit by the 200 °C plate.
  EXAIR's data start at 20 psig (187 L/min for 6 in.); at 25 L/min the 0.002 in. gap passes argon at about
  50 m/s.
- **Flat-fan nozzles.** Loc-Line's 1/4 in. flat nozzles are $8.15 for four and a modular manifold kit $17.17, but
  acetal is rated to 170 °F. The stainless flat-fan nozzles (Spraying Systems WindJet AA727-SS, Lechler
  600.130.1Y) publish flows but no prices; EXAIR's 316 flat nozzles are $133 (1 in.) and $173 (2 in.).
- **Perforated sheet and cloth.** McMaster's perforated 304 shows specs but no price to a non-browser read; TWP's
  100-mesh 304 cloth starts at $10. SendCutSend and OSH Cut both cut 0.4–0.8 mm holes in 0.030–0.060 in. 304 from
  an instant quote (a file is needed; none was uploaded).
- **Porous sintered metal.** Reichelt Chemietechnik's 125 × 125 × 3 mm 316L plates (13, 20 or 32 µm) are EUR 251
  net; Mott's rolled sheet is quote-only, but its data sheet gives the pressure-drop law used here.
- **Tube.** 3/8 in. × 0.035 in. 316 seamless, 6 ft, $29.85 (U.S. Plastic).
- **Welding trailing shields** (Arc-Zone: CK, Argweld) are $550–1,025 and blow down onto a weld, not across a
  plate; not modeled.

## The sweep and the surrogate

The sweep ([`sweep.py`](sweep.py), every point in [`out/sweep_T3.csv`](out/sweep_T3.csv)) varied an even slot over
the T3 bed in nine variables: the exit's height *h* (3–12 mm), its floor's height over the bed *z0* (0–6 mm), its
angle down to the bed (0–15°), its gap to the plate (5–30 mm), the argon flow (25–100 L/min per 120 mm of width), the
exit's turbulence (2–10 %), and the collector's opening (top 6–16 mm, bottom 0–3 mm, gap behind the plate 3–20 mm).
Each point is a 2D center-plane case on the medium mesh (6,000–12,000 cells, 30–80 s of solver time on one core). It scored
each point by

    min(slowest 3 mm speed over the plate, 2.7) / 2.5 − 5 × max(0, peak shear − 0.094) / 0.094 − 2 × (1 − fume caught) − 0.1 × flow / 100 L/min

so that a sheet at 2.5 m/s everywhere scores 1, the peak shear is held under 0.094 Pa (the shear at which the
optimizer run's shear score starts to fall), all the fume must be caught, and argon is cheap.

- **48 scrambled Sobol points** (seed 389). The best, `s007`, was a 4.1 mm exit almost on the bed, angled 13° down,
  30 mm before the plate, 88 L/min: 71 % of the plate at 2.5 m/s, 0.091 Pa, all fume caught.
- **16 SAASBO points** (four rounds of four, BoTorch's fully Bayesian SAAS GP with NUTS and qLogNEI). None beat
  `s007`: with 48 points in nine variables, the acquisition went to the box's corners (a thin, slow sheet at 25 L/min
  scores well on shear and fume), and the best, `b006`, scored 0.67.
- **12 targeted points** built from what the surrogates' lengthscales said mattered (the exit's height and the flow
  for the sheet; those two, the exit's height over the bed and the gap for the shear; the collector's opening for
  the fume). The best, **`t001`: a 5.3 mm exit with its floor on the bed, no angle, 15 mm before the plate,
  100 L/min: 82 % of the plate at 2.5 m/s, 0.071 Pa, all fume caught.** It is the only point of the 76 with a
  sheet over 80 %, a peak under 0.094 Pa and over 95 % of the fume. Its neighbors show the trade: the same slot
  7 mm before the plate gives 96 % and 0.115 Pa (`t002`), 25 mm before gives 57 % and 0.057 Pa (`t000`). Lifted 1–2 mm off the bed, 7 mm before the
  plate, a 4–5 mm slot at 74–95 L/min puts at most 34 % of the plate at 2.5 m/s in 2D (`t006`–`t009`): the share
  is a steep function of the flow when the mean speed is near 2.5 m/s.

![Peak plate shear against the share of the plate at 2.5 m/s or more, for the 76 sweep points](out/fig_sweep_T3.png)

*The 76 2D sweep points: peak shear on the plate against the share of the plate with a 3 mm speed of 2.5 m/s or
more. Lines: 0.094 Pa (the optimizer's full shear score) and 0.118 Pa (the top of the 63 µm pick-up band).*

**The surrogate.** One SAAS GP per metric (the objective, the share at 2.5 m/s, the mean 3 mm speed, the peak and
99th-percentile shear on log scales, the fume caught, the exit's total pressure on a log scale) fitted on all 76
points and saved in [`out/surrogate/T3/`](out/surrogate/T3/): `<metric>.pt` holds the GP's state with its MCMC
samples and the training data, `train.csv` the data, `summary.json` each GP's median lengthscales and fit. Load
one with [`surrogate.py`](surrogate.py):

    python surrogate.py T3 tau_max_Pa h=5.3 z0=0 theta=0 gap=15 lpm=100 tu=0.02 col_z1=10.6 col_gap=11 col_z0=0.6
    # -> 0.0718 +/- 0.0032 Pa (t001's own run: 0.0705)

- The fits at the training points are tight for the mean speed, the shear, the fume and the pressure (root-mean-square
  error 0.02 m/s, 1.5 % in log shear, 0.1 point of fume), but **the share at 2.5 m/s is rough** (0.11 against a spread of
  0.28): it is a step-like function of the slowest speed over the plate, so read it from the mean and the slowest
  speed instead.
- In 2D the plate is a line of about 100 cells, so the 99th-percentile shear equals the peak and its GP repeats the
  peak's.
- These are fits to 2D center-plane cases. The 3D cases read the peak shear 12–15 % higher than 2D at the sweep's
  best (the slot's ends), so use the GPs to rank designs and run the pick in 3D, as `cases.py` does.

## What was run

- **One parametric OpenFOAM v2406 case for every nozzle family** ([`gcfd.py`](gcfd.py)). A structured blockMesh of
  the argon over the powder plane, half the chamber with a symmetry plane on the bed's center line. The nozzle and
  collector bodies are cut out of the mesh. The nozzle's exit is a set of inlet patches (a slot, possibly with the
  repo's measured exit profile; a row of round or flat-fan jets; an air knife as a 0.6 mm slot with the knife's
  momentum). The collector's opening draws the same flow evenly. The solver set-up is the repo's
  ([`make_case.py`](../../fast-track/analysis/cfd/make_case.py)): steady `simpleFoam`, k-ω SST, argon at 1.65 kg/m³ and 22.6 µPa s, the first cell
  at y+ < 1 on the bed, except under the air knife's 50 m/s jet (y+ 1.7–2.7), under the flat fans' jets on their two
  coarser meshes (1.3–2.0; 1.05 on the medium), and at the recipes' flush exits on their two coarsest meshes (1.3–1.6). Chamber: FT-1's Saginaw box (398 × 296 mm inside, 148 mm over the powder plane).
- **The same metrics as the repo's gas runs** ([`gpost.py`](gpost.py)): the horizontal speed 1, 3 and 5 mm over
  the plate on a 0.5 mm grid and its share at 2.5 m/s or more; the wall shear on the bed against the 0.053–0.118 Pa
  pick-up band of 63 µm AlSi10Mg (the thresholds in [`ft1t3.json`](../../fast-track/analysis/out/cfd/ft1t3.json)), on the plate, on the
  bars and on the deck between the exit and the plate (from 2 mm past the exit: an exit flush with the deck starts
  the deck's boundary layer at the exit line in the model, where its shear grows without bound as the mesh is
  refined, whereas a real nozzle's floor has grown one already); massless fume tracers from 0.5–3 mm over the
  build area, caught by the collector or not; spatter (the launch set and drag physics of
  [`gas_spatter.py`](../../fast-track/analysis/configurations/gas_spatter.py): 10–150 µm AlSi10Mg and 316L droplets at 1–10 m/s, seed 20261211, 18,000
  launches), counted when it lands back on the build area.
- **Three meshes for every reported case** ([`study.py`](study.py), [`cases.py`](cases.py)): mesh factors 1.4,
  1.0 and 0.71 (coarse, medium, fine; the fine has about 2.4 times the medium's cells). The flat fans and the cases
  added late in the run (the single bar, the Ø40 variants, the widened slot and the chamber checks) use 1.96, 1.4
  and 1.0 (xcoarse, coarse, medium) to fit the six hours; four of them then added the fine mesh (`cases.EXTRA`).
  Each finer mesh starts from the coarser one's solution,
  and every field is averaged over its last 150–500 iterations. The Ø25 is the Ø40's flow read over the smaller plate
  ([`study.repost_plate`](study.py)). The grid convergence index
  (Celik et al. 2008, [`gci.py`](gci.py)) is given where the three values converge monotonically, with the last
  change smaller than the one before and an observed order of 0.5–6. Oberkampf & Roy's more conservative GCI
  (safety factor 3) is given next to it. Otherwise the three values are shown as a band. The 2D knife uses
  h = N^(-1/2).
- **A design sweep of the even slot** ([`sweep.py`](sweep.py)): 48 scrambled-Sobol points, then SAASBO rounds
  (BoTorch's `SaasFullyBayesianSingleTaskGP`, NUTS, `qLogNoisyExpectedImprovement`), over the exit's height, its
  height over the bed, its angle, its gap to the plate, the argon flow, the exit's turbulence and the collector's
  opening. Each point is a 2D center-plane case on the medium mesh. The surrogates (one SAAS GP per metric) are
  saved in [`out/surrogate/`](out/surrogate/) with a loader, [`surrogate.py`](surrogate.py).
- **A tolerance check of the two recipes** ([`tolerance.py`](tolerance.py)): each moved one factor at a time (the
  flow ±10 %, the slot's floor 0.5 and 1 mm above the deck, the gap ±3 mm, the slot's height ±0.5 mm at the same
  flow, a 3° downward tilt), as 2D center-plane cases on the medium mesh read against their own 2D base. For the Ø40
  the 2D plate is the disc's center line, each face weighted by the disc's chord there.
- **Prices and lead times** from live reads on 2026-12-12 ([`vendor/vendor_reads.csv`](vendor/vendor_reads.csv),
  83 rows, 66 read live, notes in [`vendor/NOTES.md`](vendor/NOTES.md)), the sibling run's quotes
  (`claude/pareto-outsourced-parts-20261212`) and the repo's printed-part quotes (`printed/quotes/summary.csv`).
  No logins, carts or contact with vendors.

## Mesh convergence

Every reported case ran on three meshes, each finer mesh starting from the coarser one's solution. The cases added
late in the run used the three lower meshes. Four of them then also ran the fine mesh, and their GCI uses the three
finest: the Ø40 flat parts at 32.4 L/min (the rim's peak was still rising), the 128 mm slot (its extra-coarse mesh did
not converge), and the sweep's recipe on the Ø40 at 43 and 47.3 L/min (the optimizer's Ø40 machine). Per study ([`out/report.md`](out/report.md) has every metric, the
residuals and y+):

<!-- mesh-table -->
| study | meshes | cells (thousands) | peak shear on the plate (Pa) | | plate at ≥ 2.5 m/s (%) | | fume caught (%) | |
|---|---|---|---|---|---|---|---|---|
| [`FLAT_T3`](out/studies/FLAT_T3.json) | xcoarse / coarse / medium | 48 / 91 / 213 | 0.628 / 0.584 / 0.547 | GCI 12.3 %; 12 % Roy | 34 / 37 / 38 | GCI 1.0 %; 10 % Roy | 66.4 / 58.3 / 65.3 | oscillates |
| [`HOLES_T3`](out/studies/HOLES_T3.json) | coarse / medium / fine | 21 / 50 / 140 | 0.247 / 0.253 / 0.263 | not converging | 0 / 0 / 0 | flat | 71.0 / 71.0 / 68.0 | monotone, no order |
| [`KNIFE_T3`](out/studies/KNIFE_T3.json) | coarse / medium / fine | 7 / 13 / 24 | 0.139 / 0.141 / 0.154 | not converging | 64 / 65 / 68 | not converging | 64.0 / 44.0 / 46.0 | oscillates |
| [`OPT_BAR1`](out/studies/OPT_BAR1.json) | xcoarse / coarse / medium | 95 / 190 / 444 | 0.076 / 0.078 / 0.081 | GCI 11.9 %; 29 % Roy | 100 / 100 / 100 | flat | 100.0 / 100.0 / 100.0 | flat |
| [`OPT_D25`](out/studies/OPT_D25.json) | xcoarse / coarse / medium / fine | 84 / 169 / 388 / 950 | 0.063 / 0.064 / 0.066 / 0.067 | GCI 2.1 %; 5.8 % Roy | 100 / 100 / 100 / 100 | flat | 100.0 / 100.0 / 100.0 / 100.0 | flat |
| [`OPT_D40`](out/studies/OPT_D40.json) | xcoarse / coarse / medium / fine | 84 / 169 / 388 / 950 | 0.076 / 0.079 / 0.081 / 0.083 | GCI 6.0 %; 14 % Roy | 87 / 92 / 97 / 99 | GCI 0.4 %; 5.0 % Roy | 100.0 / 100.0 / 100.0 / 100.0 | flat |
| [`OPT_D40_47`](out/studies/OPT_D40_47.json) | xcoarse / coarse / medium / fine | 84 / 169 / 388 / 950 | 0.088 / 0.091 / 0.093 / 0.095 | GCI 4.7 %; 11 % Roy | 100 / 100 / 100 / 100 | flat | 100.0 / 100.0 / 100.0 / 100.0 | flat |
| [`OPT_T3`](out/studies/OPT_T3.json) | coarse / medium / fine | 249 / 600 / 1445 | 0.079 / 0.082 / 0.083 | GCI 0.9 %; 4.1 % Roy | 69 / 76 / 82 | not converging | 100.0 / 100.0 / 100.0 | flat |
| [`OPT_T3_110`](out/studies/OPT_T3_110.json) | xcoarse / coarse / medium | 123 / 249 / 600 | 0.089 / 0.091 / 0.094 | not converging | 100 / 100 / 100 | flat | 100.0 / 100.0 / 100.0 | flat |
| [`OPT_T3_CH05`](out/studies/OPT_T3_CH05.json) | xcoarse / coarse / medium | 140 / 286 / 699 | 0.076 / 0.079 / 0.081 | GCI 6.8 %; 16 % Roy | 64 / 68 / 76 | not converging | 100.0 / 100.0 / 100.0 | flat |
| [`REF_T3`](out/studies/REF_T3.json) | coarse / medium / fine | 202 / 485 / 1179 | 0.140 / 0.128 / 0.132 | oscillates | 67 / 71 / 75 | not converging | 98.1 / 98.4 / 99.0 | not converging |
| [`U120_T3`](out/studies/U120_T3.json) | coarse / medium / fine | 198 / 453 / 1131 | 0.110 / 0.118 / 0.122 | GCI 2.9 %; 11 % Roy | 73 / 75 / 79 | not converging | 98.2 / 99.3 / 99.6 | GCI 0.2 %; 1.3 % Roy |
| [`U128_T3`](out/studies/U128_T3.json) | xcoarse / coarse / medium / fine | 104 / 206 / 466 / 1167 | 0.236 / 0.104 / 0.106 / 0.105 | oscillates | 58 / 72 / 75 / 79 | not converging | 95.6 / 99.0 / 99.5 / 99.8 | GCI 0.4 %; 0.4 % Roy |
| [`U45_D25`](out/studies/U45_D25.json) | coarse / medium / fine | 128 / 299 / 716 | 0.066 / 0.068 / 0.067 | oscillates | 0 / 0 / 0 | flat | 97.9 / 100.0 / 100.0 | monotone, no order |
| [`U45_D25_32`](out/studies/U45_D25_32.json) | xcoarse / coarse / medium / fine | 70 / 128 / 299 / 716 | 0.085 / 0.086 / 0.088 / 0.088 | oscillates | 100 / 100 / 100 / 100 | flat | 100.0 / 100.0 / 100.0 / 100.0 | flat |
| [`U45_D40`](out/studies/U45_D40.json) | coarse / medium / fine | 128 / 299 / 716 | 0.079 / 0.082 / 0.088 | not converging | 0 / 0 / 0 | flat | 95.9 / 97.6 / 97.9 | monotone, no order |
| [`U45_D40_32`](out/studies/U45_D40_32.json) | xcoarse / coarse / medium / fine | 70 / 128 / 299 / 716 | 0.099 / 0.101 / 0.113 / 0.119 | GCI 5.9 %; 19 % Roy | 90 / 91 / 92 / 93 | not converging | 97.2 / 97.5 / 97.9 / 98.1 | GCI 0.1 %; 0.6 % Roy |
| [`U45_D40_CH07`](out/studies/U45_D40_CH07.json) | xcoarse / coarse / medium | 66 / 122 / 277 | 0.073 / 0.074 / 0.082 | not converging | 0 / 0 / 0 | flat | 96.7 / 97.6 / 97.9 | GCI 0.1 %; 1.3 % Roy |
<!-- /mesh-table -->

![Peak plate shear against the number of cells for the main 3D studies, T3 and Ø40](out/fig_mesh.png)

*Peak wall shear on the plate on each mesh of the main 3D studies: the T3 on the left, the Ø40 on the right.*
- *On the T3, the even 120 mm slot's peak converges (GCI 2.9 %), and so does the sweep's best's (0.9 %).*
- *The current slot's peak oscillates between 0.128 and 0.140 Pa, on a few cells at the plate's side margins.*
- *Widening the even slot to 128 mm takes its peak off the margin, to the bars' 0.104–0.106 Pa. Its extra-coarse
  mesh, which did not converge, is left out.*
- *On the Ø40, FT-1's flat parts reach 0.088 Pa at the rim at 27 L/min, and 0.119 Pa at 32.4 L/min: the lift
  threshold. The sweep's recipe stays at about 0.08 Pa.*

## Limits

- **A reduced geometry.** The bed is a flat wall at the powder plane; the nozzle and collector are boxes with the
  exit and the opening cut in; the chamber is an empty box (FT-1's Saginaw box unless a case says otherwise). The
  scan head's tube, the window, the recoater and the hopper are left out. Against the repo's full-CAD run of the
  current nozzle with fix 2 ([`ft1t3.md`](../../fast-track/analysis/out/cfd/ft1t3.md)), the reduced model with that
  nozzle's measured exit profile (`REF_T3`) reads:
  - the sheet 8–9 % slower: 2.60–2.65 against 2.85–2.88 m/s 3 mm up, so 67–75 % of the plate is at 2.5 m/s against 80–90 %;
  - the fume caught 6–14 points higher: 98–99 % against 84–93 %, since the empty box has nothing to break up the return flow;
  - the spatter back on the bars within a point: 4.9–5.6 % against 5.7–5.9 % for AlSi10Mg;
  - the plate's peak shear a little lower: 0.128–0.140 against 0.145–0.155 Pa.

  Compare the designs with each other in this model, not with the repo's full-CAD numbers.
- **The nozzle's inside is not modeled.** Each family's exit is a boundary condition: an even slot (what a
  perforated, mesh or porous face, or a printed straightener, is there to make), the repo's measured fix-2 profile
  for the current nozzle, square holes of the drilled holes' area, flat-fan orifices of an assumed 6 × 1.5 mm, or a
  knife's momentum through a 0.6 mm slot. Whether a given straightener really gives an even exit is a bench check
  (as `ft1t3.md` asks of the screen pack).
- **Hole rows and flat fans are one pitch of an endless row** (symmetry planes each side of a jet), so their
  numbers leave out the row's ends; the knife is the 2D center plane. Both are cheaper models than the 3D slot
  cases; the slot cases show what the ends add (the peak shear at the plate's side margin).
- **The sweep is 2D.** On the even 120 × 4 slot, the 2D twin ([`out/cases/U120_T3_2d.json`](out/cases/U120_T3_2d.json))
  reads:
  - the mean sheet 2–3 % under 3D (2.58 against 2.62–2.65 m/s);
  - the peak shear within 3 % of the 3D peak over the bars (0.108 against 0.104–0.106 Pa);
  - a share at 2.5 m/s of 63 % against 73–79 %.

  The 2D model also cannot see the slot's end vortex, which sets the 3D peak on the plate's side margin. Use the
  sweep to rank designs, then run the pick in 3D.
- **The share at 2.5 m/s doesn't converge on the T3.** There it rises 3–7 points with each finer mesh (the
  current slot 67 / 71 / 75 %, the even slot 73 / 75 / 79 %, the sweep's best 69 / 76 / 82 %), while the mean speed
  moves by about 1 % a level. With the mean near 2.5 m/s, a small change in speed moves a large share of the plate
  across the line. It settles only as it nears 100 % (the Ø40 recipe's 92 / 97 / 99 %; the single bar and the Ø25 at
  100 %). Read the share with the mean and slowest speeds, and compare designs on the same mesh.
- **An even exit caps the sheet at the exit's speed.** FT-1's Ø40 slot (45 × 4.06 mm) at 27 L/min runs at 2.46 m/s,
  so in this model none of its sheet reaches 2.5 m/s (2.18–2.25 m/s mean at 3 mm). The repo's full-CAD run of that
  nozzle, whose exit is faster in the middle, gives 2.63 m/s over the Ø30 build area
  ([`gas/README.md`](../../fast-track/analysis/out/configurations/gas/README.md)). The Ø40 variants run faster
  exits instead.
- **The deck in front of a flush exit.** With the exit's floor on the deck, the model starts the deck's boundary
  layer at the exit line. The shear there grows with the mesh (0.65 / 0.78 / 0.95 Pa on the sweep's best's three
  meshes), so the strip is read from 2 mm past the exit. A real nozzle's floor grows that boundary layer inside the
  nozzle. Either way, the deck's first 5–10 mm past the exit sees 0.12–0.26 Pa in the model, and loose powder or the
  dose shouldn't lie there.
- **Steady RANS (k-ω SST)** with fields averaged over the last iterations: unsteady shedding at the slot's ends or
  behind the collector's lip is averaged out, so a peak shear may flicker above its mean.
- **Prices:** live list prices and instant quotes, not checkout totals, with Provo's 7.45 % tax added. Parts that
  need a new drawing (a redrawn DMLS nozzle, a laser-cut stack for the T3) are priced from the nearest quoted part
  and marked `estimate` in their row. EUR prices use 1.10 USD/EUR.
- **Pressure drops** of screens, perforated plates and porous media are correlations (Armour & Cannon, Idelchik,
  Mott's data-sheet law), not measurements.

## Files

| File | What it is |
|---|---|
| [`options.csv`](options.csv) | the gas rows in the shared format (`python options.py` rebuilds it from the studies) |
| [`out/report.md`](out/report.md) | every table here, generated (`python report.py`) |
| [`out/studies/`](out/studies/) | one JSON per mesh study (three or four meshes): each mesh's metrics, residuals, y+, and the GCI on the finest three |
| [`out/cases/`](out/cases/) | one JSON per OpenFOAM case (sweep points `sw_*`, screens `kn2d_*`, `jc_*`, `fc_*`, study meshes `<study>_<mesh>`) with its full spec |
| [`out/sweep_T3.csv`](out/sweep_T3.csv) | every sweep point with its design and metrics, best first |
| [`out/surrogate/T3/`](out/surrogate/T3/) | the saved SAAS GPs (`<metric>.pt`), their training data (`train.csv`) and lengthscales (`summary.json`) |
| [`out/fig_sweep_T3.png`](out/fig_sweep_T3.png), [`out/fig_mesh.png`](out/fig_mesh.png), [`out/fig_shear_T3.png`](out/fig_shear_T3.png) | the figures (`python figures.py`; the shear maps need the cases: `python figures.py maps <dir>`) |
| [`vendor/`](vendor/) | the live vendor reads and their notes |
| [`gcfd.py`](gcfd.py), [`grun.sh`](grun.sh), [`gpost.py`](gpost.py) | case writer, runner (Docker `opencfd/openfoam-run:2406`), post-processing |
| [`families.py`](families.py) | the nozzle families, the plates and the pressure-drop models |
| [`cases.py`](cases.py), [`study.py`](study.py), [`gci.py`](gci.py) | the reported cases and their mesh studies |
| [`sweep.py`](sweep.py), [`surrogate.py`](surrogate.py) | Sobol + SAASBO sweep and the surrogate loader |
| [`tolerance.py`](tolerance.py), [`out/tolerance.csv`](out/tolerance.csv) | the recipes moved one factor at a time (2D) |
| [`batch.py`](batch.py), [`figures.py`](figures.py), [`report.py`](report.py), [`options.py`](options.py) | helpers |

To re-run a study: `python cases.py run OPT_T3` (Docker, 2 cores; its three meshes took 80 minutes on this 4-core runner while other cases ran beside it). `python cases.py list` gives every case and its meshes.
