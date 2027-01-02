#!/usr/bin/env python3
"""Real-size 3D DEM of the lab's powders on one GPU, with Chrono DEM-Engine 3 (pyDEME).

Every particle is a sphere at its true diameter, drawn from the powder's measured size classes
(psd/<name>.json, 30-40 classes). No coarse graining.

Contact model (a DEME custom force model, FORCE_MODEL below):
- normal: JKR (Johnson-Kendall-Roberts) adhesion on Hertz elasticity, with the work of adhesion
  w [J/m^2] (pull-off force 1.5*pi*w*R*). The contact forms at zero overlap and breaks at the
  JKR separation -3*a_c^2/R*. Viscous damping set from the restitution coefficient e
  (Tsuji form, on the JKR contact radius).
- tangential: Mindlin no-slip spring 8*G*a with history, capped by Coulomb mu*(F_JKR + 2*F_pulloff).
- rolling: constant directional torque mu_r*R* (F_JKR + 2*F_pulloff), opposing the relative rolling.
With w = 0 it reduces to Hertz-Mindlin with rolling resistance.

Modes (cfg["mode"]):
  pack    rain into a cup, settle: poured packing fraction (and tapped, if cfg taps > 0)
  heap    column collapse on a rough floor: heap (repose) angle
  spread  a cord or blade recoater drags a pile over a plate at a set gap: layer packing fraction,
          coverage, roughness, voids, size segregation and agglomerates
  hopper  discharge through a conical funnel orifice (Hall / Carney geometry): mass flow rate

Usage: python dem_run.py cfg.json outdir [--device 0]
"""
import argparse
import hashlib
import json
import math
import os
import platform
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
            const float wl = fmaxf(length(wroll), 1e-6f);  // 1 rad/s in solver units (rad/us)
            const float3 Mr = -(Crr_cnt * Nload * Rs / wl) * wroll;
            A_only_torque += Mr;
            B_only_torque -= Mr;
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

F_POWDER, F_FIXED, F_EXITED, F_WALL, F_GONE, F_TOOL_REST, F_TOOL_MOVE, F_SIDE = 0, 1, 2, 10, 11, 20, 21, 30
DRIVER_SHA256 = hashlib.sha256(open(__file__, "rb").read()).hexdigest()
# DEME treats values below 1e-12 as zero (DEME_TINY_FLOAT), and in SI a 20 um particle's mass, inertia and contact
# forces are below that. The solver therefore runs in um, us and pg; Python keeps SI and converts at each call.
UL, UT, UM = 1e6, 1e6, 1e15          # m -> um, s -> us, kg -> pg
US = UM / (UL * UT**2)               # Pa -> solver stress (1e-3: kPa)
UW = UM / UT**2                      # J/m^2 -> solver (1e3: mJ/m^2)
UA = UL / UT**2                      # m/s^2 -> solver (1e-6)
UV = UL / UT                         # m/s -> solver (1)


def L(v):
    return [float(x) * UL for x in v] if hasattr(v, "__len__") else float(v) * UL


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def rayleigh(R, E, nu, rho):
    G = E / (2 * (1 + nu))
    return math.pi * R * math.sqrt(rho / G) / (0.1631 * nu + 0.8766)


def load_psd(path):
    p = json.load(open(path))
    d = np.array(p["d_um"], float) * 1e-6
    nf = np.array(p["nfrac"], float)
    return p, d, nf / nf.sum()


def mean_particle_volume(d, nf):
    return float((nf * math.pi / 6 * d**3).sum())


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
        m = cfg["material"]
        self.rho = m["rho"]
        if cfg.get("force_model", "jkr") == "deme_hertz":
            s.UseFrictionalHertzianModel()
        else:
            fm = s.DefineContactForceModel(FORCE_MODEL)
            fm.SetMustHaveMatProp({"E", "nu", "CoR", "mu", "Crr", "wadh"})
            fm.SetMustPairwiseMatProp({"CoR", "mu", "Crr", "wadh"})
            fm.SetPerContactWildcards({"delta_tan_x", "delta_tan_y", "delta_tan_z", "jkr_on"})
        self.mat_p = s.LoadMaterial({"E": m["E"] * US, "nu": m["nu"], "CoR": m["e_pp"], "mu": m["mu_pp"],
                                     "Crr": m["mur_pp"], "wadh": m["w_pp"] * UW})
        w = cfg.get("wall", {})
        self.mat_w = s.LoadMaterial({"E": w.get("E", 200e9 if m["E"] > 1e9 else m["E"]) * US, "nu": w.get("nu", 0.3),
                                     "CoR": m["e_pw"], "mu": m["mu_pw"], "Crr": m["mur_pw"], "wadh": m["w_pw"] * UW})
        for key, name in (("e_pw", "CoR"), ("mu_pw", "mu"), ("mur_pw", "Crr"), ("w_pw", "wadh")):
            s.SetMaterialPropertyPair(name, self.mat_p, self.mat_w, m[key] * (UW if name == "wadh" else 1.0))
        self.mat_s = s.LoadMaterial({"E": m["E"] * US, "nu": 0.3, "CoR": 0.5, "mu": 0.0, "Crr": 0.0, "wadh": 0.0})
        for name, val in (("CoR", 0.5), ("mu", 0.0), ("Crr", 0.0), ("wadh", 0.0)):
            s.SetMaterialPropertyPair(name, self.mat_p, self.mat_s, val)
        t = cfg.get("tool", {})
        self.mat_t = s.LoadMaterial({"E": t.get("E", 3e6) * US, "nu": t.get("nu", 0.45), "CoR": t.get("e", 0.3),
                                     "mu": t.get("mu", 0.6), "Crr": t.get("mur", m["mur_pw"]),
                                     "wadh": t.get("w", m["w_pw"]) * UW})
        for key, name, dflt in (("e", "CoR", 0.3), ("mu", "mu", 0.6), ("mur", "Crr", m["mur_pw"]),
                                ("w", "wadh", m["w_pw"])):
            s.SetMaterialPropertyPair(name, self.mat_p, self.mat_t, t.get(key, dflt) * (UW if name == "wadh" else 1.0))
        self.psd, self.d_cls, self.nf = load_psd(cfg["psd"])
        self.templates = []
        for d in self.d_cls:
            r = d / 2
            self.templates.append(s.LoadSphereType(self.rho * 4 / 3 * math.pi * r**3 * UM, r * UL, self.mat_p))
        self.d50v = float(self.psd.get("vol_D50_um", 40.0)) * 1e-6
        rmin = float(self.d_cls.min() / 2)
        self.dt = cfg.get("dt") or cfg.get("dt_frac", 0.2) * rayleigh(rmin, m["E"], m["nu"], self.rho)
        self.meta = {"start_utc": now(), "host": socket.gethostname(), "slurm_job": os.environ.get("SLURM_JOB_ID"),
                     "slurm_array": os.environ.get("SLURM_ARRAY_JOB_ID"), "task": os.environ.get("SLURM_ARRAY_TASK_ID"),
                     "deme_version": getattr(deme, "__version__", "?"), "driver_sha256": DRIVER_SHA256, "dt": self.dt, "rmin": rmin,
                     "gpu": self._gpu_name()}
        self.log(f"start {self.meta}")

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

    # ---------- particles ----------
    def make_particles(self, n, lo, hi, keep=None, vel=None):
        idx = self.rng.choice(len(self.d_cls), size=n, p=self.nf)
        radii = self.d_cls[idx] / 2
        pos = rsa_place(radii, lo, hi, self.rng, log=self.log)
        if keep is not None:
            m = keep(pos, radii)
            pos, idx, radii = pos[m], idx[m], radii[m]
        return pos, idx, radii

    def add_particles(self, pos, idx, family=F_POWDER, vel=None):
        batch = self.solver.AddClumps([self.templates[i] for i in idx], (pos * UL).tolist())
        batch.SetFamily(family)
        if vel is not None:
            batch.SetVel([list(np.asarray(v) * UV) for v in vel])
        self.n_particles = len(idx)
        self.p_idx = idx
        self.p_rad = self.d_cls[idx] / 2
        return batch

    def ext(self):
        o = self.solver.AddExternalObject()
        o.SetMass(1e18)  # pg; a wall: the contact's effective mass is the particle's
        o.SetMOI([1e18, 1e18, 1e18])
        return o

    def common_setup(self, box, vmax=2.0):
        s = self.solver
        s.InstructBoxDomainDimension(tuple(L(box[0])), tuple(L(box[1])), tuple(L(box[2])))
        s.InstructBoxDomainBoundingBC("none", self.mat_w)
        s.SetTimeStepSize(self.dt * UT)
        s.SetGravitationalAcceleration([0, 0, -9.81 * UA])
        s.SetExpandSafetyType("auto")
        s.SetExpandSafetyAdder(self.cfg.get("expand_adder", 0.2))
        s.SetMaxVelocity(vmax)
        s.SetErrorOutVelocity(1e4)
        m = self.cfg["material"]
        wmax = max(m["w_pp"], m["w_pw"], 1e-12)
        Rbig = float(self.d_cls.max())  # R* for wall contact of the largest particle ~ its radius*2 bound
        Es = m["E"] / (2 * (1 - m["nu"] ** 2))
        ac = (math.pi * wmax * Rbig**2 / (8 * Es)) ** (1 / 3)
        dc = 3 * ac**2 / Rbig
        margin = float(self.cfg.get("extra_margin", max(0.002 * self.d_cls.min(), 2.5 * dc)))
        self.meta["extra_margin"] = margin
        self.meta["jkr_sep_max"] = dc
        # margin so that JKR necks survive to their separation distance
        s.SetFamilyExtraMargin(F_POWDER, margin * UL)
        self.vel_insp = s.CreateInspector("clump_max_absv")
        self.ke_insp = s.CreateInspector("clump_kinetic_energy")

    def initialize(self):
        t0 = time.time()
        self.solver.Initialize()
        self.meta["init_s"] = time.time() - t0
        self.log(f"initialized in {self.meta['init_s']:.1f} s; n={self.n_particles}, dt={self.dt:.3e} s")
        self.steps = 0
        self.wall_dyn = 0.0

    def run(self, t):
        t0 = time.time()
        self.solver.DoDynamicsThenSync(t * UT)
        el = time.time() - t0
        self.wall_dyn += el
        self.steps += int(round(t / self.dt))
        return el

    def run_until_settled(self, t_max, chunk, v_tol, t_min=0.0):
        t = 0.0
        while t < t_max:
            self.run(chunk)
            t += chunk
            v = self.vel_insp.GetValue()
            if t >= t_min and v < v_tol:
                return t, v
        return t, self.vel_insp.GetValue()

    def owner_offset(self):
        if getattr(self, "_off", None) is None:
            N = self.solver.GetNumOwners()
            fam = np.array(self.solver.GetOwnerFamily(0, N), int)
            powder = np.where(np.isin(fam, (F_POWDER, F_EXITED)))[0]
            off = int(powder.min()) if len(powder) else 0
            if len(powder) != self.n_particles or powder.max() - off + 1 != self.n_particles:
                self.log(f"warning: powder owners not contiguous ({len(powder)} vs {self.n_particles}); using 0")
                off = 0
            self._off = off
        return self._off

    def positions(self):
        n = self.n_particles
        off = self.owner_offset()
        p = np.array(self.solver.GetOwnerPosition(off, n), float) / UL
        fam = np.array(self.solver.GetOwnerFamily(off, n), int)
        return p, fam

    def throughput(self):
        return self.steps / max(self.wall_dyn, 1e-9)

    def save(self, result, pos=None, fam=None):
        if pos is None:
            pos, fam = self.positions()
        np.savez_compressed(os.path.join(self.out, "final.npz"), pos=pos.astype(np.float32),
                            rad=self.p_rad.astype(np.float32), cls=self.p_idx.astype(np.int16),
                            fam=fam.astype(np.int16))
        self.meta.update({"end_utc": now(), "steps": self.steps, "dyn_wall_s": self.wall_dyn,
                          "steps_per_s": self.throughput(),
                          "particle_steps_per_s": self.throughput() * self.n_particles,
                          "n_particles": self.n_particles})
        out = {"cfg": self.cfg, "meta": self.meta, "result": result}
        with open(os.path.join(self.out, "result.json"), "w") as f:
            json.dump(out, f, indent=1, default=float)
        self.log(f"result {json.dumps(result, default=float)}")
        self.log(f"throughput {self.throughput():.0f} steps/s, {self.meta['particle_steps_per_s']:.3g} particle-steps/s")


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


# ---------------- modes ----------------
def mode_pack(sim):
    c = sim.cfg
    g = c.get("geom", {})
    d50 = sim.d50v
    Rc = g.get("cup_R_d50", 25) * d50
    Hf = g.get("fill_H_d50", 50) * d50
    phi0 = g.get("phi_init", 0.25)
    V = math.pi * Rc**2 * Hf * 0.55
    n = int(V / mean_particle_volume(sim.d_cls, sim.nf) / (math.pi / 4))
    lo = [-Rc, -Rc, 0.0]
    hi = [Rc, Rc, Hf * 0.55 / phi0]
    keep = lambda p, r: np.hypot(p[:, 0], p[:, 1]) < Rc - r
    pos, idx, rad = sim.make_particles(n, lo, hi, keep=keep)
    pos[:, 2] += 0.5 * d50
    sim.add_particles(pos, idx)
    cup = sim.ext()
    cup.AddZCylinder([0, 0, 0], Rc * UL, sim.mat_w)
    cup.AddPlane([0, 0, 0], [0, 0, 1], sim.mat_w)
    cup.SetFamily(F_TOOL_REST)
    top = float(pos[:, 2].max()) + d50
    sim.solver.SetFamilyFixed(F_TOOL_REST)
    taps = c.get("taps", 0)
    f = c.get("tap_freq", 100.0)
    G = c.get("tap_gamma", 3.0)
    w = 2 * math.pi * f
    A = G * 9.81 / w**2
    sim.solver.SetFamilyPrescribedLinVel(F_TOOL_MOVE, "0", "0", f"{A*w*UV:.9g}*cos({w/UT:.9g}*t)")
    sim.solver.SetFamilyPrescribedAngVel(F_TOOL_MOVE, "0", "0", "0")
    sim.common_setup([(-1.3 * Rc, 1.3 * Rc), (-1.3 * Rc, 1.3 * Rc), (-0.2 * Hf, top * 1.2)])
    sim.initialize()
    t_set, v = sim.run_until_settled(c.get("t_max", 0.25), c.get("chunk", 0.005), c.get("v_tol", 2e-3),
                                     t_min=math.sqrt(2 * top / 9.81))
    pos, fam = sim.positions()
    res = {"t_settle": t_set, "v_end": v}
    res.update(pack_metrics(pos, sim.p_rad, Rc, d50, "poured"))
    if taps:
        sim.log(f"tapping: {taps} cycles at {f} Hz, Gamma {G}, amplitude {A*1e6:.1f} um")
        sim.solver.ChangeFamily(F_TOOL_REST, F_TOOL_MOVE)
        sim.run(taps / f)
        sim.solver.ChangeFamily(F_TOOL_MOVE, F_TOOL_REST)
        t_rel, v = sim.run_until_settled(c.get("t_max_tap_relax", 0.05), c.get("chunk", 0.005), c.get("v_tol", 2e-3))
        pos, fam = sim.positions()
        # the cup floor may have moved by up to 2A; measure relative to the lowest particle bottom
        zf = float((pos[:, 2] - sim.p_rad).min())
        pos2 = pos.copy()
        pos2[:, 2] -= zf
        res.update(pack_metrics(pos2, sim.p_rad, Rc, d50, "tapped"))
        res["hausner"] = res["phi_tapped_core"] / res["phi_poured_core"]
        res["tap_amp_um"] = A * 1e6
    sim.save(res, pos, fam)


def pack_metrics(pos, rad, Rc, d50, tag):
    rr = np.hypot(pos[:, 0], pos[:, 1])
    core = rr < Rc - 5 * d50
    top_c = np.quantile(pos[core, 2] + rad[core], 0.98) if core.any() else pos[:, 2].max()
    zlo, zhi = 5 * d50, top_c - 5 * d50
    Rm = Rc - 5 * d50
    region = (np.array([-Rm, -Rm, zlo]), np.array([Rm, Rm, zhi]),
              lambda p: (np.hypot(p[:, 0], p[:, 1]) < Rm) & (p[:, 2] > zlo) & (p[:, 2] < zhi))
    phi, npts = solid_fraction_mc(pos, rad, region)
    # bulk (whole cup) fraction: solid volume / cup volume below the mean surface
    top_all = np.quantile(pos[:, 2] + rad, 0.98)
    phi_cup = float((4 / 3 * math.pi * rad**3).sum() / (math.pi * Rc**2 * top_all))
    sel = core & (pos[:, 2] > zlo) & (pos[:, 2] < zhi)
    z, _ = coordination(pos, rad, sel)
    return {f"phi_{tag}_core": phi, f"phi_{tag}_cup": phi_cup, f"Z_{tag}": z, f"bed_height_{tag}": float(top_c),
            "mc_points": npts}


def mode_heap(sim):
    c = sim.cfg
    g = c.get("geom", {})
    d50 = sim.d50v
    Rc = g.get("col_R_d50", 15) * d50
    H = g.get("col_H_d50", 30) * d50
    phi0 = g.get("phi_init", 0.25)
    n = int(math.pi * Rc**2 * H * 0.55 / mean_particle_volume(sim.d_cls, sim.nf) / (math.pi / 4))
    lo, hi = [-Rc, -Rc, 0.0], [Rc, Rc, H * 0.55 / phi0]
    keep = lambda p, r: np.hypot(p[:, 0], p[:, 1]) < Rc - r
    pos, idx, rad = sim.make_particles(n, lo, hi, keep=keep)
    pos[:, 2] += 0.5 * d50
    sim.add_particles(pos, idx)
    floor = sim.ext()
    floor.AddPlane([0, 0, 0], [0, 0, 1], sim.mat_w)
    floor.SetFamily(F_WALL)
    col = sim.ext()
    col.AddZCylinder([0, 0, 0], Rc * UL, sim.mat_w)
    col.SetFamily(F_TOOL_REST)
    s = sim.solver
    s.SetFamilyFixed(F_WALL)
    s.SetFamilyFixed(F_TOOL_REST)
    s.SetFamilyFixed(F_GONE)
    s.DisableContactBetweenFamilies(F_POWDER, F_GONE)
    top = float(pos[:, 2].max()) + d50
    L = Rc + 4 * H
    sim.common_setup([(-L, L), (-L, L), (-0.2 * H, top * 1.3)])
    sim.initialize()
    t1, v1 = sim.run_until_settled(c.get("t_fill_max", 0.12), c.get("chunk", 0.005), c.get("v_tol", 2e-3),
                                   t_min=math.sqrt(2 * top / 9.81))
    p0, _ = sim.positions()
    h_col = float(np.quantile(p0[:, 2] + sim.p_rad, 0.98))
    sim.log(f"column settled at t={t1:.4f} s, height {h_col*1e3:.3f} mm; releasing")
    s.ChangeFamily(F_TOOL_REST, F_GONE)
    t2, v2 = sim.run_until_settled(c.get("t_max", 0.4), c.get("chunk", 0.005), c.get("v_tol", 2e-3),
                                   t_min=c.get("t_min_release", 0.03))
    pos, fam = sim.positions()
    res = {"t_fill": t1, "t_release": t2, "v_end": v2, "col_height": h_col}
    res.update(heap_metrics(pos, sim.p_rad, d50, Rc))
    sim.save(res, pos, fam)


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


def mode_spread(sim):
    c = sim.cfg
    g = c.get("geom", {})
    d50 = sim.d50v
    gap = g.get("gap", 40e-6)
    W = g.get("width", 1.0e-3)
    Lp = g.get("plate_L", 4.0e-3)
    v = g.get("speed", 0.04)
    tool = g.get("tool", "cord")
    Rt = g.get("tool_R", 1.5e-3)
    dose = g.get("dose_factor", 2.5)
    pile_L = g.get("pile_L", 0.8e-3)
    phi0 = g.get("phi_init", 0.25)
    # powder volume to deposit: dose * gap * area, placed as a block in front of the tool
    Vs = dose * gap * W * Lp * 0.5
    n = int(Vs / mean_particle_volume(sim.d_cls, sim.nf))
    Hb = Vs / (phi0 * W * pile_L)
    x0 = 0.0  # tool front starts at x = 0, pile in x in (0, pile_L)
    lo = [x0 + 0.02e-3, -W / 2, gap * 0.0 + 0.0]
    hi = [x0 + pile_L, W / 2, Hb]
    pos, idx, rad = sim.make_particles(n, lo, hi)
    sim.add_particles(pos, idx)
    s = sim.solver
    plate = sim.ext()
    plate.AddPlane([0, 0, 0], [0, 0, 1], sim.mat_w)
    plate.SetFamily(F_WALL)
    side = sim.ext()
    side.AddPlane(L([0, -W / 2, 0]), [0, 1, 0], sim.mat_s)
    side.AddPlane(L([0, W / 2, 0]), [0, -1, 0], sim.mat_s)
    side.SetFamily(F_SIDE)
    # back wall behind the pile start so the pile cannot escape backwards before the tool moves
    tl = sim.ext()
    # FT-1's recoater: a silicone cord, a cylinder along y whose lowest line sits at z = gap
    # (tool_R 1.5 mm; tool E/mu from cfg["tool"]); a rigid blade with a rounded edge is the same
    # object with a small tool_R and steel properties.
    tl.AddCylinder(L([-Rt, 0, gap + Rt]), [0, 1, 0], Rt * UL, sim.mat_t)
    tl.SetFamily(F_TOOL_REST)
    s.SetFamilyFixed(F_WALL)
    s.SetFamilyFixed(F_SIDE)
    s.SetFamilyFixed(F_TOOL_REST)
    s.SetFamilyPrescribedLinVel(F_TOOL_MOVE, f"{v * UV:.9g}", "0", "0")
    s.SetFamilyPrescribedAngVel(F_TOOL_MOVE, "0", "0", "0")
    top = float(pos[:, 2].max()) + d50
    sim.common_setup([(-2 * Rt - 0.2e-3, Lp + 1.5e-3), (-W / 2 - 0.05e-3, W / 2 + 0.05e-3),
                      (-0.1e-3, max(top * 1.2, 2.2 * Rt + gap))], vmax=max(2.0, 5 * v))
    sim.initialize()
    t1, v1 = sim.run_until_settled(c.get("t_pile_max", 0.05), c.get("chunk", 0.002), c.get("v_tol", 5e-3),
                                   t_min=math.sqrt(2 * top / 9.81))
    sim.log(f"pile settled t={t1:.4f}; moving tool at {v} m/s")
    s.ChangeFamily(F_TOOL_REST, F_TOOL_MOVE)
    t_travel = (Lp + 0.3e-3) / v
    sim.run(t_travel)
    s.ChangeFamily(F_TOOL_MOVE, F_TOOL_REST)
    t3, v3 = sim.run_until_settled(c.get("t_relax_max", 0.02), c.get("chunk", 0.002), c.get("v_tol", 5e-3))
    pos, fam = sim.positions()
    res = {"t_pile": t1, "t_travel": t_travel, "t_relax": t3, "v_end": v3, "gap": gap, "width": W,
           "plate_L": Lp, "speed": v, "tool": tool, "dose_factor": dose}
    res.update(spread_metrics(pos, sim.p_rad, sim.d_cls, sim.nf, gap, W, Lp, d50, c.get("window", None)))
    sim.save(res, pos, fam)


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
    return {"phi_layer": phi_layer, "coverage": coverage, "Sa_um": Sa * 1e6, "Sq_um": Sq * 1e6,
            "mean_height_um": hmean_all * 1e6, "void_frac_big": void_frac_big, "void_max_eqd_um": void_max_eqd * 1e6,
            "n_voids": int(nv), "d43_layer_um": d43_layer * 1e6, "d43_feed_um": d43_feed * 1e6,
            "seg_ratio_d43": d43_layer / d43_feed if d43_feed else float("nan"), "d50v_layer_um": d50v_layer * 1e6,
            "fines_vol_layer": fine_layer, "fines_vol_feed": fine_feed, "islands_per_mm2": n_isl,
            "island_mean_size": mean_isl, "island_largest_frac": big_isl, "n_layer": int(inwin.sum()),
            "window": [x0, x1, y0, y1]}


def mode_hopper(sim):
    """Conical funnel (default 60 deg included angle, Hall orifice 2.54 mm) with a truncated fill:
    Beverloo-type discharge does not depend on the fill height once it exceeds about the orifice size."""
    c = sim.cfg
    g = c.get("geom", {})
    D0 = g.get("orifice", 2.54e-3)
    Hfill = g.get("fill_H", 4.0e-3)
    half = math.radians(g.get("half_angle_deg", 30.0))
    phi0 = g.get("phi_init", 0.25)
    sl = math.tan(half)
    r0 = D0 / 2
    h0 = r0 / sl  # axial distance from the cone tip to the orifice plane
    z_tip = -h0
    Rtop = r0 + Hfill * sl
    Vf = math.pi * Hfill / 3 * (r0 ** 2 + r0 * Rtop + Rtop ** 2)
    n = int(Vf * 0.55 / mean_particle_volume(sim.d_cls, sim.nf))
    Hgen = Vf * 0.55 / (phi0 * math.pi * Rtop ** 2 * math.pi / 4) * 1.15
    lo, hi = [-Rtop, -Rtop, Hfill], [Rtop, Rtop, Hfill + Hgen]
    keep = lambda p, r: np.hypot(p[:, 0], p[:, 1]) < Rtop - r
    pos, idx, rad = sim.make_particles(int(n / (math.pi / 4)), lo, hi, keep=keep)
    sim.add_particles(pos, idx)
    s = sim.solver
    fun = sim.ext()
    fun.AddConeSegment(L([0, 0, z_tip]), [0, 0, 1], sl, h0 * UL, (h0 + Hfill + Hgen * 1.2) * UL, sim.mat_w)
    fun.AddZCylinder([0, 0, 0], Rtop * UL, sim.mat_w)  # above the cone top: keeps the generated column in
    fun.SetFamily(F_WALL)
    gate = sim.ext()
    gate.AddPlane([0, 0, 0], [0, 0, 1], sim.mat_w)
    gate.SetFamily(F_TOOL_REST)
    s.SetFamilyFixed(F_WALL)
    s.SetFamilyFixed(F_TOOL_REST)
    s.SetFamilyFixed(F_GONE)
    s.SetFamilyFixed(F_EXITED)
    s.DisableContactBetweenFamilies(F_POWDER, F_GONE)
    s.DisableContactBetweenFamilies(F_POWDER, F_EXITED)
    s.DisableContactBetweenFamilies(F_EXITED, F_EXITED)
    s.DisableContactBetweenFamilies(F_EXITED, F_WALL)
    s.DisableContactBetweenFamilies(F_EXITED, F_GONE)
    z_exit = -g.get("exit_depth", 3.0) * D0
    s.ChangeFamilyWhen(F_POWDER, F_EXITED, f"Z < {z_exit * UL:.9g}")
    top = float(pos[:, 2].max()) + sim.d50v
    sim.common_setup([(-1.2 * Rtop, 1.2 * Rtop), (-1.2 * Rtop, 1.2 * Rtop), (z_exit - 2 * D0, top * 1.1)])
    sim.initialize()
    t1, v1 = sim.run_until_settled(c.get("t_fill_max", 0.1), c.get("chunk", 0.005), c.get("v_tol", 5e-3),
                                   t_min=math.sqrt(2 * (top - Hfill) / 9.81) + 0.01)
    mass = sim.rho * 4 / 3 * math.pi * sim.p_rad ** 3
    M0 = float(mass.sum())
    sim.log(f"funnel filled t={t1:.4f} s, {M0*1e3:.4f} g; opening the orifice")
    s.ChangeFamily(F_TOOL_REST, F_GONE)
    t, rows = 0.0, []
    dtc = c.get("sample_dt", 0.002)
    off = sim.owner_offset()
    while t < c.get("t_max", 0.25):
        sim.run(dtc)
        t += dtc
        fam = np.array(s.GetOwnerFamily(off, sim.n_particles), int)
        out = float(mass[fam == F_EXITED].sum())
        rows.append((t, out))
        if out > 0.9 * M0:
            break
    rows = np.array(rows)
    # steady discharge rate: slope of exited mass between 15 % and 70 % of the charge
    m = (rows[:, 1] > 0.15 * M0) & (rows[:, 1] < 0.7 * M0)
    rate = float(np.polyfit(rows[m, 0], rows[m, 1], 1)[0]) if m.sum() >= 3 else float("nan")
    jammed = bool(rows[-1, 1] < 0.15 * M0)
    pos, fam = sim.positions()
    res = {"t_fill": t1, "charge_g": M0 * 1e3, "rate_g_s": rate * 1e3, "jammed": jammed,
           "s_per_50g": 50.0 / (rate * 1e3) if rate and rate > 0 else float("inf"),
           "orifice_mm": D0 * 1e3, "exited_frac": float(rows[-1, 1] / M0), "series": rows.tolist()}
    sim.save(res, pos, fam)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cfg")
    ap.add_argument("outdir")
    ap.add_argument("--device", type=int, default=0)
    a = ap.parse_args()
    cfg = json.load(open(a.cfg))
    cfg["cfg_sha256"] = hashlib.sha256(open(a.cfg, "rb").read()).hexdigest()
    if os.path.exists(os.path.join(a.outdir, "result.json")):
        print("already done", a.outdir)
        return 0
    sim = Sim(cfg, a.outdir, a.device)
    {"pack": mode_pack, "heap": mode_heap, "spread": mode_spread, "hopper": mode_hopper}[cfg["mode"]](sim)
    return 0


if __name__ == "__main__":
    sys.exit(main())
