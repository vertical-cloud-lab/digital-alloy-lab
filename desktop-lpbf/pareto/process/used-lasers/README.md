# Used single-mode lasers of 300–500 W with returns or a warranty (issue 447)

[Issue 447](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/447) asks for a used single-mode fiber
laser that runs on 120 V, from a seller who takes returns or gives a warranty. It would replace the as-is YLR-300-AC
from Seoul (eBay item 205227463478, `LO-LAS-02` in [`../options.csv`](../options.csv)) in designs B and K of
[`../../byu-built/`](../../byu-built/) (PR 436).

The [first follow-up](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/447#issuecomment-7722985887)
made three changes:
- it drops the 200 W units;
- it widens the search to 300–500 W;
- it keeps 208/240 V units, marked as such.

This was research only: no seller was contacted, no offer was made and nothing was bought. Listings were read on
2026-12-15 between 04:07 and 04:48 UTC. Each row's link, read time and the words quoted from it are in
[`candidates.csv`](candidates.csv), which [`candidates.py`](candidates.py) writes.

## Answer

1. **No used single-mode laser of 300 W or more that runs on 120 V is for sale with returns or a warranty.** Only
   two second-hand units of 300 W or more run from 120 V, and neither comes with returns or a warranty:
   - the Seoul YLR-300-AC itself, sold as is;
   - a new-old-stock Raycus 350 W module on 48 V DC at Laser Resale ("Warranty" unticked).

   No YLR of 400 W or more runs on 120 V:
   - IPG's data sheet (rev 2/26,
     [image](../../../fast-track/sourcing/img/2026-12-11-120v/ipg-ylr-ds-2026-supply.png)) puts every YLR of 400 W
     or more on 200–240 V.
   - The Seoul seller's YLR-500-AC agrees. Its label photo reads "200-240 VAC 1PH 50/60Hz, 1800 VA", not the
     100–240 V that GoPhotonics gives.

   SPI's QUBE AC 300 and 500 are rated 100–240 V, but no used one turned up on eBay or at the dealers read.
2. **The best replacement needs 208/240 V: OCO Industrial's IPG YLR-400-SM-EOS**
   ([eBay 366864369774](https://www.ebay.com/itm/366864369774)). It is the lean FT-1's own laser (`L1` in
   `parts.csv`).
   - **Terms:** about $2,000 or best offer, with 30-day returns, from El Paso.
   - **Label:** "1/N/PE 200-240 VAC, 10A", February 2015.
   - **Photos:** INTERLOCK, MODULATION INPUT, RS-232 and ANALOG CONTROL connectors, and water "INPUT" and "OUTPUT"
     hose barbs. The fiber ends in a capped steel head.
   - **Card limit:** about $2,500 with freight (estimate), under BYU's card limit of about $3,500, so it shouldn't
     need a PO.
   - **Risk class:** `guarantee`.
3. **In design B it replaces the Seoul YLR-300-AC; in design K it replaces the 200 W YLR-200-SM-EOS.**
   - **B:** expected purchases fall by about $500, and P(≤ $35,000) rises from 57 % to 78 %. If the laser is dead on
     arrival, B costs about $34,500 instead of about $39,500. B swaps the recirculator for a chiller on a circuit of
     its own.
   - **K:** function rises from 0.695 to 0.751 for $25 more in expected purchases. K's cooling is unchanged.
   - **Both** keep circuit plan C, with the laser on 1PA-3,5 at 208 V.
4. **It depends on a two-pole circuit.** Plan C needs 1PA-3,5, which is planned for the atomizer's heat exchanger,
   and Facilities is being asked whether CB 154 has a free two-pole circuit. If it doesn't, nothing found here
   qualifies, and the choice falls back to one of four lasers:
   - the Seoul YLR-300-AC as is, once its seller answers about the "Error: Fiber Interlock" photo and the collimator;
   - the Raycus module, with no warranty;
   - a new YLR-300-AC by quote, at about $16,000 (estimate). That takes B and K well over $35,000;
   - a new 48 V module by quote, which runs from 120 V through a 48 V supply: IPG's YLM-300 or YLM-400 (`L1v6`) or
     JPT's CW-300W single-mode (`L1v8`). The 2026-12-11 notes list both, without a price.

## Ranking

Rows are ordered by design B's expected purchases with the risk class's expected loss added, from
[`bk_lasers.md`](bk_lasers.md). Rows marked "ref." don't meet the seller requirement and are there for comparison.
- **Prices** are as listed.
- **"est."** marks `space.py`'s freight estimate.
- **120 V** is read off the label photo where there is one.

| Rank | Laser, seller | Price with shipping | Returns or warranty (verbatim) | Tested | 120 V | Collimator | PO | Risk class | B: purchases (with risk) / P(≤ $35,000) |
|---|---|---|---|---|---|---|---|---|---|
| **1** | IPG YLR-400-SM-EOS (2015), water. OCO Industrial, El Paso ([366864369774](https://www.ebay.com/itm/366864369774)) | $2,099.99 + $300–600 est. | "30-Day Returns, eBay Money Back Guarantee". OCO: "30-day guarantee from delivery, with an RMA" | not stated: "Unit in mint condition. All warranty seals are in place." | **no**: 200–240 VAC, 10 A | capped steel head on the fiber; 5 mm affixed by IPG's sheet; part number not read | OCO offers "a direct invoice"; PO not mentioned. Under the card limit | guarantee | $34,334 ($34,394) / 78 % |
| ref. | IPG YLR-300-AC (2020), air. dy-global, Seoul ([205227463478](https://www.ebay.com/itm/205227463478)) | $2,999.90 + $1,265.80 (+ $0–500 duty est.) | none: "selling as it is" | "Power on tested, not functional tested"; one photo shows "Error: Fiber Interlock" | **yes**: 100–120/200–240 VAC | no photo of the end | eBay checkout; over the card limit | as_is | $34,847 ($35,976) / 57 % |
| **2** | IPG YLR-400-SM-EOS (2016), water. howfactor, Houston ([387576560381](https://www.ebay.com/itm/387576560381)) | $3,995 + $500 est. | "14-Day Returns"; buyer pays return shipping | "removed working from a large shop" | **no**: 200–240 VAC, 10 A (PR 375) | no fiber in the photos | eBay checkout; over the card limit | guarantee | $36,029 ($36,089) / 11 %; safety gate fails until the fiber is shown |
| ref. | Raycus RFL-C330-LM, 350 W (2021), water, new old stock. Laser Resale 7955, eastern MA ([listing](https://www.laserresale.com/?fa=app.view&it=7955)) | $3,100 + $300–600 est.; plus a 48 V supply and a collimator (not priced) | none: "Warranty" unticked | "0min run time", sealed; maker's inspection sheet in the box; demo "in a few months" | **yes**, through a 48 V 30 A supply (about 13.7 A at 120 V) | bare fiber, connector not stated: one to add | "Inquire" | as_is | $35,334 ($36,221) / 35 %; safety gate fails (interlock and collimator undocumented); mode not stated |
| **3** | IPG YLR-400-WC ×3 (2017, 2019), water. vangheli777, Rocklin, CA ([800942937465](https://www.ebay.com/itm/800942937465)) | $4,500 + $400–900 est., or pickup | "30-Day Returns, eBay Money Back Guarantee" | "Operational status has not been verified" | **no**: 200–240 VAC, 1,600 VA | "fiber delivery cable with process head"; a slim steel head in the photos, type unknown | eBay checkout; over the card limit | guarantee | $36,534 ($36,594) / 3 %; safety gate fails until the collimator is confirmed |
| ref. | IPG YLR-400-WC ×4 (2017–2020), water. lamonindustrialsurplus, Springfield, TN ([366807456317](https://www.ebay.com/itm/366807456317)) | $4,500 + $400–900 est. | none shown | not stated | **no**: 200–240 VAC, 1,600 VA | "Attached fiber optic output cable and termination" | not stated | as_is | $36,534 ($37,721) / 3 % |
| ref. | IPG YLR-500-AC (2021), air. dy-global, Seoul ([226548728754](https://www.ebay.com/itm/226548728754)) | $4,999.90 + $1,953 (+ duty) | none: "selling as it is" | "Power on tested, not functional tested"; covers off in the photos | **no**: 200–240 VAC, 1,800 VA | HLC-8 by IPG's sheet, not shown: a collimator to buy | eBay checkout | as_is | $37,534 ($39,335) / 0 %; no collimator priced |
| ref. | IPG YLR-500-AC-Y11 (2018), air. Laser Resale 7622, San Francisco area ([listing](https://www.laserresale.com/?fa=app.view&it=7622)) | $14,000 + $300–800 est. | "Demonstratable" ticked; "Warranty" unticked | "Can provide video of laser operating." | probably not (label not shown) | "HLC-8 connector": a collimator to buy | "Inquire" | demonstrated | $44,581 ($46,006) / 0 % |
| ref. | IPG YLR-300-AC, new, by quote | about $16,000 est. ($12,000–23,000, `LO-LAS-01`) | IPG's warranty | new | **yes**: 100–240 V | affixed 5 mm | a maker's quote | new | $47,831 ($47,839) / 0 % |

Every candidate has the 76 µm spot with a 5 mm collimated beam on the f = 254.4 lens (77 µm for the 1,080 nm
Raycus), as in [`lasers.py`](../../../fast-track/analysis/configurations/lasers.py). That holds only where the
collimator really gives 5 mm, which no listing states. OCO's and Houston's EOS units have the connectors that
`hw/ipg.py` and `ftctl` were written for. The YLR-400-WC and YLR-500 units have the standard YLR interface
(Ethernet and the interface connector), so `ftctl`'s wiring changes; the RS-232 commands are common to the family.

**Not ranked** (all in `candidates.csv`):
- OCO's other two YLR-400-SM-EOS ($1,299.99, 30-day returns) say "Laser cable was cut", so IPG would have to fit a new
  fiber and collimator.
- A YLR-500-WC in Vallejo ($900 or best offer, no returns, "Unit works and functional.") states neither its mode nor
  its fiber end.
- Maverick's new, open-box YLR-400-WC-Y14 with a collimator ($20,899.99, a 30-day warranty) costs more than a new
  YLR-300-AC.
- YLR-500-WCs from Shenzhen and Hong Kong sellers with 30-day returns ($5,999–7,370) are outside the US-seller scope.
- 23 listings or groups of listings are ruled out, each with its reason. One example: the "450W" YLM-100-AC in
  Nevada is a 100 W module, and the 450 W on its label is the electrical input.

## Designs B and K with a laser of 300 W or more

[`bk_lasers.py`](bk_lasers.py) runs byu-built's own `evaluate()` and `report.mc()` on B and K, changing only the
laser and, for a water-cooled laser, the cooling. Purchases exclude the used-laser risk row, as byu-built does.
P(≤ $35,000) comes from 20,000 draws with every price independent; [`bk_lasers.md`](bk_lasers.md) also gives the
half-shared case and every variant.

| Design | Laser | Function | Expected purchases | P(≤ $35,000) | If the laser is dead on arrival | Facility, expected | Weeks | Cooling |
|---|---|---:|---:|---:|---:|---:|---:|---|
| B | as picked: Seoul YLR-300-AC (`L1v2`) | 0.780 | $34,847 | 57 % | $39,363 | $7,400 | 17.7 | air, CW-5000DI recirculator |
| B | **OCO YLR-400-SM-EOS (`L1`)** | 0.784 | **$34,334** | **78 %** | $34,734 | $8,650 | 17.5 | chiller on its own 120 V circuit |
| B | the same, on the building's chilled water | 0.784 | $35,817 | 16 % | $36,217 | $8,650 | 17.6 | building loop |
| B | Raycus on 48 V (`L1v9`) | 0.784 | $35,334 | 35 % | $38,884 | $8,650 | 17.9 | chiller |
| K | as picked: YLR-200-SM-EOS (`L1b`) | 0.695 | $34,034 | 88 % | $34,434 | $8,650 | 17.4 | chiller |
| K | **OCO YLR-400-SM-EOS (`L1`)** | **0.751** | $34,059 | 87 % | $34,459 | $8,650 | 17.4 | chiller (unchanged) |
| K | Seoul YLR-300-AC (`L1v2`) | 0.747 | $34,572 | 70 % | $39,088 | $7,400 | 17.7 | air, recirculator |

What changes with OCO's laser:

- **The laser.** The process subscore rises to 1.0, from 0.965 at 300 W and 0.597 at 200 W.
  - In B, function rises by only 0.004, because the 300 W already runs the design's set.
  - In K it rises by 0.056.
  - For the 400 W unit to run faster, the spot has to grow (next section).
- **Cooling.**
  - **B** loses the air-cooled laser's recirculator (TEYU CW-5000DI, $450–600 in `space.py`). It gains the TEYU
    CW-6000DN chiller ($1,700–2,333) and a new 120 V 20 A circuit for it (facility work, $500–2,000). Expected
    facility work rises by $1,250. The building loop costs about $1,500 more than the chiller here.
  - **K** already has the chiller.
- **The circuit.** Both designs keep plan C: the laser on 1PA-3,5 at 208 V, with its receptacle changed, at 10 A
  (`gatelink.LASER_GATE`). B's Seoul unit was already planned for 1PA-3,5 at 208 V, so only B's chiller circuit is
  new.
- **The safety gate.** OCO's unit passes. The Houston, Rocklin and Tennessee units fail the strict gate until their
  sellers confirm the collimator. The Raycus fails until the lab adds and documents an interlock loop and a
  collimator.
- **A 500 W unit** costs too much in both designs, even before its HLC-8 collimator: the Seoul YLR-500-AC takes B to
  $37,534 (0 %), and Laser Resale's takes it to $44,581.

## Margin for new aluminum compositions

[`margin.py`](margin.py) asks how much power headroom 200, 300, 400 and 500 W give for an alloy that absorbs less, or
conducts more, than AlSi10Mg. It uses the fast track's Eagar–Tsai process model, unchanged, through
[`../process_pareto.py`](../process_pareto.py)'s `case()`:
- AlSi10Mg at the absorptivity fitted to 15 published tracks (A = 0.20);
- 30 µm layers and the plate at 200 °C;
- King ≤ 22.5, Tang ≤ 0.45 and a hatch of at least 50 µm;
- at most 1.25 m/s;
- the optics as drawn, which pass 0.87 of the laser's power to the powder.

It reproduces [`../README.md`](../README.md)'s 9.05, 13.66, 14.0, 17.5 and 20.5 cm³/h. AlSi10Mg at A = 0.20 is the
model's simulation, and everything else is an **estimate**. A is an effective value fitted to track widths, not a
measured optical absorptivity, so read the lower values as relative: 0.16, 0.12 and 0.10 are 20 %, 40 % and 50 % less
than AlSi10Mg. In this model, everything depends on A × P, so an alloy that absorbs less behaves exactly like a
smaller laser. Full table: [`margin.md`](margin.md).

**Build rate (cm³/h) at A = 0.20 / 0.16 / 0.12 / 0.10, and the least absorptivity that still gives the design's
13.7 cm³/h:**

| Laser | 76 µm (5 mm collimator, in focus) | 110 µm (defocused about 4 mm) | 152 µm (2.5 mm collimator) | Keeps 13.7 down to A = |
|---|---|---|---|---|
| 200 W | 9.1 / 6.1 / 2.6 / none | 8.9 / 5.5 / 2.0 / none | 7.9 / 4.4 / none / none | never (9.1 at best) |
| 300 W | 13.7 / 11.2 / 7.7 / 5.3 | 14.0 / 11.3 / 7.2 / 4.6 | 14.4 / 11.2 / 6.1 / 3.6 | 0.189–0.198 (1–5 % less) |
| 400 W | 13.7 / 13.7 / 11.2 / 9.1 | 17.5 / 14.8 / 11.3 / 8.9 | 18.1 / 15.2 / 11.2 / 7.9 | 0.142–0.149 (26–29 % less) |
| 500 W | 13.7 / 13.7 / 13.7 / 11.7 | 20.5 / 17.5 / 14.0 / 11.8 | 20.9 / 18.1 / 14.4 / 11.8 | 0.114–0.119 (41–43 % less) |

- **200 W has no headroom.** It is already power-limited at 9.05 cm³/h. An alloy absorbing 20 % less drops it to
  6.1, and below A = 0.109 (45 % less) no dense set is left.
- **300 W has about 1 % in hand at the 76 µm spot** (258 W used of 261 W at the powder). An alloy absorbing 20 % less
  loses 18 % of the rate (11.2 cm³/h); one absorbing 40 % less loses 43 % (7.7).
- **400 W keeps the design's rate for an alloy absorbing up to about 26 % less, and 500 W up to about 40 % less.**
  At the 76 µm spot both have power in hand (1.35× and 1.68×), because the keyhole margin and the scan head's speed
  set the rate.
- **A larger spot turns the spare power into rate, not into margin.** At 110 µm, 400 W makes 17.5 cm³/h and 500 W
  makes 20.5, but each now uses all its power. The least absorptivity that still gives 13.7 hardly moves with the
  spot. So the defocus is the way to use 400–500 W on AlSi10Mg, and the in-focus spot keeps the margin for new
  alloys.
- **A more conductive alloy needs the power most.** This uses `meltpool.py`'s 6061 record, with k 150 W/m K against
  AlSi10Mg's 110 and AlSi10Mg's absorptivity: an estimate standing in for a leaner, more conductive composition.
  - At 76 µm it gives 3.4, 9.2, 12.6 and 12.6 cm³/h at 200, 300, 400 and 500 W.
  - Only 500 W with a 110–152 µm spot reaches 13.7 (15.7–16.2 at A = 0.20).
  - 200 W makes no dense set at all once the alloy absorbs 14 % less (A = 0.172).

So for new compositions, 400 W is the smallest laser that keeps AlSi10Mg's rate through a 25 % drop in
absorptivity. Only 500 W, with a 110–152 µm spot, reaches that rate for the more conductive stand-in. These are
estimates from one model, not measurements. The 400 W unit recommended above covers the first case; neither 300 W
nor 200 W covers either.

## Questions for the top three sellers

None of these was sent (research only). Each seller's unit is in the ranking above.

**OCO Industrial, YLR-400-SM-EOS (M6860, El Paso)**
1. Can you power it up and fire it before shipping: a short video at a stated output, with the laser's own power
   reading or a meter, and its RS-232 status and error words?
2. What does the hour counter read? Which machine did it come out of, and why was it removed?
3. Please send a close photo of the fiber's end. Is it IPG's affixed collimator? What are its part number and beam
   diameter (5 mm?), and is the output window clean and unchipped? How long is the fiber, and has it been kinked?
4. It looks water-cooled (INPUT/OUTPUT barbs). Was it drained and dried? What flow and temperature does its label or
   manual give?
5. Does the 30-day guarantee cover a unit that lases below 400 W, and who pays return freight on a defect? Is the
   10 % restocking fee only for a change of mind?
6. Will you accept a university purchase order and invoice BYU directly? If not, what does it cost with freight to
   Provo, UT, on a card?
7. Is the unit crated? What are its weight and the freight quote, and is it insured in transit?

**howfactor, YLR-400-SM-EOS (Houston)**
1. Is the delivery fiber still attached, with its collimator? (No fiber shows in the photos; a cut fiber means an IPG
   repair.) If so, please send a photo of its end and the collimator's part number.
2. "Removed working": can you power it up and send the status words, or a video of it lasing? What does the hour
   counter read?
3. Do the 14 days run from delivery? Who pays return freight if it doesn't lase?
4. Do you accept a purchase order? Would you take an offer under the asking price, which it has had for 772 days?

**vangheli777, YLR-400-WC (Rocklin, CA)**
1. Is it single-mode? Please send IPG's test report, or the M² and fiber core from its documents.
2. What is the "process head" on the fiber: IPG's affixed collimator (part number, beam diameter) or a welding or
   cutting head?
3. "Operational status has not been verified": could it be powered and fired for a video? If it doesn't lase within
   the 30 days, who pays return freight on the crate?
4. Which interface connectors does it have (Ethernet, RS-232, analog, interlock)? What does the hour counter read?
5. Can BYU pay with a purchase order? What do the crated weight and a freight quote to Provo come to?

## Done and not done

**Done**
- eBay US through PicClick's mirror over the lab's Pi tunnel: 40 searches and 38 listing pages, with photos read for
  OCO's, Rocklin's, Tennessee's and Nevada's units and the Seoul YLR-500-AC. eBay itself returned 403.
- **Dealers.** Laser Resale (7622, 7955 and 5974 read with screenshots; 6252, 7064, 7027 and 6499 through a
  sub-agent), OCO's store and FAQ, Artisan's terms, CAE, Radwell, Langer, ReuzeIT and Surplus Record. For a unit
  of 300 W or more, only OCO (a 30-day guarantee) and Maverick (a 30-day warranty, on its $20,899.99 open-box unit)
  state written terms. Laser Resale leaves "Warranty" unticked on its candidates; 5974's tick is for a warranty
  left from a 2011 purchase.
- **Surplus and auctions.**
  - Through the tunnel: GovDeals (30 lots) and EquipNet (17), with no laser of 300–500 W.
  - Through a sub-agent: PublicSurplus and HiBid, with nothing.
  - Equipt shows only OCO's units.
- **Parts-outs.** Searches for EOS M270, M280 and M290, Concept Laser and Renishaw lasers. They found whole printers
  only (an EOS M280 in Singapore, two Concept Laser X Line 2000Rs on GovDeals) and boards from a parted-out
  YLR-300-AC.
- **IPG's refurbished program.** None is published, and IPG was not asked. IPG offers retrofit and trade-in services
  (a sub-agent's reading; not re-read). IPG's [support page](https://ipgphotonics.com/support/contact-support) (read
  04:53 UTC) says "the typical warranty for standard fiber lasers is for a full 3 years after shipment". Every IPG
  unit here was built in 2021 or earlier, so that warranty has run out on all of them. The page doesn't say whether
  it passes to a second owner.
- **The analysis.** `candidates.csv` (13 candidates, 23 ruled out), designs B and K with each laser, and the margin
  model.

**Not done**
- **No seller was contacted** (by design). So PO terms, hours, test videos, collimator part numbers and beam
  diameters, and return-freight terms are unverified, and they are the questions above.
- **Facilities' answer on a free two-pole circuit in CB 154 is pending.** The recommendation depends on it.
- **The Seoul seller's answers** about the interlock error and the collimator (from Sterling's own session) aren't
  folded in.
- **Blocked sites.** BidSpotter stopped at "Let's confirm you are human", so the search stopped there. Machinio's
  search gave 404, and eBay itself gave 403.
- **Not priced in the B/K numbers:**
  - freight, which is `space.py`'s estimate;
  - the 500 W units' HLC-8 collimator (a used IPG P30-001277 collimator is on eBay at $495 with 30-day returns, type
    not stated);
  - the Raycus's 48 V supply.
- **Edison wasn't used.** The makers' specs needed were already in the repo (IPG's and SPI's sheets in
  `../../../fast-track/sourcing/`) or on the label photos.
