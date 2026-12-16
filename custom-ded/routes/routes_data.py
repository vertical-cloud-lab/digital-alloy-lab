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
    uses_atomizer_powder="yes - proven: Fraunhofer IPK NAB from rePOWDER powder",
    rel_density_pure_Cu="about 99.9% at 2 kW (RRCAT) [P]; no dense IR DED <= 500 W found",
    rel_density_CuNi_NAB=("NAB > 99.8% from ultrasonic-atomized powder [PP]; Al-bronze 98.9% [V]; "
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
