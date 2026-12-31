# Fit with the machine as bought, and decisions since Dec 18

**No stop-ship problem.** The board as released fits the hurrySCAN 25 (XY2-100, no z-out), the IPG laser's gate and
analog inputs, and the 24 V supply. Nothing decided since Dec 18 changes the circuit. A few items are for the wiring,
the labels and the bring-up.

Labels: **(M)** measured from the released files at `8252cc3`; **(D)** data sheet or manual; **(E)** estimate.

Inputs:
- scripts: `scripts/fp_pos.py`, `easyeda_pads.py`, `box_fit.py`;
- outputs: `out/conn_edge.png`, `out/j3j4_zoom.png`, `out/box_fit.txt`.

## Stop-ship

None.

## Fix by hand: the board, the harness or the labels

1. **J4-4 (IN4) takes 3.3-5 V logic only.**
   - R44 is 470 Ω, 1206, 250 mW (M, BOM; LCSC C114945), with no LED in series.
   - On 24 V it would draw about 48.5 mA (58.7 mA at 28.8 V) and put about 1.1 W into R44 (E). The EL357N's limits
     are 50 mA and 70 mW (D, Everlight DPC-0000014).
   - PR 506 puts IN4 on X4:30, on the 24 V terminal strip, and the heartbeat adapter isn't on any order.
   - **Label X4:30 "3.3-5 V ONLY".** If the heartbeat source turns out to be 24 V, change R44 to 4.7 kΩ.
2. **R37 makes a second 0 V-PE bond.**
   - R37 is a 0 Ω 0805 at (161.1, −87.1) (M, CPL), tying `GND` to MH3.
   - Through the metal standoffs and the box's PE stud, that's a second bond next to PR 506's single bond at X2:8
     (wiring/README §2.1).
   - The spec's own option fixes it (spec.md, line 217): change R37 to 1 MΩ and fit C51 (10 nF).
   - This doesn't stop the board working; decide before the box is wired.
3. **Label J3 and J4 by hand.** The silkscreen has only the pin-1 marks (M, `out/j3j4_zoom.png`).
   - J3: 1 `GATE_OUT`, 2 `GND_L`, 3 `AOUT`, 4 `GND_L`.
   - J4: 1-4 `FIN1`-`FIN4`, 5 `0V_F`.
4. **Measure the laser's BNC and DA-15 before J3 is connected.**
   - The IPG manual gives the modulation input as 5-24 V at 6 mA, so it isn't a 50 Ω input.
   - If the laser's BNC were a 50 Ω input, the gate would draw 80 mA and put 0.64 W into R34, a 100 Ω 0603 (E).

## Next revision

1. Make IN4 take 3.3-28.8 V.
2. Put the pin names for J3 and J4 on the silkscreen.
3. MH1 (5, −5) and MH4 (106, −5) are plated with no net (M), but the spec (line 215) says all four holes are
   CHASSIS.

## Checked OK

1. **Gender:** the head is a hurrySCAN 25 with no z-out connector.
   - Its DIGITAL IN is a 25-pin female D-sub (D, SCANLAB pin-out sheet), and J2 is female too (M, C77838, #4-40
     posts). So the cable is male to male, as L7 says.
   - The lead reviewer re-read SCANLAB's sheet: CLOCK −1/+14, SYNC −2/+15, CHAN1 −3/+16, CHAN2 −4/+17, CHAN3 −5/+18
     (z-out only), STATUS −6/+19, everything else "DO NOT CONNECT".
2. **J2's pinout:**
   - Pairs 1/14, 2/15, 3/16, 4/17 and 6/19 match SCANLAB pin for pin, with each SP3485's A on the + pin (M).
   - CHAN3 (5/18) goes only to U37 and D24, which are not fitted, so it is open, as SCANLAB requires.
   - Pins 7-13 and 20-25 have no copper (the netlist check found 0 shorts), so a one-to-one molded cable is safe.
3. **Levels:** the SP3485 gives VOD ≥ 2 V into 100 Ω, receives over −7 to +12 V, and runs at 10 Mbit/s (D, LCSC
   C8963).
4. **Laser gate:** 12 V, active high, through 100 Ω (M). The laser's input takes 5-24 V at 6 mA and responds in
   20 µs (D, IPG P21-010106, Table 2-6, p. 2-19). About 11.4 V reaches the laser (E).
5. **Analog:** 0-10 V into an input where 1-10 V gives 10-100 % (D, Table 2-6). It reads 0.5 % low (E). Below 1 V
   the response isn't specified, so the gate carries on and off, which also meets Table 2-7.
6. **24 V:**
   - J1 is wired from X4:31/32 (PR 506 §3.8) and draws 0.1-0.16 A (E).
   - The HRP-600-24 already bought stands in until the SDR-240-24 is bought.
7. **J4's IN1-IN3** against PR 506's X4:27-29: about 4.4 mA and 93 mW per resistor (E).
8. **Hammond 1590D:**
   - The board is 166 × 100 mm with an r 6 notch (M). The box gives 100.11 mm between the middle screw posts (D),
     so the board clears the posts by about 0.7-1.05 mm (E).
   - Test-fit a bare board before drilling the box. See also the DB-25 flange offset in
     `../pinouts-critical/REPORT.md`.

## Decisions since Dec 18 that the board doesn't reflect

None of these changes the circuit.

- The laser has a DA-15 (analog) and a BNC (modulation), so J3 needs a split lead. It isn't ordered yet.
- No RTC4 was bought. So this board is the only way to test the head before the head's return window closes,
  Jan 21-25.
- The board's JLC order (A30) was refunded on Dec 21 for re-order, with the parts held to about Dec 28.
- The host heartbeat adapter isn't bought, and permit P2 needs it.
- The plugs and the XY2-100 cable are only on the Jan 4 list. The Phoenix plugs need a mating check against the KEFA
  headers.
- The shield ends disagree: PR 506 §3.4 cuts the shields back at the far end, but the scan controller README ends
  them 360° on the hood.

## Still open

- The laser's BNC impedance and DA-15 pinout, and whether it needs a hardware emission enable. The remote key and
  START come from the station, per PR 506 §3.3.
- The trace-O₂ analyzer's alarm relay: is it NO or NC, and does it switch reliably at about 4 mA (a dry-circuit
  load)?
- L6, the ±15 V supply for the head, is still "pending".
- The PE bond at the ±15 V midpoint is undecided.

## Sources

- PR 294 comments:
  - [7857211809](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7857211809)
  - [7858936170](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7858936170)
  - [7968051253](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7968051253)
- Issue 551 comments:
  - [7922838868](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/551#issuecomment-7922838868)
  - [7968051833](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/551#issuecomment-7968051833)
  - [7975523184](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/551#issuecomment-7975523184)
- PR 620 comment:
  [7968055866](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/620#issuecomment-7968055866)
- Issue 549 (the issue body).
- Branch `claude/desktop-lpbf-fast-track`: `desktop-lpbf/fast-track/shop/rubber-duck-dec18.md` §8,
  `shop/out/jan4.csv`, `budget-35k/bought.csv`.
- PR 506, branch `claude/ft1-wiring-gas-20261217`: `wiring/README.md` §2.1, §3.3-3.5, §3.8.
- PR 505, branch `claude/ft1-procedures-20261217`: `procedures/06d-alignment.md`, rules 12-13.
- SCANLAB pin-out sheet: https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf
- IPG guide P21-010106 (YLR-200-SM, EOS): https://www.artisantg.com/info/ipg_photonics_ylr_200_sm_eos_manual_2026310131237.pdf
- Hammond 1590D: https://www.hammfg.com/files/parts/pdf/1590D.pdf
