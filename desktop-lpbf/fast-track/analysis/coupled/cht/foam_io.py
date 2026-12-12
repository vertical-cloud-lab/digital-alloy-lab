"""Minimal ASCII OpenFOAM I/O for the coupling: a patch's face centers and areas from constant/polyMesh, a patch's
values from a written field, and a nonuniform List<scalar> for a boundary condition."""
from __future__ import annotations

import pathlib
import re

import numpy as np


def _strip_header(txt: str) -> str:
    i = txt.find("FoamFile")
    if i >= 0:
        j = txt.find("}", i)
        txt = txt[j + 1:]
    return re.sub(r"//[^\n]*", "", txt)


def read_points(case) -> np.ndarray:
    txt = _strip_header((pathlib.Path(case) / "constant/polyMesh/points").read_text())
    m = re.search(r"(\d+)\s*\(", txt)
    body = txt[m.end():]
    nums = np.array(re.findall(r"[-+0-9.eE]+", body[: body.rfind(")")]), dtype=float)
    return nums.reshape(-1, 3)[: int(m.group(1))]


def read_boundary(case) -> dict:
    txt = _strip_header((pathlib.Path(case) / "constant/polyMesh/boundary").read_text())
    out = {}
    for m in re.finditer(r"(\w+)\s*\{([^}]*)\}", txt):
        d = dict(re.findall(r"(\w+)\s+([^;]+);", m.group(2)))
        if "nFaces" in d:
            out[m.group(1)] = dict(type=d.get("type"), nFaces=int(d["nFaces"]), startFace=int(d["startFace"]))
    return out


def read_faces(case, start: int, n: int):
    """Faces start..start+n-1 as lists of point labels (ASCII faceList)."""
    p = pathlib.Path(case) / "constant/polyMesh/faces"
    faces = []
    with open(p) as fh:
        txt = fh.read()
    txt = _strip_header(txt)
    m = re.search(r"(\d+)\s*\(", txt)
    pos = m.end()
    pat = re.compile(r"\s*(\d+)\(([^)]*)\)")
    k = 0
    while k < start + n:
        mm = pat.match(txt, pos)
        if mm is None:
            raise ValueError("faces parse error")
        if k >= start:
            faces.append([int(x) for x in mm.group(2).split()])
        pos = mm.end()
        k += 1
    return faces


def patch_geometry(case, patch: str):
    """Face centers (N, 3) and area vectors (N, 3) of a patch."""
    b = read_boundary(case)[patch]
    pts = read_points(case)
    faces = read_faces(case, b["startFace"], b["nFaces"])
    C = np.zeros((len(faces), 3))
    S = np.zeros((len(faces), 3))
    for i, f in enumerate(faces):
        v = pts[f]
        c0 = v.mean(axis=0)
        s = np.zeros(3)
        c = np.zeros(3)
        a_tot = 0.0
        for j in range(len(f)):
            a, bb = v[j], v[(j + 1) % len(f)]
            tri = np.cross(a - c0, bb - c0) * 0.5
            at = np.linalg.norm(tri)
            s += tri
            c += at * (a + bb + c0) / 3.0
            a_tot += at
        S[i] = s
        C[i] = c / a_tot if a_tot > 0 else c0
    return C, S


def nonuniform_scalar(values) -> str:
    v = np.asarray(values, dtype=float)
    return "nonuniform List<scalar> %d\n(\n%s\n)" % (len(v), "\n".join(f"{x:.8g}" for x in v))


def read_patch_scalar(field_path, patch: str):
    """A patch's values from an ASCII volScalarField (uniform or nonuniform)."""
    txt = pathlib.Path(field_path).read_text()
    i = txt.find("boundaryField")
    m = re.search(r"\b" + re.escape(patch) + r"\s*\{", txt[i:])
    if not m:
        raise KeyError(patch)
    s = i + m.end()
    depth, j = 1, s
    while depth and j < len(txt):
        if txt[j] == "{":
            depth += 1
        elif txt[j] == "}":
            depth -= 1
        j += 1
    blk = txt[s:j]
    mm = re.search(r"value\s+uniform\s+([-+0-9.eE]+)", blk)
    if mm:
        return float(mm.group(1))
    mm = re.search(r"value\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(", blk)
    if not mm:
        raise ValueError(f"no value in {patch}")
    n = int(mm.group(1))
    body = blk[mm.end():]
    return np.array(re.findall(r"[-+0-9.eE]+", body[: body.find(")")]), dtype=float)[:n]


def read_patch_vector(field_path, patch: str):
    txt = pathlib.Path(field_path).read_text()
    i = txt.find("boundaryField")
    m = re.search(r"\b" + re.escape(patch) + r"\s*\{", txt[i:])
    s = i + m.end()
    depth, j = 1, s
    while depth and j < len(txt):
        if txt[j] == "{":
            depth += 1
        elif txt[j] == "}":
            depth -= 1
        j += 1
    blk = txt[s:j]
    mm = re.search(r"value\s+nonuniform\s+List<vector>\s*(\d+)\s*\(", blk)
    if not mm:
        mm2 = re.search(r"value\s+uniform\s+\(([^)]*)\)", blk)
        return np.array([float(x) for x in mm2.group(1).split()])
    n = int(mm.group(1))
    body = blk[mm.end():]
    vals = re.findall(r"\(([^()]*)\)", body)[:n]
    return np.array([[float(x) for x in v.split()] for v in vals])


def latest_time(case) -> pathlib.Path:
    ts = []
    for d in pathlib.Path(case).iterdir():
        try:
            ts.append((float(d.name), d))
        except ValueError:
            pass
    return max(ts)[1]
