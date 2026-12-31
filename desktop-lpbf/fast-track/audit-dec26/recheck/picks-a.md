# Dec 30 re-check: parts named for 19 electrical and controls lines (picks A)

Nineteen PICK and ONLY IF lines of `shop/out/jan4-final.csv` that named no orderable part. Each spec was read
from the line's source, not from `fixes/`:

- audit 4 (`claude/audit-ft1-dec26-powder-gas-heat`: H-2, P-1, L-4);
- audit 5 (`claude/audit-ft1-dec26-safety`: F4, F5);
- audit 6 (`claude/audit-ft1-dec26-electrical-cooling`: E1, E5, E8, E12, E15 to E18);
- audit 7 (`claude/audit-ft1-dec26-controls`: C-15, C-18, F5, F13 to F16);
- PR 506 (`wiring/out/wire-list.csv`, `field-cables.csv`, `core-maps.csv`, `README.md` 3.6 and 3.7);
- PR 510 (`control/bom-rows-490.csv`), PR 517 (`bom-full` B0586) and PR 653 (`enclosure_bom.csv`);
- `parts.csv` (C7, M3, MON6) and `bom-full/bom-full.csv`.

Every price, stock figure and lead time was read live on Dec 30, 2026 (times in UTC), through:

- the Digi-Key and Mouser APIs, with `read_dk_mouser.py`'s functions;
- AutomationDirect's products API;
- the sellers' public pages.

Makers' sheets were read where they decide the fit: Labfacility XE-3450-001 and XE-2125-010, Omega JMQSS, Triad
WAU240-500 and WAU16-400, Potter 8830055 (CHS-24) and Dwyer MSX.

The proposed rows are in [`ops-picks-a.csv`](ops-picks-a.csv), and the reads are in
`shop/jan4-final/reads/dec30-picks-a.csv`. A dry run of `jan4_final.py` on a scratch copy, with both files added,
resolves all 19 lines with no stale reads. It gives:

| Status | Lines | Total |
|---|---|---|
| BUY | 14 | $802.60 (estimates were $629) |
| ONLY IF | 4 | $361.87 |
| PICK | L402 | unchanged |

For a bundle, the part-number cell names only the main part, and the note lists the rest. **If `read_dk_mouser.py`
is run again, it re-prices those lines at the main part alone:** E5-FUSES, MON6-TC, H2-STAGE-TC, C18-HOST-BITS,
E1-PE and R6-EARTH. Skip them in that run, or restore the bundle prices afterwards.

## The lines

### E5-FUSES (BUY, 3, $8.49 each, $25.47)

| | |
|---|---|
| Need | Audit 6 asks for three small fuses: 0.5 A in the LED trigger's 5 V, wire `528-1` (E5); a small fuse in the room oxygen monitor's feed (E16); 1 A in the stack light's yellow lead to 0 V (E17) |
| Part | 3 x Phoenix Contact UT 4-HESI (5X20) 3046032 (277-2034-ND) $5.83, 1 x end cover D-UT 2,5/10 3047028 (277-2038-ND) $0.60, and two each of three Littelfuse fuses: 0217.500MXP (0.5 A fast, F1720-ND, $0.57), 0218.500MXP (0.5 A slow, F1742-ND, $1.56) and 0218001.MXP (1 A slow, F1745-ND, $1.56) |
| Why | The fuse terminal is the one R6-FUSE and E4-FUSE already buy, so all three wires are fused at the terminal row they leave from (`528-1` from X2:15). The fuse ratings follow the audit: fast for the TTL trigger, and slow for the monitor and for the stack light's 0.7 A inrush (PATLITE) |
| Stock, lead | Terminal: 13,390 in stock (maker lead 6 wk). Fuses: 6,269 to 39,641 in stock (19 wk) |
| Link | https://www.digikey.com/en/products/detail/phoenix-contact/3046032/2051197 |
| Read | 2026-12-30 19:45:49 to 19:45:50 (terminal and end cover), 19:45:21 to 19:45:23 (fuses) |

In-line holders (MPD BF303, $2.38, 82,823 in stock) would bring the line to $14.52, if a wire does not pass a
terminal row.

### R6-GASKET (BUY, 1, $7.90)

| | |
|---|---|
| Need | Conductive fabric-over-foam gasket, about 3 x 1.5 mm, self-adhesive: 0.3 m for the hood's seam, plus an optional 0.6 m for the lid (PR 653 `enclosure_bom.csv`) |
| Part | Leader Tech SG060125R-48 (1798-1138-ND) |
| Why | 3.18 x 1.52 mm, Ni/Cu fabric over foam, adhesive backing, 1.22 m long (covers both pieces), -40 to 70 °C |
| Stock, lead | 451 in stock (maker lead 5 wk) |
| Link | https://www.digikey.com/en/products/detail/leader-tech-inc/SG060125R-48/7203429 |
| Read | 2026-12-30 19:45:11 |

### R6-STATUS-CABLE (ONLY IF, 10 ft at $4.477, $44.77)

| | |
|---|---|
| Need | The scan controller's status run (J4) through the hood's M16 EMC gland, which clamps 4.5 to 9 mm. It carries five signals and one core for the beat's return (audit 7 F5), so six cores. The run is 1,424 mm (PR 506 `field-cables.csv`, scan_status) |
| Part | LAPP UNITRONIC 300S 302206S (2181-302206S-DS-ND) |
| Why | 6 x 22 AWG, foil and braid with drain, 6.40 mm OD, PVC, 300 V. The SKINTOP MS-SC gland (R6-GLAND-EMC) clamps on the braid all round. The foil-only Encore C0763A.41.10 ($1.38/ft) gives it nothing to clamp, so it was rejected |
| Stock, lead | 805 ft in stock (maker lead 9 wk) |
| Link | https://www.digikey.com/en/products/detail/lapp/302206S/12147938 |
| Read | 2026-12-30 19:33:50 |

Still waits on the decision between this thin cable and the 12-core reel through an M20 gland, so the line is
ONLY IF.

### MON6-TC (BUY, 1, $337.53)

| | |
|---|---|
| Need | The Pi's thermocouples on MCC 134 ch0 to ch2 (window ring, beam tube, box air). Without them every copy of the supervisor stops with `TC_OPEN` (audit 4 H-2, audit 7 C-01). Audit 4 adds: buy the box-air probe and its union whatever else is decided |
| Part | 2 x Labfacility XE-3450-001 patch (5425-XE-3450-001-ND) $52.79<br>2 x XE-1100-001 IM-K-M plug $5.01<br>3 x XE-1102-001 IM-K-FS in-line socket $4.97<br>1 x Omega KMQSS-062U-6 (5880-KMQSS-062U-6-ND) $72.87<br>1 x Labfacility XE-2125-010, type K PFA twin twisted pair 7/0.2, 10 m (5425-XE-2125-010-ND) $59.15<br>1 x Swagelok SS-100-61BT, $75 estimate, not read |
| Why | The maker's sheet says the patch has **bare tails**, so the plugs are needed (Digi-Key's "Sub-Mini plug" field is wrong). Omega's sheet says a 1/16 in. KMQ probe has the mini plug molded on, so it takes the third socket. The 10 m coil is C7's extension, which is on no line: PR 506 needs 1.28 + 1.26 + 1.72 + 2.06 = 6.3 m for ch0 to ch3, so one coil also covers H2-STAGE-TC. The patches are rated -50 to 150 °C, against 37 to 54 °C in the box and limits of 45 to 65 °C |
| Stock, lead | Patch: 24 in stock (maker lead 14 wk). Probe: 22 (4 wk). Cable: 6 (16 wk). Plugs and sockets: 2,644 and 239. Swagelok: prices need a login |
| Link | https://www.digikey.com/en/products/detail/labfacility-ltd/XE-3450-001/22162132 |
| Read | 2026-12-30 19:38:24 to 19:40:15 |

The 316 SS probe from bom-full (KMQ316SS-062U-6, $78.06) has only 2 in stock; the 304 probe is fine in argon at
these temperatures. Order the union from the Swagelok distributor.

### H2-STAGE-TC (BUY, 1, $62.77)

| | |
|---|---|
| Need | MCC 134 ch3, "stage": the recoater stage's body, which sits some kelvin above the box air (audit 4 H-2) |
| Part | 1 x XE-3450-001 patch $52.79, 1 x XE-1100-001 plug $5.01, 1 x XE-1102-001 socket $4.97. Its 2.06 m extension comes from MON6-TC's coil |
| Why | Same patch as MON6, and three of the 24 in stock are used across both lines. It is cheaper than writing the software switch, and once Digi-Key's stock is gone the patch's lead is 14 weeks |
| Stock, lead | 24 in stock (maker lead 14 wk) |
| Link | https://www.digikey.com/en/products/detail/labfacility-ltd/XE-3450-001/22162132 |
| Read | 2026-12-30 19:38:24 to 19:38:26 |

### L402 (stays PICK; no part found)

| | |
|---|---|
| Need | A 12 V vibration motor in a 130-size can (Ø20.4 x 25 mm with 15.4 mm flats, R9 x 7.2 weight) for the hopper's saddle (`parts.csv` M3); one to three (audit 4 L-4) |
| Part | None |
| Why | Digi-Key and Mouser have no 12 V motor of this kind, only 3 V coin and cylinder motors. Abra's MOT-V-130 is 12 V, but its body is RF-370 size (24 x 30.8 mm) at 6,000 rpm, so it does not fit the saddle, and its page answers 403 to scripts. The other hits are eBay, Newegg and Walmart listings |
| Stock, lead | none |
| Link | none |
| Read | searched 2026-12-30 19:41 |

Sterling's options: a marketplace seller, or a plain 130-size 12 V DC motor with the R9 x 7.2 weight made here.

### C18-HOST-BITS (BUY, 1, $42.20; Digi-Key $39.74, Mouser $2.46)

| | |
|---|---|
| Need | Audit 7 C-18 and F14/F15: the Teensy's USB lead, the Pi's USB-C power pigtail (5 A, onto PR 506's 16 AWG, 205-1 and 206-3), a clock battery, and PR 510's R490-01 to R490-03: a 74AHCT125 buffer, 2 x 22 kΩ and 2 x 3.3 kΩ, 0.1 µF, a board with headers and terminals |
| Part | EDATEC ED-CAB-USBB A to micro-B, 1 m (4555-ED-CAB-USBB-ND) $2.20<br>Eaton Tripp Lite U040-003-C-5A, USB-C to C, 5 A, 3 ft (TL2260-ND) $17.53<br>Stackpole CF14JT10K0 $0.10<br>Raspberry Pi SC1163 RTC battery (2648-SC1163-ND) $5.00<br>2 x TI SN74AHCT125N (Mouser 595-SN74AHCT125N) $1.23<br>2 x CF14JT22K0 $0.10<br>2 x CF14JT3K30 $0.10<br>KEMET C320C104K5R5TA $1.49<br>Adafruit 1609 Perma-Proto half (1528-1195-ND) $4.50<br>2 x Sullins PPTC241LFBN-RC, 24-pin $1.34<br>Assmann A 14-LC-TT DIP-14 socket $0.56<br>4 x TE 282837-3, 3-way 5.08 mm interlocking terminal (A113321-ND) $1.32 |
| Why | Pigtail: neither seller stocks a USB-C male pigtail rated 5 A on 16 AWG. So cut the 5 A cable (22 AWG power cores) about 0.3 m from a plug and splice it to the 16 AWG at a terminal near the Pi. Put the 10 kΩ from CC to VBUS at the cut end, so the Pi sees a 3 A source. The Adafruit 5978 plug breakout carries a 5.1 kΩ pull-down, the sink's resistor, so it would be the wrong way round for feeding the Pi<br>Board: the terminals are 5.08 mm so they fit the 0.1 in. grid; the 5.0 mm Phoenix 1792902 does not<br>Buffer: Digi-Key has 0 of the SN74AHCT125N, so it comes from Mouser |
| Stock, lead | All in stock; the lowest is Adafruit 1609 at 73. Mouser has 5,902 of the buffer (lead 182 days beyond that) |
| Link | https://www.digikey.com/en/products/detail/eaton-tripp-lite/U040-003-C-5A/7696256 |
| Read | 2026-12-30 19:35:02 to 19:38:28 |

### C18-SHUNTS (BUY, 5, $2.76 each, $13.80)

| | |
|---|---|
| Need | 250 Ω 0.1 % shunts for the MCC 128's 4-20 mA inputs: CH0 (AO3000), CH1 (exhaust OX-6, later), CH2 (room OX-6) per PR 506 `wire-list.csv` 167-170 and audit 7 F13. Add CH6 if G6B-PRESSURE is bought, plus a spare |
| Part | TE H8250RBDA (H8250RBDA-ND) |
| Why | 250 Ω, 0.1 %, 25 ppm, 1/4 W axial. 20 mA gives 5 V, the MCC 128's range, at 0.1 W |
| Stock, lead | 783 in stock (maker lead 18 wk) |
| Link | https://www.digikey.com/en/products/detail/te-connectivity-passive-product/H8250RBDA/2373486 |
| Read | 2026-12-30 19:45:10 |

### C15-MODBUS (ONLY IF, 1, $23.99)

| | |
|---|---|
| Need | PR 510's row R490-06, the 8-input Modbus module the joined program reads (audit 7 C-15) |
| Part | Waveshare Modbus RTU IO 8CH, SKU 26244 |
| Why | The part PR 510 names, at the same $23.99: 8 opto inputs, 8 relays, RS485, 7 to 36 V supply |
| Stock, lead | InStock on the page; ships from Waveshare (no US distributor found; shipping not read) |
| Link | https://www.waveshare.com/modbus-rtu-io-8ch.htm |
| Read | 2026-12-30 19:48 |

It needs an RS485 port on the Pi: L016 (Waveshare USB TO RS485) is DROP, so check what takes its place.

### P1-PARK (BUY, 1, $39.50)

| | |
|---|---|
| Need | A switch or inductive sensor at the hopper's lasing park, read before every scan, or better, in the laser's enable chain (audit 4 P-1) |
| Part | Contrinex DW-AS-623-M8-001 $23.50, with an AutomationDirect CD08-0A-050-A1 M8 3-pole cordset, 5 m, $16.00 |
| Why | M8 x 45, 304 SS, 2 mm flush, PNP NO, IP67, the same sensor as L381. Its output is 24 V: land it on a 24 V input (the C15 module, or the enable chain), or through a divider like the piston's 22k/3.3k, never on a 3.3 V GPIO. Give it a steel target on the carriage within about 1 mm (aluminum cuts the 2 mm range well short) |
| Stock, lead | In stock; usually ships same day |
| Link | https://www.automationdirect.com/adc/shopping/catalog/sensors_-z-_encoders/inductive_proximity_sensors/8mm_tubular/dw-as-623-m8-001 |
| Read | 2026-12-30 19:46 |

### E1-PE (BUY, 1, $94.71)

| | |
|---|---|
| Need | 10 AWG green/yellow, per audit 6 E1 and E8: the heater supply's minus to PE, and bonds from the PE stud to the frame, the box, the laser, the chiller and the head mount. Ring lugs, and serrated T-nuts or star washers on the anodized frame |
| Part | LAPP 4160700, 40 ft at $2.1588 = $86.35<br>12 x Mueller AI-50240N (1/4 in., M6) $0.28<br>10 x AI-50230N (#10, M5) $0.20<br>About 20 M6 external-tooth washers (A2, DIN 6797 A), $3 estimate, not read |
| Why | UL1015, 600 V, 105 °C, sold by the foot (Digi-Key's cheapest per foot at this length; 100 ft spools start at $543). No lengths are drawn yet, so 40 ft is an allowance that includes R6-EARTH's 1.5 m |
| Stock, lead | Wire: 15,402 ft in stock (maker lead 11 wk). Lugs: 3,191 and 3,960 (4 wk) |
| Link | https://www.digikey.com/en/products/detail/lapp/4160700/12148446 |
| Read | 2026-12-30 19:33:49 to 19:33:52 |

Neither Digi-Key nor Mouser stocks the washers, and Bolt Depot and Zoro answer 403 to scripts. Add them to the
Bolt Depot or McMaster-Carr cart when the rig reads it.

### R6-EARTH (BUY, 1, $2.18)

| | |
|---|---|
| Need | Earth strap for the scan controller's box: about 1.4 m of 4 mm² (audit 7; PR 653 says 1 m), two ring lugs, M5 stud, nuts and tooth washers |
| Part | 2 x Mueller AI-50230N $0.23<br>1.5 m of E1-PE's 10 AWG (5.3 mm², more than the 4 mm² asked)<br>One more Bolt Depot 6410 (M5 x 20, line L054) $0.17 and one more 4515 (M5 washer, line L056) $0.05<br>M5 nut, serrated flange nut and 2 external-tooth washers, $1.50 estimate, not read |
| Why | The lugs take 10-12 AWG on a #10/M5 stud |
| Stock, lead | Lugs: 3,960 in stock |
| Link | https://www.digikey.com/en/products/detail/mueller-electric-co/AI-50230N/17762625 |
| Read | 2026-12-30 19:33:51; the two Bolt Depot items are at the list's own rig reads |

The strap also needs a row in the wire list (audit 7).

### L176 (BUY, 2, $24.50 each, $49.00)

| | |
|---|---|
| Need | Slotted duct with cover, 1 x 2 in., light gray, two 2 m lengths (Panduit G1X2LG6 with C1LG6, or equal). MSC sells 120 at a time, and Digi-Key doesn't stock it |
| Part | Iboco T1-1022G-1 |
| Why | 1 in. wide x 2.25 in. high, gray, 2 m, cover included, sold singly |
| Stock, lead | In stock; usually ships same day |
| Link | https://www.automationdirect.com/adc/search/search?searchquery=T1-1022G-1 |
| Read | 2026-12-30 19:46 |

AutomationDirect has no 1 x 2 in. duct: T1-1020G-1 does not exist, and T1-1015G-1 is 1 x 1.5 in. at $23.50. Iboco
gives 25 x 60 mm, about 6 mm deeper than G1X2, so check the door's clearance in the cabinet model.

### E12-SUPPRESS (BUY, 2, $15.00 each, $30.00)

| | |
|---|---|
| Need | Plug-in suppressors on the 24 VDC coils of K1 and K2, matched to the contactor on line 317 (audit 6 E12) |
| Part | WEG DIB-C33 |
| Why | L317 is the WEG CWBS18-33-30C03 (BUY, $137, in stock), and WEG lists the DIB-C33 diode module (12-600 VDC) for CWB(S)9 to CWB(S)110 |
| Stock, lead | In stock; usually ships same day |
| Link | https://www.automationdirect.com/adc/search/search?searchquery=DIB-C33 |
| Read | 2026-12-30 19:46 |

A diode slows the drop-out, which is acceptable for heater contactors. AutomationDirect has no low-voltage varistor
for these contactors. A1 must be the + side, and audit 6 E18 notes the drawings don't say which of A1 and A2 is +.

### S-O2-SUPPLY (BUY, 1, $21.15)

| | |
|---|---|
| Need | The room oxygen monitor's own Class 2 plug-in supply (audit 5 F4, audit 6 E16). The OX-6 takes 12 to 24 VAC or 12 to 32 VDC, 3 W, "Class 2 power supply only" |
| Part | Triad Magnetics WAU16-400 (237-1886-ND) |
| Why | Triad's sheet: 16 VAC ±5 % at 400 mA, 18.6 VAC with no load, listed to UL 1310 (the Class 2 standard). At 3 W it gives about 17 VAC, mid-range |
| Stock, lead | 63 in stock (maker lead 3 wk) |
| Link | https://www.digikey.com/en/products/detail/triad-magnetics/WAU16-400/4915300 |
| Read | 2026-12-30 19:46:46 |

Rejected:

- Triad WAU240-500 (24 VAC, $36.07): its sheet allows up to 29.5 VAC with no load, so at 3 W it would run above
  24 VAC.
- Triad WSU240-0500 (24 VDC, $8.17): listed to 62368-1 only, not Class 2.

### L401 (BUY, 17 ft at $4.195, $71.31)

| | |
|---|---|
| Need | The vibration motor's moving cable: 2 x 0.14 mm² (26 AWG), about 3 mm, PUR, high-flex, 5 m. It has to fit the R30 rolling loop (`parts.csv` M3; Kabeltronik 212021400 ships within Europe only) |
| Part | Alpha Wire 78012 SL199 (216-78012SL199-DS-ND) |
| Why | 2 x 26 AWG, 19/38 tinned strands, mPPE, 2.59 mm OD (bend 11.6 x OD in the loop), -40 to 80 °C, sold by the foot |
| Stock, lead | 220 ft in stock (maker lead 8 wk) |
| Link | https://www.digikey.com/en/products/detail/alpha-wire/78012-SL199/4989205 |
| Read | 2026-12-30 19:45:05 |

**Not rated for continuous flex and not PUR.** It flexes once a layer, thousands of cycles over a campaign, so
inspect it at powder changes.

No true flex cable of this size is sold in the US:

- igus at Digi-Key starts at 5 mm OD;
- RS PRO's 2 x 0.14 PUR ships from the UK;
- Tensility 30-03168 is 7-strand zip cord.

### L388 (BUY, 4, $1.27 each, $5.08)

| | |
|---|---|
| Need | 304 or 316 stainless ties, about 200 x 4.6 mm, a small pack; one holds the motor on its saddle. MSC and Digi-Key sell only 100-packs, $128 and $137 |
| Part | Heyco S6408 (3720-S6408-ND) |
| Why | 304 stainless, 8 in. (203 mm), 100 lb, sold singly. Black is Heyco's coated finish. Digi-Key doesn't give the width; 100 lb stainless ties are normally 4.6 mm |
| Stock, lead | 300 in stock (maker lead 3 wk) |
| Link | https://www.digikey.com/en/products/detail/heyco-products-corporation/S6408/15906591 |
| Read | 2026-12-30 19:45:07 |

### G6B-PRESSURE (ONLY IF, 1, $199.00)

| | |
|---|---|
| Need | PR 517's box-pressure transmitter (G6b): Dwyer MSX-W24-IN-LCD, bidirectional ±15 in. w.c., 4-20 mA 2-wire, LCD, wall mount (audit 5 F5) |
| Part | Dwyer MSX-W23-IN-LCD (5879-MSX-W23-IN-LCD-ND) |
| Why | No seller lists the W24. Dwyer's MSX sheet: W = wall, 2 = bidirectional, range 3 can be set in the field to 10, 15, 25 or 28 in. w.c., so set it to 15. 10-36 VDC 2-wire; for air and non-combustible gases |
| Stock, lead | 0 in stock but orderable (maker lead 5 wk) |
| Link | https://www.digikey.com/en/products/detail/dwyer/MSX-W23-IN-LCD/26804481 |
| Read | 2026-12-30 19:40:29 |

Zot Supply also has it at $158.29, 0 in stock, "4 weeks if not in stock" (read 19:27). From either seller it
arrives in early February, after its Jan 19 need. It needs the fifth shunt.

### S-HORN (ONLY IF, 1, $94.11)

| | |
|---|---|
| Need | A horn and light at the powder enclosure's door, on the room monitor's second relay (5 A changeover), only if EHS asks (audit 5 F4 item 8) |
| Part | AMSECO CHS-24RW (Mouser 507-4890127) $86.33, with a Triad WSU240-0500 24 VDC 500 mA adapter (Mouser 553-WSU240-0500) $7.78 |
| Why | Potter's sheet: 16-33 VDC; strobe selectable from 15 to 110 cd (105 to 310 mA with the red lens); horn 15 to 56 mA, 70 to 82 dBA at 10 ft; indoor. The adapter covers the 366 mA maximum. The horn needs a single-gang, double-gang or 4 in. square box (building stock) |
| Stock, lead | Horn: 7 in stock (17 days beyond that). Adapter: 699 |
| Link | https://www.mouser.com/en/ProductDetail/AMSECO/CHS-24RW |
| Read | 2026-12-30 19:40:56 (horn), 19:47 (adapter) |

## Spec problems and duplicates

1. **MON6-TC has no extension cable.** C7's type K extension (`parts.csv`, XS-752-D) is on no Jan 4 line, but
   PR 506 routes all four channels with it (6.3 m). It is now inside MON6-TC's bundle (XE-2125-010, 10 m).
2. **MON6-TC's patches have bare tails.** The plugs are needed, not spares. Digi-Key's "Sub-Mini plug" field is
   wrong against Labfacility's sheet.
3. **The 24 VAC supply would over-volt the OX-6.** A 24 VAC transformer runs at about 27 to 29 VAC at the
   monitor's 3 W. The line now has a 16 VAC Class 2 unit.
4. **E5-FUSES and S-O2-SUPPLY partly duplicate.** The monitor's feed fuse (audit 6 E16) and its own plug-in supply
   (audit 5 F4) are alternatives. If the supply is bought, the 0.5 A slow fuse is a spare. The LED trigger's fuse
   is needed only when the trigger cable is fitted (later, MON2 and MON3).
5. **C18-HOST-BITS lists PR 510's parts twice.** "PR 510's rows R490-01 to R490-03" are the same 74AHCT125,
   resistors and board that the item lists after them. Bought once.
6. **C18-HOST-BITS leaves out the clock battery** that audit 7 C-18 and F14 ask for. It is now in the bundle
   (SC1163, $5).
7. **R6-STATUS-CABLE's quantity was 30 ft against a 1.42 m run.** Now 10 ft.
8. **G6B-PRESSURE's W24 is sold nowhere.** The W23 is the bought equal.
9. **G6B-PRESSURE needs a fifth shunt** (C18-SHUNTS is now 5).
10. **MCC 128 CH6 is claimed twice:** by PR 517 (box pressure) and by PR 562 (module ID). This is audit 7 F16.
11. **L176's equal is 2.25 in. high, not 2 in.** No 1 x 2 in. duct is sold singly.
12. **L401's equal is not a continuous-flex PUR cable.** No US distributor stocks a 2 x 0.14 flex cable under
    5 mm.
13. **The stack light's buzzer doesn't match the design.** L260 (LR4-302WJBW-RYG) is PATLITE's buzzer model. Audit 5
    and PR 506's core map assume no buzzer, and the buzzer has no core.
14. **S-HORN's relay may act 3 minutes late.** Audit 6 E15 says the OX-6's changeover relay is the fan relay, which
    by default acts 3 minutes late. Set its delay before relying on it as the door alarm.
15. **P1-PARK's sensor is a 24 V PNP device.** The line said "read before every scan" without saying which input.
    It cannot go straight onto a Pi GPIO.
16. **R6-EARTH's run is longer than the enclosure list says.** PR 653 says 1 m; audit 7 says about 1.4 m. Covered by
    E1-PE's 40 ft.
17. **Nothing is named for A8-A494-4-PR-500** (the red and black 10 AWG lead, "(any)"). E1-PE waits on it. The same
    LAPP family sells red and black by the foot (not read).

## Sellers that blocked scripted reads (the rig was not used)

| Seller | What happened | Lines affected |
|---|---|---|
| Swagelok | Prices need a login | MON6-TC's union, carried at bom-full's $75 |
| Bolt Depot, Zoro | 403 | M5 and M6 tooth washers and nuts in E1-PE and R6-EARTH, about $4.50 estimated in all |
| Abra Electronics | 403 | L402's only 12 V candidate, which doesn't fit anyway |
| motion.com, supplyhouse.com | 403 | none; equals were picked elsewhere |
