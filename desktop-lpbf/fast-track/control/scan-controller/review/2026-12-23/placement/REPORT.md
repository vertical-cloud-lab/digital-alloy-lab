# Placement: rotation and pin 1 from the released CPL, checked without the CPL generator

**No stop-ship problem.** All 190 CPL rows put JLC's own library footprint on our pads. Every polarized part has its
pin 1, cathode or "+" on the right pad: 75 parts (diodes, LEDs, C1, every IC and module, Q1, Q2, the connectors and
SW2). JLC's help page documents its rotation convention as counterclockwise, and every result here assumes it. That
convention is published, not something this check measured (see "Convention" below).

Scripts (`scripts/s1_pads.py` … `s5_checklist.py`, run in order with `python -I`) work only from the released
Gerbers and CPL, JLC's EasyEDA library records for each LCSC part (`/tmp/review/easyeda/`, read through the lab Pi
on 2026-12-23), the schematic netlist (kicad-cli 9.0.8), and the KiCad board for pad positions. They do not use
`export.py`, `jlc_rotations.json`, `jlc_footprint_check.py`, `check_cpl_gerbers.py`, `check_cpl_landing.py` or
their outputs.

## Convention (measured, plus JLC's documentation)

- **Frame:** the Gerbers are KiCad's coordinates with Y flipped (X = x, Y = −y). All 733 front copper pads match
  one to one with zero error, and each has a solder-mask opening.
- **Test:** each LCSC part's JLC footprint is placed at its CPL row, rotated about the footprint's origin, and
  every JLC pad is checked against our pads.
  - **Counterclockwise, about the footprint origin:** 634 of 634 JLC pads land on their own part's pads, for all
    190 parts.
  - **Counterclockwise, about the pad-box center:** U22 misses by 2 pads.
  - **Clockwise:** D21, D22, D23 and D25 leave their pads, and 63 more parts have pin 1 at the wrong end.
- **What that proves:** the CPL is written consistently for counterclockwise rotation about the footprint origin.
  Landing alone can't prove which convention JLC uses. JLC's help page says "positive values are counter
  clockwise", and kicad-jlcpcb-tools agrees.
  - [JLCPCB: pick and place file](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly)
  - [kicad-jlcpcb-tools `fabrication.py`](https://github.com/Bouni/kicad-jlcpcb-tools/blob/main/fabrication.py)
- **Origin:** only U22 tells the two origins apart (0.55 mm). With the footprint origin, JLC's body outline sits on
  our silkscreen outline.

## Fix by hand (on the finished board) or watch in JLC's preview

- **D5, D9 (red, C2286) and D6 (yellow, C2287):** JLC numbers pad 1 as the **anode** and puts its polarity dot on
  pad 1. For the nine green LEDs (C12624), pad 1 is the **cathode**.
  - **Checked again by the lead reviewer from the EasyEDA records:** C2286 and C2287 give symbol pin 1 "A" with the
    layer-101 dot on pad 1. C12624 gives pin 1 "K" with the dot on pad 1. KENTO's data sheet numbers pin 1 as "+"
    (page 2).
  - **The CPL is right:** it puts JLC's anode on our anode (our pad 2). So in JLC's preview these three show the dot
    at the anode end, the opposite end from the green LEDs and from our silkscreen's cathode bracket.
  - **In the preview:** if JLC proposes turning D5, D6 or D9 by 180°, decline.
  - **At bring-up:** check D5, D6 and D9 with a meter in diode mode. The anode nets are `LED_GATE`, `LED_ARM` and
    `LED_GATE_L`.
  - **If one is reversed anyway:** a reversed indicator LED only stays dark. D9 would sit reverse-biased at 12 V
    through its resistor while the gate is on. That doesn't affect the gate.
- **SW2 (XKB TS-1187A, C318884):** before the first power-up, check it reads open between `BTN_RC` and `GND` when
  not pressed.
  - **The maker's drawing** joins A to B and C to D across the body.
  - **The CPL (0°)** puts A and B on our two `BTN_RC` pads, which is right.
  - **Why it matters:** a switch whose joined pins straddled `BTN_RC` and `GND` would hold RESET pressed, so the
    permit latch would set without a person.
  - **It can't happen through a quarter-turn.** The pad pattern is a rectangle (6.5 × 3.7 mm), so at 90° or 270°
    the terminals would miss the pads (`../pinouts-rest/REPORT.md`), and 180° is electrically the same. The
    meter check covers a wrong part or a bridge.
  - [XKB TS-1187A data sheet](https://www.lcsc.com/datasheet/C318884.pdf)

## Next revision

- Pick LEDs whose JLC pad 1 is the same pin in every color, or mark the anode on the silkscreen too.
- J2 has no silkscreen pin-1 mark. Its shell is keyed, so nothing can go in the wrong way.
- U22's tab pad: JLC's tab pad reaches past ours (centers 0.65 mm apart, 84 % overlap). It lands; the two could be
  made to match.

## Checked OK (measured: JLC's pin names against our schematic, pad by pad)

- **Diodes:**
  - D1, D2, D10 and D51-D54: JLC's cathode lands on our cathode.
  - D3: JLC's "−" is the cathode, with the band on pad 1, and it lands on our cathode.
  - D11: JLC names its pins only 1 and 2, but the band, the "−" and the symbol's bar are all on pad 1, which lands
    on our cathode (`GATE_OUT`).
  - D20-D25: pin 3 (common) lands on `GND_H`.
- **C1:** JLC's "+" lands on our `+24V` pad. JLC marks it four ways: the symbol, the silkscreen "+", the cut base
  corners and a dot.
- **ICs and modules:** for Q1, Q2, every U part, PS1, PS2 and A1, JLC's pin N lands on our pin N.
  - U30's tab (JLC pin 4) lands on our `VO` tab.
  - A1's 40 pins are in order. JLC's pads reach about 0.4 mm further out than ours.
- **Through-hole parts** (J1-J4, J9, JP1, JP2, PS1, PS2): JLC's hole centers land exactly on ours. The
  terminal-block, DB-25 and module bodies sit on our silkscreen outlines.
- **Silkscreen** (checked by eye on the figures): every cathode bracket or band, C1's "+", and every pin-1 triangle,
  notch or chamfer is present and on the right pad.

## Files

- `CHECKLIST.md`: for the person confirming JLC's placement preview. It has one row per polarized part: its CPL
  line, where pin 1 or the cathode is in board terms, the net, and where JLC's dot should appear.
- `out/`:
  - the pad map;
  - landing results for all four conventions;
  - `pin_table.csv`, the pin-by-pin comparison;
  - `silk_marks.csv`, an automatic silkscreen count that was too noisy to use, so the silkscreen was judged by eye.
- `fig/`:
  - `overview.png`;
  - one figure each for A1, PS1, PS2, J2, U22, U30, SW2, C1, D2, D4, D5, D6 and D9;
  - `contact_diodes_leds.png`, `contact_ics.png` and `contact_conn_misc.png`.
