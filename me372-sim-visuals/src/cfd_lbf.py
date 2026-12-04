"""cfd_lbf: laserbeamFoam keyhole depth vs time for the BYU blend (Al-24Si, 375 W, 0.4 m/s)
with three absorptivity inputs, drawn in behind a time cursor, against Gan et al.'s
X-ray-fitted depth law (322 um at this render, keyhole-alternatives/README.md).
Data: arroyave-orchid-tools/keyhole-alternatives/cfd/blend-*-pool-vs-time.csv and
*-summary.json (PR 249, cc25b6f)."""
import sys, os, csv, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from me372style import *
from matplotlib.patches import Rectangle

D = sys.argv[1] if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]) else \
    "/tmp/src/pr249/arroyave-orchid-tools/keyhole-alternatives/cfd"
GAN_UM = 322.0   # Gan et al. depth law at the AM module's blend keyhole render (README, "Keyhole depth" row)
runs = [("blend-fresnel-rho65", C[3]), ("blend-matchedA", C[0]), ("blend-fresnel", NEUTRAL)]
data = []
for r, col in runs:
    rows = list(csv.DictReader(open(os.path.join(D, f"{r}-pool-vs-time.csv"))))
    t = np.array([float(x["t_ms"]) for x in rows])
    kd = np.array([float(x["keyhole_depth_um"] or 0) for x in rows])
    A = json.load(open(os.path.join(D, f"{r}-summary.json")))["A_eff_mean_second_half"]
    data.append((t, kd, A, col))
    print(r, "A", round(A, 3), "t_end", t[-1], "last", kd[-1])

fig = new_fig()
ax = fig.add_axes([0.11, 0.15, 0.64, TOP - 0.21])
TMAX = 1.6
ax.set_xlim(0, TMAX); ax.set_ylim(0, 350)
ax.set_xticks([0, 0.4, 0.8, 1.2, 1.6]); ax.set_yticks([100, 200, 300])
ax.set_xlabel("time (ms)"); ax.set_ylabel("keyhole depth (µm)")
gan = ax.axhline(GAN_UM, color=C[1], lw=4, ls="--")
gan_t = ax.text(TMAX * 1.03, GAN_UM, "X-ray law", color=C[1], fontsize=35, weight="bold",
                va="center", clip_on=False)
lines, labs = [], []
lab_y = {0: 255, 1: 170, 2: 25}
for k, (t, kd, A, col) in enumerate(data):
    ln, = ax.plot([], [], color=col, lw=6, solid_capstyle="round")
    lines.append(ln)
    labs.append(ax.text(TMAX * 1.03, lab_y[k], f"A = {A:.2f}", color=col, fontsize=40,
                        weight="bold", va="center", clip_on=False))
cur = ax.axvline(0, color="#1d1d1f", lw=2.5, alpha=0.6)
fade = Rectangle((0, 0), 1, 1, transform=fig.transFigure, facecolor="white",
                 edgecolor="none", zorder=20, alpha=0)
fig.add_artist(fade)

N = 144
def update(i):
    a = lambda s, e: float(np.clip((i - s) / (e - s), 0, 1))
    tc = TMAX * a(8, 104)
    cur.set_xdata([tc, tc]); cur.set_alpha(0.6 * (1 - a(104, 112)))
    for k, (t, kd, A, col) in enumerate(data):
        te = min(tc, t[-1])
        m = t < te
        if te <= t[0]:
            lines[k].set_data([], [])
        else:
            lines[k].set_data(np.r_[t[m], te], np.r_[kd[m], np.interp(te, t, kd)])
        tend_frame = 8 + 96 * t[-1] / TMAX
        labs[k].set_alpha(a(tend_frame - 2, tend_frame + 8))
    gan.set_alpha(a(0, 8)); gan_t.set_alpha(a(0, 8))
    fade.set_alpha(a(126, 143))
    return []

if __name__ == "__main__":
    update(115)
    if "--poster" in sys.argv:
        fig.savefig("/tmp/cfdwork/cfd_lbf_poster.png", dpi=DPI); sys.exit()
    anim = FuncAnimation(fig, update, frames=N, blit=False)
    save_clip(anim, "cfd_lbf")
