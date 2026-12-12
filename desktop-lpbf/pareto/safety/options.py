"""Build options.csv: the ready-made safety options for the desktop LPBF Pareto study (issue #386), each checked by gate.py.

    python desktop-lpbf/pareto/safety/options.py   # writes options.csv, out/bundles.json and out/option-gate.json

Where the numbers come from:
- `read=` rows: reads/*.csv, three vendor-read passes on 2026-12-12 (06:53-07:18 UTC). Each read row keeps its URL,
  read time, the seller's stock or lead text and how it was read (rendered page, direct request, or blocked).
- rows without a read keep an earlier repo read (fast-track/parts.csv, PR 266's safety-parts.csv) with its own read
  time, or are estimates (status "estimate", and the notes say what was estimated).
- Costs are qty x unit price x (1 + 7.45 % Provo sales tax; BYU's exemption is not assumed) + shipping. Shipping is the
  seller's where the page showed it, else an estimate (noted). Services and Facilities work are untaxed.
- Lead days are calendar days from the order to the part at BYU: the read's stock or lead text plus ground shipping,
  else an estimate.

safety_pass: every row with `gate=` changes is decided by gate.check(gate.with_changes(changes)) over the areas it
touches ("yes" only if they all pass); out/option-gate.json keeps the changes and the verdict, so another run can merge
the same option into its own design. Rows without `gate=` are judged against the rule named in safety_notes.

Roles: baseline (in FT-1 as drawn), fix (one of the gate's fixes), have (CB 154 or the lab already has it), alt (an
alternative to a baseline or fix row in the same group), other_area (counted in another area's BOM, listed here for its
safety reading only; not in the bundles).
"""
from __future__ import annotations

import copy
import csv
import importlib.util
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAX = 0.0745   # Provo UT 84602 combined rate, desktop-lpbf/fast-track/lean/prices.csv (read 2026-12-12T03:59Z)
COLUMNS = ["option_id", "area", "description", "vendor", "part_numbers", "qty", "cost_low_usd", "cost_exp_usd",
           "cost_high_usd", "lead_days_low", "lead_days_exp", "lead_days_high", "byu_hours", "safety_pass",
           "safety_notes", "function_metrics", "status", "source_url", "read_utc", "notes"]

_spec = importlib.util.spec_from_file_location("safety_gate_local", HERE / "gate.py")
gate = importlib.util.module_from_spec(_spec)
sys.modules["safety_gate_local"] = gate        # dataclasses need the module registered before it runs
_spec.loader.exec_module(gate)
BASE = gate.baseline()

READS = {n: list(csv.DictReader(open(HERE / "reads" / f"{n}.csv", newline="")))
         for n in ("laser", "interlock", "gas_powder", "misc", "rig", "second_pass")
         if (HERE / "reads" / f"{n}.csv").exists()}


def R(file: str, part: str, vendor: str | None = None) -> dict:
    """The read row in reads/<file>.csv whose part_number contains `part` (and whose vendor contains `vendor`)."""
    hits = [r for r in READS[file] if part in r["part_number"] and (vendor is None or vendor.lower() in r["vendor"].lower())]
    if not hits:
        raise KeyError(f"{file}: no read for {part!r} ({vendor})")
    return hits[0]


def lead_of(r: dict) -> tuple[int, int, int] | None:
    t = (r.get("lead_days_est") or "").strip()
    if not t:
        return None
    if "-" in t:
        a, b = (int(x) for x in t.split("-"))
        return a, round((a + b) / 2), b
    return int(t), int(t), int(t)


def price_of(r: dict) -> float:
    return float(r["unit_price_usd"])


OPTIONS: list[dict] = []


def opt(**k):
    reads = k.pop("read", None)
    reads = [] if reads is None else (reads if isinstance(reads, list) else [reads])
    k.setdefault("qty", 1)
    k.setdefault("ship", (0, 0, 0))
    k.setdefault("taxable", True)
    k.setdefault("byu_hours", 0)
    k.setdefault("metrics", {})
    k.setdefault("notes", "")
    k.setdefault("gate", None)
    k.setdefault("safety_pass", None)
    if reads:
        r0 = reads[0]
        k.setdefault("url", r0["url"])
        k.setdefault("read_utc", r0["read_utc"])
        k.setdefault("status", "quote")
        if "price" not in k:
            p = sum(price_of(r) for r in reads)
            k["price"] = (p, p, p)
        if "lead" not in k:
            k["lead"] = lead_of(r0) or (5, 10, 15)
        stock = "; ".join(f"{r['vendor'].split(' (')[0]} {r['part_number'].split(' (')[0]}: {r['price_text'][:60]}, "
                          f"'{r['stock_or_lead_text'][:70]}' ({r['read_utc']}, {r['read_method'][:24]})" for r in reads)
        k["notes"] = (k["notes"] + " | " if k["notes"] else "") + "read: " + stock
    k.setdefault("url", "")
    k.setdefault("read_utc", "")
    k.setdefault("status", "estimate")
    OPTIONS.append(k)


def cam(**kw) -> dict:
    """FT-1's camera-port window with these properties (the box's only eye-accessible window)."""
    wins = copy.deepcopy(BASE["enclosure"]["windows"])
    wins[0].update(kw)
    return {"enclosure": {"windows": wins}}


def outer(kind: str, **kw) -> dict:
    """A bought or panel-built laser enclosure around the machine; the argon chamber inside it is not the laser guard."""
    # gate 1.6: a new enclosure type restates every field that depends on it; None means "not stated" and fails
    e = {"type": kind, "beam_path_enclosed": True, "class1_claim": "design", "rated_power_w": None,
         "wall_material": None, "wall_thickness_mm": None, "scan_cone_surfaces": None,
         "scan_cone_material": None, "scan_cone_thickness_mm": None,                # gate 1.7
         "access_panels": [{"name": "lid", "tool_free": True, "interlocked": True},
                           {"name": "beam tube", "tool_free": True, "interlocked": True}],
         "windows": [{"name": "viewing window", "od_1070": 7.0, "eye_accessible": True, "sees": "diffuse",
                      "distance_m": 0.5, "rated_for": "diffuse"}]}
    e.update(kw)
    return {"enclosure": e}


def devices(part: str, kind: str) -> dict:
    return {"interlocks": {"devices": [{"part": part, "kind": kind, "channels": 2, "on": "lid"},
                                       {"part": part, "kind": kind, "channels": 2, "on": "beam tube"}]}}


L, I, G, X, K = "laser", "interlock", "gas_powder", "misc", "rig"

# ================================================================== LASER: interlock chain =========================
opt(id="SAF-SW-D4NS", group="interlock_switch", role="baseline",
    desc="Direct-opening tongue safety switches, 2NC/1NO, with operation keys: one on the lid, one on the beam tube",
    vendor="Digi-Key", parts="Omron D4NS-2CF + D4DS-K1 (x2)", qty=2, read=[R(I, "D4NS-2CF", "Digi-Key"), R(I, "D4DS-K1", "Digi-Key")],
    ship=(8, 10, 15), byu_hours=3, gate={},
    safety_notes="LAS-05/06: direct opening (IEC 60947-5-1 Annex K); with the G9SE, PL d for the guard function",
    metrics={"contacts": "2NC+1NO", "kind": "tongue, direct opening", "IP": "67"},
    notes="parts.csv S5; shipping estimated. Standard Electric shows D4NS-2CF at $76.23 with no stock text")
opt(id="SAF-RELAY-G9SE", group="safety_relay", role="baseline",
    desc="Safety relay, 2 safety outputs, manual reset, into the YLR's two hardware interlock loops", vendor="Digi-Key",
    parts="Omron G9SE-201 (24 VDC)", read=[R(I, "G9SE-201", "Digi-Key"), R(I, "G9SE-201", "Master")],
    price=(217.00, 275.29, 275.29), ship=(8, 10, 15), byu_hours=2, gate={},
    safety_notes="LAS-07/08: PL e / Cat 4 relay (Omron), manual reset; the guard function reaches PL d",
    metrics={"PL": "e", "outputs": "2 NO safety + 1 PNP aux", "response_ms": 15},
    notes="parts.csv S1 (split out); low = Master Electronics, 30 in stock; shipping estimated")
opt(id="SAF-INTERLOCK-STATION", group="interlock_station", role="baseline",
    desc="Interlock station: 2NC E-stop, master key switch (key out only in OFF), RESET button, amber EMISSION lamp, "
         "3-color stack light, IDEC box and wiring",
    vendor="Digi-Key / AutomationDirect", parts="IDEC XW1E-BV402M-R + Omron A22TK-2LL-02-K01 + Eaton E22HL9X4 + Banner "
    "TL50GYRQ + RESET pushbutton + IDEC FB3W box", read=[R(I, "XW1E-BV402M-R"), R(I, "A22TK-2LL-02-K01"), R(I, "E22HL9X4"),
                                                         R(I, "TL50GYRQ")],
    price=(50.65 + 236.24 + 50.00 + 173.00 + 150, 50.65 + 236.24 + 50.00 + 173.00 + 220, 50.65 + 236.24 + 50.00 + 173.00 + 300),
    ship=(10, 15, 25), lead=(3, 5, 7), byu_hours=8, gate={},
    safety_notes="LAS-09 (key, out only in OFF: 21 CFR 1040.10(f)(4)), LAS-10 (emission lamp), LAS-12 (2-channel E-stop)",
    metrics={"estop_contacts": "2NC", "key_removable": "OFF only"},
    notes="replaces parts.csv S1's station; RESET button, box and wiring estimated at $150-300. AutomationDirect's "
          "$24 GCX1420 key switch releases its key in ON too, and the $36.70 Omron A22NK isn't stocked (9 weeks)")
opt(id="SAF-BIMETAL", group="beam_watch", role="baseline",
    desc="Stray-beam backstop: 4 bimetal NC 75 °C switches on the beam tube and window ring, in the safety chain",
    vendor="Digi-Key", parts="Sensata-Airpax 67L075 x 4", price=(32.44, 32.44, 32.44), ship=(0, 5, 8), lead=(3, 5, 9),
    byu_hours=1, gate={}, safety_notes="LAS-13 active guard on the tube and ring", metrics={"trip_C": 75},
    status="quote", url="https://www.digikey.com/en/products/detail/sensata-airpax/67L075/1631974",
    read_utc="2026-12-11T16:47Z", notes="parts.csv S6 ($8.11 each, 1,361 in stock via TrustedParts)")
# --- alternatives
opt(id="SAF-SW-INCH", group="interlock_switch", role="alt",
    desc="Tongue interlock switches, 1NO+2NC, with keys (lid and beam tube)", vendor="AutomationDirect",
    parts="IDEM INCH-3-223001 + 140180 key (x2)", qty=2, read=[R(I, "INCH-3-223001"), R(I, "140180")], ship=(0, 10, 15),
    byu_hours=3, gate=devices("IDEM INCH-3-223001", "tongue_direct_opening"),
    safety_notes="LAS-06: IDEM's catalogue gives 6 mm of positive-opening travel and lists EN 60947-5-1, ISO 14119 and "
                 "ISO 13849-1 (search summary of the catalogue; the cut sheet shows 2 NC safety contacts, slow action)",
    metrics={"contacts": "1NO+2NC"})
opt(id="SAF-SW-RFID", group="interlock_switch", role="alt",
    desc="RFID-coded non-contact interlocks with actuators (lid and beam tube)", vendor="Digi-Key",
    parts="Banner SI-RFDT-LP8 + SI-RF-A (x2)", qty=2, read=R(I, "SI-RFDT-LP8"), price=(194 + 23, 194 + 23, 194 + 23),
    ship=(8, 10, 15), byu_hours=3, gate=devices("Banner SI-RFDT-LP8", "coded"),
    safety_notes="LAS-06: coded (ISO 14119 low coding: mount it out of reach of a spare actuator)",
    metrics={"coding": "low"}, notes="actuator $23.00 from the same Digi-Key page")
opt(id="SAF-SW-LOCK", group="interlock_switch", role="alt",
    desc="Guard-locking switch on the lid (power to unlock)", vendor="Digi-Key", parts="Banner SI-LS42DMI",
    read=R(I, "SI-LS42DMI"), ship=(8, 10, 15), byu_hours=3, gate=devices("Banner SI-LS42DMI", "guard_lock"),
    safety_notes="LAS-06; guard locking isn't required: the YLR stops emitting within 0.5 s, faster than the clamped lid opens")
opt(id="SAF-RELAY-DOLD", group="safety_relay", role="alt", desc="Safety relay, 3 NO safety outputs, 2-channel",
    vendor="AutomationDirect", parts="Dold LG5925-48-61-24", read=R(I, "LG5925-48-61-24"), ship=(0, 10, 15), byu_hours=2,
    gate={"interlocks": {"logic": {"part": "Dold LG5925", "kind": "safety_relay", "pl": "e", "manual_reset": True,
                                   "response_ms": 20}}},
    safety_notes="LAS-07: PL e / Cat 4 per a search snippet of Dold's page (not on AutomationDirect's)")
opt(id="SAF-RELAY-SCR21", group="safety_relay", role="alt", desc="Safety relay, 2 NO safety outputs, 2-channel",
    vendor="AutomationDirect", parts="SCR21-280001", read=R(I, "SCR21-280001"), ship=(0, 10, 15), byu_hours=2,
    gate={"interlocks": {"logic": {"part": "SCR21-280001", "kind": "safety_relay", "pl": "e", "manual_reset": True,
                                   "response_ms": 20}}},
    safety_notes="LAS-07: closest AutomationDirect analog to the G9SE-201; PL to confirm on its data sheet")
opt(id="SAF-CTRL-SC10", group="safety_relay", role="alt",
    desc="Small safety controller (10 inputs): lid, beam tube, E-stop, key and the O2 monitor's relay in one unit",
    vendor="Digi-Key", parts="Banner SC10-2ROE", read=R(I, "SC10-2ROE"), ship=(8, 10, 15), byu_hours=4,
    gate={"interlocks": {"logic": {"part": "Banner SC10-2ROE", "kind": "safety_controller", "pl": "e", "manual_reset": True,
                                   "response_ms": 20}}},
    safety_notes="LAS-07: PL e / Cat 4 / SIL 3 (Banner); configured in software, so the configuration is validated too")
opt(id="SAF-KEY-GCX1420", group="interlock_station", role="alt", desc="Cheap 22 mm key selector switch",
    vendor="AutomationDirect", parts="GCX1420", read=R(I, "GCX1420"), ship=(0, 10, 15), byu_hours=0.5,
    gate={"interlocks": {"key_switch": False}},
    safety_notes="LAS-09 fails: the key also comes out in ON, so removing it doesn't disable the laser")

# ================================================================== LASER: containment and windows ==================
opt(id="SAF-BEAMCATCH", group="beam_catch", role="fix",
    desc="Beam-catch strip: 1/4 in. 6061 over the box floor and the argon feed tube in front of the deck (y -77.5 to the wall), "
         "plus one more 67L075 on it, if the CAD's full-field beam-hit check finds them reachable",
    vendor="Speedy Metals + Digi-Key", parts="Speedy Metals p-2249 (1/4 x 3 in. 6061-T6511, 12 in.) + Sensata-Airpax 67L075",
    read=R("second_pass", "p-2249"), price=(14.66 + 8.11,) * 3, ship=(10, 15, 25), lead=(5, 7, 10), byu_hours=2, gate={"enclosure": {"scan_cone_surfaces": "thick_metal", "scan_cone_material": "aluminum",
                                                      "scan_cone_thickness_mm": 6.35}},
    safety_notes="LAS-13: nhz.py §B puts the stalled-beam reach 96-105 mm in front of the lens axis at deck level, past the "
                 "deck's edge (y -77.5) onto the feed tube (0.9 mm wall) and the 1.9 mm floor, which melt at cold absorptance. "
                 "Gate 1.8's screening (guard_screen), which takes aluminum as its weakest common alloy, has 1/4 in. "
                 "holding to ~1.3 kW (6061 itself ~2.2 kW), so it also covers a 400 or 500 W laser",
    metrics={"thickness_mm": 6.35},
    notes="the 67L075 at $8.11 (parts.csv S6, as SAF-BIMETAL); shipping and lead estimated (no stock text); minor "
          "machining: cut, 2 holes")
opt(id="SAF-WIN-CAM", group="camera_window", role="fix",
    desc="Camera-port window, OD 7+ at 850-1100 nm, rated 300 W/cm² for 100 s at 1070 nm, 12 x 12 in. acrylic cut to the "
         "port, behind a baffle so it sees no direct or specular beam",
    vendor="NoIR LaserShields", parts="YAGW125-1 (12 x 12 in., 0.125 in.)", read=R(L, "YAGW125-1"), ship=(10, 15, 25),
    byu_hours=1, gate=cam(od_1070=7.0, sees="diffuse", rated_w_cm2=300, rated_s=100),
    safety_notes="LAS-03: diffuse view needs OD 1.8 at 0.17 m; the 300 W/cm² rating is far below the direct beam's "
                 "6,818 W/cm² at 0.17 m, so the baffle is what keeps it Class 1",
    metrics={"od_1070": "7+", "rated_w_cm2_100s": 300, "vlt_pct": 50},
    notes="made to order, 7-10 days to ship; best-documented window found")
opt(id="SAF-WIN-KENTEK", group="camera_window", role="alt",
    desc="Camera-port window, OD 7 at 1064 and 1070 nm, rated 3,000 kW/m² (300 W/cm²) for 100 s at 1070 nm "
         "(EN 60825-4 T2), 6 x 6 in. acrylic, 3.2 mm, cut to the port, behind the baffle",
    vendor="Kentek", parts="ACR-A5151G (6 x 6 in.)", read=R(K, "ACR-A5151G (6 x 6 in)"), ship=(10, 15, 25), byu_hours=1,
    gate=cam(od_1070=7.0, sees="diffuse", rated_w_cm2=300, rated_s=100),
    safety_notes="LAS-03: the same OD and 100 s rating as the NoIR window, so it also needs the baffle",
    metrics={"od_1070": "7", "rated_w_cm2_100s": 300, "vlt_pct": 50},
    notes="read through the lab Pi; Edmund's LS24 (#75-521, 12 x 12 in., $179) has the same specs line for line")
opt(id="SAF-WIN-LS11", group="camera_window", role="alt",
    desc="Camera-port window, OD > 7 at 1064 and 1070 nm, EN 207 D LB6 at 790-1080 nm (a 5 s test, not 100 s), "
         "100 x 200 mm polymer, 3 mm, behind the baffle",
    vendor="Edmund Optics", parts="LS11 #29-377", read=R(K, "29-377"), ship=(10, 15, 25), byu_hours=1,
    gate=cam(od_1070=7.0, sees="diffuse"),
    safety_notes="LAS-03 for a baffled, diffuse-only port (its 5 s rating doesn't count toward the gate's 100 s test)",
    metrics={"od_1070": ">7", "en207": "D LB6 790-1080 nm", "vlt_pct": 45},
    notes="read through the lab Pi; '2 In Stock'")
opt(id="SAF-WIN-LSI438", group="camera_window", role="alt",
    desc="Laser window, OD 7+ at 1060-1100 nm, 12 x 12 in. acrylic (no power rating: diffuse views only)",
    vendor="Laser Safety Industries", parts="100-438-001", read=R(L, "100-438-001"), ship=(10, 15, 25), byu_hours=1,
    gate=cam(od_1070=7.0, sees="diffuse"), safety_notes="LAS-03 for a baffled, diffuse-only port",
    metrics={"od_1070": "7+"})
opt(id="SAF-WIN-KG5", group="camera_window", role="alt", desc="KG-5 laser glass, OD 6+ at 1000-1086 nm, 6.5 x 6.5 in., 3.2 mm",
    vendor="Phillips Safety", parts="POL-KG5-0-165X165", read=R(L, "POL-KG5"), lead=(7, 14, 28), ship=(15, 25, 40),
    byu_hours=1, gate=cam(od_1070=6.0, sees="diffuse"), safety_notes="LAS-03 for a baffled, diffuse-only port; glass",
    metrics={"od_1070": "6+"}, notes="no stock text: lead estimated")
opt(id="SAF-WIN-FILM", group="camera_window", role="alt",
    desc="1064 nm window film, 0.5 m x 1 m (water-adhered onto polycarbonate)", vendor="OptoSigma", parts="YLC-1Plus(0.5M)",
    read=R(L, "YLC-1Plus"), ship=(15, 25, 40), byu_hours=1, gate=cam(od_1070=None, sees="diffuse"),
    safety_notes="LAS-03 fails closed: the page prints 'OD < 3' for 808-2100 nm, so the OD at 1070 nm isn't established "
                 "(a baffled port needs only 1.8; it would pass if OptoSigma confirms OD >= 3)",
    metrics={"od_1064": "5 (printed '< 5')", "od_1070": "3? (printed '< 3')"},
    notes="Phillips' LPF-YAGDIO film is OD 3+ at 1009-1222 nm with no price shown")
opt(id="SAF-ENC-LSI-HARDWALL", group="laser_enclosure", role="alt",
    desc="Class 1 enclosure built from rated sheets: 5 LSI hardwall sheets (24 x 36 x 0.125 in., 4,000 W/cm² for 100 s at "
         "1064 nm) on a T-slot frame, interlocked door, a NoIR window, every wall >= 0.3 m from the focus",
    vendor="Laser Safety Industries + NoIR + (T-slot supplier)", parts="100-SW-001 24x36 x5 + YAGW125-1 + frame and hinges",
    read=[R(L, "100-SW-001"), R(L, "YAGW125-1")], price=(5 * 325 + 175 + 450, 5 * 325 + 175 + 700, 5 * 325 + 175 + 1050),
    ship=(40, 70, 120), lead=(5, 9, 14), byu_hours=12,
    gate=outer("laser_panel_kit", wall_material="laser_panel", wall_thickness_mm=3.2, scan_cone_surfaces="rated_panel",
               scan_cone_min_distance_m=0.3, panel_rated_w_cm2=4000),
    safety_notes="fails LAS-13 since gate 1.13: the sheets' 4,000 W/cm² (100 s) is tested with a 1 mm beam, and the "
                 "stalled 300 W beam at 0.3 m (2,190 W/cm², 4.2 mm at 1/e) needs 12,586 W/cm² as a 1 mm equivalent "
                 "(EN 12254 beam-size factor, as PR 419 rates its barriers). The sheets hold from 1.16 m past the focus "
                 "(an enclosure about 2.3 m across, not priced), or at 0.3 m if LSI's rating holds for a 2.6 mm beam "
                 "(day0/requests.md asks LSI)",
    metrics={"panel_rated_w_cm2_100s": 4000, "min_wall_distance_m": 0.3, "needed_at_0.3m_w_cm2_1mm_equiv": 12586,
             "holds_from_m": 1.16},
    notes="sheet price $325 each from the page's 24x36 option; frame and hinges estimated $450-1,050; Kentek's "
          "ACR-A5151G 12 x 12 in. ($173, in stock) has the NoIR window's rating and could replace it")
opt(id="SAF-ENC-CLASS1-BOUGHT", group="laser_enclosure", role="alt",
    desc="A Class 1 enclosure certified by its maker for >= 300 W (e.g. Lasermet Laser Castle Lite or Active Lucas table-top)",
    vendor="Lasermet (quote only)", parts="(quote)", price=(4500, 12000, 30000), ship=(300, 800, 1500), lead=(28, 56, 84),
    byu_hours=10, gate=outer("commercial_class1", class1_claim="maker_certified", rated_power_w=300,
                             wall_material="laser_panel", scan_cone_surfaces="rated_panel", scan_cone_min_distance_m=0.3,
                             panel_rated_w_cm2=17000),
    safety_notes="LAS-01/02: Class 1 certified by the maker (Laser Castle panels: IEC 60825-4, 170 MW/m² for 100 s at "
                 "4 mm²); still needs our interlock chain into the laser, or the maker's documented one",
    metrics={"panel_PEL_T2_W_cm2": 17000}, status="estimate", url="https://www.lasermet.com/us/?p=500",
    read_utc="2026-12-12T07:00Z",
    notes="estimate: Lasermet publishes no prices; the only firm Class 1 enclosure price found is Otto Frei's $4,500 "
          "unit for Unified marking lasers (search snippet), which is not rated for 300 W")
opt(id="SAF-ENC-ENGRAVER-COVER", group="laser_enclosure", role="alt",
    desc="Fiber-marker protective enclosure with LED light (sheet steel, no stated OD or Class 1 rating)", vendor="Cloudray",
    parts="FM14LPCLFA1-USA", read=R(L, "FM14LPCLFA1"), ship=(0, 0, 0), byu_hours=4,
    gate=outer("metal_cabinet", wall_material="steel", wall_thickness_mm=1.0, class1_claim="none",
               scan_cone_surfaces="thin_unwatched",
               windows=[{"name": "front window", "od_1070": None, "eye_accessible": True, "sees": "direct",
                         "distance_m": 0.3, "rated_for": "diffuse"}]),
    safety_notes="fails: no OD, no Class 1 claim, thin walls a stalled 300 W beam melts in seconds (nhz.py §D)",
    notes="free shipping (US warehouse). Monport's $459 cover (6 mm tinted acrylic, door switch) also states no OD")
opt(id="SAF-FABRIC-THORLABS", group="laser_enclosure", role="alt",
    desc="Laser-safety fabric panels for rail enclosures, EN 12254 D AB6 at 1050-1400 nm", vendor="Thorlabs",
    parts="LPCE21B + LPCEF fastener kit", read=R(L, "LPCE21B"), price=(107 + 49.33,) * 3, ship=(0, 10, 15), byu_hours=1,
    gate=outer("laser_panel_kit", wall_material="laser_panel", scan_cone_surfaces="rated_panel",
               scan_cone_min_distance_m=0.3, panel_rated_w_cm2=100),
    safety_notes="fails LAS-13 at 300 W: AB6 is about 100 W/cm² (our reading of EN 12254's scale; PR 419 reads 2,500), "
                 "under the beam's 2,190 W/cm² peak at 0.3 m (12,586 W/cm² as a 1 mm equivalent, gate 1.13); fine as a "
                 "cover against diffuse light only")
opt(id="SAF-BARRIER-NEWPORT", group="service_area", role="alt",
    desc="Portable laser barrier, 2 folding panels 99 x 83 in., 2,500 W/cm² for 100 s, for the service controlled area",
    vendor="MKS Newport", parts="PLSP-02", read=R(L, "PLSP-02"), ship=(50, 100, 200), byu_hours=1,
    gate={"service": {"controlled_area_plan": True}},
    safety_notes="LAS-14: bounds the Class 4 area while the guard is open for service")
opt(id="SAF-CURTAIN-LSI", group="service_area", role="alt",
    desc="Laser curtain 60 x 84 in., 575 W/cm² for 100 s at 1064 nm, Class 4 sign sewn in (frame extra)",
    vendor="Laser Safety Industries", parts="100-85-PNL-5'x7'-575w-standard", read=R(L, "100-85-PNL"), ship=(20, 40, 60),
    byu_hours=2, gate={"service": {"controlled_area_plan": True}},
    safety_notes="LAS-14: service controlled area; holds the direct beam only beyond 0.6 m (548 W/cm²)")
opt(id="SAF-DUMP-EKSMA", group="beam_dump", role="other_area",
    desc="1 kW water-cooled beam dump for the calorimetric power check (FT-1's L9)", vendor="EKSMA Optics",
    parts="990-0820", read=R(L, "990-0820"), price=(376.0, 376.0, 376.0), lead=(28, 42, 70), ship=(30, 50, 80), byu_hours=1,
    safety_pass="yes", safety_notes="service: holds 300 W", metrics={"rated_W": 1000, "cooling": "water"},
    notes="OUT OF STOCK on 2026-12-12: lead estimated; counted in parts.csv L9")
opt(id="SAF-DUMP-LB2L", group="beam_dump", role="other_area",
    desc="Water-cooled beam dump, 500 W at 1 L/min (250 W on the LK220 chiller)", vendor="Thorlabs", parts="LB2L",
    read=R(L, "LB2L"), ship=(0, 15, 25), byu_hours=1, safety_pass="yes", safety_notes="service: holds 300 W with >= 1 L/min water",
    metrics={"rated_W": 500, "max_W_cm2": 25000}, notes="in-stock replacement for L9's EKSMA dump")
opt(id="SAF-DUMP-OPHIR", group="beam_dump", role="other_area", desc="Fan-cooled 500 W beam dump, 50 mm aperture (no water)",
    vendor="MKS Ophir", parts="BDFL500A-BB-50 (7Z17200)", read=R(L, "BDFL500A"), ship=(20, 40, 60), byu_hours=1,
    safety_pass="yes", safety_notes="service: holds 300 W", metrics={"rated_W": 500, "max_W_cm2": 7000})

# ================================================================== LASER: eyewear and signs =======================
opt(id="SAF-EYEWEAR", group="eyewear", role="baseline", desc="Laser safety glasses, OD 7+ at 950-1080 nm (2 pairs)",
    vendor="Thorlabs", parts="LG1 x 2", qty=2, read=R(L, "LG1", "Thorlabs"), ship=(0, 0, 15), byu_hours=0,
    gate={"service": {"eyewear_od_1070": 7.0}},
    safety_notes="LAS-14: covers the full 300 W beam (OD 5.2), not only 30 W alignment (4.2)",
    metrics={"od_1070": "7+", "EN207": "D LB6 + IRM LB7", "vlt_pct": 59}, notes="parts.csv S2")
opt(id="SAF-EYEWEAR-NYG3", group="eyewear", role="alt", desc="Laser safety glasses, OD 7+ at 950-1080 nm (2 pairs)",
    vendor="MKS Newport", parts="N-YG3-34 x 2", qty=2, read=R(L, "N-YG3-34"), ship=(0, 10, 15),
    gate={"service": {"eyewear_od_1070": 7.0}}, safety_notes="LAS-14", metrics={"od_1070": "7+", "EN207": "D LB6 + IRM LB7"})
opt(id="SAF-EYEWEAR-MSE", group="eyewear", role="alt", desc="Laser safety glasses, OD 8+ at 900-1100 nm (2 pairs)",
    vendor="MSE Supplies", parts="LSADY-3A x 2", qty=2, read=R(L, "LSADY-3A"), ship=(0, 10, 15),
    gate={"service": {"eyewear_od_1070": 8.0}}, safety_notes="LAS-14", metrics={"od_1070": "8+", "vlt_pct": 27})
opt(id="SAF-EYEWEAR-IPG", group="eyewear", role="alt", desc="IPG laser safety glasses, OD 7 at 1070 nm (2 pairs)",
    vendor="IPG Photonics online store", parts="CMMIXXX0005982PX x 2", qty=2, read=R(L, "CMMIXXX0005982PX"), ship=(0, 10, 15),
    gate={"service": {"eyewear_od_1070": 7.0}}, safety_notes="LAS-14", metrics={"od_1070": 7})
opt(id="SAF-EYEWEAR-OD5", group="eyewear", role="alt", desc="YAG glasses rated OD 5+ at 835-1095 nm (2 pairs)",
    vendor="Phillips Safety", parts="LS-YAG-OTG x 2", qty=2, read=R(L, "LS-YAG-OTG"), ship=(0, 10, 15),
    gate={"service": {"eyewear_od_1070": 5.0}},
    safety_notes="fails LAS-14: OD 5 covers 30 W alignment but not the full beam (5.2), and the alignment cap is software")
opt(id="SAF-SIGNS", group="signs", role="fix",
    desc="Class 4 danger sign for the area entry (ANSI Z535) and invisible-radiation labels on the machine",
    vendor="Thorlabs + Safetysign.com", parts="LSS10D4 + 3 x 50101 labels", read=R(L, "LSS10D4"),
    price=(29.92 + 3 * 15.71,) * 3, ship=(8, 10, 15), byu_hours=0.5, gate={"service": {"signs_labels": True}},
    safety_notes="LAS-16", notes="labels: PR 266 safety-parts.csv SP12, 3 x $15.71 (2026-11-20)")
opt(id="SAF-SIGN-LIT", group="signs", role="alt",
    desc="Illuminated entry sign box (LED) with an interlock jack, lit while the guard is open for service",
    vendor="Thorlabs", parts="LSS10 (+ LSS10D4 sign)", read=[R(L, "LSS10", "Thorlabs")], price=(436.15 + 29.92,) * 3,
    ship=(0, 10, 15), byu_hours=1, gate={"service": {"signs_labels": True}},
    safety_notes="LAS-14/16: a lit warning at the entry during Class 4 service")

# ================================================================== GAS ============================================
opt(id="SAF-O2-ROOM", group="o2_room", role="baseline",
    desc="Fixed room O2-deficiency monitor, 0-25 %, alarm at 19.5 %, two relays (one holds K4, which feeds both argon valves)",
    vendor="JMAC Supply", parts="Macurco OX-6", read=R(G, "OX-6", "JMAC"), byu_hours=3, gate={},
    safety_notes="GAS-01/02: mount low near the machine and cylinder (argon is 1.4x as dense as air)",
    metrics={"range": "0-25 % O2", "relays": "alarm 0.5 A + fan 5 A", "output": "4-20 mA", "sensor": "electrochemical"},
    notes="free shipping; parts.csv S4 had Kele at $663")
opt(id="SAF-O2-STROBE", group="o2_room", role="fix", desc="Horn/strobe for the OX-6 at the room entry (92 dB)",
    vendor="JMAC Supply", parts="Macurco HS-R", read=R(G, "HS-R"), ship=(8, 12, 20), byu_hours=2,
    gate={"room": {"o2_monitor": {"entry_alarm": True}}}, safety_notes="GAS-01: seen and heard before entering")
opt(id="SAF-O2-ROOM-OX12", group="o2_room", role="alt", desc="Fixed room O2 monitor, 0-25 %, two relays (OX-6's in-stock sibling)",
    vendor="JMAC Supply", parts="Macurco OX-12", read=R(G, "OX-12"), ship=(0, 10, 15), byu_hours=3, gate={},
    safety_notes="GAS-01/02")
opt(id="SAF-O2-ROOM-ZR", group="o2_room", role="alt",
    desc="Fixed room O2 monitor with a 10-year zirconia sensor, alarms at 19.5 and 18.0 %, built-in 90 dB horn",
    vendor="PureAire", parts="99016", read=R(G, "99016", "PureAire"), ship=(20, 30, 45), byu_hours=3, gate={},
    safety_notes="GAS-01/02; no 2-year sensor swaps", metrics={"sensor_life_yr": 10})
opt(id="SAF-O2-TRACE", group="o2_trace", role="baseline",
    desc="Trace O2 analyzer (ppm) on the chamber exhaust for the laser's O2 permissive", vendor="eBay",
    parts="Alpha Omega Instruments Series 3000 (used)", price=(650, 650, 780), ship=(27.65, 27.65, 40), lead=(5, 8, 12),
    byu_hours=3, gate={}, safety_notes="GAS-06 (software permissive)", metrics={"range": "ppm to 10,000 ppm"},
    status="quote", url="https://www.ebay.com/itm/327057111430", read_utc="2026-12-11T15:42Z",
    notes="parts.csv G5: $650 or best offer + $27.65, last item; eBay returned 403 on 2026-12-12, so not re-read")
opt(id="SAF-O2-TRACE-PUREAIRE", group="o2_trace", role="alt", desc="Trace O2 analyzer 0-1000 ppm, zirconia, KF25 mount, 2 relays",
    vendor="PureAire", parts="99097", read=R(G, "99097"), ship=(20, 30, 45), byu_hours=3, gate={}, safety_notes="GAS-06",
    metrics={"range": "0-1000 ppm", "sensor_life_yr": 10})
opt(id="SAF-O2-TRACE-GPR", group="o2_trace", role="alt", desc="Trace O2 analyzer, 0-10/100/1000 ppm, galvanic cell",
    vendor="Instrumart", parts="AII GPR-1500 GB", read=R(G, "GPR-1500"), ship=(20, 30, 45), byu_hours=3, gate={},
    safety_notes="GAS-06", metrics={"range": "0-10/100/1000 ppm"}, notes="'starting at' price")
opt(id="SAF-O2-PCT-EXH", group="o2_pct", role="baseline",
    desc="Percent-range O2 transmitter on the exhaust: the lid opens only when it reads air", vendor="JMAC Supply",
    parts="Macurco OX-6 (second unit)", read=R(G, "OX-6", "JMAC"), byu_hours=2, gate={},
    safety_notes="NIST AMMT practice (fast-track README §3.7); no gate rule", notes="parts.csv G6")
opt(id="SAF-O2-PCT-SST", group="o2_pct", role="alt", desc="Zirconia O2 sensor board, 0.12-25 %, 4-20 mA (24 VDC)",
    vendor="Digi-Key", parts="SST OXY-LC-A25-455", read=R(G, "OXY-LC"), ship=(8, 10, 15), byu_hours=3, gate={},
    safety_notes="no gate rule")
opt(id="SAF-AR-REG", group="argon_reg", role="baseline",
    desc="Argon regulator (CGA 580, 0-145 psig) and an 86 L/min rotameter", vendor="Baker's Gas + Global Test Supply",
    parts="Harris 25GX 3000540 + Dwyer RMC-104", price=(389.85, 428.55, 467.25), ship=(10, 20, 30), lead=(5, 10, 16),
    byu_hours=1, gate={}, safety_notes="GAS-04: rated for the cylinder and argon",
    status="quote", url="https://www.globaltestsupply.com/product/dwyer-rmc-104-10-inch-scale-flow-meter-40-400-scf",
    read_utc="2026-12-11T15:37Z",
    notes="parts.csv G1b. DK Hardware lists the Harris 3000540 alone at $315.56, 1 in stock (2026-12-12T06:58Z); "
          "no regulator page gave a flow rating at 86-100 L/min")
opt(id="SAF-AR-REG-2STAGE", group="argon_reg", role="alt",
    desc="Two-stage argon regulator, CGA 580, 0-50 psi (steady delivery as the cylinder empties; rotameter as above)",
    vendor="DK Hardware", parts="Miller/Smith 35-50-580", read=R(G, "35-50-580", "DK"), ship=(10, 15, 25), byu_hours=1,
    gate={}, safety_notes="GAS-04")
opt(id="SAF-AR-STAND", group="argon_stand", role="baseline", desc="Gas-cylinder process stand, 2 cylinders, strapped",
    vendor="Justrite", parts="35306", price=(522, 522, 522), ship=(40, 80, 120), lead=(5, 10, 15), byu_hours=1, gate={},
    safety_notes="GAS-04: secured; connect one size-300 at a time (GAS-02)", status="quote",
    url="https://www.justrite.com/gas-cylinder-process-stand-2-cylinder-capacity-steel-35306", read_utc="2026-12-11")
opt(id="SAF-AR-ORIFICE", group="argon_reg", role="alt",
    desc="0.070 in. flow-restrictor orifice after the regulator (about 110 L/min of argon at 50 psig)",
    vendor="O'Keefe Controls", parts="B-70-BR", read=R(G, "B-70-BR"), lead=(5, 10, 20), ship=(8, 10, 15), byu_hours=1,
    safety_pass="no",
    safety_notes="GAS-02: not a release cap. Choked flow scales with inlet pressure, so a failed-open regulator puts "
                 "~2,200 psig on it and it passes ~3,600 L/min; the OX-6 shutoff and one cylinder at a time do the job",
    metrics={"orifice_in": 0.070, "air_slpm_at_50psig": 123, "argon_slpm_at_50psig_est": 110},
    notes="PR 266 SP5 proposed an orifice; argon flow scaled from O'Keefe's air figure (estimate)")
opt(id="SAF-RELIEF", group="argon_relief", role="baseline",
    desc="Passive relief below +20 mbar on the box (relief valve or oil bubbler) and two door toggle clamps",
    vendor="McMaster", parts="(not chosen)", price=(60, 130, 200), ship=(0, 10, 20), lead=(1, 2, 4), byu_hours=1, gate={},
    safety_notes="GAS-05: blocked exhaust takes the box to +22 mbar in 0.23 s", status="estimate",
    notes="parts.csv E6 (McMaster hides prices)")
opt(id="SAF-RELIEF-LINE", group="argon_relief", role="alt",
    desc="3 psig relief valve on the low-pressure line after the regulator", vendor="Global Test Supply",
    parts="Generant VRV-250SS-V-3", read=R(G, "VRV-250SS-V-3"), ship=(8, 12, 18), byu_hours=0.5, safety_pass="no",
    safety_notes="GAS-05 for the box: no. 3 psig is 207 mbar, ten times the box's +20 mbar; it protects the line and "
                 "rotameter only")
opt(id="SAF-HEPA", group="exhaust", role="baseline", desc="Exhaust HEPA housing and element", vendor="McMaster",
    parts="5169K72 + 9179K14", price=(156.57, 180.94, 205.30), ship=(0, 10, 20), lead=(1, 2, 4), byu_hours=1, gate={},
    safety_notes="GAS-07; housing max 18 scfm (510 L/min) per McMaster's table", status="quote", read_utc="2026-11-17",
    notes="parts.csv G4; McMaster hid the price on 2026-12-12")
opt(id="SAF-HEPA-CAP", group="exhaust", role="alt", desc="HEPA capsule filter, 99.97 % at 0.3 µm, 1/2 in. barbs",
    vendor="Krackeler Scientific", parts="Whatman HEPA-CAP 75 (6702-7500)", read=R(G, "6702-7500"), ship=(10, 15, 25),
    byu_hours=0.5, gate={}, safety_notes="GAS-07 if its flow rating covers 86 L/min (not on the page)",
    notes="Krackeler says its prices are being revised")
opt(id="SAF-EXHAUST-RUN", group="exhaust", role="baseline",
    desc="Facilities runs the building exhaust (already close by in CB 154) to the machine's exhaust port",
    vendor="BYU Physical Facilities", parts="(work order)", price=(300, 800, 2000), taxable=False, lead=(14, 28, 42),
    byu_hours=1, gate={}, safety_notes="GAS-03: the purge argon leaves the room", status="estimate",
    notes="estimate; day0/cb154-facility.md: exhaust is near but must be run to each machine")

# ================================================================== CB 154 and the lab already have ==============
opt(id="SAF-GLOVEBOX-LAB", group="glovebox", role="have",
    desc="The lab's LC Technology single-user glovebox in CB 154 (inert gas >= 99.995 % at 60 psi)", vendor="(in CB 154)",
    parts="LC Technology glovebox", price=(0, 0, 0), lead=(0, 0, 0), gate={}, safety_notes="POW-03: powder loading and unloading",
    status="datasheet", notes="day0/cb154-facility.md; check it is free for this machine's powder")
opt(id="SAF-VAC-LAB", group="vacuum", role="have",
    desc="CB 154's explosion-proof vacuum on its own 1PA-4 circuit and a 35 CFM air line", vendor="(in CB 154)",
    parts="(installed under R4939)", price=(0, 0, 0), lead=(0, 0, 0), gate={},
    safety_notes="POW-05 if its label lists Class II Div 1 Group E (aluminum) or it is a wet separator; check the label",
    status="datasheet", notes="day0/cb154-facility.md")
opt(id="SAF-AIR-LINE", group="vacuum", role="have", desc="CB 154's compressed-air line, 35 CFM at 80-100 psi, 1/2 in.",
    vendor="(in CB 154)", parts="(R4939)", price=(0, 0, 0), lead=(0, 0, 0), safety_pass="na",
    safety_notes="runs the lab's vacuum; too small for Dynabrade's 61496 (110 CFM)", status="datasheet",
    notes="day0/cb154-facility.md")
opt(id="SAF-CYL-RACKS", group="argon_stand", role="have",
    desc="Cylinder racks from the atomizer's work order, if one place is free", vendor="(in CB 154)", parts="(R4939)",
    price=(0, 0, 0), lead=(0, 0, 0), byu_hours=0.5, gate={}, safety_notes="GAS-04", status="datasheet",
    notes="day0/cb154-facility.md; would replace SAF-AR-STAND")
opt(id="SAF-ENCLOSURE-AIR", group="room", role="have",
    desc="The ~1,300 ft³ containment enclosure's dehumidifier air, 337-391 CFM through MERV 13 (15-18.5 ACH)",
    vendor="(in CB 154)", parts="(R4939)", price=(0, 0, 0), lead=(0, 0, 0), safety_pass="na",
    safety_notes="not argon dilution unless Facilities confirms fresh air: one size-300 cylinder into 37 m³ is 16.1 % O2 "
                 "(nhz.py §E), so keep the cylinders, and the machine unless confirmed, outside the enclosure",
    status="datasheet", notes="day0/cb154-facility.md")

# ================================================================== POWDER =========================================
opt(id="SAF-GLOVEBOX-CLEATECH", group="glovebox", role="alt",
    desc="Static-dissipative PVC glovebox with airlock, argon purge, two 8 in. ports (if the lab's is not free)",
    vendor="Cleatech", parts="2100 series, static-dissipative PVC + airlock", read=R(G, "2100 series"),
    price=(3323, 3323, 3323), ship=(150, 250, 400), byu_hours=3, gate={},
    safety_notes="POW-03/04: static-dissipative walls for aluminum powder (the $1,556 acrylic version charges up)",
    notes="purge only, ~1 % O2 at best")
opt(id="SAF-GLOVEBOX-CS", group="glovebox", role="alt", desc="Compact purge glovebox, 30 L airlock", vendor="ConductScience",
    parts="CS-USA-GLOVEBOX-S", read=R(G, "CS-USA-GLOVEBOX-S"), ship=(150, 250, 350), byu_hours=3, gate={},
    safety_notes="POW-03; wall material not stated, so bond the powder containers", notes="shipping at most $350 by e-mail quote")
opt(id="SAF-GLOVEBAG", group="glovebox", role="alt", desc="Polyethylene glove bag, 27 x 17 x 12 in., for occasional transfers",
    vendor="Thermo Fisher Scientific", parts="092717.LK", read=R(G, "092717.LK"), lead=(5, 10, 15), ship=(10, 15, 25),
    byu_hours=1, gate={"powder": {"handling": "glove_bag"}},
    safety_notes="POW-03 under argon with the container bonded; insulating film, so not for routine sieving")
opt(id="SAF-VAC-5572N116", group="vacuum", role="alt",
    desc="Air-powered vacuum listed Class II Div 1 Groups E, F, G", vendor="McMaster", parts="5572N116",
    price=(3189.78, 3189.78, 3189.78), ship=(0, 40, 80), lead=(1, 3, 7), byu_hours=1, gate={}, safety_notes="POW-05",
    status="quote", read_utc="2026-11-17", notes="PR 266 SP23; McMaster's page was empty (JavaScript) on 2026-12-12; "
                                                    "check its air use against the 35 CFM line")
opt(id="SAF-VAC-DYNA-AIR", group="vacuum", role="alt",
    desc="Pneumatic immersion (wet) vacuum for combustible metal dust, HEPA H14", vendor="National Industrial",
    parts="Dynabrade 61496", read=R(G, "61496"), lead=(14, 21, 35), ship=(50, 100, 150), byu_hours=1,
    gate={"powder": {"vacuum": "wet_separator"}},
    safety_notes="POW-05: Class II Div 1 E/F/G, names aluminum; needs 110 CFM at 90 psi (CB 154's line gives 35)",
    notes="ships from factory: lead estimated")
opt(id="SAF-VAC-DYNA-120V", group="vacuum", role="alt", desc="Electric (120 V) immersion vacuum for combustible metal dust",
    vendor="A&M Industrial", parts="Dynabrade 61495", read=R(G, "61495"), ship=(50, 100, 150), byu_hours=1,
    gate={"powder": {"vacuum": "wet_separator"}}, safety_notes="POW-05: Class II Div 1 E/F/G")
opt(id="SAF-CLASSD", group="class_d", role="baseline", desc="Class D extinguisher, sodium chloride, 30 lb", vendor="McMaster",
    parts="6435T23", price=(920.22, 920.22, 920.22), ship=(0, 30, 60), lead=(1, 3, 5), byu_hours=0.5, gate={},
    safety_notes="POW-06: within 75 ft; check its label names powdered aluminum", status="quote",
    url="https://www.mcmaster.com/6435T23/", read_utc="2026-12-11T15:38Z",
    notes="parts.csv S3: 'Delivers Tuesday'; McMaster hid the price on 2026-12-12")
opt(id="SAF-CLASSD-ULINE", group="class_d", role="alt", desc="Class D extinguisher, sodium chloride, 30 lb", vendor="Uline",
    parts="S-25948", read=R(G, "S-25948"), ship=(30, 60, 100), byu_hours=0.5, gate={},
    safety_notes="POW-06; brand not named on the page, so check the label names powdered aluminum",
    notes="hazmat shipping extra (estimated)")
opt(id="SAF-CLASSD-B570", group="class_d", role="alt", desc="Amerex B570 Class D extinguisher, 30 lb (Super D, NaCl)",
    vendor="Safety Emporium", parts="09590 (Amerex B570)", read=[R(G, "09590"), R(G, "AF559")], price=(1152, 1525, 1525),
    ship=(40, 40, 40), lead=(3, 5, 26), byu_hours=0.5, gate={},
    safety_notes="POW-06: Safety Emporium's page names powdered aluminum", notes="low = Darley at $1,152, ships in 3 weeks")
opt(id="SAF-CLASSD-PAIL", group="class_d", role="alt", desc="Ansul Super D Class D agent, 50 lb pail, applied with a scoop",
    vendor="Safety Emporium", parts="09530", read=R(G, "09530"), ship=(20, 20, 20), lead=(5, 8, 14), byu_hours=0.5,
    safety_pass="yes", safety_notes="POW-06 supplement: names powdered aluminum; beside the extinguisher, not instead of it")
opt(id="SAF-SAND", group="class_d", role="baseline", desc="Covered steel pail of dry sand by the machine", vendor="Uline + Lowe's",
    parts="Uline S-20030GR pail x 3 (minimum order) + S-21135 lever-lock lid x 3 + 2 x 50 lb dried play sand",
    read=[R(X, "S-20030GR"), R(X, "S-21135"), R(X, "Quikrete")], price=(3 * 15 + 3 * 11 + 2 * 5.98,) * 3,
    ship=(10, 20, 35), byu_hours=0.5, gate={}, safety_notes="POW-06",
    notes="PR 266 SP21; the other two pails serve the bag-out kit (SAF-BAGOUT); shipping estimated")
opt(id="SAF-BOND", group="bonding", role="baseline",
    desc="Bonding and grounding: three 10 ft coiled bonding wires with clamps, a bus bar and a continuity tester",
    vendor="Global Industrial + (tester)", parts="Justrite 08496 x 3 + 1-ohm continuity tester", read=R(G, "08496"),
    price=(3 * 57.56 + 100, 3 * 57.56 + 150, 3 * 57.56 + 250), ship=(10, 15, 30), byu_hours=3, gate={}, safety_notes="POW-04",
    notes="tester and bus bar estimated (PR 266 SP26)")
opt(id="SAF-BAGOUT", group="bonding", role="baseline",
    desc="Filter-change bag-out kit: conductive bags, butyl gloves, a non-sparking scoop; the transfer can is a SAF-SAND pail",
    vendor="(several)", parts="(kit)", price=(150, 225, 300), lead=(1, 4, 7), byu_hours=1, gate={}, safety_notes="POW-08",
    status="estimate",
    notes="PR 266 SP27. Search snippets (unverified; Zoro returned 403 and Airgas hides prices): 4 mil black conductive "
          "bags $47-100 per 100, Showa 874 butyl gloves $37-49 a pair, an Ampco aluminum scoop $159")
opt(id="SAF-RESP", group="ppe", role="baseline", desc="Full-facepiece respirator (medium) with a pair of P100 filters",
    vendor="Global Industrial", parts="3M 6800 + 3M 2091", read=[R(G, "7000002030"), R(G, "7000051991")], ship=(0, 10, 15),
    byu_hours=1, gate={}, safety_notes="POW-09 (with fit testing in BYU's respirator program)")
opt(id="SAF-FR", group="ppe", role="baseline", desc="Flame-resistant coveralls and heat-resistant gloves, for two operators",
    vendor="Uline", parts="S-25126 FR coveralls (NFPA 2112) x 2 + Showa 8814 Charguard gloves (500 F) x 2 pairs",
    read=[R(X, "S-25126-L"), R(X, "S-13387L")], price=(2 * 95 + 2 * 18,) * 3, ship=(10, 15, 25), gate={},
    safety_notes="POW-08 change-outs",
    notes="PR 266 SP29 asks for Nomex-class; this is FR cotton meeting NFPA 2112, which is the flash-fire standard either "
          "way; shipping estimated")

# ================================================================== approvals and services ========================
opt(id="SAF-FIELD-EVAL", group="approval", role="fix",
    desc="Field evaluation of the assembled machine by an approved agency (IFC 2024 §319.3.2), requested after assembly",
    vendor="(an NRTL's field-evaluation service)", parts="(service)", price=(2500, 6000, 20000), taxable=False,
    lead=(14, 28, 84), byu_hours=8, gate={"powder": {"listing": "field_evaluation"}}, safety_notes="POW-11, ELE-08",
    status="estimate",
    notes="estimate; days counted from assembly (gate FIELD_EVAL 2/4/12 weeks). A university procurement page priced one "
          "at about $2,500 (search snippet, unverified); Edison's practice-based estimate is $5,000-25,000+ and 4-12 weeks "
          "(no source found); UL publishes no price or duration")
opt(id="SAF-FIELD-EVAL-PREBOOKED", group="approval", role="alt",
    desc="The same field evaluation, with documents sent and the visit booked during procurement for the week after assembly",
    vendor="(an NRTL's field-evaluation service)", parts="(service)", price=(2500, 6000, 20000), taxable=False,
    lead=(4, 11, 42), byu_hours=10, gate={"powder": {"listing": "field_evaluation", "field_eval_prebooked": True}},
    safety_notes="POW-11, ELE-08", status="estimate",
    notes="estimate; days counted from assembly (gate FIELD_EVAL_PREBOOKED 0.5/1.5/6 weeks): label on site if it passes")
opt(id="SAF-DHA-OUTSIDE", group="approval", role="alt",
    desc="Dust hazard analysis by an outside engineering firm, if EHS can't do it in house (NFPA 660)",
    vendor="(process-safety consultant)", parts="(service)", price=(5000, 10000, 30000), taxable=False, lead=(14, 42, 84),
    byu_hours=6, gate={"powder": {"dha": "done"}}, safety_notes="POW-01", status="estimate",
    notes="estimate from Edison's answer (practice-based, no source)")
opt(id="SAF-POWDER-TEST", group="approval", role="alt",
    desc="Combustibility tests of the AlSi10Mg powder (Kst/Pmax, MIE, LOC) if the Fire Marshal won't accept published data",
    vendor="(dust-testing lab)", parts="(service)", price=(2000, 5000, 15000), taxable=False, lead=(21, 42, 70), byu_hours=2,
    gate={"powder": {"powder_tested": "done"}}, safety_notes="POW-02 (IFC §319.3.4)", status="estimate",
    notes="estimate; Edison: 'several thousand to tens of thousands of dollars', 3-10+ weeks (no source)")
opt(id="SAF-CIRCUIT-NEW", group="approval", role="fix",
    desc="A new 120 V 20 A branch circuit in CB 154 by Facilities (revision to R4939), for the non-laser loads",
    vendor="BYU Physical Facilities", parts="(work order)", price=(800, 1500, 3000), taxable=False, lead=(14, 28, 56),
    byu_hours=1, gate={}, safety_notes="ELE-01/02", status="estimate", notes="estimate")


# ------------------------------------------------------------------------------------------------------------------
_AREA_OF_KEY = {"laser": "laser", "enclosure": "laser", "interlocks": "laser", "service": "laser", "gas": "gas",
                "room": "gas", "powder": "powder", "electrical": "electrical"}


def _verdict(o: dict) -> tuple[str, str, dict | None]:
    """safety_pass from the gate for rows with changes; the rows' own judgement otherwise."""
    if o["gate"] is None:
        return o["safety_pass"] or "na", "", None
    r = gate.check(gate.with_changes(o["gate"]))
    touched = sorted({_AREA_OF_KEY[k] for k in o["gate"] if k in _AREA_OF_KEY}, key=gate.AREAS.index) or list(gate.AREAS)
    failed = [f"{f['rule']}: {f['why']}" for a in touched for f in r["areas"][a]["failed"]]
    ok = not failed
    res = {"changes": o["gate"], "areas": touched, "pass": ok, "failed": failed}
    return ("yes" if ok else "no"), ("" if ok else " | gate: " + "; ".join(failed)), res


def _row(o: dict, sp: str, extra: str) -> dict:
    q = o["qty"]
    lo, ex, hi = (p * q for p in o["price"])
    t = (1 + TAX) if o["taxable"] else 1.0
    sl, se, sh = o["ship"]
    return {
        "option_id": o["id"], "area": "safety", "description": o["desc"], "vendor": o["vendor"], "part_numbers": o["parts"],
        "qty": q, "cost_low_usd": round(lo * t + sl, 2), "cost_exp_usd": round(ex * t + se, 2),
        "cost_high_usd": round(hi * t + sh, 2), "lead_days_low": o["lead"][0], "lead_days_exp": o["lead"][1],
        "lead_days_high": o["lead"][2], "byu_hours": o["byu_hours"], "safety_pass": sp,
        "safety_notes": o["safety_notes"] + extra,
        "function_metrics": json.dumps(dict(o["metrics"], group=o["group"], role=o["role"]), ensure_ascii=False),
        "status": o["status"], "source_url": o["url"], "read_utc": o["read_utc"], "notes": o["notes"],
    }


def _bundle(rows: list[dict], sel_opts: list[dict]) -> dict:
    ids = {o["id"] for o in sel_opts}
    sel = [r for r in rows if r["option_id"] in ids]
    return {
        "cost_usd": [round(sum(float(r[c]) for r in sel), 2) for c in ("cost_low_usd", "cost_exp_usd", "cost_high_usd")],
        "lead_days_max": [max(int(r[c]) for r in sel) for c in ("lead_days_low", "lead_days_exp", "lead_days_high")],
        "longest_lead_option": max(sel, key=lambda r: int(r["lead_days_exp"]))["option_id"],
        "byu_hours": round(sum(float(r["byu_hours"]) for r in sel), 1),
        "all_pass": all(r["safety_pass"] in ("yes", "na") for r in sel),
        "options": [r["option_id"] for r in sel],
    }


def main():
    ids = [o["id"] for o in OPTIONS]
    assert len(ids) == len(set(ids)), "duplicate option ids"
    rows, gate_log = [], {}
    for o in OPTIONS:
        sp, extra, res = _verdict(o)
        if o["safety_pass"] and o["gate"] is not None and o["safety_pass"] != sp:
            raise SystemExit(f"{o['id']}: stated {o['safety_pass']} but the gate says {sp}")
        rows.append(_row(o, sp, extra))
        if res:
            gate_log[o["id"]] = res
    with open(HERE / "options.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    out = HERE / "out"
    os.makedirs(out, exist_ok=True)
    with open(out / "option-gate.json", "w") as fh:
        json.dump({"gate_version": gate.GATE_VERSION, "options": gate_log}, fh, indent=1)
    by_role = lambda *roles: [o for o in OPTIONS if o["role"] in roles]
    sums = {"note": "sums of options.csv rows (tax and shipping included); lead_days_max is the longest single item; "
                    "other_area rows (beam dumps) are excluded",
            "as_drawn": _bundle(rows, by_role("baseline")),
            "baseline_with_fixes": _bundle(rows, by_role("baseline", "fix")),
            "parts_only_with_fixes": _bundle(rows, [o for o in by_role("baseline", "fix")
                                                    if o["group"] != "approval" and o["id"] != "SAF-EXHAUST-RUN"])}
    # Swaps: each FT-1 or fix row and the rows that can stand in for it (same job, gate-checked). Pick the cheapest
    # passing row, or the fastest, per slot; the rest of the bundle is unchanged.
    swaps = {"SAF-SW-D4NS": ["SAF-SW-INCH", "SAF-SW-RFID", "SAF-SW-LOCK"],
             "SAF-RELAY-G9SE": ["SAF-RELAY-DOLD", "SAF-RELAY-SCR21", "SAF-CTRL-SC10"],
             "SAF-WIN-CAM": ["SAF-WIN-KENTEK", "SAF-WIN-LS11", "SAF-WIN-LSI438", "SAF-WIN-KG5", "SAF-WIN-FILM"],
             "SAF-EYEWEAR": ["SAF-EYEWEAR-NYG3", "SAF-EYEWEAR-MSE", "SAF-EYEWEAR-IPG", "SAF-EYEWEAR-OD5"],
             "SAF-O2-ROOM": ["SAF-O2-ROOM-OX12", "SAF-O2-ROOM-ZR"],
             "SAF-O2-TRACE": ["SAF-O2-TRACE-PUREAIRE", "SAF-O2-TRACE-GPR"],
             "SAF-O2-PCT-EXH": ["SAF-O2-PCT-SST"],
             "SAF-AR-STAND": ["SAF-CYL-RACKS"],
             "SAF-HEPA": ["SAF-HEPA-CAP"],
             "SAF-CLASSD": ["SAF-CLASSD-ULINE", "SAF-CLASSD-B570"],
             "SAF-FIELD-EVAL": ["SAF-FIELD-EVAL-PREBOOKED"]}
    by_id = {r["option_id"]: r for r in rows}
    base_ids = [o["id"] for o in by_role("baseline", "fix")]
    for name, key in (("cheapest_passing", lambda r: (float(r["cost_exp_usd"]), int(r["lead_days_exp"]))),
                      ("fastest_passing", lambda r: (int(r["lead_days_exp"]), float(r["cost_exp_usd"])))):
        picked, chosen = [], {}
        for oid in base_ids:
            cands = [by_id[x] for x in [oid] + swaps.get(oid, []) if by_id[x]["safety_pass"] in ("yes", "na")]
            best = min(cands, key=key)
            picked.append(next(o for o in OPTIONS if o["id"] == best["option_id"]))
            if best["option_id"] != oid:
                chosen[oid] = best["option_id"]
        sums[name] = _bundle(rows, picked)
        sums[name]["swaps"] = chosen
        sums[name]["note"] = ("SAF-CYL-RACKS assumes a free place in the atomizer's racks; SAF-WIN-LSI438 has no power "
                              "rating, so it needs the baffle like the NoIR window")
    with open(out / "bundles.json", "w") as fh:
        json.dump(sums, fh, indent=1)
    n_read = sum(1 for o in OPTIONS if o["status"] == "quote")
    print(f"{len(rows)} options ({n_read} priced from a read) -> options.csv; gate checks -> out/option-gate.json")
    for k in ("as_drawn", "baseline_with_fixes", "parts_only_with_fixes", "cheapest_passing", "fastest_passing"):
        b = sums[k]
        print(f"  {k}: ${b['cost_usd']}, lead {b['lead_days_max']} d ({b['longest_lead_option']}), "
              f"{b['byu_hours']} h, all pass {b['all_pass']}")
    print("  safety_pass = no:", [r["option_id"] for r in rows if r["safety_pass"] == "no"])


if __name__ == "__main__":
    main()
