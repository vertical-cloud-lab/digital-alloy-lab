# Motion for CuDED-1: subsystem Pareto study (issue 522)

The XY table, the Z and their drives for CuDED-1, the copper DED machine of issue 469. Prices were read live on
2026-12-17 (04:14-04:30 UTC) unless a row says otherwise; every read is in [`reads.csv`](reads.csv). Nothing was
bought, quoted by a person or tested. Numbers not read or modeled are labeled estimate.

## Answer

**Keep CuDED-1's motion as designed: an XY cross table of two FUYU FSL120 300 mm ball-screw modules under the head,
an FSL120 200 mm Z on the chamber roof, three closed-loop NEMA 23 steppers (the Z with a brake) on step/dir from the
Mesa 7I96S. It costs about $4,000 expected ($3,500-6,000), not $2,500, and takes about 6 weeks (3-10), not 3.**

- **It is the cheapest option on the front with risk at most 0.40 and nozzle error at most 150 µm**
  ([`front.py`](front.py), [`out/front.csv`](out/front.csv)).
- **It is the only cheap module with the maker's own price and ratings.** FUYU's Alibaba listing gives $766 for 1-99
  pieces, 100 kg horizontal and 50 kg vertical, 0.01 mm, 2,050 N thrust and a fully enclosed body. That is more
  than 3 times the table's 29 kg and the head's 15 kg. The CAD already models this module.
- **The drives are not the decision.** Three closed-loop kits (Z with a 2.8 N·m brake) cost $233 live, and three
  400 W AC servos with step/dir input $318.
- **The error at the nozzle comes from the table, not the module.** The table tilts under the moving 16 kg payload
  (about 50 µm), and the screw grows under the 400 °C heater (about 30 µm over a 4 h build, from [`table_model.py`](table_model.py), an estimate). Together
  they outweigh the module's repeatability and backlash (40 µm). The total is about 120 µm.
- **Runner-up: Velmex BiSlide stages** (`M-VELMEX`). They have the lowest error (55 µm), take 3 weeks, are US-made
  and run on any step/dir drive. They cost about $6,000, but Velmex publishes no prices, so that is an estimate.
- **Cheaper, but riskier:** generic HGR20 sliding tables (about $2,000) and TBI or KNK enclosed modules (about
  $2,000). Both are listings whose stroke and ratings the pages don't confirm; the HGR20 tables are open.

## The fast track's assumption: partly confirmed

| Fast-track row | Assumed | Live read, 2026-12-17 | Verdict |
|---|---|---|---|
| `M-LINKIT` | $1,500 / $2,500 / $5,000, 2/3/5 weeks, 60 h, 10 kg payload, all estimate | $3,566 / $3,951 / $5,833, 3/6/10 weeks. FUYU FSL120 $766 each ([listing](https://www.alibaba.com/product-detail/_60770139692.html)) + 25 % duty (estimate) + freight ($42 ocean minimum to $600, estimate); drives $233.17 ([StepperOnline](https://www.omc-stepperonline.com/search/CL57T)); Mesa 7I96S $149, out of stock ([Mesa](https://store.mesanet.com/index.php?route=product/product&path=83_85&product_id=374)) | **Layout, modules and drives confirmed; cost and lead refuted.** Each module costs 2.2-2.6 times the BOM's estimate. Ocean transit alone is 17-24 days. |
| `M-PRECSTAGE` | $9,408 / $11,819 / $26,500, 2/4/8 weeks, 25 kg | Same prices ([Zaber X-LRQ](https://www.zaber.com/products/linear-stages/X-LRQ-E), [X-LSM](https://www.zaber.com/products/linear-stages/X-LSM-E), [Newport ILS250CC](https://www.newport.com/p/ILS250CC)); lead now 1-5 days | **Price confirmed, fit refuted.** The stages have built-in controllers, so LinuxCNC can't drive them by step/dir. The Z's 30 N·m moment rating is under the head's 44 N·m. X-LSM: 25 kg and 55 N, under the 29 kg table and the 146 N head. Zaber's range is 0-50 °C. |
| `M-CNCCONV` | $4,000 / $7,000 / $11,000 | The Tormach 440M behind the high case is $8,963 and travels 254 x 159 x 254 mm ([Tormach](https://tormach.com/440m)) | **Refuted for CuDED-1:** under the 300 x 300 mm gate, and a mill doesn't fit the 0.38 m³ chamber. |
| `M-UR12E` | $1,000 / $2,500 / $5,000 | not re-read (the lab's arm) | Off CuDED-1 by decision 7, as before. |

**Delta against the fast track:** about $1,500 more expected on the motion line (about $4,000 against $2,500; exact values in [`pick.json`](pick.json)).

## Loads and gates (from the design files)

Masses come from the CAD's part list ([`../../../cad/out/parts.json`](../../../cad/out/parts.json); run
`python3 motion_model.py`):

- The X axis carries **15.6 kg**: table top, heater stack, substrate, clamps, power-meter head and the test wall.
- The Y axis carries **29.0 kg**: the X payload plus the X module and the Y carriage plate.
- The Z carries **14.9 kg** (head group and half the bellows) on a 300 mm arm, which loads its carriage with
  **43.8 N·m**.

Gates: 300 x 300 x 200 mm of travel; horizontal rating of at least 29 kg; Z rated for 15 kg and, where the maker
states a moment, 44 N·m; CuDED-1's table-under-fixed-head layout in the 0.38 m³ chamber; step/dir for LinuxCNC;
motion wall power within 0.6 kW; the safety column.

## Options and front

<!-- table: expected cost (low-high); lead weeks expected (low-high); horizontal / vertical rating, kg;
repeatability / backlash, um; nozzle error, um; risk; failed gates; status -->

| Option | Cost, expected (low-high) | Lead, wk | Rating H / V, kg | Rep. / backlash, µm | Nozzle error, µm | Risk | Gates failed | Status |
|---|---|---|---|---|---|---|---|---|
| `M-LINKIT` **pick** | $3,951 ($3,566-$5,833) | 6 (3-10) | 100 / 50 | 20 / 20 | 119 | 0.35 | none | listing; estimate (freight, duty, covers, lead) |
| `M-CNMOD` (TBI JTG12, KNK KD) | $1,826 ($1,299-$4,546) | 7 (5-10) | 70 / 20 | 20 / 20 | 143 | 0.45 | none | listing (ranges); estimate |
| `M-HGR20` (generic tables) | $2,087 ($1,243-$3,579) | 4 (2-8) | 250 / 50 | 30 / 50 | 135 | 0.52 | none | listing (search page); estimate |
| `M-KKHIWIN` | $4,678 ($3,352-$7,209) | 4 (2-8) | 60 / 20 | 10 / 20 | 133 | 0.31 | none | estimate (quote only) |
| `M-USCAT` (MISUMI, Thomson, Lintech) | $5,278 ($3,652-$9,309) | 3 (1-7) | 50 / 20 | 10 / 20 | 133 | 0.31 | none | estimate |
| `M-VELMEX` runner-up | $6,028 ($3,652-$10,059) | 3 (2-6) | 136 / 45 | 4 / 13 | 55 | 0.35 | none | data sheet; estimate (price) |
| `M-FSLSERVO` (AC servos) | $4,030 ($3,652-$5,529) | 6 (3-10) | 100 / 50 | 20 / 20 | 119 | 0.37 | none (dominated) | listing; estimate |
| `M-CBEAM` (V-slot, comparison) | $1,349 ($1,178-$2,450) | 2 (1-4) | 15 / 10 | 50 / 50 | 850 | 0.59 | table and Z payload | listing; estimate |
| `M-GANTRY` (head moves in XY) | $5,313 ($4,750-$7,775) | 6 (3-10) | 100 / 50 | 20 / 20 | 97 | 0.60 | layout and chamber | listing; estimate |
| `M-PRECSTAGE` | $11,819 ($9,408-$26,500) | 1 (1-3) | 100 / 20 | 5 / 25 | 122 | 0.59 | Z moment; step/dir | listing |
| `M-CNCCONV` | $7,000 ($4,000-$11,000) | 3 (1-6) | 68 / 20 | 20 / 25 | 79 | 0.58 | travel; layout | estimate; listing (high) |
| `M-UR12E` | $2,500 ($1,000-$5,000) | 2 (1-4) | 12 / - | 50 / 0 | 100 | 0.54 | layout; step/dir; safety | estimate |

![front](out/front.png)

**Objectives** (all minimized; [`front.py`](front.py), shared model in [`motion_model.py`](motion_model.py)):

- **Expected cost** of the whole subsystem as installed: axes, drives, supply, covers, switches, cables and the
  step/dir card.
- **Expected lead**, from order to arrival.
- **Nozzle error.** This is how much the deposit point's XY position varies over the travel and over a build:
  repeatability, plus backlash, plus the Y carriage's roll under the X payload at the end of travel times the
  deposit height (0.18 m), plus the X screw's growth over 0.3 m (31 µm over a 4 h build, from `table_model.py`, estimate). The roll stiffness is
  the maker's where published (Zaber, Velmex) and an estimate elsewhere.
- **Risk:** 1 minus the product of (1 - p) over four estimated chances. These are powder or spatter getting into the
  axes, a thermal problem, an integration problem (unclear specs, no step/dir, tuning) and a supply slip. The values
  are in each row's `function_metrics`.

The front holds six options. The pick rule is the cheapest on the front with risk at most 0.40 and error at most
150 µm. Both thresholds are estimates: ±75 µm is a third of a 0.5 mm layer and well inside a 2 mm bead.

## The table under the heater ([`table_model.py`](table_model.py), under 1 s, writes `out/table_model.json`)

A lumped conduction, convection and radiation network of the heater stack, table top, X module and Y module, stepped
over 6 h. Masses are the CAD's; insulation values are the design's (25 mm board, k 0.08 W/m K); contact conductances,
emissivities and exposed areas are estimates, so read the results as screening numbers.

| Case | Table top, steady | X screw rise over a 4 h build | Screw drift |
|---|---|---|---|
| As the CAD draws it (board and four ceramic standoffs on the table top) | 69 °C | 8.8 K | 31 µm |
| Thicker board (50 mm) | 50 °C | 5.1 K | 18 µm |
| With the water-cooled base plate of BOM line T03 | 29 °C | 0.8 K | 3 µm |

- **Heat into the table is small** (about 60 W as drawn), so the table stays under 70 °C and no module sees its
  rating limit. The thermal term is 31 µm of the 119 µm nozzle error; a cooled plate or a 50 mm board removes most of it.
- **Tilt dominates:** the Y carriage rolls 0.015° under the X payload at the end of travel (FSL120 roll stiffness is
  an estimate), which moves the nozzle 48 µm; Velmex's published stiffness gives 7 µm. The X module's bending is under 1 µm.
- **Warm-up growth of the parts on the table:** the heater plate grows 0.9 mm and the substrate 1.0 mm, so the
  fixtures must float (the design's pins do).
- The model is unmeasured: log the screw's temperature and a dial indicator reading at the first heat-up.

## Z brake and limit wiring (estimate; nothing bought or tested)

- **Z load:** 14.9 kg is 146 N down. A 1605 screw (5 mm lead) has an efficiency near 0.9, so it back-drives and the
  head would fall when the motor loses power. The brake on the Z motor (2.8 N·m, 24 V, released when energized) holds
  it; the fall-back is a gas spring or counterweight carrying about 90 % of the head.
- **Brake wiring:** the 24 V brake coil runs from a relay on the 7I84U output, in series with the safety chain's
  contact, so any trip or power loss drops the brake. LinuxCNC releases it before enabling the drive and sets it
  after disabling (a 100 ms delay each way, estimate).
- **Limits and homing:** one normally closed limit switch at each end of X, Y and Z, wired in series per axis on the
  7I84U inputs, plus a home switch on one end of each axis (the BOM's M05 has the switches). Z homes first (up), then
  X and Y. Normally closed so a cut wire stops motion.
- **Hard stops:** the module's end blocks stop the carriage mechanically; set software limits inside the switches too.

## Proposed BOM changes (for the integration step; `bom.csv` not edited)

Old values are from the audited BOM ([`../../../design/audit/bom_audited.csv`](../../../design/audit/bom_audited.csv)).

| BOM line | Change | Old (ext, low-high) | New (ext, low-high) | Source |
|---|---|---|---|---|
| M01 | price the two XY modules at FUYU's FSL120 listing | $700.00 ($400-9,000), estimate | $1,532.00 ($529.38-1,826.38), listing | [FUYU FSL120 $766](https://www.alibaba.com/product-detail/_60770139692.html); low: 2 x HGR20 heavy-duty table $264.69; high: 2 x AliExpress FSL120 $913.19 |
| M02 | price the Z at the same listing | $300.00 ($200-2,500), estimate | $766.00 ($357.77-913.19), listing | same; low: HGR20 Z module $357.77 |
| new (`new-M-LINKIT`) | import duty (25 %, estimate) and freight for the three modules | none | $874.50 ($263.79-1,284.89), estimate | FUYU's ocean freight from $0.84/kg (50 kg minimum, 17-24 days) |
| M03 | none: live re-read matches the audit ($233.17) | $233.17 | $233.17 | [StepperOnline](https://www.omc-stepperonline.com/search/CL57T) |

Together these add about $2,000 to the audited BOM's Motion subtotal (exact values in [`pick.json`](pick.json)).

## Open questions

- **For Sterling:**
  - Order the FUYU modules early, because of ocean freight and the Chinese New Year (2027-02-06). The other route is
    to ask Velmex for a quote: US-made, about 3 weeks, the lowest error.
  - Is a 6-week lead on motion acceptable? Motion is not on the critical path while the chamber is built (fast
    track plan: build weeks 6-9).
- **For the controls study:** the Mesa 7I96S was out of stock at 04:14 UTC. The three drives' alarm outputs need
  three more inputs, which go on the 7I84U.
- **For the CAD children (ping 7: motion, bed and heater):** the table model above gives the loads and temperatures to draw against. The brake and limit wiring above needs their I/O counts checked by the controls study.
  - The BOM's T03 lists a water-cooled base plate under the heater, but the CAD doesn't draw one. Is there one?
  - FUYU's folded-motor FSL120 drawing (FSL120-X) is still unread.

## Done / not done

- Done: live reads of the leading options and of every fast-track M- row except `M-UR12E` (the lab's arm);
  `options.csv` (12 options); `motion_model.py`; `front.py` with `out/front.csv` and `out/front.png`; `pick.json`; `table_model.py` (feeds `front.py`).
- Not done (checkpoint 2 and extensions):
  - a live price for the 48 V 350 W supply (TRC answered 429, DigiKey has no listing of that exact part; the BOM's M04 stands);
  - an igus drylin price (its search page shows none and its product pages returned 404);
  - a check of the brake and limit wiring against the controls study's I/O count (`custom-ded/pareto/subsystems/controls/`).

## Reads

59 reads: 23 through the lab Pi's browser, 30 with plain WebFetch, 3 with curl and 3 web searches. Blocked or empty:

- AliExpress product pages render no data through the Pi, so only search-page prices are used.
- DirectIndustry, Machinio and TRC refused the runner (403, 403, 429).
- Thorlabs rendered empty pages.
- DMM, HIWIN US and igus returned 404.
- The OpenBuilds store's domain no longer resolves.
- FUYU, Velmex, HIWIN (Proax) and MISUMI show no prices.

No site showed a bot check.
