"""Write options.csv for the CuDED-1 monitoring and height-control study (issue 522).

    python3 drift.py && python3 build_options.py     # < 10 s; writes options.csv

Every price is a live read logged in reads.csv (2026-12-17), a sum of such reads, or labeled "estimate" in
status and notes. The function metrics hold_mm_80, dev_mm_80, p_fail_40/80 and capture_rel_80 come from drift.py
(out/drift.json), each option under the control law named in its "law" key.
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = 1.0704        # USD per EUR, ECB reference rate 2026-12-16 (reads.csv)
US_OPTRIS = round(3950 / (2650 * FX), 3)   # Global Test Supply CTratio 2M / Optris EUR list: US street factor (1.393)
COLS = ["option_id", "area", "label", "cost_low", "cost_expected", "cost_high", "lead_weeks_low",
        "lead_weeks_expected", "lead_weeks_high", "build_hours", "wall_kw", "compat", "function_metrics",
        "safety_pass", "status", "source_url", "read_utc", "notes"]

drift = {(r["law"], r["layers"]): r for r in json.loads((HERE / "out" / "drift.json").read_text())["rows"]}

# live reads (reads.csv): price, source text
ARDUCAM = 59.99      # Newegg, Arducam 100 fps mono global shutter USB camera (OV9281), free shipping from China
FESH0900 = 169.26    # Thorlabs 900 nm shortpass, 25 mm
NE20A = 96.26        # Thorlabs ND 2.0, 25 mm
BFS = 371.00         # Teledyne FLIR Blackfly S BFS-U3-16S2M-CS, lead 4 weeks or less
BASLER = 359.00      # Basler a2A1920-160umBAS, about 19 weeks
MVL25 = 249.14       # Thorlabs MVL25M23 25 mm f/1.4 C-mount lens
FBH405 = 193.82      # Thorlabs FBH405-10 bandpass
PDA36 = 400.01       # Thorlabs PDA36A2 Si amplified detector
MESA7I87 = 99.00     # Mesa 7I87 isolated 8-channel analog input
TORMACH = 649.00     # Tormach passive probe 50355, in stock
TC001 = 289.00       # TOPDON TC001 USB thermal camera
LEPTON = 172.00      # FLIR Lepton 3.5 module (GroupGets)
GTS_CTRATIO2M = 3950.00
COVER = 3.00         # Cloudray WSX fused-silica protective window D25.4 x 4 mm, each
LINE650 = 8.95       # Adafruit 1057 line laser diode, 5 mW 650 nm, in stock
GE_WIN = 725.00      # Thorlabs WG91050-E3 germanium window, 25 mm, AR 7-12 um
BRACKET, SHIP, LED = 20.0, 10.0, 20.0   # printed bracket, small-order shipping, 850 nm LED panel (estimates)
EUR = dict(CTL2MH=760, ACCTLAP=90, CTR2MH=2650, ACCTAPMHPW1M=90, XI05M=2900, ACXI05MAPL=225, PI08M=3850)

U = {
    "arducam": "https://www.newegg.com/p/3C6-005Y-00866 (Arducam OV9281 100 fps mono global-shutter USB camera, $59.99, free shipping from China, read 2026-12-17 04:26 UTC via lab Pi)",
    "fesh": "https://www.thorlabs.com/thorproduct.cfm?partnumber=FESH0900 (900 nm shortpass, $169.26, available today, read 2026-12-17 04:20 UTC via lab Pi); https://www.thorlabs.com/hard-coated-edgepass-filters (FESH0900 transmits 550-880 nm, rejects 920-1,500 nm at OD > 5, read 2026-12-17 04:36 UTC via lab Pi)",
    "ne20a": "https://www.thorlabs.com/thorproduct.cfm?partnumber=NE20A-A (ND 2.0, $96.26, available today, read 2026-12-17 04:23 UTC via lab Pi)",
    "bfs": "https://www.teledynevisionsolutions.com/products/blackfly-s-usb3/?model=BFS-U3-16S2M-CS (Blackfly S 1.6 MP mono, 226 fps, $371.00, lead 4 weeks or less, read 2026-12-17 04:19 UTC)",
    "basler": "https://www.baslerweb.com/en-us/shop/a2a1920-160umbas/ (Basler ace 2 a2A1920-160umBAS, $359.00, about 19 weeks, read 2026-12-17 04:23 UTC via lab Pi)",
    "mvl": "https://www.thorlabs.com/thorproduct.cfm?partnumber=MVL25M23 (25 mm f/1.4 C-mount lens, $249.14, available today, read 2026-12-17 04:22 UTC via lab Pi)",
    "fbh405": "https://www.thorlabs.com/thorproduct.cfm?partnumber=FBH405-10 (405 nm bandpass, $193.82, in stock overseas, read 2026-12-17 04:22 UTC via lab Pi)",
    "pda": "https://www.thorlabs.com/thorproduct.cfm?partnumber=PDA36A2 (Si detector 350-1,100 nm, $400.01, lead time, read 2026-12-17 04:21 UTC via lab Pi)",
    "mesa": "http://store.mesanet.com/index.php?route=product/search&search=7i87 (7I87 isolated 8-channel analog input, $99.00, read 2026-12-17 04:26 UTC)",
    "optris_pl": "https://optris.com/wp-content/uploads/2026/02/OPT-PL-E2026-02-A.pdf (Optris price list Rev. E2026-02-A, EUR net ex works Berlin, read 2026-12-17 04:19 UTC)",
    "gts": "https://www.globaltestsupply.com/category/optris-ctratio-series/sort:name/direction:asc (Optris CTratio 1M $2,875.00, 2M $3,950.00, 5-6 weeks, read 2026-12-17 04:20 UTC)",
    "ecb": "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml (1 EUR = 1.0704 USD, 2026-12-16, read 2026-12-17 04:19 UTC)",
    "tormach": "https://tormach.com/passive-probe-probe-only-50355.html (Tormach passive probe 50355, $649.00, in stock, read 2026-12-17 04:28 UTC)",
    "tc001": "https://www.topdon.us/products/tc001.js (TOPDON TC001, 256 x 192, 25 Hz, -20 to 550 C, $289.00, read 2026-12-17 04:19 UTC)",
    "lepton": "https://store.groupgets.com/products/flir-lepton-3-5.js (FLIR Lepton 3.5, 160 x 120, 8.7 Hz, -10 to 400 C, $172.00, read 2026-12-17 04:19 UTC)",
    "clamir": "https://www.clamir.com/specifications/ (64 x 64 PbSe, 1-5 um, 1,000 fps, 0-10 V laser power, no price, read 2026-12-17 04:26 UTC)",
    "strat": "https://www.stratonics.com/ (ThermaViz dual-wavelength imaging pyrometer, no specs or price, read 2026-12-17 04:24 UTC)",
    "promotec": "https://www.promotec.de/ (HTTP 500 at 2026-12-17 04:25 UTC; product not read)",
    "dm3d": "https://dm3dtech.com/additive-manufacturing-metal-3d-printing-technology/ (DMD: 'Closed loop feedback controller', 'Proprietary vision system', copper among materials, read 2026-12-17 04:26 UTC)",
    "scan": "https://www.micro-epsilon.com/2d-3d-measurement/laser-profile-scanners/scancontrol-25x0-29x0/?sLang=en (scanCONTROL, red or blue line, no price; web search 2026-12-17 04:26 UTC)",
    "model": "custom-ded/pareto/subsystems/monitoring/drift.py (out/drift.json)",
    "cover": "https://www.cloudraylaser.com/products.json (Cloudray WSX fused-silica protective window D25.4 x 4 mm, $3.00 each, in stock, read 2026-12-17 04:42 UTC)",
    "line": "https://www.adafruit.com/product/1057 (line laser diode 5 mW 650 nm, $8.95, in stock; Adafruit product API, read 2026-12-17 04:43 UTC)",
    "ge": "https://www.thorlabs.com/thorproduct.cfm?partnumber=WG91050-E3 (germanium window 25 mm, AR 7-12 um, $725.00, available today, read 2026-12-17 04:41 UTC via lab Pi)",
}


def fm(law, **kw):
    a, b = drift[(law, 80)], drift[(law, 40)]
    d = dict(law=law, hold_mm_80=a["e95"], dev_mm_80=a["dev95"], p_fail_40=b["p_fail"], p_fail_80=a["p_fail"],
             p_fail_pad5=drift[(law, 5)]["p_fail"], capture_rel_80=a["capture_rel"])
    d.update(kw)
    return json.dumps(d)


def r2(x):
    return round(x, 2)


rows = []


def add(**k):
    for c in COLS:
        k.setdefault(c, "")
    rows.append(k)


T = "2026-12-17 04:40 UTC"   # time of this table (model run and sums of the reads above)

add(option_id="Q-NONE", area="monitoring",
    label="Open loop: fixed layer step from a calibration wall, standoff set at the powder focus, no height measurement (the fast track)",
    cost_low=0, cost_expected=0, cost_high=0, lead_weeks_low=0, lead_weeks_expected=0, lead_weeks_high=0,
    build_hours=0, wall_kw=0.0, compat="monitoring=none",
    function_metrics=fm("open", measures="none", control="none", rate_hz=0, resolution_mm=None, integration_h=0,
                        cu_risk=0.0, env_risk=0.0, quote_only=False, beam_gate="pass", cu_ded_published="n/a"),
    safety_pass="yes", status="estimate (no hardware; function from drift.py)", source_url=U["model"] + " (law open)", read_utc=T,
    notes="The fast track has no monitoring line. Its viewing camera (safety controls-cost.csv LZ-03, $250-1,500, estimate) and return photodiode (LZ-08, $500-1,500, estimate) sit inside S-LASER ($11,000), and the BOM carries C09, a $200 USB side camera (estimate). Opening the door to check the standoff by hand breaks the argon purge (25-40 min to NAB's 100 ppm), so a manual check needs a camera.")

add(option_id="Q-NONE-SS", area="monitoring",
    label="Open loop, self-stabilizing setup: layer step 10 % below a calibration wall's layer height, wall top 0.5 mm above the powder focus (procedure only)",
    cost_low=0, cost_expected=0, cost_high=0, lead_weeks_low=0, lead_weeks_expected=0, lead_weeks_high=0,
    build_hours=4, wall_kw=0.0, compat="monitoring=none",
    function_metrics=fm("open_ss", measures="none", control="self-stabilizing bias", rate_hz=0, resolution_mm=None,
                        integration_h=0, cu_risk=0.0, env_risk=0.0, quote_only=False, beam_gate="pass", cu_ded_published="n/a"),
    safety_pass="yes", status="estimate (procedure only; function from drift.py)", source_url=U["model"] + " (law open_ss)", read_utc=T,
    notes="Free: with the wall top above the powder focus, a layer that grows too tall moves away from the focus and catches less powder, and one that grows too short catches more, so the standoff settles where capture times the at-focus height equals the step. It loses about 10 % of the capture and fails once heat build-up pushes the at-focus height below the step. Build hours: two calibration walls.")

cam_parts = ARDUCAM + FESH0900 + NE20A + 10 * COVER + BRACKET + SHIP   # camera, filters, 10 cover windows
add(option_id="Q-CAMMAN", area="monitoring",
    label="BOM C09 camera moved onto the Z carriage (Arducam OV9281 global-shutter USB, 900 nm shortpass, ND 2): the operator reads the standoff off a reticle every 10 layers (M0 pause) and corrects Z and the step",
    cost_low=r2(ARDUCAM + FESH0900 + COVER + BRACKET), cost_expected=r2(cam_parts), cost_high=r2(ARDUCAM * 1.5 + 2 * (FESH0900 + NE20A) + 20 * COVER + 100 + SHIP),
    lead_weeks_low=1, lead_weeks_expected=2, lead_weeks_high=4, build_hours=6, wall_kw=0.0,
    compat="monitoring=camera_side;mount=z_carriage",
    function_metrics=fm("manual10", measures="standoff (side image)", control="manual every 10 layers", rate_hz=100,
                        resolution_mm=0.05, integration_h=6, operator_min_per_80_layer_wall=12, cu_risk=0.15, env_risk=0.05,
                        quote_only=False, beam_gate="pass", cu_ded_published="none found"),
    safety_pass="yes", status="listing (camera via lab Pi, filters via lab Pi); estimate (mount, high)",
    source_url="; ".join([U["arducam"], U["fesh"], U["ne20a"], U["cover"]]), read_utc="2026-12-17 04:42 UTC",
    notes="Low: no ND (short exposure instead), one cover window and a $20 printed bracket (estimate). Expected: camera + FESH0900 + NE20A-A + ten $3.00 fused-silica cover windows (spatter side) + $20 bracket + $10 shipping (estimates). High: 50 % duty on the camera, a spare filter set, 20 covers, a $100 machined mount (estimates). The camera sits inside the Class 1 box on the head, so nothing opens the enclosure; the FESH0900 rejects 920-1,500 nm at OD > 5 (Thorlabs' table), so it blocks the 1,080 nm scatter. 8 pauses of about 1.5 min on an 80-layer wall (estimate). Replaces C09 ($200, estimate).")

add(option_id="Q-CAMAUTO", area="monitoring",
    label="Same camera with an 850 nm LED backlight across the wall: OpenCV reads the standoff from the wall's silhouette after every layer and LinuxCNC corrects Z and the step before the next (layer-wise closed loop)",
    cost_low=r2(ARDUCAM + FESH0900 + COVER + BRACKET + 10), cost_expected=r2(cam_parts + LED), cost_high=r2(ARDUCAM * 1.5 + 2 * (FESH0900 + NE20A) + 20 * COVER + 100 + SHIP + 40),
    lead_weeks_low=1, lead_weeks_expected=2, lead_weeks_high=4, build_hours=8, wall_kw=0.0,
    compat="monitoring=camera_side;mount=z_carriage",
    function_metrics=fm("camera1", measures="standoff (side image)", control="layer-wise Z offset and step", rate_hz=100,
                        resolution_mm=0.05, integration_h=50, operator_min_per_80_layer_wall=0, cu_risk=0.1, env_risk=0.05,
                        quote_only=False, beam_gate="pass", cu_ded_published="none found"),
    safety_pass="yes", status="listing (camera, filters); estimate (mount, LED, high)",
    source_url="; ".join([U["arducam"], U["fesh"], U["ne20a"], U["cover"]]), read_utc="2026-12-17 04:42 UTC",
    notes="Q-CAMMAN plus an 850 nm LED panel ($10-40, estimate) on the far side of the wall, so the wall top reads as a silhouette edge against the nozzle tip: geometry, not copper's reflectance or emissivity. The FESH0900 passes 850 nm. Integration 40-60 h (estimate): calibration target, OpenCV edge or pool-centroid finder, a userspace HAL component, and a G-code layer loop that reads the correction with M66 and applies it before the next layer. Starts as Q-CAMMAN on the first walls.")

mv = BFS + MVL25 + FESH0900 + NE20A + 10 * COVER + SHIP
add(option_id="Q-MVSIDE", area="monitoring",
    label="Machine-vision side camera (Blackfly S 1.6 MP mono, 226 fps) with a 25 mm lens, 900 nm shortpass and ND 2: standoff within the layer, Z through LinuxCNC external offsets",
    cost_low=r2(BASLER + MVL25 + FESH0900 + COVER + 40), cost_expected=r2(mv + 40 + LED), cost_high=r2(BFS + MVL25 + 2 * (FESH0900 + NE20A) + 20 * COVER + 150 + SHIP),
    lead_weeks_low=1, lead_weeks_expected=4, lead_weeks_high=19, build_hours=8, wall_kw=0.0,
    compat="monitoring=camera_side;mount=z_carriage",
    function_metrics=fm("mv_rt", measures="standoff (side image)", control="real-time Z offset", rate_hz=226,
                        resolution_mm=0.03, integration_h=80, cu_risk=0.15, env_risk=0.05, quote_only=False, beam_gate="pass",
                        cu_ded_published="none found"),
    safety_pass="yes", status="listing (camera, lens, filters); estimate (mount, LED)",
    source_url="; ".join([U["bfs"], U["basler"], U["mvl"], U["fesh"], U["ne20a"], U["cover"]]), read_utc="2026-12-17 04:23 UTC",
    notes="Low uses the Basler ace 2 at $359.00, which quotes about 19 weeks (the high lead). Integration 60-100 h (estimate): image processing at 100 Hz or more in a userspace component feeding axis.z.eoffset. The CS-mount camera needs a 5 mm C-mount spacer (estimate, in the mount allowance).")

coax = BFS + 150 + FESH0900 + NE20A
add(option_id="Q-COAX", area="monitoring",
    label="Coaxial camera on the head's camera port (Blackfly S, C-mount adapter, 900 nm shortpass, ND 2): melt-pool width held by laser power, no height measurement",
    cost_low=r2(BFS + 50 + FESH0900), cost_expected=r2(coax), cost_high=r2(BFS + 300 + 2 * (FESH0900 + NE20A) + 2000),
    lead_weeks_low=1, lead_weeks_expected=4, lead_weeks_high=8, build_hours=10, wall_kw=0.0,
    compat="monitoring=camera_coax;needs=head_camera_port",
    function_metrics=fm("power_ss", measures="pool width (coaxial image)", control="laser power (0-10 V)", rate_hz=226,
                        resolution_mm=0.03, integration_h=100, cu_risk=0.35, env_risk=0.02, quote_only=False,
                        beam_gate="pass if the port is capped when the camera is off", cu_ded_published="none found"),
    safety_pass="yes (port capped or interlocked when the camera is off)", status="listing (camera, filters); estimate (adapter, head premium)",
    source_url="; ".join([U["bfs"], U["fesh"], U["ne20a"]]) + "; " + U["clamir"],
    read_utc="2026-12-17 04:21 UTC",
    notes="Adapter or relay lens $50-300 (estimate). High adds a head with a camera port if the chosen Chinese head has none (+$2,000, estimate; ask the seller). The port sees the beam path through the head's dichroic, so the camera's filter must block 1,080 nm and the port must not be left open. Width control follows Hofman et al. 2012 and Clamir (steels, nickel alloys); modeled as removing heat build-up drift, not the step error.")

add(option_id="Q-PD", area="monitoring",
    label="Process-emission photodiode (Thorlabs PDA36A2, Si) behind a 900 nm shortpass on the head, into a Mesa 7I87: pool presence and brightness, alarm or stop (no height)",
    cost_low=r2(PDA36 + FESH0900 + MESA7I87), cost_expected=r2(PDA36 + FESH0900 + MESA7I87 + 40), cost_high=r2(PDA36 + FESH0900 + MESA7I87 + 240),
    lead_weeks_low=1, lead_weeks_expected=2, lead_weeks_high=4, build_hours=6, wall_kw=0.0,
    compat="monitoring=photodiode",
    function_metrics=fm("open_ss", measures="pool emission (relative)", control="alarm or stop", rate_hz=10000,
                        resolution_mm=None, integration_h=20, cu_risk=0.3, env_risk=0.05, quote_only=False, beam_gate="pass",
                        cu_ded_published="none found"),
    safety_pass="yes", status="listing (detector, filter, card); estimate (mount, high)",
    source_url="; ".join([U["pda"], U["fesh"], U["mesa"]]), read_utc="2026-12-17 04:26 UTC",
    notes="Same detector class as the return-light photodiode S-LASER asks for (LZ-08), but filtered to the pool's thermal emission instead of the 1,080 nm return. Catches lost powder or lost fusion; does not hold the standoff (modeled as the self-stabilizing open loop). High: a second filter and cabling ($200, estimate).")

pyro1_eur = EUR["CTL2MH"] + EUR["ACCTLAP"]
add(option_id="Q-PYRO1", area="monitoring",
    label="One-color pyrometer at 1.6 um (Optris CTlaser 2MH: 385-1,600 C, 1 ms, 0.5 mm spot at 150 mm) with air purge, into a Mesa 7I87: pool or wall-top temperature to laser power or dwell",
    cost_low=r2(pyro1_eur * FX + 100 + MESA7I87), cost_expected=r2(pyro1_eur * FX * US_OPTRIS + MESA7I87 + 40),
    cost_high=r2(1.3 * (pyro1_eur * FX * US_OPTRIS + MESA7I87 + 40)),
    lead_weeks_low=2, lead_weeks_expected=6, lead_weeks_high=10, build_hours=6, wall_kw=0.0,
    compat="monitoring=pyrometer",
    function_metrics=fm("power_ss", measures="temperature, one color, 1.6 um", control="laser power or dwell",
                        rate_hz=1000, resolution_mm=None, abs_error_k_cu=100, integration_h=30, cu_risk=0.45, env_risk=0.05,
                        quote_only=False, beam_gate="pass", cu_ded_published="none found (CuCr1Zr L-PBF pyrometry, doi:10.3390/ma13204626)"),
    safety_pass="yes", status="catalog (Optris EUR list); estimate (US street factor, shipping, high)",
    source_url="; ".join([U["optris_pl"] + " (CTlaser 2MH EUR 760; ACCTLAP air purge EUR 90)", U["ecb"], U["gts"], U["mesa"]]),
    read_utc="2026-12-17 04:20 UTC",
    notes=f"Low: Optris's EUR list at the ECB rate plus $100 shipping (estimate). Expected: times {US_OPTRIS}, the ratio of Global Test Supply's CTratio 2M price to its EUR list (estimate for this model). The 1.6 um band rejects the 1,080 nm laser; the 1 um (1M) heads would see it. Emissivity of molten Cu alloys near 1.6 um is low and changes on melting and oxidation: a 50 % emissivity error is about 80-100 K at 1,350 K (Wien, estimate), so use it as a relative signal.")

pyro2_add = EUR["ACCTAPMHPW1M"] * FX * US_OPTRIS
add(option_id="Q-PYRO2", area="monitoring",
    label="Two-color ratio pyrometer (Optris CTratio 2MH, 1.45-1.75 um, 375-1,500 C) with air purge and window, into a Mesa 7I87: pool temperature to laser power",
    cost_low=r2((EUR["CTR2MH"] + EUR["ACCTAPMHPW1M"]) * FX + 100 + MESA7I87), cost_expected=r2(GTS_CTRATIO2M + pyro2_add + MESA7I87 + 40),
    cost_high=r2(1.3 * (GTS_CTRATIO2M + pyro2_add + MESA7I87 + 40)),
    lead_weeks_low=5, lead_weeks_expected=6, lead_weeks_high=10, build_hours=6, wall_kw=0.0,
    compat="monitoring=pyrometer",
    function_metrics=fm("power_ss", measures="temperature, two color, 1.45-1.75 um", control="laser power",
                        rate_hz=None, resolution_mm=None, abs_error_k_cu=50, integration_h=30, cu_risk=0.35, env_risk=0.05,
                        quote_only=False, beam_gate="pass", cu_ded_published="none found"),
    safety_pass="yes", status="listing (Global Test Supply); catalog (Optris EUR list, low); estimate (high)",
    source_url="; ".join([U["gts"], U["optris_pl"] + " (CTratio 2MH EUR 2,650; ACCTAPMHPW1M EUR 90)", U["ecb"], U["mesa"]]),
    read_utc="2026-12-17 04:20 UTC",
    notes="Ratio pyrometers cancel a gray emissivity; copper alloys are not gray, so expect a smaller but nonzero error (abs_error_k_cu is an estimate). Response time not in the price list (not read). Impac (Advanced Energy) ISR and Kleiber KGA ratio pyrometers are quote only and not read this session.")

xi = (EUR["XI05M"] + EUR["ACXI05MAPL"]) * FX
add(option_id="Q-XI05M", area="monitoring",
    label="Short-wave thermal camera Optris Xi 05M (500-540 nm, 900-2,450 C, 396 x 300 px at 20 Hz, 500 Hz line mode) with laminar air purge and window: pool size and temperature to laser power",
    cost_low=r2(xi + 100), cost_expected=r2(xi * US_OPTRIS + 40), cost_high=r2(1.3 * (xi * US_OPTRIS + 40)),
    lead_weeks_low=2, lead_weeks_expected=6, lead_weeks_high=10, build_hours=8, wall_kw=0.0,
    compat="monitoring=thermal_camera",
    function_metrics=fm("power_ss", measures="temperature field above 900 C (pool)", control="laser power",
                        rate_hz=20, resolution_mm=0.1, integration_h=60, cu_risk=0.25, env_risk=0.05, quote_only=False,
                        beam_gate="pass", cu_ded_published="none found"),
    safety_pass="yes", status="catalog (Optris EUR list); estimate (US street factor, high)",
    source_url="; ".join([U["optris_pl"] + " (Xi 05M EUR 2,900; ACXI05MAPL EUR 225)", U["ecb"], U["gts"]]),
    read_utc="2026-12-17 04:19 UTC",
    notes="Green band: copper absorbs (so emits) 41-46 % at 450-515 nm against 2.7 % at 1,070 nm (custom-ded/survey/physics.md), so the emissivity error is smallest here. Sees only the pool (900 C and up), not the wall's heat build-up.")

pi = (EUR["PI08M"] + 200) * FX
add(option_id="Q-PI08M", area="monitoring",
    label="Short-wave thermal camera Optris PI 08M (780-820 nm, 575-1,900 C, 764 x 480 px at 32 Hz, 1 kHz line mode): pool and the hot wall top to laser power or dwell",
    cost_low=r2(pi + 100), cost_expected=r2(pi * US_OPTRIS + 40), cost_high=r2(1.3 * (pi * US_OPTRIS + 40)),
    lead_weeks_low=2, lead_weeks_expected=6, lead_weeks_high=10, build_hours=8, wall_kw=0.0,
    compat="monitoring=thermal_camera",
    function_metrics=fm("power_ss", measures="temperature field above 575 C", control="laser power or dwell",
                        rate_hz=32, resolution_mm=0.1, integration_h=60, cu_risk=0.3, env_risk=0.05, quote_only=False,
                        beam_gate="pass", cu_ded_published="none found"),
    safety_pass="yes", status="catalog (Optris EUR list); estimate (EUR 200 for purge and mount, US factor, high)",
    source_url="; ".join([U["optris_pl"] + " (PI 08M EUR 3,850; PI 1M EUR 3,150, N64 1,064 nm notch EUR 1,580)", U["ecb"], U["gts"]]),
    read_utc="2026-12-17 04:19 UTC",
    notes="The cheaper PI 1M (0.85-1.1 um) sees the laser: its N64 notch is centered on 1,064 nm and CuDED-1's Raycus emits at 1,080 nm, so it fails the gate until Optris confirms the notch covers 1,080 nm. The wall study's top of wall reaches 480-690 C by layer 80, partly below this camera's 575 C floor.")

add(option_id="Q-LWIR", area="monitoring",
    label="Low-cost LWIR microbolometer (TOPDON TC001: 256 x 192, 25 Hz, up to 550 C) behind a germanium window: interlayer wall temperature for a dwell rule (no pool)",
    cost_low=r2(LEPTON + 100 + 100), cost_expected=r2(TC001 + 150 + 30), cost_high=r2(TC001 + 300 + 50),
    lead_weeks_low=1, lead_weeks_expected=1, lead_weeks_high=3, build_hours=4, wall_kw=0.0,
    compat="monitoring=thermal_camera",
    function_metrics=fm("power_ss", measures="wall temperature 150-550 C (relative)", control="dwell",
                        rate_hz=25, resolution_mm=0.5, integration_h=25, cu_risk=0.6, env_risk=0.05, quote_only=False,
                        beam_gate="pass (germanium absorbs at 1,080 nm)", cu_ded_published="none found"),
    safety_pass="yes", status="listing (TC001, Lepton); estimate (germanium window, carrier board, mount)",
    source_url="; ".join([U["tc001"], U["lepton"]]), read_utc="2026-12-17 04:19 UTC",
    notes="Low: a Lepton 3.5 ($172.00, up to 400 C in low gain) with a carrier board and window ($100 each, estimates). Copper alloys have low and changing emissivity at 8-14 um, and the wall top passes 550 C near layer 80 (wall study), so the reading is a trend for a dwell rule, not a temperature.")

add(option_id="Q-LINESCAN", area="monitoring",
    label="Commercial blue-laser line profile scanner (Keyence LJ-X8000, Micro-Epsilon scanCONTROL 30xx/BL, LMI Gocator class): wall-top profile between layers, layer-wise Z and step",
    cost_low=6000, cost_expected=10000, cost_high=18000, lead_weeks_low=2, lead_weeks_expected=4, lead_weeks_high=8,
    build_hours=10, wall_kw=0.0, compat="monitoring=line_scanner;mount=z_carriage",
    function_metrics=fm("scan1", measures="wall-top profile", control="layer-wise Z offset and step (and per-segment feed)",
                        rate_hz=None, resolution_mm=0.01, integration_h=60, cu_risk=0.2, env_risk=0.1, quote_only=True,
                        beam_gate="pass (scanner laser inside the Class 1 box; LSO lists it)", cu_ded_published="none found"),
    safety_pass="yes (LSO lists the scanner's own laser)", status="quote only; estimate",
    source_url=U["scan"], read_utc="2026-12-17 04:26 UTC",
    notes="No public price for Keyence, Micro-Epsilon or LMI (all quote); the range is an estimate. Heralic et al. 2012 used a line scanner with iterative learning control for height in laser wire deposition. Shiny copper gives specular glints; the blue-line models are sold for hot glowing parts.")

add(option_id="Q-DIYLINE", area="monitoring",
    label="DIY triangulation: 405 nm line laser module, the Blackfly S with a 25 mm lens and a 405 nm bandpass; scans the wall top between layers",
    cost_low=r2(ARDUCAM + FBH405 + 30 + 20), cost_expected=r2(BFS + MVL25 + FBH405 + 60 + 40), cost_high=r2(BFS + MVL25 + FBH405 + 300 + 100),
    lead_weeks_low=1, lead_weeks_expected=4, lead_weeks_high=6, build_hours=12, wall_kw=0.0,
    compat="monitoring=line_scanner;mount=z_carriage",
    function_metrics=fm("diyline1", measures="wall-top profile", control="layer-wise Z offset and step", rate_hz=226,
                        resolution_mm=0.05, integration_h=80, cu_risk=0.25, env_risk=0.1, quote_only=False,
                        beam_gate="pass (line laser inside the Class 1 box; LSO lists it)", cu_ded_published="none found"),
    safety_pass="yes (LSO lists the line laser)", status="listing (camera, lens, filter); estimate (line laser $30-300, mount)",
    source_url="; ".join([U["bfs"], U["mvl"], U["fbh405"], U["arducam"]]), read_utc="2026-12-17 04:22 UTC",
    notes="Low: the Arducam with its M12 lens instead of the Blackfly S. The 405 nm line laser module was not read (estimate). Same use as Q-LINESCAN at a tenth of the price, with more integration.")

add(option_id="Q-TOUCH", area="monitoring",
    label="Touch probe beside the nozzle (Tormach passive probe) touching off the wall end every 5 layers with G38.2; layer-wise Z and step",
    cost_low=60, cost_expected=r2(TORMACH + 30), cost_high=r2(TORMACH + 200 + 50),
    lead_weeks_low=1, lead_weeks_expected=1, lead_weeks_high=2, build_hours=6, wall_kw=0.0,
    compat="monitoring=touch_probe;mount=z_carriage",
    function_metrics=fm("touch5", measures="wall-top height (contact)", control="layer-wise Z offset and step every 5 layers",
                        rate_hz=0.1, resolution_mm=0.01, integration_h=20, cu_risk=0.05, env_risk=0.15, quote_only=False,
                        beam_gate="pass", cu_ded_published="none found", seconds_per_touch=15),
    safety_pass="yes", status="listing (Tormach); estimate (generic probe low, bracket, retract)",
    source_url=U["tormach"], read_utc="2026-12-17 04:28 UTC",
    notes="Low: a generic NPN 3D touch probe ($40, estimate) and a $20 bracket. High adds a pneumatic retract ($200, estimate). The stylus sits 5-10 mm above the nozzle tip so it never meets the wall while printing; the bed brings the wall end under it. It touches a 480-690 C wall top (wall study) and lives in powder: the passive probe is not rated for either (estimate). Optics-independent, so copper's reflectivity does not matter.")

add(option_id="Q-CLAMIR", area="monitoring",
    label="Clamir (New Infrared Technologies): on-axis 64 x 64 PbSe MWIR camera at 1,000 fps on the head's optical port, holds melt-pool width by laser power (0-10 V)",
    cost_low=20000, cost_expected=30000, cost_high=45000, lead_weeks_low=6, lead_weeks_expected=10, lead_weeks_high=16,
    build_hours=8, wall_kw=0.0, compat="monitoring=camera_coax;needs=head_camera_port",
    function_metrics=fm("power_ss", measures="pool width (MWIR, on axis)", control="laser power (0-10 V)", rate_hz=1000,
                        resolution_mm=None, integration_h=20, cu_risk=0.35, env_risk=0.02, quote_only=True,
                        beam_gate="pass if the port is capped when the camera is off", cu_ded_published="none found (copper not in its material list)"),
    safety_pass="yes (port capped when off)", status="quote only; estimate (price, lead)",
    source_url=U["clamir"] + "; https://www.clamir.com/frequently-asked-questions/ (tested with Trumpf, Laserline, Precitec and Coherent optics; read 2026-12-17 04:26 UTC)",
    read_utc="2026-12-17 04:26 UTC",
    notes="Needs head optics that pass the melt pool's emission above 1.1 um to an optical port (BK7 lenses limit it); its software runs on Windows 10. Its 0-10 V output drives the laser directly, with LinuxCNC giving laser-on, so LinuxCNC integration is small. Price is an estimate (no public price).")

add(option_id="Q-STRATONICS", area="monitoring",
    label="Stratonics ThermaViz: dual-wavelength imaging pyrometer, melt-pool temperature field for monitoring and control",
    cost_low=40000, cost_expected=60000, cost_high=90000, lead_weeks_low=8, lead_weeks_expected=12, lead_weeks_high=20,
    build_hours=10, wall_kw=0.0, compat="monitoring=thermal_camera",
    function_metrics=fm("power_ss", measures="temperature field (two wavelength)", control="laser power", rate_hz=None,
                        resolution_mm=None, integration_h=60, cu_risk=0.3, env_risk=0.05, quote_only=True, beam_gate="pass",
                        cu_ded_published="none found"),
    safety_pass="yes", status="quote only; estimate (price, lead)", source_url=U["strat"], read_utc="2026-12-17 04:24 UTC",
    notes="Price and lead are estimates; the page gives no specs.")

add(option_id="Q-PROMOTEC", area="monitoring",
    label="Promotec laser-process temperature monitoring and control for cladding (product not read: site error)",
    cost_low=15000, cost_expected=25000, cost_high=40000, lead_weeks_low=6, lead_weeks_expected=10, lead_weeks_high=16,
    build_hours=8, wall_kw=0.0, compat="monitoring=pyrometer",
    function_metrics=fm("power_ss", measures="temperature", control="laser power", rate_hz=None, resolution_mm=None,
                        integration_h=40, cu_risk=0.45, env_risk=0.05, quote_only=True, beam_gate="pass", cu_ded_published="none found"),
    safety_pass="yes", status="quote only; estimate (price, lead, function)", source_url=U["promotec"],
    read_utc="2026-12-17 04:25 UTC", notes="Kept as a quote-only reference; everything in this row is an estimate.")

add(option_id="Q-OEM", area="monitoring",
    label="Closed loops sold only with whole DED machines (DM3D DMD closed-loop feedback and vision system; Optomec LENS; InssTek DMT): not available for CuDED-1",
    cost_low=0, cost_expected=0, cost_high=0, lead_weeks_low=0, lead_weeks_expected=0, lead_weeks_high=0,
    build_hours=0, wall_kw=0.0, compat="monitoring=oem_only",
    function_metrics=json.dumps(dict(law=None, measures="height and pool (maker's)", control="maker's closed loop",
                                     integration_h=None, quote_only=True, beam_gate="n/a", fit_cuded1=False,
                                     cu_ded_published="DM3D lists copper among its materials")),
    safety_pass="n/a", status="quote only (machines only)", source_url=U["dm3d"] + "; https://optomec.com/ (no content read); https://www.insstek.com/ (no closed-loop wording on the home page, read 2026-12-17 04:24 UTC)",
    read_utc="2026-12-17 04:26 UTC",
    notes="Cost 0 means not applicable: these are not sold for retrofit. Useful through the Mines and Utah trial (decision 8): log their layer heights and corrections on NAB to set CuDED-1's step.")

with open(HERE / "options.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    for r in rows:
        w.writerow(r)
print(f"{len(rows)} options -> options.csv (US street factor for Optris {US_OPTRIS})")
