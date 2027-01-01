# FT-1 wiring and gas details (issue 488)

This folder fills in the wiring and gas details that chapter 4 of the every-step video
([`video/every-step/ch4/`](../video/every-step/ch4/README.md)) shows as missing, for
[issue 488](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/488). Scripts generate every table and
drawing here; edit the scripts, not their outputs. Every number carries a label:
- **model:** read from the FT-1 model (`out/positions.json`), or computed by `fast_track.py` or `gas_calc.py`;
- **source:** a maker's document or a seller's page, cited where it's used;
- **estimate:** this design's judgment.

```
python desktop-lpbf/fast-track/wiring/make_wiring.py     # out/*.csv and out/tables.md (no CadQuery needed)
python desktop-lpbf/fast-track/wiring/make_drawings.py   # drawings/*.dxf, *.png and drawings/README.md (ezdxf, matplotlib)
python desktop-lpbf/fast-track/wiring/gas_calc.py        # out/gas-calc.md and .json
python desktop-lpbf/fast-track/wiring/bom_rows.py        # out/bom-rows.csv and .md; --append adds them to budget-35k/
python desktop-lpbf/fast-track/wiring/piston_supply.py   # out/piston-supply.md: the piston's driver on 24 V (decision 15)
python desktop-lpbf/fast-track/wiring/positions.py       # (with CadQuery, about 2.5 min) refreshes out/positions.json
```

## The answer, item by item

| Asked in issue 488 | Where | State |
|---|---|---|
| The cabinet's point-to-point wire list | [`out/wire-list.csv`](out/wire-list.csv): 221 wires, each with from, to, size, color, ferrule, length, function; [`out/tables.md`](out/tables.md) §6 | done |
| Terminal strips X1-X5 | [`out/terminals.csv`](out/terminals.csv); tables.md §1 | done |
| The station cable's core-by-core map | [`out/core-maps.csv`](out/core-maps.csv) (every multicore cable); tables.md §2 | done |
| The cables missing from the BOM: the O₂ instruments' power and signal, four valve cables, the scope's six signal cables, laser status, remote key, START, serial; each with route, length and gland | [`out/field-cables.csv`](out/field-cables.csv) (through a gland) and [`out/off-cabinet-cables.csv`](out/off-cabinet-cables.csv) (no gland: the scope's six, the serial link); tables.md §3; §3 below | done. Remote key and START ride in the laser status cable (cores 5-8). |
| Gland and locknut part numbers | §3.2 below | done; one backordered |
| The back panel's hole table | [`out/holes-back-panel.csv`](out/holes-back-panel.csv); [`drawings/back-panel`](drawings/README.md); the cabinet's gland holes in [`out/holes-cabinet-body.csv`](out/holes-cabinet-body.csv) | done |
| Drawings: the gas panel plate and its brackets, the stack-light plate, the door and lid switch mounts | [`drawings/README.md`](drawings/README.md): DXF and PNG, each with its hole table | done |
| A bench test for the switch mounts | [`BENCH-TESTS.md`](BENCH-TESTS.md) | done |
| A box relief valve and a flow-cap orifice; a box pressure gauge | [`GAS.md`](GAS.md) §2, §3, §6 | done: O'Keefe No. 81, a BYU-built pallet relief at 18.5 mbar, a Magnehelic 2010 |
| The purge diffuser and the door-top vent; a box pressure-decay test | GAS.md §4, §5, §7 | done |
| The main valve's re-plumbing between the regulator and the flowmeter | GAS.md §1 | settled: G-01 goes ahead of the meter |
| Does the drawn opto board (RS-485) match `io-list.csv`? | §2.2 below | `io-list.csv` was right; the drawn board was wrong |
| The 2015 laser's connector and interlock pins | §3.3 below | left open until it arrives |
| Room for an input per safety contact (PR 510) | §2.4 below | reserved |
| Room for the XY2-100 scan controller (issues 549, 551), the RTC4 as fallback | §3.8 below | done |
| Audit 6: regenerate the list before the cabinet is wired (PR 506 comment, Dec 30) | [`AUDIT6.md`](AUDIT6.md): each item's rows before and after, and the check that closes it | done; the audit's checks rerun on the new `out/` |
| The parts to buy, inside the $35,000 cap | [`out/bom-rows.md`](out/bom-rows.md); §5 below | $1,459 now, $641 later; the cap check passes |

## 1. Conventions

- **Designations** follow `ft_electrical`'s names (Q1-Q4, K1-K4, SSR1-2) and add:

  | Name | What |
  |---|---|
  | G1-G6 | the supplies |
  | A1 | the G9SE-201 |
  | A2 | the Pi node |
  | A3-A5 | the door's controllers |
  | KA1-KA8 | the Pi's output relays |
  | U1-U8 | the MOS output modules |
  | U10.1-U10.10 | the opto inputs (U10.10 now unused) |
  | U11 | the USB-RS485 adapter (the SOLOs' bus), on the door |
  | F1 | the heater bus's 20 A B-curve breaker (PR 500) |
  | F3-F6 | the small fuse terminals: the scan controller, the LED trigger, the room OX-6, the stack light |
  | D1, D2 | the ±15 V supplies' reverse diodes |
  | E1, E2 | the PE stud and the bond stud on the back panel |
  | X1-X5 | the terminal strips |
  | J1-J4 | the small junction boxes outside the cabinet (J4: the water string, at the flow switch) |
- **Wire numbers name the node.** Every conductor on one node carries the same number, with a suffix for each piece
  (`200-3`). The groups are:

  | Numbers | Group |
  |---|---|
  | 100s | mains |
  | PE | the earth bonds |
  | 200s | 24 V control, and the Pi's 5 V (205, 206) |
  | 210s | the door's controllers, through the hinge loop |
  | 300s | the safety chain (the G9SE) |
  | 400s | the heater bus |
  | 500s | the Pi's outputs |
  | 600s | the inputs |
  | 700s | analog and thermocouples |
  | 810s | reserved for the supervisor run |
  | 850s | the scan controller |
  | 900s | ±15 V |
- **Colors** follow NFPA 79 / UL 508A practice for US panels:

  | Color | Use |
  |---|---|
  | black | AC line |
  | white | AC neutral |
  | green/yellow | PE |
  | blue | +24 V DC |
  | white/blue | 0 V DC |
  | orange | the laser's own 24 V, live with the cabinet off |
  | violet | Pi logic |
  | red and black | the 5 V, ±15 V and heater pairs |
- **The cabinet frame** is `ft_electrical`'s: cab(u, v, w) maps to world (437 + w, -180 + u, 140 + v). u runs from the
  hinge side, v up from the bottom, w out from the back.
- **Spare cores** are not landed: each is left full length, insulated and coiled in the duct.

### 1.2 Wire sizes and the PSC stock

| Use | Size | Ferrule |
|---|---|---|
| Mains (MTW, 15 A branches) | 14 AWG | 2.5 mm² |
| The heater bus | 12 AWG; 10 AWG from G5 to F1 | 4 mm²; 6 mm² |
| The heater supply's bond and the machine's bonds (PE-1, `406-4`, PE-7 to PE-13) | 10 AWG green/yellow (the Jan 4 list's E1-PE) | 6 mm² |
| 24 V control | 18 AWG | 1.0 mm² |
| Pi logic | 22 AWG | 0.34 mm² |
| The Pi's 5 V feed | 16 AWG | 1.5 mm² |

The hookup wire comes from PSC stock at no cost (Dec 17 follow-up), so [`out/tables.md`](out/tables.md) §7 and
[`out/hookup-cuts.csv`](out/hookup-cuts.csv) give **cut lengths, not spools**: 116 m over 166 wires, 151 m with 20%
for routing (model + estimate). The biggest is 18 AWG blue: 45 m.

The budget's PSC rows (B0207-B0208, B0415-B0422) name these colors:
- 12 AWG black and red;
- 14 AWG black, green/yellow and white;
- 16 AWG black and red;
- 18 AWG blue and white/blue;
- 22 AWG in several colors.

The cut list also wants a few wires in other colors: 14 AWG blue, red, violet and white/blue; 18 AWG black,
orange, red and green/yellow. That's 18 wires, 16 m in all. If PSC's spools lack a color:
- cut the same size in a stocked color, and mark both ends with heat-shrink in the color the list names
  (estimate);
- but keep green/yellow insulation for PE. Cut the one 18 AWG green/yellow wire, the 0 V-to-PE bond, from the
  14 AWG green/yellow.

**Two conductors to a clamp at most.** Every terminal has two clamps, one each side. Where two conductors share a
clamp, crimp them into one twin ferrule. No terminal takes more than four conductors (checked over the wire list
and the core maps):
- **X2 (DC distribution):** the +24 V feeds spread over the bridged X2:1-4, and the 0 V returns over X2:5-8.
  The scan controller's 24 V and 0 V, and the opto board's input common, come from the top (panel side) of X3's
  bridged field groups (X3:34, X3:30, X3:26).
- **Mixed pairs:** at X4:19, 20 and 22, an 18 AWG panel wire shares a twin ferrule with a 20 AWG core. Use the
  2 × 1.0 mm² twin ferrule and pull-test a sample crimp first.
- **X1 (mains, open):** X1:4, 5, 7 and 8 each take a pair of 14 AWG wires (2 × 2.5 mm²). A 4 mm² (12 AWG) block
  usually takes twin ferrules only up to 2 × 1.5 mm² (estimate; check the X1 blocks' data). If the pair doesn't
  fit:
  - land the second supply's L at its branch breaker, if the breaker's terminal takes two conductors;
  - or fit 6 mm² blocks at those four positions. They are wider, and rail D has no room left (model), so
    something on rail D would have to move.

## 2. Devices in the cabinet

### 2.1 Supplies

The three Mean Well HDR supplies are Class II, with no FG terminal:
- G2 and G3 (HDR-150-15), the head's ±15 V;
- G4 (HDR-60-5), the Pi's 5 V.

So only G1 (SDR-240-24, 24 V) and G5 (HRP-600-24, the heaters) take a PE wire. X1:9 is the one PE star point for the
commons (EN 60204-1 9.4.3; audit 6 E1, E3):
- the control 0 V, X2:8 to X1:9 (`201-2`, 14 AWG);
- the head's 0 V, the ±15 V midpoint, X2:12 to X1:9 (`901-3`, 14 AWG; waits on decision 13), in a twin ferrule
  with `201-2`;
- the heater supply's −V, G5:−V to X1:9 (`406-4`, 10 AWG), on the terminal's other clamp. A heater shorted to its
  sheath now returns through the 10 AWG bonds, `PE-1` and `406-4`, not through the control 0 V. The old 18 AWG
  `406-3` (G5 −V to X2:7) is gone, and its number is not reused.

The Pi's ground and the instruments' 0 V (X3:39–41, the MCC 128's AGND) join the control 0 V by one wire, X3:39 to
X2:7 (`201-19`; audit 6 S1). Each HDR-150-15 has a 15SQ045-class Schottky across its output, cathode to +V (D1, D2;
E3). Set each to 15.90 V on the bench (audit 6 E3).

**The heater bus** is PR 500's (`install/power.md` §1; audit 6 E4): G5 +V in 10 AWG to F1 (a 20 A B-curve breaker),
one pole of K1 and of K2 a zone, the bus on each Crydom D1D20's terminal 2 (+) and the heaters on its terminal 1
(E14), and a 5 A fast fuse a heater in X3:1–4 and 9–12 (Phoenix UT 4-HESI, the Jan 4 list's E4-FUSE). Breakers
(Q1–Q4, F1) take bare stranded wire, no ferrules (E10); both zone leads go under F1's load clamp.

**Small fuses** (Phoenix UT 4-HESI with 5×20 mm fuses, the Jan 4 list's R6-FUSE and E5-FUSES): F3, 2 A fast, in the
scan controller's 24 V (rail B, at X4's end); F4, 0.5 A fast, ahead of the LED trigger's 5 V (`528-1`; rail A);
F5, 0.5 A slow, in the room OX-6's feed (rail C, after X3; or S-O2-SUPPLY's own supply, open); F6, 1 A slow, in the
stack light's yellow lead to 0 V (rail A; E17).

**The 10 AWG bonds** (audit 6 E8; the Jan 4 list's E1-PE): a second stud on the back panel (E2, M6) takes six bonds
and a link to the PE stud E1: the gantry frame (a serrated T-nut: the frame is anodized), the process box (a bond
bolt, and a braid across its hinge), the laser's earth stud, the chiller, the head's mount and the scan box (R6-EARTH,
about 1.4 m). They leave through a new M25 gland, `pe_bonds`. Their lengths are measured on the machine.

### 2.2 The Pi's inputs: the opto board

**What was wrong.** The drawn 16-channel opto board is an RS-485 Modbus module (eletechsup class). `io-list.csv` P-04
puts each input on its own Pi pin, read by `ftctl` as a GPIO. The io-list is right: the safety-related inputs
(SAFETY_OK, LID_CLOSED, LIMIT_OK) shouldn't depend on a polled bus. The board was the error.

**What FT-1 gets:** a BYU-built 12-input board (budget row W28, $35, estimate), in place of the drawn board on rail B.
- **Parts:** three Lite-On LTV-847 (4 channels each), a 4.7 kΩ 0.5 W input resistor, a 1N4148 and an LED per
  channel.
- **Wiring per channel:** IN+ and IN- take the field signal; the collector C goes to the GPIO and the emitter E to
  Pi GND.
- **Channel use:** nine channels are used (U10.1-U10.9); three are spare. SIGN_LIT (option #412) left the GPIO for
  the MCC 128's CH6 through a 33 kΩ / 10 kΩ divider (audit 6 E2; PR 669's `pinode.py`).
- **Pins:** GPIO 16 and 20 belong to the MCC 128 (reset and IRQ), so LASER_EMISSION is on GPIO 5 (X5:29) and
  LIMIT_OK on GPIO 6 (X5:31); X5:36 and X5:38 stay empty (audit 6 E2). `io-list.csv` P-01, P-03, P-04, L-12, T-08,
  S-17 and G-10 follow PR 669; `control/ftctl/hw/pinode.py` and `control/README.md`'s pin lines change on PR 669.

**Pull-ups.** Each GPIO gets a 10 kΩ pull-up to 3.3 V on X5's pads (0.33 mA). The Pi's own ~50 kΩ is too weak
against noise on a 0.3 m lead. GPIO 2 and 3 already have the Pi's 1.8 kΩ pull-ups, so they get none. The LTV-847
sinks 2.4 mA at its 50% minimum CTR with 4.9 mA in (source: Lite-On data sheet; the input current is an estimate),
far more than either pull-up needs.

**X5** is a BYU-built GPIO breakout on a printed DIN carrier in the Winford BRKG2X20-L-DIN's 91.4 mm slot. The Winford
itself is the `later` option (W33). [`BENCH-TESTS.md`](BENCH-TESTS.md) §3 checks each channel before it goes on the
rail. The upgrade path is ten Phoenix PLC-OSC modules (W34, later) or issue 552's Pi I/O HAT.

### 2.3 The MOS output modules

U1-U8 are Weidmüller MOS 5VTTL/24VDC 0,1A (8937920000). Each takes a GPIO on IN+, with Pi GND on IN- (bridged U1-U8),
and drives relay KA1-KA8's coil. Their 5 V side draws 9 mA each (source) from X2:15. **The terminal names** in the
wire list (IN+, IN-, 5V, OUT) are this design's: check them on the module before wiring.

### 2.4 Reserved inputs: one per safety contact (PR 510)

Wires 810-815 reserve the contacts that the supervisor run (PR 510) wants as separate inputs:
- X4:24, the beam-tube switch's NO (BEAM_TUBE_IN);
- X4:25, the E-stop's NO block (ESTOP_OK);
- X4:26, the key switch's KEY_ON;
- three spares.

No GPIO is left, so these need an input module. tables.md §2's last table ("With PR 510") lists what moves: an
8-input Modbus module on the door (U12), GPIO 2 and 3 freed for I2C, and the water flow switch moved into the cooling
relay's string. **KEY_ON is open:** the Schneider XB5AG21 takes three contact blocks, and all three are used
(station core 17).

## 3. Field cables

### 3.1 Reels and lengths

Each field cable's length is need = (route + the run inside the cabinet) × 1.05 + 300 mm, which is
`ft_electrical`'s rule. The routes are model way points (tables.md §3). The new multicores are cut from five reels,
all from AutomationDirect:

| Reel | Cables | Need, mm (model) | Bought, mm | Budget row |
|---|---|---|---|---|
| L602018-1, 18 × 20 AWG (Lapp OLFLEX 190) | station, lid, j1_trunk | 7,094 | 7,315 (24 ft) | W01 |
| A3092012-1, 12 × 20 AWG, shielded | laser_status, o2_room, ao3000, scan_status | 8,474 | 9,144 (30 ft) | W02 |
| H11131603-1, SJOOW 16/3 | valve_g01 to valve_g04 | 11,505 | 12,192 (40 ft) | W03 |
| A3092004-1, 4 × 20 AWG, shielded | water, the laser interlock | 4,366 | 6,096 | B0423 |
| H62023-1, 5 × 20 AWG | stack, scan_24v | 3,407 | 6,096 | B0424 |

**Measure each route on the machine before cutting.** The 18-core reel has only 221 mm to spare.

### 3.2 Glands and locknuts

All glands are Bimed polyamide (IP68) from AutomationDirect. Counts are from
[`out/holes-cabinet-body.csv`](out/holes-cabinet-body.csv):

| Thread | Holes (drawn + new) | Part | Clamping | Bought |
|---|---|---|---|---|
| M16 | 5 + 13 | BMSPX-21-W | 5-10 mm | 15 (B0384's 2 packs + W05). 12 holes are `now`; the 6 `later`, fallback and option holes wait for their cables |
| M20 | 5 + 6 | BMSPX-23-W | 10-14 mm | 10 (W04): the new multicores (11.4-12.4 mm OD) and the station's 18-core |
| M20 | (drawn) | BM-ENX-22-W | 6-12 mm | 7 (B0382): pm15, eth, mains and the heater block. **Backordered** at AutomationDirect |
| M25 | 1 | BM-ENX-23-W | 11-17 mm | 1 (B0383): the heater cable |
| M32 | 0 + 1 | (none) | | the layer camera's HDMI, later (MON1) |

- **Locknuts:** the BMSPX glands include their locknut (source: AutomationDirect's listing). For the BM-ENX glands,
  check the listing on arrival; if no locknut comes with them, use a polyamide M20 or M25 locknut.
- **Holes:** each hole is the thread's clearance: M16 16.5, M20 20.5, M25 25.5, M32 32.5 mm. Punch, deburr, and fit
  the locknut inside.
- **Switch entries:** each D4NS-4CF switch's M20 entry takes a BMSPX-23-W.

### 3.3 The laser: status, remote key, START, serial (pins open)

**`laser_status`** (12 cores, shielded) carries:
- cores 1-4: READY, power supply active, EMISSION and their common, to X4:17-20 and on to the opto inputs, the stack
  light and the station lamp;
- cores 5-6: the remote key, from the station's key switch;
- cores 7-8: the remote START, from the station's START button;
- cores 9-12: spare, coiled.

**The laser end stays open.** The core map gives the generic 24-pin YLR pin numbers as a guide only. The 2015 laser's
connector, pins and interlock wiring are read from its own manual when it arrives.

**The serial link** is an FTDI US232R USB-RS232 adapter (DB9 male) and a straight DB9 extension (W09). It runs from the
PC to the laser's RS-232, 57,600 8N1 (YLR class; check on arrival). It's bought now because IPG's external control
may need RS-232 commands.

### 3.4 Shields

Every shield lands at the cabinet end only, on the shield bar (bonded to X1:12 PE), through its gland. At the far end
it is cut back and not connected (`desktop-lpbf/electrical.md` §7).

### 3.5 Gas and O₂

- **Four valve cords** (SJOOW 16/3) run to X3:19-22:
  - G-01, the argon main, on its DIN plug;
  - G-02 and G-03, through J2, a 4 × 4 × 2 in. box on the gas panel's back;
  - G-04, the trace-cell isolation valve, through J3 at the valve.
- **The room OX-6 (G-07):** 12 cores. They carry its power, its 4-20 mA signal to the MCC 128 (CH2) and its alarm
  relay. Closed means O₂ OK, which permits the argon (K4).
- **The AO3000 trace analyzer (G-05):** 12 cores. They carry its power, its 4-20 mA signal (CH0) and its alarm contact:
  - core 5 is the contact's COM, from X3:36;
  - core 6 is the contact, to X4:27, the scan controller's O2_OK.

  The analyzer's alarm setting stays open until it arrives.
- **The exhaust OX-6 (G-06)** and its 4-core cable are `later`, with G6.

### 3.6 The LED drivers' trigger

The LEDD1B's trigger input is TTL, so relay KA7 switches +5 V from X2:15, not 24 V. The cable is `later`, with MON2
and MON3.

### 3.7 The Pi's power and the layer camera

- **The Pi's 5 V:** G4 (HDR-60-5) feeds the Pi through a USB-C power pigtail rated 5 A, on 16 AWG. A twin ferrule at
  G4 also feeds X2:15.
- **The layer camera (`later`, MON1):** its CSI-2 link runs over HDMI. The HDMI plug has to pass through the M32
  gland's body before the seal goes on.

### 3.8 The XY2-100 scan controller (issues 549, 551), the RTC4 as fallback

The scan path is moving to the lab's own Pico 2-based XY2-100 controller, which sits in a Hammond 1590D at P3 on the
bench. The cabinet leaves it room on X4:27-32, through two new glands on the cabinet's right side:

| X4 | Signal | To the controller |
|---|---|---|
| 27 | O2_OK: the AO3000's alarm contact (ao3000 core 6) | J4 IN1 |
| 28 | TRACE_SAMPLE: G-04's coil voltage (from X3:22) | J4 IN2 |
| 29 | SAFETY_OK (from A1 X1, about 5 mA more on that output; estimate) | J4 IN3 |
| 30 | the host's heartbeat, ≥ 20 Hz | J4 IN4 |
| 31 | +24 V (from X3:34, the bridged +24 V field group) | J1 +24 V |
| 32 | 0 V (from X3:30, the 0 V group's spare) | J1 0 V and J4 0V_F |

- **The cables:**
  - `scan_status`: 12 cores, shielded, M20 gland;
  - `scan_24v`: 5 cores from the stack light's reel, M16 gland.

  Both holes are in [`drawings/cabinet-right-side`](drawings/README.md).
- **The heartbeat's USB GPIO adapter** is issue 549's choice; it's open.
- **The RTC4 fallback stays drawn.** The `k3_stop` cable runs from K3 to the RTC4's /STOP (W36, later), along with the
  PC link (W31, later). They are needed only if the scan controller falls back to the RTC4.

### 3.9 The chiller (circuit C)

The TEYU CW-6000DN is `now`, on its own 120 V 20 A circuit (circuit C, on Facilities' work order with circuit A);
the building-water loop is `later`.
- **Power:** its own cord to circuit C's receptacle. It takes nothing from the cabinet.
- **Alarm:**
  - **Now:** the chiller's alarm output goes in series with the head's flow switch H-03, on the WATER_OK input
    (`water` core 2, X3:17).
  - **When the cooling run's relay string is built:** the alarm goes into that string
    ([`../cooling/README.md`](../cooling/README.md) §2.5), which opens the laser's interlock in hardware.
  - **To check on arrival:** the alarm output's contact type, rating and connector, from TEYU's manual. Until then
    it stays open.
  - **Where the series joint is made:** in J4, a small box at the flow switch (audit 6 C4; cooling-cold.md): +24 V
    on `water` core 1, the chiller's alarm contact (closed while healthy), a tap to the booster pump's power relay's
    control input, the flow switch, WATER_OK on `water` core 2. The relay's control return goes to 0 V on `water`
    core 3 (X3:30). A push button across the chiller's contact is C2's first cure. The wire list's 640 rows and
    cores.py `J4` give the three runs.
  - **The lead:** 2 cores off the 5-core reel's 2.7 m spare reach a chiller standing within about 2 m of the
    flow switch (estimate).
  - **Fail-safe:** the contact must be closed when the chiller is OK. If TEYU's output closes on alarm, it needs
    a relay to invert it, which the budget doesn't carry.

### 3.10 The stages' power: K8 on the E-stop (decision 15)

Sterling chose a contactor on Dec 31 (decision 15). It takes the stages' power off when the E-stop is pressed: the
recoater's 48 V on pole 1 and the screw piston's 24 V on pole 2. The Jan 4 list buys it (WEG CWB9-11-30C03, $41, with
one more DIB-C33 diode on line E12-SUPPRESS) and calls it K8 since Dec 31, as here: K3 is the RTC /STOP relay, and K4
to K7 are the argon permit, the door sign, the cooling string and the loop pump.

- **Which contact drives it: the E-stop's NC3**, the contact that already drops K1. The wire is taken at X4:10, before
  HEAT_EN (`310-2`, through the new fuse F7, 0.5 A slow), so only the E-stop drops K8, never the program. The E-stop
  is now the XW1E-BV404M-R (audit 8 B1). NC1 and NC2 feed the chain and NC4 feeds ESTOP_OK, so no contact is free.
  The lid doesn't drop K8: the lid stops the stages through the program (C-38), and dropping K8 would lose both stages'
  home each time the lid opens.
- **The contact's load:**
  - K1 is a CWBS18-33-30C03 (the Jan 4 list) and K8 a CWB9; both take 5.8 W at 24 VDC, with no inrush (WEG's catalog:
    "closing of the magnetic circuit 5.8 W").
  - So NC3 carries 0.48 A, each coil with its diode, plus STAGES_ON's 4.5 mA.
  - IDEC rates the XW's contacts at 1 A DC-13 at 30 V ([IDEC XW datasheet](https://www.farnell.com/datasheets/1913712.pdf)):
    48 % of the rating.
  - F7 (0.5 A slow) protects K8's branch and its cable; K1's branch is as before.
- **Where it goes:** in its own small box, the stages box, beside the Zaber PS14S (cores.py `box48`).
  - No rail in the cabinet has 45 mm: A has 3.5 mm free, B 0.8 and C 2.2 after F7 (§4.1).
  - The box also keeps the 48 V out of the cabinet: the PS14S is a brick on the bench, with its own cord to circuit B.
  - The box is a Bud PTR-28486-C, 308.5 × 200 × 130 mm, with an ABS body, a clear polycarbonate cover and its
    PTX-18486-P panel (the Jan 4 list's D15-K8-BOX, PR 685). About 250 mm of DIN rail (192 mm loaded) carries K8 (45 mm)
    with its DIB-C33 on the coil, G6 (52.5 mm), F8 and the feed-through terminals T1-T9 (DN-T12-A, 5.0 mm).
  - STAGES ON goes in the cover over the terminals, not over K8: K8 stands 99 mm off the panel, and the box is about
    125 mm deep.
- **The piston's voltage: 24 V (settled Dec 31).**
  - StepperOnline's CL42T(V4.1) manual (Rev. 4.1, sections 2.1 and 4.2) gives 18-50 VDC and recommends 24-48 VDC,
    leaving room for line swings and back-EMF. It adds: "If the motion speed requirement is low, it's better to use
    lower supply voltage to decrease noise, heating and improve reliability", and higher voltage "may also cause
    over-voltage protection or even drive damage". 48 V would leave 2 V for the back-EMF (the 2019 data sheet audit 7
    read gives 48 V as the maximum).
  - The piston steps at 5 mm/s (75 rpm on the 4 mm lead) and homes at 2 and 0.2 mm/s. On 24 V the CL42T keeps its full
    2.8 A peak up to about 410 rpm, 27 mm/s (estimate: [`out/piston-supply.md`](out/piston-supply.md), with the
    17HS19-2004S1's winding since the kit motor's data sheet returned 403). So the force is the same as on 48 V: about
    730 N at stall and 290 N usable, 4.7 times the worst T3 load. 48 V only helps above the corner, which the piston
    never reaches.
  - **The supply is G6, a Mean Well DDR-60L-24** DC-DC (18-75 V in, 24 V 2.5 A out, isolated) on the box's rail, fed
    from the PS14S's 48 V ahead of K8. It keeps the stepper's noise and back-EMF off the cabinet's 24 V (G1), takes no
    cabinet rail and no second cord. The PS14S then gives the recoater's 0.35 A and at most 1.4 A into G6: 1.75 A of
    its 3.75 A. Set G6's trimmer to 24.0 V.
  - **The fuse is F8, 2 A slow** (5 × 20 mm in a UT 4-HESI), between G6 and pole 2. The driver draws an estimated
    0.6-1.7 A at 24 V. G6 limits its own output at 2.6-3.4 A (constant current, Mean Well's data sheet), and that limit
    is what protects the 18 AWG cable. At 1.3-1.7 times its rating F8 may take a long time to open (IEC 60127-2 makes it
    open within 2 minutes only at 2.1 times), so it's a backup for a driver that fails short, not fast protection.
  - G6 draws about 20 A for a moment (typical inrush) when the PS14S comes on. K8 is open then, since it latches, so
    the recoater never sees the dip.
  - Issue 552's piston and hopper board ([`control/custom-pcbs`](../control/custom-pcbs/README.md), not built for FT-1
    now: FT-1 uses the Teensy board, C18-PISTON-BOARD) feeds both stages from one 48 V input, J5. If it is built, its
    CL42T path (F2, U13, J6) needs its own 24 V input from T5.
- **The wires** (cores.py `k8`, `box48` and `piston24`):
  - **Cabinet to the box:** the `k8` cable, Lapp OLFLEX 190 4 × 20 AWG (7.4 mm, AutomationDirect L602004-1), through
    a new M16 gland on the right side (row 270 in
    [`drawings/cabinet-right-side`](drawings/README.md)). Core 1 runs from F7's lower clamp to T7; core 2 from X3:29's
    0 V to T8 and K8 A2; core 3 is spare.
  - **The 48 V:** T1, the PS14S's +, goes to K8 pole 1 and G6's +Vin, and on from pole 1 through T2 to the recoater.
    The 0 V runs straight through T3-T4, and to G6's −Vin. The recoater's lead from T2-T4 to JB1 is the PS14S's own DC
    lead cut in two, if it is long enough; if not, two cores of the piston cable's 20 ft cut (about 3 m is left over).
    Check that JB1's gland takes it.
  - **The piston:** G6's +Vout goes through F8 and pole 2 to T5, then on core 1 of the new piston cable (Lapp OLFLEX
    190 4 × 18 AWG, 7.9 mm, AutomationDirect L601804-1; route not modeled: measure) to the CL42T's +VDC. G6's −Vout goes through T6 and core 2 to the CL42T's GND. G6 isolates
    this 0 V from the 48 V and from the control 0 V.
  - **Pole 3** is K8's seal-in, below.
- **F7** sits at rail C's right end after K2, with its own end cover, so K1 and K2 keep their 25.7 mm over X2. Beside F5
  it would have put K2's pole 2 3.1 mm over the DDR-30G-12. F7's lower clamp has 14.4 mm below it (model).
- **When the power drops** (the E-stop pressed, or the 24 V lost):
  - **The recoater (the used X-LSM150A, with its own controller)** stops when its driver's capacitors run down. Zaber
    warns that this delays the stop, and the DIB diode makes K8 open in about 50-70 ms instead of 8-12 (WEG: six times
    the opening time). So a fast move runs on a few millimeters.
  - **The piston** loses holding torque. Its moving weight (about 25 N, estimate) back-drives the 4 mm lead with about
    1.3 N·cm, less than the motor's detent torque (about 2 N·cm, estimate) plus the rod seals' breakout friction, so the
    platen most likely stays where it is. If it does sink, it goes down, away from the recoater and from fingers in the
    well, to the screw's bottom stop: at most 20 mm on the Ø40 bed and about 85 mm on the T3, with nothing under the
    carriage but its own cables, which have slack for the full travel. **No brake or extra stop is needed.**
  - Neither axis knows its position afterwards, so both are homed again before anything moves. The build itself is
    not lost (PR 689): the piston's scale is on the Teensy's own 3.3 V (io-list M-26) and keeps counting through
    the drop, so the home after it keeps the scale's zero and the plate comes back to the height its layers were
    spread at (`control/README.md` §17.1 and §17.4). With holds on the build is held and resumed; without them it
    ends and is taken up from its state file.
- **No restart by itself (Dec 31: fixed in the wiring).**
  - As first drawn, K8 picked up as soon as the E-stop was turned out. The piston's Teensy runs on USB, so a move it was
    making when the E-stop went in could carry on the moment its driver had power again. A power cycle clears the
    CL42T's own alarms (manual section 8), and whether an unpowered driver's ALM reads as an alarm depends on a setting
    nobody has checked yet (audit 7 C-36, L2).
  - **Now K8 latches.** Its coil is fed through STAGES ON, a blue momentary button in the box's lid (IDEC
    HW1B-M1F10-S, as the station's RESET), and held by its own pole 3 across the button. Turning the E-stop out leaves
    the stages off, and so do power-up and the return of a lost 24 V. With the E-stop pressed the button does nothing:
    its feed comes through NC3.
  - **The program is told.** K8's aux NO 13-14 switches the E-stop's 24 V to STAGES_ON (T9, piston cable core 3). The
    Teensy reads it on pin 8, a digital input (high: K8 in), through a 5.1 kΩ / 620 Ω divider (1 %) with 10 kΩ in
    series with the pin: 2.6 V at the pin, and 4.2 mA through the contact, which suits a contactor's silver contacts
    better than the 1 mA of the switches' dividers. The first values, 4.7 kΩ / 680 Ω, gave 3.0 V at 24.0 V but
    3.54 V with G1 turned up to 28 V, the top of its adjustment, on a pin that takes 3.3 V. These give 3.12 V at
    most there, and still read high down to 22.0 V (PR 689's `control/tests/test_input_dividers.py`, which changes
    HOME's and OT's dividers the same way: 24 kΩ / 3.0 kΩ). The 10 kΩ limits the current into the pin while the
    Teensy has no power and the cabinet's 24 V is on. When it falls, the Teensy stops its pulses, drops any move and clears homed, and ftctl marks both axes
    unhomed (PR 683's part: `PIN_STAGES` 8 in its `steppiston.ino`, read by ftctl's `hw/stepdir.py`).
  - **Starting again:** turn the E-stop out, press STAGES ON, home the recoater and then the piston, and start a new
    build. Until the Teensy runs PR 683's firmware, a move still queued in it would run when STAGES ON is pressed, so
    stop the program first.

### 3.11 PERMIT RESET at the station (decision 11)

Sterling's Dec 30 choice: the scan controller's PERMIT RESET goes in a small one-hole box beside the operator station
(`C05-STATION-RESET`), with an optocoupler in the controller's box (`R6-RESET-OPTO`) and a two-core cable between them
(`R6-RESET-CABLE`). The five-hole station keeps its five operators as drawn. cores.py `permit_reset` gives every
conductor:
- **Power from the station next door:** +24 V from the monitor contacts' common (station core 15, X4:22) and 0 V from
  the EMISSION lamp's return (station core 14, X4:20), by two short 0.5 mm² links through the boxes' facing knockouts.
  Neither is a tap on the safety chain (cores 1-4).
- **The button:** its NO switches the +24 V to its lamp (on the switched side, so a stuck contact or a wire on 24 V
  lights it) and to core 1 of R6-RESET-CABLE.
- **In the controller's box:** core 1 drives the optocoupler's LED through its 24 V resistor (a resistor across the
  LED, a reverse diode), core 2 returns to the reset box's 0 V, and the shield is grounded at this end only. The
  transistor goes across J9 (BTN_RC to GND), which round 6 leaves a bare 3.3 V header.
- Taking the power at the station is what lets two cores do: with the +24 V from the controller's box, the lamp would
  need a third.
- The cable's route isn't modeled (`off-cabinet-cables.csv`, `permit_reset`): measure from the station to the
  controller's box at P3.

## 4. Layout

### 4.1 The rails

The rails' free length after this design's changes (model):

| Rail | Free | What changed |
|---|---|---|
| A | 3.5 mm | F1 beside Q4; G1-G4 slide 18.7 mm right; F4 and F6 and an end cover at the right end; U11 off the rail (audit 6 E11) |
| B | 0.8 mm | after the Pi node: X5 (the BYU-built breakout, 91.4 mm), then X4 (32 positions on 16 Phoenix UTTB 2,5 double-level blocks at 5.2 mm, plus a 2.2 mm end plate), then F3 and its end cover |
| C | 2.2 mm | SSR1, SSR2, X3 (eight positions now fuse terminals, two end covers), F5 and its cover, K1, K2 (§4.2), then F7 (K8's coil, §3.10) and its cover |
| D | none | |

Nothing more fits on the back panel. U11 (the USB-RS485 adapter) goes on a short rail on the door under the SOLO
plate, and U12 (PR 510) beside it, as tables.md §2 says. The UT 4-HESI's 6.2 mm is from distributors' listings
(audit 6 E4): check it on the parts before the rails are cut.

### 4.2 F1, K1 and K2: clear of the heater supply (audit 6 E11)

F1 (105 mm tall) didn't fit on rail C over the side-mounted HRP-600-24, and K1's and K2's lower terminals were
11.6 mm above it. Now (model, with the positions in `make_wiring.py`):
- **F1** is on rail A beside Q4, like the breakers, 12 to 15 mm from the ducts. The 10 AWG lead from G5 to F1
  (`400-1`) is about 1.5 m along the ducts, longer than PR 500's 0.3 m. The audit's model puts 10 AWG at 71 to 87 °C
  in a duct at the supply's 28.4 to 36.5 A limit.
  - **Second opinion (Dec 31):** the length is acceptable. Nothing but the supply's own limit protects this run,
    whatever its length. A short anywhere along it holds the HRP-600-24 at 28-36.5 A until someone notices the heaters
    are off. F1 never sees it. Length doesn't change the wire's temperature, and 87 °C in a duct is under the
    insulation's rating.
  - **The correction:** that rating is 90 °C, not 105 °C. The Jan 4 list's lead was McMaster 9874T15, MTW, a 90 °C
    wire, so the duct case had 3 °C of margin.
  - **Fixed Dec 31 (PR 685):** the Jan 4 line (A8-A494-4-PR-500) now buys UL 1015, 105 °C, 600 V, 10 AWG from
    Digi-Key: 10 ft red (SAB 31671187) and 10 ft black (Prysmian C2107A.48.01). That's 18 °C of margin at 87 °C, so
    `400-1` stays in the duct as drawn. The 10 ft cut covers its 1.5 m.
- **K1 and K2** move to rail C's right end, over X2: 25.7 mm from their poles 1 and 2 down to X2's blocks. K2's
  pole 3, unused, sits 3.1 mm over the DDR-30G-12.
- **X3** moves left: its first 165 mm (about positions 1-30) are over the HRP-600, 24.6 mm above its case. The field
  cores come in from below there, so bend them before they are landed. The SSRs, whose terminals face the front,
  take the rest of the space over the HRP.
- **The CAD isn't updated:** the FT-1 model still draws the old rail C and U11 on rail B; these positions are the
  wire list's.

### 4.3 The back panel and the cabinet's walls

- **The back panel:** [`drawings/back-panel`](drawings/README.md) and
  [`out/holes-back-panel.csv`](out/holes-back-panel.csv) give all 44 holes from the panel's lower-left corner: 22
  rail screws, 16 duct screws, the heater supply's 4 side mounts, the PE stud E1 and the bond stud E2. Moving
  devices along their rails needs no new holes. U11's rail on the door takes two M4 holes, placed on assembly.
- **The gland holes** are in the bottom and right-side drawings and in
  [`out/holes-cabinet-body.csv`](out/holes-cabinet-body.csv).

## 5. What's bought, inside the cap

[`out/bom-rows.md`](out/bom-rows.md) lists 39 rows:

| Phase | Total | How it enters the budget |
|---|---|---|
| now | $1,458.74 | an added line (A42 to A68) or a same-part price overlay in [`../budget-35k/`](../budget-35k/README.md) |
| later | $640.80 | outside the cap |

The station and door switches come from in-stock sellers. The BYU-built opto board and pallet relief, Phoenix DIN
rails, and moving the PC link and the second plug lockout to `later` pay for most of the additions.

`bom-full/check.py --cap` passes:
- now: $34,306 against $35,000, $694 of headroom, after PR 294's branch was merged in on Dec 31 (PR 294's branch alone:
  $34,242). This check carries neither K8 nor its box. PR 294's Jan 4 list counts more than this check does: by its
  `shop/out/jan4-cap.md`, with K8's lines (PR 685), the plan is $1,323 to $2,769 over the cap, with the powder, gas and
  safety supplies outside it;
- the main needle valve takes $46 of the $50 the first pass left.

[`GAS.md`](GAS.md) §1 gives that valve's fallback: the regulator sets the T3's flow through the choked orifice.

## 6. Open

- **The 2015 laser:** its connector, pins, interlock wiring, serial settings and power entry are read from its manual
  on arrival.
- **CAD:** the FT-1 model still draws the RS-485 opto board, the FB3W-413Z box and two D4NS-2CF switches. This folder
  uses the BYU-built board, the FB3W-512Z box (for START) and three D4NS-4CF.
- **The S5 counts:** `bom-full`'s S5 line and `parts.csv` S5's counts still say two switches. The budget buys three.
- **X1's mains pairs:** check that the 14 AWG twin ferrules fit (§1.2).
- **Audit 6, still open here:** decision 13 (E3's midpoint bond, `901-3`) and decision 22 (this Pi board) by Jan 5;
  decisions 11 and 12 change rows later. S-O2-SUPPLY or F5. The UT 4-HESI's width. The 10 AWG bonds' lengths. The
  SOLO's and the CN708's thermocouple terminals. See [`AUDIT6.md`](AUDIT6.md).
- **K8 (§3.10):** drawn for both stages, with STAGES ON and STAGES_ON (Teensy pin 8). Open: the program's side of
  STAGES_ON (PR 683: written, not merged, its firmware not yet run on the Teensy), and the piston cable's and the `k8`
  cable's lengths, measured once the PS14S, the CL42T and the Teensy board have their places.
- **Contacts:** KEY_ON is open (§2.4). The AO3000's alarm setting and the chiller's alarm contact are checked on
  arrival.
- **B0382 is backordered:** the M20 6-12 mm glands. Order early, or use a second BMSPX-23-W pack where a cable is
  10 mm or more.
- **Owned by other threads:**
  - the scan controller's heartbeat adapter (issue 549);
  - the performance-level calculation (PR 500, issue 494); F1 is PR 500's 20 A B-curve breaker;
  - the transmitters (PR 517);
  - `ftctl` (PR 510).
- **Gas:** see GAS.md §8. Open there:
  - the O'Keefe part number;
  - the 40 psig relief's make;
  - the purge split, to be measured;
  - the box tap's position;
  - the panel's tube fittings.
