"""Checks on the fast-track model (ft_model.py), state by state (round 2, 2026-11-27).

1. Interference: every pair of parts whose bounding boxes overlap is intersected with OpenCascade's exact boolean;
   shared volume above VOL_TOL is a clash unless the pair is a designed contact (JOINTS, reported separately).
   Run for the five states and for FT-1 with the Thorlabs piston stage.
2. Beam: the scanned-beam envelope (an oblique cone from the scan mirrors on the lens axis at (0, -30) to the Ø40
   field) against every part, with the clearance to the nearest ones.
3. Travel: the hopper-blade swept over the X-LSM100B's full 101.6 mm and the plate over its 20 mm stroke (exact
   booleans at sampled positions), the parks the hopper needs, the gaps at the ends of the stroke.
4. Mesh sweep (python-fcl, after PR 266's scene_audit.py): each moving group tessellated once and moved in fine steps
   (recoater 2.5 mm, piston 1 mm, the box door 1 deg about its hinge) against every static part's BVH mesh: contacts
   and the smallest distance per pair.
5. Fit: the deck through the box's door opening and the cube's face opening (an estimate), the stages that were
   rejected (measured lengths), rod lengths, the window's height and irradiance, the camera and lights.
6. Sight lines: rays from points on the plate to the layer camera's pupil and to each raking light (trimesh), with
   the hopper parked at either end; the camera's resolution and depth of field.
7. Gas: the enclosure's gas volume measured from the model, the purge it implies, and the air temperature rise.
8. The hopper's dose (#413, hopper_dose()): each hopper's slit and lips as designed and as its flat pattern folds, the
   dosing sequence per bed in control/ftctl/config.py, and the DEM's dose per stroke for each powder lot run.

Run:  python desktop-lpbf/fast-track/cad/ft_checks.py     # writes out/checks.json and out/checks.md
      python desktop-lpbf/fast-track/cad/ft_checks.py FT-1V && python desktop-lpbf/fast-track/cad/ft_checks.py merge
                                                          # one state again (#363), into the full run's outputs
      python desktop-lpbf/fast-track/cad/ft_checks.py tail   # the sweeps, swaps and tables after the states (#364)
      for p in ft1 ft1v d40 d25 rest; do python desktop-lpbf/fast-track/cad/ft_checks.py tail-part $p & done; wait
      python desktop-lpbf/fast-track/cad/ft_checks.py tail-merge     # the same tail as five parallel parts
      python desktop-lpbf/fast-track/cad/ft_checks.py hopper   # #413: the hopper's dose (~1 min); exits 1 if it fails
      python desktop-lpbf/fast-track/cad/ft_checks.py hopper-gaps FT-1:d40 FT-1V: FT-1:d25   # out/hopper-gaps.json
"""
from __future__ import annotations

import itertools
import json
import os
import math
import pathlib
import sys
import time

import cadquery as cq
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ft_model as M  # noqa: E402
import ft_vendor as VEN  # noqa: E402
import gv_checks as GVC  # noqa: E402  (#351: on the path from ft_model; bend radius and wrench clearance)

OUT = HERE / "out"
VOL_TOL = 0.5      # mm3
P = M.P

JOINTS = [
    ("Gantry uprights", "Gantry cross-beam", "T-slot joint"),
    ("Gantry braces", "Gantry uprights", "brace bolted to the post"),
    ("Gantry braces", "Gantry cross-beam", "knee brace bolted under the cross-beam"),
    ("Gantry portal diagonals", "Gantry uprights", "g4 portal diagonal bolted to the post"),
    ("Gantry braces", "T-slot base", "diagonal's foot at the back support rail"),
    ("Front-post foot brackets", "Gantry uprights", "post on its foot"),
    ("Front-post foot brackets", "T-slot base", "foot bolted to the front base rail"),
    ("Scan-head flange plate", "Gantry cross-beam", "plate's front end bolted to the front cross-beam"),
    ("Gantry knee braces, front", "Gantry uprights", "brace bolted to the post"),
    ("Gantry knee braces, front", "Gantry cross-beam", "knee brace bolted under the cross-beam"),
    ("Head-plate top flange", "Scan-head flange plate", "top flange welded to the flange plate"),
    ("Head-plate top flange", "Gantry cross-beam", "top flange bolted on the beam"),
    ("Head-plate gussets", "Scan-head flange plate", "gusset welded to the plate"),
    ("Head-plate gussets", "Head-plate top flange", "gusset welded under the top flange"),
    ("Head far-side support plate", "SCANLAB hurrySCAN", "pad on the head's far face"),
    ("Head far-side support plate", "Gantry cross-beam", "plate ends at the beams"),
    ("Far-side support angle brackets", "Head far-side support plate", "bolted"),
    ("Far-side support angle brackets", "Gantry cross-beam", "bolted"),
    ("Gantry uprights", "T-slot base", "uprights stand on the support rail"),
    ("Process fiber", "Fiber bend restrictor", "fiber in its bend restrictor"),
    ("Fiber bend restrictor", "IPG YLR", "restrictor on the laser's rear connector strip"),
    ("Process fiber", "Collimator", "fiber connector in the collimator"),
    ("Collimator", "input-mirror block", "collimator in the block's input port"),
    ("input turret", "hurrySCAN 25", "turret on the entrance face"),
    ("input turret", "input-mirror block", "block on the turret"),
    ("input turret", "Scan-head flange plate", "turret through the flange plate"),
    ("Photodiode branch", "input-mirror block", "tube on the block's back port"),
    ("LINOS", "hurrySCAN 25", "lens nose screwed into the head (M85 x 1)"),
    ("Scan-head flange plate", "hurrySCAN 25", "flange on the entrance face"),
    ("Flange-to-beam angle brackets", "Scan-head flange plate", "bolted"),
    ("Flange-to-beam angle brackets", "Gantry cross-beam", "bolted"),
    ("Head cables", "hurrySCAN 25", "plugs on the entrance face"),
    ("Argon feed tube", "Slot nozzle", "tube fitting in the nozzle's feed boss"),
    ("Argon feed tube", "Saginaw", "bulkhead fitting through the box wall"),
    ("Exhaust hose", "Saginaw", "bulkhead fitting through the box wall"),
    ("Exhaust hose", "Exhaust collector", "hose on the collector's outlet"),
    ("Vibration motor", "Carriage bracket and arm", "motor clamped on the arm"),
    ("Plate heater", "Heater plate", "heaters in their holes"),
    ("Well-block heaters", "Well block", "heaters in their holes"),
    ("Fibreglass rope wiper", "Heater plate", "rope in its groove"),
    ("Fibreglass rope wiper", "Well block", "rope compressed against the bore: the wiper"),
    ("Fiberglass rope wiper", "Heater plate", "rope in its groove"),
    ("Fiberglass rope wiper", "Well block", "rope compressed against the bore: the wiper"),
    ("Fiberglass rope wiper", "Ø25 sleeve", "rope compressed against the sleeve's bore: the wiper"),
    ("Dowel pins", "Heater plate", "pins pressed in the heater plate"),
    ("Dowel pins", "Substrate", "pins locate the substrate"),
    ("Substrate screws", "Heater plate", "screw heads in their counterbores"),
    ("Ø25 sleeve", "Well block", "sleeve in the Ø40 bore, flange under the block"),
    ("Hopper outlet insert", "Hopper", "insert in the hopper"),
    ("Exhaust branches", "Exhaust collector", "hoses on the collector's end ports"),
    ("Exhaust branches", "Exhaust tee", "hoses in the tee"),
    ("Exhaust main", "Exhaust tee", "main in the tee"),
    ("Exhaust main", "Saginaw", "bulkhead fitting through the box wall"),
    ("Stud nuts and washers", "Deck plate", "nuts in the deck's counterbores"),
    ("Piston rod", "Heater plate", "rod in its socket"),
    ("Piston rod", "Rod-end block", "rod in the clamp"),
    ("Piston rod", "FT-0 rod collar", "rod in the collar"),
    ("Lead pigtail", "Potted lead plug", "wires leave the plug"),
    ("Lead pigtail", "Lead terminal block", "wires in the terminal block"),
    ("Lead pigtail", "Rod-end block", "pigtail in the lead pocket"),
    ("Lead pigtail", "FT-0 lead terminal bracket", "pigtail through the bracket"),
    ("Lead pigtail", "Piston rod", "wires leave the rod's end"),
    ("Heater and TC cable", "Lead terminal block", "cable plugged in"),
    ("Lead terminal block", "Rod-end block", "terminal block screwed on"),
    ("Lead terminal block", "FT-0 lead terminal bracket", "terminal block screwed on"),
    ("Dump water lines", "Saginaw", "lines through a cable gland"),
    ("KF-25 pump hose", "KF-25 ports", "hose on the pump port"),
    ("KF-25 pump hose", "Rotary-vane pump", "hose on the pump inlet"),
    ("Argon feed tube", "Cube left plate", "bulkhead fitting"),
    ("Exhaust hose", "Cube right plate", "bulkhead fitting"),
    ("Quarter-turn latch", "Saginaw", "latch cam behind the rim's lip"),
    ("Quarter-turn latch", "Box door", "latch through the door"),
    ("Quarter-turn latch", "Poured-in-place door gasket", "latch inside the gasket line"),
    ("Concealed hinges", "Saginaw", "hinge on the body"),
    ("Concealed hinges", "Box door", "hinge on the door"),
    ("Concealed hinges", "Poured-in-place door gasket", "hinge arm under the lip"),
    ("Panel studs", "Saginaw", "studs welded to the floor"),
    ("Deck clamps", "Panel studs", "clamp on the stud"),
    ("Stud nuts", "Panel studs", "nut on the stud"),
    ("IP68 cable glands", "Recoater M8", "cable through the gland"),
    ("IP68 cable glands", "Well-block heater and TC leads", "leads through the gland"),
    ("IP68 cable glands", "Saginaw", "gland in the back wall"),
    ("Recoater M8", "Zaber X-LSM", "plug on the stage's connector"),
    ("Recoater M8", "KF-25 ports", "cable on the feedthrough"),
    ("Well-block heater and TC leads", "Well-block heaters", "leads from the heaters"),
    ("Well-block heater and TC leads", "Well block", "leads from the heaters"),
    ("Well-block heater and TC leads", "KF-25 ports", "leads on the feedthrough"),
    ("Plate thermocouple", "Heater plate", "probe in its hole"),
    ("Well-block thermocouple", "Well block", "probe in its hole"),
    ("Box-air thermocouple", "Saginaw", "compression fitting in the back wall"),
    ("Surface thermocouples", "Beam tube", "patch on the tube"),
    ("Surface thermocouples", "Window ring", "patch on the ring"),
    ("Camera port ring", "Box door", "ring on the door"),
    ("Camera port ring", "Cube top plate", "ring on the plate"),
    ("Camera port window", "Camera port ring", "window in its ring"),
    ("Layer camera", "Camera post", "clamp on the camera's mount ring"),
    ("Camera post", "Box door", "foot on the door"),
    ("Camera post", "Cube top plate", "foot on the plate"),
    ("Light port ring", "Saginaw", "ring on the wall"),
    ("Light port ring", "Cube left plate", "ring on the plate"),
    ("Light port ring", "Cube front plate", "ring on the door"),
    ("AE sensor", "Rod-end block", "sensor clamped on the block's face"),
    ("AE cable", "AE sensor", "cable on the sensor"),
    ("Rod clamp screw", "Rod-end block", "screw in the clamp"),
    ("X-VSR20A platform", "Zaber X-VSR20A", "the stage's own lift"),
    ("Rod-end block", "X-VSR20A platform", "block bolted on the platform"),
    ("Piston-stage bracket plate", "Zaber X-VSR20A", "stage on the riser"),
    ("X-VSR20A M8 cable", "Zaber X-VSR20A", "plug on the stage's connector"),
    ("Bracket-plate screws", "Piston-stage bracket plate", "screws"),
    ("Bracket-plate screws", "T-slot base", "screws into T-nuts"),
    ("Gland screws", "Rod gland plate", "screws"),
    ("Deck screws", "Deck plate", "screws"),
    ("Deck screws", "Cube bottom plate", "screws in blind tapped holes"),
    ("Window-stack screws", "Window retaining flange", "screws"),
    ("Beam tube centre section", "Window retaining flange", "section sits on the flange"),
    ("Beam tube centre section", "Beam-tube lens collar", "section in the collar's socket"),
    ("LINOS label", "lens collar", "#348: the lens's printed label is under the collar: note its serial before fitting MK-10"),
    ("Beam-tube lens collar", "LINOS", "collar clamped on the lens"),
    ("Beam-tube interlock", "Beam-tube lens collar", "switch on the collar"),
    ("Cover-slide drop tube", "Cube top plate", "tube bolted under the plate"),
    ("Cover-slide drop tube", "Cover-slide holder", "holder on the tube"),
    ("Cover-slide holder", "Inner clamp ring", "holder hangs from the ring"),
    ("MTS50 L-arm", "MTS50 carriage", "arm bolted on the carriage"),
    ("MTS50 L-arm", "Rod-end block", "block on the arm"),
    ("MTS50 tower plate", "Thorlabs MTS50", "stage bolted on the tower"),
    ("MTS50 carriage", "Thorlabs MTS50", "the stage's own carriage"),
    ("X-LSM carriage", "Zaber X-LSM", "the stage's own carriage"),
    ("Carriage bracket and arm", "X-LSM carriage", "bracket bolted on the carriage"),
    ("Head cables and hoses", "hurrySCAN", "plugs"),
    # #348: the laser source and beam path as reconstructed (vendor/laser-optics)
    ("hurrySCAN sockets", "SCANLAB hurrySCAN 25", "sockets on the entrance face"),
    ("hurrySCAN push-ins", "SCANLAB hurrySCAN 25", "push-ins in the face opposite the objective"),
    ("hurrySCAN push-ins: WATER in and out, push-in elbows", "hurrySCAN push-ins: WATER in and out, brass bodies",
     "each elbow on its brass body (#407: drawn as two parts, by finish)"),
    ("hurrySCAN labels", "SCANLAB hurrySCAN 25", "labels on the housing"),
    ("hurrySCAN labels", "hurrySCAN sockets", "socket names next to the sockets"),
    ("Keep-out: the head's mating plugs", "hurrySCAN", "plugs and tubes on the head's sockets and push-ins"),
    ("Keep-out: the head's mating plugs", "Head cables", "the cables leave the plugs"),
    ("Keep-out: the laser's mating plugs", "IPG YLR", "plugs on the strip's sockets, hoses on the water fittings"),
    ("IPG labels", "IPG YLR", "labels on the chassis"),
    ("LINOS label", "LINOS", "label on the lens"),
    ("hurrySCAN input-mirror mount", "input-mirror block", "kinematic mount on the block's chamfer"),
    ("hurrySCAN input plate", "input-mirror block", "plate screwed to the block's flat"),
    ("hurrySCAN input plate", "input turret", "plate and gusset on the base plate"),
    ("Collimator adapter", "hurrySCAN input plate", "adapter on the plate's 4 x M4 round the port"),
    ("Collimator (IPG", "Collimator adapter", "collimator clamped in the adapter's sleeve"),
    ("Collimator strain relief", "Collimator (IPG", "boot on the collimator's tail"),
    ("Dump stand", "Water-cooled beam dump", "dump on its stand (M6)"),
    ("Dump stand", "Deck plate", "stand on the deck"),
    ("Dump banjos", "Water-cooled beam dump", "banjo bolts, spacers and washers in the dump's M8 x 1.25 ports"),
    ("Dump water lines", "Dump banjos", "hoses on the banjos' barbs"),
    ("Flowmeter", "Dump water lines", "flowmeter in the return line"),
    ("Thermocouple tees", "Dump water lines", "tees in the lines"),
    # #350: the enclosure-frame subsystem's real parts (vendor/enclosure-frame)
    ("Quarter-turn latch", "Quarter-turn latch", "the cam on the latch's shaft"),
    ("Poured-in-place door gasket", "Saginaw", "the bead pressed on the collar's rolled edge, as Saginaw's STEP has it"),
    ("Concealed hinges", "Concealed hinges", "L-pins and screws in the hinges"),
    ("Lid interlock", "Lid interlock", "the key in its switch's head"),
    ("Door interlock", "Door interlock", "the key in its switch's head"),
    ("Bracket screws", "Drop-in T-nuts", "screws threaded into the T-nuts"),
    ("Brace pivot screws", "Brace pivot T-nuts", "screws threaded into the T-nuts"),
    ("Fan strip screws", "Fan strip T-nuts", "screws threaded into the T-nuts"),
    ("Front knee brace screws", "Front knee brace T-nuts", "screws threaded into the T-nuts"),
    ("Fan strip screws", "Fan strip on", "M4 threaded into the strip"),
    ("Brace pivot screws", "Gantry braces", "M8 into the braces' end taps (80/20 30-7059)"),
    ("Brace pivot screws", "Gantry portal diagonals", "M8 into the portal diagonals' end taps (decision 18, 117 EB)"),
    ("Gantry knee braces, back", "Gantry uprights", "g5b's 30-2570 bolted to the post"),
    ("Gantry knee braces, back", "Gantry cross-beam", "g5b's 30-2570 bolted under the cross-beam"),
    ("Back knee brace screws", "Back knee brace T-nuts", "screws threaded into the T-nuts"),
    ("Front-post foot screws", "Gantry uprights", "M12 into the post's end tap"),
    ("Front-post foot screws", "Bench top", "#10 wood screws into the bench"),
    ("Front-post foot screws", "T-slot base", "M6 into the rail's T-nuts"),
    ("Front-post feet", "Gantry uprights", "post on its foot"),
    ("Front-post feet", "T-slot base", "foot bolted to the front base rail"),
    ("Cube O-rings", "Cube ", "where Ideal Vacuum's assembly P109184 draws it: through the boss's root"),
    ("Cube O-rings", "Ideal Vacuum 12", "pressed into the frame's lead-in"),
    ("Door hinge screws", "Cube ", "screws in the plates' 1/4-20 taps"),
    ("Door hinge screws", "Door hinges", "screws through the leaves"),
    ("Door quick knobs", "Door quick-knob studs", "the star on its stud"),
    ("Door quick-knob studs", "Ideal Vacuum 12", "studs in the frame's taps"),
    ("Cube plate screws", "Ideal Vacuum 12", "screws in the frame's taps"),
    ("KF-25 bulkhead U-clamps", "Cube ", "#10 screws in the plate's taps"),
    ("KF-25 bulkhead U-clamps", "KF-25 ports", "the clamp on the flange"),
    ("KF-25 ports", "Cube ", "the centering ring on the port's face"),
    ("Box mounting screws", "Saginaw", "through the back's mounting holes"),
    ("Box mounting screws", "T-slot base", "M6 into the support rails' T-nuts"),
    ("Fiber supports: M6 button heads", "Fiber supports: 13117 T-nuts", "screws threaded into the T-nuts"),
] + __import__("mp_model").JOINTS          # #349: the stages', piston's and recoater's real parts (vendor/motion-powder)
JOINTS += M.GV.JOINTS       # #351: the gas, vacuum and O2 parts' threads, stubs, KF joints and bodies (gv_model.py)
JOINTS += __import__("ft_doser").JOINTS   # #363: the doser line's own contacts (FT-1's planned upgrade, build(doser=True))
JOINTS += M.FIX.JOINTS       # #409: the fixturing's bolts, anchors, plates and brackets (ef_fixture.py)


def joint(a, b):
    for x, y, why in JOINTS:
        if (x in a and y in b) or (x in b and y in a):
            return why
    return None


joint = __import__("ft_electrical").with_joints(joint)   # #352: a bought part's own bodies and its designed contacts


def bb_overlap(a, b, pad=0.0):
    return not (a.xmax + pad < b.xmin or b.xmax + pad < a.xmin or a.ymax + pad < b.ymin or b.ymax + pad < a.ymin
                or a.zmax + pad < b.zmin or b.zmax + pad < a.zmin)


def common_volume(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:          # noqa: BLE001  (an OCC failure is reported, not hidden)
        return float("nan")


def interference(parts):
    clashes, contacts = [], []
    bbs = [p.shape.BoundingBox() for p in parts]
    for i, j in itertools.combinations(range(len(parts)), 2):
        if not bb_overlap(bbs[i], bbs[j]):
            continue
        a, b = parts[i], parts[j]
        v = common_volume(a.shape, b.shape)
        if not (v > VOL_TOL or v != v):
            continue
        why = joint(a.name, b.name)
        row = dict(a=a.name, b=b.name, volume_mm3=round(v, 1) if v == v else "OCC failed")
        if why:
            contacts.append({**row, "why": why})
        else:
            clashes.append(row)
    return clashes, contacts


BEAM_OK = ("Window, ", "Cover slide", "LINOS", "Camera port window",
           "Water-cooled beam dump")           # #348: S2's beam stop, from the maker's CAD (Ø80 x 140, aperture up)


def beam_check(state, parts, bed=None):
    cone = M.beam_cone(state, 0.0, None, bed)
    cbb = cone.BoundingBox()
    hits, near = [], []
    for p in parts:
        bb = p.shape.BoundingBox()
        if not bb_overlap(cbb, bb, pad=25.0) or any(k in p.name for k in BEAM_OK):
            continue
        v = common_volume(cone, p.shape)
        if v > VOL_TOL and not p.name.startswith(("Substrate", "Well block")):
            hits.append(dict(part=p.name, volume_mm3=round(v, 1)))
        else:
            try:
                d = cone.distance(p.shape)
            except Exception:  # noqa: BLE001
                d = float("nan")
            near.append(dict(part=p.name, clearance_mm=round(d, 2)))
    near.sort(key=lambda r: r["clearance_mm"])
    return hits, near


def aperture_rows(state):
    """The round apertures on the beam path below the head: (name, height above the bed, center (x, y), clear radius).
    #348 adds the LINOS lens's own: its Ø70 entrance (datasheet) and the Ø104 ring round its protective glass."""
    L = M.levels(state)
    dz = L["dz"]
    wx, wy = M.window_centre(state)
    csx, csy = M.cs_centre(state)
    tx, ty = M.tube_centre(state)
    z_w0 = L["roof_out"] + 2 - dz                                     # window's lower face, above the bed
    if state == "FT-1V":
        sp_in = P["tube_spigot"][0] - 1.5
        rows = (("window ring ledge / flange (Ø44)", z_w0, (wx, wy), 22.0),
                ("window top", z_w0 + P["window_t"], (wx, wy), 22.0),
                ("cover slide holder (Ø44)", P["cs_z"], (csx, csy), P["cs_id"] / 2),
                ("beam tube lower spigot (Ø50)", L["roof_out"] + 16 - dz, (tx, ty), sp_in),
                ("beam tube upper spigot (Ø50)", L["lens_bot"] - 10 - P["tube_spigot"][1] - dz, (tx, ty), sp_in))
    else:
        W3 = P["win_t3"]
        hr = W3["window"][1] + 2.5
        sp_in = W3["spigot"][0] - 1.5
        sp_lo = W3["spigot_lo"][0] - 1.5
        rows = (("door bore (Ø94)", L["roof_in"] - dz, (wx, wy), W3["door_bore_r"]),
                ("inner clamp ring (Ø90)", L["roof_in"] - 6 - dz, (wx, wy), W3["ring_ir"]),
                ("window ring ledge (Ø90)", z_w0, (wx, wy), W3["ring_ir"]),
                ("window clear aperture (Ø90)", z_w0 + W3["window"][1], (wx, wy), W3["ca"] / 2),
                (f"window flange, lower face (Ø{2 * W3['flange_ir']:g} about the tube)", L["roof_out"] + hr - dz, (tx, ty),
                 W3["flange_ir"]),
                (f"window flange, upper face (Ø{2 * W3['flange_ir']:g} about the tube)", L["roof_out"] + hr + 6 - dz, (tx, ty),
                 W3["flange_ir"]),
                (f"cover slide holder (Ø{W3['cs_id']:g})", P["cs_z"] - 4.5, (csx, csy), W3["cs_id"] / 2),
                (f"cover slide holder top (Ø{W3['cs_id']:g})", L["roof_in"] - 6 - dz, (csx, csy), W3["cs_id"] / 2),
                (f"beam tube lower spigot (Ø{2 * sp_lo:g})", L["roof_out"] + hr + 6 - dz + W3["spigot_lo"][1], (tx, ty), sp_lo),
                (f"beam tube upper spigot (Ø{2 * min(sp_in, W3['collar_ir']):g})",
                 L["lens_bot"] - 10 - W3["spigot"][1] - dz, (tx, ty), min(sp_in, W3["collar_ir"])),
                (f"lens collar floor ring (Ø{2 * W3['collar_ir']:g})", L["lens_bot"] - 10 - dz, (tx, ty), W3["collar_ir"]))
        if state == "S2":       # #348: the dump's Ø66.3 aperture (EKSMA 990-0820 on its 28 mm stand, MK-31), on the axis
            E = M.LO.EKS
            rows += ((f"dump aperture (Ø{E['ap']:g}, EKSMA 990-0820)", L["deck_top"] + E["stand"][1] + E["stand"][2] + E["L"] - dz,
                      (0.0, 0.0), E["ap"] / 2),)
    Ln, ax = M.LO.LIN, P["axis_off"]
    rows += ((f"LINOS exit: ring round the protective glass (Ø{Ln['ring_ap']:g})", L["lens_bot"] - dz, ax, Ln["ring_ap"] / 2),
             (f"LINOS entrance: clear aperture (Ø{Ln['ap']:g}, datasheet)", L["lens_top"] + Ln["nose"] - dz, ax, Ln["ap"] / 2))
    return rows


PIVOTS = (("cad", None), ("pivot_296", 296.0), ("pivot_439", 439.0))   # the CAD's and the process worker's range


def aperture_check(state, bed=None):
    """Clear radius left round the scanned-beam envelope (M.beam_need_r: the Ø40 cone, or for the T3 plate the lofted
    rectangle over the three blanks) at each aperture of the window stack, the beam tube and the lens, at the CAD's
    pivot and at the ends of the process worker's range (296-439 mm above the focus); a pivot below an aperture (inside
    or under the lens) is skipped for it."""
    out = {}
    piv0 = P["pivot"]
    for name, z, c, r_open in aperture_rows(state):
        need = {}
        for lab, piv in PIVOTS:
            piv = piv0 if piv is None else piv
            if piv <= z + 1.0:
                continue
            P["pivot"] = piv
            try:
                need[lab] = M.beam_need_r(state, z, c, bed)
            finally:
                P["pivot"] = piv0
        out[name] = dict(height_above_bed_mm=round(z, 1), opening_r_mm=r_open, need_r_mm=round(need["cad"], 2),
                         margin_mm=round(r_open - need["cad"], 2),
                         margin_over_pivot_range_mm=round(r_open - max(need.values()), 2))
    return out


def field_limits(state, bed=None):
    """#348 (E4): the largest round scan field, centered on the bed's field, that each aperture passes, at the CAD's
    pivot and over the process worker's range (pivots below the aperture skipped). Chief rays from the pivot on the lens
    axis to the field's edge, plus the converging beam's half-width, the glass below counted at t/n (M.air_height).
    The smallest is the field to set as the scan card's limit; the beds need Ø40, or the T3 blanks' 104 x 45 mm
    (Ø113 round their center)."""
    fr = M.field_rect(state, bed)
    fc = (0.0, 0.0) if fr is None else ((fr[0] + fr[1]) / 2, (fr[2] + fr[3]) / 2)
    need_d = P["field_d"] if fr is None else 2 * math.hypot((fr[1] - fr[0]) / 2, (fr[3] - fr[2]) / 2)
    ax, ay = P["axis_off"]
    out = {}
    for name, z, c, r_open in aperture_rows(state):
        h = M.air_height(state, z)
        w = P["beam_clip_w"] * P["beam_d"] / 2 * h / P["efl"] + 0.1
        lim = {}
        for lab, piv in PIVOTS:
            piv = P["pivot"] if piv is None else piv
            if piv <= z + 1.0:
                continue
            f = h / piv
            off = math.hypot(fc[0] + (ax - fc[0]) * f - c[0], fc[1] + (ay - fc[1]) * f - c[1])
            lim[lab] = 2 * (r_open - w - off) / (1 - f)
        out[name] = dict(height_above_bed_mm=round(z, 1), opening_d_mm=round(2 * r_open, 1),
                         field_d_max_mm=round(lim["cad"], 1), field_d_max_over_pivot_range_mm=round(min(lim.values()), 1),
                         bed_field_d_mm=round(need_d, 1))
    return out


FIBER_R_MIN = (100.0, 200.0)   # #348: IPG YLR-Series user guide P21-010078 p. 92: unstressed, stressed (mm)


def fiber_check():
    """#348: the process fiber's route in each state built so far (ft_model.FIBER): length, bends, and its smallest
    bend radius against IPG's minimum (100 mm laid without tension, 200 mm under tension)."""
    out = {}
    for st, f in M.FIBER.items():
        r = f["min_R"]
        out[st] = dict(length_mm=f["length_mm"], n_bends=len(f["bends"]), min_R_mm=r,
                       bends=[(round(b_["R"], 1), round(b_["deg"], 1)) for b_ in f["bends"]],
                       ok_unstressed=bool(r >= FIBER_R_MIN[0]), ok_stressed=bool(r >= FIBER_R_MIN[1]),
                       start=f["start"], end=f["end"], spare_at_5m_mm=f.get("spare_at_5m_mm"),
                       high_run_above_bench_mm=f.get("high_run_above_bench_mm"))
    return out


def recoater_sweep(state, n=13, bed=None):
    """Move the hopper over the stage's full travel (exact booleans at n positions): clashes and the smallest gaps."""
    rc = M.rc_of(state)
    half = rc["travel"] / 2
    statics = [p for p in M.build(state, hx=rc["x0"], bed=bed) if p.group != "recoater"]
    gaps, clashes = {}, []
    sbbs = [s.shape.BoundingBox() for s in statics]
    for k in range(n):
        hx = rc["x0"] - half + 2 * half * k / (n - 1)
        movers = [p for p in M.build(state, hx=hx, bed=bed) if p.group == "recoater"]
        for m_ in movers:
            mbb = m_.shape.BoundingBox()
            for s, sbb in zip(statics, sbbs):
                if not bb_overlap(mbb, sbb, pad=15.0):
                    continue
                if joint(m_.name, s.name):
                    continue
                if ("Well block" in s.name or "Substrate" in s.name) and ("cord" in m_.name or "Hopper" in m_.name):
                    v = common_volume(m_.shape, s.shape)
                    if v > VOL_TOL:
                        clashes.append(dict(hx=round(hx, 1), mover=m_.name, part=s.name, volume_mm3=round(v, 1)))
                    continue
                v = common_volume(m_.shape, s.shape)
                if v > VOL_TOL:
                    clashes.append(dict(hx=round(hx, 1), mover=m_.name, part=s.name, volume_mm3=round(v, 1)))
                    continue
                d = m_.shape.distance(s.shape)
                key = (m_.name, s.name)
                if key not in gaps or d < gaps[key][0]:
                    gaps[key] = (d, hx)
    rows = [dict(mover=a, part=b, min_gap_mm=round(d, 2), at_hx=round(x, 1)) for (a, b), (d, x) in gaps.items()]
    rows.sort(key=lambda r: r["min_gap_mm"])
    return clashes, rows


def travel_needed(state="FT-1V", bed=None):
    """Hopper centre positions at the two parks and the stage travel they need. Ø40: both parks clear of the (offset)
    beam envelope at the hopper's top, the right one also puts the blade 1.5 mm into the overflow slot. T3: the hopper
    waits at the right park while lasing (clear of the scanned rectangle at its lowest point, z 2, and the blade 1.5 mm
    into the slot); the left park starts the dose 8 mm left of the plate (the hopper overhangs the plate's end there,
    with the laser off)."""
    rc = M.rc_of(state)
    lo, hi = rc["x0"] - rc["travel"] / 2, rc["x0"] + rc["travel"] / 2
    margin = 3.0
    if M.bed_of(state, bed) == "t3":
        hl = M.T3["hopper"][0]
        x0e, x1e, _, _ = M.beam_rect(state, 2.0, bed)
        right = max(x1e + margin + hl / 2, M.T3["ovf_x"][0] + 1.5 + 2.0 + hl / 2)
        left = M.T3["c"][0] - M.T3["plate"][0] / 2 - 8.0
        r = None
    else:
        hl = P["hopper"][0]
        z_top = P["hopper"][2] + 13.0                      # vibrator top above the bed
        r = M.beam_radius(z_top)
        cx = M.beam_centre(z_top)[0]
        left = cx - (r + margin + max(hl / 2, 5.0))
        blade_x = lambda hx: hx - hl / 2 - 2.0             # noqa: E731  cord centre
        right = max(cx + r + margin + hl / 2 + 4.0, P["ovf_x"][0] + 1.5 - blade_x(0.0))
    return dict(stage=rc["stage"], bed=M.bed_of(state, bed), beam_r_at_hopper_top_mm=r and round(r, 2),
                left_park=round(left, 1), right_park=round(right, 1), travel_needed_mm=round(right - left, 1),
                stage_travel_mm=rc["travel"], travel_range=(round(lo, 1), round(hi, 1)),
                spare_left_mm=round(left - lo, 1), spare_right_mm=round(hi - right, 1))


def piston_checks(state, piston="zaber"):
    res = {}
    for pz in (P["pz_bot"], P["pz_top"]):
        parts = M.build(state, pz=pz, piston=piston)
        by = {p.name: p for p in parts}
        movers = [p for p in parts if p.group == "piston"]
        statics = [p for p in parts if p.group != "piston"]
        clash = []
        for m_ in movers:
            mbb = m_.shape.BoundingBox()
            for s in statics:
                if not bb_overlap(mbb, s.shape.BoundingBox()) or joint(m_.name, s.name):
                    continue
                v = common_volume(m_.shape, s.shape)
                if v > VOL_TOL:
                    clash.append(dict(mover=m_.name, part=s.name, volume_mm3=round(v, 1)))
        hp = by["Heater plate Ø39.8 x 28 (MK-04)" if "Heater plate Ø39.8 x 28 (MK-04)" in by else
                [n for n in by if n.startswith("Heater plate")][0]].shape.BoundingBox()
        deck = [p for p in parts if p.name.startswith("Deck plate")][0].shape.BoundingBox()
        blk = by["Rod-end block: clamp, lead pocket, AE face (MK-15)"].shape.BoundingBox()
        gland = by["Rod gland plate, 2 O-rings (MK-07)"].shape.BoundingBox()
        res[f"pz={pz:+.0f}"] = dict(clashes=clash, plate_bottom_above_deck_mm=round(hp.zmin - deck.zmax, 2),
                                    block_top_below_gland_mm=round(gland.zmin - blk.zmax, 2),
                                    rope_inside_bore=bool(pz - P["sub_t"] - 7 - P["rope"] > -P["well"][2]))
    rod = [p for p in M.build(state, piston=piston) if p.name.startswith("Piston rod")][0].shape.BoundingBox()
    res["rod_length_mm"] = round(rod.zlen, 1)
    res["stage_stroke_used_mm"] = P["pz_top"] - P["pz_bot"]
    res["stage_travel_mm"] = P["vs_travel"] if piston == "zaber" else VEN.MTS["travel"]
    a_rod = math.pi / 4 * (P["rod_od"] / 1000) ** 2
    res["atm_force_on_rod_N"] = round(101325 * a_rod, 1)
    return res


# --------------------------------------------------------------------------------------------------
# Mesh sweep with python-fcl
# --------------------------------------------------------------------------------------------------
def _mesh(shape, tol=0.4):
    vs, ts = shape.tessellate(tol, 0.3)
    if not ts:
        return None
    return np.array([(v.x, v.y, v.z) for v in vs], float), np.array(ts, np.int32)


def _bvh(V_, F_):
    import fcl
    g = fcl.BVHModel()
    g.beginModel(len(V_), len(F_))
    g.addSubModel(np.ascontiguousarray(V_, np.float64), np.ascontiguousarray(F_, np.int32))
    g.endModel()
    return g


def _rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


def fcl_sweep(statics, movers, poses, label, skip=lambda m, s: False):
    """movers: list of Part at the reference pose; poses: list of (value, R 3x3, t 3) applied to the movers. Returns
    per-pair minimum distance and the poses where a pair is in contact (excluding designed contacts)."""
    import fcl
    st = []
    for s in statics:
        m = _mesh(s.shape)
        if m is None:
            continue
        st.append((s, fcl.CollisionObject(_bvh(*m), fcl.Transform()), m[0].min(0), m[0].max(0)))
    mv = []
    for p in movers:
        m = _mesh(p.shape)
        if m is not None:
            mv.append((p, _bvh(*m), m[0]))
    best, hits = {}, []
    for val, R, t in poses:
        tf = fcl.Transform(R, t)
        for p, g, Vm in mv:
            Vw = Vm @ R.T + t
            lo, hi = Vw.min(0) - 30.0, Vw.max(0) + 30.0
            o = fcl.CollisionObject(g, tf)
            for s, so, slo, shi in st:
                if np.any(hi < slo) or np.any(shi < lo) or skip(p, s) or joint(p.name, s.name):
                    continue
                req, res = fcl.CollisionRequest(), fcl.CollisionResult()
                if fcl.collide(o, so, req, res):
                    hits.append(dict(pose=round(val, 2), mover=p.name, part=s.name))
                    key = (p.name, s.name)
                    best[key] = (0.0, val)
                    continue
                d = fcl.distance(o, so, fcl.DistanceRequest(), fcl.DistanceResult())
                key = (p.name, s.name)
                if key not in best or d < best[key][0]:
                    best[key] = (d, val)
    rows = [dict(sweep=label, mover=a, part=b, min_dist_mm=round(d, 2), at=round(v, 2)) for (a, b), (d, v) in best.items()]
    rows.sort(key=lambda r: r["min_dist_mm"])
    return rows, hits


def mesh_sweeps(state):
    """Recoater over its full travel (2.5 mm steps), piston over its stroke (1 mm), with python-fcl."""
    out = {}
    rc = M.rc_of(state)
    half = rc["travel"] / 2
    ref = M.build(state, hx=rc["x0"], pz=0.0)
    statics = [p for p in ref if p.group != "recoater"]
    movers = [p for p in ref if p.group == "recoater" and "rolling loop" not in p.name]   # #349: not rigid
    poses = [(dx, np.eye(3), np.array([dx, 0.0, 0.0])) for dx in np.arange(-half, half + 1e-6, 2.5)]
    skip_r = lambda m, s: ("cord" in m.name and ("Well block" in s.name or "Substrate" in s.name))  # noqa: E731
    rows, hits = fcl_sweep(statics, movers, poses, "recoater", skip_r)
    out["recoater"] = dict(poses=len(poses), contacts=hits[:20], n_contacts=len(hits), nearest=rows[:10])
    ref = M.build(state, pz=0.0)                    # hopper parked while the plate moves
    statics = [p for p in ref if p.group != "piston"]
    movers = [p for p in ref if p.group == "piston"]
    poses = [(dz_, np.eye(3), np.array([0.0, 0.0, dz_])) for dz_ in np.arange(P["pz_bot"], P["pz_top"] + 1e-6, 1.0)]
    # the stage's own lift: its platform is a mover; the fixed body is static (they slide by design)
    rows, hits = fcl_sweep(statics, movers, poses, "piston")
    out["piston"] = dict(poses=len(poses), contacts=hits[:20], n_contacts=len(hits), nearest=rows[:10])
    return out


def tube_removal(state="FT-1", travel=60.0, step=2.0):
    """The beam tube's centre section split in the y-z plane through its axis; each half-shell slid straight out
    sideways (-x, +x) with no lift against every fixed part (python-fcl), 0.2 mm off its end faces so that sliding on
    the flange is not counted: contacts and the nearest parts. The spigots sit inside the bore, so they must not hold
    a half-shell."""
    parts = M.build(state)
    sec = [p for p in parts if p.name.startswith("Beam tube centre section")][0]
    tx, ty = M.tube_centre(state)
    ax = P["tube_split"]["cube" if state == "FT-1V" else "box"]
    bb = sec.shape.BoundingBox()
    statics = [p for p in parts if p is not sec and not p.name.startswith(("Surface thermocouples", "Bench top"))]
    out = {"slide_axis": ax}
    for sgn, lab in ((-1, f"-{ax} half-shell"), (1, f"+{ax} half-shell")):
        lo, hi = (bb.xmin - 1, bb.xmax + 1) if ax == "x" else (bb.ymin - 1, bb.ymax + 1)
        c = tx if ax == "x" else ty
        a0, a1 = (c, hi) if sgn > 0 else (lo, c)
        cut = (M.box(a0, a1, bb.ymin - 1, bb.ymax + 1, bb.zmin + 0.2, bb.zmax - 0.2) if ax == "x" else
               M.box(bb.xmin - 1, bb.xmax + 1, a0, a1, bb.zmin + 0.2, bb.zmax - 0.2))
        half = sec.shape.intersect(cut)
        mover = M.Part(f"Tube section {lab}", half, sec.color)
        vec = np.array([1.0, 0.0, 0.0]) if ax == "x" else np.array([0.0, 1.0, 0.0])
        poses = [(d, np.eye(3), sgn * d * vec) for d in np.arange(0.0, travel + 1e-6, step)]
        rows, hits = fcl_sweep(statics, [mover], poses, "tube")
        hb = half.BoundingBox()
        width = hb.xlen if ax == "x" else hb.ylen
        first = min(h["pose"] for h in hits) if hits else None
        free = travel if first is None else max(0.0, first - step)
        out[lab] = dict(poses=len(poses), travel_mm=travel, n_contacts=len(hits), contacts=hits[:6],
                        first_contact_at_mm=first, free_mm=round(free, 1), half_width_mm=round(width, 1),
                        clear=bool(free >= width + 5.0),     # slid past its own width: off the bore and the collar
                        nearest=[{k: v for k, v in r.items() if k != "sweep"} for r in rows[:4]])
    out["section_length_mm"] = round(bb.zlen, 1)
    return out


def removal_numbers():
    """What has to move before the box comes off the frame (FT-1 -> FT-1V), from the model's levels."""
    L = M.levels("FT-1")
    parts = M.build("FT-1", pz=P["pz_top"])
    rod = [p for p in parts if p.name.startswith("Piston rod")][0].shape.BoundingBox()
    blk = [p for p in parts if p.name.startswith("Rod-end block")][0].shape.BoundingBox()
    gl = [p for p in parts if p.name.startswith("Rod gland plate")][0].shape.BoundingBox()
    rail_top = L["under"]
    Lc = M.levels("FT-1V")
    return dict(gland_bottom_below_rail_tops_mm=round(rail_top - gl.zmin, 1),
                rod_in_rod_end_block_mm=round(blk.zmax - rod.zmin, 1),
                rod_length_box_mm=round(rod.zlen, 1), rod_length_cube_mm=round(rod.zlen + Lc["dz"], 1),
                rod_bottom_below_block_top_at_pz_top_mm=round(0.0 - rod.zmin, 1),
                lift_to_free_rod_from_bore_mm=round(0.0 - rod.zmin + 2.0, 1),
                block_top_below_gland_at_pz_top_mm=round(gl.zmin - blk.zmax, 1),
                block_top_below_gland_at_pz_bot_mm=round(gl.zmin - blk.zmax + (P["pz_top"] - P["pz_bot"]), 1))


DOOR_GROUP = M.DOOR_GROUP


def door_swing(state="FT-1", max_deg=90, step=1.0, camera=True):
    """The box door (lid) and everything on it rotated about the concealed hinges' axis (est.: the door's back top
    edge), with the beam tube's centre section removed; the first angle at which anything on the door touches a fixed
    part, and what. camera=False: the layer camera unclipped from its post first."""
    parts = M.build(state)
    y_h, z_h = M.door_hinge(state)
    door = [p for p in parts if p.name.startswith(DOOR_GROUP) and (camera or not p.name.startswith("Layer camera"))]
    skip_names = ("Beam tube centre section", "Surface thermocouples", "Concealed hinges", "Poured-in-place", "Saginaw",
                  "Lid interlock", "Bench top", "Layer camera",
                  # #364 second resume: the patches' IM-K-F sockets and their extension cables hang on the patches'
                  # leads (skipped above), so they go with the lid and the tube, or flex; counted as fixed, they
                  # stopped the lid at 1 deg
                  "Thermocouple socket, Labfacility IM-K-F, on the window ring patch",
                  "Thermocouple socket, Labfacility IM-K-F, on the beam tube patch",
                  "Type K extension cable, window ring patch", "Type K extension cable, beam tube patch")
    statics = [p for p in parts if p not in door and not p.name.startswith(skip_names)]
    pivot = np.array([0.0, y_h, z_h])
    poses = []
    for k in range(0, int(max_deg / step) + 1):
        R = _rot_x(-math.radians(k * step))
        poses.append((k * step, R, pivot - R @ pivot))
    rows, hits = fcl_sweep(statics, door, poses, "door")
    first = None
    if hits:
        a0 = min(h["pose"] for h in hits)
        first = dict(angle_deg=float(a0), contacts=[h for h in hits if h["pose"] == a0][:6])
    last = (first["angle_deg"] - step) if first else max_deg
    return dict(hinge_axis_y=round(y_h, 1), hinge_axis_z=round(z_h, 1), camera_on_door=camera, first_contact=first,
                last_free_deg=last, front_edge_rise_mm=round(VEN.SAG["door"][1] * math.sin(math.radians(last)), 1))



# FT-1's hand swap of the bed (PR 339 §10.6: each block with its own nozzle and collector, swapped with its hopper; the
# rod and gland stay at the Ø40's center). The plate-and-rod assembly is one piece: its leads are potted in the rod.
PLATE_GROUP = ("Substrate", "Heater plate", "Fiberglass rope wiper", "Fibreglass rope wiper", "Plate heater",
               "Dowel pins", "Substrate screws", "Plate thermocouple", "Piston rod", "Potted lead plug")
BLOCK_GROUP = ("Well block", "Well-block heaters", "Well-block thermocouple", "Slot nozzle", "Exhaust collector",
               "PEEK base plate", "Deflector pin", "Porous strip", "Ø25 sleeve")
UNDONE = (("Slot nozzle", "Argon feed tube"), ("Exhaust collector", "Exhaust branches"),
          ("Exhaust collector", "Exhaust hose"),                     # fittings undone before the block comes out
          ("Well block", "Macor standoffs"), ("Ø25 sleeve", "Macor standoffs"),     # seated: apart after the first step
          ("Well block", "Exhaust hose"))   # the Ø40's hose starts on the collector's back face, flush with the block's


def _path_poses(legs, step=2.0):
    """Straight legs [(axis, signed length), ...] walked in turn: (distance along the path, I, offset)."""
    poses, off, s_ = [], np.zeros(3), 0.0
    poses.append((0.0, np.eye(3), off.copy()))
    for ax, length in legs:
        v = np.zeros(3)
        v["xyz".index(ax)] = math.copysign(1.0, length)
        n = int(round(abs(length) / step))
        for _ in range(n):
            off = off + v * step
            s_ += step
            poses.append((s_, np.eye(3), off.copy()))
    return poses


def _swap_leg(parts, movers, legs, label, skip_names=(), step=2.0):
    statics = [p for p in parts if p not in movers and not p.name.startswith(skip_names)]
    skip = lambda m, st: any(m.name.startswith(a) and st.name.startswith(b) for a, b in UNDONE)  # noqa: E731
    poses = _path_poses(legs, step)
    rows, hits = fcl_sweep(statics, movers, poses, label, skip)
    first = min(h["pose"] for h in hits) if hits else None
    return dict(legs=[f"{ax} {ln:+.0f}" for ax, ln in legs], poses=len(poses), n_contacts=len(hits),
                first_contact_at_mm=first, contacts=[h for h in hits if h["pose"] == first][:6] if hits else [],
                nearest=[{k: v for k, v in r.items() if k != "sweep"} for r in rows[:5]])


def bed_swap(beds=("t3", "d40", "d25"), step=2.0):
    """FT-1's bed swapped by hand, each bed taken out in the order it would be (python-fcl, 2 mm steps; door open to
    P['door_open_deg'], the beam tube's center section off, as for tube_removal and door_swing):
    1. the plate-and-rod assembly at the top of its stroke, pigtail unplugged at the rod-end block and the clamp loose,
       lifted straight up until the rod's end is 2 mm over the block top (the pigtail's wires follow it up through the
       gland, as in the FT-1 -> FT-1V steps);
    2. with the hopper set off its carriage (it swaps with the bed) and the feed tube and exhaust branches undone at the
       nozzle and the collector (on the T3 block, the exhaust lines' SS-810-6-6 reducing unions taken off the
       collector's port stubs, #363: the merged model's stubs sit inside them): the block with its nozzle, collector, heaters and TC lifted 60 mm, moved forward
       (-y) until its front is 10 mm off the box's front wall, then lifted until its underside clears the box's rim
       by 5 mm. Its leads are unplugged at the wall and travel with it. The Ø25 sleeve is screwed under the Ø40 block,
       so it comes out with that block. Putting a bed in is the same path backward."""
    L = M.levels("FT-1")
    out = {}
    skip_plate = ("Lead pigtail", "Lead terminal block", "Rod-end block", "Rod clamp screw", "AE sensor",
                  "X-VSR20A platform", "Bench top", "Surface thermocouples")
    for bed in beds:
        parts = M.build("FT-1", pz=P["pz_top"], lid_open=True, bed=bed)
        plate = [p for p in parts if p.group == "piston" and p.name.startswith(PLATE_GROUP)]
        rod = [p for p in plate if p.name.startswith("Piston rod")][0].shape.BoundingBox()
        lift = math.ceil((0.0 - rod.zmin + 2.0) / step) * step
        r_pl = _swap_leg(parts, plate, [("z", lift)], f"{bed} plate", skip_plate, step)
        rest = [p for p in parts if p not in plate]
        blk = [p for p in rest if p.name.startswith(BLOCK_GROUP) and p.group != "piston"
               # #364 second resume: the T3 cartridges' leads (drawn at their sizes since #363) are flexible, unplugged at
               # the terminal block and drawn out with the block; as rigid movers they caught the argon feed tube 12 mm up
               and not p.name.startswith("Well-block heaters: leads")]
        rest = [p for p in rest if p.group != "recoater" or p.name.startswith(("Zaber", "X-LSM carriage"))]
        bb = blk[0].shape.BoundingBox()
        for p in blk[1:]:
            bb = bb.add(p.shape.BoundingBox())
        body = [p for p in rest if p.name.startswith("Saginaw") and p.name.endswith("(body)")][0]
        y_in = body.shape.BoundingBox().ymin + VEN.SAG["t"]             # the front wall's inner face
        y_open = (body.shape.BoundingBox().ymin                         # the door opening's front edge: the real
                  + (M.EFS.S["W"] - M.EFS.S["open"][0]) / 2)            # box's 241.3 mm collar (#350), not the old 22 mm lip
        fwd = max(0.0, math.floor((bb.ymin - (y_open + 5.0)) / step) * step)
        up1 = 60.0
        up2 = math.ceil((L["rim"] + 5.0 - (bb.zmin + up1)) / step) * step
        legs = [("z", up1)] + ([("y", -fwd)] if fwd > 0 else []) + [("z", up2)]
        skip_b = ("Bench top", "Surface thermocouples", "Well-block heater and TC leads", "Well-block heaters: leads",
                  "Exhaust line, right: SS-810-6-6", "Exhaust line, left: SS-810-6-6")   # the unions come off the stubs
        r_bk = _swap_leg(rest, blk, legs, f"{bed} block", skip_b, step)
        r_bk2 = _swap_leg(rest, blk, legs, f"{bed} block, holder off", skip_b + ("Cover-slide holder", "Cover slide"),
                          step)
        out[bed] = dict(plate=dict(r_pl, movers=[p.name for p in plate], rod_end_below_block_top_mm=round(-rod.zmin, 1)),
                        block=dict(r_bk, movers=[p.name for p in blk], block_bbox_mm=[round(v, 1) for v in (
                            bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], front_wall_inner_y=round(y_in, 1),
                            opening_front_y=round(y_open, 1), forward_mm=fwd, rim_z=round(L["rim"], 1)),
                        block_holder_off=r_bk2)
        print(f"bed swap {bed}: plate {r_pl['n_contacts']} contacts over {lift:.0f} mm; block "
              f"{r_bk['n_contacts']} contacts on {legs} (first at {r_bk['first_contact_at_mm']}); with the holder off "
              f"{r_bk2['n_contacts']} (first at {r_bk2['first_contact_at_mm']})", flush=True)
    return out

# --------------------------------------------------------------------------------------------------
# Sight lines (trimesh ray casting)
# --------------------------------------------------------------------------------------------------
def _scene_mesh(parts, exclude):
    import trimesh
    ms = []
    for p in parts:
        if any(k in p.name for k in exclude):
            continue
        m = _mesh(p.shape, 0.6)
        if m is not None:
            ms.append(trimesh.Trimesh(vertices=m[0], faces=m[1], process=False))
    return trimesh.util.concatenate(ms)


def _plate_points(n_r=6, n_t=24, r=19.0):
    pts = [(0.0, 0.0)]
    for i in range(1, n_r + 1):
        rr = r * i / n_r
        for j in range(int(n_t * i / n_r) + 4):
            a = 2 * math.pi * j / (int(n_t * i / n_r) + 4)
            pts.append((rr * math.cos(a), rr * math.sin(a)))
    return pts


def _visible(mesh, pts, target):
    origins = np.array(pts, float)
    d = np.array(target, float) - origins
    L_ = np.linalg.norm(d, axis=1)
    dirs = d / L_[:, None]
    origins = origins + dirs * 0.3
    locs, idx, _ = mesh.ray.intersects_location(origins, dirs, multiple_hits=False)
    blocked = np.zeros(len(pts), bool)
    for loc, i in zip(locs, idx):
        if np.linalg.norm(loc - origins[i]) < L_[i] - 1.0:
            blocked[i] = True
    return 1.0 - blocked.mean(), blocked


def _rect_points(x0, x1, y0, y1, nx=21, ny=9):
    return [(x0 + (x1 - x0) * i / (nx - 1), y0 + (y1 - y0) * j / (ny - 1)) for i in range(nx) for j in range(ny)]


def sight_lines(state, bed=None):
    """Fraction of the plate the camera sees and each light reaches (Ø40: Ø38 sampled; T3: the blanks' 104 x 45
    outline on a 21 x 9 grid), with the hopper at both parks (T3: at the right park only, where it waits while
    lasing; its left park overhangs the plate's end)."""
    out = {}
    L = M.levels(state)
    zb = L["dz"]
    tr = travel_needed(state, bed)
    cam = M.camera_geometry(state, bed)
    pupil = tuple(cam["W"][i] + cam.get("pupil_s", 30.0) * cam["u"][i] for i in range(3))   # the lens's entrance pupil
    lights = M.light_geometry(state)
    t3 = M.bed_of(state, bed) == "t3"
    pts = [(x, y, zb) for (x, y) in (_rect_points(*M.field_rect(state, bed)) if t3 else _plate_points())]
    parks = (("right park", tr["right_park"]),) if t3 else (("right park", P["hx_default"]),
                                                           ("left park", tr["left_park"] - 2.0))
    for park, hx in parks:
        parts = M.build(state, hx=hx, bed=bed)
        mesh = _scene_mesh(parts, ("Window, ", "Cover slide", "Camera port window", "Substrate", "Layer camera",
                                   "Raking light", "Light port ring", "Bench top"))
        f_cam, _ = _visible(mesh, pts, pupil)
        row = dict(camera_sees_pct=round(100 * f_cam, 1))
        for k, lg in lights.items():
            src = lg.get("src") or tuple(lg["port_in"][i] + 30.0 * lg["u"][i] for i in range(3))
            f, _ = _visible(mesh, pts, src)
            row[f"{k}_lights_pct"] = round(100 * f, 1)
        out[f"hopper at the {park} (hx {hx:.1f})"] = row
    return out


def camera_numbers(state, bed=None):
    c = M.camera_geometry(state, bed)
    N, coc = 2.8, 2 * 1.55e-3                       # f/2.8, two pixels
    m = c["m"]
    dof = 2 * N * coc * (1 + m) / m ** 2
    span = 40.0
    if M.bed_of(state, bed) == "t3":                # the blanks' outline seen along the camera's tilt direction
        x0, x1, y0, y1 = M.field_rect(state, bed)
        h = M._unit((c["u"][0], c["u"][1], 0.0))
        proj = [x * h[0] + y * h[1] for x in (x0, x1) for y in (y0, y1)]
        span = max(proj) - min(proj)
    depth = span * math.sin(math.radians(c["tilt_deg"]))
    airy = 1.22 * 0.55e-3 * N / m * 1000             # Rayleigh radius at 550 nm, referred to the plate, um
    return dict(lens_f_mm=c["f_mm"], port_xy=[round(v, 1) for v in c["W"][:2]], tilt_deg=round(c["tilt_deg"], 1),
                distance_mm=round(c["dist_mm"], 1),
                um_per_px_across=round(c["um_px_across"], 1), um_per_px_along=round(c["um_px_along"], 1),
                field_mm=[round(v, 1) for v in c["field_mm"]], scheimpflug_deg=round(c["scheimpflug_deg"], 2),
                dof_mm_f2_8=round(dof, 2), plate_depth_range_mm=round(depth, 1), rayleigh_um_f2_8=round(airy, 1),
                video_2028x1520_40fps_um_px=round(c["um_px_across"] * 2, 1))


# --------------------------------------------------------------------------------------------------
# Fit, gas, purge, heat
# --------------------------------------------------------------------------------------------------
def fit_checks():
    L_box, L_cube = M.levels("FT-1"), M.levels("FT-1V")
    ext = VEN.x_lsm100_extent()
    ext150 = VEN.x_lsm_extent("X-LSM150B-E03")
    xc, yc = P["deck_c"]
    dx0, dx1 = P["deck_box"]
    bx = P["box_in"][0]
    x150 = M.RC150["x0"]
    out = dict(deck_box_mm=(round(dx1 - dx0, 1), P["deck"][1]), deck_cube_mm=P["deck"],
               box_inside_mm=[round(v, 1) for v in P["box_in"]],
               box_door_opening_mm=[M.EFS.S["open"][1], M.EFS.S["open"][0]],   # x, y: the collar's inside (#350,
               box_door_opening_old_est_mm=[round(v, 1) for v in VEN.saginaw_16el1208sslp()["opening"]],   # Saginaw's STEP)
               box_deck_to_walls_mm=[round(dx0 - (xc - bx / 2), 1), round((xc + bx / 2) - dx1, 1),
                                     round((P["box_in"][1] - P["deck"][1]) / 2, 1)],
               x_lsm150b_inside_box_deck_mm=[round(x150 + ext150[0] - dx0, 1), round(dx1 - (x150 + ext150[1]), 1)],
               cube_inside_mm=round(P["cube_in"], 1), cube_face_opening_mm_est=P["cube_open"],
               deck_through_opening_margin_mm=round(P["cube_open"] - max(P["deck"]), 1),
               cube_opening_needed_mm=round(max(P["deck"]) + 2.0, 1),
               lesker_bx1212s_inside_mm=304.8, deck_in_lesker_margin_mm=round((304.8 - max(P["deck"])) / 2, 1))
    ow, ol = M.EFS.S["open"]                     # #350: the box's deck through the door's collar (y across 241.3)
    out["box_deck_flat_through_door"] = (dx1 - dx0) <= ol - 2.0 and P["deck"][1] <= ow - 2.0
    out["box_deck_over_door_width_mm"] = round(P["deck"][1] - ow, 1)
    out["box_deck_tilt_to_pass_deg"] = next((a_ for a_ in range(91) if P["deck"][1] * math.cos(math.radians(a_))
                                             + P["deck_t"] * math.sin(math.radians(a_)) <= ow - 2.0), None)
    stages = {"X-LSM150B-E03 (FT-1)": ext150[1] - ext150[0], "X-LSM100B-E03 (FT-1V)": ext[1] - ext[0],
              "X-LSQ075B-E01 (rejected)": VEN.LSQ["X-LSQ075B-E01"][0],
              "X-LSQ150B-E01 (rejected)": VEN.LSQ["X-LSQ150B-E01"][0]}
    for k, v in stages.items():
        out[f"{k}_length_mm"] = round(v, 2)
        out[f"{k}_fits_cube_deck"] = v <= P["deck"][0]
        out[f"{k}_fits_cube_inside"] = v <= P["cube_in"] - 2 * 5.0
    for name, st in (("box", "FT-1"), ("cube", "FT-1V")):
        parts = M.build(st)
        w = [p for p in parts if p.name.startswith("Window, ")][0].shape.BoundingBox()
        out[f"window_{name}"] = [p.name for p in parts if p.name.startswith("Window, ")][0]
        L = M.levels(st)
        h = w.zmin - L["dz"]
        d = P["beam_d"] * h / P["efl"]
        out[f"window_above_bed_{name}_mm"] = round(h, 1)
        out[f"beam_at_window_{name}_mm"] = round(d, 2)
        out[f"window_irradiance_{name}_kW_cm2_at_400W"] = round(400 / (math.pi / 4 * (d / 10) ** 2) / 1000, 1)
        out[f"cover_slide_above_bed_{name}_mm"] = P["cs_z"]
    parts = M.build("FT-1V")
    cas = [p for p in parts if p.sub in ("cassette", "recoater") or p.name.startswith(("Slot nozzle", "Exhaust collector"))]
    top = max(p.shape.BoundingBox().zmax for p in cas)
    out["cassette_height_above_floor_mm"] = round(top - L_cube["floor_top"], 1)
    out["cube_inside_height_mm"] = round(L_cube["roof_in"] - L_cube["floor_top"], 1)
    out["box_inside_height_mm"] = round(L_box["roof_in"] - L_box["floor_top"], 1)
    out["head_top_above_bed_box_mm"] = round(L_box["head_bot"] + P["head"][2], 1)
    out["head_top_above_bed_cube_mm"] = round(L_cube["head_bot"] + P["head"][2] - L_cube["dz"], 1)
    for size, head in (("M3", 6.0), ("M2.5", 5.0), ("M2", 4.0)):
        r = 15.0 + head / 2
        out[f"substrate_{size}_head_outer_r_mm"] = round(r + head / 2, 2)
        out[f"substrate_{size}_fits"] = r + head / 2 <= P["plate_d"] / 2
    out["plate_heater_holes_mm"] = f"2 x Ø{P['heater_hole'][0]} x {P['heater_hole'][1]} deep in a {P['hp_t']} mm plate"
    return out


def inside_volume(state, parts):
    """Gas volume: the enclosure's inside less the parts (or their parts) inside it."""
    L = M.levels(state)
    xc, yc = P["deck_c"]
    if state == "FT-1V":
        s = P["cube_in"] / 2
        region = M.box(xc - s, xc + s, yc - s, yc + s, L["floor_top"], L["roof_in"])
        frame = [p for p in parts if p.name.startswith("Ideal Vacuum 12")][0].shape
        region = region.cut(frame)
        vendor = 22.6e6
    else:
        bx, by, _ = P["box_in"]
        rim = L["rim"]
        dx, dy = VEN.SAG["door"]
        region = M.box(xc - bx / 2, xc + bx / 2, yc - by / 2, yc + by / 2, L["floor_top"], rim)
        g = VEN.SAG["gasket"][0] + 4.0
        region = region.fuse(M.box(xc - dx / 2 + g, xc + dx / 2 - g, yc - dy / 2 + g, yc + dy / 2 - g, rim, L["roof_in"]))
        lip = VEN.SAG["lip"]
        region = region.cut(M.box(xc - bx / 2, xc + bx / 2, yc - by / 2, yc + by / 2, rim - P["box_t"], rim).cut(
            M.box(xc - bx / 2 + lip, xc + bx / 2 - lip, yc - by / 2 + lip, yc + by / 2 - lip, rim - 3, rim + 1)))
        vendor = None
    v_in = region.Volume()
    rbb = region.BoundingBox()
    v_parts = 0.0
    skip = ("Ideal Vacuum 12", "Saginaw", "Box door", "Poured-in-place", "Cube ")
    for p in parts:
        if any(k in p.name for k in skip):
            continue
        if not bb_overlap(rbb, p.shape.BoundingBox()):
            continue
        v_parts += common_volume(region, p.shape)
    return dict(inside_L=round(v_in / 1e6, 2), vendor_L=vendor and vendor / 1e6, parts_inside_L=round(v_parts / 1e6, 2),
                gas_L=round((v_in - v_parts) / 1e6, 2))


def purge_table(gas):
    """Flow purge (box) and pump-purge (cube) from the measured gas volumes (estimates as marked)."""
    rows = []
    air = 209_000
    # #493: through G9's diffuser low on one wall, with the nozzle off and the door-top vent open, the purge CFD (R3.3 on
    # CAD v2, analysis/out/cfd/results.md; isothermal, leak-free) beats perfect mixing: 3.1 / ~4.9 min to 1000 / 100 ppm
    # against 6.4 / 9.1 min well mixed. Expected = that ratio x this volume's perfect mixing; perfect mixing is the slow
    # end. It replaces the 2-5x perfect mixing that came before the CFD.
    cfd = {1000: 3.1 / 6.4, 100: 4.9 / 9.1}
    for st in ("FT-0", "FT-1"):
        V_ = gas[st]["gas_L"]
        for tgt in (1000, 100):
            n = math.log(air / tgt)
            ideal = n * V_ / 20.0
            rows.append(dict(state=st, method="flow purge at 20 L/min", target_ppm=tgt,
                             minutes=f"{cfd[tgt] * ideal:.1f} expected (purge CFD), {ideal:.1f} well mixed",
                             argon_L=f"{20 * cfd[tgt] * ideal:.0f}-{n * V_:.0f}"))
    V_ = gas["FT-1V"]["gas_L"]
    S = 1.0            # L/s effective pump speed through the KF-25 hose (estimate: McMaster 4396K21 class)
    for pb_mbar in (1.0, 5.0):
        for tgt in (100, 10):
            n = math.ceil(math.log(air / tgt) / math.log(1013 / pb_mbar))
            t_pump = V_ / S * math.log(1013 / pb_mbar) / 60
            mins = n * (t_pump + 1.0)
            rows.append(dict(state="FT-1V", method=f"pump to {pb_mbar:g} mbar, backfill argon", target_ppm=tgt,
                             minutes=f"{n} cycles x ({t_pump:.1f} min pump + ~1 min fill) = {mins:.0f}",
                             argon_L=f"{n * V_:.0f}"))
    return rows


def heat_table():
    """Enclosure air rise for the same heat load as fast_track.py (heater load + laser), by enclosure area."""
    sys.path.insert(0, str(HERE.parent))
    import fast_track as F
    h = F.heat()
    q = h["heater_load_W"]
    lo, hi = (float(x) for x in h["laser_avg_W"].split("-"))
    o = P["box_out"]
    box_a = 2 * (o[0] * o[1] + o[0] * o[2] + o[1] * o[2]) / 1e6
    cube_a = 6 * ((P["cube_frame"] + 2 * (P["cube_plate_t"] - P["cube_boss"])) / 1000) ** 2
    rows = []
    for name, a in (("box (FT-0, FT-1)", box_a), ("cube (FT-1V)", cube_a)):
        for hb, lab in ((F.H_BOX_STILL, "still air"), (F.H_BOX_FAN, "fan")):
            r = [(q + w) / (hb * a) for w in (lo, hi)]
            rows.append(dict(enclosure=name, area_m2=round(a, 3), cooling=lab, rise_K=f"{r[0]:.0f}-{r[1]:.0f}",
                             air_C=f"{F.T_AMB + r[1]:.0f}", stage_limit_C=F.STAGE_MAX_C))
    return rows


def md_table(rows):
    if not rows:
        return "none\n"
    cols = list(rows[0])
    return ("| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
            + "".join("| " + " | ".join(str(r[c]) for c in cols) + " |\n" for r in rows))


PARTIAL = os.environ.get("FT_CHECKS_PARTIAL", "checks-partial.json")   # #364: one file per lane


def main():
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    only = sys.argv[1:]
    if only == ["fit"]:                         # the fit table into an existing full run's outputs (#350)
        res = json.loads((OUT / "checks.json").read_text())
        res["fit"] = fit_checks()
        (OUT / "checks.json").write_text(json.dumps(res, indent=1, default=str))
        write_md(res)
        print(f"updated the fit table in out/checks.json, out/checks.md in {time.time() - t0:.0f} s")
        return
    if only == ["hopper"]:                      # #413: the hopper's dose into an existing full run's outputs (~1 min)
        res = json.loads((OUT / "checks.json").read_text())
        res["hopper"] = hopper_dose()
        (OUT / "checks.json").write_text(json.dumps(res, indent=1, default=str))
        write_md(res)
        print("\n".join(hopper_md(res["hopper"])))
        print(f"{'OK' if res['hopper']['ok'] else 'FAILED'}: the hopper's dose in out/checks.json, out/checks.md "
              f"in {time.time() - t0:.0f} s")
        if not res["hopper"]["ok"]:
            sys.exit(1)
        return
    if only[:1] == ["hopper-gaps"]:             # #413: the re-cut hopper's gaps in FT-1 (Ø40, Ø25) and FT-1V (~1 h)
        sts = [(a, None if b in ("", "None") else b) for a, b in (x.split(":") for x in only[1:])] or None
        hopper_gaps(*([sts] if sts else []), out=OUT / "hopper-gaps.json")
        return
    if only == ["bedswap"]:                     # add the bed swap to an existing full run's outputs
        res = json.loads((OUT / "checks.json").read_text())
        res["bed_swap"] = bed_swap()
        (OUT / "checks.json").write_text(json.dumps(res, indent=1, default=str))
        write_md(res)
        print(f"added the bed swap to out/checks.json, out/checks.md in {time.time() - t0:.0f} s")
        return
    if only == ["swaps"]:                       # #363: redo the bed swap and the tube removal into a full run's outputs
        res = json.loads((OUT / "checks.json").read_text())
        res["bed_swap"] = bed_swap()
        res["tube_removal"] = {st: tube_removal(st) for st in ("FT-1", "FT-1V")}
        (OUT / "checks.json").write_text(json.dumps(res, indent=1, default=str))
        write_md(res)
        print(f"redid the bed swap and the tube removal in out/checks.json, out/checks.md in {time.time() - t0:.0f} s")
        return
    if only[:1] == ["merge"]:                   # #363: a partial run's states (python ft_checks.py FT-1V) into the full run
        res = json.loads((OUT / "checks.json").read_text())   # #364: merge [file ...]: several lanes' partial files
        for fn in (only[1:] or [PARTIAL]):
            part = json.loads((OUT / fn).read_text())
            for k, v in part["states"].items():
                res["states"].setdefault(k, {}).update(v)
            for k, v in part.get("gas_vacuum", {}).items():
                res.setdefault("gas_vacuum", {})[k] = v
            for k, v in part.get("fiber", {}).items():   # #363: the process fiber's route in each state the partial built
                res.setdefault("fiber", {})[k] = v
            res.setdefault("merged", []).append(dict(file=fn, states=list(part["states"]), at=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
                                                     runtime_s=part.get("runtime_s")))
            print(f"merged {', '.join(part['states'])} from out/{fn} into out/checks.json, out/checks.md")
        (OUT / "checks.json").write_text(json.dumps(res, indent=1, default=str))
        write_md(res)
        return
    if only == ["tail"]:                        # #364: the full run's sweeps and tables, into an existing full run's
        res = json.loads((OUT / "checks.json").read_text())   # outputs, while the states run in other lanes
        gas = {}
        for st in ("FT-0", "FT-1", "FT-1V"):
            gas[st] = inside_volume(st, M.build(st))
        res["gantry"] = P["gantry"]
        _tail(res, gas, t0)
        return
    if only[:1] == ["tail-part"] and len(only) == 2 and only[1] in TAIL_PARTS:   # #364 second resume: one of the
        st_, top = _tail_part(only[1])          # tail's five parts, so they run in parallel lanes
        (OUT / f"tail-{only[1]}.json").write_text(json.dumps(dict(part=only[1], states=st_, top=top,
                                                                  runtime_s=round(time.time() - t0),
                                                                  finished=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())),
                                                             indent=1, default=str))
        print(f"wrote out/tail-{only[1]}.json in {time.time() - t0:.0f} s")
        return
    if only == ["tail-merge"]:                  # #364 second resume: the parts that finished, into out/checks.json
        res = json.loads((OUT / "checks.json").read_text())
        done = []
        for p in sorted(OUT.glob("tail-*.json")):
            part = json.loads(p.read_text())
            for k, v in part["states"].items():
                res["states"].setdefault(k, {}).update(v)
            res.update(part["top"])
            done.append(dict(part=part["part"], runtime_s=part["runtime_s"], finished=part["finished"]))
        res["tail_parts"] = dict(merged=done, missing=sorted(set(TAIL_PARTS) - {d["part"] for d in done}),
                                 note="a missing part's numbers are the previous full run's")
        (OUT / "checks.json").write_text(json.dumps(res, indent=1, default=str))
        write_md(res)
        print(f"merged {[d['part'] for d in done]} into out/checks.json, out/checks.md; missing "
              f"{res['tail_parts']['missing']}")
        return
    if only == ["apertures"]:                   # #348: redo the apertures and field limits (they need no parts)
        res = json.loads((OUT / "checks.json").read_text())
        for st, bed in (("S2", None), ("FT-1", None), ("FT-1V", None), ("FT-1", "d40")):
            k = st if bed is None else f"{st} (bed {bed})"
            res["states"][k]["apertures"] = aperture_check(st, bed)
            res["states"][k]["field_limits"] = field_limits(st, bed)
        (OUT / "checks.json").write_text(json.dumps(res, indent=1, default=str))
        write_md(res)
        print(f"redid the apertures and field limits in out/checks.json, out/checks.md in {time.time() - t0:.0f} s")
        return
    res = dict(gantry=P["gantry"], states={})
    gas = {}
    runs = [(s, "zaber", None) for s in M.STATES] + [("FT-1", "thorlabs", None), ("FT-1", "zaber", "d40"),
                                                     ("FT-1", "zaber", "d25")]
    if only:
        runs = [r for r in runs if r[0] in only]
    keys = [k for k in os.environ.get("FT_CHECKS_KEYS", "").split("|") if k]   # #364: exact result keys, e.g.
    if keys:                                    # FT_CHECKS_KEYS="FT-1 (bed d40)" FT-1: one build of a state at a time
        runs = [r for r in runs if ((r[0] if r[2] is None else f"{r[0]} (bed {r[2]})") if r[1] == "zaber"
                                    else f"{r[0]} (Thorlabs piston)") in keys]
    for st, pist, bed in runs:
        key = (st if bed is None else f"{st} (bed {bed})") if pist == "zaber" else f"{st} (Thorlabs piston)"
        parts = M.build(st, piston=pist, bed=bed)
        clashes, contacts = interference(parts)
        hits, near = beam_check(st, parts, bed) if st != "S1" else ([], [])
        res["states"][key] = dict(n_parts=len(parts), clashes=clashes, contacts=contacts, beam_hits=hits,
                                  beam_nearest=near[:8])
        if M.GV.LAST and pist == "zaber":            # #351: the gas and vacuum lines drawn in this build
            res.setdefault("gas_vacuum", {})[key] = GVC.check(parts, list(M.GV.LAST))
        if st in ("FT-0", "FT-1", "FT-1V") and pist == "zaber" and bed is None:
            gas[st] = inside_volume(st, parts)
        print(f"{key}: {len(parts)} parts, {len(clashes)} clashes, {len(contacts)} designed contacts, "
              f"{len(hits)} beam hits ({time.time() - t0:.0f} s)", flush=True)
    res["fiber"] = fiber_check()
    print("fiber", {k: (v["length_mm"], v["min_R_mm"]) for k, v in res["fiber"].items()}, flush=True)
    if only:
        res["runtime_s"] = round(time.time() - t0)
        (OUT / PARTIAL).write_text(json.dumps(res, indent=1, default=str))
        return
    _tail(res, gas, t0)


TAIL_PARTS = ("ft1", "ft1v", "d40", "d25", "rest")


def _tail_part(part):
    """One of _tail's five parts, the same calls in the same order (#364 second resume): ft1 (the apertures and field
    limits, then FT-1's recoater sweep, piston, fcl sweeps and sight lines), ft1v (the same for FT-1V), d40 and d25
    (FT-1's recoater sweep on that bed; d40's sight lines; d25 also the Thorlabs piston and FT-0's sight lines), rest
    (tube removal, door swing, bed swap, camera, travel, fit, gas, purge and heat). Returns (states, top-level keys).
    On a 4-vCPU runner with the parts in parallel, a recoater sweep took about 7 min a position (13 of them)."""
    st_, top = {}, {}
    S = lambda k: st_.setdefault(k, {})        # noqa: E731
    if part == "ft1":
        for st, bed in (("S2", None), ("FT-1", None), ("FT-1V", None), ("FT-1", "d40")):
            k = st if bed is None else f"{st} (bed {bed})"
            S(k)["apertures"] = aperture_check(st, bed)
            S(k)["field_limits"] = field_limits(st, bed)
    if part in ("ft1", "ft1v"):
        st = "FT-1" if part == "ft1" else "FT-1V"
        c, g = recoater_sweep(st)
        S(st)["recoater_clashes"] = c
        S(st)["recoater_gaps"] = g[:10]
        S(st)["piston"] = piston_checks(st)
        S(st)["mesh"] = mesh_sweeps(st)
        S(st)["sight"] = sight_lines(st)
    if part in ("d40", "d25"):
        k = f"FT-1 (bed {part})"
        c, g = recoater_sweep("FT-1", bed=part)
        S(k)["recoater_clashes"] = c
        S(k)["recoater_gaps"] = g[:10]
        S(k)["sight"] = sight_lines("FT-1", part) if part == "d40" else {}
        if part == "d25":
            S("FT-1 (Thorlabs piston)")["piston"] = piston_checks("FT-1", "thorlabs")
            S("FT-0")["sight"] = sight_lines("FT-0")
    if part == "rest":
        top["tube_removal"] = {st: tube_removal(st) for st in ("FT-1", "FT-1V")}
        top["removal"] = removal_numbers()
        top["door"] = door_swing("FT-1")
        top["door_no_camera"] = door_swing("FT-1", camera=False)
        top["bed_swap"] = bed_swap()
        top["camera"] = {st: camera_numbers(st) for st in ("FT-0", "FT-1", "FT-1V")}
        top["travel"] = {"FT-1": travel_needed("FT-1"), "FT-1 (bed d40)": travel_needed("FT-1", "d40"),
                         "FT-1V": travel_needed("FT-1V")}
        top["fit"] = fit_checks()
        top["hopper"] = hopper_dose()           # #413
        gas = {st: inside_volume(st, M.build(st)) for st in ("FT-0", "FT-1", "FT-1V")}
        top.update(gantry=P["gantry"], gas=gas, purge=purge_table(gas), heat=heat_table())
    return st_, top


def _tail(res, gas, t0):
    """The full run after its states: apertures and field limits, the sweeps, the swaps and the tables; writes
    out/checks.json and out/checks.md (#364: split out so that `python ft_checks.py tail` can run it on its own)."""
    for st in ("S2", "FT-1", "FT-1V"):
        res["states"][st]["apertures"] = aperture_check(st)
        res["states"][st]["field_limits"] = field_limits(st)
    res["states"]["FT-1 (bed d40)"]["apertures"] = aperture_check("FT-1", "d40")
    res["states"]["FT-1 (bed d40)"]["field_limits"] = field_limits("FT-1", "d40")
    for st in ("FT-1", "FT-1V"):
        c, g = recoater_sweep(st)
        res["states"][st]["recoater_clashes"] = c
        res["states"][st]["recoater_gaps"] = g[:10]
        res["states"][st]["piston"] = piston_checks(st)
        res["states"][st]["mesh"] = mesh_sweeps(st)
        res["states"][st]["sight"] = sight_lines(st)
        print(f"{st}: recoater sweep {len(c)} clashes; fcl {res['states'][st]['mesh']['recoater']['n_contacts']} / "
              f"{res['states'][st]['mesh']['piston']['n_contacts']} contacts ({time.time() - t0:.0f} s)", flush=True)
    for bed in ("d40", "d25"):                  # the hand-swapped beds under the X-LSM150B: the sweep and the piston
        k = f"FT-1 (bed {bed})"
        c, g = recoater_sweep("FT-1", bed=bed)
        res["states"][k]["recoater_clashes"] = c
        res["states"][k]["recoater_gaps"] = g[:10]
        res["states"][k]["sight"] = sight_lines("FT-1", bed) if bed == "d40" else {}
        print(f"{k}: recoater sweep {len(c)} clashes ({time.time() - t0:.0f} s)", flush=True)
    res["states"]["FT-1 (Thorlabs piston)"]["piston"] = piston_checks("FT-1", "thorlabs")
    res["states"]["FT-0"]["sight"] = sight_lines("FT-0")
    res["tube_removal"] = {st: tube_removal(st) for st in ("FT-1", "FT-1V")}
    res["removal"] = removal_numbers()
    print("tube removal", {k: sum(h["n_contacts"] for n, h in v.items() if n.endswith("half-shell"))
                           for k, v in res["tube_removal"].items()}, flush=True)
    res["door"] = door_swing("FT-1")
    res["door_no_camera"] = door_swing("FT-1", camera=False)
    print("door swing", res["door"]["last_free_deg"], flush=True)
    res["bed_swap"] = bed_swap()
    res["camera"] = {st: camera_numbers(st) for st in ("FT-0", "FT-1", "FT-1V")}
    res["travel"] = {"FT-1": travel_needed("FT-1"), "FT-1 (bed d40)": travel_needed("FT-1", "d40"),
                     "FT-1V": travel_needed("FT-1V")}
    res["fit"] = fit_checks()
    res["hopper"] = hopper_dose()               # #413: the hopper's slit, the dosing sequence and the DEM's doses
    res["gas"] = gas
    res["purge"] = purge_table(gas)
    res["heat"] = heat_table()
    res["runtime_s"] = round(time.time() - t0)
    (OUT / "checks.json").write_text(json.dumps(res, indent=1, default=str))
    write_md(res)
    print(f"wrote out/checks.json, out/checks.md in {time.time() - t0:.0f} s")


def write_md(res):
    g = res.get("gantry", P["gantry"])
    md = ["# Checks on the fast-track model (`ft_checks.py`)", "",
          f"Generated from `ft_model.py` with the gantry `P['gantry'] = \"{g}\"`"
          + (" (the g3 frame: the head's far face held from both cross-beams, the default since round 3, 2026-11-28)."
             if g.endswith("_g3") else "."),
          "The stages are drawn from Zaber's and Thorlabs' STEP files, the head and lens from their makers' drawings",
          "(`ft_vendor.py`, `out/vendor-verify.json`); the laser, fiber, collimator, the head's connectors and input stack,",
          "the lens and the dump from drawings, datasheets and the sellers' photos (`vendor/laser-optics/lo_parts.py`, #348);",
          "the box, the cube, the T-slot frame and the interlocks from their makers' STEP files and drawings",
          "(`vendor/enclosure-frame/`, #350); each subsystem's grades are in its `FIDELITY.md`; other bought parts are",
          "envelopes (sizes marked in `ft_model.P`). A clash with an envelope means 'check the maker's drawing'.", ""]
    md += ["## 1. Interference and the beam, by state", "",
           "| State | Parts | Clashes | Designed contacts | Beam envelope hits | Nearest parts to the beam (mm) |",
           "|---|---:|---:|---:|---:|---|"]
    for st, r in res["states"].items():
        near = ", ".join(f"{n['part'].split(' (')[0]} {n['clearance_mm']}" for n in r["beam_nearest"][:4]) or "-"
        md.append(f"| {st} | {r['n_parts']} | {len(r['clashes'])} | {len(r['contacts'])} | {len(r['beam_hits'])} | {near} |")
    for st, r in res["states"].items():
        if r["clashes"] or r["beam_hits"]:
            md += ["", f"**{st} clashes:**", "", md_table(r["clashes"] + [dict(a="beam envelope", b=h["part"],
                                                                               volume_mm3=h["volume_mm3"])
                                                                          for h in r["beam_hits"]])]
    md += ["", "Designed contacts (FT-1):", "", md_table(res["states"]["FT-1"]["contacts"])]
    md += ["**Apertures round the scanned beam** (lens axis at (0, -30); envelope = chief rays from the mirrors, est. "
           f"{P['pivot']:.1f} mm above the bed, to the field, plus the beam's own half-width; the field is the T3 "
           "plate's three blanks (104 x 45 mm at (0, 8.5)) in the box states and the Ø40 in the cube and for the Ø40 "
           "swapped into FT-1; the last column takes the worst of the CAD's pivot and the process worker's 296-439 mm):",
           ""]
    rows = []
    for st in ("S2", "FT-1", "FT-1 (bed d40)", "FT-1V"):
        for k, v in res["states"][st]["apertures"].items():
            rows.append(dict(state=st, element=k, **v))
    md += [md_table(rows)]
    fl = [dict(state=st, element=k, **v) for st in ("S2", "FT-1", "FT-1 (bed d40)", "FT-1V")
          for k, v in res["states"][st].get("field_limits", {}).items()]
    if fl:
        lim = {}
        for r in fl:
            lim[r["state"]] = min(lim.get(r["state"], 1e9), r["field_d_max_over_pivot_range_mm"])
        md += ["", "**The scan field each aperture passes** (#348): the largest round field, centered on the bed's field, "
               "whose scanned beam clears each opening, at the CAD's pivot and over the 296-439 mm range (pivots below an "
               "opening skipped). The smallest in each state is the field to set as the scan card's limit: "
               + "; ".join(f"{k} Ø{v:g}" for k, v in lim.items())
               + ". Where the bed's own field is wider than that (FT-1's three blanks: corners at Ø113.3 round their "
               "center), it still passes as the rectangle it is (the aperture table above), so its limit there is that "
               "rectangle, not a circle. The LINOS lens's own field is 157 x 157 mm, so a command to its full field would "
               "put the beam on the window stack and the tube.", "", md_table(fl)]
    if res.get("fiber"):
        md += ["", f"**Process fiber** (#348): routed from the laser's rear strip to the collimator; IPG's minimum bend "
               f"radius is {FIBER_R_MIN[0]:g} mm laid without tension and {FIBER_R_MIN[1]:g} mm under tension "
               "(user guide P21-010078 p. 92):", "",
               md_table([dict(state=k, length_mm=v["length_mm"], bends=" ".join(f"R{r:g}/{d:g}°" for r, d in v["bends"]),
                              min_R_mm=v["min_R_mm"], unstressed_ok=v["ok_unstressed"], stressed_ok=v["ok_stressed"],
                              spare_at_5m_mm=v.get("spare_at_5m_mm"),
                              high_run_above_bench_mm=v.get("high_run_above_bench_mm"))
                         for k, v in res["fiber"].items()]), "",
               "The fiber's supports are drawn (#363 integration, parts.csv L12; `lo_parts.fiber_supports`): an 80/20 "
               "30-3030 mast on the bench top right of the laser, a boom along the high run and a drop beside the riser, "
               "with cushioned loop clamps on the riser (3) and the run (2). The spare is wound slack on a reel on the "
               "mast (inside R 162). See `vendor/laser-optics/out/keepouts.md` for the room behind the bench.", ""]
    md += ["## 2. Recoater and piston travel", "", "Hopper parks and the travel it needs (cassette frame, mm):", "",
           md_table([dict(case=k, **v) for k, v in res["travel"].items()])]
    for st in ("FT-1", "FT-1 (bed d40)", "FT-1 (bed d25)", "FT-1V"):
        r = res["states"][st]
        rc = M.rc_of(st.split(" (")[0])
        md += [f"**{st}**: the {rc['stage']}'s hopper swept over its {rc['travel']} mm (exact booleans, 13 positions), "
               f"{len(r['recoater_clashes'])} clashes. Smallest gaps:", "", md_table(r["recoater_gaps"][:6])]
    for st in ("FT-1", "FT-1V"):
        r = res["states"][st]
        pc = r["piston"]
        md += [f"Piston ({st}): rod {pc['rod_length_mm']} mm; stroke {pc['stage_stroke_used_mm']} of "
               f"{pc['stage_travel_mm']} mm; 1 atm on the rod = {pc['atm_force_on_rod_N']} N.", ""]
        md.append(md_table([dict(position=k, **{kk: (len(vv) if kk == "clashes" else vv) for kk, vv in v.items()})
                            for k, v in pc.items() if k.startswith("pz=")]))
    pc = res["states"]["FT-1 (Thorlabs piston)"]["piston"]
    md += ["Piston, Thorlabs MTS50/M-Z8 on end (FT-1):", "",
           md_table([dict(position=k, **{kk: (len(vv) if kk == "clashes" else vv) for kk, vv in v.items()})
                     for k, v in pc.items() if k.startswith("pz=")])]
    md += ["## 3. Mesh sweep with python-fcl", "",
           "Each moving group tessellated once (0.4 mm) and moved in fine steps against every static part's BVH mesh;",
           "designed contacts and the cord on the block top are left out.", ""]
    for st in ("FT-1", "FT-1V"):
        m = res["states"][st]["mesh"]
        for g in ("recoater", "piston"):
            md += [f"**{st}, {g}**: {m[g]['poses']} poses, {m[g]['n_contacts']} contacts. Nearest pairs:", "",
                   md_table([{k: v for k, v in r.items() if k != "sweep"} for r in m[g]["nearest"][:6]])]
    for key, lab in (("door", "with the layer camera on its post"), ("door_no_camera", "with the camera unclipped")):
        d = res[key]
        md += [f"**Box door (FT-1) opened about its hinges, {lab}** (the concealed hinges' L-pins, from Saginaw's STEP: y {d['hinge_axis_y']}, "
               f"z {d['hinge_axis_z']}; the beam tube's centre section off): free to **{d['last_free_deg']} deg**, the "
               f"front edge then {d['front_edge_rise_mm']} mm up.", ""]
        if d["first_contact"]:
            md += [f"First contact at {d['first_contact']['angle_deg']} deg:", "",
                   md_table([{k: v for k, v in c.items()} for c in d["first_contact"]["contacts"]])]
    tr = res["tube_removal"]
    md += ["**Beam tube's centre section, the two half-shells slid straight out sideways with no lift** (python-fcl, "
           "2 mm steps over 60 mm against every fixed part; both locating spigots are inside the bore, and the "
           "window-stack screws are countersunk flush). A half-shell is free to come away once it has slid its own "
           "width plus 5 mm (off the bore and the lens collar): `free_mm` is how far it slides before its first "
           "contact, `clear` says whether that is enough:", "",
           md_table([dict(state=st, half_shell=h, contacts=v[h]["n_contacts"], free_mm=v[h].get("free_mm"),
                          half_width_mm=v[h].get("half_width_mm"), clear=v[h].get("clear"),
                          first_contact=(v[h]["contacts"][0]["part"].split(" (")[0] if v[h]["contacts"] else ""),
                          section_length_mm=v["section_length_mm"],
                          nearest=", ".join(f"{n['part'].split(' (')[0]} {n['min_dist_mm']}" for n in v[h]["nearest"][:3]))
                     for st, v in tr.items() for h in v if h.endswith("half-shell")])]
    md += ["**Taking the box off the frame (FT-1 -> FT-1V)**, numbers from the model (plate at the top of its stroke):", "",
           md_table([dict(check=k, value=v) for k, v in res["removal"].items()])]
    if res.get("bed_swap"):
        md += ["**FT-1's bed swapped by hand (T3, Ø40, Ø25)** (python-fcl, 2 mm steps, door open to "
               f"{P['door_open_deg']:g} deg and the tube's center section off). Each bed comes out in this order; "
               "putting one in is the same path backward. (1) The plate-and-rod assembly at the top of its stroke, "
               "pigtail unplugged at the rod-end block and the clamp loose, lifted straight up until the rod's end is "
               "2 mm over the block top. (2) The hopper set off its carriage (it swaps with the bed), the feed tube and "
               "exhaust lines undone at the nozzle and collector, the block's leads unplugged at the wall; the block "
               "with its nozzle, collector, heaters and TC lifted 60 mm, moved forward to 5 mm behind the rim's lip, "
               "then lifted until its underside is 5 mm over the rim. The Ø25 sleeve is screwed under the Ø40 block "
               "and comes out with it.", ""]
        rows = []
        for bed, v in res["bed_swap"].items():
            for k, lab in (("plate", "plate and rod"), ("block", "block, holder on"),
                           ("block_holder_off", "block, cover-slide holder off")):
                x = v[k]
                c = x["contacts"][0] if x["contacts"] else None
                n = x["nearest"][0] if x["nearest"] else {}
                rows.append(dict(bed=bed, step=lab, path=", ".join(x["legs"]), contacts=x["n_contacts"],
                                 first_contact=(f"{c['mover']} / {c['part']} at {x['first_contact_at_mm']:g} mm"
                                                if c else "none"),
                                 nearest=(f"{n.get('mover', '')} / {n.get('part', '')}: {n.get('min_dist_mm', '')} mm"
                                          if n else "")))
        md += [md_table(rows)]
    md += ["## 4. Sight lines and the layer camera", "",
           "Rays from points on the plate (the Ø40: 133 points on Ø38; the T3 plate: 189 on the blanks' 104 x 45 mm "
           "outline) to the camera's lens front and to each light's port; a ray is blocked if it meets any part "
           "(windows, the camera and the lights themselves excluded).", ""]
    rows = []
    for st in ("FT-0", "FT-1", "FT-1 (bed d40)", "FT-1V"):
        for k, v in res["states"][st]["sight"].items():
            rows.append(dict(state=st, hopper=k, **v))
    md += [md_table(rows)]
    md += ["Camera (IMX477, 1.55 um pixels; f/2.8; circle of confusion two pixels):", "",
           md_table([dict(state=k, **v) for k, v in res["camera"].items()])]
    md += ["## 5. Fit", "", md_table([dict(check=k, value=v) for k, v in res["fit"].items()])]
    md += ["## 6. Gas volume from the model, and purging", "", md_table([dict(state=k, **v) for k, v in res["gas"].items()]),
           md_table(res["purge"]),
           "The flow purge's expected time is the purge CFD's (R3.3, through G9's low diffuser with the nozzle off; model) "
           "scaled to each volume, and well mixed is the slow end (issue 493). "
           "Pump speed (1 L/s effective) and base pressures are estimates; the floor is set by leaks, outgassing and the "
           "argon's own O2, which the analyzer measures.", ""]
    md += ["## 7. Enclosure air temperature (same load as `fast_track.py`)", "", md_table(res["heat"])]
    if "late_fixes" in res:
        lf = res["late_fixes"]
        md += ["## 8. Late fixes, re-checked separately", "",
               "Two parts changed while this run was going: the vibration motor moved onto the arm's top face (it sat "
               "5 mm into it), and the pump hose's end made vertical, onto the pump's inlet. Their pairs were recomputed "
               "in FT-1, FT-1V and the Thorlabs variant and are in the tables above; the beam check of FT-1 and FT-1V was "
               "repeated, and the motor was swept over the recoater's travel (21 positions, exact booleans):", "",
               md_table([dict(state=k, motor_in_arm_mm3=v["motor_in_arm_mm3"], motor_sweep_contacts=len(v["motor_sweep_hits"]),
                              motor_nearest_fixed_part=(f"{v['motor_nearest_static'][0]} mm, {v['motor_nearest_static'][1].split(' (')[0]}"
                                                        if v["motor_nearest_static"] else "-"),
                              clashes=v["clashes"], beam_hits=v["beam_hits"])
                         for k, v in lf.items() if isinstance(v, dict)]),
               f"Hose into the pump inlet: {lf.get('hose_into_pump_inlet_mm')} mm.", ""]
    md += GVC.md_section(res.get("gas_vacuum", {}))       # #351
    if res.get("hopper"):                                 # #413
        md += hopper_md(res["hopper"])
    md += [f"Run time {res['runtime_s']} s."]
    (OUT / "checks.md").write_text("\n".join(md) + "\n")


# --------------------------------------------------------------------------------------------------
# #413: the hopper's dose. Until #413 the Ø40's hopper (MK-08) had a 3.0 mm slot that kept running after the vibrator
# stopped (PR 355's DEM: ~6 g a stroke, 90-120 layers' worth; a full hopper lasted 7 strokes). The fix (issue 388's
# DEM): a 1.5 mm slit with its lips 1.0 mm up, dosed with the hopper parked. This check fails if the slit or the lips
# come back up, in the design or in the flat pattern as folded; if the Ø40 or the Ø25 bed stops dosing parked, or its
# pulse goes past what the DEM ran; or if a DEM run of an AlSi10Mg lot doses more than 3 layers' worth a stroke or
# is still running at the end of the stroke.
# --------------------------------------------------------------------------------------------------
HOPPER = dict(slit_mm=1.5, slit_tol_mm=0.2, lip_z_mm=1.0, lip_tol_mm=0.15, max_layers=3.0, free_layers=0.5,
              layer_um=30.0, packing=0.5, plate_d_mm={"d40": 39.8, "d25": 24.8},
              outlet_mm={"d40": 44.42, "d25": 30.0},       # the slit's length inside MK-08's end walls (46 - 2t, as
                                                           # PR 355's budget.py); the MK-29 inserts' 30
              layers_per_build=(250, 333),                 # a Ø40 build (configurations table, powder section)
              d25_load_g=15.0)                             # the Ø25 set's AlSi10Mg load (ft_model MADE MK-29), by volume
DEM_DIR = HERE.parent / "analysis" / "out" / "configurations" / "powder" / "dem"
CONTROL_CFG = HERE.parent / "control" / "ftctl" / "config.py"


def _lips(A, B, y0=0.0, z_top=4.0):
    """(slit, lips' lowest z) of a hopper from its walls A (at -x) and B (at +x), hopper frame (z up from the powder
    plane): the gap between the lips' tips and their lowest point, in a 2 mm slab across the slit at y0, below z_top"""
    slab = cq.Solid.makeBox(80.0, 2.0, z_top + 5.0, cq.Vector(-40.0, y0 - 1.0, -5.0))
    a, b = A.intersect(slab).BoundingBox(), B.intersect(slab).BoundingBox()
    return round(b.xmin - a.xmax, 3), round(min(a.zmin, b.zmin), 3)


def _control_cfg():
    """control/ftctl/config.py, loaded on its own (the package's hardware backends aren't needed)"""
    import importlib.util  # noqa: PLC0415
    spec = importlib.util.spec_from_file_location("ftctl_config_for_checks", CONTROL_CFG)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod                # dataclasses look the module up while building the classes
    spec.loader.exec_module(mod)
    return mod


def _dem_dose(r, pulse_s, bed, stroke_s):
    """one DEM run of the parked sequence read at a bed's pulse, outlet and plate (powder_slit_dem.dose_budget)"""
    sys.path.insert(0, str(HERE.parent / "analysis" / "configurations"))
    import powder_slit_dem as PSD  # noqa: PLC0415
    rho = r["rho_kg_m3"]
    full_g = r["powder_full_kg"] * 1e3 if bed == "d40" else HOPPER["d25_load_g"] * rho / 2680.0
    d = PSD.dose_budget(r, pulse_s, HOPPER["outlet_mm"][bed], HOPPER["plate_d_mm"][bed], full_g, stroke_s,
                        HOPPER["layer_um"], HOPPER["packing"], HOPPER["layers_per_build"])
    rd = lambda v, n=4: round(v, n)   # noqa: E731
    fill = d["layers_to_fill_overflow"]
    return dict(pulse_s=pulse_s, in_dem=d["in_dem"], dose_g=rd(d["dose_g"]), leak_g=rd(d["leak_g"]),
                layer_g=rd(d["layer_g"]), layers=rd(d["layers"], 2), leak_layers=rd(d["leak_layers"], 2),
                runon_layers=rd(d["runon_layers"], 2), fill_dribble_g=rd(d["fill_dribble_g"]), full_g=rd(full_g, 1),
                strokes_per_fill=d["strokes_per_fill"], refills=d["refills"],
                overflow_g=rd(d["overflow_g"]), layers_to_fill_overflow=None if fill is None else int(fill),
                stroke_rate_mg_mm_s=rd(d["stroke_rate_mg_mm_s"], 2))


def hopper_dose():
    """#413 (see the block comment above). Returns dict(ok, geometry, control, dem, notes)."""
    sys.path.insert(0, str(HERE / "vendor" / "motion-powder"))
    import mp_sheet  # noqa: PLC0415
    H = HOPPER
    res = dict(limits=H, geometry=[], control=[], dem=[], notes=[])

    def geo(name, slit, lip, ref):
        ok = abs(slit - H["slit_mm"]) <= H["slit_tol_mm"] and abs(lip - H["lip_z_mm"]) <= H["lip_tol_mm"]
        res["geometry"].append(dict(hopper=name, slit_mm=slit, lips_z_mm=lip, source=ref, ok=ok))

    geo("Ø40 (MK-08), the model's parameters", P["hopper_slit"], P["hopper_lip_z"], "ft_model.P hopper_slit, hopper_lip_z")
    for kind, mk in (("d40", "MK-08"), ("t3", "MK-28")):
        f = mp_sheet.fold(kind)
        geo(f"{'Ø40' if kind == 'd40' else 'T3'} ({mk}a/b), as designed", *_lips(f["A"], f["B"]),
            "vendor/motion-powder/mp_sheet.fold() (fab lip_fold)")
        step = HERE.parent / "flat" / "out" / "step"
        A = cq.importers.importStep(str(step / f"{mk}a.step")).val()
        B = cq.importers.importStep(str(step / f"{mk}b.step")).val()
        geo(f"{'Ø40' if kind == 'd40' else 'T3'} ({mk}a/b), the flat pattern folded", *_lips(A, B),
            f"flat/out/step/{mk}a.step, {mk}b.step (flat_b.py fold_wall)")

    cfg = _control_cfg()
    mo = cfg.Motion()
    runs = []
    for f in sorted(DEM_DIR.glob("hopper_*__d40_12V_slit0.0015_z_lip0.001_*t_off*.json")):
        r = json.loads(f.read_text())
        if "phases" in r and r["phases"].get("t_pulse_s"):
            runs.append((f.name, r))
    t_off_dem = min((r["phases"]["t_pulse_s"] for _, r in runs), default=None)
    for bed in ("t3", "d40", "d25"):
        m = mo.for_bed(bed)
        parked = m.choke_s is not None
        if bed == "t3":                         # #355/#363's moving pulse at the 1.5 mm slit; not part of #413's DEM
            ok = m.dose_s is not None
        else:
            ok = parked and m.dose_s is not None and t_off_dem is not None and m.dose_s <= t_off_dem + 1e-9
        res["control"].append(dict(bed=bed, dose_s=m.dose_s, choke_s=m.choke_s, parked=parked,
                                   dem_pulse_s=None if bed == "t3" else t_off_dem, ok=ok))
    if not runs:
        res["notes"].append(f"no DEM runs of the parked sequence in {DEM_DIR.relative_to(HERE.parent)}")
    for name, r in runs:
        lot = r.get("material_label", name)
        al = lot.startswith("AlSi10Mg")
        for bed in ("d40", "d25"):
            m = mo.for_bed(bed)
            span = abs(m.park_right_x - m.park_left_x)   # the spread and the return, vibrator off (trapezoid moves)
            stroke_s = sum(span / v + v / m.recoater_accel for v in (m.spread_speed, m.return_speed))
            d = _dem_dose(r, m.dose_s, bed, stroke_s)
            over = d["layers"] > H["max_layers"]
            runs_on = d["runon_layers"] > H["free_layers"]
            ok = not (over or runs_on) if al else True
            row = dict(lot=lot, bed=bed, rho_kg_m3=r["rho_kg_m3"], psd_scale=r.get("psd_scale"),
                       bond_number=round(r.get("bond_number_d50", 0.0), 2), file=name, **d, over=over,
                       runs_on=runs_on, ok=ok)
            res["dem"].append(row)
            if not al and over:
                res["notes"].append(f"{lot} on the {bed}: {d['layers']} layers' worth a stroke at the AlSi10Mg pulse "
                                    f"{m.dose_s} s ({d['leak_layers']} of them let out as the stroke drags the parked "
                                    "heap off the slit); see the run with no pulse below")
            if not al and runs_on:
                res["notes"].append(f"{lot} on the {bed}: the slit is still running at the end of the DEM's stroke "
                                    f"({d['runon_layers']} layers' worth over the rest of the stroke and the return)")
    res["nopulse"] = []                         # the vibrator off throughout: the bench calibration's free-flow test
    sys.path.insert(0, str(HERE.parent / "analysis" / "configurations"))
    import powder_slit_dem as PSD  # noqa: PLC0415
    for f in sorted(DEM_DIR.glob("hopper_*__d40_off_slit0.0015_z_lip0.001_*.json")):
        r = json.loads(f.read_text())
        if "phases" not in r:
            continue
        lot = r.get("material_label", f.name)
        al = lot.startswith("AlSi10Mg")
        for bed in ("d40", "d25"):
            m = mo.for_bed(bed)
            span = abs(m.park_right_x - m.park_left_x)
            stroke_s = sum(span / v + v / m.recoater_accel for v in (m.spread_speed, m.return_speed))
            a = PSD.stroke_alone(r, H["outlet_mm"][bed], H["plate_d_mm"][bed], stroke_s, H["layer_um"], H["packing"])
            free = a["layers"] > H["free_layers"]
            fill = a["layers_to_fill_overflow"]
            res["nopulse"].append(dict(lot=lot, bed=bed, parked_g=round(a["parked_g"], 4),
                                       stroke_g=round(a["stroke_g"], 4), per_stroke_g=round(a["per_stroke_g"], 4),
                                       layers=round(a["layers"], 2),
                                       parked_still_rate_mg_mm_s=round(a["parked_still_rate_mg_mm_s"], 2),
                                       layers_to_fill_overflow=None if fill is None else int(fill),
                                       runs_free=free, ok=not free if al else True, file=f.name))
            if free and not al:
                res["notes"].append(f"{lot} on the {bed}: with no pulse at all a stroke lets out {a['layers']:.1f} "
                                    "layers' worth (parked with the vibrator off, then the stroke), more than the "
                                    "calibration's half a layer: the pulse can't set its dose; fit the shutter "
                                    "(parts.csv M3s) for it")
    res["ok"] = (all(g["ok"] for g in res["geometry"]) and all(c["ok"] for c in res["control"]) and bool(runs)
                 and all(d["ok"] for d in res["dem"]) and all(d["ok"] for d in res["nopulse"]))
    return res


def hopper_gaps(states=(("FT-1", "d40"), ("FT-1V", None), ("FT-1", "d25")), out=None):
    """#413: the re-cut hopper's gaps to every static part near it (the lips came down from z 2.04 to 1.0): the
    hopper, its cord and clamp (and the Ø25's outlet inserts) at both parks, x -20, 0 and 20, against the parts within
    15 mm of them, with exact booleans. One state at a time, written to out (JSON) as each finishes."""
    res = json.loads(out.read_text()) if out and out.exists() else {}
    t0 = time.time()
    for state, bed in states:
        key = f"{state} {bed}"
        if key in res:
            continue
        rc = M.rc_of(state)
        half = rc["travel"] / 2
        statics = [p for p in M.build(state, hx=rc["x0"], bed=bed) if p.group != "recoater"]
        sbbs = [s_.shape.BoundingBox() for s_ in statics]
        rows, clashes = {}, []
        for hx in (rc["x0"] - half, -20.0, 0.0, 20.0, rc["x0"] + half):
            movers = [p for p in M.build(state, hx=hx, bed=bed) if p.group == "recoater"
                      and p.name.startswith(("Hopper", "Silicone", "Cord clamp"))]
            for m_ in movers:
                mbb = m_.shape.BoundingBox()
                for s_, sbb in zip(statics, sbbs):
                    if not bb_overlap(mbb, sbb, pad=15.0) or joint(m_.name, s_.name):
                        continue
                    v = common_volume(m_.shape, s_.shape)
                    if v > VOL_TOL:
                        clashes.append(dict(hx=hx, mover=m_.name, part=s_.name, volume_mm3=round(v, 2)))
                        continue
                    d = m_.shape.distance(s_.shape)
                    k = (m_.name, s_.name)
                    if k not in rows or d < rows[k][0]:
                        rows[k] = (d, hx)
        gl = sorted(([a, b, round(d, 2), x] for (a, b), (d, x) in rows.items()), key=lambda r: r[2])
        res[key] = dict(clashes=clashes, gaps=gl[:12], runtime_s=round(time.time() - t0))
        print(key, "clashes", clashes, flush=True)
        for g in gl[:8]:
            print("   ", g, flush=True)
        if out:
            out.write_text(json.dumps(res, indent=1))
    return res


def hopper_md(h):
    L = h["limits"]
    md = ["## 10. The hopper's dose (#413)", "",
          f"**{'OK' if h['ok'] else 'FAILED'}.** Until #413 the Ø40 hopper's 3.0 mm slot kept running after the "
          "vibrator stopped (PR 355's DEM: ~6 g a stroke, 90-120 layers' worth). This fails if a hopper's slit leaves "
          f"{L['slit_mm']} ± {L['slit_tol_mm']} mm or its lips leave {L['lip_z_mm']} ± {L['lip_tol_mm']} mm above the "
          "powder plane, if the Ø40 or Ø25 bed stops dosing parked or pulses longer than the DEM ran, or if an "
          f"AlSi10Mg lot's DEM dose is over {L['max_layers']:g} layers' worth a stroke ({L['layer_um']:g} µm, "
          f"packing {L['packing']}; the pulse, the choke and what the stroke drags out) or its slit is still running "
          f"at the end of the DEM's stroke, at a rate that would let out more than {L['free_layers']} of a layer over "
          "the rest of the stroke and the return.", "",
          md_table([dict(hopper=g["hopper"], slit_mm=g["slit_mm"], lips_z_mm=g["lips_z_mm"],
                         ok="yes" if g["ok"] else "**no**", source=g["source"]) for g in h["geometry"]]),
          md_table([dict(bed=c["bed"], pulse_s=c["dose_s"], choke_s=c["choke_s"],
                         parked="yes" if c["parked"] else "no (moving pulse, #355)", DEM_pulse_s=c["dem_pulse_s"],
                         ok="yes" if c["ok"] else "**no**") for c in h["control"]])]
    if h["dem"]:
        md += ["DEM (`analysis/configurations/powder_slit_dem.py`): the dose is what leaves the V from the pulse to the "
               "stage's start; the leak is the stroke's (the DEM's 0.3 s of it, then its last rate over the rest of "
               "the stroke and the return); the Ø25 reads the same runs over its 30 mm outlet at its own pulse "
               "(estimate). Strokes per fill: the full hopper over dose + leak. Overflow: all but a layer's worth "
               "goes to the Ø40's 12.3 cm³ overflow slot (the Ø25's too), at 1.40 g/cm³ for AlSi10Mg and x ρ / 2680 "
               "for 316L.", "",
               md_table([dict(lot=d["lot"], bed=d["bed"], pulse_s=d["pulse_s"], dose_g=d["dose_g"],
                              leak_g=d["leak_g"], layers=d["layers"], runon_layers=d["runon_layers"],
                              strokes_per_fill=d["strokes_per_fill"],
                              refills=f"{d['refills'][0]}-{d['refills'][1]}",
                              layers_to_fill_overflow=d["layers_to_fill_overflow"], ok="yes" if d["ok"] else "**no**")
                         for d in h["dem"]])]
    if h.get("nopulse"):
        md += ["A stroke with no pulse (the DEM's case `d40_off`: the vibrator off throughout, as the bench "
               "calibration's zero-pulse strokes): what runs out with the hopper parked and still, which the stroke "
               "drags off, plus what the stroke lets out. still_rate is the parked rate just before the stage starts "
               "(near 0: the slit had choked).", "",
               md_table([dict(lot=d["lot"], bed=d["bed"], parked_g=d["parked_g"], stroke_g=d["stroke_g"],
                              layers=d["layers"], still_rate_mg_mm_s=d["parked_still_rate_mg_mm_s"],
                              layers_to_fill_overflow=d["layers_to_fill_overflow"],
                              runs_free="**yes**" if d["runs_free"] else "no",
                              ok="yes" if d["ok"] else "**no**") for d in h["nopulse"]])]
    md += [f"- {n}" for n in h["notes"]] + ([""] if h["notes"] else [])
    return md


# --------------------------------------------------------------------------------------------------
# Round 3: the portal-braced gantries g4 / g4b (the joint FEA's "portals_braced" / "front_lower_back")
# --------------------------------------------------------------------------------------------------
PORTAL = "Gantry portal diagonals"


def front_gap_access(state="FT-0", pitches=(0.0, 30.0, 45.0), dx=4.0, dz=2.0, y0=-420.0):
    """The opened door's front gap seen from the front, with and without the portal diagonals. The door (the lid,
    hinged at the back) open to P['door_open_deg'] and the beam tube's centre section off (M.open_door). Straight
    lines (a forearm's axis) come from the front (y0) at a downward pitch and end 5 mm behind the opened door's front
    edge; each is indexed by (x, z) where it crosses the box's front-wall plane. A line is clear if it meets no part
    (trimesh ray casting, first hit). Returns per pitch the clear heights (perpendicular to the line) at the plate's x
    and the largest clear window of a given width, for the scene with the diagonals and without them (= g3)."""
    import trimesh
    parts = M.open_door(M.build(state), state)
    xc, yc = P["deck_c"]
    bx, by = P["box_out"][0], P["box_out"][1]
    y_w = yc - by / 2                                             # the box's front-wall outer face
    door = [p for p in parts if p.name.startswith("Box door")][0].shape.BoundingBox()
    d0 = [p for p in M.build(state) if p.name.startswith("Box door")][0].shape.BoundingBox()   # closed
    yh, zh = M.door_hinge(state)
    th = math.radians(P["door_open_deg"])
    z_edge = zh - (d0.ymin - yh) * math.sin(th) + (d0.zmin - zh) * math.cos(th)   # the open door's front lower edge
    y_end = door.ymin + 5.0
    x_in = (xc - bx / 2 + P["box_t"], xc + bx / 2 - P["box_t"])  # the gap's width: the body's inside
    xs = np.arange(x_in[0] + dx / 2, x_in[1], dx)
    zs = np.arange(100.0, 330.0 + 1e-6, dz)
    corridor = (x_in[0] - 40, x_in[1] + 40, y0 - 10, y_end + 10)
    near = [p for p in parts if not (p.shape.BoundingBox().xmax < corridor[0] or p.shape.BoundingBox().xmin > corridor[1]
                                     or p.shape.BoundingBox().ymax < corridor[2] or p.shape.BoundingBox().ymin > corridor[3])]
    meshes = {}
    for lab, keep in (("with diagonals", near), ("without (g3)", [p for p in near if not p.name.startswith(PORTAL)])):
        ms = []
        for p in keep:
            m = _mesh(p.shape, 0.5)
            if m is not None:
                ms.append(trimesh.Trimesh(vertices=m[0], faces=m[1], process=False))
        meshes[lab] = trimesh.util.concatenate(ms)
    out = dict(state=state, door_open_deg=P["door_open_deg"], wall_plane_y=round(y_w, 1), line_end_y=round(y_end, 1),
               gap_x=[round(v, 1) for v in x_in], door_front_edge=dict(y=round(door.ymin, 1), z_lower=round(z_edge, 1)),
               rim_z=round(M.levels(state)["rim"], 1), pitches={})
    X, Z = np.meshgrid(xs, zs)                                    # rows z, columns x
    for a in pitches:
        ta, ca = math.tan(math.radians(a)), math.cos(math.radians(a))
        org = np.c_[X.ravel(), np.full(X.size, y0), Z.ravel() + (y_w - y0) * ta]
        d = np.array([0.0, ca, -math.sin(math.radians(a))])
        L_ = (y_end - y0) / ca
        res = {}
        for lab, mesh in meshes.items():
            clear = np.ones(len(org), bool)
            for c0 in range(0, len(org), 1000):                 # in chunks: trimesh's candidate lists grow fast
                o_ = org[c0:c0 + 1000]
                locs, idx, _ = mesh.ray.intersects_location(o_, np.tile(d, (len(o_), 1)), multiple_hits=False)
                hit_d = np.linalg.norm(locs - o_[idx], axis=1)
                clear[c0 + idx[hit_d < L_]] = False
            clear &= org[:, 2] - (y_end - y0) * ta < z_edge         # under the door's edge: into the box, not over it
            G = clear.reshape(X.shape)
            j0 = int(np.argmin(abs(xs - 0.0)))                    # the plate's x
            runs, best = [], 0
            col = G[:, j0]
            k = 0
            while k < len(zs):
                if col[k]:
                    k1 = k
                    while k1 + 1 < len(zs) and col[k1 + 1]:
                        k1 += 1
                    runs.append([round(zs[k], 1), round(zs[k1], 1), round((zs[k1] - zs[k] + dz) * ca, 1)])
                    k = k1 + 1
                else:
                    k += 1
            win = {}
            for w in (50.0, 100.0, 150.0):                        # the tallest clear window this wide (perpendicular)
                nw = int(round(w / dx))
                bestw = (0.0, None)
                for j in range(0, len(xs) - nw + 1):
                    rowok = G[:, j:j + nw].all(axis=1)
                    k = 0
                    while k < len(zs):
                        if rowok[k]:
                            k1 = k
                            while k1 + 1 < len(zs) and rowok[k1 + 1]:
                                k1 += 1
                            hgt = (zs[k1] - zs[k] + dz) * ca
                            if hgt > bestw[0]:
                                bestw = (round(hgt, 1), dict(x=[round(xs[j] - dx / 2, 1), round(xs[j + nw - 1] + dx / 2, 1)],
                                                             z_at_wall=[round(zs[k], 1), round(zs[k1], 1)]))
                            k = k1 + 1
                        else:
                            k += 1
                win[f"{w:g} mm wide"] = dict(height_mm=bestw[0], where=bestw[1])
            res[lab] = dict(clear_fraction=round(float(G.mean()), 3), at_plate_x=runs, tallest_window=win)
        out["pitches"][f"{a:g} deg down"] = res
    return out


def cube_door_swing(state="FT-1V", max_deg=120, step=1.0):
    """FT-1V: the cube's door (#350: hinged on its left edge by two P106868, a vertical pin) swung open with its knobs
    (undone, studs out) and what rides on it; the first angle at which they touch anything outside the cube
    (python-fcl), and what. vendor/enclosure-frame/ef_checks.py has the same sweep with the key's exit angle."""
    parts = M.build(state)
    xc, yc = P["deck_c"]
    H = P["cube_frame"] / 2
    px, py = xc - H - 6.35, yc - H - 6.35                   # EFP.door_open's pin
    door = [p for p in parts if p.name.startswith(("Cube front plate", "Door quick knobs", "Door interlock key",
                                                   "Raking light from -y", "Light port ring and window (MK-21, MON3)"))]
    statics = [p for p in parts if p not in door and not p.name.startswith(
        ("Ideal Vacuum 12", "Door hinges", "Door hinge screws", "Door quick-knob studs", "Cube O-rings", "Bench top",
         "Surface thermocouples"))]
    pivot = np.array([px, py, 0.0])
    poses = []
    for k in range(0, int(max_deg / step) + 1):
        a = -math.radians(k * step)                         # the free (right) edge comes out toward -y
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]], float)
        poses.append((k * step, R, pivot - R @ pivot))
    skip = lambda m, s_: m.name.startswith("Door interlock key") and s_.name.startswith("Door interlock:")  # noqa: E731
    rows, hits = fcl_sweep(statics, door, poses, "cube door", skip=skip)
    first = None
    if hits:
        a0 = min(h["pose"] for h in hits)
        first = dict(angle_deg=float(a0), contacts=[h for h in hits if h["pose"] == a0][:6])
    return dict(hinge_axis_x=round(px, 1), hinge_axis_y=round(py, 1), axis="z", first_contact=first,
                last_free_deg=(first["angle_deg"] - step) if first else max_deg)


def portal_diagonal_bands():
    """Where each added diagonal's Ø30 tube passes, in its portal plane: z (centre, and the band's bottom and top
    measured vertically) at the box's inside walls and at the plate's x."""
    xc, yc = P["deck_c"]
    ux = (xc - 260.0, xc + 260.0)
    bx = P["box_out"][0]
    out = []
    for side, zl, zr in P["portal_diag"][P["gantry"]]:
        s = (zr - zl) / (ux[1] - ux[0])
        half = 15.0 * math.sqrt(1 + s * s)
        row = dict(portal=side, z_left_post=zl, z_right_post=zr, slope_deg=round(math.degrees(math.atan(s)), 1))
        for lab, x in (("box left wall", xc - bx / 2 + P["box_t"]), ("plate", 0.0), ("box right wall", xc + bx / 2 - P["box_t"])):
            zc_ = zl + (x - ux[0]) * s
            row[lab] = dict(x=round(x, 1), z=[round(zc_ - half, 1), round(zc_, 1), round(zc_ + half, 1)])
        out.append(row)
    return out


def gantry_variant(gantry, states=("FT-0", "FT-1", "FT-1V", "S1", "S2"), extras=True):
    """Clash, designed-contact and beam checks for one gantry variant, then (extras) the door swing, the beam-tube
    removal and the front gap; writes out/checks-<g>.json after each step."""
    P["gantry"] = gantry
    g = gantry.rsplit("_", 1)[-1]
    path = OUT / f"checks-{g}.json"
    res = dict(gantry=gantry, utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), states={},
               diagonals=portal_diagonal_bands())
    t0 = time.time()

    def save():
        res["runtime_s"] = round(time.time() - t0)
        path.write_text(json.dumps(res, indent=1, default=str))
    save()
    if extras:
        res["front_gap"] = front_gap_access("FT-0")
        save()
        print(f"{g}: front gap done ({time.time() - t0:.0f} s)", flush=True)

    def check(st):
        parts = M.build(st)
        clashes, contacts = interference(parts)
        hits, near = beam_check(st, parts) if st != "S1" else ([], [])
        new = [c for c in contacts if PORTAL in c["a"] or PORTAL in c["b"]]
        res["states"][st] = dict(n_parts=len(parts), clashes=clashes, contacts=contacts, diagonal_contacts=new,
                                 beam_hits=hits, beam_nearest=near[:8])
        save()
        print(f"{g} {st}: {len(parts)} parts, {len(clashes)} clashes, {len(contacts)} contacts ({len(new)} diagonal), "
              f"{len(hits)} beam hits ({time.time() - t0:.0f} s)", flush=True)
    for st in states:
        if st.startswith("FT"):
            check(st)
    if extras:
        res["door"] = door_swing("FT-1")
        res["door_no_camera"] = door_swing("FT-1", camera=False)
        res["cube_door"] = cube_door_swing("FT-1V")
        save()
        print(f"{g}: door {res['door']['last_free_deg']} / {res['door_no_camera']['last_free_deg']} deg "
              f"({time.time() - t0:.0f} s)", flush=True)
        res["tube_removal"] = {st: tube_removal(st) for st in ("FT-1", "FT-1V")}
        save()
        print(f"{g}: tube removal {res['tube_removal']} ({time.time() - t0:.0f} s)", flush=True)
    for st in states:
        if not st.startswith("FT"):
            check(st)
    return res


if __name__ == "__main__":
    if sys.argv[1:2] == ["gantry"]:        # python ft_checks.py gantry four_post_braced_front_g4b[,...g4] [states...]
        for g_ in sys.argv[2].split(","):  # -> out/checks-g4b.json (, out/checks-g4.json)
            gantry_variant(g_, tuple(sys.argv[3:]) or ("FT-0", "FT-1", "FT-1V", "S1", "S2"))
    else:
        main()
