"""options.csv for the chamber-and-frame Pareto study (issue #387): one row per architecture, costed all-in.

Each row is a complete chamber and head mount: the enclosure with its door or lid, closures and relief, the window and
its seat, the beam tube from the lens to the window, the enclosure's own feedthroughs (glands, diffuser, vent, KF ports)
and the frame or riser that carries the scan head. It leaves out the laser, scan head, bed, recoater, gas supply and O2
analyzers (other areas). Every cost item carries its source: a price read (vendor page, with its UTC time), a row of
desktop-lpbf/fast-track/parts.csv or quotes/quotes.csv, or an estimate (labeled). Totals add shipping (estimate where the
listing doesn't show it) and Provo sales tax at 7.45 % (lean/README.md).

Metrics come from this folder's simulations (out/lid_fea.json, out/purge0d.json, out/frame_fea.json), from the repo's
own simulations (analysis/out/fea/struct-joints.json via analysis/out/configurations/README.md), or are labeled estimates.

Run:  /tmp/venv/bin/python desktop-lpbf/pareto/chamber/sim/options.py     -> options.csv, out/options_table.md
"""
from __future__ import annotations

import csv
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "out"
TAX = 0.0745
REL_ATTR = "relief"

LID = json.loads((OUT / "lid_fea.json").read_text())
PURGE = json.loads((OUT / "purge0d.json").read_text())["options"]
FRAME = json.loads((OUT / "frame_fea.json").read_text()) if (OUT / "frame_fea.json").exists() else {}
SAFETY = json.loads((OUT / "safety_check.json").read_text())["options"] if (OUT / "safety_check.json").exists() else {}

RELIEF_SET_MBAR = 20.0      # parts.csv E6 (FT-1T3): passive relief passing 100 std L/min under +20 mbar, shut while lasing
SEAL_NEEDED_MBAR = 1.5 * RELIEF_SET_MBAR


def it(name, low, exp, high, src, status="quote"):
    return dict(name=name, low=low, exp=exp, high=high, src=src, status=status)


# ------------------------------------------------------------------ shared items
WIN100 = it("window Edmund #29-606 Ø100 x 5 fused silica + 2 cover slides (parts.csv L8b)", 1040.96, 1095.47, 1149.98,
            "parts.csv L8b (Edmund list $905, read 2026-12-09/11)", "quote")
WIN50 = it("window Edmund #38-990 Ø50.8 x 9.53 fused silica + 2 cover slides (parts.csv L8)", 345.0, 395.0, 445.0,
           "parts.csv L8 (Edmund $295, read 2026-12-11)", "quote")
STACK100 = it("window stack MK-02a-e, laser-cut 6061 layers (OSH Cut Standard to Priority Rush, or Xometry CNC)", 231.6, 389.6, 1000.0,
              "quotes/quotes.csv MK-02 rows (OSH Cut API 2026-12-11); high: machined", "quote")
STACK50 = it("window stack for the Ø50.8 window (MK-02g-j class, laser-cut layers)", 150.0, 250.0, 700.0,
             "estimate scaled from the MK-02 quotes", "estimate")
TUBE_SPLIT = it("beam tube MK-10 (lens collar + two half-shells that slide apart when the lid opens) and its interlock tongue switch",
                400.0, 800.0, 1300.0, "quotes.csv MK-10c SendCutSend CNC $715.28 (2026-12-11) + parts.csv S5 $55.42 a switch; rest estimate", "estimate")
TUBE_FIXED = it("beam tube, fixed: stock 4 in. 6061 tube cut to length with two laser-cut flanges (bolted, tool to remove)",
                120.0, 220.0, 450.0, "estimate (Speedy Metals 4 in. OD tube $53.89 for 12 in., parts.csv F1t)", "estimate")
LIDSW = it("lid or door interlock: Omron D4NS-2CF + D4DS-K1 key and a bent bracket", 55.42, 70.0, 90.0, "parts.csv S5 (Digi-Key via TrustedParts 2026-12-11)", "quote")
RELIEF = it("passive relief valve set at +20 mbar (or an oil bubbler)", 60.0, 120.0, 200.0, "parts.csv E6 (estimate; McMaster needs a login)", "estimate")
PURGEPORTS = it("purge diffuser low on a wall and a vent with a ball valve at the top (2 bulkheads)", 80.0, 130.0, 190.0, "parts.csv G9 (estimate)", "estimate")
GLANDS = it("IP68 cable glands and blanking plugs for heaters, thermocouples, the stage cable", 40.0, 80.0, 150.0, "parts.csv H3/E8 (estimate)", "estimate")
G3 = it("scan-head frame g3, 80/20 30-series + 45-series posts (parts.csv E4)", 1000.0, 1250.0, 1500.0, "parts.csv E4 (80/20 list prices)", "quote")
G4B = it("g4b additions: lower front and back diagonals, a second bracket at each brace end, 1/2 in. foot plates (laser-cut) and anchors",
         150.0, 280.0, 450.0, "80/20 30-3030 $0.0181/mm, 30-4302 $5.25, 30-4336 $11.16 (8020.net 2026-12-12 07:00Z) + estimate for plates", "estimate")
WELDED = it("g4b-geometry gantry as an outsourced steel weldment (2 x 2 in. tube, welded, painted), bolted to the bench",
            1500.0, 2500.0, 4000.0, "estimate (no quote: welding needs a person's quote at Xometry, Protolabs or a local shop)", "estimate")
RISER = it("closed head riser: four 1/2 in. 6061 walls and a 1/2 in. head plate, laser-cut and tapped, plus 8 angle brackets",
           250.0, 420.0, 900.0, "estimate from the MK-02/MK-01 OSH Cut quotes (1/2 in. 6061, 2026-12-11); to be re-quoted", "estimate")


def tax_ship(items, ship):
    goods = [sum(i[k] for i in items) for k in ("low", "exp", "high")]
    return [round((g + s) * (1 + TAX), 2) for g, s in zip(goods, ship)], goods


def purge(key):
    p = PURGE[key]
    return dict(purge_to_1000ppm_min=round(p["t1000_min"]["expected"], 1),
                purge_to_1000ppm_range_min=[round(p["t1000_min"]["low"], 1), round(p["t1000_min"]["high"], 1)],
                purge_to_100ppm_min=round(p["t100_min"]["expected"], 1), purge_flow_L_min=p["q_L_min"],
                argon_per_purge_L=round(p["argon_L_to_1000"]["expected"]), gas_volume_L=p["gas_L"],
                purge_status=p.get("status", "estimate"),
                **({"pump_purge_2_cycles": f"{p['pump_purge']['t_min']:.1f} min, {p['pump_purge']['argon_L']:.0f} L, ~2 ppm (estimate)"} if p.get("pump_purge") else {}),
                **({"leak_floor_ppm_at_27_L_min": [round(v, 1) for v in p["leak_floor_ppm_27Lmin"]]} if p.get("leak_floor_ppm_27Lmin") else {}))


def frame(geom, case="middle", fh=True):
    """Mode 1 of a run. A mode under 1 Hz is a solver artifact (one portal run returned a 0 Hz mode at a wall corner that
    the same model with the lighter head doesn't have), so it is skipped."""
    for h in (12, 14, 10, 13):
        r = FRAME.get(f"{geom}_{case}_{'fullhead' if fh else 'head'}_h{h}")
        if r:
            return round([f for f in r["freqs_hz"] if f > 1.0][0], 1)
    return None


def frame_range(geom):
    vals = {c: frame(geom, c, True) for c in ("soft", "middle", "stiff")}
    head = frame(geom, "middle", False)
    return vals, head


# ------------------------------------------------------------------ closures: allowable load per clamp, to cap the seal limit
CLAMP_ALLOW_N = {   # (allowable N per clamp, basis); the cap is where the most loaded clamp reaches it (linear in pressure)
    "saginaw_latch": (300.0, "estimate: Saginaw quarter-turn latch, no published rating"),
    "nema_clamp": (500.0, "estimate: screw clamp on a stock NEMA 4X door, no published rating"),
    "toggle_207U": (834.0, "DESTACO 207-U 375 lbf holding capacity (vendor page 2026-12-12) with a factor of 2"),
    "knob_1_4_20": (2000.0, "estimate: 1/4-20 knob screw, grade 5 proof load about 9.4 kN, factor 4.7"),
}


def lid(name, clamp=None):
    """(capped seal limit, uncapped, basis) in mbar from out/lid_fea.json."""
    r = LID.get(name)
    if not r:
        return None, None, ""
    if r["line_open_when_latched_mm"] > 0:
        return 0.0, 0.0, f"lid_fea {name}: the gasket is open {r['line_open_when_latched_mm']:.0f} mm along its line when latched"
    p = r["seal_limit_mbar"]
    if not clamp:
        return p, p, f"lid_fea {name}"
    allow, basis = CLAMP_ALLOW_N[clamp]
    nc = r["clamps"]
    caps = []
    for f0, f50 in zip(r["clamp_load_closed_N"][:nc], r["clamp_load_p50_N"][:nc]):
        if f50 > f0:
            caps.append(50.0 * (allow - f0) / (f50 - f0))
    cap = min(caps) if caps else math.inf
    return min(p, cap), p, (f"lid_fea {name}: gasket {p:,.0f} mbar; capped at {cap:,.0f} mbar where the most loaded clamp reaches {allow:.0f} N ({basis})"
                            if cap < p else f"lid_fea {name}: gasket {p:,.0f} mbar (clamps below {allow:.0f} N: {basis})")


# ------------------------------------------------------------------ more shared items
G4B_WIDE = it("g4b gantry lengthened for a 20x16 box (about 100 mm longer cross-beams and rails)", 1250.0, 1600.0, 2000.0,
              "estimate scaled from parts.csv E4 and the g4b additions", "estimate")
WELDED_WIDE = it("welded steel gantry (g4b geometry) widened for a 20x16 box, bolted to the bench", 1700.0, 2800.0, 4500.0,
                 "estimate (no weld-shop quote)", "estimate")
ADAPTER_ISO100 = it("laser-cut 6061 adapter ring holding the Ø100 window on an ISO-K 100 port with claw clamps and an FKM O-ring", 150.0, 250.0, 450.0,
                    "estimate from the MK-02 OSH Cut quotes", "estimate")
KF_FEED = it("KF-25 feedthroughs: 2 multi-pin electrical, argon in, exhaust, O2 sample (parts.csv E5)", 300.0, 500.0, 700.0, "parts.csv E5 (estimate)", "estimate")
CUBE_KIT = it("Ideal Vacuum 12 in. aluminum cube: frame P107540, 5 blank plates, 2 hinges, 4 knobs, hardware kit (parts.csv E2)", 9083.21, 9300.0, 9500.0,
              "parts.csv E2 (frame $6,030.99 on sale, 'Available Now 14', re-read 2026-12-12 07:0xZ; plates and kit 2026-11/12)", "quote")
MK13 = it("cube top plate MK-13 (window seat and riser bolt pattern), CNC from a blank (outsourced)", 300.0, 500.0, 900.0,
          "estimate (FT-1V CAD #350; not quoted here)", "estimate")
DOOR_CLAMPS6 = it("6 DESTACO 207-U toggle clamps (375 lbf) and their brackets", 127.74, 160.0, 220.0, "DESTACO 207-U $21.29 each (vendor page 2026-12-12 07:0xZ)", "quote")
SPONGE = it("closed-cell silicone sponge strip 12.7 x 6.35 mm, PSA, 10 yd", 40.0, 60.0, 90.0, "CS Hyde about $60 per 10 yd (vendor page 2026-12-12)", "quote")
FLATLID_9P5 = it("flat lid 400 x 340 x 9.5 mm 6061, laser-cut with the Ø94 window bore and clamp holes (OSH Cut class)", 120.0, 200.0, 350.0,
                 "estimate from the MK-02/MK-01 OSH Cut quotes; to be quoted", "estimate")
TUB = it("sheet tub 360 x 300 x 230 mm inside, 1.9 mm 304, laser-cut and bent (OSH Cut or SendCutSend), corner seams sealed at BYU", 150.0, 300.0, 600.0,
         "estimate; to be quoted through the OSH Cut API", "estimate")
WELDBOX = it("welded 304 box 400 x 320 x 260 mm with a 6 mm top plate and front door flange (outsourced weldment)", 1500.0, 2500.0, 4000.0,
             "estimate (no quote: a weldment needs a manual quote)", "estimate")
FRONT_DOOR = it("front door: 9.5 mm 6061 plate, 2 hinges, 4 toggle clamps, sponge gasket", 220.0, 330.0, 500.0, "estimate (DESTACO 207-U $21.29 each, read 2026-12-12)", "estimate")
PANEL_BOX = it("80/20 panel box 460 x 380 x 330 mm: 30-series frame, 6.35 mm 6061 panels in the slots with gasket, front door on 2 hinges with 4 latches, sealant", 900.0, 1400.0, 2100.0,
               "80/20 30-3030 $0.0181/mm, 30-4302 $5.25, 2829 door seal $1.82/ft (8020.net 2026-12-12 07:0xZ); panels estimate", "estimate")
BRIDGE = it("bridge: 4 post stubs, 2 30-6060-class beams and a 12.7 mm head plate (laser-cut, tapped)", 300.0, 450.0, 700.0, "estimate (80/20 list prices + OSH Cut class plate)", "estimate")


# The portal's plates, priced at SendCutSend's instant pricing (app.sendcutsend.com: DXF upload, material, thickness; no
# login, no cart) from cad/out/ on 2026-12-12. Every plate read "Arrives as soon as: Tue, Dec 15"; shipping is free in
# the US over $39 (sendcutsend.com). The side walls are priced at qty 2 (the page's "2 = $x/ea"), the rest at qty 1.
SCS = "SendCutSend instant pricing (app.sendcutsend.com, no login, no cart)"
PORTAL_QUOTES = {   # walls: (side each at qty 2, back, front frame), head plate (1/2 in. 6061, sized to span the walls), read UTC
    "al13": dict(walls="1/2 in. (12.7 mm) 6061-T6", side=382.29, back=524.23, front=487.27, head=471.90, head_mm="478.4 x 452.7", kg=36.5,
                 read="2026-12-12 08:40-08:43Z"),
    "al10": dict(walls="3/8 in. (9.53 mm) 6061-T6", side=258.97, back=357.40, front=342.72, head=468.59, head_mm="472.1 x 452.7", kg=29.0,
                 read="2026-12-12 09:00-09:04Z"),
    "st6": dict(walls="1/4 in. (6.35 mm) A36/1008 mild steel, HRPO", side=121.70, back=168.13, front=139.63, head=465.19, head_mm="465.7 x 452.7", kg=50.0,
                read="2026-12-12 08:56-09:05Z"),
    "st5": dict(walls="3/16 in. (4.76 mm) A36/1008 mild steel, HRPO", side=89.10, back=146.26, front=103.41, head=465.19, head_mm="465.7 x 452.7 (the 6.35 mm walls' plate)",
                kg=None, read="2026-12-12 08:58-09:05Z"),
}

PORTAL_TAPPED = {   # the drilled sets (cad/out/ch16/, ch18/), every hole M8 x 1.25 tapped by SendCutSend: side each at qty 2, back, front, head; read UTC
    "al10": dict(set="ch16", side=310.47, back=429.74, front=414.96, head=525.82, untapped=1837.88, taps=134, wall_taps=28, head_taps=22, kg=28.8, arrives="Wed, Dec 16", read="2026-12-12 10:30-10:37Z"),
    "st6": dict(set="ch18", side=155.06, back=215.01, front=186.38, head=522.42, untapped=1080.35, taps=134, wall_taps=28, head_taps=22, kg=49.7, arrives="Wed, Dec 16", read="2026-12-12 10:30-10:37Z"),
}


def portal_item(v):
    q = PORTAL_QUOTES[v]
    t = PORTAL_TAPPED.get(v)
    if t:
        tot = round(2 * t["side"] + t["back"] + t["front"] + t["head"], 2)
        return it(f"portal plates, laser-cut and tapped at SendCutSend from cad/out/{t['set']}/ (cad/portal_plates.py): 2 side walls 606.6 x 452.7 "
                  f"with a 200 x 220 feedthrough opening each, a back wall 453 x 606.6 and a front frame 453 x 606.6 with a 313 x 434 opening, all "
                  f"{q['walls']}, {t['wall_taps']} M8 x 1.25 taps each (${t['side']:.2f} each at qty 2, ${t['back']:.2f}, ${t['front']:.2f}); head plate "
                  f"{q['head_mm']}, 1/2 in. 6061-T6, with the Ø125 lens bore, the mirror-block notch and {t['head_taps']} M8 taps (${t['head']:.2f})"
                  + (f"; {t['kg']} kg" if t.get("kg") else ""),
                  tot, tot, round(tot * 1.1, 2),
                  f"{SCS}, {t['read']}: 'Arrives as soon as: {t['arrives']}' with tapping (untapped, the same plates: ${t['untapped']:,.2f}); "
                  "free US shipping over $39 (sendcutsend.com); high: +10 % for a re-quote", "quote")
    tot = round(2 * q["side"] + q["back"] + q["front"] + q["head"], 2)
    return it(f"portal plates, laser-cut at SendCutSend from cad/out/: 2 side walls 606.6 x 452.7 with a 200 x 220 feedthrough opening each, a back wall "
              f"453 x 606.6 and a front frame 453 x 606.6 with a 313 x 434 opening, all {q['walls']} (${q['side']:.2f} each at qty 2, ${q['back']:.2f}, "
              f"${q['front']:.2f}); head plate {q['head_mm']}, 1/2 in. 6061-T6, with the Ø125 lens bore and the mirror-block notch (${q['head']:.2f})"
              + (f"; {q['kg']} kg" if q["kg"] else "") + "; screw holes not drawn (next item)",
              tot, tot, round(tot * 1.1, 2),
              f"{SCS}, {q['read']}: 'Arrives as soon as: Tue, Dec 15'; free US shipping over $39 (sendcutsend.com); high: +10 % for a re-quote", "quote")


PAINT_ST = it("primer and enamel for the steel walls, sprayed at BYU", 25.0, 40.0, 70.0, "estimate", "estimate")
PORTAL_HOLES = it("the head plate's holes for the scan head (MK-09's pattern, not drawn) and the back wall's hole for exhaust line 2, drilled and "
                  "tapped at BYU (a drill and a tap); every angle's hole is in the SendCutSend quote above, tapped", 0.0, 20.0, 50.0,
                  "estimate", "estimate")
PORTAL_HW = it("43 aluminum angles, 2 x 2 x 1/4 in. 6061: 23 of 100 mm (12 at the inside corners, 11 under the head plate) and 20 foot angles "
               "of 80 mm (5 a wall), about 4.0 m of stock with kerf, drilled at BYU from a jig for each length; 132 M8 socket screws with washers into "
               "the plates' taps (M8 x 16 into 3/8 in. aluminum, M8 x 14 into 1/4 in. steel, M8 x 20 into the head plate); 40 bench anchors",
               180.0, 300.0, 500.0,
               "estimate (McMaster-class hardware)", "estimate")
# The head's flange and gussets (cad/head_flange.py, cad/out/ch16/head_*.dxf), priced at SendCutSend the same way, 1/2 in.
# (12.7 mm) 6061-T6, untapped, read 2026-12-12 11:40-11:42Z, each "Arrives as soon as: Tue, Dec 15". The flange at qty 1; the
# gussets at the page's qty-2 price (4 outer and 2 inner are needed, and the price per part only falls with qty).
FLANGE_SCS = dict(flange=112.74, outer=22.53, inner=19.02, n_outer=4, n_inner=2, arrives="Tue, Dec 15", read="2026-12-12 11:40-11:42Z")
_FL_CUT = round(FLANGE_SCS["flange"] + FLANGE_SCS["n_outer"] * FLANGE_SCS["outer"] + FLANGE_SCS["n_inner"] * FLANGE_SCS["inner"], 2)
HEAD_FLANGE = it("the scan head's flange (the head hangs by its entrance face, as on FT-1's MK-09a): 1/2 in. 6061, a 278 x 120 flange with FT-1's "
                 "turret opening and a 56 x 32 window in its top edge for the head's plugs, and 6 gussets (4 outside, 120 x 100; 2 beside the "
                 "head, 100 x 100), laser-cut at SendCutSend from cad/out/ch16/head_*.dxf (cad/head_flange.py) "
                 f"(${FLANGE_SCS['flange']:.2f} the flange, ${FLANGE_SCS['outer']:.2f} an outer and ${FLANGE_SCS['inner']:.2f} an inner gusset: ${_FL_CUT:.2f} the set); "
                 "TIG-welded at BYU or a local shop and the head face skimmed flat after welding (estimate: $60 of rod and gas at BYU, "
                 "about $250 at a local shop, $650 with a rush); M6 and 6 mm pin holes to SCANLAB's drawing, drilled at BYU; screws into the "
                 "head plate (not drawn)",
                 round(_FL_CUT + 60.0, 2), round(_FL_CUT + 250.0, 2), round(_FL_CUT * 1.1 + 650.0, 2),
                 f"{SCS}, {FLANGE_SCS['read']}: 'Arrives as soon as: {FLANGE_SCS['arrives']}' for each part; free US shipping over $39 "
                 "(sendcutsend.com); the weld and skim are an estimate (no quote: a weld shop needs a person); high: +10 % for a re-quote", "estimate")


def options():
    O = []
    BED_STOCK16 = {"T3 112x51 (306 x 245 deck, X-LSM150B)": "yes, the deck goes in tilted past the door opening (as FT-1)", "D40": "yes", "D25": "yes"}
    BED_WIDE = {"T3 112x51 (306 x 245 deck, X-LSM150B)": "yes, flat through the opening", "D40": "yes", "D25": "yes"}
    COMMON_LID = [WIN100, STACK100, TUBE_SPLIT, LIDSW, RELIEF, PURGEPORTS, GLANDS]
    COMMON_RISER = [WIN100, ADAPTER_ISO100, LIDSW, RELIEF, RISER]

    def add(oid, desc, vendor, pns, items, ship, lead, lead_basis, hours, hours_basis, metrics, status, url, read, notes, safety_pass="na", safety_notes=""):
        cost, _ = tax_ship(items, ship)
        O.append(dict(option_id=oid, description=desc, vendor=vendor, part_numbers=pns, items=items, cost=cost, ship=ship, lead=lead,
                      lead_basis=lead_basis, byu_hours=hours, byu_basis=hours_basis, metrics=metrics, status=status, source_url=url,
                      read_utc=read, notes=notes, safety_pass=safety_pass, safety_notes=safety_notes))

    def seal(name, clamp):
        c, u, b = lid(name, clamp)
        return dict(seal_limit_mbar=round(c), seal_limit_gasket_mbar=round(u), seal_limit_basis=b, relief_set_mbar=RELIEF_SET_MBAR,
                    seal_ok=bool(c >= SEAL_NEEDED_MBAR))

    WINDOW_LID = dict(window="Ø100 x 5 mm fused silica, NIR II AR coat, in the lid on the MK-02 ring stack", window_clear_aperture_mm=90, window_above_bed_mm=152,
                      beam_path="lens collar + split tube to the window ring; the halves slide apart to open the lid (interlocked)")
    WINDOW_RISER = dict(window="Ø100 x 5 mm fused silica, NIR II AR coat, on the chamber's top port", window_clear_aperture_mm=90,
                        beam_path="inside the closed riser (four walls and the head plate, bolted, tool-only); fixed, no tube to split")
    sag = seal("saginaw_ft1_latches120", "saginaw_latch")

    # ---- CH-01: FT-1 as drawn, the baseline
    items = [it("Saginaw SCE-16EL1208SSLP 304 NEMA 4X box + a second SCE-DLSBB latch", 652.0 + 30.0, 694.24 + 40.0, 694.24 + 60.0,
                "Solutions Direct $694.24 (2026-12-11, parts.csv E1); AutomationDirect $652.00 '8 Available' (2026-12-12 06:5xZ); latch estimate", "quote")] + COMMON_LID + [G3]
    m1 = dict(interior_mm="398 x 296 x 211 (door 226 mm off the floor, Saginaw STEP)", beds_fit=BED_STOCK16, **purge("box16128"), **sag, **WINDOW_LID,
              frame_first_mode_hz=43.1, frame_first_mode_head_only_hz=48.7, frame_first_mode_range_hz="head only 43.7-54.7 (soft-stiff); full head 57.7 with rigid joints",
              frame_basis="repo: analysis/out/configurations/README.md section 4 (CalculiX, bolted joints): 10.37 kg full head; 7.14 kg head and lens",
              frame_ok=False, feedthroughs="IP68 glands, 2 gas bulkheads + diffuser + vent, rod O-ring gland in the floor; no vacuum", vacuum_capable="no",
              laser_enclosure="304 stainless 1.9 mm; Class 1 by construction with the lid and tube switched")
    add("CH-01", "FT-1 as drawn (baseline): stock Saginaw 16x12x8 in. 304 NEMA 4X box on its back, door = lid with two quarter-turn latches, Ø100 window in the door, split beam tube, open 80/20 gantry g3 over it",
        "AutomationDirect or Solutions Direct (Saginaw); Edmund Optics; OSH Cut; 80/20 Inc.; Digi-Key",
        "SCE-16EL1208SSLP + SCE-DLSBB; Edmund 29-606; MK-02a-e; MK-10; Omron D4NS-2CF; 80/20 30-3030/45-4545 (parts.csv E4)",
        items, (80, 140, 220), (5, 9, 21), "box in stock ('8 Available'); 80/20 2-5 processing days + ground; OSH Cut Standard 4 business days + 2-3 days transit; Edmund window stock 'CONTACT US' is the risk",
        10.0, "door: Ø94 window bore (hole saw or punch in 14 ga 304) and 8 M3 holes; vent and camera bores; 2 latch holes; 2 bulkheads, 4-6 gland holes and the rod-gland bore; frame assembly about 4 h (estimate)",
        m1, "simulation", "https://www.solutionsdirectonline.com/sce-16el1208sslp-saginaw-control-engineering.html", "2026-12-11T15:35Z",
        "As drawn on claude/desktop-lpbf-fast-track. Seal passes; the frame is under the 60 Hz minimum with bolted joints (finding 3).")

    # ---- CH-02: the same box, g4b braced gantry with foot plates
    add("CH-02", "CH-01's box with the gantry braced (g4b: lower front and back diagonals, both brace ends doubled, 1/2 in. foot plates bolted to the bench)",
        O[0]["vendor"], O[0]["part_numbers"] + "; g4b braces and foot plates", items + [G4B], (80, 150, 230), (5, 9, 21), O[0]["lead_basis"],
        12.0, O[0]["byu_basis"] + "; braces and foot plates (+2 h)",
        {**m1, "frame_first_mode_hz": 55.4, "frame_first_mode_head_only_hz": 62.0, "frame_first_mode_range_hz": "full head 55.4 (feet on the bench), 59.96 (stiff joints), 61.5 (feet held rigid), 74.7 (rigid joints)",
         "frame_basis": "repo: configurations README section 4 (stiffer frame)", "frame_ok": False},
        "simulation", O[0]["source_url"], "2026-12-12T07:00Z",
        "Just under 60 Hz with the full head unless the bench is rigid; published T-slot joint tests (Kopets 2022, Guler & Karagulle 2016) put real joints at or below the repo's soft end, so tap-test before trusting it.")

    # ---- CH-03: the same box, welded gantry
    add("CH-03", "CH-01's box with the g4b gantry made as an outsourced steel weldment (rigid joints) bolted to the bench",
        "AutomationDirect or Solutions Direct (Saginaw); Edmund Optics; OSH Cut; a weld shop (not quoted)", "as CH-01; weldment to the g4b drawing",
        items[:-1] + [WELDED], (150, 250, 400), (10, 18, 30), "weldment: estimate (2-4 weeks at a job shop; no quote yet); the rest as CH-01",
        8.0, "as CH-01 without the 80/20 assembly (estimate)",
        {**m1, "frame_first_mode_hz": 74.7, "frame_first_mode_head_only_hz": None, "frame_first_mode_range_hz": "full head 74.7 (g4b, rigid joints); 57.7 on the g3 geometry",
         "frame_basis": "repo: configurations README section 4, rigid joints as the weld's upper bound", "frame_ok": True},
        "estimate", O[0]["source_url"], "2026-12-12T07:00Z",   # the box as CH-01; the weldment is unquoted
        "Rigid joints stand in for welds (upper bound). Needs a weld-shop quote and lead time.")

    # ---- CH-04: Wiegmann 16x12x8 with 4 clamps (drop-in for the Saginaw), g4b
    w16 = seal("wiegmann_SSN4161208", "nema_clamp")
    BED_W16 = {"T3 112x51 (306 x 245 deck, X-LSM150B)": "yes, tilted in past the 337 x 235 mm door opening (the maker's STEP in FT-1's model), as FT-1's deck goes into the Saginaw",
               "D40": "yes", "D25": "yes"}
    FIT_W16 = ("out/fit_checks.md, the maker's STEP in the Saginaw's place (same outside size): FT-1's internals fit. Cut 2 of the box's 4 floor studs flush "
               "under the deck, as FT-1 does with the Saginaw's back 2; leave off the wall-mount feet, which hit the base rails; FT-1's 14 wall and floor parts "
               "need the same holes; the window stack sits about 0.5 mm lower (the door's skin is lower); the beam cone clears the door by 8.9 mm")
    items4 = [it("Hubbell-Wiegmann SSN4161208 304 NEMA 4X 16x12x8 box: continuous hinge, 4 clamps", 674.0, 674.0, 760.0,
                 "AutomationDirect $674.00 '11 Available' (2026-12-12 06:5xZ)", "quote")] + COMMON_LID + [G3, G4B]
    add("CH-04", "Drop-in box swap: Hubbell-Wiegmann SSN4161208 16x12x8 in. 304 box (continuous hinge, 4 clamps on 3 sides) on its back with FT-1's window, tube and the braced g4b gantry",
        "AutomationDirect (Hubbell-Wiegmann); Edmund Optics; OSH Cut; 80/20 Inc.; Digi-Key", "SSN4161208; Edmund 29-606; MK-02a-e; MK-10; D4NS-2CF; 80/20 g3+g4b",
        items4, (60, 150, 250), (4, 9, 21), "box '11 Available' at AutomationDirect (ships from stock); the rest as CH-02",
        11.5, "as CH-02 without the extra latch hole, plus cutting 2 floor studs (estimate)",
        {**m1, "interior_mm": "about 400 x 300 x 200 (16x12x8 in. box; door 360 x 264 per the AutomationDirect drawing)", **w16, "beds_fit": BED_W16, "fit": FIT_W16,
         "frame_first_mode_hz": 55.4, "frame_first_mode_head_only_hz": 62.0, "frame_first_mode_range_hz": "as CH-02", "frame_basis": "repo: configurations README section 4 (stiffer frame)", "frame_ok": False},
        "simulation", "https://www.automationdirect.com/pn/SSN4161208", "2026-12-12T07:06Z",
        "Same size as the Saginaw; the 4-clamp door removes the one-latch weakness (14 ga and the return depth assumed; the door's real section is in the STEP). Frame as CH-02.")

    # ---- CH-05: 20x16x8 box with 4 clamps, welded wider gantry
    w20 = seal("wiegmann_SSN4201608_door", "nema_clamp")
    items5 = [it("Hubbell-Wiegmann SSN4201608 304 NEMA 4X 20x16x8 box: continuous hinge, 4 clamps (or Hammond 1418N4SSC8, $941)", 823.0, 823.0, 941.0,
                 "AutomationDirect $823.00 '21 Available'; Hammond 1418N4SSC8 $941.00 '18 Available' (2026-12-12 06:5xZ)", "quote")] + COMMON_LID + [WELDED_WIDE]
    add("CH-05", "Roomier stock box: Hubbell-Wiegmann SSN4201608 20x16x8 in. 304 box (continuous hinge, 4 clamps) on its back, the T3 deck goes in flat; FT-1's window and tube; welded gantry widened for the box",
        "AutomationDirect (Hubbell-Wiegmann or Hammond); Edmund Optics; OSH Cut; a weld shop (not quoted)", "SSN4201608 (or 1418N4SSC8); Edmund 29-606; MK-02; MK-10; D4NS-2CF; weldment",
        items5, (150, 260, 420), (10, 18, 30), "box in stock; weldment 2-4 weeks (estimate)",
        9.0, "as CH-03 (estimate)",
        {**m1, "interior_mm": "about 500 x 400 x 200 (20x16x8 in.; door 462 x 365 per the AutomationDirect drawing; Hammond 437 x 336 opening, 208 deep)", "beds_fit": BED_WIDE,
         **purge("box20168"), **w20,
         "frame_first_mode_hz": 65.0, "frame_first_mode_head_only_hz": None, "frame_first_mode_range_hz": "estimate 58-75: the welded g4b's 74.7 Hz less about 10-20 % for the longer spans (not simulated)",
         "frame_basis": "estimate scaled from the repo's rigid-joint g4b result", "frame_ok": True},
        "estimate", "https://www.automationdirect.com/pn/SSN4201608", "2026-12-12T07:05Z",
        "Room for an overflow bin and a wider recoater; 16 L more argon per purge than the 16x12 box. The widened weldment is not simulated.")

    # ---- CH-06: Saginaw 16x14x8 CHNF (2 clamps, continuous hinge), g4b
    s16 = seal("saginaw_16148CHNFSS", "nema_clamp")
    items6 = [it("Saginaw SCE-16148CHNFSS 304 16.125x14x8 in. box (16 ga): continuous hinge, 2 clamps", 619.0, 619.0, 700.0,
                 "AutomationDirect $619.00 '30 Available' (2026-12-12 06:5xZ)", "quote")] + COMMON_LID + [G3, G4B]
    add("CH-06", "Cheapest clamped stock box: Saginaw SCE-16148CHNFSS 16x14x8 in. 304 box (continuous hinge, 2 clamps) on its back with FT-1's window and tube and the g4b gantry",
        "AutomationDirect (Saginaw); Edmund Optics; OSH Cut; 80/20 Inc.; Digi-Key", "SCE-16148CHNFSS; Edmund 29-606; MK-02; MK-10; D4NS-2CF; 80/20 g3+g4b",
        items6, (60, 150, 250), (4, 9, 21), "box '30 Available'; the rest as CH-02",
        11.0, "as CH-04 (estimate)",
        {**m1, "interior_mm": "about 410 x 356 x 192 (only 192 mm usable depth, 19 mm less than FT-1's box: the window-to-bed stack must be checked)", "beds_fit": BED_WIDE,
         **purge("box16148"), **s16, "frame_first_mode_hz": 55.4, "frame_first_mode_head_only_hz": 62.0, "frame_first_mode_range_hz": "as CH-02",
         "frame_basis": "repo: configurations README section 4 (stiffer frame)", "frame_ok": False},
        "simulation", "https://www.automationdirect.com/pn/SCE-16148CHNFSS", "2026-12-12T06:58Z",
        "16 ga door; 2 clamps on the latch side. Depth is tight: check the bed stack against the 192 mm.")

    # ---- CH-07: Ideal Vacuum 12 in. cube (FT-1V) with the head on a closed riser on its top plate
    cube = seal("cube12_door", "knob_1_4_20")
    items7 = [CUBE_KIT, MK13, WIN50, STACK50, LIDSW, RELIEF, KF_FEED, RISER]
    fr7 = {c: frame("cube_boxriser", c, True) for c in ("soft", "middle", "stiff", "rigid")}
    add("CH-07", "FT-1V cube with the head on a closed riser: Ideal Vacuum 12 in. aluminum cube, front door on knobs, Ø50.8 window in its top plate, the scan head on a four-wall 1/2 in. 6061 riser bolted to that plate (no gantry, no tube to split)",
        "Ideal Vacuum; Edmund Optics; OSH Cut (riser); Digi-Key", "P107540 + 5 x P108171 + 2 x P106868 + 4 x P107936 + P108176; MK-13; Edmund 38-990; riser plates; D4NS-2CF",
        items7, (150, 250, 400), (7, 12, 21), "cube 'Available Now 14'; MK-13 and riser plates 1-2 weeks (estimate)",
        7.0, "cube assembly and O-rings 2 h; KF ports in blanks (bought port plates) 1 h; riser and head 2 h; door switch 1 h (estimate)",
        dict(interior_mm="289.6 plate to plate (cube); face opening 256.5 square", beds_fit={"T3 112x51 (306 x 245 deck, X-LSM150B)": "no (the 290 mm stage does not fit)", "D40": "yes", "D25": "yes"},
             **purge("cube12"), **cube, window="Ø50.8 x 9.53 mm fused silica, 1064 V-coat, in the top plate", window_clear_aperture_mm=46, window_above_bed_mm=140,
             beam_path="inside the closed riser (bolted panels); fixed",
             frame_first_mode_hz=fr7["middle"], frame_first_mode_head_only_hz=frame("cube_boxriser", "middle", False),
             frame_first_mode_range_hz=f"full head {fr7['soft']}-{fr7['stiff']} (soft-stiff bolted), {fr7['rigid']} rigid",
             frame_basis="out/frame_fea.json cube_boxriser (CalculiX, ft_joints springs)", frame_ok=bool(fr7["soft"] >= 60),
             feedthroughs="KF-25 electrical and gas ports in blank plates; vacuum-tight", vacuum_capable="yes (pump-purge to ~2 ppm)",
             laser_enclosure="aluminum cube with a metal door; Class 1 with the door switched; the riser's panels bolted"),
        "simulation", "https://www.idealvac.com/en-us/Ideal-Vacuum-Cube-12-x-12-x-12-in-Aluminum-Vacuum-Chamber-Frame/pp/P107540", "2026-12-12T07:00Z",
        "Stiffest and best-sealed, but the Ø40 bed is the largest that fits, so no sub-size E8 bars (objective 2).")

    # ---- CH-08: Ideal Vacuum welded 12 x 12 x 16 in. deep chamber with an ISO-100 top port, head on a riser
    items8 = [it("Ideal Vacuum P1012910 welded 304 chamber 12 x 12 x 16 in. deep, hinged door with O-ring", 7070.53, 7070.53, 7500.0,
                 "Ideal Vacuum $7,070.53 (2026-12-12 07:0xZ; 'Available Now : 49' but 'fabricated upon ordering, 6-8 weeks')", "quote"),
              it("ISO-K 100 top port and 2 KF-40 side ports added by Ideal", 300.0, 600.0, 1000.0, "estimate (the add-on prices load by script)", "estimate"),
              KF_FEED] + COMMON_RISER
    add("CH-08", "Bigger stock vacuum chamber: Ideal Vacuum welded 304 chamber 12 x 12 x 16 in. deep (front door), T3 deck along the depth, Ø100 window on an ISO-100 top port, head on a closed riser on the top wall",
        "Ideal Vacuum; Edmund Optics; OSH Cut; Digi-Key", "P1012910 + ISO-100 port option; Edmund 29-606; adapter ring; riser; D4NS-2CF",
        items8, (250, 400, 600), (42, 50, 63), "the page says fabricated on order in 6-8 weeks, plus freight",
        6.0, "ports welded by the maker; riser and head 2 h; feedthroughs 2 h; door switch 1 h (estimate)",
        dict(interior_mm="305 x 305 x 406 deep", beds_fit={"T3 112x51 (306 x 245 deck, X-LSM150B)": "yes, the 306 along the 406 depth", "D40": "yes", "D25": "yes"},
             **purge("ideal121216"), seal_limit_mbar=100, seal_limit_gasket_mbar=None, seal_limit_basis="estimate: O-ring door held by its latch; positive pressure is not this door's rating, so the relief must stay well under it",
             relief_set_mbar=RELIEF_SET_MBAR, seal_ok=True, **WINDOW_RISER, window_above_bed_mm=152,
             frame_first_mode_hz=None, frame_first_mode_head_only_hz=None, frame_first_mode_range_hz="estimate above 77 Hz if the top wall is 6 mm steel or thicker (cube_boxriser on a 15 mm aluminum top gives 77-167)",
             frame_basis="estimate from out/frame_fea.json cube_boxriser", frame_ok=None,
             feedthroughs="KF ports welded in", vacuum_capable="yes", laser_enclosure="welded 304; Class 1 with the door switched"),
        "datasheet", "https://www.idealvac.com/", "2026-12-12T07:05Z",
        "Fits the T3 bed and gives a vacuum-grade seal, but 6-8 weeks of fabrication misses the 6-week threshold.")

    # ---- CH-09: Kurt J. Lesker BX1616S box chamber, head on a riser
    items9 = [it("Kurt J. Lesker BX1616S 304L box chamber 16 in. cube, hinged aluminum door with FKM O-ring, ISO100-K + 2 KF40 ports", 9225.0, 9225.0, 9700.0,
                 "Lesker list $9,225 ('KJLC will contact you', 2026-12-12 07:0xZ)", "quote"), KF_FEED] + COMMON_RISER
    add("CH-09", "Stock box chamber: Kurt J. Lesker BX1616S 16 in. cube with hinged door and ISO100-K port, Ø100 window on that port, head on a closed riser on its top",
        "Kurt J. Lesker; Edmund Optics; OSH Cut; Digi-Key", "BX1616S; Edmund 29-606; adapter; riser; D4NS-2CF",
        items9, (300, 450, 700), (21, 42, 70), "no lead shown ('KJLC will contact you'): estimate",
        6.0, "as CH-08 (estimate)",
        dict(interior_mm="406 x 406 x 406", beds_fit=BED_WIDE, **purge("lesker_bx1616"), seal_limit_mbar=100, seal_limit_gasket_mbar=None,
             seal_limit_basis="estimate: O-ring door on a latch (as CH-08)", relief_set_mbar=RELIEF_SET_MBAR, seal_ok=True, **WINDOW_RISER, window_above_bed_mm=152,
             frame_first_mode_hz=None, frame_first_mode_head_only_hz=None, frame_first_mode_range_hz="estimate above 77 Hz (as CH-08)", frame_basis="estimate", frame_ok=None,
             feedthroughs="KF-40 x 2 + ISO100-K", vacuum_capable="yes", laser_enclosure="304L box, aluminum door; Class 1 with the door switched"),
        "datasheet", "https://www.lesker.com/", "2026-12-12T07:05Z",
        "Port positions are on drawings behind a login, so whether the ISO100-K sits on the top is not known; the lead time is unknown.")

    # ---- CH-10: LACO top-loader with a removable lid, window machined into the lid, gantry
    items10 = [it("LACO LVC1820-3311-VH 304 vertical chamber 18 x 20 in., removable 304 lid, Buna gasket, NW25/NW25/NW16 ports", 3750.0, 3750.0, 4450.0,
                  "LACO $3,750.00 ('Lead times may vary'; hinged-lid version $4,450, 2026-12-12 07:0xZ)", "quote"),
               it("ISO-K 100 port or a Ø94 window seat machined into the lid (outsourced)", 300.0, 600.0, 1200.0, "estimate", "estimate"),
               it("bed pedestal raising the deck about 300 mm (laser-cut 6061)", 150.0, 250.0, 450.0, "estimate", "estimate"),
               WIN100, ADAPTER_ISO100, TUBE_SPLIT, LIDSW, RELIEF, GLANDS, WELDED_WIDE]
    add("CH-10", "Stock vacuum pot: LACO 18 x 20 in. 304 top-loading chamber with its removable lid as the lid, a window port machined into the lid, the bed on a pedestal, split tube, welded gantry",
        "LACO Technologies; Edmund Optics; a machine shop; a weld shop", "LVC1820-3311-VH; Edmund 29-606; lid port; pedestal; weldment",
        items10, (300, 450, 700), (21, 35, 60), "'Lead times may vary' plus the lid machining (estimate)",
        12.0, "pedestal, feedthroughs, tube and gantry assembly (estimate)",
        dict(interior_mm="Ø457 x 508", beds_fit=BED_WIDE, **purge("laco1820"), seal_limit_mbar=30, seal_limit_gasket_mbar=None,
             seal_limit_basis="estimate: a removable lid sealed by vacuum; under positive pressure it is held only by its weight (about 15 kg lifts at about 9 mbar) unless clamped, so 4 clamps are assumed",
             relief_set_mbar=RELIEF_SET_MBAR, seal_ok=None, **WINDOW_LID,
             frame_first_mode_hz=65.0, frame_first_mode_head_only_hz=None, frame_first_mode_range_hz="estimate 58-75 (as CH-05)", frame_basis="estimate", frame_ok=True,
             feedthroughs="NW25/NW16 + glands", vacuum_capable="yes", laser_enclosure="304; Class 1 with the lid and tube switched"),
        "estimate", "https://www.lacotech.com/", "2026-12-12T07:05Z",
        "Big gas volume and a lid that needs clamps to hold positive pressure; machining the lid is outsourced work.")

    # ---- CH-11: acrylic glovebox (fails the laser enclosure)
    items11 = [it("Cleatech 2500-2-A acrylic glovebox, 394 mm cube inside, relief under 2 in. w.c.", 1180.0, 1180.0, 1380.0,
                  "Cleatech $1,180.00, schema InStock (2026-12-12 06:5xZ); polycarbonate 2500-2-D $1,380", "quote")] + COMMON_LID + [G3, G4B]
    add("CH-11", "Acrylic glovebox as the chamber (Cleatech 2500-2-A) with FT-1's window, tube and gantry",
        "Cleatech; Edmund Optics; OSH Cut; 80/20 Inc.", "2500-2-A; Edmund 29-606; MK-02; MK-10; 80/20 g3+g4b",
        items11, (150, 250, 400), (7, 14, 21), "'InStock' in the store data; one listing says ready to ship within 12 days",
        12.0, "window bore in 6 mm acrylic, glands, frame (estimate)",
        dict(interior_mm="394 x 394 x 394", beds_fit=BED_WIDE, **purge("glovebox_acrylic"), seal_limit_mbar=5, seal_limit_gasket_mbar=None,
             seal_limit_basis="datasheet: the relief keeps it under 2 in. w.c. (about 5 mbar), below the +12 to +18.5 mbar the T3 cross-flow runs at",
             relief_set_mbar=5, seal_ok=False, **WINDOW_LID, frame_first_mode_hz=55.4, frame_first_mode_head_only_hz=62.0,
             frame_first_mode_range_hz="as CH-02", frame_basis="repo (stiffer frame)", frame_ok=False,
             feedthroughs="glands in acrylic", vacuum_capable="no", laser_enclosure="FAILS: acrylic and polycarbonate transmit 1070 nm"),
        "datasheet", "https://www.cleatech.com/", "2026-12-12T06:55Z",
        "Off the front on safety: a clear polymer box is not a Class 4 enclosure, and its relief is set below the T3's running pressure.",
        safety_pass="no", safety_notes="acrylic transmits 1070 nm (not a laser enclosure); relief about 5 mbar < +12-18.5 mbar running pressure; gloves in the beam enclosure")

    # ---- CH-12: stainless vacuum glovebox (MTI VGB-1), covered window and capped gloves
    items12 = [it("MTI VGB-1 304 stainless vacuum glovebox 555 x 444 x 414 mm inside, KF-25 ports, gloves", 4698.0, 4698.0, 5200.0,
                   "MTI $4,698.00 (2026-12-12 06:5xZ; no lead text)", "quote"),
               it("interlocked steel cover over the viewing window and 2 bolted glove-port caps with tongue switches", 150.0, 300.0, 500.0, "estimate (laser-cut steel + 3 D4NS switches)", "estimate"),
               WIN100, STACK100, TUBE_SPLIT, LIDSW, RELIEF, GLANDS, WELDED_WIDE]
    add("CH-12", "Stainless vacuum glovebox as the chamber (MTI VGB-1): Ø100 window bored into its top, the viewing window covered by an interlocked steel plate and the glove ports capped while lasing, welded gantry over it",
        "MTI Corporation; Edmund Optics; OSH Cut; a weld shop", "VGB-1; Edmund 29-606; MK-02; MK-10; cover and caps; weldment",
        items12, (400, 600, 900), (14, 21, 35), "no lead text (estimate); freight for a 100 kg crate",
        18.0, "Ø94 bore in 3 mm 304 top, cover and caps with switches, window stack, glands, gantry (estimate)",
        dict(interior_mm="555 x 444 x 414", beds_fit=BED_WIDE, **purge("glovebox_steel"), seal_limit_mbar=50, seal_limit_gasket_mbar=None,
             seal_limit_basis="datasheet: gloves rated 710-810 Torr absolute (about -40 to +93 mbar); leak < 6 Torr/h", relief_set_mbar=RELIEF_SET_MBAR, seal_ok=True,
             **{**WINDOW_LID, "window": "Ø100 x 5 mm fused silica in the top (bored at BYU)", "beam_path": "fixed tube from the lens to the top (the top does not open)"},
             frame_first_mode_hz=65.0, frame_first_mode_head_only_hz=None, frame_first_mode_range_hz="estimate 58-75 (as CH-05)", frame_basis="estimate", frame_ok=True,
             feedthroughs="KF-25", vacuum_capable="yes (rated < 6 Torr/h)", laser_enclosure="304 box; the viewing window (polymer or glass) must be covered and switched; glove ports capped and switched"),
        "estimate", "https://www.mtixtl.com/", "2026-12-12T06:55Z",
        "Safe only with the cover and caps, which take the gloves out of use while lasing; big volume (12.9 min purge or a 22.5 min pump-purge).",
        safety_pass="na", safety_notes="it passes only with an interlocked metal cover on the viewing window and switched caps on the glove ports, as described")

    # ---- CH-13: 80/20 panel box with a front door and a bridge for the head
    pb = {c: frame("panel_box", c, False) for c in ("soft", "middle", "stiff", "plate_edge", "rigid")}
    pbf = {c: frame("panel_box", c, True) for c in ("soft", "middle", "stiff", "plate_edge", "rigid")}
    door = seal("flat_8020_lid_6061_6p35_4latch", "toggle_207U")
    items13 = [PANEL_BOX, BRIDGE, WIN100, STACK100, LIDSW, RELIEF, PURGEPORTS, GLANDS,
               it("fixed beam tube from the lens to the window ring (the top does not open)", 120.0, 220.0, 450.0, "estimate (parts.csv F1t class)", "estimate")]
    add("CH-13", "Aluminum-extrusion box: 80/20 30-series frame with 6.35 mm 6061 panels gasketed in the slots, a front door on 4 latches, window in the fixed top panel, head on a bolted bridge (two beams on four post stubs)",
        "80/20 Inc.; OSH Cut (panels, head plate); Edmund Optics; McMaster (latches, gasket)", "30-3030, 30-4302, 2829 seal; panels; Edmund 29-606; MK-02; bridge",
        items13, (100, 180, 300), (7, 10, 18), "80/20 2-5 processing days + ground; OSH Cut Standard 4 business days + transit",
        20.0, "frame assembly 4 h; panels, seals and sealant 6 h; door and latches 3 h; feedthroughs 3 h; bridge 2 h; leak test 2 h (estimate)",
        dict(interior_mm="400 x 320 x 300", beds_fit=BED_WIDE, **purge("panel8020"), **door,
             **{**WINDOW_LID, "window": "Ø100 x 5 mm fused silica in the fixed top panel", "beam_path": "fixed tube; the door is at the front"},
             frame_first_mode_hz=pbf.get("middle"), frame_first_mode_head_only_hz=pb.get("middle"),
             frame_first_mode_range_hz=f"head only {pb.get('soft')}-{pb.get('stiff')} (soft-stiff), {pb.get('plate_edge')} with plate-edge joints; full head {pbf.get('soft')}-{pbf.get('stiff')}",
             frame_basis="out/frame_fea.json panel_box (CalculiX, ft_joints springs)", frame_ok=bool((pbf.get("middle") or pb.get("middle") or 0) >= 60),
             feedthroughs="glands and bulkheads in the panels", vacuum_capable="no",
             laser_enclosure="aluminum panels in the slots (no line of sight through the seams); Class 1 with the door switched"),
        "simulation", "https://8020.net/", "2026-12-12T07:00Z",
        "Many seams to seal (4.5 m), the most BYU hours, and a bolted bridge that sits below 60 Hz unless its joints are stiff.")

    # ---- CH-14: bent sheet tub with a flat clamped lid and the braced gantry
    tub = seal("flat_made_box_6061_9p5_6clamp", "toggle_207U")
    items14 = [TUB, FLATLID_9P5, DOOR_CLAMPS6, SPONGE, it("2 lid hinges and a gas strut", 40.0, 70.0, 120.0, "estimate", "estimate"),
               WIN100, STACK100, TUBE_SPLIT, LIDSW, RELIEF, PURGEPORTS, GLANDS, G3, G4B]
    add("CH-14", "Outsourced sheet-metal tub: 1.9 mm 304 tub laser-cut and bent (OSH Cut or SendCutSend), corners sealed at BYU, flat 9.5 mm 6061 lid on 6 toggle clamps with a sponge gasket, FT-1's window and tube, braced g4b gantry",
        "OSH Cut or SendCutSend; McMaster or DESTACO (clamps); Edmund Optics; 80/20 Inc.", "tub and lid (to quote); DESTACO 207-U x 6; Edmund 29-606; MK-02; MK-10; 80/20 g3+g4b",
        items14, (80, 150, 250), (7, 10, 18), "OSH Cut Standard 4 business days + transit; 80/20 2-5 days (estimate until quoted)",
        14.0, "seal the 4 bent corners (sealant fillet), mount clamps and hinges, feedthroughs, frame (estimate)",
        dict(interior_mm="360 x 300 x 230", beds_fit=BED_WIDE, **purge("madebox"), **tub, **WINDOW_LID,
             frame_first_mode_hz=55.4, frame_first_mode_head_only_hz=62.0, frame_first_mode_range_hz="as CH-02", frame_basis="repo (stiffer frame)", frame_ok=False,
             feedthroughs="glands and bulkheads", vacuum_capable="no", laser_enclosure="304 tub and 6061 lid; Class 1 with the lid and tube switched"),
        "estimate", "https://www.oshcut.com/", "2026-12-12T07:00Z",   # the 80/20 list prices; the tub is unquoted (OSH Cut prices only through a cart)
        "Sized to the deck, so the least argon; the bent corners must be sealed by hand (or welded at extra cost).")

    # ---- CH-15: outsourced welded box with a front door, head on a riser on the fixed top
    items15 = [WELDBOX, FRONT_DOOR, SPONGE, WIN100, STACK100, LIDSW, RELIEF, PURGEPORTS, GLANDS, RISER]
    add("CH-15", "Outsourced weldment: a welded 304 box with a 6 mm top plate and a front door on toggle clamps, window in the fixed top, head on a closed riser bolted to the top (no gantry, no tube to split)",
        "a weld shop via Xometry or Protolabs (not quoted); OSH Cut; Edmund Optics", "weldment (to quote); door; Edmund 29-606; MK-02; riser",
        items15, (150, 250, 400), (14, 21, 35), "weldment 2-4 weeks (estimate; needs a manual quote)",
        6.0, "door, clamps, feedthroughs, riser and head (estimate)",
        dict(interior_mm="400 x 320 x 260", beds_fit=BED_WIDE, **purge("madebox"), **seal("flat_made_box_6061_9p5_6clamp", "toggle_207U"), **WINDOW_RISER, window_above_bed_mm=152,
             frame_first_mode_hz=None, frame_first_mode_head_only_hz=None, frame_first_mode_range_hz="estimate above 77 Hz (cube_boxriser on a 15 mm aluminum top gives 77-167)",
             frame_basis="estimate from out/frame_fea.json cube_boxriser", frame_ok=None, feedthroughs="glands and bulkheads; or welded KF ports", vacuum_capable="no (unless specified)",
             laser_enclosure="welded 304; Class 1 with the door switched"),
        "estimate", "https://www.xometry.com/", "2026-12-12T10:42Z",   # Xometry asks for a business e-mail before any price
        "Probably the stiffest head mount with a T3-size chamber, but the price and lead are unquoted estimates.")
    # ---- CH-16 and CH-18: Wiegmann 16x12x8 with 4 clamps under a bolted plate portal (no gantry): 3/8 in. 6061 or
    # 1/4 in. mild steel walls under a 1/2 in. 6061 head plate, five foot angles a wall
    CASES = ("soft", "middle", "stiff", "plate_edge", "rigid")

    def slash(d, keys):
        ks = [k for k in keys if d.get(k)]
        return " / ".join(f"{d[k]}" for k in ks) + " Hz with " + " / ".join(k.replace("_", "-") for k in ks) + " joints"

    RAILS16 = it("FT-1's 80/20 base rails under the box and the piston-stage bracket (part of parts.csv E4), shortened to 450 mm to stand between the portal's side walls",
                 100.0, 150.0, 250.0, "estimate from parts.csv E4's 80/20 list prices (30-3030 $0.0181/mm, 30-4302 $5.25)", "estimate")
    p13 = {c: frame("portal_ft1_front5", c, True) for c in ("soft", "middle", "stiff")}
    p3 = {c: frame("portal_ft1_front", c, True) for c in ("soft", "middle", "stiff")}
    pfh = {c: frame("portal_ft1_front_held", c, True) for c in ("soft", "middle", "stiff")}
    po = {c: frame("portal_ft1_brk", c, True) for c in ("middle", "stiff", "plate_edge")}
    pst5 = {c: frame("portal_ft1_front5_st5", c, True) for c in ("soft", "middle", "stiff")}

    def portal_row(oid, v):
        q = PORTAL_QUOTES[v]
        steel = v.startswith("st")
        fl = f"portal_ft1_front5_{v}"                 # one spring set a plate edge, at its centroid (feet: both legs sprung)
        # the expected model: the design's layout (frame_fea.angle_layout, the 43 angles the plates are drilled for), every
        # angle its own member with one spring set; else the earlier, smaller angles (3 or 2 an edge, 5 foot brackets a wall)
        f80 = bool(frame(f"portal_ft1_front5_{v}_L3j_f80", "middle", True))
        lay = f80 or bool(frame(f"portal_ft1_front4_{v}_L3j", "middle", True))
        if f80:
            fr, ne = f"portal_ft1_front5_{v}_L3j_f80", 3
        elif lay:
            fr, ne = f"portal_ft1_front4_{v}_L3j", 3
        else:
            fr, ne = next(((f"portal_ft1_front5_{v}_e{n}j", n) for n in (3, 2) if frame(f"portal_ft1_front5_{v}_e{n}j", "middle", True)), (fl, 0))
        angles = ne > 0
        pf = {c: frame(fr, c, True) for c in CASES}
        ph = {c: frame(fr, c, False) for c in CASES}
        pl = {c: frame(fl, c, True) for c in CASES[:4]}
        p2 = {c: frame(f"portal_ft1_front5_{v}_L3_f80" if f80 else f"portal_ft1_front4_{v}_L3" if lay else f"portal_ft1_front5_{v}_e{ne}", c, True)
              for c in CASES[:3]}                                                                                  # both legs sprung
        p4 = {c: frame(f"portal_ft1_front4_{v}_L3j", c, True) for c in CASES[:3]}      # four 100 mm foot angles a wall
        p4b = {c: frame(f"portal_ft1_front4_{v}_L3", c, True) for c in CASES[:3]}
        # the earlier, smaller angles (40 mm legs, 60 mm long, five 60 mm foot brackets a wall): 3 an edge, or the other count
        no = 3 if lay else (2 if ne == 3 else 3)
        pj_o = {c: frame(f"portal_ft1_front5_{v}_e{no}j", c, True) for c in CASES[:3]}
        p2_o = {c: frame(f"portal_ft1_front5_{v}_e{no}", c, True) for c in CASES[:3]}
        tq = PORTAL_TAPPED.get(v)
        # how the head attaches: it hangs by its entrance face (M6 screws and pins, FT-1's MK-09a) from a flange on the head
        # plate (frame_fea's _mk09 runs): FT-1's way (2 bolted gussets), 4 welded gussets, or 6 welded (2 beside the head)
        FL = (("mk09", "FT-1's way, 2 gussets 80 mm deep, bolted"), ("mk09w", "4 gussets 120 mm deep, welded"),
              ("mk09w2", "6 gussets, 2 of them beside the head, welded"))
        hf = {k: {c: frame(f"{fr}_{k}", c, True) for c in CASES[:3]} for k, _ in FL}
        hfh = {k: frame(f"{fr}_{k}", "middle", False) for k, _ in FL}
        p2k = f"portal_ft1_front5_{v}_L3_f80" if f80 else f"portal_ft1_front4_{v}_L3"
        hf2 = {k: {c: frame(f"{p2k}_{k}", c, True) for c in CASES[:3]} for k, _ in FL}
        hfl = bool(hf["mk09w2"].get("middle"))           # the design's flange was simulated on this portal
        fd = hf["mk09w2"] if hfl else pf
        items = ([items4[0]] + COMMON_LID + [portal_item(v), PORTAL_HOLES, PORTAL_HW, RAILS16] + ([HEAD_FLANGE] if hfl else [])
                 + ([PAINT_ST] if steel else []))
        walls = "1/4 in. mild steel" if steel else "3/8 in. 6061"
        others = (f"One spring set a plate edge instead (lumped): {slash(pl, CASES[:4])} with these walls; with 1/2 in. 6061 walls: {slash(p13, CASES[:3])} (the plates ${2 * PORTAL_QUOTES['al13']['side'] + PORTAL_QUOTES['al13']['back'] + PORTAL_QUOTES['al13']['front'] + PORTAL_QUOTES['al13']['head']:,.0f}); "
                  f"with 1/2 in. walls and 3 foot angles a wall: {slash(p3, CASES[:3])}. "
                  + (f"With 3/16 in. steel walls: {slash(pst5, CASES[:3])}. " if steel and pst5.get("middle") else "")
                  + (f"Feet held along their length (1/2 in. walls): {pfh.get('soft')}-{pfh.get('stiff')} (soft-stiff). " if pfh.get("soft") else "")
                  + f"Without the front frame (1/2 in. walls, 3 foot angles a wall): {slash(po, ('middle', 'stiff', 'plate_edge'))}")
        add(oid, f"Stock box + bolted plate portal ({walls} walls): Hubbell-Wiegmann SSN4161208 16x12x8 in. 304 box (continuous hinge, 4 clamps) on its back with "
                 f"FT-1's window and split tube; the head on a portal of laser-cut plates ({walls} side walls, back wall and front frame with an opening for the lid "
                 "and hands; a 1/2 in. 6061 head plate) joined by 23 aluminum angles inside (3 at each vertical corner, 11 under the head plate) and bolted to the "
                 + ("bench through five 80 mm foot angles a wall" if f80 else "bench through 4 foot angles a wall")
                 + ", every screw into a hole SendCutSend taps (no nuts), in place of the 80/20 gantry"
                 + ("; the scan head hung by its entrance face from a 12 mm flange with six welded gussets on the head plate" if hfl else "")
                 + ("; the steel walls primed and painted" if steel else ""),
            "AutomationDirect (Hubbell-Wiegmann); SendCutSend (portal plates, laser-cut); Edmund Optics; McMaster (angles, screws); Digi-Key",
            f"SSN4161208; portal plates PP-1..5 ({q['walls']} walls; cad/portal_plates.py, "
            + (f"cad/out/{tq['set']}/portal_*.dxf, drilled and tapped" if tq else "cad/out/portal_*.dxf") + "); "
            + ("head flange and 6 gussets (cad/head_flange.py, cad/out/ch16/head_*.dxf; frame_fea MK09W2); " if hfl else "") + "Edmund 29-606; MK-02; MK-10; D4NS-2CF",
            items, (70, 160, 270), (6, 11, 25) if hfl else (4, 9, 21),
            (f"the head flange: 'Arrives as soon as: {FLANGE_SCS['arrives']}' at SendCutSend (read {FLANGE_SCS['read']}), then welded (2-7 days "
             "at a local shop, or sooner at BYU) and skimmed flat (1 day) (estimate); " if hfl else "")
            + "box '11 Available' at AutomationDirect; plates "
            + (f"'Arrives as soon as: {tq['arrives']}' at SendCutSend, drilled and tapped (4 days, read {tq['read']}); " if tq else
               f"'Arrives as soon as: Tue, Dec 15' at SendCutSend (3 days, read {q['read']}); ")
            + "the Edmund window's stock is the risk, as CH-01",
            ((17.5 if steel else 17.0) if tq else (15.5 if steel else 15.0)) + (2.0 if hfl else 0.0),
            ("box holes as CH-01 and 2 floor studs cut (6.5 h); order the plates (0.5 h: the DXFs are drawn, holes and taps included); portal: cut 43 "
             "angles from stock and drill them from a jig for each length (2.5 h), 132 screws into the plates' taps, 40 bench anchors, square and "
             "shim the head plate (4 h); tap the head plate for the scan head (0.5 h); " if tq else
             "box holes as CH-01 and 2 floor studs cut (6.5 h); draw the screw holes into the DXFs and order (1 h); portal: 24 edge angles, "
             "20 foot angles, bench anchors, square and shim the head plate (5 h); ")
            + ("prime and paint the steel walls (0.5 h); " if steel else "")
            + ("the head flange: skim its head face flat after welding, drill the head's M6 and pin holes to SCANLAB's drawing, and screw it "
               "to the head plate (2 h); " if hfl else "")
            + ("move the bench items behind the box, shorten the exhaust HEPA's cradle and raise the HEPA 6 mm, and drill the back wall for "
               "exhaust line 2 (2 h); tube and switch (1 h) (estimate)" if tq else
               "move the bench items behind the box and drill the back wall for exhaust line 2 (1.5 h); tube and switch (1 h) (estimate)"),
            {**m1, "interior_mm": "about 400 x 300 x 200 (as CH-04)", **w16, "beds_fit": BED_W16,
             "fit": FIT_W16 + ". Portal (out/fit_checks.md, drawn with 1/2 in. walls; thinner walls keep the inner faces, so they take up less of the same room): "
                              "no clash with FT-1's rigid parts once FT-1's base rails are kept, shortened between the walls; 11 bench items behind "
                              "the box (the trace O2 analyzer and its valve, the OX-6 stand, the G-06 transmitter) move beside it; 6 cables pass through the walls' openings; "
                              "exhaust line 2 needs a hole in the back wall; the beam cone clears every plate (the head plate by 49.6 mm); the lid opens to 24 degrees "
                              "(25 with FT-1's gantry). With 3/8 in. walls and the 43 angles drawn as L-sections (portal16): no angle cuts a plate or another "
                              "angle, none reaches the head, the beam cone clears them all (92.6 mm at the nearest), and the lid still opens to 24 degrees; "
                              "the back wall's foot angles stand where the bench items that move anyway stood; 5 cables re-route over foot angles; the +x "
                              "wall's back foot angle lands 17 mm on the exhaust HEPA's cradle and 3 mm under the HEPA, so the cradle is cut 20 mm shorter "
                              "at its -x end and the HEPA raised 6 mm (the tee's 3/4 in. stub cut 6 mm shorter, a 6 mm shim under the cradle)"
                              + ("; the head's flange (cad/head_flange.py), placed at FT-1's head (entrance face at x -57.15) with its six gussets and "
                                 "the window for the head's plugs: no clash with FT-1's parts or the head, clear of the plugs' keep-out, the beam cone "
                                 "clear by 61.9 mm (out/fit_checks.md, the flange check)" if hfl else ""),
             "frame_first_mode_hz": fd.get("middle"), "frame_first_mode_head_only_hz": hfh["mk09w2"] if hfl else ph.get("middle"),
             "head_attachment": (("the hurrySCAN hangs by its entrance face (M6 screws and 6 h6 pins, FT-1's MK-09a), from a 12 mm 6061 flange "
                                  "278 x 120 standing on the head plate, tied to the flange only (frame_fea _mk09 runs). Full head, soft/middle/stiff, "
                                  "one spring set an angle: " + "; ".join(f"{d}: {slash(hf[k], CASES[:3])}" for k, d in FL if hf[k].get("middle"))
                                  + ". Both legs of every angle sprung: " + "; ".join(f"{d}: {slash(hf2[k], CASES[:3])}" for k, d in FL if hf2[k].get("middle"))
                                  + f". With the head's base tied to the head plate instead (the portal alone): {slash(pf, CASES[:3])}") if hfl else
                                 "not simulated with the head hung by its entrance face; the values tie the head's base to the head plate"),
             "frame_first_mode_range_hz": (((f"full head, the head hung by its entrance face from a flange with six welded gussets: {slash(fd, CASES[:3])}"
                                             + (f" ({slash(hf2['mk09w2'], CASES[:3])} with both legs of every angle sprung)" if hf2["mk09w2"].get("middle") else "")
                                             + ". With the head's base tied to the head plate instead, the portal alone: ") if hfl else "") + (f"full head, the design's {43 if f80 else 39} angles (frame_fea.angle_layout: 3 at each vertical corner, 11 under "
                                            f"the head plate, {'five 80 mm' if f80 else 'four 100 mm'} foot angles a wall; the angles the plates are drilled "
                                            f"for), each its own member with one spring set: {slash(pf, CASES[:3])}"
                                            + (f". With both legs of every angle sprung (two joints in series): {slash(p2, CASES[:3])}" if p2.get("middle") else "")
                                            + (f". With four 100 mm foot angles a wall instead: {slash(p4, CASES[:3])} (one spring set an angle); "
                                               f"{slash(p4b, CASES[:3])} (both legs sprung)" if f80 and p4.get("middle") and p4b.get("middle") else "")
                                            + (f". The earlier, smaller angles (40 mm legs, 60 mm long, 3 an edge, five 60 mm foot brackets a wall): "
                                               f"{slash(pj_o, CASES[:3])} (one spring set an angle)" if pj_o.get("middle") else "")
                                            + (f"; {slash(p2_o, CASES[:3])} (both legs sprung)" if p2_o.get("middle") else "")
                                            + ". ") if lay else
                                           (f"full head, every angle its own member with one spring set ({8 * ne} edge angles, {ne} an edge, and 20 foot angles): "
                                           f"{slash(pf, CASES[:3])}"
                                           + (f". With both legs of every angle sprung (two joints in series): {slash(p2, CASES[:3])}" if p2.get("middle") else "")
                                           + (f". With {no} angles an edge: {slash(pj_o, CASES[:3])} (one spring set an angle)" if pj_o.get("middle") else "")
                                           + (f"; {slash(p2_o, CASES[:3])} (both legs sprung)" if p2_o.get("middle") else "")
                                           + ". ") if angles else
                                          (f"full head: {slash(pf, CASES[:4])} at every plate edge and at 5 foot angles a wall"
                                           + (f"; {pf['rigid']} rigid" if pf.get("rigid") else "") + ". ")) + others,
             "frame_basis": ((f"out/frame_fea.json {fr}_mk09w2 (the head hung by its entrance face from a flange with six welded gussets; the welds held "
                              "stiff, the flange's and the gussets' feet each one spring set on the head plate) and " if hfl else "out/frame_fea.json ")
                             + f"{fr} (CalculiX, the repo's ft_joints springs; FT-1's real positions, 608 mm walls from the bench taken as rigid). "
                             + ("The plates stand 1 mm apart and meet only through their angles, each its own member with one spring set where it meets the plate it "
                                "is not on, as the repo's gantry model gives each bracket one joint"
                                + (" (the angles drawn as solid 50.8 mm square blocks 100 mm long, their density scaled to the angle's mass)" if lay else "")
                                + ". " if angles else
                                "Each plate edge is one spring set at its centroid. ")
                             + "Expected = the middle case, as for every bolted mount in this table. The joint springs don't depend on the plates' thickness, so the "
                               "thinner walls' joints are taken as stiff as the 1/2 in. walls'; a thinner plate's real joint is somewhat softer"
                             + ("; the steel walls' angle runs use 14 mm elements, because ccx rejected the 12 and 13 mm meshes of the 6.35 mm walls" if steel and angles else "")),
             "frame_ok": bool((fd.get("middle") or 0) >= 60), "lid_opening": "as FT-1 (the lid's swing is limited by the head and camera, about 24-26 degrees); see out/fit_checks.md",
             "portal_walls": q["walls"], "portal_mass_kg": (tq or q)["kg"],
             "portal_angles": (("43 of 2 x 2 x 1/4 in. 6061: 23 of 100 mm (12 at the inside corners, 11 under the head plate) and 20 foot angles of "
                                "80 mm, 5 a wall" if f80 else "39 of 2 x 2 x 1/4 in. 6061, 100 mm long: 12 at the inside corners, 11 under the head "
                                "plate, 16 at the feet") + " (cad/out/" + tq["set"] + "/holes.json)") if tq else "24 edge angles and 20 foot angles (estimate)"},
            "simulation", "https://www.automationdirect.com/pn/SSN4161208", "2026-12-12T07:06Z",
            ((f"The head hangs by its entrance face, as on FT-1, so its flange on the head plate sets the first mode: {hf['mk09w2'].get('middle')} Hz at "
              f"middle joints with six welded gussets (two beside the head), {hf['mk09w'].get('middle')} with four, and {hf['mk09'].get('middle')} "
              f"FT-1's way, with two bolted gussets; the portal alone, with the head's base tied to its plate, gives {pf.get('middle')}. ")
             if hfl and hf["mk09w"].get("middle") and hf["mk09"].get("middle") else
             (f"The head hangs by its entrance face, as on FT-1: with a flange with six welded gussets on the head plate it gives {hf['mk09w2'].get('middle')} Hz "
              f"at middle joints; the portal alone, with the head's base tied to its plate, gives {pf.get('middle')}. ") if hfl else "")
            + "The plates act as shear walls; the open front lets the head plate swing sideways about the back wall (the open portal's first mode), which the front frame closes. "
            + (f"With every angle its own joint it gives {pf.get('middle')} Hz at middle joints; if both legs of each angle count as joints in series, "
               f"{p2.get('middle')} Hz. " if angles and p2.get("middle") else "")
            + (f"Three angles an edge instead of two raise these from {pj_o.get('middle')} and {p2_o.get('middle')} Hz, for about $50 of angles. "
               if ne == 3 and not lay and pj_o.get("middle") and p2_o.get("middle") else "")
            + (f"The springs are calibrated for a whole 80/20 bracket joint; at {p2.get('middle')} Hz the both-legs bound sits "
               + ("just under" if (p2.get("middle") or 0) < 60 else "above") + " 60 Hz, so tap-test the bolted portal before the head goes on. "
               if lay and p2.get("middle") else "")
            + (f"Five 80 mm foot angles a wall instead of four 100 mm ones raise the middle case from {p4.get('middle')} to {pf.get('middle')} Hz, and "
               f"the both-legs bound from {p4b.get('middle')} to {p2.get('middle')}: more joints at the feet count for more than longer angles. "
               if f80 and p4.get("middle") and p4b.get("middle") else "")
            + (f"Five foot angles a wall instead of three raise the middle case (1/2 in. walls) from {p3.get('middle')} to {p13.get('middle')} Hz. " if p3.get("middle") and not lay else "")
            + ((f"Steel walls are the cheapest plates. At twice the mass of 3/8 in. aluminum they give {pf.get('middle')} Hz against aluminum's "
                f"{frame('portal_ft1_front5_al10_L3j_f80' if f80 else 'portal_ft1_front4_al10_L3j', 'middle', True)} in the angle model "
                f"({p2.get('middle')} against {frame('portal_ft1_front5_al10_L3_f80' if f80 else 'portal_ft1_front4_al10_L3', 'middle', True)} "
                "with both legs sprung) and a lower mode in the one-joint-an-edge model; "
                "they rust unless painted. " if lay else
                "Steel walls are the cheapest plates. At twice the mass of 3/8 in. aluminum they give the same mode in the angle model, where their stiffness "
                "makes up for it, and a lower one in the one-joint-an-edge model; they rust unless painted. ") if steel else
               "Thinner (3/8 in.) walls price about $560 below 1/2 in. ones and, being lighter, give a slightly higher mode (one-joint-an-edge model). ")
            + ("Plates priced live at SendCutSend with every screw hole drawn and tapped (cad/out/" + tq["set"] + "/)." if tq else
               "Plates priced live at SendCutSend without holes; holes and taps are an estimate."))

    portal_row("CH-16", "al10")

    # ---- CH-17: stock 20x16x10 box standing upright (door at the front), head on a closed riser on a stiffened top
    uf = {c: frame("nema_upright10", c, True) for c in ("soft", "middle", "stiff")}
    ub = {c: frame("nema_upright10_bend", c, True) for c in ("soft", "middle", "stiff")}
    items17 = [it("Hubbell-Wiegmann SSN4201610 304 NEMA 4X 20x16x10 box: continuous hinge, 4 clamps (or Hammond 1418N4SSC10, $1,001, 258 mm usable depth)", 879.0, 879.0, 1001.0,
                  "AutomationDirect $879.00 '109 Available' (direct ship from Wiegmann); Hammond 1418N4SSC10 $1,001.00 '6 Available' (2026-12-12 07:4xZ)", "quote"),
               it("top stiffener plate 508 x 254 x 1/2 in. 6061 with the window seat and riser holes, laser-cut (OSH Cut class)", 120.0, 220.0, 400.0,
                  "estimate scaled from the repo's OSH Cut quotes", "estimate"),
               it("bed pedestal raising the deck about 180 mm (laser-cut 6061)", 100.0, 180.0, 350.0, "estimate", "estimate"),
               WIN100, STACK100, LIDSW, RELIEF, PURGEPORTS, GLANDS, RISER]
    add("CH-17", "Stock box standing upright: Hubbell-Wiegmann SSN4201610 20x16x10 in. 304 box (continuous hinge, 4 clamps) with its door at the front, a 1/2 in. 6061 stiffener plate bolted on its top wall, the Ø100 window in the top, the head on FT-1V's closed riser on that plate; the bed on a pedestal (no gantry, no tube to split, full-door access)",
        "AutomationDirect (Hubbell-Wiegmann or Hammond); OSH Cut (plates); Edmund Optics; Digi-Key", "SSN4201610 (or 1418N4SSC10); top plate; riser; pedestal; Edmund 29-606; MK-02; D4NS-2CF",
        items17, (120, 220, 350), (7, 10, 21), "box '109 Available' (direct ship from the maker: about a week, estimate); plates at OSH Cut Standard",
        9.0, "Ø94 bore and 12 bolt holes in the 1.9 mm top wall (2 h); feedthroughs (3 h); riser and head (2 h); door switch (1 h); pedestal (1 h) (estimate)",
        dict(interior_mm="about 500 x 400 x 256 (the door 256 mm from the back wall, from the maker's STEP)",
             beds_fit={"T3 112x51 (306 x 245 deck, X-LSM150B)": "yes: 306 along the 20 in. width, 245 across the 256 mm depth (11 mm to spare)", "D40": "yes", "D25": "yes"},
             **purge("box20x16x10_upright"), **seal("wiegmann_SSN4201608_door", "nema_clamp"), **WINDOW_RISER, window_above_bed_mm=152,
             frame_first_mode_hz=(round((uf["middle"] + ub["middle"]) / 2, 1) if uf.get("middle") and ub.get("middle") else None),
             frame_first_mode_head_only_hz=None,
             frame_first_mode_range_hz=f"full head, middle joints: {ub.get('middle')} (walls bending-matched) to {uf.get('middle')} (walls membrane-matched); soft {ub.get('soft')}-{uf.get('soft')}, stiff {ub.get('stiff')}-{uf.get('stiff')}; the 1.9 mm walls' own panel modes sit near 72 Hz (bending-matched run, modes 2-3)",
             frame_basis="out/frame_fea.json nema_upright10 and nema_upright10_bend (CalculiX; the box's 1.9 mm walls as 3.8 mm solids with E scaled two ways, which bracket the real wall)",
             frame_ok=bool((ub.get("middle") or 0) >= 60), lid_opening="front door, full swing",
             feedthroughs="IP68 glands and bulkheads in the side walls", vacuum_capable="no",
             laser_enclosure="304 1.9 mm; Class 1 with the door switched; riser panels bolted"),
        "simulation", "https://www.automationdirect.com/pn/SSN4201610", "2026-12-12T07:06Z",
        "The cheapest stock box that takes the T3 deck standing up. Its head mount is marginal: 53-67 Hz at middle joints, depending on how the box's thin walls are modeled. Those walls' own panel modes, near 72 Hz, set a ceiling unless the box is stiffened.")

    portal_row("CH-18", "st6")

    return O


def finalize(O):
    rows = []
    for o in O:
        m = o["metrics"]
        sp = SAFETY.get(o["option_id"], {})
        rows.append(dict(
            option_id=o["option_id"], area="chamber", description=o["description"], vendor=o["vendor"], part_numbers=o["part_numbers"], qty=1,
            cost_low_usd=o["cost"][0], cost_exp_usd=o["cost"][1], cost_high_usd=o["cost"][2],
            lead_days_low=o["lead"][0], lead_days_exp=o["lead"][1], lead_days_high=o["lead"][2], byu_hours=o["byu_hours"],
            safety_pass=sp.get("pass", o.get("safety_pass") or "na"),
            safety_notes=(sp.get("notes", "") + (" SAF-BEAMCATCH is the safety area's row, so its cost is not counted here." if sp.get("needs_beamcatch") else "")
                          + (f" This area adds: {o['safety_notes']}." if o.get("safety_notes") and sp else o.get("safety_notes", ""))).strip(),
            function_metrics=json.dumps(m, ensure_ascii=False), status=o["status"], source_url=o["source_url"], read_utc=o["read_utc"],
            notes=o["notes"] + f" | lead: {o['lead_basis']} | BYU hours: {o['byu_basis']} | cost items: "
            + "; ".join(f"{i['name']} ${i['low']:,.0f}-{i['high']:,.0f} ({i['status']}: {i['src']})" for i in o["items"])
            + f" | shipping ${o['ship'][0]}-{o['ship'][2]} (estimate) and 7.45 % Provo sales tax included"))
    return rows


COLS = ["option_id", "area", "description", "vendor", "part_numbers", "qty", "cost_low_usd", "cost_exp_usd", "cost_high_usd",
        "lead_days_low", "lead_days_exp", "lead_days_high", "byu_hours", "safety_pass", "safety_notes", "function_metrics", "status",
        "source_url", "read_utc", "notes"]


def main():
    O = options()
    rows = finalize(O)
    with open(ROOT / "options.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    T = ["# Chamber options at a glance", "", "Written by [`../sim/options.py`](../sim/options.py) from [`../options.csv`](../options.csv). "
         "Costs are all-in with shipping and 7.45 % tax (low / expected / high); lead is calendar days to BYU (expected); "
         "seal is the pressure at which the lid or door first lifts off its gasket, capped by the clamps' allowable load; "
         "frame is the head mount's first natural frequency with the full 10.37 kg head (60 Hz minimum); purge is the expected "
         "time to 1000 ppm at 20 L/min. Status says whether the row's metrics are simulated or estimated.", "",
         "| Option | Description | Cost, USD | Lead, days | BYU h | Seal, mbar | Frame, Hz | Purge, min | T3 bed fits | Safety | Status |",
         "|---|---|---|---:|---:|---:|---:|---:|---|---|---|"]
    for r in rows:
        m = json.loads(r["function_metrics"])
        t3 = next(iter(m["beds_fit"].values()))
        T.append(f"| {r['option_id']} | {r['description']} | {r['cost_low_usd']:,.0f} / **{r['cost_exp_usd']:,.0f}** / {r['cost_high_usd']:,.0f} | "
                 f"{r['lead_days_exp']} | {r['byu_hours']:.0f} | {m.get('seal_limit_mbar')} | "
                 f"{m.get('frame_first_mode_hz') if m.get('frame_first_mode_hz') is not None else str(m.get('frame_first_mode_range_hz'))} | "
                 f"{m.get('purge_to_1000ppm_min')} | {t3.split(',')[0]} | {r['safety_pass']} | {r['status']} |")
    (OUT / "options_table.md").write_text("\n".join(T) + "\n")
    print(f"{len(rows)} rows")
    for r in rows:
        m = json.loads(r["function_metrics"])
        print(r["option_id"], r["cost_exp_usd"], r["lead_days_exp"], m.get("seal_limit_mbar"), m.get("frame_first_mode_hz"), m.get("purge_to_1000ppm_min"), r["safety_pass"])


if __name__ == "__main__":
    main()
