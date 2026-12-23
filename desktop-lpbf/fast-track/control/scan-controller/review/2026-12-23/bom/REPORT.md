# BOM: each LCSC part against the schematic and the voltage it sees

**No stop-ship problem.** All 84 BOM rows fit the schematic and the voltage each part sees.

- **Verdicts:** 72 rows are plain OK, 4 OK with a note, 5 flagged for the next revision, 2 re-order risks and
  1 bench check. None is wrong.
- **Per-row table:** `bom_verdicts.csv`.
- **Part data:** read live from LCSC's and JLC's APIs on 2026-12-23 (`lcsc_jlc_parts_2026-12-23.json`).
- **Scripts:** in `scripts/`.

[est] marks an estimate. Everything else is from the LCSC record, the maker's data sheet or the released files.

## Stop-ship

None.

## Fix by hand

Nothing needs rework. Three checks at bring-up:

- **T_max with the JP2 shunt fitted (U52, C61 + C62):**
  - Nominal: 100 kΩ × 4.3 µF = 430 ms.
  - With the tolerances, X7R temperature, aging and the chip's timing constant (K) taken at 0.95-1.05, the range is
    334-503 ms [est]. The T3 contours need 293 ms.
  - That leaves only 14 % margin at the low end, so **scope it on each board** (TP17 against TP21).
- **`+3V3_H` ringing:** C20 holds only about 17.5 µF at 3.3 V (Samsung's DC-bias curve: −20.5 %). That's less than
  the 22 µF tantalum the AMS1117 data sheet asks for. The spec already lists this check.
- **U22's temperature:** see next-revision item 1.

## Next revision

1. **U22, the 78L05 (UMW, C347258):**
   - UMW's data sheet (p. 2) gives 400 mW for SOT-89 and a −20 to 120 °C junction range.
   - The repo's thermal model puts 0.31-0.41 W in it and checks its 95.6 °C worst case against 125 °C. So the worst
     case sits at the power rating, with 24 K of margin rather than 29 K.
   - Add the dropping resistor that spec §9 already suggests.
2. **R34, the 100 Ω 0603 in the gate output:** a short on `GATE_OUT` while the gate is on would put about 1.4-1.8 W
   into it [est], against 0.1 W. It fails open, so the gate goes off (fail-safe).
3. **R29, the 49.9 Ω 0603 in the analog output:** a short on `AOUT` while armed gives about 0.21 W [est], set by
   the OPA197's 65 mA output limit.
4. **R20, the 120 Ω 0603 STATUS termination:** the head's driver could put 33-102 mW into it [est], against a
   100 mW rating. Use an 0805 or 1206.
5. **C34, 10 µF 25 V X5R 0805 on `+12V_L`:**
   - It meets the row's 25 V, but keeps only 1.6-1.8 µF at 12.3-13.5 V (Samsung curve: −82 to −84 %).
   - With C35, C46 and C49 the rail still has about 4.3 µF. That is above the 2.2 µF EVISUN's B0512S data sheet
     recommends (p. 4, Table 1).
   - C19 on `+5V_H` is about 4.8 µF effective, against the 10 µF RLT recommends for the B0505S output.
6. **R23, the 1 MΩ 0805 from `GND_H` to chassis:** it is rated 150 V working, while C32 beside it is a 1 kV part.
   That's fine for SELV.
7. **Documentation:**
   - U32 (CA-IS3722HS) is rated 3.75 kVrms, not the "5 kVrms isolators" of spec §8.
   - 24 V on FIN4 would burn 1.1 W in R44 [est], so label J4 pin 4 as logic level.

## Stock and end of life

These aren't blockers, since JLC holds this order's parts until about Dec 28. They matter if the re-order doesn't
pick up the held parts.

- **L1 (C83451):** LCSC's product page returns "Page Not Found"; JLC has 1621.
- **U50 (C16360):** 0 at LCSC and 3 at JLC (217 on 2026-12-17). Five boards need 5.
- **Low stock:** the Pico 2 has 44 (395 on 2026-12-17), and J2 has 5 at LCSC.
- **Basic and extended:** 45 extended parts, 32 basic.
- **Not in the BOM** (order separately): the mating plugs for J1, J3 and J4; the JP1 and JP2 shunts; and the J9
  panel lead.

## Checked OK

- **Values:** every row's value, tolerance, voltage rating, dielectric and package match the LCSC record
  (`check_values.py` finds 0 issues). Part numbers were decoded with the makers' own guides:
  - Samsung: catalog p. 4, https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf
  - YAGEO CC, RC and RT: p. 2 of each data sheet
  - UNI-ROYAL: §2 ("470J" is 47.0 Ω)
  - FH: p. 4 (code 102 is 1000 V)
  - FOJAN: its data sheet is image-only, so its values come from LCSC.
- **Voltages:** every part is within its rating at the voltage it sees.
  - D2 (SMBJ58A): 58 V standoff, 93.6 V clamp. That is inside the LM5164's 100 V absolute maximum (TI p. 4) and the
    100 V rating of C1-C3.
  - D10 (12 V standoff) and D11 (15 V standoff) sit above their 10 V and 12.3-13.5 V signals.
  - The UCC27517 supply is rated 20 V absolute (TI p. 5).
  - The 4.7 kΩ 1206 field resistors take 0.13-0.15 W at 28.8-30 V, against 0.25 W.
  - The LM5164's bootstrap cap is 2.2 nF, inside the 1.5-2.5 nF it allows.
- **Timing caps:** C14 is NP0. C52, C60 and C61 are 50 V X7R, so their DC-bias loss at 3.3 V or below is about 0 %.
  Estimated times:

| Timer | Estimate | Needed |
|---|---|---|
| Frame watchdog (U10) | about 32 µs typical | against 10 µs frames |
| Firmware watchdog (U12) | 3.8-5.8 ms | against the 2 ms heartbeat |
| Host permit P2 (U51) | 196-291 ms | ≥ 100 ms |
| Dwell limit T_max without JP2 (U52) | 79-117 ms | ≥ 50.2 ms |

- **The 13 rows that share an LCSC number:** each shared part meets the stricter row.
  - C14663 is X7R.
  - C15850 is 25 V.
  - C28323 is 50 V.
  - C25804 and C25803 are 1 %.
  - C492401 is the same 1 × 2 header for J9, JP1 and JP2.
- **Active parts:**
  - The EL357N(A) optos are CTR rank A, 80-160 % (Everlight p. 3).
  - The DAC8551 powers up at 0 V (TI p. 17).
  - The isolators' default output states match the spec.
  - The two DC-DC modules aren't MORNSUN parts (PS1 is RLT, PS2 is EVISUN). Both data sheets give the standard pin
    order (1 −Vin, 2 +Vin, 3 0V, 4 +Vo), which matches the schematic.
- **Completeness:**
  - The BOM's 190 designators and the CPL's 190 rows (all Top) are the same set.
  - Comment and Footprint match the schematic value and the board footprint for every designator.
  - The 36 schematic parts not in the BOM are all flagged DNP or excluded on both the schematic and the board, and
    each fits the spec:
    - C12, C13, U2 and J6: the W5500 option;
    - C51: the 10 nF chassis option;
    - D24 and U37: the Z channel;
    - J7: the AUX header, for later;
    - the 24 test points and MH1-MH4: no parts.
- **Outside this area:** MH1 and MH4 have no net, and MH3 is on `CHASSIS_E`, but spec §7 says all four mounting
  holes are CHASSIS (also in `../netlist/REPORT.md`).
