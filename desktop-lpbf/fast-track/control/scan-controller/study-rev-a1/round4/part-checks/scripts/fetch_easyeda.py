#!/usr/bin/env python3
"""Fetch JLC's library record (symbol and footprint) for LCSC numbers from EasyEDA's public component API.

    python3 -I fetch_easyeda.py <cache dir> [--proxy 127.0.0.1:1080] [--interval 15] C2859595 C92651 ...

Saves <cache dir>/<LCSC>.json, the raw response, exactly as kicad/jlc_footprint_check.py's fetch_missing() does (the
same URL, user agent and curl call), so kicad/assembly_checks.py --update-bodies can read the folder. One request
every `interval` seconds; stops at the first HTTP 403. A number already in the cache is skipped. No sign-in.
The cache holds raw vendor records: keep it outside the repository (/tmp/dl/easyeda is the repo's default).
"""
import json
import os
import re
import subprocess
import sys
import time

URL = "https://easyeda.com/api/products/{}/components?version=6.4.19.5"


def main():
    args = sys.argv[1:]
    cache = args.pop(0)
    proxy, interval = None, 15.0
    while args and args[0].startswith("--"):
        k = args.pop(0)
        if k == "--proxy":
            proxy = args.pop(0)
        elif k == "--interval":
            interval = float(args.pop(0))
    os.makedirs(cache, exist_ok=True)
    todo = [a for a in args if re.fullmatch(r"C\d+", a)]
    for i, lc in enumerate(todo):
        dest = os.path.join(cache, lc + ".json")
        if os.path.exists(dest) and os.path.getsize(dest) > 1000:
            print(lc, "already in the cache", flush=True)
            continue
        tmp = dest + ".part"
        cmd = (["curl", "-sS", "-m", "40"] + (["--socks5-hostname", proxy] if proxy else []) +
               ["-A", "Mozilla/5.0 (X11; Linux x86_64)", "-o", tmp, "-w", "%{http_code}", URL.format(lc)])
        p = subprocess.run(cmd, capture_output=True, text=True)
        code = p.stdout.strip()
        ok = False
        if p.returncode == 0:
            try:
                with open(tmp, "rb") as f:
                    d = json.loads(f.read().decode("utf-8"))
                ok = isinstance(d, dict) and bool(d.get("success")) and isinstance(d.get("result"), dict)
            except (OSError, ValueError, UnicodeDecodeError):
                ok = False
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if ok:
            os.replace(tmp, dest)
            print(lc, "saved", os.path.getsize(dest), "bytes", now, flush=True)
        else:
            if os.path.exists(tmp):
                os.remove(tmp)
            print(lc, "FAILED: HTTP %s, curl exit %d" % (code, p.returncode), now, flush=True)
            if code == "403":
                print("stopped after HTTP 403; not fetched:", " ".join(todo[i + 1:]), flush=True)
                return 1
        if i + 1 < len(todo):
            time.sleep(interval)
    return 0


if __name__ == "__main__":
    sys.exit(main())
