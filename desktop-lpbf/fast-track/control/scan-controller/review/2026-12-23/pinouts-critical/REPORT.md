# Pinouts, critical parts: each footprint and pin against the data sheet of the maker JLC will place

**No stop-ship problem.** Every pin of every part below matches the pin table of the maker JLC will actually place,
including the substitutes the design didn't assume: RLT (PS1), EVISUN (PS2), UMW (U22), MDD and JSCJ (diodes). The
findings below need a check on the first board or a change in the next revision.

Labels: **[meas]** measured from the released Gerbers, drill file and CPL (zip sha256 checked); **[ds]** the maker's
data sheet; **[est]** an estimate.

Inputs:
- the scripts are in `scripts/` and their outputs in `out/`;
- `out/lcsc_records_*.json` holds the exact LCSC data sheet URLs, so "LCSC ds Cxxx" below means that part's data
  sheet as linked there.

## Fix by hand, or check at bring-up

1. **J2 (DB-25) sits back from the board edge.**
   - [meas] The pin row nearest the edge is 9.26 mm from it.
   - [ds] CONNFLY puts the flange's front face 8.10 mm from that row, with the D-shell 5.9 mm beyond it (LCSC ds
     C77838 p. 1, side view). JLC's own footprint agrees: 8.08 mm.
   - The KiCad footprint used assumes 10.30 mm. So the real flange lands **1.16 mm inside the board edge** [est],
     and the shell still sticks out 4.74 mm.
   - **Check:** a cable hood taller than the 12.5 mm flange may hit the board edge before it fully mates. Try the
     real cable on board 1.
   - Filing the edge back isn't an option: there is copper on all four layers in that strip [meas].
   - **The lead reviewer checked the same drawing:** CONNFLY's side view gives 8.10, 9.52 and 10.94 mm from the
     flange face to the near pin row, the board locks and the far row.
   - **This matters most for the enclosure.** Its model rests the flange on the wall (`../../../enclosure/README.md`),
     which needs about a 2.2 mm spacer with the real part. The part's code (`…FNAKT74…`) also means it ships with
     4.80 mm hex jack screws in front of the flange.
2. **J1, J3 and J4 holes are smaller than KEFA asks for.**
   - [meas] J1 is drilled 1.4 mm, and J3 and J4 1.2 mm.
   - [ds] KEFA asks for Ø1.60 +0.10/−0 mm (KF2EDGR-5.08) and Ø1.40 +0.10/−0 mm (KF2EDGR-3.81) (LCSC ds C441204 and
     C441184, p. 1; the lead reviewer read both drawings).
   - The pins are 1.00 mm and 0.80 mm. The board's holes are Phoenix's recommended sizes for the same pins, so the
     headers should fit, but J1 may be tight.
   - **Check:** all three sit flush.
3. **A1's USB test points.**
   - [meas] The isolated pads under the Pico's USB D− and D+ test points carry paste and are only 0.5 mm apart.
   - **If the Pico won't enumerate,** suspect a solder bridge under the module.
4. **Isolated supplies.**
   - PS1 (RLT) recommends about 10 µF on its output. The board has 10 µF there plus 22 µF behind U30.
   - U30's 22 µF output capacitor is an MLCC, where AMS specifies tantalum (ds1117.pdf p. 5).
   - **At bring-up,** scope `+5V_H` and `+3V3_H` for a clean start and no oscillation.

## Next revision

- **J2:** use the `EdgePinOffset7.70mm_…_MountingHolesOffset9.12mm` footprint. It has the same hole pattern and
  matches CONNFLY's 8.10 mm.
- **J1, J3, J4:** drill 1.6 and 1.4 mm.
- **A1's vias in pads:** 32 of the Pico's 40 pads have an open 0.3 mm via in them, tented underneath, so solder
  can wick or void [meas]. This is board-wide; see `../netlist/REPORT.md`.
- **U22's heat:** this check's own estimate is 0.2-0.37 W [est] against a 0.4 W SOT-89 rating [ds] (UMW ds p. 2).
  The repo's thermal model, which the summary README uses, gives 0.31-0.41 W [est] (`../bom/REPORT.md`). Either
  way it is at its rating. Its thermal shutdown fails safe: `+5V_L` drops and the gate and analog outputs go to 0.
- **Firmware:** `XY_STATUS` reads high both when the head side is unpowered and when the cable is unplugged
  (CA-IS3722**H**, ds p. 18). Don't treat high as "head OK". The hardware laser gate doesn't use this signal.

## Checked OK

- **The laser gate fails safe:**
  - If the MCU side is dead, the opto LEDs are off and the UCC27517's output is low.
  - The driver also goes low if either of its inputs floats (ds p. 4).
  - Q1 clamps the analog output to 0 V.
  - U23 (the L version) drives the DAC lines low, and `LASER_PG` reads low when the laser side is unpowered.
- **Isolators and optos:**
  - Both enables on U23 are tied high, and U31's pin 7 is a true no-connect.
  - The NC pins on the optos (1, 4) and the op-amp (1, 5, 8) have no internal connection.
- **LM5164 (U1):**
  - PGOOD is left open, and the exposed pad goes to `GND`.
  - The footprint's exposed pad, 2.41 × 3.1 mm, matches TI's maximum (p. 33).
- **Voltage ratings against what each part sees:**

| Part | Rating [ds] | Sees |
|---|---|---|
| LM5164 VIN and EN | 100 V | up to D2's 93.6 V clamp at 6.4 A |
| 78L05 | 35 V | `+12V_L` |
| AMS1117 | 15 V | `+5V_H` |
| UCC27517 | 20 V | `+12V_L` |
| OPA197 | 36 V | `+12V_L` |
| DAC8551, REF3025 | 5.5 V | `+5V_L` |
| 6N137 | 7 V | `+5V_L` |

- **A1:**
  - LCSC C41407547 is the bare castellated Pico 2 on tape and reel (product image checked).
  - JLC's footprint at the CPL's 180° puts pin 1 on our pad 1. The CPL's 0.31 mm offset equals JLC's origin offset.
  - Under the Pico's TP1-TP6, its USB-shell pads and its SWD pads, our board has copper islands with no net, paste,
    0.3 mm clearance and no vias [meas]. TP6 (BOOTSEL) is not grounded.
  - The Pico 2's extra TP7 (1.1 V) sits over solder mask.
  - The paste is 163 % of the pad area, as Raspberry Pi asks.
- **PS1 and PS2:**
  - Pitch 2.54 mm; 1.0 mm holes for 0.5 × 0.3 mm pins.
  - The pins sit 0.9 mm from the marking face, with the body on the correct side.
  - CPL rotation 270 is right, and the output capacitance is within the makers' limits.
- **J2:** pin 1 is top right seen from the mating face, the standard for a socket and the same as JLC's footprint.
  The board locks are 47.10 mm apart, against CONNFLY's 47.04 ± 0.2.
- **Diodes:** all five JLC footprints put the cathode bar on pad 1, as KiCad does.

## Per part

| Part | Maker and MPN | Data sheet, page | Verdict |
|---|---|---|---|
| A1 | Raspberry Pi Pico 2 SC1631 | https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf pp. 8-11 | OK |
| PS1 | **RLT** B0505S-1WR3 | LCSC ds C512048 p. 3 (p. 2: 1000 VDC isolation, already in the spec) | OK |
| PS2 | **EVISUN** B0512S-1WR3 | LCSC ds C7465188 p. 4 | OK |
| U22 | **UMW** 78L05 (1 OUT, 2 GND/tab, 3 IN) | LCSC ds C347258 p. 1 | OK |
| U23, U31 | Chipanalog CA-IS3741LW, CA-IS3740HW | LCSC ds C428891 p. 4 Table 6-1, p. 18 | OK |
| U32 | Chipanalog CA-IS3722HS | LCSC ds C428879 p. 5 Fig. 6-2 | OK |
| J2 | CONNFLY DS1037-25FNAKT74-0CC | LCSC ds C77838 p. 1 | pinout OK; offset above |
| U1 | TI LM5164DDAR | LCSC ds C477928 pp. 3-4, 33 | OK |
| U30 | AMS AMS1117-3.3 | http://www.advanced-monolithic.com/pdf/ds1117.pdf p. 1 | OK |
| U20, U21 | Everlight 6N137S(TA) | https://www.everlighteurope.com/custom/files/datasheets/DPC-0000120.pdf pp. 1, 11-12 | OK |
| U24, U25, U26, U27 | TI DAC8551 p. 3, REF3025 p. 1, OPA197 p. 4, UCC27517 pp. 4-5 (LCSC ds) | | OK |
| D1, D2, D3, D10, D11 | MDD SS210 p. 1; Diodes SMBJ58A-13-F p. 3; JSCJ B5819W SL p. 1; MDD SMAJ12A/15A p. 2 | | OK |
| J1, J3, J4 | KEFA KF2EDGR-5.08-2P, KF2EDGR-3.81-4P/5P | LCSC ds p. 1 | OK; holes above |
