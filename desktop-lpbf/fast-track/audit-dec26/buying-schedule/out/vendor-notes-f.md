<!-- A helper agent's notes for this audit (Dec 29, 2026), kept as written. Its table, with the audit's own second read of each recommended part, is out/in-stock-equals.csv. -->

# In-stock equals for six backordered AutomationDirect lines

Read on 2026-12-29 between 01:09 and 01:16 UTC. Read-only: no login, cart, checkout or form.
Rows are in `in-stock-equals.csv` (23 rows: the 6 listed parts re-read, 13 in-stock candidates,
2 spare-nut rows, 1 near miss that is not in stock, and 1 cord for the 600 V case).

## Recommendation for each line

**185, cord (H11131403-1, 20 ft).** Take AutomationDirect **H11131203-1**, the 12/3 cord the open PR
already wants: Helukabel SJOOW, 300 V, 12 AWG, 3 conductors, read "In Stock" at $2.04 a foot. The
minimum cut is 20 ft, so the line goes from $27.00 to $40.80. A second in-stock 12/3 is Southwire
SJEOOW-12-3BK-1 at $1.67 a foot (thermoplastic elastomer jacket, 300 V), but only 80 ft were on hand.
No 14/3 cord of any jacket type was in stock at AutomationDirect (SJOOW, SOOW, SEOOW and SJEOOW 14/3
all read "More expected 1/29/2027" in the listing-stock call).

**189, ferrules for 22 AWG wire (V30AE000006, which the page describes as a 20 AWG ferrule).**
AutomationDirect has no in-stock single-wire ferrule for 20 or 22 AWG, so this one goes to Digi-Key:
**Weidmüller 9025770000**, a true 22 AWG (0.34 mm²) insulated ferrule, turquoise, 8 mm pin, 188,374 in
stock, sold singly. If the same size as the listed part is wanted instead, Weidmüller 9019010000 is
20 AWG (0.5 mm²), white, 8 mm pin, 218,800 in stock.

**192, ferrules for 12 AWG (V30AE000055).** Also Digi-Key, on the same order as line 189:
**Weidmüller 9019190000**, 12 AWG (4 mm²), gray, insulated, 10 mm pin, 141,048 in stock. American
Electrical 11101040 is the same size and pin length (77,612 in stock) at a higher price, with no
tariff flag.

**193, M20 gland (BM-ENX-22-W, 2 packs).** Take AutomationDirect **BM-ENX-12-W**: the same Bimed
BM-EN gland in light gray instead of black (M20 x 1.5, polyamide, 6 to 12 mm, IP68, pack of 5), at
the same $4.50 a pack, "131 Available". Nothing else changes.

**194, M25 gland (BM-ENX-23-W, 1 pack).** Take AutomationDirect **BM-ENX-13-W**: the same gland in
light gray (M25 x 1.5, polyamide, 11 to 17 mm, IP68, pack of 5), same $5.75, but the page read
"2 Available", so it may sell out before Jan 4. The fallback is BMBCX-E3, nickel-plated brass with
the same thread, range and IP68, "28 Available", $28.50 a pack.

**260, signal tower (LR4-302WJNW-RYG).** Take AutomationDirect **LR4-302WJBW-RYG**, "13 Available" at
$150.00: the same Patlite LR4 tower (3 tiers red/amber/green, 40 mm, 24 VDC, base mount, IP65, 80 mm
body) with a buzzer and an optional flashing mode added. It costs $47.00 more and keeps the direct
mount. LR4-302LJNW-RYG ($124.00, "13 Available") has continuous light and no buzzer, but it is a
pole mount that ships with an L-bracket and is IP54, so the mounting plate would have to change.

## What I could not find or read

- **No in-stock single-wire ferrule for 20 AWG, 22 AWG or 12 AWG at AutomationDirect.** All 65 items
  in its insulated-ferrule category were read. The single-wire 20 AWG and 12 AWG ones are all
  backordered: V30AE000006 (1/26), V30AE000038 (white, "earliest 1/12/2027"), V30AE000055 (1/26),
  V30AE000056 (12 mm pin, 1/20). What is in stock in those gauges are twin-wire ferrules
  (V30AE001134, V30AE001145, V30AE001148) and a Weidmüller strip for one specific tool; none is an
  equal. Its wire-end-connector category (163 items) holds no 22 AWG ferrule and no ferrule kit; I
  did not search the rest of the site for a kit.
- **No black M20 or M25 polyamide gland with the same clamping range in stock.** The black
  strain-relief glands that are in stock (BMSPX-23-W, BMSPX-25-W) clamp 10 to 14 mm and 13 to 18 mm,
  so they do not cover the same cable.
- **Locknut.** The pages of the listed glands and of the gray ones use the same words, "Mounting
  hardware included", and none of them names a locknut; "What's in the Box" lists only the glands.
  I could not confirm from the page that a nut is in the pack. Matching light gray nuts are in stock
  (BML-12 M20, "185 Available"; BML-13 M25, "90 Available"; $2.00 for 5); the black ones (BML-22,
  BML-23) are backordered.
- **Digi-Key and Mouser stock is a number from their APIs, not page text.** The API gives no
  delivery date; both rows are in-stock parts that normally ship within days, which I did not verify
  against a checkout. The API flags a tariff charge on the Weidmüller parts without giving the
  amount, and I did not read either seller's shipping charge.
- **Digi-Key's "Length - Overall" for 9019190000 is 17 mm, while Mouser names the same part
  "H 4,0/18D".** The pin length (10 mm) is the number that matters and only Digi-Key gives it.
- I did not check the signal tower candidates against the mounting-plate drawing. I also could not
  check whether the lab's ferrule crimp tool takes a 0.34 mm² ferrule: the audit's line-check
  outputs name no crimp tool. If it starts at 0.5 mm², take the 20 AWG ferrule (9019010000) instead.

## Pack sizes and minimum lengths that change the cost

- **Cord:** cut to length in 1 ft steps from a 20 ft minimum. 20 ft of 12/3 is $40.80 against $27.00
  for 14/3 (+$13.80). The 12/3 cord is 0.43 in (10.9 mm) across against 0.365 in (9.3 mm): still
  inside the M20 gland's 6 to 12 mm range, with about 1 mm to spare, and just under the M25 gland's
  11 mm lower limit. Its conductors need the 12 AWG ferrules of line 192.
- **Cord voltage:** an earlier audit note says the list text reads 600 V. Both the listed 14/3 and
  the 12/3 are SJOOW, which is 300 V. No 600 V 12/3 or 14/3 was in stock; the nearest in-stock 600 V
  cord is H11161404-1 (SOOW 14/4, $2.02 a foot, $40.40 for 20 ft), with one spare conductor.
- **Ferrules:** AutomationDirect sells packs of 500 ($10.50 and $19.00). Digi-Key sells singly, so
  matching 500 pieces costs $41.13 (22 AWG) and $49.65 (12 AWG), about $61 more for the two lines.
  Buying 100 of each instead costs $9.22 and $11.13 ($20.35 together, against the list's $29.50
  for both), before Digi-Key's shipping and tariff charge.
  Mouser sells the same two parts only in 500s ($41.50 and $50.00).
- **Glands:** priced per pack of 5. The list's 2 packs of M20 are 10 glands and its 1 pack of M25 is
  5 glands; the gray packs cost the same.
- **AutomationDirect shipping note on the pages:** free 2-day delivery on orders over $49. The cord
  pages add "Freight shipping may be required based on ordered length."

## How each number was read

1. **AutomationDirect product pages** (stock text, description, price). Plain fetch with a cookie
   jar, of `https://www.automationdirect.com/pn/<PART>`, which redirects to the catalog page:
   `curl -sS -L -m 40 -c jar.txt -b jar.txt --compressed -A "<desktop Chrome user agent>" -H "Accept: text/html,application/xhtml+xml" -H "Accept-Language: en-US,en;q=0.9" -o OUT.html URL`.
   Stock text is the visible text after the shipping-policy paragraph ("N Available",
   "Backordered N more, earliest M/D/YYYY", or "In Stock" for cut-to-length cord); sku, price and
   availability come from the JSON-LD block. For cord the JSON-LD price is the 20 ft minimum
   ($40.80); the per-foot price is in the visible text ("$40.80 = 20.0 ft (minimum length) $2.04 / ft").
2. **AutomationDirect category lists** (to find siblings). The two calls the category page's own
   scripts make, as an anonymous visitor, with the `csrf-token` value from the category page sent as
   the `X-ADC-Csrf` header: `POST /ajax?` with `fctype=adc.falcon.search.SearchFormCtrl`,
   `cmd=GetSolrFacetedResults`, `solrQueryString=q=parent_nodeid:<node>&rows=500&start=0` (the item
   list with descriptions and prices), then `cmd=GetTriViewDynamicDataForItems` with
   `itemList=[{"itemCode": ..., "qtyRequested": 0}]` (on-hand quantity and backorder text). These
   were used to choose candidates and for the on-hand figures quoted in the "what differs" column;
   every candidate's stock text in the CSV was then read from its own product page.
3. **AutomationDirect's published product API**, `GET /rest/v1/products/<PART>` (described in the
   site's `/openapi.yaml`). Used as a cross-check on BM-ENX-12-W, BM-ENX-13-W, LR4-302WJBW-RYG and
   H11131203-1: all four returned `in_stock`, "Usually ships same day", and the same prices.
4. **Digi-Key and Mouser**: the audit's `dk_mouser_read.py` (`digikey`, `dkkeyword`, `mouser`), plus
   a small wrapper, `scripts/dk_params.py`, that reuses its token helper to also print Digi-Key's
   parameter list (pin length, color, insulation). Run with `python3 -B` so nothing was written
   under `/tmp/audit`.

No captcha or bot check appeared on any site. Saved pages are in `pages/`, scripts in `scripts/`,
API answers in `dk.jsonl`, `dkkw.jsonl`, `dk_params.jsonl` and `mouser.jsonl`.

## Small differences from the Dec 28 reads

V30AE000006 now reads "93 more" (94 on Dec 28) and V30AE000055 "94 more" (95 on Dec 28); the dates
and the other four lines read the same.
