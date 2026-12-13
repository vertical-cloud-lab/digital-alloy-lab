"""Every commercial, used and kit LPBF option this run read, with what each page said.

One dict per option. Values come from the page in `src` (read through the lab Pi rig, exit AS6510 BYU, or from a
maker's data sheet a research pass read on 2026-12-12); `None` means the page didn't say. Fields marked in `est`
are this run's estimates, not read values. Prices are as listed; `commercial.py` converts and costs them.

kind: new, used, kit (parts to assemble), crowd (a crowdfunding pledge for a machine not shipping yet), sold
price_basis:
  list        new machine, published price
  from        new machine, "starting at" / "from" price; options cost more
  band        new machine, a press or aggregator price band (no maker list price found)
  fixed       used, fixed asking price
  ono         used, "or near offer" / negotiable asking price
  request     no price published ("price on request" / "contact sales"); `price_band` gives this run's estimate
  sold        listing ended or sold; kept as a price data point, not an option
supply_class (what CB 154 would need; see README "CB 154"):
  120V-15A    plugs into a 120 V 20 A receptacle (NEMA 5-20) and draws <= 12 A continuous
  120V-20A    120 V, needs a 20 A circuit of its own
  120V-35A    120 V on a 35 A dedicated circuit (hardwired or a 50 A receptacle)
  240V-1ph    single-phase 200-240 V (a two-pole circuit; 1PA-3,5 if free)
  400V-3ph    three-phase 380-400 V (a transformer and panel)
"""

RIG = "rig (AS6510 BYU)"

LISTINGS = [
    # ------------------------------------------------------------------ new machines, US resellers / makers
    dict(id="N-MX100", kind="new", make="Mastrex", model="MX100", seller="Mastrex (NJ) / Tech-Labs; China-made (Tianhong LM-M100D Lite per 3DPrint.com)",
         location="US", origin="CN", year=2026, hours=None, tested="new",
         price=39000, cur="USD", price_basis="list", includes="installation, training, transport, touchscreen PC, 3 build plates, tools; 2-year warranty",
         laser_w=300, laser_n=1, spot_um="35-60", shape="round", bx=100, by=None, bz=80, o2_ppm=None, gas="Ar or N2 (N2 generator optional)",
         supply="'120 V' (catalog); 120 V on a 35 A dedicated circuit (maker, per day0/cb154-facility.md)", supply_class="120V-35A",
         weight_kg=125, dims_mm=(600, 640, 900), ul2011="none found (Edison; no record in TÜV Rheinland's Certipedia or CSA's product listing, searched 2026-12-12)", class1="unknown (CE/FDA logos, scope unclear)", lead_weeks=None,
         src=["https://mastrex.com/wp-content/uploads/2026/10/mastrex-full-catalog_compressed.pdf", "https://mastrex.com/product/mx100/",
              "https://tech-labs.com/products/mastrex-mx-100-metal-3d-printer", "https://3dprint.com/330722/mastrex-3d-printers-made-in-the-usa/",
              "../../fast-track/sourcing/2026-12-11-120v-lasers.md"],
         read="2026-12-12 (research pass); 2026-12-11 (120 V report)", status="datasheet",
         notes="Oct 2026 catalog list price. Lead time, argon use and O2 spec not published. Sieve (S100), N2 generator "
               "(NG150) and powder vacuum are options. No UL/ETL listing found."),
    dict(id="N-MX100PRO", kind="new", make="Mastrex", model="MX100 PRO (500 W)", seller="Mastrex (NJ); China-made",
         location="US", origin="CN", year=2026, hours=None, tested="new",
         price=49000, cur="USD", price_basis="list", includes="as the MX100 (installation, training, transport; 2-year warranty)",
         laser_w=500, laser_n=1, spot_um="35-60", shape="rect", bx=100, by=100, bz=80, o2_ppm=None, gas="Ar or N2",
         supply="'120 V' (catalog); 35 A dedicated circuit assumed as for the MX100/MX120", supply_class="120V-35A",
         weight_kg=125, dims_mm=(600, 640, 900), ul2011="none found (Edison; no record in TÜV Rheinland's Certipedia or CSA's product listing, searched 2026-12-12)", class1="unknown (CE/FDA logos, scope unclear)", lead_weeks=None,
         src=["https://mastrex.com/wp-content/uploads/2026/10/mastrex-full-catalog_compressed.pdf", "https://mastrex.com/product/mx100/"],
         read="2026-12-12 (research pass)", status="datasheet",
         notes="Takes the MX120's $49,000 slot in the Oct 2026 catalog. A 500 W fiber laser draws ~14-17 A at 120 V by "
               "itself (120 V report), which fits the 35 A circuit."),
    dict(id="N-MX120", kind="new", make="Mastrex", model="MX120", seller="Mastrex (US reseller of a China-made machine)",
         location="US", origin="CN", year=2026, hours=None, tested="new",
         price=49000, cur="USD", price_basis="list", includes="see notes",
         laser_w=300, laser_n=1, spot_um="35-60", shape="round", bx=120, by=None, bz=100, o2_ppm=None, gas="Ar or N2",
         supply="120 V, 35 A dedicated circuit (maker); CB 154's sheet gives it a NEMA 5-20 on 1PA-12",
         supply_class="120V-35A", weight_kg=180, dims_mm=(700, 700, 1300), ul2011="none found (Edison; no record in TÜV Rheinland's Certipedia or CSA's product listing, searched 2026-12-12)", class1="unknown", lead_weeks=None,
         src=["https://tech-labs.com/sites/default/files/pdf-files/MX120-Catalog.pdf", "https://vulcanusa.com/product/mx120/",
              "../../fast-track/sourcing/2026-12-11-120v-lasers.md"],
         read="2026-12-11 (120 V report)", status="datasheet",
         notes="Planned for CB 154 in the R4939 renovation (1PA-12); whether it was bought isn't recorded. Not in the "
               "Oct 2026 catalog (the MX100 PRO took its $49,000 slot); Tech-Labs still lists it (700 x 700 x 1300 mm)."),
    dict(id="N-XM200G", kind="new", make="Xact Metal", model="XM200G (1 x 200 W)", seller="Xact Metal / resellers (US maker)",
         location="US", origin="US", year=2026, hours=None, tested="new",
         price=90000, cur="USD", price_basis="from", includes="warranty (term not stated)",
         laser_w=200, laser_n=1, spot_um="~50-100", shape="rect", bx=150, by=150, bz=150, o2_ppm=None, gas="Ar or N2",
         supply="100-120 or 200-240 VAC 1-ph, 1.5 kW (2.0 kW peak); not all configurations on 120 V",
         supply_class="120V-20A", weight_kg=380, dims_mm=(650, 780, 1930), ul2011="none found (Edison reports a UL claim it couldn't tie to a directory record; no record in TÜV Rheinland's Certipedia or CSA's product listing, searched 2026-12-12)", class1="yes (Xact Metal spec sheet: Class 1 laser product)",
         lead_weeks=(11, 12),
         src=["https://xactmetal.com/wp-content/uploads/2024/08/20250501_XM200G-data-sheet.pdf",
              "https://www.tctmagazine.com/xact-metal-launches-xm200g-metal-3d-printer-drops-price-of-x/",
              "https://www.dynamism.com/3d-printers/industrial-3d-printers/industrial-3d-printers1/xact-metal-xm200gs.html"],
         read="2026-12-12T07:14:18Z (Dynamism, rig); data sheet and press read by the research pass", status="datasheet",
         notes="$90,000 is the 2021 'starting at' MSRP; nothing newer was published. Dynamism: 'Usually ships in 11-12 "
               "weeks'. 2.0 kW peak is ~16.7 A at 120 V, so it needs a 20 A circuit of its own."),
    dict(id="N-MPRINT", kind="new", make="One Click Metal (INDEX)", model="MPRINT", seller="One Click Metal US web store",
         location="US", origin="DE", year=2026, hours=None, tested="new",
         price=149900, cur="USD", price_basis="list", includes="standard build module",
         laser_w=200, laser_n=1, spot_um="70", shape="rect", bx=150, by=150, bz=150, o2_ppm=None, gas="Ar or N2",
         supply="230 V, 9.5 A fuse, CEE 7/7 cable", supply_class="240V-1ph", weight_kg=440, dims_mm=(1100, 800, 1900),
         ul2011="none found", class1="unknown", lead_weeks=None,
         src=["https://store.oneclickmetal.com/us-boldseries/mprint_805_2142/", "https://oneclickmetal.com/technical-specifications"],
         read="2026-12-12T07:14:08Z (rig)", status="datasheet",
         notes="US store price with the standard build module; the MPURE powder station is extra (MPUREpro $39,000 in "
               "Nov 2025 press)."),
    dict(id="N-MYSINT100", kind="new", make="Sisma", model="MYSINT100 with RM pack", seller="SISMA USA (Roseland NJ)",
         location="US", origin="IT", year=2026, hours=None, tested="new",
         price=100000, cur="EUR", price_basis="band", includes=None,
         laser_w=200, laser_n=1, spot_um="55", shape="round", bx=100, by=None, bz=100, o2_ppm=100, gas="N2 or Ar",
         supply="220-240 V 1-ph, 1.53 kW max", supply_class="240V-1ph", weight_kg=650, dims_mm=(1445, 730, 1680),
         ul2011="none found (Edison; CSA's product listing has no record, searched 2026-12-12)", class1="unknown", lead_weeks=None,
         src=["https://www.sisma.com/wp-content/uploads/2026/04/MYSINT100_11-2024_ENG-ITA_web-5.pdf",
              "https://www.3dnatives.com/3d-materials/en/3d-printers/sisma-mysint100/"],
         read="2026-12-12 (research pass)", status="estimate",
         notes="'From EUR 100,000' is 3Dnatives' band, not a list price. The RM pack (glovebox, <100 ppm O2) is needed "
               "for Al and Ti; standard O2 is 0.3 %."),
    dict(id="N-FUSIONS", kind="new", make="ADDiTEC", model="Fusion S (with Fusion Cabin)", seller="ADDiTEC (US)",
         location="US", origin="US", year=2026, hours=None, tested="new",
         price=159000, cur="USD", price_basis="list", includes="Fusion Cabin",
         laser_w=200, laser_n=1, spot_um="50", shape="round", bx=100, by=None, bz=185, o2_ppm=None, gas="Ar",
         supply=None, supply_class="240V-1ph", weight_kg=None, dims_mm=(600, 600, None),
         ul2011="none found", class1="unknown", lead_weeks=None,
         src=["https://3dprint.com/317518/additec-adds-lpbf-am-with-fusion-s/"],
         read="2026-12-12 (research pass)", status="estimate",
         notes="$129,000 without the cabin, $159,000 with it (press). Supply not published; 240 V assumed."),
    dict(id="N-METALONE", kind="new", make="Sharebot", model="metalONE (100 x 100 x 100, 300 W)", seller="UK reseller",
         location="GB", origin="IT", year=2026, hours=None, tested="new",
         price=67875, cur="GBP", price_basis="list", includes=None,
         laser_w=300, laser_n=1, spot_um="40", shape="rect", bx=100, by=100, bz=100, o2_ppm=None, gas="N2 or Ar",
         supply=None, supply_class="240V-1ph", weight_kg=315, dims_mm=(1050, 600, 1500),
         ul2011="none found", class1="unknown", lead_weeks=None,
         src=["https://daemon3dprint.com/main/sharebot-metalone.html",
              "https://www.multistation.com/voy_content/uploads/sites/4/2023/08/flyer_metalone.pdf"],
         read="2026-12-12 (research pass)", status="datasheet",
         notes="£67,875 sale (list £81,450) at a UK reseller, made to order; no US seller found; supply not published."),
    dict(id="N-XBUILD1000", kind="new", make="ATLIX (ex-TRUMPF)", model="xBUILD 1000 (TruPrint 1000)", seller="ATLIX Inc. (Southlake TX)",
         location="US", origin="DE", year=2026, hours=None, tested="new",
         price=170000, cur="USD", price_basis="band", includes=None,
         laser_w=200, laser_n=1, spot_um="80", shape="round", bx=98, by=None, bz=100, o2_ppm=3000, gas="N2 or Ar",
         supply="230 V, 7 A (2022 flyer) or 30 A (ATLIX page)", supply_class="240V-1ph", weight_kg=900, dims_mm=(780, 1160, 2050),
         ul2011="none found", class1="unknown", lead_weeks=None,
         src=["https://www.atlix.com/product/xbuild-1000/", "https://headland.au/static/d87e49df79ca2401f7a6403c8d0f506c/TRUMPF-TruPrint1000-flyer-EN-1-1.pdf"],
         read="2026-12-12 (research pass)", status="estimate",
         notes="'From $170,000' is Aniwaa's band. O2 <= 3000 ppm standard, <= 100 ppm optional."),
    dict(id="N-EOSM100R", kind="new", make="EOS", model="M 100, refurbished by EOS (2017 demo unit, SI 3211)", seller="EOS Store (EU)",
         location="DE", origin="DE", year=2017, hours=None, tested="refurbished by maker",
         price=None, cur="EUR", price_basis="request", price_band=(60000, 85000, 110000), includes="EOS refurbishment, latest software",
         laser_w=200, laser_n=1, spot_um="40", shape="round", bx=100, by=None, bz=95, o2_ppm=None, gas="Ar or N2",
         supply="230 V 1~/N/PE or 200-240 V 2~/PE, 16/15 A fuse, 1.7 kW", supply_class="240V-1ph", weight_kg=580,
         dims_mm=(800, 950, 2250), ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://store.eos.info/products/refurbished-eos-m-100-2017", "https://www.eos.info/metal-solutions/metal-printers/data-sheets/sds-eos-m-100"],
         read="2026-12-12T07:13:53Z (rig)", status="estimate",
         notes="'Contact sales', no price. Converted from Dental to Standard. EOS lists 'Support phase out: September 2027'. "
               "Price band is this run's estimate, between the €45,000 used M 100 Dental and EOS's 2015 launch price."),
    dict(id="N-RITON-MLAB", kind="new", make="Riton (China)", model="MLAB desktop metal printer", seller="Starcona (NY), a dental dealer",
         location="US", origin="CN", year=2026, hours=None, tested="new",
         price=65000, cur="USD", price_basis="list", includes="N2 generator",
         laser_w=250, laser_n=1, spot_um=None, shape="round", bx=100, by=None, bz=80, o2_ppm=None, gas="N2 or Ar",
         supply="220 V", supply_class="240V-1ph", weight_kg=135, dims_mm=(600, 600, 800),
         ul2011="none found", class1="unknown", lead_weeks=None,
         src=["https://starcona.com/products/riton-mlab-desktop-dental-metal-3d-printer", "https://3dprint.com/333880/push-button-metal-market-overview-2026/"],
         read="2026-12-12 (research pass; the dealer page was rate-limited on a re-check)", status="datasheet",
         notes="Dental machine; 'Ø100 x 80' read as the build. Laser 250 W (dealer) or 200 W (press)."),
    dict(id="N-AO-A30", kind="new", make="AO Metal (Additive Plus, Gardena CA)", model="A30-200 (200 W, Ø30 x 60 mm)",
         seller="AO Metal / Additive Plus (US maker and reseller)",
         location="US", origin="US", year=2026, hours=None, tested="new",
         price=59000, cur="USD", price_basis="list",
         includes="AO Build Studio and Slicer with parameter sets for the alloys ordered, plate, dispenser, filters, "
                  "seals, installation and operator training, 12-month warranty (data sheet)",
         laser_w=200, laser_n=1, spot_um="75 (55 optional)", shape="round", bx=30, by=None, bz=60, o2_ppm=None,
         gas="Ar (< 2 L/min)",
         supply="120 V AC, 1 phase, 60 Hz, NEMA 5-20 on a 20 A circuit; about 1.8 kW peak (data sheet; the 300 W "
                "A30, $64,000, needs a NEMA L5-30 30 A circuit)",
         supply_class="120V-20A", weight_kg=100, dims_mm=(1000, 620, 1100),
         ul2011="none found", class1="unknown (no laser class, interlock or FDA report published)",
         lead_weeks=(0, 14),
         src=["https://aometal.com/", "https://aometal.com/wp-content/uploads/2026/11/AO-Metal-A30-datasheet-2026-v4.pdf",
              "https://3dprint.com/317638/push-button-metal-3d-printing-for-50000/"],
         read="2026-12-12T11:15Z (maker's page through the Pi rig; data sheet fetched from the runner and read with "
              "pypdf; found by this run's retry)",
         status="datasheet",
         notes="$59,000 list for the 200 W A30 (data sheet, Nov 2026). Ø30 x 60 mm: no E8 bar fits, so small "
               "coupons only. Runs on an ordinary 120 V 20 A circuit (NEMA 5-20), about 100 kg on a bench. 'Some "
               "configurations ship from stock; built to order in 8 to 14 weeks' (0-14 weeks used here). The maker "
               "lists aluminum among nine alloys proven on the A30. It also requires an explosion-proof wet vacuum "
               "for reactive metals and a sieve, not included. No O2 figure, laser class or interlock published. "
               "3DPrint.com (2025-04-28) questioned where the AO line is developed; the maker says designed and "
               "built in California."),
    dict(id="N-FUSIONX", kind="new", make="Lasefinity (Sheffield, UK)", model="FusionX FX-500 (500 W)",
         seller="Lasefinity, direct ('enquire to order'; no US office or distributor found)",
         location="GB", origin="GB", year=2026, hours=None, tested="new",
         price=24999, cur="GBP", price_basis="from",
         includes="commissioning and installation support, operator training, 12-month warranty, the slicing software "
                  "license, technical support (maker's page)",
         laser_w=500, laser_n=1, spot_um="50-200", shape="rect", bx=100, by=100, bz=80, o2_ppm=500, gas="N2 or Ar",
         supply="not published ('power output 1.5 kW'; the same maker's 100X takes single-phase 110/220 V and its "
                "LaseX1 500 W source 220 V AC, 1.5 kW)",
         supply_class="240V-1ph", weight_kg=120, dims_mm=(600, 650, 860),
         ul2011="none found",
         class1="unknown (no laser class, interlock or FDA report published)", lead_weeks=None,
         src=["https://www.lasefinity.com/fusionx", "https://www.lasefinity.com/products",
              "https://www.tctmagazine.com/lasefinity-fusionx-compact-desktop-metal-3d-printer-launches-at-tct-3sixty/"],
         read="2026-12-12T10:59Z (maker's pages and TCT, through the Pi rig; found by this run's retry)",
         status="datasheet",
         notes="'Starting from £24,999' on the maker's page (its schema.org offer says in stock, new); launched at "
               "TCT 3Sixty in June 2026 at £19,999 early-bird (TCT). O2 below 500 ppm in N2 or Ar; the maker's shop "
               "sells a replacement chamber O2 sensor. Soft-blade upper-feed recoater; permanent filter rated "
               "30,000 h; layer-by-layer monitoring. The maker lists SS, Ti, superalloys and HEA, not aluminum. No "
               "laser class, interlock, supply or lead time published. A UK maker launched in 2026, developed by "
               "academics from UK universities (TCT)."),
    dict(id="N-FASTFORM-X1", kind="new", make="FastForm (Suzhou, China)", model="DeskFab X1",
         seller="FastForm, direct import (no US office or distributor found)",
         location="CN", origin="CN", year=2026, hours=None, tested="new",
         price=None, cur="USD", price_basis="request", price_band=(14000, 25000, 40000), includes=None,
         laser_w=300, laser_n=1, spot_um=None, shape="round", bx=100, by=None, bz=80, o2_ppm=100, gas="N2 or Ar",
         supply="220 V, 1 kW rated (maker); 220 V +/-10 %, >= 16 A, 2.5 kW peak (dealer brochure)",
         supply_class="240V-1ph", weight_kg=100, dims_mm=(600, 650, 800),
         ul2011="none found (CSA's product listing has no record; TÜV Rheinland lists only an EMC certificate, searched 2026-12-12)", class1="not read: ask for the 21 CFR 1040.10 report (a dealer brochure shows an "
         "'FDA laser registration' badge)", lead_weeks=None,
         src=["https://www.fastform3d.com/product/deskfab-x1/",
              "https://3dprint.com/320049/push-button-metal-fastform-sells-1000-lpbf-machines/",
              "https://3dmart.com.tw/en/products/ff-deskfab-x1"],
         read="2026-12-12T08:32Z (maker page and 3DPrint.com, WebFetch; the dealer page by the research pass)",
         status="estimate",
         notes="No price on the maker's page. 3DPrint.com (2025-08-20) reports that the maker's site said the X1 'starts "
               "at $14,000' and that FastForm 'has stated that the printer starts at $25,000'; the article's author "
               "doubts both. Band 14,000 / 25,000 / 40,000 is this run's (the high end is FastForm's next units, at "
               "$40,000-50,000 in the same article). The maker lists Ti, CoCr and TC4, not aluminum. Dental machine. "
               "The dealer gives the build as Ø100 x 57 mm without the plate. FastForm says it shipped nearly 1,000 "
               "machines in the first half of 2025. TÜV Rheinland's directory lists an EMC certificate of conformity "
               "(50740444) for the DeskFab X1, H1 and M100: electromagnetic compatibility only, not a safety listing "
               "(Certipedia, read 2026-12-12T08:56:31Z through the rig)."),
    dict(id="N-ZRAPID-ISLM160", kind="new", make="ZRapid (China)", model="iSLM160 (500 W)", seller="ZRapid, on Made-in-China (direct import)",
         location="CN", origin="CN", year=2026, hours=None, tested="new",
         price=None, cur="USD", price_basis="request", price_band=(65000, 70000, 75000), includes=None,
         laser_w=500, laser_n=1, spot_um=None, shape="rect", bx=160, by=160, bz=170, o2_ppm=100, gas="N2 or Ar, 0-3 L/min",
         supply="200-240 V 1-ph, 12 A (site: 16 A)", supply_class="240V-1ph", weight_kg=1000, dims_mm=(1100, 1280, 1850),
         ul2011="none found", class1="unknown", lead_weeks=(4, 5),
         src=["https://zrapid.en.made-in-china.com/product/bOhtiNJrCBcA/China-Compact-high-precision-metal-3D-printer-ZRapid-iSLM160.html",
              "https://www.zrapid.com/cn/slm160.html"],
         read="2026-12-12 (research pass)", status="datasheet",
         notes="US$65,000-75,000 a set, MOQ 1, ~1 month (listing). No US distributor or service found. Direct import "
               "pays ~40 % (2.5 % + Section 301 25 % + 12.5 %; tariff calculators, not a broker)."),
    dict(id="N-MATRIX-SLM120D", kind="new", make="Matrix Technology Global (Hong Kong)", model="'New SLM 120D', 500 W", seller="Alibaba listing (unverified)",
         location="CN", origin="CN", year=2026, hours=None, tested="new",
         price=24888, cur="USD", price_basis="list", includes=None,
         laser_w=500, laser_n=1, spot_um=None, shape="round", bx=120, by=None, bz=80, o2_ppm=None, gas=None,
         supply="220 V, '0.8 kW' (implausible with a 500 W laser)", supply_class="240V-1ph", weight_kg=300, dims_mm=None,
         ul2011="none found", class1="unknown", lead_weeks=(5, 7),
         src=["https://www.alibaba.co.uk/product-detail/New-SLM-120D-3D-Printer-Machine_1601609352506.html"],
         read="2026-12-12 (research pass)", status="estimate",
         notes="$24,888 for 1-4 units, 31 days (listing). '120 x 80 mm' read as Ø120 x 80. Maker, laser make, O2 and "
               "safety design unknown; weight is this run's guess. Direct import pays ~40 % duty."),
    dict(id="K-SNOWPOD", kind="crowd", make="SnowX (Suzhou, China)", model="SnowPod (Kickstarter)", seller="Kickstarter campaign (launched 2026-12-08)",
         location="US", origin="CN", year=2027, hours=None, tested="not shipping yet",
         price=5299, cur="USD", price_basis="list", includes="launch pledge; MSRP $9,299",
         laser_w=200, laser_n=1, spot_um="40", shape="rect", bx=80, by=80, bz=100, o2_ppm=None, gas="N2 (NitroPod generator or bottle)",
         supply="not published (desktop)", supply_class="120V-15A", weight_kg=40, dims_mm=(360, 360, 660),
         ul2011="none found", class1="unknown", lead_weeks=(28, 52),
         src=["https://3dprinting.com/news/snowx-launches-a-desktop-metal-3d-printer-on-kickstarter/", "https://3dprint.com/333909/push-button-metal-snowx/",
              "https://all3dp.com/4/snowx-snowpod-desktop-metal-3d-printer-hits-kickstarter-at-5299-316l-steel-prints-for-cents-on-the-dollar/"],
         read="2026-12-12 (research pass); All3DP read through the rig at 11:43:43Z by this run's retry", status="datasheet",
         notes="Crowdfunding pledge, not a purchase. CE/CB/FCC 'expected before shipping'. 'Estimated delivery is from "
               "July 2027' (All3DP), so the low lead is 28 weeks from the Dec 14 order (26 before the retry read it). "
               "Duties on a China-made unit may be extra."),
    dict(id="K-METAL1", kind="kit", make="Metal-Base (Netherlands)", model="Metal 1.0 kit (Q1/Q2 2027 batch), 60 W 445 nm diode",
         seller="Metal-Base, direct: a reservation list for its Q1/Q2 2027 batch (the Kickstarter closed on 2026-04-16)",
         location="NL", origin="NL", year=2027, hours=None, tested="new",
         price=8500, cur="EUR", price_basis="list",
         includes="the Q1/Q2 2027 batch's reservation price (standard EUR 9,000), a EUR 250 refundable deposit and the "
                  "balance invoiced from mid-January; the buyer assembles it unless 'Full assembly & tested' (EUR 3,000) "
                  "is added; a nitrogen generator (EUR 1,200) and a 150 mm Z range (EUR 1,000) are extra; prices exclude "
                  "VAT, and shipping is quoted in Q1/Q2",
         laser_w=60, laser_n=1, spot_um=None, shape="rect", bx=128, by=100, bz=150, o2_ppm=None, gas="N2 (generator optional)",
         supply="'standard wall outlet', < 800 W", supply_class="120V-15A", weight_kg=40, dims_mm=None,
         ul2011="none found", class1="unknown", lead_weeks=(7, 28),
         src=["https://www.metal-base.com/priority-reservation-the-metal-1-0", "https://www.metal-base.com/",
              "https://3dprintingindustry.com/news/metal-base-pre-launches-sub-e10000-lpbf-metal-3d-printer-on-kickstarter-248083/",
              "https://www.3dnatives.com/en/metal-1-0-kickstarter-06042026/"],
         read="2026-12-12 (research pass); the maker's reservation page read through the rig at 11:47:20Z by this run's retry",
         status="datasheet",
         notes="60 W blue diode: far below the 200-300 W the process run uses for AlSi10Mg; weight is a guess. The "
               "maker says its 2026 production is sold out and machines are 'now printing at customer sites across NL "
               "and EU'; it ships to the USA. The Q1/Q2 2027 batch gives 7 to 28 weeks from the Dec 14 order (early "
               "February to the end of June; estimate), with BYU assembling the kit. Materials listed: 316L, Inconel 718, "
               "bronze; copper in development. The 150 mm build height may be the EUR 1,000 option (the maker gives "
               "128 x 100 mm, or 128 x 150 mm optional)."),
    # ------------------------------------------------------------------ kit
    dict(id="K-SCRAP1", kind="kit", make="Scrap Labs (Colorado)", model="Scrap 1 kit", seller="Scrap Labs (pre-order)",
         location="US", origin="US", year=2027, hours=None, tested="not shipping yet",
         price=14200, cur="USD", price_basis="list", includes="kit; assembled and tested is $17,990",
         laser_w=200, laser_n=1, spot_um="135", shape="rect", bx=100, by=100, bz=100, o2_ppm=None, gas="Ar or N2, 2.4 L/min (press)",
         supply="500 W max (250 W avg)", supply_class="120V-15A", weight_kg=30, dims_mm=(430, 500, 570),
         ul2011="none found", class1="unknown", lead_weeks=(26, 34),
         src=["https://www.scraplabs3d.com/product", "https://www.scraplabs3d.com/",
              "https://www.techspot.com/news/112194-startup-compresses-industrial-metal-3d-printing-10k-benchtop.html"],
         read="2026-12-12T07:15Z (rig)", status="datasheet",
         notes="200 W at 915 nm (a diode laser), 135 um spot; Ar/N2 2.4 L/min (press); 100-240 V. Roadmap: beta Dec "
               "2026, production launch June 2027, US first. No O2 level, enclosure class or interlocks published. "
               "Lead time is this run's estimate to the June 2027 launch."),
    # ------------------------------------------------------------------ used, United States
    dict(id="U-MLAB200R-US", kind="used", make="Concept Laser (Colibrium)", model="Mlab cusing 200R", seller="BPAI LLC (Baltimore MD), on Machinio",
         location="US", origin="DE", year=None, hours=None, tested="no (listing: 'has not been tested')",
         price=44000, cur="USD", price_basis="fixed", includes="freight extra",
         laser_w=200, laser_n=1, spot_um="~75", shape="rect", bx=100, by=100, bz=100, o2_ppm=None, gas="N2 or Ar",
         supply="1/N/PE 230 V, 16 A, 1.5 kW max (Colibrium Mlab brochure)", supply_class="240V-1ph", weight_kg=700,
         dims_mm=(820, 1410, 1839), ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machinio.com/listings/104975803-concept-laser-machines-mlab-cusing-200r-steel-metal-3d-printer-in-baltimore-md",
              "https://colibriumadditive.com/sites/default/files/Mlab_Family_Bro_4_US_EN_v1d.pdf"],
         read="2026-12-12T07:05:52Z (rig)", status="datasheet",
         notes="Untested; the seller is a general surplus dealer (4.5 stars on Machinio). Build plate size not stated "
               "(the 200R takes 50x50, 90x90 or 100x100); 100x100x100 assumed. Year and hours not stated."),
    dict(id="U-EOSM270-US", kind="used", make="EOS", model="EOSINT M 270 (2007, SN 691)", seller="dealer on MachineTools.com",
         location="US", origin="DE", year=2007, hours=None, tested="'fully operational when taken out of service'",
         price=None, cur="USD", price_basis="request", price_band=(25000, 45000, 70000), includes="chiller and filtration",
         laser_w=200, laser_n=1, spot_um=None, shape="rect", bx=250, by=250, bz=215, o2_ppm=None, gas="N2 or Ar",
         supply="three-phase 400 V class (not on the listing)", supply_class="400V-3ph", weight_kg=1130,
         dims_mm=(2000, 1050, 1940), ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machinetools.com/en/for-sale/689958-eos-m270-3d-printers"],
         read="2026-12-12T07:06Z (rig)", status="estimate",
         notes="Price on request; band from the €45,000 M 270 in Germany. Replaced 'to maintain compatibility with "
               "EOS service program requirements', so EOS may not service it. Supply is this run's estimate."),
    dict(id="U-EOSM280-US", kind="used", make="EOS", model="EOSINT M 280, 400 W (2011-2015; five US listings)", seller="dealers on MachineTools.com / Machinio",
         location="US", origin="DE", year=2014, hours=None, tested="'used condition'",
         price=None, cur="USD", price_basis="request", price_band=(40000, 70000, 120000), includes=None,
         laser_w=400, laser_n=1, spot_um=None, shape="rect", bx=250, by=250, bz=325, o2_ppm=None, gas="N2 or Ar",
         supply="three-phase 400 V class (not on the listings)", supply_class="400V-3ph", weight_kg=1250,
         dims_mm=(2200, 1070, 2290), ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machinetools.com/en/for-sale/756626-eos-m280-3d-printers",
              "https://www.machinetools.com/en/for-sale/791369-eos-m280-3d-printers",
              "https://www.machinetools.com/en/for-sale/741419-eos-m280-3d-printers",
              "https://www.machinetools.com/en/for-sale/791370-eos-m280-3d-printers",
              "https://www.machinetools.com/en/for-sale/738462-eos-m280-3d-printers"],
         read="2026-12-12T07:07Z (rig)", status="estimate",
         notes="Louisiana (2014), Texas (2011, 2015), Illinois (2011, 2015). All 'request a quote'. Price band, weight, "
               "size and supply are this run's estimates."),
    dict(id="U-DMPD100-US", kind="used", make="3D Systems", model="DMP Dental 100 (2018)", seller="dealer on MachineTools.com",
         location="US", origin="BE", year=2018, hours=None, tested="not stated",
         price=None, cur="USD", price_basis="request", price_band=(25000, 45000, 70000), includes=None,
         laser_w=100, laser_n=1, spot_um=None, shape="rect", bx=100, by=100, bz=80, o2_ppm=25, gas="N2 or Ar",
         supply="230 V 1-ph, 2.7 kVA (DMP Flex 100 brochure)", supply_class="240V-1ph", weight_kg=1300,
         dims_mm=(1210, 1720, 2100), ul2011="none found (Edison reports a UL claim for some US configurations without a directory record; CSA's product listing has no record, searched 2026-12-12)", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machinetools.com/en/for-sale/724303-3d-systems-dmp-dental-100-3d-printers",
              "https://mdmf.hkust.edu.hk/files/DMP-Flex-100_brochure.pdf"],
         read="2026-12-12T07:04Z (rig)", status="estimate",
         notes="Price on request. The dental version may be locked to dental alloys: ask. 1,300 kg for a 100 mm cube."),
    dict(id="U-PROXDMP200-US", kind="used", make="3D Systems", model="ProX DMP 200 (2015)", seller="dealer on MachineTools.com",
         location="US", origin="BE", year=2015, hours=None, tested="'operable ... due for maintenance but will print'",
         price=None, cur="USD", price_basis="request", price_band=(40000, 80000, 190000), includes=None,
         laser_w=300, laser_n=1, spot_um=None, shape="rect", bx=140, by=140, bz=125, o2_ppm=25, gas="N2 or Ar",
         supply="not on the listing", supply_class="240V-1ph", weight_kg=1400, dims_mm=None,
         ul2011="none found (Edison reports a UL claim for some US configurations without a directory record; CSA's product listing has no record, searched 2026-12-12)", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machinetools.com/en/for-sale/696992-3d-systems-prox-dmp-200-3d-printers"],
         read="2026-12-12T06:56Z (rig)", status="estimate",
         notes="Price on request; EquipNet asked $190,000 for another 2015 unit (search extract; the page now redirects). Build, laser and weight are this run's estimates from the ProX DMP 200 / DMP Flex 200 range."),
    dict(id="U-PROXDMP320-US", kind="used", make="3D Systems", model="ProX DMP 320 (2016), Ontario NY", seller="dealer on MachineTools.com",
         location="US", origin="BE", year=2016, hours=58490, tested="'under power, fully operational'",
         price=67500, cur="USD", price_basis="fixed", includes=None,
         laser_w=500, laser_n=1, spot_um=None, shape="rect", bx=275, by=275, bz=420, o2_ppm=25, gas="Ar",
         supply="three-phase (not on the listing)", supply_class="400V-3ph", weight_kg=2500, dims_mm=None,
         ul2011="none found (Edison reports a UL claim for some US configurations without a directory record; CSA's product listing has no record, searched 2026-12-12)", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machinetools.com/en/for-sale/758310-3d-systems-prox-dmp-320-3d-printers"],
         read="2026-12-12T06:56Z (rig)", status="estimate",
         notes="58,490 running hours. A production machine, far from desktop; weight and supply are this run's estimates."),
    # ------------------------------------------------------------------ used, Europe
    dict(id="U-MLAB100R-CZ", kind="used", make="Concept Laser (Colibrium)", model="Mlab 100R (2021, 800 h, showroom unit)", seller="Czech authorized metal-AM reseller, on Machineseeker",
         location="CZ", origin="DE", year=2021, hours=800, tested="'like new ... fully functional'",
         price=40000, cur="EUR", price_basis="fixed", includes="build plates, blade holders; sieve €1,000, N2 generator €3,000 and isolation transformer €1,000 extra",
         laser_w=100, laser_n=1, spot_um="50", shape="rect", bx=90, by=90, bz=80, o2_ppm=None, gas="Ar or N2",
         supply="1/N/PE AC 230 V, 16 A connector, 7 A, 1.5 kW", supply_class="240V-1ph", weight_kg=700,
         dims_mm=(705, 1220, 1848), ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machineseeker.com/concept+laser-mlab+100r/i-23020031"],
         read="2026-12-12T06:51:59Z (rig)", status="datasheet",
         notes="EXW, plus VAT for EU buyers. Used with remanium star (CoCr) only. Original price €100,000 (listing)."),
    dict(id="U-EOSM100D-BA", kind="used", make="EOS", model="M 100 Dental (2016, SI 2764)", seller="dealer on Machineseeker (Banja Luka, Bosnia and Herzegovina)",
         location="BA", origin="DE", year=2016, hours=None, tested="'fully functional'",
         price=45000, cur="EUR", price_basis="ono", includes=None,
         laser_w=200, laser_n=1, spot_um="40", shape="round", bx=100, by=None, bz=95, o2_ppm=None, gas="Ar or N2",
         supply="230 V 1~/N/PE 8 A (16 A fuse) or 200-240 V 2~/PE 60 Hz 8 A (15 A fuse), 1.7 kW", supply_class="240V-1ph",
         weight_kg=570, dims_mm=(800, 950, 2250), ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machineseeker.com/eos-m+100+dental/i-21943868"],
         read="2026-12-12T06:52:34Z (rig)", status="datasheet",
         notes="Dental version: may be limited to EOS dental CoCr until converted (EOS's refurbished unit was converted "
               "Dental to Standard). EOS phases out M 100 support in September 2027 (EOS Store)."),
    dict(id="U-EOSM100-NL", kind="used", make="EOS", model="M 100, refurbished by a third party (ex-EOS technicians)", seller="Inframotion 3D (Netherlands), on Machineseeker",
         location="NL", origin="DE", year=None, hours=None, tested="'fully inspected and refurbished'",
         price=None, cur="EUR", price_basis="request", price_band=(50000, 65000, 85000), includes="transport in original packaging and installation",
         laser_w=200, laser_n=1, spot_um="40", shape="round", bx=100, by=None, bz=95, o2_ppm=None, gas="Ar or N2",
         supply="as the EOS M 100 (200-240 V 2~/PE available)", supply_class="240V-1ph", weight_kg=580,
         dims_mm=(800, 950, 2250), ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machineseeker.com/eos-eosint+m100+m+100+dmls/i-19389646"],
         read="2026-12-12T06:52:44Z (rig)", status="estimate",
         notes="Price on request; band is this run's estimate. Includes transport and installation (whether to the US is unknown)."),
    dict(id="U-TP1000-RO", kind="used", make="TRUMPF", model="TruPrint 1000 (2022, 5,000 h, 500 laser h)", seller="dealer on Machineseeker (Botosani, Romania)",
         location="RO", origin="DE", year=2022, hours=5000, tested="'ready for operation ... fully functional'",
         price=75000, cur="EUR", price_basis="ono", includes=None,
         laser_w=200, laser_n=1, spot_um="80", shape="round", bx=98, by=None, bz=100, o2_ppm=3000, gas="N2 or Ar",
         supply="230 V (TRUMPF flyer: 7 A)", supply_class="240V-1ph", weight_kg=705, dims_mm=(730, 1445, 1680),
         ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machineseeker.com/trumpf-truprint+1000/i-23277184"],
         read="2026-12-12T07:13:11Z (rig)", status="datasheet",
         notes="Reduced from €90,000. A 2022 unit in Luxembourg asks €153,000 (Exapro P251119144)."),
    dict(id="U-ORLAS-DE", kind="used", make="OR Laser (Coherent)", model="ORLAS CREATOR (2018)", seller="dealer on Machineseeker (Emmelshausen, Germany)",
         location="DE", origin="DE", year=2018, hours=None, tested="not stated",
         price=None, cur="EUR", price_basis="request", price_band=(25000, 40000, 60000), includes=None,
         laser_w=250, laser_n=1, spot_um="40", shape="round", bx=100, by=None, bz=110, o2_ppm=None, gas="Ar or N2",
         supply="90-246 V, 47-63 Hz, max 10 A (OR Laser launch release)", supply_class="120V-15A", weight_kg=350,
         dims_mm=(717, 858, 1794), ul2011="none found", class1="unknown", lead_weeks=None,
         src=["https://www.machineseeker.com/or+laser-orlas+creator+3d-metall+drucker/i-18321901",
              "https://news.cision.com/or-laser/r/or-laser-launches-orlas-creator-metal-am-platform-at-formnext,c2123388"],
         read="2026-12-12T07:13:20Z (rig)", status="estimate",
         notes="Price on request; band is this run's estimate (launch price €77,000 in 2016). Discontinued: no maker "
               "service. The only priced-or-listed machine here that takes 120 V at <= 10 A."),
    dict(id="U-SLM125HL-DE", kind="used", make="SLM Solutions (Nikon SLM)", model="SLM 125 HL (2016, 6,250 h)", seller="dealer on Machineseeker (Gueglingen, Germany)",
         location="DE", origin="DE", year=2016, hours=6250, tested="'ready for operation ... fully functional'",
         price=51000, cur="EUR", price_basis="ono", includes=None,
         laser_w=400, laser_n=1, spot_um=None, shape="rect", bx=125, by=125, bz=125, o2_ppm=None, gas="Ar",
         supply="400 V three-phase, 32 A", supply_class="400V-3ph", weight_kg=800, dims_mm=(1100, 2000, 1400),
         ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machineseeker.ie/slm-slm+125+hl/i-22008903", "https://www.exapro.com/slm-125-hl-p261118106/"],
         read="2026-12-12T07:11Z (rig)", status="datasheet",
         notes="Also on Exapro (2016, 6,250 h, as-is where-is)."),
    dict(id="U-EOSM270-DE", kind="used", make="EOS", model="EOSINT M 270 (8,018 laser h, tungsten)", seller="dealer on Machineseeker (Borken, Germany); also on Exapro (2012, Turkey)",
         location="DE", origin="DE", year=2012, hours=None, tested="not stated",
         price=45000, cur="EUR", price_basis="fixed", includes="cooler and software",
         laser_w=200, laser_n=1, spot_um=None, shape="rect", bx=250, by=250, bz=215, o2_ppm=None, gas="N2 or Ar",
         supply="three-phase 400 V class (not on the listing)", supply_class="400V-3ph", weight_kg=1130,
         dims_mm=(2000, 1050, 1940), ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machineseeker.com/eos-metal-laser-sinter-system+eosint+p+730/i-22240632",
              "https://www.exapro.com/eos-eosint-m-270-p260915073/"],
         read="2026-12-12T06:56:24Z (rig)", status="datasheet",
         notes="Run on tungsten. Exapro lists a 2012 M 270 in Turkey with the same 8,018 laser hours: probably the same unit."),
    dict(id="U-LT30SLM-DE", kind="used", make="DMG MORI (Realizer)", model="LASERTEC 30 SLM", seller="dealer on Machineseeker (Borken, Germany)",
         location="DE", origin="DE", year=None, hours=None, tested="not stated",
         price=50000, cur="EUR", price_basis="fixed", includes=None,
         laser_w=400, laser_n=1, spot_um=None, shape="rect", bx=300, by=300, bz=300, o2_ppm=None, gas="Ar",
         supply="three-phase (not on the listing)", supply_class="400V-3ph", weight_kg=2500, dims_mm=None,
         ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machineseeker.com/eos-metal-laser-sinter-system+eosint+p+730/i-22240632"],
         read="2026-12-12T06:56:24Z (rig)", status="estimate",
         notes="Shown beside the M 270 listing; laser power, weight and supply are this run's estimates."),
    dict(id="U-PROXDMP100-GB", kind="used", make="3D Systems", model="ProX DMP 100", seller="UniGreenScheme (Wales), on LabX",
         location="GB", origin="BE", year=None, hours=None, tested="not stated; no warranty",
         price=75000, cur="GBP", price_basis="fixed", includes=None,
         laser_w=50, laser_n=1, spot_um=None, shape="rect", bx=100, by=100, bz=80, o2_ppm=None, gas="N2 or Ar",
         supply="not on the listing", supply_class="240V-1ph", weight_kg=1000, dims_mm=None,
         ul2011="none found (Edison reports a UL claim for some US configurations without a directory record; CSA's product listing has no record, searched 2026-12-12)", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.labx.com/item/3d-systems-prox-dmp-100-metal-laser-sintering-system/DIS-225824-ITEM-55628"],
         read="2026-12-12T07:04:41Z (rig)", status="estimate",
         notes="£75,000 for the oldest, lowest-power unit here; laser power (50 W) and weight are this run's estimates for the ProX 100 range, not from the listing."),
    dict(id="U-MLAB-TR", kind="used", make="Concept Laser", model="Mlab cusing, 100 W (2013; titled 'm lab cusing 100r')", seller="a seller in Turkey, on Exapro",
         location="TR", origin="DE", year=2013, hours=None,
         tested="not stated as tested: 'in working conditions', 'still working, some problem at protective glass' (seller); status 'visible but unplugged'",
         price=14500, cur="EUR", price_basis="fixed", includes=None,
         laser_w=100, laser_n=1, spot_um=None, shape="rect", bx=90, by=90, bz=80, o2_ppm=None, gas="Ar or N2",
         supply="not on the listing (the Mlab cusing R takes 1/N/PE AC 230 V, 16 A)", supply_class="240V-1ph", weight_kg=700,
         dims_mm=(705, 1220, 1848), ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.exapro.com/concept-laser-m-lab-cusing-100w-p230911091/"],
         read="2026-12-12T09:43:13Z (rig; re-read at 11:42:20Z by this run's retry: unchanged)", status="estimate",
         notes="€14,500, Turkey; costed as fixed, since the seller didn't mark it 'Price is negotiable' as other Exapro "
               "sellers do (its page shows Exapro's own 'Make an offer' button, which the M 270's price-on-request page "
               "and a TruPrint 1000's negotiable one also show). The build volume, supply, weight and size are the Mlab cusing R's (U-MLAB100R-CZ); the "
               "listing gives none of them, and no hours. Its product id suggests it was first listed in September 2023, "
               "and availability was last confirmed 2026-02-02, so it may be gone. Ask what the protective-glass "
               "problem is, and whether this 2013 unit is the R version."),
    dict(id="U-PROX100-TR", kind="used", make="3D Systems (Phenix Systems)", model="ProX 100 V2, 50 W (2014; upgraded from V1 in 2016)", seller="a seller in Istanbul, on Exapro",
         location="TR", origin="FR", year=2014, hours=None,
         tested="untested since dismantling: 'reported operational before dismantling'; recommissioning and acceptance build 'not yet performed'; as-is, where-is",
         price=None, cur="EUR", price_basis="request", price_band=(20000, 40000, 85000),
         includes="Phenix Dental CAM and Phenix Control HMI licences (listing: 'remains active'); original purchase documents",
         laser_w=50, laser_n=1, spot_um=None, shape="rect", bx=100, by=100, bz=80, o2_ppm=None, gas="N2 or Ar",
         supply="not on the listing", supply_class="240V-1ph", weight_kg=1000, dims_mm=None,
         ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.exapro.com/phenix-systems-3d-systems-prox-100-p260914005/"],
         read="2026-12-12T09:44:04Z (rig)", status="estimate",
         notes="Price on request; the band is this run's estimate, between the €14,500 Mlab in Turkey and the £75,000 "
               "ProX DMP 100 in Wales. Dental CoCr; dismantled for relocation. The listing says 3D Systems confirms "
               "spare parts and on-site service. Build volume and weight as for the ProX DMP 100 in Wales (estimates)."),
    dict(id="U-TP1000-FR", kind="used", make="TRUMPF", model="TruPrint 1000 Multilaser (2022, dental use)",
         seller="used-AM dealer in St-Malo, France (inspection, training, refurbishing offered), on Machinio",
         location="FR", origin="DE", year=2022, hours=None, tested="not stated",
         price=None, cur="EUR", price_basis="request", price_band=(60000, 90000, 150000), includes=None,
         laser_w=200, laser_n=2, spot_um="80", shape="round", bx=98, by=None, bz=100, o2_ppm=3000, gas="N2 or Ar",
         supply="230 V (TRUMPF flyer: 7 A)", supply_class="240V-1ph", weight_kg=705, dims_mm=(730, 1445, 1680),
         ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machinio.com/listings/102846443-2022-trumpf-truprint-1000-in-saint-malo-france"],
         read="2026-12-12T07:54:11Z (rig)", status="estimate",
         notes="Price on request; the band runs from the Romanian 2022 unit (€75,000 or near offer) to the "
               "Luxembourg one (€153,000). Two 200 W lasers ('Multilaser'); dental work, so likely CoCr powder in it."),
    dict(id="U-TP1000-RS", kind="used", make="TRUMPF", model="TruPrint 1000 (2016, 8,000 h)",
         seller="appraisal and valuation dealer, Serbia, on Machinio", location="RS", origin="DE", year=2016,
         hours=8000, tested="not stated", price=None, cur="EUR", price_basis="request",
         price_band=(30000, 45000, 65000), includes=None,
         laser_w=200, laser_n=1, spot_um="80", shape="round", bx=98, by=None, bz=100, o2_ppm=3000, gas="N2 or Ar",
         supply="230 V (TRUMPF flyer: 7 A)", supply_class="240V-1ph", weight_kg=705, dims_mm=(730, 1445, 1680),
         ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machinio.com/listings/121900048-2016-trumpf-truprint-1000-in-serbia"],
         read="2026-12-12T07:54:21Z (rig)", status="estimate",
         notes="Price on request; available from 2026-11-11. The band is this run's, below the 2022 units for age and "
               "hours. German-made, so US duty follows the EU rate, not Serbia's."),
    dict(id="U-SLM280-US", kind="used", make="SLM Solutions (Nikon SLM)", model="SLM 280HL (2014)",
         seller="dealer in Lafayette LA, on Machinio", location="US", origin="DE", year=2014, hours=None,
         tested="not stated", price=None, cur="USD", price_basis="request", price_band=(60000, 110000, 180000),
         includes=None, laser_w=400, laser_n=1, spot_um="80-115", shape="rect", bx=280, by=280, bz=365, o2_ppm=None,
         gas="Ar (2.5-3.0 L/min in process, 70-200 L/min purging, per the listing)",
         supply="not on the listing; three-phase 400 V class", supply_class="400V-3ph", weight_kg=1300, dims_mm=None,
         ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.machinio.com/listings/114865487-2014-slm-solutions-slm-280hl-in-lafayette-la"],
         read="2026-12-12T07:54:30Z (rig)", status="estimate",
         notes="Price on request; band and weight (about 1.3 t) are this run's estimates. The listing gives the optics "
               "only as 'often' one 400 W or two lasers."),
    # ------------------------------------------------------------------ sold / ended (price data only)
    dict(id="X-REALIZER50-DE", kind="sold", make="Realizer", model="SLM 50 (100 W)", seller="amikon (Borken)",
         location="DE", origin="DE", year=None, hours=None, tested="'excellent (used)'",
         price=27500, cur="EUR", price_basis="sold", includes="accessories and software",
         laser_w=100, laser_n=1, spot_um=None, shape="round", bx=70, by=None, bz=40, o2_ppm=None, gas="Ar",
         supply=None, supply_class="240V-1ph", weight_kg=200, dims_mm=None, ul2011="none found", class1="unknown", lead_weeks=None,
         src=["https://www.amikon-shop.de/en/realizer-slm-50-industrial-metal-3d-printer-100-w-including-accessories-software/maschinery/a-24903"],
         read="2026-12-12T06:53:03Z (rig: Machineseeker copy 404)", status="estimate",
         notes="Sold (amikon) and the Machineseeker copy returns 404."),
    dict(id="X-AM250-DE", kind="sold", make="Renishaw", model="AM250 with SMC chiller", seller="amikon (Borken)",
         location="DE", origin="GB", year=None, hours=None, tested="not stated",
         price=36500, cur="EUR", price_basis="sold", includes="chiller",
         laser_w=200, laser_n=1, spot_um=None, shape="rect", bx=250, by=250, bz=300, o2_ppm=None, gas="Ar",
         supply="230 V 1 PH + N + PE, 16 A", supply_class="240V-1ph", weight_kg=1100, dims_mm=None,
         ul2011="none found", class1="not read: ask the seller for the 21 CFR 1040.10 report", lead_weeks=None,
         src=["https://www.amikon-shop.de/en/renishaw-am250-metal-3d-printer-and-the-associated-smc-thermo-chiller-hrs024-a-20-t-ms400/3d-lasersinter/a-24823"],
         read="2026-12-12T06:55:30Z (rig)", status="estimate",
         notes="'Only 0 in stock' when read; the €36,500 price is from a search extract."),
]

# Two more NRTL directories, searched through the rig on 2026-12-12 (reads.csv, 10:14-10:31 UTC) by maker and by model:
# Intertek's ETL Listed directory and UL Product iQ's abridged (no-login) search. Neither has a machine listing for any
# maker here. Intertek lists Concept Laser's M2 Cusing (a 250 mm machine) and TRUMPF's lasers, laser cutters and
# punches to UL 2011, but no Mlab and no TruPrint; Product iQ shows EOS and 3D Systems only for additive-manufacturing
# plastics (EOS also for an electronics component) and DMG MORI only for control panels. ul2011 stays "none found".
_NRTL_MORE = {"Concept Laser": "Intertek's ETL directory lists Concept Laser's M2 Cusing to UL 2011, not the Mlab; "
                               "UL Product iQ's abridged search has no record",
              "TRUMPF": "Intertek's ETL directory lists TRUMPF's lasers, laser cutters and punches to UL 2011, no "
                        "TruPrint; UL Product iQ's abridged search shows TRUMPF components only",
              "EOS": "no record for EOS GmbH in Intertek's ETL directory; UL Product iQ's abridged search shows EOS only "
                     "for additive-manufacturing plastics and an electronics component",
              "3D Systems": "no record in Intertek's ETL directory; UL Product iQ's abridged search shows 3D Systems only "
                            "for additive-manufacturing plastics",
              "DMG MORI": "no record in Intertek's ETL directory; UL Product iQ's abridged search shows DMG MORI only for "
                          "industrial control panels",
              "Nikon": "no record in Intertek's ETL directory; UL Product iQ's abridged search shows Nikon only for "
                       "healthcare equipment"}
for _r in LISTINGS:
    if _r["ul2011"].startswith("none found"):
        _more = next((v for k, v in _NRTL_MORE.items() if k in _r["make"]),
                     "no record in Intertek's ETL directory or UL Product iQ's abridged search")
        if _r["ul2011"].endswith(", searched 2026-12-12)"):
            _r["ul2011"] = _r["ul2011"][:-len(", searched 2026-12-12)")] + "; " + _more + ", searched 2026-12-12)"
        else:
            _r["ul2011"] = "none found (" + _more + ", searched 2026-12-12)"

# ---------------------------------------------------------------- aluminum, and the used market
# From the Edison literature check (edison/commercial-machines/answer.md, LITERATURE_HIGH, 2026-12-12) and the
# listings themselves. Edison worked from papers and reviews, not from makers' material lists, so "maker lists" means
# a review says so and nothing here was read from the maker. Levels:
#   published   a paper printed AlSi10Mg (or the alloy named) on this model
#   maker lists a review says the maker lists aluminum; no paper on this model found
#   other Al    another aluminum alloy was printed on it; AlSi10Mg not found
#   not listed  the maker's compact material list (per a review) has no aluminum
#   not found   Edison found no aluminum paper or parameter set
#   not checked outside Edison's query, and not in the listing
DOI = {
    "martucci2021": "https://doi.org/10.3390/ma14185171",
    "akturk2021": "https://doi.org/10.1016/j.jmrt.2021.11.062",
    "khorasani2020": "https://doi.org/10.1007/s00170-020-05361-3",
    "asnafi2021": "https://doi.org/10.3390/met11030458",
    "ferreira2023": "https://doi.org/10.1007/s40964-023-00534-4",
}
_M100 = ("published", "AlSi10Mg production on the M 100 reported in published work (Edison, from a 2020 review and a "
         "2018 thesis; not read here)", DOI["khorasani2020"])
_TP1000 = ("maker lists", "the maker lists aluminum alloys (Edison, from two reviews); no AlSi10Mg paper on this model found",
           DOI["ferreira2023"])
_M270 = ("published", "AlSi10Mg single tracks on an EOSINT M 270 at 200 W (Martucci et al. 2021, as cited by Edison)",
         DOI["martucci2021"])
_DMP100 = ("not listed", "3D Systems' compact DMP material list gives CoCr, 17-4PH and 316L, not aluminum (Edison, from "
           "Asnafi 2021)", DOI["asnafi2021"])
_NF = ("not found", "no aluminum paper or parameter set found (Edison)", "")
_NC = ("not checked", "outside this run's literature check; ask the maker", "")
ALUMINUM = {
    "N-MX100": _NF, "N-MX100PRO": _NF, "N-MX120": _NF,
    "N-XM200G": ("maker lists", "the maker lists aluminum alloys (Edison, from a 2023 review); the published work on it "
                 "that Edison found is 316L", DOI["ferreira2023"]),
    "N-MPRINT": ("not found", "nitrogen by default, and aluminum needs argon; no AlSi10Mg parameter set found (Edison)", ""),
    "N-MYSINT100": ("other Al", "Scalmalloy (Al-Mg-Sc) printed at INFN-LNGS (Edison); the listing says the RM pack (glovebox, "
                    "< 100 ppm O2) is needed for Al", DOI["khorasani2020"]),
    "N-FASTFORM-X1": ("not listed", "the maker lists Ti, CoCr and TC4 only; a 2025 press article says FastForm's "
                      "machines can print aluminum", "https://www.fastform3d.com/product/deskfab-x1/"),
    "N-AO-A30": ("maker lists", "the maker's 2026 data sheet lists aluminum among nine alloys proven on the A30 "
                 "(AlSi10Mg and 6061 for the A100); no paper found",
                 "https://aometal.com/wp-content/uploads/2026/11/AO-Metal-A30-datasheet-2026-v4.pdf"),
    "N-FUSIONX": ("not listed", "the maker lists SS, Ti, superalloys and HEA; Metal AM's launch article on its 100X "
                  "lists aluminum among the 100X's materials",
                  "https://www.metal-am.com/lasefinity-introduces-compact-100x-metal-am-machine-with-integrated-nitrogen-generation/"),
    "N-FUSIONS": _NC, "N-METALONE": _NC, "N-XBUILD1000": _TP1000, "N-EOSM100R": _M100, "N-RITON-MLAB": _NC,
    "N-ZRAPID-ISLM160": _NC, "N-MATRIX-SLM120D": _NC, "K-SNOWPOD": _NC,
    "K-METAL1": ("not found", "a 60 W 445 nm diode: far below the 200-300 W the process run uses for AlSi10Mg", ""),
    "K-SCRAP1": ("not found", "no validated aluminum process or aluminum-rated filter found (Edison)", ""),
    "U-MLAB200R-US": ("published", "AlSi10Mg on an Mlab cusing 200R (Akturk et al. 2021)", DOI["akturk2021"]),
    "U-EOSM270-US": _M270, "U-EOSM270-DE": _M270,
    "U-EOSM280-US": ("published", "AlSi10Mg on the EOSINT M 270/M 280 family (Edison); the M 280 itself not checked",
                     DOI["martucci2021"]),
    "U-DMPD100-US": _DMP100, "U-PROXDMP100-GB": _DMP100,
    "U-PROX100-TR": (_DMP100[0], _DMP100[1] + "; this unit did dental CoCr", _DMP100[2]),
    "U-MLAB-TR": ("not checked", "the published AlSi10Mg work is on the Mlab cusing R (Martucci et al. 2021); the listing "
                  "doesn't say whether this 2013 unit is the R version", DOI["martucci2021"]),
    "U-PROXDMP200-US": ("not listed", "not confirmed on the compact ProX DMP models (Edison, from Asnafi 2021)",
                        DOI["asnafi2021"]),
    "U-PROXDMP320-US": ("not checked", "3D Systems lists aluminum for its 300 mm machines (Edison: DMP Flex 350 and up); "
                        "the ProX DMP 320 itself not checked", DOI["asnafi2021"]),
    "U-MLAB100R-CZ": ("published", "AlSi10Mg on an Mlab cusing R (100 W) at 75-95 W, 20-25 um layers (Martucci et al. "
                      "2021); this unit ran CoCr only", DOI["martucci2021"]),
    "U-EOSM100D-BA": (_M100[0], _M100[1] + "; a Dental unit may be limited to dental CoCr until converted", _M100[2]),
    "U-EOSM100-NL": _M100,
    "U-TP1000-RO": _TP1000, "U-TP1000-FR": (_TP1000[0], _TP1000[1] + "; this unit did dental work", _TP1000[2]),
    "U-TP1000-RS": _TP1000,
    "U-ORLAS-DE": _NF, "U-SLM125HL-DE": _NC, "U-LT30SLM-DE": _NC, "U-SLM280-US": _NC,
    "X-REALIZER50-DE": ("other Al", "EN AW-2618 and Al-Cu alloys printed on an SLM 50 at 100 W (Edison)", ""),
    "X-AM250-DE": ("published", "AlSi10Mg on the AM250/AM400 (Edison, from a 2020 thesis)", ""),
}

# Seller, condition, maker service and software, per used or maker-refurbished listing. From the listing (or the
# maker's own page) where it says so. The seller's record on its marketplace is in SELLER_RECORD below; no reviews
# outside the marketplaces were read (this run's search allowance was gone). The service lines marked (Edison) are
# Edison's summary of industry practice, which it gave without sources.
_EOS_SVC = "EOS: a paid inspection before it services a resold machine is usual (Edison)"
_3DS_SVC = "3D Systems: a paid inspection and a software-entitlement review are usual (Edison)"
_CL_SVC = "Colibrium Additive (ex-GE Concept Laser): license transfer not guaranteed; confirm in writing (Edison)"
_TP_SVC = "TRUMPF's TruPrint 1000 is now sold by ATLIX (Southlake TX) as the xBUILD 1000: ask ATLIX whether it services it"
_SLM_SVC = "Nikon SLM: inspection and license transfer may be required (Edison)"
SERVICE = {
    "N-EOSM100R": dict(seller="EOS itself (EOS Store, maker-refurbished)", service="EOS, until it phases out M 100 support "
                       "in September 2027 (EOS Store)", software="latest software included (listing)"),
    "U-MLAB100R-CZ": dict(seller="a Czech metal-AM reseller authorized by the maker (listing)",
                          service=_CL_SVC, software="not stated: ask"),
    "U-MLAB200R-US": dict(seller="BPAI LLC, a general surplus dealer in Baltimore", service=_CL_SVC,
                          software="not stated: ask"),
    "U-EOSM100D-BA": dict(seller="machinery dealer, Banja Luka",
                          service="EOS phases out M 100 support in September 2027 (EOS Store). " + _EOS_SVC,
                          software="EOSPRINT is licensed to the serial number (Edison): ask"),
    "U-EOSM100-NL": dict(seller="Inframotion 3D, a third-party refurbisher run by ex-EOS technicians (listing)",
                         service="the refurbisher; EOS support for the M 100 ends September 2027", software="not stated: ask"),
    "U-TP1000-RO": dict(seller="machinery dealer, Botosani", service=_TP_SVC,
                        software="not stated: ask"),
    "U-TP1000-FR": dict(seller="MULTISTATION SA, a used-machine dealer in St-Malo offering inspection, training, refurbishing and repair",
                        service="the dealer's refurbishing; " + _TP_SVC, software="not stated: ask"),
    "U-TP1000-RS": dict(seller="GINDUMAC GmbH (Kaiserslautern, Germany), a used-machine dealer; the machine is in Serbia", service=_TP_SVC,
                        software="not stated: ask"),
    "U-ORLAS-DE": dict(seller="machinery dealer, Emmelshausen",
                       service="maker support unclear (Edison): ask Coherent, which owns OR Laser, who services it", software="ask for the software keys"),
    "U-SLM125HL-DE": dict(seller="machinery dealer, Gueglingen",
                          service=_SLM_SVC, software="not stated: ask"),
    "U-EOSM270-DE": dict(seller="machinery dealer, Borken",
                         service=_EOS_SVC, software="software included (listing); transfer: ask"),
    "U-EOSM270-US": dict(seller="dealer on MachineTools.com",
                         service="replaced 'to maintain compatibility with EOS service program requirements' (listing), so "
                         "EOS may not service it", software="not stated: ask"),
    "U-EOSM280-US": dict(seller="several dealers (MachineTools.com, Machinio)", service=_EOS_SVC,
                         software="not stated: ask"),
    "U-DMPD100-US": dict(seller="dealer on MachineTools.com", service=_3DS_SVC,
                         software="the dental version may be locked to dental alloys: ask"),
    "U-PROXDMP200-US": dict(seller="dealer on MachineTools.com", service=_3DS_SVC, software="not stated: ask"),
    "U-PROXDMP320-US": dict(seller="dealer on MachineTools.com", service=_3DS_SVC, software="not stated: ask"),
    "U-PROXDMP100-GB": dict(seller="UniGreenScheme, a UK reseller of university surplus",
                            service=_3DS_SVC, software="not stated: ask"),
    "U-PROX100-TR": dict(seller="a seller in Istanbul (the listing gives no name)",
                         service="the listing says 3D Systems confirms spare parts and on-site service support. " + _3DS_SVC,
                         software="Phenix Dental CAM and Phenix Control HMI licences 'remain active' (listing): ask whether they transfer"),
    "U-MLAB-TR": dict(seller="a seller in Turkey (the listing gives no name)", service=_CL_SVC, software="not stated: ask"),
    "U-LT30SLM-DE": dict(seller="machinery dealer, Borken",
                         service="DMG MORI (the Realizer line): not checked; ask", software="not stated: ask"),
    "U-SLM280-US": dict(seller="Bayou Machinery, a machinery dealer in Lafayette LA", service=_SLM_SVC, software="not stated: ask"),
}


# Each seller's record on the marketplace that lists the machine, read off the listing page through the rig on
# 2026-12-12: years registered or listing, listings online, star rating with its review count, and badges, plus the
# listing's own last-updated date. These are the marketplaces' own counts, not independent reviews; a long record or
# many listings says the dealer trades steadily, not that this machine works. (listing id: (record, URL, read UTC))
SELLER_RECORD = {
    "N-EOSM100R": ("the maker's own store", "https://store.eos.info/products/refurbished-eos-m-100-2017",
                   "2026-12-12T07:13:53Z"),
    "U-MLAB100R-CZ": ("Machineseeker: registered in 2026, 3 listings online; listing updated 2026-10-20",
                      "https://www.machineseeker.com/concept+laser-mlab+100r/i-23020031", "2026-12-12T06:51:59Z"),
    "U-MLAB200R-US": ("Machinio: 4.5 stars from 2 reviews, 1,711 listings (one review is for a medical scope: a general "
                      "surplus dealer)", "https://www.machinio.com/listings/104975803-concept-laser-machines-mlab-cusing-200r-steel-metal-3d-printer-in-baltimore-md",
                      "2026-12-12T07:05:52Z"),
    "U-EOSM100D-BA": ("Machineseeker: no seller record shown; listing last updated 2026-05-19, seven months before this "
                      "read: ask whether it is still for sale", "https://www.machineseeker.com/eos-m+100+dental/i-21943868", "2026-12-12T08:46:23Z"),
    "U-EOSM100-NL": ("Machineseeker: registered in 2021, 14 listings online; listing last updated 2026-04-10, eight months "
                     "before this read", "https://www.machineseeker.com/eos-eosint+m100+m+100+dmls/i-19389646", "2026-12-12T06:52:44Z"),
    "U-TP1000-RO": ("Machineseeker: registered in 2026, last online the day before; listing updated 2026-11-24",
                    "https://www.machineseeker.com/trumpf-truprint+1000/i-23277184", "2026-12-12T07:13:11Z"),
    "U-TP1000-FR": ("Machinio: 122 listings, no rating shown; offers financing, inspection, training, refurbishing and repair",
                    "https://www.machinio.com/listings/102846443-2022-trumpf-truprint-1000-in-saint-malo-france", "2026-12-12T07:54:11Z"),
    "U-TP1000-RS": ("Machinio: 'Trusted Seller' badge, 4.33 stars from 3 reviews, 2,042 listings",
                    "https://www.machinio.com/listings/121900048-2016-trumpf-truprint-1000-in-serbia", "2026-12-12T07:54:21Z"),
    "U-ORLAS-DE": ("Machineseeker: registered in 2007, 23 listings online; listing updated 2026-06-26",
                   "https://www.machineseeker.com/or+laser-orlas+creator+3d-metall+drucker/i-18321901", "2026-12-12T07:13:20Z"),
    "U-SLM125HL-DE": ("Machineseeker: registered in 2018, 3 listings online, listing updated 2026-12-11; Exapro: "
                      "'Verified seller' badge, as-is, where-is", "https://www.machineseeker.ie/slm-slm+125+hl/i-22008903 "
                      "https://www.exapro.com/slm-125-hl-p261118106/", "2026-12-12T07:10:02Z"),
    "U-EOSM270-DE": ("Machineseeker: registered in 2012, 644 listings online, last online a week before; listing updated "
                     "2026-11-13. The Exapro copy (Turkey) has no verified badge", "https://www.machineseeker.com/eos-eos+m270/i-22240632 "
                     "https://www.exapro.com/eos-eosint-m-270-p260915073/", "2026-12-12T06:56:24Z"),
    "U-LT30SLM-DE": ("Machineseeker: the Borken dealer above (registered in 2012, 644 listings online)",
                     "https://www.machineseeker.com/eos-eos+m270/i-22240632", "2026-12-12T06:56:24Z"),
    "U-EOSM270-US": ("MachineTools.com: the seller has listed there for almost 22 years",
                     "https://www.machinetools.com/en/for-sale/689958-eos-m270-3d-printers", "2026-12-12T08:45:39Z"),
    "U-EOSM280-US": ("MachineTools.com: five listings from sellers listing there for about 6, almost 16 (two) and over 14 "
                     "(two) years", "https://www.machinetools.com/en/for-sale/756626-eos-m280-3d-printers https://www.machinetools.com/en/for-sale/738462-eos-m280-3d-printers "
                     "https://www.machinetools.com/en/for-sale/741419-eos-m280-3d-printers https://www.machinetools.com/en/for-sale/791369-eos-m280-3d-printers https://www.machinetools.com/en/for-sale/791370-eos-m280-3d-printers",
                     "2026-12-12T06:58:09Z"),
    "U-DMPD100-US": ("MachineTools.com: the seller has listed there for almost 22 years",
                     "https://www.machinetools.com/en/for-sale/724303-3d-systems-dmp-dental-100-3d-printers", "2026-12-12T06:57:27Z"),
    "U-PROXDMP200-US": ("MachineTools.com: the seller has listed there for almost 22 years",
                        "https://www.machinetools.com/en/for-sale/696992-3d-systems-prox-dmp-200-3d-printers", "2026-12-12T08:45:48Z"),
    "U-PROXDMP320-US": ("MachineTools.com: the seller has listed there for over 1 year",
                        "https://www.machinetools.com/en/for-sale/758310-3d-systems-prox-dmp-320-3d-printers", "2026-12-12T08:45:57Z"),
    "U-PROXDMP100-GB": ("LabX: no rating shown; listed 2026-06-02, updated 2026-12-08; no warranty",
                        "https://www.labx.com/item/3d-systems-prox-dmp-100-metal-laser-sintering-system/DIS-225824-ITEM-55628",
                        "2026-12-12T07:04:41Z"),
    "U-MLAB-TR": ("Exapro: no seller record shown; the product id suggests a September 2023 listing, and availability "
                  "was last confirmed 2026-02-02, ten months before this read",
                  "https://www.exapro.com/concept-laser-m-lab-cusing-100w-p230911091/", "2026-12-12T09:43:13Z"),
    "U-PROX100-TR": ("Exapro: no seller record shown; listed and availability confirmed 2026-09-14",
                     "https://www.exapro.com/phenix-systems-3d-systems-prox-100-p260914005/", "2026-12-12T09:44:04Z"),
    "U-SLM280-US": ("Machinio: 107 listings, no rating shown",
                    "https://www.machinio.com/listings/114865487-2014-slm-solutions-slm-280hl-in-lafayette-la", "2026-12-12T07:54:30Z"),
}

# Tianhong Laser's own small machines (the Mastrex MX100 appears to be its LM-M100D Lite), bought from the maker or
# another reseller: read on 2026-12-13 from the Actions runner and kept with that study in tianhong/ (PR 294).
from tianhong.listings_tianhong import ALUMINUM_TH, LISTINGS_TH  # noqa: E402

LISTINGS += LISTINGS_TH
ALUMINUM.update(ALUMINUM_TH)
