"""Every source the fits read: URL, size, sha256, what it gives. Fetched to /tmp/dal-fit-sources (or the vendor cache
for the makers' CAD), never committed: the makers' drawings, CAD and photos are theirs. Read 2026-12-11.

    python -m vendor.electronics.fit.sources        # from desktop-lpbf/cad: fetch and check everything that is fetchable
"""
from __future__ import annotations

import hashlib
import pathlib
import sys
import urllib.request

DIR = pathlib.Path("/tmp/dal-fit-sources")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

SOURCES = {
    # ---- WEG CWBS12-33-30C03 (K1, K2) ----
    "weg_drawing": dict(file="CWBS12-33-30C03.pdf", bytes=149482,
                        url="https://cdn.automationdirect.com/static/drawings/2d/cwbs12-33-30c03.pdf",
                        sha256="73e13993cd491492e315c1fdaeda0463989698e4199bc1f062f3212479e49fa2",
                        gives="AutomationDirect's 2D drawing (vector, 9/23/2025): side, front and back views; 44.8 x 78.4 "
                              "(78.0 at the base), 98.7 to the main body's front, 137.5 with the front auxiliary block, "
                              "7.0 feet, 4 x dia. 4.5 holes at 35.0 x 70.0, the 35 mm rail"),
    "bfb22_drawing": dict(file="bfb-22.pdf", bytes=122741,
                          url="https://cdn.automationdirect.com/static/drawings/2d/bfb-22.pdf",
                          sha256="4632f66a741fa5eb9b93bd11b05594e7164b106d9868f1c00fa25c36d9f12281",
                          gives="AutomationDirect's drawing of WEG's BFB-22 front block (raster views): 42.0 x 45.0 face, "
                                "40.5 from its seat to the front tab, 46.0 with the clips behind the seat; on a CWB9-18 "
                                "with a DC coil, 139.0 overall"),
    "weg_cutsheet": dict(file="CWBS12-33-30C03_cutsheet.pdf", bytes=200887,
                         url="https://cdn.automationdirect.com/static/specs/cutsheet/cwbs12-33-30c03_cutsheet.pdf",
                         sha256="b3994b4e6b39ab68c41c8489588cfe897c5d2832803d8988086cf0edaa750068",
                         gives="3 NO power poles, 3 NO / 3 NC safety auxiliary contacts, 24 VDC coil, DIN rail or panel"),
    # (the STEP is in vendor_cad.FILES: CWBS12-33-30C03.STEP)
    # ---- Phoenix Contact PLC-RSC-24DC/21 (2966171) ----
    "weg_catalog": dict(file="WEG-contactors-for-safety-applications-CWBS-50070878-en.pdf", bytes=9013616,
                        url="https://static.weg.net/medias/downloadcenter/h43/h0c/"
                            "WEG-contactors-for-safety-applications-CWBS-50070878-en.pdf",
                        sha256="a10a4cf84ae63ed7ac4200c403d91a35002531f47ee1e846c153b6ae69cfceed",
                        gives="WEG's CWBS catalog, p. 18: terminal drives and torques (CWBS9-18: Phillips no. 2, 1.7 Nm "
                              "power, 1.0 Nm control; BFBS front blocks M3.5, 1.0 Nm); p. 21: a CWBS9-18 with a BFBS front "
                              "block is 139.2 deep (DC coil), the block 40.5, both to its front tab (the old row's 139.2)"),
    "phoenix_ds_2025": dict(file="phoenix_contact_2966171_en.pdf", bytes=706394,
                            url="https://www.mouser.com/datasheet/3/507/9/phoenix_contact_2966171_en.pdf",
                            sha256="446af038ff65dfa0b299b4ce80cf607257f7b103c84e1ae6fed34e1e6a414424",
                            gives="Phoenix's data sheet (Nov 5, 2025): width 6.2, height 80, depth 94, 0.14-2.5 mm2, "
                                  "strip 8 mm; its photo: gray base, white relay, orange lever, yellow LED; no drawing. Mouser answers a plain client with a bot page: "
                                  "fetched in a headed browser", browser=True),
    "phoenix_ds_2010": dict(file="2966171.pdf", bytes=170850,
                            url="https://media.digikey.com/pdf/Data%20Sheets/Phoenix%20Contact%20PDFs/2966171.pdf",
                            sha256="3108e15c9ff896f65643668dc0e005f85cecc6b04ede7f8ea26ebc9133827690",
                            gives="Phoenix's catalog extract (Mar 24, 2010): the product photo (390 x 408 px), 6.2 / 94 / 80"),
    "plc_v8_out": dict(file="PLC-V8-FLK14-OUT_2295554.pdf", bytes=1609626,
                       url="https://rspsupply.com/images/downloads/Phoenix/2/Phoenix%202295554/Phoenix%20Data%20Sheet.pdf",
                       sha256="1f2c2e8a3bf24bc91bbc95b5b9833ffb38bedbc7612d26e65b59542518d3d11d",
                       gives="Phoenix's PLC-V8/FLK14/OUT data sheet (2023-11-27), page 6: a 6.2 mm PLC module on NS 35 "
                             "drawn as vector lines, the adapter on its latch side: 87, 94, 64 + 40 = 104"),
    "plc_v8_in": dict(file="PLC-V8-FLK14-IN_2296553.pdf", bytes=2271587,
                      url="https://rspsupply.com/images/downloads/Phoenix/2/Phoenix%202296553/Phoenix%20Data%20Sheet.pdf",
                      sha256="ccc1db6b8a9b5e38a50a69ac913e005ec0c930c3436e2aa7985d50bb1f36e403",
                      gives="Phoenix's PLC-V8/FLK14/IN data sheet (2023), page 8: the same module, the adapter on its "
                            "lever side: 87, 94, 41 + 56 = 97"),
    "rel_mr": dict(file="REL-MR-24DC21_2961105.pdf", bytes=286209, url="https://www.farnell.com/datasheets/3577114.pdf",
                   sha256="409a347b721ff9bab1b206be500f11d72f173902a4dd30f2c699538a3da5a119",
                   gives="Phoenix's REL-MR-24DC/21 relay (2961105) data sheet, page 3: body 28 x 15 x 5, pins 3.5"),
    "plc_atp": dict(file="PLC-ATP-BK_2966841.pdf", bytes=285781, url="https://switchesplus.com.au/file/2792509/94542",
                    sha256="40b75bff33764ce09e15f5273493439e58644033b44fd0be4710c79780765699",
                    gives="Phoenix's PLC-ATP BK separating plate (2966841): 97.4 long (53.7 to one side of the rail's "
                          "center), 85.1 above the rail's top (90 overall), 2 thick"),
    # ---- eletechsup 24DIA16_R ----
    "eletechsup_page": dict(file="24dia16.json", bytes=None,
                            url="https://www.eletechsup.com/products/24dia16-6-5-25v-16-ch-di-npn-digital-plc-io-expanded-"
                                "3000vdc-photoelectronic-iso.json", sha256=None,
                            gives="the maker's text: 70*88*47 with the DIN carrier, 68*72*25 the board only, 130 g / 68 g; "
                                  "six 1050 x 1050 photos"),
    # ---- the eletechsup board's carrier: Phoenix UM 72 (distributors' copies of Phoenix's data sheets) ----
    "um72_sefe_r": dict(file="UM72-SEFE-R_2959353.pdf", bytes=258913,
                        url="https://pf.unikeyic.com/datasheet/46/82/8e29/46828e29582f3af12a56691e309ace60.pdf",
                        sha256="991dbbd55d8db4bb9db530fdf93f69373a54e06c91b082db010dbed692b2d7f2",
                        gives="UM 72-SEFE-R (2959353), side element with foot: its outline (page 2, 408 x 223 px), 89.6 "
                              "long, 39 / 44 / 46.5 off the panel on NS 35/7.5 / NS 32 / NS 35/15, 5 thick"),
    "um72_profile": dict(file="PHE1_2906225_Datasheet_en_1.pdf", bytes=85027,
                         url="https://uk.misumi-ec.com/pdf/vona/el/PHE1/PHE1_2906225_Datasheet_en_1.pdf",
                         sha256="c2ab8e42a8cd68e58a281a05ffdec94ec12cd48de4ccca8a9b23aec487994d2c",
                         gives="UM 72-PROFIL (2906225): section on a foot (page 3, 408 x 229 px): 86.8, 71.9, 68.5; 3.7, "
                               "8.6, 9, 6.4; 37.5 / 42.5 / 45 off the panel"),
    "um72_fe": dict(file="UM72-FE_2959382.pdf", bytes=70599, url="https://cdn.eicom.ru/media/PDF/4660743.pdf",
                    sha256="78afb113f7b138987e76c02f05af81c804f923e5b6318e40c6457fc510dc215b",
                    gives="UM 72-FE (2959382), the foot with the profile: 86.8, 72, 68.7; 3.7, 8.6, 3.1"),
    "um72_order_key": dict(file="UM72_2959256.pdf", bytes=84256,
                           url="https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/931/2959256.pdf",
                           sha256="0eefd294952516a3b231771378ddba2daf6fd7bb3b482e52c91a8d76c2cd6de6",
                           gives="UM 72 order key: profile = board - 3.5; module = profile + 3 per side element"),
    "edg_plug": dict(file="2EDGK-5.08_HanElectricity.pdf", bytes=705665,
                     url="https://atta.szlcsc.com/upload/public/pdf/source/20250429/6626F10C7F9D820CA9293D0F76DC1AE7.pdf",
                     sha256="0444d68bdfb715b25ffbfb1bbdf4c1af47faf68baf84d2fa26d27c8d132359b3",
                     gives="2EDGK-5.08 plug: 5.08 n x 15.10 x 17.20 (the 8.40 body and the contact tower), M2.5 screws"),
    "edg_vc_header": dict(file="2EDGVC-5.08_Degson.pdf", bytes=118547,
                          url="https://www.rcscomponents.kiev.ua/datasheets/2edgvc-508-datasheet.pdf",
                          sha256="8f1678a135dd0b10cc115d344fab7fa84472042359e8e7e353f0ad6ccb9825ad",
                          gives="2EDGVC-5.08 vertical header: 5.08 n + 1.4 x 8.2 x 12.1, pins 3.75 from its face"),
    # eletechsup's photos (cited, never committed): "16 Channels NPN Input, with Rail Box" and "Only Board"
    "eletechsup_photo_rail": dict(file="24DIA16_rail_box.jpg", bytes=100199,
                                  url="https://cdn.shopify.com/s/files/1/0707/8622/0189/files/"
                                      "10_84ccfe2f-d575-42e4-a74a-21a12216baa8.jpg?v=1740749641",
                                  sha256="a38f5a57545d7f75f73267f0985997e86e2ef03c98c105386e46627ddcde2a0e",
                                  gives="1050 x 1050: the board on the UM 72 carrier, the 4 + 8 way edge, the side element"),
    "eletechsup_photo_board": dict(file="24DIA16_board.jpg", bytes=126713,
                                   url="https://cdn.shopify.com/s/files/1/0707/8622/0189/files/"
                                       "10_bafbdb42-ce13-4c87-b75e-d3b4b11ad6cf.jpg?v=1740749642",
                                   sha256="cf757ee223eb326dede52fe0e77c82b9a1b55e2a398c7a24fb521f422170d9b4",
                                   gives="1050 x 1050: the board alone, its three blocks and components"),
    # ---- Zaber PS14S-48V37 ----
    "zaber_photo": dict(file="PS14S-48V37_1x1.jpg", bytes=112908,
                        url="https://www.zaber.com/fs/accessories/PS14S-48V37/PS14S-48V37_1x1.jpg",
                        sha256="122959cf2d02a5bc99d7ca42ab233442d01cb2e2f44e2bfbd657305db591a928",
                        gives="1500 x 1500 product photo: the brick, the NEMA 5-15P cord, the DC cord and plug"),
    "import_record": dict(file=None, bytes=None, url="https://www.importgenius.com/importers/zaber-technologies",
                          sha256=None, gives="a US bill of lading (2021-11-06, shipper E-STARS INT'L TECH. CO., LIMITED) "
                                             "for switching supplies EA11701S (48V 3.75A), EA13001Q (48V 6.45A), "
                                             "EA10681V (24V 3A), EA10681R (48V 1.25A): Zaber's PS14S, PS15S, PS12S, "
                                             "PS13S one for one (read 2026-12-11; a web page, not fetched by fetch())"),
    "wall_dtea1170_drawing": dict(file="dtea1170mechdraw.jpg", bytes=81594,
                                  url="https://www.wallindustries.com/wp-content/uploads/2016/07/dtea1170mechdraw.jpg",
                                  sha256="16181cda8f9057b7690b052152497ee403960ec9b794dc3042a3f43682f05c9e",
                                  gives="Wall Industries' DTEA1170 (EDAC EA1170) mechanical drawing, 2015-10-07, 917 x "
                                        "593 px: 179 x 65 x 40 +-1, top, end, side and bottom views"),
    "wall_dtea1170_datasheet": dict(file="DTEA1170.pdf", bytes=298223,
                                    url="https://www.wallindustries.com/wp-content/uploads/2016/07/DTEA1170.pdf",
                                    sha256="a8f8f9d35d5672f49cd0c7b3a69d5dde901870958a0bc148c4a9bd21bf270304",
                                    gives="the model code: the digit after 1170 is the inlet (1 = C14), suffix S = "
                                          "44-56 V 3.75 A 180 W; 705 g"),
    "edac_catalog": dict(file="edac-catalogo.pdf", bytes=5083044, url="https://digimax.it/assets/cataloghi/edac-catalogo.pdf",
                         sha256="6773ae68605288a7384e01e1fb3df34ca1c2a2dd89505ed01cd580e73f60767b",
                         gives="EDAC's catalog, PDF page 11: EA1170, 130-180 W, 12-56 V, 179 x 64.2 x 40"),
    # ---- SCANLAB RTC4 PCIe and the Dell Pro Tower QCT1250 (child 6) ----
    "rtc4_datasheet": dict(file="SCANLAB-RTC4-PCIe-Ethernet-EN.pdf", bytes=281770,
                           url="https://www.scanlab.de/sites/default/files/2026-11/SCANLAB-RTC4-PCIe-Ethernet-EN.pdf",
                           sha256="291c7ea43a85c7a566c3bcdb73f6a0edd303104c65dc868f1fa0335dc11f7035",
                           gives="SCANLAB's RTC4 data sheet (11/2026): 'Mechanical dimensions (161 x 106) mm', PCIe; page 1's "
                                 "product photo (xref 47, 1328 x 887, 'non-binding'): the card's component side and bracket"),
    "rtc4_manual": dict(file=None, bytes=None, url="https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html",
                        gives="RTC4 Installation and Operation Manual rev. 1.3e (the PCI board; read on ManualsLib): legend "
                              "p. 8 (VB2 primary scan head D-SUB 25-pin female, VB3 laser D-SUB 9-pin female, EXTENSION 1, "
                              "EXTENSION 2, LASER EXTENSION, 2. SCANHEAD, MARKING ON THE FLY; board length 160 mm); "
                              "pp. 53-56: EXTENSION 1 is 40-pin, 2. SCANHEAD 26-pin, LASER EXTENSION 26-pin"),
    "pcie_cem_r2": dict(file="pci-express-card-electromechanical-specification-revision-2.pdf", bytes=1335352,
                        url="https://tecsmith.github.io/homeassistant-pc-switch/specs/"
                            "pci-express-card-electromechanical-specification-revision-2.pdf",
                        sha256="414e71003be3c7c1a325df1793ea4c33267beb48dfe25d88b1beec21e5bf2f4a",
                        gives="PCI Express CEM r2.0 (PCI-SIG, a third party's copy): Fig. 5-3 the x1 edge (12.15 / 8.15 "
                              "about the key, 1.90 key, pads 0.70 on 1.00); Fig. 6-1 the card (111.15 / 106.65, datum A "
                              "57.15 from the end, holes 7.50 in at 4.85 and 90.25, main edge 8.25 up); Fig. 6-2 (59.05 "
                              "+-0.25 bracket face to datum A, 1.03 card end to the bracket's inside, opening 89.90 x "
                              "12.06 from 10.16 below the top, flange top 100.36); Fig. 6-4 the bracket (0.86 thick, "
                              "18.42 / 21.59, 112.75 / 120.02, flange 11.43 with a 4.42 slot, tabs 12.57 with #4-40 at "
                              "9.40, 85.40 apart, 10.11 below the top; tongue 10.19 wide from 4.11); Fig. 6-16 (the tips "
                              "3.40 above the system board)"),
    "dell_manual": dict(file="dell-pro-tower-qct1250-owners-manual.pdf", bytes=41446076,
                        url="https://dl.dell.com/content/manual20644456-dell-pro-tower-qct1250-owner-s-manual.pdf"
                            "?language=en-us",
                        sha256="eb84c7394ecc257ea7d27885aabde52311b58c899029161de25e9d3cf3f8542e",
                        gives="Dell's owner's manual: Table 2 (324.30 x 154 x 293); Figures 1, 2 and 4 (front, back, top) "
                              "as orthographic renders, 1800 x 1560 px (xrefs 1254, 1380, 1675); Figures 34 and 35 "
                              "(pp. 59-60, xrefs 9648, 9706): the card-retention bracket, hinged inside the case at "
                              "the rear, closing over the slot covers' and cards' flanges, and a blanking plate's "
                              "flange"),
}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fetch(key):
    s = SOURCES[key]
    DIR.mkdir(parents=True, exist_ok=True)
    if not s.get("file"):
        raise RuntimeError(f"{key}: a web page, read in a browser: {s['url']}")
    p = DIR / s["file"]
    if not p.exists():
        if s.get("browser"):
            raise RuntimeError(f"{key}: fetch {s['url']} in a browser and save it as {p}")
        req = urllib.request.Request(s["url"], headers={"User-Agent": UA})
        p.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    if s.get("sha256") and sha256(p) != s["sha256"]:
        raise RuntimeError(f"{p}: sha256 does not match the table (the source changed?)")
    return p


if __name__ == "__main__":
    for k in SOURCES:
        try:
            print(k, fetch(k))
        except Exception as e:                                          # noqa: BLE001
            print(k, "NOT FETCHED:", e, file=sys.stderr)
