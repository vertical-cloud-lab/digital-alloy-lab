"""Route the fast-track machine's made pieces onto the shop listed in issue 455 (2026-12-15).

Issue 455 lists the machines the build can use: a Haas ST-25Y mill-turn, a Haas DM-1, a Haas VF-4 with a 4th axis,
ShopSabre IS-M 408 and Pro 404 routers, a Langmuir Systems Titan 25T CNC press brake, a plasma table, an Epilog CO2
laser, and the printers (Bambu Lab H2D, A1 and A1 mini; Prusa MK3S, MK4S and XL 5-tool; Formlabs Form 4 with Grey V5,
Clear V5 and Tough 2000). This script gives each of the 79 made pieces in ../fab/parts.py a route on those machines,
checks every step against the machine's envelope and materials (machines.csv), and moves the fab model's hours
(../fab/out/hours.csv) onto the machines, so the shop can see each machine's queue by state.

Inputs (read only):
  ../fab/out/pieces.json        the pieces: material, bbox, setups, lathe and hand steps, tolerances
  ../fab/out/hours.csv          the fab model's hours per piece (CAM, setups, run, hand, deburr; low / expected / high)
  ../printed/out/slice.csv      printer hours for the four printed pieces
  ../../pareto/byu-built/make_buy.csv   the BYU-built study's make, buy or outsource call per piece (issue 435)
  machines.csv                  the issue-455 machines: envelopes and materials, with sources
Outputs:
  out/routes.csv, out/routes.md   one row per piece: route, gate, fallback, change from the BYU-built call, hours
  out/load.csv, out/load.md       hours per machine and state (expected, with low and high)
  out/checks.md                   every step's envelope and material check

How hours move: a piece's mill setups and programmed cutting go to the mill (or the ST-25Y) its route names, its lathe
setups and lathe minutes to the ST-25Y, and each hand step to the bench or to the machine it names (a sine-plate or
slitting step is mill work). CAM and deburring are counted apart: CAM is at a desk, deburring at the bench. Where a
piece moves from the mill to the ST-25Y, its hours move unchanged: no lathe program is written yet, so the fab model's
mill estimate stands in. Printed pieces take the printer hours from ../printed/out/slice.csv and 0.375 h of hand work
each (the printed study's ~1.5 h for its four). The PEEK plates on the router are an estimate (0.5 h set-up, 0.1 h of
cutting, 0.25 h of CAM from the flat outline). Low and high scale each piece's split by its own low/expected and
high/expected ratio.

    python3 desktop-lpbf/fast-track/shop/route.py      (standard library only)
"""
from __future__ import annotations

import csv
import json
import pathlib
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
STATES = ["S1", "S2", "FT-0", "FT-1", "FT-1T3", "FT-1V"]

# ---------------------------------------------------------------------------------------------------------------
# Routes. ops: (machine id, what it does). Machine ids are machines.csv's; "saw", "hand", "SendCutSend",
# "PF wire EDM", "anodize" and "buy" are steps off the issue's list (machines.csv says which are assumed).
# src: "here" (made on the list's machines), "here + out" (a step goes out), "out" (bought cut), "buy".
# gate: the measurement that has to pass before the piece is used; fallback: what to do if it fails, or if the
# machine is busy. BYU-built's own call is read from make_buy.csv.
# ---------------------------------------------------------------------------------------------------------------
GATE_SEAT = "seat: flatness by indicator sweep on the machine, Ra against the comparator plate (tooling-bom K11)"
R: dict[str, dict] = {}


def route(pid, ops, src="here", gate="", fallback="", why=""):
    R[pid] = dict(ops=ops, src=src, gate=gate, fallback=fallback, why=why)


# ---- plates over 200 mm: the VF-4's long table ----
for pid in ("MK-01", "MK-01c", "MK-09a", "MK-09d", "MK-09f", "MK-15a"):
    route(pid, [("saw", "blank from plate (or buy it cut to size)"), ("VF-4", "the posted programs as they are"),
                ("hand", "taps, deburr")],
          fallback="the flat route (../flat/): OSH Cut cuts the outline and holes, BYU taps and counterbores",
          why="blank over 200 mm: two vises or a fixture plate on the VF-4's 52 in. table; the programs are written "
              "for a VF-4 class mill (../fab/tools.py)")
# MK-10c was redrawn Dec 31 (PR 680, shop/mk-10c/): its steps below point there. Its machine and hours are still the
# Dec 15 fab model's (the redraw's A and B are written for the DM-1), so the load and the break plan don't move.
route("MK-10c", [("saw", "6 in. of 1-3/4 x 5-1/2 in. flat bar (L034)"),
                 ("VF-4", "REDRAWN Dec 31: cut only from shop/mk-10c/. Setups A and B are written for the DM-1; C is "
                          "this machine's rotary: three M4 set screws at 120 deg. No switch holes")],
      fallback="setup C's three holes on the DM-1, the collar in a V-block (shop/mk-10c/README.md)",
      why="the lens bore (Blank A) and the spigot by interpolation; the rotary indexes the set screws")
route("MK-10d", [("saw", "blank from 1-3/4 in. plate"),
                 ("VF-4", "NOT REDRAWN: redraw it as MK-10c was on Dec 31 (shop/mk-10c/: three set screws at 120 deg, "
                          "no switch taps) before cutting. Dec 15: lens seat and spigot as programmed; the radial "
                          "set-screw and switch taps on the 4th axis instead of the on-its-side setup")],
      fallback="the drill-press version of the radial holes (../flat/README.md)",
      why="Ø121.2 x 34 lens seat by interpolation; the rotary does the radial taps in the same clamping")

# ---- tilted features: the VF-4's 4th axis or a sine plate on its table ----
route("MK-13", [("VF-4", "spot face 104 x 0.3 and the Ø53 bore (fly-cut or finish pass for Ra 0.4); the 24.8 deg "
                 "camera bore on a sine plate or tilting table (the 302 mm plate can't swing on a rotary table)")],
      gate="spot face: flatness 0.02, Ra 0.4 um (comparator K11)",
      fallback="outside, as the BYU-built study has it (Xometry quote in make_buy.csv)",
      why="the largest piece; its seal face and tilted bore need the big table")
route("MK-14", [("VF-4", "spot face 56 x 0.3 and the gland bore, as programmed")],
      gate="spot face: flatness 0.02, Ra 0.4 um (comparator K11)",
      fallback="outside, as the BYU-built study has it", why="302 mm plate")
route("MK-21c", [("VF-4", "the two light-port bores per plate on a sine plate or tilting table (15 and 30 deg)")],
      fallback="outside, as the BYU-built study has it", why="tilted bores in the cube's own plates")

# ---- turned pieces: the ST-25Y (live tools, Y axis) ----
for pid, what in (
        ("MK-04", "OD, faces, rope groove, rod socket turned; heater, thermocouple and set-screw holes and the lead "
                  "grooves with live tools (C and Y axes); second op faces to 24.00 in soft jaws"),
        ("MK-29c", "as MK-04, Ø24.8"),
        ("MK-05", "ten discs from 1-3/4 in. bar: turn, face, chamfer, part off; second op faces each to 6.00 in soft "
                  "jaws; then glass-bead the top face (a blast cabinet: not on the list)"),
        ("MK-29b", "as MK-05, Ø24.8"),
        ("MK-02f", "flanges, tube and Ø54 bore turned; its milled features with live tools")):
    route(pid, [("saw", "bar slug"), ("ST-25Y", what), ("hand", "deburr")],
          why="round, with turned fits: one chucking keeps OD, faces and holes true to each other")
for pid in ("MK-06a", "MK-06b", "MK-06c", "MK-06d"):
    route(pid, [("ST-25Y", "1/2 in. seamless 304 tube through a collet: face, lead-in chamfer, part off; the lead "
                           "notches (7 x 4.5) and set-screw dimple with a radial live tool on the Y axis; polish the "
                           "gland zone to Ra 0.4 with 320 then 600 grit while it turns"),
                ("hand", "pot the lead plug (vacuum epoxy, overnight)")],
          gate="OD at the gland zone 12.62-12.73 by micrometer (tooling-bom K2); Ra 0.4 by comparator",
          why="no cut-off saw: the tube feeds through the spindle; the notches no longer need a mill setup")
route("MK-29a", [("saw", "Ø2-1/2 in. bar slug"), ("ST-25Y", "turn Ø39.80 and the Ø60 flange, drill 22 and bore "
                  "Ø25.00 H7 in the same chucking; part off; face the flange in soft jaws")],
      gate="bore 25.000-25.021 (H7) at 3 depths and OD 39.775-39.800, both by gauge, before the discs are cut to it",
      fallback="outside, as the BYU-built study has it (Xometry)",
      why="OD and H7 bore concentric within 0.02 is a lathe job; BYU-built sent it out only because no BYU shop hones")
route("MK-07", [("saw", "Ø3-1/2 in. bar slug (the square's diagonal is 85 mm; or the 64 x 64 plate blank in a "
                        "4-jaw on a manual lathe)"),
                ("ST-25Y", "throat 12.95 and the two 17.17 x 3.62 rod grooves turned (internal grooving insert), top "
                           "face faced (circular lay for the face seal); the 60 x 60 outline and the bolt holes with "
                           "Y-axis live tools; part off")],
      gate="groove Ø and width by telescoping gauge and micrometer (K3, K2); face and groove Ra 0.4 / 0.8 against "
           "the comparator (K11)",
      fallback="outside, as the BYU-built study has it (JLCCNC)",
      why="Parker's gland depths and a turned, circular lay are what a lathe gives; the square outline is Y-axis work")
for pid, d in (("MK-02a", "Ø120 ring, Ø100.5 seat"), ("MK-02g", "Ø100 ring, Ø51.3 seat")):
    route(pid, [("saw", "slug of round 6061 bar (in place of the plate blank)"),
                ("ST-25Y", f"{d}: seat floor, seat bore and base face faced and bored in one chucking (circular "
                           "lay), the bolt holes with live tools; flip in soft jaws for the back face")],
          gate=GATE_SEAT, fallback="DM-1 with the posted programs and a finish pass; outside if the seat fails",
          why="a faced seat has the circular lay a face seal wants (MK-02g's drawing asks for it), and flatness "
              "0.01-0.02 is ordinary lathe facing")
for pid in ("MK-02b", "MK-02h"):
    route(pid, [("saw", "slug of round 6061 bar"), ("ST-25Y", "bore, spigot and the 0.70 recess turned in one "
                                                              "chucking; holes with live tools")],
          gate="recess depth 0.70 +0.05/0 by depth micrometer; spigot by micrometer",
          fallback="DM-1 with the posted programs",
          why="spigot and bore concentric within 0.05: turned in one chucking")
for pid, ang in (("MK-19b", "33.9 and 24.8 deg"), ("MK-21a", "15.0 and 30.0 deg")):
    route(pid, [("saw", "bar slug"), ("ST-25Y", "collar, boss, bore and seat turned; the SM1 thread (1.035-40) "
                                                "single-pointed inside; part off"),
                ("VF-4", f"the flange plane, outline, face groove and M3 holes at each piece's tilt ({ang}) by "
                         "indexing the 4th axis (in place of the sine plate)"),
                ("anodize", "black, outside; mask the face groove and the seat")],
          src="here + out", gate="seat flatness 0.02 and face Ra 0.4 (K11); the SM1 thread checked with a "
                                 "Thorlabs SM1 lens tube; the tilt by the rotary's index",
          fallback="outside, as the BYU-built study has it (Xometry)",
          why="the rotary's index replaces the sine plate's gauge blocks (tolerance +-0.25 deg)")
# MK-10a was redrawn Dec 31 (PR 680, shop/mk-10a/): its steps below point there, on the same machines. Its hours are
# still the Dec 15 fab model's, so the load and the break plan don't move.
route("MK-10a", [("saw", "4 x 0.250 in. tube (L043): two 112.9 blanks, the second to prove the seams"),
                 ("ST-25Y", "REDRAWN Dec 31: cut only from shop/mk-10a/. L1A faces the foot and bores the Ø92 x 3.5 "
                            "counterbore; L1B faces the top end to 110.7; L2 faces it to Blank B once row B4 is "
                            "measured. The OD and bore stay as bought. No holes until decision 4"),
                 ("VF-4", "R: both seams with a 2-1/2 x 1/32 in. slitting saw, the foot in the rotary's chuck at A0, "
                          "one seam from each side with no index; tabs hold the halves"),
                 ("hand", "saw the four tabs; epoxy two flat 0.5 mm strips over the seams, on the +x half")],
      why="the tube as bought; the lathe holds the ends square and the counterbore concentric, and both seams are cut "
          "in one chucking")
route("MK-10b", [("saw", "2-3/8 in. tube"),
                 ("ST-25Y", "NOT REDRAWN: redraw it as MK-10a was on Dec 31 (shop/mk-10a/: tabbed seams, no clamp "
                            "holes until decision 4) before cutting. Dec 15: face both ends, counterbore the foot "
                            "(full-wrap soft jaws on the thin wall); the toggle-clamp holes with a radial live tool "
                            "before slitting"),
                 ("VF-4", "slit both seams with a 0.8 mm slitting saw, the tube in its fixture on the 4th axis "
                          "(index 180 deg between seams)"),
                 ("hand", "deburr, bond the bare-aluminum light baffle (issue 451)")],
      why="the lathe holds the ends square and the counterbore concentric; the rotary indexes the second seam")
for pid in ("MK-03s", "MK-24s"):
    route(pid, [("ST-25Y", "Macor rod: carbide, slow, flood coolant; face, drill, part off (ask first: Macor's "
                           "slurry is abrasive)"), ("hand", "or by hand: diamond saw and drill press, as fab plans")],
          why="four small standoffs; the CNC lathe only if the shop allows ceramic on it")

# ---- the DM-1 (3 axes, 10,000 rpm): everything else that is milled ----
DM1 = {
    "MK-02c": "inner clamp ring", "MK-02d": "slide holder base (1.2 deep pocket)", "MK-02e": "slide holder cover",
    "MK-02i": "slide holder base (cube)", "MK-02j": "slide holder cover (cube)",
    "MK-08c": "cord clamp", "MK-08d": "hopper arm", "MK-08e": "carriage bracket", "MK-08f": "hopper arm (cube)",
    "MK-09c": "angle brackets from bought angle (sawn first)", "MK-09e": "gusset", "MK-09g": "gussets (2)",
    "MK-11a": "slot nozzle", "MK-11b": "exhaust collector", "MK-15b": "piston-stage riser",
    "MK-15c": "rod-end block, then the 1.5 slit with a slitting saw", "MK-16": "overflow cup",
    "MK-22a": "coaxial branch plate",
    "MK-25": "T3 heater plate, with the rope groove's keyseat cutter programmed at the machine",
    "MK-26": "T3 substrates (4)", "MK-27a": "T3 slot nozzle (30 x Ø1.5 holes: the DM-1's faster spindle)",
    "MK-27c": "T3 exhaust collector", "MK-28c": "T3 cord clamp", "MK-28d": "T3 hopper arm",
    "MK-28e": "T3 carriage bracket", "MK-29d": "hopper outlet inserts (2)", "MK-30": "T3 overflow cup",
}
for pid, what in DM1.items():
    route(pid, [("saw", "blank"), ("DM-1", what + ": the posted programs"), ("hand", "taps, deburr")],
          fallback="VF-4 (same programs and holders if both are 40-taper; check the DM-1's taper)",
          why="fits the DM-1's 20 x 16 x 15.5 in. travel; its 10,000 rpm, above the programs' 8,100, suits the small cutters")
# MK-22b, redrawn Dec 29 (shop/mk-22b): two DM-1 setups that its programmer writes in Mastercam from that folder's STEP
# and drawing (the posted O12221-O12223 are the old piece), then one cut across both walls of the sleeve on the bandsaw
route("MK-22b", [("saw", "blank"), ("DM-1", "collimator adapter: setups A and B, programmed in Mastercam from "
                 "shop/mk-22b"), ("saw", "one cut across both walls of the sleeve, to a stop at z 10"),
                 ("hand", "deburr the cut")],
      fallback="VF-4 (same programs and holders if both are 40-taper; check the DM-1's taper)",
      why="fits the DM-1's travel; shop/mk-22b/README.md has the setups, the tools and the two blanks")
R["MK-02e"]["why"] += "; design not settled: 26.6 mm tall in the model, programs for 10.9 (../fab/README.md, #363)"
R["MK-02j"]["why"] = R["MK-02e"]["why"]
route("MK-03", [("saw", "blank"), ("DM-1", "outline, top face, heater and thermocouple holes as programmed; the "
                "Ø40.000 H7 bore with a fine boring head (10 min in the fab model)")],
      gate="bore 40.000-40.025 at 3 depths by dial bore gauge (tooling-bom K1); Ra 0.8 against K11; "
           "the heater plate MK-04 slides through it",
      fallback="outside, as the BYU-built study has it (Xometry)",
      why="a square block (no 3-jaw chuck for it on the lathe); boring head on the mill as the fab plan has it")
route("MK-24", [("saw", "blank"), ("DM-1", "outline, top face, heater, thermocouple and screw holes as programmed"),
                ("PF wire EDM", "the 112.2 x 51.2 R5 bore and the 5 x 57 overflow slot (BYU's PF Manufacturing "
                                "Shop, as the BYU-built study has it)")],
      src="here + out", gate="the T3 plate slides through the bore; gauge blocks across it (fab plan)",
      fallback="an outside wire-EDM shop ($350-1,250, 6-16 working days, fab/README.md)",
      why="nothing on the list cuts a 40 mm deep R5 bore and a 5 mm slot beside a 1.9 mm wall")
route("MK-18b", [("saw", "or shear 1/8 in. 6061 sheet"), ("DM-1", "outline and 4 holes (a short program at the "
                  "machine)"), ("anodize", "black, outside"),
                 ("Epilog", "optional: engrave a cross-hair and scale through the anodize")],
      src="here + out", fallback="SendCutSend or OSH Cut, as fab and BYU-built have it",
      why="a flat plate; the router would do it only if the shop lets it cut aluminum")

# ---- plastic: the routers ----
for pid in ("MK-27b", "MK-27d"):
    route(pid, [("Pro 404", "2.0 mm PEEK sheet on the vacuum table: outline, slot and the M2 clearance holes with a "
                            "1/8 in. single-flute O-flute bit (IS-M 408 if the 404 is booked)"),
                ("hand", "bond to the body with RTV and its M2 screws")],
          fallback="DM-1 as fab programs it (sheet on a sacrificial plate)",
          why="PEEK is plastic, which the routers take; the Epilog would char it (fab/README.md)")

# ---- sheet metal: bought cut and bent; the Titan 25T and the plasma table for remakes ----
for pid in ("MK-08a", "MK-08b", "MK-28a", "MK-28b"):
    route(pid, [("SendCutSend", "laser-cut and bent 304 (0.031 in.), ordered on day 0 as fab plans"),
                ("hand", "rivet, RTV, set the 1.5 slit with a shim")],
          src="out", fallback="remake here: the flat pattern milled on the DM-1 from sheet screwed to a "
                              "sacrificial plate, bent on the Titan 25T (check its narrowest V die against 0.8 mm)",
          why="the 1.5 mm powder slit and the rivet holes want a fiber laser's edge; plasma's kerf and heat "
              "would warp 0.8 mm 304")
for pid in ("MK-12", "MK-12b", "MK-15d"):
    route(pid, [("SendCutSend", "laser-cut and bent, ordered on day 0 as fab plans")], src="out",
          fallback="here: blank on the plasma table (or sheared), holes and the slot on the DM-1, bends on the "
                   "Titan 25T",
          why="cheap and early from the vendor; the in-house route is for a change during commissioning")

# ---- printed (../printed/README.md: PC on the lab's H2D) ----
for pid, what in (("MK-18a", "guide-laser target stand"), ("MK-20a", "camera post foot"),
                  ("MK-17b", "FT-0 lead terminal bracket")):
    route(pid, [("H2D", f"{what}: PC, 0.4 mm nozzle (printed study's profile)")],
          why="the printed study's four: outside the box or used before the laser runs at power")
route("MK-20c", [("H2D", "three Scheimpflug wedges: PC, 0.2 mm nozzle, 0.1 mm layers")],
      why="the printed study's fine profile; PC rather than resin (Tough 2000's HDT is 59 C at 0.45 MPa)")

# ---- hand and bought ----
route("MK-27e", [("hand", "cut 3 strips of 100 mesh and 2 of 12 mesh, 119.5 x 5.0, along the weave; stack")],
      why="bought wire cloth; nothing on the list cuts it better than a shear or a knife")
route("MK-17", [("buy", "Ruland clamp collar")], src="buy")
route("MK-27f", [("buy", "Ø4 x 12 hardened dowel pin")], src="buy")

# machines whose time counts in the queue tables, and where each hours bucket goes
MILLS = ("DM-1", "VF-4")
QUEUE = ("ST-25Y", "VF-4", "DM-1", "Pro 404", "H2D", "hand", "CAM")


def load_csv(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def fnum(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def machines():
    m = {}
    for r in load_csv(HERE / "machines.csv"):
        m[r["id"]] = r
    return m


def fits(mach, piece, what=""):
    """(ok, text) for a piece on a machine, by envelope and material (engraving skips the cutting no-list)."""
    if mach is None:
        return True, "off the list"
    b = piece["bbox"]
    dims = sorted([b[1] - b[0], b[3] - b[2], b[5] - b[4]], reverse=True)
    mat = piece["material"].lower()
    kind = mach["kind"]
    no = [w.strip() for w in mach["materials_no"].split(";") if w.strip()]
    ok_mat = not any(w in mat for w in no) or (kind == "laser" and "engrave" in what.lower())
    if kind == "mill":
        env = sorted([fnum(mach["x_mm"]), fnum(mach["y_mm"])], reverse=True)
        ok = dims[0] <= env[0] and dims[1] <= env[1] and dims[2] <= fnum(mach["z_mm"]) - 200.0
        txt = f"{dims[0]:.0f} x {dims[1]:.0f} x {dims[2]:.0f} in {env[0]:.0f} x {env[1]:.0f} x {fnum(mach['z_mm']):.0f}"
    elif kind == "lathe":
        # turned about its longest axis if it is a rod or tube, else about its thinnest: swing = the other two's
        # diagonal (a square plate in soft jaws), length = the turned axis
        if dims[0] > 1.5 * dims[1]:
            dia, length = (dims[1] ** 2 + dims[2] ** 2) ** 0.5 if dims[1] != dims[2] else dims[1], dims[0]
        else:
            dia, length = (dims[0] ** 2 + dims[1] ** 2) ** 0.5 if dims[0] != dims[1] else dims[0], dims[2]
        ok = dia <= fnum(mach["dia_mm"]) and length <= fnum(mach["len_mm"])
        txt = f"Ø{dia:.0f} x {length:.0f} in Ø{fnum(mach['dia_mm']):.0f} x {fnum(mach['len_mm']):.0f}"
    elif kind in ("router", "laser", "plasma", "printer", "brake"):
        env = sorted([fnum(mach["x_mm"]), fnum(mach["y_mm"])], reverse=True)
        zmax = fnum(mach["z_mm"], 1e9)
        ok = dims[0] <= env[0] and dims[1] <= env[1] and dims[2] <= zmax
        txt = f"{dims[0]:.0f} x {dims[1]:.0f} x {dims[2]:.0f} in {env[0]:.0f} x {env[1]:.0f}" + (
            f" x {zmax:.0f}" if zmax < 1e8 else "")
    else:
        ok, txt = True, "-"
    if not ok_mat:
        txt += f"; material '{piece['material']}' is on the machine's no-list"
    return ok and ok_mat, txt


def split_hours(p, h, rt):
    """Hours per bucket (machine id, 'hand', 'CAM', 'printer:<id>') for one piece, expected."""
    out = defaultdict(float)
    ops = [o[0] for o in rt["ops"]]
    pid = p["pid"]
    ls = int(fnum(h["lathe_setups"]))
    ms = int(fnum(h["mill_setups"]))
    setup_lathe = 0.5 * ls
    setup_mill = fnum(h["setup_h"]) - setup_lathe
    mill_run = fnum(h["machine_min"]) / 60.0
    lathe_run = fnum(h["lathe_min"]) / 60.0
    deburr = fnum(h["deburr_h"])
    cam = fnum(h["cam_h"])
    printer = next((o for o in ops if o in PRINTERS), None)
    if printer:
        out[printer] += PRINT_H.get(pid, 0.0)
        out["hand"] += 0.375
        return out
    if pid in ("MK-27b", "MK-27d"):
        out["Pro 404"] += 0.6
        out["CAM"] += 0.25
        out["hand"] += fnum(h["manual_min"]) / 60.0 + deburr
        return out
    mill_to = next((o for o in ops if o in MILLS), None)
    if "ST-25Y" in ops and (mill_to is None or pid in ("MK-19b", "MK-21a", "MK-10a", "MK-10b")):
        # done on the lathe: its mill setups (if the fab model has any) go to the ST-25Y's live tools, unless a mill
        # step is named for the tilted or slitting work
        if mill_to is None:
            out["ST-25Y"] += setup_mill + mill_run
        else:
            out[mill_to] += setup_mill + mill_run
        out["ST-25Y"] += setup_lathe + lathe_run
    elif "ST-25Y" in ops:
        out["ST-25Y"] += setup_lathe + lathe_run
        out[mill_to] += setup_mill + mill_run
    elif mill_to:
        out[mill_to] += setup_mill + mill_run + setup_lathe + lathe_run
    else:
        out["hand"] += setup_lathe + lathe_run + setup_mill + mill_run
    for txt, minutes in (p.get("manual") or []):
        t = txt.lower()
        hrs = minutes / 60.0
        if any(k in t for k in ("sine plate", "tilting table", "helix-mill")):
            out["VF-4"] += hrs
        elif "slitting saw" in t and pid in ("MK-10a", "MK-10b"):
            out["VF-4"] += hrs
        elif "slitting saw" in t or "keyseat" in t:
            out[mill_to or "hand"] += hrs
        else:
            out["hand"] += hrs
    out["hand"] += deburr
    out["CAM"] += cam
    return out


PRINTERS = ("H2D", "A1", "A1 mini", "MK3S", "MK4S", "XL", "Form 4")
PRINT_H: dict[str, float] = {}


# Pieces the BYU-built study sends to a flat vendor that the list's machines make better than the flat version
# (MK-02b's flat version is a bonded three-layer stack), and the printed study's MK-20a (BYU-built: SendCutSend).
HERE_NOT_FLAT = {"MK-02b": "the flat version is a bonded stack whose 0.032 in. spacer (0.81 +-0.08) stands in for "
                           "the 0.70 +0.05/0 recess (gasket squeeze 25 -> 18 %, ../flat/flat_a.py); turned, the "
                           "recess, bore and spigot come from one chucking",
                 "MK-20a": "the printed study's call: 0.15 h on the H2D"}


def recommended(pid, rt, call, outside_best):
    """(kind, vendor, why) for the recommended mix: BYU-built's call where the list doesn't change it."""
    if rt["src"] == "out":
        vendor = "OSH Cut" if outside_best.startswith("OSH") else "SendCutSend"
        return "vendor", vendor, "cut and bent outside on day 0, as fab and BYU-built plan"
    if rt["src"] == "buy":
        return "buy", "", "bought"
    if call == "outsource (flat)" and pid not in HERE_NOT_FLAT:
        vendor = "OSH Cut" if outside_best.startswith("OSH") else "SendCutSend"
        return "vendor", vendor, ("BYU-built's flat call stands: cut outside for about the material's price, which "
                                  "saves the mill time the machined version takes; the list's mills are the fallback")
    return "here", "", HERE_NOT_FLAT.get(pid, "")


def main():
    OUT.mkdir(exist_ok=True)
    M = machines()
    pieces = {p["pid"]: p for p in json.load(open(FT / "fab/out/pieces.json"))["pieces"]}
    hours = {r["pid"]: r for r in load_csv(FT / "fab/out/hours.csv")}
    flat = {r["pid"]: r for r in load_csv(FT / "flat/out/hours_flat.csv")}
    byu = {r["id"]: r for r in load_csv(FT.parent / "pareto/byu-built/make_buy.csv") if r["id"].startswith("MK-")}
    for r in load_csv(FT / "printed/out/slice.csv"):
        PRINT_H[r["piece"]] = fnum(r["hours_total"])

    missing = sorted(set(pieces) - set(R))
    extra = sorted(set(R) - set(pieces))
    assert not missing and not extra, (missing, extra)

    MIXES = ("recommended", "all here")
    rows, checks = [], []
    load = {mx: {s: defaultdict(lambda: [0.0, 0.0, 0.0]) for s in STATES} for mx in MIXES}
    counts = {mx: defaultdict(int) for mx in MIXES}
    outside_usd = {mx: [0.0, []] for mx in MIXES}
    for pid, p in pieces.items():
        rt, h = R[pid], hours[pid]
        b = byu.get(pid, {})
        call = b.get("decision", "")
        kind, vendor, rec_why = recommended(pid, rt, call, b.get("outside_best", ""))
        split_here = split_hours(p, h, rt)
        exp = fnum(h["total_h"]) or 1e-9
        ratios_here = (fnum(h["low_h"]) / exp, 1.0, fnum(h["high_h"]) / exp)
        if kind == "vendor" and pid in flat and rt["src"] != "out":
            fr = flat[pid]
            fe = fnum(fr["flat_expected_h"]) or 1e-9
            split_rec = {"hand": fe}
            ratios_rec = (fnum(fr["flat_low_h"]) / fe, 1.0, fnum(fr["flat_high_h"]) / fe)
        else:
            split_rec, ratios_rec = split_here, ratios_here
        for mx, split, ratios in (("recommended", split_rec, ratios_rec), ("all here", split_here, ratios_here)):
            for k, v in split.items():
                for i, f in enumerate(ratios):
                    load[mx][p["state"]][k][i] += v * f
            if mx == "recommended" and kind == "vendor":
                ops_mx = [vendor] + [o[0] for o in rt["ops"] if o[0] == "hand"]
            else:
                ops_mx = [o[0] for o in rt["ops"]]
            for m in dict.fromkeys(ops_mx):
                counts[mx][m] += 1
            vendor_here = mx == "recommended" and kind == "vendor"
            if vendor_here or "PF wire EDM" in ops_mx or "anodize" in ops_mx or rt["src"] == "out":
                usd = b.get("outside_usd", "").split("-")[0]
                if vendor_here or rt["src"] == "out":
                    outside_usd[mx][0] += fnum(usd)
                    outside_usd[mx][1].append(pid)
        for m, what in rt["ops"]:
            ok, txt = fits(M.get(m), p, what)
            checks.append((pid, m, ok, txt))
        ops_ = [o[0] for o in rt["ops"]]
        if kind == "vendor":
            change = "same"
        elif call.startswith("outsource") and pid in HERE_NOT_FLAT:
            change = "made here instead of the flat vendor"
        elif call.startswith("outsource"):
            change = "made here instead of outside"
        elif "students" in call and any(o in ("ST-25Y", "DM-1", "VF-4") for o in ops_):
            change = "CNC instead of the manual machines"
        elif "students" in call and any(o in PRINTERS for o in ops_):
            change = "printed (the printed study's call) instead of the manual lathe"
        elif "students" in call and any(o in ("Pro 404", "IS-M 408") for o in ops_):
            change = "the router instead of saw and drill"
        elif "assistants' CNC" in call:
            change = "same (CNC), machine named"
        else:
            change = "same"
        bb = p["bbox"]
        size = " x ".join(f"{v:.1f}".rstrip("0").rstrip(".") for v in sorted(
            [bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4]], reverse=True))
        rec_txt = {"here": "make here", "buy": "buy"}.get(kind, f"{vendor} (flat)" if pid in flat and
                                                          rt["src"] != "out" else vendor)
        rows.append(dict(
            pid=pid, name=p["name"], state=p["state"], qty=p["qty"], material=p["material"], size_mm=size,
            recommended=rec_txt, why_recommended=rec_why or rt["why"],
            route_here=" -> ".join(m for m, _ in rt["ops"]), steps_here=" | ".join(f"{m}: {w}" for m, w in rt["ops"]),
            gate=rt["gate"], fallback=rt["fallback"], why_route=rt["why"], byu_built_call=call, change=change,
            **{f"h_{k.replace(' ', '_').replace('-', '')}": round(split_here.get(k, 0.0), 2) for k in QUEUE},
            h_printer=round(sum(v for k, v in split_here.items() if k in PRINTERS), 2),
            h_here_total=round(sum(v for k, v in split_here.items() if k not in PRINTERS), 2),
            h_recommended_total=round(sum(v for k, v in split_rec.items() if k not in PRINTERS), 2),
            fab_model_total_h=fnum(h["total_h"])))

    cols = list(rows[0].keys())
    with open(OUT / "routes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    # ---- routes.md: by the first machine of the route here ----
    def first_machine(r):
        for m in r["route_here"].split(" -> "):
            if m not in ("saw", "hand"):
                return m
        return "hand"
    order = ["ST-25Y", "VF-4", "DM-1", "Pro 404", "H2D", "SendCutSend", "hand", "buy"]
    md = ["# Every made piece on the issue-455 shop (`route.py`)", "",
          "Grouped by the first machine on the piece's route here. \"Recommended\" is the mix in the README: make it "
          "here, or keep the BYU-built study's flat vendor. Machine h and hand h are the fab model's expected hours "
          "as `route.py` moves them onto the machines for the route here (CAM not included; printer hours are "
          "unattended). \"Change\" compares the recommended mix with the BYU-built study's call "
          "(`pareto/byu-built/make_buy.csv`).", ""]
    for g in order:
        rs = [r for r in rows if first_machine(r) == g]
        if not rs:
            continue
        md += [f"## {g} ({len(rs)} pieces)", "",
               "| Piece | State | Qty | Material | Size, mm | Recommended | Route here | Steps here | Gate | "
               "Fallback | BYU-built call | Change | Machine h | Hand h |",
               "|---|---|---:|---|---|---|---|---|---|---|---|---|---:|---:|"]
        for r in sorted(rs, key=lambda r: (STATES.index(r["state"]), r["pid"])):
            mh = r["h_ST25Y"] + r["h_VF4"] + r["h_DM1"] + r["h_Pro_404"] + r["h_printer"]
            md.append(f"| {r['pid']} {r['name']} | {r['state']} | {r['qty']} | {r['material']} | {r['size_mm']} | "
                      f"{r['recommended']} | {r['route_here']} | {r['steps_here']} | {r['gate'] or '-'} | "
                      f"{r['fallback'] or '-'} | {r['byu_built_call'] or '-'} | {r['change']} | {mh:.1f} | "
                      f"{r['h_hand']:.1f} |")
        md.append("")
    (OUT / "routes.md").write_text("\n".join(md))

    # ---- load: per machine and state, both mixes ----
    lrows, lmd = [], ["# Hours per machine and state (`route.py`)", "",
                      "Expected hours by the state that first needs the piece; the last columns are FT-1's path "
                      "(S1 to FT-1) and every piece, low / expected / high. Machine rows are set-ups plus cutting; "
                      "\"hand\" is bench work (taps, deburring, potting, rivets, bonding, and for a flat-vendor piece "
                      "its drawing, receiving and hand work, from `../flat/out/hours_flat.csv`); \"CAM\" is "
                      "programming at a desk, the fab model's allowance for writing it fresh (most mill programs are "
                      "already posted in `../fab/gcode/`). Printer rows are unattended printer time.", ""]
    summary_h = {}
    for mx in MIXES:
        lmd += [f"## {mx.capitalize()}", "",
                "| Machine | " + " | ".join(STATES) + " | To FT-1 (S1-FT-1) | All pieces (low / expected / high) | "
                "Pieces |", "|---|" + "---:|" * (len(STATES) + 3)]
        keys = list(QUEUE) + [p_ for p_ in PRINTERS if p_ not in QUEUE and any(load[mx][s][p_][1] for s in STATES)]
        summary_h[mx] = {}
        for k in keys:
            tot = [sum(load[mx][s][k][i] for s in STATES) for i in range(3)]
            t1 = sum(load[mx][s][k][1] for s in ("S1", "S2", "FT-0", "FT-1"))
            row = dict(mix=mx, bucket=k, **{s: round(load[mx][s][k][1], 1) for s in STATES}, to_ft1=round(t1, 1),
                       low=round(tot[0], 1), expected=round(tot[1], 1), high=round(tot[2], 1),
                       pieces=counts[mx].get(k, 0))
            lrows.append(row)
            summary_h[mx][k] = dict(to_ft1=round(t1, 1), all=f"{tot[0]:.1f} / {tot[1]:.1f} / {tot[2]:.1f}")
            lmd.append(f"| {k} | " + " | ".join(f"{row[s]:.1f}" for s in STATES) + f" | {t1:.1f} | "
                       f"{tot[0]:.1f} / {tot[1]:.1f} / {tot[2]:.1f} | {row['pieces'] or '-'} |")
        PM = [k for k in QUEUE if k not in PRINTERS]
        tot_all = [sum(load[mx][s][k][i] for s in STATES for k in PM) for i in range(3)]
        t1_all = sum(load[mx][s][k][1] for s in ("S1", "S2", "FT-0", "FT-1") for k in PM)
        lmd += [f"| **people and machines** (not the printers) | " + " | ".join(
            f"{sum(load[mx][s][k][1] for k in PM):.1f}" for s in STATES) + f" | {t1_all:.1f} | "
            f"{tot_all[0]:.1f} / {tot_all[1]:.1f} / {tot_all[2]:.1f} | |", "",
            f"Outside cutting in this mix (the BYU-built study's best quotes, low end): "
            f"${outside_usd[mx][0]:,.0f} over {len(outside_usd[mx][1])} pieces, plus MK-24's wire EDM and the "
            "anodizing in both mixes.", ""]
        summary_h[mx]["people_and_machines"] = dict(to_ft1=round(t1_all, 1),
                                                    all=f"{tot_all[0]:.1f} / {tot_all[1]:.1f} / {tot_all[2]:.1f}")
        summary_h[mx]["outside_cut_usd_low"] = round(outside_usd[mx][0])
    with open(OUT / "load.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lrows[0].keys()))
        w.writeheader()
        w.writerows(lrows)
    (OUT / "load.md").write_text("\n".join(lmd) + "\n")

    # ---- queue: the recommended mix, state by state, machine by machine ----
    NEED = {"S1": "working day 4", "S2": "day 5.5", "FT-0": "day 10", "FT-1": "day 12", "FT-1T3": "after FT-1's "
            "first coupons", "FT-1V": "day 17"}
    qmd = ["# What each machine makes, state by state (`route.py`, recommended mix)", "",
           "States in build order; 'needed by' is `../fab/out/plan.md`'s date for the state's pieces (two people, "
           "expected hours). Hours after each piece are its machine hours here (set-ups and cutting) as `route.py` "
           "moves the fab model's expected hours; vendor pieces show the bench hours left after the vendor. Order the "
           "vendor pieces on day 0: they are cut while the machines make the rest.", ""]
    lane = {"ST-25Y": "ST-25Y", "VF-4": "VF-4", "DM-1": "DM-1", "Pro 404": "Pro 404 router", "H2D": "H2D"}
    for s_ in STATES:
        qmd += [f"## {s_} (needed by {NEED[s_]})", "", "| Machine or source | Pieces | Hours |", "|---|---|---:|"]
        rs = [r for r in rows if r["state"] == s_]
        groups = defaultdict(list)
        for r in rs:
            if r["recommended"] == "make here":
                ms = [m for m in r["route_here"].split(" -> ") if m in lane]
                if not ms:
                    groups["bench"].append((r["pid"], r["h_hand"]))
                for m in dict.fromkeys(ms):
                    hh = r["h_" + m.replace(" ", "_").replace("-", "")] if m != "H2D" else r["h_printer"]
                    groups[lane[m]].append((r["pid"], hh))
                for m in ("PF wire EDM", "anodize"):
                    if m in r["route_here"]:
                        groups[m + " (outside)"].append((r["pid"], 0.0))
            elif r["recommended"] == "buy":
                groups["bought"].append((r["pid"], 0.0))
            else:
                groups[r["recommended"] + ", then the bench"].append((r["pid"], r["h_recommended_total"]))
        for g in ["ST-25Y", "VF-4", "DM-1", "Pro 404 router", "H2D"] + sorted(k for k in groups if k not in lane.values()):
            if g in groups:
                items = groups[g]
                qmd.append(f"| {g} | " + ", ".join(f"{pid} ({hh:.1f})" if hh else pid for pid, hh in items) +
                           f" | {sum(hh for _, hh in items):.1f} |")
        qmd.append("")
    (OUT / "queue.md").write_text("\n".join(qmd))

    # ---- checks ----
    bad = [c for c in checks if not c[2]]
    cmd = ["# Envelope and material checks (`route.py`)", "",
           f"{len(checks)} steps on {len(rows)} pieces; **{len(bad)} fail**. Envelopes and no-lists are machines.csv's. "
           "A mill step checks the piece's two largest sizes against X and Y travel and its smallest against Z less "
           "200 mm for the holder and tool; a lathe step checks the swing (a square plate's diagonal) and length; a "
           "router, laser or printer step checks the bed or build volume. Steps off the list (saw, hand, vendors) "
           "aren't checked.", "", "| Piece | Machine | Fits | Check |", "|---|---|---|---|"]
    for pid, m, ok, txt in checks:
        if m in M:
            cmd.append(f"| {pid} | {m} | {'yes' if ok else '**no**'} | {txt} |")
    (OUT / "checks.md").write_text("\n".join(cmd) + "\n")

    summary = {
        "pieces": len(rows),
        "recommended": {k: sum(1 for r in rows if r["recommended"] == k) for k in sorted({r["recommended"] for r in rows})},
        "first_machine_here": {g: sum(1 for r in rows if first_machine(r) == g) for g in order},
        "uses": {mx: dict(counts[mx]) for mx in MIXES},
        "change": {c: sum(1 for r in rows if r["change"] == c) for c in sorted({r["change"] for r in rows})},
        "hours": summary_h,
        "checks": {"steps": len(checks), "failed": [(pid, m, txt) for pid, m, ok, txt in bad]},
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
