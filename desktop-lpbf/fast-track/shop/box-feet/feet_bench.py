#!/usr/bin/env python3
"""The leaning check with the bench under the frame (Sterling's follow-up of Dec 30 on decision 3).

No bench is bought. Sterling's order of preference: (1) the bench beside the robot arm enclosure, wheels taken off;
(2) the bench across from the atomizer in CB 154, cleared off; (3) a stable one from Facilities. Neither 1 nor 2 is
measured yet, so the bench enters here as a range, and measuring-sheet row W1 says what to read off each.

A bench changes the leaning check in two ways:

* its height sets where a person's hands land: the lid's top face is 441 mm above the bench top (FT-1 as drawn), so
  it is at 1.15 m on a 28 in. bench and 1.35 m on a 36 in. one. The loads below (1,000 N down, a full adult's weight
  on stiff arms; 300 N sideways) are taken at every height, so the answer doesn't hang on how people lean;
* its top bends under a lean, and the frame's base rails, bolted to it, follow. The four support posts then stop being
  coplanar: the frame twists, and the box, bolted to the support rails, is twisted with it.

Two parts:

  bench   the bench under the frame in CalculiX: the top as S8R shells (orthotropic maple or isotropic board), its
          legs and rails as B32 box beams, legs pinned or anchored at the floor. For a 500 N lean at the top's front
          edge (every 100 mm along it), or on the box's lid, it gives the twist at the four support posts' feet
          (the frame follows the top: 30-3030 base rails are about 50 times less stiff than a 1-3/4 in. maple top),
          and how far the front edge goes down where the lean is (what row W1's dial indicator reads). Also the
          sideways and fore-aft sway of the top under a 250 N push (IEC 61010-1's push force).
  box     feet_fea's box (lid open or closed) with the two support rails as beams pinned on the posts and the four
          screws as springs preloaded to 3 kN (about 3.6 N m): the posts moved by a twist t, alone and with a lean
          on the lid. Screw tension, pads, stress, the collar seats' flatness and the seal washers' seating.

Run from the repository root (needs feet_fea's Schur caches or builds them, about 4 min; ccx on the PATH):
    python3 -P -E desktop-lpbf/fast-track/shop/box-feet/feet_bench.py [bench|box|md|all]
'bench' and 'box' each save their part in /tmp/feet-bench (they can run at the same time); 'md' merges them into
out/bench.json and writes out/bench.md beside this script; 'all' does all three.
"""
import json
import math
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "out")
SCR = "/tmp/feet-bench"
T0 = time.time()
IN = 25.4


def log(*a):
    print("[%6.1f s]" % (time.time() - T0), *a, flush=True)


# ---------------------------------------------------------------------------------------------------------------------
# FT-1 as drawn (cad/ft_model.py, cad/vendor/enclosure-frame/ef_fixture.py)
# ---------------------------------------------------------------------------------------------------------------------
XC, YC = -28.0, 45.0                 # the deck's center (world): the box's center in plan
RAIL_DY = 5.25 * IN                  # support and base rails at YC -+ 133.35
POST_DX = 275.0                      # support posts at XC -+ 275
LID_ABOVE_TOP = 440.6                # the lid's top face above the bench top (z 168.0 against bench_z -272.6)
RIM_ABOVE_TOP = 434.7                # the box's rim (z 162.1)
BENCH0 = dict(L=72.0 * IN, D=36.0 * IN, x0=-866.0, y0=-360.0)   # ef_fixture.BENCH: where the machine stands on it
MAPLE = dict(E1=12.6e3, E2=1.65e3, E3=0.82e3, n12=0.42, n13=0.47, n23=0.71, G12=1.40e3, G13=0.80e3, G23=0.27e3)
BOARD = dict(E=3.5e3, nu=0.25)       # particle board or MDF under a laminate (est. 2.5-4 GPa)

# bench variants: the modeled bench, and what bench 1 or 2 may turn out to be
VARIANTS = {
    "modeled: Global 606987BL, 1-3/4 in. maple, 36 in., anchored": dict(top_t=1.75 * IN, top="maple", height=36 * IN,
                                                                        aprons=True, base="anchored"),
    "the same at 30 in. (wheels off), on its feet, not anchored": dict(top_t=1.75 * IN, top="maple", height=30 * IN,
                                                                      aprons=True, base="pinned"),
    "1-1/4 in. maple, 34 in., on its feet": dict(top_t=1.25 * IN, top="maple", height=34 * IN, aprons=True,
                                                 base="pinned"),
    "1-1/8 in. laminate on board, no aprons, 30 in., on its feet": dict(top_t=1.125 * IN, top="board", height=30 * IN,
                                                                       aprons=False, base="pinned"),
}


# ---------------------------------------------------------------------------------------------------------------------
# Part 1: the bench (CalculiX)
# ---------------------------------------------------------------------------------------------------------------------
def bench_inp(path, v, loads, h=25.0):
    """Write a CalculiX deck: the top as S8R at its mid-plane (z = -t/2, top surface z = 0), the legs and rails as B32
    BOX beams sharing the top's nodes (CalculiX joins them with rigid knots). loads: list of (name, [(x, y, z, Fx,
    Fy, Fz), ...]) applied at the nearest top node (z ignored: all on the top). One *STEP per load case."""
    L, D, x0, y0 = BENCH0["L"], BENCH0["D"], BENCH0["x0"], BENCH0["y0"]
    t = v["top_t"]
    zt = -t / 2
    leg_s, leg_w, leg_in = 2.0 * IN, 0.075 * IN, 38.0
    lx = (x0 + leg_in + leg_s / 2, x0 + L - leg_in - leg_s / 2)
    ly = (y0 + leg_in + leg_s / 2, y0 + D - leg_in - leg_s / 2)
    # node grid: S8R needs mid-side nodes, so a (2nx+1) x (2ny+1) grid with the corner nodes of each element
    xs = sorted(set(np.round(np.concatenate([np.linspace(x0, x0 + L, int(math.ceil(L / h)) + 1), lx,
                                             [XC - POST_DX, XC + POST_DX]]), 3)))
    ys = sorted(set(np.round(np.concatenate([np.linspace(y0, y0 + D, int(math.ceil(D / h)) + 1), ly,
                                             [YC - RAIL_DY, YC + RAIL_DY]]), 3)))
    xs, ys = np.array(xs), np.array(ys)
    # drop grid lines closer than 5 mm to a forced one (keeps elements regular)
    def clean(a, keep):
        out = []
        for q in a:
            if any(abs(q - k) < 1e-6 for k in keep) or all(abs(q - k) >= 5.0 for k in keep):
                out.append(q)
        return np.array(out)
    xs = clean(xs, list(lx) + [XC - POST_DX, XC + POST_DX, x0, x0 + L])
    ys = clean(ys, list(ly) + [YC - RAIL_DY, YC + RAIL_DY, y0, y0 + D])
    gx = np.concatenate([[xs[0]], np.ravel([[0.5 * (a + b), b] for a, b in zip(xs[:-1], xs[1:])])])
    gy = np.concatenate([[ys[0]], np.ravel([[0.5 * (a + b), b] for a, b in zip(ys[:-1], ys[1:])])])
    nid = {}
    lines = ["*HEADING", "bench under FT-1 (feet_bench.py)", "*NODE, NSET=NALL"]
    k = 0
    for j, yy in enumerate(gy):
        for i, xx in enumerate(gx):
            if i % 2 == 1 and j % 2 == 1:
                continue                       # no center node in S8R
            k += 1
            nid[(i, j)] = k
            lines.append(f"{k}, {xx:.4f}, {yy:.4f}, {zt:.4f}")
    top_nodes = dict(nid)
    els = []
    for j in range(0, len(gy) - 2, 2):
        for i in range(0, len(gx) - 2, 2):
            c = [nid[(i, j)], nid[(i + 2, j)], nid[(i + 2, j + 2)], nid[(i, j + 2)],
                 nid[(i + 1, j)], nid[(i + 2, j + 1)], nid[(i + 1, j + 2)], nid[(i, j + 1)]]
            els.append(c)
    lines.append("*ELEMENT, TYPE=S8R, ELSET=ETOP")
    for e, c in enumerate(els, 1):
        lines.append(f"{e}, " + ", ".join(map(str, c)))
    ne = len(els)

    def node_at(xx, yy):
        i = int(np.argmin(np.abs(gx - xx)))
        j = int(np.argmin(np.abs(gy - yy)))
        if (i, j) not in nid:
            i += 1 if i + 1 < len(gx) else -1
        return nid[(i, j)]

    beams = {"LEG": [], "APRON": [], "LOW": []}
    extra_nodes = []
    H = v["height"]
    zf = -H                                    # floor
    zl = zf + 6.0 * IN                         # lower rails' level
    # legs: floor -> lower-rail level -> top's mid-plane, 3-node B32 in pieces of about 100 mm
    leg_top = {}
    leg_low = {}
    feet = []
    for (xx, yy) in [(a, b) for a in lx for b in ly]:
        zs = np.concatenate([np.linspace(zf, zl, 3), np.linspace(zl, zt, max(3, 2 * int(math.ceil((zt - zl) / 100)) + 1))[1:]])
        ids = []
        for z in zs[:-1]:
            k += 1
            extra_nodes.append(f"{k}, {xx:.4f}, {yy:.4f}, {z:.4f}")
            ids.append(k)
        ids.append(node_at(xx, yy))
        feet.append(ids[0])
        leg_low[(xx, yy)] = ids[2]
        leg_top[(xx, yy)] = ids[-1]
        for a in range(0, len(ids) - 2, 2):
            beams["LEG"].append((ids[a], ids[a + 2], ids[a + 1]))
    # lower rails between the legs at zl, along x and y (3-node pieces of about 100 mm)
    def rail_line(p0, p1, z, key, n_end0, n_end1):
        nseg = max(1, int(math.ceil(math.dist(p0, p1) / 100)))
        pts = [(p0[0] + (p1[0] - p0[0]) * s / (2 * nseg), p0[1] + (p1[1] - p0[1]) * s / (2 * nseg)) for s in range(2 * nseg + 1)]
        ids = [n_end0]
        nonlocal k
        for (px, py) in pts[1:-1]:
            k += 1
            extra_nodes.append(f"{k}, {px:.4f}, {py:.4f}, {z:.4f}")
            ids.append(k)
        ids.append(n_end1)
        for a in range(0, len(ids) - 2, 2):
            beams[key].append((ids[a], ids[a + 2], ids[a + 1]))
    corners = [(lx[0], ly[0]), (lx[1], ly[0]), (lx[1], ly[1]), (lx[0], ly[1])]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        rail_line(a, b, zl, "LOW", leg_low[a], leg_low[b])
    # aprons: along the top's edges between the legs, on the top's nodes (sharing them)
    if v["aprons"]:
        for a, b in zip(corners, corners[1:] + corners[:1]):
            if abs(a[1] - b[1]) < 1e-6:
                ii = [i for i in range(len(gx)) if a[0] - 1e-6 <= gx[i] <= b[0] + 1e-6 or b[0] - 1e-6 <= gx[i] <= a[0] + 1e-6]
                jj = int(np.argmin(np.abs(gy - a[1])))
                ids = [nid[(i, jj)] for i in sorted(ii) if (i, jj) in nid]
            else:
                jj_ = [j for j in range(len(gy)) if min(a[1], b[1]) - 1e-6 <= gy[j] <= max(a[1], b[1]) + 1e-6]
                ii = int(np.argmin(np.abs(gx - a[0])))
                ids = [nid[(ii, j)] for j in sorted(jj_) if (ii, j) in nid]
            if len(ids) % 2 == 0:
                ids = ids[:-1]
            for q in range(0, len(ids) - 2, 2):
                beams["APRON"].append((ids[q], ids[q + 2], ids[q + 1]))
    lines += ["*NODE, NSET=NALL"] + extra_nodes
    e = ne
    for key, lst in beams.items():
        if not lst:
            continue
        lines.append(f"*ELEMENT, TYPE=B32R, ELSET=E{key}")
        for (a, b, c) in lst:
            e += 1
            lines.append(f"{e}, {a}, {c}, {b}")
    lines.append("*NSET, NSET=FEET")
    lines += [str(f) for f in feet]
    if v["top"] == "maple":
        m_ = MAPLE
        lines += ["*MATERIAL, NAME=WOOD", "*ELASTIC, TYPE=ENGINEERING CONSTANTS",
                  f"{m_['E1']}, {m_['E2']}, {m_['E3']}, {m_['n12']}, {m_['n13']}, {m_['n23']}, {m_['G12']}, {m_['G13']},",
                  f"{m_['G23']}, 0.0",
                  "*ORIENTATION, NAME=OR1", "1., 0., 0., 0., 1., 0."]
        lines += [f"*SHELL SECTION, ELSET=ETOP, MATERIAL=WOOD, ORIENTATION=OR1", f"{t:.4f}"]
    else:
        lines += ["*MATERIAL, NAME=WOOD", "*ELASTIC", f"{BOARD['E']}, {BOARD['nu']}"]
        lines += [f"*SHELL SECTION, ELSET=ETOP, MATERIAL=WOOD", f"{t:.4f}"]
    lines += ["*MATERIAL, NAME=STEEL", "*ELASTIC", "200000., 0.29"]
    w = 0.075 * IN
    if beams["LEG"]:
        lines += ["*BEAM SECTION, ELSET=ELEG, MATERIAL=STEEL, SECTION=BOX", f"{2 * IN}, {2 * IN}, {w}, {w}, {w}, {w}",
                  "1., 0., 0."]
    if beams["LOW"]:
        lines += ["*BEAM SECTION, ELSET=ELOW, MATERIAL=STEEL, SECTION=BOX", f"{1.5 * IN}, {1.0 * IN}, {w}, {w}, {w}, {w}",
                  "0., 0., 1."]                      # 1.5 in. tall (local 1 = z), 1 in. wide
    if beams["APRON"]:
        # 2 in. tall (local 1 = z), 1 in. wide, hung under the top: its center 47.6 mm below the top's mid-plane
        # (OFFSET1 in units of its 2 in. height), so it bends with the top as one section (bonded: the stiff end)
        off = -(v["top_t"] / 2 + 1.0 * IN) / (2.0 * IN) if v.get("apron_offset", True) else 0.0
        lines += [f"*BEAM SECTION, ELSET=EAPRON, MATERIAL=STEEL, SECTION=BOX, OFFSET1={off:.4f}",
                  f"{2.0 * IN}, {1.0 * IN}, {w}, {w}, {w}, {w}", "0., 0., 1."]
    lines += ["*BOUNDARY", "FEET, 1, 3"]
    if v["base"] == "anchored":
        lines += ["FEET, 4, 6"]
    for name, pts in loads:
        lines += ["*STEP", "*STATIC", "*CLOAD, OP=NEW"]      # OP=NEW: each step its own load, not the sum so far
        for (px, py, _pz, fx, fy, fz) in pts:
            n_ = node_at(px, py)
            for dof, fv in ((1, fx), (2, fy), (3, fz)):
                if abs(fv) > 0:
                    lines.append(f"{n_}, {dof}, {fv:.4f}")
        lines += ["*NODE PRINT, NSET=NALL", "U", "*END STEP"]
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return dict(gx=gx, gy=gy, nid=top_nodes, node_at=node_at, n_nodes=k, n_el=e)


def read_dat(path, n_steps):
    """Displacements per step from the .dat file: list of dict node -> (ux, uy, uz)."""
    out = []
    cur = None
    with open(path) as fh:
        for line in fh:
            s = line.strip()
            if s.startswith("displacements"):
                cur = {}
                out.append(cur)
                continue
            if cur is None or not s:
                continue
            parts = s.split()
            try:
                n = int(parts[0])
                cur[n] = tuple(float(q) for q in parts[1:4])
            except (ValueError, IndexError):
                pass
    assert len(out) == n_steps, (len(out), n_steps)
    return out


def post_feet():
    return [(XC + POST_DX, YC + RAIL_DY), (XC + POST_DX, YC - RAIL_DY), (XC - POST_DX, YC - RAIL_DY),
            (XC - POST_DX, YC + RAIL_DY)]


def twist_of(w4):
    """Out-of-plane of the four posts' feet, in order around (the fourth from the plane of the other three)."""
    return w4[0] - w4[1] + w4[2] - w4[3]


def run_bench():
    os.makedirs(SCR, exist_ok=True)
    y_front = BENCH0["y0"] + 10.0              # 10 mm in from the front edge
    x_lo, x_hi = BENCH0["x0"] + 50.0, BENCH0["x0"] + BENCH0["L"] - 50.0
    xs_lean = list(np.arange(x_lo, x_hi + 1, 100.0))
    loads = [(f"edge {x:.0f}", [(x, y_front, 0, 0, 0, -500.0)]) for x in xs_lean]
    pf = post_feet()
    # a lean on the lid's front edge reaches the bench through the frame: by statics on the box (lean 15 mm behind
    # the front rail's line, centered), all on the front rail's two posts, 250 N each
    loads.append(("on the lid, centered", [(pf[1][0], pf[1][1], 0, 0, 0, -250.0), (pf[2][0], pf[2][1], 0, 0, 0, -250.0)]))
    # a lean on the lid's front corner (over a front post): 500 N on that post
    loads.append(("on the lid's front corner", [(pf[1][0], pf[1][1], 0, 0, 0, -500.0)]))
    # 300 N pushing the rim back (+y), 434.7 mm above the top: a couple of 300 * 434.7 / 266.7 = 489 N per rail
    c_ = 300.0 * RIM_ABOVE_TOP / (2 * RAIL_DY) / 2
    loads.append(("300 N on the rim, front to back",
                  [(pf[1][0], pf[1][1], 0, 0, 75.0, +c_), (pf[2][0], pf[2][1], 0, 0, 75.0, +c_),
                   (pf[0][0], pf[0][1], 0, 0, 75.0, -c_), (pf[3][0], pf[3][1], 0, 0, 75.0, -c_)]))
    # 300 N pushing the rim sideways (+x): a couple over the posts' 550 mm
    c2 = 300.0 * RIM_ABOVE_TOP / (2 * POST_DX) / 2
    loads.append(("300 N on the rim, sideways",
                  [(pf[0][0], pf[0][1], 0, 75.0, 0, -c2), (pf[1][0], pf[1][1], 0, 75.0, 0, -c2),
                   (pf[2][0], pf[2][1], 0, 75.0, 0, +c2), (pf[3][0], pf[3][1], 0, 75.0, 0, +c2)]))
    # IEC 61010-1 7.4 push, 250 N at the top's front edge center, sideways and fore-aft (sway of the top)
    xm = BENCH0["x0"] + BENCH0["L"] / 2
    loads.append(("push 250 N sideways at the top", [(xm, y_front, 0, 250.0, 0, 0)]))
    loads.append(("push 250 N front to back at the top", [(xm, y_front, 0, 0, 250.0, 0)]))
    res = {}
    for name, v in VARIANTS.items():
        tag = "b%d" % list(VARIANTS).index(name)
        inp = os.path.join(SCR, tag + ".inp")
        info = bench_inp(inp, v, loads)
        r = subprocess.run(["ccx", "-i", tag], cwd=SCR, capture_output=True, text=True, timeout=1800,
                           env=dict(os.environ, OMP_NUM_THREADS="4"))
        if r.returncode != 0 or "Job finished" not in r.stdout:
            raise RuntimeError(r.stdout[-2000:])
        U = read_dat(os.path.join(SCR, tag + ".dat"), len(loads))
        rows = []
        feet_n = [info["node_at"](x, y) for (x, y) in pf]
        for (lname, pts), u in zip(loads, U):
            w4 = [u[n][2] for n in feet_n]
            row = dict(case=lname, post_feet_dz_mm=[round(q, 4) for q in w4], twist_mm=round(twist_of(w4), 4))
            if lname.startswith("edge") or lname.startswith("on the lid"):
                n_l = info["node_at"](pts[0][0], pts[0][1])
                row["dz_under_load_mm"] = round(u[n_l][2], 4)
                row["x_mm"] = round(pts[0][0], 1)
            if lname.startswith("push") or lname.startswith("300 N"):
                n_l = info["node_at"](pts[0][0], pts[0][1])
                row["sway_mm"] = round(math.hypot(u[n_l][0], u[n_l][1]), 4)
            rows.append(row)
        edge = [q for q in rows if q["case"].startswith("edge")]
        # where the frame stands: the front edge in front of the frame's front posts
        near = [q for q in edge if abs(q["x_mm"] - (XC - POST_DX)) <= 50 or abs(q["x_mm"] - (XC + POST_DX)) <= 50]
        res[name] = dict(variant=v, nodes=info["n_nodes"], elements=info["n_el"], cases=rows,
                         max_twist_edge_mm=max(abs(q["twist_mm"]) for q in edge),
                         max_twist_edge_at_x=[q["x_mm"] for q in edge if abs(q["twist_mm"]) == max(abs(z["twist_mm"]) for z in edge)][0],
                         edge_dz_near_posts_mm=min(q["dz_under_load_mm"] for q in near),
                         ratio_twist_to_edge_dz=max(abs(q["twist_mm"]) for q in edge) / abs(min(q["dz_under_load_mm"] for q in near)))
        log(f"bench {tag}: {name}: max twist {res[name]['max_twist_edge_mm']:.3f} mm per 500 N at the edge, "
            f"edge dz near the posts {res[name]['edge_dz_near_posts_mm']:.3f} mm")
    return dict(loads_note="500 N down 10 mm in from the front edge every 100 mm; leans on the lid passed to the posts "
                           "by statics; pushes 250 N at the top's front edge center",
                post_feet_world=pf, variants=res)


# ---------------------------------------------------------------------------------------------------------------------
# Part 2: the box on beam rails, the posts twisted (feet_fea's model)
# ---------------------------------------------------------------------------------------------------------------------
PINS = [(1, 1), (1, -1), (-1, -1), (-1, 1)]     # box coordinates (sign X, sign Y), pad order


def wpins_twist(t):
    """Pin (post-top) displacements for a twist t: the fourth post t out of the plane of the other three."""
    return {PINS[0]: t / 4, PINS[1]: -t / 4, PINS[2]: t / 4, PINS[3]: -t / 4}


def run_box():
    import feet_fea as FE
    FE.SCR = "/tmp/box-feet-fea"
    os.makedirs(FE.SCR, exist_ok=True)

    def w_rb(x, y, wp):
        sx = 1 if x > 0 else -1
        wm, wpp = wp[(sx, -1)], wp[(sx, 1)]
        return wm + (wpp - wm) * (y + FE.RAIL_SUP) / (2 * FE.RAIL_SUP)

    def solve(m, rails, F, wp=None, extra=None, spring=None):
        wp = wp or wpins_twist(0.0)
        f_full = m.f_grav + m.f_cont + (extra if extra is not None else 0)
        nI, nr = m.nI, rails.nd
        n = nI + nr
        K = np.zeros((n, n))
        K[:nI, :nI] = m.Ks
        K[nI:, nI:] = rails.K
        f = np.zeros(n)
        f[:nI] = m.cond_load(f_full)
        A, wrs = [], []
        for p in range(4):
            a = np.zeros(n)
            a[:nI] = m.washer_vec(p)
            xs_, ys_ = FE.SGN[p][0] * FE.SCREW[0], FE.SGN[p][1] * FE.SCREW[1]
            a[nI + rails.wdof(xs_, ys_)] = -1.0
            A.append(a)
            wrs.append(w_rb(xs_, ys_, wp))
        for p in range(4):
            if spring is None:
                f -= F[p] * A[p]
            else:
                K += FE.K_BOLT * np.outer(A[p], A[p])
                f -= (spring["F1"][p] - FE.K_BOLT * (wrs[p] + spring["s1"][p])) * A[p]
        rows, g0 = [], []
        for p in range(4):
            a_, b_ = m.c_slices[p]
            for kk, j in enumerate(range(a_, b_)):
                row = np.zeros(n)
                row[j] = 1.0
                nd_ = m.contact[p][kk]
                xn, yn = m.nodes[nd_, 0], m.nodes[nd_, 1]
                row[nI + rails.wdof(xn, yn)] = -1.0
                rows.append(row)
                g0.append(-w_rb(xn, yn, wp))
        x, lam, g, act, its = FE.pdas(K, f, np.array(rows), np.array(g0))
        uI = x[:nI]
        s = [float(A[p] @ x - wrs[p]) for p in range(4)]
        Fp = list(F) if spring is None else [spring["F1"][p] + FE.K_BOLT * (s[p] - spring["s1"][p]) for p in range(4)]
        fb = np.zeros(m.ndof)
        for p in range(4):
            ids, w = m.washer[p]
            np.add.at(fb, 3 * ids + 2, -Fp[p] * w)
        u = m.recover(f_full + fb, uI)
        return dict(u=u, uI=uI, lam=lam, gap=g, active=act, its=its, x=x, F=Fp, s=s)

    def summary(m, r, r0):
        o = FE.post(m, r)
        out = dict(screw_N=[round(q, 1) for q in o["screw_N"]],
                   screw_change_N=[round(q - q0, 1) for q, q0 in zip(o["screw_N"], r0["F"])],
                   screw_shear_N=[round(q, 1) for q in o["screw_shear_N"]],
                   pad_contact_N=[round(p_["contact_N"], 1) for p_ in o["pads"]],
                   bearing_nodes=[p_["n_contact"] for p_ in o["pads"]],
                   any_pad_separated=any(p_["n_contact"] == 0 for p_ in o["pads"]),
                   pad_max_gap_um=[round(1e3 * p_["max_gap_mm"], 1) for p_ in o["pads"]],
                   seat_plane_residual_um=round(o["seat_plane_residual_um"], 1),
                   floor_flatness_pv_um=round(o["floor_flatness_pv_um"], 1),
                   max_vm_tub_away_from_feet_MPa=round(o["max_vm_tub_away_from_feet_MPa"], 1),
                   max_vm_tub_away_from_feet_at=o["max_vm_tub_away_from_feet_at"],
                   max_vm_lid_MPa=round(o.get("max_vm_lid_MPa", float("nan")), 1) if "max_vm_lid_MPa" in o else None,
                   washer_wedge_um_max=round(max(w_["wedge_over_14mm_um"] for w_ in o["washer"]), 2),
                   washer_out_of_flat_um_max=round(max(w_["out_of_flat_um"] for w_ in o["washer"]), 2))
        return out

    F0 = 3000.0
    out = dict(preload_N=F0, k_bolt_N_per_mm=FE.K_BOLT, rails="30-3030 as beams, E 69 GPa, I 2.79 cm4, pinned on the "
               "posts at Y = -+275 mm, torsionally rigid; the posts' tops moved by the twist", cases={})
    TW = [0.05, 0.1, 0.2, 0.3, 0.5, 1.0]
    for lid in (False, True):
        m = FE.Model(lid=lid, name="lid closed" if lid else "lid open")
        m.condense()
        rails = FE.Rails(m)
        r0 = solve(m, rails, [F0] * 4)                      # preload, posts level
        sp = dict(F1=[F0] * 4, s1=r0["s"])
        base = summary(m, solve(m, rails, [F0] * 4, spring=sp), r0)
        out["cases"][f"{m.name}: preloaded, posts level"] = base
        for t in TW:
            for sg in (1, -1):
                r = solve(m, rails, [F0] * 4, wp=wpins_twist(sg * t), spring=sp)
                out["cases"][f"{m.name}: twist {sg * t:+.2f} mm"] = summary(m, r, r0)
            log(f"{m.name}: twist {t} done")
        if lid:
            loads = {}
            for P in (500.0, 1000.0):
                fa, _, _ = FE.lid_edge_load(m, -P, 2, FE.LID_Z[1])
                loads[f"{P:.0f} N down on the lid's front edge"] = fa
            fb_, _, _ = FE.lid_edge_load(m, -300.0, 0, FE.ZC1)
            loads["300 N pushing the rim back"] = fb_
            for lname, fl in loads.items():
                for t in (0.0, 0.05, 0.1, 0.2, 0.3, 0.5):
                    for sg in ((1,) if t == 0 else (1, -1)):
                        r = solve(m, rails, [F0] * 4, wp=wpins_twist(sg * t), extra=fl, spring=sp)
                        out["cases"][f"{m.name}: {lname}, twist {sg * t:+.2f} mm"] = summary(m, r, r0)
                log(f"{m.name}: {lname} done")
        del m
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------------------------------------------------
def write_md(R):
    B, X = R.get("bench"), R.get("box")
    L = []
    a = L.append
    a("# The leaning check with the bench under the frame")
    a("")
    a("Made by [`feet_bench.py`](../feet_bench.py); every number is in [`bench.json`](bench.json). Sterling's follow-up "
      "(Dec 30): no bench is bought; bench 1 (beside the robot arm enclosure, wheels off) or bench 2 (across from the "
      "atomizer in CB 154). Neither is measured, so the bench is a range here and measuring-sheet row W1 says what to "
      "read. The lid's top face is 441 mm above the bench top, so it is at 1.15 m on a 28 in. bench, 1.20 m on 30 in., "
      "1.30 m on 34 in. and 1.35 m on 36 in.")
    a("")
    if B and X:
        C = X["cases"]
        tw = max(r["max_twist_edge_mm"] for r in B["variants"].values())
        corner = max(abs(q["twist_mm"]) for r in B["variants"].values() for q in r["cases"]
                     if q["case"] == "on the lid's front corner")
        t1 = [C[f"lid closed: twist {s_ * 1.0:+.2f} mm"] for s_ in (1, -1)] + [C[f"lid open: twist {s_ * 1.0:+.2f} mm"] for s_ in (1, -1)]
        a("## What it means")
        a("")
        a(f"- **The screws and feet pass on every bench modeled.** The worst twist any of them gives the frame is {tw:.2f} mm "
          f"(a lean on the top's front edge; {corner:.2f} mm leaning on the lid's front corner), and the box takes 1.0 mm "
          f"with no pad lifting (screw tension changes {max(max(abs(q) for q in r['screw_change_N']) for r in t1):.0f} N or "
          f"less from 3 kN, the seats {max(r['seat_plane_residual_um'] for r in t1):.0f} um or less out of plane, "
          f"{max(r['max_vm_tub_away_from_feet_MPa'] for r in t1):.0f} MPa or less away from the feet).")
        a("- **So the bench is chosen for the rest of the printer** (measuring-sheet row W1): the frame's modes (#409: the "
          "bench sets their ceiling) and the opening for the piston drive.")
        a("- **Don't lean your weight on the lid:** 1,000 N on its front edge takes the lid and its clamps past the 140 MPa "
          "working limit in the model (where the lid is tied at the clamps, which the model overstates). 500 N, a forearm "
          "lean, stays under it.")
        a("")
    if B:
        a("## The bench: how much a lean twists the frame")
        a("")
        a("500 N down 10 mm in from the top's front edge, moved along it in 100 mm steps; the largest twist at the "
          "four support posts' feet (one foot out of the plane of the other three), and how far the edge goes down "
          "under the load in front of the frame's posts (what a dial indicator reads). Leans on the lid pass to the "
          "posts by statics. Sway: a 250 N push at the top's front edge.")
        a("")
        a("| bench | twist, worst edge lean (mm per 500 N) | edge down under the lean, at the frame (mm) | twist / edge down | lean on the lid, centered / corner: twist (mm) | 300 N on the rim, back / sideways: twist (mm) | sway, 250 N sideways / back (mm) |")
        a("|---|---|---|---|---|---|---|")
        for name, r in B["variants"].items():
            c = {q["case"]: q for q in r["cases"]}
            t_lc = abs(c["on the lid, centered"]["twist_mm"])
            t_lk = abs(c["on the lid's front corner"]["twist_mm"])
            t_rb = abs(c["300 N on the rim, front to back"]["twist_mm"])
            t_rs = abs(c["300 N on the rim, sideways"]["twist_mm"])
            s_s = c["push 250 N sideways at the top"]["sway_mm"]
            s_b = c["push 250 N front to back at the top"]["sway_mm"]
            a(f"| {name} | {r['max_twist_edge_mm']:.3f} (at x {r['max_twist_edge_at_x']:.0f}) | "
              f"{abs(r['edge_dz_near_posts_mm']):.3f} | {r['ratio_twist_to_edge_dz']:.2f} | "
              f"{t_lc:.3f} / {t_lk:.3f} | {t_rb:.3f} / {t_rs:.3f} | {s_s:.3f} / {s_b:.3f} |")
        a("")
    if X:
        C = X["cases"]
        a("## The box: the posts twisted, then a lean on the lid")
        a("")
        a(f"Screws preloaded to {X['preload_N']:.0f} N (about 3.6 N m at a nut factor of 0.2), then springs; {X['rails']}. "
          "The worse of the two signs of twist is shown.")
        a("")
        a("| lid | twist at the posts (mm) | screw tension change, worst (N) | a pad lifts | bearing nodes left, fewest of 252 | seats' plane residual (um) | floor out-of-flat (um) | max VM away from the feet (MPa) | seal washer wedge (um) |")
        a("|---|---|---|---|---|---|---|---|---|")
        for lid in ("lid open", "lid closed"):
            for t in (0.05, 0.1, 0.2, 0.3, 0.5, 1.0):
                rs = [C[f"{lid}: twist {s * t:+.2f} mm"] for s in (1, -1)]
                dmax = max(max(abs(q) for q in r['screw_change_N']) for r in rs)
                a(f"| {lid} | {t:.2f} | {dmax:.0f} | "
                  f"{'yes' if any(r['any_pad_separated'] for r in rs) else 'no'} | {min(min(r['bearing_nodes']) for r in rs)} | "
                  f"{max(r['seat_plane_residual_um'] for r in rs):.1f} | {max(r['floor_flatness_pv_um'] for r in rs):.0f} | "
                  f"{max(r['max_vm_tub_away_from_feet_MPa'] for r in rs):.0f} | {max(r['washer_wedge_um_max'] for r in rs):.1f} |")
        a("")
        a("| lean (lid closed) | twist at the posts (mm) | screw tension change, worst (N) | shear, worst (N) | a pad lifts | bearing nodes left, fewest | seats' plane residual (um) | max VM away from the feet (MPa) | max VM lid (MPa) |")
        a("|---|---|---|---|---|---|---|---|---|")
        for lname in ("500 N down on the lid's front edge", "1000 N down on the lid's front edge", "300 N pushing the rim back"):
            for t in (0.0, 0.05, 0.1, 0.2, 0.3, 0.5):
                rs = [C[f"lid closed: {lname}, twist {s * t:+.2f} mm"] for s in ((1,) if t == 0 else (1, -1))]
                a(f"| {lname} | {t:.2f} | {max(max(abs(q) for q in r['screw_change_N']) for r in rs):.0f} | "
                  f"{max(max(r['screw_shear_N']) for r in rs):.0f} | {'yes' if any(r['any_pad_separated'] for r in rs) else 'no'} | "
                  f"{min(min(r['bearing_nodes']) for r in rs)} | {max(r['seat_plane_residual_um'] for r in rs):.1f} | "
                  f"{max(r['max_vm_tub_away_from_feet_MPa'] for r in rs):.0f} | {max(r['max_vm_lid_MPa'] or 0 for r in rs):.0f} |")
        a("")
    with open(os.path.join(OUT, "bench.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    os.makedirs(SCR, exist_ok=True)
    parts = {"bench": os.path.join(SCR, "part_bench.json"), "box": os.path.join(SCR, "part_box.json")}
    if cmd in ("bench", "all"):                  # each part writes its own file, so the two can run at once
        json.dump(run_bench(), open(parts["bench"], "w"), indent=1)
    if cmd in ("box", "all"):
        json.dump(run_box(), open(parts["box"], "w"), indent=1)
    if cmd in ("md", "all"):
        path = os.path.join(OUT, "bench.json")
        R = json.load(open(path)) if os.path.exists(path) else {}
        for k, f in parts.items():
            if os.path.exists(f):
                R[k] = json.load(open(f))
        R["meta"] = dict(script="desktop-lpbf/fast-track/shop/box-feet/feet_bench.py", units="N, mm, MPa; um where named")
        json.dump(R, open(path, "w"), indent=1)
        write_md(R)
    log("done")


if __name__ == "__main__":
    main()
