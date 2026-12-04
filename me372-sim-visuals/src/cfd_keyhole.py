"""cfd_keyhole: parity plot of the first-principles v2 keyhole-depth model (own absorptance)
against Gan et al. 2021's 87 X-ray (APS synchrotron) keyhole depths, filling in by alloy.
Data: arroyave-orchid-tools/keyhole-alternatives/first-principles/v2/v2-gan2021-xray-keyhole-depths.csv
(PR 249, cc25b6f): keyhole_depth_measured_um vs own_A_depth_um."""
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from me372style import *
from matplotlib.patches import Rectangle

SRC = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith(".csv") else \
    "/tmp/src/pr249/arroyave-orchid-tools/keyhole-alternatives/first-principles/v2/v2-gan2021-xray-keyhole-depths.csv"
rows = list(csv.DictReader(open(SRC)))
def f(s):
    try: return float(s)
    except ValueError: return np.nan
groups = [("Ti64", "Ti-6Al-4V", C[0]), ("SS316", "SS316", C[2]), ("Al6061", "Al6061", C[1])]
data = {}
for m, _, _ in groups:
    meas = np.array([f(r["keyhole_depth_measured_um"]) for r in rows if r["material"] == m])
    mod = np.array([f(r["own_A_depth_um"]) for r in rows if r["material"] == m])
    ok = np.isfinite(meas) & np.isfinite(mod) & (meas > 0)
    data[m] = (meas[ok], mod[ok], float(np.median(mod[ok] / meas[ok])))
    print(m, ok.sum(), "of", len(meas), "median ratio", data[m][2],
          "range", meas[ok].min(), meas[ok].max(), mod[ok].max())
lim = 1.05 * max(max(v[0].max(), v[1].max()) for v in data.values())
lim = float(np.ceil(lim / 100) * 100)

fig = new_fig()
H = TOP - 0.20
ax = fig.add_axes([0.12, 0.15, H * 1080 / 1920, H])
ax.plot([0, lim], [0, lim], color=NEUTRAL, lw=3, ls="--", zorder=1)
ax.set_xlim(0, lim); ax.set_ylim(0, lim)
tk = np.arange(0, lim + 1, 200 if lim > 600 else 100)
ax.set_xticks(tk); ax.set_yticks(tk[1:])
ax.set_xlabel("X-ray depth (µm)"); ax.set_ylabel("model depth (µm)")
ax.set_aspect("equal")
sc, lab = {}, {}
x0 = 0.15 + H * 1080 / 1920
for k, (m, name, col) in enumerate(groups):
    sc[m] = ax.scatter([], [], s=260, color=col, alpha=0.85, edgecolor="white", lw=1.5, zorder=3)
    lab[m] = fig.text(x0, 0.70 - 0.16 * k, f"{name}  {data[m][2]:.2f}×", color=col,
                      fontsize=40, weight="bold", va="center")
note = fig.text(x0, 0.70 - 0.16 * 3 - 0.02, "median model ÷ X-ray", color=NEUTRAL, fontsize=35, va="center")
fade = Rectangle((0, 0), 1, 1, transform=fig.transFigure, facecolor="white",
                 edgecolor="none", zorder=20, alpha=0)
fig.add_artist(fade)

# order points within a group by measured depth so the cloud grows along the diagonal
for m in data:
    o = np.argsort(data[m][0]); data[m] = (data[m][0][o], data[m][1][o], data[m][2])
windows = {"Ti64": (6, 58), "SS316": (62, 78), "Al6061": (82, 100)}
N = 144
def update(i):
    a = lambda s, e: float(np.clip((i - s) / (e - s), 0, 1))
    for m, (s, e) in windows.items():
        n = int(round(a(s, e) * len(data[m][0])))
        sc[m].set_offsets(np.c_[data[m][0][:n], data[m][1][:n]] if n else np.empty((0, 2)))
        lab[m].set_alpha(a(e - 2, e + 8))
    note.set_alpha(a(100, 110))
    fade.set_alpha(a(126, 143))
    return []

if __name__ == "__main__":
    update(115)
    if "--poster" in sys.argv:
        fig.savefig("/tmp/cfdwork/cfd_keyhole_poster.png", dpi=DPI); sys.exit()
    anim = FuncAnimation(fig, update, frames=N, blit=False)
    save_clip(anim, "cfd_keyhole")
