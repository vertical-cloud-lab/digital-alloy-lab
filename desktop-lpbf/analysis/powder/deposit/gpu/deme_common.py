"""Shared pieces of the GPU runs (Chrono DEM-Engine, "DEME"; issue #346): the contact law, materials, size classes,
a vectorised packer, wall meshes, host-driven wall motion and LAMMPS-style output.

The contact law is the one the CPU runs use (dem.model(): LAMMPS 2025's `pair_style granular` with
    jkr E eta0 nu gamma  damping viscoelastic  tangential mindlin NULL 1.0 mu  rolling sds k_r g_r mu_r  twisting marshall)
written out as a DEME custom force model (JKR_MODEL below). It follows LAMMPS's src/GRANULAR/gran_sub_mod_normal.cpp
(JKR), gran_sub_mod_damping.cpp (viscoelastic), gran_sub_mod_tangential.cpp (Mindlin), gran_sub_mod_rolling.cpp (SDS)
and gran_sub_mod_twisting.cpp (Marshall) step for step, with these differences:
  - the JKR contact radius comes from 6 Newton steps on y^4 - y = d (y = sqrt(a / a_s)) in single precision, where
    LAMMPS uses its closed form in double; the two agree to float precision on the stable branch;
  - DEME's contact point for the tangential force's moment is its own (about mid-overlap); LAMMPS uses r_i - delta/2
    for pairs and the full radius for walls;
  - wall curvature enters R* only through the per-material p_Rw (the cord and the HSS nose), as LAMMPS's
    wall/gran/region does for a cylinder.
Everything numeric comes from dem.model() (parsed by lammps_terms), so the CPU and GPU runs share one source of truth.
The twisting spring keeps LAMMPS's quirk: k_twist = 0.5 * (8 G*) * a^2, with the unscaled Mindlin k (8 G*, in Pa)
rather than 8 G* a; the Coulomb cap (2/3 mu a F_ncrit) bounds it either way.

Nothing here needs a GPU except the parts that take a DEME solver (make_solver and below).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DEPOSIT = os.path.dirname(HERE)
if DEPOSIT not in sys.path:
    sys.path.insert(0, DEPOSIT)
import dem  # noqa: E402

WORK = os.environ.get("DEME_WORK", os.path.join(os.environ.get("DEPOSIT_WORK", "/tmp/deposit"), "deme"))

# ------------------------------------------------------------------ contact law ----------------------------------
PAIR_PROPS = ("p_E", "p_Kt", "p_eta", "p_xt", "p_mu", "p_g", "p_kr", "p_gr", "p_mur")
MAT_PROPS = ("p_Rw", "p_dcap")
WILDCARDS = ("ht_x", "ht_y", "ht_z", "hr_x", "hr_y", "hr_z", "h_tw", "jtouch")

ROLL_CAP = None        # off: LAMMPS's kr and gr. A number caps them at that fraction of the explicit limit (JKR_MODEL)
JKR_MODEL = r"""
// LAMMPS 2025 granular: jkr + damping viscoelastic + tangential mindlin + rolling sds + twisting marshall
// (see deme_common.py). Pairwise: p_E (E_mix), p_Kt (8 G_mix), p_eta (eta_n0), p_xt, p_mu, p_g (LAMMPS gamma =
// Gamma/2), p_kr, p_gr, p_mur. Per material: p_Rw (a wall's radius of curvature, 0 = flat). Contact wildcards:
// ht_* (Mindlin displacement), hr_* (rolling displacement), h_tw (twist), jtouch (JKR touch flag).
{
    const float kPI = 3.14159265358979f;
    const float Emx = p_E[bodyAMatType][bodyBMatType];
    const float gco = p_g[bodyAMatType][bodyBMatType];
    const bool wallA = ARadius > 1e14f;
    const bool wallB = BRadius > 1e14f;
    const float rA = wallA ? p_Rw[bodyAMatType] : ARadius;
    const float rB = wallB ? p_Rw[bodyBMatType] : BRadius;
    float Reff;
    if (rA > 0.f && rB > 0.f) {
        Reff = rA * rB / (rA + rB);
    } else {
        Reff = fmaxf(rA, rB);
    }
    float delta = (float)overlapDepth;
    {
        // p_dcap (per material, 0 = off): the overlap the force sees is capped at p_dcap x the sphere's radius. Set on
        // a compliant or round tool (issue 502: FT-1's silicone cord, the roller) riding on a rigid land: a sphere
        // wedged under it then passes under at a bounded force, as it would under silicone, instead of being crushed
        // (a kinematic, rigid cord crushes it and DEME aborts, #346 item 6).
        const float cap = fmaxf(p_dcap[bodyAMatType], p_dcap[bodyBMatType]);
        if (cap > 0.f) {
            const float rp = wallA ? BRadius : ARadius;
            delta = fminf(delta, cap * rp);
        }
    }
    // LAMMPS GranSubModNormalJKR::touch(): once touching, held until the pull-off distance
    const float dpull = (gco > 0.f) ? 1.2277228507842888f * cbrtf(Reff * gco * gco / (Emx * Emx)) : 0.f;
    const bool touching = (delta > 0.f) || (jtouch > 0.5f && delta > -dpull);
    if (touching) {
        jtouch = 1.f;
        float a, Fne;
        const float Fpull = 3.f * kPI * gco * Reff;
        if (gco > 0.f) {
            // delta = a^2/R - sqrt(4 pi gamma a / E): with s = 4 pi gamma / E, a = (s R^2)^(1/3) y^2 and
            // delta = (s^2 R)^(1/3) d, y^4 - y = d; the stable (larger) root by Newton from above
            const float s = 4.f * kPI * gco / Emx;
            const float as = cbrtf(s * Reff * Reff);
            const float ds = cbrtf(s * s * Reff);
            const float d = delta / ds;
            float y = sqrtf(sqrtf(fmaxf(d, 0.f) + 1.5f));
            for (int it = 0; it < 6; it++) {
                y -= (y * y * y * y - y - d) / (4.f * y * y * y - 1.f);
            }
            const float x = y * y;
            a = as * x;
            // 4/3 E a^3 / R - 2 pi a^2 sqrt(4 gamma E / (pi a)) = 8 pi gamma R (2/3 x^3 - x^1.5)
            Fne = 8.f * kPI * gco * Reff * ((2.f / 3.f) * x * x * x - x * y);
        } else {
            a = sqrtf(Reff * fmaxf(delta, 0.f));
            Fne = (4.f / 3.f) * Emx * a * a * a / Reff;
        }
        const float Fncrit = fabsf(Fne + 2.f * Fpull);

        float3 wA = ARotVel;
        float3 wB = BRotVel;
        applyOriQToVector3(wA, AOriQ);
        applyOriQToVector3(wB, BOriQ);
        const float3 n = B2A;
        const float3 vr = ALinVel - BLinVel;
        const float vnn = dot(vr, n);
        const float3 vt = vr - vnn * n;
        const float rAc = wallA ? 0.f : ARadius;
        const float rBc = wallB ? 0.f : BRadius;
        const float3 wr = rAc * wA + rBc * wB;
        const float3 vtr = vt - cross(wr, n);
        const float meff = (AOwnerMass * BOwnerMass) / (AOwnerMass + BOwnerMass);
        const float dampn = p_eta[bodyAMatType][bodyBMatType] * meff * a;
        force = (Fne - dampn * vnn) * n;

        // Mindlin (displacement history, no rescale)
        const float kt = p_Kt[bodyAMatType][bodyBMatType] * a;
        const float dampt = p_xt[bodyAMatType][bodyBMatType] * dampn;
        const float Fscrit = p_mu[bodyAMatType][bodyBMatType] * Fncrit;
        float3 ht = make_float3(ht_x, ht_y, ht_z);
        {
            const float rsht = dot(ht, n);
            if (fabsf(rsht) * kt > 1e-10f * Fscrit) {
                const float m0 = length(ht);
                ht = ht - rsht * n;
                const float m1 = length(ht);
                ht = (m1 > 0.f) ? (m0 / m1) * ht : make_float3(0.f, 0.f, 0.f);
            }
        }
        ht = ht + ts * vtr;
        float3 fs = (-kt) * ht - dampt * vtr;
        {
            const float mfs = length(fs);
            if (mfs > Fscrit) {
                if (length(ht) > 0.f) {
                    fs = (Fscrit / mfs) * fs;
                    ht = (-1.f / kt) * (fs + dampt * vtr);
                } else {
                    fs = make_float3(0.f, 0.f, 0.f);
                }
            }
        }
        force = force + fs;

        // SDS rolling
        const float3 relrot = wA - wB;
        const float3 vrl = Reff * cross(relrot, n);
        // Optional cap (off unless DEME_ROLL_CAP is set): the explicit step follows the rolling spring and damper only
        // while kr R*^2 dt^2 / I and gr R*^2 dt / I stay well under 1 (I: the pair's reduced moment of inertia).
        // LAMMPS's single kr and gr, set for a D50 pair, give 1.3 and 1.8 for a 20 um sphere on a wall at dt = 0.2 t_R.
        // Capped, D50 and larger spheres keep LAMMPS's values and the Coulomb cap mu_r F_ncrit is untouched. It did not
        // stop the aborts it was written for (a squeezed pile; ORC, 2026-12-12), so the runs leave it off.
        const float invI = (wallA ? 0.f : 2.5f / (AOwnerMass * ARadius * ARadius)) +
                           (wallB ? 0.f : 2.5f / (BOwnerMass * BRadius * BRadius));
        const float rr = fmaxf(Reff * Reff * invI, 1e-30f);
        const float kr = fminf(p_kr[bodyAMatType][bodyBMatType], ROLL_CAP / (rr * ts * ts));
        const float gr = fminf(p_gr[bodyAMatType][bodyBMatType], ROLL_CAP / (rr * ts));
        const float Frcrit = p_mur[bodyAMatType][bodyBMatType] * Fncrit;
        float3 hr = make_float3(hr_x, hr_y, hr_z);
        {
            const float rdn = dot(hr, n);
            if (fabsf(rdn) * kr > 1e-10f * Frcrit) {
                const float m0 = length(hr);
                hr = hr - rdn * n;
                const float m1 = length(hr);
                hr = (m1 > 0.f) ? (m0 / m1) * hr : make_float3(0.f, 0.f, 0.f);
            }
        }
        hr = hr + ts * vrl;
        float3 fr = (-kr) * hr - gr * vrl;
        {
            const float mfr = length(fr);
            if (mfr > Frcrit) {
                if (length(hr) > 0.f) {
                    hr = (-Frcrit / (kr * mfr)) * fr - (gr / kr) * vrl;
                    fr = (Frcrit / mfr) * fr;
                } else {
                    fr = make_float3(0.f, 0.f, 0.f);
                }
            }
        }
        float3 tq = Reff * cross(n, fr);

        // Marshall twisting (LAMMPS: k_twist from the unscaled Mindlin k)
        const float magtwist = dot(relrot, n);
        const float ktw = 0.5f * p_Kt[bodyAMatType][bodyBMatType] * a * a;
        const float dtw = 0.5f * dampt * a * a;
        const float Mtcrit = (2.f / 3.f) * p_mu[bodyAMatType][bodyBMatType] * a * Fncrit;
        h_tw += magtwist * ts;
        float Mt = -ktw * h_tw - dtw * magtwist;
        if (fabsf(Mt) > Mtcrit) {
            const float sg = (float)((magtwist > 0.f) - (magtwist < 0.f));
            h_tw = (Mtcrit * sg - dtw * magtwist) / ktw;
            Mt = -Mtcrit * sg;
        }
        tq = tq + Mt * n;
        //NANCHECK
        A_only_torque = A_only_torque + tq;
        B_only_torque = B_only_torque - tq;

        ht_x = ht.x;
        ht_y = ht.y;
        ht_z = ht.z;
        hr_x = hr.x;
        hr_y = hr.y;
        hr_z = hr.z;
    } else {
        jtouch = 0.f;
        ht_x = 0.f;
        ht_y = 0.f;
        ht_z = 0.f;
        hr_x = 0.f;
        hr_y = 0.f;
        hr_z = 0.f;
        h_tw = 0.f;
    }
}
"""


def lammps_terms(model_string):
    """dem.model()'s LAMMPS granular string -> the pairwise constants JKR_MODEL reads."""
    t = model_string.split()
    if not (t[0] == "jkr" and t[5:7] == ["damping", "viscoelastic"] and t[7:10] == ["tangential", "mindlin", "NULL"]
            and t[12:14] == ["rolling", "sds"] and t[17:] == ["twisting", "marshall"]):
        raise ValueError("unexpected contact model: " + model_string)
    E, eta0, nu, gam = (float(v) for v in t[1:5])
    xt, mu = float(t[10]), float(t[11])
    kr, gr, mur = (float(v) for v in t[14:17])
    return dict(p_E=E / (2 * (1 - nu ** 2)),                 # LAMMPS mix_stiffnessE(E, E, nu, nu) = ..._wall(E, nu)
                p_Kt=8 * E / (4 * (2 - nu) * (1 + nu)),       # 8 * mix_stiffnessG
                p_eta=eta0, p_xt=xt, p_mu=mu, p_g=gam, p_kr=kr, p_gr=gr, p_mur=mur)


def jkr_check(Emix, gam, R, delta):
    """Contact radius and JKR force for one contact, as JKR_MODEL computes them (float math aside) and as LAMMPS's
    closed form does: a cross-check that runs on the CPU."""
    s = 4 * math.pi * gam / Emix
    a_s, d_s = (s * R * R) ** (1 / 3), (s * s * R) ** (1 / 3)
    d = delta / d_s
    y = math.sqrt(math.sqrt(max(d, 0.0) + 1.5))
    for _ in range(6):
        y -= (y ** 4 - y - d) / (4 * y ** 3 - 1)
    x = y * y
    a_newton = a_s * x
    F_newton = 8 * math.pi * gam * R * (2 / 3 * x ** 3 - x * y)
    # LAMMPS GranSubModNormalJKR::calculate_contact_radius / calculate_forces
    dR = delta * R
    R2, dR2 = R * R, dR * dR
    t0 = gam * gam * R2 * R2 * Emix
    t1 = 27 * math.pi ** 2 * t0
    t2 = 8.0 * dR * dR2 * Emix ** 3
    t3 = 4.0 * dR2 * Emix
    t4 = (t1 + t2 + 3 * math.sqrt(3) * math.pi * math.sqrt(max(0.0, t0 * (t1 + 2 * t2)))) ** (1 / 3)
    t5 = t3 / t4 + t4 / Emix
    t6 = math.sqrt(max(0.0, 2 * dR + t5))
    a_lmp = (t6 + math.sqrt(max(0.0, 4 * dR - t5 + 6 * math.sqrt(6) * gam * math.pi * R2 / (Emix * t6)))) / math.sqrt(6)
    F_lmp = 4 / 3 * Emix * a_lmp ** 3 / R - 2 * math.pi * a_lmp ** 2 * math.sqrt(4 * gam * Emix / (math.pi * a_lmp))
    return a_newton, a_lmp, F_newton, F_lmp


# ------------------------------------------------------------------ materials ------------------------------------
def material_table(models, radii=None, caps=None):
    """models: {name: dem.model() string}; the first is the powder (powder-powder), each other one the powder's
    contact with that wall. radii: {name: wall radius of curvature} (0 = flat). caps: {name: overlap cap as a fraction
    of the sphere's radius} (0 = none; JKR_MODEL's p_dcap). Returns {name: {prop: value}}."""
    radii = radii or {}
    caps = caps or {}
    out = {}
    for k, s in models.items():
        d = lammps_terms(s)
        d["p_Rw"] = float(radii.get(k, 0.0))
        d["p_dcap"] = float(caps.get(k, 0.0))
        out[k] = d
    return out


NANCHECK = r"""
        if (!(isfinite(force.x) && isfinite(force.y) && isfinite(force.z) && isfinite(tq.x) && isfinite(tq.y) && isfinite(tq.z))) {
            printf("NANCHECK d=%g R=%g g=%g E=%g a=%g Fne=%g Fnc=%g vnn=%g kt=%g dampn=%g fs=%g %g %g fr=%g %g %g Mt=%g ktw=%g htw=%g mA=%g mB=%g rA=%g rB=%g wA=%d wB=%d n=%g %g %g wA=%g %g %g\n",
                   delta, Reff, gco, Emx, a, Fne, Fncrit, vnn, kt, dampn, fs.x, fs.y, fs.z, fr.x, fr.y, fr.z, Mt, ktw, h_tw,
                   AOwnerMass, BOwnerMass, ARadius, BRadius, (int)wallA, (int)wallB, n.x, n.y, n.z, wA.x, wA.y, wA.z);
        }
"""


def make_solver(device_ids=(0,), verbosity="INFO"):
    import deme
    solver = deme.DEMSolver(list(device_ids))
    solver.SetVerbosity(verbosity)
    # DEME 3.2 with its mass properties and clump templates compiled into the kernels gives non-finite velocities for
    # these 1e-11 kg spheres as soon as real contacts form (checked on ORC, 2026-12-12); read from memory, they run
    solver.DisableJitifyMassProperties()
    solver.DisableJitifyClumpTemplates()
    src = JKR_MODEL.replace("        //NANCHECK\n", NANCHECK if os.environ.get("DEME_NANCHECK") else "")
    cap = os.environ.get("DEME_ROLL_CAP", ROLL_CAP)                    # e.g. DEME_ROLL_CAP=0.15
    src = src.replace("ROLL_CAP", "1e30f" if cap in (None, "", "none") else f"{float(cap):.6g}f")
    model = solver.DefineContactForceModel(src)
    model.SetMustHaveMatProp(set(PAIR_PROPS + MAT_PROPS))
    model.SetMustPairwiseMatProp(set(PAIR_PROPS))
    model.SetPerContactWildcards(set(WILDCARDS))
    return solver


def load_materials(solver, table):
    """table from material_table(); returns {name: DEMMaterial}. Pair values with the powder (the first entry) are set
    explicitly, so DEME never averages two materials' values."""
    names = list(table)
    mats = {k: solver.LoadMaterial({p: float(v) for p, v in table[k].items()}) for k in names}
    powder = names[0]
    for k in names[1:]:
        for p in PAIR_PROPS:
            solver.SetMaterialPropertyPair(p, mats[powder], mats[k], float(table[k][p]))
    return mats


# ------------------------------------------------------------------ size classes ---------------------------------
def size_classes(l=1.0, nbins=48):
    """Log-spaced diameter classes over the DEM cut (20-75 um x l): DEME needs one sphere template per size."""
    e = np.geomspace(dem.D_LO * l, dem.D_HI * l, nbins + 1)
    return np.sqrt(e[:-1] * e[1:]), e


def classify(d, edges):
    return np.clip(np.searchsorted(edges, d, side="right") - 1, 0, len(edges) - 2)


def snap(d, l=1.0):
    """Diameters -> their size class's diameter (the DEME template's). Pack with these, so that no two spheres overlap
    once they take their template's size (DEME 3.2 aborts on spheres that overlap at the start)."""
    centers, edges = size_classes(l)
    return centers[classify(np.asarray(d, float), edges)]


def sphere_templates(solver, material, centers):
    return [solver.LoadSphereType(dem.RHO * math.pi / 6 * dc ** 3, dc / 2, material) for dc in centers]


def refill_diameters(n, l, rng):
    """hopper_dem.py's refill draw: number log-normal, clipped (not truncated) to the cut."""
    mu_n = math.log(dem.D50_V * l) - 3 * dem.SIG ** 2
    return np.clip(np.exp(mu_n + dem.SIG * rng.standard_normal(n)), dem.D_LO * l, dem.D_HI * l)


# ------------------------------------------------------------------ packing --------------------------------------
_OFF = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)])


def rsa_pack(inside, bounds, d, seed=3, tries=40, batch=20000, kmax=24, fixed=None, chunk=4000):
    """Random sequential addition, vectorised (numpy only): dem.rsa_pack's rule (largest first, each sphere gets
    `tries` random positions, counted before the inside test, and is skipped if none fits) for millions of spheres.
    inside(P, r) -> bool array for centers P (m x 3) and radii r. fixed = (P0, d0): spheres already there
    (obstacles). Returns the positions and diameters placed (largest first)."""
    rng = np.random.default_rng(seed)
    lo = np.array(bounds[0::2], float)
    hi = np.array(bounds[1::2], float)
    d = np.sort(np.asarray(d, float))[::-1]
    nfix = 0 if fixed is None else len(fixed[1])
    dmax = max(float(d[0]), float(np.max(fixed[1])) if nfix else 0.0)
    c = dmax * 1.0001
    nc = np.maximum(1, np.ceil((hi - lo) / c).astype(np.int64))
    ncs = tuple(int(v) for v in nc)
    ncell = int(np.prod(nc))
    table = np.full((ncell + 1, kmax), -1, np.int64)
    cnt = np.zeros(ncell + 1, np.int64)
    P = np.empty((nfix + len(d) + 1, 3), np.float32)       # coordinates relative to lo, float32 for speed
    R = np.zeros(nfix + len(d) + 1, np.float32)
    P[-1] = 1e9                                            # index -1 is the sentinel: far away, radius 0
    n = 0

    def cell_of(q):
        return np.clip(np.floor((q - lo) / c).astype(np.int64), 0, nc - 1)

    def ranks(cs):
        first = np.r_[0, np.flatnonzero(cs[1:] != cs[:-1]) + 1]
        return np.arange(len(cs)) - np.repeat(first, np.diff(np.r_[first, len(cs)]))

    def insert(q, r):
        nonlocal n
        cid = np.ravel_multi_index(tuple(cell_of(q).T), ncs)
        order = np.argsort(cid, kind="stable")
        cs = cid[order]
        slot = cnt[cs] + ranks(cs)
        keep = slot < kmax
        ids = n + np.arange(int(keep.sum()))
        sel = order[keep]
        table[cs[keep], slot[keep]] = ids
        np.add.at(cnt, cs[keep], 1)
        P[ids] = q[sel] - lo
        R[ids] = r[sel]
        n += len(ids)
        return sel

    def neighbours(q, tab):
        nb = cell_of(q)[:, None, :] + _OFF[None, :, :]
        ok = np.all((nb >= 0) & (nb < nc), axis=2)
        cid = np.ravel_multi_index(tuple(np.clip(nb, 0, nc - 1).transpose(2, 0, 1)), ncs)
        cid[~ok] = ncell
        return tab[cid].reshape(len(q), -1)

    def hits(q, r, idx, Pt, Rt):
        qf = (q - lo).astype(np.float32)
        # a gap of 1e-3 of the radii: DEME 3.2 aborts on spheres that overlap when it starts ("Non-finite
        # rollingResistanceLength"), so the packer must leave none, even after the float32 rounding here
        lim = (r.astype(np.float32)[:, None] + Rt[idx]) * np.float32(1.001)
        dx = qf[:, 0:1] - Pt[idx, 0]
        s = dx * dx
        dx = qf[:, 1:2] - Pt[idx, 1]
        s += dx * dx
        dx = qf[:, 2:3] - Pt[idx, 2]
        s += dx * dx
        return s < lim * lim

    if nfix:
        insert(np.asarray(fixed[0], float), 0.5 * np.asarray(fixed[1], float))
    nfix = n
    pending = np.arange(len(d))
    used = np.zeros(len(d), np.int64)
    while pending.size:
        take = pending[:batch]
        used[take] += 1
        r = 0.5 * d[take]
        q = lo + rng.random((len(take), 3)) * (hi - lo)
        ok = inside(q, r)
        for s0 in range(0, len(take), chunk):
            sl = slice(s0, s0 + chunk)
            m = np.flatnonzero(ok[sl]) + s0
            if m.size:
                ok[m] = ~np.any(hits(q[m], r[m], neighbours(q[m], table), P, R), axis=1)
        cand = np.flatnonzero(ok)
        placed = np.empty(0, np.int64)
        if cand.size:
            # clashes within the batch: the lower index (the larger sphere) wins
            qc, rc = q[cand], r[cand]
            cid = np.ravel_multi_index(tuple(cell_of(qc).T), ncs)
            order = np.argsort(cid, kind="stable")
            cs = cid[order]
            rk = ranks(cs)
            tb = np.full((ncell + 1, int(rk.max()) + 1), -1, np.int64)
            tb[cs, rk] = order
            Pc = np.vstack([(qc - lo).astype(np.float32), np.full((1, 3), 1e9, np.float32)])
            Rc = np.r_[rc, 0.0].astype(np.float32)
            keep = np.ones(len(cand), bool)
            for s0 in range(0, len(cand), chunk):
                idx = neighbours(qc[s0:s0 + chunk], tb)
                own = np.arange(s0, s0 + len(idx))[:, None]
                h = hits(qc[s0:s0 + chunk], rc[s0:s0 + chunk], idx, Pc, Rc) & (idx >= 0) & (idx < own)
                keep[s0:s0 + chunk] = ~np.any(h, axis=1)
            cand = cand[keep]
            placed = take[cand[insert(q[cand], r[cand])]]
        done = np.zeros(len(d), bool)
        done[placed] = True
        done[take[used[take] >= tries]] = True
        pending = pending[~done[pending]]
    return P[nfix:n].astype(float) + lo, 2 * R[nfix:n].astype(float)


# ------------------------------------------------------------------ wall meshes ----------------------------------
def hexahedron(origin, a, b, c):
    """8 corners of the parallelepiped origin + i a + j b + k c (LAMMPS's region prism)."""
    o, a, b, c = (np.asarray(v, float) for v in (origin, a, b, c))
    return np.array([o + i * a + j * b + k * c for k in (0, 1) for j in (0, 1) for i in (0, 1)])


def box(x0, x1, y0, y1, z0, z1):
    return hexahedron((x0, y0, z0), (x1 - x0, 0, 0), (0, y1 - y0, 0), (0, 0, z1 - z0))


_HEX_FACES = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def prism_ngon(cx, cy, r, z0, z1, n=12):
    """A closed n-gon prism along z (a brush bundle), circumscribing a circle of radius r."""
    rv = r / math.cos(math.pi / n)
    t = 2 * math.pi * (np.arange(n) + 0.5) / n
    ring = np.c_[cx + rv * np.cos(t), cy + rv * np.sin(t)]
    v = np.vstack([np.c_[ring, np.full(n, z0)], np.c_[ring, np.full(n, z1)]])
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return v, faces


def write_obj(path, solids):
    """solids: list of (vertices, faces) or 8-corner arrays (hexahedra). Writes one Wavefront OBJ with outward-facing
    triangles and one facet normal each (DEME's loader uses supplied normals to fix the winding); returns one part id
    per triangle (for DEMMesh.SetPatchIDs: one convex patch per solid)."""
    lines, part = [], []
    nv = nn = 0
    for k, s in enumerate(solids):
        if isinstance(s, np.ndarray):
            v, faces = s, _HEX_FACES
        else:
            v, faces = np.asarray(s[0], float), s[1]
        center = v.mean(axis=0)
        for p in v:
            lines.append("v %.9e %.9e %.9e" % tuple(p))
        for f in faces:
            for i in range(1, len(f) - 1):
                tri = [f[0], f[i], f[i + 1]]
                p0, p1, p2 = v[tri[0]], v[tri[1]], v[tri[2]]
                nrm = np.cross(p1 - p0, p2 - p0)
                if np.dot(nrm, (p0 + p1 + p2) / 3 - center) < 0:
                    tri = [tri[0], tri[2], tri[1]]
                    nrm = -nrm
                nrm = nrm / np.linalg.norm(nrm)
                lines.append("vn %.9f %.9f %.9f" % tuple(nrm))
                nn += 1
                lines.append("f " + " ".join("%d//%d" % (nv + 1 + t, nn) for t in tri))
                part.append(k)
        nv += len(v)
    with open(path, "w") as fh:
        fh.write("# DEME wall mesh (issue #346), meters\n" + "\n".join(lines) + "\n")
    return part


def add_wall_mesh(solver, path, solids, material, family, mass=1.0e3):
    """A rigid wall made of convex solids, one patch each."""
    part = write_obj(path, solids)
    mesh = solver.AddWavefrontMeshObject(path, material)
    if len(set(part)) > 1:
        mesh.SetPatchIDs(part)
    mesh.SetMass(mass)
    mesh.SetMOI([mass, mass, mass])
    mesh.SetFamily(family)
    return mesh


def as_xyz(seq):
    """DEME's list[float3] (tuples, lists or objects with x, y, z) -> n x 3 array."""
    seq = list(seq)
    if seq and hasattr(seq[0], "x"):
        return np.array([(p.x, p.y, p.z) for p in seq], float)
    return np.asarray(seq, float).reshape(-1, 3)


# ------------------------------------------------------------------ host-driven motion ---------------------------
class Driver:
    """Moves a rigid object along a prescribed path by velocity: before each sub-step of length h the object's
    velocity is set so that it reaches path(t + h) at the end of it (no drift, no teleporting). The object's family
    must have "as is" prescribed linear and angular velocity (SetFamilyPrescribedLinVel(F), ...AngVel(F)).
    path(t) -> absolute position of the object's reference point (its initial position plus the offset)."""

    def __init__(self, tracker, path):
        self.tracker, self.path = tracker, path

    def step(self, t, h):
        p = np.asarray(self.tracker.Pos(), float)
        v = (np.asarray(self.path(t + h), float) - p) / h
        self.tracker.SetVel([float(v[0]), float(v[1]), float(v[2])])
        return v


# ------------------------------------------------------------------ output ---------------------------------------
def write_lammps_dump(path, step, box6, cols):
    """A LAMMPS custom dump (one frame) that dem.read_dump reads: cols is an ordered dict of equal-length arrays."""
    keys = list(cols)
    n = len(cols[keys[0]])
    a = np.column_stack([np.asarray(cols[k], float) for k in keys]) if n else np.zeros((0, len(keys)))
    fmt = ["%d" if k in ("id", "type") else "%.9e" for k in keys]
    with open(path, "w") as fh:
        fh.write("ITEM: TIMESTEP\n%d\nITEM: NUMBER OF ATOMS\n%d\nITEM: BOX BOUNDS ff ff ff\n" % (step, n))
        fh.write("%.9e %.9e\n%.9e %.9e\n%.9e %.9e\n" % tuple(box6))
        fh.write("ITEM: ATOMS " + " ".join(keys) + "\n")
        np.savetxt(fh, a, fmt=fmt)


def save_frame(path, **arrays):
    np.savez_compressed(path, **{k: np.asarray(v, np.float32 if k not in ("id", "type") else np.int64)
                                 for k, v in arrays.items()})


def read_frame(path):
    """A saved frame (npz) -> dict of arrays with dem.read_dump's keys."""
    with np.load(path) as z:
        return {k: z[k].astype(float) for k in z.files}


def owner_state(solver, families_keep, type_of=None, vel=True):
    """Every owner's position, radius (from its mass), velocity and family, filtered to families_keep."""
    n = solver.GetNumOwners()
    fam = np.asarray(solver.GetOwnerFamily(0, n), int)
    sel = np.flatnonzero(np.isin(fam, list(families_keep)))
    pos = as_xyz(solver.GetOwnerPosition(0, n))[sel]
    mass = np.asarray(solver.GetOwnerMass(0, n), float)[sel]
    out = dict(id=sel + 1, family=fam[sel], x=pos[:, 0], y=pos[:, 1], z=pos[:, 2],
               radius=(3 * mass / (4 * math.pi * dem.RHO)) ** (1 / 3))
    if vel:
        v = as_xyz(solver.GetOwnerVelocity(0, n))[sel]
        out.update(vx=v[:, 0], vy=v[:, 1], vz=v[:, 2])
    out["type"] = np.array([type_of.get(f, 1) for f in out["family"]]) if type_of else np.ones(len(sel), int)
    return out


def write_json(path, obj):
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, default=float)
