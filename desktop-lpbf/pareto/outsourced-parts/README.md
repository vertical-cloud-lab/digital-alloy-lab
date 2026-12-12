# Pareto study: every made part outsourced (issue 391, 2026-12-12)

BYU only assembles: every custom piece of the fast-track machine (MK-01 to MK-30, 79 pieces in
[`fab/out/pieces.json`](../../fast-track/fab/out/pieces.json)) is bought from an outside shop or a catalog, and
BYU does at most drill-press and hand work. This folder finds the cheapest route for each piece that arrives in
time, prices what simplifying a piece saves, and fits price and lead time to the piece's machining so an unquoted
variant can be predicted. Results are in [`options.csv`](options.csv) (`area = made_parts`, 724 rows, the shared
Pareto format, plus 7 bundle rows).

## Answer

All prices below are vendor quotes read Dec 9–12, 2026, for a Monday Dec 14 order. Utah sales tax is not included.

| scope | pieces | outside price | BYU hours | last piece in hand | source |
|---|---:|---:|---:|---|---|
| S1 | 11 | $633.09 | 5.3 | Dec 28 (day 14) | [`out/best.md`](out/best.md) |
| S1 + S2 | 18 | $1,033.30 | 10.3 | Dec 28 (day 14) | same |
| through FT-0 | 33 | $2,539.60 | 23.2 | Jan 4 (day 21) | same |
| **through FT-1, the first print** | **43** | **$2,839.28** | **27.9** | **Jan 5 (day 22)** | same |
| FT-1T3 add-on (T3 bed) | 22 | $2,147.77 | 15.1 | Jan 6 (day 23) | same |
| FT-1V add-on | 14 | $2,382.92 | 5.1 | Jan 6 (day 23) | same |
| all 79 pieces | 79 | $7,314.89 | 48.1 | Jan 6 (day 23) | same |

1. **Through FT-1, every made piece bought outside comes to $2,839 with 28 BYU hours**, each piece in hand by its
   need date ([`lean/README.md`](../../fast-track/lean/README.md)'s early-end dates). Each pick is the cheapest
   quote that had the drawing's tolerances in front of the vendor and that passes the safety screen: Xometry as
   drawn or simplified, JLCCNC with the drawing attached for 13 pieces (finding 6), OSH Cut and SendCutSend for the
   flat redesign and for the five pieces this study moved to sheet (finding 5), and catalog parts. Quotes made
   from the model alone (JLCCNC's Dec 11 prices, SendCutSend CNC) and the prints bring it to a floor of $2,050
   ([`out/best.md`](out/best.md), "Floors"). All 79 pieces come to $7,315, down from $10,165 before JLCCNC's
   drawing-attached quotes.
2. **The planned dates now cost little; earlier dates or slack still cost a lot**
   ([`out/best_tradeoff.csv`](out/best_tradeoff.csv)):

   | every need date moved by | through FT-1, at the vendor's date | with 2 business days of slack |
   |---|---:|---:|
   | −3 days | $4,528.89 | $7,656.00 |
   | as planned | **$2,839.28** | $4,528.89 |
   | +3 days | $2,830.56 | $2,920.17 |
   | +5 days | $2,830.56 | $2,830.56 |
   | +7 days | $2,806.30 | $2,830.56 |
   | +10 days or more | $2,806.30 | $2,806.30 |

   S1 and S2's three costliest machined pieces now go to JLCCNC's Standard build (made in China, in hand Dec 28),
   and most of FT-0's to Xometry's economy tier (made abroad, in Dec 31, in hand Jan 4 because BYU is closed Dec 31
   and Jan 1). So the planned dates cost only $33 more than the cheapest set, a week later. Three days earlier, S1
   and S2 need day 13 and FT-0 day 18. JLCCNC's Expedited build still covers S1 and S2, but FT-0's pieces miss
   economy and pay Xometry's standard tier: $1,690 more. Two business days of slack at the planned dates costs $1,690
   more for the same reason. Economy's late end (Jan 5) misses FT-0's Jan 4, and JLCCNC Standard's (Jan 4) misses S1
   and S2's Dec 30, so those three go to Expedited. Whether a few days of margin are worth that is the optimizer's
   call. Every row covers all 43 pieces, with each vendor's order charge counted once. Before OSH Cut priced MK-09g
   and MK-15d, no quote delivered those two at −3 days, so the version of this table in `fdb29b6c` left them out of
   that row.

   For the optimizer, `options.csv` carries each schedule as one row, `MP-bundle-*`: the whole set of picks with its
   summed price, the last piece's lead and the BYU hours. The picks themselves are in
   [`out/best_bundles.csv`](out/best_bundles.csv). The optimizer's own piece sets (`T3_PIECES`, `D25_PIECES` and
   `CUBE_PIECES` in `pareto/front/space.py` on its branch, read at 11:23 UTC) come to the following, summed from
   [`out/best.csv`](out/best.csv) at each piece's need date with the order charges they use. Its `t3_route`
   `mix_cheap` level still carries this study's first estimate, $1,631–1,773 from `c80cb04a`:

   | set | pieces | outside price | BYU hours | last piece in hand |
   |---|---:|---:|---:|---|
   | `T3_PIECES` | 14 | $1,391.57 | 8.4 | Jan 6 (day 23) |
   | `D25_PIECES` | 5 | $623.87 | 3.6 | Jan 5 (day 22) |
   | `CUBE_PIECES` | 13 | $1,784.95 | 4.6 | Jan 6 (day 23) |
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
   $23.69 at OSH Cut's Standby, in hand Jan 4, against $168.17 at Xometry economy, in hand Jan 6. SendCutSend's
   configurator, read later with the same files ([`sendcutsend_more.py`](sendcutsend_more.py),
   [`out/sendcutsend/`](out/sendcutsend/)), came in lower for both. SendCutSend stocks 5/16″ 6061-T6, the
   gussets' drawn thickness, and cuts the pair from it for $7.82, in hand Dec 16 ($9.86 in 3/8″). MK-15d is
   $15.98, in hand Dec 17. So those are the picks: the gussets as drawn, with their edge holes on the mid-plane,
   and through FT-1 the two take $409 off the Xometry prices.

   The cube's own pieces (FT-1V) never went through the flat study. Three of them are box pieces at the cube's
   sizes, so the flat study's builders make them as they made the box's ([`oshcut_cube.py`](oshcut_cube.py),
   [`out/oshcut/oshcut_cube.json`](out/oshcut/oshcut_cube.json)). OSH Cut quoted them at 09:16 UTC:

   | piece | drawn as | OSH Cut Standby, in hand Jan 4 | OSH Cut Standard, in hand Dec 17–18 | the pick it replaces |
   |---|---|---:|---:|---:|
   | MK-01c-F, the cube's deck | 3/8″ 6061-T6; OSH Cut taps the 4 M5 and countersinks the 4 standoff M3, BYU taps 11 M3 | $79.38 | $162.21 | $283.22, Xometry economy |
   | MK-08f-F, the cube's hopper arm | 1/4″ 6061-T6, one M3 countersink | $5.42 | $10.68 | $156.55, Xometry economy |
   | MK-12b, the cube's stage shield | 0.036″ 304, bent twice | $28.74 | $40.05 | $279.54, Xometry standard |

   That took $606 off the FT-1V add-on for 0.6 more BYU hours (the deck's 11 M3 and the arm's 2). SendCutSend then came
   in a little lower for the arm ($3.45, in hand Dec 16) and the shield ($25.38, in hand Dec 17), and higher for the
   deck ($194.14 with the same taps and countersinks). It offers no tapping or countersinking on a part under 1 × 4 in.,
   so BYU countersinks the arm's one hole, and it has no 0.036″ 304, so the shield is quoted in 0.030″. The other 11
   cube pieces stay machined. For three, the box siblings stayed machined in the flat study too (MK-06b, MK-10b,
   MK-10d). Three are bores in Ideal Vacuum's bought plates (MK-13, MK-14, MK-21c). The other five are the cube's window
   stack and cover-slide holder (MK-02f to MK-02j). Its window ring keeps milled vacuum O-ring grooves and a seat flat
   to 0.01. The flat study's laser-cut stacks for the box's flange and holder were not redrawn at the cube's sizes here,
   and MK-02j's height is still open in fab (issue 363). Six of the machined ones (MK-10b, MK-10d, MK-02f, MK-02h,
   MK-02i, MK-02j) now go to JLCCNC with their drawings (finding 6), which brings the FT-1V add-on to $2,383.
6. **With the drawing attached, JLCCNC prices the fits at a tenth to a third of Xometry's price**
   ([`jlccnc_drawings.py`](jlccnc_drawings.py), [`out/jlccnc/jlccnc_dec12.json`](out/jlccnc/jlccnc_dec12.json)).
   The Dec 11 JLCCNC prices were made from the model alone, so they only count as floors. JLCCNC's guidelines take
   tolerances, threads and roughness from the 2D drawing. The "tightest tolerance" picked on its page applies to the
   drawing's annotated features, and the page wins a conflict. Thirteen pieces have every callout inside one of its
   picks (±0.10, ±0.05 or ±0.02 mm), so with their drawings attached their quotes count the way Xometry's do. They
   were read at 09:55–10:41 UTC with no account, through the lab Pi rig. Four are simplified pieces; nine are as
   drawn, with the STEP and drawing PR 379 sent to Xometry:

   | piece | for | JLCCNC settings, drawing attached | JLCCNC pick | in hand | the pick it replaces |
   |---|---|---|---:|---|---:|
   | MK-22b-S | S1 | ±0.05 | $72.37, Standard | Dec 28 | $371.99, Xometry standard |
   | MK-10c-S | S2 | ±0.05 | $93.44, Standard | Dec 28 | $387.44, Xometry standard |
   | MK-10a-S | S2 | ±0.10, 8 M3 threads | $87.60, Standard | Dec 28 | $850.03, Xometry standard |
   | MK-07 | FT-0 | ±0.02, 2 M3 threads | $32.47, Standard | Dec 28 | $192.75, Xometry economy |
   | MK-15c-S | FT-1 | ±0.02 | $65.42, Economic | Jan 5 | $226.54, Xometry economy |
   | MK-10d | FT-1V | ±0.05, 4 threads | $87.30, Economic | Jan 5 | $277.64, Xometry economy |
   | MK-10b | FT-1V | ±0.10, 8 M3 threads | $31.32, Economic | Jan 5 | $216.34, Xometry economy |
   | MK-02f | FT-1V | ±0.10, 3 M4 threads | $69.35, Economic | Jan 5 | $225.75, Xometry economy |
   | MK-02h | FT-1V | ±0.02 | $55.71, Economic | Jan 5 | $182.09, Xometry economy |
   | MK-02i | FT-1V | ±0.05 | $20.76, Economic | Jan 5 | $164.28, Xometry economy |
   | MK-02j | FT-1V | ±0.05 | $38.12, Economic | Jan 5 | $168.32, Xometry economy |
   | MK-27a | FT-1T3 | ±0.02, 2 M2 threads | $73.02, Economic | Jan 5 | $198.98, Xometry economy |
   | MK-27c | FT-1T3 | ±0.02 | $77.99, Economic | Jan 5 | $214.77, Xometry economy |

   JLCCNC's Standard build takes 5 days and its Economic 10, then UPS Express Saver, duties paid, 2–4 business days.
   Expedited takes 3 days and costs 27–86 % more than Standard; it isn't offered at ±0.02. Each pick is the cheapest
   tier in by the piece's date. UPS goes by the order's weight: $24.82 for one or two parts, $40.29 for the five
   through FT-1 or the cube's six, and $52.87 for all 13 (3.52 kg). The 13 picks come to $804.87 against $3,676.92 at
   Xometry. Through FT-1 the five take $1,637 off, and all 79 come down by $2,819. The page calls each price a
   reference until a person reviews it, and the parts cross the Pacific over Christmas (Limits). MK-07's Ra 0.4 µm
   face seal is on its drawing only, and $32.47 most likely leaves it out.

   The tightest tolerance sets the price. On the same STEP, going from JLCCNC's defaults (bead blast and anodize,
   ISO 2768-m, no drawing) to the drawing's settings changed the price by ×1.01–1.04 at ±0.10 (MK-10a-S, MK-10b,
   MK-02f), ×1.14–1.17 at ±0.05 (MK-22b-S, MK-10c-S, MK-10d, MK-02i, MK-02j) and ×1.92–2.06 at ±0.02 (MK-15c-S ×1.97,
   MK-02h, MK-27a, MK-27c). The other machined pieces stay at Xometry:
   - H7 or 0/−0.021 to 0/−0.03 fits, tighter than ±0.02 (MK-03, MK-04, MK-24, MK-25, MK-29a, MK-29c);
   - vacuum faces flat to 0.01–0.02 at Ra 0.4 µm (MK-02g, MK-13, MK-14);
   - bores in Ideal Vacuum's bought plates (MK-13, MK-14, MK-21c);
   - the bought, polished MK-06 rods;
   - PEEK, which JLCCNC doesn't stock (MK-27b, MK-27d);
   - single-pointed SM1 or C-mount threads, which JLCCNC asks to settle with its support (MK-19b, MK-21a, MK-20c).
7. **Nothing collides.** With the simplified pieces swapped in, `ft_checks.py`'s state runs find 0 clashes and 0 beam
   hits in FT-0, FT-1 and FT-1 on the Ø40 bed ([`out/checks/checks_swap.md`](out/checks/checks_swap.md)). The only
   simplified piece whose finished shape changes is the substrate disc, Ø39.60 instead of Ø39.80. The others leave BYU
   as drawn once BYU has drilled the holes the vendor skipped. The 3/8″ gussets also give 0 clashes and 0 beam hits in
   S1, S2, FT-0 and FT-1, but centered on the drawn plane they come within 0.49 mm of the flange-to-beam angle bracket
   and 0.86 mm of the head's plug keep-out (1.25 and 1.62 as drawn). Drilling the edge holes 4.0 mm from the face toward
   that part, instead of on the plate's mid-plane, puts all the extra 1.5 mm on the open side and keeps every drawn gap.
   Both gussets are then the same part, one mounted flipped. That matters only for OSH Cut's 3/8″ plate: the pick is now
   SendCutSend's 5/16″, the drawn thickness. MK-15d as quoted (bent sheet on the model's mold lines, below) gives 0
   clashes and 0 beam hits in FT-1 and FT-1V. So do the cube's flat pieces in FT-1V (573 parts). That lane also swaps in
   the bent 1/4″ 304 carriage bracket, MK-08e: it is FT-1's pick, and the cube shares it. Swept over the X-LSM100B's
   full travel (13 positions), the bracket and arm touch nothing. Their nearest part is the bent shield, 1.65 mm away,
   against 1.35 mm with the machined bracket and shield. That gap is with the bracket bent at R6.35 as drawn; the flat
   study puts it at about 1.3 mm with OSH Cut's own R11.2 bend. ft_checks' sight lines (from its tail) don't move
   either: the share of the plate the layer camera sees and each light reaches is the same to 0.1 % as drawn and
   swapped, at both hopper parks, in FT-0, FT-1 and FT-1V. That was checked with the gussets grown 1.525 mm on both
   faces, which covers the edge holes drilled toward either face (`s-g`, `s-c` in
   [`out/checks/checks_swap.md`](out/checks/checks_swap.md)). With every swap in FT-1V, the moving parts still touch
   nothing (`r-key`, from ft_checks' recoater and piston sweeps). The vibration motor cable's rolling loop clears the
   bent MK-12b by 0.19 mm at both travel ends, the same as the machined shield as drawn. That is with the 0.036″ sheet
   drawn; SendCutSend's 0.030″ moves a face by at most 0.15 mm, so the gap stays open, and the loop is a flexible cable.
   MK-15d as quoted rides the piston 5.26 mm under the rod gland plate at the top of the stroke, and MK-05-S leaves 0.2
   mm to the bore at both ends of it.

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

JLCCNC (`jlccnc_drawings.py`) was read 2026-12-12 in two sessions, 09:52–10:08 and 10:18–10:42 UTC, each in a
fresh headed Chrome profile on the runner with its traffic through a lab Pi (exit network BYU's), and no account.
Each STEP went in through the page's upload: the simplified ones from [`out/step/`](out/step/), the as-drawn ones
from fab's Xometry exports and the flat study's machined set, as PR 379 sent them. Its drawing went in through the
specification dialog: [`out/drawings/`](out/drawings/) for the simplified pieces and
[`fab/drawings/`](../../fast-track/fab/drawings/) for the rest (MK-02f's as PR 379 had it, 0.04 mm longer than
fab's current sheet, to match its STEP). It was attached at the tolerance for ±0.05 and ±0.02, and at the threads
for ±0.10, which takes no drawing of its own. MK-02j's callouts are all general, but it was set to ±0.05 so the
drawing could go with it. Every piece was set to material 6061, no surface finish and appearance Standard.
"Product Desc", which the dialog requires, is a customs category (flange, enclosure, sleeve, base or fitting). The
dialog's Save keeps the settings on the quote page. Nothing went to a cart, and no order button was pressed.

Screenshots of each part's settings, its build-time prices alone and its price breakdown are in
[`out/jlccnc/`](out/jlccnc/). Machining is most of each price ($15.70 to $78.05), then an engineering fee ($3.03 to
$16.99) and material ($2.53 to $22.78). The dialog lists quantity breaks too: MK-22b-S is $61.63 each for two and
$47.56 each for ten. In the second session the four simplified pieces were set up again in a fresh profile and gave
the same prices. MK-10c-S showed $79.00 for a moment while the dialog re-priced, then $93.44. No bot check
appeared. The rig was stopped after each session and its browser profile deleted.

SendCutSend (`sendcutsend_more.py`) was read 2026-12-12 at 11:03–11:15 UTC (MK-09g in 5/16″ at 11:20) in its
configurator (`app.sendcutsend.com`), with no login, through the lab Pi rig in a fresh browser profile. It got the
same DXF and STEP files OSH Cut quoted ([`out/flat/`](out/flat/)), the same material and thickness (304 at 0.030″ for
MK-12b), the services OSH Cut was given where SendCutSend offers them, finishing at its default (none, except the
deburring it adds to the deck), and the piece's quantity. The price panel gives the price each, its quantity breaks
and "Arrives as soon as" a date, for an order placed that Saturday; the rows count the same business days again from
the Monday order, as `options.py` does for the flat study's SendCutSend rows. "Add to cart" was never pressed, so
shipping (free on set-sized carts) and the expedited options, which sit behind checkout, were not read. Screenshots
and the record are in [`out/sendcutsend/`](out/sendcutsend/).

| piece | SendCutSend settings | price | arrives (for the Dec 14 order) | OSH Cut's pick for it |
|---|---|---:|---|---:|
| MK-09g, two gussets | 6061-T6 0.313″ (5/16″, as drawn), cut only | $7.82 | Dec 16 | $25.71, Standard (3/8″) |
| MK-09g-F, two gussets | 6061-T6 0.375″, cut only | $9.86 | Dec 16 | $25.71, Standard |
| MK-15d, AE hold-down | 5052-H32 0.080″, the 2 bends found in the STEP | $15.98 | Dec 17 | $23.69, Standby |
| MK-01c-F, the cube's deck | 6061-T6 0.375″, M5 taps on the 4 Ø4.2 holes, M3 90° countersinks on the 4 Ø3.4, its default deburring | $194.14 | Dec 17 | $79.38, Standby |
| MK-08f-F, the cube's arm | 6061-T6 0.250″, cut only (no service under 1 × 4 in.) | $3.45 | Dec 16 | $5.42, Standby |
| MK-12b, the cube's shield | 304 0.030″ (it has no 0.036″), the 2 bends found in the STEP | $25.38 | Dec 17 | $28.74, Standby |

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
| JLCCNC with the drawings attached for 13 pieces (4 simplified, 9 as drawn): rows from the recorded reads | [`jlccnc_drawings.py`](jlccnc_drawings.py) | `out/jlccnc_options.csv`, [`out/jlccnc/`](out/jlccnc/) |
| SendCutSend's configurator for the five flat pieces only OSH Cut had priced: rows from the recorded reads, on each piece's OSH Cut row (`shots <dir>` brings the screenshots in) | [`sendcutsend_more.py`](sendcutsend_more.py) | `out/sendcutsend_options.csv`, [`out/sendcutsend/`](out/sendcutsend/) |
| every route | [`options.py`](options.py) | [`options.csv`](options.csv) |
| best route per piece, the schedule sweep, the bundle rows (run after `options.py`) | [`best.py`](best.py) | [`out/best.md`](out/best.md), `out/best.csv`, `out/best_tradeoff.csv`, `out/best_bundles.csv`, the `MP-bundle-*` rows of `options.csv` |
| interference and beam with the swap; the 3/8″ gussets (lanes `g-*`, `g-near`); MK-15d as quoted (`h-*`); the cube's flat pieces with the bent MK-08e, and a sweep of the bracket over the stage's travel (`c-ft1v`); sight lines as drawn and swapped (`s-g`, `s-c`); FT-1V's moving parts against the swapped pieces (`r-key`) | [`checks_swap.py`](checks_swap.py) | [`out/checks/`](out/checks/) |

Run them in that order. The quotes themselves were run with
`desktop-lpbf/analysis/outsourcing/xometry/xometry_quote.py batch <manifest> <batch>` and `leads`.

- **Lead days** are calendar days from the Dec 14 order to the first BYU working day the part is in hand. BYU is
  closed Dec 24, 25 and 31 and Jan 1; vendors close Dec 24, 25 and Jan 1. For the fresh quotes, where Xometry showed
  an "arrives by" date for the same price, that date is used (read on a Saturday, so it holds for a Monday order
  before the cut-off). Otherwise it's PR 379's rule: production days from Xometry's own record plus 1 to 4
  shipping days by tier. OSH Cut ships from Vineyard, Utah: its ship date plus one business day. JLCCNC: its build
  days plus UPS Express Saver's 2–4 business days (3 expected). SendCutSend: its configurator's arrival date,
  counted in business days from the read and again from Dec 14. Catalog leads are estimates (ground from the
  vendor's state). The high end adds two business days.
- **Costs** are the vendor's price at the quantity FT-1 needs, with shipping where the vendor shows it. Xometry's
  include shipping; OSH Cut's order charge and JLCCNC's UPS are rows of their own (`part_numbers = order`). Low is the
  price; high is ×1.09 for Xometry (PR 379 saw that spread between quotes), ×1.05 for the laser-cut parts, ×1.1 to ×1.5
  for a catalog part whose shipping wasn't shown, ×1.25 for JLCCNC's prices with the drawing attached (an estimate for
  its review), and ×1.5 for a quote made without the drawing's tolerances. Predictions and the raised expedite rows
  carry the fit's leave-one-out band.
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
  as-drawn control held steady day to day at economy and standard. On one line Xometry's own drawing check disagreed:
  MK-21a-S's thread count (1, its SM1 thread, entered by hand) was marked as not matching the drawing, which it read as
  showing 6 ([`out/xometry/results/391-f-ports.json`](out/xometry/results/391-f-ports.json)). The drawing
  ([`out/drawings/MK-21a-S.pdf`](out/drawings/MK-21a-S.pdf)) names the one SM1 thread twice, in the 15° and 30° blocks'
  lathe steps, and calls for 4 × M3 holes with counterbores for the heads, which are clearance holes. So 1 is right, but
  that line is the most likely to be questioned or re-priced at order.
- **Economy at zero slack.** Through FT-1 at the planned dates, several picks arrive on the need date itself. With
  two business days of slack the total is $4,528.89 (the table above).
- **JLCCNC's 13 prices are references until a person reviews them,** which its page says takes 2–4 hours. If its
  engineers ask a question, the build waits for the answer. The parts are made in China and come by UPS Express
  Saver, duties paid, across Christmas. At Standard they are in hand Dec 28, two days before S1 and S2's date, but
  two business days late is Jan 4. Expedited for the three S1 and S2 pieces ($334.30, in hand Dec 22, or Dec 29 two
  days late) costs $81 more. The Economic picks (MK-15c-S, the cube's six, MK-27a and MK-27c) land Jan 5 against
  Jan 6, and Jan 8 two days late. Their Standard builds cost $66.59 more together ($9.49, $34.70 and $22.40) and land
  Dec 28. MK-07's face-seal finish (Ra 0.4 µm, 16 RMS) is on its drawing only, which JLCCNC says it reads roughness
  from. Its $32.47 most likely leaves that out, so its row's high end is ×1.5, and Xometry's economy price ($192.75)
  is its fallback. Utah tax isn't included, as for the other vendors.
- **The flat parts' prices are from Dec 11** (the flat study's OSH Cut set cart and SendCutSend's configurator) and
  were not re-read here. OSH Cut's line prices leave out its order charge, which is added once. MK-09g, MK-15d and
  the cube's three pieces, which the flat study didn't have, were read on Dec 12, at OSH Cut each in a one-part cart
  and in SendCutSend's configurator (finding 5). At OSH Cut a part in a one-part cart can price above the same part
  in a set cart: the box's shield was $22.68 at Standard in the Dec 11 set cart, and the cube's shorter one is $40.05
  at Standard alone.
- **The cube's flat deck is 9.525 thick, not 10.0** (rolled 3/8″ plate, ±0.43, not faced), as the box's flat deck
  is. Everything on it sits 0.475 mm lower, so the powder plane is 0.475 mm under the scan head's focal plane until
  commissioning sets the focus (or a 0.020″ shim sheet goes under the deck). Its flatness is checked on arrival
  against the 0.1 mm the stage and well block want.
- **Order MK-15d from this study's STEP, not from fab's flat pattern.** fab's pattern
  ([`fab/out/dxf/MK-15d.dxf`](../../fast-track/fab/out/dxf/MK-15d.dxf), 76.61 long) takes t off each leg at a bend where
  r + t is needed. Bent at r = t it comes out 2 mm longer at each bend end (tab 12.28, leg out 38.26, leg down 33.13,
  against the model's 10.25, 34.2 and 31.1), and the bridge's top would stand 1.5 mm above the block's top instead of
  0.5 mm under it. That would eat half of the 3 mm the block leaves to the rod gland plate at the top of the stroke. The
  quoted STEP ([`out/flat/MK-15d.step`](out/flat/MK-15d.step)) keeps the model's outside faces at OSH Cut's own inside
  radius, 1.12 mm (flat 69.27). It lies inside the model's envelope except 24 mm³ on the inside of the bridge (2.03 mm
  sheet for the model's 2.0, and the bends' inside fillets), and it clears the sensor by 0.5 mm, as drawn. A first read,
  from fab's pattern, was 2 to 4¢ dearer and is kept in the record as superseded. The same formula is in fab's MK-12,
  MK-12b and MK-17b patterns ([`fab/out/pieces.json`](../../fast-track/fab/out/pieces.json), their `sheet` records).
  Bent at r = t, as fab intends, a leg between two bends comes out 2t too long. MK-12's and MK-12b's skirt comes out
  31.73 mm tall against the model's 29.91 (t = 0.91), so the shield's top and its slot would stand 1.82 mm higher. That
  is more than the 1.65 mm the cube's bracket and arm clear the bent MK-12b by in the sweep (`c-ft1v`, finding 7).
  MK-17b's upright comes out 64.06 tall against 60.0 and its tab 16.03 against 14.0, so its shelf would hang 4.06 mm
  lower (t = 2.03). The flat study's bent STEPs for MK-12 and MK-17b, and `oshcut_cube.py`'s MK-12b, are the ones
  quoted. They are drawn from the mold lines and are right. OSH Cut's one warning on MK-15d is reduced flange support at
  one bend, most likely the tab's (7.1 mm straight, with the M3 hole in it); the part is still marked manufacturable.
- **The 3/8″ gussets, if they come from OSH Cut, are 20 % thicker than drawn** (the pick, SendCutSend's 5/16″,
  is as drawn). That adds in-plane stiffness and takes none away. The two
  weigh 9 g more together (29.0 g each against 24.4 g drawn) on a plate that carries the 7.1 kg head and lens, so the
  gantry's modes can't drop by any amount that matters. MK-09's FEA was still not re-run with them: gmsh and
  CalculiX aren't on this runner.
- **Not quoted:** Protolabs and Fictiv need an account before they show a price (`quotes/README.md`). JLCCNC's Dec 11
  prices for the other machined pieces had no drawing or tolerances, so they count only as floors, and JLCCNC has no
  PEEK for MK-27b and MK-27d. SendCutSend's expedited options sit behind its checkout form, so its rows carry only
  the configurator's earliest arrival. Wire EDM wasn't quoted separately: MK-24's EDM bore and slot are inside
  Xometry's CNC price. Nor was extrusion cut to length: no piece is a plain extrusion, and the nearest, MK-10a's
  tube, would put lathe facing at BYU. Two catalog replacements weren't priced: an 80/20 bracket for MK-09c (the flat
  SendCutSend part is $27.28 for all four, so there is little to gain) and a stock fitting for MK-07, which is a rod
  gland carrying two AS568-112 rod seals and a face seal rather than a plain bulkhead.
- **Two variants carry a judgment that FT-0 should confirm.** MK-19b-S and MK-21a-S seal their O-ring faces at 0.05
  flatness instead of 0.02. The O₂ monitor and a leak-down test at FT-0 would show a leak. MK-05-S's Ø39.60 substrate
  leaves 0.2 mm a side in the Ø40.00 bore instead of 0.1 mm. The heater plate guides it and the rope seals below it, but
  more powder will sit in the gap.
- **`ft_checks.py` was re-run for its states and its sight lines** (interference, beam, gas lines, fiber; the camera's
  and lights' view of the plate). Its recoater and piston sweeps were re-run in short form for FT-1V with every swap
  (`r-key`): each recoater part against the swapped shield, MK-15d and the substrate at three hopper positions, and
  MK-15d and the substrate against every static part at the stroke's ends. The full sweeps (`r-ft1`, `r-ft1v`, 13
  boolean positions and the fcl sweeps) were started but stopped at the runner's 45 min limit for a background job. Only
  FT-1's boolean recoater sweep with MK-05-S and MK-15d finished, with 0 clashes in 38 min
  ([`out/checks/sweeps-r-ft1-partial.txt`](out/checks/sweeps-r-ft1-partial.txt)). The rest of the tail (door, tube
  removal, bed swaps, gas tables) wasn't re-run. A smaller substrate can't add a contact in those, the picked gussets
  are as drawn, and the other simplified pieces finish as drawn. MK-15d as quoted and the cube's flat pieces haven't
  been through them.
- **Xometry proposed tube cutting** for MK-10a-S and the MK-06a rods when they were uploaded. Neither can take it:
  MK-10a needs a Ø92 counterbore for the flange's spigot and ends square within 0.1, and MK-06a needs faced,
  polished ends for its rod seal. Both stay on a lathe (the quotes were set to CNC).
- **Model-only floors are not like for like.** A quote made without tolerances, threads or finish is a floor for
  the drawing's part, not a price for it. JLCCNC's Dec 12 prices with the drawings attached ran ×1.13 (MK-10c),
  ×1.53 (MK-22b) and ×1.64 (MK-15c) over its Dec 11 model-only floors. The Dec 12 STEPs are the simplified ones,
  and they carry no finish where Dec 11's had bead blast and anodize. That is close to the ×1.5 that `options.py`
  puts on a floor's high end. On the same STEP the step from JLCCNC's defaults to the drawing's settings is ×1.01 to
  ×2.06, set mostly by the tolerance picked (finding 6).
