# Pareto study: every made part outsourced (issue 391, 2026-12-12)

BYU only assembles: every custom piece of the fast-track machine (MK-01 to MK-30, 79 pieces in
[`fab/out/pieces.json`](../../fast-track/fab/out/pieces.json)) is bought from an outside shop or a catalog, and
BYU does at most drill-press and hand work. This folder finds the cheapest route for each piece that arrives in
time, prices what simplifying a piece saves, and fits price and lead time to the piece's machining so an unquoted
variant can be predicted. Results are in [`options.csv`](options.csv) (`area = made_parts`, 695 rows, the shared
Pareto format, plus 7 bundle rows).

## Answer

All prices below are vendor quotes read Dec 9–12, 2026, for a Monday Dec 14 order. Utah sales tax is not included.

| scope | pieces | outside price | BYU hours | last piece in hand | source |
|---|---:|---:|---:|---|---|
| S1 | 11 | $666.45 | 5.3 | Dec 28 (day 14) | [`out/best.md`](out/best.md) |
| S1 + S2 | 18 | $1,051.19 | 10.3 | Dec 28 (day 14) | same |
| through FT-0 | 33 | $2,717.77 | 23.2 | Jan 4 (day 21) | same |
| **through FT-1, the first print** | **43** | **$3,025.16** | **27.9** | **Jan 5 (day 22)** | same |
| FT-1T3 add-on (T3 bed) | 22 | $2,385.69 | 15.1 | Jan 6 (day 23) | same |
| FT-1V add-on | 14 | $3,279.82 | 5.1 | Jan 6 (day 23) | same |
| all 79 pieces | 79 | $8,688.12 | 48.0 | Jan 6 (day 23) | same |

1. **Through FT-1, every made piece bought outside comes to $3,025 with 28 BYU hours**, each piece in hand by its
   need date ([`lean/README.md`](../../fast-track/lean/README.md)'s early-end dates). Each pick is the cheapest
   quote that had the drawing's tolerances in front of the vendor and that passes the safety screen: Xometry as
   drawn or simplified, JLCCNC with the drawing attached for four simplified pieces (finding 6), OSH Cut and
   SendCutSend for the flat redesign, OSH Cut for the gussets and the AE hold-down, and catalog parts. Quotes made
   from the model alone (JLCCNC's Dec 11 prices, SendCutSend CNC) and the prints bring it to a floor of $2,063
   ([`out/best.md`](out/best.md), "Floors").
2. **The planned dates now cost little; earlier dates or slack still cost a lot**
   ([`out/best_tradeoff.csv`](out/best_tradeoff.csv)):

   | every need date moved by | through FT-1, at the vendor's date | with 2 business days of slack |
   |---|---:|---:|
   | −3 days | $4,830.10 | $7,688.28 |
   | as planned | **$3,025.16** | $4,823.42 |
   | +3 days | $3,020.47 | $3,106.05 |
   | +5 days | $3,005.90 | $3,020.47 |
   | +7 days | $2,981.64 | $3,005.90 |
   | +10 days or more | $2,981.64 | $2,981.64 |

   S1 and S2's three costliest machined pieces now go to JLCCNC's Standard build (made in China, in hand Dec 28),
   and most of FT-0's to Xometry's economy tier (made abroad, in Dec 31, in hand Jan 4 because BYU is closed Dec 31
   and Jan 1). So the planned dates cost only $44 more than the cheapest set, a week later. Three days earlier, S1
   and S2 need day 13 and FT-0 day 18. JLCCNC's Expedited build still covers S1 and S2, but FT-0's pieces miss
   economy and pay Xometry's standard tier: $1,805 more. Two business days of slack at the planned dates costs $1,798
   more for the same reason. Economy's late end (Jan 5) misses FT-0's Jan 4, and JLCCNC Standard's (Jan 4) misses S1
   and S2's Dec 30, so those three go to Expedited. Whether a few days of margin are worth that is the optimizer's
   call. Every row covers all 43 pieces, with each vendor's order charge counted once. Before OSH Cut priced MK-09g
   and MK-15d, no quote delivered those two at −3 days, so the version of this table in `fdb29b6c` left them out of
   that row.

   For the optimizer, `options.csv` carries each schedule as one row, `MP-bundle-*`: the whole set of picks with its
   summed price, the last piece's lead and the BYU hours. The picks themselves are in
   [`out/best_bundles.csv`](out/best_bundles.csv).
3. **Simplifying a piece cuts the domestic-tier price, not the economy price**
   ([`out/simplified.md`](out/simplified.md), [`out/simplified_vs_as_drawn.csv`](out/simplified_vs_as_drawn.csv)).
   Fifteen pieces were redrawn without what only a drill press or a bought fit needs: a setup that only drilled a
   side hole, a ±.0005″ callout on a split clamp or an O-ring face, black anodize on a port. They were re-quoted
   against the same pieces as drawn, at the same tier and quantity:

   | tier | pieces | median change | range |
   |---|---:|---:|---|
   | economy (made abroad) | 12 | −3 % | −20 % to +3 % |
   | standard (US) | 12 | −18 % | −45 % to 0 % |
   | expedite (US) | 5 | −27 % | −36 % to −17 % |

   The fit says the same thing ([`out/fit.md`](out/fit.md)). At standard, one more setup adds 16 % and a ±.001″
   or tighter callout adds 39 %; at economy they add 4 % and 14 %. Taking the anodize off MK-19b, MK-21a and MK-20c
   also moved their economy delivery from Jan 5 (in hand Jan 6) to Dec 31 (in hand Jan 4), inside FT-0's need
   date. FT-0 then pays $712.19 for the three instead of $2,365.44 at the as-drawn standard price.
4. **Price is predictable from the machining.** A log-price model on stock volume, removed volume, setups, FreeCAD
   CAM minutes, threads, the tightest callout and material ([`fit.py`](fit.py), 74 pieces and 285 prices from PR
   379) was fitted before the fresh quotes were run. Against those quotes it was off by a median of 4 % at economy
   (17 of 18 inside its leave-one-out band) and 12 % at standard
   ([`out/fresh_vs_predicted.md`](out/fresh_vs_predicted.md)). Expedite was 26 % off. That error traces to the data:
   Xometry's own record lists an expedite price even when the quote can't offer expedite, and that listed price
   runs ×0.60 of what expedite costs once it can be selected. With a flag for it, the expedite fit's leave-one-out
   error drops from 23 % to 15 % ([`out/fit_with_fresh.json`](out/fit_with_fresh.json)). `options.csv` raises
   those rows to match and leaves out super expedite (never selectable on any of 112 part records).

   Laser-cut parts have a model of their own ([`fit_flat.py`](fit_flat.py), [`out/fit_flat.md`](out/fit_flat.md)).
   It is fitted on the flat study's Dec 11 OSH Cut prices at Standard lead, with each part's geometry as OSH Cut
   read it. Price is a sum: a fixed charge, the sheet used (outline box × thickness, priced separately for aluminum
   and stainless), cut length (alone and × thickness), pierces, taps, countersinks and bends. For a part in a cart
   of its own, that is $10.54 + $3.01/in³ of aluminum or $5.90/in³ of stainless + $0.90 per inch of cut per inch
   of thickness + $0.82 a pierce + $1.82 a tap + $1.22 a countersink + $8.61 a bend. The leave-one-out error is
   11 % (median of 55 parts). The same form fitted to the parts' lines in the 45-file set cart gives 17 % (34
   parts). Checked against the one-part carts read today, which it never saw, it came out +2 % on MK-01c, −6 % on
   MK-15d, −11 % on MK-12b and +16 % on MK-08f. MK-09g's cart of two came out −35 %, through the set cart's
   quantity factor (two of a part cost ×0.79 each). A part priced alone runs ×1.28 its line in the set cart
   (median), so ordering the cube's pieces in the same cart as the flat set would cost less than the one-part
   quotes above.
5. **Two pieces drawn for a mill are cheaper as laser-cut sheet** ([`oshcut_more.py`](oshcut_more.py),
   [`out/oshcut/oshcut_more.json`](out/oshcut/oshcut_more.json)). MK-09g, the pair of trapezoid gussets over the
   input stack, is a flat profile whose three tapped holes are all in its edges. OSH Cut cuts it from 3/8″ 6061-T6
   (it stocks no 5/16″; the flat study made the same change for the third gusset, MK-09e) for $25.71 the pair at
   Standard, in hand Dec 17. The cheapest Xometry tier that met S1's date was standard at $264.42. BYU drills and
   taps the six edge holes (0.9 h with receiving). MK-15d, the AE sensor hold-down, is a 2 mm strip bent twice:
   $23.69 at OSH Cut's Standby, in hand Jan 4, against $168.17 at Xometry economy, in hand Jan 6. Through FT-1 the
   two take $383 off the total and bring the last piece in from Jan 6 to Jan 4.

   The cube's own pieces (FT-1V) never went through the flat study. Three of them are box pieces at the cube's
   sizes, so the flat study's builders make them as they made the box's ([`oshcut_cube.py`](oshcut_cube.py),
   [`out/oshcut/oshcut_cube.json`](out/oshcut/oshcut_cube.json)). OSH Cut quoted them at 09:16 UTC:

   | piece | drawn as | OSH Cut Standby, in hand Jan 4 | OSH Cut Standard, in hand Dec 17–18 | the pick it replaces |
   |---|---|---:|---:|---:|
   | MK-01c-F, the cube's deck | 3/8″ 6061-T6; OSH Cut taps the 4 M5 and countersinks the 4 standoff M3, BYU taps 11 M3 | $79.38 | $162.21 | $283.22, Xometry economy |
   | MK-08f-F, the cube's hopper arm | 1/4″ 6061-T6, one M3 countersink | $5.42 | $10.68 | $156.55, Xometry economy |
   | MK-12b, the cube's stage shield | 0.036″ 304, bent twice | $28.74 | $40.05 | $279.54, Xometry standard |

   That takes $606 off the FT-1V add-on, now $3,280, for 0.6 more BYU hours (the deck's 11 M3 and the arm's 2). The
   other 11 cube pieces stay machined. For three, the box siblings stayed machined in the flat study too (MK-06b,
   MK-10b, MK-10d). Three are bores in Ideal Vacuum's bought plates (MK-13, MK-14, MK-21c). The other five are the
   cube's window stack and cover-slide holder (MK-02f to MK-02j). Its window ring keeps milled vacuum O-ring grooves
   and a seat flat to 0.01. The flat study's laser-cut stacks for the box's flange and holder were not redrawn at the
   cube's sizes here, and MK-02j's height is still open in fab (issue 363).
6. **With the drawing attached, JLCCNC prices the fits for a quarter to a tenth of Xometry's standard tier**
   ([`jlccnc_drawings.py`](jlccnc_drawings.py), [`out/jlccnc/jlccnc_dec12.json`](out/jlccnc/jlccnc_dec12.json)).
   The Dec 11 JLCCNC prices were made from the model alone, so they only count as floors. JLCCNC's guidelines take
   tolerances, threads and roughness from the 2D drawing. The "tightest tolerance" picked on its page applies to the
   drawing's annotated features, and the page wins a conflict. Four simplified pieces have every callout inside one
   of its picks (±0.10, ±0.05 or ±0.02 mm), so with their drawings attached their quotes count the way Xometry's do.
   They were read at 09:55–10:07 UTC with no account, through the lab Pi rig:

   | piece | JLCCNC settings, drawing attached | Standard (5-day build), in hand Dec 28 | Expedited (3 days), Dec 22 | Economic (10 days), Jan 5 | the pick it replaces |
   |---|---|---:|---:|---:|---:|
   | MK-22b-S (S1) | ±0.05, as machined | **$72.37** | $98.06 | $64.67 | $371.99, Xometry standard |
   | MK-10c-S (S2) | ±0.05, as machined | **$93.44** | $124.72 | $84.05 | $387.44, Xometry standard |
   | MK-10a-S (S2) | ±0.10, 8 M3 threads, as machined | **$87.60** | $111.52 | $80.43 | $850.03, Xometry standard |
   | MK-15c-S (FT-1) | ±0.02, as machined | $74.91 | not offered at ±0.02 | **$65.42** | $226.54, Xometry economy |

   UPS Express Saver, duties paid, is $40.29 for the four (1.7 kg), added once. Through FT-1 they take $1,477 off,
   and the last piece in moves from Jan 4 to Jan 5 (MK-15c-S at Economic, a day before FT-1's date). The page calls
   each price a reference until a person reviews it, and the parts cross the Pacific over Christmas (Limits).
   On the same STEP, going from JLCCNC's defaults (bead blast and anodize, ISO 2768-m, no drawing) to the drawing's
   settings moved the price ×1.17 (MK-22b-S), ×1.14 (MK-10c-S), ×1.01 (MK-10a-S) and ×1.97 (MK-15c-S at ±0.02).
   The other machined pieces stay at Xometry. MK-03, MK-04, MK-24, MK-25 and MK-29c carry H7 or 0/−0.021 to
   0/−0.03 fits, tighter than ±0.02. MK-19b, MK-21a and MK-20c have single-pointed SM1 or C-mount threads, which
   JLCCNC asks to settle with its support.
7. **Nothing collides.** With the simplified pieces swapped in, `ft_checks.py`'s state runs find 0 clashes and 0
   beam hits in FT-0, FT-1 and FT-1 on the Ø40 bed ([`out/checks/checks_swap.md`](out/checks/checks_swap.md)).
   The only simplified piece whose finished shape changes is the substrate disc, Ø39.60 instead of Ø39.80. The
   others leave BYU as drawn once BYU has drilled the holes the vendor skipped. The 3/8″ gussets also give 0
   clashes and 0 beam hits in S1, S2, FT-0 and FT-1, but centered on the drawn plane they come within 0.49 mm of
   the flange-to-beam angle bracket and 0.86 mm of the head's plug keep-out (1.25 and 1.62 as drawn). Drilling
   the edge holes 4.0 mm from the face toward that part, instead of on the plate's mid-plane, puts all the extra
   1.5 mm on the open side and keeps every drawn gap. Both gussets are then the same part, one mounted flipped.
   MK-15d as quoted (bent sheet on the model's mold lines, below) gives 0 clashes and 0 beam hits in FT-1 and
   FT-1V. So do the cube's flat pieces in FT-1V (573 parts). That lane also swaps in the bent 1/4″ 304 carriage
   bracket, MK-08e: it is FT-1's pick, and the cube shares it. Swept over the X-LSM100B's full travel (13
   positions), the bracket and arm touch nothing. Their nearest part is the bent shield, 1.65 mm away, against
   1.35 mm with the machined bracket and shield. That gap is with the bracket bent at R6.35 as drawn; the flat
   study puts it at about 1.3 mm with OSH Cut's own R11.2 bend.

## Fresh quotes

Six Xometry instant quotes, read 2026-12-12 between 07:11 and 07:59 UTC through the lab Pi rig (headed Chrome on
the runner, its traffic through a lab Pi), signed in as [PR 379](../../analysis/outsourcing/xometry/README.md) did.
Quotes only: no cart, no checkout. Each part's drawing was attached and Xometry's read of it checked; tolerance,
roughness and thread callouts were entered by hand. The export-control question was left at its default, "No"
(EAR99). Each quote's own record, with every tier, is in [`out/xometry/results/`](out/xometry/results/), and
[`out/xometry/manifest.json`](out/xometry/manifest.json) has the settings and notes entered.

| quote | pieces | qty |
|---|---|---|
| Q10-2537-7373 | MK-22b-S, MK-22b as drawn (the control), MK-10c-S | 1 |
| Q69-4792-0165 | MK-03-S, MK-04-S, MK-05-S | 1; MK-05-S also 20 |
| Q96-2492-4648 | MK-06a-S, MK-06a-S2 (the wear rods) | 1 and 2 |
| Q86-2114-6235 | MK-10a-S, MK-15c-S | 1 |
| Q23-3973-3309 | MK-24-S, MK-25-S, MK-29c-S | 1 |
| Q48-3809-9448 | MK-19b-S, MK-21a-S (2 each), MK-20c-S (3) | 1, and 2 or 3 |

The as-drawn MK-22b, re-quoted with PR 379's file and settings, came back at the same economy and standard price
as on Dec 11 ($219.05 and $466.88). Expedite was $753.46 against $821.65, so day-to-day drift is nil except at
expedite. No bot check or code prompt appeared. The browser signed out after each session.

The catalog parts (`catalog.py`): Ruland's CL-8-A collar for MK-17 ($6.26, read through the rig because Ruland
returns 403 to the runner), plus the dowel pins, 100 mesh wire cloth and Macor rod that earlier runs read
([`out/catalog_options.csv`](out/catalog_options.csv)). MK-27e's 12 mesh spacer cloth, the last piece without a
price, was read through the rig at 08:38 UTC. Alcobra Metals sells a 12 × 12 in. piece for $6.90 plus a $35.00
cutting fee ([screenshot](out/catalog/alcobra_12mesh_023_12x12.jpg)); TWP's smallest buy is its 7 ft minimum,
$100.10 ([screenshot](out/catalog/twp_012X012S0230_36in.jpg)). Nothing was added to a cart. McMaster answered
"Access has been restricted" ([screenshot](out/catalog/mcmaster_85385T56_restricted.jpg)) and Online Metals a
Cloudflare check ([screenshot](out/catalog/onlinemetals_cloudflare_check.jpg)), so both stopped there.

OSH Cut (`oshcut_more.py`) was read 2026-12-12 at 08:19 UTC (MK-15d again at 08:47, from a STEP redrawn on the
model's mold lines, and the cube's three pieces from `oshcut_cube.py` at 09:16) through its public REST API, which
needs no account,
with the lean run's client ([`lean/oshcut_lean_cart.py`](../../fast-track/lean/oshcut_lean_cart.py): its
`X-Requested-By` header and 2.2 s between requests). Each part got a draft cart of its own: MK-09g's outline as a
DXF ([`out/flat/MK-09g-F.dxf`](out/flat/MK-09g-F.dxf)) and MK-15d bent, as a STEP
([`out/flat/MK-15d.step`](out/flat/MK-15d.step)); the cube's deck and arm as DXFs
([`MK-01c-F.dxf`](out/flat/MK-01c-F.dxf), [`MK-08f-F.dxf`](out/flat/MK-08f-F.dxf)) with their taps and
countersinks set through `arcify/process` the way the lean cart sets them, and its shield bent, as a STEP
([`MK-12b.step`](out/flat/MK-12b.step)). Then came `order/quote` for every lead option and `dfm_check` on each
file. All five were found manufacturable. MK-15d carries one warning, "reduced flange support" (under Limits).
MK-12b carries that one and "bend radii adjusted", the same two the box's MK-12 drew in the flat study's cart. The
deck's one warning is "small holes": its 2.5 mm tap drills in 3/8″ plate, as on the box's deck. Nothing was
ordered. The record leaves out the cart links and part ids, because either opens the cart for anyone. A row's
price is the one-part cart less OSH Cut's order charge (the `MP-order-oshcut-*` rows, added once per order),
except at Standby, which has no order row and keeps the charge in. The prices hold until Dec 14, 17:30 UTC.

JLCCNC (`jlccnc_drawings.py`) was read 2026-12-12 between 09:55 and 10:07 UTC in headed Chrome on the runner, with
its traffic through a lab Pi (exit network BYU's), and no account. Each simplified STEP
([`out/step/`](out/step/)) went in through the page's upload, and its drawing ([`out/drawings/`](out/drawings/)) in
the specification dialog, at the tolerance or, for MK-10a-S, at the threads. Material 6061, no surface finish,
appearance Standard. "Product Desc", which the dialog requires, is a customs category (flange, enclosure or base).
The dialog's Save keeps the settings on the quote page. Nothing went to a cart, and no order button was pressed.
Screenshots of each part's settings, its build-time prices alone and its price breakdown are in
[`out/jlccnc/`](out/jlccnc/). Machining is most of each price ($47.83 to $63.28), then material ($5.97 to $22.78) and
an engineering fee ($5.66 to $16.99). The dialog lists quantity breaks too: MK-22b-S is $61.63 each for two and
$47.56 each for ten. No bot check appeared. The rig was stopped afterwards and its browser profile deleted.

## BYU's work

Every option row carries `byu_hours`: receiving and checking a part (0.25 h, 0.5 h for a sealing part), the steps
a simplified piece moves to BYU (each listed with its minutes in [`out/simplified.md`](out/simplified.md): drilling
and tapping a radial set screw, side heater holes, the clamp-screw hole across a slit), the flat study's
assembly hours for a laser-cut stack ([`flat/out/hours_flat.csv`](../../fast-track/flat/out/hours_flat.csv), less
its CAM), and about an hour of finishing a printed metal part. Through FT-1 the picks add up to 27.9 hours.
Most of it is drill press, taps, a cut-off disc and file for MK-06a-S2's notches, the six M5 holes in the laser-cut
gussets' edges, and potting. Two pieces go further. MK-10a's two seams need a 0.8 mm slitting saw with the tube in
a fixture, as drawn too: PR 379's quote of it was for the unslit tube. MK-03s and MK-24s, the Macor standoffs, need
a diamond saw and a drill, as the fab plan already had them.

## Method

| step | script | output |
|---|---|---|
| per-piece inventory: blank and finished volume, removed volume, setups, features, holes, taps, FreeCAD CAM minutes, callouts, need date | [`inventory.py`](inventory.py) | [`out/inventory.csv`](out/inventory.csv) |
| price and production-day fits, leave-one-out errors | [`fit.py`](fit.py) | [`out/fit.md`](out/fit.md), `out/fit.json`, `out/fit_data.csv` |
| simplified pieces: STEP, drawing, record | [`simplify.py`](simplify.py) | `out/step/`, `out/drawings/`, `out/simplified.json` |
| FreeCAD CAM for them (fab/cam.py, headless) | [`cam_variants.py`](cam_variants.py) | `out/cam_variants.json`, `out/gcode/` |
| predicted prices, before quoting | [`variants.py`](variants.py) | `out/variants.csv`, `out/predicted_options.csv` |
| quote batches | [`xometry_batches.py`](xometry_batches.py) | `out/xometry/manifest.json` |
| fresh quotes into rows; prediction check; refit | [`fresh.py`](fresh.py) | `out/fresh_options.csv`, `out/fresh_vs_predicted.md`, `out/simplified.md` |
| catalog parts | [`catalog.py`](catalog.py) | `out/catalog_options.csv` |
| OSH Cut for MK-09g (3/8″ plate) and MK-15d (bent sheet), public API: quote and DFM check; `rows` rewrites the rows from the saved record | [`oshcut_more.py`](oshcut_more.py) | `out/oshcut_options.csv`, [`out/oshcut/oshcut_more.json`](out/oshcut/oshcut_more.json), `out/flat/` |
| OSH Cut for the cube's MK-01c, MK-08f and MK-12b, drawn with the flat study's own builders (`flat_a.f_mk01`, `flat_b.arm_flat`, `flat_a.mk12_bent`) at the cube's sizes: quote with taps and countersinks, DFM check | [`oshcut_cube.py`](oshcut_cube.py) | `out/oshcut_cube_options.csv`, [`out/oshcut/oshcut_cube.json`](out/oshcut/oshcut_cube.json), `out/flat/` |
| OSH Cut price model for laser-cut parts, leave-one-out errors, checked on the Dec 12 one-part carts (`geometry` re-reads OSH Cut's own read of those five uploads, draft carts only) | [`fit_flat.py`](fit_flat.py) | [`out/fit_flat.md`](out/fit_flat.md), `out/fit_flat.json` |
| JLCCNC for MK-10a-S, MK-10c-S, MK-22b-S and MK-15c-S with their drawings attached: rows from the recorded reads | [`jlccnc_drawings.py`](jlccnc_drawings.py) | `out/jlccnc_options.csv`, [`out/jlccnc/`](out/jlccnc/) |
| every route | [`options.py`](options.py) | [`options.csv`](options.csv) |
| best route per piece, the schedule sweep, the bundle rows (run after `options.py`) | [`best.py`](best.py) | [`out/best.md`](out/best.md), `out/best.csv`, `out/best_tradeoff.csv`, `out/best_bundles.csv`, the `MP-bundle-*` rows of `options.csv` |
| interference and beam with the swap; the 3/8″ gussets (lanes `g-*`, `g-near`); MK-15d as quoted (`h-*`); the cube's flat pieces with the bent MK-08e, and a sweep of the bracket over the stage's travel (`c-ft1v`) | [`checks_swap.py`](checks_swap.py) | [`out/checks/`](out/checks/) |

Run them in that order. The quotes themselves were run with
`desktop-lpbf/analysis/outsourcing/xometry/xometry_quote.py batch <manifest> <batch>` and `leads`.

- **Lead days** are calendar days from the Dec 14 order to the first BYU working day the part is in hand. BYU is
  closed Dec 24, 25 and 31 and Jan 1; vendors close Dec 24, 25 and Jan 1. For the fresh quotes, where Xometry showed
  an "arrives by" date for the same price, that date is used (read on a Saturday, so it holds for a Monday order
  before the cut-off). Otherwise it's PR 379's rule: production days from Xometry's own record plus 1 to 4
  shipping days by tier. OSH Cut ships from Vineyard, Utah: its ship date plus one business day. JLCCNC: its build
  days plus UPS Express Saver's 2–4 business days (3 expected). Catalog leads are estimates (ground from the
  vendor's state). The high end adds two business days.
- **Costs** are the vendor's price at the quantity FT-1 needs, with shipping where the vendor shows it. Xometry's
  include shipping; OSH Cut's order charge and JLCCNC's UPS are rows of their own (`part_numbers = order`). Low is
  the price; high is ×1.09 for Xometry (PR 379 saw that spread between quotes), ×1.05 for the laser-cut parts,
  ×1.1 to ×1.5 for a catalog part whose shipping wasn't shown, ×1.25 for JLCCNC's prices with the drawing attached
  (an estimate for its review), and ×1.5 for a quote made without the drawing's tolerances. Predictions and the raised expedite rows carry the fit's leave-one-out band.
- **Need dates** come from [`lean/README.md`](../../fast-track/lean/README.md)'s early-end plan: S1 and S2 Dec 30,
  FT-0 Jan 4, FT-1 Jan 6 (FT-1T3 and FT-1V given FT-1's).
- **Safety** (`safety_pass`): a piece in the beam enclosure, on the argon boundary or touching aluminum powder must
  stay metal, as drawn or simplified with its function unchanged. A polymer print of it fails, for the reasons in
  [`printed/README.md`](../../fast-track/printed/README.md). The simplified pieces keep every sealing surface's
  finish (16 µin on the rod seals and the O-ring faces) and the FESH1000 that blocks 1070 nm in the camera port.
- **Status**: `quote` for a vendor's price read from its page. `estimate` for a tier the quote could not select, a
  prediction from the fit, or a lab route.

## Limits

- **Xometry quotes are instant quotes.** A person may still review an order, and an instant price can change. The
  as-drawn control held steady day to day at economy and standard. On one line Xometry's own drawing check
  disagreed: MK-21a-S's thread count (1, its SM1 thread, entered by hand) was marked as not matching the drawing
  ([`out/xometry/results/391-f-ports.json`](out/xometry/results/391-f-ports.json)). That line is the most likely
  to be re-priced at order.
- **Economy at zero slack.** Through FT-1 at the planned dates, several picks arrive on the need date itself. With
  two business days of slack the total is $4,823.42 (the table above).
- **JLCCNC's four prices are references until a person reviews them,** which its page says takes 2–4 hours. If
  its engineers ask a question, the build waits for the answer. The parts are made in China and come by UPS
  Express Saver, duties paid, across Christmas. At Standard they are in hand Dec 28, two days before S1 and S2's
  date, but two business days late is Jan 4. Expedited for the three S1 and S2 pieces ($334.30, in hand Dec 22, or
  Dec 29 two days late) costs $81 more. MK-15c-S at Economic lands Jan 5 against Jan 6 (Jan 8 two days late), and
  its Standard build costs $9.49 more. Utah tax isn't included, as for the other vendors.
- **The flat parts' prices are from Dec 11** (the flat study's OSH Cut set cart and SendCutSend's configurator) and
  were not re-read here. OSH Cut's line prices leave out its order charge, which is added once. MK-09g, MK-15d and
  the cube's three pieces, which the flat study didn't have, were read on Dec 12, each in a one-part cart. A part in
  a one-part cart can price above the same part in a set cart: the box's shield was $22.68 in the Dec 11 set cart,
  and the cube's shorter one is $40.05 alone.
- **The cube's flat deck is 9.525 thick, not 10.0** (rolled 3/8″ plate, ±0.43, not faced), as the box's flat deck
  is. Everything on it sits 0.475 mm lower, so the powder plane is 0.475 mm under the scan head's focal plane until
  commissioning sets the focus (or a 0.020″ shim sheet goes under the deck). Its flatness is checked on arrival
  against the 0.1 mm the stage and well block want.
- **Order MK-15d from this study's STEP, not from fab's flat pattern.** fab's pattern
  ([`fab/out/dxf/MK-15d.dxf`](../../fast-track/fab/out/dxf/MK-15d.dxf), 76.61 long) takes t off each leg at a
  bend where r + t is needed. Bent at r = t it comes out 2 mm longer at each bend end (tab 12.28, leg out 38.26,
  leg down 33.13, against the model's 10.25, 34.2 and 31.1), and the bridge's top would stand 1.5 mm above the
  block's top instead of 0.5 mm under it. That would eat half of the 3 mm the block leaves to the rod gland plate at
  the top of the stroke. The quoted STEP ([`out/flat/MK-15d.step`](out/flat/MK-15d.step)) keeps the model's
  outside faces at OSH Cut's own inside radius, 1.12 mm (flat 69.27). It lies inside the model's envelope except
  24 mm³ on the inside of the bridge (2.03 mm sheet for the model's 2.0, and the bends' inside fillets), and it
  clears the sensor by 0.5 mm, as drawn. A first read, from fab's pattern, was 2 to 4¢ dearer and is kept in the
  record as superseded. The same formula is in fab's MK-12 and MK-17b patterns. The flat study's bent STEPs for those two,
  which are the ones quoted, are drawn from the mold lines and are right. OSH Cut's one warning on MK-15d is
  reduced flange support at one bend, most likely the tab's (7.1 mm straight, with the M3 hole in it); the part is
  still marked manufacturable.
- **The 3/8″ gussets are 20 % thicker than drawn.** That adds in-plane stiffness and takes none away. The two
  weigh 9 g more together (29.0 g each against 24.4 g drawn) on a plate that carries the 7.1 kg head and lens, so the
  gantry's modes can't drop by any amount that matters. MK-09's FEA was still not re-run with them: gmsh and
  CalculiX aren't on this runner.
- **Not quoted:** Protolabs and Fictiv need an account before they show a price (`quotes/README.md`). JLCCNC's
  Dec 11 prices for the other machined pieces had no drawing or tolerances, so they count only as floors. Wire
  EDM wasn't quoted separately: MK-24's EDM bore and slot are inside Xometry's CNC price. Nor was extrusion cut to
  length: no piece is a plain extrusion, and the nearest, MK-10a's tube, would put lathe facing at BYU. Two catalog
  replacements weren't priced: an 80/20 bracket for MK-09c (the flat SendCutSend part is $27.28 for all four, so
  there is little to gain) and a stock fitting for MK-07, which is a rod gland carrying two AS568-112 rod seals and
  a face seal rather than a plain bulkhead.
- **Two variants carry a judgment that FT-0 should confirm.** MK-19b-S and MK-21a-S seal their O-ring faces at 0.05
  flatness instead of 0.02. The O₂ monitor and a leak-down test at FT-0 would show a leak. MK-05-S's Ø39.60 substrate leaves
  0.2 mm a side in the Ø40.00 bore instead of 0.1 mm. The heater plate guides it and the rope seals below it, but
  more powder will sit in the gap.
- **`ft_checks.py` was re-run for its states only** (interference, beam, gas lines, fiber), not its tail (the
  recoater sweeps, door, camera, gas tables). None of those touches the substrate's rim or the gussets over the
  input stack, and the other simplified pieces finish as drawn. The one piece that moves with the recoater, the
  cube's bent bracket and flat arm, got a sweep of its own (`c-ft1v`, above).
- **Xometry proposed tube cutting** for MK-10a-S and the MK-06a rods when they were uploaded. Neither can take it:
  MK-10a needs a Ø92 counterbore for the flange's spigot and ends square within 0.1, and MK-06a needs faced,
  polished ends for its rod seal. Both stay on a lathe (the quotes were set to CNC).
- **Model-only floors are not like for like.** A quote made without tolerances, threads or finish is a floor for
  the drawing's part, not a price for it. JLCCNC's Dec 12 prices with the drawings attached ran ×1.13 (MK-10c),
  ×1.53 (MK-22b) and ×1.64 (MK-15c) over its Dec 11 model-only floors. The Dec 12 STEPs are the simplified ones,
  and they carry no finish where Dec 11's had bead blast and anodize. That is close to the ×1.5 that `options.py`
  puts on a floor's high end.
