# Audit 6: the wire list regenerated before the cabinet is wired

Audit 6 (electrical and cooling, branch `claude/audit-ft1-dec26-electrical-cooling` at 007fd54,
`desktop-lpbf/fast-track/audit-dec26/electrical-cooling/`) asked for this list to be regenerated before the cabinet is
wired (Jan 5 to 7): README lines 132 to 146, `actions.csv`, `cooling-cold.md` lines 324 to 327. This page gives each
item's wire-list rows before and after, and the check that closes it.

- **Before:** this branch at 2837a3a.
- **After:** `make_wiring.py` and `cores.py` as committed here.
- **Checks:** audit 6's own `elec_wirelist_check.py`, `scanio_ground_graph.py` and `elec_conductor_protection.py`,
  unmodified. Their output on both lists is in [`out/audit6-checks/`](out/audit6-checks/) (`*-before.txt`,
  `*-after.txt`).
- **Wire numbers:** wires numbered before keep their numbers. A new wire on an old node takes the node's next free
  number. `406-3` and `630-1` are retired, not reused.

## Item by item

| Item (audit row) | Before | After | Closed by |
|---|---|---|---|
| 1. Heater bus (E4) | `400-1` G5:+V→F1:1 12 AWG; `401-1` F1:2→K1:1; `402-1` K1:2→K2:1; `403-1`, `403-2` K2:2→SSR1, SSR2 (both zones on pole 1); X3:1–4, 9–12 plain bridged terminals | `400-1` G5:+V→F1:1 **10 AWG**; `401-1` F1:2→K1:1 and `401-2` F1:2→K1:3 (bare under F1); zone 1: `402-1` K1:2→K2:1, `403-1` K2:2→SSR1:2; zone 2: `407-1` K1:4→K2:3, `408-1` K2:4→SSR2:2; X3:1–4, 9–12 UT 4-HESI fuse terminals, 5 A fast (the Jan 4 list's E4-FUSE) | Rows read against PR 500 `install/power.md` §1. `elec_conductor_protection.py`: the bus is 10 and 12 AWG only (see the next row) |
| 1. Heater supply's minus (E1) | `406-3` G5:−V→X2:7 18 AWG; `201-2` X2:8→X1:9 18 AWG; `PE-1` X1:3→PE stud 14 AWG | `406-3` dropped and retired; **`406-4` G5:−V→X1:9 10 AWG** green/yellow; `201-2` **14 AWG**; `PE-1` 10 AWG | `elec_wirelist_check.py`: `406-3` gone; commons bonded to PE: `201-2`, `406-4`, `901-3`. `scanio_ground_graph.py`: G5:−V reaches the control 0 V only through X1:9, so no heater fault returns through `201-2`. `elec_conductor_protection.py`: the 18 AWG heater-bus row (179 to 284 °C in free air, 295 to 472 °C in a duct) is gone; 10 AWG: 60 to 68 °C in free air, 71 to 87 °C in a duct |
| 2. SSR terminals (E14) | `403-1` K2:2→SSR1:1, `403-2` K2:2→SSR2:1 (the bus on terminal 1); `404-1` SSR1:2→X3:1, `405-1` SSR2:2→X3:9 | `403-1` K2:2→**SSR1:2**, `408-1` K2:4→**SSR2:2** (the bus on terminal 2, +); `404-1` **SSR1:1**→X3:1, `405-1` **SSR2:1**→X3:9 (the heaters on terminal 1) | The rows against Crydom's D1D20 terminals (1 −, 2 +, 3 +, 4 −). The lamp test is in [`BENCH-TESTS.md`](BENCH-TESTS.md) §6 |
| 3. Bonds (E8) | `PE-1` to `PE-6`, all inside the cabinet, 14 AWG | `PE-7` E1→E2 (a new M6 bond stud); `PE-8` to `PE-13`, 10 AWG: the gantry frame, the process box, the laser's earth stud, the chiller, the head's mount, the scan box (R6-EARTH); new M25 gland `pe_bonds`; hole E2 | Rows; the back panel drawing and `holes-back-panel.csv` (44 holes). Lengths are measured on the machine |
| 3. Instruments' 0 V (S1) | none: X3:39–41 reached only the MCC 128's AGND | **`201-19` X3:39→X2:7**, 18 AWG | `scanio_ground_graph.py`: the Pi's ground (G4:−V), X2:16, the MCC 128's AGND, X3:39 and X3:41 reach G1:−V, with and without U11. Before, all five were cut off |
| 3. The ±15 V midpoint (E3) | X2:11–12 tied to nothing: "midpoint bonded: False" | **`901-3` X2:12→X1:9**, 14 AWG (twin ferrule with `201-2`; waits on decision 13) | `elec_wirelist_check.py`: midpoint bonded: True. `scanio_ground_graph.py`: midpoint tied: True |
| 3. `pm15` and the diodes (E3) | `pm15` "(as drawn)", 3 × 1.5 mm²; no core map; no diodes | `pm15` named AutomationDirect A3092012-1; [`cores.py`](cores.py) `pm15`: cores 1–3 +15 V on pins 4, 5, 9; cores 4–6 0 V on pins 3, 7, 8; cores 7–9 −15 V on pins 1, 2, 6; the capacitor box at the head's end. `D1-1`, `D2-1`: 15SQ045-class diodes across G2 and G3, cathode to +V | `field-cables.csv` and `core-maps.csv` |
| 4. Pi pins (E2) | `623-1` opto 3→X5:36 (GPIO 16); `625-1` opto 5→X5:38 (GPIO 20); `PU-3`, `PU-5` on X5:36, X5:38; `610-1` X3:48→U10.10, `630-1` U10.10→X5:29 (GPIO 5, SIGN_LIT), `PU-8` | `623-1` →**X5:29 (GPIO 5)**; `625-1` →**X5:31 (GPIO 6)**; `PU-3` on X5:29, `PU-5` on X5:31; X5:36 and X5:38 empty; `610-1` X3:48→**MCC 128 CH6** (33 kΩ in series), `R-1` 10 kΩ CH6→AGND; `630-1`, `PU-8` gone. `control/io-list.csv` P-01, P-03, P-04, L-12, T-08, S-17, G-10 as on PR 669 | `elec_wirelist_check.py`: no HAT pin conflicts (before: `623-1`, `625-1`, `PU-3`, `PU-5`) |
| 5. Fuses (E5) | `200-20` X3:34→X4:31 with no fuse; `528-1` X2:15→KA7:11 with no fuse | `200-20` X3:34→**F3:1**, `852-1` F3:2→X4:31 (F3: 2 A fast, the Jan 4 list's R6-FUSE, on rail B at X4's end); `205-3` X2:15→F4:1, `528-1` **F4:2**→KA7:11 (F4: 0.5 A fast) | Rows. `elec_conductor_protection.py` still finds `528-1` for the LED trigger's loop |
| 5. Breaker terminals (E10) | a ferrule on every 12 and 14 AWG end, the breakers' included | the ferrule column says "none" for each end in Q1–Q4 or F1 (bare stranded wire) | `wire-list.csv`'s ferrule column |
| 6. Room O₂ monitor (E15, E16) | `o2_room` core 4 "alarm relay 1 COM", core 5 "alarm relay 1 NC"; the 4-20 mA loop on three wires; no fuse | core 4 **ALARM A** (X3:37), core 5 **ALARM B** (X3:45 → K4), "Arc = nC"; core 6 the loop's minus to X3:39; core 1 through **F5** (0.5 A slow, `200-21`) | `core-maps.csv`. E15's own check is measuring-sheet row A1 (pull the plug, K4 drops); [`BENCH-TESTS.md`](BENCH-TESTS.md) §4 |
| 6. Stack light (E17) | core 4 spare; core 5 "X4:20 (common)", yellow or gray | core 4 **gray** to +24 V (X3:34); core 5 **yellow** to 0 V through **F6** (1 A slow, `201-20` from G1:−V) | `core-maps.csv`; BENCH-TESTS §5 |
| 6. Thermocouples (E18) | one row a probe ("+" only, "yellow/red"); no core map | both legs a probe: `TC-P`, `TC-L`, `TC-B` + yellow, − red (US code); `TC0` to `TC3` + green, − white (IEC); cores.py `thermocouples` | Rows; the hand-warming check in BENCH-TESTS §6 |
| 7. Water string (C4) | `water` core 1 to the switch's C, core 2 from its NO, core 3 spare; the chiller's contact spliced at the switch; no relay tap, no 0 V return | J4 at the flow switch: `200-22` J4:1→the chiller's contact, `640-1` back to J4:2, `640-2` J4:2→the booster's power relay (control +), `201-21` its control − →J4:3 (`water` core 3 → X3:30), `640-3` J4:2→the switch's C; cores.py `J4` | Rows against `cooling-cold.md` lines 324 to 327 |
| 8. Layout (E11) | F1 on rail C over the HRP-600 (2.6 mm into it, 1.8 mm into the duct); K1's and K2's lower terminals 11.6 mm above it; U11 on rail A | F1 on rail A beside Q4; G1–G4 18.7 mm right; F4, F6 at rail A's end (3.5 mm free); F3 at rail B's end (0.8 mm free); rail C: SSR1, SSR2, X3, F5, K1, K2 (10.6 mm free). K1's and K2's poles 1 and 2: **25.7 mm** above X2. U11 on the door. The back panel: hole E2 added | `make_wiring.py` `LAYOUT` (README §4); [`drawings/back-panel`](drawings/README.md) |

## What the three checks still report

- **`201-2` and `400-1` are still in the size list.** The check gives `201-2` the heater supply's 36.5 A by its wire
  number (`elec_wirelist_check.py` line 120), because it was in the heater's fault loop. It no longer is: G5:−V has
  its own 10 AWG bond (`406-4`), and the ground graph shows no other path from it to the control 0 V. `400-1` is
  10 AWG against the supply's 36.5 A, and the check's size table allows 10 AWG 30 A. The same audit's thermal model
  (`elec_conductor_protection.py`, and electrical-cold.md E1) puts 10 AWG at 68 °C in free air and 87 °C in a duct
  at 36.5 A, under its 105 °C rating. Both rows are listed by the check's fixed inputs, not by a fault found on the
  new list.
  - **Second opinion, Dec 31 (PR 294's carry-through):** `201-2` is safe as drawn. G5:−V has its own 10 AWG bond
    (`406-4`), and the only supply whose fault current can reach `201-2` is G1 (SDR-240-24, 10 A, briefly 15 A). That
    is the 14 AWG mains branch's 15 A.
  - `400-1`: the length is fine, since only the supply's limit protects the run, whatever its length. But the 105 °C
    was wrong for the bought wire: MTW (McMaster 9874T15) is a 90 °C wire, so the duct case had 3 °C of margin. Fixed
    Dec 31: the Jan 4 list now buys UL 1015, 105 °C (PR 685; README §4.2).
- **`406-3`** is gone from all three outputs.
- **105 wires on the 24 V supply** are listed as smaller than the SDR-240-24 can feed (18 and 22 AWG against its
  10 A), against 101 before. New in the list: `200-21` (F5's feed), `201-19` (S1), `201-20` (F6), `852-1` (F3 to
  X4:31) and `219-1` (U11's 0 V, now an 18 AWG wire across the hinge); `630-1` left it. They follow the list's sizes
  (README §1.2: 18 AWG for 24 V control). The 5 V list gains `205-3` (F4's feed, 22 AWG).
- **Terminals with four conductors:** X1:12, X1:5, X1:8, X2:3, X2:6, X2:8, X4:19, X4:20, X4:22 as before. X2:12 is
  new (three `pm15` cores in one ferrule, plus `901-3`), and so is X3:39 (two cores in a twin ferrule below, two
  wires in a twin ferrule above). None takes more than two at a clamp. X5:1 is the pull-ups' bus (seven).
- **`407-1` and `408-1`** (zone 2's pieces) are not in `elec_conductor_protection.py`'s list of heater-bus nodes
  (400 to 406). They are 12 AWG like `402-1` and `403-1`, which it covers.

## Not done here

- **The Jan 4 list is unchanged** (E4-FUSE, E1-PE, E5-FUSES, R6-FUSE, C15-CAPS are on it). The end covers: X3 needs
  two (after X3:4 and X3:12), and rails A, B and C one each; check the count against the list.
- **PR 669's `control/ftctl/hw/pinode.py` and `control/README.md`** carry the pin change; this branch changes only
  `control/io-list.csv` (and `make_tables.py`) to match it. Until PR 669 merges, this branch's `pinode.py` still reads
  LASER_EMISSION on GPIO 16, LIMIT_OK on 20 and SIGN_LIT on 5: don't run `ftctl` from this branch on the wired
  cabinet.
- **Decision 13** (E3's midpoint bond, `901-3`) and **decision 22** (this Pi board) are due Jan 4 and Jan 5.
  Decisions 11 and 12 change rows later.
- **S-O2-SUPPLY:** if the room monitor gets its own Class 2 supply, F5 comes out and core 1 moves to it.
- **To check on the parts:** the UT 4-HESI's width (6.2 mm, from distributors' listings: rail B has 0.8 mm left); the
  SOLO's and the CN708's thermocouple terminals; the HDR-150's second +V and −V screws for D1 and D2, and the SDR-240's second −V screw for F6; the 10 AWG
  bonds' lengths; whether the `pe_bonds` gland's insert takes six 10 AWG wires.
- **The CAD** still draws the old rail C and U11 on rail B. The positions here are the wire list's.
