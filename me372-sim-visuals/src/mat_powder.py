"""mat_powder: LIGGGHTS DEM side view of a blade spreading powder (case g100_v50_low).

Data (PR 294, 555a01d): desktop-lpbf/analysis/out/powder/dem_g100_v50_low.gif (41 frames, written by
analysis/powder/dem_figures.py from the LIGGGHTS dumps) and dem_results.md. The GIF's own title and axis
labels are cropped off (too small at 1920x1080); the axes are redrawn at full size with the GIF's limits
(x 0-5.8 mm, z -0.03-0.7 mm, equal aspect).
Frames are decoded with the ffmpeg binary shipped with imageio_ffmpeg (no PIL needed).
"""
import sys, os, glob, subprocess, tempfile
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *

GIF = os.environ.get("PR294", "/tmp/src/pr294") + "/desktop-lpbf/analysis/out/powder/dem_g100_v50_low.gif"
tmp = tempfile.mkdtemp(prefix="mat_powder_")
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", GIF, f"{tmp}/f%03d.png"], check=True)
frames = [plt.imread(f)[..., :3] for f in sorted(glob.glob(f"{tmp}/f*.png"))]
print(len(frames), "GIF frames", frames[0].shape)
# axes box of the GIF's plot (spines found from dark rows/columns): rows 17..120, cols 71..887
crop = [f[17:121, 71:888] for f in frames]

fig = new_fig()
H = 0.85 * (W_PX / H_PX) * (0.73 / 5.8)                 # equal aspect at 85 % width
ax = fig.add_axes([0.11, 0.30, 0.85, H])
im = ax.imshow(crop[0], extent=[0, 5.8, -0.03, 0.70], aspect="equal", interpolation="antialiased")
ax.set_xlim(0, 5.8); ax.set_ylim(-0.03, 0.70)
ax.set_xticks([0, 1, 2, 3, 4, 5]); ax.set_yticks([0, 0.5])
ax.set_xlabel("x (mm)"); ax.set_ylabel("z (mm)")
fig.text(0.11, 0.62, "blade 50 mm/s   gap 100 µm", fontsize=40, color=NEUTRAL)
fig.text(0.96, 0.62, "24 % packed", fontsize=44, weight="bold", color=C[0], ha="right")

REP = 3                                                    # 41 frames x 3 = 123 frames, about 5 s at 24 fps
def update(i):
    im.set_data(crop[min(i // REP, len(crop) - 1)])
    return [im]

anim = FuncAnimation(fig, update, frames=len(crop) * REP, blit=False)
if "--poster" in sys.argv:
    update(60); fig.savefig("/tmp/mat_powder_poster.png", dpi=DPI)
else:
    save_clip(anim, "mat_powder")
