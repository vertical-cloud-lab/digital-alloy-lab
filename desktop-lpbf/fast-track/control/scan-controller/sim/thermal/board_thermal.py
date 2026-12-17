"""Steady-state thermal model of the scan controller board in its enclosure (issue 551).

Model (all of it is a MODEL; inputs are labeled data sheet, published or estimate where they are set):

- The board is a 2D finite-volume conduction field on a 0.5 mm grid (166 x 100 mm, the front notch removed). Each
  cell's in-plane sheet conductance is the sum over the four copper layers of k_Cu * t * (copper fraction), plus the
  FR-4. The copper fraction is read from the routed board (scan-controller.kicad_pcb, rasterized by copper_raster.py
  with ../si/extract_board.py's extraction) and estimated per domain only if no raster matches the board. The isolation barriers have no copper on any layer, so
  only FR-4 conducts across them. Through-thickness gradients are ignored: t/k_z = 5 mm2K/W is ~2 % of the surface
  resistance 1/h ~ 0.1-0.2 m2K/W.
- Each part's dissipation (power_model.py, estimates) is spread over its courtyard on the board; a part's junction is
  T_board(under it) + P * psi_JB (data sheet where published, else estimate).
- Board -> box: the component side faces the lid across a 41.4 mm air layer, the back side faces the floor across
  8 mm (the standoffs). Convection across each layer from enclosed-layer correlations (Hollands et al. 1975 for a
  horizontal layer heated from below; Nu = 1 for the stable layer under the board; Catton 1978 for vertical layers),
  plus gray-body radiation between the board (solder mask, eps 0.9) and the walls it sees. The four M3 standoffs
  conduct from the board's chassis pads to the floor.
- Box -> cabinet air: the walls are one node (die-cast aluminum, k ~ 96 W/mK: in-wall gradients < 1 K); natural
  convection from each outside face (Churchill-Chu for vertical faces, Lloyd-Moran / Incropera for horizontal ones)
  plus radiation to surroundings at the cabinet-air temperature, and conduction to the cabinet's back panel when the
  box is bolted to it. Air properties at 85.5 kPa (Provo, ~1,400 m, standard atmosphere; est.).
- Comparisons: the same box painted (eps 0.9 outside), a plastic DIN-rail housing of the same size, and the open
  board on standoffs.

    python3 board_thermal.py            # out/thermal.json and out/fields_44C.npz, prints the tables (plots.py draws)
    python3 board_thermal.py validate   # the finite-volume solver against the analytic disk-on-a-fin solution
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import re
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.special import i0, i1, k0, k1

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[1]                                  # .../scan-controller
OUT, IMG = HERE / "out", HERE / "img"
sys.path.insert(0, str(SC / "kicad"))
sys.path.insert(0, str(HERE))
import design as D  # noqa: E402
from power_model import model as power_model  # noqa: E402

SIGMA = 5.670374e-8
GRID = 0.5                                            # mm
P_AIR = 85.5e3                                        # Pa: Provo (~1,400 m), standard atmosphere (est.)

# ---- board materials and stack (JLC04161H-7628, read from jlcpcb.com/impedance 2026-12-17) -------------------------
K_CU = 385.0                                          # W/mK, electrodeposited copper (published, 385-400)
K_FR4_XY = 0.8                                        # W/mK, 7628 glass-epoxy in-plane (published range 0.8-1.0)
K_FR4_Z = 0.3                                         # W/mK, through-plane (published 0.25-0.35)
T_BOARD = 1.6e-3
T_CU = {"F.Cu": 35e-6, "In1.Cu": 15.2e-6, "In2.Cu": 15.2e-6, "B.Cu": 35e-6}
# copper fraction per layer inside a domain, until the routed board exists (estimate: In1 = the domain's plane;
# F/In2/B = that domain's pour around the parts and tracks)
CU_FRACTION_EST = {"F.Cu": 0.55, "In1.Cu": 0.90, "In2.Cu": 0.75, "B.Cu": 0.65}
EPS_BOARD = 0.9                                       # solder mask (published 0.85-0.95)
# natural die-cast aluminum: roughened or lightly oxidized aluminum is 0.1-0.3 in IR thermometer makers' emissivity
# tables (published); 0.1, the low end and the value in enclosure/out/enclosure.json (est.), so the box runs warmest
EPS_NAT = 0.1

# ---- the enclosure: Hammond 1590D (Hammond drawing, via ../../enclosure/scan_enclosure.py; enclosure.json wins) ------
BOX = dict(model="Hammond 1590D", L=187.75, W=119.5, H=56.0, in_L=181.0, in_W=113.3, in_H=51.0, floor=2.5,
           standoff=8.0, k_wall=96.0, t_wall=3.0, source="Hammond 1590D drawing (data sheet) via scan_enclosure.py")
G_HOLE = 0.06            # W/K per mounting hole, board copper -> floor (est.: 0.11 pad->planes across the 0.3 mm
#                          clearance, 0.2 for an M3 x 8 brass hex standoff, ~1 each contact, in series)
G_PANEL = 0.5            # W/K, the 1590D's floor bolted flat to the cabinet's steel back panel (est.: contact
#                          ~2 W/K in series with ~0.8 W/K of panel spreading as a fin)

AMBIENTS = (25.0, 35.0, 44.0)
CASES = ("typical", "max")
CONFIGS = {
    "1590D_panel": dict(label="1590D, natural finish, bolted by its floor to a vertical steel panel (in the cabinet)", kind="box", orient="vertical",
                        eps_in=EPS_NAT, eps_out=EPS_NAT, k_wall=96.0, mount="panel"),
    "1590D_shelf": dict(label="1590D, natural finish, lying on a bench or shelf, lid up (P3; floor insulated)", kind="box", orient="horizontal",
                        eps_in=EPS_NAT, eps_out=EPS_NAT, k_wall=96.0, mount="shelf"),
    "1590D_painted_shelf": dict(label="1590D, painted outside, lying on a bench, lid up", kind="box", orient="horizontal",
                                eps_in=EPS_NAT, eps_out=0.90, k_wall=96.0, mount="shelf"),
    "plastic_din": dict(label="Plastic DIN-rail housing, same size", kind="box", orient="vertical", eps_in=0.9,
                        eps_out=0.9, k_wall=0.2, mount="din"),
    "open_panel": dict(label="Open board on standoffs on the back panel", kind="open", orient="vertical"),
}

# ---- ratings: ref -> (what, kind, psi_JB or rise model, limit C, source) ----------------------------------------------
# kind: "junction" T = T_board + P*psi (compare with TJ max); "ambient": the local temperature (the board under the
# part, which is hotter than the air next to it) against the part's ambient rating, plus its own rise where it has one;
# "life": the electrolytic; "derate": a resistor's derated power.
RATINGS = {
    "U1": ("LM5164 buck", "junction", 16.3, 150.0, "psi_JB 16.3 C/W, TJ <= 150 C (TI data sheet)"),
    "U22": ("78L05 (SOT-89), LASER 5 V", "junction", 15.0, 125.0,
            "psi_JB est. 15 C/W (TI LM78L SOT-89: 9.7, data sheet); TJ <= 125 C (data sheet class)"),
    "U30": ("AMS1117-3.3, HEAD 3.3 V", "junction", 15.0, 125.0, "theta_JC(tab) 15 C/W, TJ <= 125 C (data sheet)"),
    "U2": ("AMS1117-3.3, Ethernet option", "junction", 15.0, 125.0, "theta_JC(tab) 15 C/W, TJ <= 125 C (data sheet)"),
    "U26": ("OPA197 (0-10 V out)", "junction", 60.0, 125.0, "psi_JB est. 60 C/W (SOIC-8); -40..125 C (data sheet)"),
    "U27": ("UCC27517 gate driver", "junction", 50.0, 140.0, "psi_JB est. 50 C/W (SOT-23-5); TJ <= 140 C (data sheet)"),
    "D1": ("SS210 input diode", "junction", 20.0, 125.0, "psi est. 20 C/W (SMA); TJ <= 125 C (data sheet class)"),
    "A1": ("Pico 2 (RP2350)", "ambient", 20.0, 85.0,
           "Pico 2 data sheet: -20..+85 C including self-heating; RP2350 rise over the carrier est. 20 C/W"),
    "U33": ("SP3485EN (CLK driver)", "ambient", 0.0, 85.0, "EN grade: -40..+85 C ambient (data sheet)"),
    "PS1": ("B0505S-1WR3", "ambient", 0.0, 85.0,
            "-40..+105 C, full load to +85 C ambient (data sheet); case est. = board + 75 C/W x its loss"),
    "PS2": ("B0512S-1WR3", "ambient", 0.0, 85.0,
            "-40..+105 C, full load to +85 C ambient (data sheet); case est. = board + 75 C/W x its loss"),
    "U20": ("6N137 (gate opto)", "ambient", 0.0, 85.0, "-40..+85 C (data sheet)"),
    "U23": ("CA-IS3742 (LASER SPI)", "ambient", 0.0, 125.0, "-40..+125 C (data sheet)"),
    "U24": ("DAC8551", "ambient", 0.0, 105.0, "-40..+105 C (data sheet)"),
    "U41": ("EL357N (status in)", "ambient", 0.0, 110.0, "-55..+110 C (data sheet)"),
    "L1": ("33 uH inductor", "ambient", 0.0, 125.0, "-40..+125 C incl. self-heating (data sheet class)"),
    "J6": ("W5500 module (option)", "ambient", 0.0, 85.0, "W5500 -40..+85 C (data sheet)"),
    "C1": ("33 uF 100 V electrolytic", "life", 0.0, 105.0,
           "105 C rated; life 2000 h at 105 C (est.: the RVT2A330M1010 sheet was not reachable; 1000 h also shown)"),
    "R41": ("4.7 k 1206, status input", "derate", 0.0, 155.0, "0.25 W to 70 C, 0 at 155 C (1206 thick film, "
                                                               "data sheet class)"),
}


# =====================================================================================================================
# Air and correlations
# =====================================================================================================================
def air(T):
    """Dry air at P_AIR: k, nu, alpha, Pr (T in K; power-law fits to published tables, within ~1 % from 280-360 K)."""
    k = 0.02624 * (T / 300.0) ** 0.8
    mu = 1.846e-5 * (T / 300.0) ** 0.7
    rho = P_AIR / (287.05 * T)
    cp = 1007.0
    nu, alpha = mu / rho, k / (rho * cp)
    return k, nu, alpha, nu / alpha


def rayleigh(T1, T2, L):
    Tf = 0.5 * (T1 + T2)
    k, nu, al, Pr = air(Tf)
    return 9.81 / Tf * abs(T1 - T2) * L ** 3 / (nu * al), k, Pr


def h_vertical(Ts, Ta, H):
    """Vertical plate, Churchill & Chu laminar form (Ra < 1e9)."""
    Ra, k, Pr = rayleigh(Ts, Ta, H)
    Nu = 0.68 + 0.670 * Ra ** 0.25 / (1 + (0.492 / Pr) ** (9 / 16)) ** (4 / 9)
    return Nu * k / H


def h_up(Ts, Ta, A, P):
    """Hot face up (Lloyd & Moran; L = A/P)."""
    L = A / P
    Ra, k, _ = rayleigh(Ts, Ta, L)
    Nu = 0.54 * Ra ** 0.25 if Ra < 1e7 else 0.15 * Ra ** (1 / 3)
    return Nu * k / L


def h_down(Ts, Ta, A, P):
    """Hot face down (Incropera eq. 9.32, Nu = 0.52 Ra^1/5)."""
    L = A / P
    Ra, k, _ = rayleigh(Ts, Ta, L)
    return 0.52 * Ra ** 0.2 * k / L


def h_layer_from_below(Th, Tc, L):
    """Horizontal air layer heated from below: Hollands, Raithby & Konicek (1975)."""
    Ra, k, _ = rayleigh(Th, Tc, L)
    Nu = 1 + 1.44 * max(0.0, 1 - 1708 / max(Ra, 1e-9)) + max(0.0, (Ra / 5830) ** (1 / 3) - 1)
    return Nu * k / L, Nu, Ra


def h_layer_stable(Th, Tc, L):
    """Air layer heated from above (or under the board): conduction, Nu = 1."""
    k = air(0.5 * (Th + Tc))[0]
    return k / L, 1.0, rayleigh(Th, Tc, L)[0]


def h_layer_vertical(T1, T2, L, H):
    """Vertical air layer (Catton 1978, via Incropera eqs. 9.50-9.51), Nu >= 1."""
    Ra, k, Pr = rayleigh(T1, T2, L)
    x = Pr * Ra / (0.2 + Pr)
    A = H / L
    Nu = 0.18 * x ** 0.29 if A < 2 else 0.22 * x ** 0.28 * A ** -0.25
    return max(1.0, Nu) * k / L, max(1.0, Nu), Ra


def h_rad(T1, T2, eps):
    return eps * SIGMA * (T1 ** 2 + T2 ** 2) * (T1 + T2)


def eps_enclosed(e1, A1, e2, A2):
    """Effective emissivity, surface 1 (convex) inside enclosure surface 2."""
    return 1.0 / (1.0 / e1 + (A1 / A2) * (1.0 / e2 - 1.0))


# =====================================================================================================================
# Geometry, copper, sources
# =====================================================================================================================
def load_enclosure():
    b = dict(BOX)
    p = SC / "enclosure" / "out" / "enclosure.json"
    if p.exists():
        e = json.load(open(p))
        o, i = e.get("outside_mm", {}), e.get("inside_mm", {})
        b.update(L=o.get("L", b["L"]), W=o.get("W", b["W"]), H=o.get("H", b["H"]))
        if "L_rim" in i:
            b["in_L"] = 0.5 * (i["L_floor"] + i["L_rim"])
            b["in_W"] = 0.5 * (i["W_floor"] + i["W_rim"])
        b["in_H"] = i.get("H", b["in_H"])
        b["standoff"] = e.get("board", {}).get("standoff", b["standoff"])
        b["floor"] = e.get("wall_mm", {}).get("floor", b["floor"])
        b["source"] = "enclosure/out/enclosure.json (Hammond drawing and the enclosure CAD)"
        th, bd = e.get("thermal", {}), e.get("board", {})
        if "lid_underside_z" in th and "top_z" in bd:
            b["gap_top"] = th["lid_underside_z"] - bd["top_z"]          # board top to the lid's underside
            b["gap_bot"] = bd["bottom_z"] - b["floor"]                  # board bottom to the floor's top
            return b
    b["gap_top"] = b["in_H"] - b["standoff"] - T_BOARD * 1e3
    b["gap_bot"] = b["standoff"]
    return b


class Board:
    def __init__(self, grid=GRID):
        self.dx = grid
        self.nx, self.ny = int(round(D.BOARD_W / grid)), int(round(D.BOARD_H / grid))
        xc = (np.arange(self.nx) + 0.5) * grid
        yc = (np.arange(self.ny) + 0.5) * grid
        self.X, self.Y = np.meshgrid(xc, yc)                 # KiCad frame: +y down
        n = D.NOTCH
        self.active = ~((self.X - n["cx"]) ** 2 + (self.Y - n["cy"]) ** 2 < n["r"] ** 2)
        self.cu, self.cu_source = self.copper()
        self.Gs = self.sheet_conductance()

    def domain_mask(self):
        m = np.zeros_like(self.X, bool)
        for _, (_, rects) in D.DOMAINS.items():
            for (x0, y0, x1, y1) in rects:
                m |= (self.X >= x0) & (self.X <= x1) & (self.Y >= y0) & (self.Y <= y1)
        return m

    def copper(self):
        """Copper fraction per layer on the grid, from the routed board: out/copper_raster.npz (copper_raster.py, which
        stores the board file's sha256 and its track and via counts), else ../si/out/copper_raster.npz (made by
        ../si/extract_board.py, counts in its board_summary.json). A raster is used when its board hash matches, or
        when the board's track and via counts still match (a re-save that touched only silkscreen or text; file times
        are not used, since a git checkout sets them arbitrarily). Otherwise the per-domain estimate, flagged in
        thermal.json and on the console."""
        routed = SC / "kicad" / "scan-controller.kicad_pcb"
        txt = routed.read_bytes() if routed.exists() else b""
        sha = hashlib.sha256(txt).hexdigest()
        n_seg = len(re.findall(rb"\n\t\(segment\b", txt)) + len(re.findall(rb"\n\t\(arc\b", txt))
        n_via = len(re.findall(rb"\n\t\(via\b", txt))
        for ras in (HERE / "out" / "copper_raster.npz", HERE.parent / "si" / "out" / "copper_raster.npz"):
            if not (ras.exists() and txt):
                continue
            z = np.load(ras)
            if "board_sha256" in z.files:
                exact = str(z["board_sha256"]) == sha
                counts = (int(z["n_tracks"]), int(z["n_vias"]))
            else:
                bs_p = ras.parent / "board_summary.json"
                if not bs_p.exists():
                    continue
                bs = json.load(open(bs_p))
                exact, counts = False, (bs["n_tracks"] + bs.get("n_arcs", 0), bs["n_vias"])
            if not (exact or counts == (n_seg, n_via)):
                continue
            f = int(round(self.dx / float(z["grid"])))
            if f >= 1 and z["F.Cu"].shape == (self.ny * f, self.nx * f):
                cu = {k: (z[k].astype(float) / 255.0).reshape(self.ny, f, self.nx, f).mean(axis=(1, 3)) for k in T_CU}
                how = "same file (sha256)" if exact else f"same track and via counts ({n_seg}, {n_via})"
                return cu, (f"routed board ({routed.name}), copper rasterized at {float(z['grid'])} mm by "
                            f"{ras.relative_to(HERE.parent)}; matched: {how}")
        print("WARNING: no copper raster matches the routed board; using the per-domain estimate "
              "(run copper_raster.py with the system python)", flush=True)
        m = self.domain_mask()
        cu = {k: np.where(m, f, 0.0) for k, f in CU_FRACTION_EST.items()}
        for (hx, hy) in D.HOLES:                       # chassis pads: not part of any domain's copper
            r = np.hypot(self.X - hx, self.Y - hy)
            for k in cu:
                cu[k][r < 3.3] = 0.0
        return cu, "estimate per domain (F 0.55, In1 0.90, In2 0.75, B 0.65; 0 in the barriers)"

    def sheet_conductance(self):
        g = K_FR4_XY * (T_BOARD - sum(T_CU.values()))
        for k, t in T_CU.items():
            g = g + K_CU * t * self.cu[k]
        return g                                        # W/K per square

    def cells_in(self, x0, y0, x1, y1):
        m = (self.X >= x0) & (self.X <= x1) & (self.Y >= y0) & (self.Y <= y1) & self.active
        if not m.any():                                 # a tiny part: the nearest cell
            cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            d = np.hypot(self.X - cx, self.Y - cy) + (~self.active) * 1e9
            m = d == d.min()
        return m

    def hole_cells(self, hx, hy):
        r = np.hypot(self.X - hx, self.Y - hy)
        return (r >= 3.3) & (r < 4.3) & self.active


def placement():
    """Part positions and courtyards: design/board_spec.json (exported from the routed board), else the placer's
    kicad/out/placement.json."""
    cands = [(SC / "design" / "board_spec.json", "design/board_spec.json (from the routed board)"),
             (SC / "kicad" / "out" / "placement.json", "kicad/out/placement.json (the placer's output)")]
    cands = sorted([c for c in cands if c[0].exists()], key=lambda c: -c[0].stat().st_mtime)   # the newer first
    for p, label in cands:
        if p.exists():
            d = json.load(open(p))
            parts = {q["ref"]: q for q in d.get("parts", []) if "bbox" in q}
            if parts:
                return parts, label
    raise SystemExit("no part placement yet")


# parts that straddle the horizontal barrier put their heat into their pads on each side, never into the barrier:
# the fraction on the isolated side (y > BAR_H); estimates from where each part dissipates
SIDE_SPLIT = {"PS1": 0.5, "PS2": 0.5,                     # module: oscillator + transformer + rectifiers, est. even
              "U20": 0.9, "U21": 0.9,                     # 6N137: the output side's 5 V supply dominates
              "U23": 0.5, "U31": 0.5, "U32": 0.5,         # CA-IS37xx: both sides' supply currents, est. even
              "U41": 0.9, "U42": 0.9, "U43": 0.9, "U44": 0.9}   # EL357N: the LED on the FIELD side


def barrier_mask(board):
    hw = D.BAR_HW
    m = np.abs(board.Y - D.BAR_H) < hw
    for x in D.BAR_X.values():
        m |= (np.abs(board.X - x) < hw) & (board.Y > D.BAR_H - hw)
    return m


def heat_cells(board, ref, bbox, bar):
    """The cells a part's heat enters, with weights summing to 1."""
    cells = board.cells_in(*bbox)
    w = np.zeros_like(board.X)
    off = cells & ~bar
    if not off.any():
        off = cells
    lo, hi = off & (board.Y > D.BAR_H), off & (board.Y < D.BAR_H)
    if lo.any() and hi.any() and (cells & bar).any():
        f = SIDE_SPLIT.get(ref, 0.5)
        w[lo] = f / lo.sum()
        w[hi] = (1 - f) / hi.sum()
    else:
        w[off] = 1.0 / off.sum()
    return w


def power_map(board, case, parts):
    m = power_model(case)
    q = np.zeros_like(board.X)
    missing = []
    bar = barrier_mask(board)
    for ref, w in m["parts_W"].items():
        if ref not in parts:
            missing.append(ref)
            continue
        q += w * heat_cells(board, ref, parts[ref]["bbox"], bar)
    return q, m, missing


# =====================================================================================================================
# Solver
# =====================================================================================================================
def laplacian(board):
    """Board conduction matrix (W/K) over the active cells; square cells, so G = harmonic-mean sheet conductance."""
    act, Gs = board.active, board.Gs
    idx = -np.ones(act.shape, int)
    idx[act] = np.arange(act.sum())
    rows, cols, vals = [], [], []
    for (a, b) in (((slice(None), slice(None, -1)), (slice(None), slice(1, None))),
                   ((slice(None, -1), slice(None)), (slice(1, None), slice(None)))):
        both = act[a] & act[b]
        g = (2 * Gs[a] * Gs[b] / (Gs[a] + Gs[b] + 1e-30))[both]
        i, j = idx[a][both], idx[b][both]
        rows += [i, j, i, j]
        cols += [i, j, j, i]
        vals += [g, g, -g, -g]
    n = int(act.sum())
    return sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)), idx


def box_faces(B, orient):
    """Outside faces of the box: list of (name, kind, area m2, H or (A, P)) for convection; the floor is handled by
    the mount."""
    L, W, H = B["L"] * 1e-3, B["W"] * 1e-3, B["H"] * 1e-3
    if orient == "horizontal":                                # on a shelf: lid up, floor on the shelf
        return [("lid (up)", "up", L * W, (L * W, 2 * (L + W))),
                ("long sides", "vert", 2 * L * H, H), ("short sides", "vert", 2 * W * H, H)]
    # on the back panel, connector edge down: lid faces into the cabinet; the long sides are top and bottom
    return [("lid (front)", "vert", L * W, W), ("short sides", "vert", 2 * W * H, W),
            ("top side", "up", L * H, (L * H, 2 * (L + H))), ("bottom side", "down", L * H, (L * H, 2 * (L + H)))]


def solve(board, Lmat, idx, q, cfg, T_amb_C, B, holes=True, h_scale=1.0, g_hole=G_HOLE, g_panel=G_PANEL, tol=1e-3):
    """Steady state. Returns the board field (C), node temperatures and the heat-flow split."""
    act = board.active
    n = Lmat.shape[0]
    dA = (board.dx * 1e-3) ** 2
    qv = q[act]
    Ta = T_amb_C + 273.15
    A_face = act.sum() * dA                                    # one face of the board, m2
    hole_sets = [board.hole_cells(hx, hy)[act] for (hx, hy) in D.HOLES] if holes else []
    T = np.full(n, Ta + 15.0)
    Tw = Ta + 8.0
    in_area = 2 * (B["in_L"] * B["in_W"] + B["in_L"] * B["in_H"] + B["in_W"] * B["in_H"]) * 1e-6
    A_top_view = B["in_L"] * B["in_W"] * 1e-6 + 2 * (B["in_L"] + B["in_W"]) * B["gap_top"] * 1e-6
    A_bot_view = B["in_L"] * B["in_W"] * 1e-6 + 2 * (B["in_L"] + B["in_W"]) * B["gap_bot"] * 1e-6
    info = {}
    for it in range(60):
        Tm = float(np.mean(T))
        if cfg["kind"] == "box":
            gt, gb = B["gap_top"] * 1e-3, B["gap_bot"] * 1e-3
            if cfg["orient"] == "horizontal":
                ht, Nut, Rat = h_layer_from_below(Tm, Tw, gt)
                hb, Nub, Rab = h_layer_stable(Tm, Tw, gb)
            else:
                Hb = D.BOARD_H * 1e-3
                ht, Nut, Rat = h_layer_vertical(Tm, Tw, gt, Hb)
                hb, Nub, Rab = h_layer_vertical(Tm, Tw, gb, Hb)
            ht, hb = ht * h_scale, hb * h_scale
            et = eps_enclosed(EPS_BOARD, A_face, cfg["eps_in"], A_top_view)
            eb = eps_enclosed(EPS_BOARD, A_face, cfg["eps_in"], A_bot_view)
            g_cell = (ht + hb + h_rad(T, Tw, et) + h_rad(T, Tw, eb)) * dA          # W/K per cell, board -> wall
            # wall -> outside
            Two = Tw
            G_out, parts_out = 0.0, {}
            for name, kind, A, geo in box_faces(B, cfg["orient"]):
                if kind == "vert":
                    hc = h_vertical(Two, Ta, geo)
                elif kind == "up":
                    hc = h_up(Two, Ta, *geo)
                else:
                    hc = h_down(Two, Ta, *geo)
                hr = h_rad(Two, Ta, cfg["eps_out"])
                G_out += (hc * h_scale + hr) * A
                parts_out[name] = dict(A_m2=A, h_conv=hc * h_scale, h_rad=hr)
            if cfg["mount"] == "panel":
                G_out += g_panel
                parts_out["floor to panel"] = dict(G_W_per_K=g_panel)
            elif cfg["mount"] == "din":                          # back face 8 mm off the panel: conduction + rad.
                A = B["L"] * B["W"] * 1e-6
                kg = air(0.5 * (Two + Ta))[0] / 8e-3
                hr = h_rad(Two, Ta, eps_enclosed(cfg["eps_out"], A, 0.5, 10 * A))
                G_out += (kg + hr) * A
                parts_out["back face to panel"] = dict(A_m2=A, h_gap=kg, h_rad=hr)
            G_wall = cfg["k_wall"] * in_area / (BOX["t_wall"] * 1e-3)
            # linear system: board cells, wall inner node (n), wall outer node (n+1)
            G_hole_vec = np.zeros(n)
            for hs in hole_sets:
                G_hole_vec[hs] += g_hole / hs.sum()
            gc = g_cell + G_hole_vec
            Gser = 1.0 / (1.0 / G_wall + 1.0 / G_out)              # wall inner -> ambient through the wall
            A = sp.bmat([[Lmat + sp.diags(gc), -sp.csr_matrix(gc).T],
                         [-sp.csr_matrix(gc), sp.csr_matrix([[gc.sum() + Gser]])]], format="csc")
            rhs = np.concatenate([qv, [Gser * Ta]])
            sol = spla.spsolve(A, rhs)
            Tn, Tw_new = sol[:n], sol[n]
            Two = Tw_new - (Tw_new - Ta) * Gser / G_wall
            info = dict(h_top=ht, Nu_top=Nut, Ra_top=Rat, h_bot=hb, Nu_bot=Nub, Ra_bot=Rab, eps_eff_top=et,
                        eps_eff_bot=eb, G_out_W_per_K=G_out, G_wall_W_per_K=G_wall, outside=parts_out,
                        T_wall_out_C=Two - 273.15)
            Q_holes = float(np.sum(G_hole_vec * (Tn - Tw_new)))
            Q_board_to_wall = float(np.sum(gc * (Tn - Tw_new)))
            info.update(Q_holes_W=Q_holes, Q_board_to_wall_W=Q_board_to_wall,
                        Q_wall_to_amb_W=float(Gser * (Tw_new - Ta)))
        else:                                                    # open board, vertical, back 8 mm off the panel
            H = D.BOARD_H * 1e-3
            hf = h_vertical(Tm, Ta, H) * h_scale
            kg = air(0.5 * (Tm + Ta))[0] / (BOX["standoff"] * 1e-3) * h_scale
            g_cell = (hf + kg + h_rad(T, Ta, EPS_BOARD) + h_rad(T, Ta, eps_enclosed(EPS_BOARD, 1, 0.5, 10))) * dA
            G_hole_vec = np.zeros(n)
            for hs in hole_sets:
                G_hole_vec[hs] += g_hole / hs.sum()
            gc = g_cell + G_hole_vec
            A = (Lmat + sp.diags(gc)).tocsc()
            Tn = spla.spsolve(A, qv + gc * Ta)
            Tw_new = Ta
            info = dict(h_front=hf, h_back_gap=kg, Q_holes_W=float(np.sum(G_hole_vec * (Tn - Ta))),
                        Q_board_to_amb_W=float(np.sum(gc * (Tn - Ta))))
        dT = max(float(np.max(np.abs(Tn - T))), abs(Tw_new - Tw))
        T = 0.5 * T + 0.5 * Tn if it < 3 else Tn
        Tw = 0.5 * Tw + 0.5 * Tw_new if it < 3 else Tw_new
        if dT < tol and it > 3:
            break
    field = np.full(act.shape, np.nan)
    field[act] = T - 273.15
    Q = float(qv.sum())
    bal = info.get("Q_board_to_wall_W", info.get("Q_board_to_amb_W", 0.0))
    info.update(iterations=it + 1, P_W=Q, energy_balance_error=abs(bal - Q) / max(Q, 1e-9),
                T_wall_C=Tw - 273.15, T_board_mean_C=float(np.nanmean(field)), T_board_max_C=float(np.nanmax(field)))
    if cfg["kind"] == "box":
        info["T_air_core_C_est"] = 0.5 * (info["T_board_mean_C"] + info["T_wall_C"])
    return field, info


def part_temps(board, field, m, parts, cfg):
    """Each rated part's temperature and margin."""
    res = {}
    for ref, (what, kind, psi, lim, src) in RATINGS.items():
        if ref not in parts or (ref in ("U2", "J6") and ref not in m["parts_W"]):
            continue
        b = parts[ref]["bbox"]
        cells = board.cells_in(*b)
        if (cells & ~barrier_mask(board)).any():
            cells = cells & ~barrier_mask(board)                # its pads, not the barrier under its body
        Tb = float(np.nanmean(field[cells]))
        Tbmax = float(np.nanmax(field[cells]))
        P = m["parts_W"].get(ref, 0.0)
        r = dict(what=what, kind=kind, P_W=P, T_board_C=Tb, limit_C=lim, source=src)
        if kind == "junction":
            r["T_C"] = Tbmax + P * psi
        elif kind == "ambient":
            r["T_C"] = Tbmax + P * psi                          # the board under it stands in for its ambient
            if ref in ("PS1", "PS2"):
                r["T_case_C_est"] = Tbmax + 75.0 * P
        elif kind == "life":
            T = Tbmax + 1.0                                     # ripple self-heating est. <= 1 K (bulk input cap)
            r["T_C"] = T
            r["life_h_L0_2000"] = 2000.0 * 2 ** ((105.0 - T) / 10.0)
            r["life_h_L0_1000"] = 1000.0 * 2 ** ((105.0 - T) / 10.0)
            r["life_years_L0_2000"] = r["life_h_L0_2000"] / 8766.0
        elif kind == "derate":
            P4 = max(m["parts_W"].get(k, 0.0) for k in ("R41", "R42", "R43", "R44"))
            T = Tbmax + P4 * 220.0                              # 1206 hot-spot rise est. 220 C/W
            rated = 0.25 if Tbmax <= 70 else 0.25 * max(0.0, (155 - Tbmax) / 85.0)
            r.update(T_C=T, P_W=P4, P_rated_at_T_W=rated, load_fraction=P4 / rated if rated else float("inf"))
        r["margin_K"] = lim - r["T_C"]
        res[ref] = r
    return res


# =====================================================================================================================
# Validation: disk source on an infinite two-sided fin (analytic) vs this solver
# =====================================================================================================================
def validate():
    class Flat:
        pass
    g = 1.0                                                     # mm grid
    N = 301
    b = Flat()
    b.dx = g
    xc = (np.arange(N) - N // 2) * g
    b.X, b.Y = np.meshgrid(xc, xc)
    b.active = np.ones_like(b.X, bool)
    Gs = 0.028                                                  # W/K per square (a 4-layer board, est.)
    b.Gs = np.full(b.X.shape, Gs)
    h = 10.0                                                    # W/m2K on each face
    a = 3.0                                                     # mm, source radius
    P = 1.0
    r = np.hypot(b.X, b.Y)
    src = r <= a
    q = np.where(src, P / src.sum(), 0.0)
    Lm, _ = laplacian(b)
    dA = (g * 1e-3) ** 2
    T = spla.spsolve((Lm + sp.diags(np.full(Lm.shape[0], 2 * h * dA))).tocsc(), q.ravel()).reshape(b.X.shape)
    lam = math.sqrt(Gs / (2 * h))                               # m
    a_eff = math.sqrt(src.sum() * dA / math.pi)                 # the rasterized disk's equivalent radius
    qf = P / (math.pi * a_eff ** 2)
    rows = []
    for rr in (0.0, 2.0, 5.0, 10.0, 20.0, 40.0, 80.0):
        x = rr * 1e-3
        if x <= a_eff:
            Ta = qf / (2 * h) * (1 - (a_eff / lam) * k1(a_eff / lam) * i0(x / lam))
        else:
            Ta = qf / (2 * h) * (a_eff / lam) * i1(a_eff / lam) * k0(x / lam)
        j = N // 2 + int(round(rr / g))
        rows.append(dict(r_mm=rr, T_fv=float(T[N // 2, j]), T_analytic=float(Ta),
                         err_pct=float(100 * (T[N // 2, j] - Ta) / Ta)))
    res = dict(case="1 W on a 3 mm disk, Gs 0.028 W/K/sq, h 10 W/m2K each face, 301 x 301 mm plate, 1 mm grid",
               lambda_mm=lam * 1e3, rows=rows, label="simulated vs analytic (Bessel-function fin solution)")
    print(json.dumps(res, indent=1))
    return res


# =====================================================================================================================
# Main
# =====================================================================================================================
FIELDS = {}


def sweep(grid, B, parts):
    board = Board(grid)
    Lmat, idx = laplacian(board)
    results = {}
    for case in CASES:
        q, m, missing = power_map(board, case, parts)
        if missing:
            print("parts without a placement:", missing)
        for key, cfg in CONFIGS.items():
            for Ta in AMBIENTS:
                f, info = solve(board, Lmat, idx, q, cfg, Ta, B)
                pt = part_temps(board, f, m, parts, cfg)
                rated = {k: v for k, v in pt.items() if v["kind"] in ("junction", "ambient")}
                worst = min(rated.items(), key=lambda kv: kv[1]["margin_K"])
                results.setdefault(key, {}).setdefault(case, {})[f"{Ta:.0f}C"] = dict(
                    **info, parts=pt, worst_part=worst[0], worst_margin_K=worst[1]["margin_K"])
                if Ta == 44.0:
                    FIELDS[f"{key}__{case}"] = f.astype(np.float32)
                print(f"{case:8s} {key:20s} {Ta:4.0f} C: board max {info['T_board_max_C']:5.1f}, mean "
                      f"{info['T_board_mean_C']:5.1f}, wall {info['T_wall_C']:5.1f} C; worst {worst[0]} "
                      f"{worst[1]['T_C']:5.1f} C (limit {worst[1]['limit_C']:.0f}); it {info['iterations']}, "
                      f"bal {info['energy_balance_error']:.1e}", flush=True)
    return board, Lmat, idx, results


def sensitivities(board, Lmat, idx, B, parts):
    sens = {}
    base_cfg = CONFIGS["1590D_shelf"]
    q, m, _ = power_map(board, "max", parts)

    def rec(name, cfg, qm=None, **kw):
        qq, mm = qm if qm else (q, m)
        f, info = solve(board, Lmat, idx, qq, cfg, 44.0, B, **kw)
        pt = part_temps(board, f, mm, parts, cfg)
        sens[name] = dict(P_W=info["P_W"], T_board_max_C=info["T_board_max_C"], T_board_mean_C=info["T_board_mean_C"],
                          T_wall_C=info["T_wall_C"], T_U22_C=pt["U22"]["T_C"], T_A1_C=pt["A1"]["T_C"],
                          T_U20_C=pt["U20"]["T_C"], T_PS2_C=pt["PS2"]["T_C"], T_C1_C=pt["C1"]["T_C"])
    rec("baseline (1590D on a shelf)", base_cfg)
    rec("convection x0.7", base_cfg, h_scale=0.7)
    rec("convection x1.3", base_cfg, h_scale=1.3)
    rec("no standoff path", base_cfg, holes=False)
    rec("standoff path x2", base_cfg, g_hole=2 * G_HOLE)
    rec("walls eps 0.2", dict(base_cfg, eps_in=0.2, eps_out=0.2))
    rec("walls eps 0.3", dict(base_cfg, eps_in=0.3, eps_out=0.3))
    rec("painted inside and out (eps 0.9)", dict(base_cfg, eps_in=0.9, eps_out=0.9))
    rec("1590D on the panel, contact 0 W/K", CONFIGS["1590D_panel"], g_panel=0.0)
    rec("1590D on the panel, contact 0.5 W/K (baseline)", CONFIGS["1590D_panel"])
    rec("1590D on the panel, contact 1 W/K", CONFIGS["1590D_panel"], g_panel=1.0)
    q2, m2, _ = power_map(board, "max_noeth", parts)
    rec("max load without the W5500 option (default build), 1590D on a shelf", base_cfg, qm=(q2, m2))
    return sens


def run():
    B = load_enclosure()
    parts, place_src = placement()
    board, Lmat, idx, results = sweep(GRID, B, parts)              # the sweep on the 0.5 mm grid
    sens = sensitivities(board, Lmat, idx, B, parts)
    print(json.dumps(sens, indent=1))
    # the maps at 44 C, and a grid check against a 1 mm grid
    fine = Board(1.0)
    Lf, idf = laplacian(fine)
    fields, gridcheck = FIELDS, {}
    for key in ("1590D_panel", "1590D_shelf"):
        for case in CASES:
            q, m, _ = power_map(fine, case, parts)
            f, info = solve(fine, Lf, idf, q, CONFIGS[key], 44.0, B)
            pt = part_temps(fine, f, m, parts, CONFIGS[key])
            c = results[key][case]["44C"]
            gridcheck[f"{key}__{case}"] = dict(
                board_max_1mm=info["T_board_max_C"], board_max_05mm=c["T_board_max_C"],
                U22_1mm=pt["U22"]["T_C"], U22_05mm=c["parts"]["U22"]["T_C"])
    print(json.dumps(gridcheck, indent=1))
    out = dict(
        label="simulated (2D finite-volume board + lumped enclosure network); inputs labeled in board_thermal.py",
        enclosure=B, placement=place_src, copper=board.cu_source, grid_mm=dict(sweep_and_maps=GRID, check=1.0),
        ambient_sources=dict(
            upper_44C=["desktop-lpbf/analysis/optics/back-reflection/README.md, Short answer and section 10.5: box air "
                       "up to 44 C with the fan if all the stray light heats it (an upper bound)",
                       "desktop-lpbf/fast-track/cad/out/electrical.json, FT-1: cabinet 139 W, +20.4 K over the room "
                       "with every heater on (IEC 60890-style 5.5 W/m2K, no fan): 44 C at a 23.6 C room"],
            also=[25.0, 35.0]),
        configs={k: v["label"] for k, v in CONFIGS.items()}, results=results, sensitivity_44C_max=sens,
        grid_check_1mm_vs_05mm=gridcheck, power={c: power_model(c)["total_W"] for c in CASES + ("max_noeth",)},
    )
    OUT.mkdir(exist_ok=True)
    (OUT / "thermal.json").write_text(json.dumps(out, indent=1, default=float))
    np.savez_compressed(OUT / "fields_44C.npz", grid=GRID, **fields)
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "validate":
        OUT.mkdir(exist_ok=True)
        (OUT / "validation.json").write_text(json.dumps(validate(), indent=1))
    else:
        run()
