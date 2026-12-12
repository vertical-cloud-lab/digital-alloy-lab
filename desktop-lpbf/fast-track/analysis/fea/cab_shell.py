"""Shell-and-beam CalculiX models for the control cabinet (#408): a small structured mesher for axis-aligned sheet
rectangles (S8R), straight beams (B32R), rigid bodies with point masses for the parts, a .frd reader for CalculiX's
expanded 3D output, the shock by modal superposition, and rendering through ../../analysis/fea/render_fea.py.

Why shells here when ft_struct.py meshes solids: the cabinet is 1.9-2.7 mm sheet over 600 mm, which solid tets would
need hundreds of thousands of elements to bend correctly. CalculiX expands each S8R and B32R into C3D20R internally;
its .frd output is on that expanded mesh, which read_frd_mesh() reads back.

Checked on small cases before use (scratch /tmp/ccx_test, 2026-12-12): a 500 mm BOX cantilever with a tip mass
(CalculiX's BOX section is stiffer than the thick-wall formula: a 30 x 30 box with 1.63 mm walls gives 27,580 mm4,
80/20's 30-3030 being 27,474 mm4); a 200 mm square S8R plate with a rigid-body part of 8 point masses (gravity reaction
18.15 N against 18.13 N by hand). A rigid body that holds a beam node takes only that node's translations, so it acts
as a pin there: the cabinet's feet on the stand's uprights are modeled that way (one bolt through a tab).
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import subprocess
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
RENDER = HERE.parents[2] / "analysis" / "fea" / "render_fea.py"      # desktop-lpbf/analysis/fea/render_fea.py
RUN = pathlib.Path(os.environ.get("FT_STRUCT_RUN", "/tmp/ft-cabinet-fea"))


class Model:
    """Nodes (merged by position), S8R shells by section, B32R beams by section, point masses, rigid bodies."""

    def __init__(self):
        self.nodes = {}            # rounded (x, y, z) -> id
        self.xyz = []              # id-1 -> (x, y, z)
        self.shells = {}           # elset -> list of 8-node tuples
        self.shell_sec = {}        # elset -> (thickness, material)
        self.beams = {}            # elset -> list of 3-node tuples
        self.beam_sec = {}         # elset -> (section line, n1, material)
        self.masses = []           # (node, kg, group)
        self.rigid = []            # (name, [nodes], ref, rot)
        self.used_rigid = set()
        self.fixed = {}            # node -> dofs string
        self.springs = []          # (node, dof, k N/mm) to ground
        self.materials = {}
        self.groups = {}           # name -> dict(kind, info)

    # ---- nodes ----
    def node(self, p):
        k = (round(p[0], 3), round(p[1], 3), round(p[2], 3))
        n = self.nodes.get(k)
        if n is None:
            self.xyz.append((float(p[0]), float(p[1]), float(p[2])))
            n = len(self.xyz)
            self.nodes[k] = n
        return n

    def free_node(self, p):
        """A node that is never merged with another (a rigid body's reference node, a point mass)."""
        self.xyz.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.xyz)

    def arr(self):
        return np.asarray(self.xyz)

    # ---- sheets ----
    def rect(self, elset, plane, c, lines_a, lines_b, t, mat, keep=None):
        """An S8R mesh on the plane `plane` ('x', 'y' or 'z') at coordinate c, over the grid lines_a x lines_b of the
        other two axes in order (x->(y, z), y->(x, z), z->(x, y)). keep(a, b): False drops the element centred there."""
        ax = {"x": (1, 2), "y": (0, 2), "z": (0, 1)}[plane]
        pi = "xyz".index(plane)

        def P(a, b):
            p = [0.0, 0.0, 0.0]
            p[pi], p[ax[0]], p[ax[1]] = c, a, b
            return self.node(p)
        els = self.shells.setdefault(elset, [])
        for i in range(len(lines_a) - 1):
            a0, a1 = lines_a[i], lines_a[i + 1]
            am = 0.5 * (a0 + a1)
            for j in range(len(lines_b) - 1):
                b0, b1 = lines_b[j], lines_b[j + 1]
                bm = 0.5 * (b0 + b1)
                if keep is not None and not keep(am, bm):
                    continue
                els.append((P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1), P(am, b0), P(a1, bm), P(am, b1), P(a0, bm)))
        self.shell_sec[elset] = (t, mat)

    # ---- beams ----
    def beam(self, elset, stations, p0, d, section, n1, mat):
        """B32R elements along p0 + s d for the sorted stations s (each element spans two stations, with a midside
        node). Returns {s: node}."""
        p0, d = np.asarray(p0, float), np.asarray(d, float)
        out = {}
        els = self.beams.setdefault(elset, [])
        for s0, s1 in zip(stations[:-1], stations[1:]):
            a, b, m = self.node(p0 + s0 * d), self.node(p0 + s1 * d), self.node(p0 + 0.5 * (s0 + s1) * d)
            els.append((a, m, b))
            out[s0], out[s1] = a, b
        self.beam_sec[elset] = (section, n1, mat)
        return out

    # ---- selections ----
    def shell_nodes(self, elsets):
        ids = set()
        for e in elsets:
            for el in self.shells[e]:
                ids.update(el)
        return np.array(sorted(ids))

    def pick(self, cand, pred):
        X = self.arr()[cand - 1]
        return cand[pred(X)]

    # ---- parts as rigid bodies ----
    def rigid_body(self, name, nodes, com, masses=()):
        """A rigid body over `nodes` (+ the point masses' nodes), reference node at com. masses: [(p, kg)]."""
        nodes = [int(n) for n in nodes if int(n) not in self.used_rigid]
        mn = []
        for p, kg in masses:
            k = self.free_node(p)
            self.masses.append((k, kg, name))
            mn.append(k)
        ref, rot = self.free_node(com), self.free_node(com)
        self.used_rigid.update(nodes)
        self.rigid.append((name, nodes + mn, ref, rot))
        return ref

    def lump(self, name, nodes, kg):
        nodes = list(nodes)
        for n in nodes:
            self.masses.append((int(n), kg / len(nodes), name))


def box_points(com, size, kg):
    """8 point masses of kg/8 at com + (+-a, +-b, +-c)/(2 sqrt 3): a uniform box's mass, center and inertia."""
    a, b, c = size
    k = 2.0 * math.sqrt(3.0)
    return [((com[0] + sx * a / k, com[1] + sy * b / k, com[2] + sz * c / k), kg / 8.0)
            for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


def grid(lo, hi, keys, h, merge=None):
    """Grid lines from lo to hi through the key coordinates inside, no gap wider than h; keys closer than `merge`
    (default h/4) to one already taken are dropped."""
    merge = h / 4.0 if merge is None else merge
    ks = sorted({lo, hi} | {k for k in keys if lo < k < hi})
    kk = [ks[0]]
    for k in ks[1:]:
        if k - kk[-1] >= merge or k == hi:
            if k == hi and hi - kk[-1] < merge and len(kk) > 1:
                kk[-1] = hi
            else:
                kk.append(k)
    out = [kk[0]]
    for a, b in zip(kk[:-1], kk[1:]):
        n = max(1, int(math.ceil((b - a) / h - 1e-9)))
        out += [a + (b - a) * i / n for i in range(1, n + 1)]
    return out


# --------------------------------------------------------------------------------------------------
# CalculiX input
# --------------------------------------------------------------------------------------------------
def _lines(ids, per=16):
    ids = list(map(int, ids))
    return "\n".join(",".join(map(str, ids[k:k + per])) for k in range(0, len(ids), per)) + "\n"


def write_inp(md, job, steps):
    """steps: list of CalculiX step texts (each with its own *STEP ... *END STEP)."""
    RUN.mkdir(parents=True, exist_ok=True)
    X = md.arr()
    L = ["*HEADING", f"FT cabinet {job}", "*NODE, NSET=NALL"]
    L += [f"{i + 1},{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}" for i, p in enumerate(X)]
    eid = 0
    for es, els in md.shells.items():
        L.append(f"*ELEMENT, TYPE=S8R, ELSET={es}")
        for el in els:
            eid += 1
            L.append(f"{eid}," + ",".join(map(str, el)))
    for es, els in md.beams.items():
        L.append(f"*ELEMENT, TYPE=B32R, ELSET={es}")
        for el in els:
            eid += 1
            L.append(f"{eid}," + ",".join(map(str, el)))
    # point masses: summed by node, then one MASS elset for each distinct value
    per_node = {}
    for n, kg, grp in md.masses:
        per_node[n] = per_node.get(n, 0.0) + kg
    by_val = {}
    for n, kg in per_node.items():
        by_val.setdefault(float(f"{kg:.6e}"), []).append(n)
    mass_sets = []
    for k, (kg, ns) in enumerate(sorted(by_val.items())):
        es = f"PM{k}"
        L.append(f"*ELEMENT, TYPE=MASS, ELSET={es}")
        for n in ns:
            eid += 1
            L.append(f"{eid},{n}")
        mass_sets.append((es, kg))
    L.append("*ELSET, ELSET=EMASS")
    L.append(",".join(es for es, _ in mass_sets[:1]) if mass_sets else "")
    for es, _ in mass_sets[1:]:
        L.append(es)
    for name, (E, nu, rho) in md.materials.items():
        L += [f"*MATERIAL, NAME={name}", "*ELASTIC", f"{E},{nu}", "*DENSITY", f"{rho * 1e-12:.6e}"]
    for es, (t, mat) in md.shell_sec.items():
        L += [f"*SHELL SECTION, ELSET={es}, MATERIAL={mat}", f"{t}"]
    for es, (sec, n1, mat) in md.beam_sec.items():
        kind, data = sec
        L += [f"*BEAM SECTION, ELSET={es}, MATERIAL={mat}, SECTION={kind}", ",".join(f"{v}" for v in data),
              ",".join(f"{v}" for v in n1)]
    for es, kg in mass_sets:
        L += [f"*MASS, ELSET={es}", f"{kg * 1e-3:.6e}"]
    for k, (name, nodes, ref, rot) in enumerate(md.rigid):
        L.append(f"*NSET, NSET=R{k}")
        L.append(_lines(nodes).rstrip("\n"))
        L.append(f"*RIGID BODY, NSET=R{k}, REF NODE={ref}, ROT NODE={rot}")
    if md.fixed:
        L.append("*BOUNDARY")
        for n, dofs in md.fixed.items():
            L.append(f"{n},{dofs[0]},{dofs[1]}")
    if md.springs:
        for k, (n, dof, kk) in enumerate(md.springs):
            eid += 1
            L += [f"*ELEMENT, TYPE=SPRING1, ELSET=SP{k}", f"{eid},{n}", f"*SPRING, ELSET=SP{k}", f"{dof}", f"{kk:.6e}"]
    L.append("*ELSET, ELSET=EALL")
    L.append(",".join(list(md.shells) + list(md.beams)))
    for s in steps:
        L.append(s.strip())
    (RUN / f"{job}.inp").write_text("\n".join(x for x in L if x != "") + "\n")
    return RUN / f"{job}.inp"


def grav_step(direction, out_nodes="NALL", mag=9810.0):
    d = ",".join(f"{v:g}" for v in direction)
    return (f"*STEP\n*STATIC\n*DLOAD, OP=NEW\nEALL,GRAV,{mag},{d}\nEMASS,GRAV,{mag},{d}\n"
            f"*NODE PRINT, NSET={out_nodes}, TOTALS=ONLY\nRF\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")


def freq_step(n):
    return f"*STEP\n*FREQUENCY, SOLVER=SPOOLES\n{n}\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP"


def run_ccx(job, threads=None):
    """One thread, always: CalculiX 2.21's multithreaded SPOOLES returned corrupt static solutions on this machine
    (2026-12-12: a DIN local model's +z step 28x its own -z mirror, single nodes at 100x their neighbours); the same
    decks run on one thread came out clean and mirror-exact. Run several jobs side by side for speed instead."""
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="1", CCX_NPROC_EQUATION_SOLVER="1", CCX_NPROC_STIFFNESS="1",
               CCX_NPROC_RESULTS="1")
    r = subprocess.run(["ccx", "-i", job], cwd=RUN, env=env, capture_output=True, text=True)
    (RUN / f"{job}.log").write_text(r.stdout + r.stderr)
    if "*ERROR" in r.stdout or r.returncode != 0 or not (RUN / f"{job}.frd").exists():
        tail = "\n".join([l for l in r.stdout.splitlines() if "ERROR" in l][:10]) or r.stdout[-2000:]
        raise RuntimeError(f"ccx failed for {job}:\n{tail}")
    return time.time() - t0


# --------------------------------------------------------------------------------------------------
# .frd / .dat
# --------------------------------------------------------------------------------------------------
def read_frd(job):
    """The expanded mesh and every result block. Returns (nodes {id: xyz}, elements [(id, type, mat, [nodes])],
    blocks [dict(name, step, ids, vals)])."""
    nodes, elems, blocks = {}, [], []
    cur = None
    mode = None
    el = None
    step = 0
    with open(RUN / f"{job}.frd") as f:
        for line in f:
            if line.startswith("    2C"):
                mode = "n"
                continue
            if line.startswith("    3C"):
                mode = "e"
                continue
            if line.startswith("    1PSTEP"):
                step += 1
                continue
            if line.startswith(" -4"):
                cur = dict(name=line.split()[1], step=step, ids=[], vals=[])
                blocks.append(cur)
                mode = "r"
                continue
            if line.startswith(" -3"):
                mode = None
                cur = None
                continue
            if mode == "n" and line.startswith(" -1"):
                nid = int(line[3:13])
                nodes[nid] = (float(line[13:25]), float(line[25:37]), float(line[37:49]))
            elif mode == "e":
                if line.startswith(" -1"):
                    p = line.split()
                    el = [int(p[1]), int(p[2]), int(p[4]), []]
                    elems.append(el)
                elif line.startswith(" -2"):
                    el[3] += [int(x) for x in line.split()[1:]]
            elif mode == "r" and line.startswith(" -1") and cur is not None:
                n = (len(line.rstrip("\n")) - 13) // 12
                cur["ids"].append(int(line[3:13]))
                cur["vals"].append([float(line[13 + 12 * k:25 + 12 * k]) for k in range(n)])
    for b in blocks:
        b["ids"] = np.array(b["ids"], dtype=np.int64)
        b["vals"] = np.array(b["vals"], dtype=float)
    return nodes, elems, blocks


def read_freqs(job):
    txt = (RUN / f"{job}.dat").read_text().splitlines()
    f, part = [], {}
    on = None
    for l in txt:
        if "E I G E N V A L U E   O U T P U T" in l:
            on = "f"
            continue
        if "P A R T I C I P A T I O N   F A C T O R S" in l:
            on = "p"
            continue
        if "E F F E C T I V E   M O D A L   M A S S" in l:
            on = "m"
            continue
        if "T O T A L   E F F E C T I V E" in l:
            on = None
            continue
        p = l.split()
        if on == "f" and len(p) >= 4 and p[0].isdigit():
            f.append(float(p[3]))
        elif on in ("p", "m") and len(p) >= 7 and p[0].isdigit():
            part.setdefault(on, {})[int(p[0])] = [float(x) for x in p[1:7]]
    return f, part.get("p", {}), part.get("m", {})


def read_totals(job):
    out, pending = [], False
    for line in (RUN / f"{job}.dat").read_text().splitlines():
        if "total force" in line:
            pending = True
            continue
        if pending:
            p = line.split()
            if len(p) == 3:
                out.append(tuple(float(x) for x in p))
                pending = False
    return out


def von_mises(S):
    sxx, syy, szz, sxy, syz, szx = S.T
    return np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3 * (sxy ** 2 + syz ** 2 + szx ** 2))


class Result:
    """The expanded mesh with node and material maps, and the result fields by step."""

    def __init__(self, job):
        nodes, elems, blocks = read_frd(job)
        self.ids = np.array(sorted(nodes), dtype=np.int64)
        self.idx = np.full(int(self.ids.max()) + 1, -1, dtype=np.int64)
        self.idx[self.ids] = np.arange(len(self.ids))
        self.X = np.array([nodes[i] for i in self.ids])
        self.elems = elems
        self.mat_of_node = np.full(len(self.ids), -1, dtype=np.int64)
        for eid, typ, mat, ns in elems:
            if typ in (4, 5, 1):                       # he20, pe15 (wedge), he8
                self.mat_of_node[self.idx[np.array(ns, dtype=np.int64)]] = mat
        self.blocks = blocks

    def fields(self, name):
        out = []
        for b in self.blocks:
            if b["name"] != name:
                continue
            nc = 6 if name == "STRESS" else 3
            F = np.zeros((len(self.ids), nc))
            sel = (b["ids"] < len(self.idx))
            rows = self.idx[b["ids"][sel]]
            ok = rows >= 0
            F[rows[ok]] = b["vals"][sel][ok][:, :nc]
            out.append((b["step"], F))
        return out

    def surface(self):
        """Boundary quads of the he20 elements (corner nodes), as triangles over the result's node rows."""
        from collections import Counter
        faces = []
        hexf = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        for eid, typ, mat, ns in self.elems:
            if typ != 4:
                continue
            c = ns[:8]
            for f in hexf:
                faces.append(tuple(c[i] for i in f))
        cnt = Counter(tuple(sorted(f)) for f in faces)
        tris = []
        for f in faces:
            if cnt[tuple(sorted(f))] == 1:
                a, b, c, d = (self.idx[x] for x in f)
                tris += [(a, b, c), (a, c, d)]
        return np.array(tris, dtype=np.int64)


def render(res, U, s, path, title, view, label="von Mises (MPa)", scale=None, clim=None, zoom=1.2, up=(0, 0, 1),
           cmap="turbo", rows=None):
    """Draw a field on the expanded surface with render_fea.py (child process). rows: limit to these node rows."""
    tri = res.surface()
    if rows is not None:
        keep = np.isin(tri, rows).all(axis=1)
        tri = tri[keep]
    used, inv = np.unique(tri, return_inverse=True)
    pts = res.X[used]
    diag = float(np.linalg.norm(pts.max(0) - pts.min(0)))
    umax = float(np.linalg.norm(U[used], axis=1).max())
    if scale is None:
        e = 10 ** math.floor(math.log10(max(0.05 * diag / max(umax, 1e-12), 1e-12)))
        x = 0.05 * diag / max(umax, 1e-12)
        scale = next((k * e for k in (1, 2, 5, 10) if x <= k * e), 10 * e)
    opt = dict(path=str(path), title=title + f"\ndeformation x{scale:g}", view=list(view), up=list(up), label=label,
               scale=float(scale), clim=None if clim is None else [float(c) for c in clim], mark=None, diag=diag,
               zoom=zoom, cmap=cmap)
    npz = RUN / f"render_{pathlib.Path(path).stem}.npz"
    np.savez(npz, pts=pts, tri=inv.reshape(-1, 3), U=np.asarray(U)[used], s=np.asarray(s, dtype=float)[used],
             opt=json.dumps(opt))
    r = subprocess.run([sys.executable, str(RENDER), str(npz)], capture_output=True, text=True, timeout=900)
    if r.returncode != 0 or not pathlib.Path(path).exists():
        print(f"  render failed for {pathlib.Path(path).name}: {r.stderr[-600:]}")
    return scale


# --------------------------------------------------------------------------------------------------
# Shock by modal superposition (base excitation, relative coordinates, mass-normalized modes)
# --------------------------------------------------------------------------------------------------
def half_sine(t, a_peak, T):
    return np.where((t >= 0) & (t <= T), a_peak * np.sin(np.pi * t / T), 0.0)


def modal_time_history(freqs, gammas, a_b, dt, zeta):
    """q_i(t) for q'' + 2 zeta w q' + w^2 q = -gamma a_b(t) (Newmark average acceleration). Returns q, qdd [n_t, n_modes]."""
    w = 2 * np.pi * np.asarray(freqs)
    g = np.asarray(gammas)
    n = len(a_b)
    q = np.zeros((n, len(w)))
    qd = np.zeros_like(q)
    qdd = np.zeros_like(q)
    qdd[0] = -g * a_b[0]
    beta, gam = 0.25, 0.5
    keff = w ** 2 + gam / (beta * dt) * 2 * zeta * w + 1.0 / (beta * dt * dt)
    for i in range(1, n):
        p = (-g * a_b[i] + (q[i - 1] / (beta * dt * dt) + qd[i - 1] / (beta * dt) + (0.5 / beta - 1) * qdd[i - 1])
             + 2 * zeta * w * (gam / (beta * dt) * q[i - 1] + (gam / beta - 1) * qd[i - 1]
                               + dt * (gam / (2 * beta) - 1) * qdd[i - 1]))
        q[i] = p / keff
        qdd[i] = (q[i] - q[i - 1]) / (beta * dt * dt) - qd[i - 1] / (beta * dt) - (0.5 / beta - 1) * qdd[i - 1]
        qd[i] = qd[i - 1] + dt * ((1 - gam) * qdd[i - 1] + gam * qdd[i])
    return q, qdd


def srs_of(acc, dt, freqs, zeta=0.05):
    """Maximax absolute-acceleration shock response spectrum of each column of acc [n_t, n_sig] (any units) at freqs
    (Hz), by Newmark average acceleration. Returns [n_sig, n_f]."""
    acc = np.asarray(acc, float)
    w = 2 * np.pi * np.asarray(freqs, float)[None, :]
    n_t, n_s = acc.shape
    z = np.zeros((n_s, w.shape[1]))
    zd = np.zeros_like(z)
    zdd = -acc[0][:, None] + 0 * z
    peak = np.zeros_like(z)
    beta, gam = 0.25, 0.5
    keff = w ** 2 + gam / (beta * dt) * 2 * zeta * w + 1.0 / (beta * dt * dt)
    for i in range(1, n_t):
        a = acc[i][:, None]
        p = (-a + (z / (beta * dt * dt) + zd / (beta * dt) + (0.5 / beta - 1) * zdd)
             + 2 * zeta * w * (gam / (beta * dt) * z + (gam / beta - 1) * zd + dt * (gam / (2 * beta) - 1) * zdd))
        z1 = p / keff
        zdd1 = (z1 - z) / (beta * dt * dt) - zd / (beta * dt) - (0.5 / beta - 1) * zdd
        zd = zd + dt * ((1 - gam) * zdd + gam * zdd1)
        z, zdd = z1, zdd1
        np.maximum(peak, np.abs(zdd + a), out=peak)
    return peak


# --------------------------------------------------------------------------------------------------
# Mass bookkeeping on the expanded mesh, and participation factors computed here.
# CalculiX 2.21's own participation factors count a rigid body's rotation node as if its three degrees of freedom
# were translations (checked 2026-12-12 on the stack-light model: its modal sum of the static response was 4.4x and
# 209x the static solution in x and y, 1.00x in z). So the factors are recomputed here from the mode shapes: every
# element's mass spread over its expanded nodes, every point mass moved with its rigid body (the body's motion fitted
# to its tied nodes' expanded nodes), every lumped mass with its node.
# --------------------------------------------------------------------------------------------------
def element_masses(md):
    """{element id: kg} for the shells and beams, in write_inp's numbering."""
    X = md.arr()
    out = {}
    eid = 0
    for es, els in md.shells.items():
        t, mat = md.shell_sec[es]
        rho = md.materials[mat][2]
        for el in els:
            eid += 1
            p = X[np.array(el[:4]) - 1]
            out[eid] = 0.5 * np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[1])) * t * 1e-9 * rho
    for es, els in md.beams.items():
        rho = md.materials[md.beam_sec[es][2]][2]
        sec = md.beam_sec[es][0]
        area = 184.0 if sec[0] == "BOX" else float(sec[1][0]) * float(sec[1][1])
        for el in els:
            eid += 1
            out[eid] = np.linalg.norm(X[el[2] - 1] - X[el[0] - 1]) * area * 1e-9 * rho
    return out


class MassMap:
    """Rows of the expanded mesh with their share of the elements' mass, and, for each point mass, the rows its motion
    is read from (a rigid body's fit, or its node's expanded rows)."""

    def __init__(self, md, res):
        from scipy.spatial import cKDTree
        self.res = res
        n = len(res.ids)
        self.m_rows = np.zeros(n)
        em = element_masses(md)
        for eid, typ, mat, ns in res.elems:
            if eid in em:
                rows = res.idx[np.array(ns, dtype=np.int64)]
                self.m_rows[rows] += em[eid] * 1e-3 / len(rows)          # kg -> t
        tree = cKDTree(res.X)
        X = md.arr()
        th = {}
        for es, els in md.shells.items():
            t = md.shell_sec[es][0]
            for el in els:
                for nd in el:
                    th[nd] = max(th.get(nd, 0.0), t)

        def exp_rows(node):
            r = th.get(int(node), 2.0) / 2 + 0.02
            return tree.query_ball_point(X[int(node) - 1], r)
        self.exp_rows = exp_rows
        # rigid bodies: the rows of their tied nodes (for the fit) and their point masses
        self.bodies = []
        point = {}
        for name, nodes, ref, rot in md.rigid:
            pm = [(k, kg) for k, kg, grp in md.masses if grp == name and k in nodes]
            tied = [nd for nd in nodes if nd not in {k for k, _ in pm}]
            rows = sorted({r for nd in tied for r in exp_rows(nd)})
            if not pm or not rows:
                continue
            self.bodies.append(dict(name=name, rows=np.array(rows, dtype=np.int64), ref=X[ref - 1],
                                    pts=np.array([X[k - 1] for k, _ in pm]), kg=np.array([kg for _, kg in pm])))
            for k, _ in pm:
                point[k] = True
        # lumped masses on panel nodes (not in a rigid body's point set)
        self.lumped = []
        for k, kg, grp in md.masses:
            if k in point:
                continue
            rows = exp_rows(k)
            if rows:
                self.lumped.append((np.array(rows, dtype=np.int64), kg * 1e-3))
        self.total_t = self.m_rows.sum() + sum(b["kg"].sum() * 1e-3 for b in self.bodies) + sum(kg for _, kg in self.lumped)

    def body_motion(self, F, b):
        """Fit u = a + theta x (x - ref) to the field F (rows x 3) over the body's rows; returns (a, theta)."""
        P = self.res.X[b["rows"]] - b["ref"]
        D = F[b["rows"]]
        n = len(P)
        A = np.zeros((3 * n, 6))
        A[0::3, 0] = A[1::3, 1] = A[2::3, 2] = 1.0
        # theta x r = (ty rz - tz ry, tz rx - tx rz, tx ry - ty rx)
        A[0::3, 4], A[0::3, 5] = P[:, 2], -P[:, 1]
        A[1::3, 3], A[1::3, 5] = -P[:, 2], P[:, 0]
        A[2::3, 3], A[2::3, 4] = P[:, 1], -P[:, 0]
        sol = np.linalg.lstsq(A, D.reshape(-1), rcond=None)[0]
        return sol[:3], sol[3:]

    def at(self, F, b, p):
        a, th = self.body_motion(F, b)
        return a + np.cross(th, np.asarray(p) - b["ref"])

    def gamma(self, F):
        """(phi^T M r for r = x, y, z; phi^T M phi) of a field F (rows x 3), masses in tonnes."""
        g = (self.m_rows[:, None] * F).sum(0)
        nn = float((self.m_rows * (F ** 2).sum(1)).sum())
        for b in self.bodies:
            a, th = self.body_motion(F, b)
            u = a + np.cross(th, b["pts"] - b["ref"])
            w = b["kg"] * 1e-3
            g += (w[:, None] * u).sum(0)
            nn += float((w * (u ** 2).sum(1)).sum())
        for rows, kg in self.lumped:
            u = F[rows].mean(0)
            g += kg * u
            nn += kg * float((u ** 2).sum())
        return g, nn
