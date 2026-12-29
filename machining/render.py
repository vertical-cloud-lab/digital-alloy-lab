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

    def step_move(self, S: SM.Sim, m, remove=True):
        """advance the material by one move (the renderer's path; no fixture checks). True if it removed any"""
        if m.tool not in self.secs or m.kind == "dwell":
            return False
        r = S.step(self.view, m, self.secs[m.tool], (), near=0.0, remove=remove)
        return r["removed"] > 0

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
                    "arbor": "the saw's arbor meets the part",
                    "collar": "the saw's arbor collar meets the part",
                    "screw head": "the arbor's screw head under the blade meets the part",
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


class LatheOp(Op):
    """an ST-25Y op: the grid's Z is the spindle axis and the program's frame is the part's"""

    def __init__(self, job_dir: Path, spec: dict, g: SM.Grid):
        import lathe as LT
        self.LT = LT
        self.spec = spec
        self.id = spec["id"]
        self.machine = spec["machine"]
        self.M = MD.MACHINES[self.machine]
        self.R, self.t = np.eye(3), np.zeros(3)
        self.view = g.view(self.R, self.t)
        self.hold = spec.get("hold", {})
        self.meshes, self.boxes = {}, []
        self.z_table = None
        self.mat = LT.LatheMaterial(g)
        ppath = job_dir / spec["program"]
        self.x_home, self.z_home = spec.get("x_home", 150.0), spec.get("z_home", 120.0)
        self.program = gcode.parse(ppath, lathe=True, rapid_mm_min=self.M["rapid"][0], z_home=self.z_home,
                                   x_home=self.x_home, max_rpm=spec.get("max_rpm", 3400))
        self.tools, self.holders, self.secs = {}, {}, {}
        for tn, txt in self.program.tools.items():
            tl = LT.lathe_tool(txt)
            tl.update(spec.get("tools", {}).get(f"T{tn}", {}))
            self.tools[tn] = tl
            hd = dict(name="BMT65 driven holder (approximate)" if tl["live"] else "BMT65 turret station (approximate)",
                      stack=[(35.0, 42.0), (30.0, 60.0)], key="BMT65")
            self.holders[tn] = hd
            if tl["live"]:
                self.secs[tn] = SM.sections_for(tl, hd)
        self.title = spec.get("title", self.id)
        self.removed_mm3 = 0.0

    def step_move(self, S: SM.Sim, m, remove=True, count=False):
        tl = self.tools.get(m.tool)
        if tl is None or m.kind == "dwell":
            return (0 if count else False)
        if tl["live"]:
            lv = self.LT.live_view(S.g, tl, m.c)
            if lv is None:
                return (0 if count else False)
            v, f = lv
            mm = gcode.Move(m.kind, f(m.a), f(m.b), m.t, m.tool, m.op, m.line)
            r = S.step(v, mm, self.secs[m.tool], (), near=0.0, remove=remove and m.kind == "feed")
            if count:
                return r
            return r["removed"] > 0
        n = self.mat.turn(m.a, m.b, tl, remove=remove and m.kind == "feed", dirty=S.dirty)
        if count:
            return dict(removed=n if m.kind == "feed" else 0,
                        hits={"rapid into material": n} if (m.kind != "feed" and n) else {}, clear={})
        return n > 0 and m.kind == "feed"

    def check(self, S: SM.Sim, near=2.0):
        f = []
        prog = self.program
        for code, lines in prog.skipped.items():
            f.append(dict(level="warn", kind="not simulated", text=f"{code} not simulated (lines "
                                                                   f"{lines[0]}{'...' if len(lines) > 1 else ''})"))
        events, removed, skipped_c = {}, 0, []
        jaw = self.hold.get("jaws")                     # dict(face_z, r_in, r_out)
        jaw_min = {}
        for m in prog.moves:
            if m.kind == "dwell" or m.tool not in self.tools:
                continue
            tl = self.tools[m.tool]
            if tl["live"] and self.LT.live_view(S.g, tl, m.c) is None:
                skipped_c.append(m.line)
                continue
            r = self.step_move(S, m, remove=True, count=True)
            removed += r["removed"]
            for k, n in r["hits"].items():
                e = events.setdefault((m.tool, k), dict(n=0, lines=[], moves=0))
                e["n"] += n
                e["moves"] += 1
                if not e["lines"] or e["lines"][-1] != m.line:
                    e["lines"].append(m.line)
            if jaw and not tl["live"] and tl["kind"] in ("od", "groove", "thread"):
                rmin = min(m.a[0], m.b[0])
                if rmin < jaw["r_out"] + 2.0:
                    c = min(m.a[2], m.b[2]) - jaw["face_z"]
                    if m.tool not in jaw_min or c < jaw_min[m.tool][0]:
                        jaw_min[m.tool] = (c, m.line)
        h3 = S.g.h ** 3
        for (tn, k), e in events.items():
            f.append(dict(level="fail", kind=k, tool=tn, lines=e["lines"],
                          text=f"T{tn} {short_tool(self.tools[tn])}: {k}, {e['n'] * h3:.0f} mm³, "
                               f"line{'s' if len(e['lines']) > 1 else ''} {fmt_lines(e['lines'])}"))
        for tn, (c, ln) in jaw_min.items():
            if c < 3.0:
                f.append(dict(level="fail" if c <= 0 else "warn", kind="fixture", tool=tn, lines=[ln],
                              text=f"T{tn} {short_tool(self.tools[tn])} comes {c:.1f} mm from the chuck jaws' "
                                   f"face (line {ln})"))
        if skipped_c:
            f.append(dict(level="warn", kind="not simulated",
                          text=f"live-tool moves at a C angle other than 0, 90, 180 or 270 not simulated "
                               f"(lines {skipped_c[0]}...)"))
        xs = [abs(p[0]) for m in prog.moves for p in (m.a, m.b) if m.kind == "feed"]
        if xs and 2 * max(xs) > self.M["max_cut"][0]:
            f.append(dict(level="fail", kind="reach", text=f"cuts at Ø{2 * max(xs):.0f}, over the ST-25Y's "
                                                           f"Ø{self.M['max_cut'][0]:.0f}"))
        ys = [abs(p[1]) for m in prog.moves for p in (m.a, m.b)]
        if ys and max(ys) > self.M["travel"][1] / 2:
            f.append(dict(level="fail", kind="reach", text=f"Y reaches {max(ys):.0f} mm; the ST-25Y's Y "
                                                           f"travel is ±{self.M['travel'][1] / 2:.0f}"))
        self.removed_mm3 = removed * h3
        return f

    def reach(self):
        return []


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
        if "cylinder" in st:            # a round bar along Z: dict(r, z=[z0, z1])
            cy = st["cylinder"]
            r2, z0, z1 = cy["r"] ** 2, cy["z"][0], cy["z"][1]
            self.g.fill_fn(lambda X, Y, Z: (X * X + Y * Y <= r2) & (Z >= z0) & (Z <= z1))
        else:
            self.g.fill_box(st["lo"], st["hi"])
        self.S = SM.Sim(self.g)
        self.part = step_mesh(self.dir / self.spec["part_step"]) if self.spec.get("part_step") else None
        self.part_mask = voxelize(self.part, self.g) if self.part is not None else None
        self.ops = [(LatheOp if MD.MACHINES[o["machine"]]["kind"] == "lathe" else Op)(self.dir, o, self.g)
                    for o in self.spec["ops"] if not o.get("skip")]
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
            keep = op.spec.get("keep")
            if keep:            # what leaves the op: the rest (the bar's remainder) is cleared
                mask = np.zeros_like(self.g.occ)
                sl = []
                for ax in range(3):
                    c = self.g.centers(ax)
                    sl.append(slice(int(np.searchsorted(c, keep["lo"][ax])),
                                    int(np.searchsorted(c, keep["hi"][ax], side="right"))))
                mask[tuple(sl)] = True
                self.g.occ &= mask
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
            md.append(f"## {op.id}: {op.title}" + ("" if op.machine.lower() in op.title.lower() else f" ({op.machine})"))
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
        if self.part_mask is None:
            md.append("Not checked: the job gives no model (`part_step`).")
            md.append("")
        for name, label in (("left", "Material left on the part (thicker than "
                                      f"{self.spec.get('leftover_min_mm', 0.6)} mm)"),
                            ("gouged", "Part material cut away")) if self.part_mask is not None else ():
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
        self.pl.add_light(pv.Light(light_type="headlight", intensity=0.18))
        self._stock_pipeline()

    def _stock_pipeline(self, ds=None):
        """the stock's surface: the voxels averaged over ds x ds x ds blocks (display only; the checks use the full
        grid), lightly smoothed, then flying edges at one half"""
        import vtk
        from vtk.util import numpy_support as ns
        g = self.job.g
        ds = ds or self.job.spec.get("display_ds", 2)
        self.ds = ds
        nb = [int(math.ceil(n / ds)) for n in g.n]
        self.nb = nb
        self.img = vtk.vtkImageData()
        self.img.SetDimensions(*[n + 2 for n in nb])
        self.img.SetSpacing(g.h * ds, g.h * ds, g.h * ds)
        self.img.SetOrigin(*(g.o + (0.5 * ds - ds) * g.h))
        self.buf = np.zeros(tuple(n + 2 for n in nb), dtype=np.float32, order="F")
        self.vbuf = ns.numpy_to_vtk(self.buf.ravel(order="F"), deep=False)
        self.img.GetPointData().SetScalars(self.vbuf)
        sm = vtk.vtkImageGaussianSmooth()
        sm.SetInputData(self.img)
        sm.SetStandardDeviations(0.55, 0.55, 0.55)
        sm.SetRadiusFactors(1.5, 1.5, 1.5)
        fe = vtk.vtkFlyingEdges3D()
        fe.SetInputConnection(sm.GetOutputPort())
        fe.SetValue(0, 0.5)
        fe.ComputeNormalsOn()
        self.fe = fe

    def stock_mesh(self, occ, dirty=None):
        """re-mesh the stock; with `dirty` (part-grid index ranges) only those blocks are re-averaged"""
        ds = self.ds
        g = self.job.g
        nb = self.nb
        if dirty is None:
            dirty = [[(0, int(n)) for n in g.n]]
        for box_ in dirty:
            b0 = [lo // ds for lo, _ in box_]
            b1 = [min(-(-hi // ds), nb[a]) for a, (_, hi) in enumerate(box_)]
            if any(b1[a] <= b0[a] for a in range(3)):
                continue
            sub = occ[b0[0] * ds:b1[0] * ds, b0[1] * ds:b1[1] * ds, b0[2] * ds:b1[2] * ds]
            want = [(b1[a] - b0[a]) * ds for a in range(3)]
            pad = [want[a] - sub.shape[a] for a in range(3)]
            if any(pad):
                sub = np.pad(sub, [(0, p) for p in pad])
            m = sub.reshape(b1[0] - b0[0], ds, b1[1] - b0[1], ds, b1[2] - b0[2], ds).mean(axis=(1, 3, 5),
                                                                                          dtype=np.float32)
            self.buf[1 + b0[0]:1 + b1[0], 1 + b0[1]:1 + b1[1], 1 + b0[2]:1 + b1[2]] = m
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
        dist = cam.get("dist", 1.75 * size + 95.0) / zoom
        focal = c + np.asarray(cam.get("focal_shift", (0, 0, 0.12 * size)), float)
        up = tuple(cam.get("up", (1, 0, 0) if op.M["kind"] == "lathe" else (0, 0, 1)))
        return [tuple(focal + d * dist), tuple(focal), up]

    def scene(self, op: Op):
        """the op's static meshes in the setup frame"""
        pv, pl = self.pv, self.pl
        pl.clear_actors()
        pl.add_light  # keep lights
        M = op.M
        # a maker's model (`models` in the op) replaces the built meshes it names; the checks keep the built boxes
        gone = {k for m in op.spec.get("models", []) for k in m.get("replaces", [])}

        def add(k, m, **kw):
            if k not in gone:
                pl.add_mesh(m, color=MD.C.get(k, "#888888"), **kw)
        if M["kind"] == "mill":
            c = np.asarray(op.hold.get("center", (0, 0)), float)
            tb = MD.mill_table(op.machine, op.z_table, center=tuple(c))
            for k, m in tb.items():
                add(k, m, smooth_shading=False, specular=0.25, specular_power=20)
            for k, m in MD.mill_enclosure(op.z_table, center=tuple(c), machine=op.machine).items():
                add(k, m, smooth_shading=False, ambient=0.15)
        if M["kind"] == "lathe":
            j = op.hold.get("jaws")
            if j:
                for k, m in MD.lathe_chuck(j["face_z"], j["r_in"]).items():
                    add(k, m, smooth_shading=True, specular=0.3)
            add("sheet", MD.box((-60, 260, -500), (420, 270, 300)), ambient=0.15)
        if M["kind"] == "saw":
            rest = op.spec.get("bar_rest")
            if rest:
                pl.add_mesh(MD.box(rest["lo"], rest["hi"]), color=MD.C["stock"], smooth_shading=False, specular=0.4)
                bed = MD.bandsaw_bed(rest["lo"], rest["hi"], (rest["lo"][1] + 40, rest["hi"][1] - 10))
                for k, m in bed.items():
                    add(k, m, smooth_shading=False, specular=0.25)
        for k, m in op.meshes.items():
            add(k, m, smooth_shading=False, specular=0.35, specular_power=25)
        for spec in op.spec.get("models", []):
            path = (self.job.dir / spec["path"]).resolve()
            mesh = step_mesh(path) if path.suffix.lower() in (".step", ".stp") else pv.read(str(path))
            mesh = mesh.scale(spec.get("scale", 1.0), inplace=False)
            if "transform" in spec:
                mesh = mesh.transform(np.asarray(spec["transform"], float), inplace=False)
            pl.add_mesh(mesh, color=MD.C.get(spec.get("color", "vise"), spec.get("color")), smooth_shading=True,
                        specular=0.3)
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
                self.path_actor = pl.add_mesh(pd, color=MD.C["path"], line_width=1.6)
        # tools and holders, one actor each, hidden until used
        self.tool_actors = {}
        self.base_color = {}
        for tn, tl in op.tools.items():
            if M["kind"] == "lathe":
                tm, hm, tur = MD.lathe_tool_mesh(tl)
                a1 = pl.add_mesh(tm, color=MD.C["tool"], smooth_shading=True, specular=0.8, specular_power=40)
                a2 = pl.add_mesh(hm, color=MD.C["holder"], smooth_shading=False, specular=0.4)
                a3 = pl.add_mesh(tur, color=MD.C["head"], smooth_shading=False, specular=0.2)
                for a in (a1, a2, a3):
                    a.SetVisibility(False)
                self.tool_actors[tn] = (a1, a2, a3)
                continue
            if tl.get("shape") == "band":
                tm, gm, am = MD.band_mesh(tl)
                a1 = pl.add_mesh(tm, color=MD.C["saw"], smooth_shading=False, specular=0.6)
                a2 = pl.add_mesh(gm, color=MD.C["vise"], smooth_shading=False, specular=0.2)
                # the arm is see-through, so it doesn't hide the cut
                a3 = pl.add_mesh(am, color=MD.C["vise"], smooth_shading=False, specular=0.2, opacity=0.22)
                for a in (a1, a2, a3):
                    a.SetVisibility(False)
                self.tool_actors[tn] = (a1, a2, a3)
                self.base_color[tn] = MD.C["vise"]
                continue
            tm = MD.tool_mesh(tl)
            hm, zg = MD.holder_mesh(op.holders[tn], tl.get("stickout", 40.0))
            nose, head = MD.spindle_mesh(zg, op.machine)
            a1 = pl.add_mesh(tm, color=MD.C["tool"] if tl.get("shape") != "saw" else MD.C["saw"],
                             smooth_shading=True, specular=0.8, specular_power=40)
            a2 = pl.add_mesh(hm, color=MD.C["holder"], smooth_shading=True, specular=0.6, specular_power=30)
            a3 = pl.add_mesh(nose, color=MD.C["nose"], smooth_shading=True, specular=0.3)
            # the head is see-through, so it doesn't hide the cut when the tool is on the camera's side
            a4 = pl.add_mesh(head, color=MD.C["head"], smooth_shading=False, specular=0.2, opacity=0.22)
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
        self.tool_actors[tn][1].prop.color = col or self.base_color.get(tn, MD.C["holder"])

    def update_stock(self, occ, dirty=None):
        st = self.stock_mesh(occ, dirty)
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

    def fit(s, f, room):            # trim to the room it has, with an ellipsis
        if d.textlength(s, font=f) <= room:
            return s
        while s and d.textlength(s + "…", font=f) > room:
            s = s[:-1]
        return s.rstrip() + "…"
    title = f"{job.spec['part']}  ·  {op.title}"
    d.text((36, 22), title, font=font(40, True), fill=ink)
    sub = f"{op.M['name']}"
    if move is not None and move.tool in op.tools:
        tl = op.tools[move.tool]
        sub += f"  ·  T{move.tool} {short_tool(tl)}  ·  stick-out {tl.get('stickout', 0):.0f} mm  ·  " \
               f"{op.holders[move.tool]['name'].split(' (')[0]}"
    d.text((36, 80), fit(sub, font(26), W - 72), font=font(26), fill=dim)
    # program line
    d.rectangle((0, H - 118, W, H), fill=(255, 255, 255, 205))
    sh = total < 90
    tt = f"{tnow:5.1f} s of {total:.1f} s" if sh else f"{fmt_t(tnow)} of {fmt_t(total)}"
    lap = f"time-lapse ×{lapse:.0f}" if lapse >= 1.5 else (f"×{lapse:.1f}" if lapse >= 1 else f"slow ×{lapse:.1f}")
    right = f"machine time {tt}   {lap}"
    rw = d.textlength(right, font=font(26))
    d.text((W - 36 - rw, H - 108), right, font=font(26), fill=ink)
    kind = op.M.get("kind", "mill")
    hold = {"lathe": "chuck, turret", "saw": "saw, bed"}.get(kind, "vise")
    note = f"machine, {hold}, holders, tools: approximate (makers' published sizes)"
    if op.spec.get("models"):
        note = "makers' CAD: " + ", ".join(m.get("label", Path(m["path"]).stem) for m in op.spec["models"]) + \
               "; the rest approximate"
    nw = d.textlength(note, font=font(20))
    d.text((W - 36 - nw, H - 62), note, font=font(20), fill=dim)
    if move is not None:
        opname = (move.op or "").strip()
        d.text((36, H - 108), fit(f"OP: {opname}", font(26, True), W - 36 - rw - 72), font=font(26, True), fill=ink)
        d.text((36, H - 66), fit(f"line {move.line:>5}   {line_text}", font(26, mono=True), W - 36 - nw - 72),
               font=font(26, mono=True), fill=ink)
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
    if flash:                       # top left, clear of the checks panel
        tw = d.textlength(flash, font=font(34, True))
        d.rounded_rectangle((36, 150, 36 + tw + 40, 206), radius=10, fill=(229, 72, 77, 230))
        d.text((56, 158), flash, font=font(34, True), fill=(255, 255, 255, 255))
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
    job.S.dirty = []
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
                op.step_move(job.S, m)
                done += 1
            continue
        changed = False
        while done < len(moves) and starts[done + 1] <= tnow + 1e-9:
            m = moves[done]
            if m.kind == "feed":
                changed |= op.step_move(job.S, m)
            done += 1
        tip = None
        if done < len(moves):
            m = moves[done]
            frac = (tnow - starts[done]) / max(m.t, 1e-9)
            frac = min(max(frac, 0.0), 1.0)
            tip = tuple(m.a[i] + (m.b[i] - m.a[i]) * frac for i in range(3))
            if m.kind == "feed" and frac > 0:
                part = gcode.Move(m.kind, m.a, tip, 0.0, m.tool, m.op, m.line, c=m.c, plane=m.plane)
                changed |= op.step_move(job.S, part)
            cur = m
        elif moves:
            cur = moves[-1]
            tip = cur.b
        if changed or job.S.dirty or last_occ_update < 0:
            rnd.update_stock(g.occ, None if last_occ_update < 0 else job.S.dirty)
            job.S.dirty = []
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
    job.S.dirty = None
    if ff is not None:
        ff.stdin.close()
        ff.wait()
    return dict(clip=str(out_path), frames=frames, seconds=frames / FPS, lapse=lapse, total_s=total, shots=shots)


def mask_mesh(mask, g: SM.Grid, smooth=0.6):
    """a voxel mask's surface in the part frame"""
    import pyvista as pv
    import vtk
    from vtk.util import numpy_support as ns
    buf = np.zeros(tuple(int(n) + 2 for n in g.n), dtype=np.float32, order="F")
    buf[1:-1, 1:-1, 1:-1] = mask
    img = vtk.vtkImageData()
    img.SetDimensions(*buf.shape)
    img.SetSpacing(g.h, g.h, g.h)
    img.SetOrigin(*(g.o - 0.5 * g.h))
    img.GetPointData().SetScalars(ns.numpy_to_vtk(buf.ravel(order="F"), deep=True))
    sm = vtk.vtkImageGaussianSmooth()
    sm.SetInputData(img)
    sm.SetStandardDeviations(smooth, smooth, smooth)
    fe = vtk.vtkFlyingEdges3D()
    fe.SetInputConnection(sm.GetOutputPort())
    fe.SetValue(0, 0.5)
    fe.ComputeNormalsOn()
    fe.Update()
    return pv.wrap(fe.GetOutput())


def render_result(job: Job, rnd: Renderer, out_path: Path, seconds=12.0, stills=0):
    """the finished part turning once: material left on it amber, part material cut away red, the model's outline
    as a faint wire"""
    from scipy import ndimage
    pl = rnd.pl
    pl.clear_actors()
    g = job.g
    fin = job.final
    min_mm = job.spec.get("leftover_min_mm", 0.6)

    def thick(m):
        dt = ndimage.distance_transform_edt(m) * g.h
        lab, n = ndimage.label(m)
        keep = np.unique(lab[dt >= min_mm / 2.0])
        return np.isin(lab, keep[keep > 0])

    left = thick(fin & ~job.part_mask)
    gouge = thick(job.part_mask & ~fin)
    pl.add_mesh(mask_mesh(fin & ~left, g), color=MD.C["stock"], smooth_shading=True, specular=0.5,
                specular_power=30)
    if left.any():
        pl.add_mesh(mask_mesh(left, g, 0.5), color="#f0a020", smooth_shading=True, specular=0.3)
    if gouge.any():
        pl.add_mesh(mask_mesh(gouge, g, 0.5), color=MD.C["hit"], smooth_shading=True, specular=0.3, opacity=0.9)
    pl.add_mesh(job.part.extract_feature_edges(25), color="#3a3f46", line_width=1.0)
    c = np.asarray(job.part.center)
    size = float(np.linalg.norm(np.ptp(np.asarray(job.part.points), axis=0)))
    n = int(seconds * FPS)
    rows = []
    for name, col, lab in (("left", (190, 120, 0, 255), "left on"), ("gouged", (205, 50, 55, 255), "cut away")):
        for cl in job.left.get(name, [])[:4]:
            d = describe(cl, job.spec) or "x %.0f..%.0f, y %.0f..%.0f, z %.0f..%.0f" % (
                cl["lo"][0], cl["hi"][0], cl["lo"][1], cl["hi"][1], cl["lo"][2], cl["hi"][2])
            rows.append((col, f"{lab}: {cl['volume_mm3']:.0f} mm³, up to {cl['thickness_mm']} mm: {d}"))
    ff = None
    shots = []
    want = set(np.linspace(0, n - 1, stills).astype(int)) if stills else None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                               "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_path)], stdin=subprocess.PIPE)
    from PIL import Image, ImageDraw
    for fi in range(n):
        if want is not None and fi not in want:
            continue
        ang = 2 * math.pi * fi / n - 0.9
        el = 0.55 + 0.25 * math.sin(2 * math.pi * fi / n)
        d = np.array([math.cos(ang), math.sin(ang), el])
        d /= np.linalg.norm(d)
        pl.camera_position = [tuple(c + d * (1.9 * size + 60)), tuple(c), (0, 0, 1)]
        pl.camera.view_angle = 28.0
        img = Image.fromarray(rnd.shot())
        dr = ImageDraw.Draw(img, "RGBA")
        dr.rectangle((0, 0, W, 132), fill=(255, 255, 255, 200))
        dr.text((36, 22), f"{job.spec['part']}  ·  the finished part against the model", font=font(40, True),
                fill=(22, 27, 34, 255))
        dr.text((36, 80), "amber: material left on the part   ·   red: part material cut away   ·   "
                          "lines: the model's edges", font=font(26), fill=(88, 96, 105, 255))
        y = H - 40 - 34 * max(len(rows), 1)
        dr.rectangle((0, y - 16, W, H), fill=(255, 255, 255, 205))
        if not rows:
            dr.text((36, y), "no leftover or gouges thicker than %.1f mm" % min_mm, font=font(26),
                    fill=(30, 120, 60, 255))
        for col, s in rows:
            dr.text((36, y), s[:140], font=font(26), fill=col)
            y += 34
        arr = np.asarray(img.convert("RGB"))
        if ff is not None:
            ff.stdin.write(arr.tobytes())
        else:
            shots.append(arr)
    if ff is not None:
        ff.stdin.close()
        ff.wait()
    return dict(clip=str(out_path), frames=n, seconds=n / FPS, shots=shots)


def contact(shots, path: Path, cols=2):
    from PIL import Image
    if not shots:
        return
    w, h = W // 2, H // 2
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols, h * rows), "white")
    for k, s in enumerate(shots):
        sheet.paste(Image.fromarray(s).resize((w, h)), ((k % cols) * w, (k // cols) * h))
    sheet.convert("RGB").save(path, quality=85)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job")
    ap.add_argument("--check", action="store_true", help="checks only")
    ap.add_argument("--stills", type=int, default=0, help="a contact sheet of N stills per op, no video")
    ap.add_argument("--ops", nargs="*", help="only these op ids")
    ap.add_argument("--res", type=float, default=None, help="voxel size, mm")
    ap.add_argument("--out", default="/tmp/cnc_render", help="where the clips go (not committed)")
    ap.add_argument("--result", action="store_true", help="also the finished part against the model")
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
            contact(info.pop("shots"), job.out / f"stills_{op.id}.jpg")
        else:
            info.pop("shots", None)
        man[op.id] = info
        print(op.id, {k: v for k, v in info.items() if k != "shots"}, flush=True)
    if a.result and job.part_mask is not None:
        info = render_result(job, rnd, outd / f"{job.spec['part']}_result.mp4", stills=a.stills)
        if a.stills:
            contact(info.pop("shots"), job.out / "stills_result.jpg")
        else:
            info.pop("shots", None)
        man["result"] = info
    mp = outd / "clips.json"
    old = json.loads(mp.read_text()) if mp.exists() else {}
    old.update(man)
    mp.write_text(json.dumps(old, indent=1))


if __name__ == "__main__":
    main()
