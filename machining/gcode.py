"""Read a posted program into straight moves, with the line each move came from.

Dialects: Haas NGC mill and lathe (as Mastercam and shop/programs/haas_post.py post them) and FreeCAD's
LinuxCNC post. Arcs become chords (at most 0.01 mm from the arc); canned cycles become their moves.

Mill moves are in work coordinates (the active G54-G59). Lathe moves are (X radius, Y, Z), with X read as a
diameter. G53 moves are kept with their machine values (`m.g53`); the scene turns them into positions.
Codes the reader skips are listed in `Program.skipped` with their lines, so a check can say what it didn't see.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

WORD = re.compile(r"([A-Z])\s*([-+]?(?:\d+\.?\d*|\.\d+))")
OP_RE = [re.compile(r"\(OP:\s*(.*?)\)?$", re.I), re.compile(r"\(begin operation:\s*(.*)\)", re.I)]
CHORD_TOL = 0.01          # mm, arc to chord


@dataclass
class Move:
    kind: str                  # 'rapid' | 'feed' | 'dwell'
    a: tuple                   # start (x, y, z); lathe: (x radius, y, z)
    b: tuple                   # end
    t: float                   # seconds
    tool: int | None
    op: str
    line: int                  # 1-based line in the file
    feed: float | None = None  # mm/min
    rpm: float | None = None
    cycle: str = ""            # 'G83' etc. for canned-cycle moves
    g53: dict | None = None    # machine-coordinate target of a G53 move, by axis
    c: float | None = None     # lathe C index (degrees), live tooling
    plane: int = 17            # lathe live tool: 17 axial, 19 radial; 18 turning


@dataclass
class Program:
    path: str
    lines: list
    moves: list = field(default_factory=list)
    tools: dict = field(default_factory=dict)      # T number -> header comment text
    header: list = field(default_factory=list)     # leading comments
    ops: list = field(default_factory=list)
    skipped: dict = field(default_factory=dict)    # code -> [line numbers]
    lathe: bool = False

    @property
    def total_s(self):
        return sum(m.t for m in self.moves)


def _arc_points(p0, p1, center, cw, plane_axes, n_extra_axis):
    """chord points from p0 to p1 about center (in the plane's two axes); the third axis moves linearly"""
    i, j = plane_axes
    k = 3 - i - j
    r0 = math.hypot(p0[i] - center[0], p0[j] - center[1])
    a0 = math.atan2(p0[j] - center[1], p0[i] - center[0])
    a1 = math.atan2(p1[j] - center[1], p1[i] - center[0])
    sweep = a1 - a0
    if cw:
        while sweep >= -1e-9:
            sweep -= 2 * math.pi
    else:
        while sweep <= 1e-9:
            sweep += 2 * math.pi
    if r0 < 1e-9:
        return [tuple(p1)]
    dth = 2 * math.acos(max(-1.0, min(1.0, 1 - CHORD_TOL / r0)))
    n = max(2, int(abs(sweep) / max(dth, 1e-3)) + 1)
    pts = []
    for s in range(1, n + 1):
        f = s / n
        ang = a0 + sweep * f
        q = [0.0, 0.0, 0.0]
        q[i] = center[0] + r0 * math.cos(ang)
        q[j] = center[1] + r0 * math.sin(ang)
        q[k] = p0[k] + (p1[k] - p0[k]) * f
        pts.append(tuple(q))
    pts[-1] = tuple(p1)
    return pts


def parse(path, lathe=False, rapid_mm_min=25400.0, max_rpm=None, z_home=250.0, x_home=None):
    """Moves of a posted program. `lathe` reads X as a diameter and G98/G99 as feed per minute/revolution.
    Until a program gives Z (and after each M06 or G53/G28 Z), the tool is at `z_home` (work coordinates;
    the scene passes the machine's real home for the tool), not at Z0."""
    text = open(path, encoding="utf-8", errors="replace").read()
    prog = Program(path=str(path), lines=text.splitlines(), lathe=lathe)
    pos = [None, None, None]
    c_ang = None
    mode, plane = 0, (18 if lathe else 17)
    absolute, scale = True, 1.0
    feed, per_rev = 0.0, lathe            # lathe programs start in G99 on a Haas
    rpm, css, css_limit = 0.0, None, max_rpm
    tool, op = None, ""
    retract_init = True                   # mill G98 (initial level) vs G99 (R level)
    init_z = None
    cyc = {}
    in_header = True
    live = False
    contours = {}                         # lathe N number -> line index (for G71/G70)
    last_t = None

    def skip(code, ln):
        prog.skipped.setdefault(code, []).append(ln)

    def spindle_rpm(xdia=None):
        if css is not None and xdia is not None:
            d = max(abs(xdia), 1.0)
            r = 1000.0 * css / (math.pi * d)
            if css_limit:
                r = min(r, css_limit)
            return r
        return rpm

    def feed_mm_min(xdia=None):
        if per_rev:
            return feed * max(spindle_rpm(xdia), 1e-6)
        return feed

    def emit(kind, b, ln, cycle="", c=None):
        nonlocal pos
        b = tuple(float(v) for v in b)
        a = tuple(pos)
        if None in a:
            pos = list(b)
            return
        d = math.dist(a, b)
        if d < 1e-9 and kind != "dwell":
            return
        if kind == "rapid":
            t = d / rapid_mm_min * 60.0
            f = None
        else:
            xdia = 2 * max(abs(a[0]), abs(b[0])) if lathe else None
            f = feed_mm_min(xdia)
            t = d / max(f, 1e-6) * 60.0
        prog.moves.append(Move(kind, a, b, t, tool, op, ln, f, spindle_rpm(2 * abs(b[0]) if lathe else None), cycle,
                               None, c if c is not None else c_ang, plane if lathe else 17))
        pos = list(b)

    # pre-scan N labels for lathe contour cycles
    for idx, raw in enumerate(prog.lines):
        m = re.match(r"\s*N(\d+)", raw.upper())
        if m:
            contours.setdefault(int(m.group(1)), idx)

    def run_block(words, vals, gs, ln, raw_upper):
        """one block's motion (used by the main loop and by G70/G71's contour replay)"""
        nonlocal mode, plane, absolute, feed, per_rev, rpm, css, css_limit, retract_init, init_z, c_ang, live
        for g in gs:
            gi = round(g, 1)
            if gi in (0, 1, 2, 3):
                mode = int(gi)
            elif gi in (17, 18, 19):
                plane = int(gi)
            elif gi == 20:
                pass
            elif gi == 90:
                absolute = True
            elif gi == 91:
                absolute = False
            elif gi == 94:
                per_rev = False
            elif gi == 95:
                per_rev = True
            elif gi == 98:
                if lathe:
                    per_rev = False
                else:
                    retract_init = True
            elif gi == 99:
                if lathe:
                    per_rev = True
                else:
                    retract_init = False
            elif gi == 96:
                css = vals.get("S", css)
            elif gi == 97:
                css = None
            elif gi == 50 and lathe:
                if "S" in vals:
                    css_limit = vals["S"]
            elif gi == 80:
                if mode >= 73:
                    mode = 0
            elif gi in (73, 81, 82, 83, 84, 85, 86, 89, 241, 242, 243, 245, 246, 195, 186):
                mode = int(gi)
            elif gi in (21, 40, 49, 43, 54, 53, 4, 28, 187, 103, 71, 70, 76, 113, 13.1, 100, 69):
                pass                # no effect on the path drawn, or handled elsewhere
            elif gi in (10, 41, 42, 55, 56, 57, 58, 59, 154, 68, 101, 112, 12.1):
                skip("G%g" % g, ln)  # offsets, cutter compensation, rotation, mirroring, polar: not simulated
            else:
                skip("G%g" % g, ln)

    for idx, raw in enumerate(prog.lines):
        ln = idx + 1
        s = raw.strip()
        if not s or s == "%":
            continue
        if lathe and re.match(r"\(T\d+\s+(?!=)", s):
            txt = s.strip("()")
            for nxt in prog.lines[idx + 1:idx + 4]:
                nx = nxt.strip()
                if not nx.startswith("(") or nx.startswith("(T") or nx.upper().startswith("(OP"):
                    break
                txt += " " + nx.strip("() ")
            if ":" in txt:
                op = txt.split(":", 1)[1].strip()
                prog.ops.append((ln, op))
        for rx in OP_RE:
            m = rx.match(s)
            if m:
                lab = m.group(1).strip().rstrip(")")
                if not re.match(r"TC\d+_Job", lab, re.I) and not lab.lower().startswith("finish operation"):
                    op = lab
                    prog.ops.append((ln, lab))
                break
        if in_header and s.startswith("(") and not prog.moves:
            prog.header.append(s.strip("()"))
            m = re.match(r"\(T(\d+)\s*=\s*(.*)\)", s, re.I)
            if m:
                prog.tools[int(m.group(1))] = m.group(2)
                last_t = int(m.group(1))
            elif s.startswith("(  ") and last_t is not None:
                prog.tools[last_t] += " " + s.strip("() ")
            else:
                last_t = None
        body = re.sub(r"\(.*?\)", "", s)
        body = body.split(";")[0].strip().upper()
        if not body:
            continue
        if re.match(r"^O\d+", body):
            body = re.sub(r"^O\d+", "", body).strip()
            if not body:
                continue
        words = WORD.findall(body)
        if not words:
            continue
        gs = [float(v) for k, v in words if k == "G"]
        vals = {}
        for k, v in words:
            if k != "G":
                vals[k] = float(v)
        ms = [int(float(v)) for k, v in words if k == "M"]
        if not lathe:
            for ax in ("A", "B"):
                if ax in vals:
                    skip(f"{ax} (rotary axis)", ln)
        if any(g == 20 for g in gs):
            scale = 25.4
        if any(g == 21 for g in gs):
            scale = 1.0
        # tool change
        if "T" in vals:
            tn = int(vals["T"])
            if lathe:
                tn = tn // 100 if tn >= 100 else tn
                tool = tn
            elif 6 in ms or "M" not in vals:
                tool = tn
        if 6 in ms and not lathe and None not in pos:
            emit("rapid", (pos[0], pos[1], z_home), ln)
        if any(m_ in (133, 134) for m_ in ms):
            live = True
        if 135 in ms:
            live = False
        if "S" in vals and not any(round(g) == 50 for g in gs) and not any(round(g) == 96 for g in gs):
            rpm = vals["S"]
            if any(round(g) == 97 for g in gs) or css is None:
                css = None if any(round(g) == 97 for g in gs) else css
        if "F" in vals:
            feed = vals["F"] * scale
        if "C" in vals and lathe:
            c_ang = vals["C"]
        run_block(words, vals, gs, ln, body)
        if any(round(g) == 96 for g in gs) and "S" in vals:
            css = vals["S"]
        g53 = any(round(g, 1) == 53 for g in gs)
        g28 = any(round(g, 1) == 28 for g in gs)
        has_xyz = any(k in vals for k in "XYZ")
        # dwell
        if any(round(g, 1) == 4 for g in gs):
            dt = vals.get("P", vals.get("X", 0.0))
            dt = dt / 1000.0 if dt > 100 else dt
            if None not in pos:
                prog.moves.append(Move("dwell", tuple(pos), tuple(pos), dt, tool, op, ln, None, rpm))
            continue
        if g53 or g28:
            if has_xyz:
                tgt = {k.lower(): vals[k] * scale for k in "XYZ" if k in vals}
                if None not in pos and not lathe and "z" in tgt:
                    emit("rapid", (pos[0], pos[1], z_home), ln)
                elif None not in pos and lathe and x_home is not None:
                    emit("rapid", (x_home if "x" in tgt else pos[0], pos[1], z_home if "z" in tgt else pos[2]), ln)
                if prog.moves:
                    prog.moves[-1].g53 = tgt
            continue
        # lathe contour cycles
        if lathe and any(round(g) in (71, 72) for g in gs) and "P" in vals:
            _lathe_rough(prog, pos, vals, ln, contours, emit, lambda f: _set_feed(f), scale, op, tool)
            continue
        if lathe and any(round(g) == 70 for g in gs) and "P" in vals:
            _lathe_finish(prog, pos, vals, ln, contours, emit, scale)
            continue
        if lathe and any(round(g) == 76 for g in gs):
            _lathe_thread(pos, vals, ln, emit, scale)
            continue
        if not has_xyz:
            continue
        in_header = False
        tgt = list(pos)
        for i_, k in enumerate("XYZ"):
            if k in vals:
                v = vals[k] * scale
                if lathe and k == "X":
                    v = v / 2.0
                tgt[i_] = v if absolute or pos[i_] is None else pos[i_] + v
        if lathe:
            for i_, k in ((0, "U"), (2, "W")):
                if k in vals and pos[i_] is not None:
                    tgt[i_] = pos[i_] + vals[k] * scale / (2.0 if k == "U" else 1.0)
        if mode in (73, 81, 82, 83, 84, 85, 86, 89, 241, 242, 243, 245, 246, 195, 186):
            _canned(prog, pos, tgt, vals, mode, retract_init, ln, emit, scale, lathe, plane)
            continue
        if None in pos:
            home = [x_home if lathe else None, 0.0, z_home]
            if lathe and x_home is None:
                home[0] = tgt[0]
            pos = [v if v is not None else (home[i_] if home[i_] is not None else 0.0) for i_, v in enumerate(tgt)]
            if not lathe and pos[2] != z_home:
                pass
            continue
        if mode == 0:
            emit("rapid", tgt, ln)
        elif mode == 1:
            emit("feed", tgt, ln)
        elif mode in (2, 3):
            pa = {17: (0, 1), 18: (2, 0) if not lathe else (2, 0), 19: (1, 2)}[plane if not lathe else 18]
            if not lathe and plane == 18:
                pa = (2, 0)
            if "R" in vals:
                center = _center_from_r(pos, tgt, vals["R"] * scale, mode == 2, pa)
            else:
                off = {"I": 0, "J": 1, "K": 2}
                ci = [0.0, 0.0, 0.0]
                for k, i_ in off.items():
                    if k in vals:
                        ci[i_] = vals[k] * scale / (1.0 if not (lathe and k == "I") else 1.0)
                center = (pos[pa[0]] + ci[pa[0]], pos[pa[1]] + ci[pa[1]])
            cw = mode == 2
            if lathe:
                cw = not cw   # G18 seen from +Y with X up: Haas lathe arcs read as in the XZ drawing
            for q in _arc_points(pos, tgt, center, cw, pa, None):
                emit("feed", q, ln)
    return prog


def _set_feed(f):
    return f


def _center_from_r(p0, p1, r, cw, pa):
    i, j = pa
    x0, y0, x1, y1 = p0[i], p0[j], p1[i], p1[j]
    dx, dy = x1 - x0, y1 - y0
    d = math.hypot(dx, dy)
    if d < 1e-9:
        return (x0, y0)
    h = math.sqrt(max(r * r - (d / 2) ** 2, 0.0))
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    ux, uy = -dy / d, dx / d
    sgn = 1.0 if (cw ^ (r > 0)) else -1.0
    return (mx + sgn * h * ux, my + sgn * h * uy)


def _canned(prog, pos, tgt, vals, mode, retract_init, ln, emit, scale, lathe, plane):
    """a drilling cycle at the target's position. Mill: along Z from R. Lathe G83/G81 along Z (axial) or
    G241/G195 along X (radial live tool)."""
    radial = lathe and mode in (241, 242, 243, 245, 246, 195, 186)
    if radial:
        # radial: hole along X (radius), R and X are diameters
        r_lvl = vals.get("R", (pos[0] or 0) * 2) * scale / 2.0
        bottom = tgt[0]
        q = vals.get("Q", 0.0) * scale / 2.0
        y, z = tgt[1], tgt[2]
        start = pos[0] if pos[0] is not None else r_lvl
        emit("rapid", (start, y, z), ln, "G%d" % mode)
        emit("rapid", (r_lvl, y, z), ln, "G%d" % mode)
        _pecks(emit, lambda d: (d, y, z), r_lvl, bottom, q if mode in (241, 243) else 0.0, ln, "G%d" % mode)
        emit("rapid", (start if retract_init else r_lvl, y, z), ln, "G%d" % mode)
        return
    r_lvl = vals.get("R", pos[2] if pos[2] is not None else 0.0) * scale
    bottom = tgt[2]
    q = vals.get("Q", 0.0) * scale
    x, y = tgt[0], tgt[1]
    start_z = pos[2] if pos[2] is not None else r_lvl
    emit("rapid", (x, y, start_z), ln, "G%d" % mode)
    emit("rapid", (x, y, r_lvl), ln, "G%d" % mode)
    peck = q if mode in (83, 73) else 0.0
    if mode == 73 and peck > 0:
        _pecks(emit, lambda d: (x, y, d), r_lvl, bottom, peck, ln, "G73", chip_break=0.5)
    else:
        _pecks(emit, lambda d: (x, y, d), r_lvl, bottom, peck, ln, "G%d" % mode)
    if mode in (84, 85, 89):
        emit("feed", (x, y, r_lvl), ln, "G%d" % mode)
    back = start_z if retract_init else r_lvl
    emit("rapid", (x, y, back), ln, "G%d" % mode)
    pos[2] = back


def _pecks(emit, at, r_lvl, bottom, q, ln, cyc, chip_break=None):
    down = 1.0 if bottom < r_lvl else -1.0
    if q <= 0:
        emit("feed", at(bottom), ln, cyc)
        return
    depth = r_lvl
    while (depth - bottom) * down > 1e-9:
        nxt = depth - down * q
        if (nxt - bottom) * down < 0:
            nxt = bottom
        if (depth - r_lvl) * down < -1e-9:
            emit("rapid", at(depth + down * 0.3 if chip_break is None else depth + down * chip_break), ln, cyc)
        emit("feed", at(nxt), ln, cyc)
        depth = nxt
        if (depth - bottom) * down > 1e-9:
            emit("rapid", at(r_lvl if chip_break is None else depth + down * chip_break), ln, cyc)


def _contour(prog, contours, p, q, scale, x_init=None, z_init=None):
    """the lathe contour between N p and N q: a list of (x radius, z) points and the line numbers"""
    i0, i1 = contours.get(int(p)), contours.get(int(q))
    if i0 is None or i1 is None:
        return []
    pts = []
    x = z = None
    mode = 1
    for idx in range(i0, i1 + 1):
        body = re.sub(r"\(.*?\)", "", prog.lines[idx]).upper()
        vals = {k: float(v) for k, v in WORD.findall(body) if k not in "GN"}
        gs = [float(v) for k, v in WORD.findall(body) if k == "G"]
        for g in gs:
            if round(g) in (0, 1, 2, 3):
                mode = round(g)
        if "X" in vals:
            x = vals["X"] * scale / 2.0
        if "Z" in vals:
            z = vals["Z"] * scale
        if x is not None or z is not None:
            pts.append((x, z, idx + 1, mode))
    # fill unknowns forward
    out = []
    lx, lz = x_init, z_init
    for x, z, ln, md in pts:
        lx = x if x is not None else lx
        lz = z if z is not None else lz
        out.append((lx, lz, ln, md))
    return out


def _lathe_rough(prog, pos, vals, ln, contours, emit, setf, scale, op, tool):
    """G71 Type I OD/ID roughing: passes of depth D along Z, down to the contour plus U/W, from the start point"""
    if None in pos:
        return
    cont = _contour(prog, contours, vals["P"], vals["Q"], scale, pos[0], pos[2])
    if not cont:
        return
    u = vals.get("U", 0.0) * scale / 2.0
    w = vals.get("W", 0.0) * scale
    d = vals.get("D", 1.0) * scale
    x0, z0 = pos[0], pos[2]
    xs = [c[0] for c in cont if c[0] is not None]
    od = x0 >= max(xs) - 1e-6          # OD roughing starts outside the contour
    zs = [c[1] for c in cont if c[1] is not None]
    zmin = min(zs)

    def prof_z_end(xr):
        """the Z where a pass at radius xr meets the contour (plus W), searching along the contour"""
        best = None
        for (xa, za, _, _), (xb, zb, _, _) in zip(cont, cont[1:]):
            if xa is None or xb is None or za is None or zb is None:
                continue
            lo, hi = min(xa, xb) - 1e-9, max(xa, xb) + 1e-9
            if lo <= xr - u <= hi and abs(xb - xa) > 1e-9:
                zz = za + (zb - za) * ((xr - u) - xa) / (xb - xa)
                best = zz if best is None else max(best, zz)
        return (best + w) if best is not None else zmin + w

    xr = x0
    while True:
        xr = xr - d if od else xr + d
        target = min(xs) if od else max(xs)
        if (od and xr < target + u - 1e-9) or (not od and xr > target - u + 1e-9):
            break
        ze = prof_z_end(xr)
        if ze >= z0 - 1e-6:
            continue
        emit("rapid", (xr, 0.0, z0), ln, "G71")
        emit("feed", (xr, 0.0, ze), ln, "G71")
        emit("rapid", (xr + (0.5 if od else -0.5), 0.0, ze), ln, "G71")
        emit("rapid", (xr + (0.5 if od else -0.5), 0.0, z0), ln, "G71")
    # semi-finish along the contour offset by U/W
    emit("rapid", (cont[0][0] + u, 0.0, z0), ln, "G71")
    for x, z, _, _ in cont:
        emit("feed", (x + u, 0.0, z + w), ln, "G71")
    emit("rapid", (x0, 0.0, z0), ln, "G71")


def _lathe_finish(prog, pos, vals, ln, contours, emit, scale):
    if None in pos:
        return
    cont = _contour(prog, contours, vals["P"], vals["Q"], scale, pos[0], pos[2])
    if not cont:
        return
    x0, z0 = pos[0], pos[2]
    emit("rapid", (cont[0][0], 0.0, z0), ln, "G70")
    for x, z, _, md in cont:
        emit("feed", (x, 0.0, z), ln, "G70")
    emit("rapid", (x0, 0.0, z0), ln, "G70")


def _lathe_thread(pos, vals, ln, emit, scale):
    """G76: one pass to the thread's root (X is the minor diameter at the end), as a straight feed"""
    if None in pos:
        return
    x0, z0 = pos[0], pos[2]
    xr = vals.get("X", x0 * 2) * scale / 2.0
    ze = vals.get("Z", z0) * scale
    emit("rapid", (xr, 0.0, z0), ln, "G76")
    emit("feed", (xr, 0.0, ze), ln, "G76")
    emit("rapid", (x0, 0.0, ze), ln, "G76")
    emit("rapid", (x0, 0.0, z0), ln, "G76")


if __name__ == "__main__":
    import sys
    lathe = "--lathe" in sys.argv
    for p in [a for a in sys.argv[1:] if not a.startswith("--")]:
        pr = parse(p, lathe=lathe)
        print(f"{p}: {len(pr.moves)} moves, {pr.total_s / 60:.2f} min, tools {sorted(pr.tools)}, "
              f"ops {len(pr.ops)}, skipped {dict((k, len(v)) for k, v in pr.skipped.items())}")
