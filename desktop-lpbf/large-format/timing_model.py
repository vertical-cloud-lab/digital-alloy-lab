"""Timing model for large-format LPBF (issue 441).

Build time against part size for fixed multi-laser machines, a continuously moving gantry with tracking
galvos (the concept under study), a roaming head with a local leveler, step-and-repeat tiles, a rotary
(helical) bed, and DED. Every layer time comes from the part's actual layer geometry, rasterized, so
load balancing between lasers and heads is computed rather than assumed.

    python desktop-lpbf/large-format/timing_model.py            # all cases, tables and figures
    python desktop-lpbf/large-format/timing_model.py --quick    # fewer sizes and layers (a check)

Inputs: timing_inputs.csv (materials, overheads, inline check, doser) and machines.csv (architectures).
Every value there has a source link or the label "estimate". Outputs go to out/timing/.
"""

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "timing"


# ----------------------------------------------------------------------------------------- inputs
def read_kv(path):
    vals, srcs = {}, {}
    with open(path, newline="") as f:
        for row in csv.reader(f):
            if not row or row[0].startswith("#") or row[0] == "key":
                continue
            vals[row[0]] = float(row[1])
            srcs[row[0]] = row[3] if len(row) > 3 else ""
    return vals, srcs


def read_machines(path):
    out = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            if row["id"].startswith("#"):
                continue
            m = {}
            for k, v in row.items():
                try:
                    m[k] = float(v)
                except (TypeError, ValueError):
                    m[k] = v
            out.append(m)
    return out


# ----------------------------------------------------------------------------------------- parts
class Part:
    """A part archetype scaled by its characteristic size D (mm).

    ring    : staging-adapter-like ring, OD D, height 0.3 D, 8 mm equivalent wall (skin plus ribs),
              12 mm flanges 40 mm wide top and bottom (estimate of a stiffened shell)
    nozzle  : channel-wall nozzle extension built big end down, exit D, top 0.4 D, height D,
              3.5 mm solid-equivalent wall (hot wall, ribs, jacket; estimate)
    truss   : lattice frame, box D x D x 0.5 D, 3 % solid (estimate)
    block   : dense manifold or housing, box D x 0.6 D x 0.4 D, 25 % solid (estimate)
    """

    def __init__(self, kind, D):
        self.kind, self.D = kind, float(D)
        if kind == "ring":
            self.bx = self.by = D
            self.h = 0.3 * D
            self.wall, self.flange_w, self.flange_t = 8.0, 40.0, 12.0
            self.p_over_a = None  # computed from geometry
            self.lattice = False
        elif kind == "nozzle":
            self.bx = self.by = D
            self.h = D
            self.wall = 3.5
            self.lattice = False
            self.p_over_a = 1.5  # channels add contour length (estimate), per mm
        elif kind == "truss":
            self.bx, self.by, self.h = D, D, 0.5 * D
            self.fill, self.p_over_a, self.lattice = 0.03, 0.8, True
        elif kind == "block":
            self.bx, self.by, self.h = D, 0.6 * D, 0.4 * D
            self.fill, self.p_over_a, self.lattice = 0.25, 0.05, False
        else:
            raise ValueError(kind)

    def radii(self, z):
        if self.kind == "ring":
            ro = self.D / 2
            flange = z < self.flange_t or z > self.h - self.flange_t
            ri = ro - (self.flange_w if flange else self.wall)
            return ro, ri
        if self.kind == "nozzle":
            ro = self.D / 2 - (0.5 * self.D - 0.2 * self.D) * z / self.h
            return ro, ro - self.wall
        return None

    def solid_volume_mm3(self):
        if self.kind in ("truss", "block"):
            return self.bx * self.by * self.h * self.fill
        zs = np.linspace(0, self.h, 2001)
        a = []
        for z in zs:
            ro, ri = self.radii(z)
            a.append(math.pi * (ro**2 - ri**2))
        return float(np.trapezoid(a, zs))

    def grid(self, pix):
        nx, ny = max(4, int(math.ceil(self.bx / pix))), max(4, int(math.ceil(self.by / pix)))
        xs = (np.arange(nx) + 0.5) * self.bx / nx - self.bx / 2
        ys = (np.arange(ny) + 0.5) * self.by / ny - self.by / 2
        return xs, ys, self.bx / nx, self.by / ny

    def layer(self, z, xs, ys, dx, dy, ss=4):
        """Area (mm^2) and contour length (mm) of the layer at height z, per pixel."""
        if self.kind in ("truss", "block"):
            a = np.full((len(xs), len(ys)), self.fill * dx * dy)
            return a, a * self.p_over_a
        ro, ri = self.radii(z)
        off = (np.arange(ss) + 0.5) / ss - 0.5
        X = xs[:, None, None, None] + off[None, None, :, None] * dx
        Y = ys[None, :, None, None] + off[None, None, None, :] * dy
        r = np.hypot(X, Y)
        frac = ((r <= ro) & (r >= ri)).mean(axis=(2, 3))
        a = frac * dx * dy
        if self.p_over_a is None:  # ring: contours are the two circles
            p_over_a = (2 * math.pi * (ro + ri)) / (math.pi * (ro**2 - ri**2))
        else:
            p_over_a = self.p_over_a
        return a, a * p_over_a


# ----------------------------------------------------------------------------------------- lasing work
def laser_rate(V, mat, lclass):
    q = V[f"{mat}.q{lclass}"]
    t = V[f"{mat}.t{lclass}"]
    return q, t  # mm^3/s skin rate, layer thickness mm


def work_grid(V, part, mat, lclass, area, perim):
    """Seconds of single-laser time per pixel for one layer."""
    q, t = laser_rate(V, mat, lclass)
    eta = V["eta_jump"] * (V["eta_lattice"] if part.lattice else 1.0)
    skin = area * t / q
    cont = perim * V["n_contours"] / V[f"{mat}.vcont"]
    return (skin + cont) / eta


def powder_mass_per_area(V, mat, t, fused_frac):
    """g/mm^2 of powder needed per layer (steady state: a part takes its full density each layer,
    loose powder takes the packing fraction), times the dose factor."""
    rho = V[f"{mat}.rho"] * 1e-3  # g/mm^3
    return rho * t * (fused_frac + V["packing"] * (1 - fused_frac)) * V["dose_factor"]


# ----------------------------------------------------------------------------------------- architectures
def scaled_array(m, part):
    """A fixed-galvo array sized to the part: bed = part + margin, one laser per field."""
    m = dict(m)
    pitch = m["field_mm"] - m["overlap_mm"]
    m["bed_x"] = part.bx + 2 * m["margin_mm"]
    m["bed_y"] = part.by + 2 * m["margin_mm"]
    m["bed_z"] = 1e9
    m["nx"] = max(1, math.ceil(m["bed_x"] / pitch))
    m["ny"] = max(1, math.ceil(m["bed_y"] / pitch))
    m["n_lasers"] = m["nx"] * m["ny"]
    # bidirectional full-bed recoat: fixed overhead plus one stroke over the bed
    m["recoat_s"] = m["recoat0_s"] + m["bed_y"] / m["v_recoat"]
    return m


def t_fixed(m, W, xs, ys, part, V, mat, t):
    """Fixed galvos over a full bed, full-bed recoat, lasers wait during the recoat."""
    if m.get("scaled", 0) > 0:
        m = scaled_array(m, part)
    elif part.bx > m["bed_x"] + 1e-6 or part.by > m["bed_y"] + 1e-6 or part.h > m["bed_z"] + 1e-6:
        return None
    n, nx, ny, ov = int(m["n_lasers"]), int(m["nx"]), int(m["ny"]), m["overlap_mm"]
    total = W.sum()
    # partitioned bound: each laser owns a cell; work in a cell's core (out of every neighbor's reach)
    # can only go to that laser. Part centered on the bed.
    cx = (np.floor((xs + m["bed_x"] / 2) / (m["bed_x"] / nx))).clip(0, nx - 1)
    cy = (np.floor((ys + m["bed_y"] / 2) / (m["bed_y"] / ny))).clip(0, ny - 1)
    # distance from each pixel to its cell's edges
    ex = np.minimum((xs + m["bed_x"] / 2) - cx * m["bed_x"] / nx, (cx + 1) * m["bed_x"] / nx - (xs + m["bed_x"] / 2))
    ey = np.minimum((ys + m["bed_y"] / 2) - cy * m["bed_y"] / ny, (cy + 1) * m["bed_y"] / ny - (ys + m["bed_y"] / 2))
    core = (ex[:, None] > ov) & (ey[None, :] > ov)
    cell = cx[:, None] * ny + cy[None, :]
    core_work = np.bincount(cell[core].astype(int).ravel(), weights=W[core].ravel(), minlength=nx * ny)
    lase = max(total / n, core_work.max() if core_work.size else 0.0)
    if m["n_lasers"] > nx * ny:  # several lasers share a cell
        lase = max(total / n, core_work.max() / (m["n_lasers"] / (nx * ny)))
    recoat = m["recoat_s"]
    return {"lase": lase, "powder": recoat, "check": 0.0, "other": 0.0, "laser_busy": total}


def t_fixed_blocking_check(m, W, xs, ys, part, V, mat, t):
    r = t_fixed(m, W, xs, ys, part, V, mat, t)
    if r is None:
        return None
    r = dict(r)
    r["check"] = V["check_capture_s"] + V["check_compute_s"]
    return r


def head_bands(ys, y0, y1, n, pitch):
    centers = y0 + pitch * (np.arange(n) + 0.5)
    idx = np.clip(np.floor((ys - y0) / pitch), 0, n - 1).astype(int)
    return centers, idx


def smooth_x(w, dx, window):
    """Spread each slice's work over the field length in x (the galvo can work anywhere in its field),
    padding the ends so no work is lost; returns len(w) + k - 1 slices."""
    k = max(1, int(round(window / dx)))
    if k <= 1:
        return w
    ker = np.ones(k) / k
    return np.apply_along_axis(lambda c: np.convolve(c, ker, mode="full"), 0, w)


def t_gantry(m, W, xs, ys, part, V, mat, t, dxp, dyp, area):
    """Bridge spanning y, moving continuously in x, N galvo heads on it; doser, leveler and the
    inline sensor ride ahead of the fields, so powder and check overlap the lasing."""
    n = int(m["n_heads"])
    pitch = m["field_mm"] - m["overlap_mm"]
    cover = n * pitch
    passes = int(math.ceil(part.by / cover))
    # powder: doser must keep up with the leveler over the whole bridge width that has part under it
    fused = area.sum() / (part.bx * part.by)
    mpa = powder_mass_per_area(V, mat, t, fused)
    total_time, busy = 0.0, W.sum()
    lase_limited = 0.0
    level_limited = 0.0
    for p in range(passes):
        y0 = -part.by / 2 + p * cover
        sel = (ys >= y0) & (ys < y0 + cover)
        if not sel.any():
            continue
        Wp = W[:, sel]
        strip_w = min(cover, part.by - p * cover)
        tubes = m["n_tubes"] if m["n_tubes"] >= 0 else strip_w / -m["n_tubes"]
        v_dose = tubes * V["tube_g_s"] / (strip_w * mpa) if tubes > 0 else 1e9
        v_max = min(m["v_level"], v_dose)
        # work per head per x-slice, buffered over the field length in x
        _, idx = head_bands(ys[sel], y0, y0 + cover, n, pitch)
        per_head = np.zeros((Wp.shape[0], n))
        for h in range(n):
            per_head[:, h] = Wp[:, idx == h].sum(axis=1)
        if m["heads_movable"] > 0:
            # heads ride their own carriages along the bridge. In each x-slice the work is shared by all
            # heads, except that only k heads (body width b) can reach any y-window one field wide.
            Ws = smooth_x(Wp, dxp, m["field_mm"])
            k = max(1, min(n, int(2 * m["field_mm"] // m["head_body_mm"]) + 1))
            ky = max(1, int(round(m["field_mm"] / dyp)))
            cs = np.cumsum(np.pad(Ws, ((0, 0), (1, 0))), axis=1)
            win = cs[:, ky:] - cs[:, :-ky] if Ws.shape[1] > ky else cs[:, -1:]
            need = np.maximum(Ws.sum(axis=1) / n, win.max(axis=1) / k)
        else:
            need = smooth_x(per_head, dxp, m["field_mm"]).max(axis=1)
        t_slice = np.maximum(dxp / v_max, need)
        lase_limited += float(np.sum(np.where(need > dxp / v_max, t_slice, 0)))
        level_limited += float(np.sum(np.where(need <= dxp / v_max, t_slice, 0)))
        extra = m["lead_mm"] / v_max + m["turn_s"]  # the field's run-out is in the padded slices
        if m["bidirectional"] < 1:
            extra += (part.bx + m["field_mm"] + m["lead_mm"]) / m["v_return"]
        total_time += float(t_slice.sum()) + extra
    # failed sections re-leveled: back up over one field and re-level it
    sections = passes * part.bx / m["field_mm"]
    rework = V["check_fail_rate"] * sections * (2 * m["field_mm"] / m["v_level"] + V["check_compute_s"])
    nb = max(1, int(m.get("n_bridges", 1) or 1))
    total_time, rework, lase_limited, level_limited = (total_time / nb, rework / nb,
                                                       lase_limited / nb, level_limited / nb)
    n = n * nb
    lasing_capacity = n * total_time
    return {"lase": busy / n, "powder": max(0.0, total_time - busy / n), "check": rework, "other": 0.0,
            "laser_busy": busy, "wall": total_time + rework, "lase_limited_s": lase_limited,
            "level_limited_s": level_limited, "capacity": lasing_capacity}


def tiles_of(W, xs, ys, F):
    tx = np.floor((xs - xs.min()) / F).astype(int)
    ty = np.floor((ys - ys.min()) / F).astype(int)
    T = np.zeros((tx.max() + 1, ty.max() + 1))
    np.add.at(T, (tx[:, None].repeat(len(ys), 1), ty[None, :].repeat(len(xs), 0)), W)
    return T


def t_headxy(m, W, xs, ys, part, V, mat, t, blocking=False):
    """Roaming galvo heads, each with its own local leveler as wide as its field; a section is
    leveled (and checked) while the previous one is lased, unless the check blocks."""
    F = m["field_mm"]
    T = tiles_of(W, xs, ys, F)
    work = T[T > 0]
    lev = F / m["v_level"] + m["turn_s"]
    chk = V["check_capture_s"] + V["check_compute_s"]
    if blocking:
        per = lev + chk + work
    else:
        per = np.maximum(work, lev + chk)
    n = int(m["n_heads"])
    wall = per.sum() / n  # sections split evenly over the heads
    rework = V["check_fail_rate"] * len(work) * (lev + chk) / n
    busy = W.sum()
    return {"lase": busy / n, "powder": max(0.0, wall - busy / n), "check": rework, "other": 0.0,
            "laser_busy": busy, "wall": wall + rework}


def t_tiled(m, W, xs, ys, part, V, mat, t):
    """Step and repeat: move, local recoat of the tile, check, then lase; nothing overlaps."""
    F = m["field_mm"]
    T = tiles_of(W, xs, ys, F)
    work = T[T > 0] / m["n_lasers"]
    k = len(work)
    chk = V["check_capture_s"] + V["check_compute_s"]
    wall = float(work.sum() + k * (m["move_s"] + m["recoat_s"] + chk))
    return {"lase": float(work.sum()), "powder": k * m["recoat_s"], "check": k * chk, "other": k * m["move_s"],
            "laser_busy": W.sum(), "wall": wall}


def t_rotary(m, W, xs, ys, part, V, mat, t, area):
    """Annular bed turning under fixed galvos and a fixed radial doser/leveler/sensor: each turn lays
    and lases one helical layer, so there is no recoat dead time and no turnaround."""
    if part.kind not in ("ring", "nozzle"):
        return None
    if part.kind == "ring":
        ro, ri = part.D / 2, part.D / 2 - part.flange_w - 20.0
    else:  # nozzle: the band spans exit to top radius; the doser and leveler cover it all
        ro, ri = part.D / 2, 0.2 * part.D - part.wall - 20.0
    r_mean = 0.5 * (ro + ri)
    busy = W.sum()
    lase = busy / (m["n_lasers"] * m["eta_lb"])
    fused = area.sum() / (math.pi * (ro**2 - ri**2)) if ro > ri else 1.0
    mpa = powder_mass_per_area(V, mat, t, min(1.0, fused))
    band = ro - ri
    v_dose = m["n_tubes"] * V["tube_g_s"] / (band * mpa) if m["n_tubes"] > 0 else 1e9
    k = max(1, int(m.get("n_stations", 1) or 1))
    turn = 2 * math.pi * r_mean / min(m["v_level"], v_dose) / k
    wall = max(lase, turn)
    return {"lase": busy / m["n_lasers"], "powder": max(0.0, wall - busy / m["n_lasers"]), "check": 0.0,
            "other": 0.0, "laser_busy": busy, "wall": wall}


# ----------------------------------------------------------------------------------------- driver
def build(part, mat, m, V, nz, pix):
    lclass = "1k" if str(m["laser_class"]) == "1k" else "400"
    q, t = laser_rate(V, mat, lclass)
    n_layers = part.h / t
    xs, ys, dxp, dyp = part.grid(pix)
    zs = (np.arange(nz) + 0.5) * part.h / nz
    if part.kind == "ring":  # make sure flange layers are represented in proportion
        zs = np.concatenate([[part.flange_t / 2, part.h - part.flange_t / 2], zs])
        wts = np.concatenate([[part.flange_t, part.flange_t], np.full(nz, (part.h - 2 * part.flange_t) / nz)])
    else:
        wts = np.full(nz, part.h / nz)
    acc = {"lase": 0.0, "powder": 0.0, "check": 0.0, "other": 0.0, "laser_busy": 0.0, "wall": 0.0}
    for z, wz in zip(zs, wts):
        area, perim = part.layer(z, xs, ys, dxp, dyp)
        if part.kind == "ring":
            ro, ri = part.radii(z)
            flange = z < part.flange_t or z > part.h - part.flange_t
            if not flange and wz == part.flange_t:
                pass
        W = work_grid(V, part, mat, lclass, area, perim)
        kind = m["kind"]
        if kind == "fixed":
            r = t_fixed(m, W, xs, ys, part, V, mat, t)
        elif kind == "fixed_check":
            r = t_fixed_blocking_check(m, W, xs, ys, part, V, mat, t)
        elif kind == "gantry":
            r = t_gantry(m, W, xs, ys, part, V, mat, t, dxp, dyp, area)
        elif kind == "headxy":
            r = t_headxy(m, W, xs, ys, part, V, mat, t)
        elif kind == "headxy_block":
            r = t_headxy(m, W, xs, ys, part, V, mat, t, blocking=True)
        elif kind == "tiled":
            r = t_tiled(m, W, xs, ys, part, V, mat, t)
        elif kind == "rotary":
            r = t_rotary(m, W, xs, ys, part, V, mat, t, area)
        else:
            raise ValueError(kind)
        if r is None:
            return None
        if "wall" not in r:
            r["wall"] = r["lase"] + r["powder"] + r["check"] + r["other"]
        nl = wz / t
        for k in acc:
            acc[k] += r.get(k, 0.0) * nl
    vol = part.solid_volume_mm3()
    if m.get("scaled", 0) > 0:
        nl_used = scaled_array(m, part)["n_lasers"]
    elif m["kind"] == "gantry":
        nl_used = m["n_heads"] * max(1, int(m.get("n_bridges", 1) or 1))
    else:
        nl_used = m["n_lasers"] or m["n_heads"]
    acc["n_lasers"] = nl_used
    acc["utilization"] = acc["laser_busy"] / (nl_used * acc["wall"]) if acc["wall"] else float("nan")
    acc.update({"layers": n_layers, "t_mm": t, "volume_cm3": vol / 1e3,
                "mass_kg": vol * V[f"{mat}.rho"] * 1e-6})
    acc["hours"] = acc["wall"] / 3600
    acc["rate_cm3_h"] = acc["volume_cm3"] / acc["hours"] if acc["hours"] > 0 else float("nan")
    acc["powder_share"] = acc["powder"] / acc["wall"] if acc["wall"] else float("nan")
    acc["check_share"] = acc["check"] / acc["wall"] if acc["wall"] else float("nan")
    acc["lase_share"] = acc["lase"] / acc["wall"] if acc["wall"] else float("nan")
    return acc


def ded_time(part, mat, ded, V):
    """DED: deposit the part plus a machining allowance on every surface; rate in cm3/h or kg/h.
    Lattices and walls under about 1 mm are outside what DED can deposit, so those rows are flagged."""
    vol = part.solid_volume_mm3()
    if part.kind in ("ring", "nozzle"):
        # surface area ~ two faces of the wall
        zs = np.linspace(0, part.h, 401)
        circ = [2 * math.pi * part.radii(z)[0] for z in zs]
        surf = 2 * float(np.trapezoid(circ, zs))
    else:
        surf = vol * part.p_over_a
    extra = surf * ded["allowance_mm"]
    mass = (vol + extra) * V[f"{mat}.rho"] * 1e-6
    if ded.get("rate_cm3_h"):
        hours = (vol + extra) * 1e-3 / ded["rate_cm3_h"]   # a volume rate, the same for every alloy
    else:
        hours = mass / ded[f"rate_{mat}_kg_h"]
    return {"hours": hours, "deposited_kg": mass, "part_kg": vol * V[f"{mat}.rho"] * 1e-6,
            "buy_to_fly": (vol + extra) / vol}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--spread", type=float, default=None,
                    help="override every spreading speed (mm/s): recoater, leveler and rotary")
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    V, S = read_kv(HERE / "timing_inputs.csv")
    machines = read_machines(HERE / "machines.csv")
    if args.spread:
        for m in machines:
            if m.get("v_recoat"):
                m["v_recoat"] = args.spread
            if m.get("v_level"):
                m["v_level"] = args.spread
    ded = {r["id"]: r for r in read_machines(HERE / "ded.csv")}
    OUT.mkdir(parents=True, exist_ok=True)
    sizes = [250, 500, 1000, 2000] if args.quick else [250, 400, 600, 800, 1000, 1500, 2000, 3000]
    nz = 6 if args.quick else 16
    rows = []
    for mat in ("al", "ti", "in"):
        for kind in ("ring", "nozzle", "truss", "block"):
            for D in sizes:
                part = Part(kind, D)
                pix = max(4.0, D / 160)
                for m in machines:
                    r = build(part, mat, m, V, nz, pix)
                    if r is None:
                        continue
                    rows.append({"material": mat, "part": kind, "D_mm": D, "machine": m["id"],
                                 "group": m["group"], "label": m["label"], **{k: (round(v, 4) if isinstance(v, float) else v)
                                                         for k, v in r.items()}})
                for did, d in ded.items():
                    r = ded_time(part, mat, d, V)
                    rows.append({"material": mat, "part": kind, "D_mm": D, "machine": did, "group": "ded",
                                 "label": d["label"],
                                 "hours": round(r["hours"], 3), "mass_kg": round(r["part_kg"], 3),
                                 "volume_cm3": round(part.solid_volume_mm3() / 1e3, 2),
                                 "deposited_kg": round(r["deposited_kg"], 3),
                                 "buy_to_fly": round(r["buy_to_fly"], 3),
                                 # DED cannot deposit a fine lattice (walls over about 1 mm only)
                                 "ded_applicable": int(kind != "truss"),
                                 "rate_cm3_h": round(part.solid_volume_mm3() / 1e3 / r["hours"], 1)})
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("material", "part", "D_mm", "machine", "label"), k))
    with open(OUT / f"builds{args.tag}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    json.dump({"inputs": V, "sources": S}, open(OUT / "inputs_used.json", "w"), indent=1)
    print(f"{len(rows)} rows -> {OUT / f'builds{args.tag}.csv'}")


if __name__ == "__main__":
    main()
