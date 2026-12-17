#!/usr/bin/env python3
"""Chapter 2 of the every-step video: making the parts. Writes storyboard.json next to this file.

Every number on screen is read here from the repository's files (or computed from them), with its tag:

- the shop plan of PR 466 (issue 455), read with `git show origin/claude/issue-455-20261216-0210:<path>`:
  `shop/out/routes.csv` (each piece's route, steps, gate, fallback, hours), `shop/out/break-plan.csv` (the winter-break
  schedule: which piece on which machine on which day), `shop/out/summary.json`, `shop/machines.csv`;
- `fab/out/cam.json`, `fab/out/pieces.json`, `fab/out/setup-sheets.md`, `fab/gcode/*.ngc` (cycle times recounted by
  `gcode_anim.py` from the programs' feeds), `fab/review-r3.md`, `fab/README.md`;
- `flat/out/parts_flat.md` (what each vendor part becomes), `pareto/byu-built/make_buy.csv` (the vendor and its
  instant quote), `printed/out/slice.csv` and `printed/README.md` (the H2D prints), `tooling-bom.csv` (instruments).

People are named by role only (builder A, B and C, the remote reviewer, the lab assistant, the PI).

    /tmp/venv/bin/python build_storyboard.py           # writes storyboard.json
"""
from __future__ import annotations

import csv
import io
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
FT = ROOT / "desktop-lpbf/fast-track"
REL = "desktop-lpbf/fast-track/video/every-step/ch2"
SHOP_REF = "origin/claude/issue-455-20261216-0210"
sys.path.insert(0, str(HERE))
import gcode_anim as GA  # noqa: E402

# ------------------------------------------------------------------------------------------------ sources
def shop(path: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{SHOP_REF}:desktop-lpbf/fast-track/shop/{path}"],
                          capture_output=True, text=True, check=True).stdout


ROUTES = {r["pid"]: r for r in csv.DictReader(io.StringIO(shop("out/routes.csv")))}
BREAK = list(csv.DictReader(io.StringIO(shop("out/break-plan.csv"))))
SUMMARY = json.loads(shop("out/summary.json"))
MACHINES = {r["id"]: r for r in csv.DictReader(io.StringIO(shop("machines.csv")))}
PIECES = {q["pid"]: q for q in json.loads((FT / "fab/out/pieces.json").read_text())["pieces"]}
CAM = json.loads((FT / "fab/out/cam.json").read_text())
CS = {s["setup"]: s for s in CAM["setups"]}
TOOLS = CAM["tools"]
MAKEBUY = {r["id"]: r for r in csv.DictReader(open(ROOT / "desktop-lpbf/pareto/byu-built/make_buy.csv"))}
SLICE = {r["piece"]: r for r in csv.DictReader(open(FT / "printed/out/slice.csv"))}
FLAT = {}
for ln in (FT / "flat/out/parts_flat.md").read_text().splitlines():
    m = re.match(r"\| (MK-\w+) [^|]*\| [^|]*\| (.*?) \| (.*?) \|", ln)
    if m:
        FLAT[m.group(1)] = (re.sub(r"\*\*", "", m.group(2)), m.group(3))


def sheet_blocks():
    out = {}
    txt = (FT / "fab/out/setup-sheets.md").read_text()
    for b in re.split(r"\n(?=## MK-)", txt):
        m = re.match(r"## (MK-\w+_[A-Z]):", b)
        if not m:
            continue
        g = re.search(r"\*\*G54:\*\* from the stock's top front-left corner, dx ([-+\d.]+), dy ([-+\d.]+), "
                      r"dz ([-+\d.]+)", b)
        out[m.group(1)] = {
            "hold": re.search(r"\*\*Holding:\*\* (.*)", b).group(1),
            "g54": (float(g.group(1)), float(g.group(2)), float(g.group(3))) if g else None,
            "tools": re.findall(r"\n  - (T\d+) ", b),
        }
    return out


SHEETS = sheet_blocks()
ANIM = {s: GA.summary(s, CS, TOOLS) for s in GA.ch2_setups(CS)}

# ------------------------------------------------------------------------------------------------ helpers
BEATS: list[dict] = []
SEC = ""


def F(k, v, tag=None):
    d = {"k": k, "v": str(v)}
    if tag:
        d["tag"] = tag
    return d


def add(heading, say, visual, facts=(), gap="", min_s=0):
    b = {"section": SEC, "heading": heading, "say": say, "visual": visual, "facts": list(facts)[:6], "gap": gap}
    if min_s:
        b["min_s"] = min_s
    BEATS.append(b)


def title(text, sub, say):
    BEATS.append({"section": SEC, "heading": text, "say": say, "visual": {"type": "title", "text": text, "sub": sub},
                  "facts": [], "gap": ""})


def L(title_, rows, full=False):
    """A list visual; rows are (text, value, tag) tuples."""
    v = {"type": "list", "title": title_, "rows": []}
    for r in rows:
        t, val, tg = (list(r) + ["", ""])[:3]
        row = {"text": t}
        if val:
            row["value"] = val
        if tg:
            row["tag"] = tg
        v["rows"].append(row)
    if full:
        v["full"] = True
    return v


def T(title_, cols, rows, tags=None, full=False):
    v = {"type": "table", "title": title_, "cols": cols, "rows": rows}
    if tags:
        v["tags"] = tags
    if full:
        v["full"] = True
    return v


def IMG(name, caption=""):
    v = {"type": "image", "path": f"{REL}/assets/{name}"}
    if caption:
        v["caption"] = caption
    return v


def CLIP(setup):
    a = ANIM[setup]
    return {"type": "clip", "path": f"/tmp/es/ch2/{setup}.mp4", "t0": 0.0, "t1": round(a["clip_s"], 2), "speed": 1.0}


def h(x, nd=1):
    return f"{float(x):.{nd}f}"


def rt(pid, col):
    return float(ROUTES[pid][col] or 0)


def tools_short(setup):
    out = []
    for t in SHEETS[setup]["tools"]:
        n = GA.tool_text(TOOLS, int(t[1:]))
        n = re.sub(r"\s*\([\d.]+ mm\)", "", n)
        n = n.replace("3-flute carbide end mill", "end mill").replace("2-flute carbide end mill", "end mill")
        n = n.replace(", long series", " long").replace(", jobber", "").replace(" carbide spot drill", " spot drill")
        n = n.replace(", long reach", " long")
        out.append(f"{t} {n}")
    return ", ".join(out)


def setup_facts(setup, extra=()):
    a, sh = ANIM[setup], SHEETS[setup]
    fs = [F("Holding", sh["hold"], "source" if re.search(r"\d", sh["hold"]) else None),
          F("Tools", tools_short(setup), "source"),
          F("Cycle", f"{a['cycle_min']:.2f} min" if a["cycle_min"] < 1 else f"{a['cycle_min']:.1f} min", "model")]
    if sh["g54"]:
        dx, dy, dz = sh["g54"]
        fs.append(F("G54", f"stock's top front-left corner {dx:+.2f}, {dy:+.2f}, {dz:+.2f}", "source"))
    if CS[setup].get("repeat", 1) > 1:
        fs.append(F("Runs", f"× {CS[setup]['repeat']} (indexed)", "source"))
    return fs + list(extra)


def vend(pid):
    r = ROUTES[pid]["recommended"]
    return "OSH Cut" if r.startswith("OSH") else "SendCutSend"


def quote(pid):
    m = MAKEBUY.get(pid)
    if not m or not m["outside_usd"]:
        return None
    return F("Quote", f"${float(m['outside_usd']):.2f}, {m['outside_lead_days']} working days", "source")


# The break plan names its three builders; this video names them by role only. The table keys are the first ten
# hex digits of the sha256 of each name as break-plan.csv writes it, so no name is written here.
ROLES = {'9ae4bc0e32': 'builder A', '300648cea3': 'builder B', 'e07451d956': 'builder C'}


def role(person):
    import hashlib
    return ROLES.get(hashlib.sha256(person.encode()).hexdigest()[:10], "a builder")


def session(date_, machine, pieces):
    """The break plan's session for these pieces on this machine: 'Mon 12-21, 6.4 h (2.8-9.2), builder B'.
    An exact match of the piece list wins over a row that lists more pieces."""
    rows = [r for r in BREAK if r["date"] == date_ and r["machine_or_work"] == machine]
    hit = [r for r in rows if set(r["pieces_or_task"].split()) == set(pieces)] or \
          [r for r in rows if set(pieces) <= set(r["pieces_or_task"].split())]
    if not hit:
        raise KeyError((date_, machine, pieces))
    r = hit[0]
    lo, ex, hi = (float(r[k]) for k in ("hours_low", "hours_expected", "hours_high"))
    rng = f" ({r['hours_low']}-{r['hours_high']})" if lo <= ex <= hi and lo < hi else ""
    return f"{r['weekday']} {MON[date_[5:7]]} {int(date_[8:])}, {r['hours_expected']} h{rng}, " \
           f"{role(r['person'])}"


MON = {"12": "Dec", "01": "Jan"}


DRW = "fab drawing, views only (fab/drawings/)"

# ================================================================================================ opening
SEC = "Making parts"
n_ft1 = [p for p, r in ROUTES.items() if r["state"] in ("S1", "S2", "FT-0", "FT-1")]
first = {}
for p in n_ft1:
    rr = ROUTES[p]["route_here"].split(" -> ")
    rec = ROUTES[p]["recommended"]
    if rec.startswith("OSH") or rec.startswith("SendCutSend"):
        first[p] = vend(p)
    elif rec == "buy":
        first[p] = "buy"
    else:
        first[p] = next((x for x in rr if x not in ("saw",)), rr[0])
cnt = {}
for p, m in first.items():
    cnt[m] = cnt.get(m, 0) + 1
WAIT = ["MK-08a", "MK-08b", "MK-08c", "MK-08d", "MK-08e", "MK-15d"]
n_later = len([p for p, r in ROUTES.items() if r["state"] in ("FT-1T3", "FT-1V")])

title("Making parts",
      f"Every piece FT-1 needs, in the order the winter-break plan makes them: {len(n_ft1)} pieces from S1 to FT-1",
      "Chapter 2. Making the parts. Every piece FT-1 needs is machined here, printed, or cut by a vendor, in the "
      "order the winter-break plan makes them.")

add("What this chapter shows",
    f"FT-1 needs {len(n_ft1)} made pieces. Each machined piece gets its stock, its setups, the toolpath from its real "
    "program, and the measurement that releases it to assembly. Printed parts and vendor parts appear on the day "
    "they are printed or arrive.",
    L("FT-1's pieces, by where they are made", [
        ("Turned on the ST-25Y mill-turn", str(cnt.get("ST-25Y", 0)), "source"),
        ("Milled on the DM-1", str(cnt.get("DM-1", 0)), "source"),
        ("Milled on the VF-4 (4th axis)", str(cnt.get("VF-4", 0)), "source"),
        ("Printed on the H2D", str(cnt.get("H2D", 0)), "source"),
        ("Laser cut by OSH Cut", str(cnt.get("OSH Cut", 0)), "source"),
        ("Laser cut by SendCutSend", str(cnt.get("SendCutSend", 0)), "source"),
        ("Bought (a clamp collar)", str(cnt.get("buy", 0)), "source"),
        ("of these, waiting on a design decision", str(len(WAIT)), "gap"),
        ("FT-1T3 and FT-1V pieces: not in this video", str(n_later), "source"),
    ]),
    [F("Source", "shop plan, PR 466: shop/out/routes.csv", "source"),
     F("Order", "shop/out/break-plan.csv, Dec 17 to Jan 6", "source"),
     F("Dates", "planned, not booked", "estimate")], min_s=9)

add("The shop's machines",
    "The machines are the ones issue 455 lists in the ME prototyping lab: a Haas mill-turn, two Haas mills, two "
    "routers, a press brake, a plasma table and a CO2 laser. A lab assistant runs or signs off every Haas session.",
    T("117 EB and the lab (shop/machines.csv)", ["Machine", "Size and key spec", "Used here for"], [
        ["Haas ST-25Y mill-turn", "Ø298 × 572 mm cut, 3 in. bar, live tools, Y ±51", "the 21 turned pieces"],
        ["Haas DM-1 drill-mill", "508 × 406 × 394 mm, 10,000 rpm, 18+1 tools", "small and medium milled pieces"],
        ["Haas VF-4 with a rotary", "1270 × 508 × 635 mm, 8,100 rpm", "large plates, tilted faces, slitting"],
        ["ShopSabre PRO 404 router", "1524 × 1270 × 305 mm cut area", "PEEK plates (after FT-1)"],
        ["ShopSabre IS-M 408 router", "1270 × 2489 × 305 mm cut area", "spoilboards, fixture plates, templates"],
        ["Langmuir Titan 25T brake", "25 t, 838 mm bend length", "fallback: re-bending a changed part"],
        ["Plasma table", "make and bed size not given", "fallback: blanks for a changed part"],
        ["Epilog CO2 laser", "1016 × 711 mm work area", "engraved IDs, drill templates"],
    ], tags=["source"] * 6 + ["gap", "source"], full=True), min_s=10)

add("The printers",
    "The printers are the lab's H2D, the open-frame Bambu and Prusa printers, and a Form 4 resin printer. Only the "
    "H2D has a heated chamber for polycarbonate, so it prints the four parts that go on the machine.",
    T("Printers (shop/machines.csv)", ["Printer", "Build volume", "Used here for"], [
        ["Bambu Lab H2D (the lab's)", "325 × 320 × 325 mm, 65 °C chamber", "the four PC parts on the machine"],
        ["Bambu Lab A1, A1 mini (2)", "256³ and 180³ mm", "fit-check copies, mounts"],
        ["Prusa MK3S, MK4S", "250 × 210 × 210-220 mm", "fit-check copies"],
        ["Prusa XL 5-tool", "360 × 360 × 360 mm", "beam-tube half-shells, deck template"],
        ["Formlabs Form 4", "200 × 125 × 210 mm, resin", "cold-flow copies, jigs and gauges"],
        ["Bambu Lab H3C", "330 × 320 × 325 mm", "not here yet: a few months"],
    ], tags=["source"] * 6, full=True), min_s=7)

hrs = SUMMARY["hours"]["recommended"]
add("Shop hours to FT-1, by machine",
    f"To FT-1, the plan's shop work is about {round(hrs['people_and_machines']['to_ft1'])} hours of people and "
    "machines. The bench and the CAM take the most; of the machines, the mill-turn is the busiest, so it is booked "
    "first.",
    T("Recommended mix, S1 to FT-1 (shop/out/summary.json)", ["Machine or work", "Hours to FT-1", "Every piece"], [
        ["ST-25Y mill-turn", h(hrs["ST-25Y"]["to_ft1"]), hrs["ST-25Y"]["all"]],
        ["DM-1", h(hrs["DM-1"]["to_ft1"]), hrs["DM-1"]["all"]],
        ["VF-4", h(hrs["VF-4"]["to_ft1"]), hrs["VF-4"]["all"]],
        ["Bench: deburr, taps, potting, receiving", h(hrs["hand"]["to_ft1"]), hrs["hand"]["all"]],
        ["CAM at a desk (allowance)", h(hrs["CAM"]["to_ft1"]), hrs["CAM"]["all"]],
        ["People and machines", h(hrs["people_and_machines"]["to_ft1"]), hrs["people_and_machines"]["all"]],
        ["H2D printing, unattended", h(hrs["H2D"]["to_ft1"]), hrs["H2D"]["all"]],
    ], tags=["model"] * 7), [
        F("Basis", "fab model's allowances moved onto the machines (route.py)", "model"),
        F("Outside cutting", f"${SUMMARY['hours']['recommended']['outside_cut_usd_low']} low end, 30 pieces",
          "source"),
        F("Timed?", "no piece has been made or timed", "gap")], min_s=8)

add("Who does the work, and how",
    "Three builders do the shop work over the break, with a remote reviewer checking each day's programs and "
    "videos. One person runs each machine, a lab assistant runs or signs off every Haas session, and every session "
    "is filmed on a neck-mounted camera for review.",
    L("Roles in the break plan (shop/break-plan.md)", [
        ("Builder A: CAM, prints, bookings; the box on the VF-4", "Dec 17-18, Jan 4-6", "estimate"),
        ("Builders B and C: the Haas machines and the bench", "Dec 21 on", "estimate"),
        ("Remote reviewer: programs and videos, each shop day", "from Dec 19", "estimate"),
        ("117 EB lab assistant: runs or signs off each Haas session", "", ""),
        ("The PI: orders through ME Orders, approvals", "", ""),
        ("One person per machine; each machine at most", "7 h a day", "source"),
        ("Every session filmed on the neck-mounted POV camera", "", ""),
    ]), [F("Where", "Haas machines in 117 EB; assembly in CB 154", "source"),
         F("Break hours", "117 EB's hours over the break aren't known", "gap"),
         F("Not confirmed", "who signs people off over the break", "gap")], min_s=8)

add("Not done before the first cut",
    "Some things are not done before the first cut, and they show up as gaps through this chapter. The mill "
    "programs are posted for LinuxCNC, not for the Haas control, and none has been proven out on the machine's "
    "graphics. The mill-turn's programs are not written, and no piece has been made, timed or measured.",
    L("Open before any metal is cut (fab/review-r3.md, shop/README.md)", [
        ("A Haas post: the programs are LinuxCNC posts (M2, no %)", "", "gap"),
        ("A prove-out on the Haas control's graphics", "", "gap"),
        ("Programs for the ST-25Y mill-turn", "none", "gap"),
        ("Ramp entries into pockets and profiles (they plunge)", "", "gap"),
        ("Walls deeper than the flutes: MK-15c_C", "28 vs 25.4 mm", "source"),
        ("... and MK-11b_A (now cut by a vendor)", "10.0 vs 9.5 mm", "source"),
        ("Tool numbers up to T36; the DM-1 holds", "18+1", "source"),
        ("Fixtures: sacrificial plates, soft jaws, disc plate", "not drawn", "gap"),
        ("Nothing confirmed with the shop yet", "", "gap"),
    ]), [F("Programs", "138 mill setups, 428 operations, posted", "source"),
         F("Checked by", "two G-code checkers and a voxel cut (agent)", "source"),
         F("Checked by a machinist", "no", "gap")],
    gap="Not done: a Haas post, a prove-out, and every ST-25Y program", min_s=10)

add("How to read a toolpath clip",
    "Each clip is a top view of one setup, drawn from its posted program. The blue is what the tool has cut, dark "
    "at the top face and light at the bottom of the stock. Dashed gray lines are rapids, the orange ring is the "
    "tool at its real diameter, and the clock is machine time from the program's own feeds, run as a time-lapse.",
    L("The clips (gcode_anim.py)", [
        ("Top view of one setup; the spindle comes down from above", "", ""),
        ("Gray box: the stock, at its sawn size", "", ""),
        ("Blue: what the tool has cut, dark = shallow, light = deep", "", ""),
        ("Dashed gray: rapid moves", "", ""),
        ("Orange ring: the tool, at its real diameter", "", ""),
        ("Clock: feeds as programmed, rapids at 25.4 m/min", "model", "model"),
        ("Amber, bottom right: the time-lapse factor", "", ""),
        ("FALLBACK: a posted mill program the plan doesn't use", "", ""),
    ]), [F("Programs", "fab/gcode/*.ngc (FreeCAD 1.0.2, linuxcnc post)", "source"),
         F("Recount check", "within 0.01 min of cam.json, all 32 setups", "model"),
         F("Not shown", "tool changes, loading, touch-off", "")], min_s=10)

# ================================================================================================ Thu Dec 17
SEC = "Thu Dec 17"
title("Thursday, December 17",
      "Orders go out · the H2D prints the target stand · fit-check prints · CAM for Monday",
      "Thursday, December 17. Nothing is cut yet.")

add("The orders go out (chapter 1)",
    "The orders from chapter 1 go out today: bar and plate for the shop from McMaster, and the flat parts from the "
    "two laser-cutting vendors. The plan expects the stock on Monday, the OSH Cut parts on Tuesday, and the "
    "SendCutSend parts the Monday after Christmas.",
    L("When things arrive, in the plan (shop/break-plan.md)", [
        ("Shop stock from McMaster, ordered Dec 17", "Mon Dec 21", "estimate"),
        ("OSH Cut parts, will-call in Spanish Fork", "Tue Dec 22", "estimate"),
        ("SendCutSend parts", "Mon Dec 28", "estimate"),
        ("The purge box (E1): no lead time on its page", "Jan 4", "gap"),
        ("Black anodizing of the port blocks: finisher not chosen", "", "gap"),
    ]), [F("Orders", "the PI, through ME Orders", ""),
         F("Booked", "nothing is booked or ordered yet", "gap"),
         F("Details", "every order line: the ordering chapter", "")], min_s=6)

s18 = SLICE["MK-18a"]
add("H2D: the guide-laser target stand",
    "First on the H2D: the guide-laser target stand, in polycarbonate, about five hours unattended. Before sending, "
    "the builder reads both installed nozzle diameters off the printer. This print uses one nozzle, and it must be "
    "0.2 or 0.4 millimeters.",
    IMG("drw-MK-18a.png", "drawn as a milled block; printed as a ribbed shell"),
    [F("Printer", "H2D, one 0.4 mm nozzle, PC", "source"),
     F("Profile", s18["profile"].split(", ", 1)[1], "source"),
     F("Time", f"{h(s18['hours_each'])} h printer, {s18['filament_g_total']} g", "model"),
     F("Check first", "both nozzle diameters, read off the printer", ""),
     F("Session", session("2026-12-17", "H2D", ["MK-18a"]), "estimate")])

add("Fit-check copies on the open printers",
    "The open printers start plastic copies for fit checks: the window stack, the beam tube's half-shells, and the "
    "T3 parts. They let the team check the fits on the box door and the beam's clearance before the lathe and the "
    "slitting saw commit to metal.",
    T("Fit-check prints (printed/out/slice.csv)", ["Copy", "Printer", "Hours"], [
        ["Window ring, slide holder base and cover", "A1 or MK4S, PLA", h(float(SLICE["MK-02a"]["hours_each"]) +
                                                                         float(SLICE["MK-02d"]["hours_each"]) +
                                                                         float(SLICE["MK-02e"]["hours_each"]), 2)],
        ["Beam-tube half-shells", "XL", h(SLICE["MK-10a"]["hours_each"], 2)],
        ["T3 well block and heater plate", "MK4S or A1", h(float(SLICE["MK-24"]["hours_each"]) +
                                                           float(SLICE["MK-25"]["hours_each"]), 2)],
        ["T3 nozzle and collector, cold flow", "Form 4, Clear V5", "not sliced"],
    ], tags=["model", "model", "model", "gap"]),
    [F("Profile", "0.28 mm, 2 walls, 10 % gyroid, PLA or PETG", "source"),
     F("Checks", "O-ring seats, the slide's swap; beam margin 2.1 mm", "source"),
     F("Who", "builder A", "")])

add("CAM: check Monday's drill-mill programs",
    "At a desk, Monday's drill-mill programs are checked against their setup sheets and simulated in CAMotics or "
    "NC Viewer. They are LinuxCNC posts with tool numbers up to 36, and the DM-1's changer holds 19 tools, so the "
    "Haas post still has to be made and the tools renumbered.",
    L("Before a program goes to the DM-1 (fab/out/setup-sheets.md)", [
        ("Read the setup sheet: holding, stock, G54, tools", "", ""),
        ("Simulate the program in CAMotics or NC Viewer", "", ""),
        ("Post it for the Haas control", "not done", "gap"),
        ("Renumber the tools to the DM-1's pockets", "T36 → 18+1", "gap"),
        ("Remote reviewer checks Monday's CAM", "Sun Dec 20", "estimate"),
    ]), [F("Pieces", "brackets, gussets, collimator adapter", ""),
         F("Session", session("2026-12-17", "CAM", ["MK-09c", "MK-09g", "MK-22b"]), "estimate"),
         F("Post", "linuxcnc, M2, no %, G54 at the model's origin", "source")],
    gap="No Haas post yet: the programs can't run on the DM-1 as posted")

# ================================================================================================ Fri Dec 18
SEC = "Fri Dec 18"
title("Friday, December 18", "The target stand at the bench · CAM for the window stack · the DM-1 hand-off video",
      "Friday, December 18.")

add("Target stand: inserts, check, label",
    "The target stand comes off the plate. Four heat-set inserts go in for the target, and the top is checked flat "
    "to a tenth of a millimeter; if it isn't, it is faced on the mill or sanded on glass. Then it is marked guide "
    "laser only.",
    L("At the bench (printed/README.md §4)", [
        ("Remove it from the plate; clean up", "", ""),
        ("4 × M3 heat-set inserts for the target", "", "source"),
        ("M5 counterbores with washers for the deck screws", "", "source"),
        ("Top flat to 0.1 mm, else face it or sand on glass", "0.1 mm", "source"),
        ("Mark it 'guide laser only'", "", ""),
    ]), [F("Bench", f"{session('2026-12-18', 'hand', ['MK-18a'])}", "estimate"),
         F("Why 0.1 mm", "a 0.1 mm height error moves a mark 13 µm", "source"),
         F("Height", "51.43 ±0.05 is the milled stand's; the print's isn't set", "gap"),
         F("With", "surface plate and feeler: not in the tooling list", "gap")])

add("The DM-1 hand-off video",
    "Before the break, builder A records the DM-1's setup and proves out Monday's programs on the control's "
    "graphics, on the neck camera, and writes hand-off notes for builders B and C. That prove-out needs the Haas "
    "post, which doesn't exist yet.",
    L("Hand-off (shop/out/break-days.md)", [
        ("Record the DM-1 setup on the POV camera", "", ""),
        ("Prove out the posted programs on the control's graphics", "", "gap"),
        ("Write hand-off notes for builders B and C", "", ""),
        ("CAM for the collimator adapter and the window stack", "", ""),
    ]), [F("CAM", session("2026-12-18", "CAM", ["MK-22b", "MK-02a", "MK-02b"]), "estimate"),
         F("Reviewed", "remote video review on Mon Dec 21", "estimate")],
    gap="The prove-out needs a Haas post first")

add("The weekend: remote review",
    "Over the weekend nobody is in the shop. The remote reviewer checks the order list and Monday's programs, and "
    "builder C reads the drawings and setup sheets and simulates the first programs.",
    L("Sat Dec 19 and Sun Dec 20 (remote)", [
        ("Order list checked against parts.csv and the vendor pages", "Sat", "estimate"),
        ("Monday's CAM and the hand-off notes reviewed", "Sun", "estimate"),
        ("S1 and S2 drawings and setup sheets read; S1 programs simulated", "Sat-Sun", "estimate"),
        ("Questions for 117 EB: sign-off, tooling, stock storage", "", ""),
    ]), [F("Where", "remote; comments on issue 455", "source")])

# ================================================================================================ Mon Dec 21
SEC = "Mon Dec 21"
title("Monday, December 21", "Stock arrives · DM-1: brackets, gussets, collimator adapter · ST-25Y: window ring "
      "and flange", "Monday, December 21. The stock arrives and the first metal is cut.")

add("Stock in, blanks sawn",
    "The bar and plate from McMaster arrive. Each blank is sawn just before its session; a saw isn't on the "
    "machine list, so the shop's own saw has to be confirmed.",
    T("This week's stock (fab/out/pieces.json)", ["Piece", "Stock"], [
        ["Angle brackets (4)", PIECES["MK-09c"]["stock"]],
        ["Gussets (2)", PIECES["MK-09g"]["stock"]],
        ["Collimator adapter", PIECES["MK-22b"]["stock"].split(":")[0]],
        ["Window ring, flange", "round 6061 bar slugs (size not chosen)"],
        ["Lens collar", PIECES["MK-10c"]["stock"]],
        ["Beam tube", PIECES["MK-10a"]["stock"]],
    ], tags=["source", "source", "source", "gap", "source", "source"]),
    [F("Arrives", "Mon Dec 21 (ordered Dec 17)", "estimate"),
     F("Saw", "not on the machine list: confirm", "gap"),
     F("Part numbers", "stock PNs not read for most bars", "gap")])

# ---- MK-09c
r = ROUTES["MK-09c"]
add("Angle brackets: four from one length of angle",
    "On the DM-1, builder B starts with four angle brackets that tie the head plates to the cross-beams. They come "
    "from one six-inch length of aluminum angle, sawn into four 30 millimeter pieces.",
    IMG("drw-MK-09c.png", DRW),
    [F("Stock", PIECES["MK-09c"]["stock"], "source"),
     F("Qty", "4", "source"),
     F("Route", r["route_here"].replace(" -> ", " → "), "source"),
     F("Hours", f"DM-1 {h(rt('MK-09c', 'h_DM1'))} h, bench {h(rt('MK-09c', 'h_hand'))} h", "estimate"),
     F("Session", session("2026-12-21", "DM-1", ["MK-09c"]), "estimate")])
add("Brackets, setup A: two 5.5 mm holes",
    "Setup A: four brackets in the vise against a stop, one leg down. A long-series 5.5 millimeter drill pecks two "
    "holes through the other leg.",
    CLIP("MK-09c_A"), setup_facts("MK-09c_A"),
    gap="The program cuts one bracket; four in the vise need four work offsets, not posted")
add("Brackets, setup B: one 6.6 mm hole",
    "Setup B turns them over, the drilled leg down, for one 6.6 millimeter hole through the second leg.",
    CLIP("MK-09c_B"), setup_facts("MK-09c_B"))
add("Brackets: deburr and release",
    "At the bench the brackets are deburred and their holes checked. The drawing gives no tight tolerance, so the "
    "general one applies: a tenth of a millimeter at this size.",
    IMG("drw-MK-09c.png", DRW),
    [F("Tolerance", "ISO 2768-m: ±0.1 to 30 mm, ±0.2 to 120 mm", "source"),
     F("Edges", "broken 0.2-0.5 × 45°", "source"),
     F("With", "calipers: not in the tooling list", "gap"),
     F("Bench", session("2026-12-21", "hand", ["MK-09c", "MK-09g"]), "estimate")])

# ---- MK-09g
add("Gussets: two trapezoids from 5/16 in. plate",
    "Next, two small gussets that brace the head plate over the laser's input. They are cut from five-sixteenths "
    "inch plate.",
    IMG("drw-MK-09g.png", DRW),
    [F("Stock", PIECES["MK-09g"]["stock"], "source"),
     F("Qty", "2", "source"),
     F("Hours", f"DM-1 {h(rt('MK-09g', 'h_DM1'))} h, bench {h(rt('MK-09g', 'h_hand'))} h", "estimate"),
     F("Session", "with the brackets, same DM-1 session", "estimate")])
add("Gussets, setup A: the outline",
    "Setup A profiles the trapezoid with a half-inch end mill. The blank is screwed to a sacrificial plate, or both "
    "gussets come from one blank, held on tabs.",
    CLIP("MK-09g_A"), setup_facts("MK-09g_A"))
add("Gussets, setup B: an M5 tap drill in the plate edge",
    "Setup B stands each gusset on edge in the vise and drills one M5 tap hole into that edge.",
    CLIP("MK-09g_B"), setup_facts("MK-09g_B"))
add("Gussets, setup C: two M5 tap drills in the top edge",
    "Setup C turns it onto another edge for two more M5 tap holes. All three are tapped by hand at the bench.",
    CLIP("MK-09g_C"), setup_facts("MK-09g_C"))
add("Gussets: tap and release",
    "At the bench the three M5 holes in each gusset are tapped by hand and deburred. There is no M5 thread gauge "
    "in the tooling list, so these taps are checked with a screw.",
    IMG("drw-MK-09g.png", DRW),
    [F("Taps", "3 × M5 each, by hand", "source"),
     F("Thread gauge", "M5 go/no-go is an optional line, not bought", "gap"),
     F("Tolerance", "ISO 2768-m", "source"),
     F("Bench", session("2026-12-21", "hand", ["MK-09g", "MK-22b"]), "estimate")])

# ---- MK-22b
add("Collimator adapter: from 3-1/2 in. square bar",
    "The third drill-mill piece is the collimator adapter. It holds the laser's collimator upright on the scan "
    "head's input plate. It starts as a 40 millimeter slice of three-and-a-half inch square bar.",
    IMG("drw-MK-22b.png", DRW),
    [F("Stock", "6061 bar 3-1/2 × 3-1/2 in., sawn 40 long", "source"),
     F("Route", ROUTES["MK-22b"]["route_here"].replace(" -> ", " → "), "source"),
     F("Hours", f"DM-1 {h(rt('MK-22b', 'h_DM1'))} h, bench {h(rt('MK-22b', 'h_hand'))} h", "estimate"),
     F("Programs", f"{sum(ANIM[s]['cycle_min'] for s in ('MK-22b_A', 'MK-22b_B', 'MK-22b_C')):.1f} min, 3 setups",
       "model")])
add("Measure the collimator before boring",
    "Before the bore is cut, someone measures the real collimator. Its 27 millimeter diameter comes from photos, "
    "so the bore is cut to the measured size plus a tenth. The four tapped holes on the scan head's plate were "
    "measured only to half a millimeter, so they are checked too.",
    IMG("drw-MK-22b.png", DRW),
    [F("Bore as drawn", "27.10 +0.05/0", "source"),
     F("Rule", "measured diameter + 0.10", "source"),
     F("Collimator Ø", "27, from photos", "gap"),
     F("Plate's taps", "4 × M4 on Ø70, measured ±0.5", "source")],
    gap="The collimator's diameter is from photos: measure it before boring")
add("Adapter, setup A: face, flange outline, beam hole",
    "Setup A holds the bar by its sides, plate face up. It faces the face that seats on the input plate, cuts the "
    "flange's outline, and helixes the 18 millimeter beam hole through the 3 millimeter lip.",
    CLIP("MK-22b_A"), setup_facts("MK-22b_A"))
add("Adapter, setup B: sleeve, bore and flange holes",
    "Setup B flips it onto the flange's edges. The half-inch cutter clears round the sleeve and its clamp boss down "
    "to the flange, the three-quarter inch cutter helixes the collimator bore 33 millimeters deep, and four M4 "
    "clearance holes go through the flange.",
    CLIP("MK-22b_B"), setup_facts("MK-22b_B"))
add("Adapter, setup C: the clamp-screw hole",
    "Setup C lays it on its side for the clamp screw: a tap drill through the boss, and a clearance hole on the "
    "near side.",
    CLIP("MK-22b_C"), setup_facts("MK-22b_C"))
add("Adapter: slit the sleeve",
    "A slitting saw or the bandsaw cuts a 1.5 millimeter slit from the bore out through the boss, 26 millimeters "
    "long, stopping 2 millimeters short of the flange, so the screw can clamp the collimator.",
    IMG("drw-MK-22b.png", DRW),
    [F("Slit", "1.5 wide × 26 long, 2 mm short of the flange", "source"),
     F("Tool", "slitting saw or bandsaw", ""),
     F("Time", f"{int(PIECES['MK-22b']['manual'][0][1])} min", "estimate")])
add("Adapter: bore, face and hole circle",
    "The adapter is released when the bore measures 27.10 to 27.15 and is square to the plate face within five "
    "hundredths, the plate face is flat within two hundredths, and the four holes sit on their 70 millimeter "
    "circle.",
    IMG("drw-MK-22b.png", DRW),
    [F("Bore", "27.10 +0.05/0, square to the face 0.05", "source"),
     F("Plate face", "flat within 0.02", "source"),
     F("Holes A", "Ø70.0 ±0.1, on the flange's axes", "source"),
     F("Measure with", "telescoping gauge, micrometer, test indicator (K3, K2, K12)", "estimate"),
     F("Shop plan's gate", "none listed: these are the drawing's", "gap")])

# ---- MK-02a (ST-25Y)
add("Window ring: turned from round bar",
    "Meanwhile on the mill-turn, builder C turns the window ring for the box door. The shop plan makes it from "
    "round bar instead of plate, so the seat floor, the seat bore and the base face come from one chucking.",
    IMG("drw-MK-02a.png", DRW),
    [F("Stock", "round 6061 bar slug, in place of a 126 mm plate blank", "source"),
     F("Bar size", "not chosen", "gap"),
     F("Hours", f"ST-25Y {h(rt('MK-02a', 'h_ST25Y'))} h, bench {h(rt('MK-02a', 'h_hand'))} h", "estimate"),
     F("Session", session("2026-12-21", "ST-25Y", ["MK-02a", "MK-02b"]), "estimate")])
add("Window ring on the ST-25Y",
    "The lathe faces the base, bores the 100.5 millimeter seat and faces its floor in one chucking, which leaves "
    "the circular lay the window's gasket wants. Live tools drill the bolt holes, and the ring flips into soft "
    "jaws for the back face.",
    L("Window ring: the mill-turn route (shop/out/routes.csv)", [
        ("Saw a slug of round 6061 bar", "", ""),
        ("Face the base; bore the Ø100.5 seat; face the seat floor", "one chucking", "source"),
        ("Bolt holes with live tools", "", ""),
        ("Flip into soft jaws; face the back to 7.5 mm", "7.5 mm", "source"),
        ("Indicator sweep of the seat, still in the chuck", "", ""),
    ]), [F("Program", "not written", "gap"), F("Soft jaws", "not made", "gap"),
         F("Why turned", "circular lay; seat and bore concentric", "source")],
    gap="No ST-25Y program yet for the window ring")
add("Fallback: window ring, setup A",
    "If the lathe route fails, the drill mill makes the ring from plate with the posted programs. Setup A faces the "
    "base, the face that seals on the door.",
    CLIP("MK-02a_A"), setup_facts("MK-02a_A"))
add("Fallback: window ring, setup B",
    "Setup B screws the blank to a sacrificial plate. It faces to 7.5 millimeters, cuts the outline, pockets the "
    "window seat, helixes the 90 millimeter aperture and drills the eight M3 holes. A finish pass on the seat "
    "follows.",
    CLIP("MK-02a_B"), setup_facts("MK-02a_B"))
add("Window ring: the seat is the gate",
    "The seat is measured before the ring comes out of the chuck: an indicator sweep for flatness within two "
    "hundredths, and the comparator plate for an Ra of 0.8. The seat bore must be 100.5 to 100.6.",
    IMG("drw-MK-02a.png", DRW),
    [F("Seat floor", "flat 0.02, swept on the machine (K12)", "source"),
     F("Finish", "Ra 0.8 µm against the comparator (K11)", "source"),
     F("Seat bore", "100.50 +0.10/0", "source"),
     F("Base face", "flat 0.05", "source"),
     F("If it fails", "a finish pass on the DM-1; else outside", "source")])

# ---- MK-02b (ST-25Y)
add("Window flange: bore, spigot and recess in one chucking",
    "Next on the lathe, the window's retaining flange. Its bore, the 91 millimeter spigot that carries the beam "
    "tube, and the 0.7 millimeter recess for the window's top gasket are turned in one chucking, so they stay "
    "concentric. Live tools drill the countersunk holes.",
    L("Flange: the mill-turn route (shop/out/routes.csv)", [
        ("Saw a slug of round 6061 bar", "", ""),
        ("Turn the Ø88 bore and the Ø91 spigot", "one chucking", "source"),
        ("Turn the 0.70 recess for the top gasket", "0.70 mm", "source"),
        ("Drill and countersink the holes with live tools", "", ""),
        ("Turned, not a bonded stack: the gaskets' squeeze stays 25 %", "25 %", "source"),
    ]), [F("Hours", f"ST-25Y {h(rt('MK-02b', 'h_ST25Y'))} h, bench {h(rt('MK-02b', 'h_hand'))} h", "estimate"),
         F("Program", "not written", "gap"),
         F("Bar size", "not chosen", "gap")],
    gap="No ST-25Y program yet for the flange")
add("Fallback: flange, setup A",
    "The fallback is the drill mill with the posted programs. Setup A faces the bottom and cuts the 0.7 millimeter "
    "recess for the window's top gasket.",
    CLIP("MK-02b_A"), setup_facts("MK-02b_A"))
add("Fallback: flange, setup B",
    "Setup B screws it down through its own holes, faces the spigot's top, cuts round the 91 millimeter spigot, "
    "bores the 88 millimeter hole through, countersinks the holes and cuts the outline.",
    CLIP("MK-02b_B"), setup_facts("MK-02b_B"))
add("Flange: recess depth and spigot",
    "The recess sets how hard the window's gaskets are squeezed, so its depth is the gate: 0.70 to 0.75 "
    "millimeters. The spigot must be 90.9 to 91.0, concentric with the bore within five hundredths. A depth "
    "micrometer isn't in the tooling list yet.",
    IMG("drw-MK-02b.png", DRW),
    [F("Recess", "0.70 +0.05/0: 1.6 mm of FKM squeezed to 1.2", "source"),
     F("With", "depth micrometer: not in the tooling list", "gap"),
     F("Spigot", "91.00 -0.10/0: micrometer (K2)", "source"),
     F("Concentric", "bore and spigot within 0.05", "source")])

add("Monday at the bench",
    "At the end of the day the drill-mill pieces go to the bench: deburring, hand tapping, and a check of each "
    "tapped hole. The POV videos go to the remote reviewer that evening.",
    L("Bench, Mon Dec 21 (shop/out/break-days.md)", [
        ("Brackets and gussets: deburr, tap M5", session("2026-12-21", "hand", ["MK-09c", "MK-09g"]),
         "estimate"),
        ("Gussets and adapter: deburr, slit", session("2026-12-21", "hand", ["MK-09g", "MK-22b"]),
         "estimate"),
        ("CAM for the flange and the beam tube", session("2026-12-21", "CAM", ["MK-02b", "MK-10a"]), "estimate"),
    ]), [F("Review", "POV videos, remote, within a day", "")])

# ================================================================================================ Tue Dec 22
SEC = "Tue Dec 22"
title("Tuesday, December 22", "VF-4: lens collar and the beam tube's seams · ST-25Y: tube ends · OSH Cut parts "
      "arrive", "Tuesday, December 22.")

# ---- MK-10c
add("Lens collar: from 1-3/4 in. plate",
    "On the VF-4, builder C makes the lens collar. It holds the focusing lens and carries the top of the beam tube. "
    "It starts as a 140 millimeter square of inch-and-three-quarter plate.",
    IMG("drw-MK-10c.png", DRW),
    [F("Stock", PIECES["MK-10c"]["stock"], "source"),
     F("Machine", "VF-4 with its rotary", "source"),
     F("Hours", f"VF-4 {h(rt('MK-10c', 'h_VF4'))} h, bench {h(rt('MK-10c', 'h_hand'))} h", "estimate"),
     F("Session", session("2026-12-22", "VF-4", ["MK-10a", "MK-10c"]), "estimate")])
add("Collar, setup A: face, outline, lens bore",
    "Setup A clamps the blank on parallels with toe clamps, open end up. It faces to 40 millimeters, roughs the "
    "outline down 22 millimeters, and the three-quarter inch cutter clears the 121.2 millimeter lens bore.",
    CLIP("MK-10c_A"), setup_facts("MK-10c_A"))
add("Collar, setup B: the spigot and the tube bore",
    "Setup B grips it from inside the lens bore with soft jaws, floor up. It finishes the outline, cuts the 87 "
    "millimeter spigot that the tube slides over, and helixes the 80 millimeter bore through the floor.",
    CLIP("MK-10c_B"), setup_facts("MK-10c_B"))
add("Collar, setup C: the radial holes",
    "The posted setup C stands the collar on its side in a V-block for two M3 tap holes for the interlock switch "
    "and two M4 set-screw holes. The shop plan does these on the rotary instead, in the same clamping; that version "
    "isn't programmed.",
    CLIP("MK-10c_C"), setup_facts("MK-10c_C"),
    gap="The shop plan's 4th-axis version of the radial holes isn't programmed")
add("Collar: lens bore and spigot",
    "The collar is released when the lens bore is 121.2 to 121.5 millimeters and the spigot 86.9 to 87.0. The "
    "lens is 119.8, so the bore leaves room round it.",
    IMG("drw-MK-10c.png", DRW),
    [F("Lens bore", "121.2 +0.3/0 (lens 119.8)", "source"),
     F("Spigot", "87 -0.10/0", "source"),
     F("Taps", "2 × M3, 2 × M4", "source"),
     F("Measure with", "telescoping gauge, micrometer, plug gauges (K3, K2, K5, K6)", "estimate"),
     F("Shop plan's gate", "none listed: these are the drawing's", "gap")])

# ---- MK-10a
add("Beam tube: sawn from 3-3/4 in. tube",
    "The beam tube's center section is bought tube, three and three-quarter inches across with an eighth-inch wall, "
    "sawn a little long. Builder B takes it to the mill-turn, then to the VF-4.",
    IMG("drw-MK-10a.png", DRW),
    [F("Stock", "6061 tube 3-3/4 × 0.125 in. wall (ID 88.9)", "source"),
     F("Route", ROUTES["MK-10a"]["route_here"].replace(" -> ", " → "), "source"),
     F("Hours", f"ST-25Y {h(rt('MK-10a', 'h_ST25Y'))} h, VF-4 {h(rt('MK-10a', 'h_VF4'))} h, bench "
                f"{h(rt('MK-10a', 'h_hand'))} h", "estimate"),
     F("Session", session("2026-12-22", "ST-25Y", ["MK-10a"]), "estimate")])
add("Tube ends on the ST-25Y",
    "On the mill-turn the tube is held in full-wrap soft jaws so the thin wall doesn't distort. Both ends are faced "
    "to 108.9 millimeters, the lower end gets a 92 millimeter counterbore over the flange's spigot, and a radial "
    "live tool drills the eight M3 holes for the toggle clamps.",
    L("Beam tube: the mill-turn route (shop/out/routes.csv)", [
        ("Full-wrap soft jaws on the thin wall", "", "gap"),
        ("Face both ends to length", "108.9 mm", "source"),
        ("Counterbore the lower end", "Ø92 × 3.5", "source"),
        ("8 × M3 toggle-clamp holes, radial live tool", "before slitting", "source"),
    ]), [F("Program", "not written", "gap"),
         F("Jaws", "the ST-25Y's jaws for thin tube: ask the shop", "gap")],
    gap="No ST-25Y program yet for the tube ends")
add("Fallback: the M3 holes in V-blocks",
    "The posted mill programs drill the same M3 holes with the tube in V-blocks, four by one seam; setup B is the "
    "same by the other seam. They are the fallback if the live tools can't reach.",
    CLIP("MK-10a_A"), setup_facts("MK-10a_A", [F("Setup B", "the same, by the other seam", "")]))
add("Slit both seams on the VF-4's rotary",
    "Then the tube goes on the VF-4's rotary in a fixture, and a 0.8 millimeter slitting saw splits it along both "
    "seams, indexing 180 degrees between them. The two half-shells let the tube come off without moving the head. "
    "Neither the fixture nor the program exists yet.",
    L("Seams (shop/out/routes.csv)", [
        ("Tube in its fixture on the 4th axis", "", "gap"),
        ("0.8 mm slitting saw along the first seam", "0.8 mm", "source"),
        ("Index the rotary", "180°", "source"),
        ("Slit the second seam; deburr", "", ""),
    ]), [F("VF-4", session("2026-12-22", "VF-4", ["MK-10a"]), "estimate"),
         F("By hand", f"{int(PIECES['MK-10a']['manual'][0][1])} min in the fab plan", "estimate"),
         F("Program", "not written", "gap")],
    gap="No slitting program and no fixture for the tube")
add("Half-shells: baffle and release",
    "At the bench, a strip of bare aluminum is bonded inside one half's seams as a light baffle; black tape or foam "
    "would burn. The tube is released when it is 108.9 long within two tenths, its ends square within a tenth, and "
    "the halves meet within two tenths at the seams.",
    IMG("drw-MK-10a.png", DRW),
    [F("Length", "108.9 ±0.2; ends square 0.1", "source"),
     F("Seams", "halves match within 0.2", "source"),
     F("Counterbore", "Ø92.0 +0.1/0 × 3.5 +0.2/0", "source"),
     F("Baffle", "0.5 mm bare aluminum strip (issue 451)", "source"),
     F("Measure with", "calipers for the length: not in the tooling list", "gap")])

# ---- OSH Cut arrivals
osh = [p for p in n_ft1 if ROUTES[p]["recommended"].startswith("OSH") and p not in WAIT]
add("OSH Cut's parts arrive",
    "Tuesday the OSH Cut parts are picked up at will-call. They come laser cut, with most of their taps and "
    "countersinks already done, so what is left is deburring, a few counterbores, and checking the threads.",
    T("OSH Cut parts for S1 to FT-1 (pareto/byu-built/make_buy.csv)", ["Piece", "Name", "Quote"],
      [[p, ROUTES[p]["name"][:40], f"${float(MAKEBUY[p]['outside_usd']):.2f}"] for p in osh],
      tags=["source"] * len(osh)),
    [F("Arrives", "Tue Dec 22, will-call", "estimate"),
     F("Quotes", "instant quotes, OSH Cut standard", "source"),
     F("Receiving", "counted and inspected in the ordering chapter", "")], min_s=len(osh) + 2)


def vendor_beat(pid, heading, say, extra=(), gap="", img=None):
    fl = FLAT.get(pid, ("", ""))
    becomes = re.sub(r"^[^:]*\): ", "", fl[0])
    becomes = re.sub(r";\s*(laser cut|bent|cut).*$", "", becomes).replace(" x ", " × ")
    fs = [F("Vendor", vend(pid), "source"), F("Material", becomes, "source")]
    q = quote(pid)
    if q:
        fs.append(q)
    fs.append(F("Bench", f"{h(ROUTES[pid]['h_recommended_total'])} h after the vendor", "estimate"))
    fs += list(extra)
    dxf = sorted((FT / "flat/out/dxf").glob(f"{pid}-[0-9].dxf")) or [FT / f"flat/out/dxf/{pid}.dxf"]
    cap = (f"the {len(dxf)} laser-cut layers, as ordered" if len(dxf) > 1 else "the flat pattern, as ordered") + \
          (": dashed lines are bends" if "BEND" in dxf[0].read_text(errors="ignore") else "") + " (flat/out/dxf/)"
    add(heading, say, IMG(img or f"flat-{pid}.png", cap), fs, gap=gap)


vendor_beat("MK-01", "Deck plate: counterbores for the panel studs",
            "The deck plate comes cut from three-eighths inch 6061, with its four M5 holes tapped and eight holes "
            "countersunk. Only the four counterbores for the panel studs are left. A drill press isn't on the "
            "machine list, so a short DM-1 program does them.",
            [F("Left", "4 panel-stud counterbores", "source"), F("Program", "the short DM-1 one isn't written", "gap")])
vendor_beat("MK-09a", "Head flange plate: T-nut slots and taps",
            "The scan head's flange plate comes cut from half-inch plate, its four M5 holes tapped and ten "
            "countersunk, with slots for square nuts where the top flange bolts on. The square nuts go in at the "
            "bench.",
            [F("Bought", "4 × DIN 557 M5 square nuts", "source")])
vendor_beat("MK-09d", "Top flange: countersinks only",
            "The top flange spans both cross-beams. It comes cut from half-inch plate with fourteen countersunk holes, "
            "so the bench only deburrs it. The model's power-in slot and the notch for the collimator adapter "
            "aren't drawn in this piece yet.",
            [F("Depth", "83 mm since #364 (quoted at 60)", "source")],
            gap="Not drawn yet: MK-09d's power-in slot and its notch for the adapter")
vendor_beat("MK-09f", "Far-side support plate",
            "The far-side support plate comes cut from three-eighths inch plate, four M5 holes tapped and four "
            "countersunk. The bench deburrs it and checks the threads.",
            [F("Threads", "M5: gauge not bought (K7)", "gap")])

add("Tuesday at the bench",
    "Builder B spends the afternoon on the OSH Cut plates, and the window ring gets its bench work: deburring, and "
    "the seat checked once more off the machine.",
    L("Bench, Tue Dec 22 (shop/out/break-days.md)", [
        ("Deck, head flange, top flange, far-side plate", session("2026-12-22", "hand",
                                                                  ["MK-01", "MK-09a", "MK-09d", "MK-09f"]),
         "estimate"),
        ("Window ring: deburr, check", session("2026-12-22", "hand", ["MK-02a"]), "estimate"),
        ("CAM for the lens collar", session("2026-12-22", "CAM", ["MK-10c"]), "estimate"),
        ("CAM for the beam tube", session("2026-12-22", "CAM", ["MK-10a"]), "estimate"),
    ]), [F("Review", "remote: Monday's videos, Wednesday's programs", "")])

# ================================================================================================ Wed Dec 23
SEC = "Wed Dec 23"
title("Wednesday, December 23", "ST-25Y: piston rod, port blocks · VF-4: tilted faces · H2D: three small prints · "
      "the window stack's bench work", "Wednesday, December 23, the last day before Christmas.")

# ---- MK-06a
add("Piston rod: seamless 304 tube",
    "On the mill-turn, builder C makes the piston rod. It is half-inch seamless 304 stainless tube, because the rod "
    "seal runs on its outside, and a welded seam would leak.",
    IMG("drw-MK-06a.png", DRW),
    [F("Stock", "seamless 304 tube 1/2 × 0.035 in., cut 89 long", "source"),
     F("Length", "84.6 ±0.1", "source"),
     F("Hours", f"ST-25Y {h(rt('MK-06a', 'h_ST25Y'))} h, bench {h(rt('MK-06a', 'h_hand'))} h", "estimate"),
     F("Session", session("2026-12-23", "ST-25Y", ["MK-06a"]), "estimate")])
add("Rod on the ST-25Y",
    "Fed through a collet, it is faced, given a lead-in chamfer for the seal, and parted off. A radial live tool "
    "cuts three notches for the heater leads and the set-screw dimple, and the gland zone is polished to an Ra of "
    "0.4 with 320, then 600 grit, while it spins.",
    L("Piston rod: the mill-turn route (shop/out/routes.csv)", [
        ("Tube through a collet: face, lead-in chamfer, part off", "0.5 × 15°", "source"),
        ("3 lead notches, radial live tool on the Y axis", "7 × 4.5", "source"),
        ("Set-screw dimple, the same tool", "", ""),
        ("Polish the gland zone while it turns", "320, then 600 grit", "source"),
        ("Pot the lead plug at the bench, overnight", "vacuum epoxy", "source"),
    ]), [F("Program", "not written", "gap"),
         F("Notches at", "180°, 300°, 60° from the dimple", "source")],
    gap="No ST-25Y program yet for the rod")
add("Fallback: lead notches on a 5C indexer",
    "The posted fallback cuts the notches on the mill, with the tube in a 5C collet indexer: a 2 millimeter carbide "
    "end mill for stainless at 5000 rpm, ramping down along each notch, indexed three times.",
    CLIP("MK-06a_A"), setup_facts("MK-06a_A"))
add("Fallback: the set-screw dimple",
    "Setup B turns the tube to the dimple and drills it for the heater plate's set screw.",
    CLIP("MK-06a_B"), setup_facts("MK-06a_B"))
add("Rod: the gland zone's diameter and finish",
    "The rod is released on two numbers measured in the gland zone: a diameter of 12.62 to 12.73 millimeters, and "
    "an Ra of 0.4. Tube is sold to plus or minus 0.13, so every rod is measured.",
    IMG("drw-MK-06a.png", DRW),
    [F("OD, gland zone", "12.62-12.73: micrometer (K2)", "source"),
     F("Finish", "Ra 0.4 µm: comparator (K11)", "source"),
     F("Seam", "seamless only", "source"),
     F("Length", "84.6 ±0.1; ends square 0.05", "source"),
     F("Notches", "lined up with the plate's lead grooves", "source")])

# ---- MK-19b / MK-21a
add("Port blocks: four windows at four tilts",
    "Builder B turns the four port blocks: two camera ports and two light ports. Each holds a window and an SM1 "
    "lens tube through a box wall, at its own tilt.",
    IMG("drw-MK-19b.png", DRW),
    [F("Stock", "6061 round bar 2 in. and 2-1/2 in., 50 long each", "source"),
     F("Qty", "2 camera + 2 light", "source"),
     F("Hours", f"ST-25Y {h(rt('MK-19b', 'h_ST25Y') + rt('MK-21a', 'h_ST25Y'))} h, VF-4 "
                f"{h(rt('MK-19b', 'h_VF4') + rt('MK-21a', 'h_VF4'))} h", "estimate"),
     F("Session", session("2026-12-23", "ST-25Y", ["MK-19b", "MK-21a"]), "estimate")])
add("Port blocks on the ST-25Y",
    "On the lathe each block gets its collar, its boss, the bore and the window seat. Then the SM1 thread is "
    "single-pointed inside the bore, and the block is parted off.",
    L("Port blocks: the mill-turn route (shop/out/routes.csv)", [
        ("Turn the collar and the boss", "Ø50.5 / Ø62", "source"),
        ("Drill and bore along the axis", "Ø23 (light Ø22)", "source"),
        ("Bore the window seat", "25.6 × 4.1", "source"),
        ("Single-point the SM1 thread inside", "1.035-40", "source"),
        ("Part off", "", ""),
    ]), [F("Program", "not written", "gap")], gap="No ST-25Y program yet for the port blocks")
add("Port blocks on the VF-4: each at its tilt",
    "On the VF-4's rotary each block is indexed to its tilt, 33.9, 24.8, 15 or 30 degrees, and the flange plane, "
    "its outline, the O-ring groove and four counterbored M3 holes are milled. The rotary replaces a sine plate's "
    "gauge blocks.",
    L("Flange planes (shop/out/routes.csv)", [
        ("Camera port, box door", "33.9°", "source"),
        ("Camera port, cube", "24.8°", "source"),
        ("Light port, MON2", "15.0°", "source"),
        ("Light port, MON3", "30.0°", "source"),
        ("Each: flange plane, outline, face groove, 4 × M3", "", "source"),
    ]), [F("Tilt tolerance", "±0.25°", "source"),
         F("VF-4", session("2026-12-23", "VF-4", ["MK-19b", "MK-21a"]), "estimate"),
         F("Program", "not written", "gap")], gap="No program yet for the tilted flange planes")
add("Out for black anodizing",
    "Then all four go out for black anodizing, with the face groove and the window seat masked. No finisher is "
    "chosen, so their return date is a gap. The plan says to send them the day they come off the VF-4.",
    L("Anodizing (shop/README.md)", [
        ("Mask the face groove and the window seat", "", ""),
        ("Black anodize at an outside finisher", "", "gap"),
        ("Back for FT-0's assembly", "needed by Jan 4", "estimate"),
    ]), [F("Finisher", "not chosen", "gap"), F("Lead time", "not known", "gap")],
    gap="Open: an anodizer, and when the port blocks come back")
add("Port blocks: seat, face, thread, tilt",
    "They are released when an SM1 lens tube threads in, the seat is flat within two hundredths, the face inside "
    "the groove matches the 0.4 comparator specimen, and the tilt is the rotary's index within a quarter degree.",
    IMG("drw-MK-21a.png", DRW),
    [F("Thread", "a Thorlabs SM1 lens tube threads in", "source"),
     F("Seat", "flat 0.02, square to the axis 0.05", "source"),
     F("Face", "flat 0.02, Ra 0.4 inside the groove (K11)", "source"),
     F("Tilt", "±0.25° by the rotary's index", "source"),
     F("If it fails", "outside (Xometry), as BYU-built has it", "source")])

# ---- H2D prints
s17, s20a, s20c = SLICE["MK-17b"], SLICE["MK-20a"], SLICE["MK-20c"]
add("H2D: lead bracket and camera foot",
    "Builder C sends three small prints to the H2D. The lead terminal bracket and the camera post's foot print in "
    "polycarbonate on a 0.4 millimeter nozzle, and get heat-set inserts afterwards.",
    IMG("drw-MK-17b.png", "drawn as bent sheet; printed as a ribbed 3 mm plate"),
    [F("Lead bracket", f"PC, {h(s17['hours_each'], 2)} h, {s17['filament_g_total']} g; M3 inserts", "model"),
     F("Camera foot", f"PC, {h(s20a['hours_each'], 2)} h, {s20a['filament_g_total']} g; M6 insert", "model"),
     F("Nozzle", "0.4 mm; read it off the printer first", "source"),
     F("Session", session("2026-12-23", "H2D", ["MK-17b", "MK-20a", "MK-20c"]), "estimate")])
add("H2D: three Scheimpflug wedges, 0.2 mm nozzle",
    "The three camera wedges print in black polycarbonate on the 0.2 millimeter nozzle, at 0.1 millimeter layers, "
    "with their wedge angles printed in. The C-mount threads are chased with a tap and a die. The angles differ "
    "between two files, so they need settling first.",
    IMG("drw-MK-20c.png", "drawn as turned wedges; printed with the angle in"),
    [F("Profile", f"0.1 mm layers, 3 walls, 30 %; {h(s20c['hours_total'], 2)} h for 3", "model"),
     F("Nozzle", "0.2 mm: check it is installed", "source"),
     F("Angles, fab", "1.42°, 2.87°, 2.48°", "source"),
     F("Angles, printed study", "1.7°, 3.4°, 2.3°", "source"),
     F("Threads", "1-32 UN C-mount, chased by hand", "source")],
    gap="The wedge angles disagree between fab/parts.py and printed/README.md")

add("The window stack and beam tube at the bench",
    "Builder B finishes S2's metal at the bench: the window ring and flange, the tube's half-shells and the lens "
    "collar, plus OSH Cut's clamp ring and slide-holder cover.",
    L("Bench, Wed Dec 23 (shop/out/break-days.md)", [
        ("Window ring, flange, tube, collar, clamp ring, cover",
         session("2026-12-23", "hand", ["MK-02a", "MK-02b", "MK-10a"]), "estimate"),
        ("Deburr; tap; check threads with plug gauges", "K5, K6", "source"),
        ("Bond the tube's light baffle", "", ""),
    ]), [F("Review", "the window seat and the slitting videos, remote", "")])

vendor_beat("MK-02c", "Inner clamp ring",
            "The inner clamp ring comes from OSH Cut in quarter-inch plate with its eight M3 and four M4 holes "
            "tapped. The bench deburrs it and runs the plug gauges through every thread.",
            [F("Threads", "8 × M3, 4 × M4: plug gauges (K5, K6)", "source")])
vendor_beat("MK-02e", "Slide-holder cover: its height isn't settled",
            "The slide-holder's cover comes from OSH Cut in three-eighths inch plate. Since the box's roof moved to "
            "the door's inner face, the model needs it 26.6 millimeters tall, and its program and order are for "
            "10.9. Its screws no longer reach, so it needs a decision before it is used.",
            [F("Model", "26.6 mm tall", "source"), F("Programmed", "10.9 mm", "source")],
            gap="Unresolved: MK-02e is 26.6 mm tall in the model, 10.9 as made")

# ================================================================================================ Mon Dec 28
SEC = "Mon Dec 28"
title("Monday, December 28", "After the Christmas holiday · SendCutSend parts arrive · ST-25Y: heater plate and "
      "Macor standoffs", "Monday, December 28, after the Christmas holiday.")

scs = [p for p in n_ft1 if ROUTES[p]["recommended"].startswith("SendCutSend") and p not in WAIT]
add("SendCutSend's parts arrive",
    "The SendCutSend parts arrive. Like the OSH Cut plates, they come laser cut, so the bench deburrs them, fits "
    "any square nuts and inserts, and checks the threads. Several are stacks of thin layers that stand in for a "
    "milled block.",
    T("SendCutSend parts for S1 to FT-1 (pareto/byu-built/make_buy.csv)", ["Piece", "Name", "Quote"],
      [[p, ROUTES[p]["name"][:40], f"${float(MAKEBUY[p]['outside_usd']):.2f}"] for p in scs],
      tags=["source"] * len(scs)),
    [F("Arrives", "Mon Dec 28", "estimate"),
     F("Quotes", "SendCutSend instant quotes", "source"),
     F("Receiving", "counted and inspected in the ordering chapter", "")], min_s=len(scs) + 2)
vendor_beat("MK-09e", "Head-plate gusset",
            "The full-size gusset comes in three-eighths inch plate with slots for captive square nuts in place of "
            "edge taps. The square nuts go in at the bench.",
            [F("Bought", "DIN 557 M5 square nuts", "source")])
vendor_beat("MK-18b", "Target plates",
            "Two 80 millimeter target plates come in eighth-inch aluminum with countersunk holes. One sits on the "
            "printed stand at the powder plane. The plan's optional black anodize and engraved cross-hair aren't "
            "ordered.",
            [F("Qty", "2", "source"), F("Anodize, engrave", "optional; not ordered", "gap")])
vendor_beat("MK-22a", "Coaxial branch plate",
            "The coaxial branch plate is now a plain plate with countersunk holes; the SM1 thread comes from a bought "
            "Thorlabs cage plate that bolts to it, with four cage rods.",
            [F("Bought", "SM1 cage plate, 4 × Ø6 cage rods, 4-40 screws", "source")])
vendor_beat("MK-02d", "Slide-holder base: two layers",
            "The cover-slide holder's base comes as two layers: a three-sixteenths inch base and a thin spacer whose "
            "cut-out is the slide's pocket. They are bonded at the bench.",
            [F("Pocket", "the spacer's through-cut stands in for a 1.2 mm deep pocket", "source")])

add("S1's pieces are complete",
    "With the SendCutSend parts in, every piece S1 needs is made: the head plates and gussets, the brackets, the "
    "collimator adapter, the deck and the target stand. S1's assembly is chapter 3's, once the 80/20 frame lengths "
    "arrive.",
    L("S1, the optics bench: done Mon Dec 28 (shop/break-plan.md)", [
        ("DM-1: brackets, gussets, collimator adapter", "Dec 21", "estimate"),
        ("H2D: target stand", "Dec 17-18", "estimate"),
        ("OSH Cut: deck, head flange, top flange, far-side plate", "Dec 22", "estimate"),
        ("SendCutSend: gusset, target plates, branch plate", "Dec 28", "estimate"),
        ("80/20 frame lengths (chapter 1)", "about Jan 4", "estimate"),
    ]), [F("Assembly", "chapter 3, from Jan 4", "estimate")])

# ---- MK-04
add("Heater plate: the bed's hot plate",
    "Builder C turns the heater plate: the disc that heats the build substrate and rides on the piston rod. It "
    "starts as a slug of inch-and-three-quarter bar.",
    IMG("drw-MK-04.png", DRW),
    [F("Stock", PIECES["MK-04"]["stock"], "source"),
     F("OD", "39.80 0/-0.025", "source"),
     F("Hours", f"ST-25Y {h(rt('MK-04', 'h_ST25Y'))} h, bench {h(rt('MK-04', 'h_hand'))} h", "estimate"),
     F("Session", session("2026-12-28", "ST-25Y", ["MK-04", "MK-03s"]), "estimate")])
add("Heater plate on the ST-25Y",
    "The lathe turns the 39.8 millimeter diameter, the rope-seal groove and the socket for the rod. Live tools on "
    "the C and Y axes drill the two heater holes and the thermocouple hole and cut the three lead grooves "
    "underneath. A second chucking in soft jaws faces it to 24 millimeters.",
    L("Heater plate: the mill-turn route (shop/out/routes.csv)", [
        ("Face, turn the OD", "Ø39.80", "source"),
        ("Rope groove", "3 × 3", "source"),
        ("Drill and bore the rod socket", "12.95 × 8", "source"),
        ("Heater, thermocouple, set-screw holes: C-axis live tools", "2 × Ø6.10", "source"),
        ("Three lead grooves: Y-axis live tool", "7 × 3.5", "source"),
        ("Second op in soft jaws: face to length", "24.00", "source"),
    ]), [F("Program", "not written", "gap"), F("Ordering", "made first in FT-0: it is potted", "source")],
    gap="No ST-25Y program yet for the heater plate")
add("Fallback A: heater holes and lead grooves",
    "The posted fallback holds the turned plate in a 5C collet block. Setup A drills the two heater holes and the "
    "thermocouple hole, and mills the three lead grooves into the underside.",
    CLIP("MK-04_A"), setup_facts("MK-04_A"))
add("Fallback B: three M2 for the substrate",
    "Setup B, top up in the same block, drills three M2 tap holes for the substrate's screws.",
    CLIP("MK-04_B"), setup_facts("MK-04_B"))
add("Fallback C: the set-screw hole",
    "Setup C lays the block on its side for the radial M3 set-screw hole that locks the plate to the rod.",
    CLIP("MK-04_C"), setup_facts("MK-04_C"))
add("Heater plate: diameter, thickness, holes",
    "Released when the diameter measures 39.775 to 39.800, so it slides in the well's bore with two to two and a "
    "half tenths of clearance, the plate is 24 thick within five hundredths, and the heater holes take a 6.10 gauge "
    "pin.",
    IMG("drw-MK-04.png", DRW),
    [F("OD", "39.80 0/-0.025", "source"),
     F("Length", "24.00 ±0.05; top flat 0.02, Ra 1.6", "source"),
     F("Socket", "12.95 +0.05/0 × 8", "source"),
     F("Heater holes", "6.10 +0.05/0", "source"),
     F("Fit", "0.200-0.250 diametral clearance in the bore", "source"),
     F("Measure with", "micrometer, telescoping gauge, gauge pins (K2, K3, K4)", "estimate")])

# ---- MK-03s
add("Macor standoffs: ask the shop first",
    "The same session turns four Macor standoffs that hold the well block off the deck, if the shop allows "
    "machinable ceramic on the lathe: its slurry is abrasive. Carbide, slow and wet, each is parted off, faced to "
    "12.70, and drilled through.",
    L("Macor standoffs (fab/out/pieces.json)", [
        ("Part off at 13.2, slow feed, carbide, wet", f"{h(PIECES['MK-03s']['lathe'][0][1])} min each", "estimate"),
        ("Face both ends to length", "12.70 ±0.02", "source"),
        ("Drill 3.4 through, pecking", f"{h(PIECES['MK-03s']['lathe'][2][1])} min each", "estimate"),
        ("Or by hand: diamond saw, drill press, lap the ends", "", ""),
    ]), [F("Stock", "Macor rod 5/16 in. × 6 in. (parts.csv H4)", "source"),
         F("Qty", "4", "source"),
         F("Hours", f"ST-25Y {h(rt('MK-03s', 'h_ST25Y'))} h, bench {h(rt('MK-03s', 'h_hand'))} h", "estimate"),
         F("Allowed?", "Macor on the ST-25Y: not asked", "gap")],
    gap="Open with the shop: Macor on the ST-25Y")
add("Standoffs: four alike",
    "The four standoffs must be 12.70 long within two hundredths and alike within one hundredth, so the well block "
    "sits level. They are measured together with the micrometer.",
    IMG("drw-MK-03s.png", DRW),
    [F("Length", "12.70 ±0.02", "source"), F("Alike", "within 0.01 of each other", "source"),
     F("Measure with", "micrometer (K2)", "estimate")])

add("Monday at the bench, and the rod's last step",
    "Builder B finishes the rod's last step on the lathe, then works through the SendCutSend plates at the bench.",
    L("Mon Dec 28 (shop/out/break-days.md)", [
        ("ST-25Y: piston rod, last step", session("2026-12-28", "ST-25Y", ["MK-06a"]), "estimate"),
        ("Bench: gusset, target plates, branch plate, slide base",
         session("2026-12-28", "hand", ["MK-09e", "MK-18b"]), "estimate"),
        ("CAM: the heater plate", session("2026-12-28", "CAM", ["MK-04"]), "estimate"),
        ("CAM: Macor standoffs, substrate discs", session("2026-12-28", "CAM", ["MK-03s", "MK-05"]), "estimate"),
    ]), [F("Review", "remote, the next morning", "")])

# ================================================================================================ Tue Dec 29
SEC = "Tue Dec 29"
title("Tuesday, December 29", "ST-25Y: substrate discs and the rod gland · DM-1: the well block · the plate and rod "
      "are potted", "Tuesday, December 29.")

# ---- MK-05
add("Substrate discs: ten from one bar",
    "Builder B turns ten substrate discs, the plates each build is printed on. The bar is turned to 39.8 "
    "millimeters once; then each disc is faced, chamfered and parted off, and faced to 6.00 in soft jaws.",
    L("Discs: the mill-turn route (shop/out/routes.csv)", [
        ("Turn the bar once for ten discs", "Ø39.80 × 70", "source"),
        ("Face, chamfer, part off each", "at 6.4", "source"),
        ("Second op in soft jaws: face each to thickness", "6.00", "source"),
        ("Three countersunk M2 holes per disc", "where? not in the route", "gap"),
        ("Glass-bead the top faces", "blast cabinet not listed", "gap"),
    ]), [F("Stock", PIECES["MK-05"]["stock"], "source"), F("Qty", "10", "source"),
         F("Hours", f"ST-25Y {h(rt('MK-05', 'h_ST25Y'))} h, bench {h(rt('MK-05', 'h_hand'))} h", "estimate"),
         F("Session", session("2026-12-29", "ST-25Y", ["MK-05", "MK-07"]), "estimate")],
    gap="No ST-25Y program; the route omits the M2 holes and has no blast cabinet")
add("Fallback: the screw holes, ten at a time",
    "The posted mill program drills and countersinks each disc's three screw holes, ten discs at a time in a "
    "fixture plate with ten pockets. That fixture plate isn't drawn yet.",
    CLIP("MK-05_A"), setup_facts("MK-05_A"), gap="Not drawn yet: the ten-pocket fixture plate (FX-1)")
add("Discs: thickness and the top face",
    "Each disc is released at 6.00 thick within three hundredths, with its top flat within two hundredths, "
    "measured after the glass-bead blast that leaves it evenly matte.",
    IMG("drw-MK-05.png", DRW),
    [F("Thickness", "6.00 ±0.03", "source"),
     F("Top face", "flat 0.02, after blasting", "source"),
     F("OD", "39.80 0/-0.025", "source"),
     F("Blast", "fine beads, about 2-3 bar, Ra about 1.5-3 µm", "source"),
     F("Measure with", "micrometer (K2); flatness: no surface plate listed", "estimate")])

# ---- MK-07
add("Rod gland: two seals in series",
    "The rod gland seals the piston rod where it leaves the box floor, with two O-rings in series. It is turned from "
    "a slice of three-and-a-half inch bar, because the 60 millimeter square's diagonal is 85.",
    IMG("drw-MK-07.png", DRW),
    [F("Stock", "Ø3-1/2 in. 6061 bar slug", "source"),
     F("Seals", "2 × AS568-112 on the rod, AS568-031 face seal", "source"),
     F("Hours", f"ST-25Y {h(rt('MK-07', 'h_ST25Y'))} h, bench {h(rt('MK-07', 'h_hand'))} h", "estimate"),
     F("Session", session("2026-12-29", "ST-25Y", ["MK-07"]), "estimate")])
add("Rod gland on the ST-25Y",
    "The lathe bores the 12.95 millimeter throat and cuts the two seal grooves with an internal grooving insert, then "
    "faces the top for the face seal. Y-axis live tools mill the 60 millimeter square and the bolt holes before it "
    "is parted off.",
    L("Rod gland: the mill-turn route (shop/out/routes.csv)", [
        ("Bore the throat", "12.95 +0.05/0", "source"),
        ("Two rod-seal grooves, internal grooving insert", "Ø17.17 × 3.62", "source"),
        ("Face the top: circular lay for the face seal", "Ra 0.4", "source"),
        ("60 × 60 outline and bolt holes, Y-axis live tools", "", "source"),
        ("Part off", "", ""),
    ]), [F("Program", "not written", "gap"), F("Fallback", "the outside quote (JLCCNC)", "source")],
    gap="No ST-25Y program yet for the rod gland")
add("Fallback A: face, outline, face groove",
    "In the posted fallback the throat and grooves go on a manual lathe in a four-jaw chuck, and the mill does the "
    "faces. Setup A faces the top, roughs the outline, and cuts the face O-ring groove with a 2 millimeter end mill.",
    CLIP("MK-07_A"), setup_facts("MK-07_A"))
add("Fallback B: bottom face and counterbores",
    "Setup B grips the outline A cut, faces to 12 millimeters, finishes the outline, and drills and counterbores "
    "the four M5 bolt holes and two M3 holes.",
    CLIP("MK-07_B"), setup_facts("MK-07_B"))
add("Rod gland: throat, grooves, face",
    "The gland is released when the throat is 12.95 to 13.00, the grooves 17.17 to 17.22 across and 3.62 to 3.75 "
    "wide, concentric within three hundredths, and the top face matches the 0.4 specimen. Measuring an internal "
    "groove takes practice; the first gland is the test.",
    IMG("drw-MK-07.png", DRW),
    [F("Throat", "12.95 +0.05/0", "source"),
     F("Grooves", "Ø17.17 +0.05/0 × 3.62 +0.13/0", "source"),
     F("With", "telescoping gauge and micrometer (K3, K2)", "source"),
     F("Concentric", "grooves to throat within 0.03", "source"),
     F("Face", "flat 0.02, Ra 0.4; grooves Ra 0.8 (K11)", "source")])

# ---- MK-03
add("Well block: the build well",
    "On the DM-1, builder C makes the well block: the 40 millimeter build well, whose top face is the powder plane. "
    "It starts as an 84 millimeter length of inch-and-three-quarter by three-and-a-half inch bar.",
    IMG("drw-MK-03.png", DRW),
    [F("Stock", "6061 bar 1-3/4 × 3-1/2 in., sawn 84 long", "source"),
     F("Hours", f"DM-1 {h(rt('MK-03', 'h_DM1'))} h, bench {h(rt('MK-03', 'h_hand'))} h", "estimate"),
     F("Programs", f"{sum(ANIM[s]['cycle_min'] for s in ('MK-03_A', 'MK-03_B', 'MK-03_C')):.1f} min, 3 setups",
       "model"),
     F("Session", session("2026-12-29", "DM-1", ["MK-03"]), "estimate")])
add("Well block, setup A: the top half",
    "Setup A, top up: face to 40, rough the outline to mid-height, cut the top half of the overflow slot, and helix "
    "the top half of the 40 millimeter bore, leaving stock for the boring head.",
    CLIP("MK-03_A"), setup_facts("MK-03_A"))
add("Well block, setup B: the bottom half",
    "Setup B flips it: face to 40.00, finish the outline, cut the slot's other half, rough the bore from below, and "
    "drill seven M3 tap holes.",
    CLIP("MK-03_B"), setup_facts("MK-03_B"))
add("Well block, setup C: heater and thermocouple holes",
    "Setup C stands it on its side in the vise. A 6.1 millimeter drill puts four heater holes into the side, and a "
    "2 millimeter drill the thermocouple hole.",
    CLIP("MK-03_C"), setup_facts("MK-03_C"))
add("Well block: finish the bore",
    "Then the bore is finished with a fine boring head to 40.000 to 40.025 millimeters. The fab model allows ten "
    "minutes for it. The bore's top edge stays sharp, under a tenth of a millimeter, because the recoater blade runs "
    "across it.",
    L("The bore (fab/README.md, critical tolerances)", [
        ("Rough by helix from both sides (setups A and B)", "", ""),
        ("Finish with a fine boring head (fab model's allowance)", "10 min", "model"),
        ("Diameter, H7", "40.000-40.025", "source"),
        ("Cylindricity; square to the top", "0.01; 0.02", "source"),
        ("Bore edge at the top: sharp", "0.1 max", "source"),
    ]), [F("Boring head", "not in the program: set at the machine", "source"),
         F("Why", "the plate's 0.1 mm radial clearance", "source")])
add("Well block: the bore gate",
    "This is the chapter's most important gate. The bore is measured with the dial bore gauge at three depths and "
    "must read 40.000 to 40.025 at each. The top face must be flat within two hundredths, and the heater plate must "
    "slide through by hand.",
    IMG("drw-MK-03.png", DRW),
    [F("Bore", "40.000-40.025 at 3 depths: dial bore gauge (K1)", "source"),
     F("Finish", "Ra 0.8 (K11)", "source"),
     F("Top face", "flat 0.02, height 40.00 ±0.02", "source"),
     F("Fit", "the heater plate slides through", "source"),
     F("If it fails", "outside (Xometry), as BYU-built has it", "source")])

add("The plate and rod are potted overnight",
    "At the bench, the heater cartridges go into the plate, the plate goes on the rod, and the leads are potted in "
    "the rod's lower end with vacuum epoxy, which cures overnight. That is why the rod and the plate were made "
    "first. Chapter 3 shows the assembly step by step.",
    L("Plate and rod (fab/out/pieces.json, shop/README.md)", [
        ("Heater cartridges into the plate", "2 × 6 × 20 mm", "source"),
        ("Plate onto the rod; M3 dog-point set screw", "", "source"),
        ("Leads through the rod's notches", "6 leads", "source"),
        ("15 mm of vacuum epoxy in the rod's lower end", "15 mm", "source"),
        ("Cure overnight", "", ""),
    ]), [F("Bench", session("2026-12-29", "hand", ["MK-06a", "MK-04", "MK-03s"]), "estimate"),
         F("Potting", f"{int(PIECES['MK-06a']['manual'][0][1])} min of work", "estimate"),
         F("Steps", "the assembly chapter", "")])

# ================================================================================================ Wed Dec 30
SEC = "Wed Dec 30"
title("Wednesday, December 30", "DM-1: the rod-end block starts · SendCutSend's gas parts · FT-0's pieces done",
      "Wednesday, December 30.")

add("Rod-end block: started",
    "Builder C starts the rod-end block on the DM-1. It clamps the piston rod's lower end to the stage and carries "
    "the acoustic-emission sensor's flat face. It starts as a 43 millimeter length of inch-and-three-quarter by "
    "two-and-three-quarter inch bar.",
    IMG("drw-MK-15c.png", DRW),
    [F("Stock", "6061 bar 1-3/4 × 2-3/4 in., sawn 43 long", "source"),
     F("Hours", f"DM-1 {h(rt('MK-15c', 'h_DM1'))} h, bench {h(rt('MK-15c', 'h_hand'))} h", "estimate"),
     F("Programs", f"{sum(ANIM[s]['cycle_min'] for s in ('MK-15c_A', 'MK-15c_B', 'MK-15c_C', 'MK-15c_D')):.1f} "
                   "min, 4 setups", "model"),
     F("Today", session("2026-12-30", "DM-1", ["MK-15c"]), "estimate"),
     F("Rest", session("2027-01-04", "DM-1", ["MK-15c"]), "estimate")])
add("Rod-end block, setup A: face, outline, rod bore",
    "Setup A, top up: face, rough the outline down 30 millimeters, helix the 12.95 millimeter rod bore, and drill "
    "and counterbore four M6 clearance holes.",
    CLIP("MK-15c_A"), setup_facts("MK-15c_A"))

vendor_beat("MK-11a", "Slot nozzle: four laser-cut layers",
            "The gas nozzle comes as four laser-cut 5052 layers on the same two screws as the milled design. The "
            "second layer is the 4 millimeter slot. The feed tube is bonded in with high-temperature epoxy.",
            [F("Slot", "4.06 tall × 45 wide (milled: 4.00)", "source"),
             F("Bond", "feed tube, high-temperature epoxy", "source")])
vendor_beat("MK-11b", "Exhaust collector: four layers",
            "The exhaust collector is the same kind of stack. Its second layer, a quarter-inch plate, is the inlet "
            "window, and the exhaust tube is bonded into its slot.",
            [F("Window", "50 × 6.35 (milled: 50 × 6.00)", "source")])
vendor_beat("MK-16", "Overflow cup: a bottom and four frames",
            "The overflow cup is a thin bottom plate and four bonded frames, so its corners are continuous and "
            "powder can't leak through a seam.",
            [F("Inside", "7.3 × 46.3, 19.1 deep (milled 7.5 × 46.5 × 20.7)", "source")])

add("FT-0's pieces are done",
    "Builder B spends the day finishing FT-0's pieces at the bench. With them, everything FT-0 needs is made, "
    "except the port blocks, which are still at the anodizer.",
    L("FT-0, first tracks: done Wed Dec 30 (shop/break-plan.md)", [
        ("Bench: standoffs, discs, gland, port blocks, well block, prints",
         session("2026-12-30", "hand", ["MK-03s", "MK-05", "MK-07"]), "estimate"),
        ("Bench: nozzle, collector, cup", session("2026-12-30", "hand", ["MK-11a", "MK-11b", "MK-16"]),
         "estimate"),
        ("Bought: the FT-0 rod collar (chapter 1)", "", ""),
        ("Port blocks: at the anodizer", "return not known", "gap"),
    ]), [F("Review", "remote: the potting, the bore gate, the gland", "")])

# ================================================================================================ Mon Jan 4
SEC = "Mon Jan 4"
title("Monday, January 4", "After New Year · the box arrives: its holes on the VF-4 · DM-1: the rod-end block's last "
      "setups", "Monday, January 4, after the New Year holiday.")

add("The box's door: window bore and camera port",
    "The purge box arrives. On the VF-4 builder A takes its door off and clamps it flat, and interpolates the 94 "
    "millimeter window bore and the 28 millimeter camera port with a quarter-inch end mill.",
    L("Door (shop/README.md; positions from cad/ft_model.py)", [
        ("Door off, clamped flat on the table", "", ""),
        ("Window bore", "Ø94", "source"),
        ("Camera port", "Ø28", "source"),
        ("Holes under 7 mm drilled; the rest interpolated", "1/4 in. end mill", "source"),
    ]), [F("VF-4", session("2027-01-04", "VF-4", ["E1"]), "estimate"),
         F("Box arrives", "Jan 4, assumed: no lead time", "gap"),
         F("Program", "not written", "gap")],
    gap="No program for the box's holes")
add("The box's walls and floor",
    "Then the body goes on its side for each wall, with a backing block inside: the rod hole and four bolt holes in "
    "the floor, the gas feed and exhaust bulkheads, the cable glands, the thermocouple union, the dump glands and "
    "two light ports. A hydraulic knockout set is the hand fallback.",
    T("Body holes (shop/README.md)", ["Where", "Holes"], [
        ["Floor", "Ø20 rod hole, 4 × Ø5.5"],
        ["Bulkheads", "Ø14.6 feed, 2 × Ø19.5 exhaust"],
        ["Cable glands", "2 × Ø16"],
        ["Thermocouple union", "13/64 in."],
        ["Dump glands", "2 × Ø25.5"],
        ["Light ports", "2 × Ø28"],
    ], tags=["source"] * 6),
    [F("Holding", "body on its side, backing block inside", "source"),
     F("Fallback", "hydraulic knockout set", "source"),
     F("Bench", "deburr; glands fitted in the wiring and gas chapter", "")])

add("Rod-end block, setup B: bottom face and outline",
    "Builder C finishes the rod-end block. Setup B grips the outline that A cut, faces the bottom to 40, and "
    "finishes the last 10.5 millimeters of the outline.",
    CLIP("MK-15c_B"), setup_facts("MK-15c_B"))
add("Rod-end block, setup C: the lead pocket",
    "Setup C clamps it by the ends for the pocket where the potted leads leave the rod. Its 28 millimeter wall is "
    "deeper than the quarter-inch cutter's 25.4 millimeters of flute, so this setup needs a longer-fluted cutter.",
    CLIP("MK-15c_C"), setup_facts("MK-15c_C", [F("Wall", "28 mm against 25.4 mm of flute", "source")]),
    gap="Needs a 1/4 in. end mill with 1-1/4 in. flutes: not in the tool library")
add("Rod-end block, setup D: clamp screw and sensor tap",
    "Setup D puts the sensor face up: an M4 clamp-screw hole across the slit with its counterbore, and an M3 tap "
    "hole.",
    CLIP("MK-15c_D"), setup_facts("MK-15c_D"))
add("Rod-end block: slit and release",
    "A slitting saw or the bandsaw cuts a 1.5 millimeter slit from the rod bore to the side, so the screw clamps the "
    "rod. The block is released when the rod bore is 12.95 to 13.00 and square to the base within two hundredths, "
    "and the sensor face is flat within two hundredths.",
    IMG("drw-MK-15c.png", DRW),
    [F("Slit", "1.5 wide, bore to the side", "source"),
     F("Rod bore", "12.95 +0.05/0, square to the base 0.02", "source"),
     F("Sensor face", "flat 0.02, Ra 1.6", "source"),
     F("Measure with", "telescoping gauge (K3), test indicator (K12)", "estimate")])

# ================================================================================================ Tue Jan 5
SEC = "Tue Jan 5"
title("Tuesday, January 5", "FT-1's last bench work: the rod-end block and the stage's plates",
      "Tuesday, January 5.")
vendor_beat("MK-12", "Stage shield: bent stainless",
            "The stage shield comes from OSH Cut as bent stainless sheet, with the carriage slot run through the "
            "bend. It needs only deburring.",
            [F("Material", "304 #2B, 0.036 in., 2 bends", "source")], img="flat-MK-12.png")
vendor_beat("MK-15a", "Piston-stage bracket plate",
            "The piston stage's bracket plate comes from OSH Cut in three-eighths inch plate with four countersunk "
            "holes.",
            [F("Holes", "4 countersunk", "source")])
vendor_beat("MK-15b", "Piston-stage riser: a stack",
            "The riser comes from SendCutSend as two three-eighths inch plates on a thin shim, the lower plate "
            "tapped for the stage's M5 and M6 screws.",
            [F("Taps", "4 × M5, 4 × M6: plug gauge K8 for M6", "source")])
add("FT-1's pieces are done, almost",
    "With the rod-end block and the stage's plates at the bench, FT-1's pieces are made, except six that wait on "
    "design decisions. Chapter 3 builds S1 from January 4 and S2 on January 6.",
    L("FT-1, first coupons (shop/break-plan.md)", [
        ("Bench: rod-end block, shield, bracket plate, riser",
         session("2027-01-05", "hand", ["MK-15c", "MK-12"]), "estimate"),
        ("Hopper walls, cord clamp, arm, carriage bracket", "waiting", "gap"),
        ("Acoustic-emission sensor bridge", "waiting", "gap"),
        ("S1 assembly (chapter 3)", "Jan 4-5", "estimate"),
        ("S2 box and interlocks (chapters 3, 4)", "Jan 6", "estimate"),
    ]), [F("Earliest first tracks", "about Wed Jan 13, if approvals clear", "estimate"),
         F("Earliest first coupons", "about Mon Jan 25", "estimate")])

# ================================================================================================ waiting
SEC = "Waiting on decisions"
add("Six pieces wait on a decision",
    "Six pieces aren't in the break plan because their design waits on a decision. The hopper's two walls, its cord "
    "clamp, arm and carriage bracket wait on the feed-piston study, and the sensor bridge on the monitoring plan. "
    "Their vendor routes are ready once the decision is made.",
    T("Not scheduled (shop/break-plan.md)", ["Piece", "Name", "Vendor", "Waits on"],
      [[p, ROUTES[p]["name"][:30], vend(p), "issue 422" if p != "MK-15d" else "MON5"] for p in WAIT],
      tags=["gap"] * len(WAIT)),
    [F("Hopper", "rivet, RTV, set the 1.5 mm slit with a shim", "source"),
     F("Bench", f"{h(rt('MK-08a', 'h_hand'))} h a wall", "estimate"),
     F("OSH Cut", "rejected MK-08b's bent flange: SendCutSend", "source")],
    gap="Waiting: the feed-piston decision (issue 422) and the monitoring plan", min_s=8)

# ================================================================================================ every state
SEC = "At the bench, every day"
add("The bench work behind every piece",
    "Behind every piece is bench work: deburring, tapping, checking each thread with a go/no-go plug gauge, and "
    "reaming the dowel holes. There are plug gauges for M3, M4 and M6; the M5 gauge is an optional line that isn't "
    "bought.",
    L("Every piece (shop/README.md, tooling-bom.csv)", [
        ("Deburr; break edges 0.2-0.5 × 45°", "", "source"),
        ("Tap by hand, or rigid-tap on the mill", "90 s / 12 s a hole", "estimate"),
        ("Go/no-go plug gauges M3, M4, M6", "K5, K6, K8", "source"),
        ("M5 plug gauge", "optional, not bought", "gap"),
        ("Ream dowel holes; check with gauge pins", "K4", "source"),
        ("Pot rods, rivet and seal hoppers, bond baffles", "", ""),
    ]), [F("Bench to FT-1", f"{h(hrs['hand']['to_ft1'])} h", "model"),
         F("Roughness tester", "optional in the BOM; comparator first", "source")])

# ================================================================================================ out of scope, close
SEC = "After FT-1"
later = {}
for p, r in ROUTES.items():
    if r["state"] in ("FT-1T3", "FT-1V"):
        later.setdefault(r["state"], []).append(p)
add("Not in this video: FT-1T3 and FT-1V",
    f"FT-1T3, the T3 bed, and FT-1V, the cube, add {n_later} more pieces after FT-1's first coupons. They follow "
    "the same routes, including a wire EDM job for the T3 block's bore, and are left out of this video.",
    T("After FT-1 (shop/out/queue.md)", ["State", "Pieces", "Machines"], [
        ["FT-1T3, the T3 bed", str(len(later.get("FT-1T3", []))), "ST-25Y, DM-1, Pro 404, vendors, wire EDM"],
        ["FT-1V, the cube", str(len(later.get("FT-1V", []))), "ST-25Y, VF-4, DM-1, SendCutSend"],
        ["MK-31, the dump stand (S2)", "not in fab/parts.py", "legs on the ST-25Y, plate on the DM-1"],
    ], tags=["source", "source", "gap"]),
    [F("Wire EDM", "$350-1,250, 6-16 working days (no shop asked)", "estimate")],
    gap="Not designed yet: the dump stand MK-31")

add("What is still open",
    "Before the first session, the open items are the Haas post and a prove-out, the mill-turn's programs, the "
    "collimator's real diameter, the cover's height, the wedge angles, the fixtures, an anodizer, and the "
    "measuring tools that aren't in the list.",
    L("Open, from this chapter", [
        ("Haas post and prove-out of the mill programs", "", "gap"),
        ("ST-25Y programs for 11 turned pieces", "", "gap"),
        ("The collimator's Ø27, from photos", "", "gap"),
        ("MK-02e's height: 26.6 vs 10.9 mm", "", "gap"),
        ("Wedge angles: two sets in two files", "", "gap"),
        ("Fixtures: tube fixture, disc plate, soft jaws", "", "gap"),
        ("Anodizer for the port blocks", "", "gap"),
        ("Depth micrometer, calipers, M5 plug gauge", "", "gap"),
        ("Six pieces waiting on decisions", "", "gap"),
    ]), [F("Where to comment", "a timestamp on this video", "")], min_s=10)

title("Next: chapter 3, assembly", "The pieces go together: S1, S2, FT-0, FT-1, every fastener in order",
      "That is every piece made. Chapter 3 puts them together, starting with S1's frame on January 4.")

# ------------------------------------------------------------------------------------------------ write
story = {"chapter": 2, "title": "Making parts", "beats": []}
for i, b in enumerate(BEATS, 1):
    b = {"id": f"2.{i:04d}", **b}
    if not b.get("gap"):
        b.pop("gap", None)
    story["beats"].append(b)
(HERE / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
print(f"{len(story['beats'])} beats -> {HERE / 'storyboard.json'}")
