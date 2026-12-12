"""How many sub-size ASTM E8 flat bars fit one build of a commercial LPBF machine.

Bars lie flat in parallel rows (any in-plane angle), stand upright, or tilt in a vertical plane.
Footprints:
  * blank: 104 x 13 mm, 11 mm tall -- FT-1T3's machining blank (fast-track README, FT-1T3 table);
  * net:   100 x 10 mm, 6 mm thick -- the E8 sub-size specimen itself (overall length 100 mm,
           grip width 10 mm, thickness <= 6 mm), printed near net shape.
Gap between bars 3 mm and margin to the build area's edge 2 mm (assumptions; machines differ). FT-1T3 itself
puts three blanks on a 112 x 51 mm plate with 6 mm gaps and no margin along y.
"""
import functools
import math

GAP = 3.0
MARGIN = 2.0
UPRIGHT_ALLOW = 2.0   # mm of build height above the bar's length for a standing bar (assumption)
BLANK = (104.0, 13.0, 11.0)   # length, width, height (mm)
NET = (100.0, 10.0, 6.0)


def _chord(shape, a, b, theta, y):
    """x-interval of the build area (rotated by -theta) on the line at height y; None if empty."""
    c, s = math.cos(theta), math.sin(theta)
    if shape == "round":
        r = a / 2.0
        if abs(y) >= r:
            return None
        h = math.sqrt(r * r - y * y)
        return (-h, h)
    # rectangle a x b centered at 0, rotated by -theta: intersect the line with 4 half-planes
    lo, hi = -1e9, 1e9
    # points p = (x, y) in the rotated frame map back to (x c - y s, x s + y c) ... we need |X|<=a/2, |Y|<=b/2
    for (ux, uy, lim) in ((c, -s, a / 2.0), (s, c, b / 2.0)):
        # constraint |ux*x + uy*y| <= lim
        k0 = uy * y
        if abs(ux) < 1e-12:
            if abs(k0) > lim:
                return None
            continue
        x1, x2 = (-lim - k0) / ux, (lim - k0) / ux
        lo, hi = max(lo, min(x1, x2)), min(hi, max(x1, x2))
    return (lo, hi) if hi > lo else None


def _band_fits(shape, a, b, theta, y0, w, length):
    """True if a length x w rectangle (rows along x) fits between y0 and y0+w somewhere along x.
    For a convex region the left boundary is convex and the right one concave in y, so the band's
    two edges bound the free interval."""
    lo, hi = -1e9, 1e9
    for y in (y0, y0 + w):
        iv = _chord(shape, a, b, theta, y)
        if iv is None:
            return False
        lo, hi = max(lo, iv[0]), min(hi, iv[1])
    return hi - lo >= length - 1e-9


def _edge(fits, y_in, y_out, tol=1e-6):
    """Bisect between a feasible offset y_in and an infeasible y_out to the boundary of the feasible interval."""
    while abs(y_out - y_in) > tol:
        mid = (y_in + y_out) / 2
        if fits(mid):
            y_in = mid
        else:
            y_out = mid
    return y_in


def flat_count(shape, a, b, length, width, gap=GAP, margin=MARGIN, step=0.02, coarse=1.0):
    """Most parallel bars that fit flat; a, b are the plate's x, y (b ignored for round, a = diameter).
    The positions where one bar fits form a convex set, so the feasible row offsets are one interval
    [y_lo, y_hi]; the count is floor((y_hi - y_lo) / (width + gap)) + 1. The interval is found with a coarse
    scan and its two ends by bisection; a fine scan (step) runs only if the coarse one finds nothing."""
    a2, b2 = a - 2 * margin, (b - 2 * margin if b else None)
    if a2 <= 0:
        return 0, 0.0
    ext = math.hypot(a2, b2 or a2)
    best, best_t = 0, 0.0
    for deg in (range(0, 91, 1) if shape == "rect" else (0,)):
        t = math.radians(deg)

        def fits(y):
            return _band_fits(shape, a2, b2, t, y, width, length)
        hit = None
        for st in (coarse, step):
            ys = [-ext / 2 + i * st for i in range(int(ext / st) + 1)]
            ok = [y for y in ys if fits(y)]
            if ok:
                hit = (ok[0], ok[-1], st)
                break
        if hit is None:
            continue
        y_lo = _edge(fits, hit[0], hit[0] - hit[2])
        y_hi = _edge(fits, hit[1], hit[1] + hit[2])
        n = int((y_hi - y_lo + 1e-9) // (width + gap)) + 1
        if n > best:
            best, best_t = n, deg
    return best, best_t


def upright_count(shape, a, b, height, bar, gap=GAP, margin=MARGIN):
    """Bars standing on end (footprint width x thickness) if the build height takes the bar's length."""
    length, width, thick = bar
    if height < length + UPRIGHT_ALLOW:
        return 0
    a2, b2 = a - 2 * margin, (b - 2 * margin if b else a - 2 * margin)
    px, py = width + gap, thick + gap
    n = 0
    nx, ny = int((a2 + gap) // px), int((b2 + gap) // py)
    for i in range(nx):
        for j in range(ny):
            x0 = -a2 / 2 + i * px
            y0 = -b2 / 2 + j * py
            corners = [(x0, y0), (x0 + width, y0), (x0, y0 + thick), (x0 + width, y0 + thick)]
            if shape == "round":
                if all(math.hypot(x, y) <= a2 / 2 for x, y in corners):
                    n += 1
            else:
                n += 1
    return n


def _free_len(shape, a2, b2, t, y0, w):
    """Length of the strip y0..y0+w (rows along x, plate rotated by -t) that lies inside the plate."""
    lo, hi = -1e9, 1e9
    for y in (y0, y0 + w):
        iv = _chord(shape, a2, b2, t, y)
        if iv is None:
            return 0.0
        lo, hi = max(lo, iv[0]), min(hi, iv[1])
    return max(0.0, hi - lo)


def max_span(shape, a, b, width, margin=MARGIN, coarse=0.5):
    """Longest bar of this width that lies flat anywhere in the build area (mm). The free length is concave in the
    strip's offset, so a coarse scan and a ternary search around its best point find the maximum for each angle."""
    a2, b2 = a - 2 * margin, (b - 2 * margin if b else None)
    if a2 <= 0:
        return 0.0
    ext = math.hypot(a2, b2 or a2)
    best = 0.0
    for deg in (range(0, 91, 1) if shape == "rect" else (0,)):
        t = math.radians(deg)
        ys = [-ext / 2 + i * coarse for i in range(int(ext / coarse) + 1)]
        vals = [_free_len(shape, a2, b2, t, y, width) for y in ys]
        k = max(range(len(ys)), key=lambda i: vals[i])
        if vals[k] <= 0:
            continue
        lo, hi = ys[k] - coarse, ys[k] + coarse
        for _ in range(60):
            m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            if _free_len(shape, a2, b2, t, m1, width) < _free_len(shape, a2, b2, t, m2, width):
                lo = m1
            else:
                hi = m2
        best = max(best, vals[k], _free_len(shape, a2, b2, t, (lo + hi) / 2, width))
    return best


def tilted_ok(shape, a, b, height, bar, margin=MARGIN):
    """Smallest tilt (deg from the plate) at which one bar fits in the build volume, or None.
    The bar's in-plane extent L cos(t) + T sin(t) must fit the longest flat span for its width, and its height
    L sin(t) + T cos(t) the build height."""
    length, width, thick = bar
    span = max_span(shape, a, b, width, margin)
    for deg in range(0, 91):
        al = math.radians(deg)
        horiz = length * math.cos(al) + thick * math.sin(al)
        vert = length * math.sin(al) + thick * math.cos(al)
        if horiz <= span and vert <= height:
            return deg
    return None


@functools.lru_cache(maxsize=None)
def bars(shape, x, y, z):
    """Summary for one build volume (round: x = diameter, y ignored)."""
    nb, tb = flat_count(shape, x, y, BLANK[0], BLANK[1])
    if z < BLANK[2]:
        nb = 0
    nn, tn = flat_count(shape, x, y, NET[0], NET[1])
    up = upright_count(shape, x, y, z, NET)
    tilt = tilted_ok(shape, x, y, z, NET)
    return dict(flat_blank=nb, flat_blank_deg=tb, flat_net=nn, flat_net_deg=tn, upright_net=up,
                tilt_deg=tilt)


if __name__ == "__main__":
    for name, args in [("FT-1T3 plate 112x51", ("rect", 112, 51, 40)), ("Ø100x80", ("round", 100, None, 80)),
                       ("Ø120x100", ("round", 120, None, 100)), ("90x90x80", ("rect", 90, 90, 80)),
                       ("100x100x100", ("rect", 100, 100, 100)), ("Ø100x95", ("round", 100, None, 95)),
                       ("125^3", ("rect", 125, 125, 125)), ("250x250x215", ("rect", 250, 250, 215))]:
        print(f"{name:22s}", bars(*args))
