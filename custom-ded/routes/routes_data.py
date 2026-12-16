"""Route records for routes.csv (issue 469). One dict per route; build_tables.py checks the columns.

"model" in a wall-power field means: take it from wall_power.csv (wall_power.py).
Labels: [P] paper, [PP] preprint/abstract, [V] vendor, [D] distributor/listing, [N] press,
[G] government, [M] model in this folder, estimate = my inference.
"""

SURVEY = "PR 245 survey (equipment/printer-survey/ded-options.md)"
CASTOLIN_3511 = "https://www.castolin.com/sites/default/files/products/docs/EuTronic-GAP-3511-USA.pdf"
CASTOLIN_MICRO50 = ("https://www.castolin.com/sites/default/files/epic_import/Brochures/2_documents_int_en/"
                    "Micro-Gap-50-DC-plasma-welding-transferred-arc.pdf")
CASTOLIN_MICRO100 = "https://www.castolin.com/sites/default/files/products/docs/MicroGAP100DCFlyer.pdf"
PTA_PRICES = "https://originalpricing.com/pta-welding-machine-price/"
KUCITA = "https://doi.org/10.1016/j.wear.2019.203102"
MATEJICEK = "https://doi.org/10.3390/ma14040789"
HOEFER = "https://doi.org/10.3390/app11125610"
GRADED_3DPMD = "https://doi.org/10.1007/s40194-020-00870-x"
TANDEM_PTA = "https://doi.org/10.3390/met12081336"
HATALA = "https://doi.org/10.3390/met14101143"
OSHA_NI = "https://www.osha.gov/chemicaldata/509"
NIOSH_NI = "https://cdc.gov/niosh/idlh/7440020.html"

ARC_SAFETY = ("arc UV/IR (weld curtains, auto-darkening shade 10-13); Cu fume and, for CuNi/NAB, Ni fume "
              "(Ni compounds IARC 1; NIOSH REL 0.015 mg/m3) -> local exhaust at the torch; Ar cylinders")
POWDER_SAFETY = ("Ni-bearing powder: enclosed transfer, HEPA/LEV, P100; check combustible-dust rules for fines "
                 "(" + SURVEY + " section 8)")

ROUTES = []

ROUTES.append(dict(
    route_id="PTA-powder",
    route="Plasma transferred arc, powder feed (PTA-P; robotic 3DPMD)",
    heat_source="constricted DC plasma arc 10-350 A; heat input independent of wavelength",
    feedstock="atomized powder; 50-150 um (316L in Hoefer 2021); Cu 130-210 um used in Matejicek 2021",
    uses_atomizer_powder="yes - and it wants the coarse 50-150 um fraction",
    rel_density_pure_Cu="no data found (gap); Cu partly boiled off in W-Cu PTA claddings [P]",
    rel_density_CuNi_NAB=("Al-bronze (Cu-14Al-4.5Fe) PTA overlays on steel made, density not reported [P]; "
                          "W-Cu claddings 'only a few isolated pores' [P]; bulk NAB/CuNi walls not found (gap)"),
    conductivity_pure_Cu_IACS="no data found",
    bead_width_mm="5-12 (estimate; Hoefer 2021 reports only trends)",
    layer_height_mm="1.5-3 (estimate)",
    min_wall_mm="about 5 (estimate)",
    deposition_rate_kg_h="1.4 fed at 120 A (316L, 23 g/min) [P]; feeder 3-120 g/min, torch 3-80 g/min [V]",
    deposition_rate_cm3_h="about 140 deposited at 1.4 kg/h fed and 90% efficiency (CuNi, estimate)",
    atmosphere=("local Ar through the torch: 1.5 L/min plasma, 12 L/min shield, 3 L/min carrier [P]; "
                "add a trailing shield or tent for Al-bronze (estimate)"),
    cost_heat_source_feed_head_usd=("Western systems quote only; Chinese CNC hardfacing $5k-50k asking; used Kennametal "
                                    "Starweld 400 (2019) EUR 60.9k; used Hobart PTA with two feeders $2.5k [D]; "
                                    "DIY torch + 300 A inverter + pilot supply + feeder $15k-35k (estimate)"),
    motion_enclosure_note=("machine torch 4.8 kg with hose pack (Castolin GAP E 52) [V]: fits the UR12e or a gantry; "
                           "weld curtains + fume arm; no laser enclosure"),
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="closed-loop torch cooler with air/water exchanger (Castolin 'Cooling GAP') [V]; no chiller",
    safety=ARC_SAFETY + "; " + POWDER_SAFETY + "; avoid Ar-H2 plasma gas on oxygen-bearing Cu (estimate)",
    evidence_Cu="none for pure Cu",
    evidence_CuNi_NAB="Al-bronze overlays [P]; W-Cu graded claddings [P]; vendor Cu-base PTA powders [V]",
    src_density=f"{KUCITA}; {MATEJICEK}",
    src_conductivity="",
    src_resolution_rate=f"{HOEFER}; {CASTOLIN_3511}",
    src_cost_power=f"{PTA_PRICES}; {CASTOLIN_3511}; wall_power.py",
    notes=(f"Two feeders: Castolin GAP 3511 takes a second feeder card [V]; 316L->Ni80-20 graded by two feeds "
           f"({GRADED_3DPMD}) [P]; tandem PTA in one pool ({TANDEM_PTA}) [P]; powder efficiency >90% claimed "
           f"(Chinese listing via {PTA_PRICES}) [D], 99% measured on 53-180 um hardfacing powder (US 10,465,269)"),
))

ROUTES.append(dict(
    route_id="uPTA-powder",
    route="Micro-plasma transferred arc, powder (or fine wire) feed",
    heat_source="micro-plasma arc 0.5-50 A (Micro GAP 50 DC) or 0.5-100 A (MicroGAP 100 DC)",
    feedstock="fine powder or 0.3-1.0 mm wire",
    uses_atomizer_powder="yes (powder variant); probably a finer cut than PTA (estimate)",
    rel_density_pure_Cu="no data found",
    rel_density_CuNi_NAB="no data found; Stellite 6 tracks and steel/Ti walls only (Jain group, IIT Indore) [P]",
    conductivity_pure_Cu_IACS="no data found",
    bead_width_mm="2.1-2.5 (wire wall, effective 2.11, total 2.45) [P]",
    layer_height_mm="0.3-0.6 (estimate)",
    min_wall_mm="about 2 [P]",
    deposition_rate_kg_h="0.042 max at 87% deposition efficiency (wire) [P]",
    deposition_rate_cm3_h="about 5 (CuNi, from 0.042 kg/h)",
    atmosphere="local Ar shroud",
    cost_heat_source_feed_head_usd="Castolin units quote only; DIY micro-plasma welder + small feeder $5k-15k (estimate)",
    motion_enclosure_note="light torch, any small gantry or the UR12e; curtains + fume arm",
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="small torch cooler (Castolin 'Micro Cooling') [V]",
    safety=ARC_SAFETY + "; " + POWDER_SAFETY,
    evidence_Cu="none; 50 A is too little for pure Cu without strong preheat (estimate)",
    evidence_CuNi_NAB="none for Cu alloys",
    src_density="https://doi.org/10.1007/s11665-017-2828-y",
    src_conductivity="",
    src_resolution_rate="https://daaam.info/Downloads/Pdfs/science_books_pdfs/2014/Sc_Book_2014-020.pdf",
    src_cost_power=(f"Micro GAP 50 DC: 3 x 400 V, 16 A fuse, 3.5 kVA max, 9.6 A RMS ({CASTOLIN_MICRO50}); "
                    f"MicroGAP 100 DC runs on 1 x 230 V or 3 x 400 V ({CASTOLIN_MICRO100}) [V]; wall_power.py"),
    notes="the only melt-based route that fits a single 231 V phase at 11 A; a fine-bead library tool for low-k CuNi/NAB",
))

ROUTES.append(dict(
    route_id="PTA-wire",
    route="Plasma (PTA) wire DED, e.g., WAAM3D MiniWAAM",
    heat_source="plasma arc 100-300 A (estimate) with side-fed wire",
    feedstock="wire 1.0-1.2 mm",
    uses_atomizer_powder="no",
    rel_density_pure_Cu="no data found",
    rel_density_CuNi_NAB="MiniWAAM showed a 316L/NAB part, no density published [N]",
    conductivity_pure_Cu_IACS="no data found",
    bead_width_mm="5-10 (estimate)",
    layer_height_mm="1-2 (estimate)",
    min_wall_mm="about 5 (estimate)",
    deposition_rate_kg_h="up to 1.8 at 93% deposition efficiency (Ti-6Al-4V, Cranfield) [P]",
    deposition_rate_cm3_h="up to about 200 (CuNi at 1.8 kg/h)",
    atmosphere="local shielding (trailing shield for reactive metals)",
    cost_heat_source_feed_head_usd="MiniWAAM quote only [V]; DIY plasma welder + cold-wire feeder $15k-30k (estimate)",
    motion_enclosure_note="MiniWAAM 600 x 600 x 500 mm envelope in a 1.6 x 1.5 x 1.6 m enclosure [V]",
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="closed-loop torch cooler (estimate)",
    safety=ARC_SAFETY,
    evidence_Cu="none",
    evidence_CuNi_NAB="vendor demo only [N]",
    src_density=SURVEY,
    src_conductivity="",
    src_resolution_rate="https://dspace.lib.cranfield.ac.uk/handle/1826/7331",
    src_cost_power=("https://www.multistation.com/voy_content/uploads/2026/03/miniwaam-data-sheet-november-2025-v1.1.pdf; "
                    "wall_power.py"),
    notes="wire-only, so it adds nothing over CMT for this lab except a stiffer arc",
))

ROUTES.append(dict(
    route_id="LHW-IR",
    route="Laser hot-wire DED (IR fiber + resistively preheated wire)",
    heat_source="9 kW Yb fiber (IPG YLR-12000), 3.9 mm spot, 7.5 Hz oscillation; hot wire 100 A x 2.26 V",
    feedstock="wire 1.14 mm (MIL-CuNiAl)",
    uses_atomizer_powder="no",
    rel_density_pure_Cu="no data found",
    rel_density_CuNi_NAB="NAB: no lack of fusion, minimal porosity [P]",
    conductivity_pure_Cu_IACS="no data found",
    bead_width_mm="hatch 5.6 (bead not measured) [P]",
    layer_height_mm="1.9 [P]",
    min_wall_mm="about 6 (estimate)",
    deposition_rate_kg_h="about 1.7 (from 60 mm/s of 1.14 mm wire, my calculation)",
    deposition_rate_cm3_h="about 220",
    atmosphere="not described in the paper",
    cost_heat_source_feed_head_usd="multi-kW fiber laser + hot-wire system: well above $200k (estimate)",
    motion_enclosure_note="industrial cell with Class 1 enclosure",
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="multi-kW water load (estimate)",
    safety="Class 4 laser (enclosure, interlocks, LSO); Ni fume",
    evidence_Cu="none",
    evidence_CuNi_NAB="NAB [P]",
    src_density=HATALA,
    src_conductivity="",
    src_resolution_rate=HATALA,
    src_cost_power="wall_power.py",
    notes="out of reach on power (about 27 kVA) and price; listed for completeness",
))

# ---------------------------------------------------------------- laser routes
RRCAT = "https://doi.org/10.1016/j.jmapro.2020.09.008"
LIU2023 = "https://doi.org/10.1016/j.jmapro.2022.11.064"
YAMAGUCHI = "https://doi.org/10.1007/s00170-024-14789-w"
ONO2021 = "https://doi.org/10.2351/7.0000322"
OSAKA_MB = "https://doi.org/10.1007/s00339-020-03559-6"
KARNATI_METALS = "https://doi.org/10.3390/met9030287"
KARNATI_IJAMT = "https://doi.org/10.1007/s00170-019-03553-0"
IPK_EUSPEN = "https://www.euspen.eu/knowledge-base/AM2525108.pdf"
IPK_2023 = "https://doi.org/10.1088/1757-899X/1296/1/012036"
INSSTEK_DB = "https://www.phillipscorp.com/wp-content/uploads/2026/04/InssTek-Materials-Database.pdf"
IWS_GREEN = "https://doi.org/10.1007/s00170-020-05117-z"
GREEN_LPBF = "https://doi.org/10.3390/ma14133642"
TUHH_ABS = "https://tore.tuhh.de/bitstreams/67e20aaf-0387-42f1-a589-f0504c556c5a/download"
MELTIO_NAB = ("https://meltio3d.com/wp-content/uploads/2026/09/"
              "Meltio_Marine_Bronze_ErCuNiAl_datasheet_v9_25-09-2026.pdf")
MELTIO_CUCRZR = "https://meltio3d.com/wp-content/uploads/2026/09/Meltio_Copper_CuCrZr_datasheet_v9_25-09-2026.pdf"
VIAMONTES = "https://www.programmaster.org/PM/PM.nsf/ApprovedAbstracts/A484837CF70F5FAC85258CB4007428A7"
OREGON = "https://programmaster.org/PM/PM.nsf/ApprovedAbstracts/753C5FF848FE53C885258B5B001B4244"
IR_PRICES = ("Raycus 1.5 kW $3,500: alibaba.com/product-introduction/Cloudray-CL62-Raycus-Single-Mode-1500w_60838557521.html; "
             "Max 2 kW $5,300: alibaba.com/product-introduction/Manufacturer-Max-Laser-Source-2000w-Fiber_1600566247346.html; "
             "used IPG YLR-1000 EUR 8,500: machineseeker.nz/ipg-ylr-1000-k/i-16148718")
IPG_WPE = "https://www.ipgphotonics.com/de/161/FileAttachment/YLR-1030+Series+Datasheet.pdf"
BWT_BLUE = "https://www.rpmclasers.com/wp-content/uploads/2025/05/R1Z0-Datasheet-RPKBDL-CW1000-E200.pdf"
CN_HEAD = "china.org.ru/product/1601243056909 (search snippet)"
OSHA_LASER = "https://www.osha.gov/otm/section-3-health-hazards/chapter-6"
LASER_SAFETY = ("Class 4 beam: needs an interlocked Class 1 enclosure in a shared room, LSO review; "
                "Ni powder and Cu fume -> LEV/HEPA")

ROUTES.append(dict(
    route_id="LP-DED-IR",
    route="Laser powder DED, IR fiber (1070 nm), coaxial nozzle",
    heat_source="Yb fiber laser; 1-2 kW for CuNi/NAB, >= 2 kW for pure Cu",
    feedstock="powder about 45-150 um (InssTek Al-bronze 48-115 um, mean 84 um)",
    uses_atomizer_powder="yes - Fraunhofer IPK made NAB by laser powder DED from rePOWDER powder (laser type not retrieved)",
    rel_density_pure_Cu="about 99.9% at 2 kW (RRCAT) [P]; no dense IR DED <= 500 W found",
    rel_density_CuNi_NAB=("NAB > 99.8% from ultrasonic-atomized powder (IPK, laser type not retrieved) [PP]; Al-bronze 98.9% (InssTek IR) [V]; "
                          "CuNi 70/30 blends porous with elemental Ni [P]; CuNi 90/10 none found"),
    conductivity_pure_Cu_IACS="not found; 90-98% if > 99.9% dense with O controlled (estimate)",
    bead_width_mm="2.0 (CuNi 70/30 blend, 1 kW pulsed) [P]",
    layer_height_mm="0.15 (same) [P]",
    min_wall_mm="1-2 (estimate)",
    deposition_rate_kg_h="0.9 fed at 1 kW (15 g/min, CuNi blend) [P]; 0.013 deposited at 300 W (MX-Lab 1.5 cm3/h) [V]",
    deposition_rate_cm3_h="1.5 (300 W) [V] to about 50 (1 kW, 50% catchment, estimate)",
    atmosphere="local coaxial Ar worked for CuNi/NAB [P]; inert chamber (O2 50-100 ppm) advised for conductivity-grade Cu (estimate)",
    cost_heat_source_feed_head_usd=("2 kW fiber source $5.3k, 1.5 kW $3.5k, used IPG 1 kW EUR 8.5k [D]; Chinese coaxial "
                                    "head about $4k [D]; feeder $5k-15k (estimate); total $15k-35k (estimate)"),
    motion_enclosure_note=("UR12e or gantry; interlocked Class 1 enclosure plus Ar glovebox for Cu: $20k-60k (estimate); "
                           "turnkey FormAlloy X from $200k (2019) [N]"),
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="water; about 3.7 kW of heat at 2 kW out [M]; building chilled water through a heat exchanger",
    safety=LASER_SAFETY + "; Cu back-reflection can damage the source (isolator)",
    evidence_Cu="[P] RRCAT 2 kW",
    evidence_CuNi_NAB="[P]/[PP] NAB; CuNi only as blends",
    src_density=f"{RRCAT}; {IPK_EUSPEN}; {IPK_2023}; {INSSTEK_DB}; {KARNATI_IJAMT}",
    src_conductivity="none found",
    src_resolution_rate=f"{KARNATI_METALS}; {SURVEY}",
    src_cost_power=f"{IR_PRICES}; IPG > 40% wall-plug: {IPG_WPE}; head: {CN_HEAD}; wall_power.py",
    notes=f"Cu powder absorbs 27% at 1064 nm vs 72% at 515 nm ({TUHH_ABS}); GRCop-42 blown powder 0.022% porosity (NASA)",
))

ROUTES.append(dict(
    route_id="LP-DED-blue",
    route="Laser powder DED, blue diode (445-450 nm)",
    heat_source="blue diode 0.1-1 kW, multi-beam or fiber-coupled",
    feedstock="fine powder",
    uses_atomizer_powder="yes (fine cut, estimate)",
    rel_density_pure_Cu=("99.6% at 650 W on 1,000 mm3 parts but 94.1% at 8,000 mm3 (Liu 2023) [P]; "
                         "0.1% porosity at 180 W, 3 x 100 W multi-beam (Yamaguchi 2024) [P]"),
    rel_density_CuNi_NAB="none for blue powder; CuNi 70/30 blue wire 0.7-1 kW weak interlayer fusion [PP]",
    conductivity_pure_Cu_IACS=("not confirmed: 30 W rod close to commercial Cu, worse at 60 W from oxidation (Ono 2021) [P]; "
                               "'max 88% IACS as built' (Osaka multi-beam) unverified"),
    bead_width_mm="0.50 at 90 W, 0.86 at 180 W, 1.32 at 270 W [P]",
    layer_height_mm="0.11-0.12 [P]",
    min_wall_mm="0.5-1 (estimate)",
    deposition_rate_kg_h="about 0.013 at 180 W (36% catchment x 10 mg/s) [P, derived]; 0.05-0.1 at 650 W (estimate)",
    deposition_rate_cm3_h="about 1.5 at 180 W; 5-10 at 650 W (estimate)",
    atmosphere="coaxial Ar only (Yamaguchi) [P]; oxidation limited conductivity (Ono) -> inert enclosure advised",
    cost_heat_source_feed_head_usd=("1 kW blue sources by quote only (BWT, Laserline) [V]; blue costs 'several hundred per cent' "
                                    "more than IR (Meltio) [V]; $60k-150k for 1 kW + head + feeder (estimate)"),
    motion_enclosure_note="same as IR plus visible-blue eyewear and enclosure windows; supply risk (Nuburu distress, " + SURVEY + ")",
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="BWT 1 kW: < 5 kW input, >= 4 kW cooling, >= 30 L/min water [V]",
    safety=LASER_SAFETY + "; 400-550 nm is a photochemical retinal hazard (OSHA)",
    evidence_Cu="[P] Liu 2023, Yamaguchi 2024",
    evidence_CuNi_NAB="[PP] blue wire only",
    src_density=f"{LIU2023}; {YAMAGUCHI}; {VIAMONTES}",
    src_conductivity=f"{ONO2021}; {OSAKA_MB} (88% figure not in its abstract)",
    src_resolution_rate=YAMAGUCHI,
    src_cost_power=f"{BWT_BLUE}; https://meltio3d.com/blue-lasers-for-laser-wire-deposition/; wall_power.py",
    notes=(f"Osaka multi-beam powder catchment only 9.65% ({OSAKA_MB}); coaxial 1 kW blue + 2.7 kW NIR hybrid made 99.99% "
           "CuCrZr in air with Ar carrier (https://doi.org/10.3390/ma19214488) [P]"),
))

ROUTES.append(dict(
    route_id="LP-DED-green",
    route="Laser powder DED, green (515 nm)",
    heat_source="515 nm disk or fiber laser 0.2-3 kW (TRUMPF TruDisk green)",
    feedstock="powder",
    uses_atomizer_powder="yes (estimate)",
    rel_density_pure_Cu="Cu LMD at 200 W-1 kW showed porosity at 0.5 m/min; no density reported [P]",
    rel_density_CuNi_NAB="none found",
    conductivity_pure_Cu_IACS="100% IACS at > 99.95% density, but in green powder bed fusion, not DED [P]",
    bead_width_mm="about 1.7 (spot) [P]",
    layer_height_mm="not reported",
    min_wall_mm="about 2 (estimate)",
    deposition_rate_kg_h="0.04-0.23 fed (0.65-3.9 g/min) [P]",
    deposition_rate_cm3_h="up to about 26 fed",
    atmosphere="local coaxial Ar [P]",
    cost_heat_source_feed_head_usd="no public price; > $200k for a 1 kW green source (estimate)",
    motion_enclosure_note="as IR; no compact turnkey green DED product (" + SURVEY + ")",
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="water, several kW (estimate)",
    safety=LASER_SAFETY + "; visible green retinal hazard",
    evidence_Cu="[P] single study, no density",
    evidence_CuNi_NAB="none",
    src_density=IWS_GREEN,
    src_conductivity=GREEN_LPBF,
    src_resolution_rate=IWS_GREEN,
    src_cost_power="wall-plug 10-15% (estimate); wall_power.py",
    notes="least evidence and highest source cost of the three wavelengths",
))

ROUTES.append(dict(
    route_id="LW-DED-IR-multi",
    route="Laser wire DED, coaxial multi-beam IR diode (Meltio M450 / Engine)",
    heat_source="6 x 200 W, 976 nm diodes, 1.2 kW",
    feedstock="wire 0.8-1.2 mm",
    uses_atomizer_powder="no",
    rel_density_pure_Cu="Cu 'under development' [D]",
    rel_density_CuNi_NAB="NAB parameterized at 1.1 kW IR (density published for blue only) [V]",
    conductivity_pure_Cu_IACS="none published",
    bead_width_mm="2-3 (CuCrZr wall profiles of 2 and 3 mm) [V]",
    layer_height_mm="about 1 (estimate)",
    min_wall_mm="2 [V]",
    deposition_rate_kg_h="0.196 (NAB, 1.1 kW IR) [V]",
    deposition_rate_cm3_h="24.8 [V]",
    atmosphere="local shielding about 15 L/min for NAB [V]",
    cost_heat_source_feed_head_usd="Meltio Engine from EUR 90k (2020) [N]; M450 list $203,210 [D]",
    motion_enclosure_note="Engine needs a host robot/CNC and a laser enclosure",
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="chiller included in Meltio machines (" + SURVEY + ")",
    safety=LASER_SAFETY,
    evidence_Cu="none",
    evidence_CuNi_NAB="[V]",
    src_density=MELTIO_NAB,
    src_conductivity="",
    src_resolution_rate=f"{MELTIO_NAB}; {MELTIO_CUCRZR}",
    src_cost_power="https://3dprint.com/276065; https://matterhackers.com/store/l/meltio-m450-wire-laser-metal-3d-printer; wall_power.py",
    notes="wire-only; IR wire NAB rate is a quarter of blue at similar power",
))

ROUTES.append(dict(
    route_id="LW-DED-blue",
    route="Laser wire DED, coaxial multi-beam blue (Meltio M600 / Engine Blue)",
    heat_source="9 x 450 nm diodes, 1.0 or 1.4 kW",
    feedstock="wire 0.8-1.2 mm (ERCuNiAl, CuCrZr)",
    uses_atomizer_powder="no",
    rel_density_pure_Cu="CuCrZr only as thin single-pass walls, TRL 3-4; pure Cu in development [V]",
    rel_density_CuNi_NAB="NAB 99.98%, largest pore 70 um, as-printed UTS 725-778 MPa [V]; CuNi 70/30 weak interlayer fusion at low energy density [PP]",
    conductivity_pure_Cu_IACS="none published",
    bead_width_mm="2-3 [V]",
    layer_height_mm="about 1 (estimate)",
    min_wall_mm="2 [V]",
    deposition_rate_kg_h="0.341 at 1.0 kW, 0.882 at 1.4 kW (NAB); 0.38-0.65 CuCrZr [V]",
    deposition_rate_cm3_h="42.5 at 1.0 kW, 110 at 1.4 kW (NAB) [V]",
    atmosphere="local shielding about 15 L/min for NAB; full chamber at 50 ppm O2 for CuCrZr [V]",
    cost_heat_source_feed_head_usd="M600 $240,125 or $296,230 [D]; Engine Blue quote only",
    motion_enclosure_note="M600 is a closed machine; 4-6 kW average, 10.6 kW peak, 3-phase (" + SURVEY + ")",
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="chiller included [V]",
    safety=LASER_SAFETY + "; blue retinal hazard",
    evidence_Cu="[V] CuCrZr thin walls",
    evidence_CuNi_NAB="[V] NAB; [PP] CuNi 70/30",
    src_density=f"{MELTIO_NAB}; {MELTIO_CUCRZR}; {VIAMONTES}",
    src_conductivity="",
    src_resolution_rate=f"{MELTIO_NAB}; {MELTIO_CUCRZR}",
    src_cost_power=f"{SURVEY}; wall_power.py",
    notes=f"Oregon State 600-1200 W laser-wire NAB above cast strength ({OREGON}) [PP]",
))

# ---------------------------------------------------------------- arc wire routes
WILLIAMS = "https://site.rapdasa.org/wp-content/uploads/2020/04/237-Williams.pdf"
TWI_CU = "https://www.twi-global.com/technical-knowledge/job-knowledge/welding-of-copper-and-its-alloys-part-1-111"
TWI_WELDABILITY = ("https://www.twi-global.com/technical-knowledge/job-knowledge/"
                   "weldability-of-materials-copper-and-copper-alloys-023")
HOTWIRE_CU = "https://doi.org/10.1080/10426914.2021.1981931"
DING = "https://doi.org/10.3390/ma9080652"
MALETA = "https://doi.org/10.3390/ma17010050"
SONG = "https://doi.org/10.3390/ma17040876"
NAB_CMT = "https://doi.org/10.3389/fmats.2021.739542"
CU1897_CMT = "https://doi.org/10.3390/app14209188"
TOMAR = "https://doi.org/10.1177/09544089241245116"
CUCRZR_WAAM = "https://doi.org/10.1016/j.jallcom.2023.171786"
LASER_TIG = "https://doi.org/10.3390/coatings13071228"
NSWC = "https://apps.dtic.mil/sti/trecms/pdf/AD1147115.pdf"
TRANSTIG = "https://cdn.shopify.com/s/files/1/2778/4524/files/PW_BRO_TransTig_170_210_EN.pdf"
DYNASTY = "https://hawthornecat.com/wp-content/uploads/2022/12/Miller-Dynasty-210-Maxstar-210-Welder.pdf"
REBEL = ("https://www.1stopweldingshop.com/files//08b5af6c-f5a6-4926-accc-a6200123928e/"
         "Esab%20Rebel%20Technical%20Data%20Sheet.pdf")
LINCOLN_CUSN = "https://ch-delivery.lincolnelectric.com/api/public/content/bceb4ce8db314e2d97ac7cbb8177ac15"
NIOSH_CU = "https://www.cdc.gov/niosh/npg/npgd0151.html"

ROUTES.append(dict(
    route_id="GTAW-cold",
    route="GTAW (TIG) with cold wire",
    heat_source="DCEN TIG arc 125-150 A for pure Cu walls (trials 125-240 A)",
    feedstock="wire 1.0 mm; 99.99% electrical Cu wire (not ERCu welding wire) for conductivity",
    uses_atomizer_powder="no",
    rel_density_pure_Cu=("no pores seen with 99.99% wire inside an Ar flexible enclosure (< 800 ppm O2); "
                         "porous under local torch shielding [P]"),
    rel_density_CuNi_NAB="CuNi welds like low-carbon steel, no preheat; NAB preheat only for thick sections (TWI guide); no GTAW-WAAM density found",
    conductivity_pure_Cu_IACS="102% IACS (99.99% wire, Ar enclosure, 45 mm above the substrate); ERCu-type CW1860 wire about 20% [P]",
    bead_width_mm="about 5-8 (estimate; electrical wire gave narrower walls than welding wire) [P qualitative]",
    layer_height_mm="1.92 (99.99% wire), 1.37 (welding wire) [P]",
    min_wall_mm="about 5 (estimate)",
    deposition_rate_kg_h="0.4-0.6 (1 mm wire at 15-24 mm/s, my calculation from WFS/TS 10-12 at 2 mm/s) [P, derived]",
    deposition_rate_cm3_h="40-70",
    atmosphere="Ar-filled flexible enclosure (< 800 ppm O2) needed for pure Cu; local shielding fine for CuNi/NAB (estimate)",
    cost_heat_source_feed_head_usd=("ESAB Rebel EMP 215ic $2.4k-2.9k; Lincoln Aspect 230 $5.4k-6.0k [D]; cold-wire feeder "
                                    "$2k-6k (estimate); flexible Ar tent $1k-3k (estimate); total $6k-15k (estimate)"),
    motion_enclosure_note="torch on the UR12e or a 3-axis gantry (Cranfield used a 3-axis CNC); curtains + fume arm",
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="TIG torch water cooler (Cranfield used one) [P]",
    safety=ARC_SAFETY + "; Cu fume REL/PEL 0.1 mg/m3 (NIOSH NPG 0151)",
    evidence_Cu="[P] Williams et al. 2019 (one conference paper)",
    evidence_CuNi_NAB="welding practice (TWI); AM data thin",
    src_density=WILLIAMS,
    src_conductivity=WILLIAMS,
    src_resolution_rate=WILLIAMS,
    src_cost_power=(f"Fronius TransTig 170: 1 x 230 V, 16 A fuse, 2.7 kVA, 140 A at 100% ({TRANSTIG}); Miller Dynasty 210 "
                    f"175 A at 100% draws 12 A on 400 V single phase ({DYNASTY}); ESAB Rebel ({REBEL}) [V]; wall_power.py"),
    notes=("Fits one 231 V phase at 125-140 A, marginal at 150 A (TransTig 170: 2.7 kVA = 11.7 A at 140 A, 100% duty); "
           "TWI: Cu sheet 2-5 mm needs 120-300 A with 50 C preheat and Ar + 75% He; 6-10 mm 250-375 A, 100-200 C "
           f"({TWI_CU}); keep the first ~45 mm as a sacrificial base or build on Cu, since Fe dilution lowers IACS near a steel plate"),
))

ROUTES.append(dict(
    route_id="GTAW-hot",
    route="GTAW (TIG) with resistively preheated (hot) wire",
    heat_source="TIG arc plus a separate hot-wire supply",
    feedstock="wire",
    uses_atomizer_powder="no",
    rel_density_pure_Cu="no AM data found",
    rel_density_CuNi_NAB="CuNi hot-wire bead on 12 mm ETP Cu: 5.42 mm wide, 1.2 mm high, 1.8 mm penetration at 90 A hot-wire current (a weld, not AM) [P]",
    conductivity_pure_Cu_IACS="no data found",
    bead_width_mm="5.4 [P]",
    layer_height_mm="1.2 [P]",
    min_wall_mm="about 6 (estimate)",
    deposition_rate_kg_h="about 1.5-2x cold wire at the same arc current (estimate)",
    deposition_rate_cm3_h="60-140 (estimate)",
    atmosphere="as GTAW-cold",
    cost_heat_source_feed_head_usd="hot-wire supply + feeder $8k-20k on top of the TIG (estimate)",
    motion_enclosure_note="as GTAW-cold",
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="as GTAW-cold",
    safety=ARC_SAFETY,
    evidence_Cu="none for AM",
    evidence_CuNi_NAB="[P] weld bead only",
    src_density=HOTWIRE_CU,
    src_conductivity="",
    src_resolution_rate=HOTWIRE_CU,
    src_cost_power="wall_power.py (hot wire 0.5 kW, estimate from Hatala 2024's 0.23 kW)",
    notes="hot wire in pure Cu is hard to resistively heat (low resistivity); better suited to CuNi/NAB (estimate)",
))

ROUTES.append(dict(
    route_id="GMAW-pulsed",
    route="GMAW / pulsed MIG",
    heat_source="pulsed spray arc 175-256 A (NAB); 175-240 A for thin Cu (TWI)",
    feedstock="wire 1.2 mm (CuAl8Ni6, ERCuNi, ERCu)",
    uses_atomizer_powder="no",
    rel_density_pure_Cu="no AM density found; ERCu-type wires carry Sn 0.8, Si 0.3, Mn 0.2 wt% [V], so conductivity is low",
    rel_density_CuNi_NAB="NAB 'fully dense' (macrographs), Ar, no preheat [P]; NSWC arc-DED NAB above cast [G]",
    conductivity_pure_Cu_IACS="no data; about 20% with ERCu-type wire (as in GTAW, Williams 2019) - estimate",
    bead_width_mm="10-14 wall (NAB) [P]",
    layer_height_mm="about 2 [P]",
    min_wall_mm="about 10 [P]",
    deposition_rate_kg_h="up to 5 (NAB) [P]",
    deposition_rate_cm3_h="up to about 650",
    atmosphere="local Ar (or Ar-He) shielding [P]",
    cost_heat_source_feed_head_usd="pulsed MIG $5k-12k (estimate); ESAB Rebel EMP 215ic (not pulsed) $2.4k-2.9k [D]",
    motion_enclosure_note="UR12e or gantry; spatter screens, curtains, fume arm",
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="water-cooled torch above about 250 A (estimate)",
    safety=ARC_SAFETY + "; spatter",
    evidence_Cu="none for dense, conductive Cu",
    evidence_CuNi_NAB="[P] Ding 2016; [G] NSWC",
    src_density=f"{DING}; {NSWC}",
    src_conductivity=f"{LINCOLN_CUSN}; {WILLIAMS}",
    src_resolution_rate=DING,
    src_cost_power=f"Ding: 4.4-7.4 kW arc ({DING}); {REBEL}; wall_power.py",
    notes="fastest arc route; walls too thick and heat input too high for small libraries",
))

ROUTES.append(dict(
    route_id="CMT",
    route="CMT (Fronius cold metal transfer) wire arc",
    heat_source="CMT arc 133 A x 18.4 V (CuNi 90/10) to 210 A x 19.4 V (NAB)",
    feedstock="wire 1.0-1.2 mm (ERCuNi, CuNi 70/30 Techalloy 413, ERCuNiAl, Cu1897)",
    uses_atomizer_powder="no",
    rel_density_pure_Cu="Cu1897 wire: porosity 6.69% cut to 0.28% by arc-length correction [P]; pure Cu walls 'firm and straight', UTS 310 MPa [P]",
    rel_density_CuNi_NAB="CuNi 90/10 slight microporosity near edges [P]; CuNi 70/30 no pores seen [P]; NAB (CMT) density not reported [P]",
    conductivity_pure_Cu_IACS="'comparable' to other AM Cu, no number [P]",
    bead_width_mm="7 (CuNi 90/10 wall); 5.5-7.5 (CuNi 70/30 beads) [P]",
    layer_height_mm="1.2 torch stroke per layer (CuNi 90/10); 2-3 (CuNi 70/30, authors' estimate) [P]",
    min_wall_mm="about 5.5 [P]",
    deposition_rate_kg_h="about 2.9 (CuNi 90/10), 4.8 (CuNi 70/30), 4.6 (NAB), from wire feed [P, derived]",
    deposition_rate_cm3_h="330-610",
    atmosphere="local shielding: Ar/He 50/50 (CuNi 90/10), 75Ar/25He (70/30), Ar-30He (NAB) [P]",
    cost_heat_source_feed_head_usd="TPS 400i CMT package: no public price; $25k-45k (estimate). Mines already has one [U]",
    motion_enclosure_note="Mines: UR10e + TPS 400i CMT (" + SURVEY + "); in-house on the UR12e",
    wall_kVA_pure_Cu="model", wall_kVA_CuNi_NAB="model", fits_2p5kVA_1ph_231V="model", fits_7p6kVA_3ph_400V="model",
    cooling="water-cooled torch/cooler (estimate)",
    safety=ARC_SAFETY,
    evidence_Cu="[P] limited",
    evidence_CuNi_NAB="[P] strongest for CuNi; NAB density shown by pulsed GMAW, not CMT",
    src_density=f"{MALETA}; {SONG}; {NAB_CMT}; {CU1897_CMT}; {TOMAR}",
    src_conductivity=TOMAR,
    src_resolution_rate=f"{MALETA}; {SONG}; {NAB_CMT}",
    src_cost_power="Fronius TPS/i are 3-phase only; TPS 320i C needs a 35 A fuse; no single-phase CMT found; wall_power.py",
    notes="NAB at 210 A x 19.4 V needs about 5.0 kVA, so 3-phase only; CuCrZr WAAM aged 45.8 MS/m = 79% IACS (" + CUCRZR_WAAM + ")",
))

ROUTES.append(dict(
    route_id="hybrid-laser-arc",
    route="Hybrid laser-arc (laser + TIG/MIG/PTA in one pool)",
    heat_source="low-power laser plus arc, e.g., 150 W pulsed laser + 120-140 A TIG",
    feedstock="wire (or powder with PTA)",
    uses_atomizer_powder="only in a laser-PTA variant (estimate)",
    rel_density_pure_Cu="no data found",
    rel_density_CuNi_NAB="CuCrZr laser-TIG, 200 C preheat, no pores seen [P]",
    conductivity_pure_Cu_IACS="not measured",
    bead_width_mm="as the arc (5-8, estimate)",
    layer_height_mm="as the arc",
    min_wall_mm="about 5 (estimate)",
    deposition_rate_kg_h="as the arc",
    deposition_rate_cm3_h="as the arc",
    atmosphere="local shielding plus laser enclosure",
    cost_heat_source_feed_head_usd="arc kit + small laser + Class 1 enclosure $25k-60k (estimate)",
    motion_enclosure_note="needs both arc and laser safety",
    wall_kVA_pure_Cu="about the arc's plus 0.5-1 (estimate)", wall_kVA_CuNi_NAB="about the arc's plus 0.5-1 (estimate)",
    fits_2p5kVA_1ph_231V="no (estimate)", fits_7p6kVA_3ph_400V="yes (estimate)",
    cooling="arc cooler + laser water",
    safety="arc + Class 4 laser",
    evidence_Cu="none",
    evidence_CuNi_NAB="[P] CuCrZr only",
    src_density=LASER_TIG,
    src_conductivity="",
    src_resolution_rate="",
    src_cost_power="estimate",
    notes="adds both hazard classes for a modest stability gain; not worth it here",
))

# ---------------------------------------------------------------- non-laser, non-arc routes
EB_CU = "https://doi.org/10.1007/s40964-023-00488-7"
EB_NAB = "https://doi.org/10.3390/met13081416"
EB_BEAD = "https://doi.org/10.3390/ma15030814"
EB_WALL = "https://doi.org/10.3390/ma14226948"
SCIAKY = "Sciaky EBAM-53 sheet (sciaky.com)"
IMPACT_CU = "https://impact-innovations.com/werkstoffe/cu"
KOIVULUOTO = "https://doi.org/10.1007/s11666-007-9060-5"
MPCS = "https://asm.confex.com/asm/imat2026/webprogram/Paper65800.html"
HUANG = "https://doi.org/10.1016/j.matdes.2021.109826"
SPEE3D = "https://spee3d.com/material/cup; https://spee3d.com/product/lightspee3d"
GRYGIER = "https://doi.org/10.24425/amm.2021.135894"
DYMET = "https://dymet.ee/?p=19"
CS_THESIS = "Koivuluoto 2010 thesis, Table 2 (coldsprayclub.minesparis.psl.eu)"
PRIEDEMAN = "https://doi.org/10.3390/met10111538"
KHORRAM = "https://doi.org/10.1007/s40964-025-01008-5"
SLD = "https://doi.org/10.15407/tpwj2016.02.03"

ROUTES.append(dict(
    route_id="EB-wire",
    route="Electron-beam wire DED (Sciaky EBAM, lab EB guns)",
    heat_source="EB gun in vacuum: 30 kV x 60-90 mA (1.8-2.7 kW) lab; 42 kW / 60 kV EBAM-53",
    feedstock="wire 1.6 mm",
    uses_atomizer_powder="no",
    rel_density_pure_Cu="pore-free at about 2 kg/h [P]",
    rel_density_CuNi_NAB="CuAl8Ni6: no pores, YS 369, UTS 693 MPa, 18% elongation [P]; CuNi 70/30 is a listed EBAM wire, no data [V]",
    conductivity_pure_Cu_IACS="100% IACS (condition not stated) [P]",
    bead_width_mm="6 (pool) [P]",
    layer_height_mm="1 [P]",
    min_wall_mm="1.5-4.3 (Cu-7.5Al) [P]",
    deposition_rate_kg_h="pure Cu 1.5-3.3; CuAl8Ni6 0.6-2.5 [P]",
    deposition_rate_cm3_h="170-370 (Cu)",
    atmosphere="high vacuum (<= 1e-3 mbar)",
    cost_heat_source_feed_head_usd="not public; large systems are 'multi-million dollar orders' [N]",
    motion_enclosure_note="vacuum chamber (EBAM-53: 1.35 x 1.35 x 1.88 m) with X-ray shielding",
    wall_kVA_pure_Cu="EBAM-53: 480 V 3-ph 250 A (about 208 kVA) + chiller [V]",
    wall_kVA_CuNi_NAB="same; a lab gun + vacuum pumps 8-15 kVA (estimate)",
    fits_2p5kVA_1ph_231V="no", fits_7p6kVA_3ph_400V="no",
    cooling="chiller [V]",
    safety="X-rays, high voltage, vacuum",
    evidence_Cu="[P] strong",
    evidence_CuNi_NAB="[P] Al-bronze/NAB-type",
    src_density=f"{EB_CU}; {EB_NAB}",
    src_conductivity=EB_CU,
    src_resolution_rate=f"{EB_BEAD}; {EB_WALL}; {EB_NAB}",
    src_cost_power=f"{SCIAKY}; metal-am.com/?p=2876",
    notes="the best pure-Cu result of any wire route, but price, vacuum and power rule it out for CB 154",
))

ROUTES.append(dict(
    route_id="CS-HP",
    route="High-pressure cold spray (N2 or He)",
    heat_source="none melts: gas heater 17-47 kW, 20-50 bar",
    feedstock="powder 5-50 um",
    uses_atomizer_powder="only a sieved fine cut (20-50 um, estimate); the 50-150 um fraction is too coarse (estimate)",
    rel_density_pure_Cu="< 0.5% porosity, 99% deposition efficiency (N2) [V]; fully dense at 28 bar N2, 320-420 C [P]",
    rel_density_CuNi_NAB="Ni-30Cu and Cu-38Ni porous at particle/layer boundaries, anneal reduces it [P]; NAB comparable to cast [report]",
    conductivity_pure_Cu_IACS="88-98% (N2, condition not separated) [V]; up to 95% [P]; SPEE3D 95% after anneal [V]; medium-pressure N2 60-80% [PP]",
    bead_width_mm="about 6 (SPEE3D spot) [V]",
    layer_height_mm="sub-mm per pass (estimate)",
    min_wall_mm="about 6 (estimate)",
    deposition_rate_kg_h="4.5-13.5 fed [P]; SPEE3D up to 6 (100 g/min) [V]",
    deposition_rate_cm3_h="500-1,500",
    atmosphere="open air with N2/He process gas",
    cost_heat_source_feed_head_usd="quote only; about $0.3M-1M+ (estimate)",
    motion_enclosure_note="sound/dust booth; robot",
    wall_kVA_pure_Cu="heater 17-47 kW [P]; LightSPEE3D 400 V 3-ph 18 kVA + 35 bar air at 1 m3/min [V]",
    wall_kVA_CuNi_NAB="same",
    fits_2p5kVA_1ph_231V="no", fits_7p6kVA_3ph_400V="no",
    cooling="none for the gun (estimate)",
    safety="20-50 bar gas, asphyxiation (N2/He), noise, Cu/Ni dust",
    evidence_Cu="[P]/[V] strong",
    evidence_CuNi_NAB="[P] porous unless annealed",
    src_density=f"{IMPACT_CU}; {KOIVULUOTO}",
    src_conductivity=f"{IMPACT_CU}; {HUANG}; {SPEE3D}; {MPCS}",
    src_resolution_rate=f"{CS_THESIS}; {SPEE3D}",
    src_cost_power=f"{CS_THESIS}; {SPEE3D}",
    notes="He costs about 23x N2 per ft3: about $0.8k-8k/h without recovery (estimate from vendor gas prices); as-sprayed Cu is brittle and needs an anneal",
))

ROUTES.append(dict(
    route_id="CS-LP",
    route="Low-pressure portable cold spray (shop air; Dymet, Centerline SST)",
    heat_source="air heater 200-600 C, 5-8 bar",
    feedstock="powder 5-30 um (up to 55 um used)",
    uses_atomizer_powder="only the finest cut (estimate)",
    rel_density_pure_Cu="1.1-1.7% porosity (spherical), 3.5-4.5% (dendritic powder) [P]",
    rel_density_CuNi_NAB="none found",
    conductivity_pure_Cu_IACS="below high-pressure values; heat treatment raises it; numbers not accessible [P]",
    bead_width_mm="about 5 (nozzle exit) [P]",
    layer_height_mm="sub-mm per pass (estimate)",
    min_wall_mm="about 5 (estimate)",
    deposition_rate_kg_h="0.3-3 [P]; Dymet 423 feeds 6-48 g/min (0.36-2.9 kg/h) [V]",
    deposition_rate_cm3_h="35-320",
    atmosphere="open air",
    cost_heat_source_feed_head_usd="quote only; $20k-60k (estimate)",
    motion_enclosure_note="dust booth; light gun fits the UR12e",
    wall_kVA_pure_Cu="Dymet 423 3.3 kW on 1-ph 220 V (about 15 A) + 3-4 kW compressor unless building air (estimate) [V]",
    wall_kVA_CuNi_NAB="same",
    fits_2p5kVA_1ph_231V="no (15 A > 11 A)", fits_7p6kVA_3ph_400V="gun only, if wired line-to-line (estimate)",
    cooling="none",
    safety="noise (Dymet <= 75 dB), fine Cu/Ni dust, compressed air",
    evidence_Cu="[P] porous",
    evidence_CuNi_NAB="none",
    src_density=GRYGIER,
    src_conductivity="researchportal.tuni.fi (Tampere)",
    src_resolution_rate=f"{GRYGIER}; {DYMET}",
    src_cost_power=DYMET,
    notes="a coating tool, not a dense-Cu route; no melting, so blended powders stay mechanical mixtures",
))

ROUTES.append(dict(
    route_id="AFSD",
    route="Additive friction stir deposition (MELD)",
    heat_source="frictional heating, no melting",
    feedstock="solid bar (estimate for powder)",
    uses_atomizer_powder="no (bar)",
    rel_density_pure_Cu="fully dense, fine pores only at the substrate, open air [P]",
    rel_density_CuNi_NAB="none found; CuCrZr talk without numbers [V]",
    conductivity_pure_Cu_IACS="not reported for AFSD; friction-stir AM of Cu sheet 104% IACS (proxy) [P]",
    bead_width_mm="tens of mm (tool width, estimate)",
    layer_height_mm="about 1 [P]",
    min_wall_mm="tens of mm (estimate)",
    deposition_rate_kg_h="up to about 9 (1,000 cm3/h) [P]",
    deposition_rate_cm3_h="up to 1,000 [P]",
    atmosphere="open air (1-2 um surface oxide) [P]",
    cost_heat_source_feed_head_usd="MELD L3 'from $150k' (aggregator, unverified) [D]",
    motion_enclosure_note="dedicated machine (L3 45 x 23 x 23 in) [N]",
    wall_kVA_pure_Cu="not found; 480 V 3-ph, tens of kW (estimate)",
    wall_kVA_CuNi_NAB="same",
    fits_2p5kVA_1ph_231V="no", fits_7p6kVA_3ph_400V="no (estimate)",
    cooling="spindle/tool cooling (estimate)",
    safety="rotating machinery, hot tool; no UV, no laser",
    evidence_Cu="[P] dense",
    evidence_CuNi_NAB="none",
    src_density=PRIEDEMAN,
    src_conductivity=KHORRAM,
    src_resolution_rate=PRIEDEMAN,
    src_cost_power="https://3dprint.com/273493; aniwaa.com; metal-am.com/?p=80071",
    notes="dense, conductive Cu without melting, but bar feedstock and coarse resolution",
))

ROUTES.append(dict(
    route_id="other",
    route="Others: supersonic laser deposition, ultrasonic AM, electrochemical AM",
    heat_source="laser-assisted cold spray; ultrasonic welding of foil; electrodeposition",
    feedstock="powder (SLD); foil (UAM); electrolyte (ECAM)",
    uses_atomizer_powder="SLD only, fine cut (estimate)",
    rel_density_pure_Cu="SLD Cu nearly pore-free vs 3.37% cold-sprayed [P]",
    rel_density_CuNi_NAB="none found",
    conductivity_pure_Cu_IACS="no numbers found",
    bead_width_mm="SLD about 5 (estimate); ECAM micron-scale [V]",
    layer_height_mm="n/a",
    min_wall_mm="n/a",
    deposition_rate_kg_h="n/a",
    deposition_rate_cm3_h="n/a",
    atmosphere="open air (SLD with N2 or air; UAM; ECAM at room temperature)",
    cost_heat_source_feed_head_usd="not found",
    motion_enclosure_note="n/a",
    wall_kVA_pure_Cu="SLD: cold spray + kW-class laser (estimate)", wall_kVA_CuNi_NAB="n/a",
    fits_2p5kVA_1ph_231V="no (estimate)", fits_7p6kVA_3ph_400V="unclear",
    cooling="n/a",
    safety="SLD: laser + gas; UAM: noise",
    evidence_Cu="[P] SLD only",
    evidence_CuNi_NAB="none",
    src_density=SLD,
    src_conductivity="",
    src_resolution_rate="",
    src_cost_power="",
    notes="none is a near-term route for Cu-Ni-Al-Fe-Mn alloys from atomizer powder",
))
