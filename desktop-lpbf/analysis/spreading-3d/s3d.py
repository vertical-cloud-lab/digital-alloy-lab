"""FT-1 powder spreading in 3D at real particle size, layer after layer, on one GPU (Chrono DEM-Engine 3.2; issue 502).

A strip of FT-1's bed along the recoat stroke: x along the stroke, y across (W wide, closed by frictionless,
non-cohesive mirror planes, as in #346's runs, because DEME has no periodic boundaries), z up, z = 0 at the land (the
well block's top, the powder plane). Along x, as drawn (ft_model.py T3 / Ø40):

    end land | overflow slot | land | piston gap | build plate (Lp) | piston gap | land | overflow slot | end land

The plate starts one layer (dz) below the land and steps down by dz after every layer, carrying the powder on it.
Powder buried more than ~2.5 D50 under the surface is frozen onto the plate (it then moves with the plate and costs
no integration), and powder in the overflow slots and piston gaps is counted and removed after each layer.

Tools (--tool): cord (FT-1's 3 mm silicone cord in its clamp), steel (rigid 1 mm blade, square edge), rubber
(2 mm rubber blade: rubber's contact stiffness and friction, rigid shape), brush (3 staggered rows of 60 um bundles,
#346's geometry), roller (Ø10 mm, counter-rotating). Feeds (--feed): pile (a heap laid ahead of the tool), sheet
(the hopper's sheet as #346's real-size slit lays it: ~0.95 mm tall at ~0.5 solid), doser (a narrow line heap, as
the powder-doser line lays it), chamber (a dose chamber in the land whose floor rises each layer, PR 474), two-sided
(the dose alternates sides and the tool spreads on every pass). The tool's motion is prescribed in-kernel (DEME
family velocities), so the host only syncs for frames and phase changes.

    python s3d.py run  --case NAME [--key value ...]    # the GPU part; writes $S3D_WORK/<NAME>/
    python s3d.py prep --case NAME [...]                 # just the initial packing (CPU), to check counts
    python s3d.py list                                   # the named matrices (see matrix.py)

Outputs per case: meta.json, layer_<k>.npz (every particle after layer k: x y z r family dose), frames/f_<k>_<i>.npz
during the strokes of the layers in --frame-layers, force.tsv (tool force during each stroke), layers.tsv (counts:
added, laid, overflow, gap, thrown, frozen), progress.tsv, wall.json. post.py turns them into the per-layer numbers.
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GPU = os.path.normpath(os.path.join(HERE, "..", "powder", "deposit", "gpu"))
for p in (GPU, os.path.dirname(GPU)):
    if p not in sys.path:
        sys.path.insert(0, p)
import deme_common as dc  # noqa: E402
import dem  # noqa: E402

WORK = os.environ.get("S3D_WORK", "/tmp/s3d")
LOTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "feedstock-mechanisms", "data", "al-lots-psd"))

# ------------------------------------------------------------------ families ---------------------------------------
F_DOSE0, NDOSE = 0, 48            # dose k -> family k (dynamic powder)
F_FROZEN, F_FROZEN_STEP = 60, 61   # powder frozen onto the plate (and the substrate bumps); stepping down
F_PLATE, F_PLATE_STEP = 62, 63
F_LAND, F_MIRROR = 64, 65
F_TOOL, F_TOOL_FWD, F_TOOL_BWD = 66, 67, 68
F_CLAMP, F_CLAMP_FWD, F_CLAMP_BWD = 69, 70, 71
F_FLOOR, F_FLOOR_UP = 72, 73       # dose chamber's floor
F_CHFROZEN, F_CHFROZEN_UP = 74, 75  # powder deep in the chamber, riding the floor
F_PURGE = 76
F_GONE = 77                       # removed: fixed, touching nothing (DEME's PurgeFamily would renumber owners)
WALLS = (F_PLATE, F_PLATE_STEP, F_LAND, F_MIRROR, F_TOOL, F_TOOL_FWD, F_TOOL_BWD, F_CLAMP, F_CLAMP_FWD,
         F_CLAMP_BWD, F_FLOOR, F_FLOOR_UP)
STILLS = (F_FROZEN, F_FROZEN_STEP, F_CHFROZEN, F_CHFROZEN_UP)

# ------------------------------------------------------------------ the beds (ft_model.py) ------------------------
BEDS = {
    # Lp: plate length along the stroke; pg: piston gap (bore - plate) / 2; land: plate edge to overflow slot
    # (2 mm past the plate's end, the gap included); ovf: slot width; Lend: block beyond the slot (truncated)
    # cad/geometry.json (fab/parts.py MK-24 and MK-03 cut to the strip): T3 plate 112, upstream land 11.9 (block from
    # x -12), slot x 114-119, block to x 124; Ø40 plate 39.8, upstream land 20.0 (from x -20.1), slot 41.9-48.9, to 59.9
    "t3": dict(Lp=112.0e-3, pg=0.1e-3, land=2.0e-3, ovf=5.0e-3, ovf_depth=3.0e-3, Lend=5.0e-3, x_block=-12.0e-3),
    "d40": dict(Lp=39.8e-3, pg=0.1e-3, land=2.1e-3, ovf=7.0e-3, ovf_depth=3.0e-3, Lend=11.0e-3, x_block=-20.1e-3),
    # a shortened plate for the many-layer matrix: same lands and slots as the T3
    "sec": dict(Lp=12.0e-3, pg=0.1e-3, land=2.0e-3, ovf=5.0e-3, ovf_depth=1.0e-3, Lend=1.5e-3, x_block=None),
}

DEFAULTS = dict(
    bed="sec", Lp=None, W=0.5e-3, dz=30e-6, layers=10, lift=0.0,     # lift: tool's edge above the land
    tool="cord", feed="pile", v=0.040, v_ret=0.104, ret="teleport",  # ftctl: spread 40 mm/s, return 104 mm/s
    dose_factor=2.0, psd="spec", gamma_w=1.0, mu_pp=dem.MU_PP, mu_pw=dem.MU_PW, mu_r=0.2, E=1.0e6,
    roller_r=5.0e-3, roller_ratio=1.0,       # counter-rotating: surface speed = ratio x v, bottom moving forward
    chamber_len=None, chamber_land=4.0e-3, fill_phi=0.45, ch_freeze=0.2e-3, ch_reserve=0.3e-3, t_settle_ch=0.03, sheet_h=0.95e-3, sheet_phi=0.50, pile_phi=0.42,
    seed=1, frame_dt=5.0e-3, frame_layers="0,9", t_settle=5.0e-3, t_step=4.0e-3, freeze_d50=2.5,
    bumps=True, cohesive_walls=True, cad=True, top=3.6e-3, bin=1.0e-4,      # cad: FT-1's cord and clamp (and, on t3/d40, block and plate) from cad/
    cad_bed=False,       # the CAD's land and plate meshes on t3/d40 (their long triangles cost; the procedural
                         # walls have the same dimensions, from cad/geometry.json, and refine splits them)
    dcap=0.15,           # the cord's and roller's overlap cap (x the sphere's radius): see deme_common.JKR_MODEL
    max_frames=0,        # benchmark: stop after this many frames of the first stroke (0: run every layer)
    refine=0.0,          # > 0: split the procedural walls' faces into quads no longer than this (m)
    dt_fac=0.20,         # time step as a fraction of the smallest sphere's Rayleigh time. 0.1 for the reruns of the
                         # cases that diverged at 0.2 (17 Dec: roller, cord at 20 um, cord on the chamber): the SDS
                         # rolling spring and damper's explicit numbers for a 20 um sphere drop from 1.3/1.8 to 0.3/0.9
)


def config(name, over=None):
    """A case name is free text; its settings come from --key value overrides (matrix.py writes them)."""
    c = dict(DEFAULTS)
    c.update(over or {})
    b = BEDS[c["bed"]]
    for k, v in b.items():
        c.setdefault(k, v)
        if c.get(k) is None:
            c[k] = v
    if c["Lp"] is None:
        c["Lp"] = b["Lp"]
    c["name"] = name
    return c


# ------------------------------------------------------------------ powder -----------------------------------------
def lot_diameters(lot, sieve=True):
    """A lab lot's measured particles (sem_psd.py: included particles' sphere-equivalent diameters, by number).
    sieve: keep 20-63 um, as a -63 um sieve and the fines a classifier takes out would leave."""
    import csv
    rows = list(csv.DictReader(open(os.path.join(LOTS, lot, "particles.csv"))))
    d = np.array([float(r["d_sphere_um"]) for r in rows if r["included"] == "True" and r["d_sphere_um"]]) * 1e-6
    return d[(d >= 20e-6) & (d <= 63e-6)] if sieve else d[d >= 10e-6]


def sample_psd(psd, n, seed):
    rng = np.random.default_rng(seed)
    if psd == "spec":                                       # #346: volume log-normal D50 37 um, s 0.32, 20-75 um
        return dem.sample_diameters(n, 1.0, seed=seed)
    if psd == "c2063":                                      # the same lot sieved 20-63 um (commercial cut)
        mu_n = math.log(dem.D50_V) - 3 * dem.SIG ** 2
        out = np.empty(0)
        while out.size < n:
            d = np.exp(rng.normal(mu_n, dem.SIG, 2 * n))
            out = np.concatenate([out, d[(d >= 20e-6) & (d <= 63e-6)]])
        return out[:n]
    if psd == "ref501":                                     # issue 501's alsi10mg_ref (posterior_v1.json): volume
        mu_n = math.log(42e-6) - 3 * 0.30 ** 2              # log-normal through the vendors' D10/D50/D90, D50v 42 um,
        out = np.empty(0)                                   # sigma 0.30, cut 15-75 um (count D50 32 um)
        while out.size < n:
            d = np.exp(rng.normal(mu_n, 0.30, 2 * n))
            out = np.concatenate([out, d[(d >= 15e-6) & (d <= 75e-6)]])
        return out[:n]
    if psd.startswith("lot:") or psd.startswith("lotraw:"):
        base = lot_diameters(psd.split(":", 1)[1], sieve=psd.startswith("lot:"))
        d = rng.choice(base, n) * np.exp(rng.normal(0, 0.02, n))   # bootstrap with 2 % jitter
        lo, hi = (20e-6, 63e-6) if psd.startswith("lot:") else (10e-6, base.max())
        return np.clip(d, lo, hi)
    raise ValueError(psd)


def psd_range(psd):
    if psd == "spec":
        return dem.D_LO, dem.D_HI
    if psd == "c2063" or psd.startswith("lot:"):
        return 20e-6, 63e-6
    if psd == "ref501":
        return 15e-6, 75e-6
    base = lot_diameters(psd.split(":", 1)[1], sieve=False)
    return 10e-6, float(base.max())


def classes(psd, nbins=48):
    lo, hi = psd_range(psd)
    e = np.geomspace(lo * 0.999, hi * 1.001, nbins + 1)
    return np.sqrt(e[:-1] * e[1:]), e


def snap(d, centers, edges):
    return centers[np.clip(np.searchsorted(edges, d, side="right") - 1, 0, len(centers) - 1)]


def mean_volume(psd):
    d = sample_psd(psd, 100000, 99)
    return float(np.mean(np.pi / 6 * d ** 3))


def timestep(c):
    lo, _ = psd_range(c["psd"])
    return float(c["dt_fac"]) * dem.rayleigh(0.5 * lo, c["E"])


# ------------------------------------------------------------------ geometry ---------------------------------------
def tool_front(c):
    """How far the tool reaches ahead of its reference point (its lowest spreading point), for placing doses."""
    # the cord's clamp (MK-28c / MK-08c, cad/) reaches 2.0 mm ahead of the cord's axis from z 1.5 mm up, further than
    # the cord (1.5 mm): a dose packed from 1.5 mm overlapped it and blew up at the start (17 Dec benchmarks)
    return {"cord": 2.05e-3, "roller": c["roller_r"], "steel": 0.0, "rubber": 0.0, "brush": 0.15e-3}[c["tool"]]


def tool_back(c):
    """How far the tool (and its holder) reaches behind its reference point."""
    return {"cord": 2.05e-3, "roller": c["roller_r"], "steel": 1.0e-3, "rubber": 2.0e-3, "brush": 0.6e-3}[c["tool"]]


def dose_geom(c):
    """(shape, packing, height, length) of the dose as laid: pile and two-sided a block, sheet the hopper's sheet,
    doser a 35-degree triangular line heap."""
    A = dose_area(c)
    feed = c["feed"]
    if feed == "sheet":
        return "box", c["sheet_phi"], c["sheet_h"], A / c["sheet_phi"] / c["sheet_h"]
    if feed == "doser":
        phi = c["pile_phi"]
        h = math.sqrt(A / phi * math.tan(math.radians(35)))
        return "tri", phi, h, 2 * h / math.tan(math.radians(35))
    phi = c["pile_phi"]
    h = min(1.2e-3, max(0.25e-3, math.sqrt(A / phi / 2.5)))
    return "box", phi, h, A / phi / h


def layout(c):
    """x positions (m) of the strip's features; the plate runs from 0 to Lp, the stroke goes +x.
    one-sided feeds: [end land: tool parked, dose ahead of it] gap plate gap [land] [slot] [end land]
    chamber:         [end land: tool] [chamber] [4 mm land] gap plate gap [land] [slot] [end land]
    two-sided:       [end land] [slot] [land: dose] gap plate gap [land: dose] [slot] [end land]"""
    Lp, pg, land, ovf, Lend = c["Lp"], c["pg"], c["land"], c["ovf"], c["Lend"]
    fr, bk = tool_front(c) + 0.06e-3, tool_back(c) + 0.3e-3
    shape, phi, h, L = dose_geom(c) if c["feed"] != "chamber" else ("box", 0, 0, 0)
    Ld = 1.9 * L + 0.4e-3                                   # length the dose is packed over (RSA, then it settles)
    g = dict(Lp=Lp, pg=pg, dose_shape=shape, dose_h=h, dose_L=L, dose_Lpack=Ld)
    g["xr_land"] = (Lp + pg, Lp + land)
    g["xr_ovf"] = (Lp + land, Lp + land + ovf)
    g["x_end"] = g["xr_ovf"][1] - 0.5e-3                    # the stroke ends with the tool's edge over the slot
    g["x_max"] = g["xr_ovf"][1] + Lend
    g["xl_ovf"] = None
    if c["feed"] == "chamber":
        Lc = c["chamber_len"] or 0.75 * Lp                  # the Ø40's 30 mm chamber for its 40 mm plate
        g["xl_land"] = (-c["chamber_land"], -pg)
        g["chamber"] = (-c["chamber_land"] - Lc, -c["chamber_land"])
        g["x_park"] = g["chamber"][0] - fr - 0.1e-3
        g["x_min"] = g["x_park"] - bk
    elif c["feed"] == "two-sided":
        La = max(land, Ld + pg + 0.2e-3)                     # the dose has to land between plate and slot
        g["xl_land"] = (-La, -pg)
        g["xr_land"] = (Lp + pg, Lp + La)
        g["xr_ovf"] = (Lp + La, Lp + La + ovf)
        g["xl_ovf"] = (-La - ovf, -La)
        g["x_park"] = g["xl_ovf"][0] - fr - 0.1e-3
        g["x_min"] = g["x_park"] - bk
        g["x_end"] = g["xr_ovf"][1] + bk                     # forward strokes end past the right slot ...
        g["x_max"] = g["x_end"] + fr + 0.2e-3
        g["x_end_l"] = g["x_park"]                           # ... and backward ones past the left slot
        g["dose_l"] = (-La + 0.1e-3, -pg - 0.1e-3)
        g["dose_r"] = (Lp + pg + 0.1e-3, Lp + La - 0.1e-3)
    else:
        x0 = c.get("x_block") or (-pg - fr - Ld - bk - 0.4e-3)   # one long upstream land, no slot upstream
        g["xl_land"] = (x0, -pg)
        g["x_min"] = x0
        g["x_park"] = g["x_min"] + bk
    return g


def tool_solids(c, x0, z0, y0, y1, top):
    """(analytic cylinders, convex solids for the tool mesh, solids for the clamp/holder mesh), positions about the
    tool's reference point (its lowest spreading point) at (x0, z0)."""
    t = c["tool"]
    cyl, tool, holder = [], [], []
    if t == "cord":
        R = 1.5e-3
        cyl.append((x0, z0 + R, R, "cord"))
        # MK clamp: 3.91 mm thick about the cord, its plates down to the cord's center line (fab: z 1.5-10.5)
        holder.append(dc.box(x0 - 1.955e-3, x0 + 1.955e-3, y0, y1, z0 + R, top))
    elif t in ("steel", "rubber"):
        th = 1.0e-3 if t == "steel" else 2.0e-3
        tool.append(dc.box(x0 - th, x0, y0, y1, z0, top))
    elif t == "brush":
        pitch, rb = 120e-6, 30e-6
        for row, dx in enumerate((0.0, -0.15e-3, -0.30e-3)):
            for y in np.arange(0.0, y1 - y0, pitch) + y0 + (row % 2) * pitch / 2:
                tool.append(dc.prism_ngon(x0 + dx, y, rb, z0, top))
        holder.append(dc.box(x0 - 0.6e-3, x0 + 0.15e-3, y0, y1, z0 + 3.0e-3, top))
    elif t == "roller":
        R = c["roller_r"]
        cyl.append((x0, z0 + R, R, "roller"))
    else:
        raise ValueError(t)
    return cyl, tool, holder


CAD = os.path.join(HERE, "cad")


def refined(solid, h):
    """An 8-corner hexahedron (dc.box) as (vertices, quad faces) with every face split into quads no longer than h:
    DEME bins a triangle into every bin its box touches, so a 100 mm face is costly; small ones are not."""
    if not h or h <= 0:
        return solid
    v0 = np.asarray(solid, float)
    lo, hi = v0.min(axis=0), v0.max(axis=0)
    verts, faces, index = [], [], {}

    def vid(p):
        key = tuple(np.round(p, 12))
        if key not in index:
            index[key] = len(verts)
            verts.append(p)
        return index[key]
    for ax in range(3):
        a, b = [i for i in range(3) if i != ax]
        na = max(1, int(math.ceil((hi[a] - lo[a]) / h)))
        nb = max(1, int(math.ceil((hi[b] - lo[b]) / h)))
        ga = np.linspace(lo[a], hi[a], na + 1)
        gb = np.linspace(lo[b], hi[b], nb + 1)
        for side in (lo[ax], hi[ax]):
            for i in range(na):
                for j in range(nb):
                    quad = []
                    for (ia, jb) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                        p = np.zeros(3)
                        p[ax], p[a], p[b] = side, ga[ia], gb[jb]
                        quad.append(vid(p))
                    faces.append(quad)
    return np.array(verts), faces


def obj_shells(path):
    """One patch id per triangle: the closed shell it belongs to (union-find over shared vertices)."""
    faces = []
    for ln in open(path):
        if ln.startswith("f "):
            faces.append([int(t.split("/")[0]) for t in ln.split()[1:]])
    par = {}

    def find(a):
        while par.setdefault(a, a) != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for f in faces:
        for v in f[1:]:
            ra, rb = find(f[0]), find(v)
            if ra != rb:
                par[ra] = rb
    roots = {}
    return [roots.setdefault(find(f[0]), len(roots)) for f in faces]


def add_obj(solver, path, material, family, pos):
    """A rigid mesh from cad/ (meters, its own origin), one patch per closed shell, placed at pos."""
    m = solver.AddWavefrontMeshObject(path, material)
    part = obj_shells(path)
    if len(set(part)) > 1:
        m.SetPatchIDs(part)
    m.SetMass(1.0e3)
    m.SetMOI([1.0e3, 1.0e3, 1.0e3])
    m.SetFamily(family)
    m.SetInitPos([float(p) for p in pos])
    return m


def land_solids(c, g, y0, y1, depth):
    """Fixed block: lands, slot floors, bore walls (the faces at x = -pg and Lp + pg), from z = 0 down to -depth."""
    zb = -depth
    s = []
    if g.get("chamber"):
        s.append(dc.box(g["x_min"] - 1e-3, g["chamber"][0], y0, y1, zb, 0.0))
        s.append(dc.box(g["chamber"][1], g["xl_land"][1], y0, y1, zb, 0.0))
    elif g["xl_ovf"]:
        s.append(dc.box(g["x_min"] - 1e-3, g["xl_ovf"][0], y0, y1, zb, 0.0))
        s.append(dc.box(g["xl_ovf"][0], g["xl_ovf"][1], y0, y1, zb, -c["ovf_depth"]))
        s.append(dc.box(g["xl_land"][0], g["xl_land"][1], y0, y1, zb, 0.0))
    else:
        s.append(dc.box(g["x_min"] - 1e-3, g["xl_land"][1], y0, y1, zb, 0.0))
    s.append(dc.box(g["xr_land"][0], g["xr_land"][1], y0, y1, zb, 0.0))
    s.append(dc.box(g["xr_ovf"][0], g["xr_ovf"][1], y0, y1, zb, -c["ovf_depth"]))
    s.append(dc.box(g["xr_ovf"][1], g["x_max"] + 1e-3, y0, y1, zb, 0.0))
    return [b for b in s if b[7][0] - b[0][0] > 1e-9]


# ------------------------------------------------------------------ doses ------------------------------------------
def dose_area(c):
    """Solid per unit width a stroke must bring: dose factor x half-packed layer x plate length (budget.py's basis)."""
    return c["dose_factor"] * 0.5 * c["dz"] * c["Lp"]


def pack_dose(c, k, x_from, x_to, W, z_floor=0.0, avoid=None):
    """Particles of dose k packed between x_from and x_to (any order) on the floor z_floor: positions, diameters.
    RSA reaches ~0.33 solid, so the dose is packed over a longer, taller region than it settles into."""
    A = dose_area(c)
    vm = mean_volume(c["psd"])
    shape, phi, h, L = dose_geom(c)
    n = int(A * W / vm) + 20
    cen, edg = classes(c["psd"])
    d = snap(sample_psd(c["psd"], n, seed=1000 * c["seed"] + k), cen, edg)
    xs = sorted([x_from, x_to])
    hh = h * 1.35 + 0.05e-3
    xm = 0.5 * (xs[0] + xs[1])

    def inside(P, r):
        ok = (P[:, 2] - r > z_floor + 1e-6) & (P[:, 1] > 1.001 * r) & (P[:, 1] < W - 1.001 * r)
        if shape == "tri":
            ok &= P[:, 2] + r < z_floor + hh * (1 - np.abs(P[:, 0] - xm) / (0.5 * (xs[1] - xs[0])))
        if avoid is not None:
            ok &= avoid(P, r)
        return ok

    zt = z_floor + hh + (0.3e-3 if shape == "box" else 0.05e-3)
    pos, dia = dc.rsa_pack(inside, (xs[0], xs[1], 0.0, W, z_floor, zt), d, seed=7 + 31 * k, tries=60)
    return pos, dia


def make_avoid(P0, r0):
    """inside()-style test that keeps new spheres off spheres already there (vectorized, KD-tree)."""
    if len(P0) == 0:
        return None
    from scipy.spatial import cKDTree
    tree = cKDTree(P0)
    rmax = float(np.max(r0))

    def avoid(P, r):
        r = np.broadcast_to(np.asarray(r, float), (len(P),))
        dd, idx = tree.query(P, k=16, distance_upper_bound=rmax + float(r.max()) + 1e-6)
        valid = idx < len(P0)
        rr = np.where(valid, r0[np.minimum(idx, len(P0) - 1)], 0.0)
        return ~np.any(valid & (dd < (rr + r[:, None]) * 1.002), axis=1)
    return avoid


def substrate_bumps(c, W, seed=1):
    """#346's rough last layer on the bare plate: fixed 30 um spheres on 35 % of it, 10 um proud of the plate."""
    D, Z, cover = 30e-6, -5e-6, 0.35
    rb = D / 2
    rc = math.sqrt(rb ** 2 - Z ** 2)
    Lp = c["Lp"]
    n = int(cover * Lp * W / (math.pi * rc ** 2))
    inside = lambda P, r: np.ones(len(P), bool)  # noqa: E731
    P, _ = dc.rsa_pack(inside, (rb, Lp - rb, 0.0, W, 0.0, 1e-12), np.full(n, D), seed=seed, tries=60)
    return P[:, :2], D, Z


def dose_region(c, g, x_tool, fwd):
    """Where dose k is packed: ahead of the parked tool (one-sided feeds), or on the land between the plate and the
    slot the tool will cross next (two-sided)."""
    if c["feed"] == "two-sided":
        return g["dose_l"] if fwd else g["dose_r"]
    x0 = x_tool + tool_front(c) + 0.06e-3
    return (x0, x0 + g["dose_Lpack"])


# ------------------------------------------------------------------ run --------------------------------------------
def run(name, over, device=0):
    c = config(name, over)
    cdir = os.path.join(WORK, name)
    os.makedirs(os.path.join(cdir, "frames"), exist_ok=True)
    g = layout(c)
    W, dz, Lp = c["W"], c["dz"], c["Lp"]
    dt = timestep(c)
    gw = c["gamma_w"] * 1e-3
    gww = gw if c["cohesive_walls"] else 0.0
    use_cad_bed = c["cad_bed"] and c["bed"] in ("t3", "d40") and c["feed"] in ("pile", "sheet", "doser")
    use_cad_cord = c["cad"] and c["tool"] == "cord"
    cadkey = "d40" if c["bed"] == "d40" else "t3"
    depth = max(c["layers"] * dz + 1.6e-3, 6.6e-3 if use_cad_bed else 0.0)
    if g.get("chamber"):
        # the chamber's fill reaches its floor, ch_depth down: the catch floor (an infinite plane, depth - 0.5 mm
        # down) must stay below it, or the fill starts inside that plane (the 10-layer chambers blew up at the start)
        xa, xb = g["chamber"]
        h_step = dose_area(c) / (c["fill_phi"] * (xb - xa))
        depth = max(depth, c["layers"] * h_step + c["ch_reserve"] + 0.8e-3)
    top = c["top"]                       # lid; the tools' meshes may reach above it (nothing gets there)
    y0, y1 = -0.2e-3, W + 0.2e-3
    z_lift = c["lift"]
    frame_layers = {int(float(v)) for v in str(c["frame_layers"]).split(",") if v != ""}

    import deme
    solver = dc.make_solver([device])
    E = c["E"]
    models = {"powder": dem.model(E=E, gamma_w=gw, mu=c["mu_pp"], mu_r=c["mu_r"], l=1.0),
              "wall": dem.model(E=E, gamma_w=gww, mu=c["mu_pw"], mu_r=c["mu_r"], l=1.0),
              "cord": dem.model(E=max(3.0e6, E), gamma_w=gww, mu=0.6, mu_r=c["mu_r"], l=1.0),
              "rubber": dem.model(E=max(5.0e6, E), gamma_w=gww, mu=0.8, mu_r=c["mu_r"], l=1.0),
              "roller": dem.model(E=E, gamma_w=gww, mu=c["mu_pw"], mu_r=c["mu_r"], l=1.0),
              "lid": dem.model(E=E, gamma_w=0, mu=0, mu_r=0, l=1.0, cohesive=False)}
    table = dc.material_table(models, radii={"cord": 1.5e-3, "roller": c["roller_r"]},
                              caps={"cord": c["dcap"], "roller": c["dcap"]})
    mats = dc.load_materials(solver, table)
    cen, edg = classes(c["psd"])
    templates = [solver.LoadSphereType(dem.RHO * math.pi / 6 * d ** 3, d / 2, mats["powder"]) for d in cen]

    # --- walls
    if use_cad_bed:
        add_obj(solver, os.path.join(CAD, f"{cadkey}_land.obj"), mats["wall"], F_LAND, (0.0, 0.5 * W, 0.0))
        add_obj(solver, os.path.join(CAD, f"{cadkey}_plate.obj"), mats["wall"], F_PLATE, (0.0, 0.5 * W, -dz))
    else:
        land = dc.add_wall_mesh(solver, os.path.join(cdir, "land.obj"),
                                [refined(b, c["refine"]) for b in land_solids(c, g, y0, y1, depth)], mats["wall"], F_LAND)
        land.SetInitPos([0.0, 0.0, 0.0])
        plate = dc.add_wall_mesh(solver, os.path.join(cdir, "plate.obj"),
                                 [refined(dc.box(0.0, Lp, y0, y1, -depth, -dz), c["refine"])], mats["wall"], F_PLATE)
        plate.SetInitPos([0.0, 0.0, 0.0])
    if g.get("chamber"):
        xa, xb = g["chamber"]
        h_step = dose_area(c) / (c["fill_phi"] * (xb - xa))
        ch_depth = c["layers"] * h_step + c["ch_reserve"]
        floor = dc.add_wall_mesh(solver, os.path.join(cdir, "floor.obj"), [dc.box(xa, xb, y0, y1, -depth, -ch_depth)],
                                 mats["wall"], F_FLOOR)
        floor.SetInitPos([0.0, 0.0, 0.0])
        c["h_step"], c["ch_depth"] = h_step, ch_depth
    st = solver.AddExternalObject()
    st.AddPlane([0, 0, 0], [0, 1, 0], mats["lid"])
    st.AddPlane([0, W, 0], [0, -1, 0], mats["lid"])
    st.AddPlane([g["x_min"], 0, 0], [1, 0, 0], mats["wall"])
    st.AddPlane([g["x_max"], 0, 0], [-1, 0, 0], mats["wall"])
    st.AddPlane([0, 0, top], [0, 0, -1], mats["lid"])
    st.AddPlane([0, 0, -depth + 0.5e-3], [0, 0, 1], mats["lid"])          # catch floor under the gaps and slots
    st.SetMass(1e3)
    st.SetMOI([1e3, 1e3, 1e3])
    st.SetFamily(F_MIRROR)

    # --- tool: reference point at (x_park, lift)
    x_park = g["x_park"]
    cyls, tsol, hsol = tool_solids(c, 0.0, 0.0, y0, y1, top - 0.3e-3 - z_lift)
    trk_objs = []
    if use_cad_cord:                    # FT-1's cord and clamp as cut from the CAD (cad/README.md)
        cyls, hsol = [], []
        o = add_obj(solver, os.path.join(CAD, f"{cadkey}_cord.obj"), mats["cord"], F_TOOL, (x_park, 0.5 * W, z_lift))
        trk_objs.append(("cadcord", o, np.array([0.0, 0.5 * W, 0.0])))
        o = add_obj(solver, os.path.join(CAD, f"{cadkey}_clamp.obj"), mats["wall"], F_CLAMP,
                    (x_park, 0.5 * W, z_lift))
        trk_objs.append(("cadclamp", o, np.array([0.0, 0.5 * W, 0.0])))
    for (xc, zc, R, mat) in cyls:
        o = solver.AddExternalObject()
        o.AddCylinder([0, 0, 0], [0, 1, 0], R, mats[mat], True)
        o.SetInitPos([x_park + xc, 0.5 * W, z_lift + zc])
        o.SetMass(1e3)
        o.SetMOI([1e3, 1e3, 1e3])
        o.SetFamily(F_TOOL)
        trk_objs.append(("cyl", o, np.array([xc, 0.5 * W, zc])))
    if tsol:
        m = dc.add_wall_mesh(solver, os.path.join(cdir, "tool.obj"), tsol,
                             mats["rubber" if c["tool"] == "rubber" else "wall"], F_TOOL)
        m.SetInitPos([x_park, 0.0, z_lift])
        trk_objs.append(("tool", m, np.zeros(3)))
    if hsol:
        m = dc.add_wall_mesh(solver, os.path.join(cdir, "holder.obj"), hsol, mats["wall"], F_CLAMP)
        m.SetInitPos([x_park, 0.0, z_lift])
        trk_objs.append(("holder", m, np.zeros(3)))

    # --- powder: bumps (frozen), dose 0 (or the chamber's fill)
    rng_seed = c["seed"]
    if c["bumps"]:
        bxy, bd, bz = substrate_bumps(c, W, seed=rng_seed)
        bt = solver.LoadSphereType(dem.RHO * math.pi / 6 * bd ** 3, bd / 2, mats["powder"])
        bb = solver.AddClumps([bt] * len(bxy), np.c_[bxy, np.full(len(bxy), -dz + bz)].tolist())
        bb.SetFamily(F_FROZEN)
        n_bumps = len(bxy)
    else:
        n_bumps = 0
    t0 = time.time()
    if c["feed"] == "chamber":
        xa, xb = g["chamber"]
        # enough powder to stand one rise (h_step) above the land once settled at fill_phi; the random fill is
        # looser (0.27), so it starts taller and settles in t_settle_ch. (Filled at 0.36 to the land top only, it
        # settled to 0.43-0.45 and stood 0.18 mm low, and the first 2-3 rises lifted nothing above the land.)
        h_fill = c["ch_depth"] + c["h_step"]
        n = int((xb - xa) * h_fill * W * c["fill_phi"] / mean_volume(c["psd"])) + 50
        z_rsa = -c["ch_depth"] + h_fill * c["fill_phi"] / 0.27
        d = snap(sample_psd(c["psd"], n, seed=1000 * rng_seed), cen, edg)

        def inside(P, r):
            return (P[:, 1] > 1.001 * r) & (P[:, 1] < W - 1.001 * r) & (P[:, 0] - r > xa + 1e-6) & \
                (P[:, 0] + r < xb - 1e-6) & (P[:, 2] - r > -c["ch_depth"] + 1e-6)
        pos, dia = dc.rsa_pack(inside, (xa, xb, 0.0, W, -c["ch_depth"], z_rsa), d, seed=11, tries=60)
        c["ch_fill_n"], c["ch_z_rsa"] = int(len(pos)), z_rsa
        fam0 = F_DOSE0
    else:
        xa_, xb_ = dose_region(c, g, x_park, True)
        pos, dia = pack_dose(c, 0, xa_, xb_, W)
        fam0 = F_DOSE0
    cls = np.clip(np.searchsorted(edg, dia, side="right") - 1, 0, len(cen) - 1)
    batch = solver.AddClumps([templates[i] for i in cls], pos.tolist())
    batch.SetFamily(fam0)
    pack_s = time.time() - t0

    # --- motion: in-kernel family velocities
    v, vr = c["v"], (c["v"] if c["feed"] == "two-sided" else c["v_ret"])
    w_roll = -c["roller_ratio"] * v / c["roller_r"]          # bottom surface moving forward (counter-rotating)
    for f in (F_TOOL, F_CLAMP, F_PLATE, F_LAND, F_MIRROR, F_FLOOR, F_FROZEN, F_CHFROZEN, F_GONE, F_PURGE):
        solver.SetFamilyFixed(f)
    for f in list(range(0, F_GONE + 1)):
        solver.DisableContactBetweenFamilies(F_GONE, f)
    for f in (F_TOOL_FWD, F_CLAMP_FWD):
        solver.SetFamilyPrescribedLinVel(f, f"{v:.9g}", "0", "0")
        solver.SetFamilyPrescribedAngVel(f, "0", f"{w_roll:.9g}" if f == F_TOOL_FWD and c["tool"] == "roller"
                                         else "0", "0")
    for f in (F_TOOL_BWD, F_CLAMP_BWD):
        solver.SetFamilyPrescribedLinVel(f, f"{-vr:.9g}", "0", "0")
        solver.SetFamilyPrescribedAngVel(f, "0", f"{-w_roll:.9g}" if f == F_TOOL_BWD and c["tool"] == "roller"
                                         else "0", "0")
    v_step = dz / c["t_step"]
    for f in (F_PLATE_STEP, F_FROZEN_STEP):
        solver.SetFamilyPrescribedLinVel(f, "0", "0", f"{-v_step:.9g}")
        solver.SetFamilyPrescribedAngVel(f, "0", "0", "0")
    if g.get("chamber"):
        v_up = c["h_step"] / c["t_step"]
        for f in (F_FLOOR_UP, F_CHFROZEN_UP):
            solver.SetFamilyPrescribedLinVel(f, "0", "0", f"{v_up:.9g}")
            solver.SetFamilyPrescribedAngVel(f, "0", "0", "0")
    # contacts: no wall-wall pairs (R* = 0 gives NaN in the force model), no frozen-frozen or frozen-wall pairs
    for i, fa in enumerate(WALLS + STILLS):
        for fb in (WALLS + STILLS)[i:]:
            solver.DisableContactBetweenFamilies(fa, fb)
    dpull = max(1.2277228507842888 * (0.5 * psd_range(c["psd"])[1] * t["p_g"] ** 2 / t["p_E"] ** 2) ** (1 / 3)
                for t in table.values())
    for f in range(F_DOSE0, F_DOSE0 + NDOSE):
        solver.SetFamilyExtraMargin(f, max(3 * dpull, 1e-9))
    solver.InstructBoxDomainDimension((g["x_min"] - 1.5e-3, g["x_max"] + 1.5e-3), (-0.3e-3, W + 0.3e-3),
                                      (-depth - 0.3e-3, top + 0.3e-3))
    # bins about 1.3 D_max: DEME's default here (a 1e6-bin target over this long, tall box) gave 0.24 mm bins, ~140
    # spheres in a full one, and contact detection 2x slower than #346's short strip
    if c["bin"] and float(c["bin"]) > 0:
        solver.SetInitBinSize(float(c["bin"]))
    solver.InstructBoxDomainBoundingBC("none", mats["lid"])
    solver.SetTimeStepSize(dt)
    solver.SetGravitationalAcceleration([0, 0, -dem.G])
    solver.SetMaxVelocity(1.0)
    solver.SetErrorOutVelocity(50.0)
    solver.SetExpandSafetyType("auto")
    solver.SetExpandSafetyAdder(0.2)
    solver.SetErrorOutAvgContacts(200)
    trk = [(k, solver.Track(o), off) for (k, o, off) in trk_objs]
    t_wall0 = time.time()
    solver.Initialize()
    t_init = time.time() - t_wall0

    meta = dict(c, geometry=g, dt=dt, n_bumps=n_bumps, n_dose0=len(pos), pack_s=pack_s, init_s=t_init,
                dose_area_m2=dose_area(c), engine="Chrono DEM-Engine " + getattr(deme, "__version__", "?"),
                classes_m=cen.tolist(), mirror="frictionless, non-cohesive planes at y = 0 and y = W")
    dc.write_json(os.path.join(cdir, "meta.json"), meta)
    print(f"{name}: {len(pos)} dose-0 particles + {n_bumps} bumps, dt {dt:.3e} s, init {t_init:.0f} s", flush=True)

    pg = open(os.path.join(cdir, "progress.tsv"), "w")
    pg.write("layer\tphase\tsim_t\twall_s\tn_owners\tn_contacts\n")
    ff = open(os.path.join(cdir, "force.tsv"), "w")
    ff.write("layer\tt_stroke\tx_tool\tFx\tFy\tFz\twall_s\n")
    lt = open(os.path.join(cdir, "layers.tsv"), "w")
    lt.write("layer\tn_added\tn_purged_ovf\tn_purged_gap\tn_frozen_total\tn_thrown_max\tt_sim\twall_s\n")
    sim_t = [0.0]

    def log(k, phase):
        pg.write(f"{k}\t{phase}\t{sim_t[0]:.5f}\t{time.time() - t_wall0:.1f}\t{solver.GetNumOwners()}\t"
                 f"{solver.GetNumContacts()}\n")
        pg.flush()

    def adv(T, sync=False):
        if T <= 0:
            return
        (solver.DoDynamicsThenSync if sync else solver.DoDynamics)(T)
        sim_t[0] += T

    def set_tool_family(which):
        f_t = {"still": F_TOOL, "fwd": F_TOOL_FWD, "bwd": F_TOOL_BWD}[which]
        f_c = {"still": F_CLAMP, "fwd": F_CLAMP_FWD, "bwd": F_CLAMP_BWD}[which]
        for fa in (F_TOOL, F_TOOL_FWD, F_TOOL_BWD):
            if fa != f_t:
                solver.ChangeFamily(fa, f_t)
        for fa in (F_CLAMP, F_CLAMP_FWD, F_CLAMP_BWD):
            if fa != f_c:
                solver.ChangeFamily(fa, f_c)

    def tool_pos():
        return np.asarray(trk[0][1].Pos(), float) - trk[0][2]

    def place_tool(x_ref):
        for (_, tr, off) in trk:
            tr.SetPos([float(x_ref + off[0]), float(off[1]), float(z_lift + off[2])])

    def state(full=True):
        n = solver.GetNumOwners()
        fam = np.asarray(solver.GetOwnerFamily(0, n), int)
        sel = np.flatnonzero((fam < F_DOSE0 + NDOSE) | np.isin(fam, (F_FROZEN, F_FROZEN_STEP, F_CHFROZEN,
                                                                      F_CHFROZEN_UP)))
        P = dc.as_xyz(solver.GetOwnerPosition(0, n))[sel]
        m = np.asarray(solver.GetOwnerMass(0, n), float)[sel]
        out = dict(x=P[:, 0], y=P[:, 1], z=P[:, 2], r=(3 * m / (4 * math.pi * dem.RHO)) ** (1 / 3), family=fam[sel])
        if full:
            V = dc.as_xyz(solver.GetOwnerVelocity(0, n))[sel]
            out.update(vx=V[:, 0], vy=V[:, 1], vz=V[:, 2])
        return out

    def save(path, s):
        np.savez_compressed(path, **{k: (np.asarray(a, np.float32) if k != "family" else np.asarray(a, np.int16))
                                     for k, a in s.items()})

    n_frozen = n_bumps
    if g.get("chamber"):
        # let the RSA fill (0.27 solid) settle in the chamber, then freeze all but its top ch_freeze: the stroke only
        # shears the top, and the deep powder (most of the chamber's ~2e5 spheres on a 1 mm strip) then rides the
        # floor without being integrated
        log(0, "chamber_settle_start")
        adv(c["t_settle_ch"], sync=True)
        xa, xb = g["chamber"]
        nch = solver.ChangeClumpFamily(F_CHFROZEN, (xa - 1e-4, xb + 1e-4), (-1.0, 1.0), (-1.0, -c["ch_freeze"]),
                                       set(range(F_DOSE0, F_DOSE0 + NDOSE)))
        log(0, "chamber_frozen")
        print(f"chamber: settled {c['t_settle_ch'] * 1e3:.0f} ms, froze {int(nch)} spheres below "
              f"{c['ch_freeze'] * 1e3:.2f} mm", flush=True)

    def chamber_dose():
        st = state(full=False)
        xa, xb = g["chamber"]
        q = (st["family"] < F_DOSE0 + NDOSE) & (st["x"] > xa) & (st["x"] < xb) & (st["z"] > 0.0)
        return int(q.sum()), float(np.sum(4 / 3 * math.pi * st["r"][q] ** 3) / (W * c["Lp"]) * 1e6)

    def chamber_rise(dist, k):
        """The floor rises dist, carrying the frozen powder; what then stands within ch_freeze of the land wakes up
        as layer k's powder. (The floor's speed is set for h_step in t_step.)"""
        xa, xb = g["chamber"]
        dyn = set(range(F_DOSE0, F_DOSE0 + NDOSE))
        solver.ChangeClumpFamily(F_CHFROZEN, (xa - 1e-4, xb + 1e-4), (-1.0, 1.0), (-1.0, -c["ch_freeze"]), dyn)
        solver.ChangeFamily(F_FLOOR, F_FLOOR_UP)
        solver.ChangeFamily(F_CHFROZEN, F_CHFROZEN_UP)
        adv(dist / (c["h_step"] / c["t_step"]), sync=True)
        solver.ChangeFamily(F_FLOOR_UP, F_FLOOR)
        solver.ChangeFamily(F_CHFROZEN_UP, F_CHFROZEN)
        solver.ChangeClumpFamily(F_DOSE0 + min(k, NDOSE - 1), (xa - 1e-4, xb + 1e-4), (-1.0, 1.0),
                                 (-c["ch_freeze"], 1.0), {F_CHFROZEN})

    ch_doses = []
    if g.get("chamber"):
        # prime it, as an operator would: raise the floor until one dose stands above the land (the settled fill's
        # top depends on how many spheres the random fill placed and how densely they settle)
        xa, xb = g["chamber"]
        want = dose_area(c) / c["Lp"] * 1e6                 # um of solid over the plate
        primed = 0.0
        for _ in range(4):
            have = chamber_dose()[1]
            if have >= 0.9 * want:
                break
            dist = max(10e-6, (want - have) * 1e-6 * c["Lp"] / (c["fill_phi"] * (xb - xa)))
            chamber_rise(dist, 0)
            adv(c["t_settle"], sync=True)
            primed += dist
        c["ch_primed"] = primed
        ch_doses.append(chamber_dose())
        log(0, "chamber_primed")
        print(f"chamber: primed {primed * 1e6:.0f} um; layer 0 dose {ch_doses[-1][0]} spheres above the land, "
              f"{ch_doses[-1][1]:.1f} um solid over the plate (want {want:.1f})", flush=True)
    z_plate = -dz
    x_chk = g["x_park"]
    for k in range(c["layers"]):
        fwd = not (c["feed"] == "two-sided" and k % 2 == 1)
        direction = 1 if fwd else -1
        # 1. the dose
        n_add = 0
        if k > 0:
            if c["feed"] == "chamber":
                # powder deeper than ch_freeze under the land rides the floor as a rigid block (no integration); what
                # rises above that comes back to life as this layer's dose
                xa, xb = g["chamber"]
                chamber_rise(c["h_step"], k)
                # this layer's dose is whatever sits in the chamber now: tag it k, so post.py can tell it apart
                solver.ChangeClumpFamily(F_DOSE0 + min(k, NDOSE - 1), (xa - 1e-4, xb + 1e-4), (-1.0, 1.0),
                                         (-1.0, 1.0), set(range(F_DOSE0, F_DOSE0 + NDOSE)))
                ch_doses.append(chamber_dose())
                n_add = ch_doses[-1][0]
            else:
                x_t = float(tool_pos()[0])
                xa_, xb_ = dose_region(c, g, x_t, fwd)
                s_now = state(full=False)
                P_now = np.c_[s_now["x"], s_now["y"], s_now["z"]]
                near = (P_now[:, 0] > min(xa_, xb_) - 0.3e-3) & (P_now[:, 0] < max(xa_, xb_) + 0.3e-3)
                pos, dia = pack_dose(c, k, xa_, xb_, W, z_floor=0.0, avoid=make_avoid(P_now[near], s_now["r"][near]))
                cls = np.clip(np.searchsorted(edg, dia, side="right") - 1, 0, len(cen) - 1)
                nb = solver.AddClumps([templates[i] for i in cls], pos.tolist())
                nb.SetFamily(F_DOSE0 + min(k, NDOSE - 1))
                solver.UpdateClumps()
                n_add = len(pos)
        log(k, "dosed")
        adv(c["t_settle"], sync=True)
        # 2. the stroke
        x_from = float(tool_pos()[0])
        if fwd:
            x_to = g["x_end"]
        else:
            x_to = g["x_end_l"]
        T = abs(x_to - x_from) / (v if fwd else vr)
        set_tool_family("fwd" if fwd else "bwd")
        nfr = max(1, int(math.ceil(T / c["frame_dt"])))
        h = T / nfr
        thrown_max = 0
        t_stroke0 = time.time()
        for i in range(nfr):
            adv(h, sync=True)
            xt = float(tool_pos()[0])
            acc = np.asarray(trk[0][1].ContactAcc(), float) * 1e3
            ff.write(f"{k}\t{(i + 1) * h:.5f}\t{xt:.6e}\t{acc[0]:.6e}\t{acc[1]:.6e}\t{acc[2]:.6e}\t"
                     f"{time.time() - t_wall0:.1f}\n")
            ff.flush()
            if i % 10 == 0 or c["max_frames"]:
                print(f"layer {k} frame {i + 1}/{nfr}: tool x {xt * 1e3:.2f} mm, wall {time.time() - t_wall0:.0f} s, "
                      f"{solver.GetNumContacts()} contacts", flush=True)
            if c["max_frames"] and i + 1 >= c["max_frames"]:
                ff.flush()
                steps = (i + 1) * h / dt
                dc.write_json(os.path.join(cdir, "wall.json"), dict(
                    wall_s=time.time() - t_wall0, init_s=t_init, sim_t=sim_t[0], bench=True, stroke_steps=steps,
                    ms_per_step=1e3 * (time.time() - t_stroke0) / steps, n_owners=int(solver.GetNumOwners()),
                    engine="deme " + getattr(deme, "__version__", "?")))
                print(f"bench: {1e3 * (time.time() - t_stroke0) / steps:.3f} ms per step over {steps:.0f} steps",
                      flush=True)
                try:
                    solver.ShowTimingStats()
                except Exception:
                    pass
                return cdir
            if k in frame_layers or i % 10 == 0:
                s = state(full=False)
                thrown_max = max(thrown_max, int(np.sum(s["z"] > 3.0e-3)))
                if k in frame_layers:
                    save(os.path.join(cdir, "frames", f"f_{k:02d}_{i:04d}.npz"), dict(s, tool=np.array([xt, z_lift])))
        ff.flush()
        set_tool_family("still")
        place_tool(x_to)
        log(k, "stroke")
        adv(c["t_settle"], sync=True)
        # 3. the plate steps down (before the return, as ftctl does... ftctl returns first: see ret)
        if c["feed"] != "two-sided" and c["ret"] == "sim":
            set_tool_family("bwd")
            adv(abs(x_to - x_park) / vr, sync=True)
            set_tool_family("still")
            place_tool(x_park)
        snap_s = state(full=True)
        save(os.path.join(cdir, f"layer_{k:02d}.npz"), dict(snap_s, z_plate=np.array([z_plate])))
        solver.ChangeFamily(F_PLATE, F_PLATE_STEP)
        solver.ChangeFamily(F_FROZEN, F_FROZEN_STEP)
        adv(c["t_step"], sync=True)
        solver.ChangeFamily(F_PLATE_STEP, F_PLATE)
        solver.ChangeFamily(F_FROZEN_STEP, F_FROZEN)
        z_plate -= dz
        # 4. count and remove what fell in the slots and gaps; freeze what is buried
        s = state(full=False)
        dyn = s["family"] < F_DOSE0 + NDOSE
        in_ovf = np.zeros(len(s["x"]), bool)
        for xr in (g["xr_ovf"], g["xl_ovf"]):
            if xr:
                in_ovf |= (s["x"] > xr[0]) & (s["x"] < xr[1]) & (s["z"] < -0.1e-3)
        in_gap = ((s["x"] < 0) & (s["x"] > -g["pg"] - 1e-6) | (s["x"] > Lp) & (s["x"] < Lp + g["pg"] + 1e-6)) & \
            (s["z"] < -0.1e-3)
        n_ovf, n_gap = int(np.sum(in_ovf & dyn)), int(np.sum(in_gap & dyn))
        dfam = set(range(F_DOSE0, F_DOSE0 + NDOSE))
        for xr in (g["xr_ovf"], g["xl_ovf"]):
            if xr:
                solver.ChangeClumpFamily(F_PURGE, (xr[0], xr[1]), (-1.0, 1.0), (-1.0, -0.1e-3), dfam)
        for xr in ((-g["pg"] - 1e-6, 0.0), (Lp, Lp + g["pg"] + 1e-6)):
            solver.ChangeClumpFamily(F_PURGE, xr, (-1.0, 1.0), (-1.0, -0.1e-3), dfam)
        z_surf = z_plate + (k + 1) * dz                          # nominal powder surface after the step: -dz
        z_frz = z_surf - dz - c["freeze_d50"] * dem.D50_V
        nf = solver.ChangeClumpFamily(F_FROZEN, (0.0, Lp), (-1.0, 1.0), (-1.0, z_frz), dfam)
        n_frozen += int(nf)
        solver.ChangeFamily(F_PURGE, F_GONE)
        if c["feed"] != "two-sided" and c["ret"] != "sim":
            # back to the park: clear the park of leftovers first (they would sit inside the tool), then move it
            xa_, xb_ = x_park - 2.2e-3 - (c["roller_r"] if c["tool"] == "roller" else 0), \
                x_park + tool_front(c) + 0.1e-3
            solver.ChangeClumpFamily(F_GONE, (xa_, xb_), (-1.0, 1.0), (-0.05e-3, 1.0), dfam)
            place_tool(x_park)
        adv(1.0e-3, sync=True)
        lt.write(f"{k}\t{n_add if k else (ch_doses[0][0] if ch_doses else len(pos))}\t{n_ovf}\t{n_gap}\t{n_frozen}\t{thrown_max}\t{sim_t[0]:.5f}\t"
                 f"{time.time() - t_wall0:.1f}\n")
        lt.flush()
        log(k, "done")
        print(f"layer {k}: {time.time() - t_wall0:.0f} s wall, {sim_t[0]:.3f} s simulated, owners "
              f"{solver.GetNumOwners()}, overflow {n_ovf}, gap {n_gap}, frozen {n_frozen}", flush=True)
    for fh in (pg, ff, lt):
        fh.close()
    dc.write_json(os.path.join(cdir, "wall.json"), dict(wall_s=time.time() - t_wall0, init_s=t_init, sim_t=sim_t[0],
                                                       returncode=0, engine="deme " + getattr(deme, "__version__", "?"),
                                                       chamber_doses=[dict(n=a, solid_um=b) for a, b in ch_doses],
                                                       chamber_primed_um=c.get("ch_primed", 0.0) * 1e6))
    try:
        solver.ShowTimingStats()
    except Exception:
        pass
    return cdir


def parse_over(extra):
    over = {}
    it = iter(extra)
    for k in it:
        if not k.startswith("--"):
            raise SystemExit(f"bad override {k}")
        val = next(it)
        key = k[2:].replace("-", "_")
        if key in ("frame_layers", "psd", "tool", "feed", "bed", "ret"):
            over[key] = val
            continue
        if key not in DEFAULTS and key not in BEDS["t3"]:
            raise SystemExit(f"unknown key {key}")
        try:
            val = float(val) if any(ch in val for ch in ".e") or val.lstrip("-").isdigit() else val
            if key in ("layers", "seed", "max_frames") and isinstance(val, float):
                val = int(val)
        except ValueError:
            pass
        if val in ("true", "True"):
            val = True
        elif val in ("false", "False"):
            val = False
        over[key] = val
    return over


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "prep"])
    ap.add_argument("--case", required=True)
    ap.add_argument("--device", type=int, default=0)
    a, extra = ap.parse_known_args()
    over = parse_over(extra)
    if a.cmd == "run":
        run(a.case, over, a.device)
    else:
        c = config(a.case, over)
        g = layout(c)
        xa_, xb_ = dose_region(c, g, g["x_park"], True) if c["feed"] != "chamber" else (0, 0)
        p, d = pack_dose(c, 0, xa_, xb_, c["W"]) if c["feed"] != "chamber" else (np.zeros((0, 3)), [])
        print(json.dumps(dict(n=len(p), dose_area_mm2=dose_area(c) * 1e6, layout={k: v for k, v in g.items()}),
                         default=float))
