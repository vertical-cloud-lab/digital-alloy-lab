"""The README's part-by-part table, from flat_a.json, flat_b.json and hours_flat.json (#260, PR 294, 2026-12-11).

Writes out/parts_flat.md and, if README.md has the markers below, replaces the table between them.

    /tmp/venv/bin/python desktop-lpbf/fast-track/flat/tables_flat.py
"""
from __future__ import annotations

import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
START, END = "<!-- parts table: tables_flat.py -->", "<!-- /parts table -->"
FRAC = {0.125: "1/8", 0.188: "3/16", 0.1875: "3/16", 0.25: "1/4", 0.375: "3/8", 0.5: "1/2", 0.625: "5/8", 0.75: "3/4",
        1.0: "1"}
ORDER = ("S1", "S2", "FT-0", "FT-1", "FT-1T3")


def thick(t):
    if t is None:
        return ""
    t = float(t)
    for k, v in FRAC.items():
        if abs(t - k) < 0.0015:
            return v + " in."
    return "%.3f in." % t


def mat(m):
    m = str(m or "")
    if "MIC-6" in m:
        return "MIC-6"
    if "6061" in m:
        return "6061-T6"
    if "5052" in m:
        return "5052-H32"
    if "304" in m:
        return ("304 " + ("#1" if "#1" in m else "#2B" if "#2B" in m else "")).strip()
    return m


def layer_text(x):
    q = int(x.get("qty", 1) or 1)
    s = "%s%s %s" % ("%d x " % q if q > 1 else "", mat(x.get("material")), thick(x.get("thickness_in")))
    bits = []
    nb = len(x.get("bends") or [])
    if nb:
        bits.append("%d bend%s" % (nb, "s" if nb > 1 else ""))
    taps = x.get("taps") or {}
    if taps:
        bits.append("tapped " + ", ".join("%d x %s" % (n, k) for k, n in taps.items()))
    csk = x.get("csk") or {}
    if csk:
        bits.append("%d countersunk" % sum(int(n) for n in csk.values()))
    hw = x.get("hardware") or {}
    if hw:
        bits.append("with " + ", ".join("%d x %s" % (n, k) for k, n in hw.items()))
    return s.strip() + (" (" + "; ".join(bits) + ")" if bits else "")


def short(name):
    n = re.split(r" \(|, ", str(name), maxsplit=1)[0]
    return n


def clean(s):
    return str(s or "").replace("|", "/").replace("\n", " ").strip()


def main():
    recs = {}
    for m in ("flat_a", "flat_b"):
        p = OUT / (m + ".json")
        if p.exists():
            for r in json.loads(p.read_text())["pieces"]:
                recs[r["pid"]] = r
    H = {r["pid"]: r for r in json.loads((OUT / "hours_flat.json").read_text())["pieces"]}
    rows = sorted((r for r in recs.values()), key=lambda r: (ORDER.index(r["state"]) if r["state"] in ORDER else 9,
                                                             r["pid"]))
    L = ["| Piece | State | Becomes | Why, or the simplest version | Shop h, machined -> now (exp.) |",
         "|---|---|---|---|---|"]
    for r in rows:
        d = r["disposition"]
        lay = [x for x in (r.get("layers") or []) if isinstance(x, dict)]
        vend = sorted({str(x.get("vendor_first", "")) for x in lay if x.get("vendor_first")})
        if d == "flat":
            proc = sorted({str(x.get("process", "")) for x in lay})
            what = "**flat** (%s): %s" % (", ".join(vend) or "OSH Cut", " + ".join(layer_text(x) for x in lay))
            if len(proc) == 1:
                what += "; " + proc[0]
            why = r.get("why", "")
        elif d == "machined, simplified":
            what = "**machined, simplified**" + ((" on a cut blank (%s): " % ", ".join(vend)) + " + ".join(
                layer_text(x) for x in lay) if lay else "")
            why = r.get("why", "")
        elif d == "stays machined":
            what = "**stays machined**"
            why = r.get("why", "")
            if r.get("simplest_version"):
                why += ". *Simplest version:* " + r["simplest_version"]
        elif d == "already sheet":
            what = "already sheet (%s): %s" % (", ".join(vend) or "SendCutSend", " + ".join(layer_text(x) for x in lay))
            why = r.get("why", "")
        else:
            what = d
            why = r.get("why", "")
        h = H.get(r["pid"])
        hrs = ("%.2f -> %.2f" % (h["machined"]["total_h"], h["flat"]["total_h"])) if h else ""
        L.append("| %s %s | %s | %s | %s | %s |" % (r["pid"], clean(short(r["name"])), r["state"], clean(what),
                                                    clean(why), hrs))
    md = "\n".join(L) + "\n"
    (OUT / "parts_flat.md").write_text(md)
    rd = HERE / "README.md"
    if rd.exists():
        s = rd.read_text()
        if START in s and END in s:
            a, b = s.index(START) + len(START), s.index(END)
            rd.write_text(s[:a] + "\n" + md + s[b:])
    print("%d pieces -> out/parts_flat.md" % len(rows))


if __name__ == "__main__":
    main()
