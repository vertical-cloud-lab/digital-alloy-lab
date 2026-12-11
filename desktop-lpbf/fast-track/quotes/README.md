# Instant quotes for FT-1's parts, read 2026-12-11

Two runs on #294 read these quotes on the evening of Dec 10 in Utah (02:48 to 04:37 UTC on Dec 11). Neither one
created an account, signed in, entered a name, e-mail, phone or address, started a checkout or placed an order.

- **The flat-parts request** read:
  - OSH Cut through its public API: every flat layer at every lead option, with its taps, countersinks and bends, and
    the FT-1 and T3 sets as one cart each;
  - SendCutSend's configurator for the flat layers, and SendCutSend's CNC service for the machined pieces;
  - Xometry, which stopped at an e-mail form.

  See [How each site was read](#how-each-site-was-read) through [Not priced, and why](#not-priced-and-why).
- **The quotes request** read sites in a headed browser on the lab network, on the CubXL Pi and then on the runner
  through the Pi:
  - OSH Cut carts and SendCutSend prices for the current design (`fab/`'s sheet parts and laser-cut blanks of its
    plates), and for the flat layers as DXF;
  - JLCCNC for 19 machined pieces;
  - Protolabs and Fictiv, which wanted an account.

  See [Browser quotes from the lab network](#browser-quotes-from-the-lab-network).

Prices change with time, quantity and what else is in an order. Each date is the one the site showed for an order
placed that evening. For an order on Mon Dec 14, add 2 business days. OSH Cut's API says its prices are valid
until 2026-12-11 17:30 UTC. Uploading the parts' CAD was authorized, because the repo's CAD is public.

## Summary

### Cheapest complete set: about $2,230 before tax

| What | Source | Price | In hand |
|---|---|---:|---|
| FT-1's flat layers (41 of 42, at their quantities) | SendCutSend | $1,290.31 | as soon as Dec 16 |
| The T3 bed's flat layers (11 of 13) | SendCutSend | $182.90 | as soon as Dec 15 |
| MK-16-2, MK-29d and MK-30-2, which SendCutSend won't cut | OSH Cut, Standard | $54.00 | ships Dec 16 |
| 15 machined 6061 pieces: the 9 to first coupons and 6 on the T3 bed | JLCCNC, Economic build | about $607 | about Dec 31 to Jan 5 from a Dec 14 order |
| JLCCNC's shipping | UPS Express Saver, duties paid | about $95 | 2-4 business days |
| The 4 print parts | the lab's H2D | material only | the same day |

- **JLCCNC's price:** $668.76 is the sum of its Standard-build prices each, at qty-1 prices. Its Economic build is
  about 9% less. Shipping on the SendCutSend carts was free at set size.
- **Left to BYU's shop**, because no instant quote takes them: the Macor standoffs (MK-03s, MK-24s), the 304 tube
  pieces (MK-06a/c/d, MK-10a) and the PEEK pieces (MK-27b/d).
- **The fits:** none of these prices includes the drawing's fits. JLCCNC's review, 2-4 h after the quote, decides
  whether it holds them.
- **This set is too slow for 3 weeks.** JLCCNC's Economic build lands after FT-0's pieces are needed, so the
  machined pieces would set the critical path, and first coupons move about two weeks.

### Fastest complete set: about $7,990, or $2,846 plus shop time

| What | Source | Price | In hand |
|---|---|---:|---|
| FT-1's flat set, one cart (taps, countersinks and bends included) | OSH Cut, Priority Rush | $2,285.82 | ships 2 business days after the order (Wed Dec 16 for a Dec 14 order) |
| The T3 bed's flat set, one cart | OSH Cut, Priority Rush | $509.99 | the same |
| The 0.030 in. hopper walls and the M2 clamp plates (10 layers) | SendCutSend | $50.19 | as soon as Dec 15-16 |
| The 9 machined 6061 pieces to first coupons, as shapes without their fits | SendCutSend CNC | $3,111.10 | as soon as Dec 15-17 (Dec 17-21 from a Dec 14 order) |
| The T3 bed's 6 machined 6061 pieces, the same way | SendCutSend CNC | $2,028.75 | as soon as Dec 15-16 |
| The print parts; the Macor, tube and PEEK pieces; the fits | the lab's H2D and BYU's shop | | |

Without SendCutSend's CNC, the shop makes the machined pieces outright, as the flat request plans. With two people,
FT-0's pieces are done on working day 4.2 and FT-1's on 4.9 ([`../flat/README.md`](../flat/README.md)).

### The fastest feasible 3-week build

1. **Order on Mon Dec 14,** as the flat request's schedule does:
   - the flat sets at OSH Cut Priority Rush, in hand Thu Dec 17;
   - the hopper walls and clamp plates at SendCutSend;
   - stock for the shop, which machines with two people;
   - print the four print parts on the H2D.
2. **First coupons Wed Jan 6** at the early end, 14 BYU working days after the order.
3. **Three calendar weeks** from Dec 14 hold 11 BYU working days.
   - Working Dec 24-25 and Dec 31-Jan 1 puts first coupons on Thu Dec 31.
   - Requesting the LSO registration and EHS review today, Dec 11, saves one more day.

**What the instant quotes add to that plan:**
- **SendCutSend CNC** delivers the 6061 shapes by about Dec 17-21, inside the shop's slack, so the shop would only
  finish the fits. That would cut the shop's hours. The shapes cost $3,111 for the 9 pieces to first coupons.
- **JLCCNC Expedited:** build 3 days, plus 2-4 business days of UPS, after its 2-4 h review. That is about Dec 21-23
  from a Dec 14 order. It costs about a tenth of SendCutSend CNC, but it lands after FT-0's pieces are needed, which
  have 0.8 working days of slack. That moves first coupons by 1-3 working days. JLCCNC's Standard build would move
  them about a week, and its Economic build about two.
- **Xometry, Protolabs or Fictiv**, with an account, could quote the fits and the non-6061 pieces in the US.

### Which parts set the critical path

None of the made parts sets it, as long as the flat sets go out at Priority Rush and the machined pieces are made in
the shop or by SendCutSend CNC.
- **The path:** the LSO registration and SOP (5 working days), then S1's guide-laser and scanner checks, S2's full
  power into the dump, FT-0's first tracks, FT-1's powder layers and first coupons: 14 working days
  ([`../flat/README.md`](../flat/README.md)).
- **The made parts closest to it** are FT-0's machined pieces, with 0.8 working days to spare:
  - MK-03, the Ø40 H7 bore;
  - MK-04, the sliding fit;
  - MK-07, the gland;
  - MK-05's seat;
  - MK-19 and MK-20c;
  - MK-06a, the 304 tube;
  - MK-03s, the Macor standoffs.
- **Next, with 2.1 working days to spare,** are the rest to first coupons, among them MK-02a (window seat), MK-10c
  (lens seat), MK-10a (tube halves) and MK-15c.
- **What could put them on the path:** a slower vendor (JLCCNC's Standard or Economic build), or one person in the
  shop instead of two.
- **What sets the date beyond the parts:**
  - the used laser (its eBay listing ended Dec 6);
  - the LSO, EHS and fire-code approvals;
  - the 208/240 V circuit;
  - Zaber's holiday closure (Dec 25, Dec 28 and Jan 1, with longer lead times until Jan 4).

  [`../execution-plan.md`](../execution-plan.md) puts first coupons in week 5 when it counts the steps that the
  schedule leaves out.

### Waiting on an account from you

| Site | What it asks for | What it would add |
|---|---|---|
| **Xometry** | a business e-mail after the upload, before any price (both runs; [screenshot](screenshots/browser/xometry_email_gate.png)) | US CNC to a drawing's tolerances, wire EDM for MK-24's bore, the non-6061 pieces, sheet and printing |
| **Protolabs** | a sign-in: its quoting app redirects there ([screenshot](screenshots/browser/protolabs_gate.png)) | fast CNC and printing |
| **Fictiv** | a log-in ([screenshot](screenshots/browser/fictiv_gate.png)) | US CNC |
| **SendCutSend's checkout** | name, phone, e-mail and address before its shipping methods | expedited production and shipping |
| **OSH Cut's checkout** | a sign-in, for shipping, tax and the order | shipping cost |

## Files

| File | What |
|---|---|
| [`quotes.csv`](quotes.csv) | One row per part, quantity and option a site showed. Columns: <ul><li>`price_usd`: total for that quantity, before tax and shipping;</li><li>`unit_usd`: price each;</li><li>`lead_time`, as stated;</li><li>`ship_or_delivery_date`, ISO date first, so that `../flat/plan_flat.py` can read it;</li><li>`includes`: taps, countersinks, bends, finishing;</li><li>`version`: flat, flat (current design), machined, machined (laser-cut blank), machined (as first designed), printed or gated;</li><li>`dfm_notes`: the sites' design-check findings and blocks;</li><li>`date_read_utc`;</li><li>`source`: `API` and `browser` are the flat request's reads; `browser on the lab Pi` and `browser on the runner, through the lab Pi` are the quotes request's; `printed-parts request (printed/quotes/)` is copied from there;</li><li>`screenshot`, `note` and `file`.</li></ul> |
| [`build_quotes.py`](build_quotes.py) | Adds the quotes request's rows from `raw/`, and fills `version` and `dfm_notes` on every row. Re-running it replaces only its own rows. |
| [`raw/`](raw/) | The quotes request's reads: OSH Cut carts (each file at each lead option), SendCutSend prices, JLCCNC quotes and the blank thicknesses. No cart links. |
| [`export_parts.py`](export_parts.py), [`blanks.py`](blanks.py), [`dxf-blanks/`](dxf-blanks/) | One STEP and STL per piece from `fab/parts.py`'s finished solids, and 17 through-profile blank DXFs of the current design's plate pieces. |
| [`oshcut/`](oshcut/) | OSH Cut's API responses per part and per set cart (upload, part summary, recipes, DFM check, quotes), **redacted**: cart links, order and part GUIDs and part ids are replaced with `<redacted>`, because an OSH Cut cart link opens the cart for anyone. |
| [`oshcut/dfm.md`](oshcut/dfm.md) | OSH Cut's DFM findings per part, also in each OSH Cut row's `note`. |
| [`screenshots/`](screenshots/) | <ul><li>`sendcutsend/<part>_q<qty>.png`: SendCutSend's configurator with the price panel for that part and quantity;</li><li>`sendcutsend-cnc/`: its CNC configurator;</li><li>`oshcut_cart_*.png`: OSH Cut's cart page;</li><li>`xometry_*.png` and `sendcutsend_*gate*.png`: where each site stopped for the flat request;</li><li>[`browser/`](screenshots/browser/): the quotes request's OSH Cut carts, SendCutSend's configurator, JLCCNC's quotes and the account forms.</li></ul> Page screenshots only: no URL bar, no cart links. |

## How each site was read

### OSH Cut: public REST API, no account (56 flat parts priced)

OSH Cut's [MCP page](https://www.oshcut.com/mcp) says its REST API needs no account and no API key. The spec is
`https://app.oshcut.com/api/openapi.json`. Every POST carries `X-Requested-By: oshcut`; each run sent its requests one at
a time, at least 2 s apart, with at most two runs at once (cart uploads report a `1000-in-1hr` rate limit; it was never
approached).

- **One part per cart, for a per-part price** (`POST /api/partner/cart/create` with the file and its
  `material_sheet_id`; DXFs with `units: mm`). Unbent parts were uploaded as their DXF, bent parts as their STEP
  (OSH Cut detects bends from the 3D model; the bend count it found is checked against the record's).
- **Taps and countersinks** from each layer's `taps` and `csk` in `flat_*.json`: `QUERY /api/arcify/get_json` lists
  the holes; holes are grouped by diameter and each tap or countersink takes the group in its size window
  (e.g. M3 tap 2.4-2.8 mm, M3 c'sink clearance 3.0-3.7 mm) whose count matches; then `POST /api/arcify/process`
  with `setHoleFeature` (`HOLE_TYPE_TAP` / `HOLE_TYPE_COUNTERSINK`) and `setHoleProperty` (`holeThread` from
  OSH Cut's tap list; `countersinkOutsideDiameter` = ISO 10642 head + 0.3 mm, in the part's own units, 90 deg, and
  `countersinkSide` top or bottom as the record says). A mismatch in hole counts is in the row's note. OSH Cut does
  not tap M2 (its smallest metric tap is M3 x 0.5): the M2 taps on MK-08c-2 and MK-28c-2 are not priced.
- **Hardware** in the records (DIN 557 square nuts, Thorlabs cage parts, screws) is bought, not pressed in by the
  vendor, so it is not in any price.
- **DFM**: the `dfmChecks` recipe after the features were set (`oshcut/dfm.md`, and each row's note).
- **Quantities**: qty 1 for every part; then the part's own qty and qty + 1 for multi-qty parts (`POST
  /api/order_part/update`), and qty 2 where the record marks a spare.
- **Price and lead time**: `POST /api/order/quote` (summary) gives the cart's total for each lead time with its ship
  date: **Priority Rush** (ships today or the next business day), **Expedited**, **Standard** and, for some parts,
  **Standby** (ships within about 10-12 business days, cheapest). The cart page (screenshot
  `screenshots/oshcut_cart_MK-12.png`, opened without signing in) shows the same totals; its wording counts one more
  business day than the API's `business_days` (e.g. API 2, page "Ships in 3 business days (Dec 15)"); the CSV uses the
  page's wording and the ISO ship date.
- **Order-level fees.** Priority Rush and Expedited each add a fixed amount per cart (about $210 and $165 here), so
  one-part carts overstate what a whole order costs at those lead times. The **set carts** below price each set the
  way it would be ordered: one cart, every part at its quantity plus spares.
- **Shipping and tax** are not in any OSH Cut price: they are added at checkout, which needs "Sign In and Checkout"
  (or "Create an Account"). Stopped there.
- **Material notes**: OSH Cut has no 0.030-0.031 in. 304 (the hopper walls' gauge, SendCutSend's .030): those were
  quoted in OSH Cut's nearest bendable 304, 0.036 in. #2B. MK-01 is 3/8 in. 6061-T6 in `flat_a.json` (MIC-6
  is not an OSH Cut material, and SendCutSend's 3/8 in. MIC-6 rejects its M3 holes as too small).

### SendCutSend: browser on the runner, no login (53 flat parts priced)

Headed Chrome on a virtual display on the runner, driven with Playwright. No bot check appeared, so the lab Pi route
was not needed. `app.sendcutsend.com/customer`: upload the DXF (units confirmed as mm) or the STEP (bent parts;
"Sheet Cutting" as the production method), pick the material and thickness from the list view, then **Add Services**
(tapping and countersinking per hole-diameter group, where the record has them: each group's thread or SendCutSend's
standard metric countersink, direction left at its default; parts read before 03:20 UTC are cut and bend prices only,
as their rows say) and **Add Finishing** (left at SendCutSend's default: it adds deburring to some aluminum parts,
listed in `includes`). The price panel gives the price each at the chosen quantity, its own price breaks (2, 10, 50,
100, 1000) and **"Arrives as soon as"** a date. Quantity was set in the panel. Screenshot per part and quantity.

- **What stopped**: clicking **Add to cart** opens "Sign up or log in" with **Continue as guest**; as a guest the cart
  shows the subtotal, a **Shipping + Handling** estimate ($20.21 on a one-part $12.00 cart, which said "Add
  $20.21 for FREE SHIPPING"; FREE on both set-sized carts), the total and "Arrives as soon as", next to
  step 1 of checkout, **Billing & Shipping**, a form asking for Name, Contact Phone, Email, Company, Street, City,
  State, Postal Code. SendCutSend's expedited production and shipping options are in step 2, **Shipping Method**,
  after that form, so they were **not read** (screenshot `screenshots/sendcutsend_cart_address_gate.png`, the form
  empty). The configurator's date is the only lead time SendCutSend shows before checkout.
- **Materials**: SendCutSend's 304 comes in .030/.048 (no .036): MK-12 quoted in .030. Other gauges it lacks are
  quoted at its nearest (row notes).

### Xometry: stopped at an e-mail gate (nothing priced)

`www.xometry.com` itself answered the runner with a Vercel bot check ("Failed to verify your browser", code 11;
`screenshots/xometry_www_vercel_checkpoint.png`). The quoting page (`get.xometry.com/quote`, which lands on
`www.xometry.com/quoting/home/`) loaded and accepted a STEP upload (MK-03), then opened a modal **"Enter Your Email:
To keep your uploaded files secure and access your quote, please enter your email address"** (field "Business
Email", button "View My Quote"; "Already have an account? Log In") before any material, price or lead time
(`screenshots/xometry_email_gate_after_upload.png`). Stopped there; no machined piece is quoted at Xometry. Wire EDM
for MK-24's bore was therefore not quoted either. The lab Pi route would not change this (the gate asks for an e-mail,
not a different network).

### SendCutSend CNC machining (stand-in for Xometry: 26 machined pieces)

Because Xometry would not price without an e-mail, SendCutSend's own CNC service (6061-T6 only, instant price, no
login) priced the pieces that **stay machined**, from [`../flat/out/step-machined/`](../flat/out/step-machined/)
(FT-1's first): qty 1, plus the part's qty and qty + 1 where it has several, with the arrival date it showed. These
are the rows with `process` = "CNC machining (SendCutSend)". No tolerances, threads or finishes were given to it,
so they are a floor for a machined price rather than a quote for the drawing's tolerances. Rows read before 03:20 UTC
are the machined versions of parts that later became flat (MK-01, MK-09x, MK-18a, MK-22a), kept as the "before"
comparison. Priced: MK-01, MK-02a, MK-03, MK-04, MK-05, MK-07, MK-09a, MK-09c, MK-09d, MK-09e, MK-09f, MK-10c, MK-15c, MK-18a, MK-19, MK-20c, MK-22a, MK-22b, MK-24, MK-25, MK-26, MK-27a, MK-27c, MK-29a, MK-29b, MK-29c. Not priced: MK-03s (not 6061 (SendCutSend CNC machines 6061-T6 only)); MK-06a (not 6061 (SendCutSend CNC machines 6061-T6 only)); MK-06c (not 6061 (SendCutSend CNC machines 6061-T6 only)); MK-06d (not 6061 (SendCutSend CNC machines 6061-T6 only)); MK-10a (read as an assembly of several bodies (no single-part configurator)); MK-24s (not 6061 (SendCutSend CNC machines 6061-T6 only)); MK-27b (not 6061 (SendCutSend CNC machines 6061-T6 only)); MK-27d (not 6061 (SendCutSend CNC machines 6061-T6 only)).

## Totals

The set carts were priced at 03:53-03:58 UTC on the flat files as their writers froze them (`flat_a.json` and its
files of 03:35, `flat_b.json` of 03:32 and its four hopper-wall STEPs of 03:52). Each cart ran OSH Cut's DFM check on
every part with its taps and countersinks set; a part it marks not manufacturable is taken out of the cart before the
totals are read, and the note gives the totals with it left in.

MK-12 (the stage shield) changed after it was priced: at 04:11 UTC its carriage slot became square-ended and 17 mm
wide instead of 12 mm with round ends, so that the bent carriage brackets clear it (see
[`../flat/README.md`](../flat/README.md)). Its prices here, alone and in the FT-1 set, are for the earlier file,
which had about 2 cm less cut on a 217 mm part.

**FT-1 flat set (S1..FT-1)** (one OSH Cut cart, 41 parts (states FT-0, FT-1, S1, S2)):

| OSH Cut lead option | Order total (USD, incl. the option's order-level fees; before shipping and tax) | Ships |
|---|---:|---|
| Priority Rush | 2,285.82 | 2026-12-14 (Ships in 2 business days (Dec 14)) |
| Expedited | 2,128.08 | 2026-12-15 (Ships in 3 business days (Dec 15)) |
| Standard | 1,576.44 | 2026-12-16 (Ships in 4 business days (Dec 16)) |

Bends: bends priced on 4 bent parts (OSH Cut detected the bends in the STEP). Notes: DFM-FLAGGED by OSH Cut (manufacturable False), LEFT OUT of these totals: MK-08b (Insufficient flange support); with them in the cart the totals were Priority Rush $2321.84, Expedited $2161.78, Standard $1601.34 | material substitutions: MK-08a: OSH Cut has no 0.031 in. Stainless Steel 304, #2B finish: quoted its nearest, 0.036 in. | prices valid until 2026-12-11T17:30:00.000Z

**FT-1T3 flat set** (one OSH Cut cart, 12 parts (states FT-1T3)):

| OSH Cut lead option | Order total (USD, incl. the option's order-level fees; before shipping and tax) | Ships |
|---|---:|---|
| Priority Rush | 509.99 | 2026-12-14 (Ships in 2 business days (Dec 14)) |
| Expedited | 464.98 | 2026-12-15 (Ships in 3 business days (Dec 15)) |
| Standard | 300.02 | 2026-12-16 (Ships in 4 business days (Dec 16)) |

Bends: bends priced on 2 bent parts (OSH Cut detected the bends in the STEP). Notes: DFM-FLAGGED by OSH Cut (manufacturable False), LEFT OUT of these totals: MK-28b (Insufficient flange support); with them in the cart the totals were Priority Rush $538.06, Expedited $493.13, Standard $328.09 | material substitutions: MK-28a: OSH Cut has no 0.031 in. Stainless Steel 304, #2B finish: quoted its nearest, 0.036 in. | prices valid until 2026-12-11T17:30:00.000Z

### SendCutSend: per-set sums and guest carts

SendCutSend's configurator shows one price per part and quantity and an "Arrives as soon as" date; it has no rush tiers before checkout (faster shipping is picked at checkout, behind the address form, which was not touched). Its set total is therefore the sum of its per-part prices at each part's quantity (spares included); shipping was FREE on both guest carts read below.

| Set | Parts priced / in set | Sum at set qty (USD) | Latest "arrives as soon as" | Not priced at SendCutSend |
|---|---|---|---|---|
| FT-1 flat set (S1..FT-1) | 41 / 42 | 1,290.31 | 2026-12-16 | MK-16-2 |
| FT-1T3 flat set | 11 / 13 | 182.90 | 2026-12-15 | MK-29d, MK-30-2 |

Guest carts (read without signing in; no field typed; screenshots `screenshots/sendcutsend_cart_*.png`, the address form empty):

- **FT-1** (2026-12-11T03:52:33Z): 35 lines, subtotal $933.87, Shipping + Handling FREE, total $933.87, arrives as soon as Thu, Dec 17. The cart was built as the parts were read, so it still holds superseded lines (MK-09c, which is now bought angle; the old bent MK-18a; a first-pass MK-18b; earlier MK-09a/MK-09f) and lacks parts read after 03:35 or not priced; use the sum above, not this subtotal.
- **FT-1T3** (2026-12-11T03:52:51Z): 9 lines, subtotal $139.93, Shipping + Handling FREE, total $139.93, arrives as soon as Thu, Dec 17. It lacks MK-28a/b (read as assemblies until their STEPs were fixed at 03:52) and the parts SendCutSend lists as unavailable; use the sum above.


Sums of the one-part carts at qty 1 (every OSH Cut Priority Rush and Expedited line carries its own order fee, so
these sums overstate those two options; use the set carts above):

### FT-1 flat set: 42 parts (MK-01, MK-02a-blank, MK-02b-1, MK-02b-2, MK-02b-3, MK-02c, MK-02d-1, MK-02d-2, MK-02e, MK-05, MK-08a, MK-08b, MK-08c-1, MK-08c-2, MK-08c-3, MK-08d, MK-08e, MK-09a, MK-09d, MK-09e, MK-09f, MK-11a-1, MK-11a-2, MK-11a-3, MK-11a-4, MK-11b-1, MK-11b-2, MK-11b-3, MK-11b-4, MK-12, MK-15a, MK-15b-1, MK-15b-2, MK-15b-3, MK-16-1, MK-16-2, MK-17b, MK-18a, MK-18b, MK-19-blank, MK-20a, MK-22a)

- OSH Cut, one-part carts at qty 1, fastest option per part: $10,572.14 for 42 of 42 parts, latest date 2026-12-14 (options: Priority Rush)
- OSH Cut, one-part carts at qty 1, cheapest option per part: $1,428.74 for 42 of 42 parts, latest date 2026-12-30 (options: Standard, Standby)
- SendCutSend, per-part prices at qty 1: $1,214.68 for 41 of 42 parts, latest date 2026-12-16; not priced: MK-16-2

### FT-1T3 flat set: 13 parts (MK-26, MK-26-J, MK-28a, MK-28b, MK-28c-1, MK-28c-2, MK-28c-3, MK-28d, MK-28e, MK-29b, MK-29d, MK-30-1, MK-30-2)

- OSH Cut, one-part carts at qty 1, fastest option per part: $3,018.16 for 13 of 13 parts, latest date 2026-12-14 (options: Priority Rush)
- OSH Cut, one-part carts at qty 1, cheapest option per part: $211.00 for 13 of 13 parts, latest date 2026-12-30 (options: Standard, Standby)
- SendCutSend, per-part prices at qty 1: $123.26 for 11 of 13 parts, latest date 2026-12-15; not priced: MK-29d, MK-30-2



## Issues the sites found (for the CAD)

OSH Cut's DFM check, per part (errors must be fixed before OSH Cut will make the part; warnings are advisory):

Read 2026-12-11 04:00 UTC. One part per cart; `dfmChecks` recipe of `POST /api/arcify/process` (summary, mm).

| Part | File | OSH Cut material (id) | Read as | Manufacturable | Bends found | Size | Findings | Upload warnings |
|---|---|---|---|---|---|---|---|---|
| MK-01 | MK-01.dxf | Aluminum 6061 T6 0.375 in. (79) | sheetMetal | True | 0 | 306.00 mm x 245.00 mm | warning: Small holes (Your drawing has 23 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 4.737 mm.) |  |
| MK-02a-blank | MK-02a-blank.dxf | Aluminum 6061 T6 0.375 in. (79) | sheetMetal | True | 0 | 120.00 mm x 120.00 mm | warning: Small holes (Your drawing has 8 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 4.737 mm.) |  |
| MK-02b-1 | MK-02b-1.dxf | Aluminum 5052 H32 0.032 in. (12) | sheetMetal | True | 0 | 120.00 mm x 120.00 mm | none |  |
| MK-02b-2 | MK-02b-2.dxf | Aluminum 6061 T6 0.188 in. (116) | sheetMetal | True | 0 | 120.00 mm x 120.00 mm | none |  |
| MK-02b-3 | MK-02b-3.dxf | Aluminum 6061 T6 0.125 in. (72) | sheetMetal | True | 0 | 91.00 mm x 91.00 mm | none |  |
| MK-02c | MK-02c.dxf | Aluminum 6061 T6 0.25 in. (76) | sheetMetal | True | 0 | 120.00 mm x 120.00 mm | warning: Narrow features (Your drawing contains 1 narrow or sharp area. We can still cut your part, but narrow and sharp features may cause excessive heating, which can reduce edge quality or burn away the material in the area.); warning: Moderate risk of overheating (Some areas of your part have a moderate risk of overheating during the cut. This most commonly occurs in sharp or narrow features, and often causes the cut edge to blow out or produce excessive burr.); warning: Small holes (Your drawing has 8 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 3.150 mm.); warning: Holes close to edge (Your drawing has 1 tapped hole that is very close to the edge of the part or another feature. The major diameter of the hole should not be within 0.05" of another contour, otherwise the thread cutting operation may break through the material.) |  |
| MK-02d-1 | MK-02d-1.dxf | Aluminum 6061 T6 0.188 in. (116) | sheetMetal | True | 0 | 120.00 mm x 120.00 mm | none |  |
| MK-02d-2 | MK-02d-2.dxf | Aluminum 6061 T6 0.063 in. (290) | sheetMetal | True | 0 | 85.00 mm x 120.00 mm | none |  |
| MK-02e | MK-02e.dxf | Aluminum 6061 T6 0.375 in. (79) | sheetMetal | True | 0 | 120.00 mm x 120.00 mm | warning: Narrow features (Your drawing contains 4 narrow or sharp areas. We can still cut your part, but narrow and sharp features may cause excessive heating, which can reduce edge quality or burn away the material in the area.); warning: Small holes (Your drawing has 4 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 4.737 mm.) |  |
| MK-05 | MK-05.dxf | Aluminum 6061 T6 0.25 in. (76) | sheetMetal | True | 0 | 39.60 mm x 39.60 mm | warning: Narrow features (Your drawing contains 3 narrow or sharp areas. We can still cut your part, but narrow and sharp features may cause excessive heating, which can reduce edge quality or burn away the material in the area.); warning: Small holes (Your drawing has 3 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 3.150 mm.) |  |
| MK-08a | MK-08a.step | Stainless Steel 304, #2B finish 0.036 in. (59) | sheetMetal | True | 3 | 49.33 mm x 34.17 mm x 20.09 mm | warning: Bend radii adjusted (We automatically modified your model's bend radii to match our tooling—see the table below for details. / This part / Your uploaded model Size / 49.33 mm x 34.17 mm x 20.09 mm / 49.16 mm x 34.09 mm x 20.00 mm Thickness / 0.914 mm / 0.790 mm Inner bend radius* ...); warning: Missing bend relief (Your part has 3 bends that meet without bend relief. We can still bend your part, but there may be deformation where the bends meet. Consider modifying your drawing to add bend relief and re-uploading.); warning: Reduced flange support (2 bends have reduced flange support on one or both sides of the bend. This can be caused if the bend line is too close to another bend or the edge of the part, or if there are too many internal cutouts inside the minimum flange region. View our design rules pa...) |  |
| MK-08b | MK-08b.step | Stainless Steel 304, #2B finish 0.036 in. (59) | sheetMetal | False | 3 | 49.33 mm x 34.17 mm x 9.13 mm | warning: Narrow features (Your drawing contains 4 narrow or sharp areas. We can still cut your part, but narrow and sharp features may cause excessive heating, which can reduce edge quality or burn away the material in the area.); warning: Bend radii adjusted (We automatically modified your model's bend radii to match our tooling—see the table below for details. / This part / Your uploaded model Size / 49.33 mm x 34.17 mm x 9.128 mm / 49.16 mm x 34.09 mm x 9.029 mm Thickness / 0.914 mm / 0.790 mm Inner bend radius* ...); warning: Missing bend relief (Your part has 3 bends that meet without bend relief. We can still bend your part, but there may be deformation where the bends meet. Consider modifying your drawing to add bend relief and re-uploading.); error: Insufficient flange support (2 bends do not have sufficient flange support on one or both sides of the bend. This can be caused if the bend line is too close to another bend or the edge of the part, or if there are too many internal cutouts inside the minimum flange region. View our desig...) |  |
| MK-08c-1 | MK-08c-1.dxf | Aluminum 5052 H32 0.032 in. (12) | sheetMetal | True | 0 | 46.00 mm x 9.38 mm | none |  |
| MK-08c-2 | MK-08c-2.dxf | Aluminum 6061 T6 0.09 in. (200) | sheetMetal | True | 0 | 46.00 mm x 8.90 mm | none |  |
| MK-08c-3 | MK-08c-3.dxf | Aluminum 5052 H32 0.032 in. (12) | sheetMetal | True | 0 | 46.00 mm x 9.38 mm | none |  |
| MK-08d | MK-08d.dxf | Aluminum 6061 T6 0.25 in. (76) | sheetMetal | True | 0 | 16.00 mm x 69.00 mm | none |  |
| MK-08e | MK-08e.step | Stainless Steel 304, #1 finish 0.25 in. (74) | sheetMetal | True | 1 | 66.70 mm x 40.00 mm x 41.50 mm | warning: Bend radii adjusted (We automatically modified your model's bend radii to match our tooling—see the table below for details. / This part / Your uploaded model Size / 66.70 mm x 40.00 mm x 41.50 mm / 66.70 mm x 40.00 mm x 41.50 mm Thickness / 6.350 mm / 6.350 mm Inner bend radius* ...); warning: Reduced flange support (1 bend has reduced flange support on one or both sides of the bend. This can be caused if the bend line is too close to another bend or the edge of the part, or if there are too many internal cutouts inside the minimum flange region. View our design rules page...) |  |
| MK-09a | MK-09a.dxf | Aluminum 6061 T6 0.5 in. (78) | sheetMetal | True | 0 | 299.20 mm x 100.00 mm | warning: Moderate risk of overheating (Some areas of your part have a moderate risk of overheating during the cut. This most commonly occurs in sharp or narrow features, and often causes the cut edge to blow out or produce excessive burr.); warning: Small holes (Your drawing has 10 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 6.325 mm.) |  |
| MK-09d | MK-09d.dxf | Aluminum 6061 T6 0.5 in. (78) | sheetMetal | True | 0 | 72.00 mm x 359.20 mm | warning: Small holes (Your drawing has 10 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 6.325 mm.) |  |
| MK-09e | MK-09e.dxf | Aluminum 6061 T6 0.375 in. (79) | sheetMetal | True | 0 | 55.00 mm x 100.00 mm | warning: Narrow features (Your drawing contains 1 narrow or sharp area. We can still cut your part, but narrow and sharp features may cause excessive heating, which can reduce edge quality or burn away the material in the area.); warning: Moderate risk of overheating (Some areas of your part have a moderate risk of overheating during the cut. This most commonly occurs in sharp or narrow features, and often causes the cut edge to blow out or produce excessive burr.) |  |
| MK-09f | MK-09f.dxf | Aluminum 6061 T6 0.375 in. (79) | sheetMetal | True | 0 | 299.20 mm x 120.00 mm | warning: Small holes (Your drawing has 4 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 4.737 mm.) |  |
| MK-11a-1 | MK-11a-1.dxf | Aluminum 5052 H32 0.08 in. (49) | sheetMetal | True | 0 | 61.00 mm x 25.00 mm | none |  |
| MK-11a-2 | MK-11a-2.dxf | Aluminum 5052 H32 0.16 in. (121) | sheetMetal | True | 0 | 28.25 mm x 25.00 mm | warning: Moderate risk of overheating (Some areas of your part have a moderate risk of overheating during the cut. This most commonly occurs in sharp or narrow features, and often causes the cut edge to blow out or produce excessive burr.) |  |
| MK-11a-3 | MK-11a-3.dxf | Aluminum 5052 H32 0.125 in. (15) | sheetMetal | True | 0 | 61.00 mm x 25.00 mm | none |  |
| MK-11a-4 | MK-11a-4.dxf | Aluminum 5052 H32 0.1 in. (50) | sheetMetal | True | 0 | 61.00 mm x 25.00 mm | none |  |
| MK-11b-1 | MK-11b-1.dxf | Aluminum 5052 H32 0.08 in. (49) | sheetMetal | True | 0 | 66.00 mm x 21.00 mm | none |  |
| MK-11b-2 | MK-11b-2.dxf | Aluminum 5052 H32 0.25 in. (16) | sheetMetal | True | 0 | 29.20 mm x 21.00 mm | warning: Narrow features (Your drawing contains 1 narrow or sharp area. We can still cut your part, but narrow and sharp features may cause excessive heating, which can reduce edge quality or burn away the material in the area.) |  |
| MK-11b-3 | MK-11b-3.dxf | Aluminum 5052 H32 0.125 in. (15) | sheetMetal | True | 0 | 66.00 mm x 21.00 mm | none |  |
| MK-11b-4 | MK-11b-4.dxf | Aluminum 5052 H32 0.09 in. (120) | sheetMetal | True | 0 | 66.00 mm x 21.00 mm | none |  |
| MK-12 | MK-12.step | Stainless Steel 304, #2B finish 0.036 in. (59) | sheetMetal | True | 2 | 216.80 mm x 61.00 mm x 29.91 mm | warning: Bend radii adjusted (We automatically modified your model's bend radii to match our tooling—see the table below for details. / This part / Your uploaded model Size / 216.8 mm x 61.00 mm x 29.91 mm / 216.8 mm x 61.00 mm x 29.91 mm Thickness / 0.914 mm / 0.914 mm Inner bend radius* ...); warning: Reduced flange support (1 bend has reduced flange support on one or both sides of the bend. This can be caused if the bend line is too close to another bend or the edge of the part, or if there are too many internal cutouts inside the minimum flange region. View our design rules page...) |  |
| MK-15a | MK-15a.dxf | Aluminum 6061 T6 0.375 in. (79) | sheetMetal | True | 0 | 180.00 mm x 296.70 mm | none |  |
| MK-15b-1 | MK-15b-1.dxf | Aluminum 6061 T6 0.05 in. (333) | sheetMetal | True | 0 | 64.00 mm x 64.00 mm | none |  |
| MK-15b-2 | MK-15b-2.dxf | Aluminum 6061 T6 0.375 in. (79) | sheetMetal | True | 0 | 64.00 mm x 64.00 mm | warning: Small holes (Your drawing has 4 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 4.737 mm.) |  |
| MK-15b-3 | MK-15b-3.dxf | Aluminum 6061 T6 0.375 in. (79) | sheetMetal | True | 0 | 64.00 mm x 64.00 mm | none |  |
| MK-16-1 | MK-16-1.dxf | Aluminum 5052 H32 0.063 in. (14) | sheetMetal | True | 0 | 10.50 mm x 49.50 mm | none |  |
| MK-16-2 | MK-16-2.dxf | Aluminum 5052 H32 0.188 in. (48) | sheetMetal | True | 0 | 10.50 mm x 49.50 mm | warning: Moderate risk of overheating (Some areas of your part have a moderate risk of overheating during the cut. This most commonly occurs in sharp or narrow features, and often causes the cut edge to blow out or produce excessive burr.) |  |
| MK-17b | MK-17b.step | Aluminum 5052 H32 0.08 in. (49) | sheetMetal | True | 2 | 60.00 mm x 40.00 mm x 34.00 mm | warning: Bend radii adjusted (We automatically modified your model's bend radii to match our tooling—see the table below for details. / This part / Your uploaded model Size / 60.00 mm x 40.00 mm x 34.00 mm / 60.00 mm x 40.00 mm x 34.00 mm Thickness / 2.032 mm / 2.032 mm Inner bend radius* ...); warning: Reduced flange support (1 bend has reduced flange support on one or both sides of the bend. This can be caused if the bend line is too close to another bend or the edge of the part, or if there are too many internal cutouts inside the minimum flange region. View our design rules page...) |  |
| MK-18a | MK-18a.dxf | Aluminum 6061 T6 0.25 in. (76) | sheetMetal | True | 0 | 60.00 mm x 60.00 mm | warning: Small holes (Your drawing has 4 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 3.150 mm.) |  |
| MK-18b | MK-18b.dxf | Aluminum 6061 T6 0.125 in. (72) | sheetMetal | True | 0 | 80.00 mm x 80.00 mm | none |  |
| MK-19-blank | MK-19-blank.dxf | Aluminum 6061 T6 0.375 in. (79) | sheetMetal | True | 0 | 50.00 mm x 50.00 mm | warning: Narrow features (Your drawing contains 4 narrow or sharp areas. We can still cut your part, but narrow and sharp features may cause excessive heating, which can reduce edge quality or burn away the material in the area.); warning: Small holes (Your drawing has 4 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 4.737 mm.) |  |
| MK-20a | MK-20a.dxf | Aluminum 6061 T6 0.188 in. (116) | sheetMetal | True | 0 | 30.00 mm x 30.00 mm | none |  |
| MK-22a | MK-22a.dxf | Aluminum 6061 T6 0.188 in. (116) | sheetMetal | True | 0 | 60.00 mm x 60.00 mm | none |  |
| MK-26 | MK-26.dxf | Aluminum 6061 T6 0.25 in. (76) | sheetMetal | True | 0 | 111.40 mm x 50.40 mm | none |  |
| MK-26-J | MK-26-J.dxf | Aluminum 6061 T6 0.125 in. (72) | sheetMetal | True | 0 | 111.40 mm x 50.40 mm | none |  |
| MK-28a | MK-28a.step | Stainless Steel 304, #2B finish 0.036 in. (59) | sheetMetal | True | 3 | 94.00 mm x 60.33 mm x 30.09 mm | warning: Bend radii adjusted (We automatically modified your model's bend radii to match our tooling—see the table below for details. / This part / Your uploaded model Size / 94.00 mm x 60.33 mm x 30.09 mm / 94.00 mm x 60.16 mm x 30.00 mm Thickness / 0.914 mm / 0.790 mm Inner bend radius* ...); warning: Missing bend relief (Your part has 3 bends that meet without bend relief. We can still bend your part, but there may be deformation where the bends meet. Consider modifying your drawing to add bend relief and re-uploading.); warning: Reduced flange support (1 bend has reduced flange support on one or both sides of the bend. This can be caused if the bend line is too close to another bend or the edge of the part, or if there are too many internal cutouts inside the minimum flange region. View our design rules page...) |  |
| MK-28b | MK-28b.step | Stainless Steel 304, #2B finish 0.036 in. (59) | sheetMetal | False | 3 | 94.00 mm x 60.33 mm x 14.90 mm | warning: Narrow features (Your drawing contains 4 narrow or sharp areas. We can still cut your part, but narrow and sharp features may cause excessive heating, which can reduce edge quality or burn away the material in the area.); warning: Bend radii adjusted (We automatically modified your model's bend radii to match our tooling—see the table below for details. / This part / Your uploaded model Size / 94.00 mm x 60.33 mm x 14.90 mm / 93.98 mm x 60.16 mm x 14.79 mm Thickness / 0.914 mm / 0.790 mm Inner bend radius* ...); error: Insufficient flange support (2 bends do not have sufficient flange support on one or both sides of the bend. This can be caused if the bend line is too close to another bend or the edge of the part, or if there are too many internal cutouts inside the minimum flange region. View our desig...) |  |
| MK-28c-1 | MK-28c-1.dxf | Aluminum 5052 H32 0.032 in. (12) | sheetMetal | True | 0 | 57.00 mm x 39.38 mm | none |  |
| MK-28c-2 | MK-28c-2.dxf | Aluminum 6061 T6 0.09 in. (200) | sheetMetal | True | 0 | 57.00 mm x 38.90 mm | none |  |
| MK-28c-3 | MK-28c-3.dxf | Aluminum 5052 H32 0.032 in. (12) | sheetMetal | True | 0 | 57.00 mm x 39.38 mm | none |  |
| MK-28d | MK-28d.dxf | Aluminum 6061 T6 0.25 in. (76) | sheetMetal | True | 0 | 16.00 mm x 55.00 mm | none |  |
| MK-28e | MK-28e.step | Stainless Steel 304, #1 finish 0.25 in. (74) | sheetMetal | True | 1 | 126.70 mm x 40.00 mm x 41.50 mm | warning: Bend radii adjusted (We automatically modified your model's bend radii to match our tooling—see the table below for details. / This part / Your uploaded model Size / 126.7 mm x 40.00 mm x 41.50 mm / 126.7 mm x 40.00 mm x 41.50 mm Thickness / 6.350 mm / 6.350 mm Inner bend radius* ...); warning: Reduced flange support (1 bend has reduced flange support on one or both sides of the bend. This can be caused if the bend line is too close to another bend or the edge of the part, or if there are too many internal cutouts inside the minimum flange region. View our design rules page...) |  |
| MK-29b | MK-29b.dxf | Aluminum 6061 T6 0.25 in. (76) | sheetMetal | True | 0 | 24.60 mm x 24.60 mm | warning: Narrow features (Your drawing contains 2 narrow or sharp areas. We can still cut your part, but narrow and sharp features may cause excessive heating, which can reduce edge quality or burn away the material in the area.); warning: Small holes (Your drawing has 2 holes that are smaller than recommended. We can still cut these features, but very small holes may have reduced edge quality. The recommended minimum hole size for the selected material is 3.150 mm.) |  |
| MK-29d | MK-29d.dxf | Aluminum 6061 T6 0.25 in. (76) | sheetMetal | True | 0 | 18.02 mm x 7.21 mm | none |  |
| MK-30-1 | MK-30-1.dxf | Aluminum 5052 H32 0.063 in. (14) | sheetMetal | True | 0 | 10.40 mm x 61.00 mm | none |  |
| MK-30-2 | MK-30-2.dxf | Aluminum 5052 H32 0.188 in. (48) | sheetMetal | True | 0 | 10.40 mm x 61.00 mm | warning: Narrow features (Your drawing contains 2 narrow or sharp areas. We can still cut your part, but narrow and sharp features may cause excessive heating, which can reduce edge quality or burn away the material in the area.); warning: Moderate risk of overheating (Some areas of your part have a moderate risk of overheating during the cut. This most commonly occurs in sharp or narrow features, and often causes the cut edge to blow out or produce excessive burr.) |  |


SendCutSend:

- MK-16-2: not priced: SendCutSend lists 5052 H32 Aluminum .187 as Unavailable for this part ('This material has issues')
- MK-29d: not priced: SendCutSend lists 6061 T6 Aluminum .250 as Unavailable for this part ('This material has issues')
- MK-30-2: not priced: SendCutSend lists 5052 H32 Aluminum .187 as Unavailable for this part ('This material has issues')

## Not priced, and why

OSH Cut (flat layers with no price):

| Part | State | Why |
|---|---|---|
| none | | every current flat layer has an OSH Cut price (MK-08b and MK-28b are priced per part but fail its DFM; see the set carts) |

SendCutSend (flat layers with no price):

| Part | State | Why |
|---|---|---|
| MK-16-2 | FT-0 | not priced: SendCutSend lists 5052 H32 Aluminum .187 as Unavailable for this part ('This material has issues') |
| MK-29d | FT-1T3 | not priced: SendCutSend lists 6061 T6 Aluminum .250 as Unavailable for this part ('This material has issues') |
| MK-30-2 | FT-1T3 | not priced: SendCutSend lists 5052 H32 Aluminum .187 as Unavailable for this part ('This material has issues') |

Machined pieces that stay machined: not priced at Xometry (e-mail gate, above); SendCutSend's CNC service priced the
6061 ones (section above), and the rest are listed there with the reason.

## Browser quotes from the lab network

The quotes request uploaded each part through the site's own file input in a headed browser on the lab network, and
recorded every option the site showed. Its rows in `quotes.csv` have a `source` of `browser on the lab Pi` or
`browser on the runner, through the lab Pi`.

### How they were read

- **The CubXL Pi, at first.** It was the only Pi 5 on the tailnet: the panel and HMI Pis were offline, and the room
  Pi is a Zero 2 W with 512 MB.
  - Chromium ran on its own virtual display, at nice 15 and with an out-of-memory score of 1000, so the deck camera
    kept the CPU. Its profile and the copied STEP and DXF files were in `/tmp`.
  - The Pi's bare display has no desktop portal, so Chromium's file dialog doesn't open. The files went into each
    site's file input through Playwright's file-chooser hook, still the Pi's browser reading the Pi's copies.
  - OSH Cut and SendCutSend's current-design parts were read this way, 03:05-03:56 UTC.
- **Then the runner, through the Pi.** At 04:00 Xometry's page pushed the 1 GB Pi into swap (load 16), and for about
  a minute it answered neither SSH nor ping.
  - It recovered without a reboot, and its two camera services stayed active. Its Chromium was then stopped.
  - From 04:10 the rest was read in headed Chrome on the runner, on a virtual display, with all of its traffic (DNS
    too, and WebRTC kept to the proxy) going through the Pi over an SSH SOCKS tunnel, so the sites still saw BYU's
    network. The Pi only relayed it.
  - **Use the runner for heavy sites.** The CubXL Pi can't host them.
- **Cleanup (04:36).** The Pi's files and browser profile were deleted and its virtual display stopped. Its deck
  camera services were active, at load 0.5.
- **The files:**
  - [`export_parts.py`](export_parts.py) writes one STEP and STL per piece, one body each, with the quantity from
    `fab/out/hours.csv`. That makes multi-body names such as "angle brackets (4)" a non-issue.
  - [`blanks.py`](blanks.py) writes [`dxf-blanks/`](dxf-blanks/), the through-profile of 17 plate pieces: the
    outline and through holes are cut, and the pockets, counterbores and taps are left to the shop.
  - The 7 sheet parts use `fab/out/dxf`. The flat layers use `flat/out/dxf` as the flat request froze them before
    04:00.

### OSH Cut in the browser: the current design, and the flat layers as DXF

OSH Cut prices a cart as a whole, so a part's price depends on what else is in it. The deck plate's blank was
$195.93 alone and $168.77 in the full cart. Lead times are cart-wide. These prices are cut only: no bends, taps or
countersinks were added.

| Current design: 24 files (7 sheet parts, 17 blanks) | 1 each | 2 each | FT-1's quantities | Ships |
|---|---:|---:|---:|---|
| Priority Rush | $1,503.08 | $2,591.44 | $1,656.21 | 2 business days (Dec 14) |
| Expedited | $1,399.43 | $2,412.70 | $1,542.01 | 3 business days (Dec 15) |
| Standard | $1,036.61 | $1,787.20 | $1,142.23 | 4 business days (Dec 16) |
| Standby | $597.14 | $1,108.36 | $658.69 | by Dec 30 or sooner |

FT-1's quantities are MK-09e ×3, MK-18b ×2, MK-19 ×3, MK-26 ×4 and one of each of the rest.

| Flat layers as DXF: 45 files | The flat request's quantities | 2 each | Ships |
|---|---:|---:|---|
| Priority Rush | $2,062.72 | $2,925.46 | 2 business days (Dec 14) |
| Expedited | $1,920.42 | $2,723.76 | 3 business days (Dec 15) |
| Standard | $1,422.58 | $2,017.56 | 4 business days (Dec 16) |

The flat-layer cart offered no Standby option. It is a cross-check on the API's set carts above, which also price
the taps, countersinks and bends. OSH Cut's 4 errors in it are bent layers uploaded flat (MK-08e, MK-12, MK-17b,
MK-28e).

**Design-check flags on the current design:**
- The ½ in. blanks of the deck plate (MK-01) and the nozzle (MK-27a) get an error for holes too small to cut in that
  thickness. Leave those holes out and drill them after.
- 14 other files get warnings for small holes or narrow features.
- OSH Cut's thinnest 304 is 0.036 in., and the current hopper walls are 0.031 in.
- OSH Cut has no 5/16 in. 6061, so MK-02a, MK-09e and MK-19 are priced at 3/8 in. there, and at 0.313 in. at
  SendCutSend.
- At 03:20, OSH Cut listed 6061 at 3/16 in. as "Expected Jan 11, 2027".

### SendCutSend in the browser

SendCutSend shows the price each at qty 1, 2 and 10, and an "arrives as soon as" date. Bending, tapping and
countersinking are greyed out for a DXF upload, so these prices are cut only.

| | 1 each | 2 each | FT-1's quantities | Arrives as soon as |
|---|---:|---:|---:|---|
| Current design, the same 24 files | $1,221.71 | $1,806.44 | at most $1,280.18 (the parts needed 3 or 4 times are at their qty-2 price) | Tue Dec 15 |
| 10 flat layers: the 304 hopper walls and the clamp plates | $50.19 | $77.78 | | Dec 15 (304), Dec 16 (5052, 6061) |

- **SendCutSend is cheaper on 16 of the 24** current-design parts, the small ones. OSH Cut is cheaper on the large
  ½ in. plates: the deck plate's blank is $168.77 there against $258.78, and MK-15a $110.23 against $195.41.
- **Materials it lacks:**
  - no 0.036 in. 304, so MK-12 is priced at 0.048 in.;
  - no 0.090 in. 6061 (the flat request's choice for the M2 clamp plates MK-08c-2 and MK-28c-2), so those are priced
    at 0.100 in.

### JLCCNC: 19 machined pieces

JLCCNC prices without an account. It quoted in 6061 with its defaults: bead blasting and natural anodize, ISO
2768-m.
- **Batch 1** is `fab`'s finished solids of MK-03, 04, 05, 07, 10c, 11a, 24, 25, 27a and 27c.
- **Batch 2** is the flat request's machined versions (`flat/out/step-machined`) of MK-02a, 06a, 15c, 19, 20c, 22b,
  27b, 29a and 29c.

| JLCCNC | Batch 1, 1 each | Batch 1, 2 each | Batch 2, 1 each | Both, 1 each |
|---|---:|---:|---:|---:|
| Expedited: build 3 days | $607.83 | $935.94 | $476.35 | $1,084.18 |
| Standard: build 6 days | $398.73 | $676.10 | $288.56 | $687.29 |
| Economic: build 11 days | $361.91 | $607.74 | $261.89 | $623.80 |
| UPS Express Saver, duties paid, 2-4 business days | $58.59 | $98.49 | $36.20 | $94.79 |

- **The prices can change.** JLCCNC says "Quotation will be completed in 2-4 hours", so a person reviews each quote.
  The parts are made in China.
- **Against SendCutSend CNC,** for the same shapes, JLCCNC costs a fifth to a tenth as much: MK-03 is $52.70 against
  $410.52, and MK-10c $82.56 against $715.28.
- **Two were priced in the wrong material.** MK-27b (2 mm PEEK) and MK-06a (304 tube) were priced in 6061 because the
  material wasn't changed. MK-05 and MK-11a are flat in the flat request.
- **MK-24's 112.2 × 51.2 R5 bore, 40 mm deep,** is wire EDM. Its $62.55 instant price probably leaves that out.
- **No price:** MK-10a (the tube in two halves) didn't appear in the list after upload, and the Macor standoffs weren't
  uploaded.
- **Tolerances:** the H7 bores, the 0/-0.025 sliding fits and the seal grooves are tighter than ISO 2768-m. Asking
  for ±0.02 mm, or adding a drawing, changes the price and the review.

### Sites that stopped before a price

- **Xometry** showed "Enter Your Email" (a business e-mail) after the upload, as it did for the flat request.
- **Protolabs'** quoting app redirects to its sign-in page.
- **Fictiv's** goes to a log-in page.
- Nothing was typed into any of them.

### Printing

The printed-parts request read Craftcloud (about 200 vendors) and JLC3DP for its 12 parts: 3,094 offers, in
[`../printed/quotes/`](../printed/quotes/). Its cheapest and fastest offer per part and material are copied into
`quotes.csv` as `printed` rows. They were not read again.
- **The four print parts** cost $3-27 from China in about 3 weeks, or $140-170 in 1-4 business days from a US vendor.
  The lab's H2D prints them the same day.
- **DMLS AlSi10Mg** for the gas parts is $60-84 a part, 7-17 business days after the order.
- **Xometry and Protolabs** stopped at the same forms as above.

### Not done

- **Taps, countersinks, bends and hardware in the browser carts:** not added, because the files went up as DXF. The
  flat request's API carts include them.
- **SendCutSend's lead-time options** and **OSH Cut's shipping:** both are behind the checkout forms.
- **JLCCNC:**
  - only 19 pieces were priced, all with the default finish;
  - PEEK and 304 weren't set;
  - MK-10a didn't load;
  - its review wasn't waited for.
- **Wire EDM** (MK-24) and **Macor:** no instant price anywhere.
