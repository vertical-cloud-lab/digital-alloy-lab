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
    "weg_cutsheet": dict(file="CWBS12-33-30C03_cutsheet.pdf", bytes=200887,
                         url="https://cdn.automationdirect.com/static/specs/cutsheet/cwbs12-33-30c03_cutsheet.pdf",
                         sha256="b3994b4e6b39ab68c41c8489588cfe897c5d2832803d8988086cf0edaa750068",
                         gives="3 NO power poles, 3 NO / 3 NC safety auxiliary contacts, 24 VDC coil, DIN rail or panel"),
    # (the STEP is in vendor_cad.FILES: CWBS12-33-30C03.STEP)
    # ---- Phoenix Contact PLC-RSC-24DC/21 (2966171) ----
    "phoenix_ds_2025": dict(file="phoenix_contact_2966171_en.pdf", bytes=706394,
                            url="https://www.mouser.com/datasheet/3/507/9/phoenix_contact_2966171_en.pdf",
                            sha256="446af038ff65dfa0b299b4ce80cf607257f7b103c84e1ae6fed34e1e6a414424",
                            gives="Phoenix's data sheet (Nov 5, 2025): width 6.2, height 80, depth 94, 0.14-2.5 mm2, "
                                  "strip 8 mm; no dimensional drawing. Mouser answers a plain client with a bot page: "
                                  "fetched in a headed browser", browser=True),
    "phoenix_ds_2010": dict(file="2966171.pdf", bytes=170850,
                            url="https://media.digikey.com/pdf/Data%20Sheets/Phoenix%20Contact%20PDFs/2966171.pdf",
                            sha256="3108e15c9ff896f65643668dc0e005f85cecc6b04ede7f8ea26ebc9133827690",
                            gives="Phoenix's catalog extract (Mar 24, 2010): the product photo (390 x 408 px), 6.2 / 94 / 80"),
    # ---- eletechsup 24DIA16_R ----
    "eletechsup_page": dict(file="24dia16.json", bytes=None,
                            url="https://www.eletechsup.com/products/24dia16-6-5-25v-16-ch-di-npn-digital-plc-io-expanded-"
                                "3000vdc-photoelectronic-iso.json", sha256=None,
                            gives="the maker's text: 70*88*47 with the DIN carrier, 68*72*25 the board only, 130 g / 68 g; "
                                  "six 1050 x 1050 photos"),
    # ---- Zaber PS14S-48V37 ----
    "zaber_photo": dict(file="PS14S-48V37_1x1.jpg", bytes=112908,
                        url="https://www.zaber.com/fs/accessories/PS14S-48V37/PS14S-48V37_1x1.jpg",
                        sha256=None, gives="1500 x 1500 product photo: the brick, the NEMA 5-15P cord, the DC cord and plug"),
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
