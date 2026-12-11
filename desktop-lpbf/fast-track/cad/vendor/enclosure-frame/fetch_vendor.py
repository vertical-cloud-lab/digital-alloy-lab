"""Fetch the vendor CAD and drawings the enclosure-frame models were measured on (#350), and check their sha256.

None of these files may be redistributed (FIDELITY.md, "Licenses"), so they are not committed. This script puts them
in a scratch folder (default /tmp/ef-vcad) for ef_verify.py, which compares our derived models with them.

    python fetch_vendor.py [--dest /tmp/ef-vcad] [--only P107540,saginaw-enclosure]

The files are data. The script never runs anything it downloads; zips are unpacked only for plain member names.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
import urllib.request
import zipfile

IV = "https://www.idealvac.com/files/cad/{}.step"
SAG = "https://www.saginawcontrol.com/wczip/{}.zip"

# key: (url, sha256 read 2026-12-10, file name, what it is)
SOURCES = {
    "P107540": (IV.format("P107540"), "23ac7b6e858438a225689643cef8f20528974826d065b265e2a2c27c3f55d51d", "P107540.step",
                "Ideal Vacuum 12 x 12 x 12 in. Cube frame"),
    "P108171": (IV.format("P108171"), "314b3e95c73d26c6985bca41400a81d85d72713de40251a40c51ffdc33c1cafc", "P108171.step",
                "12 x 12 in. blank plate"),
    "P106868": (IV.format("P106868"), "8a9515de00fb4faf852cde069043af90dd59a73710a087821df9927f4978725d", "P106868.step",
                "hinge kit (one hinge, four 1/4-20 SHCS)"),
    "P107936": (IV.format("P107936"), "d36718bae5a22aca5fa0e62abbac44ae66752f1a95b8cfedc11c62c29bef2e05", "P107936.step",
                "quick knob assembly"),
    "P108102": (IV.format("P108102"), "0a4f72a81336215dba3bb4676768359221e01dfe9dd03ce64c3e77f787ccac43", "P108102.step",
                "KF-25 bulkhead U-clamp"),
    "P108174": (IV.format("P108174"), "c46303241fb58e5c1bd485653844a24d3ad651bfdc2ba01d76a9de67a55fb780", "P108174.step",
                "12 x 12 in. plate with KF bulkhead ports"),
    "P108153": (IV.format("P108153"), "2e34342e1e9f1d3f18e3fca6d04cdb74398470100ca14f9e5917ab447ac0fe74", "P108153.step",
                "12 x 12 in. plate with an ISO-F100 port"),
    "P109369": (IV.format("P109369"), "0d5bdc5b196adbbf89779fb2b91327dc3fbb619aa650c9dfc63957bc961e0425", "P109369.step",
                "12 x 12 in. viewing-window plate"),
    "P109184": (IV.format("P109184"), "22cec3c63660bea683a6e38521ef2b28fbdbc6f58af11e149680020bd9b1b5f7", "P109184.step",
                "12 in. Cube advanced kit with a hinged door (Ideal Vacuum's own assembly: hinge and knob positions)"),
    "P101243": (IV.format("P101243"), "64333ed96da39e72c091c7d628ec0d6be75ed013f1e5805acfec54106d16b4a0", "P101243.step",
                "KF-25 centering ring"),
    "P101203": (IV.format("P101203"), "49966e3c252092e07c3bf566e0fc46d26dd7b16ab3f7f4e5a81bc1d8f8f801db", "P101203.step",
                "KF-25 blank"),
    "saginaw-enclosure": (SAG.format("sce-16el1208sslp"),
                          "b6834e5c0ceea86617745b94f75be969875d1c9cf5776b1ca73461c74f8b34a3", "sce-16el1208sslp.zip",
                          "Saginaw SCE-16EL1208SSLP CAD package (STEP, IGES, Parasolid, sales drawing)"),
    "saginaw-subpanel": (SAG.format("sce-16p12"), "85d8f9db56aa57e0a496ea1e5f8fa45cbe09ddc58c4f363673d0764752494ab6",
                         "sce-16p12.zip", "Saginaw SCE-16P12 subpanel CAD package"),
    "omron-d4ns": ("https://www.fa.omron.co.jp/data_pdf/cat/d4ns_d4ns-sk_ds_e_9_9_csm1235.pdf",
                   "a15b1e58098429808da6d380f98502f7862848c6bcdc504045d989495f4e616f", "d4ns_ds_e_9_9.pdf",
                   "Omron D4NS datasheet CSM_D4NS_D4NS-SK_DS_E_9_9 (switch and D4DS-K1 key drawings)"),
    "8020-30-3030": ("https://8020.net/media/catalog/product/8/0/8020_aluminum_t-slot_profile_30-3030_dimensions.jpg",
                     "9ceb40fbb958cb11ad0a4e16e97a3625a90b3a583f618487ba1d287899c3d310", "30-3030_dimensions.jpg",
                     "80/20 30-3030 profile drawing"),
    "8020-45-4545": ("https://8020.net/media/catalog/product/8/0/8020_aluminum_t-slot_profile_45-4545_dimensions.jpg",
                     "32f9c01e97f7fef8892722ac045179ba1cac6ab39739ddd4f1b9ce357aaf361a", "45-4545_dimensions.jpg",
                     "80/20 45-4545 profile drawing"),
}
HDRS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept": "text/html,application/pdf,application/octet-stream,*/*;q=0.8", "Accept-Language": "en-US,en;q=0.9"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def fetch(key, dest):
    url, want, name, _ = SOURCES[key]
    path = os.path.join(dest, name)
    if not (os.path.exists(path) and sha256(path) == want):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HDRS), timeout=120) as r:
                data = r.read()
        except OSError as e:                          # Omron's site refuses some clients: save it from a browser
            print("%-20s blocked  (%s): save %s from a browser as %s" % (key, e, url, path))
            return False
        with open(path, "wb") as f:
            f.write(data)
    got = sha256(path)
    ok = got == want
    print("%-20s %s  %s" % (key, "ok      " if ok else "MISMATCH", name if ok else "got " + got))
    if ok and name.endswith(".zip"):
        sub = os.path.join(dest, name[:-4])
        os.makedirs(sub, exist_ok=True)
        with zipfile.ZipFile(path) as z:
            for m in z.namelist():
                base = os.path.basename(m)
                if not base or m.startswith(("/", "\\")) or ".." in m.replace("\\", "/").split("/"):
                    continue
                with z.open(m) as src, open(os.path.join(sub, base), "wb") as out:
                    out.write(src.read())
    return ok


def path(key, dest="/tmp/ef-vcad", member=None):
    """Where a fetched file lives (member: a file inside a zip's folder)."""
    name = SOURCES[key][2]
    return os.path.join(dest, name[:-4], member) if member else os.path.join(dest, name)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dest", default="/tmp/ef-vcad")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    os.makedirs(a.dest, exist_ok=True)
    keys = [k for k in a.only.split(",") if k] or list(SOURCES)
    bad = [k for k in keys if not fetch(k, a.dest)]
    if bad:
        print("not fetched or sha256 mismatch (blocked, or the vendor changed the file):", ", ".join(bad))
        sys.exit(1)


if __name__ == "__main__":
    main()
