"""Render the catalog cup's video: the fixed UR10e changing the pot, from storyboard_v.py's frames.

    xvfb-run -a python robot/catalog/video/render_v.py frames [a:b]   # PNG frames into /tmp/catalog_video_frames
    python robot/catalog/video/render_v.py encode                      # out/catalog_cup_ur10e.mp4 (+ a GIF preview)
    python robot/catalog/video/render_v.py contact                     # out/contact_sheet.png from sampled frames

Each frame has two 3-D views side by side, rendered off screen with PyVista: the whole cell (left) and a close-up
that follows the clamp and the pot (right). Under them, a caption band says what is happening and why. The machine,
the adapter and (in the close-up) the arm are ghosted so the clamp and the pot are never hidden. Steps the arm's
path doesn't cover are drawn with a badge: "BY HAND" (a person does it) or "NOT WORKED OUT YET".
"""

import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scene_v as S  # noqa: E402

OUT = HERE / "out"
FRAMES = Path("/tmp/catalog_video_frames")
W, H = 1920, 1080
BAND = 196                      # the caption band under the views
HEAD = 72                       # the header over them: the simulation tag, the view titles, the step's badge
VH = H - BAND - HEAD
VW_L = 1100                     # the whole-cell view
VW_R = W - VW_L                 # the close-up
FPS = 30
FONT_DIR = None


def font(size, bold=False):
    from PIL import ImageFont
    global FONT_DIR
    if FONT_DIR is None:
        import matplotlib
        FONT_DIR = Path(matplotlib.__file__).parent / "mpl-data" / "fonts" / "ttf"
    return ImageFont.truetype(str(FONT_DIR / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)


# ------------------------------------------------------------------------------------------------ views
class View:
    """One off-screen PyVista renderer with the static cell and handles on everything that moves."""

    def __init__(self, size, close=False):
        import pyvista as pv
        self.close = close
        self.pl = pv.Plotter(off_screen=True, window_size=size)
        self.pl.set_background("white")
        self.pl.enable_anti_aliasing("fxaa")          # SSAA looks a little better but takes twice as long
        M = S.meshes()
        c = S.cell()
        self.cell = c
        pl = self.pl
        for n, m, col in M["world"]:
            if n.startswith(("chamber", "blue cabinet")):
                continue                       # drawn from params_r.ROOM below, with the rest of the atomizer
            op = 0.25 if n.startswith("base rail") else 0.30
            if n.startswith(("cone outlet", "joint")):
                op = 0.55
            pl.add_mesh(m, color=col, opacity=op, smooth_shading=True)
        for n, m, col, op in S.room_meshes():
            pl.add_mesh(m, color=col, opacity=op * (0.6 if close else 1.0), smooth_shading=True)
        for n, m, col in M["adapter"]:
            pl.add_mesh(m, color=col, opacity=0.55 if close else 0.7, smooth_shading=True, specular=0.3)
        for n, m, col in M["support"]:
            pl.add_mesh(m, color=col, opacity=0.85, smooth_shading=True)
        for m in S.pedestal_meshes(c):
            pl.add_mesh(m, color=S.GRAY, opacity=0.9)
        for m in S.stand_meshes(c):
            pl.add_mesh(m, color=S.GRAY, opacity=0.9)
        pl.add_mesh(pv.Plane(center=(-450, -700, S.ZF - 0.6), direction=(0, 0, 1), i_size=3800, j_size=2800),
                    color=(0.91, 0.91, 0.89))
        # moving groups: two pots (the full one starts on the machine, the clean one in the stand), the upper clamp
        # (one actor per open angle, one shown at a time), the cap, the gripper and the arm
        self.groups = {"pot": [], "clean": [], "cap": []}
        for key in ("pot", "clean"):
            for n, m, col in M["upper_gasket"] + M["pot"]:
                self.groups[key].append(pl.add_mesh(m, color=col, smooth_shading=True, specular=0.35))
        # the upper clamp: its fixed half (and the bracket that would hold it) don't move; the free half, the lever and
        # the latch's link are drawn per frame
        pl.add_mesh(S.dixon_meshes((0.0, 0.0, 0.0))["fixed"], color=S.HIGHLIGHT, specular=0.4)
        for n, m, col in M.get("cap", []):
            self.groups["cap"].append(pl.add_mesh(m, color=col, smooth_shading=True, specular=0.35))
        self.groups["cap"].append(pl.add_mesh(S.cap_toggle_mesh(), color=S.CLAMP_C, specular=0.4))
        self.arm_op = 0.2 if close else 1.0

    def set_T(self, key, T):
        for a in self.groups.get(key, []):
            if T is None:
                a.SetVisibility(False)
            else:
                a.SetVisibility(True)
                a.user_matrix = T

    def update(self, st):
        pl = self.pl
        self.set_T("pot", st["pot"])
        self.set_T("clean", st["clean"])
        self.set_T("cap", st.get("cap"))
        dm = S.dixon_meshes(st["clamp"])
        kw = dict(render=False)       # one render per frame, in shot(): add_mesh would render after each mesh
        pl.add_mesh(dm["free"], color=S.HIGHLIGHT, specular=0.4, name="clamp_free", **kw)
        pl.add_mesh(dm["lever"], color=(0.78, 0.33, 0.05), specular=0.4, name="clamp_lever", **kw)
        pl.add_mesh(dm["link"], color=(0.25, 0.25, 0.28), name="clamp_link", **kw)
        links, joints = S.arm_mesh(np.asarray(st["q"]))
        pl.add_mesh(links, color=S.UR_LINK, smooth_shading=True, opacity=self.arm_op, name="links", **kw)
        pl.add_mesh(joints, color=(0.55, 0.64, 0.78) if self.close else S.UR_JOINT, smooth_shading=True,
                    opacity=self.arm_op, name="joints", **kw)
        body, fingers = S.gripper_mesh(S.flange_T(np.asarray(st["q"])), st["gap"])
        pl.add_mesh(body, color=S.GRIP_C, opacity=0.25 if self.close else 0.8, name="grip", **kw)
        pl.add_mesh(fingers, color=(0.30, 0.32, 0.36), opacity=0.75 if self.close else 0.9, name="fingers", **kw)
        if st.get("hand"):
            pl.add_mesh(hand_mesh(st["hand"]), color=(0.92, 0.70, 0.56), opacity=0.6, name="hand",
                        smooth_shading=True, **kw)
        else:
            pl.remove_actor("hand", render=False)
        cam = st["cam_close" if self.close else "cam_wide"]
        pl.camera_position = [tuple(cam[0]), tuple(cam[1]), (0, 0, 1)]
        pl.camera.view_angle = cam[2]

    def shot(self):
        # PyVista's screenshot() renders only the first time; after that it returns the last render, which would be
        # the previous frame's camera
        self.pl.render()
        return self.pl.screenshot(None, return_img=True)


def mitten(T):
    """One ghost hand in the frame T (mm): the palm's center at T's origin, the palm facing +x of T, the fingers
    along +z of T and the forearm coming in along -z."""
    import pyvista as pv
    palm = pv.ParametricEllipsoid(14, 40, 52)
    thumb = pv.Cylinder(center=(10, -40, 12), direction=(0.3, -0.5, 0.8), radius=9, height=44, resolution=16)
    wrist = pv.Cylinder(center=(-6, 0, -95), direction=(0, 0, 1), radius=24, height=90, resolution=20)
    return pv.merge([palm, thumb, wrist]).transform(T, inplace=False)


def hand_mesh(hands):
    """A person's hands: hands is a list of (T, kind). kind 'pot': two hands round a pot whose frame is T, at mid
    height, palms in; kind 'one': a single hand (mitten(T))."""
    import pyvista as pv
    S_ = S
    parts = []
    for T, kind in hands:
        if kind == "pot":
            z = (S_.K.Z_SPOOL_TOP + S_.K.Z_SPOOL_BOT) / 2
            r = S_.K.SPOOL["od"] / 2 + 14.0
            for sx in (-1, 1):
                H_ = S_.Tr(sx * r, 0.0, z) @ (S_.Rz(180.0) if sx > 0 else np.eye(4))
                parts.append(mitten(T @ H_))
        else:
            parts.append(mitten(T))
    return pv.merge(parts)


# ------------------------------------------------------------------------------------------- composing
BADGES = {"person": ("BY HAND (a person)", (40, 110, 200)),
          "unsolved": ("NOT WORKED OUT YET", (214, 110, 20)),
          "arm": ("ARM PATH SOLVED", (40, 140, 70)),
          "proposed": ("PROPOSED, NOT BUILT", (105, 105, 115))}


def compose(img_l, img_r, st):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), "white")
    im.paste(Image.fromarray(img_l), (0, HEAD))
    im.paste(Image.fromarray(img_r), (VW_L, HEAD))
    d = ImageDraw.Draw(im)
    d.line([(VW_L, HEAD), (VW_L, HEAD + VH)], fill=(200, 200, 200), width=3)
    d.line([(0, HEAD - 1), (W, HEAD - 1)], fill=(215, 215, 215), width=2)
    # the simulation tag, top left, always
    f = font(30, True)
    tag = "SIMULATION"
    tw = d.textlength(tag, font=f)
    d.rounded_rectangle([18, 12, 18 + tw + 28, 12 + 48], radius=10, fill=(190, 30, 45))
    d.text((32, 18), tag, font=f, fill="white")
    sub = st.get("sub_wide", "Fixed UR10e in CB 154, catalog cup")
    d.text((18 + tw + 46, 21), sub, font=font(28), fill=(60, 60, 60))
    # the close-up's title and the step's badge
    d.text((VW_L + 20, 21), st.get("close_title", "Close-up"), font=font(28, True), fill=(60, 60, 60))
    # the caption band
    y0 = HEAD + VH
    d.rectangle([0, y0, W, H], fill=(28, 30, 34))
    step = st.get("step")
    x = 36
    if step:
        fs = font(34, True)
        lab = f"{step[0]}/{step[1]}"
        d.rounded_rectangle([x, y0 + 30, x + 104, y0 + 84], radius=12, fill=(70, 74, 82))
        d.text((x + 52 - d.textlength(lab, font=fs) / 2, y0 + 37), lab, font=fs, fill="white")
        x += 130
    # the step's badge, right of the caption: who does it, and whether the arm's path for it is solved
    right = W - 36
    b = st.get("badge")
    if b in BADGES:
        txt, col = BADGES[b]
        fb = font(34, True)
        bw = d.textlength(txt, font=fb)
        x0 = right - bw - 36
        d.rounded_rectangle([x0, y0 + 28, right, y0 + 86], radius=12, fill=col)
        d.text((x0 + 18, y0 + 36), txt, font=fb, fill="white")
        right = x0 - 24
    size = 52
    while size > 36 and d.textlength(st.get("caption", ""), font=font(size, True)) > right - x:
        size -= 2
    d.text((x, y0 + 26 + (52 - size) // 2), st.get("caption", ""), font=font(size, True), fill="white")
    size = 36
    while size > 26 and d.textlength(st.get("why", ""), font=font(size)) > W - 36 - x:
        size -= 2
    d.text((x, y0 + 104), st.get("why", ""), font=font(size), fill=(205, 208, 214))
    # 3-D callouts (already projected to the views' pixels): a dot on the point, a leader and a label
    for key, x_off in (("callouts_px", 0), ("callouts_close_px", VW_L)):
        for (ax, ay), (lx, ly), txt, *pinned in st.get(key, []):
            fl = font(26, True)
            tw = d.textlength(txt, font=fl)
            ax, lx = ax + x_off, lx + x_off
            ay, ly = ay + HEAD, ly + HEAD
            # a pinned label's box starts at its position; others sit on the side away from the point
            x0 = lx if (lx >= ax or (pinned and pinned[0])) else lx - tw - 14
            ex = x0 + tw / 2 if (pinned and pinned[0]) else lx
            d.line([(ax, ay), (ex, ly + 15)], fill=(40, 40, 40), width=3)
            d.ellipse([ax - 6, ay - 6, ax + 6, ay + 6], fill=(40, 40, 40))
            d.rounded_rectangle([x0 - 6, ly - 4, x0 + tw + 8, ly + 34], radius=8, fill=(255, 255, 255),
                                outline=(40, 40, 40), width=2)
            d.text((x0, ly), txt, font=fl, fill=(30, 30, 30))
    # a panel over both views (the opening and closing cards): a title and a few lines, fading in with st["panel_a"]
    pan = st.get("panel")
    if pan:
        a = float(st.get("panel_a", 1.0))
        title, lines = pan
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        do = ImageDraw.Draw(ov)
        ft, fl = font(50, True), font(42)
        wmax = max([do.textlength(title, font=ft)] + [do.textlength(ln, font=fl) for ln in lines]) + 120
        hh = 110 + 60 * len(lines) + 30
        x0, y_0 = (W - wmax) / 2, HEAD + (VH - hh) / 2
        do.rounded_rectangle([x0, y_0, x0 + wmax, y_0 + hh], radius=22, fill=(255, 255, 255, int(236 * a)),
                             outline=(150, 150, 150, int(255 * a)), width=2)
        do.text((x0 + 60, y_0 + 30), title, font=ft, fill=(20, 20, 20, int(255 * a)))
        for k, ln in enumerate(lines):
            do.text((x0 + 60, y_0 + 110 + 60 * k), ln, font=fl, fill=(45, 45, 45, int(255 * a)))
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    return im


def callouts_px(pl, items):
    """[(point px, label px, text, pinned)] for callouts given as (xyz, (dx, dy), text): the label offset from the
    point in px, or ("at", x, y), a label pinned at a place in the view (for labels on things that move)."""
    pts = project(pl, [p for p, _, _ in items])
    out = []
    for (x, y), (_, off, t) in zip(pts, items):
        if off[0] == "at":
            out.append(((x, y), (off[1], off[2]), t, True))
        else:
            out.append(((x, y), (x + off[0], y + off[1]), t, False))
    return out


def project(pl, pts):
    """Pixel positions (x, y from the top left) of 3-D points in a plotter's current camera."""
    import vtk
    ren = pl.renderer
    out = []
    for p in pts:
        c = vtk.vtkCoordinate()
        c.SetCoordinateSystemToWorld()
        c.SetValue(*p)
        x, y = c.GetComputedDisplayValue(ren)
        out.append((x, pl.window_size[1] - y))
    return out


# --------------------------------------------------------------------------------------------- frames
def shots(v, st):
    """The view's image for a frame. An unsolved change of the arm's configuration (st["q2"]) is drawn as a
    cross-fade between the two poses, not as a motion."""
    v.update(st)
    img = v.shot()
    if st.get("q2") is None:
        return img
    v.update(dict(st, q=st["q2"], gap=st.get("gap2", st["gap"])))
    img2 = v.shot()
    x = float(st["xf"])
    return (img.astype(np.float32) * (1 - x) + img2.astype(np.float32) * x).round().astype(np.uint8)


def render_frames(rng=None):
    import storyboard_v as SB
    seq = SB.build()
    FRAMES.mkdir(parents=True, exist_ok=True)
    a, b = (0, len(seq)) if rng is None else rng
    b = min(b, len(seq))
    vl = View((VW_L, VH), close=False)
    vr = View((VW_R, VH), close=True)
    t0 = time.time()
    for i in range(a, b):
        st = seq[i]
        il, ir = shots(vl, st), shots(vr, st)
        if st.get("callouts"):
            st["callouts_px"] = callouts_px(vl.pl, st["callouts"])
        if st.get("callouts_close"):
            st["callouts_close_px"] = callouts_px(vr.pl, st["callouts_close"])
        compose(il, ir, st).save(FRAMES / f"f{i:05d}.png", compress_level=1)
        if (i - a) % 60 == 0:
            print(f"frame {i} of {a}-{b} ({time.time() - t0:.0f} s)", flush=True)
    vl.pl.close()
    vr.pl.close()
    (OUT / "frames.json").parent.mkdir(parents=True, exist_ok=True)
    print(f"rendered {b - a} frames in {time.time() - t0:.0f} s", flush=True)


def encode(name="catalog_cup_ur10e"):
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    OUT.mkdir(parents=True, exist_ok=True)
    mp4 = OUT / f"{name}.mp4"
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(FRAMES / "f%05d.png"),
                    "-c:v", "libx264", "-preset", "slow", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart",
                    str(mp4)], check=True)
    print("wrote", mp4, mp4.stat().st_size // 1024, "kB")
    return mp4


def contact(mp4=None, n=24, name="contact_sheet"):
    """A sheet of n frames sampled evenly from the encoded file (what was checked before uploading)."""
    import imageio_ffmpeg
    from PIL import Image, ImageDraw
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    mp4 = mp4 or OUT / "catalog_cup_ur10e.mp4"
    tmp = Path("/tmp/catalog_video_sample")
    tmp.mkdir(exist_ok=True)
    for f_ in tmp.glob("*.png"):
        f_.unlink()
    dur = float(subprocess.run([ff, "-i", str(mp4)], capture_output=True, text=True).stderr.split("Duration: ")[1]
                .split(",")[0].split(":")[-1]) + 60 * float(subprocess.run(
                    [ff, "-i", str(mp4)], capture_output=True, text=True).stderr.split("Duration: ")[1].split(":")[1])
    ts = [dur * (k + 0.5) / n for k in range(n)]
    for k, t in enumerate(ts):
        subprocess.run([ff, "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1",
                        str(tmp / f"s{k:03d}.png")], check=True)
    cols, w = 4, 480
    h = int(w * H / W)
    rows = math.ceil(n / cols)
    sheet = Image.new("RGB", (cols * w, rows * (h + 28)), "white")
    d = ImageDraw.Draw(sheet)
    for k in range(n):
        im = Image.open(tmp / f"s{k:03d}.png").resize((w, h))
        x, y = (k % cols) * w, (k // cols) * (h + 28)
        sheet.paste(im, (x, y + 28))
        d.text((x + 6, y + 4), f"{int(ts[k] // 60)}:{ts[k] % 60:04.1f}", font=font(18, True), fill="black")
    sheet.save(OUT / f"{name}.png")
    print("wrote", OUT / f"{name}.png", f"({dur:.1f} s)")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "frames"
    if what == "frames":
        rng = None
        if len(sys.argv) > 2:
            a_, b_ = sys.argv[2].split(":")
            rng = (int(a_), int(b_))
        render_frames(rng)
    elif what == "encode":
        encode()
    elif what == "contact":
        contact()
