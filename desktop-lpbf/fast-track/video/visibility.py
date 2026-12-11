"""What the camera actually sees of the part going in: ID-buffer measurements for assembly animations (#363).

Every mesh is drawn in its own flat color (no lighting, anti-aliasing, smoothing, blending or edges) from the video's
camera at a small size, offscreen, and read back as a label image (-1 = background) and, when asked, a depth image.
From those, for the rules of `.github/skills/assembly-animation/SKILL.md`:

- `visibility` / `visible_fraction`: part i's visible pixels in the full scene over its pixels drawn alone in an
  unbounded frame, so a part cut by the frame's edge loses what is off screen as well as what is hidden;
- `occluders`: the parts that cover part i, each with the share of i's pixels it covers (draw them at 10-30 % opacity
  or as ghosted outlines, then measure again with `see_through=` those parts);
- `feature_visible_fraction`: the same for a mating feature, given as a sub-mesh or as points on part i (points are
  projected and tested against the depth buffer);
- `score_cameras`: a visibility score per candidate camera (the active part, its mates and their features, less a
  penalty for a big move from the last camera) and the best one; `around` makes candidates;
- `smooth_path`: eased in-between cameras (slerp of the view direction, lerp of distance, focal point and view angle);
- `section` / `cut_plane`: cut meshes by a plane, for a step that happens inside something;
- `id_buffer` (or `IDBuffer.render`) for the label and depth images themselves, and `hinge` for the 4 x 4 matrix of a
  door or lid turned about its hinge.

Cameras are `engine.Cam` (pos, focal, angle, up: the vertical view angle in degrees, as render.py sets it) or anything
with those attributes, a dict (pos/focal/angle/up or position/focal_point/view_angle/view_up), or a tuple
(pos, focal, up, angle). Meshes are `pyvista.PolyData` or the engine's (V, F) arrays; `xforms` places each one without
copying it: None, a translation (the engine's off + stage) or a 4 x 4 matrix (a door turned about its hinge). Indices
are positions in the `meshes` list. The default size, 320 x 240, is the engine's 1440 x 1080 picture at 2/9 scale:
keep the final picture's aspect, since the frame's edges are part of what counts as visible. The clipping range is
render.py's (20 to 12,000 mm).

Only numpy and pyvista (with its vtk). One offscreen plotter is reused across calls (actors are cached per mesh
object, so pass the same mesh objects each time); each call runs `pl.render()` before reading the image, because
PyVista 0.49's `screenshot()` reads the front buffer without rendering again (a frozen picture otherwise).
`frames_for` sizes a smooth camera move to the camera check's speed limit.

    xvfb-run -a /tmp/venv/bin/python desktop-lpbf/fast-track/video/visibility.py      # the self-test

Self-test (toy scene: a 200 x 10 x 150 mm plate, a 60 mm box 35 mm behind it; 320 x 240; 2026-12-11, shared 4-vCPU
runner under xvfb, PyVista 0.49.2, VTK 9.6.2):
    box behind the plate, from the front (A): visible 0.000 (0 of 1024 px); occluders [(0, 1.0)] (0 = the plate)
    plate see-through 1.000; box lifted 160 mm (a translation) 1.000; plate swung 90 deg on a hinge at its edge (a
      4 x 4 matrix) 1.000; plate's +x half cut away (section) 0.500
    from behind (B) 1.000; from the side (C) 0.412; half below the frame's edge: in frame 0.561 (its top face shows too)
    points on the box's front face: 0.00 from A, 1.00 from E; on its back face, from E: 0.00 (the box's own far side);
      the front face as a sub-mesh: 0.000 from A, 1.000 from E; the front-face points seen edge-on from just behind
      it (G): 0.40 by depth alone, 0.00 with their normals (1.00 from E with them)
    score_cameras (active = box, mates = [plate], the front-face points, prev = A): A 0.300, B 0.615, C 0.416 (none
      of the three ok: the points are hidden), E 0.866: best E
    smooth_path(A, B, 7): turn 0, 9, 34, 67, 101, 125, 134 deg; distance 850, 854, 863, 876, 889, 899, 902 mm;
      frames_for(A, B) 409 (13.6 s at 30 fps)
    timings: window 0.41 s; one ID render 0.9 ms; visible_fraction 1.8 ms; occluders 3.4 ms; feature points 2.3 ms,
      sub-mesh 7.6 ms; score_cameras, 4 candidates 15 ms; 76 renders, 0.5 s in all
At the video's scale (a scratch scene of 500 meshes, 2.66 M triangles): the first render, uploading them, 0.76 s; a
full-scene ID render 169 ms; visible_fraction 155 ms; occluders 304 ms; score_cameras with 16 candidates and three
parts 2.5 s. The full-scene render dominates, so score_cameras draws it once per candidate for every part measured.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

SIZE = (320, 240)                  # (width, height): the engine's 1440 x 1080 picture at 2/9 scale
CLIP = (20.0, 12000.0)             # render.py's clipping range, mm
WIDE = 3.0                         # the unbounded frame: tan(view angle / 2) times this, same pixels
MAX_ACTORS = 4096                  # cached actors and their points: beyond either, the least recently drawn go
MAX_POINTS = 30_000_000


# ------------------------------------------------------------------------------------------------ cameras
@dataclass
class Cam:
    """The engine's camera (engine.Cam has the same fields): position, focal point, vertical view angle (deg), up."""
    pos: tuple
    focal: tuple
    angle: float = 30.0
    up: tuple = (0.0, 0.0, 1.0)
    name: str = ""


def as_cam(c):
    """A Cam from an engine.Cam (or anything with pos, focal, angle, up), a dict, or (pos, focal, up, angle)."""
    if isinstance(c, Cam):
        return c
    if isinstance(c, dict):
        g = lambda *ks, d=None: next((c[k] for k in ks if k in c), d)  # noqa: E731
        return Cam(tuple(map(float, g("pos", "position"))), tuple(map(float, g("focal", "focal_point"))),
                   float(g("angle", "view_angle", d=30.0)), tuple(map(float, g("up", "view_up", d=(0.0, 0.0, 1.0)))),
                   str(g("name", d="")))
    if hasattr(c, "pos") and hasattr(c, "focal"):
        return Cam(tuple(map(float, c.pos)), tuple(map(float, c.focal)), float(getattr(c, "angle", 30.0)),
                   tuple(map(float, getattr(c, "up", (0.0, 0.0, 1.0)))), str(getattr(c, "name", "")))
    pos, focal, up, angle = c
    return Cam(tuple(map(float, pos)), tuple(map(float, focal)), float(angle), tuple(map(float, up)))


def _like(template, cam):
    """cam in template's type when it takes the engine's fields (engine.Cam), else a Cam."""
    if isinstance(template, Cam) or not (hasattr(template, "pos") and hasattr(template, "focal")):
        return cam
    try:
        return type(template)(pos=cam.pos, focal=cam.focal, angle=cam.angle, up=cam.up, name=cam.name)
    except TypeError:
        return cam


def _unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


# ------------------------------------------------------------------------------------------------ meshes
def to_polydata(V, F):
    """The engine's (V, F) triangle arrays as a PolyData."""
    import pyvista as pv
    F = np.asarray(F, np.int64).reshape(-1, 3)
    return pv.PolyData(np.asarray(V, float), np.c_[np.full(len(F), 3), F].ravel())


def hinge(point, axis, degrees):
    """4 x 4 matrix turning a part by `degrees` about the axis through `point` along `axis` (right-hand rule): a door
    or lid swung about its real hinge, for xforms (and for drawing it)."""
    k = _unit(axis)
    th = math.radians(degrees)
    K = np.array([[0.0, -k[2], k[1]], [k[2], 0.0, -k[0]], [-k[1], k[0], 0.0]])
    R = np.eye(3) * math.cos(th) + math.sin(th) * K + (1 - math.cos(th)) * np.outer(k, k)
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = np.asarray(point, float) - R @ np.asarray(point, float)
    return M


def _xform_matrix(X):
    if X is None:
        return None
    X = np.asarray(X, float)
    if X.shape == (3,):
        M = np.eye(4)
        M[:3, 3] = X
        return M
    return X.reshape(4, 4)


def _apply(X, P):
    """Points P (n, 3) moved by an xform (None, translation or 4 x 4)."""
    P = np.asarray(P, float).reshape(-1, 3)
    M = _xform_matrix(X)
    if M is None:
        return P
    return P @ M[:3, :3].T + M[:3, 3]


def _code(k):
    c = k + 1                                       # 0 is the background
    return (c & 255) / 255.0, ((c >> 8) & 255) / 255.0, ((c >> 16) & 255) / 255.0


# ------------------------------------------------------------------------------------------------ the ID buffer
class IDBuffer:
    """One offscreen plotter, reused: render(meshes, camera, show) -> label image (h, w) int32, -1 = background."""

    def __init__(self, size=SIZE, clip=CLIP):
        self.size, self.clip = tuple(int(s) for s in size), clip
        self.pl = None
        self.cache = {}                             # key -> [refs, actor, polydata, last call, points]
        self.on = []                                # actors drawn by the last call
        self.renders = 0
        self.tick = 0

    def _plotter(self, size):
        import pyvista as pv
        size = tuple(int(s) for s in size)
        if self.pl is None:
            pv.OFF_SCREEN = True
            pl = pv.Plotter(off_screen=True, window_size=list(size), lighting=None)
            pl.set_background((0.0, 0.0, 0.0))
            pl.disable_anti_aliasing()              # also sets the window's multisamples to 0 (the theme has MSAA 8)
            pl.render_window.SetMultiSamples(0)
            pl.render_window.SetLineSmoothing(False)
            pl.render_window.SetPolygonSmoothing(False)
            pl.render_window.SetPointSmoothing(False)
            pl.screenshot(return_img=True)          # the first image: until then pl.render() draws nothing
            self.pl, self.size = pl, size
        elif size != self.size:
            self.pl.window_size = list(size)
            self.size = size
        return self.pl

    def _actor(self, m):
        from vtkmodules.vtkRenderingCore import vtkActor, vtkDataSetMapper, vtkPolyDataMapper
        if isinstance(m, tuple):
            key, refs = ("vf", id(m[0]), id(m[1])), m
        else:
            key, refs = ("m", id(m)), m
        hit = self.cache.get(key)
        if hit is not None:
            hit[3] = self.tick
            return hit[1]
        pd = to_polydata(*m) if isinstance(m, tuple) else m
        mapper = vtkPolyDataMapper() if pd.IsA("vtkPolyData") else vtkDataSetMapper()
        mapper.SetInputData(pd)
        mapper.ScalarVisibilityOff()                # a flat color, whatever arrays the mesh carries
        act = vtkActor()
        act.SetMapper(mapper)
        p = act.GetProperty()
        p.LightingOff()
        p.SetInterpolationToFlat()
        p.SetAmbient(0.0)
        p.SetDiffuse(1.0)
        p.SetSpecular(0.0)
        p.SetOpacity(1.0)
        p.EdgeVisibilityOff()
        act.SetVisibility(False)
        self.pl.renderer.AddActor(act)
        self.cache[key] = [refs, act, pd, self.tick, int(pd.GetNumberOfPoints())]
        return act

    def _evict(self):
        """Least recently drawn first, never one drawn by this call: a mesh morphed every frame (a line being laid)
        is a new array each time, so the cache is held to MAX_ACTORS actors and MAX_POINTS points."""
        pts = sum(e[4] for e in self.cache.values())
        if len(self.cache) <= MAX_ACTORS and pts <= MAX_POINTS:
            return
        for key, e in sorted(self.cache.items(), key=lambda kv: kv[1][3]):
            if e[3] >= self.tick or (len(self.cache) <= MAX_ACTORS and pts <= MAX_POINTS):
                break
            self.pl.renderer.RemoveActor(e[1])
            pts -= e[4]
            del self.cache[key]

    def reset_cache(self):
        for e in self.cache.values():
            self.pl.renderer.RemoveActor(e[1])
        self.cache.clear()
        self.on = []

    def _place(self, act, X):
        from vtkmodules.vtkCommonMath import vtkMatrix4x4
        act.SetOrigin(0.0, 0.0, 0.0)
        act.SetScale(1.0, 1.0, 1.0)
        act.SetOrientation(0.0, 0.0, 0.0)
        M = _xform_matrix(X)
        if M is None:
            act.SetPosition(0.0, 0.0, 0.0)
            act.SetUserMatrix(None)
        elif np.allclose(M[:3, :3], np.eye(3)):
            act.SetUserMatrix(None)
            act.SetPosition(*map(float, M[:3, 3]))
        else:
            act.SetPosition(0.0, 0.0, 0.0)
            vm = vtkMatrix4x4()
            for r in range(4):
                for c in range(4):
                    vm.SetElement(r, c, float(M[r, c]))
            act.SetUserMatrix(vm)

    def _camera(self, cam, wide=1.0):
        c = self.pl.camera
        c.position = cam.pos
        c.focal_point = cam.focal
        c.up = cam.up
        ang = cam.angle if wide == 1.0 else math.degrees(2 * math.atan(wide * math.tan(math.radians(cam.angle) / 2)))
        c.view_angle = ang
        c.clipping_range = tuple(map(float, self.clip))   # last: setting the position resets it

    def render(self, meshes, camera, show=None, xforms=None, depth=False, size=None, wide=1.0):
        """Labels (h, w) int32 of meshes[k] for k in show (default: all), -1 = background; with depth=True also the
        depth image (h, w): distance along the view axis, inf where nothing is drawn."""
        pl = self._plotter(size or self.size)
        cam = as_cam(camera)
        self.tick += 1
        for act in self.on:
            act.SetVisibility(False)
        self.on = []
        idx = range(len(meshes)) if show is None else show
        for k in idx:
            act = self._actor(meshes[k])
            act.GetProperty().SetColor(*_code(k))
            self._place(act, None if xforms is None else xforms[k])
            act.SetVisibility(True)
            self.on.append(act)
        self._evict()
        self._camera(cam, wide)
        pl.render()                                 # screenshot() alone does not render again on a reused plotter
        self.renders += 1
        img = np.asarray(pl.screenshot(return_img=True))[:, :, :3].astype(np.int64)
        lab = (img[:, :, 0] + (img[:, :, 1] << 8) + (img[:, :, 2] << 16) - 1).astype(np.int32)
        lab[lab >= len(meshes)] = -1                # cannot happen with exact colors; a guard against blending
        if not depth:
            return lab
        return lab, self._depth()

    def _depth(self):
        from vtkmodules.vtkRenderingCore import vtkWindowToImageFilter
        from vtkmodules.util.numpy_support import vtk_to_numpy
        f = vtkWindowToImageFilter()
        f.SetInput(self.pl.render_window)
        f.ReadFrontBufferOff()
        f.SetInputBufferTypeToZBuffer()
        f.Update()
        out = f.GetOutput()
        w, h, _ = out.GetDimensions()
        zb = vtk_to_numpy(out.GetPointData().GetScalars()).reshape(h, w)[::-1].astype(float)
        n, fa = self.pl.camera.clipping_range
        d = 2 * n * fa / ((fa + n) - (2 * zb - 1) * (fa - n))
        d[zb >= 1.0 - 1e-7] = np.inf
        return d

    def project(self, P, camera, size=None):
        """Pixel column, row (from the top) and depth along the view axis of points P (n, 3), as render() draws them."""
        w, h = size or self.size
        cam = as_cam(camera)
        self._plotter((w, h))
        self._camera(cam)
        M = self.pl.camera.GetCompositeProjectionTransformMatrix(w / h, -1, 1)
        A = np.array([[M.GetElement(r, c) for c in range(4)] for r in range(4)])
        P = np.asarray(P, float).reshape(-1, 3)
        q = np.c_[P, np.ones(len(P))] @ A.T
        ww = np.where(np.abs(q[:, 3]) > 1e-12, q[:, 3], 1e-12)
        x, y = q[:, 0] / ww, q[:, 1] / ww
        col = np.floor((x + 1) / 2 * w).astype(int)
        row = h - 1 - np.floor((y + 1) / 2 * h).astype(int)
        p0 = np.asarray(cam.pos, float)
        z = (P - p0) @ _unit(np.asarray(cam.focal, float) - p0)
        return col, row, z

    def close(self):
        if self.pl is not None:
            self.pl.close()
        self.pl, self.cache, self.on = None, {}, []


_BUF = []


def buffer(size=SIZE):
    """The shared IDBuffer (one plotter per process), resized to `size` when asked."""
    if not _BUF:
        _BUF.append(IDBuffer(size))
    return _BUF[0]


def id_buffer(meshes, camera, size=SIZE, show=None, xforms=None, depth=False):
    """Label image (h, w) of the meshes (or of meshes[k] for k in show) from camera; -1 = background."""
    return buffer(size).render(meshes, camera, show=show, xforms=xforms, depth=depth, size=size)


def _scene(n, see_through, keep=()):
    """Indices drawn in the full scene: all but the see-through parts (the measured ones are always drawn)."""
    st = set(see_through) - set(keep)
    return [k for k in range(n) if k not in st]


def _border(mask):
    return bool(mask[0].any() or mask[-1].any() or mask[:, 0].any() or mask[:, -1].any())


def _in_frame(B, meshes, i, cam, size, xforms, mask):
    """Share of part i's projected area inside the frame: 1 unless it touches the frame's edge; then measured in a
    frame WIDE times bigger (same camera, same pixels)."""
    if mask.any() and not _border(mask):
        return 1.0
    lab = B.render(meshes, cam, show=[i], xforms=xforms, size=size, wide=WIDE)
    m = lab == i
    tot = int(m.sum())
    if tot == 0:
        return 0.0
    w, h = size
    cw, ch = w / (2 * WIDE), h / (2 * WIDE)
    c0, c1 = int(round(w / 2 - cw)), int(round(w / 2 + cw))
    r0, r1 = int(round(h / 2 - ch)), int(round(h / 2 + ch))
    return float(m[r0:r1, c0:c1].sum()) / tot


# ------------------------------------------------------------------------------------------------ measurements
def visibility(meshes, i, camera, size=SIZE, see_through=(), xforms=None):
    """Part i's visibility from camera: dict(fraction = unoccluded x in_frame, unoccluded = visible / alone pixels,
    in_frame = share of its projected area inside the frame, visible_px, alone_px). Parts in see_through (drawn at
    10-30 % opacity, or outlines) do not hide anything."""
    B = buffer(size)
    full = B.render(meshes, camera, show=_scene(len(meshes), see_through, [i]), xforms=xforms, size=size)
    return _part(B, meshes, i, camera, size, xforms, full)


def _part(B, meshes, i, cam, size, xforms, full):
    """visibility() of part i, given the full scene's labels (one full render serves every part measured)."""
    alone = B.render(meshes, cam, show=[i], xforms=xforms, size=size) == i
    vis, tot = int((full == i).sum()), int(alone.sum())
    unocc = vis / tot if tot else 0.0
    inf = _in_frame(B, meshes, i, cam, size, xforms, alone)
    return dict(fraction=unocc * inf, unoccluded=unocc, in_frame=inf, visible_px=vis, alone_px=tot)


def visible_fraction(meshes, i, camera, size=SIZE, see_through=(), xforms=None):
    """Part i's visible pixels in the full scene over its pixels drawn alone (in an unbounded frame)."""
    return visibility(meshes, i, camera, size, see_through, xforms)["fraction"]


def occluders(meshes, i, camera, size=SIZE, see_through=(), xforms=None, layers=4, min_share=0.002):
    """[(j, share)], biggest first: the parts that cover part i, each with the share of i's pixels it covers (in
    front of i, whatever else is in front of it). Found front layer first: what covers i, then what covers it once
    those are see-through, up to `layers` deep; each share is then measured with only i and j drawn."""
    B = buffer(size)
    alone = B.render(meshes, camera, show=[i], xforms=xforms, size=size) == i
    tot = int(alone.sum())
    if tot == 0:
        return []
    found, st = [], set(see_through) - {i}
    for _ in range(layers):
        lab = B.render(meshes, camera, show=_scene(len(meshes), st), xforms=xforms, size=size)
        new = [int(j) for j in np.unique(lab[alone]) if j != i and j >= 0 and j not in st]
        if not new:
            break
        found += new
        st |= set(new)
    out = []
    for j in found:
        share = float((B.render(meshes, camera, show=[i, j], xforms=xforms, size=size)[alone] == j).sum()) / tot
        if share >= min_share:
            out.append((j, share))
    return sorted(out, key=lambda x: -x[1])


def _is_points(f):
    if isinstance(f, tuple) or hasattr(f, "IsA"):                          # (V, F) or a mesh
        return False
    a = np.asarray(f, float)
    return a.ndim == 2 and a.shape[1] == 3 or a.shape == (3,)


def feature_visible_fraction(meshes, i, feature, camera, size=SIZE, see_through=(), xforms=None, tol=1.0, slack=0,
                             normals=None, min_angle=10.0, detail=False):
    """Visible fraction of a mating feature on part i: a sub-mesh (PolyData or (V, F)) lying on i's surface, or points
    (n, 3) on it, in part i's own frame (moved by xforms[i] with the part).

    Sub-mesh: its pixels drawn alone whose depth is within tol of the scene's depth there (anything nearer hides it,
    part i's own far side included), times its share inside the frame. Points: projected and tested against the
    scene's depth buffer: visible if in the frame and nothing at their pixel is nearer than tol (mm, plus two pixels'
    footprint at that depth), or, with slack > 0, if a pixel within `slack` shows their own surface (depth within
    tol). A face seen edge-on or from behind sits within a pixel of the silhouette, where the depth test can't tell:
    pass `normals` (outward, one per point) to count only points whose surface faces the camera by at least
    `min_angle` degrees. detail=True returns a dict (and, for points, which ones)."""
    B = buffer(size)
    _, D = B.render(meshes, camera, show=_scene(len(meshes), see_through, [i]), xforms=xforms, depth=True, size=size)
    r = _feature(B, meshes, i, feature, camera, size, xforms, D, tol, slack, normals, min_angle)
    return r if detail else r["fraction"]


def _feature(B, meshes, i, feature, camera, size, xforms, D, tol=1.0, slack=0, normals=None, min_angle=10.0):
    """feature_visible_fraction()'s dict, given the full scene's depth image D."""
    cam = as_cam(camera)
    X = None if xforms is None else xforms[i]
    w, h = size
    pix = 2 * math.tan(math.radians(cam.angle) / 2) / h          # a pixel's footprint per mm of depth
    if _is_points(feature):
        P = _apply(X, feature)
        col, row, z = B.project(P, cam, size)
        tz = tol + 2 * pix * z
        ok = (z > B.clip[0]) & (col >= 0) & (col < w) & (row >= 0) & (row < h)
        rc, cc = np.clip(row, 0, h - 1), np.clip(col, 0, w - 1)
        seen = D[rc, cc] >= z - tz
        if slack > 0:                                                 # a neighbor showing the point's own surface
            Dp = np.pad(D, slack, constant_values=np.inf)
            for dy in range(2 * slack + 1):
                for dx in range(2 * slack + 1):
                    seen |= np.abs(Dp[rc + dy, cc + dx] - z) <= tz
        ok &= seen
        if normals is not None:
            M = _xform_matrix(X)
            N = np.asarray(normals, float).reshape(-1, 3) @ (np.eye(3) if M is None else M[:3, :3]).T
            to_cam = np.asarray(cam.pos, float) - P
            cosang = (N * to_cam).sum(1) / np.maximum(np.linalg.norm(N, axis=1) * np.linalg.norm(to_cam, axis=1), 1e-12)
            ok &= cosang >= math.sin(math.radians(min_angle))
        return dict(fraction=float(ok.mean()) if len(P) else 0.0, visible=ok, n=len(P))
    lab, Df = B.render([feature], cam, xforms=[X], depth=True, size=size)
    mask = lab == 0
    tot = int(mask.sum())
    inf = _in_frame(B, [feature], 0, cam, size, [X], mask)
    if tot == 0:
        return dict(fraction=0.0, unoccluded=0.0, in_frame=inf, visible_px=0, alone_px=0)
    vis = mask & (Df <= D + tol + 2 * pix * Df)
    unocc = float(vis.sum()) / tot
    return dict(fraction=unocc * inf, unoccluded=unocc, in_frame=inf, visible_px=int(vis.sum()), alone_px=tot)


# ------------------------------------------------------------------------------------------------ choosing cameras
def cam_move(a, b):
    """How far a camera moves: view-direction angle / 180 deg + focal shift / distance + |log of distance ratio|."""
    a, b = as_cam(a), as_cam(b)
    pa, fa, pb, fb = (np.asarray(x, float) for x in (a.pos, a.focal, b.pos, b.focal))
    da, db = np.linalg.norm(pa - fa), np.linalg.norm(pb - fb)
    ang = math.acos(float(np.clip(_unit(pa - fa) @ _unit(pb - fb), -1, 1)))
    return ang / math.pi + float(np.linalg.norm(fb - fa)) / max(da, 1e-9) + abs(math.log(max(db, 1e-9) / max(da, 1e-9)))


def score_cameras(meshes, active, mates, candidates, size=SIZE, prev=None, features=(), see_through=(), xforms=None,
                  w_active=0.5, w_mates=0.3, w_features=0.2, move_weight=0.15, need_active=0.70, need_features=0.90):
    """Score each candidate camera for a step: w_active x the active part's visible fraction + w_mates x its mates'
    mean + w_features x the mating features' mean (features: [(part index, sub-mesh or points[, normals])]), less
    move_weight x cam_move(prev, camera). Weights of an empty group go to the active part. Returns (best index, rows):
    a row per candidate with its numbers and ok = the active part >= need_active and every feature >= need_features;
    the best is the highest score among the ok rows, or among all if none is ok. One full-scene render per candidate
    serves every part and feature measured."""
    B = buffer(size)
    show = _scene(len(meshes), see_through, [active, *mates, *(f[0] for f in features)])
    rows = []
    for c in candidates:
        if features:
            full, D = B.render(meshes, c, show=show, xforms=xforms, depth=True, size=size)
        else:
            full, D = B.render(meshes, c, show=show, xforms=xforms, size=size), None
        va = _part(B, meshes, active, c, size, xforms, full)["fraction"]
        vm = {j: _part(B, meshes, j, c, size, xforms, full)["fraction"] for j in mates}
        vf = [_feature(B, meshes, f[0], f[1], c, size, xforms, D, normals=f[2] if len(f) > 2 else None)["fraction"]
              for f in features]
        wa, wm, wf = w_active, (w_mates if vm else 0.0), (w_features if vf else 0.0)
        wa += (w_mates - wm) + (w_features - wf)
        s = wa * va + wm * (np.mean(list(vm.values())) if vm else 0.0) + wf * (np.mean(vf) if vf else 0.0)
        mv = cam_move(prev, c) if prev is not None else 0.0
        rows.append(dict(cam=c, score=float(s - move_weight * mv), active=va, mates=vm, features=vf, move=mv,
                         ok=bool(va >= need_active and all(x >= need_features for x in vf))))
    pool = [k for k, r in enumerate(rows) if r["ok"]] or list(range(len(rows)))
    best = max(pool, key=lambda k: rows[k]["score"]) if pool else None
    return best, rows


def around(center, dist, azimuths=range(0, 360, 45), elevations=(15, 35, 55), angle=30.0, up=(0.0, 0.0, 1.0)):
    """Candidate cameras on a sphere round `center` (+Z up): azimuth from +X toward +Y, elevation above the XY
    plane, degrees."""
    c = np.asarray(center, float)
    out = []
    for el in elevations:
        for az in azimuths:
            a, e = math.radians(az), math.radians(el)
            d = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
            out.append(Cam(tuple(c + dist * d), tuple(c), float(angle), tuple(up), f"az{az:g} el{el:g}"))
    return out


def _slerp(a, b, s, axis_hint=(0.0, 0.0, 1.0)):
    a, b = _unit(a), _unit(b)
    d = float(np.clip(a @ b, -1.0, 1.0))
    if d > 1 - 1e-9:
        return a
    if d < -1 + 1e-9:                               # opposite: turn about the hint (the up vector), or any normal
        ax = np.asarray(axis_hint, float)
        ax = _unit(ax - (ax @ a) * a)
        if np.linalg.norm(ax) < 1e-9:
            ax = _unit(np.cross(a, [1.0, 0.0, 0.0] if abs(a[0]) < 0.9 else [0.0, 1.0, 0.0]))
        th = math.pi * s
        return _unit(a * math.cos(th) + np.cross(ax, a) * math.sin(th))
    th = math.acos(d)
    return _unit((math.sin((1 - s) * th) * a + math.sin(s * th) * b) / math.sin(th))


def ease(s):
    """engine.lerp_cam's ease-in-out: 0.5 - 0.5 cos(pi s)."""
    return 0.5 - 0.5 * math.cos(math.pi * min(max(s, 0.0), 1.0))


def smooth_path(cam_a, cam_b, n):
    """n cameras from cam_a to cam_b (both included), eased in and out: the view direction (focal point to camera)
    slerped, distance, focal point and view angle lerped, the up vector slerped and kept square to the view. Returned
    in cam_a's type when it is an engine.Cam."""
    a, b = as_cam(cam_a), as_cam(cam_b)
    pa, fa, pb, fb = (np.asarray(x, float) for x in (a.pos, a.focal, b.pos, b.focal))
    da, db = np.linalg.norm(pa - fa), np.linalg.norm(pb - fb)
    out = []
    for k in range(n):
        s = ease(k / (n - 1)) if n > 1 else 1.0
        u = _slerp(pa - fa, pb - fb, s, a.up)
        f = fa + (fb - fa) * s
        p = f + u * (da + (db - da) * s)
        up = _slerp(a.up, b.up, s)
        up = up - (up @ u) * u
        up = _unit(up) if np.linalg.norm(up) > 1e-6 else _unit(np.asarray(a.up, float))
        c = Cam(tuple(map(float, p)), tuple(map(float, f)), float(a.angle + (b.angle - a.angle) * s),
                tuple(map(float, up)), a.name if s < 0.5 else b.name)
        out.append(_like(cam_a, c))
    return out


def frames_for(cam_a, cam_b, fps=30, max_speed=1.0 / 7, aspect=4 / 3):
    """Frames for an eased move from cam_a to cam_b whose peak on-screen speed (pi/2 x the mean, for the cosine ease)
    stays under max_speed frame widths a second (the camera check's p95 limit, 1/7). The motion is counted in frame
    widths at the focal distance and added up: the focal point's shift (a pan), the orbit's turn (radians) times half
    the frame (what sits at the frame's edge moves that far) and half the log of the distance ratio (a zoom). Check
    the result with the camera check (video_qa.py) on the rendered video."""
    a, b = as_cam(cam_a), as_cam(cam_b)
    pa, fa, pb, fb = (np.asarray(x, float) for x in (a.pos, a.focal, b.pos, b.focal))
    da, db = np.linalg.norm(pa - fa), np.linalg.norm(pb - fb)
    th = math.tan(math.radians(a.angle) / 2)
    shift = np.linalg.norm(fb - fa) / max(2 * th * aspect * da, 1e-9)
    turn = math.acos(float(np.clip(_unit(pa - fa) @ _unit(pb - fb), -1, 1))) / 2
    zoom = abs(math.log(max(db, 1e-9) / max(da, 1e-9))) / 2
    sec = (math.pi / 2) * (shift + turn + zoom) / max_speed
    return max(2, int(math.ceil(sec * fps)) + 1)


# ------------------------------------------------------------------------------------------------ section cuts
def cut_plane(camera, through, axis_aligned=True):
    """(normal, origin) of a section plane through `through` whose normal points toward the camera, snapped to the
    nearest axis by default: section() then removes the near half, so the step inside shows."""
    cam = as_cam(camera)
    n = _unit(np.asarray(cam.pos, float) - np.asarray(through, float))
    if axis_aligned:
        k = int(np.argmax(np.abs(n)))
        n = np.eye(3)[k] * math.copysign(1.0, n[k])
    return tuple(map(float, n + 0.0)), tuple(map(float, through))


def section(meshes, normal, origin, which=None, cap=False):
    """Meshes cut by the plane (normal, origin): the side the normal points into is removed. Only meshes[k] for k in
    which (default: all) are cut; the list keeps its order, so indices still match (a mesh cut away entirely is an
    empty PolyData). cap=True closes the cut of a closed (manifold) surface; open ones are cut without a cap."""
    import pyvista as pv
    n = tuple(map(float, normal))
    o = tuple(map(float, origin))
    sel = set(range(len(meshes))) if which is None else set(which)
    out = []
    for k, m in enumerate(meshes):
        if k not in sel:
            out.append(m)
            continue
        pd = to_polydata(*m) if isinstance(m, tuple) else pv.wrap(m)
        if cap:
            cl = pd.clean()
            if cl.is_manifold and cl.n_cells:
                out.append(cl.clip_closed_surface(normal=tuple(-x for x in n), origin=o))
                continue
        out.append(pd.clip(normal=n, origin=o, invert=True))
    return out


# ------------------------------------------------------------------------------------------------ self-test
def _selftest():
    import time
    import pyvista as pv
    t_all = time.time()
    plate = pv.Box(bounds=(-100, 100, -5, 5, 0, 150)).triangulate()
    box = pv.Box(bounds=(-30, 30, 40, 100, 30, 90)).triangulate()
    meshes = [plate, box]
    A = Cam((0.0, -800.0, 60.0), (0.0, 50.0, 60.0), 30.0)           # front: the plate hides the box
    Bc = Cam((600.0, 700.0, 300.0), (0.0, 70.0, 60.0), 30.0)        # behind and above: the box in full view
    C = Cam((900.0, -600.0, 60.0), (0.0, 70.0, 60.0), 30.0)         # from the side: the plate's edge cuts the box
    E = Cam((500.0, -100.0, 60.0), (0.0, 70.0, 60.0), 30.0)         # sees the box's front face past the plate's edge
    Fr = Cam((0.0, 900.0, 274.4), (0.0, 70.0, 274.4), 30.0)         # from behind, level: the frame's bottom edge
    #                                                                   cuts the box's back face at z 60, its middle
    res = {}
    t = time.time()
    buffer().render(meshes, A)                                      # the first render opens the window
    res["open"] = time.time() - t
    t = time.time()
    for _ in range(20):
        lab = id_buffer(meshes, A)
    res["render_ms"] = (time.time() - t) / 20 * 1e3
    u = set(np.unique(lab).tolist())
    assert u <= {-1, 0, 1}, f"stray labels {u}"                    # exact colors: no blending at the edges
    assert 1 not in u and 0 in u and -1 in u
    assert (id_buffer(meshes, Bc) == 1).any() and not (id_buffer(meshes, A) == 1).any()   # each call draws anew

    vA = visibility(meshes, 1, A)
    t = time.time()
    for _ in range(5):
        vf = visible_fraction(meshes, 1, A)
    res["vf_ms"] = (time.time() - t) / 5 * 1e3
    t = time.time()
    oc = occluders(meshes, 1, A)
    res["occ_ms"] = (time.time() - t) * 1e3
    vB, vC = visibility(meshes, 1, Bc), visibility(meshes, 1, C)
    vFr = visibility(meshes, 1, Fr)
    vS = visible_fraction(meshes, 1, A, see_through=[0])
    assert vA["fraction"] < 0.02 and oc and oc[0][0] == 0 and oc[0][1] > 0.98, (vA, oc)
    assert vB["fraction"] > 0.98 and vS > 0.98 and 0.05 < vC["fraction"] < 0.95, (vB, vS, vC)
    assert 0.3 < vFr["in_frame"] < 0.7, vFr

    gx, gz = np.meshgrid(np.linspace(-25, 25, 5), np.linspace(35, 85, 5))
    front = np.c_[gx.ravel(), np.full(gx.size, 40.0), gz.ravel()]          # points on the box's front face (y 40)
    back = front + [0.0, 60.0, 0.0]                                          # and on its back face (y 100)
    t = time.time()
    fpA = feature_visible_fraction(meshes, 1, front, A)
    res["feat_pts_ms"] = (time.time() - t) * 1e3
    fpE = feature_visible_fraction(meshes, 1, front, E)
    fbE = feature_visible_fraction(meshes, 1, back, E)
    face = pv.Plane(center=(0, 40, 60), direction=(0, -1, 0), i_size=60, j_size=60, i_resolution=4,
                    j_resolution=4).triangulate()
    t = time.time()
    fmA = feature_visible_fraction(meshes, 1, face, A)
    res["feat_mesh_ms"] = (time.time() - t) * 1e3
    fmE = feature_visible_fraction(meshes, 1, face, E)
    assert fpA == 0.0 and fpE > 0.95 and fbE == 0.0 and fmA < 0.02 and fmE > 0.95, (fpA, fpE, fbE, fmA, fmE)
    G = Cam((900.0, 70.0, 60.0), (0.0, 70.0, 60.0), 30.0)          # the front face edge-on, from just behind it
    out = np.tile([0.0, -1.0, 0.0], (len(front), 1))                # the front face's outward normal
    fpG = feature_visible_fraction(meshes, 1, front, G)
    fpGn = feature_visible_fraction(meshes, 1, front, G, normals=out)
    fpEn = feature_visible_fraction(meshes, 1, front, E, normals=out)
    assert fpGn == 0.0 and fpEn > 0.95, (fpG, fpGn, fpEn)

    moved = visible_fraction(meshes, 1, A, xforms=[None, (0.0, 0.0, 160.0)])   # lift the box clear of the plate
    door = hinge((100.0, 0.0, 0.0), (0.0, 0.0, 1.0), 90.0)                     # swing the plate open like a door
    swung = visible_fraction(meshes, 1, A, xforms=[door, None])
    assert swung > 0.95 and np.allclose(_apply(door, [[-100.0, 0.0, 0.0]]), [[100.0, -200.0, 0.0]]), swung
    cut = section(meshes, (1.0, 0.0, 0.0), (0.0, 0.0, 0.0), which=[0])        # cut the plate's +x half away
    capped = section(meshes, (1.0, 0.0, 0.0), (0.0, 0.0, 0.0), which=[0], cap=True)
    vcut = visible_fraction(cut, 1, A)
    assert cut[0].bounds[1] < 0.01 and capped[0].bounds[1] < 0.01 and cut[1] is box, (cut[0].bounds, capped[0].bounds)
    assert capped[0].n_cells > cut[0].n_cells                                 # the cap's triangles
    assert moved > 0.95 and 0.4 < vcut < 0.6, (moved, vcut)
    assert tuple(buffer().pl.camera.clipping_range) == CLIP
    nrm, org = cut_plane(A, (0.0, 70.0, 60.0))
    assert nrm == (0.0, -1.0, 0.0), nrm

    t = time.time()
    best, rows = score_cameras(meshes, 1, [0], [A, Bc, C, E], prev=A, features=[(1, front)])
    res["score4_ms"] = (time.time() - t) * 1e3
    assert best in (1, 3), rows
    path = smooth_path(A, Bc, 7)
    nfr = frames_for(A, Bc)
    assert np.allclose(path[0].pos, A.pos) and np.allclose(path[-1].pos, Bc.pos)
    turn = [math.degrees(math.acos(np.clip(_unit(np.subtract(p.pos, p.focal)) @ _unit(np.subtract(A.pos, A.focal)),
                                           -1, 1))) for p in path]
    dist = [float(np.linalg.norm(np.subtract(p.pos, p.focal))) for p in path]
    assert all(b >= a - 1e-9 for a, b in zip(turn, turn[1:]))
    res["renders"] = buffer().renders
    res["total"] = time.time() - t_all
    lines = [
        f"box behind the plate, from the front (A): visible {vA['fraction']:.3f} ({vA['visible_px']} of "
        f"{vA['alone_px']} px); occluders {[(j, round(s, 3)) for j, s in oc]} (0 = the plate)",
        f"plate see-through: {vS:.3f}; box lifted 160 mm (xforms): {moved:.3f}; plate swung 90 deg on a hinge at its "
        f"edge: {swung:.3f}; plate's +x half cut away (section): {vcut:.3f}",
        f"from behind (B) {vB['fraction']:.3f}; from the side (C) {vC['fraction']:.3f} (unoccluded "
        f"{vC['unoccluded']:.3f}); half below the frame's edge: in frame {vFr['in_frame']:.3f}, visible "
        f"{vFr['fraction']:.3f}",
        f"front-face points: {fpA:.2f} from A, {fpE:.2f} from E; back-face points from E {fbE:.2f} (the box's own "
        f"far side); front face as a sub-mesh: {fmA:.3f} from A, {fmE:.3f} from E; front-face points edge-on from just "
        f"behind (G): {fpG:.2f}, with normals {fpGn:.2f} (from E with normals {fpEn:.2f})",
        "score_cameras (active = box, mates = [plate], the front-face points, prev = A): "
        + ", ".join(f"{n} {r['score']:.3f}{'' if r['ok'] else ' (not ok)'}" for n, r in zip("ABCE", rows))
        + f"; best {'ABCE'[best]}",
        f"smooth_path(A, B, 7): turn {', '.join(f'{x:.0f}' for x in turn)} deg; distance "
        f"{', '.join(f'{x:.0f}' for x in dist)} mm; frames_for(A, B) {nfr} ({nfr / 30:.1f} s at 30 fps)",
        f"timings: window {res['open']:.2f} s; one 320 x 240 ID render {res['render_ms']:.1f} ms; visible_fraction "
        f"{res['vf_ms']:.1f} ms; occluders {res['occ_ms']:.1f} ms; feature points {res['feat_pts_ms']:.1f} ms, "
        f"sub-mesh {res['feat_mesh_ms']:.1f} ms; score_cameras, 4 candidates {res['score4_ms']:.0f} ms; "
        f"{res['renders']} renders, {res['total']:.1f} s in all",
    ]
    for ln in lines:
        print(ln)
    print("self-test passed")
    buffer().close()


if __name__ == "__main__":
    _selftest()
