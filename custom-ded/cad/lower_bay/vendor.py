"""The makers' files the lower-bay parts were drawn from: list them, or fetch them again and check their sha256.

    python custom-ded/cad/lower_bay/vendor.py            # list URL, size and sha256 of every file read
    python custom-ded/cad/lower_bay/vendor.py --fetch    # download into ~/.cache/digital-alloy-lab/lower-bay/

The files are the makers' copyright (STEP models, drawings, data sheets) and are never committed; only their URL,
size and sha256 are, in each part's `Source` (cooling.py, cabinet.py, safety.py). No sign-in is needed for any of
them. A file whose sha256 no longer matches has been revised by its maker: re-read it and update the part.
"""
from __future__ import annotations

import hashlib
import pathlib
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
CACHE = pathlib.Path.home() / ".cache" / "digital-alloy-lab" / "lower-bay"


def files():
    seen = {}
    for mod in ("cooling", "cabinet", "safety"):
        try:
            m = __import__(f"lower_bay.{mod}", fromlist=["PARTS"])
        except Exception:
            continue
        for b in getattr(m, "PARTS", {}).values():
            for s in b.sources:
                if s.sha256 and s.url not in seen:
                    seen[s.url] = (b.key, s)
    return seen


def main():
    fs = files()
    if "--fetch" not in sys.argv:
        for url, (key, s) in fs.items():
            print(f"{key:28s} {s.size or '':>9} {s.sha256}  {url}")
        print(len(fs), "files")
        return
    CACHE.mkdir(parents=True, exist_ok=True)
    bad = 0
    for url, (key, s) in fs.items():
        dest = CACHE / key / url.rstrip("/").split("/")[-1].split("?")[0]
        dest.parent.mkdir(parents=True, exist_ok=True)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research CAD check)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
        except Exception as e:
            print(f"FAIL {key}: {type(e).__name__} {e}")
            bad += 1
            continue
        dest.write_bytes(data)
        h = hashlib.sha256(data).hexdigest()
        ok = h == s.sha256
        bad += not ok
        print(f"{'ok  ' if ok else 'DIFF'} {key}: {dest.name} {len(data)} bytes")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
