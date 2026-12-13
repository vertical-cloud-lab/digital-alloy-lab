import csv
L = []
def lead(**k): L.append(k)
CNT = "vertical-cloud-lab/autonomous-cnt-growth @6135722 "
lead(lead="a. Macurco OX-6 (shared)", dal_ids="S4 (FT0/FT1/FT1V 1/1/1, $663-1,275); G6 (1/1/1, $553.50-663)",
     cnt_ids="SF16 (Kele OX6, qty 1, $663-1,275, candidate, lead 2-30 d est.)",
     verdict="same part (buy together / possible spare, unconfirmed)", applies_to="FT-0, FT-1, FT-1V",
     usd_delta_low=0, usd_delta_exp=0, usd_delta_high=0, lead_wd="2-22 (CNT estimate, 2-30 calendar days)", byu_h_delta=0,
     status="search-snippet (both repos); DAL G6 fetched 2026-11-27",
     source=CNT+"bom/bom.csv line 332; DAL parts.csv S4, G6, S23; CNT PR 54 used-candidates.csv SF16",
     note="CNT's price and link are copied from DAL's search extract (its own note says so), so neither repo has an independent OX-6 quote. No price break read. PR 54 found eBay OX-6/OX-12 at $548-878 but keeps it new (safety part). CNT has no O2 bump-test kit: DAL's S23 (Macurco OX-FTK, $670) could serve both if the rooms are near each other (unconfirmed). CNT models it in cad/library/macurco/OX-6.")
lead(lead="b. IDEC XW1E E-stop, FB boxes, HW operators", dal_ids="S1 (1/1/1, $1,000 line: XW1E-BV403M-R, FB3W-413Z, HW1K-2PB11, HW1B-M1F10-S, HW1P-1FQD-R-24V)",
     cnt_ids="SF4 (XW1E-BV402M-R x3, $36.62 Wolf / $50.65 DigiKey, 1-42 d); SF5 (FB1W-111Y x2, $22.58); E815 (HW1B-M1F10-S, $16.20); E829 (FB1W-111Z, $22.58, 42 d)",
     verdict="same part only for the HW1B-M1F10-S reset button (buy together); E-stop and box are the same family, different model",
     applies_to="FT-0, FT-1, FT-1V", usd_delta_low=-42.84, usd_delta_exp=-3.27, usd_delta_high=0,
     lead_wd="1-30 (CNT: 1-42 d; DAL's 2026-11-22 read gave ~81 d maker lead for the BV402)", byu_h_delta=0,
     status="fetched (CNT 2026-11-22/12-10; DAL IDEC list 2026-12-10)",
     source=CNT+"bom/bom.csv lines 288, 300, 314, 320, 321; DAL parts.csv S1; DAL cad/vendor/electronics/FIDELITY.md (BV403 = 3 NC)",
     note="DAL's E-stop is the 3 NC XW1E-BV403M-R (IDEC list $79.46); CNT's is the 2 NC BV402. Low delta = BV402 at Wolf ($36.62) in place of the BV403 at IDEC list, only if the third NC contact is unused (not checked). Exp = the reset button at DigiKey ($16.20) vs IDEC list ($19.47). DAL's box is the multi-hole FB3W-413Z; CNT's are one-hole FB1W-111Y/Z. CNT's BV402 price came from DAL's old electrical-bom.csv E5-04.")
lead(lead="c. Saginaw enclosures (AutomationDirect)", dal_ids="C6 (1/1/1, $1,000-1,500: SCE-24H2408LP + SCE-24P24 + DIN parts); E1 (1/1/0, $694.24-1,000: SCE-16EL1208SSLP 304 SS)",
     cnt_ids="G80 SCE-16H1208LP ($326, 3-10 d) + G80a SCE-16P12 ($25.50); E817 SCE-30H2408LP ($650, 1-5 d) + E818 SCE-30P24 ($109); DIN parts G80b-g, E821-E824",
     verdict="same family, not the same model; the DIN accessories are the same parts (buy together)", applies_to="FT-0, FT-1, FT-1V (C6); FT-0, FT-1 (E1)",
     usd_delta_low=0, usd_delta_exp=0, usd_delta_high=0, lead_wd="1-7 (CNT estimate, AutomationDirect stock)", byu_h_delta=0,
     status="fetched by CNT at AutomationDirect 2026-12-10; DAL C6 enclosure estimated from the 24 x 20",
     source=CNT+"bom/bom.csv lines 126-134, 302-310; DAL parts.csv C6, E1",
     note="No swap: E1 is the argon box (304 SS NEMA 4X, window bore, two latches per #350), so CNT's carbon-steel SCE-16H1208LP cannot replace it; C6 is 24 x 24 x 8, between CNT's 16 x 12 and 30 x 24. Identical accessories: DN-R35S1, DN-EB35, DN-T12-A ($75/100 in both), DN-G10, Eaton FAZ-C20-2-NA (DAL $79; CNT's -L variant $59). CNT's reads ($326, $650) bracket DAL's unread 24 x 24 price. AutomationDirect did not answer from this runner (2026-12-12T19:04Z).")
lead(lead="d. Mean Well DIN supplies", dal_ids="C5 (0/1/1, $212-356: SDR-240-24 + DDR-30G-12 + Zaber PS14S); C2 (HDR-60-5); L6 (2 x HDR-150-15); H2b (HRP-600-24, not DIN)",
     cnt_ids="E811 SDR-240-24 (TRC $104.38); E812 DDR-30G-5 ($35.36); SF11 SDR-120-24 ($62.14); SF12 DRC-100B ($53); G82 HDR-150-24 ($37.60)",
     verdict="same part for the SDR-240-24 (buy together / possible spare, unconfirmed); the rest are the same families at other voltages",
     applies_to="FT-1, FT-1V (C5)", usd_delta_low=14.20, usd_delta_exp=-45.00, usd_delta_high=-104.62, lead_wd="1-5 (CNT G82 stock; E811 lead not given)", byu_h_delta=0,
     status="fetched (CNT TRC 2026-11-22; DAL Mouser via TrustedParts 2026-12-11)",
     source=CNT+"bom/bom.csv lines 138, 296, 297, 327, 328; DAL parts.csv C5, C2, L6, H2b",
     note="C5's high end uses Antaira's $209 SDR-240-24; Mean Well's own is $104.38 at TRC (CNT) or $94.20 at Mouser (DAL's note). With those, C5 becomes $226-251: +$14 on the low end (DAL assumed $80) and -$105 on the high end. CNT's E811 price came from DAL's old electrical-bom.csv.")
lead(lead="1. Stock KF ports on the cube plates (E2)", dal_ids="E2 (0/0/1, $9,083.21-9,500, 5 x P108171 blank plates); E5 (0/0/1, $300-700); F2c (0/0/1, 114-228 h, which does not include the cube's KF ports)",
     cnt_ids="none matching (CNT's chamber is a stainless 4.5 in. CF 6-way cross, G10 C6-0450, with Lesker KF adapters, clamps and rings, G47/G111/G113-G118)",
     verdict="substitute: fits with a change (Ideal Vacuum's stock ported plates on the back and right plates; move the four ports to the stock 76.2 mm square and blank or use the two spares on each plate; the left plate stays bored in house). Lesker weld or half-nipple KF parts are not a fit (304 SS weld parts; the plates are 6061)",
     applies_to="FT-1V", usd_delta_low=331.94, usd_delta_exp=368.00, usd_delta_high=405.10, lead_wd="1-5 (plates 'Available Now', est. shipping)", byu_h_delta="-4.9 to -13.8 (exp -10.8) vs the real job; 0 vs F2c as counted",
     status="quote (idealvac.com pages 2026-12-12T18:59-19:01Z) + estimate (hours by analogy with MK-14; KF-25 blank $10-20)",
     source="idealvac.com P1011571, P1013748, P108174, P108171, P108102, P104599, P101243; DAL cad/ft_model.py lines 1441-1452; cad/vendor/enclosure-frame/ef_cube.py; fab/parts.py mk21_cube; fab/out/hours.csv MK-14",
     note="The plates have no machined bosses: the 7.62 mm boss is Ideal Vacuum's, and DAL bores each port as Ø26.2 + five #10-32 taps on a 48 mm circle (P108174's pattern). The six bores are not pieces in fab/parts.py, so F2c (114-228 h) does not count them; '66-228 h' is all of F2a-F2c. The frame P107540 comes with no plates or ports. P1011571 (four KF-25 bulkhead ports at (+-38.1, +-38.1) mm, from its STEP) is $534.71 on sale ($581.21 list), 39 available, against $492.24 for P108171. The left plate cannot swap: MON2's tilted light bore at (-45, -35.8) (MK-21c) overlaps the (-38.1, -38.1) port. Delta = two plates (+$84.94 to +$92.34) + four blanked spares at $61.75-78.19 each (ring $10.53, clamp $41.22 P108102 'Out of Stock' or $47.66 P104599, blank est.). Gap found: E5 does not price the six clamps and rings ($310.50 at P108102/P101243 prices).")
lead(lead="2. Stock CF viewport instead of the L8/L8b mount", dal_ids="L8 (0/0/1, $345-445: Edmund 38-990 $295 + slides); MK-02g (4.71 h, 2.76-10.76) and MK-02h (3.74 h, 1.78-5.29); L8b (1/1/0, $1,040.96-1,149.98) + MK-02a-e",
     cnt_ids="C10 Lesker VPZL-275Q (2.75 in. CF, Corning 7980, 35.6 mm view, uncoated, $276, 1-10 d est., qty 3); G17 Lesker VPZL-450 (4.5 in. CF, Kodial glass, 65 mm view, $270, 7-35 d est.)",
     verdict="FT-1V: substitute: fits with a change (it must be an AR-coated viewport, MPF via Ideal Vacuum, not CNT's uncoated VPZL-275Q, and MK-13 needs a CF mating feature); FT-0/FT-1: not a fit (the box is not a vacuum vessel, its 1.9 mm door can't take a CF flange without welding, and T3 needs 90 mm clear)",
     applies_to="FT-1V", usd_delta_low=997.71, usd_delta_exp=1115.21, usd_delta_high=1232.71, lead_wd="unknown (P1010666 'Out of Stock'; maker lead not stated)", byu_h_delta="-1.8 to -7.8 (exp -2.7)",
     status="quote (idealvac.com P1010666 2026-12-12T19:02Z, P1011634 19:01Z) + estimate (gaskets, interface, hours)",
     source="idealvac.com P1010666 and P1011634; "+CNT+"bom/bom.csv lines 30, 154; DAL parts.csv L8, L8b; fab/out/hours.csv MK-02g/h; fab/parts.py mk02_flange (beam within 14.8 mm of the window centre)",
     note="Stock AR-coated CF viewports exist: P1010666, 2.75 in. CF, HPFS fused silica, AR at 780 and 1064 nm (<0.25 % a surface), 1.42 in. (36 mm) clear, $1,312.71, out of stock; P1011634, 4.5 in. CF, AR at 532 and 1064 nm, 2.69 in. clear, $2,072.78, out of stock. The cube needs about 29.6 mm clear (scanned beam within 14.8 mm of centre), so a 2.75 in. CF clears it with ~3 mm a side. Uncoated VPZL-275Q: delta about -$39 to +$196 (exp +$78), lead 1-8 wd, but ~3.4-3.5 % reflected at each face (DAL's own L8b note), so it fails the AR requirement. VPZL-450 is Kodial glass, not fused silica. Delta = P1010666 + CF gasket and bolts ($30-65, CNT G65/G66) + CF-to-plate interface ($0 machined in MK-13 to ~$170 for a CF-KF40 adapter, est.) - Edmund 38-990 ($295) - ring and flange stock ($20-50 est.). Cover slides stay in both. Hours: MK-02g drops, MK-02h stays (re-drawn), +1-3 h for MK-13's CF seat.")
lead(lead="3. Accu-Glass feedthroughs for E5", dal_ids="E5 (0/0/1, $300-700 estimate, not chosen; drawn as 2 x Accu-Glass 9C-K25 + 2 KF25 blanks with tubes welded through)",
     cnt_ids="M23 Accu-Glass 100201 9D-K40 ($324, KF40, ships next business day); M23b vacuum cable 100330 ($283); M23c air cable 101040 ($98); M32 100791 9D-8TC-K40 (type K pins, KF40, $426, qty 0)",
     verdict="substitute: fits with a change (Accu-Glass is already DAL's drawn part; CNT's KF40 parts don't fit DAL's KF-25 ports, so use the KF25 9C-K25; E5's estimate is too low)",
     applies_to="FT-1V", usd_delta_low=536.00, usd_delta_exp=855.00, usd_delta_high=1174.00, lead_wd="1-5 (Accu-Glass ships next business day for stock items, per CNT M23)", byu_h_delta=0,
     status="quote (accuglassproducts.com 2026-12-12T19:03Z) + estimate (tube bulkheads $50-150 each)",
     source="accuglassproducts.com 9C-K25 (100016) and 9D-K40 (100201) pages; "+CNT+"bom/bom.csv lines 209-211, 225; DAL cad/vendor/gas-vacuum/FIDELITY.md (9C-K25)",
     note="9C-K25 (100016, 9-pin Subminiature-C on NW25, 5 A a pin) is $368.00; its vacuum-side cable 100110 is $265.00 (19 in.) and air-side cable 100020 $154.00 (48 in.). New E5 = 2 x $368 + two tube bulkheads ($50-150 each) = $836 low, with both cables $1,874 high. CNT found no 9D-K25 (404); D-sub and 19-pin circular start at KF40. CNT's note applies to DAL: type K through copper pins adds a junction error; Accu-Glass's type K feedthrough (100791) is KF40, so DAL would need a KF-40 port for it (a KF25 version's price was not read).")
lead(lead="4. Oil-free IDP-3 scroll pump instead of the rotary vane (E3), plus KJL gauge", dal_ids="E3 (0/0/1, $1,600-2,500: McMaster 4396K21 rotary vane $587.53, 4123K45 KF25 valve, Lesker MH-QF-B80 $335, KF parts, Agilent PVG-500)",
     cnt_ids="G40 Agilent IDP3B01 (new $3,609-3,718, candidate, no lead); G43 Lesker KJL275808 (KF40, $573; KF25 version KJL275807 $568); PR 54 G40 rows",
     verdict="substitute: fits with a change (NW16 inlet: a KF25-KF16 reducer replaces the flare adapter; 60 L/min against the 4396K21's 3 cfm, so pump-down takes ~1.4x longer; use the KF25 gauge KJL275807)",
     applies_to="FT-1V", usd_delta_low=786.47, usd_delta_exp=1912.47, usd_delta_high=3130.47, lead_wd="3-5 (open-box listing); rebuilt not stated; new not in CNT BOM", byu_h_delta=0,
     status="listing / search-snippet (PR 54, 2026-12-11) + DAL vendor-parts.csv (4396K21, 2026-11-20)",
     source="CNT PR 54 sourcing/used-candidates.csv G40 rows 1-10; "+CNT+"bom/bom.csv lines 80-81; DAL parts.csv E3; desktop-lpbf/vendor-parts.csv; pareto/controls/options.py (7 A)",
     note="Pump only: low = an as-is IDP3B01 ($1,000-1,300) + Agilent tip seal kit 5190-9561 ($374) = $1,374; exp = PTB Sales rebuilt ('starting at' $2,365, one-year warranty, 115 V and freight to confirm; the requester's ~$2,500); high = new list $3,718; each less the 4396K21's $587.53. Open-box new IDP3B01 with 0.2 h was $2,850. DAL's own E3 note had a used IDP-3 at $1,149.99 (2026-11-26). Gains: oil-free (no oil mist or backstreaming into the argon cell), 2.41 FLA against the 4396K21's 7 A (it would no longer need the counter circuit, pareto EL-PUMP-FT1V). Gauge: KJL275807 (KF25, $568) against the PVG-500 (open box $289 + ~$30 reducer, DAL cost-scenarios) is about +$249 more, reads 1e-4 to 1000 Torr with a display and needs 24 V; not added to the delta.")
lead(lead="5. CNT's gas panel parts (Swagelok, SS-4FW-7 filter, Alicat MC)", dal_ids="G1, G1b, G1c (option), G3, G3b, G7, G10 (FT0/FT1/FT1V per line); DAL has no inline filter",
     cnt_ids="G56 SS-4FW-7 x5 ($150-260 est., 1-10 d); G24-G28, C12 Alicat MC kits ($1,841, 1 SLPM-100 SCCM, 3-10 d); G52 SS-400-3, C29 SS-400-6, G54 SS-400-61; G32/G34/G86/G87 Swagelok 6LVV",
     verdict="filter: substitute: fits with a change (an addition after the regulator; 3/8 in. size on FT-1's 86 L/min feed); Alicat MC: not a fit (1-2 SLPM full scale against 20-86 L/min; DAL's G1c MCR-100SLPM covers that); Swagelok fittings: same parts (SS-400-6 in both); 6LVV: keep DAL's ASCO and McMaster solenoids",
     applies_to="FT-0, FT-1, FT-1V", usd_delta_low=150.00, usd_delta_exp=205.00, usd_delta_high=260.00, lead_wd="1-8 (CNT estimate, 1-10 d)", byu_h_delta=0,
     status="estimate (CNT: Swagelok list prices need a distributor login)",
     source=CNT+"bom/bom.csv lines 87-102, 156; PR 54 used-candidates.csv G56 (open box $68-75, kept new); DAL parts.csv G1c, G3, G7, G10",
     note="Delta is the filter only. Check its drop at FT-1's 86 L/min before choosing the size (not computed). An Alicat MC-5SLPM-class unit could replace G7's 2 L/min dwell branch (needle valve + solenoid) at about +$1,630 (not counted). CNT's own panel is a made 1/4 in. 6061 plate with machined spacers and brackets (G73, G77, G93, G94), not a stock panel.")
lead(lead="6. Vaisala DMT153 dew-point transmitter", dal_ids="none (DAL measures O2 only: G5 trace analyzer, G6 OX-6)",
     cnt_ids="G44 DMT153A2AA1A1A0A0N ($2,767-3,500 est.); G119 225220SP KF40 flange ($115-150 est.); G120 copper rings ($20-60 est.)",
     verdict="can't tell (no DAL requirement sets a moisture limit; mechanically it fits with a change: a KF-40 port or a KF25-G1/2 adapter on the cube, a sample cell on the box's exhaust tap)",
     applies_to="FT-0, FT-1, FT-1V (if adopted)", usd_delta_low=2902.00, usd_delta_exp=3306.00, usd_delta_high=3710.00, lead_wd="~5 (in stock at a US distributor, snippet)", byu_h_delta=0,
     status="estimate + search-snippet (PR 54: Selectum $3,168, Scaled Instruments $3,182.05, 2026-12-11)",
     source=CNT+"bom/bom.csv lines 84-86; PR 54 used-candidates.csv G44",
     note="Delta = DMT153 + flange + rings (CNT's ranges). No used DMT153 exists (launched 2026-03-05); a used DMT152 with a ~$600 factory recalibration (estimate) is $1,325-1,497, but it is discontinued and has no autocalibration. A box sample cell was not priced.")
lead(lead="7. CNT PR 54 used-market listings", dal_ids="E3 (IDP-3), S4/G6 (OX-6), E3 gauge, G1c (Alicat)",
     cnt_ids="PR 54 (merged 2026-12-11T19:49Z): sourcing/2026-12-11-used-market.md, used-candidates.csv (145 rows), used_savings.py, 42 screenshots",
     verdict="can't tell (asking prices of 2026-12-11, mostly read through search snippets and PicClick; PR 54 itself expects most to be gone); the IDP-3 rows are the useful ones (lead 4)",
     applies_to="FT-1V (IDP-3); FT-0, FT-1, FT-1V (OX-6)", usd_delta_low="", usd_delta_exp="", usd_delta_high="", lead_wd="", byu_h_delta=0,
     status="listing / search-snippet (2026-12-11)",
     source="https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/54",
     note="DAL-relevant rows: G40 IDP-3 (10 listings, $1,000-3,375; PTB rebuilt $2,365 with warranty), SF16 OX-6 ($548.31 lowest, kept new as safety-critical), G43 InstruTech CVM211 gauges ($350-540), G44 DMT152 ($725-1,350 + recal), G56 SS-4FW-7 ($68-75 open box, kept new), G39 Edwards PV40PKA KF40 angle valves ($220-300; DAL's E3 uses a manual KF25 valve). The Alicat rows are 1-2 SLPM and 100-500 SCCM, below DAL's range. PR 54 changed no BOM lines and contacted no sellers.")
lead(lead="Doesn't transfer: laser, scan head, RTC, Zaber, optics", dal_ids="L1, L3, L4, L5b, M1c/M1d, M2, MON optics",
     cnt_ids="none", verdict="not a fit (CNT's BOM has no fiber laser, scan head, scan card or f-theta lens; its stages are Thorlabs units for mechanical tests)",
     applies_to="FT-0, FT-1, FT-1V", usd_delta_low=0, usd_delta_exp=0, usd_delta_high=0, lead_wd="", byu_h_delta=0, status="read (both BOMs)",
     source=CNT+"bom/bom.csv", note="Confirmed. Keep DAL's ASCO 8262 and McMaster 8077K237 solenoids over Swagelok 6LVV (pneumatic, needs pilot solenoids and air).")
cols = ["lead","dal_ids","cnt_ids","verdict","applies_to","usd_delta_low","usd_delta_exp","usd_delta_high","lead_wd","byu_h_delta","status","source","note"]
with open(str(__import__("pathlib").Path(__file__).resolve().parents[1] / "cnt_leads.csv"),"w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); [w.writerow(r) for r in L]

S = []
def lv(**k): S.append(k)
lv(axis="chamber ports (cube KF-25)", level="machined (DAL current)", description="Left, right and back plates as P108171 blanks ($492.24 sale, $535.04 list, 17 available); six KF-25 bulkhead ports bored in house (Ø26.2 + five #10-32 taps each); 6 x P101243 ring ($10.53) + 6 x bulkhead clamp (P108102 $41.22, out of stock, or P104599 $47.66)",
   usd_low=1787.22, usd_exp=1870.00, usd_high=1954.26, lead_wd_low=5, lead_wd_high=15, byu_h_low=7.3, byu_h_high=20.7, applies_to="FT-1V",
   status="quote (plates, clamps, rings) + estimate (hours, shop queue)", source="idealvac.com P108171/P108102/P104599/P101243 (2026-12-12T18:59-19:01Z); DAL fab/out/hours.csv MK-14 (2.43-6.9 h a plate, used as the analogue); the ports are not in fab/parts.py")
lv(axis="chamber ports (cube KF-25)", level="stock (back and right plates bought ported)", description="Back and right plates as Ideal Vacuum P1011571 (four KF-25 bulkhead ports on a 76.2 mm square, $534.71 sale, $581.21 list, 39 available); left plate stays a bored P108171 (MON2's light bore overlaps a stock port); 6 rings + 6 clamps for the ports in use; 4 spare ports blanked (ring + clamp + KF-25 blank) or used",
   usd_low=2119.16, usd_exp=2239.00, usd_high=2359.36, lead_wd_low=1, lead_wd_high=5, byu_h_low=2.4, byu_h_high=6.9, applies_to="FT-1V",
   status="quote (idealvac.com 2026-12-12T18:59Z) + estimate (KF-25 blank $10-20, hours for the left plate)", source="idealvac.com P1011571 page and STEP (port positions); DAL cad/ft_model.py lines 1441-1452; fab/parts.py mk21_cube")
lv(axis="window mount (cube)", level="machined (DAL current)", description="Edmund 38-990 Ø50.8 x 9.53 fused silica, 1064 V-coat ($295) in the made ring MK-02g and flange MK-02h (stock $20-50 est.); cover slides and their holder (MK-02i/j, MK-02f) not counted (same in both)",
   usd_low=315.00, usd_exp=330.00, usd_high=345.00, lead_wd_low=1, lead_wd_high=10, byu_h_low=4.54, byu_h_high=16.05, applies_to="FT-1V",
   status="quote (window, Edmund via parts.csv L8, 2026-12-11) + fab hours", source="DAL parts.csv L8; fab/out/hours.csv MK-02g (2.76-10.76 h) and MK-02h (1.78-5.29 h)")
lv(axis="window mount (cube)", level="stock, AR-coated CF viewport", description="MPF zero-length viewport via Ideal Vacuum P1010666: 2.75 in. CF, HPFS fused silica, AR at 780/1064 nm <0.25 % a surface, 36 mm clear ($1,312.71, out of stock) + CF gasket and bolts ($30-65) + CF seat in MK-13 or a CF-KF40 adapter ($0-170 est.); MK-02h re-drawn, MK-02g dropped",
   usd_low=1342.71, usd_exp=1445.00, usd_high=1547.71, lead_wd_low="", lead_wd_high="", byu_h_low=2.78, byu_h_high=8.29, applies_to="FT-1V",
   status="quote (idealvac.com 2026-12-12T19:02Z) + estimate (interface, hours); lead unknown (out of stock)", source="https://www.idealvac.com/en-us/pp/P1010666; 4.5 in. version P1011634 $2,072.78 (out of stock); CNT bom lines 41 (bolts), 40 (gaskets)")
lv(axis="window mount (cube)", level="stock, uncoated CF viewport (CNT's part)", description="Lesker VPZL-275Q: 2.75 in. CF, Corning 7980, 35.6 mm view, 3.2 mm, uncoated ($276) + gasket, bolts and interface as above. Fails the AR requirement: ~3.4-3.5 % reflected at each face",
   usd_low=306.00, usd_exp=408.50, usd_high=511.00, lead_wd_low=1, lead_wd_high=8, byu_h_low=2.78, byu_h_high=8.29, applies_to="FT-1V (only if AR were dropped)",
   status="fetched by CNT 2026-12-10 (Lesker did not answer from this runner) + estimate", source="vertical-cloud-lab/autonomous-cnt-growth bom/bom.csv line 154 (C10)")
lv(axis="window mount (box)", level="machined (DAL current, no stock level)", description="Edmund 29-606 Ø100 x 5 NIR II window + two Ø4 in. slides (L8b) in MK-02a-e. No CF viewport fits: the box is a flow-purged NEMA 4X box with a 1.9 mm door, and T3 needs 90 mm clear",
   usd_low=1040.96, usd_exp=1095.47, usd_high=1149.98, lead_wd_low="", lead_wd_high="", byu_h_low="", byu_h_high="", applies_to="FT-0, FT-1",
   status="quote (parts.csv L8b)", source="DAL parts.csv L8b")
lv(axis="gas panel", level="machined (DAL current)", description="G10: made 380 x 460 x 6.35 mm 6061 plate on two angles, valve brackets and the HEPA's V cradle, three SS-600-3 tees, male connectors and an SS-400-R-6",
   usd_low=350.00, usd_exp=600.00, usd_high=850.00, lead_wd_low=5, lead_wd_high=10, byu_h_low=3, byu_h_high=8, applies_to="FT-0, FT-1, FT-1V",
   status="estimate (G10; the made pieces are not in fab/parts.py, so their hours are an estimate here)", source="DAL parts.csv G10; cad/vendor/gas-vacuum/FIDELITY.md (gas_panel, made)")
lv(axis="gas panel", level="stock (valves on the Justrite stand's own panel)", description="Mount the regulator outlet line, solenoids, needle valve and flowmeter on the control panel of the Justrite 35306 stand DAL already buys (G10b), with stock brackets; drop the made plate, angles and brackets. Lines get longer (the panel moves to the cylinders); panel size not read",
   usd_low=150.00, usd_exp=275.00, usd_high=400.00, lead_wd_low=1, lead_wd_high=5, byu_h_low=1, byu_h_high=2, applies_to="FT-0, FT-1, FT-1V",
   status="estimate (not in either repo)", source="DAL parts.csv G10b (Justrite 35306, 'control panel on top', $522, already counted)")
lv(axis="gas panel", level="add-on from CNT (either level)", description="Swagelok SS-4FW-7 7 um all-welded inline filter after the regulator (CNT G56); 3/8 in. size for FT-1's feed",
   usd_low=150.00, usd_exp=205.00, usd_high=260.00, lead_wd_low=1, lead_wd_high=8, byu_h_low=0, byu_h_high=0, applies_to="FT-0, FT-1, FT-1V",
   status="estimate (CNT; Swagelok prices need a distributor login)", source="vertical-cloud-lab/autonomous-cnt-growth bom/bom.csv line 98 (G56)")
scols = ["axis","level","description","usd_low","usd_exp","usd_high","lead_wd_low","lead_wd_high","byu_h_low","byu_h_high","applies_to","status","source"]
with open(str(__import__("pathlib").Path(__file__).resolve().parents[1] / "stock_vs_machined.csv"),"w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=scols); w.writeheader(); [w.writerow(r) for r in S]
print(len(L), len(S))
