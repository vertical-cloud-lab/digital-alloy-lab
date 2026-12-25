#!/usr/bin/env python3
"""One row per BOM line: the live JLC and LCSC records, the quantity an order needs, stock trend and a value check.

    python3 bom_stock.py <scan-controller dir> <raw dir from fetch_live.py> <out csv> [<out json>]

Need per LCSC number (the rule in kicad/jlc_parts.py): max(boards x qty per board + JLC attrition, JLC minimum).
Low: JLC stock 0, or under 5x the 5-board need, or under 200 pieces.
"""
import csv
import json
import re
import sys
from pathlib import Path

SC = Path(sys.argv[1])
RAW = Path(sys.argv[2])
sys.path.insert(0, str(SC / "kicad"))
import design  # noqa: E402

PARTS = {p.ref: p for p in design.PARTS}
RAIL_V = {"+24V_IN": 24, "+24V_F": 24, "+24V": 24, "BUCK_SW": 24, "BUCK_BST": 30, "BUCK_EN": 24, "BUCK_RON": 24,
          "+12V_L": 15, "+5V": 5, "VSYS": 5, "+5V_H": 5, "+5V_L": 5, "+3V3": 3.3, "+3V3_H": 3.3, "+3V3_AUX": 3.3,
          "VREF_2V5": 2.5}
GROUNDS = {"GND", "GND_H", "GND_L", "0V_F", "CHASSIS", "CHASSIS_E"}
SI = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "μ": 1e-6, "m": 1e-3, "": 1.0, "k": 1e3, "K": 1e3, "M": 1e6}


def num(s):
    """'31.6kΩ', '100nF', '50V', '1kV', '±0.1%', '2.2uF' -> float (SI), or None."""
    if not s:
        return None
    m = re.match(r"^[±]?\s*([\d.]+)\s*([pnuµμmkKM]?)", s.strip().replace("Ω", "").replace("ohm", ""))
    return float(m.group(1)) * SI.get(m.group(2), 1.0) if m else None


def parse_r(text):
    m = re.match(r"^\s*([\d.]+)\s*([kKM]?)(?:R|Ω|ohm)?(?:\s|$)", text)
    if not m:
        return None, None
    tol = re.search(r"([\d.]+)\s*%", text)
    return float(m.group(1)) * SI[m.group(2)], (float(tol.group(1)) if tol else None)


def parse_c(text):
    m = re.match(r"^\s*([\d.]+)\s*([pnuµm])F", text)
    if not m:
        return None, None, None
    v = re.search(r"([\d.]+)\s*(k?)V\b", text)
    volts = float(v.group(1)) * (1000 if v.group(2) else 1) if v else None
    d = re.search(r"\b(C0G|NP0|X7R|X5R|X7S|X6S)\b", text)
    return float(m.group(1)) * SI[m.group(2)], volts, (d.group(1) if d else None)


def volts_across(part):
    def v(n):
        return 0.0 if n in GROUNDS else RAIL_V.get(n)
    nets = [n for n in part.pins.values() if n]
    if len(nets) != 2:
        return None
    a, b = v(nets[0]), v(nets[1])
    if a is not None and b is not None:
        return abs(a - b)
    return a if a is not None else b


def attrs(j, l):
    a = {x.get("attribute_name_en"): x.get("attribute_value_name") for x in (j.get("attributes") or [])}
    b = {x.get("paramNameEn"): x.get("paramValueEn") for x in (l.get("paramVOList") or [])}
    return a, b


# Alternatives read live from JLC's parts API on 2026-12-25 (see REPORT.md): same footprint and pinout.
ALTERNATIVES = {
    "C16360": "C2859595 TI SN74LVC1G02DBVT (the same device on a 250-piece reel; JLC stock 583). Then C232809 onsemi "
              "NC7SZ02M5X (1180) or C131307 Nexperia 74LVC1G02GV,125 (28). C7394016 UMW (40983) works but is a clone.",
    "C41407547": "No second listing at JLC. If it runs out: buy Pico 2 boards from a distributor and fit them by hand, "
                 "or consign them to JLC.",
    "C83451": "C354635 CENKER CKCS6045-33uH/M (29409; same ratings and the same JLC footprint) or C404504 TDK "
              "VLS6045EX-330M (7204; 1.5 A, 175 mOhm; same JLC footprint, TDK's land pattern not checked against our pads).",
}

# Lines the script cannot judge from attributes (the BOM text is a label, not a part number): read by hand on
# 2026-12-25 from the live JLC record. LCSC number -> what the record says.
HAND = {
    "C12624": "KT-0603G: green 0603 LED, 525 nm", "C2286": "KT-0603R: red 0603 LED", "C2287": "KT-0603Y: yellow 0603 LED",
    "C151135": "Littelfuse 0466001.NRHF: 1 A, 63 V, 1206 fast-acting fuse",
    "C441204": "KF2EDGR-5.08-2P: 2-way 5.08 mm right-angle socket, the part number design.py names",
    "C77838": "DS1037-25FNAKT74-0CC: 25-way female right-angle D-sub",
    "C441184": "KF2EDGR-3.81-4P: 4-way 3.81 mm right-angle socket, the part number design.py names",
    "C441185": "KF2EDGR-3.81-5P: 5-way 3.81 mm right-angle socket, the part number design.py names",
    "C492401": "PZ254V-11-02P: 1x2 pin header, 2.54 mm, straight",
    "C83451": "SWPA6045S330MT: 33 uH, 6 x 6 mm, 1.45 A / 1.65 A, 137 mOhm",
    "C318884": "TS-1187A-B-A-B: 5.1 x 5.1 mm SMD tactile switch",
}

PKG = [  # footprint regex -> acceptable JLC/LCSC package texts
    (r"^[RC]_0603|^LED_0603", r"^0603$"), (r"^[RC]_0805", r"^0805$"), (r"^[RC]_1206|^Fuse_1206", r"^1206$"),
    (r"^C_1210", r"^1210$"), (r"^D_SMA$", r"SMA|DO-214AC"), (r"^D_SMB$", r"SMB|DO-214AA"), (r"^D_SOD-123$", r"^SOD-123$"),
    (r"^SOT-23$", r"^SOT-23(-3L?)?$"), (r"^SOT-23-5$", r"^SOT-?23-5L?$|^SOT-25$|^SOT-753$|^TSOP-5$"),
    (r"^SOT-23-6$", r"^SOT-?23-6L?$|^SOT-26$|^TSOP-6$"), (r"^SOT-89-3$", r"^SOT-89(-3)?$"), (r"^SOT-223", r"^SOT-223"),
    (r"^SOIC-8_3.9x4.9mm", r"^SOIC-8$|^SOP-8$|^SOIC-8-150mil$"), (r"^SOIC-16W", r"SOIC-16.*(W|300)|SOP-16-300mil"),
    (r"^VSSOP-8_2.3x2mm_P0.5mm$", r"VSSOP-8|US-?8|VFSOP-8"), (r"^VSSOP-8_3x3mm_P0.65mm$", r"VSSOP-8|MSOP-8"),
    (r"^HSOP-8-1EP", r"SO-8-EP|HSOP-8|SOIC-8-EP|SOP-8-EP|ESOP-8|SO PowerPAD"), (r"^SO-4_4.4x3.6mm", r"SOP-4|SO-4"),
    (r"^SMDIP-8_W9.53mm$", r"SOP-8-2\.54mm|SMD-8|DIP-8-SMD|SMDIP-8"), (r"^CP_Elec_10x10$", r"10x10|D10xL10|^SMD"),
    (r"^L_Sunlord_SWPA6045S$", r"6x6|6\.0x6\.0|SMD"), (r"^PhoenixContact_MSTBA", r"5\.08"),
    (r"^PhoenixContact_MC_1,5", r"3\.81"), (r"^PinHeader_1x02_P2.54mm", r"2\.54"), (r"^SW_Push", r"5\.1x5\.1|SMD"),
    (r"^SIP-4", r"SIP"), (r"^DSUB-25", r".*"), (r"^RaspberryPi_Pico", r".*"),
]


def check(line, j, l):
    """Fresh value check from the live records. Returns (verdict, notes)."""
    notes = []
    fp, comment = line["Footprint"], line["Comment"]
    pkg_j = (j.get("componentSpecificationEn") or "").strip()
    pkg_l = (l.get("encapStandard") or "").strip()
    desc = j.get("describe") or ""
    for fre, pre in PKG:
        if re.search(fre, fp):
            if not (re.search(pre, pkg_j, re.I) or re.search(pre, pkg_l, re.I) or re.search(pre, desc, re.I)):
                notes.append(f"PACKAGE? JLC '{pkg_j}', LCSC '{pkg_l}' vs footprint {fp}")
            break
    else:
        notes.append(f"no package rule for {fp}")
    aj, al = attrs(j, l)
    refs = line["Designator"].split(",")
    parts = [PARTS[r] for r in refs if r in PARTS]
    missing = [r for r in refs if r not in PARTS]
    if missing:
        notes.append("not in design.py: " + ",".join(missing))
    vals = sorted({p.value for p in parts})
    if fp.startswith("R_"):
        for src, a in (("JLC", aj), ("LCSC", al)):
            got, gtol = num(a.get("Resistance")), num(a.get("Tolerance"))
            for v in vals + [comment]:
                r, tol = parse_r(v)
                if r is None:
                    notes.append(f"can't parse '{v}'")
                    continue
                if got is None:
                    notes.append(f"{src}: no resistance attribute")
                elif abs(got - r) > 1e-6 * max(r, 1):
                    notes.append(f"VALUE {src} {a.get('Resistance')} != {v}")
                if tol is not None and (gtol is None or gtol > tol + 1e-9):
                    notes.append(f"TOLERANCE {src} {a.get('Tolerance')} looser than {tol}%")
    elif fp.startswith(("C_", "CP_")):
        need_v = max([volts_across(p) or 5.0 for p in parts] or [5.0])
        for src, a in (("JLC", aj), ("LCSC", al)):
            got, vr = num(a.get("Capacitance")), num(a.get("Voltage Rating"))
            tc = (a.get("Temperature Coefficient") or "").upper()
            for v in vals + [comment]:
                c, volts, diel = parse_c(v)
                if c is None:
                    notes.append(f"can't parse '{v}'")
                    continue
                if got is None:
                    notes.append(f"{src}: no capacitance attribute")
                elif abs(got - c) > 1e-3 * c:
                    notes.append(f"VALUE {src} {a.get('Capacitance')} != {v}")
                if vr is not None and vr < max(volts or 0, need_v):
                    notes.append(f"VOLTAGE {src} {a.get('Voltage Rating')} below {max(volts or 0, need_v):g} V")
                if diel in ("C0G", "NP0") and tc and not re.search(r"C0G|NP0", tc):
                    notes.append(f"DIELECTRIC {src} {tc} is not C0G/NP0")
                if diel == "X7R" and tc and not re.search(r"X7R|X7S|X8R|C0G|NP0", tc):
                    notes.append(f"DIELECTRIC {src} {tc} is not X7R or better")
    else:
        # semiconductors, connectors, modules: the BOM text or design.py value should name the maker part
        mpn = (j.get("componentModelEn") or "") + " " + (l.get("productModel") or "")
        key = re.sub(r"[^A-Z0-9]", "", comment.upper().split("(")[0])
        m2 = re.sub(r"[^A-Z0-9]", "", mpn.upper())
        tokens = [t for t in re.findall(r"[A-Z0-9][A-Z0-9.\-]{3,}", comment.upper()) if re.search(r"\d", t)]
        hit = any(re.sub(r"[^A-Z0-9]", "", t) in m2 for t in tokens) or (key and key in m2)
        if not hit:
            notes.append("MPN not named by the BOM text: check by hand")
    seen = []
    for n in notes:
        if n not in seen:
            seen.append(n)
    bad = [n for n in seen if re.match(r"VALUE|TOLERANCE|VOLTAGE|DIELECTRIC|PACKAGE", n)]
    c = line["LCSC Part #"]
    if not bad and seen == ["MPN not named by the BOM text: check by hand"] and c in HAND:
        return "match (read by hand)", HAND[c]
    return ("MISMATCH" if bad else ("check by hand" if seen else "match")), "; ".join(seen)


def watch(stock, s17, s23, need5, lcsc_rec):
    """Not low by the rule, but falling fast or single-sourced: worth a look before a later order."""
    w = []
    if stock is None or not stock:
        return ""
    if s17 and stock < 0.6 * s17 and stock < 200 * need5:
        w.append("JLC stock is %d %% of the 2026-12-17 read" % round(100 * stock / s17))
    if s23 and stock < 0.7 * s23 and stock < 200 * need5:
        w.append("down %d %% since 2026-12-23" % round(100 * (1 - stock / s23)))
    if not lcsc_rec:
        w.append("LCSC no longer lists it")
    elif (lcsc_rec.get("stockNumber") or 0) < 100 and stock < 1000:
        w.append("LCSC has %s" % lcsc_rec.get("stockNumber"))
    return "; ".join(w)


def main():
    rows = list(csv.DictReader(open(SC / "kicad/out/jlc/scan-controller-bom.csv", newline="")))
    d17 = {}
    for ln in json.load(open(SC / "kicad/out/jlc_parts.json"))["lines"]:
        d17[ln["lcsc"]] = ln.get("stock")
    d23 = json.load(open(SC / "review/2026-12-23/bom/lcsc_jlc_parts_2026-12-23.json"))["parts"]
    old = {r["lcsc"] + "|" + r["designators"]: r for r in csv.DictReader(open(SC / "review/2026-12-23/bom/bom_verdicts.csv"))}
    per_code = {}
    for r in rows:
        per_code[r["LCSC Part #"]] = per_code.get(r["LCSC Part #"], 0) + len(r["Designator"].split(","))
    out, reads = [], []
    for i, r in enumerate(rows, start=2):
        c = r["LCSC Part #"]
        jw, lw = json.load(open(RAW / "jlc" / f"{c}.json")), json.load(open(RAW / "lcsc" / f"{c}.json"))
        j, l = jw.get("record") or {}, lw.get("record") or {}
        reads += [jw["read_utc"], lw["read_utc"]]
        pg = {}
        if (RAW / "page" / f"{c}.json").exists():
            pg = json.load(open(RAW / "page" / f"{c}.json"))
        qty_line, qty_code = len(r["Designator"].split(",")), per_code[c]
        loss, least = j.get("lossNumber") or 0, j.get("leastPatchNumber") or 0
        need5, need2 = max(5 * qty_code + loss, least), max(2 * qty_code + loss, least)
        stock = j.get("stockCount")
        low = []
        if stock is None:
            low.append("no JLC record")
        else:
            if stock == 0:
                low.append("stock 0")
            elif stock < need5:
                low.append("below the 5-board need")
            elif stock < 5 * need5:
                low.append("under 5x the 5-board need")
            if 0 < stock < 200:
                low.append("under 200")
        s23j = (d23.get(c, {}).get("jlc") or {}).get("stockCount")
        s23l = (d23.get(c, {}).get("lcsc") or {}).get("stockNumber")
        verdict, notes = check(r, j, l)
        o = old.get(c + "|" + r["Designator"], {})
        flags = []
        if str(j.get("isBuyComponent")) != "1":
            flags.append("JLC isBuyComponent=%s %s" % (j.get("isBuyComponent"), j.get("noBuyReason") or ""))
        if (l.get("productCycle") or "normal") != "normal":
            flags.append("LCSC cycle: %s" % l.get("productCycle"))
        if j.get("componentAlternativesCode"):
            flags.append("JLC names alternative %s" % j.get("componentAlternativesCode"))
        if pg.get("pcba_type") and pg["pcba_type"] != "Economic and Standard":
            flags.append(pg["pcba_type"])
        if pg.get("flags"):
            flags.append("page text: " + "/".join(pg["flags"]))
        if not l:
            flags.append("no LCSC record")
        out.append({
            "csv_line": i, "designators": r["Designator"], "qty_per_board": qty_line, "comment": r["Comment"],
            "footprint": r["Footprint"], "lcsc": c, "qty_per_board_this_lcsc": qty_code,
            "maker": j.get("componentBrandEn") or l.get("brandNameEn"), "mpn": j.get("componentModelEn") or l.get("productModel"),
            "mpn_lcsc": l.get("productModel"), "package_jlc": j.get("componentSpecificationEn"), "package_lcsc": l.get("encapStandard"),
            "jlc_type": {"base": "basic", "expand": "extended"}.get(j.get("componentLibraryType"), j.get("componentLibraryType")),
            "jlc_preferred": bool(j.get("preferredComponentFlag")),
            "stock_jlc_now": stock, "stock_lcsc_now": l.get("stockNumber"),
            "stock_jlc_2026-12-17": d17.get(c), "stock_jlc_2026-12-23": s23j, "stock_lcsc_2026-12-23": s23l,
            "jlc_minimum": least, "jlc_attrition": loss, "need_5_boards": need5, "need_2_boards": need2,
            "stock_over_need5": (round(stock / need5, 1) if stock is not None and need5 else None),
            "trend_vs_2026-12-17": (round(stock / d17[c], 2) if stock is not None and d17.get(c) else None),
            "low": "; ".join(low), "watch": watch(stock, d17.get(c), s23j, need5, l), "alternative": ALTERNATIVES.get(c, ""),
            "flags": "; ".join(flags),
            "assembly_type": pg.get("assembly_type", ""), "pcba_type": pg.get("pcba_type", ""),
            "lcsc_cycle": l.get("productCycle"), "value_check": verdict, "value_notes": notes,
            "dec23_verdict": o.get("verdict", ""), "jlc_page": "https://jlcpcb.com/partdetail/" + (j.get("urlSuffix") or ""),
            "datasheet": j.get("dataManualOfficialLink") or l.get("pdfUrl") or "",
            "jlc_attributes": "; ".join(f"{a.get('attribute_name_en')}={a.get('attribute_value_name')}" for a in (j.get("attributes") or [])),
        })
    with open(sys.argv[3], "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    meta = {"read_window_utc": [min(reads), max(reads)], "rows": len(out), "parts": sum(o["qty_per_board"] for o in out),
            "unique_lcsc": len(per_code)}
    if len(sys.argv) > 4:
        json.dump({"meta": meta, "rows": out}, open(sys.argv[4], "w"), indent=1, ensure_ascii=False)
    print(meta)
    for o in out:
        print(o["lcsc"].ljust(10), str(o["qty_per_board_this_lcsc"]).rjust(3), str(o["need_5_boards"]).rjust(4),
              str(o["stock_jlc_now"]).rjust(9), str(o["stock_lcsc_now"]).rjust(8), str(o["stock_jlc_2026-12-23"]).rjust(9),
              str(o["stock_jlc_2026-12-17"]).rjust(9), (o["jlc_type"] or "?").ljust(8), (o["mpn"] or "?")[:26].ljust(26),
              (o["package_jlc"] or "")[:14].ljust(14), o["value_check"].ljust(13), "|", o["low"], "|", o["flags"], "|", o["value_notes"][:90])


if __name__ == "__main__":
    main()
