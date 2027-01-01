"""Route A: hand-level heat-loss, skin and O-ring estimates, independent of the 2D model in thermal2d.py.

- radial loss: 1D conduction through the insulation with k at the layer's mean temperature (the v0.2 method), skin
  balanced against natural convection + radiation
- end plugs: 1D slab, k at mean temperature, hot face at the hot-zone temperature
- tube ends: 1D fin along the tube wall from the heated-zone end (held at the hot-zone temperature), insulated
  inside the end plug, convection + radiation outside, lumped flange at the tip; the bore gets only the DIRECT
  radiation from the hot zone's opening (no wall-to-wall exchange), which is the main simplification vs route B
"""
import numpy as np
from thermal2d import (SIGMA, K0, F_dd, h_nat_hcyl, h_nat_vplate, h_rad, quad_through, lin_interp, air_props)


def _kfun(p):
    return quad_through(sorted((float(k), float(v)) for k, v in p['insulation']['k_W_per_mK'].items()))


def geometry(p, a):
    mm = 1e-3
    g = dict(r_ti=p['tube']['id_mm'] / 2 * mm, r_to=p['tube']['od_mm'] / 2 * mm,
             r_fo=p['heated_zone']['former_od_mm'] / 2 * mm,
             L=p['heated_zone']['length_mm'] * mm,
             t_plug=p['insulation']['end_plug_thickness_mm'] * mm,
             d_fl=p['end_flanges']['distance_from_heated_zone_mm'] * mm)
    g['r_out'] = g['r_fo'] + p['insulation']['radial_thickness_mm'] * mm
    return g


def radial_loss(p, a, T_hot, Ta, shell='auto'):
    """Radial loss over the heated length [W] and the shell temperature [C]."""
    g = geometry(p, a)
    k = _kfun(p)
    eps = p['shell'].get('emissivity', 0.9)
    double = 'double' in p['shell']['construction'].lower() if shell == 'auto' else shell == 'double'
    r1, r2, L = g['r_fo'], g['r_out'], g['L']
    Ts = Ta + 50
    for _ in range(200):
        km = k(0.5 * (T_hot + Ts))
        Q = 2 * np.pi * L * km * (T_hot - Ts) / np.log(r2 / r1)
        if double:
            # inner shell cooled by the ventilated gap: radiation to the outer wall + gap air (assumptions.yaml)
            dw = dict(a['double_wall'])
            if 'gap_face_emissivity' in p['shell']:
                dw['inner_shell_outer_emissivity'] = dw['outer_wall_inner_emissivity'] = p['shell']['gap_face_emissivity']
            if 'gap_mm' in p['shell']:
                dw['gap_mm'] = p['shell']['gap_mm']
            r_o = r2 + dw['gap_mm'] * 1e-3
            e_eff = 1 / (1 / dw['inner_shell_outer_emissivity'] + (r2 / r_o) * (1 / dw['outer_wall_inner_emissivity'] - 1))
            To = Ta + 0.3 * (Ts - Ta)
            Tair = Ta + 10
            for _ in range(100):
                q_rad = e_eff * SIGMA * ((Ts + K0) ** 4 - (To + K0) ** 4)
                h_o = h_nat_hcyl(To, Ta, 2 * r_o) + h_rad(To, Ta, eps)
                To = 0.5 * To + 0.5 * (q_rad * r2 / r_o + dw['h_gap_W_per_m2K'] * Tair + h_o * Ta) / (dw['h_gap_W_per_m2K'] + h_o)
                mcp = dw['fan_flow_L_per_s'] * 1e-3 * 1.16 * 1007
                Qair = dw['h_gap_W_per_m2K'] * ((Ts - Tair) * 2 * np.pi * r2 + (To - Tair) * 2 * np.pi * r_o) * L * 1.5
                Tair = 0.5 * Tair + 0.5 * (Ta + 0.5 * Qair / mcp)
            h = (e_eff * SIGMA * ((Ts + K0) ** 4 - (To + K0) ** 4) + dw['h_gap_W_per_m2K'] * (Ts - Tair)) / max(Ts - Ta, 1e-3)
            touch = float(To)
        else:
            h = h_nat_hcyl(Ts, Ta, 2 * r2) + h_rad(Ts, Ta, eps)
            touch = None
        Ts_new = Ta + Q / (h * 2 * np.pi * r2 * L)
        Ts = 0.7 * Ts + 0.3 * Ts_new
    return dict(Q_W=float(Q), T_shell_C=float(Ts), T_touch_C=float(touch if touch is not None else Ts))


def end_plug_loss(p, a, T_hot, Ta):
    g = geometry(p, a)
    k = _kfun(p)
    eps = p['shell'].get('emissivity', 0.9)
    # parallel-path 1D: the plug's inner face is at T_hot over the heater annulus (tube OD to former OD) and follows the
    # radial insulation's log profile (T_hot at the former OD to the shell temperature) outside it; each ring conducts
    # axially through the plug to the end plate on its own (no lateral spreading)
    T_shell = radial_loss(p, a, T_hot, Ta)['T_shell_C']
    edges = np.concatenate([np.linspace(g['r_to'], g['r_fo'], 6), np.linspace(g['r_fo'], g['r_out'], 21)[1:]])
    rm = 0.5 * (edges[:-1] + edges[1:])
    A = np.pi * (edges[1:] ** 2 - edges[:-1] ** 2)
    Tin = np.where(rm <= g['r_fo'], T_hot,
                   T_hot - (T_hot - T_shell) * np.log(rm / g['r_fo']) / np.log(g['r_out'] / g['r_fo']))
    Ts = Ta + 0.3 * (Tin - Ta)
    for _ in range(300):
        Q = k(0.5 * (Tin + Ts)) * A * (Tin - Ts) / g['t_plug']
        h = h_nat_vplate(Ts, Ta, 2 * g['r_out']) + h_rad(Ts, Ta, eps)
        Ts = 0.7 * Ts + 0.3 * (Ta + Q / (h * A))
    return dict(Q_W=float(Q.sum()), T_face_C=float((Ts * A).sum() / A.sum()), T_face_max_C=float(Ts.max()))


def tube_end(p, a, T_hot, Ta, n=400, overrides=None):
    """1D fin along one tube end. Returns loss into the tube end [W] (conduction + direct bore radiation), O-ring and
    flange temperatures, and the axial profile."""
    ov = overrides or {}
    g = geometry(p, a)
    fl = a['flange']
    mm = 1e-3
    r_i, r_o = g['r_ti'], g['r_to']
    Ac = np.pi * (r_o ** 2 - r_i ** 2)
    Po, Pi = 2 * np.pi * r_o, 2 * np.pi * r_i
    kt = lin_interp(a['alumina_tube']['k_W_per_mK'])
    eps_b = ov.get('eps_bore', a['alumina_tube']['emissivity_bore'])
    eps_o = ov.get('eps_tube_outer', a['alumina_tube']['emissivity_outer'])
    eps_cap = ov.get('eps_cap', fl['emissivity_endcap_inside'])
    eps_fl = ov.get('eps_flange', fl['emissivity_outside'])
    water = 'water' in str(p['end_flanges'].get('type', '')).lower()
    h_c = ov.get('h_contact', a['water_collar']['h_contact_W_per_m2K'] if water else fl['h_contact_W_per_m2K'])
    Lend = g['d_fl']
    L_c = fl['contact_length_mm'] * mm
    z = np.linspace(0, Lend, n + 1)           # z = 0 at the heated-zone end
    dz = z[1] - z[0]
    zc = 0.5 * (z[:-1] + z[1:])
    exposed = (zc > g['t_plug']) & (zc < Lend - L_c)
    contact = zc >= Lend - L_c
    D_fl = 2 * r_o + fl['od_over_tube_mm'] * mm
    L_fl = fl['length_mm'] * mm
    A_fl = np.pi * D_fl * L_fl + np.pi / 4 * D_fl ** 2 + np.pi / 4 * (D_fl ** 2 - (2 * r_o) ** 2)
    Acap = np.pi * r_i ** 2
    # what the end section sees down the bore: the hot zone opening, or an in-tube plug's outer face
    tp = p.get('tube_plugs') or {}
    z_open = 0.0
    T_open = T_hot
    if tp:
        Lp = tp['length_mm'] * mm * int(tp.get('per_end', 1))
        z_open = tp.get('inner_face_from_heated_zone_mm', 0) * mm + Lp
        kp = _kfun(p)
        Tf_ = T_hot - 300
        for _ in range(200):
            q_cond = kp(0.5 * (T_hot + Tf_)) * (T_hot - Tf_) / Lp
            q_rad = 0.5 * SIGMA * ((Tf_ + K0) ** 4 - (200 + K0) ** 4)
            Tf_ += 0.2 * (q_cond - q_rad) / (4 * 0.5 * SIGMA * (Tf_ + K0) ** 3 + kp(Tf_) / Lp)
        T_open = float(Tf_)
    s_lo = np.maximum(z[:-1] - z_open, 0)
    s_hi = np.maximum(z[1:] - z_open, 0)
    # direct view factor of each wall element to the opening disk (zero where the plug itself sits)
    vf_el = np.where(z[1:] > z_open + 1e-12, (Acap / (Pi * dz)) * (F_dd(s_lo, r_i) - F_dd(s_hi, r_i)), 0.0)
    F_cap = F_dd(Lend - z_open, r_i)
    T = np.linspace(T_hot, 150, n)
    Tf = 100.0 if not water else a['water_collar']['water_C']
    for it in range(3000):
        k = kt(T)
        kf = 2 * k[:-1] * k[1:] / (k[:-1] + k[1:])
        Gz = kf * Ac / dz
        G0 = kt(T[0]) * Ac / (dz / 2)                   # to the fixed end
        h = np.zeros(n)
        h[exposed] = h_nat_hcyl(T[exposed], Ta, 2 * r_o) + h_rad(T[exposed], Ta, eps_o)
        # linearized bore radiation gain: eps*sigma*(Topen^4 - T^4)*vf*Pi*dz
        Tk = T + K0
        qr = eps_b * SIGMA * ((T_open + K0) ** 4 - Tk ** 4) * vf_el * Pi * dz
        dqr = -4 * eps_b * SIGMA * Tk ** 3 * vf_el * Pi * dz
        M = np.zeros((n, n))
        rhs = np.zeros(n)
        for i in range(n):
            if i == 0:
                M[i, i] += G0
                rhs[i] += G0 * T_hot
            if i > 0:
                M[i, i] += Gz[i - 1]; M[i, i - 1] -= Gz[i - 1]
            if i < n - 1:
                M[i, i] += Gz[i]; M[i, i + 1] -= Gz[i]
            M[i, i] += h[i] * Po * dz
            rhs[i] += h[i] * Po * dz * Ta
            if contact[i]:
                M[i, i] += h_c * Po * dz
                rhs[i] += h_c * Po * dz * Tf
            M[i, i] -= dqr[i]
            rhs[i] += qr[i] - dqr[i] * T[i]
        Tn = np.linalg.solve(M, rhs)
        Q_contact = float((h_c * Po * dz * (Tn[contact] - Tf)).sum())
        Q_cap = eps_cap * Acap * F_cap * SIGMA * ((T_open + K0) ** 4 - (Tf + K0) ** 4)
        if not water:
            hf = h_nat_hcyl(Tf, Ta, D_fl) + h_rad(Tf, Ta, eps_fl)
            Tf_new = Ta + (Q_contact + Q_cap) / (hf * A_fl)
            Tf = 0.8 * Tf + 0.2 * Tf_new
        dT = np.abs(Tn - T).max()
        T = 0.6 * Tn + 0.4 * T
        if dT < 1e-3 and it > 20:
            break
    Q_cond_in = float(G0 * (T_hot - T[0]))
    Q_rad_in = float((eps_b * SIGMA * ((T_open + K0) ** 4 - (T + K0) ** 4) * vf_el * Pi * dz).sum()) + float(Q_cap)
    j_or = int(np.searchsorted(zc, Lend - fl['oring_from_tube_end_mm'] * mm))
    return dict(Q_cond_W=Q_cond_in, Q_rad_W=Q_rad_in, Q_W=Q_cond_in + Q_rad_in,
                T_oring_C=float(T[min(j_or, n - 1)]), T_flange_C=float(Tf), T_open_C=float(T_open),
                T_body_exit_C=float(np.interp(g['t_plug'], zc, T)), z_mm=(zc * 1e3).tolist(), T_C=T.tolist())


def total_loss(p, a, T_hot, Ta, overrides=None):
    rad = radial_loss(p, a, T_hot, Ta)
    plug = end_plug_loss(p, a, T_hot, Ta)
    te = tube_end(p, a, T_hot, Ta, overrides=overrides)
    total = rad['Q_W'] + 2 * plug['Q_W'] + 2 * te['Q_W']
    return dict(total_W=total, radial_W=rad['Q_W'], end_plugs_W=2 * plug['Q_W'], tube_ends_W=2 * te['Q_W'],
                tube_end_conduction_W=2 * te['Q_cond_W'], tube_end_radiation_W=2 * te['Q_rad_W'],
                T_shell_C=rad['T_shell_C'], T_touch_C=rad['T_touch_C'], T_endface_C=plug['T_face_C'],
                T_oring_C=te['T_oring_C'], T_flange_C=te['T_flange_C'], T_body_exit_C=te['T_body_exit_C'],
                v02_method_W=1.3 * rad['Q_W'])


def radial_two_layer(p, a, T_hot, Ta, t1_mm, t2_mm, k2_pts):
    """Radial loss with board (t1) at the hot face and a second, lower-k layer (t2) outside, single wall.
    k at each layer's mean temperature. Returns loss over the heated length, interface and shell temperatures."""
    g = geometry(p, a)
    k1 = _kfun(p)
    k2 = lin_interp(k2_pts)
    eps = p['shell'].get('emissivity', 0.9)
    r1, L = g['r_fo'], g['L']
    r2 = r1 + t1_mm * 1e-3
    r3 = r2 + t2_mm * 1e-3
    Ti, Ts = T_hot - 200, Ta + 40
    for _ in range(500):
        R1 = np.log(r2 / r1) / (2 * np.pi * L * k1(0.5 * (T_hot + Ti)))
        R2 = np.log(r3 / r2) / (2 * np.pi * L * k2(0.5 * (Ti + Ts)))
        h = h_nat_hcyl(Ts, Ta, 2 * r3) + h_rad(Ts, Ta, eps)
        R3 = 1 / (h * 2 * np.pi * r3 * L)
        Q = (T_hot - Ta) / (R1 + R2 + R3)
        Ti = 0.7 * Ti + 0.3 * (T_hot - Q * R1)
        Ts = 0.7 * Ts + 0.3 * (Ta + Q * R3)
    return dict(Q_W=float(Q), T_interface_C=float(Ti), T_shell_C=float(Ts), od_mm=2 * r3 * 1e3)
