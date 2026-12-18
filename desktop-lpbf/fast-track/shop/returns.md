# Returns, return shipping and incoming tests for FT-1's critical parts

Issue 559, Thu Dec 17, 2026. For every `now` row in [`order-now.md`](order-now.md) over about $150, and every used or
one-off part, this page gives the seller's return terms in its own words, what a return would cost to ship, how the
refund comes back, and a short incoming test that fits inside the return window. **Nothing has been ordered. ME Orders
and approvals are Sterling's.** Every quote was read on Dec 17; [Method](#method-and-caveats) gives the times and
which pages refused the runner. Prose rounds anything over $1,000 to the nearest $500.

- [`returns.csv`](returns.csv) has one line per row, and `order-now.md`'s top table has a `returns` column written from
  it (by [`../budget-35k/budget.py`](../budget-35k/budget.py)).
- The test dates use `order-now.md`'s in-hand dates (with BYU's ordering lag) and [`break-plan.md`](break-plan.md)'s
  people and days.
- **Updated 23:15 UTC, after the $35,000 plan's last changes (PR 555):** C1, the Windows PC, is now `later`, and the
  JLCPCB scan controller board (A30, issue 551) is bought now in its place. So the scan head and RTC4 test needs a
  borrowed PC (item 4 below), the RTC4 card gets a return-by date, and the board has its own row and test. None of
  this adds hardware: the cap check still passes at $34,951.
- **Updated about 00:15 UTC Dec 18 (resume run, retry 2):**
  - eBay loaded again through the lab Pi at 23:42-23:51 UTC: L1, L3, L4, G5 and M1d are still listed, with the same
    returns lines and Money Back Guarantee boxes. **The Zaber's delivery estimate moved a day, to Dec 29-30, so its
    window closes about Jan 28-29.** L5b's page loaded at 00:02 after five refusals; its estimate now runs to Dec 30,
    so its window can close as late as Jan 29.
  - The three rows bought now whose terms hadn't been read now have them: G2b (Airgas), S1's IDEC box (RS) and H3
    (DwyerOmega).
  - OCO's cheaper YLR-400-SM-EOS (M6861, $1,299.99) is not a substitute for L1: "Laser cable was cut".
  - Digi-Key's API flags none of its 19 lines bought now as non-returnable. S1's IDEC key switch and E-stop are out of
    stock everywhere checked, like its box ([At checkout](#at-checkout)).
  - Nothing is added: the cap check still passes at $34,951.

## Short answer: the risky parts

1. **L1, the laser: buy it on OCO's eBay listing if it is still there, not in OCO's own store.**
   - OCO's own store (read through the lab Pi at 09:00 UTC): "The buyer is responsible for return shipping and
     assumes responsibility for any shipping loss or damage", a 10 % restocking fee for "Change of Mind" returns, and no
     refund of the original freight for "expedited or international methods". A return would cost about $300-600 of
     LTL freight each way, plus $210 if it's a change of mind.
   - The same unit is on OCO's eBay store as [366864369774](https://www.ebay.com/itm/366864369774). Its item page,
     read through the Pi at 09:45 UTC, says "US $2,099.99or Best Offer", "Used", "Freight", "Breathe easy. Free
     returns." and **"30 days returns. Seller pays for return shipping."** It shows eBay's Money Back Guarantee box and
     sits in eBay's Healthcare, Lab & Dental category (under Business & Industrial), not a heavy-equipment one. (On Nov 25 the same
     unit was listed as 287712672728 with the same returns line.) Read again through the Pi at 23:44 UTC: unchanged,
     with the same returns line and the Money Back Guarantee box. OCO's own store still showed the unit as "1 in stock
     · ready to ship" at 23:56. Check the returns line again at checkout.
   - **Not OCO's cheaper unit.** OCO also lists a second YLR-400-SM-EOS,
     [M6861](https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6861), at $1,299.99 ("2
     in stock", read through the Pi at 23:56 UTC). Its description says "Removed from working production line.All
     warranty seals are in place Laser cable was cut"; M6860's says "Unit in mint condition All warranty seals are in
     place". If the cut cable is the delivery fiber, the unit needs IPG's repair, so the $800 difference isn't a saving.
   - In OCO's own store a unit that fails is covered: "Our 30 day warranty means we will, at our discretion, fix the
     item if you find it is not working, refund your money, or replace the item with another we have in stock." When a
     return is OCO's error, "You will receive a complete refund including original shipping." But its return steps say
     "Return shipping is paid by the buyer; insure items over $100", with no exception for faults, so a failed laser
     would still cost us the LTL back to El Paso. On eBay a unit that fails is "not as described", and the seller pays.
   - **Either way the window is 30 days from delivery:** the laser lands Dec 28 - Jan 5, so it closes Jan 27 - Feb 4.
     Firing it needs the LSO's sign-off, a 220 V circuit, cooling and a dump, and none is certain by then. **Before
     paying, ask OCO** ([message below](#messages-to-send-before-paying)) to start the 30 days at first power-on or make
     them 60, to power it up and send a video with its error log (its page offers "We can walk out and take a look"),
     and to drain the water for winter freight.
2. **L10, the chiller (Cloudray): returns are unclear, and the stock may ship from China.**
   - Cloudray's refund policy: "For laser machine product and high-value products(value ≥$1000) , we don't offer
     30-return policy." The CW-6000DN is $999, and its fees are charged on "the total price of goods, including tax and
     freight".
   - Its shipping policy: "All products which are not marked as oversea warehouse support will be shipped from China
     Warehouse". The page says "Not in Stock, Consult before your purchase".
   - The warranty is the real recourse: 24 months from the order date (Cloudray), 2 years (TEYU).
   - **Ask Cloudray in writing** ([message below](#messages-to-send-before-paying)) for a US ship date, a US return
     address and the return terms before ordering. If it won't commit, buy from a US TEYU dealer with stated returns.
3. **M1d, the used Zaber X-LSM150A from Israel (eBay 257294464067): a remorse return costs about a quarter of the
   price.** Its item page, read through the Pi at 09:45 and 23:44 UTC: "30 days returns. Buyer pays for return
   shipping. If you use an eBay shipping label, it will be deducted from your refund amount." A return to Israel costs
   about $90-125 by USPS (Priority Mail International, price group 4, 4-7 lb) or $150-300 by courier, plus insurance.
   The import fee
   (about $120) doesn't come back without a customs drawback claim (19 U.S.C. 1313(c)), which isn't worth filing at
   this size. Zaber's warranty runs "12 months from the date of shipment" to its own buyer
   ([terms of sale](https://www.zaber.com/documents/Zaber-General-Terms-and-Conditions-of-Sale.pdf)), so a used stage
   has none. eBay's Money Back Guarantee still makes the seller pay the return if it isn't as described.
   - Still listed at 23:44 UTC: "US $999.00or Best Offer", "LAST ITEM AVAILABLE", "1 sold", "US $199.00 Expedited
     Shipping", "Import fees due prior to delivery."
   - **eBay's delivery estimate is "between Tue, Dec 29 and Wed, Dec 30"** (23:44 UTC; it was Dec 28-29 at 09:45),
     inside the break. The carrier collects the import fee before it delivers, so if nobody pays it over the break the
     stage waits at the carrier, and eBay's 30 days still run from the estimate: **the window closes about Jan
     28-29.** Have the person who receives over the break (Audrey) watch the tracking and pay the fee, or ship it to
     someone in town. The test is Tue Jan 5, or the day it lands.
4. **L3 + L5b, the scan head and the RTC4 card (eBay), tested as a pair in a borrowed PC.** 30-day returns, buyer
   pays; the head's window closes Jan 17-22 and the card's Jan 20-29.
   - **C1 is no longer bought** (PR 555): the Pico 2 scan controller board (A30) is the main path and the card is
     insurance (issue 549's plan, [PR 556](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/xy2-100-linux-20261217/desktop-lpbf/fast-track/control/xy2-100/README.md):
     "Test the card once inside its return window, in a borrowed Windows PC (CAEDM's, or any lab tower with a PCIe
     slot)"). The test also needs L6, L7 and **SCANLAB's RTC4 software** (driver, RTC4DLL, a correction file), which a
     used card may not include.
   - **Line up the PC and the software by Wed Dec 23**, before BYU's holidays: a tower with a free full-height PCIe
     slot and local admin rights. Without them the head can only be tested on the new board, whose first guide-beam
     traces are 20-40 bench hours away (issue 549), and the head's window may close first.
   - **The card can go back if the board passes its Jan 12 bench gate:** decide by Fri Jan 15 and open the eBay
     return by Wed Jan 20, the earliest the window can close. The $340 comes back less $20-35 of return shipping.
   - SCANLAB "only accepts deliveries from its direct customers with a SCANLAB customer ID" (others must ask first;
     [its return page](https://scanlab.de/en/service/return-repairs)), so a failed used head goes back to the seller,
     not to SCANLAB.
5. **SendCutSend's CNC pieces (MK-09c, MK-09g): report problems "within 10 days of receiving your shipment".** They
   land Dec 22-23, so the deadline falls on Jan 1-2. Josh's bench session with them on Wed Dec 23 is the check: report
   anything that day.
6. **eBay counts from the estimated delivery date when a package comes late.** If 350 EB is closed and a carrier holds
   a package until Jan 4, the 30 days still run from the listing's estimated date (Dec 22-30). Ask each eBay seller for
   45 days, in eBay messages, and open every box the day it lands.
7. **eBay's Money Back Guarantee excludes "Industrial equipment and heavy machinery".** In a capital-equipment category
   only eBay's Business Equipment Purchase Protection applies (US seller, over $1,000, misrepresentation only, written
   notice "within 3 days of your receipt of the item"). Read through the Pi at 09:45-09:47 UTC, **all six eBay listings
   (L1, L3, L4, L5b, G5, M1d) show eBay's Money Back Guarantee box**, and none sits in a heavy-equipment category
   ([categories](out/live-reads-2026-12-17-pi-returns.csv)). At 23:42-00:02 UTC all six still showed it. Check that the
   box is still there at checkout.

Low risk: L4 (the seller pays returns and gives a 30-day warranty), G5, A30 (JLCPCB's boards can't go back, but three
months to complain and five boards for the one FT-1 needs), OSH Cut (30 business days to report; its shop is in Spanish
Fork), Xometry (180 days to report a non-conforming part) and Edmund (30 days from purchase). C1, if it is bought later:
Reebelo's free 30-day returns with a prepaid label and a 12-month warranty.

## Messages to send before paying

Ready to paste. Send them from the buying account, so the answers are in writing.

**To OCO (L1), by eBay message or e-mail, before checkout:**

> We'd like to buy SKU M6860, the IPG YLR-400-SM-EOS (also your eBay listing 366864369774). Our university is closed
> Dec 24 - Jan 1, and the laser's 220 V circuit and chiller are still being installed. (1) Will you confirm in writing
> that the 30-day warranty runs from first power-up, or for 60 days from delivery? (2) Could you power it up before it
> ships and send a short video showing it boot without alarms, the guide beam, and the error log and hours, and emission
> at power if you can? (3) Please drain and blow out the water circuit for winter freight, and crate it on a pallet.
> (4) If we buy through eBay instead, do its "Free returns" terms apply, with you paying the return freight?

**To each eBay seller (L3, L4, L5b, G5, M1d), right after checkout:**

> Our building is closed Dec 24 - Jan 1, so we may not be able to test this part until early January. Could you extend
> the return window for this order to 45 days from delivery? Please confirm here.

**To Cloudray (L10), before ordering:**

> Before we order the S&A CW-6000DN (110 V 60 Hz): is it in your US warehouse, and when would it ship to Provo, UT? If
> it arrives damaged or fails on arrival, will you take it back within 30 days to a US address, and who pays the
> freight? Is $999 a regular or a sale price?

**To SCANLAB (L3, L5b), now:** ask where to download the RTC4 software package for Windows 10/11 64-bit (driver,
RTC4DLL, demo program and the 1:1 correction file), and whether a used card needs anything from them to run.

**To CAEDM, or a lab with a spare tower (L3, L5b), by Wed Dec 23:**

> Could we borrow a Windows 10 or 11 tower with a free full-height PCIe slot and local admin rights for one day, Tue
> Dec 29 (or Mon Jan 4)? We need to install a used SCANLAB RTC4 scanner card and its driver to test the card and a scan
> head inside their 30-day return windows. Windows updates paused for that day, please; we'll remove the card and the
> driver afterwards.

## At checkout

What to look at while ordering, so the terms above still hold:

- **Every eBay buy (L1, L3, L4, L5b, G5, M1d):** the item page still shows its returns line and the eBay Money Back
  Guarantee box, and its category isn't a heavy-equipment one. Then send the 45-day message above. Read again through
  the Pi at 23:42-00:02 UTC, all six still showed the same returns line and the guarantee box (categories weren't
  re-read); only the delivery estimates changed (M1d's is a day later, L5b's runs to Dec 30).
- **L1:** buy M6860 on eBay, where the seller pays the return; ship freight to the ELLB dock. Send OCO the message
  first. Not M6861, the cheaper unit with the cut cable.
- **M1d:** the import fee is collected by the carrier before delivery, so whoever receives over the break needs the
  tracking number and a way to pay it.
- **A30 (JLCPCB):** leave "Order refunds to your JLC Balance" unticked on the payment screen.
- **L10 (Cloudray):** don't order until Cloudray answers in writing.
- **G2b (after EHS's OK to manifold):** ask the Airgas branch or welding supplier whether the Harris header and
  pigtails are stock or special order. Airgas takes nothing back without its written authorization, and then charges
  15 %.
- **S1's IDEC box, if bought from RS:** open it the day it lands; RS needs a written rejection within 10 days of
  delivery.
- **Digi-Key:** its API (00:00 UTC Dec 18) flags none of the 19 Digi-Key lines bought now as non-cancellable and
  non-returnable, and none is a Marketplace item ([`out/digikey-ncnr-2026-12-18.csv`](out/digikey-ncnr-2026-12-18.csv)).
  Glance at each cart line for "Non-Cancellable/Non-Returnable" anyway.
- **S1's IDEC key switch (HW1K-2PB11) and E-stop (XW1E-BV403M-R) aren't in stock either, like the box.** Digi-Key's API
  shows none and a 27-week factory lead for all three; Mouser's shows none (149 days for the E-stop, 189 for the box);
  on Findchips (through the Pi, 00:01 UTC) no authorized distributor has the key switch, and one seller lists 10
  E-stops at $130. A returns question only once they're in hand, but the interlock station waits on them: pick
  in-stock parts with the same ratings (direct-opening NC contacts on the E-stop) before ordering S1.
- **S4 (JMAC Supply):** it takes stocked items back for 90 days, but not once opened, so the room O2 monitor stays
  sealed until it is tested ([T-S4](#t-s4-room-o2-monitor)).
- **Final sale, or close to it:** TRC (L6, C5, H2b's HRP-600-24) takes no returns from end users, PartsSource (S18)
  none on lines under $250, and Global Industrial (B1) refunds only as store credit. Each gets checked the day it
  lands.

## The table: critical parts

"Window" is the seller's own; "closes" uses `order-now.md`'s in-hand dates. "Who pays" is for a remorse return; a part
that fails its test is the seller's problem on eBay ("not as described") and usually under the other sellers' defect
terms. Return shipping is our estimate ([how](#return-shipping-estimates)).

| part | seller | terms (seller's words, link) | window | who pays return shipping | return shipping (est.) | restocking | warranty | incoming test | test date (who) | risk |
|---|---|---|---|---|---|---|---|---|---|---|
| **L1** laser, IPG YLR-400-SM-EOS, used, $2,099.99 + freight | OCO Industrial, El Paso TX: [own store, M6860](https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6860), or [eBay 366864369774](https://www.ebay.com/itm/366864369774) | store: "30-day guarantee from delivery, with an RMA"; "The buyer is responsible for return shipping" ([returns page](https://ocoindustrial.com/returns-privacy/), Pi, 09:00 and 09:44 UTC). eBay: "30 days returns. Seller pays for return shipping." (item page, Pi, 09:45 and 23:44 UTC) | 30 days from delivery; in hand Dec 28 - Jan 5, closes **Jan 27 - Feb 4** | store: buyer; eBay: seller | LTL, 100 lb, 26 x 30 x 16 in, crated: $300-600 | store: 10 % for change of mind; none for OCO's error | the 30 days: "fix the item ..., refund your money, or replace the item" | [T-L1](#t-l1-laser) | unbox Dec 30 (Josh); power-on when 220 V is in; emission about Jan 13 (with the LSO) | **high** |
| **L10** chiller, TEYU CW-6000DN 110 V, new, $999 + freight | [Cloudray Laser](https://www.cloudraylaser.com/products/cloudray-s-a-cw-6000-industrial-chiller) | "For laser machine product and high-value products(value ≥$1000) , we don't offer 30-return policy"; "Except for quality problems, you will have to pay for your own shipping costs of item returning" ([refund policy](https://www.cloudraylaser.com/policies/refund-policy)) | accessories: 30 days after receipt (its terms of service say 45); not stated for this order | buyer, except quality problems | box 66 x 48 x 92 cm, 43-62 kg: $200-400 to Cloudray's Portland OR dock | 15 % unopened, 20 % opened, on price + tax + freight | 24 months from the order date (Cloudray); 2 years (TEYU) | [T-L10](#t-l10-chiller) | the day it lands | **high** |
| **M1d** used Zaber X-LSM150A, $999 + $199 + import fee | [eBay 257294464067](https://www.ebay.com/itm/257294464067), a seller in Bnei Brak, Israel | "30 days returns. Buyer pays for return shipping. If you use an eBay shipping label, it will be deducted from your refund amount." (item page, Pi, 09:45 and 23:44 UTC); "Used", "US $999.00or Best Offer", "Last one", "US $199.00 Expedited Shipping", "Import fees due prior to delivery." | 30 days from delivery; eBay's estimate "between Tue, Dec 29 and Wed, Dec 30" (23:44 UTC), so it closes about **Jan 28-29** even if the package waits at the carrier | buyer; seller if not as described | to Israel: USPS $90-125, courier $150-300; the ~$120 import fee is lost | none stated | none: Zaber's is "12 months from the date of shipment" ([terms](https://www.zaber.com/documents/Zaber-General-Terms-and-Conditions-of-Sale.pdf)), to its own buyer | [T-M1d](#t-m1d-zaber-stage) | the day it lands, on a bench supply; else Tue Jan 5 (Chris, Josh) | **high** |
| **L3** scan head, SCANLAB hurrySCAN 25, used, $1,286.29 + $53.73 | [eBay 358291508540](https://www.ebay.com/itm/358291508540), CDN Systems LLP, Leander TX | "Used", "Removed from a working system"; "30 days returns. Buyer pays for return shipping." (Pi, 03:16, 09:47 and 23:51 UTC) | 30 days from delivery; in hand Dec 18-22 (eBay's estimate Dec 19-23), closes **Jan 17-22** | buyer; seller if not as described | UPS Ground, $1,300 declared: $50-80 | none stated | none stated | [T-L3/L5b](#t-l3-and-t-l5b-scan-head-and-rtc4-as-a-pair) | Tue Dec 29 (Josh), with L5b in a borrowed PC; Tue Jan 5 if 350 EB is closed | medium (a borrowed PC) |
| **L5b** RTC4 PCIe card, used, $340 | [eBay 366737163447](https://www.ebay.com/itm/366737163447), theGrandHub, Sacramento CA | used; "30 days returns. Buyer pays for return shipping." (Pi, 03:15, 09:47 and 00:02 UTC) | 30 days from delivery; in hand Dec 21-29 (eBay's estimate Dec 22-30 at 00:02 UTC; Dec 22-29 at 09:47), closes Jan 20-29 | buyer; seller if not as described | $20-35 | none stated | none stated | [T-L3/L5b](#t-l3-and-t-l5b-scan-head-and-rtc4-as-a-pair) | Tue Dec 29 (Josh), with L3 in a borrowed PC; return it by Jan 20 if the board passes its Jan 12 gate | medium (the driver and a borrowed PC) |
| **G5** trace O2 analyzer, Alpha Omega Series 3000, used, $650 + $27.65 | [eBay 327057111430](https://www.ebay.com/itm/327057111430), SURPLUSASSETHOLDINGSINC, Galion OH | used, "LAST ITEM AVAILABLE" (still listed at 23:43 UTC); "30 days returns. Buyer pays for return shipping." (Pi, 03:17, 09:47 and 23:43 UTC) | 30 days from delivery; in hand Dec 21-28 (eBay's estimate Dec 21-26), closes Jan 20-27 | buyer; seller if not as described | $30-60 | none stated | none stated; [Process Insights](https://www.process-insights.com/products-3/oxygen-analyzers/rma-for-oxygen-monitors/) evaluates used units for a fee | [T-G5](#t-g5-trace-o2-analyzer) | air: the day it lands (Audrey); argon: Thu Jan 7 | low |
| **L4** f-theta lens, LINOS 4401-288-000-20, used, $539.99 | [eBay 298724791756](https://www.ebay.com/itm/298724791756), Maverick Industrial Sales, Baroda MI | used, "30-day warranty"; "30 days returns. Seller pays for return shipping." (Pi, 03:17, 09:47 and 23:42 UTC) | 30 days from delivery; in hand Dec 21-23 (eBay's estimate Dec 19-23), closes Jan 18-22 | seller | $20-40, on the seller's label | none stated | 30 days | [T-L4](#t-l4-lens) | the day it lands (Audrey); on L3's thread Dec 29 | low |
| **A30** scan controller board (issue 551), 5 assembled, 4 layers, about $553 delivered (UPS DDP, with JLC's 35 % tariff), in place of C1 | [JLCPCB](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service), Shenzhen | "you need to submit a complaint in our system within three months from the date of receipt"; "if there is indeed some soldering defect, after verification, we will compensate based on the soldering fee we charge"; "The PCBA order cannot be canceled once the PCB production has started."; "if there is some damage to boards or parts in transit, JLC will not take the final responsibility" (assembly terms, read 23:08 UTC) | custom: no returns; a complaint, with photos, within 3 months of receipt (lands about Dec 30 - Jan 5, so about Mar 30 - Apr 5) | n/a: JLC asks for photos ("Circle the location of the problem on the picture of the entire board", [complaints](https://jlcpcb.com/help/article/how-to-make-a-quality-complaint)) | $0 | n/a | none beyond the complaint: "the compensation would not cover the cost of the entire board", and in the absence of a visible fault JLC "shall not be ultimately liable" | [T-A30](#t-a30-scan-controller-board) | the day it lands (Josh, Audrey); the full check is the Jan 12 bench gate | low: 5 boards for the 1 FT-1 needs; a design fault is ours, not JLC's |
| **C1** refurbished Dell OptiPlex 7060 Tower, $414.99: **later**, only if the board misses its Jan 12 gate | [Reebelo](https://reebelo.com/collections/dell-optiplex-7060-tower) (CNB Computers USA, Houston TX) | "you can return your device for free. Please get in touch with our customer service team within 30 days after the delivery date to receive your prepaid return label." ([policy](https://reebelo.com/policies/warranty-and-refund-policy)) | 30 days from delivery; damage within "4 business days following delivery" | Reebelo (prepaid label) | $0 | none stated | "up to 12-Month Vendor Warranty"; void if "opened for repair or diagnosis by anyone other than the vendor" | [T-C1](#t-c1-pc-only-if-bought-later) | the day it lands, if bought | low |
| **Xometry** CNC: MK-02a, MK-02b, MK-04, MK-05, MK-07, MK-03 (Q45-2968-7519, about $1,500) and the T3 block MK-24-S (F1e, $256.99) | [Xometry](https://www.xometry.com/service-agreement/), economy ("Least Expensive"), may be made overseas | "Customers may submit a Return Merchandise Authorization (RMA) request for up to 180 days after a part's delivery" ([return policy](https://community.xometry.com/kb/articles/653-xometrys-return-policy)); "YOU MAY NOT CANCEL AN ORDER ONCE IT HAS BEEN PLACED" | custom: no returns; RMA for non-conforming parts within 180 days of delivery | Xometry: "repair or replacement is at Xometry's expense" | Xometry's (not stated) | n/a | "six (6) months from the date of shipment": repair, replace or refund | measure each against its drawing | Mon Jan 4 - Tue Jan 5 (Chris) | medium: a remake from overseas lands after FT-1; 117 EB is the fallback |
| **SendCutSend** CNC MK-09c, MK-09g ($627.36, card) and laser-cut pieces ($239) | [SendCutSend](https://sendcutsend.com/terms-of-service/) | "if there are problems with your parts, please contact us within 10 days of receiving your shipment." ([terms](https://sendcutsend.com/terms-of-service/)); "If you're not happy with your parts, we'll give you a refund or remake on the spot." ([CNC](https://sendcutsend.com/services/cnc-machining/)) | 10 days from receipt (its [refund policy](https://sendcutsend.com/refund-policy/) says 30); CNC in hand Dec 22-23: **report by Jan 1-2** | "Do not ship your parts back ... unless requested" | usually $0 ("recycle unusable parts") | none stated | remake or refund, case by case | measure against the drawing | Wed Dec 23 (Josh's bench session with MK-09c/g); laser-cut pieces Jan 4-5 | medium (10 days, over the break) |
| **OSH Cut** laser-cut plates ($674) | [OSH Cut](https://www.oshcut.com/terms-of-service), Spanish Fork UT (will-call) | "notify us in writing of any defects within thirty (30) business days. Failure to do so constitutes acceptance." | 30 business days from receipt; will-call Dec 28, closes about Feb 9 | not stated; drive it back | $0 (about 15 miles) | none stated | "repair, replacement, credit, or refund" | measure against the drawing | the day they're picked up (Audrey) | low |
| **L8b** chamber window, Edmund #29-606 or #17-561 ($595-905), + cover slide | [Edmund Optics](https://www.edmundoptics.com/return-policy/) | "return a stock product within 30 days of purchase"; "Shipping and handling charges will not be refunded." | 30 days from purchase (placed Fri Dec 18: Jan 17); its [terms](https://www.edmundoptics.com/terms-and-conditions/): "accept or reject ... within thirty (30) days after receipt" | buyer (not stated) | $15-25, insured | "A minimum 25% restocking fee" for returns between 31 and 120 days; its [FAQ](https://www.edmundoptics.com/contact-support/customer-service-frequently-asked-questions/): "Our minimum restocking fee is 25%." | "only products found to be defective are accepted for repair or replacement for a period of one (1) year from invoice date" | [T-L8b](#t-l8b-window) | the day it lands (Audrey) | low |
| **L9** beam dump, EKSMA 990-0820 ($376, out of stock) | [EKSMA Optics](https://www.eksmaoptics.com/pages/18/terms-conditions), Vilnius | "Standard Products may be returned within 30 (thirty) calendar days from receipt, subject to the Seller's prior written authorisation (RMA)."; damage "no later than ten (10) business days from delivery" | 30 days from receipt; ship date unknown | buyer, "unless the return results from defect" | to Lithuania: $60-150 | "up to twenty percent (20%)" | 12 months from delivery | inspect; flow test on the chiller | the day it lands | medium (no date; import fees are the buyer's) |

About JLCPCB (A30):
- **Its refunds can go to "JLC Balance" rather than the card**
  ([refund setting](https://jlcpcb.com/help/article/how-to-set-up-refunds-to-jlc-balance)). The payment screen has an
  "Order refunds to your JLC Balance" box: leave it unticked. Otherwise, "You can withdraw your refund from JLC Balance
  to the original payment method within 6 months".
- **The piston and hopper board** (issue 552, PR 554) isn't on the list under the cap: A30 used the headroom. If it is
  added to the same JLC order later, the same terms apply.
- **Transit damage is on us** with JLC's standard packing, so photograph the box before opening it.

Thorlabs is on the list only for S2's glasses and F1's mounts ([the rest](#the-rest-of-the-rows-by-seller)).

## The rest of the rows, by seller

Everything else bought now over about $150 comes new from a distributor, through ME Orders unless noted. Their terms
are routine, but five details matter over the break: who pays the return freight, the deadline to report damage, the
restocking fee, what can't be returned at all, and whether the refund comes back as a credit only. Quotes read 08:50-09:01
UTC; a "snippet" is a search engine's copy of the seller's page, not a page read directly.

| seller | rows | window | restocking | damage or shortage: report within | can't be returned | refund | note |
|---|---|---|---|---|---|---|---|
| [AutomationDirect](https://cdn.automationdirect.com/static/legal/returnsandwarrantytandc.pdf) | C6, H2b, H5, G7, S1, E1 (part), L6 (part), C2 (part), M2 (part) | "a 45-day money-back period from the date of purchase" | after 45 days, "a graduated scale" ([FAQ](https://support.automationdirect.com/faq/showfaq.php?id=1543)); none inside 45 days; no returns "longer than 6 months from the date of purchase" | "within 48 hours of receipt" ([shipping terms](https://cdn.automationdirect.com/static/specs/adshipoptionsUS.pdf)) | hazmat goes back at the customer's risk | "credit card or original method of payment" ([FAQ](https://support.automationdirect.com/faq/showfaq.php?id=1544)) | buyer pays return freight; RMA online |
| Digi-Key ([terms](https://www.digikey.com/en/terms-and-conditions), [return policy](https://www.digikey.com/en/help-support/returns-and-order-issues/return-policy)) | S1, S5, C4, C3 (part), H2b (part), M2 (part); C5's SDR-240-24, if bought there, is a Marketplace item | "within sixty (60) days of date of invoice"; Marketplace: "within 30 days of the invoice date" ([snippet](https://www.digikey.com/en/help-support/dk-marketplace/marketplace-order-issues)) | "may be subject to a restocking charge" for customer error | "immediately" (no deadline) | "Non-Cancellable/Non-Returnable" items, custom parts | "a credit to your account with DigiKey" possible | page-fetcher read (Digi-Key blocks curl); its API, 00:00 UTC Dec 18: no line on this list is NCNR or a Marketplace item |
| [80/20 Inc.](https://8020.net/returns/) | E4, B10, B5 (part), L12 (part), C6 (part), C6b | stock parts "up to 60 days after the date of delivery" | 15 % stock parts, 20 % full-length bars | "cosmetic or shipping concerns within 15 days" | "Products with machining or cuts are not eligible for return" | "original payment method" | everything here is cut to length: check lengths the day they land |
| [Global Industrial](https://www.globalindustrial.com/returns) (snippet) | B1 workbench ($769, freight), S15, S17 (part) | "within 30 days of receipt" | "15% restocking fee" | "within 5 business days of receipt" | custom and assembled items (summary) | "credit will be issued toward future purchases only" | **B1: inspect the crate at delivery**; the refund is store credit |
| [Thorlabs](https://media.thorlabs.com/contentassets/dccc49005bd44a67b688dd5fb3acc4e0/thorlabs_terms_and_-agreements.pdf?v=0203022430) | S2 glasses ($652), F1 mounts ($421) | its terms of sale (read 23:21 UTC): "No other Product returns are permitted without Thorlabs' written consent" (other than warranty repair or replacement); a search snippet gives 30 days from purchase, unopened | cancelling needs "the applicable cancellation and/or restocking charge" | not stated | "custom, non-standard, or otherwise modified Products" can't be cancelled | warranty: repair or replace; "Buyer is responsible for shipping cost" to Thorlabs | "Opto-Mechanical Components: Lifetime Warranty"; ask before returning anything; open S2's box only to fit-check one pair |
| [Uline](https://img.uline.com/is/content/uline/terms_ENUS_pdf) | S21, S22, S26, S19 (part) | "within 30 days of Customer's receipt" | not stated | freight damage on the delivery receipt; carrier inspection "within 10 business days" | custom and made-to-order | not stated | Uline pays the return if it is at fault |
| [Brennan Industries](https://brennaninc.com/content/pdf/BI-Terms-of-Sale.pdf) | G3b, G7, G9 | "within one (1) year from date of purchase" | "twenty percent (20%)" minimum | "five (5) business days after receipt" | "Non-stock, special order ... custom items" | credit, within a year | count fittings on arrival |
| [Safety Emporium](https://www.safetyemporium.com/policies/) | S19 Met-L-X ($484) | "within 30 days of receipt" | "up to 25%" on some items | the same 30 days | custom and "consumable" items | "the same method used to transact the original purchase" | a 50 lb pail: don't open it to check |
| [Solutions Direct](https://www.solutionsdirectonline.com/return-policy) | E1 stainless box ($694) | "purchased within the last 30 days, unused, in the original carton" | "varies by manufacturer" | not stated | custom orders | not stated | the box is cut on the VF-4 Jan 6: check it before cutting |
| [Digilent](https://digilent.com/shop/shipping-returns/) | C3's MCC 134 and MCC 128 HATs ($352) | sold through distributors ("Digilent products are sold and fulfilled through our authorized distributor network"), whose terms apply; Digilent's own: "within 30 days of purchase" | Digilent's own: "Opened or used items being returned will be charged a 20% restocking fee." | not stated | not stated | not stated | buy from Digi-Key with the rest of C3, so Digi-Key's 60 days apply |
| [McMaster-Carr](https://www.mcmaster.com/returns) | G4, F1 (part), G3b (part), G7 (part), F1t (part) | "There is no time limit on returns" | "There are no restocking fees." | not stated | not stated | "Credit will be given to the original purchaser" | the easiest returns on the list |
| Swagelok (Salt Lake center: no posted terms; [Cleveland's](https://cleveland.swagelok.com/en/resources/terms-and-conditions) as an example) | G10, G3b (part) | "within 60 days of invoice date" | "a minimum 25% restocking charge" | "within 5 days after receipt" | specials, custom assemblies, tubing | not stated | ask the Salt Lake center for its terms |
| [PartsSource](https://www.partssource.com/policies/termsandconditionofsale) | S18 non-sparking tools ($387) | "within five (5) business days of the original date of receipt" | "a minimum twenty-five percent (25%)" | the same 5 business days | every line "under $250 is non-returnable" | credit in 15 business days | **effectively final sale**: open and check the day it lands |
| [LulzBot](https://lulzbot.com/sites/5ea1795e2cee8d0001d7d424/assets/695ea1ffe5eda76170e06230/LulzBot_Limited_Warranty_and_Return_Policy.pdf) | H1 heaters ($300) | "within thirty (30) days of purchase" | 15 % | not stated | "Products that have been used or fully/partially installed" | "the original form of payment" | check resistance before fitting (installed heaters can't go back) |
| [Global Test Supply](https://www.globaltestsupply.com/content/returns), [Baker's Gas](https://bakersgas.com/policies/refund-policy) | G1b flowmeter and regulator | 30 days of receipt; Baker's: "within 14 days of the receipt" | Baker's: "up to 25%" on special orders | Baker's: "within 24 hours" | used items (Baker's) | credit; Baker's: the payment method | test the regulator on the cylinder Jan 7 |
| [DENIOS US](https://www.denios-us.com/terms-conditions) | S17 bonding cable ($107) | "within 30 days from receipt of delivery" | "a 25% restocking fee" plus both ways' shipping | to the carrier | "Damaged items will not be refunded" | not stated | McMaster's reel ($295) returns more easily |
| [TRC Electronics](https://www.trcelectronics.com/policies/terms-of-service) | H2b's Mean Well HRP-600-24 ($153), L6 ($96), C5 ($140), C2 (part) | "within 60 days of sale" for resellers | "a minimum of 25%" | not stated | **"All orders to end-users are non-cancelable and non-returnable."** | not stated | final sale for the lab: check it powers up on arrival |
| [CanaKit](https://www.canakit.com/Pages/FAQs.aspx) | C2 Raspberry Pi kit ($110) | "within 15 calendar days of receipt" | 15 % | "within 5 business days" | not stated | not stated | boot it the day it lands |
| [StepperOnline](https://www.omc-stepperonline.com/return), Amazon | M2's piston parts (card) | StepperOnline (read 23:22 UTC): "you may return them within 30 days of receipt", authorized returns only, and returns to China "must be sent via FedEx or DHL"; Amazon: holiday buys "can be returned until January 31, 2027" ([Amazon](https://www.aboutamazon.com/news/retail/amazon-holiday-return-policy)) | StepperOnline: "A restocking fee equivalent to 10% of the goods value will be deducted from your refund" | to the carrier | StepperOnline: "customized products unless they are defective" | StepperOnline: "Original shipping, packaging fees, and return shipping costs are non-refundable"; a defective item goes back on "the prepaid return shipping label provided by us"; refunds to "your credit card or original method of payment" | low value |
| [Speedy Metals](https://www.speedymetals.com/t-returns.aspx), MSC (snippet) | F1, F1t, G10, G3b, M3 stock | none on cut stock: "does not accept returns on cut pieces of metal" | - | - | cut stock (MSC: "final sale") | replacement if "processed incorrectly" | measure lengths on arrival |
| [JMAC Supply](https://www.jmac.com/return-policy/) (Macurco OX-6 at $553.50, "+ Free Shipping", "Limited Stock", read through the Pi 23:23 UTC) | S4 room O2 monitor ($554) | "returns for stocked material within 90 days of the date of the original invoice for free", with an RMA first ("RMAs are valid for 14 days") | none for stocked items | "JMAC Supply is not responsible for items lost, damaged or stolen in transit" | **"Any item which has been Opened or Used"**, and "All factory and special ordered materials" | "Credit will not be issued for any original shipping or handling charges" | **opening the box ends the return.** Defects go to Macurco: "Two Year Replacement Warranty", and "Customers must pay the shipping fees for returning the item" ([Macurco's warranty policy](https://macurco.com/return-warranty-policy/)) |
| [RS](https://us.rs-online.com/view/returnpolicy/) (formerly Allied; read through the Pi 23:54 UTC) | S1's IDEC FB3W-413Z box ($55), if bought there | "Authorization to return Products must be obtained from RS, which authorization may be granted by RS in its sole discretion." | "Product returned due to Customer error may be subject to a restocking fee." | "written notice of rejection is received by RS within ten (10) days after delivery" | "Non-standard Products may not be returned." | credits; unused ones carry "a monthly dormant account fee" after 24 months | "Return freight charges must be prepaid by Customer"; open the box the day it lands |
| [DwyerOmega](https://www.dwyeromega.com/en-us/help/returns) (read through the Pi 23:49 UTC) | H3's type K probe ($45); H2b's CN708 is bought at Digi-Key | "We accept returns within 90 days of the original invoice date" | "0-30 days: Full return accepted", "31-60 days: Subject to a 10% restocking fee", "61-90 days: Subject to a 20% restocking fee" | not stated | "'Built-to-Order' or 'Custom' products or those specified on an order as 'Non-Cancelable/Non-Returnable.'" | "a credit will only be issued after such confirmation" | returns "unused and in resalable condition"; DwyerOmega sends a label when it pays |
| [Airgas](https://www.airgas.com/terms-of-sale) (terms of sale, read through the Pi 23:52 UTC) | G2b's Harris header, pigtails and valve, if bought there (G2b waits on EHS's OK) | "No Products shall be returned to Seller without Seller's written authorization." | "a fifteen percent (15%) restocking Charge on all Products returned to Seller" | claims "IN WRITING WITHIN NINETY FIVE DAYS AFTER THE EVENT" | "nitrile gloves, disposable clothing, and disposable respirators are sold on a final, non-cancelable, non-returnable, non-refundable basis" | for non-conforming products, "AT SELLER'S OPTION, THE REFUND OF THE PURCHASE PRICE OR REPLACEMENT" | Airgas.com doesn't list the 9103310 ("We are currently unable to find the product"), so it's a branch order: ask whether it's a special order. Airgas passes on the maker's warranty for others' products |
| local gas supplier | G2 (cylinder rental and first fill) | a rental: the cylinder goes back when empty | - | leaks or a bad valve: refuse the cylinder at delivery | - | - | check the valve and the fill pressure on arrival |

## eBay's rules that apply to every eBay buy (L3, L4, L5b, G5, M1d, and L1 if bought there)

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

## Return shipping estimates

None of these is a carrier's quote; each is from the part's weight and size and the sender's own charge for the same
lane where the listing showed one.

| part | basis | estimate |
|---|---|---|
| L1 laser | OCO's page: "Weight 100 lbs", "Dimensions 26 × 30 × 16 in". One pallet, about 150 lb crated, class 85-100, Provo to El Paso (about 870 miles), dock to dock, insured for $2,100. A 100 lb box fits UPS's limits, but a fiber laser shouldn't go as a parcel | **LTL $300-600** (the same range `order-now.md` uses for the trip in) |
| L10 chiller | [TEYU](https://www.teyuchiller.com/industrial-chiller-system-cw-6000-3kw-cooling-capacity_in1): "Package dimension 66 × 48 × 92cm"; 43-62 kg gross (two resellers' listings, seen as search snippets, give 74 x 60 x 109 cm); to Cloudray's Portland OR dock. If Cloudray wanted it in China instead, air freight would cost several times more | **LTL or UPS Ground $200-400** |
| M1d stage | about 4-7 lb boxed. USPS Notice 123 (read Dec 17): Israel is price group 4; Priority Mail International retail $89.15 (4 lb) - $107.35 (7 lb), Priority Mail Express International $102.20-121.55; a courier $150-300. The import fee (about $120) and any carrier brokerage fee are lost | **$90-125 by USPS, plus insurance** |
| L3 head | the seller charged $53.73 UPS Ground for the trip in; insure for $1,300 | $50-80 |
| G5 analyzer | the seller charged $27.65 USPS Ground Advantage for the trip in | $30-60 |
| L5b card | 1-2 lb box, insured for $340 | $20-35 |
| L4 lens | the seller pays | $0 to us |
| L8b window | a small box, insured | $15-25 |
| L9 dump | small box to Lithuania | $60-150 |
| C1 PC (if bought later) | Reebelo's prepaid label | $0 |
| A30 boards | no returns; JLC asks for photos | $0 |
| Xometry, SendCutSend, OSH Cut pieces | the shops pay or say to recycle; OSH Cut is a 15-mile drive | about $0 |

## Paying, and how refunds come back

- **Sterling's card (one transaction each, under $3,500):** L1, L3, L4, L5b, G5, M1d, SendCutSend's CNC pieces, the
  piston parts (Amazon, StepperOnline), and L9 if it's bought. Refunds go back to the card: eBay: "For most purchases,
  buyers are refunded to their original payment method"; SendCutSend: "applied to your credit card or original method
  of payment". BYU's card agreement (a search engine's copy; the page came back empty through the rig) puts returns on
  the cardholder and says merchants credit the card, never cash or store credit. So when SendCutSend offers a
  gift-card code or JLCPCB its "JLC Balance", ask for the card instead.
- **ME Orders:** Xometry, OSH Cut, Edmund, Cloudray, JLCPCB (A30) and the distributors. A return there is an RMA
  against BYU's order and a credit to its account, and the office may not process one until Mon Jan 4. Global
  Industrial's refund is "credit ... toward future purchases only". Nothing in the window depends on the office,
  though: report damage and request an RMA from the receiving end (Audrey, with the PO number and photos), and let the
  office handle the credit.
- **Requisitions and POs:** none now (the Zaber requisition is off).
- **Freight on delivery:** for L1, B1 and L10, inspect the crate at the dock and write any damage on the delivery
  receipt before signing. Uline asks for it; Edmund, OCO and Cloudray put transit risk on the buyer once the goods leave
  them.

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

Needs a borrowed Windows 10 or 11 tower with a free full-height PCIe slot and local admin rights (C1 is now `later`),
the ±15 V supply (L6), the XY2-100 cable (L7) and SCANLAB's RTC4 software package (driver, RTC4DLL, the 1:1 correction
file). About 2.5 h, Tue Dec 29 (Josh); Mon Jan 4 or Tue Jan 5 if 350 EB or the PC isn't available. If no PC can be
borrowed by Jan 12, test the head on the new board (A30) once it passes T-A30, before Jan 17.

1. **Inspect the head (the day it lands, Audrey, 15 min).** Photograph the label and serial. Look into the input
   aperture and through the output with a flashlight: mirrors present, no burns or chips, no loose parts rattling.
2. **RTC4 enumerates (Josh, 30 min).** Fit the card in the borrowed PC, boot, and check Windows' Device Manager lists
   it (a SCANLAB device). Install the driver; run SCANLAB's demo or a few lines against RTC4DLL that load the program
   and correction files and read the card's version and serial. Pass: card found, driver loads, version and serial
   read back.
3. **Test outputs (15 min).** Toggle the laser-control outputs (LASERON, and the laser 1/2 signals) from software and
   see them change on a multimeter or the lab's scope at the laser connector. Pass: each output follows the command.
4. **Galvo motion (45 min).** Power the head from L6 (±15 V), connect L7, and command a 20 mm square and a line at
   the field corners. Shine a flashlight or the LSO-approved red pointer into the input aperture and watch the spot
   trace the pattern on a card; listen for grinding. Read the XY2-100 status word (power and temperature OK). Pass:
   both axes move to the commanded positions smoothly, the status is OK, and the head stays quiet and cool.
5. **Capture the reference (15 min).** With the lab's scope (or a logic analyzer, if one is on hand), record the card's
   CLOCK, SYNC and CHAN1 at the DB-25 while it jumps between two known positions. These are the frames the new board
   has to match (issue 549). Then take the card and its driver out of the borrowed PC.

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

### T-S4, room O2 monitor

Thu Jan 7, with T-G5 and G2's argon (Audrey, 30 min). Opening the box ends JMAC's return, so it stays sealed until
then; after that a fault is a claim on Macurco's two-year warranty. Power the OX-6 from 24 V DC, let it warm up, and
read room air. Then hold a bag over the sensor and let a little argon in. Pass: air reads 20.9 ± 0.5 %, the reading
falls, and the alarm relay trips at the set point FT-1 uses (19.5 %, ROOM_O2_LOW in
[`../control/README.md`](../control/README.md)).

### T-M1d, Zaber stage

The day it lands if the lab has a 24-48 V DC supply of 1 A or more and a cable to the stage's data port; otherwise
Jan 5-6, when C5's 48 V supply and M1e's X-USBDC cable are in (Chris, Josh; 45 min). Photograph the label and the
connector. In Zaber Launcher: detect the device and read its firmware and serial; home; move to 0, 75 and 150 mm;
home again. Put a dial indicator on the carriage and repeat home-then-move-to-100 mm five times. Pass: detected, homes
without a fault, full 152.4 mm travel, smooth and quiet, and repeats within 0.02 mm on the indicator.

### T-L10, chiller

The day it lands (about 1 h): inspect the crate before signing (Cloudray: "please contact us immediately"), photograph
the nameplate (CW-6000DN, 110 V 60 Hz). Fill with distilled water, run it on a 120 V 20 A outlet with the outlet and
return joined by a hose loop, and set 22 °C. Pass: no leaks, no flow or level alarm, and it holds 22 ± 0.5 °C for 30 min
after settling.

### T-L8b, window

The day it lands (Audrey, 10 min): check the label (#29-606 NIR II coated, or #17-561 uncoated) and measure Ø100 x 5 mm
with calipers, handling it by the edge in gloves. Under a flashlight, look for chips at the edge and scratches or
coating defects in the clear aperture. Pass: the right part, in size, no damage. Leave it in its box until MK-02a's seat
is ready, so it stays returnable.

### T-A30, scan controller board

The day the boards land, about Dec 30 - Jan 5 (Audrey receives, Josh tests; about 1 h). JLC's three months leave time
for a complaint, but the Jan 12 bench gate needs a working board, and a soldering fault is easiest to show before
anyone reworks the board.

1. **Receive (Audrey, 10 min).** Photograph the box before opening it (transit damage is ours), then both sides of
   each board, and all five together: JLC's complaint form wants the whole board with the fault circled, and every
   affected board in one picture.
2. **Inspect (Josh, 20 min).** Under a loupe or the lab's microscope, against the assembly drawing and JLC's 3D
   production file: no missing or tombstoned parts, no bridges on the fine-pitch isolators and transceivers or the
   Pico 2's castellations, and the diodes' bands where the drawing puts them.
3. **Power up (Josh, 20 min).** No USB, nothing on the head or laser connectors. 24 V into J1 from a bench supply
   limited to 0.25 A: the board should draw about 0.1-0.16 A (2.1-3.8 W from J1 in the board's power model). Read the
   5V, 3V3 and 3V3_H test points. Pass: within 5 % of 5.0 and 3.3 V, and nothing warm to the touch after 5 min.
4. **The Pico 2 runs (10 min).** USB in with BOOTSEL held: it mounts as a drive; flash a test build that toggles the
   status LEDs. Pass: it runs.

Pass on at least two boards (one for FT-1, one for the bench). A board that fails steps 1-3 with a visible fault is a
complaint to JLC, with the photos; a board that fails with no visible fault is likely the design, and stays ours.

### T-C1, PC (only if bought later)

The day it lands (20 min): report shipping damage within Reebelo's 4 business days. Boot it, check Windows activates,
and note the RAM, the drive's health (SMART) and two full-height PCIe x16 slots. Pass: boots clean, both slots
present. Fitting the RTC4 isn't "opened for repair", but keep the case seals intact where there are any.

### T-pieces, made-to-order pieces (Xometry, SendCutSend, OSH Cut)

The day they land: against Audrey's receiving checklist (Dec 19-20), measure each piece's critical dimensions on its
drawing, check threads and hole counts, and photograph anything out of tolerance with a scale in the frame. Report the
same day, with photos: SendCutSend within 10 days, OSH Cut within 30 business days, Xometry within 180 days.

## Incoming-test schedule

The people and days are [`break-plan.md`](break-plan.md)'s. BYU holidays: Dec 24-25 and Dec 31 - Jan 1. Dec 28-30 are
working days if 350 EB takes in packages; the last column is the plan if it doesn't (everything that lands after Dec 23
is then in hand Mon Jan 4).

Jacob is in person Fri Dec 18, Mon Dec 21 and Tue Dec 22 (11:30-2) (PR 548, not yet in this branch's break plan),
so he can take the first checks on those days too.

| day | who | tests | if 350 EB is closed Dec 24 - Jan 1 |
|---|---|---|---|
| by Wed Dec 23 | Sterling or Josh | **line up a Windows tower to borrow** for the RTC4 (CAEDM or a lab; [message above](#messages-to-send-before-paying)) and download SCANLAB's RTC4 package | same |
| Mon Dec 21 - Wed Dec 23 | Audrey (receiving), Josh | open every box the day it lands: T-L3 step 1 (head), T-L4 (lens), T-G5 (air), T-L8b (window), T-pieces for SendCutSend's CNC pieces (**Wed Dec 23, Josh's bench session: report by Jan 1-2**) | same |
| Mon Dec 28 | Audrey | the first checks on whatever landed over Christmas; OSH Cut's will-call pieces (T-pieces) | nothing lands; OSH Cut's pickup still works |
| Tue Dec 29 | Josh (after the Pi I/O node), Audrey | **T-L3 + T-L5b as a pair** in the borrowed PC (2.5 h), L4 on L3's thread | moves to Mon Jan 4 or Tue Jan 5 |
| Wed Dec 30 | Josh | **T-L1 steps 1-2** (the laser check-in: crate, label, fiber, interlock pins; no power); T-A30 if JLC's boards have landed | moves to Mon Jan 4 or Tue Jan 5 |
| Mon Jan 4 | Chris, Audrey | T-pieces for Xometry's six pieces; M1d's first look if it has landed; T-A30 steps 1-2 if the boards landed over the break | + the first checks on everything held over the break |
| Tue Jan 5 | Chris, Josh, Audrey | **T-M1d** (C5's 48 V supply and M1e's cable in); SendCutSend's laser-cut pieces; T-A30 steps 3-4 | + the L3/L5b pair test and T-L1 steps 1-2 |
| Wed Jan 6 - Fri Jan 8 | all | T-G5 and T-S4 on G2's argon (Thu Jan 7); T-L1 step 3 once a 220 V outlet exists; T-L10 the day the chiller lands | same |
| Tue Jan 12 | Josh | the board's bench gate (issue 549): guide-beam traces from A30 on the head | same |
| about Wed Jan 13 | Josh, Chris, with the LSO | **T-L1 step 4** (low power into the dump), if the LSO, the circuit, the chiller and L9 are ready | same |
| Fri Jan 15 | Sterling | **keep or return the RTC4 card** (L5b): if the board passed Jan 12, open the eBay return by Wed Jan 20 and ship it (Josh) | same |

**Last days to ask for a return** (30 days from delivery unless noted; eBay counts from the estimated delivery date if
the package comes late):

| part | in hand | window closes | test planned | can it be met? |
|---|---|---|---|---|
| SendCutSend CNC | Dec 22-23 | Jan 1-2 (10 days) | Wed Dec 23 | yes, if the pieces are measured that day |
| L3 | Dec 18-22 (eBay: Dec 19-23) | Jan 17-22 | Tue Dec 29 (Tue Jan 5) | yes, 12-23 days spare, if the RTC4 software and a borrowed PC are in hand; otherwise on A30 by Jan 17, which is tight |
| L8b | Dec 23-30 | Jan 17 (30 days from purchase) | the day it lands | yes |
| L4 | Dec 21-23 (eBay: Dec 19-23) | Jan 18-22 | the day it lands | yes |
| G5 | Dec 21-28 | Jan 20-27 | the day it lands; argon Jan 7 | yes |
| L5b | Dec 21-29 (eBay: Dec 22-30) | Jan 20-29 | Tue Dec 29 (Tue Jan 5); keep-or-return Jan 15 | yes, if the RTC4 software and a borrowed PC are in hand. A return after the board's Jan 12 gate has to be opened by Jan 20 |
| L1 | Dec 28 - Jan 5 | Jan 27 - Feb 4 | steps 1-2 Dec 30; power-on with 220 V; emission about Jan 13 | **at risk:** steps 1-3 yes once 220 V exists; emission only if the LSO, the circuit, the chiller and L9 are ready by about Jan 25. Fix: OCO's written extension or a pre-ship video (messages above), or buy through eBay |
| M1d | Dec 29-30 (eBay's estimate at 23:44 UTC; later if the import fee waits) | about Jan 28-29 (from the estimate, even if the carrier holds it) | Tue Jan 5, or the day it lands | yes, if someone pays the import fee when the carrier asks, and C5's 48 V supply and M1e's cable come by about Jan 20 (or a lab supply does) |
| L10 | not known | not known | the day it lands | **unknown** until Cloudray answers; don't order without a written ship date and return terms |
| OSH Cut | Dec 28 | about Feb 9 (30 business days) | the day they're picked up | yes |
| A30 (JLC boards) | about Dec 30 - Jan 5 | about Mar 30 - Apr 5 (3 months; a complaint, not a return) | the day they land | yes |
| Xometry | Jan 4-5 | 180 days | Jan 4-5 | yes; a remake can't make FT-1 (Jan 11), so 117 EB is the fallback |

## Method and caveats

- **Live reads, Dec 17 (UTC):**
  - OCO's returns page and the M6860 page, through the lab Pi (headed Chrome over the CubXL Pi's tunnel, which exits
    through BYU's network), 09:00-09:01, and again at 09:44-09:46. OCO's site refused the runner itself (HTTP 429, a
    Vercel check). OCO still showed the M6860 as "1 in stock · ready to ship" at 09:44, and again at 23:13 ($2,099.99,
    "Used - Good Condition").
  - eBay's Money Back Guarantee and Business Equipment Purchase Protection pages, through the Pi, 08:51-08:52.
  - Cloudray, Reebelo, Edmund, EKSMA, University Wafer, Esco Optics, Zaber, TEYU, IPG, SCANLAB and Process Insights:
    08:49-08:55, page text fetched directly; every quote was checked against the fetched text.
  - Xometry, SendCutSend, OSH Cut, JLCPCB, 80/20, Speedy Metals: 08:50-08:55, the same way. JLCPCB's assembly terms,
    complaint page and refund setting again at 23:08, for A30. MSC's pages refused every
    route, so its lines are search snippets.
  - The distributors: 08:50-09:01. Digi-Key, McMaster, Uline's FAQ and Amazon were read through a page fetcher (their
    sites refuse plain downloads); Global Industrial, Thorlabs' 30-day rule and StepperOnline are search snippets.
  - USPS Notice 123 (international prices), 08:58.
- **eBay item pages:** they refused the runner and the Pi from about 06:00 to 09:11 (HTTP 403), so the first version
  of this page used the Pi's reads of 03:14-03:22 UTC ([`out/live-reads-2026-12-17-pi.csv`](out/live-reads-2026-12-17-pi.csv)),
  Sterling's read of the Zaber listing and eBay's search pages (Pi, 09:10-09:11). **At 09:45-09:47 all six item pages
  loaded through the Pi:** L1, L3, L4, L5b, G5 and M1d are still listed, with the returns lines, delivery estimates,
  categories and Money Back Guarantee boxes in [`out/live-reads-2026-12-17-pi-returns.csv`](out/live-reads-2026-12-17-pi-returns.csv).
  OCO's older listing, 287712672728, is the Nov 25 Pi read
  ([`../../analysis/robotbuild_data/ebay-recheck.csv`](../../analysis/robotbuild_data/ebay-recheck.csv)). Re-read each
  listing's returns line at checkout.
- **Second check, 09:39-09:50 UTC.** A script fetched every linked page again and looked for each of the 164 quoted
  phrases in its text. The ones it couldn't match were checked by hand: OCO's pages and eBay's (through the Pi at
  09:44-09:47; OCO's FAQ answers are folded, so they were read from the page source), Digi-Key's terms and McMaster's
  returns page (through a page fetcher), and the pages the quotes actually came from. Every quote was found except
  these, which were corrected: Digilent's page no longer says "Purchase from one of our distributors", and Amazon says
  "until", not "through". These quotes were right, but are now linked to the page they come from: Zaber's terms of
  sale, SCANLAB's return page, Edmund's terms and FAQ, TRC's terms of service, Digi-Key's terms, AutomationDirect's
  FAQ and shipping terms, JLCPCB's help pages and TEYU's product page. Global Industrial refused the Pi too (HTTP 403),
  so its line is still a search snippet.
- **Resume run, 23:13-23:22 UTC:** eBay refused every route (HTTP 403, its "Something went wrong on our end" page, for
  item, search and home pages alike) through the CubXL Pi and two other lab Pis, so the eBay lines here are still the
  09:45-09:47 reads ([`out/live-reads-2026-12-17-pi-returns.csv`](out/live-reads-2026-12-17-pi-returns.csv) logs both
  passes). Digi-Key's API refused the token request (HTTP 401, the repo's `scripts/vendor_api.py` too), so its
  non-returnable (NCNR) flags weren't checked: look for "Non-Cancellable/Non-Returnable" in the Digi-Key cart.
- **Read in the resume run, 23:21-23:25 UTC, through the Pi:** JMAC Supply's OX-6 page and return policy, Macurco's
  warranty policy (its PDF), StepperOnline's return page; and Thorlabs' terms-of-sale PDF directly. These replace
  the earlier snippets and the unread JMAC line. Global Industrial still refused the Pi (HTTP 403) and MSC timed out,
  so those two stay search snippets.
- **Resume run, retry 2, 23:42-23:56 UTC, through the CubXL Pi (exit AS6510, Brigham Young University):**
  - eBay item pages: L4 (23:42), G5 (23:43), L1 and M1d (23:44) and L3 (23:51) loaded, each after one or two of eBay's
    error pages; L5b's got eBay's error page (HTTP 403) on five tries and loaded at 00:02 UTC. Logged in
    [`out/live-reads-2026-12-17-pi-returns.csv`](out/live-reads-2026-12-17-pi-returns.csv).
  - OCO's M6860 and M6861 pages (23:56; the descriptions are folded, so they were read from the page source),
    DwyerOmega's returns page (23:49), Airgas's terms of sale and its HCL9103310 page (23:48-23:52), and RS's return
    policy (23:54). RS's home and terms pages refused the Pi and the runner.
  - **Why Digi-Key's API refused the token at 23:13:** the stored `DIGIKEY_CLIENT_ID` and `DIGIKEY_CLIENT_SECRET`
    (and `MOUSER_API_KEY`) start with an invisible byte-order mark (U+FEFF), which `scripts/vendor_api.py` sends as
    part of the ID. With it stripped, Digi-Key issued a token at 23:40, but the day's 1,000 calls were already used
    up (HTTP 429 until 00:00 UTC). At 00:00 UTC Dec 18 it read all 19 Digi-Key lines bought now: no `Ncnr` and no
    `MarketPlace` flag on any ([`out/digikey-ncnr-2026-12-18.csv`](out/digikey-ncnr-2026-12-18.csv)). L10w's Omron
    G7SA relay (under $150) wasn't found by its part number. Mouser's API (same fix) and Findchips (through the Pi)
    were read for S1's three IDEC parts at 00:00-00:01.
- **Not read:** the Salt Lake Swagelok center's terms (no page), and BYU's card agreement (the page came back empty;
  a search engine's copy is used).
- **Estimates:** every return-shipping figure above. The in-hand dates and the people are `order-now.md`'s and
  `break-plan.md`'s, not re-derived.
- **Terms change.** A seller's page at checkout, and anything it confirms in writing, outrank this page.
