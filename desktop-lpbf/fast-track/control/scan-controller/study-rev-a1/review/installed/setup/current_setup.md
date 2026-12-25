# FT-1 scan controller as installed: the setup the current documents describe (issue 551)

A read-only survey, 2026-12-25. It answers one question: are the assumptions the Dec 17 simulations made about where
and how the board is installed still true, given the current FT-1 CAD, electrical plan and parts list?

**Short answer.** The CAD has not changed since the simulations: `ft_electrical.py` last changed on 2026-12-12
(`35e3aa18`) and `ft_model.py` on 2026-12-17 (`755ca3e0`, the commit the fields geometry was taken from,
`SC/sim/fields/README.md:84-85`). What changed is the plan around the CAD: the wiring branch (Dec 18), the purchases
(Dec 18-22), the Dec 19 review of them and the Dec 19 cooling pick. Position P3 itself still holds, as long as no PC
is bought. The cable, shield, gland and grounding assumptions do not: the documents disagree in thirteen places, nine
of them about the box's own cables (section 4), and the plan now has a second 0 V-PE bond, three parallel 0 V/PE
conductors between the cabinet and the box, an undecided earth for the head's supply, and a laser whose signal commons
are unknown (section 5). The chiller the fields model used is no longer the pick, and a stepper drive with an outside
motor cable has joined the machine (sections 2 and 7).

**Conventions.**
- `SC/` = `desktop-lpbf/fast-track/control/scan-controller/`; `FT/` = `desktop-lpbf/fast-track/`.
- `WB:` = the wiring plan, read with `git show origin/claude/ft1-wiring-gas-20261217:desktop-lpbf/fast-track/wiring/<path>`
  (last commit `2837a3a2`, 2026-12-18). It is not in this checkout.
- "rubber-duck" = `FT/shop/rubber-duck-dec18.md`. "REPORT" = `SC/review/2026-12-23/machine-fit/REPORT.md`.
- **inferred** marks anything worked out here and not written in a file. **not stated** means the files read are
  silent. Distances marked "computed" are bounding-box gaps between the P3 box
  (`SC/sim/fields/out/placement.json:122-129`) and the part's box in `SC/sim/fields/out/ft1_layout.json` (line given
  is the part's `name` line); they are inferred, not quoted.
- World frame: mm, origin at the powder plane's center, +x the recoat direction, +y to the back, +z up; the bench top
  is z = −272.6 (`SC/sim/fields/README.md:87-88`).

## 1. The electrical cabinet

| | What the files say | Source |
|---|---|---|
| Make and model | Saginaw SCE-24H2408LP, 24 × 24 × 8 in., NEMA 4/12 carbon steel, 14 ga (t = 1.905 mm), with an SCE-24P24 back panel; the door has a gasket | `desktop-lpbf/cad/vendor/electronics/catalog.py:20-26`; `FT/parts.csv:43` |
| Where it stands | On its own T-slot stand at the bench's right end, door facing +x, above the PC. Back face at x = 437; hinge-side edge at y = −180 (it spans y −180 to 429.6); bottom at z = 140 | `FT/cad/ft_electrical.py:76-77, 83-85` |
| Cabinet frame | cab(u, v, w) → world (437 + w, −180 + u, 140 + v); u from the hinge side, v up, w out from the back | `FT/cad/ft_electrical.py:108-110`; `WB:README.md:86-87` |
| Inside | x 437-640, y −180-430, z 140-750 | `SC/sim/fields/README.md:88` |
| Stand | Two 30 mm uprights behind the back face, plus a braced table: two front legs at x 615, y −243 and 415, a cross-bar under the front edge, side rails; foot plates bolted to the bench | `FT/cad/ft_electrical.py:88, 90-98`; `FT/parts.csv:44` |
| Vents and fans | None. The temperature estimate is written "with no fan"; the box is NEMA 4/12 with a gasketed door; the glands are IP68 polyamide. The HRP-600-24 has its own fan, which only stirs the air inside | `FT/cad/ft_electrical.py:1206-1207`; `catalog.py:20, 26`; `WB:README.md:205`; rubber-duck:1613 |
| Status | The cabinet and most of its contents are on the Jan 4 list; wired Jan 5-8 in the plan | rubber-duck:1682 |

**The temperature-rise estimate.** `+20.4 K` and `+11.6 K` are `cabinet_dT_K` and `held_dT_K` in
`FT/cad/out/electrical.json:1190, 1193`. They come from `power_budget()` in `FT/cad/ft_electrical.py:1070-1112`:

- ΔT = heat / (K_STEEL × CAB_AREA), with K_STEEL = 5.5 W/m²K "IEC 60890's usual figure" for painted steel
  (`ft_electrical.py:1064`) and CAB_AREA = the six faces of a 24 × 24 × 8 in. box, 1.239 m² (`ft_electrical.py:1063`;
  the value is inferred arithmetic). 139 W → +20.4 K; 79 W → +11.6 K (`electrical.json:1189-1193`).
- Each supply's loss is n × (P_out/η − P_out) at the load (`ft_electrical.py:1083-1092`).
- "Other" is 33.4 W: 2 SSRs × 3.2 W, 12 W for contactor coils and relays, 10 W for the Pi, 5 W for breakers and
  terminals (`ft_electrical.py:1095-1096`; `electrical.json:1191`).
- The held case takes the heaters down from 400 W to 86.8 W (`ft_electrical.py:1054, 1100-1106`;
  `electrical.json:1194`).
- **The "23.6 °C room" is not in `electrical.json`.** It is 44 − 20.4, written in `SC/sim/thermal/README.md:105-106`.
  The file gives only the rise. The Dec 19 review reads the same rise as "about 45 °C inside in a 25 °C room at
  warm-up" (rubber-duck:1649-1650).

| Heat source in the estimate | W | Line | Matches what is bought or planned? |
|---|---:|---|---|
| HRP-600-24, 16.67 A, η 0.85 | 70.6 | `electrical.json:1145-1151`; `ft_electrical.py:1025` | Model matches: bought (`FT/budget-35k/bought.csv:11`). `FT/control/power-budget.csv:5` uses 88 %, which would give about 55 W (inferred) |
| 2 × HDR-150-15, each at the head's 6 A peak, η 0.89 | 22.2 | `electrical.json:1084-1090`; `ft_electrical.py:1027, 1045` | Model matches: pending, no order e-mail through Dec 22 (`bought.csv:15`). 6 A is a peak, so 22.2 W is an upper bound (inferred). The rating at 115 VAC is 8.55 A, not 9.5 A (rubber-duck:1614, 1619-1620) |
| SDR-240-24, 3.27 A, η 0.91 | 7.7 | `electrical.json:1012-1018`; `ft_electrical.py:1024` | Model matches, but **not bought: deferred to Jan 4** (rubber-duck:1616). Its load list (`ft_electrical.py:1033-1044`) leaves out the four valves, the AO3000, the OX-6s and the scan board that `power-budget.csv:6` and rubber-duck:1616 count (70 W typical, 140 W max), so its loss could reach about 14 W (inferred) |
| HDR-60-5, 4.23 A, η 0.87 | 3.2 | `electrical.json:1101-1107` | Model matches (`FT/parts.csv:39`); to buy |
| DDR-30G-12, 1.0 A, η 0.86 | 2.0 | `electrical.json:1128-1134` | Model matches; deferred to Jan 4 (rubber-duck:1617) |
| SSRs, contactor coils and relays, Pi, breakers and terminals | 33.4 | `electrical.json:1191` | Same parts as planned |
| **Total** | **139** | `electrical.json:1189` | |
| Zaber PS14S-48V37 | 0 | `ft_electrical.py:1098` (mains only) | Correct: it is "a brick by the bench", outside the cabinet (rubber-duck:1615, 1648); bought (`bought.csv:9`) |
| PC | 0 | `ft_electrical.py:1098` | Outside the cabinet; now `later` (`FT/budget-35k/decisions.csv:30`) |

Not in the estimate (inferred from `ft_electrical.py:1032-1051, 1095-1096`): the G9SE, the two SOLOs, the CN708, the
SSR inputs, the relay coils and the opto board are counted as load on the SDR-240-24, so only the supply's loss on
them is in the sum. Their own heat inside the cabinet is not: about 17 W at the listed maximum currents, or 19 W with
the relay coils, which the 12 W lump names but the two contactor coils use up. Neither are the fuse F1 and the heater
bus's copper. That would add about 2.5-3 K at warm-up. So the supply models match what is bought and planned, and the
estimate is more likely a few kelvin low than high.

## 2. Power supplies and switching devices in or near the cabinet

| Tag | Device | Rating | Where | Status | Waste heat | Switching character |
|---|---|---|---|---|---|---|
| G5 | Mean Well HRP-600-24 | 24 V 27 A, 648 W, PFC, own fan, 35 A cold-start inrush (rubber-duck:1613) | Side-mounted on the back panel under rail C (rubber-duck:1613, 1648); 402 mm from the P3 box (computed, `ft1_layout.json:7557`) | **bought** (`bought.csv:11`) | 70.6 W all heaters on (`electrical.json:1151`) | Fields model: ~100 kHz dipole (estimate, `SC/sim/fields/README.md:378`). Its −V is tied to the control 0 V at X2:7 (`WB:out/wire-list.csv:109`) |
| G1 | Mean Well SDR-240-24 | 24 V 10 A; 33 A inrush; 63 mm wide (rubber-duck:1616) | Rail A | **deferred to Jan 4** (rubber-duck:1616). "The HRP-600-24 already bought stands in until the SDR-240-24 is bought" (REPORT:64) | 7.7 W (`electrical.json:1018`) | not stated |
| G2, G3 | 2 × Mean Well HDR-150-15 in series, midpoint = head 0 V | 15 V, 8.55 A at 115 VAC; Class II (rubber-duck:1614) | Rail A (rubber-duck:1614, 1645) | **pending** (`bought.csv:15`) | 22.2 W at 6 A (`electrical.json:1090`) | No PFC (`ft_electrical.py:1027`). Needs a reverse diode across each output, on no list (rubber-duck:1624-1631) |
| G4 | Mean Well HDR-60-5 | 5 V 6.5 A; Class II (`WB:README.md:137-139`) | Rail A (`FT/parts.csv:39`) | to buy | 3.2 W (`electrical.json:1107`) | not stated |
| G6 | Mean Well DDR-30G-12 | 24 V in, 12 V 2.5 A | Rail D (rubber-duck:1617); 394 mm from the P3 box (computed, `ft1_layout.json:7501`) | deferred to Jan 4 (rubber-duck:1617) | 2.0 W (`electrical.json:1134`) | Feeds the hopper's vibration motor through a relay (`WB:out/terminals.csv:60`) |
| C5 | Zaber PS14S-48V37 | 48 V 3.75 A | Outside the cabinet, a brick by the bench, on its own cord to a circuit B receptacle (rubber-duck:1615); its DC cord is 493 mm and its AC cord 908 mm from the P3 box (`SC/sim/fields/README.md:425-426`) | **bought** (`bought.csv:9`) | not stated | Fields model: 30 kHz ripple on the cord, "the drives are inside the stages" (`SC/sim/fields/README.md:372`) |
| SSR1, SSR2 | Crydom D1D20 on heat sinks | DC output 1-72 V 20 A; 8.3 A a zone (`FT/control/io-list.csv:45-47`) | Rail C; 472-501 mm from the P3 box (computed, `ft1_layout.json:7319`) | to buy | 3.2 W each in the estimate (`ft_electrical.py:1096`); 2.7 W in `io-list.csv:45` | A DC-output SSR, so no zero-cross. Driven by the SOLO's "voltage pulse 14 V, 40 mA" (`io-list.csv:47`). **The pulse period is not stated.** The fields model uses ~100 µs edges for the magnetic case and ~10 µs for the electric case (`SC/sim/fields/README.md:369, 442`) |
| K1, K2 | WEG CWBS12 contactors | 24 VDC coil, about 6 W, 0.25 A each (estimate, `ft_electrical.py:1037`) | Rail C; 493-547 mm from the P3 box (computed, `ft1_layout.json:7151`) | to buy | in the 12 W lump | **Coil suppression is not stated** in the wiring README, its tables or the control README. K1's coil runs through the E-stop in the station cable, 94 mm from the box (`SC/sim/fields/README.md:60-65`) |
| A1, K3-K4, KA1-KA8, U1-U8 | Omron G9SE-201; Phoenix PLC-RSC relays; Weidmüller MOS modules | 24 V; 9 mA a coil (`ft_electrical.py:1033-1041`) | Rail B (`WB:README.md:322`) | to buy | not itemized | Relay contacts switch 24 V field lines (stack light, valves) |
| F1 | Heater fuse | sizing open (`WB:README.md:372`) | Rail C between SSR2 and X3 (`WB:README.md:330`) | open | not counted | |
| G-01 to G-04 | 24 V solenoid valves on SJOOW 16/3 cords | about 40 W for four (`power-budget.csv:6`) | Gas panel; cords enter the cabinet's right side (`WB:out/field-cables.csv:16-19`) | to buy | outside | "a flyback diode or an LED-suppressor plug at the valve (estimate)" (`WB:out/tables.md:264`). G-04's coil voltage is the scan controller's IN2 (`WB:README.md:278`) |
| M1d | Zaber X-LSM150A recoater, built-in controller | 48 V, 0.35 A at most (rubber-duck:1615) | In the process box | **bought, used** (`bought.csv:4`) | | Drive inside the stage |
| M2 | **BYU-built screw piston: NEMA 17 closed-loop stepper with a StepperOnline CL42T driver**, in place of the Zaber X-VSR20A | supply open: the PS14S-48V37 (1-2 A, estimate) or a fused 24 V branch (`FT/control/custom-pcbs/README.md:318-320`; rubber-duck:1615) | Driver position **not stated**. The piston is under the chamber, about 0.42 m from the P3 box (computed from the X-VSR20A it replaces, `ft1_layout.json:3245`) | on the Jan 4 list (`FT/shop/out/jan4.csv:244`; `FT/budget-35k/adds.csv:7`; `decisions.csv:28`) | not stated | **A chopping drive with a motor cable outside any stage.** Chopper frequency and phase current not stated |
| L1 | IPG YLR-400-SM-EOS | label 1/N/PE 200-240 VAC, 10 A (`FT/day0/cb154-facility.md:32`); IEC C14 inlet (rubber-duck:1675) | 6U chassis on the bench's left end (section 3) | **bought** (`bought.csv:2`) | about 1.4 kW typical in, to water (`power-budget.csv:2`; `FT/README.md:664-665`) | Internal supply not stated. Circuit A: 208 V two-pole; 15 A in `FT/control/README.md:434`, 20 A requested (rubber-duck:1658) |
| L10 | Chiller | **Not bought and not settled** (no row in `bought.csv`). CW-6000DN, 17.4 A, in `FT/control/README.md:436` and `power-budget.csv:10`, and `now` in the Dec 18 wiring plan (`WB:README.md:295`); CW-5300DH, 10.2 A, in `FT/cooling/README.md:13-16`, `decisions.csv:27` and `adds.csv:4`; Boss's CW-6000 (110 V DH or DI, 10.2 A or less) or else a CW-5200 in `FT/cooling/README.md:18-22` and rubber-duck:1066-1071 | On the floor (section 3); circuit C, dedicated 120 V 20 A (rubber-duck:967-970) | to order Jan 4 at the earliest | 1.9-2.5 kW into the room (`FT/cooling/README.md:59`) | Compressor and condenser fan (`FT/cooling/README.md:274`) |
| | Booster pump for the chiller line | Procon rotary-vane pump on a Marathon 4725 1/4 hp 115 V motor, 5.0 A (`adds.csv:27`) | Position not stated; circuit C or any receptacle with 5 A to spare (rubber-duck:972-973) | Jan 4 list | 0.13 kW of pump work into the water (rubber-duck:938) | **A mains motor started and stopped by a power relay** fed from the WATER_OK loop (rubber-duck:1010). New since the fields model |
| C1, L5b | Windows PC and RTC4 | PC 3 A max input (`ft_electrical.py:1059`) | Drawn at P3 | **later**: bought only if the board misses its Jan 12 bench gate (`decisions.csv:30, 43`) | | |

Not stated anywhere read: a VFD, an Ethernet switch, a USB hub, a monitor's position.

## 3. Position P3

- **Coordinates.** Box center (547, 154, −244.6); bounding box x 453-641, y 94-214, z −272.6 to −216.6; box +x is
  world −x, lid up, connector side facing +y, the back (`SC/sim/fields/out/placement.json:117-135`;
  `SC/sim/fields/interference.py:82-83`). Mount: floor on the bench top, 4 × M4 or wood screws (`placement.json:141`).
- **The PC tower is still drawn there.** `PC_X0, PC_Y0 = 470.0, −30.0` (`FT/cad/ft_electrical.py:104`); its case is
  x 470-624, y −27 to 264, z −271 to 52 (`ft1_layout.json:7949`). The enclosure's clash check counts its ten overlaps
  with the PC as resolved by removing it (`SC/enclosure/README.md:199-200`). `FT/cad/out/electrical.json:1199-1200`
  still lists the XY2-100 cable as "RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN".
- **Is P3 free?** Yes as of Dec 22: no PC and no RTC4 were bought (`decisions.csv:30, 43`; rubber-duck:1695). It
  stops being free if the board misses its Jan 12 bench gate, because the fallback buys a PC with an RTC4
  (`decisions.csv:30`), and "if the PC stays ... P3 isn't free and none of the cabinet positions fits the 1590D"
  (`SC/enclosure/README.md:294-295`).

**Neighbors within about 0.6 m.** "Fields" distances are axis-to-box from `SC/sim/fields/README.md:406-432`;
"enclosure" distances are exact solid clearances from `SC/enclosure/README.md:200-201`; the rest are computed.

| Neighbor | Distance, mm | Basis | Now |
|---|---:|---|---|
| Bench top (maple, 1-3/4 in.) | 0 | enclosure | unchanged (`FT/parts.csv:165`) |
| Cabinet stand's base plates / brackets / screws / uprights | 49 / 55 / 70 / 79 | enclosure | unchanged |
| Cabinet table's nearer leg (at x 615, y 415; the other is at y −243, about 320 away) | about 186 | computed from `ft_electrical.py:97` | unchanged |
| Interlock-station cable (K1's coil through the E-stop) | 94 | fields | now 18 cores, not 12 (`WB:out/field-cables.csv:2`) |
| PC's mains cord | 98 | fields | leaves with the PC |
| Bed heater harness | 103 | fields | unchanged |
| Laser control cable (RTC4 era) | 108 | fields | dropped: the laser has a DA-15 and a BNC (`FT/shop/out/jan4.csv:4`) |
| XY2-100 cable (RTC4-era route) | 113 | fields | not re-drawn |
| Stack-light cable | 125 | fields | unchanged |
| **Exhaust HEPA housing** (chamber exhaust; "condensate filter: handle as a fire hazard") | 132 | computed, `ft1_layout.json:5177`; `FT/parts.csv:79` | planned `now`. Not named in the thermal or fields work |
| PicoScope 4824A (MON8) | 134 | computed, `ft1_layout.json:3553` | **later** (`decisions.csv:2`): not there |
| PC's Ethernet cable | 147 | fields | leaves with the PC |
| Closed-loop box, Hammond 1590E (MON10) | 159 | computed, `ft1_layout.json:3609` | an option at quantity 0 (`FT/parts.csv:150`) |
| Exhaust check valve | 168 | computed, `ft1_layout.json:5149` | planned |
| Laser interlock cable | 184 | fields | unchanged; laser end open |
| Exhaust O₂ transmitter G-06 | 268 | computed, `ft1_layout.json:5247` | **later** (`decisions.csv:16`) |
| Well-block heater cable; fan cable | 268; 269 | fields | unchanged |
| ±15 V head cable | 271 | fields | cable type to change (rubber-duck:1681) |
| Cabinet's mains cord | 288 | fields | 12/3 SJOOW in PR 500, 14 AWG in the CAD (rubber-duck:1653; `WB:out/field-cables.csv:10`) |
| Thermocouple extensions | 312-318 | fields | **later** (`decisions.csv:8, 10`) |
| Process box (Saginaw stainless, body) | 317 | computed, `ft1_layout.json:2167` | backordered about 3 weeks; a Hammond EN4SD16128SS is offered; decision pending (`bought.csv:14`) |
| Cabinet body (bottom face z = 140; feet to z 108) | 325 | computed, `ft1_layout.json:5849` | unchanged |
| Interlock station box (E-stop, key, RESET) | 370 | computed, `ft1_layout.json:8299` | box type changed to FB3W-512Z (`WB:README.md:362-363`) |
| Head cooling-water hoses and purge-air hose | 395-402 | fields | routes follow the chiller's place: not settled |
| 120 mm fan blowing on the process box's back wall | about 400-425 | computed, `ft1_layout.json:8593` | planned (`FT/parts.csv:62`) |
| HRP-600-24; mains terminals | 402; 400 | computed | HRP bought |
| Piston stage (now the BYU screw piston and its motor) | about 420 | computed, `ft1_layout.json:3245` | changed (section 2) |
| Trace O₂ analyzer | 436 | computed, `ft1_layout.json:5331` | bought (`bought.csv:5`) |
| SSRs; K1, K2 | 472-547 | computed | unchanged |
| Zaber 48 V cord | 493 | fields | unchanged |
| Scan head (hurrySCAN 25) | about 640 | computed, `ft1_layout.json:1341` | bought (`bought.csv:3`) |
| Chiller's mains cord (position assumed) | 695 | fields | chiller not settled |
| Laser chassis | about 825 | computed, `ft1_layout.json:1733` | bought |

**New since Dec 17 and not in any earlier neighbor list** (all from the wiring branch, routes "model way points +
estimate"): 13 more cables enter the cabinet through new glands on its right-side face, which has 19 new holes, six
of them for later, fallback or optional cables (`WB:out/holes-cabinet-body.csv:14-32`;
`WB:out/field-cables.csv:13-28`; `WB:README.md:208-214`). Their written routes pass P3:
- `lid`: "with the heater harness along the bench front and up behind the PC" (`WB:out/field-cables.csv:15`);
- `valve_g01` (shared with G-02, G-03 and the room OX-6): "back past the PC to the cabinet" (`field-cables.csv:16`);
- `laser_status`: "beside the interlock cable as far as x 430, then behind the cabinet to its right face"
  (`field-cables.csv:13`);
- `k3_stop` ends at "A6, the RTC breakout box behind the PC (est.)", RTC4 fallback only (`field-cables.csv:26`);
- `vibrator`: the 12 V vibration motor's cable (`field-cables.csv:24`);
- `scan_status` and `scan_24v` themselves, ending at an estimated point (560, 300, bench + 60)
  (`WB:make_wiring.py:744`), which is 30 mm behind where the hood's glands end (inferred from
  `SC/enclosure/README.md:162`).

**Where the laser and the chiller stand.**
- **Laser:** a 6U 19 in. water-cooled chassis on the bench's left end, x −855 to −372, y −170 to 521, z −272.6 to
  −6.6 (`ft1_layout.json:1733`); `laser_at = (−613.7, −130.0)` is its center x and its front panel's y, and it faces
  −y (`FT/cad/ft_model.py:143`). Its rear block overhangs the bench's back edge by 91 mm, "or the laser goes on a cart
  behind the bench" (`FT/README.md:673-679`). **It has no fans**: "a 6U (266 mm), water-cooled chassis with no fans,
  its water in and out on the back" (`FT/README.md:664`; rubber-duck:1687). So no laser exhaust reaches P3.
- **Chiller:** not in the CAD. The fields model assumed it on the floor in front of the bench's right end, at
  (300, −650, −880) (`SC/sim/fields/README.md:94`; `SC/sim/fields/interference.py:117-118`). The files say only that
  "the pump and the chiller stand on the floor, not on the bench" (`FT/analysis/out/fea/fixturing.md:357`) and that
  the chiller stands "within about 2 m of the flow switch (estimate)" at the bench's front right
  (`WB:README.md:308-309`; `WB:out/field-cables.csv:23`). Where its condenser fan exhausts is **not stated**; TEYU
  publishes no noise figure (`FT/cooling/README.md:274`). The booster pump's place is not stated.
- **Monitor, stack light, ducts:** no monitor is drawn or placed (not stated). The stack-light cable passes 125 mm
  from the box. The wiring ducts are inside the cabinet.
- **The door:** the room's strip doors are drawn "4 x 7 ft about 3 m from the focus", size and place to be measured
  (`FT/cad/ft_safety.py:13-15`). The cabinet's door opens on the +x side, away from the bench.
- **The wall:** assumed 146 mm behind the bench's back edge, y 700, to be measured
  (`FT/analysis/out/fea/fixturing.md:144`); the box's connector face is at y 214, about 0.49 m from it (inferred).

## 4. Cables that land on the scan controller box

| Cable | Scan controller documents (Dec 17) | Wiring plan and later documents | Shield ends |
|---|---|---|---|
| **XY2-100**, J2 (DB-25 female) to the head's DIGITAL IN (DB-25 female) | 25-way twisted pairs under an overall braid, metal backshells both ends (`SC/README.md:152`); "6 pairs + overall braid" (`placement.json:211`); OD 8.5 mm (`SC/sim/fields/README.md:143`); 2.4 m (`placement.json:142`); on the PC's old route (`SC/enclosure/README.md:219`). No gland: the plug mates on the box's front wall (`SC/enclosure/README.md:142`) | **Not in the wiring branch** (no row in `field-cables.csv` or `off-cabinet-cables.csv`; it never enters the cabinet). Jan 4 list: "Belden 8105 class", **5 pairs** 24 AWG, foil + braid, 10 ft, vendor to choose; two DB-25 male solder cups in HARTING 09670250344 metal hoods; "no ground pin" (`FT/shop/out/jan4.csv:26-27`); "about 3 m long" (rubber-duck:1730-1731). An optional molded DB-25 cable, "not twisted pairs", as a bench stand-in (`jan4.csv:12`). The CAD still routes it from the RTC4, 2,048 mm (`electrical.json:1199-1201`) | SC: braid clamped 360° in the backshell at the box and at the head (`placement.json:227`); the J2 shell reaches the box through its jack posts (`SC/enclosure/README.md:13`). Wiring plan: silent. Whether the head's connector shell is bonded to its housing, and the housing to PE: **not stated** |
| **LASER**, J3 (4-pin 3.81 mm) to the laser's MODULATION BNC and ANALOG CONTROL DA-15 | Two twisted pairs (AOUT/AGND, GATE+/GATE−) under one shield, 1.35 m (`SC/sim/fields/README.md:12-13, 49-50`); M16 brass EMC gland on the hood (`SC/enclosure/README.md:159-160`); "a short harness" (`SC/design/spec.md:170`) | **Not in the wiring branch.** The lead is not ordered: "DA-15 male + hood, BNC cable", to add after rear-panel photos (`jan4.csv:263`; REPORT:76); the RTC4-era 4-pair cable is dropped (`jan4.csv:4`). Connector, pins and BNC impedance are open until the laser arrives (REPORT:34-36, 88; `WB:README.md:231-232`) | SC fields: "bonded at the box's EMC gland and at the laser's connector shell" (`placement.json:214`). SC spec: bonded at the gland, "not on the board"; silent on the laser end (`spec.md:170`). General design: the laser's analog input is "short, shielded, and grounded at the laser end" (`desktop-lpbf/electrical.md:334-335`) |
| **STATUS IN**, J4 (5-pin 3.81 mm) from X4:27-30 and 32 | Shield ends 360° in a brass EMC gland on the hood (`SC/enclosure/README.md:13-14`; `SC/README.md:137`); runs with the 24 V, USB and PE strap through the cabinet's bottom gland (`SC/sim/fields/README.md:50-51`) | `scan_status`: AutomationDirect A3092012-1, 12 × 20 AWG, overall shield, **OD 11.4 mm**, M20 gland on the cabinet's **right side** at (225, 80); route 749 mm + 321 mm inside, need 1,424 mm, cut 2,000 mm (`WB:out/field-cables.csv:27`; `WB:out/holes-cabinet-body.csv:31`). Cores 1-5 used, 6-11 spare (`WB:out/core-maps.csv:124-129`) | SC: 360° at the hood. Wiring: shield bar at the cabinet, "not connected" at the box, "one end only" (`WB:out/core-maps.csv:130`; `WB:README.md:240-241`) |
| **24 V**, J1 (2-pin 5.08 mm) from X4:31-32 | Polyamide M16 gland on the hood (`SC/enclosure/README.md:161`); "the cabinet's own DIN-rail supply, on a short internal run" (`SC/README.md:530`) | `scan_24v`: AutomationDirect H62023-1, 5 × 20 AWG, no shield named, OD 8.1 mm, M16 gland on the right side at (225, 115); route 748 mm + 310 mm, need 1,411 mm, cut 2,000 mm (`WB:out/field-cables.csv:28`; `holes-cabinet-body.csv:32`). +24 V from X3:34, 0 V from X3:30 (`WB:out/wire-list.csv:185-186`). Draw 0.1-0.16 A (REPORT:63). Until the SDR-240-24 is bought, the HRP-600-24 or a lab supply stands in (REPORT:64; rubber-duck:1683) | none |
| **USB**, the Pico 2's micro-B to the Pi 5 | A 2 m USB A to micro-B cable with a slim overmold (`SC/enclosure/README.md:146, 274`); "USB (~1.1 m)" (`placement.json:157`); in through the cabinet's bottom "eth" gland, "suggested" (`SC/enclosure/README.md:221-222`); not isolated: board `GND` = "the Pi's ground through USB" (`spec.md:15`) | **Not in the wiring branch**: no cable row, no gland. The only USB cable in the wire list is the RS-485 adapter's (`WB:out/wire-list.csv:71`). The host may be "any lab laptop" for the bench work (rubber-duck:1685) | Shield bonding at the Pico and at the Pi: **not stated** |
| **PE bond**, the box's M5 stud | 4 mm² green/yellow to "the cabinet's PE bar" (`SC/enclosure/README.md:148`) or "PE stud", "≤ 0.5 m" (`SC/sim/fields/README.md:53`); the BOM buys 1 m (`SC/enclosure/README.md:269`); run with the 24 V and USB (`placement.json:215`) | **Not in the wiring branch**: its six PE wires go to the panel stud, G1, G5, the door, the body and the shield bar (`WB:out/wire-list.csv:23-28`). No gland is given for it | |
| **Host heartbeat**, J4 IN4 | "a USB GPIO adapter on the Pi, 3.3-5 V logic", 20 Hz or more, "its ground on 0V_F" (`spec.md:104, 204`) | Wire 851-1 from "(USB GPIO adapter, issue 549)" to X4:30, 22 AWG violet, no length; the adapter is open (`WB:out/wire-list.csv:184`; `WB:README.md:289`) and not bought (REPORT:80). Its return is the shared 0 V at X4:32 (`WB:out/terminals.csv:109`). X4:30 is on the 24 V strip, and IN4 takes 3.3-5 V only (REPORT:19-24) | |
| Ethernet (W5500) | A knockout, drilled only if the module is fitted (`SC/enclosure/README.md:151`) | not fitted by default (`SC/sim/thermal/README.md:79`) | |

**Where two documents disagree.**

1. **Far-end shields** (known). The wiring plan lands every shield at the cabinet only and cuts it back at the far end
   (`WB:README.md:240-241`; `WB:out/core-maps.csv:130`). The scan controller ends the LASER and STATUS IN shields 360°
   on the hood (`SC/enclosure/README.md:13-14`). Both ends bonded would also break the wiring plan's own rule.
2. **The status cable does not fit the hood's gland.** `scan_status` is 11.4 mm OD (`WB:out/field-cables.csv:27`);
   the hood's M16 EMC glands clamp 4.5-9 mm (`SC/enclosure/README.md:290`).
3. **Which gland, and whether the cables run together.** The fields work runs the 24 V, USB, PE strap and status
   cable as one bundle through the cabinet's bottom gland so that the loop "encloses almost no area"
   (`placement.json:157, 215, 222`). The wiring plan gives the status and 24 V cables two separate glands on the
   right side, 35 mm apart (`WB:out/holes-cabinet-body.csv:31-32`), and gives the USB cable and the PE strap none.
4. **USB length:** 2 m bought (`SC/enclosure/README.md:274`) against about 1.1 m modeled (`placement.json:157`).
5. **PE strap:** "≤ 0.5 m" (`SC/sim/fields/README.md:53`) against 1 m in the BOM (`SC/enclosure/README.md:269`),
   "PE bar" (`SC/enclosure/README.md:148`) against "PE stud" (`SC/README.md:155`), and absent from the wire list.
   The stud is about 0.37 m below the cabinet's bottom face (inferred from `SC/enclosure/README.md:148` and
   `ft_electrical.py:85`), so 0.5 m to a stud inside the cabinet is unlikely.
6. **One 0 V-PE bond or two.** "0 V is bonded to PE at one point, X2:8 to X1:9" (`WB:README.md:141-142`). The board
   ties `GND` to its chassis hole through R37, 0 Ω (`spec.md:217`), and the box is strapped to PE: a second bond
   (REPORT:25-30).
7. **XY2-100 cable:** 6 pairs, 25-way, 2.4 m (`placement.json:142, 211`) against 5 pairs, 10 ft
   (`jan4.csv:26`), against the CAD's RTC4 cable (`electrical.json:1199-1201`) and `FT/parts.csv:20`, which still
   describes the RTC4's cables.
8. **Laser cable:** one shielded two-pair cable to one connector shell (`placement.json:214`) against a split lead
   to a DA-15 and a BNC (`jan4.csv:263`); shield at both ends (`placement.json:214`) against the laser end only
   (`electrical.md:334-335`). `electrical.json` still lists "RTC4 LASER (DE-9) to the laser's control socket (DB-25)".
9. **Heartbeat return and level.** The spec puts the adapter's ground on 0V_F (`spec.md:204`); the wiring plan
   returns it through X4:32, shared with the 24 V return in a twin ferrule (`WB:out/terminals.csv:109`), and lands
   the signal on a 24 V terminal strip (REPORT:23).
10. **The 24 V source.** "The cabinet's own DIN-rail supply" (`SC/README.md:530`), the SDR-240-24 through X3:34
    (`WB:out/wire-list.csv:185`), against the HRP-600-24 heater supply standing in (REPORT:64).
11. **Chiller:** CW-6000DN at 17.4 A (`FT/control/README.md:436`; `SC/sim/fields/README.md:377`), which the Dec 18
    wiring plan calls `now` (`WB:README.md:295`), against a CW-5300DH (`FT/cooling/README.md:13-16`) against Boss
    Laser's CW-6000 DH or DI, or a CW-5200 (`FT/cooling/README.md:18-22`). The CW-6000DN's own current is also
    written two ways: up to 16.3 A, one seller's figure (`FT/cooling/README.md:14`), and 17.4 A, TEYU's
    (rubber-duck:947).
12. **Cabinet mains cord and branch:** 14 AWG SJOOW (`WB:out/field-cables.csv:10`; `SC/sim/fields/README.md:368`)
    against 12/3 SJOOW with a 5-15P (rubber-duck:1653); circuit B at 20 A (`FT/control/README.md:435`) against a
    15 A branch (rubber-duck:1655).
13. **±15 V head cable:** 3 × 1.5 mm² + shield (`WB:out/field-cables.csv:8`) against a 9- or 12-core 20 AWG
    shielded cable, because 16 AWG will not go into a D-sub cup (rubber-duck:1681).

## 5. Grounding

**Bonds in the plan.**

| # | Bond | Source | State |
|---|---|---|---|
| 1 | Mains cord's earth → X1:3 → the back panel's PE stud | `WB:out/wire-list.csv:23` | planned |
| 2 | Panel stud → door stud; panel stud → body stud | `wire-list.csv:26-27` | planned |
| 3 | G1 (SDR-240-24) FG and G5 (HRP-600-24) FG → PE | `wire-list.csv:24-25` | planned |
| 4 | Shield bar → X1:12 PE; every field cable's shield lands there, far end cut back | `wire-list.csv:28`; `WB:README.md:240-241` | planned |
| 5 | **Control 0 V → PE, the one intended bond:** X2:8 → X1:9 | `wire-list.csv:31`; `WB:README.md:141-142` | planned |
| 6 | Heater supply −V → control 0 V at X2:7 | `wire-list.csv:109` | planned |
| 7 | Pi ground: G4 −V → the Pi's USB-C and X2:16; "Pi GND = AGND: tied to the instruments' 0 V through 709 and to the control 0 V at X2" | `wire-list.csv:170, 178, 180-181` | planned. No row bridges X2:16 to X2:8 directly; the tie is through wire 709 (inferred) |
| 8 | USB-RS485 adapter: its GND → X2:8, its USB → the Pi | `wire-list.csv:70-71` | a second Pi-ground-to-0 V path if the adapter is not isolated (inferred) |
| 9 | ±15 V midpoint X2:11 (G2 −V, G3 +V) = the head's 0 V | `wire-list.csv:174-175`; `WB:out/terminals.csv:24` | **Earth bond not stated; undecided** (rubber-duck:1634-1635; REPORT:93) |
| 10 | Scan controller box: M5 stud → 4 mm² → cabinet PE | `SC/enclosure/README.md:148` | in the SC documents only |
| 11 | Board `GND` → chassis: **R37, 0 Ω**, at mounting hole MH3 by the 24 V entry; the board's only DC chassis bond | `spec.md:217`; `SC/sim/si/README.md:205-206`; REPORT:25-27 | fitted on rev A. Option: 1 MΩ with C51 10 nF (REPORT:29) |
| 12 | Board `GND_H` → chassis: 1 MΩ ∥ 4.7 nF (R23, C32) by the DB-25 | `spec.md:216`; `SC/sim/si/README.md:206` | fitted |
| 13 | Board `GND_L` → chassis: none on rev A; proposed 4.7 nF 1 kV ∥ 1 MΩ from J3 to the hood's ground stud | `spec.md:217-223`; `SC/README.md:522-525` | off-board fix, not yet a build step |
| 14 | Board FIELD return `0V_F`: no chassis tie; joins the 24 V 0 V at X4:32 in the cabinet | `SC/sim/si/README.md:206-207`; `WB:out/terminals.csv:109` | planned |
| 15 | DB-25 shell and board locks → chassis → box wall. MH1 and MH4 are plated with no net, though the spec says all four holes are chassis | `spec.md:215`; REPORT:42-43 | as built |
| 16 | Laser chassis → PE through its own cord, on circuit A (not the cabinet's circuit B) | rubber-duck:1658, 1675 | circuit requested, no date |
| 17 | Laser status outputs' common → X4:20 → 0 V | `WB:out/core-maps.csv:23` | pins open until the laser arrives |
| 18 | Interlock station: polycarbonate, its green/yellow core cut back | `WB:out/core-maps.csv:19` | planned |
| 19 | T-slot frame, bench, process box, scan head housing → PE | none in the wire list. The general design asks for the chamber and its parts bonded to the PE bar and checked to ≤ 0.1 Ω (`desktop-lpbf/electrical.md:351-354`) | **not stated for FT-1** |

**Class II or floating supplies.** G2, G3 (HDR-150-15) and G4 (HDR-60-5) are Class II with no FG terminal
(`WB:README.md:137-139`). The earth reference of the PS14S-48V37's output and of the DDR-30G-12's output is not
stated. The board's HEAD and LASER domains float behind its own isolated converters (`spec.md:15-16`).

**The laser's commons.** Whether the BNC's shell, the DA-15's analog common, the status outputs' common and the
chassis are joined inside the laser is **not stated**: the connector and pins are "left open until it arrives"
(`WB:README.md:231-232`), and the interface figures in the scan controller's reviews come from the YLR-200-SM EOS
guide (REPORT:113), not the YLR-400-SM-EOS that was bought (`bought.csv:2`).

**The loops, in words.**

1. **Second 0 V-PE bond (DC, low impedance).** X2:8 → X3:30 → X4:32 → `scan_24v` core 2 → J1 0 V → board `GND` → R37
   → MH3 → standoff → box → M5 stud → PE strap → cabinet PE stud → X1 → X1:9 → X2:8. Its area is the gap between the
   24 V cable (right-side gland) and the strap (no route given). The fields model assumed they run together
   (`placement.json:215, 229`).
2. **USB ground in parallel with the 24 V return.** Pi GND → USB cable → Pico → board `GND` → J1 0 V → `scan_24v` →
   X4:32 → 0 V → wire 709 → Pi GND. With loop 1 there are three conductors between the cabinet's 0 V/PE and the box:
   the 24 V return, the USB ground and the PE strap. With a laptop as host (rubber-duck:1685), this loop closes
   through the laptop's charger and the room's receptacles instead (inferred).
3. **Heartbeat.** Adapter → wire 851 → X4:30 → `scan_status` core 4 → IN4 → opto LED → `0V_F` → core 5 → X4:32 → 0 V →
   Pi GND. The signal's return shares X4:32 with the board's supply current.
4. **Through the building's earth, if the laser cable's shield is bonded at both ends.** Box → laser cable shield →
   laser connector shell → laser chassis → laser's cord → circuit A's earth → the building → circuit B's earth →
   cabinet cord → panel stud → PE strap → box. It spans about 1.4 m of bench between two branch circuits (inferred
   from the laser's and the box's positions). The fields model computes differential pickup on this cable, not this
   loop (`SC/sim/fields/README.md:211-213`).
5. **Through the laser's commons (inferred, unknown until the laser is measured).** If the laser joins its status
   common (tied to the cabinet's 0 V, bond 17) to its analog or gate common, then `GND_L` is tied to the cabinet's 0 V
   through the laser, and the board's LOGIC-LASER barrier is bypassed at DC. If the laser joins its status common to
   its chassis, that is a third 0 V-PE bond.
6. **The head.** Box → XY2-100 braid → the head's DIGITAL IN shell → head housing → gantry frame. The frame's PE
   bond is not stated (bond 19), the ±15 V cable's shield is open at the head (bond 4), and the head's 0 V has no
   decided earth (bond 9). So as planned, the braid may be the head housing's only earth path, and the head's 0 V
   floats against PE except through whatever the head joins inside (inferred).
7. **Water.** Chiller (circuit C's earth) → hoses → laser chassis and head. High impedance; not stated.

## 6. The room

| Topic | What the files say | Source |
|---|---|---|
| Room | CB 154, the lab's powder room in the Clyde Building. FT-1 is "inside the containment enclosure, on the bench by the laser's new 208 V circuit". The enclosure is about 1,300 ft³ | `FT/day0/cb154-facility.md:3, 25`; rubber-duck:965-966 |
| Bench | Global Industrial 606987BL, 72 × 36 in., 1-3/4 in. maple top on 2 in. square 14 ga steel legs, anchored to the slab. The machine, the laser, the cabinet, the PC and the gas panel stand on it | `FT/README.md:109-110`; `FT/analysis/out/fea/fixturing.md:18-19`; `FT/parts.csv:165` |
| Layout | Assumed: the room's record places no bench or equipment; the wall is assumed 146 mm behind the bench | `fixturing.md:144`; `FT/cad/ft_safety.py:13-15` |
| Windows, sun | **not stated** | |
| Ventilation | A 120 V dehumidifier supplies 337-391 CFM through a MERV 13 filter, about 15-18.5 air changes an hour. Building exhaust is "close by but needing to be run to each machine" | `cb154-facility.md:25, 27` |
| Room temperature | **Not stated as a design value.** "What temperature and humidity is the room designed for?" and whether the HVAC can take 2-2.5 kW more are open questions to Facilities. Models use 25 °C (rubber-duck:1650; `SC/sim/thermal/README.md:6`) | `FT/day0/chilled-water-questions.md:54-55` |
| Heat into the room | 1.9-2.5 kW with a chiller (2.6-3.2 kW peak), against 0.3 kW with the building-water loop that was the plan on Dec 16 | `FT/cooling/README.md:59` |
| Altitude | Provo, 1,387 m, 85.6 kPa. The thermal model uses 85.5 kPa | `FT/fast_track.py:226`; `SC/sim/thermal/README.md:93` |
| Humidity | The atomizer's maker asks for a room at 70 % RH or less; the dehumidifier "normally keeps the room well under 70 %". `ftctl` refuses to arm when the dew point is within 2 K of the loop's supply. A humidity limit for the scan controller: not stated | `cb154-facility.md:28`; `FT/cooling/README.md:191-194` |
| Powder | Aluminum: AlSi10Mg first, then 6061 and 7075, loaded in an argon-flushed glove bag. Where FT-1 is depowdered "isn't written". The general design keeps electronics out of any powder zone instead of rating them for it. The scan controller's box has no stated dust rating, and its USB cutout (12 × 9 mm) and DB-25 cutout are open (`SC/enclosure/README.md:142-146`) | `FT/day0/README.md:100-101`; `FT/budget-35k/README.md:277`; `FT/video/every-step/ch7/README.md:120`; `desktop-lpbf/electrical.md:355-357` |
| Cleaning | Damp wipes inside the process box, "Damp, not flooded", no compressed air. Vacuum: the room's air-powered explosion-proof unit or the lab's Nilfisk CFM 118EXP, if listed for Group E dust (unknown). Solvent near the bench: not stated beyond IPA as a consumable | `FT/video/every-step/ch7/STORYBOARD.md:72`; `FT/day0/safety-equipment.md:158, 174`; `decisions.csv:17` |
| Argon | The chamber's exhaust goes through the HEPA housing and a check valve "to the building exhaust"; that HEPA is 132 mm from P3 (section 3). The box's relief valve on the door top discharges sideways into the room, and its seat may weep. A room O₂ monitor (OX-6) closes the argon | `FT/README.md:946-947`; `WB:GAS.md:130-131, 138-139`; `FT/control/README.md:161` |
| Vibration | Chiller and pump motors at 57.5 Hz, on the floor; fans near 33 Hz; the 120 mm fan on the process box; the hopper's vibration motor; the recoater. The gantry's first mode is 33.7 Hz. No isolation is stated. The booster pump's motor is new | `fixturing.md:339-342, 357`; `FT/README.md:1356`; `adds.csv:27` |
| Other equipment in the room | The atomizer (induction, 400 V 32 A, with a 30 kVA transformer above the door), a particle sizer, a tensile tester, a glovebox, a planned second metal printer | `cb154-facility.md:9-12` |
| Receptacles | Room 120 V circuits are NEMA 5-20 in NEMA 12 dust-proof housings; the counter is on a GFCI | `cb154-facility.md:12-13` |

## 7. Stale assumptions

| Assumption in the earlier work | Where it is stated | What the current documents say | Earlier result it changes |
|---|---|---|---|
| The chiller is a TEYU CW-6000DN: 17.4 A cord and a 0.05 A·m² dipole, on the floor in front of the bench's right end | `SC/sim/fields/README.md:94, 103, 377, 385`; `SC/sim/fields/interference.py:117-118` | Not bought. The pick is Boss's CW-6000 (DH or DI, 10.2 A or less) or a CW-5200, with a Procon booster on a 1/4 hp 115 V motor switched by a power relay (`FT/cooling/README.md:13-22`; rubber-duck:1010, 1066-1071; `adds.csv:27`). Its place is still not stated | fields (source strength and a new relay-switched motor; margins are large, so the ranking should hold); thermal (1.9-2.5 kW into the room) |
| The Zaber 48 V cord carries only ripple because "the drives are inside the stages" | `SC/sim/fields/README.md:108-109, 372, 444` | The piston is now BYU-built, with a CL42T stepper driver outside the stage and a motor cable, perhaps on the same 48 V supply (`decisions.csv:28`; `adds.csv:7`; `FT/control/custom-pcbs/README.md:318-320`). Driver place not stated | fields (a motor lead with PWM edges is in the generic table, `README.md:552-559`, but not in the P3 neighbor tables) |
| The neighbors at P3 are the 19 cables the CAD draws | `SC/sim/fields/README.md:89-95, 406-432` | The wiring branch adds 13 cables through new right-side glands, several routed past the PC's place: valve cords, the vibration motor's cable, `laser_status`, `lid`, and the box's own two cables (`WB:out/field-cables.csv:13-28`; `WB:out/holes-cabinet-body.csv:14-32`) | fields (solenoid and motor cables are new aggressors beside the box and its cables) |
| The 24 V pair, USB, PE strap and status cable enter the cabinet together through the bottom gland, so their loop "encloses almost no area" | `SC/sim/fields/README.md:50-51`; `placement.json:157, 215, 222` | Status and 24 V go through two right-side glands; USB and the PE strap have no route or gland (`WB:README.md:273, 284-288`; `WB:out/wire-list.csv:23-28`) | fields (its own caveat: conductors through the box "bypass its shielding", set by the entry bonds, `README.md:269-271`) |
| The STATUS IN and LASER shields end 360° in M16 EMC glands on the hood | `SC/enclosure/README.md:13-14, 159-160` | Shields are cut back at the far end (`WB:README.md:240-241`; `WB:out/core-maps.csv:130`), and the 11.4 mm status cable is over the glands' 9 mm (`WB:out/field-cables.csv:27`; `SC/enclosure/README.md:290`) | enclosure fit (gland size); fields (the hood's openings were taken as closed on the shields, `README.md:163`) |
| The laser cable is one shielded cable of two twisted pairs, 1.35 m, bonded at the gland and at "the laser's connector shell" | `SC/sim/fields/README.md:12-13, 49-50`; `placement.json:214` | A split lead to a DA-15 and a BNC, not ordered; the laser's connectors and commons are unknown (`jan4.csv:263`; REPORT:34-36, 76, 88) | fields (laser-cable rows); si (the common-mode step item, `SC/sim/si/README.md:24-29`, assumed `GND_L` floats) |
| The laser's inputs are as in the IPG guide the reviews cite: gate 5-24 V at 6 mA, 20 µs; analog 1-10 V, 100 µs | `SC/sim/fields/README.md:19, 213`; REPORT:58-60, 113 | The guide is for the YLR-200-SM EOS; the laser bought is a YLR-400-SM-EOS, with pins "left open until it arrives" (`bought.csv:2`; `WB:README.md:231-232`) | fields (the laser-side thresholds and settling times); none for thermal |
| `GND` meets chassis at one point, and "the 24 V return is also bonded to PE in the cabinet" | `placement.json:229`; `SC/sim/fields/README.md:54-56` | The wiring plan allows one 0 V-PE bond, at X2:8 (`WB:README.md:141-142`); R37 makes a second (REPORT:25-30) | fields (grounding rules); none for thermal |
| The XY2-100 cable is 2.4 m, 6 pairs and a braid, bonded 360° at both ends | `SC/sim/fields/README.md:12, 14-16`; `placement.json:142, 211` | 5 pairs, foil and braid, 10 ft, vendor not chosen; a molded untwisted cable is an optional stand-in (`jan4.csv:12, 26-27`). The head-end bond is not written anywhere outside the SC documents | fields (about 25 % more length; the unshielded-case numbers apply to any stretch on a pigtail); si (inside the 2-5 m the link was simulated for, `SC/README.md:117`) |
| USB is about 1.1 m, to the Pi | `placement.json:157` | A 2 m cable is on the BOM (`SC/enclosure/README.md:274`); the host may be a laptop for the bench gate (rubber-duck:1685) | fields (loop 2 above); none for thermal |
| The 24 V comes from the cabinet's own DIN-rail supply on a short run, which makes no surges | `SC/README.md:528-531` | The SDR-240-24 is deferred; the HRP-600-24 heater supply or a lab supply stands in (REPORT:64; rubber-duck:1683). The heater supply's −V is also the control 0 V (`WB:out/wire-list.csv:109`) | none of thermal, fields, si or fit (it is the 24 V input simulation in `SC/sim/spice/`) |
| The air at P3 is room air at 25 °C; 44 °C is a bound built on a "23.6 °C room" from `electrical.json` | `SC/sim/thermal/README.md:5-7, 102-109` | The room's design temperature is an open question, a chiller adds 1.9-2.5 kW, and `electrical.json` holds no room temperature (`chilled-water-questions.md:54-55`; `FT/cooling/README.md:59`; `electrical.json:1189-1194`). P3 is 325 mm under a sealed cabinet shedding 79-139 W and 132 mm from the chamber's exhaust HEPA (computed) | thermal (the 25 °C case is unsupported, not contradicted; local air under the cabinet is not modeled) |
| The box is far from powder: P4 was rejected for sitting "beside the build chamber's powder and heat" | `SC/sim/fields/README.md:194-195` | P3 is 317 mm from the process box and 132 mm from the exhaust HEPA, in an aluminum powder room, in a box with open cutouts and no stated dust rating (section 6) | none of the four; a new question |
| The PicoScope's and the Zaber's USB cables go to the Pi | `SC/enclosure/README.md:219-221` | The PicoScope is `later` (`decisions.csv:2`). The Zaber's USB cable is described as "the PC to the used X-LSM150A" (`bought.csv:16`), and the laser's RS-232 link still starts at "PC USB" (`WB:out/off-cabinet-cables.csv:8`) | none |
| The cabinet's mains cord is 14 AWG SJOOW | `SC/sim/fields/README.md:368` | 12/3 SJOOW with a 5-15P in PR 500 (rubber-duck:1653) | fields (negligible) |
| The ±15 V cable is 3 × 1.5 mm² + shield beside the XY2-100 cable | `SC/sim/fields/README.md:47-49, 371` | To change to a 9- or 12-core 20 AWG shielded cable (rubber-duck:1681) | fields (small) |

**Checked and still true.**

| Assumption | Earlier work | Current documents |
|---|---|---|
| P3 is free of the PC | `SC/enclosure/README.md:27-29` | No PC or RTC4 bought; both `later` (`decisions.csv:30, 43`). Conditional on the board passing its Jan 12 bench gate |
| FT-1's geometry is the CAD at `755ca3e0` | `SC/sim/fields/README.md:84-85` | No later commit touches `ft_model.py` or `ft_electrical.py` (git log, this branch) |
| The box is ≥ 0.4 m from the contactors, SSRs and switching supplies | `SC/sim/fields/README.md:11-12` | HRP-600-24 402 mm, SSRs 472 mm or more, K1 and K2 493 mm or more (computed). The DDR-30G-12, a sixth converter, is 394 mm away |
| The heater supply is an HRP-600-24 feeding 16.7 A | `SC/sim/fields/README.md:369` | Bought (`bought.csv:11`); T3 bed 8 × 50 W (`io-list.csv:45-46`) |
| The head takes ±15 V at up to 6 A from two HDR-150-15 | `SC/sim/fields/README.md:371` | The head bought is a hurrySCAN 25, "max. 6 A for hurrySCAN 20-30"; supplies pending (`bought.csv:3, 15`; rubber-duck:1614) |
| The laser is a steel 6U chassis on a 200-240 V, 10 A cord | `SC/sim/fields/README.md:376, 384` | YLR-400-SM-EOS, as drawn (`ft1_layout.json:1733`; `power-budget.csv:2`) |
| Cables lie on a wooden bench top about 45 mm over the steel frame | `SC/sim/fields/README.md:146-147` | Maple top, 1-3/4 in. (`FT/parts.csv:165`) |
| The cabinet wall is 14 ga steel | `SC/sim/fields/README.md:110` | `catalog.py:23` |
| The box sits lid up on the bench, natural finish, floor insulated | `SC/sim/thermal/README.md:88-89, 94-95` | Enclosure unchanged; on the Jan 4 list (`jan4.csv:211`) |
| Air pressure 85.5 kPa | `SC/sim/thermal/README.md:93` | 85.6 kPa (`FT/fast_track.py:226`) |
| The laser's chassis puts no fan exhaust on the bench | not stated in the earlier work | "with no fans" (`FT/README.md:664`) |
| K1's and K2's coils have no stated suppressor | `SC/sim/fields/README.md:60-65` | Still not stated; still open |
| The head is a hurrySCAN 25 with no z-out connector, J2 female, cable male to male | `SC/design/spec.md:184` | REPORT:47-55; rubber-duck:1679 |
