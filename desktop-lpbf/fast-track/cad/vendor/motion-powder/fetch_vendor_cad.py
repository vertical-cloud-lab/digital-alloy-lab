"""Fetch the vendor files this subsystem's models were read from, into /tmp/ft-vcad/motion-powder, and check sha256.

    python vendor/motion-powder/fetch_vendor_cad.py            (any Python 3; no third-party packages)

None of these files is committed: Zaber publishes its STEP files with no license that allows redistributing them
(no terms of use for its CAD downloads could be found on zaber.com, 2026-12-10), and the datasheets are the makers'
copyright. What is committed is our own derived data (derived/*.json: per-solid silhouettes and hole tables, from
mp_derive.py) and our models (mp_zaber.py, mp_parts.py). mp_derive.py re-derives from these files:

    /tmp/venv/bin/python -I vendor/motion-powder/mp_derive.py derive      then   ... score

A file whose sha256 differs has changed at the vendor: re-derive, re-score and note it in FIDELITY.md.
"""
from __future__ import annotations

import hashlib
import pathlib
import sys
import urllib.request

DEST = pathlib.Path("/tmp/ft-vcad/motion-powder")
UA = {"User-Agent": "Mozilla/5.0 (fast-track CAD fetch)"}

# (local name, URL, sha256 as read 2026-12-10, what it is)
FILES = [
    ("X-LSM150x-E03.step", "https://www.zaber.com/fs/series/X-LSM-E/7/docs/X-LSM150x-E03.step",
     "f4fa01aac42d686ebaf5d4c1ae955f1cfe7b91a565dbcbde58458213667f9963", "Zaber X-LSM150B-E03 STEP (M1d)"),
    ("X-LSM100x-E03.step", "https://www.zaber.com/fs/series/X-LSM-E/7/docs/X-LSM100x-E03.step",
     "9d2d271f9122ca38cba02f71b16b83f836036a8f63663815f95a363520652ff7", "Zaber X-LSM100B-E03 STEP (M1c)"),
    ("X-VSR20A-E01.step", "https://www.zaber.com/fs/series/X-VSR-E/7/docs/X-VSR20A-E01.step",
     "122be5dda35bb04e80d74dce143170573816927c9c9d97da48ec85611946642d", "Zaber X-VSR20A-E01 STEP (M2)"),
    ("X-DC02.step", "https://www.zaber.com/fs/accessories/X-DC02/docs/X-DC02.step",
     "c6d5021083189d22a4bb900d5fb0087385a92a1aca289dd3f48b61f5b2149583", "Zaber X-DC02 M8 cable STEP (plugs)"),
    ("X-USBDC.step", "https://www.zaber.com/fs/accessories/X-USBDC/docs/X-USBDC.step",
     "ddadab9d042ac01c239595d9dd2e4a19b3261c89056a303d3e0306796ea071f7", "Zaber X-USBDC STEP"),
    ("X-LSM-E.pdf", "https://www.zaber.com/fs/series/X-LSM-E/7/docs/X-LSM-E.pdf",
     "b282138fe5519d9b1f6aaf836920c145fa42e4ef05e945813451b0ecb0ce82e7", "Zaber X-LSM-E drawing (connectors)"),
    ("qff/QFF-130DHVZ-12290.pdf",
     "https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/38/QFF_2D00_130DHVZ_2D00_12290.doc.pdf",
     "5486d4b9141b46eb32eb6a2adf39dbc82b2f49662d0b79170aaa9aea5862c64f",
     "LJ Device QFF-130DHVZ-12290 vibration motor spec and outline drawing (M3)"),
    ("murr/05-5207o_v1.pdf", "https://static.rapidonline.com/pdf/05-5207o_v1.pdf",
     "d4bb759abdddfea3baf56e13ec4cc1211946b8cc80fb25030c9f7bd69601a91d",
     "Murrelektronik 7000-08101-6310030 product PDF (M8 female 90 deg cordset), via Rapid Electronics (M1e)"),
    ("murr/05-5228o_v1.pdf", "https://static.rapidonline.com/pdf/05-5228o_v1.pdf",
     "6b5bae9e65c59c52af8840bedfef76db5f0117f1c8b623ad54c3541d6c9847f4",
     "Murrelektronik 7000-08611-0000000 product PDF (field-wireable M8 male), via Rapid Electronics (M1e)"),
    ("phoenix/52-3934_v1.pdf", "https://static.rapidonline.com/pdf/52-3934_v1.pdf",
     "482f866573363f88d241a07de04057395528625a8303c82b898d6330c4b1b713",
     "Phoenix Contact MSTB 2,5/ 2-ST-5,08 (1757019) product PDF, the 48 V plug's outline, via Rapid Electronics (M2)"),
    ("kabeltronik/adatlap-486521-purtronic-highflex-5x014qmm-unshielded-212051400-kabeltronik.pdf",
     "https://asset.conrad.com/media10/add/160267/c1/-/gl/000486521DS01/"
     "adatlap-486521-purtronic-highflex-5x014qmm-unshielded-212051400-kabeltronik.pdf",
     "4be2c134288737125ce274b5a7e535f0b925432e82890c885a30684745323b92",
     "Kabeltronik PURtronic Highflex data sheet (212021400 row: the vibration motor's cable), via Conrad (M3)"),
    ("pf/035491_eng.pdf", "https://files.pepperl-fuchs.com/webcat/navi/productInfo/pds/035491_eng.pdf",
     "c53e793ba7ccc7e26900d63daae72ae8c8bdcec94cb588f2b09a4098bb4c6201",
     "Pepperl+Fuchs M8 right-angle cordset datasheet (rejected: 30 V)"),
    ("pf/201892_eng.pdf", "https://files.pepperl-fuchs.com/webcat/navi/productInfo/pds/201892_eng.pdf",
     "b72564aacbc216b891758f11d875de43b1886a93cbb4e9a505d69e8419a3a18e",
     "Pepperl+Fuchs M8 right-angle cordset datasheet (rejected: 30 V)"),
]


def main():
    bad = 0
    for name, url, sha, what in FILES:
        p = DEST / name
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                    p.write_bytes(r.read())
            except Exception as e:  # noqa: BLE001
                print(f"FAIL  {name}: {e}")
                bad += 1
                continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        ok = h == sha
        bad += not ok
        print(f"{'ok  ' if ok else 'DIFF'}  {name}  {h[:16]}  {what}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
