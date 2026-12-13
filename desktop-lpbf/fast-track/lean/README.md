# Lean FT-1: the cheapest FT-1 that makes first coupons on the Ø40 bed

Asked for in PR 294 on 2026-12-12: an FT-1 under $35,000, all-in, for whoever pays for the build. The numbers come
from [`lean_cost.py`](lean_cost.py), which reads [`../parts.csv`](../parts.csv), the quote files and
[`prices.csv`](prices.csv) (this run's public price reads, each with its URL and read time; the few estimates say so).
OSH Cut's cart was re-quoted for this build on Dec 12 ([`oshcut_lean_cart.py`](oshcut_lean_cart.py)). Totals are
rounded to the nearest $500 and lines to the nearest $100, except where a single price is quoted. The two tables
below are written by the script.

## The answer

1. **No. At expected prices the lean FT-1 comes to about $58,500 all-in, $23,500 over $35,000, and the high end
   ($69,500) is further off.** That's with every made part from outside vendors (variant 1, recommended). With BYU's
   shop machining the pieces that aren't cut flat (variant 2), it's about $59,000 ($46,500–72,000).
   - **It was $48,500 until 2026-12-13.** That figure predates the lines merged into `parts.csv` on 2026-12-12:
     #412's safety kit, #408's braced cabinet table (C6b) and #409's bench and fixturing (B1–B10). `lean_cost.py`
     stopped on them, so it wasn't rerun until it was routed through the Pareto run's
     [`ftlib.py`](../../pareto/front/ftlib.py), which places them. With tax, shipping and contingency they add about
     $10,000 at expected: about $7,000 for the safety kit as trimmed for a sealed Class 1 machine on 2026-12-13
     (S10–S28 less S12, and a third pair of S2 eyewear), and about $3,000 for the table, bench and fixturing. With
     #412's kit as merged (the barrier, the lit sign and six pairs of eyewear), it would be about $72,000
     ([`../day0/safety-equipment.md`](../day0/safety-equipment.md)).
   - Of the kit, the dust vacuum (S20), first-aid kit (S27) and eyewash (S28) are priced from $0 (CB 154 may have
     them) to new, and the Class D extinguisher (S3) and room O₂ monitor (S4) at new; the cut path below takes S3
     and S4 out if EHS agrees the room's own reach the bench.
2. **Where the money goes.** On the decision video's basis (bought parts, made parts and shop time only), this build
   is $34,500–46,000, about $40,500 at expected prices. All-in adds about $18,000:
   - assembly and commissioning labor, $7,800 (about 260 h at the $30/h placeholder);
   - contingency at 10 %, $4,600;
   - Provo sales tax at 7.45 %, $3,100;
   - argon, powder, filament and consumables, $1,500;
   - shipping that the listings don't include, $1,000.
3. **$35,000 is out of reach at expected prices now.** The seven changes below, in this order, reach $41,400
   (variant 1, to the nearest $100). Before the lines above were added, the first five reached $34,100.

   <!-- BEGIN cut-path (lean_cost.py writes this) -->

   | Change (each keeps the ones above it) | What it gives up | All-in, expected | All-in, high |
   |---|---|---:|---:|
   | The lean FT-1 as costed |  | $58,300 | $69,300 |
   | CB 154's own Class D extinguisher and room O2 monitor cover the bench (S3, S4) | nothing, if EHS agrees they reach the bench | $56,100 | $66,700 |
   | A lab PC with a free PCIe slot (C1) and 1 kg of the lab's own AlSi10Mg | nothing, if both exist | $55,200 | $65,600 |
   | Purchases through BYU, tax-exempt (at the till from $1,000, by refund below that) | nothing, if the exemption applies; the request assumes it doesn't | $52,000 | $61,900 |
   | Assembly and commissioning by people not charged to the build | the funder doesn't pay the ~255 h; someone else does | $44,200 | $51,700 |
   | No sample pump (G8); a wall bracket and chain for the one cylinder in place of the stand (G10b) | the trace analyzer relies on the box's 5-10 mbar to push its sample | $43,300 | $50,400 |
   | The Ø50.8 window (L8) in place of the Ø100 (L8b) | the window stack goes back to the pre-T3 drawings, re-quoted; the T3 bed later needs the Ø100 anyway | $42,500 | $49,600 |
   | The rank-6 laser (L1g, 500 W, $1,300 OBO + freight) in place of L1 | returns: L1 has OCO's 30-day guarantee, L1g none, no label, fiber end not shown | $41,400 | $48,600 |

   <!-- END cut-path -->

   Labor is still the biggest step: with the other four of the first five changes made and labor still charged, the
   total is $51,100. The tax step counts the refund Utah pays on purchases under $1,000 ([Purchasing](#purchasing));
   without it, the first five changes reach $44,100. Taking out the 10 % contingency as well brings all seven to
   $37,700, still over.
4. **The high end is further off: $48,600 with all seven changes, and $44,200 with the 10 % contingency gone too.**
   Variant 2's high end is $51,400 and $46,800, because its shop time runs to 71.5 h. Only the low ends get under
   $35,000 with all seven changes ($34,300 and $33,900).
5. **Xometry: yes, in variant 1.** Xometry's lowest-price tier makes the 11 pieces that aren't cut flat, printed or
   made by hand: $2,603, on one card. Ten of them carry tolerance callouts of ±0.0005–0.002 in.; the eleventh
   (MK-09c, standard ±0.005 in.) goes there because SendCutSend's CNC quote is dearer. JLCCNC quoted eight of the ten
   at $320 against Xometry's $1,820, but without those callouts, so the quotes can't stand in. A JLCCNC quote with
   drawings is the biggest untested saving here. Variant 2 uses no Xometry: BYU's shop makes those pieces.
6. **Engineering filament: two pieces, on the lab's H2D, in PC.** These are the guide-laser target stand (MK-18a) and
   FT-0's lead terminal bracket (MK-17b): 6.1 printer hours and 93 g. Two more PC pieces (MK-20a, MK-20c) wait for
   monitoring. Five PETG fixtures take 12.3 h and 467 g. The funder buys 1 kg of Bambu PC ($24–40) and 1 kg of PETG
   Basic ($17). No piece prints in carbon-fiber nylon: the FEA rejected that for the hopper arm, carriage bracket and
   piston riser ([`../printed/README.md`](../printed/README.md)).
7. **Variant 1 is the recommendation.** It's cheaper at expected prices ($58,500 against $59,000) and at the high end
   ($69,500 against $72,000). Its made parts are fixed quotes, where variant 2's shop time runs from 28.7 to 71.5 h.
   It costs one working day at the early end: Jan 19 against Jan 15, because Jan 18 is a holiday.
8. **First coupons from a Dec 14 order: Jan 19 to Feb 15** (variant 1), **Jan 15 to Feb 15** (variant 2).
   - **The late end is the EKSMA beam dump (L9).** It's out of stock, arriving Jan 6 to Jan 26. If it ships from
     stock, the late end moves to Feb 4. Ask EKSMA for a ship date on Dec 14.
   - **Even with every made part in hand on Dec 14, first coupons come no sooner than Jan 15.** On this network, each
     bought line waits for its own vendor's order ([`../orders/mock_orders.py`](../orders/mock_orders.py)), and the
     dump sets that floor too. Configuration B's Jan 6 comes from `ft_progression`'s scenario A, which doesn't wait
     on each order, so the two dates aren't comparable.

## The two variants

Low / expected / high. Expected is the middle of each range, BYU's shop hours included (the flat study's own
estimate, 42.1 h, is lower than the middle, 50.1 h).

<!-- BEGIN variants-table (lean_cost.py writes this) -->

| | Variant 1: no BYU shop time (recommended) | Variant 2: BYU shop at $65/h |
|---|---|---|
| Bought parts at listing prices (with the laser's and scan head's freight) | $30,700 / $36,600 / $42,500 | $31,000 / $36,900 / $42,800 |
| Made parts from outside vendors | $3,700 / $3,700 / $3,700 | $1,200 / $1,200 / $1,200 |
| BYU shop time at $65/h | – | $1,900 / $3,300 / $4,600 (28.7 / 50.1 / 71.5 h) |
| Filament: 1 kg PC, 1 kg PETG | $41 / $49 / $57 | $41 / $49 / $57 |
| Argon refills and cylinder rental | $340 / $1,000 / $1,700 | $340 / $1,000 / $1,700 |
| AlSi10Mg powder, 1 kg, with hazmat freight | $120 / $230 / $340 | $120 / $230 / $340 |
| Consumables | $100 / $200 / $300 | $100 / $200 / $300 |
| Shipping not in the listings | $520 / $1,000 / $1,600 | $550 / $1,100 / $1,600 |
| Sales tax, 7.45 % (Provo) | $2,600 / $3,100 / $3,600 | $2,400 / $2,900 / $3,400 |
| Contingency, 10 % | $3,800 / $4,600 / $5,400 | $3,800 / $4,700 / $5,600 |
| Assembly and commissioning labor at $30/h | $5,400 / $7,800 / $10,200 (179 / 260 / 341 h) | $5,200 / $7,600 / $10,000 (173 / 254 / 335 h) |
| **All-in, low / expected / high** | **$47,500 / $58,500 / $69,500** | **$46,500 / $59,000 / $72,000** |
| All-in without labor | $42,000 / $50,500 / $59,000 | $41,500 / $51,500 / $61,500 |
| On the video's basis (parts and shop time only) | $34,500–46,000 | $34,000–48,500 |
| First coupons, Dec 14 order | Tue Jan 19 to Mon Feb 15 | Fri Jan 15 to Mon Feb 15 |

<!-- END variants-table -->

| | Variant 1: no BYU shop time (recommended) | Variant 2: BYU shop at $65/h |
|---|---|---|
| What sets the early end | Xometry's lowest tier and the printed nozzle: the beam tube and lens collar (MK-10a, MK-10c) land Jan 4, a working day after S2 needs them, and the piston rod (MK-06a), nozzle and collector land Jan 5, a working day after FT-0 needs them | the bought parts (the beam dump) |
| Payment | every order on a card (38 card orders, 4 eBay); none needs a purchase order, though Zaber's leaves only $102 for shipping, and the dust vacuum's at its high end $73 ([below](#purchasing)) | the same, with no Xometry order |
| What it gives up compared with B | everything in the list below, plus BYU's shop: 11 pieces depend on one outside vendor arriving as quoted, with no slack | everything in the list below; BYU's shop does what B's shop did, without B's Rush cutting |

Closing variant 1's one-day gap takes the tube, collar and rod on Xometry's faster tiers, and the nozzle and collector
on a faster print. That brings Xometry's order to about $4,100, past the card limit and onto a purchase order, which
lands later still, so the script keeps the lowest tier.

**What both give up compared with configuration B** ("Flat and rush" in PR 378: FT-1 with the Ø40 bed and then the
three-bar bed, used 400 W laser, flat parts at OSH Cut's Priority Rush, the shop for the rest; $44,000–62,500 on the
video's basis, first coupons Jan 6 to Feb 3):

- **The three-bar bed (FT-1T3).** That drops the well block (MK-24) and its wire EDM, the T3 heater plate and stock,
  the 86 L/min gas line (G1b, G2b, G3b, G10c), the 8 mm camera lens and the T3 shop hours. The Ø40 bed makes five
  cubes a build, as in B, but not B's three tensile bars after.
- **All in-situ monitoring**: the layer camera, two raking lights, coaxial photodiode, acoustic emission, extra
  thermocouples and digitizer. That's $6,700–8,800 of bought parts, plus their made pieces (MK-19, MK-19b, MK-21a,
  MK-22a, MK-15d, MK-20a, MK-20c). What to fit now is [below](#monitoring-deferred-what-to-fit-now).
- **The X-VSR20A's margin.** The Thorlabs stage carries the rod at 36–47 % of its 44 N with one O-ring.
- **Rush cutting.** OSH Cut's Standard ships Thu Dec 17 for a Monday order, so the flat parts arrive Dec 18–21.
- **A glovebox.** The powder is loaded in a glove bag.

The 600 W heater supply, the X-LSM150B and the Ø100 window stay as in B ([below](#bought-parts-what-changed-and-why)).

## Bought parts: what changed, and why

[`out/lean-bom.csv`](out/lean-bom.csv) has every line with its source. Starting from FT-1's lines in `parts.csv`:

- **The request said to drop the 600 W supply, the X-LSM150B and the Ø100 window. The numbers say keep all three:**
  - **600 W supply (H2b) stays.** With the LRS-350-24, the Ø40 bed's warm-up peaks at 15.3 A, past the 15 A
    breaker. The HRP-600-24 costs $118 more.
  - **X-LSM150B (M1d) stays.** It's $133 more than the X-LSM100B. The deck (MK-01), stage shield (MK-12) and hopper
    arm (MK-08d) are drawn and quoted for it.
  - **Ø100 window (L8b) stays.** Today's CAD puts the Ø40 bed under the Ø100 window stack, and the flat set and the
    Xometry quotes are for that stack. The Ø50.8 window would save about $800 all-in, but it means going back to the
    pre-T3 drawings and re-quoting.
- **Dropped with the three-bar bed:** the T3 lines, the 86 L/min line, MK-24's wire EDM. FT-0's 27 L/min line (G1,
  G3, G10d) serves the Ø40 bed.
- **Dropped with monitoring (deferred):** MON1, MON1b, MON2, MON4, MON5, MON6, MON8, MON8b and C7.
- **Piston stage: Thorlabs**, [below](#piston-stage-thorlabs-with-one-o-ring).
- **Laser: L1**, [below](#laser-l1-with-the-others-as-lines).
- **Glove bag in place of a glovebox (P1):** a two-hand Sigma-Aldrich AtmosBag, $117–130. This price comes from a
  search index and wasn't read on the page.
- **C1, the RTC4's PC:** a refurbished OptiPlex 7060 tower, $415–600. No PC is assumed free.
- **C5 split:** Zaber's own 48 V supply goes on the Zaber order ($112). The 24 V supply and its 12 V converter come
  from Mouser ($114–129).
- **M1e split:** the X-USBDC ($46 of M1e's $107.10, lead time 1–5 days on Zaber's page on Dec 12) goes on the Zaber order. The
  cordset ($19.82) comes from Tameson, and the field-wireable M8 male ($41.28) is in M1e's high end only, since the
  junction box may take its place.
- **M3 is priced without the hopper's made pieces:** $30–80 for the vibration motor, rivets, blade cord, ties and
  cable. The sheet pieces, arm and bracket are priced under made parts.
- **F1 in variant 1 is seals and fasteners only** ($100–250), because the outside vendors supply their own stock.
- **S3, G10 and H4 go on McMaster's first order (Dec 14).** That keeps McMaster's FT-0 order on a card, and puts the
  Macor rod in hand for the standoffs.

### Piston stage: Thorlabs, with one O-ring

- **Price:** the KMTS50E/M bundle (MTS50/M-Z8 stage, KDC101 controller and KPS101 supply) is **$1,986.20 against
  $3,025.00 for the X-VSR20A: $1,038.80 less** before tax. Thorlabs showed the bundle "Available Today" at 05:09 UTC
  on Dec 12.
  - Add a PAA701 extension ($0–75) if the 0.5 m cable is short, and a junction box outside the enclosure for the
    recoater's cordset ($20–50). The net saving is $914–1,019 before tax, or about $1,100 all-in.
  - The Zaber order drops to $3,162 (the X-LSM150B, its supply and the X-USBDC), so it fits on a card, where B's two
    stages needed a purchase order ([Purchasing](#purchasing) has the one catch).
- **Load ([`../analysis/out/fea/struct.md`](../analysis/out/fea/struct.md)):** the stage is rated 44 N.
  - With the drawn two O-rings at 15 % squeeze, the stage's worst-case load (the seal's and wiper's drag plus the
    4.2 N it lifts) runs at 78 % of that, and breakout takes 116 %: it fails.
  - With one O-ring at about 10 % squeeze, the load is 36 % running and 47 % at breakout: it passes.
  - The drag figures are estimates, and `struct.md` says to measure them on the bench before choosing the seal.
  - So MK-07's groove is redrawn for one O-ring before it's ordered. Check the box's leak-down with it during
    commissioning.
- **Made pieces:**
  - The riser MK-15b goes; an L-arm and a 163 mm tower plate come in, and MK-15a gets a cut-out. These exist only as
    rough shapes in `ft_model.py`, and the clash checks were run on the T3 bed, not the Ø40.
  - MK-15b's price ($110.58) stands in for the new pieces.
  - The labor line carries 8–24 h for the drawings and the code: a KDC101 backend for ftctl (`hw/thorlabs.py`), the
    piston speed capped at 2.4 mm/s, and `commission.py`'s stall test.
- **Risks:**
  - the drag figures are estimates;
  - Thorlabs doesn't rate the moment on the stage (0.7–1.0 N·m);
  - a wrong limit could crash the rod;
  - reversal repeatability is 15 µm.
- **The X-VSR20A is a line:** about $1,100 more all-in (it makes the junction box unnecessary), and the two Zaber
  stages then need a purchase order (10–14 working days).

### Laser: L1, with the others as lines

- **L1 is the cost line:** OCO Industrial's YLR-400-SM-EOS, $2,099.99 plus $300–600 LTL freight, with a 30-day
  guarantee. It's rank 1 in PR 375's ranking
  ([`../sourcing/2026-12-11-laser-and-used-parts.md`](../sourcing/2026-12-11-laser-and-used-parts.md)). Its eBay
  listing ended Dec 6, but OCO's own store showed the unit in stock on Dec 11, so it's bought there by card.
  On Dec 12 (05:09 UTC), Aucto's copy of OCO's listing was still active at $2,099.99 with a checkout button; OCO's
  own store turned the automated read away. **Phone OCO first.**
- **The 200 W L1b doesn't pass PR 375's 400–500 W gate, and it isn't cheaper:** $2,450–2,600 with shipping, against
  $2,400–2,700 for L1.
- **The cheapest unit that passes the gates is rank 6, L1g:** a YLR-500-WC at $1,300 or best offer, plus about $500
  freight. It's about $1,200 less all-in, but it has no returns and no label, and its fiber end isn't shown, so a
  collimator for an unknown plug may be needed (not priced). For a machine that has to make coupons, L1's guarantee
  is worth $1,200. L1g is the last step in the cut path above.
- **The 400 W alternative (rank 3, L1d)** is a second YLR-400-SM-EOS in Houston at $3,995 or best offer, with 14-day
  returns, but no fiber shows in its photos. It's about $2,000 more all-in.

### Other options and their effect

The change to the expected all-in total, with tax and contingency:

| Option | Change |
|---|---:|
| Laser: L1b, 200 W (fails the 400–500 W gate) | –$30 |
| Laser: L1g, rank 6 (no returns, no label) | –$1,200 |
| Laser: L1d, the 400 W alternative | +$2,000 |
| Window: Ø50.8 (L8), with the window stack redrawn | –$800 |
| Glovebox: Cleatech 2200-2-A acrylic ($1,210 + $120 gas port and relief valve) in place of the glove bag | +$1,400 |
| Piston: the X-VSR20A in place of the Thorlabs bundle and the junction box | +$1,100 |
| CB 154 already has a Class D extinguisher by the bench (S3) | –$1,100 |
| CB 154's room O₂ monitor covers the bench (S4) | –$1,100 |
| A lab PC (C1) | –$600 |
| No sample pump (G8) | –$500 |
| A wall bracket for the cylinder (G10b) | –$500 |
| The lab's own 1 kg of powder | –$300 |
| BYU's tax exemption, if it applies | –$3,400 |
| Two people on each assembly and commissioning day (`CREW = 2`) | about +$6,400 |

## Monitoring deferred: what to fit now

Fit these now, so monitoring goes in later without drilling a box that has seen powder:

- **Three spare IP68 cable glands with blanking plugs in the box wall** (FIT1, $15–40, in the total). They take the
  photodiode, acoustic emission and thermocouple cables later.
- **MK-15c, the rod-end block, is machined with its acoustic-emission face now.** It's in the Xometry order.
- **Keep the ports' places clear.** Nothing else goes where the camera port sits in the box door (33.9°) or where
  the two light ports sit in the walls (15° and 30°). Their blocks (MK-19b, MK-21a) and rings (MK-19) come later.
- **Leave room behind the scan head's input mirror.** The coaxial photodiode later puts a dichroic in place of that
  mirror (MON4) and a branch plate on its back face (MK-22a). That will disturb the alignment, so plan a re-alignment
  for that day.
- **C3 is bought as specified.** The extra thermocouples (MON6, C7) and the digitizer (MON8) plug in later.

## Made parts

[`out/made-parts.csv`](out/made-parts.csv) lists each piece with both variants and every outside option.

**Need dates (early end):** S1 and S2 by Dec 30, FT-0 by Jan 4, FT-1 by Jan 6.

**Variant 1, no BYU shop time:**

| Route | Pieces | Price | Arrives |
|---|---|---:|---|
| OSH Cut, Standard (one cart) | MK-01, MK-02b–e, MK-08d, MK-08e, MK-09a, MK-09d, MK-09e (3), MK-09f, MK-12, MK-15a, MK-15b, MK-16, MK-18b (2) | $1,028.84, re-quoted Dec 12 | Dec 18–21 |
| SendCutSend | hopper walls MK-08a and MK-08b (bent 0.031 in. 304, which OSH Cut doesn't stock), cord clamp MK-08c | $39 | Dec 17–18 |
| Xometry, lowest tier | MK-02a, MK-03, MK-04, MK-05 (10), MK-06a, MK-07, MK-09c (4), MK-10a, MK-10c, MK-15c, MK-22b | $2,603 | Dec 28 to Jan 5 |
| JLC3DP, Al 6061 SLM | slot nozzle MK-11a, exhaust collector MK-11b | $26 with shipping | Jan 5 |
| Lab | Macor standoffs MK-03s by hand (2.2 h); MK-18a and MK-17b on the H2D | filament | in 1–3 days |

- **The metal-printed nozzle and collector are cheaper than machining them outside.** They're $13.56 and $12.03,
  against $172–175 each at Xometry. JLCCNC has a $25 quote for MK-11a only.
- **OSH Cut was re-quoted for exactly these pieces on Dec 12** ([`oshcut_lean_cart.py`](oshcut_lean_cart.py),
  [`oshcut/lean_carts.csv`](oshcut/lean_carts.csv)).
  - The cart has the same files, materials, quantities, taps and countersinks as the Dec 11 FT-1 set cart, with no
    DFM errors.
  - Standard is $1,028.84 and ships Thu Dec 17 for a Monday order. Expedited is $1,388.97 and Priority Rush
    $1,491.84.
  - The prices hold until Mon Dec 14, 10:30 MST.
  - The Dec 11 cart's prices had put these pieces at $1,100.

**Variant 2, BYU shop at $65/h:**

- **The shop machines 12 pieces:** the 11 above and the Macor standoffs.
  - Hours: 28.7 to 71.5 h, 50.1 h expected (the middle; the flat study's own estimate is 42.1 h), with two people
    ([`../flat/out/hours_flat.json`](../flat/out/hours_flat.json)).
  - The OSH Cut cart adds the blanks for MK-02a and MK-05: $1,135.59 at Standard, re-quoted Dec 12.
  - Its stock is F1 ($350–600), as in `parts.csv`. OSH Cut now cuts the deck that F1 allowed for (about $100), and
    the Ø100 stack's tube and ring stock (in F1t, dropped with the T3 bed) is about the same again, so F1 stands.
  - The simulated shop finishes everything by Dec 21–22.
- **The nozzle and collector take faster routes**, because the shop is quicker than Xometry and they would otherwise
  set FT-0's date. MK-11a comes from JLCCNC Standard ($24.58 + $36.20 UPS) and MK-11b from JLC3DP's fastest
  ($33.99).

## Printed pieces and fixtures

From [`../printed/out/slice.csv`](../printed/out/slice.csv) (Bambu Studio on the H2D) and
[`../printed/quotes/summary.csv`](../printed/quotes/summary.csv):

| Piece | Use | Grade | Printer h | Filament |
|---|---|---|---:|---:|
| MK-18a | guide-laser target stand (S1) | PC | 5.19 | 79 g |
| MK-17b | FT-0 lead terminal bracket | PC | 0.89 | 14 g |
| MK-20a | camera post foot (deferred with monitoring) | PC | 0.15 | 3 g |
| MK-20c | Scheimpflug wedges, 3 (deferred) | PC, 0.2 mm nozzle | 1.47 | 7 g |
| MK-02a, MK-02d, MK-02e | window ring and slide holder: fit-check copies | PETG | 1.91 | 65 g |
| MK-10a | beam tube half-shells: fit-check copy | PETG | 2.88 | 97 g |
| MK-01 | deck: fit-check copy and drill template | PETG | 7.47 | 305 g |
| **All** | | | **19.96** | **570 g** |

- **Grades and quantities:** buy 1 kg of Bambu PC ($23.99 on sale, $39.99 at list) and 1 kg of Bambu PETG Basic
  ($16.99). PETG HF was sold out. PETG would do for the four pieces too (`printed/README.md`).
- **Service bureau, for comparison:** the cheapest quotes for the four are JLC3DP in PLA:
  - MK-18a $22.87, MK-20a $4.17, MK-20c $6.27;
  - MK-17b not quoted;
  - all arriving Dec 30.

  No PC or PETG service quote exists. The fastest offers are about $160 each (Craftcloud). The H2D prints the lean
  pair in a day, for about $3 of filament.

## Labor, argon, powder and contingency

- **Labor, $30/h loaded** (`LABOR_RATE` in `lean_cost.py`, a placeholder):
  - 18–35 assembly and commissioning days at 8 h, one person (`CREW`);
  - 16 h of hand work on made parts;
  - 8–24 h for the stage swap's drawings and code;
  - 42 orders at 0.25–0.5 h each.

  That's 179 / 260 / 341 h. A second person on each day adds about $6,400 at expected.
- **Argon, 36–113 m³:**
  - commissioning is 8–15 days of purging to 100 ppm, plus 1.5–3 h of nozzle flow a day;
  - five builds of 10–15 mm on the Ø40 plate take 14–27 m³;
  - G2 covers the first size-300 cylinder (9.5 m³). After it come 3–11 refills at $110–150 and one or two months'
    rental at $8–11.
- **Powder: 400–825 g**, so one 1 kg bottle of AlSi10Mg at $70–194/kg, plus $50–150 hazmat freight. That's five
  builds' doses, 150–400 g of commissioning layers, and a 100–200 g heel left in the hopper.
- **Contingency: 10 % on everything but labor** ($3,800–5,400). The prices are this week's listings and quotes, so
  the estimate itself is firm. 10 % covers what isn't:
  - five lines are used units ($4,700–5,800: the laser, scan head, f-theta lens, RTC4 and O₂ analyzer). Each has a
    30-day return window, so a fault found after the first month is the buyer's;
  - freight and shipping are allowances;
  - the Thorlabs layout and its gland aren't drawn yet.

  10 % ($4,600 at expected) is a little more than replacing both the laser and the scan head would cost
  ($3,700–4,100).

## Purchasing

- **Every order fits a card, with one catch.** A card takes $3,500 a purchase with tax and shipping, so the script
  keeps each order's goods under $3,201.
  - The largest order is Zaber's: $3,162, or $3,398 with tax. It stays on a card only if Zaber's shipping is under
    $102, so ask Zaber for the freight before ordering.
  - If it has to go on a purchase order instead, first coupons don't move (the stage isn't on the critical path).
  - The dust vacuum (S20, McMaster's own order) is $0–3,190: $0 if CB 154 already has a vacuum listed for
    combustible metal dust (an EHS question), and $3,427 with tax at the high end, which leaves $73 for shipping.
  - Zaber is closed Dec 25, Dec 28 and Jan 1, with limited service Dec 24 to Jan 1, and says lead times may run
    longer than listed until Jan 4. On Dec 12 its pages listed the X-LSM150B-E03 at $3,004 and the X-USBDC at $46,
    both with a 1–5 day lead time, so an order on Dec 14 should ship before the break.
- **McMaster is two orders a week apart.** The first goes on Dec 14 for S1, S2 and the early lines, the second on
  Dec 21 for FT-0, as `orders/mock_orders.py` staggers a vendor over the limit. If purchasing calls that a split, one
  purchase order on Dec 14 leaves variant 1's dates unchanged and moves variant 2's early end to Jan 19.
- **The card orders come to $34,500–46,500 with tax, all in December.** BYU's cards take $10,000 a month each
  ($20,000 on a department card), so December's orders need three department cards or five individual ones at the
  high end (two or four at the low end).
- **The four eBay purchases come to $2,500–3,300 with tax.** Whether a BYU card may pay eBay is `day0/README.md` §4's open
  question.
- **Sales tax is in, as asked.** If BYU buys and its exemption applies, the total drops by about $3,400.
  - Utah Code [59-12-104.1](https://le.utah.gov/xcode/Title59/Chapter12/C59-12-S104.1_2026050620260506.pdf) (read
    Dec 12) exempts a 501(c)(3)'s purchases for its regular functions. The exemption applies at the till to purchases
    of $1,000 or more (on form TC-721RC). On smaller ones the tax is paid, and BYU applies to the Tax Commission for a
    refund.
  - The cut path counts that refund. Without it, the tax step saves about $2,300 rather than $3,200, and the first
    five changes reach $44,100 rather than $43,300.

## Outside the total

**CB 154 facility work:**

- **Circuits:** a new 208/240 V circuit for the laser (YLR-400-SM-EOS labels read 200–240 VAC, 10 A), and circuit C
  (120 V) for the chiller.
- **Exhaust:** the box's HEPA exhaust (G4) vented to the building's exhaust.
- **Argon:**
  - where the cylinder stands and how it's restrained;
  - the regulator and the line to the bench;
  - whether the room's O₂ monitoring covers the bench (S4 is in the total until someone checks).
- **Laser safety:** the LSO registers the Class 4 laser; an SOP, signs, training, and an interlocked door or
  curtain. The eyewear (S2) is in the total.
- **EHS review:**
  - combustible metal powder: storage, handling in the glove bag, waste, and whether CB 154 already has a Class D
    extinguisher (S3 is in the total until checked);
  - argon asphyxiation;
  - hot surfaces.

**Also not in the total:**

- BYU's indirect cost rate, if the money comes as a sponsored agreement rather than a gift or a direct purchase. It
  would add to most lines here.
- Monitoring, $6,700–8,800 of bought parts when it comes back.
- The three-bar bed.
- Spares.

## Re-run

```bash
cd desktop-lpbf/fast-track/lean
python lean_cost.py
```

It needs numpy. It reads:

- `../parts.csv`
- `../quotes/quotes.csv`
- `../fab/out/xometry-quotes.csv`
- `../flat/out/hours_flat.json`
- `../printed/out/slice.csv` and `../printed/quotes/summary.csv`
- `prices.csv`

It imports `../fast_track.py`, `../orders/mock_orders.py`, `../cad/ft_progression.py` and `../fab/plan.py`, and it
uses `oshcut/lean_carts.csv` when [`oshcut_lean_cart.py`](oshcut_lean_cart.py) has run (`python3 oshcut_lean_cart.py`
needs `requests` and re-quotes both carts through OSH Cut's public API, without an account). The placeholders are at
the top of the script: `LABOR_RATE`, `CREW`, `CONTINGENCY`, `BUILDS`, `SHOP_RATE`. It rewrites `out/`, the three
tables marked in this README, and the vendor list below.

| File | What it is |
|---|---|
| [`lean_cost.py`](lean_cost.py) | the costing: bought lines, both made-parts variants, the order and date network, the all-in lines, the cut path |
| [`prices.csv`](prices.csv) | this run's public price reads: Provo sales tax, the Thorlabs bundle, glove bag, glovebox, argon, powder, filament, refurbished PC |
| [`oshcut_lean_cart.py`](oshcut_lean_cart.py) | re-quotes the lean flat set (both variants' carts) through OSH Cut's public API, from the Dec 11 set cart's files, materials and hole features |
| [`oshcut/lean_carts.csv`](oshcut/lean_carts.csv), [`oshcut/lean_carts.json`](oshcut/lean_carts.json) | that quote: each cart's total and ship date by lead time, read Dec 12, with the cart links and IDs taken out |
| [`out/lean-bom.csv`](out/lean-bom.csv) | one row per line item, with its source |
| [`out/made-parts.csv`](out/made-parts.csv) | each made piece: both variants and every outside option |
| [`out/orders.csv`](out/orders.csv) | variant 1's orders: vendor, card or PO, order and arrival dates |
| [`out/parts-by-vendor.md`](out/parts-by-vendor.md) | the list below |
| [`out/summary.md`](out/summary.md), [`out/summary.json`](out/summary.json) | totals, dates, critical chains, the cut path, the options |

## Parts list for variant 1, by vendor

<!-- BEGIN parts-by-vendor (lean_cost.py writes this) -->

Every order placed Mon Dec 14 unless shown. A card takes $3,500 a purchase with tax and shipping, so each order's goods stay under $3,201 at the high price. Prices are listing prices before tax; the high end with 7.45 % tax is in parentheses.

**1. McMaster (dust vacuum)**: card; ordered Mon Dec 14, arrives Fri Dec 18 to Mon Dec 21; $0-3,190 ($3,427 with tax)

- S20 ×1, $0-3,190: Vacuum listed for combustible metal dust (Class II Div 1 Group E, NFPA 484) …

**2. Zaber**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Mon Dec 28; $3,162 ($3,398 with tax)

- M1d ×1, $3,004.00: Recoater stage: 152.4 mm, integrated controller, 104 mm/s, 25 N
- C5a ×1, $112.00: Zaber PS14S-48V37 (48 V 3.75 A) for the X-LSM150B
- ZU1 ×1, $46.00: Zaber X-USBDC (M8 female to USB-A, 2 m): the PC to the X-LSM150B

**3. Thorlabs**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Mon Dec 21; $2,669-2,744 ($2,948 with tax)

- S2 ×3, $652.41: Laser safety glasses, Universal frame (fits over prescription glasses): OD 7+ …
- S10 ×1, $29.92: NOTICE sign (ANSI Z535, 10 x 14 in.) at the strip doors: a Class 1 laser …
- TH1 ×1, $1,986.20: Thorlabs KMTS50E/M: MTS50/M-Z8 stage, KDC101 controller and KPS101 supply in …
- TH2 ×1, $0-75: Thorlabs PAA701, 1 m extension for the stage's 0.5 m cable, if it doesn't …

**4. OCO Industrial (laser, LTL)**: card; ordered Mon Dec 14, arrives Thu Dec 17 to Mon Dec 28; $2,400-2,700 ($2,901 with tax)

- L1 ×1, $2,400-2,700: 400 W single-mode CW fiber laser, 1070 nm

**5. Xometry (made parts)**: card; ordered Mon Dec 14, arrives Tue Jan 5; $2,603 ($2,797 with tax)

- MK-02a ×1, $185.51: Window ring Ø120, Ø100.5 seat (box) (Xometry least)
- MK-03 ×1, $237.38: Well block, 40.00 H7 bore (Xometry least)
- MK-04 ×1, $210.54: Heater plate (Xometry least)
- MK-05 ×10, $253.72: Substrate discs (10) (Xometry least)
- MK-06a ×1, $254.65: Piston rod, box (84.6 long) (Xometry least)
- MK-07 ×1, $192.75: Rod gland plate, 2 x AS568-112 rod seals (Xometry least)
- MK-09c ×4, $182.86: Angle brackets, plates to the cross-beams (4: 2 flange plate, 2 … (Xometry least)
- MK-10a ×1, $343.79: Beam tube center section, long (box), Ø95 (124.6 long), split in two … (Xometry least)
- MK-10c ×1, $278.09: Lens collar with the tube's upper spigot Ø87 (box) (Xometry least)
- MK-15c ×1, $244.28: Rod-end block: rod clamp, lead pocket, AE face (Xometry least)
- MK-22b ×1, $219.05: Collimator clamp block, hung under the front cross-beam (Xometry least)

**6. Solutions Direct**: card; ordered Mon Dec 14, arrives Thu Dec 17 to Mon Dec 28; $1,694-2,500 ($2,686 with tax)

- C6 ×1, $1,000-1,500: Control cabinet: 24 x 24 x 8 in steel wall-mount enclosure with its back …
- E1 ×1, $694-1,000: 304 stainless NEMA 4X box, 16 x 12 x 8 in, 0.075 in, quarter-turn latch (one …

**7. 80/20 Inc.**: card; ordered Mon Dec 14, arrives Mon Dec 21 to Tue Dec 29; $1,368-2,468 ($2,652 with tax)

- L12 ×1, $150-250: Process fiber supports: 80/20 30-3030 mast, boom and drop on the bench right …
- E4 ×1, $1,000-1,500: Scan-head frame, 80/20: 30-3030 5.34 m in 16 pieces (rails, cross members …
- C6b ×1, $0-500: Cabinet fixes (#408): a braced table under the cabinet (two 30 mm T-slot …
- B10 ×1, $217.84: Base-frame knee braces: 8 x 80/20 30-2565 45 degree supports, two at each …

**8. McMaster**: card; ordered Mon Dec 14, arrives Tue Dec 15 to Wed Dec 16; $1,445-2,200 ($2,364 with tax)

- F1 ×1, $100-250: Seals, O-rings and fasteners (variant 1: the made parts come with their own …
- H4 ×1, $60-140: Thermal break and wiper: Macor standoffs, radiation shield, fibreglass rope …
- G10 ×1, $350-850: Gas panel hardware: 1/4 in. 6061 plate on two angles and valve brackets …
- S3 ×1, $920.22: Class D extinguisher
- FIT1 ×1, $15-40: Monitoring, fit now: three spare M16/M20 IP68 cable glands with blanking …

**9. Uline**: card; ordered Mon Dec 14, arrives Tue Dec 15 to Fri Dec 18; $1,451-1,952 ($2,097 with tax)

- S11 ×1, $20-60: Posted procedures and authorized-user list: two-pocket acrylic wall holder …
- S13 ×2, $86.00: Half-facepiece respirator, 3M 6502QL (medium; size at the fit test)
- S14 ×3, $45.00: P100 particulate filters, 3M 2091, 2 per pack
- S16 ×2, $34.00: Nitrile gloves, powder-free, 6 mil, blue (carton)
- S21 ×1, $821.00: Sealed powder storage: steel cabinet (double wall, 17 x 17 x 22 in.) and a …
- S22 ×2, $134.00: Argon cylinder restraint: two-cylinder wall brackets with a strap per …
- S24 ×1, $56.03: Heat: heat-resistant gloves (Showa 8814, to 500 F; 2 pairs) and WARNING HOT …
- S26 ×1, $255.00: Lockout/tagout: electrical kit (3 keyed-alike padlocks, hasps, 12 tags …
- S27 ×1, $0-211: First aid: ANSI Z308.1 Class B kit (metal case) and a burn kit
- S28 ×1, $0-250: Eyewash: self-contained gravity station, 15 min flow, ANSI Z358.1, outside …

**10. Kele**: card; ordered Mon Dec 14, arrives Thu Dec 17 to Tue Dec 29; $1,216-1,938 ($2,082 with tax)

- G6 ×1, $554-663: Percent-range O2 transmitter on the exhaust (4-20 mA): the trace analyzer …
- S4 ×1, $663-1,275: Room O2-deficiency monitor

**11. Digi-Key**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Mon Dec 21; $1,451-1,642 ($1,765 with tax)

- L7 ×1, $50-150: XY2-100 cable, RTC4 laser-connector breakout and DB25 cable to the laser
- L11 ×1, $40-80: Water-flow switch for the scan head's aperture cooling (COOLING_FAULT input)
- S1 ×1, $1,000.00: Safety relay (Omron G9SE-201), interlock station (IDEC box, E-stop, key …
- S5 ×2, $221.68: Direct-opening tongue switches, 2NC/1NO, with operation keys: one on the lid …
- S6 ×1, $32.44: Bimetal NC temperature switches, ~75 C (4): stray-beam backstop on the beam …
- C4 ×2, $33.22: K3, K4: 24 VDC signal relays (RTC /STOP from the safety chain; argon cut by …
- E7 ×1, $54-75: 120 mm box fan: ebm-papst 4414 F (24 VDC, 7.4 W, 170 m3/h) with an LZ30-4 …
- JB1 ×1, $20-50: Junction box outside the enclosure for the recoater's M8 cordset: an M8 male …

**12. Sign-In Global (chiller)**: card; ordered Mon Dec 14, arrives Fri Dec 18 to Fri Jan 8; $1,269-1,380 ($1,483 with tax)

- L10p1 ×1, $1,269-1,380: Chiller for a 500 W fiber laser: two loops (laser and optics), 1,800 W …

**13. eBay: scan head**: eBay (a card, if BYU's card may pay eBay: day0/README.md section 4's open question); ordered Mon Dec 14, arrives Thu Dec 17 to Mon Dec 21; $1,286-1,360 ($1,461 with tax)

- L3 ×1, $1,286-1,360: 2-axis scan head, 25 mm aperture, 1064 nm, rated to 1500 W, with optics

**14. Global Industrial**: card; ordered Mon Dec 14, arrives Thu Dec 17 to Wed Dec 30; $1,251 ($1,344 with tax)

- S15 ×2, $259.90: Flame-resistant lab coat, Bulwark KNL2 (Nomex IIIA, NFPA 2112, EN 1149-5 …
- S17 ×1, $222.12: Grounding and bonding: a retracting 10 ft cable with two FM-approved clamps …
- B1 ×1, $769.00: Workbench: 72 x 36 in., 1-3/4 in. maple butcher-block top, 2 in. square 14 ga …

**15. Edmund Optics**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Mon Dec 21; $1,041-1,150 ($1,236 with tax)

- L8b ×1, $1,041-1,150: Chamber window for the box: Ø100 x 5 mm fused silica (Corning 7980), NIR II …

**16. OSH Cut (made parts)**: card; ordered Mon Dec 14, arrives Fri Dec 18 to Mon Dec 21; $1,029 ($1,105 with tax)

- MK-01 ×1, $164.29: Box deck plate 306 x 245 (X-LSM150B, both beds, on the panel studs) (flat: OSH Cut)
- MK-02b ×1, $61.61: Window retaining flange Ø120 (box; Ø88 bore and Ø91 spigot about the … (flat: OSH Cut)
- MK-02c ×1, $42.04: Inner clamp ring Ø120 (box) (flat: OSH Cut)
- MK-02d ×1, $39.69: Cover-slide holder base Ø120, Ø92 opening (box; slide pocket Ø102.2) (flat: OSH Cut)
- MK-02e ×1, $46.84: Cover-slide holder cover Ø120 (box, 10.8 tall) (flat: OSH Cut)
- MK-08d ×1, $15.49: Hopper arm, Ø40 (X-LSM150B, 69 long) (flat: OSH Cut)
- MK-08e ×1, $32.08: Carriage bracket (L: 6 mm foot on the X-LSM100B carriage, 8 mm … (flat: OSH Cut)
- MK-09a ×1, $108.55: Scan-head flange plate (on the head's entrance face, between the … (flat: OSH Cut)
- MK-09d ×1, $91.78: Head-plate top flange on both cross-beams (flat: OSH Cut)
- MK-09e ×3, $52.66: Head-plate gussets (3) (flat: OSH Cut)
- MK-09f ×1, $87.60: Head far-side support plate, between both cross-beams (g3) (flat: OSH Cut)
- MK-12 ×1, $34.00: Stage shield, X-LSM150B (box) (217 long) (flat: OSH Cut)
- MK-15a ×1, $95.02: Piston-stage bracket plate (flat: OSH Cut)
- MK-15b ×1, $103.40: Piston-stage riser (flat: OSH Cut)
- MK-16 ×1, $24.27: Overflow cup (flat: OSH Cut)
- MK-18b ×2, $29.51: Target plate 80 x 80 x 1/8 in., black anodised (flat: OSH Cut)
- one cart at Standard; the prices are the 2026-12-11 set cart's, the high end +10 % until re-quoted

**17. Digilent**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Fri Dec 18; $815-965 ($1,037 with tax)

- C3 ×1, $815-965: Pi I/O node: MCC 134 thermocouple HAT, MCC 128 analog HAT, 8 Weidmüller MOS …

**18. TRC Electronics**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Mon Dec 21; $598-918 ($987 with tax)

- L6 ×1, $60-150: +-15 V supply for the scan head
- H2b ×1, $538-768: Heater control for FT-1 and FT-1V: as H2, with a 600 W 24 V supply (Mean Well …

**19. Safety Emporium**: card; ordered Mon Dec 14, arrives Thu Dec 17 to Wed Dec 30; $796 ($855 with tax)

- S19 ×1, $795.91: Powder spill kit: Class D agent (Met-L-X, 50 lb pail), its sign, a bronze …

**20. Alpha Omega**: card; ordered Mon Dec 14, arrives Mon Dec 21 to Mon Jan 4; $0-791 ($850 with tax)

- G8 ×1, $0-791: Sample pump for the trace analyzer, if the box's +5-10 mbar can't push …

**21. eBay: O2 analyzer**: eBay (a card, if BYU's card may pay eBay: day0/README.md section 4's open question); ordered Mon Dec 14, arrives Wed Dec 16 to Tue Dec 22; $650-780 ($838 with tax)

- G5 ×1, $650-780: Trace O2 analyzer

**22. OSH Cut (fixturing plates)**: card; ordered Mon Dec 14, arrives Fri Dec 18 to Tue Dec 22; $460-750 ($806 with tax)

- B2 ×1, $110-180: Front-post foot plates: 2 x 5/8 in. 6061-T651, 150 x 130 (cut, countersunk …
- B5 ×1, $150-230: Fiber mast base and wall tie: a 1/2 in. 6061-T651 plate 152 x 145 (cut and …
- B9 ×1, $200-340: Cabinet stand and table base plates: 4 x 1/2 in. 6061-T651, 129 x 90 (cut …

**23. EKSMA Optics**: card; ordered Mon Dec 14, arrives Wed Jan 6 to Tue Jan 26; $526-676 ($726 with tax)

- L9 ×1, $526-676: Calorimetric power check: 1 kW water-cooled beam dump, flowmeter, a …

**24. JMAC Supply**: card; ordered Mon Dec 14, arrives Thu Dec 17 to Wed Dec 30; $670 ($720 with tax)

- S23 ×1, $670.00: O2 monitor bump-test kit: 17.0 % O2 cylinder, regulator and test hood (for S4)

**25. Refurbished PC seller**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Wed Dec 23; $415-600 ($645 with tax)

- C1 ×1, $415-600: Refurbished tower PC with a free full-height PCIe slot (Dell OptiPlex 7060 …

**26. eBay: f-theta lens**: eBay (a card, if BYU's card may pay eBay: day0/README.md section 4's open question); ordered Mon Dec 14, arrives Tue Dec 15 to Fri Dec 18; $0-540 ($580 with tax)

- L4 ×1, $0-540: f-theta lens, f = 254 mm, 1064 nm

**27. Justrite**: card; ordered Mon Dec 14, arrives Mon Dec 21 to Mon Jan 4; $522 ($561 with tax)

- G10b ×1, $522.00: Gas-cylinder process stand, 2 cylinders, 11-gauge steel, control panel on top …

**28. eBay: RTC4 card**: eBay (a card, if BYU's card may pay eBay: day0/README.md section 4's open question); ordered Mon Dec 14, arrives Thu Dec 17 to Wed Dec 23; $400 ($430 with tax)

- L5b ×1, $400.00: Scan controller card, RTC4 PCIe (drives XY2-100 heads natively)

**29. PartsSource**: card; ordered Mon Dec 14, arrives Thu Dec 17 to Wed Dec 30; $387 ($416 with tax)

- S18 ×1, $387.35: Non-sparking powder tools: scoop 3 x 8 in. and stiff spatula, aluminum bronze

**30. Local gas supplier**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Mon Dec 21; $100-300 ($322 with tax)

- G2 ×1, $100-300: Argon cylinder rental and first fill (UHP, size 300)

**31. AutomationDirect**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Mon Dec 21; $256-276 ($297 with tax)

- H5 ×1, $256-276: Second heater zone (plate and well block controlled apart): SOLO SL4848-VR-D …

**32. LulzBot**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Fri Dec 18; $120-180 ($193 with tax)

- H1 ×6, $120-180: Cartridge heaters, 24 V 50 W, Ø6 x 20 mm (Ø40 bed: 2 in the plate, 2-4 in the …

**33. Adafruit**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Mon Dec 21; $100-140 ($150 with tax)

- C2 ×1, $100-140: Raspberry Pi 5, SD card, Winford DIN plate and a DIN 5 V supply (the Pi I/O …

**34. Glove bag seller**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Wed Dec 23; $117-130 ($140 with tax)

- GB1 ×1, $117-130: Glove bag, 2 hands: Sigma-Aldrich AtmosBag Z530212 (39 x 48 x 15 in, 280 L …

**35. Mouser**: card; ordered Mon Dec 14, arrives Wed Dec 16 to Mon Dec 21; $114-129 ($139 with tax)

- C5b ×1, $114-129: Mean Well SDR-240-24 (24 V 10 A DIN) and a DDR-30G-12 converter

**36. Hopper bits seller**: card; ordered Mon Dec 14, arrives Thu Dec 17 to Wed Dec 30; $30-80 ($86 with tax)

- M3 ×1, $30-80: Moving hopper's bought parts: QFF-130DHVZ-12290 vibration motor, 4 x 3/32 in. …

**37. Tameson**: card; ordered Mon Dec 14, arrives Mon Dec 21 to Mon Dec 28; $20-61 ($66 with tax)

- M1e ×1, $20-61: Recoater chain cabling: right-angle M8 female cordset (PUR 4 x 0.25, 5 m, cut …

**38. Safety sign seller**: card; ordered Mon Dec 14, arrives Thu Dec 17 to Mon Dec 28; $20-60 ($64 with tax)

- S25 ×1, $20-60: Laser warning labels for the machine: Class 4 DANGER label and 'when open' …

**39. SendCutSend (made parts)**: card; ordered Mon Dec 14, arrives Thu Dec 17 to Fri Dec 18; $39 ($41 with tax)

- MK-08a ×1, $17.51: Hopper wall A (with both end walls) (flat: SendCutSend)
- MK-08b ×1, $16.32: Hopper wall B (with rivet flanges) (flat: SendCutSend)
- MK-08c ×1, $4.73: Cord clamp (flat: SendCutSend)

**40. Woodcraft**: card; ordered Mon Dec 14, arrives Mon Dec 14 to Thu Dec 17; $15-35 ($38 with tax)

- B8 ×1, $15-35: Threaded inserts for the maple top: E-Z Lok E-Z Knife 400-4 (1/4-20, brass …

**41. JLC3DP (made parts)**: card; ordered Mon Dec 14, arrives Tue Jan 5; $26 ($27 with tax)

- MK-11a ×1, $13.56: Slot nozzle 45 x 4 (Al 6061, SLM (JLC3DP) (cheapest of 5 offers))
- MK-11b ×1, $12.03: Exhaust collector (Al 6061, SLM (JLC3DP) (cheapest of 5 offers))

**42. McMaster**: card; ordered Mon Dec 21, arrives Tue Dec 22 to Wed Dec 23; $1,875-2,667 ($2,866 with tax)

- H3 ×1, $90-160: Thermocouples (type K, 3), IP68 cable glands (6), high-temperature wire
- G1 ×1, $334.00: Argon regulator / flowmeter (0-70 scfh)
- G3 ×1, $330-480: Solenoid valve, bulkheads, 1/4 in. tube and fittings, slot nozzle, exhaust …
- G4 ×1, $157-205: Exhaust HEPA housing and element
- G7 ×1, $527-577: 3 x 24 VDC NC solenoid valves (argon low flow in dwells, slow vent …
- G9 ×1, $80-190: Purge diffuser low on one wall and a vent with a ball valve through the top …
- G10d ×1, $7-11: FT-0's and FT-1V's panel inlet adapter: CGA 032 (5/8-18 female) x 1/4 FNPT …
- E6 ×1, $60-200: Door hold-down and relief: two toggle clamps on the box's front wall near the …
- E8 ×1, $15-40: Dump water-line glands: 2 x M25 x 1.5 IP68 nylon cable glands (13-18 mm …
- M4 ×1, $30-80: FT-0 spreader bar: 48 x 12 x 30 mm, ground edge, cut from 1/2 x 1-1/4 in. …
- B3 ×1, $15-30: Base-frame hold-downs: 6 x M6 x 60 SHCS up through the bench top, fender …
- B4 ×1, $40-80: Laser chocks: 6061 angle, 80 long, 2 mm off the chassis: 4 x 2 x 2 x 1/4 in. …
- B6 ×1, $100-140: Argon stand anchoring: 4 x Simpson Titen HD THD37400H (3/8 x 4 in., 3-1/4 in. …
- B7 ×1, $90-140: Bench floor anchors: 4 anchor clips (3 x 3 x 3/8 in. A36 angle, 2-1/2 in. …

**Made in the lab (no order)**

- MK-03s ×4: Macor standoffs (4) (hand: diamond saw, drill, lap (H4's Macor rod), 2.2 h)
- MK-17b ×1: FT-0 lead terminal bracket under the gland (bent sheet) (printed on the H2D (PC), 0.2 h)
- MK-18a ×1: Guide-laser target stand (printed on the H2D (PC), 0.3 h)

**Other purchases (in the all-in lines, not parts.csv)**

- Bambu Lab: 1 kg PC ($23.99-39.99) and 1 kg PETG Basic ($16.99), card
- Local gas supplier: 3-11 argon refills and cylinder rental, card, as needed
- Powder seller: 1 kg AlSi10Mg (hazmat freight), card
- Consumables (wipes, gloves, IPA, filters, spare seals), card, as needed

Cards: the orders above that go on a card come to $34,459-46,318 with tax, all in December. BYU's cards take $10,000 a month each ($20,000 on a department card; ../README.md's purchasing row), so December's orders need three department cards or five individual ones at the high end. The eBay purchases are on top.

<!-- END parts-by-vendor -->
