"""Shared helpers for the issue-323 CalculiX field tests.

gmsh meshing (axisymmetric CAX8 and 3-D revolved C3D20R annuli), ccx input-deck writing,
running ccx, and parsing the ASCII .frd / .dat result files. Pure numpy; no ccx Python wrapper.
"""
from __future__ import annotations

import os
import re
import subprocess
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
RUNROOT = Path(os.environ.get("FE323_RUNROOT", "/tmp/fe323"))  # big .frd/.dat files stay out of git


# --------------------------------------------------------------------------- meshing
def mesh_axisym_rect(r_in, r_out, t, nr, nz, structured=True, h=None):
    """2-D r-z section [r_in, r_out] x [-t/2, t/2] meshed by gmsh.

    structured=True: transfinite 8-node quads (CAX8). structured=False: free 6-node triangles
    (CAX6) with target size h. Returns nodes (N,2) and connectivity (E,8|6) as 0-based indices.
    """
    import gmsh

    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("axi")
    g = gmsh.model.geo
    pts = [g.addPoint(r_in, -t / 2, 0), g.addPoint(r_out, -t / 2, 0),
           g.addPoint(r_out, t / 2, 0), g.addPoint(r_in, t / 2, 0)]
    ln = [g.addLine(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    cl = g.addCurveLoop(ln)
    s = g.addPlaneSurface([cl])
    if structured:
        g.mesh.setTransfiniteCurve(ln[0], nr + 1)
        g.mesh.setTransfiniteCurve(ln[2], nr + 1)
        g.mesh.setTransfiniteCurve(ln[1], nz + 1)
        g.mesh.setTransfiniteCurve(ln[3], nz + 1)
        g.mesh.setTransfiniteSurface(s)
        g.mesh.setRecombine(2, s)
    g.synchronize()
    if not structured:
        gmsh.option.setNumber("Mesh.MeshSizeMax", h)
        gmsh.option.setNumber("Mesh.MeshSizeMin", h)
        gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1)
    gmsh.model.mesh.generate(2)
    gmsh.model.mesh.setOrder(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    etype = 16 if structured else 9  # 8-node quad / 6-node triangle
    etags, enodes = gmsh.model.mesh.getElementsByType(etype)
    gmsh.finalize()
    xyz = xyz.reshape(-1, 3)
    idx = {int(tg): i for i, tg in enumerate(tags)}
    nper = 8 if structured else 6
    conn = np.array([idx[int(v)] for v in enodes]).reshape(-1, nper)
    nodes = xyz[:, :2].copy()
    # CalculiX wants counter-clockwise corners in the x(r)-y(z) plane
    p = nodes[conn[:, :3]]
    area2 = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - \
            (p[:, 2, 0] - p[:, 0, 0]) * (p[:, 1, 1] - p[:, 0, 1])
    flip = area2 < 0
    if flip.any():
        if structured:   # reverse corner order, remap mid-side nodes
            conn[flip] = conn[flip][:, [0, 3, 2, 1, 7, 6, 5, 4]]
        else:
            conn[flip] = conn[flip][:, [0, 2, 1, 5, 4, 3]]
    return nodes, conn


def mesh_revolved_annulus(r_in, r_out, t, nr, nz, nc, sector_deg=None):
    """Full 360-degree annular disk (axis = z) as 20-node hexahedra (C3D20R).

    A transfinite r-z rectangle is revolved by gmsh in four 90-degree structured steps, the
    seam nodes are merged, and the gmsh hex20 nodes are re-ordered to the Abaqus/CalculiX
    C3D20 convention by matching each mid-edge node to its edge. Returns nodes (N,3) and
    connectivity (E,20), 0-based.
    """
    import gmsh

    nrev, ang = (4, np.pi / 2) if sector_deg is None else (1, np.radians(sector_deg))
    assert nc % nrev == 0
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("ann")
    g = gmsh.model.geo
    pts = [g.addPoint(r_in, 0, -t / 2), g.addPoint(r_out, 0, -t / 2),
           g.addPoint(r_out, 0, t / 2), g.addPoint(r_in, 0, t / 2)]
    ln = [g.addLine(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    s = g.addPlaneSurface([g.addCurveLoop(ln)])
    for k, n in ((0, nr), (2, nr), (1, nz), (3, nz)):
        g.mesh.setTransfiniteCurve(ln[k], n + 1)
    g.mesh.setTransfiniteSurface(s)
    g.mesh.setRecombine(2, s)
    cur = [(2, s)]
    for _ in range(nrev):
        out = g.revolve(cur, 0, 0, 0, 0, 0, 1, ang, numElements=[nc // nrev], recombine=True)
        cur = [out[0]]
    g.synchronize()
    gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    etags, enodes = gmsh.model.mesh.getElementsByType(17)  # 20-node hexahedron
    gmsh.finalize()
    xyz = xyz.reshape(-1, 3)
    idx = {int(tg): i for i, tg in enumerate(tags)}
    conn = np.array([idx[int(v)] for v in enodes]).reshape(-1, 20)
    # merge coincident nodes (seam of the last revolve, unused geometry nodes dropped)
    used = np.unique(conn)
    tree = cKDTree(xyz[used])
    tol = 1e-7 * max(r_out, t)
    rep = np.arange(len(used))
    for i, j in sorted(tree.query_pairs(tol)):
        rep[max(i, j)] = min(rep[i], rep[j])
    # compress
    uniq, inv = np.unique(rep, return_inverse=True)
    newid = np.full(xyz.shape[0], -1)
    newid[used] = inv
    nodes = xyz[used][uniq]
    conn = newid[conn]
    # reorder mid-edge nodes to C3D20 convention via geometry
    edges = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4),
             (0, 4), (1, 5), (2, 6), (3, 7)]
    out = np.empty_like(conn)
    for e in range(conn.shape[0]):
        c = conn[e]
        corner = nodes[c[:8]]
        # positive volume check: (p1-p0)x(p3-p0) . (p4-p0) > 0
        v = np.dot(np.cross(corner[1] - corner[0], corner[3] - corner[0]), corner[4] - corner[0])
        if v < 0:
            c = c[[4, 5, 6, 7, 0, 1, 2, 3] + list(range(8, 20))]
            corner = nodes[c[:8]]
        mids = c[8:]
        mp = nodes[mids]
        order = []
        for (i, j) in edges:
            target = 0.5 * (corner[i] + corner[j])
            order.append(mids[np.argmin(np.linalg.norm(mp - target, axis=1))])
        out[e, :8] = c[:8]
        out[e, 8:] = order
        if len(set(order)) != 12:
            raise RuntimeError("mid-node matching failed in element %d" % e)
    return nodes, out


# --------------------------------------------------------------------------- decks
def write_nodes_elems(f, nodes, conn, etype, elset="Eall"):
    f.write("*NODE, NSET=Nall\n")
    for i, p in enumerate(nodes):
        f.write("%d, " % (i + 1) + ", ".join("%.10g" % v for v in p) + "\n")
    f.write("*ELEMENT, TYPE=%s, ELSET=%s\n" % (etype, elset))
    for e, c in enumerate(conn):
        ids = [str(v + 1) for v in c]
        # max 16 entries per line in Abaqus/ccx syntax -> continuation lines
        first = [str(e + 1)] + ids
        lines = [first[k:k + 15] for k in range(0, len(first), 15)]
        f.write(",\n".join(", ".join(l) for l in lines) + "\n")


def write_nset(f, name, ids0):
    f.write("*NSET, NSET=%s\n" % name)
    ids = [str(i + 1) for i in ids0]
    for k in range(0, len(ids), 12):
        f.write(", ".join(ids[k:k + 12]) + ",\n")


def write_material(f, E, nu, rho, name="MAT"):
    f.write("*MATERIAL, NAME=%s\n*ELASTIC\n%.6g, %.6g\n*DENSITY\n%.6g\n" % (name, E, nu, rho))


# --------------------------------------------------------------------------- running
def run_ccx(jobdir: Path, job: str, threads=2, timeout=1800):
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), CCX_NPROC_EQUATION_SOLVER=str(threads))
    t0 = time.time()
    p = subprocess.run(["ccx", "-i", job], cwd=jobdir, env=env, capture_output=True, text=True,
                       timeout=timeout)
    dt = time.time() - t0
    (jobdir / (job + ".log")).write_text(p.stdout + "\n--- stderr ---\n" + p.stderr)
    ok = p.returncode == 0 and "*ERROR" not in p.stdout
    return ok, dt, p.stdout


# --------------------------------------------------------------------------- parsing
def read_frd(path):
    """Minimal ASCII .frd reader. Returns (nodes{id: xyz}, blocks[list of dict]).

    Each block: {'name', 'value' (time or eigenfrequency from the 100CL record), 'mode'
    (from the preceding 1PMODE record, if any), 'comps', 'data' {node: array}}.
    """
    nodes = {}
    blocks = []
    mode = None
    with open(path) as f:
        lines = f.readlines()
    i = 0
    n = len(lines)
    while i < n:
        L = lines[i]
        if L.startswith("    2C"):
            i += 1
            while not lines[i].startswith(" -3"):
                s = lines[i]
                nid = int(s[3:13])
                nodes[nid] = np.array([float(s[13 + 12 * k:25 + 12 * k]) for k in range(3)])
                i += 1
        elif L.startswith("    1PMODE"):
            mode = int(L[6:].split()[-1])
        elif L.startswith("  100C"):
            value = float(L[12:24])
            i += 1
            hdr = lines[i]
            name = hdr[5:13].strip()

            comps = []
            i += 1
            while lines[i].startswith(" -5"):
                comps.append(lines[i][5:13].strip())
                i += 1
            data = {}
            while not lines[i].startswith(" -3"):
                s = lines[i]
                if s.startswith(" -1"):
                    nid = int(s[3:13])
                    nf = (len(s.rstrip()) - 13) // 12
                    vals = [float(s[13 + 12 * k:25 + 12 * k]) for k in range(nf)]
                    data[nid] = vals
                elif s.startswith(" -2"):
                    nf = (len(s.rstrip()) - 13) // 12
                    vals = [float(s[13 + 12 * k:25 + 12 * k]) for k in range(nf)]
                    data[nid].extend(vals)
                i += 1
            blocks.append({"name": name, "value": value, "mode": mode, "comps": comps,
                           "data": {k: np.array(v) for k, v in data.items()}})
        i += 1
    return nodes, blocks


def read_dat_eigen(path):
    """Eigenvalue tables from a ccx .dat file (real *FREQUENCY output).

    Returns list of dicts per table: {'nodal_diameter': int|None, 'freq_hz': array}.
    """
    txt = Path(path).read_text()
    out = []
    for m in re.finditer(r"E I G E N V A L U E   O U T P U T(.*?)(?=\n\s*P A R T I C I|\n\s*E I G E N V A L U E|\Z)",
                         txt, re.S):
        body = m.group(1)
        nd = None
        mnd = re.search(r"NODAL DIAMETER\s*(\d+)", txt[max(0, m.start() - 400):m.start() + 200])
        if mnd:
            nd = int(mnd.group(1))
        freqs = []
        for line in body.splitlines():
            parts = line.split()
            if len(parts) == 5 and parts[0].isdigit():
                try:
                    freqs.append(float(parts[3]))  # MODE, EIGENVALUE, OMEGA(rad/s) re, (cycles/time), im
                except ValueError:
                    pass
        out.append({"nodal_diameter": nd, "freq_hz": np.array(freqs), "raw": body[:3000]})
    return out


# --------------------------------------------------------------------------- figure style
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e3e3e3"
DPI = 120
LW = 2 * 72 / DPI   # 2 px lines at the saved dpi
MS = 8 * 72 / DPI   # 8 px markers


def apply_style():
    import matplotlib as mpl
    from cycler import cycler
    mpl.rcParams.update({
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "text.color": TEXT, "axes.labelcolor": TEXT, "axes.titlecolor": TEXT,
        "xtick.color": TEXT2, "ytick.color": TEXT2, "xtick.labelcolor": TEXT2, "ytick.labelcolor": TEXT2,
        "axes.edgecolor": "#c8c8c8", "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
        "axes.axisbelow": True, "lines.linewidth": LW, "lines.markersize": MS, "font.size": 9,
        "axes.titlesize": 10, "axes.labelsize": 9, "legend.fontsize": 8, "legend.frameon": False,
        "axes.spines.top": False, "axes.spines.right": False, "axes.prop_cycle": cycler(color=COLORS),
        "savefig.dpi": DPI,
    })


def save_deck(src, dst):
    """Keep a gzipped copy of a final ccx deck in the repo (gunzip, then `ccx -i <job>`)."""
    import gzip
    dst = Path(str(dst) + ".gz") if not str(dst).endswith(".gz") else Path(dst)
    with open(src, "rb") as fi, gzip.open(dst, "wb", compresslevel=9) as fo:
        fo.write(fi.read())
