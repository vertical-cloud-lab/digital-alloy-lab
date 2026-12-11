"""Bend radius and wrench clearance for the gas, vacuum and O2 parts (#351), state by state.

ft_model.build() leaves the gv_model layouts it drew in gv_model.LAST, and ft_checks.py runs check(parts, layouts) on
every state that has them (section 9 of out/checks.md). On its own:

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_checks.py [FT-0 FT-1 FT-1V]   # -> out/gv_checks.{json,md}

Bend radius. Every rigid tube is bent on a bender with one centerline radius per size (gv_model.BEND_R), and every
hose is laid at or above its maker's minimum (Route.min_r). Where a tube's end sits in a compression fitting (a
gv_parts port of kind 'tube'), the tube must run straight for at least Swagelok's L from its end before the bend
starts (gv_model.MIN_L, MS-13-43), so the ferrules seat on straight, round tube. Ends bonded in a socket (MK-11's and
MK-27's feed sockets) are listed with their straight, with no rule.

Wrench clearance. Each hex (nut, body flats, union, plug, adapter) is tried with an open-end wrench of its size in 72
directions 5 degrees apart. The model doesn't track which way the flats face, and a 15-degree-offset open-end wrench
flipped each stroke turns a hex in 30 degrees of swing. A part with two flats, not six (a tee's forged body), takes
the wrench only with its handle along Hex.ref or against it. The wrench: jaws 0.52 af either side of the axis, a head
2.2 af wide and 1.75 af long, a handle 0.8 af + 6 mm wide, all 0.3 af + 2.5 mm thick (no thicker than the hex less
1 mm, so it clears a wall or nut the hex bears on) and centered on it, and a fist 30 mm wide and 24 mm deep (to one
side of the wrench or the other) on the handle's outer half (90 mm at most). Two lengths: a combination wrench,
12 af + 20 mm, and a stubby, 6 af + 40 mm. A 30-degree swing is free when the wrench, at 0, 5, ... 30 degrees, touches
no other part. The hex's own part isn't an obstacle, and the box's lid or the cube's door is open and the recoater
driven clear, as when the lines are made up. Turned by hand: a KF clamp's wing nut needs a 40 mm ball clear, 12 mm out
from it along its wings (finger and thumb), and a quarter-turn valve's lever, with a 25 mm ball for the hand 20 mm in
from its end, must swing 90 degrees one way. A backup wrench, holding a body while its nut turns, needs one free
position, not a swing.

A nut neither wrench can swing on is tried with an open crowfoot of its size on a 3/8 in. drive (no extension, 3 in.
or 6 in.) and a ratchet, gv_probe.py's set with #361's sizes (CROWFOOT): it has to turn the nut 60 degrees, the
crowfoot touching only the nut's own part. Two assembly-order rules (#363, child 4): a hex whose name says it is made
up on the bench counts as bench; the parts in BEFORE_CABLES are made up before the electrical cables (ft_electrical's
routes) are laid past them, so for them the cables aren't obstacles.
"""
from __future__ import annotations

import json
import math
from fractions import Fraction
import pathlib
import sys
import time

import cadquery as cq
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gv_model as GV  # noqa: E402

OUT = HERE / "out"
V = cq.Vector
STEP_DEG, SWING_DEG = 5.0, 30.0          # wrench directions and the swing a flipped 15-degree open-end wrench needs
GRIP_W, GRIP_D, GRIP_L = 30.0, 24.0, 90.0
WRENCHES = (("combination", 12.0, 20.0), ("stubby", 6.0, 40.0))     # length = k af + c
OPENED = ("Box door (the lid)", "Poured-in-place door gasket", "Cube front plate = door",     # open when lines are made up
          "Hopper", "Carriage bracket and arm", "Vibration motor", "X-LSM carriage")              # and the recoater driven clear
BENCH = {"breather", "hex_nipple", "cb75", "mcm_7833K76",       # NPT, or set before the part goes on (and male connectors'
         "mcm_50785K66", "mcm_79215A713"}                         # body hexes): made up on the bench (#363: the RMC-104's
#                                                                 inlet bushing and adapter go in before it is mounted)
BEFORE_CABLES = ("Exhaust tee, 3/4 in. union tee",)              # #363 child 4: made up before the cables are routed past
CROWFOOT = dict(reach=30.0, head=32.0)    # the crowfoot's drive from the hex's axis and the ratchet head's Ø, mm (#361's
#                                           gv_probe what-if; a 7/8 in. crowfoot and a compact 3/8 in. ratchet, not measured)


def role(gp_key, h):
    if h.af <= 0:
        return "by hand"
    if "backup" in h.name:
        return "backup"
    if "on the bench" in h.name or gp_key in BENCH or (gp_key.startswith("male_connector") and h.name == "body hex"):
        return "bench"
    return "nut"


# --------------------------------------------------------------------------------------------------
# Bend radius and the straight at each fitting
# --------------------------------------------------------------------------------------------------
def _size(od):
    for s, d in GV.OD.items():
        if abs(d - od) < 0.05:
            return s
    return None


def _fitting_ends(layouts):
    """(label, port name, tube end point, port direction, size) for every compression-fitting port drawn."""
    out = []
    for lay in layouts:
        for label, gp in lay.gps:
            for k, p in gp.ports.items():
                if p.kind == "tube" and p.size in GV.D_STOP:
                    e = np.array(p.p) - np.array(p.d) * GV.D_STOP[p.size]
                    out.append((label, k, e, np.array(p.d), p.size))
    return out


def bend_check(layouts):
    fits = _fitting_ends(layouts)
    rows = []
    for lay in layouts:
        for name, r in lay.routes:
            smallest = min(r.radii) if r.radii else None
            row = dict(route=name, kind=r.kind, od_mm=round(r.od, 2), length_mm=round(r.length, 1),
                       bends=len(r.radii) if r.kind == "tube" else "-", min_r_mm=round(r.min_r, 1),
                       smallest_r_mm=round(smallest, 1) if smallest is not None else "-",
                       radius_ok=smallest is None or smallest >= r.min_r - 0.05)
            ends = []
            if r.kind == "tube" and r.ends:
                s = _size(r.od)
                st = r.straights
                for k, (p, dout, L) in enumerate(((r.ends[0], r.ends[1], st[0]), (r.ends[2], r.ends[3], st[-1]))):
                    fit = [f"{lb} ({pk})" for lb, pk, e, d, ps in fits
                           if ps == s and np.linalg.norm(e - np.array(p)) < 0.5 and float(d @ np.array(dout)) < -0.99]
                    need = GV.MIN_L[s] if (fit and s in GV.MIN_L) else None
                    ends.append(dict(straight_mm=round(L, 1), fitting=fit[0] if fit else "bonded or open",
                                     need_mm=need, ok=None if need is None else L >= need - 0.05))
            row["ends"] = ends
            row["ok"] = row["radius_ok"] and all(e["ok"] is not False for e in ends)
            rows.append(row)
    return rows


# --------------------------------------------------------------------------------------------------
# Wrench and hand clearance with python-fcl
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


def _perp(a):
    ref = np.array([0, 0, 1.0]) if abs(a[2]) < 0.9 else np.array([1.0, 0, 0])
    u = ref - a * (ref @ a)
    return u / np.linalg.norm(u)


class Scene:
    """Every part of a state as a BVH, for collision tests of tools moved around it."""

    def __init__(self, parts, opened=OPENED):
        import fcl
        self.items = []
        for p in parts:
            if p.name.startswith(opened):
                continue
            m = _mesh(p.shape)
            if m is not None:
                self.items.append((p.name, fcl.CollisionObject(_bvh(*m), fcl.Transform()), m[0].min(0), m[0].max(0)))

    def near(self, c, r, skip):
        lo, hi = np.array(c) - r, np.array(c) + r
        return [it for it in self.items if not (np.any(hi < it[2]) or np.any(it[3] < lo) or skip(it[0]))]

    @staticmethod
    def hits(tool, R, t, cand):
        import fcl
        g, Vl = tool
        Vw = Vl @ R.T + t
        lo, hi = Vw.min(0), Vw.max(0)
        o = fcl.CollisionObject(g, fcl.Transform(R, t))
        out = []
        for nm, so, slo, shi in cand:
            if np.any(hi < slo) or np.any(shi < lo):
                continue
            if fcl.collide(o, so, fcl.CollisionRequest(), fcl.CollisionResult()):
                out.append(nm)
        return out


_TOOLS = {}


def _tool(key, build):
    if key not in _TOOLS:
        m = _mesh(build(), 0.3)
        _TOOLS[key] = (_bvh(*m), m[0])
    return _TOOLS[key]


def _wrench(af, t, L, side):
    """An open-end wrench in its own frame: the hex's axis along z, centered on z 0; the handle along +x; the fist to
    +z (side 1) or -z (side -1)."""
    def build():
        hw = 1.1 * af
        head = cq.Solid.makeBox(1.75 * af, 2 * hw, t, V(-0.65 * af, -hw, -t / 2))
        mouth = cq.Solid.makeBox(1.25 * af + 1.0, 1.04 * af, t + 2.0, V(-0.65 * af - 1.0, -0.52 * af, -t / 2 - 1.0))
        w = 0.8 * af + 6.0
        handle = cq.Solid.makeBox(L - 1.1 * af, w, t, V(1.1 * af, -w / 2, -t / 2))
        lg = min(0.5 * L, GRIP_L)
        z0 = -t / 2 if side > 0 else t / 2 - GRIP_D
        fist = cq.Solid.makeBox(lg, GRIP_W, GRIP_D, V(L - lg, -GRIP_W / 2, z0))
        return head.cut(mouth).fuse(handle).fuse(fist).clean()
    return _tool(("w", round(af, 2), round(t, 2), round(L, 1), side), build)


def _frame(a, th, e1):
    ex = math.cos(th) * e1 + math.sin(th) * np.cross(a, e1)
    return np.column_stack([ex, np.cross(a, ex), a])


def wrench_hex(scene, h, own, swing=SWING_DEG):
    a = np.array(h.a, float) / np.linalg.norm(h.a)
    c = np.array(h.c, float)
    t = max(min(0.3 * h.af + 2.5, h.h - 1.0), 2.0)          # 0.5 mm clear of a wall or nut the hex bears on
    e1 = _perp(a)
    n, k = int(round(360 / STEP_DEG)), int(round(swing / STEP_DEG))
    out = {}
    for kind, kk, cc in WRENCHES:
        L = kk * h.af + cc
        cand = scene.near(c, L + GRIP_W + GRIP_D, own)
        starts = list(range(n))
        if h.ref is not None:          # two flats, not a hex: the handle within 15 degrees of ref (or of -ref)
            r_ = np.array(h.ref, float)
            th = math.degrees(math.atan2(r_ @ np.cross(a, e1), r_ @ e1))
            starts = [int(round((th + o - swing / 2) / STEP_DEG)) % n for o in (0.0, 180.0)]
        used = {(i + j) % n for i in starts for j in range(k + 1)}
        free, blockers = [], {}
        for side in (1, -1):
            tool = _wrench(h.af, t, L, side)
            ok = []
            for i in range(n):
                hs = scene.hits(tool, _frame(a, math.radians(i * STEP_DEG), e1), c, cand) if i in used else ["-"]
                ok.append(not hs)
                for nm in hs:
                    if nm != "-":
                        blockers[nm] = blockers.get(nm, 0) + 1
            free.append(ok)
        wins = [i for i in starts if any(all(f[(i + j) % n] for j in range(k + 1)) for f in free)]
        out[kind] = dict(length_mm=round(L), free_starts=len(wins),
                         blockers=[b for b, _ in sorted(blockers.items(), key=lambda x: -x[1])[:3]])
    if out["combination"]["free_starts"]:
        status = "combination wrench"
    elif out["stubby"]["free_starts"]:
        status = "stubby only"
    else:
        status = "BLOCKED"
    return status, out


def hand_hex(scene, h, own):
    a = np.array(h.a, float) / np.linalg.norm(h.a)
    c = np.array(h.c, float)
    ref = np.array(h.ref, float) / np.linalg.norm(h.ref)
    if "lever" in h.name:
        def build():
            bar = cq.Solid.makeBox(h.reach - 30.0, 24.0, 6.0, V(30.0, -12.0, -3.0))
            return bar.fuse(cq.Solid.makeSphere(25.0, V(h.reach - 20.0, 0, 0), angleDegrees1=-90, angleDegrees2=90))
        tool = _tool(("lever", round(h.reach, 1)), build)
        cand = scene.near(c, h.reach + 30.0, own)
        e2 = np.cross(a, ref)
        res = {}
        for sgn, nm in ((-1, "clockwise from above"), (1, "counterclockwise from above")):
            hit = set()
            for i in range(13):                               # 0 to 90 degrees in 7.5-degree steps
                th = sgn * math.radians(7.5 * i)
                ex = math.cos(th) * ref + math.sin(th) * e2
                R = np.column_stack([ex, np.cross(a, ex), a])
                hit.update(scene.hits(tool, R, c, cand) if i else [])     # 0: the lever as drawn, its own body
            res[nm] = sorted(hit)
        ok = [k for k, v in res.items() if not v]
        return ("by hand, " + ok[0]) if ok else "BLOCKED", res
    tool = _tool(("finger", 20.0), lambda: cq.Solid.makeSphere(20.0, V(0, 0, 0), angleDegrees1=-90, angleDegrees2=90))
    p = c + ref * h.reach
    hs = scene.hits(tool, np.eye(3), p, scene.near(p, 25.0, own))
    return ("by hand" if not hs else "BLOCKED"), dict(blockers=hs)


def crowfoot_hex(scene, h, own):
    """gv_probe.py's crowfoot set (CROWFOOT's sizes) on a nut: the first extension and handle angle that turn it 60
    degrees, as text, or None. The crowfoot may touch the nut's own part; the extension, ratchet and fist may not."""
    import gv_probe as P
    P.TOOL.update(CROWFOOT)
    a = np.array(h.a, float) / np.linalg.norm(h.a)
    c = np.array(h.c, float)
    t = max(min(0.3 * h.af + 2.5, h.h - 1.0), 2.0)
    e1 = _perp(a)
    cand = scene.near(c, 450.0, own)
    cand_all = scene.near(c, 450.0, lambda nm: False)
    me = sys.modules[__name__]
    for ext in P.EXT_MM:
        for psi in range(0, 360, 30):
            jaw, drv = P._crowfoot(me, h.af, t, ext, float(psi))
            free = [not (Scene.hits(jaw, _frame(a, math.radians(i * STEP_DEG), e1), c, cand)
                         or Scene.hits(drv, _frame(a, math.radians(i * STEP_DEG), e1), c, cand_all)) for i in range(72)]
            if any(all(free[(i + j) % 72] for j in range(13)) for i in range(72)):
                return (f"{Fraction(round(h.af / 25.4 * 16), 16)} in. crowfoot, 3/8 in. drive, "
                        + (f"{ext / 25.4:.0f} in. extension" if ext else "no extension") + f", handle at {psi} deg")
    return None


def _cable_names():
    fe = sys.modules.get("ft_electrical")
    return {c["name"] for st in getattr(fe, "LAST", {}).values() for c in st.get("cables", [])} if fe else set()


def wrench_check(parts, layouts):
    scene = Scene(parts)
    cables = _cable_names()
    rows = []
    for lay in layouts:
        for label, gp in lay.gps:
            pre = label.startswith(BEFORE_CABLES)

            def own(nm, label=label, pre=pre):
                return nm == label or nm.startswith(label + ": ") or (pre and nm in cables)
            for h in gp.hexes:
                note = "made up before the cables are routed past it" if pre else "-"
                if h.af > 0:                         # a backup wrench holds still: one free position is enough
                    rl = role(gp.key, h)
                    status, det = wrench_hex(scene, h, own, 0.0 if rl == "backup" else SWING_DEG)
                    if status == "BLOCKED" and rl == "nut":
                        cf = crowfoot_hex(scene, h, own)
                        if cf:
                            status, note = "crowfoot", cf
                    rows.append(dict(part=label, hex=h.name, role=rl, af_mm=round(h.af, 2), status=status,
                                     combination_free_deg=det["combination"]["free_starts"] * STEP_DEG,
                                     stubby_free_deg=det["stubby"]["free_starts"] * STEP_DEG,
                                     blockers=", ".join(det["stubby"]["blockers"] if status in ("BLOCKED", "crowfoot")
                                                        else det["combination"]["blockers"][:2]) or "-", note=note))
                elif h.ref is not None:
                    status, det = hand_hex(scene, h, own)
                    bl = sorted({b for v in det.values() for b in v}) if status == "BLOCKED" else []
                    rows.append(dict(part=label, hex=h.name, role="by hand", af_mm="-", status=status, combination_free_deg="-",
                                     stubby_free_deg="-", blockers=", ".join(bl[:3]) or "-", note=note))
    return rows


def check(parts, layouts):
    t0 = time.time()
    bends = bend_check(layouts)
    wr = wrench_check(parts, layouts)
    def n(rl, st=None):
        return sum(r["role"] == rl and (st is None or r["status"] == st) for r in wr)
    summ = dict(routes=len(bends), routes_failing=sum(not b["ok"] for b in bends),
                fitting_ends=sum(1 for b in bends for e in b["ends"] if e["need_mm"]),
                nuts=n("nut"), nuts_combination=n("nut", "combination wrench"), nuts_stubby_only=n("nut", "stubby only"),
                nuts_crowfoot=n("nut", "crowfoot"), nuts_blocked=n("nut", "BLOCKED"), backups=n("backup"), backups_blocked=n("backup", "BLOCKED"),
                bench=n("bench"), bench_blocked_in_place=n("bench", "BLOCKED"), by_hand=n("by hand"),
                by_hand_blocked=n("by hand", "BLOCKED"), seconds=round(time.time() - t0))
    return dict(summary=summ, bends=bends, wrench=wr)


# --------------------------------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------------------------------
def _table(rows):
    if not rows:
        return ["none", ""]
    cols = list(rows[0])
    return (["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
            + ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows] + [""])


def md_section(res, head="## 9. Gas and vacuum lines: bend radius and wrench clearance (`gv_checks.py`, #351)"):
    if not res:
        return []
    md = [head, "",
          "Tubes bent at the bender's centerline radius (1/4, 3/8, 1/2, 3/4 in.: 14.2, 23.9, 38.1, 55.9 mm), hoses at "
          "or above the maker's minimum; at each compression fitting the tube runs straight for Swagelok's L from its "
          "end (20.6, 23.8, 30.2, 31.8 mm) before a bend. Every hex is tried with an open-end wrench of its size "
          "(combination 12 af + 20 mm, stubby 6 af + 40 mm, a fist on the handle) through a 30-degree swing in 72 "
          "directions, with the box's lid or the cube's door open; wing nuts and the valve lever with a hand. Roles: "
          "a *nut* is turned in place (tube nuts, locknuts, the cylinder connections); a *backup* holds a body while "
          "its nut turns; *bench* hexes (NPT body hexes, breathers, the CB75, the needle valve's packing nut, and "
          "bulkhead union 1's inside nut) are made up before their part is mounted. A nut neither wrench swings on is "
          "tried with a crowfoot of its size on a 3/8 in. drive and a ratchet (60 degrees, 3 extensions). The exhaust "
          "tee is made up before the electrical cables are routed past it. Method in "
          "`vendor/gas-vacuum/gv_checks.py`.", "",
          "| State | Routes | Failing | Fitting ends | Nuts | Combination | Stubby only | Crowfoot | Blocked | "
          "Backups blocked | Bench, blocked in place | By hand blocked |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for st, r in res.items():
        s = r["summary"]
        md.append(f"| {st} | {s['routes']} | {s['routes_failing']} | {s['fitting_ends']} | {s['nuts']} | "
                  f"{s['nuts_combination']} | {s['nuts_stubby_only']} | {s.get('nuts_crowfoot', 0)} | "
                  f"{s['nuts_blocked']} | {s['backups_blocked']} of {s['backups']} | "
                  f"{s['bench_blocked_in_place']} of {s['bench']} | {s['by_hand_blocked']} of {s['by_hand']} |")
    md.append("")
    for st, r in res.items():
        bad = [b for b in r["bends"] if not b["ok"]]
        if bad:
            md += [f"**{st}, routes that fail:**", ""]
            md += _table([dict(route=b["route"], smallest_r_mm=b["smallest_r_mm"], min_r_mm=b["min_r_mm"],
                               ends="; ".join(f"{e['straight_mm']} of {e['need_mm']} ({e['fitting']})"
                                              for e in b["ends"] if e["ok"] is False) or "-") for b in bad])
        tight = [w for w in r["wrench"] if w["status"] in ("stubby only", "crowfoot", "BLOCKED") and w["role"] != "bench"]
        if tight:
            md += [f"**{st}: nuts, backups and hand parts a combination wrench or hand can't swing on:**", ""]
            md += _table(tight)
        pre = [w for w in r["wrench"] if w.get("note", "-").startswith("made up before")]
        if pre:
            md += [f"**{st}: made up before the cables are routed past them** (status with the cables left out):", ""]
            md += _table([dict(part=w["part"], hex=w["hex"], role=w["role"], status=w["status"],
                               combination_free_deg=w["combination_free_deg"]) for w in pre])
    first = "FT-1" if "FT-1" in res else next(iter(res))
    md += [f"Every route in {first} (radius in mm; straight at each end against the fitting's L):", ""]
    md += _table([dict(route=b["route"], kind=b["kind"], od_mm=b["od_mm"], length_mm=b["length_mm"], bends=b["bends"],
                       r_mm=b["smallest_r_mm"], min_r_mm=b["min_r_mm"],
                       ends="; ".join(f"{e['straight_mm']}/{e['need_mm'] or '-'}" for e in b["ends"]) or "-",
                       ok="yes" if b["ok"] else "NO") for b in res[first]["bends"]])
    return md


def main():
    import ft_model as M          # noqa: E402  (ft_model puts this folder on sys.path; here it's the other way round)
    states = sys.argv[1:] or ["FT-0", "FT-1", "FT-1V"]
    OUT.mkdir(exist_ok=True)
    res = {}
    for st in states:
        t0 = time.time()
        parts = M.build(st)
        res[st] = check(parts, list(GV.LAST))
        print(st, res[st]["summary"], f"{time.time() - t0:.0f} s", flush=True)
    (OUT / "gv_checks.json").write_text(json.dumps(res, indent=1, default=str))
    (OUT / "gv_checks.md").write_text("\n".join(["# Gas and vacuum lines: bend radius and wrench clearance", ""]
                                                + md_section(res, head="")[1:]) + "\n")
    print("wrote", OUT / "gv_checks.json", OUT / "gv_checks.md")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parents[1]))
    main()
