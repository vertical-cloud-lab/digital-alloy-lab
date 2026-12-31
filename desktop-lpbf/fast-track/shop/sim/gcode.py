"""Haas-dialect G-code to a list of tool moves, for gsim.py.

What it reads: %, O numbers, N numbers, ( ) comments (the last "(OP: ...)" comment names the operation), ";" comments,
G00/G01/G02/G03 (G17, G18 and G19 arcs, I/J/K centers or R), G20/G21, G90/G91, G43 H / G49, G54, G80, the canned
cycles G73/G74/G81/G82/G83/G84/G85/G86/G89 (with R, Z, Q, P, L and G98/G99), G04 dwell, G28 and G53 homing,
T.. M06, M03/M04/M05, M08/M09, M10/M11 (A brake), M00/M01/M02/M30, F, S and A words.

Positions are the tool TIP in the setup's work coordinates (G54). With G43 active the programmed Z is the tip; without
it (after G49, or before the first G43) the programmed Z is the spindle gauge line, so tip = Z - gauge length. The
machine's Z home puts the gauge line at machine Z 0, so the tip is then at WCS z = -gauge_len - wcs_z.

Canned cycles are expanded into rapid and feed moves the way a Haas runs them: rapid to the hole at the current Z,
rapid to R, then feed (G81), feed and dwell (G82), peck by Q with a full retract to R and a rapid back down to
Setting 22's delta above the last depth (G83), peck by Q with a small retract of that delta (G73), feed in and feed
out (G84/G74 taps, G85, G89) or feed in and rapid out (G86); then back to R (G99) or the initial plane (G98).

Not simulated (each one is reported as a warning): cutter radius compensation (G41/G42), G93/G95 feed modes,
work offsets other than G54, G52/G92 shifts, subprograms (M97/M98) and anything else this file doesn't know.
"""
from __future__ import annotations

import math
import re

WORD = re.compile(r"([A-Z])\s*([-+]?(?:\d+\.?\d*|\.\d+))")
OP_RE = re.compile(r"\(\s*OP\s*:\s*([^)]*?)\s*\)", re.I)
COMMENT = re.compile(r"\([^)]*\)")
CYCLES = {73, 74, 81, 82, 83, 84, 85, 86, 89}
KNOWN_G = {0, 1, 2, 3, 4, 10, 17, 18, 19, 20, 21, 28, 40, 43, 49, 53, 54, 80, 90, 91, 94, 98, 99, 187} | CYCLES
KNOWN_M = {0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 30}


def _num(v):
    """'5.' -> 5.0; G and M codes come through as floats too (G00 -> 0.0)"""
    return float(v)


def parse(text, gauge, wcs_z, delta_z=1.27):
    """text: the program; gauge: {tool number: gauge length (mm)}; wcs_z: machine z of the G54 origin (the
    job's wcs_in_machine[2]); delta_z: Haas Setting 22 (G73 retract and G83 clearance), mm.

    Returns (moves, warnings). Each move is a dict:
      line (1-based line in the file), n (N number or None), src (the source line, trimmed), kind ("rapid", "feed",
      "a" for a pure rotary move, "toolchange", "dwell"), p0, p1 (tip, WCS, mm), a0, a1 (A, deg), feed (mm/min or
      None), arc (None or dict(center, axes, cw, sweep, radius)), tool, op, spindle (True if turning), brake
      (True = M10 clamped, False = M11 released, None = unknown), cycle ("G83" etc. or None), seconds (dwell or
      tool change only; gsim.py times the moves)."""
    warn = []
    moves = []
    seen_warn = set()

    def w(msg, key=None):
        key = key or msg
        if key not in seen_warn:
            seen_warn.add(key)
            warn.append(msg)

    st = dict(u=1.0, absolute=True, plane=17, motion=None, cycle=None, retract=98, comp=False, feed=None,
              spindle=False, tool=None, next_tool=None, op="", brake=None)
    pos = [None, None, None]    # tip, WCS
    a_pos = 0.0
    cyc = {}                    # canned cycle data: init_z, R, Z, Q, P
    line_no, n_no, src = 0, None, ""

    def gl(tool=None):
        t = st["tool"] if tool is None else tool
        if t is None:
            return 0.0
        if t not in gauge:
            raise ValueError("line %d: tool T%d is not in the job's tools" % (line_no, t))
        return gauge[t]

    def home_z(tool=None):
        return -gl(tool) - wcs_z

    def emit(kind, p1, a1=None, feed=None, arc=None, cycle=None, seconds=0.0):
        nonlocal pos, a_pos
        p0 = list(pos)
        if p0[2] is None:
            p0[2] = home_z()
        # an unknown start (first move of the program): it starts at its own target in X and Y
        if p0[0] is None:
            p0[0] = p1[0]
        if p0[1] is None:
            p0[1] = p1[1]
        p1 = [p0[i] if p1[i] is None else p1[i] for i in range(3)]
        if p1[0] is None or p1[1] is None:      # an A move before any X/Y position is known
            if kind in ("rapid", "feed"):
                w("line %d: a move before the tool's X/Y position is known: taken as X0 Y0" % line_no, "xyunknown")
            p0 = [0.0 if v is None else v for v in p0]
            p1 = [0.0 if v is None else v for v in p1]
        a1 = a_pos if a1 is None else a1
        if kind in ("rapid", "feed"):
            if st["tool"] is None:
                w("line %d: motion with no tool loaded (no T.. M06 yet); simulated as a bare spindle" % line_no,
                  "notool")
            same = max(abs(p1[i] - p0[i]) for i in range(3)) < 1e-9 and abs(a1 - a_pos) < 1e-9
            if same and arc is None:
                pos = p1
                return
            if max(abs(p1[i] - p0[i]) for i in range(3)) < 1e-9 and arc is None:
                kind = "a"
        moves.append(dict(line=line_no, n=n_no, src=src[:120], kind=kind, p0=tuple(p0), p1=tuple(p1), a0=a_pos,
                          a1=a1, feed=feed, arc=arc, tool=st["tool"], op=st["op"], spindle=st["spindle"],
                          brake=st["brake"], cycle=cycle, seconds=seconds))
        pos = list(p1)
        a_pos = a1

    def z_tip(zcmd):
        return zcmd - (0.0 if st["comp"] else gl())

    def canned(x, y, a_new):
        """one hole of the active canned cycle at (x, y), with an optional A index first"""
        c = st["cycle"]
        r_tip = z_tip(cyc["R"])
        zb = z_tip(cyc["Z"])
        if a_new is not None and abs(a_new - a_pos) > 1e-9:
            emit("rapid", list(pos), a1=a_new, cycle="G%02d" % c)
        cur_z = pos[2] if pos[2] is not None else home_z()
        emit("rapid", [x, y, cur_z], cycle="G%02d" % c)
        emit("rapid", [x, y, r_tip], cycle="G%02d" % c)
        f = st["feed"]
        tag = "G%02d" % c
        q = cyc.get("Q") if c in (73, 83) else None
        if q is not None and q <= 0:
            q = None
        if q:
            # G83: feed a peck, rapid out to R, rapid back down to delta above the last depth, feed the next peck.
            # G73: feed a peck, rapid up by delta, feed the next peck from there.
            depth = r_tip
            while depth > zb + 1e-9:
                nxt = max(depth - q, zb)
                if c == 83 and depth < r_tip - 1e-9:
                    emit("rapid", [x, y, depth + delta_z], cycle=tag)
                emit("feed", [x, y, nxt], feed=f, cycle=tag)
                depth = nxt
                if depth > zb + 1e-9:
                    emit("rapid", [x, y, r_tip if c == 83 else depth + delta_z], cycle=tag)
        else:
            emit("feed", [x, y, zb], feed=f, cycle=tag)
        if c in (82, 89) and cyc.get("P"):
            emit("dwell", [x, y, zb], seconds=_dwell_s(cyc["P"]), cycle=tag)
        back = r_tip if st["retract"] == 99 else max(r_tip, cyc["init_z"])
        if c in (74, 84, 85, 89):
            emit("feed", [x, y, r_tip], feed=f, cycle=tag)
            if back > r_tip + 1e-9:
                emit("rapid", [x, y, back], cycle=tag)
        else:
            emit("rapid", [x, y, back], cycle=tag)

    for line_no, raw in enumerate(text.splitlines(), 1):
        src = raw.strip()
        m = OP_RE.search(raw)
        if m:
            st["op"] = m.group(1).strip()
        line = COMMENT.sub(" ", raw.split(";")[0]).upper().strip()
        if not line or line.startswith("%"):
            continue
        words = WORD.findall(line)
        if not words:
            continue
        gs = [_num(v) for k, v in words if k == "G"]
        ms = [int(_num(v)) for k, v in words if k == "M"]
        p, raw_w = {}, {}
        for k, v in words:
            if k not in "GMN" and k != "O":
                p[k] = _num(v)
                raw_w[k] = v
        n_no = next((int(_num(v)) for k, v in words if k == "N"), None)
        if any(k == "O" for k, _ in words) and not gs and not ms and not any(k in "XYZA" for k in p):
            continue
        if "F" in p:
            st["feed"] = p["F"] * st["u"]
        if "T" in p:
            st["next_tool"] = int(p["T"])
        for mc in ms:
            if mc not in KNOWN_M:
                w("line %d: M%02d is not simulated" % (line_no, mc), "M%d" % mc)
        if 6 in ms:
            t = int(p["T"]) if "T" in p else st["next_tool"]
            if t is None:
                raise ValueError("line %d: M06 with no tool number" % line_no)
            if pos[2] is not None and st["tool"] is not None:
                # the Haas goes to Z home before the change (the move is part of the tool change)
                emit("rapid", [pos[0], pos[1], home_z()])
            st["tool"] = t
            st["spindle"] = False
            st["comp"] = False
            gl(t)
            emit("toolchange", [pos[0], pos[1], home_z(t)], seconds=0.0)
            pos[2] = home_z(t)
        elif st["tool"] is None and "T" in p and any(k in p for k in "XYZ"):
            st["tool"] = int(p["T"])
        if 3 in ms or 4 in ms:
            st["spindle"] = True
        if 5 in ms:
            st["spindle"] = False
        if 10 in ms:
            st["brake"] = True
        if 11 in ms:
            st["brake"] = False
        # modal G codes first, then the motion of the line
        new_cycle = None
        home28 = home53 = False
        for gc in gs:
            gi = int(round(gc)) if abs(gc - round(gc)) < 1e-6 else None
            if gi is None or gi not in KNOWN_G:
                if gi in (41, 42):
                    w("line %d: cutter radius compensation G%d is NOT simulated: the path is cut as programmed" %
                      (line_no, gi), "G41")
                elif gi in (55, 56, 57, 58, 59, 154):
                    w("line %d: work offset G%s: only G54 is simulated (the job gives one wcs_in_machine)" %
                      (line_no, gc), "G55")
                else:
                    w("line %d: G%s is not simulated" % (line_no, gc), "G%s" % gc)
                continue
            if gi in (0, 1, 2, 3):
                st["motion"], st["cycle"] = gi, None
            elif gi in CYCLES:
                new_cycle = gi
            elif gi == 80:
                st["cycle"] = None
                st["motion"] = None
            elif gi == 20:
                st["u"] = 25.4
            elif gi == 21:
                st["u"] = 1.0
            elif gi == 90:
                st["absolute"] = True
            elif gi == 91:
                st["absolute"] = False
            elif gi in (17, 18, 19):
                st["plane"] = gi
            elif gi == 43:
                st["comp"] = True
                h = p.get("H")
                if h is not None and st["tool"] is not None and int(h) != st["tool"]:
                    w("line %d: G43 H%d with T%d in the spindle: simulated with T%d's length" %
                      (line_no, int(h), st["tool"], st["tool"]), "H%d" % line_no)
            elif gi == 49:
                st["comp"] = False
            elif gi in (98, 99):
                st["retract"] = gi
            elif gi == 4:
                emit("dwell", list(pos), seconds=_dwell_s(raw_w.get("P", "0")))
            elif gi == 28:
                home28 = True
            elif gi == 53:
                home53 = True
        u = st["u"]
        if st["feed"] is not None and "F" in p:
            st["feed"] = p["F"] * u
        has_xyz = any(k in p for k in "XYZ")
        has_a = "A" in p

        def tgt():
            x, y, z = pos
            if st["absolute"]:
                x = p["X"] * u if "X" in p else x
                y = p["Y"] * u if "Y" in p else y
                z = z_tip(p["Z"] * u) if "Z" in p else z
            else:
                x = (x or 0.0) + p.get("X", 0.0) * u
                y = (y or 0.0) + p.get("Y", 0.0) * u
                z = (z if z is not None else home_z()) + p.get("Z", 0.0) * u
            a1 = None
            if has_a:
                a1 = p["A"] if st["absolute"] else a_pos + p["A"]
            return [x, y, z], a1

        if home28:
            # G28: through the intermediate point (absolute or incremental) to machine home on the named axes
            mid, a_mid = tgt()
            if has_xyz:
                emit("rapid", mid)
                end = list(pos)
                if "Z" in p:
                    end[2] = home_z()
                if "X" in p or "Y" in p:
                    w("line %d: G28 X/Y: the machine's X/Y home is not modeled; the tool stays in X and Y" % line_no,
                      "G28XY")
                emit("rapid", end)
            if has_a:
                emit("rapid", list(pos), a1=0.0)
            continue
        if home53:
            # G53: machine coordinates; only Z is modeled (Z0 = home, gauge line at machine Z 0)
            end = list(pos)
            if "Z" in p:
                end[2] = p["Z"] * u - gl() - wcs_z
            if "X" in p or "Y" in p:
                w("line %d: G53 X/Y moves are not modeled; the tool stays in X and Y" % line_no, "G53XY")
            emit("rapid", end)
            continue
        if new_cycle is not None:
            st["cycle"] = new_cycle
            st["motion"] = None
            cyc = dict(init_z=pos[2] if pos[2] is not None else home_z())
            for k in ("R", "Z", "Q"):
                if k in p:
                    cyc[k] = p[k] * u
            if "P" in p:
                cyc["P"] = raw_w["P"]
            if "R" not in cyc or "Z" not in cyc:
                raise ValueError("line %d: canned cycle G%d without R or Z" % (line_no, new_cycle))
            if not st["absolute"]:
                w("line %d: canned cycle in G91: R and Z are read as absolute (not simulated incrementally)" % line_no,
                  "G91cyc")
            if "I" in p or "J" in p or "K" in p:
                w("line %d: G83 I/J/K variable pecks are simulated as a fixed Q" % line_no, "G83IJK")
            if p.get("L", 1) == 0:
                continue
            x = p["X"] * u if "X" in p else pos[0]
            y = p["Y"] * u if "Y" in p else pos[1]
            reps = int(p.get("L", 1))
            for _ in range(max(1, reps)):
                canned(x, y, p.get("A"))
                if not st["absolute"]:
                    x += p.get("X", 0.0) * u
                    y += p.get("Y", 0.0) * u
            continue
        if st["cycle"] is not None and (has_xyz or has_a or "R" in p):
            for k in ("R", "Z", "Q"):
                if k in p:
                    cyc[k] = p[k] * u
            if "P" in p:
                cyc["P"] = raw_w["P"]
            if "X" in p or "Y" in p or has_a:
                x = p["X"] * u if "X" in p else pos[0]
                y = p["Y"] * u if "Y" in p else pos[1]
                if not st["absolute"]:
                    x = pos[0] + p.get("X", 0.0) * u
                    y = pos[1] + p.get("Y", 0.0) * u
                canned(x, y, (p["A"] if st["absolute"] else a_pos + p["A"]) if has_a else None)
            continue
        if not (has_xyz or has_a):
            continue
        if st["motion"] is None:
            w("line %d: coordinates with no motion mode (G00/G01) active: read as G00" % line_no, "nomotion")
            st["motion"] = 0
        target, a1 = tgt()
        mo = st["motion"]
        if has_a and has_xyz and mo != 0:
            w("line %d: a feed move with A and XYZ together: simulated as the A move first, then XYZ" % line_no,
              "AXYZ")
        if mo == 0:
            if has_a and has_xyz and (pos[0] is None or pos[1] is None):
                emit("rapid", target)           # start unknown: go to the target first, then index
                emit("rapid", list(pos), a1=a1)
            else:
                if has_a:
                    emit("rapid", list(pos), a1=a1)
                if has_xyz:
                    emit("rapid", target)
        elif mo == 1:
            if has_a:
                emit("feed", list(pos), a1=a1, feed=st["feed"])
            if has_xyz:
                if st["feed"] is None:
                    raise ValueError("line %d: G01 with no feed rate" % line_no)
                emit("feed", target, feed=st["feed"])
        else:
            if st["feed"] is None:
                raise ValueError("line %d: arc with no feed rate" % line_no)
            arc = _arc(pos, target, p, u, st["plane"], mo == 2, line_no, w)
            if arc is None:
                emit("feed", target, feed=st["feed"])
            else:
                emit("feed", target, feed=st["feed"], arc=arc)
        if 30 in ms or 2 in ms:
            break
    return moves, warn


def _dwell_s(p):
    """Haas dwell P (G04, G82, G89): seconds when written with a decimal point, milliseconds without one.
    p is the word's text."""
    return float(p) if "." in p else float(p) / 1000.0


def _arc(p0, p1, p, u, plane, cw, line_no, w):
    """center, axes and sweep of a G02/G03 arc in the active plane; None for a zero-length arc"""
    ax = {17: (0, 1, 2), 18: (2, 0, 1), 19: (1, 2, 0)}[plane]
    off = {0: "I", 1: "J", 2: "K"}
    s = [float(v) for v in p0]
    e = [float(v) for v in p1]
    i, j, k = ax
    if "R" in p:
        r = p["R"] * u
        du, dv = e[i] - s[i], e[j] - s[j]
        chord = math.hypot(du, dv)
        if chord < 1e-9:
            w("line %d: R-format arc with identical start and end: skipped" % line_no)
            return None
        h2 = r * r - chord * chord / 4
        if h2 < -1e-6:
            w("line %d: arc radius R%.4f is shorter than half the chord (%.4f): radius stretched" %
              (line_no, abs(r), chord / 2))
        hgt = math.sqrt(max(h2, 0.0))
        mu, mv = (s[i] + e[i]) / 2, (s[j] + e[j]) / 2
        # left normal of the chord; the center is on the right for CW arcs under 180 deg
        nu, nv = -dv / chord, du / chord
        sgn = (-1 if cw else 1) * (1 if r > 0 else -1)
        cu, cv = mu + sgn * hgt * nu, mv + sgn * hgt * nv
    else:
        cu = s[i] + p.get(off[i], 0.0) * u
        cv = s[j] + p.get(off[j], 0.0) * u
    r0 = math.hypot(s[i] - cu, s[j] - cv)
    r1 = math.hypot(e[i] - cu, e[j] - cv)
    if abs(r0 - r1) > max(0.01, 1e-4 * r0):
        w("line %d: arc start and end radii differ (%.4f vs %.4f mm)" % (line_no, r0, r1), "arcr%d" % line_no)
    a0 = math.atan2(s[j] - cv, s[i] - cu)
    a1 = math.atan2(e[j] - cv, e[i] - cu)
    sweep = (a0 - a1) if cw else (a1 - a0)
    sweep %= 2 * math.pi
    if sweep < 1e-9:
        sweep = 2 * math.pi          # start == end: a full circle
    center = [0.0, 0.0, 0.0]
    center[i], center[j] = cu, cv
    center[k] = s[k]
    return dict(center=tuple(center), axes=ax, cw=cw, sweep=sweep, radius=r0)


def arc_points(mv, chord_tol):
    """(N+1, 3) points along a move; arcs split into chords with a sagitta under chord_tol (mm)"""
    p0, p1 = list(mv["p0"]), list(mv["p1"])
    arc = mv["arc"]
    if arc is None:
        return [tuple(p0), tuple(p1)]
    i, j, k = arc["axes"]
    c = arc["center"]
    r = max(arc["radius"], 1e-9)
    step = 2 * math.acos(max(-1.0, 1 - min(chord_tol, r) / r)) if r > chord_tol else math.pi / 2
    n = max(2, int(math.ceil(arc["sweep"] / max(step, 1e-3))))
    a0 = math.atan2(p0[j] - c[j], p0[i] - c[i])
    out = []
    for m in range(n + 1):
        t = m / n
        a = a0 - t * arc["sweep"] if arc["cw"] else a0 + t * arc["sweep"]
        q = [0.0, 0.0, 0.0]
        q[i] = c[i] + r * math.cos(a)
        q[j] = c[j] + r * math.sin(a)
        q[k] = p0[k] + t * (p1[k] - p0[k])
        out.append(tuple(q))
    out[-1] = tuple(p1)
    return out
