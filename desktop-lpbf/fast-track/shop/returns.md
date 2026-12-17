# Returns, return shipping and incoming tests for FT-1's critical parts

Issue 559, Thu Dec 17, 2026. For every `now` row in [`order-now.md`](order-now.md) over about $150, and every used or
one-off part, this page gives the seller's return terms in its own words, what a return would cost to ship, how the
refund comes back, and a short incoming test that fits inside the return window. **Nothing has been ordered. ME Orders
and approvals are Sterling's.** Terms were read on Dec 17 (times in [Method](#method-and-caveats)); prose rounds
anything over $1,000 to the nearest $500.

**Status: first push (the top parts).** The rest of the rows and the full schedule follow in the next push.

## Short answer: the parts whose return terms are risky

1. **L1, the laser (OCO, about $2,000 + LTL freight).** OCO's guarantee runs 30 days from delivery. The laser lands
   Mon Dec 28 - Tue Jan 5, so the window closes about Wed Jan 27 - Thu Feb 4. Before the window closes it needs a
   220 V circuit to power on and, to fire, the LSO's sign-off, cooling (the chiller is not in stock) and a dump (EKSMA
   is out of stock). Return freight is LTL, about $300-600. **Fix: before paying, ask OCO in writing** to start the
   30 days at first power-on or to extend them to 60 for BYU's closure, to send a video of it firing at power with its
   error log, and to drain the water circuit for winter freight. Power it on (no emission) as soon as a 220 V outlet
   is available, and keep the crate.
2. **M1d, the used Zaber X-LSM150A from Israel (eBay 257294464067).** 30-day returns, buyer pays. A return to
   Israel costs about $100-250, and the import fee (about $120) is not refunded by the seller; getting duty back takes
   a customs drawback claim (19 U.S.C. 1313(c)) that isn't worth it at this size. eBay's Money Back Guarantee still
   makes the seller pay for a return if it isn't as described, and eBay's business-equipment protection doesn't apply
   (seller outside the US). Its test needs a 24-48 V supply and a Zaber data cable (C5, M1e: Dec 29 - Jan 6), so test
   it on a lab bench supply the day it lands if there is one.
3. **L3 + L5b, the scan head and RTC4 card (eBay), tested as a pair.** 30-day returns, buyer pays, from delivery.
   The pair test needs the PC (C1), the ±15 V supply (L6) and the XY2-100 cable (L7), all in by Mon Dec 28, so it runs
   Tue Dec 29. The head's window closes Jan 17-21. **The RTC4 needs SCANLAB's driver and DLL**, which a used card may
   not come with: get the RTC4 software package before Dec 29, or the card can't be tested in its window.
4. **eBay's clock starts on the estimated delivery date when a package is delivered late.** If 350 EB is closed and
   the carrier holds a package until Jan 4, the 30 days still count from the listing's estimated date (Dec 22-29).
   Ask each eBay seller, in eBay messages, for a 45-day window over the break; if BYU's card rules allow, ship the
   eBay one-offs to someone who is in town.
5. **eBay's Money Back Guarantee excludes "Industrial equipment and heavy machinery".** Check each listing's category
   at checkout. In a capital-equipment category only eBay's Business Equipment Purchase Protection applies: items over
   $1,000 only (so only the scan head), fraud and serious misdescription only, and a claim or a written message to the
   seller "within 3 days of your receipt of the item".

## The table: critical parts

"Window" is the seller's return window and when the clock starts; "closes" uses `order-now.md`'s in-hand dates
(with BYU's ordering lag). eBay rows: the listing terms are from the lab Pi's reads at 03:14-03:22 UTC on Dec 17 (eBay
refused every item page at 08:50 UTC, through the Pi too); eBay's own rules were read live at 08:51-08:52 UTC.

| part | seller | terms (quote, link) | window | who pays return shipping | return shipping (est.) | restocking | warranty | incoming test | test date (who) | risk |
|---|---|---|---|---|---|---|---|---|---|---|
| **L1** laser, IPG YLR-400-SM-EOS, used, $2,099.99 | [OCO Industrial](https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6860), El Paso TX | see [L1](#l1-the-laser-oco-industrial) | 30 days from delivery; closes Jan 27 - Feb 4 | see [L1](#l1-the-laser-oco-industrial) | LTL, 150-200 lb crated: $300-600 | see [L1](#l1-the-laser-oco-industrial) | the 30-day guarantee | [T-L1](#t-l1-laser) | unbox Dec 30 (Josh); power-on when 220 V is in; emission at S2, about Jan 13 | **high** |
| **L3** scan head, SCANLAB hurrySCAN 25, used, $1,286.29 + $53.73 | [eBay 358291508540](https://www.ebay.com/itm/358291508540), CDN Systems LLP, Leander TX | "Used", "Removed from a working system"; 30-day returns, buyer pays (Pi read 03:16 UTC) | 30 days from delivery; in hand Dec 18-22, closes Jan 17-21 | buyer (remorse); seller if not as described | UPS Ground with $1,300 declared: $50-80 | none stated | none stated | [T-L3](#t-l3-and-t-l5b-scan-head-and-rtc4-as-a-pair) | Tue Dec 29 (Josh), with L5b | medium |
| **L4** f-theta lens, LINOS 4401-288-000-20, used, $539.99 | [eBay 298724791756](https://www.ebay.com/itm/298724791756), Maverick Industrial Sales, Baroda MI | used, "30-day warranty"; 30-day returns, seller pays (Pi read 03:17 UTC) | 30 days from delivery; in hand Dec 21-23, closes Jan 20-22 | seller | $20-40 (seller's label) | none stated | 30 days | [T-L4](#t-l4-lens) | the day it lands (Audrey); thread fit on L3 Dec 29 | low |
| **L5b** RTC4 PCIe card, used, $340 | [eBay 366737163447](https://www.ebay.com/itm/366737163447), theGrandHub, Sacramento CA | used; 30-day returns, buyer pays (Pi read 03:15 UTC) | 30 days from delivery; in hand Dec 21-29, closes Jan 20-28 | buyer (remorse); seller if not as described | $20-35 | none stated | none stated | [T-L5b](#t-l3-and-t-l5b-scan-head-and-rtc4-as-a-pair) | Tue Dec 29 (Josh), with L3 | medium (driver) |
| **G5** trace O2 analyzer, Alpha Omega Series 3000, used, $650 + $27.65 | [eBay 327057111430](https://www.ebay.com/itm/327057111430), SURPLUSASSETHOLDINGSINC, Galion OH | used, "LAST ITEM AVAILABLE"; 30-day returns, buyer pays (Pi read 03:17 UTC) | 30 days from delivery; in hand Dec 21-28, closes Jan 20-27 | buyer (remorse); seller if not as described | $30-60 | none stated | none stated | [T-G5](#t-g5-trace-o2-analyzer) | air: the day it lands (Audrey); argon: Jan 7 (G2) | low |
| **M1d** used Zaber X-LSM150A, $999 + $199 + import fee | [eBay 257294464067](https://www.ebay.com/itm/257294464067), a business seller in Israel | "30-day returns, buyer pays return shipping; last unit" (Sterling's read, Dec 17; the Pi got 403s) | 30 days from delivery; in hand about Dec 28 - Jan 8 (not shown), closes about Jan 27 - Feb 7 | buyer (remorse); seller if not as described | to Israel: $100-250, plus the import fee (about $120) lost | none stated | none | [T-M1d](#t-m1d-zaber-stage) | the day it lands on a bench supply; else Jan 5-6 (Chris, Josh) | **high** |

## eBay's rules that apply to every eBay buy (L3, L4, L5b, G5, M1d)

Read live through the lab Pi at 08:51-08:52 UTC on Dec 17, from eBay's
[Money Back Guarantee policy](https://www.ebay.com/help/policies/ebay-money-back-guarantee-policy/ebay-money-back-guarantee-policy?id=4210)
and its [Business Equipment Purchase Protection](https://www.ebay.com/help/buying/paying-items/ebay-business-equipment-purchase-protection?id=4637):

- **A part that fails its test is a "not as described" return, and the seller pays the shipping**, whatever the
  listing says about returns: "If the buyer receives the wrong item, or the item arrives broken, damaged, or faulty
  (and was not clearly described as such), they are entitled to return it for a refund, even if the seller doesn't
  offer returns." And: "If an item is being returned, the seller is responsible for return shipping."
- **The deadline for that is the longer of 30 days and the seller's window:** "30 calendar days after the estimated or
  actual delivery date or within the seller's stated returns window, whichever is longer".
- **Changing our mind is a remorse return,** inside the seller's window, and "the listing states which party is
  responsible for return shipping" (buyer pays, for L3, L5b, G5 and M1d).
- **Testing is allowed:** a part returned used or damaged is covered when "The use was necessary to determine the
  quality or functioning of the item, or the damage was the result of that use".
- **The clock:** when tracking shows delivery before the estimate, it starts at the actual delivery date; when
  delivery comes after the estimate, it starts at the **estimated** delivery date. A package held over the break
  doesn't buy time.
- **Refunds go back to the card:** "For most purchases, buyers are refunded to their original payment method."
- **Damage in transit:** "If a package arrives empty or was damaged in transit, the buyer should accept the delivery
  and report that the item doesn't match the listing." Don't refuse a damaged box at 350 EB.
- **Excluded:** "Industrial equipment and heavy machinery (see eBay Business Equipment Purchase Protection)". That
  protection covers only "eligible items sold on eBay Business for at least $1,000" in "a designated capital equipment
  category", needs "The buyer, the seller, the item (on the purchase date) ... all located in the U.S.", covers
  fraud and misrepresentation (not "If you changed your mind", not "Items damaged or lost in shipping"), and requires
  that "You must either contact the seller in writing or file your claim within 3 days of your receipt of the item."
  So **check each listing's category at checkout**; for the five listings here the Money Back Guarantee is the one
  that should apply, and the Zaber (Israel) can't use the business protection in any case.
- **Import charges:** not covered when "The buyer didn't pay applicable import charges". Pay M1d's import fee when
  the carrier asks, or the stage goes back to Israel at our loss.

## Incoming tests

Each test is short, uses what the lab has or what is already on the order list, and ends in pass or fail. Film each
one on the POV camera and photograph labels and serial numbers: on a failure that is the evidence for a "not as
described" return. Open every box the day it lands, and keep all packing (the laser's crate too) until the part has
passed.

### T-L1, laser

No emission before the LSO's sign-off. The power-on steps need a 200-240 V single-phase outlet; the circuit is
Facilities' work (open), so these steps wait for it unless the LSO and the lab agree to a temporary 220 V outlet.

1. **Unbox (Dec 30 or the day it lands, Josh; no power).** Freight damage first: inspect the crate at the ELLB dock
   before signing, and write any damage on the delivery receipt. Then photograph the label (model, serial, date,
   power), the fiber and its collimator (no kinks, the protective cap on, the output window clean under a
   flashlight), the water fittings, and the interface connectors. Check that the water circuit is dry (no ice damage
   after winter freight). Pass: no physical damage, label matches YLR-400-SM-EOS, fiber unbroken, collimator present.
2. **Interlock pins (unpowered, 10 min).** With a multimeter, check the interlock and emission-enable pins on the
   interface connector against the manual's pinout (continuity where the manual says the loop closes). Pass: matches
   the manual.
3. **Power-on, no emission (30 min, once 220 V is available).** Key on, emission disabled, interlock loop open. Read
   the status and the error/alarm log over the laser's serial or Ethernet interface, and the operating hours if it
   reports them. Turn on the guide (aiming) beam and see it at the collimator on a card (the guide beam is a low-power
   red laser: the LSO's word on guide-laser work applies). Close and open the interlock loop and watch the status
   change. Pass: boots with no fault other than "interlock open"; guide beam visible; interlock status follows the pins.
4. **Low power into the dump (S2, about Wed Jan 13).** Only after the LSO's sign-off, with cooling at 21-25 °C, the
   dump (L9) and the circuit. 10 %, 25 %, 50 % for a minute each. Pass: no alarms; the dump's temperature rise is
   about right for the set power.

### T-L3 and T-L5b, scan head and RTC4 as a pair

Needs the PC (C1), the ±15 V supply (L6), the XY2-100 cable (L7) and SCANLAB's RTC4 software package (driver, RTC4DLL,
the 1:1 correction file). About 2 h, Tue Dec 29 (Josh).

1. **Inspect the head (the day it lands, Audrey, 15 min).** Photograph the label and serial. Look into the input
   aperture and through the output with a flashlight: mirrors present, no burns or chips, no loose parts rattling.
2. **RTC4 enumerates (Josh, 30 min).** Fit the card in C1, boot, and check Windows' Device Manager lists it (a SCANLAB
   device). Install the driver; run SCANLAB's demo or a few lines against RTC4DLL that load the program and correction
   files and read the card's version and serial. Pass: card found, driver loads, version and serial read back.
3. **Test outputs (15 min).** Toggle the laser-control outputs (LASERON, and the laser 1/2 signals) from software and
   see them change on a multimeter or the lab's scope at the laser connector. Pass: each output follows the command.
4. **Galvo motion (45 min).** Power the head from L6 (±15 V), connect L7, and command a 20 mm square and a line at
   the field corners. Shine a flashlight or the LSO-approved red pointer into the input aperture and watch the spot
   trace the pattern on a card; listen for grinding. Read the XY2-100 status word (power and temperature OK). Pass:
   both axes move to the commanded positions smoothly, the status is OK, and the head stays quiet and cool.

### T-L4, lens

The day it lands (Audrey, 15 min): photograph the label (4401-288-000-20, f = 254 mm, 1064 nm). Under a bright
flashlight at a grazing angle, inspect both faces for coating burns, pits, scratches and chips in the clear aperture.
Then (Dec 29, Josh) screw it onto L3's M85 x 1 thread by hand. Pass: no damage in the clear aperture; the thread
engages fully without force.

### T-G5, trace O2 analyzer

The day it lands (Audrey, 1 h, mostly warm-up): power it from its rated supply (read the label first), let it
stabilize, and read room air on its top range. If its manual allows an air span, span it to 20.9 %. Then flow argon or
nitrogen from any cylinder the lab has (G2's argon is in hand Jan 7) through its sample line. Pass: air reads
20.9 ± 0.5 % on the top range with no sensor fault; on inert gas it falls steadily toward the ppm ranges within the
hour.

### T-M1d, Zaber stage

The day it lands if the lab has a 24-48 V DC supply of 1 A or more and a cable to the stage's data port; otherwise
Jan 5-6, when C5's 48 V supply and M1e's X-USBDC cable are in (Chris, Josh; 45 min). Photograph the label and the
connector. In Zaber Launcher: detect the device and read its firmware and serial; home; move to 0, 75 and 150 mm;
home again. Put a dial indicator on the carriage and repeat home-then-move-to-100 mm five times. Pass: detected, homes
without a fault, full 152.4 mm travel, smooth and quiet, and repeats within 0.02 mm on the indicator.

## Per-seller notes

### L1, the laser (OCO Industrial)

Read through the lab Pi at 03:14 UTC on Dec 17 ([`out/live-reads-2026-12-17-pi.csv`](out/live-reads-2026-12-17-pi.csv)):
'Used - Good Condition'; 'Ships from El Paso, TX. Most orders head out the same day. Big machinery and palletized loads
go LTL freight.'; a 30-day guarantee from delivery, with an RMA. OCO's own policy pages are being read again now; the
next push quotes them (who pays return freight, restocking, dead-on-arrival handling).
