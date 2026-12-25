"""Catalogue of every hand operation on the low-profile desktop LPBF (issue #260, PR #266): assembly, use,
maintenance and swap-outs, step by step. run_ops.py checks each step on the model (checks.py, tools.py).

Step kinds (each a dict; `do` says which check runs):
  place   a part (or several, moving together) goes in. Checked as assembly-by-disassembly: the reverse of its path must
          be free with only the parts placed before it present. `path`: "explode" (the straight line render_build.py
          animates, from the part's explode offset) or a list of offsets; if that is blocked, the six axis directions
          are tried and reported.
  screws  every screw of a joint (joints.REGISTRY key) is driven: the screw's own withdrawal line and each tool in
          tools.candidates() are checked at that moment. torque=True: the joint needs a set torque (window, disc-spring
          stack, module flange at half torque), so only the torque screwdriver counts as a full pass.
  remove  a part leaves along `paths` (tried in order; the first free one is the answer), and stays out for the rest of
          the operation.
  reach   a flat hand at `point` with the forearm running back along `approach` (one or more directions tried).
  note    no geometric check (off-machine work, waiting, software); minutes only.
Every operation has: kind, interval (where the notes or a vendor give one), where it is done (bench, or the machine on
its VLM tray at the access opening), state (motion-group values), whether it opens the chamber to air, and minutes per
step (rough, for a trained person; not measured).
"""
from __future__ import annotations

import math
import os

import module_params as MP

LZ0, LZ1 = 120.0, 136.0
XD, XP = MP.X_DOSE, MP.X_PARK
CY = 111.0
OPEN = {"gdoor": 470.0}                          # guard door slid open
OPEN_DOOR = {"gdoor": 470.0, "door": 95.0}       # and the chamber door dropped
FRONT = (0, -1, 0)
UP = (0, 0, 1)
OUT_FRONT = [(0, 0, 0), (0, -520, 0)]
_c = (75.0, -45.0, 136.0)                        # layer camera: its axis points from the plate centre through the viewport
CAM_UP = tuple(v / math.sqrt(sum(x * x for x in _c)) for v in _c)


def place(label, keys, path="explode", minutes=2, exclude=(), note="", rot=None, move_placed=False, per_part=False, part_paths=None):
    """rot: turn the parts this many degrees about z (through the origin) before the path (the plate's bayonet);
    move_placed: the parts were placed in earlier steps and now move as one unit (the heater stack into the bore);
    part_paths: [(keys, path), ...] in the order the parts go in: each group (the step's parts matching those keys) is checked
    along its own path (offsets from where it sits, as for remove), with the groups before it already in place."""
    return dict(do="place", label=label, keys=list(keys), exclude=list(exclude), path=path, minutes=minutes, note=note, rot=rot,
                move_placed=move_placed, per_part=per_part, part_paths=[(list(k), p) for k, p in (part_paths or [])])


def screws(label, joint, minutes, torque=False, pn=None, note=""):
    return dict(do="screws", label=label, joint=joint, torque=torque, pn=pn, minutes=minutes, note=note)


def remove(label, keys, paths, minutes=2, exclude=(), rot=None, note="", state=None, stay=False, ignore=()):
    """stay: the parts are moved, not taken away. They stay in the scene at the end of the path that passed, for the rest of the
    operation (the LW purge tube pulled 10 mm out, which the left liner then has to clear; 2026-12-05).
    ignore: parts left out of this step's obstacles because they move with the parts in their own way (the LW purge lever, whose
    fork draws the tube's sleeve while the lever turns on its pin; its swing is checked by its own sweep; 2026-12-06)."""
    return dict(do="remove", label=label, keys=list(keys), exclude=list(exclude), paths=paths, minutes=minutes, rot=rot, note=note, state=state,
                stay=stay, ignore=list(ignore))


PINCH_HAND = (46.0, 25.0, 60.0)     # fingers pinching a tab, a key or a clamp's wing nut (width x thickness x length)


def reach(label, point, approach=(FRONT,), skip=(), minutes=1, note="", hand=None, state=None):
    """hand centre at `point` (put ~30 mm above a grip point for a horizontal reach, so the fingers reach down to it)."""
    return dict(do="reach", label=label, point=point, approach=list(approach), skip=list(skip), minutes=minutes, note=note, hand=hand, state=state)


def note(label, minutes, why=""):
    return dict(do="note", label=label, minutes=minutes, note=why)


def lift_then(dz, d, L=520.0, pre=None):
    """offsets: optional first leg, up dz, then L along d."""
    legs = [(0.0, 0.0, 0.0)]
    if pre:
        legs.append(tuple(pre))
    x, y, z = legs[-1]
    legs.append((x, y, z + dz))
    legs.append((x + d[0] * L, y + d[1] * L, z + dz + d[2] * L))
    return legs


def axis_paths(L=520.0, first=None):
    out = []
    for d in ((0, -1, 0), (0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, -1)):
        legs = [(0.0, 0.0, 0.0)]
        if first:
            legs.append(tuple(first))
        x, y, z = legs[-1]
        legs.append((x + d[0] * L, y + d[1] * L, z + d[2] * L))
        out.append(legs)
    return out


# the side wall liners and the back liner's four halves (lpbf_low section 5, 2026-11-23): each one's way out through the door, as
# M3 takes them out; A2 puts them in along the same paths in the reverse order (2026-11-25)
LINER_PATHS = {
    "right": [(0, 0, 0), (-4, 0, 0), (-4, -21, 0), (-35, -21, 0), (-35, -21, -6), (-35, -541, -6)],
    "back upper right": [(0, 0, 0), (0, -3, 0), (0, -40, 0), (-25, -40, 0), (-25, -560, 0)],
    "back lower right": [(0, 0, 0), (0, -3, 0), (0, -40, 0), (-25, -40, 0), (-25, -560, 0)],
    "left": [(0, 0, 0), (4, 0, 0), (4, -21, 0), (35, -21, 0), (35, -21, -6), (35, -541, -6)],
    "back upper left": [(0, 0, 0), (0, -3, 0), (0, -40, 0), (50, -40, 0), (50, -560, 0)],
    "back lower left": [(0, 0, 0), (0, -3, 0), (0, -40, 0), (26, -40, 0), (26, -560, 0)],
}
LINER_KEYS = {"right": ["Lift-out wall liner, right", "Liner pull tab, right"], "left": ["Lift-out wall liner, left", "Liner pull tab, left"]}
LINER_KEYS.update({k: [f"Lift-out wall liner, {k}"] for k in LINER_PATHS if k.startswith("back")})

# no thermal cutoff since 2026-11-23 (electrical.md 13.4); the rod end is a 316L block with seven weld-in feedthroughs (13.3)
STACK = ["Heater block", "Cartridge heaters", "Type K thermocouples", "Macor standoff", "Radiation shields",
         "Piston head", "Bore seal", "Hollow piston rod", "Build plate", "Plate rim wiper", "Heater-stack screws",
         "Heater-block helical inserts", "Disc springs under", "Rod set screws"]
MODULE_BODY = ["Build module", "Spigot O-ring", "bottom flange: gland plate", "gland-plate O-ring", "handle (6061", "Gland-plate screws",
               "Handle screws", "Captive M6", "Captive-screw retainers"]
# Monitoring parts (PR 281; build(monitoring=True) or LPBF_MONITORING=1) that are fixed to a part an operation takes out, and so
# leave with it. Since 2026-12-09 the ports are in the default model too (decisions.md item 16: the LW slide, clip and purge channel
# on the left liner, the LP blanking cap on the lid); the instruments' names still match nothing there.
RIDERS = {
    "left liner": ["LW cover slide", "LW cover-slide clip", "LW purge channel"],  # the clip is folded onto the left liner, the channel onto it
    "lid": ["LP adapter", "LP blanking cap", "LP window", "LP cover slide", "LP camera filters", "LP camera lens", "LP camera (monochrome",
            "G-10 thermal break ring under the LP"],                                # the steep camera's boss is screwed to the lid
    "stack": ["AE waveguide", "AE cartridge", "AE spring", "AE sensor in the cartridge", "AE coaxial feedthrough"],   # in the rod end
}

# The LW purge tube (decisions.md item 16, 2026-12-05; cad/monitoring_parts.py PURGE): straight through the left wall and the left
# liner's Ø5 hole, so it pins the liner until it is pulled out. A person pulls it 10 mm out from outside before the left liner comes
# out and pushes it back to its stop after the liners are back in. The tube's key sleeve matches "LW purge tube"; the valve rides on
# the tube's riser. Since 2026-12-09 the purge is in the default model as well (decisions.md item 16), so the steps are in every module's catalogue().
PURGE_TUBE = ["LW purge tube", "LW purge needle valve"]
PURGE_STROKE = 10.0
# the lever that pulls it (2026-12-06; monitoring_parts.PURGE["lever"]): its knob in front of the chamber's left side, at home
PURGE_LEVER = ["LW purge lever"]
PURGE_KNOB = (-206.56, -138.82, 95.95)


def HANDLE_STEPS(module):
    """the module's handle and its two screws (operation A1); on S25 they come before the rod (decisions.md item 13, 2026-12-09)"""
    return [place("Handle under the gland plate", ["handle (6061"], path=[(0, 0, 0), (0, -80, 0)], minutes=1),
            screws("Two M4 handle screws", f"handle_{module}", 2)]


def monitoring_on():
    return os.environ.get("LPBF_MONITORING", "") not in ("", "0")


def brush_on():
    return os.environ.get("LPBF_BRUSH", "") not in ("", "0")


# The overflow bin (decisions.md items 9 and 10, 2026-12-06; lpbf_low.BIN): its parts, and the state with both cam shafts turned
# half a turn (the lobes 3 mm lower, both cranks pointing out), in which the bin slides out over the two shafts. The chamber
# door is shut for the bin's steps: fully open, it lies over the cranks.
BIN_SET = ["Overflow bin (", "Overflow bin O-ring", "Overflow bin grip fin"]
BIN_RELEASED = {"bincam": -3.0, "bincrank": -180.0, "bincrankl": 180.0}
DOOR_SHUT = {"door": 0.0}
BIN_OUT = [[(0, 0, 0), (0, 0, -3), (0, -520, -3)]]


def purge_withdraw():
    return [
        reach("Fingers on the LW purge lever's knob, in front of the chamber's left side", PURGE_KNOB,
              (FRONT, (-0.5, -0.85, 0), (0, -0.7, 0.7), UP), skip=PURGE_TUBE + PURGE_LEVER, hand=PINCH_HAND),
        remove(f"Withdraw the LW purge tube: the lever's knob pushed 29 mm to the right, so the lever turns 18 deg on its pin and its fork "
               f"draws the tube {PURGE_STROKE:.0f} mm to the left (-x); the tube slides in the fitting's O-ring seal, its valve with it, its "
               "sleeve out along the stop bracket's slot; the tube's end is then 4.9 mm inside the wall, clear of the left liner's hole (the "
               "tube stays in the scene there for the left liner's check). The lever is not an obstacle here, since its fork moves with "
               "the sleeve; its own swing is checked by a sweep (decisions.md item 16)", PURGE_TUBE,
               [[(0, 0, 0), (-PURGE_STROKE, 0, 0)]], minutes=1, stay=True, ignore=PURGE_LEVER),
    ]


def purge_reinsert(withdraw_step):
    return [note("Liners back in (A2's ways in: these ways out, reversed); then the LW purge lever's knob pulled back to the left until "
                 f"the tube's sleeve stops in the slot's closed end. The way in is {withdraw_step}'s path reversed, which {withdraw_step} "
                 "checked with the left liner in place", 3)]


# The recoater feedthrough's way out with T5's side camera fitted (decisions.md item 16, 2026-12-05): 45 mm out sideways as the
# documented way (clear of the spacer ring that stays on the wall), down 106 mm behind the camera, then out the front under the
# camera's bracket (z -20) and the door drive (z -35.5) and over the gas hoses (z -97). The hood is not all that blocks the documented way: with it gone,
# the camera body itself stops the same move 6 mm later, and the duct over both stops the way up. Tried after the documented
# paths, so the default model's answer is unchanged.
FEEDTHROUGH_UNDER_CAMERA = [(0, 0, 0), (-45, 0, 0), (-45, 0, -106), (-45, -560, -106)]

LID_SET = ["Chamber lid", "Window flange", "fused-silica window", "Window O-ring", "Window retaining ring", "Field-stop", "Cover-slide drawer",
           "Cover slide (", "Drawer O-ring", "Drawer latches", "Drawer latch wing head", "Drawer latch receptacles", "Drawer-closed sensor", "Gas knife", "Dose chute",
           "Metering base", "Metering-base O-ring", "Metering-base dock-face", "NFC reader", "Dovetail rails", "Roller shaft:", "Roller feedthrough",
           "Roller drive coupling", "Dosing stepper", "Window clamp ring", "Window-flange O-ring", "Camera adapter O-ring", "Camera window", "Side reservoir port", "Reservoir-docked sensor", "Load cell", "Camera viewport",
           "Pressure transducer", "Overpressure relief", "Window-flange screws", "Window-flange helical", "Window retaining-ring screws",
           "Metering-base screws", "Metering-base helical"]


def catalogue(module="M50"):
    m = MP.MODULES[module]
    res = m["reservoir"]
    ops = []

    # ============================== A. assembly ==============================
    ops.append(dict(id="A1", kind="assembly", name=f"Assemble the heated {module} build module (render_build chapter 3)", where="bench",
                    interval="once per module", state={}, present="sequence", bench=True, air=False, steps=[
        place("Heater block on the bench", ["Heater block"], path=None, minutes=1),
        note("Three M3 helical inserts into the block's underside (insert tool, on the bench)", 5),
        place("Cartridge heaters up into their bores from below", ["Cartridge heaters"], path=[(0, 0, 0), (0, 0, -90)], minutes=3),
        place("Thermocouples from below (no thermal cutoff since 2026-11-23)", ["Type K thermocouples"], path=[(0, 0, 0), (0, 0, -100)], minutes=4),
        place("Macor rings and radiation shields under the block", ["Macor standoff", "Radiation shields"], path=[(0, 0, 0), (0, 0, -70)], minutes=4),
        place("Piston head under the break", ["Piston head"], path=[(0, 0, 0), (0, 0, -80)], minutes=2),
        place("Disc springs into the head's slotted counterbores", ["Disc springs under"], path=[(0, 0, 0), (0, 0, -40)], minutes=2),
        place("Stack screws up through the head (placed)", ["Heater-stack screws"], path=[(0, 0, 0), (0, 0, -40)], minutes=1),
        screws("Stack screws driven from below (disc-spring preload: torque-controlled)", f"stack_{module}", 4, torque=True),
        place("Bore seal into its groove", ["Bore seal"], path=None, minutes=3),
        # 2026-11-22: the rod end stays welded. The gland plate goes onto the rod from the rod's top end, before the rod goes into the
        # head, and the stack enters the bore from below with the gland plate riding on the rod, so the welds are made by the shop on
        # the bare rod, away from every O-ring (assembly.md M25). Since 2026-11-23 the rod end is a 316L block with seven weld-in
        # feedthroughs (electrical.md 13.3): an all-metal gas boundary with no O-ring; the "Rod end" key takes the block and its weld-ins.
        place("Gland plate with its two rod O-rings (ring loader) and its face O-ring, under the head", ["bottom flange: gland plate", "gland-plate O-ring", "Rod O-rings"],
              path=[(0, 0, 0), (0, 0, -80)], minutes=4),
        # S25 (decisions.md item 13, 2026-12-09): its handle's two screws sit over the rod-end block, so the handle goes on here,
        # before the rod comes up through the gland plate; S25's rod set screws point sideways, clear of its riser
        *(HANDLE_STEPS(module) if module == "S25" else []),
        place("Rod with its rod-end block and the block's seven weld-in feedthroughs (all welded by the shop on the bare rod), top end up through "
              "the gland plate's rings into the head's socket",
              ["Hollow piston rod", "Rod end"], path=[(0, 0, 0), (0, 0, -150)], minutes=3, note="the rod's top end on the PEEK bullet through the rings"),
        screws("Rod set screws (radial)", f"rod_{module}", 2),
        note("Rod-end feedthroughs: nothing to fit here. The 3 x FA11631 + 3 x FA11632 type K and FA10443 power weld-ins are welded into the block "
             "by the shop and came in with the rod; their air-side plugs (SMPW-K, power) go on at a module swap. How the heater and thermocouple "
             "leads in the rod join the weld-ins' vacuum-side ends inside the welded block is not drawn (electrical.md 13.3)", 2),
        place("Striker disc", ["Striker disc"], path=[(0, 0, 0), (0, 0, -60)], minutes=1),
        screws("Three M3 flat-head striker screws from below", f"striker_{module}", 3),
        place("Rim wiper onto the plate, plate onto the bayonet (turned 60 deg)", ["Build plate", "Plate rim wiper"],
              path=[(0, 0, 0), (0, 0, 60)], minutes=2, rot=60.0),
        place("Welded module body on the bench (the stack waits below it)", ["Build module", "Spigot O-ring"], path=None, minutes=1),
        place("Stack, rod and gland plate up into the bore from below (lead-in on the bore's bottom edge); gland plate onto the collar",
              STACK + ["Rod end", "Striker disc", "Striker screws", "bottom flange: gland plate",
                       "gland-plate O-ring", "Rod O-rings"] + (["handle (6061", "Handle screws"] if module == "S25" else []), path=[(0, 0, 0), (0, 0, -260)], minutes=4,
              note="the bore seal and plate must enter the honed bore square", move_placed=True),
        screws("Six M4 gland-plate screws from below", f"gland_{module}", 4, torque=True),
        *([] if module == "S25" else HANDLE_STEPS(module)),
    ]))

    ops.append(dict(id="A2", kind="assembly", name="Assemble the process module and put it on the tray (render_build chapters 4-5)",
                    where="bench, then the VLM tray", interval="once", state={}, present="sequence", bench=False, air=False, steps=[
        place("Base plate on its four levelling mounts (M8 stems threaded up)", ["Base plate, process", "Leveling mounts, process", "VLM tray"],
              path=None, minutes=10),
        # round 6 (2026-11-25): steps whose animation line runs through a part now use the free path the checker found
        # (operations.md fix #14); the old lines are in render_build.py
        place("Chamber legs onto the base plate, from above", ["Chamber legs"], path=[(0, 0, 0), (0, 0, 120)], minutes=3),
        screws("Base-plate-to-leg screws, 2 x M6 per leg, up from under the plate (37 mm above the bench)", "legs_base", 8),
        # the chamber is a through-frame on a bolted floor plate (chamber-construction.md): floor plate, its cord, frame, floor screws
        place("Floor plate with its helical inserts and two pressed dowels onto the legs",
              ["Chamber floor plate", "Helical inserts for the module screws", "Z-flange helical inserts", "Leg helical inserts",
               "Outlet-plenum helical inserts", "Overflow-bin bracket helical inserts", "Floor-plate dowels", "Zero-point post helical inserts"], minutes=5),
        screws("Leg-to-floor screws, one M6 up each leg's Ø11 bore through the base plate into the floor plate", "legs", 8),
        place("Floor O-ring: 3.53 mm FKM cord, a vulcanized loop, pressed into the pad's face gland", ["Floor O-ring"], minutes=4),
        place("Through-frame lowered over the floor plate's pad onto the two dowels, with its lid-screw inserts",
              ["Process chamber body", "Lid screw helical inserts"], minutes=4),
        screws("Eighteen M4 floor screws up through the plate's U-notches into the frame's skirt (~1.1 N m)", "floor", 10, torque=True),
        place("Locating dowel and diamond pin pressed into the floor from below", ["Locating dowel"], path=[(0, 0, 0), (0, 0, -60)], minutes=5),
        place("Outlet plenum and its O-ring under the floor, in from the front", ["outlet plenum", "Outlet plenum O-ring", "Outlet plenum port"],
              path=[(0, 0, 0), (0, -520, 0)], minutes=5),
        screws("Six M4 outlet-plenum screws up into the floor", "plenum_out", 4),
        # 2026-12-06: the overflow bin on two cam shafts (lpbf_low.BIN) in place of the funnel block, its port, the jar and its clamp
        place("Overflow bin's four cam brackets: in from the front 45 mm low, up under the floor", ["Overflow bin cam brackets"],
              path=[(0, 0, 0), (0, 0, -45), (0, -520, -45)], minutes=5),
        screws("Eight M4 bracket screws up into the floor; each bracket shimmed until the clamped bin's flange is 0.05-0.15 mm short of the floor",
               "bin_brackets", 8),
        place("Right cam shaft's front support plate onto the front-right leg's front face, from the front", ["Overflow bin shaft front support"],
              path=[(0, 0, 0), (0, -520, 0)], minutes=2),
        screws("Two M4 screws from the front, support plate into the leg", "bin_front_support", 2),
        place("Two cam shafts, each with its crank and grip: in from the front along their axes, through the C-shaped bores of the brackets "
              "and of the support plate", ["Overflow bin cam shafts", "Overflow bin cam crank", "Overflow bin crank grip"],
              path=[(0, 0, 0), (0, -520, 0)], minutes=4),
        note("Four lobes threaded onto the shafts between the brackets as the shafts go in, each set with its high side up while its shaft's "
             "crank points in (M3 set screw on a flat); an E-clip in each shaft's groove behind the back lobe", 6,
             "small parts fitted by hand from below; no path check"),
        place("Overflow-bin and module-present sensors, the bin sensor's bracket on the right-hand leg", ["Overflow-bin present", "Overflow-bin sensor bracket",
              "Module-present sensor"], minutes=4, per_part=True),     # each along its own line
        screws("Two M4 screws, bin-sensor bracket into the right-hand leg", "jar_sensor", 2),
        dict(place("Overflow bin with its O-ring and grip fin: in from the front over the two shafts (cranks out), up 3 mm as both "
                   "shafts are turned back", BIN_SET, path=BIN_OUT[0], minutes=2), state=dict(BIN_RELEASED)),
        # 2026-11-25: the same ways in as M3's ways out, through the door opening (A2 until round 5 tried the animation's lines from above)
        place("Wall liners (six pieces) and their pull tabs in through the door opening, M3's ways out reversed: the back halves first, then each "
              "side liner (in 6 mm low through the opening, up 6 mm, out to 4 mm from its wall, 21 mm back, onto the wall)",
              ["Lift-out wall liner", "Liner pull tab"], minutes=3,
              part_paths=[(LINER_KEYS[k], LINER_PATHS[k]) for k in ("back lower left", "back upper left", "left", "back lower right",
                                                                     "back upper right", "right")]),
        # 2026-12-09 (decisions.md items 7 and 16): the LED bar is out of the chamber; the ports' windows, the LW purge and the layer
        # light behind the BW window go on instead, after the liners (the purge tube passes the left liner's hole)
        place("LW and BW windows: gasket, window and flat ring in each seat, the LW clamp ring and the BW clamp frame over them",
              ["LW viewport gasket", "LW viewport window", "LW window clamp ring", "BW window gasket", "BW light window", "BW window clamp frame"],
              minutes=6, per_part=True),
        place("LW purge: the fitting into the left wall's SAE-4 port, its stop bracket on the hex, the tube (sleeve and valve on it) in "
              "through the fitting, the wall and the left liner's hole, the lever on its pin", ["LW purge fitting", "LW purge stop bracket",
              "LW purge tube", "LW purge needle valve", "LW purge lever"], minutes=8, per_part=True),
        place("Layer light behind the BW window: its bracket on the back wall, the heat sink with the LED and the tube in its clamp",
              ["Layer light bracket", "Layer light clamp", "Layer light heat sink", "Layer light LED", "Layer light lens tube", "Layer light diffuser"],
              minutes=5, per_part=True),
        place("Through-beam fibre heads and their O-rings, threaded into the side walls from outside", ["Plate-height through-beam", "Fibre-head O-rings"],
              path=None, minutes=3),
        place("Inlet plenum and its O-ring on the back wall (the upper slot's lower riser stub is welded on it)",
              ["inlet plenum", "Inlet plenum O-ring", "Inlet plenum port", "Upper-slot riser, lower stub"], minutes=3),
        screws("Seven M4 inlet-plenum screws into the back wall", "plenum_in", 5),
        # 2026-12-09 (decisions.md item 8): the upper slot's plenum above it, then the riser's valve between the two plenums' stubs
        place("Upper-slot plenum with its O-ring on the back wall, onto its two dowels (its riser stub welded on)", ["Upper-slot plenum (",
              "Upper-slot plenum O-ring", "Upper-slot riser, upper stub"], minutes=3),
        screws("Four M4 upper-slot plenum screws into the back wall", "plenum_up", 3),
        place("Upper-slot throttling valve in sideways between the riser's two stubs, its two face-seal nuts made up on new gaskets", ["Upper-slot throttling valve"], minutes=3),
        place("Vacuum-port adapter plate and its O-ring on the right wall", ["Vacuum port"], minutes=2),
        screws("Four M5 vacuum-port adapter screws", "vac_port", 3),
        place("Recoater rail onto the back wall", ["Recoater guide rail"], minutes=2),
        screws("Four M4 rail screws into the back wall's holes, tapped through from outside", "rail", 4),
        screws("Four M4 plug screws on bonded seal washers in those holes, on the back wall's outer face", "rail_plugs", 3),
        place("Carriage onto the rail: down from above, then 30 mm back onto it", ["Recoater carriage (", "Recoater carriage block"],
              path=[(0, 0, 0), (0, -30, 0), (0, -30, 520)], minutes=3),
        place("Ball screw in along x through the left wall's bore (the animation drops it in from above)", ["Recoater ball screw"],
              path=[(0, 0, 0), (-520, 0, 0)], minutes=4,
              note="it passes through Ø18 bores in both side walls"),
        place("Ball nut threaded onto the screw, arm on the block", ["Recoater ball nut", "Recoater arm"], path=None, minutes=3,
              note="a threading (helical) motion; not a straight-line check"),
        place("Feedthrough (spacer, O-rings, Ferrotec unit, coupling), bearing cap, motor standoff, bracket, servo",
              ["Recoater feedthrough", "Recoater fixed bearing", "Recoater shaft coupling", "Recoater floating bearing", "Recoater bearing-cap O-ring",
               "Recoater motor standoff", "Recoater motor bracket", "Recoater servo"], minutes=15, per_part=True),
        screws("Four M4 bearing-cap screws on the right wall", "bearing_cap", 3),
        # the cartridge slides 8 mm into the arm's pocket from the front (joints.py 7b); at the park end the left liner's hanger web
        # (round 6, z 96..98) is over it, so it goes in with the recoater at mid-stroke: down from the open top, then 10 mm back
        dict(place("Blade holder and blade (recoater at mid-stroke): down from the open top, then 10 mm back into the arm's pocket",
                   ["Blade holder", "HSS recoater blade"], path=[(0, 0, 0), (0, -10, 0), (0, -10, 520)], minutes=2), state={"recoater": 106.0}),
        screws("Two M3 blade screws", "blade", 2),
        place("Z stage hung under the floor", ["Z mounting flange", "Z actuator", "Z bracket", "Z servo", "Z carriage", "Z lift arm", "Pot magnet"],
              minutes=6),
        screws("Four counterbored M5 Z-flange screws from below", "zmount", 5),
        # round 6 (2026-11-25, hot-swap.md 3.2a): the zero-point clamps replace the two captive M6
        place("Zero-point modules on their plates, posts on studs into the floor; release valve, fittings and air line",
              ["Zero-point clamping modules", "Zero-point module plates", "Zero-point posts", "Zero-point release", "Zero-point push-in"],
              path=None, minutes=12),
        dict(do="module", label=f"Build module {module} in along its swap path (Z arm released)", minutes=3),
        note("Release air off: the two zero-point modules pull the module flange up to the floor (round 6; the captive M6 are gone)", 1),
        place("Gas knife and dose chute (hung under the lid line)", ["Gas knife", "Dose chute"], minutes=4),
        place("Lid O-ring cord into the body's gland", ["Lid O-ring"], path=None, minutes=4),
        place("Lid with its inserts", ["Chamber lid", "Window-flange helical", "Metering-base helical"], minutes=2),
        screws("Eighteen M5 lid screws, star pattern", "lid", 14),
        place("LP blanking cap with its 2-025 on the lid's steep port (4 x M4, not drawn; decisions.md item 16)", ["LP adapter O-ring", "LP blanking cap"],
              minutes=2),
        place("Field stop, window flange and its O-ring", ["Field-stop", "Window flange", "Window-flange O-ring"], minutes=2),
        screws("Six counterbored M4 window-flange screws", "window", 4, torque=True),
        place("Window O-rings, fused-silica window, clamp ring, retaining ring", ["Window O-ring", "fused-silica window", "Window clamp ring",
                                                                                  "Window retaining ring"], minutes=4),
        screws("Six M3 retaining-ring screws (clamp the fused silica evenly)", "window_ring", 4, torque=True),
        place("Cover-slide drawer into the lid's front edge", ["Cover-slide drawer", "Cover slide (", "Drawer O-ring", "Drawer latches",
                                                                "Drawer latch wing head", "Drawer latch receptacles"],
              path=[(0, 0, 0), (0, -200, 0)], minutes=1),
        place("Drawer-closed sensor", ["Drawer-closed sensor"], minutes=2),
        place("Metering base, dock rails, load cell, NFC, stepper, seal housing, side port, docked sensor",
              ["Metering base", "Metering-base O-ring", "Metering-base dock-face", "NFC reader", "Dovetail rails", "Roller shaft:", "Roller feedthrough",
               "Roller drive coupling", "Dosing stepper", "Side reservoir port", "Reservoir-docked sensor", "Load cell"],
              minutes=10),
        screws("Four M4 metering-base screws", "dose", 4),
        place(f"Reservoir {res} onto the dovetail", [f"Reservoir {res}"], path=[(0, 0, 0), (0, -160, 0)], minutes=1),
        place("Camera viewport, window and camera, pressure transducer, relief valve", ["Camera viewport", "Camera adapter O-ring", "Camera window",
                                                                                        "Layer camera", "Pressure transducer", "Overpressure relief"],
              minutes=8),
        place("Hinge knuckles on the chamber front, draw-latch strikes on its side faces", ["Door hinge knuckles on the chamber", "Draw-latch strikes"], minutes=10),
        place("Door (with its O-ring, leaves, latch brackets and latches, handle), knuckles lined up", ["Chamber door", "Door O-ring", "Door hinge leaves",
                                                                                                       "Draw-latch brackets", "Draw latches",
                                                                                   "Door handle"], path=[(0, 0, 0), (0, -200, 0)], minutes=8,
              note="hinge and latch screws are not drawn"),
        place("Hinge pins slid in along x", ["Hinge pins"], path=[(0, 0, 0), (-160, 0, 0)], minutes=2),
        # decisions.md item 11 (2026-12-05): the door's balance goes on after the pins, which go in from the outer sides along the axis
        place("Door balance, slid on along the hinge axis from each end: cranks screwed and doweled to the door's end faces, the right shaft "
              "and the left arbor, springs (fixed ends in the right housing and the left seat), covers, the right housing on the chamber's "
              "right side face, its facings, disc springs and lock nut; then set the friction to 1.1 N m (6.6-13.7 N to start the door "
              "at its handle) and check the door stays put at 10, 45 and 90 deg",
              ["Door balance cranks", "Door balance shaft", "Door balance springs", "Door balance spring covers", "Door balance housing",
               "Door friction facings", "Door friction pack"], path=None, minutes=20,
              note="each side's parts are one compound in the model (left and right together), so there is no path check"),
        place("Optics bridge posts on the base plate", ["Optics bridge posts"], minutes=4),
        screws("Optics-post base screws, 2 x M6 up into each post from under the base plate", "bridge_base", 8),
        place("Optics bridge onto the posts", ["Optics bridge ("], minutes=3),
        screws("Optics-bridge screws, 2 x M6 x 35 down into each post", "bridge", 6),
        place("f-theta adapter ring under the bridge, galvo riser and galvo on the bridge (checked as one group along y)",
              ["f-theta adapter ring", "Galvo riser plate", "2-axis galvo"], path=[(0, 0, 0), (0, -520, 0)], minutes=6),
        place("f-theta lens threaded up into its adapter ring from under the bridge", ["f-theta lens"], path=[(0, 0, 0), (0, 0, -60)], minutes=3),
        place("Beam tube, shutter, collimator, fiber", ["Enclosed beam tube", "Safety shutter", "Collimator", "Process fiber"], minutes=15),
        place("Laser guard: frame, panels, door rail, sliding door on its carriages and stiffeners, lock", ["Guard frame", "Laser guard panels", "Guard door rail",
                                                                                            "Sliding guard door", "Guard door carriages", "Guard door stiffeners", "OD 7+",
                                                                                            "Guard-locking"], minutes=60),
        place("Rack frame, units, panels, operator panel", ["19 in. rack", "UPS (", "Fiber laser source", "Scan + laser", "DIN-rail", "Rack side panels",
                                                            "Operator panel", "E-stop", "Key switch", "Emission indicator", "Reset button"], path=None, minutes=60),
        place("Gas module base and units", ["Base plate, gas", "Leveling mounts, gas", "Dry scroll pump", "Pump inlet", "Sealed cyclone", "Filter inlet",
                                            "Filter outlet", "Sealed side-channel", "Blower inlet", "Blower outlet", "Trace O2", "Argon solenoid", "Argon pressure"],
              path=None, minutes=60),
        place("Vacuum valve, hoses, argon and O2 lines", ["Vacuum isolation valve", "Gas-loop + vacuum hoses", "Argon line", "O2 sample line"], path=None, minutes=45),
        place("Tray dock and umbilicals", ["Tray dock", "Umbilical duct", "Chilled-water", "Argon supply from the dock", "Pump exhaust"], path=None, minutes=30),
        note("Leak check: rate of rise from <= 1 mbar and O2 drift over 1 h at +20 mbar argon (pain-points P27)", 90),
    ]))

    # ============================== U. use ==============================
    ops.append(dict(id="U1", kind="use", name=f"Fill reservoir {res} and put it on the dock", where="glovebox or hood, then the tray at the access opening",
                    interval="each alloy / each build", state=OPEN, present="all", air=True, steps=[
        reach("Hand on the reservoir's pull tab (the lid handle carried forward to y -100, z 248..258, in front of the beam tube)", (XD, -85.0, 272.0),
              (FRONT,), skip=[f"Reservoir {res}"], hand=PINCH_HAND),
        remove(f"Reservoir {res} slides out on its dovetail and out through the guard door", [f"Reservoir {res}"],
               [[(0, 0, 0), (0, -125, 0), (0, -520, 0)]], minutes=1),
        note("Fill it in the glovebox (or under argon in a hood): ~80 g per 15 mm build; weigh, close, NFC tag", 15),
        note("Slide it back on (the reverse path, checked above); the dock cam opens its shutter", 1),
    ]))
    ops.append(dict(id="U2", kind="use", name="Start a build: plate in, door shut, purge, preheat", where="tray at the access opening",
                    interval="each build", state=OPEN_DOOR, present="all", air=True, steps=[
        reach("Plate in through the chamber door onto the bayonet (piston at +8 mm)", (0.0, 0.0, 45.0), (FRONT,), skip=["Build plate", "Plate rim wiper"],
              minutes=2),
        # since 2026-11-23 the latches ride on brackets on the door's ears and point forward: their levers are at y -207 when the door is
        # shut, in front of the front-right optics post (y -185..-125). Checked with the door shut (the latch moves with the door) and the
        # guard door at its full 515 mm (MOTION: "clears the right door latch"); at 470 its left edge (x 140) is in front of the latch.
        reach("Close the door and the right draw latch (on the door's right bracket, lever at its front end)", (161.9, -212.0, 54.0),
              ((0, -1, 0), (-0.5, -0.85, 0), (0, -0.7, 0.7)), skip=["Draw latches", "Draw-latch strikes", "Draw-latch actuators"], minutes=1,
              hand=PINCH_HAND, state={"door": 0.0, "gdoor": 515.0}),
        reach("Left draw latch", (-161.9, -212.0, 54.0), ((0, -1, 0), (0.5, -0.85, 0), (0, -0.7, 0.7)),
              skip=["Draw latches", "Draw-latch strikes", "Draw-latch actuators"], minutes=0, hand=PINCH_HAND, state={"door": 0.0, "gdoor": 515.0}),
        note("Close the guard door (guard lock engages)", 0.5),
        note("Purge: 2-3 vacuum-argon cycles to <= 100 ppm O2 (budgets.py: 2 cycles from 1 mbar, 3 from 10 mbar), then flow", 15),
        note("Preheat the plate to 200 C (~15 min ramp on Ø50, README)", 15),
    ]))
    ops.append(dict(id="U3", kind="use", name="Build loop (dose, spread, expose, lower) - automated", where="tray in its bay or at the opening",
                    interval="each layer", state={}, present="all", air=False, steps=[
        note("Per layer: roller doses, blade spreads, camera checks, laser exposes, piston drops 30 um (robot/automation agent covers this)", 0),
        note("A 15 mm build is 500 layers; ~1.5 h for small cubes on a comparable machine (pain-points)", 90),
    ]))
    ops.append(dict(id="U4", kind="use", name="Finish a build: brush the floor into the bin, cool down, raise the plate, take it out, swap the overflow bin, return powder",
                    where="tray at the access opening", interval="each build", state=dict(OPEN_DOOR, piston=MP.Z_P_MAX), present="all", air=True, steps=[
        note("Cool the plate to < 50 C (door interlock, module_params.T_DOOR_OPEN): ~50 min for Ø50 (preheat-and-plates.md)", 50),
        note("Brush pass, when the alloy changes (powder-recovery.md): with the brush cartridge in the arm in place of the blade (M2b), the bed "
             "still flush and the gas loop on, six strokes sweep the floor from x -115 to the slot into the bin", 3),
        note("Vent to air through the filter; passivation per the cleaning SOP (pain-points P35)", 10),
        reach("Hand through the chamber door to the plate (plate top at z = +8 mm; hand centre 37 mm above it)", (0.0, 0.0, 45.0), (FRONT,),
              skip=["Build plate", "Plate rim wiper"], minutes=1),
        remove("Plate: turned 60 deg off its bayonet, lifted 20 mm (spigot and lugs over the 8 mm door sill), out through the door",
               ["Build plate", "Plate rim wiper"], [[(0, 0, 0), (0, 0, 20), (0, -520, 20)]], rot=60.0, minutes=2),
        # 2026-12-06: the bin on two cam shafts (lpbf_low.BIN), a crank on each. The right crank's grip is in front of the door balance
        # (x 103..111, y -167.5..-153.5, z -51.5 while it points in); the left crank's is 39.5 mm behind it, just in front of the floor's
        # front edge (x 92..100, y -128..-114). The grip block is under the front edge (x 73..103, y -104..-74, z -108..-68). Door shut
        # for all of it. The right crank is turned first: pointing in, it is beside the left one, where the fingers have to be
        note("Shut the chamber door (its drive, or by hand: 6.6-13.7 N at the handle): fully open it lies over the two cranks", 0.5),
        reach("Fingers on the right shaft's crank grip, in front of the door balance", (107.0, -160.5, -51.5), ((0, -1, 0), (0.6, -0.8, 0), (0, -0.7, -0.7)),
              skip=["Overflow bin cam crank, right", "Overflow bin crank grip, right", "Overflow bin cam shafts"], minutes=1, hand=PINCH_HAND, state=dict(DOOR_SHUT)),
        note("Right crank carried half a turn, in - down - out (0.4 N m: analysis/out/mech/overflow_bin.md): the right-hand lobes drop", 0.25),
        reach("Fingers on the left shaft's crank grip, under the floor's front edge (the right crank pointing out)", (96.0, -121.5, -51.5),
              ((0, -1, 0), (-0.6, -0.8, 0), (0, -0.7, -0.7)), skip=["Overflow bin cam crank, left", "Overflow bin crank grip, left", "Overflow bin cam shafts"],
              minutes=0, hand=PINCH_HAND, state=dict(DOOR_SHUT, bincrank=-180.0)),
        note("Left crank carried half a turn, in - down - out (0.4 N m): the left-hand lobes drop and the bin settles 3 mm off its O-ring "
             "onto the lobes' low sides", 0.25),
        reach("Hand on the bin's grip block, under the floor's front edge", (88.0, -104.0, -88.0), ((0, -1, 0), (0, -0.7, -0.7), (0.5, -0.85, 0)),
              skip=BIN_SET, minutes=0, hand=PINCH_HAND, state=dict(BIN_RELEASED, **DOOR_SHUT)),
        remove("Overflow bin: 3 mm down off its O-ring with both shafts turned, straight out to the front over the two shafts", BIN_SET,
               BIN_OUT, minutes=1, state=dict(BIN_RELEASED, **DOOR_SHUT)),
        note("A clean bin for the next alloy in the same way back until its rails stop on the shafts' E-clips; the left crank turned back first, then the right", 1),
        note("Sieve (63 um) and return powder in the glovebox; log mass", 20),
    ]))

    # ============================== M. maintenance ==============================
    ops.append(dict(id="M1", kind="maintenance", name="Cover slide: inspect, clean or replace", where="tray at the access opening",
                    interval="inspect each build; replace on fouling (transmission or camera limit, pain-points P12)", state=OPEN, present="all", air=True, steps=[
        reach("Fingers on the drawer's pull tab (lid front edge)", (0.0, -CY - 40.0, 135.0), (FRONT,), skip=["Cover-slide drawer"], hand=PINCH_HAND),
        remove("Quarter-turn latches released; drawer out of the lid and out through the guard door", ["Cover-slide drawer", "Cover slide (", "Drawer O-ring",
                                                                                                         "Drawer latches", "Drawer latch wing head"],
               [[(0, 0, 0), (0, -120, 0), (0, -520, 0)]], minutes=1),
        note("Lift the slide out of its pocket, clean (IPA, lens tissue) or replace; check the drawer O-ring", 5),
        note("Drawer back in (reverse path); purge before the next build", 1),
    ]))
    # M2 is the blade's swap on its holder: with LPBF_BRUSH=1 the model has the brush cartridge in the arm and no blade, so the catalog
    # then has M2b in its place (the brush strips are changed at the bench, with the cartridge out)
    if not brush_on():
        ops.append(dict(id="M2", kind="maintenance", name="Recoater blade: swap", where="tray at the access opening", interval="each alloy (hot-swap.md)",
                        state=OPEN_DOOR, present="all", air=True, steps=[
            reach("Hand with a key through the door to the blade screws (recoater parked)", (-50.0, -30.0, 50.0), (FRONT, (0.5, -0.85, 0)),
                  skip=["Blade screws"], hand=PINCH_HAND),
            screws("Two M3 blade screws, heads toward +x, 14 mm above the floor", "blade", 3),
            remove("Blade off the holder (+x 5 mm), up 10 mm over the sill, out through the door", ["HSS recoater blade"],
                   [[(0, 0, 0), (5, 0, 0), (5, 0, 10), (5, -520, 10)]], minutes=1),
            note("New blade against the holder's datum; set the 50 um gap with a feeler gauge", 10),
        ]))
    if brush_on():
        # the brush cartridge (LPBF_BRUSH=1; lpbf_low.BRUSH, powder-recovery.md): out by hand as the robot takes it (ops.py job_blade)
        ops.append(dict(id="M2b", kind="maintenance", name="Brush cartridge: out of the recoater arm after the brush pass", where="tray at the access opening",
                        interval="each alloy change (powder-recovery.md)", state=dict(OPEN_DOOR, recoater=106.0), present="all", air=True, steps=[
            # the fin is x -2..2, y -73..-53, z 18..34 with the recoater at mid-stroke; the fingertips 15 mm onto it. Level, the forearm
            # (65 mm tall) lies on the open door, so the reach comes in 15 to 20 degrees above level, over the door (first hand run, 2026-12-06)
            reach("Fingers on the cartridge's grip fin (recoater at mid-stroke), the forearm 15 to 20 deg above level, over the open door",
                  (0.0, -58.0, 26.0), ((0, -0.94, 0.342), (0, -0.966, 0.259), FRONT),
                  skip=["Blade-cartridge grip fin", "Brush holder", "Recoater brush"], hand=PINCH_HAND, state={"recoater": 106.0}),
            # the two ball plungers in the pocket's side walls are the cartridge's detent: their balls give way as it is pulled (40 N),
            # so they are not obstacles to it (as in the robot's job, where they are soft parts for the held cartridge)
            remove("Brush cartridge: 27 mm out of the arm's pocket (the strips' back ends out from under the arm), up 12 mm over the sill, out "
                   "through the door", ["Brush holder", "Recoater brush strips", "Recoater brush bristles", "Brush-strip screws", "Blade-cartridge grip fin"],
                   [[(0, 0, 0), (0, -27, 0), (0, -27, 12), (0, -547, 12)]], minutes=1, state={"recoater": 106.0},
                   ignore=["Blade-cartridge ball plungers"]),
            note("The blade cartridge for the next alloy goes in the same way back (10 mm into the pocket, onto the two dowels)", 1),
        ]))
    ops.append(dict(id="M3", kind="maintenance", name="Liners out, chamber cleaned (alloy change)", where="tray at the access opening",
                    interval="each alloy change (~1 h on an Aconity MINI, pain-points)", state=dict(OPEN_DOOR, recoater=0.0), present="all", air=True, steps=[
        note("Passivate condensate (slow air bleed, liner thermocouple watched) before vacuuming (pain-points P35)", 30),
        # six pieces since 2026-11-23 (lpbf_low section 5). The recoater sits at one end of its stroke while the pieces on the other side come out.
        remove("Right side liner with its pull tab: 4 mm in off the wall, 21 mm forward (the ball screw leaves its slot), in to x 105, down 6 mm, "
               "out through the door", ["Lift-out wall liner, right", "Liner pull tab, right"],
               [LINER_PATHS["right"]], minutes=2, state={"recoater": 0.0}),
        remove("Back liner, upper right: 3 mm off the wall, forward over the ball screw, left 25 mm, out through the door",
               ["Lift-out wall liner, back upper right"], [LINER_PATHS["back upper right"]], minutes=1,
               state={"recoater": 0.0}),
        remove("Back liner, lower right: forward under the ball screw, left 25 mm, out through the door", ["Lift-out wall liner, back lower right"],
               [LINER_PATHS["back lower right"]], minutes=1, state={"recoater": 0.0}),
        note("Recoater to the right end of its stroke (x +100), so the carriage block is clear of the left pieces", 1),
        *purge_withdraw(),                           # the LW purge tube runs through the left liner's hole (default model since 2026-12-09)
        remove("Left side liner with its pull tab (mirror of the right)", ["Lift-out wall liner, left", "Liner pull tab, left"] + RIDERS["left liner"],
               [LINER_PATHS["left"]], minutes=2, state={"recoater": 206.0}),
        remove("Back liner, upper left: forward over the ball screw to y 54 (behind the dose chute), right 50 mm, out through the door",
               ["Lift-out wall liner, back upper left"], [LINER_PATHS["back upper left"]], minutes=1,
               state={"recoater": 206.0}),
        remove("Back liner, lower left: forward under the ball screw, right 26 mm, out under the dose chute and through the door",
               ["Lift-out wall liner, back lower left"], [LINER_PATHS["back lower left"]], minutes=1,
               state={"recoater": 206.0}),
        note("HEPA-vacuum what the brush pass does not reach (powder-recovery.md: the band along the front wall, the strips beside the "
             "side walls, the pocket behind the parked recoater, the port's rim), swab the coves, wipe the window side of the cover slide", 30),
        *purge_reinsert("M3.7"),
    ]))
    ops.append(dict(id="M4", kind="maintenance", name="Lid off (lid O-ring, chute, gas knife, inside of the window)", where="tray at the access opening",
                    interval="lid O-ring: on damage or when the leak-up rate rises; not routine", state=OPEN, present="all", air=True, steps=[
        remove(f"Reservoir {res} out first", [f"Reservoir {res}"], [[(0, 0, 0), (0, -125, 0), (0, -520, 0)]], minutes=1),
        remove("Layer camera off its boss along its own (tilted) axis, out through the bridge's Ø80 hole, then to the front", ["Layer camera"],
               [[(0, 0, 0), tuple(100.0 * c for c in CAM_UP), tuple(100.0 * c + d for c, d in zip(CAM_UP, (0, -520, 0)))],
                [(0, 0, 0), tuple(140.0 * c for c in CAM_UP), tuple(140.0 * c + d for c, d in zip(CAM_UP, (0, -520, 0)))]]),
        screws("Eighteen M5 lid screws, with the optics bridge 67 mm above the heads", "lid", 14),
        remove("Lid with everything on it: up as far as the lens allows, then out the front", LID_SET + RIDERS["lid"],
               [lift_then(5, FRONT), lift_then(15, FRONT), lift_then(19, FRONT)], minutes=5),
        note("Clean the gland, new FKM cord, refit; leak check 1 h", 90),
    ]))
    ops.append(dict(id="M5", kind="maintenance", name="Window: clean the inside face, replace the window O-ring", where="tray at the access opening",
                    interval="on fouling or when the leak-up rate rises", state=OPEN, present="all", air=True, steps=[
        screws("Six M3 retaining-ring screws, under the f-theta lens", "window_ring", 6, torque=True),
        # round 6: the upper FKM clamp ring comes off with the retaining ring (M5.3 lifted the window through it: an error in this list)
        remove("Retaining ring and the upper FKM clamp ring up and out", ["Window retaining ring", "Window clamp ring, upper"],
               [lift_then(6, FRONT), lift_then(15, FRONT)]),
        remove("Window up and out", ["fused-silica window"], [lift_then(12, FRONT), lift_then(18, FRONT)]),
        note("New FKM O-ring; window back with the ring torqued evenly; leak check", 60),
    ]))
    ops.append(dict(id="M6", kind="maintenance", name="Optics out (galvo + lens) for window or lid work", where="tray at the access opening",
                    interval="only when M4/M5 need it", state=OPEN, present="all", air=False, steps=[
        remove("f-theta lens unthreaded and lowered out of the bridge", ["f-theta lens"], [[(0, 0, 0), (0, 0, -60), (0, -520, -60)], [(0, 0, 0), (0, 0, -19)]]),
        remove("Galvo with the lens on it, lifted off the bridge", ["2-axis galvo", "f-theta lens"], [lift_then(80, FRONT), lift_then(60, FRONT)]),
        note("Refit, then re-calibrate the scan field (grid burn, galvo correction table)", 120),
    ]))
    ops.append(dict(id="M7", kind="maintenance", name="Build module on the bench: rod seals, gland O-ring, bore seal, heaters, thermocouples",
                    where="bench (module out, see S2)", interval="rod and bore seals on wear or powder past the seal; heaters and TCs on failure (P42, P43)",
                    state={}, present="module", bench=True, air=False, steps=[
        screws("Six M4 gland-plate screws from below", f"gland_{module}", 4),
        remove("Gland plate, heater stack, rod and its welded rod-end block down out of the bore together (the gland plate rides on the rod)",
               ["bottom flange: gland plate", "gland-plate O-ring", "Rod O-rings", "handle (6061", "Handle screws"] + STACK +
               ["Rod end", "Striker disc", "Striker screws"] + RIDERS["stack"], [[(0, 0, 0), (0, 0, -260)]], minutes=4),
        note("On the bench: the two rod set screws out of the head, the rod (with its welded rod-end block, the block's weld-in feedthroughs and the "
             "striker) pulled down out of the head's socket and through the gland plate; the two 2-114s then come out of their grooves. The rod's top "
             "end is a plain Ø15.875 tube end in the gland's Ø15.93 throat", 15),
        note("Heaters and thermocouples slide down out of the block once the head is off (3 stack screws); their leads run down the rod to the weld-in "
             "feedthroughs in the rod-end block (how they join inside the welded block is not drawn: electrical.md 13.3)", 60),
    ]))
    ops.append(dict(id="M8", kind="maintenance", name="Recoater shaft feedthrough (Ferrotec magnetic-fluid unit) and servo", where="tray at the access opening",
                    interval="on leak-up rise or feedthrough wear", state=OPEN, present="all", air=True, steps=[
        reach("Hand to the recoater servo, left of the chamber", (-289.0, 15.0, 51.0), (FRONT, (0, 0, 1)), skip=["Recoater servo", "Recoater motor"]),
        remove("Servo off its standoff", ["Recoater servo"], axis_paths(520.0, first=(-25, 0, 0)), minutes=5),
        remove("Motor standoff and bracket", ["Recoater motor standoff", "Recoater motor bracket"], axis_paths(520.0, first=(-10, 0, 0)), minutes=5),
        # 45 mm out sideways (was 30): the coupling (x -157..-143 in the wall bore) then clears the left draw latch, which since 2026-11-23
        # rides on the door bracket at x -177.75..-146 in front of the chamber
        remove("Feedthrough unit and coupling off the left wall", ["Recoater fixed bearing", "Recoater shaft coupling"],
               axis_paths(520.0, first=(-45, 0, 0)) + [FEEDTHROUGH_UNDER_CAMERA], minutes=10),
        note("New packing; refit; leak check", 60),
    ]))
    ops.append(dict(id="M9", kind="maintenance", name="Dosing roller feedthrough (Ferrotec magnetic-fluid unit) and stepper", where="tray at the access opening",
                    interval="on leak-up rise", state=OPEN, present="all", air=True, steps=[
        remove("Dosing stepper off the metering base", ["Dosing stepper"], axis_paths(520.0, first=(0, 15, 0)), minutes=5),
        remove("Roller drive coupling and feedthrough", ["Roller drive coupling", "Roller shaft:"], axis_paths(520.0, first=(0, 12, 0)), minutes=5),
    ]))
    ops.append(dict(id="M10", kind="maintenance", name="Plate-height through-beam heads and sensors", where="tray at the access opening",
                    interval="on failure or misalignment", state=OPEN, present="all", air=False, steps=[
        reach("Fingers on the right through-beam head (outside the right wall, z = 5)", (180.0, 0.0, 5.0), (FRONT, UP, (1, 0, 0), (0, -0.7, 0.7), (0.5, -0.85, 0)),
              skip=["Plate-height through-beam"], hand=PINCH_HAND),
        reach("Left through-beam head", (-180.0, 0.0, 5.0), (FRONT, UP, (-1, 0, 0), (0, -0.7, 0.7), (-0.5, -0.85, 0)), skip=["Plate-height through-beam"],
              hand=PINCH_HAND),
        reach("Module-present sensor under the floor", (-55.0, -25.0, -40.0), (FRONT, (0, 0, -1)), skip=["Module-present sensor"], hand=PINCH_HAND),
        reach("Overflow-bin sensor (its M12 nuts, either side of the bracket's arm behind the front-right leg)", (152.0, -30.0, -43.0),
              ((1, 0, 0), (0.7, -0.7, 0), FRONT, (0, 0, -1)), skip=["Overflow-bin present"], hand=PINCH_HAND),
    ]))
    ops.append(dict(id="M11", kind="maintenance", name="Lubricate the recoater rail carriage and ball nut (vacuum grease)", where="tray at the access opening",
                    interval="rule of thumb: every 6 months or ~100 km of travel (~500 builds at 0.2 m per stroke); vendor manual not checked",
                    state=dict(OPEN_DOOR, recoater=100.0), present="all", air=True, steps=[
        reach("Grease gun nozzle to the carriage's end face (recoater moved to the centre)", (-35.0, 70.0, 62.0), (FRONT, (-0.5, -0.85, 0)),
              skip=["Recoater carriage"], hand=PINCH_HAND),
        reach("Ball nut", (16.0, 50.0, 55.0), (FRONT, (0.5, -0.85, 0)), skip=["Recoater ball nut", "Recoater ball screw"], hand=PINCH_HAND),
    ]))
    ops.append(dict(id="M12", kind="maintenance", name="HEPA element and cyclone (gas module)", where="tray at the access opening, two people",
                    interval="on pressure drop across the HEPA (pain-points P11: life depends on load, not hours)", state={}, present="all", air=True, steps=[
        note("Valve the housing off under argon; passivate by a slow air bleed with a thermocouple on the housing (P10)", 30),
        # round 6 (2026-11-25): the housing is now drawn as McMaster's 5169K72 (vendor_parts.filter_train_5169K72): can z -25..52, lid
        # z 52..68 held by two bail clips at x 470 +/- 60, inlet on a side boss turned to the front with an elbow up to the hose. The
        # old steps (a top clamp reached at y -110, the inlet hose off the housing's top) were written for the old envelope.
        reach("Hand to the lid's right bail clip (x +60 from the housing's axis)", (545.0, -40.0, 55.0), (FRONT, (1, 0, 0), UP),
              skip=["Sealed cyclone", "Filter inlet"], hand=PINCH_HAND),
        note("The inlet is on the housing's side boss, so its hose stays on: open both bail clips and lift the lid", 2),
        dict(do="clear", label="Element out straight up: a Ø110 x 230 mm column above the can must be free",
             box=(470.0 - 55.0, 470.0 + 55.0, -95.0, 15.0, 52.0, 52.0 + 230.0), skip=["Sealed cyclone", "Filter inlet", "Gas-loop + vacuum hoses"],
             minutes=10),   # the hoses skipped as before: the inlet hose crosses the square's front-left corner at z 160, ~18 mm clear of the Ø95 lid in plan
        note("Spent element under dry sand; Class D extinguisher at hand (P34, P10)", 10),
    ]))

    # ============================== S. swap-outs ==============================
    ops.append(dict(id="S1", kind="swap", name="Build plate swap", where="tray at the access opening", interval="each build",
                    state=dict(OPEN_DOOR, piston=MP.Z_P_MAX), present="all", air=True, steps=[
        remove("Old plate out (as U4)", ["Build plate", "Plate rim wiper"], [[(0, 0, 0), (0, 0, 20), (0, -520, 20)]], rot=60.0, minutes=2),
        note("New plate in (reverse path); graphite foil; turned 60 deg to lock", 2),
    ]))
    ops.append(dict(id="S2", kind="swap", name=f"Build module swap ({module})", where="tray at the access opening", interval="between campaigns",
                    state=dict(OPEN, zstage=MP.ZSTAGE_RELEASE), present="all", air=True, steps=[
        note("Cool, vent; Z arm released (drops 45 mm away from the striker)", 2),
        note("Release air on: both zero-point modules open (6 bar); round 6, the captive M6 are gone", 1),
        reach("Hand on the module handle's grip block, in front of the door", (0.0, -141.0, -47.0), (FRONT,), skip=["handle (6061"]),
        dict(do="module", label="Module out along its swap path (drop 40, forward 170, up 18, over the guard sill)", minutes=3),
        note("New module in (reverse path) onto the dowels; release air off, the zero-point modules pull it home (hot-swap.md 3.2a); Z arm up; purge", 20),
    ]))
    ops.append(dict(id="S3", kind="swap", name=f"Reservoir swap ({res})", where="tray at the access opening", interval="each alloy",
                    state=OPEN, present="all", air=True, steps=[
        remove(f"Reservoir {res} out", [f"Reservoir {res}"], [[(0, 0, 0), (0, -125, 0), (0, -520, 0)]], minutes=1),
        note("Other reservoir on (reverse path); NFC read; the load cell tares", 1),
    ]))
    return ops
