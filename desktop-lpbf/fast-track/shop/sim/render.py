"""Stills and video for gsim.py (pyvista, offscreen; run under xvfb-run).

The scene is in WCS: the machine table (a slab with three T-slots along X), the fixtures (their STLs; "rotary" ones
turn with A), the in-process stock (re-meshed from a block average of the voxel grid by marching cubes when it has
changed, at most every REMESH_EVERY frames), and the tool: cutting part orange, neck and shank gray, holder and
spindle nose dark gray. One fixed 3/4 camera per setup. Each setup opens with a 2 s title card; every frame has a
caption box with the setup, the line, the current "(OP: ...)" comment, the tool and "Simulation, not footage".
A body that collides flashes red for a second, and the video holds half a second on the collision.

Video time: each setup gets at least 10 s (if --max-seconds allows), the rest is shared by program time, and the
toolpath is sped up to fit (the speed-up is in the caption). Never slower than real time.
"""
from __future__ import annotations

import math
import re

import numpy as np

REMESH_EVERY = 3
TITLE_S = 2.0
MIN_SETUP_S = 10.0
BG = "#f2f4f7"
STOCK = "#c9cdd3"
CUTTER = "#e8892b"
SHANK = "#9a9ea4"
HOLDER = "#4a4e55"
NOSE = "#3a3d42"
TABLE = "#8d939b"
RED = "#e0262b"
BODY_ACTOR = {"cutter": "cutter", "cutter (G00)": "cutter", "neck": "shank", "shank": "shank", "holder": "holder",
              "spindle nose": "nose"}


def _poly(tris):
    import pyvista as pv
    v = tris.reshape(-1, 3)
    n = len(tris)
    faces = np.hstack([np.full((n, 1), 3), np.arange(3 * n).reshape(n, 3)]).ravel()
    return pv.PolyData(v, faces).clean()


def _mat(m3=None, t=None):
    m = np.eye(4)
    if m3 is not None:
        m[:3, :3] = m3
    if t is not None:
        m[:3, 3] = t
    return m


class Renderer:
    def __init__(self, sim, plans, video=False, fps=30, max_seconds=120.0, size=(1280, 720)):
        import pyvista as pv
        import vtk
        self.pv, self.vtk = pv, vtk
        self.sim = sim
        self.fps = int(fps)
        self.size = size
        self.video_on = bool(video)
        self.out = sim.out
        pl = pv.Plotter(off_screen=True, window_size=list(size))
        pl.set_background(BG)
        try:
            pl.enable_anti_aliasing("fxaa")
        except Exception:
            pass
        self.pl = pl
        # video time per setup
        n = len(plans)
        prog = [max(p[3], 1e-3) for p in plans]
        avail = max(max_seconds - TITLE_S * n, 1.0 * n)
        base = min(MIN_SETUP_S, avail / n)
        extra = max(avail - base * n, 0.0)
        tot = sum(prog)
        self.vsec = [min(base + extra * t / tot, max(t, base)) for t in prog]
        self.speed = [max(t / v, 1.0) for t, v in zip(prog, self.vsec)]
        self.writer = None
        self.video_path = None
        self.frames = 0
        if self.video_on:
            import imageio_ffmpeg
            name = re.sub(r"[^A-Za-z0-9._-]+", "_", sim.job.get("piece") or "sim").strip("_")
            self.video_path = self.out / ("%s.mp4" % name)
            self.writer = imageio_ffmpeg.write_frames(
                str(self.video_path), size, fps=self.fps, codec="libx264", quality=None, macro_block_size=8,
                output_params=["-crf", "30", "-preset", "veryfast", "-movflags", "+faststart"])
            self.writer.send(None)
        self.dirty = True
        self.flags = {}
        self.flash_until = {}
        self.freezes = 0
        self.actors = {}
        self.fix_actors = []
        self.stock_actor = None
        self.caption = self._text(14, (14, 12))
        self.title = None
        self.cur = dict(setup="", line=0, n=None, op="", tool="", tip=np.zeros(3), a=0.0)

    # ------------------------------------------------------------------ building blocks
    def _text(self, size, pos, bold=False):
        t = self.vtk.vtkTextActor()
        p = t.GetTextProperty()
        p.SetFontSize(size)
        p.SetColor(0.08, 0.09, 0.11)
        p.SetBackgroundColor(1, 1, 1)
        p.SetBackgroundOpacity(0.82)
        p.SetFrame(True)
        p.SetFrameColor(0.6, 0.62, 0.66)
        p.SetBold(bold)
        p.SetFontFamilyToArial()
        t.SetPosition(*pos)
        self.pl.add_actor(t)
        return t

    def _stock_mesh(self, occ=None):
        g = self.sim.grid
        occ = self.sim.occ if occ is None else occ
        nv = float(np.prod(occ.shape))
        f = max(1, int(math.ceil((nv / 1.2e6) ** (1 / 3))))
        pad = [(0, (-s) % f) for s in occ.shape]
        a = np.pad(occ, pad) if any(p[1] for p in pad) else occ
        s = [d // f for d in a.shape]
        m = a.reshape(s[0], f, s[1], f, s[2], f).sum(axis=(1, 3, 5), dtype=np.uint16).astype(np.float32) / f ** 3
        m = np.pad(m, 1)
        img = self.pv.ImageData(dimensions=m.shape, spacing=(f * g.h,) * 3,
                                origin=tuple(g.lo + f * g.h / 2 - f * g.h))
        img.point_data["v"] = m.ravel(order="F")
        surf = img.contour([0.5], scalars="v")
        self.down = f
        return surf

    def _place_stock(self, occ=None):
        if self.stock_actor is not None:
            self.pl.remove_actor(self.stock_actor, render=False)
            self.stock_actor = None
        surf = self._stock_mesh(occ)
        if surf.n_points:
            self.stock_actor = self.pl.add_mesh(surf, color=STOCK, smooth_shading=True, specular=0.35,
                                                specular_power=20, render=False)
            self.stock_actor.user_matrix = self.orient.matrix()
        self.dirty = False
        self.since_remesh = 0

    def set_tool(self, tool, mv=None):
        pv = self.pv
        for k in ("cutter", "shank", "holder", "nose"):
            if k in self.actors:
                self.pl.remove_actor(self.actors.pop(k), render=False)
        r = np.linspace(0, tool.R, 16)
        z = tool.prof(r)
        pts = [(0.0, 0.0, 0.0)] + [(float(ri), 0.0, float(zi)) for ri, zi in zip(r, z)] + [(tool.R, 0.0, tool.L),
                                                                                            (0.0, 0.0, tool.L)]
        line = pv.lines_from_points(np.array(pts))
        cutter = line.extrude_rotate(resolution=40, capping=False)
        groups = {"shank": [], "holder": [], "nose": []}
        for label, z0, z1, rr in tool.bodies:
            cyl = pv.Cylinder(center=(0, 0, (z0 + z1) / 2), direction=(0, 0, 1), radius=rr, height=z1 - z0,
                              resolution=40, capping=True)
            groups[BODY_ACTOR[label]].append(cyl)
        colors = dict(cutter=CUTTER, shank=SHANK, holder=HOLDER, nose=NOSE)
        meshes = dict(cutter=cutter)
        for k, ms in groups.items():
            if ms:
                m = ms[0]
                for x in ms[1:]:
                    m = m.merge(x)
                meshes[k] = m
        for k, m in meshes.items():
            self.actors[k] = self.pl.add_mesh(m, color=colors[k], smooth_shading=True, specular=0.4, render=False)
        self.colors = colors
        self.cur["tool"] = tool.label()
        if mv is not None:
            self._move_tool(np.asarray(mv["p1"], float))

    def _move_tool(self, tip):
        self.cur["tip"] = np.asarray(tip, float)
        for a in self.actors.values():
            a.SetPosition(*[float(v) for v in tip])

    def set_orient(self, orient, P, rotary):
        self.orient = orient
        if self.stock_actor is not None:
            self.stock_actor.user_matrix = orient.matrix()
        for act, fx in self.fix_actors:
            if fx["frame"] == "rotary":
                act.user_matrix = _mat(self._rx(orient.a))
        self.cur["a"] = orient.a

    @staticmethod
    def _rx(deg):
        t = math.radians(deg)
        c, s = math.cos(t), math.sin(t)
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)

    # ------------------------------------------------------------------ setups
    def begin_setup(self, si, su, sim, fixtures, orient, z_table, tbl, W, total_s):
        pv = self.pv
        self.si = si
        self.su = su
        self.orient = orient
        self.t_setup = total_s
        self.n_frames = int(round(self.vsec[si] * self.fps))
        self.frame_i = 0
        self.freezes = 0
        for act, _ in self.fix_actors:
            self.pl.remove_actor(act, render=False)
        self.fix_actors = []
        if getattr(self, "table_actors", None):
            for a in self.table_actors:
                self.pl.remove_actor(a, render=False)
        self.table_actors = []
        for fx in fixtures:
            act = self.pl.add_mesh(_poly(fx["tris"]), color=fx.get("color") or "#5f6f80", smooth_shading=False,
                                   specular=0.2, render=False)
            if fx["frame"] == "rotary":
                act.user_matrix = _mat(self._rx(orient.a))
            self.fix_actors.append((act, fx))
        if z_table is not None:
            sx, sy = (tbl.get("size") or [1000, 500])[:2]
            cx, cy = (np.asarray(tbl.get("center_xy_machine", [W[0], W[1]]), float) - W[:2])
            th, sd, sw = 70.0, 18.0, 18.0
            ys = [cy - 125.0, cy, cy + 125.0]
            edges = [cy - sy / 2] + [v for y in ys for v in (y - sw / 2, y + sw / 2)] + [cy + sy / 2]
            for k in range(0, len(edges), 2):
                b = pv.Box(bounds=(cx - sx / 2, cx + sx / 2, edges[k], edges[k + 1], z_table - sd, z_table))
                self.table_actors.append(self.pl.add_mesh(b, color=TABLE, render=False))
            b = pv.Box(bounds=(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, z_table - th, z_table - sd))
            self.table_actors.append(self.pl.add_mesh(b, color="#6f757d", render=False))
        self._place_stock()
        # camera: 3/4 view of the stock (for a rotary setup, of its turning envelope)
        ii = np.nonzero(sim.occ.any((1, 2)))[0]
        jj = np.nonzero(sim.occ.any((0, 2)))[0]
        kk = np.nonzero(sim.occ.any((0, 1)))[0]
        g = sim.grid
        lo = np.array([g.c[0][ii[0]], g.c[1][jj[0]], g.c[2][kk[0]]])
        hi = np.array([g.c[0][ii[-1]], g.c[1][jj[-1]], g.c[2][kk[-1]]])
        cs = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        q = orient.to_wcs(cs)
        qlo, qhi = q.min(0), q.max(0)
        if su.get("rotary"):
            r = float(np.max(np.hypot(q[:, 1], q[:, 2])))
            qlo[1:], qhi[1:] = -r, r
        c = (qlo + qhi) / 2
        diag = float(np.linalg.norm(qhi - qlo))
        d = np.array([1.0, -1.35, 0.95])
        d /= np.linalg.norm(d)
        self.pl.camera_position = [tuple(c + 2.7 * diag * d), tuple(c), (0, 0, 1)]
        self.pl.camera.view_angle = 30.0
        self.cur.update(setup=su.get("title", su["name"]), line=0, n=None, op="", a=orient.a)
        self._title_card(su.get("title", su["name"]))

    def _title_card(self, text):
        if not self.video_on:
            return
        hide = [a for a in self.pl.renderer.actors.values()]
        vis = [(a, a.GetVisibility()) for a in hide]
        for a in hide:
            a.SetVisibility(False)
        t = self.vtk.vtkTextActor()
        t.SetInput("%s\n\n%s\nSimulation, not footage" % (text, self.sim.job.get("piece", "")))
        p = t.GetTextProperty()
        p.SetFontSize(34)
        p.SetColor(0.08, 0.09, 0.11)
        p.SetJustificationToCentered()
        p.SetVerticalJustificationToCentered()
        p.SetFontFamilyToArial()
        t.SetPosition(self.size[0] / 2, self.size[1] / 2)
        self.pl.add_actor(t)
        img = self._grab()
        for _ in range(int(TITLE_S * self.fps)):
            self.writer.send(img)
            self.frames += 1
        self.pl.remove_actor(t, render=False)
        for a, v in vis:
            a.SetVisibility(v)

    # ------------------------------------------------------------------ per frame
    def flag(self, gidx, body):
        self.flags.setdefault(gidx, set()).add(BODY_ACTOR.get(body, "cutter"))

    def _grab(self):
        self.pl.render()
        img = np.ascontiguousarray(self.pl.screenshot(return_img=True)[:, :, :3])
        if img.shape[:2] != (self.size[1], self.size[0]):
            raise RuntimeError("rendered %s, expected %s" % (img.shape, self.size))
        return img

    def _caption(self):
        c = self.cur
        line = "line %d%s" % (c["line"], (" (N%d)" % c["n"]) if c["n"] is not None else "") if c["line"] else "-"
        sp = self.speed[self.si]
        self.caption.SetInput("%s\n%s   %s\n%s%s\nSimulation, not footage   (%s)" % (
            c["setup"], line, c["op"] or "", c["tool"], ("   A%.1f" % c["a"]) if self.su.get("rotary") else "",
            "real time" if sp <= 1.001 else "sped up %.0fx" % sp))

    def _frame(self, highlight=()):
        if self.dirty and self.since_remesh >= REMESH_EVERY:
            self._place_stock()
        self.since_remesh += 1
        on = set()
        for k, until in self.flash_until.items():
            if self.frame_i < until and (self.frame_i // 4) % 2 == 0:
                on.add(k)
        on |= set(highlight)
        for k, a in self.actors.items():
            a.prop.color = RED if k in on else self.colors[k]
        self._caption()
        img = self._grab()
        if self.writer is not None:
            self.writer.send(img)
        self.frames += 1
        self.frame_i += 1

    def _t(self, i):
        return i / self.fps * self.speed[self.si]

    def _catch_up(self, t):
        """frames up to program time t with the scene as it stands"""
        if not self.video_on:
            return
        while self.frame_i < self.n_frames and self._t(self.frame_i) < t:
            self._frame()

    def piece(self, a, b, t0, t1, mv, tool):
        self.cur.update(line=mv["line"], n=mv["n"], op=mv["op"])
        fl = self.flags.pop(self._gidx(), None)
        if not self.video_on:
            self._move_tool(b)
            return
        self._catch_up(t0)
        if fl:
            for k in fl:
                self.flash_until[k] = self.frame_i + self.fps
            if self.freezes < 5:
                # hold half a second on the collision, the tool at the end of the piece
                self.freezes += 1
                self._move_tool(b)
                self.dirty = True
                self.since_remesh = REMESH_EVERY
                for k in range(self.fps // 2):
                    self._frame(highlight=fl if (k // 4) % 2 == 0 else ())
                    self.frame_i -= 1      # held frames don't use up the setup's program time
        while self.frame_i < self.n_frames and self._t(self.frame_i) < t1:
            s = (self._t(self.frame_i) - t0) / max(t1 - t0, 1e-12)
            self._move_tool(a + (b - a) * min(max(s, 0.0), 1.0))
            self._frame()
        self._move_tool(b)

    def _gidx(self):
        return self.sim.seg_global - 1

    def a_move(self, mv, orient0, P, rotary):
        """frames during an A index: the stock and rotary fixtures turn"""
        if not self.video_on:
            return
        Orient = type(orient0)
        self.cur.update(line=mv["line"], n=mv["n"], op=mv["op"])
        self._catch_up(mv["t0"])
        while self.frame_i < self.n_frames and self._t(self.frame_i) < mv["t1"]:
            s = (self._t(self.frame_i) - mv["t0"]) / max(mv["t1"] - mv["t0"], 1e-12)
            ang = mv["a0"] + (mv["a1"] - mv["a0"]) * min(max(s, 0.0), 1.0)
            self.set_orient(Orient(P, ang, rotary), P, rotary)
            self._frame()

    def end_setup(self, si, su, sim, snap):
        if self.video_on:
            while self.frame_i < self.n_frames:
                self._frame()
        name = su["name"]
        self._place_stock()
        self._caption()
        self._still(self.out / "stills" / ("%s_end.png" % name))
        if snap:
            occ = np.unpackbits(snap["occ"], count=int(np.prod(snap["shape"]))).reshape(snap["shape"]).astype(bool)
            Orient = type(self.orient)
            P = np.asarray(su["part_to_wcs"], float)
            o = Orient(P, snap["a"], bool(su.get("rotary")))
            keep = self.orient
            self.orient = o
            self._place_stock(occ)
            if snap.get("tool") is not None:
                self.set_tool(snap["tool"])
            self._move_tool(snap["tip"])
            self.cur.update(line=snap["line"], op="%s\nMinimum holder clearance: %.2f mm to %s" % (
                snap["op"] or "", snap["mm"], snap["obstacle"]), a=snap["a"])
            self._caption()
            self._still(self.out / "stills" / ("%s_min_holder_clearance.png" % name))
            self.orient = keep
            self._place_stock()

    def _still(self, path):
        from PIL import Image
        for k, a in self.actors.items():
            a.prop.color = self.colors[k]
        img = self._grab()
        Image.fromarray(img).save(str(path), optimize=True)

    def close(self):
        if self.writer is not None:
            self.writer.close()
        self.pl.close()
        if self.video_path is not None:
            return dict(path=str(self.video_path.relative_to(self.out)), frames=self.frames,
                        seconds=round(self.frames / self.fps, 1), fps=self.fps,
                        setup_seconds=[round(v, 1) for v in self.vsec], speedup=[round(s, 1) for s in self.speed],
                        stock_downsample=getattr(self, "down", 1),
                        mb=round(self.video_path.stat().st_size / 1e6, 2))
        return None
