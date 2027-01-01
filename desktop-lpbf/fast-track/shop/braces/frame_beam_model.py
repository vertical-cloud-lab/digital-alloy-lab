"""Independent 3D beam-element model of the FT-1 gantry and base frame (audit, written from scratch; no repo FEA code).

COPIED for decision 18 (Jan 1, 2027) from audit 2's branch claude/audit-ft1-dec26-mechanical at 3eba851b
(desktop-lpbf/fast-track/audit-dec26/mechanical/frame/frame_beam_model.py). Unchanged except build(), which gains:
  braces=[(portal, z_left, z_right, joint), ...]  portal diagonals in the front or back portal, z on the left and
      right posts' axes (as cad/ft_model.py's P["portal_diag"]); joint "pivot" = 80/20 14014 at both ends (square cut,
      pins 22.5 off the posts' faces, free about y), "br2" = audit 2's stand-in for g4b (two brackets' stiffness at the
      posts' faces; no real part fits an angled end that way);
  back_knee / front_knee = "pivot120" | "sup160" | "sup320" | "sup480", or a (left, right) pair of them: the portals'
  top-corner braces (as drawn:
      back "pivot120" on 14014s, front "sup160" = 30-2565; 320 and 480 are 80/20's 30-2570 and 30-2575).
g4b=True is kept and gives audit 2's numbers.

Units: N, mm, tonne (so E in MPa, frequencies in Hz). 12-DOF Timoshenko beams, consistent mass, rigid offsets by
master/slave reduction, joints as 6-DOF springs between a member's end node and a node rigidly tied to the host member.
Geometry: read from cad/ft_model.py at 499a3a4 (default P["gantry"] = four_post_braced_front_g3) and checked against
the built model's bounding boxes (/tmp/scripts/model/ft1_parts.json). Section data: 80/20's product pages (read
2026-12-28, saved numbers in 8020_published_specs.json): 30-3030 Ix = Iy = 2.7221 cm4, 3.144 cm2, 0.0487 lb/in;
45-4545 Ix = Iy = 13.9604 cm4, 7.587 cm2, 0.1143 lb/in; 6063-T6, E 68,947.6 MPa. J is not published: taken as
JF * I (default 0.15, an estimate for an open four-slot section: core square plus thin lips), varied in the sweep.

Usage: python frame_beam_model.py            (writes results.json and prints tables)
"""
import json
import math
import sys

import numpy as np
import scipy.linalg as sla

E_AL, NU = 68947.6, 0.33
G_AL = E_AL / (2 * (1 + NU))
LB_IN = 0.45359237 / 25.4 * 1e-3           # lb/in -> tonne/mm
KAPPA = 0.4                                 # shear factor for a slotted section (est.)


def sections(JF=0.15):
    return {
        "30": dict(A=314.4, Iy=27221.0, Iz=27221.0, J=JF * 27221.0, m=0.0487 * LB_IN, E=E_AL, G=G_AL),
        "45": dict(A=758.7, Iy=139604.0, Iz=139604.0, J=JF * 139604.0, m=0.1143 * LB_IN, E=E_AL, G=G_AL),
        # MK-09 flange plate (12 x 120) with its top flange (95 x 12) as one L section along y (6061, 2.70 g/cc);
        # Iy: about the local y axis, Iz: about local z; local z is set to world z by up=(0, 0, 1)
        "L": dict(A=2581.0, Iy=3.09e6, Iz=1.97e6, J=1.24e5, m=2581.0 * 2.70e-9, E=68900.0, G=25900.0),
        # far-side plate 10 x 120
        "F": dict(A=1200.0, Iy=1.44e6, Iz=1.0e4, J=4.0e4, m=1200.0 * 2.70e-9, E=68900.0, G=25900.0),
    }


class Model:
    def __init__(self):
        self.X, self.el, self.spr, self.slave, self.lumps, self.fix = [], [], [], {}, [], set()
        self.joints = []                      # (name, spring index)

    def node(self, p):
        self.X.append(np.array(p, float))
        return len(self.X) - 1

    def member(self, a, b, sec, stations=None, hmax=45.0, up=None):
        """Beam from a to b with nodes at the named stations (points projected on the axis). Returns {name: node}."""
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        e = (b - a) / L
        st = {"a": 0.0, "b": L}
        for k, p in (stations or {}).items():
            st[k] = float(np.clip(np.dot(np.array(p, float) - a, e), 0.0, L))
        ts = sorted(set(round(v, 6) for v in st.values()))
        full = [ts[0]]
        for t0, t1 in zip(ts[:-1], ts[1:]):
            n = max(1, int(math.ceil((t1 - t0) / hmax)))
            full += [t0 + (t1 - t0) * (i + 1) / n for i in range(n)]
        ids = [self.node(a + e * t) for t in full]
        for i0, i1 in zip(ids[:-1], ids[1:]):
            self.el.append((i0, i1, sec, up))
        return {k: ids[int(np.argmin([abs(t - v) for t in full]))] for k, v in st.items()}

    def rigid(self, slave, master):
        assert master not in self.slave and slave not in self.slave and slave != master
        self.slave[slave] = master

    def spring(self, n1, n2, kt, kr, frame=None, name=""):
        self.spr.append((n1, n2, np.array(kt, float), np.array(kr, float), np.eye(3) if frame is None else frame))
        self.joints.append((name, len(self.spr) - 1))

    def lump(self, n, m, I=None):
        self.lumps.append((n, m, np.zeros((3, 3)) if I is None else np.array(I, float)))

    # ---- assembly ----
    def assemble(self, SEC):
        n = 6 * len(self.X)
        K, M = np.zeros((n, n)), np.zeros((n, n))
        for i0, i1, sec, up in self.el:
            s = SEC[sec]
            ke, me, T = beam_km(self.X[i0], self.X[i1], s, up)
            dof = np.r_[6 * i0:6 * i0 + 6, 6 * i1:6 * i1 + 6]
            K[np.ix_(dof, dof)] += T.T @ ke @ T
            M[np.ix_(dof, dof)] += T.T @ me @ T
        for n1, n2, kt, kr, R in self.spr:
            k6 = np.zeros((6, 6))
            k6[:3, :3] = R.T @ np.diag(kt) @ R
            k6[3:, 3:] = R.T @ np.diag(kr) @ R
            dof = np.r_[6 * n1:6 * n1 + 6, 6 * n2:6 * n2 + 6]
            K[np.ix_(dof, dof)] += np.block([[k6, -k6], [-k6, k6]])
        for nd, m, I in self.lumps:
            M[6 * nd:6 * nd + 3, 6 * nd:6 * nd + 3] += m * np.eye(3)
            M[6 * nd + 3:6 * nd + 6, 6 * nd + 3:6 * nd + 6] += I
        # reduction u = T q : slaves follow masters rigidly, fixed dofs dropped
        free_nodes = [i for i in range(len(self.X)) if i not in self.slave]
        col, cols = {}, 0
        for i in free_nodes:
            for d in range(6):
                if (i, d) not in self.fix:
                    col[(i, d)] = cols
                    cols += 1
        T = np.zeros((n, cols))
        for i in range(len(self.X)):
            m_ = self.slave.get(i, i)
            r = self.X[i] - self.X[m_]
            for d in range(6):
                c = col.get((m_, d))
                if c is None:
                    continue
                if d < 3:
                    T[6 * i + d, c] = 1.0
                else:
                    ax = np.zeros(3)
                    ax[d - 3] = 1.0
                    T[6 * i:6 * i + 3, c] = np.cross(ax, r)
                    T[6 * i + d, c] = 1.0
        return K, M, T

    def spring_forces(self, u):
        """Force and moment each spring carries (local frame) for a full displacement vector u."""
        out = []
        for (name, k) in self.joints:
            n1, n2, kt, kr, R = self.spr[k]
            d = u[6 * n1:6 * n1 + 6] - u[6 * n2:6 * n2 + 6]
            out.append((name, kt * (R @ d[:3]), kr * (R @ d[3:])))
        return out


def beam_km(xa, xb, s, up=None):
    L = np.linalg.norm(xb - xa)
    ex = (xb - xa) / L
    ref = np.array(up, float) if up is not None else (np.array([0, 0, 1.0]) if abs(ex[2]) < 0.9 else np.array([1.0, 0, 0]))
    ey = np.cross(ref, ex)
    ey /= np.linalg.norm(ey)
    ez = np.cross(ex, ey)
    R = np.vstack([ex, ey, ez])
    T = np.zeros((12, 12))
    for i in range(4):
        T[3 * i:3 * i + 3, 3 * i:3 * i + 3] = R
    E, G, A, Iy, Iz, J = s["E"], s["G"], s["A"], s["Iy"], s["Iz"], s["J"]
    k = np.zeros((12, 12))
    k[0, 0] = k[6, 6] = E * A / L
    k[0, 6] = k[6, 0] = -E * A / L
    k[3, 3] = k[9, 9] = G * J / L
    k[3, 9] = k[9, 3] = -G * J / L
    for (I, v1, r1, v2, r2, sg) in ((Iz, 1, 5, 7, 11, 1.0), (Iy, 2, 4, 8, 10, -1.0)):
        ph = 12 * E * I / (KAPPA * G * A * L * L)
        c = E * I / ((1 + ph) * L ** 3)
        kb = c * np.array([[12, 6 * L, -12, 6 * L],
                           [6 * L, (4 + ph) * L * L, -6 * L, (2 - ph) * L * L],
                           [-12, -6 * L, 12, -6 * L],
                           [6 * L, (2 - ph) * L * L, -6 * L, (4 + ph) * L * L]])
        sgn = np.array([1, sg, 1, sg])
        kb = kb * np.outer(sgn, sgn)
        idx = [v1, r1, v2, r2]
        k[np.ix_(idx, idx)] += kb
    m = np.zeros((12, 12))
    mt = s["m"] * L
    m[0, 0] = m[6, 6] = mt / 3
    m[0, 6] = m[6, 0] = mt / 6
    rp = (Iy + Iz) / A
    m[3, 3] = m[9, 9] = mt * rp / 3
    m[3, 9] = m[9, 3] = mt * rp / 6
    for (v1, r1, v2, r2, sg) in ((1, 5, 7, 11, 1.0), (2, 4, 8, 10, -1.0)):
        mb = mt / 420 * np.array([[156, 22 * L, 54, -13 * L],
                                  [22 * L, 4 * L * L, 13 * L, -3 * L * L],
                                  [54, 13 * L, 156, -22 * L],
                                  [-13 * L, -3 * L * L, -22 * L, 4 * L * L]])
        sgn = np.array([1, sg, 1, sg])
        mb = mb * np.outer(sgn, sgn)
        idx = [v1, r1, v2, r2]
        m[np.ix_(idx, idx)] += mb
    return k, m, T


def frame_of(e1, hint=None):
    e1 = np.array(e1, float)
    e1 /= np.linalg.norm(e1)
    h = np.array(hint, float) if hint is not None else (np.array([0, 0, 1.0]) if abs(e1[2]) < 0.9 else np.array([1.0, 0, 0]))
    e2 = np.cross(h, e1)
    e2 /= np.linalg.norm(e2)
    return np.vstack([e1, e2, np.cross(e1, e2)])


# ---------------------------------------------------------------------------------------------------------------
# joint classes. kt: N/mm (three local axes), kr: N mm/rad (three local axes). RIG = effectively rigid.
# ---------------------------------------------------------------------------------------------------------------
RIG_T, RIG_R = 1.0e7, 1.0e11


def joint_table(case, kb=3.0e6, kt_b=2.0e4, k_foot=1.0e8, kt_piv=1.5e4, k_sup=5.0e6, k_plate=5.0e7, eps=1.0e3):
    """case: 'rigid', 'pinned', 'spring'. kb: rotational stiffness of ONE 30-4302 bracket joint (N mm/rad)."""
    if case == "rigid":
        r = dict(kt=[RIG_T] * 3, kr=[RIG_R] * 3)
        return {k: r for k in ("br1", "br2", "foot", "pivot", "sup45", "plate", "angle", "box")} | {
            "box": dict(kt=[RIG_T] * 3, kr=[eps] * 3)}
    if case == "pinned":                    # translations held, bending rotations free; a token torsion stops spin
        p = dict(kt=[RIG_T] * 3, kr=[eps, eps, eps])
        return {"br1": p, "br2": p, "foot": p, "pivot": p, "sup45": p, "angle": p,
                "plate": dict(kt=[RIG_T] * 3, kr=[RIG_R] * 3), "box": dict(kt=[RIG_T] * 3, kr=[eps] * 3)}
    return {
        "br1": dict(kt=[kt_b] * 3, kr=[kb] * 3),
        "br2": dict(kt=[2 * kt_b] * 3, kr=[2 * kb] * 3),
        "foot": dict(kt=[1.0e5] * 3, kr=[k_foot] * 3),
        "pivot": dict(kt=[kt_piv] * 3, kr=[0.0 + eps, kb / 3, kb / 3]),      # local 1 = the pin's axis: free
        "sup45": dict(kt=[kt_b] * 3, kr=[k_sup] * 3),
        "plate": dict(kt=[1.0e5] * 3, kr=[k_plate] * 3),
        "angle": dict(kt=[kt_b] * 3, kr=[kb] * 3),
        "box": dict(kt=[1.0e4] * 3, kr=[eps] * 3),                           # an M6 through sheet: translation only
    }


# ---------------------------------------------------------------------------------------------------------------
# geometry (mm; origin on the powder plane; +x recoat, +y back, +z up). From ft_model.py lines 949-1056 at 499a3a4.
# ---------------------------------------------------------------------------------------------------------------
XC, YC, ZB = -28.0, 45.0, -272.6
RY = (YC - 133.35, YC + 133.35)             # -88.35, 178.35
UX = (XC - 260.0, XC + 260.0)               # -288, 232
HP, H = 22.5, 15.0
YF = RY[0] - H - 25.0 - HP                  # -150.85
Z_RT = -64.6                                # support rails' top = the box's underside (Saginaw, as modeled)
Z_TOP, Z_BEAM = 496.4, 441.3
FOOT_T = 15.875
KF = (160.0 - 30.0) / math.sqrt(2)          # 30-2565: centerline ends this far from the inside corner
DIAG_DROP = (70.0, 0.0)
FOCUS = np.array([0.0, -30.0, 0.0])


def build(case="spring", JF=0.15, base="bolts", box=True, box_kg=22.0, box_dz=0.0, box_bolts=True, tie_front=False,
          mk09_extra=True, ground=None, no_diag=False, no_b10=False, fix_back=False, g4b=False, braces=None,
          back_knee="pivot120", front_knee="sup160", **jk):
    """ground: None (fixed at the bench top) or dict(kz=..., kxy=..., kr=...) springs to ground under every support
    point (a crude stand-in for a compliant top). Returns the model and a dict of named nodes."""
    JT = joint_table(case, **jk)
    m = Model()
    N = {}

    def join(end, host, kind, axis, name, hint=None):
        """Tie member end node `end` to host member node `host` (rigid offset) through a joint of class `kind`."""
        f = m.node(m.X[end])
        m.rigid(f, host)
        j = JT[kind]
        m.spring(end, f, j["kt"], j["kr"], frame_of(axis, hint), name)

    z_br, z_sr = ZB + H, Z_RT - H
    xs_post = (XC - 275.0, XC + 275.0)
    # base rails (bolted to the bench at x = xc + (-250, 0, 250)) and support rails
    for iy, y in enumerate(RY):
        st = {f"bolt{k}": (XC + dx, y, z_br) for k, dx in enumerate((-250.0, 0.0, 250.0))}
        st |= {f"post{k}": (x, y, z_br) for k, x in enumerate(xs_post)}
        st |= {f"knee{k}": (x + s * (H + KF), y, z_br) for k, (x, s) in enumerate(zip(xs_post, (1, -1)))}
        N[f"BR{iy}"] = m.member((XC - 290, y, z_br), (XC + 290, y, z_br), "30", st)
        st = {f"post{k}": (x, y, z_sr) for k, x in enumerate(xs_post)}
        st |= {f"up{k}": (x, y, z_sr) for k, x in enumerate(UX)}
        st |= {f"box{k}": (XC + dx, y, z_sr) for k, dx in enumerate((-184.15, 184.15))}
        N[f"SR{iy}"] = m.member((XC - 290, y, z_sr), (XC + 290, y, z_sr), "30", st)
    # base cross members, support posts, B10 knee supports
    for ix, (x, s) in enumerate(zip(xs_post, (1, -1))):
        st = {f"knee{iy}": (x, y + sy * (H + KF), z_br) for iy, (y, sy) in enumerate(zip(RY, (1, -1)))}
        N[f"CM{ix}"] = c = m.member((x, RY[0] + H, z_br), (x, RY[1] - H, z_br), "30", st)
        join(c["a"], N["BR0"][f"post{ix}"], "br1", (0, 1, 0), f"cross member {ix} front end")
        join(c["b"], N["BR1"][f"post{ix}"], "br1", (0, 1, 0), f"cross member {ix} back end")
        for iy, (y, sy) in enumerate(zip(RY, (1, -1))):
            st = {"kx": (x, y, ZB + 2 * H + KF)}
            N[f"SP{ix}{iy}"] = p = m.member((x, y, ZB + 2 * H), (x, y, Z_RT - 2 * H), "30", st)
            join(p["a"], N[f"BR{iy}"][f"post{ix}"], "br2", (0, 0, 1), f"support post {ix}{iy} base (2 brackets)")
            join(p["b"], N[f"SR{iy}"][f"post{ix}"], "br1", (0, 0, 1), f"support post {ix}{iy} top (1 bracket)")
            if not no_b10:
                for tag, pa, pb, host in (
                        ("x", (x + s * H, y, ZB + 2 * H + KF), (x + s * (H + KF), y, ZB + 2 * H), N[f"BR{iy}"][f"knee{ix}"]),
                        ("y", (x, y + sy * H, ZB + 2 * H + KF), (x, y + sy * (H + KF), ZB + 2 * H), c[f"knee{iy}"])):
                    k = m.member(pa, pb, "30")
                    ax = np.array(pb) - np.array(pa)
                    join(k["a"], p["kx"], "sup45", ax, f"B10 {tag} support at post {ix}{iy}, post end")
                    join(k["b"], host, "sup45", ax, f"B10 {tag} support at post {ix}{iy}, base end")
    # decision 18 (Jan 1): portal braces and the top-corner knees, worked out first so the posts and beams get nodes there
    braces = list(braces or [])
    pdg = []                                   # (portal, y, post key, pin a, pin b, joint)
    for portal, zl, zr, joint in braces:
        y = YF if portal == "front" else RY[1]
        key = "FP" if portal == "front" else "BP"
        zx = lambda x, zl=zl, zr=zr: zl + (x - UX[0]) / (UX[1] - UX[0]) * (zr - zl)
        qa, qb = np.array([UX[0] + HP, y, zx(UX[0] + HP)]), np.array([UX[1] - HP, y, zx(UX[1] - HP)])
        if joint == "pivot":                   # 14014: the pin 22.5 off the face, on the center line
            d = (qb - qa) / np.linalg.norm(qb - qa)
            pa, pb = qa + d * (22.5 / abs(d[0])), qb - d * (22.5 / abs(d[0]))
        else:
            pa, pb = qa, qb
        pdg.append((portal, y, key, pa, pb, joint))

    def knee_geo(kind):
        """(z of the post-end host, x offset of the beam-end host from the post's face, pin/end offsets) per knee type."""
        if kind == "pivot120":
            return dict(kind="pivot", L=120.0, post_z=Z_BEAM - H - 120.0 + 22.5, beam_dx=120.0 - 22.5)
        L = float(kind[3:])
        kf = (L - 30.0) / math.sqrt(2)         # 30-2565/2570/2575: the center line's ends from the inside corner
        return dict(kind="sup", L=L, kf=kf, post_z=Z_BEAM - H - kf, beam_dx=kf)
    two = lambda k: k if isinstance(k, tuple) else (k, k)          # noqa: E731  a (left, right) pair may differ
    KB, KFR = [knee_geo(k) for k in two(back_knee)], [knee_geo(k) for k in two(front_knee)]

    # gantry posts
    piv = {}
    for ix, (x, s) in enumerate(zip(UX, (1, -1))):
        zt = Z_TOP - 30.0 - DIAG_DROP[ix]
        qa, qb = np.array([x, YF + HP, zt]), np.array([x, RY[1] - HP, Z_RT + 30.0])
        d = (qb - qa) / np.linalg.norm(qb - qa)
        pa, pb = qa + d * (22.5 / abs(d[1])), qb - d * (22.5 / abs(d[1]))        # the pivots' pins
        piv[ix] = (pa, pb)
        stf = {"knee": (x, YF, KFR[ix]["post_z"]), "beam": (x, YF, Z_BEAM), "diag": (x, YF, pa[2]), "tie": (x, YF, z_sr)}
        stb = {"diag": (x, RY[1], pb[2]), "knee": (x, RY[1], KB[ix]["post_z"]), "beam": (x, RY[1], Z_BEAM)}
        for k_, (portal, y_, key, p0, p1, joint) in enumerate(pdg):
            (stf if key == "FP" else stb)[f"pd{k_}"] = (x, y_, (p0 if ix == 0 else p1)[2])
        N[f"FP{ix}"] = fp = m.member((x, YF, ZB + FOOT_T), (x, YF, Z_TOP), "45", stf)
        N[f"BP{ix}"] = bp = m.member((x, RY[1], Z_RT), (x, RY[1], Z_TOP), "45", stb)
        g = m.node(m.X[fp["a"]])                                                  # the foot plate (ground)
        N[f"foot{ix}"] = g
        m.lump(g, 0.9e-3, 0.9e-3 / 12 * np.diag([130.0 ** 2, 150.0 ** 2, 130.0 ** 2 + 150.0 ** 2]))   # the 5/8 in. foot plate
        m.spring(fp["a"], g, JT["foot"]["kt"], JT["foot"]["kr"], frame_of((0, 0, 1)), f"front post {ix} foot (M12 + 2 brackets)")
        join(bp["a"], N["SR1"][f"up{ix}"], "br1", (0, 0, 1), f"back post {ix} base on the support rail (1 bracket)")
        if tie_front:                                                             # option: front post tied to the front support rail
            t = m.node((x, RY[0], z_sr))
            m.rigid(t, fp["tie"])
            m.spring(t, N["SR0"][f"up{ix}"], [2.0e4] * 3, [3.0e6] * 3, np.eye(3), f"front post {ix} tie to the support rail (option)")
    # cross-beams
    for tag, y, post in (("B", RY[1], "BP"), ("F", YF, "FP")):
        st = {"fl": (-81.5, y, Z_BEAM), "far": (154.8, y, Z_BEAM)}
        kg = KB if tag == "B" else KFR
        st |= {"k0": (UX[0] + HP + kg[0]["beam_dx"], y, Z_BEAM), "k1": (UX[1] - HP - kg[1]["beam_dx"], y, Z_BEAM)}
        N[f"CB{tag}"] = cb = m.member((UX[0] + HP, y, Z_BEAM), (UX[1] - HP, y, Z_BEAM), "30", st)
        join(cb["a"], N[f"{post}0"]["beam"], "br2", (1, 0, 0), f"cross-beam {tag} left end (2 brackets)")
        join(cb["b"], N[f"{post}1"]["beam"], "br2", (1, 0, 0), f"cross-beam {tag} right end (2 brackets)")
    if g4b:   # the repo's FEA variant, NOT the drawn default: a lower front portal diagonal and a back one (30-3030)
        for post, y, zl, zr in (("FP", YF, -240.0, 140.0), ("BP", RY[1], 185.0, 255.0)):
            zx = lambda x: zl + (x - UX[0]) / (UX[1] - UX[0]) * (zr - zl)
            pa, pb = (UX[0] + HP, y, zx(UX[0] + HP)), (UX[1] - HP, y, zx(UX[1] - HP))
            ha = m.node((UX[0], y, pa[2])); hb = m.node((UX[1], y, pb[2]))
            # host nodes on the posts: nearest existing post nodes are not at these heights, so add short stubs
            for hn_, ix in ((ha, 0), (hb, 1)):
                ids = [n for n in set(sum([[e[0], e[1]] for e in m.el], [])) if abs(m.X[n][0] - UX[ix]) < 1e-6
                       and abs(m.X[n][1] - y) < 1e-6]
                near = min(ids, key=lambda n: abs(m.X[n][2] - m.X[hn_][2]))
                m.el.append((near, hn_, "45", None))
            dg = m.member(pa, pb, "30")
            join(dg["a"], ha, "br2", np.array(pb) - np.array(pa), f"portal diagonal {post} left end")
            join(dg["b"], hb, "br2", np.array(pb) - np.array(pa), f"portal diagonal {post} right end")
    for k_, (portal, y, key, pa, pb, joint) in enumerate(pdg):     # decision 18's portal braces
        dg = m.member(pa, pb, "30")
        ax = pb - pa
        for end, ix, nm in ((dg["a"], 0, "left"), (dg["b"], 1, "right")):
            host = N[f"{key}{ix}"][f"pd{k_}"]
            if joint == "pivot":
                f = m.node(m.X[end])
                m.rigid(f, host)
                m.spring(end, f, JT["pivot"]["kt"], JT["pivot"]["kr"], frame_of((0, 1, 0), ax),
                         f"portal brace {portal} {k_} {nm} pivot")
            else:
                join(end, host, joint, ax, f"portal brace {portal} {k_} {nm} end ({joint})")
    # side diagonals on 14014 pivots (pin axis along x)
    if not no_diag:
        for ix in (0, 1):
            pa, pb = piv[ix]
            dg = m.member(pa, pb, "30")
            fr = frame_of((1, 0, 0), pb - pa)
            for end, host, nm in ((dg["a"], N[f"FP{ix}"]["diag"], "front post"), (dg["b"], N[f"BP{ix}"]["diag"], "back post")):
                f = m.node(m.X[end])
                m.rigid(f, host)
                m.spring(end, f, JT["pivot"]["kt"], JT["pivot"]["kr"], fr, f"side diagonal {ix} pivot on the {nm}")
    # back knee braces on pivots (pin axis along y), front knee supports (30-2565, screwed)
    for ix, (x, s) in enumerate(zip(UX, (1, -1))):
        x0 = x + s * HP
        for tag, y, key, cb, kg in (("back", RY[1], "BP", "CBB", KB[ix]), ("front", YF, "FP", "CBF", KFR[ix])):
            if kg["kind"] == "pivot":
                L = kg["L"]
                pa = np.array([x0 + s * 22.5, y, Z_BEAM - H - L + 22.5])
                pb = np.array([x0 + s * (L - 22.5), y, Z_BEAM - H - 22.5])
                kb_ = m.member(pa, pb, "30", hmax=60)
                fr = frame_of((0, 1, 0), pb - pa)
                for end, host, nm in ((kb_["a"], N[f"{key}{ix}"]["knee"], "post"), (kb_["b"], N[cb][f"k{ix}"], "beam")):
                    f = m.node(m.X[end])
                    m.rigid(f, host)
                    m.spring(end, f, JT["pivot"]["kt"], JT["pivot"]["kr"], fr, f"{tag} knee brace {ix} pivot on the {nm}")
            else:
                kf = kg["kf"]
                pa = np.array([x0, y, Z_BEAM - H - kf])
                pb = np.array([x0 + s * kf, y, Z_BEAM - H])
                kf_ = m.member(pa, pb, "30", hmax=70)
                join(kf_["a"], N[f"{key}{ix}"]["knee"], "sup45", pb - pa, f"{tag} knee support {ix} ({kg['L']:g}), post end")
                join(kf_["b"], N[cb][f"k{ix}"], "sup45", pb - pa, f"{tag} knee support {ix} ({kg['L']:g}), beam end")
    # MK-09: the L (flange plate + top flange) and the far plate, between the beams' inner faces; the head on both
    att = {}
    for tag, x, z, sec, kind in (("fl", -81.5, 436.6, "L", "plate"), ("far", 154.8, 416.3, "F", "angle")):
        pl = m.member((x, YF + H, z), (x, RY[1] - H, z), sec, {"h0": (x, -95.0, z), "h1": (x, 15.0, z)}, up=(0, 0, 1))
        join(pl["a"], N["CBF"][tag], kind, (0, 1, 0), f"MK-09 {tag} plate on the front beam")
        join(pl["b"], N["CBB"][tag], kind, (0, 1, 0), f"MK-09 {tag} plate on the back beam")
        att[tag] = pl
    # the head as one rigid body: hurrySCAN 25 5.8 kg (SCANLAB data sheet, as cited in the repo's FIDELITY.md),
    # LINOS 4401-288 lens 1.34 kg (its data sheet, same source), and what else hangs on it (model volumes x density,
    # checked here against ft1_parts.json: input stack 1.82, collimator + MK-22b 0.64, collar + switch 0.53, MON4 0.24)
    pts = [(5.8, (46.3, -39.9, 441.3), (206.9, 140.0, 180.0)), (1.34, (0.0, -30.0, 337.0), (104.0, 104.0, 48.6))]
    if mk09_extra:
        pts += [(1.82, (-150.0, -60.0, 385.0), (120.0, 85.0, 80.0)), (0.64, (-180.0, -60.0, 480.0), (60.0, 60.0, 110.0)),
                (0.53, (0.0, -30.0, 306.0), (130.0, 130.0, 43.0)), (0.24, (-200.0, -60.0, 370.0), (50.0, 50.0, 50.0))]
    mh = sum(p[0] for p in pts) * 1e-3
    cg = sum(p[0] * np.array(p[1]) for p in pts) / sum(p[0] for p in pts)
    I = np.zeros((3, 3))
    for kg, c, (a, b, c3) in pts:
        mt = kg * 1e-3
        r = np.array(c) - cg
        I += mt * (np.dot(r, r) * np.eye(3) - np.outer(r, r)) + mt / 12 * np.diag([b * b + c3 * c3, a * a + c3 * c3, a * a + b * b])
    hn = m.node(cg)
    m.lump(hn, mh, I)
    m.lump(hn, 0.3e-3)                                   # gussets, angle brackets, screws (est.)
    for tag in ("fl", "far"):
        for k in ("h0", "h1"):
            m.rigid(att[tag][k], hn)
    N["head"] = hn
    # the box and what is in it: a rigid body on four M6 (translation only) at x = xc +- 184.15 on both support rails
    if box:
        mb = box_kg * 1e-3
        if box_bolts:
            bc = np.array([XC, YC, Z_RT + box_dz + 85.0])
            bn = m.node(bc)
            m.lump(bn, mb, mb / 12 * np.diag([304.8 ** 2 + 203.2 ** 2, 406.4 ** 2 + 203.2 ** 2, 406.4 ** 2 + 304.8 ** 2]))
            N["box"] = bn
            for iy, y in enumerate(RY):
                for k in (0, 1):
                    host = N[f"SR{iy}"][f"box{k}"]
                    p = m.X[host] + np.array([0, 0, H + box_dz])
                    a, b = m.node(p), m.node(p)
                    m.rigid(a, bn)
                    m.rigid(b, host)
                    m.spring(a, b, JT["box"]["kt"], JT["box"]["kr"], np.eye(3), f"box hold-down M6 {iy}{k}")
        else:                                            # the box not tying the rails: its mass shared out on them
            for iy in (0, 1):
                for k in (0, 1):
                    m.lump(N[f"SR{iy}"][f"box{k}"], mb / 4)
            N["bedref"] = [N[f"SR{iy}"][f"box{k}"] for iy in (0, 1) for k in (0, 1)]
    # boundary
    gnodes = [N[f"foot{ix}"] for ix in (0, 1)]
    if base == "bolts":
        gnodes += [N[f"BR{iy}"][f"bolt{k}"] for iy in (0, 1) for k in (0, 1, 2)]
    else:                                                # every base-rail and cross-member node held
        held = set()
        for key in ("BR0", "BR1", "CM0", "CM1"):
            held |= set(N[key].values())
        for i0, i1, sec, up in m.el:
            if abs(m.X[i0][2] - z_br) < 1e-6 and abs(m.X[i1][2] - z_br) < 1e-6:
                held |= {i0, i1}
        gnodes += sorted(h for h in held if h not in m.slave)
    if fix_back:
        gnodes += [N[f"BP{ix}"]["a"] for ix in (0, 1)]
    if ground is None:
        for g in gnodes:
            for d in range(6):
                m.fix.add((g, d))
    else:
        for g in gnodes:
            f = m.node(m.X[g])
            for d in range(6):
                m.fix.add((f, d))
            m.spring(g, f, [ground["kxy"], ground["kxy"], ground["kz"]], [ground["kr"]] * 3, np.eye(3), "ground")
    return m, N


def solve(m, N, SEC, nmodes=8):
    K, M, T = m.assemble(SEC)
    Kr, Mr = T.T @ K @ T, T.T @ M @ T
    w2, V = sla.eigh(Kr, Mr, subset_by_index=[0, nmodes - 1])
    f = np.sqrt(np.abs(w2)) / (2 * np.pi)
    U = T @ V
    return f, U, (K, M, T, Kr, Mr)


def body_at(u, m, n, p):
    """Displacement of the point p carried rigidly by node n."""
    d = u[6 * n:6 * n + 6]
    return d[:3] + np.cross(d[3:], p - m.X[n])


def describe(m, N, f, U):
    rows = []
    for k in range(len(f)):
        u = U[:, k]
        h = u[6 * N["head"]:6 * N["head"] + 6]
        spot = body_at(u, m, N["head"], FOCUS)
        if "box" in N:
            bed = body_at(u, m, N["box"], FOCUS)
        else:                                 # no rigid box: the mean of the four hold-down points
            bed = np.mean([u[6 * b:6 * b + 3] for b in N["bedref"]], axis=0)
        rel = spot - bed
        sc = max(np.linalg.norm(spot[:2]), np.linalg.norm(bed[:2]), 1e-30)
        rows.append(dict(f=float(f[k]), head_u=h[:3].tolist(), head_rot=h[3:].tolist(), spot=spot.tolist(), bed=bed.tolist(),
                         share=float(np.linalg.norm(rel[:2]) / sc)))
    return rows


def words(r):
    hu, hr = np.array(r["head_u"]), np.array(r["head_rot"])
    s = np.array(r["spot"])
    ax = "xyz"
    lead = ax[int(np.argmax(np.abs(hu)))]
    rl = ax[int(np.argmax(np.abs(hr)))]
    n = np.linalg.norm(hu) + 1e-30
    return (f"head moves mostly in {lead} (x {hu[0] / n:+.2f}, y {hu[1] / n:+.2f}, z {hu[2] / n:+.2f}); rotation mostly about {rl} "
            f"({np.abs(hr).max() / n * 1e3:.2f} mrad per mm of head travel); spot/head travel {np.linalg.norm(s[:2]) / n:.2f}; "
            f"spot-against-bed share {r['share']:.2f}")


def static(m, N, st, load):
    """load: ('g', direction vector) for 1 g on every mass, or ('F', node, force vector)."""
    K, M, T, Kr, Mr = st
    n = K.shape[0]
    if load[0] == "g":
        a = np.zeros(n)
        for i in range(n // 6):
            a[6 * i:6 * i + 3] = np.array(load[1]) * 9810.0
        F = M @ a
    else:
        F = np.zeros(n)
        F[6 * load[1]:6 * load[1] + 3] = load[2]
    q = np.linalg.solve(Kr, T.T @ F)
    return T @ q


if __name__ == "__main__":
    out = {}
    SEC = sections()
    print("mass check: 30-3030 %.3f kg/m, 45-4545 %.3f kg/m" % (SEC["30"]["m"] * 1e6, SEC["45"]["m"] * 1e6))
    for case in ("rigid", "spring", "pinned"):
        m, N = build(case)
        f, U, st = solve(m, N, SEC, 8)
        rows = describe(m, N, f, U)
        out[case] = rows
        print(f"\n== joints {case}: " + ", ".join(f"{x:.1f}" for x in f) + " Hz")
        for r in rows[:6]:
            print(f"  {r['f']:6.1f} Hz  {words(r)}")
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "results_modes.json", "w"), indent=1)
