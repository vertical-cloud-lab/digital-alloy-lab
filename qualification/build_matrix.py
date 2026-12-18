"""Build qualification/test_matrix.csv: how each of the six anchor parts of DAL issue 568 gets qualified.

    python qualification/build_matrix.py          # writes test_matrix.csv, sources.csv and rates.csv

Edit the rows here, not the CSV. Thread 2 (renders, DAL issue 571) and thread 5 (byu-vcl issue 579, the
twin campaigns) read test_matrix.csv, so the file name and the column set (COLUMNS below) stay fixed.

Every cost and duration that does not come straight from a source is an estimate, and its row says how it
was made in `estimate_method`. Most are "count x unit rate" with the unit rates in RATES (written to
rates.csv with their sources), plus a fixed part for fixtures or setup; durations are lab queue plus run
time. Conventions:

* cost_low/high_usd and days_low/high are for the planned route (`route`, `specimens`), in 2026 US dollars.
* byu_or_outside is BYU, outside, or BYU+outside. For BYU+outside rows the low cost assumes BYU runs the
  test for development and screening, and the high cost assumes an accredited outside lab runs it for the
  record (qualification data usually need ISO/IEC 17025 or Nadcap accreditation and the customer's
  witness, which a university teaching and research lab does not have by default).
* specimens_a_basis / specimens_b_basis hold the counts a full A- or B-basis design-value program would
  need for that property; specimens_reduced holds the count for the reduced route named in `notes`
  (equivalence to an existing database, or a point design). For fatigue rows, where A- and B-basis are
  not defined, the three columns hold ASTM E739 replication levels (reliability, design allowables,
  research and development). "n/a" means the idea does not apply (part-level tests, inspections).
"""

import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

COLUMNS = [
    "part_id", "row_id", "level", "kind", "gate", "sequence", "test", "standard",
    "specimens", "specimens_unit", "specimens_a_basis", "specimens_b_basis", "specimens_reduced", "route",
    "cost_low_usd", "cost_high_usd", "days_low", "days_high", "byu_or_outside", "lab",
    "depends_on", "estimate_method", "source", "notes",
]

GATES = {
    "G1": "feedstock accepted (powder lots meet the material spec)",
    "G2": "process locked (machine qualified, parameters and heat treatment frozen: QMP or equivalent)",
    "G3": "design values in hand (allowables, equivalence or point-design values)",
    "G4": "part qualified (qualification-unit tests passed)",
    "G5": "approved for flight or service (certifying authority sign-off, first article, acceptance)",
}

# ---------------------------------------------------------------------------------------------
# Unit rates (2026 USD). out = accredited outside lab; byu = BYU internal (estimate: technician and
# student time at internal rates plus consumables and shop machining). Sources and methods in rates.csv.
# ---------------------------------------------------------------------------------------------
RATES = {
    "R-POWDER": dict(unit="powder lot", out=(1300, 2800), byu=(300, 900),
                     what="powder lot characterization: chemistry (ICP), O/N/H by inert gas fusion, PSD by laser diffraction, Hall flow, apparent and tap density, SEM morphology",
                     basis="sum of public list prices: laser-diffraction PSD $376 and bulk and tap density $243 (Micromeritics Particle Testing Authority list, archived 2025-03-18, https://web.archive.org/web/20250318141058/https://micromeritics.com/particle-testing/price-list/); ICP-OES $63.48 for 5 elements (UConn CESE, 2026) to ICP-MS $122 + $58 prep (UMass IALS FY27); O/N/H 1-2 analyzer hours at $75/h + $195/h staff (Texas A&M MCF, https://mcf.tamu.edu/fees); SEM 1 h at $175-235/h (Clemson EMF industry rates); Hall flow and apparent density have no public price (estimate $100-300); the high end adds an FT4 dynamic flow test, $757. BYU: ICP-MS and SEM at internal rates plus O/N/H and PSD sent out (estimate)"),
    "R-BUILD": dict(unit="build", out=(3000, 12000), byu=(150, 600),
                    what="one LPBF build of specimens or parts at a service bureau (machine time, powder, plate, removal); BYU column is an FT-1 build (argon, powder, labor)",
                    basis="estimate: 10-40 machine hours at $150-300/h plus powder, build plate and part removal; no public list price for a production LPBF build was found. BYU: argon, powder at feedstock cost, plate and one student-day (estimate)"),
    "R-HIP": dict(unit="furnace or HIP run", out=(1500, 6000), byu=(100, 400),
                  what="HIP run, or vacuum stress relief / solution heat treatment, at a heat-treat vendor",
                  basis="estimate: lot charge for a vendor HIP or vacuum heat-treat cycle; vendors quote per job and no public price was found. BYU: furnace time and argon or vacuum in BYU lab furnaces (estimate)"),
    "R-TEN": dict(unit="specimen", out=(200, 600), byu=(60, 200),
                  what="room-temperature tensile, ASTM E8/E8M, with specimen machining",
                  basis="$107 per specimen, test only (Western Michigan University industry price list, 2026, https://wmich.edu/construction-research/industrypriceoverview); $187-297 (Montana Tech CAMP); about $300 per coupon test in industry (Bhachu, Haftka and Kim, J. Aircraft 53(3), 2016, https://doi.org/10.2514/1.C033690); EUR 89-300 per sample + EUR 97 per order (Measurlabs); plus specimen machining $100-300 (estimate). BYU: frame time at internal rates (cf. $42-44/h internal at Univ. of Washington and Univ. of Utah) plus student or shop machining (estimate)"),
    "R-TEN-ET": dict(unit="specimen", out=(300, 900), byu=None,
                     what="elevated-temperature tensile, ASTM E21",
                     basis="EUR 129-245 per sample + EUR 97 per order, to 1,000 C, two-week turnaround (Measurlabs, https://measurlabs.com/products/tensile-testing-of-metals-at-elevated-temperatures/), about $140-270; plus machining $100-300 and an accredited-lab premium (estimate). BYU's listed frames have no furnace"),
    "R-TEN-CRYO": dict(unit="specimen", out=(800, 2500), byu=None,
                       what="tensile at 77 K in liquid nitrogen (ASTM E8 in a cryostat); 20 K or 4 K (ASTM E1450) costs more",
                       basis="estimate: no public per-specimen price (NIST Boulder, Element and ZwickRoell quote on request); liquid helium for 4 K work costs $5.83 per liter at reliquefaction cost (Univ. of Florida Physics)"),
    "R-CBS": dict(unit="specimen", out=(250, 600), byu=(60, 200),
                  what="compression (E9), pin bearing (E238) or shear (B769)",
                  basis="estimate scaled from R-TEN: same frames, with compression, bearing or shear fixtures"),
    "R-HCF": dict(unit="specimen", out=(500, 2000), byu=(150, 500),
                  what="high-cycle fatigue, ASTM E466, to 1e7-cycle runout",
                  basis="$300-2,000 per test at third-party labs, with waits of weeks to months (Accuris/ESDU Honda Aircraft case study, 2024, https://accuristech.com/case-studies/honda-aircraft-esdu-case-study/); cross-check: frame rental $350/day or $1,400/week + $75/h staff (Georgia Tech MPCF, FY22), and a 1e7-cycle runout at 20-30 Hz takes 4-6 frame-days; plus machining and low-stress finishing $150-400 (estimate). BYU: frame time at internal rates plus machining (estimate)"),
    "R-LCF": dict(unit="specimen", out=(800, 2500), byu=(250, 700),
                  what="strain-controlled low-cycle fatigue, ASTM E606",
                  basis="upper part of the $300-2,000 per test range (Accuris/ESDU 2024), since strain control needs an extensometer, plus machining (estimate); fatigue frame $134.84 per frame-hour external (Univ. of Washington ME Mechanical Test Lab)"),
    "R-KIC": dict(unit="specimen", out=(1000, 3500), byu=(300, 900),
                  what="fracture toughness, ASTM E399 or E1820",
                  basis="anchored to about $1,000-2,000 per fatigue-crack-growth coupon test (Bhachu et al. 2016), since toughness also needs fatigue precracking; NASA Langley's reimbursable fracture-toughness agreement with a testing firm was $29,935 (2025, count not stated; NASA domestic agreements list as of 2026-09-30) as a campaign cross-check"),
    "R-FCGR": dict(unit="specimen", out=(1200, 3000), byu=(400, 1200),
                   what="fatigue crack growth rate, ASTM E647",
                   basis="about $1,000-2,000 per FCG coupon test (Bhachu, Haftka and Kim 2016, costs from industry engineers) plus C(T) or M(T) machining $200-1,000 (estimate)"),
    "R-CREEP": dict(unit="specimen", out=(1500, 8000), byu=None,
                    what="creep or stress rupture, ASTM E139",
                    basis="estimate: Measurlabs lists creep from EUR 89 per sample, scaling with temperature, load and duration; a 1,000-h rupture test ties a frame up for about 6 weeks (frame rental $1,400/week at Georgia Tech MPCF, FY22)"),
    "R-OX": dict(unit="coupon", out=(500, 2000), byu=None,
                 what="cyclic oxidation or hot corrosion coupon, about 1,000 h in a furnace",
                 basis="estimate: furnace time shared across many coupons; a NASA Glenn burner-rig material durability agreement was $96,943 for a whole campaign (2023)"),
    "R-CHEM": dict(unit="sample", out=(250, 700), byu=(60, 200),
                   what="chemistry of printed material: ICP-OES or ICP-MS elements, O/N/H by inert gas fusion, C/S by combustion (BYU does elements only)",
                   basis="ICP-OES $63.48 for 5 elements (UConn CESE, effective 2026-03-01) to ICP-MS $122 + $58 prep (UMass IALS FY27); O/N about EUR 220-245 and C/S about EUR 100-110 per sample (CSIC catalog, search summary, unverified) or $75/h analyzer + $195/h staff (Texas A&M MCF). BYU: ICP-MS at internal rates (estimate)"),
    "R-MET": dict(unit="specimen", out=(250, 600), byu=(60, 200),
                  what="density (Archimedes, B311) plus metallography: porosity and lack-of-fusion image analysis (E1245), microstructure, grain size (E112), hardness",
                  basis="$60 per sample cutting and polishing and SEM at $175-235/h (Clemson EMF industry rates, https://www.clemson.edu/research/division-of-research/research-facilities/emf/processes/industry.html); optical microscope $115/h (Univ. of Nevada, Reno); Vickers hardness $200 each (WMU); Archimedes density has no public price (estimate $50-100). BYU: internal rates (estimate)"),
    "R-CT-C": dict(unit="coupon scan", out=(200, 1000), byu=None,
                   what="micro-CT of a coupon or small part (ASTM E1570)",
                   basis="Zeiss Xradia Versa 620 at the Univ. of Utah EMSAL: $100.10/h off-campus academic, $130/h industry daytime, $65/h overnight (rates effective 2026-01-01, https://www.nanofab.utah.edu/documents/2025/12/emsal-rates-1-1-2026.pdf/); 2-3 h per coupon; the high end is a commercial Versa at $329/h for the first 3 h (Univ. of Florida NRF)"),
    "R-CT-P": dict(unit="part", out=(300, 4000), byu=None,
                   what="industrial CT of a small part (under about 100 mm), ASTM E1570/E1695, with porosity and dimensional analysis",
                   basis="from $285 per scan and $700 per project (ZEISS CT scanning services, live 2026) to $4,000 per outsourced scan (Lumafield, 2026-04-16, https://www.lumafield.com/article/what-industrial-ct-scanning-does-for-manufacturing-quality)"),
    "R-CT-L": dict(unit="part", out=(3000, 12000), byu=None,
                   what="industrial CT of a large part (about 300 mm, such as the half-ESPA tank)",
                   basis="$4,000 per outsourced scan, and $20,000 or more for engine parts up to 300 lb (Lumafield, 2026); a 300 mm titanium tank sits between (estimate)"),
    "R-HEE": dict(unit="specimen", out=(2000, 6000), byu=None,
                  what="hydrogen environment embrittlement: tensile or disk rupture in high-pressure hydrogen (ASTM G142, F1459)",
                  basis="estimate: no public price; high-pressure hydrogen labs quote on request"),
    "R-LOX": dict(unit="sample", out=(500, 1500), byu=None,
                  what="oxygen compatibility: mechanical impact in LOX (NASA-STD-6001 Test 13A) and promoted ignition (Test 17)",
                  basis="estimate: no public per-sample price; NASA White Sands reimbursable material-compatibility campaigns run about $90k (NASA domestic agreements list as of 2026-09-30)"),
    "R-PROOF": dict(unit="unit", out=(1000, 4000), byu=None,
                    what="hydrostatic proof test with hold, per unit",
                    basis="estimate: no public per-part price (Element, ATS and RISE quote per job, RISE 'price on tender'); fixture and a test-day of labor"),
    "R-LEAK": dict(unit="unit", out=(500, 2500), byu=None,
                   what="helium mass-spectrometer leak test (ASTM E499/E1603)",
                   basis="estimate: no public per-part price; labs quote per job"),
    "R-BURST": dict(unit="unit", out=(3000, 12000), byu=None,
                    what="hydrostatic burst test, hold at design burst and optionally to failure",
                    basis="estimate: no public per-part price; bunkered cell, fixture and instrumentation"),
    "R-CYCLE": dict(unit="unit", out=(8000, 30000), byu=None,
                    what="pressure cycling, about 1,000 cycles",
                    basis="estimate: no public price; days of rig time with instrumentation"),
    "R-TCYC": dict(unit="campaign", out=(4000, 15000), byu=None,
                   what="thermal cycling of a component in an ambient-pressure thermal chamber, about 12 cycles, instrumented",
                   basis="estimate: 2-5 chamber days; thermal vacuum at $3,500/day (Univ. of Hawaii HSFL) bounds an ambient chamber from above"),
    "R-VIB": dict(unit="unit", out=(12000, 26000), byu=None,
                  what="random vibration on a shaker, three axes, with fixture design and fabrication",
                  basis="about 1 week at $3,500/day = $17,500 (Univ. of Hawaii HSFL rate sheet, https://www.hsfl.hawaii.edu/services-2/integration-and-testing/); NASA KSC component vibration qualification agreements $15,742 (2024) and $16,874 (2026); fixture design adds $2,000-8,000 (estimate)"),
    "R-TVAC": dict(unit="campaign", out=(17500, 50000), byu=None,
                   what="thermal vacuum cycling of a component (chamber days, instrumentation)",
                   basis="$3,500/day, about 2 weeks = $35,000 (Univ. of Hawaii HSFL); a NASA Glenn qualification thermal-vacuum test of an electric thruster was $168,066 (2023), the large-article end"),
    "R-HOTFIRE": dict(unit="campaign", out=(70000, 250000), byu=None,
                      what="hot-fire campaign of a 1,200-2,500 lbf injector at a NASA or commercial stand (stand time, propellants, crew, data)",
                      basis="NASA MSFC Test Stand 115 reimbursable hot-fire campaign for a partner's printed hardware: $71,174, about 20 weeks from signing to end of testing (SAA8-2339939, 2024, https://www.nasa.gov/wp-content/uploads/static/saa/domestic/39939_39939_SAA8-2339939_eSign_Final.pdf); MSFC small-engine test annexes $24k-200k (NASA domestic agreements lists, 2024-2026); TS115 runs 1,200-2,500 lbf customer rigs (NTRS 20205005655)"),
    "R-COLDFLOW": dict(unit="unit", out=(3000, 8000), byu=(500, 2000),
                       what="water cold-flow calibration of an injector or nozzle (flow coefficient per circuit, patternation)",
                       basis="estimate: no public price; bench time and instrumentation"),
    "R-FLOWCAL": dict(unit="unit", out=(300, 1500), byu=(100, 400),
                      what="fuel-nozzle acceptance flow check: flow number and spray pattern",
                      basis="MRO clean-and-flow test of turbine fuel nozzles $580 each to $1,080 per set (VSE Aviation price sheet, 2025, from a search summary); development patternation has no public price (estimate)"),
    "R-RIG": dict(unit="campaign", out=(300000, 1400000), byu=None,
                  what="combustor rig campaign for a fuel nozzle (ignition, lean blowout, emissions, pattern factor)",
                  basis="NASA Glenn Advanced Subsonic Combustion Rig full-annular combustor campaign: $900,336, later $1,370,473 (SAA3-1675, 2020, https://www.nasa.gov/saa/domestic/32093_SAA3-1675.pdf; NASA list as of 2024-12-31); a sector rig costs less (low end, estimate)"),
    "R-COKE": dict(unit="campaign", out=(100000, 600000), byu=None,
                   what="fuel coking and thermal cycling durability rig",
                   basis="estimate: no public price; a NASA Glenn burner-rig durability agreement was $96,943 (2023), the low-end anchor"),
    "R-ENGINE": dict(unit="campaign", out=(2000000, 20000000), byu=None,
                     what="engine certification tests that cover the nozzle (14 CFR 33.87 150-h endurance, 33.90 initial maintenance inspection, teardown); the nozzle's share of an engine program is not separable. Used in no row: the engine program runs these tests, as for P1 (README, Engine-level tests)",
                     basis="estimate of the nozzle's notional share: an engine type certificate ran on 34 engines, 6,500 h and 13,450 cycles (LEAP-1A, CFM 2015) or 9 engines, about 5,000 h and 8,000 cycles (GE9X, 2020); no public dollar total exists"),
    "R-FAI": dict(unit="part number", out=(1500, 6000), byu=(300, 1500),
                  what="first article inspection (AS9102) with CMM or CT metrology",
                  basis="estimate: metrology hours plus AS9102 forms"),
    "R-STATIC": dict(unit="article", out=(3000, 15000), byu=(800, 4000),
                     what="static limit and ultimate load test of a small bracket, fixture included",
                     basis="estimate: fixture design and fabrication plus 1-2 frame-days ($350/day + $75/h staff at Georgia Tech MPCF, FY22)"),
    "R-PARTFAT": dict(unit="article", out=(8000, 40000), byu=(2000, 10000),
                      what="constant-amplitude or spectrum fatigue test of a small part to 2-4 design lives, fixture included",
                      basis="estimate: fixture plus 1-4 weeks of frame time ($1,400/week + staff at Georgia Tech MPCF, FY22)"),
    "R-VNA": dict(unit="session", out=(700, 3000), byu=None,
                  what="return loss (S11) with a VNA and frequency extenders near 118.75 GHz",
                  basis="Texas A&M iEMSL: S-parameters with WR10 extenders $700 per port per device (67-115 GHz), WR6.5 to 175 GHz quoted per project, 5 business days (https://iemsl.engr.tamu.edu/services/s-parameters-and-system-level-testing); CUNY ASRC VNA $110/h industry; no public WR-08 rate"),
    "R-RANGE": dict(unit="campaign", out=(5000, 20000), byu=None,
                    what="millimeter-wave antenna range: gain and far-field patterns at 118.75 GHz",
                    basis="Texas A&M iEMSL anechoic chamber $500 setup + $450/h, or $4,500 per 8-h day; 40-140 GHz work quoted per project; 1-3 days plus mounting (estimate)"),
    "R-ROUGH": dict(unit="part", out=(200, 800), byu=(50, 200),
                    what="surface roughness (Ra, Sa) by stylus or focus-variation profilometry",
                    basis="estimate: 1-4 instrument hours at university rates (optical microscope $115/h at Univ. of Nevada, Reno)"),
    "R-POD": dict(unit="study", out=(40000, 200000), byu=None,
                  what="CT technique qualification with a probability-of-detection demonstration on seeded-flaw specimens (29 of 29 detected, NASA-STD-5009C; MIL-HDBK-1823A)",
                  basis="estimate: no public price; seeded-flaw specimens, CT time and analysis"),
    "R-REVIEW": dict(unit="package", out=(30000, 250000), byu=None,
                     what="engineering analysis, data package and review by the certifying authority (200-1,000 h at $150-250/h)",
                     basis="estimate: engineering hours"),
}

# ---------------------------------------------------------------------------------------------
# Sources (key -> title, url). Standards are cited by designation; URLs go to the issuing body's page.
# ---------------------------------------------------------------------------------------------
SOURCES = {
    "NASA-STD-6030": ("NASA-STD-6030, Additive Manufacturing Requirements for Spaceflight Systems (2021, revalidated 2026-04-03): part classes, QMP and MPS counts (Tables 13, 14, 17, 18, 21), witness testing (Table 5), Appendix B tailoring", "https://standards.nasa.gov/system/files/tmp/2021-04-21%20NASA-STD-6030-REVALIDATED%204-3-2026.pdf"),
    "NASA-STD-6033": ("NASA-STD-6033, Additive Manufacturing Requirements for Equipment and Facility Control (revalidated 2026): machine qualification, calibration intervals, requalification", "https://standards.nasa.gov/system/files/tmp/2026-01-071%20NASA-STD-6033%20-%20Final%20revalidated.pdf"),
    "MSFC-SPEC-3717": ("MSFC-SPEC-3717, Specification for Control and Qualification of Laser Powder Bed Fusion Metallurgical Processes (2017)", "https://standards.nasa.gov/sites/default/files/standards/MSFC/Baseline/0/msfc-spec-3717.pdf"),
    "NASA-STD-5012": ("NASA-STD-5012C, Strength and Life Assessment Requirements for Liquid-Fueled Space Propulsion System Engines (Change 1): pressure test factors, LCF and HCF life factors, qualification hot fire", "https://standards.nasa.gov/sites/default/files/standards/NASA/C/1/Final-NASA-STD-5012C-11-20-2026-Change-1-Version.pdf"),
    "NASA-STD-5019": ("NASA-STD-5019A with Change 4, Fracture Control Requirements for Spaceflight Hardware (revalidated 2025-09-05)", "https://standards.nasa.gov/sites/default/files/standards/NASA/w/CHANGE-4/4/NASA-STD-5019A-w-Change-4-Revalidated-2025-09-05.pdf"),
    "NASA-STD-5009": ("NASA-STD-5009C, Nondestructive Evaluation Requirements for Fracture Critical Metallic Components (2023): special NDE demonstration (29 of 29); AM parts referred to NASA-STD-6030", "https://standards.nasa.gov/sites/default/files/standards/NASA/C/0/2023-08-03-NASA-STD-5009C-Approved.pdf"),
    "NASA-STD-5001": ("NASA-STD-5001, Structural Design and Test Factors of Safety for Spaceflight Hardware", "https://standards.nasa.gov/standard/NASA/NASA-STD-5001"),
    "NASA-STD-6016": ("NASA-STD-6016, Standard Materials and Processes Requirements for Spacecraft", "https://standards.nasa.gov/standard/NASA/NASA-STD-6016"),
    "NASA-STD-6001": ("NASA-STD-6001, Flammability, Offgassing, and Compatibility Requirements and Test Procedures", "https://standards.nasa.gov/standard/NASA/NASA-STD-6001"),
    "GEVS": ("GSFC-STD-7000B, General Environmental Verification Standard (GEVS): generalized random vibration (14.1 Grms qualification and protoflight, 10.0 Grms acceptance), thermal vacuum margins and cycles", "https://standards.nasa.gov/system/files/tmp/GSFC-STD-7000B_Approved_Admn%20Ext.pdf"),
    "AFSPCMAN-91-710": ("AFSPCMAN 91-710 Vol. 3, Range Safety User Requirements (cited by SDL; superseded by SSCMAN 91-710 in 2022)", "https://explorers.larc.nasa.gov/2019APSMEX/MO/pdf_files/AFSPCMAN%2091-710.pdf"),
    "AIAA-S-080": ("ANSI/AIAA S-080, Space Systems: Metallic Pressure Vessels, Pressurized Structures, and Pressure Components", "https://arc.aiaa.org/"),
    "MMPDS": ("Metallic Materials Properties Development and Standardization (MMPDS), ch. 9 statistical guidelines", "https://www.mmpds.org/"),
    "CMH-17": ("CMH-17 Composite Materials Handbook, vol. 1 ch. 8 (B-basis sampling and equivalence), used here as the analog for reduced metal AM sampling", "https://www.cmh17.org/"),
    "ASTM-E739": ("ASTM E739, Practice for Statistical Analysis of Linear or Linearized Stress-Life and Strain-Life Fatigue Data (replication guidance)", "https://www.astm.org/"),
    "14CFR25.613": ("14 CFR 25.613, Material strength properties and material design values", "https://www.ecfr.gov/current/title-14/section-25.613"),
    "14CFR33": ("14 CFR Part 33, Airworthiness Standards: Aircraft Engines (33.15, 33.19, 33.63, 33.64, 33.87, 33.90, 33.91)", "https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-33"),
    "AC-33.15-3": ("FAA AC 33.15-3, Powder Bed Fusion Additive Manufacturing Process for Aircraft Engine Parts (6/23/2023): no specimen counts; MMPDS rigor, debits, frozen key process variables, per-machine validation", "https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_33.15-3.pdf"),
    "AC-20-107B": ("FAA AC 20-107B with Change 1, Composite Aircraft Structure (building-block approach and point design, used by analogy; AC 33.15-3 reuses its wording)", "https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_20-107B_with_change_1.pdf"),
    "EASA-CM-S-008": ("EASA CM-S-008 Issue 04, Additive Manufacturing (3 Sep 2025): Class A-D criticality after ASTM F3572; policy for Classes C and D; S-basis acceptable for C and D", "https://www.easa.europa.eu/sites/default/files/dfu/cm-s-008_issue-04_final_0.pdf"),
    "MIL-STD-1530": ("MIL-STD-1530D with Change 1, Aircraft Structural Integrity Program (2016): part classes FCT, FC, DC, NC", "https://everyspec.com/MIL-STD/MIL-STD-1500-1599/MIL-STD-1530D_CHG-1_55391/"),
    "EZ-SB-19-01": ("AFLCMC/EZ Structures Bulletin EZ-SB-19-01, Durability and Damage Tolerance Certification for Additive Manufacturing of Aircraft Structural Metallic Parts (10 Jun 2019, Distribution A; third-party host)", "https://daytonaero.com/_files/ugd/742fa6_f655412ea39b4ab89e7fa86686e6e8f6.pdf"),
    "MIL-HDBK-516": ("MIL-HDBK-516C, Airworthiness Certification Criteria (2014): A-basis for critical parts, B-basis otherwise, S-basis only with heat and lot controls", "https://everyspec.com/MIL-HDBK/MIL-HDBK-0500-0599/MIL-HDBK-516C_52120/"),
    "DODI-5000.93": ("DoDI 5000.93, Use of Additive Manufacturing in the DoD (2021, Change 1)", "https://www.esd.whs.mil/Portals/54/Documents/DD/issuances/dodi/500093p.PDF"),
    "ECSS-Q-ST-70-80C": ("ECSS-Q-ST-70-80C, Processing and quality assurance requirements for metallic powder bed fusion technologies for space applications (30 July 2021): classes 1.1-3, Tables 7-1, 7-2 and 8-1", "https://ecss.nl/wp-content/uploads/2021/08/ECSS-Q-ST-70-80C(30July2021).pdf"),
    "AMS7000": ("SAE AMS7000 / AMS7001, L-PBF IN625 parts and IN625 powder", "https://www.sae.org/"),
    "AMS7002": ("SAE AMS7002, Process requirements for production of metal powder feedstock for AM", "https://www.sae.org/"),
    "AMS7003": ("SAE AMS7003, Laser powder bed fusion process", "https://www.sae.org/"),
    "AMS7032": ("SAE AMS7032, Machine qualification for fusion-based metal additive manufacturing", "https://www.sae.org/"),
    "ASTM-F42": ("ASTM F42 / ISO TC 261 specifications: F3056 (IN625 PBF), F2924 and F3001 (Ti-6Al-4V PBF), F3302 (Ti alloys PBF), F3318 (AlSi10Mg PBF-LB), F3213 (CoCrMo PBF), F3301 (post-processing), ISO/ASTM 52904, 52907, 52941", "https://www.astm.org/products-services/standards-and-publications/standards/additive-manufacturing-technology-standards.html"),
    "ASTM-METHODS": ("ASTM test methods named in the row (E8/E8M, E21, E466, E606, E399, E1820, E647, E139, E1409, E1447, E1941, E2371, E1019, B311, B212, B213, B527, B822, E1570, E1695, E499, E1603)", "https://www.astm.org/"),
    "SDL-TANK": ("Qualification of 3D-Printed Titanium Volume-Optimized Propulsion Tanks for Small Satellites, SSC24-XI-06 (Space Dynamics Laboratory, Velo3D, ATI; SmallSat 2024)", "https://digitalcommons.usu.edu/smallsat/2024/all2024/128"),
    "SDL-PRES": ("Qualification of Titanium 3D-Printed Volume-Optimized Propulsion Tanks for Small Satellites, SDL/25-3921 (Space Dynamics Laboratory Publications, paper 386, 2025): standards followed, Class A1 and fracture-critical classification, specimen plan (30 tensile, 12 LCF, 12 HCF, 2 KIc, 6 da/dN, 1 density, 1 composition, 4 thin wall), test sequence and results; read through the Edison trajectory in qualification/edison/", "https://digitalcommons.usu.edu/sdl_pubs/386"),
    "NASA-1.2K": ("Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results, AIAA-2018-4625 (NASA MSFC)", "https://ntrs.nasa.gov/citations/20180006344"),
    "NASA-2013-HOTFIRE": ("Hot-Fire Tests Show 3-D Printed Rocket Parts Rival Traditionally Manufactured Parts (NASA MSFC, 2013)", "https://www.nasa.gov/technology/manufacturing-materials-3-d-printing/hot-fire-tests-show-3-d-printed-rocket-parts-rival-traditionally-manufactured-parts/"),
    "GE-LEAP": ("The transformation: the 3D walnut-sized part that changed how GE builds jet engines (GE, 2018)", "https://www.ge.com/news/reports/transformation-3d-walnut-sized-part-changed-way-ge-aviation-builds-jet-engines"),
    "DELAVAN": ("US 2014/0367494 A1, Additively manufactured nozzle tip for fuel injector (Delavan)", "https://patents.google.com/patent/US20140367494A1/en"),
    "AIRBUS-A350": ("First titanium 3D-printed part installed into serial production aircraft (Airbus, 2017)", "https://airbus.com/en/newsroom/press-releases/2017-09-first-titanium-3d-printed-part-installed-into-serial-production"),
    "ARCONIC-AMD": ("Arconic press release on the 3D-printed titanium bracket for the Airbus A350 XWB (19 Sep 2017, now on howmet.com)", "https://www.howmet.com/?p=13344"),
    "AF-F22": ("First metallic 3D printed part installed on F-22 (Hill AFB public affairs, 17 Jan 2019)", "https://www.dvidshub.net/news/307335/first-metallic-3d-printed-part-installed-f-22"),
    "NIST-HORN": ("Assessment of a 3D printed aluminum corrugated feed horn at 118.7503 GHz (NIST, 2017)", "https://www.nist.gov/publications/assessment-3d-printed-aluminum-corrugated-feed-horn-1187503-ghz"),
    "IEEE-HORN": ("An All-Metal, 3-D-Printed CubeSat Feed Horn, IEEE Antennas and Propagation Magazine 59(2), 2017", "https://doi.org/10.1109/MAP.2017.2655574"),
    "CATALOG": ("aerospace-am-reference-parts catalog.csv and the part's RECONSTRUCTION.md (requirements, certification and test history)", "https://github.com/vertical-cloud-lab/aerospace-am-reference-parts"),
    "BYU-EQUIP": ("DAL characterization equipment: genesis-mission-proposal/flaime-genesis-proposal.tex, Appendices 2 and 3 (BYU 100 kip Landmark and 20 kip 809 axial-torsional frames, Instron SI-1D3 impact, microhardness, Microscopy Center SEM/EDS/EBSD, XRD, ICP-MS, metallography lab, Keyence VHX-7000; U of U Versa 620 CT)", "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/main/genesis-mission-proposal/flaime-genesis-proposal.tex"),
    "DAL-480": ("DAL issue 480 and PR 481: a 319-type Al-Si-Cu casting alloy, sent as bar by an outside academic group for the lab to atomize to 15-63 um powder", "https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/480"),
    "FT1-MODULES": ("FT-1 build modules for sub-size E8 bars in both orientations (DAL PR 562)", "https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/562"),
    "SSCMAN-91-710": ("SSCMAN 91-710 Vol. 3, Range Safety User Requirements Manual (27 Dec 2022; supersedes AFSPCMAN 91-710): burst factor at least 1.5, proof (1+BF)/2 x MEOP or 1.5 x MEOP when BF is 2 or more, qualification burst and cycling", "https://static.e-publishing.af.mil/production/1/ssc/publication/sscman91-710v3/sscman91-710v3.pdf"),
    "14CFR25": ("14 CFR 25.303, 25.305, 25.307, 25.571, 25.603, 25.605, 25.613, 25.619, 25.621 (eCFR, current 2026-12-15)", "https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-25"),
    "MMPDS-01": ("MMPDS-01 (2003), ch. 9, Table 9.2.4 sampling requirements (public edition; current editions are yearly, MMPDS-2026)", "https://everyspec.com/FAA/FAA-General/DOT-FAA-AR-MMPDS-01-JAN2003_24102/"),
    "MMPDS-VII": ("MMPDS Volume II (additive manufacturing) sampling for S-, D- and C-basis, MMPDS secretariat presentation to the NRC (2023, ML23324A253)", "https://www.nrc.gov/docs/ML2332/ML23324A253.pdf"),
    "AR-03-19": ("DOT/FAA/AR-03/19, Material Qualification and Equivalency for Polymer Matrix Composite Material Systems: Updated Procedure (2003): robust 5 x 11, reduced 3 x 6, equivalency 1 x 8", "https://www.abbottaerospace.com/?p=17011"),
    "NCAMP-NSP100": ("NCAMP Standard Operating Procedure NSP 100 Rev G (2017): equivalency costs about 10-15% of a new qualification and allowables program", "https://wichita.edu/industry_and_defense/NIAR/Research/nsp100-sop.php"),
    "JMADD": ("Joint Metal Additive Database Definition (JMADD), NIAR: Ti-6Al-4V allowables on the EOS M290 for MMPDS, $4.24M (Oct 2020-Oct 2024), 1,029 tension and 412 fatigue specimens (AFRL-2024-1140; SAMPE 2025)", "https://www.wichita.edu/industry_and_defense/NIAR/Documents/JMADD_and_JMADX-SAMPE_2025_v2.pdf"),
    "MASAAG-124": ("UK MAA MASAAG Paper 124 Issue 2 (2022), qualification and certification of AM parts for military aviation: order statistics need 299 results for an A value and 29 for a B value", "https://assets.publishing.service.gov.uk/media/6380b093d3bf7f153eedbe8e/MASAAG_Paper_124.pdf"),
    "EZ-SB-13-001A": ("AFLCMC/EZ Structures Bulletin EZ-SB-13-001 Rev A (1 Nov 2019), Substitution Guidelines Covering New Material, Product Form, and Processes for Aircraft Metallic Components (Distribution A; third-party host)", "https://daytonaero.com/_files/ugd/742fa6_668f1ebfa63f4a7eb4c280d9e035353e.pdf"),
    "AWB-1015": ("USAF Airworthiness Bulletin AWB-1015 (15 Jul 2015): approval path for new or substitute materials, processes and product forms (Distribution A; third-party host)", "https://www.daytonaero.com/_files/ugd/742fa6_2528bd4a4a7348ef9312967f2c0d4d41.pdf"),
    "GE-T25": ("GE Aviation's first additive manufactured part takes off on a GE90 engine (GE, 14 Apr 2015): T25 housing certified February 2015", "https://www.geaerospace.com/news/press-releases/commercial-engines/ge-aviations-first-additive-manufactured-part-takes-ge90-engine"),
    "CFM-LEAP-1A": ("CFM LEAP-1A achieves joint EASA/FAA certification (CFM, 20 Nov 2015): 34 engines, 6,500 h, 13,450 cycles", "https://www.geaerospace.com/news/press-releases/joint-ventures/cfm-leap-1a-achieves-joint-easa-faa-certification"),
    "GE9X-CERT": ("GE9X engine achieves FAA certification (GE, 2020): 9 test engines, about 5,000 h and 8,000 cycles", "https://www.geaerospace.com/news/press-releases/commercial-engines/ge9x-engine-achieves-faa-certification"),
    "NASA-SAA-TS115": ("NASA MSFC reimbursable Space Act Agreement SAA8-2339939 (2024): Test Stand 115 hot fire of a partner's printed hardware, $71,174, milestone schedule", "https://www.nasa.gov/wp-content/uploads/static/saa/domestic/39939_39939_SAA8-2339939_eSign_Final.pdf"),
    "NASA-SAA-ASCR": ("NASA Glenn reimbursable Space Act Agreement SAA3-1675 (2020): full-annular combustor test in the Advanced Subsonic Combustion Rig, $900,336 (later $1,370,473)", "https://www.nasa.gov/saa/domestic/32093_SAA3-1675.pdf"),
    "HSFL-RATES": ("University of Hawaii, Hawaii Space Flight Laboratory integration and test rates: vibration about 1 week for $17,500, thermal vacuum about 2 weeks for $35,000", "https://www.hsfl.hawaii.edu/services-2/integration-and-testing/"),
    "NPS-2026": ("Naval Postgraduate School Acquisition Research Symposium paper SYM-AM-26-149 (2026): qualifying one Ti-6Al-4V part on one machine costs about $500,000 and takes 6 months or more", "https://dair.nps.edu/bitstream/123456789/5593/1/SYM-AM-26-149.pdf"),
    "NORSK-787": ("Making 3D-printed parts for Boeing 787s (Aerospace America, 31 Aug 2018): 2,000 specimens for $700,000, about 10 months", "https://aerospaceamerica.aiaa.org/departments/making-3d-printed-parts-for-boeing-787s/"),
    "RATES": ("Unit rates in qualification/rates.csv (estimates, with their basis)", "qualification/rates.csv"),
}

ROWS = []


def fmt_money(x):
    return f"${x:,.0f}"


def add(part, rid, level, kind, gate, seq, test, standard, n, unit, nA="n/a", nB="n/a", nR="n/a", route="",
        rate=None, fixed=(0, 0), cost=None, days=(0, 0), where="outside", lab="", deps="", source="",
        notes="", method=None):
    """Add one row. Cost is n x rate (+ fixed) unless `cost` is given; then `method` must say how."""
    if cost is None:
        r = RATES[rate]
        if where == "BYU":
            lo_u, hi_u = r["byu"]
        elif where == "BYU+outside" and r["byu"] is not None:
            lo_u, hi_u = r["byu"][0], r["out"][1]
        else:
            lo_u, hi_u = r["out"]
        lo = n * lo_u + fixed[0]
        hi = n * hi_u + fixed[1]
        m = f"estimate: {n} {unit} x {fmt_money(lo_u)}-{fmt_money(hi_u)} ({rate})"
        if fixed != (0, 0):
            m += f" + {fmt_money(fixed[0])}-{fmt_money(fixed[1])} fixed (fixtures, setup)"
        m += "; days = lab queue + run time (judgment)"
        if method:
            m += "; " + method
        method = m
        cost = (lo, hi)
        source = (source + "; " if source else "") + "RATES"
    ROWS.append(dict(
        part_id=part, row_id=rid, level=level, kind=kind, gate=gate, sequence=seq, test=test, standard=standard,
        specimens=n, specimens_unit=unit, specimens_a_basis=nA, specimens_b_basis=nB, specimens_reduced=nR,
        route=route, cost_low_usd=int(round(cost[0], -1)), cost_high_usd=int(round(cost[1], -1)),
        days_low=days[0], days_high=days[1], byu_or_outside=where, lab=lab, depends_on=deps,
        estimate_method=method, source=source, notes=notes,
    ))


# Specimen-count conventions for strength properties (README, "Specimen counts"):
#   A-basis: 100 per orientation (MMPDS direct computation, Table 9.2.4; MMPDS Volume II C-basis; the
#   NASA-STD-6030 minimum for T99/95 tensile is 100 across the lots). B-basis: 30 per orientation, the
#   distribution-free T90/95 minimum of 29 rounded up (MMPDS ch. 9; MASAAG Paper 124), which is also the
#   MMPDS S-basis count; MMPDS itself publishes direct B-basis values only from the same 100 as A-basis.
#   Reduced: the count for the route named in the row (equivalence, QMP registration, point design).
def strength_counts(orients, reduced_per=10):
    return 100 * orients, 30 * orients, reduced_per * orients


# Fatigue: ASTM E739 replication per S-N curve: reliability 24, design allowables 12, R&D 6.
def fatigue_counts(curves):
    return 24 * curves, 12 * curves, 6 * curves


OUT_LAB = "accredited outside lab (ISO/IEC 17025 or Nadcap)"
BYU_FRAMES = "BYU 20 kip 809 axial-torsional or 100 kip Landmark servohydraulic frame (fatigue-capable)"
BYU_MET = "BYU metallography lab, Keyence VHX-7000, microhardness; BYU Microscopy Center SEM/EDS/EBSD"
BYU_CHEM = "BYU Spectroscopic Facility ICP-MS (elements); O/N/H and C/S outside"
UOU_CT = "U of U EMSAL Zeiss Xradia Versa 620 (collaborator, coupon-scale CT)"

# =============================================================================================
# P1-injector: NASA 1.2K LOX/GH2 shear-coax injector, LPBF Inconel 625 (launch-vehicle propulsion)
# Route: NASA-STD-6030 Class A1 (catastrophic failure mode; high AM risk from internal passages and
# as-built surfaces) and fracture critical under NASA-STD-5019A. Class A needs lot-mature design values
# (Table 18: 5 powder lots and 10 build and heat-treat lots for tensile and fatigue), HIP, full-coverage
# special NDE, a pre-production article and a dedicated qualification unit (protoflight is not accepted),
# and every flight unit is proof tested. Reduced route: a second supplier registers a QMP-A to an
# existing IN625 MPS with the Table 13 counts (15 tensile, 5 restart tensile, 10 HCF, 5 LCF, 5 restart
# fatigue, 3 KIc, 6 elevated- or low-temperature tensile, 2 customized).
# =============================================================================================
P = "P1-injector"
add(P, "P1-M01", "material", "test", "G1", "", "Powder lot acceptance (5 lots, as a lot-mature MPS needs)",
    "AMS 7001; ASTM F3056 chemistry; ISO/ASTM 52907; ASTM B822, B213, B212, B527; ASTM E1019 (O/N)",
    5, "powder lot", route="lot-mature MPS (NASA-STD-6030 Table 18)", rate="R-POWDER", days=(10, 30), where="BYU+outside",
    lab="BYU: SEM morphology, ICP-MS, SEM image PSD; outside: O/N/H, laser-diffraction PSD, Hall flow",
    source="NASA-STD-6030; AMS7000; ASTM-F42; BYU-EQUIP",
    notes="Table 18: tensile and fatigue need 5 feedstock lots; fracture, creep and secondary properties need 3. A QMP-A registration needs only the production lot.")
add(P, "P1-P01", "process", "process", "G2", "", "Machine qualification: OEM certification, calibrated state, one passing QMP",
    "NASA-STD-6033; AMS 7032; ISO/ASTM 52941", 1, "machine", route="machine qualification",
    cost=(15000, 60000), method="estimate: calibration services and instruments, two artifact builds and their measurement (judgment)",
    days=(20, 60), where="outside", lab="production LPBF machine at a qualified service bureau (FT-1 is a development machine for AlSi10Mg and 316L)",
    source="NASA-STD-6033; AMS7032; ASTM-F42",
    notes="NASA-STD-6033: optics calibrated every 90 days and the rest every 180; the machine stays active with a QMP within 12 months or continuous SPC.")
add(P, "P1-P02", "process", "build", "G2", "", "QMP-A and MPS builds: 10 build cycles over the 5 powder lots, parameters frozen",
    "NASA-STD-6030 QMP-A (Table 13) and lot-mature MPS (Table 18); MSFC-SPEC-3717 (predecessor); AMS 7003", 10, "build", 20, 10, 1,
    "lot-mature MPS", rate="R-BUILD", days=(40, 120), where="outside", lab="production LPBF machine (service bureau)", deps="P1-P01; P1-M01",
    source="NASA-STD-6030; MSFC-SPEC-3717; AMS7003; MMPDS-VII",
    notes="A column: 20 build cycles (MMPDS Volume II C-basis); B column: 10 (MMPDS Volume II D-basis, NASA-STD-6030 Table 18). Reduced: one QMP-A build set registered to an existing IN625 MPS (Table 17).")
add(P, "P1-P03", "process", "process", "G2", "", "Stress relief, HIP and solution anneal of each build (HIP is required for Class A metal parts)",
    "NASA-STD-6030 (HIP for Class A, B1 and B2); AMS 7000 heat treatment; ASTM F3301", 10, "furnace or HIP run", route="lot-mature MPS",
    rate="R-HIP", days=(20, 60), where="outside", lab="HIP and vacuum heat-treat vendor", deps="P1-P02", source="NASA-STD-6030; AMS7000; ASTM-F42",
    notes="Table 18 counts build cycles and heat-treat lots together: 10 for tensile and fatigue.")
add(P, "P1-M02", "material", "test", "G3", "", "Room-temperature tensile for T99/95 allowables, spread over the 5 powder lots and 10 builds",
    "ASTM E8/E8M; NASA-STD-6030 MPS (at least 100 specimens); MMPDS ch. 9", 100, "specimen", 300, 90, 20,
    "lot-mature MPS (T99/95)", rate="R-TEN", days=(20, 45), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB} for record data", deps="P1-P03",
    source="NASA-STD-6030; MMPDS-01; MMPDS-VII; JMADD; BYU-EQUIP",
    notes="NASA-STD-6030 needs at least 100 across the lots; MMPDS direct computation per orientation would be 300 (as JMADD did). Reduced: QMP-A registration, 15 tensile + 5 restart tensile (Table 13). Minimum CoV 3.5% at 100-299 specimens (Table 21).")
add(P, "P1-M03", "material", "test", "G3", "", "Cryogenic tensile at 77 K (LOX posts), XY and Z",
    "ASTM E8 in an LN2 cryostat; ASTM E1450 if tested at 20 K; NASA-STD-6030 secondary properties", 20, "specimen", 20, 20, 6,
    "indirect (ratio to RT)", rate="R-TEN-CRYO", days=(30, 75), where="outside", lab="cryogenic mechanical test lab (BYU has no cryostat on its frames)",
    deps="P1-P03", source="NASA-STD-6030; MMPDS-01; ASTM-METHODS",
    notes="MMPDS derived (ratio) properties need at least 10 paired measurements from 10 lots; NASA-STD-6030 secondary properties need at least 20. Reduced: 6 low-temperature tensile in a QMP-A (Table 13). Ties to DAL issue 254 (cryogenic testing).")
add(P, "P1-M04", "material", "test", "G3", "", "Elevated-temperature tensile at 538 C (injector face), XY and Z",
    "ASTM E21; NASA-STD-6030 secondary properties", 20, "specimen", 20, 20, 6, "indirect (ratio to RT)", rate="R-TEN-ET", days=(25, 50),
    where="outside", lab="outside lab (BYU's listed frames have no furnace)", deps="P1-P03", source="ASTM-METHODS; MMPDS-01; NASA-STD-6030",
    notes="Reduced: 6 elevated-temperature tensile in a QMP-A (Table 13).")
nA, nB, _ = fatigue_counts(4)
add(P, "P1-M05", "material", "test", "G3", "", "High-cycle fatigue S-N, machined and as-built surface, XY and Z (4 curves)",
    "ASTM E466; ASTM E739; NASA-STD-6030 (10 or more per curve, 4 within 10% of the fatigue limit)", 40, "specimen", nA, nB, 10,
    "lot-mature MPS fatigue curves", rate="R-HCF", days=(45, 120), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P1-P03",
    source="NASA-STD-6030; ASTM-E739; BYU-EQUIP",
    notes="4 curves (2 surfaces x 2 orientations) x 10. A and B columns: ASTM E739 replication for reliability (24 per curve) and design allowables (12). Reduced: 10 HCF + 5 restart fatigue in a QMP-A (Table 13). The passages cannot be machined, so the as-built surface curve governs.")
nA, nB, _ = fatigue_counts(2)
add(P, "P1-M06", "material", "test", "G3", "", "Low-cycle fatigue (thermal strain range of the face), RT and 538 C",
    "ASTM E606; ASTM E739; NASA-STD-6030 (10 or more per curve); NASA-STD-5012C (LCF life at least 4x service life)", 20, "specimen", nA, nB, 5,
    "lot-mature MPS fatigue curves", rate="R-LCF", days=(30, 90), where="outside", lab=OUT_LAB, deps="P1-P03",
    source="NASA-STD-6030; NASA-STD-5012; ASTM-E739", notes="2 curves x 10. Reduced: 5 LCF in a QMP-A (Table 13).")
add(P, "P1-M07", "material", "test", "G3", "", "Fracture toughness (fracture control)",
    "ASTM E399 or E1820; NASA-STD-5019A; NASA-STD-6030 Table 18 (3 powder lots, 5 builds)", 6, "specimen", 30, 30, 3,
    "fracture mechanics data", rate="R-KIC", days=(30, 75), where="outside", lab=OUT_LAB, deps="P1-P03",
    source="NASA-STD-5019; NASA-STD-6030; MMPDS-VII; ASTM-METHODS",
    notes="2 orientations x 3 lots. A and B columns: the MMPDS KIc minimum, 30 from 3 heats and 10 lots. Reduced: 3 KIc in a QMP-A (Table 13).")
add(P, "P1-M12", "material", "test", "G3", "", "Fatigue crack growth rate and threshold (fracture control)",
    "ASTM E647; NASA-STD-5019A", 6, "specimen", route="fracture mechanics data", rate="R-FCGR", days=(30, 75), where="outside",
    lab=OUT_LAB, deps="P1-P03", source="NASA-STD-5019; ASTM-METHODS",
    notes="3 per orientation x 2. Mean curves feed the NASGRO fracture analysis; there are no A or B values for crack growth.")
add(P, "P1-M08", "material", "test", "G3", "", "Hydrogen environment embrittlement of printed IN625 (GH2 side)",
    "NASA-STD-6016 hydrogen compatibility; ASTM G142 or F1459", 8, "specimen", route="screening against wrought",
    rate="R-HEE", days=(45, 120), where="outside", lab="high-pressure hydrogen test facility (NASA WSTF or MSFC, Sandia, or commercial)",
    deps="P1-P03", source="NASA-STD-6016; ASTM-METHODS", notes="4 printed + 4 wrought controls.")
add(P, "P1-M09", "material", "test", "G3", "", "LOX compatibility: mechanical impact and promoted ignition",
    "NASA-STD-6001 Tests 13A and 17", 30, "sample", route="screening", rate="R-LOX", fixed=(5000, 15000),
    days=(45, 120), where="outside", lab="NASA White Sands Test Facility or a commercial oxygen lab", deps="P1-P03",
    source="NASA-STD-6001; NASA-STD-6016", notes="Printed surfaces are rougher than wrought; NASA-STD-6001 Test 13A uses 20 samples.")
add(P, "P1-M10", "material", "test", "G3", "", "Chemistry of printed material, O/N pickup (1 per build)",
    "AMS 7000 limits; ASTM E1019; ICP-OES; NASA-STD-6030 Table 5 (Class A1 chemistry witness)", 10, "sample", route="spec acceptance", rate="R-CHEM",
    days=(10, 25), where="BYU+outside", lab=BYU_CHEM, deps="P1-P03", source="AMS7000; NASA-STD-6030; BYU-EQUIP")
add(P, "P1-M11", "material", "test", "G3", "", "Density, porosity and microstructure (2 per build)",
    "ASTM B311; ASTM E1245; ASTM E112; ASTM E3/E407; NASA-STD-6030 Table 5 (Class A1 microstructure witness)", 20, "specimen",
    route="process control", rate="R-MET", days=(10, 25), where="BYU", lab=BYU_MET, deps="P1-P03", source="NASA-STD-6030; BYU-EQUIP")
add(P, "P1-P04", "process", "review", "G3", "", "Process control reference distributions (PCRD) and SPC limits from the QMP and MPS data",
    "NASA-STD-6030 (MPS: data, allowables, PCRDs, SPC criteria); NASA-STD-6033", 1, "analysis", route="process control", cost=(3000, 12000),
    method="estimate: 20-60 engineer and statistician hours at $150-200/h (judgment)", days=(10, 30), where="BYU",
    lab="BYU (statistics on the QMP and MPS data)", deps="P1-M02; P1-M05", source="NASA-STD-6030; NASA-STD-6033",
    notes="NASA-STD-6030 sets no minimum count for a PCRD: it is drawn from the QMP and MPS data.")
add(P, "P1-P05", "process", "process", "G2", "", "Internal-passage finishing qualification (abrasive flow or chemical milling) and roughness",
    "NASA-STD-6030 (surface finish for fatigue and flow); ISO 21920 / ASME B46.1 roughness", 6, "coupon", route="process qualification",
    cost=(5000, 20000), method="estimate: finishing vendor trials on 6 channel coupons plus roughness and CT checks (judgment)",
    days=(20, 45), where="BYU+outside", lab=f"finishing vendor; roughness on BYU Keyence; CT at {UOU_CT}", deps="P1-P02",
    source="NASA-STD-6030; BYU-EQUIP")
add(P, "P1-P06", "process", "test", "G2", "", "Special NDE: CT technique qualified on seeded flaws (29 of 29 detected, 90/95)",
    "NASA-STD-5009C special NDE demonstration; NASA-STD-6030 (full-coverage NDE for Class A); ASTM E1570, E1695, E3166; MIL-HDBK-1823A",
    1, "study", route="special NDE", rate="R-POD", days=(60, 150), where="outside", lab=f"industrial CT lab; coupons can be scanned at {UOU_CT}",
    deps="P1-P02", source="NASA-STD-5009; NASA-STD-6030; ASTM-F42",
    notes="NASA-STD-5009C refers AM parts to NASA-STD-6030; a special NDE demonstration must find 29 of 29 flaws of the target size.")
add(P, "P1-T01", "part", "build", "G4", "", "Build the pre-production article and three dedicated qualification units",
    "NASA-STD-6030 (pre-production article for Classes A and B; dedicated qualification article for A1-B2)", 2, "build",
    route="qualification articles", rate="R-BUILD", fixed=(4000, 15000), days=(15, 40), where="outside", lab="production LPBF machine (service bureau)",
    deps="P1-P03; P1-P04", source="NASA-STD-6030")
add(P, "P1-T02", "part", "process", "G4", "", "Post-process articles: stress relief, HIP, heat treatment, machining, passage finishing, cleaning",
    "AMS 7000; NASA-STD-6030", 4, "article", route="qualification articles", cost=(8000, 30000),
    method="estimate: one HIP and heat-treat lot plus machining and finishing of 4 articles (judgment)", days=(20, 45),
    where="outside", lab="HIP vendor and machine shop", deps="P1-T01; P1-P05", source="AMS7000; NASA-STD-6030")
add(P, "P1-T10", "part", "test", "G4", "", "Witness specimens from each article build (Class A1: 6 tensile, 2 HCF, 2 microstructure, 1 chemistry, 1 full-height spare)",
    "NASA-STD-6030 Table 5 (witness testing)", 24, "specimen", route="every build",
    cost=(2 * (6 * 200 + 2 * 500 + 2 * 250 + 250), 2 * (6 * 600 + 2 * 2000 + 2 * 600 + 700)),
    method="estimate: per build 6 tensile (R-TEN) + 2 HCF (R-HCF) + 2 metallography (R-MET) + 1 chemistry (R-CHEM) at outside rates, x 2 builds; the full-height spare is kept",
    days=(15, 45), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P1-T02", source="NASA-STD-6030; RATES",
    notes="In production a witness article is also built for every 6 flight parts (Class A1); continuous production keeps 4 tensile per build and an SPC build within 60 days.")
add(P, "P1-T03", "part", "inspection", "G4", 1, "CT and first article inspection of each article (passages, trapped powder, dimensions)",
    "NASA-STD-6030 (full-coverage special NDE, Class A); NASA-STD-5009C; ASTM E1570; AS9102", 4, "part", route="every article", rate="R-CT-P",
    fixed=(1500, 6000), days=(7, 21), where="outside", lab=f"industrial CT lab; {UOU_CT} for cut sections", deps="P1-T02; P1-P06",
    source="NASA-STD-5009; NASA-STD-6030")
add(P, "P1-T04", "part", "test", "G4", 6, "Pre-production article cut-up: metallography of posts, manifolds and face",
    "NASA-STD-6030 pre-production article evaluation", 1, "article", route="destructive", cost=(3000, 10000),
    method="estimate: sectioning and 10-20 metallographic mounts (R-MET), judgment", days=(10, 30), where="BYU",
    lab=BYU_MET, deps="P1-T03", source="NASA-STD-6030; BYU-EQUIP")
add(P, "P1-T05", "part", "test", "G4", 2, "Proof pressure (1.2x) and helium leak test of each circuit of each unit",
    "NASA-STD-5012C (proof factor 1.2); NASA-STD-6030 (every Class A and B part is proof tested); ASTM E499", 3, "unit",
    route="every article", cost=(3 * 1500, 3 * 6500),
    method="estimate: 3 units x ($1,000-4,000 proof (R-PROOF) + $500-2,500 leak (R-LEAK))", days=(5, 15), where="outside",
    lab="hydrostatic and leak test lab", deps="P1-T03", source="NASA-STD-5012; NASA-STD-6030; RATES")
add(P, "P1-T06", "part", "test", "G4", 3, "Water cold-flow calibration: flow coefficient per circuit, element uniformity",
    "program-specific (NASA practice)", 3, "unit", route="every article", rate="R-COLDFLOW", days=(10, 30),
    where="BYU+outside", lab="BYU water-flow bench (would need building) or an outside flow lab", deps="P1-T05",
    source="NASA-1.2K")
add(P, "P1-T07", "part", "test", "G4", 4, "Hot-fire qualification of two units, to at least 2x the service life in starts and seconds",
    "NASA-STD-5012C (qualification hot fire to 2x service life; 6 units for a pump-fed engine, at least 1 for a pressure-fed one); program qualification plan",
    2, "unit", route="qualification", cost=(70000, 500000),
    method="estimate: low = one Test Stand 115 campaign covering both units ($71,174 for a partner's printed hardware, NASA MSFC SAA8-2339939, 2024); high = two campaigns at $250,000 (R-HOTFIRE upper end, for LOX/H2 and more starts); days = the agreement's install, prep, review, test and wrap-up milestones (8 weeks) up to 20 weeks from signing",
    days=(56, 140), where="outside", lab="NASA MSFC Test Stand 115 class (1,200-2,500 lbf rigs) or a commercial stand",
    deps="P1-T06; P1-M02; P1-M08; P1-M09", source="NASA-STD-5012; NASA-1.2K; NASA-2013-HOTFIRE; NASA-SAA-TS115; RATES",
    notes="The printed PC020 injector (built 2012 in IN625) fired in MSFC test programs from June 2013 and passed 7,000 s of hot fire (AIAA-2018-4625). The engine-level campaign (6 engines to 2x life for a pump-fed engine) belongs to the engine program and is not counted here.")
add(P, "P1-T08", "part", "inspection", "G4", 5, "Post-fire CT, flow re-check and sectioning of one unit",
    "NASA-STD-6030; NASA-STD-5012C", 2, "unit", route="qualification", cost=(5000, 20000),
    method="estimate: 2 CT scans (R-CT-P) + 2 cold-flow checks (R-COLDFLOW) + one cut-up (R-MET)", days=(15, 40),
    where="BYU+outside", lab=f"industrial CT; {BYU_MET}", deps="P1-T07", source="NASA-STD-6030; NASA-STD-5012; RATES")
add(P, "P1-T11", "part", "test", "G4", 7, "Qualification pressure test of the third unit at 1.5x MEOP, then taken to failure",
    "NASA-STD-5012C (qualification pressure factor 1.5); NASA-STD-5019A", 1, "unit", route="qualification (destructive)", rate="R-BURST",
    days=(5, 20), where="outside", lab="hydrostatic burst cell", deps="P1-T06", source="NASA-STD-5012; NASA-STD-5019",
    notes="Shows the margin left above proof; the unit is sectioned afterwards with the post-fire unit.")
add(P, "P1-T09", "part", "review", "G5", "", "Qualification review: design values, structural and fracture assessment, M&P approval",
    "NASA-STD-6030 (AM control plan, QMS, part production plan); NASA-STD-5019A; NASA-STD-6016 MUA", 1, "package", route="certification",
    rate="R-REVIEW", days=(30, 90), where="outside", lab="NASA or the launch-vehicle prime as certifying authority, with BYU preparing the package",
    deps="P1-T08; P1-T04; P1-T10; P1-T11; P1-M03; P1-M04; P1-M06; P1-M07; P1-M10; P1-M11; P1-M12",
    source="NASA-STD-6030; NASA-STD-5019; NASA-STD-6016")

# =============================================================================================
# P2-tank: SDL / Velo3D half-ESPA Ti-6Al-4V propellant tank (spacecraft propulsion; qualified 2024)
# Route: what SDL did and published (SDL-PRES, SDL-TANK): NASA-STD-6030 Class A1 part, fracture critical
# per NASA-STD-5019, pressure vessel per SSCMAN 91-710 Vol. 3 (SDL cites its predecessor, AFSPCMAN 91-710) and AIAA S-080, GEVS environments. Material
# data by a point-design coupon program (68 specimens), not statistically based allowables; SDL lists a
# full NASA-STD-6030 material property suite as future work. Test tanks: SN1 (full qualification
# sequence), SN2 (pressure cycling to failure), SN6 (burst to failure).
# =============================================================================================
P = "P2-tank"
S_SDL = "SDL-PRES; SDL-TANK"
add(P, "P2-M01", "material", "test", "G1", "", "Powder lot acceptance (Ti-6Al-4V grade 5; SDL used a 53/20 um grade 5 powder; oxygen is the watch item)",
    "ASTM F2924 / F3302 chemistry; AMS 7002; ISO/ASTM 52907; ASTM E1409, E1447", 3, "powder lot", route="spec acceptance",
    rate="R-POWDER", days=(10, 25), where="BYU+outside", lab="BYU: SEM, ICP-MS; outside: O/N/H, PSD, flow", source="SDL-PRES; ASTM-F42; AMS7002; BYU-EQUIP")
add(P, "P2-P01", "process", "process", "G2", "", "Machine qualification of a large-format LPBF machine (Velo3D Sapphire class, 315 mm build circle)",
    "NASA-STD-6033; AMS 7032; ISO/ASTM 52941", 1, "machine", route="machine qualification", cost=(20000, 80000),
    method="estimate: calibrations and artifact builds on a large-format machine (judgment)", days=(20, 60), where="outside",
    lab="large-format LPBF service bureau (the tank does not fit FT-1; FT-1 prints the T3 wall-and-vane coupon only)",
    source="NASA-STD-6033; AMS7032; SDL-PRES")
add(P, "P2-P02", "process", "build", "G2", "", "Specimen builds: tensile, fatigue, fracture and thin-wall blanks in Z, XY and 45 deg, machined and net shape",
    "NASA-STD-6030 (QMP evidence); AMS 7003", 2, "build", route="point design (SDL)", rate="R-BUILD", days=(15, 45), where="outside",
    lab="large-format LPBF service bureau", deps="P2-P01; P2-M01", source="SDL-PRES; NASA-STD-6030; AMS7003",
    notes="SDL printed its specimens with the tanks at the same vendor; two builds is an estimate.")
add(P, "P2-P03", "process", "process", "G2", "", "Vacuum stress relief (593 C, 2 h, argon fan cool) and HIP (899 C, 2 h, 103 MPa) of specimen builds",
    "AMS 2801 stress relief; ASTM F3302 / F3001 HIP; ASTM F3301", 2, "furnace or HIP run", route="point design (SDL)", rate="R-HIP", days=(15, 40),
    where="outside", lab="HIP and vacuum heat-treat vendor", deps="P2-P02", source="SDL-PRES; SDL-TANK; ASTM-F42",
    notes="SDL: vacuum stress relief 1,100 F for 2 h, HIP 1,650 F for 2 h at 15,000 psi.")
nA, nB, nR = strength_counts(3)
add(P, "P2-M02", "material", "test", "G3", "", "Room-temperature tensile: 24 E8 (Z, XY, 45 deg; machined and as-printed) + 6 rectangular net-shape",
    "ASTM E8/E8M", 30, "specimen", nA, nB, 30, "point design (SDL)", rate="R-TEN", days=(15, 40),
    where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P2-P03", source="SDL-PRES; MMPDS; BYU-EQUIP",
    notes="SDL's counts. Strength analysis used mean-minus-3-sigma of these data and wrought values; A- and B-basis columns are what statistically based allowables would need.")
nA, nB, nR = fatigue_counts(2)
add(P, "P2-M03", "material", "test", "G3", "", "Low-cycle fatigue, strain controlled, R = 0.1, machined and as-printed Z (pressure cycles drive it)",
    "ASTM E606; ASTM E739", 12, "specimen", nA, nB, 12, "point design (SDL)", rate="R-LCF", days=(25, 60), where="BYU+outside",
    lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P2-P03", source="SDL-PRES; ASTM-E739; BYU-EQUIP")
add(P, "P2-M04", "material", "test", "G3", "", "High-cycle fatigue, stress controlled, R = 0.1, machined and as-printed (random vibration drives it)",
    "ASTM E466; ASTM E739", 12, "specimen", nA, nB, 12, "point design (SDL)", rate="R-HCF", days=(25, 70), where="BYU+outside",
    lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P2-P03", source="SDL-PRES; ASTM-E739; BYU-EQUIP")
add(P, "P2-M05", "material", "test", "G3", "", "Fracture toughness, EDM-notched printed specimens (SDL: KIc 53.6 ksi-in^0.5, used in NASGRO)",
    "ASTM E399; NASA-STD-5019A", 2, "specimen", "n/a", "n/a", 2, "point design (SDL)", rate="R-KIC",
    days=(20, 50), where="outside", lab=OUT_LAB, deps="P2-P03", source="SDL-PRES; NASA-STD-5019")
add(P, "P2-M09", "material", "test", "G3", "", "Fatigue crack growth rate, C(T), full da/dN curve to threshold (SDL: dKth 2.9 ksi-in^0.5)",
    "ASTM E647; NASA-STD-5019A", 6, "specimen", "n/a", "n/a", 6, "point design (SDL)", rate="R-FCGR",
    days=(30, 75), where="outside", lab=OUT_LAB, deps="P2-P03", source="SDL-PRES; NASA-STD-5019")
add(P, "P2-M06", "material", "test", "G3", "", "Chemistry: O, N, H, C and elements",
    "ASTM E1409, E1447, E1941, E2371", 1, "sample", route="point design (SDL)", rate="R-CHEM", days=(10, 25), where="BYU+outside",
    lab=BYU_CHEM, deps="P2-P03", source="SDL-PRES; ASTM-METHODS; BYU-EQUIP")
add(P, "P2-M07", "material", "test", "G3", "", "Density (and a metallographic section from the same blank)",
    "ASTM B311; ASTM E1245; ASTM E3", 1, "specimen", route="point design (SDL)", rate="R-MET", days=(7, 20), where="BYU",
    lab=BYU_MET, deps="P2-P03", source="SDL-PRES; BYU-EQUIP")
add(P, "P2-M10", "material", "test", "G3", "", "Thin-wall specimens: printed wall thickness and soundness at the 0.125 in wall and the vanes",
    "program-specific (NASA-STD-6030 surface texture and detail resolution)", 4, "specimen", route="point design (SDL)", rate="R-MET",
    days=(7, 20), where="BYU", lab=f"{BYU_MET}; Keyence VHX-7000 for thickness", deps="P2-P03", source="SDL-PRES; NASA-STD-6030; BYU-EQUIP")
add(P, "P2-M08", "material", "test", "G3", "", "Propellant compatibility (only for a green monopropellant; hydrazine has Ti-6Al-4V heritage)",
    "NASA-STD-6016; program-specific immersion test", 6, "coupon", route="if needed", cost=(10000, 40000),
    method="estimate: long-term immersion and analysis of 6 printed coupons (judgment)", days=(60, 180), where="outside",
    lab="propellant compatibility lab", deps="P2-P03", source="NASA-STD-6016; SDL-PRES")
add(P, "P2-P04", "process", "test", "G2", "", "CT technique qualification and flaw-detection demonstration (SDL's printed-properties case assumes a 0.008 in flaw)",
    "NASA-STD-5009B special NDE; ASTM E1570; MIL-HDBK-1823A", 1, "study", route="special NDE", rate="R-POD", days=(60, 150),
    where="outside", lab="industrial CT lab able to scan a 300 mm titanium tank", deps="P2-P02", source="NASA-STD-5009; SDL-PRES; SDL-TANK",
    notes="SDL ran NASGRO with 0.0875 in (standard NDE) and 0.008 in initial flaws; a flaw that small needs a demonstrated CT detection capability.")
add(P, "P2-P05", "process", "analysis", "G3", "", "Structural, modal, bolted-joint and fracture (NASGRO SC30, 4 cases) analysis: 80 cycles = 4x mission safe life",
    "NASA-STD-5019A; AIAA S-080; NASA-STD-5001; NASA-STD-5020", 1, "package", route="analysis", cost=(20000, 60000),
    method="estimate: 130-300 engineering hours at $150-200/h (judgment)", days=(20, 60), where="BYU+outside",
    lab="BYU or the tank designer; range and customer review", deps="P2-M05; P2-M09; P2-P04", source="NASA-STD-5019; AIAA-S-080; SDL-PRES")
add(P, "P2-T01", "part", "build", "G4", "", "Build test tanks: SN1 (qualification), SN2 (cycle to failure), SN6 (burst to failure) and a spare",
    "NASA-STD-6030 part production plan", 4, "tank", route="qualification articles", cost=(40000, 160000),
    method="estimate: 4 large-format builds at $10,000-40,000 each (machine days, about 98 in3 of part plus supports)",
    days=(20, 60), where="outside", lab="large-format LPBF service bureau", deps="P2-P03", source="SDL-PRES; SDL-TANK")
add(P, "P2-T02", "part", "process", "G4", "", "Post-process tanks: depowder, stress relief, HIP, EDM off the plate, ports machined to 1/4 in, precision clean (Level 100)",
    "AMS 2801; ASTM F3302; IEST-STD-CC1246 cleanliness", 4, "tank", route="qualification articles", cost=(15000, 60000),
    method="estimate: one HIP lot plus machining, EDM and precision cleaning of 4 tanks (judgment)", days=(20, 45),
    where="outside", lab="HIP vendor, machine shop, precision cleaning", deps="P2-T01", source="SDL-PRES; SDL-TANK",
    notes="SDL reached better than Level 100 particulate and R5E-2 non-volatile residue.")
add(P, "P2-T03", "part", "inspection", "G4", 1, "CT before testing: wall thickness, vanes, voids, inclusions, internal volume",
    "NASA-STD-5009C; ASTM E1570; AS9102", 3, "part", route="every test tank", rate="R-CT-L", fixed=(1500, 6000), days=(10, 30),
    where="outside", lab="industrial CT lab", deps="P2-T02; P2-P04", source="SDL-PRES; NASA-STD-5009")
add(P, "P2-T04", "part", "test", "G4", 2, "Proof test at 1.5x MEOP (600 psi)",
    "SSCMAN 91-710 Vol. 3 (AFSPCMAN 91-710 until 2022); AIAA S-080; NASA-STD-5001", 3, "unit", route="acceptance (every unit)", rate="R-PROOF",
    days=(3, 10), where="outside", lab="hydrostatic test lab", deps="P2-T03", source="SDL-PRES; SSCMAN-91-710; AFSPCMAN-91-710; AIAA-S-080",
    notes="SSCMAN 91-710: with a burst factor of 2 or more, proof is 1.5x MEOP with a 5-min hold; otherwise (1 + burst factor)/2 x MEOP. NDE and proof on every flight unit.")
add(P, "P2-T08", "part", "test", "G4", 3, "Burst pressure hold at 2x MEOP (800 psi) on SN1, no deformation or leak",
    "SSCMAN 91-710 Vol. 3 (AFSPCMAN 91-710 until 2022); AIAA S-080", 1, "unit", route="qualification", rate="R-BURST", days=(3, 10),
    where="outside", lab="hydrostatic burst cell", deps="P2-T04", source="SDL-PRES; SSCMAN-91-710; AFSPCMAN-91-710; AIAA-S-080")
add(P, "P2-T07", "part", "test", "G4", 4, "Pressure cycling 50-400 psi, 80 cycles (4x mission safe life) on SN1",
    "AIAA S-080 qualification cycling; NASA-STD-5019A safe life", 1, "unit", route="qualification", rate="R-CYCLE", days=(5, 20),
    where="outside", lab="hydrostatic test lab", deps="P2-T08", source="SDL-PRES; AIAA-S-080; NASA-STD-5019; SSCMAN-91-710",
    notes="SSCMAN 91-710 qualification: one vessel straight to burst, and a second cycled at 1.5x MEOP for 2 lifetimes or at MEOP for 4 lifetimes (at least 50 cycles) before burst; fatigue life factor 4.")
add(P, "P2-T06", "part", "test", "G4", 5, "Random vibration at GEVS qualification level, 14.1 Grms, 3 axes, at MEOP with nitrogen, 70% water fill",
    "GSFC-STD-7000 (GEVS); launch-vehicle environment", 1, "unit", route="qualification", rate="R-VIB", days=(15, 45),
    where="outside", lab="environmental test lab with a shaker rated for a pressurized, water-filled tank", deps="P2-T07",
    source="GEVS; SDL-PRES")
add(P, "P2-T11", "part", "test", "G4", 6, "Thermal cycling, 12 cycles from -20 C to 80 C, at MEOP with nitrogen, 13 thermocouples",
    "GSFC-STD-7000 (GEVS) thermal; program-specific", 1, "unit", route="qualification", rate="R-TCYC", days=(7, 21),
    where="outside", lab="environmental test lab (thermal chamber)", deps="P2-T06", source="SDL-PRES; GEVS",
    notes="GEVS does not ask for thermal cycling of a static propulsion tank; SDL ran it anyway.")
add(P, "P2-T05", "part", "test", "G4", 7, "Leak tests at MEOP: helium sniffer, helium vacuum leak, nitrogen pressure decay",
    "ASTM E499 / E1603; AIAA S-080", 1, "unit", route="qualification (and acceptance on flight units)", rate="R-LEAK", days=(3, 10),
    where="outside", lab="leak test lab", deps="P2-T11", source="SDL-PRES; AIAA-S-080; ASTM-METHODS")
add(P, "P2-T09", "part", "inspection", "G4", 8, "CT after testing: no deformation or damage against the pre-test scan",
    "NASA-STD-5009B; ASTM E1570", 1, "unit", route="qualification", rate="R-CT-L", days=(7, 21), where="outside",
    lab="industrial CT lab", deps="P2-T05", source="SDL-PRES; NASA-STD-5009")
add(P, "P2-T12", "part", "test", "G4", 9, "Pressure cycling to failure on SN2 (more than 1,000 cycles against the 80 required)",
    "AIAA S-080 (margin demonstration); NASA-STD-5019A", 1, "unit", route="qualification (to failure)", rate="R-CYCLE", days=(10, 30),
    where="outside", lab="hydrostatic test lab", deps="P2-T04", source="SDL-PRES")
add(P, "P2-T13", "part", "test", "G4", 10, "Burst to failure on SN6 (1,875 psi = 4.7x MEOP; crack through the 0.125 in wall, leak before burst) and fractography",
    "SSCMAN 91-710 Vol. 3 (AFSPCMAN 91-710 until 2022); AIAA S-080; NASA-STD-5019A", 1, "unit", route="qualification (to failure)", cost=(5000, 18000),
    method="estimate: one burst-to-failure test (R-BURST) plus SEM fractography (R-MET)", days=(7, 25), where="BYU+outside",
    lab="hydrostatic burst cell; BYU Microscopy Center SEM for fractography", deps="P2-T04", source="SDL-PRES; SDL-TANK; BYU-EQUIP; RATES")
add(P, "P2-T10", "part", "review", "G5", "", "Range-safety and qualification data package (pressure system compliance, MSPSP inputs, launch-provider review)",
    "SSCMAN 91-710 Vol. 3 (AFSPCMAN 91-710 until 2022); AIAA S-080; NASA-STD-6030; launch-provider payload requirements", 1, "package", route="certification", rate="R-REVIEW",
    days=(30, 120), where="outside", lab="launch range safety office, launch provider and the spacecraft customer, with BYU preparing the package",
    deps="P2-T09; P2-T12; P2-T13; P2-P05; P2-M02; P2-M03; P2-M04; P2-M06; P2-M07; P2-M10", source="SSCMAN-91-710; AFSPCMAN-91-710; AIAA-S-080; NASA-STD-6030; SDL-PRES",
    notes="SDL: some launch providers accept AM tanks only by exception.")

# =============================================================================================
# P3-fuelnozzle: GE LEAP fuel nozzle tip (CoCr LPBF), print proxy the Delavan tip's exit end.
# Route: FAA Part 33 engine part under AC 33.15-3 (June 2023). The AC gives no specimen counts. It asks
# for design minimums with MMPDS rigor from specimens spread over builds, plate locations, orientations,
# heights, thicknesses and powder lots; debits for thermal exposure and part features; properties held at
# the powder reuse limit; frozen key process variables; and a separate process validation on each
# machine. Planned: the OEM type-design route at MMPDS Volume II C-basis scale (T99). Reduced: a change
# to an existing type design carried by component tests with an S-basis-size coupon set (the GE90 T25
# housing went from final design to FAA certification in about four months).
# Scope, as for P1: the program ends with the part's own tests (pressure, flow, vibration, the combustor
# and coking rigs) and the compliance findings on them. The engine-level tests (33.87 endurance, 33.90
# initial maintenance inspection, teardown) belong to the engine program and are not counted here, as
# P1's engine-level hot fire is not (DAL PR 629, consistency check C9). Up to commit a92010e, row P3-T09
# carried a notional engine share ($2M-$20M, rate R-ENGINE); README, "Engine-level tests".
# =============================================================================================
P = "P3-fuelnozzle"
add(P, "P3-M01", "material", "test", "G1", "", "Powder lot acceptance (Co-28Cr-6Mo), 10 powder heats",
    "ASTM F3213 / F75 chemistry; AMS 7002; ISO/ASTM 52907; FAA AC 33.15-3 (properties at the powder reuse limit)", 10, "powder lot",
    route="MMPDS Volume II C-basis scale", rate="R-POWDER", days=(15, 40), where="BYU+outside", lab="BYU: SEM, ICP-MS; outside: O/N, PSD, flow",
    source="ASTM-F42; AMS7002; AC-33.15-3; MMPDS-VII; BYU-EQUIP",
    notes="MMPDS Volume II: 10 heats for C- or D-basis, 3 for S-basis. Reused powder is tested at its reuse limit.")
add(P, "P3-P01", "process", "process", "G2", "", "Machine qualification and a separate process validation on each of 5 production machines",
    "AMS 7032; ISO/ASTM 52941; FAA AC 33.15-3 (per-machine process validation)", 5, "machine", route="per-machine validation",
    cost=(75000, 300000), method="estimate: 5 machines x $15,000-60,000 for calibrations, artifact builds and validation coupons (judgment)",
    days=(30, 90), where="outside", lab="production LPBF machines at the part maker", source="AMS7032; AC-33.15-3; MMPDS-VII; GE-LEAP",
    notes="MMPDS Volume II C- and D-basis data come from at least 5 machines. GE: each new machine is calibrated to the material, and the procedure is repeated whenever a machine is added.")
add(P, "P3-P02", "process", "build", "G2", "", "Process qualification builds: key process variables frozen, 20 build cycles over the 5 machines",
    "AMS 7003; FAA AC 33.15-3 (frozen key process variables; a change means requalification)", 20, "build", 20, 10, 3,
    "MMPDS Volume II C-basis scale", rate="R-BUILD", days=(40, 100), where="outside", lab="production LPBF machines", deps="P3-P01; P3-M01",
    source="AMS7003; AC-33.15-3; MMPDS-VII", notes="Builds in MMPDS Volume II: C-basis 20, D-basis 10, S-basis 3.")
add(P, "P3-P03", "process", "process", "G2", "", "HIP and solution heat treatment of the qualification builds (20 lots)",
    "ASTM F3301; OEM heat-treat spec", 20, "furnace or HIP run", route="MMPDS Volume II C-basis scale", rate="R-HIP", days=(20, 60),
    where="outside", lab="HIP and vacuum heat-treat vendor", deps="P3-P02", source="ASTM-F42; MMPDS-VII")
add(P, "P3-M02", "material", "test", "G3", "", "Room-temperature tensile, XY, Z and 45 deg (design minimums with MMPDS rigor)",
    "ASTM E8/E8M; 14 CFR 33.15, 33.64(b); FAA AC 33.15-3; MMPDS Volume II", 300, "specimen", 300, 90, 30, "C-basis (T99/95), OEM type design",
    rate="R-TEN", days=(30, 75), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P3-P03",
    source="14CFR33; AC-33.15-3; MMPDS-VII; MMPDS-01; JMADD; BYU-EQUIP",
    notes="100 per orientation. AC 33.15-3 expects an ISO/IEC 17025 or Nadcap lab for record data. Reduced: 30 (MMPDS S-basis: 3 heats, 3 lots, 3 machines, 3 builds) when component tests carry the substantiation.")
add(P, "P3-M03", "material", "test", "G3", "", "Elevated-temperature tensile at two temperatures (about 650 and 870 C)",
    "ASTM E21; MMPDS indirect (derived) properties", 40, "specimen", 40, 40, 12, "indirect (ratio to RT)", rate="R-TEN-ET", days=(30, 70),
    where="outside", lab=OUT_LAB, deps="P3-P03", source="ASTM-METHODS; MMPDS-VII",
    notes="MMPDS Volume II indirect method: 20 at each temperature paired with 20 at room temperature, from 10 lots.")
nA, nB, nR = fatigue_counts(4)
add(P, "P3-M04", "material", "test", "G3", "", "Low-cycle fatigue at temperature (thermal cycling of the tip)",
    "ASTM E606; ASTM E739", nB, "specimen", nA, nB, nR, "design allowables (E739)", rate="R-LCF", days=(45, 120), where="outside",
    lab=OUT_LAB, deps="P3-P03", source="14CFR33; ASTM-E739", notes="4 curves: 2 temperatures x 2 orientations, 12 each.")
add(P, "P3-M05", "material", "test", "G3", "", "High-cycle fatigue at temperature, machined and as-built internal surface",
    "ASTM E466; ASTM E739", nB, "specimen", nA, nB, nR, "design allowables (E739)", rate="R-HCF", days=(45, 120),
    where="BYU+outside", lab=f"{BYU_FRAMES} (room temperature only); {OUT_LAB}", deps="P3-P03", source="14CFR33; ASTM-E739; BYU-EQUIP")
add(P, "P3-M06", "material", "test", "G3", "", "Creep and stress rupture", "ASTM E139", 18, "specimen", route="design curves",
    rate="R-CREEP", days=(60, 150), where="outside", lab=OUT_LAB, deps="P3-P03", source="ASTM-METHODS",
    notes="3 stresses x 2 temperatures x 3 replicates.")
add(P, "P3-M07", "material", "test", "G3", "", "Cyclic oxidation and hot corrosion", "program-specific (1,000 h furnace cycling)", 6, "coupon",
    route="screening", rate="R-OX", days=(50, 90), where="outside", lab="high-temperature materials lab", deps="P3-P03", source="RATES")
add(P, "P3-M08", "material", "test", "G3", "", "Chemistry, density and microstructure of printed CoCr",
    "ASTM F3213 / F75 limits; ASTM B311; ASTM E1245", 12, "specimen", route="process control", cost=(6 * 250 + 6 * 60, 6 * 700 + 6 * 600),
    method="estimate: 6 chemistry samples (R-CHEM, outside) + 6 metallography specimens (R-MET, BYU to outside)", days=(10, 25), where="BYU+outside",
    lab=f"{BYU_CHEM}; {BYU_MET}", deps="P3-P03", source="ASTM-F42; BYU-EQUIP; RATES")
add(P, "P3-M09", "material", "test", "G3", "", "Debits for thermal exposure and part features: thin-wall and as-built-surface coupons after aging",
    "FAA AC 33.15-3 (debits applied to the baseline design minimums)", 36, "specimen", route="debits on the baseline",
    cost=(24 * 300 + 12 * 500, 24 * 900 + 12 * 2000),
    method="estimate: 24 elevated-temperature tensile (R-TEN-ET) + 12 HCF (R-HCF) at outside rates",
    days=(45, 120), where="outside", lab=OUT_LAB, deps="P3-P03", source="AC-33.15-3; RATES",
    notes="Thin walls at 2 thicknesses x 2 orientations x 6 tensile, and 12 HCF on as-built internal surfaces, after exposure at service temperature.")
add(P, "P3-P04", "process", "test", "G2", "", "As-built internal surface roughness and its effect on flow (channel coupons)",
    "OEM process spec; ISO 21920", 12, "coupon", route="process qualification", cost=(2000, 12000),
    method="estimate: 12 channel coupons, CT (R-CT-C) and roughness (R-ROUGH), flow checks (R-FLOWCAL)", days=(15, 40),
    where="BYU+outside", lab=f"BYU Keyence and flow bench; {UOU_CT}", deps="P3-P02", source="BYU-EQUIP; RATES")
add(P, "P3-P05", "process", "test", "G2", "", "CT inspection technique for production nozzles and its detection capability",
    "ASTM E1570; ASTM E3166; MIL-HDBK-1823A", 1, "study", route="special NDE", rate="R-POD", days=(60, 150), where="outside",
    lab="industrial CT lab", deps="P3-P02", source="ASTM-F42")
add(P, "P3-T01", "part", "build", "G4", "", "Build qualification nozzle tips (rig set, burst units and spares, about 24)",
    "AMS 7003; OEM part production plan", 3, "build", route="qualification articles", rate="R-BUILD", fixed=(5000, 20000),
    days=(15, 40), where="outside", lab="production LPBF machine", deps="P3-P03", source="AMS7003; DELAVAN; CATALOG",
    notes="The print proxy is the Delavan nozzle tip's exit end (US 2014/0367494); the LEAP tip's geometry is grade D in the catalog.")
add(P, "P3-T02", "part", "process", "G4", "", "Post-process and join tips to stems (HIP, heat treat, machining, braze or weld)",
    "OEM process specs", 24, "tip", route="qualification articles", cost=(15000, 60000),
    method="estimate: 24 tips at $600-2,500 each for HIP, machining and joining (judgment)", days=(20, 50), where="outside",
    lab="OEM or supplier shop", deps="P3-T01", source="GE-LEAP")
add(P, "P3-T03", "part", "inspection", "G4", 1, "CT and first article inspection", "ASTM E1570; AS9102", 24, "part", route="every early-production part",
    rate="R-CT-P", fixed=(1500, 6000), days=(10, 30), where="outside", lab="industrial CT lab", deps="P3-T02; P3-P05", source="RATES")
add(P, "P3-T04", "part", "test", "G4", 2, "Proof pressure (the greatest of 1.1x max working, 1.33x normal working, or normal + 5 psi; 1-min hold) and leak test of each nozzle",
    "14 CFR 33.64(a)(1)", 24, "unit", route="every unit",
    cost=(24 * 1500, 24 * 6500), method="estimate: 24 units x ($1,000-4,000 proof (R-PROOF) + $500-2,500 leak (R-LEAK))",
    days=(10, 25), where="outside", lab="fuel-system test lab", deps="P3-T03", source="14CFR33; RATES")
add(P, "P3-T05", "part", "test", "G4", 3, "Flow number and spray pattern (patternation) of each nozzle", "OEM acceptance spec",
    24, "unit", route="every unit", rate="R-FLOWCAL", days=(5, 20), where="BYU+outside", lab="flow bench (BYU could build one) or OEM bench",
    deps="P3-T04", source="RATES")
add(P, "P3-T11", "part", "test", "G4", 4, "Burst test of three tips (the greatest of 1.15x max possible, 1.5x max working, or max possible + 5 psi)",
    "14 CFR 33.64(a)(2) and (b)", 3, "unit", route="qualification (destructive)", rate="R-BURST", days=(10, 30), where="outside",
    lab="fuel-system test lab", deps="P3-T05", source="14CFR33; RATES",
    notes="33.64(b): the test accounts for minimum material and process properties, operating temperature and any adverse geometry the type design allows.")
add(P, "P3-T06", "part", "test", "G4", 5, "Component vibration endurance on a shaker", "14 CFR 33.63 (the engine vibration survey covers the installed part)",
    2, "unit", route="qualification", rate="R-VIB", days=(15, 40), where="outside", lab="environmental test lab", deps="P3-T05", source="14CFR33; RATES")
add(P, "P3-T07", "part", "test", "G4", 6, "Combustor rig: ignition, lean blowout, emissions, pattern factor",
    "14 CFR 33 (operability); OEM rig plan", 1, "campaign", route="qualification", rate="R-RIG", days=(60, 180), where="outside",
    lab="engine OEM or NASA Glenn combustion rig", deps="P3-T05", source="14CFR33; NASA-SAA-ASCR; RATES",
    notes="A full-annular combustor campaign in NASA Glenn's Advanced Subsonic Combustion Rig cost $900,336, later amended to $1,370,473. The engine-level tests (33.87 endurance, 33.90 initial maintenance inspection, teardown) belong to the engine program and are not counted here, as for P1-T07.")
add(P, "P3-T08", "part", "test", "G4", 7, "Fuel coking and thermal cycling durability rig", "14 CFR 33.19 (durability); OEM rig plan",
    1, "campaign", route="qualification", rate="R-COKE", days=(60, 180), where="outside", lab="engine OEM rig",
    deps="P3-T05", source="14CFR33; RATES")
add(P, "P3-T10", "part", "review", "G5", "", "FAA compliance findings on the part's material, process and component tests, and production approval of the AM process",
    "14 CFR 33.15, 33.64; FAA AC 33.15-3; 14 CFR Part 21", 1, "package", route="certification", rate="R-REVIEW", days=(60, 180),
    where="outside", lab="FAA (with the engine OEM)",
    deps="P3-T06; P3-T07; P3-T08; P3-T11; P3-M02; P3-M03; P3-M04; P3-M05; P3-M06; P3-M07; P3-M08; P3-M09",
    source="14CFR33; AC-33.15-3; CFM-LEAP-1A; GE9X-CERT; GE-T25",
    notes="The engine-level tests that follow (33.87 endurance, 33.90 initial maintenance inspection, teardown) are the engine program's and are not counted, as for P1. The LEAP-1A type certificate (joint EASA and FAA, 20 Nov 2015) rested on 34 engines, over 6,500 h and 13,450 cycles, and the GE9X's on 9 engines and about 5,000 h; no public figure separates a nozzle's share. A new nozzle in an existing engine can go through as a change to the type design, as the GE90 T25 housing did in about four months.")

# =============================================================================================
# P4-pylonbracket: Arconic A350 XWB pylon bracket, Ti-6Al-4V LPBF (airframe, series production)
# Route: CS-25 / 14 CFR 25.603, 25.605(b) (each new fabrication method needs a test program), 25.613
# (B-basis for redundant structure, A-basis for a single load path) and EASA CM-S-008 Issue 04, whose
# policy covers parts of low or no criticality (Classes C and D after ASTM F3572) and accepts S-basis
# values for them. Airbus's classification of the bracket is not public, so the planned route is
# B-basis; S-basis is the reduced route if the bracket is Class C or D.
# =============================================================================================
P = "P4-pylonbracket"
add(P, "P4-M01", "material", "test", "G1", "", "Powder lot acceptance", "ASTM F2924 / F3001; AMS 7002; ISO/ASTM 52907; ASTM E1409, E1447",
    3, "powder lot", route="spec acceptance", rate="R-POWDER", days=(10, 25), where="BYU+outside", lab="BYU: SEM, ICP-MS; outside: O/N/H, PSD, flow",
    source="ASTM-F42; AMS7002; BYU-EQUIP", notes="3 lots so lot-to-lot variation enters the B-basis values (MMPDS S-basis structure: 3 heats, 3 lots).")
add(P, "P4-P01", "process", "process", "G2", "", "Machine qualification and supplier approval (Nadcap and airframer audit)",
    "AMS 7032; ISO/ASTM 52941; EASA CM-S-008 (machine OQ and process PQ over multiple builds)", 1, "machine", route="machine qualification",
    cost=(20000, 80000), method="estimate: calibrations, artifact builds and audit preparation (judgment)", days=(30, 90), where="outside",
    lab="production LPBF machine at the supplier", source="AMS7032; EASA-CM-S-008")
add(P, "P4-P02", "process", "build", "G2", "", "Process qualification builds (frozen parameters, key process parameters identified)",
    "AMS 7003; EASA CM-S-008; 14 CFR 25.605(b)", 5, "build", 20, 5, 3, "B-basis", rate="R-BUILD", days=(20, 50), where="outside",
    lab="production LPBF machine", deps="P4-P01; P4-M01", source="AMS7003; EASA-CM-S-008; 14CFR25; MMPDS-VII",
    notes="A column: 20 builds (MMPDS Volume II C-basis); reduced: 3 (S-basis).")
add(P, "P4-P03", "process", "process", "G2", "", "Stress relief and HIP", "AMS 2801; ASTM F3001; ASTM F3301", 3, "furnace or HIP run",
    route="process qualification", rate="R-HIP", days=(15, 40), where="outside", lab="HIP vendor", deps="P4-P02", source="ASTM-F42")
nA, nB, nR = strength_counts(3, 10)
add(P, "P4-M02", "material", "test", "G3", "", "Room-temperature tensile, XY, Z and 45 deg",
    "ASTM E8/E8M; 14 CFR 25.613(b)(2) (B-basis, redundant structure); MMPDS ch. 9", nB, "specimen", nA, nB, nR, "B-basis",
    rate="R-TEN", days=(20, 45), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P4-P03",
    source="14CFR25.613; MMPDS-01; MMPDS-VII; MASAAG-124; CMH-17; AR-03-19; EASA-CM-S-008; BYU-EQUIP",
    notes="30 per orientation supports a distribution-free T90/95 value (29 minimum). A single-load-path part needs A-basis (25.613(b)(1)): 100 per orientation. Reduced: S-basis, 30 in all from 3 lots and 3 builds, which CM-S-008 accepts for Class C and D.")
add(P, "P4-M03", "material", "test", "G3", "", "Compression, bearing and shear (indirect)", "ASTM E9, E238, B769; MMPDS indirect (derived) properties",
    30, "specimen", 60, 60, 30, "indirect (ratio to tensile)", rate="R-CBS", days=(20, 45), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}",
    deps="P4-P03", source="MMPDS-01; MMPDS-VII; BYU-EQUIP",
    notes="10 each. A and B columns: MMPDS indirect method, 20 per property paired with tensile from 10 lots.")
nA, nB, nR = fatigue_counts(4)
add(P, "P4-M04", "material", "test", "G3", "", "High-cycle fatigue S-N, machined and as-built, XY and Z", "ASTM E466; ASTM E739",
    nB, "specimen", nA, nB, nR, "design allowables (E739)", rate="R-HCF", days=(35, 90), where="BYU+outside",
    lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P4-P03", source="ASTM-E739; EASA-CM-S-008; BYU-EQUIP")
add(P, "P4-M05", "material", "test", "G3", "", "Fracture toughness and crack growth (only if 25.571 damage tolerance applies)",
    "ASTM E399; ASTM E647; 14 CFR 25.571", 12, "specimen", "n/a", "n/a", 12, "if needed",
    cost=(6 * 1000 + 6 * 1200, 6 * 3500 + 6 * 3000), method="estimate: 6 toughness x $1,000-3,500 (R-KIC) + 6 crack-growth x $1,200-3,000 (R-FCGR)",
    days=(30, 75), where="outside", lab=OUT_LAB, deps="P4-P03", source="ASTM-METHODS; 14CFR25; RATES",
    notes="Needed only if the bracket is a principal structural element. Trade press called it non-load-bearing; the Airbus and Arconic releases do not say.")
add(P, "P4-M06", "material", "test", "G3", "", "Chemistry, density and microstructure", "ASTM E1409, E1447, E2371; ASTM B311; ASTM E1245",
    12, "specimen", route="process control", cost=(6 * 60 + 6 * 60, 6 * 700 + 6 * 600),
    method="estimate: 6 chemistry samples (R-CHEM) + 6 metallography specimens (R-MET)", days=(10, 25), where="BYU+outside",
    lab=f"{BYU_CHEM}; {BYU_MET}", deps="P4-P03", source="ASTM-METHODS; BYU-EQUIP; RATES")
add(P, "P4-P04", "process", "test", "G2", "", "Witness coupons on each qualification build (tensile, density)",
    "EASA CM-S-008; AMS 7003", 15, "specimen", route="process control", rate="R-TEN", days=(10, 25), where="BYU+outside",
    lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P4-P03", source="EASA-CM-S-008; AMS7003")
add(P, "P4-T01", "part", "build", "G4", "", "Build first articles (6 brackets)", "AS9100 part production plan", 1, "build",
    route="qualification articles", rate="R-BUILD", fixed=(2000, 8000), days=(10, 30), where="outside", lab="production LPBF machine",
    deps="P4-P03", source="AIRBUS-A350; ARCONIC-AMD")
add(P, "P4-T02", "part", "process", "G4", "", "Post-process: stress relief, HIP, machining of interfaces", "AMS 2801; supplier specs", 6, "bracket",
    route="qualification articles", cost=(4000, 18000), method="estimate: one HIP lot plus 5-axis machining of 6 brackets (judgment)",
    days=(15, 40), where="outside", lab="HIP vendor and machine shop", deps="P4-T01", source="ARCONIC-AMD")
add(P, "P4-T03", "part", "inspection", "G4", 1, "CT and first article inspection", "ASTM E1570; AS9102", 6, "part", route="every first article",
    rate="R-CT-P", fixed=(1500, 6000), days=(7, 21), where="outside", lab="industrial CT lab", deps="P4-T02", source="RATES")
add(P, "P4-T04", "part", "test", "G4", 2, "Static test: limit load (no detrimental deformation) and ultimate load (1.5x limit, held 3 s)",
    "14 CFR 25.303, 25.305, 25.307; 25.621 casting factors as the analog for AM special factors", 3, "article", route="qualification",
    rate="R-STATIC", days=(10, 30), where="BYU+outside", lab=f"{BYU_FRAMES} with a bolted fixture; or the airframer's lab", deps="P4-T03",
    source="14CFR25; AC-20-107B; BYU-EQUIP",
    notes="Three articles mirrors 25.621(c)(2): a critical casting with a 1.25 factor needs 3 castings static tested, a 1.5 factor needs 1. The FAA's AM roadmap studied special factors 'similar to casting factors'.")
add(P, "P4-T05", "part", "test", "G4", 3, "Part fatigue test to 2-3 design lives", "14 CFR 25.571 (if applicable); airframer fatigue spec",
    2, "article", route="qualification", rate="R-PARTFAT", days=(30, 90), where="BYU+outside", lab=f"{BYU_FRAMES}; or the airframer's lab",
    deps="P4-T03", source="14CFR25; BYU-EQUIP")
add(P, "P4-T06", "part", "test", "G4", 4, "Installation and fit check on the pylon", "airframer installation drawing", 1, "article", route="qualification",
    cost=(2000, 10000), method="estimate: fit check at the airframer (judgment)", days=(5, 20), where="outside", lab="airframer",
    deps="P4-T03", source="AIRBUS-A350")
add(P, "P4-T07", "part", "review", "G5", "", "Compliance review (CS 25.603, 25.605, 25.613; CM-S-008 early engagement) and airframer approval",
    "14 CFR 25.603, 25.605, 25.613; EASA CM-S-008", 1, "package", route="certification", rate="R-REVIEW", days=(30, 120),
    where="outside", lab="airframer design organization and EASA", deps="P4-T04; P4-T05; P4-T06; P4-M02; P4-M03; P4-M04; P4-M06",
    source="14CFR25.613; EASA-CM-S-008")

# =============================================================================================
# P5-kickbracket: F-22 cockpit kick-panel bracket, titanium replacing aluminum (USAF depot spare)
# Route: USAF substitution of a new material and process on a certified weapon system (AWB-1015): the
# chief engineer assesses the airworthiness impact, AFLCMC/EZP and a Change Evaluation Team (AFLCMC and
# AFRL) evaluate it with EZ-SB-13-001A, and the qualification program follows an approved plan.
# EZ-SB-13-001A rates any AM substitution high risk; for a non-critical part it accepts S-basis static
# data, and its fatigue equivalence is 54 tests (9 x 3 stress levels x 2 R ratios, 5 per combination at
# minimum). EZ-SB-19-01: a normal-controls (NC) part needs durability only, with a 0.01 in initial flaw.
# Reported for the real part: "stress testing", a trial installation in Dec 2018, in-service monitoring
# until the next depot visit, then fleet release if validated.
# =============================================================================================
P = "P5-kickbracket"
add(P, "P5-P04", "process", "review", "G2", "", "Airworthiness impact assessment, Change Evaluation Team review and approved qualification plan",
    "USAF AWB-1015; EZ-SB-13-001A; MIL-HDBK-516C; DoDI 5000.93", 1, "package", route="depot approval", cost=(10000, 40000),
    method="estimate: 60-200 engineering hours at $150-200/h for the substitution request and plan (judgment)", days=(30, 120),
    where="outside", lab="F-22 chief engineer, AFLCMC/EZP and the Change Evaluation Team (AFLCMC and AFRL)",
    source="AWB-1015; EZ-SB-13-001A; MIL-HDBK-516; DODI-5000.93",
    notes="No USAF document states durations for these steps; the days are a judgment.")
add(P, "P5-M01", "material", "test", "G1", "", "Powder lot certification review and check test", "ASTM F2924 / F3001; ISO/ASTM 52907; ASTM E1409",
    3, "powder lot", route="S-basis (3 lots)", rate="R-POWDER", days=(10, 25), where="BYU+outside", lab="BYU: SEM, ICP-MS; outside: O/N/H",
    source="ASTM-F42; MMPDS-01; BYU-EQUIP", notes="MMPDS S-basis needs at least 3 heats or lots.")
add(P, "P5-P01", "process", "process", "G2", "", "Depot machine and process qualification", "NASA-STD-6033 or AMS 7032 practice; ISO/ASTM 52941; DoDI 5000.93",
    1, "machine", route="machine qualification", cost=(15000, 60000), method="estimate: calibrations and artifact builds (judgment)",
    days=(20, 60), where="outside", lab="depot or service-bureau LPBF machine (Ogden Air Logistics Complex)", source="DODI-5000.93; AMS7032; AF-F22")
add(P, "P5-P02", "process", "build", "G2", "", "Process lock builds with witness coupons", "AMS 7003; EZ-SB-13-001A (specimens see all production processing)",
    3, "build", route="S-basis (3 builds)", rate="R-BUILD", days=(15, 40), where="outside", lab="depot LPBF machine",
    deps="P5-P01; P5-M01; P5-P04", source="AMS7003; EZ-SB-13-001A")
add(P, "P5-P03", "process", "process", "G2", "", "Stress relief and HIP", "AMS 2801; ASTM F2924 / F3001", 2, "furnace or HIP run",
    route="process qualification", rate="R-HIP", days=(10, 30), where="outside", lab="HIP vendor", deps="P5-P02", source="ASTM-F42")
nA, nB, nR = strength_counts(2, 5)
add(P, "P5-M02", "material", "test", "G3", "", "Room-temperature tensile, XY and Z, against the aluminum part's design values",
    "ASTM E8/E8M; EZ-SB-13-001A (MMPDS Table 9.2.4 sampling; S-basis may serve a non-critical part)", 30, "specimen", nA, nB, nR, "S-basis",
    rate="R-TEN", days=(10, 30), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P5-P03",
    source="EZ-SB-13-001A; MMPDS-01; MASAAG-124; AF-F22; BYU-EQUIP",
    notes="S-basis: 30 from 3 lots. A semi-critical or critical part would need A- or B-basis, as the chief engineer decides. Reduced: a point design with 10 witness coupons, if the part-level static test carries the substantiation.")
add(P, "P5-M03", "material", "test", "G3", "", "Fatigue equivalence to the baseline (5 per combination: 3 stress levels x 2 R ratios)",
    "ASTM E466; EZ-SB-13-001A (54 tests at 9 per combination; at least 5 if 9 is impractical); EZ-SB-19-01 durability", 30, "specimen", 54, 30, 12,
    "fatigue equivalence (reduced)", rate="R-HCF", days=(30, 90), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}",
    deps="P5-P03", source="EZ-SB-13-001A; EZ-SB-19-01; ASTM-E739; BYU-EQUIP",
    notes="Pass: mean and R90 life above 80% of the baseline in 5 of the 6 combinations (2-parameter Weibull). A column: the full 54; reduced: 12, ASTM E739 research level on 2 curves.")
add(P, "P5-M05", "material", "test", "G3", "", "Fatigue crack growth for the durability analysis (0.01 in initial flaw)",
    "ASTM E647; EZ-SB-13-001A (at least 3 replicates per condition); EZ-SB-19-01", 6, "specimen", route="durability analysis",
    rate="R-FCGR", days=(30, 75), where="outside", lab=OUT_LAB, deps="P5-P03", source="EZ-SB-13-001A; EZ-SB-19-01; ASTM-METHODS",
    notes="3 replicates x 2 R ratios. Damage tolerance applies only to fracture-critical parts; durability applies to all four classes.")
add(P, "P5-M04", "material", "test", "G3", "", "Chemistry, density and microstructure", "ASTM E1409, E2371; ASTM B311; ASTM E1245", 6, "specimen",
    route="process control", cost=(3 * 60 + 3 * 60, 3 * 700 + 3 * 600), method="estimate: 3 chemistry samples (R-CHEM) + 3 metallography specimens (R-MET)",
    days=(7, 20), where="BYU+outside", lab=f"{BYU_CHEM}; {BYU_MET}", deps="P5-P03", source="ASTM-METHODS; BYU-EQUIP; RATES")
add(P, "P5-T01", "part", "inspection", "G4", 1, "First article inspection, CT and fit check against the kick panel", "AS9102; ASTM E1570",
    3, "part", route="every first article", rate="R-CT-P", fixed=(1000, 4000), days=(7, 21), where="BYU+outside",
    lab="BYU CMM or Keyence for dimensions; industrial CT outside", deps="P5-P03", source="AF-F22; RATES",
    notes="EZ-SB-13-001A requires volumetric NDI on critical and semi-critical AM parts only; CT here checks the first articles.")
add(P, "P5-T02", "part", "test", "G4", 2, "Static (\"stress\") test of the bracket to limit and ultimate load", "MIL-STD-1530D; MIL-HDBK-516C",
    3, "article", route="qualification", rate="R-STATIC", days=(10, 30), where="BYU+outside", lab=f"{BYU_FRAMES} with a fixture",
    deps="P5-T01", source="AF-F22; MIL-STD-1530; BYU-EQUIP",
    notes="The OEM's modifications manager: \"we had to go through stress testing to make sure the part could withstand the loads it would be experiencing\".")
add(P, "P5-T03", "part", "test", "G4", 3, "Durability test of the bracket (only if the part category calls for it)", "EZ-SB-19-01; MIL-STD-1530D",
    1, "article", route="if needed", rate="R-PARTFAT", days=(20, 60), where="BYU+outside", lab=f"{BYU_FRAMES}", deps="P5-T01",
    source="EZ-SB-19-01; MIL-STD-1530; BYU-EQUIP")
add(P, "P5-T04", "part", "review", "G5", "", "Engineering authority approval of the AM spare (part category, CSI screening, disposition)",
    "MIL-HDBK-516C; MIL-STD-1530D; EZ-SB-19-01; EZ-SB-13-001A; DoDI 5000.93", 1, "package", route="depot approval", cost=(15000, 80000),
    method="estimate: 100-400 engineering hours at $150-200/h for the package and the F-22 program office review (judgment)",
    days=(30, 120), where="outside", lab="F-22 program engineering authority with the OEM", deps="P5-T02; P5-T03; P5-M02; P5-M03; P5-M04; P5-M05",
    source="MIL-HDBK-516; EZ-SB-19-01; EZ-SB-13-001A; DODI-5000.93")
add(P, "P5-T05", "part", "test", "G5", 4, "Trial installation on one aircraft and in-service monitoring until it returns to depot",
    "depot engineering disposition", 1, "aircraft", route="in-service evaluation", cost=(5000, 30000),
    method="estimate: installation labor and inspections at depot (judgment); days run to the aircraft's next depot visit (judgment, interval not published here)",
    days=(365, 2190), where="outside", lab="Ogden Air Logistics Complex (574th AMXS, Hill AFB)", deps="P5-T04", source="AF-F22",
    notes="Air Force: the part \"will be monitored while in service and inspected\" when the aircraft returns to Hill AFB; if validated, it goes on all F-22s at maintenance.")
add(P, "P5-T06", "part", "review", "G5", "", "Fleet release: technical order change, installed on every F-22 at its depot visit",
    "technical order process", 1, "package", route="fleet release", cost=(5000, 30000), method="estimate: technical order change (judgment)",
    days=(30, 90), where="outside", lab="F-22 program office and depot", deps="P5-T05", source="AF-F22")

# =============================================================================================
# P6-horn: PolarCube 118.75 GHz corrugated feed horn, AlSi10Mg LPBF (space RF, CubeSat)
# Route: NASA-STD-6030 Class C, as its Appendix B allows for non-safety parts on a Class D (CubeSat)
# mission: a QMP-C of 6 tensile coupons, 2 tensile witness coupons per build, no NDE or pre-production
# article, no statistical allowables (typical properties through an MUA or the part production plan).
# In Europe the same part is ECSS-Q-ST-70-80C class 3 (non-critical, non-structural, contained).
# Environments: GEVS protoflight. FT-1 can print this part (AlSi10Mg is its first powder).
# =============================================================================================
P = "P6-horn"
add(P, "P6-M01", "material", "test", "G1", "", "Powder lot acceptance (AlSi10Mg; or 319-type Al-Si-Cu, issue 480)",
    "ASTM F3318 chemistry; ISO/ASTM 52907; AMS 7002", 1, "powder lot", route="spec acceptance", rate="R-POWDER", days=(5, 20),
    where="BYU+outside", lab="BYU: SEM, ICP-MS, SEM image PSD (and the BYU atomizer makes the powder); outside: O, laser PSD, flow",
    source="ASTM-F42; BYU-EQUIP; DAL-480",
    notes="The 319-type alloy is the Al-Si-Cu bar an outside academic group sends the lab to atomize (DAL issue 480, PR 481).")
add(P, "P6-P01", "process", "process", "G2", "", "FT-1 machine qualification: laser power, spot, scanner calibration, artifacts",
    "NASA-STD-6033 (scaled to class); ISO/ASTM 52941; ISO/ASTM 52902", 1, "machine", route="machine qualification", cost=(3000, 15000),
    method="estimate: BYU labor and instruments, two artifact builds (judgment)", days=(10, 30), where="BYU", lab="FT-1 desktop LPBF (DAL PR 294)",
    source="NASA-STD-6033; ASTM-F42")
add(P, "P6-P02", "process", "build", "G2", "", "QMP-C and parameter lock for thin features (0.28 mm teeth, 0.56 mm slots), 2 tensile witnesses per build",
    "NASA-STD-6030 QMP-C and Class C witness testing; ECSS-Q-ST-70-80C", 4, "build", route="process qualification", rate="R-BUILD", days=(5, 20),
    where="BYU", lab="FT-1 (D40 plate; the planned tall D40 module of PR 562 fits the whole horn)", deps="P6-P01; P6-M01",
    source="NASA-STD-6030; ECSS-Q-ST-70-80C; FT1-MODULES")
add(P, "P6-P03", "process", "process", "G2", "", "Stress relief (ASTM F3318 condition) of builds", "ASTM F3318; ASTM F3301", 2, "furnace or HIP run",
    route="process qualification", rate="R-HIP", days=(2, 10), where="BYU", lab="BYU lab furnace (stress relief about 300 C, 2 h)",
    deps="P6-P02", source="ASTM-F42")
nA, nB, nR = strength_counts(2, 3)
add(P, "P6-M02", "material", "test", "G3", "", "Room-temperature tensile (sub-size E8), XY and Z, against ASTM F3318 minimums",
    "ASTM E8/E8M; ASTM F3318; NASA-STD-6030 QMP-C (6 tensile); ECSS-Q-ST-70-80C pre-verification (at least 9 tensile)", 12, "specimen",
    nA, nB, 6, "typical properties (Class C)", rate="R-TEN", days=(5, 30), where="BYU+outside",
    lab=f"{BYU_FRAMES}; bars printed on FT-1's build modules (PR 562)", deps="P6-P03", source="NASA-STD-6030; ECSS-Q-ST-70-80C; ASTM-F42; FT1-MODULES; BYU-EQUIP",
    notes="6 per orientation. A Class C RF part needs typical properties, not allowables. Reduced: the 6-coupon QMP-C; ECSS class 3 asks for 3 tensile or one full-height blank.")
add(P, "P6-M03", "material", "test", "G3", "", "Density, porosity and microstructure", "ASTM B311; ASTM E1245; ECSS-Q-ST-70-80C (3 density, 3 metallography)",
    6, "specimen", route="process control", rate="R-MET", days=(3, 10), where="BYU", lab=BYU_MET, deps="P6-P03",
    source="ECSS-Q-ST-70-80C; BYU-EQUIP")
add(P, "P6-M04", "material", "test", "G3", "", "Chemistry (Si, Mg, Fe) of printed material", "ASTM F3318 limits", 3, "sample",
    route="spec acceptance", rate="R-CHEM", days=(5, 15), where="BYU", lab=BYU_CHEM, deps="P6-P03", source="ASTM-F42; BYU-EQUIP")
add(P, "P6-P04", "process", "process", "G2", "", "Surface finishing (bead blast, Ra 7.6 to 3.2 um) and conversion coat qualification",
    "MIL-DTL-5541 (if coated); ISO 21920 roughness", 6, "coupon", route="process qualification", cost=(500, 4000),
    method="estimate: bead-blast trials and roughness checks on 6 coupons at BYU; coating at a vendor if used (judgment)", days=(5, 20),
    where="BYU+outside", lab="BYU bead blaster and Keyence; coating vendor", deps="P6-P02", source="IEEE-HORN; BYU-EQUIP")
add(P, "P6-T01", "part", "build", "G4", "", "Build protoflight and spare horns", "NASA-STD-6030 Class C part production plan", 1, "build",
    route="protoflight", rate="R-BUILD", days=(2, 7), where="BYU", lab="FT-1 with the tall D40 module (PR 562), or a service bureau",
    deps="P6-P03", source="NASA-STD-6030; FT1-MODULES; IEEE-HORN")
add(P, "P6-T02", "part", "inspection", "G4", 1, "CT and dimensional check of corrugations and aperture", "ASTM E1570",
    3, "part", route="every part", rate="R-CT-C", days=(5, 20), where="outside", lab=UOU_CT, deps="P6-T01", source="NIST-HORN; BYU-EQUIP",
    notes="Class C needs no NDE; the CT checks RF geometry. NIST measured the original aperture at 13.98 mm against 13.91 mm designed.")
add(P, "P6-T03", "part", "inspection", "G4", 2, "Surface roughness of the bore and corrugations", "ISO 21920", 3, "part", route="every part",
    rate="R-ROUGH", days=(1, 5), where="BYU", lab="BYU Keyence VHX-7000 (focus variation)", deps="P6-T02; P6-P04", source="IEEE-HORN; BYU-EQUIP")
add(P, "P6-T04", "part", "test", "G4", 3, "Return loss (S11) near 118.75 GHz", "program RF spec", 3, "part", route="every part", rate="R-VNA",
    days=(5, 20), where="outside", lab="millimeter-wave lab with a VNA and frequency extenders (Texas A&M iEMSL, NIST Boulder or a university)", deps="P6-T03",
    source="NIST-HORN; RATES")
add(P, "P6-T05", "part", "test", "G4", 4, "Gain and far-field patterns at 118.75 GHz", "program RF spec", 1, "part", route="protoflight",
    rate="R-RANGE", days=(10, 45), where="outside", lab="millimeter-wave antenna range (NIST CROMMA measured the original: 20.32 dB +-0.5 dB)",
    deps="P6-T04", source="NIST-HORN; IEEE-HORN; RATES")
add(P, "P6-T06", "part", "test", "G4", 5, "Random vibration at protoflight level, 14.1 Grms for 1 min per axis (component) or CubeSat level",
    "GSFC-STD-7000B (GEVS); CubeSat dispenser requirements", 1, "unit", route="protoflight", rate="R-VIB", days=(10, 30), where="outside",
    lab="environmental test lab", deps="P6-T05", source="GEVS; HSFL-RATES",
    notes="GEVS generalized random vibration for components up to 22.7 kg on expendable launch vehicles: 14.1 Grms for qualification and protoflight (qualification 2 min per axis, protoflight 1 min), 10.0 Grms for acceptance.")
add(P, "P6-T07", "part", "test", "G4", 6, "Thermal vacuum cycling at protoflight margins", "GSFC-STD-7000B (GEVS)", 1, "campaign", route="protoflight", rate="R-TVAC",
    days=(10, 30), where="outside", lab="thermal vacuum chamber", deps="P6-T06", source="GEVS; HSFL-RATES",
    notes="GEVS: 10 C beyond predicted temperatures, and at least 12 thermal cycles before flight summed over assembly levels.")
add(P, "P6-T08", "part", "test", "G4", 7, "Post-environment RF re-check (S11 and a pattern cut)", "program RF spec", 1, "part", route="protoflight",
    cost=(3000, 15000), method="estimate: one VNA session (R-VNA) plus a reduced range session (R-RANGE)", days=(5, 30), where="outside",
    lab="millimeter-wave lab", deps="P6-T07", source="NIST-HORN; RATES")
add(P, "P6-T09", "part", "review", "G5", "", "Mission M&P and AM control plan sign-off; launch-provider compliance",
    "NASA-STD-6030 (Class C, AM control plan); NASA-STD-6016; GEVS", 1, "package", route="certification",
    cost=(5000, 30000), method="estimate: 40-150 engineering hours for a CubeSat payload package (judgment)", days=(10, 45),
    where="BYU+outside", lab="BYU prepares; mission assurance and launch provider review", deps="P6-T08; P6-M02; P6-M03; P6-M04",
    source="NASA-STD-6030; NASA-STD-6016; GEVS")


def write():
    with open(HERE / "test_matrix.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in ROWS:
            w.writerow(r)
    with open(HERE / "sources.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "title", "url"])
        for k, (t, u) in SOURCES.items():
            w.writerow([k, t, u])
    with open(HERE / "rates.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rate_id", "unit", "outside_low_usd", "outside_high_usd", "byu_low_usd", "byu_high_usd", "what", "basis"])
        for k, r in RATES.items():
            b = r["byu"] or ("", "")
            w.writerow([k, r["unit"], r["out"][0], r["out"][1], b[0], b[1], r["what"], r.get("basis", "estimate (draft 1): judgment from typical commercial and university lab prices; being sourced")])


def check():
    ids = {r["row_id"] for r in ROWS}
    assert len(ids) == len(ROWS), "duplicate row_id"
    for r in ROWS:
        for d in filter(None, (x.strip() for x in r["depends_on"].split(";"))):
            assert d in ids, f"{r['row_id']} depends on unknown {d}"
        for key in filter(None, (x.strip() for x in r["source"].split(";"))):
            assert key in SOURCES, f"{r['row_id']}: unknown source key {key}"
        assert r["level"] in {"material", "process", "part"}
        assert r["byu_or_outside"] in {"BYU", "outside", "BYU+outside"}
        assert r["cost_low_usd"] <= r["cost_high_usd"] and r["days_low"] <= r["days_high"], r["row_id"]
        assert r["estimate_method"].lower().startswith(("estimate", "published")), f"{r['row_id']}: label the estimate"


if __name__ == "__main__":
    check()
    write()
    print(f"{len(ROWS)} rows for {len({r['part_id'] for r in ROWS})} parts -> {HERE / 'test_matrix.csv'}")
