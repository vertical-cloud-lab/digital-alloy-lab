# Instant quotes for FT-1's flat parts (OSH Cut, SendCutSend; Xometry blocked)

Read on 2026-12-11 between 02:48 and 04:01 UTC by an automated session for #294, against the flat parts in
[`../flat/out/`](../flat/out/) (`flat_a.json`, `flat_b.json`, their DXF and STEP files) and, before those existed, the
eight sheet parts in [`../fab/out/dxf/`](../fab/out/dxf/). **No account was created or used, nothing was signed in to,
no personal data (name, e-mail, phone, address) was entered anywhere, nothing was ordered and no checkout was started.**
Uploading the parts' CAD to the quote sites was authorized (the repo's CAD is public).

Prices are instant quotes as each site showed them on 2026-12-11; they change with time, quantity and what else is in
an order. OSH Cut's API says its prices are valid until 2026-12-11 17:30 UTC.

## Files

| File | What |
|---|---|
| [`quotes.csv`](quotes.csv) | one row per part x quantity x option the site showed: price (total for that qty, before tax and shipping), unit price, lead time as stated, ship or delivery date (ISO date first, so `../flat/plan_flat.py` can read it), what is included (taps, countersinks, bends, finishing), DFM findings and blocks in `note`. `source` is `API` (OSH Cut) or `browser` |
| [`oshcut/`](oshcut/) | OSH Cut's API responses per part and per set cart (upload, part summary, recipes, DFM check, quotes), **redacted**: cart links, order and part GUIDs and part ids are replaced with `<redacted>` (an OSH Cut cart link opens the cart for anyone) |
| [`oshcut/dfm.md`](oshcut/dfm.md) | OSH Cut's DFM findings per part (also in each OSH Cut row's `note`) |
| [`screenshots/`](screenshots/) | `sendcutsend/<part>_q<qty>.png`: SendCutSend's configurator with the price panel for that part and quantity; `sendcutsend-cnc/`: its CNC configurator (machined pieces); `oshcut_cart_*.png`: OSH Cut's own cart page; `xometry_*.png` and `sendcutsend_*gate*.png`: where each site stopped. Page screenshots only: no URL bar, no cart links |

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
