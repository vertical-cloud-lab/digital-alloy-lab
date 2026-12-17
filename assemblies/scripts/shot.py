"""Blender entry point: build one part's assembly and render a shot.

    blender -b -P shot.py -- --part p1_injector --shot exploded|assembly --out DIR [--quality draft|still|preview]
                             [--frames 1:120] [--measure] [--no-render]

Writes PNG frames (or one still), ``visibility.csv`` (for animations, with --measure), ``labels.json`` (for the
exploded still) and ``scene.json`` (component list with grades) into DIR.
"""
import argparse
import csv
import importlib
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import lib  # noqa: E402

N_FRAMES = 120  # 10 s at 12 fps


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--part", required=True)
    p.add_argument("--shot", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--quality", default=None)
    p.add_argument("--frames", default=None)
    p.add_argument("--measure", action="store_true")
    p.add_argument("--no-render", action="store_true")
    p.add_argument("--save-blend", action="store_true")
    return p.parse_args(argv)


def fit(asm, comps=None, exploded=0.0):
    asm.set_exploded(exploded)
    bpy.context.view_layer.update()
    mn, mx = asm.bounds(comps)
    center = (mn + mx) / 2
    radius = (mx - mn).length / 2
    return center, radius


def setup_common(asm):
    lib.world()
    center, radius = fit(asm, exploded=0.0)
    lib.studio_lights(center, radius * 1.1)
    return center, radius


def scene_json(mod, asm, out):
    rows = []
    for c in asm.comps:
        rows.append(dict(name=c.name, label=c.label, role=c.role, grade=c.grade, note=c.note,
                         objects=len(c.objects())))
    tris = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in asm.all_objects():
        try:
            me = o.evaluated_get(dg).to_mesh()
            me.calc_loop_triangles()
            tris += len(me.loop_triangles)
            o.evaluated_get(dg).to_mesh_clear()
        except Exception:
            pass
    json.dump(dict(part=mod.PART_ID, title=mod.TITLE, system=mod.SYSTEM, components=rows, triangles=tris),
              open(os.path.join(out, "scene.json"), "w"), indent=1)


def visible_comps(asm, hidden):
    for c in asm.comps:
        if c.name in hidden:
            for o in c.objects():
                o.hide_render = True
    return [c for c in asm.comps if c.name not in hidden]


def shot_exploded(mod, asm, args):
    spec = mod.SHOTS["exploded"]
    comps = visible_comps(asm, spec.get("hide", []))
    lib.world()
    center, radius = fit(asm, comps, exploded=0.0)
    lib.studio_lights(center, radius * 1.1)
    center, radius = fit(asm, comps, exploded=1.0)
    center = center + Vector(spec.get("target_offset", (0, 0, 0)))
    cam, tgt = lib.camera(spec.get("lens", 50))
    pts = lib.bbox_points([o for c in comps for o in c.objects()])
    d = lib.fit_dist(pts, center, spec["az"], spec["el"], spec.get("lens", 50), fill=spec.get("fill", 0.85))
    lib.cam_key(cam, tgt, 1, lib.orbit_point(center, d, spec["az"], spec["el"]), center, spec.get("lens", 50))
    lib.render_settings(args.quality or "still")
    bpy.context.scene.frame_set(1)
    labels = []
    for c in comps:
        p = lib.comp_center(c)
        (x, y, z), = lib.project([p])
        labels.append(dict(name=c.name, label=c.label, role=c.role, grade=c.grade, x=x, y=y, depth=z))
    json.dump(labels, open(os.path.join(args.out, "labels.json"), "w"), indent=1)
    if not args.no_render:
        bpy.context.scene.render.filepath = os.path.join(args.out, "exploded.png")
        bpy.ops.render.render(write_still=True)


def shot_assembly(mod, asm, args):
    spec = mod.SHOTS["assembly"]
    sc = bpy.context.scene
    setup_common(asm)
    n = spec.get("frames", N_FRAMES)
    f_hold, f_in0, f_in1, f_asm, f_gh0, f_gh1, f_hl0, f_hl1 = (1, 18, 66, 78, 78, 94, 90, 102)
    # component fly-in, staggered by order
    orders = sorted({c.order for c in asm.comps})
    span = (f_in1 - f_in0) / max(len(orders), 1)
    for c in asm.comps:
        k = orders.index(c.order)
        s = int(f_in0 + k * span)
        e = int(min(s + max(span * 1.6, 10), f_in1))
        lib.key_loc(c.root, c.home + c.explode, f_hold)
        lib.key_loc(c.root, c.home + c.explode, s)
        lib.key_loc(c.root, c.home, e)
        objs = c.objects()
        if c.name in spec.get("always_ghost", []):
            lib.key_prop(objs, "ghost", 1.0, f_hold)
            lib.key_prop(objs, "hl", 0.0, f_hold)
            continue
        g_arrive = c.name in spec.get("ghost_on_arrive", [])
        lib.key_prop(objs, "ghost", 0.0, f_hold)
        if g_arrive:
            lib.key_prop(objs, "ghost", 0.0, max(e - 6, 1))
            lib.key_prop(objs, "ghost", 1.0, e)
        if c.name in spec.get("ghost_final", []) and not g_arrive:
            lib.key_prop(objs, "ghost", 0.0, f_gh0)
            lib.key_prop(objs, "ghost", 1.0, f_gh1)
        lib.key_prop(objs, "hl", 0.0, f_hold)
    anchor_objs = asm.anchor_objects()
    lib.key_prop(anchor_objs, "hl", 0.0, f_hl0)
    lib.key_prop(anchor_objs, "hl", 1.0, f_hl1)
    lib.key_prop(anchor_objs, "hl", 0.75, n)
    # camera: wide on the exploded stack, orbit while it assembles, then push in on the anchor
    vis0 = [c for c in asm.comps if c.name not in spec.get("ignore_fit", [])]
    cen_x, rad_x = fit(asm, vis0, exploded=1.0)
    cen_a, rad_a = fit(asm, vis0, exploded=0.0)
    asm.set_exploded(0.0)
    bpy.context.view_layer.update()
    mn, mx = asm.bounds([asm.anchor])
    cen_p, rad_p = (mn + mx) / 2 + Vector(spec.get("end_target_offset", (0, 0, 0))), (mx - mn).length / 2
    l0, l1 = spec.get("lens0", 45), spec.get("lens1", 70)
    cam, tgt = lib.camera(l0)
    az0, az1, el0, el1 = spec["az0"], spec["az1"], spec["el0"], spec["el1"]
    azm = (az0 + az1) / 2
    vis = [c for c in asm.comps if c.name not in spec.get("ignore_fit", [])]
    asm.set_exploded(1.0)
    pts_x = lib.bbox_points([o for c in vis for o in c.objects()])
    asm.set_exploded(0.0)
    pts_a = lib.bbox_points([o for c in vis for o in c.objects()])
    pts_p = lib.bbox_points(anchor_objs)
    d0 = lib.fit_dist(pts_x, cen_x, az0, el0, l0, fill=0.92)
    d1 = lib.fit_dist(pts_a, cen_a, azm, (el0 + el1) / 2, l0, fill=spec.get("asm_fill", 0.9))
    d2 = lib.fit_dist(pts_p, cen_p, spec.get("end_az", az1), spec.get("end_el", el1), l1, fill=spec.get("end_fill", 0.6))
    lib.cam_key(cam, tgt, f_hold, lib.orbit_point(cen_x, d0, az0, el0), cen_x, l0)
    lib.cam_key(cam, tgt, f_in0, lib.orbit_point(cen_x, d0, az0 + 0.15 * (az1 - az0), el0), cen_x, l0)
    lib.cam_key(cam, tgt, f_asm, lib.orbit_point(cen_a, d1, azm, (el0 + el1) / 2), cen_a, l0)
    end_az = spec.get("end_az", az1)
    end_el = spec.get("end_el", el1)
    lib.cam_key(cam, tgt, f_hl1, lib.orbit_point(cen_p, d2, end_az, end_el), cen_p, l1)
    lib.cam_key(cam, tgt, n, lib.orbit_point(cen_p, d2 * 0.96, end_az + spec.get("end_orbit", 8), end_el), cen_p, l1)
    lib.ease_all()
    sc.frame_start, sc.frame_end = 1, n
    lib.render_settings(args.quality or "draft")
    if args.measure:
        rows = lib.measure_visibility(anchor_objs, list(range(1, n + 1)), n=900)
        with open(os.path.join(args.out, "visibility.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["frame", "visible_fraction", "in_frame_fraction", "screen_bbox_fraction", "anchor_x", "anchor_y"])
            for r in rows:
                w.writerow([r[0], f"{r[1]:.3f}", f"{r[2]:.3f}", f"{r[3]:.4f}", f"{r[4]:.4f}", f"{r[5]:.4f}"])
        mins = min(rows, key=lambda r: r[1])
        print(f"VISIBILITY {mod.PART_ID} assembly min {mins[1]:.3f} at frame {mins[0]}")
    if not args.no_render:
        frames = list(range(1, n + 1))
        if args.frames and ":" in args.frames:
            a, b = (int(x) for x in args.frames.split(":"))
            frames = list(range(a, b + 1))
        elif args.frames:
            frames = [int(x) for x in args.frames.split(",")]
        for f in frames:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(args.out, f"f{f:04d}.png")
            if os.path.exists(sc.render.filepath):
                continue
            bpy.ops.render.render(write_still=True)


def main():
    args = parse()
    os.makedirs(args.out, exist_ok=True)
    lib.reset()
    mod = importlib.import_module(args.part)
    asm = mod.build()
    bpy.context.view_layer.update()
    scene_json(mod, asm, args.out)
    if args.shot == "exploded":
        shot_exploded(mod, asm, args)
    elif args.shot == "assembly":
        shot_assembly(mod, asm, args)
    if args.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out, f"{mod.PART_ID}-{args.shot}.blend"))


if __name__ == "__main__":
    main()
