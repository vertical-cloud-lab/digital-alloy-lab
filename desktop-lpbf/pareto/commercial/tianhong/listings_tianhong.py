"""Tianhong Laser's own small LPBF machines, bought from the maker or another reseller, as commercial.py options.

The Mastrex MX100 appears to be Tianhong's LM-M100D Lite, the MX120 its LM-M100D and the MX150 its LM-M150 (see
README.md). These rows cost the originals on the same basis as the N-MX100 row: listings.py appends LISTINGS_TH to its
LISTINGS, so `python3 commercial.py` writes them to options.csv, marks the front and plots them with the rest.

Read on 2026-12-13 from the GitHub Actions runner (exit network AS8075, Microsoft), never through the lab Pi or any
tailnet device. Every value comes from the page in `src` unless `notes` calls it an estimate; reads.csv has every page
read, with its time and the Chinese text next to its translation. Prices are as listed: the maker lists USD prices on
Alibaba.com, FOB China, so no conversion is needed; the CNY figures in the notes use the ECB reference rate of
2026-12-11 (fx.py). The fields are listings.py's, plus three this study uses: `seller_short` (a short label),
`mastrex_twin` (the Mastrex model it matches, a key of MASTREX) and `read_rows` (the rows of reads.csv behind it).
"""
from tianhong.fx import CNY_PER_USD

READ = "2026-12-13 (this study, from the Actions runner)"

_ALI = "https://www.alibaba.com/product-introduction/"
_ALI_UK = "https://www.alibaba.co.uk/product-detail/"
_UL = ("none found (this study, 2026-12-13: no UL Product iQ, Intertek ETL or CSA record for Tianhong, LiMN or "
       "Mastrex; see tianhong/README.md)")
_CLASS1 = ("unknown (no FDA laser product report or accession number found for Tianhong, LiMN or Mastrex; the maker "
           "publishes no window OD at 1070 nm and no interlock rating)")
_TERMS = ("FOB China (Alibaba page data); 1-year warranty (free parts and online support); installation, training, "
          "US freight and duty not included")


def _cny(usd):
    return f"{usd * CNY_PER_USD:,.0f} CNY"


LISTINGS_TH = [
    dict(id="N-TH-M100DL", kind="new", make="Tianhong Laser (Suzhou)", model="LM-M100D Lite (300 W)",
         seller="Suzhou Tianhong Laser Co., Ltd. (the maker), its Alibaba.com store; the machine Mastrex sells as the MX100",
         seller_short="maker direct (Alibaba, FOB China)", mastrex_twin="MX100",
         location="CN", origin="CN", year=2026, hours=None, tested="new",
         price=18000, cur="USD", price_basis="from", includes=_TERMS,
         laser_w=300, laser_n=1, spot_um=None, shape="round", bx=100, by=None, bz=80, o2_ppm=100,
         gas="N2 or Ar (maker: 保护气体 氮气/氩气)",
         supply="220 V (maker: 电力消耗 220V), 50 Hz in China; under 3 kW (DirectIndustry extract); no 120 V or 60 Hz "
                "version published", supply_class="240V-1ph",
         weight_kg=150, dims_mm=(600, 640, 900), ul2011=_UL, class1=_CLASS1, lead_weeks=(3, 13),
         src=[_ALI + "Metal-3d-Printer-for-Dental-Prosthesis_1601396045022.html",
              _ALI_UK + "Metal-3d-Printer-for-Dental-Prosthesis_1601396045022.html",
              _ALI + "LM-M100D-Litepiocreat-Dental-3D-Printer_10000024464694.html",
              _ALI + "Professional-LIMU-100DLite-Desktop-Metal-3d_1601406790842.html",
              "https://www.tianhonglaser.com/product/247.html", "https://en.tianhonglaser.com/product/233.html",
              "https://www.tianhonglaser.com/news_1/24.html", "https://www.made-in-china.com/showroom/101591"],
         read="2026-12-13 03:43-03:50 UTC (this study, from the Actions runner)", status="datasheet",
         read_rows="prices 11, 12, 14, 16, 31-33; maker 7, 19, 67; lead 1, 2",
         notes=f"US$18,000 FOB for 1-3 units ({_cny(18000)} at the ECB rate of 2026-12-11), $17,000 for 4-5, $16,000 "
               "for 6 or more, on two of the maker's Alibaba listings; $20,000 for 1-2 on its 'LIMU-100DLite' listing, "
               "and $20,000 in a March 2026 aggregator capture. One price covers both build heights (Ø100 x 50 and "
               "Ø100 x 80 mm), so it is costed as a 'from' price. 'IPG Fiber Laser' (listing attribute); lead time 20 "
               "days for 1-3 units (listing), 1-3 months (the maker's Made-in-China profile). O2 <= 100 ppm (the maker's "
               "2026-09-10 article on the 'LIMN 3D LM-M100D Lite'). 150 kg; the English page gives 600 x 640 x 900 "
               "mm, as Mastrex's MX100 page does; the Chinese page gives 630 x 600 x 850 mm."),
    dict(id="N-TH-M100D", kind="new", make="Tianhong Laser (Suzhou)", model="LM-M100D, dental (300 W, Ø120 x 100 mm)",
         seller="Suzhou Tianhong Laser Co., Ltd. (the maker), its Alibaba.com store; the machine Mastrex sold as the MX120",
         seller_short="maker direct (Alibaba, FOB China)", mastrex_twin="MX120",
         location="CN", origin="CN", year=2026, hours=None, tested="new",
         price=33000, cur="USD", price_basis="from", includes=_TERMS,
         laser_w=300, laser_n=1, spot_um=None, shape="round", bx=120, by=None, bz=100, o2_ppm=None,
         gas="N2 or Ar (maker)",
         supply="220 V (Alibaba listing); no 120 V or 60 Hz version published", supply_class="240V-1ph",
         weight_kg=180, dims_mm=(700, 700, 1300), ul2011=_UL, class1=_CLASS1, lead_weeks=(1, 13),
         src=[_ALI + "LM-M100D-Dental-3D-Printer-for_10000024450738.html",
              _ALI_UK + "LM-M100D-Dental-3D-Printer-for_10000024450738.html",
              "https://en.tianhonglaser.com/product/232.html"],
         read="2026-12-13 03:43-03:50 UTC (this study, from the Actions runner)", status="datasheet",
         read_rows="prices 9, 13, 34; maker 20",
         notes=f"US$33,000 FOB for 1-3 units ({_cny(33000)}), $32,000 for 4-5, $31,000 for 6 or more; 'Ready to Ship', "
               "lead time 7 days for 1-3 units (listing); $31,000 in a March 2026 aggregator capture. SKUs Ø120 x 100 "
               "or Ø100 x 80 mm at one price. 'IPG光纤激光器' (IPG fiber laser, listing attribute). 700 x 700 x 1300 mm "
               "and 180 kg, the MX120's figures. The maker's page: control software 'Tianhong customized', build "
               "preparation in Magics (licence provided by the client)."),
    dict(id="N-TH-M150", kind="new", make="Tianhong Laser (Suzhou)", model="TH-M150 / LM-M150 (500 W)",
         seller="Suzhou Tianhong Laser Co., Ltd. (the maker), its Alibaba.com store; the machine Mastrex sells as the MX150",
         seller_short="maker direct (Alibaba, FOB China)", mastrex_twin="MX150",
         location="CN", origin="CN", year=2026, hours=None, tested="new",
         price=25000, cur="USD", price_basis="from", includes=_TERMS,
         laser_w=500, laser_n=1, spot_um="50-100", shape="rect", bx=153, by=153, bz=120, o2_ppm=100,
         gas="N2 or Ar (maker)",
         supply="380 V three-phase, 4.1 kW (maker: 电力及损耗 380V；4.1KW)", supply_class="400V-3ph",
         weight_kg=800, dims_mm=(1000, 730, 1788), ul2011=_UL, class1=_CLASS1, lead_weeks=(4, 13),
         src=[_ALI + "3d-Metal-Printer-TH-M150-Metal_1601349968123.html",
              _ALI_UK + "3d-Metal-Printer-TH-M150-Metal_1601349968123.html",
              _ALI + "Entry-Level-TH-M150-Mini-Laser_11000019722605.html",
              "https://www.tianhonglaser.com/product/230.html", "https://en.tianhonglaser.com/product/229.html"],
         read="2026-12-13 03:43-04:02 UTC (this study, from the Actions runner)", status="datasheet",
         read_rows="prices 8, 10, 28, 35; maker 9, 74",
         notes=f"US$25,000 FOB for 1-3 units ({_cny(25000)}), $23,000 for 4-5, $20,500 for 6 or more, on two of the "
               "maker's listings; lead time 30 days (listing). 'IPG光纤激光器' (listing attribute). The maker's page: "
               "O2 <= 100 ppm, spot 50-100 um, 20-120 um layers, up to 20 cm3/h, 0.8 t, 1000 x 730 x 1788 mm (the "
               "English page: 960 x 730 x 1788 mm and a 200 W laser). Mastrex lists its MX150 (960 x 730 x 1790 mm, "
               "800 kg) at $89,000."),
]

# Mastrex's list prices for the twins (Oct 2026 catalog; the MX120 from the Apr 2026 catalog Tech-Labs hosts).
MASTREX = {
    "MX100": dict(id="N-MX100", price=39000,
                  src="https://mastrex.com/wp-content/uploads/2026/10/mastrex-full-catalog_compressed.pdf"),
    "MX120": dict(id="N-MX120", price=49000, src="https://tech-labs.com/sites/default/files/pdf-files/MX120-Catalog.pdf"),
    "MX150": dict(id=None, price=89000,
                  src="https://mastrex.com/wp-content/uploads/2026/10/mastrex-full-catalog_compressed.pdf"),
}

# Aluminum evidence, in listings.py's ALUMINUM format: (level, evidence, source)
_NO_PAPER = "no paper, thesis or patent naming a Tianhong or LiMN machine found (Edison and this study, 2026-12-13)"
ALUMINUM_TH = {
    "N-TH-M100DL": ("not listed", "the maker lists titanium, cobalt-chrome and stainless steel (钛合金、钴铬合金、不锈钢等) "
                    "for this model, though its export site listed AlSi10Mg, AlSi7Mg0.6, A6061 and AlSi12 for its metal "
                    "printers in general and Linmu's test engineers run aluminum process tests; Mastrex lists aluminum "
                    "for the same machine; " + _NO_PAPER,
                    "https://www.tianhonglaser.com/product/247.html"),
    "N-TH-M100D": ("not listed", "the maker lists titanium, cobalt-chrome and stainless steel; Mastrex's MX120 catalog "
                   "sells 6061 powder (ZY6061) for the same machine; " + _NO_PAPER,
                   "https://en.tianhonglaser.com/product/232.html"),
    "N-TH-M150": ("maker lists", "the maker's English TH-M150 page lists 'aluminum alloys' (its Chinese page lists no "
                  "materials); " + _NO_PAPER, "https://en.tianhonglaser.com/product/229.html"),
}

# The duty on a China-origin LPBF machine, split by part (rate on the customs value). commercial.py's IMPORT_RATE['CN']
# is the total it applies (37.5 / 40 / 45 %); this split is for the README's table. Read 2026-12-13, import rows.
DUTY = {"hts": "8485.10.01.00", "parts": [
    ("MFN (column 1) rate, HTS 8485.10.01.00 'Machines for additive manufacturing: By metal deposit'", 0.025,
     "USITC HTS REST API, 2026 HTS Revision 24 (import 1-3)"),
    ("Section 301 List 3, heading 9903.88.03 (U.S. note 20(f) lists 8485.10.01)", 0.25,
     "HTSUS Rev 24 chapter 99 (import 9, 10)"),
    ("Section 301 forced-labor action, heading 9903.05.31, on entries from 2026-07-24", 0.125,
     "CBP CSMS # 69326983; 91 FR 47318 (import 6, 7, 11, 12)"),
]}

# Direct-import costs commercial.py's basis doesn't carry: (item, low, expected, high, why). This study's estimates;
# landed.py adds them, with commercial.py's contingency on top, to give a second all-in that options.csv doesn't carry.
# They assume the maker has an FDA laser product report for the machine; README.md treats that as a condition.
EXTRAS = [
    ("The maker's engineer on site to commission it (air fare, hotel, visa, service days), on top of commercial.py's "
     "install line", 0, 4000, 12000,
     "The listings offer online support; the maker's export site offers installation, commissioning and training, "
     "and its after-sales engineers do on-site work, but no price or US visit terms are published. Low: commissioning "
     "by video; high: two engineers, or a second trip"),
    ("A 60 Hz chiller and 60 Hz motors, ordered with the machine", 0, 500, 3000,
     "China's grid is 50 Hz and the maker publishes 220 V only. Chiller makers sell 50 Hz and 60 Hz versions, chosen "
     "at order; a 50 Hz single-phase motor may not start properly on 60 Hz"),
    ("A 208-to-230 V buck-boost transformer, if CB 154's two-pole circuit is 208 V", 0, 800, 1500,
     "A 208Y/120 V service gives 187-218 V at the outlet (ANSI C84.1 Range A, as PacifiCorp publishes it), up to 15 % "
     "under the maker's 220 V"),
    ("Spares bought with the machine (protective windows, recoater blades, filters, seals)", 500, 1500, 3000,
     "No US stock or service center found for the maker; otherwise each part waits on air freight and a customs entry"),
    ("Year-2 cover: the expected cost of a laser, scanner or controller fault in the second year, which Mastrex's "
     "2-year warranty may cover and the maker's 1-year warranty doesn't", 0, 500, 6000,
     "A part shipped from China by air, with about 40 % duty and a broker's entry; the weeks of downtime aren't costed. "
     "Mastrex's catalogs promise 2 years, but its earlier generic warranty covered the laser source and its power "
     "supply for 1 year only, so the difference may be smaller"),
]
