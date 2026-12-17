# Reconciliation with parts.csv

Every parts.csv row with a quantity, matched to the BOM lines whose `parts_csv_id` names it. parts.csv prices are its unit low and high times its FT-1 quantity. BOM values include spares and pack rounding, shared among the lines of a merged row by quantity.

## Mapped: counted from the model (74)

| id | parts.csv item | qty | parts.csv FT-1 | BOM shop | BOM outside | BOM - midpoint | lines | from model |
|---|---|---|---|---|---|---|---|---|
| L1 | 400 W single-mode CW fiber laser, 1070 nm | 1.0 | $2,400-$2,700 | $2,400 | $2,400 | -$150 | 1 | 1 |
| L3 | 2-axis scan head, 25 mm aperture, 1064 nm, rated to 1500 W, with optics | 1.0 | $1,286-$1,360 | $1,286 | $1,286 | -$36.86 | 1 | 1 |
| L4 | f-theta lens, f = 254 mm, 1064 nm | 1.0 | $0.00-$540 | $540 | $540 | $270 | 1 | 1 |
| L5b | Scan controller card, RTC4 PCIe (drives XY2-100 heads natively) | 1.0 | $400-$400 | $400 | $400 | $0.00 | 1 | 1 |
| L6 | +-15 V supply for the scan head | 1.0 | $60.00-$150 | $142 | $142 | $37.36 | 2 | 2 |
| L7 | XY2-100 cable, RTC4 laser-connector breakout and DB25 cable to the laser | 1.0 | $50.00-$150 | $151 | $151 | $51.30 | 7 | 7 |
| L8 | Chamber window: 50.8 mm fused silica, 1064 nm V-coat, plus two cover slides | 0.0 | - | $0.00 | $0.00 | $0.00 | 2 | 2 |
| L8b | Chamber window for the box: Ø100 x 5 mm fused silica (Corning 7980), NIR II coat, λ/10, plus two Ø4 in. x 1 mm fused-sil | 1.0 | $1,041-$1,150 | $1,150 | $1,150 | $54.51 | 2 | 2 |
| L9 | Calorimetric power check: 1 kW water-cooled beam dump, flowmeter, a thermocouple tee in each line, 2 banjos on 3 mm spac | 1.0 | $526-$676 | $822 | $822 | $221 | 13 | 10 |
| L12 | Process fiber supports: 80/20 30-3030 mast, boom and drop on the bench right of the laser, cushioned loop clamps on the  | 1.0 | $150-$250 | $300 | $300 | $99.73 | 13 | 12 |
| C1 | PC with a free PCIe slot (Windows) for the RTC4 | 1.0 | $0.00-$1,000 | $1,010 | $1,010 | $510 | 1 | 1 |
| C2 | Raspberry Pi 5, SD card, Winford DIN plate and a DIN 5 V supply (the Pi I/O node's computer) | 1.0 | $100-$140 | $192 | $192 | $72.11 | 5 | 4 |
| C3 | Pi I/O node: MCC 134 thermocouple HAT, MCC 128 analog HAT, 8 Weidmüller MOS 5VTTL/24VDC output modules, 8 DIN relays, 16 | 1.0 | $815-$965 | $532 | $532 | -$358 | 6 | 6 |
| C4 | K3, K4: 24 VDC signal relays (RTC /STOP from the safety chain; argon cut by the room monitor) | 2.0 | $33.22-$33.22 | $200 | $200 | $167 | 2 | 2 |
| C5 | Power supplies: Zaber PS14S-48V37 (48 V 3.75 A, one for both stages), a 24 V 10 A DIN control supply and a 24 to 12 V DI | 1.0 | $212-$356 | $252 | $252 | -$32.26 | 3 | 3 |
| C6 | Control cabinet: 24 x 24 x 8 in steel wall-mount enclosure with its back panel, DIN rails, wiring duct, end brackets, fe | 1.0 | $1,000-$1,500 | $2,405 | $2,405 | $1,155 | 47 | 21 |
| C6b | Cabinet fixes (#408): a braced table under the cabinet (two 30 mm T-slot front legs, a cross-bar the cabinet's bottom bo | 1.0 | $0.00-$500 | $182 | $169 | -$68.35 | 9 | 5 |
| C7 | Thermocouple extensions: a type K miniature in-line socket on each MON6 patch's IM-K-M plug, and type K extension cable  | 1.0 | $45.00-$90.00 | $53.04 | $53.04 | -$14.46 | 2 | 2 |
| M1c | Recoater stage: 101.6 mm, integrated controller, 104 mm/s, 25 N | 0.0 | - | $0.00 | $0.00 | $0.00 | 1 | 1 |
| M1d | Recoater stage: 152.4 mm, integrated controller, 104 mm/s, 25 N | 1.0 | $3,004-$3,004 | $3,018 | $3,018 | $14.30 | 2 | 2 |
| M1e | Recoater chain cabling: right-angle M8 female cordset (PUR 4 x 0.25, 5 m, cut to about 0.8 m) with a field-wireable M8 m | 1.0 | $107-$107 | $61.10 | $61.10 | -$46.00 | 2 | 2 |
| M2 | Piston stage: 20 mm vertical lift, 0.095 um microstep, 100 N | 1.0 | $3,025-$3,025 | $3,028 | $3,028 | $3.30 | 2 | 2 |
| M3 | Moving hopper and blade: bent 304 sheet hopper (MK-08a/b, MK-28a/b, 4 x 3/32 in. blind rivets), silicone-cord blade in i | 1.0 | $80.00-$200 | $153 | $153 | $12.82 | 9 | 9 |
| M4 | FT-0 spreader bar: 48 x 12 x 30 mm, ground edge, cut from 1/2 x 1-1/4 in. ground flat stock, with shims | 0.0 | - | $0.00 | $0.00 | $0.00 | 1 | 1 |
| E1 | 304 stainless NEMA 4X box, 16 x 12 x 8 in, 0.075 in, quarter-turn latch (one more bought: two, moved to the door's front | 1.0 | $694-$1,000 | $722 | $722 | -$125 | 2 | 2 |
| E2 | Vacuum chamber: 12 in aluminium cube frame, five 12 x 12 in blank plates (the top plate is ours, MK-13), two door hinges | 0.0 | - | $0.00 | $0.00 | $0.00 | 5 | 5 |
| E3 | Pump-purge kit: rotary-vane pump, KF-25 valve, hoses, clamps, Pirani gauge | 0.0 | - | $0.00 | $0.00 | $0.00 | 14 | 14 |
| E5 | Cube feedthroughs: 2 x KF-25 multi-pin electrical (heaters, thermocouples, the recoater stage's M8 data and power), KF-2 | 0.0 | - | $0.00 | $0.00 | $0.00 | 9 | 9 |
| E4 | Scan-head frame, 80/20: 30-3030 5.34 m in 16 pieces (rails, cross members, support posts, cross-beams, diagonals, back k | 1.0 | $1,000-$1,500 | $848 | $848 | -$402 | 18 | 18 |
| E7 | 120 mm box fan: ebm-papst 4414 F (24 VDC, 7.4 W, 170 m3/h) with an LZ30-4 finger guard and a bent 2 mm 5052 bracket (thi | 1.0 | $53.70-$75.00 | $134 | $134 | $69.25 | 9 | 5 |
| E8 | Dump water-line glands: 2 x M25 x 1.5 IP68 nylon cable glands (13-18 mm clamping) in the box's right wall, and 2 M25 bla | 1.0 | $15.00-$40.00 | $23.50 | $23.50 | -$4.00 | 2 | 2 |
| H1 | Cartridge heaters, 24 V 50 W, Ø6 x 20 mm (Ø40 bed: 2 in the plate, 2-4 in the well block; FT-1's T3 bed: 4 in the platen | 15.0 | $300-$450 | $300 | $300 | -$75.00 | 1 | 1 |
| H2 | Heater control: PID with thermocouple input, DC SSR, independent limit controller, 24 V supply, contactor | 0.0 | - | $0.00 | $0.00 | $0.00 | 1 | 1 |
| H2b | Heater control for FT-1 and FT-1V: as H2, with a 600 W 24 V supply (Mean Well HRP-600-24, 27 A, PFC) for the T3 bed's 8  | 1.0 | $538-$768 | $1,172 | $1,172 | $519 | 15 | 10 |
| H2c | LRS-350-24 shelf (#408): 2 mm 5052-H32, one bend, 195 mm long; a 97 mm leg under the supply (4 M4 holes, 150 x 50, up in | 0.0 | - | $0.00 | $0.00 | $0.00 | 2 | 2 |
| H5 | Second heater zone (plate and well block controlled apart): SOLO SL4848-VR-D, Crydom D1D20 SSR, heat sink | 1.0 | $256-$276 | $266 | $266 | $0.00 | 3 | 3 |
| H3 | Thermocouples (type K, 3), IP68 cable glands (6), high-temperature wire | 1.0 | $90.00-$160 | $186 | $186 | $61.41 | 10 | 8 |
| H4 | Thermal break and wiper: Macor standoffs, radiation shield, fibreglass rope for the plate edge | 1.0 | $60.00-$140 | $72.33 | $72.33 | -$27.67 | 3 | 3 |
| G1 | Argon regulator / flowmeter (0-70 scfh) | 0.0 | - | $0.00 | $0.00 | $0.00 | 1 | 1 |
| G1b | Argon regulator and flowmeter for 86 L/min: inert-gas cylinder regulator (0-145 psig, CGA-580) + Dwyer RMC-104 rotameter | 1.0 | $390-$467 | $362 | $362 | -$66.90 | 4 | 3 |
| G2 | Argon cylinder rental and first fill (UHP, size 300) | 1.0 | $100-$300 | $400 | $400 | $200 | 1 | 1 |
| G2b | Second size-300 argon cylinder (rental and fill) and a two-cylinder manifold with pigtails: FT-1T3 uses about 1.6 cylind | 1.0 | $260-$700 | $480 | $480 | $0.00 | 6 | 6 |
| G3 | Solenoid valve, bulkheads, 1/4 in. tube and fittings, slot nozzle, exhaust check valve | 0.0 | - | $82.60 | $82.60 | $82.60 | 7 | 7 |
| G3b | FT-1T3's gas plumbing: main solenoid (as G3), 3/8 in. 304 feed tube and bulkhead, 3/8 in. stubs and SS-810-6-6 reducing  | 1.0 | $1,000-$1,606 | $1,343 | $1,343 | $40.31 | 12 | 11 |
| G4 | Exhaust HEPA housing and element | 1.0 | $157-$205 | $179 | $179 | -$2.09 | 3 | 3 |
| G5 | Trace O2 analyzer | 1.0 | $650-$780 | $650 | $650 | -$65.00 | 1 | 1 |
| G6 | Percent-range O2 transmitter on the exhaust (4-20 mA): the trace analyzer stops at 10,000 ppm | 1.0 | $554-$663 | $569 | $569 | -$38.87 | 3 | 2 |
| G7 | 3 x 24 VDC NC solenoid valves (argon low flow in dwells, slow vent, trace-cell isolation) + a needle valve | 1.0 | $527-$577 | $660 | $660 | $108 | 7 | 7 |
| G10 | Gas panel hardware: 1/4 in. 6061 plate on two angles and valve brackets (made), three SS-600-3 tees, male connectors and | 1.0 | $350-$850 | $343 | $229 | -$257 | 8 | 1 |
| G10b | Gas-cylinder process stand, 2 cylinders, 11-gauge steel, control panel on top (the cylinders strapped to its bracket; FT | 1.0 | $522-$522 | $522 | $522 | $0.00 | 1 | 1 |
| G10c | FT-1's supply hose and the RMC-104's inlet adapters: welding-gas hose, EPDM, 1/4 in. ID, 9/16-18 female nuts both ends,  | 1.0 | $38.58-$46.58 | $42.58 | $42.58 | $0.00 | 3 | 3 |
| G10d | FT-0's and FT-1V's panel inlet adapter: CGA 032 (5/8-18 female) x 1/4 FNPT, for the 10 ft hose that ships with the 78595 | 0.0 | - | $0.00 | $0.00 | $0.00 | 1 | 1 |
| S1 | Safety relay (Omron G9SE-201), interlock station (IDEC box, E-stop, key switch, RESET, EMISSION lamp), stack light, wiri | 1.0 | $1,000-$1,000 | $945 | $945 | -$54.58 | 13 | 12 |
| S5 | Direct-opening tongue switches, 2NC/1NO, with operation keys: one on the lid, one on the beam tube | 2.0 | $222-$222 | $239 | $239 | $17.49 | 10 | 10 |
| F1 | 6061 deck plate, well block, plates, rod tube, seals, fasteners | 1.0 | $350-$600 | $2,225 | $1,302 | $1,750 | 87 | 65 |
| F1t | FT-1T3 stock: 6061 for the T3 block (2 x 4 x 6 in.), platen (1 x 2-1/2 x 12 in.), ~7 substrates (1/4 x 2-1/2 x 36 in.),  | 1.0 | $421-$600 | $119 | $57.30 | -$391 | 6 | 1 |
| MON1 | Layer camera: Raspberry Pi HQ Camera (IMX477), 16 mm C-mount lens, Thorlabs FESH1000 short-pass in the camera port (MK-1 | 1.0 | $320-$340 | $819 | $819 | $489 | 8 | 7 |
| MON1b | 8 mm C-mount lens for the layer camera on FT-1's 112 x 51 plate (MON1's 16 mm stays for the Ø40 bed) and its shorter pos | 1.0 | $170-$256 | $176 | $176 | -$37.24 | 2 | 2 |
| MON2 | Raking lights (2, from -x at 15 deg and -y at 30 deg): mounted white LED on an SM1T2 in its port block (MK-21a), a FESH1 | 2.0 | $449-$1,665 | $1,428 | $1,428 | $371 | 4 | 3 |
| MON4 | Coaxial photodiode: short-pass dichroic in place of the head's 45 deg input mirror, FESH1000, bandpass, f = 50 mm double | 1.0 | $1,853-$1,853 | $1,887 | $1,887 | $34.14 | 13 | 9 |
| MON5 | Acoustic emission: resonant 150 kHz sensor with integrated preamp, couplant, 28 V decoupler | 1.0 | $505-$1,183 | $1,015 | $1,015 | $171 | 6 | 5 |
| MON6 | Extra thermocouples: self-adhesive silicone patches, type K (beam tube, window ring) with a miniature plug fitted to eac | 1.0 | $500-$500 | $236 | $236 | -$264 | 4 | 4 |
| MON8 | Digitizer: 8 channels on one clock (photodiode, AE, laser gate, layer marker, power monitor) | 1.0 | $2,999-$3,135 | $2,999 | $2,999 | -$68.00 | 1 | 1 |
| MON8b | PicoScope USB 3.0 cable: straight A to up-angle B, 1 m (the scope's B port is 22.5 mm from the PC's bezel; a straight B  | 1.0 | $57.79-$57.79 | $57.79 | $57.79 | $0.00 | 1 | 1 |
| B1 | Workbench: 72 x 36 in., 1-3/4 in. maple butcher-block top, 2 in. square 14 ga bolted legs adjustable 30 to 42 in. in 2 i | 1.0 | $769-$769 | $769 | $769 | $0.00 | 1 | 1 |
| B2 | Front-post foot plates: 2 x 5/8 in. 6061-T651, 150 x 130 (cut, countersunk for the M12 flat head, 4 x M6 tapped), 8 x M8 | 1.0 | $110-$180 | $102 | $102 | -$43.02 | 9 | 9 |
| B3 | Base-frame hold-downs: 6 x M6 x 55 SHCS up through the bench top, on 30 mm OD fender washers (1.6 mm or thicker), into 6 | 1.0 | $15.00-$30.00 | $18.39 | $18.39 | -$4.11 | 3 | 3 |
| B4 | Laser chocks: 6061 angle, 80 long, 2 mm off the chassis: 4 x 2 x 2 x 1/4 in. and 2 x 1 x 1 x 1/8 in., with 8 x 1/4-20 x  | 1.0 | $40.00-$80.00 | $19.64 | $2.96 | -$40.36 | 4 | 2 |
| B5 | Fiber mast base and wall tie: a 1/2 in. 6061-T651 plate 152 x 145 (cut and tapped) through-bolted to the bench top (4 x  | 1.0 | $150-$230 | $214 | $205 | $24.45 | 19 | 16 |
| B6 | Argon stand anchoring: 4 x Simpson Titen HD THD37400H (3/8 x 4 in., 3-1/4 in. embedment; the stand's 0.406 in. base hole | 1.0 | $100-$140 | $93.92 | $93.92 | -$26.08 | 4 | 3 |
| B7 | Bench floor anchors: 4 anchor clips (3 x 3 x 3/8 in. A36 angle, 2-1/2 in. wide, a 1/2 in. hole and a 13/32 x 1 in. slot) | 1.0 | $90.00-$140 | $63.54 | $41.94 | -$51.46 | 6 | 4 |
| B8 | Threaded inserts for the maple top: E-Z Lok E-Z Knife 400-4 (1/4-20, brass, 25-pack), and a pack for #10-24 | 1.0 | $15.00-$35.00 | $31.98 | $31.98 | $6.98 | 2 | 2 |
| B9 | Cabinet stand and table base plates: 4 x 1/2 in. 6061-T651, 129 x 90 (cut, countersunk, tapped; the back upright's corne | 1.0 | $200-$340 | $110 | $110 | -$160 | 9 | 9 |
| B10 | Base-frame knee braces: 8 x 80/20 30-2565 45 degree supports, two at each support post, each with 2 M8 x 16 SHCS, washer | 1.0 | $218-$218 | $136 | $136 | -$81.69 | 1 | 1 |

## In the BOM but not drawn in the model (33)

| id | parts.csv item | qty | parts.csv FT-1 | BOM shop | BOM outside | BOM - midpoint | lines | from model |
|---|---|---|---|---|---|---|---|---|
| L11 | Water-flow switch for the scan head's aperture cooling (COOLING_FAULT input) | 1.0 | $40.00-$80.00 | $60.00 | $60.00 | $0.00 | 1 | 0 |
| G8 | Sample pump for the trace analyzer, if the box's +5-10 mbar can't push 0.1-1.5 psig through it | 1.0 | $0.00-$791 | $791 | $791 | $396 | 1 | 0 |
| G9 | Purge diffuser low on one wall and a vent with a ball valve through the top of the door (2 bulkheads) | 1.0 | $80.00-$190 | $183 | $183 | $48.27 | 3 | 0 |
| E6 | Door hold-down and relief: two toggle clamps on the box's front wall near the door's front corners (if the delivered doo | 1.0 | $60.00-$200 | $138 | $138 | $7.98 | 2 | 0 |
| S2 | Laser safety glasses, Universal frame (fits over prescription glasses): OD 7+ and EN 207 D LB6 at >950-1080 nm, 59 % VLT | 3.0 | $652-$652 | $652 | $652 | $0.00 | 1 | 0 |
| S3 | Class D extinguisher | 1.0 | $920-$920 | $920 | $920 | $0.00 | 1 | 0 |
| S4 | Room O2-deficiency monitor | 1.0 | $663-$1,275 | $554 | $554 | -$416 | 1 | 0 |
| S6 | Bimetal NC temperature switches, ~75 C (4): stray-beam backstop on the beam tube and window ring | 1.0 | $32.44-$32.44 | $32.72 | $32.72 | $0.28 | 2 | 0 |
| S10 | NOTICE sign (ANSI Z535, 10 x 14 in.) at the strip doors: a Class 1 laser system with an embedded Class 4 laser; service  | 1.0 | $29.92-$29.92 | $29.92 | $29.92 | $0.00 | 1 | 0 |
| S11 | Posted procedures and authorized-user list: two-pocket acrylic wall holder for letter sheets, by the NOTICE sign | 1.0 | $20.00-$60.00 | $43.00 | $43.00 | $3.00 | 1 | 0 |
| S13 | Half-facepiece respirator, 3M 6502QL (medium; size at the fit test) | 2.0 | $86.00-$86.00 | $86.00 | $86.00 | $0.00 | 1 | 0 |
| S14 | P100 particulate filters, 3M 2091, 2 per pack | 3.0 | $45.00-$45.00 | $45.00 | $45.00 | $0.00 | 1 | 0 |
| S15 | Flame-resistant lab coat, Bulwark KNL2 (Nomex IIIA, NFPA 2112, EN 1149-5 antistatic) | 2.0 | $260-$260 | $260 | $260 | $0.00 | 1 | 0 |
| S16 | Nitrile gloves, powder-free, 6 mil, blue (carton) | 2.0 | $34.00-$34.00 | $34.00 | $34.00 | $0.00 | 1 | 0 |
| S17 | Grounding and bonding: a retracting 10 ft cable with two FM-approved clamps (powder container to frame) and two 10 ft gr | 1.0 | $222-$222 | $222 | $222 | $0.00 | 2 | 0 |
| S18 | Non-sparking powder tools: scoop 3 x 8 in. and stiff spatula, aluminum bronze | 1.0 | $387-$387 | $387 | $387 | $0.00 | 2 | 0 |
| S19 | Powder spill kit: Class D agent (Met-L-X, 50 lb pail), its sign, a bronze dustpan, two horsehair brushes, three 5 gal st | 1.0 | $796-$796 | $796 | $796 | $0.00 | 5 | 0 |
| S20 | Vacuum listed for combustible metal dust (Class II Div 1 Group E, NFPA 484): the room's air-powered vacuum, if its namep | 1.0 | $0.00-$3,190 | $3,190 | $3,190 | $1,595 | 1 | 0 |
| S21 | Sealed powder storage: steel cabinet (double wall, 17 x 17 x 22 in.) and a carton of 34 unlined 1 gal steel cans with li | 1.0 | $821-$821 | $821 | $821 | $0.00 | 2 | 0 |
| S22 | Argon cylinder restraint: two-cylinder wall brackets with a strap per cylinder (two, at 1/3 and 2/3 height) | 2.0 | $134-$134 | $134 | $134 | $0.00 | 1 | 0 |
| S23 | O2 monitor bump-test kit: 17.0 % O2 cylinder, regulator and test hood (for S4) | 1.0 | $670-$670 | $670 | $670 | $0.00 | 1 | 0 |
| S24 | Heat: heat-resistant gloves (Showa 8814, to 500 F; 2 pairs) and WARNING HOT SURFACE labels (pack of 5) | 1.0 | $56.03-$56.03 | $56.03 | $56.03 | $0.00 | 2 | 0 |
| S25 | Laser warning labels for the machine: Class 4 DANGER label and 'when open' labels on the lid and beam tube (ANSI Z535.4) | 1.0 | $20.00-$60.00 | $40.00 | $40.00 | $0.00 | 1 | 0 |
| S26 | Lockout/tagout: electrical kit (3 keyed-alike padlocks, hasps, 12 tags, breaker lockouts) and two plug lockouts (the las | 1.0 | $255-$255 | $255 | $255 | $0.00 | 2 | 0 |
| S27 | First aid: ANSI Z308.1 Class B kit (metal case) and a burn kit | 1.0 | $0.00-$211 | $211 | $211 | $106 | 2 | 0 |
| S28 | Eyewash: self-contained gravity station, 15 min flow, ANSI Z358.1, outside the powder enclosure | 1.0 | $0.00-$250 | $250 | $250 | $125 | 1 | 0 |
| F1e | Wire EDM of the T3 block's 112.2 x 51.2 mm R5 bore and its 5 mm overflow slot through 40 mm (outside service) | 1.0 | $350-$1,250 | $800 | $0.00 | $0.00 | 1 | 0 |
| F2a | Shop time for FT-0 (S1 onward): 66-132 h at $65/h | 0.0 | - | $0.00 | $0.00 | $0.00 | 1 | 0 |
| F2b | Shop time for FT-1 (S1 onward): 81-165 h at $65/h | 1.0 | $5,286-$10,749 | $8,017 | $0.00 | $-0.00 | 1 | 0 |
| F2c | Shop time for FT-1V (S1 onward): 114-228 h at $65/h | 0.0 | - | $0.00 | $0.00 | $0.00 | 1 | 0 |
| F2d | Shop time for FT-1T3's 22 pieces: 44-90 h at $65/h (the T3 bed's 17 pieces 66.7 h and the Ø25 set's 5 pieces 23.3 h, exp | 1.0 | $2,874-$5,850 | $4,362 | $0.00 | -$0.01 | 1 | 0 |
| P1 | Inert glovebox for powder loading (if the lab has none free) | 1.0 | $0.00-$2,730 | $2,730 | $2,730 | $1,365 | 1 | 0 |
| L10w | Building chilled-water loop in place of L10 for a water-cooled laser: brazed-plate heat exchanger, pump, control valve,  | 1.0 | $3,500-$5,500 | $3,472 | $3,472 | -$1,028 | 34 | 0 |

## Priced in parts.csv, not in the BOM (1)

| id | parts.csv item | qty | parts.csv FT-1 | BOM shop | BOM outside | BOM - midpoint | lines | from model |
|---|---|---|---|---|---|---|---|---|
| H4b | Four more ceramic standoffs under the T3 block: a second 5/16 in. x 6 in. glass-mica ceramic rod | 1.0 | $68.59-$68.59 | $0.00 | $0.00 | -$68.59 | 0 | 0 |

## In the BOM, not priced in parts.csv (3)

| id | parts.csv item | qty | parts.csv FT-1 | BOM shop | BOM outside | BOM - midpoint | lines | from model |
|---|---|---|---|---|---|---|---|---|
| L10 | BOM lines with no parts.csv row of that id | 0 | - | $0.00 | $0.00 | $0.00 | 2 | 0 |
| build consumables | BOM lines with no parts.csv row of that id | 0 | - | $1,488 | $1,497 | $1,488 | 16 | 0 |
| made parts, ordered finished | BOM lines with no parts.csv row of that id | 0 | - | $129 | $7,845 | $129 | 75 | 75 |

