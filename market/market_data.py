"""Typed-in numbers and their sources for market/part_volumes.csv (issue 570).

Each source key is cited in the rows that use it. "est." in a method marks an estimate; the
arithmetic is written out in the method text or computed in build_part_volumes.py.
"""

SOURCES = {
    "benedict2022": dict(
        title="The strategy for American leadership in high-consequence additive manufacturing (NIST AMS 600-10)",
        org="NIST", date="2022", url="https://doi.org/10.6028/NIST.AMS.600-10",
        used_for="cited in the README's method section: AM had 'not resulted in faster or cheaper qualification of AM' at that time (via Edison qual_value, pages 11-13)"),
    "obrien2019": dict(
        title="Development and qualification of additively manufactured parts for space (Optical Engineering 58, 2019)",
        org="Aerojet Rocketdyne and co-authors", date="2019", url="https://doi.org/10.1117/1.OE.58.1.010801",
        used_for="cited in the README's method section: Defense Production Act Title III program: $11.75M, shared equally by government and industry, to qualify IN718, AlSi10Mg and Cu-Cr LPBF for AR1, RS-25E and RL10C parts; RL10C gearbox housing production time cut 90% (via Edison qual_value)"),
    "navrotsky2025": dict(
        title="Gas turbines performance improvement enabled by additive manufacturing (E3S Web of Conferences 663, 2025)",
        org="V. Navrotsky (Siemens Energy)", date="2025", url="https://doi.org/10.1051/e3sconf/202566301011",
        used_for="Siemens Energy AM component field experience above 1.7 million operating hours by 2025; SGT-700 printed IN939 vanes reached 30,000 h (via Edison nonaero)"),
    "jin2025": dict(
        title="Research and applications of additive manufacturing in oil and gas extraction and gathering engineering (Materials 18, 2025)",
        org="Jin et al.", date="2025", url="https://doi.org/10.3390/ma18143353",
        used_for="2021 WAAM water bushing on the Elgin-Franklin field: 1.2 m, 220 kg, more than 150 qualification tests (via Edison nonaero)"),
    "wang2024_al": dict(
        title="A review on traditional processes and laser powder bed fusion of aluminum alloy microstructures, mechanical properties, costs, and applications (Materials 17, 2024)",
        org="Wang et al.", date="2024", url="https://doi.org/10.3390/ma17112553",
        used_for="LPBF aluminum costs 2-120 times conventional manufacturing, depending on complexity (via Edison nonaero)"),
    "ganesh2021": dict(
        title="Design, optimization and validation of conformal cooling technique for additively manufactured mold insert (J. Phys.: Conf. Ser. 2070, 2021)",
        org="Ganesh et al.", date="2021", url="https://doi.org/10.1088/1742-6596/2070/1/012225",
        used_for="literature values of 25-35% cycle-time reduction for conformal-cooled injection molds (via Edison nonaero)"),
    "asnafi2021": dict(
        title="Application of laser-based powder bed fusion for direct metal tooling (Metals 11, 2021)",
        org="N. Asnafi", date="2021", url="https://doi.org/10.3390/met11030458",
        used_for="two printed maraging-steel die-casting inserts failed after 4,000 and 8,000 shots (corrosion fatigue, stress-corrosion cracking) (via Edison nonaero)"),
    # ---- market size and non-aerospace context ----
    "wohlers2026": dict(
        title="Wohlers Report 2026 (press coverage: AM sector revenue reaches $24.2bn as growth shifts to services)",
        org="Wohlers Associates / ASTM International; summarized by 3D Printing Industry and TCT", date="2026-02",
        url="https://3dprintingindustry.com/news/am-sector-revenue-reaches-24-2bn-as-growth-shifts-from-machines-to-services-249373/",
        used_for="2025 AM industry revenue $24.2B (+10.9%), services $11.7B, printers $6.2B, materials about $4.9B"),
    "ampower2025": dict(
        title="AMPOWER Report 2025 launched",
        org="AMPOWER; summarized by 3D Printing Industry", date="2025",
        url="https://3dprintingindustry.com/news/2025-ampower-report-launched-exclusive-insights-and-discount-code-237388/",
        used_for="industrial AM market EUR 10.72B (2024), 13% CAGR to 2029; metal AM market fell 2.9% in 2024"),
    "gev_netl2024": dict(
        title="GE Vernova, Advanced Manufacturing Works overview (NETL FECM 2024 meeting)",
        org="GE Vernova / NETL", date="2024",
        url="https://netl.doe.gov/sites/default/files/netl-file/24FECM_SC_Johnson.pdf",
        used_for="Greenville additive: more than 25,000 gas-turbine parts shipped (cumulative)"),
    "lfw_gt": dict(
        title="Status of additive manufacturing for gas turbine components",
        org="Laser Focus World / Industrial Laser Solutions", date="2020",
        url="https://www.laserfocusworld.com/industrial-laser-solutions/article/14221303/status-of-additive-manufacturing-for-gas-turbine-components",
        used_for="Siemens: more than 2,000 burners repaired by AM since 2013; burner-tip repair lead time cut 90%"),
    "bh_amtc2025": dict(
        title="Advance Manufacturing Technology Center (flyer)",
        org="Baker Hughes", date="2025",
        url="https://dam.bakerhughes.com/m/353bb48e1d7c7ab3/original/Advance-Manufacturing-Technology-Center-flyr.pdf",
        used_for="over 1,500 approved AM parts and more than 150,000 components made; API 20S certificates of compliance"),
    "bh_pothead": dict(
        title="Baker Hughes additive manufacturing case studies (potheads; lower-completion debris barrier)",
        org="Baker Hughes", date="2023-2025",
        url="https://www.bakerhughes.com/additive-manufacturing/case-study/debris-barrier",
        used_for="pothead lead time from 16+ weeks to under 6 weeks, more than 650 delivered; debris barrier 15+ weeks to 4 weeks"),
    "tamu_semi2024": dict(
        title="Technology in 3D: how additive manufacturing benefits semiconductors",
        org="Texas A&M Engineering", date="2024-11",
        url="https://engineering.tamu.edu/news/2024/11/technology-in-3d-how-additive-manufacturing-benefits-semiconductors.html",
        used_for="AM used in semiconductor equipment by ASML, Applied Materials, Lam Research and Nikon"),
    "3dsys_semi": dict(
        title="Semiconductor gas conveyance and mixing (application page)",
        org="3D Systems", date="2024",
        url="https://www.3dsystems.com/semiconductor/gas-conveyance-mixing",
        used_for="vendor claim: printed manifolds replace 20+ part assemblies with one part, shorter lead time"),
    "addup_cups": dict(
        title="Acetabular hip cup implant (application page)",
        org="AddUp", date="2025",
        url="https://addupsolutions.com/applications/acetabular-hip-cup-implant/",
        used_for="vendor claim: up to 43,085 Ti-6Al-4V ELI cups a year per FormUp 350 (4 lasers, 60 um), about twice EBM"),
    "stryker_trident": dict(
        title="Stryker launches next generation Trident II acetabular system",
        org="Stryker", date="2018",
        url="https://stryker.com/us/en/about/news/2018/stryker-launches-next-generation-trident--ii-acetabular-system.html",
        used_for="Tritanium (printed) cup: FDA clearance Oct 2016, limited release 2017, full launch 2018"),
    "sauber_am": dict(
        title="Additive Industries and Sauber F1 Team extend technology partnership for metal 3D printing",
        org="3DPrint.com", date="2021",
        url="https://3dprint.com/227804/additive-industries-and-sauber-f1-team-extend-technology-partnership-for-metal-3d-printing/",
        used_for="143 metal printed parts on the 2020 car, 304 on the 2021 car; about 1,000 metal AM parts a month (700 AlSi10Mg, 300 Ti64) incl. wind-tunnel and third-party work"),
    "voestalpine_cc": dict(
        title="Case study: conformal cooling for a medical container mold",
        org="voestalpine High Performance Metals", date="2020",
        url="https://voestalpine.com/highperformancemetals/app/uploads/sites/63/2020/01/voestalpine_case-study-medical-container.pdf",
        used_for="tool costs of about $28K to $146K per mold depending on volume; 25.6% shorter cycle with conformal cooling"),
    # ---- qualification cost and value anchors ----
    "brice2011": dict(
        title="Unintended consequences: how qualification constrains innovation (NTRS 20110013659)",
        org="NASA Langley Research Center", date="2011",
        url="https://ntrs.nasa.gov/citations/20110013659",
        used_for="cited in the README's method section: A-basis tensile values need at least 897 tests; qualifying a new material can exceed millions of dollars and take 5 to 15 years"),
    "nist_m54": dict(
        title="Materials innovation case study: QuesTek's Ferrium M54 steel for hook shank application",
        org="NIST (Materials Genome Initiative)", date="2016",
        url="https://www.nist.gov/document/materialsinnovationcasestudyquestek090616pdf",
        used_for="cited in the README's method section: computationally designed alloy commercialized in 4 years, formally qualified (MMPDS A/B basis) 3 years later; Navy estimated $3M savings on T-45 hook shanks"),
    "gradl2026_amrl": dict(
        title="Framework for additive manufacturing material readiness levels in aerospace applications (NTRS 20260003255)",
        org="NASA Marshall Space Flight Center and Glenn Research Center", date="2026-04-13",
        url="https://ntrs.nasa.gov/citations/20260003255",
        used_for="cited in the README's method section: AM in rocket engines: lead times cut 2-10x, cost cut by more than 50%; GRCop-42 timeline from 1987 alloy to 2020s production use; 115 'shall' statements in NASA-STD-6030 and 31 in 6033"),
    "peralta2016": dict(
        title="Towards rapid qualification of powder-bed laser additively manufactured parts (Integrating Materials and Manufacturing Innovation 5, 2016)",
        org="Honeywell Aerospace et al., DARPA Open Manufacturing program", date="2016",
        url="https://doi.org/10.1186/s40192-016-0052-5",
        used_for="goal of 'reducing the overall qualification process time by 40 % and qualification process cost by 20 %' (abstract); used as the faster-qualification cuts"),
    "thread3_qual": dict(
        title="How each part gets qualified: tests, specimen counts, standards, cost and time (DAL issue 572, final PR 590), qualification/summary.csv",
        org="vertical-cloud-lab/digital-alloy-lab, thread 3 of issue 568", date="2026-12-18",
        url="https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/summary.csv",
        used_for="per-part conventional qualification cost (sum of test rows) and calendar time (critical path), low and high; snapshot of the final matrix at commit 0270678, where P3's engine-level tests are left to the engine program, as P1's are (replaces a92010e, DAL PR 629 C10, which had replaced PR 585's superseded draft at 32523ee8, C1)"),
    "laureijs2017": dict(
        title="Metal additive manufacturing: cost competitive beyond low volumes (J. Manuf. Sci. Eng. 139:081010)",
        org="Carnegie Mellon University", date="2017",
        url="https://doi.org/10.1115/1.4035420",
        used_for="process-based cost model of a Ti-6Al-4V engine bracket: about $400 forged vs about $3,200 printed at 1,000 a year (via Edison p4 answer); Ti billet $50-70/kg, LPBF Ti powder $200-900/kg"),
    "edison_p4": dict(
        title="Edison LITERATURE_HIGH answer: AM titanium brackets for commercial airframes (market/edison/p4_airframebracket.md)",
        org="Edison Scientific, run for this thread", date="2026-12-17",
        url="https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-570-20261217-2131/market/edison/p4_airframebracket.md",
        used_for="buy-to-fly ratios (8:1 average, 15-20:1 plate-machined brackets); part-machine qualification about $500K and 6+ months (Pal and Mehta 2026, journal not identified); Boeing's 4 Norsk parts per 787 and $2-3M claimed saving per aircraft"),
    "spacex_rideshare": dict(
        title="SpaceX rideshare pricing (rideshare page; 2026 pricing coverage)",
        org="SpaceX; New Space Economy", date="2025-2026",
        url="https://newspaceeconomy.ca/2026/02/27/spacex-rideshare-pricing-as-of-february-2026-what-it-costs-whats-included-and-how-buyers-budget-a-mission/",
        used_for="SSO rideshare $6,000/kg (SpaceX page) to $7,000/kg (2026 missions); used as the value of a kilogram on orbit"),
    "arxiv_weight": dict(
        title="Techno-economic analysis of light isotope-enriched elements for lightweighting applications (arXiv 2605.24474)",
        org="arXiv preprint", date="2026",
        url="https://arxiv.org/pdf/2605.24474",
        used_for="checked and set aside: its rate of about $235 per kg per year implies about 7,400 flight hours a year at the FAA factor it quotes (0.0061 gal/h per lb at $2.35/gal = $0.0316/h per kg), and its $13,200 per kg over 30 years, discounted, does not follow from that rate; P4 uses Laureijs 2017 instead"),
}

NONAERO = [
    dict(sector="Energy: industrial gas turbines",
         customer_types="turbine OEMs (in-house and through service agreements); utilities and IPPs via OEM service; independent MRO shops",
         example_buyers="Siemens Energy, GE Vernova, Mitsubishi Power, Ansaldo Energia, Baker Hughes (aeroderivatives); repair shops",
         typical_parts="burner tips and heads, swirlers and premixers, fuel nozzles, vanes, heat shields; AM repair of burner tips",
         alloys="Hastelloy X, IN625, IN718, IN939, Haynes 282, CM247",
         units_per_yr_note="GE Vernova Greenville: more than 25,000 AM gas-turbine parts shipped (cumulative to 2024); Siemens: more than 2,000 burners AM-repaired 2013-2020 (about 300/yr, est. = 2,000 / 7 yr); Siemens Energy printed parts above 1.7 million operating hours by 2025",
         price_note="not published; est. $5K-$50K per burner-class part (same order as an LEAP-class fuel nozzle assembly, larger and fewer)",
         conventional_route_note="cast, machined and brazed assemblies; Siemens reports 90% shorter lead time for burner-tip repair, 40-85% for burners",
         qualification="OEM engineering approval plus field validation (fleet leaders past 30,000 h); no FAA, but long creep and oxidation testing",
         evidence="primary (OEM presentation) and trade press; prices are estimates",
         sources="gev_netl2024;lfw_gt;navrotsky2025"),
    dict(sector="Oil and gas",
         customer_types="oilfield service companies; operators (spares on demand); pump and valve OEMs",
         example_buyers="Baker Hughes, SLB, Halliburton; Shell, Equinor, ExxonMobil, Petrobras",
         typical_parts="pump impellers, potheads, sand-control and debris barriers, downhole tool parts, burner nozzles, obsolete spares",
         alloys="316L, 17-4PH, 15-5PH, IN625, IN718, CoCr, Ti-6Al-4V, maraging steel",
         units_per_yr_note="Baker Hughes AMTC: over 1,500 approved parts and more than 150,000 components made (cumulative); one pothead part number alone: more than 650 delivered",
         price_note="not published; est. $500-$20K per part, set by the cost of downtime rather than the part",
         conventional_route_note="castings and machined parts; lead times 15-16+ weeks cut to 4-6 weeks (Baker Hughes cases)",
         qualification="API Standard 20S (AM metallic parts), DNV-ST-B203, operator approval; moderate to high (a 220 kg printed water bushing passed more than 150 tests in 2021)",
         evidence="primary (Baker Hughes)",
         sources="bh_amtc2025;bh_pothead;jin2025"),
    dict(sector="Semiconductor equipment",
         customer_types="wafer-fab equipment OEMs and their contract manufacturers; fabs for spares",
         example_buyers="Applied Materials, Lam Research, ASML, Tokyo Electron, KLA, Nikon; contract makers such as Ichor and UCT",
         typical_parts="gas delivery manifolds and mixers, showerheads, cooling plates, wafer-handling end effectors, vacuum chamber parts",
         alloys="316L, AlSi10Mg and 6061-class aluminum, Ti-6Al-4V, Invar, copper",
         units_per_yr_note="no public counts; est. thousands of part numbers, tens of thousands of parts a year across the industry",
         price_note="not published; est. $1K-$20K per manifold-class part; printed aluminum costs 2-120 times conventional, depending on complexity (2024 review)",
         conventional_route_note="machined, welded and brazed multi-part manifolds (vendor: 20+ parts to 1); weeks instead of months",
         qualification="copy-exact customer qualification, cleanliness, outgassing and surface finish for gas systems (SEMI F19/F20 class); moderate to hard",
         evidence="trade and vendor sources only; volumes and prices are estimates",
         sources="tamu_semi2024;3dsys_semi;wang2024_al"),
    dict(sector="Medical implants",
         customer_types="orthopedic and spine OEMs (buy printers or contract makers); hospitals buy the implants",
         example_buyers="Stryker, Zimmer Biomet, J&J DePuy Synthes, Smith+Nephew, Lima/Enovis, Medacta, Globus Medical; contract makers such as Lincotek and Tecomet",
         typical_parts="porous acetabular cups, tibial baseplates, spinal interbody cages, patient-specific implants",
         alloys="Ti-6Al-4V ELI (ASTM F3001), CP titanium, CoCr",
         units_per_yr_note="the largest serial metal AM application by count; one LPBF machine can make up to about 43,000 cups a year (vendor); est. several hundred thousand implants a year worldwide",
         price_note="implant prices are paywalled (Orthopedic Network News); est. $1K-$5K per component to the hospital",
         conventional_route_note="forged or machined shells with sprayed or sintered porous coatings",
         qualification="FDA 510(k) (Stryker's printed Trident II Tritanium cup cleared Oct 2016), ISO 13485, ASTM F3001; hard but routine",
         evidence="OEM and vendor sources; volume and price are estimates",
         sources="addup_cups;stryker_trident"),
    dict(sector="Motorsport",
         customer_types="F1 teams and power-unit makers; hypercar and OEM performance divisions; service bureaus",
         example_buyers="F1 teams (Sauber, McLaren, Ferrari, Red Bull with Ford), Ferrari, Bugatti",
         typical_parts="hydraulic manifolds, brackets, uprights, exhaust and heat-exchanger parts, pistons, wind-tunnel parts",
         alloys="Ti-6Al-4V, AlSi10Mg, Scalmalloy, IN718 and IN625, CuCrZr",
         units_per_yr_note="Sauber: about 1,000 metal AM parts a month (700 AlSi10Mg, 300 Ti64) incl. wind-tunnel and third-party work; 304 printed parts on its 2021 car",
         price_note="not published; est. $200-$5K per part; F1 spending sits under a budget cap",
         conventional_route_note="5-axis machined billet; printed parts in days rather than weeks",
         qualification="in-house testing, short lives; low to moderate",
         evidence="trade press; prices are estimates",
         sources="sauber_am"),
    dict(sector="Tooling (conformal-cooled inserts)",
         customer_types="injection molders and mold makers; die casters; automotive and medical packaging OEMs",
         example_buyers="mold makers and molders worldwide; die-casting suppliers to automotive OEMs",
         typical_parts="mold cores and inserts with conformal cooling, die-casting inserts",
         alloys="maraging steel 1.2709, H13, 420 stainless, CuCrZr",
         units_per_yr_note="no public counts; est. thousands of inserts a year",
         price_note="voestalpine case: whole-tool costs of about $28K-$146K depending on volume; printed inserts est. $5K-$30K each",
         conventional_route_note="machined inserts with drilled cooling; printed inserts cut cycle time 15-35% (25.6% in the voestalpine case; 25-35% in the literature)",
         qualification="mold trials and customer approval (PPAP in automotive); low to moderate (printed die-casting inserts have cracked after 4,000-8,000 shots)",
         evidence="vendor case studies; insert prices are estimates",
         sources="voestalpine_cc;ganesh2021;asnafi2021"),
    dict(sector="Market size (all sectors)",
         customer_types="all",
         example_buyers="",
         typical_parts="",
         alloys="",
         units_per_yr_note="Wohlers 2026: $24.2B AM industry in 2025 (+10.9%), of which services $11.7B, printers $6.2B, materials about $4.9B. AMPOWER 2025: industrial AM EUR 10.72B in 2024, metal AM down 2.9% that year",
         price_note="",
         conventional_route_note="",
         qualification="",
         evidence="industry reports (summaries; full reports are paid)",
         sources="wohlers2026;ampower2025"),
]

ROWS = []


def load(sources, rows, nonaero):
    from parts_data import PART_SOURCES, PART_ROWS  # noqa: E402
    sources.update(SOURCES)
    sources.update(PART_SOURCES)
    rows.extend(PART_ROWS)
    nonaero.extend(NONAERO)
