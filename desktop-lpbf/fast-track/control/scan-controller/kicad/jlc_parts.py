#!/usr/bin/env python3
"""JLCPCB parts for the scan controller board (issue 551): BOM lines, an LCSC part for each, live stock and price.

    python3 jlc_parts.py              # 5 boards: writes out/jlc_parts.json and out/bom_priced.csv
    python3 jlc_parts.py --boards 10

Groups design.py's assembled parts (not DNP, not TP*/MH*) into BOM lines (same value + footprint + LCSC), gives every
line without an LCSC number one from PICKS below (picked on 2026-12-17 from JLC's live search: a JLC basic part when one
fits, else an in-stock extended part from a major maker), then reads each part live from JLC:

- JLC's parts API, the one https://jlcpcb.com/parts uses (no login): stock, price tiers, basic/extended, attrition
  (lossNumber) and minimum (leastPatchNumber), package and attributes;
- the part's page, https://jlcpcb.com/partdetail/<urlSuffix>: assembly type (SMT or wave/hand soldering), which PCBA
  service may place it ("Economic and Standard" or "Standard Only") and whether it needs X-ray inspection.

Each line is checked: the part exists, its package fits the footprint, its value, tolerance, voltage and dielectric
match the value text (and the rail it sits on), and JLC has the quantity in stock. A value added to design.py later
that PICKS doesn't know is searched live (resistors and capacitors only) and flagged for review.

Order quantity per line (estimate): max(5 boards x qty + JLC's attrition, JLC's minimum), priced at JLC's tier for that
quantity. JLC shows the exact attrition only at BOM matching, after an upload.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design  # noqa: E402

API = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
PART_PAGE = "https://jlcpcb.com/partdetail/"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
KICAD_FP = Path("/usr/share/kicad/footprints")

# ---------------------------------------------------------------------------------------------------------------------
# Picks for lines that design.py leaves without an LCSC number: (value, footprint name) -> (lcsc, why)
# ---------------------------------------------------------------------------------------------------------------------
PICKS = {
    # resistors, 0603 thick film 1% (UNI-ROYAL 0603WAF... are JLC basic parts)
    ("10k", "R_0603_1608Metric"): ("C25804", "basic"),
    ("10k 1%", "R_0603_1608Metric"): ("C25804", "basic"),
    ("100k", "R_0603_1608Metric"): ("C25803", "basic"),
    ("100k 1%", "R_0603_1608Metric"): ("C25803", "basic"),
    ("1k", "R_0603_1608Metric"): ("C21190", "basic"),
    ("2.2k", "R_0603_1608Metric"): ("C4190", "basic"),
    ("4.7k", "R_0603_1608Metric"): ("C23162", "basic"),
    ("680R", "R_0603_1608Metric"): ("C23228", "basic"),
    ("49.9k 1%", "R_0603_1608Metric"): ("C23184", "basic"),
    ("150R", "R_0603_1608Metric"): ("C22808", "basic"),
    ("120R", "R_0603_1608Metric"): ("C22787", "basic"),
    ("100R", "R_0603_1608Metric"): ("C22775", "basic"),
    ("47R", "R_0603_1608Metric"): ("C23182", "basic"),
    ("49.9R", "R_0603_1608Metric"): ("C23185", "basic"),
    ("31.6k 1%", "R_0603_1608Metric"): ("C25967", "no basic 31.6k; UNI-ROYAL 0603WAF3162T5E"),
    ("13.7k 1%", "R_0603_1608Metric"): ("C2930064", "no basic 13.7k; highest-stock 1% 0603"),
    ("30.1k 1%", "R_0603_1608Metric"): ("C137745", "no basic 30.1k; YAGEO RC0603FR-0730K1L"),
    ("249k 1%", "R_0603_1608Metric"): ("C2933177", "no basic 249k; highest-stock 1% 0603"),
    # 0.1 %: one series (YAGEO RT0603BRD, thin film, 25 ppm/K) for the DAC buffer's three, so they track
    ("1.00k 0.1%", "R_0603_1608Metric"): ("C110776", "YAGEO RT0603BRD071KL, 0.1% 25 ppm/K thin film"),
    ("30.1k 0.1%", "R_0603_1608Metric"): ("C705764", "YAGEO RT0603BRD0730K1L, 0.1% 25 ppm/K thin film"),
    ("10.0k 0.1%", "R_0603_1608Metric"): ("C95204", "YAGEO RT0603BRD0710KL, 0.1% 25 ppm/K thin film"),
    # resistors, 0805 and 1206
    ("0R", "R_0805_2012Metric"): ("C17477", "basic"),
    ("1M", "R_0805_2012Metric"): ("C17514", "basic"),
    ("4.7k", "R_1206_3216Metric"): ("C17936", "basic"),
    ("470R", "R_1206_3216Metric"): ("C114945", "no basic 470R 1206; YAGEO RC1206FR-07470RL"),
    # capacitors
    ("100nF", "C_0603_1608Metric"): ("C14663", "basic, 50 V X7R"),
    ("100nF X7R", "C_0603_1608Metric"): ("C14663", "basic, 50 V X7R"),
    ("2.2nF", "C_0603_1608Metric"): ("C1604", "basic, 50 V X7R"),
    ("3.3nF", "C_0603_1608Metric"): ("C1613", "basic, 50 V X7R"),
    ("22pF C0G", "C_0603_1608Metric"): ("C1653", "basic, 50 V C0G"),
    ("1nF C0G", "C_0603_1608Metric"): ("C106246", "no basic C0G 1nF (C1588 is X7R); YAGEO CC0603JRNPO9BN102, 50 V NP0"),
    ("10uF", "C_0805_2012Metric"): ("C15850", "basic, 25 V X5R"),
    ("10uF 25V", "C_0805_2012Metric"): ("C15850", "basic, 25 V X5R"),
    ("1uF", "C_0805_2012Metric"): ("C28323", "basic, 50 V X7R (C35 sits on +12V_L)"),
    ("1uF 25V", "C_0805_2012Metric"): ("C28323", "basic, 50 V X7R"),
    ("22uF", "C_1206_3216Metric"): ("C12891", "basic, 25 V X5R"),
    ("1uF 50V X7R", "C_1206_3216Metric"): ("C1848", "basic, 50 V X7R"),
    ("3.3uF 50V X7R", "C_1206_3216Metric"): ("C342695", "no basic; TDK C3216X7R1H335KT000E, 50 V X7R"),
    # logic: TI originals (they're in the gate-permit chain), clones noted as fallbacks
    ("74LVC1G02", "SOT-23-5"): ("C16360", "TI SN74LVC1G02DBVR; fallback UMW C7394016 if TI stock runs out"),
    ("74LVC3G14", "VSSOP-8_2.3x2mm_P0.5mm"): ("C98856", "TI SN74LVC3G14DCUR (DCU = VSSOP-8 2.3 x 2 mm, 0.5 mm)"),
    ("74LVC1G11", "SOT-23-6"): ("C22046", "TI SN74LVC1G11DBVR"),
    ("74LVC1G175", "SOT-23-6"): ("C128412", "TI SN74LVC1G175DBVR"),
}
# by footprint alone (the value is a label): straight 1x2 male header, 2.54 mm
PICKS_BY_FOOTPRINT = {
    "PinHeader_1x02_P2.54mm_Vertical": ("C492401", "XFCN PZ254V-11-02P, 1x2 male, 2.54 mm, straight"),
}

# footprint name -> regexes, any of which must match JLC's package text (or its description)
PACKAGE_RULES = [
    (r"^R_0603|^C_0603|^LED_0603", [r"^0603$"]),
    (r"^R_0805|^C_0805", [r"^0805$"]),
    (r"^R_1206|^C_1206|^Fuse_1206", [r"^1206$"]),
    (r"^C_1210", [r"^1210$"]),
    (r"^D_SMA$", [r"\bSMA\b", r"DO-214AC"]),
    (r"^D_SMB$", [r"\bSMB\b", r"DO-214AA"]),
    (r"^D_SOD-123$", [r"^SOD-123$"]),
    (r"^SOT-23$", [r"^SOT-23(-3)?$", r"^SOT-23-3L$"]),
    (r"^SOT-23-5$", [r"^SOT-?23-5L?$", r"^SOT-25$", r"^SOT-753$", r"^TSOP-5$"]),
    (r"^SOT-23-6$", [r"^SOT-?23-6L?$", r"^SOT-26$", r"^TSOP-6$"]),
    (r"^SOT-89-3$", [r"^SOT-89(-3)?$"]),
    (r"^SOT-223", [r"^SOT-223"]),
    (r"^SOIC-8_3.9x4.9mm", [r"^SOIC-8$", r"^SOP-8$", r"^SOIC-8-150mil$"]),
    (r"^SOIC-16W", [r"^SOIC-16-?WB?$", r"^SOIC-16W", r"^SOP-16-300mil$", r"^SOIC-16-300mil$"]),
    (r"^VSSOP-8_2.3x2mm_P0.5mm$", [r"^VSSOP-8(-0\.5mm)?$", r"^US-?8$", r"^VFSOP-8-2\.3mm$"]),
    (r"^VSSOP-8_3x3mm_P0.65mm$", [r"^VSSOP-8-0\.65mm$", r"^MSOP-8$", r"^VSSOP-8-3x3"]),
    (r"^HSOP-8-1EP", [r"^SO-8-EP$", r"^HSOP-8", r"^SOIC-8-EP", r"^SOP-8-EP", r"^ESOP-8"]),
    (r"^SO-4_4.4x3.6mm_P2.54mm$", [r"^SOP-4(-2\.54mm)?$", r"^SO-4"]),
    (r"^SMDIP-8_W9.53mm$", [r"^SOP-8-2\.54mm$", r"^SMD-8", r"^DIP-8-SMD", r"^SMDIP-8"]),
    (r"^CP_Elec_10x10$", [r"10x10", r"D10xL10", r"^SMD$"]),
    (r"^L_Sunlord_SWPA6045S$", [r"6x6", r"6\.0x6\.0"]),
    (r"^PhoenixContact_MSTBA_2,5_2-G-5,08", [r"P=5\.08mm"]),
    (r"^PhoenixContact_MC_1,5_\d-G-3.81", [r"P=3\.81mm"]),
    (r"^PinHeader_1x02_P2.54mm", [r"P=2\.54mm"]),
    (r"^SW_Push_1P1T_XKB_TS-1187A$", [r"5\.1x5\.1"]),
    (r"^SIP-4_B05xxS-1WR3$", [r"^SIP"]),
    (r"^DSUB-25", [r".*"]),               # JLC lists D-subs as "Push-Pull"; checked against the datasheet by hand
    (r"^RaspberryPi_Pico_SMD$", [r".*"]),  # a module: JLC lists no package
]

# working voltage of each power net, for the capacitor rating check (other nets: their own rail, taken as 5 V)
RAIL_V = {"+24V_IN": 24, "+24V_F": 24, "+24V": 24, "BUCK_SW": 24, "BUCK_BST": 30, "BUCK_EN": 24, "BUCK_RON": 24,
          "+12V_L": 15, "+5V": 5, "VSYS": 5, "+5V_H": 5, "+5V_L": 5, "+3V3": 3.3, "+3V3_H": 3.3, "+3V3_AUX": 3.3,
          "VREF_2V5": 2.5}
GROUNDS = {"GND", "GND_H", "GND_L", "0V_F", "CHASSIS", "CHASSIS_E"}


def now_utc():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _post(body, tries=3):
    for k in range(tries):
        try:
            req = urllib.request.Request(API, data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "User-Agent": UA})
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception:  # noqa: BLE001  (network hiccup: retry)
            if k == tries - 1:
                raise
            time.sleep(2 + 3 * k)


def search(keyword, n=50, **extra):
    body = {"keyword": keyword, "currentPage": 1, "pageSize": n}
    body.update(extra)
    d = _post(body)
    return ((d.get("data") or {}).get("componentPageInfo") or {}).get("list") or []


def fetch(lcsc):
    """The API record for one LCSC number (exact match), or None."""
    for r in search(lcsc, 10):
        if r.get("componentCode") == lcsc:
            return r
    return None


def page_info(url_suffix):
    """Assembly type, PCBA service and X-ray flag from the part's page on jlcpcb.com."""
    url = PART_PAGE + url_suffix
    out = {"part_page": url}
    t = None
    for k in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            t = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
            break
        except Exception as e:  # noqa: BLE001  (429 Too Many Requests: back off and retry)
            out["page_error"] = str(e)[:120]
            time.sleep(4 * (k + 1))
    if t is None:
        return out
    out.pop("page_error", None)
    txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", txt)))
    m = re.search(r"Assembly Type (SMT Assembly|Wave Soldering|Hand Soldering|Manual Soldering|THT Assembly|"
                  r"[A-Z][A-Za-z ]{2,30}?) PCBA Type (Economic and Standard|Standard Only|Economic Only)"
                  r"( X-ray Inspection Required)?", txt)
    if m:
        out.update(assembly_type=m.group(1), pcba_type=m.group(2), xray_required=bool(m.group(3)))
    mode = re.findall(r'assemblyMode\\?":\\?"(\w+)', t)
    if mode:
        out["assembly_mode"] = mode[0]
    return out


# ---------------------------------------------------------------------------------------------------------------------
# value parsing and checks
# ---------------------------------------------------------------------------------------------------------------------
SI = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "m": 1e-3, "": 1.0, "k": 1e3, "K": 1e3, "M": 1e6}


def parse_r(text):
    """'31.6k 1%' -> (31600.0, 1.0); '49.9R' -> (49.9, None); '0R' -> (0.0, None)."""
    m = re.match(r"^\s*([\d.]+)\s*([kKM]?)(?:R|Ω|ohm)?(?:\s|$)", text)
    if not m:
        return None, None
    tol = re.search(r"([\d.]+)\s*%", text)
    return float(m.group(1)) * SI[m.group(2)], (float(tol.group(1)) if tol else None)


def parse_c(text):
    """'2.2uF 100V' -> (2.2e-6, 100.0, None); '1nF C0G' -> (1e-9, None, 'C0G')."""
    m = re.match(r"^\s*([\d.]+)\s*([pnuµm])F", text)
    if not m:
        return None, None, None
    v = re.search(r"([\d.]+)\s*(k?)V\b", text)
    volts = float(v.group(1)) * (1000 if v.group(2) else 1) if v else None
    diel = re.search(r"\b(C0G|NP0|X7R|X5R|X7S|X6S)\b", text)
    return float(m.group(1)) * SI[m.group(2)], volts, (diel.group(1) if diel else None)


def parse_attr_value(s):
    """JLC attribute text ('31.6kΩ', '100nF', '50V', '1kV', '±0.1%') -> float."""
    if not s:
        return None
    m = re.match(r"^[±]?\s*([\d.]+)\s*([pnuµmkKM]?)", s.replace("Ω", "").replace("F", "").replace("V", ""))
    if not m:
        return None
    return float(m.group(1)) * SI.get(m.group(2), 1.0)


def attrs_of(rec):
    return {a.get("attribute_name_en"): a.get("attribute_value_name") for a in (rec.get("attributes") or [])}


def rail_voltage(part):
    """Working voltage across a 2-pin part: |V1 - V2| when both nets are known (grounds 0 V), else the known one,
    else 5 V (logic). C6, between BUCK_BST and BUCK_SW, sees ~6 V, not 30 V."""
    def v(n):
        return 0.0 if n in GROUNDS else RAIL_V.get(n)
    nets = [n for n in part.pins.values() if n]
    if len(nets) != 2:
        return max([RAIL_V.get(n, 0) for n in nets] or [0])
    v1, v2 = v(nets[0]), v(nets[1])
    if v1 is not None and v2 is not None:
        return abs(v1 - v2)
    return v1 if v1 is not None else v2 if v2 is not None else 5.0


def check_part(line, rec):
    """List of (severity, text) for one line against its JLC record."""
    issues = []
    fp = line["footprint_name"]
    pkg = (rec.get("componentSpecificationEn") or "").strip()
    desc = rec.get("describe") or ""
    for fre, pres in PACKAGE_RULES:
        if re.search(fre, fp):
            if not any(re.search(p, pkg, re.I) or re.search(p, desc, re.I) for p in pres):
                issues.append(("error", f"package '{pkg}' doesn't fit footprint {fp}"))
            break
    else:
        issues.append(("warn", f"no package rule for {fp}; check by hand"))
    a = attrs_of(rec)
    sym = line["symbol"]
    if sym == "Device:R":
        r, tol = parse_r(line["value"])
        got = parse_attr_value(a.get("Resistance"))
        if r is not None and got is not None and abs(got - r) > 1e-6 * max(r, 1):
            issues.append(("error", f"resistance {a.get('Resistance')} != {line['value']}"))
        gtol = parse_attr_value(a.get("Tolerance"))
        if tol is not None and (gtol is None or gtol > tol + 1e-9):
            issues.append(("error", f"tolerance {a.get('Tolerance')} looser than {tol}%"))
    elif sym in ("Device:C", "Device:C_Polarized"):
        c, volts, diel = parse_c(line["value"])
        got = parse_attr_value(a.get("Capacitance"))
        if c is not None and got is not None and abs(got - c) > 1e-3 * c:
            issues.append(("error", f"capacitance {a.get('Capacitance')} != {line['value']}"))
        vr = parse_attr_value(a.get("Voltage Rating"))
        need = max([volts or 0] + [rail_voltage(p) for p in line["parts"]])
        if vr is not None:
            if vr < need:
                issues.append(("error", f"rated {a.get('Voltage Rating')}, below {need:g} V"))
            elif volts is None and vr < 2 * need and sym == "Device:C":
                issues.append(("note", f"rated {a.get('Voltage Rating')} on a {need:g} V rail (< 2x; DC-bias loss)"))
        tc = (a.get("Temperature Coefficient") or "").upper()
        if diel in ("C0G", "NP0") and not re.search(r"C0G|NP0", tc):
            issues.append(("error", f"dielectric {tc or '?'} is not C0G/NP0"))
        if diel == "X7R" and not re.search(r"X7R|X7S|X8R|C0G|NP0", tc):
            issues.append(("error", f"dielectric {tc or '?'} is not X7R or better"))
    return issues


# ---------------------------------------------------------------------------------------------------------------------
# BOM lines, pads (solder joints), quantities
# ---------------------------------------------------------------------------------------------------------------------
_pad_cache: dict = {}


def pads_of(footprint):
    """Soldered pads of a footprint ('Lib:Name'): numbered smd/thru_hole pads, from KiCad 9's library or ./lib."""
    if footprint in _pad_cache:
        return _pad_cache[footprint]
    lib, name = footprint.split(":", 1)
    path = (HERE / "lib" / f"{lib}.pretty" / f"{name}.kicad_mod") if lib == "scan_controller" else \
        (KICAD_FP / f"{lib}.pretty" / f"{name}.kicad_mod")
    smd = tht = 0
    if path.exists():
        for m in re.finditer(r'\(pad\s+"([^"]*)"\s+(smd|thru_hole|np_thru_hole|connect)', path.read_text()):
            if m.group(1) == "" or m.group(2) in ("np_thru_hole", "connect"):
                continue
            if m.group(2) == "smd":
                smd += 1
            else:
                tht += 1
    _pad_cache[footprint] = {"smd": smd, "tht": tht, "found": path.exists()}
    return _pad_cache[footprint]


def bom_lines():
    lines, skipped = {}, []
    for p in design.PARTS:
        if p.ref.startswith(("TP", "MH")):
            skipped.append((p.ref, "test point / mounting hole: no part"))
            continue
        if p.dnp:
            skipped.append((p.ref, "DNP"))
            continue
        key = (p.value, p.footprint, p.lcsc)
        lines.setdefault(key, []).append(p)
    out = []
    for (value, fp, lcsc), parts in lines.items():
        out.append(dict(value=value, footprint=fp, footprint_name=fp.split(":", 1)[1], lcsc_given=lcsc,
                        mpn_given=parts[0].mpn, symbol=parts[0].symbol, parts=parts,
                        refs=[p.ref for p in parts], qty=len(parts)))
    return out, skipped


def auto_pick(line):
    """Live search for a passive that design.py and PICKS don't cover (flagged for review)."""
    fpn = line["footprint_name"]
    size = re.search(r"_(0402|0603|0805|1206|1210)_", fpn)
    if not size or line["symbol"] not in ("Device:R", "Device:C"):
        return None, "no pick: add it to PICKS"
    size = size.group(1)
    if line["symbol"] == "Device:R":
        r, _ = parse_r(line["value"])
        if r is None:
            return None, "can't parse the value"
        kw = (f"{r / 1e6:g}MΩ" if r >= 1e6 else f"{r / 1e3:g}kΩ" if r >= 1e3 else f"{r:g}Ω") + f" {size}"
    else:
        c, _, _ = parse_c(line["value"])
        if c is None:
            return None, "can't parse the value"
        kw = (f"{c * 1e6:g}uF" if c >= 1e-6 else f"{c * 1e9:g}nF" if c >= 1e-9 else f"{c * 1e12:g}pF") + f" {size}"
    for lib in ("base", None):
        extra = {"componentLibraryType": lib} if lib else {}
        rows = [r for r in search(kw, 50, **extra) if (r.get("componentSpecificationEn") or "") == size]
        good = [r for r in rows if not [i for i in check_part(line, r) if i[0] == "error"]
                and (r.get("stockCount") or 0) >= 100]
        good.sort(key=lambda r: (r.get("componentLibraryType") != "base", -(r.get("stockCount") or 0)))
        if good:
            return good[0]["componentCode"], f"auto-picked by live search '{kw}' ({lib or 'any'}); review"
    return None, f"no in-stock match for '{kw}'"


def tier_price(rec, qty):
    tiers = sorted(rec.get("componentPrices") or [], key=lambda t: t["startNumber"])
    price = None
    for t in tiers:
        if qty >= t["startNumber"]:
            price = t["productPrice"]
    return price if price is not None else (tiers[0]["productPrice"] if tiers else None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--boards", type=int, default=5)
    ap.add_argument("--out", default=str(HERE / "out"))
    args = ap.parse_args(argv)
    boards = args.boards
    lines, skipped = bom_lines()
    read_start = now_utc()

    for ln in lines:
        if ln["lcsc_given"]:
            ln["lcsc"], ln["pick_source"], ln["pick_note"] = ln["lcsc_given"], "design.py", ""
        elif (ln["value"], ln["footprint_name"]) in PICKS:
            ln["lcsc"], ln["pick_note"] = PICKS[(ln["value"], ln["footprint_name"])]
            ln["pick_source"] = "jlc_parts.py PICKS"
        elif ln["footprint_name"] in PICKS_BY_FOOTPRINT:
            ln["lcsc"], ln["pick_note"] = PICKS_BY_FOOTPRINT[ln["footprint_name"]]
            ln["pick_source"] = "jlc_parts.py PICKS_BY_FOOTPRINT"
        else:
            ln["lcsc"], ln["pick_note"] = auto_pick(ln)
            ln["pick_source"] = "live search" if ln["lcsc"] else "unresolved"

    codes = sorted({ln["lcsc"] for ln in lines if ln["lcsc"]})
    with cf.ThreadPoolExecutor(4) as ex:
        recs = dict(zip(codes, ex.map(fetch, codes)))
    suffixes = {c: r.get("urlSuffix") for c, r in recs.items() if r and r.get("urlSuffix")}
    with cf.ThreadPoolExecutor(2) as ex:   # the part pages rate-limit (HTTP 429) above a few requests at once
        pages = dict(zip(suffixes, ex.map(page_info, suffixes.values())))
    read_end = now_utc()

    # total use of each LCSC across lines (attrition and minimum apply per part number, not per line)
    use = {}
    for ln in lines:
        if ln["lcsc"]:
            use[ln["lcsc"]] = use.get(ln["lcsc"], 0) + ln["qty"]

    flags, rows, by_ref = [], [], {}
    for i, ln in enumerate(lines, start=1):
        rec = recs.get(ln["lcsc"]) if ln["lcsc"] else None
        pads = pads_of(ln["footprint"])
        item = dict(line=i, refs=ln["refs"], qty_per_board=ln["qty"], value=ln["value"], footprint=ln["footprint"],
                    lcsc=ln["lcsc"], pick_source=ln["pick_source"], pick_note=ln["pick_note"],
                    pads_per_part=pads, issues=[])
        if not ln["lcsc"]:
            item["issues"].append(("error", ln["pick_note"]))
        elif rec is None:
            item["issues"].append(("error", f"{ln['lcsc']} not found in JLC's library"))
        else:
            a = attrs_of(rec)
            pg = pages.get(ln["lcsc"], {})
            n_total = use[ln["lcsc"]] * boards
            loss, least = rec.get("lossNumber") or 0, rec.get("leastPatchNumber") or 0
            order_qty = max(n_total + loss, least, rec.get("minPurchaseNum") or 1)
            # this line's share of the part number's order (lines that share an LCSC split it by quantity)
            share = ln["qty"] * boards / n_total
            unit = tier_price(rec, order_qty)
            lib = rec.get("componentLibraryType")
            item.update(
                mpn=rec.get("componentModelEn"), manufacturer=rec.get("componentBrandEn"),
                description=(rec.get("describe") or "").strip(), package=rec.get("componentSpecificationEn"),
                category=rec.get("componentTypeEn"),
                attributes=a,
                library_type=lib, basic_or_extended=("basic" if lib == "base" else
                                                     "preferred extended" if rec.get("preferredComponentFlag")
                                                     else "extended"),
                stock=rec.get("stockCount"), jlc_attrition=loss, jlc_minimum=least,
                qty_for_boards=ln["qty"] * boards, order_qty_part_number=order_qty,
                order_qty_line=round(order_qty * share, 2),
                unit_usd=unit, line_usd=round(unit * order_qty * share, 4) if unit is not None else None,
                price_tiers=[(t["startNumber"], t["productPrice"]) for t in
                             sorted(rec.get("componentPrices") or [], key=lambda t: t["startNumber"])],
                assembly_type=pg.get("assembly_type"), pcba_type=pg.get("pcba_type"),
                xray_required=pg.get("xray_required"), assembly_mode=pg.get("assembly_mode"),
                part_page=pg.get("part_page"), lcsc_page=rec.get("lcscGoodsUrl"),
                datasheet=rec.get("dataManualUrl"),
            )
            item["issues"] += check_part(ln, rec)
            if ln["mpn_given"] and ln["lcsc_given"]:
                g = re.sub(r"[^A-Z0-9]", "", ln["mpn_given"].upper())
                h = re.sub(r"[^A-Z0-9]", "", (rec.get("componentModelEn") or "").upper())
                if g and h and not (g in h or h in g) and "PICO" not in g:
                    item["issues"].append(("warn", f"design.py mpn {ln['mpn_given']} != JLC's {rec.get('componentModelEn')}"))
            stock = rec.get("stockCount") or 0
            if stock < order_qty:
                item["issues"].append(("error", f"stock {stock} < {order_qty} needed: out of stock for this order"))
            elif stock < 10 * order_qty:
                item["issues"].append(("warn", f"low stock: {stock} for {order_qty} needed"))
            if pg.get("pcba_type") == "Standard Only":
                item["issues"].append(("note", "JLC places it on Standard PCBA only"))
            if pg.get("xray_required"):
                item["issues"].append(("note", "JLC requires X-ray inspection (fee per part)"))
            if "page_error" in pg:
                item["issues"].append(("warn", f"part page not read: {pg['page_error']}"))
        item["issues"] = [dict(severity=s, text=t) for s, t in item["issues"]]
        for iss in item["issues"]:
            flags.append(dict(line=i, refs=ln["refs"], lcsc=ln["lcsc"], **iss))
        rows.append(item)
        for r in ln["refs"]:
            by_ref[r] = dict(line=i, lcsc=ln["lcsc"], mpn=item.get("mpn"), value=ln["value"],
                             basic_or_extended=item.get("basic_or_extended"))
    for r, why in skipped:
        by_ref[r] = dict(line=None, lcsc=None, not_assembled=why)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    meta = dict(
        what="JLCPCB parts for the scan controller board (issue 551), read live",
        boards=boards, read_utc=read_end, read_window_utc=[read_start, read_end],
        api=API, api_body='{"keyword": <LCSC>, "currentPage": 1, "pageSize": 10}', part_pages=PART_PAGE + "<urlSuffix>",
        order_qty_rule="per LCSC number: max(boards x qty + JLC attrition (lossNumber), JLC minimum (leastPatchNumber));"
                       " estimate: JLC shows the exact attrition at BOM matching",
        unit_price_rule="JLC's price tier (componentPrices) at that order quantity, USD",
        n_lines=len(rows), n_parts_per_board=sum(r["qty_per_board"] for r in rows),
        n_unique_lcsc=len(codes),
        n_extended_unique=len({r["lcsc"] for r in rows if r.get("library_type") == "expand"
                               and r.get("basic_or_extended") != "preferred extended"}),
        n_basic_unique=len({r["lcsc"] for r in rows if r.get("library_type") == "base"}),
        parts_usd_for_boards=round(sum(r.get("line_usd") or 0 for r in rows), 2),
        not_assembled=[dict(ref=r, why=w) for r, w in skipped],
        errors=[f for f in flags if f["severity"] == "error"],
    )
    (out / "jlc_parts.json").write_text(json.dumps(dict(meta=meta, refs=by_ref, lines=rows, flags=flags),
                                                   indent=1, ensure_ascii=False) + "\n")
    cols = ["refs", "qty_per_board", "value", "footprint", "lcsc", "mpn", "basic_or_extended", "stock", "unit_usd",
            f"line_usd_for_{boards}_boards", "source_url", "read_utc",
            "order_qty", "manufacturer", "package", "assembly_type", "pcba_type", "xray_required", "pick", "flags"]
    with open(out / "bom_priced.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([" ".join(r["refs"]), r["qty_per_board"], r["value"], r["footprint"], r["lcsc"] or "",
                        r.get("mpn", ""), r.get("basic_or_extended", ""), r.get("stock", ""),
                        "" if r.get("unit_usd") is None else f"{r['unit_usd']:.4f}",
                        "" if r.get("line_usd") is None else f"{r['line_usd']:.2f}",
                        r.get("part_page") or "", read_end,
                        r.get("order_qty_line", ""), r.get("manufacturer", ""), r.get("package", ""),
                        r.get("assembly_type", ""), r.get("pcba_type", ""), r.get("xray_required", ""),
                        f"{r['pick_source']}: {r['pick_note']}".strip(": "),
                        "; ".join(f"{i['severity']}: {i['text']}" for i in r["issues"])])
    print(f"{len(rows)} lines, {meta['n_parts_per_board']} parts/board, {len(codes)} LCSC numbers "
          f"({meta['n_basic_unique']} basic, {meta['n_extended_unique']} extended); parts for {boards} boards "
          f"${meta['parts_usd_for_boards']:.2f}")
    for f in flags:
        if f["severity"] in ("error", "warn"):
            print(f"  {f['severity']:5} line {f['line']:>2} {f['lcsc'] or '-':>9} {' '.join(f['refs'])[:28]:28} {f['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
