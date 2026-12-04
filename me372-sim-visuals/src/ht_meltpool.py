"""ht_meltpool: moving laser spot over an AlSi10Mg plate.

Left: the point-source Rosenthal surface field (top view) moving with the spot, with the
liquidus isotherm (blue) and the 3-D finite-volume (fv3d) pool extent (dashed box).
Right: pool length / width / depth, fv3d vs. Rosenthal, from the committed outputs.

Numbers (PR 281, commit 6d1a786, desktop-lpbf/analysis/out/monitoring/melt/):
  analytic.json  AlSi10Mg, P=320 W, v=1.1 m/s, d=96 um, T0=298.15 K, A(Gan)=0.365,
                 k=152.1 W/m K, L_R/W_R/D_R = 259/167/84 um (point-source Rosenthal)
  fv_cases.jsonl ref_AlSi10Mg_320W_1.1ms_25C (A=0.35): liquid L/W/D = 324/208/93 um,
                 x_back=-250 um, x_front=+74 um; T_liq = 869.15 K
The analytic model uses an effective heat capacity c_eff = dH_melt/(T_liq-T0) (props.py:
rho=2670, dH_melt=1.0256e6 J/kg -> alpha_eff = k/(rho c_eff) = 3.171e-5 m^2/s), reproduced here.
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
from matplotlib.patches import Rectangle, Circle

# ---- committed numbers -------------------------------------------------------
P, v, A = 320.0, 1.1, 0.3651569641791836          # analytic.json row (A = Gan's A)
k = 152.09585545403004
rho, dH_melt = 2670.0, 1025637.1122040342
T0, T_liq, T_boil = 298.15, 869.15, 2534.577
a_eff = k / (rho * dH_melt / (T_liq - T0))        # 3.171e-5 m^2/s
R_LWD = (259.3, 167.1, 83.6)                       # analytic.json L_R, W_R, D_R (um)
FV_LWD = (323.7, 207.6, 92.6)                      # fv_cases.jsonl liquid L, W, D (um)
FV_XB, FV_XF = -249.5, 74.2                        # fv liquid x_back, x_front (um)

# ---- Rosenthal point source on the surface, moving frame ---------------------
xi = np.arange(-1600.0, 400.0 + 1e-9, 2.0)         # um, + = ahead of the spot
yy = np.arange(-350.0, 350.0 + 1e-9, 2.0)
XI, Y = np.meshgrid(xi, yy)
R = np.maximum(np.hypot(XI, Y), 1.0) * 1e-6
T = T0 + A * P / (2 * np.pi * k * R) * np.exp(-v * (XI * 1e-6 + R) / (2 * a_eff))
liq = T >= T_liq
Lc = np.ptp(xi[liq.any(axis=0)]); Wc = np.ptp(yy[liq.any(axis=1)])
print(f"check: Rosenthal grid L={Lc:.0f} um W={Wc:.0f} um (analytic.json {R_LWD[0]:.0f}/{R_LWD[1]:.0f})")

fig = new_fig()
cmap = plt.get_cmap("YlOrRd")
axF = fig.add_axes([0.03, 0.28, 0.60, 0.555])
axF.set_facecolor(cmap(0.0))
im = axF.imshow(np.clip(T, T0, T_boil), origin="lower", cmap=cmap, vmin=T0, vmax=T_boil,
                extent=[xi[0], xi[-1], yy[0], yy[-1]], interpolation="bilinear", zorder=1)
cs = axF.contour(XI, Y, T, levels=[T_liq])
seg = max(cs.allsegs[0], key=len)
cs.remove()
line, = axF.plot(seg[:, 0], seg[:, 1], color=C[0], lw=5, zorder=3)
box = Rectangle((FV_XB, -FV_LWD[1] / 2), FV_XF - FV_XB, FV_LWD[1], fill=False,
                ec="#1d1d1f", lw=4, ls=(0, (4, 2)), zorder=4)
axF.add_patch(box)
spot = Circle((0, 0), 48.0, fc="none", ec="white", lw=3, zorder=5)
axF.add_patch(spot)
X0, X1 = 0.0, 1400.0
axF.set_xlim(X0, X1); axF.set_ylim(-350, 350); axF.set_aspect("equal")
axF.set_xticks([]); axF.set_yticks([])
for s in axF.spines.values():
    s.set_visible(True); s.set_linewidth(2.5)
axF.plot([60, 260], [-300, -300], color="#1d1d1f", lw=6, zorder=6)
axF.text(160, -280, "200 µm", ha="center", va="bottom", zorder=6)
axF.text(30, 330, "AlSi10Mg · 320 W · 1.1 m/s", ha="left", va="top", zorder=6)

cax = fig.add_axes([0.06, 0.15, 0.54, 0.035])
cb = fig.colorbar(im, cax=cax, orientation="horizontal")
cb.set_ticks([T0, T_liq, T_boil])
cb.set_ticklabels(["298", "869 melt", "2535 boil"])
cb.set_label("surface T (K)", labelpad=4)
cax.axvline(T_liq, color=C[0], lw=5)

# ---- bars --------------------------------------------------------------------
axB = fig.add_axes([0.765, 0.14, 0.21, 0.56])
ypos = np.array([2, 1, 0], float)
hb = 0.36
bars_fv = axB.barh(ypos + hb / 2, [0, 0, 0], height=hb, color="#3a3a3c")
bars_r = axB.barh(ypos - hb / 2, [0, 0, 0], height=hb, color=C[0])
axB.set_yticks(ypos); axB.set_yticklabels(["length", "width", "depth"])
axB.set_xlim(0, 420); axB.set_xticks([0, 300]); axB.set_xlabel("µm")
axB.set_ylim(-0.55, 2.55)
axB.tick_params(axis="y", length=0)
lab_fv = [axB.text(0, y + hb / 2, "", va="center", ha="left") for y in ypos]
lab_r = [axB.text(0, y - hb / 2, "", va="center", ha="left", color=C[0]) for y in ypos]
fig.text(0.68, 0.80, "- - 3-D finite volume", color="#1d1d1f", ha="left", va="center")
fig.text(0.68, 0.745, "—  Rosenthal", color=C[0], ha="left", va="center", fontweight="bold")

NF = 120
xs_spot = np.linspace(-150.0, 1550.0, NF)


def update(i):
    xs = xs_spot[i]
    im.set_extent([xs + xi[0], xs + xi[-1], yy[0], yy[-1]])
    line.set_data(seg[:, 0] + xs, seg[:, 1])
    box.set_x(xs + FV_XB)
    spot.center = (xs, 0.0)
    g = min(1.0, i / 40.0)
    g = 1 - (1 - g) ** 3
    for j in range(3):
        bars_fv[j].set_width(FV_LWD[j] * g)
        bars_r[j].set_width(R_LWD[j] * g)
        lab_fv[j].set_position((FV_LWD[j] * g + 8, ypos[j] + hb / 2))
        lab_r[j].set_position((R_LWD[j] * g + 8, ypos[j] - hb / 2))
        lab_fv[j].set_text(f"{FV_LWD[j] * g:.0f}")
        lab_r[j].set_text(f"{R_LWD[j] * g:.0f}")
    return []


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "poster":
        update(int(sys.argv[2]) if len(sys.argv) > 2 else 70)
        fig.savefig("/tmp/ht_meltpool_poster.png", dpi=DPI)
        print("poster /tmp/ht_meltpool_poster.png")
    else:
        anim = FuncAnimation(fig, update, frames=NF, blit=False)
        save_clip(anim, "ht_meltpool")
