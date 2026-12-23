"""Find where a narrow camera's picture sits inside a wide camera's picture.

Two cameras side by side, one with a longer lens: locate() finds the rectangle of the wide picture that the narrow
one shows. It slides a shrunken copy of the narrow picture over the wide one, at a range of sizes, and scores each
place by normalized cross-correlation: zero-mean, so the two cameras' different exposure and white balance don't
matter. numpy's FFT does the sliding, so a search takes a few tens of milliseconds at the default working size.

It reports a match as confident only if the best place scores high, clearly beats the next best place elsewhere,
is not at the smallest or largest size tried, and the narrow picture has enough detail to match at all (a dark
chamber doesn't). Otherwise the caller should not draw the rectangle. Nothing here is specific to a camera or a lab.

    from locate import locate
    m = locate(wide_frame, narrow_frame, scale=0.167)   # frames: H x W (gray) or H x W x 3/4 (B, G, R[, X]) uint8
    if m["ok"]:
        x, y, w, h = m["box"]                           # fractions of the wide picture's width and height

scale is the narrow view's width as a share of the wide one's, roughly: the ratio of the two lenses' focal lengths
divided by the ratio of the sensors' widths. The search covers scale / spread to scale * spread, since lenses and
focusing change it, and a wide-angle lens's distortion changes it across the picture.

The two cameras are side by side, so the match is right for the distance of what the narrow camera sees. Things
nearer or farther than that sit sideways from where the rectangle puts them by about f * b * |1/Z - 1/Z_match|
pixels, for a baseline b between the lenses and a wide camera with f pixels per radian.
"""
import numpy as np


def gray(frame):
    """A frame as 2-D float32: from H x W, or from H x W x 3 or 4 in B, G, R(, X) byte order."""
    if frame.ndim == 2:
        return frame.astype(np.float32)
    f = frame[..., :3].astype(np.float32)
    return f[..., 0] * 0.114 + f[..., 1] * 0.587 + f[..., 2] * 0.299


def shrink(img, w, h):
    """A 2-D array shrunk to h x w, each output pixel the mean of the input pixels under it."""
    H, W = img.shape
    w, h = min(w, W), min(h, H)
    S = _integral(img)
    ys = np.floor(np.linspace(0, H, h + 1) + 0.5).astype(int)  # rounding halves up: every bin at least 1 pixel
    xs = np.floor(np.linspace(0, W, w + 1) + 0.5).astype(int)
    y0, y1, x0, x1 = ys[:-1], ys[1:], xs[:-1], xs[1:]
    total = S[y1][:, x1] - S[y0][:, x1] - S[y1][:, x0] + S[y0][:, x0]
    return (total / ((y1 - y0)[:, None] * (x1 - x0)[None, :])).astype(np.float32)


def _integral(img):
    S = np.zeros((img.shape[0] + 1, img.shape[1] + 1), np.float64)
    np.cumsum(np.cumsum(img, 0, dtype=np.float64), 1, out=S[1:, 1:])
    return S


def _box(S, h, w):
    """Sums over every h x w window, from an integral image."""
    return S[h:, w:] - S[:-h, w:] - S[h:, :-w] + S[:-h, :-w]


def _fast_len(n):
    """The smallest 2^a 3^b 5^c at least n: sizes numpy's FFT does quickly."""
    best = 1 << max(0, (n - 1).bit_length())
    p5 = 1
    while p5 < best:
        p35 = p5
        while p35 < best:
            m = p35
            while m < n:
                m *= 2
            best = min(best, m)
            p35 *= 3
        p5 *= 5
    return best


class _Image:
    """The wide picture, prepared once for matching templates of any size against it."""

    def __init__(self, img):
        self.img = img
        self.H, self.W = img.shape
        self.fshape = (_fast_len(self.H), _fast_len(self.W))
        self.F = np.fft.rfft2(img, self.fshape)
        self.S1 = _integral(img)
        self.S2 = _integral(img.astype(np.float64) ** 2)

    def ncc(self, t):
        """Zero-mean normalized cross-correlation of template t at every place it fits wholly inside the picture."""
        h, w = t.shape
        t = t.astype(np.float64) - t.mean()
        tnorm = np.sqrt((t * t).sum())
        corr = np.fft.irfft2(self.F * np.conj(np.fft.rfft2(t, self.fshape)), self.fshape)[:self.H - h + 1,
                                                                                         :self.W - w + 1]
        n = h * w
        s1 = _box(self.S1, h, w)
        var = np.maximum(_box(self.S2, h, w) - s1 * s1 / n, 0.0)
        den = np.sqrt(var) * tnorm
        out = np.zeros_like(corr)
        ok = den > 1e-3 * n
        out[ok] = corr[ok] / den[ok]
        return out


def _peak(m, y, x):
    """Sub-pixel peak position by fitting a parabola through the best value and its neighbors."""
    def off(a, b, c):
        d = a - 2 * b + c
        return 0.0 if d >= 0 else max(-0.5, min(0.5, 0.5 * (a - c) / d))
    dy = off(m[y - 1, x], m[y, x], m[y + 1, x]) if 0 < y < m.shape[0] - 1 else 0.0
    dx = off(m[y, x - 1], m[y, x], m[y, x + 1]) if 0 < x < m.shape[1] - 1 else 0.0
    return y + dy, x + dx


def locate(wide, narrow, scale, spread=1.25, steps=9, work_width=400, min_score=0.6, min_margin=0.08,
           min_detail=4.0):
    """Where the narrow picture sits in the wide one. Returns a dict:

    ok      True for a confident match (draw the rectangle), False otherwise (don't)
    box     (x, y, w, h) as fractions of the wide picture's width and height (also when not ok, for the log)
    score   normalized cross-correlation at the best place: 1 is a perfect match, 0 no likeness
    margin  score minus the best score at least half a rectangle away: small means a repeating or blank scene
    scale   the narrow view's width as a share of the wide one's, at the best match
    why     why it isn't confident, or ""
    """
    nar = gray(narrow)
    k = min(1.0, work_width / wide.shape[1])
    Wd, Hd = max(16, round(wide.shape[1] * k)), max(16, round(wide.shape[0] * k))
    aspect = nar.shape[0] / nar.shape[1]

    def template(s):
        w = max(8, round(s * Wd))
        return shrink(nar, w, max(8, round(w * aspect)))

    detail = float(template(scale).std())
    if detail < min_detail:
        return {"ok": False, "box": None, "score": 0.0, "margin": 0.0, "scale": scale,
                "why": f"too little detail in the narrow picture (contrast {detail:.1f} of 255)"}

    img = _Image(shrink(gray(wide), Wd, Hd))  # after the detail check, the usual reason to stop (a dark chamber)

    def best_at(s):
        t = template(s)
        if t.shape[0] >= Hd or t.shape[1] >= Wd:
            return None
        m = img.ncc(t)
        i = int(np.argmax(m))
        y, x = divmod(i, m.shape[1])
        return float(m[y, x]), s, y, x, m, t.shape

    sizes = scale * np.geomspace(1 / spread, spread, steps)
    found = [r for r in (best_at(s) for s in sizes) if r]
    if not found:
        return {"ok": False, "box": None, "score": 0.0, "margin": 0.0, "scale": scale,
                "why": "the narrow view is as big as the wide one at this scale"}
    best = max(found, key=lambda r: r[0])
    at_edge = best[1] in (sizes[0], sizes[-1])  # the true size is likely outside the range: a chance likeness
    step = spread ** (2.0 / max(1, steps - 1))
    for s in (best[1] / step ** 0.5, best[1] * step ** 0.5):  # halfway to the neighboring scales
        r = best_at(s)
        if r and r[0] > best[0]:
            best = r
    score, s, y, x, m, (th, tw) = best
    # The best score at least half a rectangle away: a blank or repeating scene scores high in many places
    masked = m.copy()
    masked[max(0, y - th // 2):y + th // 2 + 1, max(0, x - tw // 2):x + tw // 2 + 1] = -1.0
    second = float(masked.max()) if masked.size else -1.0
    margin = score - second
    py, px = _peak(m, y, x)
    box = (px / Wd, py / Hd, tw / Wd, th / Hd)
    why = ""
    if score < min_score:
        why = f"weak match (score {score:.2f}, needs {min_score:.2f})"
    elif margin < min_margin:
        why = f"not unique (score {score:.2f}, {second:.2f} elsewhere)"
    elif at_edge:
        why = f"best at the edge of the sizes tried ({tw / Wd:.3f} of the width): check the scale"
    return {"ok": not why, "box": box, "score": score, "margin": margin, "scale": tw / Wd, "why": why}
