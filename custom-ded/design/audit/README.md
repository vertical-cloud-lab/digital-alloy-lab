# CuDED-1 BOM audit with live prices, 2026-12-16 (issue 469)

An audit of [`../bom.csv`](../bom.csv) in the style of the CNT instrument's BOM audit (issue 51): open the seller's
page, take the exact part number, price, stock or lead time as shown and the UTC read time, starting with the largest
estimates. Nothing here was bought, quoted by a person or put in a cart. `bom.csv` itself is not edited: the lead
applies the audit (see "How to apply").

## Answer first

- **14 of the 54 estimate lines now carry a live price** (54 → 40 estimates), and 3 lines that already had a read were
  refreshed (S06 to an exact size, S07, G07). Two lines got only a related price (W01, E02) and 4 stayed blocked
  (M01, M02, S08, E01). 30 of the 75 lines now have a price read on 2026-12-16.
- **Totals if applied** (machine with the first month, plus 10 % contingency, rounded to the nearest $500; exact
  sums in [`totals-audited.md`](totals-audited.md)):

  | | Low | Expected | High |
  |---|---|---|---|
  | Before | $26,000 | $53,000 | $171,500 |
  | After | $25,500 | $55,500 | $171,500 |
  | After, with facility work | $27,500 | $60,500 | $184,500 |

  The expected total rises by about $2,000: the ppm O2 analyzer, the feeders and the heaters cost more than estimated,
  and the head, power meter, MFCs, window and steppers cost less.
- **Biggest surprises:**
  1. **The ppm O2 analyzer is the big miss.** A trace analyzer with a listed price costs about $3,500 (JK-210T,
     Alibaba, add-to-cart) to $5,500 (PureAire 0-1000 ppm, maker's store), not the BOM estimate of about $1,000. Meters at
     $200-350 exist on Alibaba, but their listings don't state outputs or relays.
  2. **The laser-safety window is not OD 8+ at the laser's wavelength.** The P5P21's page gives OD 8+ at
     1,065-1,075 nm but OD 7+ at 1,075-1,081 nm and OD 6+ at 1,081-1,090 nm; the Raycus laser is 1,080 nm. The
     12 x 12 in. size (the smallest that covers 8 x 12 in.) is $219, not the estimated $500. The LSO has to rule on
     the OD.
  3. **Bought feeders cost $2,000-4,500 each** on Alibaba; the pick (NTO, about $3,500 each, the head's seller) adds
     about $1,500 for two. The NTO coaxial head itself lists at about $3,000-3,500, under the $4,500 estimate.
  4. **No freight or duty is carried on the Chinese parts.** The four Alibaba lines (head, feeders, power meter, O2
     analyzer) total about $16,500 as listed (FOB). At the BOM's own 25 % duty assumption (line L02, which covers
     only the laser) that is about $4,000 more (estimate), plus freight.
  5. **Real MFCs cost less than the "Chinese MFC" estimate.** Alicat's BASIS controllers are $405 (10 SLPM) and
     $461 (50 SLPM) on Alicat's store, about $1,500 for the three, with argon calibrations; the MC series is about $1,500-2,000
     each.
  6. Smaller ones: McMaster has no 250 W cartridge heater 6 in. long at 240 V (3-1/2 in. at $56.60 each, about
     four times the generic estimate); Duda sells the B3-12A only up to 40 plates ($108.96), so a 60-plate unit has
     to come from elsewhere; the Victor two-stage CGA 580 regulator is $474.10; Thorlabs' thermal sensors stop at
     200 W, while Edmund Optics lists Coherent's water-cooled PM3K+ (3 kW) at about $3,500 before a meter, which supports
     the power meter's $5,000 high case.
- **What stayed blocked:** Made-in-China and Kele showed Cloudflare checks through the lab Pi; Amazon showed a notice
  that access by an unauthorized AI agent violates its Conditions of Use, so no Amazon result is used and Amazon was
  not opened again; Alibaba answered a third round of searches (nozzle tips, splitter, powder hose: H02, H04, H06)
  with a CAPTCHA; Metals Depot loads prices by script after a length is picked; Ophir shows no prices; the
  ball-screw modules (M01, M02) got no read that meets the 25 kg load; eBay was not tried (it returned 403 through the
  Pi earlier today). Argon (Airgas needs a login), powders (no public prices), outside laser cutting (needs an upload)
  and the facility lines were not tried.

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

**Rule for picking the expected price:** the cheapest live-read part that meets the line's spec. Where the only
live read is dearer than the old estimate (T01, G05, H03, G01), it becomes the expected and the estimate stays as the
low. Alibaba prices are sellers' asking prices for one piece (FOB), not quotes; where a listing gives a range, the
upper end is used. No price includes freight or duty unless the line says so (TRC's include the import tariff).

## How it was read

58 page loads in all, 22:55-23:33 UTC (log kept in `/tmp`, not committed): 32 plain fetches from the runner (`curl`,
and Shopify's public `.js` product JSON for Alicat, Cyberweld, Cloudray and Fresh Water Systems), 11 in a headed
Chrome on the runner (McMaster-Carr, Thorlabs, Ophir, StepperOnline; Playwright over CDP on a display and port of its
own, stopped by PID afterwards), and 15 through the lab Pi's SOCKS tunnel (`rig.sh check`: AS6510, Brigham Young
University; Alibaba, AliExpress, Made-in-China, Kele, Amazon). The rig ran twice on its own display and ports so that
`rig.sh stop` could not touch another worker's display, and was stopped each time in a Bash call of its own. Public
product and search pages only: no sign-in, no form other than a site's search (passed in the URL), no cart. Each bot
check got one screenshot (kept in `/tmp`) and no retry. Web search was not available, so every page came from a known
URL or a site's own search.

| Seller | Method that worked | Notes |
|---|---|---|
| Alicat, Cyberweld, Cloudray, Fresh Water Systems | plain (Shopify `.js`) | exact variant prices and availability flags |
| Mesa, TRC, Laser Safety Industries, PureAire, Global Test Supply, Duda, Edmund Optics, Speedy Metals | plain | TRC returned 429 earlier in the day but not now; Edmund's family pages load prices by script, its product pages don't |
| McMaster-Carr, Thorlabs, Ophir, StepperOnline | headed Chrome on the runner | StepperOnline refused plain fetch (403) in the design run |
| Alibaba | Pi tunnel, 6 searches; CAPTCHA on the next 3 | search results with prices; the price-comparison and showroom pages are gone (404, 410) |
| AliExpress | Pi tunnel | the search page rendered no listings |
| Made-in-China, Kele | blocked | Cloudflare check through the Pi |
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
  lengths, QBH receiver, window size (for L04) and nozzle jets; each feeder's hopper count and volume, the powder left
  behind (heel) and a 0-10 V speed input; freight to Provo.
- **Extend L02** (duty) to the Chinese head, feeders, power meter and O2 analyzer, or pick US-stocked parts.
- **The window's OD at 1,080 nm** (S06) and the LG1 eyewear's (S07): the LSO decides; a window rated OD 8+ to
  1,090 nm may cost more.
- **O2 analyzer outputs:** confirm 4-20 mA and two relays on the JK-210T, or take the PureAire unit.
- **Re-read when the sites allow:** Kele (S08), a 60-plate B3-12A (W01), a 25 kg-rated 300 mm module (M01) and a
  200 mm Z (M02), square tube and sheet (E01-E03), the Procon stainless pump and the 828 motor (W02), and on Alibaba
  the nozzle tips, splitter and powder hose (H02, H04, H06).

## Files

| File | What it is |
|---|---|
| [`audit-2026-12-16.csv`](audit-2026-12-16.csv) | one row per audited line: old type and price, new part, price, URL, read time, method, stock, notes |
| [`apply_audit.py`](apply_audit.py) | applies the audit to a copy of the BOM and recomputes the totals |
| [`bom_audited.csv`](bom_audited.csv) | the BOM with the audit applied (generated) |
| [`totals-audited.md`](totals-audited.md) | totals before and after, per line changes (generated) |
