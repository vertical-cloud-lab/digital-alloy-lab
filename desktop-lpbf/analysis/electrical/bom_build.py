"""Writes desktop-lpbf/electrical-bom.csv (every electrical part with price, URL and fetch time, and the bom.csv line it
replaces or adds to) and analysis/out/electrical/bom_summary.md (totals by bom.csv line and the proposed bom.csv rows).

Prices were read on 2026-11-22 (UTC) by the research agents of this PR from the URLs given; "estimate" rows are marked
and say what they are based on. Packs are priced as packs (qty 1 = one pack).

Run: /tmp/venv/bin/python desktop-lpbf/analysis/electrical/bom_build.py
"""
import csv
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis" / "out" / "electrical"
AD = "https://www.automationdirect.com/pn/"
T = "2026-11-22T"
T2 = "2026-11-23T"

# id, bom line (replaces / adds to), group, item, maker, part number, qty, unit USD, basis, url, fetched, notes
P = [
    # ---- E1 power distribution (PB1)
    ("E1-01", "E1 (new)", "Power distribution", "Main disconnect, UL 98, 3P 30 A, 100 kA SCCR with class J fuses", "Socomec", "22013003 (SIRCO M Compact)", 1, 75.00, "fetched", AD + "22013003", T + "06:03Z", "alternative ABB OT40F3 (UL 508) $75.05 + OHB45J6 $72.22 + OXS6X105 $4.12"),
    ("E1-02", "E1 (new)", "Power distribution", "Disconnect handle, red/yellow, padlockable in OFF, side mount", "Socomec", "147E1111", 1, 27.00, "fetched", AD + "147E1111", T + "06:03Z", ""),
    ("E1-03", "E1 (new)", "Power distribution", "Handle shaft 150 mm, 5 x 5 mm", "Socomec", "14070515", 1, 7.00, "fetched", AD + "14070515", T + "06:03Z", ""),
    ("E1-04", "E1 (new)", "Power distribution", "UL 489 MCB 2P 15 A D curve (Q1 laser, Q2 UPS + heater supply)", "Eaton", "FAZ-D15-2-NA", 2, 79.00, "fetched", AD + "FAZ-D15-2-NA", T + "05:58Z", "back-ordered at fetch; 14 kA"),
    ("E1-05", "E1 (new)", "Power distribution", "UL 489 MCB 1P 15 A C curve (F-heat 24 V DC)", "Eaton", "FAZ-C15-1-NA-SP", 1, 40.00, "fetched", AD + "FAZ-C15-1-NA-SP", T + "05:56Z", "277 VAC / 48 VDC; was 2 with Q3, which is now E1-12"),
    ("E1-06", "E1 (new)", "Power distribution", "UL 489 MCB 1P 6 A C curve (Q4 blower)", "Eaton", "FAZ-C6-1-NA-SP", 1, 40.00, "fetched", AD + "FAZ-C6-1-NA-SP", T + "05:56Z", ""),
    ("E1-07", "E1 (new)", "Power distribution", "UL 489 MCB 1P 10 A C curve (48 V servo bus)", "Eaton", "FAZ-C10-1-NA-SP", 1, 40.00, "fetched", AD + "FAZ-C10-1-NA-SP", T + "05:56Z", "rated 48 VDC: set the bus at 48 V, or use a 2-pole (96 VDC)"),
    ("E1-08", "E1 (new)", "Power distribution", "Contactor 9 A, 24 VDC coil (KM0 laser mains, KM1 pump, KM2 blower)", "WEG", "CWB9-11-30C03", 3, 41.00, "fetched", AD + "CWB9-11-30C03", T + "06:04Z", "UL 508, 5 kA SCCR"),
    ("E1-09", "E1 (new)", "Power distribution", "Overload relay for the 1/2 hp pump (7 A)", "WEG", "RW17-1D3 class", 0, 50.00, "estimate", "", "", "qty 0 (2026-11-23): the nXDS6i's integral controller drives and protects its own motor (manual A73501880 p.11)"),
    ("E1-10", "E1 (new)", "Power distribution", "PB1 enclosure 16 x 12 x 6 in, steel, NEMA 12", "McMaster-Carr", "7812K class (16 x 12 x 6)", 1, 230.00, "estimate", "", "", "estimate from 7812K14 10 x 12 x 6 in at $194.78 (mcmaster-parts.csv); replaces C6"),
    ("E1-12", "E1 (new)", "Power distribution", "UL 489 MCB 2P 10 A D curve (Q3: nXDS6i pump at 208 V L1-L2; Edwards asks for a time-lag breaker and 10 A supply protection)", "Eaton", "FAZ-D10-2-NA", 1, 79.00, "estimate", "", "", "priced as FAZ-D15-2-NA (same family, read 2026-11-22); not fetched"),
    ("E1-11", "E1 (new)", "Power distribution", "Filter fan 27 CFM 24 VDC, NEMA 12 (PB1)", "Fandis", "FF12D24UN", 1, 95.00, "fetched", "https://www.automationdirect.com/adc/shopping/catalog/enclosure_thermal_management_-a-_lights", T + "06:01Z", "plus an exhaust grille (not priced)"),
    # ---- E2 DC supplies
    ("E2-01", "C4 (replaces SDR-480-24)", "DC supplies", "+24 V CTRL, 10 A DIN, PFC, DC-OK relay", "Mean Well", "SDR-240-24", 1, 104.38, "fetched", "https://www.trcelectronics.com/products/mean-well-sdr-240-24", T + "05:37Z", "63 x 125.2 x 113.5 mm; the SDR-480 is 128.5 mm deep"),
    ("E2-02", "C4", "DC supplies", "+48 V SERVO, 5 A DIN, PFC", "Mean Well", "SDR-240-48", 1, 104.38, "fetched", "https://www.trcelectronics.com/products/mean-well-sdr-240-48", T + "05:38Z", "alternative Teknic IPC-5 75 V with regen control, $253"),
    ("E2-03", "C4", "DC supplies", "+24 V GALVO, 3.83 A DIN (basiCube 20: 24 V, <= 2.6 A)", "Mean Well", "HDR-100-24", 1, 38.18, "fetched", "https://www.trcelectronics.com/products/mean-well-hdr-100-24", T + "05:40Z", ""),
    ("E2-04", "C4", "DC supplies", "24 V -> 5 V 6 A DC-DC for the Pi 5 (PB2)", "Mean Well", "DDR-30G-5", 1, 35.36, "fetched", "https://www.trcelectronics.com/products/mean-well-ddr-30g-5", T + "05:38Z", ""),
    ("E2-05", "C4", "DC supplies", "4-channel 24 V electronic circuit breaker, 1-10 A per channel", "Phoenix Contact", "2906032 (CBMC E4 24DC/1-10A NO)", 1, 122.41, "fetched", "https://octopart.com/part/phoenix-contact/2906032", T + "05:38Z", "aggregator price"),
    # ---- E3 controllers
    ("E3-01", "C3 (replaces)", "Motion", "ClearCore I/O and motion controller (4 axes step/dir, 13 I/O, Ethernet)", "Teknic", "CLCR-4-13", 1, 105.00, "fetched", "https://teknic.com/clcr-4-13/", T + "05:50Z", ""),
    ("E3-02", "C3", "Motion", "DIN rail kit for ClearCore", "Teknic", "DIN-MNT", 1, 21.00, "fetched", "https://teknic.com/wp-json/wc/store/products?sku=DIN-MNT", T + "05:36Z", ""),
    ("E3-03", "C3", "Motion", "ClearPath controller cable, 10 ft", "Teknic", "CPM-CABLE-CTRL-MU120", 2, 26.00, "fetched", "https://teknic.com/cpm-cable-ctrl-mu120/", T + "05:50Z", ""),
    ("E3-04", "C3", "Motion", "ClearPath DC power cable, 10 ft", "Teknic", "CPM-CABLE-PWR-MS120", 2, 21.00, "fetched", "https://teknic.com/cpm-cable-pwr-ms120/", T + "05:50Z", "cut the Sabre end for the Mean Well supply"),
    ("E3-05", "C3", "Motion", "Stepper drive 0.3-7 A/phase (set by a resistor), 18-80 VDC, step/dir (dosing roller)", "Geckodrive", "G201X", 1, 117.00, "fetched", "https://www.geckodrive.com/products/g201x", "2026-12-09", "D8 (2026-12-09, decisions.md item 3, no PRC-made control electronics): replaces AutomationDirect SureStep STP-DRV-4830 ($99; made in China or Vietnam, AutomationDirect). Geckodrive: all its products are made in the USA. Bolts to a plate (its heat sink), not to DIN rail: +$18"),
    ("E3-06", "C5 (replaces MAX31856 boards)", "PLC", "Productivity1000 CPU, Ethernet, Modbus TCP", "AutomationDirect", "P1-540", 1, 237.00, "fetched", AD + "P1-540", T + "05:55Z", ""),
    ("E3-07", "C5", "PLC", "16-point 12-24 VDC input module", "AutomationDirect", "P1-16ND3", 2, 49.00, "fetched", AD + "P1-16ND3", T + "05:56Z", ""),
    ("E3-08", "C5", "PLC", "8-point 12-24 VDC sourcing output module, 1 A/pt", "AutomationDirect", "P1-08TD2", 4, 43.00, "fetched", AD + "P1-08TD2", T + "05:57Z", "P1-16TD2 not found; P1-15TD2 back-ordered"),
    ("E3-09", "C5", "PLC", "4-channel thermocouple module, 16-bit", "AutomationDirect", "P1-04THM", 1, 172.00, "fetched", AD + "P1-04THM", T + "05:55Z", ""),
    ("E3-10", "C5", "PLC", "8-channel 4-20 mA input module", "AutomationDirect", "P1-08ADL-1", 1, 128.00, "fetched", AD + "P1-08ADL-1", T + "05:56Z", ""),
    ("E3-11", "C5", "PLC", "4-channel 0-10 V input module (Pirani)", "AutomationDirect", "P1-04ADL-2", 1, 95.00, "estimate", AD + "P1-04ADL-1", T + "05:55Z", "price of the current version P1-04ADL-1; the voltage version not fetched"),
    ("E3-12", "C5", "PLC", "4-channel 0-10 V output module (blower speed)", "AutomationDirect", "P1-04DAL-2", 1, 118.00, "fetched", AD + "P1-04DAL-2", T + "05:55Z", ""),
    ("E3-13", "C5", "PLC", "10-pin terminal blocks for 8-pt and analog modules", "AutomationDirect", "P1-10RTB", 7, 7.50, "fetched", AD + "P1-10RTB", T + "05:56Z", "if not included with the modules"),
    ("E3-14", "C5", "PLC", "18-pin terminal blocks for the 16-pt modules", "AutomationDirect", "P2-RTB", 2, 10.00, "fetched", AD + "P2-RTB", T + "05:56Z", "back-ordered at fetch"),
    ("E3-15", "S1 (replaces G9SE-201)", "Safety", "Safety controller, 26 inputs, 2 OSSD pairs (4 outputs 0.5 A), expandable", "Banner", "XS26-2", 1, 1093.01, "fetched", "https://www.digikey.com/en/products/detail/banner-engineering-corporation/XS26-2/10654217", T + "05:35Z", "45 x 110 x 129 mm: needs the 4U drawer"),
    ("E3-16", "S1", "Safety", "Safety input expansion, 16 inputs", "Banner", "XS16si", 1, 464.00, "fetched", "https://www.digikey.com/en/products/result?keywords=XS16SI", T + "05:35Z", ""),
    ("E3-17", "S1", "Safety", "Safety output expansion, 2 dual-channel outputs (0.75 A)", "Banner", "XS2so", 1, 370.00, "fetched", "https://www.digikey.com/en/products/result?keywords=XS2SO", T + "06:00Z", ""),
    ("E3-18", "S1", "Safety", "USB configuration cable", "Banner", "SC-USB2", 1, 17.00, "fetched", "https://www.digikey.com/en/products/result?keywords=SC-USB2", T + "05:45Z", ""),
    ("E3-19", "S1", "Safety", "Safety contactor 9 A, mirror contacts, 24 VDC (K3A, K3B servo bus; K4, K5 laser loop)", "WEG", "CWBS9-33-30C03", 4, 108.00, "fetched", AD + "CWBS9-33-30C03", T + "06:03Z", "3 NO poles + 3 NO / 3 NC mirror; DC-1 not listed: put poles in series on DC"),
    ("E3-20", "new", "Network", "Industrial unmanaged Ethernet switch, 8 ports, 12-48 VDC", "AutomationDirect STRIDE", "SE3-SW8U", 1, 124.00, "fetched", AD + "SE3-SW8U", T + "05:56Z", ""),
    ("E3-21", "C1 (adds to)", "Laser interface", "D-sub 15 to terminal DIN module (RTC6 laser connector)", "AutomationDirect", "ZL-RTB-DB15", 1, 48.50, "fetched", "https://www.automationdirect.com/adc/shopping/catalog/wire_-a-_cable_termination/ziplink_pre-wired_connection_cables_-a-_modules/connector_-a-_communications_modules_(complete_list)/zl-rtb-db15", T + "05:43Z", ""),
    ("E3-22", "C1", "Laser interface", "D-sub 15 cable, 2 m", "AutomationDirect", "ZL-DB15-CBL-2", 1, 16.50, "fetched", "https://www.automationdirect.com/adc/shopping/catalog/wire_-a-_cable_termination/ziplink_pre-wired_connection_cables_-a-_modules/connector_cables_(complete_list)/zl-db15-cbl-2", T + "05:47Z", ""),
    ("E3-23", "C1", "Laser interface", "IPG interface cable / mating plug (24-pin circular in the 2012 YLR guide)", "IPG", "ask IPG", 1, 0.00, "quote", "", "", "U3 pinout still owed by IPG"),
    # ---- E4 heater chain
    ("E4-01", "H2 (replaces D1D12)", "Heater", "DC SSR 20 A, 1-100 VDC load, 3.5-32 VDC control", "Sensata-Crydom", "D1D20", 1, 93.36, "fetched", "https://www.digikey.com/en/products/detail/sensata-crydom/D1D20/7525", T + "05:44Z", "100 mOhm max: up to 10.8 W at 10.4 A"),
    ("E4-02", "H2", "Heater", "SSR heat sink 1.5 C/W, through the PB1 wall", "Sensata-Crydom", "HS151", 1, 49.32, "fetched", "https://thepartsdirect.com/part/hs151~crydom", T + "05:43Z", "aggregator price"),
    ("E4-03", "H2", "Heater", "Safety contactors K1 (safety controller) and K2 (CN708), 12 A, mirror contacts, 24 VDC", "WEG", "CWBS12-33-30C03", 2, 120.00, "fetched", AD + "CWBS12-33-30C03", T + "06:03Z", "3 poles in series for 24 VDC 10.4 A"),
    ("E4-04", "H2", "Heater", "Plate < 50 C relay on the edge TC (2nd door channel): 1/32 DIN temperature controller (48 x 24), thermocouple in, two relays, 24 VDC", "AutomationDirect SOLO", "SL4824-RR-D", 1, 128.00, "fetched", AD + "SL4824-RR-D", "2026-12-09", "D8 (2026-12-09, decisions.md item 3, no PRC-made control electronics): replaces Omron K8DT-TH1CD ($240.25; made in China per Farnell, RS and Elfa; 19-week lead time). Made in India (AutomationDirect). Panel mount (45 x 22.2 mm cutout) in PB1's door, not DIN rail; confirm the type K input and output 2 as an alarm on its manual: -$112.25"),
    ('E4-05', 'H3 (exists)', 'Heater', 'Module fan 80 mm 24 VDC with tach (heat.md)', 'Sanyo Denki', '9GA0824P6G001', 0, 26.9, 'fetched', 'https://www.digikey.com/en/products/result?keywords=9GA0824P6G001', '2026-11-22T06:00Z', 'qty 0: bom.csv H3 already carries a module fan (McMaster 1939K12)'),
    ("E4-06", "H1 (adds to)", "Heater", "Chamber-wall and filter-cake thermocouples (type K)", "McMaster-Carr", "3871K606", 2, 148.67, "fetched (repo)", "https://www.mcmaster.com/3871K606/", "2026-11-17", "options-mcmaster.csv"),
    # ---- E5 safety devices
    ("E5-01", "S2 (replaces D4JL)", "Safety", "Guard lock, spring lock / power to unlock, 1,400 N, 24 VDC", "IDEC", "HS5L-VC44M-G", 1, 254.19, "fetched", "https://www.digikey.com/en/products/result?keywords=HS5L-VC44M-G", T + "05:39Z", "the D4JL was out of stock (S2)"),
    ("E5-02", "S2", "Safety", "Straight actuator key for HS5L", "IDEC", "HS9Z-A51", 1, 11.60, "fetched", "https://www.digikey.com/en/products/result?keywords=HS9Z-A51", T + "05:45Z", ""),
    ("E5-03", "S2 (adds to)", "Safety", "Guard-position interlock, separate from the lock (2NC + 1NO)", "IDEC", "HS6B-12B05", 1, 123.45, "fetched", "https://www.digikey.com/en/products/result?keywords=HS6B-12B05", T + "05:47Z", "tongue type; a coded non-contact sensor is better against defeat (ISO 14119)"),
    ("E5-04", "S3 (adds to)", "Safety", "E-stop 40 mm, 2NC (guard front, gas module)", "IDEC", "XW1E-BV402M-R", 2, 36.62, "fetched", "https://wolfautomation.com/e-stop-22mm-non-illuminated-2nc", T + "05:35Z", "~81 days from the maker at fetch"),
    ("E5-05", "S3", "Safety", "E-stop enclosures (yellow, 1 hole)", "AutomationDirect", "class", 2, 25.00, "estimate", "", "", "not fetched"),
    ("E5-06", "new", "Safety", "Chamber-at-ambient differential pressure switch (+/-5 mbar)", "Dwyer", "1950 class", 1, 120.00, "estimate", "", "", "not fetched"),
    ("E5-07", "S4 (adds to)", "Safety", "HOT lamp, amber 22 mm 24 V LED", "AutomationDirect", "ECX2053-24L", 1, 6.25, "fetched", AD + "ECX2053-24L", T + "06:05Z", ""),
    # ---- E6 feedthroughs and wire
                ('E6-01', 'H1 (replaces the potted exit / LEMO envelope)', 'Feedthrough', 'Single Chromel lead weld-in, 6.27 mm sleeve, -269 to 450 C (3 per module: control, edge, limit +)', 'Solid Sealing Technology', 'FA11631', 9, 44.0, 'fetched', 'https://www.solidsealing.com/products/1851/Thermocouple-Single-Spade-Lead-Chromel-Conductor-Weld-In/', '2026-11-22T05:42Z', 'the compact route: six TC leads + one 4-pin power part fit a ~28-30 mm rod-end face (A2 layout estimate)'),
    ('E6-02', 'H1', 'Feedthrough', 'Single Alumel lead weld-in, 6.27 mm sleeve (3 per module)', 'Solid Sealing Technology', 'FA11632', 9, 44.0, 'fetched', 'https://www.solidsealing.com/products/1849/Thermocouple-Single-Spade-Lead-Alumel-Conductor-Weld-In/', '2026-11-22T05:42Z', ''),
    ('E6-03', 'H1', 'Feedthrough', '4-pin 0.81 mm Cu weld-in, 16 A per pin, 2 kV, 12.62 mm sleeve (heater power, 2 pins per pole)', 'Solid Sealing Technology', 'FA10443', 3, 92.0, 'fetched', 'https://www.solidsealing.com/products/1284/4-Pin-0-032-Inch-Diameter-Copper-Conductors-2kV-16-Amp-0-5-Inch-Weld-in-feedthrough/', '2026-11-22T05:42Z', '5.2 A per pin at L75'),
    ('E6-03a', 'H1 (alternative)', 'Feedthrough', 'Type K 3-pair weld-in, 22.1 mm flange (needs a ~40 mm rod-end block)', 'Solid Sealing Technology', 'FA23474', 0, 265.5, 'fetched', 'https://www.solidsealing.com/products/1956/Thermocouple-Type-K-3-Pair-26482-Circular-Style-Weld-In-Without-Plug/', '2026-11-22T05:40Z', 'qty 0: alternative; plug sold separately; with FA10594 (2 x 27 A, 18.97 mm sleeve, $57.50)'),
    ('E6-03b', 'H1 (alternative)', 'Feedthrough', 'Type K 3 pairs on KF16 + 2 x 27 A Cu on KF16 (two KF16 ports on a rod-end block)', 'Solid Sealing Technology', 'FA14198 + FA11643', 0, 417.5, 'fetched', 'https://www.solidsealing.com/products/listings.cfm?mainCat=1&subCatID=3&mount=KF16&thermocoupleType=K', '2026-11-22T06:11Z', 'qty 0: alternative; $309.50 + $108'),
    ("E6-04", "M6 (adds to)", "Feedthrough", "2-pin 27 A Cu on KF16 (only if the LED bar stays inside)", "Solid Sealing Technology", "FA11643", 0, 108.00, "fetched", "https://www.solidsealing.com/products/listings.cfm?mainCat=1&subCatID=1&mount=KF16", T + "05:43Z",
     "not bought since 2026-12-09: the layer light is outside the chamber, behind the back-wall window (decisions.md item 7)"),
    ("E6-05", "H1", "Wire", "22 AWG Kapton-insulated silver-plated Cu, 30 ft (in-vacuum joints)", "Accu-Glass Products", "100712", 1, 68.00, "fetched", "https://www.accuglassproducts.com/wire-and-cable/kapton-insulated/stranded-wires", T + "05:56Z", "250 C bakeable"),
    ("E6-06", "H1", "Wire", "Type K extension, shielded, FEP, PLTC, per ft", "TE Wire & Cable", "THMWK-UL-20-1S-F-1", 40, 1.59, "fetched", "https://www.automationdirect.com/adc/shopping/catalog/bulk_wire_-a-_cable/process_-a-_instrumentation_cable", T + "05:57Z", "5 TCs x ~2.5 m"),
    ("E6-07", "H1", "Wire", "Type K mini connectors, panel jack + plug pairs", "DwyerOmega", "SMPW-K-M / SMPW-K-F class", 6, 12.00, "estimate", "", "", "not fetched"),
    ("E6-08", "A1 (adds to)", "Wire", "M12 A-coded 4-pole PUR shielded cordset, 5 m", "Murrelektronik", "7000-13201-3310500", 12, 33.00, "fetched", "https://www.automationdirect.com/adc/shopping/catalog/cables_(terminated)", T + "06:02Z", "sensors, lamps, shutter"),
    ("E6-09", "new", "Wire", "Bulk wire: 10 AWG feeder (3 m), 14 AWG MTW (15 m), 16 AWG heater pair (3 m), 18-22 AWG control", "various", "class", 1, 120.00, "estimate", "", "", "not fetched"),
    # ---- E7 dock
    ('E7-01', 'D1 (alternative)', 'Dock', 'Han-Modular docking frame, floating, 4 modules', 'HARTING', '09140161701', 0, 9.56, 'fetched', 'https://www.digikey.com/en/products/result?keywords=09140161701', '2026-11-22T05:45Z', "PR 318 uses a Staubli CombiTac (quote); this is the priced equivalent; qty 0: D1 carries PR 318's Staubli CombiTac (estimate $1,500-5,000); the tray half must match the Shuttle's dock half"),
    ('E7-02', 'D1 (alternative)', 'Dock', 'Han-Modular carrier frame', 'HARTING', '09140161711', 0, 9.72, 'fetched', 'https://www.digikey.com/en/products/result?keywords=09140161711', '2026-11-22T05:45Z', "qty 0: D1 carries PR 318's Staubli CombiTac (estimate $1,500-5,000); the tray half must match the Shuttle's dock half"),
    ('E7-03', 'D1 (alternative)', 'Dock', 'Float washers', 'HARTING', '09140009936', 0, 1.05, 'fetched', 'https://www.digikey.com/en/products/result?keywords=09140009936', '2026-11-22T05:45Z', "qty 0: D1 carries PR 318's Staubli CombiTac (estimate $1,500-5,000); the tray half must match the Shuttle's dock half"),
    ('E7-04', 'D1 (alternative)', 'Dock', 'Han C 3-position modules (male + female) for L1, L2, N and 2 x PE', 'HARTING', '09140033001 / 09140033101', 0, 9.32, 'fetched', 'https://www.digikey.com/en/products/result?keywords=09140033001', '2026-11-22T05:45Z', "40 A contacts; PE in the leading position is to be confirmed; qty 0: D1 carries PR 318's Staubli CombiTac (estimate $1,500-5,000); the tray half must match the Shuttle's dock half"),
    ('E7-05', 'D1 (alternative)', 'Dock', 'Han C crimp contacts, 10 AWG', 'HARTING', '09320006108', 0, 4.05, 'fetched', 'https://www.digikey.com/en/products/result?keywords=09320006108', '2026-11-22T05:46Z', "qty 0: D1 carries PR 318's Staubli CombiTac (estimate $1,500-5,000); the tray half must match the Shuttle's dock half"),
    ('E7-06', 'D1 (alternative)', 'Dock', 'Han DD 12-position modules (male + female), signals', 'HARTING', '09140123001 / 09140123101', 0, 7.95, 'fetched', 'https://www.digikey.com/en/products/result?keywords=09140123001', '2026-11-22T05:46Z', "$8.07 / $7.82; qty 0: D1 carries PR 318's Staubli CombiTac (estimate $1,500-5,000); the tray half must match the Shuttle's dock half"),
    ('E7-07', 'D1 (alternative)', 'Dock', 'Han DD contacts, RJ45 module, pneumatic module', 'HARTING', 'class', 0, 136.0, 'estimate', '', '', "not found at DigiKey; qty 0: D1 carries PR 318's Staubli CombiTac (estimate $1,500-5,000); the tray half must match the Shuttle's dock half"),
    # ---- E8 pneumatics
    ('E8-01', 'A3 (alternative)', 'Pneumatics', '5/2 single-solenoid valve, 24 VDC 0.95 W (door, latches, drawbar)', 'Mindman', '100818015324002 (MVSC1-180-4E1-DC24)', 0, 31.0, 'fetched', 'https://www.automationdirect.com/pn/100818015324002', '2026-11-22T05:49Z', 'qty 0: A3 carries the SMC parts; this is a cheaper alternative'),
    ('E8-02', 'A3 (alternative)', 'Pneumatics', '4-station manifold', 'Mindman', '100018093044002 (MVSC1-180-5B4)', 0, 17.0, 'fetched', 'https://www.automationdirect.com/pn/100818015324002', '2026-11-22T05:49Z', 'back-ordered to 2026-11-24; qty 0: A3 carries the SMC parts; this is a cheaper alternative'),
    ('E8-03', 'A3 (alternative)', 'Pneumatics', 'Rotary actuator 20 mm, 0-190 deg (chamber door)', 'Mindman', 'MCRQ220ANPT', 0, 245.0, 'fetched', 'https://www.automationdirect.com/adc/shopping/catalog/pneumatic_components/pneumatic_rotary_actuators_-a-_grippers', '2026-11-22T05:53Z', 'SMC CRQ2 not priced; qty 0: A3 carries the SMC parts; this is a cheaper alternative'),
    ('E8-04', 'A3 (alternative)', 'Pneumatics', 'Compact cylinder 3/4 in. bore, 1/2 in. stroke (draw latches)', 'NITRA', 'C12005D', 0, 60.0, 'fetched', 'https://www.automationdirect.com/adc/shopping/catalog/pneumatic_components/pneumatic_air_cylinders', '2026-11-22T05:53Z', '142 N at 0.5 MPa vs 157 N for the 20 mm class in robot-ops.md; qty 0: A3 carries the SMC parts; this is a cheaper alternative'),
    ('E8-05', 'A3 (adds to)', 'Pneumatics', 'Auto switches (door open/closed, two latches, drawbar)', 'SMC', 'D-M9B', 2, 37.1, 'fetched (repo)', 'robot-tooling.csv', '', "robot-ops.md; two for the rotary actuator; A3's latch cylinders already carry theirs"),
    ('E8-06', 'A3 (adds to)', 'Pneumatics', 'Air pressure switch', 'Metal Work', '5U11S101', 1, 57.0, 'fetched', 'https://www.automationdirect.com/adc/shopping/catalog/pneumatic_components/pneumatic_air_preparation_(frl-filters,_regulators,_lubricators)/air_prep_pressure_switches/5u11s101', '2026-11-22T05:54Z', ''),
    ('E8-07', 'A3 (alternative)', 'Pneumatics', 'Filter-regulator 1/8 NPT', 'NITRA', 'AFR2-2133', 0, 68.0, 'fetched', 'https://www.automationdirect.com/adc/shopping/catalog/pneumatic_components/pneumatic_air_preparation_(frl-filters,_regulators,_lubricators)', '2026-11-22T05:54Z', 'qty 0: A3 carries the SMC parts; this is a cheaper alternative'),
    ('E8-08', 'A3 (adds to)', 'Pneumatics', 'Lockable 3/2 shut-off, exhausts downstream (LOTO)', 'NITRA', 'ARV-21', 1, 38.5, 'fetched', 'https://www.automationdirect.com/adc/shopping/catalog/pneumatic_components/pneumatic_air_preparation_(frl-filters,_regulators,_lubricators)', '2026-11-22T05:54Z', ''),
    # ---- E9 enclosures, DIN hardware, sensors, misc
    ("E9-01", "C6 (replaces)", "Enclosure", "4U rack drawer, ~403 x 368 mm inside", "Middle Atlantic", "UD4 class", 1, 240.00, "estimate", "https://www.cdw.com/product/middle-atlantic-ud-3ru-utility-rack-mounted-drawer-14.5in-depth-rack-draw/415703", T + "05:37Z", "UD3 (3U) is $217.80; the 4U price not fetched"),
    ("E9-02", "C6", "Enclosure", "PB2 box on the optics bridge, polycarbonate IP66, 160 x 90 x 60.5 mm, with a DIN rail strip and glands", "Hammond", "1554JGY", 1, 40.00, "estimate", "", "", "box GBP 14.50 (search snippet, 2026-11-23) + rail and glands; not fetched"),
    ("E9-03", "C6", "Enclosure", "Drawer fan 80 mm 24 VDC", "Sanyo Denki", "9GA0824P6G001", 1, 26.90, "fetched", "https://www.digikey.com/en/products/result?keywords=9GA0824P6G001", T + "06:00Z", "60.8 CFM free air"),
    ("E9-04", "C6", "DIN hardware", "Feed-through terminal blocks, pack of 100", "AutomationDirect", "DN-T12-A", 1, 75.00, "fetched", AD + "DN-T12-A", T + "05:58Z", ""),
    ("E9-05", "C6", "DIN hardware", "Ground terminal blocks, pack of 50", "AutomationDirect", "DN-G10", 1, 232.00, "fetched", AD + "DN-G10", T + "06:04Z", ""),
    ("E9-06", "C6", "DIN hardware", "End brackets, pack of 50", "AutomationDirect", "DN-EB35", 1, 79.00, "fetched", AD + "DN-EB35", T + "05:56Z", ""),
    ("E9-07", "C6", "DIN hardware", "35 mm DIN rail 1 m, pack of 10", "AutomationDirect", "DN-R35S1", 1, 42.50, "fetched", AD + "DN-R35S1", T + "05:56Z", ""),
    ("E9-08", "C6", "DIN hardware", "Wire duct 25 x 57 mm, 2 m", "Iboco", "T1E-1022G-1", 2, 24.50, "fetched", "https://www.automationdirect.com/adc/shopping/catalog/wire_-a-_cable_management/wire_duct/narrow_finger_wall", T + "06:04Z", ""),
    ("E9-09", "C6", "DIN hardware", "Ferrules 18 AWG, pack of 500", "Z+F", "V30AE000009", 1, 10.50, "fetched", "https://www.automationdirect.com/adc/shopping/catalog/wire_-a-_cable_termination/wire_end_connectors/insulated_ferrules", T + "06:04Z", ""),
    ("E9-10", "new", "Sensors", "Inductive M8 sensors, Z home (top) and lower limit: PNP NO, 3 mm flush, 10-30 VDC, 40 mm, M8 3-pin", "AutomationDirect", "KSE-AP-3F", 2, 33.50, "fetched", AD + "KSE-AP-3F", T2 + "22:48Z", "spec cdn.automationdirect.com/static/specs/proxkse.pdf"),
    ("E9-17", "new", "Sensors", "Magnetic-field sensors, recoater home and far over-travel, through the chamber's back wall: M12, PNP NO, 10-65 VDC, 62 mm", "Turck", "BIM-M12E-AP4X-H1141", 2, 120.00, "estimate", "https://www.turck.us/datasheet/_us/edb_1579913_eng_us.pdf", T2 + "22:48Z", "range 59 mm with DMR20-10-4, 90 mm with DMR31-15-5 (datasheet); price not found"),
    ("E9-18", "new", "Sensors", "Actuating magnets for E9-17, on the recoater carriage block", "Turck", "DMR20-10-4", 2, 15.00, "estimate", "", "", "not fetched; the model draws a Ø12 x 3 stand-in"),
    ("E9-19", "new", "Sensors", "Sensor mounts: 2 x 20 mm T-slot posts 0.21 m, 2 clamps, Z bracket and flag (6061, shop-made)", "shop", "-", 1, 60.00, "estimate", "", "", "material and T-slot"),
    ('E9-11', 'G7 (exists)', 'Sensors', 'Convection gauge with controller and analog out, 1e-4 to 1000 Torr, KF16', 'Kurt J. Lesker', 'KJL275800 (275i)', 0, 515.0, 'fetched', 'https://www.lesker.com/newweb/gauges/convection_kjlc_2.cfm', '2026-11-22T05:59Z', 'needs a KF16 port (model patch); qty 0: G7 now carries a Pirani gauge; alternative'),
    ('E9-12', 'D2 (exists)', 'UPS', 'UPS 1,440 VA / 1,440 W, 2U, 5-15P', 'Eaton', '5PX1500RTG2', 0, 1137.99, 'fetched', 'https://www.cdw.com/', '2026-11-22T05:35Z', "CDW price; eaton.com list $1,367.10 (read 05:35Z); PR 318's Vertiv GXT5LI-1500 is $2,706.99; qty 0: bom.csv D2 carries this UPS"),
    ('E9-13', 'D2 (adds to, optional)', 'UPS', 'UPS network card (power-cut signal to the Pi)', 'Eaton', 'NETWORK-M3', 1, 462.99, 'fetched', 'https://www.cdw.com/product/eaton-cybersecure-gigabit-network-m3-card/7599719', '2026-11-22T05:36Z', 'or USB to the Pi (free); optional: USB to the Pi does the same for free'),
    ("E9-14", "new", "Bonding", "Tinned braided bonding straps with lugs (8)", "various", "class", 1, 60.00, "estimate", "", "", "not fetched"),
    ("E9-15", "new", "Bonding", "ESD wrist strap", "Desco", "09060", 1, 10.16, "fetched", "https://www.digikey.com/en/products/result?keywords=09060", T + "06:05Z", ""),
    ("E9-20", "G7 (adds to)", "Vacuum", "KF-25 tee, 304 SS (Pirani on the vacuum line)", "McMaster-Carr", "4518K21", 1, 120.01, "estimate", "https://www.mcmaster.com/products/kf-tees", T2 + "22:46Z", "McMaster price did not render; Ideal Vacuum P101210 KF-25 tee $120.01 (search snippet)"),
    ("E9-21", "G7 (adds to)", "Vacuum", "KF-25 to KF-16 reducer, 304 SS", "McMaster-Carr", "4518K521", 1, 54.00, "estimate", "https://www.mcmaster.com/products/kf-tees", T2 + "22:46Z", "price did not render; MKS 100313711 conical reducer ~$54 (search snippet)"),
    ("E9-22", "G7 (adds to)", "Vacuum", "KF-25 wing-nut clamps for the tee", "McMaster-Carr", "4518K72", 2, 13.67, "fetched (repo)", "https://www.mcmaster.com/4518K72/", "2026-11-17", "mcmaster-parts.csv"),
    ("E9-23", "D1 (alternative)", "Dock", "Han PE module, male crimp (the dock's two leading PE contacts, if D1 becomes a Han-Modular dock)", "HARTING", "09140013071", 0, 0.00, "estimate", "", "", "part number from a HARTING catalogue search snippet; price not read; D1 carries PR 318's dock"),
    ("E9-16", "T (test equipment, optional)", "Test", "Milliohm meter for the 0.1 ohm bonding check", "FLIR Extech", "380580", 1, 1000.00, "fetched", "https://www.digikey.com/en/products/result?keywords=380580", T + "06:05Z", "optional if the lab has one"),
]

H = ["id", "bom.csv line (replaces / adds to)", "group", "item", "maker", "part number", "qty", "unit_usd", "ext_usd", "price basis", "url", "fetched_utc", "notes"]


def main():
    rows = []
    for pid, line, grp, item, maker, pn, q, u, basis, url, t, note in P:
        rows.append([pid, line, grp, item, maker, pn, q, f"{u:.2f}", f"{q * u:.2f}", basis, url, t, note])
    total = sum(p[6] * p[7] for p in P)
    est = sum(p[6] * p[7] for p in P if p[8] == "estimate")
    opt = sum(p[6] * p[7] for p in P if p[0] in ("E6-04", "E9-16", "E9-13"))
    with open(ROOT / "electrical-bom.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(H)
        w.writerows(rows)
        w.writerow(["TOTAL", "", "", f"{len(P)} lines; estimates ${est:,.2f}; optional (E9-13 UPS card, E9-16 meter) ${opt:,.2f}; E6-04's LED feedthrough dropped 2026-12-09", "", "", "", "", f"{total:.2f}", "", "", "", "excludes the RTC6 and the IPG cable (quotes)"])
    by = OrderedDict()
    for p in P:
        key = p[1].split(" ")[0]
        by.setdefault(key, 0.0)
        by[key] += p[6] * p[7]
    L = ["# Electrical BOM summary", "", "Generated by [`analysis/electrical/bom_build.py`](../../electrical/bom_build.py) from [`electrical-bom.csv`](../../../electrical-bom.csv).", "",
         f"**{len(P)} lines, ${total:,.2f}** (of which ${est:,.2f} are estimates and ${opt:,.2f} optional). Quotes not included: SCANLAB RTC6, IPG interface cable.", "",
         "| bom.csv line | Electrical parts (USD) |", "|---|---|"]
    for k, v in by.items():
        L.append(f"| {k} | {v:,.2f} |")
    old = {r["id"]: r for r in csv.DictReader(open(ROOT / "bom.csv"))}
    sub = lambda *ids: sum(p[6] * p[7] for p in P if p[0] in ids)
    h1_add = sub("E6-01", "E6-02", "E6-03", "E6-05", "E6-06", "E6-07", "E4-06")
    rng = lambda a, n: [f"{a}-{i:02d}" for i in range(1, n + 1)]
    # What each "adds to" line cost before the electrical parts were added (bom.csv at 8b60c79, 2026-11-22). Until
    # 2026-12-05 these rows were computed as "bom.csv's current figure + the added parts", so a re-run after bom.csv had
    # taken the rows added the parts a second time (a phantom +$1,043 to +$1,217). With the bases fixed here the rows are
    # the same on every run, and analysis/audit/bom_reconcile.py can check bom.csv against them.
    BASE = {"C1": (60.0, 6000.0), "S3": (76.67, 76.67), "S4": (367.15, 467.15), "A1": (1131.82, 1600.0), "A3": (969.73, 1119.73),
            # H1: $2,191.00 / $4,100.00 less the six Cantherm RT240 thermal cutoffs ($6.36, options-vendors.csv), dropped with the
            # cutoff on 2026-11-23 (electrical.md 13.4; bom.csv at 9511a37)
            "H1_low": 2191.0 - 6.36, "H1_high": 4100.0 - 6.36}
    # 2026-12-09 (PR 266, decisions.md item 4: the tensile-bar modules): H1 adds B3's heater stack (6 x 50 W, three type K, Macor
    # standoffs, shields, a rod-end block with its seven weld-ins), $1,000-1,500 (estimate from H1's $1,250-1,425 a module; the M50C
    # takes the M50's), and A1 a fifth PAM-AP-1H and its cordset, B3's module-present sensor (io_list H-14), $40-60 (estimate)
    BASE["H1_low"] += 1000.0
    BASE["H1_high"] += 1500.0
    BASE["A1"] = (BASE["A1"][0] + 40.0, BASE["A1"][1] + 60.0)
    prop = [
        ("C1", "adds the RTC6 laser-connector breakout (ZL-RTB-DB15 + ZL-DB15-CBL-2)", 1, BASE["C1"][0] + sub("E3-21", "E3-22"), BASE["C1"][1] + sub("E3-21", "E3-22")),
        ("C3", "Teknic ClearCore CLCR-4-13 + DIN-MNT + 2 ClearPath cable sets + Geckodrive G201X (D8: replaces the SureStep STP-DRV-4830, made in China or Vietnam)", 1, sub("E3-01", "E3-02", "E3-03", "E3-04", "E3-05"), 400.0),
        ("C4", "Mean Well SDR-240-24 + SDR-240-48 + HDR-100-24 + DDR-30G-5 + Phoenix CBMC E4 (high: Teknic IPC-5 for the servo bus)", 1, sub(*rng("E2", 5)), sub(*rng("E2", 5)) - 104.38 + 253.0),
        ("C5", "AutomationDirect Productivity1000: P1-540 + 2 P1-16ND3 + 4 P1-08TD2 + P1-04THM + P1-08ADL-1 + P1-04ADL-2 + P1-04DAL-2 + terminal blocks (replaces 2 MAX31856 boards)", 1, sub(*[f"E3-{i:02d}" for i in range(6, 15)]), sub(*[f"E3-{i:02d}" for i in range(6, 15)])),
        ("C6", "4U rack drawer (Middle Atlantic UD class) + PB2 box + 80 mm fan + DIN terminals, rail, duct, ferrules (replaces the 10 x 12 x 6 in enclosure)", 1, sub(*rng("E9", 9)), sub(*rng("E9", 9))),
        ("S1", "Banner XS26-2 + XS16si + XS2so + SC-USB2 + 4 WEG CWBS9-33-30C03 (K3A, K3B, K4, K5)", 1, sub("E3-15", "E3-16", "E3-17", "E3-18", "E3-19"), sub("E3-15", "E3-16", "E3-17", "E3-18", "E3-19")),
        ("S2", "IDEC HS5L-VC44M-G spring lock + HS9Z-A51 actuator + IDEC HS6B-12B05 guard-position switch (replaces Omron D4JL)", 1, sub("E5-01", "E5-02", "E5-03"), sub("E5-01", "E5-02", "E5-03")),
        ("S3", "qty 2 -> 4: two more E-stops IDEC XW1E-BV402M-R with enclosures (guard front, gas module); line total shown", 1, 2 * BASE["S3"][0] + sub("E5-04", "E5-05"), 2 * BASE["S3"][1] + sub("E5-04", "E5-05")),
        ("S4", "adds an amber HOT lamp ECX2053-24L", 1, BASE["S4"][0] + sub("E5-07"), BASE["S4"][1] + sub("E5-07")),
        ("H1", "rod-end weld-in feedthroughs (per module 3 SST FA11631 + 3 FA11632 single type K leads + 1 FA10443 4-pin 16 A Cu), Kapton wire, shielded type K extension, SMPW-K, wall and cake TCs; drops the $50 potting and the $1,389 KF50 high option", 1, BASE["H1_low"] + h1_add, BASE["H1_high"] - 1389.0 + h1_add),
        ("H2", "Mean Well LRS-350-24 + Crydom D1D20 + HS151 + 2 WEG CWBS12-33-30C03 (K1, K2) + DwyerOmega CN708 + AutomationDirect SOLO SL4824-RR-D (D8: replaces the Omron K8DT-TH1CD, made in China)", 1, 34.81 + 204.60 + sub("E4-01", "E4-02", "E4-03", "E4-04"), 34.81 + 204.60 + sub("E4-01", "E4-02", "E4-03", "E4-04")),
        ("A1", "adds 12 Murrelektronik M12 PUR shielded cordsets, 5 m", 1, BASE["A1"][0] + sub("E6-08"), BASE["A1"][1] + sub("E6-08")),
        ("A3", "adds a Metal Work 5U11S101 air pressure switch, a NITRA ARV-21 lockable dump valve and two D-M9B switches on the rotary actuator", 1, BASE["A3"][0] + sub("E8-05", "E8-06", "E8-08"), BASE["A3"][1] + sub("E8-05", "E8-06", "E8-08")),
        ("E1", "NEW Power box PB1: Socomec 22013003 UL 98 disconnect + 147E1111 handle + shaft, 6 Eaton FAZ UL 489 MCBs (Q3 2P D10 for the nXDS6i at 208 V), 3 WEG CWB9-11-30C03 contactors, 16 x 12 x 6 in NEMA 12 enclosure, Fandis FF12D24UN filter fan", 1, sub(*rng("E1", 12)), sub(*rng("E1", 12))),
        ("E2", "NEW AutomationDirect STRIDE SE3-SW8U Ethernet switch", 1, sub("E3-20"), sub("E3-20")),
        ("E3", "NEW 2 AutomationDirect KSE-AP-3F (Z home, lower limit) + 2 Turck BIM-M12E-AP4X-H1141 with DMR20-10-4 magnets (recoater home, over-travel, through the back wall) + mounts + a +/-5 mbar chamber-at-ambient pressure switch", 1, sub("E9-10", "E9-17", "E9-18", "E9-19", "E5-06"), sub("E9-10", "E9-17", "E9-18", "E9-19", "E5-06")),
        ("E4", "NEW bulk wire, braided bonding straps, ESD wrist strap", 1, sub("E6-09", "E9-14", "E9-15"), sub("E6-09", "E9-14", "E9-15")),
        ("E5", "NEW, optional: FLIR Extech 380580 milliohm meter, Eaton NETWORK-M3 card (the LED-bar feedthrough dropped 2026-12-09)", 1, 0.0, sub("E9-16", "E9-13")),
    ]
    L += ["", "## Proposed bom.csv rows (line totals, USD)", "", "| id | change | old low / high | new low / high | delta low |", "|---|---|---|---|---|"]
    dl = dh = 0.0
    for pid, txt, q, lo, hi in prop:
        if pid in old:
            qq = float(old[pid]["qty"])
            ol, oh = float(old[pid]["unit_low_usd"]) * qq, float(old[pid]["unit_high_usd"]) * qq
        else:
            ol = oh = 0.0
        dl += lo - ol
        dh += hi - oh
        L.append(f"| {pid} | {txt} | {ol:,.2f} / {oh:,.2f} | {lo:,.2f} / {hi:,.2f} | {lo - ol:+,.2f} |")
    L += ["", f"**Difference between these rows and bom.csv as it stands: {round(dl, 2) + 0.0:+,.2f} USD at the low end, {round(dh, 2) + 0.0:+,.2f} at the high end** (0.00 means bom.csv has taken every row; "
               "qty 1 per line; S3 and C5 changed from qty 2 to a line total). The \"old\" column is bom.csv now, not bom.csv before the electrical work."]
    (OUT / "bom_summary.md").write_text("\n".join(L) + "\n")
    # the same rows in bom.csv's own columns, ready to paste (replaces the row with the same id; E1-E5 are new)
    meta = {
        "C1": ("Controls", "Scan + laser controller", None, None),
        "C3": ("Controls", "Motion controller and stepper drive", "4 step/dir axes for 2 ClearPath-SD + the dosing stepper, 13 I/O, Ethernet", "Teknic Duet 3 / Klipper on the supervisor"),
        "C4": ("Controls", "DC supplies (UPS-backed) and 24 V branch protection", "+24 V CTRL 10 A, +48 V SERVO 5 A, +24 V GALVO 3.8 A (basiCube 20 is 24 V, not +/-15 V), 5 V for the Pi; 4 electronic breakers", "Teknic IPC-5 75 V (regen control) for the servo bus"),
        "C5": ("Controls", "Process I/O PLC and thermocouple inputs", "32 DI, 32 DO, 4 TC, 8 x 4-20 mA, 4 x 0-10 V in, 4 x 0-10 V out, PID, Modbus TCP to the supervisor", "CLICK PLUS C2-03CPU-2 ($277) + C0-04THM ($217)"),
        "C6": ("Controls", "4U control drawer, PB2 box and DIN hardware", "4U drawer (the XS26 stands 129 mm off its rail: 3U is too shallow), rack 11U -> 12U; PB2 box on the process module for the Pi, NFC, load cell, camera", ""),
        "S1": ("Safety", "Safety controller and final elements", "42 safety inputs, 8 safety outputs; K3A+K3B (servo bus) and K4+K5 (laser loop) with mirror contacts", "Banner SC26-2 ($904.01, 26 inputs, not expandable); Pilz PNOZ m B0 ($871.91)"),
        "S2": ("Safety", "Guard lock and guard-position switch", "spring lock / power to unlock, 1,400 N; separate guard-position interlock (ISO 14119)", "IDEC HS5L-VC7Y4M-G power to lock ($269.44); Schmersal AZM201 ($915)"),
        "S3": ("Safety", "E-stops (rack, guard front, gas module, spare)", None, None),
        "S4": ("Safety", "Key switch + emission indicator + manual reset + HOT lamp", None, None),
        "H1": ("Heated plate", "Heater stacks for four build modules (S25, M50, L75, B3; the M50C takes the M50's), rod-end feedthroughs and thermocouple wiring", None, None),
        "H2": ("Heated plate", "Heater power, switching, independent limit and the plate < 50 C channel", "24 V 350 W supply, 20 A DC SSR on a heat sink, K1 (safety controller) + K2 (CN708) contactors, latching type K limit at 235 C, SOLO SL4824 on the edge TC for the door", "DwyerOmega CNI32-AL-DC (2 relays, 56-week lead time)"),
        "A1": ("Automation", None, None, None),
        "A3": ("Automation", None, None, None),
        "E1": ("Electrical", "Power box PB1: main disconnect, branch protection, contactors", "lockable UL 98 disconnect; UL 489 MCBs Q1 2P D15 laser, Q2 2P D15 UPS + heater supply, Q3 2P D10 pump (nXDS6i at 208 V), Q4 C6 blower, 24 V heater and 48 V bus breakers; KM0 laser mains, KM1 pump, KM2 blower; 16 x 12 x 6 in NEMA 12 box with a filter fan, left of the rack", "ABB OT40F3 (UL 508) + OHB45J6; Eaton R5A3040U"),
        "E2": ("Electrical", "Ethernet switch", "8 x 10/100, 12-48 VDC, DIN", ""),
        "E3": ("Electrical", "Axis home sensors and chamber-at-ambient switch", "Z: 2 inductive M8 PNP on the actuator; recoater: 2 magnetic-field M12 PNP outside the back wall (no chamber port); +/-5 mbar differential pressure switch (safety input for the guard unlock)", ""),
        "E4": ("Electrical", "Bulk wire, bonding straps, ESD", "10 AWG feeder, 14 AWG MTW, 16 AWG heater pair, 18-22 AWG control; 8 tinned braided straps; wrist strap", ""),
        "E5": ("Electrical", "Optional: milliohm meter, UPS network card", "0.1 ohm bonding check; power-cut signal", ""),
    }
    with open(OUT / "bom_proposed_rows.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "subsystem", "item", "spec", "candidate", "alternative", "qty", "unit_low_usd", "unit_high_usd", "price_basis", "source", "notes"])
        for pid, txt, q, lo, hi in prop:
            sub_, item, spec, alt = meta[pid]
            o = old.get(pid, {})
            item = item or o.get("item", "")
            spec = spec if spec is not None else o.get("spec", "")
            alt = alt if alt is not None else o.get("alternative", "")
            cand = txt.replace("NEW ", "").replace("NEW, optional: ", "")
            notes = ("electrical.md 2026-11-23: " + (txt if pid in old else "new line")) if pid in old else "electrical.md 2026-11-23: new line"
            w.writerow([pid, sub_, item, spec, cand, alt, q, f"{lo:.2f}", f"{hi:.2f}", "fetched 2026-11-22 (electrical-bom.csv) + estimates marked there", "electrical-bom.csv", notes])
    print("\n".join(L))


if __name__ == "__main__":
    main()
