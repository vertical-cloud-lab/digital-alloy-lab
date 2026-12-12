"""Metrics of a solved gcfd.py case (issue 389): the sheet 1, 3 and 5 mm over the plate, the shear on the powder, fume
reaching the collector, spatter that falls back on the part, and the pressures. Reads the case's ascii fields directly.

  - Sheet: horizontal speed |(Ux, Uy)| on a 0.5 mm grid over the plate at 1, 3 and 5 mm, from the fieldAverage mean
    (UMean); the share of the plate (and of the build area) at 2.5 m/s or more, as analysis/cfd/post_t3.py.
  - Shear: wallShearStressMean on the floor faces whose centers are on the plate (and on the build area), times the
    density, against the 63 um pick-up band 0.0525-0.118 Pa (analysis/out/cfd/ft1t3.json).
  - Fume: massless tracers from 0.5, 1, 2 and 3 mm over the plate on a 2 mm grid, followed through the mean flow
    (RK2, 0.25 mm steps) to the collector's opening ('caught'), out of the region round the bed ('escaped': above
    30 mm, 20 mm past the nozzle's or collector's ends, or behind the nozzle) or neither within 600 mm ('stalled').
  - Spatter: analysis/configurations/gas_spatter.py's physics and launch set (AlSi10Mg 2,400 and 316L 7,000 kg/m3;
    10, 30, 60, 100, 150 um; 1, 3, 10 m/s at 30, 60, 90 deg; 8 azimuths; seed 20261211; Schiller-Naumann drag,
    gravity and buoyancy, exponential steps of 0.2 mm near the bed and 1 mm above 15 mm, at most 2 ms; 3 s), launched
    from random points of the build area 0.05 mm up. Ends: build area, plate, collector, elsewhere, airborne.
  - Pressure: the mean static pressure on the inlet faces plus the exit's dynamic head (the total pressure the nozzle
    must deliver at its exit), and the collector face, both over the box (pRefPoint, far from the bed).

  python gpost.py metrics /tmp/gcfd/case [--spatter] [--out metrics.json]
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import sys

import numpy as np
from scipy.interpolate import RegularGridInterpolator

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gcfd  # noqa: E402

RHO, MU, G = gcfd.RHO, gcfd.MU, 9.81
TAU_LO, TAU_HI = gcfd.TAU_LO, gcfd.TAU_HI
U_TARGET = 2.5
SEED = 20261211
MATERIALS = {"AlSi10Mg": 2400.0, "316L": 7000.0}
DIAMETERS_UM = (10, 30, 60, 100, 150)
SPEEDS = (1.0, 3.0, 10.0)
ELEVATIONS = (30.0, 60.0, 90.0)
N_AZ = 8


# ------------------------------------------------------------------------------------------------------- field reader
def _parse_list(txt: str, pos: int):
    m = re.compile(r"\s*(\d+)\s*\(").match(txt, pos)
    n = int(m.group(1))
    start = m.end()
    end = txt.find("\n)", start)
    nxt = txt.find(";", start)
    if end < 0 or (0 <= nxt < end):          # a short list written inline: N(...)
        depth, i = 1, start
        while depth:
            c = txt[i]
            depth += (c == "(") - (c == ")")
            i += 1
        end = i - 1
    body = txt[start:end]
    arr = np.array(body.replace("(", " ").replace(")", " ").split(), dtype=float)
    return arr.reshape(n, -1) if arr.size != n else arr


def read_field(path: pathlib.Path, patches=()):
    txt = path.read_text()
    i = txt.index("internalField")
    seg = txt[i:i + 200]
    if "nonuniform" in seg:
        j = txt.index(">", i) + 1
        internal = _parse_list(txt, j)
    else:
        mm = re.search(r"uniform\s+(\([^)]*\)|[-\d.eE+]+)", seg)
        internal = np.array(mm.group(1).strip("()").split(), float)
    out = {}
    b0 = txt.index("boundaryField")
    for p in patches:
        mm = re.compile(r"\n\s*" + re.escape(p) + r"\s*\n\s*\{").search(txt, b0)
        if not mm:
            continue
        blk_end = txt.index("}", mm.end())
        blk = txt[mm.end():blk_end]
        if "nonuniform" in blk:
            j = txt.index("nonuniform", mm.end())
            j = txt.index(">", j) + 1 if "List<" in txt[j:j + 40] else j + len("nonuniform")
            out[p] = _parse_list(txt, j)
        else:
            vv = re.search(r"value\s+uniform\s+(\([^)]*\)|[-\d.eE+]+)", blk)
            if vv:
                out[p] = np.array(vv.group(1).strip("()").split(), float)
    return internal, out


def latest(case: pathlib.Path) -> pathlib.Path:
    ts = [p for p in case.iterdir() if p.is_dir() and re.fullmatch(r"\d+(\.\d+)?", p.name) and p.name != "0"]
    return max(ts, key=lambda p: float(p.name))


# ------------------------------------------------------------------------------------------------------------ the case
class Case:
    def __init__(self, case):
        self.case = pathlib.Path(case)
        self.meta = json.loads((self.case / "gcfd.json").read_text())
        self.s = self.meta["spec"]
        self.mode = self.s["mode"]
        self.lay = self.meta["layout"]
        self.X, self.Y, self.Z = (np.array(self.meta[k]) for k in ("X", "Y", "Z"))
        self.xc, self.yc, self.zc = (0.5 * (a[1:] + a[:-1]) for a in (self.X, self.Y, self.Z))
        self.t = latest(self.case)
        inl = [p for p in self.meta["inlet"]]
        C, Cb = read_field(self.t / "C", ["floor", "outlet"] + inl)
        self.C = C * 1e3
        self.Cb = {k: v * 1e3 for k, v in Cb.items()}
        uname = "UMean" if (self.t / "UMean").exists() else "U"
        U, _ = read_field(self.t / uname)
        pname = "pMean" if (self.t / "pMean").exists() else "p"
        p, pb = read_field(self.t / pname, ["outlet"] + inl)
        wname = "wallShearStressMean" if (self.t / "wallShearStressMean").exists() else "wallShearStress"
        _, wb = read_field(self.t / wname, ["floor"])
        self.wall_floor = wb["floor"]
        self.p_int, self.pb = p, pb
        self.U = U
        ii = np.clip(np.searchsorted(self.X, self.C[:, 0]) - 1, 0, len(self.xc) - 1)
        jj = np.clip(np.searchsorted(self.Y, self.C[:, 1]) - 1, 0, len(self.yc) - 1)
        kk = np.clip(np.searchsorted(self.Z, self.C[:, 2]) - 1, 0, len(self.zc) - 1)
        self.idx = (ii, jj, kk)
        nx, ny, nz = len(self.xc), len(self.yc), len(self.zc)
        Ug = np.zeros((nx, ny, nz, 3))
        Ug[ii, jj, kk] = U
        self.Ug = Ug
        self.solid = np.ones((nx, ny, nz), bool)
        self.solid[ii, jj, kk] = False
        # interpolation grid with the walls added: floor at z 0 (no slip), symmetry at x 0, chamber walls
        zg = np.concatenate([[0.0], self.zc, [self.Z[-1]]])
        yg = np.concatenate([[self.Y[0]], self.yc, [self.Y[-1]]])
        Ue = np.zeros((nx, ny + 2, nz + 2, 3))
        Ue[:, 1:-1, 1:-1] = Ug
        if self.mode == "2d":
            self.interp2 = RegularGridInterpolator((yg, zg), Ue[0], bounds_error=False, fill_value=0.0)
            self.interp3 = None
        else:
            xg = np.concatenate([[0.0], self.xc, [self.X[-1]]])
            Ux = np.zeros((nx + 2, ny + 2, nz + 2, 3))
            Ux[1:-1] = Ue
            Ux[0] = Ue[0]
            Ux[0, ..., 0] = 0.0                 # symmetry plane: no flow through it
            if self.mode == "cell":
                Ux[-1] = Ue[-1]
                Ux[-1, ..., 0] = 0.0
            self.interp3 = RegularGridInterpolator((xg, yg, zg), Ux, bounds_error=False, fill_value=0.0)
            self.interp2 = None

    # velocity anywhere (mm in, m/s out); the half domain is mirrored at x = 0 (and periodic-mirrored in a cell)
    def vel(self, P):
        P = np.atleast_2d(P)
        if self.mode == "2d":
            u = self.interp2(P[:, 1:3])
            u[:, 0] = 0.0
            return u
        x = P[:, 0].copy()
        sgn = np.sign(x)
        sgn[sgn == 0] = 1.0
        ax = np.abs(x)
        if self.mode == "cell":
            hp = self.s["noz"]["pitch"] / 2
            k = np.floor(ax / hp)
            r = ax - k * hp
            odd = (k % 2) == 1
            r = np.where(odd, hp - r, r)
            sgn = sgn * np.where(odd, -1.0, 1.0)
            ax = r
        u = self.interp3(np.column_stack([ax, P[:, 1], P[:, 2]]))
        u[:, 0] *= sgn
        return u

    # ---------------------------------------------------------------------------------------------------- regions
    def plate_mask(self, x, y):
        p = self.s["plate"]
        if p["shape"] == "rect":
            return (np.abs(x) <= p["w"] / 2) & (np.abs(y) <= p["l"] / 2)
        return x ** 2 + y ** 2 <= (p["d"] / 2) ** 2

    def build_mask(self, x, y):
        b = self.s["build"]
        if b["kind"] == "rects":
            m = np.zeros_like(x, bool)
            for x0, x1, y0, y1 in b["rects"]:
                m |= (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
            return m
        return x ** 2 + y ** 2 <= (b["d"] / 2) ** 2

    def plate_grid(self, step=0.5):
        p = self.s["plate"]
        w = p["w"] if p["shape"] == "rect" else p["d"]
        l = p["l"] if p["shape"] == "rect" else p["d"]
        if self.mode == "2d":
            ys = np.arange(-l / 2 + step / 2, l / 2, step)
            if p["shape"] == "rect":
                return np.zeros_like(ys), ys, np.ones_like(ys)
            wts = 2 * np.sqrt(np.maximum(0.0, (l / 2) ** 2 - ys ** 2))      # chord: a round plate's area weights
            return np.zeros_like(ys), ys, wts
        xs = np.arange(step / 2, w / 2, step)
        ys = np.arange(-l / 2 + step / 2, l / 2, step)
        Xg, Yg = np.meshgrid(xs, ys, indexing="ij")
        m = self.plate_mask(Xg, Yg)
        return Xg[m], Yg[m], np.ones(m.sum())

    # ---------------------------------------------------------------------------------------------------- metrics
    def sheet(self):
        out = {}
        x, y, w = self.plate_grid()
        bm = self.build_mask(x, y) if self.mode != "2d" else None
        for z in (1.0, 3.0, 5.0):
            u = self.vel(np.column_stack([x, y, np.full_like(x, z)]))
            sp = np.hypot(u[:, 0], u[:, 1])
            d = dict(mean=float(np.average(sp, weights=w)), min=float(sp.min()), max=float(sp.max()),
                     p5=float(np.percentile(sp, 5)), share_ge_2p5=float(np.average(sp >= U_TARGET, weights=w)))
            if bm is not None and bm.any():
                d["build_share_ge_2p5"] = float(np.mean(sp[bm] >= U_TARGET))
                d["build_mean"] = float(np.mean(sp[bm]))
                d["build_min"] = float(sp[bm].min())
            out[f"z{int(z)}"] = d
        # the speed profile along the flow at 3 mm (x = 0)
        p = self.s["plate"]
        l = p["l"] if p["shape"] == "rect" else p["d"]
        ys = np.linspace(-l / 2, l / 2, 41)
        u = self.vel(np.column_stack([np.zeros_like(ys), ys, np.full_like(ys, 3.0)]))
        out["profile_y_3mm"] = dict(y_mm=[round(v, 2) for v in ys], speed=[round(float(v), 3) for v in np.hypot(u[:, 0], u[:, 1])])
        # vertical profile at the plate's center and its downstream edge
        zs = np.array([0.25, 0.5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20])
        for tag, yy in (("center", 0.0), ("far_edge", l / 2 - 1.0), ("near_edge", -l / 2 + 1.0)):
            u = self.vel(np.column_stack([np.zeros_like(zs), np.full_like(zs, yy), zs]))
            out[f"profile_z_{tag}"] = dict(z_mm=zs.tolist(), speed=[round(float(v), 3) for v in np.hypot(u[:, 0], u[:, 1])])
        return out

    def shear(self):
        fc = self.Cb["floor"]
        tau = np.linalg.norm(self.wall_floor, axis=1) * RHO
        ii = np.clip(np.searchsorted(self.X, fc[:, 0]) - 1, 0, len(self.xc) - 1)
        jj = np.clip(np.searchsorted(self.Y, fc[:, 1]) - 1, 0, len(self.yc) - 1)
        dx = np.diff(self.X)[ii] if self.mode != "2d" else np.ones(len(fc))
        dy = np.diff(self.Y)[jj]
        area = dx * dy
        x, y = fc[:, 0], fc[:, 1]
        out = {}
        regions = {"plate": self.plate_mask(x, y)}
        chord = None
        if self.mode == "2d":
            p = self.s["plate"]
            if p["shape"] != "rect":
                # a round plate's center line: each face stands for the plate's chord at its y (the plate only; the deck
                # strips outside the disc keep their own length, or their weights would all be zero)
                chord = 2 * np.sqrt(np.maximum(0.0, (p["d"] / 2) ** 2 - y ** 2))
                regions["plate"] = np.abs(y) <= p["d"] / 2
        else:
            regions["build"] = self.build_mask(x, y)
        lay = self.lay
        regions["gap_upstream"] = (y > lay["yn"]) & (y < -lay["pl"] / 2) & (np.abs(x) <= self.s["noz"]["w"] / 2 if self.mode == "3d" else True)
        # the same strip from 2 mm past the exit: an exit flush with the bed starts the bed's boundary layer at the exit
        # line in the model (an even plug), where a real nozzle's floor has already grown one; that line's shear rises
        # without bound as the mesh is refined, so the strip's peak is read from 2 mm on
        regions["gap_upstream_2mm"] = regions["gap_upstream"] & (y > lay["yn"] + 2.0)
        for name, m in regions.items():
            if not np.any(m):
                continue
            a, t = (area * chord)[m] if (chord is not None and name == "plate") else area[m], tau[m]
            order = np.argsort(t)
            ca = np.cumsum(a[order]) / a.sum()
            p99 = float(t[order][np.searchsorted(ca, 0.99)]) if len(t) > 1 else float(t[0])
            imax = int(np.argmax(t))
            out[name] = dict(mean=float(np.average(t, weights=a)), max=float(t.max()), p99=p99,
                             frac_above_hi=float(a[t > TAU_HI].sum() / a.sum()),
                             frac_above_lo=float(a[t > TAU_LO].sum() / a.sum()),
                             at_max_xy_mm=[round(float(x[m][imax]), 2), round(float(y[m][imax]), 2)])
        return out

    def pressures(self):
        """Pa over the box (pRefPoint): inlet static (area-weighted over the inlet faces), inlet total (+ the exit's
        dynamic head), outlet face static."""
        res = {}
        hz = self.lay["zn1"] - self.lay["zn0"]
        ps, ws = [], []
        for p, v in self.meta["inlet"].items():
            if p in self.pb:
                vals = np.atleast_1d(self.pb[p])
                ps.append(float(np.mean(vals)))
                x0, x1 = self.meta["inlet_cols"].get(p[2:].lstrip("0") or "0", [0, 1])
                ws.append(max(1e-9, x1 - x0))
        p_in = float(np.average(ps, weights=ws)) * RHO if ps else float("nan")
        u0 = self.meta["u0"]
        res["inlet_static_Pa"] = p_in
        res["exit_dynamic_Pa"] = 0.5 * RHO * u0 ** 2
        res["inlet_total_Pa"] = p_in + 0.5 * RHO * u0 ** 2
        res["outlet_static_Pa"] = float(np.mean(np.atleast_1d(self.pb.get("outlet", np.nan)))) * RHO
        res["u_exit_m_s"] = u0
        return res

    def fume(self, step=2.0, ds=0.25, max_len=600.0):
        p = self.s["plate"]
        w = p["w"] if p["shape"] == "rect" else p["d"]
        l = p["l"] if p["shape"] == "rect" else p["d"]
        c = self.s["col"]
        lay = self.lay
        pts = []
        xs = [0.0] if self.mode == "2d" else np.arange(step / 2, w / 2, step)
        for z in (0.5, 1.0, 2.0, 3.0):
            for xx in xs:
                for yy in np.arange(-l / 2 + step / 2, l / 2, step):
                    if self.mode == "2d" or self.plate_mask(np.array([xx]), np.array([yy]))[0]:
                        pts.append((xx, yy, z))
        P = np.array(pts, float)
        n = len(P)
        state = np.zeros(n, int)          # 0 moving, 1 caught, 2 escaped, 3 stalled
        L = np.zeros(n)
        xlim = max(self.s["noz"]["w"], c["w"]) / 2 + 20.0
        for _ in range(int(max_len / ds) + 10):
            mv = state == 0
            if not mv.any():
                break
            Q = P[mv]
            u1 = self.vel(Q)
            sp = np.linalg.norm(u1, axis=1)
            slow = sp < 1e-3
            dt = ds / np.maximum(sp, 1e-3)
            Qm = Q + 0.5 * dt[:, None] * u1 * 1.0
            u2 = self.vel(Qm)
            Qn = Q + dt[:, None] * u2
            Qn[:, 2] = np.maximum(Qn[:, 2], 0.02)
            P[mv] = Qn
            L[mv] += ds
            idx = np.where(mv)[0]
            caught = (Qn[:, 1] >= lay["yc"] - 0.25) & (Qn[:, 2] >= c["z0"] - 0.5) & (Qn[:, 2] <= c["z1"] + 0.5)
            if self.mode == "3d":
                caught &= np.abs(Qn[:, 0]) <= c["w"] / 2 + 0.5
            esc = (Qn[:, 2] > 30.0) | (Qn[:, 1] < lay["yn"] - 1.0) | (Qn[:, 1] > lay["yc"] + 0.5)
            if self.mode == "3d":
                esc |= np.abs(Qn[:, 0]) > xlim
            stall = slow | (L[idx] >= max_len)
            state[idx[caught]] = 1
            state[idx[~caught & esc]] = 2
            state[idx[~caught & ~esc & stall]] = 3
        state[state == 0] = 3
        zs = P[:, 2]
        out = dict(n=int(n), caught=float(np.mean(state == 1)), escaped=float(np.mean(state == 2)),
                   stalled=float(np.mean(state == 3)))
        z0s = np.array([q[2] for q in pts])
        out["caught_by_height"] = {f"{z:g}mm": float(np.mean(state[z0s == z] == 1)) for z in (0.5, 1.0, 2.0, 3.0)}
        return out

    def spatter(self, gas_on=True, n_pts=25):
        """Fractions of the launched droplets that end on the build area, the plate (outside the build area), the
        collector, elsewhere, or still airborne after 3 s; per alloy and size, and the mean over sizes."""
        rng = np.random.default_rng(SEED)
        b = self.s["build"]
        # launch points on the build area (x >= 0 half in 3d; mirrored)
        pts = []
        need = n_pts * N_AZ * 8 * 3
        while len(pts) < need:
            if b["kind"] == "rects":
                r = b["rects"][rng.integers(len(b["rects"]))]
                xx, yy = rng.uniform(r[0], r[1]), rng.uniform(r[2], r[3])
            else:
                rr, th = (b["d"] / 2) * math.sqrt(rng.uniform()), rng.uniform(0, 2 * math.pi)
                xx, yy = rr * math.cos(th), rr * math.sin(th)
            pts.append((xx, yy))
        pts = np.array(pts)
        launches = []
        kp = 0
        for mat, rho_p in MATERIALS.items():
            for d_um in DIAMETERS_UM:
                for v0 in SPEEDS:
                    for el in ELEVATIONS:
                        npt = n_pts * (N_AZ if el == 90.0 else 1)
                        for q in range(npt):
                            x0, y0 = pts[kp % len(pts)]
                            kp += 1
                            if el == 90.0:
                                azs = [rng.uniform(0, 2 * math.pi)]
                            else:
                                a0 = rng.uniform(0, 2 * math.pi)
                                azs = [a0 + 2 * math.pi * i / N_AZ for i in range(N_AZ)]
                            for az in azs:
                                e = math.radians(el)
                                launches.append((x0, y0, 0.05, v0 * math.cos(e) * math.cos(az),
                                                 v0 * math.cos(e) * math.sin(az), v0 * math.sin(e), rho_p, d_um * 1e-6,
                                                 list(MATERIALS).index(mat), DIAMETERS_UM.index(d_um)))
        A = np.array(launches)
        P = A[:, 0:3].copy()            # mm
        V = A[:, 3:6].copy()            # m/s
        rho_p, dp = A[:, 6], A[:, 7]
        n = len(A)
        tau_p = rho_p * dp ** 2 / (18 * MU)
        gb = -G * (1 - RHO / rho_p)
        fate = np.zeros(n, int)        # 0 flying 1 build 2 plate 3 collector 4 elsewhere 5 airborne
        t = np.zeros(n)
        lay, c, ch = self.lay, self.s["col"], self.s["chamber"]
        for _ in range(20000):
            fl = fate == 0
            if not fl.any():
                break
            idx = np.where(fl)[0]
            Q, Vv = P[fl], V[fl]
            ug = self.vel(Q) if gas_on else np.zeros_like(Vv)
            rel = ug - Vv
            Re = RHO * np.linalg.norm(rel, axis=1) * dp[fl] / MU
            fRe = np.where(Re < 1000, 1 + 0.15 * Re ** 0.687, 0.44 * Re / 24)
            te = tau_p[fl] / fRe
            spd = np.linalg.norm(Vv, axis=1) + 1e-9
            ds = np.where(Q[:, 2] < 15.0, 0.2e-3, 1e-3)
            dt = np.minimum(2e-3, ds / spd)
            gvec = np.zeros_like(Vv)
            gvec[:, 2] = gb[fl]
            ueq = ug + gvec * te[:, None]
            ex = np.exp(-dt / te)[:, None]
            Vn = ueq + (Vv - ueq) * ex
            # position: exact for the exponential relaxation
            dP = ueq * dt[:, None] + (Vv - ueq) * te[:, None] * (1 - ex)
            Qn = Q + dP * 1e3
            P[fl], V[fl] = Qn, Vn
            t[fl] += dt
            x, y, z = Qn[:, 0], Qn[:, 1], Qn[:, 2]
            ax = np.abs(x)
            down = z <= 0.0
            inb = self.build_mask(x, y)
            inp = self.plate_mask(x, y)
            colh = (y >= lay["yc"]) & (z >= c["z0"]) & (z <= c["z1"]) & ((ax <= c["w"] / 2) if self.mode != "2d" else True)
            noz = (y <= lay["yn"]) & (y >= lay["yn_back"]) & (z <= lay["noz_bh"]) & ((ax <= lay["xn"]) if self.mode != "2d" else True)
            colb = (y >= lay["yc"]) & (y <= lay["yc_back"]) & (z <= lay["col_bh"]) & ((ax <= lay["xc"]) if self.mode != "2d" else True)
            out = (z >= ch["zt"]) | (y <= ch["y0"]) | (y >= ch["y1"]) | (ax >= ch["xh"])
            f = np.zeros(len(idx), int)
            f[down & inb] = 1
            f[down & ~inb & inp] = 2
            f[(f == 0) & colh] = 3
            f[(f == 0) & (down | noz | colb | out)] = 4
            f[(f == 0) & (t[fl] >= 3.0)] = 5
            fate[idx] = f
        fate[fate == 0] = 5
        res = {}
        names = ["build", "plate", "collector", "elsewhere", "airborne"]
        for mi, mat in enumerate(MATERIALS):
            mm = A[:, 8] == mi
            per = {}
            for di, d_um in enumerate(DIAMETERS_UM):
                sel = mm & (A[:, 9] == di)
                per[f"{d_um}um"] = {nm: float(np.mean(fate[sel] == k + 1)) for k, nm in enumerate(names)}
            res[mat] = dict(by_size=per, mean_over_sizes={nm: float(np.mean([per[s][nm] for s in per])) for nm in names})
        res["n"] = int(n)
        return res


def metrics(case, spatter=False):
    c = Case(case)
    log = (c.case / "log.simpleFoam").read_text()
    res_p = re.findall(r"Solving for p, Initial residual = ([\d.eE+-]+)", log)
    cm = (c.case / "log.checkMesh").read_text()
    out = dict(case=str(case), res=c.meta["res"], cells=c.meta["ncells"], mode=c.mode, time=c.t.name,
               spec=c.s, checkMesh_ok=("Mesh OK" in cm), p_residual_last=float(res_p[-1]) if res_p else None,
               sheet=c.sheet(), shear=c.shear(), pressure=c.pressures(), fume=c.fume())
    yp = c.t / "yPlus"
    if yp.exists():
        _, yb = read_field(yp, ["floor"])
        out["yplus_floor_max"] = float(np.max(yb["floor"])) if "floor" in yb else None
        out["yplus_floor_mean"] = float(np.mean(yb["floor"])) if "floor" in yb else None
    if spatter:
        out["spatter"] = c.spatter(True)
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("metrics",))
    ap.add_argument("case")
    ap.add_argument("--spatter", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    m = metrics(a.case, a.spatter)
    js = json.dumps(m, indent=1)
    if a.out:
        pathlib.Path(a.out).write_text(js)
    sh, sp = m["sheet"]["z3"], m["shear"]["plate"]
    print(f"{a.case}: cells {m['cells']}, 3 mm mean {sh['mean']:.3f} m/s, share>=2.5 {sh['share_ge_2p5']:.3f}, "
          f"tau max {sp['max']:.4f} mean {sp['mean']:.4f} Pa, >0.118 {sp['frac_above_hi']:.4f}, fume caught "
          f"{m['fume']['caught']:.3f}, p_tot {m['pressure']['inlet_total_Pa']:.1f} Pa, y+max {m.get('yplus_floor_max')}")
