"""Haas post for the fast-track's posted mill programs, for the DM-1 and the VF-4 (issue 486).

The programs in ../../fab/gcode/ were posted by FreeCAD 1.0.2 with its `linuxcnc` post (fab/cam.py) and checked on a
voxel model (fab/sim.py). They are written for "a Haas VF-4 class 3-axis mill" but are not in Haas form: no `%` lines,
no program number, `M6 T31` before the first move, the first XY move at the tool-change height left to chance, and
`M2` at the end (fab/review-r3.md section 7, fix 6). This script rewrites each one for Haas's NGC mill control:

- `%`, an O number (from the setup's name, see `onum`) and a header of comments: piece, setup, holding, stock, G54
  from the stock's corner (as fab/out/setup-sheets.md), each tool with its stick-out, and the run time;
- a safe-start block, `G00 G17 G21 G40 G49 G80 G90 G94`; G21 only checks the units on a Haas, so Setting 9 must
  already be MM (an inch control stops on the G21 line instead of cutting at 25.4 x scale);
- each tool change as `T.. M06`, then the first XY position with the spindle start, then `G43 H.. Z..` to the first
  height (the posts went down in Z at whatever XY the tool change left);
- every rapid that moves XY and Z together is split, Z first going up and XY first going down, so the path is the
  same whether the control runs G00 straight or as a dogleg; an XY rapid below the stock's top becomes a G01 at
  5000 mm/min (cam.py already did this inside Adaptive operations);
- the end as `M09 M05`, `G53 G49 Z0.`, `G53 Y0.` (table to the front) and `M30`.

Nothing is changed in a cutting move: the check (`--check`, run by default) expands both programs, canned cycles
included, and requires the same feed moves, in the same order, to 0.0005 mm and 0.01 mm/min.

    python3 desktop-lpbf/fast-track/shop/programs/haas_post.py          # posts all, checks, writes out/haas-post.md
    python3 desktop-lpbf/fast-track/shop/programs/haas_post.py MK-09c_A # one setup

Standard library only. Writes haas/O<nnnnn>_<setup>.nc and out/haas-post.{json,md}.
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
FAB = FT / "fab"
GDIR = FAB / "gcode"
HDIR = HERE / "haas"
OUT = HERE / "out"
sys.path.insert(0, str(FAB))
import tools as T  # noqa: E402

# Machines (makers' published figures, as ../machines.csv; not read off the shop's machines)
MACHINES = {
    "DM-1": dict(rpm=10000, travel=(508.0, 406.0, 394.0)),
    "VF-4": dict(rpm=8100, travel=(1270.0, 508.0, 635.0)),
}
SAFE_START = "G00 G17 G21 G40 G49 G80 G90 G94"
CORE = set(range(1, 11))     # the library's mills and spot drill keep their numbers (T1-T10)
POCKETS = 18                 # the DM-1's 18+1 side-mount changer; the VF-4's 20-pocket carousel takes them too


def pocket_map(tools_used):
    """library T -> Haas tool number. The VF-4's carousel (umbrella) changer ignores the pocket tool table, so a tool
    number is its pocket (Haas mill NGC manual), and the DM-1 holds 18: T1-T10 keep their numbers, and each program's
    drills (library T20-T40) take 11-18 in the order it first calls them."""
    mp, nxt = {}, 11
    for t in tools_used:
        if t in CORE:
            mp[t] = t
        elif t not in mp:
            if nxt > POCKETS:
                raise RuntimeError("more than %d drills in one program" % (POCKETS - 10))
            mp[t] = nxt
            nxt += 1
    return mp
LINK_FEED = 5000.0          # mm/min for an XY link below the stock's top (as cam.py's g0_links_to_g1)
WORD = re.compile(r"([A-Z])([-+]?\d*\.?\d+)")


def fnum(v, nd=4):
    """Haas number: always a decimal point (X15. not X15), trailing zeros dropped"""
    s = ("%." + str(nd) + "f") % v
    s = s.rstrip("0")
    if s.endswith("."):
        pass
    if s in ("-0.", "+0."):
        s = "0."
    return s


def onum(setup):
    """O number from the setup's name, O1PPLS: PP = the MK number, L = the piece letter (a 1 .. i 9, j 0; none 0),
    S = the setup (A 1 ..). MK-09c_A -> O10931. The leading 1 keeps every mill post out of O09xxx, which Haas's mill
    manual says to avoid; the ST-25Y programs are O2...., the VF-4 rotary ones O3...., the box and fixtures O4....
    The four-bracket programs (brackets4.py) take setups 6 and 7: O10936, O10937."""
    m = re.match(r"MK-(\d\d)([a-z]?)_([A-Z])(\w*)$", setup)
    if not m:
        raise ValueError(setup)
    n, let, su, extra = m.groups()
    li = ((ord(let) - ord("a") + 1) % 10) if let else 0
    si = ord(su) - ord("A") + 1
    return "O1%02d%d%d" % (int(n), li, si)


def clean_comment(s):
    s = s.replace("(", "[").replace(")", "]").upper()
    s = re.sub(r"[^A-Z0-9 .,:;/+\-=*#\[\]_%'\"<>]", "", s.replace("Ø", "D").replace("°", " DEG").replace("±", "+-"))
    return s.strip()[:76]


def wrap_comment(text, width=72):
    """a long comment as several (...) lines, split at spaces, each cleaned for the Haas"""
    words, lines, cur = clean_comment_nolimit(text).split(), [], ""
    for wd in words:
        if cur and len(cur) + 1 + len(wd) > width:
            lines.append(cur)
            cur = "  " + wd
        else:
            cur = (cur + " " + wd) if cur else wd
    if cur:
        lines.append(cur)
    return ["(%s)" % ln for ln in lines]


def clean_comment_nolimit(s):
    s = s.replace("(", "[").replace(")", "]").upper()
    return re.sub(r"[^A-Z0-9 .,:;/+\-=*#\[\]_%'\"<>]", "", s.replace("Ø", "D").replace("°", " DEG").replace("±", "+-")).strip()


def run_minutes(text, rapid=25400.0):
    """feeds as programmed, rapids at 25.4 m/min (fab/tools.py RAPID_MM_MIN), canned cycles expanded"""
    t = 0.0
    for kind, p0, p1, f, arc in expand_moves(text):
        if p0[0] is None or p0[1] is None or p0[2] is None:
            continue
        if kind == "arc":
            cx, cy = p0[0] + arc[0], p0[1] + arc[1]
            r = math.hypot(p0[0] - cx, p0[1] - cy)
            a0, a1 = math.atan2(p0[1] - cy, p0[0] - cx), math.atan2(p1[1] - cy, p1[0] - cx)
            da = (a0 - a1) if arc[2] else (a1 - a0)
            while da <= 1e-12:
                da += 2 * math.pi
            L = math.hypot(r * da, p1[2] - p0[2])
        else:
            L = math.dist(p0, p1)
        t += L / (rapid if kind == "rapid" else max(f or 1.0, 1e-6))
    return t


def tool_line(t):
    v = T.TOOLS[t]
    return "T%d %s, D%.3f, STICK-OUT %.0f%s" % (t, v["name"], v["d"], v["length"],
                                                 (", FLUTES %.1f" % v["edge"]) if v.get("edge") else "")


# ----------------------------------------------------------------------------------------------------------------------
# parse a posted program into blocks
# ----------------------------------------------------------------------------------------------------------------------
def parse(text):
    """-> list of dicts: comment-only lines (op names) and code blocks (words, comment)"""
    blocks = []
    for raw in text.splitlines():
        raw = raw.rstrip()
        if not raw.strip():
            continue
        cm = re.findall(r"\(([^)]*)\)", raw)
        code = re.sub(r"\([^)]*\)", "", raw).strip().upper()
        words = WORD.findall(code)
        blocks.append(dict(raw=raw, comments=cm, code=code, words=[(k, float(v)) for k, v in words]))
    return blocks


def expand_moves(text):
    """Feed and rapid moves of a program (either form), canned cycles (G81/G83, G98/G99) expanded as both controls
    run them. -> list of (kind, p0, p1, feed, arc) with kind in {'rapid', 'feed', 'arc'}; arc = (i, j, cw)."""
    pos = [None, None, None]
    feed, motion, cycle, rmode, cyc = None, 0, None, 98, {}
    moves = []

    def mv(kind, tgt, arc=None):
        p0 = tuple(pos)
        moves.append((kind, p0, tuple(tgt), feed if kind != "rapid" else None, arc))
        pos[:] = tgt

    for b in parse(text):
        w = b["words"]
        gs = [v for k, v in w if k == "G"]
        p = {k: v for k, v in w if k not in "GMNOT"}
        if "F" in p:
            feed = p["F"]
        if any(g == 53 for g in gs):        # machine-coordinate return at the end (Haas form): not a work move
            continue
        newc = None
        for g in gs:
            if g in (0, 1, 2, 3):
                motion, cycle = int(g), None
            elif g in (81, 83):
                newc = int(g)
            elif g == 80:
                cycle = None
            elif g in (98, 99):
                rmode = int(g)
        if newc is not None:
            cycle = newc
            cyc = dict(init=pos[2])
        hx = any(k in p for k in "XYZ")
        if cycle is not None and (hx or "R" in p):
            for k in ("R", "Q", "Z"):
                if k in p:
                    cyc[k] = p[k]
            x, y = p.get("X", pos[0]), p.get("Y", pos[1])
            r, zb, q = cyc["R"], cyc["Z"], cyc.get("Q") if cycle == 83 else None
            init = cyc["init"] if cyc.get("init") is not None else r
            zc = max(init, r) if rmode == 98 else r
            if pos[2] is not None and pos[2] < r:
                mv("rapid", [pos[0], pos[1], r])
            mv("rapid", [x, y, pos[2] if (pos[2] is not None and pos[2] >= r) else r])
            mv("rapid", [x, y, r])
            if q:
                d = r
                while d > zb + 1e-9:
                    n = max(d - q, zb)
                    mv("feed", [x, y, n])
                    d = n
                    if d > zb + 1e-9:
                        mv("rapid", [x, y, r])
                        mv("rapid", [x, y, d + 0.5])
            else:
                mv("feed", [x, y, zb])
            mv("rapid", [x, y, zc])
            continue
        if not hx:
            continue
        tgt = [p.get("X", pos[0]), p.get("Y", pos[1]), p.get("Z", pos[2])]
        if motion == 0:
            mv("rapid", tgt)
        elif motion == 1:
            mv("feed", tgt)
        else:
            mv("arc", tgt, (p.get("I", 0.0), p.get("J", 0.0), motion == 2))
    return moves


# ----------------------------------------------------------------------------------------------------------------------
# the post
# ----------------------------------------------------------------------------------------------------------------------
def fmt_words(pairs):
    out = []
    for k, v in pairs:
        if k in "GM":
            out.append("%s%02d" % (k, int(v)) if float(v).is_integer() else "%s%s" % (k, fnum(v, 1)))
        elif k in "TH":
            out.append("%s%d" % (k, int(v)))
        elif k == "S":
            out.append("S%d" % int(round(v)))
        elif k == "F":
            out.append("F%s" % fnum(v, 3))
        else:
            out.append("%s%s" % (k, fnum(v, 4)))
    return " ".join(out)


# Pieces redrawn since their G-code was made: the post still writes them, but each program ends (M30) before any
# motion, behind a comment that says why. MK-22b: redrawn Dec 29 on PR 294 (shop/mk-22b), a plain sleeve sawn
# across both walls and a bought collar; its new program is written in Mastercam from that folder's STEP and drawing.
SUPERSEDED = {
    "MK-22b": ["SUPERSEDED 2026-12-29: MK-22B WAS REDRAWN [PR 294, SHOP/MK-22B]",
               "THIS IS THE OLD BOSS-AND-M4 PIECE. DO NOT RUN IT.",
               "THE M30 BELOW ENDS THE PROGRAM BEFORE ANY MOTION"],
}
SUPERSEDED_STOP = "M30"


def post(setup, cam_setup=None, spec=None, z_top=None, header_extra=()):
    """Haas text for one posted setup. z_top: the stock's top in program Z (from cam.json), for the low-link rule."""
    src = (GDIR / (setup + ".ngc")).read_text()
    blocks = parse(src)
    out = ["%", "%s (%s)" % (onum(setup), clean_comment(setup + " " + (spec or {}).get("name", "")))]
    if setup.split("_")[0] in SUPERSEDED:
        out += ["(%s)" % m for m in SUPERSEDED[setup.split("_")[0]]] + [SUPERSEDED_STOP]
    hdr = ["POSTED %s BY SHOP/PROGRAMS/HAAS_POST.PY" % time.strftime("%Y-%m-%d"),
           "FROM FAB/GCODE/%s.NGC [FREECAD 1.0.2, VOXEL-CHECKED BY FAB/SIM.PY]" % setup.upper(),
           "HAAS DM-1 OR VF-4. SETTING 9 MUST BE MM. NOT PROVEN ON A MACHINE"]
    if cam_setup:
        x0, y0, z0, sl, sw, sh = cam_setup["stock_box_setup"]
        hdr.append("SETUP: %s" % (cam_setup.get("label") or ""))
        hdr.append("G54 = STOCK TOP FRONT-LEFT CORNER SHIFTED BY X%s Y%s Z%s" % (fnum(-x0, 3), fnum(-y0, 3),
                                                                             fnum(-(z0 + sh), 3)))
        hdr.append("STOCK BOX IN THIS SETUP: %.1f X %.1f X %.1f" % (sl, sw, sh))
        hdr.append("RUN TIME %.2f MIN [FEEDS AS PROGRAMMED, RAPIDS 25.4 M/MIN; NO TOOL CHANGES]" % run_minutes(src))
    if spec:
        su = next((s for s in spec.get("setups", []) if s["name"] == setup), {})
        if su.get("hold"):
            hdr.append("HOLD: %s" % su["hold"])
        hdr.append("STOCK: %s" % spec.get("stock", ""))
    hdr += list(header_extra)
    tools_used = []
    for b in blocks:
        ms = [v for k, v in b["words"] if k == "M"]
        if 6 in ms:
            t = int(next(v for k, v in b["words"] if k == "T"))
            if t not in tools_used:
                tools_used.append(t)
    pm = pocket_map(tools_used)
    hdr += ["TOOLS [HAAS NUMBER = POCKET; LIBRARY NUMBER FROM FAB/TOOLS.PY]:"] + [
        "T%d = LIBRARY %s" % (pm[t], tool_line(t)) for t in tools_used]
    for h in hdr:
        out += wrap_comment(h)
    out.append(SAFE_START)

    stats = dict(split_rapids=0, low_links=0, tool_changes=0, max_s=0, max_f=0.0, lines_in=len(blocks))
    pos = [None, None, None]
    motion, cycle = None, False
    pending = None          # tool change waiting for its first XY and Z: dict(t, s)
    coolant = False
    restore_f = None
    last_f = None
    nblk = 0
    i = 0
    skip_pre = True
    while i < len(blocks):
        b = blocks[i]
        i += 1
        code, w = b["code"], b["words"]
        cms = b["comments"]
        if not code:
            for c in cms:
                m = re.match(r"begin operation: (.*)", c)
                if m and not m.group(1).startswith("TC"):
                    out.append("(%s)" % clean_comment("OP: " + m.group(1)))
            continue
        gs = [v for k, v in w if k == "G"]
        ms = [int(v) for k, v in w if k == "M"]
        p = {k: v for k, v in w if k not in "GM"}
        # preamble and postamble lines: replaced by our own
        if gs and set(gs) <= {17, 54, 40, 49, 80, 90, 21} and (len(gs) > 1 or gs == [21]) and not ms and not any(k in p for k in "XYZ"):
            continue                                 # the posts' preamble and postamble modal lines
        if 2 in ms or 30 in ms:
            continue
        if ms == [5] and not p and not gs:          # M5 before a tool change, or the postamble's M05
            continue
        if 6 in ms:
            skip_pre = False
            t = int(p["T"])
            # the M3 S.. and G43 H.. lines follow; read them
            s = None
            j = i
            while j < len(blocks) and j < i + 6:
                bj = blocks[j]
                mj = [int(v) for k, v in bj["words"] if k == "M"]
                pj = {k: v for k, v in bj["words"] if k not in "GM"}
                if 3 in mj and "S" in pj:
                    s = int(pj["S"])
                j += 1
            nblk += 1
            stats["tool_changes"] += 1
            out.append("N%d (%s)" % (nblk, clean_comment(tool_line(t))[:70]))
            out.append("T%d M06" % pm[t])
            pending = dict(t=t, s=s)
            pos = [None, None, None]
            continue
        if 43 in gs and "H" in p and not any(k in p for k in "XYZ"):
            continue                                 # G43 goes with the first Z move
        if 3 in ms and "S" in p and not any(k in p for k in "XYZ"):
            stats["max_s"] = max(stats["max_s"], int(p["S"]))
            continue                                 # S M03 goes with the first XY move
        if ms in ([8], [9]) and not gs and not p:
            out.append("M%02d" % ms[0])
            coolant = ms[0] == 8
            continue
        if gs == [90] and not p:
            continue
        if gs == [98] and not p:
            out.append("G98")
            continue
        if gs == [80] and not p:
            out.append("G80")
            cycle = False
            continue
        if "F" in p:
            last_f = p["F"]
            stats["max_f"] = max(stats["max_f"], p["F"])
        # motion
        g_mot = [g for g in gs if g in (0, 1, 2, 3, 81, 83)]
        if g_mot:
            motion = int(g_mot[-1])
            cycle = motion in (81, 83)
        has = {k: p[k] for k in "XYZ" if k in p}
        if g_mot and not has and not any(k in p for k in "IJKRQ"):
            continue                                 # a bare G0 or G1: only sets the motion mode
        if pending is not None and has:
            # first move after a tool change: XY first (with the spindle), then G43 to the first Z
            xy = None
            z_first = has.get("Z")
            if "X" in has or "Y" in has:
                xy = (has.get("X"), has.get("Y"))
            else:
                # Z only: look ahead for the first XY
                for bj in blocks[i:i + 40]:
                    pj = {k: v for k, v in bj["words"] if k not in "GM"}
                    if "X" in pj or "Y" in pj:
                        xy = (pj.get("X"), pj.get("Y"))
                        break
            words = [("G", 0), ("G", 90), ("G", 54)]
            if xy and xy[0] is not None:
                words.append(("X", xy[0]))
            if xy and xy[1] is not None:
                words.append(("Y", xy[1]))
            words += [("S", pending["s"] or 0), ("M", 3)]
            out.append(fmt_words(words))
            pos[0] = xy[0] if xy else None
            pos[1] = xy[1] if xy else None
            if z_first is None:
                # first move is XY only (the Custom ops): G43 goes to the first Z the program rapids to next
                for bj in blocks[i:i + 10]:
                    gj = [v for k, v in bj["words"] if k == "G"]
                    pj = {k: v for k, v in bj["words"] if k not in "GM"}
                    if "Z" in pj:
                        if 0 not in gj and motion != 0:
                            raise RuntimeError("%s: tool T%d's first Z is not a rapid" % (setup, pending["t"]))
                        z_first = pj["Z"]
                        break
                if z_first is None:
                    raise RuntimeError("%s: tool T%d's first move has no Z" % (setup, pending["t"]))
            out.append("G43 H%d Z%s" % (pm[pending["t"]], fnum(z_first)))
            pos[2] = z_first
            pending = None
            if motion == 0 and not cycle:
                # this block was the first rapid: we have done its Z and its XY; anything left?
                rest_xy = (has.get("X", pos[0]), has.get("Y", pos[1]))
                if (rest_xy[0] is not None and abs(rest_xy[0] - pos[0]) > 1e-9) or \
                        (rest_xy[1] is not None and abs(rest_xy[1] - pos[1]) > 1e-9):
                    out.append(fmt_words([("G", 0), ("X", rest_xy[0]), ("Y", rest_xy[1])]))
                    pos[0], pos[1] = rest_xy
                continue
        if cycle and (has or "R" in p):
            # canned cycle block: copy (Haas G81/G83 take the same X Y Z R Q F)
            words = [("G", motion)] if g_mot else []
            if 98 in gs:
                words = [("G", 98)] + words
            for k in ("X", "Y", "Z", "R", "Q", "F"):
                if k in p:
                    words.append((k, p[k]))
            out.append(fmt_words(words))
            if "X" in p:
                pos[0] = p["X"]
            if "Y" in p:
                pos[1] = p["Y"]
            continue
        if motion == 0 and has:
            tgt = [has.get("X", pos[0]), has.get("Y", pos[1]), has.get("Z", pos[2])]
            mxy = ("X" in has and (pos[0] is None or abs(has["X"] - pos[0]) > 1e-9)) or \
                  ("Y" in has and (pos[1] is None or abs(has["Y"] - pos[1]) > 1e-9))
            mz = "Z" in has and (pos[2] is None or abs(has["Z"] - pos[2]) > 1e-9)
            if not mxy and not mz:
                continue
            if mxy and mz:
                stats["split_rapids"] += 1
                if tgt[2] > pos[2]:
                    out.append("G00 Z%s" % fnum(tgt[2]))
                    out.append(fmt_words([("G", 0)] + [(k, has[k]) for k in "XY" if k in has]))
                else:
                    out.append(fmt_words([("G", 0)] + [(k, has[k]) for k in "XY" if k in has]))
                    out.append("G00 Z%s" % fnum(tgt[2]))
            elif mxy and z_top is not None and pos[2] is not None and pos[2] < z_top - 1e-6:
                stats["low_links"] += 1
                out.append(fmt_words([("G", 1)] + [(k, has[k]) for k in "XY" if k in has] + [("F", LINK_FEED)]))
                restore_f = last_f
            else:
                out.append(fmt_words([("G", 0)] + [(k, has[k]) for k in "XYZ" if k in has]))
            pos[:] = tgt
            continue
        if motion in (1, 2, 3) and (has or "I" in p or "J" in p):
            words = [("G", motion)] + [(k, p[k]) for k in ("X", "Y", "Z", "I", "J", "K") if k in p]
            if "F" in p:
                words.append(("F", p["F"]))
                restore_f = None
            elif restore_f is not None:
                words.append(("F", restore_f))
                restore_f = None
            out.append(fmt_words(words))
            for k in "XYZ":
                if k in p:
                    pos["XYZ".index(k)] = p[k]
            continue
        # anything else is unexpected in these posts
        raise RuntimeError("%s: unhandled block %r" % (setup, b["raw"]))
    out += (["M09"] if coolant else []) + ["M05", "G53 G49 Z0.", "G53 Y0.", "M30", "%"]
    return "\n".join(out) + "\n", stats, [(t, pm[t]) for t in tools_used]


def compare(src_text, haas_text, tol=5e-4):
    """The same cutting moves, in order; rapids may differ. A cutting move is a feed move at any feed but the link
    feed (cam.py's and this post's G01 F5000 links); each link in the Haas program must be the same straight segment
    as a rapid or link in the source (the segment fab/sim.py checked). -> (ok, n_cut, message)"""
    def cut(ms):
        return [m for m in ms if m[0] != "rapid" and not (m[0] == "feed" and m[3] is not None and
                                                           abs(m[3] - LINK_FEED) < 1e-6)]
    sa, sb = expand_moves(src_text), expand_moves(haas_text)
    a, b = cut(sa), cut(sb)
    if len(a) != len(b):
        return False, len(a), "cutting moves %d vs %d" % (len(a), len(b))
    for k, (ma, mb) in enumerate(zip(a, b)):
        if ma[0] != mb[0]:
            return False, len(a), "move %d kind %s vs %s" % (k, ma[0], mb[0])
        for pa, pb in ((ma[1], mb[1]), (ma[2], mb[2])):
            for u, v in zip(pa, pb):
                if (u is None) != (v is None) or (u is not None and abs(u - v) > tol):
                    return False, len(a), "move %d point %s vs %s" % (k, pa, pb)
        if ma[3] is not None and mb[3] is not None and abs(ma[3] - mb[3]) > 0.01:
            return False, len(a), "move %d feed %s vs %s" % (k, ma[3], mb[3])
        if ma[4] != mb[4] and (ma[4] is None or mb[4] is None or any(abs(u - v) > tol for u, v in zip(ma[4][:2], mb[4][:2]))
                               or ma[4][2] != mb[4][2]):
            return False, len(a), "move %d arc %s vs %s" % (k, ma[4], mb[4])
    src_links = {(tuple(round(c, 3) for c in m[1]), tuple(round(c, 3) for c in m[2])) for m in sa
                 if m[0] == "rapid" or (m[0] == "feed" and m[3] is not None and abs(m[3] - LINK_FEED) < 1e-6)
                 if None not in m[1]}
    for m in sb:
        if m[0] == "feed" and m[3] is not None and abs(m[3] - LINK_FEED) < 1e-6 and None not in m[1]:
            key = (tuple(round(c, 3) for c in m[1]), tuple(round(c, 3) for c in m[2]))
            if key not in src_links:
                return False, len(a), "link %s -> %s is not a segment of the source" % key
    return True, len(a), "same %d cutting moves" % len(a)


def rapid_audit(haas_text, z_top):
    """every rapid in the Haas text moves either Z alone or XY alone; XY rapids run at or above the stock's top
    (or are canned-cycle positioning at the cycle's clearance plane). -> list of problems"""
    probs = []
    pos = [None, None, None]
    motion = None
    for ln in haas_text.splitlines():
        code = re.sub(r"\([^)]*\)", "", ln).strip()
        if not code or code == "%" or code.startswith("O") or code.startswith("N"):
            continue
        w = WORD.findall(code)
        gs = [float(v) for k, v in w if k == "G"]
        p = {k: float(v) for k, v in w if k in "XYZ"}
        if 53 in gs:
            continue
        for g in gs:
            if g in (0, 1, 2, 3, 81, 83):
                motion = g
        if motion == 0 and p:
            mxy = any(k in p and (pos["XY".index(k)] is None or abs(p[k] - pos["XY".index(k)]) > 1e-9) for k in "XY")
            mz = "Z" in p and pos[2] is not None and abs(p["Z"] - pos[2]) > 1e-9
            if mxy and mz:
                probs.append("XY and Z in one rapid: " + code)
            if mxy and z_top is not None and pos[2] is not None and pos[2] < z_top - 1e-6:
                probs.append("XY rapid at Z %.3f below the stock top %.3f: %s" % (pos[2], z_top, code))
        if motion in (0, 1, 2, 3):
            for k in "XYZ":
                if k in p:
                    pos["XYZ".index(k)] = p[k]
        elif motion in (81, 83):
            for k in "XY":
                if k in p:
                    pos["XY".index(k)] = p[k]
    return probs


def main(argv):
    cam = json.loads((FAB / "out" / "cam.json").read_text())
    cam_by = {s["setup"]: s for s in cam["setups"]}
    spec_path = FAB / "out" / "pieces.json"
    spec = json.loads(spec_path.read_text())
    pcs = {p["pid"]: p for p in spec["pieces"]}
    setups = sorted(p.stem for p in GDIR.glob("*.ngc"))
    if argv:
        setups = [s for s in setups if s in argv or s.split("_")[0] in argv]
    HDIR.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    rows, nums = [], {}
    for su in setups:
        cs = cam_by.get(su)
        pid = su.rsplit("_", 1)[0]
        z_top = None
        if cs:
            x0, y0, z0, sl, sw, sh = cs["stock_box_setup"]
            z_top = z0 + sh
        txt, st, tl = post(su, cs, pcs.get(pid), z_top)
        on = onum(su)
        if on in nums:
            raise RuntimeError("O number %s for both %s and %s" % (on, nums[on], su))
        nums[on] = su
        path = HDIR / ("%s_%s.nc" % (on, su))
        path.write_text(txt)
        ok, nf, msg = compare((GDIR / (su + ".ngc")).read_text(), txt)
        probs = rapid_audit(txt, z_top)
        t_src, t_haas = run_minutes((GDIR / (su + ".ngc")).read_text()), run_minutes(txt)
        rows.append(dict(setup=su, onum=on, file=str(path.relative_to(HERE)), tools=tl, ok=ok, feed_moves=nf, check=msg,
                         min_src=round(t_src, 3), min_haas=round(t_haas, 3),
                         rapid_problems=probs, **st,
                         fits={m: st["max_s"] <= v["rpm"] for m, v in MACHINES.items()},
                         run_min=cs["total_min"] if cs else None))
        if not ok or probs:
            print("PROBLEM", su, msg, probs[:3])
    n_ok = sum(r["ok"] and not r["rapid_problems"] for r in rows)
    summ = dict(made=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), n=len(rows), n_ok=n_ok,
                split_rapids=sum(r["split_rapids"] for r in rows), low_links=sum(r["low_links"] for r in rows),
                tool_changes=sum(r["tool_changes"] for r in rows), max_s=max(r["max_s"] for r in rows),
                max_f=max(r["max_f"] for r in rows), feed_moves=sum(r["feed_moves"] for r in rows),
                tools=sorted({t for r in rows for t, _ in r["tools"]}),
                max_pocket=max(p for r in rows for _, p in r["tools"]),
                min_src=round(sum(r["min_src"] for r in rows), 1), min_haas=round(sum(r["min_haas"] for r in rows), 1))
    if not argv:
        (OUT / "haas-post.json").write_text(json.dumps(dict(summary=summ, programs=rows), indent=1) + "\n")
        write_md(summ, rows)
    print("posted %d programs, %d pass the check (same feed moves; rapids Z-or-XY, none low): %d rapids split, %d low "
          "links made G01, max S %d, max F %.0f" % (summ["n"], n_ok, summ["split_rapids"], summ["low_links"],
                                                   summ["max_s"], summ["max_f"]))
    return 0 if n_ok == len(rows) else 1


def write_md(summ, rows):
    L = ["# Haas post: every posted mill program, for the DM-1 and the VF-4", "",
         "Generated by [`../haas_post.py`](../haas_post.py) on %s. Each program in [`../../../fab/gcode/`](../../../fab/gcode/) "
         "is rewritten for Haas's mill control into [`../haas/`](../haas/). The check expands both programs (canned "
         "cycles included) and requires the same feed moves in the same order; every rapid in the Haas program moves "
         "Z alone or XY alone, and no XY rapid runs below the stock's top. **Proven only in simulation:** the source "
         "programs were voxel-checked by `fab/sim.py`; none has run on a machine." % summ["made"], "",
         "| | |", "|---|---:|",
         "| programs posted | %d |" % summ["n"],
         "| pass the check | %d |" % summ["n_ok"],
         "| cutting moves compared | %d |" % summ["feed_moves"],
         "| tool changes | %d |" % summ["tool_changes"],
         "| rapids split into Z, then XY (or XY, then Z) | %d |" % summ["split_rapids"],
         "| XY rapids below the stock's top made G01 F%d | %d |" % (LINK_FEED, summ["low_links"]),
         "| highest spindle speed | %d rpm (DM-1 10,000; VF-4 8,100) |" % summ["max_s"],
         "| highest feed | %.0f mm/min |" % summ["max_f"],
         "| library tools used | %s |" % ", ".join("T%d" % t for t in summ["tools"]),
         "| highest Haas tool number (pocket) | %d (DM-1 holds 18, VF-4 20) |" % summ["max_pocket"],
         "| run time, all programs (feeds as programmed, rapids 25.4 m/min, no tool changes) | %.1f min as posted by "
         "FreeCAD, %.1f min in Haas form |" % (summ["min_src"], summ["min_haas"]), "",
         "Tools are given as Haas number = library number (`fab/tools.py`): T1-T10 keep theirs, and each program's "
         "drills take 11-18, because the VF-4's carousel changer reads a tool number as its pocket and the DM-1 has 18 "
         "(Haas's mill manual; the makers' pages for the changers).", "",
         "| Program | Setup | Tools (Haas = library) | Cutting moves | Rapids split | Low links made G01 | Check | Run (min) |",
         "|---|---|---|---:|---:|---:|---|---:|"]
    for r in rows:
        L.append("| [`%s`](../%s) | %s | %s | %d | %d | %d | %s | %.2f |" % (
            r["onum"], r["file"], r["setup"], " ".join("T%d=%d" % (p, t) for t, p in r["tools"]), r["feed_moves"],
            r["split_rapids"], r["low_links"], "pass" if r["ok"] and not r["rapid_problems"] else "**fail**: " + r["check"],
            r["min_haas"]))
    (OUT / "haas-post.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
