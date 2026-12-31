# FT-1 on a $35,000 hardware budget (issue 544)

Sterling has **$35,000 for hardware now, labor excluded**. FT-1's full bill of materials (PR 473) comes to about
$62,000 of hardware as the order rows stand. This is the cut plan that gets the first working FT-1 under $35,000,
with the Ø40 bed and the T3 bed's three sub-size tensile bars ([`t3.md`](t3.md)), and the list of everything that
waits, with when each item would be bought.

Numbers come from [`budget.py`](budget.py), which reads the order rows for one FT-1
([`../bom-full/order-rows.csv`](../bom-full/order-rows.csv): every row Sterling would order, with PR 466's mix of
made pieces bought outside over the break), applies [`decisions.csv`](decisions.csv) and adds
[`adds.csv`](adds.csv) (the lines bought in place of cut ones). Prose rounds prices over $1,000 to the nearest $500;
the tables give each sum to the dollar.

## The answer

- **Bought on Fri Dec 18: twelve orders in two rounds, about $9,000 ($8,820) paid, shipping and tax included**
  ([below](#bought-on-dec-18), [`bought.csv`](bought.csv)). Another $120 or so of import fee is due when the used
  Zaber is delivered. Four more orders placed that evening (about $875) are pending and still sit in the plan at its
  prices. **Left to buy now: about $25,500 ($25,273)**, with its tax and known shipping.
- **Now: about $34,000 of hardware ($34,213), with tax and shipping where known.** That leaves $787 under the cap
  ($781 if the pending four went through as recorded).
  It buys a working FT-1 with two beds: the Ø40 bed for first tracks and first coupons, then the T3 bed for three
  sub-size ASTM E8 tensile bars a build ([`t3.md`](t3.md), Sterling's question of 07:52 UTC). With them come:
  - the used laser, scan head and lens;
  - the sealed Class 1 box and its interlocks, eyewear, the room O₂ monitor and the beam dump;
  - the 86 L/min gas line;
  - the control cabinet;
  - a used Zaber recoater and a BYU-built screw piston;
  - the scan controller board and its enclosure (issue 551), in place of a Windows PC and the RTC4 card;
  - a chiller with a booster pump, for the laser, the scan head and the dump in series.
- **On PR 506's branch (issue 488, [`../wiring/`](../wiring/README.md)), merged with PR 294's branch on Dec 31: the now
  total is $34,306, $694 under the cap.** The wire list's and the gas notes' added parts are A42-A68 ($1,459 of
  lines, [`../wiring/out/bom-rows.csv`](../wiring/out/bom-rows.csv)), paid for by the substitutions in
  `decisions.csv` (in-stock sellers, Phoenix rails, a BYU-built opto board and pallet relief, the PC link later), so
  the net is +$64 on PR 294's $34,242. W01 and W02 moved from A40 and A41, which PR 294's branch gave the booster
  loop's flow switch and fittings, to A67 and A68. The eletechsup board (C3) was bought on Dec 18, after PR 506 chose
  the BYU-built board: it is not stranded, since the joined program can read it as the Modbus module `C15-MODBUS`
  names (`../audit-dec26/recheck/cap-recheck.md` section 4).
- **Dec 19, round 2 (the evening orders): the now total fell by another $148, from $34,361.**
  - **Cheaper:** Xometry's five pieces (MK-02a, MK-02b, MK-03, MK-04 and ten MK-05 discs) were about $820 paid, against
    $1,131 planned ($311 less, after a holiday discount of about $400).
  - **Dearer:** the HRP-600-24 ($47 more, from Mouser with shipping and tax), the T3 block MK-24-S ($33 more: re-priced
    at $271, plus tax), the CN708 with its M8 plug ($26 more) and Zaber's 48 V supply ($8 more).
  - **New line:** the Zaber X-USBDC (A70, $46 plus tax; A42-A66 are taken by lines on open PRs 562 and 506). `parts.csv` listed it under M1e, but the order rows had no
    line for it.
  - **MK-07 was not bought, and that changes nothing here:** its $203.46 row stays in the plan until PR 562's port
    plate S replaces it.
  - Each of these buys is checked in [`../shop/rubber-duck-dec18.md`](../shop/rubber-duck-dec18.md).
- **Dec 19, Sterling's first follow-up: the now total fell by $590, from $34,951.**
  - **Cheaper:**
    - The laser was about $2,190 paid, against $2,880 planned with freight and tax ($689 less). It's $2,099.99 now,
      not $2,399.99, and came by UPS, not LTL freight.
    - The RTC4 card (L5b) wasn't bought, which takes $439 off now. It waits with C1's PC as the fallback, used only if
      the scan controller board misses its Jan 12 bench gate.
  - **Dearer:**
    - The chiller with its booster costs $532 more than the CW-6000DN ([`../cooling/series.md`](../cooling/series.md)).
    - The Kentek dump with its diverging lens costs $93 more than the EKSMA with its banjos.
    - The other five buys came to $87 less, net, than planned.
- **Beam dump (L9): Kentek's TRAP-IT ABD-2CNP**, bought Dec 18 in place of EKSMA's 990-0820 (out of stock).
  - The Kentek takes under 150 W/cm², so at 400 W the beam must be at least about 19 mm across on its target (26 mm
    at 1/e²).
  - Inside the box the f-theta's beam is never wider than about 2.8 mm. So the power check puts a −12 mm V-coated
    lens (A35, $145) on the dump's stand, spreading the beam to 24-32 mm
    ([`../README.md`](../README.md) §3.2, item 4).
  - EKSMA's banjos, bolts, washers, spacers, 1/4 in. hose and reducer drop out. AutomationDirect's 10 mm push-to-connect
    fittings (A33) and Parker barbs (A34) take the Kentek's 10 mm tubes into the 3/8 in. lines.
  - The copper cone dump stays a recorded fallback only.
- **Chiller (L10): a CW-5300DH with a Procon booster, about $2,000 ($1,731),** through ME Orders on Mon Jan 4.
  - **Changed by the Dec 19 rubber-duck ([`rubber-duck-dec18.md`](../shop/rubber-duck-dec18.md) §5).** Boss Laser's
    shop lists no CW-5300: its $747 item is the CW-5200 110 V (SKU 400018), rated 1.43 kW (vendor, read Dec 19). The
    pick is Boss's CW-6000 ($1,395) if Boss confirms a 110 V DH or DI and Sterling accepts about $400 over the cap,
    else the CW-5200. Either way the booster stays, with its relief at 35 psi (2.4 bar), on loop R: the laser alone on
    the chiller line, the head on a needle-valved branch and the dump on tap water
    ([`layouts.py`](../cooling/layouts.py)).
  - Every 120 V chiller in US stock had either too weak a pump or too high a current. The CW-6000DN draws up to
    16.3 A, over the 16 A a 20 A circuit carries, and isn't in stock. The CW-5200s and CW-5300DHs make only 1.0-1.6
    bar.
  - So a stainless rotary-vane booster behind a 3.1 bar relief does the work. The laser, the head and the dump run in
    series at about 4.2 L/min, with 3.0 bar at the laser's inlet.
  - Two more parts come with it: a needle valve across the scan head, whose Ø6 mm push-ins are the line's
    bottleneck, and a 0.5 gpm flow switch in the laser's interlock.
  - [Cooling](#cooling-a-chiller-now-the-loop-later-and-not-once-through) and
    [`../cooling/series.md`](../cooling/series.md) have the search, the pump curves and the 208 V answer.
- **Scan path without Windows (issue 551, [`../control/scan-controller/`](../control/scan-controller/README.md)):**
  - **Board (A30):** 5 boards assembled by JLCPCB, bought Dec 18 for about $580: about $390 for the boards, the parts
    and the assembly, and about $190 of UPS DDP shipping, duties and fees. Due about Jan 4-7, ahead of the Jan 12
    bench gate. The board is the PCB form of issue 549's Pico 2 XY2-100 controller.
  - **Enclosure (A31):** a Hammond 1590D die-cast aluminum box with a hood, EMC glands and a ground stud: $97.93
    ($77.44 quoted, $20.49 estimated). BYU cuts its openings and bends the hood (labor).
  - **Windows PC (C1) and RTC4 card (L5b):** both later, bought only if the board misses its Jan 12 bench gate: the
    refurbished OptiPlex ($415) or CAEDM's PC ($0), and a used RTC4 found then (Dec 11's listing was $400 + $8.80).
- **Two corrections to PR 547's plan** ([`t3.md`](t3.md#the-answer)):
  - FT-1's gas line was missing from `now`. G3b's argon main valve, bulkheads, tee and check valve serve either bed:
    about $1,000 ($1,130).
  - An outside shop's wire EDM is a purchase, not shop time ($800). Xometry's T3 block, bore included ($257),
    replaces it.

  [`t3.md`](t3.md)'s totals were computed on Dec 17, before the scan controller board and the Dec 18 buys.
- **Later: about $25,500 more** ($25,346), for about $59,500 ($59,669) of hardware in the eventual machine. That's:
  - the monitoring and the chilled-water loop;
  - the two new Zaber stages and a glovebox;
  - the RTC4 card and a PC, if the board misses its gate;
  - the safety items EHS hasn't asked for yet.

  About $5,000 more is needed only if an owned item fails its check (the vacuum above all).
  - **That one breaks the cap:** if the Nilfisk fails, buying the vacuum ($3,190) puts the now total about $2,500
    over ($2,551). Moving the T3 bed's lines back to `later` saves about $1,500, which still leaves about $1,000 over
    ($1,096).
    [`t3.md`](t3.md#the-nilfisk-check-decides-more-than-the-t3-bed)'s offsets would have to cover the rest:
    - an existing bench ($769);
    - a BYU-built cabinet enclosure ($172-292);
    - buying on ME Orders rather than the card (only about $39 of tax is left to save).

    Two of the Dec 17 offsets are gone: the scan controller boards are bought, and so is the dump. **So read the
    Nilfisk's nameplate before ordering.**
- **Before: about $62,000** of hardware in the order rows ($61,754, with the laser at $2,099.99), or about $59,500 in
  `bom-full`'s shop route. **BYU's own shop time, about $9,500, is labor and sits outside the cap** in every figure
  here.
- **The second cylinder needs EHS:** the T3 bed's two-cylinder header (G2b) and second cylinder wait in the now
  budget until the College industrial hygienist clears a second cylinder on a manifold
  ([below](#kept-what-a-safety-review-requires)). If the answer is no, the T3 bed goes back to `later`.
- **BYU-built** (Sterling's follow-up of 06:35 UTC, [below](#byu-built-options)): nothing on the now list changes.
  Building the glovebox, the cylinder stand and the lights later takes about $3,500-4,000 off the later list, for
  17-34 hours of BYU labor. The bench, the beam dump (now Kentek's) and the machine's sealed box stay bought. The
  control cabinet's enclosure (about $200) and an existing bench ($769) are now-list options if headroom is needed.
- **Nothing a safety review requires is cut** ([below](#kept-what-a-safety-review-requires)). The Class D stays: it's
  the room's own Amerex B570.
- **What gets it there,** in dollars (ranked by dollars per unit of risk [below](#the-cut-plan-ranked-by-dollars-saved-per-unit-of-risk)):
  - in-situ monitoring waits for after first coupons: about $9,000 (the PicoScope alone is $3,000), and the trace
    analyzer's sample pump and the exhaust O₂ transmitter another $1,500;
  - the lab already has the NFPA 484 vacuum, the Class D extinguisher and the respirators: about $4,000;
  - the two Zaber stages become a used Zaber recoater and a BYU-built screw piston: about $4,500;
  - a glove bag in place of the glovebox: about $2,500;
  - a chiller in place of the chilled-water loop: about $1,500 ($1,741);
  - Xometry's T3 block with the bore in its price, in place of an outside shop's wire EDM: $595;
  - the rest (PSC's wire, the RTC4 card and its PC, the cylinder stand, the bump-test kit, eyewash and first aid, and
    the atomizer's powder storage in place of a new cabinet): about $4,000.

<!-- BEGIN summary -->
| | hardware | shop time and services (labor, outside the cap) |
|---|---:|---:|
| **Before:** the order rows as they stood (`bom-full/order-rows.csv`, PR 466's mix) | $61,754 | $9,461 |
| Before, with the Dec 17 reads (McMaster, Digi-Key, in-stock distributors) | $61,827 | |
| **Now:** the first working FT-1 (the Ø40 and T3 beds), with the Dec 18 buys at what was paid | **$34,268** | |
| + shipping known but not in the prices (rows still to buy) | $0 | |
| + Utah sales tax, 7.45 %, on the card and eBay buys still to make ($518; ME Orders and POs are exempt) | $39 | |
| **Now, total against the $35,000 cap** | **$34,306** | |
| Headroom under the cap | $694 | |
| of which bought on Dec 18 ([`bought.csv`](bought.csv); paid, shipping and tax included) | $8,378 | |
| of which due on delivery (the used Zaber's import fee, estimate) | $120 | |
| **of which left to buy now**, with its tax and known shipping | **$25,808** | |
| Now, if tax were charged on everything still to buy | $36,187 | |
| **Later:** deferred and upgrade rows (with when each is bought, [below](#later-what-waits-and-when)) | **$25,432** | |
| Later, only if an owned item fails its check (the Nilfisk vacuum, the Class D, the respirators, the powder cabinet) | $4,906 | |
| Later, if the glovebox, the cylinder stand and the lights are BYU-built ([below](#byu-built-options); estimates) | $21,341-21,831 | |
| **Full machine, now + later** | **$59,699** | |
<!-- END summary -->

The order list has its own re-mark in [`../shop/order-now.md`](../shop/order-now.md#under-the-35000-cap-issue-544):
**order now about $15,500 (the Dec 18 buys among them), order soon about $14,500, wait about $1,500** (each row's
status there). On top of that come about $3,500 of made pieces bought outside and build consumables, which sit in its
sections 5 and 5b. Two moves since Dec 17:
- the chiller and its booster moved from "wait" to "soon", since they go through ME Orders on Jan 4;
- the RTC4 card left "now".

With the T3 bed in the now build, order now went up from about $13,500: G1b and all of G3b
([`t3.md`](t3.md#order-now-changes)).

## Bought on Dec 18

Sterling placed twelve orders on Fri Dec 18, in two rounds, all on the card. Four more from that evening are
pending (the second table). The prices are rounded and include shipping and sales
tax: Sterling's figures, from [`bought.csv`](bought.csv). `budget.py` lays each over the plan rows it covers and adds
no more shipping or tax to them. Order numbers and card details stay out of the repo.

<!-- BEGIN bought -->
| row | bought | item | vendor | paid, shipping and tax included | arrives | needed by |
|---|---|---|---|---:|---|---|
| L1 | Dec 18 | IPG YLR-400-SM-EOS (M6860), 400 W single-mode fiber laser, used | OCO Industrial (El Paso) | about $2,190 | shipped Dec 21 by UPS (vendor); no date in the email | Dec 28: S1 (laser on the bench Jan 8; full power at S2 about Jan 13) |
| L3 | Dec 18 | SCANLAB hurrySCAN 25 scan head, used | eBay (CDN Systems) | about $1,435 | shipped Dec 21 by UPS; eBay estimate Dec 24 | Dec 28: S1 |
| M1d | Dec 18 | Zaber X-LSM150A recoater stage, 152.4 mm, used (eBay 257294464067) | eBay (business seller in Israel) | about $1,270 + about $120 due on delivery | shipped Dec 20 by DHL Express, signature required; import fee due on delivery; eBay moved it up from Dec 29-30 | Jan 11: FT-1 |
| G5 | Dec 18 | Alpha Omega Series 3000 trace O2 analyzer, used | eBay (Surplus Asset Holdings) | about $660 | shipped Dec 21 by FedEx; eBay estimate Dec 23 | Jan 7: FT-0 (the purge on Jan 12-13) |
| L4 | Dec 18 | LINOS F-Theta-Ronar 4401-288-000-20 f-theta lens, f = 254 mm, used | eBay (Maverick Industrial Sales) | about $555 | shipped Dec 21 by UPS; eBay estimate Dec 23 | Dec 28: S1 |
| L9 | Dec 18 | Kentek TRAP-IT ABD-2CNP water-cooled beam dump, 2 in. target, 1 kW, 10 mm OD water tube | Kentek | about $420 | shipped Dec 22 by UPS Ground from New Hampshire; about Dec 28-31 (estimate) | Jan 4: S2 (full power into the dump about Jan 13) |
| C5 | Dec 18 | Zaber PS14S-48V37 power supply, 48 V 3.75 A (for the used X-LSM150A) | Zaber | about $120 | ships Dec 22 by FedEx International Economy from Vancouver (vendor, Dec 21); estimate | Dec 30: the used X-LSM150A's bench test, inside its return window (FT-1 itself needs it Jan 11) |
| H2b + M1e | Dec 18 | Omega CN708 temperature limit controller (H2b) and Murrelektronik 7000-08611-0000000 field-wireable M8 male plug (M1e) | Digi-Key | about $280 | shipped Dec 18 by FedEx Ground | Jan 11: FT-1's bed heat (the CN708 is K2's limit); the plug ends the recoater's cordset |
| H2b | Dec 18 | Mean Well HRP-600-24 enclosed supply, 24 V 27 A (the bed heaters) | Mouser | about $200 | shipped Dec 21 by UPS Ground; about $41 tariff added at order | Jan 11: FT-1's bed heat |
| F1e | Dec 18 | MK-24-S, the T3 well block, 6061, bore 112.20 x 51.20 mm R5 and the overflow slot included | Xometry | about $290 | earliest ship Dec 29 (vendor, Dec 18) | Jan 11: FT-1 (the T3 bed) |
| L8 + bed | Dec 18 | MK-02a window ring, MK-02b window flange, MK-03 well block (40.000 H7 bore), MK-04 heater plate, MK-05 substrate discs x 10 | Xometry | about $820 | on hold since Dec 20 over a DFM question on MK-05 (countersinks in the drawing, plain holes in the STEP); earliest ship was Dec 30, now later | Jan 6: S2 (the window stack, Jan 6) and FT-0 (the bed, Jan 7) |
| M1e | Dec 18 | Zaber X-USBDC, M8 to USB-A adapter cable, 2 m (the PC to the used X-LSM150A) | Zaber | about $110 | ships Dec 22 by FedEx International Economy from Vancouver (vendor, Dec 21); estimate | Dec 30: the used X-LSM150A's bench test, inside its return window |
| C3 | Dec 18 | eletechsup 24DIA16 16-channel input board (RS485 Modbus RTU) and a USB to RS485 adapter | eletechsup (own web store, paid through PayPal) | about $28 | shipped Dec 18 by 4PX from China (vendor estimate Dec 29-Jan 6) | Jan 4: the cabinet wiring (Jan 5-7) and the interlock inputs |
| | | **all thirteen** | | **about $8,378** + about $120 due on delivery | | |

**Pending: one order placed on the evening of Dec 18 that was not confirmed when this was written.** Sterling: to confirm it, change its `status` in [`bought.csv`](bought.csv) from `pending` to `bought`, fill in `bought` (the date), correct `paid_usd` and the arrival columns, and run `python3 budget.py`. If it did not go through, delete its row: the plan already carries it at the plan price, and it joins the Jan 4 list.

| row | item | vendor | about, if it went through | plan price | needed by | confirmed? |
|---|---|---|---:|---:|---|---|
| L6 | 2 x Mean Well HDR-150-15 DIN-rail supply, 15 V 9.5 A (the scan head, +/-15 V) | Mouser | about $110 | $96.36 | Dec 28: S1 (the scan head's power) | not yet: no order email through Dec 22 |

**Placed but not paid: two orders.** Each stays in the plan at the plan's price until it is paid; then change its `status` in [`bought.csv`](bought.csv) to `bought` and fill in `paid_usd` and the arrival columns.

| row | ordered | status | item | vendor | plan price | where it stands | needed by |
|---|---|---|---|---|---:|---|---|
| A30 | Dec 18 | re-order pending | Scan controller board (issue 551), rev A, 5 assembled: Standard PCBA, top side, Confirm Parts Placement on | JLCPCB | $552.69 | cancelled and refunded Dec 21 for the PS1/PS2 fix (issue 551); parts held 168 h, to about Dec 28; about 7-10 working days after the new order | Jan 12: the board's bench gate; S1's scanner checks (Jan 11-12) |
| E1 | Dec 18 | backordered | Saginaw SCE-16EL1208SSLP stainless box, 16 x 12 x 8 in., NEMA 4X (the process box) | Solutions Direct | $694.24 | out of stock, about 3 weeks before it ships (vendor, Dec 22); vendor offers a Hammond EN4SD16128SS in 2-3 days; decision pending | Jan 4: the box's cutouts on the VF-4 from Wed Jan 6, then S2 |

The now total, $34,306 (headroom $694), carries the pending order and the two orders placed but not paid at the plan's prices. If the pending order went through as recorded, it is $34,320 (headroom $680).
<!-- END bought -->

**Against the schedule** ([`../shop/break-plan.md`](../shop/break-plan.md); the parts' need-by dates are
[`../shop/order_list.py`](../shop/order_list.py)'s):
- **S1** (parts by Mon Dec 28; the laser, head and optics go on the bench Fri Jan 8; guide-laser and scanner checks Jan
  11-12):
  - The head (Dec 22-26) and the lens (Dec 22-28) are on time, the lens just.
  - The laser's "late Dec" can miss Dec 28 by a few days and still leave a week before the bench work on Jan 8.
  - The board's Jan 4-7 leaves 5-8 days before its Jan 12 bench gate.
  - If 350 EB takes in nothing over the break (the order list's bracketed case), whatever lands Dec 22-31 waits for Mon
    Jan 4, which is still ahead of Jan 8.
- **S2** (parts by Mon Jan 4; the box and interlocks Jan 11; full power into the dump about Wed Jan 13):
  - The Kentek ships about Dec 22 and lands about Dec 28-31.
  - Still to buy for it:
    - the lens (A35) and the 10 mm fittings (A33) through ME Orders, and the barbs (A34) on the card. They are order-now
      rows, so ME Orders' first day back, Jan 4, is the latest (in hand about Jan 6-8);
    - the chiller and its booster, through ME Orders on Jan 4, in hand about Jan 8-12. That leaves a day to build and
      leak-test the loop before Jan 13. On the card by Tue Dec 29 if it ships as freight
      ([`../cooling/series.md`](../cooling/series.md#when-its-needed-and-the-latest-order-date)).
- **FT-0** (parts by Thu Jan 7; the purge and heat Jan 12-13): the trace O₂ analyzer (Dec 23-30) is a week early.
- **FT-1** (parts by Mon Jan 11):
  - The used Zaber (Dec 29-30) is about 12 days early. It no longer waits on a Zaber requisition, which had first
    coupons about Thu Feb 4 ([`../shop/break-plan.md`](../shop/break-plan.md)).
  - FT-1 now waits on the BYU-built piston (its screw kit lands about Jan 7) and on FT-0's first tracks (about Jan
    14-15).
  - **The recoater is a hedge:** PR 484's custom recoater decides by about Jan 20 whether the Zaber goes back, and the
    30-day return window closes about Jan 29.


## The cut plan, ranked by dollars saved per unit of risk

Risk is scored 1 to 5:

- **1:** nothing first coupons need, and easy to add later;
- **2:** needs a check, a workaround or a decision someone else makes (EHS, Facilities);
- **3:** used or new-built hardware that can cost commissioning time;
- **4-5:** not used. Anything a safety review requires is kept, whatever it costs.

Categories, as the issue asked: **defer** (buy after first coupons, from a later budget), **substitute** (cheaper, used
or BYU-built), **already in the lab**, **from PSC stock**, **drop**. Nothing is dropped outright: every cut row stays
in the BOM, marked with its phase.

<!-- BEGIN cuts -->
| rank | cut | category | saved now | risk (1-5) | saved per unit of risk | bought later, if at all |
|---:|---|---|---:|---:|---:|---|
| 1 | PicoScope 4824A digitizer (MON8, MON8b) | defer | $3,057 | 1 | $3,057 | after first coupons |
| 2 | Coaxial photodiode branch (MON4, MK-22) | defer | $1,916 | 1 | $1,916 | after first coupons |
| 3 | NFPA 484 vacuum (S20): the lab's Nilfisk CFM 118EXP | already in the lab | $3,190 | 2 | $1,595 | if the lab's Nilfisk fails either check, buy S20 (McMaster 5572N116, $3,189.78 read Dec 17) |
| 4 | Raking lights (MON2, MK-21) | defer | $1,440 | 1 | $1,440 | after first coupons |
| 5 | Glovebox (P1): a glove bag | substitute | $2,600 | 2 | $1,300 | next budget (if EHS or the first loads call for a glovebox) |
| 6 | Acoustic emission (MON5) | defer | $1,015 | 1 | $1,015 | after first coupons |
| 7 | Class D extinguisher (S3): the room's Amerex B570 | already in the lab | $920 | 1 | $920 | never (unless EHS wants a second unit at the bench) |
| 8 | Zaber X-VSR20A piston (M2): the BYU-built screw piston | substitute | $2,681 | 3 | $894 | upgrade only: the screw piston carries both beds (about 294 N usable against the T3 bed's 61.8 N with two O-rings) |
| 9 | Bulk hookup wire (C6, H2b): PSC stock | from PSC stock | $893 | 1 | $893 |  |
| 10 | Chilled-water loop (L10w): a CW-5300DH chiller with a Procon booster | substitute | $1,741 | 2 | $871 | if Facilities approves the tie-in and a later budget pays for it |
| 11 | Layer camera and its port windows (MON1, MK-19, MK-20) | defer | $1,570 | 2 | $785 | after first coupons |
| 12 | Zaber X-LSM150B recoater (M1d): the used X-LSM150A on eBay | substitute | $1,504 | 3 | $501 | upgrade (encoder, 104 mm/s) |
| 13 | Eyewash and first-aid kits (S28, S27) | defer | $461 | 1 | $461 | if EHS asks |
| 14 | Trace analyzer sample pump (G8) | defer | $791 | 2 | $396 | at commissioning, only if the box can't push the trace analyzer's sample |
| 15 | RTC4 card and its Windows PC (L5b, C1): none now; the scan controller board (issues 549, 551) drives the head from the Pi | defer | $759 | 2 | $380 | only if the scan controller board (A30) misses its Jan 12 bench gate: a used RTC4 card then (Dec 11's eBay listing was $400 + $8.80 shipping), with C1's PC; with the RTC4 card, only if the scan controller board (A30) misses its Jan 12 bench gate: the refurbished OptiPlex 7060 (Reebelo, $414.99, read Dec 17 06:14 UTC) or CAEDM's PC at $0 with local admin and paused updates |
| 16 | O2 monitor bump-test kit (S23) | defer | $670 | 2 | $335 | before the room O2 monitor's first scheduled bump test (within the first month) |
| 17 | Powder cabinet (S21): the atomizer's storage | already in the lab | $665 | 2 | $332 | if EHS asks for a cabinet of the machine's own |
| 18 | Extra thermocouples (MON6, C7) | defer | $289 | 1 | $289 | after first coupons |
| 19 | Exhaust percent-O2 transmitter (G6) | defer | $569 | 2 | $285 | after first coupons |
| 20 | Outside wire EDM of the T3 bore (F1e): Xometry's block, bore included | substitute | $562 | 2 | $281 | never, if Xometry's re-quote holds with the bore; otherwise BYU's own wire EDM (PF Manufacturing Shop, CTB 108, or the MFGEN lab, CTB 101), then an outside shop's quote |
| 21 | Cabinet rails, end brackets, jumpers and tags (C6; issue 488) | cheaper source, defer, trim | $257 | 1 | $257 | never: 10 CLIPFIX 35; if printed labels won't do (DN-LA100 is backordered anyway); never: one 2 m Phoenix NS 35/15 rail; never: one pack; never: one 2 m Phoenix rail |
| 22 | Cylinder stand (G10b): S22's wall bracket and two wall rails | substitute | $440 | 2 | $220 | if EHS wants the two cylinders on a stand rather than in S22's wall brackets |
| 23 | Respirators and P100 filters (S13, S14): the lab's | already in the lab | $131 | 1 | $131 | if an LPBF operator isn't one of the two fit-tested on the lab's masks; with S13 |
| 24 | PC link and the second plug lockout (C2, S26; issue 488) | trim, defer | $40 | 1 | $40 | with the PC (C1), if the XY2-100 controller's fallback is used |
| 25 | Box relief (E6; issue 488): the BYU-built dead-weight pallet | substitute | $70 | 2 | $35 |  |
| 26 | Station and door switches (S1, S5; issue 488): in-stock parts, a 5-hole box for START, three D4NS | substitute | $48 | 2 | $24 |  |
| | **all cuts** | | **$28,278** | | | |
<!-- END cuts -->

What each cut gives up:

<!-- BEGIN gives-up -->
1. **PicoScope 4824A digitizer (MON8, MON8b)** ($3,057, risk 1): No 8-channel digitizer for the photodiode, AE and thermocouple traces; the interlock drop-timing fallback borrows a department scope. The PicoScope's USB cable.
2. **Coaxial photodiode branch (MON4, MK-22)** ($1,916, risk 1): No coaxial melt-pool photodiode; leave room behind the scan head's input mirror. The coaxial branch plate and its standoffs.
3. **NFPA 484 vacuum (S20): the lab's Nilfisk CFM 118EXP** ($3,190, risk 2): Nothing if the Nilfisk passes: its nameplate must show Class II Div 1 Group E and Nilfisk must accept AlSi10Mg in writing.
4. **Raking lights (MON2, MK-21)** ($1,440, risk 1): No raking lights for layer images. The light port block's hardware.
5. **Glovebox (P1): a glove bag** ($2,600, risk 2): Powder is loaded in an argon-flushed two-hand glove bag, not a rigid glovebox; slower, single use.
6. **Acoustic emission (MON5)** ($1,015, risk 1): No acoustic emission; MK-15c keeps its AE face.
7. **Class D extinguisher (S3): the room's Amerex B570** ($920, risk 1): Nothing: the room's Amerex B570 Class D covers the bench if it is wall-mounted within 75 ft of travel (NFPA 10).
8. **Zaber X-VSR20A piston (M2): the BYU-built screw piston** ($2,681, risk 3): A BYU-built SFU1204 ball-screw piston with a closed-loop NEMA 17 (issue 435) in place of the Zaber X-VSR20A: new build, new ftctl backend, commissioning time.
9. **Bulk hookup wire (C6, H2b): PSC stock** ($893, risk 1): Nothing: 12 AWG MTW black. Nothing: 12 AWG MTW red. Nothing: 14 AWG MTW green/yellow. Nothing: 14 AWG MTW black. Nothing: 14 AWG MTW white. Nothing: 16 AWG MTW black from the PSC's spools. Nothing: 16 AWG MTW red. Nothing: 18 AWG MTW white/blue. Nothing: 18 AWG MTW blue. Nothing: 22 AWG hook-up wire in several colors.
10. **Chilled-water loop (L10w): a CW-5300DH chiller with a Procon booster** ($1,741, risk 2): A CW-5300DH chiller with a stainless Procon booster behind a 3.1 bar relief, on the 120 V / 20 A circuit C (Facilities' work, kept apart), puts about 2-2.5 kW into the room, where the loop puts 0.3 kW; the laser, the head and the dump run in series at about 4.2 L/min.
11. **Layer camera and its port windows (MON1, MK-19, MK-20)** ($1,570, risk 2): The camera and light port windows and seals (the port places stay clear). No layer camera: spreading is judged by eye through the door after each test layer, not logged. The T3 plate's 8 mm lens and its 30 mm post (MON1's 16 mm lens is the Ø40's).
12. **Zaber X-LSM150B recoater (M1d): the used X-LSM150A on eBay** ($1,504, risk 3): A used Zaber X-LSM150A from eBay (issue 483's option H): no encoder (re-home on its Hall sensor every few layers), 26 mm/s top speed against the 40 mm/s the powder studies spread at, last unit, 30-day returns.
13. **Eyewash and first-aid kits (S28, S27)** ($461, risk 1): No self-contained eyewash at the bench (AlSi10Mg isn't a corrosive; the building's plumbed eyewash applies). The building's first-aid kits serve the room.
14. **Trace analyzer sample pump (G8)** ($791, risk 2): If the box's 5-10 mbar can't push the sample, the analyzer reads late until the pump is bought (1-5 days).
15. **RTC4 card and its Windows PC (L5b, C1): none now; the scan controller board (issues 549, 551) drives the head from the Pi** ($759, risk 2): No RTC4 card on hand: if the board misses its bench gate, the head waits for a used card to be found and shipped (about a week). No Windows PC on hand: one is bought (or CAEDM's borrowed) only with an RTC4 card, if the scan controller board misses its Jan 12 bench gate.
16. **O2 monitor bump-test kit (S23)** ($670, risk 2): The OX-6 runs on its factory calibration until the first test; borrow EHS's test gas if it has one.
17. **Powder cabinet (S21): the atomizer's storage** ($665, risk 2): The 1 kg bottle stays sealed in the atomizer's powder storage in CB 154; the steel cans (B0500) are still bought for spent powder.
18. **Extra thermocouples (MON6, C7)** ($289, risk 1): No extra box-air and plate-surface thermocouples (C3 still reads the bed's own). Extension cable and sockets for MON6.
19. **Exhaust percent-O2 transmitter (G6)** ($569, risk 2): No percent-range O2 reading on the exhaust; the lid opens after a timed air purge, and the room O2 monitor (S4) still guards people.
20. **Outside wire EDM of the T3 bore (F1e): Xometry's block, bore included** ($562, risk 2): Xometry makes the whole T3 block (MK-24-S), bore and overflow slot included: BYU drills its four heater holes and the thermocouple hole (35 min) and doesn't mill it (7.3 h); the Dec 12 instant quote must hold when re-quoted with the bore's wire-EDM callouts. The 6 in. of 2 x 4 in. bar for MK-24, which Xometry machines from its own stock.
21. **Cabinet rails, end brackets, jumpers and tags (C6; issue 488)** ($257, risk 1): Nothing: 8 brackets are needed. Snap-in tags: terminal numbers are printed on B0386's labels or the lab's label printer. Nothing: rail A takes 480 mm of a 1.5 mm rail, as #408 asks. The two spare jumpers. Nothing: rails B, C, D take 1.171 m.
22. **Cylinder stand (G10b): S22's wall bracket and two wall rails** ($440, risk 2): The two cylinders stand in S22's two-cylinder wall brackets, and the gas panel plate and the Harris header's wall bracket go on two wall rails, not on Justrite's stand.
23. **Respirators and P100 filters (S13, S14): the lab's** ($131, risk 1): Nothing if the operators are fit-tested on the lab's full-face P3 respirators. Nothing: the spare P3 filter set.
24. **PC link and the second plug lockout (C2, S26; issue 488)** ($40, risk 1): The laser's plug cover: Facilities' lockable disconnect locks the laser out (walkthrough, Dec 17). Nothing now: the PC moved to later (issue 551).
25. **Box relief (E6; issue 488): the BYU-built dead-weight pallet** ($70, risk 2): A bought relief valve or bubbler: BYU makes the dead-weight pallet relief on the door's top (drawings/relief-*).
26. **Station and door switches (S1, S5; issue 488): in-stock parts, a 5-hole box for START, three D4NS** ($48, risk 2): IDEC's HW1K key switch (none in stock, 27 weeks): Schneider's XB5AG21 with two more ZBE101 blocks gives 3 NO in the same 22 mm hole; a fourth contact (the key-monitor input kept for the supervisor run) needs a second operator.
<!-- END gives-up -->

## Kept: what a safety review requires

- **What the laser safety officer asked for** (his email of Dec 16): an emission light, signage, and written alignment
  and maintenance procedures.
  - The emission light is S1's PATLITE LR4 stack light and its red EMISSION ON pilot light: kept.
  - The signage is S10's NOTICE sign, S25's Class 4 and "when open" labels and S11's holder for the procedures: kept.
  - The procedures are documents (issue 491), not hardware.
- **What the issue names:**
  - the interlocks: S1's safety relay, key switch, E-stop and RESET, S5's door switches and S6's thermostats, kept;
  - the Class 1 enclosure: the box (E1), its window stack (L8b), the door clamps (E6) and the beam tube, kept;
  - eyewear: S2's three pairs of OD 7+ glasses, kept;
  - the room O₂ monitor (S4), kept;
  - Class D: the room's Amerex B570 (issue 126, in CB 154 since February 2026) covers the bench if it hangs within 75 ft
    of travel (NFPA 10). S19's Met-L-X pail, non-sparking dustpan and pails are kept.
- **Also kept:** the beam dump (L9, now Kentek's TRAP-IT, bought Dec 18, with a diverging lens) for alignment and
  power checks, the FR lab coats (S15), grounding cables (S17),
  non-sparking scoop and spatula (S18), the cylinder wall bracket (S22), lockout/tagout (S26), gloves (S16, S24),
  the trace O₂ analyzer (G5) that tells the box is inert before the laser fires, and the sealed steel cans for spent
  powder (S21's cans).
- **The booth's cylinder rule** (the College of Engineering's industrial hygienist, Oct 8, issue 190): at most two argon
  or nitrogen cylinders in the inert-gas booth, not manifolded, and no dewar, or ask first. The Ø40 bed runs on one
  rented cylinder. The T3 bed needs a second on the two-cylinder header (G2b), a manifold, so both wait in the now
  budget until the industrial hygienist answers ([`t3.md`](t3.md#ehss-cylinder-rule)). If FT-1's cylinders stand in
  the booth, they count toward the atomizer's two.
- **Deferred safety items are ones nobody has required.** The bump-test kit (S23), eyewash (S28), first-aid kits (S27)
  and the powder cabinet (S21's cabinet) were asked about (parts.csv notes, R4939's record) with no requirement on
  record. Each comes back the day EHS asks.

## Motion: a used Zaber recoater and a BYU-built screw piston

Sterling's follow-up of Dec 17 (05:51 UTC) settled this: eBay is allowed, and the `now` plan builds the piston.

- **Recoater: the used Zaber X-LSM150A** on eBay ([257294464067](https://www.ebay.com/itm/257294464067)), issue
  483's option H, **bought Dec 18 for about $1,270** with shipping and tax, plus an import fee of about $120 due on
  delivery. It ships from Israel and arrives Dec 29-30 (the seller's estimate), against FT-1's Jan 11.
  - **It is a hedge.** PR 484's custom recoater decides by about Jan 20 whether it goes back. Returns close about Jan
    29 (30 days from delivery), and the buyer pays the return shipping.
  - The listing was $999 or best offer, with $199 of expedited shipping. The seller is a business with 4,098 feedback
    at 99.9 %.
  - PR 484 found its STEP envelope the same as the drawn X-LSM150B-E03, so the deck and brackets stand.
  - What it gives up: no encoder (ftctl re-homes it on its Hall sensor every few layers and after any fault), and
    26 mm/s at most against the 40 mm/s the powder studies spread at.
- **Piston: the BYU-built screw stage** from issue 435 ([`../../pareto/byu-built/checks.md`](../../pareto/byu-built/checks.md)):
  an SFU1204 C7 ball screw with BK10/BF10 supports, two MGN12H rails, a closed-loop NEMA 17 with a 1000-line encoder,
  inductive home and over-travel switches, and a magnetic linear scale (AS5311 on a 1 mm strip) for step-to-step
  checks. About $350 in parts. The Dec 17 re-read ([`reads-2026-12-17.csv`](reads-2026-12-17.csv)) found the motor
  kit, motor cable, switches, sensor cables and screw kit in stock at the Dec 14 prices (the screw kit arrives about
  Jan 7). Amazon refused the rails' re-read, so their $22.79 is Dec 14's; Sterling can confirm it at checkout.
  - Its closed-loop motor on the 4 mm lead gives about 294 N of usable thrust, 4.8 times the worst T3 load with two
    O-rings, so it also serves the T3 bed.
  - Its encoder reads 1 µm and alarms on a lost step; C7's lead error is 0.005 µm over a 30 µm layer.
  - The pieces (base plate, nut-to-platen carrier, motor bracket, rail base) are made at BYU in January, and ftctl
    needs a step/direction backend. Both are labor.
  - Flexures are out: they give a few mm of travel, against 20 mm for the Ø40 bed and about 85 mm for T3.
- **Later:** the new X-VSR20A-E01 piston ($3,025) and the X-LSM150B-E03 recoater ($3,004), as upgrades.

## Cooling: a chiller now, the loop later, and not once-through

- **Once-through is not recommended.** Running the building's chilled water straight through the laser would save
  about $3,500, but campus chilled water is 5.5-10 °C ([`../cooling/README.md`](../cooling/README.md)), and IPG wants
  21-25 °C at the inlet, "always above dew point". Water under the dew point condenses inside the laser, and this
  laser is used, with a 30-day guarantee. Raising the water's temperature takes a heat exchanger and a pump, which is
  the loop again.
- **The chiller: a CW-5300DH with a booster pump, about $2,000** ($1,731 in the plan, with fittings and freight), is
  the `now` choice, re-picked on Dec 19 ([`../cooling/series.md`](../cooling/series.md)).
  - **Changed by the Dec 19 rubber-duck** ([`../shop/rubber-duck-dec18.md`](../shop/rubber-duck-dec18.md) §5): the
    $747 item is the CW-5200, and the loop is R. See the chiller bullet near the top of this file.
  - **What it is:** Boss Laser's S&A (TEYU) CW-5300DH, 110 V 60 Hz, $747 in US stock, behind which sit:
    - a stainless Procon rotary-vane booster on a 1/4 hp motor;
    - a 45 psi (3.1 bar) relief valve back to the chiller;
    - a 0.5 gpm flow switch in the laser's interlock;
    - a needle valve across the scan head's 6 mm push-ins.
  - **What it gives:**
    - The laser, the head and the Kentek in series get about 4.2 L/min, with 3.0 bar at the laser's inlet, inside
      IPG's 3.5 L/min and 1.5-3.5 bar.
    - All wetted parts are stainless, carbon-graphite, nitrile, bronze or brass, with no aluminum.
    - It draws 15.2 A at most, under the 16 A continuous of a dedicated 120 V 20 A circuit. That circuit is
      Facilities' work and sits outside the cap.
    - The chiller puts about 2 kW into the room, where the loop puts 0.3 kW.
  - **Why the Dec 17 pick fell:** Cloudray's CW-6000DN draws up to 16.3 A and isn't in stock.
  - **What else failed on Dec 18-19:**
    - Cloudray's CW-5300 ships only by DHL from China.
    - The CW-5200s and CW-5300DH sold in the US pump only about 1.0-1.6 bar at no flow: hence the booster.
    - No single 120 V unit passed every test.
    - TEYU's CWFL-500DN draws up to 25.1 A and is quote-only.
    - A 220-240 V unit may not run on the laser's dedicated 208 V circuit.
  - **When to order:** it's needed for full power at S2 (about Jan 13). Order through ME Orders on Mon Jan 4 (in hand
    about Jan 8-12), or on the card by Tue Dec 29 if it has to ship as freight.
- **The chilled-water loop (L10w, about $3,500)** moves to the later list, for when Facilities approves the tie-in.

## BYU-built options

Sterling's follow-up (Dec 17, 06:35 UTC) asked for eight more items to be checked as BYU-built, like the screw piston:
the parts cost, the build hours (labor, kept out of the cap), the risk, and whether a safety review needs the bought
version. Bought prices are the BOM's. BYU-built parts were read live where a page allowed it (Waveshare, LEDSupply,
Thorlabs and Cleatech, Dec 17) and are estimated elsewhere; [`byu-built.csv`](byu-built.csv) says which. Kept
bought, by Sterling's rule: the safety relay, the interlock switches and anything certified; the laser, scan head,
lens and window; the O₂ monitors.

<!-- BEGIN byu -->
| option | BOM rows | bought | BYU-built | parts | build hours (labor, outside the cap) | risk (1-5) | does a safety review need the bought one? | verdict |
|---|---|---:|---|---:|---:|---:|---|---|
| Glovebox for powder loading | B0508 (P1) | $2,730 | static-dissipative acrylic or polycarbonate box, two 8 in. glove ports, butyl gloves, argon in and out through a check valve; O2 read by moving the trace analyzer's (G5) sample line to it | $700-1,100 | 12-24 | 2 | No. EHS hasn't asked for a glovebox. Fine aluminum powder and static don't mix (NFPA 484): use static-dissipative sheet, ground the box, and show EHS the design | **later: build it in place of the Cleatech** |
| Gas-cylinder stand | B0246 (G10b) | $522 | Unistrut frame anchored to the floor and the wall, two chain restraints a cylinder | $250-300 | 3-6 | 2 | Only if EHS accepts a shop-built restraint (BYU's cylinder rules: each cylinder chained to a rigid support). Fixturing's anchor check, which needs the 3-1/4 in. embedment, applies to it too | **later: build it if EHS accepts it** |
| Workbench: an existing lab bench | B0004 (B1) | $769 | a free bench at least 72 x 36 in. with a flat, level top, moved to the machine's place and anchored | $0 | 2-4 | 3 | Redo two checks done on the bought bench: the tilt, push and seismic anchoring (IEC 61010-1, ASCE 7; fixturing §1), and a tap test before the frame goes on | **option: only if such a bench is free; saves $769 now** |
| Workbench: a BYU frame under a bought maple top | B0004 (B1) | $769 | 80/20 or welded steel-tube frame under the same 72 x 36 x 1-3/4 in. maple top | $470-700 | 8-24 | 2 | Same as above: the anchoring checks move to the new frame | **no: saves at most $300 for 8-24 h** |
| Beam dump for the calorimetric power check | B0318 (L9), A32 | $420 | copper cone dump, blackened (cupric oxide), with a water jacket on the chiller's dump branch, using L9's flowmeter and thermocouple tees | $140-230 | 8-14 | 3 | In effect yes. The LSO asked for written alignment and maintenance procedures, and the power check names the dump: a rated one comes with a data sheet, and a shop-built one needs his OK and a low-power test before 400 W | **the Kentek is bought; the cone stays a recorded fallback only** |
| Illumination: LED, driver and filter | B0470 B0446 (MON2); B0469 (MON1) | $1,942 | two white power LEDs on stars, two LEDSupply BuckPuck 3021 constant-current drivers on the cabinet's 24 V, and a Thorlabs FGS900-A KG3 filter in front of the HQ camera, which keeps its own IR-cut filter | $153-193 | 2-4 | 1 | No | **later, with the layer camera: in place of the Thorlabs LED, driver and filter** |
| PicoScope and acoustic emission | B0451 (MON8); B0495 (MON5) | $3,808 | Waveshare ADS1256 AD/DA board on the Pi (24-bit, 30 kSPS): thermocouples, the O2 4-20 mA signals and the interlock drop timing | $35-60 | 4-8 | 1 | No. The interlock drop-timing check (tens of ms) runs fine at 30 kSPS | **optional now at about $35; the PicoScope stays on the later list for the fast signals** |
| Wall-mount box: the machine's sealed box (Class 1 enclosure and argon box) | B0093 (E1) | $694 | laser-cut and bent 304 sheet (SendCutSend), TIG-welded seams, gasketed door with hinges and quarter-turn latches | $250-400 | 10-20 | 4 | Yes, in practice. It is the Class 1 enclosure the issue keeps, and the LSO would review a shop-built one | **keep bought** |
| Wall-mount box: the control cabinet's enclosure | B0374 (C6) | $472 | 16 ga steel from SendCutSend, two bent halves riveted, a door on a piano hinge with a latch and gasket, bonded to ground | $180-300 | 6-10 | 2 | Not strictly. NFPA 79 asks for a closed, grounded enclosure, not a listed one, but a listed box answers the inspector's first question | **option: saves about $170-290 now for 6-10 h** |
| Rated safety items: flammables cabinet, Class D, NFPA 484 vacuum | B0501 (S21); B0518 (S3); B0519 (S19); B0526 (S20) | $5,259 | not BYU-built (Sterling's rule): shared where CB 154 has them | n/a | n/a | n/a | Yes: rated items are bought or shared | **already shared, except the Met-L-X pail** |

Building the glovebox, the cylinder stand and the lights later takes **$3,601-4,091 off the later list** for 17-34 hours of BYU labor, which doesn't count against the cap. Nothing on the now list changes. If the now list needs headroom (the vacuum check, say), the options are an existing bench ($769); the control cabinet's enclosure ($172-292).
<!-- END byu -->

## Later: what waits and when

<!-- BEGIN later -->
| decision | rows | cost later | when |
|---|---:|---:|---|
| L10w | 33 | $3,472 | if Facilities approves the tie-in and a later budget pays for it |
| B0176 | 1 | $3,025 | upgrade only: the screw piston carries both beds (about 294 N usable against the T3 bed's 61.8 N with two O-rings) |
| B0227 | 1 | $3,004 | upgrade (encoder, 104 mm/s) |
| MON8 | 1 | $2,999 | after first coupons |
| P1 | 1 | $2,730 | next budget (if EHS or the first loads call for a glovebox) |
| MON4 | 10 | $1,872 | after first coupons |
| MON2 | 4 | $1,428 | after first coupons |
| MON5 | 5 | $1,015 | after first coupons |
| C1 | 1 | $1,010 | with the RTC4 card, only if the scan controller board (A30) misses its Jan 12 bench gate: the refurbished OptiPlex 7060 (Reebelo, $414.99, read Dec 17 06:14 UTC) or CAEDM's PC at $0 with local admin and paused updates |
| MON1 | 7 | $819 | after first coupons |
| G8 | 1 | $791 | at commissioning, only if the box can't push the trace analyzer's sample |
| S23 | 1 | $670 | before the room O2 monitor's first scheduled bump test (within the first month) |
| MK-19 | 3 | $575 | after first coupons |
| G6 | 3 | $569 | after first coupons |
| G10b | 1 | $522 | if EHS wants the two cylinders on a stand rather than in S22's wall brackets |
| L5b | 1 | $400 | only if the scan controller board (A30) misses its Jan 12 bench gate: a used RTC4 card then (Dec 11's eBay listing was $400 + $8.80 shipping), with C1's PC |
| S28 | 1 | $250 | if EHS asks |
| MON6 | 4 | $236 | after first coupons |
| S27 | 2 | $211 | if EHS asks |
| MON1b | 2 | $176 | after first coupons |
| B0385 | 1 | $66 | if printed labels won't do (DN-LA100 is backordered anyway) |
| MON8b | 1 | $58 | after first coupons |
| C7 | 2 | $53 | after first coupons |
| MK-22 | 3 | $44 | after first coupons |
| B0356 | 1 | $20 | with the PC (C1), if the XY2-100 controller's fallback is used |
| MK-21 | 3 | $13 | after first coupons |
| MK-20 | 1 | $0 | after first coupons |
<!-- END later -->

Owned items with a check (bought only if the check fails): the Nilfisk vacuum ($3,190 if not), the Class D ($920),
the respirators and filters ($131) and the powder cabinet ($665).

## By sub-assembly

<!-- BEGIN areas -->
| sub-assembly | before | now | later |
|---|---:|---:|---:|
| Lab safety equipment | $12,386 | $3,599 | $3,861 |
| Monitoring | $11,312 | $676 | $10,647 |
| Control cabinet and wiring | $6,076 | $4,060 | $500 |
| Bed and piston drive | $5,563 | $1,663 | $3,025 |
| Laser and beam path | $5,415 | $5,698 | $400 |
| Beam dump and cooling water | $4,355 | $416 | $3,472 |
| Recoater | $3,343 | $298 | $3,004 |
| Gas panel and argon supply | $2,971 | $2,448 | $522 |
| Box enclosure | $2,382 | $2,282 | $0 |
| Bench and base frame | $1,711 | $1,711 | $0 |
| Gas nozzle and exhaust | $1,661 | $1,661 | $0 |
| Scan-head frame | $1,454 | $1,454 | $0 |
| Safety chain | $1,135 | $580 | $0 |
| Raw stock for made parts | $865 | $812 | $0 |
| Services | $800 | $0 | $0 |
| Build consumables | $398 | $398 | $0 |
| Added lines (substitutes) | $0 | $6,510 | $0 |
| **total** | **$61,827** | **$34,268** | **$25,432** |
<!-- END areas -->

## From PSC stock: the wire to pull

Sterling's follow-up (Dec 17, 05:48 UTC): the Project Support Center has spools. These rows stay in the BOM, marked
"from PSC stock", at $0:

<!-- BEGIN psc -->
| row | wire | length in the BOM | pull from PSC (with 20 % extra) |
|---|---|---:|---:|
| B0207 | Hook-up wire 16 AWG (1.3 mm2), stranded, 600 V, 105 C (UL 1015 / MTW), black (he | 10.3 m | 12.4 m |
| B0208 | Hook-up wire 16 AWG (1.3 mm2), stranded, 600 V, 105 C (UL 1015 / MTW), red (heat | 10.3 m | 12.4 m |
| B0415 | Hook-up wire 22 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), multicolor kit (cab | 10 m | 12.0 m |
| B0416 | Hook-up wire 12 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), black (cabinet wiri | 3 m | 3.6 m |
| B0417 | Hook-up wire 12 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), red (cabinet wiring | 3 m | 3.6 m |
| B0418 | Hook-up wire 14 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), black (cabinet wiri | 6 m | 7.2 m |
| B0419 | Hook-up wire 14 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), green/yellow (cabin | 4 m | 4.8 m |
| B0420 | Hook-up wire 14 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), white (cabinet wiri | 5 m | 6.0 m |
| B0421 | Hook-up wire 18 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), blue (cabinet wirin | 30 m | 36.0 m |
| B0422 | Hook-up wire 18 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), white/blue (cabinet | 20 m | 24.0 m |
<!-- END psc -->

## Prices read on Dec 17

- **McMaster**, read live on Sterling's machine (05:46-05:48 UTC, BYU network): 21 rows in
  [`mcmaster-2026-12-17.csv`](mcmaster-2026-12-17.csv). Two changed: the brass bushing B0241 ($9.00 estimated, $2.97
  read) and the CGA 022 adapter B0243 ($9.00, $7.94). The three sold by length keep their per-foot prices.
- **Digi-Key**, read live on Sterling's machine (05:55-06:00 UTC): 9 rows in
  [`digikey-2026-12-17.csv`](digikey-2026-12-17.csv). The Weidmüller SSR (B0398) is $35.79 at quantity 1, against
  $15.84 in the BOM, so eight of them cost $160 more. Two interlock parts show long leads at Digi-Key with no stock
  figure: the Omron G9SE-201 safety relay (17 weeks) and the IDEC FB3W-413Z control box (27 weeks).
- **Digi-Key's API** (Sterling's follow-up, about 06:30 UTC; Digi-Key is the data source): 11 rows, now also in
  `digikey-2026-12-17.csv`. Every price matches the BOM's.
  - **The G9SE-201 has 215 in stock.** The 17 weeks is the maker's lead, so the relay stays on the Digi-Key order at
    $275.29.
  - **The FB3W-413Z has none** (27 weeks), so it comes from RS (below) or another in-stock 4-hole 22 mm box.
  - **The Omega CN708 limit controller has only 6** (12 weeks after that): order it in the first Digi-Key batch.
  - **The Raspberry Pi HQ camera has none** (26 weeks). It's in the deferred layer-camera set, so it doesn't hold up
    FT-1; find stock or a substitute when that set is bought.
- **Second pass, through the lab Pi rig** (06:08-06:14 UTC, [`reads-2026-12-17.csv`](reads-2026-12-17.csv)):
  - **Both interlock parts are in stock away from Digi-Key** (Findchips, which lists authorized distributors' stock).
    The G9SE-201: 30 at Onlinecomponents.com / Master Electronics ($217.00), 924 at Newark ($300.36), 12 at Heilind
    ($252.00) and 17 at RS ($280.80); since Digi-Key has 215, the plan keeps it there. The FB3W-413Z: 17 at RS,
    formerly Allied ($54.61), and none at Newark, Mouser, Sager or Master; the plan buys it from RS at $54.61. The
    distributors' own pages refused the rig, so confirm the count at checkout. Every listing calls the FB3W-413Z a 4-hole box, which fits the station's four
    operators (E-stop, key switch, RESET, EMISSION lamp). `bom-full` row B0426 said 3 holes; its text now says 4.
  - **The chiller:** the CW-6000DN at $999 at Cloudray, against the $2,000 estimate. It was ruled out on Dec 18
    (Cooling, above).
  - **The piston and the PC:** StepperOnline, AutomationDirect and Reebelo confirmed their prices and stock.
  - **Blocked, not retried:** eBay answered with a 403 error page (Sterling's read of the used Zaber stands), and
    Amazon answered the second page with a notice that access by an unauthorized AI agent violates its Conditions of
    Use, so this pass read no more Amazon pages. Newark, RS and Onlinecomponents.com returned 403.
- **"Re-read pending":** a row from a vendor that blocks the runner (McMaster, Digi-Key, Mouser, Galco, Newark,
  Phoenix Contact, Wolf Automation) that none of these reads covered keeps its earlier price, and says so in
  `out/plan-rows.csv`, `parts.csv` and `bom-full.csv`. After the reads above, only one `now` row is left: Phoenix
  Contact's UM 72 module carrier (B0373, $20). Once PR 546 is merged, runs can read Digi-Key's API themselves;
  Mouser's key comes next.
- **Tax:** BYU's Utah sales-tax exemption covers ME Orders and purchase orders. Card and eBay buys still to make are
  taxed here at Provo's 7.45 % (eBay collects Utah's tax). The summary also shows the total if tax were charged on
  everything still to buy.
- **Shipping:**
  - On Dec 17 it was counted where a page showed it: the laser's freight at the high end of OCO's $300-600, the scan
    head, the RTC4 card, the O₂ analyzer and the used Zaber.
  - The Dec 18 buys now carry what was paid, shipping and tax included ([`bought.csv`](bought.csv)), so `budget.py`
    adds none to them. The laser came by UPS for about $95, not by freight.
  - The RTC4 card's shipping waits with the card in `later`.
  - The chiller set's freight is an estimate line (A21, $100).
  - Elsewhere the listing's price stands.

## Files

| file | what |
|---|---|
| [`budget.py`](budget.py) | the plan: reads the order rows, applies the decisions and the added lines, writes `out/`, the tables here and the cap section of [`../shop/order-now.md`](../shop/order-now.md); `--check` exits 1 over $35,000; `--mark` writes the `phase`, `phase_when`, `phase_note` and `price_status` columns into `parts.csv` and `bom-full.csv` (rerun it after `bom_full.py` and `orders.py`) |
| [`decisions.csv`](decisions.csv) | one row a decision: key, action (later, lab, psc, qty, sub, trim), category, risk, when it's bought later, what it gives up, evidence |
| [`adds.csv`](adds.csv) | the 30 lines bought now in place of cut ones, with vendor, part number, price basis, read time and returns |
| [`bought.csv`](bought.csv) | the orders of Dec 18, each with a `status` (`bought`, or `pending` for one not yet confirmed): the plan rows each covers, what was paid (rounded, shipping and tax included), anything due on delivery, the vendor's arrival estimate, the need-by date and the return terms. No order numbers or card details |
| [`t3.md`](t3.md), [`t3.py`](t3.py) | the T3 bed in the now build (Sterling's question of 07:52 UTC): three priced variants, every T3-only cost, the schedule and the order-now changes; `t3.py` computes them from PR 547's decisions and added lines, kept in [`merged/`](merged/), and writes [`out/t3-variants.json`](out/t3-variants.json) |
| [`mcmaster-2026-12-17.csv`](mcmaster-2026-12-17.csv), [`digikey-2026-12-17.csv`](digikey-2026-12-17.csv) | the Dec 17 live reads from Sterling's machine, and Digi-Key's API reads from his follow-up (Digi-Key is the data source) |
| [`byu-built.csv`](byu-built.csv) | the BYU-built options (Sterling's follow-up of 06:35 UTC): bought price, BYU-built parts and their basis, build hours, risk, whether a safety review needs the bought one, verdict |
| [`reads-2026-12-17.csv`](reads-2026-12-17.csv) | this run's second pass through the lab Pi rig: in-stock distributors, the chiller, the piston parts, and the pages that refused |
| [`out/plan-rows.csv`](out/plan-rows.csv) | every order row and added line with its phase (now, later, dropped), source, cost now and later, and price status |
| [`out/cuts.csv`](out/cuts.csv) | every decision with dollars saved, risk and dollars per unit of risk |
| [`out/later.csv`](out/later.csv) | what waits, with when |
| [`out/order-now-cap.csv`](out/order-now-cap.csv) | each row of the order list with its status under the cap |
| [`out/summary.json`](out/summary.json) | the totals |

The cap is also checked in [`../bom-full/check.py`](../bom-full/check.py), which fails if the `now` total is over
$35,000 and reports the `later` total and BYU's own shop time apart (bought services, such as an outside shop's EDM,
count as hardware).
