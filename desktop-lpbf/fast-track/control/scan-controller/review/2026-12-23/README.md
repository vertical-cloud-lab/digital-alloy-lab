# Independent pre-build check of the scan controller's released files (issue 551, 2026-12-23)

**No stop-ship problem. None of the three released files needs to change.** The files are the Gerbers, BOM and CPL at
`8252cc3` (sha256 `5414f062…8828`, `b0d8d301…548e` and `7602cc4b…0887`, all three confirmed).

- The copper implements the schematic: 164 nets, 683 pins, 0 opens, 0 shorts.
- Every pin matches the data sheet of the maker JLC will actually place.
- All 190 CPL rows put JLC's own footprints on our pads with the right pin 1.
- The board fits the hurrySCAN 25, the IPG laser's inputs and the 24 V supply as bought.

Several items need a person: at JLC's placement preview, at inspection, at bring-up, and in the enclosure plan. They
are listed below.

The method was six independent checks, run in parallel, each from the released files. The checks used the makers'
data sheets and JLC's own library records (read through the lab's network, since EasyEDA and LCSC return 403 to the
runner), and a schematic netlist exported fresh with kicad-cli 9.0.8. None of them used the scripts that made the
files, `check_cpl_gerbers.py`, or those scripts' outputs.

| Check | Folder | Result |
|---|---|---|
| 1. Netlist: Gerber copper and drill against the schematic; isolation barriers; manufacturability | [`netlist/`](netlist/REPORT.md) | 0 opens, 0 shorts, 0 missing; barriers ≥ 3.50 mm on every layer and between layers (0.94 mm only at PS1 and PS2's own pins, by design) |
| 2a. Pinouts of the critical parts against their makers' data sheets | [`pinouts-critical/`](pinouts-critical/REPORT.md) | all OK, including the RLT, EVISUN and UMW substitutes |
| 2b. Pinouts of every other part | [`pinouts-rest/`](pinouts-rest/REPORT.md) | all OK |
| 3. Placement: JLC's footprints at the CPL, rotation and pin 1 | [`placement/`](placement/REPORT.md), [`CHECKLIST.md`](placement/CHECKLIST.md) | 634 of 634 JLC pads land on their own part's pads; 75 of 75 polarized parts the right way round |
| 4. BOM: values, ratings and tolerances against the schematic and the circuit | [`bom/`](bom/REPORT.md) | 84 of 84 rows fit; the 13 shared rows meet the stricter row |
| 5. Fit with the machine as bought; decisions since Dec 18 | [`machine-fit/`](machine-fit/REPORT.md) | fits; nothing decided since Dec 18 changes the circuit |
| 6. Board settings: stackup | [`board-settings/`](board-settings/REPORT.md) | no specified stackup needed |

## In JLC's "Confirm Parts Placement" preview

- **D5, D9 (red) and D6 (yellow): JLC's polarity dot sits on the anode.** JLC numbers pad 1 as the anode for these
  two parts (C2286, C2287), and as the cathode for the green ones (C12624).
  - The CPL places all of them correctly, so the dot on these three shows at the opposite end from our silkscreen's
    cathode bracket.
  - **If JLC proposes turning D5, D6 or D9 by 180°, decline.**
- **Every other polarized part:** the expected position in board terms is in
  [`placement/CHECKLIST.md`](placement/CHECKLIST.md).
- **Tick all 84 BOM rows.** As the Dec 22 notes say, 13 rows share an LCSC number and come up unticked.
- **The re-order must reuse the held parts.**
  - U50 (C16360) has 3 in stock at JLC and 0 at LCSC, and five boards need 5.
  - The Pico 2 has 44 at JLC.
  - JLC releases the held parts around Mon Dec 28.

## Fix by hand, or check before and at bring-up

1. **Vias in SMD pads (inspect at 10× or better before power-up).**
   - 294 of the 343 vias sit inside SMD pads, open under the paste, tented on the bottom, and unfilled. Solder can
     wick into them and starve or void a joint, or throw solder balls.
   - **Worst:** the 0.5 mm-pitch one-shots and inverter U10, U12, U51, U52 and U53. The via sits at a lead's toe,
     55-68 % inside the pad ([`summary/via_in_pad_zoom.png`](summary/via_in_pad_zoom.png)).
   - **Also inspect:** the SOT-23 gates U11, U13 and U50-U57; the isolators U23 and U31 (11 vias each); and A1 (32).
   - **U57, pins 4 and 5 (`GATE_FINAL` next to `+3V3`), both with vias.** A bridge there would hold `GATE_FINAL`
     high. The laser gate would then be on whenever the board is armed, regardless of `GATE_REQ`, the permits and
     the dwell limit.
   - If JLC's Replace-files flow still lets you set Via Covering to "Epoxy Filled & Capped", that removes this risk.
     It isn't required.
2. **Bench-test the gate chain before any laser is connected.**
   - Armed with `GATE_REQ` low: `GATE_OUT` stays low.
   - Each of these must drop `GATE_OUT`: stopping SYNC, stopping the heartbeat, dropping P1 (IN1/IN2), dropping P2
     (IN4), and holding the gate past T_max.
   - Scope T_max with the JP2 shunt fitted, on each board. It is estimated at 334-503 ms against the 293 ms the T3
     contours need: 14 % margin at the low end.
3. **SW2:** reads open between `BTN_RC` and `GND` when not pressed.
4. **D5, D6, D9:** check them in diode mode.
5. **J1, J3, J4:** the board's holes are 1.4, 1.2 and 1.2 mm, Phoenix's sizes. KEFA asks for Ø1.6 and Ø1.4 mm
   (+0.1/−0). Check the headers seat flush.
6. **Supplies:** scope `+5V_H` and `+3V3_H` at power-up and on a load step. U30 is an AMS1117 with a ceramic output
   capacitor of about 17.5 µF at 3.3 V, where AMS specifies tantalum.
7. **A1:** if the Pico won't enumerate on USB, suspect a solder bridge under the module between the isolated pads
   under its TP2 and TP3. They carry paste and are 0.5 mm apart.
8. **J2, the DB-25, and the enclosure plan.**
   - CONNFLY's flange sits 8.10 mm from the near pin row (data sheet), so on this board it is **1.16 mm inside the
     board edge**.
   - The KiCad model, which the enclosure was built from, has it 1.04 mm beyond the edge. The enclosure README's
     "the flange rests on the wall" is therefore about 2.2 mm off.
   - The part (`…FNAKT74…`) also ships with 4.80 mm hex jack screws in front of the flange.
   - **Before the box is machined:** re-check the D cutout, add a spacer, and choose the jack-post scheme.
   - **On board 1:** try the real cable, since a plug hood taller than the 12.5 mm flange can meet the board edge.
9. **R37 (0 Ω, `GND` to the box through MH3) is a second 0 V-PE bond,** next to PR 506's single bond at X2:8. If the
   single-bond rule stands, change R37 to 1 MΩ and fit C51 (10 nF), the spec's own option.
10. **IN4 (J4 pin 4) takes 3.3-5 V logic only.** It has 470 Ω and no LED. On 24 V it would put about 1.1 W into R44
    and about 48 mA into U44's LED, whose maximum is 50 mA (estimate).
    - PR 506 lists it on the 24 V strip (X4:30). Label that terminal.
    - If the heartbeat source is 24 V, change R44 to 4.7 kΩ.
11. **Labels and the laser:**
    - Write the pin names on J3 and J4 by hand: J3 is 1 `GATE_OUT`, 2 `GND_L`, 3 `AOUT`, 4 `GND_L`; J4 is 1-4
      `FIN1`-`FIN4`, 5 `0V_F`.
    - Measure the laser's BNC and DA-15 before J3 is connected.
12. **U22 (78L05):** it dissipates 0.31-0.41 W (thermal model) against UMW's 400 mW SOT-89 rating. Check its
    temperature. Its thermal shutdown fails safe, with the gate and analog outputs at 0.

## Next revision

- **Vias:** move them off SMD pads, or order filled and capped vias.
- **J2's footprint:** use the `EdgePinOffset7.70mm_…_MountingHolesOffset9.12mm` variant (same holes, matches
  CONNFLY).
- **J1, J3, J4:** drill 1.6 and 1.4 mm.
- **CHASSIS spacing:** CHASSIS comes within 0.30 mm of `GND_H` on all four layers by the DB-25. Its track between
  the DB-25's pin rows is 0.47 mm from the RS-422 pins.
- **Mounting holes:** MH1 and MH4 are plated with no net, though the spec says all four holes are CHASSIS.
- **LEDs:** use LEDs with the same pad-1 convention in every color, or mark the anode on the silkscreen.
- **IN4:** make it tolerate 3.3-28.8 V. Put the pin names for J3 and J4 on the silkscreen.
- **Resistors:**
  - R20 (120 Ω STATUS termination, 0603): up to about 0.1 W from the head's driver. Use an 0805 or 1206.
  - R34 (100 Ω, 0603): opens on a shorted gate output, which is fail-safe.
  - R29 (49.9 Ω, 0603): about 0.21 W into a shorted analog output.
- **U22:** add a dropping resistor ahead of it (spec §9).
- **Already in the spec:** U50's non-Schmitt inputs; the AMS1117s' output capacitors.
- **C64:** it sits directly across SW2 and J9. A ~100 Ω series resistor is optional.
- **Firmware:** `XY_STATUS` reads high with the head unpowered or the cable unplugged (CA-IS3722**H**). Don't treat
  high as "head OK".
- **Documentation:** U32 is rated 3.75 kVrms, not 5 kVrms.

## Board settings

**No trace needs a specified stackup.** Order 4 layers, 1.6 mm, 1 oz outer, 0.5 oz inner, lead-free HASL, with no
stackup.

- Nothing is impedance-controlled.
- The RS-422 pairs on the board are 17.7-30.8 mm long (measured).
- No domain's copper overlaps another domain's on any other layer.
- The heaviest inner-layer current is `+5V`: 0.35-0.5 A on 0.4 mm at 0.5 oz, about 0.1 V of drop (estimate).
- Details: [`board-settings/REPORT.md`](board-settings/REPORT.md).

## Decisions since Dec 18 that the board doesn't reflect

None of these changes the circuit. Details and links: [`machine-fit/REPORT.md`](machine-fit/REPORT.md).

- J3 needs a split lead to the laser's DA-15 (analog) and BNC (modulation). It isn't ordered.
- No RTC4 was bought, so this board is the only way to test the head before the head's return window closes,
  Jan 21-25.
- The host heartbeat adapter for P2 isn't bought.
- The mating plugs and the XY2-100 cable are only on the Jan 4 list. Check the Phoenix plugs mate with the KEFA
  headers.
- PR 506 and the scan controller README disagree on where the cable shields end.
- Still open:
  - the laser's BNC impedance and DA-15 pinout, and any hardware emission enable;
  - whether the O₂ analyzer's relay is NO or NC, and whether it is rated for a ~4 mA load;
  - the ±15 V supply for the head;
  - the PE bond at the ±15 V midpoint.

## Files

- The scripts and outputs of each check are in its folder.
- `summary/`:
  - the lead reviewer's helper scripts: the schematic netlist to JSON, the EasyEDA fetch and summary, the
    track-length stats, and the via-in-pad zoom;
  - `via_in_pad_zoom.png`.
