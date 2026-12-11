# FT-1: PRC-made candidates for the laser and the other parts (2026-12-11)

For [PR #294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294) (issue #260), asked on PR 294 on 2026-12-11.
It adds to the sourcing run started earlier the same day, whose report is `2026-12-11-laser-and-used-parts.md` in this folder.
That run left PRC-made lasers out. This file adds the PRC-made candidates and doesn't repeat that run's reads.

**Status: work in progress.** The laser section is read. The other parts follow in the next push.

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
  to select one model in a maker's own comparison table and to dismiss one cookie banner.
- **Data sheets:** public PDF data sheets were fetched through the same tunnel and read as text.
- **What wasn't done:** nobody was contacted, nothing was put in a cart, and no form was filled in.
- **Bot checks:** none was clicked or solved, and no site was retried after one (the list is at the end).
- **Times:** all read times are UTC on 2026-12-11.

## 1. PRC-made laser candidates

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
M² 1.1 and 1070 nm, with a 3.9 mm Rayleigh range. Every PRC candidate is specified at **1080 ± 5–10 nm**. With the
same 5 mm beam:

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
- 6.8 mm from a 10 µm core;
- 5.7 mm from a 14 µm core;
- 5.1 mm from a 20 µm core;
- 4.4 mm from a 25 µm core.

These are estimates, from D ≈ 2·f·M²λ/(π·w), with the mode field taken from a step-index fiber of NA 0.065–0.08. They fit
the head's 25 mm aperture and the Ø18 entrance (CAD estimate).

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
- **Serial or fieldbus.** Raycus and BWT state "RS232/AD" (serial and analog). GW states no interface. Maxphotonics'
  Elite states digital I/O, with EtherCAT or PROFINET as options. Each maker's protocol needs its own driver beside
  `hw/ipg.py`.
- **Analog power input.** The RTC4's 0–10 V output and closed-loop control both need one. Raycus and BWT state "AD";
  ask Maxphotonics whether the Elite MFSC 500 has one.
- **Gate.** BWT states a 5 kHz maximum modulation and GW 10 kHz (response < 25 µs). Raycus's resellers state 20 kHz and
  Maxphotonics 50 kHz. Vector-end gating needs about 100 µs or better: ask for the rise and fall times.
- **Interlock.** None of the pages read gives the interlock's channels. If a unit has only one loop, the G9SE-201's
  second channel has to cut something else, for example the laser's 24 V enable or a contactor on its mains feed. Check
  that against the unit's manual before wiring. Maxphotonics states Performance Level d for the Elite, which usually means
  a two-channel safety input.
- **Back-reflection protection.** None of the pages states it. Ask each maker, as for the used IPG: aluminum at focus
  returns a large share of the beam.

### Ranked candidates

The order follows the earlier run's request: beam quality first, then the fit to the scan head, the beam path and the
control plan, then cooling and mains, then how fast a working unit can be in hand, then the seller and the price. The
earlier run's own report hadn't landed when this was written, so the two tables can be merged on the columns below.

| Rank | `parts.csv` | Laser | Power, beam | Fiber, output | Cooling | Mains | Control | Price; time to a working unit | Seller; reputation | Source (read UTC) |
|---|---|---|---|---|---|---|---|---|---|---|
| **1** | L1p1 | **Maxphotonics Elite MFSC 500**, new | 500 W, **M² ≤ 1.1 at a 10 µm core** (maker's page), 1080 ± 10 nm, 5–100 %, ±1 % over an hour; sold "for precision 3D printing" | QBH or QCS; length not stated | **water** | single-phase 220 V, 1.5 kW typical (about 7 A) | digital I/O, EtherCAT or PROFINET optional; modulation ≤ 50 kHz; analog input not stated | **by quote** (no price published); lead time not published | the maker, Shenzhen (made in the PRC). US office in Westborough, MA; 2-year warranty (extendable to 5); CE, FDA, ETL, PL-d | [maxlasers.com](https://en.maxlasers.com/products/elite-mfsc-500) (15:59–16:00) |
| **2** | L1p2 | **BWT Ventus BFL-ACW500-1**, new | 500 W, **14 µm core**, M² not stated ("close to the diffraction limit"), 1080 ± 10 nm, 10–100 %, < 3 % over 2 h | QBH or QCS, 8 m; **the QBH needs N₂ or Ar at ≥ 10 L/min** (the box's argon will do) | **air** | single-phase 220 ± 20 V, 50/60 Hz, 1.8 kW (about 8 A) | **RS-232 and analog (AD)**; modulation ≤ 5 kHz | **by quote**; lead time not published | the maker (BWT, Beijing; the data sheet is BWT Tianjin's). Laser 10 kg plus a 3 kg supply | [bwt-bj.com product page](https://www.bwt-bj.com/en/content/details79_7207.html) and [data sheet PDF](https://www.bwt-bj.com/en/Upload/File/202603/1b52b7f1af184422add4b82c43478bd7.pdf) (16:04–16:05) |
| **3** | L1p3 | **Raycus RFL-C500/B/15/W**, 2018, "New or Like New", used | 500 W; the listing says "TEMoo"; Raycus's RFL-C500 has a 25 µm core, "M² below 1.3" or "beam quality 1.1" (unit not given) on two resellers' pages | QBH, 10 m (the listing) | **water** | 220–240 VAC (the listing); single-phase per Raycus's resellers | RS-232 and analog ("external RS232, external AD") per a reseller; modulation 20 kHz | **$5,000 asking** (new $12,000); in Pittsburgh, PA, so freight in days (estimate) | **Laser Resale** (US broker) listing #7529; seller not named; undated. **Only "Manual" is ticked** under included extras: no warranty, not demonstrable | [laserresale.com 7529](https://www.laserresale.com/?fa=app.view&it=7529) (16:06; screenshot 16:13); spec: [sannylaser.com](https://www.sannylaser.com/products/raycus-rfl500) (16:09), [soar-laser.cn](https://www.soar-laser.cn/en/product/rfl-c500) (DuckDuckGo snippet, 15:56) |
| 4 | L1p4 | **GW Laser YLLS-500-F**, new | 500 W, **M² ≤ 1.3, 20 µm core**, 1080 ± 10 nm, 1–100 %, < 5 % | RQB or QBH, 10 m | **air** | AC 220 V, 50/60 Hz | modulation ≤ 10 kHz, response < 25 µs; interface not stated | **by quote** | the maker, Shanghai (Qingpu District) | [gwlaser.tech id 223](https://www.gwlaser.tech/en/productCenter/productDetails?id=223) (16:05) |
| 5 | L1p5 | **GW Laser YLLS-500-W**, new | 500 W, **M² ≤ 1.4, 14 µm core**, 1080 ± 10 nm | QBH, 5 m | water (1.3 kW, 10 L/min) | **220 VAC, 50 Hz** (60 Hz not stated: ask), < 1.4 kW | modulation ≤ 10 kHz, response < 25 µs | **by quote** | the maker, Shanghai | [gwlaser.tech id 204](https://www.gwlaser.tech/en/productCenter/productDetails?id=204) (16:00) |
| 6 | L1p6 | **JPT YDFLC-500-L2-W**, new | 500 W "single-module water-cooled"; JPT publishes no M² or core; resellers call it "single mode" | QBH | water (the Alibaba title offers air-cooled too) | not stated | not stated | **$3,300–4,850** on Alibaba, **"Delivery by Mar 12"** | Shenzhen DaPeng Laser Equipment Co., Ltd. on Alibaba: 5 years, 4.8/5 (18 reviews); maker JPT, Shenzhen | [en.jptoe.com](https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-rack-500-6000w) (15:59); Alibaba search page (16:02) |

**Not ranked:**
- **Used IPG YLR-500-WC sold from Guangdong** ([eBay 405373075471](https://www.ebay.com/itm/405373075471)). The listing's
  title says "Single-mode 14μm Core", and its item specifics give "Country of Origin: China" (from DuckDuckGo's result,
  16:03). The execution plan read it at US $7,000 + $500 with no returns ([`../execution-plan.md`](../execution-plan.md),
  02:50). Since 2026-12-11 the PRC seller no longer rules it out, but the lack of returns still does. It wasn't re-read:
  eBay refused the tunnel this time (below).
- **Raycus RFL-C330-LM**, 15 new in box from 2021, $3,100 each, in eastern Massachusetts
  ([Laser Resale 7955](https://www.laserresale.com/?fa=app.view&it=7955), 16:07). It is 350 W, under the 400 W floor, and
  runs on 48 V DC at up to 30 A.
- **Maxphotonics MFSC 500W**, the cutting version. Its sheet gives M² 1.3 on 20 µm and 1.8 on 50 µm (above). The Elite is
  the one to ask for.
- **Alibaba, "MAX Single Mode CW Source 500W-2000w"**, $999–1,299 from Nanjing Aurora Laser Technology (8 years, 4.9/5,
  13 reviews; 16:02). The title mixes "single mode" with 2,000 W and "SPI", so it is treated as single-module until the
  seller gives M² and core.
- **Raycus's "500W Single Module CW 3D Printing Fiber Lasers"** on Raycus's own Made-in-China store. Made-in-China
  showed a Cloudflare check, so the specifications weren't read. Ask Raycus for it with the M² and core in writing.
  Raycus's English site lists no CW laser under 1,200 W (15:56–15:57).
- **PRC-built IPG units:** none found. IPG's PRC subsidiary, IPG Photonics (Beijing) Fiber Laser Technology, handles
  marketing, application development, system integration, sales and service. Its Wuhan office (2015) holds an
  application lab, a repair lab and a spares center ([Laser Focus World China](https://www.laserfocusworld.com.cn/DeIN.asp?id=2982),
  16:09). The IPG units sold from the PRC are therefore most likely made in the US or Germany. Read the label anyway.
- **AliExpress and Cloudray:** AliExpress had pump diodes and modules, not complete 500 W CW lasers. Cloudray's smallest
  CW laser is 1.5 kW. Both read 16:01–16:06.

![Maxphotonics' page for the Elite MFSC 500 (16:12)](2026-12-11-prc/max-elite-500-specs.png)

![BWT's data sheet for the Ventus BFL-ACW500-1, page 2, cropped (read 16:05)](2026-12-11-prc/bwt-ventus-bfl-acw500-1.png)

![Laser Resale listing 7529, cropped to the listing (16:13)](2026-12-11-prc/laserresale-7529-raycus-rfl-c500.png)

### Why the top pick fits, and what it changes

**Maxphotonics' Elite MFSC 500 is the only PRC unit found whose maker states M² ≤ 1.1.** That is the same beam quality as
the planned IPG (M² < 1.1), on a 10 µm core. Max sells it for powder-bed printing and states ±1 % power over an hour. With
a 5 mm beam it gives the design's 77 µm spot.

What it changes:
- **A QBH collimator.** About f = 35–40 mm gives 5 mm. A stock f = 50 mm gives about 6.8 mm, which is fine for the head
  and gives a smaller spot.
- **A chiller.** It is water-cooled, so `parts.csv` L10's chiller is needed, on its own circuit.
- **A new driver.** It uses digital I/O or a fieldbus, so it needs a driver in `control/`, and the analog power input has
  to be confirmed.

It runs on the same single-phase 220 V class supply as the IPG, at about 7 A.

**BWT's Ventus is the pick if the chiller or its circuit is the problem.** It is air-cooled and on a 14 µm core, with
RS-232 and analog control. Its M² isn't published, and its 5 kHz modulation limit needs checking against the gating.

**The used Raycus at Laser Resale is the fastest, but the least certain.** It is in the US now, at $5,000. Its 25 µm core
and unconfirmed M² make it the least sure fit, and the listing offers no warranty.

None of the three has a published lead time.

## 2. PRC-made alternatives for the other parts

*Being read; next push.*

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

To BWT and GW Laser:
- the Ventus's and the YLLS-500's M²;
- GW's 60 Hz rating.

To Laser Resale's seller (#7529):
- the hours on the unit;
- a power test at 10–100 %;
- the label's photo (country, date, serial);
- why "Warranty" and "Demonstratable" are not ticked;
- whether it can be returned.

## 4. Sites that stopped this run

None of these was clicked through or retried. Each has one screenshot, which is not committed.

| Site | What it showed | Time |
|---|---|---|
| Google | "Verifying your request" on the second search. DuckDuckGo was used after; Bing returned results unrelated to the query | 15:55 |
| eBay (ebay.ca) | an eBay error page, HTTP 403. eBay was not used again in any of its domains | 16:01 |
| Made-in-China | Cloudflare "Just a moment..." | 16:00 |
| Alibaba | "CAPTCHA Verification" on the second search | 16:02 |
| ManualsLib | Cloudflare "Just a moment..." (the Raycus RFL-C manual) | 16:08 |
| Maxphotonics' brochure | a download form that asks for contact details, so not opened | 16:00 |

## 5. Not done

- Nothing was bought, quoted or asked, and no seller or maker was contacted. Section 3's questions are for Sterling.
- No PRC laser's price or lead time was read from its maker: all of them quote on request.
- eBay, Alibaba and Made-in-China refused the tunnel, so their PRC listings weren't read this time.
- No maker's interface manual was read: ManualsLib's copy sat behind a check, and Maxphotonics' brochure behind a form.
  The control notes above come from the makers' data pages.
- The collimated beam diameters and spot sizes are estimates. Measure the beam before the first build.
