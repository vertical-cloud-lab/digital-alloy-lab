"""st_gantry_modes: gantry mode 1, bonded vs bolted joints (schematic shape, committed frequencies).

Frequencies are the committed CalculiX results (PR 294, 555a01d):
desktop-lpbf/fast-track/analysis/out/fea/struct-joints.json and struct.md
  bonded, with head inertia (bonded_h12_inertia): 61.91 Hz
  bolted, joints as springs, feet fixed: 43.92 Hz (kr 1 kN m/rad, kt 10 kN/mm)
                                         to 54.42 Hz (kr 10 kN m/rad, kt 50 kN/mm)
The committed JSON has frequencies and head directions only, no nodal mode shapes, so
the shape drawn here is a 2D portal-frame beam model solved in numpy: front portal,
posts at x = +-266 mm, cross-beam at z = 484 mm (max-displacement points in the JSON),
head 5.8 kg + lens 1.34 kg lumped at mid-span, an assumed 30x30 aluminium profile.
Bolted = a 3 kN m/rad rotational spring at each beam-post joint. Its frequencies are
not shown; the oscillation rates use the committed ratio (9:7 cycles per loop vs
61.9 : 48.8 Hz = 1.27, the central bolted case kr 3e6, kt 2e4).
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
from matplotlib.patches import Rectangle
import scipy.linalg as sla

E, RHO = 70000.0, 2.7e-9          # N/mm^2, t/mm^3
A, I = 360.0, 3.0e4               # mm^2, mm^4 (30-series profile, assumed)
X0, H = 266.0, 484.0
M_HEAD = (5.8 + 1.34) * 1e-3      # t
NE = 8                            # elements per member


def solve(kr):
    """kr = None -> rigid (bonded) joints; else rotational spring N mm/rad."""
    # nodes: left post (bottom->top), beam (left->right), right post (top->bottom)
    coords, dofs = [], []
    ndof = [0]

    def new(n):
        out = list(range(ndof[0], ndof[0] + n)); ndof[0] += n; return out

    left = [(-X0, H * i / NE) for i in range(NE + 1)]
    beam = [(-X0 + 2 * X0 * i / (2 * NE), H) for i in range(2 * NE + 1)]
    right = [(X0, H * (NE - i) / NE) for i in range(NE + 1)]
    Ld = [new(3) for _ in left]                    # (ux, uz, rot)
    Rd = [new(3) for _ in right]
    Bd = [new(3) for _ in beam]
    # beam ends share translations with post tops
    Bd[0][0:2] = Ld[-1][0:2]
    Bd[-1][0:2] = Rd[0][0:2]
    springs = []
    if kr is None:
        Bd[0][2] = Ld[-1][2]; Bd[-1][2] = Rd[0][2]
    else:
        springs = [(Ld[-1][2], Bd[0][2]), (Rd[0][2], Bd[-1][2])]
    n = ndof[0]
    K = np.zeros((n, n)); M = np.zeros((n, n))
    elems = []
    for nodes, d in ((left, Ld), (beam, Bd), (right, Rd)):
        for i in range(len(nodes) - 1):
            elems.append((nodes[i], nodes[i + 1], d[i] + d[i + 1]))
    for p, q, idx in elems:
        dx, dz = q[0] - p[0], q[1] - p[1]; L = np.hypot(dx, dz); c, s = dx / L, dz / L
        k = np.array([[E*A/L, 0, 0, -E*A/L, 0, 0],
                      [0, 12*E*I/L**3, 6*E*I/L**2, 0, -12*E*I/L**3, 6*E*I/L**2],
                      [0, 6*E*I/L**2, 4*E*I/L, 0, -6*E*I/L**2, 2*E*I/L],
                      [-E*A/L, 0, 0, E*A/L, 0, 0],
                      [0, -12*E*I/L**3, -6*E*I/L**2, 0, 12*E*I/L**3, -6*E*I/L**2],
                      [0, 6*E*I/L**2, 2*E*I/L, 0, -6*E*I/L**2, 4*E*I/L]])
        m = RHO*A*L/420*np.array([[140, 0, 0, 70, 0, 0],
                                  [0, 156, 22*L, 0, 54, -13*L],
                                  [0, 22*L, 4*L*L, 0, 13*L, -3*L*L],
                                  [70, 0, 0, 140, 0, 0],
                                  [0, 54, 13*L, 0, 156, -22*L],
                                  [0, -13*L, -3*L*L, 0, -22*L, 4*L*L]])
        t = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); T = np.kron(np.eye(2), t)
        K[np.ix_(idx, idx)] += T.T @ k @ T; M[np.ix_(idx, idx)] += T.T @ m @ T
    for a, b in springs:
        K[np.ix_([a, b], [a, b])] += kr * np.array([[1, -1], [-1, 1]])
    mid = Bd[NE]
    M[mid[0], mid[0]] += M_HEAD; M[mid[1], mid[1]] += M_HEAD
    fixed = set(Ld[0]) | set(Rd[-1])
    used = set(j for _, _, idx in elems for j in idx)
    free = [i for i in range(n) if i in used and i not in fixed]
    w2, V = sla.eigh(K[np.ix_(free, free)], M[np.ix_(free, free)], subset_by_index=[0, 0])
    phi = np.zeros(n); phi[free] = V[:, 0]
    phi /= phi[mid[0]]                                  # head sway = 1
    return elems, phi, mid, np.sqrt(w2[0]) / 2 / np.pi


def curve(elems, phi, amp, nsub=12):
    """Deformed polyline per member using Hermite interpolation."""
    xs, zs = [], []
    for p, q, idx in elems:
        dx, dz = q[0] - p[0], q[1] - p[1]; L = np.hypot(dx, dz); c, s = dx / L, dz / L
        u1, w1, r1, u2, w2, r2 = phi[idx] * amp
        # local axial / transverse
        a1, t1 = c*u1 + s*w1, -s*u1 + c*w1
        a2, t2 = c*u2 + s*w2, -s*u2 + c*w2
        xi = np.linspace(0, 1, nsub)
        N1, N2 = 1 - 3*xi**2 + 2*xi**3, L*(xi - 2*xi**2 + xi**3)
        N3, N4 = 3*xi**2 - 2*xi**3, L*(-xi**2 + xi**3)
        ax = (1 - xi)*a1 + xi*a2
        tr = N1*t1 + N2*r1 + N3*t2 + N4*r2
        x = p[0] + xi*dx + c*ax - s*tr
        z = p[1] + xi*dz + s*ax + c*tr
        xs.append(x); zs.append(z)
    return xs, zs


bond = solve(None)
bolt = solve(3.0e6)
print("schematic 2D model mode 1 (not shown): bonded %.1f Hz, bolted %.1f Hz" % (bond[3], bolt[3]))

NF, CYC = 192, (9, 7)                 # 8 s loop; 9:7 = 1.29 ~ 61.9/48.8 = 1.27
AMP = 75.0                            # mm of head sway at display scale (magnified)

fig = new_fig()
panels = []
specs = [(bond, "Bonded", "61.9 Hz", GOOD, [0.02, 0.04, 0.47, TOP - 0.06]),
         (bolt, "Bolted", "44–54 Hz", BAD, [0.51, 0.04, 0.47, TOP - 0.06])]
for (elems, phi, mid, _), name, freq, col, rect in specs:
    ax = fig.add_axes(rect); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-420, 420); ax.set_ylim(-60, 760)
    x0, z0 = curve(elems, phi, 0.0)
    for x, z in zip(x0, z0):
        ax.plot(x, z, color="#c8c8c8", lw=4, zorder=1)
    for xg in (-X0, X0):
        ax.plot([xg - 60, xg + 60], [0, 0], color="#1d1d1f", lw=6, zorder=3)
        for k in range(5):
            xh = xg - 55 + 25 * k
            ax.plot([xh, xh - 18], [0, -22], color="#1d1d1f", lw=2.5, zorder=3)
    lines = [ax.plot([], [], color=col, lw=7, solid_capstyle="round", zorder=4)[0] for _ in elems]
    head = Rectangle((-60, H - 105), 120, 100, fc=col, ec="#1d1d1f", lw=2.5, alpha=0.9, zorder=5)
    ax.add_patch(head)
    if name == "Bonded":
        jm = [ax.plot([], [], "s", ms=26, mfc="#1d1d1f", mec="#1d1d1f", zorder=6)[0] for _ in range(2)]
    else:
        jm = [ax.plot([], [], "o", ms=28, mfc="white", mec="#1d1d1f", mew=4, zorder=6)[0] for _ in range(2)]
    ax.text(0, 700, freq, ha="center", va="center", fontsize=64, fontweight="bold", color=col)
    ax.text(0, 600, name + " joints", ha="center", va="center", fontsize=40, color="#1d1d1f")
    panels.append((elems, phi, mid, lines, head, jm))


def update(i):
    arts = []
    for k, (elems, phi, mid, lines, head, jm) in enumerate(panels):
        s = np.sin(2 * np.pi * CYC[k] * i / NF)
        xs, zs = curve(elems, phi, AMP * s)
        for ln, x, z in zip(lines, xs, zs):
            ln.set_data(x, z)
        head.set_xy((-60 + AMP * s * phi[mid[0]], H - 105 + AMP * s * phi[mid[1]]))
        jm[0].set_data([xs[NE - 1][-1]], [zs[NE - 1][-1]])
        jm[1].set_data([xs[3 * NE][0]], [zs[3 * NE][0]])
        arts += lines + [head] + jm
    return arts


if __name__ == "__main__":
    update(NF // 36)
    out = "/tmp/st_gantry_modes_check.png"
    fig.savefig(out, dpi=DPI); print("poster", out)
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF, blit=True)
    save_clip(anim, "st_gantry_modes")
