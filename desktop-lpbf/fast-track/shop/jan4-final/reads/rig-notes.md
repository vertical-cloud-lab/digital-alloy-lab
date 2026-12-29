# Notes on the browser-rig reads (`rig.csv`)

Read on 2026-12-29, 21:56 to 22:23 UTC, by `read_rig.py` through the lab's browser rig (headed Chrome, traffic
leaving through AS6510 Brigham Young University). Product pages were opened and read; nothing was signed in to,
added to a cart, filled in or clicked. 184 lines were tried: **171 read, 13 not read**. A price was taken for 164
of them, under the rule `pages.csv` uses (the page is of the line's part and the price is within 30 % of the
list's); for the other 7 the stock cell says what the page showed.

| seller | read | not read |
|---|---:|---:|
| Bolt Depot | 52 | 0 |
| McMaster-Carr | 30 | 1 |
| Speedy Metals | 25 | 0 |
| MSC Industrial Supply | 17 | 0 |
| Fastenal | 14 | 0 |
| Uline | 8 | 0 |
| Edmund Optics | 5 | 0 |
| Thorlabs | 4 | 0 |
| PartsSource, Nail Gun Depot (Simpson), StepperOnline, L-com | 2 each | 0 |
| CanaKit, Conrad, DwyerOmega, Gems Sensors, Global Test Supply, Motion, Krackeler (Sigma-Aldrich), Winford | 1 each | 0 |
| Global Industrial | 0 | 3 |
| Parker, Amazon | 0 | 2 each |
| Zoro, Fisher Scientific, DirectMaterial, Boss Laser, weldingmart (Harris) | 0 | 1 each |

McMaster-Carr showed its prices on every part page without a login. Bolt Depot and Speedy Metals show no stock
text at all: each page is an order form with a price, which is all `rig.csv` can say for them.

## (a) Out of stock, backordered or a long lead

Most of these were already so on Dec 28 and still stand; the two McMaster-Carr gauges had no read before. The
equals were read today through the same rig.

- **L227, Edmund Optics 29-606** (ONLY IF; chamber window, NIR II coat): "Contact Us" in place of a stock count,
  so not in stock; $905.00, unchanged. No other NIR II window of this size was looked for. The list's two other
  windows are in stock: 29-605 (NIR I coat, $905.00, 1 in stock, line L020) and 17-561 (uncoated, $595.00, 11 in
  stock, line L021). They differ in coating, so they are not equals.
- **L303, DwyerOmega KMTXL-062U-6** (BUY, 2 needed): 1 in stock, "Additional stock ships in 4 weeks"; $80.22,
  unchanged. Near equal at DwyerOmega:
  [KMTSS-062U-6](https://www.dwyeromega.com/en-us/thermocouple-probes-with-lead-wire-molded-mini-transition/JMTSS/p/KMTSS-062U-6),
  $74.10 each, 5 in stock. It is the same probe with a 304 stainless sheath in place of the XL sheath, so check
  its temperature limit against the well block before swapping.
- **L379, Fastenal 0126709 (SSB3-2S rivet)** (BUY, 10 needed by Jan 28): "ships from the manufacturer within 63
  days"; $0.49 each, unchanged. Equals at McMaster-Carr, both "Delivers tomorrow":
  [97525A300](https://www.mcmaster.com/97525A300/), 18-8 stainless rivet and mandrel, 3/32 in., for 0.020 to
  0.125 in. material, $16.78 per pack of 100; or [97550A231](https://www.mcmaster.com/97550A231/), 316 stainless,
  3/32 in., for 0.032 to 0.125 in., $5.89 per pack of 10 (its mandrel material was not read).
- **A8-K5-tool, McMaster-Carr 23585A111** (ONLY IF; M3 x 0.5 6H plug gauge, needed Jan 8): "Delivers in 7 weeks";
  $162.85. Equals at MSC, read from its search page (not each part's page), both "In Stock":
  [16924961](https://www.mscdirect.com/product/details/16924961) (Emuge, double end, go/no-go, with handle),
  $154.08; [54334842](https://www.mscdirect.com/product/details/54334842) (SPI), $181.69.
- **A8-K6-tool, McMaster-Carr 23585A115** (ONLY IF; M4 x 0.7 6H plug gauge, needed Jan 8): "Delivers in 7 weeks";
  $144.43. Equals at MSC, read the same way, both "In Stock":
  [54334826](https://www.mscdirect.com/product/details/54334826) (SPI), $156.75;
  [10880003](https://www.mscdirect.com/product/details/10880003) (Emuge), $242.22.
- **L388, MSC 35101690** (Panduit MLT2S-CP stainless cable ties, 100 for $128.00; needed Jan 28): "Ships from
  Supplier", "Expected to ship within 3 Weeks". Ordered on Jan 4 it ships about Jan 25, which leaves no margin. No
  equal was read.
- **L223, Gems Sensors 173931** (needed Jan 25): "Lead time: 20 days", no stock count; $204.54, unchanged.
- **L230, Global Test Supply RMC-104**: "Availability 1 to 2 Weeks"; $180.54, unchanged.
- Shorter waits, for the record: Fastenal ships from the manufacturer within 7 days (L306), 6 days (L307, L380;
  4 days on Dec 28); MSC "Ships from Supplier" with no time (L094, L287) or within 3 business days (L176);
  McMaster-Carr 3190K809 (L173) "Delivers Monday"; PartsSource S-43 (L369) "Ship date provided after order
  confirmation"; Conrad (L401) 95 m in stock, "Dispatches on Fr, 8. Jan", and the site says it delivers within
  Europe.

## (b) Prices that moved more than 10 %, or that the page does not confirm

- **L321, McMaster-Carr 8360T12**: $45.58 each for 1 to 14 ($38.75 for 15 or more) against the list's $35.00:
  +30 %.
- **L028, McMaster-Carr 48925K314** (12 in. PVC pipe, 2 ft): $198.85 each against the list's $60.00.
- **L106, McMaster-Carr 93285A216**: $17.69 per pack of 5 against the list's $1.00 (the list priced one screw).
- **L092, Fastenal 33163**: the page sells a case of 13,000 for $2,892.50 ($0.22 each) against the list's $44.00.
  The same page lists SKU 1133163, a package of 100 for $22.25, "Local DC Inventory".
- **L401, Conrad 212021400**: € 0.92 a meter with VAT (item 212021400-1, sold by the meter) against the list's
  $0.45.
- **L045, Speedy Metals 1/4 in. 6061 plate**: the page has no 20 x 20 in. plate. It lists 12 x 12 in. ($59.51),
  12 x 18 in. ($76.51) and 12 x 24 in. ($89.26); the list's $75.00 is not confirmed.
- **L372, Speedy Metals 1/2 x 6 in. flat** (HOLD): $3.27 per inch on the page; the list's $45.00 is a lump sum
  with no length.

Unit price unchanged, but the page sells only a pack far larger than the line's quantity (the Dec 28 audit found
these; they still stand, and the stock cell now says so):

- **L176, MSC G1X2LG6** (2 needed): multiples of 120, $2,611.20 for the least order.
- **L175, MSC C1LG6** (2 needed): multiples of 6, $31.50 for the least order.
- **L377, Fastenal 0173224** (4 needed): a case of 12,500 for $5,610.00.
- **L305, Fastenal 0500498** (4 needed): a case of 600 for $1,596.00. The page's alternative, SKU 0543158 (2 in.
  stainless snap hook), is $6.71 each, "Available Inventory".
- **L306, Fastenal 44989** (6 ft needed): a spool of 1,500 ft for $3,120.00.

Smaller moves, taken into `rig.csv`: L268 MSC 126HBL-6-4 $6.64 to $7.06 (+6.3 %); L371 AtmosBag at Krackeler
$130.00 to $118.17 (-9.1 %); L149 THD37300H $65.00 to $65.98 (+1.5 %); L105 McMaster-Carr 6082A12 $8.00 to $7.87
(-1.6 %). Every other price read matches the list: all 52 at Bolt Depot, 23 of 25 at Speedy Metals, 16 of 17 at
MSC, 13 of 14 at Fastenal, and all at Uline (the price at the first quantity break), Edmund Optics and Thorlabs.

## (c) Dead links and links that are not a product page

- **L225 (Parker 2203P-4) and L226 (Parker 801-6)**: the link is Parker's site address, which answers 404 ("The
  link is broken or the page has been moved"). No price or stock read. For the tee (L225), an equal at
  McMaster-Carr: [50785K72](https://www.mcmaster.com/50785K72/), high-pressure brass tee, 1/4 NPTF female, $8.60
  each, "Delivers tomorrow". MSC's search finds nothing for 2203P-4, and its search for 801-6 lists other Parker
  push-on hose but not 801-6.
- **L331 (Harris 9103361)**: weldingmart.com's search gives 0 results for the number.
- **L097 (McMaster-Carr "AS568-031")**: the link opens the catalog filter for dash number 031, not one part; the
  line has no part number picked yet.
- **L157 (Boss Laser freight)**: the link is the shipping-policy page; there is no price to read.
- **L304 (Nail Gun Depot, THD37400H)**: read, and the price matches ($68.92), but the page's title names
  THD37134H while its SKU line names THD37400H. Check the cart shows the 3/8 x 4 in. anchor.

## (d) Sellers not read, and why

Each of these showed a block or a check on its first page, so the seller was stopped there: nothing was clicked
and no second route was tried. One screenshot of each is in `/tmp/rig-shots/` on the runner (not committed).

- **Global Industrial** (L339, L368, L102): HTTP 403 with an empty page.
- **Zoro** (L361): HTTP 403 with an empty page, as on Dec 28.
- **Fisher Scientific** (L015): "Error 403 - Request Blocked", which says the request "may resemble an automated
  bot".
- **DirectMaterial** (L145): "Access Denied" (HTTP 403).
- **Amazon** (L374, L375; both HOLD): the first page went to Amazon's checkpoint address and the second said
  "Continued access by an unauthorized AI agent violates Amazon's Conditions of Use", with a Continue button.
  The second page was opened before the reader recognized the first as a checkpoint (it now does). No screenshot
  was kept, because taking one would have meant opening Amazon a third time.

Not tried here:

- **Digi-Key** (A8-A41-PR-562, A8-A63-PR-506, A8-A52-PR-562, L252, L385): their links are searches for lines of
  several parts; Digi-Key is left to `read_dk_mouser.py`.
- Of the 17 "recheck" lines: L178 and L211 are dropped lines, L234 (Pexco) was read today by `read_pages.py` (the
  site quotes on request, no price), and L376 (Amazon coupler) has no link or ASIN. The other 13 are in `rig.csv`:
  ten read (L159, L161, L174, L245, L284, L285, L305, L362, L372, L380) and three not (L225, L226, L361). L245
  (StepperOnline CM-20) now has a page: "In Stock", $1.55 per meter.
