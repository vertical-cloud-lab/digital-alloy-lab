# Pinouts, remaining parts: each footprint and pin against the maker's data sheet

**No stop-ship problem.** One risk outside this area (vias inside SMD pads) needs an inspection plan. Scripts are in
`scripts/` and outputs in `out/`.

## Method

Three checks cover every fitted part in this area:

1. **Gerbers:** every KiCad pad has a same-size F_Cu pad at Gerber (x, −y), offset 0.000 mm (measured).
2. **JLC placement:** JLC's own footprint at each CPL row lands within 0.25 mm. Every JLC pin name falls on our pad
   with the same function (`out/landing.txt`), so no part here is turned or reversed.
3. **Connectivity:**
   - The board's pad nets match the schematic, 216 of 216.
   - In the four copper layers plus the drill file, each of the 82 nets touching these parts is one piece of copper
     and touches no other named net (`out/copper_nets.txt`).

## Check by hand on arrival

1. **Vias inside pads.** 324 of the board's 678 SMD pads have a 0.3 mm via in them. All 343 vias are covered by
   mask on the bottom, and paste is printed over them on top (measured, `out/via_in_pad.txt`).
   - **In this area:** the VSSOP pads of U10, U12 and U51-U53; vias centered under U11, U13, U50 and U54-U57; and
     all the SP3485s, SM712s, Q1 and Q2.
   - **Risk:** solder can wick into these vias and leave weak joints or bridges.
   - **Inspect** U10-U13 and U50-U57 at 10× or better.
   - **U57's pins 4 and 5** sit side by side (`GATE_FINAL` and `+3V3`), and both have a via. A bridge there would
     hold `GATE_FINAL` high, so U20 stays lit. The UCC27517 would then put out `ARM_L`, and the laser gate would be
     on whenever the board is armed (frames running and firmware alive), regardless of `GATE_REQ`, the permits and
     the dwell limit (lead reviewer's trace through the schematic).
   - **Bench-test the permit chain before any laser is connected.**
2. **LEDs:** a diode-mode check of D5, D6 and D9 is cheap insurance (see the LED line below and
   `../placement/REPORT.md`).

## Next revision

- **Vias:** move them off the pads, or order filled and capped vias.
- **U50's inputs:** they aren't Schmitt-trigger, but they're fed slow optocoupler edges (TI SCES213X p. 5 asks for
  ≤ 10 ns/V). This is already in the README, and a failure can only drop PERMIT, not set it.
- **C64:** it sits directly across SW2 and J9: about 0.5 µJ per press, against XKB's 50 mA contact rating
  (estimate). A series resistor of about 100 Ω is optional.
- **J4 pin 4 on 24 V:** if someone wires 24 V there, U44's LED sees about 48 mA (estimate; Everlight's absolute
  maximum is 50 mA, p. 2), and R44 dissipates about 1.1 W. Label that pin logic-only.

## Checked OK

LCSC data sheet copies are at `https://datasheet.lcsc.com/datasheet/pdf/<id>.pdf?productCode=<C#>` unless a URL is
given. The ids are in `out/`.

| Part | Maker, MPN | Data sheet, page | Result |
|---|---|---|---|
| SW2 | XKB TS-1187A-B-A-B (C318884) | LCSC copy, p. 1 | OK |
| U10, U12, U51, U52 | Nexperia 74LVC1G123DC,125 (C77273) | Rev 8, pp. 3-4, 10, 13, 18 | OK |
| U11, U13, U54 | TI SN74LVC1G08DBVR (C7666) | p. 3 | OK |
| U50 | TI SN74LVC1G02DBVR (C16360) | p. 3 | OK (slow inputs, above) |
| U53 | TI SN74LVC3G14DCUR (C98856) | p. 1 | OK |
| U55, U57 | TI SN74LVC1G11DBVR (C22046) | p. 1 | OK |
| U56 | TI SN74LVC1G175DBVR (C128412) | pp. 3, 10 | OK |
| U33-U36, U38 | MaxLinear SP3485EN-L/TR (C8963) | pp. 3-4, 7 | OK |
| U41-U44 | Everlight EL357N(A)(TA)-VG (C359074) | https://www.everlighteurope.com/custom/files/datasheets/DPC-0000014.pdf pp. 1, 7 | OK |
| Q1, Q2 | CJ 2N7002 (C8545) | p. 1 | OK |
| D20-D23, D25 | ProTek PSM712-LF-T7 (C32677) | pp. 1-2, 4 | OK, the right way round |
| D51-D54 | Semtech Electronics 1N4148W (C81598) | p. 1 | OK |
| 15 LEDs | KENTO KT-0603G, KT-0603R, KT-0603Y (C12624, C2286, C2287) | p. 2 of each | OK |
| J9, JP1, JP2 | XFCN PZ254V-11-02P (C492401) | | OK |
| L1 | Sunlord SWPA6045S330MT (C83451) | https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/SWPA6045-Series.pdf p. 4 | OK |
| F1 | Littelfuse 0466001.NRHF (C151135) | pp. 1, 3 | OK |
| U2, U37, D24 (not fitted) | | | footprints OK |

- **SW2:**
  - The maker's drawing joins A to B and C to D internally.
  - Our "1" pads are the A/B row (`BTN_RC`, measured at (57/63, −33.125)), and the "2" pads are C/D (`GND`).
  - The pads match XKB's layout and KiCad 9's stock footprint.
  - A 90° turn can't short `BTN_RC` to `GND`: the pad pattern is rectangular, so the terminals would miss the pads
    and the switch would stay open. A 180° turn is electrically identical.
  - `BTN_RC` copper touches no `GND`.
- **74LVC1G123 (Nexperia, DC package):**
  - The pinout is 1 A, 2 B, 3 CLR, 4 GND, 5 Q (not /Q), 6 CEXT, 7 REXT/CEXT, 8 VCC, which matches the schematic.
  - On all four, R runs from `+3V3` to pin 7, and C from pin 6 to pin 7 (Fig. 10).
  - Every timing resistor is ≥ 30.1 kΩ, against a 1 kΩ minimum at VCC ≥ 3 V.
  - U52's B and CLR, both tied to `GATE_DRV`, are a valid case of the function table.
- **Logic gates:** all pinouts match TI's DBV and DCU drawings, and no input floats. U56's CLR is active-low.
- **SP3485:**
  - A is the non-inverting line and goes to the `*_P` nets.
  - U33-U36 have DE and /RE both on `+3V3_H`: the driver is always on, and the receiver output is off (it's left
    unconnected).
  - U38 has DE, /RE and DI on `GND_H`.
  - The chip's own fail-safe covers open inputs only, but the 680/120/680 Ω bias gives 268 mV (estimate) against
    the ±200 mV threshold. So STATUS reads high with the cable unplugged.
- **SM712:** pins 1 and 2 are the lines, and pin 3 is the common, on `GND_H`. Note 1 gives a 12 V stand-off going
  positive and 7 V going negative, the RS-485 range.
- **LEDs:**
  - KENTO numbers pin 1 as the anode, the opposite of KiCad's pad 1 = cathode. Placement doesn't go by numbers,
    though: in all three of JLC's footprints, the cathode is on the −x side, as ours is.
  - The CPL rotation equals KiCad's, so JLC's cathode lands on our cathode (within 0.039 mm).
  - The one oddity is JLC's pin-1 dot, which sits on the anode for the red and yellow parts. Hence the cheap check
    above.
- **Land patterns:** the EL357N, 1N4148W, header holes, L1 (identical to Sunlord's) and F1 (1 A, 63 V) all match
  their makers' drawings.
