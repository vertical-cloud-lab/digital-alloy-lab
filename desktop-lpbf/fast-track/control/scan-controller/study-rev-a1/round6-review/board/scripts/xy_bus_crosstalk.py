"""Crosstalk on the logic-side XY2-100 bus on In2, solved a second way (this review's own code).

    python3 xy_bus_crosstalk.py WORKDIR

The round's own model (sim/si) treats the bus pair by pair. Here: three 0.2 mm tracks side by side with 0.152 mm
gaps on In2, the middle one the victim and both neighbors switching together.

1. Field solution. Finite differences on the cross-section, JLCPCB's JLC04161H-7628 stack as the order form names it:
   bottom pour, 0.21 prepreg, In2 track 0.015 thick, 1.065 core, In1 plane; relative permittivity 4.5 throughout.
   Solved twice: with the bottom pour under the tracks, and without it (prepreg, then air). Capacitance matrix from
   the charges; inductance matrix from the same solution in air.
2. Time domain. ngspice, each line as 1 mm lumped sections with the solved matrices: 140 mm from the Pico to the
   isolator, coupled over the measured side-by-side lengths (centered on the line, assumed), the bottom pour
   missing under 17 % of the coupled length (measured: out/return_paths.txt). Drivers: 3.3 V steps through 30 ohm
   (assumed); receivers 3 pF (assumed). Edges of 1 ns and 2.5 ns (assumed; the Pico's are not in its data sheet).
3. The clock's own edge with both neighbors switching the other way: is it still one clean edge at the isolator?
"""
import re
import subprocess
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

EPS0 = 8.8541878128e-12
MU0 = 4e-7 * np.pi
ER = 4.5
W, GAP, T = 0.200, 0.152, 0.015          # track width, gap, thickness, mm
H_PP, H_CORE = 0.21, 1.065               # prepreg under In2, core over it, mm
DX, DY = 0.008, 0.005                    # grid, mm


def solve(pour):
    """Maxwell capacitance matrices (F/m) with the dielectric and in air, for three tracks."""
    half = 3.0
    nx = int(round(2 * half / DX)) + 1
    y_bot = 0.0 if pour else -3.0
    y_trk0 = H_PP - T
    y_top = H_PP + H_CORE
    # rows: a finer grid near the tracks would be better; a uniform one is enough at this size
    ys = np.arange(y_bot, y_top + DY / 2, DY)
    ny = len(ys)
    xs = np.linspace(-half, half, nx)
    X, Y = np.meshgrid(xs, ys)
    cond = np.zeros((ny, nx), dtype=int)   # 0 free, 1..3 tracks, 9 ground
    cond[0, :] = 9
    cond[-1, :] = 9
    cond[:, 0] = 9
    cond[:, -1] = 9
    centers = (-(W + GAP), 0.0, W + GAP)
    for k, c in enumerate(centers, start=1):
        m = (np.abs(X - c) <= W / 2 + 1e-9) & (Y >= y_trk0 - 1e-9) & (Y <= H_PP + 1e-9)
        cond[m] = k
    out = []
    for diel in (True, False):
        eps = np.ones((ny, nx))
        if diel:
            eps[Y >= (0.0 if not pour else -1)] = ER   # board material from the bottom copper level upward
            if not pour:
                eps[Y < 0.0] = 1.0                      # air under the board
        # face permittivities
        ex = 0.5 * (eps[:, 1:] + eps[:, :-1])
        ey = 0.5 * (eps[1:, :] + eps[:-1, :])
        idx = -np.ones((ny, nx), dtype=int)
        free = cond == 0
        idx[free] = np.arange(free.sum())
        n = int(free.sum())
        Cm = np.zeros((3, 3))
        for drive in (1, 2, 3):
            rows, cols, vals = [], [], []
            b = np.zeros(n)
            jj, ii = np.nonzero(free)
            diag = np.zeros(n)
            for dj, di, face, d1, d2 in ((0, 1, "x+", DY, DX), (0, -1, "x-", DY, DX), (1, 0, "y+", DX, DY), (-1, 0, "y-", DX, DY)):
                j2, i2 = jj + dj, ii + di
                if face == "x+":
                    e = ex[jj, ii]
                elif face == "x-":
                    e = ex[jj, ii - 1]
                elif face == "y+":
                    e = ey[jj, ii]
                else:
                    e = ey[jj - 1, ii]
                g = e * d1 / d2
                me = idx[jj, ii]
                diag[me] += g
                c2 = cond[j2, i2]
                isfree = c2 == 0
                rows.append(me[isfree])
                cols.append(idx[j2[isfree], i2[isfree]])
                vals.append(-g[isfree])
                drv = c2 == drive
                np.add.at(b, me[drv], g[drv])
            rows.append(np.arange(n))
            cols.append(np.arange(n))
            vals.append(diag)
            A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
            v = spl.spsolve(A.tocsc(), b)
            V = np.zeros((ny, nx))
            V[free] = v
            V[cond == drive] = 1.0
            # charge on each track: flux through the faces around its cells
            for k in (1, 2, 3):
                q = 0.0
                jk, ik = np.nonzero(cond == k)
                for dj, di, face, d1, d2 in ((0, 1, "x+", DY, DX), (0, -1, "x-", DY, DX), (1, 0, "y+", DX, DY), (-1, 0, "y-", DX, DY)):
                    j2, i2 = jk + dj, ik + di
                    if face == "x+":
                        e = ex[jk, ik]
                    elif face == "x-":
                        e = ex[jk, ik - 1]
                    elif face == "y+":
                        e = ey[jk, ik]
                    else:
                        e = ey[jk - 1, ik]
                    outside = cond[j2, i2] != k
                    q += float(np.sum(e[outside] * (V[jk, ik][outside] - V[j2, i2][outside]) * d1 / d2))
                Cm[k - 1, drive - 1] = EPS0 * q
        out.append(Cm.copy())
    C, C0 = out
    L = MU0 * EPS0 * np.linalg.inv(C0)
    return C, L


def describe(name, C, L):
    z0 = np.sqrt(L[1, 1] / C[1, 1])
    kc = -C[0, 1] / C[1, 1]
    kl = L[0, 1] / L[1, 1]
    print(f"{name}: middle track C {C[1, 1] * 1e12:.1f} pF/m, L {L[1, 1] * 1e9:.0f} nH/m, Z0 {z0:.1f} ohm, "
          f"to a neighbor: C {-C[0, 1] * 1e12:.1f} pF/m ({100 * kc:.1f} %), L {L[0, 1] * 1e9:.0f} nH/m ({100 * kl:.1f} %), "
          f"backward coupling (kc + kl)/4 = {100 * (kc + kl) / 4:.1f} %; outer to outer C {-C[0, 2] * 1e12:.2f} pF/m")


def netlist(Cp, Lp, Cn, Ln, len_a, len_b, total_mm, tr_ns, victim_rx_near=False, victim_switches=False,
            frac_nopour=0.17, rs=30.0, cl=3e-12, sec_mm=1.0):
    """Three lines a, v, b. a runs beside v for len_a mm and b beside v for len_b mm (0: b absent), both runs
    centered on the line. Aggressors rise at 1 ns; the victim is held low, or falls at the same moment."""
    nsec = int(round(total_mm / sec_mm))
    d = sec_mm * 1e-3
    na, nb = int(round(len_a / sec_mm)), int(round(len_b / sec_mm))
    sa, sb = (nsec - na) // 2, (nsec - nb) // 2
    nno = int(round(frac_nopour * max(na, nb)))
    first = min(sa, sb) if nb else sa
    lines = ["* xy bus crosstalk"]
    names = ("a", "v", "b")
    for s in range(nsec):
        ca = sa <= s < sa + na
        cb = nb > 0 and sb <= s < sb + nb
        nopour = (ca or cb) and (s - first) < nno
        C, L = (Cn, Ln) if nopour else (Cp, Lp)
        pairs = []
        if ca:
            pairs.append((0, 1))
        if cb:
            pairs.append((1, 2))
        if ca and cb:
            pairs.append((0, 2))
        for k, nm in enumerate(names):
            lines.append(f"L{nm}{s} {nm}{s} {nm}{s + 1} {L[k, k] * d:.6e}")
            cmut = sum(-C[a, b] * d for (a, b) in pairs if k in (a, b))
            lines.append(f"C{nm}{s} {nm}{s + 1} 0 {C[k, k] * d - cmut:.6e}")
        for (k, m) in pairs:
            lines.append(f"K{names[k]}{names[m]}{s} L{names[k]}{s} L{names[m]}{s} {L[k, m] / np.sqrt(L[k, k] * L[m, m]):.6f}")
            lines.append(f"Cm{names[k]}{names[m]}{s} {names[k]}{s + 1} {names[m]}{s + 1} {-C[k, m] * d:.6e}")
    for nm, on in (("a", True), ("b", nb > 0)):
        lines.append(f"V{nm} s{nm} 0 " + (f"PULSE(0 3.3 1n {tr_ns}n {tr_ns}n 40n 100n)" if on else "0"))
        lines.append(f"R{nm} s{nm} {nm}0 {rs}")
        lines.append(f"Cl{nm} {nm}{nsec} 0 {cl:.3e}")
    if victim_rx_near:      # victim driven (held low) at the far end, received at the near end
        lines.append(f"Rv v{nsec} 0 {rs}")
        lines.append(f"Clv v0 0 {cl:.3e}")
        probe = "v(v0)"
    else:
        lines.append("Vv sv 0 " + (f"PULSE(3.3 0 1n {tr_ns}n {tr_ns}n 40n 100n)" if victim_switches else "0"))
        lines.append(f"Rv sv v0 {rs}")
        lines.append(f"Clv v{nsec} 0 {cl:.3e}")
        probe = f"v(v{nsec})"
    lines += [".tran 10p 30n", f".meas tran vmax MAX {probe}", f".meas tran vmin MIN {probe}",
              f".meas tran aggmax MAX v(a{nsec})", ".control", "run", f"wrdata {{OUT}} {probe}", ".endc", ".end"]
    return "\n".join(lines) + "\n"


def run(work, tag, text):
    path = f"{work}/{tag}.cir"
    data = f"{work}/{tag}.dat"
    open(path, "w").write(text.replace("{OUT}", data))
    out = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, timeout=900).stdout
    vals = {}
    for key in ("vmax", "vmin", "aggmax"):
        m = re.search(rf"^{key}\s*=\s*([-+0-9.eE]+)", out, re.M)
        vals[key] = float(m.group(1)) if m else float("nan")
    try:
        arr = np.loadtxt(data)
        vals["t"], vals["v"] = arr[:, 0], arr[:, 1]
    except Exception:
        vals["t"], vals["v"] = np.array([]), np.array([])
    return vals


def crossings(t, v, level):
    s = np.sign(v - level)
    return int(np.sum(s[1:] * s[:-1] < 0))


if __name__ == "__main__":
    work = sys.argv[1]
    Cp, Lp = solve(True)
    Cn, Ln = solve(False)
    print("1. Field solution, three 0.2 tracks with 0.152 gaps on In2")
    describe("   with the bottom pour 0.21 under them", Cp, Lp)
    describe("   without it (In1 only, 1.065 over them)", Cn, Ln)
    print()
    print("2. Time domain (ngspice): largest disturbance at the victim's receiver while the victim is held low.")
    print("   Lines 140 long; aggressors are 3.3 V steps through 30 ohm into 3 pF (their far ends overshoot, as unterminated lines do)")
    print(f"   {'victim, and what runs beside it (measured lengths)':74} {'edge':>6} {'peak':>8} {'of 0.8 V':>9} {'aggressor far end':>18}")
    cases = [
        ("XY_X with XY_Y alone, 119 (the round model's length for this pair)", 119, 0, False),
        ("XY_X with XY_Y alone, 84 (my length)", 84, 0, False),
        ("XY_X between XY_Y (84) and XY_CLK (48), both rising", 84, 48, False),
        ("XY_CLK between XY_X (48) and XY_Z (25), both rising", 48, 25, False),
        ("XY_STATUS, received at the Pico, beside XY_Z (87) driven from the Pico", 87, 0, True),
    ]
    worst = {1.0: 0.0, 2.5: 0.0}
    for name, la, lb, near in cases:
        for tr in (1.0, 2.5):
            r = run(work, f"c{la}_{lb}_{int(near)}_{str(tr).replace('.', 'p')}", netlist(Cp, Lp, Cn, Ln, la, lb, 140.0, tr, victim_rx_near=near))
            peak = max(abs(r["vmax"]), abs(r["vmin"]))
            worst[tr] = max(worst[tr], peak)
            print(f"   {name:74} {tr:4.1f} ns {peak:6.3f} V {100 * peak / 0.8:7.0f} % {r['aggmax']:16.2f} V")
    print(f"\n   largest: {worst[2.5]:.3f} V ({100 * worst[2.5] / 0.8:.0f} % of the round model's 0.8 V limit) with 2.5 ns edges, "
          f"{worst[1.0]:.3f} V ({100 * worst[1.0] / 0.8:.0f} %) with 1 ns edges")
    print()
    print("3. The clock's own edge with both neighbors switching the other way at the same moment (XY_CLK falls, XY_X and")
    print("   XY_Z rise): how often the clock at the isolator's input crosses each level. Once each means a clean edge.")
    for tr in (1.0, 2.5):
        r = run(work, f"clk_{str(tr).replace('.', 'p')}", netlist(Cp, Lp, Cn, Ln, 48, 25, 140.0, tr, victim_switches=True))
        alone = run(work, f"clk_alone_{str(tr).replace('.', 'p')}", netlist(Cp, Lp, Cn, Ln, 0.0, 0, 140.0, tr, victim_switches=True))
        cnt = {lv: crossings(r["t"], r["v"], lv) for lv in (0.8, 1.0, 1.65, 2.0, 2.3)}
        cnt0 = {lv: crossings(alone["t"], alone["v"], lv) for lv in (0.8, 1.0, 1.65, 2.0, 2.3)}
        print(f"   {tr:.1f} ns edges: crossings of 0.8 / 1.0 / 1.65 / 2.0 / 2.3 V: " + " / ".join(str(cnt[lv]) for lv in cnt)
              + f"   (clock alone: " + " / ".join(str(cnt0[lv]) for lv in cnt0) + f"); lowest after the edge {r['vmin']:.2f} V, highest ring-back after reaching low {float(np.max(r['v'][np.argmax(r['v'] < 0.3):])) if np.any(r['v'] < 0.3) else float('nan'):.2f} V")
