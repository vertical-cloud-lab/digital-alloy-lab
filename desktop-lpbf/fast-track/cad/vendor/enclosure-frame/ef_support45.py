"""The front knee braces' 80/20 30-2565 measured off 80/20's own model (#363, fidelity wave 2, child 8 of 8).

80/20's product page (https://8020.net/30-2565.html) gives the support's A, B and C (30, 30, 160 mm) and its kit
(11-8516 M8 x 16 SHCS, 13025 slide-in T-nut, 11-6042 washer), but not the counterbores. Its "CAD Files" tab shows
80/20's own SOLIDWORKS model of the part in eDrawings: the page asks its server for the model's id
(POST cadfile/ajax/query, sku=30-2565 -> 724234) and for a preview (POST cadfile/ajax/preview -> an eDrawings .EASM
on 3D ContentCentral). Downloading the native CAD needs a reCAPTCHA, which we don't solve; the preview needs none.
The .EASM is a zip whose "eModel" is a HOOPS Stream File: zlib after a "Z", and in it one shell (points, then faces)
per face of each body. This reads the points only:

  * bodies: faces that share vertices (exactly) belong to one body: the support, the T-nut, the screw and the washer;
  * the counterbores: circles fitted to each curved face of the support in the plane square to the mitre (the screw's
    axis), and the planes parallel to the mitre (the seat);
  * the fit of our model: the distance from each of the support's vertices to our support_45 (as drawn before and
    now), placed in the maker's frame.

The file is 80/20's and is not committed: fetch() puts it in /tmp/ef-vcad and checks its sha256.

    python ef_support45.py            # -> ../../out/ef-support45.json
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import pathlib
import re
import struct
import sys
import urllib.parse
import urllib.request
import zipfile
import zlib
from collections import defaultdict

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))

PAGE = "https://8020.net/30-2565.html"
QUERY = "https://8020.net/cadfile/ajax/query"
PREVIEW = "https://8020.net/cadfile/ajax/preview"
MODEL_ID = 724234                     # cadfile/ajax/query for sku 30-2565, 2026-12-11
EASM_SHA256 = "fb2d4514ea9db0286f61eedf6c038fe61613e5c83a114f95f360a82b2030a752"   # 97,691 bytes, 2026-12-11
DEST = pathlib.Path(os.environ.get("EF_VCAD", "/tmp/ef-vcad"))
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def _post(url, fields):
    """multipart POST like the page's own $.ajax (FormData)"""
    bnd = "----ef" + hashlib.md5(url.encode()).hexdigest()[:16]
    body = b"".join(f"--{bnd}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode() for k, v in
                    fields.items()) + f"--{bnd}--\r\n".encode()
    req = urllib.request.Request(url, data=body, headers={
        "User-Agent": UA, "X-Requested-With": "XMLHttpRequest", "Referer": PAGE,
        "Content-Type": f"multipart/form-data; boundary={bnd}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def fetch():
    """80/20's eDrawings preview of the 30-2565 into DEST (once), its sha256 checked. Returns the path."""
    DEST.mkdir(parents=True, exist_ok=True)
    p = DEST / "8020-30-2565.EASM"
    if not p.exists():
        q = _post(QUERY, {"sku": "30-2565"})
        mid = q.get("model_id", MODEL_ID)
        u = _post(PREVIEW, {"model_id": mid})["url"]
        src = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)["URL"][0]
        req = urllib.request.Request(src, headers={"User-Agent": UA, "Referer": "https://edrawings.solidworks.com/"})
        with urllib.request.urlopen(req, timeout=60) as r:
            p.write_bytes(r.read())
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != EASM_SHA256:
        print(f"warning: {p.name} sha256 {h} differs from the one read on 2026-12-11 ({EASM_SHA256})")
    return p


def bodies(easm):
    """the model's faces (one HSF shell each: 'eid=' + id, 0, 'S', 0x0e, int32, byte, int32 n, n x 3 float32, metres),
    grouped into bodies by shared vertices; each body a list of (n, 3) arrays in mm"""
    raw = zipfile.ZipFile(easm).read("eModel")
    i = raw.find(b"Z")
    hsf = zlib.decompressobj().decompress(raw[i + 1:])
    shells = []
    for m in re.finditer(rb"eid=(\d+)\x00\x00S\x0e", hsf):
        p = m.end()
        n = struct.unpack("<i", hsf[p + 5:p + 9])[0]
        if not 0 < n < 100000 or p + 9 + 12 * n > len(hsf):
            continue
        pts = np.frombuffer(hsf[p + 9:p + 9 + 12 * n], "<f4").reshape(n, 3).astype(float)
        if np.all(np.isfinite(pts)) and np.abs(pts).max() < 1.0:
            shells.append(pts * 1000.0)
    owner = defaultdict(set)
    for k, P in enumerate(shells):
        for q in np.round(P * 1000).astype(np.int64):
            owner[tuple(q)].add(k)
    parent = list(range(len(shells)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for ids in owner.values():
        ids = list(ids)
        for j in ids[1:]:
            ra, rb = find(ids[0]), find(j)
            if ra != rb:
                parent[ra] = rb
    groups = defaultdict(list)
    for k in range(len(shells)):
        groups[find(k)].append(shells[k])
    return sorted(groups.values(), key=lambda g: -sum(len(P) for P in g))


def _circle(Q):
    A = np.c_[2 * Q, np.ones(len(Q))]
    sol, *_ = np.linalg.lstsq(A, (Q ** 2).sum(1), rcond=None)
    c = sol[:2]
    r = math.sqrt(max(sol[2] + c @ c, 0.0))
    return c, r, float(np.abs(np.linalg.norm(Q - c, axis=1) - r).max())


# each end: the mitre's normal (out of the support), a point on its long (outer) edge, and the mitre face's center
ENDS = ((1, np.array([0, 1, 1]) / math.sqrt(2), np.array([0, -15.0, 0]), np.array([0, 0, -15.0])),
        (2, np.array([0, 1, -1]) / math.sqrt(2), np.array([0, -15.0, -160.0]), np.array([0, 0, -145.0])))


def on_counterbore(P, tol=0.2):
    """the vertices on a counterbore's wall, its seat or its hole's wall: by their place round the screw's axis (square to
    the mitre, through the mitre face's center)"""
    m = np.zeros(len(P), bool)
    for _, n, _, fc in ENDS:
        a = (fc - P) @ n                                    # depth below the mitre face
        rho = np.linalg.norm((P - fc) - np.outer((P - fc) @ n, n), axis=1)
        m |= (a > -0.05) & (((np.abs(rho - 19.05 / 2) < tol) & (a > 6.3)) | ((np.abs(rho - 8.33 / 2) < tol) & (a < 6.4))
                             | ((np.abs(a - 6.35) < 0.05) & (rho > 8.33 / 2 - tol) & (rho < 19.05 / 2 + tol)))
    return m


def counterbores(faces):
    """at each end: the mitre face, the seat (planes parallel to it), the through hole and the counterbore (circles in
    the plane square to it). The support's frame: x across, y = -15 its long (outer) edge, z along, from 0 to -160."""
    res = []
    for end, n, p0, fc in ENDS:
        t = np.cross(n, [1.0, 0, 0])
        d0 = n @ p0
        near = [P for P in faces if (np.abs(P @ n - d0) < 40).all() and (abs(P[:, 2].mean() - p0[2]) < 60)]
        seat, cyl = [], []
        for P in near:
            c = P.mean(0)
            _, s, vt = np.linalg.svd(P - c)
            planar = s[2] / math.sqrt(len(P)) < 1e-3
            if planar and abs(abs(vt[2] @ n) - 1) < 1e-3:
                seat.append(float(np.mean(P @ n - d0)))
            elif not planar and len(P) > 100:
                cc, r, e = _circle(np.c_[P[:, 0], P @ t])
                cyl.append(dict(r=r, err=e, c=cc, depth=(float((P @ n - d0).min()), float((P @ n - d0).max())),
                                npts=len(P)))
        seats = sorted({round(s, 3) for s in seat if s < -0.1})
        cyl.sort(key=lambda d: d["r"])
        res.append(dict(end=end, seat_below_mitre=-seats[0] if seats else None,
                        hole_d=2 * cyl[0]["r"] if cyl else None, hole_fit=cyl[0]["err"] if cyl else None,
                        cb_d=2 * cyl[-1]["r"] if cyl else None, cb_fit=cyl[-1]["err"] if cyl else None,
                        cb_npts=cyl[-1]["npts"] if cyl else None,
                        axis_off=[round(float(v), 3) for v in (cyl[-1]["c"] - [0, t @ fc])] if cyl else None,
                        cb_runs_out_at=-cyl[-1]["depth"][0] if cyl else None))
    return res


def ours(sup):
    """our support_45 in the maker's frame: centreline from (0, 0, -15) to (0, 0, -145), the mitres' normals out of
    the members, the slots in the members' faces, the profile's 'up' across (x)"""
    import ef_tslot as EFT
    s2 = math.sqrt(0.5)
    old = dict(EFT.SUP45)
    out = {}
    for tag, vals in (("before", dict(seat=8.0, cb=17.0, hole=8.5)), ("now", {})):
        EFT.SUP45.update(old)
        EFT.SUP45.update(vals)
        s, scr, was, nut = EFT.support_45((0, 0, -15.0), (0, -s2, -s2), (0, s2, -s2), (0, 0, -145.0), (0, -s2, s2),
                                          (0, s2, s2), (1, 0, 0), series=(30, 30))
        out[tag] = s
    EFT.SUP45.update(old)
    return out


def distances(solid, P):
    """each maker vertex's distance to our solid's surface (mm): OCC's exact point-to-shape distance"""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    from OCP.gp import gp_Pnt
    d = np.empty(len(P))
    for k, q in enumerate(P):
        v = BRepBuilderAPI_MakeVertex(gp_Pnt(*map(float, q))).Vertex()
        ext = BRepExtrema_DistShapeShape(v, solid.wrapped)
        d[k] = ext.Value()
    return d


def main():
    p = fetch()
    bs = bodies(p)
    sup, nut, screw, washer = bs[:4]
    P = np.vstack(sup)
    ext = lambda g: [round(float(v), 2) for v in np.ptp(np.vstack(g), axis=0)]   # noqa: E731
    cb = counterbores(sup)
    rep = dict(source=dict(page=PAGE, model_id=MODEL_ID, easm_sha256=EASM_SHA256, faces=len(sup), vertices=len(P)),
               bodies=dict(support=ext(sup), tnut_13025=ext(nut), screw_11_8516=ext(screw), washer_11_6042=ext(washer)),
               counterbores=cb)
    sols = ours(sup)
    for tag, s in sols.items():
        d = distances(s, P)
        cbm = on_counterbore(P)                    # the vertices on the counterbores, their seats and the holes
        rep[f"fit_{tag}"] = dict(all=dict(median=round(float(np.median(d)), 3), p95=round(float(np.percentile(d, 95)), 3),
                                          max=round(float(d.max()), 3)),
                                 counterbores=dict(n=int(cbm.sum()), median=round(float(np.median(d[cbm])), 3),
                                                   p95=round(float(np.percentile(d[cbm], 95)), 3),
                                                   max=round(float(d[cbm].max()), 3)),
                                 rest=dict(n=int((~cbm).sum()), median=round(float(np.median(d[~cbm])), 3),
                                           p95=round(float(np.percentile(d[~cbm], 95)), 3),
                                           max=round(float(d[~cbm].max()), 3)))
    out = HERE.parents[1] / "out"
    out.mkdir(exist_ok=True)
    (out / "ef-support45.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
