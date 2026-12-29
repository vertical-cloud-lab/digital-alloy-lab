# FT-1 cooling loop R, joint by joint: what mates, what each part is rated for, and what the Jan 4 list is missing

Written 2026-12-29 in the retry run, by a helper working from the makers' sheets, then checked by the audit's lead.
Report only.

**What I re-read myself.** The Jan 4 list's rows (A41, A41b, A36, A39, A40, the strainer, gauge and flowmeter rows,
B0084, B0091, B0305, B0306, B0309 and B0313, on 499a3a4), and these sheets:

- Gems' FS-380 page: 168433 is listed under "3/8˝ NPT Male", and "Flow settings are calibrated using water @ 70°F on
  increasing flow with units in horizontal position".
- McMaster's 4350K47 page: "3/8 NPT Female", fitting material "Polypropylene", mounting position "Vertical",
  "150 psi @ 70° F".
- ProSense's gauge sheet: G25-SL60-4CB is "brass-1/4 NPT, center back mount", "Over Pressure Limit 125% of full
  scale", "Working Pressure Maximum 75% of full scale value".
- Parker's catalog 3501E, section I: the HBL barbs go "up to 150 psi" and are "for use with 97HC hose clamps".
- The pump's listing: "Media Intake Connection Type FNPT", 3/8 in.
- The relief's listing: "Inlet Type MNPT", "Outlet Type FNPT", 3/8 in. and 1/2 in.

The other sources are the helper's reads. One of its items was wrong, and I've corrected it: D9, where the helper
counted one gland for two hoses. The row is one pack of five, and the CAD draws two glands.

Its problems fold into four findings in `cooling-cold.md`:

- C4: the parts list.
- C1: what else is over its rating at 6 and 17 bar.
- C7: the fallback chiller's barbs.
- C8: the dump's hose end.

None of them changes a rating.

**What was checked.** Loop R as `shop/out/jan4.csv` and `shop/jan4-changes/cooling.csv` would order it (commit 499a3a4). The flow order is the one in the Dec 19 review (`shop/rubber-duck-dec18.md` section 5, "R is the loop") and the sketch under C4 in `audit-dec26/electrical-cooling/cooling-cold.md`. That file's findings C1 to C12 are not repeated here. Each port was read from the maker's own sheet or page, or the seller's where noted.

**Labels.**
- *sheet*: a maker's document read for this check.
- *seller*: a seller's product page.
- *list*: the Jan 4 list or the cooling change list.
- *estimate*: no source.
- *suspected*: not confirmed.

**Main finding.** The Jan 4 list names the loop's main parts but almost none of the parts that join them. Every adapter, nipple, tee, gauge tee and clamp in the chiller loop sits inside row A41. That is one $150 line with no part numbers and the vendor "to choose".

The few barbs and tees the list does name (B0305, B0306, B0309, A34) all belong to the beam dump's tap-water line. A41's text gets the chiller thread right ("R 1/2 male"). But the CW-6000's ports are BSP, and a US vendor's default is NPT. 1/2 in. NPT and 1/2 in. BSP both have 14 threads per inch, so the wrong one threads in by hand and then leaks.

## 1. Loop R in flow order

| # | Part | Maker and part number as listed | Row | Ports (maker) |
|---|---|---|---|---|
| 1 | Chiller, OUT port | S&A (TEYU) CW-6000, Boss SKU 400019 (fallback: CW-5200 110 V, SKU 400018) | A06 (A06 alt) | CW-6000: BSP 1/2 in. female (TEYU "G1/2", S&A manual "Rp1/2"). CW-5200: 10 mm OD barb, 8 mm on the 88 W pump |
| 2 | Supply hose, 3/8 in. ID | Parker 801-6 Push-Lok | A41 ("about 20 ft"); B0313 (19 ft, written for the old dump line) | 3/8 in. ID, 0.63 in. OD |
| 3 | Y-strainer, 100 µm | DirectMaterial VYSS1-038-100mc | new (cooling) | 3/8 in. NPT female, both ends |
| 4 | Booster pump (motor A37 and V-band clamp A38 carry no water) | Procon 113A140F31BA 250 | A36 | 3/8 in. NPT female, inlet and outlet |
| 5 | Relief tee, relief valve, then its return hose to the return manifold | tee: no part number; valve: Aquatrol 55B-50 | A41; A39 | valve: 3/8 in. MNPT in, 1/2 in. FNPT out |
| 6 | Head tee | no part number | A41 | n/a |
| 6a | Head branch: needle valve, spinner, push-to-connect, tube, head, tube, push-to-connect, return | valve, spinner, push-to-connects: no part numbers; tube: no part number; head: SCANLAB hurrySCAN 25 (bought) | A41; B0084; the head's own row | valve "1/4 in."; tube 6 mm OD x 4 mm ID; head push-ins "6 or 8 mm: measure on arrival" |
| 7 | Flow switch | Gems FS-380 168433 | A40 | 3/8 in. NPT male, both ends |
| 8 | Flowmeter | McMaster-Carr 4350K47 (or equal) | new (cooling) | 3/8 in. NPT female (polypropylene), both ends |
| 9 | Gauge tee and gauge at the laser INPUT | tee: no part number; gauge: ProSense G25-SL60-4CB | none; new (cooling), qty 2 | gauge: 1/4 in. NPT male, center back |
| 10 | Laser IN and OUT, with adapters | IPG YLR-400-SM-EOS (bought); adapters: no part number | the laser's own row; A41b (qty 2, second request) | not read (A41b assumes BSPP) |
| 11 | Gauge tee and gauge at the laser OUTPUT | as row 9 | none; as row 9 | as row 9 |
| 12 | Return manifold (laser, head and relief returns), then chiller IN | no part numbers | A41 | chiller IN as row 1 |

The list puts the flow switch and flowmeter on "the laser's own line"; C5 moves them to the laser's return. The joints are the same either way, but the pressures they see differ (section 3).

**Beam dump line (tap water, separate from the chiller):**
- **Supply side:** sink faucet, then the kit (new (cooling), no part numbers): faucet adapter, hose-bibb vacuum breaker, regulator set to 20 psi, ball valve, and 2 x 3 m of 3/8 in. vinyl hose.
- **Through the dump:** Gems FT-110 173931 (B0335), a thermocouple tee (2203P-4, 2 x 125HBL-6-4 and a TC-T-NPT-U-72 probe), then 126HBL-6-4 and NITRA MS10M-14N-B (A34, A33) onto the Kentek's 10 mm tube.
- **Return:** back the same way through the second thermocouple tee to an open drain.
- **Also on this line:** the flow switch L11 (B0332, not chosen). The hoses pass the box wall through two M25 glands (B0091, one pack of five).

## 2. Joint table

F = female, M = male. "HBL" means Parker brass hose barbs from catalog 3501E:
- 125HBL is barb x male pipe; 126HBL is barb x female pipe.
- The first number after the dash, -6, means 3/8 in. hose. The second (-4, -6, -8) means 1/4, 3/8 or 1/2 in. NPT.
- Each barb end also needs a worm clamp: Parker says these fittings "are intended for use with 97HC hose clamps". The 97HC-6 fits 0.38 to 0.87 in.

| Joint | Side A port | Side B port | Mates directly? | Adapter needed | On the Jan 4 list? | Sources |
|---|---|---|---|---|---|---|
| J1 chiller OUT → supply hose (CW-6000) | BSP 1/2 in. parallel, F | 3/8 in. ID hose | **No** | R 1/2 (BSPT) M x 3/8 in. NPT F plus 125HBL-6-6, or R 1/2 M x 3/8 in. barb. **Not 1/2 in. NPT** | Only in A41's text ("R 1/2 male"); no part number, vendor to choose | TEYU CW-6000 table, "Inlet and outlet G1/2" (teyuchiller.com/industrial-chiller-system-cw-6000-3kw-cooling-capacity_in1.html); S&A CW-6000 manual p. 11, "Rp1/2"" (manualslib.com/manual/1754721/SAnda-Cw-6000.html?page=11) |
| J1-alt chiller OUT → hose (CW-5200 fallback) | barb, 10 mm OD (30 W and 55 W pumps) or 8 mm (88 W pump); TEYU also lists a "10mm Fast connector" version | 3/8 in. (9.5 mm) ID hose | 10 mm barb: yes, with a clamp. 8 mm barb: **no**. Fast connector: **no** (it takes 10 mm OD tube) | 10 mm: 97HC-6 clamp. 8 mm: 5/16 in. hose stub and a reducing mender. Fast connector: 10 mm OD tube stub, MS10M-14N-B and 126HBL-6-4 | None (A41 assumes the CW-6000's threads). A33's pack of 5 has 3 spare MS10M-14N-B | Boss CW-5200 manual p. 23, "Port Dia. 10mm / 8 mm" (bosslaser.com/wp-content/uploads/2025/11/QM-855-913-Boss-CW-5200-Water-Chiller-Manual-001.pdf); TEYU CW-5200 table (teyuchiller.com/water-chiller-cw-5200-for-dc-rf-co2-laser_cl3.html) |
| J2 hose → strainer IN | 3/8 in. hose | 3/8 in. NPT F | **No** | 125HBL-6-6 (or Push-Lok 30182-6-6) | A41 generic; no 125HBL-6-6 anywhere on the list | DirectMaterial, "FxF NPT" (directmaterial.com/stainless-steel-316-y-strainer-800wog-fxf-npt) |
| J3 strainer OUT → booster IN | 3/8 in. NPT F | 3/8 in. NPT F | **No** (F to F) | 3/8 in. NPT hex nipple (or 2 x 125HBL-6-6 and hose) | **No**, not even in A41's text | GovETS, "Media Intake Connection Type FNPT, 3/8 in" (govets.com/procon-510-g2188453.html); Procon drawing W1104 v2 p. 1, Series 3 clamp-on, "3/8" NPT inlet/outlet ports" (static.raptorsupplies.com/catalog/product/datasheet/procon-133a125f216a.pdf) |
| J4 booster OUT → relief tee | 3/8 in. NPT F | tee (no part number) | **No** | 3/8 in. NPT hex nipple and a 3/8 in. NPT F tee (or a 3/8 in. street tee) | A41 "tees" generic; the nipple is not listed | as J3 |
| J5 tee branch → relief IN | tee branch | 3/8 in. NPT M | Yes **if** the tee is a 3/8 in. NPT F tee; no on a barbed tee | none | A41 generic | Jahnda, Aquatrol 55B-50: "Inlet Type MNPT ... Inlet Size 3/8 in" (jahnda.com/products/adjustable-relief-valve-3-8x1-2-in-50psi); Aquatrol 2014 catalog p. 15 (Series 55: inlet 1/4-1/2 in., outlet 1/2 in.) (mmcontrol.com/aquatrol/pdf/2014-Catalog.pdf) |
| J6 relief OUT → return hose | 1/2 in. NPT F | 3/8 in. hose | **No** | 125HBL-6-8 | **No** (A41 generic) | Jahnda, "Outlet Type FNPT ... 1/2 in"; Aquatrol p. 15; Parker 3501E p. I8 |
| J7 relief tee run → hose to the head tee | 3/8 in. NPT F | hose | **No** | 125HBL-6-6 | A41 generic | n/a |
| J8 head tee | hose in, hose out, branch | n/a | n/a | one 3/8 in. barbed tee, or an NPT tee and 3 x 125HBL-6-6 | A41 generic | n/a |
| J9 head tee branch → needle valve IN | 3/8 in. hose | "1/4 in." valve, thread and gender unknown | **Unknown** | 125HBL-6-4 if the valve is 1/4 in. NPT F | Valve is in A41 with no part number; the only 125HBL-6-4 on the list (B0305) are the dump's | list (A41) |
| J10 needle valve → spinner → push-to-connect → tube → head IN | 1/4 in. (unknown) | head push-in: 6 mm, 8 mm or 1/4 in., **not measured** | **Unknown**. B0084's 6 mm tube fits only a 6 mm push-in; 6 mm and 1/4 in. tube don't swap reliably | push-to-connect (tube OD x 1/4 in. NPT M) and tube of the measured OD | A41's text says "push-to-connects for the head (6 or 8 mm: measure on arrival)", no part number; only 6 mm tube is listed (L7) | list (A41, L7); `cad/vendor/laser-optics/lo_parts.py` draws Ø6 tubes, scaled from listing photos (±1.5 mm); SCANLAB gives no connector size (hurrySCAN sheet 12/2014 p. 4) |
| J11 head OUT → tube → push-to-connect → hose → return manifold | push-in (as J10) | 3/8 in. hose | **No** | push-to-connect (tube x 1/4 in. NPT M) and 126HBL-6-4 | A41 generic | as J10 |
| J12 hose → FS-380 IN | 3/8 in. hose | 3/8 in. NPT **M** | **No** | 126HBL-6-6 | **No**: the list's 126HBL-6-6 pair (B0306) is "on the flowmeter's ends", meaning the dump's FT-110 | Gems FS-380 catalog p. G-8: 168433 listed under "Brass, 3/8˝ NPT Male", male at both ends in the drawing (static.chipdip.ru/lib/176/DOC029176902.pdf) |
| J13 FS-380 OUT → flowmeter IN | 3/8 in. NPT M | 3/8 in. NPT F (polypropylene) | Threads yes, **position no**. Gems calibrates "with units in horizontal position"; McMaster says mount vertical, "liquid flows up from the bottom" | 3/8 in. NPT 90° street elbow (M x F), or 126HBL-6-6, hose and 125HBL-6-6. Brass taper into PP threads: tape, don't overtighten | **No** | Gems G-8, note 1; McMaster 4350K47: "3/8 NPT Female", "Polypropylene Fittings", "Vertical" (mcmaster.com/product/4350K47/) |
| J14 flowmeter OUT → hose | 3/8 in. NPT F (PP) | hose | **No** | 125HBL-6-6 | **No** | McMaster 4350K47 |
| J15 gauge tee at the laser INPUT | gauge, 1/4 in. NPT M, center back | tee in a 3/8 in. hose run | **No** | 2203P-4 (1/4 in. NPT F tee) and 2 x 125HBL-6-4, the dump's thermocouple-tee pattern; or a 3/8 in. barbed tee with a 1/4 in. F branch | **No**: B0309 (2 x 2203P-4) and B0305 (4 x 125HBL-6-4) are the dump's two thermocouple tees | ProSense sheet pp. 1-2, "brass-1/4 NPT, center back mount" (cdn.automationdirect.com/static/specs/prosensesscbwpressuregauges.pdf); AutomationDirect G25-SL60-4CB page, "1/4in male NPT process connection" |
| J16 hose → laser IN | 3/8 in. hose | **not read** | Unknown | A41b, "BSPP adapters" | A41b: qty 2, second request, no part number | list; no IPG manual for this model (cooling-cold.md, "What I could not check") |
| J17 laser OUT → hose | not read | 3/8 in. hose | Unknown | A41b | A41b | as J16 |
| J18 gauge tee at the laser OUTPUT | as J15 | as J15 | **No** | as J15 | **No** | as J15 |
| J19 return manifold (laser, head and relief returns) | 3 x 3/8 in. hose | 1 hose to the chiller | **No** | 2 x 3/8 in. barbed tees (or a 4-port manifold) | A41 generic | n/a |
| J20 return hose → chiller IN | 3/8 in. hose | BSP 1/2 in. F (CW-6000); barb (CW-5200) | **No** | as J1 / J1-alt | as J1 | as J1 |
| D1 sink faucet → faucet adapter | CB 154 faucet outlet, **not read** | the kit's "faucet adapter" | Unknown | whatever matches the faucet (aerator 55/64-27 F or 15/16-27 M; none on a serrated lab tip) | kit, no part number | list |
| D2 vacuum breaker → regulator → ball valve | 3/4 in. hose thread (GHT) | GHT | Yes, if all are GHT | none | kit, no part numbers | list |
| D3 kit's last GHT fitting → 3/8 in. vinyl hose | GHT M | 3/8 in. hose | **No** | GHT F swivel x 3/8 in. barb | **No**, not in the kit's text | list |
| D4 hose → FT-110, in and out | 3/8 in. hose | 3/8 in. NPT M | No, but the adapter is listed | 126HBL-6-6 | Yes: B0306 (qty 2) | Gems FT-110 sheet, "3/8˝ NPT Male" (hallaweb.jlab.org/tech/Detectors/public_html/manuals/data_sheets-manuals/G-I/G/gems_sensors/FT110.pdf) |
| D5 thermocouple tees (2) | 1/4 in. NPT F, run and branch | 125HBL-6-4 in each run end; probe has a 1/4 in. NPT M plug | Yes | none | Yes: B0309, B0305, B0337 | Parker 3501E p. I8; list |
| D6, D7 hose ↔ Kentek's 10 mm tubes, in and out | 126HBL-6-4 (1/4 in. NPT F) | MS10M-14N-B (1/4 in. NPT M, 10 mm push-in) | Yes | none | Yes: A34 (2) and A33 (pack of 5) | Parker 3501E p. I9; list (A33 quotes AutomationDirect's sheet) |
| D8 L11 flow switch | not chosen | 3/8 in. hose | Unknown | two hose adapters to suit its ports | L11 has no part number | list |
| D9 box wall | M25 glands, 13-18 mm clamping | two 3/8 in. ID hoses | Yes, one gland a hose: B0091 is one pack of five, and the CAD draws two glands (`bom-full/bom-full.csv`, "2 glands in the right wall"). Only the hose's size matters: 801-6 (0.63 in., 16 mm) is inside the range; a 3/8 x 1/2 in. vinyl hose (12.7 mm) is under it | a hose of 13 to 18 mm OD through each gland | B0091 (one pack of 5) | list (B0091); `bom-full/bom-full.csv` B0091 |

**What the joint table adds up to.** This assumes the CW-6000, NPT tees and HBL barbs, and leaves out A41b and the head's push-ins (*measured on the files*). The chiller loop then needs about 24 joining parts and 24 clamps that the list does not name:
- 2 x R 1/2 M x 3/8 in. NPT F adapters (BSPT to NPT).
- 5 x 125HBL-6-6, 1 x 125HBL-6-8 and 5 x 125HBL-6-4.
- 1 x 126HBL-6-6 and 1 x 126HBL-6-4.
- 2 x 3/8 in. NPT hex nipples, one 3/8 in. NPT F tee and one 3/8 in. street elbow.
- 2 x 2203P-4 and 3 x 3/8 in. barbed tees.
- About 24 x 97HC-6 clamps.

At the list's own HBL price of about $7, that comes to about $200 (*estimate*). A41's $150 also has to buy the hose, the needle valve, the spinner and the motor's cord set.

C1's second relief, C2's check valve and C9's compound gauge each add joints:
- second relief: a tee branch and a 125HBL-6-8;
- check valve: two nipples or barbs and two tees;
- compound gauge: a gauge tee.

## 3. Ratings table

Where each part sits decides what it sees:
- **Suction side** (chiller OUT to booster IN): only the chiller pump's shut-off pressure.
- **Pressure side** (booster OUT to the laser's inlet, and the head branch up to its needle valve): 2.4 bar normally, 6 bar if the relief sticks, 17 bar on a dead-head.
- **Return side:** well under 1 bar, unless a return is blocked.

The 6 and 17 bar columns assume the part is on the pressure side. Water at 20 to 25 °C is inside every temperature rating found.

| Part | Pressure rating | Temperature rating | Wetted materials | OK at 2.4 / 6 / 17 bar? | Source |
|---|---|---|---|---|---|
| TEYU CW-6000 DH / DI | pump shut-off 1.1 bar (H) / 2.5 bar (I); circuit rating not published | set range 5-35 °C | not published | suction and return side only; never sees the booster | TEYU CW-6000 table (URL in J1) |
| TEYU CW-5200 DH / DI (fallback) | pump shut-off 1.2 / 2.5 bar | not read | not published | as above | TEYU CW-5200 table (URL in J1-alt) |
| Y-strainer VYSS1-038-100mc | 800 psi WOG (55 bar) | -40 to 400 °F | 316 SS body; 100 µm screen | yes / yes / yes (it is on the suction side anyway) | DirectMaterial (URL in J2) |
| Procon 113A140F31BA 250 | internal relief, spring A (151-250 psi), set to 250 psi (17 bar) | not read | stainless body, carbon vanes, nitrile seal (code F) | yes / yes / yes (it is what makes the 17 bar) | Procon model matrix, Dwg 2033 (mmrc.caltech.edu/Procon/Procon%20Pump%20ID.pdf); GovETS |
| Aquatrol 55B-50 relief | Series 55 maximum set pressure 200 psi (13.8 bar) for liquid; body rating not published; factory set 50 psi; range 0-100 psi (seller) | 0-450 °F (seller); 450 °F (catalog p. 2) | bronze body, disc and seat; 316 SS spring; PTFE cap seal | yes / yes / **not rated** (250 psi is over its 200 psi maximum set) | Aquatrol 2014 catalog pp. 2 and 15; Jahnda |
| Gems FS-380 168433 | 1,500 psi (107 bar) | -29 to +135 °C | brass housing; PPS composite and epoxy piston; 316 SS spring; FKM O-ring | yes / yes / yes | Gems p. G-8 |
| McMaster 4350K47 flowmeter | 150 psi at 70 °F (10.3 bar) | 33-150 °F | acrylic body; polypropylene fittings; FKM seal; 316 SS | yes / yes / **no** | McMaster 4350K47 |
| ProSense G25-SL60-4CB gauges (2) | range 0-60 psi; working maximum 75 % of scale = 45 psi (3.1 bar); over-pressure limit 125 % of scale = 75 psi (5.2 bar) | -20 to 65 °C | brass, phosphor bronze | yes (35 psi) / **no** (87 psi is over the 75 psi limit) / **no** | ProSense sheet p. 2 |
| Parker 801-6 Push-Lok hose | 350 psi (2.4 MPa) | water to +85 °C | synthetic rubber tube | yes / yes / yes, but only on Parker's 82-series Push-Lok fittings | Parker catalog 4400 US (Oct 2022) p. A-32 (wilson-company.com/images/document/HPD/Parker_Hose_Catalog_4400.pdf) |
| Parker 125HBL / 126HBL barbs, clamped | "Up to 150 PSI" (10.3 bar) | -40 to +160 °F | brass | yes / yes / **no** | Parker 3501E section I p. I7 (wilson-company.com/images/document/FSC/3501E-I.pdf) |
| Brass NPT tees, nipples and BSPT adapters (no part numbers) | not read | not read | brass | not read (*estimate*: brass pipe fittings are commonly rated far above 17 bar) | none |
| Needle valve, spinner, head push-to-connects (A41, no part numbers) | unknown | unknown | unknown | unknown | none |
| PU tube 6 x 4 mm (B0084, vendor not chosen) | unknown (*estimate*: about 8 bar at 20 °C is typical for this size) | unknown | polyurethane | yes / probably / probably no | none |
| Laser, YLR-400-SM-EOS | 1.5-3.5 bar at the inlet (sibling models' sheets) | water 21/22/25 °C | not read | yes / **no** / **no** | cooling-cold.md C1 |
| Scan head, hurrySCAN 25 | "p < 4 bar"; "5 l/min at ∆p < 0.1 bar" | not published for the water | not published | yes / **no** / **no**, if exposed. With the needle valve on its inlet side and nothing in its return, it stays near return pressure | SCANLAB hurrySCAN sheet 12/2014 p. 4 (photonics.laser2000.co.uk/wp-content/uploads/2021/08/06_hurrySCAN_scan-head-series.pdf) |
| Dump line (tap water, 20 psi regulator, open drain): Kentek 50 psi (repo); FT-110 200 psig and -20 to 100 °C; MS10M-14N-B 0-300 psi and 0-175 °F; vinyl hose not specified | see part column | see part column | not read | not on the booster; inside every rating found at 20 psi | Gems FT-110 sheet; list (A33) |

**Where the flowmeter sits matters.** On the laser's supply line, as listed, the flowmeter sees the 6 and 17 bar cases and fails at 17. In the laser's return (C5), it sees them only if the return is also blocked.

## 4. Problems found

1. **The CW-6000's ports are BSP, and no BSP part is on the list.**
   - *What won't work:* TEYU gives "G1/2" and S&A's manual "Rp1/2""; Rp is a female thread by definition. A 1/2 in. NPT barb or nipple threads in by hand, because both have 14 threads per inch, and then binds and weeps: the thread angles (55° vs 60°) and diameters differ. A41's text is right, but it has no part number and no vendor. BSPT adapters are not usually stocked by US hardware stores (*estimate*).
   - *Evidence:* the TEYU CW-6000 table and the S&A manual p. 11 (J1).
   - *How sure:* data sheet for the thread; *suspected* for what would actually be bought.
   - *Smallest fix:* name 2 x R 1/2 (BSPT) M x 3/8 in. NPT F brass adapters plus 2 x 125HBL-6-6, or 2 x R 1/2 M x 3/8 in. barbs. An R (taper) thread seals with sealant; a G (parallel) male needs a bonded seal on the port face. Parker's BSPP Push-Lok fitting (3D982) has no 1/2 in. BSP x 3/8 in. hose size and needs a bonded seal.
   - *Jan 4?* **Yes**, with the chiller.
2. **The fallback chiller has barbs, and two of its versions won't take 3/8 in. hose.**
   - *What won't work:* Boss's CW-5200 manual gives a port diameter of 10 mm for the 30 W and 55 W pumps and 8 mm for the 88 W pump. TEYU's table also lists a "10mm Fast connector" version. 3/8 in. (9.5 mm) hose seals on a 10 mm barb with a clamp. It does not seal on an 8 mm barb, and it can't go into a 10 mm push-in. A41's R 1/2 adapters fit none of these.
   - *Evidence:* Boss CW-5200 manual p. 23; the TEYU CW-5200 table.
   - *How sure:* data sheet.
   - *Smallest fix:* add the port type to C7's questions for Boss (voltage, current, pump). Then buy by port:
     - 10 mm barb: 2 x 97HC-6 clamps.
     - 8 mm barb: 5/16 in. hose stubs and 2 x 5/16-3/8 in. reducing menders.
     - Fast connector: 10 mm OD tube stubs, 2 of A33's 3 spare MS10M-14N-B, and 2 x 126HBL-6-4.
   - *Jan 4?* Only if A06 alt is bought.
3. **The adapters for every named NPT part are missing.**
   - *What won't work:*
     - The strainer and pump ports are all female, so the strainer can't be joined to the booster with what is listed (J3).
     - The pump's outlet and the relief need a nipple and a 3/8 in. NPT F tee (J4, J5).
     - The relief's 1/2 in. outlet needs a 125HBL-6-8 (J6).
     - The flowmeter needs 2 x 125HBL-6-6 (J13, J14).

     None of these is listed by part number, and the named barbs and tees all go to the dump line.
   - *Evidence:* the port data in section 2.
   - *How sure:* data sheet for the ports; measured on the files for the list.
   - *Smallest fix:* turn A41 into a parts list: the 24 parts and 24 clamps above, about $200 (*estimate*). The HBL parts are the same MSC items the list already uses elsewhere.
   - *Jan 4?* **Yes**. Otherwise each missing part is a hardware-store trip on commissioning day, and the BSPT, 1/2 in. and 2203P-4 parts are not reliably on a local shelf.
4. **Nothing on the list mates with the flow switch, and it can't screw straight onto the flowmeter.**
   - *What won't work:* the FS-380 168433 has 3/8 in. NPT **male** ends. The only 3/8 in. NPT female barbs on the list (B0306) are the FT-110's. Gems calibrates the switch horizontal, and McMaster mounts the flowmeter vertical with flow up, so nose to tail one of them is out of position. The flowmeter's female threads are polypropylene, which a forced brass taper can split.
   - *Evidence:* Gems p. G-8 (table, drawing, note 1); McMaster 4350K47.
   - *How sure:* data sheet.
   - *Smallest fix:* 1 x 126HBL-6-6 and one 3/8 in. NPT 90° street elbow. In the build notes: PTFE tape, hand-tight plus one turn into the flowmeter.
   - *Jan 4?* **Yes**.
5. **The gauges have no tees, and their rating stops at 5.2 bar.**
   - *What won't work:* the gauges are 1/4 in. NPT male, center back, and no tee for them is listed (J15, J18). ProSense gives a working maximum of 45 psi (3.1 bar) and an over-pressure limit of 75 psi (5.2 bar). The 6 bar stuck-relief case (87 psi) and the 17 bar dead-head damage the one at the laser's inlet. A blocked laser line reads up to 3.5 bar (51 psi), above the 45 psi working maximum at the top of that range.
   - *Evidence:* ProSense sheet p. 2.
   - *How sure:* data sheet.
   - *Smallest fix:* 2 x 2203P-4 and 4 x 125HBL-6-4, the same pattern as the dump's thermocouple tees.
     - Optional: a third gauge tee at the booster's outlet with a G25-SL100-4CB (0-100 psi, the same $22, 125 psi over-pressure limit). That is where the relief is set and where a stuck relief would show.
     - Keep the 0-60 psi gauges at the laser, for resolution.
   - *Jan 4?* **Yes** for the tees; the third gauge is optional.
6. **The head's tube size is still open, and only 6 mm tube is ordered.**
   - *What won't work:* no measurement of the head's push-ins is in the files (they were to be measured on arrival; the head was due Dec 28). B0084 orders only 6 mm OD tube. The repo's own model says SCANLAB's "5 l/min at ∆p < 0.1 bar" fits 8 mm better. If the head takes 8 mm or 1/4 in., L7 doesn't fit. A41's needle valve, spinner and push-to-connects have no part numbers, so their threads are unknown too.
   - *Evidence:* B0084 and A41 on the list; `cooling/layouts.py` (the HEAD_TUBE_ID comment); SCANLAB p. 4 gives no connector size.
   - *How sure:* measured on the files; the size itself is unknown.
   - *Smallest fix:* measure now. Then add about 3 m of tube of that OD, 2 push-to-connects (tube OD x 1/4 in. NPT M) and 1 x 126HBL-6-4. Name a needle valve and a spinner with 1/4 in. NPT ports, plus 1 x 125HBL-6-4.
   - *Jan 4?* **Yes**.
7. **At 17 bar most of the pressure side is over its rating; at 6 bar the laser, the head and the laser-inlet gauge are.**
   - *What won't work:*
     - At 6 bar: the laser (3.5 bar), the head (4 bar, if exposed) and the gauge at the laser's inlet (5.2 bar) are over
       their ratings. The gauge at the laser's outlet reads the inlet's pressure less the laser's drop.
     - At 17 bar, these are over too: the flowmeter (10.3 bar), every clamped HBL barb joint ("Up to 150 PSI"), the relief (200 psi maximum set) and probably the PU tube.
     - Rated for 17 bar: the pump, the FS-380, the strainer, and the 801-6 hose, but the hose only on Push-Lok 82-series fittings. On clamped HBL barbs its 350 psi does not apply.
   - *Evidence:* section 3.
   - *How sure:* data sheet; the PU tube figure is an *estimate*.
   - *Smallest fix:* no choice of fittings makes the loop safe at 17 bar with the laser on it. The fix is C1's: a second relief valve, or the pump's low-pressure relief spring (code "BD"). At 2.4 bar every rated part has margin. Putting the switch and meter in the laser's return (C5) takes the flowmeter out of the 6 and 17 bar paths.
   - *Jan 4?* C1's part, yes (already raised). No fitting change is needed for the 2.4 bar loop.
8. **The laser's ports are unknown, and A41b assumes threads.**
   - *What won't work:* if the laser has push-in fittings or quick couplings instead of threaded ports, "BSPP adapters" is the wrong part. The gauge tees (J15, J18) should also sit at its ports.
   - *Evidence:* no IPG manual and no rear photo of this unit in the files; the listing photo shows only the front.
   - *How sure:* suspected.
   - *Smallest fix:* read the ports now (the laser was due Dec 28), and name A41b by part number in the second request together with the gauge tees.
   - *Jan 4?* Second request, as already planned.
9. **The dump's tap kit is missing its hose end.**
   - *What won't work:*
     - Nothing joins the kit's hose-thread parts to the 3/8 in. vinyl hose (D3).
     - The faucet outlet is not read (D1).
     - L11 has no ports (D8).
     - The hose through each M25 gland has to be 13 to 18 mm OD (D9). *Corrected:* the helper first counted one gland for two hoses; the row is a pack of five and the CAD draws two.
   - *Evidence:* the kit's text and B0091 on the list.
   - *How sure:* measured on the files.
   - *Smallest fix:* a GHT F x 3/8 in. barb (about $5); look at the faucet before shopping; choose L11 with 3/8 in. NPT ports and add its two barbs; buy 3/8 x 5/8 in. braided vinyl hose, or use 801-6, for the runs through the glands.
   - *Jan 4?* **Yes**, or one planned hardware-store stop. The dump is only needed at S2b.

## 5. What could not be determined

- **The laser's water ports** (thread and size, or push-in). Not read, and no manual for this model was found.
- **The head's push-in size** (6 mm, 8 mm or 1/4 in.). Not measured in any file.
- **The ports and ratings of A41's needle valve, spinner, push-to-connects and tees.** None has a part number.
- **Whether the CW-6000 arrives with connectors fitted, and what kind.** TEYU pages say connectors are "equipped" but don't give the type. TEYU's "G1/2" doesn't state gender; the manual's "Rp1/2"" means female.
- **Which CW-5200 version has the "10mm Fast connector".** TEYU's table merges the cells.
- **The Aquatrol 55's body (proof) pressure.** Only the maximum set pressure is published.
- **The pressure ratings of the brass NPT pipe fittings.** I did not read the pipe-fitting section of Parker's catalog 3501E.
- **The PU tube's rating.** No vendor has been chosen.
- **Procon's maximum liquid temperature.** Not read; it doesn't matter at 20 to 25 °C.
- **The vinyl hose's OD and rating, CB 154's faucet thread, and Kentek's own sheet.** The repo's 50 psi was used for the dump.
- **Whether the pump arrives with NPT ports.** GovETS says FNPT and Procon's Series 3 drawing says NPT, but Procon's Series 1-2 drawings also offer G3/8. Check before fitting.

## Sources read for this check

- **TEYU CW-6000 tables:** https://www.teyuchiller.com/industrial-chiller-system-cw-6000-3kw-cooling-capacity_in1.html and https://www.teyuchiller.com/industrial-process-water-chiller-cooling-system-cw6000-3450w-cooling-capacity.html
- **S&A CW-6000 manual p. 11:** https://www.manualslib.com/manual/1754721/SAnda-Cw-6000.html?page=11
- **TEYU CW-5200 table:** https://www.teyuchiller.com/water-chiller-cw-5200-for-dc-rf-co2-laser_cl3.html
- **Boss CW-5200 manual p. 23:** https://bosslaser.com/wp-content/uploads/2025/11/QM-855-913-Boss-CW-5200-Water-Chiller-Manual-001.pdf
- **DirectMaterial VYSS1 strainer:** https://www.directmaterial.com/stainless-steel-316-y-strainer-800wog-fxf-npt
- **Procon:**
  - GovETS listing: https://www.govets.com/procon-510-g2188453.html
  - Drawing W1104 v2: https://static.raptorsupplies.com/catalog/product/datasheet/procon-133a125f216a.pdf
  - Model matrix: https://mmrc.caltech.edu/Procon/Procon%20Pump%20ID.pdf
- **Aquatrol:**
  - 2014 catalog pp. 2 and 14-16: https://www.mmcontrol.com/aquatrol/pdf/2014-Catalog.pdf
  - Jahnda listing: https://jahnda.com/products/adjustable-relief-valve-3-8x1-2-in-50psi
- **Gems FS-380, p. G-8:** https://static.chipdip.ru/lib/176/DOC029176902.pdf
- **McMaster 4350K47:** https://www.mcmaster.com/product/4350K47/
- **ProSense gauges, pp. 1-2:** https://cdn.automationdirect.com/static/specs/prosensesscbwpressuregauges.pdf
- **Parker 3501E section I, pp. I7-I9:** https://www.wilson-company.com/images/document/FSC/3501E-I.pdf
- **Parker 4400 US, Oct 2022** (pp. A-32 and B-178 to B-188): https://www.wilson-company.com/images/document/HPD/Parker_Hose_Catalog_4400.pdf
- **SCANLAB hurrySCAN, p. 4:** https://photonics.laser2000.co.uk/wp-content/uploads/2021/08/06_hurrySCAN_scan-head-series.pdf
- **Gems FT-110:** https://hallaweb.jlab.org/tech/Detectors/public_html/manuals/data_sheets-manuals/G-I/G/gems_sensors/FT110.pdf