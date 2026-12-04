"""ht_fasttrack_thermal: the fast-track cassette held at 200 °C, then the laser's heat.

Committed (PR 294, 555a01d, desktop-lpbf/fast-track/analysis/out/fea/thermal.md, thermal.json):
  case 1, FT-1, pz 0, fan (box air 39 °C), 55.7k nodes: heaters 11.0 W plate + 45.8 W block
  hold the substrate top and block TC at 200 °C; gland O-rings 51/42 °C (upper/lower);
  X-VSR20A platform 26.7 °C (stage rating 0-50 °C).
  case 3, A = 0.3 (34.6 W absorbed), no dwell, heaters under PI: plate heater off after 8.5 s,
  block heater held at 24 W, substrate top steady +40 K (240 °C); platform max 26.75 °C.
The picture is the committed render thermal-section.png (left panel, section y = 0, pz 0,
no laser), cropped; its small labels are painted out and replaced by large ones. The FE did not
render a with-laser section, so the field stays the no-laser one; the laser phase is shown by
the counters only (values interpolated between the committed end points, time compressed:
the real climb takes 30-50 layers, 3-5 min).
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
from PIL import Image

PNG = "/tmp/src/pr294/desktop-lpbf/fast-track/analysis/out/fea/thermal-section.png"
P_PLATE, P_BLOCK, P_BLOCK_LASER = 11.0, 45.8, 24.0
P_ABS, T_SUB_LASER = 34.6, 240.0

im = np.asarray(Image.open(PNG).convert("RGB")).astype(float) / 255.0
body = im[78:672, 124:412].copy()
# paint out the render's own small grey labels, leader lines and frame
sat = body.max(axis=2) - body.min(axis=2)
mask = (sat < 0.10) & (body.mean(axis=2) < 0.985)
mask[191:200, 160:228] = True                  # O-ring leader line over the gland
mask[:3, :] = True; mask[:, :3] = True; mask[:, -3:] = True   # frame remnants
SH = ((1, 0), (-1, 0), (1, 1), (-1, 1))
mask = mask | np.any([np.roll(mask, s, axis=a) for s, a in SH], axis=0)   # dilate 1 px
for _ in range(40):                            # fill each painted pixel from its neighbours
    if not mask.any():
        break
    acc = np.zeros_like(body); cnt = np.zeros(mask.shape)
    for s, a in SH:
        ok = ~np.roll(mask, s, axis=a)
        acc += np.roll(body, s, axis=a) * ok[..., None]; cnt += ok
    fill = mask & (cnt > 0)
    body[fill] = acc[fill] / cnt[fill][:, None]
    mask = mask & ~fill
gray = body.mean(axis=2, keepdims=True).repeat(3, axis=2)
gray = 0.55 + 0.45 * gray

FPS = 24
N1, H1, N2, H2 = 60, 24, 72, 36               # fade in, hold, laser ramp, hold
NF = N1 + H1 + N2 + H2                         # 192 frames = 8 s


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * np.cos(np.pi * x)


fig = new_fig()
ax = fig.add_axes([0.02, 0.03, 0.40, TOP - 0.06]); ax.axis("off")
img = ax.imshow(gray, interpolation="lanczos")
ax.set_xlim(-0.5, body.shape[1] - 0.5); ax.set_ylim(body.shape[0] - 0.5, -0.5)

lab_kw = dict(xycoords="data", textcoords="figure fraction", fontsize=40, va="center",
              arrowprops=dict(arrowstyle="-", lw=3, color="#1d1d1f"))
a_hot = ax.annotate("200 °C", xy=(232, 60), xytext=(0.30, 0.74), fontweight="bold",
                    color=C[0], **lab_kw)
a_or = ax.annotate("O-rings 51 °C", xy=(190, 195), xytext=(0.30, 0.52), color="#1d1d1f",
                   **lab_kw)
a_st = ax.annotate("stage 27 °C", xy=(200, 380), xytext=(0.30, 0.30), color="#1d1d1f",
                   **lab_kw)
lim_or = fig.text(0.30, 0.455, "FKM limit 200 °C", fontsize=36, color=GOOD, va="center")
lim_st = fig.text(0.30, 0.235, "rating 50 °C", fontsize=36, color=GOOD, va="center")
# laser heat arrow onto the substrate top (schematic)
laser = ax.annotate("", xy=(141, 34), xytext=(141, -2), xycoords="data",
                    arrowprops=dict(arrowstyle="-|>,head_width=0.6,head_length=0.9",
                                    lw=10, color=BAD))
ax.set_ylim(body.shape[0] - 0.5, -40)

X = 0.62
fig.text(X, 0.78, "heaters, plate + block", fontsize=38, color=NEUTRAL, va="center")
htxt = fig.text(X, 0.70, "", fontsize=60, fontweight="bold", color=C[0], va="center")
fig.text(X, 0.56, "laser heat absorbed", fontsize=38, color=NEUTRAL, va="center")
ltxt = fig.text(X, 0.48, "", fontsize=60, fontweight="bold", color=BAD, va="center")
fig.text(X, 0.34, "substrate top", fontsize=38, color=NEUTRAL, va="center")
stxt = fig.text(X, 0.26, "", fontsize=60, fontweight="bold", color="#1d1d1f", va="center")


def update(i):
    f1 = ease(i / (N1 - 1))
    f2 = ease((i - N1 - H1) / (N2 - 1))
    img.set_data(gray * (1 - f1) + body * f1)
    p_abs = P_ABS * f2
    p_plate = max(0.0, P_PLATE * f1 - p_abs)
    p_block = P_BLOCK * f1 - (P_BLOCK - P_BLOCK_LASER) * f2
    htxt.set_text(f"{p_plate:.1f} + {p_block:.1f} W")
    ltxt.set_text(f"{p_abs:.0f} W")
    t_sub = 200.0 if p_abs <= P_PLATE else 200.0 + (T_SUB_LASER - 200.0) * (p_abs - P_PLATE) / (P_ABS - P_PLATE)
    stxt.set_text(f"{t_sub:.0f} °C")
    stxt.set_color(BAD if t_sub > 210 else "#1d1d1f")
    a_hot.set_alpha(f1 * (1 - f2)); a_hot.arrow_patch.set_alpha(f1 * (1 - f2))
    a_or.set_alpha(f1 * (1 - f2)); a_or.arrow_patch.set_alpha(f1 * (1 - f2))
    a_st.set_alpha(f1); a_st.arrow_patch.set_alpha(f1)
    lim_or.set_alpha(f1 * (1 - f2)); lim_st.set_alpha(f1)
    laser.arrow_patch.set_alpha(f2)
    return []


if __name__ == "__main__":
    for k, fr in (("a", N1 + 10), ("b", NF - 1)):
        update(fr)
        fig.savefig(f"/tmp/ht_fasttrack_thermal_{k}.png", dpi=DPI)
    print("posters /tmp/ht_fasttrack_thermal_{a,b}.png")
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF)
    save_clip(anim, "ht_fasttrack_thermal", fps=FPS)
