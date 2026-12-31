# FT-1 execution plan: from orders out to first aluminum coupons

For [PR #294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294) ([issue #260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260)), written 2026-12-11.

**Scope.** This plan covers **FT-1 only**, the fast track in [`README.md`](README.md) §1: the used 400 W laser chain in a
304 box with an argon flow purge, the Ø40 heated bed for the first coupons, and then the FT-1T3 three-bar bed. PR 266
plans the longer machine. The plan assumes the machine is built and run in Utah, by whoever can build it fastest, and
that calendar time is the constraint, not money.

**How it was made.** Public sources only, read on 2026-12-11 between 02:40 and 03:10 UTC; each row gives its read
time. ebay.com refuses this runner and the lab's tunnel, so eBay listings were read on ebay.ca through the lab's
tunnelled browser, with eBay's delivery estimates to ZIP 84602. Prices are the listings' own US $ figures. Nobody was
contacted, nothing was put in a cart, quoted or bought, and no CAD was uploaded anywhere. Times marked "estimate" are
ours, not a source's. The links below go to ebay.com, where the same item numbers open.

**PRC-made parts (changed on 2026-12-11).** This plan was written while the fast track ruled out PRC-made lasers,
optics and control electronics (decision 3 and D8 in PR 266's `decisions.md`). Sterling lifted that rule on
2026-12-11 ("PRC parts can be considered"; recorded as D9 in [PR #373](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/373)).
The PRC-made candidates for FT-1 are in [`sourcing/2026-12-11-prc-candidates.md`](sourcing/2026-12-11-prc-candidates.md).
The notes below that call an item PRC-made stay as a record of its origin, which is still recorded for every part, but
none of them rules the item out any more.

## The short version

1. **The laser is the part that can sink 3–6 weeks.** The eBay listing in [`parts.csv`](parts.csv) (L1, item
   287712672728) was "ended by the seller on Sun, Dec 6 at 17:30 because the item is no longer available". The same
   unit, the seller's SKU M6860, is still on **OCO Industrial's own store**: $2,099.99, "1 in stock · ready to ship"
   (read 02:50 UTC), and on Aucto (#98518). The two pages disagree, so a person has to phone the seller to confirm it
   before paying. Apart from a broker's undated $14,000 listing of a 500 W unit that needs a collimator, no other used
   300–500 W single-mode laser is listed in the US with stock shown today. A new IPG is "10–12 weeks ARO"
   ([1.2](#12-item-by-item)), so 12–15 weeks to a working part.
2. **Buy the used chain twice, this week.** The scan head, the f-theta lens, the RTC4 card and the trace O₂ analyzer
   each have a second live US listing that eBay expects in Provo by Dec 14–22. The 200 W YLR-200-SM-EOS in Houston
   ($2,450, seller refurbished, 30-day returns) is the laser to buy beside M6860. The second units cost about **$6,000**
   and take 1–3 weeks out of every fallback.
3. **Xometry can make every made piece except the hand-cut screen pack, but not all by instant quote.** About 40 of the
   62 FT-1 and FT-1T3 pieces look instant-quotable (expedited 3–4 business days, made in the US). Nineteen need a manual
   review or an RFQ: 12 have tolerances tighter than ±0.001 in., 4 start from tube, 2 are Macor, and MK-24 has a
   wire-EDM bore. Xometry needs **a STEP and a drawing for every piece**, and the repo has neither in a form a supplier
   can quote from ([3.5](#35-what-cant-be-checked-without-uploading-cad)).
4. **The fastest machining split:** the 30 ordinary FT-1 pieces (about 111 of FT-1's 165 expected shop hours) go to
   Xometry at Expedite (International unticked), or to SendCutSend and OSH Cut for sheet. The 7 tight-tolerance pieces
   (about 40 h) and the 3 tube and Macor pieces (about 15 h) stay in the lab's shop or go to a Wasatch Front precision
   shop, and MK-24's wire EDM goes to a local EDM shop.
5. **Schedule.** If the best listings work and the approvals land in time, the **first coupons come in week 5**, about
   5 weeks after the orders go out (the week of 2027-01-18 if they go out on 2026-12-14), and the first T3 bars in
   weeks 6–7. If the laser fails its test, add about 1 week with the backup already bought, 2–3 weeks without it, and
   about 3–4 months if no used laser works. If BYU's offices close over the holidays, the approval-gated steps can slip
   by up to 2 weeks.
6. **The other critical path is approvals, and none of them publishes a timeline.** The laser can only be tested inside
   its 30-day return window once the LSO has approved it and the 208/240 V circuit is in. Powder needs the fire code's
   additive-manufacturing permit, with a dust hazard analysis and a **UL 2011 listing or a field evaluation** (IFC 2024
   §319, Utah's fire code since 2026-07-01). The field evaluation is the largest unknown in the plan.
7. **Dates that matter this month.** DigiKey's last-time-buy date for the LINOS lens is **2026-12-23**. Zaber is closed
   Dec 25, Dec 28 and Jan 1, with "limited service from Dec 24 — Jan 1", and warns its lead times may run long until
   **2027-01-04**. With orders out on Monday 2026-12-14, the two holiday weeks are weeks 1 and 2.

## 1. Used parts and eBay lead times

### 1.1 What FT-1 buys used

Seven `parts.csv` lines are used or eBay items: L1 (laser), L2 (collimator), L3 (scan head), L4 (f-theta lens), L5b
(RTC4 PCIe card), G5 (trace O₂ analyzer) and MON5 (acoustic emission). L1, L3, L5b and G5 are single points of failure:
FT-1 has one of each and nothing else does their job. L4 is partly covered by the scan head's own objective. MON5 is not
needed for the first coupons (its FT0 flag is 0). L2 is not needed if the laser keeps its own collimator, and the
part number in `parts.csv` is the wrong collimator anyway ([§6](#6-repo-text-this-contradicts)).

"Time to a working part" below counts: buying (a day, once purchasing allows it), shipping from that seller, and a bench
test inside the return window. Customs is only an issue for the overseas listings, which are not recommended.

### 1.2 Item by item

**L1, the laser (single point of failure: yes, the biggest).**

| Option | Seller (location) | Price | Status, condition, returns (exact text) | Delivery to 84602 | Source (read UTC) |
|---|---|---|---|---|---|
| `parts.csv` L1: IPG YLR-400-SM-EOS, 2015, EOS OEM | OCO Industrial (El Paso, TX) on eBay | $2,099.99 or Best Offer | **"This listing was ended by the seller on Sun, Dec 6 at 17:30 because the item is no longer available."** | — | [eBay 287712672728](https://www.ebay.com/itm/287712672728) (read on ebay.ca, 02:36) |
| **The same unit, SKU M6860** | OCO Industrial's own store (El Paso, TX) | $2,099.99 | "1 in stock · ready to ship"; "Used - Good Condition"; "Unit in mint condition All warranty seals are in place"; 1 phase, 220 VAC, 100 lb, 26 × 30 × 16 in.; "30-day guarantee from delivery, with an RMA" | "Big machinery and palletized loads go LTL freight"; "ask us for a freight quote before you order" | [ocoindustrial.com M6860](https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6860) (02:50); [returns](https://ocoindustrial.com/policies/returns) (02:55) |
| The same unit | Aucto #98518, a Texas seller | $2,099.99 | "Buy Now"; "Good - Item functions as originally intended"; no return terms on the page | "Rigging · Included", "3PL or Aucto Delivery" | [aucto.com #98518](https://www.aucto.com/marketplace/bid/ipg-laser-ylr-400-sm-eos-lab-lasers-photonics-400w-power-1070nm-wavelength/177b1c38-7609-442d-9755-f49a27a305f7) (02:43) |
| YLR-400-SM-EOS, SKU M6861 (2 units) | OCO Industrial's store | $1,299.99 | "2 in stock"; **"Laser cable was cut"**: if that is the delivery fiber it needs an IPG repair, so not a drop-in | LTL | [ocoindustrial.com M6861](https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6861) (02:50) |
| **Backup: YLR-200-SM-EOS, 200 W** | Procom11 (Houston, TX) on eBay | US $2,450.00 | "Seller refurbished", "Refurbished by the original Manufacturer"; 30-day returns, buyer pays return shipping | "Freight", "Delivery: Varies" | [eBay 257041174571](https://www.ebay.com/itm/257041174571) (02:41) |
| YLR-300-AC, 300 W | a seller in Seoul | US $2,999.90 + $1,265.80 FedEx International Economy | "Power on tested, not functional tested"; **no returns** | "on or before Wed, Dec 16" | [eBay 205227463478](https://www.ebay.com/itm/205227463478) (02:50) |
| YLR-500-AC, 500 W | the same seller in Seoul | US $4,999.90 + $1,953.00 | same wording; **no returns** | "on or before Wed, Dec 16" | [eBay 226548728754](https://www.ebay.com/itm/226548728754) (02:50) |
| YLR-500-AC-Y11, 500 W, 2018, HLC-8 connector (needs a collimator) | Laser Resale, broker ("San Francisco area") | $14,000 | undated listing; "Very good condition" | not stated | [laserresale.com 7622](https://www.laserresale.com/?fa=app.view&it=7622) (~02:48) |
| Not recommended | | | YLR-200-SM-EOS in Sharjah, UAE, US $9,500, "It is broken and has scratches as well", import fees due ([eBay 236657965169](https://www.ebay.com/itm/236657965169)); YLR-500-WC from Guangdong, US $7,000 + $500, no returns, PRC seller ([eBay 405373075471](https://www.ebay.com/itm/405373075471); since 2026-12-11 the seller's country no longer rules it out, but the lack of returns still does); SPI redPOWER PRISM 500 W from Poland, EUR 5,999, import fees, beam quality not checked ([eBay 276466602214](https://www.ebay.com/itm/276466602214)); a YLR-200-AC without its head from Germany, EUR 4,599 ([eBay 267579774296](https://www.ebay.com/itm/267579774296)); a "YLM-100-AC 450W" from Sparks, NV, US $3,999.99, whose model number reads as 100 W ([eBay 198840559164](https://www.ebay.com/itm/198840559164)); a 100 W YLR-100-SM-C, US $3,900 ([eBay 406326471084](https://www.ebay.com/itm/406326471084)) | | 02:50–02:51 |
| New | IPG | by quote | YLR-500-U3-SM-AC (or 300/400 W SM): "**10–12 weeks ARO**"; up to 400 W it comes with "a 5 mm beam diameter affixed collimator". The quote is in `desktop-lpbf/quotes/` and only its lead time is used here. TRUMPF (the former SPI line), nLIGHT, Coherent and Fujikura publish no lead time | — | `desktop-lpbf/quotes/`; [TRUMPF TruFiber P compact](https://trumpf.com/en_US/products/lasers/fiber-laser/trufiber-p-compact), [nLIGHT](https://www.nlight.net/rackmount-fiber-lasers) (~02:44) |

An eBay search for "IPG YLR-400" returned no listing (02:45). An IPG YLR-200-AC-Y11 sold on 2026-12-07 for
US $2,499.99 ([eBay 188743591545](https://www.ebay.com/itm/188743591545), 02:43).

- **Time to a working laser (M6860 works):** a phone call to confirm stock and get a freight quote (day 0–1); payment
  (on a card if the laser and freight come to under $3,500, otherwise a Workday requisition, whose turnaround BYU
  doesn't publish); LTL from El Paso, 3–6 business days (estimate); a no-emission check on arrival (power on, read the
  status, alarms and hours over its interface, guide laser through the collimator, about 1 day); then a low-power
  emission check into a water-cooled beam dump (1–2 days). That last step needs the LSO's approval and the
  208/240 V circuit. Since 2026-12-13 it is S2's first step, into the dump inside the closed, interlocked box, so it
  needs no temporary controlled area (`day0/safety-equipment.md` §2). **About 1.5–2.5 weeks**, if those are ready. The 30-day window runs from
  delivery, so a laser delivered in week 2 has to be fired by about week 6.
- **Ask the seller before paying** ([`day0/README.md`](day0/README.md) §4): hours, back-reflection protection, which
  collimator and beam diameter, and **water or air cooling**. Aucto's text says water-cooled. If it is, FT-1 needs
  1.1–1.8 kW of cooling: the building chilled-water loop (`parts.csv` L10w, counted since 2026-12-16), or, if Facilities
  refuses it, a TEYU CW-6000DN chiller on a third circuit (`cooling/README.md`; #493).
- **If it fails:** the Houston YLR-200-SM-EOS. Bought on day 0, it is already on the bench: about 1 week to swap and
  retest. Bought only after the failure: 2–3 weeks. At 200 W FT-1 still runs (README §3.2 cites 99 % dense AlSi10Mg at
  200 W) but builds slower. If neither works, a new IPG ordered then (week 3–4) arrives 12–15 weeks later, and the first
  coupons come around mid-April to mid-May 2027. If that risk is unacceptable, ordering the new IPG on day 0 as insurance
  puts it on the bench by mid-March to early April 2027 whatever the used lasers do.

**L2, the collimator (single point of failure: no, with M6860).** `parts.csv` names IPG P30-001277, still listed by
Tempest Supply (Minneapolis) at US $495 or Best Offer, delivered Dec 12–14, 30-day returns
([eBay 287696901872](https://www.ebay.com/itm/287696901872), 02:41). It is the wrong part: a water-cooled D50 collimator
with f = 120 mm for more than 10 kW
([gophotonics.com](https://www.gophotonics.com/products/collimators/ipg-photonics/50-152-p30-001277), ~02:52), which
would give a beam of about 15 mm on a single-mode fiber (estimate). **Don't buy it.** M6860's listing photos show the fiber ending in a collimator-type head (`parts.csv` L2's note), and
IPG's quote says single-mode lasers up to 400 W come with a 5 mm affixed collimator; on arrival, read its label (the beam itself is measured at S2, in the closed box, by the focus ladder). If the backup arrives without one, IPG's D25 f = 50 mm is quote-only, 2–6 weeks (estimate).

**L3, the scan head, SCANLAB hurrySCAN 25 (single point of failure: yes, but three US listings are live).**

| Option | Seller (location) | Price | Condition, returns | Delivery to 84602 | Source (read UTC) |
|---|---|---|---|---|---|
| `parts.csv` L3 | CDN Systems (Leander, TX) | US $1,286.29 or Best Offer + $53.73 UPS Ground | "Removed from a working system"; 30-day returns, buyer pays | Dec 14–19 | [eBay 358291508540](https://www.ebay.com/itm/358291508540) (02:41) |
| Second | Next Day Automation (Osseo, MN) | US $1,200.00 or Best Offer, free shipping | "1500W @ 1064nm, 25mm Aperture"; 30-day returns, buyer pays | Dec 12–16 | [eBay 403846449609](https://www.ebay.com/itm/403846449609) (03:01) |
| Third | Motion Constrained (Laporte, CO) | US $1,571.87 or Best Offer + $71.49 | "4 available"; 30-day returns, buyer pays | Dec 12–16 | [eBay 178238338055](https://www.ebay.com/itm/178238338055) (03:01) |
| New | SCANLAB | quote only, no lead published | | | [scanlab.de](https://www.scanlab.de/en/products/scan-systems/hurryscan) (~02:54) |

- **Time:** about 1 week: 3–6 days in transit, then 1–2 days on the bench (±15 V supply, the XY2-100 cable to the RTC4,
  the guide laser through it, mirrors inspected).
- **If it fails:** the second head, 0–1 week. Thorlabs' QS20XY-Y1 is **not** a substitute: it takes an analog ±5 V
  command, which the RTC4 doesn't give, and Thorlabs publishes no CW rating for its mirrors
  ([Thorlabs](https://www.thorlabs.com/dual-axis-vantagepro-r-galvanometer-scan-head-systems-22.5-degree-scan-angle?tabName=Specs), 02:48).

**L4, the f-theta lens, LINOS F-Theta-Ronar 4401-288-000-20, f = 254 mm (single point of failure: partly).**

| Option | Seller (location) | Price | Condition, returns | Delivery to 84602 | Source (read UTC) |
|---|---|---|---|---|---|
| `parts.csv` L4 | Maverick Industrial Sales (Baroda, MI) | US $539.99 or Best Offer, free shipping | "30-day warranty"; 30-day returns, seller pays | Dec 14–18 | [eBay 298724791756](https://www.ebay.com/itm/298724791756) (02:41) |
| Second | a seller in Milan, MI | US $299.99 or Best Offer, free shipping | 30-day returns, buyer pays | Dec 14–19 | [eBay 267580930595](https://www.ebay.com/itm/267580930595) (03:01) |
| New, the same lens | DigiKey | $1,821.92 | "In-Stock: 9"; "**Last Time Buy Date: 12/23/2026**" | ships in 1–2 business days | [digikey.com](https://www.digikey.com/en/products/detail/excelitas-technologies/4401-288-000-20/11698282) (02:46) |
| New, f = 254 mm, 1064 nm, M85 × 1 | Edmund Optics #15-182 | $856.95 | "CLEARANCE 2 In Stock" | parcel | [edmundoptics.com](https://www.edmundoptics.com/p/254mm-fl-1064nm-edmund-optics-f-theta-lens/46916/) (02:45) |
| New | Thorlabs FTH254-1064 | $1,559.61 | "In Stock Overseas"; "Transfers between locations typically take 3-4 weeks" | 3–4 weeks | [thorlabs.com](https://www.thorlabs.com/item/FTH254-1064) (02:45) |

- **Time:** about 1 week. Check the thread and measure the head's own objective with the guide laser first: if the
  objective is near 254 mm, the lens is the spare.
- **If it fails:** the second used lens, or DigiKey's new one before 2026-12-23.

**L5b, the scan card, SCANLAB RTC4 PCIe (single point of failure: yes).**

| Option | Seller (location) | Price | Condition, returns | Delivery to 84602 | Source (read UTC) |
|---|---|---|---|---|---|
| `parts.csv` L5b, "2014 RTC4 PCIe" | theGrandHub (Sacramento, CA) | US $400.00 + $8.80 | 30-day returns, buyer pays | Dec 15–22 | [eBay 366737163447](https://www.ebay.com/itm/366737163447) (02:42) |
| Second, "Used & Tested … RTC4 V1.1" | DailyMart_Store (South El Monte, CA) | US $605.50 or Best Offer, free shipping | "More than 10 available"; 60-day returns, seller pays. **PCI or PCIe isn't in the title: check before buying** | Dec 15–22 | [eBay 157071393653](https://www.ebay.com/itm/157071393653) (02:43) |
| RTC5 PCIe with 3D option (`parts.csv` L5) | CDN Systems (Leander, TX) | US $1,499.99 or Best Offer + $20.56 | last one; 30-day returns. Its head port is SL2-100, so the hurrySCAN 25 needs SCANLAB's XY2-100 converter (quote) | Dec 14–17 | [eBay 358030746607](https://www.ebay.com/itm/358030746607) (02:41) |
| New | SCANLAB RTC5/RTC6 plus converter | quote only | | | [scanlab.de rtc6](https://www.scanlab.de/en/products/control-electronics/rtc6) (~02:54) |

- **Time:** about 1–1.5 weeks; a day on the bench with SCANLAB's public RTC4 package (its 64-bit DLL), driving the head.
- **If it fails:** the second card (a day, if bought with the first). After that, the RTC5 and converter by quote, or a
  Teensy XY2-100 controller, which is weeks of firmware ([`control/README.md`](control/README.md) §6).
- Non-eBay dealers had no RTC4 or RTC5 that drives XY2-100 (OCO Industrial and Next Day Automation searched, 02:51–02:52).

**G5, the trace O₂ analyzer (single point of failure: yes; it gates every build on chamber O₂).**

| Option | Seller (location) | Price | Condition, returns | Delivery to 84602 | Source (read UTC) |
|---|---|---|---|---|---|
| `parts.csv` G5, Alpha Omega Series 3000 | Surplus Asset Holdings (Galion, OH) | US $650.00 or Best Offer + $27.65 | "USED"; last one; 30-day returns, buyer pays | Dec 14–19 | [eBay 327057111430](https://www.ebay.com/itm/327057111430) (02:42) |
| Second, Teledyne 3190, 4–20 mA | 4D Controls (Denver, CO) | US $779.00 or Best Offer, free shipping | "2 Year Warranty"; last one; 60-day returns, seller pays | Dec 15–22 | [eBay 267812014705](https://www.ebay.com/itm/267812014705) (02:43) |
| Non-eBay, Teledyne 316RAI20-2, 0–10 ppm to 25 %, 4–20 mA, two relays | OCO Industrial (El Paso, TX) | $2,637.45 | "1 in stock"; 30-day money back; the fuel cell's age isn't stated | parcel, 17 lb | [ocoindustrial.com](https://ocoindustrial.com/search?q=oxygen+analyzer) (02:55) |
| New, Alpha Omega Series 3000 | Process Insights' store (Houston, TX) | $5,620.00 | no stock or lead text; Instrumart: "Call for availability." | | [store](https://process-insights.myshopify.com/products/series-3000-trace-oxygen-analyzer) (02:48) |
| New, AII GPR-1200 | Instrumart | from $5,000.00 | "Usually ships in 4-6 weeks" | | [instrumart.com](https://www.instrumart.com/products/46243/aii-gpr-1200-oxygen-analyzer) (~02:47) |

- **Time:** about 1–1.5 weeks, plus a certified span gas (lead time not checked). A used electrochemical cell may be
  spent; the cell's age is not stated on either listing.
- **If it fails:** the second unit; then OCO's Teledyne, 1–1.5 weeks; then a new AII at 5–7 weeks.

**MON5, acoustic emission (single point of failure: no).** `parts.csv`'s listings ship from China (Dec 31 to Jan 13):
PXR15 and PXR15I sensors, which are PRC-made and were excluded here until 2026-12-11 (they are candidates again:
[`sourcing/2026-12-11-prc-candidates.md`](sourcing/2026-12-11-prc-candidates.md)), and a used PAC R15α at US $899
([eBay 406195794085](https://www.ebay.com/itm/406195794085), 02:42). The PAC 1220A preamp is in Simi Valley, CA, at
US $169, no returns, Dec 12–15 ([eBay 265784120409](https://www.ebay.com/itm/265784120409), 02:42). New R15α, PreAmp
One and R15I-AST (MISTRAS) and VS150-RIC (Vallen) are quote-only. AE isn't needed for the first coupons, so ask for
quotes and keep it off the critical path.

**Safety parts.** `parts.csv` S1 notes an open-box Omron G9SE-201 on eBay with no returns. Buy safety relays and
interlock switches new from an authorized distributor instead: DigiKey has the G9SE-201 ("In-Stock: 219"), the
D4NS-2CF ("In-Stock: 354") and the D4DS-K1 key ("In-Stock: 68"), read 02:46–02:53 ([§2](#2-new-long-lead-items)).

### 1.3 The two cases

| Item | Case A: the best listing works | Case B: it fails its bench test |
|---|---|---|
| L1 laser | tested by about week 2–3 | backup bought on day 0: +1 week, at 200 W. Bought after the failure: +2–3 weeks. No used laser works: new IPG, 12–15 weeks |
| L3 scan head | tested in week 1 | second head on hand: +0–2 days; otherwise +1 week |
| L4 lens | in week 1 | the second lens or the head's objective: +0; DigiKey new until 2026-12-23: +1 week |
| L5b RTC4 | tested in week 1–2 | second card on hand: +1 day; otherwise +1–1.5 weeks; no RTC4 at all: SCANLAB quote, or weeks of firmware |
| G5 O₂ analyzer | in week 1, cell checked with span gas | second unit: +0; OCO's Teledyne: +1–1.5 weeks; new: +5–7 weeks |
| L2, MON5 | not needed | not needed |

### 1.4 What to buy on day 0

Since calendar time is the constraint, buy the first choice and the backup of every single point of failure together:
M6860 and the Houston YLR-200-SM-EOS; two hurrySCAN 25s (CDN Systems, Next Day Automation); two LINOS lenses; two RTC4
cards (once the second is confirmed PCIe); the Alpha Omega and the Teledyne analyzers. At the listed prices that is
about **$11,000–11,600** with freight (two LTL legs at $300–600 each, estimate), of which the backups are about
$5,600–5,900. The backups become FT-1's spares or carry over to PR 266's machine. Each purchase is under the $3,500
card limit, but they need several cards ($10,000 a month each), and whether eBay can go on a BYU card is still an open
question for Purchasing ([`day0/README.md`](day0/README.md) §4).

## 2. New long-lead items

Read 02:40–03:06 UTC today. No item below is confirmed PRC-made (since 2026-12-11 that no longer rules an item out; origin is still recorded). Most pages give no country of origin, so where a page
states one it is listed. Items in stock with next-day or 1–5 day shipping are left out; `parts.csv` has them.

| `parts.csv` | Item | Vendor, part number | Price | Stock or lead (exact text) | Read | Source |
|---|---|---|---|---|---|---|
| L8b | Chamber window, Ø100 × 5 fused silica, NIR II, λ/10 | Edmund Optics #29-606 | $905.00 | "**CONTACT US**", no lead published | 02:53 | [edmundoptics.com](https://www.edmundoptics.com/p/100mm-dia-5mm-thick-nir-ii-10-fused-silica-window/55525/) |
| L8b alt | Ø100 × 2, NIR II, λ/4 | Edmund #29-621 | $755.00 | "CONTACT US" | 03:02 | edmundoptics.com |
| L8b alt | Ø100 × 2, uncoated, λ/4 | Edmund #20-159 | $455.00 | "2 In Stock" | 03:00 | edmundoptics.com |
| L8b slide | Ø100 × 1 fused silica cover slide | University Wafer ID 1943 | $67.98 | "482 available"; filed under JGS2, a Chinese grade name, so **possibly PRC-made**, which no longer rules it out (2026-12-11); Esco P140040 and Edmund #20-159 stay the alternatives with a stated origin | 03:02 | [universitywafer.com](https://buy.universitywafer.com/products/fused-silica-substrate-id-1943) |
| L9 | Water-cooled beam dump for the power check | EKSMA 990-0820 | $376 | "**Out of stock**" | 02:40 | [eksmaoptics.com](https://eksmaoptics.com/optical-systems/beam-dumps/water-cooled-beam-dump-990-0820/) |
| L9 alt | Water-cooled 5 kW beam dump, Ø50 | Ophir BD5000W-BB-50 (7Z17206) | $2,744 | "In Stock" | 03:04 | ophiropt.com |
| M1d | Recoater stage | Zaber X-LSM150B-E03 | $3,004 | "Lead Time: 1-5 Days"; "Due to holidays, Zaber's lead times may be longer than advertised until Jan 4, 2027. We will be closed Dec 25, Dec 28, and Jan 1 and have limited service from Dec 24 — Jan 1." | 03:01 | [zaber.com](https://www.zaber.com/products/linear-stages/X-LSM-E/details/X-LSM150B-E03) |
| M2 | Piston stage | Zaber X-VSR20A-E01 | $3,025 | "Lead Time: 1-5 Days" (the same notice) | 02:40 | [zaber.com](https://www.zaber.com/products/vertical-stages/X-VSR-E/details/X-VSR20A-E01) |
| E1 | The chamber: 304 box 16 × 12 × 8 in. | Saginaw SCE-16EL1208SSLP (Solutions Direct) | $694.24 | **no stock or lead text** | 03:02 | [solutionsdirectonline.com](https://www.solutionsdirectonline.com/saginaw-control-engineering-16x12x8-304-stainless-steel-wall-mount-electrical-enclosure-sce-16el1208sslp) |
| P1 | Glovebox for powder | Cleatech 2100-2-E | $2,730.00 | no stock or lead text | 03:01 | [cleatech.com](https://www.cleatech.com/product/isolation-laboratory-gloveboxes/) |
| G1b | Rotameter, 40–400 SCFH air | Dwyer RMC-104 (Global Test Supply) | $180.54 | "**1 to 2 Weeks**" | 02:40 | [globaltestsupply.com](https://www.globaltestsupply.com/product/dwyer-rmc-104-10-inch-scale-flow-meter-40-400-scfh-air) |
| G6, S4 | O₂ transmitters, chamber and room (2) | Macurco OX6 (Kele) | $747.45 | "3 IN STOCK"; Kele's facet "Country of Origin: US" | 02:57 | [kele.com](https://www.kele.com/product/sku?kid=OX6) |
| G8 (optional) | Sample pump | Alpha Omega PMP-24 (Instrumart) | $791.00 | "Usually ships in 6-8 weeks" | 02:58 | [instrumart.com](https://www.instrumart.com/products/45835/aoi-pmp-24-sample-pump) |
| MON1 | Layer camera | Raspberry Pi HQ Camera SC1220 (DigiKey) | $50.00 | "In-Stock: 0", "**90 expected in stock on 28-Dec-2026**"; Adafruit "Out of stock"; the M12 version (SC0870) is listed at PiShop | 02:49 | [digikey.com](https://www.digikey.com/en/products/detail/raspberry-pi/SC1220/12339164) |
| MON2 | Mounted white LEDs (2) | Thorlabs MCWHL7 | $252.63 | "Lead Time" (an inquiry form, no date); MWWHL4 the same | 02:43 | [thorlabs.com](https://www.thorlabs.com/item/MCWHL7) |
| MON4 | Si photodiode | Thorlabs PDA36A2 | $400.01 | "Lead Time" (inquiry); PDA100A2 and PDA10A2 the same | 02:45 | [thorlabs.com](https://www.thorlabs.com/item/PDA36A2) |
| H2b, H5 | PID controllers (2) | AutomationDirect SOLO SL4848-VR-D | $143.00 | "4 Available"; "Country Of Origin: INDIA" | 02:57 | [automationdirect.com](https://www.automationdirect.com/pn/SL4848-VR-D) |
| H2b | 600 W 24 V supply | Mean Well HRP-600-24 (TRC Electronics) | $153.19 | "143 in stock, ready to ship"; "Known Country of Origin: Taiwan" | 02:46 | [trcelectronics.com](https://www.trcelectronics.com/products/mean-well-hrp-600-24) |
| S2 | Laser safety glasses (2) | Thorlabs LG1 | $217.47 | "Today". Its OD at 1070 nm sits at the edge of its band ("950 - 1070 nm OD7+", catalog snippet): the LSO should confirm the EN 207 rating for 400 W CW | 02:43 | [thorlabs.com](https://www.thorlabs.com/item/LG1) |
| — | AlSi10Mg powder, 1–5 kg | none found with a published US price and stock | — | MSE Supplies now lists only 6061 and 7075 ("Ready to ship", from $195.95) | 02:54 | [msesupplies.com](https://www.msesupplies.com/products/mse-pro-alsi10mg-aluminum-based-metal-powder-for-additive-manufacturing-3d-printing) |

Everything else checked from DigiKey (Omron, Phoenix Contact, Sensata, Crydom, the MCC 134) and McMaster showed stock
or next-day delivery, and Zaber's supply shows 1–5 days. Factory lead times DigiKey shows (Omron G9SE-201 17 weeks, D4DS-K1 15 weeks,
Crydom D1D20 8 weeks) only bind once the distributor's stock runs out.

**What this means:** order the Zaber stages before about Dec 18; buy the in-stock Ophir dump rather than wait on EKSMA;
ask Edmund for #29-606's lead on day 0 and hold #20-159 as the fallback window (uncoated, so more reflection loss); take
the PiShop M12 HQ camera or wait for DigiKey's Dec 28 stock; ask Thorlabs for the MCWHL7 and PDA36A2 leads (they are
FT-1 monitoring, not needed for the first coupons). Two items with no stock text, **the Saginaw box and the glovebox**,
are on the critical path and need a call on day 0. Powder needs a quote or the lab's own stock.

## 3. Xometry, part by part

### 3.1 The answer

- **In principle Xometry can make every made piece except MK-27e, the hand-cut wire-cloth screen pack.** It publishes
  CNC milling and turning, sheet metal, sheet cutting, laser tube cutting, Type II black anodize, inserts and dowel pins,
  and a wire-EDM service. MK-17 (a rod collar) and MK-27f (a dowel pin) are bought.
- **Not all of it by instant quote.** About 40 of the 62 FT-1 and FT-1T3 pieces look instant-quotable (33 milled or
  turned, 7 sheet). The other 19 need a manual review or an RFQ (table below).
- **Lead times Xometry publishes** (not quotes): CNC standard 3–7 business days, expedited 3–4, Rush from 1 business day
  for qualifying parts; sheet metal standard 3 business days (its expedite table says 4–5); then 2-day or overnight
  shipping. Speed is chosen per order, not per part, so the fast and slow groups go in separate quotes. Manual-review
  time isn't published, and Xometry says expediting may not be offered.
- **Untick "International".** Xometry's Standard and Least Expensive tiers can be made abroad, China included; Expedite
  and Rush are made in its US network.

### 3.2 Xometry's terms that decide the route

| Topic | What Xometry publishes | Source (read UTC) |
|---|---|---|
| Tiers | "Standard" (domestic or international); "Fast/Fastest" "made domestically within our US Partner Network"; "Rush" for qualifying CNC parts, "shipments in as little as 1 business day" | [KB 681](https://community.xometry.com/kb/articles/681-learn-more-about-lead-time-and-delivery-options) (02:42) |
| Speed per order | "if you choose 'Fastest', all of the parts in your quote will be expedited"; "we may not be able to make parts any faster than our Standard option" | KB 681 |
| Expedite bands | CNC 3–4 business days; sheet metal 4–5 | [FAQ](https://www.xometry.com/resources/blog/answers-to-most-frequently-asked-questions/) (~02:54) |
| Tolerances | "tolerances as tight as ±0.001” will automatically quote"; "sub ±0.001" requirements can be manually requested for engineering review"; default ±0.005 in. metals, ±0.010 in. plastics | [Subprocesses](https://www.xometry.com/resources/blog/cnc-subprocesses-and-tolerances/) (~02:44); [standards](https://www.xometry.com/manufacturing-standards/) (~02:41) |
| Drawings | needed for "GD&T callouts, tap sizes, inserts, surface roughness requirements better 125Ra µin" and all tolerances; where model and drawing disagree and nobody answers, the part is made to the model | [KB 690](https://community.xometry.com/kb/articles/690-model-drawing-and-quote-discrepancies) (02:45) |
| Finish | auto-quotes "down to 16μin Ra" | [Precision CNC](https://www.xometry.com/capabilities/cnc-machining-service/precision-cnc-machining/) (~02:44) |
| Wire EDM | "Instant pricing on Wire EDM machining", "in days, not months"; no tolerance, size or lead published; not in the CNC sub-process menu | [Wire EDM](https://www.xometry.com/capabilities/wire-edm-machining/) (~02:43); [KB 876](https://community.xometry.com/kb/articles/876) (02:43) |
| Materials | 6061 (tempers "on request"), stainless, PEEK; **no Macor** | [Materials](https://www.xometry.com/materials/) (~02:46) |
| Sheet gauges | 304: 0.030 and 0.036 in. are standard (no 0.031); 6061-T6 0.125 in.; 5052-H32 0.080 in.; no PEEK sheet | [Standard sheet sizes](https://www.xometry.com/sheet-cutting/standard-sheet-sizes/) (~02:45) |
| Tube | laser tube cutting, 304 from 0.500 in. OD × 0.035 in. wall; 6061 to 6 in. OD | [Tube sizes](https://www.xometry.com/laser-tube-cutting-services/standard-tube-sizes) (~02:47) |
| Inserts, pins | helical inserts, press-ins, dowel pins, PEMs, defined on the drawing | [KB 725](https://community.xometry.com/kb/articles/725-inserts) (02:43) |
| Files | one part per file; assemblies and floating bodies don't auto-quote | [KB 678](https://community.xometry.com/kb/articles/678-troubleshooting-common-quoting-issues) (02:45) |
| Origin | "Manufacturing in China is not available for ITAR quotes/orders or quotes/orders with DFARS or Domestic requirements" | [KB 849](https://community.xometry.com/kb/articles/849-where-does-xometry-make-its-parts) (02:42) |

### 3.3 Piece by piece

Groups (the lead-time bands are Xometry's published ranges, not quotes):

| Group | What | Xometry route | Likely quote path | Lead-time band |
|---|---|---|---|---|
| **A** | 6061 milled or turned, ISO 2768-m with nothing tighter than ±0.001 in., M2-M6 taps | CNC milling or turning | Instant, with a drawing for taps and tolerances | Standard 3-7 bd; Expedite 3-4 bd; Rush from 1 bd if offered; plus 2-day or overnight shipping |
| **A\*** | As A, with one feature at the ±0.001 in. edge or an H7 hole | CNC | Instant likely; may go to review | As A, or as B |
| **S** | 304, 5052 or 6061 sheet, laser-cut and bent | Sheet metal or sheet cutting | Instant, if the gauge is one of Xometry's standard gauges | Standard 3 bd (the expedite table says 4-5); anodize adds unpublished time |
| **B** | Sub-±0.001 in. size or form tolerance: H7 bores, 0/-0.021 or -0.025 ODs, ±0.02 heights, 0.01-0.02 mm flatness on seal or powder faces | CNC, precision | **Manual review** (drawing required) | Review time unpublished, then from 3 bd standard; expedite may not be offered |
| **C** | Wire-EDM bore and slot | Not in the CNC sub-process menu; wire EDM is marketed separately | **RFQ / manual review**, or a local EDM shop | Unpublished ("days, not months"); repo estimate 6-16 working days out and back |
| **D** | Tube stock (304 seamless 1/2 × 0.035 in.; 6061 3-3/4 × 0.125 in.) | CNC from "Custom" stock, or laser tube cutting plus in-house work | **Manual review**, or laser-tube instant quote for the cutting only | Unpublished |
| **E** | Macor | Not listed; "Custom" | **Manual review**; may not quote | Unpublished |
| **Buy / hand** | Catalog parts; hand-cut wire cloth | Buy; or Xometry presses the dowel pin into MK-27a | n/a | Vendor stock |

Pieces of S1, S2, FT-0 and FT-1 (the Ø40 coupons) and of FT-1T3, from [`fab/out/hours.csv`](fab/out/hours.csv):

| Piece | State | Qty | What | Group | Why / flags |
|---|---|---:|---|---|---|
| MK-01 | S1 | 1 | Box deck plate 306 × 245 × 10 | A | 27 holes, 15 taps; thickness ±0.05; flatness 0.1 |
| MK-09a | S1 | 1 | Scan-head flange plate 299 × 100 × 12 | A | flatness 0.05, square 0.05 (GD&T on the drawing) |
| MK-09c | S1 | 4 | Angle brackets | A | from angle; Xometry picks the stock |
| MK-09d | S1 | 1 | Head-plate top flange 72 × 359 | A | |
| MK-09e | S1 | 3 | Gussets | A | M5 taps |
| MK-09f | S1 | 1 | Far-side support plate | A | |
| MK-18a | S1 | 1 | Guide-laser target stand | A\* | height ±0.05, parallel 0.03 (0.0012 in.) |
| MK-18b | S1 | 2 | Target plate 80 × 80 × 1/8 in., black anodize | S | 6061-T6 0.125 is a standard gauge; Type II black is standard |
| MK-22a | S1 | 1 | Coaxial branch plate | A | |
| MK-22b | S1 | 1 | Collimator adapter: 84 mm flange, Ø35 sleeve sawn across both walls, bought collar (redrawn Dec 29; [`shop/mk-22b/`](shop/mk-22b/README.md)) | A\* | bore = the measured barrel (Blank A) + 0.03, +0.02/0; cut at BYU (117 EB), not quoted |
| MK-02a | S2 | 1 | Window ring Ø120, Ø100.5 seat, two face grooves | **B** | seat floor flatness 0.02 and Ra 0.8 in `fab/out/pieces.json`, which the drawing is drawn from (`fab/README.md`'s round-2 critical-tolerance table says 0.01 and 16 RMS; confirm which governs); base face 0.05; O-ring face grooves |
| MK-02b | S2 | 1 | Window flange, Ø88 bore, Ø91 spigot | A\* | recess 0.70 +0.05/0; concentricity 0.05 |
| MK-02c | S2 | 1 | Inner clamp ring | A | 12 taps M3 and M4 |
| MK-02d | S2 | 1 | Cover-slide holder base | A | pocket +0.10/0 |
| MK-02e | S2 | 1 | Cover-slide holder cover | A | |
| MK-10a | S2 | 1 | Beam tube Ø95 × 124.6, Ø92 counterbore, slit into half-shells | **D** | tube stock: CNC from bar or "Custom" tube (manual review), or laser tube cutting (6061 OD 3.75 in. is within ≤6 in.) plus lathe work; black anodize inside optional |
| MK-10c | S2 | 1 | Lens collar | A | bore +0.3/0, spigot -0.10/0 |
| MK-03 | FT-0 | 1 | Well block, Ø40 H7 | **B** | H7 (25 µm), cylindricity 0.01, ⊥ 0.02, top flatness 0.02, Ra 0.8, height ±0.02 |
| MK-03s | FT-0 | 4 | Macor standoffs 5/16 in. × 12.70 | **E** | Macor not listed; length ±0.02, four within 0.01 |
| MK-04 | FT-0 | 1 | Heater plate Ø39.8 | **B** | OD 0/-0.025; flatness 0.02; parallel 0.03 |
| MK-05 | FT-0 | 10 | Substrate discs Ø39.8 × 6 | **B** | OD 0/-0.025; thickness ±0.03; flatness 0.02 |
| MK-06a | FT-0 | 1 | Piston rod, 304 seamless tube | **D** | seamless 1/2 × 0.035 in. (at Xometry's laser-tube minimums); OD chosen 0.497-0.501 in.; 16 RMS gland zone; ends square 0.05; Ø2.5 hole and notches. Laser tube cutting can cut it to length with the hole and notches; sorting and polishing stay in-house. A rod turned and drilled from 304 bar would have no seam, but that's a design change |
| MK-07 | FT-0 | 1 | Rod gland plate, 2 × AS568-112 | **B** | throat +0.05/0; grooves concentric 0.03; top face flatness 0.02 at Ra 0.4 (face seal); groove 32 RMS |
| MK-11a | FT-0 | 1 | Slot nozzle 45 × 4 | A | |
| MK-11b | FT-0 | 1 | Exhaust collector | A | |
| MK-16 | FT-0 | 1 | Overflow cup | A | |
| MK-17 | FT-0 | 1 | Rod collar | Buy | Ruland MCL-8-A class |
| MK-17b | FT-0 | 1 | Lead terminal bracket, 5052-H32 0.080 in., bent | S | 0.080 is a standard 5052 gauge |
| MK-19 | FT-0 | 3 | Port rings (camera and two light ports) | **B** | face flatness 0.02 at Ra 0.4 inside the groove; seat flatness 0.02 |
| MK-20a | FT-0 | 1 | Camera post foot (turned) | A | |
| MK-20c | FT-0 | 3 | Scheimpflug wedges 1.7°, 3.4°, 2.3°, black anodize | A | three different parts, so three files; Type II black is standard |
| MK-08a | FT-1 | 1 | Hopper wall A, 304, 0.030-0.031 in., bent | S | 0.030 is a standard gauge; slot set by shims after riveting in-house |
| MK-08b | FT-1 | 1 | Hopper wall B, rivet flanges | S | as MK-08a |
| MK-08c | FT-1 | 1 | Cord clamp | A | M2 taps |
| MK-08d | FT-1 | 1 | Hopper arm | A | |
| MK-08e | FT-1 | 1 | Carriage bracket | A | |
| MK-12 | FT-1 | 1 | Stage shield 217 long, 304 "0.036 in. class", bent | S | 0.036 is a standard Xometry gauge. **SendCutSend lists 0.030 and 0.048 but not 0.036** (see [3.4](#34-what-needs-an-rfq-and-where-else-to-send-it)) |
| MK-15a | FT-1 | 1 | Piston-stage bracket plate 180 × 297 | A | |
| MK-15b | FT-1 | 1 | Riser | A | 8 taps |
| MK-15c | FT-1 | 1 | Rod-end block, saw slit | **B** | rod bore +0.05/0 ⊥ to the base 0.02; +x face flat 0.02, Ra 1.6 |
| MK-06c | FT-1T3 | 1 | Rod, T3 bed | **D** | as MK-06a; five notches |
| MK-06d | FT-1T3 | 1 | Rod, Ø25 bed | **D** | as MK-06a; no notches |
| MK-24 | FT-1T3 | 1 | T3 well block 136 × 91 × 40 | **C** (+B) | 112.2 × 51.2 R5 bore +0.03/0, walls ⊥ 0.02 over 40, Ra 1.6; 5 × 57 slot through 40 beside a 1.9 mm wall; top flatness 0.02, Ra 0.8, height ±0.02. Option: order the milled block without the bore and slot (A\*), then wire EDM locally |
| MK-24s | FT-1T3 | 4 | Macor standoffs | **E** | as MK-03s |
| MK-25 | FT-1T3 | 1 | T3 heater plate 112 × 51 × 24 | **B** | outline 0/-0.03; 4.0 H7 dowel holes; flatness 0.02; rope groove (keyseat cutter) |
| MK-26 | FT-1T3 | 4 | T3 substrates 112 × 51 × 6 | **B** | outline 0/-0.03; thickness ±0.03; flatness 0.02, Ra 1.6 |
| MK-27a | FT-1T3 | 1 | Slot nozzle body 135 × 28 | A\* | slot height ±0.05; flatness 0.03; 37 holes (Ø1.5 distributor); M2; screen groove 3.1 × 0.5. The 4 H7 for the pin (12 µm band) probably trips review: call it as a press fit for the Ø4 m6 pin, or have Xometry fit the pin (KB 725) |
| MK-27c | FT-1T3 | 1 | Exhaust collector body 135 × 20 | A | opening ±0.05; flatness 0.03; 0.8 mm lands (a DFM flag is possible) |
| MK-27b | FT-1T3 | 1 | PEEK base plate, 2.0 mm, groove 0.5 deep | A | PEEK by CNC (not sheet-cut); thickness 2.00 ±0.05 (±0.002 in.) must be on the drawing, since plastics default to ±0.010 in. |
| MK-27d | FT-1T3 | 1 | PEEK base plate, 2.0 mm | A | as MK-27b |
| MK-27e | FT-1T3 | 1 | Screen pack, 100 and 12 mesh 304 cloth | Hand | not a Xometry material or process; 35 min in-house |
| MK-27f | FT-1T3 | 1 | Ø4 × 12 m6 dowel pin | Buy | or installed by Xometry in MK-27a |
| MK-28a | FT-1T3 | 1 | T3 hopper wall A, 304, 0.030-0.031 in., bent | S | as MK-08a |
| MK-28b | FT-1T3 | 1 | T3 hopper wall B | S | as MK-08a |
| MK-28c | FT-1T3 | 1 | T3 cord clamp | A | M2 |
| MK-28d | FT-1T3 | 1 | T3 hopper arm | A | |
| MK-28e | FT-1T3 | 1 | T3 carriage bracket, 127 tall | A | |
| MK-29a | FT-1T3 | 1 | Ø25 sleeve | **B** | OD 0/-0.025; Ø25 H7 (21 µm); concentric 0.02; length ±0.02 |
| MK-29b | FT-1T3 | 10 | Ø25 discs | **B** | OD 0/-0.021; thickness ±0.03; flatness 0.02 |
| MK-29c | FT-1T3 | 1 | Ø25 heater plate | **B** | OD 0/-0.021; flatness 0.02 |
| MK-29d | FT-1T3 | 2 | Hopper outlet inserts | A | |
| MK-30 | FT-1T3 | 1 | T3 overflow cup | A | |

**Counts:** A 29, A\* 4, S 7 (about 40 instant); B 12, C 1, D 4, E 2 (19 to review or RFQ); bought or by hand 3.
The B pieces are FT-0's well block, heater plate and discs, the window ring, the rod gland, the port rings, the rod-end
block, the T3 plates and the Ø25 set, so the beds' critical path runs through Xometry's manual review or a local shop.

### 3.4 What needs an RFQ, and where else to send it

| Need | Pieces | Utah shops (none contacted; none publishes a lead time) | Online |
|---|---|---|---|
| **Wire EDM** | MK-24's 112.2 × 51.2 R5 bore and 5 × 57 slot through 40 mm of 6061 | Petersen Inc., Precinmac (Ogden): "Wire & Sinker EDM (13" X 10" X 11")", so MK-24 fits ([precinmac.com](https://www.precinmac.com/petersen), ~02:54); Innovative Precision (Ogden): wire and sinker EDM ([IQS Directory](https://www.iqsdirectory.com/profile/innovative-precision-60251/), ~02:54); Paramount Machine (Salt Lake City) lists wire EDM only in an interview, not on its site | eMachineShop: wire EDM "instant quotes", "U.S.-Based Manufacturing" ([emachineshop.com](https://www.emachineshop.com/edm/), ~02:53); Fictiv: "As fast as 7 days" but has a China region ([fictiv.com](https://www.fictiv.com/cnc-machining-service/electrical-discharge-machining), ~02:53) |
| **Tight tolerances and seal faces** (H7 bores, 0/-0.025 ODs, 0.01–0.02 mm flatness, Ra 0.4–0.8) | the 12 B pieces | a precision CNC shop such as Paramount Machine or Petersen; surface grinding at Superior Grinding & Sales (Salt Lake City) or Baugh Machine (Roy), from [Thomasnet's Utah grinding list](https://www.thomasnet.com/suppliers/utah/all-cities/grinding-36120558) (02:47). No lapping shop was found on the Wasatch Front. Or the lab's own shop, which the fab/ programs are written for | Protolabs: CNC standard 3 days, "Manufactured in the USA" network 5, 9 or 13 days ([protolabs.com](https://www.protolabs.com/help-center/lead-times/), ~02:52) |
| **Tube stock** | MK-06a, -06c, -06d (304 seamless ½ × 0.035 in.), MK-10a (6061, 3¾ × ⅛ in.) | the lab's lathe, from tube bought at McMaster or Speedy Metals | Xometry laser tube cutting for length, hole and notches, then polishing in-house |
| **Macor** | MK-03s, MK-24s standoffs | the lab's shop, or turned from rod | not on Xometry's material list |
| **Sheet** | MK-08a/b, MK-28a/b (304, 0.030 in.); MK-12 (304, 0.036 in.); MK-17b; MK-18b (black) | **OSH Cut (Spanish Fork)**: "about 3 business days", "as quick as 1 business day"; 304 2B starts at 0.036 in., so MK-12 only ([oshcut.com](https://www.oshcut.com/faq), ~02:50) | **SendCutSend**: cutting ships in 2–4 business days, bending +1–2, black anodize +1–3; 304 in 0.030 but not 0.036 in. ([sendcutsend.com](https://sendcutsend.com/faq/what-are-standard-production-times/), ~02:51) |
| **Black anodize** | MK-18b, MK-20c | Pioneer Metal Finishing (Salt Lake City): Type II and III ([pioneermetal.com](https://www.pioneermetal.com/locations/salt-lake-city-ut/), ~02:50) | Xometry Type II black is a standard finish |

### 3.5 What can't be checked without uploading CAD

1. Whether each piece auto-quotes or goes to review: DFM flags such as MK-24's 1.9 mm wall beside the slot, MK-27a's
   1.3 mm from counterbore to end, MK-27c's 0.8 mm lands, 40 mm-deep R5 corners, the Ø1.5 distributor holes and MK-25's
   rope groove; and whether the A\* features (±0.001 in., the 4 H7 for the pin) trip a review.
2. Price, per piece and per quantity.
3. Which lead-time options are offered per order, and how many days, and how long a manual review takes.
4. Whether a supplier with wire EDM picks up MK-24 under "No Preference", or it needs an RFQ.
5. Whether Xometry sources seamless 304 tube or 3¾ × ⅛ in. 6061 tube, and whether Macor quotes at all.
6. The days that black anodize adds, and the 6061 temper (the drawings call T6511 bar and T651 plate).

### 3.6 What to prepare before uploading (day 0–2)

- **One STEP per piece.** The repo has only the assembly STEPs (`cad/out/ft-0.step`, `ft-1.step`, `ft-1v.step`,
  `ft-1-thorlabs.step`). `fab/parts.py` builds every piece but writes BREP to scratch, so a per-piece STEP export is a
  small addition. MK-20c is three different wedges, so three files.
- **A supplier drawing per piece.** `fab/drawings/MK-*.pdf` are process sheets: overall sizes, holes by letter without
  positions, tolerances as text notes, and internal notes (route, hours, an EDM cost estimate, "not checked by a
  person"). A supplier drawing puts thread callouts, GD&T and Ra on the features, keeps the ISO 2768-m block, and leaves
  the shop notes out.
- **Settle MK-02a's seat floor first:** `fab/README.md`'s round-2 table of critical tolerances says 0.01 mm and 16 RMS; `fab/out/pieces.json` and the drawing
  say 0.02 mm and Ra 0.8.
- **Sheet parts** already have flat DXFs in `fab/out/dxf/`.
- **Split the orders:** A and S at Expedite in one quote, B, D and E in another, International unticked.

## 4. Schedule

### 4.1 Assumptions

- **Week 0 is the week the orders and the day-0 requests go out.** If that is Monday 2026-12-14, weeks 1 and 2 are the
  holiday weeks (Dec 21–Jan 1): carriers don't deliver on Dec 25 or Jan 1, Zaber is closed Dec 25, 28 and Jan 1, and
  BYU's offices may be slow (not from a BYU page). The used parts land before then if bought this week.
- **Two people full time**, as in [`fab/README.md`](fab/README.md)'s plan, where FT-1's first coupons come at 3.5
  weeks expected (4.6 high) with all machining in the lab's shop; one person gives 5.5 weeks.
- **Machining split** as in [3.4](#34-what-needs-an-rfq-and-where-else-to-send-it): the ordinary pieces at Xometry
  Expedite or OSH Cut/SendCutSend, the B pieces in the lab's shop (FT-1's seven: about 40 h expected, 19 h low, 70 h
  high, plus about 15 h for the two tube pieces and the Macor standoffs, from `fab/out/hours.csv`), MK-24's EDM at an Ogden shop (`fab/` assumes 6–16 working days after milling).
- **Buy the doubles of [1.4](#14-what-to-buy-on-day-0)** on day 0.
- **Building inside BYU** (section 5 covers outside).

### 4.2 Week by week, case A (the best listings work)

| Week | Hardware | Machining | Approvals and site (the `day0/` requests) | Milestone |
|---|---|---|---|---|
| **0** | Phone OCO about M6860 (stock, cooling, collimator, hours, back-reflection) and buy with freight; buy the backup laser and the doubled used parts; order Zaber, the window, the Ophir dump, the box, the glovebox, the safety parts, O₂ transmitters, gas parts, camera | Export per-piece STEPs; draw supplier drawings for the A and S pieces; upload to Xometry (Expedite) and SendCutSend/OSH Cut; book the lab's shop for the B pieces; send MK-24 to the EDM RFQ | **Send every `day0/` request on day 0**: LSO (§1), EHS and Fire Marshal (§2, with the questions below), Physical Facilities' circuit (§3), seller questions (§4), Purchasing (eBay on a card), the metal-AM lab's SOP and DHA (§5); ask the gas supplier for two size-300 argon cylinders | |
| **1** | Scan heads, lenses, RTC4s, O₂ analyzers arrive (eBay: Dec 12–22). PC with a PCIe slot; RTC4 package installed; heads driven, guide laser through each | A and S pieces back (3–4 business days + overnight); B pieces in the lab's shop (FT-0's well, plate, discs first) | Answer the LSO's and EHS's follow-up questions; electrician's visit | **S1**: box and head, guide laser on the deck. The box is bolted to the frame first, front feet whole and any foot over 0.1 mm shimmed; nobody leans on its lid ([box-feet](shop/box-feet/README.md)) |
| **2** | M6860 arrives by LTL; no-emission check (status, hours, guide laser). Backup laser arrives | B pieces done; MK-24 milled and sent for EDM | **LSO approval and circuit A needed by the end of this week** for the emission check | **S2**: window and beam tube |
| **3** | Emission check at low power into the Ophir dump, then power ladder (inside the 30-day window; in the closed box, S2); argon line, O₂ analyzer spanned | FT-1 stage parts assembled; hopper riveted | **DHA, SOPs and the AM permit** in review; field evaluation scheduled if the fire code official requires it before powder | **FT-0 rung 1**: bare-plate tracks |
| **4** | Powder in the glovebox; Class D extinguisher mounted; respirator fit tests done | | **Powder sign-off needed** (§319 permit, DHA, field evaluation if required) | **FT-0 rungs 2–3**: one powder layer, then at 200 °C |
| **5** | FT-1 stages in; recoater and piston commissioned | MK-24 back from EDM (6–16 working days) | | **FT-1 first coupons** (rung 4: 10 × 10 × 5 mm AlSi10Mg) |
| **6–7** | T3 bed in, 86 L/min line commissioned, gas sheet checked | T3 pieces done | | **FT-1T3 first bars** |

### 4.3 Case B (a used part fails, or an approval runs long)

| What slips | Found in | Effect on first coupons | What to do |
|---|---|---|---|
| M6860 fails its check, backup on hand | week 2–3 | **+1 week** (swap, recheck, re-run the power ladder at 200 W) → weeks 6–7 | return M6860 under its RMA |
| M6860 fails, no backup bought | week 2–3 | **+2–3 weeks** → weeks 7–8 | buy the Houston unit or the next live one |
| M6860 is gone when OCO is phoned | day 0 | backup becomes primary: about +1 week | buy the Houston unit, look again for a 300–400 W |
| No used laser works | weeks 2–4 | **new IPG: 12–15 weeks** → first coupons around mid-April to mid-May 2027 | send IPG's quote to a PO the day the second laser fails, or on day 0 as insurance |
| Head, RTC4, lens or analyzer fails | weeks 1–2 | +0–2 days with the double, +1–1.5 weeks without | |
| Xometry sends the B pieces to manual review, or the lab's shop is booked | week 0–1 | up to +1–2 weeks | a Wasatch Front precision shop, or more shop hours (`fab/README.md`) |
| The window (#29-606) has a long lead | day 0 | none if #20-159 is used first | uncoated Ø100 × 2 (2 in stock) |
| The LSO's approval or circuit A comes after week 2 | | day for day; after about week 6 the laser's **30-day return window** has closed untested | the no-emission check still runs; ask the seller about extending the window |
| The fire code official requires a UL 2011 field evaluation before powder | week 0–2 | **unknown**: no agency publishes a timeline | ask on day 0 which route applies; book an approved agency at once; run bare-plate tracks meanwhile |

### 4.4 The critical path

- **Case A:** day-0 requests → LSO approval and circuit A (end of week 2) → laser emission check inside its return
  window (week 3) → bare-plate tracks → **powder approvals** (DHA, the §319 permit, the field evaluation if required) →
  powder rungs → first coupons (week 5). The hardware is not on the critical path if the doubles are bought and the
  machining is split: the used parts land in weeks 1–2 and the made pieces by week 2.
- **Case B:** the laser is the critical path, from the day it fails.
- **In parallel, off the critical path:** the doubles' bench tests, the A and S pieces, the T3 bed's pieces and MK-24's
  EDM, the monitoring (camera, photodiode, AE), FT-1T3's gas line.

### 4.5 The gates and when each must close

| Gate (`day0/README.md`) | Needed for | Must close by |
|---|---|---|
| §4, Purchasing: can eBay go on a BYU card? | the used chain | day 0–1 (otherwise a Workday requisition, turnaround not published) |
| §4, the laser's seller: hours, cooling, collimator, back-reflection | buying M6860 | day 0 |
| §1, the LSO: registration, SOP, eyewear, training, and agreement that every step above the guide laser runs in the closed box (service with the box open is guide laser only, in a temporary controlled area posted with the NOTICE sign, and no barrier; `day0/safety-equipment.md`) | S2's first light, the laser's first emission (in the closed box) | end of week 2 |
| §3, Physical Facilities: 208/240 V 15 A two-pole circuit (and a chiller circuit if water-cooled) | the laser's emission check | end of week 2 |
| §2, EHS and the Fire Marshal: O₂ alarm, argon storage, cylinders | first argon flow | week 3 |
| §2, EHS and the Fire Marshal: DHA, SOPs, the AM permit, UL 2011 or field evaluation, Class D, respirators | first powder | week 4 |
| §4, the wire-EDM quote (MK-24) | FT-1T3 | week 2 |
| §4, the regulator's capacity at 100 std L/min | FT-1T3's 86 L/min line | week 5 |
| §5, the metal-AM lab's SOP and DHA as templates | speeds up §2 | week 1 |

### 4.6 Main risks

1. **M6860 isn't there, or fails.** Phone on day 0; buy the backup at the same time.
2. **The laser's 30-day window closes before the LSO and the circuit let it fire.** Send both requests on day 0.
3. **A field evaluation before powder, with no published timeline.** Ask the fire code official on day 0 which route
   applies to a lab-built machine, and book an approved agency then.
4. **Holidays.** Buy the used parts and the Zaber stages before Dec 18.
5. **Supplier drawings for 62 pieces don't exist.** Do the A and S pieces first (day 0–2), the B pieces in the lab's
   shop from its own process sheets.
6. **Water cooling.** If M6860 is water-cooled, a chiller and its circuit join the critical path.
7. **The window and the box have no published stock.** Call on day 0; the uncoated window is the fallback.

## 5. Site

### 5.1 What FT-1 asks of a site

From the repo ([`README.md`](README.md) §3.4, §3.7; [`day0/README.md`](day0/README.md);
[`control/README.md`](control/README.md) §2–3; `desktop-lpbf/safety.md`): a used 400 W CW 1070 nm Class 4 fiber laser
(label 200–240 VAC 10 A) in a sealed, interlocked 304 box; argon at 86 L/min while lasing, about 15 std m³ (530 ft³) a
build, from two size-300 cylinders on a manifold or a 180 L liquid cylinder; the box's exhaust through a HEPA to
building exhaust; a room O₂ monitor that closes the argon; a few hundred grams of AlSi10Mg, then 6061 and 7075, loaded in
a glovebox; a Class D extinguisher; about 440 W more on 120 V.

**Utah's codes today.** Utah adopted the **2024 IFC** as its State Fire Code from 2026-07-01 [S1], and the 2024 IBC and
IMC and the 2023 NEC as its construction code [S2]. Utah's IFC amendments don't touch §319 (additive manufacturing),
chapter 22 (combustible dust) or the gas permit tables [S3]. **BYU is a private university,** so its plan review and
inspection go to the local fire authority, Provo Fire & Rescue; a state campus (the U, USU, UVU) answers to the State
Fire Marshal [S18].

### 5.2 Requirements, inside a university and outside one

| Topic | Inside a university (BYU, Provo) | Outside (leased commercial or industrial space) | Code basis | Who signs off |
|---|---|---|---|---|
| **Power**: circuit A, 208/240 V 15 A 2-pole for the laser; B, 120 V 20 A; C, chiller if any | A Physical Facilities work order ("design and construction or project request"); PF designs, builds and maintains campus buildings, including small projects [S35]. No public timeline | A **licensed electrical contractor** [S19] under a **city electrical permit** with inspection (the city must inspect within 3 business days of a request, or the applicant may hire a listed third-party inspection firm) [S20] | **NEC 2023** [S2]. IPG asks for a ≤ 20 A breaker marked as the laser's disconnect ([`control/README.md`](control/README.md) §3) | PF and BYU's electrical-safety program (gated) / the city building official |
| **Argon cylinders and manifold** (2 × size-300, ~336 ft³ each [S44]) | EHS rules: "smallest size cylinder", strapped or chained [S38]. **No fire permit** below 6,000 ft³ | Same securing rules. **Permit only above 6,000 ft³** of inert gas on site (≈ 17 size-300 cylinders; partly full counts as full) | IFC 2024 §105.5.9 / Table 105.5.9; ch. 53 (§5301.1 with NFPA 55; §5303.5.3 securing; §5304.1 upright; §5305.7 transfers per CGA P-1) [S4][S5]; OSHA 1910.101(b) (CGA P-1-1965) [S33] | BYU EHS and Fire Marshal Office / local fire code official |
| **180 L liquid argon cylinder** | BYU's plan: "Do not store cryogens ... in non-ventilated rooms" [S38]. Ask whether one may stand in the lab | **Permit only above 60 gal inside** a building: one 180 L (47.6 gal) cylinder is under; a full spare beside it (95 gal) is over | IFC 2024 §105.5.11 / Table 105.5.11; §5501.1 (NFPA 55; inert cryogens per ANSI/CGA P-18); §5503.5.2 secure portable containers; §5504.2.2.3 ventilate per IMC [S4][S8] | same |
| **O₂ deficiency and room ventilation** | EHS (Health and Exposure Controls) for monitor placement and set points | The tenant, under UOSH (OSHA); the fire code official approves an O₂ alarm in place of ventilation | IFC 2024 §319.3.9: AM with inert gas needs "ventilation or gas detection ... in accordance with Section 5307": ventilation per §5004.3, or gas detection, or "where approved, an oxygen depletion alarm system" with audible and visible alarms in the room [S5][S6]. OSHA: < 19.5 % O₂ is oxygen-deficient [S31] | EHS / fire code official |
| **Box exhaust, HEPA, fume** | PF (exhaust connection) with EHS and the Fire Marshal Office | The landlord (roof or wall penetration), a **mechanical permit** and a licensed HVAC contractor [S19], the fire code official | IFC 2024 §2203.2 (dust-handling equipment "shall be listed"), §2203.3.1.1 (dust collectors outside buildings unless built to IMC 510 or the NFPA standards of Table 2205.1, e.g. NFPA 484), §2203.4.2 bonding [S7]; IMC 2024 §509.2 hazardous exhaust (labs excepted unless > 25 % LFL) [S14]; OSHA PEL for Al [S34] | Fire Marshal / fire code official; EHS / employer |
| **Class 4 laser controls** | BYU's Laser Safety program (the LSO's office): registration, SOP, training, eyewear, signs. **Its pages need a BYU login** [S37][S38] | The employer runs the program: appoint or contract an LSO (e.g. a BLS-certified CLSO [S52]), write the SOP, train, buy eyewear | ANSI Z136.1-2022 (current edition) [S30]; voluntary, but OSHA points to it [S26]. Enclosed and interlocked: **no controlled area in normal operation**; a **temporary controlled area** for alignment and service [S28] | LSO / the employer (UOSH enforces generally) |
| **State laser registration** | None | None | Utah has no non-ionizing radiation rules [S23]; R313-16-230 registers "ionizing radiation producing machines" only [S24] | — |
| **FDA (21 CFR 1040.10)** | Not "manufacturing" for a one-off built and run by its builders (FDA's reading of its Laser Notice 14) [S27] | same; it changes if the lab builds them "on a continuing basis" for others to run, or sells or gives one away [S27] | 21 CFR 1040.10 (`desktop-lpbf/notes/2026-11-20-safety-sources.md` §2) | — |
| **AM operational permit, listing** | BYU's Fire Marshal Office manages "authority-having-jurisdiction fire permits" [S38]; Provo Fire & Rescue is the local fire authority [S18] | The city's fire authority (Provo Fire & Rescue, Orem, Salt Lake City and so on) | IFC 2024 §105.5.1 (operational permit for AM) and §319.3: FT-1 is "industrial" AM because it uses an inert gas supply and combustible metal powder [S11]; **UL 2011 listing or a field evaluation by an approved agency** (§319.3.2) [S6]; possibly also §105.5.7, the combustible-dust permit [S4] | fire code official |
| **Aluminum powder**: testing, DHA, SOPs, emergency plan, training, housekeeping, bonding | Fire Marshal Office and EHS; BYU's metal-AM lab (an LPBF machine running aluminum) has the nearest DHA and SOPs [S38] | The fire code official, who approves the plans; the employer under UOSH | IFC 2024 §319.3.3–319.3.7, ch. 22 (§2203.1 1/32 in. dust layer, §2203.5, §2203.6 SOPs submitted for approval, §2203.7, §2203.8 annual training, §2205.1.1 DHA per NFPA 652 when required) [S6][S7]; NFPA 484-22 and 652-19 as referenced [S13]; NFPA 660-2025 is NFPA's current consolidated standard [S15][S16] | fire code official; EHS / employer |
| **Powder storage (MAQ)** | per control area, counting the building's other stock of the same class | same | IFC 2024 Table 5003.1.1(1): flammable solid 125 lb stored / 25 lb open use; water-reactive Class 2 50 / 10 lb; combustible dust "see Note p" (no number) [S9]. A few hundred grams is far under | fire code official |
| **Respirators, PPE** | BYU's Respiratory Protection program (gated) [S38] | The employer's written program, medical evaluation, annual fit test | OSHA 1910.134 (c)(1), (c)(2), (e)(1), (f)(2) [S31] | EHS / employer |
| **Class D extinguisher** | BYU's extinguisher program; yellow combustible-metal units are in BYU's science buildings [S38] | Buy and mount it | OSHA 1910.157(d)(6): ≤ 75 ft travel where metal powders are generated at least every two weeks [S32] | Fire Marshal / fire code official |
| **Occupancy** | Group B covers higher-education and research labs [S12], but IFC §319.3.12 puts industrial AM "only in the occupancy groups associated with manufacturing operation" [S6]: an AHJ call | B, F-1 ("Metals" is an F-1 use) or, if the powder creates a fire or explosion hazard, H-2 [S12] | IBC 2024 §304.1, §306.2, §307.4 [S12]; IFC §319.3.12 [S6] | building official and fire code official |
| **Zoning, lease, insurance** | — | A zone that allows light manufacturing or R&D (Provo has M1, MP, R&BP and PIC zones [S49]); the landlord's consent; insurance (no public source found) | city zoning code | city planning; landlord; insurer |
| **Powder waste** | BYU's Unwanted Lab Material Operations program (gated) [S38] | Utah DEQ generator rules: under 100 kg/month of non-acute waste is a very small quantity generator [S51] | Utah Admin. Code R315-262 [S51] | the generator |

### 5.3 Approvals that can gate the schedule

| # | Gate | Inside BYU | Outside | Published timeline |
|---|---|---|---|---|
| 1 | **UL 2011 listing or a field evaluation by an approved agency** (IFC §319.3.2) | Fire Marshal Office decides whether it requires one for a lab-built machine | the fire code official will require it before the permit | **None published.** The biggest unknown: a home-built machine has no listing, so a field evaluation by an approved agency is the code's route (an alternative-method approval by the official was not researched) [S6][S43]. NFPA 790 says a field evaluation "shall be completed at the final installation site", so it comes after installation and before first operation [S53] |
| 2 | **AM operational permit** (§105.5.1, §319.3.1) with SOPs, emergency plan and training approved (§2203.6–2203.8) and powder test reports or a DHA (§319.3.4, §2205.1.1) | BYU Fire Marshal Office, possibly with Provo Fire & Rescue | city fire authority | None found (Provo's pages unreadable). Salt Lake City Fire issues its hazardous-materials permits after an on-site inspection finds the business compliant, with the fee due at application and yearly (search extract) [S54] |
| 3 | **LSO approval**: registration, SOP, eyewear, training | the LSO's office (gated) | a contracted LSO | None published |
| 4 | **Respirator clearance**: medical evaluation and fit test before anyone opens the lid in one | BYU's respiratory program (gated) | the employer's program | None published; annual refit [S31] |
| 5 | **Circuit A (and C)** | PF work order | licensed electrical contractor + city electrical permit | Inspection within 3 business days of request or a third-party inspector [S20]. Salt Lake City: commercial first-review comments "within 30 days" (one city page says 21 business days), expedited first review in 10 business days at 2× the fee, inspections next business day if requested before 3 pm [S21][S22]. Utah's statutory plan-review deadlines (14 / 21 business days) cover residential projects only [S20] |
| 6 | **Exhaust connection** | PF + EHS | landlord + mechanical permit | same as row 5 |
| 7 | **Occupancy call** (B versus manufacturing, §319.3.12) | Fire Marshal Office / building official | building official + fire code official | None; settles at plan review |
| 8 | **Gas**: no permit for 2 cylinders or one 180 L liquid cylinder; a permit if a second dewar or > 6,000 ft³ is kept | EHS / Fire Marshal on location and the O₂ alarm approval | fire code official | None found |
| 9 | **Lease and zoning** | — | landlord; city planning if a use permit is needed | Orem: new commercial site plans may need Planning Commission and sometimes City Council (search extract) [S50] |

Not gates: state laser registration (Utah has none), FDA reporting (a one-off built and run by its builders isn't
"manufacturing"), and the argon and cryogenic permits at FT-1's planned inventory.

### 5.4 Inside BYU, or outside

- **Inside BYU**, the offices are the laser safety program (the LSO's office), Risk Management's EHS programs
  (respirators, electrical, waste), the Fire Marshal Office (permits, extinguishers) and Physical Facilities (circuits,
  exhaust). Their program pages need a BYU login, so their forms and timelines aren't public [S37][S38]. BYU's metal-AM
  lab, which runs aluminum on an LPBF machine, has the nearest DHA and SOPs to copy.
- **Outside**, the same work goes to: a landlord's consent (Class 4 laser, argon, metal powder, an exhaust
  penetration); a zone that allows light manufacturing or R&D (Provo has M1, MP, R&BP and PIC zones [S49]); city
  building, electrical and mechanical permits with licensed contractors [S19] (the city must inspect within 3 business
  days of a request, or a listed third-party inspector may [S20]); the fire department's AM permit, SOP approval and
  field evaluation; a contracted LSO [S52]; Utah OSHA's general-industry rules (a written respirator program) [S25][S31];
  and insurance, for which no public source was found.
- **Which is faster isn't knowable from public pages:** no BYU office, Provo department or field-evaluation agency
  publishes a timeline. Salt Lake City is the only city that does: commercial first review "within 30 days", expedited
  first review in 10 business days at twice the fee, inspections the next business day [S21][S22]. A leased unit
  already zoned for light manufacturing, with 208/240 V and an exhaust route, removes the circuit and the exhaust from
  the critical path; the AM permit and the field evaluation stay on it either way.

### 5.5 Not confirmed

BYU's own rules (every program page needs a login); any field evaluation's scope or timeline; Provo's fire and building
pages (they blocked both readers); the paywalled text of NFPA 484, 660 and 10 and of ANSI Z136.1-2022; Utah County gas
suppliers' sizes and delivery; insurance and lease terms.

## 6. Repo text this contradicts

Not edited in this pass; for a follow-up.

- **`parts.csv` L1:** the eBay listing was ended on 2026-12-06, "because the item is no longer available". The same
  unit is still listed on OCO Industrial's own store as SKU M6860, "1 in stock".
- **`parts.csv` L2:** IPG P30-001277 is a water-cooled D50, f = 120 mm, > 10 kW collimator, not a 5 mm one. M6860
  appears to keep its own collimator, so L2 can go once its beam is measured.
- **`README.md` §3.2** names Thorlabs' QS20XY-Y1 as the new alternative to the scan head. It takes analog ±5 V, which
  the RTC4 can't give, and Thorlabs publishes no CW rating for its mirrors.
- **MK-02a's seat floor:** `fab/README.md`'s round-2 table of critical tolerances says 0.01 mm and 16 RMS; `fab/out/pieces.json` and the drawing say 0.02 mm
  and Ra 0.8.
- **`fab/drawings/`** are process sheets with internal notes; suppliers need clean drawings and one STEP per piece.
- **`parts.csv` L9:** EKSMA's dump is out of stock; Ophir's BD5000W-BB-50 is in stock at $2,744.
- **`parts.csv` MON5:** the PXR15 and PXR15I sensors are PRC-made. Since 2026-12-11 that is a note of origin, not an exclusion.

## Sources

Listings and vendor pages are linked where they are cited above, with their read times (UTC, 2026-12-11). Site
sources:

| # | Source | Read |
|---|---|---|
| S1 | Utah Code 15A-5-103, effective 2026-07-01: https://le.utah.gov/xcode/Title15A/Chapter5/C15A-5-S103_2026050620260701.pdf | 02:42 |
| S2 | Utah Code 15A-2-103, effective 2026-07-01 (superseded 2027-01-01): https://le.utah.gov/xcode/Title15A/Chapter2/C15A-2-S103_2026050620260701.pdf ; version effective 2027-01-01: https://le.utah.gov/xcode/Title15A/Chapter2/C15A-2-S103_2026050620270101.pdf | 02:42 |
| S3 | Utah Code Title 15A ch. 5, State Fire Code Act (15A-5-102, Part 2 amendments): https://le.utah.gov/xcode/Title15A/Chapter5/C15A-5_1800010118000101.pdf | 02:43 |
| S4 | IFC 2024 ch. 1 (§105.5): https://codes.iccsafe.org/content/IFC2024V1.0/chapter-1-scope-and-administration | 02:43:47, tunnel |
| S5 | IFC 2024 ch. 53: https://codes.iccsafe.org/content/IFC2024V1.0/chapter-53-compressed-gases | 02:44:00, tunnel |
| S6 | IFC 2024 ch. 3 (§319): https://codes.iccsafe.org/content/IFC2024V1.0/chapter-3-general-requirements | 02:44:31, tunnel |
| S7 | IFC 2024 ch. 22: https://codes.iccsafe.org/content/IFC2024V1.0/chapter-22-combustible-dust-producing-operations | 02:44:43, tunnel |
| S8 | IFC 2024 ch. 55: https://codes.iccsafe.org/content/IFC2024V1.0/chapter-55-cryogenic-fluids | 02:44:56, tunnel |
| S9 | IFC 2024 ch. 50 (§5004.3, Table 5003.1.1(1)): https://codes.iccsafe.org/content/IFC2024V1.0/chapter-50-hazardous-materials-general-provisions | 02:45:37, tunnel |
| S10 | IFC 2024 ch. 38: https://codes.iccsafe.org/content/IFC2024V1.0/chapter-38-higher-education-laboratories | 02:45:50, tunnel |
| S11 | IFC 2024 ch. 2 (definitions): https://codes.iccsafe.org/content/IFC2024V1.0/chapter-2-definitions | 02:46:02, tunnel |
| S12 | IBC 2024 ch. 3: https://codes.iccsafe.org/content/IBC2024V1.0/chapter-3-occupancy-classification-and-use | 02:46:41, tunnel |
| S13 | IFC 2024 ch. 80 (referenced standards): https://codes.iccsafe.org/content/IFC2024V1.0/chapter-80-referenced-standards | 02:50:28, tunnel |
| S14 | IMC 2024 ch. 5 (§509): https://codes.iccsafe.org/content/IMC2024V1.0/chapter-5-exhaust-systems | 02:50:40, tunnel |
| S15 | NFPA 660 page: https://www.nfpa.org/codes-and-standards/nfpa-660-standard-development/660 | 02:47:50, tunnel |
| S16 | NFPA 484 page: https://www.nfpa.org/codes-and-standards/nfpa-484-standard-development/484 | 02:48:05, tunnel |
| S17 | Utah Code 53-7-104 (Title 53 ch. 7 part 1): https://le.utah.gov/xcode/Title53/Chapter7/C53-7-P1_1800010118000101.pdf | 02:51 |
| S18 | Utah Admin. Code R710-9 (last changed 2023-10-25), State Fire Marshal copy: https://firemarshal.utah.gov/wp-content/uploads/R710-9-1.pdf ; plus the repo's BYU source log (below) | 02:51 |
| S19 | Utah Code 58-55-305 (effective 2025-05-07; renumbered 2027-01-01): https://le.utah.gov/xcode/Title58/Chapter55/C58-55-S305_2025050720250507.pdf | 02:51 |
| S20 | Utah Code 10-20-909 (effective 2025-11-06): https://le.utah.gov/xcode/Title10/Chapter20/C10-20-S909_2025110620251206.pdf | 02:55 |
| S21 | Salt Lake City Building Services, permitting: https://www.slc.gov/buildingservices/permitting/ (the 21-business-day figure is a search extract of https://www.slc.gov/buildingservices/?p=9155) | ~02:54 |
| S22 | Salt Lake City expedited plan review: https://www.slc.gov/buildingservices/expedited-plan-review/ | 02:52:40, tunnel |
| S23 | Utah DEQ, non-ionizing radiation: https://deq.utah.gov/waste-management-and-radiation-control/non-ionizing-radiation | ~02:46 |
| S24 | Utah Admin. Code R313-16-230 (Cornell LII): https://www.law.cornell.edu/regulations/utah/Utah-Admin-Code-R313-16-230 | ~02:54 |
| S25 | OSHA, Utah State Plan: https://www.osha.gov/stateplans/ut | ~02:52 |
| S26 | OSHA, laser hazards standards: https://www.osha.gov/laser-hazards/standards | ~02:51 |
| S27 | FDA/CDRH letter to DOE on Laser Notice 14 and the DOE exemption (2012), published by DOE: https://www.energy.gov/sites/default/files/2014/04/f15/FDA_Exemption_DOE_Made_Lasers.pdf | 02:47 |
| S28 | University of Houston Laser Safety Manual (2020; cites Z136.1-2007): https://www.uh.edu/ehs/manuals/files/laser-safety-manual.pdf | ~02:52 |
| S29 | Utah State University laser safety page: https://research.usu.edu/ehs/laser-safety.php | ~02:49 |
| S30 | ANSI Z136.1-2022 is current, replaced 2014 (search extract): https://blog.ansi.org/ansi-z136-1-2022-safe-use-of-lasers/ ; https://lia.org/resources/laser-safety-standards/ansi-z1361-safe-use-lasers | ~02:48 |
| S31 | OSHA 29 CFR 1910.134: https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134 | ~02:56 |
| S32 | OSHA 29 CFR 1910.157: https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.157 | ~02:52 |
| S33 | OSHA 29 CFR 1910.101: https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.101 | ~02:51 |
| S34 | OSHA chemical data, aluminum metal (as Al): https://www.osha.gov/chemicaldata/496 | ~02:55 |
| S35 | BYU Physical Facilities home: https://pf.byu.edu/ | 02:49:46, tunnel |
| S36 | BYU Risk Management, Fire Safety: https://risk.byu.edu/fire | 02:49:59, tunnel |
| S37 | BYU Laser Safety program page: https://risk.byu.edu/ehs/shp/laser-safety (returned no BYU content today; redirected to BYU's login on 2026-11-20) | 02:49:30, tunnel |
| S38 | Repo source log of BYU's public pages (Safety and Health Programs index, who-to-contact roles, chemical hygiene plan, extinguisher and fire pages, Risk Management and Safety policy, Fulton College safety pages), read 2026-11-20: `desktop-lpbf/notes/2026-11-20-safety-sources.md` §1 | 2026-11-20 |
| S40 | DFCM State Building Official: https://dfcm.utah.gov/construction-management/building-official ; delegation to the U and USU (search extract): https://www.law.cornell.edu/regulations/utah/Utah-Admin-Code-R23-29-7 | ~02:57 |
| S42 | Renishaw AlSi10Mg powder SDS: https://www.renishaw.com/media/pdf/en/e1d14a17e28b4f468d1128b38e98a1d7.pdf | 02:54 |
| S43 | UL Code Authority, industrial AM equipment (search extract; also read 2026-11-20 in the repo log): https://www.ul.com/thecodeauthority/knowledgecenter/code-requirements-industrial-additive-manufacturing-and-3d-printing-equipment | ~02:56 |
| S44 | Airgas Utah locations: https://locations.airgas.com/ut/ (read ~02:53); size-300 argon (search extract): https://www.airgas.com/product/Gases/Argon/p/AR%20300BLUA | ~02:53 |
| S45 | Linde Welding Gas & Equipment Center, Provo (directory, search extract): https://www.manta.com/mb_55_E60557NG_LES/welding_supplies/provo_ut | ~02:53 |
| S46 | Humphries, American Fork and Spanish Fork (search extract): https://hostedresources.districtpublishing.com/Humphries/ | ~02:58 |
| S47 | Rocky Mountain Air Solutions, company page: https://rockymountainair.com/company/ (Orem branch: search extract of its Monster profile) | ~02:58 |
| S48 | Norco opens an Orem location (search extract, undated): https://www.inddist.com/company-expansion-consolidation/news/13776978/norco-opens-new-location | ~02:54 |
| S49 | Provo zones (third-party mirror, search extract): https://www.zoneomics.com/code/provo-UT/chapter_43 , https://www.zoneomics.com/code/provo-UT/chapter_42 , https://www.zoneomics.com/code/provo-UT/chapter_46 ; official https://provo.municipal.codes/Code/14.44.010 blocked (bot check, 02:52:14) | ~02:58 |
| S50 | Orem commercial plans submittal checklist (search extract): https://orem.gov/wp-content/uploads/2026/04/Commercial-Plans-Submittal-Checklist-2026.pdf | ~02:54 |
| S51 | Utah Admin. Code R315-262-13 (generator category; search extract incl. DEQ's table): https://www.law.cornell.edu/regulations/utah/Utah-Admin-Code-R315-262-13 | ~02:59 |
| S52 | LIA, LSO training and certification options (search extract): https://lia.org/resources/laser-safety-information/laser-safety-officer/evaluating-lso-training-and-certification-options | ~02:57 |
| S53 | IAEI Magazine, "On-site solutions: a guide to field evaluations" (quotes NFPA 790): https://iaeimagazine.org/columns/certification-insights/on-site-solutions-a-guide-to-field-evaluations/ | ~03:03 |
| S54 | Salt Lake City Fire, hazardous materials permits (search extract; the page returned 404 to a direct read): https://fire.slc.gov/?p=555 | ~03:02 |

Repo sources: [`README.md`](README.md) §3.2, §3.4, §3.7, §3.11; [`parts.csv`](parts.csv);
[`day0/README.md`](day0/README.md); [`control/README.md`](control/README.md) §2, §3, §6;
[`fab/README.md`](fab/README.md) and [`fab/out/hours.csv`](fab/out/hours.csv); `desktop-lpbf/safety.md`;
`desktop-lpbf/notes/2026-11-20-safety-sources.md`.
