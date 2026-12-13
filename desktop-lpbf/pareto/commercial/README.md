# Buy instead of build: commercial, used and kit LPBF machines on the desktop-LPBF Pareto front

For [issue #393](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/393), from the planning run on
[PR #294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7644324606), 2026-12-12.
Sterling's objectives, in order: safe operation (never traded), a real part (sub-size ASTM E8 bars if possible),
first print within 3 weeks (6 at most, holidays not counted), and under $35,000 all-in. This folder asks whether
buying a machine (new, used, a kit or a crowdfunded one) beats assembling FT-1 on those terms.

Every row is in [`options.csv`](options.csv) (`area = commercial`, the shared Pareto format). The table of all 50
machine options is [`out/summary.md`](out/summary.md), and every cost line and time step is in
[`out/breakdown.csv`](out/breakdown.csv). This folder's all-in figures are rounded to $500 in prose (exact figures are in the CSVs); listing prices and
constants are given as published.

![All-in cost against weeks to first print](out/front.png)

## Answer first

1. **Nothing you can buy meets both thresholds.**
   - **Under $35,000 all-in** there are only the SnowPod ($17,500 expected), the Metal 1.0 kit ($23,000) and the
     Scrap 1 kit ($26,000). None ships soon, and none documents a laser class or a chamber O₂ sensor:
     - **Metal 1.0:** its Kickstarter closed in April 2026. Its maker says 2026 production is sold out and
       [takes reservations](https://www.metal-base.com/priority-reservation-the-metal-1-0) for a Q1/Q2 2027 batch
       at €8,500, with a €250 refundable deposit. The kit is assembled by the buyer, unless "Full assembly & tested"
       (€3,000) is added. At this run's 7–28 weeks to ship, first print is 29.2 weeks out (12.8–58.0). But its 60 W
       blue diode is far below the 200–300 W the process run uses for AlSi10Mg, and its maker lists 316L, Inconel
       718 and bronze, not aluminum. Its bars are a count of what fits, not a process.
     - **Scrap 1:** its roadmap says a June 2027 launch, so first print is 39.7 weeks out (26–34 weeks to ship
       assumed).
     - **SnowPod:** its campaign estimates delivery from July 2027
       ([All3DP](https://all3dp.com/4/snowx-snowpod-desktop-metal-3d-printer-hits-kickstarter-at-5299-316l-steel-prints-for-cents-on-the-dollar/)),
       so first print is 47.3 weeks out (28–52 weeks to ship assumed).

     Each lead time gets 2 weeks added at its high end, as every lead time here does.
   - **Within 6 weeks**, nothing qualifies at expected values. The fastest machines take about 12 weeks. Low ends
     get under 6 weeks only for AO Metal's A30, if one ships from stock (3.9 weeks; it makes no E8 bar), for the new
     machines sold in the US whose makers publish no lead time (4.6 weeks, from
     an assumed 1-week lead; the imported FastForm X1, Lasefinity FusionX and metalONE and the EOS-refurbished
     M 100 start at 6.1) and
     for three used US units (5.5–5.8 weeks: the Mlab 200R, the DMP Dental 100 and the ProX DMP 200).
2. **Assembling FT-1 with a used laser is sooner than every machine you can buy, at expected values and the lead
   times assumed here, and costs about the same as the closest of them.** The optimizer's last run (`65c242a`,
   12:00 UTC, gate 1.14, reading this folder at `396b98e`) also evaluates each FT-1 design with the field
   evaluation after assembly, this folder's basis. Its expected figures are the same as in its 09:49 run
   (`d3ec915`):

   | FT-1's laser | The knee (Ø40 bed, smaller bars) | FT-1T3 (first sub-size E8 bars) |
   |---|---|---|
   | L1, the used 400 W YLR-400-SM in FT-1's parts list | $64,500 and 8.2 weeks (5.1–19.1) | $73,000 and 8.7 weeks (5.4–19.8) |
   | A used 120 V YLR-300-AC (L1v2) | $66,000 and 8.5 weeks | $74,500 and 8.9 weeks |
   | A new 120 V YLR-300-AC (L1v1) | $80,000 and 18.5 weeks | $88,500 and 19.0 weeks |

   - L1 was still in stock at its seller's own store on Dec 11. It needs a two-pole 208/240 V circuit and a
     chiller. Issue #393 asks this study to assume the 120 V YLR-300-AC on an existing circuit. A bought machine
     brings its own laser, so that choice changes only FT-1's figures; the table gives the optimizer's figures for
     each laser, all on its circuit plan C.
   - The fastest machines you can buy (eight new ones, the three Mastrex machines among them) take 12 weeks at
     expected values, and the XM200G, the only one that passes the gate today, 19.4. With a new YLR-300-AC, 31 of
     the 39 machines (by air, where both are costed) would print before FT-1's knee and 35 before FT-1T3, if their
     makers' Class 1 documents are read and accepted.
   - Only the Scrap 1, the SnowPod, the Metal 1.0, the FastForm X1 ($58,500), the MX100 ($61,500) and the Matrix SLM
     120D ($64,000) cost less than the knee; Lasefinity's FusionX costs about the same ($65,000, $250 more). Of the
     machines that cost less than FT-1T3, those that make E8 bars flat are the Metal 1.0 and the Scrap 1 (29.2 and
     39.7 weeks out; the Metal 1.0 with a 60 W diode), the FusionX (13.9 weeks; the maker's list price), the Matrix
     SLM 120D (15.9 weeks; an Alibaba listing) and the Turkish Mlab by ocean ($69,000, 18.6 weeks; it may be gone).
     The X1, the MX100 and the SnowPod fit a bar only tilted. The MX120 and the MX100 PRO cost about the same as
     FT-1T3 ($73,000) and take 12 weeks. The optimizer's 12:00 run read every row as it stands here and put neither
     the FusionX nor the A30 on its fronts.
   - With the field evaluation booked ahead, the optimizer gives FT-1 with L1 5.7 weeks (knee) and 6.2 weeks
     (FT-1T3). No bought machine is on its strict front: the XM200G passes the gate but, at $143,500 and 16.9 weeks,
     is dominated. If the makers' Class 1 reports are read, its front adds only the Scrap 1, the SnowPod and the
     Metal 1.0. In its 09:19 run (`6069ad8`) that front also had the MX100 PRO ($82,500, 9.5 weeks), the Matrix SLM
     120D, the ProX DMP 320 and the ZRapid iSLM160; assembled designs now dominate them, such as a T3 design with the
     better gas case, built outside BYU ($71,000, 8.9 weeks, function 0.96). 41 of its 42 front designs use L1, and
     all 42 use circuit plan C, which needs Facilities to confirm that 1PA-3,5 and 1PA-12 are free.
3. **The closest bought machine is the Mastrex MX120:** about **$73,000 all-in** ($63,000–93,000) and
   **12 weeks** (4.6–30.6).
   - It prints 3 of FT-1T3's 104 × 13 × 11 mm blanks flat, or 4 near-net bars a build.
   - The MX100 PRO (500 W, 100 × 100 mm) costs and performs about the same.
   - The MX100 is the cheapest machine sold in the US that arrives working, at about **$61,500** ($51,500–80,500).
     Its Ø100 × 80 mm build fits an E8 bar only tilted 22°.
   - FastForm's DeskFab X1 (China, the same Ø100 × 80 mm, 300 W class, imported direct) comes to about **$58,500**
     ($31,000–105,000). That holds only if the maker's price claims, as
     [3DPrint.com](https://3dprint.com/320049/push-button-metal-fastform-sells-1000-lpbf-machines/) reported them,
     are right: "starts at $14,000" for the X1, and "the printer starts at $25,000". The article's author doubts both.
     The maker lists no aluminum, and no US office or distributor was found.
   - **Lasefinity's FusionX FX-500** (Sheffield, UK; 500 W, 100 × 100 × 80 mm, O₂ below 500 ppm in N₂ or Ar) lists
     at £24,999 on [the maker's page](https://www.lasefinity.com/fusionx), with commissioning and installation
     support, training, a 12-month warranty and its software included. Imported by air it comes to about
     **$65,000** ($50,500–92,500) and **13.9 weeks** (6.1–34.3), with 2 E8 blanks flat or 4 near-net bars a build.
     - It is the cheapest new machine that arrives working, at a maker's published price, that makes E8 bars flat,
       and it is on this area's front if documented. Against the MX120 it costs about $8,500 less and takes about
       2 weeks longer.
     - It publishes no supply, laser class, interlock or lead time ("enquire to order"). Its maker lists stainless
       steel, titanium, superalloys and high-entropy alloys, not aluminum. It launched in June 2026
       ([TCT](https://www.tctmagazine.com/lasefinity-fusionx-compact-desktop-metal-3d-printer-launches-at-tct-3sixty/)),
       so it has no track record, and no US office or distributor was found. The Lasefinity questions below cover
       these.
   - **AO Metal's A30** (Additive Plus, Gardena CA; 200 W, $59,000 list,
     [data sheet](https://aometal.com/wp-content/uploads/2026/11/AO-Metal-A30-datasheet-2026-v4.pdf)) is the only
     machine here that runs on an ordinary 120 V 20 A circuit (NEMA 5-20, like 1PA-12), and its maker lists
     aluminum among the alloys proven on it. But its Ø30 × 60 mm build makes no E8 bar, only small coupons, and it
     comes to about **$83,500** ($72,500–103,500) and **14.9 weeks** (3.9 if one ships from stock; otherwise built to
     order in 8–14 weeks). So it is off the front. The larger A100 (Ø100 × 100 mm, from $99,000) is in the checked
     list.
   - All three Mastrex figures depend on two things Mastrex hasn't published:
     - a lead time: 1 to 10 weeks is assumed;
     - Class 1 documents: see the next point.
   - No aluminum process was found for any Mastrex machine: the literature check found no AlSi10Mg parameters or
     paper. Seller question 9 asks for them.
4. **The safety gate passes only the Xact Metal XM200G on what its maker publishes.** It is
   [`gate.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/pareto-safety-20261212/desktop-lpbf/pareto/safety/gate.py)
   1.15 (commit `c261bff`), run through its `bought_machine()` template.
   - **XM200G:** its sheet says "Class 1 laser product". It costs about $134,500 ($114,500–170,000) and takes
     19.4 weeks, because it ships in 11–12 weeks.
   - **Every other machine fails three rules until its seller documents three things** (kits and crowdfunded
     machines fail a fourth, GAS-06, for the O₂ sensor):

     | Rule | What the seller must document |
     |---|---|
     | LAS-02/03 | Class 1 at its own laser power (the 21 CFR 1040.10 report or CDRH accession number) |
     | LAS-07 | The interlock's Performance Level, d or better |
     | LAS-03, LAS-13 | The viewing window's OD at 1064–1070 nm |

     With those documents each machine passes. Kits and crowdfunded machines also need a ppm-range chamber O₂
     sensor that stops the laser.
   - The literature check (Edison) found no NRTL listing and no CDRH accession number for any of these machines. It
     reports Class 1 statements in the big makers' literature, but only from reviews, so they aren't credited here.
   - **Field evaluation:** no UL 2011 listing was found for any compact machine, so every one is costed with the
     IFC 2024 §319.3.2 field evaluation after installation, just as FT-1 is. Edison expected UL listings for some
     US configurations of Xact Metal's and 3D Systems' machines, but it cited reviews, not maker documents, and
     confirmed no listing file. Four NRTLs' public directories, searched here, have none either:
     - TÜV Rheinland's Certipedia has no certificate for Xact Metal or Mastrex;
     - CSA Group's product listing has no record for Xact Metal, Mastrex, 3D Systems, FastForm or Sisma;
     - Intertek's ETL Listed directory, searched for all 25 makers and for the models, lists no machine costed here.
       It does list Concept Laser's M2 Cusing (a 250 mm production machine, not the Mlab) and TRUMPF's lasers,
       laser cutters and punches (no TruPrint) to UL 2011, and other kinds of 3D printer (Markforged's and
       Flashforge's to UL 2011);
     - UL Product iQ's abridged search (the full site needs an account) has no machine record for any of these
       makers. It shows EOS and 3D Systems only for additive-manufacturing plastics, and DMG MORI only for control
       panels.

     Xact question 3 asks for the listing mark. The gate adds 5 weeks (2.5–14) after installation for the field
     evaluation and the inspection.
5. **A used machine costs $53,500 to $96,500 more than its asking price by the time it prints** (expected
   values). The rest of the cost is import duty, freight, rigging, a recommissioning visit, a software license
   transfer, the lab's safety items and contingency, all estimates.
   - **The cheapest is a 2013 Mlab cusing (100 W) in Turkey, at €14,500:** about **$69,000 by ocean (18.6 weeks) or
     $73,000 by air (14.3 weeks)**. Its seller says it works, with "some problem at protective glass", and it stands
     unplugged. The listing dates from 2023 and its availability was last confirmed on Feb 2, 2026, so it may be
     gone. By air it was on this area's front if documented, by $220 against the MX120, until the FusionX row was
     added: the FusionX costs about $8,000 less and prints 0.4 weeks sooner, so neither of its rows is on the front
     now.
   - The next four priced compact units on single-phase power come to **$101,000–147,000 all-in** and first print
     at **13.4–17.6 weeks**:
     - Mlab 100R, Czech Republic: €40,000 fixed.
     - EOS M 100 Dental, Bosnia: €45,000 or near offer.
     - TruPrint 1000, Romania: €75,000 or near offer.
     - Mlab 200R, Maryland: $44,000, sold untested.
   - The SLM 125 HL in Germany (€51,000 or near offer, 400 V) comes to $130,000 by ocean or $134,000 by air. The
     ProX DMP 100 in Wales (listed at £75,000) comes to $182,000–190,500 and 14.3–18.6 weeks. A 2014 ProX 100
     V2 in Istanbul (price on request; dismantled, and not yet recommissioned) comes to about $116,000 by ocean or
     $125,000 by air on this run's price band.
   - US units are in hand soonest (29–33 days), but most US listings give no price.

   Seller and its marketplace record, service, software and aluminum for each listing are in
   [`out/used.md`](out/used.md):
   - **Aluminum:** published AlSi10Mg work was found only for the Mlab cusing R and 200R, the EOSINT M 270/M 280
     family and the EOS M 100 ([Martucci et al. 2021](https://doi.org/10.3390/ma14185171),
     [Aktürk et al. 2021](https://doi.org/10.1016/j.jmrt.2021.11.062),
     [Khorasani et al. 2020](https://doi.org/10.1007/s00170-020-05361-3); all as cited by Edison, not read here).
     Aluminum isn't confirmed on 3D Systems' compact DMP machines (the DMP Dental 100 and the ProX DMP 100): a
     2021 review's material list for the DMP Flex 100 has none. The Turkish Mlab's listing doesn't say whether this
     2013 unit is the R version, the one the published work used.
   - **Service:** EOS phases out M 100 support in September 2027 (EOS Store), about six months after an M 100 bought
     now would first print. Maker support for the ORLAS CREATOR is unclear (Edison). A US M 270 was replaced "to
     maintain compatibility with EOS service program requirements", so EOS may not service it. The Istanbul ProX
     100's listing says 3D Systems confirms spare parts and on-site service for it.
   - **Software and inspection:** makers usually inspect a resold machine for a fee before they service it, and
     software licenses follow the serial number (Edison's summary of industry practice, without sources). Only the
     EOS-refurbished M 100 says its software is included and current, and only the Istanbul ProX 100 says its
     licenses remain active.
   - **Sellers:** each seller's record was read off its marketplace listing. These are the marketplaces' own counts,
     not independent reviews.
     - Ratings were shown for only two sellers. BPAI (the Mlab 200R, Baltimore) has 4.5 stars from 2 reviews on
       Machinio, and GINDUMAC (the 2016 TruPrint 1000 in Serbia) has 4.33 stars from 3 reviews and Machinio's
       "Trusted Seller" badge.
     - The US dealers selling the M 270, DMP Dental 100 and ProX DMP 200 have listed on MachineTools.com for almost
       22 years. The ProX DMP 320's seller has listed there for over 1 year.
     - Two European sellers joined Machineseeker in 2026: the Mlab 100R's (which says the maker authorizes it) and
       the Romanian TruPrint 1000's. The Borken dealer (M 270, LASERTEC 30) has been registered since 2012 and has
       644 listings.
     - The two Turkish listings on Exapro show no seller record.
     - Three listings may be stale: the Turkish Mlab (listed in 2023, availability last confirmed Feb 2, 2026), the
       Banja Luka M 100 dental (last updated in May 2026) and the Dutch M 100 refurbisher's (April 2026). The first
       question for used sellers asks whether the machine is still for sale.
     - The Dutch M 100 refurbisher includes transport and installation.
6. **The partial buy that matters is a used laser.**
   - FT-1's bill of materials already takes its scan head, lens and scan card from used resale listings
     (`fast-track/parts.csv` L3, L4 and L5b: a hurrySCAN 25, a LINOS f-theta lens and an RTC4, about $1,700–2,300
     together; the lens only if the head's own objective has the wrong focal length).
   - Its laser, L1 (a used 400 W YLR-400-SM, $2,099.99 at its seller's own store on Dec 11), needs a two-pole
     208/240 V circuit and a chiller. The 120 V YLR-300-AC the issue asks this study to assume is the alternative:
     a used one (from an eBay seller in Seoul, about $4,300–4,900 delivered, sold as-is) puts FT-1's first print at
     8.5 weeks (knee) or 8.9 (FT-1T3), and a new one at 18.5 or 19.0, with the field evaluation after assembly
     (`65c242a`; point 2).
   - A donor machine (the untested Mlab 200R) costs about $60,000 stripped. That is more than lean FT-1's whole
     bought-part list ($28,500 expected), and it arrives after FT-1's first made parts.
   - A new 500 W source turned up: Lasefinity's LaseX1, £3,999 early-bird and shown in stock (220 V AC, 1.5 kW;
     RS232 or analog control, modulation to 5 kHz; QBH fiber). It is listed under partial buys below for the
     process run's laser options; it isn't costed here.
   - No used research LPBF frame was found, in the marketplaces or in four web searches by this run's retry.
7. **CB 154 limits the choice:**
   - **Mastrex:** it asks for a dedicated 120 V 35 A circuit, which the room doesn't have. Facilities would add a
     hardwired one with a lockable disconnect, which gate 1.9 asks of a hardwired machine (estimate: about $3,000
     and 4 weeks).
   - **The XM200G, the ORLAS and AO Metal's A30:** they can use 1PA-12 (120 V 20 A) if the MX120 isn't coming.
   - **The 230 V European machines:** they need 1PA-3,5, if it is free and they run at 208 V. That includes the
     British FusionX, whose supply isn't published (its maker's LaseX1 500 W source takes 220 V).
   - **The 400 V three-phase machines** (M 270, M 280, SLM 125/280, ProX DMP 320, LASERTEC 30 SLM) need a new
     feed and transformer, about $20,000 expected. Those with published or estimated sizes are wider than a 36 in.
     door.
   - **Weight:** every machine over 300 kg is heavier than the atomizer and needs the floor's rating. That includes
     the XM200G (380 kg), the EOS M 100 (about 575 kg), the TruPrint 1000 (705 kg) and the Mlab (700 kg).

**Could a bought machine beat FT-1T3 on time?** The MX120 and the MX100 PRO are the closest (the same price and
weeks; the table uses the MX120). The table below changes one assumption at a time
([`out/whatif.md`](out/whatif.md)); every case assumes Mastrex sends the Class 1 documents. FT-1T3 is the
optimizer's fastest design assembled at BYU that makes E8 bars (its pick at `d3ec915`, on its basis with the field
evaluation booked ahead: first coupons on the Ø40 bed, then the T3 bed, as the fast track plans): about $73,000 and
8.7 weeks with FT-1's used 400 W laser (L1) and the field evaluation after assembly, or 6.2 weeks if it is booked
ahead. Since `a7e5372` the optimizer picks the same design with the g4b frame instead (function 0.94 against 0.90),
about $500 dearer in the same weeks.
The Matrix SLM 120D costs about $9,000 less than FT-1T3 but takes 7.2 weeks longer.

| MX120 case | All-in, expected | First print, weeks (low / exp / high) | Against FT-1T3 |
|---|---|---|---|
| Base: lead time 1 / 4 / 10 weeks assumed, a new 35 A circuit, field evaluation booked after installation | $73,000 | 4.6 / 12.0 / 30.6 | the same cost, 3.3 weeks later |
| In stock in the US, shipping within a week | $73,000 | 4.6 / 9.7 / 24.1 | the same cost, 1.0 weeks later |
| Lead time 8–12 weeks, like the XM200G's | $73,000 | 11.2 / 17.9 / 34.6 | the same cost, 9.2 weeks later |
| Runs on 1PA-12 (120 V 20 A), if Mastrex allows it | $71,500 | 4.6 / 12.0 / 30.6 | $1,500 less, 3.3 weeks later |
| Field evaluation booked during procurement (against FT-1T3 also booked ahead) | $73,000 | 3.1 / 9.5 / 24.6 | the same cost, 3.3 weeks later |
| In stock, on 1PA-12, field evaluation booked ahead (both) | $71,500 | 2.4 / 6.4 / 18.1 | $1,500 less, 0.2 weeks later |
| A 10 % education discount | $67,500 | 4.6 / 12.0 / 30.6 | $5,500 less, 3.3 weeks later |

So a bought MX120 doesn't beat FT-1T3 with L1 on time in any case here. At best (a US unit with its documents
ready, on 1PA-12, with the field evaluation booked ahead) it ties within a few days, costs about $1,500 less and
saves the BYU assembly and commissioning that FT-1 needs. With a used YLR-300-AC, FT-1T3 takes 8.9 weeks either way,
so that best case is 2.5 weeks sooner than FT-1T3 and the in-stock case 0.8 weeks later. With a new YLR-300-AC
(19.0 weeks), every MX120 case is sooner. The first questions for Mastrex below settle those cases.

## The front within this area

The front is the set of options that are non-dominated on expected all-in cost, expected weeks to first print and
whether the machine makes E8 bars. In `options.csv` it is `on_front` / `on_front_if_documented` in
`function_metrics`. The optimizer combines it with the other areas.

The optimizer's run at `c204d4e` read this folder's first `options.csv` (`f57fc92`). That file marked 21 used and
refurbished rows (15 listings) Class 1 without a source, and four of them reached the optimizer's front: the ProX DMP 200,
the Mlab 200R, the SLM 125 HL and the ProX DMP 320. As documented, each fails the gate (LAS-03, LAS-07, LAS-13)
until its seller sends the Class 1 report. The optimizer's runs at `00bcc3e`, `2b03991`, `6069ad8`, `d3ec915`,
`a7e5372`, `a76ab84` and `65c242a` read this folder after the fix (at `16038c8`, `a6ae5ae`, `e8f6c1b`, `7f936ef`,
`f4e750c`, `8765f8e` and `396b98e`), and all seven left its strict front. In the last six, no bought machine is on
it: the XM200G passes the gate but is dominated.

Two more things about how the optimizer reads this folder:
- Its `siblings.py` reads `e8_subsize = "upright"` (the ORLAS and the Fusion S, which fit near-net bars only
  upright) as cubes.
- It doesn't skip the partial-buy row `P-DONOR-MLAB200R-US`, which is parts for FT-1, not a machine. At
  `2b03991` it read that row as a bought machine ($69,000 and 22.5 weeks, passing the gate only if documented);
  it isn't on the optimizer's front.

| Option | All-in, expected (low–high) | First print, weeks (low–high) | E8 bars a build (blanks / near-net / upright) | Safety gate | On the front |
|---|---|---|---|---|---|
| `N-XM200G` Xact Metal XM200G, 1 × 200 W, 150³ mm | $134,500 ($114,500–170,000) | 19.4 (14.2–34.6) | 9 / 11 / 176 | passes | yes (the only pass) |
| `N-MX120` Mastrex MX120, 300 W, Ø120 × 100 mm | $73,000 ($63,000–93,000) | 12.0 (4.6–30.6) | 3 / 4 / 0 | passes once documented | if documented |
| `N-MX100PRO` Mastrex MX100 PRO, 500 W, 100 × 100 × 80 mm | $73,000 ($63,000–93,000) | 12.0 (4.6–30.6) | 2 / 4 / 0 | passes once documented | if documented |
| `N-MX100` Mastrex MX100, 300 W, Ø100 × 80 mm | $61,500 ($51,500–80,500) | 12.0 (4.6–30.6) | tilted 22° only | passes once documented | if documented |
| `N-MATRIX-SLM120D` Matrix 'SLM 120D', 500 W, Ø120 × 80 mm (China, Alibaba) | $64,000 ($50,500–90,500) | 15.9 (9.9–33.3) | 3 / 4 / 0 | passes once documented | if documented |
| `N-FUSIONX` Lasefinity FusionX FX-500, 500 W, 100 × 100 × 80 mm (UK, £24,999 list, by air) | $65,000 ($50,500–92,500) | 13.9 (6.1–34.3) | 2 / 4 / 0 | passes once documented | if documented |
| `N-FASTFORM-X1` FastForm DeskFab X1, 300 W, Ø100 × 80 mm (China, direct import; price claimed in press) | $58,500 ($31,000–105,000) | 13.9 (6.1–34.3) | tilted 22° only | passes once documented | if documented |
| `K-METAL1` Metal 1.0 kit (Q1/Q2 2027 batch, €8,500), 60 W 445 nm diode, 128 × 100 × 150 mm; no aluminum listed | $23,000 ($18,500–35,500) | 29.2 (12.8–58.0) | 6 / 7 / 99 (geometry only) | passes once documented, with an O₂ sensor | if documented |
| `K-SNOWPOD` SnowPod (Kickstarter), 200 W, 80 × 80 × 100 mm | $17,500 ($12,000–30,000) | 47.3 (30.9–74.6) | tilted 17° only | passes once documented, with an O₂ sensor | if documented |
| *Reference: FT-1 assembled with the used 400 W laser (L1), the optimizer's knee (`65c242a`)* | *$64,500 ($49,500–94,500)* | *8.2 (5.1–19.1)* | *Ø40 bed: smaller bars* | *passes* | *(other areas)* |
| *Reference: FT-1T3 with L1, the optimizer's fastest E8 design (`d3ec915`; the same figures at `65c242a`)* | *$73,000 ($56,000–104,500)* | *8.7 (5.4–19.8)* | *3 blanks (T3 bed)* | *passes* | *(other areas)* |

The cheapest machines off the front, under $120,000 expected (all 50 options are in [`out/summary.md`](out/summary.md)):

| Option | All-in, expected (low–high) | First print, weeks | E8 bars a build | Machine in hand |
|---|---|---|---|---|
| `K-SCRAP1` Scrap 1 kit (US), 200 W, 100³ mm. The Metal 1.0 now costs less, prints sooner and fits more bars, but with a 60 W diode | $26,000 ($22,500–37,500) | 39.7 | 2 / 4 / 0 | 226 days |
| `U-MLAB-TR` Concept Laser Mlab cusing, 100 W, 90 × 90 × 80 mm (2013, Turkey, €14,500; may be gone; ocean / air). The FusionX dominates it both ways; by air it was on the front until the FusionX was added | $69,000 / $73,000 | 18.6 / 14.3 | 1 / 2 / 0 | 70 / 40 days |
| `N-AO-A30` AO Metal A30-200 (US), 200 W, Ø30 × 60 mm, $59,000 list, 120 V 20 A | $83,500 ($72,500–103,500) | 14.9 | none (small coupons only) | 65 days |
| `N-RITON-MLAB` Riton MLAB (China), 250 W, Ø100 × 80 mm, $65,000 list from a US dental dealer | $91,500 ($79,500–113,500) | 12.0 | tilted 22° | 44 days |
| `U-MLAB100R-CZ` Mlab 100R 2021, 800 h, €40,000 fixed (ocean / air) | $101,000 / $105,000 | 17.6 / 13.4 | 1 / 2 / 0 | 70 / 40 days |
| `U-ORLAS-DE` ORLAS CREATOR 2018, price on request (ocean / air) | $102,000 / $106,000 | 19.1 / 14.9 | upright only (0 / 0 / 48) | 74 / 44 days |
| `U-DMPD100-US` 3D Systems DMP Dental 100 2018, US, price on request | $102,000 ($49,500–184,500) | 13.4 | 2 / 4 / 0 | 33 days |
| `U-EOSM100D-BA` EOS M 100 Dental 2016, €45,000 or near offer (ocean / air) | $102,500 / $106,500 | 17.6 / 13.4 | tilted 22° | 70 / 40 days |
| `U-MLAB200R-US` Mlab cusing 200R, Baltimore, $44,000, sold untested | $106,000 ($74,000–166,000) | 13.7 | 2 / 4 / 0 | 29 days |
| `U-TP1000-RS` TruPrint 1000 2016, 8,000 h, Serbia, price on request (ocean / air) | $114,500 / $118,500 | 19.1 / 14.9 | tilted 25° | 74 / 44 days |
| `U-PROX100-TR` ProX 100 V2 2014, Istanbul, price on request, untested since dismantling (ocean / air) | $116,000 / $125,000 | 20.1 / 15.9 | 2 / 4 / 0 | 74 / 44 days |
| `U-EOSM270-US` EOSINT M 270 2007, US, price on request (250 mm, 400 V) | $116,500 ($62,000–197,500) | 17.6 | 15 / 19 / 513 | 33 days |

The Romanian TruPrint 1000 (€75,000, $143,500), the US-sold Sisma MYSINT100 ($146,000) and the maker-refurbished
EOS M 100 ($147,500) cost more.

## How the safety gate is applied

`commercial.py` loads the safety run's `gate.py`. It takes `../safety/gate.py` once the branches merge, and until
then the safety branch's file at commit `c261bff` (gate 1.15), read with `git show`. Gates 1.8 and 1.9 each
tightened a rule that the Mastrex's hardwired 35 A circuit has to meet: 1.8's ELE-01 asks each circuit for its
receptacle rating or `hardwired`, and 1.9's ELE-05 asks a hardwired machine for a lockable disconnect (a breaker
that takes a lock counts, OSHA 1910.147(b)); 1.10's `bought_machine()` adds that disconnect itself. With both
declared, every verdict, cost and week is the same as under 1.10 to 1.6. Gates 1.11 to 1.15 change none of them
either. 1.12 and 1.14 credit a non-reactive powder only by a closed list of names, and every machine here is gated
on the template's AlSi10Mg, which is reactive. 1.13 rates panels and windows with EN 12254's beam-size factor, and
1.15 makes a design that restates a panel's rating restate its test beam too. For each machine it runs
`gate.bought_machine()` twice:

- **As documented.** `class1_certified` is true only where the maker's own sheet says Class 1. That was read for the
  XM200G only. A first pass here had also marked the used EOS, Concept Laser, 3D Systems, TRUMPF, SLM, Renishaw and DMG
  MORI machines Class 1 without a source; those entries are now "not read: ask the seller".
  - A commercial machine gets the template's default credit for its own chamber O₂ sensor.
  - A kit or crowdfunded machine gets that credit only if an O₂ figure is published.
- **If documented.** `class1_certified` and the O₂ sensor are true. This is the verdict once the seller answers the
  first three questions below.

Both runs use the CB 154 circuit each machine would land on (`gate_circuits()`), no UL 2011 listing, and the lab-side
items the template assumes. Those items are a room O₂ monitor with an entry horn/strobe and a relay that closes the
supply, one cylinder on a strapped stand, a Class D extinguisher, OD 7 eyewear for service, and signs. They are
priced from the safety run's `options.csv` and included in every total.

What the gate still asks of every machine, bought or assembled, sits in `safety_notes`:
- the laser safety registration and SOPs;
- the DHA and EHS review;
- powder combustibility data;
- the IFC §319.3.1 operational permit;
- the exhaust connection;
- the respirator program;
- the field evaluation.

The Fire Marshal's reading of §319.3.12 (industrial AM in a Group B lab) applies to every option alike.

Import adds two items for a foreign machine: FDA Form 2877 and the maker's laser-product report at entry.

For DoD-funded work, FY2026 NDAA §849 bars DoD from buying or operating additive-manufacturing machines made in
China ([TCT Magazine](https://www.tctmagazine.com/ndaa-dod-prohibited-from-using-or-procuring-additive-manufacturing-systems-made-or-networked-through-china-russia-iran-north-korea/),
search extract). That would rule out the Matrix, ZRapid, Riton, FastForm and SnowPod machines. It may also rule out the
Mastrex, if it is the Tianhong LM-M100D it appears to be.

## CB 154 fit

`cb154_fit` in `function_metrics` gives each machine's power circuit, door, height, floor, argon and exhaust. It
works from [`day0/cb154-facility.md`](../../fast-track/day0/cb154-facility.md):

- **Power:** only 120 V NEMA 5-20 circuits on panel 1PA. 1PA-12 is assigned to the MX120 on sheet E1.0. 1PA-3,5 is a
  two-pole circuit with a Type F receptacle that may be unused; its voltage is probably 208 V, and its breaker isn't
  on the sheet.
- **Argon:** the atomizer's 8 bar supply.
- **Exhaust:** the building exhaust, close by.
- **Floor:** the atomizer (300 kg on four feet) is the heaviest known load in the room.
- **Door:** its width and the floor rating aren't on record. This run assumes a 36 × 80 in. door.

| Fit | Machines |
|---|---|
| Fits a 36 in. door, under 80 in. tall, no heavier than the atomizer | MX100, MX100 PRO, MX120, Riton MLAB, FastForm X1, FusionX (120 kg), AO Metal A30 (100 kg), Scrap 1, SnowPod |
| Fits the door, heavier than the atomizer (ask for the floor rating) | XM200G 380 kg, MPRINT 440 kg, MYSINT100 650 kg, Mlab cusing, 100R and 200R 700 kg, TruPrint 1000 705 kg, ORLAS 350 kg, metalONE 315 kg |
| Fits the door but taller than 80 in. (tilt in or remove parts) | EOS M 100 (2,250 mm, about 575 kg), xBUILD 1000 (2,050 mm, 900 kg) |
| Wider than a 36 in. door | EOS M 270 (1,050 mm) and M 280 (about 1,070 mm, estimated), DMP Dental 100 (1,210 mm), SLM 125 HL (1,100 mm), ZRapid iSLM160 (1,100 mm) |
| Size not published | Matrix SLM 120D, Metal 1.0, ProX 100 V2, ProX DMP 100/200/320, LASERTEC 30 SLM, SLM 280HL; Fusion S (600 mm wide, height and weight not published) |

## Machines checked but not costed

The research passes and the marketplace reads found 55 machines and listings that this folder doesn't cost. They are in
[`out/checked.md`](out/checked.md) (and [`out/checked.csv`](out/checked.csv)), written from [`checked.py`](checked.py) with `bars.py`'s E8 fit for each one.

- **No published price:**
  - Europe: Aconity's MINI and MICRO, AltForm's (ex-Prima Additive) Print Sharp 100, DMG MORI's LASERTEC 12 SLM, and
    ANiMA's A1 (500 W, 160 × 160 × 210 mm, aluminum alloys listed, "single-phase" per 3Dnatives; shown at Formnext
    2026).
  - UK: Lasefinity's X-Series 100X and 150X (500 W on the maker's page, 300 W in Metal AM's launch article; 100 or
    150 mm cube; sold as a pre-order, "quoted per enquiry"). Metal AM reports the 100X takes single-phase 110/220 V
    and has its own N₂ generator and an argon inlet, so it would suit CB 154 if a price appears. Its sibling, the
    FusionX, is costed.
  - Germany: 2oneLab's 2CREATE (250 W, 110 × 110 mm) and 2CREATE Plus (400 W, 150 × 150 mm; it purges below 1 % O₂
    in 5 minutes, and AlSi10Mg is listed), sold in the US by Proto3000. Aniwaa's "from $120,000" for the 2CREATE
    would put it above $150,000 all-in.
  - Taiwan: Phrozen's FORGE (300 W IPG, Ø100 × 80 mm), announced in 2025 and not found on sale.
  - US: 3D Systems' DMP Flex 200, and AM3D's MD 140 at Top 3D Shop, a US reseller (500 W, 140 × 140 × 100 mm,
    about 450 kg; the maker's country isn't stated).
  - China: Farsoon's FS191M, Eplus3D's EP-M150, BLT's S210 and A160, ZRapid's iSLM80P, HBD's 150, Han's Laser's
    HANS M100, Laseradd's DiMetal-100, Thunder Laser's SLM-175, Beijing Longyuan's AFS-M120 and Wuhan Huake's
    HK M125 (whose site looks abandoned). ZRapid's iSLM100, launched in 2026 (100 × 100 × 110 mm; 200–240 V
    single-phase, 15 A, per a Japanese distributor), is "available upon quote".
  - India: INTECH's iFusion150 and amace's STLR-120.

  Apart from the 100X (110/220 V, per Metal AM), none of these is published for 120 V. Every other one that gives
  a voltage needs 200–240 V single-phase or three-phase; for the A1, ANiMA gives only "single-phase".
- **Not current:** Xact Metal's XM200C and XM200S, Prima's Print Sharp 150, Farsoon's FS121M and 3D Systems' DMP Flex
  100. The XM200C ran on 120 V and started at $65,000 in 2021, so a demo or used one is worth asking Xact about.
- **Dominated:** AO Metal's A100 (from $99,000, Ø100 × 100 mm, an E8 bar only tilted, on a new 120 V 30 A circuit)
  costs $60,000 more than the MX100's list for the same class; its A50 (from $89,000, Ø50 mm) fits no E8 bar.
- **Not for aluminum:** NPPower's Malachite (Slovenia, 200 W, Ø125 × 100 mm, from €75,000 in 2022) is pitched for
  non-reactive powders only.
- **Too late or too big:** Xact Metal's XM300G opened orders in October 2026 for shipments in mid-2027, and
  Mastrex's MX300 (2 × 500 W, 300 mm) costs $185,000.
- **Three-phase or about $150,000 and up:** Kurtz Ersa's ALPHA 140 (400 V), Open Additive's PANDA ($199,000 in
  2020), One Click Metal's MPRINTpro ($149,000, 220–240 V; the costed 200 W MPRINT already comes to $222,500
  all-in), and Sodick's and Matsuura's smallest machines. A used Phenix ProX 300 in France
  (2015, 33,105 hours, €55,000) runs on 400/480 V and draws 15 kW. On Exapro, a 2024 Eplus3D EP-M150Pro in Spain
  (price on request) takes 380 V, 23 A and weighs 1,300 kg, and a 2019 Sisma EVEMET 200 in Bulgaria asks €212,000.
  On Machineseeker, a 2020 SLM 125 in Switzerland and a 2011 EOS M 280 in Germany show no price; they are the same
  machines as the SLM 125 HL and the US M 280s costed here.
- **Unverified marketplace listings:**
  - Matrix's SLM-HM150, $37,500–41,500;
  - an unnamed "M120", $30,000–42,000;
  - a FastForm FF-M140 from a trader, $40,200;
  - an Avimetal MT100 whose $2,900 is a deposit;
  - a Chamlion NCL-M1100 at "$10,000–100,000".
- **Sold:** a 2015 Mlab cusing R in Sweden (Exapro, price on request, with a glove-box trolley) and a 2022 Kurtz Ersa
  Alpha 140 at The Equipment Hub, a US dealer ($89,990), are marked sold.
- **Used, no price:** a 2016 EOS M 100 in Finland (resale.info; "missing a filter, which is required for operation")
  and a ProX 100 DMP Dental somewhere in Europe (Multistation).
- **Not LPBF:** Studio 3e8's Mesa 1 ($3,500 on Kickstarter to Jan 15, 2027; first shipments expected in Q4 2027)
  sinters metal powder in a built-in furnace, with no laser.
- **Open designs, not sold:** DTU's OpenAM-PBF and TUM's reAM250.

Eplus3D, BLT and (on a dealer's brochure) FastForm show an FDA laser registration. That suggests a laser product
report exists, whose accession number and stated class are what the gate's LAS-02/03 asks for. BLT has a US
reseller in Midvale, Utah (GoEngineer).

## Where the used search looked

Every page was opened through the lab Pi rig on 2026-12-12. Each read is a row in [`reads.csv`](reads.csv), with
its time, URL and what it showed.

The listings below are the ones this folder costs or lists as checked. Every Realizer SLM 50 and Renishaw AM250
found had sold or ended, and no used MYSINT100 or XM200G was still for sale. No used research LPBF frame turned up
on any site.

| Site | What it showed |
|---|---|
| Machineseeker | Its metal 3D printer category had 10 listings. Costed here: the Mlab 100R, two M 100s, a TruPrint 1000 (Romania), the ORLAS CREATOR, the SLM 125 HL, an M 270 and the LASERTEC 30 SLM listed beside it. A ProX 300 (400/480 V) is in the checked list. Another TruPrint 1000, an ORLAS, an M 080, two M 270s, an M 280 and a Realizer SLM 50 had ended or sold. The site's own search for 'Mlab', 'cusing', 'selective laser melting', 'laser sintering' and 'metal 3d printer' found no other compact metal machine: it adds M2 cusings, SLM 280s and 500s and a Beamtec MODULO 400, plus a 2020 SLM 125 and a 2011 M 280 with no price shown (both in the checked list). |
| MachineTools.com | All 107 3D printer listings (three pages). US metal LPBF: an M 270, five M 280s, a DMP Dental 100, a ProX DMP 200 and two ProX DMP 320s. Only the 320s show a price ($67,500). Also two X Line 2000Rs (far too large), an SLM 280 in Italy and three Sodick OPM250L hybrids (three-phase). |
| Machinio | The Mlab 200R (Baltimore, $44,000, untested), TruPrint 1000s in France and Serbia, an SLM 280HL (Louisiana) and three US M 280s, all but the Mlab with price on request. The two XM200G listings (South Elgin IL), a Realizer SLM 50, a Renishaw AM 250 and an AM400 lot had ended. The Renishaw and SLM brand pages show only larger machines, plus one more SLM 125 in Switzerland (price on request). |
| Exapro | All 249 3D printer listings (13 pages), mostly polymer, plus its DMLS / SLM filter (32 listings, which missed several metal machines). Costed here: a 2013 Mlab cusing in Turkey (€14,500, the cheapest used machine found), a 2014 ProX 100 V2 in Istanbul (price on request), the SLM 125 HL (as-is) and an M 270 in Turkey (probably the Borken unit). Checked: a 2024 EP-M150Pro in Spain (380 V) and a 2019 Sisma EVEMET 200 in Bulgaria (€212,000). Also a 2022 TruPrint 1000 in Luxembourg (€153,000), dearer than the three TruPrint 1000s costed here, and three-phase production machines: three M 280s (Germany 2011 and 2012, Turkey 2014), a Concept Laser M2, an Eplus3D EP-M260, an SLM 280 and a Matsuura LUMEX Avance-25. One M 280 listing page had gone. A 2015 Mlab cusing R in Sweden, found later by a web search, is marked sold. |
| LabX | "3d printer": 86 listings over four pages, all read: polymer printers, a Markforged Metal X (bound metal, not LPBF) and the ProX DMP 100. "laser sintering": the same ProX DMP 100 (Wales, listed at £75,000). |
| CAE | Its 3D printer category redirects to its general listings page. Its laser category has used IPG fiber lasers (a YLR-300-SM and others, no prices shown) but nothing LPBF. |
| GovDeals | Two Concept Laser X Line 2000Rs (Hawthorne CA), far too large. |
| Surplus Record | No LPBF: binder-jet systems, an Arcam EBM machine and polymer printers. |
| Bid on Equipment, AllSurplus, HiBid, Public Surplus | No LPBF. HiBid showed only printer stands. |
| Aucto, Surplex, Troostwijk, Kitmondo, GSA Auctions | No usable search: a redirect, an empty page or a 404. |
| amikon (Borken, Germany) | Its laser-sinter category (8 pages, all read) has 35 items in stock. The metal LPBF ones are an SLM 280, two SLM 500s, an X Line 2000R, a Concept Laser M2, a LASERTEC 30 SLM and an M 270. amikon's address is in Borken, so it appears to be the Borken dealer whose M 270 and LASERTEC 30 are costed here. Nothing compact is in stock. The other 121 items are marked sold, among them the Realizer SLM 50, two AM250s, three TruPrint 1000s, an SLM 125, an M 270 Dental, a Phenix PM100 and an ORLAS Creator RA. |
| EquipNet | A ProX DMP 200 listing had ended. |
| Others found by the retry's web searches | resale.info: a 2016 EOS M 100 in Finland (price on request, "missing a filter"), and a MYSINT 100 auction page that now says "not found". Multistation Second Life: a ProX 100 DMP Dental in Europe (price on request). AIM Equipment: a 2014 ProX DMP 200 in Arizona, no longer available. Machineseeker: a TruPrint 1000 listed without its laser and a TruPrint 1000 Basic Edition (green laser), both gone (404). The Equipment Hub (a US dealer): a 2022 Kurtz Ersa Alpha 140 at $89,990, marked sold. |
| eBay | An error page to the BYU network, so eBay wasn't used. |
| BidSpotter | A "confirm you are human" check. The run stopped there. |

## Partial buys

- **FT-1's scan parts are already used parts from resale listings.** FT-1's bill of materials
  ([`fast-track/parts.csv`](../../fast-track/parts.csv), read Dec 11) takes them one listing at a time:
  - L3: a SCANLAB hurrySCAN 25, "removed from a working system", about $1,300;
  - L4: a used LINOS f-theta lens, f = 254 mm, up to $540 (only if the head's own objective has the wrong focal
    length);
  - L5b: a used RTC4, $400.
- **The laser is the partial buy that sets FT-1's date.**
  - FT-1's parts list uses L1, an ex-EOS YLR-400-SM (400 W). Its eBay listing ended on Dec 6, but its seller's own
    store still showed it on Dec 11 at $2,099.99, "1 in stock · ready to ship". It needs a two-pole 208/240 V
    circuit and a chiller (L10). Every FT-1 reference point in this folder uses it, and so do 41 of the 42 designs
    on the optimizer's front (`d3ec915` through `65c242a`).
  - Issue #393 asks this study to assume IPG's 120 V YLR-300-AC on an existing CB 154 circuit. FT-1's 120 V
    sourcing note recommends that switch unless Facilities confirms soon that 1PA-3,5 is free and can feed the
    400 W ([`sourcing/2026-12-11-120v-lasers.md`](../../fast-track/sourcing/2026-12-11-120v-lasers.md) §8):
    - used (L1v2, from an eBay seller in Seoul, $2,999.90 plus $1,265.80 shipping, about $4,300–4,900 delivered,
      sold as-is): first print at 8.5 weeks for the knee and 8.9 for FT-1T3 in the optimizer's `65c242a` run (field
      evaluation after assembly). eBay's own page couldn't be opened, but PicClick's copy of the listing, read
      through the lab rig at 11:54Z by the process run (`LO-LAS-02`), showed it still for sale;
    - new (L1v1, by quote): 18.5 and 19.0 weeks. IPG publishes no price or lead time for it; the process run estimates
      $16,000 and 77–105 days (`LO-LAS-01` in the process run's
    [`options.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/pareto-process-20261212/desktop-lpbf/pareto/process/options.csv)).

  CAE's used IPG category also had one offer each for a YLR-200-LP-AC-Y14 (an air-cooled 200 W model; IPG's 200 and
  300 W air-cooled lasers take 100–240 V), a YLR-300-SM and a YLR-500-WC. No prices were shown, and the offers
  weren't opened. The controls run already plans circuits for a used YLR-200-AC (`EL-LASER-L1v3`).
- **A donor machine doesn't help** (`P-DONOR-MLAB200R-US`, dominated). The untested Mlab 200R, with freight, tax and
  80 h of stripping, costs about $60,000 ($56,500–64,500). That is more than lean FT-1's bought parts at listing
  prices ($24,900 / $28,500 / $32,000, `lean/README.md`). It is in hand in about 29 days, after FT-1's earliest made
  parts land (Jan 4–5). FT-1's schedule is set by made parts, approvals and the laser, and a used laser costs a
  small fraction of a donor.
  The ORLAS CREATOR (Germany, price on request) and the sold Realizer SLM 50 (€27,500) would be the same trade.
- **A new 500 W source turned up: Lasefinity's LaseX1** ([maker's page](https://www.lasefinity.com/lasex1), read
  through the rig at 11:01 UTC). It is £3,999 early-bird (about $5,000 before freight and duty) and shown in stock:
  1080 nm, a 14, 20, 25 or 50 µm core, a 12 m QBH cable, CW or modulated to 5 kHz, 10–100 % power, RS232 or analog
  control, 220 V AC at 1.5 kW, 14.5 kg and a 12-month warranty. Its cooling, beam quality, laser class and lead time
  aren't published. It isn't costed here, because FT-1's laser is the process run's choice (`LO-LAS-*`). On its face
  it is a new 500 W laser for about the price of a used one, but it would need:
  - a two-pole 208/240 V circuit, as L1 does (and a buck-boost transformer if it won't run at 208 V);
  - an FDA Form 2877 declaration at entry, as a laser product;
  - a check that its analog and modulation inputs suit FT-1's RTC4 scan card.
- **No used research LPBF frame was found.** The first attempt's web-search allowance ran out before that search.
  This run's retry then ran four web searches: used or open-architecture LPBF research machines for sale, Aconity
  machines for sale, EOS M 270/M 280 scanners or lasers sold apart from the machine, and university surplus
  auctions of SLM machines. They found only whole machines already covered here, a 2015 Mlab cusing R in Sweden
  that is marked sold, an ended resale.info auction of a MYSINT 100 (its page now says "not found") and the open
  designs already listed. A later search turned up a TruPrint 1000 listed on Machineseeker without its laser, the
  nearest thing to a frame, but the listing is gone (404). That still isn't proof that none exists.

## What the literature check added

Edison's LITERATURE_HIGH task ([`edison/commercial-machines/`](edison/commercial-machines): query, answer,
references and the full trajectory) started at 08:04. Its trajectory's last step is at 08:13, and the files were
fetched at 08:21. Paper authors' e-mails and a phone number quoted in the trajectory are redacted. It worked from
papers and reviews. It did not reach the makers' site guides, the NRTL directories or the FDA accession database,
so it fills gaps but settles none of the seller questions.

- **NRTL listings: none found for any of these machines.** That matches this run's `ul2011 = none found`, so the
  field evaluation stays on every machine. Some US-configured EOSINT M 270s were reportedly ETL-marked, though
  Intertek's ETL directory has no EOS record now, so a used M 270 or M 280 seller should be asked what marks are on
  the nameplate.
- **Class 1:** Edison reports Class 1 statements in the literature of EOS, TRUMPF, Concept Laser, 3D Systems, Xact
  Metal, Renishaw and One Click Metal. It infers them from reviews, though, and it found no CDRH accession number for
  any machine. It found no Class 1 statement for the Mastrex machines, the MYSINT100 or the ORLAS, and it infers, without
  a source, that the Scrap 1 is not Class 1 as supplied. So the gate here still credits Class 1 only to the XM200G, whose data sheet was read. For
  the big makers' used machines the documents probably exist; the question is whether the seller still has the manual
  and the laser-product report.
- **Interlock PL and window OD:** none found for any machine.
- **Aluminum** is now `aluminum` in `function_metrics` and a column in [`out/summary.md`](out/summary.md). Each
  machine gets a level: published, maker lists, other Al, not listed, not found or not checked.
  - Published AlSi10Mg work: the Mlab cusing R and 200R, the EOSINT M 270/M 280 family, and the EOS M 100 (from a
    2020 review and a 2018 thesis). All as cited by Edison; the papers weren't read here.
  - On the maker's list, according to reviews: the XM200G and the TruPrint 1000.
  - Not confirmed on 3D Systems' compact DMP machines: a 2021 review's DMP Flex 100 material list has no aluminum.
  - Nothing found for the Mastrex machines, the ORLAS, the MPRINT (nitrogen by default) or the Scrap 1.
  - The MYSINT100 listing says its RM pack (a glovebox, under 100 ppm O₂) is needed for aluminum.
- **Used market:** Edison's industry figures, given without sources, are $5,000–25,000 for recommissioning, licenses
  and parts, and 4–12 weeks from delivery to first print with a maker inspection. This run allows $5,000–38,000 for
  the recommissioning visit and the software, and 10–42 days of installation before the gate's steps. Its ranges
  cover Edison's.
- **Lead times:** Edison's trade figures, also without sources, are 8–16 weeks to ship for the big makers' compact
  machines and 4–8 weeks for the XM200G. This run keeps the XM200G's 11–12 weeks, read from its reseller.
- **Where Edison is wrong or out of date:**
  - It gives the XM200G as 100 W and 125 mm on 208–240 V. The power and size look like the older XM200C's, but
    the XM200C took 100–120 or 200–240 V, so the supply matches neither. Xact's 2025 data
    sheet gives 200 W, 150 mm and 100–120 or 200–240 V, and Edison's own "3.38 dm³" matches 150 mm.
  - It puts the Mastrex at $14,000–18,000 without a source, against Mastrex's published $39,000 and $49,000.
  - It says any 70 × 70 mm plate takes a sub-size E8 bar. `bars.py` finds that a 70 × 70 × 80 mm build fits one only
    tilted 38°.

## Questions for sellers (not sent: this run contacted no one)

**Mastrex (MX100, MX100 PRO, MX120):**

1. Is the machine a Class 1 laser product at its full laser power? Please send the 21 CFR 1040.10 report or CDRH
   accession number, or an IEC 60825-1 report.
2. What is the door interlock's ISO 13849-1 category and Performance Level? Does it open the laser's own hardware
   interlock?
3. What is the viewing window's optical density at 1064–1070 nm?
4. Which laser is inside (make, model, power)? Is the machine built by another maker (for example Tianhong's
   LM-M100D)? Where is it made?
5. Power: is it 120 V on a dedicated 35 A circuit, hardwired? Does it have its own lockable disconnect? What are
   the continuous and peak current? Is there a 120 V 20 A plug-in option?
6. Is it listed by an NRTL (UL 2011, UL 61010-1, ETL)? If not, will Mastrex supply schematics and attend an on-site
   field evaluation?
7. What is the lead time from a purchase order to installation at BYU today? Is a unit in stock in the US? What do
   installation and training include, and is there a first build?
8. Chamber O₂: what are the sensor's type and range? At what O₂ level may the laser fire? What is the argon use per
   build and per purge?
9. Are there AlSi10Mg parameters for this machine? What filter is used for aluminum (wet, or dry with passivation),
   and how is it changed?
10. Does the machine vent its gas to the room, or does it need a duct?
11. What are the crated size and weight, and the minimum door width?
12. What are the warranty terms (a 2-year warranty is listed), and where is the nearest service technician?

**Xact Metal (XM200G):**

1. What are today's lead time and price for a 1 × 200 W (or 400 W) configuration that runs on 120 V?
2. Please send the Class 1 documents behind the data sheet's statement, plus the interlock PL and the window OD.
3. Does the machine have an NRTL listing (UL 2011 or UL 61010-1)? Please send the listing mark and file number.
   If it has none, will Xact support a field evaluation?
4. Are there demo or refurbished units with a warranty? A 2024 single-laser XM200G and a 2025 XM200G2 in South Elgin,
   IL, were listed and have ended. Is a demo or used XM200C available? It ran on 120 V, had a 127 mm cube build (7
   blanks a build) and started at $65,000 in 2021.
5. Are there AlSi10Mg parameters? What filter is used for aluminum?

**Lasefinity (FusionX FX-500; also the 100X and the LaseX1):**

1. What does the FusionX need from the wall: voltage, phase, continuous and peak current, plug or hardwired? Will it
   run at 208 V? Is there a 120 V version, as Metal AM reports for the 100X?
2. Is it a Class 1 laser product at 500 W? Please send the 21 CFR 1040.10 report or CDRH accession number (needed for
   US entry), or an IEC 60825-1 report, plus the interlock's ISO 13849-1 PL and the window's OD at 1064–1070 nm.
3. Is it CE or UKCA marked, and is it listed by an NRTL (UL 2011, UL 61010-1, ETL)? If not, will Lasefinity send
   schematics for a US field evaluation?
4. What is the lead time from a purchase order to delivery in Utah, and what does the £24,999 starting price include
   and leave out (argon option, export crating, freight, VAT)? Does "commissioning and installation support" include
   a visit to the US?
5. Are there AlSi10Mg parameters? How does the chamber reach and hold O₂ below 500 ppm in argon, where is the O₂
   sensor, and does it stop the laser? What filter is used for aluminum, and is it passivated?
6. How many FusionX machines are installed, and is any in the US? Who services it in the US?
7. For the LaseX1: cooling (air or water), M², the laser class of the source itself, lead time to the US, and the
   pinout of its analog and modulation inputs.

**Metal-Base (Metal 1.0):**

1. When would a unit reserved now ship to Utah, and what does the Q1/Q2 2027 batch's €8,500 kit include?
2. What does it need from the wall in the US: 120 V, or 230 V only? What are the continuous and peak current?
3. Is it a Class 1 laser product at 60 W (445 nm)? Please send the 21 CFR 1040.10 report or CDRH accession number
   (needed for US entry), the interlock's ISO 13849-1 PL and the window's OD at 445 nm.
4. Does the chamber have an O₂ sensor that stops the laser, and what O₂ level does it reach in nitrogen?
5. Has anyone melted AlSi10Mg or another aluminum alloy on it, and at what density?

**AO Metal (A30, A100):**

1. Is an A30-200 in stock now, and what is the date to BYU if not? Is any A100-300 in stock?
2. Class 1 at the machine's laser power (the 21 CFR 1040.10 report or CDRH accession number), the interlock's PL and
   the window's OD at 1064–1070 nm. Is either machine NRTL-listed (UL 2011 or UL 61010-1)?
3. What O₂ level does the chamber reach in argon, where is the sensor, and does it stop the laser? What filter is
   used for aluminum?
4. Which AlSi10Mg parameter set ships with the machine, and what density and tensile results back it?
5. Where are the machines designed and built, and who services them in Utah?

**Used-machine sellers (each listing):**

1. Is it still for sale? Please send the nameplate (voltage, phase, current), the laser's label, the serial number,
   the year, and the machine and laser hours.
2. When did it last run? Can we see a power-on and a test build (video)? Is it sold tested, as is, or untested?
3. Which powders has it run (aluminum, titanium, CoCr)? Has the filter been passivated or removed, and is the
   machine clean of powder?
4. Do the software and machine licenses transfer, and what does the maker charge to transfer them? Are the PC and
   dongle included?
5. When did the maker last service it? Will the maker service it after the sale, and what does recommissioning cost?
6. Are the door interlocks, the O₂ sensor and the laser safety circuit original and unmodified? Do you have the
   manual, the CE declaration and the laser-product report?
7. What's included: sieve, filter, build plates, recoater blades, chiller, gas regulators, transformer?
8. Crating and export: commercial invoice, country of origin, earliest pickup, crated size and weight, lifting
   points.
9. Terms: EXW or delivered? Is an inspection period possible? Will you accept a US university purchase order and
   payment after inspection?

For the Mlab cusing in Turkey, also: what is the problem with the protective glass, and is the machine the R
version? For the ProX 100 V2 in Istanbul: is it sold crated, and will 3D Systems recommission it in the US?

**BYU Physical Facilities (CB 154, work order R4939):**

1. Is 1PA-12 free now that the MX120 wasn't bought?
2. Is the Type F receptacle on 1PA-3,5 installed and unused? What are panel 1PA's voltage and the breaker on 3,5?
3. What would a new 120 V 35 A hardwired circuit with a lockable disconnect cost, and how long would it take? And
   a new two-pole 208/240 V circuit?
4. What are CB 154's door width and height, and the floor's load rating?
5. Is there spare capacity on the atomizer's argon line for a second machine?

The laser safety, EHS and Fire Marshal questions are the safety run's day-0 requests (`../safety/README.md`).

## Methods

**All-in cost** uses the same basis as `fast-track/lean/` (`lean_cost.py`), so commercial rows compare with FT-1.
All figures are low / expected / high:

- **The machine.** Its price comes from the listing or data sheet, converted at the ECB rates for 2026-12-11 (€1 =
  $1.0820, £1 = $1.2957, [`reads/`](reads)). A multiplier is applied for the kind of price:

  | Kind of price | Low | Expected | High |
  |---|---|---|---|
  | List | 0.95 | 1.00 | 1.05 |
  | "From" | 1.00 | 1.10 | 1.25 |
  | Aggregator band | 0.90 | 1.00 | 1.25 |
  | Or near offer | 0.85 | 0.95 | 1.00 |
  | A used listing's stated price (fixed, or no offer invited) | 1.00 | 1.00 | 1.00 |

  A price-on-request listing uses a band set by this run from comparable priced listings (`price_band` in
  `listings.py`; estimate).
- **Import, for a machine abroad** (HTS 8485.10.01.00, 2.5 % MFN;
  [USITC](https://hts.usitc.gov/reststop/search?keyword=8485.10),
  [Wove](https://tariffs.wove.com/us/tariff/8485.10.01.00)):
  - EU or UK origin: 10 / 12.5 / 15 %. The July 2026 EU-US deal puts it at about 10 %
    ([search extract](https://airliftusa.com/tariff-updates/european-union)), and USTR proposed 15 % on Dec 3, 2026
    ([FR 2026-24543](https://www.govinfo.gov/content/pkg/FR-2026-12-03/pdf/2026-24543.pdf)).
  - China: 37.5 / 40 / 45 %. That is 2.5 % plus Section 301 25 % plus the 12.5 % added on 2026-07-24 (CBP CSMS
    69326983, per the
    [Wove calculator](https://tariffs.wove.com/us/tariff/8485.10.01.00/slm-280-selective-laser-melting-system/from/CN);
    not a broker's figure).
  - Also: the merchandise processing fee, the harbor fee (ocean only) and a broker at $400 / 700 / 1,200.
  - Duty follows the country where the machine was made, not where it ships from. A TruPrint 1000 in Serbia pays
    the EU rate.
- **Freight and rigging**, door to CB 154's dock, by weight band:
  - US: $150–6,500.
  - From abroad, a desktop kit under 60 kg: $400–1,500 by courier.
  - From abroad, under 250 kg: $2,000–6,000 by air, or $1,500–4,000 by ocean.
  - From abroad, heavier: $6,000–20,000 by air, or $3,500–11,000 by ocean.
  - Rigging into the room: $0–6,500.
  - These are estimates; no freight quote was requested.
- **Facilities electrical** beyond the 120 V circuit FT-1 assumes:

  | Supply | Cost (low / exp / high) | Days (low / exp / high) |
  |---|---|---|
  | 120 V 15 A | $0 / 0 / 2,000 | 0 / 0 / 42 |
  | 120 V 20 A | $0 / 1,500 / 3,500 | 0 / 21 / 56 |
  | 120 V 35 A, hardwired, with a lockable disconnect | $1,500 / 3,000 / 5,000 | 14 / 28 / 56 |
  | Two-pole 208/240 V | $500 / 2,500 / 5,500 | 7 / 28 / 56 |
  | 400 V three-phase, with a transformer | $12,000 / 20,000 / 35,000 | 42 / 70 / 120 |

  All estimates. The 120 V 20 A row allows for 1PA-12 being free, so it starts at $0. Compare the controls run's
  circuit plans
  ([`controls/options.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/pareto-controls-20261212/desktop-lpbf/pareto/controls/options.csv)):
  - a new 120 V 20 A circuit: $800 / 2,000 / 4,000, in 14 / 28 / 56 days (EL-CIRC-A);
  - 1PA-3,5 at 208 V with its Type F receptacle changed to a 6-20R: $300 / 600 / 1,200, in 7 / 14 / 28 days
    (EL-CIRC-C);
  - a new two-pole 208 V circuit: $800–1,600 / 2,000–4,000 / 4,000–8,000, in 14 / 28 / 56 days.

  This folder's two-pole row also allows a buck-boost transformer for a machine that wants 230 V.
- **Installation:**
  - New machine: $0 / 2,500 / 8,000, plus 30–80 BYU hours.
  - Used machine, recommissioning visit by the maker or an independent technician: $5,000 / 10,000 / 18,000, and
    60–160 h.
  - Extra for a used machine sold untested: +$6,000 / +25,000 at the expected / high ends, and +14 / +60 days.
    If the listing doesn't state the condition: +$3,000 / +15,000 and +7 / +40 days.
  - Kit: 60–200 h.
  - All estimates.
- **Software:** $0 / 8,000 / 20,000 to transfer the license of a used machine; $0 / 0 / 3,000 for a new one
  (estimates).
- **Lab-side safety items:** the six safety-run rows listed in the safety section, $3,034 expected, tax and shipping
  in.
- **Other items:**
  - the argon regulator: G1, $334;
  - argon, powder, filters and plates for the first builds: $650–3,100, larger for a 250 mm bed (estimate).
- **Tax and contingency:** Provo sales tax at 7.45 % on goods. Contingency is 10 %, 15 % if the condition isn't
  stated, and 20 % if sold untested.
- **Labor:** BYU hours at $30/h.
- **Outside the total**, as in `lean/`, because FT-1 needs them too:
  - the field evaluation: $2,500 / 6,000 / 20,000 (the safety run's SAF-FIELD-EVAL, unchanged at `893b567`,
    `f95ce76`, `0bae5d8` and `c261bff`);
  - the exhaust run: $300 / 800 / 2,000.

**Time to first print** counts weeks from a Monday Dec 14 order, with BYU's holidays not counted. The holidays are
Dec 24, 25 and 31, Jan 1 and Jan 18 (as in `fast-track/flat/schedule_flat.py`), plus Feb 15. The steps:

- **Machine in hand** (the `lead_days` columns):
  - Purchasing: 3 / 7 / 14 days for a new machine in the US, 5 / 10 / 21 for a used one, 10 / 15 / 30 for a
    foreign seller, and 1 / 3 / 7 for a crowdfunding pledge.
  - The seller's lead time. Where it is published, this run's reading of it is used (the Matrix SLM 120D's
    listed 31 days becomes 5–7 weeks), with 2 weeks added at the high end. A new machine without one takes
    1 / 4 / 10 weeks. A used one takes 5–20 days to crate, or 7–30 days if the listing has no price.
  - Transit: 3–10 days in the US; air 7–20 days; ocean 30–60 days.
  - Delivery to the room: 1–7 days.
- **Installed:** machine in hand or the circuit, whichever is later, plus installation (3–14 days new, 10–42 days
  used).
- **First print**, from the gate: max(installed, the gate's parallel approvals) + the gate's steps after installation
  + the first build (1–7 days).
  - The gate's parallel approvals (the permit, EHS, the dust hazard analysis, the exhaust hookup and the circuit) are
    1 / 3 / 8 weeks, or 2 / 4 / 8 where a new circuit is needed.
  - After installation, for a maker-certified machine: the inspection of a listed machine (LISTED_INSPECTION) plus
    the field evaluation, 2.5 / 5 / 14 weeks.
  - If the claim is still to be measured: CLASS1_MEASURE plus the field evaluation, 2.2 / 4.5 / 13 weeks.
  - `time_to_first_print_weeks_no_holidays` keeps the first pass's basis under its first name: approvals of 1 / 3 / 6
    weeks in parallel and no field evaluation. The optimizer's `siblings.py` reads it and adds the gate's tracks
    itself.

**E8 bars a build** come from [`bars.py`](bars.py). It packs the bars into each build area with 3 mm gaps and a 2 mm
margin:

- FT-1T3's 104 × 13 × 11 mm blanks flat, which is `bars_per_build`;
- 100 × 10 × 6 mm near-net bars flat;
- near-net bars upright, if the height takes 102 mm;
- failing those, the smallest tilt at which one bar fits.

The flat count is exact for a convex plate: the row offsets at which a bar fits form one interval, and its ends are
found by bisection. Checked cases:

| Build area | Result |
|---|---|
| FT-1T3's 112 × 51 mm plate | 3 blanks |
| Ø120 | 3 / 4 |
| Ø100 × 80 | tilted 22° |
| 100 × 100 × 100 | 2 / 4, diagonal |
| 125³ | 7 / 9 / 117 |

**The front** is computed within this area on expected cost, expected weeks and E8 (yes or no), first among machines
that pass the gate as documented, then among those that pass if documented. `front_level` in `function_metrics`
gives each machine in the optimizer's `space.COMMERCIAL` schema: price, freight, lead and install in working days, a
circuit key and a coupon type. The optimizer can then add it as a `family` level unchanged.

## Limits

- **The first attempt's web-search allowance ran out at 07:09 UTC**, used up by its research passes on new machines
  and follow-up searches. Its later reads went only to known pages, marketplaces' own catalogs and
  four NRTLs' public directories, through the lab Pi rig (exit AS6510, BYU), except the FastForm X1's maker page and
  press article, read with WebFetch at 08:32. The Edison literature check
  covered part of that gap (see [What the literature check added](#what-the-literature-check-added)), but it reached
  no maker documents or directories. That attempt then ran out of usage credits at 10:53, and a retry on another
  seat took over. The retry's six web searches (around 10:56) found what the research passes had missed:
  Lasefinity's FusionX (now costed), its X-Series and LaseX1, Studio 3e8's Mesa 1 and a sold Swedish Mlab cusing R.
  Seven more searches (around 11:10) found AO Metal's A30 (now costed) and A100, 2oneLab's 2CREATE, Phrozen's FORGE,
  NPPower's Malachite, Mastrex's MX300 and Xact Metal's XM300G. Five more (around 11:31), on Formnext 2026's
  launches and the machines they turned up, found ZRapid's iSLM100, ANiMA's A1 and AM3D's MD 140 (none with a price) and a sold Alpha 140. All3DP's
  Formnext round-up needs an All3DP Pro account, so it wasn't read. Three more (around 11:44), on the machines
  under $35,000, found the SnowPod's delivery estimate and the Metal 1.0's closed campaign and 2027 batch.
  Each page was then read through the rig, except AO Metal's two data sheets, which were fetched from the runner.
  So the new-machine list may still miss a recent launch, and a check of each maker's Class 1 statement wasn't
  done.
- **Seller reputations** are the marketplaces' own records (years listed, listing counts, two star ratings, badges).
  No reviews outside the marketplaces were read: no business registries, court records or forums.
- **Blocked:**
  - eBay showed an error page to the BYU network ([screenshot](img/block-ebay-2026-12-12.png)).
  - BidSpotter showed a human check ([screenshot](img/block-bidspotter-2026-12-12.png)). It was not solved; the run
    moved on.
  - Many US used listings give no price. Several listings had ended or returned 404 when opened
    ([`reads.csv`](reads.csv)).
- **Prices on request:** 13 listings (18 rows, counting the air and ocean variants) use this run's bands. The
  FusionX's "starting from" price is a maker's list price, but what the starting configuration leaves out isn't
  published (Lasefinity question 4). The new machines' lead times are not published except the XM200G's (11–12
  weeks, from its reseller), AO Metal's A30's ("some configurations ship from stock; built to order in 8 to 14 weeks",
  its maker's page; 0–14 weeks used here), the ZRapid iSLM160's (about a month, listing) and the Matrix SLM 120D's
  (31 days, listing). For the Matrix SLM 120D's
  unverified Alibaba listing this run allows 5–7 weeks to ship (35 / 42 / 63 days with the 2 weeks added at the high
  end; estimate). The kit and crowdfunding lead times (26–34 weeks for the Scrap 1, 28–52 for the SnowPod and 7–28
  for the Metal 1.0, before the 2 weeks added at the high end) are this run's estimates. The SnowPod's low end is
  its campaign's "estimated delivery is from July 2027" (All3DP, read by this run's retry); it was 26 weeks before.
  The Metal 1.0 was costed as a Kickstarter pledge (26–52 weeks) until the retry found that the campaign had closed
  in April 2026. It is now the maker's reservation price for its Q1/Q2 2027 batch, from early February to the end
  of June, costed as a kit that BYU assembles. Whether it runs on 120 V isn't published: the maker says "standard
  power" and ships to the USA (Metal-Base question 2).
- **Not modeled:** what a used machine is really in, its parts and its interlocks. The untested and "not stated"
  allowances are guesses. Every machine's O₂ figure and argon use are what was published; most publish neither.
- **Assumptions to measure:** the door (36 × 80 in.), the floor rating, and 1PA-3,5's voltage and breaker.
- **Mastrex's 120 V, 35 A figure** comes from the maker via `day0/cb154-facility.md`; its catalog says only "120 V".
- **The FT-1 reference points** are the optimizer's own evaluations at `65c242a` (branch
  `claude/pareto-optimizer-20261212`, `front/pareto.csv.gz`, the rows with the field evaluation after assembly; its
  last run, at 12:00 UTC with gate 1.14). Its 11:32 (`a76ab84`, gate 1.13), 11:03 (`a7e5372`, gate 1.11) and 09:49
  (`d3ec915`, gate 1.9) runs gave the same prices and weeks. Gate 1.15 came out at 12:07, after the optimizer's last
  run; the safety run's re-gate of the chamber run's rows under it (`out/sibling-chamber-gate.json` at `c261bff`)
  changed only the version text. Since 09:49 only the used YLR-300-AC's (L1v2's) low-case weeks moved, 0.4 sooner, and
  FT-1T3's function score, from 0.9037 to 0.9041. Since `a7e5372` its own bar pick is FT-1T3's twin with the g4b frame
  ($73,484 against $73,024, the same weeks, function 0.94 against 0.90); the reference keeps the g3, its pick at
  `d3ec915`. They are not re-derived here. This folder first used the optimizer's first front (`fe50820`: about
  $56,000 and 9.9 weeks for the knee and $67,000 and 10.5 for FT-1T3, with the gate's steps added here); the later
  runs are dearer and sooner. Its 09:19 run (`6069ad8`) gave the same weeks and FT-1T3 about $250 cheaper. With the
  field evaluation after assembly, the optimizer's L1c laser option is 0.1 weeks sooner than L1 for both designs and
  about $13,000 dearer; the references keep L1, the optimizer's own choice.

## Files

| File | What it is |
|---|---|
| [`commercial.py`](commercial.py) | The model: cost, time, the gate run, CB 154 fit, the front; writes everything below (about 10 s) |
| [`listings.py`](listings.py) | Every machine and listing as read: price and basis, laser, build volume, O₂, gas, supply, weight, size, source URLs, read time; aluminum evidence, the used sellers' service and their marketplace records |
| [`bars.py`](bars.py) | E8 bar packing (`python3 bars.py` prints the checked cases) |
| [`test_commercial.py`](test_commercial.py) | Tests: bar packing, the gate verdicts, the cost and time arithmetic, `options.csv`'s shape (`python3 test_commercial.py`) |
| [`options.csv`](options.csv) | 51 rows in the shared Pareto format (50 machine options, one partial buy) |
| [`out/summary.md`](out/summary.md) | The table of all machine options, with the gate verdict and the front |
| [`out/breakdown.csv`](out/breakdown.csv) | Every cost line and time step, low / expected / high |
| [`out/front.png`](out/front.png) | The chart above (1920 × 1080) |
| [`out/whatif.md`](out/whatif.md) | The MX120 against FT-1T3, one assumption at a time |
| [`checked.py`](checked.py), [`out/checked.md`](out/checked.md), [`out/checked.csv`](out/checked.csv) | The 55 machines and listings checked but not costed, with each one's specs, E8 fit and reason (the CSV has the same rows for other runs to read) |
| [`out/used.md`](out/used.md) | Each used or maker-refurbished listing: seller and its marketplace record, condition, maker service, software, aluminum |
| [`reads.csv`](reads.csv) | Every page opened through the Pi rig: time, URL, result, what it showed. Three PDFs (Mastrex's catalog and AO Metal's two data sheets) were fetched from the runner instead; their rows say so |
| [`img/`](img) | The two block screenshots |
| [`reads/`](reads) | The ECB reference rates used |
| [`edison/`](edison) | The Edison literature check: query, answer, references, artifact and full trajectory |
| [`tianhong/`](tianhong/README.md) | The maker behind the Mastrex MX100, MX120 and MX150 (Tianhong Laser's LM-M100D Lite, LM-M100D and LM-M150), its own prices, the landed and all-in cost in CB 154, and what a direct import lacks (PR 294). It adds the three `N-TH-` rows to `options.csv` (54 rows now); the LM-M100D Lite bought from its maker joins the front if documented, and only if the maker has an FDA laser product report for it |

Run: `git fetch origin claude/pareto-safety-20261212` (for the gate until the branches merge), then
`python3 commercial.py`.
