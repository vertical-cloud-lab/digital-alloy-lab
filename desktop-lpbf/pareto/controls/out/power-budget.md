# Power budget on CB 154's circuits (written by power_budget.py)

Currents at 115 VAC for the machine (Mean Well's data-sheet line) and 120 V for the lasers (NEC nominal); 80 % of the breaker for continuous loads.

## The machine without the laser (circuit B)

From `electrical.json` (FT-1, T3 bed, HRP-600-24): 14.0 A at the warm-up peak, 10.8 A held, with the PC but no monitor. Without the heater supply, and with the monitor added at its 1.5 A rating: 11.37 A peak, 11.37 A held. Nameplate inputs other than the heater supply, with the PC and monitor: 17.0 A as drawn, 12.4 A with PFC supplies sized to the load (2 x HRP-150-15, SDR-120-24, HRP-150-48 for the stages).

`fast-track/control/power-budget.csv` gives circuit B as 15.2 A, and the 120 V laser study, the safety gate's baseline and the optimizer use that figure. It is not a nameplate sum: only its heater row (the HRP-600-24's rated 7.6 A) is a rated input. The other rows are peak loads at the supply (the PC and monitor 400 W, the scan head 200 W, 24 V control 140 W, the stages 70 W, the Pi 27 W, the adapters 15 W). It passes the 16 A limit like the right-sized cabinet does, but the cabinet as drawn does not.

The table gives the cabinet alone. The PC (3.0 A label) and its monitor (1.5 A, Dell's rating for a common 24 in. monitor) add 4.5 A wherever they plug in, which no cabinet here can take beside it on 16 A, so they go on the laser's circuit or the counter circuit 1PA-20. The load columns are `electrical.json`'s model less the PC's 3.0 A (it has no monitor). The 20 A columns test the 16 A continuous limit; the by-load one also keeps the warm-up peak under 20 A.

| Bed | Heater supply | Cabinet peak (warm-up) | Cabinet held | Cabinet nameplate, as drawn | Cabinet nameplate, right-sized | With the PC and monitor, right-sized | 20 A, by load | 20 A, as drawn | 20 A, right-sized | 20 A, right-sized with the PC and monitor |
|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| d25 | LRS-350-24 | 11.4 A | 7.9 A | 19.3 A | 14.7 A | 19.2 A | yes | no | yes | no |
| d25 | HRP-600-24 | 9.5 A | 7.5 A | 20.1 A | 15.5 A | 20.0 A | yes | no | yes | no |
| d25 | SDR-480-24 | 9.3 A | 7.4 A | 17.5 A | 12.9 A | 17.4 A | yes | no | yes | no |
| d25 | RSP-1000-24 | 9.3 A | 7.4 A | 24.5 A | 19.9 A | 24.4 A | yes | no | no | no |
| d40 | LRS-350-24 | 12.3 A | 7.9 A | 19.3 A | 14.7 A | 19.2 A | yes | no | yes | no |
| d40 | HRP-600-24 | 10.0 A | 7.5 A | 20.1 A | 15.5 A | 20.0 A | yes | no | yes | no |
| d40 | SDR-480-24 | 9.7 A | 7.4 A | 17.5 A | 12.9 A | 17.4 A | yes | no | yes | no |
| d40 | RSP-1000-24 | 9.8 A | 7.4 A | 24.5 A | 19.9 A | 24.4 A | yes | no | no | no |
| t3 | HRP-600-24 | 11.0 A | 8.0 A | 20.1 A | 15.5 A | 20.0 A | yes | no | yes | no |
| t3 | SDR-480-24 | 10.7 A | 7.9 A | 17.5 A | 12.9 A | 17.4 A | yes | no | yes | no |
| t3 | RSP-1000-24 | 10.8 A | 7.9 A | 24.5 A | 19.9 A | 24.4 A | yes | no | no | no |
| p100 | RSP-1000-24 | 14.3 A | 8.7 A | 24.5 A | 19.9 A | 24.4 A | yes | no | no | no |

## Heater supply by plate

| Bed | Cartridges | Heaters | At 24 V | Supply | Use | AC, warm-up | AC, held | Nameplate input | Inrush |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| Ø25 sleeve in the Ø40 well | 5 | 250 W | 10.42 A | LRS-350-24 | 71 % | 4.49 A | 1.03 A | 6.8 A | 60 A |
| Ø25 sleeve in the Ø40 well | 5 | 250 W | 10.42 A | HRP-600-24 | 39 % | 2.58 A | 0.59 A | 7.6 A | 35 A |
| Ø25 sleeve in the Ø40 well | 5 | 250 W | 10.42 A | SDR-480-24 | 52 % | 2.39 A | 0.54 A | 5.0 A | 40 A |
| Ø25 sleeve in the Ø40 well | 5 | 250 W | 10.42 A | RSP-1000-24 | 26 % | 2.46 A | 0.56 A | 12.0 A | 25 A |
| Ø40 plate | 6 | 300 W | 12.5 A | LRS-350-24 | 86 % | 5.39 A | 1.02 A | 6.8 A | 60 A |
| Ø40 plate | 6 | 300 W | 12.5 A | HRP-600-24 | 46 % | 3.1 A | 0.59 A | 7.6 A | 35 A |
| Ø40 plate | 6 | 300 W | 12.5 A | SDR-480-24 | 62 % | 2.86 A | 0.54 A | 5.0 A | 40 A |
| Ø40 plate | 6 | 300 W | 12.5 A | RSP-1000-24 | 31 % | 2.96 A | 0.56 A | 12.0 A | 25 A |
| T3, 112 x 51 plate (three sub-size E8 bars) | 8 | 400 W | 16.67 A | LRS-350-24 | 114 % (over) | 7.19 A | 1.95 A | 6.8 A | 60 A |
| T3, 112 x 51 plate (three sub-size E8 bars) | 8 | 400 W | 16.67 A | HRP-600-24 | 62 % | 4.13 A | 1.12 A | 7.6 A | 35 A |
| T3, 112 x 51 plate (three sub-size E8 bars) | 8 | 400 W | 16.67 A | SDR-480-24 | 83 % | 3.82 A | 1.04 A | 5.0 A | 40 A |
| T3, 112 x 51 plate (three sub-size E8 bars) | 8 | 400 W | 16.67 A | RSP-1000-24 | 42 % | 3.94 A | 1.07 A | 12.0 A | 25 A |
| 100 x 100 mm plate (estimate) | 15 | 750 W | 31.25 A | LRS-350-24 | 214 % (over) | 13.47 A | 3.41 A | 6.8 A | 60 A |
| 100 x 100 mm plate (estimate) | 15 | 750 W | 31.25 A | HRP-600-24 | 116 % (over) | 7.75 A | 1.96 A | 7.6 A | 35 A |
| 100 x 100 mm plate (estimate) | 15 | 750 W | 31.25 A | SDR-480-24 | 156 % (over) | 7.16 A | 1.81 A | 5.0 A | 40 A |
| 100 x 100 mm plate (estimate) | 15 | 750 W | 31.25 A | RSP-1000-24 | 78 % | 7.39 A | 1.87 A | 12.0 A | 25 A |
| 120 x 120 mm plate (estimate) | 21 | 1050 W | 43.75 A | LRS-350-24 | 300 % (over) | 18.86 A | 4.91 A | 6.8 A | 60 A |
| 120 x 120 mm plate (estimate) | 21 | 1050 W | 43.75 A | HRP-600-24 | 162 % (over) | 10.85 A | 2.83 A | 7.6 A | 35 A |
| 120 x 120 mm plate (estimate) | 21 | 1050 W | 43.75 A | SDR-480-24 | 219 % (over) | 10.02 A | 2.61 A | 5.0 A | 40 A |
| 120 x 120 mm plate (estimate) | 21 | 1050 W | 43.75 A | RSP-1000-24 | 109 % (over) | 10.35 A | 2.7 A | 12.0 A | 25 A |

Chosen (smallest nameplate input with 10 % headroom): d25: SDR-480-24, d40: SDR-480-24, t3: SDR-480-24, p100: RSP-1000-24, p120: None

## Lasers

| Laser | Supply | Cooling | At 120 V | At 208 V | Own 120 V circuit | Plug at 120 V |
|---|---|---|---:|---:|---|---|
| IPG YLR-300-AC, new | 100-240 V | air | 8.8 A | 5.1 A | 20 A | NEMA 5-20P (12 AWG cord) |
| IPG YLR-300-AC, used (as-is) | 100-240 V | air | 8.8 A | 5.1 A | 20 A | NEMA 5-20P (12 AWG cord) |
| IPG YLR-200-AC, used | 100-240 V | air | 6.1 A | 3.5 A | 20 A | NEMA 5-20P (12 AWG cord) |
| SPI redPOWER QUBE AC 300 | 100-240 V | air | 10.0 A | 5.8 A | 20 A | NEMA 5-20P (12 AWG cord) |
| SPI redPOWER QUBE AC 500 | 100-240 V | air | 16.7 A | 9.6 A | 30 A | NEMA 5-30P or L5-30P (10 AWG cord) |
| IPG YLM-200-AC + 48 V supply | 100-240 V | air | 5.7 A | 3.3 A | 20 A | NEMA 5-20P (12 AWG cord) |
| IPG YLM-300-AC + 48 V supply | 100-240 V | air | 8.6 A | 5.0 A | 20 A | NEMA 5-20P (12 AWG cord) |
| IPG YLM-400-AC + 48 V supply | 100-240 V | air | 11.4 A | 6.6 A | 20 A | NEMA 5-20P (12 AWG cord) |
| JPT CW-300 SM + 48 V supply | 100-240 V | air | 11.4 A | 6.6 A | 20 A | NEMA 5-20P (12 AWG cord) |
| JPT CW-500 SM + 48 V supply | 100-240 V | air | 19.1 A | 11.0 A | 30 A | NEMA 5-30P or L5-30P (10 AWG cord) |
| Raycus RFL-C330-LM + 48 V supply | 100-240 V | water | 13.7 A | 7.9 A | 20 A | NEMA 5-20P (12 AWG cord) |
| IPG YLR-400-SM-EOS, used (the plan before 2026-12-11) | 200-240 V | water (probably) | n/a | 10.0 A | none at 120 V | n/a: 208/240 V only |
| IPG YLR-200-SM-EOS, refurbished (the listed backup) | 200-240 V | water | n/a | 10.0 A | none at 120 V | n/a: 208/240 V only |
| IPG YLR-500-AC, used | 200-240 V | air | n/a | 8.1 A | none at 120 V | n/a: 208/240 V only |

## Laser and machine on one 20 A circuit

| Laser | Laser | + machine held (with the PC and monitor) | + machine peak | Limit | Fits |
|---|---:|---:|---:|---:|---|
| IPG YLR-300-AC, new | 8.8 A | 21.3 A | 24.3 A | 16 A | no |
| IPG YLR-300-AC, used (as-is) | 8.8 A | 21.3 A | 24.3 A | 16 A | no |
| IPG YLR-200-AC, used | 6.1 A | 18.6 A | 21.6 A | 16 A | no |
| SPI redPOWER QUBE AC 300 | 10.0 A | 22.5 A | 25.5 A | 16 A | no |
| SPI redPOWER QUBE AC 500 | 16.7 A | 29.2 A | 32.2 A | 16 A | no |
| IPG YLM-200-AC + 48 V supply | 5.7 A | 18.2 A | 21.2 A | 16 A | no |
| IPG YLM-300-AC + 48 V supply | 8.6 A | 21.1 A | 24.1 A | 16 A | no |
| IPG YLM-400-AC + 48 V supply | 11.4 A | 23.9 A | 26.9 A | 16 A | no |
| JPT CW-300 SM + 48 V supply | 11.4 A | 23.9 A | 26.9 A | 16 A | no |
| JPT CW-500 SM + 48 V supply | 19.1 A | 31.6 A | 34.6 A | 16 A | no |
| Raycus RFL-C330-LM + 48 V supply | 13.7 A | 26.2 A | 29.2 A | 16 A | no |

## Circuit plans for the YLR-300-AC

| Plan | Laser on | Machine on | New circuits | Needs |
|---|---|---|---:|---|
| A | 1PA-12 (existing NEMA 5-20R) | new 1-pole 20 A, 5-20R | 1 | the MX120 not coming |
| D | new 1-pole 20 A, 5-20R | new 1-pole 20 A, 5-20R | 2 | nothing from existing circuits |
| B | new 1-pole 20 A, 5-20R | 1PA-12 (existing 5-20R) | 1 | the MX120 not coming |
| C | 1PA-3,5 at 208 V (Type F receptacle changed to NEMA 6-15R/6-20R) | 1PA-12 (existing 5-20R) | 0 | 1PA-3,5 unused, its breaker <= 20 A (IPG) and >= the laser's label; the MX120 not coming |
| C2 | 1PA-3,5 at 208 V (receptacle changed) | new 1-pole 20 A, 5-20R | 1 | 1PA-3,5 unused |

Inrush if every supply in the cabinet starts at once: about 168 A peak with the supplies as drawn (data sheets), 198 A with the PC on the same circuit (~30 A for the PC, estimate); about 210 A with the right-sized set, which has one supply more. Leakage of the cabinet's supplies at 120 V: about 1.1 mA (half their 240 V figures, estimate), before the PC and the laser.

## NFPA 70 (2023 NEC) points

| Point | Where | What Facilities would check |
|---|---|---|
| Continuous load | NEC 210.19, 210.20(A) | A build runs 2-11 h, so it is a continuous load (3 h or more): each circuit's held load must stay at or under 80 % of its breaker (16 A on 20 A). Laser 8.8 A; the cabinet by load 8.0 A held and 11.0 A for the 10-15 min warm-up (T3, as drawn; table above); with the PC and the monitor at its 1.5 A rating, 12.5 and 15.5 A (electrical.json gives 10.8 and 14.0 A with the PC but no monitor). |
| One cord-and-plug load | NEC 210.23(B)(1); Table 210.21(B)(2); 409.20; NFPA 79 | No single cord-and-plug load over 80 % of the branch circuit (16 A on 20 A); the sum on a multi-outlet 20 A circuit also 16 A. The load is the rated input current, not a measured one: 409.20 sizes a control panel's supply from the sum of its loads' full-load ratings, and NFPA 79 marks a power supply by its input-current rating (Edison check, edison/wiring-hours-and-fla/). So the cabinet counts 20.1 A as drawn and 12.9 A right-sized, and the PC and monitor add about 4.5 A wherever they plug in. |
| Equipment fastened in place | NEC 210.23(B)(2) | If the laser or the cabinet is fastened in place (bolted to a bench or rack) on a circuit that also feeds cord-and-plug equipment, it may take only 50 % of the circuit (10 A on 20 A). The laser's 8.8 A passes; its label current isn't published. Keep both cord-and-plug and not fastened, or give a fastened one its own circuit. |
| Receptacle rating | NEC 210.21(B)(1) | A single receptacle on an individual branch circuit is rated at least the circuit: a 20 A circuit gets a NEMA 5-20R (a 5-15P still fits its T-slot). |
| Cord size and use | NEC 400.5, 400.10, 400.12, 240.5 | The cabinet's cord is protected only by the 20 A branch breaker, so use 12 AWG (SJOOW 12/3) with the 5-20P, not the 14 AWG drawn (C6). Cords only to connect equipment that is moved or serviced; never through walls, doors or ceilings, never as fixed wiring; no extension cords; a relocatable power tap (UL 1363) only as its listing allows, never daisy-chained (OSHA 1910.303(b)(2)). |
| Listing and approval | NEC 110.2, 110.3(B); OSHA 1910.303(a), 1910.399 | The laser, PC and supplies carry listings or recognitions; the assembled machine and its cabinet don't. Facilities may ask for a field evaluation (NFPA 791) or a panel built and labeled to UL 508A. OSHA also accepts custom-made equipment with test data the employer keeps: bond continuity, insulation resistance at 500 VDC and functional tests (EL-TEST-RECORD, about 3 h, estimate). Ask before ordering the cabinet. |
| Panel and machine markings | NEC 409.110, 670.3 | If Facilities treats the cabinet as an industrial control panel or the machine as industrial machinery: mark supply voltage, phase, full-load current (load-based 14.0 A peak), short-circuit current rating (the FAZ breakers' 10 kA) and enclosure type on the cabinet. |
| Disconnect | NEC 110.22, 422.33(A) by analogy; NFPA 79; OSHA 1910.147(a)(2)(iii) | Cord-and-plug: the plug is the disconnect, locked out with a plug lockout (Master Lock 487) so it stays under the operator's control; mark the laser's receptacle as its disconnect (IPG asks for a breaker of 20 A or less marked as the laser's). |
| Working space | NEC 110.26(A) | If the cabinet is serviced energized: 900 mm (3 ft) clear in front, 760 mm (30 in.) wide, 2.0 m high (0-150 V to ground). |
| Grounding and bonding | NEC 250.114, 250.138 | Every cord-and-plug part grounded through its cord's EGC; the cabinet, box, frame and stages bonded (the powder's static bonding is NFPA 77's and the lab's 0.1 ohm SOP). |
| GFCI | NEC 210.8(B) | A receptacle within 1.8 m (6 ft) of a sink or in a damp location needs GFCI (5 mA trip). The cabinet's supplies leak about 1 mA at 120 V (data sheets, scaled); the PC (up to 3.5 mA allowed by IEC 62368-1) and the laser (not published) add to it, and the switching supplies' filters can trip a GFCI on start-up: keep the machine off GFCI circuits (1PA-20). |
| Hazardous location | NEC 500, 502; NFPA 484, 499, 652 | Aluminum powder is a Class II, Group E dust. If EHS's dust hazard analysis classifies any part of CB 154, the laser, cabinet and PC must stay outside it (none is rated for Class II). The renovation's NEMA 12 receptacle housings keep dust out; they are not Class II rated. |
| Inrush | NEC 240 (coordination; not a code limit) | Every supply switched on at once draws ~170-210 A cold-start peak (data sheets; ~30 A more if the PC shares the cord, estimate), under 1 ms (about 40 A2s): near the magnetic trip of a C-curve 20 A breaker (100-200 A). US plug-in breakers (QO, BR) are UL 489 with maker-specific curves, so it is a credible but not certain nuisance trip (Edison check; Collin and Djokic 2024, doi:10.24084/repqj08.503). Switch Q1-Q4 on in turn, which lowers the peak at the panel's 20 A breaker too; a D-curve Q1 (FAZ-D20-2) keeps only the cabinet's own breaker from tripping. |
