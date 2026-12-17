"""Chapter 4 of the every-step video: wiring and gas.

Writes storyboard.json (the beats, in the format of ../SPEC.md) and beat-sources.csv (which files each beat's
numbers come from). The tables that are plain copies of a repo file (cables, Pi pins, purge, power budget) are read
from that file here; the other numbers are typed in with the file they came from in the beat's `src`.

PR 473's full BOM (branch claude/full-bom-ft1-20261216, commit e8119b72) is not on main yet, so the lines this
chapter uses are snapshotted in src/ (pr473-cables.csv, pr473-electrical.csv, pr473-gas-water.csv).

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch4/build_storyboard.py
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
FT = ROOT / "desktop-lpbf/fast-track"
REL = "desktop-lpbf/fast-track/video/every-step/ch4"
A = f"{REL}/assets/"
IMG = "desktop-lpbf/fast-track/img/"


def V4(n: int) -> str:
    return f"desktop-lpbf/fast-track/video/v4/out/chapters/ch{n}-720p.mp4"


# ------------------------------------------------------------------------------------------------ sources
CTRL = "desktop-lpbf/fast-track/control/README.md"
IO = "desktop-lpbf/fast-track/control/io-list.csv"
PB = "desktop-lpbf/fast-track/control/power-budget.csv"
ELMD = "desktop-lpbf/fast-track/cad/out/electrical.md"
ELPY = "desktop-lpbf/fast-track/cad/ft_electrical.py"
PARTS = "desktop-lpbf/fast-track/parts.csv"
P473E = f"{REL}/src/pr473-electrical.csv"
P473G = f"{REL}/src/pr473-gas-water.csv"
P473C = f"{REL}/src/pr473-cables.csv"
P473H = "PR 473 bom-full/lines/electrical-holes.csv"
GVR = "desktop-lpbf/fast-track/cad/vendor/gas-vacuum/README.md"
PID = "desktop-lpbf/fast-track/cad/vendor/gas-vacuum/PID.md"
FLOW = "desktop-lpbf/fast-track/cad/vendor/gas-vacuum/FLOW.md"
GVM = "desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_model.py"
FTR = "desktop-lpbf/fast-track/README.md"
PURGE = "desktop-lpbf/fast-track/out/purge.csv"
FTSUM = "desktop-lpbf/fast-track/out/summary.md"
FTPY = "desktop-lpbf/fast-track/fast_track.py"
PROC = "desktop-lpbf/fast-track/video/v4/PROCEDURE.md"
OLDEL = "desktop-lpbf/electrical.md"


def rows_of(rel: str) -> list[dict]:
    with open(ROOT / rel, newline="") as f:
        return list(csv.DictReader(f))


def io_row(rid: str) -> dict:
    for r in rows_of(IO):
        if r["id"] == rid:
            return r
    raise KeyError(rid)


# ------------------------------------------------------------------------------------------------ beats
BEATS: list[dict] = []
SRC: list[tuple[str, str]] = []


def F(k, v, tag=None):
    d = {"k": k, "v": v}
    if tag:
        d["tag"] = tag
    return d


def beat(section, heading, say, visual, facts=(), gap="", min_s=0, src=()):
    bid = f"4.{len(BEATS) + 1:04d}"
    BEATS.append({"id": bid, "section": section, "heading": heading, "say": say, "visual": visual,
                  "facts": [F(*f) if isinstance(f, tuple) else f for f in facts], "gap": gap, "min_s": min_s})
    SRC.append((bid, "; ".join(src)))


def title(text, sub, say, section="", src=()):
    beat(section, text, say, {"type": "title", "text": text, "sub": sub}, src=src)


def image(path, caption="", full=False):
    v = {"type": "image", "path": path}
    if caption:
        v["caption"] = caption
    if full:
        v["full"] = True
    return v


def clip(n, t0, t1, speed=1.0, caption=""):
    v = {"type": "clip", "path": V4(n), "t0": t0, "t1": t1, "speed": speed, "crop": "v4"}
    if caption:
        v["caption"] = caption
    return v


def lst(ttl, rows, full=False):
    v = {"type": "list", "title": ttl,
         "rows": [dict(zip(("text", "value", "tag"), r)) if len(r) == 3 else {"text": r[0], "value": r[1]}
                  for r in rows]}
    if full:
        v["full"] = True
    return v


def table(ttl, cols, rows, tags=None, full=False):
    v = {"type": "table", "title": ttl, "cols": cols, "rows": rows}
    if tags:
        v["tags"] = tags
    if full:
        v["full"] = True
    return v


# ================================================================================================ opener
title("4 · Wiring and gas",
      "The cabinet, every cable, the interlocks, the sensors, the gas panel, the lines and the purge path, "
      "in the order they are fitted",
      "Chapter 4 is wiring and gas. It follows every cable and every gas line on FT-1 in the order they go in: "
      "the cabinet at S1, the safety chain at S2, heaters, the I/O node and the gas at FT-0, then the changes for "
      "FT-1.")

S = "Before starting"
beat(S, "Where this stands",
     "First, where this stands. None of this has been bought, wired or powered. No electrician, laser safety "
     "officer or EHS reviewer has looked at it yet. So every check here is a plan, and the gaps are shown in red.",
     lst("What exists today", [
         ("Pin map, interlock ladder, power budget", "control/", "source"),
         ("Cabinet model: rails, ducts, 11 glands", "cad/ft_electrical.py", "model"),
         ("Cable routes, lengths, bend radii", "cad/out/electrical.md", "model"),
         ("Gas P&ID, flow and purge models", "gas-vacuum/, out/", "model"),
         ("Wire, ferrules, plugs, glands, sealant", "PR 473 full BOM", "source"),
         ("Wired, powered or reviewed", "nothing yet", "gap"),
     ]),
     [("Hardware wired", "none yet", "gap"), ("Electrician review", "not yet", "gap"),
      ("LSO review", "not yet", "gap"), ("EHS review", "not yet", "gap")],
     gap="Not reviewed yet: electrician, laser safety officer, EHS", min_s=7,
     src=(CTRL + " §11", ELPY, ELMD, PID, FLOW, P473E))

beat(S, "The order of work",
     "The work follows the build states. The cabinet and the scan head's cables go in at S1. The interlock "
     "station and the safety relay come at S2. FT-0 adds the heaters, the I/O node and the gas. FT-1 swaps the "
     "heater supply, adds a second cylinder and a bigger flowmeter, and plumbs the T3 bed.",
     lst("Chapter 4, in order", [
         ("Cabinet: stand, glands, rails, breakers, supplies", "S1"),
         ("Earth, mains, and the scan head's cables", "S1"),
         ("Interlock station, switches, safety relay", "S2"),
         ("K3 stop relay, K4 gas relay, laser signals", "S2"),
         ("Heater circuit, limit, thermocouples, Pi node", "FT-0"),
         ("Gas: cylinder, panel, feed, exhaust, O2, purge", "FT-0"),
         ("Heater supply swap, two cylinders, flowmeter", "FT-1"),
         ("T3 lines, motion and powder wiring, sensors", "FT-1"),
         ("Cable audit, power budget, checks before power", "all"),
     ]), min_s=9, src=(CTRL, PROC))

beat(S, "Tools for this chapter",
     "These are the tools. Most are a panel builder's usual kit. The crowfoot wrench, the leak detector and the "
     "oxygen calibration gas are named in the repo; the rest are this chapter's pick.",
     lst("Tools", [
         ("Wire stripper, ferrule crimper, terminal screwdrivers", "", "estimate"),
         ("Multimeter and 4-wire milliohm meter", "", "estimate"),
         ("Insulation tester", "500 V DC", "estimate"),
         ("Soldering iron, heat gun (D-sub plugs, heat-shrink)", "", "estimate"),
         ("Knockout punches", "M16, M20, M25", "estimate"),
         ("Tube cutter, deburrer, tube benders", "1/4 to 3/4 in.", "estimate"),
         ("Crowfoot on a ratchet", "7/8 in., 3/8 in. drive", "source"),
         ("Leak detector, O2 calibration gas", "FT-0 hold point", "source"),
         ("Gap inspection gauge for tube fittings", "", "estimate"),
     ]), [("Named in the repo", "crowfoot, leak detector, cal gas")], min_s=9,
     src=(GVR + " Assembly order", PROC + " FT-0-285"))

# ================================================================================================ S1 cabinet
S = "S1 · the cabinet"
title("S1 · the cabinet", "Stand, glands, back panel, breakers, supplies, earth, mains, and the scan head's cables",
      "S1. The control cabinet goes on its own stand at the bench's right end, over the PC.", S)

beat(S, "The cabinet's stand",
     "The cabinet hangs on two 30 millimeter extrusion uprights joined by two tie bars and four corner brackets. "
     "Its four keyhole feet drop onto M6 button heads with fender washers, in T-nuts on the uprights' front slots.",
     clip(3, 115.4, 147.4, 2.0),
     [("Uprights", "2 × 1039.5 mm, 30 series", "source"), ("Tie bars", "2 × 427 mm", "source"),
      ("Brackets", "4 inside corner brackets", "source"), ("Fasteners", "12 × M6×12 BHCS, 12 T-nuts", "source"),
      ("Feet", "4 × M6 + 6×18 mm fender washer", "source"), ("Tool", "4 mm hex key", "estimate")],
     gap="Not drawn: the stand's joining hardware (brackets are an estimate)",
     src=(P473E + " C6 stand lines", P473H + " rows F, T"))

beat(S, "Eleven gland holes in the bottom",
     "Eleven cable glands go through the cabinet's bottom, punched in the lab. Five are M16, five are M20, and "
     "one M25 takes the heater harness. Nine sit in three rows behind the PC; the two thermocouple glands sit at "
     "the front.",
     image(A + "glands.png"),
     [("M16 × 5", "16.5 mm holes: fan, interlock, stack, 2 × TC", "source"),
      ("M20 × 5", "20.5 mm holes: block, eth, mains, ±15 V, station", "source"),
      ("M25 × 1", "25.5 mm hole: heater harness", "source"),
      ("Glands", "polyamide, IP68, locknut inside", "source"),
      ("Check", "deburred; the seal grips the jacket")],
     gap="Part numbers not read yet: the gland and locknut articles", min_s=8,
     src=(ELPY + " GLANDS", P473H + " rows G16, G20, G25", P473E + " C6 glands"))

beat(S, "Drill and tap the back panel",
     "The back panel is a steel pan, drilled and tapped in the lab: twenty-two M6 taps for the DIN rail screws "
     "and sixteen M4 taps for the wiring duct. Later, the FT-1 heater supply hangs from four more M4 screws "
     "put in from behind.",
     image(A + "panel.jpg"),
     [("Panel", "1/8 in. steel pan", "source"), ("M6 taps", "22, drill 5.0 mm", "source"),
      ("M4 taps (duct)", "16", "estimate"), ("M4 clearance (FT-1)", "4, heater supply's side", "source"),
      ("Tool", "drill, M6 and M4 taps")],
     gap="No hole table for the back panel: positions come from the model", min_s=6,
     src=(P473H + " rows A-E", P473E + " C6"))

beat(S, "Four DIN rails, A to D",
     "Four DIN rails go on next. Rail A is the deep rail, because the 24 volt control supply weighs a "
     "kilogram. Rails B and C are 480 millimeters long and rail D is 212. Each screw gets a flat washer across "
     "the rail's slot.",
     image(A + "cabinet-map.png"),
     [("Rail A", "480 mm, 35 × 15 mm", "source"), ("Rails B, C", "480 mm, 35 × 7.5 mm", "source"),
      ("Rail D", "212 mm", "source"), ("Screws", "22 × M6×12 pan + DIN 125 washer", "source"),
      ("Spacing", "C every 50 mm, others 100 mm", "model"), ("Check", "rail A is 1.5 mm thick (#408)", "source")],
     min_s=6, src=(ELPY + " rails", P473E + " C6 rails", P473H + " slots"))

beat(S, "Wiring duct and covers",
     "Slotted wiring duct runs along the top, between rails A and B, between B and C, and down the right side "
     "for the field cables. Sixteen M4 pan heads with washers hold it down.",
     image(IMG + "electrical/cabinet-exploded.png", "cad/ft_electrical.py, exploded"),
     [("Duct", "1 × 2 in. slotted, light gray", "source"), ("Runs", "top, A-B, B-C, right side", "model"),
      ("Screws", "16 × M4×8 pan + washer", "estimate"), ("Covers", "1 in. duct cover", "source")],
     src=(ELPY + " ducts", P473E + " C6 duct"))

beat(S, "Rail A: breakers and supplies",
     "Rail A carries the breakers and the supplies. A 20 amp two pole main breaker feeds three branches: 6 amps "
     "for the plus and minus 15 volt pair, 6 amps for 24 volt control, and 10 amps for the heater supply. Then "
     "come the 24 volt control supply, the two 15 volt supplies, and the Pi's 5 volt supply.",
     clip(3, 168.5, 224.9, 3.0),
     [("Q1 main", "2-pole 20 A, C curve", "source"), ("Q2", "6 A: ±15 V pair", "source"),
      ("Q3", "6 A: 24 V control", "source"), ("Q4", "10 A: heater supply", "source"),
      ("Supplies", "24 V 10 A; 2 × 15 V 9.5 A; 5 V 6.5 A", "source"),
      ("Pi supply's breaker", "not named in the model", "gap")],
     src=(ELPY + " rail A", P473E + " C5, C6, L6, C2"))

beat(S, "Rail B: the logic rail",
     "Rail B is the logic rail: the safety relay, the relay modules K3 and K4, eight output relays with their "
     "eight logic modules, the sixteen channel opto input board, the Pi node, and the USB serial adapter for the "
     "temperature controllers.",
     lst("Rail B, left to right", [
         ("Safety relay", "2 safety outputs, 24 V", "source"),
         ("K3, K4 relay modules", "24 V coil, 1 changeover each", "source"),
         ("Output relays", "8", "source"),
         ("Logic modules, 3.3 V to 24 V", "8", "source"),
         ("Opto input board", "16 channels", "source"),
         ("Pi node on a DIN plate", "Pi 5 + 2 boards", "source"),
         ("USB to serial adapter", "the controllers' bus", "source"),
         ("End plates", "2 + 2", "source"),
     ]), [("Safety relay", "Omron G9SE-201"), ("Relays", "PLC-RSC-24DC/21", "source"),
          ("Logic modules", "MOS 5VTTL/24VDC", "source"), ("Opto board", "24DIA16_R, on a UM 72 carrier", "source")],
     min_s=8, src=(ELPY + " rail B", P473E + " S1, C3, C4"))

beat(S, "Rails C and D: heater switching, terminals",
     "Rail C switches the heaters: the two safety contactors, the two solid state relays on their heat sinks, "
     "and forty-eight field terminals where every cable from the machine lands. Rail D holds the mains "
     "terminals with four earth blocks, sixteen DC distribution blocks joined by cut jumpers, and the 12 volt "
     "converter for the hopper vibrator.",
     lst("Rails C and D", [
         ("K1, K2 safety contactors", "12 A, 24 V coil", "source"),
         ("Solid state relays, zones 1 and 2", "20 A out, on heat sinks", "source"),
         ("Field terminals", "48", "source"),
         ("Mains terminals, L and N", "8", "source"),
         ("Protective earth blocks", "4, green-yellow", "source"),
         ("DC distribution blocks", "16, in 5 commoned groups", "source"),
         ("12 V converter (vibrator)", "12 V 2.5 A", "source"),
     ]), [("Blocks to number", "76, one tag set", "source"), ("Jumpers", "5 × 24-pole, cut", "source"),
          ("End covers", "3", "source")],
     min_s=8, src=(ELPY + " rails C, D", P473E + " C6 terminal lines"))

beat(S, "Cabinet wire, by circuit",
     "Inside, the wire size follows the circuit. Mains and earth are 14 gauge. The heater circuit is 12 gauge, "
     "because it carries up to 16.7 amps on the T3 bed. 24 volt control is 18 gauge, and the Pi's logic is 22 "
     "gauge. That's about 150 wires, each end in a ferrule and marked.",
     table("Wire inside the cabinet (PR 473)", ["Circuit", "Wire", "About"], [
         ["Line", "14 AWG black", "15 wires × 0.4 m"],
         ["Neutral", "14 AWG white", "12 wires × 0.4 m"],
         ["Protective earth", "14 AWG green/yellow", "10 wires × 0.4 m"],
         ["Heater +24 V", "12 AWG red", "8 wires × 0.35 m"],
         ["Heater 0 V", "12 AWG black", "8 wires × 0.35 m"],
         ["+24 V control", "18 AWG blue", "60 wires"],
         ["0 V and returns", "18 AWG white/blue", "40 wires × 0.5 m"],
         ["Pi logic", "22 AWG, colors", "30 wires × 0.3 m"],
     ], ["estimate"] * 8),
     [("Wire", "UL 1015 / MTW, 600 V, 105 °C", "source"),
      ("Ferrules", "200 × 18, 80 × 14, 16 × 12, 40 × 22 AWG", "estimate"),
      ("Markers", "about 300 wire ends", "estimate"), ("Terminal torque", "each maker's value", "gap")],
     gap="Not written yet: the cabinet's point-to-point wire list", min_s=10,
     src=(P473E + " C6 wire, ferrule, label lines",))

beat(S, "Protective earth first",
     "Protective earth goes in before anything else. Green and yellow wires run from the earth blocks to the "
     "cord, the back panel, the door, the cabinet body, the rails, all five supplies and the stand, on ring lugs "
     "at the studs. Check each bond with a four wire milliohm meter.",
     lst("Earth bonds", [
         ("Cord's earth to the PE blocks", ""),
         ("Back panel stud", "ring lug", "estimate"),
         ("Door stud", "ring lug", "estimate"),
         ("Cabinet body stud", "ring lug", "estimate"),
         ("Each DIN rail", ""),
         ("Five AC supplies' earth terminals", "5", "source"),
         ("The cabinet stand", "ring lug", "estimate"),
         ("Machine frame and box to building ground", "chapter 5"),
     ]),
     [("Wire", "14 AWG green/yellow, ~10 × 0.4 m", "estimate"), ("Lugs", "6 ring, #10 (M5)", "estimate"),
      ("Tool", "4-wire milliohm meter"), ("Pass if", "≤ 0.1 Ω each bond", "estimate"),
      ("From", "the lab's bonding check (electrical.md §8)", "source")],
     min_s=8, src=(P473E + " C6 PE wire, ring terminals", OLDEL + " §8", PARTS + " S17"))

beat(S, "Mains cord and the main breaker",
     "The mains cord is about a meter of 14 gauge oil resistant cord, through an M20 gland, with a 15 amp plug. "
     "Line and neutral land on the mains terminals, then the main breaker. The emergency stop does not cut mains; "
     "it opens the laser's loops and the heater contactor.",
     clip(3, 408.1, 433.7, 2.0),
     [("Cord", "SJOOW 14/3, 0.99 m needed", "source"), ("Plug", "NEMA 5-15P, 15 A 125 V", "source"),
      ("Gland", "M20", "source"), ("Main breaker", "Q1, 2-pole 20 A", "source"),
      ("Ask the electrician", "Q1's 20 A against 14 AWG wire", "estimate")],
     gap="Open: a 15 A outlet or a 20 A circuit (chapter 5)",
     src=(P473C + " mains_cab", P473E + " C6 cord, plug", CTRL + " §3", ELMD + " mains"))

beat(S, "Before mains power: continuity, polarity, insulation",
     "Before mains goes on, ring the cord end to end: line, neutral and earth each reach their own terminal, "
     "and line and neutral aren't swapped at any supply. Then test insulation from line and neutral to earth, "
     "with the supplies unplugged. Powering up is chapter 6.",
     lst("Mains checks", [
         ("Breakers off; supplies' inputs unplugged", ""),
         ("Plug pins to L, N, PE terminals", "continuity", "estimate"),
         ("L and N at each of 5 supplies", "not swapped", "estimate"),
         ("Insulation, L + N to PE", "≥ 1 MΩ at 500 V DC", "estimate"),
         ("Earth bonds", "≤ 0.1 Ω", "estimate"),
         ("First power, nothing downstream", "chapter 6"),
     ]),
     [("Tool", "multimeter, insulation tester"), ("Who", "an electrician"),
      ("Pass values", "common practice, not from a file", "estimate")],
     min_s=7, src=("practice: estimate", OLDEL + " §8"))

beat(S, "Plus and minus 15 volts for the scan head",
     "The scan head runs on plus and minus 15 volts from two 15 volt supplies in series, the center tap as "
     "zero. The cable is three 16 gauge cores with a foil shield, 2.2 meters. At 6 amps it drops 0.31 volts "
     "each way, so set each supply to about 15.3 volts.",
     image(IMG + "electrical/pm15.png", "the ±15 V cable, cabinet to the head's POWER IN"),
     [("Supplies", "2 × HDR-150-15, 13.5-18 V adj.", "source"), ("Cable", "3 × 16 AWG + foil, 2.16 m", "source"),
      ("Drop at 6 A", "0.31 V each way", "model"), ("Setting", "15.3 V each", "model"),
      ("Head's limit", "±(15 + 1.5) V, 6 A a rail", "source"), ("Breaker", "Q2, 6 A", "source")],
     src=(ELMD + " supplies", P473C + " pm15", P473E + " L6", IO + " H-01"))

beat(S, "The head's 9-pin power plug",
     "Solder the head's 9-pin power plug: three pins each for minus 15, zero, and plus 15. Before it goes near "
     "the head, read every pin with a meter on the live cable. The first time, power the head from a bench "
     "supply limited to half an amp.",
     table("POWER IN, 9-pin (control README §5)", ["Pins", "Rail"],
           [["1, 2, 6", "−15 V"], ["3, 7, 8", "0 V (GND)"], ["4, 5, 9", "+15 V"]], ["source"] * 3),
     [("Hood", "metal, jackscrews", "source"), ("Check", "each pin read live, head unplugged"),
      ("First power", "bench supply, 0.5 A limit", "source"), ("Shield", "to the hood at one end", "estimate")],
     min_s=6, src=(CTRL + " §5", P473E + " L7 hoods"))

beat(S, "The scan head's digital cable",
     "The scan head's digital cable runs from the scan card in the PC to the head. It's six shielded twisted "
     "pairs, 2.45 meters, with 25-pin plugs and metal hoods at both ends, bent no tighter than 64 millimeters.",
     image(IMG + "electrical/cables.png", "cable routes, cad/out/electrical.md"),
     [("Cable", "6 pairs, 24 AWG, foil + braid", "source"),
      ("Length", "2048 route, 2450 needed, 3000 stock (mm)", "model"),
      ("Bend", "64 mm drawn; maker's rule 51 mm", "model"), ("Plugs", "2 × 25-pin, metal hoods", "source"),
      ("Check", "pin to pin, no shorts, shield to shell")],
     src=(ELMD + " cable table", P473C + " xy2", P473E + " L7"))

beat(S, "The laser control cable",
     "The laser control cable joins the scan card's 9-pin laser port to the laser's 25-pin control socket: four "
     "shielded pairs, about one and a half meters. Its pin map waits for the laser's manual, so it's soldered "
     "after the laser arrives.",
     image(IMG + "electrical/cables.png", "cable routes, cad/out/electrical.md"),
     [("Cable", "4 pairs, 24 AWG, shielded", "source"), ("Length", "1120 route, 1476 needed (mm)", "model"),
      ("Plugs", "9-pin, slim hood 30.8 mm; 25-pin", "source"), ("Pin map", "after the laser's manual", "gap")],
     gap="Open on arrival: the 2015 laser's connectors and pins",
     src=(ELMD, P473C + " laser", P473E + " L7", CTRL + " §5, §9"))

beat(S, "PC, scan card and Ethernet",
     "The scan card goes in the PC's full height slot. The PC's own mains cord, and a 2 meter shielded "
     "Ethernet cable to the Pi node, finish the PC side.",
     image(IMG + "electrical/pc.png", "the PC under the cabinet"),
     [("Scan card", "RTC4 PCIe, slot 3", "source"), ("PC cord", "0.71 m needed, 1.8 m stock", "source"),
      ("Ethernet", "Cat 6 S/FTP, 2 m (0.55 m needed)", "source"),
      ("Check", "the card's 64-bit driver loads", "source")],
     src=(P473E + " C1, L5b, C2", P473C + " mains_pc, eth"))

beat(S, "The head's hoses",
     "Three 6 millimeter hoses also run to the head: cooling water in and out, and purge air for its mirrors. "
     "Where the water and air come from is chapter 5.",
     clip(3, 433.7, 460.6, 2.0),
     [("Hoses", "3 × Ø6 PU, ~1.9 m each", "source"), ("Water", "5 L/min, < 4 bar", "source"),
      ("Mirror air", "20 L/min", "source"), ("Supply side", "chapter 5")],
     src=(P473C + " hose", IO + " H-03, H-04"))

beat(S, "S1 check: every cable rung out",
     "Before S1 closes, ring out every cable: each conductor end to end, none touching another or the shield. "
     "Every shield is earthed at one end only, and signal cables run in their own duct, apart from mains and "
     "heater wires.",
     lst("S1 cable checks", [
         ("Each conductor, end to end", "continuity", "estimate"),
         ("No conductor to any other, or to the shield", "open", "estimate"),
         ("Shield earthed at one end, one star point", "", "estimate"),
         ("Signal duct apart from mains and heater duct", "", "estimate"),
         ("Bends no tighter than the maker's rule", "cad/out/electrical.md", "model"),
         ("Plugs locked by their jackscrews", ""),
         ("±15 V plug read live before it meets the head", "", "source"),
     ]), [("Tool", "multimeter"), ("Time", "about 2 h", "estimate"),
          ("Practice from", "desktop-lpbf/electrical.md §7", "source")],
     min_s=7, src=(OLDEL + " §7", ELMD, CTRL + " §5"))

# ================================================================================================ S2 safety
S = "S2 · the safety chain"
title("S2 · the safety chain", "Interlock station, lid and beam-tube switches, temperature switches, the safety relay, "
      "K3 and K4", "S2 closes the box around the beam, so the safety chain goes in now.", S)

beat(S, "Two channels, one safety relay",
     "The safety chain has two channels. Each runs through a contact on the emergency stop, the lid switch, the "
     "beam tube switch, the key switch and two temperature switches, all in series. If either channel opens, the "
     "safety relay opens both of the laser's interlock loops.",
     image(A + "safety-chain.png"),
     [("Inputs", "T11-T12, T21-T22", "source"), ("Outputs", "13-14, 23-24: 30 V DC 5 A", "source"),
      ("Drop-out", "within 15 ms", "source"), ("Laser off", "diode power off within 500 ms", "source"),
      ("Mismatch", "latches until reset")],
     min_s=8, src=(CTRL + " §2.1", IO + " S-01..S-07"))

beat(S, "The interlock station",
     "The interlock station is a three-hole control box on the bench: a 40 millimeter mushroom emergency stop "
     "with three closed contacts, a key switch, a blue reset button, and the red emission lamp.",
     clip(4, 195.1, 219.9, 2.0),
     [("Box", "3 holes, 22 mm, IP66", "source"), ("E-stop", "40 mm, 3 NC, push-lock, turn-reset", "source"),
      ("Key switch", "2 positions, 1 NO + 1 NC", "source"), ("Reset", "blue, 1 NO, momentary", "source"),
      ("Lamp", "red LED, 24 V: EMISSION", "source")],
     src=(P473E + " S1", PARTS + " S1"))

beat(S, "Station: three things to settle",
     "Three things on the station are open. The key switch as listed has one normally open and one normally "
     "closed contact, but the pin map wants three normally open. The white laser start button is in the pin map "
     "but not in the parts list. And nothing fixes the station to the bench yet.",
     lst("Open on the station", [
         ("Key switch contacts: pin map wants 3 normally open", "listed: 1 NO + 1 NC", "gap"),
         ("Two to the chain, one to the laser's remote key", "pins 8-9", "source"),
         ("LASER START button, white (pin map S-14)", "not in the parts list", "gap"),
         ("Station fixed to the bench", "4 × M4, not in the BOM", "gap"),
     ]), gap="Open: key switch contacts, the START button, the station's mounting", min_s=6,
     src=(IO + " S-11, S-14", P473E + " S1 key switch note", P473H + " row R"))

beat(S, "Station cable: twelve cores",
     "The station cable is twelve half square millimeter cores, oil resistant, 1.7 meters, through M20 glands at "
     "both ends. It carries the stop and key contacts, the stop's third contact to K1, the reset button and the "
     "lamp.",
     image(A + "station.jpg", "the interlock station and its cable (cad/ft_electrical.py)"),
     [("Cable", "12 × 0.5 mm², oil-resistant", "source"), ("Length", "1307 route, 1672 needed (mm)", "model"),
      ("Glands", "M20 in the station's knockout; M20 at the cabinet", "source"),
      ("Core map", "not written", "gap")],
     gap="Not written yet: the station cable's core-by-core map",
     src=(P473C + " station", P473E + " S1 cable", P473H + " row K"))

beat(S, "Stack light on the post",
     "The three tier stack light, red, amber and green, sits on a small aluminum plate on a frame post. Its five "
     "core cable carries the three lamps, a buzzer and zero volts. Amber and red follow the laser's own outputs; "
     "green is the Pi's safe to open lamp.",
     clip(4, 220.8, 233.2, 1.5),
     [("Light", "3 tiers, 24 V DC", "source"), ("Cable", "5 × 0.5 mm², 1399 mm needed", "model"),
      ("Plate", "3 mm 6061, 85 × 50 mm, no DXF yet", "gap"),
      ("Screw into the post", "M6 drawn; core takes M8: check", "gap"),
      ("Studs' nuts", "not in the BOM", "gap")],
     gap="No drawing yet: the stack-light plate",
     src=(P473E + " S1 stack lines", P473H + " stack-light plate rows", IO + " S-15"))

beat(S, "Lid and beam-tube switches",
     "The lid switch is a safety door switch with two closed contacts and one open, on the box's front wall, its "
     "key actuator on the lid. One closed contact goes in each channel; the open one tells the Pi the lid is "
     "shut. A second switch of the same family watches the beam tube.",
     clip(4, 186.6, 195.1, 1.0),
     [("Lid switch", "D4NS-2CF: 2 NC + 1 NO", "source"), ("Actuator", "D4DS-K key, from the top", "source"),
      ("To the Pi", "LID_CLOSED, pin 3", "source"), ("Beam tube", "D4NS class, 2 NC", "source"),
      ("Check", "key out or tube off: both NC open"), ("Cost", "$79-97 the pair", "source")],
     src=(IO + " S-09, S-10", PARTS + " S5", CTRL + " §10"))

beat(S, "Four 75 °C temperature switches",
     "Four bimetal switches open at 75 degrees Celsius: two on the beam tube and two on the window ring, one of "
     "each in each channel. A hot tube or window opens the chain even if software misses it. How they mount, "
     "and how each is proven before fitting, isn't written yet.",
     lst("Temperature switches", [
         ("Beam tube", "2, one per channel", "source"),
         ("Window ring", "2, one per channel", "source"),
         ("Open at", "75 °C, normally closed", "source"),
         ("Software warns, window", "55 °C", "source"),
         ("Software stops, window", "65 °C", "source"),
         ("Software stops, tube (stray beam)", "> 60 °C", "source"),
         ("Mounting on tube and ring", "not designed", "gap"),
         ("Bench proof before fitting", "not written", "gap"),
     ]), [("Part", "4 × 67L075", "source"), ("Cost", "$32 for four", "source")],
     gap="Not designed: the switches' mounting; no bench test written", min_s=8,
     src=(IO + " S-12", CTRL + " §1.2", PARTS + " S6"))

beat(S, "Thermocouples on the window and tube",
     "Two patch thermocouples go on the same spots. Green in-line sockets join them to type K extension cables, "
     "1.3 meters each, down to the cabinet's two front glands. To check polarity, warm the patch: the reading "
     "must rise.",
     clip(4, 241.1, 246.5, 1.0),
     [("Window ring", "thermocouple board ch0", "source"), ("Beam tube", "ch1", "source"),
      ("Extensions", "1285 and 1258 mm, from one 10 m reel", "model"), ("Glands", "2 × M16, cabinet front", "source"),
      ("Open thermocouple", "reads −9999", "source"), ("Check", "warm the patch: reading rises")],
     src=(IO + " P-02", P473C + " tc_ext", P473E + " C7"))

beat(S, "Safety relay terminals",
     "Here is the safety relay's wiring. Channel one goes to T11 and T12, channel two to T21 and T22, and the "
     "reset button to T31 and T32. Output 13 to 14 closes the laser's first interlock loop, and 23 to 24 the "
     "second. Its status output tells the Pi, and holds K3.",
     table("Omron G9SE-201", ["Terminal", "Wired to"], [
         ["24 V supply", "24 V control, 3 W"],
         ["T11-T12", "channel 1: stop, lid, tube, key, 2 temp. switches"],
         ["T21-T22", "channel 2: the second contact of each"],
         ["T31-T32", "blue reset, held ≥ 250 ms"],
         ["13-14", "laser interlock loop 1, pins 1-4"],
         ["23-24", "laser interlock loop 2, pins 2-3"],
         ["X1", "Pi SAFETY_OK pin 14, and K3's coil"],
     ], ["source"] * 7),
     [("Status X1", "PNP 100 mA, not a safety output", "source"), ("Laser pins", "from the pin map", "source")],
     gap="Open on arrival: the laser's interlock pins (2015 unit)", min_s=8,
     src=(IO + " S-01..S-07", CTRL + " §2.1"))

beat(S, "Interlock cable to the laser",
     "The interlock cable carries the two safety outputs to the laser's interlock plug: four cores and a "
     "shield, 1.5 meters, through an M16 gland.",
     clip(4, 272.9, 275.0, 1.0),
     [("Cable", "4 × 0.5 mm² + shield", "source"), ("Length", "1176 route, 1535 needed (mm)", "model"),
      ("Gland", "M16", "source"), ("Plug at the laser", "9-pin", "estimate"),
      ("Check", "each loop opens with each device")],
     gap="Open on arrival: the laser's INTERLOCK connector",
     src=(P473C + " interlock", P473E + " S1", CTRL + " §5"))

beat(S, "K3: the scan card's hardware stop",
     "K3 is held on by the safety relay's status output. When the chain opens, K3 drops, and its closed contact "
     "pulls the scan card's stop line to ground, so marking stops in hardware too.",
     clip(4, 300.6, 307.9, 1.5),
     [("Relay", "1 changeover, 24 V coil", "source"), ("Contact", "NC: scan card's stop line to ground", "source"),
      ("Where", "scan card's 9-pin, pin 9", "source"), ("Coil", "from the safety relay's X1"),
      ("Cable to the scan card", "not in the cable list", "gap")],
     src=(IO + " R-04, S-13", CTRL + " §2.1"))

beat(S, "K4: room oxygen cuts the argon",
     "K4 is the gas relay. Its coil runs through the room oxygen monitor's alarm relay, which opens if room air "
     "falls to 19.5 percent. K4's contacts sit in series with both argon valves, so low room oxygen shuts the "
     "argon whatever the Pi asks.",
     image(A + "gas-ladder.png"),
     [("Alarm", "opens at 19.5 % O2", "source"), ("Monitor relay", "normally closed, 0.5 A", "source"),
      ("Cuts", "main and low-flow argon valves"),
      ("K4 contacts", "pin map: 2 NO; drawn: 1 changeover", "gap")],
     src=(IO + " G-07, G-08", CTRL + " §2.1", ELPY + " rail B"))

beat(S, "Laser signals to the Pi and the lamps",
     "The laser also reports back. Its ready, supply active and emission outputs reach the Pi through the opto "
     "board, and supply active and emission also light the amber and red lamps. The remote key, the start "
     "button and the serial line have no cable in the list yet.",
     table("Laser signals (io-list)", ["Laser signal", "Goes to"], [
         ["Error / Ready", "Pi pin 19, LASER_READY"],
         ["Power supply active", "Pi pin 15 + amber lamp"],
         ["Emission on", "Pi pin 16 + red lamp"],
         ["Remote key, pins 8-9", "key switch's third contact"],
         ["Remote start, pins 10-11", "LASER START button"],
         ["Serial, 57,600 8N1", "PC, through a USB adapter"],
         ["Analog power, 1-10 V", "scan card"],
         ["Gate", "scan card's laser-on"],
     ], ["source", "source", "source", "gap", "gap", "gap", "source", "source"]),
     [("Outputs", "24 V, 100 mA each", "source"), ("USB serial adapter", "not in the parts list", "gap")],
     gap="No cable yet: laser status, remote key, START, serial", min_s=8,
     src=(IO + " L-04..L-12",))

beat(S, "Every interlock: what opens it, what it cuts",
     "Here is every interlock in one table: what opens it, and what it cuts. Chapter 6 proves each one, one at a "
     "time.",
     table("Interlocks as wired (proof: chapter 6)", ["Device", "Opens when", "Cuts"], [
         ["E-stop", "pressed", "both laser loops, scan stop, heaters (K1)"],
         ["Lid switch", "lid open", "both laser loops, scan stop"],
         ["Beam-tube switch", "tube off", "both laser loops, scan stop"],
         ["Key switch", "key off", "both laser loops, the laser's key"],
         ["Temperature switches × 4", "tube or window ≥ 75 °C", "both laser loops, scan stop"],
         ["Limit controller", "plate > 240 °C, or TC break", "heaters (K2), latched"],
         ["Pi watchdog", "no Pi for 5 s", "heaters (K1), vibrator, LEDs"],
         ["Room O2 monitor", "room ≤ 19.5 %", "both argon valves (K4)"],
         ["Water flow switch", "no flow", "software only; part not chosen"],
     ], ["source"] * 8 + ["gap"], full=True), min_s=12,
     src=(CTRL + " §1.2, §2.1", IO))

beat(S, "What the contact model already shows",
     "The control model already ran every contact state, over a million, and found none where the laser can "
     "fire with a contact open, and no single fault that leaves the beam on. It doesn't replace a proof on real "
     "hardware, and there's no performance level calculation yet.",
     lst("Contact-level check (control README §2.2)", [
         ("Contact states checked", "1,048,576", "model"),
         ("Laser on with any contact open", "0", "model"),
         ("Single faults that leave the beam on", "0 of 16", "model"),
         ("Stuck contact found by operating its own device", "14 of 14", "model"),
         ("Daily proof: stop, key, lid, tube, one at a time", "chapter 7", "source"),
         ("Performance level (PL) calculation", "not done", "gap"),
     ]), gap="Not done: the performance level calculation", min_s=7,
     src=(CTRL + " §2.2, §11",))

beat(S, "S2 hold point",
     "S2 ends at a hold point: earth continuity on frame, box, door and cabinet, then the interlock chain "
     "proven with the laser's emission inhibited, guide laser only. The laser safety officer signs off before "
     "any process emission. Chapter 6 runs it.",
     clip(4, 339.5, 345.5, 1.0),
     [("Hold point", "S2-102", "source"), ("Tools", "multimeter, guide laser"),
      ("Who", "the LSO signs off")],
     src=(PROC + " S2-102",))

# ================================================================================================ FT-0 heat + I/O
S = "FT-0 · heaters and the I/O node"
title("FT-0 · heaters and the I/O node", "Heater supply, contactors, solid state relays, the limit controller, "
      "thermocouples, the Pi node", "FT-0 lays the first tracks on a heated plate. The heater circuit, its "
      "limit and the Pi node go in now.", S)

beat(S, "The heater circuit",
     "The heaters run from their own 24 volt supply. Current passes K1, then K2, then a solid state relay for "
     "each zone. K1 drops if the emergency stop is pressed or the Pi stops enabling heat. K2 drops if the limit "
     "controller trips.",
     image(A + "heater-ladder.png"),
     [("K1 coil", "E-stop 3rd contact + HEAT_EN (pin 25)", "source"), ("K2 coil", "limit controller's relay", "source"),
      ("SSRs", "pulsed by the zone controllers"), ("T3 load", "8 × 2.08 A = 16.7 A", "source"),
      ("Fuse F1", "15 A on the ladder; not in the parts list", "gap")],
     gap="Open: F1 was sized for FT-0; T3's eight heaters draw 16.7 A", min_s=7,
     src=(CTRL + " §2.1", IO + " T-01, T-07, T-08", "control/diagrams/interlock-ladder.png"))

beat(S, "FT-0's heater supply on its shelf",
     "At FT-0 the heater supply is a 350 watt unit on a bent aluminum shelf under rail C. Four M4 screws go up "
     "into the supply, and four more hold the shelf and supply to the panel. The relays and the opto board go "
     "in next to it.",
     clip(5, 337.3, 350.5, 1.5),
     [("Supply", "LRS-350-24: 24 V 14.6 A", "source"), ("Shelf", "0.080 in. 5052, 8 holes, 1 bend", "source"),
      ("Screws", "4 × M4×5 up, 4 × M4×8", "source"), ("Breaker", "Q4, 10 A", "source")],
     src=(P473E + " H2, H2c", P473H + " H2c rows"))

beat(S, "K1, K2 and the solid state relays",
     "K1 and K2 are 12 amp safety contactors with 24 volt coils. Their main contacts are in series in the "
     "heater supply's positive line. K1's mirror contact tells the Pi it's on; K2's tells the Pi the limit is "
     "healthy. Each zone's solid state relay sits on its own heat sink.",
     clip(5, 710.7, 727.7, 2.0),
     [("Contactors", "12 A, 24 V coil, 5.8 W", "source"), ("Rating", "18 A DC-1", "source"),
      ("K1 mirror contact", "Pi K1_ON, pin 7", "source"), ("K2 mirror contact", "Pi LIMIT_OK, pin 20", "source"),
      ("SSR", "3.5-32 V in, 20 A out", "source"), ("Heat sink", "2.0 °C/W each", "source")],
     src=(IO + " T-03, T-07, T-08", P473E + " H2b, H5"))

beat(S, "On the door: controllers and the limit",
     "Two square cutouts in the door take the zone controllers, and a wider one takes the limit controller. "
     "The limit trips at 240 degrees and latches, and drops if its thermocouple breaks. Their wires cross the "
     "hinge in a spiral wrap bundle.",
     clip(5, 478.6, 484.8, 1.0),
     [("Controller cutout", "45 × 45 mm", "source"), ("Limit cutout", "71 × 29 mm", "source"),
      ("Controllers", "24 V, type K, serial addresses 1, 2", "source"), ("Limit set", "240 °C, latching", "estimate"),
      ("On TC break", "relay drops (setting c2)", "source"), ("Software stop", "plate > 225 °C", "source")],
     src=(ELPY + " door", IO + " T-04, T-06", CTRL + " §1.2", P473E + " spiral wrap"))

beat(S, "Heater harness and the bed's plug",
     "The bed's harness carries four heater pairs in 16 gauge red and black wire and two shielded type K pairs, "
     "in a braided sleeve, 1.55 meters, through the M25 gland. On the T3 bed it ends at a 10-way pluggable "
     "terminal block on the rod-end block.",
     clip(5, 128.6, 173.7, 3.0),
     [("Harness", "4 heater pairs + 2 type K pairs", "source"), ("Length", "1194 route, 1553 needed (mm)", "model"),
      ("Wire", "16 AWG: 10.3 m red, 10.3 m black", "source"), ("Sleeve", "1/2 in. braided PET, 2.6 m", "source"),
      ("Gland", "M25", "source"), ("Plug", "10-way, 5.08 mm: part not chosen", "gap")],
     src=(P473C + " heater", P473E + " H2b wire and plug lines"))

beat(S, "One thermocouple short at the T3 plug",
     "Here's a gap. The pin map wants two thermocouples in the plate, one for the controller and one for the "
     "limit. The harness has two pairs, but the T3 bed's 10-way plug passes eight heater wires and only one "
     "thermocouple. Which one the limit reads on T3 has to be settled.",
     lst("The T3 plate's thermocouples", [
         ("Pin map: plate controller thermocouple", "TC-P, down the rod", "source"),
         ("Pin map: plate limit thermocouple", "TC-L, down the rod", "source"),
         ("Harness", "2 type K pairs", "source"),
         ("T3 bed's 10-way plug", "8 heater + 2 TC wires", "source"),
         ("So the limit reads", "not settled", "gap"),
     ]), gap="Open: the T3 plate's limit thermocouple", min_s=6,
     src=(IO + " T-05", P473C + " heater", "PR 473 out/inventory.csv lead pigtail T3"))

beat(S, "Well-block leads through the back wall",
     "The well block's four heaters get eight 18 gauge PTFE extensions, butt spliced under heat shrink, laced, "
     "and held by a cushioned clamp on a standoff. They leave through an M20 gland in the box's back wall, and a "
     "1 meter cable takes them to the cabinet.",
     clip(5, 203.2, 212.6, 1.5),
     [("Extensions", "8 × 18 AWG PTFE, 200 °C", "source"), ("Splices", "8, under 25 mm heat-shrink", "source"),
      ("Clamp", "cushioned loop, on an M4 × 35 standoff", "source"), ("Back wall", "M20 (+ M16 spare)", "source"),
      ("Block cable", "677 route, 1011 needed (mm)", "model"), ("Standoff's deck hole", "in no hole table", "gap")],
     gap="No hole yet: the standoff's screw in the deck plates",
     src=(P473E + " H3 lines", P473H + " loop clamp row", P473C + " heater block cable"))

beat(S, "Check heaters and thermocouples",
     "Before any heat, read each heater cold: about 11.5 ohms. Test the heater leads to the frame for "
     "insulation. Warm each thermocouple and watch its reading rise, then unplug it and check the limit "
     "controller drops K2.",
     lst("Heater and thermocouple checks", [
         ("Each heater, cold", "about 11.5 Ω", "source"),
         ("Each heater: 24 V, 50 W", "2.08 A", "source"),
         ("Heater leads to frame", "≥ 1 MΩ at 500 V", "estimate"),
         ("Thermocouple polarity", "warm it: reading rises", "estimate"),
         ("Thermocouple unplugged", "controller shows open; K2 drops", "source"),
         ("Each SSR's LED", "follows its controller", "estimate"),
         ("Bed and block to earth", "≤ 0.1 Ω", "estimate"),
     ]), [("Tool", "multimeter, insulation tester"), ("Time", "about 1 h", "estimate")],
     min_s=7, src=(IO + " T-01, T-06", OLDEL + " §8"))

beat(S, "The Pi node",
     "The Pi node is a Raspberry Pi 5 on a DIN plate, with a thermocouple board and an analog board stacked on "
     "top, and its own 5 volt supply. It talks to the PC over Ethernet, and to the two zone controllers over the "
     "USB serial adapter.",
     clip(5, 363.2, 420.0, 3.0),
     [("Pi", "Pi 5, 4 GB, 32 GB card", "source"), ("Boards", "MCC 134 (4 TC) + MCC 128 (8 analog)", "source"),
      ("Supply", "5 V 6.5 A", "source"), ("Pins the boards use", "8-11, 12, 13, 26", "source"),
      ("Controllers' bus", "serial, addresses 1 and 2", "source")],
     src=(P473E + " C2, C3", IO + " P-01, T-04"))

# Pi outputs and inputs, read from io-list rows P-03 and P-04
p3, p4 = io_row("P-03"), io_row("P-04")
outs_pins = re.findall(r"\d+", p3["connector / pin"].split("(")[0])
outs_names = [s.strip() for s in p3["to"].split("(")[0].split(",")]
ins_pins = re.findall(r"\d+", p4["connector / pin"].split("(")[0])
ins_names = [s.strip() for s in p4["from"].split(",")]
assert len(outs_pins) == len(outs_names) == 8 and len(ins_pins) == len(ins_names) == 10, (outs_pins, ins_names)
DRIVES = {"ARGON": "main argon valve, through K4", "ARGON_LOW": "low-flow valve, through K4",
          "VENT": "vent valve", "TRACE_SAMPLE": "trace-cell valve", "VIBRATOR": "hopper vibrator (braked off)",
          "HEAT_EN": "K1's coil", "LEDS": "raking LED bars", "BEACON": "green SAFE TO OPEN lamp"}
FROM = {"SAFETY_OK": "safety relay X1", "LASER_PS_ACTIVE": "laser: supply active", "LASER_EMISSION": "laser: emission",
        "LASER_READY": "laser: error / ready", "LIMIT_OK": "K2's mirror contact", "ROOM_O2_OK": "room O2 monitor",
        "WATER_OK": "water flow switch (not chosen)", "LID_CLOSED": "lid switch's open contact",
        "K1_ON": "K1's mirror contact", "SIGN_LIT": "door sign (option, not fitted)"}

beat(S, "Eight Pi outputs",
     "The Pi drives eight outputs, each through a logic module and a 24 volt relay: four gas valves, the hopper "
     "vibrator, the heater enable, the raking lights and the green safe to open lamp. With every relay off, the "
     "machine is safe: valves closed, heaters off.",
     table("Pi outputs (io-list P-03)", ["Pi pin", "Output", "Drives"],
           [[p, n, DRIVES[n]] for p, n in zip(outs_pins, outs_names)], ["source"] * 8),
     [("Interface", "8 logic modules + 8 relays", "source"), ("All off", "valves closed, heaters off", "source"),
      ("At boot", "fit pull-downs, or check outputs stay off", "source")],
     min_s=9, src=(IO + " P-03", PARTS + " C3"))

beat(S, "Ten Pi inputs",
     "Ten inputs come back through the opto board: the safety relay's status, the laser's three outputs, the "
     "limit and K1 contacts, room oxygen, water flow, the lid, and the optional door sign.",
     table("Pi inputs (io-list P-04)", ["Pi pin", "Input", "From"],
           [[p, n, FROM[n]] for p, n in zip(ins_pins, ins_names)],
           ["gap" if n == "WATER_OK" else "source" for n in ins_names]),
     gap="Check: the opto board drawn talks over RS-485; io-list wires each input to a Pi pin", min_s=10,
     src=(IO + " P-04", P473E + " C3 opto board"))

beat(S, "Thermocouples and current loops",
     "The two boards read four thermocouples and three current loops. Two of the thermocouples, box air and the "
     "stage body, have no cable or gland in the list yet, and the stage body thermocouple has no part.",
     table("Analog inputs (io-list P-02, G-05..G-07)", ["Board, channel", "Sensor", "Signal"], [
         ["MCC 134 ch0", "window ring", "type K"],
         ["MCC 134 ch1", "beam tube", "type K"],
         ["MCC 134 ch2", "box air (probe in a bored fitting)", "type K"],
         ["MCC 134 ch3", "stage body", "type K"],
         ["MCC 128 ch0", "trace O2 analyzer", "4-20 mA, 250 Ω"],
         ["MCC 128 ch1", "exhaust O2 monitor", "4-20 mA = 0-25 %"],
         ["MCC 128 ch2", "room O2 monitor", "4-20 mA"],
     ], ["source", "source", "gap", "gap", "source", "source", "source"]),
     [("Box-air probe", "in the parts list", "source"), ("Box air, stage body", "no cable or gland", "gap"),
      ("Stage body thermocouple", "no part", "gap")],
     gap="Not routed: the box-air and stage-body thermocouples", min_s=8,
     src=(IO + " P-02, G-05, G-06, G-07", P473C, "PR 473 out/inventory.csv MON6"))

beat(S, "When the Pi stops",
     "If the PC loses the Pi for 2 seconds, the control program stops the job. If the Pi itself hangs, its "
     "watchdog drops the heater enable, the vibrator, the lights and the blower after 5 seconds. The safety "
     "chain depends on neither.",
     lst("Safe states", [
         ("No word from the Pi for 2 s", "the job stops (IO_LINK_LOST)", "source"),
         ("Pi watchdog after 5 s", "heat enable, vibrator, LEDs, blower off", "source"),
         ("Valves de-energized", "normally closed: argon off", "source"),
         ("Laser safety chain", "all hardware: unaffected", "source"),
     ]), min_s=5, src=(CTRL + " §1.2", IO + " P-03"))

# ================================================================================================ FT-0 gas
S = "FT-0 · gas"
title("FT-0 · gas", "Cylinder, regulator, gas panel, feed and exhaust lines, HEPA, oxygen, the purge path",
      "Now the gas. Argon comes in from a cylinder, crosses the bed, and leaves through a check valve and a HEPA "
      "filter.", S)

beat(S, "The gas path",
     "This is the whole path. Cylinders, regulator and flowmeter feed the gas panel's valves. One line enters "
     "the box through the left wall and feeds the nozzle. The collector sends the gas out through the right and "
     "back walls, into a tee, a check valve, the HEPA filter and the exhaust oxygen monitor. A tap on the check "
     "valve feeds the trace oxygen analyzer.",
     image(A + "gas-pid.png", full=True), min_s=12, src=(PID,))

beat(S, "Cylinder stand and restraint",
     "The argon cylinders stand in a welded two cylinder stand, each in its own strap. Each is also strapped to "
     "the wall twice, at a third and two thirds of its height, so every cylinder is held on its own and double "
     "fastened. Anchoring the stand to the floor is chapter 5.",
     clip(5, 580.5, 600.3, 2.0),
     [("Stand", "72 × 28 × 10.5 in., 2 cylinders", "source"), ("Straps", "1.5 in., one per cylinder", "source"),
      ("Wall", "2 brackets, at 1/3 and 2/3 height", "source"), ("Cylinder", "size 300, about 9.5 std m³", "source"),
      ("Rule", "each held on its own, double fastened"), ("Floor anchors", "4 holes: chapter 5", "source")],
     src=(PARTS + " G10b, S22, G2b", FTR + " §3.7"))

beat(S, "FT-0: a flowmeter-regulator on one cylinder",
     "FT-0 starts with one cylinder and a flowmeter regulator that reads up to 70 standard cubic feet an hour: "
     "enough for 27 liters a minute, not for the T3 bed. Its 10 foot hose reaches an adapter on the panel's "
     "valve bracket. The cylinder nut seals metal to metal, so it gets no sealant.",
     image(A + "supply-ft0.jpg", "FT-0's argon supply (cad, gas-vacuum)"),
     [("Regulator", "0-70 SCFH, CGA 580", "source"), ("Hose", "10 ft, 5/8-18 nuts", "source"),
      ("Panel adapter", "CGA 032 × 1/4 NPT female", "source"), ("Cylinder nut", "no sealant: metal seat", "estimate"),
      ("Check", "leak detector on the nut")],
     src=(P473G + " G1, G10d",))

beat(S, "Thread sealant: pipe threads only",
     "Only the tapered pipe threads get sealant: an anaerobic paste with PTFE, or PTFE tape, leaving the first "
     "thread bare so nothing gets into the gas. Tube fittings and cylinder nuts seal on their own metal and get "
     "none.",
     lst("Sealant", [
         ("Pipe threads (NPT)", "paste with PTFE, or tape", "source"),
         ("First thread", "left bare", "estimate"),
         ("Tube compression fittings", "none", "estimate"),
         ("CGA cylinder nuts", "none", "estimate"),
         ("NPT make-up", "wrench tight, 2-3 turns past finger tight", "estimate"),
     ]), [("Paste", "Swagelok SWAK, 6 cm³ tube", "source"), ("Or tape", "1/2 in. × 288 in. roll", "source")],
     min_s=5, src=(P473G + " G3b sealant line",))

beat(S, "The gas panel",
     "The gas panel is a quarter inch aluminum plate on two angle feet, screwed into the maple bench. The valve "
     "brackets and the two oxygen monitors' boxes bolt to its face.",
     clip(5, 484.8, 506.2, 2.0),
     [("Plate", "1/4 in. 6061, 380 × 460 mm", "source"), ("Feet", "2 × 2 × 1/4 in. angle", "source"),
      ("Screws", "10 × M5×12, 8 × M4×8, 4 × M4×10", "source"), ("To the bench", "4 × #10 × 3/4 in. wood screws", "source"),
      ("Drawing", "no hole table or drawing", "gap")],
     gap="No drawing yet: the gas panel plate and its brackets",
     src=(P473G + " G10 lines",))

beat(S, "Four valves on the panel",
     "Four normally closed 24 volt valves sit on the panel. The main valve carries the process flow. The "
     "low-flow valve, set by a needle valve, keeps a trickle going. The vent valve lets air in after a build, "
     "once the plate is below 60 degrees. The trace cell valve opens only below 1.5 percent oxygen.",
     table("Panel valves (io-list G-01..G-04)", ["Valve", "Job", "Flow / when"], [
         ["G-01 main", "process argon", "about 27 L/min (Ø40)"],
         ["G-02 low flow", "trickle, after the needle valve", "about 5 L/min"],
         ["G-03 vent", "air in, breather on its inlet", "about 10 L/min, plate < 60 °C"],
         ["G-04 trace cell", "sample to the analyzer", "only below 1.5 % O2"],
     ], ["source"] * 4),
     [("Main valve", "Cv 0.58, max 55 psi", "source"), ("Others", "3 × 24 V DC, 1/4 NPT", "source"),
      ("Fittings", "3/8 in. tube × 1/4 NPT male, union tees", "source"),
      ("Main valve coil power", "not published", "gap")],
     min_s=7, src=(IO + " G-01..G-04", P473G + " G3b, G7", FTPY + " SOLENOID_CV"))

beat(S, "Valves, tees and connectors onto the panel",
     "Seal the male connectors into the valve ports on the bench, mount the valves on their brackets, then join "
     "the main and low-flow branches with union tees, and the vent valve after them.",
     clip(5, 506.2, 572.6, 3.0),
     [("Order", "NPT on the bench; tube nuts in place"), ("Tees", "3/8 in. union tees", "source"),
      ("Brackets", "M4×8 into the plate's taps", "source")],
     src=(P473G + " G7, G10", PID))

beat(S, "Tube, and how tight it bends",
     "Cut each tube square with a tube cutter, deburr it inside and out, and bend it on a bender of the right "
     "radius. The stainless must be soft enough for compression fittings: check that when it arrives.",
     table("Tube (PR 473; bend radii gv_model.py)", ["Tube", "Wall", "Bend radius", "Used for"], [
         ["1/4 in. 316", "0.035 in.", "14.2 mm", "feed into the nozzle"],
         ["3/8 in. 304", "0.035 in.", "23.9 mm", "panel, feed line, collector stubs"],
         ["1/2 in. 304", "0.035 in.", "38.1 mm", "exhaust lines"],
         ["3/4 in. 304", "0.065 in.", "55.9 mm", "exhaust tee stub"],
         ["1/4 in. PTFE", "0.047 in.", "-", "trace sample line"],
     ], ["model"] * 4 + ["source"]),
     [("Check on arrival", "seamless or welded-drawn, HRB 80 max", "source"),
      ("Tool", "tube cutter, deburrer, benders")],
     min_s=7, src=(P473G + " tube lines", GVM + " BEND_R"))

beat(S, "Making up a tube fitting",
     "Every tube fitting is made the same way. Push the tube to the shoulder, run the nut finger tight, mark it, "
     "then hold the body and turn the nut one and a quarter turns. A gap gauge confirms it. That rule is "
     "Swagelok's; check Brennan's own instructions for the Brennan fittings.",
     lst("Two-ferrule make-up", [
         ("1  Tube fully in, to the shoulder", ""),
         ("2  Nut finger tight", ""),
         ("3  Mark the nut at six o'clock", ""),
         ("4  Hold the body; turn the nut", "1-1/4 turns", "source"),
         ("5  Gap gauge must not enter", "", "estimate"),
         ("Brennan fittings", "check their own instruction", "gap"),
     ]), [("Rule", "Swagelok tube fitter's manual"), ("Tool", "two open-end wrenches, gap gauge")],
     min_s=6, src=(PROC + " torques", "Swagelok MS-13-151"))

beat(S, "Feed line through the left wall",
     "The feed line runs in 3/8 inch tube from the panel to a bulkhead union in the box's left wall. Inside, a "
     "reducer steps down to the quarter inch feed tube for the nozzle.",
     clip(5, 577.2, 580.5, 1.0),
     [("Bulkhead", "3/8 in. union + locknut", "source"), ("Inside", "1/4 × 3/8 in. reducer stub", "source"),
      ("Feed tube", "1/4 in. 316", "source"), ("Check", "locknut tight, body hex held")],
     src=(PID, P473G + " G3, G3b"))

beat(S, "Exhaust out of the box",
     "The exhaust leaves through two bulkhead unions, one in the right wall and one in the back wall. They join "
     "at a three-quarter inch union tee, which drops into the check valve.",
     image(IMG + "gas-vacuum/exploded-exhaust-ft-1.png", "the exhaust, exploded (gas-vacuum)"),
     [("Bulkheads", "2 × 1/2 in. union + locknut", "source"), ("Tee", "3/4 in. union tee", "source"),
      ("Reducer", "1/2 in. compression × 3/4 in. stub", "source"),
      ("Into check valve", "3/4 in. tube × 3/4 NPT male", "source")],
     src=(PID, P473G + " G3b"))

beat(S, "Bulkhead union 1: start on the bench",
     "Order matters here. Bulkhead union 1's inside nut is made up on the bench, on the right exhaust line's half "
     "inch tube. The union then goes in from inside the box with the bed out. Only its locknut, with the body "
     "hex held by a stubby wrench, and the outer nut are turned in place.",
     clip(5, 616.2, 653.2, 3.0),
     [("Where", "right wall"), ("On the bench", "inside nut on the 1/2 in. line", "source"),
      ("In place", "locknut + 1/2 in. nut", "source"), ("Tool", "stubby wrench on the body hex"),
      ("Then", "the exhaust tee, before any cable")],
     src=(GVR + " Assembly order",))

beat(S, "The exhaust tee before any cable",
     "The exhaust tee and its stubs are made up before any cable is routed past them. Afterwards there's no room "
     "to swing a wrench.",
     image(A + "exhaust-ft1.jpg", "the exhaust after FT-1's changes (gas-vacuum)"),
     [("Rule", "before cables (BEFORE_CABLES)", "source"), ("Tee", "3/4 in. union tee", "source")],
     src=(GVR + " Assembly order",))

beat(S, "Bulkhead union 2: a crowfoot at 90°",
     "Bulkhead union 2 in the back wall is tight to reach. Its nut takes a 7/8 inch crowfoot on a 3/8 inch drive "
     "ratchet, no extension, handle at 90 degrees. That's a what-if from the model, so try the tool before the "
     "box is closed. On the Ø40 bed its inside end is capped.",
     image(A + "box-ft1.jpg", "the box's gas fittings (gas-vacuum)"),
     [("Tool", "7/8 in. crowfoot, 3/8 in. drive", "source"), ("Handle", "at 90°, no extension", "source"),
      ("Status", "a what-if, not a measured fit", "estimate"), ("Ø40 bed", "cap on the inner end", "source")],
     src=(GVR + " Assembly order", P473G + " G3 cap"))

beat(S, "Check valve, nipple and HEPA",
     "Below the tee, a male connector threads into the check valve, which cracks at a tenth of a psi. A hex "
     "nipple joins it to the HEPA housing and its 99.97 percent element. Treat a used element as a fire hazard; "
     "changing it is chapter 8.",
     clip(5, 603.0, 615.4, 1.5),
     [("Check valve", "3/4 NPT, 0.1 psi crack, 1/8 NPT tap", "source"), ("Nipple", "3/4 × 1/2 NPT", "source"),
      ("Housing", "1/2 NPSC, 18 scfm", "source"), ("Element", "0.3 µm, 99.97 %", "source"),
      ("Before T3", "measure its drop at 86 L/min", "model")],
     src=(P473G + " G3b, G4", FTSUM, FTR + " §3.7"))

beat(S, "Where the exhaust goes",
     "After the HEPA, the exhaust oxygen monitor reads the gas, and the line has to reach the building's "
     "exhaust. That connection isn't drawn; it's set up with Facilities in chapter 5.",
     image(A + "panel-ft1.jpg", "the gas panel after FT-1 (gas-vacuum)"),
     [("Discharge", "to building exhaust"), ("Monitor", "exhaust O2, at the discharge")],
     gap="Open with Facilities: the exhaust into building exhaust (chapter 5)",
     src=(FTR + " §3.7", PID))

beat(S, "Box pressure, from the flow model",
     "The flow model puts the box at about 21 millibar while lasing at the T3 flow, close to the door seal's "
     "22. A relief as drawn would open too late, near 25. A low-crack check valve and a bigger HEPA housing "
     "bring it to about 11. If the exhaust blocks, pressure climbs 52 millibar a second, so the box needs a "
     "passive relief.",
     table("Box pressure (FLOW.md)", ["Case", "Box pressure"], [
         ["Lasing, clean HEPA", "+21.3 mbar"],
         ["Lasing, loaded HEPA", "+22.8 mbar"],
         ["Dwell", "+6.9 mbar"],
         ["Door seal; relief must open below", "+22; +20 mbar"],
         ["A relief as drawn opens at", "+24.8 mbar"],
         ["With a low-crack check valve", "+14.8 mbar"],
         ["… and a 3/4 NPT HEPA housing", "+11.0 mbar"],
         ["Exhaust blocked", "+52 mbar a second"],
     ], ["model"] * 8),
     [("Flow cap", "2.59 mm orifice → 100 std L/min", "model"), ("Relief (E6)", "not chosen", "gap")],
     gap="Not chosen: the box relief and the flow-cap orifice", min_s=9,
     src=(FLOW, FTSUM, PARTS + " E6"))

beat(S, "The trace oxygen sample line",
     "A quarter inch PTFE line runs from the tap on the check valve, through the trace cell valve, to the trace "
     "analyzer. The analyzer wants 0.1 to 1.5 psi at its inlet. The box gives about 15 millibar while lasing and "
     "7 while dwelling, which is marginal, so a sample pump may be needed.",
     clip(5, 653.2, 687.5, 3.0),
     [("Line", "1/4 in. PTFE", "source"), ("Analyzer", "0-10,000 ppm, 0.5-1.0 L/min", "source"),
      ("Tap pressure", "+14.9 lasing, +6.9 dwell (mbar)", "model"), ("Pump", "only if needed", "estimate"),
      ("Tap side", "unknown: measure on arrival", "gap")],
     src=(IO + " G-05", FLOW, PARTS + " G8"))

beat(S, "Oxygen instruments: power and signal",
     "Each oxygen instrument takes 24 volts and returns a 4 to 20 milliamp signal to the analog board; the trace "
     "analyzer's loop passes a 250 ohm resistor. The room monitor's alarm relay also holds K4. None of these "
     "cables is in the cable list yet.",
     table("O2 instruments (io-list G-05..G-07)", ["Instrument", "Power", "Signal"], [
         ["Trace analyzer", "18-32 V DC, terminals 29/30", "4-20 mA, 12/13 → 250 Ω → ch0"],
         ["Exhaust O2 monitor", "12-32 V DC, 3 W", "4-20 mA = 0-25 % → ch1"],
         ["Room O2 monitor", "12-32 V DC", "4-20 mA → ch2; alarm → K4"],
     ], ["source"] * 3),
     [("Exhaust monitor", "needs a flow cap or hood: not chosen", "gap"),
      ("Room monitor height", "~5 ft drawn; chart 12-18 in.", "gap"), ("Bump gas", "17.0 % O2 kit", "source")],
     gap="Not in the cable list: the O2 instruments' power and signal", min_s=7,
     src=(IO + " G-05, G-06, G-07", PARTS + " G6, S23"))

beat(S, "Valve coils",
     "Each valve coil is wired from its Pi relay, and the main and low-flow valves also pass through K4. The "
     "cable list has no valve cables yet, and the main valve's coil power isn't published.",
     image(A + "gas-ladder.png"),
     [("Coils", "24 V DC, normally closed", "source"), ("Main valve coil", "power not published", "gap"),
      ("Similar coil", "about 10.6 W", "estimate"), ("Cables", "not in the cable list", "gap")],
     gap="Not in the cable list: the four valve cables",
     src=(IO + " G-01..G-04", CTRL + " §9", P473C))

purge = rows_of(PURGE)
beat(S, "The purge, by the numbers",
     "Purging at 20 liters a minute through a diffuser low on one wall, out a vent at the top of the door, the "
     "flow model reaches 1000 parts per million in about 3 minutes and 100 in about 5. Perfect mixing, the slow "
     "end, takes 6 and 9. Through the nozzle alone it would take over half an hour.",
     table("Purge at 20 L/min (out/purge.csv)", ["Target", "Volume changes", "Expected (purge CFD)",
                                                 "Perfect mixing", "Argon"],
           [[f"{r['target_ppm']} ppm", r["volume_changes"], f"{r['real_min_low']} min",
             f"{r['real_min_high']} min", f"{r['argon_L_low']}-{r['argon_L_high']} L"]
            for r in purge], ["model"] * len(purge)),
     [("Box gas", "about 23.5 L", "source"), ("CFD: nozzle alone", "33-50 min to 1000 ppm", "model"),
      ("CFD: diffuser + vent", "3.1 min (R3.3; v1 2.6)", "model"), ("Diffuser, vent", "G9: part not chosen", "gap")],
     gap="Not chosen: the purge diffuser's and the door-top vent's parts (G9)", min_s=7,
     src=(PURGE, FTR + " §3.4", PARTS + " G9"))

beat(S, "The purge sequence",
     "In operation, argon runs at about 27 liters a minute on the Ø40 bed. The trace cell valve opens below 1.5 "
     "percent oxygen, heaters are allowed below 1 percent, and the purge is done below 1000 parts per million "
     "after a 90 second settle. Chapter 7 runs it.",
     lst("Sequence (control README §1.1)", [
         ("Argon on", "about 27 L/min (Ø40)", "source"),
         ("Trace valve opens", "below 1.5 % O2", "source"),
         ("Heaters allowed", "below 1 % O2", "source"),
         ("Purge done", "below 1000 ppm, after 90 s settle", "source"),
         ("End of build: vent until", "≥ 19.5 % O2 and plate < 60 °C", "source"),
         ("Room O2 low", "K4 cuts the argon", "source"),
     ]), min_s=6, src=(CTRL + " §1.1",))

beat(S, "Leak checks, joint by joint",
     "Leak check each group as it's finished. Pressurize the supply side to the regulator's setting with the "
     "panel valves shut, and wet every joint with leak detector. The box itself only sees millibars, so its test "
     "is the exhaust oxygen reading. A box pressure decay test isn't written yet.",
     lst("Leak checks", [
         ("Supply side, panel valves shut", "regulator's setting", "estimate"),
         ("Leak detector on every joint", "no bubbles in 1 min", "estimate"),
         ("Gauge with the cylinder valve shut", "steady for 10 min", "estimate"),
         ("Box at flow: exhaust O2 from leaks alone", "2-6 ppm at 27 L/min", "model"),
         ("Box pressure-decay test", "not written", "gap"),
     ]), [("Tool", "leak detector", "source")],
     gap="Not written yet: the box pressure-decay test", min_s=6,
     src=(FTR + " §3.4", PROC + " FT-0-285"))

beat(S, "FT-0 hold point",
     "FT-0 ends at a hold point: gas leak check, oxygen monitors calibrated, the heater cutout proven, and a "
     "powder-free hot test. EHS approves the exhaust and the powder handling before the first tracks. Chapter 6 "
     "runs it.",
     clip(5, 757.6, 763.6, 1.0),
     [("Hold point", "FT-0-285", "source"), ("Tools", "leak detector, O2 calibration gas"),
      ("Who", "EHS approves the exhaust")],
     src=(PROC + " FT-0-285",))

# ================================================================================================ FT-1
S = "FT-1 · what changes"
title("FT-1 · what changes", "Heater supply, second zone, two cylinders, the big flowmeter, the T3 lines, motion and "
      "powder wiring, sensors", "FT-1 adds the piston, the recoater and the T3 bed, so it needs more heat and "
      "more gas.", S)

beat(S, "Out: FT-0's heater supply and gas inlet",
     "First, FT-0's heater supply and its shelf come out, and so do the flowmeter regulator and its panel "
     "adapter.",
     clip(6, 62.5, 101.1, 3.0),
     [("Removed", "350 W heater supply + shelf", "source"), ("Removed", "flowmeter-regulator + adapter")],
     src=(P473E + " H2", P473G + " G1, G10d"))

beat(S, "In: the 600 watt heater supply",
     "The new heater supply gives 27 amps at 24 volts with power factor correction, held by four M4 screws from "
     "behind the panel. On the T3 bed it carries 16.7 amps. A second solid state relay and a second controller "
     "add the well block zone.",
     clip(6, 290.3, 297.8, 1.0),
     [("Supply", "HRP-600-24: 24 V 27 A", "source"), ("Load, T3", "16.67 of 27 A", "model"),
      ("Loss", "70.6 W", "model"), ("Screws", "4 × M4×6 from behind", "source"),
      ("Side holes' depth", "check the maker's drawing", "gap"), ("Inrush", "35 A cold start", "source")],
     src=(ELMD, P473E + " H2b", CTRL + " §3"))

beat(S, "Mains current at FT-1",
     "With the bigger supply, the cabinet model says FT-1 peaks at 14 amps during warm-up and holds about 11, "
     "inside a 15 amp outlet's limits. The control budget, which adds up rated inputs, asks for a 20 amp circuit "
     "instead. Chapter 5 settles it with Facilities.",
     table("FT-1 on 120 V", ["What", "Current"], [
         ["Cabinet model: warm-up peak, 115 V AC", "14.0 A"],
         ["Cabinet model: held", "10.8 A"],
         ["Control budget: typical (558 W)", "about 4.9 A"],
         ["Control budget: peak", "15.2 A"],
         ["Control budget: rated inputs summed", "24.6 A"],
     ], ["model", "model", "estimate", "estimate", "source"]),
     [("Laser", "own 208/240 V circuit, 10 A label", "source"),
      ("Not computed", "inrush, earth leakage, fault current", "gap")],
     gap="Open with Facilities: a 15 A outlet or a 20 A circuit (chapter 5)", min_s=7,
     src=(ELMD + " mains", PB, CTRL + " §3"))

beat(S, "Two cylinders on a header",
     "A T3 build uses about 15 cubic meters of argon, more than one cylinder, so FT-1 adds a second cylinder and "
     "a two cylinder header. Each cylinder joins it by a 24 inch braided pigtail with a check valve. A union "
     "bushing, a coupling and a station valve take the regulator.",
     clip(6, 343.6, 368.0, 2.0),
     [("Argon a T3 build", "14.9-15.3 std m³, ~1.6 cylinders", "source"), ("Header", "1/2 in. brass, left-hand", "source"),
      ("Pigtails", "2 × 24 in., check valve each", "source"),
      ("Coupling", "must be rated 3000 psig: not chosen", "gap"),
      ("Stack lengths", "not published", "gap"), ("Sealant", "paste on the NPT joints", "source")],
     src=(PARTS + " G2b", P473G + " G2b lines"))

beat(S, "The regulator and its setting",
     "The regulator delivers up to 145 psi. The flow model sets it to 30 psi, and the cylinders are changed over "
     "at 200 psi. Its capacity isn't published, so check it holds pressure at the full T3 flow.",
     image(A + "supply-ft1.jpg", "FT-1's argon supply (gas-vacuum)"),
     [("Regulator", "0-145 psig, CGA 580", "source"), ("Set to", "30 psig", "estimate"),
      ("Change cylinders at", "200 psig", "estimate"), ("Capacity, Cv", "not published", "gap"),
      ("Check", "pressure holds at 86 L/min")],
     src=(FTPY + " REG_PSIG, REG_CHANGEOVER_PSIG", P473G + " G1b", FTSUM))

beat(S, "Hose and the flowmeter's inlet",
     "A twelve and a half foot welding hose runs from the regulator to the panel. The flowmeter's inlet bushing "
     "and hose adapter are sealed and made up on the bench, before the meter goes on the panel.",
     clip(6, 300.1, 339.2, 3.0),
     [("Hose", "1/4 in. ID, 12.5 ft, 9/16-18 nuts", "source"),
      ("Inlet", "1/2 × 3/8 NPT bushing + CGA 022 adapter", "source"),
      ("Order", "made up on the bench", "source"), ("Meter's screws", "thread and pattern not in the repo", "gap")],
     src=(P473G + " G10c, G1b", GVR + " Assembly order"))

rmc = [("86 L/min (T3 process)", "184 SCFH"), ("20 L/min (purge)", "45 SCFH"), ("flow cap", "244 SCFH")]
beat(S, "Reading the flowmeter in Provo",
     "The flowmeter is scaled for air at sea level, so with argon in Provo it reads high. 86 liters a minute in "
     "the box, the T3 process flow, shows as 184 on the scale; the 20 liter purge shows as 45.",
     table("Flowmeter scale (out/summary.md)", ["Flow in the box", "Meter reads"], [list(r) for r in rmc]
           + [["accuracy", "±3.7 L/min"]], ["model"] * 4),
     [("Meter", "40-400 SCFH air, ±2 % FS", "source"), ("86 L/min", "= 72.5 std L/min (154 SCFH)", "model"),
      ("Air pressure, Provo", "85.6 kPa", "source")],
     min_s=6, src=(FTSUM, FTPY))

beat(S, "Move the main valve ahead of the meter",
     "The model found a plumbing fix. As drawn, the main valve sits after the flowmeter, so the meter runs "
     "pressurized and reads about 10 percent off. Move the main valve between the regulator and the meter. The "
     "needle valve on the main line isn't drawn on the panel either.",
     lst("Main valve placement (FLOW.md)", [
         ("As drawn: main valve after the meter", "drops 189 mbar", "model"),
         ("Meter's outlet then sits at", "+282 mbar", "model"),
         ("Meter reads off by", "about 10 %", "model"),
         ("Ahead of the meter, the valve drops", "0.67 psi: harmless", "model"),
         ("Needle valve on the main line", "not drawn", "gap"),
     ]), gap="Open: re-plumb the main valve between the regulator and the flowmeter", min_s=6,
     src=(FLOW, FTSUM))

beat(S, "T3: nozzle and collector lines",
     "The T3 bed's slot nozzle takes the feed, and its collector has two 3/8 inch ports. Each port gets a "
     "reducing union to half inch tube: one line to the right bulkhead, one to the back bulkhead, which was "
     "capped on the Ø40 bed.",
     clip(7, 231.4, 243.2, 1.5),
     [("Collector ports", "2 × 3/8 in.", "source"), ("Reducing unions", "2 × 1/2 × 3/8 in.", "source"),
      ("Flow split", "53/47: 45.9 and 40.1 L/min", "model"), ("Each line drops", "4.8 mbar", "model"),
      ("Process flow", "86 L/min", "source")],
     src=(P473G + " G3b", FLOW, FTPY + " T3_LPM"))

beat(S, "T3 bed's pigtail onto its plug",
     "The T3 bed's heater and thermocouple pigtail lands on its 10-way plug on the rod-end block. Check each "
     "heater pair and the thermocouple through the plug before the bed goes in.",
     clip(7, 243.2, 246.3, 1.0),
     [("Plug", "10-way, 5.08 mm", "source"), ("Pigtail", "8 heater + 2 TC wires", "source"),
      ("Pass if", "each heater about 11.5 Ω", "source"), ("Check", "thermocouple reads room temperature")],
     src=(P473E + " H2b plug", IO + " T-01"))

beat(S, "Motion and powder wiring",
     "Then the motion and powder wiring: the stage supply's 48 volt and mains cords, the USB adapter for the "
     "stages, the acoustic sensor's cable, the box fan, the hopper vibrator, and the recoater's M8 cordset, cut "
     "to length with a field-wired plug at the far end.",
     clip(6, 374.0, 414.8, 3.0),
     [("Stage supply", "48 V 3.75 A", "source"), ("Stages", "chained, 115,200 baud over USB", "source"),
      ("Fan", "24 V, 7.4 W; 2 × 0.5 mm²", "source"), ("Vibrator", "12 V, ≤ 0.45 A", "source"),
      ("Recoater cordset", "M8, 4-pole, 5 m cut to ~0.8 m", "source")],
     src=(P473C + " zaber48, fan", P473E + " C5, M1e", IO + " M-01..M-03, G-09", PARTS + " E7"))

beat(S, "FT-1 hold point",
     "FT-1's hold point is a powder-free motion check of both stages, then a dry run of the dose and stroke, "
     "watching that no cable snags through the travel. Chapter 6 runs it.",
     clip(6, 426.8, 432.8, 1.0),
     [("Hold point", "FT-1-136", "source"), ("Tool", "Zaber Launcher"), ("Watch", "cable travel, shield on")],
     src=(PROC + " FT-1-136",))

# ------------------------------------------------------------------------------------------------ monitoring
S = "FT-1 · sensors"
beat(S, "Monitoring: kept for FT-1, and left out",
     "FT-1 keeps the camera, two raking lights, a coaxial photodiode, an acoustic sensor, the thermocouples and "
     "an eight channel oscilloscope. The recirculating gas loop, the closed-loop box and the lit door sign are "
     "options left out.",
     table("Monitoring (parts.csv)", ["Item", "FT-1"], [
         ["Camera, 8 mm lens for T3", "kept"],
         ["Raking LED bars × 2", "kept"],
         ["Coaxial photodiode", "kept"],
         ["Acoustic emission sensor", "kept"],
         ["Thermocouples", "kept"],
         ["8-channel oscilloscope + USB", "kept"],
         ["Closed-loop box", "left out (qty 0)"],
         ["Lit door sign", "left out (qty 0)"],
         ["Gas recirculation loop", "left out (qty 0)"],
     ], ["source"] * 9), min_s=8,
     src=(PARTS + " MON1..MON10, S7, S8, G11"))

beat(S, "Oscilloscope channels",
     "The oscilloscope records six signals on one clock: the photodiode, the acoustic sensor, the scan card's "
     "laser-on gate, the layer marker, the laser's power monitor and the scan card's busy line.",
     table("PicoScope 4824A (io-list P-09)", ["Channel", "Signal"], [
         ["A", "photodiode (BNC; ±12 V supply)"],
         ["B", "acoustic sensor (28 V phantom)"],
         ["C", "scan card's LASERON"],
         ["D", "layer marker"],
         ["E", "laser power monitor"],
         ["F", "scan card BUSY"],
     ], ["source"] * 6),
     [("Scope", "8 channels, USB to the PC", "source"), ("Capture code", "not written", "gap")],
     gap="Not in the cable list: the scope's six signal cables", min_s=6,
     src=(IO + " P-07, P-08, P-09, R-02, R-03, R-05, L-06", CTRL + " §11"))

beat(S, "Camera and raking lights",
     "The camera's ribbon goes to the Pi's camera port. It has no external trigger, so frames are timed in "
     "software. The raking lights run at 24 volts from the Pi's light relay, on only while the camera captures. "
     "The capture code isn't written yet.",
     lst("Camera and lights", [
         ("Camera", "Pi camera port (CSI, CAM0)", "source"),
         ("Lens", "8 mm for T3", "source"),
         ("Trigger", "none: software timing", "source"),
         ("LED bars", "24 V, 18.4 W each, Pi pin 4", "source"),
         ("Ribbon route and length", "not set", "gap"),
         ("Capture code", "not written", "gap"),
     ]), gap="Not written yet: the camera capture code", min_s=6,
     src=(IO + " P-05, P-06", CTRL + " §4, §11", PARTS + " MON1b"))

# ------------------------------------------------------------------------------------------------ audit
S = "Before power"
beat(S, "Signals with no cable yet (1 of 2)",
     "Here's the audit. These signals are in the pin map, but the cable list has no cable for them yet: the "
     "valve coils, the oxygen instruments and the room alarm, the lid, beam tube and temperature switches, the "
     "laser's status and serial lines, and K3's stop line.",
     table("In the pin map, not in the cable list", ["Signal", "From → to"], [
         ["Valve coils × 4", "cabinet → gas panel"],
         ["O2 instruments × 3: 24 V and 4-20 mA", "cabinet → panel, room"],
         ["Room monitor's alarm relay", "monitor → K4's coil"],
         ["Lid switch: 2 NC + 1 NO", "box front → cabinet"],
         ["Beam-tube switch: 2 NC", "beam tube → cabinet"],
         ["Temperature switches × 4", "tube, ring → cabinet"],
         ["Laser status, remote key, START", "laser → cabinet"],
         ["Laser serial line", "laser → PC (USB adapter)"],
         ["K3 → the scan card's stop line", "cabinet → PC"],
     ], ["gap"] * 9, full=True),
     gap="Not in the cable list yet: routes, lengths, glands", min_s=10,
     src=(IO, P473C))

beat(S, "Signals with no cable yet (2 of 2)",
     "And these: the scope's signals and the photodiode's supply, the camera ribbon, the light bars, the "
     "vibrator, the water flow switch, two thermocouples, and the controllers' serial bus to the door. Each needs "
     "a route, a length and a gland before ordering.",
     table("In the pin map, not in the cable list", ["Signal", "From → to"], [
         ["Scope signals × 6", "sensors, scan card, laser → scope"],
         ["Photodiode's ±12 V supply", "supply → photodiode"],
         ["Camera ribbon", "camera → Pi"],
         ["Raking LED bars × 2", "Pi relay → LEDs"],
         ["Hopper vibrator, 12 V", "cabinet → hopper"],
         ["Water flow switch (part not chosen)", "head's return → cabinet"],
         ["Box-air and stage-body thermocouples", "box → thermocouple board"],
         ["Controllers' serial bus", "door → USB adapter"],
     ], ["gap"] * 8, full=True),
     gap="Not in the cable list yet: routes, lengths, glands", min_s=9,
     src=(IO, P473C))

pb = [r for r in rows_of(PB) if r["circuit"].strip()]
pb_rows, pb_tags = [], []
for r in pb:
    c = r["circuit"].split(":")[0].strip()
    name = r["load"][:34]
    pb_rows.append([c, name, f"{r['typical_W']} W", f"{r['max_W']} W", f"{r['max_A_at_supply']} A"])
    pb_tags.append("estimate")
beat(S, "The power budget",
     "Here's the power budget. The laser has its own 208 to 240 volt circuit. The cabinet and the PC draw about "
     "560 watts typical on 120 volts. A chiller would need its own circuit too, if Facilities refuses the "
     "building water.",
     table("Power budget (control/power-budget.csv)", ["Circuit", "Load", "Typical", "Max", "Amps"],
           pb_rows[:10], pb_tags[:10], full=True), min_s=10, src=(PB,))

beat(S, "Before anything is powered",
     "So before anything is powered, these checks pass: earth bonds, insulation and polarity; the 15 volt "
     "supplies set with the head unplugged; the chain opening with each device; the heaters and the limit; the "
     "gas supply leak tight; and every valve closed with its relay off.",
     lst("Checks before power (chapter 6 runs them)", [
         ("Protective earth, every bond", "≤ 0.1 Ω", "estimate"),
         ("Insulation, L + N to PE", "≥ 1 MΩ at 500 V", "estimate"),
         ("Polarity at every supply", "L and N not swapped", "estimate"),
         ("±15 V set, head unplugged", "15.3 V each", "model"),
         ("Head plug read live; bench supply first", "0.5 A limit", "source"),
         ("Chain opens with each device, emission inhibited", "S2-102", "source"),
         ("Heaters; limit drops on TC break", "about 11.5 Ω each", "source"),
         ("Gas supply side leak-tight", "no bubbles", "estimate"),
         ("Every valve closed with its relay off", "normally closed", "source"),
     ], full=True), min_s=10, src=(CTRL + " §5, §8", PROC, IO))

title("Next: chapter 5", "Installation in CB 154: the bench, the cylinder stand's anchors, chilled water, the circuits, "
      "the exhaust connection",
      "That's every cable and every gas line. Chapter 5 installs FT-1 in CB 154: the bench, the cylinder stand's "
      "anchors, chilled water, the circuits, and the exhaust connection. Chapter 6 then proves the interlocks and "
      "powers it up.", "Next")


# ================================================================================================ write
def main():
    story = {"chapter": 4, "title": "Wiring and gas", "beats": BEATS}
    (HERE / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    with open(HERE / "beat-sources.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["beat", "heading", "sources"])
        for b, (bid, s) in zip(BEATS, SRC):
            w.writerow([bid, b["heading"], s])
    words = sum(len(b["say"].split()) for b in BEATS)
    print(f"{len(BEATS)} beats, {words} words")


if __name__ == "__main__":
    main()
