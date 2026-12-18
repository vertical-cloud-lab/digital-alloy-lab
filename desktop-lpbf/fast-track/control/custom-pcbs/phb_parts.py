"""The piston and hopper board's parts (issue 552): live Digi-Key and JLCPCB reads, and the JLC estimate.

    python phb_parts.py --live     # read Digi-Key (Product Information v4) and JLCPCB's parts library now
    python phb_parts.py --update   # read only parts not in out/phb-parts-live.csv yet (JLC; Digi-Key too with --dk)
    python phb_parts.py            # rebuild the tables from out/phb-parts-live.csv without reading anything

Writes out/phb-parts-live.csv (one row per part with both reads and the UTC time of each) and out/jlc-estimate.md,
and rewrites the phb-parts and phb-estimate blocks in README.md.
Digi-Key needs DIGIKEY_CLIENT_ID / DIGIKEY_CLIENT_SECRET in the environment; they are never printed. A stray byte-order
mark at the start of either (U+FEFF, which the repo's secrets had on 2026-12-17) is stripped. JLCPCB's parts search
needs no login. Both are read-only: nothing is added to a cart or ordered.
"""
from __future__ import annotations

import csv
import json
import os
import pathlib
import sys
import time
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
LIVE = OUT / "phb-parts-live.csv"

# ref, function, MPN (as ordered), qty a board, where it goes (jlc: JLC places it; hand: BYU solders it; off: bought
# loose, not on the board), and a note. The board-level choices are in README.md, "The piston and hopper board".
PARTS = [
    # the logic domain: the Pico 2 and everything on the Pi's ground (through USB)
    ("U1", "Raspberry Pi Pico 2 (RP2350), socketed: a field-replaceable module, as issue 551's board", "SC1631", 1, "off",
     "bought from Digi-Key: JLC has none; plugs into J1/J2"),
    ("J1,J2", "1 x 20 female headers, 2.54 mm, for the Pico 2", "PZ254-1-20-Z-8.5", 2, "hand",
     "through-hole: soldered at BYU"),
    ("U2", "quad buffer, 3-state, 5 V CMOS: PUL, DIR and ENA into the CL42T's 5 V opto inputs, single-ended; one spare",
     "SN74ACT126BQAR", 1, "jlc", "3.7 V at 24 mA, at least, where the CL42T wants 3.5-5 V at 7-16 mA; the optos are the "
     "isolation; outputs off (high-Z) until OUT_EN; 1 kOhm in series from the Pico"),
    ("U3", "quad buffer, TTL in, 5 V out: the AS5311's CSn and CLK", "SN74AHCT126PWR", 1, "jlc",
     "inputs take up to 7 V with no clamp to VCC, so a Pico on USB alone doesn't feed the unpowered 5 V"),
    ("U4,U5", "dual Schmitt buffer, 3.3 V, 5 V-tolerant in: the AS5311's DO, the CL42T's ALM and BRK", "SN74LVC2G17DBVR",
     2, "jlc", ""),
    ("U10", "supervisor with a 1.6 s watchdog: resets the Pico if the firmware stops kicking it", "TPS3823-33DBVR", 1,
     "jlc", "the reset holds every output off through the pull-downs; WDI has 1 kOhm to ground (TI 7.3.4), so a pin "
     "left floating can't switch the watchdog off"),
    # the isolation barrier: every part that crosses it
    ("U11", "isolated DC-DC, regulated, 9-36 V in, 5 V 1.2 A out: the logic domain's power, from 24 V CTRL",
     "URB2405S-6WR3", 1, "hand", "through-hole SIP-8, soldered at BYU; regulated, where the first draft's B2405S "
     "wasn't and the 24 V supply can be set to 28 V; 100 uF across its input (C27)"),
    ("U6,U7", "dual isolated 24 V digital input (IEC 61131-2): home, two over-travel, one spare", "ISO1212DBQR", 2, "jlc",
     "field side powered by the input itself"),
    ("U9", "4-channel digital isolator, 3 forward and 1 back: the H-bridge's IN1, IN2, nSLEEP and nFAULT",
     "CA-IS3741HW", 1, "jlc", "fail-safe high (as TI's ISO7741, pin-compatible): with the logic side unpowered both "
     "inputs are high, which brakes; the same part as issue 551's board"),
    ("U12,U13,U15", "Hall current sensor, +/-5 A, 400 mV/A, isolated: the vibrator's current, the CL42T's 48 V feed "
     "(the piston's stroke current) and the recoater's 48 V feed (the X-LSM150A has no encoder)",
     "ACS724LLCTR-05AB-T", 3, "jlc", "currents without a ground across the barrier; ratiometric to the regulated 5 V; "
     "the firmware zeroes each one before every stroke"),
    # the 12 V domain (DDR-30G-12): the hopper's vibration motor
    ("U8", "brushed-DC H-bridge, 37 V, 3.5 A: the hopper's vibration motor (and the M3s shutter's solenoid)",
     "DRV8876PWPR", 1, "jlc", "PWM mode; brake = both low-side on, as the relay's NC contact; IPROPI sets its own limit"),
    ("U14", "LDO 3.3 V from 12 V: the isolator's field side and the H-bridge's logic", "HT7533-1", 1, "jlc", ""),
    # protection on each field input
    ("D1", "Schottky, 3 A: 24 V reverse-polarity protection", "SS34", 1, "jlc", "JLC basic part"),
    ("D2", "Schottky: the isolated 5 V into the Pico's VSYS beside USB", "B5819W SL", 1, "jlc", "JLC basic part"),
    ("D3", "TVS 33 V: 24 V input", "SMBJ33A", 1, "jlc", ""),
    ("D4", "TVS 15 V: 12 V input", "SMBJ15A", 1, "jlc", ""),
    ("D5,D6", "TVS 58 V: each 48 V feed, after its fuse", "SMBJ58A-13-F", 2, "jlc", "the TVS issue 551's board uses"),
    ("F1", "fuse 500 mA: 24 V input", "0451.500MRL", 1, "jlc", ""),
    ("F2,F5", "fuses 3 A: the 48 V feeds through to the CL42T and to the recoater", "0451003.MRL", 2, "jlc",
     "the PS14S-48V37 gives 3.75 A for both"),
    ("F3", "PTC 1.1 A hold, 33 V: the 12 V vibrator input (motor 0.45 A, shutter 0.3 A)", "mSMD110-33V", 1, "jlc",
     "check the motor's start current against the PTC's trip"),
    ("F4", "PTC 0.2 A hold: the prox switches' 24 V", "mSMD020-60V", 1, "jlc", ""),
    # pluggable terminals: 5.08 mm for every power connector, 3.81 mm for signals, so no power plug fits a signal
    # header; through-hole, soldered at BYU (no JLC loading fee for each size)
    ("J3-J7,J13", "pluggable headers, 5.08 mm, 2-way: 24 V, 12 V and 48 V in, the two 48 V outputs, the vibrator",
     "KF2EDGR-5.08-2P", 6, "hand", "the 24 V input header issue 551's board uses"),
    ("J9", "pluggable header, 3.81 mm, 3-way: the CL42T's ALM, BRK and COM-", "KF2EDGR-3.81-3P", 1, "hand", ""),
    ("J8,J10", "pluggable headers, 3.81 mm, 6-way: the CL42T's PUL, DIR and ENA; the AS5311", "KF2EDGR-3.81-6P", 2,
     "hand", ""),
    ("J11", "pluggable header, 3.81 mm, 8-way: the prox switches", "KF2EDGR-3.81-8P", 1, "hand", ""),
    ("P3-P7,P13", "their plugs, 5.08 mm, 2-way", "KF2EDGK-5.08-2P", 6, "off", "loose, with the boards"),
    ("P9", "its plug, 3.81 mm, 3-way", "KF2EDGK-3.81-3P", 1, "off", "loose, with the boards"),
    ("P8,P10", "their plugs, 3.81 mm, 6-way", "KF2EDGK-3.81-6P", 2, "off", "loose, with the boards"),
    ("P11", "its plug, 3.81 mm, 8-way", "KF2EDGK-3.81-8P", 1, "off", "loose, with the boards"),
]

# The same part's number at Digi-Key, where JLC's maker differs (generic diodes, terminals, headers).
DK_MPN = {
    "PZ254-1-20-Z-8.5": "PPTC201LFBN-RC",
    "SS34": "SS34-E3/57T",
    "B5819W SL": "B5819W-TP",  # MCC; the Diodes Inc. -7-F is not listed
    "SMBJ33A": "SMBJ33A-13-F",
    "SMBJ15A": "SMBJ15A-13-F",
    "mSMD110-33V": "1812L110/33MR",
    "mSMD020-60V": "1812L020/60MR",
    "KF2EDGR-3.81-4P": "1803293",
    "KF2EDGK-3.81-4P": "1803581",
    "KF2EDGR-3.81-3P": "1803280",
    "KF2EDGK-3.81-3P": "1803578",
    "KF2EDGR-3.81-6P": "1803316",
    "KF2EDGK-3.81-6P": "1803607",
    "KF2EDGR-3.81-8P": "1803332",
    "KF2EDGK-3.81-8P": "1803623",
    "KF2EDGR-5.08-2P": "1757242",
    "KF2EDGK-5.08-2P": "1757019",
    "CA-IS3741HW": "ISO7741DWR",    # Chipanalog at JLC; TI's pin-compatible part at Digi-Key, as the second source
}

# Parts JLC doesn't stock, whose keyword search returns something unrelated (shown as such in README.md).
NOT_AT_JLC = {"SC1631": "not stocked (the search returns an unrelated part)"}

# Off-board items the board's order needs (bought, not from JLC).
OFF_BOARD = [
    ("a 3D-printed DIN-rail carrier (PETG, printed at BYU; a Phoenix UM 72 like the opto board's is $20)", 0.00,
     "BYU-printed"),
]

# JLCPCB's published fees, as estimates for the order day (read at checkout).
JLC = dict(
    boards=5,
    pcb_usd=(8.0, 25.0),            # 4-layer, about 100 x 72 mm, 1.6 mm, 5 pieces (estimate)
    setup_usd=8.0,                  # PCBA setup, a design
    stencil_usd=1.5,
    extended_fee_usd=3.0,           # a unique extended part
    smt_joints=400, smt_usd_joint=0.0017,
    tht_joints=0, tht_usd_joint=0.0173,  # every through-hole part is soldered at BYU
    passives_usd_board=(2.0, 4.0),  # basic resistors, capacitors and LEDs (estimate)
    attrition=1.1,
    duty_frac=(0.25, 0.55),         # US duty and fees on the goods, as JLC's checkout shows (2025-26 range; estimate)
    ship_share_usd=(10.0, 20.0),    # this design's half of one DHL shipment with issue 551's board (estimate)
)


def _dk_token():
    cid, sec = (os.environ[k].lstrip("﻿").strip() for k in ("DIGIKEY_CLIENT_ID", "DIGIKEY_CLIENT_SECRET"))
    req = urllib.request.Request(
        "https://api.digikey.com/v1/oauth2/token",
        data=urllib.parse.urlencode({"client_id": cid, "client_secret": sec,
                                     "grant_type": "client_credentials"}).encode(),
        headers={"Content-Type": "application/x-www-form-urlencoded"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return cid, json.load(r)["access_token"]


def digikey(mpn, cid, tok):
    h = {"Authorization": f"Bearer {tok}", "X-DIGIKEY-Client-Id": cid, "X-DIGIKEY-Locale-Site": "US",
         "X-DIGIKEY-Locale-Currency": "USD", "Accept": "application/json"}
    url = "https://api.digikey.com/products/v4/search/" + urllib.parse.quote(mpn, safe="") + "/productdetails"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
            d = json.load(r)["Product"]
    except Exception:  # noqa: BLE001  (not found by exact number: try the keyword search)
        try:
            req = urllib.request.Request("https://api.digikey.com/products/v4/search/keyword",
                                         data=json.dumps({"Keywords": mpn, "Limit": 10}).encode(),
                                         headers={**h, "Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=30) as r:
                prods = json.load(r).get("Products") or []
            d = next(p for p in prods if (p.get("ManufacturerProductNumber") or "").upper() == mpn.upper())
        except Exception as e:  # noqa: BLE001  (report the miss for this part only)
            return dict(dk_error=str(e)[:80] or "no exact match")
    stock = sum((v.get("QuantityAvailableforPackageType") or 0) for v in d.get("ProductVariations", []))
    p1 = p10 = None
    for v in d.get("ProductVariations", []):
        br = {b.get("BreakQuantity"): b.get("UnitPrice") for b in v.get("StandardPricing", [])}
        if br.get(1) is not None:
            p1, p10 = br.get(1), br.get(10)
            break
    return dict(dk_stock=stock, dk_p1=p1, dk_p10=p10, dk_lead_weeks=d.get("ManufacturerLeadWeeks"),
                dk_status=(d.get("ProductStatus") or {}).get("Status"), dk_url=d.get("ProductUrl"))


# JLC's keyword search misses part numbers with a space in them; search those by their LCSC code instead
# and pin parts JLC lists several times (the URB2405S has ten listings; C3031185 is the one with stock)
JLC_CODE = {"B5819W SL": "C8598", "URB2405S-6WR3": "C3031185"}


def jlc(mpn):
    url = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
    req = urllib.request.Request(url, data=json.dumps({"keyword": JLC_CODE.get(mpn, mpn), "currentPage": 1, "pageSize": 5}).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}, method="POST")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                lst = ((json.load(r).get("data") or {}).get("componentPageInfo") or {}).get("list") or []
            break
        except Exception as e:  # noqa: BLE001
            if attempt == 2:
                return dict(jlc_error=str(e)[:80])
            time.sleep(3)
    model = lambda c: (c.get("componentModelEn") or "").upper()  # noqa: E731
    stocked = lambda c: (c.get("stockCount") or 0) > 0  # noqa: E731
    exact = [c for c in lst if model(c) == mpn.upper() or c.get("componentCode") == JLC_CODE.get(mpn)]
    # prefer an exact match in stock, then a stocked variant of the same part (JLC lists placeholders with none)
    pool = ([c for c in exact if stocked(c)] or [c for c in lst if model(c).startswith(mpn.upper()) and stocked(c)]
            or exact)
    hit = pool[0] if pool else None
    if hit is None:
        return dict(jlc_error="no exact match")
    pr = hit.get("componentPrices") or []
    at = lambda n: next((p["productPrice"] for p in pr if p["startNumber"] <= n <= (p.get("endNumber") or 1e9)), None)  # noqa: E731
    return dict(jlc_lcsc=hit.get("componentCode"), jlc_lib=hit.get("componentLibraryType"), jlc_model=hit.get("componentModelEn"),
                jlc_stock=hit.get("stockCount"), jlc_p1=at(1), jlc_p10=at(10))


FIELDS = ["ref", "function", "mpn", "qty_board", "placed_by", "note", "dk_mpn", "dk_read_utc", "dk_stock", "dk_p1", "dk_p10",
          "dk_lead_weeks", "dk_status", "dk_url", "dk_error", "jlc_read_utc", "jlc_lcsc", "jlc_lib", "jlc_model", "jlc_stock",
          "jlc_p1", "jlc_p10", "jlc_error"]


def _now():
    return time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())


def _write_live(rows):
    OUT.mkdir(exist_ok=True)
    with open(LIVE, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    return rows


def read_live():
    cid, tok = _dk_token()
    rows = []
    for ref, fn, mpn, q, by, note in PARTS:
        r = dict(ref=ref, function=fn, mpn=mpn, qty_board=q, placed_by=by, note=note)
        r["dk_mpn"] = DK_MPN.get(mpn, mpn)
        r["dk_read_utc"] = _now()
        r.update(digikey(r["dk_mpn"], cid, tok))
        r["jlc_read_utc"] = _now()
        r.update(jlc(mpn))
        rows.append(r)
    return _write_live(rows)


# Digi-Key's API allows 1,000 calls a day; the issue 552 run used them up on 2026-12-17 (HTTP 429 until 00:00 UTC).
DK_NOT_READ = "not read yet (the API's daily limit was used up; run --live after 00:00 UTC)"


def update_live(dk=False):
    """Read only what changed since the last read: a part whose (ref, number) isn't in out/phb-parts-live.csv gets a
    live JLC read (and a Digi-Key read with --dk); the rest keep their earlier reads, with this file's text."""
    old = {}
    if LIVE.exists():
        with open(LIVE) as f:
            old = {(r["ref"], r["mpn"]): r for r in csv.DictReader(f)}
    cid = tok = None
    rows = []
    for ref, fn, mpn, q, by, note in PARTS:
        r = dict(ref=ref, function=fn, mpn=mpn, qty_board=q, placed_by=by, note=note)
        prev = old.get((ref, mpn))
        if prev:
            r.update({k: prev.get(k, "") for k in FIELDS if k not in r})
        else:
            r["dk_mpn"] = DK_MPN.get(mpn, mpn)
            if dk:
                if tok is None:
                    cid, tok = _dk_token()
                r["dk_read_utc"] = _now()
                r.update(digikey(r["dk_mpn"], cid, tok))
            else:
                r["dk_error"] = DK_NOT_READ
            r["jlc_read_utc"] = _now()
            r.update(jlc(mpn))
        rows.append(r)
    return _write_live(rows)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def estimate(rows, assembled=None):
    """JLC's price for 5 PCBs with `assembled` of them assembled (JLC assembles as few as 2), plus the loose parts for
    the assembled ones, the duty and the shipping share."""
    j = JLC
    n = assembled or j["boards"]
    ext = sorted({r["mpn"] for r in rows if r["placed_by"] == "jlc" and r.get("jlc_lib") == "expand"})
    parts = 0.0
    missing = []
    for r in rows:
        if r["placed_by"] != "jlc":
            continue
        p = num(r.get("jlc_p10")) or num(r.get("jlc_p1"))
        if p is None:
            missing.append(r["mpn"])
            continue
        parts += p * int(r["qty_board"]) * n * j["attrition"]
    loose = 0.0
    for r in rows:
        if r["placed_by"] in ("off", "hand"):
            p = num(r.get("dk_p1")) if r["mpn"] == "SC1631" else (num(r.get("jlc_p10")) or num(r.get("jlc_p1")))
            loose += (p or 0.0) * int(r["qty_board"]) * n
    off_board = sum(p for _, p, _ in OFF_BOARD)
    fixed = j["setup_usd"] + j["stencil_usd"] + j["extended_fee_usd"] * len(ext)
    joints = n * (j["smt_joints"] * j["smt_usd_joint"] + j["tht_joints"] * j["tht_usd_joint"])
    lo = j["pcb_usd"][0] + fixed + joints + parts + j["passives_usd_board"][0] * n
    hi = j["pcb_usd"][1] + fixed + joints + parts + j["passives_usd_board"][1] * n
    goods = (lo, hi)
    duty = (lo * j["duty_frac"][0], hi * j["duty_frac"][1])
    total = (lo + duty[0] + j["ship_share_usd"][0] + loose + off_board,
             hi + duty[1] + j["ship_share_usd"][1] + loose + off_board)
    return dict(n=n, ext=ext, parts=parts, missing=missing, fixed=fixed, joints=joints, goods=goods, duty=duty,
                loose=loose, off_board=off_board, total=total)


LEAN = 2  # the order the cap check prices: 5 PCBs, 2 assembled (one for FT-1, one spare)


def write_md(rows, e, e2):
    j = JLC
    rng = lambda a, b: f"${a:,.0f}-{b:,.0f}"
    L = ["# The piston and hopper board: JLC estimate", "",
         "Written by `phb_parts.py` from `out/phb-parts-live.csv`. Part prices are live reads (the times are in the CSV);",
         "JLC's fees are its published ones as estimates, and the duty is an estimate: JLC's checkout shows the real one.", "",
         f"| 5 PCBs, of which | {e['n']} assembled | {e2['n']} assembled |", "|---|---:|---:|",
         f"| PCB, 4-layer, about 100 x 72 mm (estimate) | {rng(*j['pcb_usd'])} | {rng(*j['pcb_usd'])} |",
         f"| Assembly setup, stencil and {len(e['ext'])} extended-part fees (${j['extended_fee_usd']:.0f} each) "
         f"| ${e['fixed']:.2f} | ${e2['fixed']:.2f} |",
         f"| SMT joints (estimate: {j['smt_joints']} a board; the through-hole parts are soldered at BYU) "
         f"| ${e['joints']:.2f} | ${e2['joints']:.2f} |",
         f"| Parts JLC places, at its live prices with {int((j['attrition'] - 1) * 100)} % attrition "
         f"| ${e['parts']:.2f} | ${e2['parts']:.2f} |",
         f"| Basic passives and LEDs (estimate) | {rng(j['passives_usd_board'][0] * e['n'], j['passives_usd_board'][1] * e['n'])} "
         f"| {rng(j['passives_usd_board'][0] * e2['n'], j['passives_usd_board'][1] * e2['n'])} |",
         f"| **JLC goods** | **{rng(*e['goods'])}** | **{rng(*e2['goods'])}** |",
         f"| US duty and fees ({int(j['duty_frac'][0] * 100)}-{int(j['duty_frac'][1] * 100)} %, estimate) "
         f"| {rng(*e['duty'])} | {rng(*e2['duty'])} |",
         f"| Half of one DHL shipment with issue 551's board (estimate) | {rng(*j['ship_share_usd'])} | {rng(*j['ship_share_usd'])} |",
         f"| Bought loose: one Pico 2 per board (Digi-Key, live); the through-hole parts and plugs (LCSC, shipped with the JLC order; live) "
         f"| ${e['loose']:.2f} | ${e2['loose']:.2f} |",
         f"| Off the board: {', '.join(n for n, _, _ in OFF_BOARD)} | ${e['off_board']:.2f} | ${e2['off_board']:.2f} |",
         f"| **Total** | **{rng(*e['total'])}** | **{rng(*e2['total'])}** |",
         f"| An assembled board | {rng(e['total'][0] / e['n'], e['total'][1] / e['n'])} "
         f"| {rng(e2['total'][0] / e2['n'], e2['total'][1] / e2['n'])} |", ""]
    if e["missing"]:
        L += [f"Not priced at JLC (no live price): {', '.join(e['missing'])}.", ""]
    L += ["Extended parts (JLC charges a loading fee for each): " + ", ".join(e["ext"]) + ".", ""]
    (OUT / "jlc-estimate.md").write_text("\n".join(L))
    return "\n".join(L)


def money(x):
    v = num(x)
    return "" if v is None else f"${v:,.2f}"


def md_parts(rows):
    """The parts table for README.md: what each part does, and both live reads."""
    where = {"jlc": "JLC", "off": "loose", "hand": "BYU"}
    L = ["| Ref | What it does | Part | Qty | Placed | JLCPCB: LCSC, stock, price at 10 | Digi-Key: stock, price at 1 |",
         "|---|---|---|---:|---|---|---|"]
    for r in rows:
        jl = (f"{r['jlc_lcsc']} ({'basic' if r.get('jlc_lib') == 'base' else 'extended'}), {int(float(r['jlc_stock'] or 0)):,}, "
              f"{money(r['jlc_p10']) or money(r['jlc_p1'])}") if r.get("jlc_lcsc") else (r.get("jlc_error") or "no match")
        if r.get("jlc_model") and r["jlc_model"].upper() != r["mpn"].upper():
            jl = f"{r['jlc_model']}: " + jl
        if r["mpn"] in NOT_AT_JLC:
            jl = NOT_AT_JLC[r["mpn"]]
        if r.get("dk_url"):
            dk = f"[{r['dk_mpn']}]({r['dk_url']}): {int(float(r['dk_stock'] or 0)):,}, {money(r['dk_p1'])}"
            if r.get("dk_status") and r["dk_status"] != "Active":
                dk += f", {r['dk_status'].lower()}"
        else:
            dk = f"{r['dk_mpn']}: {r.get('dk_error') or 'no match'}"
        L.append(f"| {r['ref']} | {r['function']} | {r['mpn']} | {r['qty_board']} | {where.get(r['placed_by'], r['placed_by'])} "
                 f"| {jl} | {dk} |")
    t = sorted({r[k] for r in rows for k in ("dk_read_utc", "jlc_read_utc") if r.get(k)})
    when = f"{t[0]} to {t[-1]}" if t else "not read"
    return "\n".join(L + ["", f"Read live through Digi-Key's API (v4) and JLCPCB's parts library, {when} UTC."])


def md_stock(rows):
    """Where stock is thin today: parts from JLC or LCSC with under 1,000 in stock and no fallback at Digi-Key, and
    parts Digi-Key has none of."""
    n = lambda x: int(float(x or 0))  # noqa: E731
    none_dk = [r for r in rows if r.get("dk_url") and n(r["dk_stock"]) == 0]
    unread_dk = [r for r in rows if r.get("dk_error") == DK_NOT_READ]
    # thin: under 1,000 at JLC and no known fallback (none at Digi-Key, not read there yet, or the maker is winding it
    # down)
    thin = [r for r in rows if r["placed_by"] in ("jlc", "hand") and r.get("jlc_lcsc") and n(r["jlc_stock"]) < 1000
            and (r in none_dk or r in unread_dk or (r.get("dk_status") or "Active") != "Active")]
    L = []
    if thin:
        L.append("**Thin at JLC and LCSC:** " + "; ".join(
            f"{r['mpn']} ({n(r['jlc_stock']):,} in stock against {r['qty_board']} a board"
            + (f"; Digi-Key has none, {r['dk_lead_weeks']}-week lead" if r in none_dk and r.get("dk_lead_weeks") else "")
            + ("; Digi-Key not read yet" if r in unread_dk else "")
            + (f"; {r['dk_status'].lower()}" if r.get("dk_status") and r["dk_status"] != "Active" else "") + ")"
            for r in thin) + ". Order before JLC's stock runs out, or buy them ahead into a JLC parts inventory.")
    rest = [r for r in none_dk if r not in thin and r["placed_by"] == "jlc"]
    if rest:
        L.append("**None at Digi-Key today, plenty at JLC:** " + ", ".join(
            f"{r['mpn']} ({n(r['jlc_stock']):,})" for r in rest) + ". Buy these through JLC, not as spares from Digi-Key.")
    return "\n\n".join(L) or "Every part JLC places has 1,000 or more in its stock."


def replace_block(txt, name, body):
    a, b = f"<!-- BEGIN {name} -->", f"<!-- END {name} -->"
    if a not in txt or b not in txt:
        return txt
    pre, rest = txt.split(a, 1)
    _, post = rest.split(b, 1)
    return f"{pre}{a}\n{body}\n{b}{post}"


def main():
    if "--live" in sys.argv:
        rows = read_live()
    elif "--update" in sys.argv:
        rows = update_live(dk="--dk" in sys.argv)
    else:
        with open(LIVE) as f:
            rows = list(csv.DictReader(f))
    e, e2 = estimate(rows), estimate(rows, LEAN)
    md = write_md(rows, e, e2)
    print(md)
    readme = HERE / "README.md"
    txt = readme.read_text()
    est = "\n".join(md.split("\n")[4:]).strip()  # the table and the extended-part list, without the file's heading
    txt = replace_block(txt, "phb-parts", md_parts(rows))
    txt = replace_block(txt, "phb-estimate", est)
    txt = replace_block(txt, "phb-stock", md_stock(rows))
    readme.write_text(txt)


if __name__ == "__main__":
    main()
