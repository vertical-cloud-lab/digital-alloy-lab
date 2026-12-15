"""Modal, static and vibration-response model of the moving gantry (issue 441).

A 3D frame model of the portal: two Z columns on X carriages, the bridge beam on top, and N galvo heads
hanging below the bridge on their own carriages. Euler-Bernoulli beam elements with consistent mass;
heads are rigid offset masses with rotary inertia. The script sweeps span, Z height, material and head
count, and reports:
  - the first modes and the spot motion each one causes (head translation plus rotation x focal length);
  - static sag of the bridge under the heads, and the spot error from the leveler's drag;
  - the relative head-to-bed motion at the spot for floor vibration at a given level;
  - thermal growth and bow of the bridge for a 1 K change and a 1 K top-to-bottom gradient.

    python desktop-lpbf/large-format/gantry_modal.py
Writes out/motion/gantry_modal.json and gantry_modal.md. Geometry and stiffness values are estimates
for a concept (stated in CASE below); material constants are handbook values.
"""

import json
import math
from pathlib import Path

import numpy as np
from scipy.linalg import eigh

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "motion"

MATS = {  # E (Pa), density (kg/m^3), CTE (1/K), shear modulus (Pa)
    "steel": dict(E=200e9, rho=7850, cte=11.7e-6, G=79e9),
    "aluminum": dict(E=69e9, rho=2700, cte=23.1e-6, G=26e9),
    # CFRP box beam with axial plies plus +-45 plies in the webs: E ~100 GPa along the beam, G ~20 GPa (estimate)
    "cfrp": dict(E=100e9, rho=1600, cte=0.5e-6, G=20e9),
}


def box(b, h, t):
    """Thin-walled rectangular box: area, Iy (bending about y, vertical stiffness), Iz, J, and the shear
    areas for vertical (webs, 2 h t) and horizontal (flanges, 2 b t) bending (Timoshenko)."""
    A = b * h - (b - 2 * t) * (h - 2 * t)
    Iy = (b * h**3 - (b - 2 * t) * (h - 2 * t) ** 3) / 12  # about horizontal axis (vertical bending)
    Iz = (h * b**3 - (h - 2 * t) * (b - 2 * t) ** 3) / 12
    J = 2 * t * (b - t) ** 2 * (h - t) ** 2 / ((b - t) + (h - t))  # Bredt
    return A, Iy, Iz, J, 2 * (h - t) * t, 2 * (b - t) * t


def beam_kmat(E, G, A, Iy, Iz, J, L, Asz=None, Asy=None):
    """3D Timoshenko beam (shear-deformable when shear areas are given)."""
    k = np.zeros((12, 12))
    EA, GJ = E * A / L, G * J / L
    k[0, 0] = k[6, 6] = EA
    k[0, 6] = k[6, 0] = -EA
    k[3, 3] = k[9, 9] = GJ
    k[3, 9] = k[9, 3] = -GJ
    for (iv, ir, I, s, As) in ((1, 5, Iz, 1, Asy), (2, 4, Iy, -1, Asz)):  # v-thz plane and w-thy plane
        ph = 12 * E * I / (G * As * L**2) if As else 0.0
        a = 12 * E * I / (L**3 * (1 + ph))
        b = 6 * E * I / (L**2 * (1 + ph))
        c = (4 + ph) * E * I / (L * (1 + ph))
        d = (2 - ph) * E * I / (L * (1 + ph))
        jv, jr = iv + 6, ir + 6
        k[iv, iv] = k[jv, jv] = a
        k[iv, jv] = k[jv, iv] = -a
        k[iv, ir] = k[ir, iv] = s * b
        k[iv, jr] = k[jr, iv] = s * b
        k[jv, ir] = k[ir, jv] = -s * b
        k[jv, jr] = k[jr, jv] = -s * b
        k[ir, ir] = k[jr, jr] = c
        k[ir, jr] = k[jr, ir] = d
    return k


def beam_mmat(rho, A, L, J_polar):
    m = np.zeros((12, 12))
    mL = rho * A * L
    m[0, 0] = m[6, 6] = mL / 3
    m[0, 6] = m[6, 0] = mL / 6
    m[3, 3] = m[9, 9] = rho * J_polar * L / 3
    m[3, 9] = m[9, 3] = rho * J_polar * L / 6
    for (iv, ir, s) in ((1, 5, 1), (2, 4, -1)):
        jv, jr = iv + 6, ir + 6
        f = mL / 420
        m[iv, iv] = m[jv, jv] = 156 * f
        m[iv, jv] = m[jv, iv] = 54 * f
        m[ir, ir] = m[jr, jr] = 4 * L**2 * f
        m[ir, jr] = m[jr, ir] = -3 * L**2 * f
        m[iv, ir] = m[ir, iv] = s * 22 * L * f
        m[jv, jr] = m[jr, jv] = -s * 22 * L * f
        m[iv, jr] = m[jr, iv] = -s * 13 * L * f
        m[jv, ir] = m[ir, jv] = s * 13 * L * f
    return m


def rot_matrix(p1, p2):
    ex = (p2 - p1) / np.linalg.norm(p2 - p1)
    ref = np.array([0, 0, 1.0]) if abs(ex[2]) < 0.9 else np.array([1.0, 0, 0])
    ey = np.cross(ref, ex)
    ey /= np.linalg.norm(ey)
    ez = np.cross(ex, ey)
    R3 = np.vstack([ex, ey, ez])
    T = np.zeros((12, 12))
    for i in range(4):
        T[3 * i:3 * i + 3, 3 * i:3 * i + 3] = R3
    return T, R3


class Frame:
    def __init__(self):
        self.nodes, self.elems, self.masses, self.springs = [], [], [], []

    def node(self, p):
        self.nodes.append(np.array(p, float))
        return len(self.nodes) - 1

    def beam(self, i, j, mat, sec, n_sub=4):
        p1, p2 = self.nodes[i], self.nodes[j]
        ids = [i] + [self.node(p1 + (p2 - p1) * k / n_sub) for k in range(1, n_sub)] + [j]
        for a, b in zip(ids[:-1], ids[1:]):
            self.elems.append((a, b, mat, sec))
        return ids

    def assemble(self):
        n = len(self.nodes) * 6
        K, M = np.zeros((n, n)), np.zeros((n, n))
        for a, b, mat, sec in self.elems:
            p1, p2 = self.nodes[a], self.nodes[b]
            L = np.linalg.norm(p2 - p1)
            A, Iy, Iz, J = sec[:4]
            Asz, Asy = (sec[4], sec[5]) if len(sec) > 4 else (None, None)
            mp = MATS[mat]
            T, _ = rot_matrix(p1, p2)
            if p2[2] - p1[2] > 0.9 * L:  # vertical member: local y/z map so Iy/Iz keep their meaning
                pass
            k = T.T @ beam_kmat(mp["E"], mp["G"], A, Iy, Iz, J, L, Asz, Asy) @ T
            m = T.T @ beam_mmat(mp["rho"], A, L, Iy + Iz) @ T
            dofs = np.r_[a * 6:a * 6 + 6, b * 6:b * 6 + 6]
            K[np.ix_(dofs, dofs)] += k
            M[np.ix_(dofs, dofs)] += m
        for node, mass, inertia in self.masses:
            d = node * 6
            M[d:d + 3, d:d + 3] += np.eye(3) * mass
            M[d + 3:d + 6, d + 3:d + 6] += np.diag(inertia)
        for node, dof, k in self.springs:
            K[node * 6 + dof, node * 6 + dof] += k
        return K, M


RIGID = (1.0, 1e-2, 1e-2, 1e-2, None, None)  # very stiff link section for rigid offsets (steel, 1 m^2-class)


def build_portal(span, z_bridge, mat, n_heads, head_mass=30.0, head_I=(0.6, 0.6, 0.3), head_drop=0.35,
                 bridge=(0.25, 0.35, 0.010), column=(0.25, 0.25, 0.012), carriage_link=(0.12, 0.12, 0.010),
                 k_servo=1.0e8, k_rot=5.0e6, focal=0.50):
    """Portal: columns at y = +-span/2 from z = 0 (X carriages) to z_bridge; bridge along y; heads hang
    head_drop below the bridge's centroid on a carriage link. Units m, kg, N."""
    f = Frame()
    secB, secC, secL = box(*bridge), box(*column), box(*carriage_link)
    b0 = f.node([0, -span / 2, 0])
    b1 = f.node([0, span / 2, 0])
    t0 = f.node([0, -span / 2, z_bridge])
    t1 = f.node([0, span / 2, z_bridge])
    f.beam(b0, t0, "steel", secC, n_sub=6)
    f.beam(b1, t1, "steel", secC, n_sub=6)
    nb = max(8, 2 * n_heads + 2)
    ids = f.beam(t0, t1, mat, secB, n_sub=nb)
    heads = []
    pitch = span / n_heads
    for h in range(n_heads):
        y = -span / 2 + pitch * (h + 0.5)
        attach = min(ids, key=lambda i: abs(f.nodes[i][1] - y))
        hn = f.node([0, f.nodes[attach][1], z_bridge - head_drop])
        f.beam(attach, hn, "steel", secL, n_sub=2)
        f.masses.append((hn, head_mass, head_I))
        heads.append(hn)
    # supports: base nodes fixed except x (servo spring) and rotation about y (carriage pitch spring)
    fixed = []
    for b in (b0, b1):
        fixed += [b * 6 + 1, b * 6 + 2, b * 6 + 3, b * 6 + 5]
        f.springs.append((b, 0, k_servo))
        f.springs.append((b, 4, k_rot))
    return f, heads, fixed, dict(span=span, z=z_bridge, focal=focal)


def solve(f, fixed, nmodes=8):
    K, M = f.assemble()
    free = np.setdiff1d(np.arange(K.shape[0]), fixed)
    w2, phi = eigh(K[np.ix_(free, free)], M[np.ix_(free, free)], subset_by_index=[0, nmodes - 1])
    full = np.zeros((K.shape[0], nmodes))
    full[free] = phi
    return np.sqrt(np.maximum(w2, 0)) / (2 * math.pi), full, K, M, free


def spot_vector(phi_col, node, focal):
    """Spot displacement (x, y) for a head node's mode shape: translation + rotation x (focal + 0)."""
    u = phi_col[node * 6:node * 6 + 6]
    # beam leaves the head downward (-z) for `focal`; spot = u + theta x r, r = (0, 0, -focal)
    r = np.array([0, 0, -focal])
    d = u[:3] + np.cross(u[3:], r)
    return d[:2]


def floor_response(freqs, phi, M, free, heads, focal, v_band=100e-6, zeta=0.02, fmin=4, fmax=100, direction=0):
    """RMS relative head-to-ground spot motion for broadband floor vibration: a velocity spectrum with
    the same rms v_band (m/s) in every 1/3-octave band from fmin to fmax (the form of the VC and ISO
    criteria), along x (direction 0) or y (1). Modal superposition with participation factors, integrated
    over a fine frequency grid (PSD = v_band^2 / band width)."""
    n = M.shape[0]
    r = np.zeros(n)
    r[direction::6] = 1.0
    Mf = M[np.ix_(free, free)]
    fgrid = np.geomspace(fmin, fmax, 4000)
    w = 2 * math.pi * fgrid
    S_a = (v_band**2 / (0.2316 * fgrid)) * w**2  # (m/s^2)^2 per Hz
    worst, per_head = 0.0, []
    gam, wk = [], []
    for k, fk in enumerate(freqs):
        p = phi[free, k]
        gam.append((p @ (Mf @ r[free])) / (p @ (Mf @ p)))
        wk.append(2 * math.pi * fk)
    for hn in heads:
        resp = np.zeros((len(fgrid), 2), dtype=complex)
        for k in range(len(freqs)):
            H = 1.0 / (wk[k] ** 2 - w**2 + 2j * zeta * wk[k] * w)
            resp += (gam[k] * H)[:, None] * spot_vector(phi[:, k], hn, focal)[None, :]
        psd = np.sum(np.abs(resp) ** 2, axis=1) * S_a
        val = math.sqrt(float(np.trapezoid(psd, fgrid)))
        per_head.append(val)
        worst = max(worst, val)
    return worst, per_head


def static_case(f, fixed, heads, focal, load_dof, load_per_head):
    K, M = f.assemble()
    free = np.setdiff1d(np.arange(K.shape[0]), fixed)
    F = np.zeros(K.shape[0])
    for hn in heads:
        F[hn * 6 + load_dof] += load_per_head
    u = np.zeros(K.shape[0])
    u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    spots = [spot_vector(u, hn, focal) for hn in heads]
    zs = [u[hn * 6 + 2] for hn in heads]
    return u, spots, zs


def gravity_sag(f, fixed, heads, mat):
    """Static sag of the head nodes under the self-weight of everything (lumped per node)."""
    K, M = f.assemble()
    free = np.setdiff1d(np.arange(K.shape[0]), fixed)
    g = np.zeros(K.shape[0])
    g[2::6] = -9.81
    F = M @ g
    u = np.zeros(K.shape[0])
    u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    return [u[hn * 6 + 2] for hn in heads]


def sag_change(span, z, mat, nh, focal=0.5):
    """Change of the bridge's static deflection (z) and the heads' tilt (spot shift) between heads spread
    evenly and heads bunched into one third of the bridge. This part of the sag is not repeatable when
    heads move, so it reaches the layer (if the leveler hangs on this bridge) and the spot."""
    out = {}
    for layout in ("even", "bunched"):
        f, heads, fixed, meta = build_portal(span, z, mat, nh)
        if layout == "bunched":  # move the head masses to the nodes of the left third
            bridge_nodes = sorted([i for i, p in enumerate(f.nodes) if abs(p[2] - z) < 1e-9], key=lambda i: f.nodes[i][1])
            third = [i for i in bridge_nodes if f.nodes[i][1] < -span / 6]
            f.masses = [(hn, m, I) for (hn, m, I) in f.masses]
            # re-hang the masses: shift each head's mass node position is fixed in the mesh, so lump them on
            # the left-third bridge nodes instead (same total mass)
            tot = sum(m for _, m, _ in f.masses)
            f.masses = [(i, tot / len(third), (0.0, 0.0, 0.0)) for i in third]
        K, M = f.assemble()
        free = np.setdiff1d(np.arange(K.shape[0]), fixed)
        g = np.zeros(K.shape[0])
        g[2::6] = -9.81
        F = M @ g
        u = np.zeros(K.shape[0])
        u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
        bridge_nodes = sorted([i for i, p in enumerate(f.nodes) if abs(p[2] - z) < 1e-9], key=lambda i: f.nodes[i][1])
        out[layout] = (np.array([f.nodes[i][1] for i in bridge_nodes]), np.array([u[i * 6 + 2] for i in bridge_nodes]),
                       np.array([u[i * 6 + 3] for i in bridge_nodes]))
    y, ze, rxe = out["even"]
    _, zb, rxb = out["bunched"]
    dz = zb - ze
    # tilt about x (rotation of the bridge section) moves the spot in y by theta * focal; bending slope
    # about x tilts heads in the y-z plane
    slope_e = np.gradient(ze, y)
    slope_b = np.gradient(zb, y)
    return {"dz_um_max": float(np.max(np.abs(dz)) * 1e6),
            "dz_um_range": float((dz.max() - dz.min()) * 1e6),
            "spot_um_max": float(np.max(np.abs(slope_b - slope_e)) * focal * 1e6)}


def thermal(span, bridge, mat, dT=1.0, grad=1.0):
    b, h, t = bridge
    cte = MATS[mat]["cte"]
    growth = cte * dT * span
    bow = cte * grad * span**2 / (8 * h)  # simply supported, linear gradient through depth
    slope = cte * grad * span / (2 * h)
    return growth, bow, slope


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    cases = []
    for span in (1.5, 2.0, 3.0):
        for z in (0.3, 0.6, 1.4):
            for mat in ("steel", "aluminum", "cfrp"):
                for nh in (4, 8):
                    cases.append((span, z, mat, nh))
    for span, z, mat, nh in cases:
        f, heads, fixed, meta = build_portal(span, z, mat, nh)
        freqs, phi, K, M, free = solve(f, fixed, nmodes=8)
        modes = []
        for k in range(len(freqs)):
            sv = np.array([spot_vector(phi[:, k], hn, meta["focal"]) for hn in heads])
            u = phi[:, k]
            # dominant motion label
            tx = np.abs(u[0::6]).max()
            ty = np.abs(u[1::6]).max()
            tz = np.abs(u[2::6]).max()
            lab = ["x (along the rails)", "y (along the bridge)", "z (vertical)"][int(np.argmax([tx, ty, tz]))]
            modes.append({"f_hz": round(float(freqs[k]), 2), "dominant": lab})
        resp_x, _ = floor_response(freqs, phi, M, free, heads, meta["focal"], direction=0)
        resp_y, _ = floor_response(freqs, phi, M, free, heads, meta["focal"], direction=1)
        resp_x5, _ = floor_response(freqs, phi, M, free, heads, meta["focal"], zeta=0.05, direction=0)
        sag = gravity_sag(f, fixed, heads, mat)
        # leveler drag: 5 N per meter of bridge as a steady x force shared by the heads. The repo's spreading DEM
        # gives 0.01-0.05 N/m, up to ~1 N/m when particles jam (../powder-spreading.md); 5 N/m is a margin.
        drag = 5.0 * span / nh
        _, spots_drag, _ = static_case(f, fixed, heads, meta["focal"], 0, drag)
        growth, bow, slope = thermal(span, (0.25, 0.35, 0.010), mat)
        sc = sag_change(span, z, mat, nh)
        moving_mass = sum(m for _, m, _ in f.masses) + sum(
            MATS[e[2]]["rho"] * e[3][0] * np.linalg.norm(f.nodes[e[1]] - f.nodes[e[0]]) for e in f.elems)
        results.append({
            "span_m": span, "z_bridge_m": z, "bridge_material": mat, "heads": nh,
            "moving_mass_kg": round(float(moving_mass), 1),
            "modes": modes[:5],
            "f1_hz": modes[0]["f_hz"],
            "floor_100um_s_spot_rms_um_x": round(resp_x * 1e6, 2),
            "floor_100um_s_spot_rms_um_y": round(resp_y * 1e6, 2),
            "floor_100um_s_spot_rms_um_x_zeta5": round(resp_x5 * 1e6, 2),
            "sag_mid_vs_end_um": round((min(sag) - max(sag)) * 1e6, 1),
            "sag_max_um": round(min(sag) * 1e6, 1),
            "drag_spot_um": round(max(abs(s[0]) for s in spots_drag) * 1e6, 2),
            "sag_change_dz_um": round(sc["dz_um_range"], 1),
            "sag_change_spot_um": round(sc["spot_um_max"], 1),
            "thermal_growth_um_per_K": round(growth * 1e6, 1),
            "thermal_bow_um_per_K_gradient": round(bow * 1e6, 1),
            "thermal_slope_urad_per_K": round(slope * 1e6, 1),
            "thermal_slope_spot_um_per_K": round(slope * 0.5 * 1e6, 1),
        })
        print(f"span {span} z {z} {mat:8s} heads {nh}: f1 {modes[0]['f_hz']:6.1f} Hz ({modes[0]['dominant']}), "
              f"floor x {resp_x*1e6:6.2f} um rms, sag {min(sag)*1e6:7.1f} um, drag {results[-1]['drag_spot_um']} um")
    json.dump(results, open(OUT / "gantry_modal.json", "w"), indent=1)
    # markdown table
    lines = ["| span (m) | bridge z (m) | bridge | heads | moving mass (kg) | f1 (Hz), motion | f2 (Hz) | f3 (Hz) | "
             "floor 100 um/s: spot rms x / y (um), zeta 2 % | x at zeta 5 % (um) | sag (um) | sag change, heads moved: z / spot (um) | drag (um) |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        m = r["modes"]
        lines.append(f"| {r['span_m']} | {r['z_bridge_m']} | {r['bridge_material']} | {r['heads']} | {r['moving_mass_kg']:.0f} | "
                     f"{m[0]['f_hz']:.1f}, {m[0]['dominant']} | {m[1]['f_hz']:.1f} | {m[2]['f_hz']:.1f} | "
                     f"{r['floor_100um_s_spot_rms_um_x']:.1f} / {r['floor_100um_s_spot_rms_um_y']:.1f} | "
                     f"{r['floor_100um_s_spot_rms_um_x_zeta5']:.1f} | {r['sag_max_um']:.0f} | "
                     f"{r['sag_change_dz_um']:.0f} / {r['sag_change_spot_um']:.0f} | {r['drag_spot_um']:.1f} |")
    th = ["", "| bridge material | growth over 2 m per K (um) | bow over 2 m per K top-bottom (um) | head tilt (urad/K) | spot shift at f = 0.5 m (um/K) |",
          "|---|---|---|---|---|"]
    for mat in MATS:
        g, b, s = thermal(2.0, (0.25, 0.35, 0.010), mat)
        th.append(f"| {mat} | {g*1e6:.1f} | {b*1e6:.1f} | {s*1e6:.1f} | {s*0.5*1e6:.1f} |")
    (OUT / "gantry_modal.md").write_text("\n".join(lines + th) + "\n")
    print("wrote", OUT / "gantry_modal.md")


if __name__ == "__main__":
    main()
