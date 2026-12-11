# FT-1: PRC-made candidates for the laser and the other parts (2026-12-11)

For [PR #294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294) (issue #260), asked on PR 294 on 2026-12-11.
It adds to the sourcing run started earlier the same day, whose report is
[`2026-12-11-laser-and-used-parts.md`](2026-12-11-laser-and-used-parts.md) in this folder (on
`claude/ft1-laser-sourcing-20261211` until it merges). That run left PRC-made lasers out. This file adds the PRC-made
candidates, scores them on that run's ranking scheme (its §2), and doesn't repeat its reads.

## The decision

On 2026-12-11 Sterling answered the desktop LPBF README's open question 1 ("Is a PRC fiber laser acceptable on the
intended funds?") with "PRC parts can be considered", and asked for the same rule on PR 266's machine. Until then:
- decision 3 in PR 266's `decisions.md` (2026-12-09) ruled out PRC-made lasers, new or used;
- D8 item 3 (also 2026-12-09) ruled out PRC-made optics and control electronics.

Both are lifted:
- **PR 266's branch:** recorded as `decisions.md` D9, with README §7 and `cost-scenarios.md`
  ([PR #373](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/373));
- **this branch:** recorded in [`execution-plan.md`](../execution-plan.md).

**Country of manufacture is still recorded for every part.** For a used laser, read it off the rating label before paying.
A PRC-made part is judged on its specifications like any other.

## How it was read

- **The rig:** the lab Pi rig from `CLAUDE.md`: headed Chrome on the runner's virtual display, DevTools on loopback, and all
  traffic through the CubXL Pi over an SSH SOCKS tunnel. `rig.sh check`: the tunnel exits via **AS6510, Brigham Young
  University**.
- **How the pages were driven:** Playwright over CDP opened the pages and read their text. Its only other actions were
  to select one model in a maker's own comparison table and to dismiss one cookie banner. A second tab read the other
  parts (§2) under the same rules, 16:09–16:23.
- **Data sheets:** public PDF data sheets were fetched through the same tunnel and read as text.
- **What wasn't done:** nobody was contacted, nothing was put in a cart, and no form was filled in.
- **Bot checks:** none was clicked or solved, and no site was retried after one (the list is in §4).
- **Times:** all read times are UTC on 2026-12-11. Every page and PDF read is listed in
  [`2026-12-11-prc-reads.csv`](2026-12-11-prc-reads.csv) (116 reads, 15:54–16:41).

## 1. PRC-made laser candidates

### Short answer

1. **No PRC laser passes every gate of the earlier run's scheme today.** The ones whose maker states a single-mode beam
   are sold by quote, and the ones with a price don't state single mode. So the earlier run's order stands: L1's own unit
   at OCO Industrial ($2,099.99) first, Laser Resale's IPG YLR-500-AC-Y11 ($14,000) second.
2. **Three PRC makers sell a 500 W laser for metal 3D printing at M² ≤ 1.1**, the earlier run's single-mode gate:
   - Maxphotonics' Elite MFSC 500, on a 10 µm core (the maker's page);
   - Raycus's RFL-C500AM, on a 14 µm core (a German distributor's data sheet). The sheet also lists back-reflection
     protection, and Ethernet, RS-232 and analog control;
   - Huaray's YFCW500, on a 14 µm core (the maker's page). It switches in under 15 µs.

   All three are water-cooled and sold by quote. Ask all three.
3. **Where a quote would put them.** Before price, Maxphotonics' Elite scores 9 of the scheme's other 12 points.
   - At up to $4,000 for the laser (≤ $6,000 with freight and a chiller, before duty), it scores 11. Only L1's own unit
     would rank above it.
   - At up to $16,000, it scores 10 and ties the YLR-500-AC. The tie goes to the lower total cost.
4. **Ask BWT about its Ventus if the chiller is the problem.** It is air-cooled, takes 200–240 V at about 8.7 A on 208 V,
   and its interface is documented: two safety loops and analog power. It scores 10 of 12 before price, the most of any
   PRC unit. BWT doesn't state its M², though (14 µm core).
5. **The only PRC laser with a price in the US is a used Raycus RFL-C500 at Laser Resale** ($5,000, Pittsburgh). It
   fails the single-mode gate: resellers give its model M² < 1.3 on a 25 µm core. Its listing offers no warranty and no
   demonstration. It scores 6 of 14.
6. **No PRC-built IPG laser was found.** The IPG YLR-500-WC units sold from the PRC (five on eBay, $5,999–7,370 in the
   earlier run's reads) weren't re-read here, because eBay refused this run's tunnel.

### Why "single module" isn't "single mode"

The PRC makers sell 500 W "single-module" lasers for cutting and welding. Single-module describes the package: one
pump-and-gain module instead of several combined ones. It says nothing about the beam. Maxphotonics' own sheet for its
cutting MFSC 500W makes the point: **M² 1.3 on a 20 µm delivery fiber, 1.8 on a 50 µm one**
([DirectIndustry PDF page](https://pdf.directindustry.com/pdf/maxphotonics-co-ltd/mfsc-500w-single-module-cw-fiber-laser/157735-947207.html),
16:10). Resellers call the same units "single mode".

So every candidate below needs two things in writing before it's bought: **M²** (or BPP, with its unit) and **the
delivery fiber's core diameter**, both from the unit's own test report.

### What the beam path needs

`process/` designs FT-1 around a 5 mm collimated beam on the f = 254 mm LINOS lens. That gives a 76 µm spot (1/e²) at
M² 1.1 and 1070 nm, with a 3.9 mm Rayleigh range. Every PRC candidate is specified at **1080 ± 5–10 nm**, against the
earlier run's 1070 ± 10 nm. With the same 5 mm beam:

| M² | Spot (1/e², 1080 nm) | Rayleigh range |
|---|---|---|
| 1.1 | 77 µm | 3.9 mm |
| 1.3 | 91 µm | 4.6 mm |
| 1.4 | 98 µm | 5.0 mm |
| 1.8 | 126 µm | 6.4 mm |

The spot scales with M² × λ, and the Rayleigh range with M² × λ as well. PR 266's `optics.md` puts the process window at
about 320 W on a 96 µm spot. A unit with M² ≤ 1.3–1.4 at 500 W stays inside what the design has studied, but
`process/`'s starting set (255 W, 1.25 m/s on 73 µm) has to be re-tuned. At M² 1.8 the spot is too large for
the 5 mm beam: a 7.5 mm beam would bring it back to about 84 µm, with a shorter Rayleigh range (`process/` §1.2).

**A QBH collimator is needed.** Every PRC candidate ends in a QBH (or QCS) connector, not IPG's affixed 5 mm collimator.
A standard f = 50 mm QBH collimator would give roughly:
- 5.6–6.8 mm from a 10 µm core;
- 5.2–5.8 mm from a 14 µm core;
- 5.1 mm from a 20 µm core;
- 4.4 mm from a 25 µm core.

For exactly 5 mm, f ≈ 40–45 mm suits a 10–14 µm core and f ≈ 55–57 mm a 25 µm core. These are estimates, from
D ≈ 2·f·M²λ/(π·w), with the mode field taken from a step-index fiber of NA 0.065–0.08. All of them fit the head's 25 mm
aperture and its Ø18 entrance (CAD estimate). §2 has a PRC collimator (`parts.csv` L2p1).

Two more effects of the 1080 nm wavelength:
- **Coatings.** The hurrySCAN 25's mirrors and the LINOS lens are coated for 1064 nm, and the chamber window has a
  broadband NIR II coat. 1080 nm is 16 nm from the design wavelength, so check the coating curves of the head and the
  cover slide.
- **Focus.** Measure the focus again on the first day.

### What changes in the control plan

`control/README.md` is written for IPG's interface:
- the RS-232 command set (`EMON`, `STA` and so on) in `hw/ipg.py`;
- an analog power input (1–10 V) and a gate input (≤ 50 kHz, about 20 µs);
- two interlock loops, one per G9SE-201 output channel.

The PRC candidates differ:
- **Serial or fieldbus.** Raycus and BWT state "RS232/AD" (serial and analog), and Raycus's RFL-C500AM adds Ethernet.
  GW and Huaray state no interface. Maxphotonics' Elite states digital I/O, with EtherCAT or PROFINET as options. Each maker's protocol needs its own
  driver beside `hw/ipg.py`.
- **Analog power input.** The RTC4's 0–10 V output and closed-loop control both need one. Raycus and BWT state "AD";
  ask Maxphotonics and Huaray.
- **Gate.** BWT states a 5 kHz maximum modulation and GW 10 kHz (response < 25 µs). Raycus states 20 kHz (the RFL-C500AM's
  data sheet) and Maxphotonics 50 kHz. Huaray states switching in under 15 µs and a power ramp settable in 0.01 ms steps. Vector-end
  gating needs about 100 µs or better: ask for the rise and fall times.
- **Interlock.** If a unit has only one loop, the G9SE-201's second channel has to cut something else, for example the
  laser's 24 V enable or a contactor on its mains feed. Check that against the unit's manual before wiring.
  Maxphotonics states Performance Level d for the Elite, which usually means a two-channel safety input.
- **Back-reflection protection.** Only the RFL-C500AM's data sheet lists it ("anti-reflection"), with no limits. Ask
  each maker, as for the used IPG: aluminum at focus returns a large share of the beam.

**BWT's interface, from its manual.** BWT's public download portal has the manual for its 1–1.5 kW air-cooled CW lasers
(BFL-ACW10S-1 and BFL-ACW15S-2, V1.0; [portal](http://gxshdownload.bwt-tj.com:8770/BWT11/V1.html), read 16:17). It
doesn't have the 500 W Ventus's own manual. The 500 W data sheet gives the same "RS232/AD" control, so the 1–1.5 kW
manual is probably a fair guide, but check it on the unit.

| Signal | DB25 pins (ACW10S/15S manual) | What it means for FT-1 |
|---|---|---|
| Analog power | 15 and 14: 1–10 V = 10–100 %, at most 10.3 V | the RTC4's 0–10 V output fits, as with IPG's 1–10 V |
| Modulation (gate) and enable | 21 and 8, 19 and 6: high level 18–24 V, ≥ 5 mA | **24 V logic.** The RTC4's 5 V LASERON needs a 5 V to 24 V driver, for example an optocoupler or a high-side switch |
| User interlock and user E-stop | 10 and 23, 5 and 18: two separate normally-closed loops | the G9SE-201's two output channels can take one loop each, as they do with IPG's two |
| Fault outputs | 7 and 20: closed on a fault, ≤ 1 A | into the Pi I/O node, like IPG's alarm |
| Serial | DB9, RS-232, 115,200 baud, 8N1, through BWT's PC software | the protocol isn't public: ask for it, or run the laser on the DB25 alone |

Two timings from the same manual: the laser accepts the analog signal 5 s after power-on, and after a fault it needs 20 s
off before it is powered again.

**Raycus's interface (a reseller's summary, not the manual).** The Raycus RFL-C series manual sits behind bot checks on
ManualsLib and Manualzz. One reseller's page describes the 25-pin control connector
([fiberlasersource.com](https://www.fiberlasersource.com/raycus-laser-software-download-manual), 16:18):
- 0–10 V analog power ("AD" mode) or 8-bit digital power;
- a PWM gate;
- an interlock loop, which the chiller's alarm is wired into;
- RS-232 diagnostics through Raycus's software.

The pin numbers on that page don't agree with each other, so take the functions from it and the pins from the unit's
own manual.

### Ranked candidates, on the earlier run's scheme

The earlier run's §2 sets five gates, then scores each unit 0–2 on seven criteria (14 points at most). This file uses
them unchanged, except:
- **the "not PRC-made" gate** is lifted (2026-12-11);
- **the wavelength gate:** the PRC units are at 1080 ± 5–10 nm. They are counted as passing, with the coating check
  above;
- **new units from their maker** score 2 for evidence that the unit lases (makers ship each unit with a test report:
  ask for it) and 2 for the seller;
- **units sold by quote** have no cost score yet, so their scores are out of 12 until a quote arrives.

The earlier run doesn't rank a unit that misses a gate, and every PRC unit misses at least one. So this table puts the
single-mode gate first: M² ≤ 1.1 on a maker's page or a distributor's data sheet, then no M² stated, then a stated M²
above 1.1. Next come the price gate and then the score. Raycus's and Huaray's scores tie, and the earlier run breaks ties
on cost, which isn't known yet. Raycus's goes first: its data sheet covers the analog input, RS-232 and back-reflection
protection that `control/` needs, and Huaray's page covers none of them. The two gates that matter here:
- **SM:** single-mode by the maker's specification (M² ≤ 1.1);
- **Price:** a readable price today, in the US or the EU.

Every unit below passes the other gates: a CW fiber laser from an established maker, at 500 W.

| Rank | `parts.csv` | Unit | Gates missed | Delivery end | Lases | Recourse | Seller | Cooling | Mains | Cost | Score |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | L1p1 | **Maxphotonics Elite MFSC 500**, new | Price (by quote) | 1: QBH or QCS | 2 | 2: 2-year warranty | 2 | 1: water | 1: 220 V, range not stated | – | **9 of 12** |
| 2 | L1p8 | **Raycus RFL-C500AM**, new | Price (by quote; a distributor in Germany) | 1: QBH or QCS | 2 | 1: not stated | 2 | 1: water | 1: 230 V ± 10 %, so 208 V is at the bottom edge | – | **8 of 12** |
| 3 | L1p7 | **Huaray YFCW500**, new | Price | 1: connector not stated | 2 | 1: not stated | 2 | 1: water | 1: not stated | – | **8 of 12** |
| 4 | L1p2 | **BWT Ventus BFL-ACW500-1**, new | SM (M² not stated), Price | 1: QBH or QCS | 2 | 1: not stated | 2 | **2: air** | **2: 200–240 V, 1.8 kW** | – | **10 of 12** |
| 5 | L1p3 | **Raycus RFL-C500/B/15/W**, used, Laser Resale 7529 | SM (resellers give the model M² < 1.3) | 1: QBH | 0: nothing offered | 0: no warranty | 2: broker | 1: water | 1: 220–240 V listed; ask about 208 V | 1: $7,000 with freight and chiller | **6 of 14** |
| 6 | L1p4 | **GW Laser YLLS-500-F**, new | SM (M² ≤ 1.3), Price | 1: RQB or QBH | 2 | 1: not stated | 2 | 2: air | 1: 220 V, range not stated | – | 9 of 12 |
| 7 | L1p5 | **GW Laser YLLS-500-W**, new | SM (M² ≤ 1.4), Price | 1: QBH | 2 | 1: not stated | 2 | 1: water | 1: 220 V, 50 Hz stated | – | 8 of 12 |
| 8 | L1p6 | **JPT YDFLC-500-L2-W**, new, on Alibaba | SM (none stated), Price (in the PRC) | 1: QBH | 0: listing not opened | 1: terms not read | 1: 5 years, 18 reviews | 1: water | 1: not stated | 1: $5,300–6,850 with freight and chiller, before duty | 6 of 14 |

**Where a quote would put them in the earlier run's list.** Its ranks 1–3 score 12, 10 and 8. The thresholds below
count $500 for freight and $1,500 for a chiller on the water-cooled units, as that run does:
- **Maxphotonics' Elite:** up to $4,000 for the laser gives 11, so second after L1's own unit. Up to $16,000 gives 10,
  level with the YLR-500-AC ($14,500 with freight); the tie goes to the lower total.
- **Raycus's RFL-C500AM and Huaray's YFCW500:** up to $4,000 gives 10, level with the YLR-500-AC. Up to $16,000 gives
  9, between ranks 2 and 3.
- **BWT's Ventus,** if BWT states M² ≤ 1.1: up to $5,500 gives 12, level with L1's own unit. L1's unit still wins the
  tie at about $4,100 with freight and a chiller. Up to $17,500 gives 11.

US duty on PRC-origin goods comes on top of all of these. Its rate wasn't checked.

### Specifications as read

| Rank | `parts.csv` | Laser | Power, beam | Fiber, output | Cooling | Mains | Control | Price; time to a working unit | Seller; reputation | Source (read UTC) |
|---|---|---|---|---|---|---|---|---|---|---|
| **1** | L1p1 | **Maxphotonics Elite MFSC 500**, new | 500 W, **M² ≤ 1.1 at a 10 µm core** (maker's page), 1080 ± 10 nm, 5–100 %, ±1 % over an hour; sold "for precision 3D printing" | QBH or QCS; length not stated | **water** | single-phase 220 V, 1.5 kW typical (about 7 A) | digital I/O, EtherCAT or PROFINET optional; modulation ≤ 50 kHz; analog input not stated | **by quote** (no price published); lead time not published | the maker, Shenzhen (made in the PRC). US office in Westborough, MA; 2-year warranty (extendable to 5); CE, FDA, ETL, PL-d | [maxlasers.com](https://en.maxlasers.com/products/elite-mfsc-500) (15:59–16:00) |
| **2** | L1p8 | **Raycus RFL-C500AM**, new | 500 W, **M² < 1.1 on a 14 µm core**, "singlemode", 1075–1085 nm, 10–100 %, instability < 1.5 %; sold for 3D printing, with "anti-reflection" | QBH or QCS, 5 m | **water** | **230 V ± 10 % AC** | **Ethernet, RS-232 and analog (AD)**; modulation ≤ 20 kHz | **by quote** | Raycus, Wuhan. The data sheet is Innotech Laser's (Hilden, Germany), so there is an EU distributor. Soar Laser, a PRC reseller, gives a 25 µm core instead: get the core in writing | [Innotech data sheet V1.0 (PDF)](https://www.innotech-laser.de/wp-content/uploads/2026/08/RFL-C500AM.pdf) (16:37); [soar-laser.cn](https://www.soar-laser.cn/product/rfl-c500am/) (16:25) |
| **3** | L1p7 | **Huaray YFCW500**, new | 500 W (the YFCW series runs 500–1,500 W), **M² < 1.1 on a 14 µm core**, 1080 nm, power fluctuation < 1 %. The page's title calls it a single-mode laser for 3D printing | not stated | **water** | not stated | **switching < 15 µs**; a power ramp settable in 0.01 ms steps; interface not stated | **by quote**; lead time not published | the maker, Wuhan Huaray Precision Laser Co., Ltd. (Wuhan); US presence not checked | [huaraylaser.com](https://www.huaraylaser.com/YFCW500-1500.html) (16:21). Its download center has no YFCW data sheet (16:21) |
| **4** | L1p2 | **BWT Ventus BFL-ACW500-1**, new | 500 W, **14 µm core**, M² not stated ("close to the diffraction limit"), 1080 ± 10 nm, 10–100 %, < 3 % over 2 h | QBH or QCS, 8 m; **the QBH needs N₂ or Ar at ≥ 10 L/min** (the box's argon will do) | **air** | single-phase 220 ± 20 V, 50/60 Hz, 1.8 kW (about 8.7 A at 208 V) | **RS-232 and analog (AD)**; modulation ≤ 5 kHz; 24 V gate and enable, and two safety loops (interlock and E-stop) in the manual of BWT's 1–1.5 kW air-cooled lasers | **by quote**; lead time not published | the maker (BWT, Beijing; the data sheet is BWT Tianjin's). Laser 10 kg plus a 3 kg supply | [bwt-bj.com product page](https://www.bwt-bj.com/en/content/details79_7207.html) and [data sheet PDF](https://www.bwt-bj.com/en/Upload/File/202603/1b52b7f1af184422add4b82c43478bd7.pdf) (16:04–16:05) |
| **5** | L1p3 | **Raycus RFL-C500/B/15/W**, 2018, "New or Like New", used | 500 W; the listing says "TEMoo". Raycus's RFL-C500 has a 25 µm core; two resellers give "M² below 1.3" and "beam quality 1.1" (unit not given) | QBH, 10 m (the listing) | **water** | 220–240 VAC (the listing); single-phase per Raycus's resellers | RS-232 and analog ("external RS232, external AD") per a reseller; modulation 20 kHz | **$5,000 asking** (new $12,000); in Pittsburgh, PA, so freight in days (estimate) | **Laser Resale** (US broker) listing #7529; seller not named; undated. **Only "Manual" is ticked** under included extras: no warranty, not demonstrable | [laserresale.com 7529](https://www.laserresale.com/?fa=app.view&it=7529) (16:06; screenshot 16:13); spec: [sannylaser.com](https://www.sannylaser.com/products/raycus-rfl500) (16:09), [soar-laser.cn](https://www.soar-laser.cn/en/product/rfl-c500) (DuckDuckGo snippet, 15:56) |
| 6 | L1p4 | **GW Laser YLLS-500-F**, new | 500 W, **M² ≤ 1.3, 20 µm core**, 1080 ± 10 nm, 1–100 %, < 5 % | RQB or QBH, 10 m | **air** | AC 220 V, 50/60 Hz | modulation ≤ 10 kHz, response < 25 µs; interface not stated | **by quote** | the maker, Shanghai (Qingpu District) | [gwlaser.tech id 223](https://www.gwlaser.tech/en/productCenter/productDetails?id=223) (16:05) |
| 7 | L1p5 | **GW Laser YLLS-500-W**, new | 500 W, **M² ≤ 1.4, 14 µm core**, 1080 ± 10 nm | QBH, 5 m | water (1.3 kW, 10 L/min) | **220 VAC, 50 Hz** (60 Hz not stated: ask), < 1.4 kW | modulation ≤ 10 kHz, response < 25 µs | **by quote** | the maker, Shanghai | [gwlaser.tech id 204](https://www.gwlaser.tech/en/productCenter/productDetails?id=204) (16:00) |
| 8 | L1p6 | **JPT YDFLC-500-L2-W**, new | 500 W "single-module water-cooled"; JPT publishes no M² or core; resellers call it "single mode" | QBH | water (the Alibaba title offers air-cooled too) | not stated | not stated | **$3,300–4,850** on Alibaba, **"Delivery by Mar 12"** | Shenzhen DaPeng Laser Equipment Co., Ltd. on Alibaba: 5 years, 4.8/5 (18 reviews); maker JPT, Shenzhen | [en.jptoe.com](https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-rack-500-6000w) (15:59); Alibaba search page (16:02) |

**Not ranked:**
- **IPG YLR-500-WC units sold from the PRC.** The earlier run read five on eBay (147623540855, 358609950640,
  366688661245, 396107965411, 405373075471) at $5,999–7,370 and passed them to this file. Two titles say "Single-mode
  14μm Core" and "TESTED OK". eBay refused this run's tunnel, so they weren't re-read or scored. One of them, 405373075471
  from Guangdong, was read by the execution plan at US $7,000 + $500 with no returns ([`../execution-plan.md`](../execution-plan.md),
  02:50). That would score 0 for recourse. Its item specifics give "Country of Origin: China" (DuckDuckGo's result,
  16:03). IPG made the YLR-400-WC that the earlier run read in Germany, even though its eBay specifics also said China, so
  read each unit's label.
- **SPI SP-400C, "new – open box"**, Siek, Germany ([eBay 133838245614](https://www.ebay.com/itm/133838245614)), €12,500
  or Best Offer + €800 shipping. The earlier run passed it here because its item specifics give the origin as China. SPI
  is a UK maker, so read the label. On the earlier run's notes, it scores 6 of 14:
  - delivery end 0 (not stated);
  - lases 0;
  - recourse 1 (14-day returns);
  - seller 2 (10,839 ratings, 99.9 %, since 2011);
  - cooling 1 (probably water, like the SP-400C-W at the earlier run's rank 5);
  - mains 1 (not read);
  - cost 1 (about $16,000–17,000 with a chiller, before duty; estimate).

  Its single-mode status isn't stated.
- **BCX BFSC-300/500-AM** (Shenzhen Baochenxin Laser Technology), an air-cooled laser made for additive manufacturing,
  with ±1 % short-term power stability and "fast switching". Its page gives no M², core or supply, and its data sheet
  sits behind a request button that wasn't clicked ([bcxlaser.com](https://www.bcxlaser.com/BFSC-air.html), 16:22–16:25).
  Its download center lists a leaflet for a 300 W compact version, not the 500 W one. It is worth asking about as an
  air-cooled printing laser.
- **Raycus RFL-C330-LM**, 15 new in box from 2021, $3,100 each, in eastern Massachusetts
  ([Laser Resale 7955](https://www.laserresale.com/?fa=app.view&it=7955), 16:07). It is 350 W, under the 400 W floor, and
  runs on 48 V DC at up to 30 A.
- **Maxphotonics MFSC 500W**, the cutting version. Its sheet gives M² 1.3 on 20 µm and 1.8 on 50 µm (above). The Elite is
  the one to ask for.
- **Alibaba, "MAX Single Mode CW Source 500W-2000w"**, $999–1,299 from Nanjing Aurora Laser Technology (8 years, 4.9/5,
  13 reviews; 16:02). The title mixes "single mode" with 2,000 W and "SPI", so it is treated as single-module until the
  seller gives M² and core.
- **Raycus's "500W Single Module CW 3D Printing Fiber Lasers"** on Raycus's own Made-in-China store. Made-in-China
  showed a Cloudflare check, so the specifications weren't read. It is probably the RFL-C500AM above. Raycus's English
  site lists no CW laser under 1,200 W (15:56–15:57).
- **Raycus RFL-C500AM ABP** (2022), a version with "dual laser emission" against spatter. Its printing beam is M² < 1.1
  ([Demark (Wuhan)](https://www.demarkchina.cn/info/raycus-500am-abp-3d-printing-laser-generator-68607861.html), a
  reseller, 16:38). The plain RFL-C500AM is enough for FT-1.
- **PRC-built IPG units:** none found. IPG's PRC subsidiary, IPG Photonics (Beijing) Fiber Laser Technology, handles
  marketing, application development, system integration, sales and service. Its Wuhan office (2015) holds an
  application lab, a repair lab and a spares center ([Laser Focus World China](https://www.laserfocusworld.com.cn/DeIN.asp?id=2982),
  16:09). The IPG units sold from the PRC are therefore most likely made in the US or Germany. Read the label anyway.
- **Demark (Wuhan) Technology** sells dismantled IPG optical modules (500–2,000 W), bench-tested, as repair parts, not
  complete lasers ([laserdmk.com](https://www.laserdmk.com/used-ipg-optical-modules), 16:27).
- **AliExpress and Cloudray:** AliExpress had pump diodes and modules, not complete 500 W CW lasers. Cloudray's smallest
  CW laser is 1.5 kW. Both read 16:01–16:06.

![Maxphotonics' page for the Elite MFSC 500 (16:12)](2026-12-11-prc/max-elite-500-specs.png)

![The RFL-C500AM's data sheet, from Innotech Laser's PDF, cropped (read 16:37)](2026-12-11-prc/raycus-rfl-c500am-datasheet.png)

![BWT's data sheet for the Ventus BFL-ACW500-1, page 2, cropped (read 16:05)](2026-12-11-prc/bwt-ventus-bfl-acw500-1.png)

![Laser Resale listing 7529, cropped to the listing (16:13)](2026-12-11-prc/laserresale-7529-raycus-rfl-c500.png)

### Mains and circuits

As in the earlier run's §6, which describes the circuits:

| Candidate | Supply (maker's spec or listing) | Laser outlet | Other circuits |
|---|---|---|---|
| Maxphotonics Elite MFSC 500 (1) | single-phase 220 V, 1.5 kW typical | circuit A (about 7 A at 208 V), if 208 V is in its range: ask | B, and C for the chiller |
| Raycus RFL-C500AM (2) | 230 V ± 10 % AC, so 207–253 V | circuit A. On 208 V it is 1 V inside the range: measure the outlet under load, or ask Raycus | B and C (water-cooled) |
| Huaray YFCW500 (3) | not stated | ask | B and C (water-cooled) |
| BWT Ventus (4) | single-phase 220 ± 20 V, 50/60 Hz, 1.8 kW | circuit A (about 8.7 A at 208 V, which is inside 200–240 V) | B only: air-cooled, so no chiller and no C |
| used Raycus RFL-C500 (5) | 220–240 VAC (listing); 200–240 V single-phase (Raycus's resellers) | circuit A, if it runs on 208 V: ask | B and C |
| GW YLLS-500-F (6) | AC 220 V, 50/60 Hz | circuit A, if 208 V is in its range: ask | B only (air-cooled) |
| GW YLLS-500-W (7) | 220 VAC, 50 Hz, < 1.4 kW | circuit A, if it runs on 208 V and 60 Hz: ask | B and C |
| JPT YDFLC-500-L2-W (8) | not stated | ask | B and C |

The PRC chiller in §2 (S&A CWFL-500DN) runs on 110 V, 60 Hz, so it suits circuit C. Its current wasn't read.

### Why the top picks fit, and what they change

**Maxphotonics' Elite MFSC 500 is the best-documented PRC unit with the design's beam.** Its maker states M² ≤ 1.1, the
same as the planned IPG (M² < 1.1), on a 10 µm core. Max sells it for powder-bed printing and states ±1 % power over an
hour. With a 5 mm beam it gives the design's 77 µm spot.

What it changes:
- **A QBH collimator.** About f = 40–45 mm gives 5 mm. A stock f = 50 mm gives about 5.6–6.8 mm, which still clears the
  head and gives a smaller spot.
- **A chiller.** It is water-cooled, so `parts.csv` L10's chiller is needed, on its own circuit.
- **A new driver.** It uses digital I/O or a fieldbus, so it needs a driver in `control/`, and the analog power input has
  to be confirmed.

It runs on the same single-phase 220 V class supply as the IPG, at about 7 A.

**Raycus's RFL-C500AM is the best documented after Maxphotonics.** Its data sheet gives M² < 1.1 on a 14 µm core,
back-reflection protection, Ethernet, RS-232 and analog control, and 20 kHz modulation, which is the closest of the PRC
units to what `control/` was written for. It is water-cooled and takes 230 V ± 10 %, so 208 V is at the bottom of its
range. A stock f = 50 mm collimator gives about 5.2–5.8 mm from its fiber. A distributor in Germany carries it.

**Huaray's YFCW500 has the beam and the fastest switching.** Its maker states M² < 1.1 on a 14 µm core and switching in
under 15 µs, and it sells the laser for 3D printing. Its page gives no supply, connector or interface, so ask for the
manual before comparing it with the other two.

**BWT's Ventus is the pick if the chiller or its circuit is the problem.** It is air-cooled and on a 14 µm core, with
RS-232, analog control and two safety loops. Its M² isn't published, and its 5 kHz modulation limit needs checking against
the gating.

**The used Raycus at Laser Resale is the fastest, but the least certain.** It is in the US now, at $5,000. Its 25 µm core
and the model's M² < 1.3 put it outside the single-mode gate, and the listing offers no warranty.

**Against the earlier run's picks.** L1's own unit at OCO ($2,099.99, with a 30-day guarantee) needs no change to the
beam path or the control code. It costs less than the cheapest PRC price read today (JPT's $3,300 on Alibaba, before
freight, duty and a chiller), so phone OCO first, as that run says. The PRC route matters if OCO's unit is gone. Then a
new Maxphotonics Elite or Huaray YFCW500, with the maker's warranty, competes with Laser Resale's used YLR-500-AC at
$14,000, which has no warranty. None of the PRC makers publishes a lead time.

## 2. PRC-made alternatives for the other parts

The second tab checked each part that the fast track left out or flagged for being PRC-made, and each part where a PRC
option might save money or time. Only one is a clear saving: the cover slides. The digitizer and the chiller are worth
weighing. For everything else, the current pick stays.

| `parts.csv` | Part (current pick) | PRC option found | Price; stock (read UTC) | Verdict |
|---|---|---|---|---|
| L8b slides → **L8bp1** | Ø100 × 1 mm fused-silica slides: University Wafer 1943, $67.98 ($37.95 at 5+), or Esco P140040, $122.49 | **WaferPro 4 in. fused-silica wafer, JGS2 grade**: Ø100.0 ± 0.2 mm, 1.0 mm, polished both sides, one flat. Origin not stated; JGS2 is a PRC grade name | **$24.50–30.00**, free US shipping; in stock ([waferpro.com](https://waferpro.com/product/4-inch-100mm-fused-silica-wafer/), 16:21) | **Take it.** The cheapest slide. The flat leaves about 47.3 mm of radius, still over the holder's Ø92 opening (estimate). Uncoated, like the current slides |
| MON5 → **MON5p1** | PXR15 sensor on eBay: $268.26 or Best Offer in the earlier run's re-read, arriving Dec 21–31 | the same PXR15 on AliExpress. Its maker is Changsha Pengxiang Electronic Technology (Changsha, PRC), and its piezo element is Fuji's, from Japan ([maker](https://www.ndttech.net/p_44/98.html), 16:09) | $304.19, free shipping, "fastest delivery in 7 days" ([AliExpress search](https://www.aliexpress.us/w/wholesale-PXR15.html?SearchText=PXR15), 16:10) | **If time matters.** About $36 more, a week or two sooner. The seller's rating wasn't read: the item page asks for a sign-in |
| MON5 preamp | used PAC 1220A, $169 | the PXR15I, with a built-in 40 dB preamp on a two-wire line; 40 dB preamps from Lianguitech and Soundwel | PXR15I: no price found off eBay ($809.10 there on 2026-11-28). The preamps are sold by inquiry (16:11–16:22) | Keep the 1220A. The PXR15I costs more than a PXR15 and a 1220A together |
| MON8 → **MON8p1** | PicoScope 4824A, $2,999, 8 channels on one clock | **Rigol DHO914S** (Rigol, Suzhou): 4 analog channels at 12 bits, 125 MHz, 50 Mpts, and 16 digital ones with the PLA2216 probe | **$769**, or $1,168 with the probe; "BACKORDERED" ([TEquipment](https://www.tequipment.net/Rigol/DHO914S/Digital-Oscilloscopes/), 16:13) | **Weigh it.** The five signals fit: photodiode, AE and power monitor as analog, gate and layer marker as digital. It saves about $1,800. But a bench scope captures windows rather than streaming a whole build, so check `control/README.md` §1 first. The Hantek 1008C's 100 kHz bandwidth is below the AE's 150 kHz |
| L10 → **L10p1** | a chiller, $100–1,500, if the laser is water-cooled | **S&A (TEYU) CWFL-500DN** (Guangzhou): made for 500 W fiber lasers; two loops (laser and optics); 1,800 W of cooling; 1-phase 110 V, 60 Hz | **$1,269–1,380** + freight (146 lb); not marked as US stock ([Sign-In Global](https://www.sign-in-global.com/products/26127/s_amp_a_cw_fl_500dn_industrial_water_chiller_for_cooling_500w_fiber_laser_1_09hp_ac_1p_110v_60hz.html), 16:19) | **Weigh it** with any water-cooled laser. Its current wasn't read. TEYU's own pages give no price |
| L2 → **L2p1** (only with a PRC laser) | IPG P30-001277, $495 | a QBH collimator: Wavelength (Nanjing) COL-D25-F50, f = 50 mm, Ø25 lens, water-cooled, 1030–1080 nm, to 3 kW | by quote ([wavelength-ir.com](https://www.wavelength-ir.com/water-cooled-fiber-laser-collimator-product), 16:18) | Needed with any PRC laser in §1. D8 had dropped this maker's COL-1070-D25-F30 for being PRC-made. Coherent's air-cooled f = 50 mm QBH unit (102870X01) is the non-PRC equivalent; its price wasn't read |
| L3 backup | a second used hurrySCAN 25, about $1,300 | Cloudray's SG7110, SG7210 and RC1001 (10 mm, XY2-100, $279–899); Greenstone's LC2820 (20 mm, water-cooled, "up to 2000 W", by quote); a QXCIVR HP10-2000 set on Amazon, $6,384 | ([Cloudray](https://www.cloudraylaser.com/search?q=galvo&type=product), 16:15–16:16; [Greenstone](https://www.greenstone-tech.com/machinery-equipment/lc2820-gst-high-power-galvo-scanner-20-mm-laser-input-aperture-water-cooled-xy2-100-for-2000-w-fiber-lasers), 16:16; Amazon, 16:22) | Keep the hurrySCAN. No page rates Cloudray's heads for CW at 400 W, so they are bench stand-ins only. Greenstone is a brand from 2024 |
| L4 backup | used LINOS f = 254 mm, $540 | Cloudray's quartz f-theta lens, F254, M85 thread, 175 × 175 mm field | $389, ships to the US ([Cloudray](https://www.cloudraylaser.com/products/cloudray-k9-m85-fiber-laser-f-theta-scan-lens-1), 16:17) | Keep the LINOS. Cloudray's lens is sold for 100 W lasers, so use it for fit and alignment only |
| L8b window | Edmund #29-606 or Esco, Ø100 × 5 mm | custom JGS1 windows (Chenyu Optics, Wavelength and others), by quote. MSE PRO's AR-coated windows stop at Ø50.8 mm | – (16:12–16:20) | Keep Edmund or Esco |
| L9 | EKSMA 990-0820, or Ophir BD5000W-BB-50 | none found: no dumps on AliExpress, and a 10 kW meter listed only on Made-in-China | – (16:14–16:21) | Keep the plan |
| S2 | Thorlabs LG1, $217.47 | Cloudray T9 goggles for 1064 nm | $57 ([Cloudray](https://www.cloudraylaser.com/products/cloudray-1064nm-style-a-fiber-laser-safety-goggles), 16:20) | Keep the Thorlabs. The page gives no OD or EN 207 rating at 1070 nm, and day 0 needs OD ≥ 5.3 |
| MON4 dichroic | Thorlabs DMSP1000, $331.76 | LBTEK DM10-1000SP | $284 + a $49 handling fee and freight ([WaveQuanta](https://waveqvanta.com/products/shortpass-dichroic-mirrors-dm10-1000sp), 16:22) | No saving |
| L5b | used RTC4 PCIe, $400 | JCZ marking cards (EZCAD) | $878 and $1,785 ([Cloudray](https://www.cloudraylaser.com/search?q=JCZ+control+card+fiber&type=product), 16:23) | No: they cost more, and the supervisor would need a new driver |

The new `parts.csv` rows (L1p7, L1p8, L2p1, L8bp1, L10p1, MON5p1, MON8p1) are at quantity 0 in FT-0, FT-1 and FT-1V, like
L1p1–L1p6, so `fast_track.py`'s totals don't change. MON5's own row already lists the PXR15 at quantity 1 in FT-1, with
a used R15α as its high end. The execution plan had excluded the PXR15 and PXR15I as PRC-made; since 2026-12-11 they are
candidates again.

## 3. Questions for the sellers and makers (for Sterling; none was sent)

To every PRC laser maker or seller above:
1. The unit's M² (or BPP with its unit) and the delivery fiber's core diameter and NA, from this unit's test report.
2. The price for one, with freight to Provo, UT 84602, and whether it can be quoted duties paid. The units are PRC-made,
   so US duties on PRC-origin goods apply; their rate wasn't checked here.
3. The lead time, and whether a unit is in stock in the US.
4. The control interface: an analog 0–10 V power input; the gate or modulation input's level, rise and fall time; the
   serial protocol's manual (RS-232, Ethernet or fieldbus); the interlock's channels; and the alarm outputs.
5. Back-reflection protection or a back-reflection alarm, and its limits, for welding and melting aluminum.
6. Mains: the allowed voltage range (is 208 V within it?), 60 Hz, the current, and the inrush.
7. Cooling: the chiller's capacity, flow and water temperature (water-cooled units), and the QBH's gas need (BWT).
8. The fiber's length and minimum bend radius, and whether the QBH can be ordered with a collimator.
9. Warranty and returns from the US, and whether the unit's FDA accession number covers its import.

To Maxphotonics:
- whether the Elite MFSC 500 has an analog power input;
- its delivery fiber's length;
- whether its US office can quote and ship.

To Huaray:
- the YFCW500's output connector, supply and control interface, and its manual;
- whether it sells to the US, and through whom.

To Raycus:
- the RFL-C500AM's core in writing (Innotech's data sheet says 14 µm, a PRC reseller 25 µm);
- the limits of its back-reflection protection, and its manual;
- whether it is sold in the US, or only through distributors such as Innotech Laser in Germany.

To BWT and GW Laser:
- the Ventus's and the YLLS-500's M²;
- GW's 60 Hz rating.

To BCX:
- the BFSC-500-AM's M², core, supply and interface.

To Laser Resale's seller (#7529):
- the hours on the unit;
- a power test at 10–100 %;
- the label's photo (country, date, serial);
- why "Warranty" and "Demonstratable" are not ticked;
- whether it can be returned.

## 4. Sites that stopped this run

None of these was clicked through or retried. Each bot check has one screenshot, which is not committed.

| Site | What it showed | Time |
|---|---|---|
| Google | "Verifying your request" on the second search. DuckDuckGo was used after; Bing returned results unrelated to the query | 15:55 |
| eBay (ebay.ca) | an eBay error page, HTTP 403. eBay was not used again in any of its domains | 16:01 |
| Made-in-China | Cloudflare "Just a moment..." | 16:00 |
| Alibaba | "CAPTCHA Verification" on the second search | 16:02 |
| ManualsLib | Cloudflare "Just a moment..." (the Raycus RFL-C manual) | 16:08 |
| Manualzz | "Manualzz Security Check" (the same manual) | 16:18 |
| AliExpress item pages | a sign-in pop-up before the seller's details, so only search results were used | 16:10 |
| Maxphotonics' brochure | a download form that asks for contact details, so not opened | 16:00 |
| BCX's data sheet | a request button rather than a link, so not clicked | 16:25 |

Two more sites didn't load, with no check shown: Raycus's own site (raycuslaser.com) timed out through the tunnel, and
alleriastore.com (a US seller of the S&A chiller) timed out once. Neither was retried in a loop.

## 5. Not done

- Nothing was bought, quoted or asked, and no seller or maker was contacted. Section 3's questions are for Sterling.
- No PRC laser's price or lead time was read from its maker: all of them quote on request. So no PRC laser has a cost
  score yet.
- eBay, Alibaba and Made-in-China refused the tunnel, so their PRC listings weren't read this time. That includes the
  five YLR-500-WC units that the earlier run passed to this file.
- Raycus's own site didn't load, so the RFL-C500AM's figures come from a German distributor's data sheet and a PRC
  reseller's page. The two disagree on the core (14 or 25 µm). BCX publishes no figures.
- Only BWT's interface manual was read, and that for its 1–1.5 kW air-cooled family. Raycus's manual sat behind checks on
  ManualsLib and Manualzz, and Maxphotonics' brochure behind a form, so their control notes come from data pages and a
  reseller's summary. Huaray's and GW's interfaces weren't found.
- The US duty rate on PRC-origin lasers and optics wasn't checked.
- In §2: AliExpress sellers' ratings, Coherent's collimator price and the S&A chiller's current weren't read.
- The collimated beam diameters and spot sizes are estimates. Measure the beam before the first build.
