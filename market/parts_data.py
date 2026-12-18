"""Per-part rows for market/part_volumes.csv (issue 570). Sources are keyed into PART_SOURCES.

Conventions:
- One "all (total)" row per part carries the totals and the value columns; segment rows split the
  units by customer type. A segment with counts_in_total = 0 makes parts for others (a subset of
  the end-buyer rows), so its units must not be added to the total.
- Prices are US dollars per part. "est." in a method marks an estimate; the arithmetic is written out.
- 2013 dollars are converted at CPI-U x1.38 to 2025 dollars (est.: CPI-U 2013 average 233.0, 2025
  average about 322), and 2017 dollars at x1.31 (CPI-U 2017 average 245.1).
"""

CPI_2013_TO_2025 = 1.38
CPI_2017_TO_2025 = 1.31

PART_SOURCES = {
    "heppa2018": dict(
        title="The impact of direct digital manufacturing on supply chain operations, cost and environmental performance in an aerospace application (thesis)",
        org="M. Heppa, 2018; read through Edison (no public link found)", date="2018",
        url="edison/p3_fuelnozzle.md",
        used_for="19 tips per LEAP engine; Auburn sized for 35,000-40,000 tips a year; 84.5 h per 12-tip build on a 4-laser Concept Laser M3 (7.0 h a tip); two MRO respondents: $9,500-18,000 per spare fuel nozzle (2018 USD)"),
    "tepylo2019": dict(
        title="Laser-based additive manufacturing technologies for aerospace applications (Advanced Engineering Materials, 2019)",
        org="N. Tepylo, X. Huang, P. C. Patnaik (National Research Council Canada)", date="2019-09",
        url="https://doi.org/10.1002/adem.201900617",
        used_for="Navy: conventional acquisition of AM-candidate parts 8-28 months, AM target 2-7 weeks (via Edison p5, pages 20-23)"),
    "ghadge2018": dict(
        title="Impact of additive manufacturing on aircraft supply chain performance (Journal of Manufacturing Technology Management, 2018)",
        org="A. Ghadge, G. Karantoni, A. Choudhury, A. Srinivasan", date="2018-04",
        url="https://doi.org/10.1108/JMTM-07-2017-0143",
        used_for="five-year simulation: conventional inventory holding cost above $4.5M against about $1M with AM (via Edison p5)"),
    # ---- P1 injector ----
    "nasa2013_1p2k": dict(
        title="Hot-fire tests show 3-D printed rocket parts rival traditionally manufactured parts",
        org="NASA Marshall Space Flight Center", date="2013-07-24",
        url="https://www.nasa.gov/technology/manufacturing-materials-3-d-printing/hot-fire-tests-show-3-d-printed-rocket-parts-rival-traditionally-manufactured-parts/",
        used_for="the 1.2K subscale injector: conventional 'took six months to fabricate', 'four parts, five welds', 'cost more than $10,000 each'; printed in one piece, 'three weeks' to the test stand, 'cost less than $5,000'; printed by Directed Manufacturing (Austin, TX); 11 mainstage tests, 46 s"),
    "nasa2013_20k": dict(
        title="NASA tests limits of 3-D printing with powerful rocket engine check",
        org="NASA", date="2013-08-27",
        url="https://www.nasa.gov/news-release/nasa-tests-limits-of-3-d-printing-with-powerful-rocket-engine-check/",
        used_for="20,000 lbf printed injector: two parts against 115 for a similar earlier injector; made by Directed Manufacturing"),
    "gradl2018": dict(
        title="Additive manufacturing of liquid rocket engine combustion devices: a summary of process developments and hot-fire testing results (AIAA-2018-4625, NTRS 20180006344)",
        org="NASA Marshall Space Flight Center", date="2018",
        url="https://ntrs.nasa.gov/citations/20180006344",
        used_for="Table 1: PC020B/C 1.2K injector, Inconel 625, 32 elements, 720 psia; 'over 7000 seconds' of hot fire; AM 'demonstrated a 50% cost savings and >50% schedule savings'; 112 starts and 6,117 s on AM chambers"),
    "nasa_rampt": dict(
        title="Rapid Analysis and Manufacturing Propulsion Technology (RAMPT) project page",
        org="NASA", date="2025-06-30",
        url="https://www.nasa.gov/rapid-analysis-and-manufacturing-propulsion-technology",
        used_for="nearly 500 starts and more than 16,000 s of hot fire on printed injectors, nozzles and chambers; GRCop-42 L-PBF matured and flown on Relativity's Terran 1"),
    "oig_rs25": dict(
        title="NASA's management of the Space Launch System booster and engine contracts (IG-23-015)",
        org="NASA Office of Inspector General", date="2023-05",
        url="https://oig.nasa.gov/wp-content/uploads/2024/02/IG-23-015.pdf",
        used_for="RS-25 Restart and Production contract $3.6B for 24 engines; manufacturing cost per engine after Artemis VI $70.5M; AM named among the cost-saving measures"),
    "rocketlab2025": dict(
        title="Rocket Lab successfully launches for iQPS, ends 2025 with 21 launches and 100% mission success",
        org="Rocket Lab (press release, syndicated)", date="2025-12",
        url="https://www.barchart.com/story/news/36733390/rocket-lab-successfully-launches-for-iqps-ends-2025-with-21-launches-and-100-mission-success",
        used_for="21 Electron launches in 2025 (incl. 3 HASTE), 16 in 2024; each Electron flies 10 printed Rutherford engines (9 + 1)"),
    "launch_counts": dict(
        title="Orbital launch counts: SpaceX and China power record-breaking year (AIAA, citing SpaceNews); BryceTech annual launch rates",
        org="AIAA / SpaceNews; BryceTech via Aviation Week", date="2026",
        url="https://aiaa.org/2026/01/05/spacex-and-china-power-record-breaking-year-for-orbital-launches/",
        used_for="324-325 orbital launches worldwide in 2025 (259 in 2024, 223 in 2023); 165 Falcon 9 launches in 2025"),
    "velo3d_10k": dict(
        title="Velo3D annual reports on Form 10-K, FY2021 and FY2023",
        org="Velo3D (SEC filings)", date="2022-2024",
        url="https://www.sec.gov/Archives/edgar/data/1825079/000182507924000008/velo-20231231.htm",
        used_for="SpaceX was 28.4% of Velo3D revenue in 2022 and 4.0% in 2023; SpaceX bought about 26 Sapphire systems in 2018-2021 (est., summed from the FY2021 filing)"),
    "launcher_inhouse": dict(
        title="AM gets Launcher engine parts space-ready",
        org="Digital Engineering 24/7", date="2022",
        url="https://www.digitalengineering247.com/article/am-gets-launcher-engine-parts-space-ready/Additive-Manufacturing",
        used_for="a launch startup prints injectors and chambers in-house on a Velo3D Sapphire after 'two to three months' waits at an outside provider"),
    "nasa_std_6030": dict(
        title="NASA-STD-6030, Additive manufacturing requirements for spaceflight systems",
        org="NASA", date="2021-04-21",
        url="https://standards.nasa.gov/standard/nasa/nasa-std-6030",
        used_for="Class A parts (catastrophic hazard): per-machine qualified material process, NASA-approved part production plan, full-volume quantitative NDE, witness specimens every build"),
    "edison_p1": dict(
        title="Edison LITERATURE_HIGH answer: printed main injectors (market/edison/p1_injectors.md)",
        org="Edison Scientific, run for this thread", date="2026-12-17",
        url="https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p1_injectors.md",
        used_for="literature cross-check of injector cost, lead time and engine counts"),
    # ---- P2 tank ----
    "sdl_ssc24": dict(
        title="Qualification of 3D-printed titanium volume-optimized propulsion tanks for small satellites (SmallSat 2024, SSC24-XI-06)",
        org="Space Dynamics Laboratory, Velo3D, ATI Additive Manufacturing Products", date="2024-08-07",
        url="https://digitalcommons.usu.edu/smallsat/2024/all2024/128",
        used_for="qualification campaign (600 psi proof, 1,875 psi burst, 1,005 cycles, 14.1 Grms), 7.12 kg tank; SDL's 2024 estimate of half-ESPA tanks under $40K in 8-12 weeks, from the full paper (viewcontent.cgi?article=5934) as read by the reference-parts catalog through the lab network on 2026-12-13 (catalog P104, source S2); the PDF shows a bot check to the runner, so this thread re-read only the abstract ('significantly faster lead times, yielding a much lower cost'). Since DAL PR 629 (C4) the $40K and the 8-12 weeks are kept as an earlier estimate at the low end of P2's printed price and lead time; the mid comes from sdl_2025"),
    "sdl_2025": dict(
        title="Qualification of Titanium 3D-Printed Volume-Optimized Propulsion Tanks for Small Satellites (SDL/25-3921, SDL presentation, Space Dynamics Laboratory Publications 386)",
        org="Space Dynamics Laboratory (Utah State University)", date="2025",
        url="https://digitalcommons.usu.edu/sdl_pubs/386",
        used_for="'Qualified 3D printed tank, more delta-V, for less than $60k in about 16 weeks' (also 'for less than $60k and in less than 16 weeks'), for the heat-treated, qualified half-ESPA design; conventional SmallSat tanks 'Often >$200k' with lead times 'Often 18-24+ months'. P2's printed price mid ($60K) and the high end of its printed lead time (16 weeks), per the ruling in DAL PR 629 (C4). The PDF shows a bot check to the runner; its text was read in thread 3's Edison trajectory (qualification/edison/trajectory.json at a92010e: the $60k and 16-week lines in the pages 33-38 chunk, pqac-00000025; the $200k and 18-24+ month lines in the pages 1-7 chunk, pqac-00000016)"),
    "sdl_brochure": dict(
        title="Small satellite propulsion tanks: volume-optimized metal AM solutions (SDL/24-3291)",
        org="Space Dynamics Laboratory", date="2024",
        url="https://www.sdl.usu.edu/downloads/brochures/small-satellite-propulsion-tanks.pdf",
        used_for="half-ESPA tank 11 L, 400 psi MEOP, 'qualification tested and ready for AI&T'; full-ESPA 50 L; challenges named: 'cost, long lead times'; Velo3D machines and ATI part production"),
    "lm_tank2018": dict(
        title="Giant satellite fuel tank sets new record for 3-D printed space parts",
        org="Lockheed Martin", date="2018-07-11",
        url="https://news.lockheedmartin.com/2018-07-11-Giant-Satellite-Fuel-Tank-Sets-New-Record-for-3-D-Printed-Space-Parts",
        used_for="46 in printed titanium domes (electron-beam AM); 'reducing the total delivery timeline from two years to three months'; offered as a standard option on the LM 2100 bus"),
    "launcher_tanks": dict(
        title="3D print complex rocket components for low-cost small satellite delivery systems",
        org="engineering.com", date="2021",
        url="https://www.engineering.com/3d-print-complex-rocket-components-for-low-cost-small-satellite-delivery-systems/",
        used_for="'lead times of eight months to two years are typical for space-grade tanks, especially custom ones' (search summary, not re-read)"),
    "bryce_smallsats2026": dict(
        title="Smallsats by the Numbers 2026",
        org="BryceTech", date="2026-07",
        url="https://www.brycetech.com/reports/report-documents/smallsats-2026/BryceTech_Smallsats-by-the-Numbers-2026.pdf",
        used_for="4,466 smallsats launched in 2025 (2,790 in 2024); broadband megaconstellations 79%; other smallsats 746 (2023), 729 (2024), 955 (2025), read from the stacked bars"),
    "aero_compendium2024": dict(
        title="2024 Small Satellite Propulsion Technologies Compendium (OTR-2025-00517)",
        org="The Aerospace Corporation", date="2025-02",
        url="https://aerospace.org/sites/default/files/2025-03/20250211%20Small%20Satellite%20Propulsion%20Survey_DISTRO%20A.pdf",
        used_for="'cost data is very limited'; commercially available means deliverable 'within approx. 1 yr'; e.g. a 20 N thruster at $40K with 6 months lead (thruster only); SkySat-3 carries three propellant tanks with PMDs"),
    "tank_market_reports": dict(
        title="Satellite propellant tanks market (Fortune Business Insights; MarketsandMarkets)",
        org="market research firms (summaries)", date="2025-2026",
        url="https://www.marketsandmarkets.com/Market-Reports/satellite-propellant-tanks-market-195002624.html",
        used_for="satellite propellant tank market about $0.46B (2025) to $0.73B (2026) a year; scope varies, low-quality source, used only as a cross-check"),
    "edison_p2": dict(
        title="Edison LITERATURE_HIGH answer: small-satellite propellant tanks (market/edison/p2_tanks.md)",
        org="Edison Scientific, run for this thread", date="2026-12-17",
        url="https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p2_tanks.md",
        used_for="literature cross-check of tank prices, lead times and spacecraft counts"),
}

P1_COMMON = dict(
    part_id="P1-injector", part_short="LOX injector",
    part="NASA MSFC 1.2K lbf LOX/GH2 shear-coax injector PC020B/C (32 elements, one piece)",
    market_family="main injectors for liquid rocket engines, any route, most new designs printed (RL10, RS-25, BE-4/BE-7, Rutherford, Raptor class)",
    material="Inconel 625 (family also IN718, GRCop-42, Monel K-500)",
    incumbent_supplier_process="Powder-bed fusion, mostly laser (LPBF; Edison's sources describe Rocket Lab's Rutherford parts as electron-beam melted). The exact part: printed for MSFC by Directed Manufacturing (Austin, TX), a service bureau. The family: printed in-house by the engine OEMs (SpaceX on about 26 Velo3D machines, Rocket Lab, Blue Origin, Relativity, L3Harris Aerojet); service bureaus for startups",
    qual_difficulty_1to5=4,
    qual_route="NASA-STD-6030 Class A (per-machine QMP, approved part production plan, full-volume CT, witness coupons every build) and NASA-STD-6033, then hot-fire campaigns; launch customers follow their own versions",
)

P2_COMMON = dict(
    part_id="P2-tank", part_short="Ti propellant tank",
    part="SDL / Velo3D / ATI half-ESPA Ti-6Al-4V propellant tank with integral printed vane PMD (11 L, 400 psi MEOP)",
    market_family="propellant tanks for ESPA-class and smaller spacecraft (titanium, liquid mono- or bipropellant)",
    material="Ti-6Al-4V",
    incumbent_supplier_process="Exact part: LPBF on Velo3D Sapphire, parts from ATI, design and qualification by SDL (Logan, UT). Family incumbents: forged, machined and welded titanium tanks with welded-in PMDs from Northrop Grumman (ex-PSI), L3Harris (ARDE), MT Aerospace, ArianeGroup, Rafael, Nammo, IHI, Moog",
    qual_difficulty_1to5=3,
    qual_route="NASA-STD-6030 Class A where NASA rules apply, AIAA S-080/S-081 and MIL-STD-1522A pressure-vessel rules, range safety (AFSPCMAN 91-710 successor); proof, burst, cycle, random vibration and CT on qualification units",
)

PART_ROWS = [
    # ------------------------------------------------------------------ P1
    dict(P1_COMMON, counted_short="main injectors, any route", scope="market family", customer_type="all (total)", role="total", counts_in_total="",
         example_buyers="SpaceX, Rocket Lab, Blue Origin, L3Harris Aerojet Rocketdyne (for NASA and ULA), Relativity, Firefly, Ursa Major, NASA test programs",
         unit_counted="main injectors built a year (one per engine), Western launch industry, any route; 40-70% printed today (est.)",
         units_low=500, units_mid=900, units_high=1300,
         price_am_usd_low=20000, price_am_usd_mid=52500, price_am_usd_high=200000,
         price_conv_usd_low=40000, price_conv_usd_mid=105000, price_conv_usd_high=400000,
         lead_am_weeks_low=3, lead_am_weeks_high=12, lead_conv_weeks_low=26, lead_conv_weeks_high=78,
         benefit_usd_per_yr_mid=7087500,
         benefit_method="est.: a higher-temperature or longer-life injector alloy (GRX-810 or GRCop-42 class) worth 15% of the annual spend through longer life on reusable engines and fewer scrapped builds: 0.15 x $47.25M = $7.09M/yr",
         evidence="engine counts from launch counts (primary); injector prices are estimates (no public injector price)",
         status="estimate",
         sources="launch_counts;rocketlab2025;velo3d_10k;oig_rs25;gradl2018;nasa2013_1p2k;nasa2013_20k;launcher_inhouse;nasa_std_6030;edison_p1",
         method=("units est.: Western liquid engines built a year, about 500 (2023), 900 (2025) and 1,300 (2026), one main injector each; 40-70% of them printed today. "
                 "Engine anchors: Electron 21 launches x 10 Rutherfords = 210 (2025); Raptor about 1 a day at peak (NASA official, 2022) -> 250-400 a year; RS-25 24 engines over 2015-2029 -> 2-4 a year; RL10 10-25; BE-4 10-40. "
                 "Falcon 9: 165 launches in 2025 = 165 vacuum Merlins plus 90-180 booster engines. Price mid est. = weighted mean over the 2025 mix: 210 Rutherford-class x $10K + 260 Merlin-class x $30K + 300 Raptor-class x $30K + 25 BE-4-class x $300K + 15 RL10-class x $500K + 3 RS-25-class x $3M + 85 others x $50K = $47.15M over 898 units = $52.5K each. High est. $200K: Edison's rule of thumb (an injector is 10-20% of engine cost) with trade-press engine prices gives $0.1-0.5M for a Raptor-class and $2-8M for an RL10-class injector; put into the same mix, that lifts the weighted mean to $101K (low ends) - $335K (high ends), or $168K with a $1M Raptor and a $20M RL10 (Raptor-class $200K, RL10-class $4M). The high is set at $200K because the rule of thumb is Edison's own estimate and SpaceX's Raptor cost target is far below $2.5M. "
                 "Conventional price = 2x printed (MSFC: AM 'demonstrated a 50% cost savings'). Conventional lead 6 months (1.2K injector, NASA 2013) to 18 months (large injectors, est.); printed 3 weeks (NASA 2013) to 12 weeks (bureau queue of 2-3 months, Launcher)."),
         notes="No public price for a production injector; the engine-level anchors are RS-25 $70.5M manufacturing cost (OIG) and a Raptor target near $250K (secondary). Chinese engines are excluded."),
    dict(P1_COMMON, scope="exact part class", customer_type="government and university test programs", role="end buyer", counts_in_total=1,
         example_buyers="NASA MSFC and Stennis test programs; university and startup test stands (subscale workhorse injectors)",
         unit_counted="subscale LOX/H2 or LOX/CH4 workhorse injectors a year",
         units_low=1, units_mid=5, units_high=20,
         price_am_usd_low=6900, price_am_usd_mid=6900, price_am_usd_high=20000,
         price_conv_usd_low=13800, price_conv_usd_mid=13800, price_conv_usd_high=40000,
         lead_am_weeks_low=3, lead_am_weeks_high=5, lead_conv_weeks_low=26, lead_conv_weeks_high=26,
         evidence="primary for the exact part (NASA 2013); units are an estimate",
         status="sourced (price, lead time); estimate (units)",
         sources="nasa2013_1p2k;gradl2018",
         method="price: printed 'less than $5,000' and conventional 'more than $10,000' (NASA, 2013 dollars) x1.38 CPI = $6.9K and $13.8K (2025 dollars, est.); high end est. for larger or more elements. Lead: 'three weeks' to the stand plus 'a couple of weeks' to polish and inspect, against 'six months'. Units est.: NASA built 2 in 2012-13; a handful of US subscale LOX/H2 and LOX/CH4 test programs a year.",
         notes="This is the anchor part itself; it is a test article, so its own volume is tiny and the market value sits in the family rows."),
    dict(P1_COMMON, scope="market family", customer_type="launch and engine OEMs", role="end buyer (prints in-house)", counts_in_total=1,
         example_buyers="SpaceX (Raptor, Merlin), Rocket Lab (Rutherford, Archimedes), Blue Origin (BE-4, BE-7, BE-3U), Relativity (Aeon R)",
         unit_counted="main injectors a year, any route (mostly printed in-house)",
         units_low=464, units_mid=790, units_high=1090,
         price_am_usd_low=10000, price_am_usd_mid=40000, price_am_usd_high=120000,
         evidence="engine counts from launch counts; prices estimates", status="estimate",
         sources="rocketlab2025;launch_counts;velo3d_10k",
         method="est.: the bulk of the family total: Rutherford 210 + Merlin 260 + Raptor 300 + BE-4 and others 20 = 790 (2025); in-house printing or machining; lower mean price than the total because the small engines dominate"),
    dict(P1_COMMON, scope="market family", customer_type="defense primes", role="end buyer and maker", counts_in_total=1,
         example_buyers="L3Harris (Aerojet Rocketdyne: RL10 for ULA and NASA, RS-25 for NASA); Northrop Grumman (propulsion)",
         unit_counted="main injectors a year for RL10 and RS-25 engines, any route (printed injectors and injector parts on newer builds)",
         units_low=10, units_mid=25, units_high=45,
         price_am_usd_low=200000, price_am_usd_mid=500000, price_am_usd_high=3000000,
         evidence="contract values (primary); injector share is an estimate", status="estimate",
         sources="oig_rs25;nasa_rampt",
         method="units est.: RL10 10-25 a year (116 RL10C-X on the ULA contract; 10 RL10C-3 for NASA's EUS) + RS-25 2-4 a year. Price est.: 1-5% of engine cost (RL10 about $30M ceiling per engine from a $302.5M contract for 10; RS-25 $70.5M manufacturing cost)."),
    dict(P1_COMMON, scope="market family", customer_type="startups", role="end buyer", counts_in_total=1,
         example_buyers="Ursa Major, Firefly, Stoke Space, Vaya Space, Vast (ex-Launcher), X-Bow (liquid programs), university spinouts",
         unit_counted="main injectors a year, any route (nearly all printed)",
         units_low=25, units_mid=80, units_high=145,
         price_am_usd_low=15000, price_am_usd_mid=50000, price_am_usd_high=150000,
         evidence="trade press; units and prices estimates", status="estimate",
         sources="launcher_inhouse",
         method="est.: about 10-15 Western startups each building 2-10 development and flight engines a year"),
    dict(P1_COMMON, scope="market family", customer_type="AM service bureaus", role="maker for others (subset; not added)", counts_in_total=0,
         example_buyers="Directed Manufacturing (NASA's 2013 injectors), Velo3D Rapid Production Solutions (e.g. a $4M two-year deal with Vaya Space covering injectors), other LPBF bureaus",
         unit_counted="injectors printed for others a year (share of the rows above)",
         units_low=50, units_mid=110, units_high=200,
         evidence="trade press; estimate", status="estimate",
         sources="nasa2013_1p2k;launcher_inhouse",
         method="est.: 10-15% of the family is printed outside the OEM (startups, NASA, primes' overflow): 0.12 x 900 = 108"),
    # ------------------------------------------------------------------ P2
    dict(P2_COMMON, counted_short="ESPA-class and smaller tanks, any route", scope="market family", customer_type="all (total)", role="total", counts_in_total="",
         example_buyers="ESPA-class bus makers and operators, defense space programs, orbital transfer vehicle makers, NASA science smallsats",
         unit_counted="liquid-propellant tanks a year for ESPA-class and smaller spacecraft (CubeSats to about 180 kg), any route",
         units_low=46, units_mid=85, units_high=136,
         price_am_usd_low=30000, price_am_usd_mid=60000, price_am_usd_high=80000,
         price_conv_usd_low=100000, price_conv_usd_mid=200000, price_conv_usd_high=500000,
         lead_am_weeks_low=8, lead_am_weeks_high=16, lead_conv_weeks_low=35, lead_conv_weeks_high=104,
         benefit_usd_per_yr_mid=1780070,
         benefit_method="est., two parts: (1) conversion: a qualified printed route moves 10% of the family a year from conventional to printed tanks, 0.10 x 85 x ($200K - $60K) = $1.19M/yr; (2) mass: an alloy with 15% higher specific strength saves 15% of the 7.12 kg tank = 1.068 kg, at $6,500/kg on orbit (SSO rideshare $6,000-7,000/kg) = $6,942 a tank x 85 = $0.59M/yr; total $1.78M/yr",
         evidence="spacecraft counts and shares are Edison's estimates (BryceTech-based); printed price mid is SDL's published price for its qualified tank (2025), and the low and high are estimates; conventional prices are estimates checked against market-report totals and SDL's 'often >$200k'",
         status="estimate",
         sources="edison_p2;bryce_smallsats2026;sdl_2025;sdl_ssc24;sdl_brochure;lm_tank2018;launcher_tanks;aero_compendium2024;tank_market_reports;spacex_rideshare",
         method=("units est. (Edison's inputs, this arithmetic): ESPA-class microsatellites of 10-180 kg launched in 2024, 150 / 195 / 240, x 20% / 30% / 40% with liquid chemical propulsion x 1.25 tanks each, plus 8 / 12 / 16 CubeSat tanks: low 150 x 0.20 x 1.25 + 8 = 46; mid 195 x 0.30 x 1.25 + 12 = 85; high 240 x 0.40 x 1.25 + 16 = 136. "
                 "Printed price: mid $60K, SDL's 2025 price for its qualified, heat-treated half-ESPA tank ('less than $60k', SDL/25-3921), the later statement and the one for the qualified design (DAL PR 629, C4). SDL's 2024 figure of under $40K (SSC24-XI-06) is the earlier estimate; it is kept as an estimate at the low end of the range. Low $30K est. (smaller, CubeSat-size tanks) and high $80K est. (full-ESPA-size tanks). "
                 "Conventional est.: $100K-$500K for a custom forged and welded Ti tank with a PMD, consistent with market reports of $0.46-0.73B a year spread over roughly 600-1,500 tanks of all sizes (= $300K-$1.2M average, GEO tanks included), and with SDL's 'often >$200k' for a conventional SmallSat tank. "
                 "Lead: printed 8-12 weeks (SDL's 2024 estimate, the low end) to about 16 weeks (SDL 2025: 'in about 16 weeks', also 'in less than 16 weeks'), with three months for Lockheed's printed domes in between; conventional 8 months to 2 years (typical for custom space tanks; SDL 2025: 'often 18-24+ months') and two years before Lockheed's printed domes."),
         notes="No list price for a conventional small titanium tank was found; the Aerospace Corporation compendium notes 'cost data is very limited'. Tanks for 180-1,200 kg smallsats (SDA tranches, larger Earth-observation satellites) are larger products and are left out; an earlier draft that counted all 955 non-broadband smallsats launched in 2025 gave 75 / 225 / 600 tanks, 1.6 / 2.6 / 4.4 times this row."),
    dict(P2_COMMON, scope="exact part", customer_type="satellite makers", role="end buyer", counts_in_total=1,
         example_buyers="ESPA-class buses: York Space, Apex, Terran Orbital (Lockheed Martin), Blue Canyon (RTX), Millennium (Boeing), SDL's own missions",
         unit_counted="half-ESPA-class printed tanks a year (exact design and close variants)",
         units_low=2, units_mid=5, units_high=20,
         price_am_usd_low=40000, price_am_usd_mid=60000, price_am_usd_high=60000,
         evidence="SDL's published price for the qualified tank (2025; mid and high) and its 2024 estimate (low); units estimate (no orders disclosed)", status="estimate",
         sources="sdl_2025;sdl_ssc24;sdl_brochure",
         method="price: mid and high $60K, SDL's 2025 'less than $60k in about 16 weeks' for the qualified, heat-treated tank (SDL/25-3921; DAL PR 629, C4); low $40K, SDL's 2024 estimate of under $40K in 8-12 weeks (SSC24-XI-06), kept as an estimate. Units est.: qualified 2024 and 'ready for AI&T', no orders disclosed; 2-20 a year if one or two bus lines adopt it"),
    dict(P2_COMMON, scope="market family", customer_type="satellite makers", role="end buyer", counts_in_total=1,
         example_buyers="commercial Earth-observation and science smallsat makers; NASA and university missions",
         unit_counted="small liquid-propellant tanks a year",
         units_low=21, units_mid=38, units_high=48,
         evidence="estimate from the family total", status="estimate",
         sources="bryce_smallsats2026;aero_compendium2024",
         method="est.: about half of the family total (commercial and science smallsats), less the exact-part row: 23 - 2 = 21; 42.5 - 5 = 38; 68 - 20 = 48"),
    dict(P2_COMMON, scope="market family", customer_type="defense primes", role="end buyer and maker", counts_in_total=1,
         example_buyers="Lockheed Martin, Northrop Grumman, L3Harris (ARDE tanks), Boeing Millennium, RTX (Blue Canyon), for tactical and government ESPA-class spacecraft (Lockheed's printed Ti tank domes are for the larger LM 2100 GEO bus, outside this family)",
         unit_counted="ESPA-class and smaller tanks a year for defense and government spacecraft",
         units_low=12, units_mid=21, units_high=34,
         evidence="estimate", status="estimate",
         sources="lm_tank2018;bryce_smallsats2026",
         method="est.: about a quarter of the family total (tactical and government ESPA-class smallsats): 46 / 4 = 12; 85 / 4 = 21; 136 / 4 = 34"),
    dict(P2_COMMON, scope="market family", customer_type="startups", role="end buyer", counts_in_total=1,
         example_buyers="orbital transfer and in-space mobility startups (Momentus flew a Velo3D-printed tank on Vigoride 7; Impulse Space; Starfish Space); propulsion startups (Benchmark, Dawn Aerospace offer printed Ti or Inconel tanks)",
         unit_counted="small tanks a year",
         units_low=11, units_mid=21, units_high=34,
         evidence="trade press; estimate", status="estimate",
         sources="aero_compendium2024",
         method="est.: remainder of the family total: 46 - 2 - 21 - 12 = 11; 85 - 5 - 38 - 21 = 21; 136 - 20 - 48 - 34 = 34"),
    dict(P2_COMMON, scope="market family", customer_type="AM service bureaus", role="maker for others (subset; not added)", counts_in_total=0,
         example_buyers="ATI Additive Manufacturing Products (SDL tanks), Velo3D Rapid Production Solutions, Sintavia and other LPBF titanium bureaus",
         unit_counted="printed tanks made for others a year (share of the rows above)",
         units_low=2, units_mid=9, units_high=27,
         evidence="estimate", status="estimate",
         sources="sdl_brochure",
         method="est.: printed share of the family 5-20%, most of it made by bureaus: 0.05 x 46 = 2; 0.11 x 85 = 9; 0.20 x 136 = 27"),
]

# =================================================================================================
# P3 fuel nozzle tip, P4 pylon bracket
# =================================================================================================
PART_SOURCES.update({
    "leap_deliveries": dict(
        title="Safran revenue up 15% in 2025 as LEAP deliveries surge 28% (with Safran and CFM annual delivery releases for 2016-2023)",
        org="Forecast International; Safran; CFM International", date="2026-02-13",
        url="https://flightplan.forecastinternational.com/2026/02/13/safran-revenue-up-15-in-2025-leap-deliveries-surge-28/",
        used_for="LEAP deliveries 77 (2016), 459, 1,118, 1,736, 815, 845, 1,136, 1,570, 1,407 (2024) and 1,802 (2025); 2026 guidance of +15% to 'high teens'"),
    "ge_auburn2014": dict(
        title="GE Aviation selects Auburn, AL for high-volume additive manufacturing",
        org="GE Aviation (GE Aerospace)", date="2014",
        url="https://www.geaerospace.com/news/press-releases/other-news-information/ge-aviation-selects-auburn-al-high-volume-additive",
        used_for="fuel nozzle production planned to rise from about 1,000 to more than 40,000 a year by 2020; Auburn investment"),
    "ge_30000": dict(
        title="Manufacturing milestone: 30,000 additive fuel nozzles",
        org="GE Aviation (GE Aerospace)", date="2018-10",
        url="https://www.geaerospace.com/news/articles/manufacturing/manufacturing-milestone-30000-additive-fuel-nozzles",
        used_for="30,000th tip in Oct 2018; Auburn printer count (more than 40)"),
    "ge_walnut": dict(
        title="Transformation in 3D: how a walnut-sized part changed the way GE Aviation builds jet engines",
        org="GE Reports", date="2018",
        url="https://www.ge.com/news/reports/transformation-3d-walnut-sized-part-changed-way-ge-aviation-builds-jet-engines",
        used_for="'delivered a total of 8,000 fuel nozzles in 2017'; tip '30 percent more cost-efficient'; 20 parts to 1; earlier casting attempts failed"),
    "ge_playbook": dict(
        title="GE Additive: Path to Production playbook",
        org="GE Additive (now Colibrium Additive)", date="2021",
        url="https://3dprint.com/wp-content/uploads/2022/03/GE-Additive_PathtoProduction_Playbook.pdf",
        used_for="'more than 100,000 fuel tips', inventory for the part cut 95%, component cost cut 30%"),
    "faa_ad_2024_19_07": dict(
        title="Airworthiness Directive 2024-19-07 (CFM LEAP-1A fuel nozzles), Federal Register 2024-21408",
        org="FAA", date="2024-09-20",
        url="https://www.govinfo.gov/content/pkg/FR-2024-09-20/html/2024-21408.htm",
        used_for="parts cost $126,000 and 40 work-hours to replace the full set of fuel nozzles on a LEAP-1A (= about $6,630 per nozzle assembly, est. /19)"),
    "easa_ad_2024_0175": dict(
        title="EASA AD 2024-0175: LEAP-1A fuel nozzle coking",
        org="EASA", date="2024",
        url="https://ad.easa.europa.eu/blob/EASA_AD_2024_0175.pdf/AD_2024-0175_1",
        used_for="coking of the pilot secondary orifice; nozzle replacement every 600 flight cycles on the affected population"),
    "f108_nsn": dict(
        title="NSN 2915-01-236-8314 (CFM56-2 / F108 fuel nozzle) price record",
        org="HigherGov (DLA data)", date="2026",
        url="https://www.highergov.com/nsn/2915012368314/",
        used_for="DoD standard price $4,860.41 for an older CFM56-family fuel nozzle"),
    "ge_casting": dict(
        title="Game changer: four parts proving additive manufacturing can compete with casting on cost",
        org="GE Aerospace", date="2021",
        url="https://www.geaerospace.com/news/articles/technology/game-changer-four-parts-proving-additive-manufacturing-can-compete-casting-cost",
        used_for="the casting route 'takes 12 to 18 months or more' for comparable engine parts"),
    "ge_t25": dict(
        title="The FAA cleared the first 3D printed part to fly in a commercial jet engine from GE",
        org="GE Reports", date="2015",
        url="https://www.ge.com/news/reports/the-faa-cleared-the-first-3d-printed-part-to-fly-2",
        used_for="GE90-94B T25 sensor housing (the alternate for P3): retrofit of more than 400 engines"),
    "ge_morris2012": dict(
        title="GE Aviation acquires Morris Technologies and Rapid Quality Manufacturing",
        org="GE Aviation", date="2012-11",
        url="https://www.geaerospace.com/news/press-releases/other-news-information/ge-aviation-acquires-morris-technologies-and-rapid-quality",
        used_for="start of GE's in-house production route, about three years before the tip's 2015 certification"),
    "faa_ac33_15_3": dict(
        title="AC 33.15-3, Material qualification and equivalency for powder bed fusion parts in aircraft engines",
        org="FAA", date="2023-06",
        url="https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_33.15-3.pdf",
        used_for="the FAA route for qualifying a PBF material and process for engine parts"),
    "airbus2017_bracket": dict(
        title="First titanium 3D printed part installed into serial production aircraft",
        org="Airbus", date="2017-09-13",
        url="https://airbus.com/en/newsroom/press-releases/2017-09-first-titanium-3d-printed-part-installed-into-serial-production",
        used_for="the A350 XWB pylon bracket (Arconic, now Howmet) in serial production"),
    "airbus2026_ti": dict(
        title="How Airbus is pioneering aircraft manufacturing with titanium 3D printing",
        org="Airbus", date="2026-01",
        url="https://www.airbus.com/en/newsroom/stories/2026-01-how-airbus-is-pioneering-aircraft-manufacturing-with-titanium-3d-printing",
        used_for="80-95% of titanium bought is machined away (buy-to-fly 5:1 to 20:1); die-forging tooling 'up to two years'; printing cuts lead time 'to just a few weeks'; printed A350 cargo-door-surround parts"),
    "aircraft_deliveries": dict(
        title="Airbus A350 and Boeing 787 delivery tables (citing Airbus and Boeing order and delivery data)",
        org="Wikipedia, citing the manufacturers", date="2026-11",
        url="https://en.wikipedia.org/wiki/Airbus_A350",
        used_for="A350 deliveries 78, 93, 112, 59, 55, 60, 64, 57, 57 (2017-2025), 50 in 2026 to November; rate 12 a month targeted for 2028; 787 deliveries 51 (2024), 88 (2025)"),
    "norsk_fortune2017": dict(
        title="Boeing's 787 Dreamliner gets 3D-printed titanium parts (Norsk Titanium)",
        org="Fortune", date="2017-04-11",
        url="https://fortune.com/2017/04/11/3d-printing-norsk-boeing-dreamliner/",
        used_for="Norsk Titanium's wire-DED parts; claimed saving of $2-3M per 787 at full adoption; four parts planned first"),
    "bcg2024_forging": dict(
        title="Fixing aerospace's supply chain for casting and forging",
        org="Boston Consulting Group", date="2024",
        url="https://www.bcg.com/publications/2024/fixing-aerospaces-supply-chain-for-casting-and-forging",
        used_for="titanium lead times about nine months (search summary)"),
    "hrushko2026": dict(
        title="Cradle-to-gate energy of laser powder bed fusion for aerospace titanium, aluminium and magnesium alloys: a review (JMMP 10:510)",
        org="MDPI Journal of Manufacturing and Materials Processing", date="2026-11",
        url="https://doi.org/10.3390/jmmp10110510",
        used_for="buy-to-fly 8:1 aerospace average, 15-20:1 for plate-machined brackets, up to 40:1; LPBF 1.2-2:1"),
    "yusuf2019": dict(
        title="Review: the impact of metal additive manufacturing on the aerospace industry (Metals 9:1286)",
        org="University of Southampton", date="2019",
        url="https://doi.org/10.3390/met9121286",
        used_for="Airbus A350 Ti-6Al-4V bracket 30% lighter, waste cut from 95% to 5%"),
    "edison_p3": dict(
        title="Edison LITERATURE_HIGH answer: AM fuel nozzle tips (market/edison/p3_fuelnozzle.md)",
        org="Edison Scientific, run for this thread", date="2026-12-17",
        url="https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p3_fuelnozzle.md",
        used_for="literature cross-check of nozzle volumes, prices and certification"),
})

P3_COMMON = dict(
    part_id="P3-fuelnozzle", part_short="LEAP fuel nozzle tip",
    part="GE / CFM LEAP fuel nozzle tip (print proxy: Delavan nozzle tip exit end)",
    market_family="the exact part (LEAP-1A, -1B and -1C fuel nozzle tips); related: GE9X and other printed nozzle tips",
    material="cobalt-chrome",
    incumbent_supplier_process="LPBF, made in-house by GE Aerospace at Auburn, AL (more than 40 printers by 2018); a captive part. The nozzle assembly around it is restored under CFM's maintenance manual",
    qual_difficulty_1to5=5,
    qual_route="FAA 14 CFR Part 33 type design (certified with the LEAP in 2015-2016); AC 33.15-3 for powder-bed material and process; SAE AMS7003 process specification; component and rig tests of the part, then the engine program's tests (33.87 endurance, 33.90 initial maintenance inspection), which thread 3's cost and time leave out, as they leave out P1's engine-level hot fire",
)

P4_COMMON = dict(
    part_id="P4-pylonbracket", part_short="A350 pylon bracket",
    part="Arconic (now Howmet) A350 XWB engine-pylon bracket, Ti-6Al-4V (about 113 x 51 x 57 mm, about 139 g est.)",
    market_family="printed titanium brackets and fittings in series production on the A350 and 787",
    material="Ti-6Al-4V",
    incumbent_supplier_process="Exact part: LPBF (and electron-beam DED) at Howmet's Austin, TX site, developed with Fraunhofer ILT. Family: Norsk Titanium wire-DED parts on the 787 (installed by Spirit AeroSystems); Airbus in-house wire-DED parts for the A350 cargo door surround (2026). Conventional route: machined from plate or forgings",
    qual_difficulty_1to5=4,
    qual_route="EASA/FAA type design (CS/14 CFR 25.603 and 25.605); Airbus AIPS/AIMS process and material specifications; SAE AMS7003 and AMS7028; no AM titanium allowables in MMPDS yet; one part on one machine takes about $500K and 6+ months (Pal and Mehta 2026, via Edison)",
)

PART_ROWS += [
    # ------------------------------------------------------------------ P3
    dict(P3_COMMON, counted_short="the exact part", scope="exact part", customer_type="all (total)", role="total", counts_in_total="",
         example_buyers="CFM International (GE and Safran) for new engines; CFM-licensed engine shops; airlines and lessors indirectly",
         unit_counted="LEAP fuel nozzle tips made a year (new engines plus spares and work in progress); all printed",
         units_low=27300, units_mid=42000, units_high=57800,
         price_am_usd_low=700, price_am_usd_mid=2000, price_am_usd_high=3000,
         price_conv_usd_low=1000, price_conv_usd_mid=2900, price_conv_usd_high=4300,
         lead_am_weeks_low=2, lead_am_weeks_high=6, lead_conv_weeks_low=52, lead_conv_weeks_high=78,
         benefit_usd_per_yr_mid=5138250,
         benefit_method="est.: a tip alloy with better oxidation and coking resistance cuts replacement nozzles by 25%: 0.25 x 3,100 replacement and spare tips a year (the depots row) x $6,630 per nozzle assembly replaced (FAA AD 2024-19-07: $126,000 for a set of 19) = $5.14M/yr",
         evidence="deliveries and production counts primary (CFM, Safran, GE); tip price an estimate (no public price); nozzle-assembly price from an FAA AD",
         status="sourced (volumes); estimate (prices)",
         sources="leap_deliveries;ge_auburn2014;ge_30000;ge_walnut;ge_playbook;faa_ad_2024_19_07;easa_ad_2024_0175;ge_casting;faa_ac33_15_3;heppa2018;f108_nsn;ge_morris2012;ge_t25;edison_p3",
         method=("units est. (rounded to the nearest 100), one tip per nozzle, 18-19 nozzles per engine, new-engine tips plus spares: low = 1,407 engines (2024) x 18.5 = 26,030, + 5% spares = 27,300; mid = 2,100 engines (2026: 1,802 in 2025 x 1.15-1.19 guidance) x 18.5 = 38,850, + 8% = 42,000; "
                 "high = 2,600 engines (2028) x 19 = 49,400, + 17% = 57,800. Spares factor from GE's counts: 70,000 tips shipped Oct 2018-Jul 2021 against about 60,400 needed for new engines = 1.16. Cross-check: 8,000 tips delivered in 2017 against 459 engines x 18.5 = 8,500. "
                 "Price est. (GE's internal cost, not a sale price): 20-40% of a $6,630 nozzle assembly, and 12.8 printer-hours a tip x $100-150 an hour = $1,280-1,920; Heppa 2018 (via Edison) gives 84.5 h for a 12-tip build on a 4-laser Concept Laser M3 = 7.0 h a tip, or $700-1,060 of machine time, which sets the low end at $700. "
                 "Conventional (brazed 20-part tip) = printed / 0.7, rounded to $100, since GE says the printed tip is 30% cheaper. Lead est.: printed lots 2-6 weeks; cast or brazed parts 12-18 months (GE, for comparable cast parts)."),
         notes="Coking forced 600-cycle nozzle replacements on a small LEAP-1A population (EASA AD 2024-0175) and caused a LEAP-1B in-flight shutdown (FAA, 2020). Alternate GE90-94B T25 housing: a one-time retrofit of more than 400 engines, so it has far less volume. Auburn was sized for 35,000-40,000 tips a year (Heppa 2018); the mid and high assume capacity grew with LEAP rates. Two MRO respondents quoted $9,500-18,000 per spare fuel nozzle in 2018 (Heppa 2018), above the FAA AD's $6,630, so the benefit here may be low; DoD's standard price for an older CFM56-family (F108) fuel nozzle is $4,860. GE's in-house route began when it bought Morris Technologies in 2012, about three years before the tip's 2015 certification."),
    dict(P3_COMMON, scope="exact part", customer_type="aircraft-engine OEMs and their suppliers", role="end buyer (makes in-house)", counts_in_total=1,
         example_buyers="CFM International (GE Aerospace and Safran); nozzle-assembly part numbers listed under Parker Aerospace on a parts-broker site (unconfirmed)",
         unit_counted="tips for new LEAP engines a year",
         units_low=26000, units_mid=38900, units_high=49400,
         evidence="primary delivery counts; arithmetic", status="sourced (engines); estimate (tips)",
         sources="leap_deliveries;ge_auburn2014;ge_walnut",
         method="est.: engines x nozzles per engine, rounded to 100: 1,407 x 18.5 = 26,000 (2024); 2,100 x 18.5 = 38,900 (2026); 2,600 x 19 = 49,400 (2028)"),
    dict(P3_COMMON, scope="exact part", customer_type="depots and MRO shops", role="end buyer (spares)", counts_in_total=1,
         example_buyers="CFM-licensed LEAP shops (GE, Safran, Lufthansa Technik, MTU, AFI KLM E&M, StandardAero, Delta TechOps) and component-repair shops",
         unit_counted="replacement tips a year (spares and restoration)",
         units_low=1300, units_mid=3100, units_high=8400,
         evidence="estimate from GE's cumulative counts", status="estimate",
         sources="ge_30000;ge_playbook;faa_ad_2024_19_07;easa_ad_2024_0175",
         method="est.: spares at 5% / 8% / 17% of new-engine tips (GE's 2018-21 counts give 16%): 27,300 - 26,000 = 1,300; 42,000 - 38,900 = 3,100; 57,800 - 49,400 = 8,400. Demand grows as the fleet (more than 4,000 LEAP-powered aircraft) reaches its first shop visits"),
    dict(P3_COMMON, scope="market family", customer_type="AM service bureaus", role="maker for others (none for this part)", counts_in_total=0,
         example_buyers="none for the LEAP tip (captive at GE Auburn); bureaus print development nozzles for other engine makers",
         unit_counted="LEAP tips printed outside GE", units_low=0, units_mid=0, units_high=0,
         evidence="GE releases", status="sourced",
         sources="ge_auburn2014;ge_30000",
         method="GE prints every LEAP tip in-house"),
    # ------------------------------------------------------------------ P4
    dict(P4_COMMON, counted_short="printed Ti brackets on A350 and 787", scope="market family", customer_type="all (total)", role="total", counts_in_total="",
         example_buyers="Airbus (A350), Boeing (787) and their aerostructure suppliers",
         unit_counted="printed titanium brackets and fittings installed a year on the A350 and 787 (documented part types only)",
         units_low=291, units_mid=530, units_high=1356,
         price_am_usd_low=800, price_am_usd_mid=2480, price_am_usd_high=4190,
         price_conv_usd_low=520, price_conv_usd_mid=1250, price_conv_usd_high=3000,
         lead_am_weeks_low=2, lead_am_weeks_high=8, lead_conv_weeks_low=8, lead_conv_weeks_high=39,
         benefit_usd_per_yr_mid=828400,
         benefit_method=("est., two parts: (1) a cheaper or faster-building printable titanium cuts the printed price 20%: 0.20 x 530 x $2,480 = $0.26M/yr; "
                         "(2) faster qualification converts 10 more bracket types per aircraft a year on 145 aircraft = 1,450 brackets, each 30% lighter than the machined one (Airbus bracket: 0.5 kg x 0.3 = 0.15 kg, est.) at $2,600 of fuel per kg saved over a 25-year life = $390 a bracket, $0.57M/yr; total $0.83M/yr. Fuel value: Laureijs 2017 gives $1,300 (base fuel price) to $3,000 (high) over 10 years for 1.66 kg saved, discounted at 7% = $783-1,807/kg (2017 dollars), x 1.31 CPI = $1,026-2,367/kg, x 1.659 for 25 years at 7% = $1,700-3,930/kg, geometric mean about $2,600/kg"),
         evidence="deliveries primary; parts per aircraft and prices estimates (Laureijs 2017 cost model; Norsk claims)",
         status="estimate",
         sources="aircraft_deliveries;airbus2017_bracket;airbus2026_ti;norsk_fortune2017;laureijs2017;edison_p4;hrushko2026;yusuf2019;bcg2024_forging",
         method=("units est.: A350 pylon brackets (1-4 per aircraft) + Norsk parts on the 787 (4 per aircraft) + other A350 printed Ti brackets: low (2024) 57 + 51 x 4 + 30 = 291; mid (2026) 60 x 2 + 90 x 4 + 50 = 530; high (2028, A350 rate 12 a month) 144 x 4 + 120 x 4 + 300 = 1,356. "
                 "Printed price mid est. = (120 x $800 + 360 x $3,275 + 50 x $800) / 530 = $2,481, rounded to $2,480; $3,275 = Norsk's 2017 trade-press $2,500 per part x 1.31 (CPI-U 2017 to 2025); $800 is the vendor-rate estimate of the exact-part row; the high end is Laureijs' modeled $3,200 (2017) x 1.31 = $4,190 for a printed Ti engine bracket at 1,000 a year. "
                 "Conventional est. (no public price): low = Laureijs' forged bracket, $400 (2017) x 1.31 = $524, rounded to $520; high $3,000 for a larger fitting machined from plate at buy-to-fly 15-20:1 (Hrushko 2026); mid = geometric mean of low and high, sqrt(520 x 3,000) = $1,250. Lead: printed 'a few weeks' (Airbus 2026); conventional 8-20 weeks with stock on hand, about 9 months for titanium (BCG 2024)."),
         notes="Airbus and Edison describe the eligible population as hundreds of titanium brackets per aircraft, so the addressable market is far larger than the documented printed parts. No public sign was found that the 2017 pylon bracket is still in production. Stratasys' 'more than 1,000' A350 parts were polymer."),
    dict(P4_COMMON, scope="exact part", customer_type="airframers", role="end buyer", counts_in_total=1,
         example_buyers="Airbus (A350 pylons are built at Airbus Saint-Eloi, Toulouse)",
         unit_counted="A350 pylon brackets a year",
         units_low=57, units_mid=120, units_high=576,
         price_am_usd_low=400, price_am_usd_mid=800, price_am_usd_high=1500,
         price_conv_usd_low=300, price_conv_usd_mid=700, price_conv_usd_high=1300,
         evidence="deliveries primary; brackets per aircraft and prices estimates", status="estimate",
         sources="aircraft_deliveries;airbus2017_bracket;laureijs2017;edison_p4",
         method="est.: 57 aircraft x 1 (2024-25); 60 x 2 (one per pylon, 2026); 144 x 4 (rate 12 a month in 2028). Price est.: 31.4 cm3 x $5-20/cm3 at vendor rates = $157-628 before finishing, doubled for HIP, machining, inspection and paperwork"),
    dict(P4_COMMON, scope="market family", customer_type="airframers", role="end buyer", counts_in_total=1,
         example_buyers="Boeing 787 (Norsk Titanium parts, installed by Spirit AeroSystems); Airbus (other A350 printed Ti brackets and the cargo door surround)",
         unit_counted="other printed Ti brackets and fittings a year",
         units_low=234, units_mid=410, units_high=780,
         price_am_usd_low=800, price_am_usd_mid=2970, price_am_usd_high=4190,
         evidence="trade press and estimates", status="estimate",
         sources="norsk_fortune2017;aircraft_deliveries;airbus2026_ti",
         method="est.: 787 deliveries x 4 Norsk parts (51 x 4 = 204; 90 x 4 = 360; 120 x 4 = 480) + other A350 printed brackets (30; 50; 300). Price mid = (360 x $3,275 + 50 x $800) / 410 = $2,973, rounded to $2,970; high = Laureijs $3,200 (2017) x 1.31 = $4,190"),
    dict(P4_COMMON, scope="market family", customer_type="AM service bureaus", role="maker for others (subset; not added)", counts_in_total=0,
         example_buyers="Howmet Aerospace (Austin, TX), Norsk Titanium, Sintavia, Carpenter Additive, Premium Aerotec / Airbus Aerostructures, Liebherr-Aerospace",
         unit_counted="printed Ti airframe parts made for airframers a year (share of the rows above)",
         units_low=260, units_mid=480, units_high=1100,
         evidence="estimate", status="estimate",
         sources="airbus2017_bracket;norsk_fortune2017",
         method="est.: most of the family is printed by suppliers rather than by the airframers (Airbus prints its own wire-DED parts since 2026)"),
]

# =================================================================================================
# P5 kick-panel bracket, P6 feed horn
# =================================================================================================
PART_SOURCES.update({
    "af_f22_2019": dict(
        title="First metallic 3D printed part installed on F-22",
        org="US Air Force (af.mil; DVIDS mirror)", date="2019-01-17",
        url="https://www.dvidshub.net/news/307335/first-metallic-3d-printed-part-installed-f-22",
        used_for="titanium bracket replacing an aluminum part that had to be replaced about 80% of the times an F-22 is maintained; delivered to the depot 'as quickly as three days'; at least five more parts planned; printed parts could cut depot flow time 60-70 days"),
    "af_f22_depot": dict(
        title="Air Force to consolidate F-22 depot maintenance at Hill AFB",
        org="US Air Force (af.mil)", date="2013",
        url="https://www.af.mil/News/Article-Display/Article/109120/air-force-to-consolidate-f-22-depot-maintenance-at-hill-afb/",
        used_for="'approximately 12 F-22s typically undergo depot maintenance at the Ogden ALC every year', expected to rise to about 24 (search summary)"),
    "dla_bumpers2024": dict(
        title="US Defense Logistics Agency awards first competitive contract for 3D printed parts",
        org="3DPrint.com", date="2024-11",
        url="https://3dprint.com/314652/us-defense-logistics-agency-awards-first-competitive-contract-for-3d-printed-parts/",
        used_for="DLA's first competitive AM buy: 1,300 printed F-15 pylon bumpers; a competitive source found in 6 months"),
    "navair2018": dict(
        title="US Navy will rely on 1,000 3D printed parts by end of 2018",
        org="3D Printing Industry", date="2018",
        url="https://3dprintingindustry.com/news/u-s-navy-will-rely-1000-3d-printed-parts-end-2018-131910/",
        used_for="NAVAIR had 135 approved AM parts and aimed for 1,000"),
    "aflcmc_rso": dict(
        title="RSO, Propulsion partnership yields results",
        org="Air Force Life Cycle Management Center", date="2021",
        url="https://www.aflcmc.af.mil/News/Article-Display/Article/2841668/rso-propulsion-partnership-yields-results/",
        used_for="'many of our parts take 18 to 24 months to deliver' (search summary)"),
    "tinker_tf33": dict(
        title="Tinker AFB units produce first 3D printed engine component",
        org="US Air Force (af.mil)", date="2020",
        url="https://www.af.mil/News/Article-Display/Article/2298254/tinker-afb-units-produce-first-3d-printed-engine-component/",
        used_for="TF33 anti-ice gasket: administrative lead time 120-136 days conventional against 14-21 days printed (search summary)"),
    "gao_26_107890": dict(
        title="GAO-26-107890 (aircraft depot maintenance timeliness)",
        org="US Government Accountability Office", date="2026-05",
        url="https://files.gao.gov/reports/GAO-26-107890/index.html",
        used_for="aircraft leaving depot late rose from 31% (FY2019) to 73% (FY2024); causes include parts supportability"),
    "ez_sb_19_01": dict(
        title="EZ-SB-19-01: Durability and damage tolerance certification for additive manufacturing of aircraft structural metallic parts",
        org="AFLCMC/EZ", date="2019-06-10",
        url="https://daytonaero.com/_files/ugd/742fa6_f655412ea39b4ab89e7fa86686e6e8f6.pdf",
        used_for="AM structural parts classed fracture critical, durability critical or normal control under MIL-STD-1530D and MIL-HDBK-516C; controls specific to each part or part class"),
    "c5_cover": dict(
        title="Air Force no longer spending $10,000 on toilet seats, officials say",
        org="Military.com", date="2018-07-11",
        url="https://365.military.com/defensetech/2018/07/11/air-force-no-longer-spending-10000-toilet-seats-officials-say.html",
        used_for="C-5 lavatory cover printed for about $300 against about $10,000 conventional (polymer; OEM out of production since 2001)"),
    "lm_d5_2016": dict(
        title="Big time savings on small part: first 3-D printed component flies on U.S. Navy's Trident II D5 missile",
        org="Lockheed Martin", date="2016-03-18",
        url="https://news.lockheedmartin.com/2016-03-18-Big-Time-Savings-on-Small-Part-First-3-D-printed-Component-Flies-on-U-S-Navys-Trident-II-D5-Missile",
        used_for="alternate for P6: aluminum-alloy connector backshell about an inch across, built 'in half the time'; no volumes or prices"),
    "frc_east": dict(
        title="US Navy depot delivers first flight-certified metal 3D printed parts to fleet",
        org="VoxelMatters", date="2024",
        url="https://www.voxelmatters.com/us-navy-depot-delivers-first-flight-certified-metal-3d-printed-parts-to-fleet/",
        used_for="FRC East qualified, built and certified three non-flight-critical metal parts in under 6 months"),
    "nist_polarcube2017": dict(
        title="PolarCube 118.75 GHz corrugated feed horn: printed horn performance (IEEE Antennas and Propagation Magazine 59(2):96-102)",
        org="NIST and University of Colorado Boulder", date="2017-04",
        url="https://doi.org/10.1109/MAP.2017.2655574",
        used_for="AlSi10Mg printed horn: measured gain 20.32 dB against 22.18 dB simulated; roughness Ra 300 to 125 uin after bead blast; no cost or schedule given"),
    "satnews_geo2026": dict(
        title="Commercial geostationary satellite orders rebound to 14 in 2026",
        org="Satnews", date="2026-09-21",
        url="https://satnews.com/2026/09/21/commercial-geostationary-satellite-orders-rebound-to-14-in-2026-driven-by-spectrum-transitions/",
        used_for="commercial GEO orders 6-8 (2024), 10 (2025), 14 (2026 to date); historical norm 15-20 a year"),
    "ads_3dsys_filter": dict(
        title="Airbus Defence and Space teams with 3D Systems to deliver first flight-worthy metal printed RF filter",
        org="ADS Group (member news)", date="2018",
        url="https://www.adsgroup.org.uk/knowledge/industry-member-news/ad-amp-s-teams-with-3d-systems-to-deliver-first-flight-worthy-metal-printed-rf-filter/",
        used_for="a KA-SAT-class satellite 'carries nearly 500 RF filters and more than 600 waveguides'"),
    "pasternack_wr8": dict(
        title="WR-8 waveguide standard gain horn antenna, 25 dBi (PEWAN1024)",
        org="Pasternack (catalog)", date="2026-12-17",
        url="https://www.pasternack.com/wr-8-waveguide-gain-horn-antenna-25dbi-ug-387-mod-round-flange-pewan1024-p.aspx",
        used_for="commercial (not space-qualified) machined W-band horn: $2,310 each in 1-4, in stock"),
    "leech2011": dict(
        title="Multiple flare-angle horn feeds for sub-mm astronomy and cosmic microwave background experiments (A&A 532, A61)",
        org="University of Oxford et al.", date="2011",
        url="https://doi.org/10.1051/0004-6361/201117124",
        used_for="'a typical corrugated horn for wavelengths of around 1 mm will cost between 1000 and 2000 US dollars'"),
    "optisys_lfw2017": dict(
        title="3D metal AM allows 100-to-1 parts reduction for satellite maker Optisys",
        org="Laser Focus World", date="2017",
        url="https://www.laserfocusworld.com/lasers-sources/article/16569481/3d-metal-am-allows-100-to-1-parts-reduction-for-satellite-maker-optisys",
        used_for="Optisys (in West Jordan, UT, in 2017; now Salt Lake City, see optisys_contact): lead time 'from 11 to 2 months', 95% lighter, 100 parts to 1, production cost down 20-25%, non-recurring cost down 75%"),
    "optisys_contact": dict(
        title="Contact Optisys (company contact page)",
        org="Optisys", date="2026-12-18",
        url="https://www.optisys.com/contact",
        used_for="Optisys's location (page read 2026-12-18): Salt Lake City, UT, as thread 4 lists it (DAL PR 626; DAL PR 629, C7). The 2017 article (optisys_lfw2017) gives West Jordan, also in Salt Lake County"),
    "swissto12_ng": dict(
        title="SWISSto12 supplies radio frequency products for Northrop Grumman's GEOStar-3 commercial satellite program",
        org="Satnews", date="2024-05-21",
        url="https://satnews.com/2024/05/21/swissto12-supplies-radio-frequency-products-for-northrop-grummans-geostar-3-commercial-satellite-program/",
        used_for="printed one-piece RF feed chains for a GEO prime, qualified Jan 2024"),
    "esa_waveguide": dict(
        title="Metal 3D-printed waveguides proven for telecom satellites",
        org="ESA", date="2019",
        url="https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Metal_3D-printed_waveguides_proven_for_telecom_satellites",
        used_for="Airbus printed waveguide filter with a 50% cut in mass, passed vibration, vacuum and temperature tests"),
    "edison_p5": dict(
        title="Edison LITERATURE_HIGH answer: AM spares for military aircraft sustainment (market/edison/p5_sustainment.md)",
        org="Edison Scientific, run for this thread", date="2026-12-17",
        url="https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p5_sustainment.md",
        used_for="literature cross-check of DMSMS counts, lead times and qualification routes"),
    "edison_p6": dict(
        title="Edison LITERATURE_HIGH answer: printed RF parts for satellites (market/edison/p6_rfhorns.md)",
        org="Edison Scientific, run for this thread", date="2026-12-17",
        url="https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p6_rfhorns.md",
        used_for="literature cross-check of satellite counts, feeds per satellite and printed RF prices"),
})

P5_COMMON = dict(
    part_id="P5-kickbracket", part_short="F-22 kick bracket",
    part="F-22 cockpit kick-panel bracket, printed titanium replacing a corroding aluminum part (installed at Hill AFB, Dec 2018)",
    market_family="printed metal spare parts for US military aircraft sustainment (obsolete, sole-source or long-lead parts)",
    material="titanium (Ti-6Al-4V class); the original part was aluminum",
    incumbent_supplier_process="LPBF; Lockheed Martin (F-22 maker and product-support lead) did the stress testing; the printer and vendor were not named. Family: depot labs (Ogden ALC's RAPID lab, more than 20 AM machines; Tinker; Navy fleet readiness centers), OEMs (GE printed the F110 sump cover) and bureaus through DLA's competitive buys",
    qual_difficulty_1to5=2,
    qual_route="Air Force structures bulletin EZ-SB-19-01 under MIL-STD-1530D and MIL-HDBK-516C; a low-load secondary bracket is likely 'normal control' (my reading); OEM stress analysis, then in-service monitoring before fleet-wide use",
)

P6_COMMON = dict(
    part_id="P6-horn", part_short="mm-wave feed horn (Al)",
    part="NIST / CU Boulder PolarCube 118.75 GHz corrugated feed horn, printed AlSi10Mg (aperture 13.91 mm)",
    market_family="feed horns for satellites (printed share small but growing); adjacent: waveguides and RF filters",
    material="AlSi10Mg (family also Scalmalloy, AlSi7Mg, Ti-6Al-4V, Invar; conventional: aluminum and electroformed copper)",
    incumbent_supplier_process="Conventional: split-block machining and electroforming (catalog horn makers such as Eravant, Mi-Wave, Pasternack; in-house at satellite primes). Printed: SWISSto12 (feed chains for Northrop Grumman GEOStar-3, Thales Alenia Space, Inmarsat-8), Optisys (Salt Lake City, UT), Airbus with 3D Systems, Maxar (printed waveguide flown 2021)",
    qual_difficulty_1to5=2,
    qual_route="RF performance (gain, pattern, return loss), random vibration, thermal vacuum and thermal cycling (GEVS or ECSS), multipaction (ECSS-E-ST-20-01C) and passive intermodulation for high-power feeds",
)

PART_ROWS += [
    # ------------------------------------------------------------------ P5
    dict(P5_COMMON, counted_short="printed military aircraft spares", scope="market family", customer_type="all (total)", role="total", counts_in_total="",
         example_buyers="Air Force air logistics complexes (Ogden, Oklahoma City, Warner Robins), Navy fleet readiness centers, Army depots, DLA, and the OEMs that support the fleets",
         unit_counted="printed metal spare parts a year for US military aircraft (est.)",
         units_low=1300, units_mid=5000, units_high=20000,
         price_am_usd_low=300, price_am_usd_mid=1500, price_am_usd_high=5000,
         price_conv_usd_low=600, price_conv_usd_mid=3000, price_conv_usd_high=10000,
         lead_am_weeks_low=0.4, lead_am_weeks_high=3, lead_conv_weeks_low=17, lead_conv_weeks_high=121,
         benefit_usd_per_yr_mid=6562500,
         benefit_method=("est.: printing on demand removes the stock held to cover an 18-24 month lead time, stock bought at the conventional price: 5,000 parts a year x 1.75 years x $3,000 x 25% a year carrying cost = $6.56M/yr. "
                         "A qualified corrosion-resistant printable aluminum alloy widens this to aluminum spares that today are either redesigned in titanium (as this bracket was) or wait for a conventional source"),
         evidence="lead times and examples primary (af.mil, DLA, GAO); family volumes and prices estimates",
         status="estimate",
         sources="af_f22_2019;dla_bumpers2024;navair2018;aflcmc_rso;tinker_tf33;gao_26_107890;c5_cover;ez_sb_19_01;frc_east;tepylo2019;ghadge2018;edison_p5",
         method=("units est.: no total is published. Anchors: one DLA buy of 1,300 printed F-15 pylon bumpers (2024) sets the low end; NAVAIR aimed for 1,000 approved AM part numbers (2018); mid assumes about 1,000 metal part numbers bought 5 a year; high 2,000 part numbers x 10. "
                 "Price est.: $300 (a small printed part) to $5,000 for a machined-and-inspected titanium part; conventional est. 2x the printed price for small-lot obsolete parts (the C-5 cover, polymer, was $10,000 against $300). "
                 "Lead: printed 3 days (F-22 bracket) to 21 days (TF33 gasket); conventional 120-136 days (TF33 gasket) to 18-24 months ('many of our parts', AFLCMC); Navy AM-candidate parts took 8-28 months the conventional way (Tepylo 2019), which sets the high end at 121 weeks."),
         notes="The depot-delay problem is large: 73% of aircraft left depot late in FY2024 (GAO). The readiness value of shorter depot flow (60-70 days for complex printed parts, per the 574th AMXS) is not priced here. A five-year simulation put conventional inventory holding costs above $4.5M against about $1M with AM (Ghadge 2018), the mechanism behind the benefit column. The Rapid Sustainment Office was said to have hundreds to low thousands of AM parts by 2023-24 (trade press, via Edison), consistent with the low-to-mid range."),
    dict(P5_COMMON, scope="exact part", customer_type="depots and MRO shops", role="end buyer", counts_in_total=1,
         example_buyers="Ogden Air Logistics Complex, 574th Aircraft Maintenance Squadron (Hill AFB, Utah): F-22 depot maintenance",
         unit_counted="F-22 kick-panel brackets a year",
         units_low=10, units_mid=24, units_high=60,
         price_am_usd_low=500, price_am_usd_mid=1500, price_am_usd_high=3000,
         price_conv_usd_low=300, price_conv_usd_mid=800, price_conv_usd_high=1500,
         lead_am_weeks_low=0.4, lead_am_weeks_high=2,
         evidence="depot throughput and fleet primary; brackets per aircraft and prices estimates", status="estimate",
         sources="af_f22_2019;af_f22_depot",
         method=("est.: 12 F-22s a year through Ogden depot x 1 bracket x 0.8 replacement rate = 10; 24 a year x 1 = 24; 30 x 2 = 60. Fleet of 184 (2025), so the retrofit is 184-368 brackets over one depot cycle (about 2019-2027), "
                 "after which titanium's corrosion resistance cuts demand to occasional spares. Prices est. (not published); the aluminum original is priced lower but its lead time and 80% replacement rate were the problem."),
         notes="The af.mil article gives no price or lead time for the aluminum original and no follow-up confirming fleet-wide use was found."),
    dict(P5_COMMON, scope="market family", customer_type="depots and MRO shops", role="end buyer and maker", counts_in_total=1,
         example_buyers="Ogden ALC (RAPID lab), Oklahoma City ALC (Tinker: TF33, B-52 and F-16 engine parts), Warner Robins ALC, Navy FRC East and others, Army depots",
         unit_counted="printed metal spares a year",
         units_low=1000, units_mid=3976, units_high=15000,
         evidence="examples primary; volume estimate", status="estimate",
         sources="tinker_tf33;frc_east;navair2018",
         method="est.: most of the family total; depots print in their own labs or buy through DLA"),
    dict(P5_COMMON, scope="market family", customer_type="defense primes", role="end buyer and maker (fleet support)", counts_in_total=1,
         example_buyers="Lockheed Martin (F-22 and F-35 sustainment), Boeing (F-15, KC-46), GE Aerospace (F110 sump cover), Pratt & Whitney, Northrop Grumman",
         unit_counted="printed spares supplied under OEM support contracts a year",
         units_low=290, units_mid=1000, units_high=4940,
         evidence="examples primary; volume estimate", status="estimate",
         sources="af_f22_2019;edison_p5",
         method="est.: about a fifth to a quarter of the family total"),
    dict(P5_COMMON, scope="market family", customer_type="AM service bureaus", role="maker for others (subset; not added)", counts_in_total=0,
         example_buyers="bureaus winning DLA competitive buys (first award: 1,300 F-15 pylon bumpers, 2024); Navy submarine industrial base suppliers",
         unit_counted="printed spares made for depots and DLA a year (share of the rows above)",
         units_low=1300, units_mid=2000, units_high=8000,
         evidence="trade press; estimate", status="estimate",
         sources="dla_bumpers2024",
         method="est.: 40% of the family bought from outside printers (low end: the one DLA award)"),
    # ------------------------------------------------------------------ P6
    dict(P6_COMMON, counted_short="satellite feed horns, any route", scope="market family", customer_type="all (total)", role="total", counts_in_total="",
         example_buyers="GEO and smallsat makers, satellite operators through their primes, agencies and university missions",
         unit_counted="feed horns built a year for satellites, any route (Starlink-type phased arrays excluded)",
         units_low=1170, units_mid=2440, units_high=4880,
         price_am_usd_low=1000, price_am_usd_mid=4000, price_am_usd_high=10000,
         price_conv_usd_low=1500, price_conv_usd_mid=6000, price_conv_usd_high=20000,
         lead_am_weeks_low=2, lead_am_weeks_high=9, lead_conv_weeks_low=4, lead_conv_weeks_high=48,
         benefit_usd_per_yr_mid=878400,
         benefit_method=("est., two parts: (1) conversion: a qualified printed aluminum route moves 10% of horns a year from machined or electroformed to printed, 0.10 x 2,440 x ($6,000 - $4,000) = $0.49M/yr; "
                         "(2) alloy: a printable aluminum alloy with higher conductivity and finer corrugations saves plating, finishing and scrap worth 20% of the printed price on the 20% of horns printed today, 0.20 x 488 x $4,000 = $0.39M/yr; total $0.88M/yr"),
         evidence="satellite counts primary (BryceTech, Satnews); feeds per satellite from published beam counts; prices from a catalog and a 2011 paper, flight prices estimates",
         status="estimate",
         sources="bryce_smallsats2026;satnews_geo2026;ads_3dsys_filter;pasternack_wr8;leech2011;optisys_lfw2017;optisys_contact;swissto12_ng;esa_waveguide;nist_polarcube2017;lm_d5_2016;edison_p6",
         method=("units est.: GEO multibeam satellites x feeds (one per beam; ViaSat-1 72, KA-SAT about 82) + non-megaconstellation smallsats x horns: low 10 x 70 + 940 x 0.5 = 1,170; mid 15 x 100 + 940 x 1 = 2,440; high 20 x 150 + 940 x 2 = 4,880. "
                 "940 = 4,466 smallsats in 2025 x 21% outside broadband megaconstellations. "
                 "Price: a commercial machined W-band horn lists at $2,310 (Pasternack, 2026) and a ~1 mm corrugated horn costs $1,000-2,000 (2011); space-qualified feeds with plating, CT and RF data est. 3-10x more. Printed est. $1K-10K flight-grade (prototype $300-1,500). "
                 "Lead: printed 2 months for a complex antenna assembly against 11 months conventional (Optisys); catalog horns ship from stock (low end 4 weeks for a custom order, est.)."),
         notes="Waveguides and RF filters are a larger adjacent family (see the non-added row): a KA-SAT-class satellite carries about 500 filters and 600 waveguides. Alternate Trident II D5 backshell (aluminum, flown 2016, built in half the time) has no public volume or price, so it would not improve this row."),
    dict(P6_COMMON, scope="exact part class", customer_type="government and university test programs", role="end buyer", counts_in_total=1,
         example_buyers="NIST and CU Boulder (PolarCube), NASA and university cubesat radiometer teams, ESA technology programs",
         unit_counted="mm-wave horns for cubesat radiometers a year",
         units_low=1, units_mid=5, units_high=20,
         price_am_usd_low=300, price_am_usd_mid=1000, price_am_usd_high=5000,
         price_conv_usd_low=1000, price_conv_usd_mid=2300, price_conv_usd_high=10000,
         evidence="the part's paper (no cost given); estimate", status="estimate",
         sources="nist_polarcube2017;pasternack_wr8;leech2011",
         method="est.: a few cubesat mm-wave radiometer missions a year, 1-4 horns each; prices from the catalog W-band horn ($2,310) and the 2011 corrugated-horn cost ($1,000-2,000)"),
    dict(P6_COMMON, scope="market family", customer_type="satellite makers", role="end buyer", counts_in_total=1,
         example_buyers="GEO and large-satellite primes: Airbus, Thales Alenia Space, Northrop Grumman, Maxar (now Lanteris), Lockheed Martin, Boeing, MDA; operators Viasat/Inmarsat, Intelsat, SES, Eutelsat",
         unit_counted="feed horns for GEO multibeam and large satellites a year",
         units_low=700, units_mid=1500, units_high=3000,
         evidence="order counts primary; feeds per satellite from beam counts", status="estimate",
         sources="satnews_geo2026;swissto12_ng;esa_waveguide",
         method="est.: 10-20 commercial GEO satellites a year x 70-150 feeds"),
    dict(P6_COMMON, scope="market family", customer_type="startups", role="end buyer", counts_in_total=1,
         example_buyers="smallsat and SAR/EO startups and their RF suppliers (Fleet Space, Kepler, Capella-class SAR, Earth-observation constellations); Optisys and SWISSto12 sell to them",
         unit_counted="horns for non-megaconstellation smallsats a year",
         units_low=469, units_mid=935, units_high=1860,
         evidence="BryceTech counts; horns per satellite estimate", status="estimate",
         sources="bryce_smallsats2026;optisys_lfw2017",
         method="est.: 940 smallsats a year outside the broadband megaconstellations x 0.5, 1 or 2 horns (470, 940, 1,880), less the government and university row (1, 5, 20)"),
    dict(P6_COMMON, scope="adjacent family", customer_type="satellite makers", role="adjacent family (waveguides and filters; not added)", counts_in_total=0,
         example_buyers="the same GEO and smallsat makers; printed by SWISSto12, Airbus with 3D Systems, Thales Alenia Space, Maxar",
         unit_counted="waveguide and RF-filter parts a year (adjacent family, same process)",
         units_low=3000, units_mid=9000, units_high=18000,
         evidence="per-satellite counts from one release; estimate", status="estimate",
         sources="ads_3dsys_filter;esa_waveguide",
         method="est.: a KA-SAT-class satellite carries about 500 filters and 600 waveguides; 10-20 GEO satellites a year at a few hundred printable parts each, plus smallsats"),
    dict(P6_COMMON, scope="market family", customer_type="AM service bureaus", role="maker for others (subset; not added)", counts_in_total=0,
         example_buyers="SWISSto12, Optisys (Salt Lake City, UT), 3D Systems, Sintavia and other aluminum LPBF bureaus",
         unit_counted="printed horns made for satellite makers a year (share of the rows above)",
         units_low=120, units_mid=480, units_high=1500,
         evidence="estimate", status="estimate",
         sources="swissto12_ng;optisys_lfw2017;optisys_contact",
         method="est.: printed share of horns 10-30% (0.2 x 2,400 = 480)"),
]
