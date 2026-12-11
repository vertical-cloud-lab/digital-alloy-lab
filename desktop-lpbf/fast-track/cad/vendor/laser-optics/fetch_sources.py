"""Re-fetch the drawings, datasheets and listing photos the laser-optics parts were drawn from, and check their sha256.

None of these files is committed: they are the makers' and sellers' (FIDELITY.md says which part each one fed).
This script downloads them into a scratch directory outside the repository and compares each against the sha256
recorded when it was read (2026-12-10 unless noted).

    python desktop-lpbf/fast-track/cad/vendor/laser-optics/fetch_sources.py              # all, into /tmp/lo-sources
    python desktop-lpbf/fast-track/cad/vendor/laser-optics/fetch_sources.py --dir D      # elsewhere
    python desktop-lpbf/fast-track/cad/vendor/laser-optics/fetch_sources.py --only scanlab_brochure linos_datasheet

A mismatch means the maker changed the file (or a listing photo was re-encoded): re-read it before trusting the
numbers in lo_parts.py. eBay listings end and their photos expire; Edmund's and Digi-Key's sites answer some runners
with a bot check, in which case fetch from a lab Pi (CLAUDE.md, "Onshape: signing in through the browser", has the
tunnelled-browser route) and re-run with --dir pointing at the saved files and --check-only.
Downloaded files are untrusted data: this script only hashes them and never opens them otherwise.
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import sys
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
EBAY_IMG = "https://i.ebayimg.com/images/g/{key}/s-l1600.jpg"

# key: (file name, URL, sha256 (None: the site makes the file per request), what it gave lo_parts.py)
SOURCES = {
    "scanlab_brochure": (
        "SCANLAB-hurrySCAN-EN.pdf",
        "https://www.scanlab.de/sites/default/files/2026-11/SCANLAB-hurrySCAN-EN.pdf",
        "1f2c7cbe58ec4bc987e2e07323f96db8266ad8bf7648f762691cb13239ec1cb3",
        "hurrySCAN 20/30 drawing p. 3: housing, objective and entrance positions, connector (6) and W/W/A positions"),
    "scanlab_pinout": (
        "pin-out-hurrySCAN-20-30mm.pdf",
        "https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf",
        "41984bfc62fde87cc63b456ccfef6e29622fb7e79cfe3ef8d6e3b896c79044e8",
        "DB-25 (digital XY2-100) and DE-9 (power) sockets: genders and sizes"),
    "linos_datasheet": (
        "4401-288-000-20_2021.12-V4.pdf",
        "https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/1068/4401-288-000-20_2021.12-V4.pdf",
        "cb4dcfc3a5b5a5785426e70224cead7c5d3d2e3fedaf7e917c4a5ef15e7fbad1",
        "F-Theta-Ronar 4401-288-000-20 drawing: M85 x 1 nose, flange A, 45 deg cone, Ø118 body, Ø119.8 ring, FFL/WD"),
    "ipg_ylr_sm_brochure": (
        "IPG_YLR_SM.pdf",
        "https://www.laser-concierge.com/productsearch/welding/IPG/img/YLR_SM/IPG_YLR_SM.pdf",
        "cfb547757727b9aed847dc6180145da81086420ca1d1471a557cb6e6f74ff7b6",
        "IPG YLR-SM brochure (a reseller's copy): the 500 W SM unit is water-cooled, 6RU 19 in., 50 kg"),
    "ipg_ylr_series_ds": (
        "IPG_YLR-Series_DS_EN_LTR.pdf",
        "https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf",
        "c536e2afb9e1a4d77724d97f1fc4779c0a2deaceed15c1940079d31c44557d2d",
        "IPG cabinet table: the 6U chassis 448 x 497 x 266 mm"),
    "ipg_yls_sm_ds": (
        "IPG_YLS-SM-Series_DS_EN_LTR.pdf",
        "https://cdn.ipgphotonics.com/3694f393-6e4c-49e4-9374-b1400126ebba/IPG_YLS-SM-Series_DS_EN_LTR.pdf",
        "5f54d22bc6aed6d55a1b2a646f87f4d1ddd4ca6b246c67a8f284923fbacafcbc",
        "single-mode output fiber lengths offered: 5, 10, 15, 20 m"),
    "ipg_user_guide": (
        "P21-010078.pdf",
        "http://docshare04.docshare.tips/files/25907/259076862.pdf",
        "1e4a6ae91fcccaceba4ba6fbb386fe8b81a04a6387a6c6f84536fe859b9c4420",
        "IPG YLR-Series user guide P21-010078 (a third-party copy): Figure 8 (fiber end with collimator); p. 92 "
        "minimum bend radius 100 mm unstressed, 200 mm stressed"),
    "eksma_pdf": (
        "EKSMA_Optics_Water-Cooled_Beam_Dump-990-0820.pdf",
        "https://cdn.eksmaoptics.com/rails/active_storage/blobs/proxy/eyJfcmFpbHMiOnsiZGF0YSI6Mjk3OSwicHVyIjoiYmxvYl9pZCJ9fQ"
        "==--8d5c83a9b3f1dc3e31a00e7ce4894e640bee27f2/EKSMA_Optics_Water-Cooled_Beam_Dump-990-0820.pdf",
        "d11a2f5ff67d4911781d24d400d804e7a12b426ac38e7f25c029c02ccf8e8f07",
        "990-0820 data: 1 kW, Ø66 aperture, hose Ø7"),
    "eksma_drawing": (
        "990-0820_dr.jpg",
        "https://cdn.eksmaoptics.com/rails/active_storage/representations/proxy/eyJfcmFpbHMiOnsiZGF0YSI6Mjk3OCwicHVyIjoiYm"
        "xvYl9pZCJ9fQ==--c0dc8ad4d8bdadb19ce55f2333903025fb5c9add/eyJfcmFpbHMiOnsiZGF0YSI6eyJmb3JtYXQiOiJqcGciLCJjb2xvdXJzc"
        "GFjZSI6InNyZ2IiLCJyZXNpemVfYW5kX3BhZCI6WzEwMDAsMTAwMCx7ImJhY2tncm91bmQiOlsyNTUsMjU1LDI1NSwyNTVdLCJhbHBoYSI6dHJ1ZX1"
        "dfSwicHVyIjoidmFyaWF0aW9uIn19--2ee19e9eb615f831ca4b15d22e68075aeace6369/990-0820_dr_xxx.jpg",
        "ea00618df54de9153b9b2eb0e871882e7a03bb9ea281afb7915215548a3422f6",
        "990-0820 drawing: Ø80 x 140, 164 with barbs, barbs at 0 and 30, M6 x 6 at 25"),
    "standa_10bdwc_step": (
        "1484320135_mod_2.zip",
        "https://www.standa.lt/files/catalog/1484320135_mod_2.zip",
        "253c3a527750679289e8aa15fae059990e6532b6a141faa2f7caccb36f5b9231",
        "Standa 10BDWC01-2, the same dump as EKSMA's 990-0820: the maker's STEP in a zip (Autodesk Inventor 2014, "
        "2017-01-13; the STEP's own sha256 is in lo_vendor_cad.py). Body, cavity cones, back-face screws and M6, the barb "
        "fittings and their M8 x 1.25 ports (from the page's 'Download 3D', www.standa.lt/prd_files.php?module=catalog&id=372)"),
    "standa_10bdwc_drawing": (
        "beam-dump-water-cooled-10BDWC01-2.pdf",
        "https://www.standa.lt/files/beam-dumps/beam-dump-water-cooled-10BDWC01-2.pdf",
        "171625ea070c280fd1e631d67a8ff20db886c7030b57713d7e9574455723295b",
        "Standa's drawing of the 10BDWC01-2: EKSMA's dimensions, plus the two 16 deg cones and the six screws on the back"),
    "edmund_29606": (
        "29-606_specsheet.pdf",
        "https://www.edmundoptics.com/Catalog/Specsheet/Specsheet/55525",
        None,     # generated per request (its sha256 changes every time; 525,903 bytes, 5 pages on 2026-12-10)
        "#29-606 window: Ø100.00 +0/-0.20, 5.00 +-0.10, CA 90 mm"),
    "gems_ft110": (
        "FT110.pdf",
        "https://hallaweb.jlab.org/tech/Detectors/public_html/manuals/data_sheets-manuals/G-I/G/gems_sensors/FT110.pdf",
        "06e2cc1e367d5e242b3233176dbfb08cf0feca6c8770494ef9f3701238e5a45b",
        "Gems FT-110 sheet E-9: 173931 is 0.5-5 L/min, 6900 pulses/L; body Ø17 x 55, housing 13.3 x 17 to 22.0, terminals to 30.0"),
    "parker_barbed": (
        "Industrial_Barbed_Fittings.pdf",
        "https://wilson-company.com/images/document/FSC/Industrial%20Barbed%20Fittings.pdf",
        "259d1670615e5c7dc67e6a5535018827d97c5bb9e31c40f27fe8bd8ae572b290",
        "Parker 3501E barbed fittings: 126HBL-6-6 (p. I11) hex 13/16, L 1.69, M .97, OD .415; 125HBL-6-4 (p. I10) hex 9/16, "
        "L 1.72, M .97, OD .415; 237-4-2 (p. I8) N .49, flow .120"),
    "parker_4400_82": (
        "Section_B_82_Series.pdf",
        "https://www.wilson-company.com/images/document/HPD/Section_B_82_Series.pdf",
        "32cee8b880ad811cb87895b949cfa154757ab7eab10f49204d1a59544abaac08",
        "Parker catalog 4400 US, 82 Series, p. B-198: 34982-8-4 DIN metric banjo, R 8 mm, 1/4 in. hose, A 36, B 16; "
        "AM-03 banjo bolt M8x1, hex 12"),
    "parker_pushlok": (
        "B4480-B176_PushLok_UK.pdf",
        "https://project-cms-rpc-endcap.web.cern.ch/RPC/Services/HiLumiPhase3/Cooling/Modification%20to%20RE2%20Flexibles/"
        "B4480-B176%20PushLok%20UK.indb.pdf",
        "8020af97005b0adffca76baadda698575e045da548820a90b799c9c541ea6b0c",
        "Parker Push-Lok Hoses and Fittings (CERN's copy), p. 9: 801PLUS-4 ID 6.4, OD 12.7, min bend R 65; 801PLUS-6 "
        "ID 9.5, OD 15.9, R 75 (804, 821FR, 836 the same OD at 1/4 and 3/8 in.)"),
    "omron_d4ns": (
        "D4NS_35392.pdf",
        "https://www.farnell.com/datasheets/35392.pdf",
        "c54038a2c01878472e4cb4145829da91e2adf964b248ab43209a3ecca1eb9d51",
        "Omron D4NS datasheet (Farnell's copy), p. 6: 1-conduit models 31 x 30.6 x 96 (head 30.2 x 30.6, 41 above the "
        "mounting line; body 31 x 30, 55 below); mounting slots 20-22 apart, holes 22 apart, 47 below. Not drawn yet "
        "(FIDELITY: the beam tube's interlock switch)"),
    "parker_pipe": (
        "3501E-J.pdf",
        "https://www.wilson-company.com/images/document/FSC/3501E-J.pdf",
        "47ab3a32ebaa65599901a1a62d2ff689dca9b9a4eea84444d2dffddc1a24ecdd",
        "Parker 3501E pipe fittings: 2203P-4 tee (p. J7) L 1.52, M .76, flow .441; 2203P-2 L 1.06, M .53, flow .339; "
        "209P-4-2 and 209P-6-2 bushings (p. J5) L .75"),
    "omega_tc_npt": (
        "2339518.pdf",
        "https://www.farnell.com/datasheets/2339518.pdf",
        "a1a56d1da087ea46c03069eadae602aba5160471f27d596976ecb7414d5e9a8a",
        "Omega TC-(*)-NPT sheet A-157: 1/4 NPT probe, Ø6.4 x 13 tip, 14 hex, 19 thread and hex, Ø9.6, 64 to the spring's end; "
        "1/8 NPT probe, Ø3.2 x 13 tip, 11 hex, 14 thread and hex, 60"),
}

# the sellers' photos the grade-C parts were scaled from (FIDELITY.md names the known dimension for each)
PHOTOS = {
    "L1 eBay 287712672728 (YLR-400-SM-EOS; listing ended 2026-12-06)": {
        "xgwAAeSwaHBq7o62": "69857e58d604aee2bae2667decd77e8b2690a9b7f6657ca1e7f970e8c3f4ccfe",
        "VysAAeSwqxRq7o61": "d0eab61b2d0eba26d5f010d9443fadefbf3b1e20a6292eea3e78ddf9508031e0",
        "WJEAAeSwiVBq7o63": "48b8b654434e30bd61c19696fd3e40a05bc4d03cdb3079909cb853f64b69cb53",
        "qrAAAeSwI8hq7o64": "d2c11978f998bb4de2146f125511c34e07e18cb3dad4088503448b6bba8add55",
        "lu4AAeSwZ5hq7o66": "04d4cac9676ee7a9e4fb44f844224f6b0fe0127527e63ec90f8a3b29298d514e",
    },
    "L1b eBay 257041174571 (YLR-200-SM-EOS, the backup; listed 2026-12-10): front, rear, type plate, both sides": {
        "1HMAAeSw~wZoiRya": "52b840b60559ef99d935f3c4df2db952872f5fb03572e9f40828838243f201d8",
        "YEcAAeSwb5xoiRyl": "4bcbd5e445c06aee6c3121e9ec4607d5842b498d0120fe21f430541de5270af1",
        "GMwAAeSwI2poiRy~": "c4d768d3ad09d5fbb575fe78e35e61244059636a6923261f42c0f73ccdd89b0d",
        "GQwAAeSwDUFoiRyt": "66455c95f8e8bb9cd830e13b81d358e648acdc2dae977c7007bcaef0b63b41f2",
        "lCkAAeSwiCxoiRyf": "66131135198e0730807659110de4e1aa88add85518e0508f786eae0382b9505d",
    },
    "L3 eBay 358291508540 (hurrySCAN 25, SN 28805), photos 01-09 in listing order": {
        "EmEAAeSwRdNq1nbm": "eb4af3ea772fb0a0662c1b12f7809072aaa2d583e495b479fc0d13bd9991b234",
        "RjoAAeSwRB9q~mkq": "5a66c00d3bc6e62d851cb1846b102a334f889d9bd04bf149f19722dd3cd2ce8f",
        "WcYAAeSwPzBq8ssN": "735ff6c5795ece1a041d5ea1f972e9ea514c14585889d1c943c7eaacd9bd845b",
        "gycAAeSwjEBqotiu": "371feb2e9b1d5f76653d7b56ce3584cd33d2c4fb9f4ef70d57a01c32e117ad20",
        "hNMAAeSwmeVqotiu": "135346a521b6c9f52ffedaa0ea7792d98c05439f45452f95bc45ec9e8c11fa5a",
        "i6EAAeSwpRJqotiu": "95fbf0006a0ce46c4611919dbfa424f72cd539ae9c4191b603af27b6b71c95ba",
        "pYgAAeSw5uNqotiu": "9fb0d20864aba5674b37a3c37f03d572b80bf094aa8fe4350df77ca20806ac49",
        "vZwAAeSwPTBqotiu": "02602a608d80e4679df0201b6c20568aa94a3280e5e937d2555998a031da877d",
        "wvQAAeSwmlJqotiu": "74c2a19adb498b432c61d2b4a3f7ff35b2c9bff805e2d33e79ff75ede6d41e68",
    },
}


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url: str, dest: pathlib.Path) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
            f.write(r.read())
        return "fetched"
    except Exception as e:  # noqa: BLE001  (reported, not hidden)
        return f"failed ({type(e).__name__}: {str(e)[:80]})"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dir", default="/tmp/lo-sources", help="scratch directory (outside the repository)")
    ap.add_argument("--only", nargs="*", help="source keys to fetch (default: all, photos included)")
    ap.add_argument("--check-only", action="store_true", help="only hash files already in --dir")
    ap.add_argument("--no-photos", action="store_true", help="skip the listing photos")
    a = ap.parse_args()
    d = pathlib.Path(a.dir)
    d.mkdir(parents=True, exist_ok=True)
    jobs = [(k, n, u, s) for k, (n, u, s, _) in SOURCES.items() if not a.only or k in a.only]
    if not a.no_photos and not a.only:
        for grp, keys in PHOTOS.items():
            item = grp.split()[0]
            for key, s in keys.items():
                jobs.append((f"{item}:{key}", f"{item}_{key}.jpg", EBAY_IMG.format(key=key), s))
    bad = 0
    for key, name, url, want in jobs:
        dest = d / name
        how = "present" if a.check_only else fetch(url, dest)
        if not dest.exists():
            print(f"MISSING  {key:34s} {how}")
            bad += 1
            continue
        got = sha256(dest)
        if want is None:
            print(f"FETCHED  {key:34s} {how}  {dest.stat().st_size} bytes (made per request: read its numbers)")
            continue
        ok = got == want
        bad += not ok
        print(f"{'OK      ' if ok else 'CHANGED '} {key:34s} {how}  {got[:16]}{'' if ok else '  want ' + want[:16]}")
    print(f"{len(jobs) - bad} of {len(jobs)} match the recorded sha256")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
