"""Axisymmetric (r-z) finite-volume heat-flow model of the tube furnace. Half model: z >= 0, z = 0 is the furnace center.

Every dimension comes from a furnace_params dict (furnace/furnace_params_v*.yaml or a candidate file) and every other
input from assumptions.yaml. Nothing about the design is typed in here.

Physics (all steady unless run_transient is used):
  - conduction with k(T) in the tube wall, tube-former gap (air + radiation across the gap), former, insulation,
    end plug, and optional ceramic-fiber plugs inside the tube
  - heater: uniform power per unit length on the former OD over the heated zone
  - shell and body end plate: natural convection (Churchill-Chu) + radiation to the room; optional ventilated
    double wall as an effective boundary
  - exposed tube: natural convection + radiation
  - bore: gray diffuse radiation enclosure (net radiation method) with exact view factors for coaxial disks and
    cylinder bands; split into separate enclosures by in-tube plugs
  - flange: a lumped node with the end cap in the bore enclosure, contact to the tube, and outside
    convection + radiation; or held at water temperature (water-cooled collar)
  - control: heater power solved so the tube outer wall at the center equals the setpoint (mode='setpoint'),
    or a fixed heater power (mode='power')
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

SIGMA = 5.670374419e-8
K0 = 273.15
VOID, TUBE, GAP, FORMER, INS, PLUG = 0, 1, 2, 3, 4, 5
MAT_NAMES = {VOID: 'void', TUBE: 'tube', GAP: 'gap', FORMER: 'former', INS: 'insulation', PLUG: 'plug'}


# ---------------------------------------------------------------- correlations
def air_props(T_film_C):
    T = np.asarray(T_film_C, float) + K0
    mu = 1.716e-5 * (T / 273.15) ** 1.5 * (273.15 + 110.4) / (T + 110.4)   # Sutherland
    rho = 101325.0 / (287.05 * T)
    k = 0.0241 * (T / 273.15) ** 0.85                                     # within ~5 % of tables to 1000 K
    return mu / rho, k, 0.70


def h_nat_hcyl(Ts, Ta, D):
    """Churchill-Chu, horizontal cylinder, natural convection [W/m2K]."""
    Ts = np.asarray(Ts, float)
    nu, k, Pr = air_props(0.5 * (Ts + Ta))
    Tf = 0.5 * (Ts + Ta) + K0
    dT = np.maximum(np.abs(Ts - Ta), 1e-3)
    Ra = 9.81 / Tf * dT * D ** 3 / (nu * nu / Pr)
    Nu = (0.60 + 0.387 * Ra ** (1 / 6) / (1 + (0.559 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2
    return Nu * k / D


def h_nat_vplate(Ts, Ta, H):
    """Churchill-Chu, vertical plate, natural convection [W/m2K]."""
    Ts = np.asarray(Ts, float)
    nu, k, Pr = air_props(0.5 * (Ts + Ta))
    Tf = 0.5 * (Ts + Ta) + K0
    dT = np.maximum(np.abs(Ts - Ta), 1e-3)
    Ra = 9.81 / Tf * dT * H ** 3 / (nu * nu / Pr)
    Nu = (0.825 + 0.387 * Ra ** (1 / 6) / (1 + (0.492 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2
    return Nu * k / H


def h_rad(Ts, Ta, eps):
    Tk, Tak = np.asarray(Ts, float) + K0, Ta + K0
    return eps * SIGMA * (Tk ** 2 + Tak ** 2) * (Tk + Tak)


# ---------------------------------------------------------------- view factors
def F_dd(L, R):
    """View factor between two equal coaxial parallel disks of radius R a distance L apart."""
    x = np.abs(L) / R
    return 0.5 * (2 + x * x - x * np.sqrt(x * x + 4))


def enclosure_vf(zf, R):
    """Cylinder of radius R: bands between consecutive faces zf, plus end disks at zf[0] (index n) and zf[-1] (n+1)."""
    zf = np.asarray(zf, float)
    n = len(zf) - 1
    a, b = zf[:-1], zf[1:]
    ln = b - a
    Ad = np.pi * R * R
    Ab = 2 * np.pi * R * ln
    F = np.zeros((n + 2, n + 2))
    # band-band: A_i F_ij = A_d [F(g) - F(g+li) - F(g+lj) + F(g+li+lj)], g = gap between bands
    ai, aj = a[:, None], a[None, :]
    bi, bj = b[:, None], b[None, :]
    g = np.maximum(aj - bi, ai - bj)
    g = np.maximum(g, 0.0)
    li, lj = ln[:, None], ln[None, :]
    AF = Ad * (F_dd(g, R) - F_dd(g + li, R) - F_dd(g + lj, R) + F_dd(g + li + lj, R))
    F[:n, :n] = AF / Ab[:, None]
    np.fill_diagonal(F[:n, :n], 1 - 2 * (Ad / Ab) * (1 - F_dd(ln, R)))
    # band -> disks
    AF0 = Ad * (F_dd(a - zf[0], R) - F_dd(b - zf[0], R))
    AF1 = Ad * (F_dd(zf[-1] - b, R) - F_dd(zf[-1] - a, R))
    F[:n, n] = AF0 / Ab
    F[:n, n + 1] = AF1 / Ab
    F[n, :n] = AF0 / Ad
    F[n + 1, :n] = AF1 / Ad
    F[n, n + 1] = F[n + 1, n] = F_dd(zf[-1] - zf[0], R)
    areas = np.concatenate([Ab, [Ad, Ad]])
    return F, areas


def radiosity(F, eps, T_C):
    """Irradiation G [W/m2] on each surface of a gray diffuse enclosure."""
    E = eps * SIGMA * (np.asarray(T_C) + K0) ** 4
    A = np.eye(len(E)) - (1 - eps)[:, None] * F
    J = np.linalg.solve(A, E)
    return F @ J


# ---------------------------------------------------------------- material properties
def quad_through(pts):
    xs = np.array([p[0] for p in pts], float)
    ys = np.array([p[1] for p in pts], float)
    c = np.polyfit(xs, ys, 2)
    return lambda T: np.maximum(np.polyval(c, np.clip(T, 0, 1500)), 0.02)


def lin_interp(pts):
    xs = np.array([p[0] for p in pts], float)
    ys = np.array([p[1] for p in pts], float)
    return lambda T: np.interp(T, xs, ys)


def faces_between(breaks, dmax):
    bs = sorted(set(np.round(np.asarray(breaks, float), 9)))
    out = [bs[0]]
    for lo, hi in zip(bs[:-1], bs[1:]):
        n = max(1, int(np.ceil((hi - lo) / dmax - 1e-9)))
        out += list(np.linspace(lo, hi, n + 1)[1:])
    return np.array(out)


# ---------------------------------------------------------------- the model
class FurnaceModel:
    def __init__(self, p, a, ambient_C=25.0, dr=2.5e-3, dz=2.5e-3, overrides=None):
        ov = overrides or {}
        mm = 1e-3
        self.p, self.a, self.Ta = p, a, ambient_C
        self.r_ti = p['tube']['id_mm'] / 2 * mm
        self.r_to = p['tube']['od_mm'] / 2 * mm
        self.r_fo = p['heated_zone']['former_od_mm'] / 2 * mm
        self.r_fi = self.r_to + a['former']['radial_clearance_to_tube_mm'] * mm
        assert self.r_fi < self.r_fo - 2 * mm, 'former wall thinner than 2 mm: check former ID'
        self.r_out = self.r_fo + p['insulation']['radial_thickness_mm'] * mm
        self.L_half = p['heated_zone']['length_mm'] / 2 * mm
        self.z_body = self.L_half + p['insulation']['end_plug_thickness_mm'] * mm
        self.z_end = self.L_half + p['end_flanges']['distance_from_heated_zone_mm'] * mm
        assert p['tube']['length_mm'] / 2 * mm >= self.z_end - 1e-9, 'flange beyond the tube end'
        assert self.z_end > self.z_body, 'flange inside the body'
        fl = a['flange']
        self.L_c = fl['contact_length_mm'] * mm
        self.z_oring = self.z_end - fl['oring_from_tube_end_mm'] * mm
        self.water = 'water' in str(p['end_flanges'].get('type', '')).lower()
        self.double = 'double' in str(p['shell'].get('construction', '')).lower()
        # in-tube plugs (candidate designs only)
        tp = p.get('tube_plugs') or {}
        self.plugs = []
        if tp:
            z0 = self.L_half + tp.get('inner_face_from_heated_zone_mm', 0) * mm
            for k in range(int(tp.get('per_end', 1))):
                za = z0 + k * (tp['length_mm'] + tp.get('spacing_mm', 0)) * mm
                self.plugs.append((za, za + tp['length_mm'] * mm))
            assert self.plugs[-1][1] < self.z_end - self.L_c, 'plug reaches into the flange'
        # properties
        self.eps_bore = ov.get('eps_bore', a['alumina_tube']['emissivity_bore'])
        self.eps_tout = ov.get('eps_tube_outer', a['alumina_tube']['emissivity_outer'])
        self.eps_shell = p['shell'].get('emissivity', a['shell']['steel_emissivity'])
        self.eps_cap = ov.get('eps_cap', fl['emissivity_endcap_inside'])
        self.eps_fl = ov.get('eps_flange', fl['emissivity_outside'])
        self.h_c = ov.get('h_contact', a['water_collar']['h_contact_W_per_m2K'] if self.water else fl['h_contact_W_per_m2K'])
        self.T_water = a['water_collar']['water_C']
        kpts = sorted((float(k), float(v)) for k, v in p['insulation']['k_W_per_mK'].items())
        k_board = quad_through(kpts)
        kscale = ov.get('k_board_scale', 1.0)
        if 'k_board_const' in ov:                       # for tests against closed-form solutions
            self.k_board = lambda T: ov['k_board_const'] + 0 * np.asarray(T, float)
        else:
            self.k_board = lambda T: kscale * k_board(T)
        self.k_tube = lin_interp(a['alumina_tube']['k_W_per_mK'])
        kf = a['former']['k_W_per_mK']
        gap = self.r_fi - self.r_to
        e_eff = 1 / (1 / self.eps_bore + 1 / a['former']['emissivity'] - 1)
        self.k_gap = lambda T: air_props(T)[1] + 4 * SIGMA * (np.asarray(T) + K0) ** 3 * gap * e_eff
        self.k_fun = {TUBE: self.k_tube, GAP: self.k_gap, FORMER: (lambda T: kf + 0 * np.asarray(T)),
                      INS: self.k_board, PLUG: (lambda T: a['tube_plug']['k_W_per_mK_scale'] * self.k_board(T))}
        cp_al = lin_interp(a['alumina_tube']['cp_J_per_kgK'])
        rho_al = a['alumina_tube']['density_kg_m3']
        self.rhocp = {TUBE: lambda T: rho_al * cp_al(T),
                      GAP: lambda T: 1.0 + 0 * np.asarray(T),
                      FORMER: lambda T: a['former']['density_kg_m3'] * a['former']['cp_J_per_kgK'] + 0 * np.asarray(T),
                      INS: lambda T: a['board']['density_kg_m3'] * a['board']['cp_J_per_kgK'] + 0 * np.asarray(T),
                      PLUG: lambda T: a['board']['density_kg_m3'] * a['board']['cp_J_per_kgK'] + 0 * np.asarray(T)}
        # flange geometry (lumped)
        D_fl = self.r_to * 2 + fl['od_over_tube_mm'] * mm
        L_fl = fl['length_mm'] * mm
        self.D_fl = D_fl
        self.A_fl_ext = np.pi * D_fl * L_fl + np.pi / 4 * D_fl ** 2 + np.pi / 4 * (D_fl ** 2 - (2 * self.r_to) ** 2)
        self.C_fl = 8000 * 500 * (np.pi / 4 * (D_fl ** 2 - (2 * self.r_to) ** 2) * L_fl + np.pi / 4 * D_fl ** 2 * 0.012)
        self._grid(dr, dz)

    # ------------------------------------------------------------ grid and topology
    def _grid(self, dr, dz):
        rb = [0.0, self.r_ti, self.r_to, self.r_fi, self.r_fo, self.r_out]
        self.rf = faces_between(rb, dr)
        # finer cells next to the tube wall and the heater
        zb = [0.0, self.L_half, self.z_body, self.z_end - self.L_c, self.z_oring, self.z_end]
        for za, zb_ in self.plugs:
            zb += [za, zb_]
        self.zf = faces_between(zb, dz)
        rf, zf = self.rf, self.zf
        self.rc = 0.5 * (rf[:-1] + rf[1:])
        self.zc = 0.5 * (zf[:-1] + zf[1:])
        self.drr = np.diff(rf)
        self.dzz = np.diff(zf)
        nr, nz = len(self.rc), len(self.zc)
        R, Z = np.meshgrid(self.rc, self.zc, indexing='ij')
        mat = np.zeros((nr, nz), int)
        in_plug = np.zeros_like(Z, bool)
        for za, zb_ in self.plugs:
            in_plug |= (Z > za) & (Z < zb_)
        mat[(R < self.r_ti) & in_plug] = PLUG
        mat[(R > self.r_ti) & (R < self.r_to) & (Z < self.z_end)] = TUBE
        ring = (R > self.r_to) & (R < self.r_fi)
        mat[ring & (Z < self.L_half)] = GAP
        mat[ring & (Z > self.L_half) & (Z < self.z_body)] = INS
        frm = (R > self.r_fi) & (R < self.r_fo)
        mat[frm & (Z < self.L_half)] = FORMER
        mat[frm & (Z > self.L_half) & (Z < self.z_body)] = INS
        mat[(R > self.r_fo) & (R < self.r_out) & (Z < self.z_body)] = INS
        self.mat = mat
        act = mat != VOID
        self.idx = -np.ones((nr, nz), int)
        self.idx[act] = np.arange(act.sum())
        self.ncell = int(act.sum())
        self.i_tin = int(np.searchsorted(rf, self.r_ti + 1e-9)) - 0  # first tube cell index
        self.i_tin = int(np.argmax(self.rc > self.r_ti))
        self.i_tout = int(np.argmax(self.rc > self.r_to)) - 1          # last tube cell
        self.i_fo = int(np.argmax(self.rc > self.r_fo)) - 1            # last former cell
        self.heater = [(self.i_fo, j) for j in range(nz) if self.zc[j] < self.L_half]
        w = np.array([self.dzz[j] for _, j in self.heater])
        self.heater_w = w / w.sum()
        self.tc = (self.i_tout, 0)
        # geometric factors
        self.vol = np.pi * (rf[1:, None] ** 2 - rf[:-1, None] ** 2) * self.dzz[None, :]
        rc = self.rc[:, None]
        with np.errstate(divide='ignore'):
            self.gr_out = np.log(rf[1:, None] / rc) / (2 * np.pi * self.dzz[None, :])     # * 1/k
            self.gr_in = np.log(rc / np.maximum(rf[:-1, None], 1e-30)) / (2 * np.pi * self.dzz[None, :])
        self.gz = (self.dzz[None, :] / 2) / (np.pi * (rf[1:, None] ** 2 - rf[:-1, None] ** 2))
        self._boundaries()
        self._enclosures()
        # unknown layout: cells, radiation surface nodes, flange node, heater power
        self.nsurf = len(self.rad_faces)
        self.i_fl = self.ncell + self.nsurf
        self.i_P = self.i_fl + 1
        self.N = self.i_P + 1

    def _boundaries(self):
        nr, nz = self.mat.shape
        m, zf, rf = self.mat, self.zf, self.rf
        self.b_shell, self.b_end, self.b_tube, self.b_contact = [], [], [], []
        self.rad_faces = []   # (i, j, side) side in {'rin','zlo','zhi'}; area; emissivity
        for i in range(nr):
            for j in range(nz):
                if m[i, j] == VOID:
                    continue
                # +r face
                if i == nr - 1 or m[i + 1, j] == VOID:
                    if m[i, j] == INS and abs(rf[i + 1] - self.r_out) < 1e-9:
                        self.b_shell.append((i, j))
                    elif m[i, j] == TUBE and self.zc[j] > self.z_body:
                        if self.zc[j] > self.z_end - self.L_c:
                            self.b_contact.append((i, j))
                        else:
                            self.b_tube.append((i, j))
                    else:
                        raise RuntimeError(f'unclassified +r boundary at {i},{j} mat {m[i, j]}')
                # -r face
                if i > 0 and m[i - 1, j] == VOID:
                    if m[i, j] == TUBE:
                        self.rad_faces.append((i, j, 'rin'))
                    else:
                        raise RuntimeError(f'unclassified -r boundary at {i},{j}')
                # +z face
                if j == nz - 1 or m[i, j + 1] == VOID:
                    if abs(zf[j + 1] - self.z_body) < 1e-9 and m[i, j] == INS:
                        self.b_end.append((i, j))
                    elif m[i, j] == PLUG:
                        self.rad_faces.append((i, j, 'zhi'))
                    elif m[i, j] == TUBE and j == nz - 1:
                        pass   # tube end face: adiabatic (assumption)
                    else:
                        raise RuntimeError(f'unclassified +z boundary at {i},{j} mat {m[i, j]}')
                # -z face
                if j > 0 and m[i, j - 1] == VOID:
                    if m[i, j] == PLUG:
                        self.rad_faces.append((i, j, 'zlo'))
                    else:
                        raise RuntimeError(f'unclassified -z boundary at {i},{j}')

    def _face_area(self, i, j, side):
        if side == 'rin':
            return 2 * np.pi * self.rf[i] * self.dzz[j]
        return np.pi * (self.rf[i + 1] ** 2 - self.rf[i] ** 2)

    def _enclosures(self):
        """Split the bore into enclosures separated by plugs. Each enclosure: band faces + two disks."""
        zf = self.zf
        spans = []
        if not self.plugs:
            spans.append((-self.z_end, self.z_end, ('cap',), ('cap',)))
        else:
            za = self.plugs[0][0]
            spans.append((-za, za, ('plug', 0, 'zlo'), ('plug', 0, 'zlo')))
            for k in range(len(self.plugs)):
                lo = self.plugs[k][1]
                hi = self.plugs[k + 1][0] if k + 1 < len(self.plugs) else self.z_end
                d1 = ('plug', k + 1, 'zlo') if k + 1 < len(self.plugs) else ('cap',)
                spans.append((lo, hi, ('plug', k, 'zhi'), d1))
        face_id = {f: n for n, f in enumerate(self.rad_faces)}
        self.encl = []
        for lo, hi, d0, d1 in spans:
            pos = zf[(zf >= max(lo, 0) - 1e-12) & (zf <= hi + 1e-12)]
            if lo < 0:
                zfe = np.concatenate([-pos[::-1], pos[1:]])
            else:
                zfe = pos
            F, areas = enclosure_vf(zfe, self.r_ti)
            nb = len(zfe) - 1
            band_face = []
            for b in range(nb):
                zmid = abs(0.5 * (zfe[b] + zfe[b + 1]))
                j = int(np.searchsorted(self.zf, zmid) - 1)
                band_face.append(face_id[(self.i_tin, j, 'rin')])
            disks = []
            for d in (d0, d1):
                if d[0] == 'cap':
                    disks.append(('cap', []))
                else:
                    za_, zb_ = self.plugs[d[1]]
                    j = int(np.searchsorted(self.zf, za_ + 1e-9) - 1) if d[2] == 'zlo' else int(np.searchsorted(self.zf, zb_ - 1e-9) - 1)
                    fids = [face_id[(i, j, d[2])] for i in range(self.i_tin) if (i, j, d[2]) in face_id]
                    disks.append(('plug', fids))
            self.encl.append(dict(zf=zfe, F=F, areas=areas, band_face=band_face, disks=disks,
                                  eps=np.concatenate([np.full(nb, self.eps_bore),
                                                      [self.eps_cap if disks[0][0] == 'cap' else self.eps_bore,
                                                       self.eps_cap if disks[1][0] == 'cap' else self.eps_bore]])))
        self.face_area = np.array([self._face_area(*f) for f in self.rad_faces])

    # ------------------------------------------------------------ irradiation on every radiating face
    def irradiation(self, Ts, Tfl):
        G = np.zeros(self.nsurf)
        Gcap = 0.0
        for e in self.encl:
            nb = len(e['band_face'])
            T = np.empty(nb + 2)
            T[:nb] = Ts[e['band_face']]
            for k, (kind, fids) in enumerate(e['disks']):
                if kind == 'cap':
                    T[nb + k] = Tfl
                else:
                    Ak = self.face_area[fids]
                    T[nb + k] = ((Ak * (Ts[fids] + K0) ** 4).sum() / Ak.sum()) ** 0.25 - K0
            Ge = radiosity(e['F'], e['eps'], T)
            # positive-side bands carry the values (mirrored copies are identical by symmetry)
            zmid = 0.5 * (e['zf'][:-1] + e['zf'][1:])
            for b in range(nb):
                if zmid[b] > 0:
                    G[e['band_face'][b]] = Ge[b]
            for k, (kind, fids) in enumerate(e['disks']):
                if kind == 'cap':
                    if (k == 1 and e['zf'][-1] > 0) or (k == 0 and e['zf'][0] > 0):
                        Gcap = Ge[nb + k]
                else:
                    if (k == 1) or (e['zf'][0] >= 0):
                        G[fids] = Ge[nb + k]
        return G, Gcap

    # ------------------------------------------------------------ boundary coefficient helpers
    def _double_wall_q(self, Ts, Tair=None):
        """Fan-ventilated double wall as an effective boundary. For inner-shell temperatures Ts (array) and the gap
        air's mean temperature Tair (a single value, updated from the total heat into the air between iterations),
        return the heat flux into the wall per m2 of inner shell, the outer wall temperature, and the heat into the air
        per m2 of inner shell."""
        dw = dict(self.a['double_wall'])
        sh = self.p['shell']
        if 'gap_face_emissivity' in sh:                  # the design file wins over the assumption
            dw['inner_shell_outer_emissivity'] = dw['outer_wall_inner_emissivity'] = sh['gap_face_emissivity']
        if 'gap_mm' in sh:
            dw['gap_mm'] = sh['gap_mm']
        h_g = dw['h_gap_W_per_m2K']
        r_o = self.r_out + dw['gap_mm'] * 1e-3
        ratio = r_o / self.r_out
        e_eff = 1 / (1 / dw['inner_shell_outer_emissivity'] + (1 / ratio) * (1 / dw['outer_wall_inner_emissivity'] - 1))
        Ta = self.Ta
        Tair = getattr(self, '_Tair', Ta + 5.0) if Tair is None else Tair
        Ts = np.atleast_1d(np.asarray(Ts, float))
        To = Ta + 0.3 * (Ts - Ta)
        for _ in range(60):
            q_rad = e_eff * SIGMA * ((Ts + K0) ** 4 - (To + K0) ** 4)
            h_o = h_nat_hcyl(To, Ta, 2 * r_o) + h_rad(To, Ta, self.eps_shell)
            # outer wall, per m2 of outer wall: q_rad/ratio + h_g (Tair - To) = h_o (To - Ta)
            To = 0.5 * To + 0.5 * (q_rad / ratio + h_g * Tair + h_o * Ta) / (h_g + h_o)
        q_rad = e_eff * SIGMA * ((Ts + K0) ** 4 - (To + K0) ** 4)
        q_in = q_rad + h_g * (Ts - Tair)
        q_air = h_g * (Ts - Tair) + ratio * h_g * (To - Tair)
        return q_in, To, q_air

    def _update_gap_air(self, Tsurf_shell, areas):
        dw = self.a['double_wall']
        mcp = dw['fan_flow_L_per_s'] * 1e-3 * 1.16 * 1007
        _, _, q_air = self._double_wall_q(Tsurf_shell)
        Q_air = 2 * float((q_air * areas).sum())          # both halves
        Tair_new = self.Ta + 0.5 * Q_air / mcp            # mean of inlet (room) and outlet
        self._Tair = 0.5 * getattr(self, '_Tair', self.Ta + 5.0) + 0.5 * Tair_new

    def h_shell(self, Ts):
        if self.double:
            q, _, _ = self._double_wall_q(Ts)
            return q / np.maximum(Ts - self.Ta, 1e-3)
        return h_nat_hcyl(Ts, self.Ta, 2 * self.r_out) + h_rad(Ts, self.Ta, self.eps_shell)

    def h_end(self, Ts):
        return h_nat_vplate(Ts, self.Ta, 2 * self.r_out) + h_rad(Ts, self.Ta, self.eps_shell)

    def h_tube(self, Ts):
        return h_nat_hcyl(Ts, self.Ta, 2 * self.r_to) + h_rad(Ts, self.Ta, self.eps_tout)

    def h_flange(self, Tf):
        return h_nat_hcyl(Tf, self.Ta, self.D_fl) + h_rad(Tf, self.Ta, self.eps_fl)

    # ------------------------------------------------------------ assembly and solve
    def _k_cells(self, T):
        k = np.zeros(self.mat.shape)
        for code, f in self.k_fun.items():
            sel = self.mat == code
            if sel.any():
                k[sel] = f(T[sel])
        return k

    def _assemble(self, T, Ts, Tfl, mode, P_fixed, T_set, dt=None, T_old=None, Tfl_old=None, G=None, Gcap=None):
        rows, cols, vals = [], [], []
        b = np.zeros(self.N)
        idx, mat = self.idx, self.mat
        nr, nz = mat.shape
        k = self._k_cells(T)
        kk = np.where(k > 0, k, 1.0)
        Rout, Rin, Rz = self.gr_out / kk, self.gr_in / kk, self.gz / kk

        def add(r, c, v):
            rows.append(r); cols.append(c); vals.append(v)

        def couple(p_, q_, G_):
            add(p_, p_, G_); add(p_, q_, -G_); add(q_, q_, G_); add(q_, p_, -G_)

        act = mat != VOID
        # r neighbors
        both = act[:-1, :] & act[1:, :]
        Gr = 1.0 / (Rout[:-1, :] + Rin[1:, :])
        for i, j in zip(*np.nonzero(both)):
            couple(idx[i, j], idx[i + 1, j], Gr[i, j])
        both = act[:, :-1] & act[:, 1:]
        Gz = 1.0 / (Rz[:, :-1] + Rz[:, 1:])
        for i, j in zip(*np.nonzero(both)):
            couple(idx[i, j], idx[i, j + 1], Gz[i, j])
        self._last = dict(Rout=Rout, Rin=Rin, Rz=Rz)
        # convective/radiative boundaries, evaluated at the surface temperature of the previous iterate
        self._bq = {}
        for name, faces, hfun, area, Rh in (
                ('shell', self.b_shell, self.h_shell, lambda i, j: 2 * np.pi * self.rf[i + 1] * self.dzz[j], Rout),
                ('end', self.b_end, self.h_end, lambda i, j: np.pi * (self.rf[i + 1] ** 2 - self.rf[i] ** 2), Rz),
                ('tube', self.b_tube, self.h_tube, lambda i, j: 2 * np.pi * self.rf[i + 1] * self.dzz[j], Rout)):
            if not faces:
                self._bq[name] = (np.zeros(0),) * 4
                continue
            ii = np.array([f[0] for f in faces]); jj = np.array([f[1] for f in faces])
            A = np.array([area(i, j) for i, j in faces])
            Rh_ = Rh[ii, jj]
            Tc = T[ii, jj]
            Tsurf = self._Tsurf.get(name, Tc)
            h = hfun(Tsurf)
            Gb = 1.0 / (Rh_ + 1.0 / (h * A))
            for n, (i, j) in enumerate(faces):
                add(idx[i, j], idx[i, j], Gb[n]); b[idx[i, j]] += Gb[n] * self.Ta
            self._bq[name] = (Gb, Rh_, A, (ii, jj))
        # flange contact
        Gc = []
        for (i, j) in self.b_contact:
            A = 2 * np.pi * self.rf[i + 1] * self.dzz[j]
            G_ = 1.0 / (Rout[i, j] + 1.0 / (self.h_c * A))
            Gc.append(G_)
            couple(idx[i, j], self.i_fl, G_)
        self._Gc = np.array(Gc)
        # radiation surface nodes
        for n, (i, j, side) in enumerate(self.rad_faces):
            s = self.ncell + n
            Rh = Rin[i, j] if side == 'rin' else Rz[i, j]
            couple(idx[i, j], s, 1.0 / Rh)
            A = self.face_area[n]
            T0 = Ts[n]
            D = 4 * self.eps_bore * A * SIGMA * (T0 + K0) ** 3
            add(s, s, D)
            b[s] += D * T0 - self.eps_bore * A * (SIGMA * (T0 + K0) ** 4 - G[n])
        # flange node
        f = self.i_fl
        if self.water:
            rows_keep = [(r, c, v) for r, c, v in zip(rows, cols, vals) if r != f]
            rows, cols, vals = [list(x) for x in zip(*rows_keep)] if rows_keep else ([], [], [])
            add(f, f, 1.0); b[f] = self.T_water
        else:
            hf = self.h_flange(Tfl)
            add(f, f, hf * self.A_fl_ext); b[f] += hf * self.A_fl_ext * self.Ta
            Acap = np.pi * self.r_ti ** 2
            D = 4 * self.eps_cap * Acap * SIGMA * (Tfl + K0) ** 3
            add(f, f, D)
            b[f] += D * Tfl - self.eps_cap * Acap * (SIGMA * (Tfl + K0) ** 4 - Gcap)
            if dt is not None:
                add(f, f, self.C_fl / dt); b[f] += self.C_fl / dt * Tfl_old
        # heater and control
        for w, (i, j) in zip(self.heater_w, self.heater):
            add(idx[i, j], self.i_P, -w)
        if mode == 'setpoint':
            add(self.i_P, idx[self.tc], 1.0); b[self.i_P] = T_set
        else:
            add(self.i_P, self.i_P, 1.0); b[self.i_P] = P_fixed
        # transient capacity
        if dt is not None:
            rc = np.zeros(mat.shape)
            for code, fun in self.rhocp.items():
                sel = mat == code
                if sel.any():
                    rc[sel] = fun(T[sel])
            C = rc * self.vol
            for i, j in zip(*np.nonzero(act)):
                add(idx[i, j], idx[i, j], C[i, j] / dt); b[idx[i, j]] += C[i, j] / dt * T_old[i, j]
        A = sp.csr_matrix((vals, (rows, cols)), shape=(self.N, self.N))
        return A, b

    def _unpack(self, x):
        T = np.full(self.mat.shape, np.nan)
        act = self.mat != VOID
        T[act] = x[self.idx[act]]
        return T, x[self.ncell:self.ncell + self.nsurf].copy(), x[self.i_fl], x[self.i_P]

    def _update_surface_T(self, T):
        self._Tsurf = {}
        for name, (Gb, Rh_, A, ij) in self._bq.items():
            if len(Gb) == 0:
                continue
            Tc = T[ij]
            Q = Gb * (Tc - self.Ta)
            self._Tsurf[name] = Tc - Q * Rh_
        if self.double and 'shell' in self._Tsurf:
            self._update_gap_air(self._Tsurf['shell'], self._bq['shell'][2])

    def solve(self, mode='setpoint', T_set=1100.0, P_total=None, T_init=None, tol=0.01, maxit=400, relax=0.7, verbose=False):
        """Steady state. P_total is for the whole furnace (both halves); the model carries half."""
        T = np.full(self.mat.shape, 600.0) if T_init is None else T_init.copy()
        T[self.mat == VOID] = np.nan
        Ts = np.full(self.nsurf, 600.0) if T_init is None else self._Ts_last.copy()
        Tfl = 100.0
        self._Tsurf = {}
        P_half = None if P_total is None else P_total / 2
        best, stall = np.inf, 0
        maxit = max(maxit, 1500)
        for it in range(maxit):
            G, Gcap = self.irradiation(Ts, Tfl)
            self._Gcap = Gcap
            A, b = self._assemble(np.nan_to_num(T, nan=25.0), Ts, Tfl, mode, P_half, T_set, G=G, Gcap=Gcap)
            x = spla.spsolve(A, b)
            Tn, Tsn, Tfln, Pn = self._unpack(x)
            dT = np.nanmax(np.abs(Tn - T))
            T = np.where(np.isnan(Tn), np.nan, relax * Tn + (1 - relax) * np.nan_to_num(T, nan=0.0))
            Ts = relax * Tsn + (1 - relax) * Ts
            Tfl = relax * Tfln + (1 - relax) * Tfl
            self._update_surface_T(np.nan_to_num(T, nan=25.0))
            if verbose and it % 20 == 0:
                print(it, dT, 2 * Pn, relax)
            if dT < tol and it > 5:
                break
            # adaptive under-relaxation: if the update stops shrinking, damp harder
            if dT < 0.9 * best:
                best, stall = dT, 0
            else:
                stall += 1
                if stall > 15 and relax > 0.15:
                    relax *= 0.6
                    best, stall = dT, 0
        else:
            raise RuntimeError(f'not converged, last dT {dT:.3g}')
        self.final_dT = float(dT)
        self._Ts_last = Ts
        self.T, self.Ts, self.Tfl, self.P_half = Tn, Tsn, Tfln, Pn
        self.iterations = it
        return self.report()

    def run_transient(self, t_end_s, dt_s, T_start=None, power_fn=None, setpoint_fn=None, P_max=None, record_every=1):
        """Implicit Euler. power_fn(t) -> total W, or setpoint_fn(t) -> C with the power clipped to [0, P_max]."""
        if T_start is None:
            T = np.where(self.mat == VOID, np.nan, self.Ta)
            Ts = np.full(self.nsurf, self.Ta)
            Tfl = self.Ta
        else:
            T, Ts, Tfl = T_start
        self._Tsurf = {}
        out = []
        t = 0.0
        n = 0
        while t < t_end_s - 1e-9:
            t += dt_s
            T_old, Tfl_old = np.nan_to_num(T, nan=25.0), Tfl
            for sub in range(3):   # Picard sub-iterations
                G, Gcap = self.irradiation(Ts, Tfl)
                if setpoint_fn is not None:
                    A, b = self._assemble(np.nan_to_num(T, nan=25.0), Ts, Tfl, 'setpoint', None, setpoint_fn(t),
                                          dt=dt_s, T_old=T_old, Tfl_old=Tfl_old, G=G, Gcap=Gcap)
                    x = spla.spsolve(A, b)
                    Pn = 2 * x[self.i_P]
                    if Pn > P_max or Pn < 0:
                        Pc = min(max(Pn, 0.0), P_max)
                        A, b = self._assemble(np.nan_to_num(T, nan=25.0), Ts, Tfl, 'power', Pc / 2, None,
                                              dt=dt_s, T_old=T_old, Tfl_old=Tfl_old, G=G, Gcap=Gcap)
                        x = spla.spsolve(A, b)
                else:
                    A, b = self._assemble(np.nan_to_num(T, nan=25.0), Ts, Tfl, 'power', power_fn(t) / 2, None,
                                          dt=dt_s, T_old=T_old, Tfl_old=Tfl_old, G=G, Gcap=Gcap)
                    x = spla.spsolve(A, b)
                T, Ts, Tfl, Ph = self._unpack(x)
                self._update_surface_T(np.nan_to_num(T, nan=25.0))
            n += 1
            if n % record_every == 0:
                out.append(dict(t_s=t, P_W=2 * Ph, T_tc=float(T[self.tc]),
                                T_tube_hz_end=float(self._tube_T_at(T, self.L_half)),
                                T_oring=float(self._tube_T_at(T, self.z_oring)),
                                T_heater_max=float(np.nanmax([T[h] for h in self.heater])),
                                T_tube_max=float(np.nanmax(T[self.i_tin:self.i_tout + 1, :])),
                                T_tube_min_heated=float(np.nanmin(T[self.i_tin:self.i_tout + 1, self.zc < self.L_half])),
                                T_flange=float(Tfl)))
        self.T, self.Ts, self.Tfl = T, Ts, Tfl
        return out

    # ------------------------------------------------------------ results
    def _tube_T_at(self, T, z):
        j = int(np.clip(np.searchsorted(self.zf, z) - 1, 0, len(self.zc) - 1))
        return np.nanmean(T[self.i_tin:self.i_tout + 1, j])

    def report(self):
        T = self.T
        Qs = {}
        for name, (Gb, Rh_, A, ij) in self._bq.items():
            Qs[name] = 2 * float((Gb * (T[ij] - self.Ta)).sum()) if len(Gb) else 0.0
        if self.water:
            Qfl_water = 2 * float(sum(G_ * (T[i, j] - self.T_water) for G_, (i, j) in zip(self._Gc, self.b_contact)))
            Acap = np.pi * self.r_ti ** 2
            Qcap = 2 * self.eps_cap * Acap * (self._Gcap - SIGMA * (self.T_water + K0) ** 4)
            Qs['flange_water'] = Qfl_water + float(Qcap)
        else:
            Qs['flange_ext'] = 2 * float(self.h_flange(self.Tfl) * self.A_fl_ext * (self.Tfl - self.Ta))
        P = 2 * self.P_half
        closure = (P - sum(Qs.values())) / P
        # skin temperatures
        _, Rh_, A, ij = self._bq['shell']
        Gb = self._bq['shell'][0]
        Tsk = T[ij] - Gb * (T[ij] - self.Ta) * Rh_
        Gb_e, Rh_e, _, ij_e = self._bq['end']
        Tend = T[ij_e] - Gb_e * (T[ij_e] - self.Ta) * Rh_e
        if self.double:
            _, To, _ = self._double_wall_q(Tsk)
            skin_touch = float(To.max())
        else:
            skin_touch = float(Tsk.max())
        # tube axial profile (mean across the wall)
        prof = np.array([np.nanmean(T[self.i_tin:self.i_tout + 1, j]) for j in range(len(self.zc))])
        Tc0 = float(T[self.tc])
        inside = prof >= Tc0 - 5
        j5 = np.argmax(~inside) if (~inside).any() else len(prof)
        uniform5 = 2 * float(self.zf[j5])      # both halves
        inside10 = prof >= Tc0 - 10
        j10 = np.argmax(~inside10) if (~inside10).any() else len(prof)
        T_heater = np.array([T[h] for h in self.heater])
        return dict(
            heater_power_W=P, losses_W=Qs, energy_closure=closure,
            T_tc_C=Tc0,
            skin_shell_max_C=float(Tsk.max()), skin_touch_max_C=skin_touch,
            skin_endplate_max_C=float(Tend.max()),
            T_oring_C=float(self._tube_T_at(T, self.z_oring)),
            T_flange_C=float(self.Tfl),
            T_tube_at_hz_end_C=float(self._tube_T_at(T, self.L_half)),
            T_tube_at_body_exit_C=float(self._tube_T_at(T, self.z_body)),
            tube_axial_gradient_max_K_per_mm=float(np.nanmax(np.abs(np.diff(prof) / np.diff(self.zc))) * 1e-3),
            T_heater_max_C=float(T_heater.max()), T_heater_min_C=float(T_heater.min()),
            uniform_zone_5C_mm=uniform5 * 1e3, uniform_zone_10C_mm=2 * float(self.zf[j10]) * 1e3,
            T_center_minus_at_25mm_C=float(Tc0 - np.interp(0.0254, self.zc, prof)),
            iterations=self.iterations, cells=self.ncell,
            profile_z_mm=(self.zc * 1e3).tolist(), profile_T_C=prof.tolist(),
        )
