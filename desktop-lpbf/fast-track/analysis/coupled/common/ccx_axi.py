"""Axisymmetric (r, z) CalculiX models built from rectangular blocks: mesh, deck, run, read.

Structured CAX8 meshes (8-node axisymmetric quads) for stacks of rectangles in (r, z), with node merging on shared
edges, element face sets for loads, and readers for the .frd. CalculiX expands CAX elements into a 2-degree wedge,
so reaction forces and heat flows it prints are for 2 degrees: multiply by 180 for the full ring (WEDGE below).

run_ccx and read_frd follow autonomous-cnt-growth simulation/thermal-fea/fea/ccx.py (branch claude/simulation-wave).
"""
from __future__ import annotations

import os
import re
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

WEDGE = 180.0  # CalculiX's CAX results are for a 2-degree segment

# CAX8 corner nodes 1-4 counterclockwise from (rmin, zmin); mid-side nodes 5-8 on faces 1-4.
# Face k joins corners (k, k+1): F1 bottom (z = zmin), F2 right (r = rmax), F3 top (z = zmax), F4 left (r = rmin).


@dataclass
class Block:
    name: str
    material: str
    r0: float
    r1: float
    z0: float
    z1: float
    nr: int
    nz: int
    rgrade: float = 1.0  # ratio last/first cell size along r
    zgrade: float = 1.0


def _spacing(a, b, n, grade):
    if abs(grade - 1.0) < 1e-12:
        return np.linspace(a, b, n + 1)
    q = grade ** (1.0 / max(n - 1, 1))
    w = q ** np.arange(n)
    x = np.concatenate([[0.0], np.cumsum(w)]) / w.sum()
    return a + (b - a) * x


@dataclass
class AxiMesh:
    nodes: dict = field(default_factory=dict)      # id -> (r, z)
    elems: dict = field(default_factory=dict)      # id -> 8 node ids
    elem_block: dict = field(default_factory=dict)  # id -> block name
    blocks: dict = field(default_factory=dict)
    _key: dict = field(default_factory=dict)

    def _node(self, r, z, tol=1e-9):
        k = (round(r / tol), round(z / tol))
        nid = self._key.get(k)
        if nid is None:
            nid = len(self.nodes) + 1
            self.nodes[nid] = (float(r), float(z))
            self._key[k] = nid
        return nid

    def add(self, b: Block):
        self.blocks[b.name] = b
        rs = _spacing(b.r0, b.r1, b.nr, b.rgrade)
        zs = _spacing(b.z0, b.z1, b.nz, b.zgrade)
        for j in range(b.nz):
            for i in range(b.nr):
                ra, rb, za, zb = rs[i], rs[i + 1], zs[j], zs[j + 1]
                rm, zm = 0.5 * (ra + rb), 0.5 * (za + zb)
                c = [self._node(ra, za), self._node(rb, za), self._node(rb, zb), self._node(ra, zb),
                     self._node(rm, za), self._node(rb, zm), self._node(rm, zb), self._node(ra, zm)]
                eid = len(self.elems) + 1
                self.elems[eid] = c
                self.elem_block[eid] = b.name
        return self

    def centroid(self, eid):
        c = np.array([self.nodes[n] for n in self.elems[eid][:4]])
        return c.mean(axis=0)

    def face_center(self, eid, face):
        n = self.elems[eid]
        a, b = self.nodes[n[face - 1]], self.nodes[n[face % 4]]
        return 0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1])

    def face_length(self, eid, face):
        n = self.elems[eid]
        a, b = np.array(self.nodes[n[face - 1]]), np.array(self.nodes[n[face % 4]])
        return float(np.linalg.norm(b - a))

    def boundary_faces(self, pred, blocks=None):
        """Element faces whose midpoint satisfies pred(r, z) and that are not shared with another element."""
        count = {}
        for eid, n in self.elems.items():
            for f in range(1, 5):
                key = frozenset((n[f - 1], n[f % 4]))
                count[key] = count.get(key, 0) + 1
        out = []
        for eid, n in self.elems.items():
            if blocks and self.elem_block[eid] not in blocks:
                continue
            for f in range(1, 5):
                if count[frozenset((n[f - 1], n[f % 4]))] != 1:
                    continue
                r, z = self.face_center(eid, f)
                if pred(r, z):
                    out.append((eid, f))
        return out

    def interface_faces(self, block_a, block_b):
        """Faces of block_a elements that touch block_b elements."""
        owner = {}
        for eid, n in self.elems.items():
            for f in range(1, 5):
                owner.setdefault(frozenset((n[f - 1], n[f % 4])), []).append((eid, f))
        out = []
        for key, lst in owner.items():
            if len(lst) == 2:
                (e1, f1), (e2, f2) = lst
                b1, b2 = self.elem_block[e1], self.elem_block[e2]
                if b1 == block_a and b2 == block_b:
                    out.append((e1, f1))
                elif b2 == block_a and b1 == block_b:
                    out.append((e2, f2))
        return out

    def nodes_where(self, pred):
        return [nid for nid, (r, z) in self.nodes.items() if pred(r, z)]

    def write_mesh(self, fh):
        fh.write("*NODE, NSET=NALL\n")
        for nid, (r, z) in self.nodes.items():
            fh.write(f"{nid}, {r:.9g}, {z:.9g}, 0\n")
        for bname in self.blocks:
            ids = [e for e, b in self.elem_block.items() if b == bname]
            fh.write(f"*ELEMENT, TYPE=CAX8, ELSET=E_{bname}\n")
            for e in ids:
                fh.write(f"{e}, " + ", ".join(str(x) for x in self.elems[e]) + "\n")
        fh.write("*ELSET, ELSET=EALL\n")
        for bname in self.blocks:
            fh.write(f"E_{bname}\n")


def write_set(fh, kind, name, ids, per_line=12):
    fh.write(f"*{kind}SET, {kind}SET={name}\n")  # kind is "N" or "EL"
    ids = list(ids)
    for i in range(0, len(ids), per_line):
        fh.write(", ".join(str(x) for x in ids[i:i + per_line]) + ",\n")


def run_ccx(job: Path, threads: int = 1, timeout: float = 7200.0) -> dict:
    """Run ccx on job.inp in its folder; raise on *ERROR or a non-zero exit."""
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), CCX_NPROC_EQUATION_SOLVER=str(threads),
               CCX_NPROC_RESULTS=str(threads))
    t0 = time.time()
    log = job.with_suffix(".log")
    with open(log, "w") as fh:
        p = subprocess.run(["ccx", "-i", job.stem], cwd=job.parent, stdout=fh, stderr=subprocess.STDOUT,
                           env=env, timeout=timeout)
    txt = log.read_text(errors="replace")
    if p.returncode != 0 or "*ERROR" in txt:
        tail = "\n".join(l for l in txt.splitlines() if "ERROR" in l)[:2000]
        raise RuntimeError(f"ccx failed on {job} (exit {p.returncode}):\n{tail}\n... see {log}")
    return dict(seconds=round(time.time() - t0, 2), log=str(log),
                warnings=sum(1 for l in txt.splitlines() if "*WARNING" in l))


def read_frd(path: Path, fields=("NDTEMP",)):
    """Nodal result blocks from an ASCII .frd: {field: [(step_time, {node: values})]}"""
    out = {f: [] for f in fields}
    cur = None
    t = None
    vals = None
    with open(path, errors="replace") as fh:
        for line in fh:
            if line.startswith("  100C"):
                try:
                    t = float(line[12:24])
                except ValueError:
                    t = None
                cur = None
            elif line.startswith(" -4"):
                name = line.split()[1]
                cur = name if name in fields else None
                if cur:
                    vals = {}
                    out[cur].append((t, vals))
            elif cur and line.startswith(" -1"):
                n = int(line[3:13])
                body = line[13:].rstrip("\n")
                v = [float(body[i:i + 12]) for i in range(0, len(body) - 11, 12)]
                vals[n] = v
            elif line.startswith(" -3"):
                cur = None
    return out
