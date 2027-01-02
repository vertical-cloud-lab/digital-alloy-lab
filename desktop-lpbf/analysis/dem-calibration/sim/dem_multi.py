#!/usr/bin/env python3
"""Real-size 3D DEM of the lab's powders, K contact-parameter sets per GPU simulation (Chrono DEM-Engine 3.2).

Every particle is a sphere at its true diameter, drawn from the powder's measured size classes
(psd/<name>.json, 29-40 classes). No coarse graining.

Why K sets per simulation: on one L40S, DEME runs about 5,000 steps/s whether it has 7k or 150k particles
(it is latency-bound below about 150k; 620k particles still run at 2,000 steps/s). So K independent setups, each with
its own particle material (contact parameters) in its own container or lane, cost about the same wall time as one.
Sets never touch each other.

Contact model (FORCE_MODEL, a DEME custom force model): Hertz-Mindlin + JKR adhesion (work of adhesion w; pull-off
1.5*pi*w*R*) + constant-directional-torque rolling resistance. See posterior_v0.json "contact_model".

Modes (cfg["mode"]):
  bulk    per set, a poured column and a cup side by side on one floor. Poured packing fraction in both; then the
          columns are removed (column collapse -> heap angle); then floor and cups are tapped (tapped packing,
          Hausner ratio).
  spread  per set, one lane of a plate between frictionless walls (mesh separators); one recoater (silicone cord or
          blade, an infinite cylinder along y) sweeps all lanes at once: layer packing fraction, coverage, roughness,
          voids, size segregation, agglomerates.

Changes in session 3 (2026-12-17, 23:26 UTC): the time step is also limited by the stiffest JKR contact (jkr_dt;
the Rayleigh step alone let high-w sets at 1 MPa diverge); the rolling torque is capped (RR_ETA): uncapped, it made the smallest
grains' spin diverge (6 of the first 22 runs at 1 MPa stopped with "max velocity exceeded"; every run before this fix
is set aside as invalid); the tool now sweeps the whole plate (the old travel stopped its lowest
point short of the measuring window, so the window held the pushed pile: phi_layer 1.03 in the smoke test); tapping
runs in chunks with a packing measurement after each (convergence curve); spread reports phi_layer_eff (packing within
the deposited layer's own mean thickness) and n_above_gap. From 01:10 UTC the heap test puts walls on the domain box
(domain_bc "all"): six heap runs diverged about 0.08 s after release, when a free-rolling set's grains left the box;
the spread test gets the same walls and more room at both ends of the lane (spread run s07 diverged the same way).

Usage: python dem_multi.py cfg.json outdir [--device 0]
cfg: {"mode", "psd", "E", "nu", "rho", "sets": [{w_pp, w_pw, mu_pp, mu_pw, mur_pp, mur_pw, e_pp, e_pw}, ...], "geom", ...}
Units: SI in Python; the solver runs in um, us and pg (DEME treats values below 1e-12 as zero).
"""
import argparse
import hashlib
import json
import math
import os
import socket
import subprocess
import sys
import time

import numpy as np
from scipy.spatial import cKDTree

FORCE_MODEL = r"""
// Hertz-Mindlin + JKR adhesion + constant-directional-torque rolling resistance (issue 501).
{
    float E_cnt, G_cnt, CoR_cnt, mu_cnt, Crr_cnt, w_cnt;
    {
        float E_A = E[bodyAMatType];
        float nu_A = nu[bodyAMatType];
        float E_B = E[bodyBMatType];
        float nu_B = nu[bodyBMatType];
        matProxy2ContactParam<float>(E_cnt, G_cnt, E_A, nu_A, E_B, nu_B);
        CoR_cnt = CoR[bodyAMatType][bodyBMatType];
        mu_cnt = mu[bodyAMatType][bodyBMatType];
        Crr_cnt = Crr[bodyAMatType][bodyBMatType];
        w_cnt = wadh[bodyAMatType][bodyBMatType];
    }
    const float invRA = (ARadius < 1e3f) ? 1.f / ARadius : 0.f;
    const float invRB = (BRadius < 1e3f) ? 1.f / BRadius : 0.f;
    const float Rs = 1.f / (invRA + invRB);
    const float dlt = (float)overlapDepth;
    float a = 0.f, Fe = 0.f, Fpo = 0.f;
    bool active = false;
    if (w_cnt > 0.f) {
        const float ac = cbrtf(deme::PI * w_cnt * Rs * Rs / (8.f * E_cnt));
        const float dc = -3.f * ac * ac / Rs;
        if (dlt > 0.f) jkr_on = 1.f;
        if (jkr_on > 0.5f && dlt > dc) {
            active = true;
            const float c = sqrtf(2.f * deme::PI * w_cnt / E_cnt);
            const float a0 = cbrtf(4.5f * deme::PI * w_cnt * Rs * Rs / E_cnt);
            // safeguarded Newton on g(a) = a^2/R - c*sqrt(a) - delta (convex, increasing for a > a_c)
            float lo = ac, hi = a0 + sqrtf(Rs * fmaxf(dlt, 0.f)) + 1e-12f;
            a = hi;
            for (int it = 0; it < 40; it++) {
                const float sa = sqrtf(a);
                const float g = a * a / Rs - c * sa - dlt;
                if (g > 0.f) hi = a; else lo = a;
                const float gp = 2.f * a / Rs - 0.5f * c / sa;
                float an = (gp > 0.f) ? a - g / gp : 0.5f * (lo + hi);
                if (!(an > lo && an < hi)) an = 0.5f * (lo + hi);
                const bool done = fabsf(an - a) <= 1e-6f * a;
                a = an;
                if (done) break;
            }
            const float a3 = a * a * a;
            Fe = 4.f * E_cnt * a3 / (3.f * Rs) - sqrtf(8.f * deme::PI * w_cnt * E_cnt * a3);
            Fpo = 1.5f * deme::PI * w_cnt * Rs;
            if (!isfinite(Fe)) { Fe = 0.f; a = ac; }
        } else {
            jkr_on = 0.f;
        }
    } else if (dlt > 0.f) {
        active = true;
        a = sqrtf(Rs * dlt);
        Fe = 4.f / 3.f * E_cnt * a * dlt;
    }
    if (active) {
        float3 rotVelCPA = cross(ARotVel, locCPA);
        float3 rotVelCPB = cross(BRotVel, locCPB);
        applyOriQToVector3(rotVelCPA, AOriQ);
        applyOriQToVector3(rotVelCPB, BOriQ);
        const float3 velB2A = (ALinVel + rotVelCPA) - (BLinVel + rotVelCPB);
        const float vn = dot(velB2A, B2A);
        const float3 vt = velB2A - vn * B2A;
        float3 delta_tan = make_float3(delta_tan_x, delta_tan_y, delta_tan_z);
        delta_tan += ts * vt;
        delta_tan -= dot(delta_tan, B2A) * B2A;
        const float m_eff = (AOwnerMass * BOwnerMass) / (AOwnerMass + BOwnerMass);
        const float loge = (CoR_cnt < DEME_TINY_FLOAT) ? logf(DEME_TINY_FLOAT) : logf(CoR_cnt);
        const float beta = loge / sqrtf(loge * loge + deme::PI_SQUARED);
        const float Sn = 2.f * E_cnt * a;
        const float gn = 2.f * sqrtf(5.f / 6.f) * beta * sqrtf(Sn * m_eff);
        force += (Fe + gn * vn) * B2A;
        const float Nload = fmaxf(Fe + 2.f * Fpo, 0.f);
        if (mu_cnt > 0.f) {
            const float kt = 8.f * G_cnt * a;
            const float gt = -2.f * sqrtf(5.f / 3.f) * beta * sqrtf(m_eff * kt);
            float3 ftan = -kt * delta_tan - gt * vt;
            const float ft = length(ftan);
            const float ftmax = mu_cnt * Nload;
            if (ft > ftmax) {
                ftan = (ftmax / ft) * ftan;
                delta_tan = (ftan + gt * vt) / (-kt);
            }
            force += ftan;
        } else {
            delta_tan = make_float3(0.f, 0.f, 0.f);
        }
        if (Crr_cnt > 0.f) {
            float3 omegaA = ARotVel, omegaB = BRotVel;
            applyOriQToVector3(omegaA, AOriQ);
            applyOriQToVector3(omegaB, BOriQ);
            const float3 wrel = omegaA - omegaB;
            const float3 wroll = wrel - dot(wrel, B2A) * B2A;
            const float wl = length(wroll);
            if (wl > 1e-20f) {
                // Type A (constant directional torque, mu_r R* N), capped so that one contact cannot reverse the
                // pair's relative rolling within a step: |M| <= RR_ETA * I_eff * |w_roll| / dt. Without the cap the
                // torque on a 10 um grain under JKR load flips its spin by ~1e3-1e4 rad/s per step (session 3 bug).
                const float invIA = (ARadius < 1e3f) ? 1.f / (0.4f * AOwnerMass * ARadius * ARadius) : 0.f;
                const float invIB = (BRadius < 1e3f) ? 1.f / (0.4f * BOwnerMass * BRadius * BRadius) : 0.f;
                const float Ieff = 1.f / fmaxf(invIA + invIB, 1e-30f);
                const float Mmag = fminf(Crr_cnt * Nload * Rs, RR_ETA * Ieff * wl / ts);
                const float3 Mr = -(Mmag / wl) * wroll;
                A_only_torque += Mr;
                B_only_torque -= Mr;
            }
        }
        delta_tan_x = delta_tan.x;
        delta_tan_y = delta_tan.y;
        delta_tan_z = delta_tan.z;
    } else {
        delta_tan_x = 0.f;
        delta_tan_y = 0.f;
        delta_tan_z = 0.f;
    }
}
"""

RR_ETA = 0.1   # rolling-torque cap: fraction of the relative rolling one contact may remove per step
FORCE_MODEL = FORCE_MODEL.replace("RR_ETA", f"{RR_ETA:.3f}f")

F_FIXED, F_COL, F_CUP, F_TAP, F_GONE, F_TOOL_REST, F_TOOL_MOVE, F_SIDE = 1, 2, 3, 4, 5, 6, 7, 8
F_SET0 = 10   # set k's particles are family F_SET0 + k; contacts between different sets are disabled
DRIVER_SHA256 = hashlib.sha256(open(__file__, "rb").read()).hexdigest()
UL, UT, UM = 1e6, 1e6, 1e15          # m -> um, s -> us, kg -> pg
US = UM / (UL * UT**2)               # Pa -> solver stress
UW = UM / UT**2                      # J/m^2 -> solver
UA = UL / UT**2                      # m/s^2 -> solver
UV = UL / UT                         # m/s -> solver (1)
SET_KEYS = ("w_pp", "w_pw", "mu_pp", "mu_pw", "mur_pp", "mur_pw", "e_pp", "e_pw")


def L(v):
    return [float(x) * UL for x in v] if hasattr(v, "__len__") else float(v) * UL


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def rayleigh(R, E, nu, rho):
    G = E / (2 * (1 + nu))
    return math.pi * R * math.sqrt(rho / G) / (0.1631 * nu + 0.8766)


def jkr_dt(rmin, wmax, E, nu, rho, wdt=0.25):
    """Time step that resolves the stiffest JKR contact: the smallest grain against a large one (R* ~ rmin) at its
    zero-load JKR contact radius a0 = (9 pi w R*^2 / (2 E*))^(1/3). The tangential spring 8 G* a0 acts on the
    contact point's effective mass m/3.5 (translation plus rotation of a sphere), the normal one (~3 E* a0 near
    equilibrium) on m. Returns wdt / omega_max. At E = 1 MPa and w = 4 mJ/m^2, a0/R ~ 0.25 and this is ~half the
    Rayleigh step; at 50 MPa it is close to the Rayleigh step."""
    if wmax <= 0:
        return float("inf")
    Es = E / (2 * (1 - nu ** 2))
    G = E / (2 * (1 + nu))
    Gs = G / (2 * (2 - nu))
    a0 = (9 * math.pi * wmax * rmin ** 2 / (2 * Es)) ** (1 / 3)
    m = rho * 4 / 3 * math.pi * rmin ** 3
    om = max(math.sqrt(8 * Gs * a0 / (m / 3.5)), math.sqrt(3 * Es * a0 / m))
    return wdt / om


def load_psd(path):
    p = json.load(open(path))
    d = np.array(p["d_um"], float) * 1e-6
    nf = np.array(p["nfrac"], float)
    return p, d, nf / nf.sum()


def mean_particle_volume(d, nf):
    return float((nf * math.pi / 6 * d**3).sum())


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rsa_place(radii, lo, hi, rng, log=print):
    """Random sequential addition, largest first, in batches; grows the box upward if it jams."""
    lo = np.asarray(lo, float).copy()
    hi = np.asarray(hi, float).copy()
    n = len(radii)
    order = np.argsort(-radii)
    pos = np.full((n, 3), np.nan)
    P = np.zeros((0, 3))
    R = np.zeros(0)
    tree = None
    pending = order
    batch = max(4000, n // 25)
    stall = 0
    while len(pending):
        take, rest = pending[:batch], pending[batch:]
        r = radii[take]
        span = np.maximum(hi - lo - 2 * r[:, None], 1e-12)
        cand = lo + r[:, None] + rng.random((len(take), 3)) * span
        ok = np.ones(len(take), bool)
        if len(P):
            k = min(32, len(P))
            dist, ii = tree.query(cand, k=k, distance_upper_bound=float(r.max() + R.max()))
            if k == 1:
                dist, ii = dist[:, None], ii[:, None]
            valid = np.isfinite(dist)
            Rn = np.where(valid, R[np.minimum(ii, len(R) - 1)], 0.0)
            ok &= ~(valid & (dist < (r[:, None] + Rn) * 1.0005)).any(axis=1)
        ci = np.where(ok)[0]
        if len(ci) > 1:
            t2 = cKDTree(cand[ci])
            pairs = t2.query_pairs(2 * float(r[ci].max()) * 1.0005, output_type="ndarray")
            if len(pairs):
                a, b = ci[pairs[:, 0]], ci[pairs[:, 1]]
                dd = np.linalg.norm(cand[a] - cand[b], axis=1)
                bad = dd < (r[a] + r[b]) * 1.0005
                ok[np.unique(np.maximum(a[bad], b[bad]))] = False
        acc = np.where(ok)[0]
        pos[take[acc]] = cand[acc]
        if len(acc):
            P = np.vstack([P, cand[acc]])
            R = np.concatenate([R, r[acc]])
            tree = cKDTree(P)
        pending = np.concatenate([take[~ok], rest])
        frac = len(acc) / max(len(take), 1)
        if frac < 0.05:
            stall += 1
            hi[2] += 0.1 * (hi[2] - lo[2])
            log(f"  rsa: acceptance {frac:.3f}; box top raised to {hi[2]*1e3:.3f} mm")
        if stall > 40:
            raise RuntimeError("RSA could not place all particles")
    return pos


class Sim:
    def __init__(self, cfg, outdir, device=0):
        import deme
        self.deme = deme
        self.cfg = cfg
        self.out = outdir
        os.makedirs(outdir, exist_ok=True)
        self.logf = open(os.path.join(outdir, "log.txt"), "a")
        self.rng = np.random.default_rng(cfg.get("seed", 1))
        self.solver = deme.DEMSolver([device])
        s = self.solver
        s.SetVerbosity(cfg.get("verbosity", "ERROR"))
        s.SetOutputFormat("CSV")
        s.SetOutputContent(["ABSV", "FAMILY"])
        self.sets = cfg["sets"]
        for m in self.sets:
            for k in SET_KEYS:
                assert k in m, f"set is missing {k}"
        self.E, self.nu, self.rho = float(cfg["E"]), float(cfg.get("nu", 0.33)), float(cfg.get("rho", 2670.0))
        fm = s.DefineContactForceModel(FORCE_MODEL)
        fm.SetMustHaveMatProp({"E", "nu", "CoR", "mu", "Crr", "wadh"})
        fm.SetMustPairwiseMatProp({"CoR", "mu", "Crr", "wadh"})
        fm.SetPerContactWildcards({"delta_tan_x", "delta_tan_y", "delta_tan_z", "jkr_on"})
        self.mat_p = [s.LoadMaterial({"E": self.E * US, "nu": self.nu, "CoR": m["e_pp"], "mu": m["mu_pp"],
                                      "Crr": m["mur_pp"], "wadh": m["w_pp"] * UW}) for m in self.sets]
        Ew = float(cfg.get("E_wall", self.E))
        self.mat_w = s.LoadMaterial({"E": Ew * US, "nu": 0.3, "CoR": 0.5, "mu": 0.4, "Crr": 0.05, "wadh": 0.0})
        self.mat_s = s.LoadMaterial({"E": Ew * US, "nu": 0.3, "CoR": 0.5, "mu": 0.0, "Crr": 0.0, "wadh": 0.0})
        t = cfg.get("tool", {})
        self.mat_t = s.LoadMaterial({"E": t.get("E", 3e6) * US, "nu": t.get("nu", 0.45), "CoR": t.get("e", 0.3),
                                     "mu": t.get("mu", 0.6), "Crr": 0.05, "wadh": 0.0})
        for mp, m in zip(self.mat_p, self.sets):
            for name, val in (("CoR", m["e_pw"]), ("mu", m["mu_pw"]), ("Crr", m["mur_pw"]), ("wadh", m["w_pw"] * UW)):
                s.SetMaterialPropertyPair(name, mp, self.mat_w, val)
            for name, val in (("CoR", 0.5), ("mu", 0.0), ("Crr", 0.0), ("wadh", 0.0)):
                s.SetMaterialPropertyPair(name, mp, self.mat_s, val)
            for name, val in (("CoR", t.get("e", 0.3)), ("mu", t.get("mu", 0.6)), ("Crr", m["mur_pw"]),
                              ("wadh", m["w_pw"] * t.get("w_factor", 1.0) * UW)):
                s.SetMaterialPropertyPair(name, mp, self.mat_t, val)
        for i in range(len(self.mat_p)):       # cross-set pairs never touch; set them explicitly (no averaging warnings)
            for j in range(i + 1, len(self.mat_p)):
                for name in ("CoR", "mu", "Crr", "wadh"):
                    s.SetMaterialPropertyPair(name, self.mat_p[i], self.mat_p[j], 0.0 if name != "CoR" else 0.5)
        for a, b in ((self.mat_w, self.mat_s), (self.mat_w, self.mat_t), (self.mat_s, self.mat_t)):
            for name in ("CoR", "mu", "Crr", "wadh"):
                s.SetMaterialPropertyPair(name, a, b, 0.0 if name != "CoR" else 0.5)
        self.psd, self.d_cls, self.nf = load_psd(cfg["psd"])
        self.templates = [[s.LoadSphereType(self.rho * 4 / 3 * math.pi * (d / 2) ** 3 * UM, d / 2 * UL, mp)
                           for d in self.d_cls] for mp in self.mat_p]
        self.d50v = float(self.psd.get("vol_D50_um", 40.0)) * 1e-6
        rmin = float(self.d_cls.min() / 2)
        dt_r = cfg.get("dt_frac", 0.2) * rayleigh(rmin, self.E, self.nu, self.rho)
        dt_j = jkr_dt(rmin, max([m["w_pp"] for m in self.sets] + [m["w_pw"] for m in self.sets]), self.E, self.nu,
                      self.rho, cfg.get("jkr_wdt", 0.25))
        self.dt = (cfg.get("dt") or min(dt_r, dt_j)) * cfg.get("dt_scale", 1.0)
        self.dt_rule = {"rayleigh": dt_r, "jkr": dt_j, "dt_scale": cfg.get("dt_scale", 1.0), "used": self.dt}
        self.meta = {"start_utc": now(), "host": socket.gethostname(), "slurm_job": os.environ.get("SLURM_JOB_ID"),
                     "slurm_array": os.environ.get("SLURM_ARRAY_JOB_ID"), "task": os.environ.get("SLURM_ARRAY_TASK_ID"),
                     "deme_version": getattr(deme, "__version__", "?"), "driver_sha256": DRIVER_SHA256, "dt": self.dt,
                     "rmin": rmin, "gpu": self._gpu_name(), "n_sets": len(self.sets), "phases": [],
                     "dt_rule": self.dt_rule}
        self.log(f"start {json.dumps(self.meta)}")

    def _gpu_name(self):
        try:
            return subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader", "-i",
                                   os.environ.get("CUDA_VISIBLE_DEVICES", "0").split(",")[0]],
                                  capture_output=True, text=True, timeout=20).stdout.strip()
        except Exception:
            return "?"

    def log(self, msg):
        line = f"[{now()}] {msg}"
        print(line, flush=True)
        self.logf.write(line + "\n")
        self.logf.flush()

    def make_particles(self, n, lo, hi, keep=None):
        idx = self.rng.choice(len(self.d_cls), size=n, p=self.nf)
        radii = self.d_cls[idx] / 2
        pos = rsa_place(radii, lo, hi, self.rng, log=lambda m: None)
        if keep is not None:
            m = keep(pos, radii)
            pos, idx = pos[m], idx[m]
        return pos, idx

    def add_all(self, pos, idx, sid):
        """Add particles; set k gets family F_SET0 + k and never touches another set (ghost superposition)."""
        pos, idx, sid = np.asarray(pos), np.asarray(idx), np.asarray(sid)
        order = np.argsort(sid, kind="stable")
        pos, idx, sid = pos[order], idx[order], sid[order]
        for k in range(len(self.sets)):
            m = sid == k
            if not m.any():
                continue
            batch = self.solver.AddClumps([self.templates[k][i] for i in idx[m]], (pos[m] * UL).tolist())
            batch.SetFamily(F_SET0 + k)
        K = len(self.sets)
        for i in range(K):
            self.solver.DisableContactBetweenFamilies(F_SET0 + i, F_GONE)
            for j in range(i + 1, K):
                self.solver.DisableContactBetweenFamilies(F_SET0 + i, F_SET0 + j)
        self.n_particles = len(idx)
        self.p_idx = idx
        self.p_set = sid
        self.p_rad = self.d_cls[self.p_idx] / 2
        return pos, idx, sid

    def ext(self, family):
        o = self.solver.AddExternalObject()
        o.SetMass(1e18)
        o.SetMOI([1e18, 1e18, 1e18])
        o.SetFamily(family)
        return o

    def common_setup(self, box, vmax=2.0, bc="none"):
        s = self.solver
        s.InstructBoxDomainDimension(tuple(L(box[0])), tuple(L(box[1])), tuple(L(box[2])))
        # "all" puts walls (wall material) on the six faces of the box. DEME stores positions as voxel indices inside
        # the box, so a grain that leaves it can wrap to a garbage position and blow up the run: free-rolling sets in
        # the heap test reach the box edge about 0.08 s after release, which is where six heap runs diverged.
        bc = self.cfg.get("domain_bc", bc)
        s.InstructBoxDomainBoundingBC(bc, self.mat_w)
        self.meta["domain_bc"] = bc
        s.SetTimeStepSize(self.dt * UT)
        s.SetGravitationalAcceleration([0, 0, -9.81 * UA])
        s.SetExpandSafetyType("auto")
        s.SetExpandSafetyAdder(self.cfg.get("expand_adder", 0.2))
        s.SetMaxVelocity(vmax)
        s.SetErrorOutVelocity(self.cfg.get("error_out_vel", 200.0))
        wmax = max([max(m["w_pp"], m["w_pw"]) for m in self.sets] + [1e-12])
        Rbig = float(self.d_cls.max())
        Es = self.E / (2 * (1 - self.nu ** 2))
        ac = (math.pi * wmax * Rbig**2 / (8 * Es)) ** (1 / 3)
        dc = 3 * ac**2 / Rbig
        margin = float(self.cfg.get("extra_margin", max(0.002 * self.d_cls.min(), 2.5 * dc)))
        self.meta["extra_margin"] = margin
        self.meta["jkr_sep_max"] = dc
        for k in range(len(self.sets)):
            s.SetFamilyExtraMargin(F_SET0 + k, margin * UL)
        self.vel_insp = s.CreateInspector("clump_max_absv")

    def initialize(self):
        t0 = time.time()
        self.solver.Initialize()
        self.meta["init_s"] = time.time() - t0
        self.log(f"initialized in {self.meta['init_s']:.1f} s; n={self.n_particles}, sets={len(self.sets)}, dt={self.dt:.3e} s")
        self.steps = 0
        self.wall_dyn = 0.0
        self.t_sim = 0.0

    def run(self, t):
        t0 = time.time()
        self.solver.DoDynamicsThenSync(t * UT)
        el = time.time() - t0
        self.wall_dyn += el
        self.steps += int(round(t / self.dt))
        self.t_sim += t
        return el

    def run_until_settled(self, t_max, chunk, v_tol, t_min=0.0):
        t = 0.0
        v = float("nan")
        while t < t_max - 1e-12:
            self.run(chunk)
            t += chunk
            v = self.vel_insp.GetValue() / UV
            if t >= t_min and v < v_tol:
                break
        return t, v

    def owner_offset(self):
        if getattr(self, "_off", None) is None:
            N = self.solver.GetNumOwners()
            fam = np.array(self.solver.GetOwnerFamily(0, N), int)
            powder = np.where((fam >= F_SET0) & (fam < F_SET0 + len(self.sets)))[0]
            off = int(powder.min()) if len(powder) else 0
            if len(powder) != self.n_particles or powder.max() - off + 1 != self.n_particles:
                self.log(f"warning: powder owners not contiguous ({len(powder)} vs {self.n_particles}); using 0")
                off = 0
            self._off = off
        return self._off

    def positions(self):
        n = self.n_particles
        off = self.owner_offset()
        return np.array(self.solver.GetOwnerPosition(off, n), float) / UL

    def snapshot(self, tag, pos=None):
        """Checkpoint at the end of a phase: every phase gets its own file, never overwritten."""
        pos = self.positions() if pos is None else pos
        fn = os.path.join(self.out, f"state_{len(self.meta['phases']):02d}_{tag}.npz")
        np.savez_compressed(fn, pos=pos.astype(np.float32), rad=self.p_rad.astype(np.float32),
                            cls=self.p_idx.astype(np.int16), set=self.p_set.astype(np.int16), t_sim=self.t_sim)
        self.meta["phases"].append({"tag": tag, "t_sim": self.t_sim, "utc": now(), "steps": self.steps,
                                    "wall_dyn_s": self.wall_dyn, "file": os.path.basename(fn)})
        self.log(f"phase {tag}: t_sim {self.t_sim:.4f} s, {self.steps} steps, {self.steps / max(self.wall_dyn, 1e-9):.0f} steps/s")
        return pos

    def save(self, results):
        self.meta.update({"end_utc": now(), "steps": self.steps, "dyn_wall_s": self.wall_dyn,
                          "steps_per_s": self.steps / max(self.wall_dyn, 1e-9), "n_particles": self.n_particles,
                          "particle_steps_per_s": self.steps / max(self.wall_dyn, 1e-9) * self.n_particles})
        out = {"cfg": self.cfg, "meta": self.meta, "results": results}
        with open(os.path.join(self.out, "result.json"), "w") as f:
            json.dump(out, f, indent=1, default=float)
        self.log(f"done: {self.meta['steps_per_s']:.0f} steps/s, {self.meta['particle_steps_per_s']:.3g} particle-steps/s")


# ---------------- metrics ----------------
def solid_fraction_mc(pos, rad, region, n=200000, rng=None):
    """Monte Carlo solid fraction inside region(pts)->bool sampled from bounding box."""
    rng = rng or np.random.default_rng(0)
    lo, hi, inside = region
    pts = lo + rng.random((n * 3, 3)) * (hi - lo)
    pts = pts[inside(pts)][:n]
    tree = cKDTree(pos)
    k = 12
    dist, ii = tree.query(pts, k=k, distance_upper_bound=float(rad.max()))
    valid = np.isfinite(dist)
    rr = np.where(valid, rad[np.minimum(ii, len(rad) - 1)], 0)
    hit = (valid & (dist < rr)).any(axis=1)
    return float(hit.mean()), int(len(pts))


def coordination(pos, rad, sel, tol=1.002):
    tree = cKDTree(pos)
    pairs = tree.query_pairs(2 * float(rad.max()) * tol, output_type="ndarray")
    d = np.linalg.norm(pos[pairs[:, 0]] - pos[pairs[:, 1]], axis=1)
    c = d < (rad[pairs[:, 0]] + rad[pairs[:, 1]]) * tol
    pairs = pairs[c]
    z = np.bincount(pairs.ravel(), minlength=len(pos))
    return float(z[sel].mean()) if sel.any() else float("nan"), pairs


def pack_metrics(pos, rad, Rc, d50, tag):
    """pos relative to the container axis; floor at the lowest particle bottom."""
    pos = pos.copy()
    pos[:, 2] -= float((pos[:, 2] - rad).min())
    rr = np.hypot(pos[:, 0], pos[:, 1])
    core = rr < Rc - 3 * d50
    top_c = np.quantile(pos[core, 2] + rad[core], 0.98) if core.any() else pos[:, 2].max()
    zlo, zhi = 3 * d50, top_c - 3 * d50
    Rm = Rc - 3 * d50
    if zhi <= zlo + d50 or Rm <= d50:
        return {f"phi_{tag}": float("nan"), f"Z_{tag}": float("nan"), f"bed_height_{tag}": float(top_c)}
    region = (np.array([-Rm, -Rm, zlo]), np.array([Rm, Rm, zhi]),
              lambda p: (np.hypot(p[:, 0], p[:, 1]) < Rm) & (p[:, 2] > zlo) & (p[:, 2] < zhi))
    phi, npts = solid_fraction_mc(pos, rad, region)
    sel = core & (pos[:, 2] > zlo) & (pos[:, 2] < zhi)
    z, _ = coordination(pos, rad, sel)
    return {f"phi_{tag}": phi, f"Z_{tag}": z, f"bed_height_{tag}": float(top_c)}


def heap_metrics(pos, rad, d50, Rc):
    rho = np.hypot(pos[:, 0], pos[:, 1])
    top = pos[:, 2] + rad
    on = top < 1e9
    rmax = np.quantile(rho, 0.995)
    bw = d50
    bins = np.arange(0, rmax + bw, bw)
    hb = np.full(len(bins) - 1, np.nan)
    which = np.digitize(rho, bins) - 1
    for i in range(len(bins) - 1):
        m = which == i
        if m.sum() >= 3:
            hb[i] = np.quantile(top[m], 0.95)
    rc = 0.5 * (bins[:-1] + bins[1:])
    ok = np.isfinite(hb)
    rc, hb = rc[ok], hb[ok]
    hmax = float(np.nanmax(hb)) if len(hb) else 0.0
    sel = (hb > 0.15 * hmax) & (hb < 0.85 * hmax) & (rc > 0.0)
    angle = float("nan")
    angle_fit_n = int(sel.sum())
    if sel.sum() >= 4:
        sl = np.polyfit(rc[sel], hb[sel], 1)[0]
        angle = math.degrees(math.atan(max(-sl, 0)))
    # whole-heap angle: height over run-out radius (radius holding 99 % of mass)
    vol = rad**3
    o = np.argsort(rho)
    cum = np.cumsum(vol[o]) / vol.sum()
    r99 = float(rho[o][np.searchsorted(cum, 0.99)])
    angle_hr = math.degrees(math.atan(hmax / max(r99, 1e-12)))
    return {"heap_angle_deg": angle, "heap_angle_fit_bins": angle_fit_n, "heap_angle_hr_deg": angle_hr,
            "heap_height": hmax, "runout_r99": r99, "runout_ratio": r99 / Rc,
            "profile_r": rc.tolist(), "profile_h": hb.tolist()}


def spread_metrics(pos, rad, d_cls, nf, gap, W, Lp, d50, window=None):
    from scipy import ndimage
    x0, x1 = (window or (0.25 * Lp + 0.5e-3, Lp - 0.3e-3))
    y0, y1 = -W / 2 + 3 * d50, W / 2 - 3 * d50
    inwin = (pos[:, 0] > x0) & (pos[:, 0] < x1) & (pos[:, 1] > y0) & (pos[:, 1] < y1) & (pos[:, 2] < gap + 2 * rad.max())
    A = (x1 - x0) * (y1 - y0)
    V = (4 / 3 * math.pi * rad[inwin] ** 3).sum()
    phi_layer = float(V / (A * gap))
    # raster: 1 um pixels
    px = 1e-6
    nx, ny = int((x1 - x0) / px), int((y1 - y0) / px)
    cover = np.zeros((nx, ny), bool)
    height = np.zeros((nx, ny), np.float32)
    P, Rr = pos[inwin], rad[inwin]
    for (x, y, z), r in zip(P, Rr):
        i0, i1 = max(int((x - r - x0) / px), 0), min(int((x + r - x0) / px) + 1, nx)
        j0, j1 = max(int((y - r - y0) / px), 0), min(int((y + r - y0) / px) + 1, ny)
        if i0 >= i1 or j0 >= j1:
            continue
        xs = x0 + (np.arange(i0, i1) + 0.5) * px
        ys = y0 + (np.arange(j0, j1) + 0.5) * px
        dx2 = (xs[:, None] - x) ** 2 + (ys[None, :] - y) ** 2
        m = dx2 < r * r
        cover[i0:i1, j0:j1] |= m
        h = np.where(m, z + np.sqrt(np.maximum(r * r - dx2, 0)), 0)
        height[i0:i1, j0:j1] = np.maximum(height[i0:i1, j0:j1], h)
    coverage = float(cover.mean())
    hc = height[cover]
    Sa = float(np.mean(np.abs(hc - hc.mean()))) if hc.size else float("nan")
    Sq = float(np.std(hc)) if hc.size else float("nan")
    hmean_all = float(height.mean())
    lab, nv = ndimage.label(~cover)
    sizes = np.bincount(lab.ravel())[1:] * px * px if nv else np.zeros(0)
    big = sizes[sizes >= (d50 ** 2)]
    void_frac_big = float(big.sum() / A)
    void_max_eqd = float(2 * math.sqrt(sizes.max() / math.pi)) if len(sizes) else 0.0
    # size segregation: volume-weighted mean diameter in the layer vs the feed (class distribution)
    dl = 2 * Rr
    if len(dl):
        vw = dl ** 3
        d43_layer = float((vw * dl).sum() / vw.sum())
        o = np.argsort(dl)
        c = np.cumsum(vw[o]) / vw.sum()
        d50v_layer = float(dl[o][np.searchsorted(c, 0.5)])
    else:
        d43_layer = d50v_layer = float("nan")
    vf = nf * d_cls ** 3
    d43_feed = float((vf * d_cls).sum() / vf.sum())
    fine_layer = float(((dl < 20e-6) * dl ** 3).sum() / max((dl ** 3).sum(), 1e-30)) if len(dl) else float("nan")
    fine_feed = float(vf[d_cls < 20e-6].sum() / vf.sum())
    # agglomerates: islands of touching particles in the layer (contact within 0.2 % of radii)
    n_isl = mean_isl = big_isl = float("nan")
    if len(P) > 1:
        tree = cKDTree(P)
        pr = tree.query_pairs(2 * float(Rr.max()) * 1.002, output_type="ndarray")
        if len(pr):
            dd = np.linalg.norm(P[pr[:, 0]] - P[pr[:, 1]], axis=1)
            pr = pr[dd < (Rr[pr[:, 0]] + Rr[pr[:, 1]]) * 1.002]
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        g = coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(P), len(P))) if len(pr) else \
            coo_matrix((len(P), len(P)))
        ncomp, labels = connected_components(g, directed=False)
        cs = np.bincount(labels)
        n_isl = float(ncomp / (A * 1e6))
        mean_isl = float(cs.mean())
        big_isl = float(cs.max() / len(P))
    top_all = (P[:, 2] + Rr) if len(P) else np.zeros(0)
    n_above = int((top_all > gap * 1.02).sum())
    phi_eff = float(V / (A * hmean_all)) if hmean_all > 0 else float("nan")
    return {"phi_layer": phi_layer, "phi_layer_eff": phi_eff, "n_above_gap": n_above, "coverage": coverage, "Sa_um": Sa * 1e6, "Sq_um": Sq * 1e6,
            "mean_height_um": hmean_all * 1e6, "void_frac_big": void_frac_big, "void_max_eqd_um": void_max_eqd * 1e6,
            "n_voids": int(nv), "d43_layer_um": d43_layer * 1e6, "d43_feed_um": d43_feed * 1e6,
            "seg_ratio_d43": d43_layer / d43_feed if d43_feed else float("nan"), "d50v_layer_um": d50v_layer * 1e6,
            "fines_vol_layer": fine_layer, "fines_vol_feed": fine_feed, "islands_per_mm2": n_isl,
            "island_mean_size": mean_isl, "island_largest_frac": big_isl, "n_layer": int(inwin.sum()),
            "window": [x0, x1, y0, y1]}


# ---------------- modes ----------------
def replicate(sim, pos, idx):
    """Common random numbers: every set starts from the same particle positions and sizes."""
    K = len(sim.sets)
    return (np.vstack([pos] * K), np.concatenate([idx] * K), np.repeat(np.arange(K), len(idx)))


def mode_bulk(sim):
    """One cylinder on a floor, K superimposed sets.
    test = "heap": pour -> poured packing -> remove the cylinder (column collapse) -> heap angle.
    test = "tap":  pour -> poured packing -> tap floor and cylinder together -> tapped packing, Hausner ratio."""
    c = sim.cfg
    g = c.get("geom", {})
    test = c.get("test", "heap")
    d50 = sim.d50v
    R = g.get("R_d50", 12) * d50
    H = g.get("H_d50", 24 if test == "heap" else 20) * d50
    phi0 = g.get("phi_init", 0.25)
    vbar = mean_particle_volume(sim.d_cls, sim.nf)
    n = int(math.pi * R**2 * H * 0.58 / vbar / (math.pi / 4))
    keep = lambda p, r: np.hypot(p[:, 0], p[:, 1]) < R - r * 1.001
    pos, idx = sim.make_particles(n, [-R, -R, 0.0], [R, R, H * 0.58 / phi0], keep=keep)
    pos[:, 2] += 0.2 * d50
    pos, idx, sid = sim.add_all(*replicate(sim, pos, idx))
    s = sim.solver
    floor = sim.ext(F_FIXED)
    floor.AddPlane([0, 0, 0], [0, 0, 1], sim.mat_w)
    cyl = sim.ext(F_COL)
    cyl.AddZCylinder([0, 0, 0], R * UL, sim.mat_w)
    for f in (F_FIXED, F_COL, F_GONE):
        s.SetFamilyFixed(f)
    taps = c.get("taps", 15)
    f = c.get("tap_freq", 100.0)
    Gm = c.get("tap_gamma", 3.0)
    w = 2 * math.pi * f
    A = Gm * 9.81 / w**2
    s.SetFamilyPrescribedLinVel(F_TAP, "0", "0", f"{A * w * UV:.9g}*cos({w / UT:.9g}*t)")
    s.SetFamilyPrescribedAngVel(F_TAP, "0", "0", "0")
    top = float(pos[:, 2].max()) + d50
    span = R + g.get("runout_H", 3.0) * H if test == "heap" else 1.3 * R
    sim.common_setup([(-span, span), (-span, span), (-0.5e-3, top * 1.15)], bc="all" if test == "heap" else "none")
    sim.initialize()
    ts = c.get("t_scale", 1.0)
    t1, v1 = sim.run_until_settled(c.get("t_fill_max", 0.08) * ts, c.get("chunk", 0.005) * ts, c.get("v_tol", 5e-3),
                                   t_min=min(math.sqrt(2 * top / 9.81) + 0.01, c.get("t_fill_max", 0.08)) * ts)
    p = sim.snapshot("poured")
    K = len(sim.sets)
    res = [{"set": k, "params": sim.sets[k]} for k in range(K)]
    for k in range(K):
        m = sim.p_set == k
        res[k].update(pack_metrics(p[m], sim.p_rad[m], R, d50, "poured"))
    sim.log(f"poured: t {t1:.3f} s, vmax {v1:.2e} m/s; phi_poured {[round(r['phi_poured'], 3) for r in res]}")
    if test == "heap":
        s.ChangeFamily(F_COL, F_GONE)
        t2, v2 = sim.run_until_settled(c.get("t_release_max", 0.15) * ts, c.get("chunk", 0.005) * ts,
                                       c.get("v_tol", 5e-3), t_min=c.get("t_min_release", 0.03) * ts)
        p = sim.snapshot("collapsed")
        for k in range(K):
            m = sim.p_set == k
            hm = heap_metrics(p[m], sim.p_rad[m], d50, R)
            res[k]["profile_r"] = [round(x * 1e6, 1) for x in hm.pop("profile_r")]
            res[k]["profile_h"] = [round(x * 1e6, 1) for x in hm.pop("profile_h")]
            res[k].update(hm)
            res[k]["col_stands"] = bool(hm["runout_ratio"] < 1.1)
            res[k]["t_release"] = t2
            res[k]["v_end"] = v2
        sim.log(f"collapsed: t {t2:.3f} s, vmax {v2:.2e}; angle_hr {[round(r['heap_angle_hr_deg'], 1) for r in res]}")
    else:
        # tap in chunks; after each chunk the floor stops, the bed settles briefly and the packing is measured,
        # so every run carries its own tapped-packing-vs-taps convergence curve
        chunk_taps = int(c.get("tap_chunk", taps))
        conv = []
        done = 0
        while done < taps:
            nt = min(chunk_taps, taps - done)
            s.ChangeFamily(F_FIXED, F_TAP)
            s.ChangeFamily(F_COL, F_TAP)
            sim.run(nt / f)
            s.ChangeFamily(F_TAP, F_FIXED)
            done += nt
            if done < taps:
                sim.run(c.get("t_tap_settle", 0.01))
                pc = sim.positions()
                conv.append({"taps": done, "phi": [pack_metrics(pc[sim.p_set == k], sim.p_rad[sim.p_set == k], R, d50,
                                                                "x")["phi_x"] for k in range(K)]})
                sim.log(f"  after {done} taps: phi {[round(x, 3) for x in conv[-1]['phi']]}")
        t3, v3 = sim.run_until_settled(c.get("t_relax_max", 0.04) * ts, c.get("chunk", 0.005) * ts, c.get("v_tol", 5e-3))
        p = sim.snapshot("tapped")
        for k in range(K):
            m = sim.p_set == k
            res[k].update(pack_metrics(p[m], sim.p_rad[m], R, d50, "tapped"))
            res[k]["hausner"] = res[k]["phi_tapped"] / res[k]["phi_poured"] if res[k]["phi_poured"] > 0 else float("nan")
            res[k]["tap_convergence"] = [{"taps": cc["taps"], "phi": cc["phi"][k]} for cc in conv]
        sim.log(f"tapped: {taps} cycles {f} Hz Gamma {Gm} (A {A * 1e6:.1f} um); phi_tapped {[round(r['phi_tapped'], 3) for r in res]}")
    sim.meta.update({"geom_used": {"test": test, "R": R, "H": H, "d50v": d50, "n_per_set": int(len(idx) / K),
                                   "tap_amp_m": A, "tap_freq": f, "taps": taps if test == "tap" else 0}})
    sim.save(res)


def mode_spread(sim):
    """One lane between frictionless side walls, K superimposed sets; the recoater (an infinite cylinder along y:
    FT-1's silicone cord, or a blade edge) sweeps the lane once at a set gap."""
    c = sim.cfg
    g = c.get("geom", {})
    d50 = sim.d50v
    gap = g.get("gap", 80e-6)
    W = g.get("lane_W", 1.0e-3)
    Lp = g.get("plate_L", 4.0e-3)
    v = g.get("speed", 0.04)
    Rt = g.get("tool_R", 1.5e-3)
    dose = g.get("dose_factor", 2.5)
    pile_L = g.get("pile_L", 0.8e-3)
    phi0 = g.get("phi_init", 0.25)
    vbar = mean_particle_volume(sim.d_cls, sim.nf)
    Vs = dose * gap * W * Lp * 0.5
    n = int(Vs / vbar)
    Hb = Vs / (phi0 * W * pile_L)
    pos, idx = sim.make_particles(n, [0.02e-3, -W / 2, 0.0], [pile_L, W / 2, Hb])
    pos, idx, sid = sim.add_all(*replicate(sim, pos, idx))
    s = sim.solver
    plate = sim.ext(F_FIXED)
    plate.AddPlane([0, 0, 0], [0, 0, 1], sim.mat_w)
    side = sim.ext(F_SIDE)
    side.AddPlane(L([0, -W / 2, 0]), [0, 1, 0], sim.mat_s)
    side.AddPlane(L([0, W / 2, 0]), [0, -1, 0], sim.mat_s)
    tl = sim.ext(F_TOOL_REST)
    tl.AddCylinder(L([-Rt, 0, gap + Rt]), [0, 1, 0], Rt * UL, sim.mat_t, True)   # outward normal: powder outside
    for f_ in (F_FIXED, F_SIDE, F_TOOL_REST):
        s.SetFamilyFixed(f_)
    s.SetFamilyPrescribedLinVel(F_TOOL_MOVE, f"{v * UV:.9g}", "0", "0")
    s.SetFamilyPrescribedAngVel(F_TOOL_MOVE, "0", "0", "0")
    top = float(pos[:, 2].max()) + d50
    zt = max(top * 1.2, 2.2 * Rt + gap)
    x_end = Lp + g.get("overrun", 1.0e-3)       # tool center stops here: past the plate end, pile beyond the window
    # walls on the box (domain_bc "all") with room behind the start for a slumping pile and past the end for the pushed
    # one: a free-flowing set left the old box ([-2 Rt - 0.2 mm, x_end + 2 Rt + 0.5 mm]) and blew up spread run s07.
    # Neither end is near the measuring window.
    sim.common_setup([(-2 * Rt - g.get("back_room", 1.5e-3), x_end + 2 * Rt + g.get("end_room", 3.0e-3)),
                      (-W / 2 - 0.05e-3, W / 2 + 0.05e-3), (-0.1e-3, zt)], vmax=max(2.0, 5 * v), bc="all")
    sim.initialize()
    ts = c.get("t_scale", 1.0)
    t1, v1 = sim.run_until_settled(c.get("t_pile_max", 0.05) * ts, c.get("chunk", 0.002) * ts, c.get("v_tol", 5e-3),
                                   t_min=min(math.sqrt(2 * top / 9.81), c.get("t_pile_max", 0.05)) * ts)
    sim.snapshot("pile")
    sim.log(f"pile settled t={t1:.4f} s (vmax {v1:.2e}); moving tool at {v} m/s")
    s.ChangeFamily(F_TOOL_REST, F_TOOL_MOVE)
    t_travel = (x_end + Rt) / v * c.get("travel_scale", 1.0)   # center from x = -Rt to x_end
    sim.run(t_travel)
    s.ChangeFamily(F_TOOL_MOVE, F_TOOL_REST)
    t3, v3 = sim.run_until_settled(c.get("t_relax_max", 0.02) * ts, c.get("chunk", 0.002) * ts, c.get("v_tol", 5e-3))
    p = sim.snapshot("spread")
    res = []
    K = len(sim.sets)
    for k in range(K):
        m = sim.p_set == k
        r = {"set": k, "params": sim.sets[k]}
        r.update(spread_metrics(p[m], sim.p_rad[m], sim.d_cls, sim.nf, gap, W, Lp, d50, c.get("window", None)))
        res.append(r)
    sim.meta.update({"geom_used": {"gap": gap, "lane_W": W, "plate_L": Lp, "speed": v, "tool_R": Rt, "dose": dose,
                                   "pile_L": pile_L, "t_travel": t_travel, "t_pile": t1, "t_relax": t3, "d50v": d50,
                                   "n_per_set": int(len(idx) / K)}})
    sim.log(f"spread: phi_layer {[round(r['phi_layer'], 3) for r in res]} coverage {[round(r['coverage'], 3) for r in res]}")
    sim.save(res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cfg")
    ap.add_argument("outdir")
    ap.add_argument("--device", type=int, default=0)
    a = ap.parse_args()
    cfg = json.load(open(a.cfg))
    cfg["cfg_sha256"] = sha256(a.cfg)
    if os.path.exists(os.path.join(a.outdir, "result.json")):
        print("already done", a.outdir)
        return 0
    sim = Sim(cfg, a.outdir, a.device)
    {"bulk": mode_bulk, "spread": mode_spread}[cfg["mode"]](sim)
    return 0


if __name__ == "__main__":
    sys.exit(main())
