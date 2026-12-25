# Adversarial pass 1 (13:06 to 13:36 UTC, Dec 25)

A fresh helper that had not built round 4 was asked to prove it wrong. It reviewed the round 4 board of 13:03 UTC
(sha256 `87efe0de…`, commit `59978016`), re-checked the board of 13:28 UTC (`dee7a5f9…`, commit `86b8ba46`), and
the item 6 variant built in scratch. Ratings follow `../../ROUNDS.md`. Everything is simulated, calculated or
measured on the board files, as each line says; nothing was measured on a board.

## What was done about each finding

| Finding | Rated | What was done |
|---|---|---|
| Seven part references 2.2 to 4.4 mm from their own parts, beside another part (found by its silkscreen read of the 13:03 board; listed under "attacked" below because it was fixed before the report) | should-fix | Fixed in `86b8ba46`: `layout/silk.py` keeps every part's reference within 1.0 mm of its own part. It re-checked the 13:28 board |
| 1. Item 6: a held RESET input sets the latch by itself after a dip of the field 24 V | must-fix if item 6 is kept | Item 6 is not kept. The circuit simulations found the same with their own deck (`../circuit-checks/README.md`), and I reran `pass1/race.py` and got the table below |
| 2. Item 6: a 5-pin plug one position over | should-fix if kept | Does not arise: J4 stays a 5-pin |
| 3. Item 6: the box cutout | should-fix if kept | Does not arise: J4 stays a 5-pin |
| 4. Item 6: BTN_RC's track | later | Does not arise |
| 5. J3's pin number "2" 0.47 mm from TP43's pad, with "AOUT" at 0.34 mm | later | Left: the name is the nearer text, and the build notes it |
| 5. `checks/TABLE.md` still showing 11 of 24 test-point names | later | The table is rewritten from the final board's run |
| 5. The optocoupler's 10 kV/µs is specified at 350 Ω and the board has 1 kΩ | later | Open, in `../../ROUNDS.md` |

One thing about how the pass ran: it split itself into two more helpers for nine minutes (data sheets, silkscreen),
which broke this job's limit of two helpers at a time. I stopped those two, kept their notes, and it finished
their parts itself.

## Its report

**Round 4 review: nothing must-fix or should-fix on the items 1 to 5 board; three reasons to drop item 6 as built**

Reviewed the 13:03 UTC board (sha256 `87efe0de…`) and re-checked the 13:28 one (`dee7a5f9…`). They differ only in silkscreen text positions; copper, nets, parts, zones, rule areas and drills are identical. The coordinator stopped my two helper forks at 13:18; I finished their slices from their saved notes and re-read the key data sheet pages myself.

## (a) Findings

**1. Item 6: a held RESET input sets the latch by itself after a dip of the field 24 V. Must-fix if item 6 is kept.**
- **Where:** variant `design.py` lines 400-415 (U45, C80) and 464-476 (U56, R63, C64); U45 at (142.25, 63.0).
- **Mechanism:** U56 clocks on BTN's rising edge with D = PERMITS_OK. With terminal 6 held at 24 V (welded button, bridged wire), a dip releases U45 and its return makes a new edge. IN1 and IN2 have no capacitor, so the permits are back first.
- **Evidence (simulated):** `python3 pass1/race.py` (ngspice; values from `design.py`, stand-in LED and optocoupler models).

  | Case | Permits back | Clock edge | Result |
  |---|---|---|---|
  | 20 ms dip, 50 µs return | 13 µs | 763 µs | latch sets |
  | 10 ms ramp return | 1.57 ms | 4.17 ms | latch sets |
  | 3 ms / 1.5 ms dips | 13 µs | 447 / 303 µs | latch sets |
  | Schmitt threshold 0.7 to 1.5 V, transfer ratio 0.5 to 3 | 10 to 16 µs | 703 to 839 µs | latch sets |
  | C80 removed | 13 µs | 92 µs | latch sets (C64 alone orders it) |
  | 0.5 ms dip | 13 µs | none | stays clear |

- **Conditions:** the O2 relay contact and valve sense return with the 24 V, and the host heartbeat stays alive (IN4 is fed from the USB adapter).
- **Why it matters:** the system review's point g ("held on through a permit drop, it does not set it again") holds for SW2 and J9, where BTN stays high, but not here.
- **Change:** drop item 6 and keep J9. If kept, delay U56's D (not /CLR) by 10 ms or more through a Schmitt buffer, and test point g with a supply dip.

**2. Item 6: a 5-pin plug one position over. Should-fix if kept.**
- **Where:** `design.py` lines 372-399. Plug pins 1 to 5 land on header pins 2 to 6: SAFETY_OK's 24 V on FIN4 (R44 470 Ω, the "5 V max" input), the heartbeat pin on 0V_F, field 0 V on FIN5.
- **Evidence (calculated):** (24 − 1.2) / 470 ≈ 48 mA through U44's LED and into the adapter's pin; 1.1 W in R44 (1206). This assumes the adapter pin is low and shares field 0 V.
- **Not verified by me:** that the plug physically enters offset; that comes from the system review's point h.
- **Change:** a coded header and plug, or retire every 5-pin plug.

**3. Item 6: the box cutout. Should-fix if kept.**
- **Where:** `enclosure/scan_enclosure.py` lines 101-103 and 343 still model a 5-pin J4.
- **Evidence:** cutout 22.4 mm, x 117.3 to 139.7 (calculated). The variant's 6-pin body is x 116.325 to 140.675 (measured, F.Fab), about 1 mm too wide each side. A re-cut leaves 1.7 mm of wall to J1's cutout, against 3.7 mm now (calculated).

**4. Item 6: BTN_RC track. Later.**
- BTN_RC grows to 135 mm (measured: 98.9 mm on B.Cu), with C64 at the SW2 end, 28 mm past U53 pin 3.
- It runs 16.1 mm at 0.152 mm from NFAULT, and beside the +24V track on In2 at x 146.6.
- I could not get a false clock out of this: it needs roughly −1.7 V at U53 (calculated).

**5. Items 1 to 5: later only.**
- J3's pin number "2" (pin 2 is GND_L) stands 0.47 mm from TP43's AOUT pad; "AOUT" is at 0.34 mm (measured).
- `checks/TABLE.md` (12:48) still reports 11 of 24 test-point names; the board has 24 of 24.
- The 10 kV/µs figure is specified at RL = 350 Ω; the board uses 1 kΩ (R31, R32).

## (b) Attacked, could not break

- **Zip is this board:** replotted with `export.py`'s exact `kicad-cli` arguments; 16 of 16 files identical apart from date lines, for both the 13:03 and 13:28 pairs. `SHA256SUMS` all OK; same 16 file names as rev A's zip.
- **BOM and placement file:** 190 fitted parts, once each in both; C79 and the 8 other unfitted parts absent; no C16360 or C16496; C8545 only at Q1. Values, footprints and part numbers equal the board's fields, and every `design.py` pin net equals the board's pad net.
- **Start board to round 4** (`pass1/dump_board.py` on each board, then `pass1/diff_board.py`): only C79 with one GATE_OUT piece, one GND_L piece and one GND_L via; XY_SYNC's jog; pour cut-outs at MH1 to MH4; Q2, R8, R9, U20, U21 values; part-number fields; silkscreen. The 15 rule areas, outline and drill tools are identical (one more 0.3 mm hit).
- **Mounting pads (measured):** pour 1.000 mm away on F.Cu and B.Cu, 0.500 mm on In1 and In2, at all four. XY_SYNC is 1.100 mm from MH4 (was 0.327); nearest other copper is XY_Y on In2 at 0.596 mm. The In1 plane is continuous under the jog, which gained no neighbor within 1.1 mm.
- **U20, U21** (Lite-On 6N137-L series, DS70-2008-0035 rev. E):
  - Page 1 pinout is 1 NC, 2 anode, 3 cathode, 4 NC, 5 GND, 6 VO, 7 VE (high enables), 8 VCC, which matches the nets.
  - Recommended RL is 330 Ω to 4 kΩ; on-current 5 to 15 mA; threshold 5 mA max; VF 1.38 / 1.70 V. That gives 7 to 14 mA here (calculated).
  - CMH and CML are 10 kV/µs minimum at VCM 1000 V.
  - Placement rotation 180 puts JLCPCB's pin 1 on pad 1 within 0.22 mm; rotation 0 would be 12 mm off.
- **Q2** (Nexperia BSS138P rev. 1): 1 gate, 2 source, 3 drain; threshold 0.9 / 1.2 / 1.5 V at 250 µA.
- **U50** (TI DBV): 1 A, 2 B, 3 GND, 4 Y, 5 VCC.
- **Printed names against nets:** J1 (1 +24V, 2 GND), J3 legend and numerals, J4 (IN1 to IN4, 0V, "5 V max" over pin 4), J9 ("RESET 1" at BTN_RC), SW2. The 13:03 board's stray reference texts (R68, R34, C69, C49, D8, D20) are back beside their parts at 13:28.
- **C79:** at (88.5, 89.9), GATE_OUT to GND_L, marked not fitted, 4.5 mm from J3 pin 1, clear of J3's body.
- **R8, R9:** 0.70 mA each (calculated).
- **Variant barriers:** rule areas and zones identical to round 4; smallest FIELD to LOGIC copper is 4.3 mm, U45's own pads, the same as U44 (measured).

## (c) Not reached

- ERC and DRC reruns, the gate and power-up simulations, JLCDFM, a fresh stock read.
- The variant's order files.
- A line-by-line comparison of Everlight's data sheet with Lite-On's.
- All of `part-checks/REPORT.md` and `checks/README.md`.
- Texts under bodies beyond the fork's audit, which found only via-hole touches under 5 % of ink.

Scripts are in `pass1/` (`race.py`, `dump_board.py`, `diff_board.py`, `mh_clear.py`, `v6_geom.py`, `sync_nb.py`, `tp_all.py`, `tp_near.py`, `reftext.py`, `silk_audit.py`); each takes its board or dump files as arguments. The data sheets it read (Lite-On 6N137-L series, Nexperia BSS138P) are not copied here. It changed nothing in the repository.
