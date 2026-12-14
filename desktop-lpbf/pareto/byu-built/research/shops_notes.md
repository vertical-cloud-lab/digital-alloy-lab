# BYU shops for the desktop LPBF's parts: what to make where (2026-12-14)

All rows and links are in `shops.csv`. Tags: **[C]** = a cited source says it; **[A]** = my assumption or estimate. Nobody was
contacted. BYU's websites return HTTP 403 to this runner, so BYU pages were read from Wayback copies (dated 2021-2026, given per
row). The ME booking sites (simplybook.me) and the library's printing guide were read live today. The lab buys through ME Orders
and the ME department card (byu-vcl records), which helps with ME's EB 117 and Project Support Center.

## Which shop for what
- **(a) CNC-milled aluminum and stainless, ±0.05 mm.** First choice for gland and seal parts: the PF Manufacturing Shop, 108 CTB (formerly the PML). It has staff machinists and multi-axis CNC mills, takes work orders from all departments, and charged academic departments $65/h when it last published rates [C]. Holding ±0.05 mm is routine for its staff [A]. Free alternative: EB 117, where a TA writes the CAM from your STEP file and runs the Haas VF-4 (4-axis, 40 x 20 x 25 in.) or the DM1 [C]; quality and dates depend on the TA [A]. Physics' Haas VF-2SS has probes, but nothing says it takes other departments' work [C].
- **(b) Bored or reamed H7 bores; lapped faces.** H7 bores with a boring head or reamer on a VMC or CNC lathe: PF staff first, an EB 117 TA second [A]. No BYU page lists honing, lapping, a CMM or a roughness tester [C]. The only grinder listed is MFGEN 101's surface grinder, run by a TA [C]. Lapping isn't named anywhere: plan hand lapping on a granite plate, or send the faces out with the honing [A].
- **(c) Turned parts (piston rods, discs from bar).** Simple parts: EB 117's manual lathes after one-on-one training [C]. Lab students turned 6063 cups and plugs there in fall 2026, but EB 117 wouldn't let them use a parting tool; "the CTB machine shop will" [C: byu-vcl PR 277]. Tight fits or live-tooled features: EB 117's Haas ST-25Y (TA-run) or PF's live-tool CNC lathe (staff) [C]. Start piston rods from bought ground-and-polished shafting, then cut and face [A].
- **(d) Sheet-metal cutting and bending.** Outside first: SendCutSend (cut, bend, PEM inserts, anodize; quoted 2026-11-22, 5-15 days) and OSH Cut [C: repo quotes]. At BYU: EB 117 (CNC press brake, waterjet, plasma); MFGEN 101 (sheet-metal consultation and shear, TA-run); the PF Welding Shop (plate shear, plasma) [C].
- **(e) TIG welding of stainless and aluminum.** Vacuum-boundary 316L seams: PF Manufacturing (GTAW and YAG laser micro-welding, staff) [C], or LACO Technologies in Salt Lake City (certified welders plus a helium leak test; named in the repo, not yet asked) [C]. Helium-test after either. Brackets and aluminum off the vacuum boundary: the PF Welding Shop, 166 BRWB (steel, stainless, aluminum); MFGEN's weld lab for a student who has taken a welding class (non-majors need approval); or EB 117's welder [C].
- **(f) Wire EDM.** PF Manufacturing (staff, work order) or MFGEN 101 (TA-run by consultation; the repo notes it was off-line until 2025-09-03) [C]. No sinker EDM is listed [C]. Outside rates are $65-180/h (search snippets in `research.csv`) [C].
- **(g) 80/20-style extrusion cut to length, ends tapped.** Order it cut and end-tapped by an 80/20 distributor [A: check that the order page offers both]. PF's 2024 price menu had an "80-20 Extrusions" item, but that page wasn't archived [C]. In house: the ECE ELC shop in the Clyde Building has a band saw, miter saw and drill press after Y-Train training [C]. Tap by hand; the lab owns no tap set [C: byu-vcl].
- **(h) 3D printing in PC, PETG and PEEK.** PC and PETG: the lab's own Bambu H2D (350 °C nozzle, 120 °C bed, 65 °C chamber). Read 2026-11-19: left 0.4 mm hardened steel, right 0.6 mm; a 0.2 mm hotend was used 2026-12-03 [C]. Read the installed nozzles before each print (CLAUDE.md rule). EB 117, the HBLL Makerspace and the AML print only PLA, PETG, TPU, ABS and nylon [C]. PEEK: no BYU printer is listed for it [C], and the H2D runs below the temperatures PEEK grades usually need [C: Bambu spec, MatterHackers guide]. Buy PEEK prints from an industrial service, or machine the part from PEEK stock at EB 117 or PF [A].
- **LPBF coupons.** The ME Project Support Center's equipment is in the lab's own building: cutoff saw and polishers in CB 104 and CB 121, hardness and tensile testers in CB 123, argon and vacuum furnaces in CB 121. Training is 15-120 min per machine [C].

## Student hours: a learning penalty
The repo's machining hours (`fast-track/fab/hours.py`, PR 266's `hours.py`) are trained-machinist hours. They assume 0.75 h a vise setup and production-shop setup medians from Modern Machine Shop, and the fab README says "none of them has been checked against a timed piece" [C]. They fit PF staff. For students [A, except where tagged]:

| Who does the work | Hours, as a multiple of the model's | One-time cost |
|---|---|---|
| PF staff machinist | 1.0 (billed) | none |
| EB 117 TA writes the CAM and runs the CNC | student present for ~0.3-0.5 of the CAM and run time; TA time free | at least 2 appointments a part [C]; 1-3 weeks a batch [A] |
| Trained student, manual machines, after about 10 similar parts | 1.3-1.5 | none |
| First-time student, manual mill or lathe | 2.5-3 for the first 3-5 parts, then down an 80-85 % learning curve | 1-2 h training per machine (lengths not published), 1-2 h of safety modules |
| First-time student writing their own CAM | +20-40 h before the first usable program | CNCCookbook's survey found CAM has the steepest learning curve [C] |

- **Evidence.** First-time lab students made 2 cups and a rod "in a couple hours". Then 4 plugs came out "just barely too small for a press fit", with "a lot of extra work and wasted material" [C: byu-vcl PR 277, DAL #152].
- **Remakes and gates.** Budget one remake for every press fit, H7 bore and gland [A]; the model's high case remakes only 3 pieces [C]. Manual use of MFGEN 101 needs a semester course, MFGEN 220 or ME EN 382 [C]. Physics' shop never lets anyone work alone [C], which doubles person-hours for solo jobs there [A].

## Where the model's $65/h comes from
- **The code.** `SHOP_RATE = 65.0` is set in `pareto/front/evaluate.py:27` and `fast-track/lean/lean_cost.py:63` (2026-12-12).
- **The source.** Both take it from PR 266's outsourcing study (2026-11-22): `analysis/outsourcing/should_cost.py:34`, `analysis/route/route_calcs.py:35`, and the "shop rate (BYU)" row of `analysis/out/outsourcing/research.csv`. That row is the PML's labor rate for academic departments, then seen only as a search snippet: $65, or $85 non-academic and $95 off campus.
- **Now confirmed.** A Wayback copy of the PML's older site (pml.et.byu.edu, 2021-01-14, site © 2015) gives "Academic Departments $65.00 / hour" ($80 and $90 for the other two then) [C]. The 2026 PF page publishes no rate [C].
- **What it prices.** $65/h is PF staff time. It is not the cost of a student working in EB 117: there, cash is $0, and the hours (times the penalty above) belong at the model's $30/h `LABOR_RATE` [A]. Ask PF for its 2026 rate.

## Outside options in issue 344 / PR 345 (`fabrication-gaps.md`, unmerged; nothing in it was quoted)
Links: [issue 344](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/344), [PR 345](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/345), [fabrication-gaps.md @ 93893b5](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93893b598c88ef29e7b3a5a53ce757f64dd9844a/desktop-lpbf/fabrication-gaps.md).

- **Welding.** LACO Technologies, Salt Lake City (vacuum chambers, certified welders, helium test; lacotech.com). BYU PF Manufacturing (GTAW, laser micro-welding). [JawsTec](https://www.jawstec.com/Stainless-Steel-Sheet-Metal-Fabrication-Service-Lehi-Utah.html), Lehi (stainless TIG on sheet); RQ Enterprises and Rocky Mountain Stainless, both Lehi. MFGEN's weld lab, for a student with a welding class, off the vacuum boundary only. The overflow bin's own maker can weld its grip fin. No Utah weld shop publishes a rate.
- **Helium leak test.** LACO TITAN rental: $300 a day (pick-up and return only), $700 a week, $2,100 a month (LACO's rental form, read 2026-12-09). High Vac Depot rents a Phoenix Quadro Dry from $850 (search snippet); ATEC and Edwards rent but publish no rates. BYU's cleanroom or Physics vacuum labs might lend a detector (not asked). Consumables: an Ideal Vacuum spray-probe kit, $489.
- **Sheet metal and cutting.** SendCutSend, quoted: guard door $138.78; base plate $666.42 (MIC-6, 0.5 in.) or $689.66 (6061, 0.625 in.); CNC parts $47.55-1,075.62. OSH Cut: $22.85 for a 316 liner. BYU waterjets: EB 117 by booking; the MFGEN waterjet, staff-run by quote (listed at 101 CTB on one page and 108 CTB on another). Utah waterjet shops, no rates: Interwest (North Salt Lake), Allotech (Salt Lake City), GRIT Cutting Solutions (Ogden).
- **Wire EDM.** PF 108 CTB; MFGEN 101. Outside: $65-180/h; Clemson $100/h; Boise State $50 a machine-hour.
- **Anodizing and finishing.** SendCutSend anodizing. Pioneer Metal Finishing, Salt Lake City (Type II and III, passivation; quote only). Triple T Heat & Plating, and Anodizing & Metal Coatings (directory listings only). Vegas Metal Finishing, by mail: $100-150 a rack of 1-4 parts. Electropolishing and passivation, by mail: Able (Chicago), Harrison and Delstar (Houston), Technical Plating (Minneapolis), Steel & O'Brien; none found in Utah.
- **Grinding, honing, lapping.** Honing, no prices: Engis, Lee's Grinding (bores 1-63.5 mm), Condor Engineering, Protomatic. Utah: Wheeler Machinery (honing only as part of a cylinder repair); Superior Grinding & Swiss Machining, South Salt Lake (grinding up to 5 x 24 in.). CRC Distribution's 316 honed tube, SSHT-2000X2250. Lapping isn't named anywhere.
- **Machining.** Quoted: JLCCNC (2026-11-22 and 11-25), SendCutSend CNC, and Xometry (quote Q99-3073-1666 on the current branch). No price: Protolabs, Fictiv, RapidDirect, Protolabs Network (Hubs), Craftcloud and PCBWay. Unquoted job shops are costed at $110/h. A desktop CNC in the lab (Carvera $5,799, Carvera Air $2,699, Langmuir MR-1 from $5,195) doesn't pay on the full machine, PR 345 finds.

## Still open
- **PF.** Its 2026 rate and queue, whether it routinely holds ±0.05 mm and H7, and whether it TIG-welds 316L with back-purge.
- **EB 117.** Whether its TAs will take a 30-70 h research batch; training session lengths; waterjet fees.
- **Other shops.** Whether the Physics and Chemistry shops serve other departments; the MFGEN weld lab's room; any BYU honing or lapping.
- **Purchasing.** The capstone pages require two quotes and a BYU vendor number for off-campus shops. Check whether the lab's ME Orders route asks the same.
