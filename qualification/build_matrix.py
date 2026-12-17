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
    "R-POWDER": dict(unit="powder lot", out=(800, 2500), byu=(150, 500),
                     what="powder lot characterization: chemistry (ICP-OES), O/N/H by inert gas fusion, PSD by laser diffraction, Hall flow, apparent and tap density, SEM morphology"),
    "R-BUILD": dict(unit="build", out=(3000, 12000), byu=(150, 600),
                    what="one LPBF build of specimens or parts at a service bureau (machine time, powder, plate, removal); BYU column is an FT-1 build (argon, powder, labor)"),
    "R-HIP": dict(unit="furnace or HIP run", out=(1500, 6000), byu=(100, 400),
                  what="HIP run, or vacuum stress relief / solution heat treatment, at a heat-treat vendor"),
    "R-TEN": dict(unit="specimen", out=(250, 600), byu=(60, 200),
                  what="room-temperature tensile, ASTM E8/E8M, with specimen machining"),
    "R-TEN-ET": dict(unit="specimen", out=(450, 1000), byu=(150, 400),
                     what="elevated-temperature tensile, ASTM E21"),
    "R-TEN-CRYO": dict(unit="specimen", out=(800, 2500), byu=None,
                       what="tensile at 77 K in liquid nitrogen (ASTM E8 in a cryostat); 20 K or 4 K (ASTM E1450) costs more"),
    "R-CBS": dict(unit="specimen", out=(300, 700), byu=(80, 250),
                  what="compression (E9), pin bearing (E238) or shear (B769)"),
    "R-HCF": dict(unit="specimen", out=(600, 1800), byu=(150, 500),
                  what="high-cycle fatigue, ASTM E466, to 1e7-cycle runout"),
    "R-LCF": dict(unit="specimen", out=(900, 2500), byu=(250, 700),
                  what="strain-controlled low-cycle fatigue, ASTM E606"),
    "R-KIC": dict(unit="specimen", out=(1200, 3500), byu=(300, 900),
                  what="fracture toughness, ASTM E399 or E1820"),
    "R-FCGR": dict(unit="specimen", out=(2500, 6000), byu=(600, 1500),
                   what="fatigue crack growth rate, ASTM E647"),
    "R-CREEP": dict(unit="specimen", out=(1500, 6000), byu=None,
                    what="creep or stress rupture, ASTM E139"),
    "R-OX": dict(unit="coupon", out=(500, 2000), byu=None,
                 what="cyclic oxidation or hot corrosion coupon, about 1,000 h in a furnace"),
    "R-CHEM": dict(unit="sample", out=(250, 700), byu=(60, 200),
                   what="chemistry of printed material: ICP-OES or ICP-MS elements, O/N/H by inert gas fusion, C/S by combustion (BYU does elements only)"),
    "R-MET": dict(unit="specimen", out=(250, 700), byu=(60, 200),
                  what="density (Archimedes, B311) plus metallography: porosity and lack-of-fusion image analysis (E1245), microstructure, grain size (E112), hardness"),
    "R-CT-C": dict(unit="coupon scan", out=(300, 1200), byu=None,
                   what="micro-CT of a coupon or small part (ASTM E1570)"),
    "R-CT-P": dict(unit="part", out=(500, 2500), byu=None,
                   what="industrial CT of a small part (under about 100 mm), ASTM E1570/E1695, with porosity and dimensional analysis"),
    "R-CT-L": dict(unit="part", out=(2000, 8000), byu=None,
                   what="industrial CT of a large part (about 300 mm, such as the half-ESPA tank)"),
    "R-HEE": dict(unit="specimen", out=(2000, 6000), byu=None,
                  what="hydrogen environment embrittlement: tensile or disk rupture in high-pressure hydrogen (ASTM G142, F1459)"),
    "R-LOX": dict(unit="sample", out=(500, 1500), byu=None,
                  what="oxygen compatibility: mechanical impact in LOX (NASA-STD-6001 Test 13A) and promoted ignition (Test 17)"),
    "R-PROOF": dict(unit="unit", out=(1000, 4000), byu=None,
                    what="hydrostatic proof test with hold, per unit"),
    "R-LEAK": dict(unit="unit", out=(500, 2500), byu=None,
                   what="helium mass-spectrometer leak test (ASTM E499/E1603)"),
    "R-BURST": dict(unit="unit", out=(3000, 12000), byu=None,
                    what="hydrostatic burst test, hold at design burst and optionally to failure"),
    "R-CYCLE": dict(unit="unit", out=(8000, 30000), byu=None,
                    what="pressure cycling, about 1,000 cycles"),
    "R-TCYC": dict(unit="campaign", out=(4000, 15000), byu=None,
                   what="thermal cycling of a component in an ambient-pressure thermal chamber, about 12 cycles, instrumented"),
    "R-VIB": dict(unit="unit", out=(10000, 40000), byu=None,
                  what="random vibration on a shaker, three axes, with fixture design and fabrication"),
    "R-TVAC": dict(unit="campaign", out=(15000, 60000), byu=None,
                   what="thermal vacuum cycling of a component (chamber days, instrumentation)"),
    "R-HOTFIRE": dict(unit="campaign", out=(250000, 1500000), byu=None,
                      what="hot-fire campaign of a 1,000-2,000 lbf LOX/H2 or LOX/CH4 injector (stand time, propellants, crew); placeholder until sourced"),
    "R-COLDFLOW": dict(unit="unit", out=(3000, 8000), byu=(500, 2000),
                       what="water cold-flow calibration of an injector or nozzle (flow coefficient per circuit, patternation)"),
    "R-FLOWCAL": dict(unit="unit", out=(300, 1500), byu=(100, 400),
                      what="fuel-nozzle acceptance flow check: flow number and spray pattern"),
    "R-RIG": dict(unit="campaign", out=(300000, 2000000), byu=None,
                  what="combustor sector rig campaign for a fuel nozzle (ignition, lean blowout, emissions, pattern factor)"),
    "R-COKE": dict(unit="campaign", out=(100000, 600000), byu=None,
                   what="fuel coking and thermal cycling durability rig"),
    "R-ENGINE": dict(unit="campaign", out=(2000000, 20000000), byu=None,
                     what="engine certification tests that cover the nozzle (14 CFR 33.87 150-h endurance, 33.90 initial maintenance inspection, teardown); the nozzle's share of an engine program is not separable"),
    "R-FAI": dict(unit="part number", out=(1500, 6000), byu=(300, 1500),
                  what="first article inspection (AS9102) with CMM or CT metrology"),
    "R-STATIC": dict(unit="article", out=(3000, 15000), byu=(800, 4000),
                     what="static limit and ultimate load test of a small bracket, fixture included"),
    "R-PARTFAT": dict(unit="article", out=(8000, 40000), byu=(2000, 10000),
                      what="constant-amplitude or spectrum fatigue test of a small part to 2-4 design lives, fixture included"),
    "R-VNA": dict(unit="session", out=(1000, 5000), byu=None,
                  what="return loss (S11) with a VNA and WR-08 frequency extenders, 90-140 GHz"),
    "R-RANGE": dict(unit="campaign", out=(5000, 30000), byu=None,
                    what="millimeter-wave antenna range: gain and far-field patterns at 118.75 GHz"),
    "R-ROUGH": dict(unit="part", out=(200, 800), byu=(50, 200),
                    what="surface roughness (Ra, Sa) by stylus or focus-variation profilometry"),
    "R-POD": dict(unit="study", out=(40000, 200000), byu=None,
                  what="CT technique qualification with a probability-of-detection study on seeded-flaw specimens (MIL-HDBK-1823A)"),
    "R-REVIEW": dict(unit="package", out=(30000, 250000), byu=None,
                     what="engineering analysis, data package and review by the certifying authority (200-1,000 h at $150-250/h)"),
}

# ---------------------------------------------------------------------------------------------
# Sources (key -> title, url). Standards are cited by designation; URLs go to the issuing body's page.
# ---------------------------------------------------------------------------------------------
SOURCES = {
    "NASA-STD-6030": ("NASA-STD-6030, Additive Manufacturing Requirements for Spaceflight Systems (2021)", "https://standards.nasa.gov/standard/NASA/NASA-STD-6030"),
    "NASA-STD-6033": ("NASA-STD-6033, Additive Manufacturing Requirements for Equipment and Facility Control (2021)", "https://standards.nasa.gov/standard/NASA/NASA-STD-6033"),
    "MSFC-SPEC-3717": ("MSFC-SPEC-3717, Specification for Control and Qualification of Laser Powder Bed Fusion Metallurgical Processes (2017)", "https://standards.nasa.gov/standard/MSFC/MSFC-SPEC-3717"),
    "NASA-STD-5012": ("NASA-STD-5012, Strength and Life Assessment Requirements for Liquid-Fueled Space Propulsion System Engines", "https://standards.nasa.gov/standard/NASA/NASA-STD-5012"),
    "NASA-STD-5019": ("NASA-STD-5019A, Fracture Control Requirements for Spaceflight Hardware", "https://standards.nasa.gov/standard/NASA/NASA-STD-5019"),
    "NASA-STD-5009": ("NASA-STD-5009B, Nondestructive Evaluation Requirements for Fracture Critical Metallic Components", "https://standards.nasa.gov/standard/NASA/NASA-STD-5009"),
    "NASA-STD-5001": ("NASA-STD-5001, Structural Design and Test Factors of Safety for Spaceflight Hardware", "https://standards.nasa.gov/standard/NASA/NASA-STD-5001"),
    "NASA-STD-6016": ("NASA-STD-6016, Standard Materials and Processes Requirements for Spacecraft", "https://standards.nasa.gov/standard/NASA/NASA-STD-6016"),
    "NASA-STD-6001": ("NASA-STD-6001, Flammability, Offgassing, and Compatibility Requirements and Test Procedures", "https://standards.nasa.gov/standard/NASA/NASA-STD-6001"),
    "GEVS": ("GSFC-STD-7000, General Environmental Verification Standard (GEVS)", "https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000"),
    "AFSPCMAN-91-710": ("AFSPCMAN 91-710 Vol. 3, Range Safety User Requirements, ch. 12 flight hardware pressure systems", "https://www.e-publishing.af.mil/"),
    "AIAA-S-080": ("ANSI/AIAA S-080, Space Systems: Metallic Pressure Vessels, Pressurized Structures, and Pressure Components", "https://arc.aiaa.org/"),
    "MMPDS": ("Metallic Materials Properties Development and Standardization (MMPDS), ch. 9 statistical guidelines", "https://www.mmpds.org/"),
    "CMH-17": ("CMH-17 Composite Materials Handbook, vol. 1 ch. 8 (B-basis sampling and equivalence), used here as the analog for reduced metal AM sampling", "https://www.cmh17.org/"),
    "ASTM-E739": ("ASTM E739, Practice for Statistical Analysis of Linear or Linearized Stress-Life and Strain-Life Fatigue Data (replication guidance)", "https://www.astm.org/"),
    "14CFR25.613": ("14 CFR 25.613, Material strength properties and material design values", "https://www.ecfr.gov/current/title-14/section-25.613"),
    "14CFR33": ("14 CFR Part 33, Airworthiness Standards: Aircraft Engines (33.15, 33.19, 33.63, 33.64, 33.87, 33.90, 33.91)", "https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-33"),
    "AC-33.15-3": ("FAA AC 33.15-3, additive manufacturing material and process guidance for engine parts (to be verified)", "https://www.faa.gov/regulations_policies/advisory_circulars"),
    "AC-20-107B": ("FAA AC 20-107B, Composite Aircraft Structure (building-block approach, used by analogy)", "https://www.faa.gov/regulations_policies/advisory_circulars"),
    "EASA-CM-S-008": ("EASA CM-S-008, Additive Manufacturing (certification memorandum)", "https://www.easa.europa.eu/"),
    "MIL-STD-1530": ("MIL-STD-1530D, Aircraft Structural Integrity Program (ASIP)", "http://everyspec.com/MIL-STD/MIL-STD-1500-1599/"),
    "EZ-SB-19-01": ("AFLCMC/EZ Structures Bulletin EZ-SB-19-01, Durability and Damage Tolerance Certification for Additive Manufacturing of Aircraft Structural Metallic Parts (2019)", ""),
    "MIL-HDBK-516": ("MIL-HDBK-516C, Airworthiness Certification Criteria", "http://everyspec.com/MIL-HDBK/MIL-HDBK-0500-0599/"),
    "DODI-5000.93": ("DoDI 5000.93, Use of Additive Manufacturing in the DoD (2021)", "https://www.esd.whs.mil/Directives/issuances/dodi/"),
    "ECSS-Q-ST-70-80C": ("ECSS-Q-ST-70-80C, Processing and quality assurance requirements for metallic powder bed fusion technologies for space applications (2021)", "https://ecss.nl/"),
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
    "ARCONIC-AMD": ("Arconic 3D prints part for Airbus production aircraft (Aerospace Manufacturing and Design, 2017): non-load-bearing pylon part, Ti-6Al-4V LPBF, machined", "https://aerospacemanufacturinganddesign.com/article/arconic-3d-prints-part-for-airbus-production-aircraft"),
    "AF-F22": ("First metallic 3D printed part installed on F-22 (U.S. Air Force, 2019)", "https://www.af.mil/News/Article-Display/Article/1734558/first-metallic-3d-printed-part-installed-on-f-22/"),
    "NIST-HORN": ("Assessment of a 3D printed aluminum corrugated feed horn at 118.7503 GHz (NIST, 2017)", "https://www.nist.gov/publications/assessment-3d-printed-aluminum-corrugated-feed-horn-1187503-ghz"),
    "IEEE-HORN": ("An All-Metal, 3-D-Printed CubeSat Feed Horn, IEEE Antennas and Propagation Magazine 59(2), 2017", "https://doi.org/10.1109/MAP.2017.2655574"),
    "CATALOG": ("aerospace-am-reference-parts catalog.csv and the part's RECONSTRUCTION.md (requirements, certification and test history)", "https://github.com/vertical-cloud-lab/aerospace-am-reference-parts"),
    "BYU-EQUIP": ("DAL characterization equipment: genesis-mission-proposal/flaime-genesis-proposal.tex, Appendices 2 and 3 (BYU 100 kip Landmark and 20 kip 809 axial-torsional frames, Instron SI-1D3 impact, microhardness, Microscopy Center SEM/EDS/EBSD, XRD, ICP-MS, metallography lab, Keyence VHX-7000; U of U Versa 620 CT)", "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/main/genesis-mission-proposal/flaime-genesis-proposal.tex"),
    "FT1-MODULES": ("FT-1 build modules for sub-size E8 bars in both orientations (DAL PR 562)", "https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/562"),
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


# Specimen-count conventions for strength properties (see README, "Specimen counts"):
#   A-basis: 100 per orientation (MMPDS direct computation), B-basis: 30 per orientation (nonparametric
#   minimum 29, CMH-17 robust-sampling analog), equivalence: 10 per orientation from 2-3 builds.
def strength_counts(orients):
    return 100 * orients, 30 * orients, 10 * orients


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
# Route: NASA-STD-6030 Class A part (catastrophic failure; internal passages = high AM risk).
# =============================================================================================
P = "P1-injector"
S_P1 = "NASA-STD-6030; NASA-STD-6033; NASA-STD-5012; NASA-STD-5019; NASA-STD-6016; AMS7000; ASTM-F42; NASA-1.2K; CATALOG"
add(P, "P1-M01", "material", "test", "G1", "", "Powder lot acceptance (3 lots)",
    "AMS 7001; ASTM F3056 chemistry; ISO/ASTM 52907; ASTM B822, B213, B212, B527; ASTM E1019 (O/N)",
    3, "powder lot", route="spec acceptance", rate="R-POWDER", days=(10, 25), where="BYU+outside",
    lab=f"BYU: SEM morphology, ICP-MS, SEM image PSD; outside: O/N/H, laser-diffraction PSD, Hall flow", source="AMS7000; ASTM-F42; BYU-EQUIP",
    notes="Three lots so lot-to-lot variation enters the design values.")
add(P, "P1-P01", "process", "process", "G2", "", "Machine qualification (IQ/OQ/PQ): laser power, spot, scanner, gas flow, artifacts",
    "NASA-STD-6033; AMS 7032; ISO/ASTM 52941; ISO/ASTM 52902 artifacts", 1, "machine", route="machine qualification",
    cost=(15000, 60000), method="estimate: calibration services and instruments, two artifact builds and their measurement (judgment)",
    days=(20, 60), where="outside", lab="production LPBF machine at a qualified service bureau (FT-1 is a development machine for AlSi10Mg and 316L)",
    source="NASA-STD-6033; AMS7032; ASTM-F42")
add(P, "P1-P02", "process", "build", "G2", "", "Qualified material process (QMP) builds: parameters frozen, specimens across the plate",
    "NASA-STD-6033 QMP; MSFC-SPEC-3717 (predecessor); AMS 7003", 4, "build", route="QMP qualification",
    rate="R-BUILD", days=(15, 45), where="outside", lab="production LPBF machine (service bureau)", deps="P1-P01; P1-M01",
    source="NASA-STD-6033; MSFC-SPEC-3717; AMS7003", notes="Placeholder count: four builds; the NASA-STD-6033 build count is being checked.")
add(P, "P1-P03", "process", "process", "G2", "", "Stress relief, HIP and solution anneal of QMP builds",
    "AMS 7000 heat treatment; ASTM F3301; AMS 2774 (nickel alloy heat treatment)", 2, "furnace or HIP run", route="QMP qualification",
    rate="R-HIP", days=(15, 40), where="outside", lab="HIP and vacuum heat-treat vendor", deps="P1-P02", source="AMS7000; ASTM-F42")
nA, nB, nR = strength_counts(3)
add(P, "P1-M02", "material", "test", "G3", "", "Room-temperature tensile, XY, Z and 45 deg",
    "ASTM E8/E8M; NASA-STD-6030 material property suite (MPS); MMPDS ch. 9", nB, "specimen", nA, nB, nR, "B-basis",
    rate="R-TEN", days=(20, 45), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB} for record data", deps="P1-P03",
    source="NASA-STD-6030; MMPDS; CMH-17; BYU-EQUIP", notes="Reduced route: equivalence to NASA's or AMS 7000 IN625 data, 10 per orientation.")
add(P, "P1-M03", "material", "test", "G3", "", "Cryogenic tensile at 77 K (LOX posts), XY and Z",
    "ASTM E8 in LN2 cryostat; ASTM E1450 if tested at 20 K", 20, "specimen", 200, 60, 20, "indirect (ratio to RT)",
    rate="R-TEN-CRYO", days=(30, 75), where="outside", lab="cryogenic mechanical test lab (BYU has no cryostat on its frames)", deps="P1-P03",
    source="NASA-STD-6030; MMPDS; ASTM-METHODS", notes="Temperature curves by MMPDS indirect method: 10 per orientation paired with RT data. Ties to DAL issue 254 (cryo testing).")
add(P, "P1-M04", "material", "test", "G3", "", "Elevated-temperature tensile at 538 C (injector face), XY and Z",
    "ASTM E21", 20, "specimen", 200, 60, 20, "indirect (ratio to RT)", rate="R-TEN-ET", days=(25, 50), where="outside",
    lab="outside lab (BYU frames have no furnace listed)", deps="P1-P03", source="ASTM-METHODS; MMPDS")
nA, nB, nR = fatigue_counts(4)
add(P, "P1-M05", "material", "test", "G3", "", "High-cycle fatigue S-N, machined and as-built surface, XY and Z",
    "ASTM E466; ASTM E739", nB, "specimen", nA, nB, nR, "design allowables (E739)", rate="R-HCF", days=(35, 90),
    where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P1-P03", source="NASA-STD-6030; ASTM-E739; BYU-EQUIP",
    notes="Four S-N curves (2 surfaces x 2 orientations). As-built surface matters: the passages cannot be machined.")
nA, nB, nR = fatigue_counts(2)
add(P, "P1-M06", "material", "test", "G3", "", "Low-cycle fatigue (thermal strain range of the face), RT and 538 C",
    "ASTM E606; ASTM E739", nR * 2, "specimen", nA, nB, nR, "R&D level (E739)", rate="R-LCF", days=(30, 80), where="outside",
    lab=OUT_LAB, deps="P1-P03", source="NASA-STD-5012; ASTM-E739")
add(P, "P1-M07", "material", "test", "G3", "", "Fracture toughness and fatigue crack growth (fracture control)",
    "ASTM E399 or E1820; ASTM E647; NASA-STD-5019A", 12, "specimen", "n/a", "n/a", 12, "typical values for NASGRO",
    cost=(6 * 1200 + 6 * 2500, 6 * 3500 + 6 * 6000), method="estimate: 6 toughness x $1,200-3,500 + 6 crack-growth x $2,500-6,000 (R-KIC, R-FCGR)",
    days=(30, 75), where="outside", lab=OUT_LAB, deps="P1-P03", source="NASA-STD-5019; ASTM-METHODS; RATES",
    notes="3 per orientation x 2 orientations for each method; mean curves feed fracture analysis, not A/B values.")
add(P, "P1-M08", "material", "test", "G3", "", "Hydrogen environment embrittlement of printed IN625 (GH2 side)",
    "NASA-STD-6016 hydrogen compatibility; ASTM G142 or F1459", 8, "specimen", route="screening against wrought",
    rate="R-HEE", days=(45, 120), where="outside", lab="high-pressure hydrogen test facility (NASA WSTF or MSFC, Sandia, or commercial)",
    deps="P1-P03", source="NASA-STD-6016; ASTM-METHODS", notes="4 printed + 4 wrought controls.")
add(P, "P1-M09", "material", "test", "G3", "", "LOX compatibility: mechanical impact and promoted ignition",
    "NASA-STD-6001 Tests 13A and 17", 30, "sample", route="screening", rate="R-LOX", fixed=(5000, 15000),
    days=(45, 120), where="outside", lab="NASA White Sands Test Facility or a commercial oxygen lab", deps="P1-P03",
    source="NASA-STD-6001; NASA-STD-6016", notes="Printed surfaces are rougher than wrought; NASA-STD-6001 Test 13A uses 20 samples.")
add(P, "P1-M10", "material", "test", "G3", "", "Chemistry of printed material, O/N pickup",
    "AMS 7000 limits; ASTM E1019; ICP-OES", 6, "sample", route="spec acceptance", rate="R-CHEM", days=(10, 25),
    where="BYU+outside", lab=BYU_CHEM, deps="P1-P03", source="AMS7000; BYU-EQUIP")
add(P, "P1-M11", "material", "test", "G3", "", "Density, porosity and microstructure (metallography)",
    "ASTM B311; ASTM E1245; ASTM E112; ASTM E3/E407", 12, "specimen", route="process control", rate="R-MET",
    days=(7, 20), where="BYU", lab=BYU_MET, deps="P1-P03", source="NASA-STD-6030; BYU-EQUIP")
add(P, "P1-P04", "process", "test", "G2", "", "Process control reference distribution (PCRD) and witness specimens per build",
    "NASA-STD-6030 witness testing and PCRD", 24, "specimen", route="process control", rate="R-TEN", days=(15, 35),
    where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P1-P03", source="NASA-STD-6030; BYU-EQUIP",
    notes="Placeholder: 4 tensile + 2 density/metallography blanks on each of 4 builds; count being checked against NASA-STD-6030.")
add(P, "P1-P05", "process", "process", "G2", "", "Internal-passage finishing qualification (abrasive flow or chemical milling) and roughness",
    "NASA-STD-6030 (surface finish for fatigue and flow); ISO 21920 / ASME B46.1 roughness", 6, "coupon", route="process qualification",
    cost=(5000, 20000), method="estimate: finishing vendor trials on 6 channel coupons plus roughness and CT checks (judgment)",
    days=(20, 45), where="BYU+outside", lab=f"finishing vendor; roughness on BYU Keyence; CT at {UOU_CT}", deps="P1-P02",
    source="NASA-STD-6030; BYU-EQUIP")
add(P, "P1-P06", "process", "test", "G2", "", "CT technique qualification and probability-of-detection study",
    "NASA-STD-5009B special NDE; ASTM E1570, E1695, E3166; MIL-HDBK-1823A", 1, "study", route="special NDE",
    rate="R-POD", days=(60, 150), where="outside", lab=f"industrial CT lab; coupons can be scanned at {UOU_CT}", deps="P1-P02",
    source="NASA-STD-5009; ASTM-F42", notes="Seeded-flaw coupons with about 60 flaws give a POD curve; Class A parts need a demonstrated flaw size.")
add(P, "P1-T01", "part", "build", "G4", "", "Build the pre-production article and three qualification injectors",
    "NASA-STD-6030 pre-production article and part production plan", 2, "build", route="qualification articles",
    rate="R-BUILD", fixed=(4000, 15000), days=(15, 40), where="outside", lab="production LPBF machine (service bureau)",
    deps="P1-P03; P1-P04", source="NASA-STD-6030")
add(P, "P1-T02", "part", "process", "G4", "", "Post-process articles: heat treatment, HIP, machining, passage finishing, cleaning",
    "AMS 7000; NASA-STD-6030", 4, "article", route="qualification articles", cost=(8000, 30000),
    method="estimate: one HIP and heat-treat lot plus machining and finishing of 4 articles (judgment)", days=(20, 45),
    where="outside", lab="HIP vendor and machine shop", deps="P1-T01; P1-P05", source="AMS7000; NASA-STD-6030")
add(P, "P1-T03", "part", "inspection", "G4", 1, "CT and first article inspection of each article (passages, trapped powder, dimensions)",
    "ASTM E1570; AS9102; NASA-STD-5009B", 4, "part", route="every article", rate="R-CT-P", fixed=(1500, 6000),
    days=(7, 21), where="outside", lab=f"industrial CT lab; {UOU_CT} for cut sections", deps="P1-T02; P1-P06",
    source="NASA-STD-5009; NASA-STD-6030")
add(P, "P1-T04", "part", "test", "G4", 6, "Pre-production article cut-up: metallography of posts, manifolds and face",
    "NASA-STD-6030 pre-production article evaluation", 1, "article", route="destructive", cost=(3000, 10000),
    method="estimate: sectioning and 10-20 metallographic mounts (R-MET), judgment", days=(10, 30), where="BYU",
    lab=BYU_MET, deps="P1-T03", source="NASA-STD-6030; BYU-EQUIP")
add(P, "P1-T05", "part", "test", "G4", 2, "Proof pressure and helium leak test of each circuit",
    "NASA-STD-5012 proof factors; ASTM E499", 3, "unit", route="every article", cost=(3 * 1500, 3 * 6500),
    method="estimate: 3 units x ($1,000-4,000 proof (R-PROOF) + $500-2,500 leak (R-LEAK))", days=(5, 15), where="outside",
    lab="hydrostatic and leak test lab", deps="P1-T03", source="NASA-STD-5012; RATES")
add(P, "P1-T06", "part", "test", "G4", 3, "Water cold-flow calibration: flow coefficient per circuit, element uniformity",
    "program-specific (NASA practice)", 3, "unit", route="every article", rate="R-COLDFLOW", days=(10, 30),
    where="BYU+outside", lab="BYU water-flow bench (would need building) or an outside flow lab", deps="P1-T05",
    source="NASA-1.2K")
add(P, "P1-T07", "part", "test", "G4", 4, "Hot-fire qualification campaign (starts and seconds to 2x or more the duty cycle)",
    "NASA-STD-5012; program qualification plan", 2, "unit", route="qualification", rate="R-HOTFIRE", days=(60, 180),
    where="outside", lab="NASA MSFC or Stennis test stand, or a commercial stand",
    deps="P1-T06; P1-M02; P1-M08; P1-M09", source="NASA-STD-5012; NASA-1.2K; NASA-2013-HOTFIRE",
    notes="Reference: two printed 1.2K units ran 11 mainstage tests in 2013, and the family logged over 7,000 s of hot fire. Cost is a placeholder until sourced.")
add(P, "P1-T08", "part", "inspection", "G4", 5, "Post-fire CT, flow re-check and sectioning of one unit",
    "NASA-STD-6030; NASA-STD-5012", 2, "unit", route="qualification", cost=(5000, 20000),
    method="estimate: 2 CT scans (R-CT-P) + 2 cold-flow checks (R-COLDFLOW) + one cut-up (R-MET)", days=(15, 40),
    where="BYU+outside", lab=f"industrial CT; {BYU_MET}", deps="P1-T07", source="NASA-STD-6030; RATES")
add(P, "P1-T09", "part", "review", "G5", "", "Qualification review: design values, structural and fracture assessment, M&P approval",
    "NASA-STD-6030 (AMCP, QMS, part production plan); NASA-STD-5019A; NASA-STD-6016 MUA", 1, "package", route="certification",
    rate="R-REVIEW", days=(30, 90), where="outside", lab="NASA or the launch-vehicle prime as certifying authority, with BYU preparing the package",
    deps="P1-T08; P1-T04; P1-M03; P1-M04; P1-M05; P1-M06; P1-M07; P1-M10; P1-M11", source="NASA-STD-6030; NASA-STD-5019; NASA-STD-6016")

# =============================================================================================
# P2-tank: SDL / Velo3D half-ESPA Ti-6Al-4V propellant tank (spacecraft propulsion; qualified 2024)
# Route: what SDL did and published (SDL-PRES, SDL-TANK): NASA-STD-6030 Class A1 part, fracture critical
# per NASA-STD-5019, pressure vessel per AFSPCMAN 91-710 Vol. 3 and AIAA S-080, GEVS environments. Material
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
    "NASA-STD-5009B; ASTM E1570; AS9102", 3, "part", route="every test tank", rate="R-CT-L", fixed=(1500, 6000), days=(10, 30),
    where="outside", lab="industrial CT lab", deps="P2-T02; P2-P04", source="SDL-PRES; NASA-STD-5009")
add(P, "P2-T04", "part", "test", "G4", 2, "Proof test at 1.5x MEOP (600 psi)",
    "AFSPCMAN 91-710 Vol. 3 ch. 12; AIAA S-080; NASA-STD-5001", 3, "unit", route="acceptance (every unit)", rate="R-PROOF",
    days=(3, 10), where="outside", lab="hydrostatic test lab", deps="P2-T03", source="SDL-PRES; AFSPCMAN-91-710; AIAA-S-080")
add(P, "P2-T08", "part", "test", "G4", 3, "Burst pressure hold at 2x MEOP (800 psi) on SN1, no deformation or leak",
    "AFSPCMAN 91-710 Vol. 3 ch. 12; AIAA S-080", 1, "unit", route="qualification", rate="R-BURST", days=(3, 10),
    where="outside", lab="hydrostatic burst cell", deps="P2-T04", source="SDL-PRES; AFSPCMAN-91-710; AIAA-S-080")
add(P, "P2-T07", "part", "test", "G4", 4, "Pressure cycling 50-400 psi, 80 cycles (4x mission safe life) on SN1",
    "AIAA S-080 qualification cycling; NASA-STD-5019A safe life", 1, "unit", route="qualification", rate="R-CYCLE", days=(5, 20),
    where="outside", lab="hydrostatic test lab", deps="P2-T08", source="SDL-PRES; AIAA-S-080; NASA-STD-5019")
add(P, "P2-T06", "part", "test", "G4", 5, "Random vibration at GEVS qualification level, 14.1 Grms, 3 axes, at MEOP with nitrogen, 70% water fill",
    "GSFC-STD-7000 (GEVS); launch-vehicle environment", 1, "unit", route="qualification", rate="R-VIB", days=(15, 45),
    where="outside", lab="environmental test lab with a shaker rated for a pressurized, water-filled tank", deps="P2-T07",
    source="GEVS; SDL-PRES")
add(P, "P2-T11", "part", "test", "G4", 6, "Thermal cycling, 12 cycles from -20 C to 80 C, at MEOP with nitrogen, 13 thermocouples",
    "GSFC-STD-7000 (GEVS) thermal; program-specific", 1, "unit", route="qualification", rate="R-TCYC", days=(7, 21),
    where="outside", lab="environmental test lab (thermal chamber)", deps="P2-T06", source="SDL-PRES; GEVS")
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
    "AFSPCMAN 91-710 Vol. 3 ch. 12; AIAA S-080; NASA-STD-5019A", 1, "unit", route="qualification (to failure)", cost=(5000, 18000),
    method="estimate: one burst-to-failure test (R-BURST) plus SEM fractography (R-MET)", days=(7, 25), where="BYU+outside",
    lab="hydrostatic burst cell; BYU Microscopy Center SEM for fractography", deps="P2-T04", source="SDL-PRES; SDL-TANK; BYU-EQUIP; RATES")
add(P, "P2-T10", "part", "review", "G5", "", "Range-safety and qualification data package (pressure system compliance, MSPSP inputs, launch-provider review)",
    "AFSPCMAN 91-710 Vol. 3 ch. 12; AIAA S-080; NASA-STD-6030; launch-provider payload requirements", 1, "package", route="certification", rate="R-REVIEW",
    days=(30, 120), where="outside", lab="launch range safety office, launch provider and the spacecraft customer, with BYU preparing the package",
    deps="P2-T09; P2-T12; P2-T13; P2-P05; P2-M02; P2-M03; P2-M04; P2-M06; P2-M07; P2-M10", source="AFSPCMAN-91-710; AIAA-S-080; NASA-STD-6030; SDL-PRES",
    notes="SDL: some launch providers accept AM tanks only by exception.")

# =============================================================================================
# P3-fuelnozzle: GE LEAP fuel nozzle tip (CoCr LPBF), print proxy the Delavan tip's exit end.
# Route: FAA Part 33 engine part. Planned: the OEM type-design route (statistically based minimums);
# the reduced route is PMA by test and computation (equivalence to the OEM part).
# =============================================================================================
P = "P3-fuelnozzle"
add(P, "P3-M01", "material", "test", "G1", "", "Powder lot acceptance (Co-28Cr-6Mo)",
    "ASTM F3213 / F75 chemistry; AMS 7002; ISO/ASTM 52907", 3, "powder lot", route="spec acceptance", rate="R-POWDER",
    days=(10, 25), where="BYU+outside", lab="BYU: SEM, ICP-MS; outside: O/N, PSD, flow", source="ASTM-F42; AMS7002; BYU-EQUIP")
add(P, "P3-P01", "process", "process", "G2", "", "Machine qualification", "AMS 7032; ISO/ASTM 52941; FAA AC 33.15-3 machine controls",
    1, "machine", route="machine qualification", cost=(15000, 60000), method="estimate: calibrations and artifact builds (judgment)",
    days=(20, 60), where="outside", lab="production LPBF machine at the part maker", source="AMS7032; AC-33.15-3")
add(P, "P3-P02", "process", "build", "G2", "", "Process qualification builds: key process variables frozen, process control plan",
    "AMS 7003; FAA AC 33.15-3", 5, "build", route="process qualification", rate="R-BUILD", days=(20, 50), where="outside",
    lab="production LPBF machine", deps="P3-P01; P3-M01", source="AMS7003; AC-33.15-3")
add(P, "P3-P03", "process", "process", "G2", "", "HIP and solution heat treatment of qualification builds",
    "ASTM F3301; OEM heat-treat spec", 3, "furnace or HIP run", route="process qualification", rate="R-HIP", days=(15, 40),
    where="outside", lab="HIP and vacuum heat-treat vendor", deps="P3-P02", source="ASTM-F42")
nA, nB, nR = strength_counts(3)
add(P, "P3-M02", "material", "test", "G3", "", "Room-temperature tensile, XY, Z and 45 deg",
    "ASTM E8/E8M; 14 CFR 33.15; FAA AC 33.15-3; MMPDS ch. 9 method", nA, "specimen", nA, nB, nR, "A-basis-like minimums (OEM type design)",
    rate="R-TEN", days=(30, 75), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P3-P03",
    source="14CFR33; AC-33.15-3; MMPDS; BYU-EQUIP", notes="Reduced route: PMA by test and computation, equivalence to the OEM part, 10 per orientation.")
add(P, "P3-M03", "material", "test", "G3", "", "Elevated-temperature tensile at two temperatures (about 650 and 870 C)",
    "ASTM E21", 40, "specimen", 400, 120, 40, "indirect (ratio to RT)", rate="R-TEN-ET", days=(30, 70), where="outside",
    lab=OUT_LAB, deps="P3-P03", source="ASTM-METHODS; MMPDS", notes="2 temperatures x 2 orientations x 10.")
nA, nB, nR = fatigue_counts(4)
add(P, "P3-M04", "material", "test", "G3", "", "Low-cycle fatigue at temperature (thermal cycling of the tip)",
    "ASTM E606; ASTM E739", nB, "specimen", nA, nB, nR, "design allowables (E739)", rate="R-LCF", days=(45, 120), where="outside",
    lab=OUT_LAB, deps="P3-P03", source="14CFR33; ASTM-E739", notes="4 curves: 2 temperatures x 2 orientations.")
add(P, "P3-M05", "material", "test", "G3", "", "High-cycle fatigue at temperature, machined and as-built internal surface",
    "ASTM E466; ASTM E739", nB, "specimen", nA, nB, nR, "design allowables (E739)", rate="R-HCF", days=(45, 120),
    where="BYU+outside", lab=f"{BYU_FRAMES} (room temperature only); {OUT_LAB}", deps="P3-P03", source="14CFR33; ASTM-E739; BYU-EQUIP")
add(P, "P3-M06", "material", "test", "G3", "", "Creep and stress rupture", "ASTM E139", 18, "specimen", route="design curves",
    rate="R-CREEP", days=(60, 150), where="outside", lab=OUT_LAB, deps="P3-P03", source="ASTM-METHODS",
    notes="3 stresses x 2 temperatures x 3 replicates.")
add(P, "P3-M07", "material", "test", "G3", "", "Cyclic oxidation and hot corrosion", "program-specific (1,000 h furnace cycling)", 6, "coupon",
    route="screening", rate="R-OX", days=(50, 90), where="outside", lab="high-temperature materials lab", deps="P3-P03", source="RATES")
add(P, "P3-M08", "material", "test", "G3", "", "Chemistry, density and microstructure of printed CoCr",
    "ASTM F3213 / F75 limits; ASTM B311; ASTM E1245", 12, "specimen", route="process control", cost=(6 * 60 + 6 * 60, 6 * 700 + 6 * 700),
    method="estimate: 6 chemistry samples (R-CHEM) + 6 metallography specimens (R-MET)", days=(10, 25), where="BYU+outside",
    lab=f"{BYU_CHEM}; {BYU_MET}", deps="P3-P03", source="ASTM-F42; BYU-EQUIP; RATES")
add(P, "P3-P04", "process", "test", "G2", "", "As-built internal surface roughness and its effect on flow (channel coupons)",
    "OEM process spec; ISO 21920", 12, "coupon", route="process qualification", cost=(2000, 12000),
    method="estimate: 12 channel coupons, CT (R-CT-C) and roughness (R-ROUGH), flow checks (R-FLOWCAL)", days=(15, 40),
    where="BYU+outside", lab=f"BYU Keyence and flow bench; {UOU_CT}", deps="P3-P02", source="BYU-EQUIP; RATES")
add(P, "P3-P05", "process", "test", "G2", "", "CT inspection technique for production nozzles and its detection capability",
    "ASTM E1570; ASTM E3166; MIL-HDBK-1823A", 1, "study", route="special NDE", rate="R-POD", days=(60, 150), where="outside",
    lab="industrial CT lab", deps="P3-P02", source="ASTM-F42")
add(P, "P3-T01", "part", "build", "G4", "", "Build qualification nozzle tips (rig set plus spares, about 24)",
    "AMS 7003; OEM part production plan", 3, "build", route="qualification articles", rate="R-BUILD", fixed=(5000, 20000),
    days=(15, 40), where="outside", lab="production LPBF machine", deps="P3-P03", source="AMS7003")
add(P, "P3-T02", "part", "process", "G4", "", "Post-process and join tips to stems (HIP, heat treat, machining, braze or weld)",
    "OEM process specs", 24, "tip", route="qualification articles", cost=(15000, 60000),
    method="estimate: 24 tips at $600-2,500 each for HIP, machining and joining (judgment)", days=(20, 50), where="outside",
    lab="OEM or supplier shop", deps="P3-T01", source="GE-LEAP")
add(P, "P3-T03", "part", "inspection", "G4", 1, "CT and first article inspection", "ASTM E1570; AS9102", 24, "part", route="every early-production part",
    rate="R-CT-P", fixed=(1500, 6000), days=(10, 30), where="outside", lab="industrial CT lab", deps="P3-T02; P3-P05", source="RATES")
add(P, "P3-T04", "part", "test", "G4", 2, "Proof pressure and leak test of each nozzle", "14 CFR 33.64", 24, "unit", route="every unit",
    cost=(24 * 1500, 24 * 6500), method="estimate: 24 units x ($1,000-4,000 proof (R-PROOF) + $500-2,500 leak (R-LEAK))",
    days=(10, 25), where="outside", lab="fuel-system test lab", deps="P3-T03", source="14CFR33; RATES")
add(P, "P3-T05", "part", "test", "G4", 3, "Flow number and spray pattern (patternation) of each nozzle", "OEM acceptance spec",
    24, "unit", route="every unit", rate="R-FLOWCAL", days=(5, 20), where="BYU+outside", lab="flow bench (BYU could build one) or OEM bench",
    deps="P3-T04", source="RATES")
add(P, "P3-T06", "part", "test", "G4", 4, "Component vibration endurance on a shaker", "14 CFR 33.63 (engine vibration survey covers the installed part)",
    2, "unit", route="qualification", rate="R-VIB", days=(15, 40), where="outside", lab="environmental test lab", deps="P3-T05", source="14CFR33; RATES")
add(P, "P3-T07", "part", "test", "G4", 5, "Combustor sector rig: ignition, lean blowout, emissions, pattern factor",
    "14 CFR 33 (operability); OEM rig plan", 1, "campaign", route="qualification", rate="R-RIG", days=(60, 180), where="outside",
    lab="engine OEM or national-lab combustion rig", deps="P3-T05", source="14CFR33; RATES", notes="Cost is a placeholder until sourced.")
add(P, "P3-T08", "part", "test", "G4", 6, "Fuel coking and thermal cycling durability rig", "14 CFR 33.19 (durability); OEM rig plan",
    1, "campaign", route="qualification", rate="R-COKE", days=(60, 180), where="outside", lab="engine OEM rig",
    deps="P3-T05", source="14CFR33; RATES", notes="Cost is a placeholder until sourced.")
add(P, "P3-T09", "part", "test", "G4", 7, "Engine tests: 150-h endurance, initial maintenance inspection test, teardown",
    "14 CFR 33.87, 33.90, 33.93", 1, "campaign", route="type certification", rate="R-ENGINE", days=(120, 365), where="outside",
    lab="engine OEM test cell", deps="P3-T06; P3-T07; P3-T08; P3-M02; P3-M04", source="14CFR33; GE-LEAP",
    notes="For a new nozzle in an existing engine the FAA may accept similarity and fewer engine hours. Cost is a placeholder: the nozzle's share of an engine program is not separable.")
add(P, "P3-T10", "part", "review", "G5", "", "FAA compliance findings and production approval of the AM process",
    "14 CFR 33.15; FAA AC 33.15-3; 14 CFR Part 21", 1, "package", route="certification", rate="R-REVIEW", days=(60, 180),
    where="outside", lab="FAA (with the engine OEM)", deps="P3-T09; P3-M03; P3-M05; P3-M06; P3-M07; P3-M08",
    source="14CFR33; AC-33.15-3")

# =============================================================================================
# P4-pylonbracket: Arconic A350 XWB pylon bracket, Ti-6Al-4V LPBF (airframe, non-load-bearing)
# Route: CS-25 / 14 CFR 25.603, 25.605, 25.613; EASA CM-S-008. B-basis for redundant structure.
# =============================================================================================
P = "P4-pylonbracket"
add(P, "P4-M01", "material", "test", "G1", "", "Powder lot acceptance", "ASTM F2924 / F3001; AMS 7002; ISO/ASTM 52907; ASTM E1409, E1447",
    3, "powder lot", route="spec acceptance", rate="R-POWDER", days=(10, 25), where="BYU+outside", lab="BYU: SEM, ICP-MS; outside: O/N/H, PSD, flow",
    source="ASTM-F42; AMS7002; BYU-EQUIP")
add(P, "P4-P01", "process", "process", "G2", "", "Machine qualification and supplier approval (Nadcap and airframer audit)",
    "AMS 7032; ISO/ASTM 52941; EASA CM-S-008", 1, "machine", route="machine qualification", cost=(20000, 80000),
    method="estimate: calibrations, artifact builds and audit preparation (judgment)", days=(30, 90), where="outside",
    lab="production LPBF machine at the supplier", source="AMS7032; EASA-CM-S-008")
add(P, "P4-P02", "process", "build", "G2", "", "Process qualification builds (frozen parameters, key process variables)",
    "AMS 7003; EASA CM-S-008", 5, "build", route="process qualification", rate="R-BUILD", days=(20, 50), where="outside",
    lab="production LPBF machine", deps="P4-P01; P4-M01", source="AMS7003; EASA-CM-S-008")
add(P, "P4-P03", "process", "process", "G2", "", "Stress relief and HIP", "AMS 2801; ASTM F3001; ASTM F3301", 3, "furnace or HIP run",
    route="process qualification", rate="R-HIP", days=(15, 40), where="outside", lab="HIP vendor", deps="P4-P02", source="ASTM-F42")
nA, nB, nR = strength_counts(3)
add(P, "P4-M02", "material", "test", "G3", "", "Room-temperature tensile, XY, Z and 45 deg",
    "ASTM E8/E8M; 14 CFR 25.613 (B-basis for redundant structure); MMPDS ch. 9", nB, "specimen", nA, nB, nR, "B-basis",
    rate="R-TEN", days=(20, 45), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P4-P03",
    source="14CFR25.613; MMPDS; EASA-CM-S-008; BYU-EQUIP", notes="A single-load-path part would need A-basis (300).")
add(P, "P4-M03", "material", "test", "G3", "", "Compression, bearing and shear (indirect)", "ASTM E9, E238, B769", 30, "specimen",
    300, 90, 30, "indirect (ratio to tensile)", rate="R-CBS", days=(20, 45), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}",
    deps="P4-P03", source="MMPDS; BYU-EQUIP", notes="10 each.")
nA, nB, nR = fatigue_counts(4)
add(P, "P4-M04", "material", "test", "G3", "", "High-cycle fatigue S-N, machined and as-built, XY and Z", "ASTM E466; ASTM E739",
    nB, "specimen", nA, nB, nR, "design allowables (E739)", rate="R-HCF", days=(35, 90), where="BYU+outside",
    lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P4-P03", source="ASTM-E739; EASA-CM-S-008; BYU-EQUIP")
add(P, "P4-M05", "material", "test", "G3", "", "Fracture toughness and crack growth (only if 25.571 damage tolerance applies)",
    "ASTM E399; ASTM E647; 14 CFR 25.571", 12, "specimen", "n/a", "n/a", 12, "if needed",
    cost=(6 * 1200 + 6 * 2500, 6 * 3500 + 6 * 6000), method="estimate: 6 toughness x $1,200-3,500 + 6 crack-growth x $2,500-6,000 (R-KIC, R-FCGR)",
    days=(30, 75), where="outside", lab=OUT_LAB, deps="P4-P03", source="ASTM-METHODS; RATES",
    notes="The bracket is described as non-load-bearing, so it is probably not a principal structural element.")
add(P, "P4-M06", "material", "test", "G3", "", "Chemistry, density and microstructure", "ASTM E1409, E1447, E2371; ASTM B311; ASTM E1245",
    12, "specimen", route="process control", cost=(6 * 60 + 6 * 60, 6 * 700 + 6 * 700),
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
add(P, "P4-T04", "part", "test", "G4", 2, "Static test: limit load (no yield) and ultimate load (1.5x limit, no failure)",
    "14 CFR 25.305, 25.307", 3, "article", route="qualification", rate="R-STATIC", days=(10, 30), where="BYU+outside",
    lab=f"{BYU_FRAMES} with a bolted fixture; or the airframer's lab", deps="P4-T03", source="14CFR25.613; BYU-EQUIP")
add(P, "P4-T05", "part", "test", "G4", 3, "Part fatigue test to 2-3 design lives", "14 CFR 25.571 (if applicable); airframer fatigue spec",
    2, "article", route="qualification", rate="R-PARTFAT", days=(30, 90), where="BYU+outside", lab=f"{BYU_FRAMES}; or the airframer's lab",
    deps="P4-T03", source="BYU-EQUIP")
add(P, "P4-T06", "part", "test", "G4", 4, "Installation and fit check on the pylon", "airframer installation drawing", 1, "article", route="qualification",
    cost=(2000, 10000), method="estimate: fit check at the airframer (judgment)", days=(5, 20), where="outside", lab="airframer",
    deps="P4-T03", source="AIRBUS-A350")
add(P, "P4-T07", "part", "review", "G5", "", "Compliance review (CS 25.603, 25.605, 25.613; CM-S-008) and airframer approval",
    "14 CFR 25.603, 25.605, 25.613; EASA CM-S-008", 1, "package", route="certification", rate="R-REVIEW", days=(30, 120),
    where="outside", lab="airframer design organization and EASA", deps="P4-T04; P4-T05; P4-T06; P4-M02; P4-M03; P4-M04; P4-M06",
    source="14CFR25.613; EASA-CM-S-008")

# =============================================================================================
# P5-kickbracket: F-22 cockpit kick-panel bracket, titanium replacing aluminum (USAF depot spare)
# Route: Air Force depot. Engineering authority approves an AM replacement for a non-critical
# secondary part: coupons, static ("stress") test, trial install, in-service monitoring, fleet release.
# =============================================================================================
P = "P5-kickbracket"
add(P, "P5-M01", "material", "test", "G1", "", "Powder lot certification review and check test", "ASTM F2924 / F3001; ISO/ASTM 52907; ASTM E1409",
    1, "powder lot", route="spec acceptance", rate="R-POWDER", days=(10, 25), where="BYU+outside", lab="BYU: SEM, ICP-MS; outside: O/N/H",
    source="ASTM-F42; BYU-EQUIP")
add(P, "P5-P01", "process", "process", "G2", "", "Depot machine and process qualification", "NASA-STD-6033 or AMS 7032 practice; ISO/ASTM 52941; DoDI 5000.93",
    1, "machine", route="machine qualification", cost=(15000, 60000), method="estimate: calibrations and artifact builds (judgment)",
    days=(20, 60), where="outside", lab="depot or service-bureau LPBF machine (Ogden Air Logistics Complex)", source="DODI-5000.93; AMS7032; AF-F22")
add(P, "P5-P02", "process", "build", "G2", "", "Process lock builds with witness coupons", "AMS 7003", 2, "build", route="process qualification",
    rate="R-BUILD", days=(10, 30), where="outside", lab="depot LPBF machine", deps="P5-P01; P5-M01", source="AMS7003")
add(P, "P5-P03", "process", "process", "G2", "", "Stress relief and HIP", "AMS 2801; ASTM F2924 / F3001", 1, "furnace or HIP run",
    route="process qualification", rate="R-HIP", days=(10, 30), where="outside", lab="HIP vendor", deps="P5-P02", source="ASTM-F42")
nA, nB, nR = strength_counts(2)
add(P, "P5-M02", "material", "test", "G3", "", "Room-temperature tensile, XY and Z (check against the requirement of the aluminum part it replaces)",
    "ASTM E8/E8M; MMPDS (aluminum baseline)", nR, "specimen", nA, nB, nR, "point design", rate="R-TEN", days=(10, 30),
    where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}", deps="P5-P03", source="MMPDS; AF-F22; BYU-EQUIP",
    notes="Titanium has a wide margin over the aluminum part it replaces, which is why a secondary part could go through a point design.")
nA, nB, nR = fatigue_counts(2)
add(P, "P5-M03", "material", "test", "G3", "", "High-cycle fatigue screening, XY and Z", "ASTM E466; ASTM E739; EZ-SB-19-01 durability",
    nR, "specimen", nA, nB, nR, "R&D level (E739)", rate="R-HCF", days=(20, 60), where="BYU+outside", lab=f"{BYU_FRAMES}; {OUT_LAB}",
    deps="P5-P03", source="EZ-SB-19-01; ASTM-E739; BYU-EQUIP")
add(P, "P5-M04", "material", "test", "G3", "", "Chemistry, density and microstructure", "ASTM E1409, E2371; ASTM B311; ASTM E1245", 6, "specimen",
    route="process control", cost=(3 * 60 + 3 * 60, 3 * 700 + 3 * 700), method="estimate: 3 chemistry samples (R-CHEM) + 3 metallography specimens (R-MET)",
    days=(7, 20), where="BYU+outside", lab=f"{BYU_CHEM}; {BYU_MET}", deps="P5-P03", source="ASTM-METHODS; BYU-EQUIP; RATES")
add(P, "P5-T01", "part", "inspection", "G4", 1, "First article inspection, CT and fit check against the kick panel", "AS9102; ASTM E1570",
    3, "part", route="every first article", rate="R-CT-P", fixed=(1000, 4000), days=(7, 21), where="BYU+outside",
    lab=f"BYU CMM or Keyence for dimensions; industrial CT outside", deps="P5-P03", source="AF-F22; RATES")
add(P, "P5-T02", "part", "test", "G4", 2, "Static (\"stress\") test of the bracket to limit and ultimate load", "MIL-STD-1530D; MIL-HDBK-516C",
    3, "article", route="qualification", rate="R-STATIC", days=(10, 30), where="BYU+outside", lab=f"{BYU_FRAMES} with a fixture",
    deps="P5-T01", source="AF-F22; MIL-STD-1530; BYU-EQUIP",
    notes="Lockheed Martin: \"we had to go through stress testing to make sure the part could withstand the loads it would be experiencing\".")
add(P, "P5-T03", "part", "test", "G4", 3, "Durability test of the bracket (only if the part category calls for it)", "EZ-SB-19-01; MIL-STD-1530D",
    1, "article", route="if needed", rate="R-PARTFAT", days=(20, 60), where="BYU+outside", lab=f"{BYU_FRAMES}", deps="P5-T01",
    source="EZ-SB-19-01; MIL-STD-1530; BYU-EQUIP")
add(P, "P5-T04", "part", "review", "G5", "", "Engineering authority approval of the AM spare (part category, CSI screening, disposition)",
    "MIL-HDBK-516C; MIL-STD-1530D; EZ-SB-19-01; DoDI 5000.93", 1, "package", route="depot approval", cost=(15000, 80000),
    method="estimate: 100-400 engineering hours at $150-200/h for the package and the F-22 program office review (judgment)",
    days=(30, 120), where="outside", lab="F-22 program engineering authority with the OEM", deps="P5-T02; P5-T03; P5-M02; P5-M03; P5-M04",
    source="MIL-HDBK-516; EZ-SB-19-01; DODI-5000.93")
add(P, "P5-T05", "part", "test", "G5", 4, "Trial installation on one aircraft and in-service monitoring until it returns to depot",
    "depot engineering disposition", 1, "aircraft", route="in-service evaluation", cost=(5000, 30000),
    method="estimate: installation labor and inspections at depot (judgment); duration set by the depot cycle", days=(365, 2190),
    where="outside", lab="Ogden Air Logistics Complex (574th AMXS, Hill AFB)", deps="P5-T04", source="AF-F22",
    notes="Air Force: the part \"will be monitored while in service and inspected\" at return to depot; if validated, installed on all F-22s at maintenance.")
add(P, "P5-T06", "part", "review", "G5", "", "Fleet release: technical order change, installed on every F-22 at its depot visit",
    "technical order process", 1, "package", route="fleet release", cost=(5000, 30000), method="estimate: technical order change (judgment)",
    days=(30, 90), where="outside", lab="F-22 program office and depot", deps="P5-T05", source="AF-F22")

# =============================================================================================
# P6-horn: PolarCube 118.75 GHz corrugated feed horn, AlSi10Mg LPBF (space RF, CubeSat)
# Route: protoflight for a CubeSat payload; NASA-STD-6030 low-consequence class (or ECSS-Q-ST-70-80C in
# Europe). Material: point check against ASTM F3318 minimums. FT-1 can print this one (AlSi10Mg).
# =============================================================================================
P = "P6-horn"
add(P, "P6-M01", "material", "test", "G1", "", "Powder lot acceptance (AlSi10Mg; or DAL's 319-type alloy, issue 279)",
    "ASTM F3318 chemistry; ISO/ASTM 52907; AMS 7002", 1, "powder lot", route="spec acceptance", rate="R-POWDER", days=(5, 20),
    where="BYU+outside", lab="BYU: SEM, ICP-MS, SEM image PSD (and the BYU atomizer makes the powder); outside: O, laser PSD, flow",
    source="ASTM-F42; BYU-EQUIP")
add(P, "P6-P01", "process", "process", "G2", "", "FT-1 machine qualification: laser power, spot, scanner calibration, artifacts",
    "NASA-STD-6033 (scaled to class); ISO/ASTM 52941; ISO/ASTM 52902", 1, "machine", route="machine qualification", cost=(3000, 15000),
    method="estimate: BYU labor and instruments, two artifact builds (judgment)", days=(10, 30), where="BYU", lab="FT-1 desktop LPBF (DAL PR 294)",
    source="NASA-STD-6033; ASTM-F42")
add(P, "P6-P02", "process", "build", "G2", "", "Parameter lock for thin features (0.28 mm teeth, 0.56 mm slots) with witness coupons",
    "NASA-STD-6030 low-consequence class; ECSS-Q-ST-70-80C", 4, "build", route="process qualification", rate="R-BUILD", days=(5, 20),
    where="BYU", lab="FT-1 (D40 plate; the planned tall D40 module of PR 562 fits the whole horn)", deps="P6-P01; P6-M01",
    source="NASA-STD-6030; ECSS-Q-ST-70-80C; FT1-MODULES")
add(P, "P6-P03", "process", "process", "G2", "", "Stress relief (ASTM F3318 condition) of builds", "ASTM F3318; ASTM F3301", 2, "furnace or HIP run",
    route="process qualification", rate="R-HIP", days=(2, 10), where="BYU", lab="BYU lab furnace (stress relief about 300 C, 2 h)",
    deps="P6-P02", source="ASTM-F42")
nA, nB, nR = strength_counts(2)
add(P, "P6-M02", "material", "test", "G3", "", "Room-temperature tensile (sub-size E8), XY and Z, against ASTM F3318 minimums",
    "ASTM E8/E8M; ASTM F3318", 12, "specimen", nA, nB, nR, "point check", rate="R-TEN", days=(5, 30), where="BYU+outside",
    lab=f"{BYU_FRAMES}; bars printed on FT-1's build modules (PR 562)", deps="P6-P03", source="ASTM-F42; FT1-MODULES; BYU-EQUIP",
    notes="6 per orientation: a low-consequence RF part needs a property check, not design allowables.")
add(P, "P6-M03", "material", "test", "G3", "", "Density, porosity and microstructure", "ASTM B311; ASTM E1245; ECSS-Q-ST-70-80C",
    6, "specimen", route="process control", rate="R-MET", days=(3, 10), where="BYU", lab=BYU_MET, deps="P6-P03",
    source="ECSS-Q-ST-70-80C; BYU-EQUIP")
add(P, "P6-M04", "material", "test", "G3", "", "Chemistry (Si, Mg, Fe) of printed material", "ASTM F3318 limits", 3, "sample",
    route="spec acceptance", rate="R-CHEM", days=(5, 15), where="BYU", lab=BYU_CHEM, deps="P6-P03", source="ASTM-F42; BYU-EQUIP")
add(P, "P6-P04", "process", "process", "G2", "", "Surface finishing (bead blast, Ra 7.6 to 3.2 um) and conversion coat qualification",
    "MIL-DTL-5541 (if coated); ISO 21920 roughness", 6, "coupon", route="process qualification", cost=(500, 4000),
    method="estimate: bead-blast trials and roughness checks on 6 coupons at BYU; coating at a vendor if used (judgment)", days=(5, 20),
    where="BYU+outside", lab="BYU bead blaster and Keyence; coating vendor", deps="P6-P02", source="IEEE-HORN; BYU-EQUIP")
add(P, "P6-T01", "part", "build", "G4", "", "Build protoflight and spare horns", "NASA-STD-6030 low-consequence class", 1, "build",
    route="protoflight", rate="R-BUILD", days=(2, 7), where="BYU", lab="FT-1 with the tall D40 module (PR 562), or a service bureau",
    deps="P6-P03", source="FT1-MODULES; IEEE-HORN")
add(P, "P6-T02", "part", "inspection", "G4", 1, "CT and dimensional check of corrugations and aperture", "ASTM E1570",
    3, "part", route="every part", rate="R-CT-C", days=(5, 20), where="outside", lab=UOU_CT, deps="P6-T01", source="NIST-HORN; BYU-EQUIP",
    notes="NIST measured the aperture at 13.98 mm against 13.91 mm designed.")
add(P, "P6-T03", "part", "inspection", "G4", 2, "Surface roughness of the bore and corrugations", "ISO 21920", 3, "part", route="every part",
    rate="R-ROUGH", days=(1, 5), where="BYU", lab="BYU Keyence VHX-7000 (focus variation)", deps="P6-T02; P6-P04", source="IEEE-HORN; BYU-EQUIP")
add(P, "P6-T04", "part", "test", "G4", 3, "Return loss (S11), WR-08 band", "program RF spec", 3, "part", route="every part", rate="R-VNA",
    days=(5, 20), where="outside", lab="millimeter-wave lab with a VNA and WR-08 extenders (NIST Boulder or a university)", deps="P6-T03",
    source="NIST-HORN; RATES")
add(P, "P6-T05", "part", "test", "G4", 4, "Gain and far-field patterns at 118.75 GHz", "program RF spec", 1, "part", route="protoflight",
    rate="R-RANGE", days=(10, 45), where="outside", lab="millimeter-wave antenna range (NIST CROMMA measured the original: 20.32 dB +-0.5 dB)",
    deps="P6-T04", source="NIST-HORN; IEEE-HORN")
add(P, "P6-T06", "part", "test", "G4", 5, "Random vibration at protoflight level (component or CubeSat level)", "GSFC-STD-7000 (GEVS); CubeSat dispenser requirements",
    1, "unit", route="protoflight", rate="R-VIB", days=(10, 30), where="outside", lab="environmental test lab", deps="P6-T05", source="GEVS")
add(P, "P6-T07", "part", "test", "G4", 6, "Thermal vacuum cycling", "GSFC-STD-7000 (GEVS)", 1, "campaign", route="protoflight", rate="R-TVAC",
    days=(10, 30), where="outside", lab="thermal vacuum chamber", deps="P6-T06", source="GEVS")
add(P, "P6-T08", "part", "test", "G4", 7, "Post-environment RF re-check (S11 and pattern cut)", "program RF spec", 1, "part", route="protoflight",
    cost=(3000, 15000), method="estimate: one VNA session (R-VNA) plus a reduced range session (R-RANGE)", days=(5, 30), where="outside",
    lab="millimeter-wave lab", deps="P6-T07", source="NIST-HORN; RATES")
add(P, "P6-T09", "part", "review", "G5", "", "Mission M&P and AM control plan sign-off; launch-provider compliance",
    "NASA-STD-6030 (low-consequence class, AM control plan); NASA-STD-6016; GEVS", 1, "package", route="certification",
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
