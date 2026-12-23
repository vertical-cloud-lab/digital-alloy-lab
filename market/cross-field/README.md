# Who buys the six anchor parts outside aerospace, how many, and at what price

This is thread 1 of 5 of [DAL issue 569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569), from
[DAL issue 636](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/636). The folder covers six metal AM parts
from energy, medical implants and nuclear fission. For each part it estimates:

- who buys it, by customer type
- how many are made a year
- its price today, and the conventional route's price and lead time
- the incumbent supplier and process
- how hard qualification is
- what a new alloy or a faster qualification would be worth

It follows the aerospace wave's market thread ([issue 570](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/570),
[PR 591](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/591)). [`part_volumes.csv`](part_volumes.csv) uses the
same 46 columns, so the two tables can be stacked.

**Status: complete for this run (2026-12-23, 04:15 UTC); revised the same day for the issue 569 synthesis's checks C2,
C3 and C6** (the stand-in labels and the I1 regional count; no volume, price or value moved). Qualification cost and
time come from thread 3's `qualification/cross-field/summary.csv` (commit `2a570c9`; the file is unchanged since `ac33a1e`). Every number has a source key and a method. Estimates say "est." and show their arithmetic. What is
still weak is listed under [Gaps](#gaps-from-anchors_nextmd-closed-and-open) and [Open questions](#open-questions).

**Sibling threads:**
- [#637](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/637): assemblies and renders
  ([PR 641](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/641))
- [#638](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/638): qualification test matrix
  ([PR 642](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/642)). Its summary sets the qualification columns here.
- [#639](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/639): letters of intent
  ([PR 640](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/640))
- [byu-vcl#588](https://github.com/vertical-cloud-lab/byu-vcl/issues/588): twin campaigns. It reads the `all (total)` rows of
  `part_volumes.csv` from this branch.

## Files

| File | What it holds |
|---|---|
| [`part_volumes.csv`](part_volumes.csv) | One row per part and customer type, plus one `all (total)` row per part. Columns: units, prices, lead times, qualification, value columns, evidence, sources and method |
| [`sources.csv`](sources.csv) | Every source key with its title, organization, date, link and what it was used for |
| [`market_data.py`](market_data.py) | The typed-in numbers, their sources and the two supporting tables. Edit this file, not the CSVs |
| [`build_part_volumes.py`](build_part_volumes.py) | Computes every derived column, writes the CSVs and fills the generated tables in this README |
| [`rank_monte_carlo.py`](rank_monte_carlo.py) | How often each part ranks first by the value of faster qualification, with the audit's assumptions; `--benefit PART=USD` tests one benefit |
| [`i1_cage_makers.py`](i1_cage_makers.py) | Looks up the implants catalog's 122 interbody cage and VBR products in openFDA's 510(k) database (holder, city, state, decision dates) and in FDA's registration and listing data (the company's current site), and counts them by company |
| [`data/`](data/) | `e1_us_h2_fleet.csv` (US gas turbines with hydrogen plans), `n1_buyers.csv` (PWR and BWR buyers, starting with Palo Verde), `eia_reactors_2017.csv` (EIA's reactor table), `i1_cage_510k.csv`, `i1_cage_by_state.csv`, `i1_cage_clearances_by_year.csv` |
| [`edison/`](edison/) | The seven Edison literature queries and the Edison audit of the CSV: scripts, task ids, answers, metadata, full trajectories and every file Edison wrote |

Rebuild with `python market/cross-field/build_part_volumes.py`. Refresh the 510(k) tables with
`python market/cross-field/i1_cage_makers.py`, which needs network access to `api.fda.gov`.

## Summary

The units in each total row count different things. The second line of each part names them, and `unit_counted` in the CSV
defines them fully.

- E1, E2 and N1 count the part's whole family worldwide, by any route.
- I1 and I3 count US implants.
- N2 counts capsules put into US test reactors.

Prices are in 2025-2026 US dollars per part.

<!-- summary:start -->
| Part | Units/yr (low / **mid** / high) | Printed price per part | Conventional price | Lead time, printed vs conventional | Annual spend, mid | Qualification difficulty (1-5) | Yearly benefit of a qualified new alloy or process, mid | Value of a 40% faster qualification, mid |
|---|---|---|---|---|---|---|---|---|
| `E1-h2-burner` H2-ready premix burner<br>*counts premix burners, any route* | 12,605 / **20,920** / 32,760 | $9K / **$17.6K** / $35.4K | $10.8K / **$21.1K** / $42.5K | 4-10 wk vs 20-44 wk | $368M | 3 | $15.2M/yr | $19.4M |
| `I1-interbody-cage` porous Ti interbody cage<br>*counts metal interbody cages, US, any route* | 250,000 / **330,000** / 450,000 | $2K / **$3K** / $5K | $2K / **$3K** / $5K | 4-8 wk vs 4-12 wk | $990M | 3 | $7.34M/yr | $4.96M |
| `E2-cooled-vane` cooled row-1 vane segment<br>*counts row-1 vane segments, any route* | 19,800 / **33,800** / 65,600 | $26.5K / **$51.3K** / $92.2K | $26.5K / **$51.3K** / $92.2K | 8-16 wk vs 40-90 wk | $1.73B | 5 | $28.8M/yr | $41M |
| `N2-irradiation-capsule` irradiation-test capsule<br>*counts test-reactor capsules, US, any route* | 192 / **455** / 810 | $2.58K / **$8.02K** / $27.5K | $2.97K / **$11K** / $34.1K | 2-6 wk vs 8-26 wk | $3.65M | 2 | $2.4M/yr | $1.46M |
| `I3-patient-specific` patient-specific CMF plate<br>*counts patient-specific metal implants, US* | 850 / **2,250** / 5,650 | $4.65K / **$8.33K** / $15.2K | $1.3K / **$2.57K** / $4.71K | 1.5-4 wk vs 0-1 wk | $18.7M | 4 | $3.38M/yr | $2.11M |
| `N1-debris-filter` debris-filter bottom nozzle<br>*counts bottom nozzles and lower tie plates, world* | 16,900 / **19,030** / 21,200 | $3.16K / **$7.82K** / $15.2K | $3.16K / **$5.91K** / $10.5K | 6-12 wk vs 12-26 wk | $149M | 5 | $12.6M/yr | $32.5M |
<!-- summary:end -->

## What the numbers say

- **Ranked by the value of a 40 % faster qualification, the energy and fission parts lead.** In order: cooled vanes (E2),
  debris filters (N1), hydrogen burners (E1). Thread 3 puts their qualification at 1.8-4.4 years (E1), 1.8-5.3 years (E2) and
  3.3-9.3 years (N1), and a qualified alloy or process there is worth $13-29M a year. Cutting 40 % of that time and 20 % of
  its cost is worth $19-41M per part. The vanes are the hardest part to qualify (difficulty 5) and the biggest market by
  spend (about $1.7B a year at mid).
- **E2 and N1 are close, and the cost of a fuel failure decides between them.** N1's benefit counts about 21
  debris-related fuel failures a year worldwide (IAEA, 2006-2015), with 30 % of them avoided, at $2M each (EPRI's $1-5M).
  If a failure costs more than about $2.5M, N1's value of faster qualification passes E2's. Published estimates run from
  $1M to more than $20M a failure. The 30 % is the weakest input. In Westinghouse's tests its printed nozzle caught 96 % of
  debris, against 65 % for its conventional one, but no in-reactor results are public yet.
- **The spine cage (I1) is the biggest unit market but the smallest qualification prize of the big three.** Its numbers:
  - about 330,000 metal cages a year in the US, about $1B of hospital spend, more than half of them printed (est.)
  - qualification is a 510(k) of 11-29 months
  - a faster route is worth about $5M
  - the money is in line extensions (about 38 printed-cage clearances a year) and in the price contract printers compete
    on: $100-600 a cage, against a hospital price of $2,000-5,000
- **Capsules (N2) and patient-specific implants (I3) are small markets.** Each makes hundreds to a few thousand parts a year,
  at $4-19M of spend. Their value is per-part speed, not volume:
  - a capsule that prints in weeks is also a specimen of the alloy
  - a patient-specific plate is designed and checked one patient at a time
- **The region has buyers for four of the six parts:**
  - E1 and E2: the Intermountain Power Agency's IPP Renewed in Delta, Utah. Two Mitsubishi M501JAC units, 32 burners, 30 %
    hydrogen at start and 100 % by 2045.
  - N1: Arizona Public Service's Palo Verde. Three units of 241 assemblies, about 204 reload assemblies a year, Westinghouse
    fuel.
  - I1: 10 companies list cleared printed cages at sites in the region today (FDA's registration and listing data): Utah 4,
    Arizona 2, Colorado 1, Nevada 2 and Montana 1, with 12 products. By the address on each product's latest clearance
    the region has 8 companies and 9 products.
  - I3: the talus HDE holder in Englewood, Colorado (Paragon 28, now Zimmer Biomet).
- **Public prices are scarce.** No public per-part price exists for a burner, a vane segment, a bottom nozzle or a capsule.
  Those prices are estimates with stated arithmetic. The public anchors are:
  - an allograft cage's average selling price, $2,004 in 2022 (ONN)
  - a Finnish hospital's price for a patient-specific orbital implant, EUR 917.60 against EUR 667.60 for a stock plate
    (2026)
  - two fuel-fabrication contracts: Columbia's, about $90M for five reloads, and South Texas's, about $250M
  - one hydrogen-burner development program: $3.73M
  - Pasadena's city council records: GE's $481,500 for a new set of LM6000 PG fuel nozzles (2024), and an aftermarket bid of
    $486,427 for another unit's set (2025). The same 2024 GE quote lists $114,736 for that engine's stage-one turbine nozzle
    assembly. That is repair and parts of unstated scope, on a vane much smaller than an SGT-800's, so E2 uses it only as a
    cross-check.

## The six parts, by customer type

The tables below are generated from `part_volumes.csv`. "Added to total" says whether a row's units sum into the part's
total. Rows marked "no (subset)" count makers, funders or a regional subset of buyers already counted above.

<!-- parts:start -->
### `E1-h2-burner`: H2-ready premix burner

**Stand-in and family.** Hydrogen-ready premix burners and burner tips; stand-in: University of Stuttgart micro-injector pilot burner (IN718, 19 tubes with 342 holes of 250 um; ENE-P045, grade B; geometry prints whole on FT-1 in 316L; the IN718 part on a partner machine). *Counts:* premix burner assemblies (one per combustor can, or per burner position in an annular combustor) made a year worldwide, new units plus replacements and rebuilt tips, any route.

| Customer type | Role | Added to total? | Units a year (low / **mid** / high) | Printed price (low / **mid** / high) | Conventional price | Example buyers |
|---|---|---|---|---|---|---|
| all (total) | total | total | 12,605 / **20,920** / 32,760 | $9K / **$17.6K** / $35.4K | $10.8K / **$21.1K** / $42.5K | see the rows below |
| gas-turbine OEMs | end buyer and maker (prints in-house) | yes | 6,300 / **10,800** / 17,600 | $10K / **$20K** / $40K | $12K / **$24K** / $48K | Siemens Energy (194 gas turbines sold in FY2025), GE Vernova (41 heavy-duty and 18 aeroderivative orders in Q4 2025), Mitsubishi Power (M501JAC: 16 cans), Ansaldo Energia, Baker Hughes, Solar Turbines, Doosan Enerbility, Kawasaki, MAN |
| aftermarket upgraders and plant owners | end buyer (replacement, upgrade and repair) | yes | 6,300 / **10,100** / 15,100 | $8K / **$15K** / $30K | $9.6K / **$18K** / $36K | plant owners through OEM service agreements (Siemens Energy, GE Vernova, Mitsubishi Power); independent shops: PSM (Hanwha), EthosEnergy, Sulzer, MD&A, Liburdi, Allied Power Group, ProEnergy; utilities and IPPs such as Vistra, Southern Company, Duke Energy, the Intermountain Power Agency |
| university and national-lab burner rigs | end buyer (test articles) | yes | 5 / **20** / 60 | $3K / **$10K** / $30K | n/a | University of Stuttgart (the stand-in's rig), McGill and NRC Canada (micromix array), DLR, Georgia Tech, Purdue, UCF, NETL; OEM-funded university consortia |
| plant owners (US fleet with announced hydrogen blending) | end buyer (subset of the rows above; not added) | no (subset) | 120 / **185** / 250 | n/a | n/a | Intermountain Power Agency (IPP Renewed, Delta UT: 2 x M501JAC, 30 % at start, 100 % by 2045), Entergy Texas (Orange County: 2 x M501JAC), Kindle Energy / Blackstone (Magnolia LA: 7HA.03, up to 50 %), Long Ridge (OH: 7HA.02), LADWP (Scattergood, 2 units), Duke Energy (DeBary FL: 7E at 100 %), Georgia Power (McDonough: M501G, 20 % test), NYPA (Brentwood: LM6000, 44 % test), Constellation (Hillabee AL: SGT6-6000G, 38.8 % test) |
| AM service bureaus | maker for others (subset; not added) | no (subset) | 300 / **1,000** / 3,000 | n/a | n/a | Siemens Energy's Materials Solutions (Worcester, UK; also prints for others), EOS- and SLM-based contract printers, Sintavia-class nickel bureaus; repair shops' DED cells |

- **Incumbent supplier and process:** Conventional: machined, welded and brazed multi-piece burners made by the OEMs and their suppliers. Printed (LPBF) at every major OEM: Siemens Energy (Finspang; more than 2,000 burners repaired by printing new tips since 2013; the SGT-600/700/800 burner from 13 parts and 18 welds to one), GE Vernova (Greenville; DLN 2.6e premixers), Baker Hughes, Doosan (EOS M 400-4, STS 321); repair shops rebuild tips by DED
- **Material:** IN718 (stand-in); family: Hastelloy X, IN625, IN718, Haynes 282; 316L and 321 for cooler premixer bodies
- **Lead time:** printed 4-10 wk, conventional 20-44 wk.
- **Qualification (difficulty 3 of 5):** OEM combustion rig tests at engine pressure for each hydrogen step (flashback margin, dynamics, NOx, metal temperature), then engine validation; printed IN718 to ASTM F3055 and OEM material specifications; no certifying body. Cost $666K-$3.38M, 21.8-53.3 months (thread 3).
- **What a new alloy or process is worth:** $15.2M a year. est.: a printable burner alloy with more oxidation and creep margin than IN718 or Hastelloy X at hydrogen tip temperatures cuts replacements and tip rebuilds by 10 %: 0.10 x (10,100 x $15K aftermarket spend) = $15.2M/yr; the value of making 100 % hydrogen micromix burners possible at all is not counted
- **What 40 % faster qualification is worth:** $19.4M. est.: 40% of the qualification time (40% x 37.55 months, thread 3's mid, 1,143 days) = 15.02 months sooner x $1,262,500/month (benefit / 12) + 20% of the qualification cost (20% x $2,021,320, thread 3's mid) = $19,366,649; time and cost from thread 3 qualification/cross-field/summary.csv @2a570c9 (issue 638); cuts from peralta2016
- **Evidence:** unit counts and burners per unit primary (orders, OEM pages); replacement rate and prices are estimates (no public burner price; one public fuel-nozzle set price, $481,500 for an LM6000 PG, agrees with the mid).

### `I1-interbody-cage`: porous Ti interbody cage

**Stand-in and family.** Porous titanium interbody fusion cage; stand-in: Stryker Tritanium PL (Ti-6Al-4V, 28 x 9 x 9.9 mm; IMP-P145, grade B; geometry prints whole on FT-1 in 316L; the Ti-6Al-4V part on a partner machine). *Counts:* metal interbody cages implanted a year in the US, any route (printed share est. 40-80 %).

| Customer type | Role | Added to total? | Units a year (low / **mid** / high) | Printed price (low / **mid** / high) | Conventional price | Example buyers |
|---|---|---|---|---|---|---|
| all (total) | total | total | 250,000 / **330,000** / 450,000 | $2K / **$3K** / $5K | $2K / **$3K** / $5K | see the rows below |
| hospitals and ambulatory surgery centers | end buyer | yes | 250,000 / **330,000** / 450,000 | $2K / **$3K** / $5K | $2K / **$3K** / $5K | US hospitals and ASCs, mostly through group purchasing organizations; in the region: Intermountain Health, University of Utah Health, HCA Mountain Division, Banner Health (hospital systems; their cage purchasing is not public) |
| spine device makers | maker and seller (in-house or through contract manufacturers; not added) | no (subset) | 100,000 / **181,500** / 360,000 | $2K / **$3K** / $5K | n/a | Stryker (Tritanium), Globus Medical and NuVasive (Modulus), Medtronic (TiONIC), J&J DePuy Synthes (CONDUIT), Orthofix and SeaSpine, ATEC (IdentiTi), 4WEB, Camber, Highridge Medical (Westminster CO); in the region, by current site: Innovasis (Millcreek UT), Nexus Spine (Salt Lake City), Reliance Medical Systems and Vy Spine (Bountiful UT), Additive Implants (Phoenix), Foundation Surgical Group (Scottsdale), SpinePoint and Addivation Medical (Reno), Xtant Medical (Belgrade MT) |
| contract manufacturers | maker for others (subset; not added) | no (subset) | 40,000 / **91,000** / 250,000 | $100 / **$300** / $600 | n/a | Lincotek (Rubbiano, Italy and US sites), Tecomet, Orchid Orthopedic Solutions, Marle, Croom Medical, 3D Systems, Oerlikon, PrinterPrezz, Amnovis |

- **Incumbent supplier and process:** Printed (LPBF or EBM, Ti-6Al-4V ELI) in-house by the large makers (Stryker in Cork, Ireland) or by contract manufacturers (Lincotek, Tecomet, Orchid, Marle, Croom Medical, 3D Systems, Oerlikon, PrinterPrezz, others); conventional cages are machined PEEK or titanium, or titanium-coated PEEK
- **Material:** Ti-6Al-4V ELI (ASTM F3001 for powder-bed fusion); incumbents: machined PEEK and titanium, titanium-coated PEEK, tantalum
- **Lead time:** printed 4-8 wk, conventional 4-12 wk.
- **Qualification (difficulty 3 of 5):** FDA 510(k) (product codes MAX and ODP) under FDA's 2017 guidance on additively manufactured devices: worst-case size and build orientation, ASTM F2077 static and dynamic tests, F2267 subsidence, F3001 powder and material, ISO 10993 biocompatibility, cleaning validation; each line extension argued against the worst case. Clearance takes 5.5 months on average, 10.4 at the 90th percentile (peters2026); the test package est. $50-250K (edison_qual). Cost $199K-$1.06M, 10.7-28.7 months (thread 3).
- **What a new alloy or process is worth:** $7.34M a year. est.: (a) line extensions: 38 printed-cage 510(k) clearances a year (2020-2026 mean of the cataloged products) x 50 % that a twin over the design envelope spares a new worst-case test set x $100K (ASTM F2077 and F2267 set; Edison's test-package estimate is $50-250K) = $1.9M; (b) a lattice or alloy that cuts revisions and subsidence worth 1 % of printed-cage spend (181,500 x $3K) = $5.45M; total $7.34M/yr
- **What 40 % faster qualification is worth:** $4.96M. est.: 40% of the qualification time (40% x 19.74 months, thread 3's mid, 601 days) = 7.90 months sooner x $612,083/month (benefit / 12) + 20% of the qualification cost (20% x $629,805, thread 3's mid) = $4,959,891; time and cost from thread 3 qualification/cross-field/summary.csv @2a570c9 (issue 638); cuts from peralta2016
- **Evidence:** fusion stays and material shares primary (HCUP, ONN purchase orders); cages per procedure, outpatient share, printed share and prices are estimates.

### `E2-cooled-vane`: cooled row-1 vane segment

**Stand-in and family.** Cooled first-stage turbine vanes and nozzle segments; stand-ins: PSM's printed 501F-class row-1 vane (nickel superalloy; grade C, rebuilt by thread 2: 166 mm span, 247 mm chord, 838.5 cm3) beside the smaller Siemens SGT-800 vane 1 redesigned for LPBF with in-wall cooling (nickel superalloy; 82 mm chord est.; ENE-P016, grade D); trailing-edge coupon (geometry on FT-1 in 316L); the superalloy part on a partner machine. *Counts:* first-stage vane or nozzle segments made a year worldwide (sets x segments per set), new engines plus hot-gas-path replacements, any route; printed share today under 1 % (est.).

| Customer type | Role | Added to total? | Units a year (low / **mid** / high) | Printed price (low / **mid** / high) | Conventional price | Example buyers |
|---|---|---|---|---|---|---|
| all (total) | total | total | 19,800 / **33,800** / 65,600 | $26.5K / **$51.3K** / $92.2K | $26.5K / **$51.3K** / $92.2K | see the rows below |
| gas-turbine OEMs | end buyer and maker (new engines; cast by foundries) | yes | 9,900 / **15,600** / 25,600 | $15K / **$30K** / $60K | $15K / **$30K** / $60K | GE Vernova, Siemens Energy, Mitsubishi Power, Ansaldo Energia, Baker Hughes, Solar Turbines, Doosan |
| plant owners (through OEM service agreements) | end buyer (replacement at hot-gas-path inspections) | yes | 6,435 / **11,830** / 26,000 | $45K / **$80K** / $125K | $45K / **$80K** / $125K | utilities and IPPs on long-term service agreements: Vistra, NextEra, Southern Company, Duke Energy, Calpine, Intermountain Power Agency (Mitsubishi Power units) |
| aftermarket upgraders and independent service providers | end buyer and maker (PMA replacement and upgrade sets) | yes | 3,465 / **6,370** / 14,000 | $25K / **$50K** / $90K | $25K / **$50K** / $90K | PSM (Hanwha; printed GTOP7 row-1 vanes), EthosEnergy, Sulzer, MTU Maintenance, Chromalloy, Allied Power Group; their customers such as Vistra (Ontelaunee) |
| foundries and AM suppliers | maker for others (subset; not added) | no (subset) | 50 / **300** / 1,500 | n/a | n/a | foundries: Howmet, Precision Castparts, Doncasters, CPP (GE Aerospace), Chromalloy; printed: Siemens Energy (Finspang), PSM, Baker Hughes, and alloy licensors (Alloyed, Oerlikon, Carpenter, ATI) |

- **Incumbent supplier and process:** Investment cast (equiaxed or directionally solidified) by Howmet, Precision Castparts, Doncasters, CPP (bought by GE Aerospace in 2026), Chromalloy and OEM foundries, then machined, coated (TBC) and laser-drilled. Printed row-1 vanes are in field validation: PSM's GTOP7 row-1 vane (past 25,000 h), Siemens SGT-800 vane 1 and printed IN939 vanes (30,000 h), Baker Hughes NovaLT12 sectors (20,000 h)
- **Material:** cast IN738LC, IN939, Rene 80, MAR-M247, FSX-414 (Co); printable: IN939, ABD-900AM, NP110 (modified CM247LC class)
- **Lead time:** printed 8-16 wk, conventional 40-90 wk.
- **Qualification (difficulty 5 of 5):** OEM hot-section material specification with multi-year creep-rupture, LCF and TMF data, coating and cooling-flow qualification, rig tests, then field validation across a hot-gas-path interval (24,000-32,000 h, about 3-4 years). Cost $460K-$2.43M, 21.2-63.7 months (thread 3).
- **What a new alloy or process is worth:** $28.8M a year. est.: a crack-free printable alloy near 50 % gamma prime lets printed in-wall-cooled vanes go to row 1: 40 engines a year (about 6 % of the 700 replacement sets) each gain about 3 MW (Siemens' printed vane 1 saved more than 20 % of its cooling air; PSM's printed-vane upgrade added about 10 MW of gas-turbine output) for 6,000 h at $40/MWh (EIA's demand-weighted forecast for its 11 wholesale hubs in 2025, eia_wholesale_2025) = $28.8M for each year's adopters
- **What 40 % faster qualification is worth:** $41M. est.: 40% of the qualification time (40% x 42.44 months, thread 3's mid, 1,292 days) = 16.98 months sooner x $2,400,000/month (benefit / 12) + 20% of the qualification cost (20% x $1,446,350, thread 3's mid) = $41,035,656; time and cost from thread 3 qualification/cross-field/summary.csv @2a570c9 (issue 638); cuts from peralta2016
- **Evidence:** fleet and orders from OEM statements; sets per year, segments per set, prices and lead times are estimates.

### `N2-irradiation-capsule`: irradiation-test capsule

**Stand-in and family.** Irradiation-test capsules; stand-in: ORNL LPBF 316H HFIR rabbit (thin-wall housing and two printed end caps, 64 x 11 x 11 mm; NUC-P058, grade B; prints whole on FT-1 lying down, in 316L today and 316H from the atomizer). *Counts:* capsules inserted a year in US test reactors (HFIR, ATR, MITR), any route and alloy.

| Customer type | Role | Added to total? | Units a year (low / **mid** / high) | Printed price (low / **mid** / high) | Conventional price | Example buyers |
|---|---|---|---|---|---|---|
| all (total) | total | total | 192 / **455** / 810 | $2.58K / **$8.02K** / $27.5K | $2.97K / **$11K** / $34.1K | see the rows below |
| test-reactor operators: ORNL (HFIR) | end buyer and maker | yes | 150 / **350** / 600 | $500 / **$1.5K** / $3K | $1K / **$2.5K** / $5K | ORNL's HFIR irradiation engineering group (rabbits and target-region capsules); users from DOE programs, universities and industry |
| test-reactor operators: INL (ATR, TREAT) | end buyer and maker | yes | 40 / **100** / 200 | $10K / **$30K** / $100K | $10K / **$40K** / $120K | INL's ATR experiment design and fabrication groups; NSUF and DOE program users (AFC, ART, AMMT); TREAT static capsules |
| test-reactor operators: MIT (MITR) | end buyer and maker | yes | 2 / **5** / 10 | $10K / **$25K** / $50K | $10K / **$30K** / $60K | MIT Nuclear Reactor Laboratory (an NSUF partner facility); users such as Westinghouse (AM 718 specimens for the AMBN), Kairos Power, TerraPower |
| DOE programs that fund irradiations | funder (not added; units are experiments) | no (subset) | 10 / **20** / 40 | $500K / **$1.2M** / $3M | n/a | Nuclear Science User Facilities (NSUF; $34.5M FY2025, $45.5M FY2026), Advanced Materials and Manufacturing Technologies (AMMT; $14.1M FY2025), Advanced Fuels Campaign, Advanced Reactor Technologies, NEUP, GAIN vouchers |
| AM makers of capsules | maker (subset; not added) | no (subset) | 40 / **100** / 200 | n/a | n/a | ORNL Manufacturing Demonstration Facility (printed 316H and 316L rabbits and liners); a qualified outside maker would sell to the operators above |

- **Incumbent supplier and process:** Machined and welded in national-laboratory shops (most HFIR rabbits are machined aluminum) and at MIT; printed 316H and 316L rabbits at ORNL (40 on one plate), accepted through HFIR's experiment safety basis
- **Material:** 316H and 316L (printed); conventional: machined 6061 aluminum or stainless with welded end caps; also molybdenum, TZM, vanadium alloys
- **Lead time:** printed 2-6 wk, conventional 8-26 wk.
- **Qualification (difficulty 2 of 5):** the reactor operator's experiment safety basis (HFIR experiment authorization, ATR experiment safety analysis), NQA-1 fabrication records, pressure-boundary analysis and burst or proof tests; no ASME code case (ORNL qualified printed 316H rabbits this way; the draft ASME III-5 code case for LPBF 316H covers structural uses). Cost $132K-$846K, 7.3-26.8 months (thread 3).
- **What a new alloy or process is worth:** $2.4M a year. est.: capsules printed in the candidate alloy are also specimens, and print in weeks: 10 % more data or time from 20 irradiation experiments a year at about $1.2M each = $2.4M/yr
- **What 40 % faster qualification is worth:** $1.46M. est.: 40% of the qualification time (40% x 17.02 months, thread 3's mid, 518 days) = 6.81 months sooner x $200,000/month (benefit / 12) + 20% of the qualification cost (20% x $488,870, thread 3's mid) = $1,459,141; time and cost from thread 3 qualification/cross-field/summary.csv @2a570c9 (issue 638); cuts from peralta2016
- **Evidence:** HFIR count primary (ORNL); ATR and MITR counts and every price are estimates.

### `I3-patient-specific`: patient-specific CMF plate

**Stand-in and family.** Patient-specific implants; stand-in: KLS Martin IPS mandible reconstruction plate (CP Ti or Ti-6Al-4V, 89.6 x 29.9 x 2.5 mm; IMP-P259, grade B; geometry prints whole on FT-1 in 316L; the titanium part on a partner machine). *Counts:* patient-specific metal implants a year in the US, any maker (sum of the four indications).

| Customer type | Role | Added to total? | Units a year (low / **mid** / high) | Printed price (low / **mid** / high) | Conventional price | Example buyers |
|---|---|---|---|---|---|---|
| all (total) | total | total | 850 / **2,250** / 5,650 | $4.65K / **$8.33K** / $15.2K | $1.3K / **$2.57K** / $4.71K | see the rows below |
| hospitals: mandible reconstruction | end buyer | yes | 500 / **1,200** / 3,000 | $5K / **$8K** / $15K | $1.5K / **$3K** / $5K | academic head and neck centers (in the region: Huntsman Cancer Institute, University of Utah Health, University of Colorado); makers KLS Martin (IPS), DePuy Synthes (TRUMATCH), Stryker |
| hospitals: orbital and midface | end buyer | yes | 200 / **600** / 1,500 | $1K / **$4K** / $8K | $700 / **$1.5K** / $4K | oral and maxillofacial and plastic surgery services; makers KLS Martin, Materialise, Stryker, DePuy Synthes |
| hospitals: cranial plates | end buyer | yes | 100 / **300** / 750 | $5K / **$10K** / $20K | $1.5K / **$3K** / $5K | neurosurgery services; makers CG Bio (K252251), Cusmedi (K254222), the US Army 3D MAC (K253116), and custom PEEK makers as the incumbent |
| hospitals: talus replacement (HDE) | end buyer | yes | 50 / **150** / 400 | $15K / **$25K** / $35K | n/a | foot and ankle surgeons; holders Paragon 28 (Englewood CO, now Zimmer Biomet; H200001) and restor3d (Durham NC; H230003) |
| CMF device makers and contract printers | maker (not added) | no (subset) | 850 / **2,250** / 5,650 | $800 / **$1.5K** / $3K | n/a | KLS Martin, Materialise (also prints TRUMATCH for DePuy Synthes), Stryker, 3D Systems, Meticuly, CG Bio, Cusmedi, restor3d, Paragon 28 (Zimmer Biomet), the US Army 3D MAC |

- **Incumbent supplier and process:** Designed from the patient's CT by the maker's engineers and printed by LPBF (titanium) one at a time, in-house (KLS Martin, Materialise, restor3d) or by contract printers; the conventional route is a stock plate bent by hand in surgery, or hand-shaped titanium mesh
- **Material:** CP Ti and Ti-6Al-4V (CMF); CoCr and Ti with TiN coating (talus)
- **Lead time:** printed 1.5-4 wk, conventional 0-1 wk.
- **Qualification (difficulty 4 of 5):** 510(k) for a patient-matched design envelope (FDA's 2017 AM guidance), then per-part verification that each implant falls inside it; HDE for the talus devices (H200001, H230003); ISO 10993, ASTM F67/F136/F3001. Cost $149K-$796K, 9.9-26.0 months (thread 3).
- **What a new alloy or process is worth:** $3.38M a year. est.: per-part design and verification engineering cut by $1,500 an implant (an envelope check from in-process data instead of manual review) x 2,250 implants = $3.38M/yr
- **What 40 % faster qualification is worth:** $2.11M. est.: 40% of the qualification time (40% x 17.94 months, thread 3's mid, 546 days) = 7.17 months sooner x $281,250/month (benefit / 12) + 20% of the qualification cost (20% x $472,430, thread 3's mid) = $2,112,390; time and cost from thread 3 qualification/cross-field/summary.csv @2a570c9 (issue 638); cuts from peralta2016
- **Evidence:** HDE cap and holders primary; every count and price an estimate (no national count or public price).

### `N1-debris-filter`: debris-filter bottom nozzle

**Stand-in and family.** Debris-filtering bottom nozzles and BWR lower tie plates; stand-in: Westinghouse additively manufactured bottom nozzle (AMBN, Alloy 718; NUC-P001, grade C; full-size filter strip geometry on FT-1 in 316L; the Alloy 718 part on a partner machine). *Counts:* bottom nozzles and lower tie plates loaded a year worldwide (one per fuel assembly), any route.

| Customer type | Role | Added to total? | Units a year (low / **mid** / high) | Printed price (low / **mid** / high) | Conventional price | Example buyers |
|---|---|---|---|---|---|---|
| all (total) | total | total | 16,900 / **19,030** / 21,200 | $3.16K / **$7.82K** / $15.2K | $3.16K / **$5.91K** / $10.5K | see the rows below |
| utilities: US PWR | end buyer (at each reload) | yes | 3,000 / **3,130** / 3,300 | $4K / **$10K** / $20K | $4K / **$7K** / $13K | Southern Nuclear (Farley: AMBN lead test assemblies, 2024; Vogtle), Arizona Public Service (Palo Verde), STP Nuclear Operating Co. (South Texas), Vistra (Comanche Peak), Evergy (Wolf Creek), PG&E (Diablo Canyon), Duke, Dominion, Constellation, TVA; see data/n1_buyers.csv |
| utilities: US BWR | end buyer (at each reload) | yes | 3,800 / **4,000** / 4,200 | $1.6K / **$3.5K** / $5.4K | $1.6K / **$3.75K** / $5.4K | Energy Northwest (Columbia: GNF), Nebraska Public Power District (Cooper: GNF), Constellation, TVA (Browns Ferry), Entergy, Xcel Energy |
| utilities: rest of world | end buyer (at each reload) | yes | 10,100 / **11,900** / 13,700 | $3.5K / **$8.7K** / $17.1K | $3.5K / **$6.35K** / $11.5K | EDF, KHNP, CGN and CNNC, Rosatom's customers (VVER), Kansai, Vattenfall (Ringhals: Framatome printed filter 2024), TVO (Olkiluoto 2: StrongHold printed filter 2022), OKG (Oskarshamn 3) |
| fuel vendors | maker (sells the assembly; not added) | no (subset) | 16,900 / **19,030** / 21,200 | n/a | n/a | Westinghouse (PWR, VVER and BWR; Columbia SC 1,600 t/yr), Framatome (Richland WA 1,200 t/yr), Global Nuclear Fuel (BWR; Wilmington NC 1,000 t/yr); outside the US TVEL, KEPCO NF, CNNC, MNF, NFI, ENUSA, INB |
| AM suppliers | maker (subset; not added) | no (subset) | 300 / **600** / 1,000 | n/a | n/a | Westinghouse (AMBN; VVER-440 flow plates; StrongHold), Framatome, NUCOBAM, KEPCO NF and CNNC development parts |
| utilities: Intermountain West (Arizona Public Service, Palo Verde) | end buyer (subset of US PWR; not added) | no (subset) | 190 / **204** / 220 | $4K / **$10K** / $20K | $4K / **$7K** / $13K | Arizona Public Service (operator of Palo Verde 1-3 for its co-owners); fuel by Westinghouse, with Framatome fuel licensed as a second source (requested 2018) |

- **Incumbent supplier and process:** Made by the fuel vendors in their fabrication plants (Westinghouse Columbia SC, Framatome Richland WA, GNF Wilmington NC): cast or machined 304 stainless nozzles with drilled or etched filter plates. Printed: Westinghouse AMBN (Alloy 718, 8 lead use assemblies since 2024) and VVER-440 flow plates (more than 1,500 since 2023), Westinghouse StrongHold and Framatome printed BWR filters
- **Material:** Alloy 718 (AMBN); conventional: 304 stainless nozzle with Alloy 718 or stainless filter plates
- **Lead time:** printed 6-12 wk, conventional 12-26 wk.
- **Qualification (difficulty 5 of 5):** 10 CFR 50 Appendix B quality program; design change under 10 CFR 50.59 with lead use assemblies for several cycles and post-irradiation examination before region reloads (AMBN: first LUAs 2024, PIE 2025, region-reload readiness targeted for 2028); vendor material specifications; NRC advanced manufacturing guidance. Cost $1.07M-$5.58M, 40.1-111.7 months (thread 3).
- **What a new alloy or process is worth:** $12.6M a year. est.: about 21 debris-related failed assemblies a year worldwide x 30 % avoided by a finer filter that a qualified strut-scale alloy and process allow x $2M each (power suppression, inspections and lost fuel value) = $12.6M/yr. Count: the IAEA's 490 failed PWR and 137 failed BWR assemblies in 2006-2015 (iaea_fuel_failures) x the debris share of identified causes (PWR about 26 % over the decade, from 13.9 % in 2006, 19.5 % in 2007-2010 and 33.7 % in 2011-2015; BWR 61.8 %) = 49 x 0.26 + 13.7 x 0.618 = 12.7 + 8.5 = 21 a year. WWER-1000s are left out (21.5 failures per 1,000 discharged assemblies, mostly debris), and US rates have fallen since 2015 (faulkner2022). The 30 % is an estimate, and likely low. In Westinghouse's tests its printed nozzle caught 96 % of debris against 65 % for its conventional one (wec_ambn_2024), so the debris getting past the nozzle falls from 35 % to 4 %. No in-reactor data are public yet, though, and some debris reaches the rods from the side (edison_n1_r2). The $2M is sourced: EPRI puts the cost avoided by preventing a fuel failure at $1-5M (epri_mta_nf004), and leaking rods cost Watts Bar about $2M in startup limits (nei_2009). Other estimates run higher: $1.4-12.3M a failure for utility and vendor together (Rudling and Patterson 2015, via edison_n1_r2), about $10M for a mid-cycle outage (power_eng_2012), and up to $80M for one utility (EPRI, ans_nn_2010)
- **What 40 % faster qualification is worth:** $32.5M. est.: 40% of the qualification time (40% x 75.89 months, thread 3's mid, 2,310 days) = 30.35 months sooner x $1,050,000/month (benefit / 12) + 20% of the qualification cost (20% x $3,326,070, thread 3's mid) = $32,537,750; time and cost from thread 3 qualification/cross-field/summary.csv @2a570c9 (issue 638); cuts from peralta2016
- **Evidence:** US loading primary (EIA); world total, prices and lead times estimates; assembly prices checked against two public fuel contracts.
<!-- parts:end -->

## Supporting tables

### E1: US gas turbines with announced or tested hydrogen blending

The plants come from EIA's list (2024), the turbine models from OEM pages, and Hillabee's model from Harper et al. (2024).
Burners per unit are sourced for the Mitsubishi M501JAC (16 cans). The other counts are estimates. In total these units
hold about 185 burners, about 60 % on new units and 40 % on retrofits and tests. The full table is in
[`data/e1_us_h2_fleet.csv`](data/e1_us_h2_fleet.csv).

<!-- fleet:start -->
| Plant | Owner | State | Turbine | Units | Cans or burners per unit | Burners | Hydrogen | Kind | Status |
|---|---|---|---|---:|---|---:|---|---|---|
| IPP Renewed (Intermountain Power Project) | Intermountain Power Agency (LADWP majority off-taker) | UT | Mitsubishi M501JAC | 2 | 16 (MHI product page) | 32 | 30 % at start; 100 % by 2045 | new unit | delivered 2023; replaces 1,800 MW of coal |
| Orange County Advanced Power Station | Entergy Texas | TX | Mitsubishi M501JAC (trade press) | 2 | 16 (MHI product page) | 32 | up to 30 % (trade press) | new unit | operation expected mid-2026 |
| Magnolia Power | Kindle Energy (Blackstone) | LA | GE 7HA.03 | 1 | 12 (est.) | 12 | up to 50 % | new unit | commercial operation February 2026 |
| Long Ridge Energy Generation | Long Ridge Energy | OH | GE 7HA.02 | 1 | 12 (est.) | 12 | 5 % test (March 2022); path to 100 % | new unit | operating |
| Scattergood Generating Station units 1 and 2 | LADWP | CA | not found | 2 | 12 (est.) | 24 | 30 %, possibly 100 % later | new unit | planned by December 2029 |
| DeBary peaker | Duke Energy Florida | FL | GE 7E | 1 | 10 (est.) | 10 | up to 100 % (green hydrogen system) | retrofit | upgrade under way (2024) |
| Jack McDonough | Georgia Power | GA | Mitsubishi M501G | 1 | 16 (est.) | 16 | up to 20 % (test, June 2022) | retrofit test | tested |
| Brentwood | New York Power Authority | NY | GE LM6000 | 1 | 30 (est.) | 30 | 5 % to 44 % (test, September 2022) | retrofit test | tested |
| Hillabee Generating Station | Constellation | AL | Siemens SGT6-6000G (one of two units tested) | 1 | 16 (est.) | 16 | up to 38.8 % (test, 2023) | retrofit test | tested on unaltered combustion hardware |
<!-- fleet:end -->

### N1: buyers by plant and fuel vendor

Core sizes are from EIA. Assemblies a year use the US discharge rates of 2010-2017: 0.282 of the core a year for a PWR and
0.200 for a BWR. A fuel vendor is listed only where a public source names it. The full table is in
[`data/n1_buyers.csv`](data/n1_buyers.csv).

<!-- buyers:start -->
| Plant | Operator | State | Type (NSSS) | Units x core | Assemblies a year (est.) | Fuel vendor | Region |
|---|---|---|---|---|---:|---|---|
| Palo Verde 1-3 | Arizona Public Service | AZ | PWR (CE (System 80)) | 3 x 241 | 204 | Westinghouse; Framatome licensed as a second source (`wnn_palo_verde`, `aps_nrc_2019`) | Intermountain West |
| Columbia | Energy Northwest | WA | BWR (GE) | 1 x 764 | 153 | Global Nuclear Fuel (contract 2019-2027, five reloads, about $90M) (`gnf_columbia`) | Pacific Northwest |
| Cooper | Nebraska Public Power District | NE | BWR (GE) | 1 x 548 | 110 | Global Nuclear Fuel (lifetime reload contract) (`gnf_cooper`) | Great Plains |
| South Texas 1-2 | STP Nuclear Operating Co. | TX | PWR (WE) | 2 x 193 | 109 | Westinghouse (fabrication through license end, 2000 contract) (`stp_westinghouse`) | Texas |
| Farley 1-2 | Southern Nuclear | AL | PWR (WE) | 2 x 157 | 89 | Westinghouse (AMBN lead test assemblies, Q1 2024) (`farley_ltas`, `ambn_flysheet`) | Southeast |
| Comanche Peak 1-2 | Vistra | TX | PWR (WE) | 2 x 193 | 109 | Westinghouse (inferred: its 2023 license amendment applies Westinghouse's PAD5 fuel model) (`nrc_comanche_2023`) | Texas |
| Wolf Creek | Wolf Creek Nuclear Operating Corp. (Evergy) | KS | PWR (WE) | 1 x 193 | 54 | Westinghouse (VANTAGE+ design and Optimized ZIRLO in its core operating limits) (`nrc_wolfcreek_2019`) | Great Plains |
| Diablo Canyon 1-2 | PG&E | CA | PWR (WE) | 2 x 193 | 109 | Westinghouse (17x17 fuel; ADOPT pellets proposed in 2025) (`nrc_diablo_2025`) | California |
<!-- buyers:end -->

### I1: cleared printed cage products by company and state

The source is the implants catalog's 122 interbody and VBR rows, looked up in openFDA (120 found, under 99 applicant
names from 86 companies). Clearances a year (2017-2026): 26, 29, 28, 40, 37, 36, 47, 39, 35, 33. The full list is in
[`data/i1_cage_510k.csv`](data/i1_cage_510k.csv).

Each product is counted once, at two addresses:

- **Clearance address:** the holder's city and state on the product's latest 510(k), as filed. That is where the company
  was when it filed.
- **Current site:** where the company that lists the product today is, from FDA's registration and listing data
  (`openfda_reglist`). `i1_cage_makers.py` takes the newest of the product's 510(k)s that a specification developer or
  a manufacturer lists, and prefers the holder's own company when it lists the product. 104 products have such a
  listing; the other 16 keep their clearance address.

Companies are counted once, whatever the spelling: "Innovasis, Inc." (K231899) and "INNO Holdings Inc. DBA Innovasis"
(K262025) are one company, and so are "Stryker Spine", "Stryker" and "Stryker Corporation". The region's count uses the
current site, the basis thread 4 uses for its regional cage makers. Three products move into the region:

- Addivation Medical's cage (K190291, 2019) was filed from Monmouth Beach, NJ. Its listing (registration 3023434937,
  2023) is in Reno, NV, as a specification developer that doesn't manufacture there.
- The Fortilink cages with TiPlus (K201453, K213493) were filed by Paradigm Spine in Wurmlingen, Germany. FDA's listing
  for K213493 names Xtant Medical in Belgrade, MT as the manufacturer (since 2023), so the cages count in Montana.
- Integrity Implants' cage (K213355) was filed from Palm Beach Gardens, FL. Highridge Medical in Westminster, CO lists it
  as its specification developer (since 2025). Highridge is already the region's one Colorado company, so Colorado gains a
  product, not a company.

Elsewhere, Corelink's three cages (St. Louis, MO) are listed by Zavation Medical Products in Flowood, MS, Centinel
Spine's K173347 (West Chester, PA) by Silony in Doral, FL, and Xenix Medical's K253583, filed under "Orlando, CA", from
Orlando, FL.

The Intermountain West companies, by current site:

<!-- imw:start -->
| Company | Current site | Products (catalog rows) | Where the current site comes from | Holder and address on the latest clearance |
|---|---|---:|---|---|
| Innovasis | Millcreek, UT | 2 (P108, P109) | FDA registration 3004719693, manufacturer: lists K231899 (since 2025), K262025 (since 2026) | INNO Holdings Inc. DBA Innovasis, Salt Lake City, UT (K262025, 2026); Innovasis, Inc., Salt Lake City, UT (K231899, 2023) |
| Nexus Spine | Salt Lake City, UT | 1 (P125) | FDA registration 3011390763, specification developer: lists K261279 (since 2026) | Nexus Spine, Salt Lake City, UT (K261279, 2026) |
| Reliance Medical Systems | Bountiful, UT | 1 (P189) | the clearance address (no listing found) | Reliance Medical Systems, LLC, Bountiful, UT (K202266, 2022) |
| Vy Spine | Bountiful, UT | 1 (P197) | FDA registration 3019837678, specification developer: lists K241783 (since 2026) | Vy Spine, LLC, Bountiful, UT (K241783, 2025) |
| Additive Implants | Phoenix, AZ | 1 (P077) | FDA registration 3013961579, specification developer: lists K211111 (since 2021) | Additive Implants, Inc., Phoenix, AZ (K211111, 2021) |
| Foundation Surgical Group | Scottsdale, AZ | 1 (P103) | FDA registration 3039167712, specification developer: lists K241468 (since 2025) | Foundation Surgical Group, Scottsdale, AZ (K261810, 2026) |
| Highridge Medical | Westminster, CO | 2 (P151, P161) | FDA registration 3012447612, specification developer: lists K171495 (since 2018), K213355 (since 2025) | Integrity Implants, Inc., Palm Beach Gardens, FL (K213355, 2022); Zimmer Biomet Spine, Inc., Westminister, CO (K171495, 2018) |
| Addivation Medical | Reno, NV | 1 (P078) | FDA registration 3023434937, specification developer: lists K190291 (since 2023) | Addivation Medical, LLC, Monmouth Beach, NJ (K190291, 2019) |
| SpinePoint | Reno, NV | 1 (P195) | the clearance address (no listing found) | Spinepoint, LLC, Reno, NV (K252432, 2026) |
| Xtant Medical | Belgrade, MT | 1 (P133) | FDA registration 3005031160, manufacturer: lists K213493 (since 2023) | Paradigm Spine, Wurmlingen Baden-Wurttemberg, DE (K213493, 2022) |

By current site the region has **10 companies** with 12 cleared printed cage products: UT 4, AZ 2, CO 1, NV 2, MT 1.
By the address on each product's latest clearance it has 8 companies with 9 products.
Also listed in the region but not counted (the holder also lists the product, at its own site): Spinal Surgical Strategies (Incline Village, NV; specification developer; K211474, for P082, held by BAAT Medical Products).
<!-- imw:end -->

<!-- states:start -->
| State or country | Products, clearance address | Companies, clearance address | Products, current site | Companies, current site | Intermountain West |
|---|---:|---:|---:|---:|---|
| CA | 15 | 12 | 14 | 11 |  |
| TX | 14 | 11 | 14 | 11 |  |
| PA | 9 | 5 | 8 | 4 |  |
| TN | 9 | 3 | 9 | 3 |  |
| FL | 6 | 6 | 7 | 5 |  |
| KR | 7 | 6 | 7 | 6 |  |
| MS | 3 | 2 | 6 | 2 |  |
| DE | 5 | 5 | 4 | 4 |  |
| NJ | 5 | 2 | 4 | 1 |  |
| UT | 5 | 4 | 5 | 4 | yes |
| VA | 5 | 1 | 5 | 1 |  |
| CH | 4 | 3 | 4 | 3 |  |
| FR | 4 | 4 | 4 | 4 |  |
| AZ | 2 | 2 | 2 | 2 | yes |
| CO | 1 | 1 | 2 | 1 | yes |
| NV | 1 | 1 | 2 | 2 | yes |
| MT | 0 | 0 | 1 | 1 | yes |
| 14 others | 27 | 21 | 24 | 20 | |
| **All** (each company once; with the makers of the 2 products that have no 510(k)) | 122 | 88 | 122 | 84 | |
<!-- states:end -->

## Gaps from ANCHORS_NEXT.md: closed and open

| Part | Gap ([ANCHORS_NEXT.md](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/91b692d/reference-parts/cross-field/ANCHORS_NEXT.md)) | Where it stands |
|---|---|---|
| E1 | US fleet with announced hydrogen blending, by model and burner count | **Closed.** 9 plants, models for 8. Burner counts are sourced for the M501JAC and estimated for the rest |
| E1 | New-unit vs retrofit split | **Closed, as an estimate.** In the US hydrogen fleet, about 60 % of burners are on new units and 40 % on retrofits and tests. Worldwide, new units are about half of the burners made a year |
| E1 | One public price point | **Closed with a proxy.** No public price for a premix burner was found, by manual search or by Edison. The nearest public prices are fuel-nozzle sets from Pasadena's city council: GE's $481,500 for a new LM6000 PG set (2024), about $16K a nozzle (est. 30 a set), and an aftermarket bid of $486,427 for another unit's set (2025). The E1 mid of $15-20K a burner agrees. There is also a $3.73M hydrogen-burner development program |
| I1 | Printed share of the 250,000-450,000 metal cages | **Estimated, not sourced:** 40 / 55 / 80 %. No source publishes it. The estimate rests on 38 printed-cage clearances a year, 4WEB's 100,000 procedures, and the shift of ONN's metal share to 65 %. A trade report (method not public) puts printed titanium at 36.5 % of worldwide lumbar-cage revenue in 2025, which matches 55 % printed x 65 % metal = 36 % |
| I1 | The 122 cleared cage products by maker and state | **Closed.** openFDA found 120 of them under 99 applicant names from 86 companies. By each company's current site in FDA's registration data, 10 companies in the Intermountain West list 12 of them (thread 4 counts the same 10); by the clearance address, 8 companies and 9 products |
| E2 | A sourced count of hot-gas-path inspections a year | **Partly closed.** About 1,760 a year (range 1,500-2,500) from fleet size, hours and interval. No published count |
| E2 | Printed share of replacement vanes | **Estimated:** about 1 % (Edison: under 5 %). No published figure. The documented programs are Siemens Energy, Baker Hughes and PSM |
| N2 | ATR's and MITR's capsule counts | **Partly closed.** The ceilings come from sourced positions and cycles: ATR 462 and MITR 14 position-cycles a year, against 1,869 for HFIR's rabbits. Counts inserted are estimates |
| N2 | Who makes capsules and at what price | **Partly closed.** The reactor laboratories make them in-house (ORNL, INL, MIT), and ORNL prints 316L and 316H. No capsule price is published. NSUF access awards average about $64K for a rapid-turnaround experiment and about $1.2M for reactor access |
| I3 | An annual US count of patient-specific CMF plates and meshes | **Estimated:** 850 / 2,250 / 5,650 with the talus. No national count exists. Cranioplasty has a sourced floor (about 1,344 a year, HCUP NRD) |
| I3 | A device price | **Partly closed.** One public hospital price (Finland, orbital: EUR 917.60). US prices are not public |
| I3 | The talus HDE's distribution numbers | **Open.** Not public. FDA sets the annual distribution number at devices per patient per year x 8,000 |
| N1 | Buyer table by plant and fuel vendor, starting with Palo Verde | **Closed for 8 plants.** Vendors from public contracts and NRC filings. Comanche Peak's is inferred from its use of Westinghouse's PAD5 fuel model. All 6 PWRs use Westinghouse fuel (South Texas's contract dates from 2000), and Palo Verde has also licensed Framatome; both BWRs buy from Global Nuclear Fuel |
| N1 | Westinghouse's expected printed share at region-reload readiness | **Open.** Not published. The AMBN flysheet targets readiness for region quantities by 2028, after lead use assemblies at two US utilities from spring 2024 |

## Swapping anchor parts

No swap. The alternates were checked against what the data show:

- **T3, the veterinary TTA cage, in place of N1.** N1 has a sourced volume of about 19,000 assemblies a year and a printed
  incumbent in lead use (Westinghouse's AMBN). It also has the second-highest value of faster qualification.
- **E3, sour-service valve trim, in place of E2.** E2 is the best-documented printed hot-section part, with field hours at
  Siemens Energy, Baker Hughes and PSM. It also ranks first on both spend and faster-qualification value.

## How the columns are computed

The method is the same as PR 591 (see its README), with two changes:

1. **Total-row prices.** They are unit-weighted means of the rows added to the total, at each level. The arithmetic is in
   each total row's `method`. Rows with no conventional price are left out of the conventional mean: the talus has no
   device alternative.
2. **Faster-qualification value.** It uses thread 3's own mid qualification time and cost (its mid-duration critical path),
   not the geometric mean of low and high.

The formula itself is unchanged: value = 0.40 x mid time (months) x benefit / 12 + 0.20 x mid cost. The 40 % and 20 % cuts
are the goals in Peralta et al. (2016).

Annual spend is units x printed price at each level. Savings is units x (conventional - printed) at mid. A negative saving
means the printed part costs more and is bought for something else:

- I3: fit and shorter surgery
- N1: finer debris filtering

`build_part_volumes.py` checks that the rows added to each total sum to it at low, mid and high, and that every source key
exists. If thread 3's summary file is missing, it falls back to labeled placeholders.

## Edison

Nine literature queries ran on 2026-12-23 ([`edison/run_edison.py`](edison/run_edison.py)). Round 1 (02:20 UTC) asked one
question per part, plus one on qualification cost and value. Round 2 (03:12 UTC) followed up the two weakest inputs. All
nine answers, their metadata, the full trajectories and every artifact are committed in [`edison/`](edison/).

What they changed:

| Query | What changed |
|---|---|
| `e1_h2burner` | Hillabee's turbine: a Siemens SGT6-6000G, 38.8 % hydrogen on unaltered hardware. Confirmed that no burner price is public |
| `e2_vane` | 22-32 row-1 segments a set (the first draft used 24-60). About 1,760 inspections a year. OEM spare prices, from trade press. Castings take 60-90+ weeks (DOE 2026) |
| `i1_cage` | Printed share raised to 40 / 55 / 80 %. Contract price lowered to $100-600 a cage |
| `n2_capsule` | HFIR low lowered to 150 rabbits a year. Position-cycle ceilings for ATR and MITR |
| `i3_psi` | Cranial, mandible and orbital counts lowered. The Finnish orbital price. PSI lead times |
| `n1_debris` | Cross-checks of reloads and fabrication cost. Debris share of fuel failures |
| `qual_value` | 510(k) timing and the size of a test package |
| `e2_prices_r2` (round 2) | No public price exists for a heavy-duty row-1 set or segment, nor a new-to-repair ratio or a scrap share. E2's prices stay estimates. The nearest public prices are for blades (a CF6-80C2 stage-1 set near $500K in 2023) |
| `n1_failures_r2` (round 2) | IAEA counts behind N1's benefit: 490 PWR and 137 BWR failed assemblies in 2006-2015, checked against the IAEA PDF. That gives about 21 debris failures a year (was 24, est.), so the benefit fell from $14.4M to $12.6M. Costs of $1.4-12.3M a failure; no in-reactor data yet for printed filters |

An Edison analysis task audited the CSV as of 02:50 UTC ([`edison/run_analysis.py`](edison/run_analysis.py);
answer, notebook, tables and code in [`edison/analysis/`](edison/analysis/)). It ran 150 recomputations:

- **No derived cell disagreed** beyond rounding.
- **The counted rows sum** to every total at low, mid and high.
- **All 193 source references** exist in `sources.csv`.

It raised two points, both fixed since:

- I1's hospital row had no conventional price. It now carries the same $2,000-5,000 as the printed one.
- The faster-qualification text rounded its intermediates. It now prints them in full.

**Monte Carlo** (10,000 draws, triangular units, price and benefit, with benefit spanning 0.5x to 2x of mid). The cooled vane
ranks first by the value of faster qualification in 60 % of draws, the debris filter in 39 % and the burner in 0.4 %. The yearly
benefit drives every part's value most, then qualification time. N1's benefit estimate is the single assumption that most
changes the ranking. Since the audit, both of that benefit's inputs have public sources. The count is now from the IAEA:
about 21 debris failures a year, down from an estimated 24. The $2M a failure is within EPRI's $1-5M, and leaking rods cost
Watts Bar about $2M in startup limits. The audit ran on the earlier $14.4M benefit.
[`rank_monte_carlo.py`](rank_monte_carlo.py) reruns the same draws on the current CSV: E2 ranks first in 68 % of draws, N1
in 31 % and E1 in 2 %. Run with N1 at $14.4M, it gives 58 %, 41 % and 1 %, close to the audit's numbers.

![Edison's simulated ranges of annual spend and of the value of a 40 % faster qualification](edison/analysis/files/market_uncertainty.png)

*From Edison's audit. Dots are medians and lines span the 10th to 90th percentiles. The medians sit above this table's mids
because the high estimates are further from mid than the low ones.*

## Open questions

- **Prices.** Three parts have no public price (E2, N1, N2). E2 has only an aeroderivative repair line item as a cross-check.
  E1 has only an aeroderivative fuel-nozzle set price as a proxy, and I3 has only one non-US price. A quote from a vane
  aftermarket supplier or a capsule shop would move these the most. Quotes are partner business specifics, though, and cannot
  be published here.
- **The I1 printed share and the I3 counts** are estimates. A purchasing-data source (ONN/Curvo, or Medicare claims for
  CMF) would close them.
- **E2 prices per segment.** A second Edison search found no public source for a row-1 set or segment price, a new-to-repair
  ratio or a scrap share. These numbers sit in OEM price lists and service agreements. Only a quote would close the gap, and
  a quote could not be published here.
- **N1's avoided share.** The 30 % of debris failures that a finer printed filter would avoid is an estimate. Westinghouse's
  test result (96 % of debris caught, against 65 %) suggests 30 % is low, but in-reactor data from the AMBN lead test
  assemblies (since 2024) are not public yet.
- **N1:** Westinghouse's planned printed share at region reload. Comanche Peak's fuel vendor is inferred, not stated.
- **I3:** the talus HDE's annual distribution number.
- **Thread 3's file** (`2a570c9`) may still change. Rerun the build when it changes, and the qualification columns update.

## Sources

**Link check (2026-12-23, 03:00 UTC, plus each link added up to 04:15, and the three added at 08:10, which answered
200):** 112 links from this README and `sources.csv` at 04:15. 80
answered 200 to a script. 32 refused a script: DOI publishers, NRC, EIA, FDA, ORNL, Power Engineering, trade sites, and
GitHub's rate limit. Of those 32, the FDA, NRC and Nuclear Engineering International pages and EIA's wholesale-price page
used here were opened with a browser-like fetch and are correct, and the rate-limited GitHub files were confirmed through the API. The rest are pages
that block scripted clients.

<!-- sources:start -->
- `4web_100k`: [4WEB Medical achieves the 100,000 spine procedure milestone](https://finanzen.net/nachricht/aktien/4web-medical-achieves-the-100-000-spine-procedure-milestone-using-its-proprietary-truss-implant-technology-14384291). 4WEB Medical (press release), 2025-04-09. *Used for:* one printed-cage maker: 100,000 procedures by April 2025 (3,000 implants in November 2014)
- `4web_3k`: [4WEB Medical announces 3k+ implantation of orthopedic truss implants](https://www.beckersspine.com/spinal-tech/4web-medical-announces-3k-implantation-of-orthopedic-truss-implants/). Becker's Spine Review, 2014-11. *Used for:* 4WEB: more than 3,000 truss implants by November 2014
- `acs_2025`: [Cancer Facts & Figures 2025](https://www.cancer.org/research/cancer-facts-statistics/all-cancer-facts-figures/2025-cancer-facts-figures.html). American Cancer Society, 2025. *Used for:* about 59,660 new US oral cavity and pharynx cancers expected in 2025 (base for the mandible estimate)
- `ambn_flysheet`: [Additively Manufactured Bottom Nozzle (AMBN): debris mitigation solution (flysheet)](https://westinghousenuclear.com/media/va3jxssb/ambn-flysheet_v4.pdf). Westinghouse, 2025. *Used for:* Alloy 718 instead of 304; 8 lead use assemblies at two US utilities from spring 2024; PIE on 4 in fall 2025; region-quantity reload readiness targeted by 2028; 10 CFR 50.59; no stated printed share
- `anchor_inputs`: [anchors/anchor_inputs.csv](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/91b692d/reference-parts/cross-field/anchors/anchor_inputs.csv). DAL issue 569, PR 630, 2026-12-18. *Used for:* starting units, prices, leverage, qualification difficulty and Intermountain West buyers per part
- `anchors_next`: [Anchors for the next wave: six parts from seven fields (ANCHORS_NEXT.md)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/91b692d/reference-parts/cross-field/ANCHORS_NEXT.md). DAL issue 569, PR 630, 2026-12-18. *Used for:* the six parts, their stand-ins and the market gaps this thread closes
- `ans_nn_2010`: [The Nuclear News interview: EPRI and the zero fuel failures program (Nuclear News, December 2010)](https://wx1.ans.org/pubs/magazines/download/a_730). American Nuclear Society, 2010-12. *Used for:* 'According to EPRI, recent nuclear fuel failures in the United States have cost individual utilities as much as $80 million'; 15-20 failed rods a year out of about 5 million in US reactors; debris fretting is the main BWR failure cause
- `ans_nsuf_2026`: [DOE releases 2025 NEUP and NSUF funding](https://www.ans.org/news/2026-03-06/article-7825/doe-releases-2025-neup-and-nsuf-funding/). American Nuclear Society, 2026-03-06. *Used for:* NSUF reactor-access awards: about $7.2 million over six awards in FY2025, about $1.2 million each (via fission_anchors)
- `aps_nrc_2019`: [APS letter to the NRC (ML19331A361)](https://www.nrc.gov/docs/ML1933/ML19331A361.pdf). Arizona Public Service, 2019. *Used for:* APS asked the NRC in 2018 to license Framatome fuel for Palo Verde as well (via anchor_inputs)
- `barlock2026`: [Power plant supply chains (DOE report)](https://doi.org/10.2172/17014359). Barlock et al., Argonne National Laboratory, 2026. *Used for:* advanced investment castings for hot-section parts take 60-90+ weeks; gas-turbine waits up to seven years (via edison_e1, edison_e2)
- `chen2025`: [Gas turbine blade failures repaired using laser metal additive remanufacturing](https://doi.org/10.3390/ma18245590). Chen et al., Materials 18(24):5590, 2025-12. *Used for:* 'A full set of Stage 1 rotor blades for the CF6-80C2 powerplant has an OEM price approaching USD 500,000 (as of 2023)'; a land-based gas-turbine blade 'can cost tens of thousands of dollars' (via edison_e2_r2)
- `cranioplasty_cost`: [Comparative cost-effectiveness of cranioplasty implants (Plastic Surgery 28(1))](https://doi.org/10.1177/2292550319880922). single Canadian center, 119 cases, 2020. *Used for:* custom titanium cranioplasty CAD$31,956 vs CAD$18,335 with hand-shaped mesh (2014-15 costs; via implants_anchors)
- `do2023`: [Rates of operative complications after synthetic and autologous cranioplasty (J Neurosurg)](https://doi.org/10.3171/2022.4.jns22301). Do et al., HCUP NRD, 2023. *Used for:* about 1,344 adult elective post-stroke and post-TBI cranioplasties a year in the US, 2015-2018 (via edison_i3)
- `doe_atr_facts`: [7 fast facts about Idaho National Laboratory's Advanced Test Reactor](https://www.energy.gov/ne/articles/7-fast-facts-about-idaho-national-laboratorys-advanced-test-reactor). DOE Office of Nuclear Energy, 2025. *Used for:* ATR: 77 test positions, about four 60-day cycles a year (via fission_anchors)
- `doe_fy2026_ne`: [FY2026 Congressional budget justification, volume 4 (Nuclear Energy)](https://www.energy.gov/sites/default/files/2025-06/doe-fy-2026-vol-4-ne.pdf). US DOE, 2025-06. *Used for:* AMMT $14.1 million in FY2025; NSUF $34.5 million (FY2025) and $45.5 million enacted for FY2026 (via fission_anchors)
- `doe_rte_2025`: [DOE awards Rapid Turnaround Experiments to advance nuclear fuels and materials](https://www.energy.gov/node/4851606). US DOE, 2025-06-26. *Used for:* 23 RTE projects, about $1.4 million, up to nine months of no-cost facility access
- `dykhouse2025`: [Trends in spinal implant utilization and pricing (J Craniovertebral Junction & Spine 15(4):404-410)](https://doi.org/10.4103/jcvjs.jcvjs_115_24). Dykhouse et al., from Orthopedic Network News purchase orders, 2025-01. *Used for:* 2022, 244 hospitals: metal interbody devices in 65 % of interbody procedures, PEEK 21 %, allograft 13 %; allograft device price $3,685 (2013) to $2,004 (2022); metal and PEEK prices unchanged; average procedure cost $13,457 lumbar, $5,184 cervical
- `edison_e1`: [Edison literature answer: hydrogen-ready premix burners (e1_h2burner)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1737396f/market/cross-field/edison/e1_h2burner.md). Edison Scientific, PaperQA3 high, 2026-12-23. *Used for:* cross-checks: about 200 heavy-duty units a year x 84-96 nozzles; 15,000-32,000 nozzle service events a year; no public burner price; Hillabee's turbine and blend
- `edison_e2`: [Edison literature answer: cooled first-stage vanes and nozzle segments (e2_vane)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1737396f/market/cross-field/edison/e2_vane.md). Edison Scientific, PaperQA3 high, 2026-12-23. *Used for:* about 1,760 hot-gas-path inspections a year (est.); 22-32 first-stage segments a set; 30-50 % replaced at each; 7F set $1.5-3M at OEM prices (trade-press est.); printed share under 5 % (est.)
- `edison_e2_r2`: [Edison literature answer, round 2: public sources for row-1 vane prices (e2_prices_r2)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/3505c48a/market/cross-field/edison/e2_prices_r2.md). Edison Scientific, PaperQA3 high, 2026-12-23. *Used for:* no public price for a heavy-duty row-1 nozzle set or segment, no new-to-repair price ratio and no scrap share at inspection; the $1-3M a set stays unverified; casting lead time 60-90+ weeks (barlock2026)
- `edison_i1`: [Edison literature answer: porous titanium interbody cages (i1_cage)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1737396f/market/cross-field/edison/i1_cage.md). Edison Scientific, PaperQA3 high, 2026-12-23. *Used for:* 470,000-650,000 interbody devices a year (est.); printed titanium the majority of metal cages (inference); contract printers; manufacturing cost $50-500 a cage (est.)
- `edison_i3`: [Edison literature answer: patient-specific CMF and talus implants (i3_psi)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1737396f/market/cross-field/edison/i3_psi.md). Edison Scientific, PaperQA3 high, 2026-12-23. *Used for:* cranioplasty, mandible and orbital volumes and printed shares (est.); PSI lead times; talus HDE has no public distribution count
- `edison_n1`: [Edison literature answer: debris-filtering bottom nozzles (n1_debris)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1737396f/market/cross-field/edison/n1_debris.md). Edison Scientific, PaperQA3 high, 2026-12-23. *Used for:* US and world reload estimates (cross-check); bottom nozzle 1-5 % of fabrication cost (est.); debris share of failures; US failed cores a year
- `edison_n1_r2`: [Edison literature answer, round 2: debris fuel failures, counts and cost (n1_failures_r2)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/3505c48a/market/cross-field/edison/n1_failures_r2.md). Edison Scientific, PaperQA3 high, 2026-12-23. *Used for:* IAEA failure counts and cause shares (checked against the IAEA PDF); cost per failure $1.4-12.3M for utility and vendor (Rudling and Patterson 2015) and $1M to more than $20M (Lemons 2008, via Rudling 2024); first debris filters cut debris failures by about 80-90 %; no public data yet on printed filters
- `edison_n2`: [Edison literature answer: irradiation-test capsules (n2_capsule)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1737396f/market/cross-field/edison/n2_capsule.md). Edison Scientific, PaperQA3 high, 2026-12-23. *Used for:* HFIR, ATR and MITR position-cycle ceilings; 100-300 HFIR rabbits a year (est.); NSUF award counts
- `edison_qual`: [Edison literature answer: qualification cost, time and value (qual_value)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1737396f/market/cross-field/edison/qual_value.md). Edison Scientific, PaperQA3 high, 2026-12-23. *Used for:* 510(k) clearance 5.5 months on average; test package $50-250K (est.); replacement energy $95-104/MWh
- `eia_h2_2024`: [U.S. electric power sector explores hydrogen cofiring at natural gas-fired plants (Today in Energy)](https://www.eia.gov/todayinenergy/detail.php?id=63084). US Energy Information Administration, 2024-09-12. *Used for:* the ten US plants with hydrogen cofiring plans, construction or tests, with blend fractions
- `eia_snf_tab2`: [Spent nuclear fuel, Table 2: Nuclear power plant data as of December 31, 2017](https://www.eia.gov/nuclear/spent_fuel/ussnftab2.php). US EIA, 2018. *Used for:* core size (assemblies) per reactor: data/eia_reactors_2017.csv; 63 PWRs with 11,534 and 31 BWRs with 21,516 core assemblies at end-2017
- `eia_snf_tab3`: [Spent nuclear fuel, Table 3: Annual commercial spent fuel discharges and burnup](https://www.eia.gov/nuclear/spent_fuel/ussnftab3.php). US EIA, 2018. *Used for:* 7,561 assemblies discharged a year in 2010-2017 (3,256 PWR, 4,305 BWR; via fission_anchors)
- `eia_wholesale_2025`: [Forecast wholesale power prices and retail electricity prices rise modestly in 2025](https://www.eia.gov/todayinenergy/detail.php?id=64384). US Energy Information Administration (Today in Energy), 2025-01-27. *Used for:* 'the 11 wholesale prices we track in STEO will average $40 per megawatthour (MWh) in 2025' (demand-weighted): the price of E2's extra output
- `energy_anchors`: [Three candidate anchor parts (energy), ANCHORS.md](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/74b8cb1/reference-parts/energy/ANCHORS.md). DAL issue 578, PR 618, 2026-12-18. *Used for:* E1 and E2: SGT-800 burner counts, customer types, per-segment vane prices (est.), printed-vane field hours
- `epri_mta_nf004`: [Increase fuel reliability, performance, and safety combined with lower fuel costs by using accident tolerant fuel with higher enrichment and burnup (MTA-NF-004)](https://nuclearplantmod.epri.com/MTA-NF-004). EPRI (Nuclear Plant Modernization), 2020-12-15. *Used for:* 'If a fuel failure is prevented, there may be an additional $1-5M in cost avoidance' (N1's $2M a failure)
- `epri_psm_2025`: [From powder to power: advancing gas turbines with 3D printing (EPRI/ASM conference abstract)](https://asm.confex.com/asm/epri24/webprogram/Paper63134.html). PSM (Hanwha) at EPRI/ASM, 2025-02. *Used for:* PSM's printed GTOP7 row-1 vanes: multiple installations, fleet leader past 25,000 h
- `farley_ltas`: [First-ever additively manufactured debris-filtering bottom nozzles installed at Farley Nuclear Plant](https://sg.finance.yahoo.com/news/first-ever-additively-manufactured-debris-175234358.html). Westinghouse via Yahoo Finance, 2024. *Used for:* four lead test assemblies delivered to Farley (Southern Nuclear) in Q1 2024
- `faulkner2022`: Fuel failures: recent experience and their mitigation. Faulkner et al., EPRI, 2022. *Used for:* US fleet 2014-2019: 2-5 PWR and 4-7 BWR cores a year with failed rods, debris the dominant cause (via edison_n1)
- `fda_am_2017`: [Technical considerations for additive manufactured medical devices (guidance)](https://www.fda.gov/media/97633/download). FDA, 2017-12-05. *Used for:* the qualification route for printed cages and patient-matched devices
- `fda_h200001`: [HDE H200001, Patient Specific Talus Spacer](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfhde/hde.cfm?id=H200001). FDA HDE database, 2021-02-17. *Used for:* holder Paragon 28 (Englewood, Colorado); product code QNN; supplements S001-S009; no distribution count published
- `fda_h230003`: [restor3d Total Talus Replacement, H230003](https://www.fda.gov/medical-devices/recently-approved-devices/restor3d-total-talus-replacement-h230003). FDA, 2023-11-17. *Used for:* the second printed talus HDE
- `fda_hde`: [Humanitarian Device Exemption (program page)](https://www.fda.gov/medical-devices/premarket-submissions/humanitarian-device-exemption). FDA, 2025. *Used for:* HUD: at most 8,000 US patients a year; the annual distribution number is devices per patient per year x 8,000
- `fission_anchors`: [Three candidate anchor parts: nuclear fission, ANCHORS.md](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9014e4/reference-parts/nuclear-fission/ANCHORS.md). DAL issue 576, PR 589, 2026-12-17. *Used for:* N1 and N2: worldwide assembly count, nozzle price estimate, HFIR rabbits, NSUF award size, AMBN status
- `ge_debary`: [Supporting Duke Energy's hydrogen transition (case study)](https://www.gevernova.com/gas-power/resources/case-studies/supporting-duke-energy-hydrogen-transition). GE Vernova, 2024. *Used for:* DeBary (Florida): a GE 7E upgraded to burn up to 100 % hydrogen (a retrofit)
- `ge_longridge`: [Long Ridge Energy (case study)](https://www.ge.com/gas-power/resources/case-studies/long-ridge-energy). GE Vernova, 2022. *Used for:* Long Ridge (Ohio): one GE 7HA.02, 5 % hydrogen test in March 2022
- `ge_magnolia`: [Kindle Energy awards 7HA.03 combined cycle plant equipment order to GE for Magnolia](https://www.gevernova.com/news/press-releases/kindle-energy-awards-7ha03-combined-cycle-plant-equipment-order-to-ge-for-magnolia). GE Vernova, 2022. *Used for:* Magnolia (Louisiana): one GE 7HA.03, able to burn up to 50 % hydrogen
- `gev_7f`: [7F gas turbine (product page)](https://gevernova.com/gas-power/products/gas-turbines/7f). GE Vernova, 2026. *Used for:* more than 950-960 7F.04 and 7F.05 units installed
- `gev_ar2025`: [GE Vernova 2025 annual report](https://www.gevernova.com/investors/annual-report). GE Vernova, 2026. *Used for:* about 7,000 GE Vernova gas turbines installed, about half the world's installed gas base (GE's claim)
- `gev_netl2024`: [GE Vernova, Advanced Manufacturing Works overview (NETL FECM 2024)](https://netl.doe.gov/sites/default/files/netl-file/24FECM_SC_Johnson.pdf). GE Vernova / NETL, 2024. *Used for:* Greenville: more than 25,000 printed gas-turbine parts shipped, cumulative (from PR 591's sources)
- `gev_q4_2025`: [GE Vernova Q4 gas turbine orders surge 74%](https://finance.yahoo.com/news/ge-vernova-q4-gas-turbine-104353017.html). Utility Dive via Yahoo Finance, 2026-01. *Used for:* GE Vernova Q4 2025 orders: 41 heavy-duty and 18 aeroderivative gas turbines; 20 GW a year of output by mid-2026
- `gnf_columbia`: [Energy Northwest extends nuclear fuel supply contract with GNF](https://www.power-eng.com/nuclear/energy-northwest-extends-nuclear-fuel-supply-contract-with-gnf/). Power Engineering, 2016-01-06. *Used for:* Columbia (BWR): GNF, five reloads 2019-2027, about $90 million; GNF2 fuel from Wilmington NC
- `gnf_cooper`: [Global Nuclear Fuel awarded $100 million-plus lifetime contract for fuel reloads at Cooper](https://www.ge.com/news/press-releases/global-nuclear-fuel-awarded-100-million-plus-lifetime-contract-fuel-reloads-cooper). GE (press release), 2008. *Used for:* Cooper (BWR, Nebraska): GNF fuel for the plant's life
- `gt2023_abd900`: [Super-solvus heat treatment of LPBF ABD-900AM (ASME GT2023-102648)](https://doi.org/10.1115/GT2023-102648). ASME Turbo Expo, 2023. *Used for:* creep-rupture life of printed ABD-900AM tripled by heat treatment (via energy_anchors)
- `harper2024`: [Hydrogen co-firing demonstration in a Siemens SGT6-6000G at Constellation's Hillabee station (J Eng Gas Turbines Power)](https://doi.org/10.1115/1.4067181). Harper et al., EPRI, Constellation, Siemens Energy, 2024. *Used for:* Hillabee: one of two SGT6-6000G units ran up to 38.8 vol% hydrogen on unaltered combustion hardware (via edison_e1)
- `hcup_2018`: [Costs for spine fusions, 2018 (HCUP infographic)](https://hcup-us.ahrq.gov/reports/infographics/281_spinal-fusions.jsp). AHRQ, 2021. *Used for:* about 455,500 US hospital stays for spinal fusion in 2018 (via implants_anchors)
- `iaea_fuel_failures`: [Review of fuel failures in water cooled reactors 2006-2015 (IAEA NF-T-2.5)](https://www-pub.iaea.org/MTCD/Publications/PDF/PUB1864_web.pdf). IAEA, 2019. *Used for:* 490 failed PWR and 137 failed BWR assemblies worldwide in 2006-2015; debris 19.5 % (2007-2010) and 33.7 % (2011-2015) of identified PWR causes and 61.8 % of BWR causes (2006-2015); WWER-1000s 21.5 failures per 1,000 discharged assemblies, debris the main identified cause (PDF read 2026-12-23)
- `imp_catalog`: [reference-parts/medical-implants/catalog.csv (122 printed cage products)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9554d5/reference-parts/medical-implants/catalog.csv). DAL issue 579, PR 600, 2026-12-18. *Used for:* the cage products counted by 510(k) holder and state in data/i1_cage_510k.csv
- `implants_anchors`: [Three candidate anchor parts: medical implants, ANCHORS.md](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9554d5/reference-parts/medical-implants/ANCHORS.md). DAL issue 579, PR 600, 2026-12-18. *Used for:* I1 and I3: US spinal fusion stays, metal share, cage and patient-specific price estimates, HDE cap
- `inl_irradiation_2024`: [INL irradiation testing capabilities (NSUF program review slides)](https://nrds.inl.gov/dataset/2024_nsuf_annual_program_review/resource/7deb7b7f-535e-47eb-b728-e949bbcd39dc/download/11_woolstenhulme_inl-irradiation-capacities.pdf). Idaho National Laboratory, 2024-04. *Used for:* ATR at power about 200 days a year; drop-in capsules, gas lead-outs and loops; new instrumented capsules from 2025
- `klinger2003`: Experience and reliability of Framatome ANP's PWR and BWR fuel. Klinger et al., IAEA technical meeting, 2003. *Used for:* no debris failures in PWR fuel with TRAPPER or FUELGUARD filtering bottom nozzles (via edison_n1)
- `kormi2026`: [Patient-specific implants are cost-effective in orbital reconstruction (J Plastic Surgery and Hand Surgery)](https://doi.org/10.2340/jphs.v61.46676). Kormi et al., Helsinki University Hospital, 2026. *Used for:* hospital prices: patient-specific titanium orbital implant EUR 917.60, preformed stock plate EUR 667.60, titanium mesh EUR 595.70 (via edison_i3)
- `lawless2022`: [Review of cost analyses of virtual surgical planning in head and neck reconstruction](https://doi.org/10.20517/2347-9264.2021.108). Lawless et al., 2022. *Used for:* VSP saves 67.4 OR minutes, $3,201.50 a case (via edison_i3)
- `lfw_gt`: [Status of additive manufacturing for gas turbine components](https://www.laserfocusworld.com/industrial-laser-solutions/article/14221303/status-of-additive-manufacturing-for-gas-turbine-components). Laser Focus World / Industrial Laser Solutions, 2020. *Used for:* Siemens: more than 2,000 burners repaired by AM since 2013; burner-tip repair lead time cut 90 % (from PR 591's sources)
- `lindback2023`: [Development and validation under engine operation environment of additively manufactured hot turbine parts (ASME GT2023-103771)](https://doi.org/10.1115/gt2023-103771). Lindback et al., Siemens Energy, 2023-06. *Used for:* SGT-800 printed vane 1: more than 20 % less cooling air, 56 C lower mean metal temperature (via edison_e2)
- `list2025`: [Design and demonstration of additively manufactured irradiation capsule components (Nuclear Technology)](https://doi.org/10.1080/00295450.2025.2504734). List et al., ORNL, 2025. *Used for:* 20 sets of LPBF 316L capsule parts printed on one plate in 17 hours (via edison_n2)
- `locke2025`: [Development of hydrogen burner for FT4000 aeroderivative engine (final report)](https://doi.org/10.2172/3009655). Locke, Mitsubishi Power Aero, DOE, 2025. *Used for:* a hydrogen burner development program cost $3.73M (DOE $2.53M, industry $1.2M): 11 concepts, 6 rig-tested, 2 chosen (via edison_e1)
- `lund_sgt800`: [Measurements and LES of a SGT-800 burner in a combustion rig](https://portal.research.lu.se/en/publications/measurements-and-les-of-a-sgt-800-burner-in-a-combustion-rig/). Lund University, 2015. *Used for:* the SGT-800 has 30 DLE burners in its annular combustor (via energy_anchors)
- `materialise_2025`: [35 years of making a difference for a healthier tomorrow](https://www.materialise.com/en/inspiration/articles/35-years-making-difference-healthier-tomorrow). Materialise, 2025-06-17. *Used for:* an upper bound for I3: 500,000+ patient-specific models, guides and implants made to date and about 60,000 patients helped a year (all products; scope not stated)
- `mhi_ipp`: [IPP Renewed (reference page)](https://power.mhi.com/regions/amer/references/IPP-Renewed). Mitsubishi Power, 2023. *Used for:* two M501JAC units at Delta, Utah (840 MW), 30 % hydrogen at start, 100 % by 2045
- `mhi_m501j`: [M501J Series (product page)](https://power.mhi.com/products/gasturbines/lineup/m501j). Mitsubishi Power, 2026. *Used for:* M501J and M501JAC: 16 combustor cans per unit
- `mit_nrl_incore`: [In-core experiments (facility page)](https://nrl.mit.edu/facilities/in-core). MIT Nuclear Reactor Laboratory, 2026. *Used for:* MITR holds up to three in-core irradiation facilities at once
- `navrotsky2025`: [Gas turbines performance improvement enabled by additive manufacturing (E3S Web of Conferences 663)](https://doi.org/10.1051/e3sconf/202566301011). Siemens Energy, 2025. *Used for:* Siemens Energy printed parts above 1.7 million operating hours by 2025; printed IN939 vanes to 30,000 h (from PR 591's sources)
- `nei_2009`: [Leaker leaders look back](https://www.neimagazine.com/analysis/leaker-leaders-look-back/). Nuclear Engineering International, 2009-11-03. *Used for:* Watts Bar: startup limits after leaking rods lost about two days of generation, roughly $2 million
- `nrc_comanche_2023`: [Comanche Peak: license amendment request to apply Westinghouse PAD5 and Full Spectrum LOCA (TXX-23040)](https://www.nrc.gov/docs/ML2315/ML23152A266.pdf). Luminant (Vistra) to the NRC, 2023-06-01. *Used for:* Comanche Peak adopts Westinghouse's PAD5 fuel performance model and FSLOCA method, so its fuel is Westinghouse's (inference)
- `nrc_diablo_2025`: [PG&E letter DCL-25-087: license amendment request for Westinghouse ADOPT fuel, Diablo Canyon Units 1 and 2](https://www.nrc.gov/docs/ML2534/ML25344A429.pdf). PG&E to the NRC, 2025-10. *Used for:* Diablo Canyon: 193 assemblies a core of Westinghouse 17x17 fuel (Optimized Fuel Assembly), Optimized ZIRLO cladding, Westinghouse ADOPT pellets proposed
- `nrc_wolfcreek_2019`: [Wolf Creek Generating Station, Unit 1: issuance of Amendment No. 221 re: transition to Westinghouse core design and safety analyses](https://www.nrc.gov/docs/ML1910/ML19100A122.pdf). NRC, 2019-05-31. *Used for:* Wolf Creek's core operating limits cite Westinghouse VANTAGE+ fuel and Optimized ZIRLO; core design moved to Westinghouse
- `nsuf_rte_2026`: [RTE program presentation, NSUF annual program review](https://nrds.inl.gov/dataset/ae5f9832-9b89-4809-892c-39e0ba2f30a5/resource/1cbdadd5-140d-40c7-b1c0-43dd3a2ef14e/download/swartz-rte-presentation-annual-program-review-5.6.2026.pdf). Nuclear Science User Facilities (INL), 2026-05-06. *Used for:* FY2025 RTE calls: 52 awards from 161 proposals
- `openfda_510k`: [openFDA device 510(k) endpoint (queried by i1_cage_makers.py)](https://open.fda.gov/apis/device/510k/). FDA, 2026-12-23. *Used for:* applicant, city, state and decision date for each cataloged cage's 510(k)s: data/i1_cage_510k.csv
- `openfda_reglist`: [openFDA device registration and listing endpoint (queried by i1_cage_makers.py)](https://open.fda.gov/apis/device/registrationlisting/). FDA, 2026-12-23. *Used for:* each cage's current site: the specification developer or manufacturer that lists it under its 510(k)s today (data/i1_cage_510k.csv); for example Addivation Medical in Reno (registration 3023434937) and Xtant Medical in Belgrade, MT for the TiPlus cages
- `ornl_capsules_2025`: [3D-printed steel capsules endure nuclear reactor testing](https://www.ornl.gov/news/3d-printed-steel-capsules-endure-nuclear-reactor-testing). Oak Ridge National Laboratory, 2025-07. *Used for:* 40 printed capsules on one build plate (via fission_anchors)
- `ornl_gt_2026`: [ORNL workshop tackles gas turbine supply chain crisis](https://www.ornl.gov/organization-news/ornl-workshop-tackles-gas-turbine-supply-chain-crisis). Oak Ridge National Laboratory, 2026-04-17. *Used for:* turbine deliveries stretched to 5-7 years in some cases; slow casting and forging; AM for components and repair a priority
- `ornl_tm_2025_3953`: [ORNL/TM-2025/3953](https://www.osti.gov/biblio/2588255). Oak Ridge National Laboratory (OSTI 2588255), 2025. *Used for:* as many as about 600 rabbits a year may be used in HFIR, most machined and welded aluminum (via fission_anchors)
- `ornl_tm_2026_4722`: [ORNL/TM-2026/4722](https://www.osti.gov/biblio/3413706). Oak Ridge National Laboratory (OSTI 3413706), 2026. *Used for:* five printed 316H liners sent to INL for molten-salt tests in ATR, FY2026 (via fission_anchors)
- `pasadena_2024`: [Agenda report: increase the purchase order with General Electric Company to repair Glenarm Turbine 5 (item 6)](https://ww2.cityofpasadena.net/2024%20Agendas/Jun_03_24/AR%206.pdf). City of Pasadena Water and Power Department, 2024-06-03. *Used for:* Glenarm GT-5 is a GE LM6000 PG; GE's revised repair quote put a new set of fuel nozzles at $481,500 and listed $114,736 for the stage-one nozzle assembly (E2 cross-check)
- `pasadena_2025`: [Agenda report: contract with OEM Parts Network to furnish and deliver fuel nozzles for the gas turbine at the Glenarm Power Plant (item 6)](https://ww2.cityofpasadena.net/2025%20Agendas/Dec_15_25/AR%206.pdf). City of Pasadena Water and Power Department, 2025-12-15. *Used for:* a set of fuel nozzles for Glenarm GT-3 (model not stated): single responsive bid $486,427 of five, 'in line with current industry pricing'
- `peel2022`: [A new design process intervention to promote efficient, evidenced, and safe development of patient-specific implants (thesis)](https://doi.org/10.25401/cardiffmet.10099418.v1). Peel, Cardiff Metropolitan University, 2022. *Used for:* PSI lead times: DePuy Synthes about 15 days, Stryker 14 working days, KLS Martin 12-22 days; 7 working days best case (via edison_i3)
- `peralta2016`: [Towards rapid qualification of powder-bed laser additively manufactured parts (Integrating Materials and Manufacturing Innovation 5)](https://doi.org/10.1186/s40192-016-0052-5). Honeywell Aerospace et al., DARPA Open Manufacturing, 2016. *Used for:* the faster-qualification cuts: 40 % of qualification time and 20 % of its cost (same as PR 591)
- `peters2026`: [Clearance time and effective patent term in medical devices (preprint)](https://doi.org/10.21203/rs.3.rs-11021405/v1). Peters, 2026. *Used for:* 510(k) clearance takes 5.5 months on average, 10.4 months at the 90th percentile (via edison_qual)
- `petrie2017`: Nuclear Science User Facility irradiations in HFIR (rabbit and target positions). Petrie et al., ORNL, 2017. *Used for:* HFIR: about 7 cycles a year, up to 267 rabbit and 30 target positions (via edison_n2)
- `pgj_magnolia`: [Blackstone brings 694 MW Magnolia gas plant online in Louisiana](https://pgjonline.com/news/2026/february/blackstone-brings-694-mw-magnolia-gas-plant-online-in-louisiana). Pipeline & Gas Journal, 2026-02. *Used for:* Magnolia in commercial operation in February 2026
- `power_eng_2012`: [Nuclear fuel failure detection: innovative and critical analysis saves millions](https://www.power-eng.com/nuclear/nuclear-fuel-failure-detection-innovative-and-critical-analysis-saves-millions/). Power Engineering, 2012. *Used for:* a mid-cycle outage costs about $1 million a day and about $10 million on average (via fission_anchors)
- `power_eng_nozzles`: [Repairing hot section nozzles can be cost-effective](https://www.power-eng.com/operations-maintenance/repairing-hot-section-nozzles-can-be-cost-effective/). Power Engineering, 2010s. *Used for:* buying new nozzle segments often costs about ten times their repair
- `powermag_sgt800`: [Gas turbines meet surging demand with mid-size builds and plant upgrades](https://www.powermag.com/partner-content/gas-turbines-meet-surging-demand-with-mid-size-builds-and-plant-upgrades/). POWER (partner content), 2025. *Used for:* more than 620 SGT-800 installations (via energy_anchors)
- `pwc_lumbar_2026`: [Worldwide lumbar interbody fusion cages market research](https://pmarketresearch.com/worldwide-lumbar-interbody-fusion-cages-market-research). PW Consulting (pmarketresearch.com), a trade report, 2026-06-10. *Used for:* trade estimate (method not public): printed titanium 36.5 % ($1.04B) and PEEK 51.5 % ($1.46B) of worldwide lumbar cage revenue in 2025
- `rudling2024`: Fuel reliability assessment through radiochemistry analysis. Rudling et al., from IAEA data, 2024. *Used for:* debris fretting caused 33.7 % of identified PWR and 66.0 % of BWR fuel failures worldwide in 2011-2015 (via edison_n1)
- `shropshire2009`: [Advanced fuel cycle cost basis](https://doi.org/10.2172/911948). Shropshire et al., INL, 2009. *Used for:* LWR fabrication $200-300/kgU (PWR) and $250-350/kgU (BWR), 2007 USD: about $115-138K a PWR assembly (via edison_n1)
- `siemens_fy2025`: [Siemens Energy fulfills all commitments and increases mid-term outlook (FY2025 results)](https://www.siemens-energy.com/global/en/home/press-releases/siemens-energy-fulfills-all-commitments---and-increases-mid-term.html). Siemens Energy, 2025-11. *Used for:* 194 gas turbines sold in FY2025 (100 in FY2024, per the Q4 call)
- `spglobal_2025`: [Global gas turbine demand enters new growth cycle](https://www.spglobal.com/energy/en/news-research/blog/electric-power/082526-global-gas-turbine-demand-enters-new-growth-cycle). S&P Global Commodity Insights (with McCoy Power Reports), 2025-08. *Used for:* global gas-turbine orders above 100 GW in 2025; US heavy-duty orders 51 GW
- `stp_westinghouse`: [Westinghouse, STP announce long-term nuclear fuel contract](https://www.power-eng.com/nuclear/westinghouse-stp-announce-long-term-nuclear-fuel-contract/). Power Engineering, 2000. *Used for:* South Texas Project: Westinghouse fabrication for both units through the end of their licenses, about $250 million
- `synthesis_checks`: [Consistency check across the five threads (CONSISTENCY.md, checks C2, C3 and C6)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/fbbf961/market/cross-field/synthesis/CONSISTENCY.md). DAL issue 569, PR 645, 2026-12-23. *Used for:* the stand-in labels' FT-1 wording (FT-1 prints AlSi10Mg and 316L, so the other alloys' parts go to a partner machine) and the I1 regional count by each company's current site
- `thread2_e2_vane`: [Row-1 turbine vane, 501F class (SGT6-5000F): reconstruction (RECONSTRUCTION.md)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/95775af/assemblies/cross-field/vane/psm-gtop7-abd900-am-row1-vane/RECONSTRUCTION.md). DAL issue 637, PR 641 (thread 2), 2026-12-23. *Used for:* E2's stand-in: PSM's 501F-class row-1 vane rebuilt to grade C (166 mm span, 247 mm chord, 838.5 cm3), too big for FT-1 even as a full-size slice, so its FT-1 print is a trailing-edge coupon
- `tripoli2023`: Additive manufacturing gas turbine high pressure nozzle (NovaLT12 first-stage sectors in NP110). Tripoli et al., Baker Hughes, 2023. *Used for:* 5 printed first-stage nozzle sectors of 22 ran more than 20,000 h in a commercial NovaLT12 (via edison_e2)
- `tritanium_cost`: [Clinical and cost-effectiveness of lumbar interbody fusion using Tritanium posterolateral cage vs PEEK (Spine Surg Relat Res)](https://doi.org/10.22603/ssrr.2021-0252). single center, 228 patients, 2022. *Used for:* same direct surgery cost with printed Tritanium as with PEEK cages (via implants_anchors)
- `turbomag_2024`: [Gas turbine market report: 2024 posts highest units, MWs in 22 years](https://www.turbomachinerymag.com/view/gas-turbine-market-report-2024-posts-highest-units-mws-in-22-years). Turbomachinery Magazine (Dora Partners, McCoy data), 2025. *Used for:* nearly 500 gas-turbine units and almost 60 GW ordered worldwide in 2024
- `utilitydive_siemens`: [Elevated demand for gas turbines could persist through 2035: Siemens Energy](https://www.utilitydive.com/news/elevated-demand-for-gas-turbines-could-persist-through-2035-siemens-energy/874839/). Utility Dive, 2025. *Used for:* Siemens Energy capacity: about 35 large and 80 medium gas turbines a year, adding 15 and 20
- `vsp_cost_model`: [Clinical outcomes and cost analysis of fibula free flaps: CAD/CAM versus conventional technique](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9224908/). PMC9224908, 2022. *Used for:* patient-specific mandible plates and cutting guides made within 10 business days at one US center; CAD/CAM cost comparable to freehand
- `wec_ambn_2024`: [Westinghouse's additive manufacturing innovation improves safety and efficiency in operating nuclear reactors](https://info.westinghousenuclear.com/news/westinghouses-additive-manufacturing-innovation-improves-safety-and-efficiency-in-operating-nuclear-reactors). Westinghouse Electric Company (press release), 2024-06-26. *Used for:* 'increases bottom nozzle debris resistance from 65% to 96%' (in testing); four lead test assemblies at Farley, Q1 2024
- `wna_econ`: [Economics of nuclear power](https://world-nuclear.org/information-library/economic-aspects/economics-of-nuclear-power). World Nuclear Association, 2025. *Used for:* indicative fabrication cost $300/kgU (via fission_anchors)
- `wna_fab`: [Nuclear fuel and its fabrication](https://world-nuclear.org/information-library/nuclear-fuel-cycle/conversion-enrichment-and-fabrication/fuel-fabrication). World Nuclear Association, 2025. *Used for:* 7,000 t a year of LWR fuel; the fuel vendors outside the US (via fission_anchors)
- `wna_us_fuel`: [US nuclear fuel cycle](https://world-nuclear.org/information-library/country-profiles/countries-t-z/usa-nuclear-fuel-cycle). World Nuclear Association, 2026. *Used for:* US fabrication plants: Westinghouse Columbia SC 1,600 t/yr (PWR and BWR), Framatome Richland WA 1,200 t/yr, GNF Wilmington NC 1,000 t/yr (BWR)
- `wnn_palo_verde`: [Next generation fuel for Palo Verde](https://world-nuclear-news.org/articles/next-generation-fuel-for-palo-verde). World Nuclear News, 2015. *Used for:* Westinghouse makes Palo Verde's fuel (via anchor_inputs)
- `xtant_fortilink`: [Fortilink-TC (product page)](https://xtantmedical.com/?p=4203). Xtant Medical (Belgrade, Montana), 2025. *Used for:* a laser-melted Ti-6Al-4V cage from a Montana maker (via anchor_inputs)
<!-- sources:end -->
