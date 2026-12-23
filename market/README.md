# Who buys the six anchor parts, how many, and at what price

Thread 1 of 5 of [DAL issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568), from
[DAL issue 570](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/570). For six metal AM parts this
folder estimates who buys each one (by customer type), how many a year, the price today, the conventional route's
price and lead time, the incumbent supplier and process, how hard qualification is, and what a new alloy or a
faster qualification would be worth. A wider table puts the same customer types outside aerospace in context.

**Status: draft (2026-12-17; qualification inputs from thread 3's final matrix at `0270678`, 2026-12-18).** Every number
carries a source key and a method; estimates say "est." and show their arithmetic. See
[Open questions](#open-questions) for what is still weak.

Sibling threads: [#571](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/571) (renders and test
animations), [#572](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/572) (qualification; the
`qualification/summary.csv` of its final PR, [#590](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/590)
at `0270678`, sets the qualification cost and time used here),
[#573](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/573) (letters of intent) and
[byu-vcl#579](https://github.com/vertical-cloud-lab/byu-vcl/issues/579) (twin campaigns, which read
`part_volumes.csv` from this branch).

## Files

| File | What it holds |
|---|---|
| [`part_volumes.csv`](part_volumes.csv) | One row per part and customer type, plus one `all (total)` row per part: units, prices, lead times, qualification, value columns, evidence, sources and method |
| [`nonaero_context.csv`](nonaero_context.csv) | The wider table: the same customer types outside aerospace |
| [`sources.csv`](sources.csv) | Every source key with its title, organization, date, link and what it was used for |
| [`build_part_volumes.py`](build_part_volumes.py) | Writes the three CSVs and the generated tables in this README, and computes every derived column |
| [`parts_data.py`](parts_data.py), [`market_data.py`](market_data.py) | The typed-in numbers and their sources (edit these, not the CSVs) |
| [`plot_summary.py`](plot_summary.py), [`figures/`](figures/) | The two charts below |
| [`sensitivity.py`](sensitivity.py), [`sensitivity.csv`](sensitivity.csv) | Monte Carlo ranges (P10, P50, P90) of annual spend and of the value of a faster qualification, and which input moves each value most |
| [`edison/`](edison/) | The eight Edison literature queries and the two Edison audits of the CSV: scripts, task ids, answers, metadata, full trajectories and every file Edison wrote |

Rebuild with `python market/build_part_volumes.py && python market/plot_summary.py && python market/sensitivity.py`.

## Summary

The units in each total row count different things, and the second line of each part says what (`unit_counted`
in the CSV has the full definition). P1, P2 and P6 count the part's whole family by any manufacturing route, P3
the exact part, P4 the documented printed titanium brackets, and P5 the family of printed military spares. All
prices are in 2025-2026 US dollars per part; older figures are converted with CPI-U (2013 x1.38, 2017 x1.31).

<!-- summary:start -->
| Part | Units/yr (low / **mid** / high) | Printed price per part | Conventional price | Lead time, printed vs conventional | Annual spend, mid | Qualification difficulty (1-5) | Yearly benefit of a qualified new alloy or process, mid | Value of a 40% faster qualification, mid |
|---|---|---|---|---|---|---|---|---|
| `P1-injector` LOX injector<br>*counts main injectors, any route* | 500 / **900** / 1,300 | $20K / **$52.5K** / $200K | $40K / **$105K** / $400K | 3-12 wk vs 26-78 wk | $47.2M | 4 | $7.09M/yr | $3.94M |
| `P2-tank` Ti propellant tank<br>*counts ESPA-class and smaller tanks, any route* | 46 / **85** / 136 | $30K / **$60K** / $80K | $100K / **$200K** / $500K | 8-16 wk vs 35-104 wk | $5.1M | 3 | $1.78M/yr | $714K |
| `P3-fuelnozzle` LEAP fuel nozzle tip<br>*counts the exact part* | 27,300 / **42,000** / 57,800 | $700 / **$2K** / $3K | $1K / **$2.9K** / $4.3K | 2-6 wk vs 52-78 wk | $84M | 5 | $5.14M/yr | $2.98M |
| `P4-pylonbracket` A350 pylon bracket<br>*counts printed Ti brackets on A350 and 787* | 291 / **530** / 1,356 | $800 / **$2.48K** / $4.19K | $520 / **$1.25K** / $3K | 2-8 wk vs 8-39 wk | $1.31M | 4 | $828K/yr | $314K |
| `P5-kickbracket` F-22 kick bracket<br>*counts printed military aircraft spares* | 1,300 / **5,000** / 20,000 | $300 / **$1.5K** / $5K | $600 / **$3K** / $10K | 0.4-3 wk vs 17-121 wk | $7.5M | 2 | $6.56M/yr | $8.45M |
| `P6-horn` mm-wave feed horn (Al)<br>*counts satellite feed horns, any route* | 1,170 / **2,440** / 4,880 | $1K / **$4K** / $10K | $1.5K / **$6K** / $20K | 2-9 wk vs 4-48 wk | $9.76M | 2 | $878K/yr | $163K |
<!-- summary:end -->

![Units per year, price per part (printed vs conventional) and annual spend for the six anchor parts](figures/part_market_summary.png)

*Bars run from the low to the high estimate and dots mark the mid estimate. The axes are logarithmic.*

![Qualification time from thread 3, yearly benefit of a qualified new alloy or process, and the value of a 40% faster qualification, per part](figures/part_value_summary.png)

*Qualification times are thread 3's (DAL issue 572); the dot is the geometric mean used in the value formula. The benefit and value bars are mid estimates; see the method below.*

### What the numbers say

1. **Most of the spend is captive.** The two largest markets by yearly spend are made in-house by their buyers.
   GE prints every LEAP fuel nozzle tip at Auburn, Alabama (P3, about $84M a year at an estimated cost per tip),
   and the large launch companies print their own injectors (P1, about $47M). A new alloy or a faster
   qualification reaches these buyers as a qualified material or process for their own machines. It does not
   reach them as part orders. Service bureaus mostly see startups' injectors and development hardware.
2. **The merchant markets are smaller and more scattered.** At printed prices, satellite feed horns (P6) come to
   about $10M a year, military aircraft spares (P5) to $7.5M and tanks for ESPA-class spacecraft (P2) to $5.1M.
   Most of these parts are still made the conventional way, so today's spend is higher. For tanks it is about $17M
   (85 x $200K). Many buyers order these parts from outside suppliers, in lots of one to a few hundred, so a new
   supplier can enter these markets one part at a time.
3. **A faster qualification is worth most where qualification is slowest.** Thread 3 supplies the qualification
   times and costs. On those, a 40% faster qualification is worth most for P5, about $8.5M. Thread 3 puts
   sustainment approvals at 17-88 months, and while one is pending the depots keep conventional stock on the
   shelf. P1 comes next at about $4M, then P3 at about $3M. For both engine parts thread 3 counts only the part's
   own tests (9-27 months; $0.35M-$1.85M for P1, $0.87M-$4.29M for P3) and leaves the engine-level tests to the
   engine program. P1 ranks above P3 mainly because its yearly benefit is larger ($7.1M against $5.1M). A
   faster qualification is worth least for P6 and P4, about $0.2M and $0.3M. P6's qualification is already short
   and cheap. P4's printed brackets cost more than machined ones, and the fuel they save is modest at Laureijs et
   al.'s fuel values.
4. **Printing is not always cheaper.** At the mid estimates a printed titanium bracket (P4) costs about twice what
   a conventional one does: $2,480 against $1,250, both estimates. Its row shows a loss per part. Its value lies
   in weight (fuel burned over the aircraft's life) and in titanium lead times, so P4's benefit column counts the
   fuel saved by converting more brackets.
5. **Aluminum (DAL issue 279) has better targets than the feed horn.** P6 carries the smallest value of a faster
   qualification of the six.
   Two larger aluminum markets sit next to it. One is waveguides and RF filters on the same satellites (about
   9,000 a year, kept as a separate row and not added to P6). The other is the aluminum spares in P5's family.
   Today those spares are redesigned in titanium, as the F-22 bracket was, or they wait for a conventional
   source, because no printable aluminum alloy with good corrosion resistance is qualified.

### The six parts

**P1, rocket main injector.** The anchor is the NASA 1.2K LOX/GH2 shear-coax injector PC020 in IN625. Its family is
main injectors for liquid rocket engines, by any route; most new designs are printed. The main buyers are launch and engine OEMs, which mostly print their
own: SpaceX, Rocket Lab, Blue Origin, Relativity and L3Harris Aerojet Rocketdyne. Other buyers are government and
university test programs (MSFC had this injector printed by a service bureau), defense primes building missile and
upper-stage engines, and startups that buy from bureaus. Volume follows engines built: about 900 Western liquid
engines in 2025, with one main injector each. No production injector price is public. The mid estimate of $52.5K is a
weighted average over the 2025 engine mix, with the arithmetic in the `method` column. The firmest anchor is NASA's
2013 work, in which the printed injector cost half as much as a machined and brazed one and took weeks instead of
months. Qualification is hard: NASA-STD-6030 Class A, then hot fire. A longer-life injector alloy matters most for
reusable engines.

**P2, small spacecraft propellant tank.** The anchor is the SDL/Velo3D/ATI half-ESPA tank in Ti-6Al-4V. Its family is
tanks for ESPA-class and smaller spacecraft. The buyers are satellite makers (ESPA-class bus makers), defense primes
and startups. The incumbents forge, machine and weld titanium tanks with welded-in propellant management devices:
Northrop Grumman (the former PSI), L3Harris (ARDE), MT Aerospace, ArianeGroup, Rafael, Nammo, IHI and Moog. Their
prices are not public, and lead times run from 8 months to 2 years; SDL puts a conventional small tank at more than
$200K and 18-24 months or more ("often"). SDL's 2025 presentation (SDL/25-3921) offers its qualified, heat-treated
half-ESPA tank for "less than $60k in about 16 weeks", and the row uses $60K as its mid price. SDL's 2024 paper
estimated under $40K in 8-12 weeks. The 2025 figure is the later one and is stated for the qualified design, so the
$40K is kept as an estimate at the low end of the range. The volume uses Edison's inputs. About 150-240 microsatellites of 10-180 kg were launched in 2024,
and 20-40% of them carry liquid chemical propulsion at about 1.25 tanks each. CubeSat tanks add 8-16 more. Together
that gives 46-136 tanks a year. Tanks for larger smallsats (180-1,200 kg) are bigger products and are left out.
Counting them, as an earlier draft did, gives 75-600 tanks, 1.6-4.4 times this range. Tanks are pressure vessels under range-safety rules, so
qualification is moderate to hard. SDL qualified the exact design in 2024, but no orders are public.

**P3, LEAP fuel nozzle tip.** The part is in CoCr, and this row counts the exact part. It has one maker and one
buyer: GE Aerospace prints every tip at Auburn for CFM's LEAP engines (CFM is GE and Safran). Each engine carries
about 18.5 tips. LEAP deliveries were about 1,800 in 2025, with about 2,100 expected in 2026, which gives about
42,000 tips a year including spares. Depots and MRO shops buy replacement nozzles, and that is where coking-driven
replacements show up. An FAA airworthiness directive prices a set of 19 nozzles at $126,000, about $6,630 each. No
outsider can sell this part. The value of a better tip alloy goes to GE, and to operators who replace fewer nozzles.
Qualification is the hardest of the six: the tip is approved within the engine's type design under FAA Part 33.
Thread 3 costs the part's own tests and rigs, $0.87M-$4.29M over 9-26 months, and leaves the engine-level tests
(the 150-hour endurance test and the initial maintenance inspection) to the engine program, as it does P1's
engine-level hot fire.

**P4, A350 pylon bracket.** Arconic (now Howmet) printed this Ti-6Al-4V bracket for Airbus in 2017. Its family is the
printed titanium brackets and fittings on the A350 and 787. The buyers are the airframers and their tier-1s: Airbus
directly, and Boeing through Spirit AeroSystems for Norsk Titanium's 787 parts. Volume is deliveries (57 A350s in
2024, 88 787s in 2025) times the few printed part types documented so far. The eligible population is far larger,
because Airbus counts hundreds of titanium brackets per aircraft. Prices come from the cost model of Laureijs et al.
(2017) and a trade-press figure for Norsk's parts. Qualification is hard and per part: EASA and FAA type design, with
no MMPDS allowables for printed titanium yet.

**P5, F-22 kick-panel bracket.** In 2018 Hill AFB installed this printed titanium bracket in place of a corroding
aluminum part. Its family is printed metal spares for US military aircraft. The buyers are the depots (Air Force air
logistics complexes, Navy fleet readiness centers and Army depots), DLA, and defense primes under product-support
contracts. AM service bureaus supply them through DLA buys. The exact part sells in tiny numbers, since the F-22 fleet
is under 200 aircraft, so the row uses the family. No family total is published. The estimate rests on two anchors: a
DLA buy of 1,300 printed F-15 pylon bumpers, and NAVAIR's goal of 1,000 approved AM part numbers. What the buyer pays
for is lead time: this bracket was printed in 3 days, where a conventional source takes months to years. Qualifying a
low-load bracket is moderate work under the Air Force's structures bulletin EZ-SB-19-01. Every part number needs its
own engineering approval, though, and that is the bottleneck.

**P6, mm-wave feed horn.** The anchor is PolarCube's 118.75 GHz corrugated horn in AlSi10Mg. Its family is feed horns
for satellites. The buyers are satellite makers (a GEO multibeam satellite carries 70-150 feeds), smallsat startups,
and government and university missions such as PolarCube itself. The incumbents machine split blocks or electroform.
Printed RF hardware comes from SWISSto12 and Optisys (feed chains and antennas) and from Airbus with 3D Systems (an RF filter). Catalog horns are cheap: a machined
W-band horn lists at $2,310. Printing therefore wins mainly on lead time and on integration, since a whole feed chain
can be printed as one part. Qualification is moderate: RF tests, vibration, thermal vacuum, and multipaction for
high-power feeds.

### Who buys, by customer type

| Customer type | Anchor parts | Make or buy | What a new alloy or a faster qualification is worth to them |
|---|---|---|---|
| Launch and engine OEMs | P1 | Mostly make, on in-house LPBF fleets (SpaceX, Rocket Lab, Blue Origin, Relativity, L3Harris); bureaus take overflow | Engine life on reusable vehicles and months off development. They buy material and qualification data, not parts |
| Satellite makers | P2, P6 | Mostly buy, in small lots: tanks from specialist tank makers, feeds from horn and RF suppliers | Lead time and mass on orbit; a qualified printed tank or feed chain they can order |
| Aircraft-engine OEMs and their suppliers | P3 | Make: GE prints all LEAP tips; suppliers cast and machine the rest of the engine | Fewer replacements (coking, oxidation); qualifying the part itself costs about $1M-$4M, before the engine program's tests |
| Airframers | P4 | Buy from tier-1s and AM suppliers (Howmet, Norsk Titanium, Spirit AeroSystems); Airbus also prints in-house | Weight and titanium lead times; a faster route to allowables for more brackets |
| Defense primes | P1, P2, P5 | Both: missile and space engines in-house; spares under product-support contracts | Speed of sustainment and of qualification under the customer's rules |
| Depots and MRO shops | P3 (replacement nozzles), P5 | Air Force and Navy depots print some spares; DLA buys from bureaus; engine MRO follows the OEM's manual | Readiness: lead times cut from years to days, and less stock held |
| Government and university test programs | P1, P6 | Buy from bureaus (NASA's injector) or print in their own labs; single test articles | Cheaper, faster test hardware and data for the next program |
| AM service bureaus | P1, P2, P4, P5, P6, as suppliers (none for P3, which GE prints itself) | Sell to the rows above (their units are counted there, so they are not added again) | Qualified materials and processes they can sell to many customers |
| Startups | P1, P2, P6 | Buy from bureaus, then bring printing in-house as they grow | Lead time and price for development hardware |

### Rows by customer type (generated)

Rows with `counts_in_total` = 0 overlap other rows (bureaus make parts that are counted at their buyers) or belong to
an adjacent family. They are listed but not added to the total.

<!-- segments:start -->
| Part | Scope | Customer type | Role | Units/yr (mid) | Example buyers | Evidence |
|---|---|---|---|---|---|---|
| `P1-injector` | exact part class | government and university test programs | end buyer | 5 | NASA MSFC and Stennis test programs; university and startup test stands (subscale workhorse injectors) | primary for the exact part (NASA 2013); units are an estimate |
| `P1-injector` | market family | launch and engine OEMs | end buyer (prints in-house) | 790 | SpaceX (Raptor, Merlin), Rocket Lab (Rutherford, Archimedes), Blue Origin (BE-4, BE-7, BE-3U), Relativity (Aeon R) | engine counts from launch counts; prices estimates |
| `P1-injector` | market family | defense primes | end buyer and maker | 25 | L3Harris (Aerojet Rocketdyne: RL10 for ULA and NASA, RS-25 for NASA); Northrop Grumman (propulsion) | contract values (primary); injector share is an estimate |
| `P1-injector` | market family | startups | end buyer | 80 | Ursa Major, Firefly, Stoke Space, Vaya Space, Vast (ex-Launcher), X-Bow (liquid programs), university spinouts | trade press; units and prices estimates |
| `P1-injector` | market family | AM service bureaus | maker for others (subset; not added) | 110 | Directed Manufacturing (NASA's 2013 injectors), Velo3D Rapid Production Solutions (e.g. a $4M two-year deal with Vaya Space covering injectors), other LPBF bureaus | trade press; estimate |
| `P2-tank` | exact part | satellite makers | end buyer | 5 | ESPA-class buses: York Space, Apex, Terran Orbital (Lockheed Martin), Blue Canyon (RTX), Millennium (Boeing), SDL's own missions | SDL's published price for the qualified tank (2025; mid and high) and its 2024 estimate (low); units estimate (no orders disclosed) |
| `P2-tank` | market family | satellite makers | end buyer | 38 | commercial Earth-observation and science smallsat makers; NASA and university missions | estimate from the family total |
| `P2-tank` | market family | defense primes | end buyer and maker | 21 | Lockheed Martin, Northrop Grumman, L3Harris (ARDE tanks), Boeing Millennium, RTX (Blue Canyon), for tactical and government ESPA-class spacecraft (Lockheed's printed Ti tank domes are for the larger LM 2100 GEO bus, outside this family) | estimate |
| `P2-tank` | market family | startups | end buyer | 21 | orbital transfer and in-space mobility startups (Momentus flew a Velo3D-printed tank on Vigoride 7; Impulse Space; Starfish Space); propulsion startups (Benchmark, Dawn Aerospace offer printed Ti or Inconel tanks) | trade press; estimate |
| `P2-tank` | market family | AM service bureaus | maker for others (subset; not added) | 9 | ATI Additive Manufacturing Products (SDL tanks), Velo3D Rapid Production Solutions, Sintavia and other LPBF titanium bureaus | estimate |
| `P3-fuelnozzle` | exact part | aircraft-engine OEMs and their suppliers | end buyer (makes in-house) | 38,900 | CFM International (GE Aerospace and Safran); nozzle-assembly part numbers listed under Parker Aerospace on a parts-broker site (unconfirmed) | primary delivery counts; arithmetic |
| `P3-fuelnozzle` | exact part | depots and MRO shops | end buyer (spares) | 3,100 | CFM-licensed LEAP shops (GE, Safran, Lufthansa Technik, MTU, AFI KLM E&M, StandardAero, Delta TechOps) and component-repair shops | estimate from GE's cumulative counts |
| `P3-fuelnozzle` | market family | AM service bureaus | maker for others (none for this part) | 0 | none for the LEAP tip (captive at GE Auburn); bureaus print development nozzles for other engine makers | GE releases |
| `P4-pylonbracket` | exact part | airframers | end buyer | 120 | Airbus (A350 pylons are built at Airbus Saint-Eloi, Toulouse) | deliveries primary; brackets per aircraft and prices estimates |
| `P4-pylonbracket` | market family | airframers | end buyer | 410 | Boeing 787 (Norsk Titanium parts, installed by Spirit AeroSystems); Airbus (other A350 printed Ti brackets and the cargo door surround) | trade press and estimates |
| `P4-pylonbracket` | market family | AM service bureaus | maker for others (subset; not added) | 480 | Howmet Aerospace (Austin, TX), Norsk Titanium, Sintavia, Carpenter Additive, Premium Aerotec / Airbus Aerostructures, Liebherr-Aerospace | estimate |
| `P5-kickbracket` | exact part | depots and MRO shops | end buyer | 24 | Ogden Air Logistics Complex, 574th Aircraft Maintenance Squadron (Hill AFB, Utah): F-22 depot maintenance | depot throughput and fleet primary; brackets per aircraft and prices estimates |
| `P5-kickbracket` | market family | depots and MRO shops | end buyer and maker | 3,976 | Ogden ALC (RAPID lab), Oklahoma City ALC (Tinker: TF33, B-52 and F-16 engine parts), Warner Robins ALC, Navy FRC East and others, Army depots | examples primary; volume estimate |
| `P5-kickbracket` | market family | defense primes | end buyer and maker (fleet support) | 1,000 | Lockheed Martin (F-22 and F-35 sustainment), Boeing (F-15, KC-46), GE Aerospace (F110 sump cover), Pratt & Whitney, Northrop Grumman | examples primary; volume estimate |
| `P5-kickbracket` | market family | AM service bureaus | maker for others (subset; not added) | 2,000 | bureaus winning DLA competitive buys (first award: 1,300 F-15 pylon bumpers, 2024); Navy submarine industrial base suppliers | trade press; estimate |
| `P6-horn` | exact part class | government and university test programs | end buyer | 5 | NIST and CU Boulder (PolarCube), NASA and university cubesat radiometer teams, ESA technology programs | the part's paper (no cost given); estimate |
| `P6-horn` | market family | satellite makers | end buyer | 1,500 | GEO and large-satellite primes: Airbus, Thales Alenia Space, Northrop Grumman, Maxar (now Lanteris), Lockheed Martin, Boeing, MDA; operators Viasat/Inmarsat, Intelsat, SES, Eutelsat | order counts primary; feeds per satellite from beam counts |
| `P6-horn` | market family | startups | end buyer | 935 | smallsat and SAR/EO startups and their RF suppliers (Fleet Space, Kepler, Capella-class SAR, Earth-observation constellations); Optisys and SWISSto12 sell to them | BryceTech counts; horns per satellite estimate |
| `P6-horn` | adjacent family | satellite makers | adjacent family (waveguides and filters; not added) | 9,000 | the same GEO and smallsat makers; printed by SWISSto12, Airbus with 3D Systems, Thales Alenia Space, Maxar | per-satellite counts from one release; estimate |
| `P6-horn` | market family | AM service bureaus | maker for others (subset; not added) | 480 | SWISSto12, Optisys (Salt Lake City, UT), 3D Systems, Sintavia and other aluminum LPBF bureaus | estimate |
<!-- segments:end -->

## Outside aerospace

These are the same customer types outside aerospace, for context. Most of these companies publish neither counts nor
prices, so the numbers here are rougher than the part rows. Estimates say so.

<!-- nonaero:start -->
| Sector | Who buys | Example buyers | Typical parts (alloys) | Volume | Price | Conventional route | Qualification | Sources |
|---|---|---|---|---|---|---|---|---|
| **Energy: industrial gas turbines** | turbine OEMs (in-house and through service agreements); utilities and IPPs via OEM service; independent MRO shops | Siemens Energy, GE Vernova, Mitsubishi Power, Ansaldo Energia, Baker Hughes (aeroderivatives); repair shops | burner tips and heads, swirlers and premixers, fuel nozzles, vanes, heat shields; AM repair of burner tips (Hastelloy X, IN625, IN718, IN939, Haynes 282, CM247) | GE Vernova Greenville: more than 25,000 AM gas-turbine parts shipped (cumulative to 2024); Siemens: more than 2,000 burners AM-repaired 2013-2020 (about 300/yr, est. = 2,000 / 7 yr); Siemens Energy printed parts above 1.7 million operating hours by 2025 | not published; est. $5K-$50K per burner-class part (same order as an LEAP-class fuel nozzle assembly, larger and fewer) | cast, machined and brazed assemblies; Siemens reports 90% shorter lead time for burner-tip repair, 40-85% for burners | OEM engineering approval plus field validation (fleet leaders past 30,000 h); no FAA, but long creep and oxidation testing | `gev_netl2024`, `lfw_gt`, `navrotsky2025` |
| **Oil and gas** | oilfield service companies; operators (spares on demand); pump and valve OEMs | Baker Hughes, SLB, Halliburton; Shell, Equinor, ExxonMobil, Petrobras | pump impellers, potheads, sand-control and debris barriers, downhole tool parts, burner nozzles, obsolete spares (316L, 17-4PH, 15-5PH, IN625, IN718, CoCr, Ti-6Al-4V, maraging steel) | Baker Hughes AMTC: over 1,500 approved parts and more than 150,000 components made (cumulative); one pothead part number alone: more than 650 delivered | not published; est. $500-$20K per part, set by the cost of downtime rather than the part | castings and machined parts; lead times 15-16+ weeks cut to 4-6 weeks (Baker Hughes cases) | API Standard 20S (AM metallic parts), DNV-ST-B203, operator approval; moderate to high (a 220 kg printed water bushing passed more than 150 tests in 2021) | `bh_amtc2025`, `bh_pothead`, `jin2025` |
| **Semiconductor equipment** | wafer-fab equipment OEMs and their contract manufacturers; fabs for spares | Applied Materials, Lam Research, ASML, Tokyo Electron, KLA, Nikon; contract makers such as Ichor and UCT | gas delivery manifolds and mixers, showerheads, cooling plates, wafer-handling end effectors, vacuum chamber parts (316L, AlSi10Mg and 6061-class aluminum, Ti-6Al-4V, Invar, copper) | no public counts; est. thousands of part numbers, tens of thousands of parts a year across the industry | not published; est. $1K-$20K per manifold-class part; printed aluminum costs 2-120 times conventional, depending on complexity (2024 review) | machined, welded and brazed multi-part manifolds (vendor: 20+ parts to 1); weeks instead of months | copy-exact customer qualification, cleanliness, outgassing and surface finish for gas systems (SEMI F19/F20 class); moderate to hard | `tamu_semi2024`, `3dsys_semi`, `wang2024_al` |
| **Medical implants** | orthopedic and spine OEMs (buy printers or contract makers); hospitals buy the implants | Stryker, Zimmer Biomet, J&J DePuy Synthes, Smith+Nephew, Lima/Enovis, Medacta, Globus Medical; contract makers such as Lincotek and Tecomet | porous acetabular cups, tibial baseplates, spinal interbody cages, patient-specific implants (Ti-6Al-4V ELI (ASTM F3001), CP titanium, CoCr) | the largest serial metal AM application by count; one LPBF machine can make up to about 43,000 cups a year (vendor); est. several hundred thousand implants a year worldwide | implant prices are paywalled (Orthopedic Network News); est. $1K-$5K per component to the hospital | forged or machined shells with sprayed or sintered porous coatings | FDA 510(k) (Stryker's printed Trident II Tritanium cup cleared Oct 2016), ISO 13485, ASTM F3001; hard but routine | `addup_cups`, `stryker_trident` |
| **Motorsport** | F1 teams and power-unit makers; hypercar and OEM performance divisions; service bureaus | F1 teams (Sauber, McLaren, Ferrari, Red Bull with Ford), Ferrari, Bugatti | hydraulic manifolds, brackets, uprights, exhaust and heat-exchanger parts, pistons, wind-tunnel parts (Ti-6Al-4V, AlSi10Mg, Scalmalloy, IN718 and IN625, CuCrZr) | Sauber: about 1,000 metal AM parts a month (700 AlSi10Mg, 300 Ti64) incl. wind-tunnel and third-party work; 304 printed parts on its 2021 car | not published; est. $200-$5K per part; F1 spending sits under a budget cap | 5-axis machined billet; printed parts in days rather than weeks | in-house testing, short lives; low to moderate | `sauber_am` |
| **Tooling (conformal-cooled inserts)** | injection molders and mold makers; die casters; automotive and medical packaging OEMs | mold makers and molders worldwide; die-casting suppliers to automotive OEMs | mold cores and inserts with conformal cooling, die-casting inserts (maraging steel 1.2709, H13, 420 stainless, CuCrZr) | no public counts; est. thousands of inserts a year | voestalpine case: whole-tool costs of about $28K-$146K depending on volume; printed inserts est. $5K-$30K each | machined inserts with drilled cooling; printed inserts cut cycle time 15-35% (25.6% in the voestalpine case; 25-35% in the literature) | mold trials and customer approval (PPAP in automotive); low to moderate (printed die-casting inserts have cracked after 4,000-8,000 shots) | `voestalpine_cc`, `ganesh2021`, `asnafi2021` |
| **Market size (all sectors)** | all |  |  | Wohlers 2026: $24.2B AM industry in 2025 (+10.9%), of which services $11.7B, printers $6.2B, materials about $4.9B. AMPOWER 2025: industrial AM EUR 10.72B in 2024, metal AM down 2.9% that year |  |  |  | `wohlers2026`, `ampower2025` |
<!-- nonaero:end -->

Two patterns carry over to the anchor parts. In energy, oil and gas, and medical, the largest users print in-house or
through a few contract makers (Siemens Energy, GE Vernova, Baker Hughes, Stryker), as engine OEMs do for P1 and P3.
They qualify one part number at a time under an industry standard (API 20S, ASTM F3001, FDA 510(k)). Tooling and
motorsport qualify lightly and buy on lead time, like the depots in P5.

## Swapping anchor parts

The task allowed a swap if the data argued for one. All six anchors stay:

- **P6, the feed horn, over the Trident II D5 connector backshell.** The backshell is aluminum, flew in March 2016
  and was made in half the usual time. But it is one part number with no public volume or price, so it would give a
  weaker row. The horn's family can be counted (satellites times feeds per satellite) and has list prices. The
  stronger aluminum market, waveguides and filters, is recorded as an adjacent row.
- **P3, the LEAP tip, over the GE90-94B T25 sensor housing.** The T25 housing was a one-time retrofit of more than 400
  engines, so its yearly volume today is near zero. GE makes about 42,000 LEAP tips a year (est.).
- **P2, the tank, over the Bradford Comet bracket.** The tank has published requirements, a published qualification
  campaign and a price estimate from its designer. The bracket is a small structural part with no public volume or
  price.
- **P5 stays as the example of its family.** The exact F-22 bracket sells only 10-60 a year, so the row counts
  printed military spares, and it says so in its label.

## How the columns are computed

**Units.** `unit_counted` defines what each row counts. Segment rows split the total by customer type. Rows with
`counts_in_total` = 1 sum to the total at each level (low, mid, high); rows with 0 are not added.

**Prices and lead times.** `price_am_usd_*` is the price of a printed part today, as the buyer pays it or, for a
captive part (P3, most of P1), as it costs the maker. `price_conv_usd_*` is the same part made the conventional way:
machined, forged, cast or brazed. Lead times are in weeks, from order (or start of build) to a finished part.

**Derived columns** are computed by `build_part_volumes.py`, never typed in:

- annual spend = units x printed price, at each level;
- savings from printing = units (mid) x (conventional price - printed price), at the mid estimates;
- value of one month sooner = yearly benefit / 12;
- value of a 40% faster qualification = 0.4 x qualification time x yearly benefit / 12 + 0.2 x qualification cost,
  where qualification time (months) and cost are the geometric means of thread 3's low and high values for the part
  (its final `summary.csv`, PR 590 at `0270678`).

**Yearly benefit** (`benefit_usd_per_yr_mid`) is what a qualified new alloy or process would be worth to the part's
buyers each year. It is a part-specific estimate, with its arithmetic in `benefit_method`:

- P1: longer injector life;
- P3: fewer nozzle replacements;
- P2 and P6: 10% of the family converted to printing each year, plus savings in mass (P2) or in finishing (P6);
- P4: fuel saved by converting more brackets, plus a cheaper print;
- P5: inventory that need not be held against long lead times.

**Why 40% and 20%.** These are the time and cost goals of ICME-based qualification in Peralta et al. 2016
(`peralta2016`). For scale, four other records:

- qualifying a new material the conventional way takes "millions of dollars and ... five to fifteen years"
  (Brice 2011, `brice2011`);
- QuesTek's computationally designed Ferrium M54 steel was "first commercialized in four years with formal
  qualification three years later" (NIST, `nist_m54`);
- NASA reports that printing rocket-engine parts cut lead times 2-10x and cost by more than half (Gradl 2026,
  `gradl2026_amrl`).
- a Defense Production Act Title III program spent $11.75M, half each from government and industry, to qualify
  three LPBF alloys for rocket-engine parts (O'Brien et al. 2019, `obrien2019`).

The 40% and 20% are a goal, not a result. In 2022 NIST wrote that AM had "not resulted in faster or cheaper
qualification of AM" (`benedict2022`). Read the faster-qualification column as the value of reaching that goal.

Thread 3 (DAL issue 572) supplies the qualification cost and time; this thread does not estimate them again. They
come from thread 3's final matrix (PR 590, commit `0270678`), which counts each part's own qualification program
and leaves the engine-level tests of the two engine parts (P1 and P3) to the engine program. On 2026-12-18 this
thread moved from PR 585's superseded draft to `a92010e`, and then to `0270678`, which dropped P3's engine tests;
[what moved](#what-the-synthesiss-consistency-check-changed) is listed below.

**Evidence.** The `evidence` column says which numbers come from a primary source (an OEM, an agency or a paper),
which are derived from primary numbers, and which are estimates. Estimates carry "est." and their arithmetic in
`method`. Edison answers are cited as `edison_*` sources. Where a row uses a figure from an Edison answer, it names the
paper Edison cited, and Edison figures that disagreed with primary sources were not used.

**For thread 5 (byu-vcl issue 579)**, use the total rows (`customer_type` = `all (total)`). Use the low and high
columns as the range for a sensitivity sweep. `faster_qual_value_usd_mid` and `value_per_month_earlier_usd_mid` are
the per-part values of a faster campaign.

**What the values leave out:**

- readiness (aircraft back in service sooner, P5);
- launch schedule (P1, P2);
- the license value of a material to captive makers (P1, P3);
- the eligible but unconverted parts beyond the documented ones (P4: hundreds of brackets per aircraft).

## Edison

Eight Edison literature queries (`LITERATURE_HIGH`, submitted 2026-12-17 21:40 UTC) covered each part's market and
three cross-cutting topics: aircraft sustainment, non-aerospace buyers, and the value of faster qualification. Two
Edison analysis tasks checked `part_volumes.csv`. The first checked the arithmetic and ran a sensitivity analysis. The
second re-checked the final version. The answers, task
ids, metadata and full trajectories are in [`edison/`](edison/), with e-mail addresses and phone numbers removed.
Edison figures were checked against primary sources before use, and some were wrong. For example, the P4 answer gave
A350 deliveries of 68 (2023) and 84 (2024), where Airbus reports 64 and 57.

**What the literature answers changed.** A second reader compared all eight answers with the CSV, line by line.
Where an answer gave a primary source that disagreed with a row, the row changed:

- **P2's tank count fell from 75-600 to 46-136.** The old count took 955 non-broadband smallsats of up to 1,200 kg
  and an unsourced chemical-propulsion share. The family is ESPA-class and smaller, which matches the anchor, so
  the row now uses Edison's spacecraft counts and shares for that class.
- **P4's fuel value fell from $13,200 to about $2,600 per kg saved, in 2025 dollars.**
  - The earlier figure came from an arXiv preprint. Its rate of $235 per kg per year implies about 7,400 flight hours
    a year, and its total does not follow from that rate.
  - The new figure is Laureijs et al. 2017 ($1,300-3,000 over 10 years for 1.66 kg), converted to 2025 dollars and
    carried to a 25-year life.
  - P4's yearly benefit fell from $3.1M to $0.83M.
- **P3's low price fell to $700.** Heppa (2018) measured GE's build at 7.0 machine-hours a tip, against the 12.8
  used before.
- **P1's high price rose to $200K.** An injector is often costed at 10-20% of an engine's price, which raises the
  injector prices for Raptor- and RL10-class engines.
- **P5's conventional lead time now runs to 121 weeks**, from the Navy's 8-28 months (Tepylo 2019).
- **Non-aerospace qualification ratings.** Oil and gas is now moderate to high, and motorsport and tooling are low
  to moderate.

**What a last independent review changed.** It found no arithmetic errors in the generated columns. It did find
inputs that disagreed with each other:

- **P3:** the benefit counted 5,000 replacement tips a year, but the row's own spares factor gives 3,100. The P3
  benefit fell from $8.3M to $5.1M a year. P3's conventional lead time also now starts at 52 weeks, matching its
  12-18 month source.
- **P5:** the stock that printing avoids is bought at the conventional price, not the printed one. The P5 benefit
  rose from $3.3M to $6.6M a year. With the P3 change, P5 now ranks first by the value of a faster qualification.
- **P4:** the 2017 figures are now in 2025 dollars. The conventional price had no stated basis, so it now has one:
  the geometric mean of a forged bracket (Laureijs) and a fitting machined from plate.
- **Wording:** P1's high price and the definitions of its units were made consistent.

Edison also got some figures wrong:

- LEAP deliveries for 2020, 2022, 2024 and 2025;
- A350 and 787 deliveries for 2023-2024;
- an RS-25 unit price;
- a satellite total that was really the sum of four constellations;
- a 21.9% yearly growth rate for the AM market, which conflicts with Wohlers' 10.9% for 2025 and AMPOWER's 13%.

None of these were used. The answers also hold numbers this table does not use. Qualification costs are a thread 3
matter, so they are listed under open questions.

<!-- edison:start -->
**What the analysis found, and what changed.** The analysis task is `ee8ec8eb`, run on 2026-12-17. The exact CSVs it
read are saved as `edison/analysis/files/input_*.csv`, and their sha256 matches its README.

- **Derived columns:** every one matched, to the dollar.
- **Segment sums:** four did not add up to their totals, P4 at low and high and P6 at low and mid. The totals now
  equal the sums, and `build_part_volumes.py` now refuses to write a CSV whose segments don't add up.
- **Arithmetic written in the `method` and `benefit_method` text:**
  - P1's weighted mean price was $52.5K, not the $50K typed. The mid is now $52.5K.
  - P2's text gave shares that didn't match its counts.
  - P2's and P4's benefits used rounded intermediate values. Both now use the exact arithmetic.
  - P5's low conventional price broke its own 2x rule. It is now $600.
  - A display bug printed $1,950 as "$1.9K". The fix is in `money()`.
- **Monte Carlo and sensitivity:** below. `sensitivity.py` reruns them on the corrected CSV.

**Ranges and sensitivity** ([`sensitivity.py`](sensitivity.py), run on the current CSV). Edison's first audit used the
same assumptions on an earlier version of the CSV, and its results matched this script's on that version. Units,
printed price and yearly benefit are drawn independently from triangular distributions, with benefit at 0.5x, 1x
and 2x its mid, over 10,000 draws:

<!-- sensitivity:start -->
| Part | Annual spend, P10 / P50 / P90 | Value of a 40% faster qualification, P10 / P50 / P90 | Ranks first by that value | Input that moves the value most |
|---|---|---|---|---|
| `P1-injector` LOX injector | $37M / $74M / $137M | $3.1M / $4.4M / $6.2M | 2.1% | yearly benefit |
| `P2-tank` Ti propellant tank | $3.3M / $4.9M / $6.9M | $578K / $797K / $1.1M | 0.0% | yearly benefit |
| `P3-fuelnozzle` LEAP fuel nozzle tip | $49M / $79M / $112M | $2.4M / $3.3M / $4.5M | 0.1% | yearly benefit |
| `P4-pylonbracket` A350 pylon bracket | $913K / $1.7M / $2.9M | $257K / $347K / $468K | 0.0% | yearly benefit |
| `P5-kickbracket` F-22 kick bracket | $6M / $16M / $38M | $6.5M / $9.6M / $14M | 97.8% | qualification time |
| `P6-horn` mm-wave feed horn (Al) | $6.4M / $13M / $23M | $130K / $183K / $251K | 0.0% | yearly benefit |

With every other input at its mid value, P5 ranks above P1, the runner-up, whenever P5's qualification time is above 18 months (thread 3's range for P5 is 17-88 months). In the draws, P1 ranks above P3 in 78% of them.
<!-- sensitivity:end -->

Two things follow for thread 5:

- **The medians sit above the mid estimates.** For five of the six parts the median spend is above units mid x
  price mid, because their ranges reach further above the mid than below it. A sweep should use the low and high columns, not
  only the mid.
- **P5's first place is firm, and the order of P1 and P3 is not.** P5's qualification time moves its value most.
  Thread 3 puts it at 17-88 months, and P5 ranks first above about 18 months. Only near the bottom of that range
  does it drop to second, behind P1. P5's value also rests on its benefit: conventional stock that printing on
  demand would no longer need, valued at the conventional price. For the other five parts the yearly benefit
  moves the value most. P1 and P3 are close ($3.9M and $3.0M), and any one of four inputs can swap them: either
  part's yearly benefit (P1's below 0.75x its mid, or P3's above 1.37x) or either part's qualification time (P1's
  below 11.9 months, or P3's above 20.7 months). Each threshold lies inside the range used here.
<!-- edison:end -->

**The re-audit of the final CSV** is task `5d726f5e`, on commit `85100d91`; see
[`edison/analysis_v2/`](edison/analysis_v2/). It found:

- no mismatch beyond rounding in any of the 36 derived values on the total rows;
- all 18 segment sums equal to their totals;
- all 133 source keys present in `sources.csv`.

It flagged only rounding in the prose: P3's conventional price is rounded to $100, P4's to $10, and some benefits are
written to two significant figures.

Both Edison audits ran before the changes below. Those changes are to inputs only, and the formulas they checked
are the same.

## What the synthesis's consistency check changed

The synthesis of DAL issue 568 ([PR 629](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/629),
`market/synthesis/CONSISTENCY.md`) found four things to fix in this thread, all fixed here on 2026-12-18. C1 and C4
came first (commit `1fa0c42`). C10 and a wording in C7 came after thread 3 dropped P3's engine tests.

**C1: qualification cost and time now come from thread 3's final matrix.** `THREAD3` in `build_part_volumes.py`
held a copy of `qualification/summary.csv` from PR 585 (`32523ee`), a draft that PR 590 superseded. C1 moved it to
the final file at `a92010e`; C10 (below) then moved it to `0270678`, which changes P3's row only. The value formula
is unchanged (geometric means of the low and high values), so the values below are the ones the check recomputed:

| Part | Qualification cost, low-high: draft → `a92010e` | Months, low-high: draft → `a92010e` | Value of a 40% faster qualification, mid |
|---|---|---|---|
| `P1-injector` | $761K-$4.21M → $354K-$1.85M | 7.5-21.1 → 9.6-26.6 | $3.33M → $3.94M (+18%) |
| `P2-tank` | $259K-$1.21M → $258K-$1.19M | 5.9-18.1 → 5.8-17.8 | $784K → $771K (-2%); $714K with C4 |
| `P3-fuelnozzle` | $2.72M-$24.2M → $2.87M-$24.3M | 12.0-34.8 → 13.0-37.5 | $5.12M → $5.45M (+6%); $2.98M with C10 |
| `P4-pylonbracket` | $131K-$845K → $120K-$843K | 5.2-15.8 (same) | $317K → $314K (-1%) |
| `P5-kickbracket` | $57.9K-$367K → $83.1K-$497K | 16.2-85.4 → 16.8-88.0 | $8.17M → $8.45M (+4%) |
| `P6-horn` | $47.9K-$228K → $51.4K-$188K | 2.5-9.6 (same) | $164K → $163K (-1%) |

P1 moved most: its cost range roughly halved, but its time grew, and time carries more weight in the value. At this
step the order by value did not change (P5, P3, P1, P2, P4, P6). In the Monte Carlo, P5 ranked first in 90.1% of
draws (was 92.0%), P3 in 8.7% and P1 in 1.2%, and P5 ranked above P3 when its qualification time was above about
25 months, up from 23. C10 changes P3's row and this order.

**C4: P2's printed price is now $60K at the mid estimate.** Thread 1 had $40K, from SDL's 2024 estimate; thread 3
cites SDL's 2025 presentation, "less than $60k in about 16 weeks" for the qualified tank. The check ruled for the 2025
figure, which is the later statement and the one for the qualified, heat-treated design. The $40K is kept, labeled
as SDL's 2024 estimate, at the low end of the range:

- total row: printed price $30K / **$40K** / $80K → $30K / **$60K** / $80K, and printed lead time 8-13 → 8-16 weeks
  (C7 of the check);
- exact-part row: $30K / **$40K** / $60K → $40K / **$60K** / $60K;
- annual spend, mid: $3.4M → $5.1M; savings from printing against conventional tanks: $13.6M → $11.9M a year;
- yearly benefit: $1.95M → $1.78M (the conversion part falls from 0.10 x 85 x ($200K - $40K) = $1.36M to
  0.10 x 85 x ($200K - $60K) = $1.19M; the mass part stays $0.59M);
- value of a month sooner: $163K → $148K; value of a 40% faster qualification: $771K → $714K.

Nothing else moved with C1 and C4: units, the other parts' prices, spend and benefits, and every segment sum stayed
as they were. Thread 5 (byu-vcl issue 579) reads each total row's units, printed price, annual spend, yearly benefit
and value of a month sooner, so its copy from `8d87766` is out of date for P2 (C11 of the check); it does not use the
qualification columns. The synthesis has since read this thread at `1fa0c42`.

**C10: P3's engine-level tests are left to the engine program.** Thread 3 dropped P3's engine row (P3-T09: the
150-hour endurance test, the initial maintenance inspection test and teardown, $2M-$20M and 120-365 days) in
`155a475` and `0270678`. It landed at about the same time as this thread's C1 commit, which read `a92010e` because
the request named it. Thread 3 now scopes P3 as it does P1: its matrix stops at the part's own tests, the two rigs
and the FAA's findings on them, and the engine-level campaign belongs to the engine program. `THREAD3` now holds the
file at `0270678`, where only P3's row differs from `a92010e`:

| | Thread 3 at `a92010e` | Thread 3 at `0270678` |
|---|---|---|
| P3's qualification cost, low-high | $2.87M-$24.3M | $870K-$4.29M |
| P3's qualification time, low-high | 395-1,140 days (13.0-37.5 months) | 275-775 days (9.0-25.5 months) |
| P3's value of a 40% faster qualification, mid | $5.45M | **$2.98M** (-45%) |
| Order by that value | P5, P3, P1, P2, P4, P6 | P5, **P1, P3**, P2, P4, P6 |
| Monte Carlo: share of draws ranked first, P5 / P3 / P1 | 90.1% / 8.7% / 1.2% | 97.8% / 0.1% / 2.1% |
| P5 ranks first when its qualification time is above | about 25 months (P3 second) | about 18 months (P1 second) |

- **P3's value.** 40% of 15.1 months (the geometric mean of 9.0 and 25.5) is 6.1 months sooner, at $428K a month,
  plus 20% of $1.93M (the geometric mean of the cost): $2.98M. P3's units, prices, spend, yearly benefit and value of
  a month sooner do not change, and neither does any other part's row.
- **P1 and P3 swap places.** P1 ranks above P3 in 78% of the Monte Carlo draws. `sensitivity.py` now finds P5's
  crossover against whichever part is second at the mid values, instead of against P3 by name.
- **Who reads these columns.** Thread 5's `sources_map.py` (byu-vcl at `394e5fa`) takes P3's units, price, spend,
  benefit and value of a month sooner, none of which moved; it stores the qualification months but uses them
  nowhere. The synthesis reads `part_volumes.csv`, so it sees C10 and C7 closed once it re-reads this thread.

**C7: Optisys's location.** This thread listed Optisys in West Jordan, UT, as a 2017 article does. Thread 4 lists it
in Salt Lake City, and so does Optisys's own contact page (read 2026-12-18). Both cities are in Salt Lake County.
The P6 rows now say Salt Lake City, UT, citing the contact page as a new source (`optisys_contact`). The 2017
article stays the source of the lead-time and part-count figures.

## Open questions

- **Prices without a public source.** No price is published for a production injector (P1), a LEAP nozzle tip (P3)
  or the A350 bracket (P4). All three are estimates built from engine mixes, cost models and an FAA directive's
  parts cost.
- **P2's price.** SDL's $60K (2025) is the price it offers for its qualified tank, and its earlier under-$40K (2024)
  was an estimate; neither is a recorded sale. No price for a conventional small tank is public beyond SDL's remark
  that one often costs more than $200K.
- **P4's volume.** How many printed parts each aircraft carries, and whether the 2017 Arconic bracket is still made,
  are not public.
- **P5's family volume** has no published total. Counts of printed part numbers from DLA and the services would pin
  it down.
- **What the values leave out.** Readiness and launch schedule are not priced, so the values for P1, P2 and P5
  are low bounds.
- **Second place: P1 or P3.** With P3's engine tests left to the engine program, the two engine parts are close
  ($3.9M and $3.0M), and either part's yearly benefit or qualification time can swap them. Both benefits are
  estimates (injector life on reusable engines; nozzle replacements avoided), and better ones would settle the
  order. P5 stays first as long as its approval takes more than about 18 months (thread 3: 17-88 months). Finding
  out how long the Air Force's engineering approval of a printed secondary bracket takes would confirm that.
- **Edison's literature puts qualification costs above thread 3's.**
  - P1: $1-5M, against thread 3's $0.35-1.85M.
  - P2: $0.5-2M, against $0.26-1.19M.
  - P3: Edison gives no figure for the nozzle tip. Its general budgeting range for qualifying a new alloy and
    process, from maturing the material to approving a flight part, is $5-15M over 3-10 years
    (`edison/qual_value.md`, section 1.4). Thread 3's $0.87-4.29M now stops at the part's own tests.
  - P6: EUR 0.5-2M for a full RF unit, against $51K-188K. Edison also gives more than $1M for the allowables of one
  material and process alone, which is more than thread 3's whole range for P4-P6. If Edison is right, every
  faster-qualification value here is low. That question is for thread 3 (DAL issue 572).
- **Thread 3's numbers are its final matrix** (PR 590, `0270678`). If thread 3 changes again, the value columns
  move with it: update `THREAD3` and `THREAD3_COMMIT` in `build_part_volumes.py` and rebuild. The builder checks the
  snapshot against thread 3's file whenever that commit is in the clone.
- **What the counts leave out.** Chinese engines and satellites are excluded from P1, P2 and P6, and so are
  Starlink-type broadband constellations.

## Sources

Every source cited in the CSVs or in this README, with what it was used for (also in [`sources.csv`](sources.csv)):

<details><summary>Source list</summary>

<!-- sources:start -->
- `3dsys_semi`: [Semiconductor gas conveyance and mixing (application page)](https://www.3dsystems.com/semiconductor/gas-conveyance-mixing). 3D Systems, 2024. *Used for:* vendor claim: printed manifolds replace 20+ part assemblies with one part, shorter lead time
- `addup_cups`: [Acetabular hip cup implant (application page)](https://addupsolutions.com/applications/acetabular-hip-cup-implant/). AddUp, 2025. *Used for:* vendor claim: up to 43,085 Ti-6Al-4V ELI cups a year per FormUp 350 (4 lasers, 60 um), about twice EBM
- `ads_3dsys_filter`: [Airbus Defence and Space teams with 3D Systems to deliver first flight-worthy metal printed RF filter](https://www.adsgroup.org.uk/knowledge/industry-member-news/ad-amp-s-teams-with-3d-systems-to-deliver-first-flight-worthy-metal-printed-rf-filter/). ADS Group (member news), 2018. *Used for:* a KA-SAT-class satellite 'carries nearly 500 RF filters and more than 600 waveguides'
- `aero_compendium2024`: [2024 Small Satellite Propulsion Technologies Compendium (OTR-2025-00517)](https://aerospace.org/sites/default/files/2025-03/20250211%20Small%20Satellite%20Propulsion%20Survey_DISTRO%20A.pdf). The Aerospace Corporation, 2025-02. *Used for:* 'cost data is very limited'; commercially available means deliverable 'within approx. 1 yr'; e.g. a 20 N thruster at $40K with 6 months lead (thruster only); SkySat-3 carries three propellant tanks with PMDs
- `af_f22_2019`: [First metallic 3D printed part installed on F-22](https://www.dvidshub.net/news/307335/first-metallic-3d-printed-part-installed-f-22). US Air Force (af.mil; DVIDS mirror), 2019-01-17. *Used for:* titanium bracket replacing an aluminum part that had to be replaced about 80% of the times an F-22 is maintained; delivered to the depot 'as quickly as three days'; at least five more parts planned; printed parts could cut depot flow time 60-70 days
- `af_f22_depot`: [Air Force to consolidate F-22 depot maintenance at Hill AFB](https://www.af.mil/News/Article-Display/Article/109120/air-force-to-consolidate-f-22-depot-maintenance-at-hill-afb/). US Air Force (af.mil), 2013. *Used for:* 'approximately 12 F-22s typically undergo depot maintenance at the Ogden ALC every year', expected to rise to about 24 (search summary)
- `aflcmc_rso`: [RSO, Propulsion partnership yields results](https://www.aflcmc.af.mil/News/Article-Display/Article/2841668/rso-propulsion-partnership-yields-results/). Air Force Life Cycle Management Center, 2021. *Used for:* 'many of our parts take 18 to 24 months to deliver' (search summary)
- `airbus2017_bracket`: [First titanium 3D printed part installed into serial production aircraft](https://airbus.com/en/newsroom/press-releases/2017-09-first-titanium-3d-printed-part-installed-into-serial-production). Airbus, 2017-09-13. *Used for:* the A350 XWB pylon bracket (Arconic, now Howmet) in serial production
- `airbus2026_ti`: [How Airbus is pioneering aircraft manufacturing with titanium 3D printing](https://www.airbus.com/en/newsroom/stories/2026-01-how-airbus-is-pioneering-aircraft-manufacturing-with-titanium-3d-printing). Airbus, 2026-01. *Used for:* 80-95% of titanium bought is machined away (buy-to-fly 5:1 to 20:1); die-forging tooling 'up to two years'; printing cuts lead time 'to just a few weeks'; printed A350 cargo-door-surround parts
- `aircraft_deliveries`: [Airbus A350 and Boeing 787 delivery tables (citing Airbus and Boeing order and delivery data)](https://en.wikipedia.org/wiki/Airbus_A350). Wikipedia, citing the manufacturers, 2026-11. *Used for:* A350 deliveries 78, 93, 112, 59, 55, 60, 64, 57, 57 (2017-2025), 50 in 2026 to November; rate 12 a month targeted for 2028; 787 deliveries 51 (2024), 88 (2025)
- `ampower2025`: [AMPOWER Report 2025 launched](https://3dprintingindustry.com/news/2025-ampower-report-launched-exclusive-insights-and-discount-code-237388/). AMPOWER; summarized by 3D Printing Industry, 2025. *Used for:* industrial AM market EUR 10.72B (2024), 13% CAGR to 2029; metal AM market fell 2.9% in 2024
- `arxiv_weight`: [Techno-economic analysis of light isotope-enriched elements for lightweighting applications (arXiv 2605.24474)](https://arxiv.org/pdf/2605.24474). arXiv preprint, 2026. *Used for:* checked and set aside: its rate of about $235 per kg per year implies about 7,400 flight hours a year at the FAA factor it quotes (0.0061 gal/h per lb at $2.35/gal = $0.0316/h per kg), and its $13,200 per kg over 30 years, discounted, does not follow from that rate; P4 uses Laureijs 2017 instead
- `asnafi2021`: [Application of laser-based powder bed fusion for direct metal tooling (Metals 11, 2021)](https://doi.org/10.3390/met11030458). N. Asnafi, 2021. *Used for:* two printed maraging-steel die-casting inserts failed after 4,000 and 8,000 shots (corrosion fatigue, stress-corrosion cracking) (via Edison nonaero)
- `bcg2024_forging`: [Fixing aerospace's supply chain for casting and forging](https://www.bcg.com/publications/2024/fixing-aerospaces-supply-chain-for-casting-and-forging). Boston Consulting Group, 2024. *Used for:* titanium lead times about nine months (search summary)
- `benedict2022`: [The strategy for American leadership in high-consequence additive manufacturing (NIST AMS 600-10)](https://doi.org/10.6028/NIST.AMS.600-10). NIST, 2022. *Used for:* cited in the README's method section: AM had 'not resulted in faster or cheaper qualification of AM' at that time (via Edison qual_value, pages 11-13)
- `bh_amtc2025`: [Advance Manufacturing Technology Center (flyer)](https://dam.bakerhughes.com/m/353bb48e1d7c7ab3/original/Advance-Manufacturing-Technology-Center-flyr.pdf). Baker Hughes, 2025. *Used for:* over 1,500 approved AM parts and more than 150,000 components made; API 20S certificates of compliance
- `bh_pothead`: [Baker Hughes additive manufacturing case studies (potheads; lower-completion debris barrier)](https://www.bakerhughes.com/additive-manufacturing/case-study/debris-barrier). Baker Hughes, 2023-2025. *Used for:* pothead lead time from 16+ weeks to under 6 weeks, more than 650 delivered; debris barrier 15+ weeks to 4 weeks
- `brice2011`: [Unintended consequences: how qualification constrains innovation (NTRS 20110013659)](https://ntrs.nasa.gov/citations/20110013659). NASA Langley Research Center, 2011. *Used for:* cited in the README's method section: A-basis tensile values need at least 897 tests; qualifying a new material can exceed millions of dollars and take 5 to 15 years
- `bryce_smallsats2026`: [Smallsats by the Numbers 2026](https://www.brycetech.com/reports/report-documents/smallsats-2026/BryceTech_Smallsats-by-the-Numbers-2026.pdf). BryceTech, 2026-07. *Used for:* 4,466 smallsats launched in 2025 (2,790 in 2024); broadband megaconstellations 79%; other smallsats 746 (2023), 729 (2024), 955 (2025), read from the stacked bars
- `c5_cover`: [Air Force no longer spending $10,000 on toilet seats, officials say](https://365.military.com/defensetech/2018/07/11/air-force-no-longer-spending-10000-toilet-seats-officials-say.html). Military.com, 2018-07-11. *Used for:* C-5 lavatory cover printed for about $300 against about $10,000 conventional (polymer; OEM out of production since 2001)
- `dla_bumpers2024`: [US Defense Logistics Agency awards first competitive contract for 3D printed parts](https://3dprint.com/314652/us-defense-logistics-agency-awards-first-competitive-contract-for-3d-printed-parts/). 3DPrint.com, 2024-11. *Used for:* DLA's first competitive AM buy: 1,300 printed F-15 pylon bumpers; a competitive source found in 6 months
- `easa_ad_2024_0175`: [EASA AD 2024-0175: LEAP-1A fuel nozzle coking](https://ad.easa.europa.eu/blob/EASA_AD_2024_0175.pdf/AD_2024-0175_1). EASA, 2024. *Used for:* coking of the pilot secondary orifice; nozzle replacement every 600 flight cycles on the affected population
- `edison_p1`: [Edison LITERATURE_HIGH answer: printed main injectors (market/edison/p1_injectors.md)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p1_injectors.md). Edison Scientific, run for this thread, 2026-12-17. *Used for:* literature cross-check of injector cost, lead time and engine counts
- `edison_p2`: [Edison LITERATURE_HIGH answer: small-satellite propellant tanks (market/edison/p2_tanks.md)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p2_tanks.md). Edison Scientific, run for this thread, 2026-12-17. *Used for:* literature cross-check of tank prices, lead times and spacecraft counts
- `edison_p3`: [Edison LITERATURE_HIGH answer: AM fuel nozzle tips (market/edison/p3_fuelnozzle.md)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p3_fuelnozzle.md). Edison Scientific, run for this thread, 2026-12-17. *Used for:* literature cross-check of nozzle volumes, prices and certification
- `edison_p4`: [Edison LITERATURE_HIGH answer: AM titanium brackets for commercial airframes (market/edison/p4_airframebracket.md)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p4_airframebracket.md). Edison Scientific, run for this thread, 2026-12-17. *Used for:* buy-to-fly ratios (8:1 average, 15-20:1 plate-machined brackets); part-machine qualification about $500K and 6+ months (Pal and Mehta 2026, journal not identified); Boeing's 4 Norsk parts per 787 and $2-3M claimed saving per aircraft
- `edison_p5`: [Edison LITERATURE_HIGH answer: AM spares for military aircraft sustainment (market/edison/p5_sustainment.md)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p5_sustainment.md). Edison Scientific, run for this thread, 2026-12-17. *Used for:* literature cross-check of DMSMS counts, lead times and qualification routes
- `edison_p6`: [Edison LITERATURE_HIGH answer: printed RF parts for satellites (market/edison/p6_rfhorns.md)](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p6_rfhorns.md). Edison Scientific, run for this thread, 2026-12-17. *Used for:* literature cross-check of satellite counts, feeds per satellite and printed RF prices
- `esa_waveguide`: [Metal 3D-printed waveguides proven for telecom satellites](https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Metal_3D-printed_waveguides_proven_for_telecom_satellites). ESA, 2019. *Used for:* Airbus printed waveguide filter with a 50% cut in mass, passed vibration, vacuum and temperature tests
- `ez_sb_19_01`: [EZ-SB-19-01: Durability and damage tolerance certification for additive manufacturing of aircraft structural metallic parts](https://daytonaero.com/_files/ugd/742fa6_f655412ea39b4ab89e7fa86686e6e8f6.pdf). AFLCMC/EZ, 2019-06-10. *Used for:* AM structural parts classed fracture critical, durability critical or normal control under MIL-STD-1530D and MIL-HDBK-516C; controls specific to each part or part class
- `f108_nsn`: [NSN 2915-01-236-8314 (CFM56-2 / F108 fuel nozzle) price record](https://www.highergov.com/nsn/2915012368314/). HigherGov (DLA data), 2026. *Used for:* DoD standard price $4,860.41 for an older CFM56-family fuel nozzle
- `faa_ac33_15_3`: [AC 33.15-3, Material qualification and equivalency for powder bed fusion parts in aircraft engines](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_33.15-3.pdf). FAA, 2023-06. *Used for:* the FAA route for qualifying a PBF material and process for engine parts
- `faa_ad_2024_19_07`: [Airworthiness Directive 2024-19-07 (CFM LEAP-1A fuel nozzles), Federal Register 2024-21408](https://www.govinfo.gov/content/pkg/FR-2024-09-20/html/2024-21408.htm). FAA, 2024-09-20. *Used for:* parts cost $126,000 and 40 work-hours to replace the full set of fuel nozzles on a LEAP-1A (= about $6,630 per nozzle assembly, est. /19)
- `frc_east`: [US Navy depot delivers first flight-certified metal 3D printed parts to fleet](https://www.voxelmatters.com/us-navy-depot-delivers-first-flight-certified-metal-3d-printed-parts-to-fleet/). VoxelMatters, 2024. *Used for:* FRC East qualified, built and certified three non-flight-critical metal parts in under 6 months
- `ganesh2021`: [Design, optimization and validation of conformal cooling technique for additively manufactured mold insert (J. Phys.: Conf. Ser. 2070, 2021)](https://doi.org/10.1088/1742-6596/2070/1/012225). Ganesh et al., 2021. *Used for:* literature values of 25-35% cycle-time reduction for conformal-cooled injection molds (via Edison nonaero)
- `gao_26_107890`: [GAO-26-107890 (aircraft depot maintenance timeliness)](https://files.gao.gov/reports/GAO-26-107890/index.html). US Government Accountability Office, 2026-05. *Used for:* aircraft leaving depot late rose from 31% (FY2019) to 73% (FY2024); causes include parts supportability
- `ge_30000`: [Manufacturing milestone: 30,000 additive fuel nozzles](https://www.geaerospace.com/news/articles/manufacturing/manufacturing-milestone-30000-additive-fuel-nozzles). GE Aviation (GE Aerospace), 2018-10. *Used for:* 30,000th tip in Oct 2018; Auburn printer count (more than 40)
- `ge_auburn2014`: [GE Aviation selects Auburn, AL for high-volume additive manufacturing](https://www.geaerospace.com/news/press-releases/other-news-information/ge-aviation-selects-auburn-al-high-volume-additive). GE Aviation (GE Aerospace), 2014. *Used for:* fuel nozzle production planned to rise from about 1,000 to more than 40,000 a year by 2020; Auburn investment
- `ge_casting`: [Game changer: four parts proving additive manufacturing can compete with casting on cost](https://www.geaerospace.com/news/articles/technology/game-changer-four-parts-proving-additive-manufacturing-can-compete-casting-cost). GE Aerospace, 2021. *Used for:* the casting route 'takes 12 to 18 months or more' for comparable engine parts
- `ge_morris2012`: [GE Aviation acquires Morris Technologies and Rapid Quality Manufacturing](https://www.geaerospace.com/news/press-releases/other-news-information/ge-aviation-acquires-morris-technologies-and-rapid-quality). GE Aviation, 2012-11. *Used for:* start of GE's in-house production route, about three years before the tip's 2015 certification
- `ge_playbook`: [GE Additive: Path to Production playbook](https://3dprint.com/wp-content/uploads/2022/03/GE-Additive_PathtoProduction_Playbook.pdf). GE Additive (now Colibrium Additive), 2021. *Used for:* 'more than 100,000 fuel tips', inventory for the part cut 95%, component cost cut 30%
- `ge_t25`: [The FAA cleared the first 3D printed part to fly in a commercial jet engine from GE](https://www.ge.com/news/reports/the-faa-cleared-the-first-3d-printed-part-to-fly-2). GE Reports, 2015. *Used for:* GE90-94B T25 sensor housing (the alternate for P3): retrofit of more than 400 engines
- `ge_walnut`: [Transformation in 3D: how a walnut-sized part changed the way GE Aviation builds jet engines](https://www.ge.com/news/reports/transformation-3d-walnut-sized-part-changed-way-ge-aviation-builds-jet-engines). GE Reports, 2018. *Used for:* 'delivered a total of 8,000 fuel nozzles in 2017'; tip '30 percent more cost-efficient'; 20 parts to 1; earlier casting attempts failed
- `gev_netl2024`: [GE Vernova, Advanced Manufacturing Works overview (NETL FECM 2024 meeting)](https://netl.doe.gov/sites/default/files/netl-file/24FECM_SC_Johnson.pdf). GE Vernova / NETL, 2024. *Used for:* Greenville additive: more than 25,000 gas-turbine parts shipped (cumulative)
- `ghadge2018`: [Impact of additive manufacturing on aircraft supply chain performance (Journal of Manufacturing Technology Management, 2018)](https://doi.org/10.1108/JMTM-07-2017-0143). A. Ghadge, G. Karantoni, A. Choudhury, A. Srinivasan, 2018-04. *Used for:* five-year simulation: conventional inventory holding cost above $4.5M against about $1M with AM (via Edison p5)
- `gradl2018`: [Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results (AIAA-2018-4625, NTRS 20180006344)](https://ntrs.nasa.gov/citations/20180006344). NASA Marshall Space Flight Center, 2018. *Used for:* Table 1: PC020B/C 1.2K injector, Inconel 625, 32 elements, 720 psia; 'over 7000 seconds' of hot fire; AM 'demonstrated a 50% cost savings and >50% schedule savings'; 112 starts and 6,117 s on AM chambers
- `gradl2026_amrl`: [Framework for additive manufacturing material readiness levels in aerospace applications (NTRS 20260003255)](https://ntrs.nasa.gov/citations/20260003255). NASA Marshall Space Flight Center and Glenn Research Center, 2026-04-13. *Used for:* cited in the README's method section: AM in rocket engines: lead times cut 2-10x, cost cut by more than 50%; GRCop-42 timeline from 1987 alloy to 2020s production use; 115 'shall' statements in NASA-STD-6030 and 31 in 6033
- `heppa2018`: [The impact of direct digital manufacturing on supply chain operations, cost and environmental performance in an aerospace application (thesis)](edison/p3_fuelnozzle.md). M. Heppa, 2018; read through Edison (no public link found), 2018. *Used for:* 19 tips per LEAP engine; Auburn sized for 35,000-40,000 tips a year; 84.5 h per 12-tip build on a 4-laser Concept Laser M3 (7.0 h a tip); two MRO respondents: $9,500-18,000 per spare fuel nozzle (2018 USD)
- `hrushko2026`: [Cradle-to-gate energy of laser powder bed fusion for aerospace titanium, aluminium and magnesium alloys: a review (JMMP 10:510)](https://doi.org/10.3390/jmmp10110510). MDPI Journal of Manufacturing and Materials Processing, 2026-11. *Used for:* buy-to-fly 8:1 aerospace average, 15-20:1 for plate-machined brackets, up to 40:1; LPBF 1.2-2:1
- `jin2025`: [Research and applications of additive manufacturing in oil and gas extraction and gathering engineering (Materials 18, 2025)](https://doi.org/10.3390/ma18143353). Jin et al., 2025. *Used for:* 2021 WAAM water bushing on the Elgin-Franklin field: 1.2 m, 220 kg, more than 150 qualification tests (via Edison nonaero)
- `launch_counts`: [Orbital launch counts: SpaceX and China power record-breaking year (AIAA, citing SpaceNews); BryceTech annual launch rates](https://aiaa.org/2026/01/05/spacex-and-china-power-record-breaking-year-for-orbital-launches/). AIAA / SpaceNews; BryceTech via Aviation Week, 2026. *Used for:* 324-325 orbital launches worldwide in 2025 (259 in 2024, 223 in 2023); 165 Falcon 9 launches in 2025
- `launcher_inhouse`: [AM gets Launcher engine parts space-ready](https://www.digitalengineering247.com/article/am-gets-launcher-engine-parts-space-ready/Additive-Manufacturing). Digital Engineering 24/7, 2022. *Used for:* a launch startup prints injectors and chambers in-house on a Velo3D Sapphire after 'two to three months' waits at an outside provider
- `launcher_tanks`: [3D print complex rocket components for low-cost small satellite delivery systems](https://www.engineering.com/3d-print-complex-rocket-components-for-low-cost-small-satellite-delivery-systems/). engineering.com, 2021. *Used for:* 'lead times of eight months to two years are typical for space-grade tanks, especially custom ones' (search summary, not re-read)
- `laureijs2017`: [Metal additive manufacturing: cost competitive beyond low volumes (J. Manuf. Sci. Eng. 139:081010)](https://doi.org/10.1115/1.4035420). Carnegie Mellon University, 2017. *Used for:* process-based cost model of a Ti-6Al-4V engine bracket: about $400 forged vs about $3,200 printed at 1,000 a year (via Edison p4 answer); Ti billet $50-70/kg, LPBF Ti powder $200-900/kg
- `leap_deliveries`: [Safran revenue up 15% in 2025 as LEAP deliveries surge 28% (with Safran and CFM annual delivery releases for 2016-2023)](https://flightplan.forecastinternational.com/2026/02/13/safran-revenue-up-15-in-2025-leap-deliveries-surge-28/). Forecast International; Safran; CFM International, 2026-02-13. *Used for:* LEAP deliveries 77 (2016), 459, 1,118, 1,736, 815, 845, 1,136, 1,570, 1,407 (2024) and 1,802 (2025); 2026 guidance of +15% to 'high teens'
- `leech2011`: [Multiple flare-angle horn feeds for sub-mm astronomy and cosmic microwave background experiments (A&A 532, A61)](https://doi.org/10.1051/0004-6361/201117124). University of Oxford et al., 2011. *Used for:* 'a typical corrugated horn for wavelengths of around 1 mm will cost between 1000 and 2000 US dollars'
- `lfw_gt`: [Status of additive manufacturing for gas turbine components](https://www.laserfocusworld.com/industrial-laser-solutions/article/14221303/status-of-additive-manufacturing-for-gas-turbine-components). Laser Focus World / Industrial Laser Solutions, 2020. *Used for:* Siemens: more than 2,000 burners repaired by AM since 2013; burner-tip repair lead time cut 90%
- `lm_d5_2016`: [Big time savings on small part: first 3-D printed component flies on U.S. Navy's Trident II D5 missile](https://news.lockheedmartin.com/2016-03-18-Big-Time-Savings-on-Small-Part-First-3-D-printed-Component-Flies-on-U-S-Navys-Trident-II-D5-Missile). Lockheed Martin, 2016-03-18. *Used for:* alternate for P6: aluminum-alloy connector backshell about an inch across, built 'in half the time'; no volumes or prices
- `lm_tank2018`: [Giant satellite fuel tank sets new record for 3-D printed space parts](https://news.lockheedmartin.com/2018-07-11-Giant-Satellite-Fuel-Tank-Sets-New-Record-for-3-D-Printed-Space-Parts). Lockheed Martin, 2018-07-11. *Used for:* 46 in printed titanium domes (electron-beam AM); 'reducing the total delivery timeline from two years to three months'; offered as a standard option on the LM 2100 bus
- `nasa2013_1p2k`: [Hot-fire tests show 3-D printed rocket parts rival traditionally manufactured parts](https://www.nasa.gov/technology/manufacturing-materials-3-d-printing/hot-fire-tests-show-3-d-printed-rocket-parts-rival-traditionally-manufactured-parts/). NASA Marshall Space Flight Center, 2013-07-24. *Used for:* the 1.2K subscale injector: conventional 'took six months to fabricate', 'four parts, five welds', 'cost more than $10,000 each'; printed in one piece, 'three weeks' to the test stand, 'cost less than $5,000'; printed by Directed Manufacturing (Austin, TX); 11 mainstage tests, 46 s
- `nasa2013_20k`: [NASA tests limits of 3-D printing with powerful rocket engine check](https://www.nasa.gov/news-release/nasa-tests-limits-of-3-d-printing-with-powerful-rocket-engine-check/). NASA, 2013-08-27. *Used for:* 20,000 lbf printed injector: two parts against 115 for a similar earlier injector; made by Directed Manufacturing
- `nasa_rampt`: [Rapid Analysis and Manufacturing Propulsion Technology (RAMPT) project page](https://www.nasa.gov/rapid-analysis-and-manufacturing-propulsion-technology). NASA, 2025-06-30. *Used for:* nearly 500 starts and more than 16,000 s of hot fire on printed injectors, nozzles and chambers; GRCop-42 L-PBF matured and flown on Relativity's Terran 1
- `nasa_std_6030`: [NASA-STD-6030, Additive manufacturing requirements for spaceflight systems](https://standards.nasa.gov/standard/nasa/nasa-std-6030). NASA, 2021-04-21. *Used for:* Class A parts (catastrophic hazard): per-machine qualified material process, NASA-approved part production plan, full-volume quantitative NDE, witness specimens every build
- `navair2018`: [US Navy will rely on 1,000 3D printed parts by end of 2018](https://3dprintingindustry.com/news/u-s-navy-will-rely-1000-3d-printed-parts-end-2018-131910/). 3D Printing Industry, 2018. *Used for:* NAVAIR had 135 approved AM parts and aimed for 1,000
- `navrotsky2025`: [Gas turbines performance improvement enabled by additive manufacturing (E3S Web of Conferences 663, 2025)](https://doi.org/10.1051/e3sconf/202566301011). V. Navrotsky (Siemens Energy), 2025. *Used for:* Siemens Energy AM component field experience above 1.7 million operating hours by 2025; SGT-700 printed IN939 vanes reached 30,000 h (via Edison nonaero)
- `nist_m54`: [Materials innovation case study: QuesTek's Ferrium M54 steel for hook shank application](https://www.nist.gov/document/materialsinnovationcasestudyquestek090616pdf). NIST (Materials Genome Initiative), 2016. *Used for:* cited in the README's method section: computationally designed alloy commercialized in 4 years, formally qualified (MMPDS A/B basis) 3 years later; Navy estimated $3M savings on T-45 hook shanks
- `nist_polarcube2017`: [PolarCube 118.75 GHz corrugated feed horn: printed horn performance (IEEE Antennas and Propagation Magazine 59(2):96-102)](https://doi.org/10.1109/MAP.2017.2655574). NIST and University of Colorado Boulder, 2017-04. *Used for:* AlSi10Mg printed horn: measured gain 20.32 dB against 22.18 dB simulated; roughness Ra 300 to 125 uin after bead blast; no cost or schedule given
- `norsk_fortune2017`: [Boeing's 787 Dreamliner gets 3D-printed titanium parts (Norsk Titanium)](https://fortune.com/2017/04/11/3d-printing-norsk-boeing-dreamliner/). Fortune, 2017-04-11. *Used for:* Norsk Titanium's wire-DED parts; claimed saving of $2-3M per 787 at full adoption; four parts planned first
- `obrien2019`: [Development and qualification of additively manufactured parts for space (Optical Engineering 58, 2019)](https://doi.org/10.1117/1.OE.58.1.010801). Aerojet Rocketdyne and co-authors, 2019. *Used for:* cited in the README's method section: Defense Production Act Title III program: $11.75M, shared equally by government and industry, to qualify IN718, AlSi10Mg and Cu-Cr LPBF for AR1, RS-25E and RL10C parts; RL10C gearbox housing production time cut 90% (via Edison qual_value)
- `oig_rs25`: [NASA's management of the Space Launch System booster and engine contracts (IG-23-015)](https://oig.nasa.gov/wp-content/uploads/2024/02/IG-23-015.pdf). NASA Office of Inspector General, 2023-05. *Used for:* RS-25 Restart and Production contract $3.6B for 24 engines; manufacturing cost per engine after Artemis VI $70.5M; AM named among the cost-saving measures
- `optisys_contact`: [Contact Optisys (company contact page)](https://www.optisys.com/contact). Optisys, 2026-12-18. *Used for:* Optisys's location (page read 2026-12-18): Salt Lake City, UT, as thread 4 lists it (DAL PR 626; DAL PR 629, C7). The 2017 article (optisys_lfw2017) gives West Jordan, also in Salt Lake County
- `optisys_lfw2017`: [3D metal AM allows 100-to-1 parts reduction for satellite maker Optisys](https://www.laserfocusworld.com/lasers-sources/article/16569481/3d-metal-am-allows-100-to-1-parts-reduction-for-satellite-maker-optisys). Laser Focus World, 2017. *Used for:* Optisys (in West Jordan, UT, in 2017; now Salt Lake City, see optisys_contact): lead time 'from 11 to 2 months', 95% lighter, 100 parts to 1, production cost down 20-25%, non-recurring cost down 75%
- `pasternack_wr8`: [WR-8 waveguide standard gain horn antenna, 25 dBi (PEWAN1024)](https://www.pasternack.com/wr-8-waveguide-gain-horn-antenna-25dbi-ug-387-mod-round-flange-pewan1024-p.aspx). Pasternack (catalog), 2026-12-17. *Used for:* commercial (not space-qualified) machined W-band horn: $2,310 each in 1-4, in stock
- `peralta2016`: [Towards rapid qualification of powder-bed laser additively manufactured parts (Integrating Materials and Manufacturing Innovation 5, 2016)](https://doi.org/10.1186/s40192-016-0052-5). Honeywell Aerospace et al., DARPA Open Manufacturing program, 2016. *Used for:* goal of 'reducing the overall qualification process time by 40 % and qualification process cost by 20 %' (abstract); used as the faster-qualification cuts
- `rocketlab2025`: [Rocket Lab successfully launches for iQPS, ends 2025 with 21 launches and 100% mission success](https://www.barchart.com/story/news/36733390/rocket-lab-successfully-launches-for-iqps-ends-2025-with-21-launches-and-100-mission-success). Rocket Lab (press release, syndicated), 2025-12. *Used for:* 21 Electron launches in 2025 (incl. 3 HASTE), 16 in 2024; each Electron flies 10 printed Rutherford engines (9 + 1)
- `satnews_geo2026`: [Commercial geostationary satellite orders rebound to 14 in 2026](https://satnews.com/2026/09/21/commercial-geostationary-satellite-orders-rebound-to-14-in-2026-driven-by-spectrum-transitions/). Satnews, 2026-09-21. *Used for:* commercial GEO orders 6-8 (2024), 10 (2025), 14 (2026 to date); historical norm 15-20 a year
- `sauber_am`: [Additive Industries and Sauber F1 Team extend technology partnership for metal 3D printing](https://3dprint.com/227804/additive-industries-and-sauber-f1-team-extend-technology-partnership-for-metal-3d-printing/). 3DPrint.com, 2021. *Used for:* 143 metal printed parts on the 2020 car, 304 on the 2021 car; about 1,000 metal AM parts a month (700 AlSi10Mg, 300 Ti64) incl. wind-tunnel and third-party work
- `sdl_2025`: [Qualification of Titanium 3D-Printed Volume-Optimized Propulsion Tanks for Small Satellites (SDL/25-3921, SDL presentation, Space Dynamics Laboratory Publications 386)](https://digitalcommons.usu.edu/sdl_pubs/386). Space Dynamics Laboratory (Utah State University), 2025. *Used for:* 'Qualified 3D printed tank, more delta-V, for less than $60k in about 16 weeks' (also 'for less than $60k and in less than 16 weeks'), for the heat-treated, qualified half-ESPA design; conventional SmallSat tanks 'Often >$200k' with lead times 'Often 18-24+ months'. P2's printed price mid ($60K) and the high end of its printed lead time (16 weeks), per the ruling in DAL PR 629 (C4). The PDF shows a bot check to the runner; its text was read in thread 3's Edison trajectory (qualification/edison/trajectory.json at a92010e: the $60k and 16-week lines in the pages 33-38 chunk, pqac-00000025; the $200k and 18-24+ month lines in the pages 1-7 chunk, pqac-00000016)
- `sdl_brochure`: [Small satellite propulsion tanks: volume-optimized metal AM solutions (SDL/24-3291)](https://www.sdl.usu.edu/downloads/brochures/small-satellite-propulsion-tanks.pdf). Space Dynamics Laboratory, 2024. *Used for:* half-ESPA tank 11 L, 400 psi MEOP, 'qualification tested and ready for AI&T'; full-ESPA 50 L; challenges named: 'cost, long lead times'; Velo3D machines and ATI part production
- `sdl_ssc24`: [Qualification of 3D-printed titanium volume-optimized propulsion tanks for small satellites (SmallSat 2024, SSC24-XI-06)](https://digitalcommons.usu.edu/smallsat/2024/all2024/128). Space Dynamics Laboratory, Velo3D, ATI Additive Manufacturing Products, 2024-08-07. *Used for:* qualification campaign (600 psi proof, 1,875 psi burst, 1,005 cycles, 14.1 Grms), 7.12 kg tank; SDL's 2024 estimate of half-ESPA tanks under $40K in 8-12 weeks, from the full paper (viewcontent.cgi?article=5934) as read by the reference-parts catalog through the lab network on 2026-12-13 (catalog P104, source S2); the PDF shows a bot check to the runner, so this thread re-read only the abstract ('significantly faster lead times, yielding a much lower cost'). Since DAL PR 629 (C4) the $40K and the 8-12 weeks are kept as an earlier estimate at the low end of P2's printed price and lead time; the mid comes from sdl_2025
- `spacex_rideshare`: [SpaceX rideshare pricing (rideshare page; 2026 pricing coverage)](https://newspaceeconomy.ca/2026/02/27/spacex-rideshare-pricing-as-of-february-2026-what-it-costs-whats-included-and-how-buyers-budget-a-mission/). SpaceX; New Space Economy, 2025-2026. *Used for:* SSO rideshare $6,000/kg (SpaceX page) to $7,000/kg (2026 missions); used as the value of a kilogram on orbit
- `stryker_trident`: [Stryker launches next generation Trident II acetabular system](https://stryker.com/us/en/about/news/2018/stryker-launches-next-generation-trident--ii-acetabular-system.html). Stryker, 2018. *Used for:* Tritanium (printed) cup: FDA clearance Oct 2016, limited release 2017, full launch 2018
- `swissto12_ng`: [SWISSto12 supplies radio frequency products for Northrop Grumman's GEOStar-3 commercial satellite program](https://satnews.com/2024/05/21/swissto12-supplies-radio-frequency-products-for-northrop-grummans-geostar-3-commercial-satellite-program/). Satnews, 2024-05-21. *Used for:* printed one-piece RF feed chains for a GEO prime, qualified Jan 2024
- `tamu_semi2024`: [Technology in 3D: how additive manufacturing benefits semiconductors](https://engineering.tamu.edu/news/2024/11/technology-in-3d-how-additive-manufacturing-benefits-semiconductors.html). Texas A&M Engineering, 2024-11. *Used for:* AM used in semiconductor equipment by ASML, Applied Materials, Lam Research and Nikon
- `tank_market_reports`: [Satellite propellant tanks market (Fortune Business Insights; MarketsandMarkets)](https://www.marketsandmarkets.com/Market-Reports/satellite-propellant-tanks-market-195002624.html). market research firms (summaries), 2025-2026. *Used for:* satellite propellant tank market about $0.46B (2025) to $0.73B (2026) a year; scope varies, low-quality source, used only as a cross-check
- `tepylo2019`: [Laser-based additive manufacturing technologies for aerospace applications (Advanced Engineering Materials, 2019)](https://doi.org/10.1002/adem.201900617). N. Tepylo, X. Huang, P. C. Patnaik (National Research Council Canada), 2019-09. *Used for:* Navy: conventional acquisition of AM-candidate parts 8-28 months, AM target 2-7 weeks (via Edison p5, pages 20-23)
- `thread3_qual`: [How each part gets qualified: tests, specimen counts, standards, cost and time (DAL issue 572, final PR 590), qualification/summary.csv](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/summary.csv). vertical-cloud-lab/digital-alloy-lab, thread 3 of issue 568, 2026-12-18. *Used for:* per-part conventional qualification cost (sum of test rows) and calendar time (critical path), low and high; snapshot of the final matrix at commit 0270678, where P3's engine-level tests are left to the engine program, as P1's are (replaces a92010e, DAL PR 629 C10, which had replaced PR 585's superseded draft at 32523ee8, C1)
- `tinker_tf33`: [Tinker AFB units produce first 3D printed engine component](https://www.af.mil/News/Article-Display/Article/2298254/tinker-afb-units-produce-first-3d-printed-engine-component/). US Air Force (af.mil), 2020. *Used for:* TF33 anti-ice gasket: administrative lead time 120-136 days conventional against 14-21 days printed (search summary)
- `velo3d_10k`: [Velo3D annual reports on Form 10-K, FY2021 and FY2023](https://www.sec.gov/Archives/edgar/data/1825079/000182507924000008/velo-20231231.htm). Velo3D (SEC filings), 2022-2024. *Used for:* SpaceX was 28.4% of Velo3D revenue in 2022 and 4.0% in 2023; SpaceX bought about 26 Sapphire systems in 2018-2021 (est., summed from the FY2021 filing)
- `voestalpine_cc`: [Case study: conformal cooling for a medical container mold](https://voestalpine.com/highperformancemetals/app/uploads/sites/63/2020/01/voestalpine_case-study-medical-container.pdf). voestalpine High Performance Metals, 2020. *Used for:* tool costs of about $28K to $146K per mold depending on volume; 25.6% shorter cycle with conformal cooling
- `wang2024_al`: [A review on traditional processes and laser powder bed fusion of aluminum alloy microstructures, mechanical properties, costs, and applications (Materials 17, 2024)](https://doi.org/10.3390/ma17112553). Wang et al., 2024. *Used for:* LPBF aluminum costs 2-120 times conventional manufacturing, depending on complexity (via Edison nonaero)
- `wohlers2026`: [Wohlers Report 2026 (press coverage: AM sector revenue reaches $24.2bn as growth shifts to services)](https://3dprintingindustry.com/news/am-sector-revenue-reaches-24-2bn-as-growth-shifts-from-machines-to-services-249373/). Wohlers Associates / ASTM International; summarized by 3D Printing Industry and TCT, 2026-02. *Used for:* 2025 AM industry revenue $24.2B (+10.9%), services $11.7B, printers $6.2B, materials about $4.9B
- `yusuf2019`: [Review: the impact of metal additive manufacturing on the aerospace industry (Metals 9:1286)](https://doi.org/10.3390/met9121286). University of Southampton, 2019. *Used for:* Airbus A350 Ti-6Al-4V bracket 30% lighter, waste cut from 95% to 5%
<!-- sources:end -->

</details>
