# The chiller for FT-1: a series loop on the 120 V / 20 A circuit (Dec 19)

> **Changed by the Dec 19 rubber-duck ([`rubber-duck-dec18.md`](../shop/rubber-duck-dec18.md) §5).** Boss Laser's shop
> lists no CW-5300: its $747 item is the CW-5200 110 V (SKU 400018), rated 1.43 kW (vendor, read Dec 19). The pick is
> Boss's CW-6000 ($1,395) if Boss confirms a 110 V DH or DI and Sterling accepts about $400 over the cap, else the
> CW-5200. Either way the booster stays, with its relief at 35 psi (2.4 bar), on loop R: the laser alone on the
> chiller line, the head on a needle-valved branch and the dump on tap water ([`layouts.py`](layouts.py)).

**Question (Sterling's follow-up of Dec 19, PR 294):** the chiller (L10) wasn't bought on Dec 18 and needs a fresh
pick. Find a 110-120 V, 60 Hz chiller of at least 1.5 kW (2.5 kW covers the dump too) that draws under 16 A, with a
pump that makes at least 2 bar at the loop's design flow, in US stock; or a CW-5200-class unit with an inline booster
pump that does the same, with its parts, cost, an interlock on low flow, and its materials checked against the laser's
water rules. Price a TEYU CWFL-500DN (110 V), and say whether a 220-240 V unit may run from the laser's 208 V circuit.
Recommend one, with price, in-hand date and its pump against the loop's pressure drop: the laser, then the head, then
the dump, in series.

Ruled out on Dec 18 (Sterling): the CW-6000DN (up to 16.3 A, and not in stock); Cloudray's CW-5300 110 V ($1,099, by
DHL from China for $1,091 more, plus duty); the US CW-5200s and CW-5300DHs on their own (OMTech $530, Boss $747, Amazon
and eBay), whose 10-16 m pumps make about 1.0-1.6 bar at zero flow.

Numbers come from [`series.py`](series.py) (`python series.py` rewrites the tables between the markers), which takes
the loads and hoses from [`cooling.py`](cooling.py). The search's reads are listed [below](#sources). Prices over
$1,000 are rounded to the nearest $500 in the text.

## The answer

- **Buy a CW-5300DH and put a stainless Procon booster pump behind it.** That means:
  - the S&A (TEYU) CW-5300DH, 110 V 60 Hz, from Boss Laser in US stock, $747 (Sterling's read of Dec 18);
  - a Procon 113A140F31BA 250 rotary-vane pump on a 1/4 hp 115 V motor;
  - a bronze relief valve set to 45 psi (3.1 bar) that returns the surplus to the chiller;
  - a 0.5 gpm flow switch in the laser's interlock;
  - a 3/8 in. needle valve across the scan head.

  **About $2,000 with fittings and freight ($1,731 in the plan)**, all in US stock, through ME Orders on Mon Jan 4.
- **What it gives:**
  - The CW-5300 is rated 2,130-2,400 W, against 1.2-1.9 kW of laser, head and pump, so it covers the 1.5 kW the laser
    needs and most of the 2.5 kW with the dump. During a power check the loop's water rides through the extra 0.4 kW
    for minutes.
  - It draws up to 15.2 A with the booster's motor (10.2 + 5.0 A), under the 16 A continuous a 20 A circuit allows.
  - The relief makes the booster a 3.1 bar source at any flow up to 8.8 L/min. With the head's bypass, the line runs at
    **about 4.2 L/min with 3.0 bar at the laser's inlet**, inside IPG's 3.5 L/min and 1.5-3.5 bar. If the estimated
    drops run 50 % high, it still makes 3.5 L/min. If the commissioning gauge reads low, the relief can go up to 3.3
    bar and still stay under IPG's 3.5.
  - Nothing in the line can see more than the relief's 3.1 bar: not the laser (3.5 bar), the head (4 bar) or the
    Kentek (50 psi, 3.4 bar).
- **No single 120 V chiller passed every test in this search.**
  - **Thermo's TSC16-AS-T1-B** is the best single unit: 1,550 W at 20 °C, and a T1 turbine pump giving 12.5 L/min at
    4.14 bar, with its own relief. But its price is by quote, its current isn't published, and 1,550 W is thin.
  - **McMaster's 3531K15** (Koolant Koolers JHI-500-M): 120 V, 15.5 A, 4 gpm at 50 psi. But it is rated 1,260 W at
    18 °C water in a 35 °C room, and its price and stock didn't load for the runner.
  - **TEYU's CW-5300DN** (4 bar pump, 7.5-14.9 A, 2.4 kW) has no confirmed US seller.
  - **The CW-5300DI** (2.5 bar pump) is $1,499 in "US stock", but arrives in 4-6 weeks, and its pump gives only about
    3.3 L/min on this line.
- **The CWFL-500DN fails on current:** up to 25.1 A (TEYU's page), so a 30 A circuit. The search found no US
  distributor listing it, so its price is by quote. I didn't ask for one: these runs don't contact vendors.
  [`../parts.csv`](../parts.csv) L10p1 carried $1,269-1,380 from earlier reads. Its 220 V sibling, the CWFL-500BN, is
  $1,380 plus $75 express at Sign-In Global, shipped from abroad.
- **A 220-240 V chiller on the laser's 208 V circuit: no**, for two reasons.
  - TEYU's manual sets its standard units' working voltage at 210-240 V ("110V model is 100~120V"). 208 V nominal is
    already under that, and more so under load. TEYU lists no 208 V model, only customized ones.
  - The laser's circuit is a dedicated 15 A two-pole one ([`../day0/cb154-facility.md`](../day0/cb154-facility.md)).
    The laser's 10 A plus a CWFL-500BN's 3.9-12 A is over the 12 A that NEC's 80 % rule allows for continuous load,
    and IPG wants the laser's circuit to itself.

  A 220-240 V chiller would need its own 208/240 V circuit and a buck-boost transformer to 230 V.

## When it's needed, and the latest order date

- **Needed:** at S2's full power into the dump, about Wed Jan 13 at the earliest; Fri Jan 15 is more likely
  ([`../shop/break-plan.md`](../shop/break-plan.md)). The laser fires only in the closed box at S2, so in hand by Mon
  Jan 11 leaves a day to build the booster's base, fill the loop and leak-test it.
- **Through ME Orders on Mon Jan 4** (the office's first ordering day after the break), placed Jan 4-5:
  - Boss Laser and the parts vendors ship in 0-1 days. In hand **about Jan 8-12** as parcels; the CW-5300 is about
    30 kg packed (estimate), under the 70 lb rule.
  - If Boss sends it as freight, it goes through the ELLB dock, two working days more: about Jan 12-14.
  - So Jan 4 works, with a day or two in hand.
- **The latest order date that keeps Jan 11: Mon Jan 4** through ME Orders if it ships as a parcel. Otherwise on the
  card by Tue Dec 29: shipped Dec 30, five business days of ground, then the dock's two days.

## The loop: laser, then head, then dump

One line from the chiller: the laser first, because it has the tightest window (21-25 °C and 1.5-3.5 bar at its
inlet); then the scan head; then the Kentek dump in the closed box. Then the flowmeter and its tee, and back. Every
element's drop at the design flow (4 L/min: IPG's 3.5 with margin):

<!-- BEGIN parts -->
| element | drop at 4 L/min, bar | with the head's bypass, bar | basis |
|---|---:|---:|---|
| Hose, chiller to the laser: 3/8 in. ID, 2.5 m | 0.05 | 0.05 | estimate: the bench's layout, two barbs and two bends |
| Laser, IPG YLR-400-SM-EOS (L1) | 1.57 | 1.57 | estimate (cooling.py DEVICES): IPG publishes 1.5-3.5 bar at the inlet and 3.5 L/min, not the unit's own drop |
| Hose, laser to the scan head: 3/8 in. ID, 2.0 m | 0.05 | 0.05 | estimate |
| The head's 6 mm tubes into its WATER push-ins, 2 x 0.3 m | 1.10 | 0.12 | estimate: Ø6 tube (the CAD), the push-in elbows and the step down from 3/8 in. |
| Scan head, SCANLAB hurrySCAN 25 (L3) | 0.06 | 0.01 | SCANLAB's datasheet: 'typical water requirements 5 l/min at dp < 0.1 bar' |
| Hose, head to the box's glands and the dump: 3/8 in. ID, 2.0 m, with a tee | 0.05 | 0.05 | estimate: the thermocouple tee, a 126HBL-6-4 barb, bends |
| The Kentek's 10 mm tubes and push-to-connects (MS10M-14N-B), 2 x 0.4 m | 0.15 | 0.15 | estimate: the tube's ID isn't published; 6.5 mm assumed |
| Beam dump, Kentek TRAP-IT ABD-2CNP (L9) | 0.60 | 0.60 | estimate: Kentek publishes the flow (3/4 gpm for 201-500 W) and 50 psi at most, not the drop |
| Flowmeter, Gems FT-110 173931, and the outlet tee | 0.19 | 0.19 | estimate: a 0.5-5 L/min turbine meter near the top of its range |
| Hose, back to the chiller: 3/8 in. ID, 3.0 m | 0.06 | 0.06 | estimate |
| **the whole line** | **3.90** | **2.85** | |
<!-- END parts -->

- **The head is the bottleneck.** Its WATER push-ins take a Ø6 mm tube (the CAD, from the listing photos). At 4 L/min
  that is about 5 m/s in a 4 mm bore, which costs about 1.1 bar over two short stubs. SCANLAB's "5 l/min at dp < 0.1
  bar" can't hold through 6 mm push-ins, so one of the two is wrong, and the bypass covers either case.
  - A 3/8 in. needle valve across the head lets it take about 1.2 L/min. That carries its 60-190 W with a rise of
    1-2.3 K, and the rest goes round.
  - Set the valve at commissioning: open it until the laser's inlet gauge reads about 3.0 bar at the relief's 3.1.
  - The head's outlet should stay within a few kelvin of its inlet.
- **The laser and the dump are estimates too.** IPG publishes the pressure at the laser's inlet (1.5-3.5 bar), not
  the unit's own drop. Kentek publishes flows (3/4 gpm for 201-500 W) and 50 psi at most, not its drop. So the line
  is drawn as estimated and with the estimated drops 1.5 times higher.

<!-- BEGIN curve -->
| flow, L/min | line as drawn, bar | as drawn, drops 1.5 x | with the head's bypass, bar | bypass, drops 1.5 x | laser's inlet, as drawn / bypass, bar | dump's inlet, bar |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 1.01 | 1.31 | 0.82 | 1.11 | 0.99 / 0.80 | 0.26 |
| 2.83 | 1.98 | 2.57 | 1.50 | 2.09 | 1.95 / 1.47 | 0.51 |
| 3 | 2.22 | 2.89 | 1.67 | 2.33 | 2.19 / 1.63 | 0.57 |
| 3.5 | 3.00 | 3.91 | 2.22 | 3.12 | 2.96 / 2.17 | 0.77 |
| 4 | 3.90 | 5.08 | 2.85 | 4.03 | 3.84 / 2.80 | 1.00 |
| 4.5 | 4.91 | 6.40 | 3.57 | 5.06 | 4.84 / 3.50 | 1.27 |
| 5 | 6.03 | 7.87 | 4.37 | 6.21 | 5.95 / 4.28 | 1.56 |
| 6 | 8.62 | 11.27 | 6.21 | 8.87 | 8.50 / 6.10 | 2.24 |
<!-- END curve -->

## The candidates against the line

A pump behind a relief valve holds the relief's pressure at any flow it can make, so its curve is flat at the setting.
The centrifugal pumps are drawn straight from shut-off to free flow, which is an estimate.

<!-- BEGIN candidates -->
| chiller (and pump) | pump at 4 L/min, bar | as drawn: runs at, L/min | with the head's bypass: runs at, L/min (laser's inlet, bar) | bypass, drops 1.5 x: runs at, L/min | meets the line? |
|---|---:|---:|---:|---:|---|
| **CW-5300DH + Procon booster** (relief set to 3.1 bar) | 3.10 | 3.6 | 4.2 (3.0) | 3.5 | yes |
| Thermo Scientific TSC16-AS-T1-B (T1 turbine, its relief set to 3.1 bar) | 3.10 | 3.6 | 4.2 (3.0) | 3.5 | yes |
| McMaster 3531K15 / Koolant Koolers JHI-500-M (4 gpm at 50 psi) | 3.45 | 3.8 | 4.4 (3.4) | 3.7 | yes |
| TEYU CW-5300DI alone (I pump: 25 m, 16 L/min) | 1.84 | 2.9 | 3.3 (1.9) | 2.8 | no; under 3.5 L/min if the drops run high |
| CW-5200 or CW-5300DH alone (H pump: 12 m, 13 L/min) | 0.82 | 2.0 | 2.2 (1.0) | 1.9 | no; under 3.5 L/min if the drops run high |
| TEYU CWFL-500DN (110 V; 45 m pump) | 3.84 | 4.0 | 4.6 (3.7) | 3.9 | no |
<!-- END candidates -->

## The booster, part by part

| part | what | price | stock (read Dec 19) |
|---|---|---:|---|
| S&A (TEYU) CW-5300DH, 110 V 60 Hz | 2,130-2,400 W; 0.5-10.2 A; H pump 12 m, 13 L/min | $747 | Boss Laser, US stock (Sterling, Dec 18) |
| Procon 113A140F31BA 250 | Series 3 stainless rotary-vane pump, 140 GPH, 3/8 NPT, clamp-on; 9.0 L/min at 3.45 bar, 8.9 at 6.89 bar | $182.99 | GovETS: "In Stock; Lead Time: Ships in 1 days" |
| Marathon 4725 (Procon 803) | 1/4 hp, 115 V, 48Y carbonator motor, 5.0 A | $214.95 | Electric Motor Warehouse: "ships same day" before 2 PM |
| Procon 1113 | V-band clamp, pump to motor | $2.05 | Fresh Water Systems (search snippet) |
| Aquatrol 55B-50 | adjustable relief valve, bronze, 316 stainless spring, 3/8 MNPT x 1/2 FNPT, 0-100 psi: set to 45 psi (3.1 bar), out to the chiller's return | $48.97 | Jahnda (no stock text) |
| Gems FS-380 168433 | flow switch, 0.5 gpm (1.9 L/min, ±20 %), 3/8 MNPT, SPST-NO: in series with the laser's hardware interlock (through a relay, the contacts are 20 VA) | about $210 (estimate: the 1.0 gpm 192564 is $209.14 at TEquipment) | RS and Zoro list it; US price not read |
| Fittings and hoses | a 100 mesh strainer before the pump, tees, adapters, a 0-60 psi gauge at the laser's inlet, the 3/8 in. needle valve across the head, about 20 ft of 3/8 in. Push-Lok and barbs from the chiller to the laser and head, the head's 6 mm push-to-connects | about $225 (estimate) | |
| Freight for the chiller | | about $100 (estimate) | |
| **all of it** | | **$1,731** | |

- **Why 0.5 gpm.** The line runs at about 4.2 L/min. The 1.0 gpm switch (3.0-4.5 L/min with its ±20 %) could fail to
  close at that flow, while the 0.5 gpm one closes reliably and opens on a pump stop or a blocked line. The chiller's
  own flow alarm watches the 9 L/min through the booster, not the line, so the line needs its own switch.
- **Materials against the laser's water rules.** IPG asks for tap or DI water ("tap or DI-water", the YLR-500-WC sheet);
  the plan fills with distilled water and a low-conductivity inhibitor ([`README.md`](README.md)).
  - The booster's wetted parts are a stainless body and rotor, carbon-graphite vanes, liner and bearings, and a nitrile
    seal with carbon and ceramic faces (Procon's catalog).
  - The relief is bronze with a 316 stainless spring; the flow switch is brass. The loop's tees and barbs are brass,
    and the push-to-connects are nickel-plated brass.
  - There is no aluminum in any of them. Grundfos's SCALA2 and Walrus's TQ boosters list aluminum, so they were passed
    over.
- **Plumbing.** The chiller's outlet feeds the booster through the strainer: Procon wants flooded suction and no more
  than two minutes dry. The relief tees off the booster's outlet and returns to the chiller's return line, and the
  laser's line leaves after the tee. Procon's own internal relief is for transient overpressure only, so the external
  one is required. The pump and motor stand on the chiller's base, beside it.
- **Heat and current.** The booster puts about 130 W of pump work into the water. The CW-5300DH's 10.2 A and the
  motor's 5.0 A together are 15.2 A at most on circuit C, under 16 A. The motor could take the machine's own 120 V
  circuit instead if that has room ([`../control/power-budget.csv`](../control/power-budget.csv)).

## Sources

The search of Dec 19 (00:27-00:41 UTC) read maker pages, spec sheets and seller listings where the runner was let in.
Fisher, eBay, Zoro, Amazon, Koolance and Ideal Vacuum refused it, and McMaster's prices load by script; their figures
here are search snippets and are marked so.

- TEYU: [CW-5300 spec table](https://www.teyuchiller.com/air-cooled-process-chiller-cw-5300-for-co2-laser-source_cl4)
  (2,400 W, DH 0.5-10.2 A, DN 7.5-14.9 A); [CWFL-500 spec table](https://www.teyuchiller.com/dual-channel-closed-loop-chiller-system-cwfl-500-for-fiber-laser_fl3)
  (DN 8.8-25.1 A, 45 m pump); [the CWFL manual's voltage line](https://www.manualslib.com/manual/3005921/SAnda-Cwfl-500.html?page=9)
  ("the normal working voltage of our company's standard products is 210~240V (110V model is 100~120V)"); the older
  [CW-5300 manual](https://www.manualslib.com/manual/2550764/SAnda-Cw-5300.html?page=23) (2,130 W; H pump 12 m, 13 L/min).
- Thermo Scientific [TSC16-AS-T1-B](https://www.thermofisher.com/order/catalog/product/TSC16-AS-T1-B): 1,550 W at
  20 °C; T1 pump 12.5 L/min at 4.14 bar; "Request A Quote".
- McMaster [3531K15](https://www.mcmaster.com/3531K15/): 120 V, 15.5 A, 4 gpm at 50 psi, 4,300 Btu/hr at 65 °F liquid
  and 95 °F room.
- Sign-In Global: [CW-5300DI in US stock](https://www.sign-in-global.com/products/21548/s), $1,499.00, "Arrival in 4-6
  weeks"; [CWFL-500BN](https://www.sign-in-global.com/products/26126/s), $1,380.00, express to the US $75.00.
- The booster: [Procon 113A140F31BA 250 at GovETS](https://www.govets.com/procon-510-g2188453.html);
  [Marathon 4725](https://electricmotorwarehouse.com/4725-marathon-1-4-hp-carbonator-pump-motor-1800-1500-rpm-115v-48y-odp-frame-resilient-base/);
  [Aquatrol 55B-50](https://jahnda.com/products/adjustable-relief-valve-3-8x1-2-in-50psi);
  [Gems FS-380 192564](https://www.tequipment.net/GEMS-Sensors/192564/General-Accessories/) (the 1.0 gpm unit's price);
  [Gems FS-380 168433, 0.5 gpm](https://zoro.com/gems-sensors-38-mnpt-spst-no-liquid-flow-switch-05-gpm-fs-380-168433/i/G2747394)
  (Zoro, search listing); Procon's catalog (Series 1-3 capacity table and wetted materials).
