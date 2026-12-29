## The retry's reads and checks (Dec 29, from 02:20 UTC)

The first run of this audit stopped at 02:10 UTC on Dec 29, when its allowance ran out. A retry, run by a
different model, picked up from its last commit (`93a4b383`). It changed no rating and not the readiness line.
This file stores what the retry read and checked. Section 12 of the README says what follows from it.

### 1. Branch heads, read 02:25 UTC

Each PR's head was the commit the task names: 294 `499a3a4`, 506 `2837a3a`, 500 `7fdcf98`, 556 `6b4855a`,
510 `bda5bdc`, 505 `59cf1d8`, 504 `cf54bf0`, 562 `85ab455`, 517 `4395741`, 498 `fe653cc`, 508 `c7437d4`, 511
`cc3a034`, 649 `24ce205`. PR 653 (`study/scan-controller-rev-a1`) was at `43c39a4`, the commit the report already
names.

### 2. Every script rerun, 02:22 to 02:27 UTC

Each of the 17 analysis scripts in `checks/` was run again into a scratch copy of this folder outside the
checkout. That is every script but the API reader, `dk_mouser_read.py`, whose reads are dated and cannot repeat.
The order and arguments were those in each script's header. Every output was then compared with the stored file.

| output | script | same bytes as stored |
|---|---|---|
| `open-pr-lines.csv` | `open_pr_lines.py` | yes |
| `merge-estimate.md`, `merge-estimate.json` | `merge_estimate.py` | yes |
| `line-check.md`, `line-check.csv` | `line_check.py` | yes |
| `no-vendor-sellers.md` | `no_vendor_sellers.py` | yes |
| `budget.md` | `budget_check.py` | yes |
| `list-vs-bom.md` | `list_vs_bom.py` | yes |
| `lead-check.md` | `lead_check.py` | yes |
| `orderable.md` | `orderable.py` | yes |
| `path-lines.md` | `path_lines.py` | yes |
| `shipping-estimate.md` | `shipping_estimate.py` | yes |
| `schedule.md`, `schedule.json` | `schedule_model.py` | yes |
| `sample-line.md` | `sample_line.py` | yes |
| `jan4-changes-audit8.csv` (154 rows) | `proposed_changes.py`, with the two optional inputs | yes |
| `schedule-mc.md` (2,000 draws, seed 667, 39 s) | `schedule_mc.py` | yes |
| `people-check.md` | `people_check.py` | yes |
| `people-mc.md` (2,000 draws, 3 min) | `people_mc.py` | yes |
| `merge-test.md` | `merge_test.py` | yes, once its first argument is a checkout of PR 294's head. Given a checkout of `main`, which has no `fast-track/` folder, it stops with a file-not-found error. |

That shows only that the stored files are what the scripts give. It does not show that the scripts are right.
Two hand checks of the scripts follow.

### 3. Two figures computed by hand, not by the scripts

- **The list's total.** Read straight from `shop/out/jan4.csv` at `499a3a4`: 384 lines with priority 1 to 4,
  $25,571.41. The list's own summary gives $25,571.46. The 39 lines with no vendor carry the text "(vendor to
  choose)", not an empty cell.
- **The cap as the list has it.** The ledger's rows marked bought, rounded to $100: $8,500. Add the Wiegmann box
  (estimate) $850, the list $25,571, the two HDR-150-15 $75 and round 6 $580. That gives $35,576, $576 over the
  cap. `budget.md` gives $35,577; the dollar between them is rounding. The ledger's three rows not marked bought (the canceled board,
  the backordered Saginaw box and the pending pair of 15 V supplies) are left out, as `budget.md` leaves them out.

### 4. B15 checked again, 02:30 UTC

`python3 scripts/vendor_api.py digikey TC-T-NPT-U-72`, run from `main`, raised `HTTP Error 401: Unauthorized` at
the token request. `scripts/vendor_api.py mouser HDR-150-15` answered normally: 38 in stock, $37.60, "132 Days".
The two stored Digi-Key values have no leading or trailing space and no line break. Each does contain a
character that is not a letter or a digit, so `.strip()` alone would not fix them. Store them again. No value
was printed.

### 5. Sterling's two comments on PR 294 of Dec 28 (23:28 and 23:52 UTC)

Both were posted after this audit's cold pass began. The report had not read them. Only the parts that bear on
FT-1's buying:

- **Chamber window (L8b):** Edmund has been asked for #29-606's lead time and for in-stock alternatives ("20-159,
  or a 100 mm window with a YAG-BBAR or 1064 nm V-coat"). It has sent only an auto-reply. So B16's "ask
  Edmund" had been done. The report's table, which goes by the repo's record, said it had not.
- **O2 analyzer (G5) and its sample pump (G8):** the maker answered about the replacement sensor, the PMP-24 pump
  and a factory calibration. The lab's answers (target O2, sample pressure) are drafted and not sent. The
  comment does not summarize the maker's answer because of a confidentiality notice, and neither does this file.
  This is B18's pump question, now with the maker.
- **Chiller (L10):** Cloudray's CW-6000DN is ruled out (16.3 A, not in stock). The list's line 156 already allows
  the CW-6000 only as a DH or DI of 10.2 A or less ("a DN draws 17.4 A"), so nothing on the list changes. Boss's
  answer on which CW-6000 SKU 400019 is still has no record.
- **Beam dump (L9):** the two fallbacks to the Kentek are being declined. The Kentek is in the ledger as shipped,
  so nothing changes.
- The rest is for later machines (the laser backups, SCANLAB, the argon loop, FT-1V's chamber, PR 266's
  feedthroughs, and buying a machine instead). The comment itself says "None of this changes FT-1's order list".

### 6. Edmund's Ø100 mm windows, read from the runner 02:29 to 02:31 UTC

Each page's own inventory label ("N In Stock", or "Contact Us" where the count goes) and its list price at
quantity 1 to 5:

| stock number | window | coat and its specification (the page's own) | stock text | price |
|---|---|---|---|---|
| #29-606 (line 227) | Ø100 x 5 mm fused silica, λ/10 | NIR II: R_abs ≤1.0 % at 800-1550 nm, R_avg ≤0.7 % at 750-1550 nm | "Contact Us" | $905.00 |
| #29-605 (line 20) | Ø100 x 5 mm fused silica, λ/10 | NIR I: R_avg ≤0.5 % at 600-1050 nm | "1 In Stock" | $905.00 |
| #17-561 (line 21) | Ø100 x 5 mm fused silica, λ/10 | uncoated | "11 In Stock" | $595.00 |
| **#29-608** (not on the list) | Ø100 x 5.00 ±0.10 mm fused silica, λ/10, parallelism <10 arcsec, clear aperture 90 mm | **YAG-BBAR: R_abs <0.25 % at 532 nm and at 1064 nm, R_avg <1.0 % at 500-1100 nm**; damage threshold by design 5 J/cm² at 532 nm, 10 ns | **"5 In Stock"** | **$920.00** |
| #29-631 (not on the list) | Ø100 x 8 mm fused silica, λ/1 | YAG-BBAR | "1 In Stock" | $635.00 |
| #29-591 (not on the list) | Ø100 x 6 mm N-BK7, λ/4 | YAG-BBAR | "Contact Us" | $625.00 |
| #20-159 (Sterling's alternative) | Ø100 x 2 mm fused silica, λ/4 | uncoated | "Contact Us" | $455.00 |

#29-608 has the same diameter, thickness, flatness, clear aperture and parallelism as #29-606 (the specification
rows of both pages). Of the coats in stock, its band is the only one that contains the laser's 1070 nm: it is
6 nm from its 1064 nm point and inside its 500-1100 nm band. NIR I ends at 1050 nm. The damage figure on all
three coated pages is for 10 ns pulses, which says little about a CW beam. The optics audit should confirm the
coat at 1070 nm under CW power before it is bought.

URLs (all `https://www.edmundoptics.com/p/...`): `100mm-dia-5mm-thick-yag-bbar-10-fused-silica-window/55528/`,
`100mm-dia-5mm-thick-nir-ii-10-fused-silica-window/55525/`, `100mm-dia-5mm-thick-nir-i-10-fused-silica-window/55526/`,
`100mm-dia-5mm-thick-uncoated-lambda10-fused-silica-window/45482/`,
`100mm-dia-8mm-thick-yag-bbar-1-fused-silica-window/55523/`,
`100mm-dia-6mm-thick-yag-bbar-coated-4-n-bk7-window/55507/`,
`100mm-dia-2mm-thick-uncoatedlambda4-fused-silica-window/47746/`.

Second read, 02:51 UTC, of the two pages that decide B16, through two paths: the product page again, and
Edmund's search for the stock number (`/search/?criteria=29-608`), which redirects to the same product page.
The block beside the stock number (`<div id="snpn-div">`) and the first price after it:

| stock number | read | stock text | price |
|---|---|---|---|
| #29-608 | 02:31, product page | "5 In Stock" | $920.00 |
| #29-608 | 02:51, product page | "5 In Stock" | $920.00 |
| #29-608 | 02:51, search for "29-608" | "5 In Stock" | $920.00 |
| #29-606 | 02:31, product page | "Contact Us" | $905.00 |
| #29-606 | 02:51, product page | "Contact Us" | $905.00 |

Nothing changed between the reads. The coat rows of #29-608 (YAG-BBAR, 500 to 1100 nm) read the same.

### 7. The few-left parts and the backordered lines, read again 02:34 to 02:40 UTC

**Through the APIs, 02:34:27 to 02:35:08 UTC** (`out/dk-retry-recheck.jsonl`, `out/mouser-retry-recheck.jsonl`,
`checks/dk_mouser_read.py`, the same 18 Digi-Key and 8 Mouser parts as the 02:08 UTC read). Stock, price, lead
and status are the same on every part except one connector count: Phoenix 1757019 went from 56,724 to 56,714. So:

- the power check's type T thermocouple is still at 3 at Digi-Key ($102.73), and its type K twin at 26;
- the key switch's substitute XB5AG21 is at 24 at Digi-Key and 27 at Mouser;
- the head's HDR-150-15 is at 19 at Digi-Key and 38 at Mouser;
- the listed IDEC key switch, E-stop and station boxes are still at zero, with 27 weeks at Digi-Key.

**AutomationDirect's pages, 02:39:35 to 02:39:56 UTC**, fetched from the runner. A plain fetch now loops through
the site's sign-in redirect, and a fetch that keeps the site's cookies gets the page. Each page's own stock text
and structured-data flag:

| list line | part | the page's stock text | price | flag | against 00:55 UTC |
|---|---|---|---|---|---|
| 317 | CWBS12-33-30C03 (K1, K2) | "Backordered 180 more, earliest 1/29/2027" | $120.00 | BackOrder | the same |
| (equal for 317) | CWBS18-33-30C03, 18 A | "34 Available" | $137.00 | InStock | the same |
| (equal for 317) | CWBS9-33-30C03, 9 A | "50 Available" | $108.00 | InStock | the same |
| 260 | LR4-302WJNW-RYG | "Backordered 53 more, earliest 1/19/2027" | $103.00 | BackOrder | the same |
| 185 | H11131403-1, 14/3 cord | "Backordered More available 1/29/2027" | $1.35 a foot | BackOrder | the same |
| (equal for 185) | H11131203-1, 12/3 cord | "In Stock" | $2.04 a foot | InStock | the same as 01:19 UTC |
| 193 | BM-ENX-22-W | "Backordered 918 more, earliest 1/20/2027" | $4.50 | BackOrder | the same |
| (equal for 193) | BM-ENX-12-W | "131 Available" | $4.50 | InStock | the same as 01:19 UTC |
| 194 | BM-ENX-23-W | "Backordered 413 more, earliest 1/20/2027" | $5.75 | BackOrder | the same |
| (equal for 194) | BM-ENX-13-W | "2 Available" | $5.75 | InStock | the same as 01:19 UTC |
| 189 | V30AE000006 | "Backordered 93 more, earliest 1/26/2027" | $10.50 | BackOrder | the same |
| 192 | V30AE000055 | "Backordered 94 more, earliest 1/26/2027" | $19.00 | BackOrder | the same |
| 123 | DN-LA100 | "Backordered 77 more, earliest 1/15/2027" | $66.00 | BackOrder | the same |
| 124 | DN-G10-10 | "Backordered 105 more, delayed until 12/30/2026" | $46.00 | BackOrder | the same |

Nothing moved in the 1 h 45 min since the first run's second read.

### 8. The station's IDEC parts on the aggregator (Findchips), read 02:40 to 02:41 UTC

This is the same aggregator the first run used on Dec 28 (`out/vendor-notes-a.md`), so it is not a second source.
It shows that the figures have not moved, and it adds the 5-hole box that PR 506 picks. Each row gives the
distributor's stock column and its price at quantity 1:

| part | distributors with stock | at zero or no count |
|---|---|---|
| FB3W-413Z, the listed 4-hole box (line 246) | RS 23 at $54.61 (the same as Dec 28 22:42 UTC) | Sager 0; Newark (no count) |
| FB3W-512Z, PR 506's 5-hole box | RS 19 at $57.59; Electro Sonic 14 at $49.34 | Sager 0; Newark (no count) |
| XW1E-BV403M-R, the listed E-stop (line 254) | Electro Sonic 10 at $79.29 | TME 0 (RFQ), Sager 0 (four variants); Newark (no count) |
| HW1K-2PB11, the listed key switch (line 252) | none | Sager 0 at $153.57, and its keyed variants; Newark lists the keyed variants (no count) |

RS's and Electro Sonic's own pages were not read. RS refused the runner and the rig on Dec 28. Buy from the
distributor's page on the day and confirm the count there (B1).

### 9. Does any vendor's order pass the card's $3,500 after this audit's changes? (02:50 UTC)

The report checked the $3,500 limit only on the list as committed. There the largest order is AutomationDirect at
$2,919.60. An order over $3,500 has to become a purchase order, which takes 5 to 15 office days
(`shop/byu_orders.py`), and splitting it is not allowed. This audit's changes move lines between vendors: the
ferrules go to Digi-Key, the 18 A contactors replace the 12 A pair, and the open PRs' adds come in. So the same
question was asked of the trial merge.

How: `checks/merge_test.py` was copied outside the checkout, and two lines were added that dump the merged list's
per-vendor sums and the builder's own `over_3500` field. It was run on PR 294's head with
`out/jan4-changes-audit8.csv`.

| vendor | lines to buy, merged | merged | committed |
|---|---:|---:|---:|
| AutomationDirect | 48 | $3,116.54 | $2,919.60 |
| Digi-Key | 45 | $2,920.16 | $1,388.80 |
| 80/20 Inc. | 15 | $1,549.80 | $1,549.80 |
| Brennan Industries | 7 | $1,287.24 | $1,072.64 |
| McMaster-Carr | 28 | $1,226.92 | $847.32 |

The builder's own check, `over_3500`, comes out empty. ME Orders' lines carry no sales tax, since BYU's exemption
covers them (`budget-35k/README.md`), so no order on the list becomes a purchase order. But AutomationDirect is left
with about $380 of room, before any shipping charge. Two things could push it over: a larger swap than the one in
the change file (B2's brass M25 glands, if the 2 gray ones are gone, are $28.50 each), and any of the PRs' adds
that the change file does not carry. When the list is rebuilt, run the builder's `over_3500` check before it goes
to the office. The trial merge's 19 rows that need a hand edit are not AutomationDirect lines, so the
AutomationDirect sum is not double-counted. The Digi-Key sum may include up to eight of them.

### 10. The build powder's seller, read again 02:47 UTC (B4)

These are the three AlSi10Mg pages at Additive Plus that the first run read at 23:12 UTC on Dec 28. The text is the
page's own:

| page | price for 10 kg | the page's flag | stock text |
|---|---|---|---|
| "AlSi10Mg Aluminum Powder for LPBF, $83/kg" (the one PR 517 names) | $830 | InStock | "In stock", "Order today → ships by Dec 30" |
| "CNPC AlSi10Mg Aluminum Powder 20–63 µm, $41/kg" | $410 | BackOrder | "Made to order" |
| "AlSi10Mg Aluminum Powder for 3D Printing" (A-Powder) | $380 | BackOrder | "Made to order" |

Nothing has changed. The powder itself is not what holds B4. The hold is EHS's answer on where 22 lb of it may be
kept.

### 11. The items Sterling's note lists as not bought, read again 02:47 UTC

| item (Sterling's note) | list line | the page's own text and flag, 02:47 UTC | price |
|---|---|---|---|
| the two 15 V scan-head supplies | 11 (HDR-150-15) | Digi-Key 19, Mouser 38 (the API read of section 7, 02:34 UTC) | $37.60 each |
| chiller, CW-6000 (the pick, if Boss confirms a DH or DI) | 156 | Boss Laser: schema.org InStock, product JSON `available: true`; no count shown | $1,395.00 |
| chiller, CW-5200 (the list's alternative) | 14 | Boss Laser: schema.org InStock, product JSON `available: true`; no count shown | $747.00 |
| laser cord, L6-20P to C13 (held until Facilities answers) | 22 | L-com: "Available to Ship 71" | (not shown in the page text read) |
| 80/20 frame: 30-3030 and 45-4545 profile | 79, 82 | 8020.net: schema.org InStock (no count) | per inch, as the list has it |
| laser eyewear, LG1 | 212 | not read again: Thorlabs's page is a script-only shell from the runner. The first run read its storefront data at 22:40 UTC on Dec 28: 140 in stock | $217.47 |

All five are in stock at the vendor the list names. What holds them is not stock. The cord waits on Facilities'
receptacle type (B7), and the chiller waits on Boss's answer about SKU 400019 and on the cap decision (B9). The
supplies are B8's decision between the HDR pair and the linear unit. The Boss pages also carry the words "Sold out"
in their page text, but the structured data for the product says in stock. The first run read the same.
