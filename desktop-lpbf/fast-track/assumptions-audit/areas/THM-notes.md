# THM: thermal, cooling and power (extraction notes, issue 560)

31 rows in `THM.csv`. Checker: 0 errors, 4 warnings (THM-11 has its value in the sources in W, not kW pairs; THM-16's two warnings are the inconsistent values themselves).

## Inconsistencies

- **Circuit B's draw, four values** (THM-16). Current: `control/power-budget.csv:14` and `control/README.md:434`, 558 W typical, 15.2 A max. Left over: `day0/README.md:149` and `control/diagrams/draw.py:171` (the power single-line), ~440 W typical, 14.4 A (max ~1.1 kW). PR 500's `install/power.md` models 14.0 A warm-up and 10.8 A held.
- **Circuit C's rule** (THM-14). `control/README.md:435` and `power-budget.csv:10` label C "only if Facilities refuses the building-water loop"; `budget-35k/README.md:217` and PR 500 make the chiller the `now` purchase, so C is needed now. The CSV applies 16 A continuous to B but not to C: 17.4 A against 16 A.
- **Heater supply input in B** (THM-19). `power-budget.csv:5` counts 7.6 A (the supply's rated input) as the max, against 455 W / 3.8 A actual at 400 W out, and a 165 W typical from the first, bare-joint FE run; `thermal_t3.md:33` as-drawn is 86-109 W. Conservative, not wrong.
- **Argon flow in the thermal FE** (THM-22). FE: 86 L/min (`thermal_t3.md`, `README.md:129`); the README's gas recipe elsewhere, 110 L/min (`README.md:325`, PR 397).
- **Laser water window** (THM-6). `cooling/cooling.py:100` uses 21-25 C from the YLR-500-WC sheet; IPG's YLR-SM brochure gives 20-30 C for the family. Not contradictory (22 C is inside both), but the model's "tightest window" is for a sister model.
- **Stale sizes of the chiller** from PR 509's list still open: `analysis/configurations/power_table.py:52` and `pareto/controls/power_budget.py:135` still size a CW-5200 (6.7 A); `analysis/out/configurations/` not regenerated. Also the L10p1 (CWFL-500DN) at 25.1 A on a 20 A circuit (`cooling/cooling.py:617` and `power-budget.csv`'s note).
- **FE vs thermal.md on the first, bare-joint figures:** `thermal_t3.md:70` (blanks 0.78 K) and the CSV's 165 W are first-run values; as-drawn numbers are 108.5 W and a 6.2 K block spread. The README quotes both.
- The loop's 24 V parts missing from B's 24 V row (THM-21) are still open.

## Open PRs

- **PR 500** (install, power and safety, `claude/ft1-install-power-gaps-20261217`): F1 15 A -> 20 A (FAZ-C20), zone wires 12 AWG, a K1/K2 pole per zone; circuit B 14.0 A warm-up / 10.8 A held (against 15.2 A max), and Q1 20 A -> 15 A (FAZ-C15-2) for a 15 A plug at the 12 A continuous limit; chiller circuit C at 17.4 A kept at 20 A; bypass at the CW-6000DN's pump (2.5 bar; 3.9 bar without); FS-150 flow switch may open at 2.6-4.35 L/min against IPG's 3.5; head tube 2 m (4.5 L/min). Current values for power are the 15.2 A CSV until the PR merges; its model is lower.
- **PR 528** (custom-ded/day0): FT-1's laser on 1PA-3,5 if live (20 A assumed) else new two-pole; chiller new 120 V 20 A (notes 17.4 A over 80 %); circuit B 15.2 A. No FT-1 number changes.
- **PR 510** (ftctl): dew-point check at arming (SHT45, `dew_margin_K` 2.0 K, `dew_stop_K` 0.0); with the chiller, no room sensor and the set point is used; K6 trip relay, K7 pump contactor. No physical-number change.

## Sources re-read

- IPG YLR-Series User Guide (docshare copy, 102 pp.): water-cooled lasers must not run below the ambient dew point (Fig. 2, p. 7; 20 C/70 % = 14.4 C, 25 C/70 % = 19.1 C, matches our Magnus); laser on "dedicated AC mains with a circuit breaker that does not exceed 20 Amps", disconnect in reach. No water temperature, flow, or chemistry (those live in the per-model spec). Matches use.
- IPG YLR-500-WC-Y14 spec G22-15681 rev. 05 (Tsinghua copy): water "Tap or DI", 21/22/25 C, 1.5-3.5 bar, 3.5 l/min, chiller capacity 1.2 kW, max 1,500/1,700 W. A different model (500 W), used for the 400-SM-EOS.
- IPG YLR-SM brochure (laser-concierge copy): cooling water 20-30 C for the whole family; 6RU YLR-500-SM, 190-250 V, 2,000 W typical, water only. No 400 W SM column; our unit's real chassis rating is unread.
- SCANLAB hurrySCAN datasheet (Laser 2000 copy): 5 l/min at dp < 0.1 bar, p < 4 bar ("typical"); operating temperature 25 C +- 10 C; no water temperature; supply max 6 A. Matches.
- TEYU CW-6000DN page: 3.14 kW, 7.5-17.4 A, 1.69 kW max, 5-35 C, 12 L tank; pump options unspecified. Matches except the pump pressure assumption.
- NEC 210.19(A)(1), 210.20(A): secondary summaries only (code text is paywalled): 125 % of continuous load = 80 % of the rating, continuous = 3 h or more. Applied correctly to B; not to C.

## Blocked

- NEC text (paywalled): check 210.20(A), 210.21(B)(2), and article 440 (motor-compressor, 125 % of RLA) with the electrician.
- The CW-6000DN nameplate (full-load amps, pump): only on delivery.
- Zaber X-LSM150B 0-50 C rating (not re-read), Mean Well HRP-600-24 and LRS-350-24 data sheets (not re-read here; PR 500 read HRP-600-24). The Pi rig could fetch both.
- SPI manuals, BYU's chilled-water temperature (pf.byu.edu 403), and the IPG 400-SM-EOS's own spec sheet: not reachable.

## Most consequential

1. **Chiller circuit C at 17.4 A on a 20 A circuit** (THM-14). Decides the circuit Facilities pulls. Flip: any nameplate full-load amps above 16 A (or compressor RLA x 1.25 above 20 A): a 30 A circuit.
2. **Circuit B at 15.2 A of 16 A** (THM-16, THM-17). Decides one 20 A circuit for the rest of FT-1. Flip: 0.8 A more continuous load; PR 500's lower model (14.0 / 10.8 A) gives more room.
3. **Laser water window, flow and pressure, borrowed from a sister model** (THM-6, 7, 11). Decides chiller set point, bypass pressure (3.5 bar max against a pump that reaches 3.9 bar) and chiller capacity. Flip: a 400-SM-EOS sheet with a different window, or heat above 3.1 kW.
4. **CB 154 room dew point** (THM-4, 5). 22 C set point; flip at a 20 C dew point (26 C / 70 % RH is 20.1) or 22 C (no margin); ftctl refuses to arm within 2 K.
5. **Building chilled-water supply and spare capacity** (THM-1, 3), unanswered. Gate the later loop; flip: supply above 10.5 C (4 L/min).
6. **Stage temperature in the box** (THM-25). 39 C with the fan; limit 50 C; flip: room above about 36 C or fan failure.

## Cheap measurements

- Day 0: a 20 USD temperature and humidity logger in CB 154 for a day: room dew point (THM-4, THM-5, THM-30).
- On the chiller's arrival: read the nameplate's full-load amps and pump type; clamp-meter on circuit C running with the laser load (THM-13, 14).
- Day 0 or 1: read the laser's own label and any water specs on its rear panel (flow, pressure, temperature) and ask IPG for the 400-SM-EOS spec by serial (THM-6, 7, 8, 11).
- Day 1: a clamp meter on circuits A and B during a power-up: inrush and the real running current (THM-15, 16, 19).
- Day 1: a flow meter or bucket-and-stopwatch on the head's branch, and a gauge at the laser inlet (THM-7, 9).
- The first warm-up: a thermocouple on the box air and the stage (THM-25), and the logged warm-up time (THM-23).

## Design facts

- Laser L1: IPG YLR-400-SM-EOS, 6U, label 1/N/PE 200-240 VAC 10 A, made 2015; water in and out on the back, 3.5 bar on the label. Circuit A: 208/240 V two-pole 15 A with a lockable disconnect; IPG: breaker not above 20 A.
- Scan head L3: SCANLAB hurrySCAN 25 (5 L/min, dp < 0.1 bar, p < 4 bar); beam dump L9: EKSMA 990-0820 (= Standa 10BDWC01-2).
- Chiller (the `now` plan): TEYU CW-6000DN, 110 V 60 Hz, 3.14 kW, 7.5-17.4 A; circuit C a dedicated 120 V 20 A.
- Building loop (L10w, later): Duda B3-12A 40 plates (HX1240, 0.48 m2); Procon 115B190F31XX pump on a Procon 803 motor (115 V, 5.0 A, circuit F), external bypass 10820; Belimo B209 Cv 0.8 with CQB24-SR-R actuator; 5 gal tank (18.9 L); set point 22 C, low trip 20.5 C, high trip 25.5 C; 3/4 in. PEX, 13 mm foam, about 9 m each way; design duty 2.5 kW, 11 L/min loop flow.
- Heat loads (W, typical / high): laser 1,000 / 1,600; head 60 / 190; dump 400 / 500 (occasional); peak 2,290.
- Bed: T3, 112 x 51 substrate in a 132 x 91 x 40 mm (136 long as drawn) well block; 4 + 4 Ø6 x 20 mm 50 W cartridges at 24 V (2.08 A each; 16.7 A all on); set point 200 C; HRP-600-24 supply (27 A rated; the LRS-350-24 is 14.6 A); F1 15 A as drawn (PR 500: 20 A); K1/K2 18 A DC-1 per pole; MK-27 argon nozzle at 86 L/min on 2 mm PEEK base plates; box fan on; room 25 C.
- Circuit B (20 A, 16 A continuous): PC 3.3 A, head supplies 1.7 A, heater supply 7.6 A, 24 V control 1.4 A, Zaber 0.7 A, Pi 0.3 A, instruments 0.2 A = 15.2 A. Circuit F: pump 5.0 A; circuit D: door sign 0.13 A.
