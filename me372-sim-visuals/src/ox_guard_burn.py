"""Laser safety: how long the 1.6 mm 5052 guard survives a stray beam, vs distance from focus.

Committed numbers: desktop-lpbf/analysis/out/optics/beam_path.md section H (PR 294, 555a01d),
D = 3.2 mm rows: 1-D burn-through lower bound, 391 J/cm^2, no conduction, absorptance 0.08 / 0.4.
Between the committed distances the script interpolates t ~ z^2 (I ~ 1/z^2), which the rows obey.
"""
import sys

sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *  # noqa: F401,F403

z_c = np.array([50, 150, 300, 600.0])            # mm from focus
d_c = np.array([1.00, 3.00, 6.00, 12.00])        # beam diameter (mm)
t_lo = np.array([0.02, 0.16, 0.64, 2.56])        # absorptance 0.4 (oxidised / dirty)
t_hi = np.array([0.09, 0.80, 3.20, 12.79])       # absorptance 0.08 (bare)


def interp_log(z, zc, yc):
    return np.exp(np.interp(np.log(z), np.log(zc), np.log(yc)))


N_MOVE, N_HOLD = 120, 36
zs = np.concatenate([np.geomspace(50, 600, N_MOVE), np.full(N_HOLD, 600.0)])
zs = np.concatenate([zs, np.geomspace(600, 50, 24)])

fig = new_fig()
ax = fig.add_axes([0.10, 0.14, 0.50, TOP - 0.18])
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(45, 700); ax.set_ylim(0.01, 30)
ax.set_xticks([50, 100, 300, 600]); ax.set_xticklabels(["50", "100", "300", "600"])
ax.set_yticks([0.01, 0.1, 1, 10]); ax.set_yticklabels(["0.01", "0.1", "1", "10"])
ax.minorticks_off()
ax.set_xlabel("distance from focus (mm)")
ax.set_ylabel("burn-through (s)")
zz = np.geomspace(50, 600, 200)
ax.fill_between(zz, interp_log(zz, z_c, t_lo), interp_log(zz, z_c, t_hi), color=C[1], alpha=0.18, lw=0)
ax.plot(zz, interp_log(zz, z_c, t_hi), color=C[1], lw=4, alpha=0.5)
ax.plot(zz, interp_log(zz, z_c, t_lo), color=C[1], lw=4, alpha=0.5)
ax.axhline(1.0, color=NEUTRAL, lw=3, ls="--")
ax.text(48, 1.25, "1 s", color=NEUTRAL, fontsize=MIN_PT)
cur, = ax.plot([], [], color=C[1], lw=10, solid_capstyle="round")
cur_v = ax.axvline(50, color="#1d1d1f", lw=2.5)

fig.text(0.66, 0.745, "guard from focus", fontsize=MIN_PT, color=NEUTRAL)
t_z = fig.text(0.66, 0.66, "", fontsize=56, weight="bold", color="#1d1d1f")
fig.text(0.66, 0.525, "beam Ø on guard", fontsize=MIN_PT, color=NEUTRAL)
t_d = fig.text(0.66, 0.44, "", fontsize=56, weight="bold", color=C[0])
fig.text(0.66, 0.305, "guard lasts", fontsize=MIN_PT, color=NEUTRAL)
t_t = fig.text(0.66, 0.22, "", fontsize=56, weight="bold", color=C[1])
fig.text(0.66, 0.10, "500 W · 1.6 mm 5052", fontsize=MIN_PT, color=NEUTRAL)


def fmt(t):
    return f"{t:.2f}" if t < 1 else f"{t:.1f}"


def update(i):
    z = zs[i]
    lo, hi = interp_log(z, z_c, t_lo), interp_log(z, z_c, t_hi)
    cur.set_data([z, z], [lo, hi])
    cur_v.set_xdata([z, z])
    t_z.set_text(f"{z:.0f} mm")
    t_d.set_text(f"{interp_log(z, z_c, d_c):.1f} mm")
    t_t.set_text(f"{fmt(lo)}–{fmt(hi)} s")
    return []


anim = FuncAnimation(fig, update, frames=len(zs))
save_clip(anim, "ox_guard_burn")
