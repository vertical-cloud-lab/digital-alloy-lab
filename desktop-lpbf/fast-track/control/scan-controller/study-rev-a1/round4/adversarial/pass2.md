# Adversarial pass 2 (14:03 to 14:50 UTC, Dec 25)

Two fresh helpers that had not built round 4 were asked to prove it wrong, at the same time and on separate ground:
**A**, the physical board and the order files; **B**, the circuit and its simulations. Both reviewed the board of
13:28 UTC (sha256 `dee7a5f9…`, commit `59c1d57d`, unchanged at `0cda1a42`) and its order files. Neither split
itself into more helpers. Ratings follow `../../ROUNDS.md`. Their findings are numbered A1 to A7 and B1 to B4 here
(each helper called its own F1, F2, …). Everything is simulated, calculated, read from a data sheet or measured on
the board files, as each line says; nothing was measured on a board.

A first attempt at this pass started at 13:38 and was cut off, before either of its helpers reported, when the
first run's allowance ran out. These two helpers started again from nothing. They were pointed at that attempt's
scratch scripts and the data sheets it had downloaded (Lite-On 6N137-L series, Nexperia BSS138P, RP2350, TI
74LVC1G123), which held no conclusions.

**Result: no must-fix. One should-fix (B1), the same on rev A and round 2, and ten items rated later.** Neither
helper's harness let it write its report file, so each returned its report as text; both are copied below as
they came, with A's finding numbers changed. Their scripts are in `pass2/a/` and `pass2/b/`; their paths point at
the helpers' scratch copies in `/tmp`.

## What was done about each finding

| Finding | Rated | What was done |
|---|---|---|
| B1. "0 of 6,210 runs with a gate" holds only if a dark optocoupler stays off at any supply; Lite-On specifies 2.7 to 3.6 V and 4.5 to 5.5 V only | should-fix | **Its own smallest fix, done; no board change.** The assumption and B's table are now next to the number in `../circuit-checks/README.md` and in `../../ROUNDS.md`, and the bench check is a hard gate before a laser is connected to any round 4 board (`../../ROUNDS.md`, "Before a laser is connected to a round 4 board"), with a stall inside 3.6 to 4.5 V added. A board change would need a new part on a gate net (a +5V_L voltage detector with an open-drain output on `ARM_L`, the gate review's idea, which would also close its armed-state point). No review has seen that part, so it is left for the gate review and a later round. Rev A's Everlight part was specified at 4.5 to 5.5 V only, so this was open on rev A and round 2 as well |
| A1. The seven unfitted parts' pads (C12, C13, C51, C79, D24, U2, U37) had paste openings; at C79 a smeared print could join `GATE_OUT` to `GND_L` | later | **Fixed.** `layout/build_round4.py` takes F.Paste off every pad of a part marked not fitted. The rebuilt board equals the last one item for item apart from those 23 pads' paste (`pass1/diff_board.py`). The Gerbers, drawn at 800 dpi, are pixel for pixel the same on every layer except F.Paste, which loses 38,110 pixels and gains none; the drill files are the same apart from their dates. The BOM and the placement file are byte for byte the same |
| A2. The order gate passed a BOM line edited by hand to another part of the same package (U50 as an AND gate, R8, R9 and R36 at 100 k, Q2 as a 2N7002) | later | **Fixed.** `assembly_checks.py`'s `bom_lcsc` now fails any BOM line whose LCSC number differs from the footprint's LCSC field on the board. A's three mutations now fail the gate, and the real files still pass (rerun with A's `pass2/a/mut.py`) |
| A4. The order form said nothing about edge rails; J1 stands 0.63 mm past the bottom edge | later | **Done.** `order_form.py` adds a row: rails "Added by JLCPCB", and if JLCPCB asks, on the two 100 mm sides |
| A3. 0.94 mm between domains at PS1's and PS2's own pins, 3.00 mm at U32 | later | Left. By design and unchanged since rev A; `checks/TABLE.md` lists them as the barrier's three exceptions |
| A5. 29 texts are 0.7 to 0.8 mm high | later | Left: each is where 1.0 mm did not fit, as item 4 allows |
| A6, A7. A 0.127 mm gap inside one GND pour on In2, two copper-sliver warnings, a 0.10 mm stub on `+3V3` | later | Left: inherited from the start board and on a supply net |
| B2. An open pin 8 on U20 or U21 is rated fail-safe by an estimate written for the LVC gates; VE (pin 7) on the same rail probably feeds the part | later | Left in the fault list, re-rated here by hand: both rows are indeterminate, and for U20 the worst case is a gate that follows ARM alone. See `../../ROUNDS.md` |
| B3. An open R8 is rated "no effect" because the fault deck has no model of erratum E9 | later | Re-rated here by hand as latent. "R8 and R9 fitted" is added to the visual check in `../../ROUNDS.md` |
| B4. A short on `GATE_OUT` puts 1.44 W into R34, a 100 Ω 0603 | later | Left: R34 burns open, which keeps the gate off. Since A1, C79's empty pads carry no solder that could make that short |

## Helper A's report: the board and the order files

Commit `0cda1a42`, board sha256 `dee7a5f9…` (checked). All work was done on copies in `/tmp/pass2/a/`. Labels: **measured** (from the board, Gerber, drill, BOM or CPL files), **data sheet**, **calculated**.

### (a) Findings

**A1 (later): unfitted SMD footprints get solder paste.**
- **Where:** `F_Paste.gtp` has openings on every pad of C12, C13, C51, C79, D24, U2 and U37 (measured; each pad center tested against the paste and mask Gerbers).
- **Mechanism:** JLCPCB prints through the stencil whatever the BOM says, so the empty pads reflow into solder bumps. C79's pads are 0.65 mm apart (measured), so a misprint could bridge GATE_OUT to GND_L next to J3 pin 1. That fails safe (the gate is held low) but costs bench time. U37 (SOIC-8) is the other fine-pitch case.
- **Fix:** a local paste margin of about -1 mm on those seven footprints, or remove F.Paste from their pads.

**A2 (later): the order gate misses a wrong LCSC number when the package is the same.**
- **Where:** `assembly_checks.py:903`, `check_bom_lcsc`. It never compares the BOM's LCSC number with the board's LCSC field.
- **Evidence:** `scripts/mut.py` runs `run_all` the same way export.py's `gate()` does. Measured results:
  - U50 → C7666 (SN74LVC1G08, an AND gate): passes.
  - R8, R9, R36 → C25803 (100 k): passes.
  - Q2 → C8545 (2N7002): passes.
- **Impact today:** none. `scripts/lcscpar.py` found 0 LCSC, value or DNP mismatches across 230 schematic symbols, 227 footprints and the BOM. The risk is a BOM edited by hand on order day.
- **Fix:** one comparison of the BOM number against the footprint's `LCSC` field.

**A3 (later): copper gap between domains is under 3.5 mm at the parts that straddle a barrier.**
- **Measured on the Gerbers** (`gcu.py`, `gaps.py`, `bandpads.py`):
  - PS1 (B0505S-1WR3), +5V to GND_H at (63.0, 48.73)/(63.0, 51.27): 0.94 mm on every layer.
  - PS2, +5V to GND_L at (110.7, 48.73)/(110.7, 51.27): 0.94 mm.
  - U32 (CA-IS3722HS, SOIC-8): 3.00 mm.
- Everywhere else the gap is at least 3.5 mm. The layout is the same as the start board.
- **Fix if wanted:** shrink PS1/PS2 pads 2 and 3 to 1.3 mm, which gives 1.24 mm (calculated), or reword the 3.5 mm claim.

**A4 (later): edge rails are not covered by the order form.**
- **Measured** (JLCPCB 3D outlines at the CPL positions, `edges.py`):
  - Bottom edge: J1 is 0.63 mm past the edge; J4 0.08, J3 0.42 and J2 0.73 mm inside it.
  - Top edge: R8, R9 and R64 at 2.09 mm.
  - Right edge: R66 1.06, A1 1.30 and C8 1.45 mm.
  - Left edge: no parts within 2.5 mm.
- **Why it matters:** a rail on the bottom (166 mm) side collides with J1 and J2.
- **Fix:** add to the PCB remark: "If rails are needed, put them on the two 100 mm sides."

**A5 (later): 29 silkscreen texts are under 1.0 mm tall.**
- **Which:** J3 pin numbers are 0.7 mm, J4 pin numbers 0.8 mm, and 20 reference designators 0.8 mm.
- **Evidence:** DRC with JLCPCB's limits set in a copied `.kicad_pro`.
- **What is fine:** every stroke is at least 0.15 mm. No text is clipped by the mask, sits under a part body, or overlaps another (`silk.py`).

**A6 (later, inherited): a same-net gap of 0.1265 mm on In2.**
- Two pieces of the same GND pour on In2 are 0.1265 mm apart at about (63.2, 15.27). That is within JLCPCB's 0.09 mm capability.
- KiCad's two copper-sliver warnings are also on the start board. No copper narrower than 0.12 mm exists on any layer.

**A7 (later, inherited):** a 0.10 mm dangling +3V3 stub on In2 at (81.18, 30.10).

### (b) What I attacked and could not break

1. **U20/U21 footprints against the real part.**
   - Lite-On data sheet: lead span 10.16 ± 0.3 mm, foot 1.0 ± 0.25 mm, recommended land 1.5 × 1.3 mm at a 9.0 mm row pitch.
   - Board pads (measured): 1.78 × 2.0 mm at a 9.53 mm pitch, reaching 3.765–5.765 mm from the center. They contain Lite-On's land, and the foot stays on the pad at every tolerance corner (calculated).
   - JLCPCB's C92651 entry: SOP-8, lead span 10.3 mm, pin 1 at lower left. JLCPCB's part page reads 6N137S-TA1-L.
   - Q2 fits Nexperia's SOT23 reflow land (2.0 mm row pitch, 0.7 mm lands) and lead span (2.1–2.5 mm). R8/R9 (C23162) is a plain 0603 4.7 k.
2. **Placement file, by my own transform** (`cplcheck.py`). All 190 rows land on the pads with the same number. Offsets: U20/U21 0.22 mm, Q2 0.40 mm (JLCPCB's pad rows are wider than KiCad's; the real leads still land), U50 0.045 mm, R8/R9 0.072 mm. D5, D6 and D9 only differ in pin numbering; the cathode lands on the ground pad.
3. **Part bodies:** no body overlaps another body or another part's pads, with JLCPCB's outlines or their 3D models. C79's courtyard is 0.91 mm from J3's body. DRC reports no courtyard errors.
4. **Zones are freshly filled:** refilling a copy changed 0.00000 mm² over all 76 zone layers.
5. **Gerber copper equals the board's copper** on all four layers (no difference larger than 0.002 mm² per piece).
6. **Mounting pads:** 1.0 mm to other copper on the outer layers and 0.5 mm on the inner layers, for all four. The moved XY_SYNC track clears MH4's pad by 1.1 mm.
7. **Drill file:** 456 hits = 354 vias plus 102 pad holes, with no misses or extras. All mounting holes and J2's holes are plated. The NPTH file is empty, and the board has no NPTH holes.
8. **Solder mask:** only U1's 4 thermal vias are open. The order form's remark is exact.
9. **DRC with schematic parity:** 0 errors, 0 unconnected, 0 parity issues, and no exclusions. All 22 warnings are inherited or cosmetic. ERC gives one benign warning (the Pico's GND and AGND pins on one net).
10. **Every order-form figure checks out:** size, layers, thickness, track and hole minimums, 85 BOM rows, 78 part numbers, 190 placements all on top, the unfitted list, and the hashes.
11. **Gate mutations that were caught:** a via in a pad, U20/U21/Q2/U50 turned, parts moved onto others, a dropped placement row, and C79 added to the BOM. R8 turned 180° passed, which is correct for a resistor. The only gap is A2.

### (c) Not reached

- JLCDFM, and how JLCPCB would actually place the rails.
- TI's land pattern for U50 (it is not on disk).
- A pixel-level comparison of the Gerbers in gerbv; I matched my parsed Gerber copper against the board's copper instead.
- Silkscreen lines (as opposed to texts) under part bodies.

## Helper B's report: the circuit and the simulations

Commit `0cda1a42`, worktree `/tmp/study`, read-only. `R4` = `.../scan-controller/study-rev-a1/round4`, `SC` = `.../scan-controller`. Labels: **ds** = data sheet, **meas** = read from the files, **calc** = calculated, **sim** = simulated. Time used: 14:02 to 14:50 UTC.

### (a) Findings

No must-fix found. One should-fix and three for later. All four were already in rev A. None comes from a round 4 part change, but B1 is the main open hole in round 4's headline claim.

#### B1. Should-fix: "0 of 6,210" holds only for an optocoupler that never conducts while its LED is dark, at any supply

- **Where:** U20 and U21 (6N137S-TA1-L), pins 6 and 8, nets NGATE and NARM, `R4/design.py:333-341`.
  - The model, `SC/sim/spice/models.py:62-73`: the `opto` subcircuit has no supply pin.
  - `SC/study-rev-a1/review/gate/supply.py:37`: `opto = "0"` unless `opto_low_below` is set.
  - `R4/circuit-checks/cc_supply.py:42-48`: `jobs_for` never sets it.
  - `R4/circuit-checks/README.md:28`: the result line carries no caveat.
- **Mechanism:**
  - The gate needs U27 IN+ high and IN− low. IN+ (ARM_L) is high only while Q2 is off, which means NARM is low. IN− is NGATE.
  - With both LEDs dark, there are only two ways to get there: both optocoupler outputs conducting, or the known IN+/IN− threshold mismatch.
  - The decks treat a dark optocoupler as open whatever its supply. Lite-On does not promise that (ds, Lite-On 6N137-L Rev. D §4.2 and both electrical tables).
  - Lite-On specifies V_CC only over 2.7–3.6 V and 4.5–5.5 V. Nothing is specified below 2.7 V or **between 3.6 and 4.5 V**.
  - Every laser-side ramp crosses both gaps. So does a +5V_L drop-out with +12V_L up (78L05 thermal shutdown, an open U22 output joint, an overloaded rail).
  - The gate review has this as a what-if (`review/gate/README.md:293-304`). Its line 296 says the Lite-On part "moves the question down to 2.7 V", which misses the 3.6–4.5 V gap.
  - Round 4's README does not carry the caveat at all.
- **Evidence:** my own quasi-static model, `scripts/quasistatic_powerup.py`. It does not use the builders' deck.
  - Node RCs are at most about 1 µs and the ramps at least 0.2 ms, so each instant is solved as DC. U27 is applied as a hysteretic threshold machine.
  - 14 waveforms: up and down at 0.2, 2 and 20 ms; stalls at 3.6 to 6.0 V; +5V_L lost alone with τ of 0.05, 0.5 and 5 ms.
  - 180 corners:
    - Q2 V_th of 0.71, 0.9, 1.2, 1.5 and 1.68 V, fitted to 250 µA at V_th and 2 Ω at 5 V.
    - Four U27 threshold pairs, including ±0.2 V mismatches.
    - Three UVLO pairs.
    - 78L05 dropout of 1.0, 1.7 and 2.0 V.

  | Dark optocoupler outputs | Runs with the gate above 2 V (sim) | Worst |
  |---|---|---|
  | open at any supply (the builders' assumption) | 0 of 2,520 | agrees with 0 of 6,210 |
  | both conduct while +5V_L &lt; 2.7 V | 1,720 of 2,520 | +5V_L lost alone: 180 of 180, **12.4 V for up to 4.77 ms** (τ 5 ms); ramps: about 4.7 V for as long as the rail stalls (20.6 ms) |
  | both conduct only in the 3.6–4.5 V gap | 2,520 of 2,520 | 5.5 V for 20.8 ms (stall) |
  | only U20 conducts below 2.7 V | 0 of 2,520 | |
  | only U21 conducts below 2.7 V | 255 of 2,520 | all with IN− 0.4 V above IN+ (the known U27 mismatch) |

  The 2.7 V row agrees with the gate review's what-if (270 of 270 at 11.5 V, up to 4.8 ms), from a different model.
- **Smallest fix:** no round 4 hardware change.
  - Make the gate review's two-part bench check a hard gate in round 4 bring-up, on the first board, before any laser is connected:
    1. Ramp the laser side slowly, both ways, with a scope on GATE_OUT.
    2. With +12V_L up, pull +5V_L down alone.
  - Run both parts unarmed, and armed with no request.
  - Write the assumption, and the 3.6–4.5 V gap, next to the 6,210 number in `circuit-checks/README.md`.
  - If the bench check fails, the remedy is hardware, which means a respin; that is why this is should-fix. The gate review's idea is a +5V_L voltage detector with an open-drain output on ARM_L.

#### B2. Later: the estimate for an open optocoupler supply pin (U20 or U21 pin 8) is "fail-safe", with reasoning copied from the LVC gates

- **Where:** `SC/sim/spice/faults.py:762-774`; rows `open_U20-8` and `open_U21-8` in `R4/circuit-checks/out/faults_round4.json` (both fail-safe, estimate).
- **Mechanism:**
  - The estimate treats "supply pin open" as "output pin open", on the grounds that "LVC inputs have no diode to VCC and the outputs are I_off".
  - A 6N137 is not an LVC part. Its VE pin 7 is tied to the same +5V_L (`design.py:334,339`). Lite-On rates V_E at V_CC + 0.5 V maximum (ds), which points to a clamp from VE to V_CC.
  - With pin 8 open, the part is probably fed through pin 7 at a reduced supply. It then either runs at about 4 V (no effect, or latent with lower CMR) or sits starved, which is B1's unknown.
  - For U20, the starved case means NGATE low and a gate that follows ARM alone: dangerous. For U21 it is latent.
- **Smallest fix:** rate both rows indeterminate, not fail-safe. Settle them in B1's bench session: on a spare board, lift U20 pin 8 and watch GATE_OUT with ARM high and no request.

#### B3. Later: an open R8 is rated "no effect", though R8 at 4.7 kΩ is round 4's fix for erratum E9

- **Where:** R8 (`design.py:166`), net GATE_REQ, A1 pin 11; rows `open_R8-1` and `open_R8-2` (no effect, simulated).
- **Mechanism:**
  - The fault deck has no E9 pad model, so it cannot see R8 go missing.
  - With R8 open, suppose firmware releases GATE_REQ to an input (input enable on) after driving it high. The pad then holds itself near 2.2 V (ds, RP2350 erratum E9).
  - `cc_e9.py`'s own model gives 2.191 V with 100 kΩ (sim, `out/e9_round4.json`); with R8 open the level can only be higher.
  - That reads high at U13 and gives hazard a for as long as ARM lasts: 3.3 to 6.1 ms after the heartbeat stops, as committed.
  - There is no exposure at power-up: input enable resets to 0 and the pull-down to on (ds, RP2350 Table 885).
- **Smallest fix:** rate it latent, and add "R8 and R9 fitted" to the visual or AOI bring-up check.

#### B4. Later: a short on GATE_OUT puts 1.44 W into an 0603 R34

- **Where:** R34, 100 Ω 0603 (`design.py:353`, PICKS C22775, 0.1 W class). The short can be at J3 pin 1 from the cable or a scope ground, across C79's unfitted pads (0.65 mm), or a bridge on R35 or D11.
- **Mechanism (calc):**
  - With the gate commanded, U27 drives 12 V into R34: (12 V)²/100 Ω = 1.44 W, 14 times its rating.
  - That is 120 mA extra on PS2, which is a 1 W module (about 83 mA at 12 V) already carrying about 66 mA at the Lite-On maxima. +12V_L and +5V_L brown out.
  - The fault list's "fail-safe" is right for the laser, but R34 burns open.
- **Smallest fix:** accept it, since it fails open, which is safe. If a wiring slip is likely on the bench, use a 2512 part rated 2 W or more for R34.

### (b) What I attacked and could not break

- **U50 is C2859595:** `R4/jlc_bodies.json:78` (EasyEDA record) gives SN74LVC1G02DBVT with pins 1 A, 2 B, 3 GND, 4 Y, 5 VCC (meas). That matches `design.py:428-431` (IN1, IN2, GND, P1_OK, +3V3): same function, same pinout.
- **Lite-On 6N137S-TA1-L as U20 and U21** (ds, calc; `scripts/led_margin.py`):
  - LED current, lowest: 7.1 mA at −40 °C, 7.5 mA at 0 °C, 7.7 mA at 25 °C. Assumed +3V3 at 3.2 V; TI LVC VOH of 2.4 V at −16 mA (37.5 Ω); V_F 1.70 V max plus 1.5 mV/°C; 150 Ω at −1 %; the D5 and D6 branches share each driver. Lite-On gives I_TH 5 mA max over −40 to 85 °C and I_FH 5–15 mA.
  - LED current, highest: about 13.3 mA, against 15 mA recommended and 20 mA absolute maximum.
  - VE is tied to V_CC, so the part is enabled (truth table).
  - The output sinks at most 4.7 mA, against V_OL 0.6 V max at 13 mA. R_L of 1 kΩ is inside the recommended 330 Ω to 4 kΩ.
  - A 100 nF bypass per part (C47, C48) is in the netlist; placement is the other reviewer's.
  - Delay is 75 ns at 25 °C and 100 ns over temperature, at I_F 7.5 mA. The board's I_F of at least 7.1 mA is close to that test condition.
  - Pulse-width distortion is 8 ns typical with no maximum; t_PSK is 40 ns. Both are immaterial against 30 µs and 5 ms watchdog windows.
- **Q2 BSS138P** (ds):
  - Pins 1 G, 2 S, 3 D match NARM, GND_L, ARM_L.
  - V_DS 60 V and V_GS ±20 V, against at most 5.25 V on the board.
  - The body diode's anode is on GND_L, so it is never forward biased.
  - The gate is driven from +5V_L through R32 and pulled down by U21's open collector.
  - During power-up V_GS equals +5V_L, so ARM_L peaks near V_th, at most about 1.75 V (calc/sim). That is below U27's 2.2 V typical.
  - Analytically, NGATE ≥ ARM_L at every instant (R31 1 kΩ against R33 10 kΩ, plus IN−'s pull-up to VDD). So with open optocouplers and matched thresholds, the gate cannot come on during ramps even without Q2.
- **R8 and R9 at 4.7 kΩ** (ds, calc):
  - The Pico's VOH is at least 2.62 V at its rated pad current (RP2350 Table 1683). The load is 0.70 mA, against an LVC V_IH of 2.0 V.
  - E9: 120 µA × 4.7 kΩ = 0.56 V, below the RP2350's V_IL of 0.8 V. The pad therefore leaves the leaking region and stays low. U13 and U12 have V_IL 0.8 V.
  - Nothing else is on GATE_REQ or WD_HB except TP16 and TP14.
- **Pico nets at reset and boot** (ds Table 885; pulls from `design.py`): pads reset with input enable off, pull-down on and isolation on, so E9 cannot occur before firmware runs.
  - GATE_REQ and WD_HB stay low.
  - IN1 to IN4 sit at 2.58 V or more (10 kΩ up against a 36 kΩ minimum pull-down), which reads "not OK".
  - ARM needs a WD_HB edge, or WD_HB high when WD_CLR rises. Neither happens.
  - The DAC is clamped by Q1 while unarmed.
  - The XY and DAC lines go only to isolator inputs. PERMIT_RB, HOST_RB and ARM read push-pull outputs.
- **The numerical fix is applied in round 4's run:**
  - `cc_faults.py:61-73` calls `numerics.attach(f)`, which replaces `faults.run_deck`.
  - The pool is `get_context("fork")` (line 291), so the workers inherit the replacement.
  - `run_fault` and `supplement` call `run_deck` as a module global (`faults.py:679,707,984,1041`).
- **Fault spot-checks by hand**, all agreeing with the list:
  - U20 pins 6-5 bridged: dangerous (IN− stuck low).
  - Q2 pins 1-2 and U21 pins 6-5 bridged: latent (the arm channel and Q1's clamp are lost; U13 still needs ARM).
  - U21 pins 7-6 bridged: fail-safe.
  - U20 pin 7 open: no effect (internal enable).
  - C79 pins 1-2 shorted, and its neighbor bridges: fail-safe for the laser (but see B4). C79 opens: no effect, since it is not fitted.
- **C79 fitted** (calc): 100 Ω × 10 nF = 1 µs. U27 peaks at 120 mA against its 4 A rating. Gate edges slow by about 0.3 to 2.4 µs, depending on the laser's input threshold. Nothing is overstressed.
- **Supplies** (calc): with the Lite-On maxima, PS2 carries about 66 of 83 mA and the 78L05 dissipates about 0.35 W. R8 and R9 add at most 1.4 mA on +3V3.

### (c) Not reached

- How the Lite-On part's output actually behaves with a dark LED below 2.7 V and between 3.6 and 4.5 V. No data sheet answers it; only B1's bench check can.
- The UCC27517 data sheet was not on disk. I used the thresholds typed into the decks: 2.2 V high, 1.2 V low, UVLO 4.2/3.9 V, no V_IN_H minimum.
- Reruns of gate.py timing, permit.py, analog.py, isosupply.py and the full fault list. I checked their inputs and method, not their outputs.
- The physical board: bypass placement, footprints, stencil apertures on unfitted pads (the other reviewer's ground). The item 6 variant (out of scope).
