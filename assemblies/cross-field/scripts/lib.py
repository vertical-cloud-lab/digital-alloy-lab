"""Shared Blender helpers for the issue-637 assembly renders (DAL issue 569, thread 2), copied from issue 571's
(PR 598) and extended: field meshes, BodyParts3D anatomy, instancing, more materials.

Units are meters. Every material carries two per-object controls, read in the shader from the object's
custom properties, so one material serves many objects and both can be keyframed:

- ``ghost`` (0..1): 0 draws the solid surface, 1 draws an X-ray ghost (transparent with glowing edges).
- ``hl`` (0..1): adds an orange rim glow; used on the anchor part.

Visibility is measured by ray casting (``measure_visibility``): the anchor part's camera-facing surface is
sampled, and a sample counts as visible when it is inside the frame and no opaque object (``ghost`` < 0.5,
not hidden) lies between it and the camera. Self-occlusion by the anchor itself is not counted against it.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

AERO = os.environ.get("AERO_PARTS", "/tmp/aero")
FIELD = os.environ.get("FIELD_MESHES", "/tmp/fieldmeshes/x")      # the three field releases, unzipped (read only)
BP3D = os.environ.get("BP3D_OBJ", "/tmp/bp3d/obj")                # BodyParts3D 4.0 element OBJs (CC BY 4.0)
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
VANE_STL = os.environ.get("VANE_STL", os.path.join(REPO, "assemblies", "cross-field", "vane",
                          "psm-gtop7-abd900-am-row1-vane", "psm-gtop7-abd900-am-row1-vane.stl"))
HL_COLOR = (1.0, 0.45, 0.08)
GHOST_COLOR = (0.55, 0.78, 1.0)

# ----------------------------------------------------------------------------------------------- scene


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.fps = 12
    sc.frame_start = 1
    return sc


def render_settings(quality="draft", res=None):
    sc = bpy.context.scene
    c = sc.cycles
    if quality == "still":
        rx, ry, spp = 1600, 900, 32
    elif quality == "preview":
        rx, ry, spp = 640, 360, 4
    else:
        rx, ry, spp = 960, 540, 6
    if res:
        rx, ry = res
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.resolution_percentage = 100
    c.samples = spp
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.05
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_prefilter = "FAST"
    c.max_bounces = 4
    c.diffuse_bounces = 1
    c.glossy_bounces = 2
    c.transmission_bounces = 2
    c.transparent_max_bounces = 8
    c.volume_bounces = 0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 1.0
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.film_transparent = False


def world(top=(0.11, 0.13, 0.17), bottom=(0.015, 0.017, 0.022), strength=1.0):
    """Dark studio gradient (view-direction based) that lights the scene only a little."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("studio")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*top, 1)
    mp = nt.nodes.new("ShaderNodeMapRange")
    mp.inputs["From Min"].default_value = -1
    mp.inputs["From Max"].default_value = 1
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    # light from a uniform dim sky so metals have something to reflect
    lp = nt.nodes.new("ShaderNodeLightPath")
    sky = nt.nodes.new("ShaderNodeBackground")
    sky.inputs["Color"].default_value = (0.32, 0.35, 0.40, 1)
    sky.inputs["Strength"].default_value = 0.45
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(sky.outputs[0], mix.inputs[1])
    nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return w


def studio_lights(center, radius, key=1.0):
    """Key, fill and rim area lights around ``center`` for a subject of size ``radius`` (m)."""
    center = Vector(center)
    lights = []
    specs = [
        ("key", Vector((1.6, -2.0, 2.2)), (1.0, 0.93, 0.85), 260 * key),
        ("fill", Vector((-2.4, -1.2, 0.8)), (0.75, 0.85, 1.0), 70 * key),
        ("rim", Vector((-0.6, 2.6, 1.8)), (1.0, 1.0, 1.0), 220 * key),
    ]
    for name, d, col, e in specs:
        ld = bpy.data.lights.new(name, "AREA")
        ld.size = 1.6 * radius
        ld.color = col
        ld.energy = e * radius * radius
        lo = bpy.data.objects.new(name, ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = center + d * radius
        look_at(lo, center)
        lights.append(lo)
    return lights


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ------------------------------------------------------------------------------------------- materials

_MATS = {}


def _attr(nt, name):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_type = "OBJECT"
    a.attribute_name = name
    return a


def material(name, color, metallic=0.0, rough=0.45, emission=None, emission_strength=0.0, alpha=1.0,
             coat=0.0, aniso=0.0):
    """A material with the shared ghost/highlight controls (see module docstring)."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pb = nt.nodes.new("ShaderNodeBsdfPrincipled")
    pb.inputs["Base Color"].default_value = (*color, 1)
    pb.inputs["Metallic"].default_value = metallic
    pb.inputs["Roughness"].default_value = rough
    pb.inputs["Alpha"].default_value = alpha
    if coat:
        pb.inputs["Coat Weight"].default_value = coat
    if aniso:
        pb.inputs["Anisotropic"].default_value = aniso
    if emission is not None:
        pb.inputs["Emission Color"].default_value = (*emission, 1)
        pb.inputs["Emission Strength"].default_value = emission_strength
    # ghost: transparent with glowing silhouette edges
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.0
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    edge = nt.nodes.new("ShaderNodeMath")
    edge.operation = "MULTIPLY_ADD"
    edge.inputs[1].default_value = 0.55
    edge.inputs[2].default_value = 0.06
    nt.links.new(pw.outputs[0], edge.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    ge = nt.nodes.new("ShaderNodeEmission")
    ge.inputs["Color"].default_value = (*GHOST_COLOR, 1)
    ge.inputs["Strength"].default_value = 0.9
    gmix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(edge.outputs[0], gmix.inputs[0])
    nt.links.new(tr.outputs[0], gmix.inputs[1])
    nt.links.new(ge.outputs[0], gmix.inputs[2])
    a_g = _attr(nt, "ghost")
    smix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(a_g.outputs["Fac"], smix.inputs[0])
    nt.links.new(pb.outputs[0], smix.inputs[1])
    nt.links.new(gmix.outputs[0], smix.inputs[2])
    # highlight: orange rim glow plus a faint fill, scaled by the object's 'hl'
    a_h = _attr(nt, "hl")
    lw2 = nt.nodes.new("ShaderNodeLayerWeight")
    lw2.inputs["Blend"].default_value = 0.45
    sq = nt.nodes.new("ShaderNodeMath")
    sq.operation = "POWER"
    sq.inputs[1].default_value = 2.0
    nt.links.new(lw2.outputs["Facing"], sq.inputs[0])
    rim = nt.nodes.new("ShaderNodeMath")
    rim.operation = "MULTIPLY_ADD"
    rim.inputs[1].default_value = 2.4
    rim.inputs[2].default_value = 0.05
    nt.links.new(sq.outputs[0], rim.inputs[0])
    hs = nt.nodes.new("ShaderNodeMath")
    hs.operation = "MULTIPLY"
    nt.links.new(rim.outputs[0], hs.inputs[0])
    nt.links.new(a_h.outputs["Fac"], hs.inputs[1])
    he = nt.nodes.new("ShaderNodeEmission")
    he.inputs["Color"].default_value = (*HL_COLOR, 1)
    nt.links.new(hs.outputs[0], he.inputs["Strength"])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(smix.outputs[0], add.inputs[0])
    nt.links.new(he.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    _MATS[name] = m
    return m


def emissive(name, color, strength=5.0, alpha_edge=False):
    """Plain emission (plumes, beams, screens). Fades out with the object's ``ghost`` property, so a ghosted
    instrument panel does not leave its screens behind; it has no highlight."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    if alpha_edge:
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(lw.outputs["Facing"], inv.inputs[1])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(inv.outputs[0], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        surf = mix.outputs[0]
    else:
        surf = em.outputs[0]
    a_g = _attr(nt, "ghost")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.92
    nt.links.new(a_g.outputs["Fac"], mul.inputs[0])
    tr_g = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix_g = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], mix_g.inputs[0])
    nt.links.new(surf, mix_g.inputs[1])
    nt.links.new(tr_g.outputs[0], mix_g.inputs[2])
    nt.links.new(mix_g.outputs[0], out.inputs["Surface"])
    _MATS[name] = m
    return m


# Named finishes used across the six scenes
def M(key):
    table = {
        "in625": dict(color=(0.62, 0.58, 0.53), metallic=1, rough=0.38),
        "ti64": dict(color=(0.52, 0.50, 0.48), metallic=1, rough=0.42),
        "cocr": dict(color=(0.66, 0.67, 0.70), metallic=1, rough=0.30),
        "alsi10mg": dict(color=(0.78, 0.78, 0.77), metallic=1, rough=0.55),
        "al": dict(color=(0.80, 0.81, 0.82), metallic=1, rough=0.32),
        "al_anod_black": dict(color=(0.04, 0.04, 0.045), metallic=0.6, rough=0.45),
        "steel": dict(color=(0.55, 0.56, 0.58), metallic=1, rough=0.28),
        "copper": dict(color=(0.85, 0.48, 0.32), metallic=1, rough=0.30),
        "grcop": dict(color=(0.80, 0.45, 0.30), metallic=1, rough=0.40),
        "paint_white": dict(color=(0.80, 0.80, 0.78), rough=0.45),
        "paint_gray": dict(color=(0.42, 0.44, 0.47), rough=0.55),
        "paint_dark": dict(color=(0.10, 0.11, 0.12), rough=0.6),
        "paint_yellow": dict(color=(0.85, 0.62, 0.08), rough=0.5),
        "paint_blue": dict(color=(0.08, 0.20, 0.45), rough=0.45),
        "paint_green": dict(color=(0.25, 0.42, 0.25), rough=0.5),
        "primer_green": dict(color=(0.42, 0.50, 0.30), rough=0.55),
        "f22_gray": dict(color=(0.30, 0.32, 0.34), rough=0.65),
        "composite": dict(color=(0.07, 0.075, 0.08), rough=0.35, coat=0.3),
        "mli_gold": dict(color=(0.85, 0.62, 0.22), metallic=1, rough=0.25),
        "mli_silver": dict(color=(0.80, 0.80, 0.82), metallic=1, rough=0.18),
        "solar": dict(color=(0.03, 0.05, 0.14), metallic=0.3, rough=0.15, coat=0.6),
        "pcb": dict(color=(0.05, 0.30, 0.12), rough=0.5),
        "rubber": dict(color=(0.02, 0.02, 0.02), rough=0.8),
        "concrete": dict(color=(0.30, 0.30, 0.29), rough=0.85),
        "floor": dict(color=(0.06, 0.065, 0.07), rough=0.55),
        "glass": dict(color=(0.6, 0.75, 0.8), rough=0.05, alpha=0.18),
        "canopy": dict(color=(0.75, 0.60, 0.25), metallic=0.4, rough=0.06, alpha=0.22),
        "cable": dict(color=(0.75, 0.75, 0.70), rough=0.6),
        "red": dict(color=(0.6, 0.05, 0.04), rough=0.45),
        "brass": dict(color=(0.80, 0.62, 0.30), metallic=1, rough=0.3),
        "lead": dict(color=(0.35, 0.36, 0.38), rough=0.6),
        "cfrp_panel": dict(color=(0.16, 0.17, 0.18), rough=0.4, coat=0.2),
        "honeycomb": dict(color=(0.36, 0.37, 0.38), metallic=0.5, rough=0.45),
        "in718": dict(color=(0.60, 0.58, 0.55), metallic=1, rough=0.36),
        "abd900": dict(color=(0.58, 0.55, 0.52), metallic=1, rough=0.40),
        "tbc": dict(color=(0.86, 0.84, 0.78), rough=0.6),
        "hastx": dict(color=(0.50, 0.48, 0.46), metallic=1, rough=0.45),
        "oxide": dict(color=(0.32, 0.24, 0.20), metallic=0.6, rough=0.55),
        "ss316": dict(color=(0.66, 0.67, 0.69), metallic=1, rough=0.25),
        "zirc": dict(color=(0.58, 0.60, 0.62), metallic=1, rough=0.33),
        "alu": dict(color=(0.75, 0.76, 0.78), metallic=1, rough=0.35),
        "beryllium": dict(color=(0.45, 0.47, 0.50), metallic=1, rough=0.5),
        "fuel_plate": dict(color=(0.52, 0.55, 0.58), metallic=1, rough=0.3),
        "bone": dict(color=(0.86, 0.80, 0.66), rough=0.55),
        "bone_cut": dict(color=(0.80, 0.55, 0.45), rough=0.6),
        "cartilage": dict(color=(0.70, 0.78, 0.82), rough=0.35, coat=0.3),
        "tooth": dict(color=(0.93, 0.91, 0.84), rough=0.25, coat=0.4),
        "ti_cp": dict(color=(0.60, 0.59, 0.58), metallic=1, rough=0.32),
        "ti_anod_gold": dict(color=(0.80, 0.66, 0.35), metallic=1, rough=0.3),
        "ti_anod_blue": dict(color=(0.25, 0.40, 0.75), metallic=1, rough=0.3),
        "peek": dict(color=(0.80, 0.74, 0.58), rough=0.5),
        "foam": dict(color=(0.85, 0.80, 0.55), rough=0.9),
        "water": dict(color=(0.35, 0.60, 0.80), rough=0.05, alpha=0.25),
        "quartz": dict(color=(0.85, 0.90, 0.95), rough=0.02, alpha=0.15),
    }
    return material(key, **table[key])


# ------------------------------------------------------------------------------------------- geometry

def _link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    ob["ghost"] = 0.0
    ob["hl"] = 0.0
    return ob


def mesh_obj(name, verts, faces, mat=None, smooth_angle=35, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    me.update()
    ob = bpy.data.objects.new(name, me)
    if mat is not None:
        me.materials.append(mat)
    if smooth_angle:
        me.shade_smooth()
        try:
            me.set_sharp_from_angle(angle=math.radians(smooth_angle))
        except Exception:
            pass
    return _link(ob, parent)


def lathe(name, profile, mat=None, seg=64, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, smooth_angle=35,
          angle=2 * math.pi):
    """Revolve a list of (r, z) points about local Z. Points with r == 0 close the ends."""
    verts, faces = [], []
    full = abs(angle - 2 * math.pi) < 1e-6
    nseg = seg if full else seg + 1
    closed = len(profile) > 2 and abs(profile[0][0] - profile[-1][0]) < 1e-12 and abs(profile[0][1] - profile[-1][1]) < 1e-12
    if closed:
        profile = profile[:-1]
    rings = []
    for (r, z) in profile:
        if r <= 1e-9:
            rings.append([len(verts)])
            verts.append((0, 0, z))
        else:
            idx = []
            for i in range(nseg):
                a = angle * i / seg
                idx.append(len(verts))
                verts.append((r * math.cos(a), r * math.sin(a), z))
            rings.append(idx)
    pairs = list(zip(rings[:-1], rings[1:]))
    if closed:
        pairs.append((rings[-1], rings[0]))
    for ra, rb in pairs:
        if len(ra) == 1 and len(rb) == 1:
            continue
        if len(ra) == 1:
            for i in range(seg):
                faces.append((ra[0], rb[i], rb[(i + 1) % nseg]))
        elif len(rb) == 1:
            for i in range(seg):
                faces.append((ra[i], rb[0], ra[(i + 1) % nseg]))
        else:
            for i in range(seg):
                j = (i + 1) % nseg
                faces.append((ra[i], ra[j], rb[j], rb[i]))
    ob = mesh_obj(name, verts, faces, mat, smooth_angle, parent)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def cyl(name, r, h, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), r2=None, seg=48, parent=None, z0=0.0):
    """Closed cylinder (or frustum when r2 is set) from z0 to z0+h along local Z."""
    r2 = r if r2 is None else r2
    return lathe(name, [(0, z0), (r, z0), (r2, z0 + h), (0, z0 + h)], mat, seg, loc, rot, parent)


def tube(name, ro, ri, h, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=64, parent=None, z0=0.0):
    return lathe(name, [(ri, z0), (ro, z0), (ro, z0 + h), (ri, z0 + h), (ri, z0)], mat, seg, loc, rot, parent)


def box(name, size, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, bevel=0.0):
    sx, sy, sz = (s / 2 for s in size)
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = mesh_obj(name, v, f, mat, smooth_angle=0, parent=parent)
    ob.location = loc
    ob.rotation_euler = rot
    if bevel > 0:
        md = ob.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
    return ob


def prism(name, poly2d, thick, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """Extrude a 2-D polygon (x, y list, counter-clockwise) along local Z by ``thick``."""
    n = len(poly2d)
    v = [(x, y, 0) for x, y in poly2d] + [(x, y, thick) for x, y in poly2d]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))
    ob = mesh_obj(name, v, f, mat, smooth_angle=0, parent=parent)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def torus(name, R, r, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=64, rseg=16, parent=None, arc=2 * math.pi):
    verts, faces = [], []
    full = abs(arc - 2 * math.pi) < 1e-6
    n_major = seg if full else seg + 1
    for i in range(n_major):
        a = arc * i / seg
        ca, sa = math.cos(a), math.sin(a)
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            rr = R + r * math.cos(b)
            verts.append((rr * ca, rr * sa, r * math.sin(b)))
    for i in range(seg):
        i2 = (i + 1) % n_major
        for j in range(rseg):
            j2 = (j + 1) % rseg
            faces.append((i * rseg + j, i2 * rseg + j, i2 * rseg + j2, i * rseg + j2))
    ob = mesh_obj(name, verts, faces, mat, 60, parent)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def pipe(name, pts, r, mat=None, parent=None, seg=12):
    """Swept circular tube through 3-D points (polyline with rounded joints via a curve)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_endpoint_u = True
    sp.order_u = min(3, len(pts))
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    cu.resolution_u = seg
    ob = bpy.data.objects.new(name, cu)
    if mat is not None:
        cu.materials.append(mat)
    return _link(ob, parent)


def import_stl(path, name, mat=None, scale=0.001, parent=None, smooth_angle=30):
    bpy.ops.wm.stl_import(filepath=path)
    ob = bpy.context.selected_objects[0]
    ob.name = name
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(ob.data)
    bm.free()
    me = ob.data
    me.transform(Matrix.Scale(scale, 4))
    if mat is not None:
        me.materials.clear()
        me.materials.append(mat)
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    except Exception:
        pass
    # the importer links to the active collection; keep the custom props consistent with _link
    ob["ghost"] = 0.0
    ob["hl"] = 0.0
    if parent is not None:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    if parent is not None:
        e.parent = parent
    return e


def cut(obj, cutter_size, cutter_loc, cutter_rot=(0, 0, 0)):
    """Section cut: boolean-difference a box from ``obj`` (kept as a live modifier)."""
    c = box(obj.name + "_cutter", cutter_size, None, cutter_loc, cutter_rot, parent=obj)
    c.display_type = "WIRE"
    c.hide_render = True
    c.hide_viewport = True
    c["is_cutter"] = 1
    md = obj.modifiers.new("section", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = c
    md.solver = "EXACT"
    return c


def ring_array(make, n, radius, z=0.0, start=0.0, parent=None):
    """Call ``make(i)`` n times and place each result on a circle of ``radius`` about Z."""
    out = []
    for i in range(n):
        a = start + 2 * math.pi * i / n
        ob = make(i)
        ob.location = (radius * math.cos(a), radius * math.sin(a), z)
        ob.rotation_euler[2] = a
        if parent is not None:
            ob.parent = parent
        out.append(ob)
    return out


def import_obj(path, name, mat=None, scale=0.001, parent=None, smooth_angle=60, subdiv=0):
    """Import one OBJ (BodyParts3D element files are in mm, Z up) as a single mesh object."""
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=path, forward_axis="Y", up_axis="Z")
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    if len(new) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in new:
            o.select_set(True)
        bpy.context.view_layer.objects.active = new[0]
        bpy.ops.object.join()
    ob = new[0]
    ob.name = name
    me = ob.data
    me.transform(Matrix.Scale(scale, 4))
    if mat is not None:
        me.materials.clear()
        me.materials.append(mat)
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    except Exception:
        pass
    if subdiv:
        md = ob.modifiers.new("subd", "SUBSURF")
        md.levels = subdiv
        md.render_levels = subdiv
    ob["ghost"] = 0.0
    ob["hl"] = 0.0
    if parent is not None:
        ob.parent = parent
    return ob


def instance(src, name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, scale=None):
    """A linked duplicate of ``src`` (shares its mesh: cheap for hundreds of rods, vanes or plates)."""
    ob = bpy.data.objects.new(name, src.data)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if scale is not None:
        ob.scale = scale
    ob["ghost"] = 0.0
    ob["hl"] = 0.0
    if parent is not None:
        ob.parent = parent
    return ob


def mesh_bounds(ob):
    vs = [v.co for v in ob.data.vertices]
    mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    return mn, mx


def recenter(ob, where="center"):
    """Move the mesh so its bbox center (or bottom center, ``where='bottom'``) is at the object origin."""
    mn, mx = mesh_bounds(ob)
    c = (mn + mx) / 2
    if where == "bottom":
        c.z = mn.z
    ob.data.transform(Matrix.Translation(-c))
    return c


# ---------------------------------------------------------------------------------------- assemblies

class Comp:
    def __init__(self, name, root, label, role, explode, order, grade, note=""):
        self.name, self.root, self.label, self.role = name, root, label, role
        self.explode, self.order, self.grade, self.note = Vector(explode), order, grade, note
        self.home = root.location.copy()

    def objects(self):
        out = []

        def rec(o):
            if o.type in ("MESH", "CURVE") and not o.get("is_cutter"):
                out.append(o)
            for c in o.children:
                rec(c)
        rec(self.root)
        return out


class Asm:
    """A registry of components. Each component is an empty with mesh children."""

    def __init__(self, part_id, title):
        self.part_id, self.title = part_id, title
        self.comps = []
        self.anchor = None

    def comp(self, name, label, role="context", explode=(0, 0, 0), order=0, grade="D", note="", loc=(0, 0, 0)):
        root = empty("C_" + name, loc)
        c = Comp(name, root, label, role, explode, order, grade, note)
        self.comps.append(c)
        if role == "anchor":
            self.anchor = c
        return c

    def orient(self, rot=(0, 0, 0), loc=(0, 0, 0)):
        """Parent every component to one rotated root, so explode vectors stay in the build frame."""
        r = empty("ASM_ROOT", loc)
        r.rotation_euler = rot
        for c in self.comps:
            c.root.parent = r
        bpy.context.view_layer.update()
        self.root = r
        return r

    def all_objects(self):
        return [o for c in self.comps for o in c.objects()]

    def anchor_objects(self):
        return self.anchor.objects()

    def bounds(self, comps=None):
        comps = comps or self.comps
        bpy.context.view_layer.update()
        pts = []
        for c in comps:
            for o in c.objects():
                for v in o.bound_box:
                    pts.append(o.matrix_world @ Vector(v))
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        return mn, mx

    def set_exploded(self, frac=1.0):
        for c in self.comps:
            c.root.location = c.home + c.explode * frac


def key_prop(objs, prop, value, frame):
    for o in objs:
        o[prop] = value
        o.keyframe_insert(f'["{prop}"]', frame=frame)


def key_loc(obj, loc, frame):
    obj.location = loc
    obj.keyframe_insert("location", frame=frame)


def ease_all():
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in _fcurves(ad.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.easing = "AUTO"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"


def _fcurves(action):
    fcs = getattr(action, "fcurves", None)
    if fcs is not None:
        return list(fcs)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


# --------------------------------------------------------------------------------------------- camera

def camera(lens=50, clip=(0.005, 500)):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.clip_start, cd.clip_end = clip
    cd.sensor_width = 36
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    tgt = empty("cam_target")
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam, tgt


def cam_key(cam, tgt, frame, loc, target, lens=None):
    cam.location = loc
    cam.keyframe_insert("location", frame=frame)
    tgt.location = target
    tgt.keyframe_insert("location", frame=frame)
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=frame)


def orbit_point(center, dist, az_deg, el_deg):
    az, el = math.radians(az_deg), math.radians(el_deg)
    c = Vector(center)
    return c + Vector((dist * math.cos(el) * math.cos(az), dist * math.cos(el) * math.sin(az), dist * math.sin(el)))


def frame_dist(radius, lens, aspect=16 / 9, fill=0.8):
    """Distance at which a sphere of ``radius`` fills ``fill`` of the frame height."""
    sensor_h = 36 / aspect
    half = math.atan((sensor_h / 2) / lens)
    return radius / (math.tan(half) * fill)


def fit_dist(points, center, az, el, lens, fill=0.85, aspect=16 / 9, fill_x=1.0):
    """Camera distance (orbit at az/el around ``center``) at which every point fits inside ``fill`` of the frame
    (``fill * fill_x`` across)."""
    c = Vector(center)
    fwd = (c - orbit_point(c, 1.0, az, el)).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(fwd).normalized()
    tx = (36 / 2) / lens
    ty = tx / aspect
    lo, hi = 1e-3, 1e4
    for _ in range(60):
        d = (lo * hi) ** 0.5
        cam = c - fwd * d
        ok = True
        for p in points:
            v = Vector(p) - cam
            z = v.dot(fwd)
            if z <= 1e-6 or abs(v.dot(right) / z) > tx * fill * fill_x or abs(v.dot(up) / z) > ty * fill:
                ok = False
                break
        if ok:
            hi = d
        else:
            lo = d
    return hi


def bbox_points(objs):
    bpy.context.view_layer.update()
    return [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]


# ----------------------------------------------------------------------------------------- visibility

def _sample_surface(objs, n, seed=0):
    """Area-weighted points (local coords) and normals on the evaluated meshes of ``objs``."""
    rnd = random.Random(seed)
    dg = bpy.context.evaluated_depsgraph_get()
    tris = []
    for o in objs:
        eo = o.evaluated_get(dg)
        me = eo.to_mesh()
        me.calc_loop_triangles()
        for t in me.loop_triangles:
            a, b, c = (me.vertices[i].co.copy() for i in t.vertices)
            area = ((b - a).cross(c - a)).length / 2
            if area > 0:
                tris.append((o, a, b, c, area))
        eo.to_mesh_clear()
    tot = sum(t[4] for t in tris)
    cum, acc = [], 0.0
    for t in tris:
        acc += t[4]
        cum.append(acc)
    out = []
    import bisect
    for _ in range(n):
        u = rnd.random() * tot
        o, a, b, c, _a = tris[min(bisect.bisect_left(cum, u), len(tris) - 1)]
        r1, r2 = rnd.random(), rnd.random()
        if r1 + r2 > 1:
            r1, r2 = 1 - r1, 1 - r2
        p = a + (b - a) * r1 + (c - a) * r2
        nrm = (b - a).cross(c - a).normalized()
        out.append((o, p, nrm))
    return out


def _world_bvh(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    verts, polys = [], []
    for o in objs:
        eo = o.evaluated_get(dg)
        try:
            me = eo.to_mesh()
        except RuntimeError:
            continue
        if me is None:
            continue
        mw = eo.matrix_world
        base = len(verts)
        verts.extend(mw @ v.co for v in me.vertices)
        me.calc_loop_triangles()
        polys.extend(tuple(base + i for i in t.vertices) for t in me.loop_triangles)
        eo.to_mesh_clear()
    if not polys:
        return None
    return BVHTree.FromPolygons(verts, polys, all_triangles=True, epsilon=0.0)


def measure_visibility(anchor_objs, frames, n=1200, every=1):
    """Return [(frame, visible_fraction, in_frame_fraction, screen_area_fraction)] for each frame."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    cam = sc.camera
    # sample the part as it is at frame 1: whole. Sampling in whatever state setup left the scene in drew the old
    # P1 and P2 test samples from the part as the cut-up station had sectioned it (it was their last station).
    sc.frame_set(1)
    samples = _sample_surface(anchor_objs, n)
    anchor_set = set(anchor_objs)
    rows = []
    for f in frames[::every]:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        cam_eval = cam.evaluated_get(dg)
        origin = cam_eval.matrix_world.translation.copy()
        occ = [o for o in sc.objects if o.type in ("MESH", "CURVE") and o not in anchor_set
               and not o.hide_render and not o.get("is_cutter") and float(o.get("ghost", 0.0)) < 0.5
               and not o.get("no_occlude")]
        bvh_occ = _world_bvh(occ)
        bvh_self = _world_bvh(anchor_objs)
        n_front = n_vis = n_in = 0
        for (o, p, nrm) in samples:
            mw = o.evaluated_get(dg).matrix_world
            pw = mw @ p
            nw = (mw.to_3x3() @ nrm).normalized()
            d = pw - origin
            dist = d.length
            if dist <= 0:
                continue
            dn = d / dist
            if nw.dot(dn) >= 0:  # back-facing sample
                continue
            hit = bvh_self.ray_cast(origin, dn, dist * 1.0001) if bvh_self else (None,)
            if hit[0] is not None and (hit[0] - pw).length > max(1e-5, dist * 1e-4):
                continue  # hidden by the anchor itself
            n_front += 1
            ndc = world_to_camera_view(sc, cam_eval, pw)
            if not (0 <= ndc.x <= 1 and 0 <= ndc.y <= 1 and ndc.z > 0):
                continue
            n_in += 1
            if bvh_occ is not None:
                h = bvh_occ.ray_cast(origin, dn, dist * (1 - 1e-4))
                if h[0] is not None:
                    continue
            n_vis += 1
        area = screen_area(anchor_objs, cam_eval, dg)
        cen = sum((o.evaluated_get(dg).matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8)
                   for o in anchor_objs), Vector()) / len(anchor_objs)
        pc = world_to_camera_view(sc, cam_eval, cen)
        rows.append((f, n_vis / max(n_front, 1), n_in / max(n_front, 1), area, pc.x, 1 - pc.y))
    return rows


def screen_area(objs, cam_eval, dg):
    """Fraction of the frame covered by the anchor's projected bounding box (a size check, not exact)."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    xs, ys = [], []
    for o in objs:
        eo = o.evaluated_get(dg)
        for v in eo.bound_box:
            c = world_to_camera_view(sc, cam_eval, eo.matrix_world @ Vector(v))
            if c.z > 0:
                xs.append(min(max(c.x, 0), 1))
                ys.append(min(max(c.y, 0), 1))
    if not xs:
        return 0.0
    return (max(xs) - min(xs)) * (max(ys) - min(ys))


def project(points):
    """Project world points to normalized frame coords (x right, y down) for 2-D labels."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    cam_eval = sc.camera.evaluated_get(dg)
    out = []
    for p in points:
        c = world_to_camera_view(sc, cam_eval, Vector(p))
        out.append((c.x, 1 - c.y, c.z))
    return out


def comp_center(c):
    bpy.context.view_layer.update()
    pts = []
    for o in c.objects():
        for v in o.bound_box:
            pts.append(o.matrix_world @ Vector(v))
    if not pts:
        return c.root.matrix_world.translation.copy()
    return sum(pts, Vector()) / len(pts)
