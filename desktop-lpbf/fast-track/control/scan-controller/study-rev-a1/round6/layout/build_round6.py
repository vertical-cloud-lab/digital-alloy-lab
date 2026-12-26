#!/usr/bin/env python3
"""Build round 6's board: round 4's final board with round 6's edits (the laser gate, finding B1).

    /usr/bin/python3 layout/build_round6.py [--no-refill]

Reads  ../../round4/scan-controller.kicad_pcb (round 4's final board; never written), ../design.py (round 6's part
       list) and, only for a part that round 6 adds, ../out/symbol_paths.json and ../out/scan-controller.net (both
       written by ../gen_sch.py: run it first).
Writes ../scan-controller.kicad_pcb, and build_log.json beside this script.
Needs KiCad 9's pcbnew module; numpy, scipy and matplotlib for the router (the layout review's r3lib.py, read in place
from review/layout/round3-layout/); shapely for a new part's reference text (silk.py).

What it does, in order:
  1. loads a scratch copy of round 4's board, with round 6's project and rule files beside it;
  2. round6_edits(): round 6's changes (the marked block below): U20 becomes the isolated gate driver UCC5304DWVR
     with C81 and C82 at its supply pins and R39 at its input, Q2 goes, R33 becomes GATE_L's resistor to GND_L, and
     U27's pins 3 and 4 take GATE_L and NARM;
  3. places the reference text of every part round 6 added (place_references);
  4. sets every footprint's value, LCSC number and maker's part number from design.py, and checks the board against
     design.py: the same parts, footprints and not-fitted flags, and every pad on its pin's net. A difference stops
     the build before anything is written;
  5. checks that each net that got or lost copper is still in one piece (pours are not counted);
  6. refills the pours, but only if an edit changed copper: KiCad's filler does not return the same vertices every
     time, so a board with no copper edit keeps round 4's fills as they are;
  7. saves the board and build_log.json.
With no edit, the saved file is round 4's board byte for byte (KiCad 9.0.8 loads and saves it unchanged); the log says
whether it is.

Title and silkscreen. Round 4's builder sets no title block, and the board file's is empty; this one sets none either.
The printed title is two free silkscreen texts that came with round 4's start board: "FT-1 SCAN CONTROLLER   rev A1"
and "issue 551   BYU Vertical Cloud Lab   2026-12". They name no round, so they read the same on rounds 2, 4 and 6,
and they are left as they are. silk.py's whole-board pass (silk.apply) is NOT run again: it adds its texts to whatever
is there, so on round 4's final board it prints 46 texts a second time and moves 53 references (tried on a scratch
copy). Round 6 keeps round 4's silkscreen item for item. A part that round 6 adds gets its reference from
place_references(), which uses silk.py's own tests with every text already on the board as an obstacle; a part that is
deleted takes its reference with it; a free text is added or removed with place_label() and delete_label().
"""
import hashlib
import json
import math
import shutil
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
R6 = HERE.parent
STUDY = R6.parent
sys.path[:0] = [str(HERE), str(R6), str(STUDY / "review" / "layout" / "round3-layout")]

import numpy as np          # noqa: E402
import pcbnew               # noqa: E402
import design as D          # noqa: E402
import r3lib as L           # noqa: E402
from r3lib import V, MM, mm, xy_of  # noqa: E402

START = STUDY / "round4" / "scan-controller.kicad_pcb"
# round 4's final board, the one its order files and its checks were made from. Another file here is another board.
START_SHA256 = "bd74dd59f3a95f7ac8bc34a3aa88fbdd9e2cf03c41b98d27895b140aa835e4dd"
STOCK = Path("/usr/share/kicad/footprints")
PROJECT = "scan-controller"
T0 = time.time()

LOG = {"start_board": str(START.relative_to(STUDY)), "start_board_sha256": None, "fields_changed": [], "parts_added": [],
       "parts_removed": [], "nets_changed": [], "nets_added": [], "edits": [], "routes": [], "failed": [], "new_vias": [],
       "new_tracks": [], "silkscreen": {"kept_from_round_4": True, "texts_placed": [], "texts_removed": [],
                                        "references_not_printed": []},
       "pours_refilled": False}
COPPER = {"changed": False, "nets": set()}      # set by every helper that adds, removes or renames copper


def say(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def touched(*nets):
    COPPER["changed"] = True
    COPPER["nets"].update(n for n in nets if n)


# ------------------------------------------------------------------------------------------------ nets and pads
def ensure_net(board, name):
    """The board's net of this name; a net that round 6 adds is created."""
    net = board.FindNet(name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, name)
        board.Add(net)
        LOG["nets_added"].append(name)
    return net


_NC = {}


def nc_net(ref, num):
    """The name KiCad gives the net of a pin that design.py leaves unconnected ("unconnected-(U20-NC-Pad1)"), read
    from the netlist gen_sch.py exported. KiCad's parity check wants such a pad on a net of that kind, not on none."""
    if not _NC:
        from gen_sch import find, findall, parse
        tree = parse((R6 / "out" / f"{PROJECT}.net").read_text())
        for n in findall(find(tree, "nets"), "net"):
            name = str(find(n, "name")[1])
            if name.startswith("unconnected-("):
                for x in findall(n, "node"):
                    _NC[(str(find(x, "ref")[1]), str(find(x, "pin")[1]))] = name
    if (ref, num) not in _NC:
        raise SystemExit(f"{ref} pin {num}: no unconnected net in out/{PROJECT}.net (run gen_sch.py after editing design.py)")
    return _NC[(ref, num)]


def tracks_at(board, pad):
    """The track segments with an end on this pad, and the vias in it."""
    out = []
    for t in board.GetTracks():
        if L.is_via(t):
            if pad.HitTest(t.GetPosition(), MM(0.002)):
                out.append(t)
        elif pad.IsOnLayer(t.GetLayer()) and (pad.HitTest(t.GetStart(), MM(0.002)) or pad.HitTest(t.GetEnd(), MM(0.002))):
            out.append(t)
    return out


def set_pad_net(board, name, net, why=""):
    """Put one pad ("Q2.3") on another net; a net the board does not have yet is created, and "" means not connected.
    Copper that ends on the pad keeps its own net, so it now shorts the two unless it is removed (delete_tracks_at)
    or the whole run changes net with it (rename_copper): what is still on the old net at the pad is logged and
    printed."""
    pad = L.pad_of(board, name)
    old = pad.GetNetname()
    if net == "":
        net = nc_net(*name.split("."))
    if old == net:
        return
    pad.SetNet(ensure_net(board, net))
    left = [L.describe(board, t) for t in tracks_at(board, pad) if t.GetNetname() != net]
    LOG["nets_changed"].append({"pad": name, "from": old, "to": net, "why": why, "copper_at_the_pad_on_another_net": left})
    touched(old, net)
    say(f"   {name}: {old or 'no net'} -> {net}" + (f"; {len(left)} track(s) or via(s) at the pad are still on another net" if left else ""))


def rename_copper(board, items, net, why=""):
    """Put these tracks and vias (pcbnew objects, as tracks_at() or L.find_track() return them) on another net."""
    for t in items:
        LOG["edits"].append({"action": "net changed", **L.describe(board, t), "to": net, "why": why})
        touched(t.GetNetname(), net)
        t.SetNet(ensure_net(board, net))


# ------------------------------------------------------------------------------------------------ deleting
def loose_tracks(board, net):
    """The track segments of a net with an end that touches no pad, no via and no other track (pours are not looked
    at): what a deleted part leaves hanging."""
    items = L.net_items(board, net)
    out = []
    for i in items:
        if i["kind"] != "track":
            continue
        for end in (i["a"], i["b"]):
            joined = False
            for j in items:
                if j is i or not set(i["layers"]) & set(j["layers"]):
                    continue
                if j["kind"] == "pad":
                    joined = j["obj"].HitTest(V(*end), MM(0.002))
                elif j["kind"] == "via":
                    joined = math.dist(end, j["xy"]) <= j["r"] + 2e-4
                else:
                    joined = L.pt_seg(end, j["a"], j["b"]) <= j["w"] / 2 + 2e-4
                if joined:
                    break
            if not joined:
                out.append(i["obj"])
                break
    return out


def _uuid(t):
    return t.m_Uuid.AsString()


def delete_track(board, t, why):
    """Remove one track segment or via (a pcbnew object: L.find_track(board, layer, a, b, net), L.find_via(board, x, y))."""
    LOG["edits"].append({"action": "deleted", **L.describe(board, t), "why": why})
    touched(t.GetNetname())
    board.RemoveNative(t)


def delete_segment(board, net, a, b, why, layer=None):
    """Remove the one track segment of `net` that runs between the points a and b (mm, either way round, within
    0.003 mm), on `layer` ("F.Cu") or on whichever layer has it. Stops if there is none, or more than one."""
    hits = [t for t in board.GetTracks() if not L.is_via(t) and t.GetNetname() == net
            and (layer is None or board.GetLayerName(t.GetLayer()) == layer)
            and ((math.dist(xy_of(t.GetStart()), a) < 0.003 and math.dist(xy_of(t.GetEnd()), b) < 0.003)
                 or (math.dist(xy_of(t.GetStart()), b) < 0.003 and math.dist(xy_of(t.GetEnd()), a) < 0.003))]
    if len(hits) != 1:
        raise SystemExit(f"{len(hits)} segments of {net} run from {a} to {b}" + (f" on {layer}" if layer else ""))
    delete_track(board, hits[0], why)


def delete_tracks_at(board, name, why, prune=True):
    """Remove the track segments that end on one pad ("Q2.3") and are on the pad's net: call it before set_pad_net
    moves the pad to another net. With prune, also what that leaves hanging: segment after segment back to the first
    junction, via or pad (a stub that only a pour joined to the rest goes too). Vias are never removed here; one left
    without a track is returned and listed in the log (remove it with delete_track(board, L.find_via(board, x, y), why))."""
    pad = L.pad_of(board, name)
    net = pad.GetNetname()
    before = {_uuid(t) for t in loose_tracks(board, net)} if prune else set()
    vias = [t for t in tracks_at(board, pad) if L.is_via(t)]
    for t in tracks_at(board, pad):
        if not L.is_via(t) and t.GetNetname() == net:
            delete_track(board, t, why)
    if prune:
        while True:
            loose = [t for t in loose_tracks(board, net) if _uuid(t) not in before]
            if not loose:
                break
            for t in loose:
                delete_track(board, t, why + " (left hanging)")
    for v in vias:
        LOG["edits"].append({"action": "kept", **L.describe(board, v), "why": f"a via in {name}'s pad: not removed with its tracks"})
    alone = [L.describe(board, v) for v in board.GetTracks() if L.is_via(v) and v.GetNetname() == net and not any(
        (not L.is_via(t)) and t.GetNetname() == net and (math.dist(xy_of(t.GetStart()), xy_of(v.GetPosition())) < 0.31
                                                         or math.dist(xy_of(t.GetEnd()), xy_of(v.GetPosition())) < 0.31)
        for t in board.GetTracks()) and not any(p.HitTest(v.GetPosition(), MM(0.002)) for fp in board.GetFootprints()
                                               for p in fp.Pads())]
    return alone


def delete_footprint(board, ref, why, with_tracks=True, prune=True):
    """Remove a footprint and, with with_tracks, the tracks that end on its pads (see delete_tracks_at for prune).
    The part must also leave design.py, or the check at the end stops the build. Its reference text goes with it; a
    free text that belongs to it (a test point's name) is removed with delete_label()."""
    fp = board.FindFootprintByReference(ref)
    if fp is None:
        raise SystemExit(f"no footprint {ref}")
    nets, alone = sorted({p.GetNetname() for p in fp.Pads() if p.GetNetname()}), []
    if with_tracks:
        for p in list(fp.Pads()):
            if p.GetNetname() and not p.GetNetname().startswith("unconnected-("):
                alone += delete_tracks_at(board, f"{ref}.{p.GetNumber()}", f"{why}: {ref} is removed", prune)
    LOG["parts_removed"].append({"ref": ref, "value": fp.GetValue(), "at": list(xy_of(fp.GetPosition())), "why": why,
                                 "nets": nets, "vias_left_without_a_track": alone})
    touched(*nets)
    board.RemoveNative(fp)
    say(f"   {ref} removed" + (f"; {len(alone)} via(s) on its nets now have no track: see build_log.json" if alone else ""))


# ------------------------------------------------------------------------------------------------ parts and fields
def add_part(board, ref, x, y, rot):
    """A part that design.py has and the board does not: its footprint from the library design.py names, its link to
    the schematic symbol (out/symbol_paths.json), its fields and not-fitted flags, and every pad on its pin's net.
    Its reference text is placed at the end of the build (place_references)."""
    p = {q.ref: q for q in D.PARTS}.get(ref)
    if p is None:
        raise SystemExit(f"{ref} is not in round 6's part list (design.py)")
    if board.FindFootprintByReference(ref) is not None:
        raise SystemExit(f"{ref} is already on the board (swap_footprint replaces a footprint)")
    sym_paths = json.loads((R6 / "out" / "symbol_paths.json").read_text())
    if ref not in sym_paths:
        raise SystemExit(f"{ref} is not in out/symbol_paths.json: run gen_sch.py after editing design.py")
    lib, name = p.footprint.split(":", 1)
    path = R6 / "lib" / f"{lib}.pretty" if lib == "scan_controller" else STOCK / f"{lib}.pretty"
    fp = pcbnew.FootprintLoad(str(path), name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(ref)
    sp = sym_paths[ref]
    fp.SetPath(pcbnew.KIID_PATH(sp["path"]))
    fp.SetSheetfile(sp["sheetfile"])
    fp.SetSheetname(sp["sheetname"])
    fp.SetValue(p.value)
    fp.Reference().SetTextSize(V(0.8, 0.8))
    fp.Reference().SetTextThickness(MM(0.12))
    fp.Value().SetVisible(False)
    for k, v in (("LCSC", p.lcsc), ("MPN", p.mpn)):
        if v:
            fp.SetField(k, v)
            fp.GetFieldByName(k).SetVisible(False)
    if p.dnp:
        fp.SetDNP(True)
        fp.SetExcludedFromPosFiles(True)
        fp.SetExcludedFromBOM(True)
    fp.SetPosition(V(x, y))
    fp.SetOrientationDegrees(rot)
    board.Add(fp)
    for pad in fp.Pads():
        if pad.GetNumber() in p.pins:
            n = p.pins[pad.GetNumber()] or nc_net(ref, pad.GetNumber())
            pad.SetNet(ensure_net(board, n))
            touched(n)
        if p.dnp:                                    # as round 4 (adversarial pass 2, A1): no paste on an empty footprint
            ls = pad.GetLayerSet()
            if ls.Contains(pcbnew.F_Paste) or ls.Contains(pcbnew.B_Paste):
                ls.RemoveLayer(pcbnew.F_Paste)
                ls.RemoveLayer(pcbnew.B_Paste)
                pad.SetLayerSet(ls)
    LOG["parts_added"].append({"ref": ref, "value": p.value, "footprint": p.footprint, "x": x, "y": y, "rot": rot,
                               "domain": p.domain, "dnp": bool(p.dnp),
                               "pads": {pad.GetNumber(): [pad.GetNetname(), *xy_of(pad.GetPosition())] for pad in fp.Pads()}})
    say(f"   {ref} ({p.value}, {name}) added at ({x}, {y}), {rot} degrees")
    return fp


def swap_footprint(board, ref, why, x=None, y=None, rot=None):
    """Replace a part's footprint by the one design.py now names for it, at the same place and turn unless given.
    The tracks stay: pads that moved or changed net need their copper redone (tracks_at, delete_tracks_at)."""
    old = board.FindFootprintByReference(ref)
    if old is None:
        raise SystemExit(f"no footprint {ref}")
    x0, y0 = xy_of(old.GetPosition())
    r0 = old.GetOrientationDegrees()
    was = str(old.GetFPID().GetLibItemName())
    nets = [p.GetNetname() for p in old.Pads()]
    board.RemoveNative(old)
    touched(*nets)
    fp = add_part(board, ref, x0 if x is None else x, y0 if y is None else y, r0 if rot is None else rot)
    entry = LOG["parts_added"].pop()
    LOG["edits"].append({"action": "footprint replaced", "ref": ref, "from": was, "to": entry["footprint"], "why": why,
                         "pads": entry["pads"]})
    LOG.setdefault("references_to_place", []).append(ref)
    return fp


BY_HAND = {}        # (ref, field) -> the value set_fields() was asked for in round6_edits()


def move_footprint(board, ref, x, y, rot=None, why=""):
    """Move a footprint to (x, y) mm and, with rot, turn it to that angle in degrees. Its pads and its reference text
    go with it (the reference is placed again at the end of the build); its tracks stay where they are: remove them
    first (delete_tracks_at) and route the pads again (connect, add_track). A test point's free name text stays behind
    too (delete_label, place_label)."""
    fp = board.FindFootprintByReference(ref)
    if fp is None:
        raise SystemExit(f"no footprint {ref}")
    was = [*xy_of(fp.GetPosition()), fp.GetOrientationDegrees()]
    fp.SetPosition(V(x, y))
    if rot is not None:
        fp.SetOrientationDegrees(rot)
    LOG["edits"].append({"action": "moved", "ref": ref, "from": was, "to": [x, y, fp.GetOrientationDegrees()], "why": why})
    LOG.setdefault("references_to_place", []).append(ref)
    touched(*{p.GetNetname() for p in fp.Pads() if p.GetNetname()})
    say(f"   {ref} moved from ({was[0]}, {was[1]}), {was[2]} degrees to ({x}, {y}), {fp.GetOrientationDegrees()} degrees")
    return fp


def set_fields(board, ref, value=None, lcsc=None, mpn=None, by_hand=True):
    """One footprint's value, LCSC number or maker's part number, set by hand ("" empties a part number; None leaves
    it). apply_fields() sets all three from design.py for every part at the end of the build, so a value set here
    lasts only if design.py says the same (the build says so when it does not): change design.py instead, since the
    BOM is written from design.py, not from the board."""
    fp = board.FindFootprintByReference(ref)
    if fp is None:
        raise SystemExit(f"no footprint {ref}")
    if by_hand:
        BY_HAND.update({(ref, k): v for k, v in (("Value", value), ("LCSC", lcsc), ("MPN", mpn)) if v is not None})
    if value is not None and fp.GetValue() != value:
        LOG["fields_changed"].append({"ref": ref, "field": "Value", "from": fp.GetValue(), "to": value})
        fp.SetValue(value)
    for k, v in (("LCSC", lcsc), ("MPN", mpn)):
        old = fp.GetFieldByName(k).GetText() if fp.HasFieldByName(k) else ""
        if v is not None and old != v:
            LOG["fields_changed"].append({"ref": ref, "field": k, "from": old, "to": v})
            fp.SetField(k, v)
            fp.GetFieldByName(k).SetVisible(False)


def apply_fields(board):
    """Value, LCSC and MPN of every footprint from design.py (as round 4's builder). One thing more than round 4's: a
    part number that design.py leaves blank is emptied on the board too (round 4's board has none of those)."""
    parts = {p.ref: p for p in D.PARTS}
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        p = parts.get(fp.GetReference())
        if p is not None:
            set_fields(board, p.ref, p.value, p.lcsc or "", p.mpn or "", by_hand=False)
    for (ref, k), v in sorted(BY_HAND.items()):
        want = {"Value": parts[ref].value, "LCSC": parts[ref].lcsc or "", "MPN": parts[ref].mpn or ""}[k] if ref in parts else None
        if want is not None and want != v:
            LOG.setdefault("fields_set_by_hand_that_design_py_overrode", []).append({"ref": ref, "field": k, "by_hand": v, "design_py": want})
            say(f"   NOTE: {ref} {k} was set by hand to {v!r}; design.py has {want!r}, and the board now has design.py's")


def check_against_design(board):
    """The board against design.py: the same parts, each with the footprint and the not-fitted flag design.py gives
    it, and every pad on its pin's net (a pin design.py leaves open: on no net or on an "unconnected-(...)" one).
    Returns the list of differences; main() stops on any."""
    parts = {p.ref: p for p in D.PARTS}
    on_board = {fp.GetReference(): fp for fp in board.GetFootprints()}
    bad = [f"{r} is in design.py and not on the board (add_part)" for r in sorted(set(parts) - set(on_board))]
    bad += [f"{r} is on the board and not in design.py (delete_footprint)" for r in sorted(set(on_board) - set(parts))]
    for ref in sorted(set(parts) & set(on_board)):
        p, fp = parts[ref], on_board[ref]
        name = p.footprint.split(":", 1)[1]
        if str(fp.GetFPID().GetLibItemName()) != name:
            bad.append(f"{ref}: the board has footprint {fp.GetFPID().GetLibItemName()}, design.py asks for {name} (swap_footprint)")
        if bool(p.dnp) != fp.IsDNP():
            bad.append(f"{ref}: the not-fitted flag differs between the board and design.py")
        seen = set()
        for pad in fp.Pads():
            num, got = pad.GetNumber(), pad.GetNetname()
            if num not in p.pins:
                continue                             # a pad with no pin in design.py (a shield tab, a spare test pad)
            seen.add(num)
            want = p.pins[num]
            if (want and got != want) or (not want and got and not got.startswith("unconnected-(")):
                bad.append(f"{ref} pad {num}: on {got or 'no net'}, design.py has {want or 'no connection'} (set_pad_net)")
        bad += [f"{ref}: design.py has pin {n}, the footprint has no such pad" for n in sorted(set(p.pins) - seen)]
    return bad


# ------------------------------------------------------------------------------------------------ routing
# resolve(), connect(), drop_via() and wire() are the layout review's (review/layout/round3-layout/build_round3.py), as
# round 4's builder copied them. connect() is the maze router; add_track() and add_via() place copper by hand.
def resolve(board, spec):
    if isinstance(spec, str):
        pad = L.pad_of(board, spec)
        return {"kind": "pad", "name": spec, "xy": xy_of(pad.GetPosition()),
                "layers": [l for l in L.ALL_CU if pad.IsOnLayer(L.LID[l])], "obj": pad}
    if spec[0] == "via":
        v = L.find_via(board, spec[1], spec[2])
        return {"kind": "via", "xy": xy_of(v.GetPosition()), "layers": L.ALL_CU, "r": 0.3, "obj": v}
    if spec[0] == "pt":
        return {"kind": "pad", "name": str(spec), "xy": (spec[2], spec[3]), "layers": [spec[1]], "obj": None}
    raise SystemExit(f"bad anchor {spec}")


def connect(board, net, src, dst=None, width=0.2, layers=None, via_cost=60.0, near=4.0, margins=(2.0, 4.0, 8.0), tpl=None):
    """Route `net` from the anchor `src` to `dst` (a list of anchors), or to the net's largest other piece when dst is
    None. An anchor is a pad ("U27.3"), ("via", x, y) or ("pt", layer, x, y)."""
    ensure_net(board, net)
    layers = layers or L.LAYERS
    s_item = resolve(board, src)
    s_pts = L.anchors([s_item])
    if dst is None:
        groups = L.components(board, net)
        mine = None
        for g in groups:
            for it in g:
                if it["kind"] == s_item["kind"] and math.dist(it["xy"], s_item["xy"]) < 0.003 and \
                        (it["kind"] != "pad" or it["name"] == s_item["name"]):
                    mine = g
        if mine is None:
            raise SystemExit(f"{net}: {src} is not on this net")
        others = [g for g in groups if g is not mine]
        if not others:
            say(f"   {net}: {src} is already connected to the whole net")
            return True
        d_items = max(others, key=len)
    else:
        d_items = [resolve(board, d) for d in dst]
    d_pts = L.anchors(d_items)
    S = np.array([(p[1], p[2]) for p in s_pts])
    Dm = np.array([(p[1], p[2]) for p in d_pts])
    dd = np.sqrt(((Dm[:, None, :] - S[None, :, :]) ** 2).sum(axis=2)).min(axis=1)
    keep = dd <= dd.min() + near
    d_pts = [p for p, k in zip(d_pts, keep) if k]
    xs = [p[1] for p in s_pts + d_pts]
    ys = [p[2] for p in s_pts + d_pts]
    path = None
    for m in margins:
        grid = L.Grid(board, min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m)
        s_cells = {(p[0], *grid.ij(p[1], p[2])): (p[1], p[2]) for p in s_pts}
        d_cells = {}
        for p in d_pts:
            d_cells.setdefault((p[0], *grid.ij(p[1], p[2])), (p[1], p[2]))
        path = L.astar(grid, net, list(s_cells), list(d_cells), layers=layers, width=width, via_cost=via_cost)
        if path:
            break
    if not path:
        say(f"   FAILED {net}: {src} -> {dst or 'rest of net'}")
        LOG["failed"].append({"net": net, "from": str(src), "to": str(dst or "rest of net")})
        return False
    a_xy = s_cells[path[0]]
    b_xy = d_cells[path[-1]]
    segs, vias = L.path_to_items(grid, path, a_xy, b_xy)
    length = 0.0
    for (layer, a, b) in segs:
        L.new_track(board, net, layer, a, b, width)
        LOG["new_tracks"].append({"net": net, "layer": layer, "start": list(a), "end": list(b), "width": width})
        length += math.dist(a, b)
    for (x, y) in vias:
        L.new_via(board, net, x, y, tpl)
        LOG["new_vias"].append({"net": net, "pos": [x, y], "for": f"{src}"})
    LOG["routes"].append({"net": net, "from": str(src), "to": str(dst or "rest of net"), "length_mm": round(length, 2),
                          "vias": len(vias), "layers": sorted({s[0] for s in segs}), "width": width})
    touched(net)
    say(f"   {net}: {src} -> {dst or 'net'}: {length:.1f} mm, {len(vias)} via(s), {sorted({s[0] for s in segs})}")
    return True


def drop_via(board, pad_name, net, tpl, width=0.3, reach=3.0):
    """A via to the plane for a ground pad: the nearest legal via site, joined to the pad by a short top-side track."""
    pad = L.pad_of(board, pad_name)
    x, y = xy_of(pad.GetPosition())
    grid = L.Grid(board, x - reach, y - reach, x + reach, y + reach)
    track_ok, via_ok, _ = grid.maps(net, width)
    cand = np.argwhere(via_ok & track_ok["F.Cu"])
    if not len(cand):
        LOG["failed"].append({"net": net, "from": pad_name, "to": "a via to the plane"})
        return False
    path = L.astar(grid, net, [("F.Cu", *grid.ij(x, y))], [("F.Cu", int(i), int(j)) for i, j in cand], layers=["F.Cu"],
                   width=width, allow_via=False, hweight=1.0)
    if not path:
        say(f"   FAILED via for {pad_name}")
        LOG["failed"].append({"net": net, "from": pad_name, "to": "a via to the plane"})
        return False
    segs, _ = L.path_to_items(grid, path, (x, y), None)
    for (layer, a, b) in segs:
        L.new_track(board, net, layer, a, b, width)
        LOG["new_tracks"].append({"net": net, "layer": layer, "start": list(a), "end": list(b), "width": width})
    vx, vy = grid.xy(path[-1][1], path[-1][2])
    L.new_via(board, net, vx, vy, tpl)
    LOG["new_vias"].append({"net": net, "pos": [vx, vy], "for": pad_name})
    touched(net)
    say(f"   {net}: {pad_name} -> via at ({vx}, {vy}), {sum(math.dist(a, b) for _, a, b in segs):.2f} mm")
    return True


def wire(board, net, layer, pts, width):
    """A hand-placed track through the points `pts` [(x, y), ...] on one layer."""
    ensure_net(board, net)
    for a, b in zip(pts, pts[1:]):
        L.new_track(board, net, layer, a, b, width)
        LOG["new_tracks"].append({"net": net, "layer": layer, "start": list(a), "end": list(b), "width": width, "by": "hand"})
    LOG["routes"].append({"net": net, "from": str(pts[0]), "to": str(pts[-1]), "by": "hand", "layers": [layer], "width": width,
                          "length_mm": round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])), 2), "vias": 0})
    touched(net)


add_track = wire        # add_track(board, "ARM_L", "F.Cu", [(x0, y0), (x1, y1)], 0.2): one segment, or a run of them


def add_via(board, net, x, y, tpl):
    """A via like the board's others (0.6 mm pad, 0.3 mm hole, tented): a copy of the template via `tpl`. Nothing
    checks its place: the router's own test is L.Grid(board, x0, y0, x1, y1).maps(net, width), as round 4's
    reset_input.py used it for its hand-placed path."""
    ensure_net(board, net)
    v = L.new_via(board, net, x, y, tpl)
    LOG["new_vias"].append({"net": net, "pos": [x, y], "for": "hand"})
    touched(net)
    return v


def pieces(board):
    """Each net that got or lost copper must still be one piece of pads, tracks and vias. Nets that a pour joins
    (the grounds and supplies with a zone) are left to KiCad's own check (run_checks.sh, step drc)."""
    poured = {z.GetNetname() for z in board.Zones() if not z.GetIsRuleArea()}
    for net in sorted(COPPER["nets"]):
        if net in poured or net.startswith("unconnected-(") or board.FindNet(net) is None:
            continue
        n = len(L.components(board, net))
        if n > 1:
            say(f"   NOT CONNECTED: {net} is in {n} pieces")
            LOG["failed"].append({"net": net, "pieces": n})


# ------------------------------------------------------------------------------------------------ silkscreen
def silk_session(board, without=()):
    """silk.py's obstacle map of the board as it is now: pads, outlines, bodies, barriers and the edge, every text
    already printed on the top side (those of the parts in `without` apart), and around each test point the circle
    that only its own name may enter. silk.apply() itself is not run (see the module text)."""
    import silk
    from shapely.geometry import box
    S = silk.Silk(board, say)
    parts = {p.ref: p for p in D.PARTS if board.FindFootprintByReference(p.ref) is not None}
    silk.tp_halos(S, board, parts)
    free = [d for d in board.GetDrawings() if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS]
    for ref, g in S.tp_pad.items():                 # how far each test point's own name stands from its pad
        name = silk.TP_NAME(parts[ref].pins["1"])
        d = [box(*silk.text_middle(t)[2]).distance(g) for t in free if t.GetText() == name]
        if d and min(d) <= 3.0:
            S.tp_name_d[ref] = min(d)
    S.halos = [(g.buffer(max(S.tp_name_d.get(ref, 0.0), silk.TP_RING) + silk.TP_HALO), ref) for ref, g in S.tp_pad.items()]

    def printed(t, label):
        ang = int(round(t.GetTextAngleDegrees())) % 180
        S.placed.append((*S.grown(silk.text_middle(t)[2], ang), label))

    for t in free:
        printed(t, "board")
    for fp in board.GetFootprints():
        if fp.GetReference() in without:
            continue
        for t in (fp.Reference(), fp.Value()):
            if t.IsVisible() and t.GetLayer() == pcbnew.F_SilkS:
                printed(t, fp.GetReference())
    return S


def place_references(board, refs):
    """The reference text of each part in `refs`, beside its own part, by silk.py's rules (1.0 mm tall with 0.15 mm
    lines where a free spot allows, else 0.8 mm; on no pad, outline, body or other text). One that finds no spot is
    not printed, as in round 4, and is listed in the log."""
    import silk
    refs = [r for r in refs if board.FindFootprintByReference(r) is not None]
    if not refs:
        return []
    S = silk_session(board, without=set(refs))
    skip = {fp.GetReference() for fp in board.GetFootprints()} - set(refs)
    missed = silk.references(S, board, skip)
    for r in missed:
        board.FindFootprintByReference(r).Reference().SetVisible(False)
    LOG["silkscreen"]["texts_placed"] += S.log["texts"]
    LOG["silkscreen"]["references_not_printed"] += missed
    LOG["silkscreen"].setdefault("notes", []).extend(S.log["notes"])
    say(f"   silkscreen: {len(S.log['texts'])} reference(s) placed" + (f"; no spot for {missed}: not printed" if missed else ""))
    return missed


def place_label(board, text, beside, kind="name"):
    """A new free text on the top silkscreen beside the part `beside` (a test point's signal name, say), at the
    nearest spot silk.py's rules leave free. Returns False, and logs it, if there is none."""
    S = silk_session(board)
    if beside not in S.core:
        raise SystemExit(f"no part {beside} on the top side to put {text!r} beside")
    # a test point's own name may stand inside the circle that keeps other texts off its pad, as near the pad as it can
    got = S.around(text, S.core[beside], beside, kind, own=beside, need_owner=False, ignore=(("halo", beside),),
                   cost_to=S.tp_pad.get(beside))
    if got is None:
        LOG["failed"].append({"silkscreen": text, "beside": beside, "why": "no free spot"})
        say(f"   silkscreen: no free spot for {text!r} beside {beside}")
        return False
    LOG["silkscreen"]["texts_placed"] += S.log["texts"]
    return True


def delete_label(board, text, near=None):
    """Remove a free top-silkscreen text by what it says; with several of the same, the one nearest to near = (x, y)."""
    hits = [d for d in board.GetDrawings() if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS and d.GetText() == text]
    if not hits or (len(hits) > 1 and near is None):
        raise SystemExit(f"{len(hits)} silkscreen texts read {text!r}" + ("; say which with near=(x, y)" if hits else ""))
    t = min(hits, key=lambda d: math.dist(xy_of(d.GetPosition()), near)) if near else hits[0]
    LOG["silkscreen"]["texts_removed"].append({"text": text, "at": list(xy_of(t.GetPosition()))})
    board.RemoveNative(t)


# ------------------------------------------------------------------------------------------------ pours, saving
def refill(board):
    """Refill every pour (KiCad's filler, as round 4's builder)."""
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    LOG["pours_refilled"] = True


def save(board):
    """Save the board into round6/ and write build_log.json; KiCad's local settings file is not kept."""
    out = R6 / f"{PROJECT}.kicad_pcb"
    pcbnew.SaveBoard(str(out), board)
    for junk in R6.glob(f"{PROJECT}.kicad_prl"):
        junk.unlink()
    LOG["board_sha256"] = sha256(out)
    LOG["same_bytes_as_round_4s_board"] = LOG["board_sha256"] == LOG["start_board_sha256"]
    (HERE / "build_log.json").write_text(json.dumps(LOG, indent=1) + "\n")
    return out


# ================================================================================================================
# ROUND 6'S EDITS GO HERE
# ================================================================================================================
def round6_edits(board, tpl):
    """Everything round 6 changes on round 4's board, in the order it is done.

    Make the same change in design.py first (and run gen_sch.py), because the build stops if the board and design.py
    disagree. The helpers, each of which writes what it did to build_log.json:

      a pad's net            set_pad_net(board, "Q2.3", "NEW_NET", "why")        "" = not connected
                             rename_copper(board, tracks_at(board, L.pad_of(board, "Q2.3")), "NEW_NET", "why")
      delete                 delete_footprint(board, "R33", "why")               with the tracks that end on its pads
                             delete_tracks_at(board, "Q2.3", "why")              one pad's tracks, back to the next junction
                             delete_segment(board, "ARM_L", (x0, y0), (x1, y1), "why")   one segment, by net and end points
                             delete_track(board, L.find_via(board, x, y), "why")
      a new part             add_part(board, "U28", x, y, rot)                   footprint, fields and nets from design.py
      another footprint      swap_footprint(board, "Q2", "why")                  design.py names the new one; tracks stay
      another place          move_footprint(board, "Q2", x, y, rot, "why")       tracks stay: delete them first, route again
      value, part numbers    nothing to do: apply_fields() takes them from design.py (by hand: set_fields)
      copper by hand         add_track(board, "ARM_L", "F.Cu", [(x0, y0), (x1, y1), (x2, y2)], 0.2)
                             add_via(board, "GND_L", x, y, tpl)
      copper by the router   connect(board, "ARM_L", "U28.3", tpl=tpl)           to the rest of the net, or dst=[anchors]
                             drop_via(board, "U28.2", "GND_L", tpl)              a ground pad to the plane
      silkscreen             references of new parts are placed after this function; place_label(board, "NAME", "TP46")
                             and delete_label(board, "NAME") for free texts
      pours                  refilled after this function if any helper above changed copper; refill(board) by hand
    """
    # ------------------------------------------------------------------------------------------------------------
    # >>> ROUND 6: the circuit change at the laser gate (finding B1). <<<
    # All coordinates are mm on round 4's final board. Each new track and via was laid out against the copper that
    # was dumped from that board; KiCad's DRC (checks/run_checks.sh) is the check of the result.
    # ------------------------------------------------------------------------------------------------------------
    F, I2 = "F.Cu", "In2.Cu"

    # ---- 1. Q2 goes; R33 stays in its place as the lower half of GATE_L's divider -----------------------------------
    say(" Q2 is removed; R33 becomes GATE_L's resistor to GND_L")
    why = "round 6: U27's pin 4 takes NARM itself, so the inverter Q2 is not needed"
    delete_footprint(board, "Q2", why, with_tracks=False)
    for a, b in (((81.425, 78.463), (81.425, 78.0)), ((82.537, 79.574), (81.425, 78.463)), ((82.537, 80.391), (82.537, 79.574))):
        delete_segment(board, "NARM", a, b, why + ": NARM's stub to Q2's gate", layer=F)
    delete_segment(board, "GND_L", (81.425, 79.9), (81.425, 80.6), why + ": Q2's ground stub", layer=F)
    delete_track(board, L.find_via(board, 81.425, 80.6), why + ": Q2's ground via")
    # ARM_L's two segments (R33 pad 2 - Q2 pad 3 - U27 pin 3) already join R33 to U27's pin 3: they become GATE_L
    arm_l = [t for t in board.GetTracks() if t.GetNetname() == "ARM_L"]
    if len(arm_l) != 2:
        raise SystemExit(f"{len(arm_l)} pieces of ARM_L, expected its 2 segments")
    rename_copper(board, arm_l, "GATE_L", "ARM_L's track from R33 to U27 pin 3 is kept as GATE_L")
    # +5V_L reached R33 by a run of its own on In2, from a via beside C42: 23 mm that now feeds nothing. R33's pad 1
    # goes to GND_L instead, through the same stub and via
    why = "the +5V_L run on In2 that fed only R33"
    delete_segment(board, "+5V_L", (83.3, 83.525), (83.3, 84.325), why, layer=I2)
    delete_segment(board, "+5V_L", (83.717, 83.108), (83.3, 83.525), why, layer=I2)
    delete_segment(board, "+5V_L", (83.717, 61.429), (83.717, 83.108), why, layer=I2)
    delete_segment(board, "+5V_L", (83.088, 60.8), (83.717, 61.429), why, layer=I2)
    delete_segment(board, "+5V_L", (83.088, 60.8), (83.088, 59.9), why, layer=I2)
    delete_segment(board, "+5V_L", (83.088, 60.8), (83.088, 59.9), why, layer=F)
    delete_track(board, L.find_via(board, 83.088, 59.9), why)
    rename_copper(board, [L.find_track(board, F, (83.3, 83.525), (83.3, 84.325), net="+5V_L"), L.find_via(board, 83.3, 84.325)],
                  "GND_L", "R33's pad 1 goes to GND_L (was +5V_L) through the same stub and via")
    set_pad_net(board, "R33.1", "GND_L", "R33 is now from GATE_L to GND_L")
    set_pad_net(board, "R33.2", "GATE_L", "R33 is now from GATE_L to GND_L")

    # ---- 2. the old U20's copper ---------------------------------------------------------------------------------
    say(" U20: 6N137S (SMDIP-8) -> UCC5304DWVR (wide SOIC-8) on the same place")
    why = "old U20 (6N137S): its pads are gone"
    delete_segment(board, "OPTO_G_A", (103.17, 42.56), (103.17, 45.235), why, layer=F)
    delete_segment(board, "GND", (100.63, 45.235), (101.13, 43.835), why, layer=F)
    delete_track(board, L.find_via(board, 101.13, 43.835), why + " (this via would sit in the new pin 3's pad)")
    for a, b, layer in (((100.13, 55.265), (100.63, 54.765), F), ((100.13, 57.44), (100.13, 55.265), F),
                        ((100.13, 57.44), (100.13, 56.64), F), ((100.13, 57.44), (100.13, 56.64), I2),
                        ((100.13, 57.44), (100.13, 58.79), I2), ((100.13, 58.79), (91.66, 67.261), I2)):
        delete_segment(board, "NGATE", a, b, why, layer=layer)
    delete_track(board, L.find_via(board, 100.13, 56.64), why + " (0.115 mm from the new pin 5's pad)")
    for a, b in (((103.17, 54.765), (105.71, 54.765)), ((101.019, 56.916), (103.17, 54.765)),
                 ((101.019, 58.201), (101.019, 56.916))):
        delete_segment(board, "+5V_L", a, b, why + ": U20 is no longer on +5V_L", layer=F)
    # the +5V_L trunk ran through R31's lower pad, which is now GATE_L: it goes round the pad, 0.86 mm lower
    why = "+5V_L trunk: R31's pad 1 is no longer on +5V_L, so the trunk passes below it"
    for a, b in (((97.945, 59.009), (100.049, 59.009)), ((100.049, 59.009), (100.13, 59.09)),
                 ((100.13, 59.09), (101.019, 58.201)), ((101.019, 58.201), (101.893, 59.075))):
        delete_segment(board, "+5V_L", a, b, why, layer=F)
    add_track(board, "+5V_L", F, [(97.945, 59.009), (98.45, 59.009), (99.391, 59.95), (101.018, 59.95), (101.893, 59.075)], 0.4)

    # ---- 3. the new U20, its two capacitors, R31 -----------------------------------------------------------------
    swap_footprint(board, "U20", "round 6 (B1): isolated gate driver whose output is low below either lockout")
    add_part(board, "C81", 97.8, 44.7, -90)          # +3V3 (pad 1, north) to GND (pad 2, south), west of pin 4
    add_part(board, "C82", 106.0, 54.585, -90)       # +12V_L (pad 1, north) to GND_L (pad 2, south), east of pin 8
    add_part(board, "R39", 106.0, 41.8, 90)          # GATE_IN (pad 1, south) to GND (pad 2, north); R12's reference
    #                                                  text stands between R12 and R39 and is left where it is
    set_pad_net(board, "R12.2", "GATE_IN", "R12 is now in series with U20's input (net OPTO_G_A renamed)")
    set_pad_net(board, "R31.1", "GATE_L", "R31 is now in series with U20's output")
    set_pad_net(board, "R31.2", "GATE_ISO_OUT", "R31 is now in series with U20's output")

    # D5's reference stood where the new pins 2 and 3 have their pads (they reach 0.46 mm further up than the old
    # part's): it is placed again with the new parts' references
    LOG.setdefault("references_to_place", []).append("D5")

    # logic side: IN (pin 1), VCCI (pins 2 and 3), GND (pin 4)
    # R12 stands 0.25 mm further north. Where round 4 has it, its pad 2 (GATE_IN) is 0.815 mm from the new pin 2's
    # pad (+3V3), and a solder bridge between those two holds the request on (the gate would follow ARM alone). At
    # 1.065 mm the pair is outside the 1.0 mm within which the fault list takes two parts' pads as a bridge candidate.
    # Its two GATE_FINAL tracks end 0.25 mm south of pad 1's middle, inside the pad, and its reference text moves
    # with it and keeps its place beside it
    move_footprint(board, "R12", 103.17, 41.485, why="pad 2 (GATE_IN) 1.065 mm from U20 pin 2 (+3V3) instead of 0.815 mm")
    LOG["references_to_place"].remove("R12")
    add_track(board, "GATE_IN", F, [(103.17, 42.31), (103.17, 43.2), (103.805, 43.835), (103.805, 44.675)], 0.2)
    add_track(board, "GATE_IN", F, [(106.0, 42.625), (104.79, 43.835), (103.805, 43.835)], 0.2)
    add_track(board, "GND", F, [(106.0, 40.975), (106.0, 40.2), (106.2, 40.0)], 0.3)
    add_via(board, "GND", 106.2, 40.0, tpl)
    add_track(board, "+3V3", F, [(96.145, 44.65), (96.87, 43.925), (97.8, 43.925), (98.375, 43.35), (102.535, 43.35),
                                 (102.535, 44.675)], 0.3)
    add_track(board, "+3V3", F, [(101.265, 43.35), (101.265, 44.675)], 0.3)
    add_track(board, "GND", F, [(97.8, 45.475), (99.995, 45.475), (99.995, 45.995), (100.2, 46.2)], 0.3)
    add_via(board, "GND", 100.2, 46.2, tpl)

    # laser side: VSS (pins 5 and 6), OUT (pin 7), VDD (pin 8)
    add_track(board, "GND_L", F, [(98.09, 54.765), (99.995, 54.765), (101.265, 54.765)], 0.3)
    add_track(board, "GND_L", F, [(100.63, 54.765), (100.63, 53.55)], 0.3)
    add_via(board, "GND_L", 100.63, 53.55, tpl)
    add_track(board, "GATE_ISO_OUT", F, [(102.535, 55.325), (102.535, 56.2), (102.15, 56.585), (100.985, 56.585),
                                         (100.13, 57.44)], 0.2)
    add_track(board, "+12V_L", F, [(110.7, 53.81), (106.0, 53.81), (104.6, 53.81), (103.805, 54.605), (103.805, 55.325)], 0.4)
    add_track(board, "GND_L", F, [(106.0, 55.36), (107.0, 55.36)], 0.3)
    add_via(board, "GND_L", 107.0, 55.36, tpl)

    # ---- 4. GATE_L: from R31 to U27's pin 3 (IN+), on the old NGATE run -------------------------------------------
    say(" GATE_L (R31 to U27 pin 3) and NARM (to U27 pin 4)")
    why = "U27 pin 4 leaves NGATE (it takes NARM); the old NGATE run now ends at pin 3 as GATE_L"
    delete_tracks_at(board, "U27.4", why, prune=False)
    delete_track(board, L.find_via(board, 88.138, 78.25), why)
    delete_segment(board, "NGATE", (88.138, 78.95), (88.138, 78.25), why, layer=I2)
    delete_segment(board, "NGATE", (89.282, 77.806), (88.138, 78.95), why, layer=I2)
    rest = [t for t in board.GetTracks() if t.GetNetname() == "NGATE"]
    if len(rest) != 3:
        raise SystemExit(f"{len(rest)} pieces of NGATE are left, expected the 3 In2 segments from (91.66, 67.261) to (89.282, 77.806)")
    rename_copper(board, rest, "GATE_L", "the old NGATE run on In2 is kept as GATE_L")
    set_pad_net(board, "U27.3", "GATE_L", "U27 IN+ takes the gate request, divided by R31 and R33 (was ARM_L)")
    set_pad_net(board, "U27.4", "NARM", "U27 IN- takes NARM from U21 (was NGATE)")
    add_track(board, "GATE_L", F, [(100.13, 59.09), (99.79, 59.09), (98.95, 58.25)], 0.2)
    add_via(board, "GATE_L", 98.95, 58.25, tpl)
    add_track(board, "GATE_L", I2, [(98.95, 58.25), (98.95, 59.971), (91.66, 67.261)], 0.2)
    # down past U27 on In2, between GATE_OUT's In2 run (x = 87.573) and the ground via at (89.775, 79.05)
    add_track(board, "GATE_L", I2, [(89.282, 77.806), (88.7, 78.388), (88.7, 81.0)], 0.2)
    add_via(board, "GATE_L", 88.7, 81.0, tpl)
    # along U27's south side to R33's pad 2; from there the old ARM_L track goes on to pin 3
    add_track(board, "GATE_L", F, [(88.7, 81.0), (84.175, 81.0), (83.3, 81.875)], 0.2)

    # ---- 5. NARM: on to U27's pin 4 (IN-), where it went to Q2's gate ---------------------------------------------
    why = "NARM went to Q2's gate; it now goes to U27's pin 4"
    delete_track(board, L.find_via(board, 82.537, 80.391), why)
    delete_segment(board, "NARM", (82.537, 74.74), (82.537, 80.391), why, layer=I2)
    add_track(board, "NARM", I2, [(82.537, 74.74), (82.537, 80.1), (86.8, 80.1)], 0.2)
    add_via(board, "NARM", 86.8, 80.1, tpl)
    add_track(board, "NARM", F, [(86.8, 80.1), (87.55, 80.1), (88.138, 79.512), (88.138, 78.95)], 0.2)

    # ---- 6. the three nets that no longer exist -------------------------------------------------------------------
    for name in ("NGATE", "OPTO_G_A", "ARM_L"):
        left = [L.describe(board, t) for t in board.GetTracks() if t.GetNetname() == name]
        left += [f"{fp.GetReference()}.{pad.GetNumber()}" for fp in board.GetFootprints() for pad in fp.Pads() if pad.GetNetname() == name]
        if left:
            raise SystemExit(f"{name} should be empty, but still has {left}")
        net = board.FindNet(name)
        if net is not None:
            board.RemoveNative(net)
            LOG.setdefault("nets_removed", []).append(name)


# ------------------------------------------------------------------------------------------------ main
def main():
    if getattr(D, "RESET_INPUT", False):
        raise SystemExit("design.RESET_INPUT is on: round 6 starts from round 4's final board, which is built without "
                         "item 6 (round 4's own builder makes that variant)")
    LOG["start_board_sha256"] = sha256(START)
    if LOG["start_board_sha256"] != START_SHA256:
        raise SystemExit(f"{START.relative_to(STUDY)} is not round 4's final board (sha256 {LOG['start_board_sha256'][:12]}..., "
                         f"expected {START_SHA256[:12]}...): round 6's edits were laid out on that one")
    work = Path(tempfile.mkdtemp(prefix="r6build_"))
    shutil.copy(START, work / f"{PROJECT}.kicad_pcb")
    for ext in ("kicad_pro", "kicad_dru"):
        shutil.copy(R6 / f"{PROJECT}.{ext}", work / f"{PROJECT}.{ext}")
    board = pcbnew.LoadBoard(str(work / f"{PROJECT}.kicad_pcb"))
    tpl = next(t for t in board.GetTracks() if L.is_via(t) and not t.IsLocked() and abs(mm(t.GetWidth(pcbnew.F_Cu)) - 0.6) < 1e-6
               and abs(mm(t.GetDrillValue()) - 0.3) < 1e-6)
    say(f"round 4's board loaded: {len(board.GetFootprints())} parts, {len(board.GetTracks())} tracks and vias")
    say("round 6's edits")
    round6_edits(board, tpl)
    new = [p["ref"] for p in LOG["parts_added"]] + LOG.pop("references_to_place", [])
    if new:
        say("silkscreen: references of the parts round 6 added")
        place_references(board, new)
    say("values and part numbers from design.py; the board against design.py")
    apply_fields(board)
    bad = check_against_design(board)
    if bad:
        for b in bad:
            say("   DIFFERS:", b)
        shutil.rmtree(work, ignore_errors=True)
        raise SystemExit(f"the board and design.py differ in {len(bad)} place(s): nothing written")
    pieces(board)
    if COPPER["changed"] and "--no-refill" not in sys.argv:
        say("zone fill")
        refill(board)
    out = save(board)
    shutil.rmtree(work, ignore_errors=True)
    say(f"saved {out.relative_to(STUDY)}: {len(LOG['fields_changed'])} field changes, {len(LOG['parts_added'])} part(s) added, "
        f"{len(LOG['parts_removed'])} removed, {len(LOG['nets_changed'])} pad(s) on another net, {len(LOG['new_tracks'])} new "
        f"track segments, {len(LOG['new_vias'])} new vias, {len(LOG['failed'])} failure(s); pours "
        f"{'refilled' if LOG['pours_refilled'] else 'as in round 4'}")
    say("the file is round 4's board byte for byte" if LOG["same_bytes_as_round_4s_board"] else
        f"the file differs from round 4's board (sha256 {LOG['board_sha256'][:16]}...)")
    for f in LOG["failed"]:
        say("   FAILED:", f)
    return 1 if LOG["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
