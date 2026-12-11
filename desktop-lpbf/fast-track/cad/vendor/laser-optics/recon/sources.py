"""Re-fetch the sources this reconstruction (#363, child 1: the fiber side) read beyond ../fetch_sources.py's, and check
their sha256. None is committed. The L1 and L1b listing photos the fits use are ../fetch_sources.py's (into
/tmp/lo-sources); these go to /tmp/recon/src/<group>/.

    python desktop-lpbf/fast-track/cad/vendor/laser-optics/recon/sources.py

Downloaded files are untrusted data: this script only hashes them. All read 2026-12-11.
"""
from __future__ import annotations

import hashlib
import pathlib
import sys
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
DEST = pathlib.Path("/tmp/recon/src")
ART = "https://www.artisantg.com/"

# (group, file name, URL, sha256, what it gave)
SOURCES = [
    ("lapp", "74ba8c4f.pdf", "https://my.c.misumi-ec.com/book/LAP1_ENG_E01/pdf/0725.pdf",
     "26a298f988ba184aa72b61b62196aeda7494b05cbb8db1eac68cd1879dc5a9b0",
     "Lapp catalog p. 719 (Misumi's copy): SKINTOP BS-M table (thread, clamping range F, SW, C, D) and its drawing"),
    ("lapp2", "3e9ec08f.bin", "https://products.lappgroup.com/artno=53111710PDF",
     "4285c1d106e19aecdea0a3db57bc3970a53a3c7964334c343daf5d209b286307",
     "Lapp product information SKINTOP BS-M (15.05.2025): the same table, M16 clamping 4-10 mm"),
    ("lapp", "8d3346ae.pdf",
     "https://lappaustralia.com.au/downloads/LAPP/CAT2018_2019/LAPP-Main-Catalogue-2018-19%20_%20690.pdf",
     "6d74396becb1339c801daed6034eaa8590913560e7d244dee6d5890922504441",
     "Lapp catalog 2018/19 p. 690: the SKINTOP BT-M page, an alternative looked at, not used"),
    ("artisan", "ipg_photonics_ylr_200_sm_eos_manual_2026310131237.pdf",
     ART + "info/ipg_photonics_ylr_200_sm_eos_manual_2026310131237.pdf",
     "02b754eecd78669ba4ae9497683154e3d190578c08c921b484525219e92d863b",
     "IPG user guide P21-010106 (2015): Figure 2-8, the SM collimator (shape only; fig28.py)"),
    ("artisan", "ipg_photonics_ylr_200_sm_eos_datasheet_2026310131237.pdf",
     ART + "info/ipg_photonics_ylr_200_sm_eos_datasheet_2026310131237.pdf",
     "184760dac6d5568dc29f1600427037cb202a68ec40cfea887910d1b2c2eaace9",
     "IPG YLR-SM brochure (Artisan's copy): no collimator or cable dimensions"),
    ("artisan1030", "ylr1030_ds.pdf", ART + "info/IPG_Photonics_YLR_200_1030_Datasheet_20207110754.pdf",
     "7a849a46bebe7b748c73f8f35869836569d54a9bb48f2158d970eef2066e9ad4",
     "IPG YLR-1030 datasheet: the 5 mm affixed collimator up to 400 W; no drawing"),
]
SOURCES += [("artisan", f"ipg_photonics_ylr_200_sm_eos_view{k}_20263101390.jpg",
             ART + f"itemimages/ipg_photonics_ylr_200_sm_eos_view{k}_20263101390.jpg", h,
             "Artisan's photos of another YLR-200-SM-EOS (Nikon D7500 EXIF): looked at, not measured")
            for k, h in ((1, "952addc846de53f835d874c830e47e47277d93f2a2b66c13e8cc248f2732e29c"),
                         (2, "77de4a46d59f92fa8df8f059b54eb141b412d5a67dea51025ea244b421864068"),
                         (3, "7a94d59cfe2a1328895225fd8834e1dcfe4ae89510460ff36232fdc0f76327e4"),
                         (4, "f7f7670486462faee31cdd452047d8b80e4f5461a52b1b23747850a7e69e89fe"))]


def main() -> int:
    bad = 0
    for group, name, url, sha, what in SOURCES:
        d = DEST / group
        d.mkdir(parents=True, exist_ok=True)
        p = d / name
        if not p.exists():
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    p.write_bytes(r.read())
            except Exception as e:                                  # noqa: BLE001
                print(f"FAIL  {name}: {e}")
                bad += 1
                continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        ok = h == sha
        bad += not ok
        print(f"{'ok   ' if ok else 'DIFF '} {group}/{name}  {what}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
