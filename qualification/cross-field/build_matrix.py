"""Build qualification/cross-field/test_matrix.csv: how the six anchor parts outside aerospace get qualified.

    python qualification/cross-field/build_matrix.py      # writes test_matrix.csv, sources.csv and rates.csv
    python qualification/cross-field/plan.py              # schedule, gates, summary, figures, README tables

Issue 638 (thread 3 of the next wave planned on DAL issue 569). The six anchor parts and their IDs come from
reference-parts/cross-field/ANCHORS_NEXT.md (PR 630). Edit the rows here, not the CSV. Thread 2 (test-sequence
animations, DAL issue 637) and thread 5 (the twin's qualification gates, byu-vcl issue 588) read
test_matrix.csv, so the file name and the column set (COLUMNS below) stay fixed. The columns are the same as
the aerospace wave's qualification/test_matrix.csv (DAL issue 572, PR 590), so the two waves can be merged.

Every cost and duration that does not come straight from a source is an estimate, and its row says how it
was made in `estimate_method`. Most are "count x unit rate" with the unit rates in RATES (written to
rates.csv with their basis), plus a fixed part for fixtures or setup; durations are lab queue plus run
time. Conventions (the same as PR 590's):

* cost_low/high_usd and days_low/high are for the planned route (`route`, `specimens`), in 2026 US dollars.
* byu_or_outside is BYU, outside, or BYU+outside. For BYU+outside rows the low cost assumes BYU runs the
  test for development and screening, and the high cost assumes an accredited outside lab runs it for the
  record (an FDA submission, an NQA-1 experiment file or an OEM's material specification needs data from a
  lab with the matching quality program, which a university teaching and research lab does not have by
  default).
* specimens_a_basis / specimens_b_basis hold the counts a full A- or B-basis design-value program would
  need for that property; specimens_reduced holds the count for the reduced route named in `notes`. For
  fatigue rows, where A- and B-basis are not defined, the three columns hold ASTM E739 replication levels
  (reliability, design allowables, research and development). "n/a" means the idea does not apply
  (device tests, inspections, reviews).
* gate is G1 to G5, with the meanings in GATES. G5 is "approved for service": FDA clearance or approval
  (I1, I3), experiment authorization and a first irradiation (N2), lead use assemblies and region-reload
  readiness (N1), or the OEM's release after engine and field validation (E1, E2).
* sequence orders the part-level tests on the qualification articles (1 = first), as thread 2 animates
  them; blank for rows outside that sequence.
"""

import csv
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
    "G2": "process locked (machine and process qualified or validated; parameters, heat treatment, cleaning and powder reuse frozen)",
    "G3": "design values in hand (the material data the design, the safety basis or the submission uses)",
    "G4": "part qualified (qualification-article tests passed)",
    "G5": "approved for service (FDA clearance or approval; experiment authorization and first irradiation; lead use assemblies and region reload; OEM release after engine and field validation)",
}

# ---------------------------------------------------------------------------------------------
# Unit rates (2026 USD). out = accredited outside lab; byu = BYU internal (estimate: technician and
# student time at internal rates plus consumables and shop machining). The first block is copied
# unchanged from the aerospace wave (PR 590, qualification/build_matrix.py) so the two waves price the
# same tests the same way; the second block is new for the parts outside aerospace.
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
    "R-HCF": dict(unit="specimen", out=(500, 2000), byu=(150, 500),
                  what="high-cycle fatigue, ASTM E466, to 1e7-cycle runout",
                  basis="$300-2,000 per test at third-party labs, with waits of weeks to months (Accuris/ESDU Honda Aircraft case study, 2024, https://accuristech.com/case-studies/honda-aircraft-esdu-case-study/); cross-check: frame rental $350/day or $1,400/week + $75/h staff (Georgia Tech MPCF, FY22), and a 1e7-cycle runout at 20-30 Hz takes 4-6 frame-days; plus machining and low-stress finishing $150-400 (estimate). BYU: frame time at internal rates plus machining (estimate)"),
    "R-LCF": dict(unit="specimen", out=(800, 2500), byu=(250, 700),
                  what="strain-controlled low-cycle fatigue, ASTM E606",
                  basis="upper part of the $300-2,000 per test range (Accuris/ESDU 2024), since strain control needs an extensometer, plus machining (estimate); fatigue frame $134.84 per frame-hour external (Univ. of Washington ME Mechanical Test Lab)"),
    "R-KIC": dict(unit="specimen", out=(1000, 3500), byu=(300, 900),
                  what="fracture toughness, ASTM E399 or E1820",
                  basis="anchored to about $1,000-2,000 per fatigue-crack-growth coupon test (Bhachu et al. 2016), since toughness also needs fatigue precracking; NASA Langley's reimbursable fracture-toughness agreement with a testing firm was $29,935 (2025, count not stated; NASA domestic agreements list as of 2026-09-30) as a campaign cross-check"),
    "R-CREEP": dict(unit="specimen", out=(1500, 8000), byu=None,
                    what="creep or stress rupture, ASTM E139",
                    basis="estimate: Measurlabs lists creep from EUR 89 per sample plus EUR 97 per order, scaling with temperature, load and duration (https://measurlabs.com/products/creep-and-stress-rupture-of-metals-by-iso-204-and-astm-e139/); a 1,000-h rupture test ties a frame up for about 6 weeks (frame rental $1,400/week at Georgia Tech MPCF, FY22)"),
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
    "R-PROOF": dict(unit="unit", out=(1000, 4000), byu=None,
                    what="hydrostatic proof test with hold, per unit",
                    basis="estimate: no public per-part price (Element, ATS and RISE quote per job, RISE 'price on tender'); fixture and a test-day of labor"),
    "R-LEAK": dict(unit="unit", out=(500, 2500), byu=None,
                   what="helium mass-spectrometer leak test (ASTM E499/E1603)",
                   basis="estimate: no public per-part price; labs quote per job"),
    "R-COLDFLOW": dict(unit="unit", out=(3000, 8000), byu=(500, 2000),
                       what="water cold-flow calibration of an injector or nozzle (flow coefficient per circuit, patternation)",
                       basis="estimate: no public price; bench time and instrumentation"),
    "R-RIG": dict(unit="campaign", out=(300000, 1400000), byu=None,
                  what="combustor rig campaign for a fuel nozzle (ignition, lean blowout, emissions, pattern factor)",
                  basis="NASA Glenn Advanced Subsonic Combustion Rig full-annular combustor campaign: $900,336, later $1,370,473 (SAA3-1675, 2020, https://www.nasa.gov/saa/domestic/32093_SAA3-1675.pdf; NASA list as of 2024-12-31); a sector rig costs less (low end, estimate)"),
    "R-STATIC": dict(unit="article", out=(3000, 15000), byu=(800, 4000),
                     what="static limit and ultimate load test of a small bracket, fixture included",
                     basis="estimate: fixture design and fabrication plus 1-2 frame-days ($350/day + $75/h staff at Georgia Tech MPCF, FY22)"),
    "R-REVIEW": dict(unit="package", out=(30000, 250000), byu=None,
                     what="engineering analysis, data package and review by the certifying authority (200-1,000 h at $150-250/h)",
                     basis="estimate: engineering hours"),
    "R-ROUGH": dict(unit="part", out=(200, 800), byu=(50, 200),
                    what="surface roughness (Ra, Sa) by stylus or focus-variation profilometry",
                    basis="estimate: 1-4 instrument hours at university rates (optical microscope $115/h at Univ. of Nevada, Reno)"),
    # ---- new rates for this wave ----
    "R-F2077-S": dict(unit="specimen", out=(400, 1200), byu=(100, 300),
                      what="static construct test of a spinal cage (ASTM F2077 axial compression, compression-shear or torsion; also expulsion and impaction), test blocks and report",
                      basis="estimate: 1-2 h of servohydraulic frame time plus setup and reporting per construct; anchors: frame rental $350/day + $75/h staff (Georgia Tech MPCF, FY22, as in R-HCF) and $107-297 per tensile test at university labs (R-TEN). Fixtures are priced in each row's fixed part. BYU: the 809 axial-torsional frame at internal rates (estimate)"),
    "R-F2077-D": dict(unit="specimen", out=(1500, 4000), byu=(300, 1000),
                      what="dynamic construct test of a spinal cage to 5,000,000 cycles or failure (ASTM F2077)",
                      basis="estimate: 5,000,000 cycles at 5-10 Hz take 6-12 frame-days per construct (runout from FDA's 2007 cage guidance); at $350/day + $75/h staff (Georgia Tech MPCF, FY22, as in R-HCF) frame time alone is about $2,100-4,200, and commercial spine labs run several stations at once (low end). BYU: frame time at internal rates (estimate)"),
    "R-SUBS": dict(unit="specimen", out=(300, 900), byu=(100, 300),
                   what="subsidence of a cage into polyurethane foam blocks under static axial compression (ASTM F2267, foam per ASTM F1839)",
                   basis="estimate: a static test as R-F2077-S plus a pair of foam blocks per construct; no public price found"),
    "R-WEAR": dict(unit="series", out=(3000, 10000), byu=None,
                   what="wear debris assessment of one dynamic test series: particle collection, count, size and shape (ASTM F1877)",
                   basis="estimate: filtration of the test fluid, SEM and particle sizing, report; no public price found"),
    "R-POROUS": dict(unit="sample", out=(500, 1500), byu=(150, 400),
                     what="porous structure characterization: stereology of volume fraction, mean intercept and pore size (ASTM F1854), strut thickness, with CT where available",
                     basis="estimate: 2-6 instrument hours per sample at university rates (SEM $175-235/h at Clemson EMF; optical microscope $115/h at Univ. of Nevada, Reno; both from R-MET's basis) plus sectioning. BYU: Keyence VHX-7000 and SEM at internal rates (estimate)"),
    "R-COATMECH": dict(unit="specimen", out=(300, 900), byu=(100, 300),
                       what="static shear (ASTM F1044) or tension (ASTM F1147) test of a porous layer bonded to its substrate",
                       basis="estimate: as R-TEN, with the bonded fixture; no public price found"),
    "R-CORR": dict(unit="specimen", out=(300, 900), byu=None,
                   what="cyclic potentiodynamic polarization (ASTM F2129) of an implant material or device",
                   basis="estimate: 2-4 h of potentiostat time plus preparation and report; no public price found"),
    "R-BIOCOMP": dict(unit="panel", out=(40000, 200000), byu=None,
                      what="biological evaluation of a permanent implant under ISO 10993-1: the endpoints the evaluation plan keeps (cytotoxicity, sensitization, irritation, systemic toxicity, genotoxicity, implantation), chemical characterization (ISO 10993-18) and toxicological risk assessment (ISO 10993-17)",
                      basis="NAMSA puts a full biocompatibility panel at $150,000-500,000 per device plus 3-18 months, and reports a risk-based evaluation plan that cut one program's testing by about $120,000 (NAMSA blog, 2025, https://namsa.com/resources/blog/biocompatibility-cost-strategic-bep-iso-1099312025/; a vendor estimate, read from a search engine's extract because the page shows automated readers a bot check); the cleared titanium devices here list a reduced battery (cytotoxicity, chemical analysis, sensitization, irritation, material characterization: K163579), the low end (estimate)"),
    "R-STERIL": dict(unit="program", out=(8000, 30000), byu=None,
                     what="sterilization validation for a device sold sterile (gamma by ISO 11137 VDmax or ethylene oxide by ISO 11135, SAL 1e-6) with bacterial endotoxin testing (USP <85>)",
                     basis="estimate: bioburden, dose or half-cycle runs and endotoxin on samples from 3 lots; no public price list found"),
    "R-STEAM": dict(unit="program", out=(5000, 20000), byu=None,
                    what="validation of the steam cycle the end user runs for a device sold non-sterile (ISO 17665-1, SAL 1e-6, biological-indicator overkill), as K163579 did",
                    basis="estimate: half-cycle runs with biological indicators in the worst-case tray; no public price found"),
    "R-PKG": dict(unit="program", out=(15000, 50000), byu=None,
                  what="sterile-barrier packaging validation (ISO 11607-1/-2: seal strength ASTM F88, dye penetration F1929, distribution simulation ASTM D4169) and accelerated-aging shelf life (ASTM F1980)",
                  basis="estimate: no public price found"),
    "R-MRI": dict(unit="program", out=(15000, 45000), byu=None,
                  what="MR safety of the worst-case configuration: displacement force (ASTM F2052), torque (F2213), RF heating (F2182), image artifact (F2119)",
                  basis="estimate: no public price found"),
    "R-CLEAN": dict(unit="program", out=(10000, 40000), byu=None,
                    what="cleaning validation for lattices and blind holes: residual powder and particulates, process residues (gravimetric, TOC), cytotoxicity of extracts (ASTM F3127, ISO 19227)",
                    basis="estimate: no public price found"),
    "R-PROCVAL": dict(unit="package", out=(20000, 80000), byu=None,
                      what="installation, operational and performance qualification (IQ/OQ/PQ) of an LPBF line under 21 CFR 820 and ISO 13485, with machine qualification and test builds",
                      basis="estimate: 100-400 engineering hours at $150-200/h plus two or three test builds (R-BUILD)"),
    "R-FDA": dict(unit="submission", out=(30000, 180000), byu=None,
                  what="510(k): FDA user fee plus writing the submission and answering FDA's questions",
                  basis="FDA's FY2027 510(k) user fee, $28,653 standard and $7,163 for a qualified small business (Federal Register 2026-15335, 30 July 2026); plus 150-600 h of regulatory and engineering writing at $150-250/h (estimate)"),
    "R-NQA1": dict(unit="program", out=(20000, 100000), byu=None,
                   what="nuclear quality records for experiment hardware: NQA-1 procurement controls, source inspection and records, or commercial-grade dedication of a printed part by the purchaser",
                   basis="estimate: 100-500 QA and engineering hours at $150-200/h"),
    "R-WELDQ": dict(unit="program", out=(3000, 15000), byu=None,
                    what="weld procedure qualification for small end-cap welds (electron beam or gas tungsten arc) with metallographic sections and leak checks",
                    basis="estimate: 4-10 test welds, sections and a short report"),
    "R-BURSTS": dict(unit="capsule", out=(500, 2000), byu=(50, 200),
                     what="hydrostatic burst (or proof) test of a small capsule with water at room temperature",
                     basis="ORNL burst-tested its printed capsules with distilled water at 20 C, a manual hydraulic pump rated to 10,000 psi and a logging digital gauge (ORNL/TM-2025/4179); at BYU a test is consumables and about an hour of labor once that equipment is bought (the equipment is the row's fixed part, estimate); an outside lab charges per test and fixture (estimate)"),
    "R-IRR": dict(unit="capsule", out=(20000, 150000), byu=None,
                  what="irradiation of one rabbit capsule for one HFIR cycle, with handling, shipping and the experiment's share of reactor services",
                  basis="estimate: no public per-capsule price found; NSUF awards provide reactor access at no cost to the user, and NSUF reactor-access awards averaged about $1.2 million each in FY2025 for whole experiments (nuclear field file, est.: $7.2 million over six awards, ANS, March 2026), and DOE's FY2026 CINR call offered up to 3 access-only awards worth about $6 million in all (DE-FOA-0003538)"),
    "R-PIE": dict(unit="capsule", out=(10000, 60000), byu=None,
                  what="post-irradiation examination of a capsule in a hot cell: visual, dimensions, leak check, opening and specimen retrieval",
                  basis="estimate: hot-cell time and staff; no public price found"),
    "R-AUTOCLAVE": dict(unit="campaign", out=(15000, 80000), byu=None,
                        what="corrosion coupons exposed in a recirculating autoclave in simulated PWR primary water for 1,000-3,000 h, weight change and metallography",
                        basis="estimate: autoclave time and water chemistry control; no public price found"),
    "R-IRRTEN": dict(unit="campaign", out=(300000, 1500000), byu=None,
                     what="irradiation of tensile specimens in a research reactor and tensile tests of about 50, irradiated and unirradiated, in a hot cell",
                     basis="estimate: no public price; NSUF reactor-access awards averaged about $1.2 million in FY2025 (nuclear field file, est.), DOE's FY2026 CINR call offered up to 3 access-only awards worth about $6 million in all (DE-FOA-0003538), and NSUF awards carry no cost to the user"),
    "R-FLOWLOOP": dict(unit="campaign", out=(100000, 600000), byu=None,
                       what="pressure drop (loss coefficient) of a full-size bottom nozzle in a hydraulic loop at PWR Reynolds numbers",
                       basis="estimate: no public price found; loop time, a full-size test assembly or mock-up and instrumentation"),
    "R-DEBRIS": dict(unit="campaign", out=(50000, 250000), byu=None,
                     what="debris capture efficiency of a bottom nozzle against standard debris sets (wires, chips) in a flow loop",
                     basis="estimate: no public price found"),
    "R-FIV": dict(unit="campaign", out=(100000, 500000), byu=None,
                  what="full-assembly flow endurance test: flow-induced vibration and fretting wear of fuel rods at the nozzle and grids",
                  basis="estimate: no public price found; weeks of loop time on a full-length assembly"),
    "R-GSI191": dict(unit="campaign", out=(100000, 500000), byu=None,
                     what="GSI-191 in-vessel downstream test: head loss from fibrous and particulate debris at the core inlet with the new nozzle",
                     basis="estimate: no public price found; scale from WCAP-17057-NP, where the PWROG's program took 46 fuel-assembly tests in one loop to set a fleet fiber limit, and a single new nozzle needs a few confirmatory tests against that limit"),
    "R-LUAFAB": dict(unit="nozzle", out=(17300, 71000), byu=None,
                     what="a lead-use nozzle: printing, heat treatment, machining, inspection and quality records",
                     basis="estimate, sized on the part as N1-T01 is: one 214 mm nozzle per build on the fuel vendor's EOS M 290, 70-140 machine hours at R-BUILD's $150-300/h plus $1,000-3,000 for powder, plate and removal ($11,500-45,000); heat treatment as part of a lot, and machining ($1,500-6,000, judgment); lead-use inspection: CT at R-CT-L ($3,000-12,000), penetrant, dimensions and a witness section ($300-2,000, as N1-T03); Appendix B records, 10-30 h at $100-200/h ($1,000-6,000). The rate was $8,000-30,000 before it was sized on the part, built on the nuclear field file's $4,000-13,000 per nozzle (est.); that figure is a nozzle's value (3-10 % of a PWR assembly's fabrication price at volume), not a cost from machine time, and one M 290 build costs more than it at service-bureau rates. An in-house machine hour costs less than R-BUILD's (estimate)"),
    "R-POOLSIDE": dict(unit="campaign", out=(100000, 500000), byu=None,
                       what="poolside inspection of lead use assemblies during a refueling outage (visual, dimensional, debris count), with the report",
                       basis="estimate: a vendor crew and equipment for several outage days; no public price found"),
    "R-RIG-ATM": dict(unit="campaign", out=(50000, 250000), byu=None,
                      what="atmospheric-pressure combustion rig campaign for one burner or injector: flashback margin, lean blowout, emissions, dynamics, wall temperatures",
                      basis="estimate: no public price found; weeks of rig time with optical and emissions diagnostics, below the high-pressure rig (R-RIG-HP)"),
    "R-RIG-HP": dict(unit="campaign", out=(300000, 1400000), byu=None,
                     what="high-pressure single-burner (or sector) combustion rig at engine pressure and preheat",
                     basis="NASA Glenn full-annular combustor campaign in the Advanced Subsonic Combustion Rig: $900,336 (SAA3-1675, 2020), later $1,370,473 (NASA's agreement list as of 2024-12-31, as PR 590's R-RIG cites it); a single-burner rig costs less (low end, estimate)"),
    "R-ENGINE-PART": dict(unit="campaign", out=(100000, 500000), byu=None,
                          what="the part's share of an engine validation run: instrumentation of the printed parts (thermocouples, thermal paint or thermo-crystals), installation and data reduction. The engine run itself is the OEM's and is not priced",
                          basis="estimate: no public price found"),
    "R-FIELD": dict(unit="engine set", out=(50000, 300000), byu=None,
                    what="field validation of a lead set in a customer engine: borescope inspections, removal and inspection, data review. Engine operation is the plant's and is not priced",
                    basis="estimate: no public price found"),
    "R-TMF": dict(unit="specimen", out=(3000, 10000), byu=None,
                  what="thermomechanical fatigue, strain controlled with temperature cycling (ASTM E2368)",
                  basis="estimate: above R-LCF, since TMF needs induction heating, cooling and weeks of frame time; no public price found"),
    "R-CREEP-MID": dict(unit="specimen", out=(3000, 20000), byu=None,
                        what="creep rupture test of 3,000-10,000 h (ASTM E139)",
                        basis="estimate: R-CREEP scaled with frame-months; Measurlabs lists creep and stress rupture (ISO 204, ASTM E139) from EUR 89 per sample plus a EUR 97 service fee per order, with 'pricing depends on the temperature, load, and test duration' (https://measurlabs.com/products/creep-and-stress-rupture-of-metals-by-iso-204-and-astm-e139/, read 2026-12-23)"),
    "R-CREEP-LONG": dict(unit="specimen", out=(8000, 45000), byu=None,
                         what="long-term creep rupture test of 10,000-30,000 h (14 to 42 months on a frame)",
                         basis="estimate: frame-months at a lever-arm creep frame; no public long-test price found"),
    "R-COAT": dict(unit="campaign", out=(10000, 50000), byu=None,
                   what="bond coat (MCrAlY) and thermal barrier coating on printed coupons, furnace cycle test and interdiffusion metallography",
                   basis="estimate: coating vendor lot charge plus furnace cycling; no public price found"),
    "R-AIRFLOW": dict(unit="part", out=(500, 3000), byu=(200, 800),
                      what="cooling-air (or water) flow test of a cooled part and hot-air thermography of its channels",
                      basis="estimate: bench time and instrumentation; no public price found"),
    "R-METROLOGY": dict(unit="part", out=(100, 500), byu=(25, 150),
                        what="dimensional check of a small part against its drawing or plan (calipers, optical scan or CMM) with a visual inspection",
                        basis="estimate: 0.25-2 h at $100-250/h outside or BYU student time"),
}

# ---------------------------------------------------------------------------------------------
# Sources (key -> title, url). Field files are pinned to the commits ANCHORS_NEXT.md links.
# ---------------------------------------------------------------------------------------------
F_ENE = "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/"
F_IMP = "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/"
F_NUC = "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/"
SOURCES = {
    # ---- this wave's plan and field files ----
    "ANCHORS-NEXT": ("reference-parts/cross-field/ANCHORS_NEXT.md (PR 630): the six anchor parts and the gaps the next wave must close", "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/91b692d0dceb76131b19117168876cff6c68d691/reference-parts/cross-field/ANCHORS_NEXT.md"),
    "ENE-ANCHORS": ("Energy field file, ANCHORS.md (PR 618): burner tips and cooled vanes, customers, qualification and fit with the lab", F_ENE + "ANCHORS.md"),
    "ENE-CATALOG": ("Energy field catalog.csv (PR 618): rows for the Siemens SGT-600/700/800 printed burner, SGT-800 vane 1, PSM GTOP7 row-1 vane (its alloy is not public), HYFLEXPOWER burner and the Stuttgart micro-injector", F_ENE + "catalog.csv"),
    "IMP-ANCHORS": ("Medical implants field file, ANCHORS.md (PR 600): interbody cages and patient-specific implants", F_IMP + "ANCHORS.md"),
    "NUC-ANCHORS": ("Nuclear fission field file, ANCHORS.md (PR 589): debris-filtering bottom nozzles and irradiation capsules", F_NUC + "ANCHORS.md"),
    "NUC-QUAL": ("Nuclear fission field file, qualification.md (PR 589): routes printed parts took into reactors, NRC AMT guidance, ASME code cases, irradiation data", F_NUC + "qualification.md"),
    "NUC-RABBIT": ("Nuclear fission field file, reconstruction of the ORNL LPBF 316H HFIR rabbit capsule (dimensions, masses, sources)", F_NUC + "ornl-lpbf-316h-hfir-rabbit-irradiation-capsule/RECONSTRUCTION.md"),
    "NUC-AMBN": ("Nuclear fission field file, grade C reconstruction of the Westinghouse AMBN (sources S1-S11): bounding box 214.0 x 214.0 x 70.0 mm (the 8.426 in envelope is stated; the height is an estimate, +-15 mm), 577.7 cm3, 4.7 kg in Alloy 718", F_NUC + "westinghouse-am-bottom-nozzle-ambn-farley/RECONSTRUCTION.md"),
    # ---- energy ----
    "STUTTGART-INJ": ("AM enabled injection systems for enhanced fuel flexibility, E3S Web of Conferences 663, 01012 (2025): 19 micro-tubes of 0.8/0.4 mm with 342 holes of 250 um, IN718 on a TruPrint 1000 (75 W, 1,000 mm/s, 20 um layers, 30 um spot), rig-tested on 80 % H2 / 20 % CH4 at an equivalence ratio of 0.55", "https://doi.org/10.1051/e3sconf/202566301012"),
    "SIEMENS-E3S-2025": ("Gas turbines performance improvement enabled by additive manufacturing, E3S Web of Conferences 663, 01011 (2025), Siemens Energy: printed burners let the SGT-600, -700 and -800 DLE combustors run on up to 75 vol % hydrogen; printed vanes field-validated in the SGT-700 (abstract)", "https://doi.org/10.1051/e3sconf/202566301011"),
    "SIEMENS-PR-2018": ("Siemens press release PR2018090304PSEN (19 Sept 2018): the first printed burner for an SGT-700 has run for one year at E.ON's Philippsthal combined-cycle plant, more than 8,000 h; the burners were printed in 2017 in Finspang, each burner head in one piece", "https://assets.new.siemens.com/siemens/assets/api/uuid:48d86c9e-7c86-40e2-802e-978e722defca/PR2018090304PSEN.pdf"),
    "SIEMENS-VANE": ("Development and validation under engine operation environment of additively manufactured hot turbine parts, ASME GT2023-103771: SGT-800 vane 1 on an EOS M400-4, quality checks by hot-air thermography, water flow test and metallurgical cut-up, full-load engine test with thermocouples and thermo-crystals, more than 20 % cooling-air saving", "https://doi.org/10.1115/gt2023-103771"),
    "PSM-ABD900": ("Options for improving performance of additively manufactured nickel-base superalloys for gas turbine applications, ASME GT2023-102648 (open copy: OSTI 1999065): PSM's GTOP7 package with printed row-1 vanes went into two Siemens SGT6-5000F units at Vistra's Ontelaunee Energy Center (+10 MW), and the vanes had run more than 25,000 h, close to the full 32,000 h planned run; the paper does not name the installed vanes' alloy; it tests ABD-900AM against an IN939-derivative AM alloy, finds that a super-solvus heat treatment tripled LPBF ABD-900AM creep-rupture life, and calls ABD-900AM a candidate for future hot-section components", "https://doi.org/10.1115/gt2023-102648"),
    "PSM-CCJ": ("Special Closed Sessions: PSM (Combined Cycle Journal): PSM redesigned the 501F first-stage vane for additive manufacturing, with 'its own proprietary powder alloy' and an improved coating, in its GTOP7 upgrade package", "https://www.ccj-online.com/ccj-65/special-closed-sessions-psm/"),
    "ASM-E2-VANE": ("Thread 2 (issue 637, PR 641), grade C reconstruction of the 501F-class row-1 vane from EPRI report 1011622: 166 mm span, 247 mm chord, bounding box 176.4 x 305.0 x 244.2 mm (axial x tangential x radial), 838.5 cm3 of metal, 6.9 kg at an estimated 8.2 g/cm3", "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/95775afb9b9c4d86c3dd5d40c7f387c3ce348623/assemblies/cross-field/vane/psm-gtop7-abd900-am-row1-vane/RECONSTRUCTION.md"),
    "EOS-M400-4": ("EOS M 400-4 system data sheet: build volume 400 x 400 x 400 mm, the height including the build platform; four 400 W Yb-fiber lasers", "https://www.eos.info/en-us/metal-solutions/metal-printers/data-sheets/sds-eos-m-400-4"),
    "EOS-IN718": ("EOS NickelAlloy IN718 material data sheet (status 01/2023): on the EOS M 290 at 40 um, a volume rate of 4.2 mm3/s (5.2 mm3/s with the 40 um HiPro set); on the EOS M 400-4 at 40 um (HiPro), 4 x 5.2 mm3/s; the volume rate is the build speed while exposing the skin area, and total build speed also depends on contours, supports, up- and downskin and recoating time", "https://eos.info/05-datasheet-images/Assets_MDS_Metal/EOS_NickelAlloy_IN718/Material_DataSheet_EOS_NickelAlloy_IN718_en.pdf"),
    "HYFLEX-CORDIS": ("Gas turbine runs with 100% green hydrogen: a world first (CORDIS, EU HYFLEXPOWER project)", "https://cordis.europa.eu/article/id/447634-gas-turbine-runs-with-100-green-hydrogen-a-world-first"),
    "HYFLEX-GTW": ("HYFLEXPOWER project demonstrates 100% hydrogen (Gas Turbine World, March 2024, reprinted by Siemens Energy): high-pressure single-burner rig at Ludwigsfelde, SGT-400 test engine at Lincoln, two engine tests on site", "https://assets.siemens-energy.com/dam/6852a745-ba3a-4d52-933d-b19400657d20/HYFLEXPOWER-Article-from-GTW-pdf_Original%20file.pdf"),
    "HYFLEX-SW": ("Siemens Energy digital thread case study (HYFLEXPOWER burner): about 1,000 simulated iterations before manufacturing, and 26 distinct burner designs within the project, with testing in combustion rigs (the case study does not say how many were built or tested)", "https://resources.sw.siemens.com/hu-HU/case-study-siemens-energy-digital-thread/"),
    "SIEMENS-JGPPS-2018": ("Streamlined frameworks for advancing metal based additive manufacturing technologies, Journal of the Global Power and Propulsion Society 2 (2018) (Siemens): AM material data generation 'may take anywhere from several months to multiple years' and costs 'several hundred thousand euros up to 1.5 million EUR'; AM cut the development time of new vane cooling concepts by more than 75 %", "https://doi.org/10.22261/jgpps.qjls4l"),
    "EPRI-ABD900-2024": ("Acceleration of material acceptance and industry adoption of an additively manufactured nickel-base superalloy, AM-EPRI 2024 proceedings (ASM International): a creep study of ABD-900AM with more than 67,000 h of creep data", "https://doi.org/10.31399/asm.cp.am-epri-2024p0074"),
    "UTAH-CREEP": ("Measuring creep in materials under extreme conditions (University of Utah, April 2025): a Psylotech micro test system for accelerated surrogate creep tests, -100 to 1,600 C", "https://attheu.utah.edu/science-technology/measuring-creep-in-materials-under-extreme-conditions/"),
    "ASTM-F3055": ("ASTM F3055-14a(2021), Standard Specification for Additive Manufacturing Nickel Alloy (UNS N07718) with Powder Bed Fusion: chemistry, heat-treated conditions, minimum tensile properties", "https://store.astm.org/f3055-14ar21.html"),
    "NASA-SAA-ASCR": ("NASA Glenn reimbursable Space Act Agreement SAA3-1675 (2020) with Honeywell: CLEEN-II full-annular combustor test in the Advanced Subsonic Combustion Rig, estimated cost $900,336 (PR 590 cites a later $1,370,473 from NASA's agreement list as of 2024-12-31)", "https://www.nasa.gov/saa/domestic/32093_SAA3-1675.pdf"),
    "ASTM-B637": ("ASTM B637, Standard Specification for Precipitation-Hardening and Cold Worked Nickel Alloy Bars, Forgings, and Forging Stock for Moderate or High Temperature Service (UNS N07718: cobalt 1.0 % max)", "https://store.astm.org/b0637-18.html"),
    # ---- medical ----
    "FDA-AM": ("FDA, Technical Considerations for Additive Manufactured Medical Devices, guidance (5 Dec 2017): device design, patient-matched design envelopes, build location and orientation, powder reuse, post-processing, cleaning, process validation, device testing", "https://www.fda.gov/media/97633/download"),
    "FDA-IBFD": ("FDA, Class II Special Controls Guidance Document: Intervertebral Body Fusion Device (12 Jun 2007): worst-case constructs, at least six samples per static and dynamic test, 5,000,000-cycle runout, at least two samples at the lowest load, F2077 and F2267, sterility SAL 1e-6", "https://www.fda.gov/medical-devices/guidance-documents-medical-devices-and-radiation-emitting-products/intervertebral-body-fusion-device-class-ii-special-controls-guidance-industry-and-fda-staff"),
    "FDA-K152304": ("FDA 510(k) K152304, Stryker Tritanium PL Cage (19 Nov 2015): product code MAX, 21 CFR 888.3080; laser rapid manufacturing of Ti-6Al-4V; F2077 static and dynamic compression, compression-shear and torsion, expulsion, F2267 subsidence, wear debris, impaction; porous surface per FDA's 1994 guidance, F1147, F1044, F1160, E8; corrosion per F2129", "https://www.accessdata.fda.gov/cdrh_docs/pdf15/K152304.pdf"),
    "FDA-K163579": ("FDA 510(k) K163579, KLS Martin Individual Patient Solutions (21 Nov 2017): product code JEY, 21 CFR 872.4760; laser-sintered Ti-6Al-4V or machined CP Ti; 1.0-3.0 mm plates; virtual fit check of every design iteration; ASTM F382 bending and bending fatigue against machined predicate plates; steam sterilization validation ISO 17665-1 (SAL 1e-6, BI overkill); ISO 10993 battery", "https://www.accessdata.fda.gov/cdrh_docs/pdf16/K163579.pdf"),
    "FDA-10993": ("FDA, Use of International Standard ISO 10993-1, Biological evaluation of medical devices - Part 1 (guidance, 2023)", "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/use-international-standard-iso-10993-1-biological-evaluation-medical-devices-part-1-evaluation-and"),
    "FDA-STERILITY": ("FDA, Submission and Review of Sterility Information in Premarket Notification (510(k)) Submissions for Devices Labeled as Sterile (guidance)", "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/submission-and-review-sterility-information-premarket-notification-510k-submissions-devices-labeled"),
    "FDA-MR": ("FDA, Testing and Labeling Medical Devices for Safety in the Magnetic Resonance (MR) Environment (guidance, 2023)", "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/testing-and-labeling-medical-devices-safety-magnetic-resonance-mr-environment"),
    "FDA-POROUS": ("FDA, Guidance Document for Testing Orthopedic Implants with Modified Metallic Surfaces Apposing Bone or Bone Cement (28 Apr 1994), cited in K152304 for the porous structure: static shear (F1044) and static tensile (F1147) strength of the surface-substrate interface above 20 MPa, shear fatigue out to at least 10^7 cycles, and an abrasion test on flat coupons at least 30 x 30 mm", "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/guidance-document-testing-orthopedic-implants-modified-metallic-surfaces-apposing-bone-or-bone"),
    "FDA-HDE": ("FDA, Humanitarian Device Exemption (HDE) Program (guidance, 2019)", "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/humanitarian-device-exemption-hde-program"),
    "FDA-H200001": ("FDA HDE database, H200001: Patient Specific Talus Spacer (2021)", "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfhde/hde.cfm?id=H200001"),
    "FDA-FEES": ("Medical Device User Fee Rates for Fiscal Year 2027 (Federal Register 2026-15335, 30 Jul 2026)", "https://www.federalregister.gov/documents/2026/07/30/2026-15335/medical-device-user-fee-rates-for-fiscal-year-2027"),
    "21CFR888.3080": ("21 CFR 888.3080, Intervertebral body fusion device (class II, special controls)", "https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-888/subpart-D/section-888.3080"),
    "21CFR872.4760": ("21 CFR 872.4760, Bone plate (class II)", "https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-872/subpart-E/section-872.4760"),
    "21CFR820": ("21 CFR Part 820, Quality Management System Regulation (incorporates ISO 13485:2016 by reference from 2 Feb 2026)", "https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-820"),
    "21CFR814H": ("21 CFR Part 814 Subpart H, Humanitarian Use Devices (HDE)", "https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-814/subpart-H"),
    "ASTM-F3001": ("ASTM F3001, Standard Specification for Additive Manufacturing Titanium-6 Aluminum-4 Vanadium ELI with Powder Bed Fusion (oxygen 0.13 wt % max)", "https://store.astm.org/standards/f3001"),
    "ASTM-F2077": ("ASTM F2077-24, Standard Test Methods for Intervertebral Body Fusion Devices (static and dynamic axial compression, compression-shear and torsion; runout 5,000,000 cycles)", "https://store.astm.org/f2077-24.html"),
    "ASTM-F382": ("ASTM F382-24, Standard Specification and Test Method for Metallic Bone Plates (four-point bending, bending fatigue)", "https://store.astm.org/f0382-24.html"),
    "ASTM-F3456": ("ASTM F3456, Standard Guide for Powder Reuse Schema in Powder Bed Fusion Processes for Medical Applications for Additive Manufacturing Feedstock", "https://store.astm.org/f3456-22.html"),
    "NIST-ADDLET-2021": ("Sintered powder oxidation variation as a function of build height for titanium alloy produced by electron beam powder-bed fusion, Additive Manufacturing Letters (2021, NIST): states F3001-14's 0.13 wt % oxygen maximum", "https://doi.org/10.1016/j.addlet.2021.100023"),
    "MED-METHODS": ("Medical device test methods named in the row: ASTM F1854, F1044, F1147, F1160, F2129, F1877, F1839, F2267, F2052, F2213, F2182, F2119, F1980, F88, F1929, F3127, D4169; ISO 10993-1/-5/-10/-11/-17/-18/-23, ISO 11135, 11137, 17665-1, 11607, 13314, 19227, 13485; USP <85>", "https://www.astm.org/committee-f04"),
    "FDA-QMSR": ("FDA, Quality Management System Regulation (QMSR): effective 2 Feb 2026, it amends 21 CFR 820 and incorporates ISO 13485:2016 by reference (ISO 13485 clause 7.5.1 asks for a record for each device or batch, which the old Quality System regulation called the device history record)", "https://www.fda.gov/medical-devices/postmarket-requirements-devices/quality-management-system-regulation-qmsr"),
    "FDA-MDUFA5": ("MDUFA V commitment letter (FDA, 2022): average 510(k) Total Time to Decision goals of 128 calendar days for FY2023 receipts, 124 for FY2024 and 112 for FY2025-FY2027", "https://www.fda.gov/media/158308/download"),
    "HARKIN-2020": ("Reuse of Grade 23 Ti6Al4V powder during the laser-based powder bed fusion process, Metals 10, 1700 (2020), open access: over nine recycle iterations, 'the oxygen content exceeded the 0.13% limit for the ELI grade after 8 recycles'", "https://doi.org/10.3390/met10121700"),
    "GIBBONS-2026": ("A longitudinal study of Ti-6Al-4V ELI powder reuse for laser powder bed fusion in a certified medical device manufacturing facility, Int. J. Adv. Manuf. Technol. 146, 4909-4923 (2026), open access (abstract): 175 reuse cycles with a top-up of virgin powder from the same lot after each build; oxygen rose 8.2 % in the powder and 25.1 % in the produced material, and all property means stayed within the material specification limits", "https://doi.org/10.1007/s00170-026-19064-8"),
    "QC-GATES-2019": ("Development of 18 quality control gates for additive manufacturing of error free patient-specific implants, Materials 12, 3110 (2019), open access: an integrated procedure built from three AM companies' practice and FDA's AM guidance; 18 go/no-go gates before, during or after the most sensitive steps, 56 % of them on-line inspections; contact CMM, 3D laser scanning and micro-CT for dimensions and defects", "https://doi.org/10.3390/ma12193110"),
    "HARKIN-2022": ("Powder reuse in laser-based powder bed fusion of Ti6Al4V: changes in mechanical properties during a powder top-up regime, Materials 15, 2238 (2022): powder oxygen rose from 0.099 to 0.126 wt % over a nine-cycle top-up regime and reached 0.130 wt % at cycle 8", "https://doi.org/10.3390/ma15062238"),
    "NAMSA-BIOCOMP": ("NAMSA, Biocompatibility at half the cost: how a strategic BEP and ISO 10993-1:2025 make it possible (2025): full panel $150,000-500,000 per device plus 3-18 months (vendor estimate; read from a search engine's extract, since the page shows automated readers a bot check)", "https://namsa.com/resources/blog/biocompatibility-cost-strategic-bep-iso-1099312025/"),
    # ---- nuclear ----
    "10CFR50-APPB": ("10 CFR Part 50 Appendix B, Quality Assurance Criteria for Nuclear Power Plants and Fuel Reprocessing Plants", "https://www.ecfr.gov/current/title-10/chapter-I/part-50/appendix-Appendix%20B%20to%20Part%2050"),
    "10CFR50.59": ("10 CFR 50.59, Changes, tests and experiments", "https://www.ecfr.gov/current/title-10/section-50.59"),
    "NRC-AMT": ("NRC, Advanced Manufacturing Technologies: action plan, LPBF technical letter report (ML20351A292) and draft guidelines (ML21074A040), 50.59 implementation (ML21155A043)", "https://www.nrc.gov/reactors/power/amts.html"),
    "WEC-ML20344A013": ("Westinghouse, AM Thimble Plugging Device / Advanced Debris Filtering Bottom Nozzle Implementation Process (NRC AMT workshop, Dec 2020, ADAMS ML20344A013): AM 316 and 718 specimens irradiated in the MIT reactor (2015-2017) and tensile-tested with unirradiated ones in Westinghouse's hot cell, about 50 per alloy at RT and 572 F, autoclave 2016-2018, three confirmatory builds, axial pull and lateral bending tests, dye penetrant, 50x microstructure, density, E8 bars, PIE plan, LTA plan of 4 to 8 with GSI-191", "https://www.nrc.gov/docs/ML2034/ML20344A013.pdf"),
    "WEC-ML23324A243": ("Westinghouse, Additive Manufacturing at Westinghouse (NRC AMT workshop, Oct 2023, ADAMS ML23324A243): 'Westinghouse owns one (1) EOS M 290 machine for printing in metal with access to additional machines at the same facility', build volume 250 x 250 x 325 mm, printing Alloy 718, 316L, 304, 17-4 PH and MS-1 (slide 5); thimble plugging device installed at Byron 1 in March 2020", "https://www.nrc.gov/docs/ML2332/ML23324A243.pdf"),
    "WEC-AMBN": ("Westinghouse, Additively Manufactured Bottom Nozzle (AMBN) flysheet v4 (2025): Alloy 718 in place of 304 stainless, debris resistance from 65 % to 96 % in small-debris tests, a dual mesh that filters particles up to 13 times smaller, pressure drop equal to existing bottom nozzles, 718 specimens irradiated at MIT's reactor, first LUAs spring 2024, 8 LUAs at two US utilities, PIE on 4 in fall 2025 and reinserted, 10 CFR 50.59, region-quantity reload readiness targeted for 2028", "https://westinghousenuclear.com/media/va3jxssb/ambn-flysheet_v4.pdf"),
    "VTT-2020": ("VTT-R-00184-20, literature review of impurities in nuclear fuel and structural materials (VTT, 2020): cobalt 4,694-10,000 ppm in the Inconel 718 its sources describe", "https://sarjaweb.vtt.fi/julkaisut/muut/2020/VTT-R-00184-20.pdf"),
    "EPRI-NP-2681": ("EPRI NP-2681, Evaluation of cobalt sources in Westinghouse-designed three- and four-loop plants (1982), Table B-5: fuel-assembly Inconel 718 spring sets and top and bottom grids specified at 0.10 wt % cobalt (actual 0.04 %); the 304 stainless top and bottom nozzles at 0.12 % (actual 0.09 %)", "https://www.osti.gov/biblio/6736593"),
    "ORNL-SPR-2021-2093": ("Fuel Assembly Reference Information for SNF Radiation Source Term Calculations, ORNL/SPR-2021/2093 (Sept 2021), section 6.1: the permissible cobalt levels in fuel-assembly hardware 'were not found in open literature'; cobalt 'is specified as 0.05% maximum for high Ni alloys for nuclear applications' (citing A.N.T. International's 2012 special topic report on high-strength nickel alloys for fuel assemblies); Inconel 718 holds 4,694-10,000 ppm (Table 63)", "https://doi.org/10.2172/1819561"),
    "NRC-LTA-2019": ("NRC, interpretation of Standard Technical Specification 4.2.1 on lead test assemblies (Federal Register 2019-14132, 3 Jul 2019): a limited number of lead test assemblies that have not completed representative testing may be irradiated in nonlimiting core regions", "https://www.govinfo.gov/content/pkg/FR-2019-07-03/html/2019-14132.htm"),
    "KAERI-1992": ("KAERI/TR-248/92, Debris filtering effectiveness and pressure drop tests of debris resistance-bottom end piece (Korea Atomic Energy Research Institute, 1992): a public example of the two loop tests a debris-filtering bottom nozzle gets", "https://www.osti.gov/etdeweb/biblio/10112997"),
    "KAERI-PLUTO-2006": ("Basic design of the performance test facility for fuel assembly hydraulics and vibrations analyses (PLUTO), Transactions of the Korean Nuclear Society Autumn Meeting, Gyeongju, Nov 2006 (KAERI): pressure loss, lift force, flow-induced vibration and long-term wear tests of PWR fuel assemblies; design 4 MPa and 250 C, operation up to 3 MPa, 210 C and 1,400 m3/h; one test section for two full-size assemblies and one for a single assembly; 'most leading nuclear fuel companies in the world have already constructed an out-of-pile test facility'", "https://www.kns.org/files/pre_paper/15/123%EC%8B%A0%EC%B0%BD%ED%99%98.pdf"),
    "KAERI-PLUTO-2014": ("Prospectus of fuel assembly damping test in flowing water at KAERI, Transactions of the Korean Nuclear Society Spring Meeting, Jeju, May 2014 (KAERI): PLUTO, a 1,400 m3/h hydraulic test facility, has run pressure drop, lift-off flow-rate, flow-induced vibration and endurance tests on PLUS7, ACE7, KSNP, HiPER16x16, HiPER17x17 and SMART fuel", "https://kns.org/files/pre_paper/31/227%EC%98%A4%EB%8F%99%EC%84%9D.pdf"),
    "KAERI-LOOP-2006": ("A design of PWR hydraulic test loop, Transactions of the Korean Nuclear Society Spring Meeting, Chuncheon, May 2006 (KAERI and Korea Nuclear Fuel): a full-scale loop of up to 500 m3/h at 3-30 bar and room temperature to 120 C; pressure drop of a 17x17 assembly measured at 60, 80 and 120 C, with 10 bar at 120 C to stay subcooled", "https://kns.org/files/pre_paper/16/374%EC%98%A4%EB%8F%99%EC%84%9D.pdf"),
    "WCAP-17057": ("WCAP-17057-NP Rev. 1, GSI-191 Fuel Assembly Test Report for PWROG (Westinghouse, Sept 2011, ADAMS ML11293A103; scanned, read by OCR): Westinghouse and AREVA ran the first head-loss tests in 2008-2009; Westinghouse ran its fuel-assembly tests in a loop at its Research and Technology Unit in Churchill, PA, on a full-area, partial-height assembly with various bottom nozzles and bottom grids; 46 tests set the fiber limit for plants with Westinghouse fuel; debris surrogates were silicon carbide, Nukon fiber, aluminum oxyhydroxide, cal-sil and Microtherm; a hot-leg break at maximum flow is the limiting case; all Westinghouse fuel filters then shared one debris-load acceptance criterion", "https://www.nrc.gov/docs/ML1129/ML11293A103.pdf"),
    "CEA-HERMES": ("CEA IRESNE (Cadarache), water-steam thermohydraulics and hydromechanics: 'qualification of PWR components on a full scale (control rods, assembly guides, fuel assemblies)' in the full-scale HERMES T and P loops, with vibration and wear studies", "https://www.cea.fr/energies/iresne/en/Pages/Our%20means%20of%20research/Water-steam%20thermohydraulics%20and%20hydromechanics.aspx"),
    "ORNL-TM-2021-2210": ("Digital platform informed certification of components derived from advanced manufacturing technologies, ORNL/TM-2021/2210 (Sept 2021): the TCR program, TVA and Framatome put four printed channel fasteners into Browns Ferry in April 2021 for three full cycles (six years), to come out in April 2027 for examination at ORNL; Westinghouse's printed thimble plugging device went into Byron Unit 1 in spring 2020", "https://doi.org/10.2172/1824955"),
    "KEPCO-NF-2018": ("Development of an evaluation method for nuclear fuel debris-filtering performance, Nuclear Engineering and Technology 50(5) 738-744 (2018), open access (KEPCO Nuclear Fuel and Chungnam National University): a closed loop with a full-array test assembly in a transparent housing over a transparent lower core structure, run at room temperature with only the flow rate matched; 51 debris groups of wire (1.0-2.5 mm diameter, 10-50 mm long), plate and ball (2.0-5.0 mm); at most 8 objects injected per run; runs repeated until each group's efficiency is within 5 % at 95 % confidence; vendors otherwise test with their own facilities and debris, which makes results hard to compare", "https://doi.org/10.1016/j.net.2018.03.011"),
    "NIST-CENSORING": ("NIST/SEMATECH e-Handbook of Statistical Methods, 8.1.3.1, Censoring: units still running at the end of a time-censored test are right-censored", "https://www.itl.nist.gov/div898/handbook/apr/section1/apr131.htm"),
    "IAEA-NF-T-2.5": ("IAEA Nuclear Energy Series NF-T-2.5, Review of Fuel Failures in Water Cooled Reactors (2006-2015) (2019), Table 3: shares of PWR fuel failures by mechanism, 1987-2015 (2011-2015: grid-to-rod fretting 57.9 %, debris 33.7 %, fabrication 8.4 % of failures with an identified mechanism)", "https://www-pub.iaea.org/MTCD/Publications/PDF/PUB1864_web.pdf"),
    "ORNL-TM-2025-4179": ("ORNL/TM-2025/4179, Additively Manufactured Pressure Limiting Irradiation Capsule for the High Flux Isotope Reactor (Sep 2025): burst tests at 20 C with water and a manual 10,000 psi pump; 48 full-length capsules; burst 5,270 +- 120 psi monolithic and 4,764 +- 36 psi welded; capsule yield about 6,250-6,500 psi; XCT on a ZEISS METROTOM 800; EB-welded caps; revised Experiment Authorization Bases Document under NQA-1; 20 capsule sets printed in 17 h", "https://www.osti.gov/biblio/3002136"),
    "ORNL-TM-2025-3953": ("ORNL/TM-2025/3953, Qualification of an Additively Manufactured Irradiation Capsule for the High Flux Isotope Reactor (Jul 2025): capsules R2-13 and R2-15 each irradiated for one 25-day HFIR cycle (about 1 dpa a cycle), R2-15 for a second; no deformation or containment breach; the irradiation fabrication file went to HFIR for approval with NQA-1 rigor", "https://www.osti.gov/biblio/2588255"),
    "ORNL-TM-2026-4484": ("ORNL/TM-2026/4484, AMMT Round Robin 316H HFIR Irradiation Test Matrix and Readiness for Insertion (Apr 2026): capsules assembled under procedure NFDS-PRO-04 (safety-critical dimensions inspected by qualified inspectors, electron-beam weld of one end, leak check, backfill and TIG weld in a glovebox, weld NDE, irradiation safety review against HFIR-approved calculations, review by HFIR quality assurance, safety and operations); 3 of 8 capsules failed the initial leak test and were rebuilt", "https://doi.org/10.2172/3362854"),
    "ANL-AMMT-028": ("ANL-AMMT-028, Draft ASME Code Case to qualify L-PBF 316H material for Section III, Division 5 applications (Sep 2026): data from 3 sites, 3 machine types and 5 powder lots (over 120 tension, 90 creep and 70 cyclic tests); service below 649 C and design life below 100,000 h; at least 15 tension tests per test temperature in process qualification and 15 at each of 2 temperatures in component qualification; 5 witness samples per production build (2 tension, 2 creep-fatigue, 1 chemistry); 'ASME typically requires 20,000 hour creep testing to justify a 100,000 hour design life'", "https://www.osti.gov/biblio/3729583"),
    "ORNL-TM-2018-897": ("ORNL/TM-2018/897, Destructive Testing of HFIR Irradiation Rabbit Capsules to Establish Containment Safety Limitations (2018): aluminum rabbits burst at 4,300-5,600 psi", "https://doi.org/10.2172/1479754"),
    "ORNL-NEWS-2025": ("3D-printed steel capsules endure nuclear reactor testing (ORNL, 18 Jul 2025): two printed 316H capsules through a month-long HFIR irradiation, removed fully intact; a photo shows 40 capsules printed on one square plate", "https://www.ornl.gov/news/3d-printed-steel-capsules-endure-nuclear-reactor-testing"),
    "ORNL-4WAYS": ("Four ways 3D-printing innovations are fueling the future of nuclear energy (ORNL, 23 Jul 2025): 316H capsules sealed and pressure tested to 6,000 psi before HFIR insertion", "https://www.ornl.gov/news/four-ways-3d-printing-innovations-are-fueling-future-nuclear-energy/"),
    "AMMT-ROADMAP": ("AMMT program roadmap, 2025 update (DOE-NE), p. 49: a printed 316H specimen capsule was designed, printed and qualified for insertion into HFIR, the first AM component to function as a safety-critical pressure boundary there", "https://doi.org/10.2172/3001694"),
    "ANL-AMMT-009": ("ANL-AMMT-009, qualification plan for LPBF 316H toward an ASME Section III Division 5 code case (2023)", "https://www.osti.gov/biblio/1997134"),
    "ISO-6303": ("ISO 6303:1981, Pressure vessel steels not included in ISO 2604, Parts 1 to 6: Derivation of long-time stress rupture properties, clause 4.5.4 and Table 2 (read in the publisher's public preview): tests from at least five casts; values beyond about three times the longest tests are \"extended time extrapolations\" (30,000 h tests for 100,000 h; 10,000 h for 30,000 h)", "https://www.iso.org/standard/12589.html"),
    "ATS-CS": ("Applied Technical Services (ATS), spinal implant testing: lists ASTM F2077, F1717 and F382 testing, and its Colorado Springs lab (formerly Empirical Technologies, merged into ATS after its 2022 purchase) holds ISO/IEC 17025:2017 accreditation A2LA 2142.01", "https://atslab.com/life-science-testing/spinal-implant-testing"),
    "ASME-III-5": ("ASME BPVC Section III, Division 5, High Temperature Reactors (a draft code case for LPBF 316H: solution annealed, below 649 C and 100,000 h; see NUC-QUAL)", "https://www.asme.org/codes-standards/find-codes-standards/bpvc-iii-5-bpvc-section-iii-rules-construction-nuclear-facility-components-division-5-high-temperature-reactors"),
    "NQA-1": ("ASME NQA-1, Quality Assurance Requirements for Nuclear Facility Applications", "https://www.asme.org/codes-standards/find-codes-standards/nqa-1-quality-assurance-requirements-nuclear-facility-applications"),
    "DOE-O-414.1": ("DOE O 414.1F, Quality Assurance (approved 5 Aug 2026; cancels 414.1E of 18 Dec 2024): each quality assurance program selects a national or international voluntary consensus standard as its basis (ORNL's capsule work followed ASME NQA-1)", "https://www.energy.gov/documents/doe-o-414-1-fquality-assurance2026-07-23pdf"),
    "NSUF": ("Nuclear Science User Facilities (INL), User access opportunities: foundations of irradiations (2026 slides): rapid turnaround experiments are irradiation-effects studies of limited scope on a small number of samples at no cost to the researcher, completed within 9 months of award (12 for a super RTE), with calls twice a year; CINR access-only awards (NSUF-2) are open to university, national laboratory or industry leads; NSUF does not pay salaries or other costs. Program site: nsuf.inl.gov", "https://nrds.inl.gov/dataset/d8790f41-cbdd-438a-89f1-5c2158bdfd45/resource/846661fa-0806-4917-8366-c27b809b78e2/download/nsuf-user-access-opportunities-foundations-of-irradiations-2026.pdf"),
    "HFIR": ("High Flux Isotope Reactor, ORNL: irradiation facilities, including the hydraulic tube (rabbit) facility", "https://neutrons.ornl.gov/hfir"),
    "NSUF-RTE-2026": ("NSUF, Rapid Turnaround Experiments (RTEs), NSUF Annual Program Review, May 11-13, 2026 (INL/MIS-26-92094): irradiation experiments that require ATR, MITR, TREAT or HFIR do not qualify as rapid turnaround experiments due to expense/duration", "https://nrds.inl.gov/dataset/2026_nsuf_annual_program_review"),
    "DOE-CINR-2026": ("DOE Idaho Operations Office, Fiscal Year 2026 Consolidated Innovative Nuclear Research NOFO, DE-FOA-0003538, Part 1: NSUF letter of intent due 5 Jan 2026, pre-application 28 Jan, full application 9 Jun; selections expected 30 Sep 2026 and awards 1 Feb 2027; NSUF Access Only (NSUF-2) awards open to university, national laboratory or industry leads, up to 3 awards and about $6 million of access value in FY2026, with no funds to the PI; NSUF-1 (university-led R&D with access) up to $1,000,000; projects with neutron irradiation and PIE may run up to seven years; results must be non-proprietary and published through OSTI", "https://simpler.grants.gov/opportunity/5ddbd197-91c8-456e-8474-151dd852b15a"),
    # ---- shared with the aerospace wave (PR 590) ----
    "MMPDS-01": ("MMPDS-01 (2003), ch. 9, Table 9.2.4 sampling requirements (public edition; current editions are yearly)", "https://everyspec.com/FAA/FAA-General/DOT-FAA-AR-MMPDS-01-JAN2003_24102/"),
    "MMPDS-VII": ("MMPDS Volume II (additive manufacturing) sampling for S-, D- and C-basis, MMPDS secretariat presentation to the NRC (2023, ML23324A253)", "https://www.nrc.gov/docs/ML2332/ML23324A253.pdf"),
    "CMH-17": ("CMH-17 Composite Materials Handbook, vol. 1 ch. 8 (B-basis sampling and equivalence), used as the analog for reduced metal AM sampling", "https://www.cmh17.org/"),
    "ASTM-E739": ("ASTM E739, Practice for Statistical Analysis of Linear or Linearized Stress-Life and Strain-Life Fatigue Data (replication guidance)", "https://www.astm.org/"),
    "AMS7032": ("SAE AMS7032, Machine qualification for fusion-based metal additive manufacturing", "https://www.sae.org/"),
    "ASTM-F42": ("ASTM F42 / ISO TC 261 specifications: F3055 (IN718 PBF), F3001 and F2924 (Ti-6Al-4V PBF), F3184 (316L PBF), F3301 (post-processing), ISO/ASTM 52902 (test artifacts), 52904 (practice for critical applications), 52907 (powder), 52941 (machine acceptance)", "https://www.astm.org/committee-f42"),
    "ASTM-METHODS": ("ASTM test methods named in the row (E8/E8M, E21, E466, E606, E2368, E139, E1409, E1447, E1019, E2371, B311, B212, B213, B527, B822, E1570, E1695, E165, E1417, E499, E1603, G142, G129, F1459)", "https://www.astm.org/"),
    "BYU-EQUIP": ("DAL characterization equipment: genesis-mission-proposal/flaime-genesis-proposal.tex, Appendices 2 and 3 (BYU 100 kip Landmark and 20 kip 809 axial-torsional frames, Instron SI-1D3 impact, microhardness, Microscopy Center SEM/EDS/EBSD, XRD, ICP-MS, metallography lab, Keyence VHX-7000, Recco, Lucifer, MTI vacuum and CM hydrogen furnaces; U of U Versa 620 CT and Aconity MIDI)", "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/main/genesis-mission-proposal/flaime-genesis-proposal.tex"),
    "RATES": ("Unit rates in qualification/cross-field/rates.csv (estimates, with their basis)", "qualification/cross-field/rates.csv"),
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


# Specimen-count conventions (README, "Specimen counts"), the same as PR 590's: A-basis 100 per orientation
# (MMPDS direct computation); B-basis 30 per orientation (the distribution-free T90/95 minimum of 29,
# rounded up, which is also the MMPDS S-basis count); reduced: the count for the route named in the row.
def strength_counts(orients, reduced_per=10):
    return 100 * orients, 30 * orients, reduced_per * orients


# Fatigue: ASTM E739 replication per S-N curve: reliability 24, design allowables 12, R&D 6.
def fatigue_counts(curves):
    return 24 * curves, 12 * curves, 6 * curves


OUT_LAB = "accredited outside lab (ISO/IEC 17025)"
BYU_FRAMES = "BYU 20 kip 809 axial-torsional or 100 kip Landmark servohydraulic frame"
BYU_MET = "BYU metallography lab, Keyence VHX-7000, microhardness; BYU Microscopy Center SEM/EDS/EBSD"
BYU_CHEM = "BYU Spectroscopic Facility ICP-MS (metallic elements, including Co); O/N/H and C/S outside"
BYU_FURN = "BYU Recco and Lucifer box furnaces (air, to 2,250 and 2,350 F) and MTI vacuum furnace (1,100 C)"
UOU_CT = "U of U EMSAL Zeiss Xradia Versa 620 (collaborator, coupon-scale CT)"
UOU_AM = "U of U Aconity MIDI (open-parameter LPBF, collaborator)"
FT1 = "BYU FT-1 desktop LPBF (AlSi10Mg first, 316L second; 11-15 mm build height)"
CREEP_LABS = "creep and stress-rupture lab (for example Westmoreland Mechanical Testing & Research, Element or Metcut Research; ORNL and NETL as research partners)"
MED_LAB = "medical device test lab (for example Nelson Labs, Salt Lake City; NAMSA; WuXi AppTec; Eurofins)"
SPINE_LAB = "ISO/IEC 17025 spine and orthopedic test lab (for example ATS Colorado Springs, formerly Empirical Technologies, A2LA certificate 2142.01; or Element)"
CM = "contract manufacturer with an ISO 13485 quality system (production LPBF line)"

# =============================================================================================
# E1-h2-burner: hydrogen-ready premix burner tips; stand-in: University of Stuttgart micro-tube injector
# (IN718, 19 micro-tubes of 0.8/0.4 mm with 342 holes of 250 um). No regulator approves a land-based
# turbine burner: the OEM's material specification and its rig and engine tests decide, with ASTM F3055
# as the public specification for printed IN718. Route planned here: an OEM point design with a
# B-basis-sized tensile set over 3 powder lots and 6 builds, design curves at temperature, atmospheric and
# high-pressure rig tests, the part's share of an engine validation and a lead set in a customer engine.
# Reduced route: equivalence to an existing printed-IN718 database (10 per orientation).
# =============================================================================================
P = "E1-h2-burner"
add(P, "E1-M01", "material", "test", "G1", "", "Powder lot acceptance, IN718 (UNS N07718): chemistry, O/N, size, flow and density (3 lots)",
    "ASTM F3055 (chemistry); ISO/ASTM 52907; ASTM B822, B213, B212, B527; ASTM E1019 (O/N)", 3, "powder lot",
    route="OEM material spec (3 lots)", rate="R-POWDER", days=(10, 30), where="BYU+outside",
    lab="BYU: SEM morphology, ICP-MS, SEM image size distribution; outside: O/N/H, laser-diffraction size, Hall flow",
    source="ASTM-F3055; ASTM-F42; ASTM-METHODS; MMPDS-01; BYU-EQUIP",
    notes="The lab's atomizer can make small IN718 lots for screening (energy field file); a production program buys lots from a qualified powder maker. Three lots follow the S-basis convention (MMPDS: 3 heats).")
add(P, "E1-P01", "process", "process", "G2", "", "Machine qualification on a production LPBF machine: calibration, artifact builds, OEM machine spec",
    "ISO/ASTM 52941; SAE AMS 7032; ISO/ASTM 52902 (artifacts)", 1, "machine", route="machine qualification",
    cost=(15000, 60000), method="estimate: calibration services and instruments, two artifact builds and their measurement (judgment, as PR 590's P1-P01)",
    days=(20, 60), where="outside", lab="production LPBF machine at the OEM or a qualified service bureau (FT-1 prints AlSi10Mg and 316L, not IN718)",
    source="ASTM-F42; AMS7032")
add(P, "E1-P02", "process", "test", "G2", "", "Fine-feature window: hole and micro-tube arrays (250 um holes, 0.4 mm bores, 0.8 mm tubes) printed over a parameter window; share open and to size by CT",
    "ISO/ASTM 52902 (test artifacts); ASTM E1570 (CT); OEM drawing tolerances", 3, "build", route="process development",
    cost=(3000, 30000), method="estimate: 3 artifact builds (an FT-1 316L geometry proxy at BYU cost, IN718 builds at R-BUILD) plus CT of 6 artifacts at R-CT-C",
    days=(20, 60), where="BYU+outside", lab=f"{FT1} as a geometry proxy; {UOU_AM} in IN718; {UOU_CT}", deps="E1-M01",
    source="STUTTGART-INJ; ANCHORS-NEXT; BYU-EQUIP; RATES",
    notes="The twin's geometry node (ANCHORS_NEXT.md): the share of the injector's 342 holes and 19 bores that print open and to size. Stuttgart printed it on a TruPrint 1000 with a 30 um spot and 20 um layers; whether FT-1's larger spot holds 250 um holes is the open question.")
nA, nB, nR = 20, 10, 3
add(P, "E1-P03", "process", "build", "G2", "", "Qualification builds: 6 build cycles over the 3 powder lots, parameters frozen",
    "ISO/ASTM 52904; ASTM F3055; OEM process spec", 6, "build", nA, nB, nR, "OEM point design (B-basis-sized)", rate="R-BUILD",
    days=(30, 90), where="outside", lab="production LPBF machine (OEM or service bureau)", deps="E1-P01; E1-P02",
    source="ASTM-F42; ASTM-F3055; MMPDS-VII",
    notes="A column: 20 build cycles (MMPDS Volume II C-basis); B column: 10 (D-basis); reduced: 3 (S-basis).")
add(P, "E1-P04", "process", "process", "G2", "", "Heat treatment of each build: stress relief, HIP, solution and two-step age (an ASTM F3055 heat-treated condition)",
    "ASTM F3055; ASTM F3301", 6, "furnace or HIP run", route="OEM point design", rate="R-HIP", days=(20, 50),
    where="outside", lab="HIP and vacuum heat-treat vendor", deps="E1-P03", source="ASTM-F3055; ASTM-F42",
    notes="The heat-treated condition the OEM names sets the creep and LCF data. The 250 um holes and 0.4 mm bores must stay open through HIP.")
add(P, "E1-P05", "process", "process", "G2", "", "Powder removal and cleaning of the micro-tubes and holes; CT and flow acceptance criteria set",
    "OEM cleanliness spec; ASTM E1570", 6, "coupon", route="process qualification", cost=(4000, 20000),
    method="estimate: cleaning trials (ultrasonic, flushing, abrasive flow) on 6 injector coupons plus CT and flow checks (judgment)",
    days=(15, 45), where="BYU+outside", lab=f"BYU flow bench; {UOU_CT}; finishing vendor", deps="E1-P02",
    source="STUTTGART-INJ; BYU-EQUIP")
nA, nB, nR = strength_counts(2)
add(P, "E1-M02", "material", "test", "G3", "", "Room-temperature tensile, XY and Z, against ASTM F3055 minimums (30 per orientation over 3 lots and 6 builds)",
    "ASTM E8/E8M; ASTM F3055; MMPDS ch. 9 (B-basis sizing)", 60, "specimen", nA, nB, 20, "OEM point design (B-basis-sized)",
    rate="R-TEN", days=(20, 45), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB} for record data", deps="E1-P04",
    source="ASTM-F3055; MMPDS-01; BYU-EQUIP",
    notes="No regulator sets the count for a land-based turbine part; the OEM's material spec does. Reduced: equivalence to an existing printed-IN718 database, 10 per orientation (CMH-17 style).")
add(P, "E1-M03", "material", "test", "G3", "", "Elevated-temperature tensile at the tip's metal temperature (from the rig, E1-T05), XY and Z",
    "ASTM E21", 20, "specimen", 20, 20, 6, "indirect (ratio to RT)", rate="R-TEN-ET", days=(25, 50), where="outside",
    lab="outside lab (BYU's frames have no furnace)", deps="E1-P04", source="ASTM-METHODS; MMPDS-01")
nA, nB, nR = fatigue_counts(2)
add(P, "E1-M04", "material", "test", "G3", "", "Low-cycle fatigue at temperature (start-stop thermal strain of the tip), strain controlled, XY and Z",
    "ASTM E606; ASTM E739", 24, "specimen", nA, nB, nR, "design curves (E739 design level)", rate="R-LCF", days=(40, 100),
    where="outside", lab=OUT_LAB, deps="E1-P04", source="ASTM-E739; ASTM-METHODS")
add(P, "E1-M05", "material", "test", "G3", "", "High-cycle fatigue with the as-built surface (combustion dynamics), RT and at temperature",
    "ASTM E466; ASTM E739", 24, "specimen", nA, nB, nR, "design curves (E739 design level)", rate="R-HCF", days=(45, 120),
    where="BYU+outside", lab=f"{BYU_FRAMES} at RT; {OUT_LAB} at temperature", deps="E1-P04", source="ASTM-E739; BYU-EQUIP",
    notes="The micro-tubes cannot be machined inside, so the as-built curve governs.")
add(P, "E1-M06", "material", "test", "G3", "", "Creep rupture at the tip's temperature: 3 stress levels x 2 orientations x 2, to about 1,000-3,000 h",
    "ASTM E139", 12, "specimen", route="design curves", rate="R-CREEP", days=(60, 150), where="outside", lab=CREEP_LABS,
    deps="E1-P04", source="ASTM-METHODS")
add(P, "E1-M07", "material", "test", "G3", "", "Cyclic oxidation at 900 and 1,000 C, as-built and machined surfaces (the field file's twin campaign)",
    "ASTM G54 / ISO 21608 practice; OEM oxidation spec", 12, "coupon", route="screening", cost=(2000, 24000),
    method="estimate: 12 coupons at BYU furnace cost ($100-300 each, judgment) to outside rates (R-OX, $500-2,000)",
    days=(45, 90), where="BYU+outside", lab=f"{BYU_FURN}; outside lab for the record", deps="E1-P04",
    source="ENE-ANCHORS; BYU-EQUIP; RATES",
    notes="Screens IN718 against candidate alloys with more oxidation margin, which hydrogen's hotter flame near the wall needs (energy field file).")
add(P, "E1-M08", "material", "test", "G3", "", "Hydrogen compatibility of printed IN718 on the fuel side: notched or slow-strain-rate tensile in high-pressure hydrogen, printed and wrought",
    "ASTM G142; ASTM G129; ASTM F1459", 8, "specimen", route="screening against wrought", rate="R-HEE", days=(45, 120),
    where="outside", lab="high-pressure hydrogen test lab (for example Sandia National Laboratories, NIST Boulder or a commercial lab)",
    deps="E1-P04", source="ASTM-METHODS", notes="4 printed + 4 wrought controls; the fuel circuit sees hydrogen near ambient temperature.")
add(P, "E1-M09", "material", "test", "G3", "", "Chemistry of printed material, O/N pickup (1 per build)", "ASTM F3055 limits; ASTM E1019; ICP",
    6, "sample", route="spec acceptance", rate="R-CHEM", days=(10, 25), where="BYU+outside", lab=BYU_CHEM, deps="E1-P04",
    source="ASTM-F3055; BYU-EQUIP")
add(P, "E1-M10", "material", "test", "G3", "", "Density, porosity and microstructure (2 per build)", "ASTM B311; ASTM E1245; ASTM E112",
    12, "specimen", route="process control", rate="R-MET", days=(10, 25), where="BYU", lab=BYU_MET, deps="E1-P04",
    source="ASTM-METHODS; BYU-EQUIP")
add(P, "E1-T01", "part", "build", "G4", "", "Build the qualification articles: 3 injectors (burner tips) and 1 for cut-up", "OEM process spec",
    1, "build", route="qualification articles", rate="R-BUILD", fixed=(2000, 10000), days=(20, 45), where="outside",
    lab="production LPBF machine; heat treatment and machining vendors", deps="E1-P04; E1-P05; E1-M02",
    source="ASTM-F3055", method="the fixed part is heat treatment and machining of the 4 articles")
add(P, "E1-T02", "part", "inspection", "G4", 1, "CT and dimensional inspection of every article: all 342 holes and 19 bores open and to size, trapped powder, wall thickness",
    "ASTM E1570; ASTM E1695; OEM drawing", 4, "part", route="every article", rate="R-CT-P", fixed=(1000, 4000), days=(7, 21),
    where="outside", lab=f"industrial CT lab; {UOU_CT} for the 6 mm tip", deps="E1-T01", source="STUTTGART-INJ; ASTM-METHODS")
add(P, "E1-T03", "part", "test", "G4", 2, "Proof and helium leak test of the fuel circuit", "OEM pressure-test spec; ASTM E499",
    4, "unit", route="every article", cost=(6000, 26000), method="estimate: 4 units x R-PROOF ($1,000-4,000) + R-LEAK ($500-2,500)",
    days=(7, 21), where="outside", lab="pressure and leak test lab", deps="E1-T02", source="ASTM-METHODS; RATES")
add(P, "E1-T04", "part", "test", "G4", 3, "Flow calibration of each circuit: effective area and hole-to-hole uniformity (water or air)",
    "OEM flow spec", 4, "unit", route="every article", rate="R-COLDFLOW", days=(5, 20), where="BYU+outside",
    lab="flow bench (BYU for development; OEM or outside lab for the record)", deps="E1-T03", source="STUTTGART-INJ")
add(P, "E1-T09", "part", "inspection", "G4", 4, "Cut-up of one article: metallography of holes, tube walls and joints; density",
    "ASTM E3; ASTM E1245", 6, "specimen", route="pre-production article", rate="R-MET", days=(5, 15), where="BYU", lab=BYU_MET,
    deps="E1-T02", source="BYU-EQUIP")
add(P, "E1-T05", "part", "test", "G4", 5, "Atmospheric combustion rig: flashback margin from natural gas to 100 % hydrogen, lean blowout, NOx and CO, dynamics, tip metal temperature",
    "OEM rig-test spec", 1, "campaign", route="rig qualification", rate="R-RIG-ATM", days=(30, 90), where="outside",
    lab="university or research combustion rig (for example University of Stuttgart, DLR, Georgia Tech, Purdue Zucrow, UC Irvine)",
    deps="E1-T04", source="STUTTGART-INJ; HYFLEX-SW",
    notes="Stuttgart ran the micro-injector on 80 % H2 / 20 % CH4 at an equivalence ratio of 0.55 (2025). HYFLEXPOWER went through about 1,000 simulated iterations and 26 distinct burner designs before its rig and engine tests.")
add(P, "E1-T06", "part", "test", "G4", 6, "High-pressure single-burner rig at engine pressure and preheat, hydrogen blends to 100 %",
    "OEM rig-test spec", 1, "campaign", route="rig qualification", rate="R-RIG-HP", days=(60, 180), where="outside",
    lab="OEM or research high-pressure rig (Siemens Energy ran HYFLEXPOWER's at Ludwigsfelde; DLR, NETL, Purdue Zucrow)",
    deps="E1-T05", source="HYFLEX-GTW; NASA-SAA-ASCR")
add(P, "E1-T07", "part", "inspection", "G4", 7, "Post-rig inspection: CT, dimensional and metallography of the hot tip (oxidation, cracks, hole erosion)",
    "ASTM E1570; ASTM E3", 2, "part", route="after the rigs", cost=(1500, 12000),
    method="estimate: 2 parts x R-CT-P ($300-4,000) + 2 cut-ups at R-MET ($250-600 per section, 2-4 sections)",
    days=(10, 30), where="BYU+outside", lab=f"industrial CT lab; {BYU_MET}", deps="E1-T06", source="ASTM-METHODS; RATES")
add(P, "E1-T08", "part", "test", "G5", 8, "Engine validation: printed burners in an OEM test engine or a site engine on hydrogen blends (the part's instrumentation and data only)",
    "OEM engine-test spec", 1, "campaign", route="engine validation", rate="R-ENGINE-PART", days=(30, 120), where="outside",
    lab="OEM test bed (HYFLEXPOWER: an SGT-400 test engine at Lincoln, then two engine tests on site)", deps="E1-T07",
    source="HYFLEX-GTW", notes="The engine run itself is the OEM's program and is not priced (README, Engine and field tests).")
add(P, "E1-T10", "part", "test", "G5", 9, "Field validation: lead burner set in a customer engine; borescope at intervals and removal inspection after about 8,000 equivalent operating hours",
    "OEM field-validation plan", 1, "engine set", route="lead-set field validation", rate="R-FIELD", days=(365, 730), where="outside",
    lab="OEM and plant owner", deps="E1-T08", source="SIEMENS-PR-2018; SIEMENS-E3S-2025",
    notes="Siemens ran its printed SGT-700 burners at E.ON's Philippsthal plant for more than 8,000 h in their first year (Siemens, September 2018). Days: 8,000-16,000 h at about 8,000 h a year of baseload (estimate).")
add(P, "E1-T11", "part", "review", "G5", "", "OEM release: design and material spec sign-off, quality plan, first article inspection, hydrogen-blend rating",
    "OEM engineering release", 1, "package", route="release", rate="R-REVIEW", days=(30, 90), where="outside",
    lab="OEM engineering", deps="E1-T10; E1-M03; E1-M04; E1-M05; E1-M06; E1-M07; E1-M08; E1-M09; E1-M10", source="ENE-ANCHORS")

# =============================================================================================
# I1-interbody-cage: porous titanium interbody fusion cage; stand-in: Stryker Tritanium PL (LPBF
# Ti-6Al-4V, 510(k) K152304, product code MAX, 21 CFR 888.3080, class II with special controls).
# Route: a 510(k) to a printed predicate, following FDA's 2007 cage guidance (worst-case construct, at
# least 6 samples per static and dynamic test, 5,000,000-cycle runout) and FDA's 2017 AM guidance, with
# the material, porous-structure and corrosion tests K152304 lists, ISO 10993, sterility and MR safety.
# =============================================================================================
P = "I1-interbody-cage"
add(P, "I1-M01", "material", "test", "G1", "", "Powder lot acceptance, Ti-6Al-4V ELI: chemistry with oxygen at most 0.13 wt %, N, H, size and flow (3 lots)",
    "ASTM F3001 (chemistry); ISO/ASTM 52907; ASTM E1409 (O/N), E1447 (H); ASTM B822, B213, B212", 3, "powder lot",
    route="spec acceptance", rate="R-POWDER", days=(10, 30), where="BYU+outside",
    lab="BYU: SEM morphology, ICP-MS, SEM image size distribution; outside: O/N/H, laser-diffraction size, Hall flow",
    source="ASTM-F3001; NIST-ADDLET-2021; ASTM-F42; ASTM-METHODS; BYU-EQUIP",
    notes="The implants file says titanium atomizing at BYU is to be confirmed, so I1 and I3 start on commercial ELI powder (ANCHORS_NEXT.md).")
add(P, "I1-P01", "process", "process", "G2", "", "Process validation of the LPBF line (IQ/OQ/PQ) with machine qualification",
    "21 CFR 820; ISO 13485:2016 7.5.6; ISO/ASTM 52941; FDA AM guidance", 1, "package", route="process validation",
    rate="R-PROCVAL", days=(30, 90), where="outside", lab=CM, deps="I1-M01", source="21CFR820; FDA-AM; ASTM-F42")
add(P, "I1-P02", "process", "test", "G2", "", "Build-volume and orientation mapping: tensile and density coupons at 9 plate positions in 3 orientations, to find the worst case",
    "FDA AM guidance (build location and orientation); ASTM E8/E8M; ASTM B311", 27, "specimen", route="worst-case mapping",
    rate="R-TEN", days=(20, 45), where="BYU+outside", lab=f"{CM} prints; {BYU_FRAMES} tests", deps="I1-P01",
    source="FDA-AM; BYU-EQUIP")
add(P, "I1-P03", "process", "test", "G2", "", "Powder reuse limit: O, N and H of the powder after each reuse cycle (virgin plus 10 cycles, 3 samples each), with the limit set below ASTM F3001's 0.13 wt % oxygen",
    "ASTM F3001; ASTM F3456 (powder reuse schema for medical PBF); ASTM E1409, E1447; FDA AM guidance (powder reuse)", 33, "sample",
    route="powder reuse limit", cost=(4950, 14850),
    method="estimate: 33 inert-gas-fusion analyses at $150-450 each (Texas A&M MCF analyzer and staff hours, as in R-CHEM's basis); BYU adds size and SEM of the reused powder",
    days=(60, 150), where="BYU+outside", lab=f"outside O/N/H lab; {BYU_MET} for powder size and shape", deps="I1-P01",
    source="ASTM-F3001; ASTM-F3456; NIST-ADDLET-2021; HARKIN-2020; HARKIN-2022; GIBBONS-2026; FDA-AM; RATES",
    notes="ANCHORS_NEXT.md asks the twin to track oxygen pickup with reuse against F3001's 0.13 wt %. Two published LPBF regimes passed 0.13 wt % at about cycle 8 (Metals, 2020; Materials, 2022, where a top-up regime went from 0.099 to 0.126 wt % over nine cycles and touched 0.130 at cycle 8). A certified medical-device maker that topped up from the same powder lot after every build stayed within specification for 175 reuses (IJAMT, 2026). The limit therefore depends on the reuse schema, which this study fixes and ASTM F3456 describes to FDA. The days run with the build campaign, since each reuse cycle is a build.")
add(P, "I1-P04", "process", "process", "G2", "", "Heat treatment (stress relief or HIP) and surface treatment of the lattice; alpha-case check",
    "ASTM F3001; ASTM F3301", 3, "furnace or HIP run", route="process validation", rate="R-HIP", days=(15, 45), where="BYU+outside",
    lab=f"{BYU_FURN} for development; HIP vendor for the record", deps="I1-P02", source="ASTM-F3001; ASTM-F42; BYU-EQUIP")
add(P, "I1-P05", "process", "test", "G2", "", "Powder removal and cleaning validation of the lattice: residual powder and particulates, process residues, cytotoxicity of extracts",
    "FDA AM guidance (cleaning); ASTM F3127; ISO 19227", 1, "program", route="cleaning validation", rate="R-CLEAN",
    days=(30, 75), where="outside", lab=MED_LAB, deps="I1-P04", source="FDA-AM; MED-METHODS")
nA, nB, nR = strength_counts(3, 5)
add(P, "I1-M02", "material", "test", "G3", "", "Room-temperature tensile of printed Ti-6Al-4V ELI, XY, Z and 45 deg, against ASTM F3001 minimums",
    "ASTM E8/E8M; ASTM F3001", 30, "specimen", nA, nB, nR, "point design (K152304 ran E8)", rate="R-TEN", days=(20, 45),
    where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB} for the submission", deps="I1-P04",
    source="ASTM-F3001; FDA-K152304; MMPDS-01; BYU-EQUIP")
nA, nB, nR = fatigue_counts(2)
add(P, "I1-M03", "material", "test", "G3", "", "Axial high-cycle fatigue of the solid alloy, machined and as-built, worst orientation (2 curves)",
    "ASTM E466; ASTM E739", 24, "specimen", nA, nB, nR, "design curves (E739 design level)", rate="R-HCF", days=(45, 120),
    where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="I1-P04", source="ASTM-E739; FDA-AM; BYU-EQUIP")
add(P, "I1-M04", "material", "test", "G3", "", "Porous structure characterization: porosity, pore size, strut thickness, mean intercept (stereology and CT)",
    "ASTM F1854; FDA 1994 porous-surface guidance", 6, "sample", route="porous characterization", rate="R-POROUS", days=(15, 40),
    where="BYU", lab=f"{BYU_MET}; {UOU_CT}", deps="I1-P04", source="FDA-POROUS; FDA-K152304; MED-METHODS; IMP-ANCHORS",
    notes="The cage lattices in the catalog have 0.16-0.37 mm struts and 0.30-0.65 mm pores (implants field file).")
add(P, "I1-M05", "material", "test", "G3", "", "Porous structure mechanics: static shear (F1044) and tension (F1147) of the porous structure, shear fatigue (F1160), abrasion",
    "ASTM F1044; ASTM F1147; ASTM F1160; FDA 1994 porous-surface guidance (abrasion)", 19, "specimen", route="porous characterization", cost=(2200, 23700),
    method="estimate: 13 static and abrasion coupons at R-COATMECH ($100-900) + 6 fatigue at R-HCF ($150-2,000)", days=(30, 75), where="BYU+outside",
    lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="I1-P04", source="FDA-K152304; FDA-POROUS; MED-METHODS; RATES",
    notes="5 shear + 5 tension + 6 fatigue + 3 abrasion coupons (counts are judgment). FDA's 1994 guidance asks for interface shear and tensile strength above 20 MPa, shear fatigue out to at least 10^7 cycles, and an abrasion test on flat coupons at least 30 x 30 mm.")
add(P, "I1-M06", "material", "test", "G3", "", "Lattice coupons: static compression and compression fatigue against strut size (the twin's strut-size node)",
    "ISO 13314; ASTM E466 (by analogy)", 17, "specimen", route="screening", rate="R-HCF", days=(30, 90), where="BYU+outside",
    lab=f"{BYU_FRAMES}", deps="I1-P04", source="MED-METHODS; ANCHORS-NEXT; BYU-EQUIP",
    notes="5 static + 12 fatigue. The cage struts (0.16-0.37 mm) are below FT-1's estimated 0.4 mm limit, so the coupons come from the production machine or a finer-spot partner machine (ANCHORS_NEXT.md).")
add(P, "I1-M07", "material", "test", "G3", "", "Corrosion: cyclic potentiodynamic polarization of printed lattice and solid, with wrought controls",
    "ASTM F2129", 6, "specimen", route="as K152304", rate="R-CORR", days=(15, 40), where="outside", lab=MED_LAB, deps="I1-P04",
    source="FDA-K152304; MED-METHODS")
add(P, "I1-M08", "material", "test", "G3", "", "Chemistry of printed parts (O, N, H, C, Fe), 1 per build", "ASTM F3001 limits; ASTM E1409, E1447",
    3, "sample", route="spec acceptance", rate="R-CHEM", days=(10, 25), where="BYU+outside", lab=BYU_CHEM, deps="I1-P04",
    source="ASTM-F3001; BYU-EQUIP")
add(P, "I1-M09", "material", "test", "G3", "", "Density, microstructure and alpha case (2 per build)", "ASTM B311; ASTM E3; ASTM E112",
    6, "specimen", route="process control", rate="R-MET", days=(10, 25), where="BYU", lab=BYU_MET, deps="I1-P04", source="BYU-EQUIP")
add(P, "I1-T01", "part", "build", "G4", "", "Build the worst-case test cages (about 60 devices over 3 builds), then heat treat, finish, clean and sterilize them",
    "FDA 2007 cage guidance (worst-case construct); FDA AM guidance", 3, "build", route="test devices", rate="R-BUILD",
    fixed=(3000, 12000), days=(20, 50), where="outside", lab=CM, deps="I1-P03; I1-P05; I1-M02", source="FDA-IBFD; FDA-AM",
    method="the fixed part is heat treatment, finishing, cleaning and sterilization of the test devices")
add(P, "I1-T02", "part", "inspection", "G4", 1, "CT and dimensional inspection of the test cages: residual powder, strut size, lattice defects",
    "ASTM E1570; FDA AM guidance", 10, "part", route="sample of devices", rate="R-CT-C", days=(7, 21), where="outside", lab=UOU_CT,
    deps="I1-T01", source="FDA-AM; ASTM-METHODS")
for i, (rid, seq, name) in enumerate([("I1-T03", 2, "Static axial compression"), ("I1-T04", 3, "Static compression-shear"),
                                       ("I1-T05", 4, "Static torsion")]):
    add(P, rid, "part", "test", "G4", seq, f"{name} of the worst-case construct (ASTM F2077)", "ASTM F2077; FDA 2007 cage guidance",
        6, "specimen", route="510(k) (FDA: at least 6 per test)", rate="R-F2077-S", fixed=(2000, 6000), days=(10, 30),
        where="BYU+outside", lab=f"{BYU_FRAMES} for development; {SPINE_LAB} for the submission", deps="I1-T02",
        source="FDA-IBFD; ASTM-F2077; FDA-K152304; BYU-EQUIP; ATS-CS",
        notes="FDA: at least six samples of the worst-case construct per static test. BYU's 809 frame applies axial load and torsion; compression-shear needs a 45 deg fixture.")
for rid, seq, name, dep in [("I1-T06", 5, "Dynamic axial compression", "I1-T03"), ("I1-T07", 6, "Dynamic compression-shear", "I1-T04"),
                            ("I1-T08", 7, "Dynamic torsion", "I1-T05")]:
    add(P, rid, "part", "test", "G4", seq, f"{name} to 5,000,000 cycles: load-cycles curve with at least two at the runout load (ASTM F2077)",
        "ASTM F2077; FDA 2007 cage guidance", 8, "specimen", route="510(k) (FDA: at least 6, 2 at the lowest load)", rate="R-F2077-D",
        days=(45, 120), where="BYU+outside", lab=f"{BYU_FRAMES} for development; {SPINE_LAB} for the submission", deps=dep,
        source="FDA-IBFD; ASTM-F2077; FDA-K152304; BYU-EQUIP; ATS-CS",
        notes="The static result sets the load levels. Fluid from the test feeds the wear debris assessment (I1-T12). FDA asks for at least six worst-case constructs for the semi-log load-cycles plot and at least two at the lowest load; 8 adds a spare construct at each end (judgment).")
add(P, "I1-T09", "part", "test", "G4", 8, "Subsidence into polyurethane foam blocks (ASTM F2267)", "ASTM F2267; ASTM F1839",
    6, "specimen", route="510(k)", rate="R-SUBS", days=(10, 30), where="BYU+outside", lab=f"{BYU_FRAMES}; {SPINE_LAB}",
    deps="I1-T02", source="FDA-IBFD; FDA-K152304; MED-METHODS; ATS-CS")
add(P, "I1-T10", "part", "test", "G4", 9, "Expulsion (push-out) of the cage from foam blocks", "ASTM F04.25.02.02 draft method (as K152304)",
    6, "specimen", route="510(k)", rate="R-F2077-S", days=(10, 30), where="BYU+outside", lab=f"{BYU_FRAMES}; {SPINE_LAB}",
    deps="I1-T02", source="FDA-K152304; FDA-IBFD")
add(P, "I1-T11", "part", "test", "G4", 10, "Impaction: the cage driven in with its inserter, checked for lattice damage and particles",
    "sponsor method (as K152304)", 6, "specimen", route="510(k)", rate="R-F2077-S", days=(10, 30), where="BYU+outside",
    lab=f"{BYU_FRAMES}; {SPINE_LAB}", deps="I1-T02", source="FDA-K152304")
add(P, "I1-T12", "part", "test", "G4", 11, "Wear debris assessment of the three dynamic series: particle count, size and shape",
    "ASTM F1877; FDA 2007 cage guidance", 3, "series", route="510(k)", rate="R-WEAR", days=(20, 45), where="outside", lab=SPINE_LAB,
    deps="I1-T06; I1-T07; I1-T08", source="FDA-IBFD; FDA-K152304; MED-METHODS")
add(P, "I1-T13", "part", "test", "G4", "", "Biological evaluation for a permanent bone-contacting implant (ISO 10993-1): the endpoints the plan keeps, chemical characterization and risk assessment",
    "ISO 10993-1, -5, -10, -11, -17, -18, -23; FDA ISO 10993-1 guidance", 1, "panel", route="510(k)", rate="R-BIOCOMP",
    days=(90, 270), where="outside", lab=MED_LAB, deps="I1-T01", source="FDA-10993; NAMSA-BIOCOMP; FDA-K163579; MED-METHODS",
    notes="Days: NAMSA cites 3-18 months for a full panel; a titanium alloy with implant history usually needs fewer endpoints.")
add(P, "I1-T14", "part", "test", "G4", "", "Sterilization validation (gamma or EO, SAL 1e-6), bacterial endotoxin, packaging validation and accelerated-aging shelf life",
    "ISO 11137 or 11135; USP <85>; ISO 11607; ASTM F1980; FDA sterility guidance", 1, "program", route="510(k)",
    cost=(23000, 80000), method="estimate: R-STERIL ($8,000-30,000) + R-PKG ($15,000-50,000)", days=(60, 180), where="outside",
    lab=MED_LAB, deps="I1-T01", source="FDA-STERILITY; FDA-IBFD; MED-METHODS; RATES")
add(P, "I1-T15", "part", "test", "G4", "", "MR safety of the worst-case cage: displacement force, torque, RF heating, image artifact (MR Conditional labeling)",
    "ASTM F2052, F2213, F2182, F2119; FDA MR guidance", 1, "program", route="510(k)", rate="R-MRI", days=(30, 90), where="outside",
    lab="MR safety test lab", deps="I1-T01", source="FDA-MR; MED-METHODS")
add(P, "I1-T16", "part", "review", "G5", "", "510(k) submission and FDA review (product code MAX, 21 CFR 888.3080)",
    "21 CFR 807 Subpart E; 21 CFR 888.3080; FDA 2007 cage guidance; FDA AM guidance", 1, "submission", route="510(k)",
    rate="R-FDA", days=(112, 270), where="outside", lab="sponsor regulatory affairs; FDA CDRH",
    deps="I1-T06; I1-T07; I1-T08; I1-T09; I1-T10; I1-T11; I1-T12; I1-T13; I1-T14; I1-T15; I1-M03; I1-M04; I1-M05; I1-M06; I1-M07; I1-M08; I1-M09",
    source="FDA-FEES; FDA-MDUFA5; 21CFR888.3080; FDA-IBFD; FDA-AM",
    notes="Days: MDUFA V's goal for the average Total Time to Decision (FDA and sponsor time together) is 112 calendar days for 510(k)s received in FY2025-FY2027 (low case); the high case allows for a long hold on a request for additional information (estimate).")

# =============================================================================================
# E2-cooled-vane: cooled first-stage vanes; stand-in: Siemens SGT-800 vane 1 (printed gamma-prime nickel
# superalloy, EOS M400-4). The lab's target is a crack-free printable alloy near 50 % gamma prime, so the
# route is a new alloy's: crack screening, then design data led by creep rupture, which runs for years,
# then the OEM's part checks (CT, flow, thermography, cut-up, as Siemens did), coating, the part's share of
# an engine validation, a lead set in a customer engine, and release. The longest rupture tests run past
# the release decision as censored data (README, "E2's rupture tests while they run").
# =============================================================================================
P = "E2-cooled-vane"
add(P, "E2-M01", "material", "test", "G1", "", "Powder lot acceptance for the candidate gamma-prime alloy: chemistry including the crack-sensitive minor elements (C, B, Zr, Si), O, N, S; size and flow (3 lots)",
    "OEM alloy spec (ASTM F3055 as the template); ISO/ASTM 52907; ASTM E1019; ASTM B822, B213", 3, "powder lot",
    route="new-alloy spec (3 lots)", rate="R-POWDER", days=(10, 30), where="BYU+outside",
    lab="BYU atomizer lots; BYU ICP-MS and SEM; outside O/N/S and size", source="ENE-ANCHORS; ASTM-F3055; ASTM-F42; ASTM-METHODS; BYU-EQUIP",
    notes="The lab's atomizer makes candidate alloys in kilogram lots (energy field file). No ASTM specification covers a new printed gamma-prime alloy.")
add(P, "E2-P01", "process", "test", "G2", "", "Crack-susceptibility screening: printed cubes over composition and scan-strategy variants; crack density by metallography (go: crack-free at the target gamma-prime fraction)",
    "lab method (crack density by image analysis, ASTM E1245 practice)", 40, "coupon", route="alloy screening", rate="R-MET", days=(20, 60),
    where="BYU", lab=f"FT-1 once a nickel powder is loaded, or {UOU_AM}; {BYU_MET}", deps="E2-M01", source="ENE-ANCHORS; EPRI-ABD900-2024; BYU-EQUIP",
    notes="The cast row-1 alloys (more than 60 % gamma prime) crack in LPBF (energy field file); ABD-900AM, at about 35 % gamma prime, prints (AM-EPRI 2024).")
add(P, "E2-P02", "process", "process", "G2", "", "Machine qualification on a production LPBF machine", "ISO/ASTM 52941; SAE AMS 7032", 1, "machine",
    route="machine qualification", cost=(15000, 60000), method="estimate: as E1-P01 (judgment)", days=(20, 60), where="outside",
    lab="production LPBF machine at the OEM or a service bureau (Siemens Energy printed vane 1 on an EOS M400-4)", deps="E2-P01",
    source="ASTM-F42; AMS7032; SIEMENS-VANE")
nA, nB, nR = 20, 10, 3
add(P, "E2-P03", "process", "build", "G2", "", "Qualification builds: 6 build cycles over the 3 powder lots, parameters frozen", "ISO/ASTM 52904; OEM process spec",
    6, "build", nA, nB, nR, "new-alloy design data", rate="R-BUILD", days=(30, 90), where="outside", lab="production LPBF machine",
    deps="E2-P02", source="ASTM-F42; MMPDS-VII")
add(P, "E2-P04", "process", "process", "G2", "", "HIP and heat treatment of each build (super-solvus solution and aging)", "ASTM F3301; OEM heat-treat spec",
    6, "furnace or HIP run", route="new-alloy design data", rate="R-HIP", days=(20, 60), where="outside", lab="HIP and vacuum heat-treat vendor",
    deps="E2-P03", source="PSM-ABD900; ASTM-F42",
    notes="A super-solvus heat treatment tripled the creep-rupture life of LPBF ABD-900AM (GT2023-102648).")
nA, nB, nR = strength_counts(2)
add(P, "E2-M02", "material", "test", "G3", "", "Room-temperature tensile, XY and Z", "ASTM E8/E8M", 20, "specimen", nA, nB, 20,
    "new-alloy design data (S-basis-sized)", rate="R-TEN", days=(20, 45), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}",
    deps="E2-P04", source="MMPDS-01; BYU-EQUIP")
add(P, "E2-M03", "material", "test", "G3", "", "Elevated-temperature tensile at three temperatures across the vane's range, XY and Z", "ASTM E21",
    18, "specimen", 18, 18, 6, "indirect (ratio to RT)", rate="R-TEN-ET", days=(25, 60), where="outside", lab=OUT_LAB, deps="E2-P04",
    source="ASTM-METHODS; MMPDS-01")
add(P, "E2-M04", "material", "test", "G3", "", "Creep rupture, short term (to about 1,000 h): 3 temperatures x 3 stresses x 2 orientations, over the 3 lots",
    "ASTM E139", 18, "specimen", route="new-alloy design data", rate="R-CREEP", days=(60, 120), where="outside",
    lab=f"{CREEP_LABS}; University of Utah's micro test system for accelerated surrogate creep screening", deps="E2-P04",
    source="ASTM-METHODS; UTAH-CREEP; PSM-ABD900")
add(P, "E2-M05", "material", "test", "G3", "", "Creep rupture, intermediate (3,000-10,000 h): provisional Larson-Miller curve with running tests treated as right-censored",
    "ASTM E139; Larson-Miller parameter fit with censored data", 12, "specimen", route="provisional design curve", rate="R-CREEP-MID",
    days=(150, 450), where="outside", lab=CREEP_LABS, deps="E2-P04", source="ASTM-METHODS; PSM-ABD900; EPRI-ABD900-2024; ANL-AMMT-028; NIST-CENSORING",
    notes="Release can rest on this provisional curve while the long tests (E2-M06) run; README, 'E2's rupture tests while they run'.")
add(P, "E2-M06", "material", "test", "G5", "", "Creep rupture, long term (10,000-30,000 h): 3 lots x 3 stresses, running past release; each failure or runout updates the design curve",
    "ASTM E139", 9, "specimen", route="confirmation of the design curve", rate="R-CREEP-LONG", days=(420, 1250), where="outside",
    lab=CREEP_LABS, deps="E2-P04", source="ASTM-METHODS; PSM-ABD900; ANL-AMMT-028; ISO-6303",
    notes="10,000-30,000 h is 14-42 months. ASME typically asks for 20,000 h tests to justify a 100,000 h design life (ANL-AMMT-028), a factor of 5. ISO 6303 is stricter, about 3: a 100,000 h value needs tests past 30,000 h on five casts (its Table 2; this plan has three lots). Both come from pressure-equipment practice; the vane's OEM sets its own rule. PSM's printed row-1 vanes had more than 25,000 h in service, close to their 32,000 h planned run (GT2023-102648), so service data and rupture data accrue together.")
nA, nB, nR = fatigue_counts(2)
add(P, "E2-M07", "material", "test", "G3", "", "Strain-controlled low-cycle fatigue at the vane's wall temperatures, XY and Z", "ASTM E606; ASTM E739",
    24, "specimen", nA, nB, nR, "design curves (E739 design level)", rate="R-LCF", days=(40, 100), where="outside", lab=OUT_LAB,
    deps="E2-P04", source="ASTM-E739; ASTM-METHODS")
add(P, "E2-M08", "material", "test", "G3", "", "Thermomechanical fatigue, out of phase (the cooled wall's strain cycle)", "ASTM E2368", 12, "specimen",
    route="design curves", rate="R-TMF", days=(45, 120), where="outside", lab=OUT_LAB, deps="E2-P04", source="ASTM-METHODS")
add(P, "E2-M09", "material", "test", "G3", "", "High-cycle fatigue at temperature with the as-built channel surface", "ASTM E466; ASTM E739", 12, "specimen",
    24, 12, 6, "design curves", rate="R-HCF", days=(45, 120), where="outside", lab=OUT_LAB, deps="E2-P04", source="ASTM-E739")
add(P, "E2-M10", "material", "test", "G3", "", "Cyclic oxidation (1,000-1,100 C) and type I hot corrosion (about 900 C) screening", "OEM oxidation and hot-corrosion spec",
    12, "coupon", route="screening", cost=(2000, 24000),
    method="estimate: 12 coupons at BYU furnace cost ($100-300 each, judgment) to outside rates (R-OX, $500-2,000)", days=(45, 90),
    where="BYU+outside", lab=f"{BYU_FURN}; outside lab for the record", deps="E2-P04", source="ENE-ANCHORS; BYU-EQUIP; RATES")
add(P, "E2-M11", "material", "test", "G3", "", "Coating compatibility: MCrAlY bond coat and thermal barrier coat on printed coupons, furnace cycle test, interdiffusion",
    "OEM coating spec", 6, "coupon", route="coating qualification", cost=(10000, 50000), method="estimate: one R-COAT campaign",
    days=(60, 150), where="outside", lab="thermal-spray coating vendor and furnace-cycle lab", deps="E2-P04", source="RATES")
add(P, "E2-M12", "material", "test", "G3", "", "Chemistry, density, gamma-prime fraction, grain structure and crack check (2 per build)",
    "ASTM B311; ASTM E1245; ASTM E112", 12, "specimen", route="process control", rate="R-MET", days=(10, 30), where="BYU", lab=BYU_MET,
    deps="E2-P04", source="BYU-EQUIP")
# E2-T01 is sized on thread 2's grade C vane (issue 569 synthesis, check C2): a build of two full vanes runs far
# longer than the 10-40 machine hours behind R-BUILD, so the row prices its builds from machine hours.
add(P, "E2-T01", "part", "build", "G4", "", "Build vane segments: 3 for tests and 1 for cut-up (the geometry rebuilt to grade C or better first)",
    "OEM process spec", 2, "build", route="qualification articles", cost=(25000, 98000),
    method="estimate: 2 build x $9,000-35,000 + $7,000-28,000 fixed, sized on thread 2's grade C vane (176.4 x 305.0 x 244.2 mm, 838.5 cm3) "
           "on an EOS M 400-4 (400 x 400 mm plate). Two vanes a build: standing span vertical, two 176.4 x 305.0 mm footprints fit side by "
           "side (353 mm), and no orientation fits a third (bounding boxes). A build is 250 mm tall with supports: 6,250 layers of 40 um at "
           "8-12 s of recoating each (14-21 h), and 1,845 cm3 to expose (two vanes plus 10 % for supports) at a third to two thirds of EOS's "
           "IN718 skin rate of 4 x 5.2 mm3/s (37-74 h); so 50-100 machine hours with warm-up and cool-down, at R-BUILD's $150-300/h, plus "
           "$1,500-5,000 for about 16 kg of powder, the plate and removal. R-BUILD's 10-40 hours suit coupon and small-part builds, not two "
           "full vanes. Fixed part: a HIP run and a vacuum solution-and-age run for the 4 vanes as one lot (2 x R-HIP, $3,000-12,000) and "
           "machining of their mate faces, hooks and feet ($1,000-4,000 a segment, judgment). Days (judgment, unchanged by the size): the "
           "two builds back to back with cool-down and removal (about 6-12 days), HIP and heat treatment (7-21 days with the vendor's "
           "queue), machining (7-21 days) and the machine's queue",
    days=(30, 75), where="outside",
    lab="production LPBF machine (sized on an EOS M 400-4, as Siemens Energy used for vane 1); HIP, heat treatment and machining vendors",
    deps="E2-P04; E2-M02", source="ANCHORS-NEXT; ASM-E2-VANE; EOS-M400-4; EOS-IN718; SIEMENS-VANE; RATES",
    notes="Every energy-catalog vane is grade D; ANCHORS_NEXT.md asks for a row-1 vane rebuilt to grade C or better from public papers and patents, and thread 2 (issue 637) rebuilt PSM's row-1 vane at grade C: about 6.9 kg a vane (est.), so the four are about 3.4 L and 27 kg of superalloy. A 250 mm build also fills the 400 x 400 mm bed with about 40 L of powder, roughly 180 kg at 55 % packing (est.), most of it sieved and reused, so these builds need a production-size lot of the alloy, not a kilogram lot.")
# E2-T02 is priced at the large-part CT rate: the rebuilt vane is 305 mm long, three times R-CT-P's 100 mm.
add(P, "E2-T02", "part", "inspection", "G4", 1, "CT and dimensional inspection: cooling channels open, wall thickness, trapped powder",
    "ASTM E1570; ASTM E1695; OEM drawing", 4, "part", route="every article", rate="R-CT-L", days=(10, 30), where="outside",
    lab="industrial CT lab with a large-part system (the vane is 305 mm long and about 6.9 kg of nickel superalloy)", deps="E2-T01",
    source="ASM-E2-VANE; ASTM-METHODS",
    method="sized on thread 2's grade C vane (176.4 x 305.0 x 244.2 mm, about 6.9 kg, est.): R-CT-L, the large-part rate N1-T02 uses "
           "for the 214 mm nozzle, rather than R-CT-P (parts under about 100 mm). Days as N1-T02's: each vane is scanned in sections "
           "along its length and its walls and porosity are checked against the drawing, a day or two of lab time a vane, plus the "
           "lab's queue (judgment)")
add(P, "E2-T03", "part", "test", "G4", 2, "Water flow test of the cooling circuit and hot-air thermography of the channels", "OEM flow spec",
    3, "part", route="every article", rate="R-AIRFLOW", days=(5, 20), where="BYU+outside", lab="flow bench and IR camera", deps="E2-T02",
    source="SIEMENS-VANE", notes="Siemens Energy checked its printed vane 1 by hot-air thermography, water flow test and metallurgical cut-up.")
add(P, "E2-T04", "part", "inspection", "G4", 3, "Metallurgical cut-up of one vane: channel walls, grain structure, defects", "ASTM E3; ASTM E1245",
    8, "specimen", route="pre-production article", rate="R-MET", days=(5, 15), where="BYU", lab=BYU_MET, deps="E2-T02",
    source="SIEMENS-VANE; BYU-EQUIP")
add(P, "E2-T05", "part", "process", "G4", 4, "Coat the test vanes (bond coat and thermal barrier) and inspect the coating", "OEM coating spec",
    3, "part", route="every article", cost=(6000, 30000), method="estimate: coating vendor lot charge for 3 parts plus thickness and adhesion checks (judgment)",
    days=(20, 60), where="outside", lab="thermal-spray coating vendor", deps="E2-T03; E2-M11", source="RATES")
add(P, "E2-T06", "part", "test", "G5", 5, "Engine validation: printed vanes at full load in an OEM test engine with thermocouples and thermo-crystals (the part's instrumentation and data only)",
    "OEM engine-test spec", 1, "campaign", route="engine validation", rate="R-ENGINE-PART", days=(60, 180), where="outside",
    lab="OEM test bed", deps="E2-T05; E2-M04; E2-M07; E2-M08; E2-M09; E2-M10; E2-M12", source="SIEMENS-VANE",
    notes="Siemens Energy validated its printed vane 1 in a full-load engine test with thermocouples and thermo-crystals. The engine run is the OEM's and is not priced.")
add(P, "E2-T07", "part", "test", "G5", 6, "Field validation: one lead row-1 set in a customer engine, borescope at intervals, removal inspection at the first hot-gas-path interval",
    "OEM field-validation plan", 1, "engine set", route="lead-set field validation", rate="R-FIELD", days=(365, 1100), where="outside",
    lab="OEM or upgrader and plant owner", deps="E2-T06; E2-M05", source="PSM-ABD900; PSM-CCJ; ENE-ANCHORS",
    notes="PSM's printed row-1 vanes (GTOP7, a proprietary nickel superalloy powder) passed 25,000 h on two SGT6-5000F units, close to their 32,000 h planned run (GT2023-102648). Days: 8,000-25,000 h at about 8,000 h a year (estimate).")
add(P, "E2-T08", "part", "review", "G5", "", "OEM release: design, material spec with the provisional rupture curve, quality plan", "OEM engineering release",
    1, "package", route="release", rate="R-REVIEW", days=(30, 90), where="outside", lab="OEM engineering", deps="E2-T07",
    source="ENE-ANCHORS")

# =============================================================================================
# N2-irradiation-capsule: irradiation-test capsules; stand-in: ORNL LPBF 316H HFIR rabbit (64 x 11 mm,
# 9.520 mm bore). Route: the test reactor's experiment safety basis (HFIR's Experiment Authorization
# Bases Document) with NQA-1 records, as ORNL did, without an ASME code case. The draft ASME Section III
# Division 5 code case for LPBF 316H governs structural use beyond capsules; its data are not needed here
# (README, N2). Sequence follows ORNL/TM-2025/4179 and ORNL's 2025 releases.
# =============================================================================================
P = "N2-irradiation-capsule"
add(P, "N2-M01", "material", "test", "G1", "", "Powder lot acceptance, 316H (C 0.04-0.10 wt %) or 316L: chemistry, O, N, size and flow (2 lots)",
    "ASTM A240 / A182 chemistry for UNS S31609 (316H); ASTM F3184 (316L PBF, methods); ISO/ASTM 52907; ASTM E1019", 2, "powder lot",
    route="spec acceptance", rate="R-POWDER", days=(10, 30), where="BYU+outside",
    lab="BYU atomizer (316H custom lot) and FT-1's 316L; BYU ICP-MS and SEM; outside O/N/C and size", source="NUC-ANCHORS; ASTM-F42; ASTM-METHODS; BYU-EQUIP",
    notes="316H is 316 with carbon held at 0.04-0.10 % (nuclear field file). ORNL printed its 316L capsules from 15-45 um gas-atomized powder (ORNL/TM-2025/4179).")
add(P, "N2-P01", "process", "review", "G2", "", "Quality program for the experiment hardware: NQA-1 procurement controls and records, or commercial-grade dedication of the printed parts by the experimenter",
    "ASME NQA-1; DOE O 414.1F", 1, "program", route="experiment safety basis", rate="R-NQA1", days=(30, 120), where="outside",
    lab="the reactor experimenter's QA organization (ORNL for HFIR, INL for ATR, MIT for MITR)", deps="N2-M01",
    source="ORNL-TM-2025-4179; NQA-1; DOE-O-414.1")
add(P, "N2-P02", "process", "build", "G2", "", "Print process lock for the housing wall and the thin rupture wall: parameters, contour strategy, witness builds",
    "experimenter's fabrication specification", 3, "build", route="experiment safety basis", rate="R-BUILD", days=(20, 60), where="BYU+outside",
    lab=f"{FT1} for caps and end sections; {UOU_AM} or a qualified printer for whole 64 mm capsules", deps="N2-M01",
    source="ORNL-TM-2025-4179; NUC-RABBIT; BYU-EQUIP",
    notes="ORNL printed on a Concept Laser M2 with the maker's 316L parameters (370 W, 1,350 mm/s, 50 um layers) and a double-pass contour for the rupture walls (120 W, 500 mm/s). FT-1 is 11-15 mm tall, so it prints the capsule whole only lying down (nuclear field file).")
add(P, "N2-P03", "process", "process", "G2", "", "Heat treatment as the safety basis specifies (stress relief or solution anneal)", "experimenter's specification; ASTM F3301",
    2, "furnace or HIP run", route="experiment safety basis", rate="R-HIP", days=(5, 20), where="BYU+outside",
    lab=f"{BYU_FURN} (the 40 x 200 mm vacuum tube fits capsules); heat-treat vendor for the record", deps="N2-P02",
    source="NUC-QUAL; ASTM-F42; BYU-EQUIP", notes="The draft Division 5 code case covers solution-annealed 316H (nuclear field file).")
add(P, "N2-P04", "process", "test", "G2", "", "Weld procedure qualification for the end caps (electron beam) and the seal weld after backfill, with sections and leak checks",
    "experimenter's welding procedure", 1, "program", route="experiment safety basis", rate="R-WELDQ", days=(20, 60), where="outside",
    lab="the experimenter's weld shop (ORNL electron-beam welded the caps and sealed the backfill hole with a tungsten arc weld)", deps="N2-P03",
    source="ORNL-TM-2025-4179; ORNL-TM-2026-4484")
add(P, "N2-M02", "material", "test", "G3", "", "Room-temperature tensile of witness bars from each build", "ASTM E8/E8M", 6, "specimen", 60, 30, 6,
    "experiment safety basis (316L minimums credited)", rate="R-TEN", days=(15, 40), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}",
    deps="N2-P03", source="ORNL-TM-2025-4179; ANL-AMMT-028; BYU-EQUIP",
    notes="HFIR's revised authorization basis credits 316L's lower minimum strength for both alloys (ORNL/TM-2025/4179). For comparison, the A column holds the draft Division 5 code case's process qualification (at least 15 tension tests at each of 4 temperatures: 60) and the B column its component qualification (15 at each of 2 temperatures: 30) (ANL-AMMT-028); a capsule does not need the code case.")
add(P, "N2-M03", "material", "test", "G3", "", "Tensile at the irradiation temperature, witness bars", "ASTM E21", 6, "specimen", 30, 30, 6,
    "experiment safety basis", rate="R-TEN-ET", days=(20, 45), where="outside", lab=OUT_LAB, deps="N2-P03", source="ASTM-METHODS")
add(P, "N2-M04", "material", "test", "G3", "", "Density, porosity (CT of thin-wall coupons) and microstructure", "ASTM B311; ASTM E1245; ASTM E1570",
    6, "specimen", route="process control", rate="R-MET", days=(10, 25), where="BYU", lab=f"{BYU_MET}; {UOU_CT}", deps="N2-P03",
    source="BYU-EQUIP")
add(P, "N2-M05", "material", "test", "G3", "", "Chemistry of printed material: C (the 316H range), O, N", "ASTM E1019; ICP", 2, "sample", route="spec acceptance",
    rate="R-CHEM", days=(10, 25), where="BYU+outside", lab=BYU_CHEM, deps="N2-P03", source="BYU-EQUIP")
add(P, "N2-T01", "part", "build", "G4", "", "Build capsule sets: housings, pressure-limiting caps and solid caps on one plate", "experimenter's fabrication specification",
    1, "build", route="experiment hardware", rate="R-BUILD", fixed=(1000, 5000), days=(5, 20), where="BYU+outside",
    lab=f"{FT1} (caps); {UOU_AM} or a qualified printer (housings)", deps="N2-P04; N2-M02",
    source="ORNL-TM-2025-4179; ORNL-NEWS-2025", method="the fixed part is wire EDM removal and machining of the counterbores",
    notes="ORNL printed 20 capsule sets in 17 h on one plate, and 40 capsules on another.")
add(P, "N2-T02", "part", "inspection", "G4", 1, "Dimensional and visual inspection of every component (bore 9.520 mm, counterbores 10.00 mm, cap OD 9.95 mm)",
    "experimenter's drawings", 20, "part", route="every component", rate="R-METROLOGY", days=(3, 10), where="BYU",
    lab="BYU metrology (Keyence VHX-7000, micrometers)", deps="N2-T01", source="NUC-RABBIT; BYU-EQUIP")
add(P, "N2-T03", "part", "inspection", "G4", 2, "CT of housings and caps: wall thickness and porosity in the rupture wall", "ASTM E1570",
    6, "part", route="sample of components", rate="R-CT-C", days=(5, 20), where="outside", lab=UOU_CT, deps="N2-T02",
    source="ORNL-TM-2025-4179", notes="ORNL used a ZEISS METROTOM 800 and found pores in some burst walls.")
add(P, "N2-T04", "part", "test", "G4", 3, "Out-of-pile burst tests of sample capsules: burst pressure and its spread (destructive)",
    "experimenter's test procedure (ASME VIII-1 UG-27 for the design estimate)", 10, "capsule", route="experiment safety basis",
    rate="R-BURSTS", fixed=(3000, 8000), days=(10, 30), where="BYU+outside",
    lab="BYU bench rig (manual hydraulic pump to 10,000 psi, logging gauge, shield) for development; the experimenter (ORNL for HFIR) runs or witnesses the record test",
    deps="N2-T03", source="ORNL-TM-2025-4179; ORNL-TM-2018-897",
    method="the fixed part is BYU's bench equipment",
    notes="ORNL ran these itself with water at 20 C: 5,270 +- 120 psi for monolithic and 4,764 +- 36 psi for welded pressure-limiting caps, below the capsule's yield pressure of about 6,250-6,500 psi. README, 'Who runs N2's burst test'.")
add(P, "N2-T05", "part", "test", "G4", 4, "Hydrostatic pressure test of the welded capsules for insertion (ORNL tested its 316H capsules to 6,000 psi)",
    "experimenter's test procedure", 6, "capsule", route="every insertion capsule", rate="R-BURSTS", days=(5, 15), where="BYU+outside",
    lab="the experimenter, or BYU's bench rig under the experimenter's NQA-1 plan", deps="N2-T04", source="ORNL-4WAYS; ORNL-TM-2025-4179")
add(P, "N2-T06", "part", "test", "G4", 5, "Helium leak test of each sealed capsule", "ASTM E499; experimenter's procedure", 6, "capsule",
    route="every insertion capsule", rate="R-LEAK", days=(3, 10), where="outside", lab="the experimenter's leak detector or a leak-test service",
    deps="N2-T05", source="ASTM-METHODS; ORNL-TM-2026-4484",
    notes="In ORNL's 2026 round robin, 3 of 8 welded capsules failed the initial leak test and were cut open and rebuilt (one failed again), so the plan builds spares (N2-T01 makes 20 sets for 6 insertions).")
add(P, "N2-T07", "part", "analysis", "G4", "", "Thermal and pressure analysis for the irradiation position: heat generation, gas gap, temperatures, internal pressure",
    "experimenter's design calculation", 1, "analysis", route="experiment safety basis", cost=(10000, 40000),
    method="estimate: 60-200 engineering hours at $150-200/h", days=(20, 60), where="BYU+outside",
    lab="BYU modeling; the experimenter checks it", deps="N2-M02; N2-M03", source="ORNL-TM-2025-3953; NUC-RABBIT",
    notes="ORNL's irradiation fabrication file records the bore, holder OD, gas gap, facility, fluence and masses (nuclear field file).")
add(P, "N2-T08", "part", "review", "G5", "", "Experiment authorization: approved drawings, revised Experiment Authorization Bases Document, reactor safety review, NQA-1 records",
    "HFIR experiment safety basis; ASME NQA-1", 1, "package", route="experiment safety basis", cost=(20000, 100000),
    method="estimate: 150-500 h of experimenter engineering and QA at $150-200/h", days=(30, 120), where="outside",
    lab="HFIR (ORNL), or ATR (INL) for an ATR experiment", deps="N2-T06; N2-T07; N2-P01", source="ORNL-TM-2025-4179; ORNL-TM-2026-4484; HFIR; NQA-1",
    notes="The routine review compares each capsule's materials, mass, heat load and stored energy with HFIR-approved safety calculations and goes to HFIR quality assurance, safety and operations (ORNL/TM-2026/4484); a new printed pressure boundary also needed revised drawings and a revised authorization basis (ORNL/TM-2025/4179).")
add(P, "N2-T09", "part", "test", "G5", 6, "First irradiation: two capsules for one HFIR cycle (about 1 dpa)", "HFIR experiment authorization",
    2, "capsule", route="first insertion", rate="R-IRR", days=(60, 240), where="outside",
    lab="ORNL HFIR, through an NSUF award under DOE-NE's annual CINR call (NSUF-2 access only, or NSUF-1 for a university lead) or a DOE program", deps="N2-T08",
    source="ORNL-TM-2025-3953; ORNL-NEWS-2025; NSUF; NSUF-RTE-2026; DOE-CINR-2026; NUC-ANCHORS",
    notes="ORNL's two printed capsules each had one 25-day HFIR cycle (about 1 dpa a cycle); one came out for PIE, and the other went back for a second cycle (about 2 dpa). Neither showed deformation or a containment breach (ORNL/TM-2025/3953). Days: waiting for a cycle, the cycle and decay (estimate). NSUF's rapid turnaround experiments exclude HFIR, ATR, MITR and TREAT irradiations (INL/MIS-26-92094), so reactor time comes through the annual CINR call: in FY2026, letters of intent were due 5 Jan 2026, selections were expected 30 Sep 2026 and awards start 1 Feb 2027, about 13 months, with up to 3 NSUF-2 awards. That wait is not in the days (the matrix assumes no waiting for money; README, Limits); the results of an NSUF award must be published.")
add(P, "N2-T10", "part", "inspection", "G5", 7, "Post-irradiation examination: visual, dimensions (swelling), leak check, opening and specimen retrieval in a hot cell",
    "experimenter's PIE plan", 2, "capsule", route="first insertion", rate="R-PIE", days=(30, 120), where="outside",
    lab="ORNL hot cells (or INL's, through NSUF)", deps="N2-T09", source="NSUF; ORNL-NEWS-2025; ORNL-TM-2025-3953")
add(P, "N2-T11", "part", "review", "G5", "", "Acceptance for routine use: PIE report and final authorization-basis revision for the printed design",
    "HFIR experiment safety basis", 1, "package", route="routine use", cost=(5000, 25000),
    method="estimate: 30-120 h of experimenter engineering at $150-200/h", days=(15, 60), where="outside", lab="HFIR (ORNL)",
    deps="N2-T10", source="AMMT-ROADMAP; ORNL-TM-2025-4179",
    notes="The AMMT roadmap (p. 49) says a printed 316H specimen capsule was qualified for insertion into HFIR, the first AM component to function as a safety-critical pressure boundary there.")

# =============================================================================================
# I3-patient-specific: patient-specific implants; stand-in: KLS Martin IPS mandible reconstruction plate
# (laser-sintered Ti-6Al-4V or machined CP Ti, 1.0-3.0 mm; 510(k) K163579, product code JEY, 21 CFR
# 872.4760). Route: a 510(k) for a design envelope tested at its worst case, then a per-patient release in
# which every plate is its own lot. The HDE route (21 CFR 814 Subpart H; the Patient Specific Talus Spacer,
# H200001) is the alternative for devices without a predicate (README).
# =============================================================================================
P = "I3-patient-specific"
add(P, "I3-M01", "material", "test", "G1", "", "Powder lot acceptance, Ti-6Al-4V (ELI): chemistry with oxygen at most 0.13 wt %, N, H, size and flow (2 lots)",
    "ASTM F3001 / F136 chemistry; ISO/ASTM 52907; ASTM E1409, E1447", 2, "powder lot", route="spec acceptance", rate="R-POWDER",
    days=(10, 30), where="BYU+outside", lab="BYU ICP-MS and SEM; outside O/N/H and size", source="ASTM-F3001; FDA-K163579; ASTM-F42; BYU-EQUIP",
    notes="K163579 names Ti-6Al-4V powder to ASTM F136 for its laser-sintered plates.")
add(P, "I3-P01", "process", "process", "G2", "", "Process validation of the LPBF line (IQ/OQ/PQ) with machine qualification",
    "21 CFR 820; ISO 13485:2016 7.5.6; ISO/ASTM 52941; FDA AM guidance", 1, "package", route="process validation", rate="R-PROCVAL",
    days=(30, 90), where="outside", lab=CM, deps="I3-M01", source="21CFR820; FDA-AM; ASTM-F42")
add(P, "I3-P02", "process", "analysis", "G2", "", "Design envelope and its automated check: limits (thickness 1.0-3.0 mm, width 7-8.5 mm, length 31-320 mm, hole pitch at least 8 mm, curvature 90-180 deg, screws 2.0-3.2 mm) and a validated pass-or-fail check of each planned design",
    "FDA AM guidance (patient-matched devices); 21 CFR 820 design controls and software validation", 1, "package", route="design envelope",
    cost=(10000, 60000), method="estimate: 80-300 engineering hours (envelope rules, software validation records) at $120-200/h",
    days=(30, 90), where="BYU+outside", lab="BYU writes the twin's envelope check; the device maker validates it in its quality system",
    deps="I3-M01", source="FDA-K163579; FDA-AM; ANCHORS-NEXT; IMP-ANCHORS",
    notes="The envelope is K163579's comparison table. ANCHORS_NEXT.md: the envelope check is a pass-or-fail gate in the twin.")
add(P, "I3-P03", "process", "test", "G2", "", "Build-volume and orientation mapping: tensile and density coupons at 9 plate positions in 3 orientations",
    "FDA AM guidance (build location and orientation); ASTM E8/E8M", 27, "specimen", route="worst-case mapping", rate="R-TEN",
    days=(20, 45), where="BYU+outside", lab=f"{CM} prints; {BYU_FRAMES} tests", deps="I3-P01", source="FDA-AM; BYU-EQUIP")
add(P, "I3-P04", "process", "process", "G2", "", "Heat treatment, surface finishing (blast, polish, anodize) and cleaning validation", "ASTM F3001; ASTM F3127; ISO 19227",
    1, "program", route="process validation", rate="R-CLEAN", fixed=(500, 4000), days=(30, 75), where="outside", lab=f"{CM}; {MED_LAB}",
    deps="I3-P03", source="FDA-AM; MED-METHODS", method="the fixed part is the heat-treatment runs")
add(P, "I3-P05", "process", "test", "G2", "", "Steam sterilization validation for the end user's cycle (dynamic air removal, SAL 1e-6, biological-indicator overkill)",
    "ISO 17665-1 (as K163579)", 1, "program", route="510(k) (non-sterile device)", rate="R-STEAM", days=(20, 60), where="outside",
    lab=MED_LAB, deps="I3-P04", source="FDA-K163579; MED-METHODS")
nA, nB, nR = strength_counts(3, 5)
add(P, "I3-M02", "material", "test", "G3", "", "Room-temperature tensile of printed Ti-6Al-4V, XY, Z and 45 deg, against ASTM F136 / F3001 minimums",
    "ASTM E8/E8M; ASTM F3001", 30, "specimen", nA, nB, nR, "point design", rate="R-TEN", days=(20, 45), where="BYU+outside",
    lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="I3-P04", source="ASTM-F3001; MMPDS-01; BYU-EQUIP")
nA, nB, nR = fatigue_counts(2)
add(P, "I3-M03", "material", "test", "G3", "", "Axial high-cycle fatigue of printed Ti-6Al-4V, machined and as-built (2 curves)", "ASTM E466; ASTM E739",
    24, "specimen", nA, nB, nR, "design curves (E739 design level)", rate="R-HCF", days=(45, 120), where="BYU+outside",
    lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="I3-P04", source="ASTM-E739; BYU-EQUIP")
add(P, "I3-M04", "material", "test", "G3", "", "Chemistry of printed material (O, N, H, C, Fe)", "ASTM F3001 limits; ASTM E1409, E1447", 3, "sample",
    route="spec acceptance", rate="R-CHEM", days=(10, 25), where="BYU+outside", lab=BYU_CHEM, deps="I3-P04", source="ASTM-F3001; BYU-EQUIP")
add(P, "I3-M05", "material", "test", "G3", "", "Density and microstructure", "ASTM B311; ASTM E3", 6, "specimen", route="process control",
    rate="R-MET", days=(10, 25), where="BYU", lab=BYU_MET, deps="I3-P04", source="BYU-EQUIP")
add(P, "I3-T01", "part", "build", "G4", "", "Build worst-case plates of the envelope (thinnest, longest, tightest curvature) and matching predicate-geometry plates",
    "FDA AM guidance (worst case of the envelope)", 1, "build", route="510(k) test devices", rate="R-BUILD", fixed=(2000, 8000),
    days=(15, 40), where="outside", lab=CM, deps="I3-P02; I3-P04; I3-M02", source="FDA-AM; FDA-K163579",
    method="the fixed part is finishing and cleaning of 24 test plates")
add(P, "I3-T02", "part", "inspection", "G4", 1, "Dimensional inspection of the test plates against their CAD: the envelope's dimensions, then a whole-plate 3D scan", "FDA AM guidance (dimensional measurements of worst-case devices)",
    16, "part", route="test devices", rate="R-METROLOGY", days=(3, 10), where="BYU+outside", lab="BYU Keyence VHX-7000 and micrometers for the envelope's dimensions (thickness, width, hole pitch); a metrology lab or the device maker for the 3D scan (DAL has no 3D scanner today)",
    deps="I3-T01", source="FDA-AM; BYU-EQUIP")
add(P, "I3-T03", "part", "test", "G4", 2, "Static four-point bending of the worst-case plate against the predicate (ASTM F382): bending stiffness and strength",
    "ASTM F382", 12, "specimen", route="510(k) (as K163579)", rate="R-F2077-S", fixed=(1500, 5000), days=(10, 30), where="BYU+outside",
    lab=f"{BYU_FRAMES}; {SPINE_LAB}", deps="I3-T02", source="ASTM-F382; FDA-K163579; BYU-EQUIP; ATS-CS", notes="6 printed + 6 predicate plates (judgment).")
add(P, "I3-T04", "part", "test", "G4", 3, "Bending fatigue of the worst-case plate against the predicate (ASTM F382)", "ASTM F382", 12, "specimen",
    route="510(k) (as K163579)", rate="R-HCF", days=(20, 60), where="BYU+outside", lab=f"{BYU_FRAMES}; {SPINE_LAB}", deps="I3-T03",
    source="ASTM-F382; FDA-K163579; BYU-EQUIP; ATS-CS",
    notes="K163579: the bending resistance and fatigue life of the printed plates were equivalent or better than the machined predicate's.")
add(P, "I3-T05", "part", "test", "G4", "", "Biological evaluation (ISO 10993): cytotoxicity, chemical analysis, sensitization, irritation, material characterization (the K163579 battery)",
    "ISO 10993-1, -5, -10, -18, -23; FDA ISO 10993-1 guidance", 1, "panel", route="510(k) (as K163579)", rate="R-BIOCOMP",
    days=(60, 180), where="outside", lab=MED_LAB, deps="I3-T01", source="FDA-K163579; FDA-10993; NAMSA-BIOCOMP")
add(P, "I3-T06", "part", "test", "G4", "", "MR safety of the worst-case plate", "ASTM F2052, F2213, F2182, F2119; FDA MR guidance", 1, "program",
    route="510(k)", rate="R-MRI", days=(30, 90), where="outside", lab="MR safety test lab", deps="I3-T01", source="FDA-MR; MED-METHODS")
add(P, "I3-T07", "part", "review", "G5", "", "510(k) for the patient-specific system (product code JEY, 21 CFR 872.4760)",
    "21 CFR 807 Subpart E; 21 CFR 872.4760; FDA AM guidance", 1, "submission", route="510(k)", rate="R-FDA", days=(112, 270),
    where="outside", lab="sponsor regulatory affairs; FDA CDRH", deps="I3-T04; I3-T05; I3-T06; I3-P05; I3-M03; I3-M04; I3-M05",
    source="FDA-FEES; FDA-MDUFA5; 21CFR872.4760; FDA-K163579; FDA-AM",
    notes="Days: as I1-T16. The HDE route is the alternative for a device with no predicate (README).")
add(P, "I3-T08", "part", "inspection", "G5", 4, "Per-patient release, each patient a lot of one: envelope check of the planned design, surgeon sign-off, build with witness coupons, 3D scan against the plan, visual, cleaning check, marking, production record",
    "FDA AM guidance (patient-matched devices); 21 CFR 820 (QMSR: ISO 13485:2016 record for each device)", 1, "device", route="every patient", cost=(800, 4000),
    method="estimate: 2 witness tensile (R-TEN) and 1 density (R-MET) per build, a 3D scan (R-METROLOGY), visual and records (2-6 h at $80-150/h)",
    days=(5, 15), where="BYU+outside", lab="the device maker's release, on its own 3D scanner; BYU's envelope check as the automated gate (DAL has no optical 3D scanner today)",
    deps="I3-T07", source="FDA-AM; FDA-K163579; FDA-QMSR; QC-GATES-2019; ANCHORS-NEXT; RATES",
    notes="Repeats for every patient; only the first is in the totals. K163579 checks every design iteration by fitting it virtually over the patient's 3D model. A procedure drawn from three makers of patient-specific implants uses go/no-go gates with CMM, 3D laser scanning and micro-CT for dimensions and defects (Materials, 2019).")

# =============================================================================================
# N1-debris-filter: debris-filtering bottom nozzles; stand-in: Westinghouse AMBN (Alloy 718, 17x17 PWR).
# Route: the fuel vendor's 10 CFR 50 Appendix B program and material specifications, the utility's
# 10 CFR 50.59 evaluation, lead use assemblies for several cycles, then region reload. The test sequence
# follows Westinghouse's public NRC workshop slides for its printed thimble plugging device and AMBN
# (ML20344A013, ML23324A243) and the AMBN flysheet.
# =============================================================================================
P = "N1-debris-filter"
add(P, "N1-M01", "material", "test", "G1", "", "Powder lot acceptance, IN718 with the fuel vendor's cobalt limit: chemistry including Co, O, N; size and flow (3 lots)",
    "ASTM F3055 chemistry; ASTM B637 (Co 1.0 % max) with the vendor's supplementary cobalt limit; ISO/ASTM 52907; ASTM E1019", 3, "powder lot",
    route="fuel vendor material spec", rate="R-POWDER", days=(10, 30), where="BYU+outside",
    lab="BYU atomizer (low-cobalt lots); BYU ICP-MS measures Co; outside O/N and size", source="ASTM-F3055; ASTM-B637; ORNL-SPR-2021-2093; EPRI-NP-2681; VTT-2020; NUC-ANCHORS; BYU-EQUIP",
    notes="Planning limit 0.05 wt % Co (judgment: it meets both public figures). A 2021 ORNL report gives 0.05 % maximum for high-nickel alloys for nuclear applications, from a 2012 industry report, and found no permissible level for fuel hardware in the open literature (ORNL/SPR-2021/2093). In 1982 Westinghouse bought its fuel-assembly Inconel 718 (grids, spring sets) to 0.10 % cobalt, actual 0.04 % (EPRI NP-2681, Table B-5). Commercial 718 allows 1.0 % (ASTM B637); VTT's 2020 review found 0.47-1.0 % in the 718 its sources describe. No public source gives a vendor's limit for a printed nozzle today (README, gap 3).")
add(P, "N1-P01", "process", "review", "G2", "", "Supplier qualification under the fuel vendor's 10 CFR 50 Appendix B program, with machine qualification",
    "10 CFR 50 Appendix B; ASME NQA-1; ISO/ASTM 52941", 1, "program", route="fuel vendor QA", cost=(30000, 120000),
    method="estimate: supplier audit and qualification (R-NQA1, $20,000-100,000) plus machine qualification (as E1-P01, judgment)",
    days=(60, 180), where="outside", lab="the fuel vendor (Westinghouse prints 718 on an EOS M 290)", deps="N1-M01",
    source="10CFR50-APPB; NQA-1; WEC-ML23324A243")
add(P, "N1-P02", "process", "test", "G2", "", "Strut-scale process window: strut and mesh coupons at 0.3-1.0 mm in 316L (FT-1), then 718; go when strut diameter is within about 10 % of nominal",
    "fuel vendor drawing tolerances; ASTM E1570", 4, "build", route="process development", cost=(2000, 30000),
    method="estimate: 2 FT-1 builds at BYU cost (R-BUILD) and 2 IN718 builds outside (R-BUILD) plus CT of strut coupons (R-CT-C)",
    days=(30, 90), where="BYU+outside", lab=f"{FT1}; {UOU_AM}; {UOU_CT}", deps="N1-M01", source="NUC-ANCHORS; ANCHORS-NEXT; BYU-EQUIP; RATES",
    notes="The field file's go criterion. Westinghouse's patent gives struts of 0.13-1.9 mm (US 11,120,918).")
add(P, "N1-P03", "process", "build", "G2", "", "Three confirmatory builds with frozen parameters", "fuel vendor process spec", 3, "build",
    route="fuel vendor qualification", rate="R-BUILD", days=(20, 60), where="outside", lab="the fuel vendor's production machine",
    deps="N1-P01; N1-P02", source="WEC-ML20344A013", notes="Westinghouse ran three confirmatory builds for its printed thimble plugging device.")
add(P, "N1-P04", "process", "process", "G2", "", "Heat treatment of each build (solution and age, or HIP)", "fuel vendor heat-treat spec; ASTM F3301", 3,
    "furnace or HIP run", route="fuel vendor qualification", rate="R-HIP", days=(15, 45), where="outside", lab="heat-treat vendor",
    deps="N1-P03", source="ASTM-F42")
nA, nB, nR = strength_counts(2, 5)
add(P, "N1-M02", "material", "test", "G3", "", "Room-temperature tensile of printed 718 (unirradiated baseline), XY and Z", "ASTM E8/E8M", 20, "specimen",
    nA, nB, nR, "fuel vendor qualification", rate="R-TEN", days=(20, 45), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}",
    deps="N1-P04", source="WEC-ML20344A013; BYU-EQUIP")
add(P, "N1-M03", "material", "test", "G3", "", "Tensile at 300 C (572 F), the reactor-inlet range, XY and Z", "ASTM E21", 20, "specimen", 20, 20, 10,
    "fuel vendor qualification", rate="R-TEN-ET", days=(25, 50), where="outside", lab=OUT_LAB, deps="N1-P04", source="WEC-ML20344A013",
    notes="A and B columns: the 300 C values are set as ratios to the room-temperature allowables (N1-M02), as in E1-M03 and E2-M03, so they stay near the planned count (judgment). Westinghouse tested its irradiated specimens at room temperature and 572 F.")
add(P, "N1-M04", "material", "test", "G3", "", "Autoclave corrosion in simulated PWR primary water: weight change and metallography", "fuel vendor corrosion spec",
    12, "coupon", route="fuel vendor qualification", cost=(15000, 80000), method="estimate: one R-AUTOCLAVE campaign", days=(60, 180),
    where="outside", lab="autoclave lab (for example Argonne National Laboratory, Kinectrics, or the fuel vendor's)", deps="N1-P04",
    source="WEC-ML20344A013; RATES", notes="Westinghouse ran autoclave tests from 2016 to 2018 for its printed thimble plugging device.")
add(P, "N1-M05", "material", "test", "G3", "", "Irradiated tensile of printed 718: about 50 specimens, irradiated in a research reactor and unirradiated controls, tested at RT and 300 C",
    "fuel vendor qualification; ASTM E8/E21 in a hot cell", 50, "specimen", route="fuel vendor qualification (Westinghouse precedent)",
    cost=(300000, 1500000), method="estimate: one R-IRRTEN campaign; an NSUF award would carry the reactor and hot-cell cost", days=(365, 900),
    where="outside", lab="MIT Nuclear Reactor Laboratory (MITR), ATR or HFIR, paid by the vendor or through an NSUF award under DOE-NE's annual CINR call; hot cells at MIT, INL or ORNL", deps="N1-P04",
    source="WEC-ML20344A013; NSUF; NSUF-RTE-2026; DOE-CINR-2026; NUC-QUAL",
    notes="Westinghouse tensile-tested about 50 specimens each of AM 316 and 718, unirradiated and irradiated in MITR, at RT and 572 F (the deck does not split the 50 between the two). NSUF data on LPBF 718 at about 1 dpa in ATR also exist (nuclear field file). NSUF's rapid turnaround experiments exclude MITR, ATR and HFIR irradiations, so NSUF access means a CINR award, about 13 months from letter of intent to award in FY2026 (not in the days).")
add(P, "N1-M06", "material", "test", "G3", "", "Strut and mesh mechanics: strut tensile, mesh crush and lateral impact (a debris-impact surrogate)",
    "lab method", 20, "specimen", route="strut-scale data set", rate="R-TEN", days=(20, 45), where="BYU+outside", lab=f"{BYU_FRAMES}",
    deps="N1-P04", source="NUC-ANCHORS; BYU-EQUIP")
add(P, "N1-M07", "material", "test", "G3", "", "High-cycle fatigue of mesh struts (flow-induced vibration)", "ASTM E466 (by analogy)", 12, "specimen",
    24, 12, 6, "strut-scale data set", rate="R-HCF", days=(30, 90), where="BYU+outside", lab=f"{BYU_FRAMES}", deps="N1-P04",
    source="ASTM-E739; BYU-EQUIP")
add(P, "N1-M08", "material", "test", "G3", "", "Chemistry of printed material, including Co against the 0.05 wt % planning limit (1 per build)", "fuel vendor spec; ICP; ASTM E1019", 3, "sample",
    route="spec acceptance", rate="R-CHEM", days=(10, 25), where="BYU+outside", lab=BYU_CHEM, deps="N1-P04", source="ORNL-SPR-2021-2093; EPRI-NP-2681; VTT-2020; BYU-EQUIP")
add(P, "N1-M09", "material", "test", "G3", "", "Density, porosity and microstructure", "ASTM B311; ASTM E1245", 6, "specimen", route="process control",
    rate="R-MET", days=(10, 25), where="BYU", lab=BYU_MET, deps="N1-P04", source="WEC-ML20344A013; BYU-EQUIP")
# N1-T01 is sized on the field file's grade C AMBN and on Westinghouse's own machine, an EOS M 290: one nozzle fills a
# plate, so the three nozzles take three builds, each far longer than the 10-40 machine hours behind R-BUILD.
add(P, "N1-T01", "part", "build", "G4", "", "Build test nozzles: 3 full bottom nozzles plus filter strips", "fuel vendor process spec", 3, "build",
    route="qualification articles", cost=(40500, 159000),
    method="estimate: 3 build x $11,500-45,000 + $6,000-24,000 fixed, sized on the nuclear field file's grade C AMBN (214.0 x 214.0 x "
           "70.0 mm, 577.7 cm3, 4.7 kg of Alloy 718) on Westinghouse's EOS M 290 (250 x 250 x 325 mm, ML23324A243). One nozzle a build: "
           "standing on its legs, with its cell walls vertical, a second 214 mm square would need 428 mm of plate. On their sides three "
           "would fit (3 x 70 mm), but the 10.4 mm cells would then print as flat, unsupported roofs (judgment). A build is about 75 mm "
           "tall with supports: 1,875 layers of 40 um at 8-12 s of recoating each (4-6 h), and 635 cm3 to expose (the nozzle plus 10 % "
           "for supports) at a third to two thirds of EOS's IN718 rate on the M 290 at 40 um, 4.2 mm3/s (63-126 h); so 70-140 machine "
           "hours with warm-up and cool-down, at R-BUILD's $150-300/h, plus $1,000-3,000 for about 5 kg of powder, the plate and removal. "
           "R-BUILD's 10-40 hours suit coupon and small-part builds, not a full nozzle. Fixed part: a HIP or stress-relief run and a "
           "solution-and-age run for the 3 nozzles as one lot (2 x R-HIP, $3,000-12,000) and machining of the leg seats, alignment-pin "
           "holes and thimble-screw bosses ($1,000-4,000 a nozzle, judgment). Days (judgment): three builds back to back on the one "
           "machine, each 3-6 days of machine time plus 1-2 days of cool-down, stress relief and removal (12-24 days), HIP and heat "
           "treatment (7-21 days with the vendor's queue), machining (7-21 days) and the machine's queue",
    days=(30, 80), where="outside",
    lab="the fuel vendor's production machine (sized on Westinghouse's EOS M 290); heat treatment and machining vendors",
    deps="N1-P04; N1-M02", source="NUC-AMBN; WEC-ML23324A243; EOS-IN718; RATES",
    notes="Westinghouse 'owns one (1) EOS M 290 machine for printing in metal with access to additional machines at the same facility' (ML23324A243, 2023). The slides name no larger machine and no other public source found here does, so the plan stays on the M 290. A larger plate would not help much: a 400 x 400 mm plate (EOS M 400-4) also takes only one 214 mm nozzle, and two need a plate at least 428 mm long. The filter strips go in the plate's margins. The nozzle's height (68 mm in the model) is an estimate, +-15 mm, and the build time moves with it.")
add(P, "N1-T02", "part", "inspection", "G4", 1, "CT and dimensional inspection of each nozzle: strut diameters within about 10 %, mesh openings",
    "ASTM E1570; fuel vendor drawing", 3, "part", route="every article", rate="R-CT-L", days=(10, 30), where="outside",
    lab="industrial CT lab (the nozzle is 214 mm square)", deps="N1-T01", source="NUC-AMBN; NUC-ANCHORS")
add(P, "N1-T03", "part", "inspection", "G4", 2, "Dye penetrant and visual inspection; 50x microstructure of a witness section", "ASTM E165; ASTM E1417",
    3, "part", route="every article", cost=(900, 6000), method="estimate: 3 parts x $300-2,000 for penetrant, visual and a section (judgment)",
    days=(3, 10), where="BYU+outside", lab=f"{BYU_MET}; NDT vendor", deps="N1-T02", source="WEC-ML20344A013")
add(P, "N1-T04", "part", "test", "G4", 3, "Mechanical tests of the nozzle: axial load (handling and holddown), lateral bending, thimble-screw joint",
    "fuel vendor test procedure", 3, "article", route="fuel vendor qualification", rate="R-STATIC", days=(15, 45), where="BYU+outside",
    lab="BYU 100 kip Landmark frame with a fixture for development; the vendor's lab for the record", deps="N1-T03",
    source="WEC-ML20344A013; BYU-EQUIP", notes="Westinghouse ran axial pull, lateral bending and weld tests on its printed thimble plugging device.")
add(P, "N1-T05", "part", "test", "G4", 4, "Pressure drop (loss coefficient) of the nozzle in a hydraulic flow loop at PWR Reynolds numbers",
    "fuel vendor hydraulic test procedure", 1, "campaign", route="fuel vendor qualification", rate="R-FLOWLOOP", days=(60, 180),
    where="outside", lab="the fuel vendor's hydraulic loop, or a national-lab loop such as KAERI's PLUTO or CEA's HERMES (README, 'A flow loop for N1')",
    deps="N1-T04", source="WEC-AMBN; KAERI-1992; KAERI-PLUTO-2006; KAERI-PLUTO-2014; KAERI-LOOP-2006; CEA-HERMES",
    notes="The AMBN's mesh filters particles up to 13 times smaller, with a pressure drop equal to existing bottom nozzles (flysheet). A full-size loop such as KAERI's PLUTO runs to 1,400 m3/h at up to 3 MPa and 210 C; KAERI's earlier 500 m3/h loop measured a 17x17 assembly's pressure drop at 60, 80 and 120 C.")
add(P, "N1-T06", "part", "test", "G4", 5, "Debris capture efficiency with standard debris sets", "fuel vendor debris test procedure", 1, "campaign",
    route="fuel vendor qualification", rate="R-DEBRIS", days=(30, 90), where="outside", lab="the fuel vendor's debris loop or a hydraulics lab",
    deps="N1-T05", source="WEC-AMBN; NUC-AMBN; KAERI-1992; KEPCO-NF-2018",
    notes="Westinghouse's small-debris tests: debris resistance from 65 % to 96 %. A public method (KEPCO Nuclear Fuel, 2018): a full-array assembly at room temperature, 51 groups of wire, plate and ball debris, at most 8 objects per run, repeated until each group's efficiency is within 5 % at 95 % confidence; by its formula that is about 290-385 objects per group for efficiencies of 50-75 % (this plan's arithmetic).")
add(P, "N1-T07", "part", "test", "G4", 6, "Full-assembly flow endurance: flow-induced vibration and fretting wear of the rods at the nozzle",
    "fuel vendor test procedure", 1, "campaign", route="fuel vendor qualification", rate="R-FIV", days=(60, 180), where="outside",
    lab="the fuel vendor's full-scale loop (or KAERI's PLUTO or CEA's HERMES, which run vibration and wear tests)", deps="N1-T06", source="IAEA-NF-T-2.5; KAERI-PLUTO-2006; CEA-HERMES",
    notes="Of PWR fuel failures with an identified mechanism in 2011-2015, debris caused 33.7 % and grid-to-rod fretting 57.9 % (IAEA NF-T-2.5, Table 3).")
add(P, "N1-T08", "part", "test", "G4", 7, "GSI-191 in-vessel test: fibrous and particulate debris head loss at the core inlet with the new nozzle",
    "NRC GSI-191 in-vessel downstream effects", 1, "campaign", route="licensing support", rate="R-GSI191", days=(60, 180), where="outside",
    lab="the fuel vendor's or owners' group's test loop (Westinghouse ran the PWROG's fuel-assembly tests in its own loop in Churchill, PA; AREVA ran others)",
    deps="N1-T06", source="NUC-QUAL; WEC-ML20344A013; WCAP-17057",
    notes="Westinghouse's 2020 plan for licensing 4 to 8 lead test assembly AM bottom nozzles under 50.59 said its licensing support would include GSI-191 testing, coordinated with the NRC (ML20344A013). The PWROG's fuel-assembly tests used a full-area, partial-height assembly, added fiber until the pressure drop became unacceptable, and took 46 tests to set the fiber limit for Westinghouse fuel; all Westinghouse fuel filters then shared one debris-load criterion, which a finer filter has to show it still meets (WCAP-17057-NP).")
add(P, "N1-T09", "part", "review", "G5", "", "10 CFR 50.59 evaluation and lead-use package (fuel vendor and utility), coordinated with the NRC",
    "10 CFR 50.59; plant Technical Specifications (lead assemblies); NRC AMT guidance", 1, "package", route="10 CFR 50.59 with lead use assemblies",
    rate="R-REVIEW", days=(60, 180), where="outside", lab="fuel vendor licensing and the utility", deps="N1-T07; N1-T08; N1-M03; N1-M05; N1-M06; N1-M07; N1-M08; N1-M09",
    source="10CFR50.59; NRC-AMT; NRC-LTA-2019; NUC-QUAL; WEC-AMBN")
add(P, "N1-T10", "part", "build", "G5", 8, "Fabricate and insert lead use assemblies (the AMBN: 8 at two US utilities from spring 2024)",
    "fuel vendor fabrication and QA (10 CFR 50 Appendix B)", 8, "nozzle", route="lead use assemblies", rate="R-LUAFAB", days=(90, 365),
    where="outside", lab="the fuel vendor (one nozzle per EOS M 290 build) and the utility, at a refueling outage", deps="N1-T09",
    source="WEC-AMBN; NUC-QUAL; NRC-LTA-2019; NUC-AMBN; WEC-ML23324A243",
    notes="Days: waiting for the plant's next refueling outage (estimate). Fabrication fits inside that wait: 8 builds back to back on one M 290 at N1-T01's 4-8 days a build take 32-64 days, plus heat treatment, machining and inspection. R-LUAFAB is sized on the part, as N1-T01 is.")
add(P, "N1-T11", "part", "inspection", "G5", 9, "Lead use: operation with poolside inspection at refueling outages (AMBN: four examined in fall 2025 and reinserted)",
    "fuel vendor LUA inspection plan", 2, "campaign", route="lead use assemblies", rate="R-POOLSIDE", days=(540, 1460), where="outside",
    lab="the fuel vendor's poolside inspection crew at the utility", deps="N1-T10", source="WEC-AMBN; ORNL-TM-2021-2210",
    notes="Days: one or two fuel cycles of 18-24 months (estimate). For comparison, four printed channel fasteners (fuel-assembly hardware) went into Browns Ferry for three full cycles (six years, April 2021 to April 2027) before examination at ORNL, which calls them the first printed safety-related parts to go into a nuclear reactor (ORNL/TM-2021/2210, section 2.5.2).")
add(P, "N1-T12", "part", "review", "G5", "", "Region-reload readiness review (Westinghouse targets 2028, four years after the first lead use assemblies)",
    "fuel vendor design review; 10 CFR 50.59", 1, "package", route="region reload", rate="R-REVIEW", days=(60, 180), where="outside",
    lab="fuel vendor and utility", deps="N1-T11", source="WEC-AMBN; NUC-ANCHORS")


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
            w.writerow([k, r["unit"], r["out"][0], r["out"][1], b[0], b[1], r["what"], r["basis"]])


def check():
    ids = {r["row_id"] for r in ROWS}
    assert len(ids) == len(ROWS), "duplicate row_id"
    for r in ROWS:
        for d in filter(None, (x.strip() for x in r["depends_on"].split(";"))):
            assert d in ids, f"{r['row_id']} depends on unknown {d}"
            assert d.split("-")[0] == r["row_id"].split("-")[0], f"{r['row_id']} depends on another part's row {d}"
        for key in filter(None, (x.strip() for x in r["source"].split(";"))):
            assert key in SOURCES, f"{r['row_id']}: unknown source key {key}"
        assert r["level"] in {"material", "process", "part"}
        assert r["gate"] in GATES, r["row_id"]
        assert r["byu_or_outside"] in {"BYU", "outside", "BYU+outside"}
        assert r["cost_low_usd"] <= r["cost_high_usd"] and r["days_low"] <= r["days_high"], r["row_id"]
        assert r["estimate_method"].lower().startswith(("estimate", "published")), f"{r['row_id']}: label the estimate"
    for p in dict.fromkeys(r["part_id"] for r in ROWS):
        gates = {r["gate"] for r in ROWS if r["part_id"] == p}
        assert gates == set(GATES), f"{p}: gates {sorted(gates)}"
        seqs = sorted(int(r["sequence"]) for r in ROWS if r["part_id"] == p and r["sequence"] != "")
        assert seqs == list(range(1, len(seqs) + 1)), f"{p}: sequence {seqs}"


if __name__ == "__main__":
    check()
    write()
    print(f"{len(ROWS)} rows for {len({r['part_id'] for r in ROWS})} parts -> {HERE / 'test_matrix.csv'}")
