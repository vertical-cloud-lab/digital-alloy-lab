"""Typed-in numbers and sources behind market/cross-field/part_volumes.csv (issue 636; wave from issue 569).

Edit the numbers here, then run build_part_volumes.py. Every row cites source keys from SOURCES; numbers marked
"est." in a row's method are estimates with their arithmetic, not quotes. Column meanings are the same as the
aerospace wave's market/part_volumes.csv (issue 570, PR 591).
"""

# Commits read on the field and synthesis branches (read only, never merged):
#   energy PR 618 @74b8cb1, medical implants PR 600 @d9554d5, nuclear fission PR 589 @d9014e4,
#   cross-field synthesis PR 630 @91b692d (ANCHORS_NEXT.md, anchors/anchor_inputs.csv).
GH = "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob"
EDISON_SHA = "1737396f"  # the commit that added this thread's Edison answers (edison/)
EDISON_R2_SHA = "3505c48a"  # the commit that added the two round-2 answers

SOURCES = {
    # --- this repo: field threads and synthesis -------------------------------------------------------------------
    "anchors_next": dict(title="Anchors for the next wave: six parts from seven fields (ANCHORS_NEXT.md)", org="DAL issue 569, PR 630",
                         date="2026-12-18", url=f"{GH}/91b692d/reference-parts/cross-field/ANCHORS_NEXT.md",
                         used_for="the six parts, their stand-ins and the market gaps this thread closes"),
    "anchor_inputs": dict(title="anchors/anchor_inputs.csv", org="DAL issue 569, PR 630", date="2026-12-18",
                          url=f"{GH}/91b692d/reference-parts/cross-field/anchors/anchor_inputs.csv",
                          used_for="starting units, prices, leverage, qualification difficulty and Intermountain West buyers per part"),
    "energy_anchors": dict(title="Three candidate anchor parts (energy), ANCHORS.md", org="DAL issue 578, PR 618", date="2026-12-18",
                           url=f"{GH}/74b8cb1/reference-parts/energy/ANCHORS.md",
                           used_for="E1 and E2: SGT-800 burner counts, customer types, per-segment vane prices (est.), printed-vane field hours"),
    "implants_anchors": dict(title="Three candidate anchor parts: medical implants, ANCHORS.md", org="DAL issue 579, PR 600", date="2026-12-18",
                             url=f"{GH}/d9554d5/reference-parts/medical-implants/ANCHORS.md",
                             used_for="I1 and I3: US spinal fusion stays, metal share, cage and patient-specific price estimates, HDE cap"),
    "fission_anchors": dict(title="Three candidate anchor parts: nuclear fission, ANCHORS.md", org="DAL issue 576, PR 589", date="2026-12-17",
                            url=f"{GH}/d9014e4/reference-parts/nuclear-fission/ANCHORS.md",
                            used_for="N1 and N2: worldwide assembly count, nozzle price estimate, HFIR rabbits, NSUF award size, AMBN status"),
    "imp_catalog": dict(title="reference-parts/medical-implants/catalog.csv (122 printed cage products)", org="DAL issue 579, PR 600",
                        date="2026-12-18", url=f"{GH}/d9554d5/reference-parts/medical-implants/catalog.csv",
                        used_for="the cage products counted by 510(k) holder and state in data/i1_cage_510k.csv"),
    "thread2_e2_vane": dict(title="Row-1 turbine vane, 501F class (SGT6-5000F): reconstruction (RECONSTRUCTION.md)",
                            org="DAL issue 637, PR 641 (thread 2)", date="2026-12-23",
                            url=f"{GH}/95775af/assemblies/cross-field/vane/psm-gtop7-abd900-am-row1-vane/RECONSTRUCTION.md",
                            used_for="E2's stand-in: PSM's 501F-class row-1 vane rebuilt to grade C (166 mm span, 247 mm chord, "
                                     "838.5 cm3), too big for FT-1 even as a full-size slice, so its FT-1 print is a trailing-edge coupon"),
    "synthesis_checks": dict(title="Consistency check across the five threads (CONSISTENCY.md, checks C2, C3 and C6)",
                             org="DAL issue 569, PR 645", date="2026-12-23",
                             url=f"{GH}/fbbf961/market/cross-field/synthesis/CONSISTENCY.md",
                             used_for="the stand-in labels' FT-1 wording (FT-1 prints AlSi10Mg and 316L, so the other alloys' parts "
                                      "go to a partner machine) and the I1 regional count by each company's current site"),
    # --- E1 and E2: gas turbines ----------------------------------------------------------------------------------
    "lund_sgt800": dict(title="Measurements and LES of a SGT-800 burner in a combustion rig", org="Lund University", date="2015",
                        url="https://portal.research.lu.se/en/publications/measurements-and-les-of-a-sgt-800-burner-in-a-combustion-rig/",
                        used_for="the SGT-800 has 30 DLE burners in its annular combustor (via energy_anchors)"),
    "powermag_sgt800": dict(title="Gas turbines meet surging demand with mid-size builds and plant upgrades", org="POWER (partner content)",
                            date="2025", url="https://www.powermag.com/partner-content/gas-turbines-meet-surging-demand-with-mid-size-builds-and-plant-upgrades/",
                            used_for="more than 620 SGT-800 installations (via energy_anchors)"),
    "mhi_m501j": dict(title="M501J Series (product page)", org="Mitsubishi Power", date="2026",
                      url="https://power.mhi.com/products/gasturbines/lineup/m501j",
                      used_for="M501J and M501JAC: 16 combustor cans per unit"),
    "mhi_ipp": dict(title="IPP Renewed (reference page)", org="Mitsubishi Power", date="2023",
                    url="https://power.mhi.com/regions/amer/references/IPP-Renewed",
                    used_for="two M501JAC units at Delta, Utah (840 MW), 30 % hydrogen at start, 100 % by 2045"),
    "eia_h2_2024": dict(title="U.S. electric power sector explores hydrogen cofiring at natural gas-fired plants (Today in Energy)",
                        org="US Energy Information Administration", date="2024-09-12",
                        url="https://www.eia.gov/todayinenergy/detail.php?id=63084",
                        used_for="the ten US plants with hydrogen cofiring plans, construction or tests, with blend fractions"),
    "ge_magnolia": dict(title="Kindle Energy awards 7HA.03 combined cycle plant equipment order to GE for Magnolia", org="GE Vernova",
                        date="2022", url="https://www.gevernova.com/news/press-releases/kindle-energy-awards-7ha03-combined-cycle-plant-equipment-order-to-ge-for-magnolia",
                        used_for="Magnolia (Louisiana): one GE 7HA.03, able to burn up to 50 % hydrogen"),
    "pgj_magnolia": dict(title="Blackstone brings 694 MW Magnolia gas plant online in Louisiana", org="Pipeline & Gas Journal", date="2026-02",
                         url="https://pgjonline.com/news/2026/february/blackstone-brings-694-mw-magnolia-gas-plant-online-in-louisiana",
                         used_for="Magnolia in commercial operation in February 2026"),
    "ge_longridge": dict(title="Long Ridge Energy (case study)", org="GE Vernova", date="2022",
                         url="https://www.ge.com/gas-power/resources/case-studies/long-ridge-energy",
                         used_for="Long Ridge (Ohio): one GE 7HA.02, 5 % hydrogen test in March 2022"),
    "ge_debary": dict(title="Supporting Duke Energy's hydrogen transition (case study)", org="GE Vernova", date="2024",
                      url="https://www.gevernova.com/gas-power/resources/case-studies/supporting-duke-energy-hydrogen-transition",
                      used_for="DeBary (Florida): a GE 7E upgraded to burn up to 100 % hydrogen (a retrofit)"),
    "turbomag_2024": dict(title="Gas turbine market report: 2024 posts highest units, MWs in 22 years", org="Turbomachinery Magazine (Dora Partners, McCoy data)",
                          date="2025", url="https://www.turbomachinerymag.com/view/gas-turbine-market-report-2024-posts-highest-units-mws-in-22-years",
                          used_for="nearly 500 gas-turbine units and almost 60 GW ordered worldwide in 2024"),
    "spglobal_2025": dict(title="Global gas turbine demand enters new growth cycle", org="S&P Global Commodity Insights (with McCoy Power Reports)",
                          date="2025-08", url="https://www.spglobal.com/energy/en/news-research/blog/electric-power/082526-global-gas-turbine-demand-enters-new-growth-cycle",
                          used_for="global gas-turbine orders above 100 GW in 2025; US heavy-duty orders 51 GW"),
    "siemens_fy2025": dict(title="Siemens Energy fulfills all commitments and increases mid-term outlook (FY2025 results)", org="Siemens Energy",
                           date="2025-11", url="https://www.siemens-energy.com/global/en/home/press-releases/siemens-energy-fulfills-all-commitments---and-increases-mid-term.html",
                           used_for="194 gas turbines sold in FY2025 (100 in FY2024, per the Q4 call)"),
    "utilitydive_siemens": dict(title="Elevated demand for gas turbines could persist through 2035: Siemens Energy", org="Utility Dive", date="2025",
                                url="https://www.utilitydive.com/news/elevated-demand-for-gas-turbines-could-persist-through-2035-siemens-energy/874839/",
                                used_for="Siemens Energy capacity: about 35 large and 80 medium gas turbines a year, adding 15 and 20"),
    "gev_q4_2025": dict(title="GE Vernova Q4 gas turbine orders surge 74%", org="Utility Dive via Yahoo Finance", date="2026-01",
                        url="https://finance.yahoo.com/news/ge-vernova-q4-gas-turbine-104353017.html",
                        used_for="GE Vernova Q4 2025 orders: 41 heavy-duty and 18 aeroderivative gas turbines; 20 GW a year of output by mid-2026"),
    "gev_ar2025": dict(title="GE Vernova 2025 annual report", org="GE Vernova", date="2026",
                       url="https://www.gevernova.com/investors/annual-report",
                       used_for="about 7,000 GE Vernova gas turbines installed, about half the world's installed gas base (GE's claim)"),
    "gev_7f": dict(title="7F gas turbine (product page)", org="GE Vernova", date="2026",
                   url="https://gevernova.com/gas-power/products/gas-turbines/7f",
                   used_for="more than 950-960 7F.04 and 7F.05 units installed"),
    "lfw_gt": dict(title="Status of additive manufacturing for gas turbine components", org="Laser Focus World / Industrial Laser Solutions",
                   date="2020", url="https://www.laserfocusworld.com/industrial-laser-solutions/article/14221303/status-of-additive-manufacturing-for-gas-turbine-components",
                   used_for="Siemens: more than 2,000 burners repaired by AM since 2013; burner-tip repair lead time cut 90 % (from PR 591's sources)"),
    "navrotsky2025": dict(title="Gas turbines performance improvement enabled by additive manufacturing (E3S Web of Conferences 663)",
                          org="Siemens Energy", date="2025", url="https://doi.org/10.1051/e3sconf/202566301011",
                          used_for="Siemens Energy printed parts above 1.7 million operating hours by 2025; printed IN939 vanes to 30,000 h (from PR 591's sources)"),
    "gev_netl2024": dict(title="GE Vernova, Advanced Manufacturing Works overview (NETL FECM 2024)", org="GE Vernova / NETL", date="2024",
                         url="https://netl.doe.gov/sites/default/files/netl-file/24FECM_SC_Johnson.pdf",
                         used_for="Greenville: more than 25,000 printed gas-turbine parts shipped, cumulative (from PR 591's sources)"),
    "epri_psm_2025": dict(title="From powder to power: advancing gas turbines with 3D printing (EPRI/ASM conference abstract)", org="PSM (Hanwha) at EPRI/ASM",
                          date="2025-02", url="https://asm.confex.com/asm/epri24/webprogram/Paper63134.html",
                          used_for="PSM's printed GTOP7 row-1 vanes: multiple installations, fleet leader past 25,000 h"),
    "ornl_gt_2026": dict(title="ORNL workshop tackles gas turbine supply chain crisis", org="Oak Ridge National Laboratory", date="2026-04-17",
                         url="https://www.ornl.gov/organization-news/ornl-workshop-tackles-gas-turbine-supply-chain-crisis",
                         used_for="turbine deliveries stretched to 5-7 years in some cases; slow casting and forging; AM for components and repair a priority"),
    "power_eng_nozzles": dict(title="Repairing hot section nozzles can be cost-effective", org="Power Engineering", date="2010s",
                              url="https://www.power-eng.com/operations-maintenance/repairing-hot-section-nozzles-can-be-cost-effective/",
                              used_for="buying new nozzle segments often costs about ten times their repair"),
    "gt2023_abd900": dict(title="Super-solvus heat treatment of LPBF ABD-900AM (ASME GT2023-102648)", org="ASME Turbo Expo", date="2023",
                          url="https://doi.org/10.1115/GT2023-102648", used_for="creep-rupture life of printed ABD-900AM tripled by heat treatment (via energy_anchors)"),
    # --- I1 and I3: implants --------------------------------------------------------------------------------------
    "hcup_2018": dict(title="Costs for spine fusions, 2018 (HCUP infographic)", org="AHRQ", date="2021",
                      url="https://hcup-us.ahrq.gov/reports/infographics/281_spinal-fusions.jsp",
                      used_for="about 455,500 US hospital stays for spinal fusion in 2018 (via implants_anchors)"),
    "dykhouse2025": dict(title="Trends in spinal implant utilization and pricing (J Craniovertebral Junction & Spine 15(4):404-410)",
                         org="Dykhouse et al., from Orthopedic Network News purchase orders", date="2025-01",
                         url="https://doi.org/10.4103/jcvjs.jcvjs_115_24",
                         used_for="2022, 244 hospitals: metal interbody devices in 65 % of interbody procedures, PEEK 21 %, allograft 13 %; allograft device price $3,685 (2013) to $2,004 (2022); metal and PEEK prices unchanged; average procedure cost $13,457 lumbar, $5,184 cervical"),
    "tritanium_cost": dict(title="Clinical and cost-effectiveness of lumbar interbody fusion using Tritanium posterolateral cage vs PEEK (Spine Surg Relat Res)",
                           org="single center, 228 patients", date="2022", url="https://doi.org/10.22603/ssrr.2021-0252",
                           used_for="same direct surgery cost with printed Tritanium as with PEEK cages (via implants_anchors)"),
    "fda_am_2017": dict(title="Technical considerations for additive manufactured medical devices (guidance)", org="FDA", date="2017-12-05",
                        url="https://www.fda.gov/media/97633/download", used_for="the qualification route for printed cages and patient-matched devices"),
    "openfda_510k": dict(title="openFDA device 510(k) endpoint (queried by i1_cage_makers.py)", org="FDA", date="2026-12-23",
                         url="https://open.fda.gov/apis/device/510k/",
                         used_for="applicant, city, state and decision date for each cataloged cage's 510(k)s: data/i1_cage_510k.csv"),
    "openfda_reglist": dict(title="openFDA device registration and listing endpoint (queried by i1_cage_makers.py)", org="FDA",
                            date="2026-12-23", url="https://open.fda.gov/apis/device/registrationlisting/",
                            used_for="each cage's current site: the specification developer or manufacturer that lists it under its "
                                     "510(k)s today (data/i1_cage_510k.csv); for example Addivation Medical in Reno (registration "
                                     "3023434937) and Xtant Medical in Belgrade, MT for the TiPlus cages"),
    "4web_100k": dict(title="4WEB Medical achieves the 100,000 spine procedure milestone", org="4WEB Medical (press release)", date="2025-04-09",
                      url="https://finanzen.net/nachricht/aktien/4web-medical-achieves-the-100-000-spine-procedure-milestone-using-its-proprietary-truss-implant-technology-14384291",
                      used_for="one printed-cage maker: 100,000 procedures by April 2025 (3,000 implants in November 2014)"),
    "4web_3k": dict(title="4WEB Medical announces 3k+ implantation of orthopedic truss implants", org="Becker's Spine Review", date="2014-11",
                    url="https://www.beckersspine.com/spinal-tech/4web-medical-announces-3k-implantation-of-orthopedic-truss-implants/",
                    used_for="4WEB: more than 3,000 truss implants by November 2014"),
    "xtant_fortilink": dict(title="Fortilink-TC (product page)", org="Xtant Medical (Belgrade, Montana)", date="2025",
                            url="https://xtantmedical.com/?p=4203", used_for="a laser-melted Ti-6Al-4V cage from a Montana maker (via anchor_inputs)"),
    "fda_hde": dict(title="Humanitarian Device Exemption (program page)", org="FDA", date="2025",
                    url="https://www.fda.gov/medical-devices/premarket-submissions/humanitarian-device-exemption",
                    used_for="HUD: at most 8,000 US patients a year; the annual distribution number is devices per patient per year x 8,000"),
    "fda_h200001": dict(title="HDE H200001, Patient Specific Talus Spacer", org="FDA HDE database", date="2021-02-17",
                        url="https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfhde/hde.cfm?id=H200001",
                        used_for="holder Paragon 28 (Englewood, Colorado); product code QNN; supplements S001-S009; no distribution count published"),
    "fda_h230003": dict(title="restor3d Total Talus Replacement, H230003", org="FDA", date="2023-11-17",
                        url="https://www.fda.gov/medical-devices/recently-approved-devices/restor3d-total-talus-replacement-h230003",
                        used_for="the second printed talus HDE"),
    "cranioplasty_cost": dict(title="Comparative cost-effectiveness of cranioplasty implants (Plastic Surgery 28(1))", org="single Canadian center, 119 cases",
                              date="2020", url="https://doi.org/10.1177/2292550319880922",
                              used_for="custom titanium cranioplasty CAD$31,956 vs CAD$18,335 with hand-shaped mesh (2014-15 costs; via implants_anchors)"),
    "vsp_cost_model": dict(title="Clinical outcomes and cost analysis of fibula free flaps: CAD/CAM versus conventional technique", org="PMC9224908",
                           date="2022", url="https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9224908/",
                           used_for="patient-specific mandible plates and cutting guides made within 10 business days at one US center; CAD/CAM cost comparable to freehand"),
    "acs_2025": dict(title="Cancer Facts & Figures 2025", org="American Cancer Society", date="2025",
                     url="https://www.cancer.org/research/cancer-facts-statistics/all-cancer-facts-figures/2025-cancer-facts-figures.html",
                     used_for="about 59,660 new US oral cavity and pharynx cancers expected in 2025 (base for the mandible estimate)"),
    # --- N1 and N2: nuclear ---------------------------------------------------------------------------------------
    "eia_snf_tab2": dict(title="Spent nuclear fuel, Table 2: Nuclear power plant data as of December 31, 2017", org="US EIA", date="2018",
                         url="https://www.eia.gov/nuclear/spent_fuel/ussnftab2.php",
                         used_for="core size (assemblies) per reactor: data/eia_reactors_2017.csv; 63 PWRs with 11,534 and 31 BWRs with 21,516 core assemblies at end-2017"),
    "eia_snf_tab3": dict(title="Spent nuclear fuel, Table 3: Annual commercial spent fuel discharges and burnup", org="US EIA", date="2018",
                         url="https://www.eia.gov/nuclear/spent_fuel/ussnftab3.php",
                         used_for="7,561 assemblies discharged a year in 2010-2017 (3,256 PWR, 4,305 BWR; via fission_anchors)"),
    "wna_fab": dict(title="Nuclear fuel and its fabrication", org="World Nuclear Association", date="2025",
                    url="https://world-nuclear.org/information-library/nuclear-fuel-cycle/conversion-enrichment-and-fabrication/fuel-fabrication",
                    used_for="7,000 t a year of LWR fuel; the fuel vendors outside the US (via fission_anchors)"),
    "wna_econ": dict(title="Economics of nuclear power", org="World Nuclear Association", date="2025",
                     url="https://world-nuclear.org/information-library/economic-aspects/economics-of-nuclear-power",
                     used_for="indicative fabrication cost $300/kgU (via fission_anchors)"),
    "wna_us_fuel": dict(title="US nuclear fuel cycle", org="World Nuclear Association", date="2026",
                        url="https://world-nuclear.org/information-library/country-profiles/countries-t-z/usa-nuclear-fuel-cycle",
                        used_for="US fabrication plants: Westinghouse Columbia SC 1,600 t/yr (PWR and BWR), Framatome Richland WA 1,200 t/yr, GNF Wilmington NC 1,000 t/yr (BWR)"),
    "ambn_flysheet": dict(title="Additively Manufactured Bottom Nozzle (AMBN): debris mitigation solution (flysheet)", org="Westinghouse", date="2025",
                          url="https://westinghousenuclear.com/media/va3jxssb/ambn-flysheet_v4.pdf",
                          used_for="Alloy 718 instead of 304; 8 lead use assemblies at two US utilities from spring 2024; PIE on 4 in fall 2025; region-quantity reload readiness targeted by 2028; 10 CFR 50.59; no stated printed share"),
    "farley_ltas": dict(title="First-ever additively manufactured debris-filtering bottom nozzles installed at Farley Nuclear Plant", org="Westinghouse via Yahoo Finance",
                        date="2024", url="https://sg.finance.yahoo.com/news/first-ever-additively-manufactured-debris-175234358.html",
                        used_for="four lead test assemblies delivered to Farley (Southern Nuclear) in Q1 2024"),
    "wec_ambn_2024": dict(title="Westinghouse's additive manufacturing innovation improves safety and efficiency in operating nuclear reactors",
                          org="Westinghouse Electric Company (press release)", date="2024-06-26",
                          url="https://info.westinghousenuclear.com/news/westinghouses-additive-manufacturing-innovation-improves-safety-and-efficiency-in-operating-nuclear-reactors",
                          used_for="'increases bottom nozzle debris resistance from 65% to 96%' (in testing); four lead test assemblies at Farley, "
                                   "Q1 2024"),
    "wnn_palo_verde": dict(title="Next generation fuel for Palo Verde", org="World Nuclear News", date="2015",
                           url="https://world-nuclear-news.org/articles/next-generation-fuel-for-palo-verde",
                           used_for="Westinghouse makes Palo Verde's fuel (via anchor_inputs)"),
    "aps_nrc_2019": dict(title="APS letter to the NRC (ML19331A361)", org="Arizona Public Service", date="2019",
                         url="https://www.nrc.gov/docs/ML1933/ML19331A361.pdf",
                         used_for="APS asked the NRC in 2018 to license Framatome fuel for Palo Verde as well (via anchor_inputs)"),
    "gnf_columbia": dict(title="Energy Northwest extends nuclear fuel supply contract with GNF", org="Power Engineering", date="2016-01-06",
                         url="https://www.power-eng.com/nuclear/energy-northwest-extends-nuclear-fuel-supply-contract-with-gnf/",
                         used_for="Columbia (BWR): GNF, five reloads 2019-2027, about $90 million; GNF2 fuel from Wilmington NC"),
    "gnf_cooper": dict(title="Global Nuclear Fuel awarded $100 million-plus lifetime contract for fuel reloads at Cooper", org="GE (press release)",
                       date="2008", url="https://www.ge.com/news/press-releases/global-nuclear-fuel-awarded-100-million-plus-lifetime-contract-fuel-reloads-cooper",
                       used_for="Cooper (BWR, Nebraska): GNF fuel for the plant's life"),
    "stp_westinghouse": dict(title="Westinghouse, STP announce long-term nuclear fuel contract", org="Power Engineering", date="2000",
                             url="https://www.power-eng.com/nuclear/westinghouse-stp-announce-long-term-nuclear-fuel-contract/",
                             used_for="South Texas Project: Westinghouse fabrication for both units through the end of their licenses, about $250 million"),
    "iaea_fuel_failures": dict(title="Review of fuel failures in water cooled reactors 2006-2015 (IAEA NF-T-2.5)", org="IAEA", date="2019",
                               url="https://www-pub.iaea.org/MTCD/Publications/PDF/PUB1864_web.pdf",
                               used_for="490 failed PWR and 137 failed BWR assemblies worldwide in 2006-2015; debris 19.5 % (2007-2010) and "
                                        "33.7 % (2011-2015) of identified PWR causes and 61.8 % of BWR causes (2006-2015); WWER-1000s 21.5 "
                                        "failures per 1,000 discharged assemblies, debris the main identified cause (PDF read 2026-12-23)"),
    "ans_nn_2010": dict(title="The Nuclear News interview: EPRI and the zero fuel failures program (Nuclear News, December 2010)",
                        org="American Nuclear Society", date="2010-12",
                        url="https://wx1.ans.org/pubs/magazines/download/a_730",
                        used_for="'According to EPRI, recent nuclear fuel failures in the United States have cost individual utilities as much "
                                 "as $80 million'; 15-20 failed rods a year out of about 5 million in US reactors; debris fretting is the main "
                                 "BWR failure cause"),
    "epri_mta_nf004": dict(title="Increase fuel reliability, performance, and safety combined with lower fuel costs by using accident "
                                 "tolerant fuel with higher enrichment and burnup (MTA-NF-004)", org="EPRI (Nuclear Plant Modernization)",
                           date="2020-12-15", url="https://nuclearplantmod.epri.com/MTA-NF-004",
                           used_for="'If a fuel failure is prevented, there may be an additional $1-5M in cost avoidance' (N1's $2M a failure)"),
    "nei_2009": dict(title="Leaker leaders look back", org="Nuclear Engineering International", date="2009-11-03",
                     url="https://www.neimagazine.com/analysis/leaker-leaders-look-back/",
                     used_for="Watts Bar: startup limits after leaking rods lost about two days of generation, roughly $2 million"),
    "power_eng_2012": dict(title="Nuclear fuel failure detection: innovative and critical analysis saves millions", org="Power Engineering", date="2012",
                           url="https://www.power-eng.com/nuclear/nuclear-fuel-failure-detection-innovative-and-critical-analysis-saves-millions/",
                           used_for="a mid-cycle outage costs about $1 million a day and about $10 million on average (via fission_anchors)"),
    "ornl_tm_2025_3953": dict(title="ORNL/TM-2025/3953", org="Oak Ridge National Laboratory (OSTI 2588255)", date="2025",
                              url="https://www.osti.gov/biblio/2588255",
                              used_for="as many as about 600 rabbits a year may be used in HFIR, most machined and welded aluminum (via fission_anchors)"),
    "ornl_capsules_2025": dict(title="3D-printed steel capsules endure nuclear reactor testing", org="Oak Ridge National Laboratory", date="2025-07",
                               url="https://www.ornl.gov/news/3d-printed-steel-capsules-endure-nuclear-reactor-testing",
                               used_for="40 printed capsules on one build plate (via fission_anchors)"),
    "ornl_tm_2026_4722": dict(title="ORNL/TM-2026/4722", org="Oak Ridge National Laboratory (OSTI 3413706)", date="2026",
                              url="https://www.osti.gov/biblio/3413706",
                              used_for="five printed 316H liners sent to INL for molten-salt tests in ATR, FY2026 (via fission_anchors)"),
    "doe_atr_facts": dict(title="7 fast facts about Idaho National Laboratory's Advanced Test Reactor", org="DOE Office of Nuclear Energy",
                          date="2025", url="https://www.energy.gov/ne/articles/7-fast-facts-about-idaho-national-laboratorys-advanced-test-reactor",
                          used_for="ATR: 77 test positions, about four 60-day cycles a year (via fission_anchors)"),
    "inl_irradiation_2024": dict(title="INL irradiation testing capabilities (NSUF program review slides)", org="Idaho National Laboratory",
                                 date="2024-04",
                                 url="https://nrds.inl.gov/dataset/2024_nsuf_annual_program_review/resource/7deb7b7f-535e-47eb-b728-e949bbcd39dc/download/11_woolstenhulme_inl-irradiation-capacities.pdf",
                                 used_for="ATR at power about 200 days a year; drop-in capsules, gas lead-outs and loops; new instrumented capsules from 2025"),
    "mit_nrl_incore": dict(title="In-core experiments (facility page)", org="MIT Nuclear Reactor Laboratory", date="2026",
                           url="https://nrl.mit.edu/facilities/in-core",
                           used_for="MITR holds up to three in-core irradiation facilities at once"),
    "doe_fy2026_ne": dict(title="FY2026 Congressional budget justification, volume 4 (Nuclear Energy)", org="US DOE", date="2025-06",
                          url="https://www.energy.gov/sites/default/files/2025-06/doe-fy-2026-vol-4-ne.pdf",
                          used_for="AMMT $14.1 million in FY2025; NSUF $34.5 million (FY2025) and $45.5 million enacted for FY2026 (via fission_anchors)"),
    "ans_nsuf_2026": dict(title="DOE releases 2025 NEUP and NSUF funding", org="American Nuclear Society", date="2026-03-06",
                          url="https://www.ans.org/news/2026-03-06/article-7825/doe-releases-2025-neup-and-nsuf-funding/",
                          used_for="NSUF reactor-access awards: about $7.2 million over six awards in FY2025, about $1.2 million each (via fission_anchors)"),
    "doe_rte_2025": dict(title="DOE awards Rapid Turnaround Experiments to advance nuclear fuels and materials", org="US DOE", date="2025-06-26",
                         url="https://www.energy.gov/node/4851606",
                         used_for="23 RTE projects, about $1.4 million, up to nine months of no-cost facility access"),
    "nsuf_rte_2026": dict(title="RTE program presentation, NSUF annual program review", org="Nuclear Science User Facilities (INL)", date="2026-05-06",
                          url="https://nrds.inl.gov/dataset/ae5f9832-9b89-4809-892c-39e0ba2f30a5/resource/1cbdadd5-140d-40c7-b1c0-43dd3a2ef14e/download/swartz-rte-presentation-annual-program-review-5.6.2026.pdf",
                          used_for="FY2025 RTE calls: 52 awards from 161 proposals"),
    # --- shared method ----------------------------------------------------------------------------------------------
    # --- Edison literature answers (this thread; committed under edison/) and the primary papers they surfaced --------
    "edison_e1": dict(title="Edison literature answer: hydrogen-ready premix burners (e1_h2burner)", org="Edison Scientific, PaperQA3 high",
                      date="2026-12-23", url=f"{GH}/{EDISON_SHA}/market/cross-field/edison/e1_h2burner.md",
                      used_for="cross-checks: about 200 heavy-duty units a year x 84-96 nozzles; 15,000-32,000 nozzle service events a year; "
                               "no public burner price; Hillabee's turbine and blend"),
    "edison_i1": dict(title="Edison literature answer: porous titanium interbody cages (i1_cage)", org="Edison Scientific, PaperQA3 high",
                      date="2026-12-23", url=f"{GH}/{EDISON_SHA}/market/cross-field/edison/i1_cage.md",
                      used_for="470,000-650,000 interbody devices a year (est.); printed titanium the majority of metal cages (inference); "
                               "contract printers; manufacturing cost $50-500 a cage (est.)"),
    "edison_e2": dict(title="Edison literature answer: cooled first-stage vanes and nozzle segments (e2_vane)", org="Edison Scientific, PaperQA3 high",
                      date="2026-12-23", url=f"{GH}/{EDISON_SHA}/market/cross-field/edison/e2_vane.md",
                      used_for="about 1,760 hot-gas-path inspections a year (est.); 22-32 first-stage segments a set; 30-50 % replaced "
                               "at each; 7F set $1.5-3M at OEM prices (trade-press est.); printed share under 5 % (est.)"),
    "edison_n2": dict(title="Edison literature answer: irradiation-test capsules (n2_capsule)", org="Edison Scientific, PaperQA3 high",
                      date="2026-12-23", url=f"{GH}/{EDISON_SHA}/market/cross-field/edison/n2_capsule.md",
                      used_for="HFIR, ATR and MITR position-cycle ceilings; 100-300 HFIR rabbits a year (est.); NSUF award counts"),
    "edison_i3": dict(title="Edison literature answer: patient-specific CMF and talus implants (i3_psi)", org="Edison Scientific, PaperQA3 high",
                      date="2026-12-23", url=f"{GH}/{EDISON_SHA}/market/cross-field/edison/i3_psi.md",
                      used_for="cranioplasty, mandible and orbital volumes and printed shares (est.); PSI lead times; talus HDE has no public "
                               "distribution count"),
    "edison_n1": dict(title="Edison literature answer: debris-filtering bottom nozzles (n1_debris)", org="Edison Scientific, PaperQA3 high",
                      date="2026-12-23", url=f"{GH}/{EDISON_SHA}/market/cross-field/edison/n1_debris.md",
                      used_for="US and world reload estimates (cross-check); bottom nozzle 1-5 % of fabrication cost (est.); debris "
                               "share of failures; US failed cores a year"),
    "edison_e2_r2": dict(title="Edison literature answer, round 2: public sources for row-1 vane prices (e2_prices_r2)",
                         org="Edison Scientific, PaperQA3 high", date="2026-12-23",
                         url=f"{GH}/{EDISON_R2_SHA}/market/cross-field/edison/e2_prices_r2.md",
                         used_for="no public price for a heavy-duty row-1 nozzle set or segment, no new-to-repair price ratio and no scrap "
                                  "share at inspection; the $1-3M a set stays unverified; casting lead time 60-90+ weeks (barlock2026)"),
    "edison_n1_r2": dict(title="Edison literature answer, round 2: debris fuel failures, counts and cost (n1_failures_r2)",
                         org="Edison Scientific, PaperQA3 high", date="2026-12-23",
                         url=f"{GH}/{EDISON_R2_SHA}/market/cross-field/edison/n1_failures_r2.md",
                         used_for="IAEA failure counts and cause shares (checked against the IAEA PDF); cost per failure $1.4-12.3M for utility "
                                  "and vendor (Rudling and Patterson 2015) and $1M to more than $20M (Lemons 2008, via Rudling 2024); first "
                                  "debris filters cut debris failures by about 80-90 %; no public data yet on printed filters"),
    "chen2025": dict(title="Gas turbine blade failures repaired using laser metal additive remanufacturing", org="Chen et al., Materials 18(24):5590",
                     date="2025-12", url="https://doi.org/10.3390/ma18245590",
                     used_for="'A full set of Stage 1 rotor blades for the CF6-80C2 powerplant has an OEM price approaching USD 500,000 (as of "
                              "2023)'; a land-based gas-turbine blade 'can cost tens of thousands of dollars' (via edison_e2_r2)"),
    "eia_wholesale_2025": dict(title="Forecast wholesale power prices and retail electricity prices rise modestly in 2025",
                               org="US Energy Information Administration (Today in Energy)", date="2025-01-27",
                               url="https://www.eia.gov/todayinenergy/detail.php?id=64384",
                               used_for="'the 11 wholesale prices we track in STEO will average $40 per megawatthour (MWh) in 2025' "
                                        "(demand-weighted): the price of E2's extra output"),
    "edison_qual": dict(title="Edison literature answer: qualification cost, time and value (qual_value)", org="Edison Scientific, PaperQA3 high",
                        date="2026-12-23", url=f"{GH}/{EDISON_SHA}/market/cross-field/edison/qual_value.md",
                        used_for="510(k) clearance 5.5 months on average; test package $50-250K (est.); replacement energy $95-104/MWh"),
    "harper2024": dict(title="Hydrogen co-firing demonstration in a Siemens SGT6-6000G at Constellation's Hillabee station (J Eng Gas Turbines Power)",
                       org="Harper et al., EPRI, Constellation, Siemens Energy", date="2024", url="https://doi.org/10.1115/1.4067181",
                       used_for="Hillabee: one of two SGT6-6000G units ran up to 38.8 vol% hydrogen on unaltered combustion hardware (via edison_e1)"),
    "barlock2026": dict(title="Power plant supply chains (DOE report)", org="Barlock et al., Argonne National Laboratory", date="2026",
                        url="https://doi.org/10.2172/17014359",
                        used_for="advanced investment castings for hot-section parts take 60-90+ weeks; gas-turbine waits up to seven years (via edison_e1, edison_e2)"),
    "tripoli2023": dict(title="Additive manufacturing gas turbine high pressure nozzle (NovaLT12 first-stage sectors in NP110)", org="Tripoli et al., Baker Hughes",
                        date="2023", url="",
                        used_for="5 printed first-stage nozzle sectors of 22 ran more than 20,000 h in a commercial NovaLT12 (via edison_e2)"),
    "lindback2023": dict(title="Development and validation under engine operation environment of additively manufactured hot turbine parts (ASME GT2023-103771)",
                         org="Lindback et al., Siemens Energy", date="2023-06", url="https://doi.org/10.1115/gt2023-103771",
                         used_for="SGT-800 printed vane 1: more than 20 % less cooling air, 56 C lower mean metal temperature (via edison_e2)"),
    "locke2025": dict(title="Development of hydrogen burner for FT4000 aeroderivative engine (final report)", org="Locke, Mitsubishi Power Aero, DOE",
                      date="2025", url="https://doi.org/10.2172/3009655",
                      used_for="a hydrogen burner development program cost $3.73M (DOE $2.53M, industry $1.2M): 11 concepts, 6 rig-tested, 2 chosen (via edison_e1)"),
    "list2025": dict(title="Design and demonstration of additively manufactured irradiation capsule components (Nuclear Technology)",
                     org="List et al., ORNL", date="2025", url="https://doi.org/10.1080/00295450.2025.2504734",
                     used_for="20 sets of LPBF 316L capsule parts printed on one plate in 17 hours (via edison_n2)"),
    "petrie2017": dict(title="Nuclear Science User Facility irradiations in HFIR (rabbit and target positions)", org="Petrie et al., ORNL",
                       date="2017", url="",
                       used_for="HFIR: about 7 cycles a year, up to 267 rabbit and 30 target positions (via edison_n2)"),
    "do2023": dict(title="Rates of operative complications after synthetic and autologous cranioplasty (J Neurosurg)", org="Do et al., HCUP NRD",
                   date="2023", url="https://doi.org/10.3171/2022.4.jns22301",
                   used_for="about 1,344 adult elective post-stroke and post-TBI cranioplasties a year in the US, 2015-2018 (via edison_i3)"),
    "kormi2026": dict(title="Patient-specific implants are cost-effective in orbital reconstruction (J Plastic Surgery and Hand Surgery)",
                      org="Kormi et al., Helsinki University Hospital", date="2026", url="https://doi.org/10.2340/jphs.v61.46676",
                      used_for="hospital prices: patient-specific titanium orbital implant EUR 917.60, preformed stock plate EUR 667.60, "
                               "titanium mesh EUR 595.70 (via edison_i3)"),
    "peel2022": dict(title="A new design process intervention to promote efficient, evidenced, and safe development of patient-specific implants (thesis)",
                     org="Peel, Cardiff Metropolitan University", date="2022", url="https://doi.org/10.25401/cardiffmet.10099418.v1",
                     used_for="PSI lead times: DePuy Synthes about 15 days, Stryker 14 working days, KLS Martin 12-22 days; 7 working days best case (via edison_i3)"),
    "lawless2022": dict(title="Review of cost analyses of virtual surgical planning in head and neck reconstruction", org="Lawless et al.",
                        date="2022", url="https://doi.org/10.20517/2347-9264.2021.108",
                        used_for="VSP saves 67.4 OR minutes, $3,201.50 a case (via edison_i3)"),
    "rudling2024": dict(title="Fuel reliability assessment through radiochemistry analysis", org="Rudling et al., from IAEA data", date="2024", url="",
                        used_for="debris fretting caused 33.7 % of identified PWR and 66.0 % of BWR fuel failures worldwide in 2011-2015 (via edison_n1)"),
    "faulkner2022": dict(title="Fuel failures: recent experience and their mitigation", org="Faulkner et al., EPRI", date="2022", url="",
                         used_for="US fleet 2014-2019: 2-5 PWR and 4-7 BWR cores a year with failed rods, debris the dominant cause (via edison_n1)"),
    "shropshire2009": dict(title="Advanced fuel cycle cost basis", org="Shropshire et al., INL", date="2009", url="https://doi.org/10.2172/911948",
                           used_for="LWR fabrication $200-300/kgU (PWR) and $250-350/kgU (BWR), 2007 USD: about $115-138K a PWR assembly (via edison_n1)"),
    "klinger2003": dict(title="Experience and reliability of Framatome ANP's PWR and BWR fuel", org="Klinger et al., IAEA technical meeting", date="2003", url="",
                        used_for="no debris failures in PWR fuel with TRAPPER or FUELGUARD filtering bottom nozzles (via edison_n1)"),
    "peters2026": dict(title="Clearance time and effective patent term in medical devices (preprint)", org="Peters", date="2026",
                       url="https://doi.org/10.21203/rs.3.rs-11021405/v1",
                       used_for="510(k) clearance takes 5.5 months on average, 10.4 months at the 90th percentile (via edison_qual)"),
    # --- public records found by manual search (2026-12-23) -------------------------------------------------------------
    "pasadena_2024": dict(title="Agenda report: increase the purchase order with General Electric Company to repair Glenarm Turbine 5 (item 6)",
                          org="City of Pasadena Water and Power Department", date="2024-06-03",
                          url="https://ww2.cityofpasadena.net/2024%20Agendas/Jun_03_24/AR%206.pdf",
                          used_for="Glenarm GT-5 is a GE LM6000 PG; GE's revised repair quote put a new set of fuel nozzles at $481,500 "
                                   "and listed $114,736 for the stage-one nozzle assembly (E2 cross-check)"),
    "pasadena_2025": dict(title="Agenda report: contract with OEM Parts Network to furnish and deliver fuel nozzles for the gas turbine at the "
                                "Glenarm Power Plant (item 6)", org="City of Pasadena Water and Power Department", date="2025-12-15",
                          url="https://ww2.cityofpasadena.net/2025%20Agendas/Dec_15_25/AR%206.pdf",
                          used_for="a set of fuel nozzles for Glenarm GT-3 (model not stated): single responsive bid $486,427 of five, "
                                   "'in line with current industry pricing'"),
    "nrc_diablo_2025": dict(title="PG&E letter DCL-25-087: license amendment request for Westinghouse ADOPT fuel, Diablo Canyon Units 1 and 2",
                            org="PG&E to the NRC", date="2025-10", url="https://www.nrc.gov/docs/ML2534/ML25344A429.pdf",
                            used_for="Diablo Canyon: 193 assemblies a core of Westinghouse 17x17 fuel (Optimized Fuel Assembly), Optimized "
                                     "ZIRLO cladding, Westinghouse ADOPT pellets proposed"),
    "nrc_wolfcreek_2019": dict(title="Wolf Creek Generating Station, Unit 1: issuance of Amendment No. 221 re: transition to Westinghouse core "
                                     "design and safety analyses", org="NRC", date="2019-05-31",
                               url="https://www.nrc.gov/docs/ML1910/ML19100A122.pdf",
                               used_for="Wolf Creek's core operating limits cite Westinghouse VANTAGE+ fuel and Optimized ZIRLO; core design "
                                        "moved to Westinghouse"),
    "nrc_comanche_2023": dict(title="Comanche Peak: license amendment request to apply Westinghouse PAD5 and Full Spectrum LOCA (TXX-23040)",
                              org="Luminant (Vistra) to the NRC", date="2023-06-01", url="https://www.nrc.gov/docs/ML2315/ML23152A266.pdf",
                              used_for="Comanche Peak adopts Westinghouse's PAD5 fuel performance model and FSLOCA method, so its fuel is "
                                       "Westinghouse's (inference)"),
    "pwc_lumbar_2026": dict(title="Worldwide lumbar interbody fusion cages market research", org="PW Consulting (pmarketresearch.com), a trade report",
                            date="2026-06-10", url="https://pmarketresearch.com/worldwide-lumbar-interbody-fusion-cages-market-research",
                            used_for="trade estimate (method not public): printed titanium 36.5 % ($1.04B) and PEEK 51.5 % ($1.46B) of worldwide "
                                     "lumbar cage revenue in 2025"),
    "materialise_2025": dict(title="35 years of making a difference for a healthier tomorrow", org="Materialise", date="2025-06-17",
                             url="https://www.materialise.com/en/inspiration/articles/35-years-making-difference-healthier-tomorrow",
                             used_for="an upper bound for I3: 500,000+ patient-specific models, guides and implants made to date and about "
                                      "60,000 patients helped a year (all products; scope not stated)"),
    "peralta2016": dict(title="Towards rapid qualification of powder-bed laser additively manufactured parts (Integrating Materials and Manufacturing Innovation 5)",
                        org="Honeywell Aerospace et al., DARPA Open Manufacturing", date="2016", url="https://doi.org/10.1186/s40192-016-0052-5",
                        used_for="the faster-qualification cuts: 40 % of qualification time and 20 % of its cost (same as PR 591)"),
}


def r(part_id, customer_type, role, counts, scope, units, **kw):
    """One row. units = (low, mid, high)."""
    row = dict(part_id=part_id, customer_type=customer_type, role=role, counts_in_total=counts, scope=scope,
               units_low=units[0], units_mid=units[1], units_high=units[2])
    for k, v in kw.items():
        if k in ("price_am", "price_conv"):
            # "auto" on a total row: unit-weighted over the counted rows, computed in build_part_volumes.py
            row[f"{k}_usd_low"], row[f"{k}_usd_mid"], row[f"{k}_usd_high"] = (v, v, v) if v == "auto" else v
        elif k in ("lead_am", "lead_conv"):
            row[f"{k}_weeks_low"], row[f"{k}_weeks_high"] = v
        else:
            row[k] = v
    return row


# =====================================================================================================================
# E1-h2-burner
# =====================================================================================================================
E1 = dict(part_id="E1-h2-burner", part_short="H2-ready premix burner", counted_short="premix burners, any route",
          part="Hydrogen-ready premix burners and burner tips; stand-in: University of Stuttgart micro-injector pilot burner "
               "(IN718, 19 tubes with 342 holes of 250 um; ENE-P045, grade B; geometry prints whole on FT-1 in 316L; the IN718 part on a "
               "partner machine)",
          market_family="premix (DLE/DLN) burners, burner tips and premixers for heavy-duty, industrial and aeroderivative gas "
                        "turbines, new and replacement, any route; nearly every new unit is sold able to burn some hydrogen",
          material="IN718 (stand-in); family: Hastelloy X, IN625, IN718, Haynes 282; 316L and 321 for cooler premixer bodies")
E1_NEW = (6300, 10800, 17600)       # new units x burners per unit
E1_AFTER = (6300, 10100, 15100)     # fleet burners x replacement and rebuild rate
E1_RIG = (5, 20, 60)
E1_TOT = tuple(a + b + c for a, b, c in zip(E1_NEW, E1_AFTER, E1_RIG))


def e1_rows():
    base = {k: E1[k] for k in ("part_short", "counted_short", "part", "market_family", "material")}
    return [
        r("E1-h2-burner", "all (total)", "total", "", "market family", E1_TOT, **base,
          example_buyers="Siemens Energy, GE Vernova, Mitsubishi Power, Ansaldo Energia, Baker Hughes, Solar Turbines, Doosan Enerbility "
                         "(new units); their service arms and PSM, EthosEnergy, Sulzer, MD&A, Liburdi (replacements); plant owners such as "
                         "the Intermountain Power Agency (IPP Renewed, Delta, Utah); university and national-lab burner rigs",
          incumbent_supplier_process="Conventional: machined, welded and brazed multi-piece burners made by the OEMs and their suppliers. "
                                     "Printed (LPBF) at every major OEM: Siemens Energy (Finspang; more than 2,000 burners repaired by printing "
                                     "new tips since 2013; the SGT-600/700/800 burner from 13 parts and 18 welds to one), GE Vernova "
                                     "(Greenville; DLN 2.6e premixers), Baker Hughes, Doosan (EOS M 400-4, STS 321); repair shops rebuild tips by DED",
          unit_counted="premix burner assemblies (one per combustor can, or per burner position in an annular combustor) made a "
                       "year worldwide, new units plus replacements and rebuilt tips, any route",
          price_am="auto", price_conv="auto", lead_am=(4, 10), lead_conv=(20, 44),
          qual_difficulty_1to5=3,
          qual_route="OEM combustion rig tests at engine pressure for each hydrogen step (flashback margin, dynamics, NOx, metal "
                     "temperature), then engine validation; printed IN718 to ASTM F3055 and OEM material specifications; no certifying body",
          evidence="unit counts and burners per unit primary (orders, OEM pages); replacement rate and prices are estimates (no public burner "
                   "price; one public fuel-nozzle set price, $481,500 for an LM6000 PG, agrees with the mid)",
          status="estimate",
          sources="anchors_next;anchor_inputs;energy_anchors;turbomag_2024;spglobal_2025;siemens_fy2025;gev_ar2025;mhi_m501j;lund_sgt800;powermag_sgt800;lfw_gt;gev_netl2024;eia_h2_2024;mhi_ipp;edison_e1;locke2025;barlock2026;synthesis_checks",
          method="units est. (sum of the three counted rows): new-unit burners 6,300 / 10,800 / 17,600 + replacements and rebuilt tips "
                 "6,300 / 10,100 / 15,100 + research rigs 5 / 20 / 60. Price est.: the field's $10K-40K per burner (no public price), set per "
                 "row and averaged here weighted by units (see the price arithmetic below). Conventional est. 1.2x printed "
                 "(13 machined parts and 18 welds replaced by one print; no public cost). Lead est.: 75 % shorter for Siemens' printed "
                 "burner and 90 % shorter for printed tip repair (lfw_gt) against 20-44 weeks conventional",
          notes="The field file sized one model (SGT-800: 30 burners x about 100 new units a year, plus repairs). This row widens it to all "
                "premix gas turbines. New units and replacements are each about half of the mid total; hydrogen retrofit kits are still a "
                "small part of the replacements (the US hydrogen fleet is about 185 burners, row below). Cross-checks from Edison (edison_e1): "
                "about 200 heavy-duty units a year x 14-16 cans x 6 nozzles = 17,000-19,000 nozzles, or about 3,000 cans, from heavy-duty "
                "frames alone (this row also counts industrial and aeroderivative units, by burner); a combustion inspection every "
                "8,000-12,000 h services every can, 15,000-32,000 service events a year, of which this row counts only the "
                "replacements and rebuilds. Edison found no public burner price either. A public hydrogen-burner development "
                "program (FT4000, 11 concepts, 6 rig-tested) cost $3.73M (locke2025)."),
        r("E1-h2-burner", "gas-turbine OEMs", "end buyer and maker (prints in-house)", 1, "market family", E1_NEW,
          example_buyers="Siemens Energy (194 gas turbines sold in FY2025), GE Vernova (41 heavy-duty and 18 aeroderivative orders in Q4 2025), "
                         "Mitsubishi Power (M501JAC: 16 cans), Ansaldo Energia, Baker Hughes, Solar Turbines, Doosan Enerbility, Kawasaki, MAN",
          unit_counted="burners in new gas turbines shipped a year (new units x burners per unit)",
          price_am=(10000, 20000, 40000), price_conv=(12000, 24000, 48000),
          evidence="orders primary; shipments and burners per unit estimates", status="estimate",
          sources="turbomag_2024;spglobal_2025;siemens_fy2025;utilitydive_siemens;gev_q4_2025;mhi_m501j;lund_sgt800",
          method="est.: new units shipped a year x mean burners per unit: 450 x 14 = 6,300; 600 x 18 = 10,800; 800 x 22 = 17,600. Units: "
                 "nearly 500 units ordered in 2024 (Dora Partners and McCoy), more than 100 GW in 2025 (S&P Global), Siemens Energy alone "
                 "sold 194 in FY2025 and has capacity for about 35 large and 80 medium units a year. Burners per unit: 16 cans on the "
                 "M501J/JAC, 30 burners on the SGT-800, about 12-22 on other can-annular frames (est.)"),
        r("E1-h2-burner", "aftermarket upgraders and plant owners", "end buyer (replacement, upgrade and repair)", 1, "market family", E1_AFTER,
          example_buyers="plant owners through OEM service agreements (Siemens Energy, GE Vernova, Mitsubishi Power); independent shops: PSM "
                         "(Hanwha), EthosEnergy, Sulzer, MD&A, Liburdi, Allied Power Group, ProEnergy; utilities and IPPs such as Vistra, "
                         "Southern Company, Duke Energy, the Intermountain Power Agency",
          unit_counted="replacement burners and rebuilt burner tips a year, worldwide installed fleet",
          price_am=(8000, 15000, 30000), price_conv=(9600, 18000, 36000),
          evidence="fleet size from GE's installed-base claim; rates and prices estimates", status="estimate",
          sources="gev_ar2025;lfw_gt;energy_anchors;pasadena_2024;pasadena_2025",
          method="est.: about 14,000 gas turbines installed (GE Vernova has about 7,000 and calls that about half the world's base) x 50 % "
                 "with premix (DLE/DLN) combustors x 18 burners = 126,000 burners in service; replaced or rebuilt at 5 % / 8 % / 12 % a "
                 "year = 6,300 / 10,100 / 15,100. Price lower than new because many are rebuilt tips (Siemens printed new tips on more than "
                 "2,000 used burners in 2013-2020, about 300 a year). Public check: Pasadena paid GE's quote of $481,500 for a new set "
                 "of LM6000 PG fuel nozzles (2024) and took an aftermarket bid of $486,427 for another unit's set (2025), about $16K a "
                 "nozzle at an est. 30 nozzles a set (pasadena_2024, pasadena_2025)"),
        r("E1-h2-burner", "university and national-lab burner rigs", "end buyer (test articles)", 1, "exact part class", E1_RIG,
          example_buyers="University of Stuttgart (the stand-in's rig), McGill and NRC Canada (micromix array), DLR, Georgia Tech, Purdue, "
                         "UCF, NETL; OEM-funded university consortia",
          unit_counted="printed research burners and injectors a year (rig articles like the stand-in)",
          price_am=(3000, 10000, 30000),
          evidence="catalog examples primary; units and prices estimates", status="estimate", sources="energy_anchors",
          method="est.: a handful of hydrogen burner rigs, each printing a few variants a year (HYFLEXPOWER made and rig-tested 26 burner variants)",
          notes="This is the anchor part itself: a rig article, so its own volume is tiny and the market value sits in the rows above."),
        r("E1-h2-burner", "plant owners (US fleet with announced hydrogen blending)", "end buyer (subset of the rows above; not added)", 0,
          "market family", (120, 185, 250),
          example_buyers="Intermountain Power Agency (IPP Renewed, Delta UT: 2 x M501JAC, 30 % at start, 100 % by 2045), Entergy Texas "
                         "(Orange County: 2 x M501JAC), Kindle Energy / Blackstone (Magnolia LA: 7HA.03, up to 50 %), Long Ridge (OH: 7HA.02), "
                         "LADWP (Scattergood, 2 units), Duke Energy (DeBary FL: 7E at 100 %), Georgia Power (McDonough: M501G, 20 % test), "
                         "NYPA (Brentwood: LM6000, 44 % test), Constellation (Hillabee AL: SGT6-6000G, 38.8 % test)",
          unit_counted="burners installed in the US units with announced hydrogen plans or tests (one-time count, not per year)",
          evidence="plants and blends primary (EIA, OEM pages); burners per unit partly estimates", status="sourced (plants); estimate (burner counts)",
          sources="eia_h2_2024;mhi_ipp;mhi_m501j;ge_magnolia;pgj_magnolia;ge_longridge;ge_debary;harper2024;edison_e1",
          method="est.: see data/e1_us_h2_fleet.csv. New units (IPP Renewed 32, Orange County 32, Magnolia 12, Long Ridge 12, Scattergood "
                 "about 24) = about 112 burners; retrofits and tests (DeBary 10, McDonough 16, Brentwood 30, Hillabee 16) = about 72; "
                 "mid 185 (first draft 170, before Hillabee's turbine was found). Split about 60 % new units, 40 % retrofits and tests",
          notes="Not a yearly volume. It is the installed base whose burners will be replaced at each combustion inspection, and the "
                "plants most likely to buy hydrogen upgrades as blends rise."),
        r("E1-h2-burner", "AM service bureaus", "maker for others (subset; not added)", 0, "market family", (300, 1000, 3000),
          example_buyers="Siemens Energy's Materials Solutions (Worcester, UK; also prints for others), EOS- and SLM-based contract printers, "
                         "Sintavia-class nickel bureaus; repair shops' DED cells",
          unit_counted="burners and tips printed outside the OEMs a year (share of the rows above)",
          evidence="estimate", status="estimate", sources="energy_anchors;gev_netl2024",
          method="est.: most printed burners are made in OEM-owned plants (Finspang, Greenville, Talamona); bureaus print overflow, "
                 "development lots and aftermarket parts: 1,000 is about 5 % of the mid total"),
    ]


# =====================================================================================================================
# I1-interbody-cage
# =====================================================================================================================
I1 = dict(part_id="I1-interbody-cage", part_short="porous Ti interbody cage", counted_short="metal interbody cages, US, any route",
          part="Porous titanium interbody fusion cage; stand-in: Stryker Tritanium PL (Ti-6Al-4V, 28 x 9 x 9.9 mm; IMP-P145, grade B; "
               "geometry prints whole on FT-1 in 316L; the Ti-6Al-4V part on a partner machine)",
          market_family="metal interbody and corpectomy cages implanted in the US (titanium, printed or machined, and trabecular "
                        "metal), lumbar and cervical; 120 printed cage products are FDA-cleared in the implants catalog",
          material="Ti-6Al-4V ELI (ASTM F3001 for powder-bed fusion); incumbents: machined PEEK and titanium, titanium-coated PEEK, tantalum")
I1_TOT = (250000, 330000, 450000)
I1_PRINTED = (100000, 181500, 360000)  # printed share 40 / 55 / 80 % of metal cages


def i1_rows():
    base = {k: I1[k] for k in ("part_short", "counted_short", "part", "market_family", "material")}
    return [
        r("I1-interbody-cage", "all (total)", "total", "", "market family", I1_TOT, **base,
          example_buyers="US hospitals and ambulatory surgery centers (through group purchasing organizations), buying from Stryker, Globus "
                         "Medical (with NuVasive), Medtronic, J&J DePuy Synthes, Orthofix (with SeaSpine), ATEC, Highridge Medical, 4WEB, Camber "
                         "and about 75 smaller makers (86 companies hold the catalog's printed cage 510(k)s); 10 companies in UT, AZ, CO, NV "
                         "and MT list 12 of those products at their current sites (FDA registration and listing)",
          incumbent_supplier_process="Printed (LPBF or EBM, Ti-6Al-4V ELI) in-house by the large makers (Stryker in Cork, Ireland) or by "
                                     "contract manufacturers (Lincotek, Tecomet, Orchid, Marle, Croom Medical, 3D Systems, Oerlikon, PrinterPrezz, "
                                     "others); conventional cages are machined PEEK or titanium, or titanium-coated PEEK",
          unit_counted="metal interbody cages implanted a year in the US, any route (printed share est. 40-80 %)",
          price_am="auto", price_conv="auto", lead_am=(4, 8), lead_conv=(4, 12),
          qual_difficulty_1to5=3,
          qual_route="FDA 510(k) (product codes MAX and ODP) under FDA's 2017 guidance on additively manufactured devices: worst-case "
                     "size and build orientation, ASTM F2077 static and dynamic tests, F2267 subsidence, F3001 powder and material, "
                     "ISO 10993 biocompatibility, cleaning validation; each line extension argued against the worst case. Clearance takes 5.5 "
                     "months on average, 10.4 at the 90th percentile (peters2026); the test package est. $50-250K (edison_qual)",
          evidence="fusion stays and material shares primary (HCUP, ONN purchase orders); cages per procedure, outpatient share, printed "
                   "share and prices are estimates", status="sourced (stays, shares); estimate (units, prices)",
          sources="anchors_next;hcup_2018;dykhouse2025;tritanium_cost;implants_anchors;anchor_inputs;openfda_510k;openfda_reglist;imp_catalog;4web_100k;4web_3k;fda_am_2017;edison_i1;edison_qual;peters2026;pwc_lumbar_2026;synthesis_checks",
          method="units est.: 455,500 inpatient fusion stays (2018) x 1.15 for outpatient fusions = 524,000 procedures x 65 % with an "
                 "interbody device x 1.5 cages = 511,000 cages x 65 % metal (ONN, 2022) = 332,000, rounded to 330,000; low and high are the "
                 "field's 250,000 and 450,000. Cross-check: Edison's 470,000-650,000 interbody devices of all materials (from ONN's 1.1 million "
                 "instrumented procedures, 73 % lumbar or cervical, 59 % with a cage) x 65 % metal = 305,000-423,000. Price est.: no free source gives a per-cage price; allograft fell to $2,004 (2022) while metal "
                 "and PEEK prices did not change significantly (ONN), so $2,000 is the floor; same range for printed and conventional "
                 "(printed Tritanium and PEEK gave the same direct surgery cost in a 228-patient study)",
          notes="Printed share est. 40 / 55 / 80 % of metal cages: 120 cleared printed cage products from 86 companies, with 33-47 "
                "printed-cage 510(k) clearances a year in 2020-2026 (data/i1_cage_clearances_by_year.csv), and one mid-size printed maker "
                "(4WEB) at 100,000 procedures by April 2025. No source publishes the share; Edison infers printed porous titanium is most of "
                "ONN's 65 % metal (40-55 % of all interbody devices), which raised the first draft's 35 / 50 / 70 %. A trade report puts "
                "printed titanium at 36.5 % of worldwide lumbar cage revenue in 2025, with PEEK at 51.5 % (pwc_lumbar_2026; method not "
                "public); the US uses more metal than the world, and 55 % of the US's 65 % metal share is 36 % of all US cages."),
        r("I1-interbody-cage", "hospitals and ambulatory surgery centers", "end buyer", 1, "market family", I1_TOT,
          example_buyers="US hospitals and ASCs, mostly through group purchasing organizations; in the region: Intermountain Health, "
                         "University of Utah Health, HCA Mountain Division, Banner Health (hospital systems; their cage purchasing is not public)",
          unit_counted="metal interbody cages implanted a year in the US",
          price_am=(2000, 3000, 5000), price_conv=(2000, 3000, 5000),
          evidence="as the total row", status="estimate", sources="hcup_2018;dykhouse2025",
          method="the whole family: every cage is bought by a hospital or ASC, consigned through the device maker's sales force. "
                 "Units est. as in the total row. Price est.: $2,000-5,000 a cage, printed or conventional (allograft's $2,004 in "
                 "2022 is the floor; see the total row)"),
        r("I1-interbody-cage", "spine device makers", "maker and seller (in-house or through contract manufacturers; not added)", 0,
          "market family", I1_PRINTED,
          example_buyers="Stryker (Tritanium), Globus Medical and NuVasive (Modulus), Medtronic (TiONIC), J&J DePuy Synthes (CONDUIT), "
                         "Orthofix and SeaSpine, ATEC (IdentiTi), 4WEB, Camber, Highridge Medical (Westminster CO); in the region, by current "
                         "site: Innovasis (Millcreek UT), Nexus Spine (Salt Lake City), Reliance Medical Systems and Vy Spine (Bountiful UT), "
                         "Additive Implants (Phoenix), Foundation Surgical Group (Scottsdale), SpinePoint and Addivation Medical (Reno), "
                         "Xtant Medical (Belgrade MT)",
          unit_counted="printed porous titanium cages sold a year in the US (the printed share of the total)",
          price_am=(2000, 3000, 5000),
          evidence="maker list and states primary (openFDA); printed share an estimate", status="estimate",
          sources="openfda_510k;openfda_reglist;imp_catalog;4web_100k;xtant_fortilink;synthesis_checks",
          method="est.: printed share 40 / 55 / 80 % of 250,000 / 330,000 / 450,000 = 100,000 / 181,500 / 360,000. Of the catalog's 120 "
                 "cleared products, 99 applicant names (86 companies) filed from 21 US states and 8 countries; by each company's current "
                 "site in FDA's registration and listing data, 10 companies in the Intermountain West list 12 of them (UT 4, AZ 2, "
                 "CO 1, NV 2, MT 1; data/i1_cage_by_state.csv)"),
        r("I1-interbody-cage", "contract manufacturers", "maker for others (subset; not added)", 0, "market family", (40000, 91000, 250000),
          example_buyers="Lincotek (Rubbiano, Italy and US sites), Tecomet, Orchid Orthopedic Solutions, Marle, Croom Medical, 3D Systems, "
                         "Oerlikon, PrinterPrezz, Amnovis",
          unit_counted="printed cages made a year for spine makers by contract printers (share of the printed cages)",
          price_am=(100, 300, 600),
          evidence="estimate (no public build price)", status="estimate", sources="implants_anchors;imp_catalog;edison_i1",
          method="est.: 40 / 50 / 70 % of printed cages made outside the brand owner (most of the 86 holders are too small to run "
                 "their own titanium LPBF lines), rounded. Price to the brand owner est. $100-600 a cage: a plate of 50-200 cages in 30-60 "
                 "machine hours at $100-150 an hour, plus powder, support removal, machining, cleaning, CT sampling and packaging; "
                 "Edison's estimate of the making cost is $50-200 at high volume and $200-500 at low volume (no primary source)",
          notes="This is the price a new printing route competes on: a few hundred dollars a cage, against a hospital price of thousands."),
    ]


# =====================================================================================================================
# E2-cooled-vane
# =====================================================================================================================
E2 = dict(part_id="E2-cooled-vane", part_short="cooled row-1 vane segment", counted_short="row-1 vane segments, any route",
          part="Cooled first-stage turbine vanes and nozzle segments; stand-ins: PSM's printed 501F-class row-1 vane (nickel superalloy; "
               "grade C, rebuilt by thread 2: 166 mm span, 247 mm chord, 838.5 cm3) beside the smaller Siemens SGT-800 vane 1 "
               "redesigned for LPBF with in-wall cooling (nickel superalloy; 82 mm chord est.; ENE-P016, grade D); trailing-edge "
               "coupon (geometry on FT-1 in 316L); the superalloy part on a partner machine",
          market_family="first-stage (row-1) vane and nozzle segments for heavy-duty and industrial gas turbines, new engines plus "
                        "replacements at hot-gas-path inspections, any route (cast today)",
          material="cast IN738LC, IN939, Rene 80, MAR-M247, FSX-414 (Co); printable: IN939, ABD-900AM, NP110 (modified CM247LC class)")
E2_SETS_NEW = (450, 600, 800)
E2_SETS_REPL = (450, 700, 1250)   # hot-gas-path inspections a year x share taking new row-1 sets
E2_SEG = (22, 26, 32)              # row-1 segments per set
E2_NEW = tuple(s * g for s, g in zip(E2_SETS_NEW, E2_SEG))
E2_OEMSVC = tuple(round(s * 0.65 * g) for s, g in zip(E2_SETS_REPL, E2_SEG))
E2_AFTER = tuple(round(s * 0.35 * g) for s, g in zip(E2_SETS_REPL, E2_SEG))
E2_TOT = tuple(a + b + c for a, b, c in zip(E2_NEW, E2_OEMSVC, E2_AFTER))


def e2_rows():
    base = {k: E2[k] for k in ("part_short", "counted_short", "part", "market_family", "material")}
    return [
        r("E2-cooled-vane", "all (total)", "total", "", "market family", E2_TOT, **base,
          example_buyers="gas-turbine OEMs for new engines (GE Vernova, Siemens Energy, Mitsubishi Power, Ansaldo, Baker Hughes); plant "
                         "owners through OEM service agreements; aftermarket upgraders PSM (Hanwha), EthosEnergy, Sulzer, MTU Maintenance, "
                         "Chromalloy; in the region, the Intermountain Power Agency owns two M501JAC units",
          incumbent_supplier_process="Investment cast (equiaxed or directionally solidified) by Howmet, Precision Castparts, Doncasters, "
                                     "CPP (bought by GE Aerospace in 2026), Chromalloy and OEM foundries, then machined, coated (TBC) and "
                                     "laser-drilled. Printed row-1 vanes are in field validation: PSM's GTOP7 row-1 vane (past 25,000 h), "
                                     "Siemens SGT-800 vane 1 and printed IN939 vanes (30,000 h), Baker Hughes NovaLT12 sectors (20,000 h)",
          unit_counted="first-stage vane or nozzle segments made a year worldwide (sets x segments per set), new engines plus "
                       "hot-gas-path replacements, any route; printed share today under 1 % (est.)",
          price_am="auto", price_conv="auto", lead_am=(8, 16), lead_conv=(40, 90),
          qual_difficulty_1to5=5,
          qual_route="OEM hot-section material specification with multi-year creep-rupture, LCF and TMF data, coating and cooling-flow "
                     "qualification, rig tests, then field validation across a hot-gas-path interval (24,000-32,000 h, about 3-4 years)",
          evidence="fleet and orders from OEM statements; sets per year, segments per set, prices and lead times are estimates",
          status="estimate",
          sources="anchors_next;anchor_inputs;energy_anchors;gev_ar2025;gev_7f;turbomag_2024;spglobal_2025;epri_psm_2025;navrotsky2025;ornl_gt_2026;power_eng_nozzles;gt2023_abd900;edison_e2;barlock2026;lindback2023;tripoli2023;edison_e2_r2;chen2025;eia_wholesale_2025;thread2_e2_vane;synthesis_checks",
          method="units est.: (new engines 450 / 600 / 800 + replacement sets 450 / 700 / 1,250) x 22 / 26 / 32 segments per set = "
                 "19,800 / 33,800 / 65,600. Segments per set: 22 on the NovaLT12, 24 on GE 7F, 7HA and 9F and on Siemens and Mitsubishi "
                 "F frames, about 32 on the SGT-800 (edison_e2, from OEM manuals and Tripoli 2023). Price est.: $1-3M a set at OEM prices "
                 "(the field's range; Edison's trade-press estimate for a 7F set is $1.5-3M), so $45K-125K a segment as a spare, less as a "
                 "foundry price in a new engine and 30-50 % less from the aftermarket; printed priced like cast (no public difference). "
                 "Lead: 60-90+ weeks for advanced hot-section castings (barlock2026), 40 weeks for simpler equiaxed parts (est.), "
                 "against 8-16 weeks printed (est.)",
          notes="The synthesis counted only replacement sets (100-1,750 a year, $100M-5.25B). This row adds first-fill sets for new "
                "engines, so its spend is higher; replacements alone are 9,900 / 18,200 / 40,000 segments. First draft (02:41 UTC) "
                "used 24 / 40 / 60 segments a set and 250 / 500 / 1,000 replacement sets; Edison's answer narrowed both. A second "
                "Edison search found no public price for a heavy-duty row-1 set or segment, no new-to-repair ratio and no scrap share "
                "(edison_e2_r2), so the $1-3M a set stays an estimate. The nearest public prices are for blades: a CF6-80C2 stage-1 "
                "blade set near $500K (2023), and land-based blades at tens of thousands of dollars each (chen2025)."),
        r("E2-cooled-vane", "gas-turbine OEMs", "end buyer and maker (new engines; cast by foundries)", 1, "market family", E2_NEW,
          example_buyers="GE Vernova, Siemens Energy, Mitsubishi Power, Ansaldo Energia, Baker Hughes, Solar Turbines, Doosan",
          unit_counted="row-1 segments in new engines a year (new units x one set x segments per set)",
          price_am=(15000, 30000, 60000), price_conv=(15000, 30000, 60000),
          evidence="orders primary; segments per set estimate", status="estimate", sources="turbomag_2024;spglobal_2025;siemens_fy2025;edison_e2",
          method="est.: 450 x 22 = 9,900; 600 x 26 = 15,600; 800 x 32 = 25,600 (same new-unit counts as E1). Price est.: a foundry's "
                 "price to the OEM, below the spare-part price"),
        r("E2-cooled-vane", "plant owners (through OEM service agreements)", "end buyer (replacement at hot-gas-path inspections)", 1,
          "market family", E2_OEMSVC,
          example_buyers="utilities and IPPs on long-term service agreements: Vistra, NextEra, Southern Company, Duke Energy, Calpine, "
                         "Intermountain Power Agency (Mitsubishi Power units)",
          unit_counted="new row-1 segments bought a year for hot-gas-path replacements through the OEM",
          price_am=(45000, 80000, 125000), price_conv=(45000, 80000, 125000),
          evidence="fleet primary (GE claim); inspection and replacement rates estimates", status="estimate",
          sources="gev_ar2025;gev_7f;power_eng_nozzles;edison_e2;pasadena_2024",
          method="est.: replacement sets 450 / 700 / 1,250 a year x 65 % through the OEM x 22 / 26 / 32 segments. Sets: about 8,000 "
                 "heavy-duty units worldwide x about 5,500 h a year / a hot-gas-path interval of about 25,000 h = about 1,760 "
                 "inspections a year (edison_e2; range 1,500-2,500), of which 30-50 % of row-1 segments are replaced with new castings "
                 "rather than repaired (edison_e2, from trade press and EPRI papers; new segments cost about ten times a repair): "
                 "1,500 x 0.30 = 450, 1,760 x 0.40 = 700, 2,500 x 0.50 = 1,250 set-equivalents. Price est.: $1-3M a set at OEM spare "
                 "prices / 22-24 segments = $45K-125K",
          notes="Cross-check, not used: the only public row-1 line item found is for an aeroderivative. GE's 2024 repair quote for "
                "Pasadena's LM6000 PG lists $114,736 for the stage-one (high-pressure turbine) nozzle assembly and $432,726 for stage "
                "two (pasadena_2024). The quote does not say how many segments were new, and that nozzle is much smaller than an "
                "SGT-800 or F-class row 1."),
        r("E2-cooled-vane", "aftermarket upgraders and independent service providers", "end buyer and maker (PMA replacement and upgrade sets)", 1,
          "market family", E2_AFTER,
          example_buyers="PSM (Hanwha; printed GTOP7 row-1 vanes), EthosEnergy, Sulzer, MTU Maintenance, Chromalloy, Allied Power Group; "
                         "their customers such as Vistra (Ontelaunee)",
          unit_counted="row-1 segments a year sold by non-OEM suppliers",
          price_am=(25000, 50000, 90000), price_conv=(25000, 50000, 90000),
          evidence="examples primary; share estimate", status="estimate", sources="epri_psm_2025;energy_anchors;edison_e2",
          method="est.: 35 % of replacement sets x segments per set. Price est.: 30-50 % below OEM spare prices (edison_e2, trade press)"),
        r("E2-cooled-vane", "foundries and AM suppliers", "maker for others (subset; not added)", 0, "market family", (50, 300, 1500),
          example_buyers="foundries: Howmet, Precision Castparts, Doncasters, CPP (GE Aerospace), Chromalloy; printed: Siemens Energy "
                         "(Finspang), PSM, Baker Hughes, and alloy licensors (Alloyed, Oerlikon, Carpenter, ATI)",
          unit_counted="printed row-1 segments a year (the printed share of the rows above)",
          evidence="examples primary; count estimate", status="estimate", sources="epri_psm_2025;navrotsky2025;energy_anchors",
          method="est.: a few engines a year take printed row-1 vanes (PSM's multiple installations; Siemens and Baker Hughes field "
                 "validation) x 22-32 segments: 50-1,500, about 1 % of the mid total (Edison: under 5 % of replacements, est.)"),
    ]


# =====================================================================================================================
# N2-irradiation-capsule
# =====================================================================================================================
N2 = dict(part_id="N2-irradiation-capsule", part_short="irradiation-test capsule", counted_short="test-reactor capsules, US, any route",
          part="Irradiation-test capsules; stand-in: ORNL LPBF 316H HFIR rabbit (thin-wall housing and two printed end caps, 64 x 11 x 11 mm; "
               "NUC-P058, grade B; prints whole on FT-1 lying down, in 316L today and 316H from the atomizer)",
          market_family="capsules that hold specimens in US test reactors (HFIR rabbits, ATR drop-in and instrumented capsules, MITR "
                        "in-core capsules), any route and alloy",
          material="316H and 316L (printed); conventional: machined 6061 aluminum or stainless with welded end caps; also molybdenum, TZM, vanadium alloys")
N2_HFIR, N2_ATR, N2_MITR = (150, 350, 600), (40, 100, 200), (2, 5, 10)
N2_TOT = tuple(a + b + c for a, b, c in zip(N2_HFIR, N2_ATR, N2_MITR))


def n2_rows():
    base = {k: N2[k] for k in ("part_short", "counted_short", "part", "market_family", "material")}
    return [
        r("N2-irradiation-capsule", "all (total)", "total", "", "market family", N2_TOT, **base,
          example_buyers="test-reactor operators ORNL (HFIR), INL (ATR, TREAT) and MIT (MITR), who design and build the capsules; paid for "
                         "by DOE programs (NSUF, AMMT, AFC, ART) and by industry users (fuel vendors, advanced-reactor developers)",
          incumbent_supplier_process="Machined and welded in national-laboratory shops (most HFIR rabbits are machined aluminum) and at MIT; "
                                     "printed 316H and 316L rabbits at ORNL (40 on one plate), accepted through HFIR's experiment safety basis",
          unit_counted="capsules inserted a year in US test reactors (HFIR, ATR, MITR), any route and alloy",
          price_am="auto", price_conv="auto", lead_am=(2, 6), lead_conv=(8, 26),
          qual_difficulty_1to5=2,
          qual_route="the reactor operator's experiment safety basis (HFIR experiment authorization, ATR experiment safety analysis), NQA-1 "
                     "fabrication records, pressure-boundary analysis and burst or proof tests; no ASME code case (ORNL qualified printed "
                     "316H rabbits this way; the draft ASME III-5 code case for LPBF 316H covers structural uses)",
          evidence="HFIR count primary (ORNL); ATR and MITR counts and every price are estimates", status="sourced (HFIR); estimate (rest)",
          sources="anchors_next;anchor_inputs;fission_anchors;ornl_tm_2025_3953;ornl_capsules_2025;doe_atr_facts;inl_irradiation_2024;mit_nrl_incore;edison_n2;list2025;petrie2017;synthesis_checks",
          method="units est.: HFIR 150 / 350 / 600 + ATR 40 / 100 / 200 + MITR 2 / 5 / 10 = 192 / 455 / 810. Price: the unit-weighted "
                 "mean of the three reactor rows at each level (arithmetic below). Lead est.: weeks for a printed plate of 40 against "
                 "months of machining, welding and records (ORNL printed 20 sets of 316L capsule parts in 17 hours, list2025; FeCrAl "
                 "rabbits took 3 months from assembly to insertion in 2017, edison_n2)",
          notes="Small market by money; its value is what the capsules carry (NSUF reactor-access awards average about $1.2 million each). "
                "The printable share today is the steel high-temperature capsules; most HFIR rabbits are aluminum."),
        r("N2-irradiation-capsule", "test-reactor operators: ORNL (HFIR)", "end buyer and maker", 1, "exact part class", N2_HFIR,
          example_buyers="ORNL's HFIR irradiation engineering group (rabbits and target-region capsules); users from DOE programs, "
                         "universities and industry",
          unit_counted="HFIR rabbits a year (hydraulic-tube and target-region)",
          price_am=(500, 1500, 3000), price_conv=(1000, 2500, 5000),
          evidence="high primary (up to about 600 a year); low and mid estimates; prices estimates", status="sourced (high); estimate (rest)",
          sources="ornl_tm_2025_3953;ornl_capsules_2025;fission_anchors;edison_n2;petrie2017",
          method="est. 150 / 350 / 600: 'as many as approximately 600 rabbits may be used in HFIR' a year (high), most aluminum; "
                 "Edison's estimate from documented campaigns of 6-18 rabbits each is 100-300 a year (low); the ceiling is 267 rabbit "
                 "positions x 7 cycles = 1,869 position-cycles a year (petrie2017). First draft used 300 / 450 / 600. Printed price est. "
                 "$500-3,000 (field: a 40-capsule plate is $20-95 a capsule of machine time; finishing, welding, CT and NQA-1 records cost "
                 "more); conventional est. $1,000-5,000"),
        r("N2-irradiation-capsule", "test-reactor operators: INL (ATR, TREAT)", "end buyer and maker", 1, "market family", N2_ATR,
          example_buyers="INL's ATR experiment design and fabrication groups; NSUF and DOE program users (AFC, ART, AMMT); TREAT "
                         "static capsules",
          unit_counted="ATR drop-in and instrumented capsules and TREAT capsules inserted a year",
          price_am=(10000, 30000, 100000), price_conv=(10000, 40000, 120000),
          evidence="positions and cycles primary; capsule counts and prices estimates", status="estimate",
          sources="doe_atr_facts;inl_irradiation_2024;ornl_tm_2026_4722;edison_n2",
          method="est.: 77 test positions (9 flux traps and 68 reflector positions), at power about 200-250 days a year in four to six "
                 "cycles (ceiling 77 x 6 = 462 position-cycles, edison_n2); capsules often stay 1-4 cycles and many "
                 "experiments hold several capsules: 40-200 inserted a year. Price est. $10K-120K a capsule (larger, longer, often "
                 "instrumented). No printed ATR capsule yet: printed 316H liners went to ATR in FY2026"),
        r("N2-irradiation-capsule", "test-reactor operators: MIT (MITR)", "end buyer and maker", 1, "market family", N2_MITR,
          example_buyers="MIT Nuclear Reactor Laboratory (an NSUF partner facility); users such as Westinghouse (AM 718 specimens for the "
                         "AMBN), Kairos Power, TerraPower",
          unit_counted="MITR in-core capsules and sample assemblies a year",
          price_am=(10000, 25000, 50000), price_conv=(10000, 30000, 60000),
          evidence="capacity primary; counts and prices estimates", status="estimate", sources="mit_nrl_incore;fission_anchors;edison_n2",
          method="est.: up to three in-core facilities at once, each experiment months long: 2-10 capsules a year (ceiling 3 "
                 "positions x 4.7 cycles = 14 position-cycles a year, edison_n2)"),
        r("N2-irradiation-capsule", "DOE programs that fund irradiations", "funder (not added; units are experiments)", 0, "market family",
          (10, 20, 40),
          example_buyers="Nuclear Science User Facilities (NSUF; $34.5M FY2025, $45.5M FY2026), Advanced Materials and Manufacturing "
                         "Technologies (AMMT; $14.1M FY2025), Advanced Fuels Campaign, Advanced Reactor Technologies, NEUP, GAIN vouchers",
          unit_counted="irradiation experiments funded a year (each holds one or more capsules)",
          price_am=(500000, 1200000, 3000000),
          evidence="budgets and award totals primary; experiment count estimate", status="sourced (budgets); estimate (count)",
          sources="doe_fy2026_ne;ans_nsuf_2026;doe_rte_2025;nsuf_rte_2026",
          method="est.: NSUF reactor-access awards about six a year at about $1.2M each ($7.2M over six in FY2025), plus program "
                 "irradiations (AMMT, AFC, ART); rapid-turnaround awards (52 in FY2025, about $60K each) are mostly examination, not "
                 "irradiation. 'price' here is the cost of one experiment"),
        r("N2-irradiation-capsule", "AM makers of capsules", "maker (subset; not added)", 0, "exact part class", (40, 100, 200),
          example_buyers="ORNL Manufacturing Demonstration Facility (printed 316H and 316L rabbits and liners); a qualified outside maker "
                         "would sell to the operators above",
          unit_counted="printed capsules and liners a year",
          evidence="examples primary; count estimate", status="estimate", sources="ornl_capsules_2025;ornl_tm_2026_4722",
          method="est.: one to five 40-capsule plates a year"),
    ]


# =====================================================================================================================
# I3-patient-specific
# =====================================================================================================================
I3 = dict(part_id="I3-patient-specific", part_short="patient-specific CMF plate", counted_short="patient-specific metal implants, US",
          part="Patient-specific implants; stand-in: KLS Martin IPS mandible reconstruction plate (CP Ti or Ti-6Al-4V, 89.6 x 29.9 x 2.5 mm; "
               "IMP-P259, grade B; geometry prints whole on FT-1 in 316L; the titanium part on a partner machine)",
          market_family="patient-specific printed metal implants in the US: mandible reconstruction plates, orbital and midface "
                        "implants, cranial plates, and printed talus replacements (HDE)",
          material="CP Ti and Ti-6Al-4V (CMF); CoCr and Ti with TiN coating (talus)")
I3_MAND, I3_ORB, I3_CRAN, I3_TAL = (500, 1200, 3000), (200, 600, 1500), (100, 300, 750), (50, 150, 400)
I3_TOT = tuple(a + b + c + d for a, b, c, d in zip(I3_MAND, I3_ORB, I3_CRAN, I3_TAL))


def i3_rows():
    base = {k: I3[k] for k in ("part_short", "counted_short", "part", "market_family", "material")}
    return [
        r("I3-patient-specific", "all (total)", "total", "", "market family", I3_TOT, **base,
          example_buyers="US hospitals (head and neck, oral and maxillofacial, neurosurgery and foot and ankle services), case by case, "
                         "from KLS Martin, J&J DePuy Synthes (TRUMATCH, with Materialise), Stryker, Materialise, 3D Systems, Meticuly, "
                         "restor3d and Paragon 28 (Zimmer Biomet); the US Army's 3D Medical Applications Center makes cranial plates for "
                         "military hospitals (K253116)",
          incumbent_supplier_process="Designed from the patient's CT by the maker's engineers and printed by LPBF (titanium) one at a time, "
                                     "in-house (KLS Martin, Materialise, restor3d) or by contract printers; the conventional route is a "
                                     "stock plate bent by hand in surgery, or hand-shaped titanium mesh",
          unit_counted="patient-specific metal implants a year in the US, any maker (sum of the four indications)",
          price_am="auto", price_conv="auto", lead_am=(1.5, 4), lead_conv=(0, 1),
          qual_difficulty_1to5=4,
          qual_route="510(k) for a patient-matched design envelope (FDA's 2017 AM guidance), then per-part verification that each "
                     "implant falls inside it; HDE for the talus devices (H200001, H230003); ISO 10993, ASTM F67/F136/F3001",
          evidence="HDE cap and holders primary; every count and price an estimate (no national count or public price)", status="estimate",
          sources="anchors_next;implants_anchors;anchor_inputs;fda_hde;fda_h200001;fda_h230003;cranioplasty_cost;vsp_cost_model;acs_2025;fda_am_2017;edison_i3;do2023;kormi2026;peel2022;materialise_2025;synthesis_checks",
          method="units est.: mandible 500 / 1,200 / 3,000 + orbit and midface 200 / 600 / 1,500 + cranial 100 / 300 / 750 + talus "
                 "50 / 150 / 400 = 850 / 2,250 / 5,650 (first draft: 1,350 / 3,750 / 8,400; Edison's lower printed shares cut it). Price est.: set per indication and averaged weighted by units (arithmetic below); "
                 "the conventional mean leaves out the talus, which has no device alternative. Conventional: a stock plate $1K-5K plus "
                 "bending in surgery. Lead: 1.5-4 weeks from CT to implant (DePuy Synthes about 15 days, Stryker 14 working days, KLS "
                 "Martin 12-22 days, peel2022; 10 business days at one US center) against stock off the shelf",
          notes="The synthesis used 500-8,000 (8,000 is the HDE cap per indication). This row counts four indications separately; all "
                "four counts are estimates, and a national count of patient-specific CMF implants is the main gap left. Upper bound: "
                "Materialise, one of the largest makers (it prints DePuy Synthes' TRUMATCH implants), reports about 60,000 patients a "
                "year helped with all its patient-specific models, guides and implants (materialise_2025; scope not stated)."),
        r("I3-patient-specific", "hospitals: mandible reconstruction", "end buyer", 1, "exact part class", I3_MAND,
          example_buyers="academic head and neck centers (in the region: Huntsman Cancer Institute, University of Utah Health, University "
                         "of Colorado); makers KLS Martin (IPS), DePuy Synthes (TRUMATCH), Stryker",
          unit_counted="patient-specific mandible reconstruction plates a year (US)",
          price_am=(5000, 8000, 15000), price_conv=(1500, 3000, 5000),
          evidence="cancer incidence primary; fractions estimates", status="estimate", sources="acs_2025;vsp_cost_model;edison_i3;lawless2022",
          method="est.: about 59,660 oral cavity and pharynx cancers a year (ACS 2025) x 5-10 % needing a segmental mandibulectomy with "
                 "bony reconstruction = 3,000-6,000, plus osteoradionecrosis, trauma and benign tumors (Edison: 3,000-5,000 a year); "
                 "15-50 % with an implanted printed plate rather than a stock plate bent on a printed model (Edison: 10-30 %): "
                 "500 / 1,200 / 3,000. Price est. $5K-15K a case (Edison's screening range; no public US price); VSP saves about "
                 "67 OR minutes, $3,200 a case (lawless2022). Orthognathic patient-specific plates are not counted"),
        r("I3-patient-specific", "hospitals: orbital and midface", "end buyer", 1, "market family", I3_ORB,
          example_buyers="oral and maxillofacial and plastic surgery services; makers KLS Martin, Materialise, Stryker, DePuy Synthes",
          unit_counted="patient-specific orbital floor, wall and midface implants a year (US)",
          price_am=(1000, 4000, 8000), price_conv=(700, 1500, 4000),
          evidence="one public price (Finland, 2026); counts estimates", status="sourced (low prices); estimate (rest)",
          sources="implants_anchors;edison_i3;kormi2026",
          method="est.: 15,000-20,000 orbital fracture repairs a year in the US (Edison's working estimate) x 1-5 % with a printed "
                 "patient-specific implant = 150-1,000, plus midface: 200 / 600 / 1,500. Price: a Finnish hospital paid EUR 917.60 "
                 "(about $1,000) for a patient-specific titanium orbital implant against EUR 667.60 for a preformed stock plate "
                 "(kormi2026; the low prices); US prices est. several times higher (US stock orbital implants ranged $70-7,718 in "
                 "one 2013-2016 study)"),
        r("I3-patient-specific", "hospitals: cranial plates", "end buyer", 1, "market family", I3_CRAN,
          example_buyers="neurosurgery services; makers CG Bio (K252251), Cusmedi (K254222), the US Army 3D MAC (K253116), and custom PEEK "
                         "makers as the incumbent",
          unit_counted="printed patient-specific titanium cranial plates a year (US)",
          price_am=(5000, 10000, 20000), price_conv=(1500, 3000, 5000),
          evidence="cost study primary (Canada); count estimate", status="estimate", sources="cranioplasty_cost;implants_anchors;edison_i3;do2023",
          method="est.: about 1,344 adult elective post-stroke and post-TBI cranioplasties a year (HCUP NRD 2015-2018, do2023; a "
                 "floor), about 2,000-3,000 with all indications (est.), x 5-25 % printed titanium (Edison: 5-15 %) = 100 / 300 / 750 "
                 "(first draft: 200 / 600 / 1,500). Printed titanium is a minority of custom cranial implants (PEEK leads). The Canadian study's custom titanium "
                 "cranioplasty cost about US$10,000 more than hand-shaped mesh (2014-15 costs), an upper bound on the implant's price"),
        r("I3-patient-specific", "hospitals: talus replacement (HDE)", "end buyer", 1, "market family", I3_TAL,
          example_buyers="foot and ankle surgeons; holders Paragon 28 (Englewood CO, now Zimmer Biomet; H200001) and restor3d (Durham NC; H230003)",
          unit_counted="printed total talus replacements a year (US)",
          price_am=(15000, 25000, 35000),
          evidence="HDE holders and cap primary; distribution not published; count and price estimates", status="estimate",
          sources="fda_hde;fda_h200001;fda_h230003;implants_anchors",
          method="est.: avascular necrosis and collapse of the talus is rare; each post-approval study enrolls about 50 patients. The "
                 "annual distribution number is not public: FDA sets it at devices per patient per year x 8,000, so at most 8,000 for a "
                 "one-per-patient talus, far above use. Conventional route: fusion or allograft, no device"),
        r("I3-patient-specific", "CMF device makers and contract printers", "maker (not added)", 0, "market family", I3_TOT,
          example_buyers="KLS Martin, Materialise (also prints TRUMATCH for DePuy Synthes), Stryker, 3D Systems, Meticuly, CG Bio, Cusmedi, "
                         "restor3d, Paragon 28 (Zimmer Biomet), the US Army 3D MAC",
          unit_counted="the same implants, counted at their makers",
          price_am=(800, 1500, 3000),
          evidence="estimate", status="estimate", sources="implants_anchors",
          method="est.: printing and finishing cost per implant about $800-3,000; most of the price pays for per-patient design and "
                 "verification, which is what a twin over the design envelope would cut"),
    ]


# =====================================================================================================================
# N1-debris-filter
# =====================================================================================================================
N1 = dict(part_id="N1-debris-filter", part_short="debris-filter bottom nozzle", counted_short="bottom nozzles and lower tie plates, world",
          part="Debris-filtering bottom nozzles and BWR lower tie plates; stand-in: Westinghouse additively manufactured bottom nozzle "
               "(AMBN, Alloy 718; NUC-P001, grade C; full-size filter strip geometry on FT-1 in 316L; the Alloy 718 part on a "
               "partner machine)",
          market_family="one bottom nozzle (PWR, VVER) or lower tie plate with debris filter (BWR) on every fuel assembly loaded, "
                        "worldwide, any route",
          material="Alloy 718 (AMBN); conventional: 304 stainless nozzle with Alloy 718 or stainless filter plates")
N1_PWR, N1_BWR, N1_ROW = (3000, 3130, 3300), (3800, 4000, 4200), (10100, 11900, 13700)
N1_TOT = tuple(a + b + c for a, b, c in zip(N1_PWR, N1_BWR, N1_ROW))


def n1_rows():
    base = {k: N1[k] for k in ("part_short", "counted_short", "part", "market_family", "material")}
    return [
        r("N1-debris-filter", "all (total)", "total", "", "market family", N1_TOT, **base,
          example_buyers="utilities, choosing debris features at each reload, from the fuel vendors Westinghouse, Framatome and Global "
                         "Nuclear Fuel (US) and TVEL, KEPCO NF, CNNC, Mitsubishi Nuclear Fuel, NFI, ENUSA and INB; in the region, Arizona "
                         "Public Service (Palo Verde: three units, about 200 assemblies a year, Westinghouse fuel)",
          incumbent_supplier_process="Made by the fuel vendors in their fabrication plants (Westinghouse Columbia SC, Framatome Richland WA, "
                                     "GNF Wilmington NC): cast or machined 304 stainless nozzles with drilled or etched filter plates. "
                                     "Printed: Westinghouse AMBN (Alloy 718, 8 lead use assemblies since 2024) and VVER-440 flow plates "
                                     "(more than 1,500 since 2023), Westinghouse StrongHold and Framatome printed BWR filters",
          unit_counted="bottom nozzles and lower tie plates loaded a year worldwide (one per fuel assembly), any route",
          price_am="auto", price_conv="auto", lead_am=(6, 12), lead_conv=(12, 26),
          qual_difficulty_1to5=5,
          qual_route="10 CFR 50 Appendix B quality program; design change under 10 CFR 50.59 with lead use assemblies for several cycles "
                     "and post-irradiation examination before region reloads (AMBN: first LUAs 2024, PIE 2025, region-reload readiness "
                     "targeted for 2028); vendor material specifications; NRC advanced manufacturing guidance",
          evidence="US loading primary (EIA); world total, prices and lead times estimates; assembly prices checked against two public "
                   "fuel contracts", status="sourced (US units); estimate (world, prices)",
          sources="anchors_next;anchor_inputs;fission_anchors;eia_snf_tab2;eia_snf_tab3;wna_fab;wna_econ;ambn_flysheet;gnf_columbia;stp_westinghouse;iaea_fuel_failures;ans_nn_2010;power_eng_2012;epri_mta_nf004;nei_2009;edison_n1;edison_n1_r2;wec_ambn_2024;rudling2024;faulkner2022;shropshire2009;klinger2003;synthesis_checks",
          method="units: US PWR 3,130 + US BWR 4,000 (EIA core sizes x 2010-2017 discharge rates, fleet of 2026) + rest of world 11,900 "
                 "(field: about 19,000 worldwide) = 19,030 mid. Price est.: 3-10 % of an assembly's fabrication cost (WNA $300/kgU: about "
                 "$132K a PWR and $54K a BWR assembly) gives $4K-13K a PWR nozzle and $1.6K-5.4K a BWR tie plate. Rest-of-world rows take "
                 "the US PWR and BWR prices in the world's PWR:BWR mix; the total is the unit-weighted mean (arithmetic below); printed "
                 "Alloy 718 est. dearer than cast 304. Two public contracts agree with the WNA basis: Columbia's GNF reloads at about $90M for five (est. "
                 "$72K an assembly) and South Texas's Westinghouse fabrication at about $250M through license end (est. $96K an assembly "
                 "in 2000 dollars), and so does INL's cost basis: $200-300/kgU for PWR and $250-350/kgU for BWR fabrication (2007 USD), "
                 "about $115-138K a PWR assembly (shropshire2009). Edison puts the bottom nozzle at 1-5 % of fabrication cost "
                 "($1K-7K), below this row's 3-10 %; neither share has a primary source. Edison's own reload arithmetic gives "
                 "4,900-7,800 US and 17,000-28,000 world assemblies a year, consistent with these rows",
          notes="Lead time matters little: fuel is ordered 18-24 months before a reload. The value is fewer debris failures (debris "
                "fretting caused 33.7 % of identified PWR and 66 % of BWR failures in 2011-2015, rudling2024; the US fleet had 2-5 PWR and "
                "4-7 BWR cores a year with failed rods in 2014-2019, debris the main cause, faulkner2022; Framatome reported no debris "
                "failures in PWR fuel with its filtering bottom nozzles, klinger2003)."),
        r("N1-debris-filter", "utilities: US PWR", "end buyer (at each reload)", 1, "exact part class", N1_PWR,
          example_buyers="Southern Nuclear (Farley: AMBN lead test assemblies, 2024; Vogtle), Arizona Public Service (Palo Verde), "
                         "STP Nuclear Operating Co. (South Texas), Vistra (Comanche Peak), Evergy (Wolf Creek), PG&E (Diablo Canyon), Duke, "
                         "Dominion, Constellation, TVA; see data/n1_buyers.csv",
          unit_counted="PWR bottom nozzles loaded a year in the US",
          price_am=(4000, 10000, 20000), price_conv=(4000, 7000, 13000),
          evidence="EIA core sizes and discharges primary; 2026 fleet arithmetic", status="sourced (derived)",
          sources="eia_snf_tab2;eia_snf_tab3;ambn_flysheet;farley_ltas",
          method="2026 PWR fleet: 63 PWRs with 11,534 core assemblies at end-2017, less TMI-1, Indian Point 2 and 3 and Palisades "
                 "(767), plus Vogtle 3 and 4 (314) = 11,081 x 0.282 a year (3,256 discharged / 11,534, 2010-2017) = 3,125, rounded to "
                 "3,130; low and high +-5 %"),
        r("N1-debris-filter", "utilities: US BWR", "end buyer (at each reload)", 1, "market family", N1_BWR,
          example_buyers="Energy Northwest (Columbia: GNF), Nebraska Public Power District (Cooper: GNF), Constellation, TVA (Browns Ferry), "
                         "Entergy, Xcel Energy",
          unit_counted="BWR lower tie plates (with debris filters) loaded a year in the US",
          price_am=(1600, 3500, 5400), price_conv=(1600, 3750, 5400),
          evidence="EIA primary; arithmetic", status="sourced (derived)", sources="eia_snf_tab2;eia_snf_tab3;gnf_columbia;gnf_cooper",
          method="2026 BWR fleet: 31 BWRs with 21,516 core assemblies at end-2017, less Oyster Creek, Pilgrim and Duane Arnold (1,508) = "
                 "20,008 x 0.200 a year (4,305 / 21,516) = 4,003, rounded to 4,000"),
        r("N1-debris-filter", "utilities: rest of world", "end buyer (at each reload)", 1, "market family", N1_ROW,
          example_buyers="EDF, KHNP, CGN and CNNC, Rosatom's customers (VVER), Kansai, Vattenfall (Ringhals: Framatome printed filter 2024), "
                         "TVO (Olkiluoto 2: StrongHold printed filter 2022), OKG (Oskarshamn 3)",
          unit_counted="bottom nozzles and lower tie plates loaded a year outside the US",
          price_am=(3500, 8700, 17100), price_conv=(3500, 6350, 11500),
          evidence="estimate from fuel tonnage", status="estimate", sources="fission_anchors;wna_fab",
          method="est.: about 19,000 worldwide (WNA's 7,000 t a year of LWR fuel split by BWR share at 0.44 tU per PWR and 0.18 tU per "
                 "BWR assembly) less the US 7,130 = 11,900; low and high +-15 %. Price est.: about 80 % PWR and VVER and 20 % BWR by "
                 "assembly count outside the US, at the US rows' prices: mid 0.8 x $10K + 0.2 x $3.5K = $8.7K printed and 0.8 x $7K + "
                 "0.2 x $3.75K = $6.35K conventional"),
        r("N1-debris-filter", "fuel vendors", "maker (sells the assembly; not added)", 0, "market family", N1_TOT,
          example_buyers="Westinghouse (PWR, VVER and BWR; Columbia SC 1,600 t/yr), Framatome (Richland WA 1,200 t/yr), Global Nuclear "
                         "Fuel (BWR; Wilmington NC 1,000 t/yr); outside the US TVEL, KEPCO NF, CNNC, MNF, NFI, ENUSA, INB",
          unit_counted="the same nozzles, counted at the vendors that make them or buy them from machine shops",
          evidence="plants and capacities primary (WNA)", status="sourced (vendors)", sources="wna_us_fuel;wna_fab",
          method="the vendor makes or buys the nozzle and licenses the assembly design; the utility picks debris features at reload"),
        r("N1-debris-filter", "AM suppliers", "maker (subset; not added)", 0, "market family", (300, 600, 1000),
          example_buyers="Westinghouse (AMBN; VVER-440 flow plates; StrongHold), Framatome, NUCOBAM, KEPCO NF and CNNC development parts",
          unit_counted="printed nozzles, filters and flow plates a year",
          evidence="examples primary; count estimate", status="estimate", sources="ambn_flysheet;fission_anchors",
          method="est.: VVER-440 flow plates more than 1,500 since 2023 (about 500 a year) + lead use assemblies; region reloads of "
                 "AMBN (about 60-90 assemblies each) would add hundreds a year after 2028"),
        r("N1-debris-filter", "utilities: Intermountain West (Arizona Public Service, Palo Verde)", "end buyer (subset of US PWR; not added)", 0,
          "exact part class", (190, 204, 220),
          example_buyers="Arizona Public Service (operator of Palo Verde 1-3 for its co-owners); fuel by Westinghouse, with Framatome "
                         "fuel licensed as a second source (requested 2018)",
          unit_counted="bottom nozzles loaded a year at Palo Verde",
          price_am=(4000, 10000, 20000), price_conv=(4000, 7000, 13000),
          evidence="core size primary (EIA); vendor primary (WNN, APS letter); rate derived", status="sourced (derived)",
          sources="eia_snf_tab2;eia_snf_tab3;wnn_palo_verde;aps_nrc_2019",
          method="3 units x 241 assemblies x 0.282 a year = 204"),
    ]


ROWS_BY_PART = [e1_rows, i1_rows, e2_rows, n2_rows, i3_rows, n1_rows]

# Yearly benefit of a qualified new alloy or process (mid), with its arithmetic. Computed values are checked in build.
BENEFIT = {
    "E1-h2-burner": (round(E1_AFTER[1] * 15000 * 0.10),
                     "est.: a printable burner alloy with more oxidation and creep margin than IN718 or Hastelloy X at hydrogen tip "
                     "temperatures cuts replacements and tip rebuilds by 10 %: 0.10 x (10,100 x $15K aftermarket spend) = $15.2M/yr; "
                     "the value of making 100 % hydrogen micromix burners possible at all is not counted"),
    "I1-interbody-cage": (round(38 * 0.5 * 100000 + 0.01 * I1_PRINTED[1] * 3000),
                          "est.: (a) line extensions: 38 printed-cage 510(k) clearances a year (2020-2026 mean of the cataloged products) "
                          "x 50 % that a twin over the design envelope spares a new worst-case test set x $100K (ASTM F2077 and F2267 "
                          "set; Edison's test-package estimate is $50-250K) = $1.9M; (b) a lattice or alloy that cuts revisions and "
                          f"subsidence worth 1 % of printed-cage spend ({I1_PRINTED[1]:,} x $3K) = ${0.01 * I1_PRINTED[1] * 3000 / 1e6:.2f}M; "
                          f"total ${(1.9e6 + 0.01 * I1_PRINTED[1] * 3000) / 1e6:.2f}M/yr"),
    "E2-cooled-vane": (round(40 * 3 * 6000 * 40),
                       "est.: a crack-free printable alloy near 50 % gamma prime lets printed in-wall-cooled vanes go to row 1: 40 "
                       "engines a year (about 6 % of the 700 replacement sets) each gain about 3 MW (Siemens' printed vane 1 saved more than "
                       "20 % of its cooling air; PSM's printed-vane upgrade added about 10 MW of gas-turbine output) for 6,000 h at "
                       "$40/MWh (EIA's demand-weighted forecast for its 11 wholesale hubs in 2025, eia_wholesale_2025) = $28.8M for "
                       "each year's adopters"),
    "N2-irradiation-capsule": (round(20 * 1200000 * 0.10),
                               "est.: capsules printed in the candidate alloy are also specimens, and print in weeks: 10 % more data or "
                               "time from 20 irradiation experiments a year at about $1.2M each = $2.4M/yr"),
    "I3-patient-specific": (round(I3_TOT[1] * 1500),
                            "est.: per-part design and verification engineering cut by $1,500 an implant (an envelope check from "
                            f"in-process data instead of manual review) x {I3_TOT[1]:,} implants = ${I3_TOT[1] * 1500 / 1e6:.2f}M/yr"),
    "N1-debris-filter": (round(21 * 0.3 * 2000000),
                         "est.: about 21 debris-related failed assemblies a year worldwide x 30 % avoided by a finer filter that a "
                         "qualified strut-scale alloy and process allow x $2M each (power suppression, inspections and lost fuel value) "
                         "= $12.6M/yr. Count: the IAEA's 490 failed PWR and 137 failed BWR assemblies in 2006-2015 (iaea_fuel_failures) "
                         "x the debris share of identified causes (PWR about 26 % over the decade, from 13.9 % in 2006, 19.5 % in "
                         "2007-2010 and 33.7 % in 2011-2015; BWR 61.8 %) = 49 x 0.26 + 13.7 x 0.618 = 12.7 + 8.5 = 21 a year. WWER-1000s "
                         "are left out (21.5 failures per 1,000 discharged assemblies, mostly debris), and US rates have fallen since "
                         "2015 (faulkner2022). The 30 % is an estimate, and likely low. In Westinghouse's tests its printed nozzle "
                         "caught 96 % of debris against 65 % for its conventional one (wec_ambn_2024), so the debris getting past the "
                         "nozzle falls from 35 % to 4 %. No in-reactor data are public yet, though, and some debris reaches the rods "
                         "from the side (edison_n1_r2). The $2M is "
                         "sourced: EPRI puts the cost avoided by preventing a fuel failure at $1-5M (epri_mta_nf004), and leaking rods "
                         "cost Watts Bar about $2M in startup limits (nei_2009). Other estimates run higher: $1.4-12.3M a failure for "
                         "utility and vendor together (Rudling and Patterson 2015, via edison_n1_r2), about $10M for a mid-cycle outage "
                         "(power_eng_2012), and up to $80M for one utility (EPRI, ans_nn_2010)"),
}

# Placeholder qualification cost (USD) and calendar time (days), low and high, used until thread 3 (issue 638) lands its file.
# Estimates from the field files and the qualification routes above; replaced in build_part_volumes.py when thread 3's
# summary is readable from its branch.
QUAL_PLACEHOLDER = {
    "E1-h2-burner": (500000, 3000000, 365, 1095),
    "I1-interbody-cage": (300000, 1500000, 180, 550),
    "E2-cooled-vane": (2000000, 10000000, 1095, 2920),
    "N2-irradiation-capsule": (100000, 500000, 180, 550),
    "I3-patient-specific": (500000, 2000000, 270, 730),
    "N1-debris-filter": (5000000, 20000000, 1460, 2555),
}
QUAL_PLACEHOLDER_NOTE = {
    "E1-h2-burner": "rig campaign per hydrogen step plus engine validation, 1-3 years (est.)",
    "I1-interbody-cage": "510(k) with a worst-case mechanical and biocompatibility set, 6-18 months (est.)",
    "E2-cooled-vane": "multi-year creep-rupture plus a field hot-gas-path interval, 3-8 years (est.)",
    "N2-irradiation-capsule": "experiment safety basis, burst tests and NQA-1 records, 6-18 months (est.)",
    "I3-patient-specific": "design-envelope 510(k) with per-part verification plan, 9-24 months (est.)",
    "N1-debris-filter": "materials work before LUAs plus LUAs to region reload: 4-7 years (AMBN: LUAs 2024 to 2028 readiness)",
}


def load(sources, rows):
    sources.update(SOURCES)
    for fn in ROWS_BY_PART:
        rows.extend(fn())


# =====================================================================================================================
# Supporting tables (written to data/ by build_part_volumes.py)
# =====================================================================================================================
# E1: US gas-turbine units with announced hydrogen plans or tests (EIA's list of 2024-09-12, with turbine models from
# OEM pages). cans_per_unit is sourced where a source is given, else an estimate (est.).
E1_US_H2_FLEET = [
    # plant, owner, state, turbine, units, cans_per_unit, cans_source, h2, kind, status, sources
    ("IPP Renewed (Intermountain Power Project)", "Intermountain Power Agency (LADWP majority off-taker)", "UT", "Mitsubishi M501JAC", 2, 16,
     "MHI product page", "30 % at start; 100 % by 2045", "new unit", "delivered 2023; replaces 1,800 MW of coal", "mhi_ipp;mhi_m501j;eia_h2_2024"),
    ("Orange County Advanced Power Station", "Entergy Texas", "TX", "Mitsubishi M501JAC (trade press)", 2, 16, "MHI product page",
     "up to 30 % (trade press)", "new unit", "operation expected mid-2026", "eia_h2_2024;mhi_m501j"),
    ("Magnolia Power", "Kindle Energy (Blackstone)", "LA", "GE 7HA.03", 1, 12, "est.", "up to 50 %", "new unit",
     "commercial operation February 2026", "ge_magnolia;pgj_magnolia;eia_h2_2024"),
    ("Long Ridge Energy Generation", "Long Ridge Energy", "OH", "GE 7HA.02", 1, 12, "est.", "5 % test (March 2022); path to 100 %",
     "new unit", "operating", "ge_longridge;eia_h2_2024"),
    ("Scattergood Generating Station units 1 and 2", "LADWP", "CA", "not found", 2, 12, "est.", "30 %, possibly 100 % later",
     "new unit", "planned by December 2029", "eia_h2_2024"),
    ("DeBary peaker", "Duke Energy Florida", "FL", "GE 7E", 1, 10, "est.", "up to 100 % (green hydrogen system)", "retrofit",
     "upgrade under way (2024)", "ge_debary;eia_h2_2024"),
    ("Jack McDonough", "Georgia Power", "GA", "Mitsubishi M501G", 1, 16, "est.", "up to 20 % (test, June 2022)", "retrofit test",
     "tested", "eia_h2_2024"),
    ("Brentwood", "New York Power Authority", "NY", "GE LM6000", 1, 30, "est.", "5 % to 44 % (test, September 2022)", "retrofit test",
     "tested", "eia_h2_2024"),
    ("Hillabee Generating Station", "Constellation", "AL", "Siemens SGT6-6000G (one of two units tested)", 1, 16, "est.",
     "up to 38.8 % (test, 2023)", "retrofit test", "tested on unaltered combustion hardware", "eia_h2_2024;harper2024"),
]

# N1: buyer table, starting with the region's plant. Core sizes from EIA Table 2; assemblies a year = core x 0.282 (PWR) or
# 0.200 (BWR), the US 2010-2017 discharge rates (EIA Table 3 over the end-2017 cores). Fuel vendor only where a public source
# names it; otherwise "not found".
N1_BUYERS = [
    # plant, operator, state, type, nsss, units, core_each, vendor, vendor_source, region, note
    ("Palo Verde 1-3", "Arizona Public Service", "AZ", "PWR", "CE (System 80)", 3, 241, "Westinghouse; Framatome licensed as a second source",
     "wnn_palo_verde;aps_nrc_2019", "Intermountain West", "the region's only nuclear plant; largest US plant by output"),
    ("Columbia", "Energy Northwest", "WA", "BWR", "GE", 1, 764, "Global Nuclear Fuel (contract 2019-2027, five reloads, about $90M)",
     "gnf_columbia", "Pacific Northwest", "GNF2 fuel from Wilmington NC"),
    ("Cooper", "Nebraska Public Power District", "NE", "BWR", "GE", 1, 548, "Global Nuclear Fuel (lifetime reload contract)",
     "gnf_cooper", "Great Plains", ""),
    ("South Texas 1-2", "STP Nuclear Operating Co.", "TX", "PWR", "WE", 2, 193, "Westinghouse (fabrication through license end, 2000 contract)",
     "stp_westinghouse", "Texas", "contract dates from 2000; current status not checked"),
    ("Farley 1-2", "Southern Nuclear", "AL", "PWR", "WE", 2, 157, "Westinghouse (AMBN lead test assemblies, Q1 2024)",
     "farley_ltas;ambn_flysheet", "Southeast", "first plant with printed bottom nozzles"),
    ("Comanche Peak 1-2", "Vistra", "TX", "PWR", "WE", 2, 193, "Westinghouse (inferred: its 2023 license amendment applies Westinghouse's "
     "PAD5 fuel model)", "nrc_comanche_2023", "Texas", ""),
    ("Wolf Creek", "Wolf Creek Nuclear Operating Corp. (Evergy)", "KS", "PWR", "WE", 1, 193, "Westinghouse (VANTAGE+ design and Optimized "
     "ZIRLO in its core operating limits)", "nrc_wolfcreek_2019", "Great Plains", ""),
    ("Diablo Canyon 1-2", "PG&E", "CA", "PWR", "WE", 2, 193, "Westinghouse (17x17 fuel; ADOPT pellets proposed in 2025)", "nrc_diablo_2025",
     "California", "license extended to about 2030"),
]
