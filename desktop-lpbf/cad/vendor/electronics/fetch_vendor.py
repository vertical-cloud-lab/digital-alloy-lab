"""Fetch the makers' CAD into the cache outside the repo and check every file's sha256 (#352).

    cd desktop-lpbf/cad && python -m vendor.electronics.fetch_vendor            # all files
    python -m vendor.electronics.fetch_vendor --check                           # only check what is cached
    python -m vendor.electronics.fetch_vendor --from DIR                        # copy from a local folder instead

The files are not ours to redistribute (vendor_cad.py says why for each maker), so they are never committed; the
cache is DAL_VENDOR_CACHE or ~/.cache/digital-alloy-lab/vendor-electronics. A file whose sha256 differs from the
table is not used: the maker may have revised it, so measure the new one before updating the table.
"""
from __future__ import annotations

import argparse
import shutil
import sys
import urllib.request

from .vendor_cad import CACHE, FILES, sha256


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--from", dest="src")
    a = ap.parse_args(argv)
    CACHE.mkdir(parents=True, exist_ok=True)
    bad = 0
    for name, f in FILES.items():
        dst = CACHE / name
        if not dst.exists() and not a.check:
            tmp = dst.with_suffix(dst.suffix + ".part")
            if a.src:
                hits = [p for p in __import__("pathlib").Path(a.src).rglob(name)]
                if hits:
                    shutil.copyfile(hits[0], tmp)
            else:
                req = urllib.request.Request(f["url"], headers={"User-Agent": "Mozilla/5.0 (fetch_vendor.py)"})
                try:
                    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as o:
                        shutil.copyfileobj(r, o)
                except Exception as e:                                # noqa: BLE001
                    print(f"{name}: download failed ({e}); fetch {f['url']} by hand into {CACHE}")
            if tmp.exists() and tmp.read_bytes()[:200].lstrip().lower().startswith((b"<!doctype html", b"<html")):
                tmp.unlink()                                          # a web page, not the file: IDEC's download
                print(f"{name}: the URL gave a web page; {f.get('how', 'fetch it by hand')}, into {CACHE}")
            if tmp.exists():
                tmp.replace(dst)
        if not dst.exists():
            print(f"{name}: missing")
            bad += 1
            continue
        h = sha256(dst)
        ok = h == f["sha256"]
        print(f"{name}: {'ok' if ok else 'SHA256 MISMATCH ' + h}  {dst.stat().st_size} B")
        bad += not ok
    print(f"cache {CACHE}: {len(FILES) - bad} of {len(FILES)} files ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
