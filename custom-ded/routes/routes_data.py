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
