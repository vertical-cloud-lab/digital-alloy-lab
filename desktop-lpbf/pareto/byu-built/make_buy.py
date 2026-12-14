"""Make at BYU, buy, or outsource: one row per made piece (the 79 of fab/out/pieces.json) and per bought line that
BYU could make instead (issue 435).

For each made piece: BYU's hours from the fast track's per-piece estimate (fab/out/hours.csv: CAM, setups, machine
time, deburr, for a trained person), the same in a student's hours (LEARN_SHOP), a stock estimate, the best outside
quote that arrives by the piece's need date (outsourced-parts/out/best.csv, PR 404), and the decision with its reason.

The rules (README, "Make, buy or outsource"):
  - printed pieces: the lab's H2D;
  - flat pieces (laser-cut plate and bent sheet): outside (OSH Cut, SendCutSend). The vendor's price is mostly the
    6061 plate itself, so cutting the profile at BYU saves little and costs student hours; BYU keeps the hand work
    (counterbores, taps) the lean plan gives it;
  - a sealing face (O-ring gland or window seat, Ra 0.4-0.8 um) or an H7 sliding bore: outside. These set the argon
    seal and the bed's fit, a remade one costs weeks, BYU has no honing or lapping, and the outside price is small;
  - the T3 bore: wire EDM on PF's machine (bill line F1e, byu.py's edm level; outside if PF can't); BYU machines
    the block around it;
  - other pieces with a +-0.0005 in. (0.013 mm) feature: BYU, on the ME Prototyping Lab's CNC run by its assistants
    from a STEP file (no fee; stock only);
  - the rest: BYU, students on the ME Prototyping Lab's manual mill, lathe and saw after its one-on-one training.

    python make_buy.py      # writes make_buy.csv and prints the totals per decision
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FT = ROOT / "desktop-lpbf" / "fast-track"
OP = ROOT / "desktop-lpbf" / "pareto" / "outsourced-parts"
sys.path.insert(0, str(HERE.parent / "front"))

LEARN_SHOP = (1.4, 1.9, 2.8)    # a student's hours over a trained machinist's (shops_notes.md: 2.5-3x on the first parts,
                                # 1.3-1.5x once trained, plus a remake for a tight fit): low / expected / high
TA_STUDENT_H = (1.0, 1.5, 3.0)  # a student's own hours on a piece the assistants program and run: the STEP file, two
                                # appointments, the first-article check (estimate)
USD_KG = {"6061": 30.0, "304": 40.0, "316": 45.0, "Macor": 0.0, "PEEK": 0.0}   # small cut stock, retail (estimate)
DENS = {"6061": 2.70, "304": 8.0, "316": 8.0}

OUT_SEAL = {
    "MK-02a": "window seat: flatness 0.02 and Ra 0.8 um under the window's gasket (argon seal and the beam enclosure)",
    "MK-07": "rod-seal glands: Parker groove depth to 0.05 mm, Ra 0.4 um (the piston rod's argon seal)",
    "MK-03": "40.000 H7 bore, cylindricity 0.01, Ra 0.8 um: the bed's sliding fit, and BYU has no honing",
    "MK-29a": "25.000 H7 bore, concentric 0.02: the Ø25 bed's sliding fit",
    "MK-02g": "window seat (cube): flatness and Ra 0.4 um under the gasket",
    "MK-13": "cube top plate: O-ring face Ra 0.4 um (vacuum seal)",
    "MK-14": "cube bottom plate: O-ring face Ra 0.4 um (vacuum seal)",
    "MK-19b": "camera port: window seat and SM1 thread on a seal face",
    "MK-21a": "light port: window seat and SM1 thread on a seal face",
    "MK-21c": "cube port: O-ring face",
}
EDM = {"MK-24": "the 112.20 x 51.20 bore with R5 corners goes to PF's wire EDM (line F1e; outside if PF can't); "
                 "BYU machines the block"}
FIT_TO_PART = {"MK-22b": "bore cut to the measured collimator + 0.10: better made at BYU, next to the part it fits"}


def piece_sets():
    import space as S
    return dict(t3=set(S.T3_PIECES), d25=set(S.D25_PIECES), cube=set(S.CUBE_PIECES))


# pieces the T3 bed needs that aren't in the front's T3 list: the block's Macor standoffs, cut by hand in the front's
# vendor routes (space.py t3_route_levels: "Macor standoffs MK-24s cut by hand (2.3 h)")
T3_EXTRA = {"MK-24s"}


def used_by(pid, state, base, sets):
    if pid in base:
        return "every design (S1-FT-1)"
    if pid in sets["t3"] or pid in T3_EXTRA:
        return "T3 bed (E8 bars)"
    if pid in sets["d25"]:
        return "Ø25 sleeve"
    if pid in sets["cube"] or state == "FT-1V":
        return "vacuum cube (FT-1V)"
    return "monitoring (deferred in the knee)"


def stock_usd(p):
    key = next((k for k in USD_KG if k in (p.get("material") or "")), None)
    if key in ("Macor", "PEEK"):
        return 40.0, "bought blank or sheet (estimate)"
    vol = float(p.get("start_volume_cm3") or 0.0)
    if not key or vol <= 0:
        return 20.0, "estimate"
    kg = vol * DENS.get(key, 2.7) / 1000.0
    return max(10.0, round(kg * USD_KG[key] * float(p.get("qty") or 1), 0)), f"{kg:.2f} kg of {key} a piece at ${USD_KG[key]:.0f}/kg"


def decide(pid, p, h, b, flat_disp, v1_route):
    route = (h.get("route") or "").lower()
    tol = (b.get("tightest_tol") or "")
    if "print" in (v1_route or "").lower():
        return "make: lab's H2D", "printed in PC on the lab's own printer (the front prices it at $0 but filament)"
    if flat_disp == "bought" or route.startswith("buy") or (h.get("route") or "").startswith("bought"):
        return "buy (catalog)", "a catalog part"
    if pid in OUT_SEAL:
        return "outsource", OUT_SEAL[pid]
    if flat_disp in ("flat", "already sheet") or "sheet" in route:
        return "outsource (flat)", ("laser-cut plate or bent sheet: the vendor's price is mostly the 6061 itself, and "
                                    "BYU keeps the counterbores and taps")
    if pid in EDM:
        return "make at BYU + wire EDM (PF)", EDM[pid]
    if pid in FIT_TO_PART:
        return "make at BYU: assistants' CNC", FIT_TO_PART[pid]
    if "0.0005" in tol:
        return "make at BYU: assistants' CNC", (f"a {tol.split(' at')[0]} feature: the ME Prototyping Lab's Haas, "
                                                "programmed and run by its assistants from the STEP file (no fee)")
    if "PEEK" in (p.get("material") or ""):
        return "make at BYU: students", "cut from bought 2 mm PEEK sheet (its thickness is used as bought): saw and drill"
    if "nozzle" in (p.get("name") or "").lower() or "collector" in (p.get("name") or "").lower():
        return "make at BYU: assistants' CNC", "gas channels: the Haas, by the assistants"
    return "make at BYU: students", "manual mill, lathe and saw at the ME Prototyping Lab after its training (no fee)"


BOUGHT = [
    # id, what, bought usd (lo, hi), BYU-made route, BYU usd (lo, hi), BYU hours (lo, exp, hi), decision, why
    ("M1d", "Recoater stage, Zaber X-LSM150B (as drawn)", (3004, 3004), "BYU belt stage: MGN12 rail, NEMA 17, GT2 belt, "
     "printed carriage; or a lead-screw stage", "stage_parts.csv A1/A2", (16, 26, 40), "make at BYU",
     "the recoater moves a blade at 10-100 mm/s with 6 um repeatability needed only along its travel; a rail and belt "
     "does it, and its firmware shares the piston's controller"),
    ("TH1, TH2", "Piston stage, Thorlabs KMTS50E/M bundle", (1986, 1986), "BYU ball-screw stage: SFU1204 on two MGN12H "
     "rails, NEMA 17 with a 5:1 gearbox, a home switch", "stage_parts.csv B", (18, 30, 45), "make at BYU",
     "the worst load is 33 N (T3, bed-recoater run), a 12 mm ball screw carries hundreds of N; a 30 um layer is 7.8 full "
     "steps through the gearbox on the 4 mm lead, and the stage only goes down between layers, so the load takes up "
     "the backlash (checks.md)"),
    ("E4", "Scan-head frame, 80/20 cut and tapped by 80/20", (1000, 1500), "uncut 80/20 sticks, cut on the shop's saw and "
     "end-tapped at BYU", "stage_parts.csv C", (6, 10, 16), "buy (80/20 cuts it)",
     "BYU could cut the same sections (square within 0.2 mm on a cold saw with a stop, so the frame's FEA holds), but "
     "uncut sticks ship oversize: their freight, $206-486 with the bars, cancels the $278 of 80/20's cutting, so the "
     "search never picks cut_byu"),
    ("H1, H1t3", "Cartridge heaters, LulzBot 24 V 50 W", (20, 30), "the same size from generic 3D-printer stock, 1.5x the "
     "count for spares", "stage_parts.csv D", (0, 0, 0), "buy (cheaper source)",
     "same Ø6 x 20 mm 24 V 50 W part; the cabinet's thermal fuse and over-temperature cut-out stay"),
    ("S1, S5", "Safety relay and interlock switches (G9SE, D4NS)", (1231, 1309), "the controls run's cheaper listed picks "
     "(Dold LG5925, IDEM INCH)", "controls/options.csv", (0, 0, 0), "buy (cheaper listed part)",
     "safety components are bought listed, never made; the controls run's cheaper picks pass its gate"),
    ("S4", "Room O2 monitor, Kele", (663, 1275), "Macurco OX-6 (relays and 4-20 mA, closes the argon valve)",
     "controls/options.csv CTL-O2-ROOM-OX6", (0, 0, 0), "buy (cheaper listed part)", "the controls run passes it"),
    ("G5", "Trace O2 analyzer, Alpha Omega 3000 used", (650, 780), "Delta F FA31110A used, as-is",
     "controls/options.csv CTL-O2-TRACE-DELTAF-USED", (0, 0, 0), "buy (cheaper used unit)", "the controls run passes it"),
    ("C2, C3", "Pi I/O node (Pi 5, MCC HATs, I/O modules)", (915, 1105), "Arduino Opta micro PLC with expansions",
     "controls/options.csv CTL-IO-OPTA", (0, 19, 19), "option", "saves about $450 for about 19 more hours of setup"),
    ("L10w", "Chilled-water loop parts (heat exchanger, pump, reservoir, fittings)", (3472, 3500),
     "a small recirculating chiller on 120 V for a laser that sheds under 1 kW", "stage_parts.csv F",
     (0, 0, 0), "option", "the loop needs Facilities' tie-in; a chiller needs its own circuit"),
    ("F1e", "Wire EDM of the T3 bore (outside shop)", (350, 1250), "BYU's PF Manufacturing Shop (or the MFGEN lab's "
     "TA-run wire EDM, fee not published)", "shops.csv; byu.py edm_levels", (0, 0, 0), "make at BYU: PF's wire EDM",
     "4.7-7.8 h of wire time plus 1-2 h of setup at PF's $65/h is $370-640, an internal charge with no sales tax, "
     "against $350-1,250 outside; students can't run a wire EDM. Ask PF its queue and whether it holds the bore's "
     "+/-0.0005 in. first"),
    ("H5", "Second heater zone: SOLO SL4848-VR-D, Crydom D1D20 SSR, heat sink", (256.36, 276.36),
     "none: one heater zone, the well block left unheated (bed-recoater BR-H-STOCK); the T3 bore drawn 0.12 mm longer",
     "bed-recoater/options.csv BR-H-STOCK-D40, BR-H-STOCK-T3", (0.5, 1, 2), "drop (one heater zone)",
     "the bed-recoater run's two cheaper picks use it: with the block unheated the plate sheds its laser heat faster, "
     "so the first three E8 bars take 4.1 h against 8.4 h with the block at set point; the plate outgrows its bore by "
     "118 um end to end, so the bore is drawn longer"),
    ("B1", "Workbench 72 x 36 in., 1-3/4 in. maple top, 14 ga steel legs (Global Industrial 606987BL)", (769, 769),
     "a frame welded or bolted at BYU from steel tube under a bought maple top", "Global Industrial 72 x 36 x 1-3/4 in. "
     "maple top, square edge: $419.95 (search snippet, 2026-12-14)", (8, 14, 24), "buy",
     "the maple top alone is $412-560, so a BYU frame saves at most about $200-300 for 8-24 h, and the fixturing FE "
     "(PR 421) and the anchor clips (B7) were drawn on this bench"),
    ("C6", "Control cabinet (as drawn, built at BYU)", (1000, 1500), "already built at BYU (CTL-PANEL-DIY)",
     "controls/options.csv", (0, 0, 0), "make at BYU (as the front)", "a UL 508A panel shop costs $4,000-10,000"),
    ("L3, L4, L5b, L8b, L9, G5, G6", "Scan head, lens, scan card, window, beam dump, O2 analyzers", (0, 0),
     "none", "", (0, 0, 0), "buy", "optics and sensors; a used hurrySCAN 25 at $1,286-1,360 costs less than a galvo set "
     "rated for 300 W, and building one means coated mirrors and servo tuning; the cheaper scan controllers (OPAL, "
     "JCZ) fail the process run's needs (pre-alpha firmware; a marking board's laser port)"),
    ("S2, S15, S18, S19, S21, S23, S26", "Safety kit (eyewear, FR coats, tools, spill kit, storage, bump test, LOTO)",
     (0, 0), "none", "", (0, 0, 0), "buy", "safety is never traded; owned items are in inventory.csv"),
    ("S3, S20, S13, S14, G1", "Owned: Class D extinguisher (Amerex B570), explosion-proof vacuum (Nilfisk CFM 118EXP), "
     "the atomizer's respirators and filters, a spare argon regulator", (4575, 4575), "none: the lab owns them",
     "inventory.csv", (0, 0, 0), "owned (counted at $0 after its check)",
     "counted at $0 once each passes its check in inventory.csv (the vacuum's nameplate and Nilfisk's approval for "
     "AlSi10Mg, the masks' fit tests, the regulator's fitting and range; the extinguisher counts now); a failed check "
     "means buying it, which is in each design's high end; safety items are never made"),
]


def main():
    hrs = {r["pid"]: r for r in csv.DictReader(open(FT / "fab" / "out" / "hours.csv"))}
    best = {r["pid"]: r for r in csv.DictReader(open(OP / "out" / "best.csv"))}
    pieces = json.load(open(FT / "fab" / "out" / "pieces.json"))
    pieces = {p["pid"]: p for p in (pieces["pieces"] if isinstance(pieces, dict) else pieces)}
    flat = {p["pid"]: p for p in json.load(open(FT / "flat" / "out" / "hours_flat.json"))["pieces"]}
    lean = {r["piece"]: r for r in csv.DictReader(open(FT / "lean" / "out" / "made-parts.csv"))}
    tolmap = {}
    for r in csv.DictReader(open(OP / "options.csv")):
        try:
            fm = json.loads(r["function_metrics"])
        except Exception:
            continue
        pid = r["part_numbers"]
        if "tightest_tol" in fm and pid not in tolmap:
            tolmap[pid] = dict(tightest_tol=fm["tightest_tol"], roughness=fm.get("roughness", ""))
    sets = piece_sets()
    base = set(lean)
    rows = []
    for pid, h in hrs.items():
        p = pieces.get(pid, {})
        b = best.get(pid, {})
        fd = flat.get(pid, {}).get("disposition", "")
        dec, why = decide(pid, p, h, tolmap.get(pid, {}), fd, lean.get(pid, {}).get("v1_route", ""))
        t = (float(h["low_h"]), float(h["total_h"]), float(h["high_h"]))
        stud = tuple(round(t[i] * LEARN_SHOP[i], 1) for i in range(3)) if dec.startswith("make at BYU") else (0, 0, 0)
        ta = (0.0, 0.0, 0.0)
        if "assistants" in dec or "wire EDM" in dec:
            ta = t                                    # the assistants are trained: their hours as the estimate's
            stud = TA_STUDENT_H
        if dec.startswith("make: lab"):
            stud = (0.5, 0.75, 1.0)
        if dec.startswith("outsource (flat)"):
            fh = flat.get(pid, {}).get("flat", {})
            stud = tuple(round(float(fh.get(k, 0.0)) * LEARN_SHOP[i], 1) for i, k in enumerate(("low_h", "total_h", "high_h")))
        susd, sbasis = stock_usd(p) if dec.startswith("make at BYU") else (0.0, "")
        rows.append(dict(
            kind="made piece", id=pid, name=h["name"], state=h["state"],
            used_by=used_by(pid, h["state"], base, sets), qty=h["qty"], material=p.get("material", ""),
            tightest_tol=tolmap.get(pid, {}).get("tightest_tol", ""), roughness=tolmap.get(pid, {}).get("roughness", ""),
            seal=h["seal"], byu_route=h["route"], cam_h=h["cam_h"], setup_h=h["setup_h"], machine_h=h["run_h"],
            deburr_h=h["deburr_h"], trained_h_low=t[0], trained_h_exp=t[1], trained_h_high=t[2],
            student_h_low=stud[0], student_h_exp=stud[1], student_h_high=stud[2],
            assistant_h_low=ta[0], assistant_h_exp=ta[1], assistant_h_high=ta[2], stock_usd=susd, stock_basis=sbasis, outside_best=b.get("best_route", ""), outside_usd=b.get("best_usd", ""),
            outside_lead_days=b.get("best_lead_days", ""), need_by=b.get("need_by", ""), decision=dec, why=why,
            source="fast-track/fab/out/hours.csv; outsourced-parts/out/best.csv; fab/out/pieces.json"))
    for (i, what, busd, route, src, hh, dec, why) in BOUGHT:
        rows.append(dict(kind="bought line", id=i, name=what, state="", used_by="", qty="", material="",
                         tightest_tol="", roughness="", seal="", byu_route=route, cam_h="", setup_h="", machine_h="",
                         deburr_h="", trained_h_low="", trained_h_exp="", trained_h_high="",
                         student_h_low=hh[0], student_h_exp=hh[1], student_h_high=hh[2], assistant_h_low="",
                         assistant_h_exp="", assistant_h_high="", stock_usd="",
                         stock_basis=src, outside_best="bought as in the knee's bill", outside_usd=f"{busd[0]}-{busd[1]}",
                         outside_lead_days="", need_by="", decision=dec, why=why, source=src))
    with open(HERE / "make_buy.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    # totals for the knee's pieces (every design + T3 bed)
    tot = {}
    for r in rows:
        if r["kind"] != "made piece" or r["used_by"] not in ("every design (S1-FT-1)", "T3 bed (E8 bars)"):
            continue
        k = (r["used_by"], r["decision"])
        a = tot.setdefault(k, [0, 0.0, 0.0, 0.0, 0.0])
        a[0] += 1
        a[1] += float(r["outside_usd"] or 0)
        a[2] += float(r["student_h_exp"] or 0)
        a[3] += float(r["stock_usd"] or 0)
        a[4] += float(r["assistant_h_exp"] or 0)
    for k, v in sorted(tot.items()):
        print(f"{k[0]:26s} {k[1]:32s} {v[0]:3d} pieces  outside ${v[1]:8.0f}  student h {v[2]:6.1f}  "
              f"assistant h {v[4]:5.1f}  stock ${v[3]:6.0f}")
    return rows


if __name__ == "__main__":
    main()
