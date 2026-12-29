#!/usr/bin/env python3
"""Render a part's posted programs as 3-D machining, after checking them.

    xvfb-run -a python machining/render.py machining/jobs/MK-22b/job.json --check      # checks only
    xvfb-run -a python machining/render.py machining/jobs/MK-22b/job.json --stills 4   # contact sheet per op
    xvfb-run -a python machining/render.py machining/jobs/MK-22b/job.json              # checks, then every clip

The job file names the part's STEP, the stock, and each op in order: the machine, the program, the setup's
rotation (part to program axes) and the workholding. The material is one voxel grid carried from op to op, so
each op starts from what the last one left. Checks run on the whole job before any frame is drawn and are
written to <job>/out/checks.md and checks.json; each clip lists its op's problems on screen.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gcode  # noqa: E402
import models as MD  # noqa: E402
import sim as SM  # noqa: E402
import tooling as TL  # noqa: E402

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
INTRO_S, HOLD_S = 1.5, 2.5


# ------------------------------------------------------------------------------------------------ the part
def step_mesh(path: Path, tol=0.03):
    """a STEP file as a pyvista mesh (OCP tessellation), cached next to the job's out folder"""
    import pyvista as pv
    cache = Path("/tmp/cnc_render_cache") / (path.stem + f"_{tol}.stl")
    if not cache.exists():
        from OCP.BRepMesh import BRepMesh_IncrementalMesh
        from OCP.StlAPI import StlAPI_Writer
        from OCP.STEPControl import STEPControl_Reader
        cache.parent.mkdir(parents=True, exist_ok=True)
        r = STEPControl_Reader()
        if r.ReadFile(str(path)) != 1:
            raise SystemExit(f"can't read {path}")
        r.TransferRoots()
        s = r.OneShape()
        BRepMesh_IncrementalMesh(s, tol, False, 0.15, True)
        StlAPI_Writer().Write(s, str(cache))
    return pv.read(str(cache)).clean()


def voxelize(mesh, g: SM.Grid) -> np.ndarray:
    """the closed mesh's inside on the grid's voxel centers (VTK scan conversion)"""
    import vtk
    from vtk.util import numpy_support as ns
    img = vtk.vtkImageData()
    img.SetDimensions(*[int(n) for n in g.n])
    img.SetSpacing(g.h, g.h, g.h)
    img.SetOrigin(*(g.o + 0.5 * g.h))
    img.AllocateScalars(vtk.VTK_UNSIGNED_CHAR, 1)
    img.GetPointData().GetScalars().Fill(1)
    st = vtk.vtkPolyDataToImageStencil()
    st.SetInputData(mesh)
    st.SetOutputOrigin(img.GetOrigin())
    st.SetOutputSpacing(img.GetSpacing())
    st.SetOutputWholeExtent(img.GetExtent())
    st.Update()
    cut = vtk.vtkImageStencil()
    cut.SetInputData(img)
    cut.SetStencilConnection(st.GetOutputPort())
    cut.ReverseStencilOff()
    cut.SetBackgroundValue(0)
    cut.Update()
    a = ns.vtk_to_numpy(cut.GetOutput().GetPointData().GetScalars())
    return a.reshape(tuple(int(n) for n in g.n), order="F").astype(bool)


# ------------------------------------------------------------------------------------------------ one op
class Op:
    """one op of the job: its program, tools, holders, fixtures and machine placement"""

    def __init__(self, job_dir: Path, spec: dict, g: SM.Grid):
        self.spec = spec
        self.id = spec["id"]
        self.machine = spec["machine"]
        self.M = MD.MACHINES[self.machine]
        self.R = np.asarray(spec.get("rotation", np.eye(3)), float)
        self.t = np.asarray(spec.get("offset", (0, 0, 0)), float)
        self.view = g.view(self.R, self.t)
        hold = spec.get("hold", {})
        self.hold = hold
        self.meshes, self.boxes = {}, []
        self.z_table = None
        if hold.get("vise"):
            vm, vb, base_z, bed = MD.vise(hold["vise"], hold["clamp"], hold["jaw_top"], tuple(hold["faces"]),
                                          tuple(hold.get("center", (0, 0))))
            self.meshes.update(vm)
            self.boxes += vb
            self.z_table = base_z
            if hold.get("parallels_top") is not None and hold["parallels_top"] > bed + 0.5:
                pm, pb = MD.parallels(hold["clamp"], tuple(hold["faces"]), bed, hold["parallels_top"],
                                      tuple(hold.get("center", (0, 0))), inset=hold.get("parallels_inset", 1.0),
                                      t=hold.get("parallels_t", 4.0))
                self.meshes["parallel"] = pm
                self.boxes += pb
        if self.z_table is None:
            self.z_table = hold.get("table_z", self.view.o[2] - 60.0)
        self.program = None
        self.tools, self.holders, self.secs = {}, {}, {}
        if spec.get("program"):
            ppath = job_dir / spec["program"]
            pre = gcode.parse(ppath)
            tools = TL.tools_from_program(pre, spec.get("tools"))
            hold_choice = spec.get("holders", {})
            for tn, tl in tools.items():
                hd = TL.holder_for(tl, hold_choice.get(f"T{tn}"))
                self.tools[tn], self.holders[tn] = tl, hd
                self.secs[tn] = SM.sections_for(tl, hd)
            # home: the spindle nose at its highest above the table, for the longest tool
            if self.M["kind"] == "mill":
                gmax = max([TL.gauge_length(t, self.holders[n]) for n, t in self.tools.items()] or [100.0])
                self.z_home = self.z_table + self.M["nose_to_table"][1] - gmax
            else:
                self.z_home = 250.0
            self.program = gcode.parse(ppath, rapid_mm_min=self.M["rapid"][0], z_home=self.z_home)
        self.title = spec.get("title", self.id)

    # -- the checks ----------------------------------------------------------------------------------------
    def check(self, S: SM.Sim, near=2.0):
        """run the op on the grid (removing material) and return its findings"""
        f = []
        prog = self.program
        if prog is None:
            return f
        for code, lines in prog.skipped.items():
            f.append(dict(level="warn", kind="not simulated", text=f"{code} not simulated (lines "
                                                                   f"{lines[0]}{'...' if len(lines) > 1 else ''})"))
        events = {}
        clear_min = {}
        removed = 0
        for i, m in enumerate(prog.moves):
            if m.kind == "dwell" or m.tool not in self.secs:
                continue
            r = S.step(self.view, m, self.secs[m.tool], self.boxes, near=near)
            removed += r["removed"]
            for k, n in r["hits"].items():
                e = events.setdefault((m.tool, k), dict(n=0, lines=[], moves=0))
                e["n"] += n
                e["moves"] += 1
                if not e["lines"] or e["lines"][-1] != m.line:
                    e["lines"].append(m.line)
            for name, c in r["clear"].items():
                key = (m.tool, name)
                if key not in clear_min or c < clear_min[key][0]:
                    clear_min[key] = (c, m.line)
        h3 = self.view.h ** 3
        for (tn, k), e in sorted(events.items(), key=lambda kv: kv[0][1]):
            tl = self.tools[tn]
            lvl = "warn" if k.startswith("holder within") else "fail"
            what = {"holder": f"the holder ({self.holders[tn]['name'].split(',')[0]}) meets the part",
                    "shank": "the shank rubs the part above the flutes",
                    "arbor": "the saw's arbor (collar or screw head) meets the part",
                    "rapid into material": "a rapid goes into material",
                    "rapid: holder": "the holder meets the part during a rapid",
                    "rapid: shank": "the shank meets the part during a rapid",
                    "rapid: arbor": "the arbor meets the part during a rapid"}.get(k, k)
            f.append(dict(level=lvl, kind=k, tool=tn, lines=e["lines"],
                          text=f"T{tn} {short_tool(tl)}: {what}, {e['n'] * h3:.0f} mm³ over {e['moves']} moves, "
                               f"line{'s' if len(e['lines']) > 1 else ''} {fmt_lines(e['lines'])}"))
        for (tn, name), (c, ln) in sorted(clear_min.items(), key=lambda kv: kv[1][0]):
            if c <= 0:
                f.append(dict(level="fail", kind="fixture", tool=tn, lines=[ln],
                              text=f"T{tn} {short_tool(self.tools[tn])} meets the {name} (line {ln})"))
            elif c < near:
                f.append(dict(level="warn", kind="fixture", tool=tn, lines=[ln],
                              text=f"T{tn} {short_tool(self.tools[tn])} passes {c:.1f} mm from the {name} "
                                   f"(line {ln})"))
        f += self.reach()
        self.removed_mm3 = removed * h3
        return f

    def reach(self):
        """machine travel and spindle-nose-to-table limits, with the vise at the table's center"""
        f = []
        M = self.M
        if M["kind"] != "mill" or self.program is None:
            return f
        hold_c = np.asarray(self.hold.get("center", (0, 0)), float)
        xs = [p[0] for m in self.program.moves for p in (m.a, m.b) if m.kind == "feed"]
        ys = [p[1] for m in self.program.moves for p in (m.a, m.b) if m.kind == "feed"]
        if not xs:
            return f
        for ax, vals, trav in (("X", xs, M["travel"][0]), ("Y", ys, M["travel"][1])):
            span = max(vals) - min(vals)
            off = max(abs(max(vals) - hold_c[0 if ax == "X" else 1]), abs(min(vals) - hold_c[0 if ax == "X" else 1]))
            if off > trav / 2:
                f.append(dict(level="fail", kind="reach", text=f"{ax} needs ±{off:.0f} mm from the vise's center; "
                                                               f"the {self.machine} travels {trav:.0f} mm"))
        lo, hi = M["nose_to_table"]
        worst = None
        for m in self.program.moves:
            if m.kind != "feed" or m.tool not in self.tools:
                continue
            gl = TL.gauge_length(self.tools[m.tool], self.holders[m.tool])
            d = min(m.a[2], m.b[2]) + gl - self.z_table
            if worst is None or d < worst[0]:
                worst = (d, m.tool, m.line)
        if worst and worst[0] < lo:
            f.append(dict(level="fail", kind="reach", text=f"T{worst[1]} needs the spindle nose {worst[0]:.0f} mm "
                                                           f"above the table (line {worst[2]}); the {self.machine}'s "
                                                           f"minimum is {lo:.0f} mm"))
        top = max(m.b[2] + TL.gauge_length(self.tools[m.tool], self.holders[m.tool]) - self.z_table
                  for m in self.program.moves if m.tool in self.tools and m.b[2] < self.z_home - 1)
        if top > hi:
            f.append(dict(level="fail", kind="reach", text=f"a move needs the spindle nose {top:.0f} mm above the "
                                                           f"table; the {self.machine}'s maximum is {hi:.0f} mm"))
        return f


def short_tool(t: dict) -> str:
    s = t.get("name", "")
    s = s.replace("LIBRARY ", "")
    s = s.split(",")[0]
    import re
    s = re.sub(r"^T\d+\s+", "", s)
    return s[:60].strip().lower()


def fmt_lines(ls):
    if len(ls) <= 3:
        return ", ".join(str(x) for x in ls)
    return f"{ls[0]}-{ls[-1]}"


# ------------------------------------------------------------------------------------------------ the job
class Job:
    def __init__(self, path: Path, res=None):
        self.path = Path(path)
        self.dir = self.path.parent
        self.spec = json.loads(self.path.read_text())
        st = self.spec["stock"]
        self.h = res or self.spec.get("res", 0.25)
        pad = self.spec.get("grid_pad", 0.0)
        lo = np.asarray(st["lo"], float) - pad
        hi = np.asarray(st["hi"], float) + pad
        self.g = SM.Grid(lo, hi, self.h)
        self.g.fill_box(st["lo"], st["hi"])
        self.S = SM.Sim(self.g)
        self.part = step_mesh(self.dir / self.spec["part_step"]) if self.spec.get("part_step") else None
        self.part_mask = voxelize(self.part, self.g) if self.part is not None else None
        self.ops = [Op(self.dir, o, self.g) for o in self.spec["ops"] if not o.get("skip")]
        self.out = self.dir / "out"
        self.out.mkdir(exist_ok=True)

    def check_all(self, write=True):
        """run every op from the stock, record the state before each, and compare the end with the part"""
        self.before = {}
        findings = {}
        for op in self.ops:
            self.before[op.id] = self.g.occ.copy(order="F")
            t0 = time.time()
            findings[op.id] = op.check(self.S)
            print(f"check {op.id}: {len(findings[op.id])} findings, removed {getattr(op, 'removed_mm3', 0) / 1000:.1f}"
                  f" cm³ in {time.time() - t0:.0f} s", flush=True)
        self.final = self.g.occ.copy(order="F")
        left = SM.leftover(self.g, self.part_mask, min_mm=self.spec.get("leftover_min_mm", 0.6)) \
            if self.part_mask is not None else {}
        self.findings, self.left = findings, left
        if write:
            self.write_report()
        return findings, left

    def write_report(self):
        rep = dict(part=self.spec["part"], res_mm=self.h, ops={}, leftover=self.left,
                   part_volume_mm3=round(float(self.part_mask.sum()) * self.h ** 3, 0) if self.part_mask is not None
                   else None, final_volume_mm3=round(float(self.final.sum()) * self.h ** 3, 0))
        md = [f"# {self.spec['part']}: checks before rendering", "",
              f"Generated by `machining/render.py` from `{self.path.name}` (voxels {self.h} mm). "
              f"Levels: **fail** stops the clip being used as a plan; **warn** is worth a look.", ""]
        for op in self.ops:
            fs = self.findings.get(op.id, [])
            rep["ops"][op.id] = dict(title=op.title, machine=op.machine,
                                     program=op.spec.get("program"), findings=fs,
                                     removed_mm3=round(getattr(op, "removed_mm3", 0.0), 0),
                                     cycle_min=round(op.program.total_s / 60.0, 2) if op.program else None)
            md.append(f"## {op.id}: {op.title} ({op.machine})")
            md.append("")
            if op.spec.get("program"):
                md.append(f"Program `{op.spec['program']}`, {op.program.total_s / 60:.2f} min as programmed.")
                md.append("")
            if not fs:
                md.append("No problems found.")
            for x in fs:
                md.append(f"- **{x['level']}**: {x['text']}")
            md.append("")
        md.append("## The finished part against the model")
        md.append("")
        for name, label in (("left", "Material left on the part (thicker than "
                                      f"{self.spec.get('leftover_min_mm', 0.6)} mm)"),
                            ("gouged", "Part material cut away")):
            cl = self.left.get(name, [])
            md.append(f"{label}: {len(cl)} region{'s' if len(cl) != 1 else ''}.")
            md.append("")
            for c in cl[:12]:
                md.append(f"- {c['volume_mm3']} mm³, up to {c['thickness_mm']} mm thick, part frame x "
                          f"{c['lo'][0]} to {c['hi'][0]}, y {c['lo'][1]} to {c['hi'][1]}, z {c['lo'][2]} to "
                          f"{c['hi'][2]}" + (f": {describe(c, self.spec)}" if describe(c, self.spec) else ""))
            md.append("")
        (self.out / "checks.json").write_text(json.dumps(rep, indent=1))
        (self.out / "checks.md").write_text("\n".join(md) + "\n")


def describe(c, spec):
    """the job's own name for a region, when its box falls inside one of the job's named features"""
    for feat in spec.get("features", []):
        lo, hi = feat["lo"], feat["hi"]
        if all(c["lo"][i] >= lo[i] - 0.5 and c["hi"][i] <= hi[i] + 0.5 for i in range(3)):
            return feat["name"]
    return ""


# ------------------------------------------------------------------------------------------------ rendering
def timing(total_s: float):
    tmin = total_s / 60.0
    motion = min(max(6.5 + 2.6 * math.sqrt(max(tmin, 0.0)), 6.5), 24.0)
    lapse = max(total_s / motion, 0.5)
    motion = total_s / lapse
    return motion, lapse


class Renderer:
    def __init__(self, job: Job):
        import pyvista as pv
        self.pv = pv
        self.job = job
        pv.global_theme.allow_empty_mesh = True
        self.pl = pv.Plotter(off_screen=True, window_size=(W, H), lighting="none")
        self.pl.set_background("#eef1f4", top="#c9d1da")
        self.pl.enable_anti_aliasing("ssaa") if False else None
        self.pl.add_light(pv.Light(position=(400, -600, 900), focal_point=(0, 0, 0), intensity=0.85))
        self.pl.add_light(pv.Light(position=(-700, -300, 400), focal_point=(0, 0, 0), intensity=0.35))
        self.pl.add_light(pv.Light(position=(0, 800, 600), focal_point=(0, 0, 0), intensity=0.25))
        self.pl.add_light(pv.Light(light_type="headlight", intensity=0.18))
        self._stock_pipeline()

    def _stock_pipeline(self):
        import vtk
        from vtk.util import numpy_support as ns
        g = self.job.g
        self.img = vtk.vtkImageData()
        self.img.SetDimensions(*[int(n) + 2 for n in g.n])     # a one-voxel empty border closes the surface
        self.img.SetSpacing(g.h, g.h, g.h)
        self.img.SetOrigin(*(g.o - 0.5 * g.h))
        self.buf = np.zeros(tuple(int(n) + 2 for n in g.n), dtype=np.uint8, order="F")
        self.vbuf = ns.numpy_to_vtk(self.buf.ravel(order="F"), deep=False)
        self.img.GetPointData().SetScalars(self.vbuf)
        cast = vtk.vtkImageCast()
        cast.SetInputData(self.img)
        cast.SetOutputScalarTypeToFloat()
        sm = vtk.vtkImageGaussianSmooth()
        sm.SetInputConnection(cast.GetOutputPort())
        sm.SetStandardDeviations(0.85, 0.85, 0.85)
        sm.SetRadiusFactors(2.0, 2.0, 2.0)
        fe = vtk.vtkFlyingEdges3D()
        fe.SetInputConnection(sm.GetOutputPort())
        fe.SetValue(0, 0.5)
        fe.ComputeNormalsOn()
        self.fe = fe

    def stock_mesh(self, occ):
        self.buf[1:-1, 1:-1, 1:-1] = occ
        self.vbuf.Modified()
        self.img.Modified()
        self.fe.Update()
        return self.pv.wrap(self.fe.GetOutput())

    def camera_for(self, op: Op, zoom=1.0):
        v = op.view
        lo = v.o
        hi = v.o + v.n * v.h
        c = (lo + hi) / 2
        size = float(np.linalg.norm(hi - lo))
        cam = op.spec.get("camera", {})
        d = np.asarray(cam.get("dir", (0.9, -1.5, 1.05)), float)
        d /= np.linalg.norm(d)
        dist = cam.get("dist", 2.6 * size + 140.0) / zoom
        focal = c + np.asarray(cam.get("focal_shift", (0, 0, 0.18 * size)), float)
        return [tuple(focal + d * dist), tuple(focal), (0, 0, 1)]

    def scene(self, op: Op):
        """the op's static meshes in the setup frame"""
        pv, pl = self.pv, self.pl
        pl.clear_actors()
        pl.add_light  # keep lights
        M = op.M
        actors = {}
        if M["kind"] == "mill":
            c = np.asarray(op.hold.get("center", (0, 0)), float)
            tb = MD.mill_table(op.machine, op.z_table, center=tuple(c))
            for k, m in tb.items():
                pl.add_mesh(m, color=MD.C[k], smooth_shading=False, specular=0.25, specular_power=20)
            for k, m in MD.mill_enclosure(op.z_table, center=tuple(c), machine=op.machine).items():
                pl.add_mesh(m, color=MD.C[k], smooth_shading=False, ambient=0.15)
        for k, m in op.meshes.items():
            pl.add_mesh(m, color=MD.C.get(k, "#888888"), smooth_shading=False, specular=0.35, specular_power=25)
        T = np.eye(4)
        T[:3, :3] = op.R
        T[:3, 3] = op.t
        self.T_part = T
        st = self.stock_mesh(self.job.g.occ)
        self.stock_actor = pl.add_mesh(st, color=MD.C["stock"], smooth_shading=True, specular=0.55,
                                       specular_power=35, ambient=0.08, diffuse=0.85)
        self.stock_actor.user_matrix = T
        # the program's path for this op: feeds thin cyan, the rest of the op's path faint
        if op.program is not None:
            pts, lines = [], []
            for m in op.program.moves:
                if m.kind != "feed":
                    continue
                k = len(pts)
                pts += [m.a, m.b]
                lines += [2, k, k + 1]
            if pts:
                pd = pv.PolyData(np.asarray(pts, float), lines=np.asarray(lines))
                self.path_actor = pl.add_mesh(pd, color=MD.C["path"], line_width=1.2, opacity=0.35)
        # tools and holders, one actor each, hidden until used
        self.tool_actors = {}
        for tn, tl in op.tools.items():
            tm = MD.tool_mesh(tl)
            hm, zg = MD.holder_mesh(op.holders[tn], tl.get("stickout", 40.0))
            nose, head = MD.spindle_mesh(zg, op.machine)
            a1 = pl.add_mesh(tm, color=MD.C["tool"] if tl.get("shape") != "saw" else MD.C["saw"],
                             smooth_shading=True, specular=0.8, specular_power=40)
            a2 = pl.add_mesh(hm, color=MD.C["holder"], smooth_shading=True, specular=0.6, specular_power=30)
            a3 = pl.add_mesh(nose, color=MD.C["nose"], smooth_shading=True, specular=0.3)
            a4 = pl.add_mesh(head, color=MD.C["head"], smooth_shading=False, specular=0.2)
            for a in (a1, a2, a3, a4):
                a.SetVisibility(False)
            self.tool_actors[tn] = (a1, a2, a3, a4)
        pl.camera_position = self.camera_for(op)
        pl.camera.view_angle = 28.0

    def place_tool(self, tn, p, hit=False):
        for k, acts in self.tool_actors.items():
            for a in acts:
                a.SetVisibility(k == tn)
        if tn not in self.tool_actors:
            return
        M = np.eye(4)
        M[:3, 3] = p
        for i, a in enumerate(self.tool_actors[tn]):
            a.user_matrix = M
        col = MD.C["hit"] if hit else None
        a1, a2 = self.tool_actors[tn][:2]
        a2.prop.color = col or MD.C["holder"]

    def update_stock(self, occ):
        st = self.stock_mesh(occ)
        self.stock_actor.mapper.SetInputData(st)

    def shot(self):
        self.pl.render()
        return self.pl.screenshot(return_img=True)


# ------------------------------------------------------------------------------------------------ the HUD
_FC = {}


def font(size, bold=False, mono=False):
    from PIL import ImageFont
    k = (size, bold, mono)
    if k not in _FC:
        _FC[k] = ImageFont.truetype(MONO if mono else (FONTB if bold else FONT), size)
    return _FC[k]


def hud(img, job: Job, op: Op, move, tnow, total, lapse, findings, flash=None, line_text=""):
    from PIL import Image, ImageDraw
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im, "RGBA")
    ink, dim = (22, 27, 34, 255), (88, 96, 105, 255)
    d.rectangle((0, 0, W, 132), fill=(255, 255, 255, 200))
    title = f"{job.spec['part']}  ·  {op.title}"
    d.text((36, 22), title, font=font(40, True), fill=ink)
    sub = f"{op.M['name']}"
    if move is not None and move.tool in op.tools:
        tl = op.tools[move.tool]
        sub += f"  ·  T{move.tool} {short_tool(tl)}  ·  stick-out {tl.get('stickout', 0):.0f} mm  ·  " \
               f"{op.holders[move.tool]['name'].split(' (')[0]}"
    d.text((36, 80), sub[:150], font=font(26), fill=dim)
    # program line
    d.rectangle((0, H - 118, W, H), fill=(255, 255, 255, 205))
    if move is not None:
        opname = (move.op or "").strip()
        d.text((36, H - 108), f"OP: {opname}"[:120], font=font(26, True), fill=ink)
        d.text((36, H - 66), f"line {move.line:>5}   {line_text}"[:118], font=font(26, mono=True), fill=ink)
    sh = total < 90
    tt = f"{tnow:5.1f} s of {total:.1f} s" if sh else f"{fmt_t(tnow)} of {fmt_t(total)}"
    lap = f"time-lapse ×{lapse:.0f}" if lapse >= 1.5 else (f"×{lapse:.1f}" if lapse >= 1 else f"slow ×{lapse:.1f}")
    right = f"machine time {tt}   {lap}"
    tw = d.textlength(right, font=font(26))
    d.text((W - 36 - tw, H - 108), right, font=font(26), fill=ink)
    note = "machine, vise, holders, tools: approximate (makers' published sizes)"
    tw = d.textlength(note, font=font(20))
    d.text((W - 36 - tw, H - 62), note, font=font(20), fill=dim)
    # findings
    fails = [f for f in findings if f["level"] == "fail"]
    warns = [f for f in findings if f["level"] == "warn"]
    box_w = 760
    x0 = W - box_w - 24
    y = 150
    lines = []
    if not findings:
        lines.append(((30, 120, 60, 255), "checks: no problems found"))
    else:
        lines.append(((22, 27, 34, 255), f"checks: {len(fails)} fail, {len(warns)} warn"))
        for f in (fails + warns)[:6]:
            col = (205, 50, 55, 255) if f["level"] == "fail" else (170, 110, 0, 255)
            lines.append((col, ("✖ " if f["level"] == "fail" else "▲ ") + f["text"]))
    wrapped = []
    for col, s in lines:
        for k, part in enumerate(wrap(d, s, font(22), box_w - 32)):
            wrapped.append((col, ("   " if k else "") + part))
    hgt = 22 + 30 * len(wrapped)
    d.rounded_rectangle((x0, y, x0 + box_w, y + hgt), radius=10, fill=(255, 255, 255, 215))
    yy = y + 12
    for col, s in wrapped[:16]:
        d.text((x0 + 16, yy), s, font=font(22), fill=col)
        yy += 30
    if flash:
        tw = d.textlength(flash, font=font(34, True))
        d.rounded_rectangle((W / 2 - tw / 2 - 20, 150, W / 2 + tw / 2 + 20, 206), radius=10,
                            fill=(229, 72, 77, 230))
        d.text((W / 2 - tw / 2, 158), flash, font=font(34, True), fill=(255, 255, 255, 255))
    return np.asarray(im.convert("RGB"))


def wrap(d, s, f, w):
    words, out, cur = s.split(), [], ""
    for x in words:
        t = (cur + " " + x).strip()
        if d.textlength(t, font=f) <= w or not cur:
            cur = t
        else:
            out.append(cur)
            cur = x
    if cur:
        out.append(cur)
    return out


def fmt_t(s):
    s = max(0, int(round(s)))
    return f"{s // 60}:{s % 60:02d}"


# ------------------------------------------------------------------------------------------------ clips
def render_op(job: Job, rnd: Renderer, op: Op, out_path: Path, stills: int = 0):
    """one clip: the op's moves on a time-lapse, material removed as cut"""
    if op.program is None:
        return None
    g = job.g
    g.occ[...] = job.before[op.id]
    rnd.scene(op)
    moves = [m for m in op.program.moves if m.kind != "dwell" or m.t > 0]
    starts = np.cumsum([0.0] + [m.t for m in moves])
    total = float(starts[-1])
    motion, lapse = timing(total)
    nI, nM, nH = int(INTRO_S * FPS), int(round(motion * FPS)), int(HOLD_S * FPS)
    frames = nI + nM + nH
    fails_by_line = {}
    for f in job.findings.get(op.id, []):
        if f["level"] == "fail" and f.get("lines"):
            for ln in f["lines"]:
                fails_by_line[ln] = f
    want = set(np.linspace(nI, nI + nM - 1, stills).astype(int)) if stills else None
    ff = None
    if not stills:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                               "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_path)], stdin=subprocess.PIPE)
    done = 0
    shots = []
    cur = moves[0] if moves else None
    t0 = time.time()
    last_occ_update = -1
    for fi in range(frames):
        if fi < nI:
            tnow = 0.0
        elif fi < nI + nM:
            tnow = (fi - nI + 1) / nM * total
        else:
            tnow = total
        if want is not None and fi not in want and fi != frames - 1:
            # still mode: advance the material without drawing
            while done < len(moves) and starts[done + 1] <= tnow + 1e-9:
                m = moves[done]
                if m.tool in op.secs:
                    job.S.step(op.view, m, op.secs[m.tool], (), near=0.0)
                done += 1
            continue
        changed = False
        while done < len(moves) and starts[done + 1] <= tnow + 1e-9:
            m = moves[done]
            if m.tool in op.secs and m.kind == "feed":
                r = job.S.step(op.view, m, op.secs[m.tool], (), near=0.0)
                changed |= r["removed"] > 0
            done += 1
        tip = None
        if done < len(moves):
            m = moves[done]
            frac = (tnow - starts[done]) / max(m.t, 1e-9)
            frac = min(max(frac, 0.0), 1.0)
            tip = tuple(m.a[i] + (m.b[i] - m.a[i]) * frac for i in range(3))
            if m.tool in op.secs and m.kind == "feed" and frac > 0:
                part = gcode.Move(m.kind, m.a, tip, 0.0, m.tool, m.op, m.line)
                r = job.S.step(op.view, part, op.secs[m.tool], (), near=0.0)
                changed |= r["removed"] > 0
            cur = m
        elif moves:
            cur = moves[-1]
            tip = cur.b
        if changed or last_occ_update < 0:
            rnd.update_stock(g.occ)
            last_occ_update = fi
        flash = None
        if cur is not None and cur.line in fails_by_line:
            flash = "collision: " + fails_by_line[cur.line].get("kind", "")
        if cur is not None and tip is not None:
            rnd.place_tool(cur.tool, tip, hit=flash is not None)
        img = rnd.shot()
        lt = op.program.lines[cur.line - 1].strip() if cur is not None else ""
        img = hud(img, job, op, cur, tnow, total, lapse, job.findings.get(op.id, []), flash, lt)
        if ff is not None:
            ff.stdin.write(img.tobytes())
        else:
            shots.append(img)
        if fi % 60 == 0:
            print(f"  {op.id} frame {fi}/{frames} ({time.time() - t0:.0f} s)", flush=True)
    if ff is not None:
        ff.stdin.close()
        ff.wait()
    return dict(clip=str(out_path), frames=frames, seconds=frames / FPS, lapse=lapse, total_s=total, shots=shots)


def contact(shots, path: Path, cols=2):
    from PIL import Image
    if not shots:
        return
    w, h = W // 2, H // 2
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols, h * rows), "white")
    for k, s in enumerate(shots):
        sheet.paste(Image.fromarray(s).resize((w, h)), ((k % cols) * w, (k // cols) * h))
    sheet.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job")
    ap.add_argument("--check", action="store_true", help="checks only")
    ap.add_argument("--stills", type=int, default=0, help="a contact sheet of N stills per op, no video")
    ap.add_argument("--ops", nargs="*", help="only these op ids")
    ap.add_argument("--res", type=float, default=None, help="voxel size, mm")
    ap.add_argument("--out", default="/tmp/cnc_render", help="where the clips go (not committed)")
    a = ap.parse_args()
    job = Job(Path(a.job), a.res)
    job.check_all()
    print((job.out / "checks.md").read_text())
    if a.check:
        return
    rnd = Renderer(job)
    outd = Path(a.out) / job.spec["part"]
    outd.mkdir(parents=True, exist_ok=True)
    man = {}
    for op in job.ops:
        if a.ops and op.id not in a.ops:
            continue
        info = render_op(job, rnd, op, outd / f"{job.spec['part']}_{op.id}.mp4", stills=a.stills)
        if info is None:
            continue
        if a.stills:
            contact(info.pop("shots"), job.out / f"stills_{op.id}.png")
        else:
            info.pop("shots", None)
        man[op.id] = info
        print(op.id, {k: v for k, v in info.items() if k != "shots"}, flush=True)
    (outd / "clips.json").write_text(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
