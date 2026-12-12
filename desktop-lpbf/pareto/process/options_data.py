"""Bought-part options for the laser and optics of a 120 V, 300 W desktop LPBF (issue 390, 2026-12-12).

One dict per option, in the shared Pareto format's terms. build_options.py turns these, plus the process rows
computed by process_pareto.py, into options.csv. Prices are as listed or as data sheets give them; "estimate" says
so in `status`. Exact figures stay here and in the CSV; comments and the README round to the nearest $500.

Cost columns: low = listed price + shipping (no tax, best case); expected = low x (1 + Utah tax) where a seller
collects it; high = expected + the risk noted in each row (customs, return shipping, a range of listings).
Lead days: calendar days from the order to the part in hand at BYU.
"""
from __future__ import annotations

TAX = 0.0745            # Provo, Utah combined sales tax, as lean/README.md uses (purchases may be tax-exempt: low end)
PO_DAYS = (7, 14, 21)   # BYU purchase order for one item over $3,500 (lean/README.md, cost-scenarios.md); estimate
NOPRICE = ("No priced listing was found on 2026-12-12 (07:47-07:58Z): GoPhotonics asks for a quote, and eBay, Laser "
           "Resale (all 26 fiber lasers), Surplus Record (all 17 IPG listings) and CAE show none. PicClick's eBay "
           "mirror (through the lab rig, 08:53Z) shows none either: its YLM listings are 5-100 W modules, QCW units and "
           "pump parts, plus one used YLM-200-AC (200 W) at $4,200, and SPI's only laser listing is a 1 kW unit.")

# Sources read in this run (UTC times are when the page was read)
SRC = {
    "ipg_ylr_ds": ("https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf",
                   "2026-12-12T06:53Z"),
    "gop_ylr300": ("https://www.gophotonics.com/products/lasers/ipg-photonics/29-152-ylr-300-ac", "2026-12-12T06:52Z"),
    "ylr_guide": ("https://manualedistruzioni.it/ipg/measuring-instrument/ylr-series/user-manual/20cai",
                  "2026-12-12T06:57Z"),
    "g_ylr300": ("https://www.google.com/search?q=%22YLR-300-AC%22+IPG+used&hl=en", "2026-12-12T06:54Z"),
    "g_ylr200ac": ("https://www.google.com/search?q=%22YLR-200-AC%22+ebay&hl=en", "2026-12-12T06:56Z"),
    "spi_qube_ac": ("https://lasphotonics.com/wp-content/uploads/2019/06/redPOWER_QUBE-AC-Datasheet.pdf",
                    "2026-12-12T06:57Z"),
    "trufiber_pc": ("https://www.lasphotonics.com/wp-content/uploads/2022/09/TRUMPF-technical-data-sheet-TruFiber-P-compact.pdf",
                    "2026-12-12T06:57Z"),
    "ipg_ylm_sm": ("http://download.rockweld.cz/IPG-Laser/PROSPEKT/YLM_Series_SM_IPG.pdf", "2026-12-12T06:57Z"),
    "lr_7955": ("https://www.laserresale.com/?fa=app.view&it=7955", "2026-12-12T06:55Z"),
    "lr_fiber": ("https://www.laserresale.com/?fa=app.browse&type=12", "2026-12-12T06:55Z"),
}

# 120 V current at full output: input watts / (120 V x 0.95 power factor); 48 V modules through a 92 % supply
# (the same rule as fast-track/sourcing/power_120v_check.py)
def amps_120(p_in_w, dc48=False):
    return round(p_in_w / (0.92 if dc48 else 1.0) / (120.0 * 0.95), 1)


def spot_um(beam_mm, m2=1.1, lam_um=1.070, f_mm=254.4):
    """1/e2 focal diameter, 4 M2 lambda f / (pi D) (optics.py spot_d)."""
    import math
    return round(4 * m2 * lam_um * 1e-3 * f_mm / (math.pi * beam_mm) * 1e3, 1)


def listing(price, ship, extra_high=0.0, tax=True):
    low = price + ship
    exp = low * (1 + TAX) if tax else low
    return round(low, 2), round(exp, 2), round(exp + extra_high, 2)


# --------------------------------------------------------------------------------------------------------------
# Lasers (area laser_optics, part "laser")
# --------------------------------------------------------------------------------------------------------------
LASERS = [
    dict(
        option_id="LO-LAS-01", part="laser",
        description="IPG YLR-300-AC, new: 300 W CW single-mode, 1070 nm, air-cooled, 100-240 V, 5 mm affixed collimator",
        vendor="IPG Photonics (Oxford MA)", part_numbers="YLR-300-AC (single-mode, 5 mm affixed collimator)", qty=1,
        cost=(12000.0, 16000.0, 23000.0), lead=(70 + PO_DAYS[0], 77 + PO_DAYS[1], 84 + PO_DAYS[2]), byu_hours=6.0,
        safety_pass="yes",
        safety_notes="Class 4 (IEC 60825-1). Two-loop hardware interlock, emission and error outputs per IPG's YLR user "
                     "guide; a corded 120 V unit (a used one's cord ends bare, LO-LAS-02, so a plug may have to be "
                     "fitted; plug lockout as its disconnect: Facilities to confirm). "
                     "Back-reflection protection not stated on the sheet: ask IPG.",
        metrics=dict(power_W=300, wavelength_nm=1070, M2="<1.1", beam_mm=5.0, spot_um_f254=spot_um(5.0),
                     input_W=1000, current_A_120V=amps_120(1000),
                     nameplate_A_120V="10.4 (1,250 VA max on a used unit's label, Mar 2020, LO-LAS-02)",
                     circuit="its own 120 V 20 A (NEMA 5-20)",
                     cooling="air", interfaces="rear analog, RS-232 or Ethernet; modulation 0-50 kHz",
                     collimator_options_mm="5 (standard), 2.5 or 7.5 (affixed options)",
                     chassis="448 x 500 x 177 mm, <30 kg"),
        status="estimate", src="ipg_ylr_ds",
        notes="Specs from IPG's YLR data sheet rev. 2/26 (200 and 300 W air-cooled: single-phase 100-240 VAC; single-mode "
              "M2 < 1.1; 5 mm affixed collimator up to 400 W, 2.5 or 7.5 mm options; analog, RS-232 or Ethernet) and "
              "GoPhotonics (1,000 W consumption); the YLR guide gives >30 % wall-plug efficiency, consistent. Price and lead "
              "time are not published: cost is an ESTIMATE scaled from IPG's 500 W single-mode budgetary quote in "
              "desktop-lpbf/quotes/ipg-ylr-500-u3-sm-ac.md, and lead is that quote's 10-12 weeks ARO plus a BYU PO. "
              "Ask IPG (README questions).",
    ),
    dict(
        option_id="LO-LAS-02", part="laser",
        description="IPG YLR-300-AC, used, as-is, from Seoul (eBay seller in Seoul, listing title SEM-I-1675)",
        vendor="eBay seller in Seoul, South Korea (10,792 ratings, 100 %)", part_numbers="IPG YLR-300-AC (title SEM-I-1675=P28)",
        qty=1, cost=listing(2999.90, 1265.80, extra_high=300.0), lead=(7, 12, 28), byu_hours=8.0,
        safety_pass="yes",
        safety_notes="As rank 1 if its interlock loops and emission indicators work; 'power on tested, not functional "
                     "tested', no returns: check the interlock (control/README.md section 5) before first emission. "
                     "One listing photo shows its display reading 'Error: Fiber Interlock': ask what caused it before "
                     "buying (an open fiber interlock can mean a damaged or unplugged delivery fiber).",
        metrics=dict(power_W=300, wavelength_nm=1070, M2="<1.1 (if the unit meets its sheet)", beam_mm=5.0,
                     spot_um_f254=spot_um(5.0), input_W=1000, current_A_120V=amps_120(1000), cooling="air",
                     collimator="not shown in the search result: ask",
                     nameplate="100-120/200-240 VAC, 1-ph, 1,250 VA max (10.4 A at 120 V); manufactured Mar 2020 "
                               "(label in the listing's photos)",
                     mains="cord through a terminal cover (L1, PE, L2), bare ends; fuses F1, F2 T 15 A 250 V",
                     rear_panel="INTERFACE (heavy-duty rectangular, its Phoenix Contact 1460349 hood fitted), REMOTE "
                                "E-STOP, ETHERNET (RJ45), OPTICAL OUTPUT",
                     display_in_photos="one photo shows 'Error: Fiber Interlock'"),
        status="quote", src="g_ylr300",
        source_url="https://picclick.com/IPG-used-YLR-300-AC-Ytterbium-Single-mode-CW-Lasers-300W-205227463478.html",
        read_utc="2026-12-12T08:40Z",
        notes="Price from Google's result for the eBay listing (US $2,999.90 + $1,265.80 shipping, a seller with 10,737 "
              "ratings, 100 % positive), read 2026-12-12T06:54Z through the lab Pi; eBay itself returns its error page to "
              "the runner, WebFetch and the Pi rig, so the listing was not opened (one screenshot). High adds $300 for "
              "customs brokerage. Unverified: collimator, hours, label, returns. A web-search snippet for what looks like the "
              "same listing on ebay.de (item 205227463478, US $2,999.90, 'power-on tested but not functionally tested') "
              "says the seller was away until late October 2025, so the listing may be old. PicClick's mirror of the "
              "eBay listing, read through the lab rig at 08:40Z, shows it still up: item 205227463478, 'Only 1 left', 7 "
              "watchers, 0 sold, '695 days for sale on eBay', $2,999.90 Buy It Now + $1,265.80 shipping, eBay Money "
              "Back Guarantee, seller with 10,792 ratings (100 %), Seoul, ships worldwide, 'selling as it is', 33 kg. "
              "Another used YLR-300-AC, 'tested', showed at $7,500 in a PicClick snippet at 07:55Z; PicClick's search "
              "at 08:39Z no longer shows it.",
    ),
    dict(
        option_id="LO-LAS-03", part="laser",
        description="IPG YLR-200-AC-Y11, used: 200 W CW single-mode, air-cooled, 100-240 V (eBay, US seller)",
        vendor="eBay seller in the US (99.4 % positive)", part_numbers="IPG YLR-200-AC-Y11", qty=1,
        cost=listing(2499.99, 99.99, extra_high=3400.0), lead=(5, 8, 14), byu_hours=6.0, safety_pass="yes",
        safety_notes="As rank 1 (same YLR family, two-loop interlock).",
        metrics=dict(power_W=200, wavelength_nm=1070, M2="<1.1", beam_mm=5.0, spot_um_f254=spot_um(5.0), input_W=700,
                     current_A_120V=amps_120(700), cooling="air"),
        status="estimate", src="g_ylr200ac",
        notes="Google's summary of the eBay listing, read 2026-12-12T06:56Z: $2,499.99 or Best Offer + $99.99 shipping, "
              "seller 99.4 % positive; listing not opened (eBay blocked). The high end is the $5,999.00 Buy It Now another "
              "result showed for the same model. 700 W input (GoPhotonics, PR 376). PicClick's eBay mirror, searched "
              "through the lab rig at 08:39-08:41Z, does NOT show this listing, so it may have ended: it shows a "
              "YLR-200-AC-Y11 'New - Open box' at $5,999.00 or offer (item 226967377561, Pennsylvania, seller with 8 "
              "ratings, ships to US), a Rofin-Baasel YLR-200-AC 'without laser head' at $4,960.02, and the same PA "
              "seller's used 'YLR-200 Laser System' at $3,200 (item 226958221337, 2 units, variant not given: ask "
              "whether it is the AC model before counting it as 120 V).",
    ),
    dict(
        option_id="LO-LAS-04", part="laser",
        description="IPG YLR-200-SM-EOS, used, refurbished by IPG (parts.csv L1b): 200 W single-mode, 110-230 V, "
                    "probably water-cooled",
        vendor="eBay (Houston TX)", part_numbers="IPG YLR-200-SM-EOS (eBay 257041174571)", qty=1,
        cost=(2450.00 + 150.0, (2450.00 + 150.0) * (1 + TAX), (2600.00 + 150.0) * (1 + TAX) + 2500.0),
        lead=(5, 8, 14), byu_hours=10.0, safety_pass="yes",
        safety_notes="Same family; if water-cooled it adds a chiller on its own circuit (circuit C) and a flow interlock.",
        metrics=dict(power_W=200, wavelength_nm=1070, M2="<1.1", beam_mm=5.0, spot_um_f254=spot_um(5.0), input_W=800,
                     current_A_120V=amps_120(800), cooling="probably water (Artisan's page for the model)"),
        status="quote", src=None,
        source_url="https://www.ebay.com/itm/257041174571", read_utc="2026-12-12T08:46Z",
        notes="Read 2026-12-11 by PR 375/376 (parts.csv L1b: $2,450, 'Refurbished by the original Manufacturer', 30-day "
              "returns). eBay blocks the rig; PicClick's mirror (through the rig, 08:46:51Z) shows it still up: 'IPG "
              "FIBER LASER IPG - YLR-200-SM-EOS, Germany.', $2,450.00, 30-day returns, 1 left, 12 watchers, 0 sold, "
              "501 days listed, seller with 202 ratings (100 %), Houston TX, ships to US. Supply 110-230 VAC from IPG's older YLR-SM sheet; the label decides. "
              "High adds a 120 V chiller ($1,000-2,500, parts.csv L10).",
    ),
    dict(
        option_id="LO-LAS-05", part="laser",
        description="SPI redPOWER QUBE AC 300 W (TRUMPF TruFiber 300 P compact), new: 1080 nm, M2 1.1 (20 um fiber), "
                    "air-cooled, 100-240 V, back-reflection protection",
        vendor="SPI Lasers UK (TRUMPF group)", part_numbers="redPOWER QUBE AC 300 W, 20 um fiber / TruFiber 300 P compact (FD44-A)",
        qty=1, cost=(14000.0, 19000.0, 26000.0), lead=(56 + PO_DAYS[0], 84 + PO_DAYS[1], 112 + PO_DAYS[2]),
        byu_hours=16.0, safety_pass="yes",
        safety_notes="Class 4; interlock and back-reflection protection per SPI's sheet; a new ftctl backend has to "
                     "re-run the interlock check (controls run).",
        metrics=dict(power_W=300, wavelength_nm=1080, M2="1.1 +- 0.1", beam_mm="set by the collimator bought",
                     spot_um_f254=spot_um(5.0, lam_um=1.080), current_range_A="5-12 (100-240 V)",
                     current_A_120V=10.0, cooling="air", modulation_kHz=50,
                     back_reflection="patented protection (sheet)", chassis="5U 19 in., 621 mm deep"),
        status="estimate", src="spi_qube_ac",
        notes="SPI's QUBE AC sheet: 300 W and 500 W, 100-240 V, 5-12 A and 8-20 A, M2 1.1 +- 0.1 with the 20 um fiber, "
              "1080 nm, 'Patented back reflection protection'. TRUMPF's TruFiber P compact sheet: 300 P, 20 um cable, "
              "BPP 0.38 mm mrad, 1078-1082 nm, air. Price and lead by quote: ESTIMATE. Needs a collimator (LO-COL-04) "
              "and a coating check of the head, lens and window at 1080 nm. Un-polarised (SPI's sheet). TRUMPF still "
              "lists the TruFiber 30x P compact (FD 44), with no price (read 07:58Z); MeetOptics shows the 300 P "
              "compact (FD44-A) as 'no longer available' (07:52Z snippet). No used QUBE AC 300 or TruFiber 300 P "
              "compact with a price was found (eBay, Laser Resale, Surplus Record, Machineseeker, 07:47-07:58Z); an "
              "older TruFiber 300 (2009) showed at GBP 4,950 on eBay UK (snippet), input voltage unknown. PicClick's "
              "eBay mirror (US), searched through the lab rig at 08:52-08:53Z for 'redPOWER QUBE', 'SPI QUBE laser' and "
              "'TruFiber 300', shows no QUBE AC 300 or TruFiber 300: one 1 kW SPI (SP-1000B) and unrelated items.",
    ),
    dict(
        option_id="LO-LAS-06", part="laser",
        description="IPG YLM-300-AC module + Mean Well RSP-1600-48 supply: 300 W single-mode, 48 V DC, air-cooled",
        vendor="IPG Photonics + Mean Well distributor", part_numbers="YLM-300-AC; RSP-1600-48", qty=1,
        cost=(10000.0, 14000.0, 20000.0), lead=(70 + PO_DAYS[0], 91 + PO_DAYS[1], 120 + PO_DAYS[2]), byu_hours=14.0,
        safety_pass="yes",
        safety_notes="Class 4; the 48 V supply adds DC wiring, fusing and an enable to the safety chain (controls run).",
        metrics=dict(power_W=300, wavelength_nm=1070, M2="<1.05", BPP_mm_mrad=0.37, input_W_48V=900,
                     current_A_120V=amps_120(900, dc48=True), cooling="air",
                     interfaces="Ethernet, RS-232 or analog", fiber_end="not stated on the 2012 sheet"),
        status="estimate", src="ipg_ylm_sm",
        notes="IPG YLM-SM sheet (2012): 200/300/400 W, 48 V DC, 600/900/1,200 W, BPP 0.37, M2 < 1.05. Whether IPG still "
              "sells the series is unknown. Price and lead: ESTIMATE. Polarization: random (the sheet). " + NOPRICE,
    ),
    dict(
        option_id="LO-LAS-07", part="laser",
        description="IPG YLM-400-AC module + Mean Well RSP-1600-48 supply: 400 W single-mode on 120 V",
        vendor="IPG Photonics + Mean Well distributor", part_numbers="YLM-400-AC; RSP-1600-48", qty=1,
        cost=(12000.0, 16500.0, 23000.0), lead=(70 + PO_DAYS[0], 91 + PO_DAYS[1], 120 + PO_DAYS[2]), byu_hours=14.0,
        safety_pass="yes", safety_notes="As LO-LAS-06.",
        metrics=dict(power_W=400, wavelength_nm=1070, M2="<1.05", input_W_48V=1200,
                     current_A_120V=amps_120(1200, dc48=True), cooling="air"),
        status="estimate", src="ipg_ylm_sm",
        notes="The only 400 W single-mode found that runs on 120 V. RSP-1600-48 gives 1,286 W on 115 V (Mean Well), "
              "enough for 1,200 W. Price and lead: ESTIMATE; may be discontinued. " + NOPRICE + " GoPhotonics lists "
              "its draw as 120 W, against 900 W for the YLM-300-AC (a data error on that page).",
    ),
    dict(
        option_id="LO-LAS-08", part="laser",
        description="JPT CW-300 single-mode + 48 V supply (PRC): 300 W, 1080 nm, air-cooled",
        vendor="JPT Opto-electronics (Shenzhen) via a distributor", part_numbers="JPT CW-300W SM; RSP-2000-48", qty=1,
        cost=(5000.0, 8000.0, 12000.0), lead=(21, 42, 70), byu_hours=20.0, safety_pass="yes",
        safety_notes="Class 4; interface manual not read: confirm a hardware interlock input before buying.",
        metrics=dict(power_W=300, wavelength_nm=1080, BPP_mm_mrad="<=0.4", input_W_48V=1200,
                     current_A_120V=amps_120(1200, dc48=True), cooling="air"),
        status="estimate", src=None,
        source_url="https://jpt.astron-japan.co.jp/products/cw/2410-CW05_CW-200W_300W_500W.html",
        read_utc="2026-12-12T08:59Z",
        notes="Data from JPT's Japanese distributor (PR 376), re-read through the lab rig at 2026-12-12T08:59Z: the same "
              "specs (BPP <= 0.4 mm mrad at 14 um, 1080 +- 10 nm, 5 m cable, air-cooled, 48 V DC, 1,200 W maximum "
              "input for the 300 W, 20 kHz modulation, 10-40 C) and still no price: ESTIMATE. PicClick's eBay mirror "
              "(through the rig, 08:53Z) finds no 'JPT CW 300W single mode', only a 500 W JPT cleaning machine. Needs a "
              "QBH collimator, a 1080 nm coating check and a new backend. PRC-made: check whether the funds allow it.",
    ),
    dict(
        option_id="LO-LAS-09", part="laser",
        description="Raycus RFL-C330-LM, new old stock (PRC): 350 W CW, 1080 nm, water-cooled, 48 V DC",
        vendor="Laser Resale (listing 7955, eastern Massachusetts)", part_numbers="Raycus RFL-C330-LM", qty=1,
        cost=(3100.0 + 300.0 + 450.0, (3100.0 + 300.0 + 450.0) * (1 + TAX), (3100.0 + 600.0 + 450.0) * (1 + TAX) + 2500.0),
        lead=(7, 12, 21), byu_hours=24.0, safety_pass="yes",
        safety_notes="Class 4; mode (single or multi) not stated; water-cooled: chiller, its circuit and a flow interlock.",
        metrics=dict(power_W=350, wavelength_nm=1080, input_A_48V=30, current_A_120V=amps_120(1440, dc48=True),
                     cooling="water", mode="not stated (125 um fiber OD)"),
        status="quote", src="lr_7955",
        notes="Listing read live 2026-12-12T06:55Z: asking $3,100, 2021, 'New or Like New'. Low/exp add freight "
              "$300 and a 48 V supply ($450, estimate); high adds $600 freight and a chiller ($2,500). Single-mode not "
              "confirmed, so the spot is unknown.",
    ),
    dict(
        option_id="LO-LAS-10", part="laser",
        description="Reference, not 120 V: IPG YLR-400-SM-EOS, used (parts.csv L1, OCO Industrial): 400 W, 200-240 V",
        vendor="OCO Industrial (El Paso TX)", part_numbers="IPG YLR-400-SM-EOS (M6860)", qty=1,
        cost=(2099.99 + 250.0, (2099.99 + 250.0) * (1 + TAX), 2699.99 * (1 + TAX) + 2500.0), lead=(5, 9, 14),
        byu_hours=10.0, safety_pass="yes",
        safety_notes="Needs a 208/240 V two-pole circuit with a lockable disconnect, which CB 154's plan didn't give a "
                     "laser (day0/cb154-facility.md); the atomizer heat exchanger's 1PA-3,5 may be free (the controls "
                     "run's plan C). Off the 120 V premise.",
        metrics=dict(power_W=400, wavelength_nm=1070, M2="<1.1", beam_mm=5.0, spot_um_f254=spot_um(5.0),
                     supply="200-240 V, 10 A (label)", current_A_120V="n/a", cooling="probably water"),
        status="quote", src=None,
        source_url="https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6860",
        read_utc="2026-12-12T08:33Z",
        notes="Kept as the reference the 120 V lasers are compared against (parts.csv L1, read 2026-12-11). Read live "
              "through the lab rig at 08:33:31Z, at a new URL (parts.csv's now returns 404): $2,099.99, '1 in stock - "
              "ready to ship', 'Used - Good Condition', 220 VAC single-phase, 100 lb, 26 x 30 x 16 in, ships from El "
              "Paso the same day (LTL freight for palletized loads; $250 freight is an estimate), 30-day guarantee "
              "with an RMA. The same seller lists a second unit, M6861, at $1,299.99 (LO-LAS-11). High adds a chiller. "
              "Process rate at the 76 um spot equals the 300 W's (configurations README section 1).",
    ),
]


# --------------------------------------------------------------------------------------------------------------
# Back reflection: a specular plate at focus, at field radius r from the lens axis, returns to the scanner pupil
# displaced by 2 k r, and couples exp(-(2 k r / (D/2))^2) into the fiber mode (process/optics.py cats_eye;
# process/out/ft1t3-optics.md section 4.2). R 0.90 (machined Al, bound) and 0.95 round-trip transmission.
# --------------------------------------------------------------------------------------------------------------
K_MIN = 0.58            # the LINOS f = 254.4 lens's smallest k (ft1t3-optics.md); the worst case for coupling
R_AL, T_ROUND = 0.90, 0.95
P_CORE_LIMIT = 1e-6     # W: the repo's "nothing reaches the core" line (ft1t3-optics.md section 4.3)


def br_core_w(r_mm, P=300.0, D=5.0, k=K_MIN):
    import math
    return R_AL * T_ROUND * P * math.exp(-(2 * k * r_mm / (D / 2)) ** 2)


def br_r_limit(P=300.0, D=5.0, k=K_MIN):
    """Field radius from the lens axis inside which a specular return puts more than 1 uW into the core."""
    import math
    return (D / 2) / (2 * k) * math.sqrt(math.log(R_AL * T_ROUND * P / P_CORE_LIMIT))


# The safety gate's stalled-beam check on rated panels (LAS-13; gate.py on claude/pareto-safety-20261212). Gates 1.8
# (fc69da62) to 1.12 (1fc2666f) compared a panel's 100 s rating with the peak irradiance of the focused beam 0.3 m past
# its focus (beam_irradiance_w_cm2; panel_w_cm2 here). 1.13 (4aef4e99, from PR 419) multiplies it by EN 12254's
# beam-size factor F(d) = d^1.2233 (d the beam's 1/e diameter in mm, held to 1-15 mm) over F of the rating's test beam
# (1 mm unless the maker states one), never less than 1 (rating_irradiance_w_cm2; panel_rating_w_cm2 here, which gives
# the same figures; 1.14 at 0bae5d8c and 1.15 at c261bff3 keep them for a 1 mm test beam). The safety run's
# two rated enclosures, both 0.3 m from the focus: the LSI hardwall's sheets
# (SAF-ENC-LSI-HARDWALL: 4,000 W/cm2 for 100 s, tested with a 1 mm beam), which 1.13 fails with FT-1's optics, and
# the bought Class 1 enclosure's panels (SAF-ENC-CLASS1-BOUGHT: 17,000 W/cm2). A thick-metal beam catch is screened
# on the power and the plate alone (guard_screen), whatever the optics: GUARD_PMAX_W. A design merged onto
# gate.baseline(), as the optimizer's gatelink does, carries FT-1's 254 mm and 5 mm unless it restates them; since 1.8
# a design that states no optics fails LAS-00.
GATE18_PANEL_M, GATE18_PANEL_W_CM2 = 0.3, 4000.0
CLASS1_PANEL_W_CM2 = 17000.0
BEAM_SIZE_EXP, BEAM_SIZE_D_MM = 1.2233, (1.0, 15.0)
# guard_screen's highest power for each beam catch the chamber options use (gate 1.9 at e4a70a13, unchanged in 1.10 at
# 89f30fa4, 1.11 at 893b5678, 1.12 at 1fc2666f, 1.13 at 4aef4e99, 1.14 at 0bae5d8c and 1.15 at c261bff3; the
# safety run's out/sibling-chamber-gate.json, now at 1.15: CH-08, CH-10, CH-12 and CH-15 fail LAS-13 at 300 W; CH-01 to CH-03 keep the baseline's; CH-16 and
# CH-18 keep the beam catch)
GUARD_PMAX_W = (("6.35 mm aluminum (the baseline and most chamber options)", 1278.0),
                ("12.7 mm aluminum (CH-07, the cube)", 3065.0), ("6 mm stainless (CH-09)", 328.0),
                ("4.8 mm stainless (CH-08, CH-10)", 249.0), ("3 mm stainless (CH-12, CH-15)", 141.0))
CATCH_OK = "passes with the baseline's or the cube's aluminum beam catch"


def panel_w_cm2(f_mm, beam_mm=5.0, P=300.0, m2=1.1, lam_nm=1070.0, dist_m=GATE18_PANEL_M):
    """The beam's peak irradiance dist_m past its focus (what gates 1.8 to 1.12 compared with a panel's rating)."""
    import math
    lam, f, w_in = lam_nm * 1e-9, f_mm * 1e-3, beam_mm * 1e-3 / 2
    w0 = m2 * lam * f / (math.pi * w_in)
    zr = math.pi * w0 ** 2 / (m2 * lam)
    w = w0 * math.sqrt(1 + (dist_m / zr) ** 2) * 100
    return 2 * P / (math.pi * w ** 2)


def _size_factor(d_mm):
    return min(max(d_mm, BEAM_SIZE_D_MM[0]), BEAM_SIZE_D_MM[1]) ** BEAM_SIZE_EXP


def _diameter_1e_mm(peak_w_cm2, P):
    import math
    return math.sqrt(2) * math.sqrt(2 * P / (math.pi * peak_w_cm2)) * 10    # sqrt(2) x the 1/e2 radius


def panel_rating_w_cm2(f_mm, beam_mm=5.0, P=300.0, m2=1.1, lam_nm=1070.0, dist_m=GATE18_PANEL_M, test_beam_mm=1.0):
    """What a panel's 100 s rating must cover under gate 1.13: the peak times F(d)/F(test beam), at least 1."""
    peak = panel_w_cm2(f_mm, beam_mm, P, m2, lam_nm, dist_m)
    return peak * max(1.0, _size_factor(_diameter_1e_mm(peak, P)) / _size_factor(test_beam_mm))


def panel_test_beam_mm(f_mm, beam_mm=5.0, P=300.0, m2=1.1, lam_nm=1070.0, rating=GATE18_PANEL_W_CM2):
    """The narrowest test beam (1/e, mm, rounded up to 0.1) whose rating holds at 0.3 m under 1.13; None if none does
    (the peak alone is over the rating)."""
    import math
    peak = panel_w_cm2(f_mm, beam_mm, P, m2, lam_nm)
    if peak > rating:
        return None
    d = min(max(_diameter_1e_mm(peak, P), BEAM_SIZE_D_MM[0]), BEAM_SIZE_D_MM[1])
    return max(1.0, math.ceil(10 * d * (peak / rating) ** (1 / BEAM_SIZE_EXP) - 1e-9) / 10)


def panel_hold_m(f_mm, beam_mm=5.0, P=300.0, m2=1.1, lam_nm=1070.0, rating=GATE18_PANEL_W_CM2):
    """How far past the focus (m, rounded up to 0.01) a rating tested with a 1 mm beam holds under 1.13."""
    import math
    lo, hi = GATE18_PANEL_M, 50.0
    if panel_rating_w_cm2(f_mm, beam_mm, P, m2, lam_nm, lo) <= rating:
        return lo
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if panel_rating_w_cm2(f_mm, beam_mm, P, m2, lam_nm, mid) <= rating else (mid, hi)
    return math.ceil(100 * hi) / 100


def panel_metrics(f_mm, beam_mm=5.0, P=300.0, m2=1.1, lam_nm=1070.0, suffix=""):
    """The rows' gate metrics: the peak (1.8 to 1.12), 1.13's figure and its verdicts on both rated enclosures."""
    e = panel_rating_w_cm2(f_mm, beam_mm, P, m2, lam_nm)
    t = panel_test_beam_mm(f_mm, beam_mm, P, m2, lam_nm)
    hold = panel_hold_m(f_mm, beam_mm, P, m2, lam_nm)
    lsi = ("pass" if e <= GATE18_PANEL_W_CM2 else
           (f"fail at 0.3 m with a 1 mm test beam ({CATCH_OK}); passes there with a rating for a {t:.1f} mm or "
            f"wider beam, or from {hold:.2f} m with a 1 mm one" if t else
            f"fail at 0.3 m whatever the test beam ({CATCH_OK}); holds from {hold:.2f} m with a 1 mm one"))
    return {f"panel_peak_W_cm2_0p3m{suffix}": round(panel_w_cm2(f_mm, beam_mm, P, m2, lam_nm)),
            f"gate113_panel_W_cm2_0p3m{suffix}": round(e), "gate113_lsi_panels": lsi,
            "gate113_class1_bought_panels": "pass" if e <= CLASS1_PANEL_W_CM2 else f"fail ({CATCH_OK})"}


def _and(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def catch_note(P=300.0):
    ok = [n for n, pm in GUARD_PMAX_W if P <= pm]
    bad = [n for n, pm in GUARD_PMAX_W if P > pm]
    parts = ([_and(ok) + " pass"] if ok else []) + ([_and(bad) + " fail"] if bad else [])
    return ("A thick-metal beam catch is screened on the power and the plate alone (guard_screen), whatever the "
            f"optics: at {P:.0f} W, " + "; ".join(parts) + ".")


def gate_note(f_mm, beam_mm=5.0, P=300.0, m2=1.1, lam_nm=1070.0):
    peak = panel_w_cm2(f_mm, beam_mm, P, m2, lam_nm)
    e = panel_rating_w_cm2(f_mm, beam_mm, P, m2, lam_nm)
    t = panel_test_beam_mm(f_mm, beam_mm, P, m2, lam_nm)
    hold = panel_hold_m(f_mm, beam_mm, P, m2, lam_nm)
    lsi = ("passes with the LSI hardwall's rated panels (4,000 W/cm2 for 100 s, tested with a 1 mm beam)"
           if e <= GATE18_PANEL_W_CM2 else
           "fails with the LSI hardwall's rated panels (4,000 W/cm2 for 100 s, tested with a 1 mm beam; "
           + (f"it passes at 0.3 m with a rating for a {t:.1f} mm or wider beam, or from {hold:.2f} m past the focus)"
              if t else f"no test beam passes it at 0.3 m; it passes from {hold:.2f} m past the focus)"))
    c1 = "passes" if e <= CLASS1_PANEL_W_CM2 else "FAILS"
    return (f"Gate 1.15 (LAS-13 as in 1.13, with EN 12254's beam-size factor): a stalled {P:.0f} W beam at "
            f"f = {f_mm:g} mm with a {beam_mm:g} mm beam counts as {e:,.0f} W/cm2 at 0.3 m ({peak:,.0f} at its peak, "
            f"which 1.8 to 1.12 compared), so it {lsi} and {c1} with the bought Class 1 enclosure's panels "
            f"(17,000 W/cm2). "
            + catch_note(P) + " Restate focal_length_mm and beam_diameter_mm in the gate design.")


# The nearest scanned point to the lens axis on each plate, with the lens axis 30 mm in front of the plate's
# center as drawn (process/README.md; ft1t3-optics.md: the T3 blanks start 16 mm from the axis).
NEAREST_MM = {"d25": 30.0 - 12.5, "d40": 30.0 - 20.0, "t3": 16.0, "bar1": 16.0}


# --------------------------------------------------------------------------------------------------------------
# Collimators (part "collimator")
# --------------------------------------------------------------------------------------------------------------
COLLIMATORS = [
    dict(option_id="LO-COL-01", part="collimator",
         description="IPG 5 mm affixed collimator (standard on single-mode YLR up to 400 W): 76 um spot at f = 254.4",
         vendor="IPG Photonics (with the laser)", part_numbers="YLR-SM affixed collimator, 5 mm", qty=1,
         cost=(0.0, 0.0, 0.0), lead=(0, 0, 0), byu_hours=0.0, safety_pass="yes", safety_notes="",
         metrics=dict(beam_mm=5.0, spot_um_f254=spot_um(5.0), rayleigh_mm=3.9,
                      br_r_1uW_mm=round(br_r_limit(300, 5.0), 1),
                      br_core_W_d40_nearest=br_core_w(NEAREST_MM["d40"], 300, 5.0),
                      br_core_W_t3_nearest=br_core_w(NEAREST_MM["t3"], 300, 5.0),
                      **panel_metrics(254.4, 5.0, suffix="_f254")),
         status="datasheet", src="ipg_ylr_ds",
         notes="Included with the laser (IPG YLR sheet rev. 2/26). The design's spot."),
    dict(option_id="LO-COL-02", part="collimator",
         description="IPG 2.5 mm affixed collimator option: 152 um spot at f = 254.4 (the larger spot, ordered with "
                     "the laser)",
         vendor="IPG Photonics (factory option)", part_numbers="YLR-SM affixed collimator, 2.5 mm", qty=1,
         cost=(0.0, 300.0, 1000.0), lead=(0, 0, 0), byu_hours=0.0, safety_pass="yes",
         safety_notes=gate_note(254.4, 2.5),
         metrics=dict(beam_mm=2.5, spot_um_f254=spot_um(2.5), br_r_1uW_mm=round(br_r_limit(300, 2.5), 1),
                      br_core_W_d40_nearest=br_core_w(NEAREST_MM["d40"], 300, 2.5),
                      **panel_metrics(254.4, 2.5, suffix="_f254")),
         status="estimate", src="ipg_ylr_ds",
         notes="Listed as an option on IPG's sheet; price difference unknown (ESTIMATE). Fixed at order: a used laser "
               "keeps the collimator it has. A 5 mm beam defocused gives the same spot without this option (process rows).",
    ),
    dict(option_id="LO-COL-03", part="collimator",
         description="IPG 7.5 mm affixed collimator option: 51 um spot at f = 254.4",
         vendor="IPG Photonics (factory option)", part_numbers="YLR-SM affixed collimator, 7.5 mm", qty=1,
         cost=(0.0, 300.0, 1000.0), lead=(0, 0, 0), byu_hours=0.0, safety_pass="no",
         safety_notes="Fails back reflection on the Ø40 as drawn: its nearest point (10 mm from the lens axis) couples "
                      "18 mW into the core at 300 W, over the 1 uW line, which sits at 14.2 mm for this beam (as "
                      "LO-KIT-02's 7.5-12 mm beam). The bars (16 mm) and the Ø25 (17.5 mm) clear it; the Ø40 would "
                      "need its offset from the lens axis raised by about 4.2 mm. " + gate_note(254.4, 7.5),
         metrics=dict(beam_mm=7.5, spot_um_f254=spot_um(7.5), br_r_1uW_mm=round(br_r_limit(300, 7.5), 1),
                      br_core_W_d40_nearest=br_core_w(NEAREST_MM["d40"], 300, 7.5),
                      **panel_metrics(254.4, 7.5, suffix="_f254")),
         status="estimate", src="ipg_ylr_ds",
         notes="Smaller spot, narrower window at 300 W (process rows); a 7.5 mm beam also fills more of a 10 mm head's "
               "aperture.",
    ),
    dict(option_id="LO-COL-04", part="collimator",
         description="QBH collimator for a 1080 nm laser with a QBH or LLK plug (SPI, TRUMPF, JPT): f about 50-60 mm "
                     "for a ~5 mm beam",
         vendor="laser-optics distributors (e.g. Optoskand/Coherent QBH collimators; PRC QBH collimators)",
         part_numbers="QBH collimator, f 50-60 mm, 1080 nm AR", qty=1, cost=(250.0, 900.0, 2500.0), lead=(7, 21, 42),
         byu_hours=2.0, safety_pass="yes", safety_notes="Rated for 300 W CW; water-cooled versions need a flow check.",
         metrics=dict(beam_mm="~5 (f 50-60 mm on a ~14-20 um mode)", spot_um_f254="~77 if 5 mm"),
         status="estimate", src=None, source_url="", read_utc="",
         notes="Only for LO-LAS-05/08/09. ESTIMATE; not read live in this run."),
]


# --------------------------------------------------------------------------------------------------------------
# Scan heads, f-theta lenses and scan cards (parts "head", "lens", "card")
# --------------------------------------------------------------------------------------------------------------
# A BYU purchasing card covers one item under $3,500 (estimate: 1 to 7 days to place); eBay ground shipping 3 to 7.
PCARD_DAYS = (1, 3, 7)

# Back reflection against the lens: the cat's-eye return from a specular plate at field radius r is displaced
# 2 k r at the scanner pupil, k = 1 - d / f with the scan mirrors d in front of the lens's principal plane
# (process/optics.py section C). For the LINOS f = 254.4, k = 0.60 to 0.86 (K_RANGE), so d = 36 to 102 mm; for
# another lens on the same head, k is scaled with the same d (an ESTIMATE until that lens's pupil data is read).
D_STOP_MM = (1 - K_MIN) * 254.4         # the d that gives k_min on the LINOS lens


def k_for(f_mm):
    return max(1 - D_STOP_MM / f_mm, 0.05)


K288_NOTE = ("0.60 along galvo 2 (where the plates' nearest points lie) with the head's mirrors as the fast track "
             "draws them, 0.583 at LINOS's spacing, from LINOS's telecentric error for the same design (4401-526, "
             "9.8 deg) read at the field corner; 0.48 along galvo 1; 0.81 / 0.70 if read at the field edge. The "
             "rows keep the fast track's 0.58 (telecentricity.py)")


def lens_metrics(f_mm, field_mm, T=None, beam=5.0, P=300.0, k=None, k_note=None, efl_mm=None):
    k = k_for(f_mm) if k is None else k
    fe = efl_mm or f_mm   # the gate's focal_length_mm: the sheet's EFL where it gives one
    return dict(f_mm=f_mm, field_mm=field_mm, spot_um_5mm_beam=spot_um(beam, f_mm=f_mm),
                spot_um_2p5mm_beam=spot_um(2.5, f_mm=f_mm), head_speed_cap_m_s=round(0.8 * f_mm / 160.0, 2),
                telecentricity_k_min=round(k, 2), br_r_1uW_mm=round(br_r_limit(P, beam, k), 1),
                br_core_W_d40_nearest=float(f"{br_core_w(NEAREST_MM['d40'], P, beam, k):.2e}"),
                br_core_W_t3_nearest=float(f"{br_core_w(NEAREST_MM['t3'], P, beam, k):.2e}"),
                **panel_metrics(fe, beam, P),
                **({"gate_focal_length_mm_efl": efl_mm} if efl_mm else {}),
                **({"transmission": T} if T else {}), **({"telecentricity_basis": k_note} if k_note else {}))


HEADS = [
    dict(option_id="LO-HEAD-01", part="head",
         description="SCANLAB hurrySCAN 25, used (2003, 1064 nm, 25 mm aperture, rated 1,500 W), with an objective of "
                     "unknown focal length, a focusing input lens and a water-cooled entrance aperture",
         vendor="eBay (Leander TX)", part_numbers="SCANLAB hurrySCAN 25 (eBay 358291508540); fast-track parts.csv L3",
         qty=1, cost=listing(1286.29, 53.73, 300.0), lead=(3 + PCARD_DAYS[0], 5 + PCARD_DAYS[1], 7 + PCARD_DAYS[2]),
         byu_hours=6.0, safety_pass="yes",
         safety_notes="Rated 1,500 W at 25 mm aperture; water-cooled aperture rated for the laser's stray light. Not "
                      "tested alone by the seller: check both axes with the guide laser before full power. The spots, "
                     "focus and back-reflection margins assume IPG's collimated 5 mm beam into the head; its input "
                     "turret holds 'an adjustable focusing input lens' (parts.csv L3, no focal length given), so measure the beam "
                     "after it, or take the lens out, and check the focus and spot with the guide laser.",
         metrics=dict(aperture_mm=25, protocol="XY2-100 (2003 build)", supply="+-15 V (parts.csv L6)",
                      mark_speed_m_s_f160=0.8, mark_speed_m_s_f254=1.27, position_speed_m_s_f254=7.95,
                      field_mm_f254="about 132 x 157 (galvo 1 +-0.26 rad = +-66 mm; the LINOS limits galvo 2 to "
                                    "+-78.5 mm); the plates use <= 0.204 / 0.240 rad",
                      cooling="water 5 L/min and mirror air 20 L/min standard; drift specified without water at "
                              "constant load (SCANLAB 12/2014)", spot_um_f254=spot_um(5.0),
                      br_r_1uW_mm=round(br_r_limit(300, 5.0), 1)),
         status="quote", source_url="https://www.ebay.com/itm/358291508540", read_utc="2026-12-12T08:43Z",
         notes="Listing as read on 2026-12-11 (US $1,286.29 or Best Offer + $53.73 UPS Ground, 30-day returns). eBay "
               "refuses this runner and the lab Pi's exit (one screenshot kept), and a Google search for the item number "
               "through the rig (07:32:45Z) found no match, but PicClick's mirror of the listing, read through the rig "
               "at 2026-12-12T08:43:12Z, shows it still up: $1,286.29 Buy It Now or Best Offer, 30-day returns, 'Only 1 "
               "left', 0 sold, 282 days listed, seller with 93,189 ratings (99.9 %), Leander TX. The same search shows "
               "15 hurrySCAN 25 listings at $1,075-1,910, so the head isn't scarce. High cost adds $300 for a return or "
               "repair risk. The design head (FT-1)."),
]

LENSES = [
    dict(option_id="LO-LENS-01", part="lens",
         description="LINOS F-Theta-Ronar 4401-288-000-20, used: f = 254.4 mm, 157 x 157 mm field, 1064 nm, M85x1",
         vendor="eBay", part_numbers="LINOS 4401-288-000-20 (eBay 298724791756); parts.csv L4", qty=1,
         cost=listing(539.99, 0.0, 150.0), lead=(3 + PCARD_DAYS[0], 5 + PCARD_DAYS[1], 7 + PCARD_DAYS[2]),
         byu_hours=1.0, safety_pass="yes",
         safety_notes="Back reflection with the lens axis 30 mm off the plate's center: under 1 uW on every plate; "
                      "the Ø40's nearest point (10 mm) clears the 9.5 mm line by only 0.5 mm (process rows).",
         metrics=lens_metrics(254.4, "157 x 157", T=0.96, k_note=K288_NOTE),
         status="quote", source_url="https://www.ebay.com/itm/298724791756", read_utc="2026-12-12T08:43Z",
         notes="Listing as read on 2026-12-11 ($539.99 or Best Offer, free delivery, 30-day returns). eBay blocks the "
               "rig; PicClick's mirror, read through the rig at 2026-12-12T08:43:27Z, shows it still up: $539.99 (was "
               "$599.99) Buy It Now or Best Offer, 30-day returns and a 30-day warranty, 'Only 1 left', seller "
               "with 36,802 ratings (100 %), Baroda MI, ships within 24 h. Data sheet: Excelitas "
               "O-LM_DS-4401-288-000-20. Only needed if the head's own objective is the wrong focal length."),
]

CARDS = [
    dict(option_id="LO-CARD-01", part="card",
         description="SCANLAB RTC4 PCIe, used: drives XY2-100 heads natively; 16-bit field, 10-bit analog out",
         vendor="eBay (Sacramento CA)", part_numbers="SCANLAB RTC4 PCIe (eBay 366737163447); parts.csv L5b", qty=1,
         cost=listing(340.0, 8.80, 150.0), lead=(3 + PCARD_DAYS[0], 5 + PCARD_DAYS[1], 7 + PCARD_DAYS[2]),
         byu_hours=4.0, safety_pass="yes",
         safety_notes="Laser gate and analog power come from the card; the hardware interlock loop stays independent "
                      "of it (control/README.md section 5).",
         metrics=dict(protocol="XY2-100", bus="PCIe", field_bits=16, analog_out_bits=10, list_commands=4000,
                      software="SCANLAB RTC4 DLL x64 (2023 package); ftctl rtc4 backend",
                      os="SCANLAB's current RTC4 package (2023-11-02, DLL 460) lists drivers for Windows 10/8/7, "
                         "not 11 (the controls run's read: claude/pareto-controls-20261212, reads.csv "
                         "scanlab_rtc4_sw)"),
         status="quote", source_url="https://www.ebay.com/itm/366737163447", read_utc="2026-12-12T08:43Z",
         notes="Listing as read on 2026-12-11 ($400 + $8.80, 30-day returns, buyer pays return). eBay blocks the rig, "
               "and a Google search for the item number (07:32:54Z) found no match, but PicClick's mirror, read through "
               "the rig at 2026-12-12T08:43:19Z, shows it still up and cheaper: $340.00 Buy It Now, 30-day returns, "
               "'Only 1 left', seller with 5,397 ratings (97.9 %), Sacramento CA (shipping not shown; the 12-11 $8.80 "
               "kept). The same search shows other RTC4 PCIe cards from $340 to $1,394. The design card. Install the "
               "RTC4 driver on the chosen PC before the card arrives: a new PC runs Windows 11, which SCANLAB's RTC4 "
               "package doesn't list (the controls run's README has the fallbacks)."),
    dict(option_id="LO-CARD-02", part="card",
         description="SCANLAB RTC4, used, from Shenzhen (title doesn't say PCIe: ask for a label photo)",
         vendor="eBay (Shenzhen, China)", part_numbers="SCANLAB RTC4 (eBay 262895422259); parts.csv L5c", qty=1,
         cost=listing(709.97, 30.0, 150.0), lead=(10 + PCARD_DAYS[0], 14 + PCARD_DAYS[1], 21 + PCARD_DAYS[2]),
         byu_hours=4.0, safety_pass="yes", safety_notes="As LO-CARD-01.",
         metrics=dict(protocol="XY2-100", bus="PCI or PCIe (ask)", field_bits=16,
                      os="as LO-CARD-01: drivers listed for Windows 10/8/7, not 11"),
         status="quote", source_url="https://www.ebay.com/itm/262895422259", read_utc="2026-12-12T08:46Z",
         notes="Listing as read on 2026-12-11 (US $709.97 or Best Offer + $30; delivery Dec 21-29 to 84602). eBay "
               "blocks the rig; PicClick's mirror (through the rig, 08:46:46Z) shows it still up: 'One used SCANLAB AG "
               "2014 RTC4', $709.97 or Best Offer + $30.00, 30-day returns, 1 left, seller with 10,220 ratings "
               "(100 %), Shenzhen. Backup for LO-CARD-01."),
    dict(option_id="LO-CARD-03", part="card",
         description="SCANLAB RTC5 PCIe, used (tested on an IPG YLR): needs SCANLAB's XY2-100 converter for a 2003 "
                     "hurrySCAN 25",
         vendor="eBay (Leander TX)", part_numbers="SCANLAB RTC5 PCIe 117540.04 (eBay 358030746607); parts.csv L5",
         qty=1, cost=listing(1499.99, 20.56, 500.0), lead=(3 + PCARD_DAYS[0], 5 + PCARD_DAYS[1], 7 + PCARD_DAYS[2]),
         byu_hours=6.0, safety_pass="yes", safety_notes="As LO-CARD-01.",
         metrics=dict(protocol="SL2-100 (XY2-100 only with SCANLAB's converter, sold by quote)", bus="PCIe",
                      analog_out_bits=12,
                      os="SCANLAB's current RTC5 package is dated 2024-09-27 (downloads page read 2026-12-12T08:01Z); "
                         "its Windows list was not read"),
         status="quote", source_url="https://www.ebay.com/itm/358030746607", read_utc="2026-12-12T08:46Z",
         notes="Listing as read on 2026-12-11 ($1,499.99 + $20.56, last item). eBay blocks the rig; PicClick's mirror "
               "(through the rig, 08:46:41Z) shows it still up: $1,499.99 or Best Offer, 30-day returns, 1 left, 1 "
               "sold, seller with 93,189 ratings (99.9 %), Leander TX (the head's seller). "
               "High cost adds $500 for the converter (ESTIMATE). Only with a newer SL2-100 head."),
]


# --------------------------------------------------------------------------------------------------------------
# Window and cover slide (part "window"): the optics' transmission to the powder. As drawn (parts.csv L8b):
# Edmund 29-606 Ø100 x 5 NIR II window + uncoated Ø101.6 x 1.0 slides: 0.87 of the laser at the powder with the
# mirrors (0.99) and the LINOS lens (0.96). process_pareto.py T_STACK carries each option's transmission.
# --------------------------------------------------------------------------------------------------------------
SRC.update({
    "edm_29621": ("https://www.edmundoptics.com/p/100mm-dia-2mm-thick-nir-ii-4-fused-silica-window/55539/",
                  "2026-12-12T07:25Z"),
    "edm_29608": ("https://www.edmundoptics.com/p/100mm-dia-5mm-thick-yag-bbar-10-fused-silica-window/55528/",
                  "2026-12-12T07:25Z"),
    "newport_iso": ("https://www.newport.com/p/ISO-FRDY-05-1064-N", "2026-12-12T07:27Z"),
})


def stack_T(window_R, slide_R):
    return round(0.99 * 0.96 * (1 - window_R) ** 2 * (1 - slide_R) ** 2, 3)


WINDOWS = [
    dict(option_id="LO-WIN-01", part="window",
         description="Cover slide, NIR II coated: Edmund 29-621, Ø100 x 2.00 mm fused silica, λ/4, CA 90 mm "
                     "(replaces the uncoated Ø101.6 x 1.0 slide; the slide holder's pocket is re-cut for Ø100 x 2)",
         vendor="Edmund Optics", part_numbers="29-621 (x2, a spare)", qty=2,
         cost=(1510.0, 1510.0 * (1 + TAX), 1510.0 * (1 + TAX) + 200.0),
         lead=(PCARD_DAYS[0] + 5, PCARD_DAYS[1] + 10, PCARD_DAYS[2] + 35), byu_hours=2.0, safety_pass="yes",
         safety_notes="Ghost a face at 300 W: 3.0 W (uncoated: 10.1 W). A sooted slide still has to be replaced.",
         metrics=dict(slide_R_per_face=0.010, stack_T=stack_T(0.010, 0.010), stack_T_as_drawn=stack_T(0.010, 0.0337),
                      power_at_powder_W_300=round(300 * stack_T(0.010, 0.010), 1), ghost_W_per_face_300=3.0),
         status="quote", src="edm_29621",
         notes="Read live through the lab rig 2026-12-12T07:25:52Z: $755.00 each at 1-5, stock 'CONTACT US' (not "
               "shown), Rabs <= 1.0 % at 800-1550 nm, Ø100.00 +0/-0.20, 2.00 +/-0.10 mm. Lead is an ESTIMATE since stock "
               "isn't shown. The slide is a consumable: at $755 a soot-limited life matters (the uncoated Ø101.6 "
               "slides are $38-122). A V-coat at 1064 nm in Ø101.6 x 1 was not found in a catalog: custom (LO-WIN-03)."),
    dict(option_id="LO-WIN-02", part="window",
         description="Chamber window, YAG-BBAR coated: Edmund 29-608, Ø100 x 5.00 mm fused silica, λ/10, Rabs < 0.25 % "
                     "at 1064 nm (replaces 29-606, NIR II, the same size)",
         vendor="Edmund Optics", part_numbers="29-608", qty=1,
         cost=(920.0, 920.0 * (1 + TAX), 920.0 * (1 + TAX) + 100.0),
         lead=(PCARD_DAYS[0] + 3, PCARD_DAYS[1] + 5, PCARD_DAYS[2] + 10), byu_hours=0.5, safety_pass="yes",
         safety_notes="Ghost a face at 300 W: 0.75 W (NIR II: 3.0 W).",
         metrics=dict(window_R_per_face=0.0025, stack_T_with_uncoated_slide=stack_T(0.0025, 0.0337),
                      stack_T_with_29621_slide=stack_T(0.0025, 0.010)),
         status="quote", src="edm_29608",
         notes="Read live through the lab rig 2026-12-12T07:25:58Z: $920.00 each at 1-5, '5 In Stock'; Rabs < 0.25 % at "
               "532 and 1064 nm, Ravg < 1.0 % at 500-1100 nm. Same Ø100 x 5 as 29-606, so the ring and flange are "
               "unchanged. Only worth it together with a coated slide (stack 0.927); with the uncoated slide 0.883."),
    dict(option_id="LO-WIN-03", part="window",
         description="Cover slide, V-coated 1064 nm, Ø101.6 x 1.0 mm fused silica (custom order; the holder as drawn)",
         vendor="custom optics (Edmund, Esco or another coater; not in a catalog)", part_numbers="custom", qty=4,
         cost=(600.0, 1200.0, 2400.0), lead=(21, 35, 56), byu_hours=1.0, safety_pass="yes",
         safety_notes="Ghost a face at 300 W: 0.75 W.",
         metrics=dict(slide_R_per_face=0.0025, stack_T=stack_T(0.010, 0.0025),
                      power_at_powder_W_300=round(300 * stack_T(0.010, 0.0025), 1)),
         status="estimate", src=None, source_url="", read_utc="",
         notes="ESTIMATE: no catalog part found (Edmund's 1064 nm V-coat windows stop at Ø76.2, and its Ø100 thin "
               "windows are broadband). Four slides so there are spares. Lead time and price need a quote."),
    dict(option_id="LO-ISO-01", part="isolator",
         description="Free-space Faraday isolator after the collimator: none rated for 300 W found (Newport "
                     "ISO-FRDY-05-1064-N, 5 mm, is rated 50 W)",
         vendor="Newport / MKS (nearest found)", part_numbers="ISO-FRDY-05-1064-N (50 W: does not qualify)", qty=1,
         cost=(1580.0, 1580.0 * (1 + TAX), 4000.0), lead=(5, 10, 42), byu_hours=4.0, safety_pass="no",
         safety_notes="Rated 50 W forward: not for 300 W. A rated isolator would cut fiber-damage risk from back "
                      "reflection, at > 5 % transmission loss (> 95 % for the 5 mm unit).",
         metrics=dict(clear_aperture_mm=5, isolation_dB=33, transmission=">0.95", forward_power_W=50,
                      stack_T_as_drawn_with_it=round(0.870 * 0.95, 3)),
         status="quote", src="newport_iso",
         notes="Read live 2026-12-12T07:27Z: $1,580, 'In Stock'; 1045-1080 nm, 33 dB, > 95 %, 50 W forward. Listed so "
               "the optimizer sees why no isolator is in the bill: ask IPG for a collimator-mounted isolator rated "
               "for the YLR-300-AC (Edison's precedent, Tu and Paleocrassas 2010, fitted one to a 300 W single-mode "
               "laser's collimator)."),
]


# --------------------------------------------------------------------------------------------------------------
# Market survey of heads, lenses, cards, kits and open controllers (2026-12-12, 06:52-07:21Z; a subagent of this run
# read maker pages, DigiKey, Eksma, OptoSigma, Mesa, GitHub and search results; eBay, Edmund, AliExpress item pages
# and several Shopify stores refused reads, so those rows are from search-result snippets and say so).
# Field, spot and back reflection: lens_metrics() (5 mm beam, 300 W, k scaled from the LINOS's mirror distance).
# --------------------------------------------------------------------------------------------------------------
EUR = 1.165                      # USD per EUR, as the survey converted (EUR 2,999 = US $3,493)
GBP = 1.27                       # USD per GBP (estimate)
LEAD_US = (3 + PCARD_DAYS[0], 5 + PCARD_DAYS[1], 7 + PCARD_DAYS[2])
LEAD_EU = (8 + PCARD_DAYS[0], 14 + PCARD_DAYS[1], 21 + PCARD_DAYS[2])
LEAD_CN = (10 + PCARD_DAYS[0], 17 + PCARD_DAYS[1], 30 + PCARD_DAYS[2])
LEAD_DK = (1 + PCARD_DAYS[0], 2 + PCARD_DAYS[1], 4 + PCARD_DAYS[2])
SEARCH_NOTE = ("seen only in a search-result snippet between 06:52 and 07:21Z on 2026-12-12; the listing itself was not "
               "opened (the site refuses this runner), so price and availability are unverified")


def row(oid, part, desc, vendor, pn, cost, lead, hours, safety, snotes, metrics, status, url, read, notes, qty=1):
    return dict(option_id=oid, part=part, description=desc, vendor=vendor, part_numbers=pn, qty=qty, cost=cost,
                lead=lead, byu_hours=hours, safety_pass=safety, safety_notes=snotes, metrics=metrics, status=status,
                src=None, source_url=url, read_utc=read, notes=notes)


HURRY25 = dict(aperture_mm=25, protocol="XY2-100 (or SL2-100 / analog by build)", supply="+-(15+1.5) V, 6 A",
               scan_angle_rad="+-0.26 (galvo 1), +-0.40 (galvo 2) optical",
               field_mm_f254="about 132 x 157 (galvo 1 +-66 mm; the LINOS cuts galvo 2 to +-78.5)",
               mark_speed_m_s_f160=0.8, position_speed_m_s_f160=5.0, tracking_error_ms=0.50, rated_W_1064=1500,
               cooling="water 5 L/min (aperture, electronics, galvos) and mirror air 20 L/min, standard",
               spot_um_f254=spot_um(5.0), br_r_1uW_mm_f254=round(br_r_limit(300, 5.0), 1))

HEADS += [
    row("LO-HEAD-02", "head", "SCANLAB hurrySCAN 25, used (Next Day Automation, US): 25 mm, 1064 nm, 1,500 W",
        "Next Day Automation (US)", "SCANLAB hurrySCAN 25 (SKU SB-165341)", listing(1200.0, 0.0, 300.0), LEAD_US, 6.0,
        "yes", "As LO-HEAD-01.", HURRY25, "quote",
        "https://www.nextdayautomation.com/products/used-scanlab-hurryscan-25-yag-laser-scan-write-head-1500w-1064nm-25mm-aperture",
        "2026-12-12T08:23Z",
        "Read live through the lab rig at 08:23:36Z (the 07:11Z try hit HTTP 429): $1,200, 'We have 1 in stock!', used, "
        "free standard domestic shipping (non-freight items ship the same day), 30-day no-questions return, 30-day "
        "warranty (1-year $180). Listed as 1500 W at 1064 nm, 25 mm aperture; not an authorized SCANLAB distributor. "
        "High adds $300 for cables or repair. The backup to LO-HEAD-01. The same store lists a hurrySCAN 25 with a Sill "
        "f = 163 lens for $1,500 (that lens is too short for back reflection here). Data sheet: scanlab.de "
        "print-product 609 and the 12/2014 hurrySCAN sheet."),
    row("LO-HEAD-03", "head", "SCANLAB intelliSCAN 14, used, 'tested OK' (eBay, seller in China): 14 mm, 1064 nm, 440 W",
        "eBay seller in Guangdong, China", "SCANLAB intelliSCAN 14 (eBay 405140000667) + a 30/48 V DC supply",
        listing(699.0 + 150.0, 100.0, 400.0), LEAD_CN, 8.0, "yes",
        "Rated 440 W at 1064 nm (SCANLAB): above 300 W. Only the 'XY2-100 Enhanced' build works with an RTC4.",
        dict(aperture_mm=14, rated_W_1064=440, tracking_error_ms=0.15, protocol="SL2-100 or XY2-100 Enhanced (check)",
             supply="30 or 48 V DC (not +-15 V)", field_mm_f254="157 x 157 with the LINOS if its angles allow (unverified)",
             spot_um_f254=spot_um(5.0), br_r_1uW_mm_f254=round(br_r_limit(300, 5.0), 1)),
        "quote", "https://picclick.com/Used-SCANLAB-GALVANOSCOPE-INTELLISCAN-14-1064nm-or-1030nm-405140000667.html", "2026-12-12T08:46Z",
        "First seen as US $699 in a search snippet (07:21Z). PicClick's mirror of the eBay listing, read through the lab "
        "rig at 08:46:32Z: $699.00 or Best Offer + $100.00 shipping, 2 left, 5 sold, 863 days listed, seller "
        "with 61 ratings (100 %) in Guangdong, China (not Germany, as the eBay.de snippet suggested), ships "
        "worldwide, '1064nm or 1030nm, TESTED OK'. Cost adds a 48 V supply ($150, ESTIMATE); high adds $400 for an "
        "interface surprise. Cheapest head seen with a known rating over 300 W."),
    row("LO-HEAD-04", "head", "SCANLAB intelliSCAN 20, used (eBay, IndustryMall GmbH): 20 mm, 1064 nm, 2,000 W air-cooled",
        "IndustryMall GmbH (Germany), eBay", "SCANLAB intelliSCAN 20 (eBay 235914895415) + a 30/48 V DC supply",
        listing(2145.17 + 150.0, 80.0, 400.0), LEAD_EU, 8.0, "yes",
        "Rated 2,000 W air-cooled (SCANLAB): no water needed at 300 W. XY2-100 Enhanced build needed for an RTC4.",
        dict(aperture_mm=20, rated_W_1064=2000, tracking_error_ms=0.32, mark_speed_m_s=1.0, position_speed_m_s=11.0,
             protocol="SL2-100 or XY2-100 Enhanced (check)", supply="30 or 48 V DC, 6 A",
             spot_um_f254=spot_um(5.0), br_r_1uW_mm_f254=round(br_r_limit(300, 5.0), 1)),
        "estimate", "https://www.ebay.com/itm/235914895415", "2026-12-12T07:09Z",
        "US $2,145.17 or Best Offer, 'more than 10 available' from a search snippet; " + SEARCH_NOTE + ". Maker data "
        "read live (scanlab.de print-product 618, 07:09Z). Air-cooled at 2 kW, so it avoids the hurrySCAN 25's water. "
        "PicClick's eBay mirror (through the lab rig, 08:47Z) doesn't show this listing, so it may have ended; it shows "
        "many other intelliSCAN 20s, e.g. nine 'intelliSCAN III 20 / 1080 nm' heads from one Michigan seller at "
        "$499-1,900 ($1,500 with a 30-day warranty, item 336484951966). SCANLAB's comparison page (print-product 622, "
        "read 09:21Z) rates the III 20 at 1,000 W at 1064 nm air-cooled: that head is LO-HEAD-08."),
    row("LO-HEAD-05", "head", "Greenstone LC2830-GST, new: 30 mm, water-cooled, 1064-1080 nm, for 3,000 W fiber lasers",
        "Greenstone (China)", "LC2830-GST + a +-24 V DC 4 A supply", (1500.0, 2500.0, 4500.0), (21, 35, 56), 8.0, "yes",
        "Rated for 3 kW at 1064-1080 nm: the only new head seen with an explicit high-power, 1080 nm rating.",
        dict(aperture_mm=30, rated_W=3000, wavelength_nm="1064-1080", tracking_error_us=514, mark_speed_m_s=0.8,
             protocol="XY2-100", supply="+-24 V DC 4 A", mass_kg=8.9, spot_um_f254=spot_um(5.0),
             br_r_1uW_mm_f254=round(br_r_limit(300, 5.0), 1)),
        "estimate", "https://www.greenstone-tech.com/machinery-equipment/lc2830-gst-high-power-galvo-scanner-30-mm-laser-input-aperture-water-cooled-xy2-100-for-3000-w-fiber-lasers/",
        "2026-12-12T06:58Z",
        "Maker page read live: specs only, price by inquiry, so cost and lead are ESTIMATES. Its 0.8 m/s marking speed "
        "(lens not stated) may cap the scan speed below the hurrySCAN's; not modeled."),
    row("LO-HEAD-06", "head", "10 mm marking heads (Sino-Galvo SG7110 set, RC1001, Cloudray): rated 100 W or unrated",
        "AliExpress sellers (China); Cloudray; OMTech", "e.g. Sino-Galvo SG7110 10 mm 1064 set",
        listing(416.50, 0.0, 100.0), LEAD_CN, 4.0, "no",
        "Ruled out: no rating, or 100 W at most (OMTech 'for 80/100 W'; SG7210 '0-100W'); mirror coatings for 300 W CW "
        "unknown. A 10 mm aperture is not the problem (a 5 mm beam loses about 0.03 %).",
        dict(aperture_mm=10, rated_W="<= 100 or unstated", protocol="XY2-100", supply="+-15 V, 3 A"),
        "estimate", "https://www.aliexpress.com/item/3256812763332560.html", "2026-12-12T07:08Z",
        "Price from AliExpress's search-results page (item page redirects to login). Listed so the optimizer sees why "
        "cheap marking heads are out."
        " Through the lab rig (2026-12-12T08:58Z) the item page loads under a sign-in dialog and the price never shows, so the read stopped there, as the run's rules ask for a site that wants an account."),
    row("LO-HEAD-07", "head", "ScannerMAX Saturn 9B dual-axis galvo set, new (Edmund #21-969): 10 mm, dielectric "
        "635/1064 nm mirrors, XY2-100, 'tuned for small-signal applications, such as laser marking'",
        "Edmund Optics (US)", "#21-969 + #16-045 (UP150D +-24 V supply)", listing(4150.0 + 142.0, 0.0, 500.0),
        (7, 21, 56), 8.0, "no",
        "Ruled out as LO-HEAD-06 is: Edmund lists it as tuned for marking, with no power rating and no cooling, so its "
        "mirrors' rating for 300 W CW is unknown.",
        dict(aperture_mm=10, scan_angle_deg_optical=40, mirror="dielectric 635/1064 nm on silicon, <= lambda/4",
             protocol="XY2-100 (daughterboard included)", supply="+-24 V DC (UP150D, #16-045)",
             step_response_us_0p1deg=300, rated_W="unstated (marking)",
             field_mm_f254="157 x 157 with the LINOS (its +-17.7 deg; the galvos reach +-20 deg)",
             spot_um_f254=spot_um(5.0), br_r_1uW_mm_f254=round(br_r_limit(300, 5.0), 1)),
        "quote", "https://www.edmundoptics.com/p/10mm-aperture-ndyag-5321064nm-dielectric-saturn-9b-dual-axis-galvanometer-scanner/47757/",
        "2026-12-12T08:29Z",
        "Read live through the lab rig at 08:29:24Z: $4,150, clearance, 'Contact us' where stock would show, so the lead "
        "is an ESTIMATE. It ships with the Mach-DSP servo driver, cables and the XY2100 daughterboard; the +-24 V supply "
        "is $142 (#16-045, 14 in stock, read 08:30Z). A lens mount and cover window would have to be made (in the high "
        "cost). Protected-silver versions are in stock (#16-041 dual axis $4,095, 4 in stock; Compact 506 #16-038 "
        "$2,940, 3 in stock), but silver absorbs a few percent at 1064 nm, several watts on each uncooled mirror at "
        "300 W. Edmund's RAYLASE SUPERSCAN IV (LO-KIT-03) is no longer available. Listed so the optimizer sees why new "
        "marking galvos are out."),
    row("LO-HEAD-08", "head", "SCANLAB intelliSCAN III 20, listed 'New - Open box', 1080 nm coating, 30-day warranty "
        "(eBay, seller in Michigan): 20 mm, rated 1,000 W at 1064 nm with air cooling",
        "eBay seller in Michigan (5,639 ratings, 99.8 %)", "SCANLAB intelliSCAN III 20 (eBay 336484951966)",
        listing(1500.0, 50.0, 400.0), LEAD_US, 10.0, "yes",
        "Rated 1,000 W at 1064 nm with air cooling at 100 % duty (SCANLAB), over three times the laser, so the head "
        "needs no water; its 1080 nm coating suits the 1070 nm lasers. Listed as new, open box, but seen only in photos: check "
        "both axes with the guide laser before full power. Back reflection: the rows' k 0.58 (the Ø40's 0.5 mm margin) needs "
        "its new mount to hold the Y mirror within 23.9 mm of the lens's first surface (the hurrySCAN 25 as drawn: 18.6), "
        "and past 31.5 mm the Ø40 fails along galvo 2. SCANLAB's drawing doesn't give the mirror's height, so measure "
        "it, and k, on the head (telecentricity.py). Its photos show an EOS 1:1.6 beam expander on the input: with it, "
        "IPG's 5 mm beam becomes 8 mm and the 1 uW line moves from 9.5 to 15.2 mm, past the Ø40's nearest point (57 mW "
        "into the core), so take it off and mount IPG's collimator on the head.",
        dict(aperture_mm=20, rated_W="1000 @ 1064 nm, air-cooled, 100 % duty (SCANLAB)",
             cooling="air standard, water optional", coating="1080 nm (listing title)",
             protocol="digital SL2-100 or XY2-100 Enhanced, by build (the listing's generic text names both and "
                      "'pairs directly with SCANLAB RTC5 or RTC6', not this unit's build: ask)",
             supply="30 or 48 V DC, 6 A max (SCANLAB; the listing's generic text: '+- 15V DC (max 6A) or a 30V/48V "
                    "DC rail depending on the specific integration revision block'; a supply is in the high cost)",
             scan_angle_rad="+-0.35 optical, typical", beam_displacement_mm=25.25,
             y_mirror_max_mm_before_lens_k058="23.9 (the rows' k 0.58; corner reading, telecentricity.py)",
             y_mirror_max_mm_before_lens_d40_pass="31.5 (k 0.55, no margin; 300 W, 5 mm beam)",
             k_galvo1_y_mirror_as_hurryscan="0.502 (0.483 on the hurrySCAN 25)",
             photos="label 'intelliSCAN III 20', 1080 nm, no build shown; 'test passed' sticker dated 13.02.16; an "
                    "EOS 1:1.6 beam expander on the input (read 10:46Z)",
             with_eos_expander_8mm_beam="spot 47.7 um in focus; 1 uW line 15.2 mm at k 0.58; Ø40 5.7e-02 W (fails); "
                                        "bars and T3 1.1e-07 W, Ø25 1.7e-09 W (pass); LAS-13 panels "
                                        f"{panel_rating_w_cm2(254.4, 8.0):,.0f} W/cm2 under gate 1.13 "
                                        f"({panel_w_cm2(254.4, 8.0):,.0f} at the peak), below the 5 mm "
                                        f"beam's {panel_rating_w_cm2(254.4, 5.0):,.0f}. Take it off.",
             mark_speed_m_s_f160=1.0, mark_speed_m_s_f254="1.59 (1.55 on the model's 0.05 m/s grid)",
             position_speed_m_s_f160=11.0, typical_field_mm_f160="60 x 60 (SCANLAB)",
             drift="offset < 20 urad/K, gain < 15 ppm/K", repeatability_urad_rms=2, weight_kg=5.8,
             rate_AlSi10Mg_cm3_h_f254="15.21 in focus, 15.43 at 110 um, optics as drawn (head_speed.py; 13.66 and "
                                      "13.99 with the hurrySCAN 25); 316L unchanged (laser-limited)",
             build_three_bars_h_30_60="5.01 / 10.02 at 110 um (5.53 / 11.05 with the hurrySCAN 25)",
             spot_um_f254=spot_um(5.0)),
        "quote", "https://picclick.com/ScanLab-Scanner-IntelliscanIII-20-1080nM-336484951966.html", "2026-12-12T08:48Z",
        "PicClick's mirror of eBay item 336484951966, read through the lab rig at 2026-12-12T08:48:11Z: 'ScanLab "
        "Scanner IntelliscanIII 20 / 1080nM See Pics 30 Day Warranty', condition 'New - Open box', $1,500.00 Buy It Now "
        "or Best Offer, shipping "
        "not shown ($50, ESTIMATE), 30-day returns, 'Only 1 left', 2 watchers, 0 sold, 271 days listed, a top-rated "
        "seller with 5,639 ratings (99.8 %) in Michigan that ships to the US. The same seller lists more intelliSCAN "
        "III 20s at $499-1,900 (one 'Won't Move In X'). SCANLAB's comparison page "
        "(https://www.scanlab.de/en/print-product/622, read 09:21Z): 1,000 W at 1064 nm with air cooling, water "
        "optional, digital SL2-100 or XY2-100 Enhanced, 30 or 48 V DC at 6 A max, beam displacement 25.25 mm, "
        "+-0.35 rad typical, 1.0 m/s marking and 11 m/s positioning at f = 160, typical field 60 x 60 mm at f = 160. "
        "The listing's description reads as generic model text (it names SL2-100 or XY2-100 Enhanced, says it 'pairs "
        "directly with SCANLAB RTC5 or RTC6', and gives '+- 15V DC (max 6A) or a 30V/48V DC rail'), so it doesn't "
        "settle this unit's build. Its build sets the card: XY2-100 Enhanced for the RTC4 (LO-CARD-01), SL2-100 for an "
        "RTC5 (LO-CARD-03/04). High adds a 48 V 6 A supply, cables and a return risk ($400, ESTIMATE). The "
        "air-cooled alternative to LO-HEAD-01, and faster: the model's AlSi10Mg rate rises about 11 % in focus "
        "and 10 % at 110 um, and the three-bar build drops about 9 % (head_speed.py). SCANLAB's intelliSCAN data sheet "
        "(https://www.scanlab.de/sites/default/files/2025-07/SCANLAB-intelliSCAN-EN.pdf, p. 5, read 10:16Z) draws the "
        "20/30 housing at 180 x 140 x 206.9 mm with the same 25.25 mm beam displacement, but doesn't dimension the "
        "beam-in height above the exit face, which sets k along galvo 2 with the new mount (telecentricity.py). "
        "The listing's photos (downloaded from its image server at 2026-12-12T10:46Z): SCANLAB's label reads 'Typ "
        "intelliSCAN III 20' and '1080 nm' but not the build; a 'test passed' sticker is dated 13.02.16 (13 Feb "
        "2016); and an EOS-labeled beam expander, 'Strahlaufweitung 1:1.6' (EOS part 300008125.x), is bolted to the "
        "input, so the head most likely came from an EOS machine or its spares, and 'open box' may not mean unused. "
        "With the expander, IPG's 5 mm beam becomes 8 mm (spot 47.7 um in focus at f = 254.4), and the 1 uW line "
        "moves to 15.2 mm at k 0.58: the Ø40's nearest point (10 mm) gets 5.7e-02 W into the core, while the bars "
        "and T3 (16 mm, 1.1e-07 W) and the Ø25 (17.5 mm, 1.7e-09 W) pass, and the LAS-13 panels see "
        f"{panel_rating_w_cm2(254.4, 8.0):,.0f} W/cm2 under gate 1.13, less than with the 5 mm beam. "
        "So the expander comes off and IPG's collimator mounts on the head (the new mount the CAD needs anyway; not "
        "priced here)."),
]

LENSES += [
    row("LO-LENS-02", "lens", "LINOS F-Theta-Ronar 4401-288-000-20, new (DigiKey): f = 254.4, 157 x 157 mm, Last Time Buy",
        "DigiKey (US)", "Excelitas 4401-288-000-20", listing(1821.92, 0.0, 0.0), (36, 40, 49), 1.0, "yes", "As LO-LENS-01.",
        lens_metrics(254.4, "157 x 157", T=0.96, k_note=K288_NOTE), "quote",
        "https://www.digikey.com/en/products/detail/excelitas-technologies/4401-288-000-20/11698282", "2026-12-12T06:59Z",
        "Read live: $1,821.92, '1 expected in stock on 13-Jan-2027', Last Time Buy with an LTB date of 12/23/2026 (the "
        "optical-glass version is ending). Lead counts to that date. Order by 23 Dec or buy used (LO-LENS-01, -09)."),
    row("LO-LENS-03", "lens", "LINOS F-Theta-Ronar 4401-360-000-21, new (DigiKey): f = 330, max beam 16 mm, Last Time Buy",
        "DigiKey (US)", "Excelitas 4401-360-000-21", listing(1378.95, 0.0, 0.0), LEAD_DK, 1.0, "yes",
        "Longer lens: back-reflection line at 8.1 mm (k about 0.68, ESTIMATE: its sheet gives no telecentric error). "
        + gate_note(331.4) + f" The margin on the Class 1 enclosure's panels is "
        f"{100 * (1 - panel_rating_w_cm2(331.4) / CLASS1_PANEL_W_CM2):.0f} %.",
        lens_metrics(330.0, "217 x 217 (sheet: EFL 331.4, +-18.7 deg)", efl_mm=331.4),
        "quote", "https://www.digikey.com/en/products/filter/laser-optics-f-theta-lenses/1041", "2026-12-12T07:00Z",
        "Read live on DigiKey's category page: $1,378.95, 4 in stock, Last Time Buy. The f = 330 route (process rows "
        "R300f330): 99 um spot, the head 1.3 x faster at the plate. Its sheet (4401-360-000-21_2020.11-V3, read "
        "08:13Z): EFL 331.4, BFL 390.5, WD 387.6, FFL 442.6, 16 mm beam, m1 18.0 / m2 24.0, +-18.7 deg, 217 x 217. "
        "Seated on the same flange, the focus moves 97.8 mm farther down than the 4401-288's (FFL 344.8), so the box "
        "and the beam tube change."),
    row("LO-LENS-04", "lens", "LINOS F-Theta-Ronar 4401-350-000-21, new (DigiKey): f = 420, Last Time Buy",
        "DigiKey (US)", "Excelitas 4401-350-000-21", listing(1378.95, 0.0, 0.0), LEAD_DK, 1.0, "yes",
        "Back-reflection line at 7.4 mm (ESTIMATE: its sheet gives no telecentric error). " + gate_note(420.5),
        lens_metrics(420.0, "291 x 291 (sheet: EFL 420.5, +-19.8 deg)", efl_mm=420.5), "quote",
        "https://www.digikey.com/en/products/filter/laser-optics-f-theta-lenses/1041", "2026-12-12T07:00Z",
        "Read live: $1,378.95, 11 in stock, Last Time Buy. 126 um spot: 17.1 cm3/h AlSi10Mg at 300 W. Its sheet "
        "(4401-350-000-21_2020.11-V3, read 08:13Z): EFL 420.5, BFL 497.1, WD 494.2, FFL 548.8, 15 mm beam, m1 30.0 / "
        "m2 16.0, +-19.8 deg, 291 x 291. The focus moves 204.0 mm farther down than the 4401-288's, so the box and "
        "the beam tube change."),
    row("LO-LENS-05", "lens", "Eksma Optics 151-2541 f-theta, new: f = 254, 1064 nm, M85 x 1", "Eksma Optics (Lithuania)",
        "Eksma 151-2541", listing(624.0, 60.0, 150.0), LEAD_EU, 1.0, "yes",
        "Power rating and LIDT not stated: confirm for 300 W CW before use.", lens_metrics(254.0, "not stated"), "quote",
        "https://eksmaoptics.com/optical-systems/f-theta-lenses/f-theta-lens-for-1064-nm/", "2026-12-12T06:56Z",
        "Read live: $624, '1 in stock' (150-2541 $504 out of stock). The cheapest new name-brand 254 mm lens. Field and "
        "telecentricity not on the page (k is an ESTIMATE). Shipping $60 ESTIMATE."),
    row("LO-LENS-06", "lens", "OptoSigma f-theta-270-1064, new: f = 273, field Ø230 mm, entrance Ø15 mm, M85P1",
        "OptoSigma (US)", "fθ-270-1064", listing(955.0, 30.0, 100.0), (42 + PCARD_DAYS[0], 63 + PCARD_DAYS[1], 84 + PCARD_DAYS[2]),
        1.0, "yes", "Power rating not stated.", lens_metrics(273.0, "Ø230"), "quote",
        "https://www.optosigma.com/us_en/fi-lenses-f-theta", "2026-12-12T07:06Z",
        "Read live: $955, '6-12 weeks', which may run past the 6-week threshold."),
    row("LO-LENS-07", "lens", "LINOS fused-silica F-Theta-Ronar 4401-499-000-26, new (DigiKey): f = 255, 1030-1080 nm, Active",
        "DigiKey (US)", "Excelitas 4401-499-000-26", listing(4472.88, 0.0, 0.0), LEAD_DK, 1.0, "yes",
        "Fused silica, rated for 1030-1080 nm (CW rating not read). Its own telecentric error (15.5 deg) gives k 0.56 "
        "along galvo 2: the Ø40's near edge clears the 1 uW line by 0.2 mm.",
        lens_metrics(255.0, "187 x 187 (sheet: +-21.2 deg)", T=None, k=0.560,
                     k_note="0.560 along galvo 2 from its sheet's telecentric error, 15.5 deg, read at the field corner "
                            "(0.78 at the edge); telecentricity.py"), "quote",
        "https://www.digikey.com/en/products/detail/excelitas-technologies/4401-499-000-26/11698280", "2026-12-12T07:00Z",
        "Read live: $4,472.88, 'In-Stock: 10' (12 weeks for more), Active (not Last Time Buy). The 10 mm max beam suits "
        "a 5 mm collimator. 2.5 times the optical-glass lens; the one to buy if the 1080 nm lasers or a long life matter."),
    row("LO-LENS-08", "lens", "Unbranded fused-silica f-theta F254, 1030-1090 nm, 10 mm beam, '300W', M85 x 1 (AliExpress)",
        "AliExpress seller (China)", "F160/F210/F254 fused silica, 300 W", listing(663.59, 0.0, 150.0), LEAD_CN, 1.0, "yes",
        "The only lens seen that claims 300 W; maker unknown.", lens_metrics(254.0, "about 175 x 175 (typical; not read)"),
        "estimate", "https://www.aliexpress.com/item/3256812505765924.html", "2026-12-12T07:09Z",
        "Price from AliExpress's search-results page ('Free shipping'); the item page redirects to login. Field, "
        "telecentricity and the rating's basis unknown."
        " Through the lab rig (2026-12-12T08:58Z) the item page loads under a sign-in dialog and the price never shows, so the read stopped there, as the run's rules ask for a site that wants an account."),
    row("LO-LENS-09", "lens", "LINOS F-Theta-Ronar f = 254, used, 'tested' (eBay.de, ECM Equipment Sales)",
        "ECM Equipment Sales Inc (Homosassa FL), eBay", "LINOS f = 254 1064 nm (part number not in the title)",
        listing(749.0, 40.0, 150.0), LEAD_US, 1.0, "yes", "As LO-LENS-01 if it is the 4401-288.",
        lens_metrics(254.4, "157 x 157 if 4401-288", k_note=K288_NOTE), "quote",
        "https://picclick.com/Came-out-of-a-Control-Laser-w-Linos-127300510405.html", "2026-12-12T08:46Z",
        "First seen as US $899 in a search snippet (07:21Z). PicClick's mirror of the eBay listing, read through the "
        "lab rig at 08:46:57Z: 'Came out of a Control Laser w/ Linos F-Theta-Ronar f=254 mm 1064nm Tested', $749.00 or "
        "Best Offer, 30-day returns, 1 left, 489 days listed, seller with 309 ratings (100 %), Homosassa "
        "FL (shipping not shown; $40 is an ESTIMATE). Confirm the part number."),
    row("LO-LENS-10", "lens", "Jenoptik JENar f-theta 255 mm (non-Silverline), new (Edmund #16-772): 169 x 169 mm, 1030-1080 nm",
        "Edmund Optics (US)", "Edmund #16-772 (Jenoptik 017700-017-26)", listing(1585.0, 30.0, 100.0), LEAD_US, 1.0, "yes",
        "Rated for 1030-1080 nm (no CW rating stated). Back reflection: k about 0.61 along galvo 2 from its published "
        "telecentricity (estimate of where its pupil sits on the head), so the Ø40 passes as with the LINOS; confirm "
        "with the guide-laser check.",
        lens_metrics(255.0, "169 x 169 (Ø239)", k=0.6076,   # telecentricity.json k_galvo2_head
                     k_note="0.549 at its own pupil from Edmund's 14.3 deg at the field corner (15 with a scanner); "
                            "0.61 along galvo 2 with the head's mirror spacing if its pupil sits where the LINOS's "
                            "does (telecentricity.py)"), "quote",
        "https://www.edmundoptics.com/p/255mm-1030-1080nm-jenar-f-theta-scanning-lens/45249/", "2026-12-12T08:21Z",
        "Read live through the lab rig (08:21:50Z): $1,585, 6 in stock. Flange distance 336, length 65.3, working "
        "distance 291, 20 mm beam, 53.2 deg scan angle (full, to the corner) over 169 x 169, telecentricity 14.3 deg "
        "(15 with a scanner). A current alternative to the LINOS that covers 1080 nm. Its Silverline sibling (#16-770, "
        "$5,970) is far more telecentric (7.2 deg): its 1 uW circle would reach 11.9 mm, past the Ø40's near edge."),
]

CARDS += [
    row("LO-CARD-04", "card", "SCANLAB RTC5 PCI, used, 'tested' (eBay, seller in Singapore): needs SCANLAB's XY2-100 "
        "converter for the 2003 hurrySCAN 25", "eBay seller in Singapore (598 ratings, 98.2 %)", "SCANLAB RTC5 PCI",
        listing(599.0, 34.0, 500.0), LEAD_CN, 6.0, "yes", "As LO-CARD-01.",
        dict(protocol="SL2-100 (XY2-100 via converter)", analog_out="2 x 12-bit 0-10 V", bus="PCI (not PCIe)",
             os="as LO-CARD-03: the RTC5 package's Windows list was not read"), "quote",
        "https://picclick.com/Scanlab-RTC5-PCI-control-board-tested-376285779099.html", "2026-12-12T08:55Z",
        "PicClick's mirror of eBay item 376285779099, read through the lab rig at 2026-12-12T08:55:54Z: 'Scanlab RTC5 "
        "PCI control board tested', $599.00 Buy It Now or Best Offer + $34.00 shipping, 30-day returns, 'Only 1 left', "
        "4 watchers, 1 sold, 564 days listed, a seller with 598 ratings (98.2 %) in Singapore; ships to 'MX & many "
        "other countries' (the US isn't named: ask); 'No driver/software'. A twin (item 267267463665, $484.02) ships "
        "to Europe only. A 07:21Z search snippet showed the same $599 (sale $479.20). Lead as for China (shipping "
        "from Asia). A PCI card needs a PC with a PCI slot. High adds the converter ($500, ESTIMATE). Pairs directly "
        "with an intelliSCAN (LO-HEAD-03/04) in SL2-100."),
    row("LO-CARD-05", "card", "Beijing JCZ DLC-3DP controller for SLM/SLS: XY2-100 16/18-bit and SL2-100 20-bit, 4 analog "
        "out, 4 pulse/direction axes", "Beijing JCZ (China)", "DLC-3DP", (800.0, 1500.0, 3000.0), (21, 35, 56), 16.0, "yes",
        "Analog outputs for the laser's 0-10 V power; interlocks stay in hardware.",
        dict(protocol="XY2-100 16/18-bit, SL2-100 20-bit", analog_out=4, axes=4, io="10 in, 8 out", bus="USB 2.0",
             os="64-bit"), "estimate", "https://www.lasercontrolcard.com/3d-laser-printing-controller-product/",
        "2026-12-12T07:04Z",
        "Maker page read live: price 'Negotiable', so cost and lead are ESTIMATES (quote needed; not requested). The "
        "only card seen built for powder-bed printing; its 4 axes could run the recoater and platform."),
    row("LO-CARD-06", "card", "Beijing JCZ LMCV4-FIBER-M (EZCAD2 board), new: XY2-100, TTL laser port only",
        "AliExpress seller (China)", "LMCV4-FIBER-M (FBLI-B-LV4)", listing(181.30, 0.0, 120.0), LEAD_CN, 10.0, "na",
        "No analog output: a CW laser's 0-10 V power would need a DAC or a fixed setpoint at the laser; MO or AP could "
        "gate it.", dict(protocol="XY2-100 (DB15)", laser_port="P0-P7 TTL, PLATCH, MO, AP, PRR", bus="USB 2.0",
                         software="EZCAD2 (Windows); galvoplotter / balor / MeerK40t (open)"), "estimate",
        "https://www.aliexpress.com/item/3256804515696679.html", "2026-12-12T07:07Z",
        "Price from AliExpress's search-results page. Built for pulsed marking lasers. Open Python drivers exist "
        "(meerk40t/galvoplotter, MIT), which LO-CTRL-02 covers."
        " Through the lab rig (2026-12-12T08:58Z) the item page loads under a sign-in dialog and the price never shows, so the read stopped there, as the run's rules ask for a site that wants an account."),
]

KITS = [
    row("LO-KIT-01", "kit", "Rofin scan head with LINOS F-Theta-Ronar f = 352, 1064 nm, new-open box (eBay)",
        "eBay seller (Wannweil, Germany)", "Rofin head + LINOS f = 352", listing(3234.42, 75.50, 400.0), LEAD_EU, 8.0, "no",
        "Not shown safe at 300 W: the head's power rating, interface and supply are not in the listing. Passes if "
        "the seller confirms a rating of 300 W CW or more near 1070 nm; the lens's back reflection passes (7.9 mm line).",
        lens_metrics(352.0, "not stated"), "quote",
        "https://picclick.com/Rofin-Laser-Scanner-Scan-Head-Linos-F-Theta-Ronar-1064nm-255881872912.html", "2026-12-12T08:47Z",
        "First seen as EUR 2,999 in a search snippet ('last updated Sep 21, 2023'). PicClick's mirror of the eBay "
        "listing, read through the lab rig at 08:47:02Z, shows it still up: $3,234.42 + $75.50 shipping, 14-day "
        "returns, 1 left, 1,457 days listed, seller with 6,359 ratings (100 %), Wannweil, Germany"
        + ". Spot 105 um (calc.), the head's interface unknown."),
    row("LO-KIT-02", "kit", "Raytools BG03S galvo welding head with a QBH collimator (100 mm) and a 254 mm field-lens "
        "option: 1070 +- 10 nm, 3,000 W", "alleriastore.com", "Raytools BG03S", listing(4736.0, 100.0, 500.0), LEAD_CN, 8.0,
        "no", "Rated 3 kW at 1070 nm, but its 100 mm collimator makes a 7.5-12 mm beam from the 11-20 um single-mode "
        "fibers of the QBH lasers (LO-LAS-05, -08, -09), which moves the 1 uW back-reflection line out to 14-23.5 mm "
        "(calc.): inside the Ø40's nearest point (10 mm) for all of them, and inside every plate for 11-14 um fibers. "
        "Passes only with the plates moved off-axis, a tilted plate or an isolator.",
        dict(input="QBH", collimation_mm=100, field_lens="254 mm option", rated_W=3000, protocol="XY2-100",
             beam_mm_from_SM_fiber="7.5-12.4 (11-20 um mode field, calc.)", spot_um_f254="31-51 (calc.)",
             br_r_1uW_mm="14.2-23.5 (calc.)"),
        "quote", "https://alleriastore.com/products/raytools-high-performance-laser-welding-head-bg03s-bg04k-bg06k",
        "2026-12-12T08:56Z",
        "Read through the lab rig at 2026-12-12T08:56:17Z (the store returned 429 to the runner at 07:21Z, when a "
        "search snippet showed $4,365): 'IN STOCK', regular price $4,736.00 for the BG03S (3000W). Its sheet: QBH, "
        "1070 +- 10 nm, 20 mm aperture, 100 mm collimation, 254 mm field lens (or custom), XY2-100, +-15 V 5 A, a "
        "120 x 120 mm welding area with the 254 mm lens (the T3 plate's far corner, 61 mm out on galvo 2, is at its "
        "edge), water 1.6 L/min minimum, gas knife at 5 bar or more, 8.5 kg. The store offers US and overseas "
        "warehouses; which one ships this model wasn't read, so the lead stays as for China. Its spot at f = 254 "
        "would be 31-51 um, under the 76 um plan, so it would run defocused; the fiber's real mode field sets this "
        "(check). Still needs a card. No complete head + lens + card kit rated 200-500 W was found."),
    row("LO-KIT-03", "kit", "RAYLASE SUPERSCAN IV 10 mm 1064 nm bundle (head, control board set, SP-ICE-3 adapter, cable), "
        "once sold by Edmund Optics: no longer available", "Edmund Optics (EU)", "#21-954, #21-962, #21-964, #21-965", listing(8675.0 * EUR, 0.0, 1000.0),
        (21, 42, 70), 8.0, "no", "Not shown safe at 300 W: rating not in the snippet; the adapter set is for a TRUMPF "
        "TruPulse nano, not an IPG.",
        dict(aperture_mm=10, card="RAYLASE SP-ICE-3", protocol="XY2-100 / SL2-100", available="no (Edmund, 08:28Z)"),
        "estimate", "https://www.edmundoptics.com/search/?criteria=21-954&Tab=Products", "2026-12-12T08:28Z",
        "EUR 8,675 from a search snippet (07:21Z, when Edmund's pages returned 403 to this runner). Read through the lab "
        "rig at 08:28Z: Edmund's US pages mark #21-954 (the head) and #21-962 (the control board set) 'No longer "
        "available at Edmund Optics', and its RAYLASE family page now lists only a 48 V supply ($545) and a lens ring. "
        "Kept so the optimizer sees it is gone."),
]

CONTROLLERS = [
    row("LO-CTRL-01", "controller", "Mesa 7I96S Ethernet card + LinuxCNC with the hostmot2 xy2mod firmware: an open "
        "XY2-100 controller with an isolated 0-10 V output", "Mesa Electronics (US)", "7I96S + xy2mod bitfile (LinuxCNC forum)",
        listing(149.0, 15.0, 300.0), LEAD_US, 40.0, "yes",
        "Laser on/off timed at the servo thread (an inference, unconfirmed); interlocks stay in hardware. Unproven for "
        "LPBF.", dict(protocol="XY2-100 via custom xy2mod bitfile", analog_out="isolated 0-10 V (10-12 V supply)",
                      bus="Ethernet", software="LinuxCNC 2.8.4+"), "quote",
        "https://store.mesanet.com/index.php?route=product/product&product_id=374", "2026-12-12T06:57Z",
        "Read live: US $149.00 ($119 at 10+), 'Availability: 12'. Bitfiles on the LinuxCNC forum (7I96S package 27 May 2024; "
        "7I95T config 28 Jan 2026). byu_hours is an ESTIMATE of the software work to get a scan list running."),
    row("LO-CTRL-02", "controller", "Open software for a BJJCZ LMCV4 board: meerk40t galvoplotter (MIT) / balor / MeerK40t",
        "GitHub / GitLab (open source)", "galvoplotter, balor, MeerK40t 0.9.9000 + LO-CARD-06", listing(0.0, 0.0, 0.0),
        (0, 0, 0), 24.0, "na", "Inherits the LMCV4's TTL-only laser port (no analog power).",
        dict(runs_on="Windows, macOS, Linux, Raspberry Pi", api="set(power, frequency)"), "datasheet",
        "https://github.com/meerk40t/galvoplotter", "2026-12-12T07:05Z",
        "Read live. Experimental; drives the board over USB from Python instead of EZCAD2."),
    row("LO-CTRL-03", "controller", "OPAL (opengalvo): Teensy 4.0 + SN75174N, G-code to XY2-100, open source",
        "GitHub (open source, GPL-2.0)", "opengalvo/OPAL", listing(60.0, 0.0, 40.0), (3, 7, 14), 30.0, "no",
        "Its README: 'PRE ALPHA' and 'DO NOT USE THIS WITH OTHER LASERS THAN LASERPOINTERS'. Laser output PWM or SSR, "
        "no analog.", dict(protocol="XY2-100", laser_out="PWM / SSR"), "datasheet", "https://github.com/opengalvo/OPAL",
        "2026-12-12T06:57Z", "Read live: 57 commits, no releases. Not usable at 300 W as it stands; parts cost ESTIMATE."),
]


# --------------------------------------------------------------------------------------------------------------
# Isolators rated for 300 W, and one more 208 V reference laser (search 2026-12-12 07:47-07:58Z; Aucto re-read 08:03Z)
# --------------------------------------------------------------------------------------------------------------
# The candidate lasers are randomly polarized: IPG's YLM sheet and DirectIndustry's copy of IPG's YLR sheet say
# 'Random' (the YLR as a search snippet), SPI's QUBE AC sheet 'Un-polarised'. A polarization-dependent isolator's
# input polarizer would send about half the beam out of its side port, so only a polarization-independent one fits.
T_ISO_PI = 0.93                      # CASTECH's '> 93 %'
ISO_RATES = dict(alsi_76um=12.93, alsi_110um=13.13, alsi_76um_nir2=13.50, alsi_110um_nir2=13.71,
                 s316l_76um=8.00, s316l_110um=8.34)   # optimizer_levels.one() at T = 0.870 x 0.93 and 0.913 x 0.93

WINDOWS += [
    row("LO-ISO-02", "isolator", "Polarization-independent free-space isolator, 8 mm, rated 1,000 W, water-cooled "
        "housing: the only isolator found that takes the lasers' random polarization at 300 W",
        "CASTECH (China), through distributors", "CASTECH HPISO type PI, 1000 W, 8 mm, 1064 nm, housing A41 (catalog "
        "code; confirm the exact form)", (2500.0, 6000.0, 12000.0), (28, 49, 84), 6.0, "yes",
        "Rated 1,000 W and takes random polarization, so no side-port beam. Its loss (up to 7 %, about 21 W at 300 W) "
        "heats the housing, which is water-cooled (A41): put it on the head's water line, with flow before emission. "
        "Rated at 1064 nm; the YLR is 1070 +- 5 nm, so confirm the isolation there.",
        dict(clear_aperture_mm=8, rated_W=1000, polarization="independent", transmission=">0.93",
             isolation_dB=">33 at the design wavelength", wavelengths_nm="980, 1030 or 1064 (1070 to confirm)",
             cooling="water (housing A41, apertures up to 8 mm)", clip_5mm_beam_pct=0.6,
             stack_T_as_drawn_with_it=round(0.8697 * T_ISO_PI, 3), stack_T_nir2_with_it=round(0.9129 * T_ISO_PI, 3),
             alsi10mg_rate_cm3_h=f"{ISO_RATES['alsi_76um']} at the 76 um spot, {ISO_RATES['alsi_110um']} defocused to "
                                 f"110 um ({ISO_RATES['alsi_76um_nir2']} / {ISO_RATES['alsi_110um_nir2']} with the "
                                 "NIR II slide), against 13.65 / 13.99 without it",
             s316l_rate_cm3_h=f"{ISO_RATES['s316l_76um']} / {ISO_RATES['s316l_110um']} (estimate)"),
        "estimate", "https://www.opt-ron.com/wp-content/uploads/2023/03/CASTECH_-Isolator.pdf", "2026-12-12T07:51Z",
        "CASTECH's isolator catalog (a 2023 PDF on a distributor's site), read live: polarization-independent type, "
        "8 mm aperture, 1,000 W withstand, > 93 %, > 33 dB, 980/1030/1064 nm; housing A41 is water-cooled. No price or "
        "lead is shown, so both are ESTIMATES scaled from Thorlabs' 200 W unit ($6,090, LO-ISO-04) and Agiltron's "
        "'~5 weeks' for its 1 kW type; not requested. A 5 mm (1/e2) beam in the 8 mm aperture clips 0.6 % (about 2 W); "
        "ask for the largest beam it takes. With it the optics pass 0.809 as drawn (0.849 with the NIR II slide), so "
        "the 300 W becomes power-limited: rates in the metrics (simulation, optimizer_levels.one)."),
    row("LO-ISO-03", "isolator", "Coherent PAVOS Ultra Faraday isolator, 8 or 12 mm, rated 400 W: needs linearly "
        "polarized input", "Coherent (ex-EOT)", "PAVOS Ultra isolator, 1064 nm (other wavelengths on request)",
        (6000.0, 10000.0, 16000.0), (28, 56, 98), 6.0, "no",
        "Polarization-dependent: with a randomly polarized laser its input polarizer would reject about half the beam "
        "(about 150 W) out of its side port, a stray beam to dump, and halve the power at the powder.",
        dict(clear_aperture_mm="8 or 12", rated_W=400, polarization="linear input at any angle",
             transmission=0.95, isolation_dB="30 typ.", wavelengths_nm="1030 or 1064"),
        "estimate", "https://www.coherent.com/content/dam/coherent/site/en/resources/datasheet/components-and-accessories/pavos-ultra-ds.pdf",
        "2026-12-12T07:48Z",
        "Data sheet read live: PAVOS Ultra isolator 8/12 mm, 95 %, 30 dB typ., 400 W; PAVOS KW Ultra 12 mm, 1,000 W, "
        "23 dB. No price ('a Coherent specialist will reach out'): ESTIMATE. Would fit IPG's linearly polarized YLR-LP "
        "series, which isn't in this survey."),
    row("LO-ISO-04", "isolator", "Thorlabs IO-10-1064-VHP free-space isolator, 10 mm, rated 200 W", "Thorlabs",
        "IO-10-1064-VHP", (6089.71, 6089.71 * (1 + TAX), 6600.0), (10, 28, 56), 4.0, "no",
        "Rated 200 W (forward plus reverse): not for 300 W. 1059-1069 nm, short of the YLR's 1070.",
        dict(clear_aperture_mm=10, max_beam_mm=9, rated_W=200, isolation_dB="33-40", wavelengths_nm="1059-1069"),
        "quote", "https://www.thorlabs.com/thorproduct.cfm?partnumber=IO-10-1064-VHP", "2026-12-12T08:27Z",
        "Read live through the lab rig at 08:27:57Z: $6,089.71, 'Free-Space Isolator, 1064 nm, Ø9 mm Max Beam, 200 W "
        "Max', not in stock: its 'Lead Time' link opens an inquiry form that needs a name and e-mail, so it wasn't sent "
        "and the lead is an ESTIMATE. Specs from GoPhotonics, read live 07:57Z. The highest-rated isolator found with any "
        "price. Fiber-input 500 W isolators (GKER, "
        "Advanced Fiber Resources, Hitronics) would mean splicing into the laser's fiber, so they aren't listed."),
]

LASERS += [
    dict(
        option_id="LO-LAS-11", part="laser",
        description="Reference, not 120 V: IPG YLR-400-SM-EOS, used, 'Good' (OCO Industrial M6861, 2 in stock; also on "
                    "Aucto #98678): 400 W, 220 VAC single-phase, water-cooled",
        vendor="OCO Industrial (El Paso TX)", part_numbers="IPG YLR-400-SM-EOS (OCO M6861; Aucto 98678)",
        qty=1, cost=(1299.99 + 250.0, (1299.99 + 250.0) * (1 + TAX), (1299.99 + 600.0) * (1 + TAX) + 2500.0),
        lead=(5, 9, 14), byu_hours=10.0, safety_pass="yes",
        safety_notes="As LO-LAS-10: a 208/240 V two-pole circuit with a lockable disconnect (1PA-3,5 if free), and a "
                     "chiller with a flow interlock. Check the interlock loops before first emission.",
        metrics=dict(power_W=400, wavelength_nm=1070, M2="<1.05 (listing)", beam_mm="collimator not shown: ask",
                     spot_um_f254=spot_um(5.0), supply="220 VAC single-phase (listing)", current_A_120V="n/a",
                     cooling="water (listing)", modulation_kHz=50, weight_lb=100),
        status="quote", src=None,
        source_url="https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6861",
        read_utc="2026-12-12T08:33Z",
        notes="Read live through the lab rig at 08:33:36Z: OCO Industrial SKU M6861, $1,299.99, '2 in stock - ready to "
              "ship', 'Used - Good Condition', 220 VAC single-phase, 100 lb, ships from El Paso the same day, 30-day "
              "guarantee with an RMA (freight $250-600, estimate). The same price shows on Aucto #98678 (read live "
              "07:54 and 08:03Z: 'Good', Texas, no return policy) and Surplus Record ('two at $1,299 or offer', "
              "Texas), and Aucto #98518 matches LO-LAS-10's $2,099.99, so these are probably the same seller's units; "
              "buying direct keeps the 30-day guarantee. Neither listing shows the collimator or fiber: ask. $800 "
              "under LO-LAS-10. High adds a chiller. Same process rate as LO-LAS-10.",
    ),
]

# The final re-checks through the lab rig, 2026-12-12T10:34Z and 11:55Z, on PicClick's eBay mirror (eBay itself
# refuses the rig): each listing was still up and unchanged. This moves the row's read time and adds the read to its notes.
RECHECK_1034 = {
    "LO-LAS-02": ("2026-12-12T11:55Z", "Re-read on PicClick through the rig at 2026-12-12T09:44:11Z, 10:34:06Z and "
                  "11:54:50Z: unchanged, $2,999.90 Buy It Now + $1,265.80 shipping, 'Only 1 left', 7 watchers, 0 sold, "
                  "'695 days for sale on eBay' (696 at 11:54Z). Its first photo (PicClick's 640 px copy, downloaded 10:41Z) shows the mains entering "
                  "through a terminal cover marked L1, PE, L2 on a cord with bare brown, blue and green-yellow ends, "
                  "and no IEC inlet: an electrician fits a plug (NEMA 5-20P at 120 V, 6-20P on plan C); a bought 5-20P "
                  "to C19 cord (the controls run's alternative for its cabinet, in EL-CORD-12AWG's notes) wouldn't "
                  "fit it. Its photos (downloaded 10:43Z) also show the rating label (YLR-300-AC; supply 100-120/200-240 VAC, 1-phase, 50/60 Hz; "
                  "max rated power 1,250 VA; manufactured Mar 2020), fuses F1 and F2 T 15 A 250 V by the AC line "
                  "input, INTERFACE, REMOTE E-STOP and ETHERNET connectors, and, in one photo, the front display "
                  "reading 'Error: Fiber Interlock'. The first photo shows the delivery fiber (a yellow armored cable "
                  "from OPTICAL OUTPUT) coiled at the rear; no photo shows its end, where the collimator is."),
    "LO-HEAD-01": ("2026-12-12T11:55Z", "Re-read on PicClick through the rig at 2026-12-12T10:34:12Z and 11:54:56Z: unchanged, "
                   "$1,286.29 Buy It Now or Best Offer, 30-day returns, 'Only 1 left', 3 watchers, 0 sold, 282 days."),
    "LO-CARD-01": ("2026-12-12T11:55Z", "Re-read on PicClick through the rig at 2026-12-12T10:34:17Z and 11:55:11Z: unchanged, "
                   "$340.00 Buy It Now, 30-day returns, 'Only 1 left', 0 sold, 58 days."),
    "LO-HEAD-08": ("2026-12-12T11:55Z", "Re-read on PicClick through the rig at 2026-12-12T10:34:22Z and 11:55:01Z: unchanged, "
                   "$1,500.00 Buy It Now or Best Offer, 30-day returns, 'Only 1 left', 2 watchers, 0 sold, 271 days."),
    "LO-LENS-01": ("2026-12-12T11:55Z", "Re-read on PicClick through the rig at 2026-12-12T10:34:27Z and 11:55:06Z: unchanged, "
                   "$539.99 (was $599.99) Buy It Now or Best Offer, 30-day returns, 'Only 1 left', 0 sold, 72 days."),
}
for _r in LASERS + HEADS + LENSES + CARDS:
    if _r["option_id"] in RECHECK_1034:
        _r["read_utc"], _note = RECHECK_1034[_r["option_id"]]
        _r["notes"] = _r["notes"].rstrip() + " " + _note
