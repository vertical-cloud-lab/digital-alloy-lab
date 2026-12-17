# CuDED-1 BOM audit with live prices, 2026-12-16 (issue 469)

An audit of [`../bom.csv`](../bom.csv) in the style of the CNT instrument's BOM audit (issue 51): open the seller's
page, take the exact part number, price, stock or lead time as shown and the UTC read time, starting with the largest
estimates. Nothing here was bought, quoted by a person or put in a cart. `bom.csv` itself is not edited: the lead
applies the audit (see "How to apply").

## Answer first

- **20 of the 54 estimate lines now carry a live price** (54 → 34 estimates): 14 in round 1 (22:55-23:33 UTC) and 6 in
  round 2 (23:59-00:26 UTC: argon P01, cabinet C06, mini PC C03, 316L powder P03, heat exchanger W01, frame tube E01).
  Three lines that already had a read were refreshed (S06 to an exact size, S07, G07). Seven lines got only a related
  price or a near miss (E02, M01, M02, P02, G08, P07, H02) and 5 stayed blocked (S08, C08, S04, C04, G06). 34 of the
  75 lines now have a price read on 2026-12-16/17, and 7 reuse the desktop LPBF's reads. The facility lines (F01-F03) and the duty allowance (L02) stay
  estimates by design.
- **Totals if applied** (machine with the first month, plus 10 % contingency, rounded to the nearest $500; exact
  sums in [`totals-audited.md`](totals-audited.md)):

  | | Low | Expected | High |
  |---|---|---|---|
  | Before | $26,000 | $53,000 | $171,500 |
  | After round 1 | $25,500 | $55,500 | $171,500 |
  | After round 2 | $25,000 | $54,500 | $171,500 |
  | After round 2, with facility work | $27,000 | $59,500 | $184,500 |

  The expected total ends about $1,000 above the BOM's. Round 1 added about $2,000: the ppm O2 analyzer, the feeders
  and the heaters cost more than estimated, and the head, power meter, MFCs, window and steppers cost less. Round 2
  took back about $1,000, nearly all of it argon; the cabinet, mini PC, heat exchanger and frame tube came in dearer
  and the 316L powder cheaper.
- **Biggest surprises:**
  1. **The ppm O2 analyzer is the big miss.** A trace analyzer with a listed price costs about $3,500 (JK-210T,
     Alibaba, add-to-cart) to $5,500 (PureAire 0-1000 ppm, maker's store), not the BOM estimate of about $1,000. Meters at
     $200-350 exist on Alibaba, but their listings don't state outputs or relays.
  2. **Argon may cost a fifth of the estimate.** The one public price found is Washington State's contract price list
     with Airgas: a size-300 fill of industrial argon (339 cf) is $17.08, plus $2.87 a month rent and $12.09
     delivery, so a month's 10 fills come to $320.40 against the BOM's estimate of about $1,500. That is a state
     contract, not BYU's, and walk-in fills cost more, so the BOM's high case (UHP argon) stands: ask BYU's gas
     supplier for its contract price.
  3. **The laser-safety window is not OD 8+ at the laser's wavelength.** The P5P21's page gives OD 8+ at
     1,065-1,075 nm but OD 7+ at 1,075-1,081 nm and OD 6+ at 1,081-1,090 nm; the Raycus laser is 1,080 nm. The
     12 x 12 in. size (the smallest that covers 8 x 12 in.) is $219, not the estimated $500. The LSO has to rule on
     the OD.
  4. **Bought feeders cost $2,000-4,500 each** on Alibaba; the pick (NTO, about $3,500 each, the head's seller) adds
     about $1,500 for two. The NTO coaxial head itself lists at about $3,000-3,500, under the $4,500 estimate.
  5. **No freight or duty is carried on the Chinese parts.** The four Alibaba lines (head, feeders, power meter, O2
     analyzer) total about $16,500 as listed (FOB). At the BOM's own 25 % duty assumption (line L02, which covers
     only the laser) that is about $4,000 more (estimate), plus freight.
  6. **Real MFCs cost less than the "Chinese MFC" estimate.** Alicat's BASIS controllers are $405 (10 SLPM) and $461
     (50 SLPM) on Alicat's store, about $1,500 for the three, with argon calibrations; the MC series is about
     $1,500-2,000 each.
  7. Smaller ones from round 2: the 600 x 600 x 200 mm cabinet with its subpanel is $563 at AutomationDirect (estimate
     $350); an N100 mini PC with memory and an SSD is $299.99 at GMKtec (its $169.99 barebone is out of stock); Duda
     sells the B3-12A only up to 40 plates ($108.96), so W01 moves to a 40-plate B3-23A ($206.97, about 25 % more
     working area: re-run `cooling.py`); no CuNi 90/10, CuNi 70/30 or NAB powder has a public price, but Made-in-China
     lists Monel 400 powder at US$65.50-68.20 per kg, near the BOM's $80 per kg for CuNi, and spherical 316L at
     US$20-25 per kg against the estimated $40; McMaster's 1-1/2 in. square tube with a 0.12 in. wall is $76.04 per 12
     ft, so the 30 m frame is $684.36 before freight (estimate $500).
  8. Smaller ones from round 1: McMaster has no 250 W cartridge heater 6 in. long at 240 V (3-1/2 in. at $56.60 each,
     about four times the generic estimate); the Victor two-stage CGA 580 regulator is $474.10; Thorlabs' thermal
     sensors stop at 200 W, while Edmund Optics lists Coherent's water-cooled PM3K+ (3 kW) at about $3,500 before a
     meter, which supports the power meter's $5,000 high case.
- **What stayed blocked:** Kele showed a Cloudflare check through the lab Pi, and so did Made-in-China in round 1 (its
  search loaded with a plain fetch in round 2); Amazon showed a notice that access by an unauthorized AI agent
  violates its Conditions of Use, so no Amazon result is used and Amazon was not opened again; Alibaba answered a
  third round of searches (nozzle tips, splitter, powder hose: H02, H04, H06) with a CAPTCHA and in round 2 returned
  an empty page; Metals Depot loads prices by script after a length is picked (E01 was read at McMaster instead);
  Ophir shows no prices; the ball-screw modules (M01, M02) got no read that meets the 25 kg load (AliExpress's search
  shows FUYU-class modules from $185.19 and $449.26 without stroke or screw, and the product page rendered no data);
  eBay was not tried (it returned 403 through the Pi earlier). In round 2 Grainger and Zoro answered 403 (buck-boost
  transformer, C08), RobotShop showed a Cloudflare check (S04, C04, G06), and Adafruit's search loads its results by
  script. Outside laser cutting (E04, needs an upload) and the facility lines were not tried.

## Changed lines

Exact prices as read; the full notes, URLs and stock text are in [`audit-2026-12-16.csv`](audit-2026-12-16.csv).

| Line | Item | Before ($, type) | After ($, type) | Part read | Where, how, when (UTC) |
|---|---|---|---|---|---|
| H03 | Two disc powder feeders | 5,000 estimate | 6,500 listing | NTO powder feeder, $3,250 each | Alibaba (Shenzhen YC-Mech), Pi, 23:25 |
| H01 | Coaxial cladding head | 4,500 estimate | 3,250 listing | NTO 3000W coaxial cladding head, $3,200-3,250 | Alibaba (Shenzhen YC-Mech), Pi, 23:23 |
| G05 | ppm O2 analyzer | 1,200 estimate | 3,666 listing | JK-210T trace O2 analyzer; low $350, high $5,395 | Alibaba, Pi, 23:25; PureAire store, plain, 22:57 |
| L03 | Power meter, 1-1.5 kW | 3,500 estimate | 2,929 listing | BLUETIMES W2000-CB-40, 5-2,000 W, water-cooled | Alibaba, Pi, 23:25 |
| G03 | Three MFCs | 1,350 estimate | 1,271 list | Alicat BC-010L x 2 ($405) + BC-050L ($461); high $5,883 | store.alicat.com, plain, 22:59 |
| W02 | Pump, motor, bypass, relief | 600 estimate | 640.63 listing | Procon 114B330F31XX $168.89 (+ PR 417's motor and bypass, relief estimate) | Fresh Water Systems, plain, 22:57 |
| G01 | Two-stage argon regulator | 350 estimate | 474.10 listing | Victor GT350 0781-4264, CGA 580 | Cyberweld, plain, 22:55 |
| T01 | Six cartridge heaters | 90 estimate | 339.60 listing | McMaster 35025K357, 1/2 x 3-1/2 in., 250 W, 240 V | McMaster, headed, 23:02 |
| L04 | 20 protective windows | 300 estimate | 240 listing | Cloudray PW02FS37X7, D37 x 7 mm, $12 each | Cloudray, plain, 22:57 |
| G02 | Purge rotameter | 150 estimate | 180.54 listing | Dwyer RMC-104 (no valve) | Global Test Supply, plain, 22:57 |
| C02 | Smart-serial I/O | 150 estimate | 79 list | Mesa 7I84U | Mesa store, plain, 22:55 |
| C05 | 24 V DIN supply | 50 estimate | 59.66 listing | Mean Well NDR-240-24, 228 in stock | TRC, plain, 22:55 |
| M03 | Three closed-loop steppers | 360 estimate | 233.17 list | 1-CL57T-S30A-V41 x 2 + 23HS30-5004D-E1000-B280 (brake) + CL57T-V41 | StepperOnline, headed, 23:02 and 23:12 |
| M04 | 48 V supply | 60 estimate | 36.11 listing | Mean Well LRS-350-48, 254 in stock | TRC, plain, 22:55 |
| S06 | Laser-safety window | 500 listing (size estimated) | 219 listing | P5P21 12 x 12 x 0.125 in. | lasersafety.com, plain, 22:55 |
| S07 | Eyewear x 3 | 652.41 list | 652.41 list | Thorlabs LG1, now "Available Today" | Thorlabs, headed, 23:00 |
| G07 | HEPA housing + 2 elements | 205.30 listing (2026-11-17) | 205.30 listing | McMaster 5169K72 $107.84 + 9179K14 $48.73, "Delivers tomorrow" | McMaster, headed, 23:00 |
| P01 | Argon, 10 fills with rent | 1,600 estimate | 320.40 listing | Airgas argon pure, industrial, size 300 (339 cf), $17.08 a fill + $2.87 rent + $12.09 delivery, Washington State contract; low $170.80 | apps.des.wa.gov (xlsx), plain, 23:59 |
| C06 | Cabinet with backplane | 350 estimate | 563 listing | AutomationDirect SCE-24H2408LP 24 x 24 x 8 in. $472 + SCE-24P24 subpanel $91 | AutomationDirect, Pi, 00:02 (Dec 17) |
| C03 | Mini PC for LinuxCNC | 250 estimate | 299.99 list | GMKtec NucBox G3 (N100), 8 GB + 256 GB, available | gmktec.com, plain (Shopify `.js`), 00:16 (Dec 17) |
| W01 | Brazed-plate heat exchanger | 150 estimate | 206.97 list | Duda B3-23A, 40 plates, 0.92 m2, in stock (the B3-12A stops at 40 plates); low: 30 plates, $156.89 | Duda, plain, 23:59 |
| P03 | 316L powder, 5 kg | 200 estimate | 125 listing | spherical 316L for 3D printing, US$20-25 per kg, 1 kg min. (SaiShu); size cut to confirm; low $100 | Made-in-China, plain, 00:16 (Dec 17) |
| E01 | Frame tube, about 30 m | 500 estimate | 684.36 listing | McMaster 6527K374, 1-1/2 x 1-1/2 x 0.12 in. wall, A513, $76.04 per 12 ft, 9 lengths; freight not included | McMaster, headed, 00:26 (Dec 17) |

**Rule for picking the expected price:** the cheapest live-read part that meets the line's spec. Where the only live
read is dearer than the old estimate (T01, G05, H03, G01, C06, C03, W01, E01), it becomes the expected and the old low
stays unless a cheaper read replaced it (G05's $350 meter, W01's 30-plate B3-23A). Alibaba and Made-in-China prices
are sellers' asking prices for one piece or the minimum order (FOB), not quotes; where a listing gives a range, the
upper end is used. P01's argon price is a public state-contract price, not BYU's. No price includes freight or duty
unless the line says so (TRC's include the import tariff).

## How it was read

Round 1: 58 page loads, 22:55-23:33 UTC (log kept in `/tmp`, not committed): 32 plain fetches from the runner (`curl`,
and Shopify's public `.js` product JSON for Alicat, Cyberweld, Cloudray and Fresh Water Systems), 11 in a headed
Chrome on the runner (McMaster-Carr, Thorlabs, Ophir, StepperOnline; Playwright over CDP on a display and port of its
own, stopped by PID afterwards), and 15 through the lab Pi's SOCKS tunnel (`rig.sh check`: AS6510, Brigham Young
University; Alibaba, AliExpress, Made-in-China, Kele, Amazon). The rig ran twice on its own display and ports so that
`rig.sh stop` could not touch another worker's display, and was stopped each time in a Bash call of its own. Public
product and search pages only: no sign-in, no form other than a site's search (passed in the URL), no cart. Each bot
check got one screenshot (kept in `/tmp`) and no retry. Web search was not available, so every page came from a known
URL or a site's own search.

Round 2: 39 page loads, 23:59 UTC on 2026-12-16 to 00:26 UTC on 2026-12-17 (97 in all): 29 plain fetches (Washington
State's Airgas price list, Duda, the Shopify stores of Baker's Gas, Cyberweld, Beelink and GMKtec, Made-in-China, ATO,
AutomationDirect (redirected), Zoro, RobotShop, Adafruit), 5 in the headed Chrome (McMaster-Carr, Grainger), and 5
through the Pi (AutomationDirect, which redirects a plain fetch; AliExpress; Alibaba). The rig ran on its own display
and ports again and was stopped in a Bash call of its own; the headed Chrome was stopped by PID.

| Seller | Method that worked | Notes |
|---|---|---|
| Alicat, Cyberweld, Cloudray, Fresh Water Systems | plain (Shopify `.js`) | exact variant prices and availability flags |
| Mesa, TRC, Laser Safety Industries, PureAire, Global Test Supply, Duda, Edmund Optics, Speedy Metals | plain | TRC returned 429 earlier in the day but not now; Edmund's family pages load prices by script, its product pages don't |
| McMaster-Carr, Thorlabs, Ophir, StepperOnline | headed Chrome on the runner | StepperOnline refused plain fetch (403) in the design run |
| Alibaba | Pi tunnel, 6 searches; CAPTCHA on the next 3 | search results with prices; the price-comparison and showroom pages are gone (404, 410) |
| AliExpress | Pi tunnel | the search page rendered no listings in round 1 and listings with 'from' prices in round 2; a product page rendered no data |
| Kele | blocked | Cloudflare check through the Pi |
| Made-in-China | plain (round 2) | its search loaded from the runner; through the Pi it showed a Cloudflare check in round 1 |
| AutomationDirect | Pi tunnel (round 2) | plain fetch is redirected (302); the part pages show price and stock |
| Washington State DES, GMKtec, Beelink, Baker's Gas | plain (round 2) | the state's Airgas price list is a public xlsx; the stores are Shopify |
| Grainger, Zoro, RobotShop | blocked (round 2) | 403 from the runner (Grainger, Zoro); Cloudflare check (RobotShop) |
| Amazon | not used | AI-agent terms notice on the second visit |
| Metals Depot | not read | prices load by script after a length is chosen |

## How to apply

```bash
python custom-ded/design/audit/apply_audit.py   # standard library, < 1 s
```

It reads `../bom.csv` and [`audit-2026-12-16.csv`](audit-2026-12-16.csv), writes
[`bom_audited.csv`](bom_audited.csv) (same columns as `bom.csv`) and [`totals-audited.md`](totals-audited.md)
(before and after, computed as `bom.py` does), and stops if a line's low ≤ expected ≤ high would break. **`bom.py`
writes `bom.csv` from its own list `R`,** so the lead has to port the changed rows into `R` (or `bom.py` will
overwrite them on its next run). The audit CSV's columns are those asked for, plus `status` (converted, refreshed,
alt-read, blocked), `new_price_type`, `new_vendor`, and `new_ext_low_usd` / `new_ext_high_usd` where the low or high
changed.

## Follow-ups

- **Ask the NTO seller** (Shenzhen YC-Mech, one seller for the head and the feeders): the head's collimator and focus
  lengths, QBH receiver, window size (for L04), nozzle jets and spare tips (H02); each feeder's hopper count and
  volume, the powder left behind (heel) and a 0-10 V speed input; freight to Provo.
- **Extend L02** (duty) to the Chinese head, feeders, power meter and O2 analyzer, or pick US-stocked parts.
- **The window's OD at 1,080 nm** (S06) and the LG1 eyewear's (S07): the LSO decides; a window rated OD 8+ to
  1,090 nm may cost more.
- **O2 analyzer outputs:** confirm 4-20 mA and two relays on the JK-210T, or take the PureAire unit.
- **Argon (P01):** ask BYU's gas supplier for its contract price for size-300 argon, rent and delivery; the state
  contract price used here is a floor.
- **Heat exchanger (W01):** re-run `cooling.py` with the B3-23A plate (0.023 m2 a plate) before buying.
- **316L powder (P03):** confirm the 45-150 um cut and the atomizing route with the seller.
- **Re-read when the sites allow:** Kele (S08), a 25 kg-rated 300 mm module (M01) and a 200 mm Z (M02), sheet and
  plate (E02, E03, including the 11 ga share of E02), freight for 12 ft tube lengths or a steel yard's price (E01),
  the buck-boost transformer (C08), the Procon stainless pump and the 828 motor (W02), and on Alibaba the nozzle tips,
  splitter and powder hose (H02, H04, H06).

## Files

| File | What it is |
|---|---|
| [`audit-2026-12-16.csv`](audit-2026-12-16.csv) | one row per audited line: old type and price, new part, price, URL, read time, method, stock, notes |
| [`apply_audit.py`](apply_audit.py) | applies the audit to a copy of the BOM and recomputes the totals |
| [`bom_audited.csv`](bom_audited.csv) | the BOM with the audit applied (generated) |
| [`totals-audited.md`](totals-audited.md) | totals before and after, per line changes (generated) |
