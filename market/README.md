# Who buys the six anchor parts, how many, and at what price

Thread 1 of 5 of [DAL issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568), from
[DAL issue 570](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/570). For six metal AM parts this
folder estimates who buys each one (by customer type), how many a year, the price today, the conventional route's
price and lead time, the incumbent supplier and process, how hard qualification is, and what a new alloy or a
faster qualification would be worth. A wider table puts the same customer types outside aerospace in context.

**Status: draft (2026-12-17).** Every number carries a source key and a method; estimates say "est." and show
their arithmetic. See [Open questions](#open-questions) for what is still weak.

Sibling threads: [#571](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/571) (renders and test
animations), [#572](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/572) (qualification; its
`qualification/summary.csv` sets the qualification cost and time used here),
[#573](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/573) (letters of intent) and
[byu-vcl#579](https://github.com/vertical-cloud-lab/byu-vcl/issues/579) (twin campaigns, which read
`part_volumes.csv` from this branch).

## Files

| File | What it holds |
|---|---|
| [`part_volumes.csv`](part_volumes.csv) | One row per part and customer type, plus one `all (total)` row per part. Units, prices, lead times, qualification, value columns, evidence, sources and method |
| [`nonaero_context.csv`](nonaero_context.csv) | The wider table: the same customer types outside aerospace |
| [`sources.csv`](sources.csv) | Every source key with its title, organization, date, link and what it was used for |
| [`build_part_volumes.py`](build_part_volumes.py) | Writes the three CSVs and the generated tables in this README; computes every derived column |
| [`market_data.py`](market_data.py), [`parts_data.py`](parts_data.py) | The typed-in numbers and their sources (edit here, not in the CSV) |
| [`plot_summary.py`](plot_summary.py) | The summary chart below |
| [`edison/`](edison/) | The eight Edison literature queries behind this thread: script, task ids, answers, metadata and full trajectories |

Rebuild with `python market/build_part_volumes.py && python market/plot_summary.py`.

## Summary

<!-- summary:start -->
| Part | Units/yr (low / **mid** / high) | Printed price per part | Conventional price | Lead time, printed vs conventional | Annual spend, mid | Qualification difficulty (1-5) | Yearly benefit of a qualified new alloy or process, mid | Value of a 40% faster qualification, mid |
|---|---|---|---|---|---|---|---|---|
| `P1-injector` LOX injector<br>*counts main injectors, any route* | 500 / **900** / 1,300 | $20.0K / **$50.0K** / $150.0K | $40.0K / **$100.0K** / $300.0K | 3-12 wk vs 26-78 wk | $45.00M | 4 | $6.75M/yr | $3.19M |
| `P2-tank` Ti propellant tank<br>*counts small spacecraft tanks, any route* | 75 / **225** / 600 | $30.0K / **$40.0K** / $80.0K | $100.0K / **$200.0K** / $500.0K | 8-13 wk vs 35-104 wk | $9.00M | 3 | $5.15M/yr | $1.89M |
| `P3-fuelnozzle` LEAP fuel nozzle tip<br>*counts the exact part* | 27,000 / **42,000** / 58,000 | $1.0K / **$2.0K** / $3.0K | $1.4K / **$2.9K** / $4.3K | 2-6 wk vs 26-78 wk | $84.00M | 5 | $8.29M/yr | $7.27M |
| `P4-pylonbracket` A350 pylon bracket<br>*counts printed Ti brackets on A350 and 787* | 290 / **530** / 1,400 | $800 / **$1.9K** / $3.2K | $400 / **$1.8K** / $3.0K | 2-8 wk vs 8-39 wk | $1.03M | 4 | $3.08M/yr | $996.2K |
| `P5-kickbracket` F-22 kick bracket<br>*counts printed military aircraft spares* | 1,300 / **5,000** / 20,000 | $300 / **$1.5K** / $5.0K | $500 / **$3.0K** / $10.0K | 0.4-3 wk vs 17-104 wk | $7.50M | 2 | $3.28M/yr | $4.10M |
| `P6-horn` mm-wave feed horn (Al)<br>*counts satellite feed horns, any route* | 1,200 / **2,400** / 4,900 | $1.0K / **$4.0K** / $10.0K | $1.5K / **$6.0K** / $20.0K | 2-9 wk vs 4-48 wk | $9.60M | 2 | $864.0K/yr | $162.0K |
<!-- summary:end -->

![Units, price and annual spend per anchor part](figures/part_market_summary.png)

## Who buys each part

<!-- segments:start -->
| Part | Customer type | Role | Units/yr (mid) | Example buyers | Evidence |
|---|---|---|---|---|---|
| `P1-injector` | government and university test programs | end buyer | 5 | NASA MSFC and Stennis test programs; university and startup test stands (subscale workhorse injectors) | primary for the exact part (NASA 2013); units are an estimate |
| `P1-injector` | launch and engine OEMs | end buyer (prints in-house) | 790 | SpaceX (Raptor, Merlin), Rocket Lab (Rutherford, Archimedes), Blue Origin (BE-4, BE-7, BE-3U), Relativity (Aeon R) | engine counts from launch counts; prices estimates |
| `P1-injector` | defense primes | end buyer and maker | 25 | L3Harris (Aerojet Rocketdyne: RL10 for ULA and NASA, RS-25 for NASA); Northrop Grumman (propulsion) | contract values (primary); injector share is an estimate |
| `P1-injector` | startups | end buyer | 80 | Ursa Major, Firefly, Stoke Space, Vaya Space, Vast (ex-Launcher), X-Bow (liquid programs), university spinouts | trade press; units and prices estimates |
| `P1-injector` | AM service bureaus | maker for others (subset; not added) | 110 | Directed Manufacturing (NASA's 2013 injectors), Velo3D Rapid Production Solutions (e.g. a $4M two-year deal with Vaya Space covering injectors), other LPBF bureaus | trade press; estimate |
| `P2-tank` | satellite makers | end buyer | 10 | ESPA-class buses: York Space, Apex, Terran Orbital (Lockheed Martin), Blue Canyon (RTX), Millennium (Boeing), SDL's own missions | SDL estimate (price); units estimate (no orders disclosed) |
| `P2-tank` | satellite makers | end buyer | 120 | commercial Earth-observation and science smallsat makers; NASA and university missions | estimate from BryceTech counts |
| `P2-tank` | defense primes | end buyer and maker | 55 | Lockheed Martin (printed Ti tank domes on LM 2100), Northrop Grumman, L3Harris (ARDE tanks), Boeing Millennium, RTX | estimate |
| `P2-tank` | startups | end buyer | 40 | orbital transfer and in-space mobility startups (Momentus flew a Velo3D-printed tank on Vigoride 7; Impulse Space; Starfish Space); propulsion startups (Benchmark, Dawn Aerospace offer printed Ti or Inconel tanks) | trade press; estimate |
| `P2-tank` | AM service bureaus | maker for others (subset; not added) | 25 | ATI Additive Manufacturing Products (SDL tanks), Velo3D Rapid Production Solutions, Sintavia and other LPBF titanium bureaus | estimate |
| `P3-fuelnozzle` | aircraft-engine OEMs and their suppliers | end buyer (makes in-house) | 37,000 | CFM International (GE Aerospace and Safran); nozzle-assembly part numbers listed under Parker Aerospace on a parts-broker site (unconfirmed) | primary delivery counts; arithmetic |
| `P3-fuelnozzle` | depots and MRO shops | end buyer (spares) | 5,000 | CFM-licensed LEAP shops (GE, Safran, Lufthansa Technik, MTU, AFI KLM E&M, StandardAero, Delta TechOps) and component-repair shops | estimate from GE's cumulative counts |
| `P3-fuelnozzle` | AM service bureaus | maker for others (none for this part) | 0 | none for the LEAP tip (captive at GE Auburn); bureaus print development nozzles for other engine makers | GE releases |
| `P4-pylonbracket` | airframers | end buyer | 120 | Airbus (A350 pylons are built at Airbus Saint-Eloi, Toulouse) | deliveries primary; brackets per aircraft and prices estimates |
| `P4-pylonbracket` | airframers | end buyer | 410 | Boeing 787 (Norsk Titanium parts, installed by Spirit AeroSystems); Airbus (other A350 printed Ti brackets and the cargo door surround) | trade press and estimates |
| `P4-pylonbracket` | AM service bureaus | maker for others (subset; not added) | 480 | Howmet Aerospace (Austin, TX), Norsk Titanium, Sintavia, Carpenter Additive, Premium Aerotec / Airbus Aerostructures, Liebherr-Aerospace | estimate |
| `P5-kickbracket` | depots and MRO shops | end buyer | 24 | Ogden Air Logistics Complex, 574th Aircraft Maintenance Squadron (Hill AFB, Utah): F-22 depot maintenance | depot throughput and fleet primary; brackets per aircraft and prices estimates |
| `P5-kickbracket` | depots and MRO shops | end buyer and maker | 3,976 | Ogden ALC (RAPID lab), Oklahoma City ALC (Tinker: TF33, B-52 and F-16 engine parts), Warner Robins ALC, Navy FRC East and others, Army depots | examples primary; volume estimate |
| `P5-kickbracket` | defense primes | end buyer and maker (fleet support) | 1,000 | Lockheed Martin (F-22 and F-35 sustainment), Boeing (F-15, KC-46), GE Aerospace (F110 sump cover), Pratt & Whitney, Northrop Grumman | examples primary; volume estimate |
| `P5-kickbracket` | AM service bureaus | maker for others (subset; not added) | 2,000 | bureaus winning DLA competitive buys (first award: 1,300 F-15 pylon bumpers, 2024); Navy submarine industrial base suppliers | trade press; estimate |
| `P6-horn` | government and university test programs | end buyer | 5 | NIST and CU Boulder (PolarCube), NASA and university cubesat radiometer teams, ESA technology programs | the part's paper (no cost given); estimate |
| `P6-horn` | satellite makers | end buyer | 1,500 | GEO and large-satellite primes: Airbus, Thales Alenia Space, Northrop Grumman, Maxar (now Lanteris), Lockheed Martin, Boeing, MDA; operators Viasat/Inmarsat, Intelsat, SES, Eutelsat | order counts primary; feeds per satellite from beam counts |
| `P6-horn` | startups | end buyer | 935 | smallsat and SAR/EO startups and their RF suppliers (Fleet Space, Kepler, Capella-class SAR, Earth-observation constellations); Optisys and SWISSto12 sell to them | BryceTech counts; horns per satellite estimate |
| `P6-horn` | satellite makers | adjacent family (waveguides and filters; not added) | 9,000 | the same GEO and smallsat makers; printed by SWISSto12, Airbus with 3D Systems, Thales Alenia Space, Maxar | per-satellite counts from one release; estimate |
| `P6-horn` | AM service bureaus | maker for others (subset; not added) | 480 | SWISSto12, Optisys (West Jordan, UT), 3D Systems, Sintavia and other aluminum LPBF bureaus | estimate |
<!-- segments:end -->

## How the value columns are computed

<!-- method:start -->
<!-- method:end -->

## Open questions

<!-- open:start -->
<!-- open:end -->
