"""Three follow-ups (own geometry; nothing of the repo changed).
1. The cover-slide holder's bore: the drawn Ø92 at (0, -3), the Jan 4 list's redraw Ø94 at (0, -5), and the smallest
   circle that takes the envelope of both plates (K = 1.5) at each tilt and pivot height.
2. The lid's swing once the lens is off as well.
3. The head group raised 3.18 mm with the box against the frame's braces (mesh vertices, KD-tree).
"""
import importlib.util, io, contextlib, json, math, pathlib, sys, time
import numpy as np
HERE = pathlib.Path(__file__).parent

def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    return m

E = load("envelope")
out = {}
print("== 1. cover-slide holder bore (z 125.5 to 157.82): margin = radius - (chief + 1.5 w), worst of the T3 plate outline and the D40 disc")
pts_all = E.FIELDS["T3 plate 112 x 51"] + E.FIELDS["D40 disc"]
pts_blank = E.FIELDS["T3 blanks 104 x 45"] + E.FIELDS["D40 disc"]
rows = []
for D in (5.0, 7.5):
    for H in (394.3, 460.0):
        for td in (0.0, 1.0, 1.5):
            t = math.radians(td)
            res = {}
            for nm, c, r in (("drawn Ø92 at (0,-3)", (0.0, -3.0), 46.0), ("redraw Ø94 at (0,-5)", (0.0, -5.0), 47.0)):
                for fn, pts in (("plate", pts_all), ("blanks", pts_blank)):
                    m = 1e9
                    for z in (125.5, 157.82):
                        w = D / 2 * E.h_air(z) / E.EFL
                        need = max(math.hypot(q[0] - c[0], q[1] - c[1]) for q in (E.chief(B, H, t, z) for B in pts))
                        m = min(m, r - need - E.K * w)
                    res[nm + " / " + fn] = round(m, 1)
            # smallest centered circle on x = 0 that takes the plate outline with 2 mm to spare
            best = None
            for cy in np.arange(-16, 2.01, 0.25):
                need = 0
                for z in (125.5, 157.82):
                    w = D / 2 * E.h_air(z) / E.EFL
                    need = max(need, max(math.hypot(q[0], q[1] - cy) for q in (E.chief(B, H, t, z) for B in pts_all)) + E.K * w)
                if best is None or need < best[1]:
                    best = (float(cy), need)
            res["best center y"] = best[0]; res["smallest dia with 2 mm"] = round(2 * (best[1] + 2), 1)
            rows.append(dict(beam=D, H=H, tilt=td, **res))
            print("beam %.1f H %.1f tilt %.1f: %s" % (D, H, td, res))
out["holder"] = rows

print("\n== 1b. window ring / lid hole: best center (y) of a Ø90 window for the plate outline, and margin there")
for H in (394.3, 460.0):
    for td in (0.0, 1.0, 1.5):
        t = math.radians(td)
        best = None
        for cy in np.arange(-20, 0.01, 0.25):
            m = 1e9
            for z in (165.72, 172.72):
                w = 2.5 * E.h_air(z) / E.EFL
                need = max(math.hypot(q[0], q[1] - cy) for q in (E.chief(B, H, t, z) for B in pts_all))
                m = min(m, 45.0 - need - E.K * w)
            if best is None or m > best[1]:
                best = (float(cy), m)
        print("H %.1f tilt %.1f: best window center y %.2f (drawn -6.5), margin %.1f mm" % (H, td, best[0], best[1]))

L = load("lid_swing")
print("\n== 2. lid swing with the collar, its switch and the lens all off")
OBS3 = {k: v for k, v in L.OBS.items() if "collar" not in k and "switch" not in k and "lens" not in k}
first3 = {}
for a in np.arange(0.0, 120.01, 0.25):
    for ln, P in L.LID.items():
        if ln in first3:
            continue
        Q = L.rot(P, a)
        for on, o in OBS3.items():
            if L.inside(Q, o).any():
                first3[ln] = (float(a), on); break
for ln, (a, on) in sorted(first3.items(), key=lambda kv: kv[1][0])[:6]:
    print("  %6.2f deg  %-42s meets %s" % (a, ln, on))
# bare lid (nothing on it but the window stack), everything else in place
for label, keep in (("bare lid pan + window stack, lens off", ("lid pan", "window ring and flange Ø120 (MK-02a/b)", "flange spigot Ø91 (MK-02b)")),):
    amin = min((first3[k][0], first3[k][1], k) for k in keep if k in first3)
    print("  %s: first contact %.2f deg (%s meets %s)" % (label, amin[0], amin[2], amin[1]))
out["lid_lens_off"] = first3

print("\n== 3. head group raised 3.18 mm against the frame's braces and pivots (mesh vertices, 1 mm deflection)")
t0 = time.time()
try:
    from OCP.TopoDS import TopoDS_Shape, TopoDS
    from OCP.BRepTools import BRepTools
    from OCP.BRep import BRep_Builder, BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_FACE
    from OCP.TopLoc import TopLoc_Location
    from scipy.spatial import cKDTree
    MD = pathlib.Path("/tmp/scripts/model")
    parts = json.load(open(MD / "ft1_parts.json"))

    def verts(i):
        s = TopoDS_Shape(); BRepTools.Read_s(s, str(MD / "ft1" / ("%03d.brep" % i)), BRep_Builder())
        BRepMesh_IncrementalMesh(s, 1.0, False, 0.5, True)
        V = []
        ex = TopExp_Explorer(s, TopAbs_FACE)
        while ex.More():
            loc = TopLoc_Location()
            tri = BRep_Tool.Triangulation_s(TopoDS.Face_s(ex.Current()), loc)
            if tri is not None:
                tr = loc.Transformation()
                n = tri.NbNodes()
                pts = np.array([[(p := tri.Node(k).Transformed(tr)).X(), p.Y(), p.Z()] for k in range(1, n + 1)])
                # densify: triangle centroids and edge midpoints
                T = np.array([[tri.Triangle(k).Value(1), tri.Triangle(k).Value(2), tri.Triangle(k).Value(3)]
                              for k in range(1, tri.NbTriangles() + 1)]) - 1
                a, b, c = pts[T[:, 0]], pts[T[:, 1]], pts[T[:, 2]]
                V += [pts, (a + b + c) / 3, (a + b) / 2, (b + c) / 2, (a + c) / 2]
            ex.Next()
        return np.vstack(V)

    fixed_ids = [11, 12, 13, 14]
    head_ids = list(range(32, 66)) + list(range(83, 90)) + [114, 116]
    fixed = {i: verts(i) for i in fixed_ids}
    res3 = []
    for i in head_ids:
        if time.time() - t0 > 240:
            print("  stopped at part", i, "(time)"); break
        if parts[i]["sub"] not in ("optics", "monitoring", "safety"):
            continue
        Vh = verts(i)
        for j, Vf in fixed.items():
            tr = cKDTree(Vf)
            d0 = tr.query(Vh)[0].min()
            d1 = tr.query(Vh + np.array([0, 0, 3.18]))[0].min()
            if min(d0, d1) < 25:
                res3.append((round(float(d0), 1), round(float(d1), 1), i, parts[i]["name"][:60], j, parts[j]["name"][:40]))
    for r in sorted(res3)[:12]:
        print("  model gap %5.1f mm, raised 3.18: %5.1f mm   [%d] %s  vs  [%d] %s" % r)
    if not res3:
        print("  no head-group part within 25 mm of the braces or their pivots, at either height")
    out["frame_shift"] = res3
except Exception as ex:
    print("  not done:", repr(ex))
print("  (%.0f s)" % (time.time() - t0))
json.dump(out, open(HERE / "extra_checks.json", "w"), indent=1, default=str)
