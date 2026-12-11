"""Re-fetch the sources this reconstruction (#363, child 2: the hurrySCAN 25 and its input stack) read beyond
../../fetch_sources.py's, and check their sha256. None is committed. The seller's photos of SN 28805 (eBay 358291508540,
photos 04, 06 and 08) are ../../fetch_sources.py's (into /tmp/lo-sources); these go where common.py looks for them:
the SCANLAB sheets to /tmp/hs25-src/wayback (HS25_WB), the SAM 2.1 checkpoint to /tmp/sam (HS25_SAM).

    python desktop-lpbf/fast-track/cad/vendor/laser-optics/recon/hs25/sources.py            # all
    python desktop-lpbf/fast-track/cad/vendor/laser-optics/recon/hs25/sources.py --no-sam   # skip the 184 MB checkpoint

Downloaded files are untrusted data: this script only hashes them. All read 2026-12-11.
"""
from __future__ import annotations

import hashlib
import sys
import urllib.request

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import SAM_CKPT, WB  # noqa: E402

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
WAYBACK = "https://web.archive.org/web/"

# (folder, file name, URL, sha256, what it gave)
SOURCES = [
    (WB, "06_hurrySCAN25_e_2002.pdf",
     WAYBACK + "20030518015208id_/http://www.scanlab.de:80/frontend/media/PDF/06_hurrySCAN25_e.pdf",
     "c10a4d691fb8dea8c4326dd4bff965b53c192c698d4681e6e2a60a27e669b7db",
     "SCANLAB's hurrySCAN 25 data sheet (06/2002), p. 2: the beam-entrance side and the bottom, dimensioned "
     "(drawing.py reads their holes off the vector paths)"),
    (WB, "hurrySCAN20_hurrySCAN25_EN_2003.pdf",
     WAYBACK + "20050302182518id_/http://scanlab.de:80/frontend/media/produkte/hurrySCAN20_hurrySCAN25_EN.pdf",
     "8b91a1550c54c41b8935992b2f82b9995414f47c35dd49f7ea04975d5ff2541c",
     "SCANLAB's hurrySCAN 20 / 25 data sheet (08/2003), p. 2: the same views (beam displacement 29.88 for the 25); "
     "drawing.py's cross-check"),
    (SAM_CKPT.parent, SAM_CKPT.name,
     "https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_small.pt",
     "6d1aa6f30de5c92224f8172114de081d104bbd23dd9dc5c58996f0cad5dc4d38",
     "SAM 2.1 hiera-small checkpoint (Meta, facebookresearch/sam2): iou.py's silhouettes"),
]


def main() -> int:
    bad = 0
    for folder, name, url, sha, what in SOURCES:
        if "--no-sam" in sys.argv and name == SAM_CKPT.name:
            continue
        folder.mkdir(parents=True, exist_ok=True)
        p = folder / name
        if not p.exists():
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    p.write_bytes(r.read())
            except Exception as e:                                  # noqa: BLE001
                print(f"FAIL  {name}: {e}")
                bad += 1
                continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        ok = h == sha
        bad += not ok
        print(f"{'ok   ' if ok else 'DIFF '} {p}  {what}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
