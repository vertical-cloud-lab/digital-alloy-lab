# Agent A notes: vendor-page reads for the FT-1 order list

All reads were made on Mon 2026-12-28 between 22:26Z and 22:58Z. Times below are UTC. Nothing was ordered,
added to a cart, logged in to, or requested from a vendor. Every row is in `results.csv` (115 of 115 lines).

How the pages were read, and what that means for trust:

- **The runner's address is in Canada.** Shopify stores (Boss Laser, Esco, eletechsup, LulzBot, SustainableSupply)
  were read with the store's own US market selected (`?country=US`); Digilent with its US Dollar currency selected.
  Amazon and Bambu Lab only served Canadian views, so their USD prices are blank.
- **AutomationDirect:** each product page plus the vendor's own public products API (`/rest/v1/products/<id>`,
  advertised in the site's `openapi.yaml`). Page price and API price agreed on every line.
- **Thorlabs:** the item pages are JavaScript. The numbers come from the storefront data endpoint those pages load
  (`https://www.thorlabs.com/graphql`), read with an anonymous visitor cookie and no login.
- **Uline and Global Industrial** refused the runner (session error; DataDome bot check). Their figures are from
  search-engine summaries of their pages: prices only, no stock or lead text. Treat them as unconfirmed.
- **dwyeromega.com (403), gemssensors.com (429), fishersci.com (403), sigmaaldrich.com (no answer),
  omc-stepperonline.com (browser-check stub)** were not readable. Nothing was done to get around any check.

## Q1. Thorlabs LG1

- Item page: https://www.thorlabs.com/item/LG1 (data from https://www.thorlabs.com/graphql), read 22:40Z.
- **Price $217.47** each (list and actual price the same). Item status "Active".
- **Stock: 140** at fulfillment center "THO - USD" (the US center). Other centers: IND 46, UK0 46, MUC 46, SWE 46,
  PRC 8, BRA 0, JPN 0. The page's own ship-date wording was **not read** (it is rendered by JavaScript); the stock
  count is the evidence that it can ship from US stock.
- Title: "Laser Safety Glasses, Light Green Lenses, 59% Visible Light Transmission, Universal Style".
- **OD and EN 207 marking.** Thorlabs spec sheet 6352-S01, Rev L, dated November 15, 2023, read 22:52Z from the
  document link in the LG1 item's storefront data:
  https://thin01mstroc282prod.dxcloud.episerver.net/globalassets/items/l/lg/lg1/lg1/6352-s01.pdf?v=0406095544
  Its table rows, verbatim:
  - Optical Density: "190 – 400 nm 5+", "808 – 840 nm 4+", ">840 – 950 nm 5+", **">950 – 1080 nm 7+"**,
    ">1080 – 1090 nm 5+".
  - LB-Rating: "190 – 315 nm D LB8", "190 – 315 nm IR LB4", "190 – 315 nm M LB6Y", ">315 – 425 nm DIRM LB5",
    "790 - <808 nm DIRM LB3", "808 – 840 nm DIRM LB4", ">840 – 950 nm DIRM LB5", **">950 – 1080 nm D LB6"**,
    **">950 – 1080 nm IRM LB7"**, ">1080 – 1090 nm DIRM LB5 S".
  - Luminous transmittance 59%. The sheet says the glasses are "CE certified and ANSI Z136 compliant" and that the
    ratings "are indelibly printed on the laser safety lenses".
  - So for 1064 to 1080 nm: **OD 7+, EN 207 D LB6 and IRM LB7**. The 7+ band ends at 1080 nm exactly; from just
    above 1080 nm to 1090 nm it is OD 5+ and DIRM LB5 S. A fiber laser whose line sits at 1080 nm with any
    upward tolerance is at the edge of the band.
- The item's second document (6352-CE1, read 22:52Z, same host, `.../lg1/lg1/6352-ce1.pdf?v=0407060254`) is an EU
  Declaration of Conformity from NoIR Laser Company for "LaserShield" filter model YG3 in CE-certified frames,
  standards "EN 207:2009 + AC:2011 EN 207:2012 EN 207:2017", issued 28 July 2021. It names the filter by NoIR's
  model, not as LG1; the tie to LG1 is that Thorlabs attaches it to that item.
- **LG1A** (Comfort Style): $217.47, Active, 13 at THO. **LG1B** (Sport Style): $217.47, Active, 10 at THO.
  Same lens family by title ("Light Green Lenses, 59% Visible Light Transmission"); their own spec sheets were not
  opened.
- Not verified: the table as displayed on the web page itself, and the photo of the lens marking.

## Q2. Boss Laser chillers (read 22:28Z)

- **CW-6000, SKU 400019:**
  https://shop.bosslaser.com/products/cw-6000-active-cooling-water-chiller-1?country=US
  - **$1,395.00 USD** (the same page shows 2,033.00 CAD to a Canadian visitor). Matches the list.
  - Stock: schema.org "InStock", product data `available: true`, "Add to cart" present. No quantity, no lead time
    and no ship date on the page.
  - Spec lines, verbatim: "WATT COOLING CAPACITY;3000", "Water Tank Capacity;15 LITERS",
    "Power Supply;110-240VAC AND 50/60 HZ", "Dimensions;26.0"H X 18.5"W X 35.0"D", "Weight w/ water;125 LBS.",
    "Warranty;1 Year".
  - **Voltage is not pinned down.** The page gives a range for the product family, not the version in the box, and
    names no S&A model suffix. Whether SKU 400019 ships as 110 V 60 Hz is not confirmed by the page.
  - Shipping: "Taxes, discounts and shipping calculated at checkout". No freight amount, no freight class, no
    liftgate text. The store's shipping-policy page (https://shop.bosslaser.com/policies/shipping-policy) has an
    empty body. The list's $250 freight line (157) could not be checked without starting a checkout, which was not
    done.
- **CW-5200 110v, SKU 400018:**
  https://shop.bosslaser.com/products/cw-5200-active-cooling-water-chiller-110v?country=US
  - **$747.00 USD** (1,089.00 CAD view). Matches the list. `available: true`; no stock text, quantity or lead time.
  - Title "CW-5200 Active Cooling Water Chiller - 110v (SKU: 400018)". The spec block lists only "Warranty;1 Year":
    no frequency, no cooling capacity, no model suffix. A separate 220v listing (SKU 400070) exists, so the 110v
    title is the only voltage evidence.
- Boss's own pages were readable, so no other seller was read.

## Q3. IDEC

us.idec.com / idec.com, read 22:42Z to 22:44Z. Every page carries schema.org "InStock", but the quantity sits behind
a "Check Availability" button that was not pressed, so **IDEC's own stock count is not read**. IDEC's prices are
about 5% above the four list prices; the site links a tariff pricing notice.

| Part | IDEC price | List | URL |
|---|---|---|---|
| FB3W-413Z | $54.87 | (not one of my lines) | https://us.idec.com/idec-us/en/USD/Switches-and-Pushbuttons/Control-Stations/FB-Series/p/FB3W-413Z |
| HW1K-2PB11 (line 252) | $247.52 | $235.61 | https://us.idec.com/idec-us/en/USD/Switches-and-Pushbuttons/Pushbuttons-and-Pilot-Lights/HW-22mm-Heavy-Duty/p/HW1K-2PB11 |
| XW1E-BV403M-R (line 254) | $83.47 | $79.46 | https://www.idec.com/en-us/switches-indicator-lights/switches-pushbuttons/emergency-stop-switches/xw-22mm-estop/xw1e-bv403m-r |
| HW1P-1FQD-R-24V (line 253) | $33.86 | $32.24 | https://us.idec.com/idec-us/en/USD/Switches-and-Pushbuttons/Pushbuttons-and-Pilot-Lights/HW-22mm-Heavy-Duty/p/HW1P-1FQD-R-24V |
| HW1B-M1F10-S (line 251) | $20.44 | $19.47 | https://us.idec.com/idec-us/en/USD/Switches-and-Pushbuttons/Pushbuttons-and-Pilot-Lights/HW-22mm-Heavy-Duty/p/HW1B-M1F10-S |

Other US distributors for the three zero-stock parts:

- **FB3W-413Z: RS (us.rs-online.com), 23 in stock at $54.61.** Source is the Findchips aggregator
  (https://www.findchips.com/search/FB3W-413Z, 22:42Z); RS's own page
  (https://us.rs-online.com/product/idec-corporation/fb3w-413z/70172964/) returned 403, so the count is not
  confirmed on RS's page. Elsewhere: Master Electronics 0 in stock, 9 weeks, $47.29, "can ship 3/1/27"
  (https://www.masterelectronics.com/en/keywordsearch?text=FB3W-413Z, 22:44Z); Standard Electric $43.78 but out of
  stock (22:35Z); Sager 0; Newark (Canadian storefront) 0.
- **HW1K-2PB11: none found with stock.** Master Electronics "In Stock: 0", 13 weeks, $147.71
  (https://www.masterelectronics.com/en/keywordsearch?text=HW1K-2PB11, 22:44Z); Sager 0 at $153.57 and Newark 0
  (https://www.findchips.com/search/HW1K-2PB11, 22:42Z). RSP Supply lists only the -504 variant, marked
  "MANUFACTURER DELAY CALL FOR LEAD TIME" and "MUST ORDER A MINIMUM OF $210 FROM IDEC FOR PRODUCT TO SHIP"
  (https://rspsupply.com/p-541104-idec-hw1k-2pb11-504-22mm-2-pos-key-switch-1no1nc.aspx, 22:38Z). Note the gap
  between distributor prices (about $148 to $154) and IDEC's own $247.52.
- **XW1E-BV403M-R: Master Electronics, "In Stock: 2", "Can Ship immediately", $82.70**
  (https://www.masterelectronics.com/en/keywordsearch?text=XW1E-BV403M-R, 22:44Z). Also Electro Sonic 10
  (aggregator, https://www.findchips.com/search/XW1E-BV403M-R, 22:42Z) and Onlinecomponents 17 at $80.13 (an
  undated search snippet; its page returned 403).
- For reference, the two parts that are in stock elsewhere (Findchips, 22:42Z): HW1P-1FQD-R-24V at RS 80 ($27.69)
  and Newark 571; HW1B-M1F10-S at RS 81 ($15.03) and Newark 21.

## Q4. AutomationDirect (read 22:26Z to 22:27Z)

47 lines in my file are AutomationDirect (the brief said 46). Every price equals the list except **line 382
(DW-AS-624-M8-001): $23.50 against $20.00**. URL pattern: `https://www.automationdirect.com/pn/<part number>`.

**Backordered lines (9), with the page's date and the list's need-by date:**

| Line | Part | Page text | Need by | Read |
|---|---|---|---|---|
| 123 | DN-LA100 | "Backordered", 77 more, earliest 1/15/2027 | 1/14 | late |
| 124 | DN-G10-10 | "Backordered", 105 more, delayed until 12/30/2026 | 1/14 | clears before the Jan 4 ordering day if the date holds |
| 185 | H11131403-1 | "Backordered", more available 1/29/2027 | 1/19 | late |
| 189 | V30AE000006 | "Backordered", 94 more, earliest 1/26/2027 | 1/19 | late |
| 192 | V30AE000055 | "Backordered", 95 more, earliest 1/26/2027 | 1/19 | late |
| 193 | BM-ENX-22-W | "Backordered", 918 more, earliest 1/20/2027 | 1/19 | late by a day plus transit |
| 194 | BM-ENX-23-W | "Backordered", 413 more, earliest 1/20/2027 | 1/19 | late by a day plus transit |
| 260 | LR4-302WJNW-RYG | "Backordered", 53 more, earliest 1/19/2027 | 1/22 | tight |
| 317 | CWBS12-33-30C03 | "Backordered", 180 more, earliest 1/29/2027 | 1/27 | late |

Eight of the nine would still be backordered on Jan 4, each more than 5 working days out.

**Low stock against the list quantity:** 316 SL4848-VR-D, "2 Available" for a list quantity of 2. 276 BMSPX-25-W,
"8 Available".

**Cable lines** (all orderable in 1 ft increments above the minimum):

| Line | Part | Per foot | Minimum cut | Stock |
|---|---|---|---|---|
| 4 | Q8508-1 | $0.76 | 30 ft = $22.80 | In Stock |
| 25 | A3092012-1 | $3.84 | 20 ft = $76.80 | In Stock |
| 185 | H11131403-1 | $1.35 | 20 ft = $27.00 | Backordered, more available 1/29/2027 |
| 256 | A3092004-1 | $1.89 | 20 ft = $37.80 | In Stock |
| 257 | H62023-1 | $1.19 | 20 ft = $23.80 | In Stock |
| 258 | L602012-1 | $3.56 | 20 ft = $71.20 | In Stock |
| 314 | THMWK-UL-20-1S-F-1 | $1.59 | 50 ft = $79.50 | In Stock |

**Right-part remarks:** 185 page says SJOOW 300 V, the list text says 600 V (unclear). 189 V30AE000006 is 20 AWG
(the row wanted 22 AWG). 295 V70SV004001 is PVC-insulated, 20-18 AWG (the row wanted non-insulated). 381
DW-AS-623-M8-001 is N.O. only. 186 P-4 is a 65 ft natural-color coil. 193, 194, 195, 276 are priced per pack of 5.

**Holiday schedule** (site banner on every product page, 22:27Z): "AutomationDirect and our Direct Ship partners
will be closed on Thursday, December 31st and Friday, January 1st to celebrate the New Year. Normal shipping
policies are in effect for Wednesday orders". No closure is stated for Jan 4 to Jan 8.

**Free shipping threshold:** the cable pages say "Free 2-day shipping available for orders greater than $49.
Freight shipping may be required based on ordered length." The site also says "ADC offers free freight delivery in
the USA". No other threshold was read.

All 47 lines:

| Line | Part | List | Read | Unit | Stock text | Lead text | Right part | Read |
|---|---|---|---|---|---|---|---|---|
| 4 | Q8508-1 | 22.80 | 22.80 | $0.76/ft; minimum cut 30 ft ($22.80), then 1 ft increments (30-5000 ft) | In Stock Orderable in 1 ft increments from 30ft to 5000ft | Usually ships same day | yes | 22:27Z |
| 25 | A3092012-1 | 3.84 | 3.84 | $3.84/ft; minimum cut 20 ft ($76.80), 1 ft increments (20-2500 ft); list qty 20… | In Stock Orderable in 1 ft increments from 20ft to 2500ft | Usually ships same day | yes | 22:27Z |
| 120 | DN-EB35 | 79.00 | 79.00 | package of 50 | 576 Available | Usually ships same day | yes | 22:27Z |
| 121 | DN-R35HS1 | 71.00 | 71.00 | package of 10 x 1 m | 132 Available | Usually ships same day | yes | 22:27Z |
| 122 | DN-R35S1 | 42.50 | 42.50 | package of 10 x 1 m | 553 Available | Usually ships same day | yes | 22:27Z |
| 123 | DN-LA100 | 66.00 | 66.00 | package of 500 (1-100, 5 of each) | Backordered | Backordered 77 more, earliest 1/15/2027 | yes | 22:27Z |
| 124 | DN-G10-10 | 46.00 | 46.00 | package of 10 | Backordered | Backordered 105 more, delayed until 12/30/2026 | yes | 22:27Z |
| 125 | DN-T12-A | 75.00 | 75.00 | package of 100 | 172 Available | Usually ships same day | yes | 22:27Z |
| 182 | C6A-STPBL-S7 | 19.50 | 19.50 | each | 192 Available | Usually ships same day | yes | 22:27Z |
| 183 | FAZ-C20-2-NA | 79.00 | 79.00 | each | 117 Available | Usually ships same day | yes | 22:27Z |
| 184 | FAZ-C6-1-NA-SP | 40.00 | 40.00 | each | 42 Available | Usually ships same day | yes | 22:27Z |
| 185 | H11131403-1 | 27.00 | 27.00 | $1.35/ft; minimum cut 20 ft ($27.00), 1 ft increments (20-1000 ft) | Backordered | Backordered More available 1/29/2027 Orderable in 1 ft incr… | unclear | 22:27Z |
| 186 | P-4 | 45.00 | 45.00 | one 65 ft coil | 27 Available | Usually ships same day | yes | 22:27Z |
| 187 | SCE-24H2408LP | 472.00 | 472.00 | each (standard item; a built-to-order custom version is offered at $511.00 + se… | Standard Item: 18 Available | Usually ships same day | yes | 22:27Z |
| 188 | SCE-24P24 | 91.00 | 91.00 | each | 248 Available | Usually ships same day | yes | 22:27Z |
| 189 | V30AE000006 | 10.50 | 10.50 | package of 500 | Backordered | Backordered 94 more, earliest 1/26/2027 | yes | 22:27Z |
| 190 | V30AE000009 | 10.50 | 10.50 | package of 500 | 101 Available | Usually ships same day | yes | 22:27Z |
| 191 | V30AE000052 | 13.00 | 13.00 | package of 500 | 82 Available | Usually ships same day | yes | 22:27Z |
| 192 | V30AE000055 | 19.00 | 19.00 | package of 500 | Backordered | Backordered 95 more, earliest 1/26/2027 | yes | 22:27Z |
| 193 | BM-ENX-22-W | 4.50 | 4.50 | price is for a package of 5 glands; list qty 2 = 10 glands | Backordered | Backordered 918 more, earliest 1/20/2027 | yes | 22:27Z |
| 194 | BM-ENX-23-W | 5.75 | 5.75 | price is for a package of 5 glands | Backordered | Backordered 413 more, earliest 1/20/2027 | yes | 22:27Z |
| 195 | BMSPX-21-W | 6.25 | 6.25 | price is for a package of 5 glands; list qty 2 = 10 glands | 29 Available | Usually ships same day | yes | 22:27Z |
| 196 | PLD-CAS-WT-1 | 29.00 | 29.00 | package of 1 dispenser (numbers 0-9, one of each) | 18 Available | Usually ships same day | yes | 22:27Z |
| 197 | DN-24J2Y | 33.00 | 33.00 | package of 5 (24-pole, push-in, orange) | 469 Available | Usually ships same day | yes | 22:27Z |
| 198 | DN-EC1210 | 51.00 | 51.00 | package of 100 | 40 Available | Usually ships same day | yes | 22:27Z |
| 199 | V70RK004012 | 21.00 | 21.00 | package of 100 | 71 Available | Usually ships same day | yes | 22:27Z |
| 200 | L-8-18-0-C | 15.50 | 15.50 | package of 100 | 196 Available | Usually ships same day | yes | 22:27Z |
| 201 | G25-SL60-4CB | 22.00 | 22.00 | each | 40 Available | Usually ships same day | yes | 22:27Z |
| 255 | SCE-DLSBB | 28.00 | 28.00 | each | 25 Available | Usually ships same day | yes | 22:27Z |
| 256 | A3092004-1 | 37.80 | 37.80 | $1.89/ft; minimum cut 20 ft ($37.80), 1 ft increments (20-5000 ft) | In Stock Orderable in 1 ft increments from 20ft to 5000ft | Usually ships same day | yes | 22:27Z |
| 257 | H62023-1 | 23.80 | 23.80 | $1.19/ft; minimum cut 20 ft ($23.80), 1 ft increments (20-1000 ft) | In Stock Orderable in 1 ft increments from 20ft to 1000ft | Usually ships same day | yes | 22:27Z |
| 258 | L602012-1 | 71.20 | 71.20 | $3.56/ft; minimum cut 20 ft ($71.20), 1 ft increments (20-2500 ft) | In Stock Orderable in 1 ft increments from 20ft to 2500ft | Usually ships same day | yes | 22:27Z |
| 259 | ECX1651 | 3.25 | 3.25 | each | 2368 Available | Usually ships same day | yes | 22:27Z |
| 260 | LR4-302WJNW-RYG | 103.00 | 103.00 | each | Backordered | Backordered 53 more, earliest 1/19/2027 | yes | 22:27Z |
| 266 | MS10M-14N-B | 15.00 | 15.00 | package of 5 | 16 Available | Usually ships same day | yes | 22:27Z |
| 276 | BMSPX-25-W | 15.50 | 15.50 | price is for a package of 5 glands | 8 Available | Usually ships same day | yes | 22:27Z |
| 293 | S301YH16V8BD7 | 89.00 | 89.00 | each | 22 Available | Usually ships same day | yes | 22:27Z |
| 294 | 106-10090 | 14.00 | 14.00 | package of 10 four-foot sticks | 19 Available | Usually ships same day | yes | 22:27Z |
| 295 | V70SV004001 | 20.00 | 20.00 | package of 100 | 44 Available | Usually ships same day | yes | 22:27Z |
| 314 | THMWK-UL-20-1S-F-1 | 79.50 | 79.50 | $1.59/ft; minimum cut 50 ft ($79.50), 1 ft increments (50-5000 ft) | In Stock Orderable in 1 ft increments from 50ft to 5000ft | Usually ships same day | yes | 22:27Z |
| 315 | FAZ-C10-1-NA-SP | 40.00 | 40.00 | each | 354 Available | Usually ships same day | yes | 22:27Z |
| 316 | SL4848-VR-D | 143.00 | 143.00 | each | 2 Available | Usually ships same day | yes | 22:27Z |
| 317 | CWBS12-33-30C03 | 120.00 | 120.00 | each | Backordered | Backordered 180 more, earliest 1/29/2027 | yes | 22:27Z |
| 381 | DW-AS-623-M8-001 | 23.50 | 23.50 | each | 127 Available | Usually ships same day | yes | 22:27Z |
| 382 | DW-AS-624-M8-001 | 20.00 | 23.50 | each | 53 Available | Usually ships same day | yes | 22:27Z |
| 383 | CD08-0A-020-A1 | 12.50 | 12.50 | each | 645 Available | Usually ships same day | yes | 22:27Z |
| 400 | 7000-08101-0310500 | 15.00 | 15.00 | each | 78 Available | Usually ships same day | yes | 22:27Z |

## Q5. Edmund Optics and Esco Optics

| Line | Part | Price | Stock text | URL | Read |
|---|---|---|---|---|---|
| 227 | Edmund #29-606 | $905.00 (1-5); 6-25 $720.00 | **"Contact Us"** in the stock column, no count and no ship date | https://www.edmundoptics.com/p/100mm-dia-5mm-thick-nir-ii-10-fused-silica-window/55525/ | 22:26Z |
| 20 | Edmund #29-605 | $905.00 (1-5); 6-25 $720.00 | "1 In Stock" | https://www.edmundoptics.com/p/100mm-dia-5mm-thick-nir-i-10-fused-silica-window/55526/ | 22:28Z |
| 21 | Edmund #17-561 | $595.00 (1-5); 6-25 $475.00 | "11 In Stock" | https://www.edmundoptics.com/p/100mm-dia-5mm-thick-uncoated-lambda10-fused-silica-window/45482/ | 22:28Z |
| 267 | Edmund #21-027 | $145.00 (1-5); 6-25 $116.00 | "3 In Stock" | https://www.edmundoptics.com/p/60mm-dia-x--12-fl-1064nm-v-coat-uv-plano-concave-lens/47630/ | 22:28Z |
| 19 | Edmund #21-029 | $150.00 (1-5); 6-25 $120.00 | "1 In Stock" | https://www.edmundoptics.com/p/90mm-dia-x--135-fl-1064nm-v-coat-uv-plano-concave-lens/47632/ | 22:28Z |
| 228 | Esco P140040 | $122.49 | variant `available: true`, no quantity, no lead time | https://escooptics.com/products/windows-commercial-quality-circular-s1-uv-grade-fused-silica?country=US | 22:32Z |

All six prices equal the list. #29-606 (NIR II) is the one without a stock count. #29-605 and #21-029 show one
piece each. Esco P140040 is the 101.60 mm diameter by 1.0 mm variant of "Commercial Quality Windows, Circular,
S1-UV Grade Fused Silica". No holiday notice was found on either site's pages.

## Q6. Safety and facility items

- **JMAC OX-6** (line 308), https://www.jmac.com/Macurco_OX_6_p/macurco-ox-6.htm, 22:32Z: $553.50 "+ Free
  Shipping", "Limited Stock" with no quantity and no lead time.
- **Global Industrial 606987BL** (line 102): globalindustrial.com is behind a DataDome bot check, so the page was
  **not read**. A search summary of the page gives $769.00 and the title "72 x 36 Maple Square Edge Work Bench -
  Adjustable Height - 1-3/4" Top" (22:44Z). Zoro's listing of the same part describes a complete bench with legs
  and hardware, 31-3/4 to 43-3/4 in top height, at $978.99 plus an $80 surcharge. A second search summary
  (22:57Z) says Global Industrial's listing shows shipping within 1 business day and a height range of 30-1/16 to
  41-15/16 in; a direct read at 22:58Z again returned 403. **Freight, lead time and "includes legs" on Global
  Industrial's own page are not verified.**
- **Global Industrial KNL2RBRGL** (line 339): $129.95 from a search summary (size L page), 22:46Z. No stock text.
- **Global Industrial 08496** (line 368): no Global Industrial page for Justrite 08496 was found. Justrite lists it
  at $58.00 and TestEquity at $53.45 to $57.56 (search summaries). Price left blank.
- **Uline** (uline.com returns a session error to the runner; all from search summaries, 22:36Z to 22:41Z, no
  stock text): 272 S-19918 $41 per carton of 4 (list $43); 273 H-3402 $215; 274 H-3435 "$18 to $20", minimum 2
  (blank in the results); 320 H-10677 $67; 395 S-9643L no price found; 396 S-20030GR $15, minimum 3; 397 H-2509
  $17, minimum 2; 398 S-7342 $156 per carton of 34; 399 S-13387L $18 per pair. **Minimums matter:** H-3435, H-2509
  and S-20030GR cannot be bought singly.
- **Safety Emporium 09450** (line 342), https://www.safetyemporium.com/09450, 22:31Z: $484.25 per 50 lb pail of
  Ansul Met-L-X; "Normal availability: 1-3 business days"; a fixed shipping charge of $20 per container (ground,
  lower 48 states); shipping weight 54 lb. **No hazmat fee or hazmat text on the page.** No freight text.
- **Safety Emporium 09449** (line 341), https://www.safetyemporium.com/09449, 22:31Z: $21.00; "Normal
  availability: 1-2 business days".
- **PartsSource S-43** (line 369), https://www.partssource.com/parts/ampco-safety-tools/s43, 22:37Z: $262.22
  displayed (the page's embedded data also carries 247.39); availability true.
- **PartsSource S-91** (line 370), https://www.partssource.com/parts/ampco-safety-tools/s91, 22:37Z: $125.13
  displayed (embedded data also carries 110.44); availability true, lead time 0 days.
- **SustainableSupply D-50** (line 360),
  https://www.sustainablesupply.com/products/ampco-hand-held-dust-pan-9-in-w-12-in-l-d-50-c1897729?country=US,
  22:33Z: $211.66, **"Sold out"** (schema.org OutOfStock, `available: false`), beside "Usually Ships in 5 Business
  Days".
- **DENIOS M320076W** (line 327), https://www.denios-us.com/products/M320076, 22:38Z: $107.00, "Freight charges
  apply" (amount not shown). No stock count read.
- **Sigma Z530212** (line 371): sigmaaldrich.com did not answer. Krackeler Scientific
  (https://krackeler.com/catalog/sigma/ALDRICH/Z530212, 22:38Z) lists it at $118.17 against the list's $130.00,
  with a "New Year Price Updates" notice saying prices may be corrected on order. Sigma's own price and stock are
  not verified.
- **SafetySign J6100-DF** (line 394), https://www.safetysign.com/products/6209/warning-hot-surface-label, 22:35Z
  and 22:48Z: $20.03 per package of 5. The page text has "0 In Stock" and "Special freight arrangements are
  necessary." next to the Add to Cart button with no size selected; two sizes are listed. Whether that is a real
  zero or the unselected default is not verified.

## Q7. Electronics and motion

- **Digilent MCC 134** (line 166),
  https://digilent.com/shop/mcc-134-thermocouple-measurement-daq-hat-for-raspberry-pi/, 22:39Z: $153.00 USD,
  schema.org InStock. **Digilent no longer sells direct:** the page says "Purchase from one of our distributors
  listed below:" and the site banner says "As of July 1, Digilent products will be delivered through our global
  distributor network". The order has to go to a distributor.
- **Digilent MCC 128** (line 165),
  https://digilent.com/shop/mcc-118-128-voltage-measurement-daq-hat-for-raspberry-pi/, 22:42Z: a combined MCC
  118/128 page priced "$102.00 - $199.00"; $199.00 is the top of the range and matches the list. The page prints
  only the default SKU 6069-410-000, so the tie between $199.00 and 6069-410-001 is unclear. Same distributor note.
- **CanaKit PI5-4GB** (line 144), https://www.canakit.com/raspberry-pi-5-4gb.html, 22:26Z: $110.00, "In Stock",
  board only.
- **PiShop** (22:35Z): SKU 174 (line 148) $21.95, IN STOCK,
  https://www.pishop.us/product/sanddisk-extreme-microsd-card-32-gb-class-10-blank/; IoT Power Relay v2 (line 179)
  $46.75, IN STOCK, https://www.pishop.us/product/iot-power-relay-version-2/.
- **Winford DINP07-PI01M** (line 151), https://www.winford.com/products/dinp07-pi01.php, 22:43Z: $13.88, "All of
  the above items are normally stocked." **Winford is closed Dec 30 to Jan 3** (see Q8).
- **TRC Electronics** (22:28Z): DDR-30G-12 (line 103) $35.36,
  https://www.trcelectronics.com/View/Mean-Well/DDR-30G-12.shtml; HDR-60-5 (line 150) $26.78,
  https://www.trcelectronics.com/View/Mean-Well/HDR-60-5.shtml. Both "in stock, ready to ship", same-day shipping.
- **Master Electronics HDR-150-15** (line 11), https://www.masterelectronics.com/en/keywordsearch?text=HDR-150-15,
  22:36Z: $37.60, "IN STOCK: 165", "Can Ship immediately", "Factory Lead-Time 19 Weeks can ship 5/10/27". The page
  text also carried end-of-life sentences that appeared on every Master page read, so they look like template text;
  not verified. Cross-check at 22:53Z: Findchips shows the part in stock at TME (136), Electro Sonic (266) and
  RS (4).
- **L-com PPA00017-6FT** (line 22), https://www.l-com.com/nema-l6-20p-c13-power-cord-15a-250v-6ft-ppa00017-6ft,
  22:35Z: $31.79, "Available to Ship 71". **NEMA L6-20P locking plug to IEC C13, 14 gauge, SJT, 6 ft, 15 A 250 V.**
  One sentence in the page body says "L5-20P", which contradicts the title and the spec table.
- **L-com CSMN25MM-10** (line 12),
  https://www.l-com.com/d-sub-deluxe-molded-d-sub-cable-db25-male-male-100-ft, 22:42Z: **$47.59 against the list's
  $30.79**, "Available to Ship 475". DB25 male to male, 10 ft, 26 AWG, straight through.
- **Omega TC-T-NPT-U-72** (line 224) and **KMTXL-062U-6** (line 303): dwyeromega.com returned 403 (22:42Z and
  22:48Z), so **Omega's price and stock are not read**. Distributors only (Findchips, 22:42Z): TC-T-NPT-U-72 at RS
  $125.71 with 0 in stock, list $50.00; KMTXL-062U-6 at RS $114.55 with 0 in stock, list $45.00; other resellers
  quote $58.50 to $96.56. Both list prices look low, but that is not confirmed on Omega's page.
- **Gems 173931** (line 223): gemssensors.com returned 429 (22:42Z and 22:48Z). RS lists two part numbers, 173931
  at $201.76 and 173931-C at $122.06, both 0 in stock (https://www.findchips.com/search/173931). The list's $120
  is close to the -C part, so which part the line means is unclear.
- **LulzBot KT-CP0013** (line 281), https://buy.lulzbot.com/products/24v-50w-heater-cartridge-215mm?country=US,
  22:38Z: $20.00, `available: true`; quantity on hand not shown, and the list quantity is 15.
- **StepperOnline 1-CL42T-S05-V41** (line 244): the site returned a browser-check stub. A search summary of its
  page gives $48.86 at quantity 1 and about 10,000 in stock (22:36Z). Not confirmed on the page.
- **StepperOnline CM-20** (line 245): no listing found. Not verified.
- **Amazon** (22:31Z, Canadian-delivery view, so no USD price): B0HTY299W6 (line 374) exists, CAD 94.75 plus
  CAD 7.26 delivery, "In stock. Usually ships within 4 to 5 days."; the ASIN opens on the variation "Only SFU1204,
  200mm", whose package is "1 x SFU1204", so whether it is the whole kit the line expects is unclear. B0D54KNM78
  (line 375) exists, CAD 33.05, "Only 4 left in stock - order soon." Line 376 (coupler) has no ASIN to open.
- Also read: Zaber PTB2 $5.00 and X-USBDC $46.00, "Lead Time: 1-5 Days"; eletechsup 24DIA16_R $17.99 (list
  $20.00); Waveshare USB TO RS485 $12.99; Penn Tool 2109 indicator $249.95 (sold as 2109A-10 while the spec table
  says "Order No 2109S-10", so unclear); Solutions Direct SCE-16EL1208SSLP $694.24, "Availability: In Stock".

## Q8. Closures and non-shipping days stated, Dec 28, 2026 to Jan 8, 2027

- **AutomationDirect:** closed Thu Dec 31 and Fri Jan 1 (banner quoted in Q4).
- **Winford Engineering** (home page, 22:43Z): "Due to Christmas, New Year, and taking inventory, Winford
  Engineering will be closed Dec 24-28, open Dec 29, closed Dec 30-Jan 3, and reopen Monday Jan 4 and on."
- **Zaber** (product pages, 22:28Z): "We will be closed Dec 25, Dec 28, and Jan 1 and have limited service from
  Dec 24 — Jan 1. During this time order confirmations and responses to inquiries may be delayed." The banner also
  says lead times may be longer until Jan 4, 2027.
- **L-com** (22:35Z): "Our offices will be closed Friday, January 1, in observance of New Year's Day."
- **DENIOS** (22:38Z): "Our offices will be closed December 24–25 and January 1. Responses and shipments may be
  slightly delayed around the holidays."
- **Solutions Direct** (22:42Z): "We'll be closed for Christmas from 12/24-12/25 and again for New Years from
  12/31-1/1. Orders placed then, will be processed the following business day."
- **No notice found** on the pages saved from Thorlabs (data only), Edmund, Esco, Boss Laser, IDEC, TRC, CanaKit,
  PiShop, Safety Emporium, JMAC, PartsSource, SustainableSupply, LulzBot, Digilent, Master, Penn Tool, Waveshare,
  eletechsup. That is absence on the pages read, not a statement that they are open.
- **Not read at all** for notices: Uline, Global Industrial, Omega, Gems, Fisher, Sigma, StepperOnline.
- No vendor read states a closure between Jan 4 and Jan 8, 2027.

## What could not be verified

- Any Uline or Global Industrial page (prices are search summaries; no stock, lead or freight text).
- Global Industrial 606987BL freight, lead time and whether its price includes the legs, on its own page.
- Omega, Gems, Fisher, Sigma and StepperOnline pages; Bambu Lab's US price; Amazon USD prices.
- IDEC's own stock counts (behind a button), and RS's 23 pieces of FB3W-413Z on RS's own page.
- The Boss CW-6000 voltage version shipped under SKU 400019, and any Boss freight amount.
- Thorlabs ship-date wording and the lens-marking photo.
- Whether SafetySign's "0 In Stock" and Master's end-of-life sentences are live text.
- Lines with no part number: 178 (Phoenix UM 72 set), 211 (enclosure kit), 376 (coupler), 49 (PC filament color).

## All other lines (not AutomationDirect)

| Line | Vendor | Part | List | Read | Stock text | Lead text | Right part | Source | URL | Read |
|---|---|---|---|---|---|---|---|---|---|---|
| 7 | Zaber | PTB2 | 5.00 | 5.00 |  | Lead Time: 1-5 Days; banner: lead times may be longer than advertised… | yes | vendor page | https://www.zaber.com/products/accessories/PTB2 | 22:28Z |
| 8 | Zaber | X-USBDC | 46.00 | 46.00 |  | Lead Time: 1-5 Days; same holiday banner (closed Dec 25, Dec 28, Jan… | yes | vendor page | https://www.zaber.com/products/accessories/X-USBDC | 22:28Z |
| 10 | Penn Tool | Mitutoyo 2109S-10 | 249.95 | 249.95 | schema.org InStock; 'Current Stock:' field blank | none stated | unclear | vendor page | https://www.penntoolco.com/2109-10/ | 22:37Z |
| 11 | Master Electronics | HDR-150-15 | 37.60 | 37.60 | IN STOCK: 165 | Can Ship immediately; Factory Lead-Time 19 Weeks can ship 5/10/27 | yes | vendor page | https://www.masterelectronics.com/en/keywordsearch?text=HDR-150-15 | 22:36Z |
| 12 | L-com | CSMN25MM-10 | 30.79 | 47.59 | Available to Ship 475 |  | yes | vendor page | https://www.l-com.com/d-sub-deluxe-molded-d-sub-cable-db25-male-male-100-ft | 22:42Z |
| 13 | eletechsup | 24DIA16_R | 20.00 | 17.99 | variant available=true | none stated | yes | vendor page | https://www.eletechsup.com/products/24dia16-6-5-25v-16-ch-di-npn-digital-plc-io-expanded-3000vdc-photoelectronic-iso?country=US | 22:33Z |
| 14 | Boss Laser (S&A / TEYU deal… | CW-5200 110V (SKU 400018) | 747.00 | 747.00 | no stock text on the page; product JSON available=true, inventory tracked | none stated | yes | vendor page | https://shop.bosslaser.com/products/cw-5200-active-cooling-water-chiller-110v?country=US | 22:28Z |
| 15 | Fisher Scientific | Opti Temp OptiShield II | 120.00 | (blank) |  |  | unclear | not readable: fishersci.com refused the request (403) and t… | https://www.fishersci.com/shop/products/optishield-ii-corrosion-1-gall/NC1379094 | 22:46Z |
| 16 | Waveshare | USB TO RS485 (SKU 17286) | 12.99 | 12.99 | schema.org InStock | none stated | yes | vendor page | https://www.waveshare.com/usb-to-rs485.htm | 22:31Z |
| 18 | Solutions Direct (Saginaw) | SCE-16EL1208SSLP | 694.24 | 694.24 | Availability: In Stock |  | yes | vendor page | https://www.solutionsdirectonline.com/saginaw-control-engineering-16x12x8-304-stainless-steel-wall-mount-electrical-enclosure-sce-16el1208sslp | 22:42Z |
| 19 | Edmund Optics | 21-029 | 150.00 | 150.00 | 1 In Stock |  | yes | vendor page | https://www.edmundoptics.com/p/90mm-dia-x--135-fl-1064nm-v-coat-uv-plano-concave-lens/47632/ | 22:28Z |
| 20 | Edmund Optics | 29-605 | 905.00 | 905.00 | 1 In Stock |  | yes | vendor page | https://www.edmundoptics.com/p/100mm-dia-5mm-thick-nir-i-10-fused-silica-window/55526/ | 22:28Z |
| 21 | Edmund Optics | 17-561 | 595.00 | 595.00 | 11 In Stock |  | yes | vendor page | https://www.edmundoptics.com/p/100mm-dia-5mm-thick-uncoated-lambda10-fused-silica-window/45482/ | 22:28Z |
| 22 | L-com | PPA00017-6FT | 31.79 | 31.79 | Available to Ship 71 |  | yes | vendor page | https://www.l-com.com/nema-l6-20p-c13-power-cord-15a-250v-6ft-ppa00017-6ft | 22:35Z |
| 49 | Bambu Lab | PC filament (color variant no… | 23.99 | (blank) | Canadian store: schema.org InStock for some color variants, OutOfStock for others |  | unclear | not readable: the US store redirects to the Canadian store… | https://us.store.bambulab.com/products/pc-filament | 22:45Z |
| 98 | Thorlabs | 353NDPK | 90.58 | 90.58 | item status Active; inStockQuantity 100 at 'THO - USD' | page ship-date wording not read | yes | vendor page (the storefront data the JavaScript page loads… | https://www.thorlabs.com/item/353NDPK | 22:40Z |
| 102 | Global Industrial | 606987BL | 769.00 | 769.00 | not in the snippet | second search summary: ships within 1 business day (not confirmed on the page) | yes | vendor page via search snippet | https://www.globalindustrial.com/p/72-x-36-maple-square-edge-work-bench-adjustable-height-1-3-4-top | 22:44Z |
| 103 | TRC Electronics | DDR-30G-12 | 35.36 | 35.36 | in stock, ready to ship (schema.org InStock) | Same Day Shipping (page title) | yes | vendor page | https://www.trcelectronics.com/View/Mean-Well/DDR-30G-12.shtml | 22:28Z |
| 144 | CanaKit | PI5-4GB | 110.00 | 110.00 | In Stock |  | yes | vendor page | https://www.canakit.com/raspberry-pi-5-4gb.html | 22:26Z |
| 148 | PiShop.us | PiShop SKU 174 | 21.95 | 21.95 | IN STOCK (schema.org InStock) |  | yes | vendor page | https://www.pishop.us/product/sanddisk-extreme-microsd-card-32-gb-class-10-blank/ | 22:35Z |
| 150 | TRC Electronics | HDR-60-5 | 26.78 | 26.78 | in stock, ready to ship (schema.org InStock) | Same Day Shipping (page title) | yes | vendor page | https://www.trcelectronics.com/View/Mean-Well/HDR-60-5.shtml | 22:28Z |
| 151 | Winford Engineering | DINP07-PI01M | 13.88 | 13.88 | All of the above items are normally stocked. |  | yes | vendor page | https://www.winford.com/products/dinp07-pi01.php | 22:43Z |
| 156 | Boss Laser (S&A / TEYU deal… | CW-6000 (SKU 400019) | 1395.00 | 1395.00 | schema.org InStock; product JSON available=true; no stock text or quantity on the page | none stated | unclear | vendor page | https://shop.bosslaser.com/products/cw-6000-active-cooling-water-chiller-1?country=US | 22:28Z |
| 157 | Boss Laser (S&A / TEYU deal… |  | 250.00 | (blank) |  |  | unclear | not readable: freight is only calculated at checkout | https://shop.bosslaser.com/policies/shipping-policy | 22:28Z |
| 165 | Digilent | 6069-410-001 | 199.00 | 199.00 | schema.org InStock | page says 'Purchase from one of our distributors listed below:'; bann… | unclear | vendor page | https://digilent.com/shop/mcc-118-128-voltage-measurement-daq-hat-for-raspberry-pi/ | 22:42Z |
| 166 | Digilent | 6069-410-002 | 153.00 | 153.00 | schema.org InStock | page says 'Purchase from one of our distributors listed below:' and t… | yes | vendor page | https://digilent.com/shop/mcc-134-thermocouple-measurement-daq-hat-for-raspberry-pi/ | 22:39Z |
| 178 | Phoenix Contact |  | 20.00 | (blank) |  |  | unclear | not readable: no part number on the line | https://www.phoenixcontact.com/en-ch/products/lateral-element-um-72-sefe-l-2959340 | 22:46Z |
| 179 | PiShop.us | Digital Loggers IoT Power Rel… | 46.75 | 46.75 | IN STOCK (schema.org InStock) |  | yes | vendor page | https://www.pishop.us/product/iot-power-relay-version-2/ | 22:35Z |
| 181 | Thorlabs | MC-5 | 12.48 | 12.48 | item status Active; inStockQuantity 136 at 'THO - USD' | page ship-date wording not read | yes | vendor page (the storefront data the JavaScript page loads… | https://www.thorlabs.com/item/MC-5 | 22:40Z |
| 211 | Newark (Hammond, LAPP, Harw… | 1590D + hardware (control/sca… | 97.93 | (blank) |  |  | unclear | not readable: composite estimate, no single vendor page | https://www.findchips.com/search/1590D | 22:45Z |
| 212 | Thorlabs | LG1 | 217.47 | 217.47 | item status Active; storefront data shows inStockQuantity 140 at fulfillment center 'THO… | page ship-date wording not read (JavaScript page) | yes | vendor page (the storefront data the JavaScript page loads… | https://www.thorlabs.com/item/LG1 | 22:40Z |
| 223 | Gems Sensors | 173931 | 120.00 | (blank) | RS: 0 in stock (aggregator) |  | unclear | not readable: gemssensors.com returned 429; other distribut… | https://www.findchips.com/search/173931 | 22:42Z |
| 224 | Omega Engineering (DwyerOme… | TC-T-NPT-U-72 | 50.00 | (blank) | RS: 0; Newark (Canadian storefront): 14 (aggregator) |  | yes | not readable: dwyeromega.com returned 403; other distributo… | https://www.findchips.com/search/TC-T-NPT-U-72 | 22:42Z |
| 227 | Edmund Optics | 29-606 | 905.00 | 905.00 | 'Contact Us' in the Stock column (no 'In Stock' count, unlike #29-605, #17-561) | no ship date shown | yes | vendor page | https://www.edmundoptics.com/p/100mm-dia-5mm-thick-nir-ii-10-fused-silica-window/55525/ | 22:26Z |
| 228 | Esco Optics | P140040 | 122.49 | 122.49 | variant available=true (Shopify inventory tracked); no quantity shown | none stated | yes | vendor page | https://escooptics.com/products/windows-commercial-quality-circular-s1-uv-grade-fused-silica?country=US | 22:32Z |
| 244 | StepperOnline (OMC) | 1-CL42T-S05-V41 | 48.86 | 48.86 | about 10,000 in stock (search summary) |  | yes | vendor page via search snippet | https://www.omc-stepperonline.com/1-axis-closed-loop-stepper-cnc-kit-52ncm-73-64oz-in-nema-17-motor-driver-1-cl42t-s05-v41 | 22:36Z |
| 245 | StepperOnline (OMC) | CM-20 | 1.55 | (blank) |  |  | unclear | not readable: omc-stepperonline.com returned 403 / a browse… | https://www.omc-stepperonline.com/index.php?route=product/search&search=CM-20 | 22:45Z |
| 251 | IDEC | HW1B-M1F10-S | 19.47 | 20.44 | schema.org InStock; quantity is behind a 'Check Availability' button (not read) | not shown | yes | vendor page | https://us.idec.com/idec-us/en/USD/Switches-and-Pushbuttons/Pushbuttons-and-Pilot-Lights/HW-22mm-Heavy-Duty/p/HW1B-M1F10-S | 22:42Z |
| 252 | IDEC | HW1K-2PB11 | 235.61 | 247.52 | schema.org InStock on IDEC's page, quantity behind 'Check Availability' (not read); Digi-… | not shown | yes | vendor page | https://us.idec.com/idec-us/en/USD/Switches-and-Pushbuttons/Pushbuttons-and-Pilot-Lights/HW-22mm-Heavy-Duty/p/HW1K-2PB11 | 22:43Z |
| 253 | IDEC | HW1P-1FQD-R-24V | 32.24 | 33.86 | schema.org InStock; quantity behind 'Check Availability' (not read) | not shown | yes | vendor page | https://us.idec.com/idec-us/en/USD/Switches-and-Pushbuttons/Pushbuttons-and-Pilot-Lights/HW-22mm-Heavy-Duty/p/HW1P-1FQD-R-24V | 22:43Z |
| 254 | IDEC | XW1E-BV403M-R | 79.46 | 83.47 | schema.org InStock on IDEC's page, quantity behind 'Check Availability' (not read); Digi-… | not shown | yes | vendor page | https://www.idec.com/en-us/switches-indicator-lights/switches-pushbuttons/emergency-stop-switches/xw-22mm-estop/xw1e-bv403m-r | 22:44Z |
| 267 | Edmund Optics | 21-027 | 145.00 | 145.00 | 3 In Stock |  | yes | vendor page | https://www.edmundoptics.com/p/60mm-dia-x--12-fl-1064nm-v-coat-uv-plano-concave-lens/47630/ | 22:28Z |
| 271 | Thorlabs | LSS10N | 29.92 | 29.92 | item status Active; inStockQuantity 3 at 'THO - USD' | page ship-date wording not read | yes | vendor page (the storefront data the JavaScript page loads… | https://www.thorlabs.com/item/LSS10N | 22:40Z |
| 272 | Uline | S-19918 | 43.00 | 41.00 | not in the snippet |  | yes | vendor page via search snippet | https://www.uline.com/Product/Detail/S-19918/Literature-Displays/Single-Sheet-Holders-8-1-2-x-11-Wall-Mount | 22:40Z |
| 273 | Uline | H-3402 | 215.00 | 215.00 | not in the snippet |  | yes | vendor page via search snippet | https://www.uline.com/Product/Detail/H-3402/Lockout-Tagout/Lockout-Tagout-Kit-Electrical | 22:36Z |
| 274 | Uline | H-3435 | 20.00 | (blank) | not in the snippet |  | yes | vendor page via search snippet | https://www.uline.com/Product/Detail/H-3435/Lockout-Tagout/Electrical-Plug-Cover-Lockout-Small | 22:40Z |
| 281 | LulzBot | KT-CP0013 | 20.00 | 20.00 | available=true (quantity not shown; list qty is 15) | none stated | yes | vendor page | https://buy.lulzbot.com/products/24v-50w-heater-cartridge-215mm?country=US | 22:38Z |
| 303 | Omega Engineering (DwyerOme… | KMTXL-062U-6 | 45.00 | (blank) | RS: 0; Newark (Canadian storefront): 0 (aggregator) | Zotsupply: 8 weeks (search summary) | yes | not readable: dwyeromega.com returned 403; other distributo… | https://www.findchips.com/search/KMTXL-062U-6 | 22:42Z |
| 308 | JMAC Supply | OX-6 | 553.50 | 553.50 | Limited Stock (no quantity shown) | none stated | yes | vendor page | https://www.jmac.com/Macurco_OX_6_p/macurco-ox-6.htm | 22:32Z |
| 320 | Uline | H-10677 | 67.00 | 67.00 | not in the snippet |  | yes | vendor page via search snippet | https://www.uline.com/Product/Detail/H-10677/Gas-Cylinder-Storage/Gas-Cylinder-Wall-Bracket-2-Cylinder-Capacity | 22:40Z |
| 327 | DENIOS | M320076W | 107.00 | 107.00 |  | none read on the page; banner: offices closed December 24-25 and Janu… | yes | vendor page | https://www.denios-us.com/products/M320076 | 22:38Z |
| 339 | Global Industrial | KNL2RBRGL | 129.95 | 129.95 | not in the snippet | not in the snippet | yes | vendor page via search snippet | https://www.globalindustrial.com/p/lab-coat-royal-blue-nomexaramid-l | 22:46Z |
| 341 | Safety Emporium | 09449 | 21.00 | 21.00 |  | Normal availability: 1-2 business days | yes | vendor page | https://www.safetyemporium.com/09449 | 22:31Z |
| 342 | Safety Emporium | 09450 | 484.25 | 484.25 |  | Normal availability: 1-3 business days | yes | vendor page | https://www.safetyemporium.com/09450 | 22:31Z |
| 360 | SustainableSupply | D-50 | 211.66 | 211.66 | Sold out (schema.org OutOfStock; product JSON available=false) | Usually Ships in 5 Business Days (page text, shown beside Sold out) | yes | vendor page | https://www.sustainablesupply.com/products/ampco-hand-held-dust-pan-9-in-w-12-in-l-d-50-c1897729?country=US | 22:33Z |
| 368 | Global Industrial | 08496 | 57.56 | (blank) |  |  | unclear | not readable: globalindustrial.com is behind a bot check an… | https://www.globalindustrial.com/p/10-coiled-insulated-antistatic-wire-hand-clamp-with-1-4-terminal | 22:46Z |
| 369 | PartsSource | S-43 | 262.22 | 262.22 | embedded data: availability true | none stated | yes | vendor page | https://www.partssource.com/parts/ampco-safety-tools/s43 | 22:37Z |
| 370 | PartsSource | S-91 | 125.13 | 125.13 | embedded data: availability true, leadTimeDays 0 | none stated | yes | vendor page | https://www.partssource.com/parts/ampco-safety-tools/s91 | 22:37Z |
| 371 | Sigma-Aldrich | AtmosBag Z530212 | 130.00 | 118.17 | not shown | not shown | yes | other distributor: Krackeler Scientific | https://krackeler.com/catalog/sigma/ALDRICH/Z530212 | 22:38Z |
| 374 | Amazon | B0HTY299W6 | 65.90 | (blank) | In stock | Usually ships within 4 to 5 days. | unclear | vendor page | https://www.amazon.com/dp/B0HTY299W6 | 22:31Z |
| 375 | Amazon | B0D54KNM78 | 22.79 | (blank) | Only 4 left in stock - order soon. |  | yes | vendor page | https://www.amazon.com/dp/B0D54KNM78 | 22:31Z |
| 376 | Amazon | coupler 8 x 8 mm | 8.54 | (blank) |  |  | unclear | not readable: no ASIN on the line |  | 22:46Z |
| 394 | SafetySign.com | J6100-DF | 20.03 | 20.03 | the page text read by the fetch tool has '0 In Stock' next to the Add to Cart button, wit… | 'Special freight arrangements are necessary.' follows the stock text… | yes | vendor page | https://www.safetysign.com/search?keywords=J6100 | 22:35Z |
| 395 | Uline | S-9643L | 17.00 | (blank) | not in the snippet |  | yes | not readable: uline.com returns a session error to automate… | https://www.uline.com/Product/Detail/S-9643L/Nitrile-Gloves/Uline-Industrial-Nitrile-Gloves-Powder-Free-6-Mil-Large | 22:41Z |
| 396 | Uline | S-20030GR | 15.00 | 15.00 | not in the snippet |  | yes | vendor page via search snippet | https://www.uline.com/Product/Detail/S-20030GR/Pails/Steel-Pail-5-Gallon-Open-Top-Unlined-Gray | 22:41Z |
| 397 | Uline | H-2509 | 17.00 | 17.00 | not in the snippet |  | yes | vendor page via search snippet | https://www.uline.com/Product/Detail/H-2509/Brooms-and-Brushes/Wooden-Counter-Brush-8 | 22:41Z |
| 398 | Uline | S-7342 | 156.00 | 156.00 | not in the snippet |  | yes | vendor page via search snippet | https://www.uline.com/Product/Detail/S-7342/Hazardous-Materials-Packaging/Unlined-Metal-Paint-Can-with-Lid-1-Gallon | 22:40Z |
| 399 | Uline | S-13387L | 18.00 | 18.00 | not in the snippet |  | yes | vendor page via search snippet | https://www.uline.com/Product/Detail/S-13387L/Heat-Resistant-Gloves/Showa-8814-Charguard-Gloves-Large | 22:41Z |
