"""Slide frames for the decision video: a title band that states the slide's one message, and one piece of evidence
under it (a render, a listing, a quote screenshot, a chart, a few large numbers, a short table, or an animation clip).

Text is drawn with PIL on the finished frame. Every string goes through `put`, which refuses sizes under the theme's
floors and records what it drew in TEXT_LOG, so `qa.py` can report the smallest text of every slide.
"""
from __future__ import annotations

import re

from pathlib import Path

from PIL import Image, ImageDraw

import theme as T

TEXT_LOG: list[dict] = []
_CUR = {"slide": ""}


def begin(slide_id: str):
    _CUR["slide"] = slide_id


# ------------------------------------------------------------------------------------------------ text
def width(s: str, px: int, weight="regular") -> int:
    return int(T.font(px, weight).getlength(s))


_UNIT = re.compile(r"(?<=\d) (?=(%|K\b|W\b|Hz\b|mm\b|µm\b|m/s\b|L/min|kg\b|Pa\b|h\b|°C|kN|GPa|MPa|mJ|V\b|A\b|s\b|"
                   r"cm³|nodes\b|cells\b|layers\b|weeks\b|working\b))")


def glue(s: str) -> str:
    """Keep a number with its unit on one line (a no-break space between them)."""
    return _UNIT.sub("\u00a0", s)


def wrap(s: str, px: int, weight: str, max_w: int) -> list[str]:
    s = glue(s)
    out = []
    for para in s.split("\n"):
        line = ""
        for word in para.split(" "):
            trial = (line + " " + word).strip()
            if width(trial, px, weight) <= max_w or not line:
                line = trial
            else:
                out.append(line)
                line = word
        out.append(line)
    return out


def put(d: ImageDraw.ImageDraw, xy, s: str, px: int, weight="regular", fill=T.INK, anchor="la", role="body",
        max_w: int | None = None, leading: float = 1.28) -> int:
    """Draw text (wrapped to max_w if given). Returns the y just under the last line."""
    floor = T.MIN_TITLE_PX if role == "title" else T.MIN_BODY_PX
    if px < floor:
        raise ValueError(f"{_CUR['slide']}: {role} text at {px} px is under the {floor} px floor: {s[:40]!r}")
    lines = wrap(s, px, weight, max_w) if max_w else s.split("\n")
    x, y = xy
    f = T.font(px, weight)
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill, anchor=anchor)
        y += int(px * leading)
    TEXT_LOG.append({"slide": _CUR["slide"], "role": role, "px": px, "pt": round(T.pt(px), 1), "text": s[:60]})
    return y


TAG_PAD = 12                     # px of wash either side of a tag's word
EST_BG = "#fdecc4"               # the wash behind an "estimate" tag (the light step of the warning hue)


def put_rich(d: ImageDraw.ImageDraw, xy, runs, px: int, max_w: int, leading: float = 1.30, role="body") -> int:
    """Wrapped text made of runs (text, weight, color[, wash]): a label in semibold, then its text, then perhaps a tag.
    A run with a wash is one unbreakable token drawn on a rounded wash (a status tag such as "estimate").
    Refuses sizes under the floor like `put`. Returns the y just under the last line."""
    floor = T.MIN_TITLE_PX if role == "title" else T.MIN_BODY_PX
    if px < floor:
        raise ValueError(f"{_CUR['slide']}: {role} text at {px} px is under the {floor} px floor: {runs[0][0][:40]!r}")
    toks = []
    for run in runs:
        text, weight, color, *wash = run
        wash = wash[0] if wash else None
        if wash:
            toks.append((text, weight, color, wash))
        else:
            toks.extend((w, weight, color, None) for w in glue(text).split(" ") if w)
    lines, line, lw = [], [], 0.0
    for tok in toks:
        f = T.font(px, tok[1])
        tw = f.getlength(tok[0]) + (2 * TAG_PAD if tok[3] else 0)
        sp = f.getlength(" ") * (1.6 if tok[3] else 1.0) if line else 0.0
        if line and lw + sp + tw > max_w:
            lines.append(line)
            line, lw, sp = [], 0.0, 0.0
        line.append((tok, sp, tw))
        lw += sp + tw
    if line:
        lines.append(line)
    x0, y = xy
    for ln in lines:
        x = x0
        for (word, weight, color, wash), sp, tw in ln:
            x += sp
            if wash:
                d.rounded_rectangle([x, y - 5, x + tw, y + px + 9], radius=(px + 14) // 2, fill=wash)
                d.text((x + TAG_PAD, y), word, font=T.font(px, weight), fill=color)
            else:
                d.text((x, y), word, font=T.font(px, weight), fill=color)
            x += tw
        y += int(px * leading)
    TEXT_LOG.append({"slide": _CUR["slide"], "role": role, "px": px, "pt": round(T.pt(px), 1),
                     "text": " ".join(r[0] for r in runs)[:60]})
    return y


def fit_px(s: str, weight: str, max_w: int, sizes) -> int:
    """The largest size in `sizes` at which s fits max_w on one line (else the smallest)."""
    for px in sizes:
        if width(s, px, weight) <= max_w:
            return px
    return sizes[-1]


# ------------------------------------------------------------------------------------------------ frame parts
def canvas() -> Image.Image:
    return Image.new("RGB", (T.W, T.H), T.SURFACE)


def title_band(img: Image.Image, title: str, sub: str | None = None, progress: float | None = None,
               ticks=()):
    """The slide's message, top left, on one or two lines; an optional second line (an animation's step) in gray."""
    d = ImageDraw.Draw(img)
    max_w = T.W - 2 * T.MARGIN
    if sub:
        px = fit_px(title, "semibold", max_w, (52, 48, 46))
        d.rectangle([0, 0, T.W, T.BAND], fill=T.SURFACE)
        put(d, (T.MARGIN, 34), title, px, "semibold", role="title", max_w=max_w)
        if width(sub, 36, "regular") > max_w:       # a second line would run under the picture: shorten the caption
            raise ValueError(f"{_CUR['slide']}: the caption needs more than one line: {sub!r}")
        put(d, (T.MARGIN, 34 + int(px * 1.36)), sub, 36, "regular", fill=T.INK2, max_w=max_w)
    else:
        one = [px for px in (56, 52, 48) if width(title, px, "semibold") <= max_w]
        if one:
            px = one[0]
            put(d, (T.MARGIN, (T.BAND - px) // 2 - 4), title, px, "semibold", role="title")
        else:
            px = 48 if len(wrap(title, 48, "semibold", max_w)) <= 2 else 46
            lines = wrap(title, px, "semibold", max_w)
            if len(lines) > 2:
                raise ValueError(f"{_CUR['slide']}: title needs {len(lines)} lines at {px} px: {title!r}")
            y0 = (T.BAND - int(px * 1.22) * len(lines)) // 2 + 2
            put(d, (T.MARGIN, y0), "\n".join(lines), px, "semibold", role="title", leading=1.22)
    if progress is not None:                       # a thin bar along the bottom edge: where we are in the video
        y = T.H - 6
        d.rectangle([0, y, T.W, T.H], fill=T.GRID)
        d.rectangle([0, y, int(T.W * progress), T.H], fill=T.ACCENT)
        for t in ticks:
            d.rectangle([int(T.W * t) - 1, y, int(T.W * t) + 1, T.H], fill=T.SURFACE)
    return img


def paste_fit(img: Image.Image, src: Image.Image, box, align="center", border=False, upscale=1.6):
    """Paste src scaled to fit box = (x0, y0, x1, y1), keeping its aspect. Returns the pasted rectangle."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    s = min(bw / src.width, bh / src.height, upscale)
    w, h = max(1, int(src.width * s)), max(1, int(src.height * s))
    im = src.convert("RGB").resize((w, h), Image.LANCZOS)
    x = x0 + (bw - w) // 2 if align == "center" else (x0 if align == "left" else x1 - w)
    y = y0 + (bh - h) // 2
    img.paste(im, (x, y))
    if border:
        ImageDraw.Draw(img).rectangle([x - 1, y - 1, x + w, y + h], outline=T.AXIS, width=1)
    return (x, y, x + w, y + h)


def chip(d, xy, s, px=34, fill=T.WASH, ink=T.INK2, anchor="l", weight="medium", pad=(18, 10)):
    """A small rounded label (a status word such as "estimate", "quoted Dec 11", "simulated")."""
    w = width(s, px, weight) + 2 * pad[0]
    h = px + 2 * pad[1] + 6
    x, y = xy
    if anchor == "r":
        x -= w
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    put(d, (x + pad[0], y + pad[1]), s, px, weight, fill=ink)
    return (x, y, x + w, y + h)


# ------------------------------------------------------------------------------------------------ content kinds
CONTENT = (T.MARGIN, T.BAND + 10, T.W - T.MARGIN, T.H - 50)      # the box under the title band
PANEL_X = 1220                   # a side panel (tool and setup, how to read it) runs from here to the right margin
PANEL = (PANEL_X, T.BAND + 14, T.W - 48, 992)
CHART_BESIDE = (1200, 820)       # a chart's picture beside the panel: x 0-1200, y 180-1000
REF_Y = 1010                     # the reference line under everything


def box(spec) -> tuple:
    """The box the slide's evidence goes in: narrower beside a side panel, shorter above a reference line."""
    x0, y0, x1, y1 = CONTENT
    if spec.get("panel"):
        x1 = PANEL_X - 40
    if spec.get("ref"):
        y1 = min(y1, REF_Y - 22)
    return (x0, y0, x1, y1)


def draw_panel(img, p: dict):
    """The side panel: a heading and labeled items, each item a label in semibold and its text; an item marked est
    carries an "estimate" tag. Raises if the items overflow the panel (split the slide instead of shrinking)."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = PANEL
    d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=T.WASH)
    x, y, mw = x0 + 30, y0 + 24, (x1 - x0) - 60
    if p.get("head"):
        y = put(d, (x, y), p["head"], 40, "semibold", fill=T.INK, max_w=mw) + 8
    px = p.get("px", 34)
    for it in p["items"]:
        runs = []
        if it.get("k"):
            runs.append((it["k"] + ":", "semibold", T.INK))
        runs.append((it["v"], "regular", T.INK))
        if it.get("est"):
            runs.append(("estimate", "medium", T.INK, EST_BG))
        y = put_rich(d, (x, y), runs, px, mw) + p.get("gap", 16)
    if y - p.get("gap", 16) > y1 - 14:
        raise ValueError(f"{_CUR['slide']}: the panel {p.get('head')!r} overflows by {y - p.get('gap', 16) - y1 + 14} px")


def draw_ref(img, ref: str):
    """The reference line: the tool and the file the numbers come from, in one line under the evidence."""
    d = ImageDraw.Draw(img)
    s = ref if ref.startswith(("Source", "Sources")) else "Source: " + ref
    if width(s, 34, "regular") > T.W - 2 * T.MARGIN:
        raise ValueError(f"{_CUR['slide']}: the reference line is too long for one line: {s!r}")
    put(d, (T.MARGIN, REF_Y + 8), s, 34, "regular", fill=T.INK2)


def k_hero(img, spec):
    """A chapter opener or a closing statement: one large line, one supporting line."""
    d = ImageDraw.Draw(img)
    y = 420
    if spec.get("kicker"):
        put(d, (T.MARGIN, y - 90), spec["kicker"], 40, "medium", fill=T.ACCENT)
    y = put(d, (T.MARGIN, y), spec["big"], spec.get("big_px", 84), "semibold", role="title",
            max_w=T.W - 2 * T.MARGIN, leading=1.18)
    if spec.get("small"):
        put(d, (T.MARGIN, y + 28), spec["small"], 40, "regular", fill=T.INK2, max_w=T.W - 2 * T.MARGIN - 200,
            leading=1.4)


def k_image(img, spec):
    """One image, as large as it fits; optional chips (status words) at the top right and a caption underneath."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box(spec)
    cap = spec.get("caption")
    chips = list(spec.get("chips", ()))
    if cap:
        y1 -= 70
    if chips:
        y1 -= 84
    src = Image.open(spec["path"])
    if spec.get("crop"):
        src = src.crop(tuple(spec["crop"]))
    r = paste_fit(img, src, (x0, y0, x1, y1), border=spec.get("border", False), upscale=spec.get("upscale", 1.6),
                  align=spec.get("align", "center"))
    if cap:
        put(d, ((x0 + x1) // 2, y1 + 18), cap, 36, "regular", fill=T.INK2, anchor="ma")
    if chips:                                    # a row of chips under the image, centered: never over its text
        gap, pad = 18, 18
        ws = [width(c, 34, "medium") + 2 * pad for c in chips]
        if sum(ws) + gap * (len(chips) - 1) > x1 - x0:
            raise ValueError(f"{_CUR['slide']}: the chips are wider than the slide: {chips}")
        x = (x0 + x1 - sum(ws) - gap * (len(chips) - 1)) // 2
        yy = y1 + (88 if cap else 22)
        for c, w_ in zip(chips, ws):
            chip(d, (x, yy), c, anchor="l")
            x += w_ + gap
    return r


def k_images(img, spec):
    """Two or three images side by side, each with a short label under it."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box(spec)
    items = spec["items"]
    n = len(items)
    gap = 40
    cw = (x1 - x0 - gap * (n - 1)) // n
    lab_h = 120 if any(it.get("note") for it in items) else 70
    for i, it in enumerate(items):
        bx0 = x0 + i * (cw + gap)
        src = Image.open(it["path"])
        if it.get("crop"):
            src = src.crop(tuple(it["crop"]))
        paste_fit(img, src, (bx0, y0, bx0 + cw, y1 - lab_h), border=it.get("border", False))
        ty = y1 - lab_h + 14
        hl = it.get("highlight")
        put(d, (bx0 + cw // 2, ty), it["label"], 38, "semibold" if hl else "medium", fill=T.INK, anchor="ma")
        if it.get("note"):
            put(d, (bx0 + cw // 2, ty + 52), it["note"], 34, "regular", fill=T.INK2, anchor="ma")
        if hl:
            d.rectangle([bx0, y1 - 6, bx0 + cw, y1], fill=T.ACCENT)


def k_tiles(img, spec):
    """A row of stat tiles: label, value, note. For a handful of headline numbers (the dataviz skill's KPI row)."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box(spec)
    tiles = spec["tiles"]
    n = len(tiles)
    gap = 36
    tw = (x1 - x0 - gap * (n - 1)) // n
    th = spec.get("tile_h", 420)
    ty = y0 + spec.get("top", 150)
    for i, t in enumerate(tiles):
        tx = x0 + i * (tw + gap)
        hl = t.get("highlight")
        d.rounded_rectangle([tx, ty, tx + tw, ty + th], radius=18,
                            fill=t.get("fill") or (T.BLUE_LIGHT if hl else T.WASH))
        put(d, (tx + 32, ty + 30), t["label"], 36, "medium", fill=T.INK2, max_w=tw - 64)
        vpx = fit_px(t["value"], "semibold", tw - 64, (96, 84, 72, 64, 56, 48))
        put(d, (tx + 32, ty + 150), t["value"], vpx, "semibold")
        if t.get("note"):
            put(d, (tx + 32, ty + 150 + int(vpx * 1.25) + 12), t["note"], 34, "regular", fill=T.INK2, max_w=tw - 64,
                leading=1.3)
    if spec.get("foot"):
        put(d, (x0, ty + th + 40), spec["foot"], 36, "regular", fill=T.INK2, max_w=x1 - x0, leading=1.35)


def k_table(img, spec):
    """A short table with large cells: the side-by-side summary. One column may be emphasized (the recommendation);
    cells are short strings; an optional mark per cell ("good", "warn", "bad") draws a status dot beside the words."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box(spec)
    cols, rows = spec["cols"], spec["rows"]
    lab_w = spec.get("label_w", 330)
    cw = (x1 - x0 - lab_w) // len(cols)
    head_h = spec.get("head_h", 120)
    rh = min(spec.get("row_h", 104), (y1 - y0 - head_h) // max(1, len(rows)))
    px = spec.get("px", 36)
    hl = spec.get("highlight")
    upto = spec.get("upto")                      # beats: draw only the first `upto` rows (the rest come in later)
    if hl is not None:
        hx = x0 + lab_w + hl * cw
        d.rounded_rectangle([hx + 4, y0, hx + cw - 4, y0 + head_h + rh * len(rows) + 6], radius=16, fill=T.BLUE_LIGHT)
    hr = spec.get("highlight_row")
    if hr is not None and (upto is None or hr < upto):
        ry = y0 + head_h + hr * rh
        d.rounded_rectangle([x0 - 20, ry + 3, x1 + 20, ry + rh - 3], radius=16, fill=T.BLUE_LIGHT)
    for j, c in enumerate(cols):
        cx = x0 + lab_w + j * cw + cw // 2
        lines = c.split("\n")
        hp = fit_px(max(lines, key=len), "semibold", cw - 24, (40, 38, 36, 34))
        yy = y0 + (head_h - int(hp * 1.2) * len(lines)) // 2
        for ln in lines:
            put(d, (cx, yy), ln, hp, "semibold", anchor="ma")
            yy += int(hp * 1.2)
    dot = {"good": T.GOOD, "warn": T.WARNING, "bad": T.CRITICAL}
    for i, row in enumerate(rows):
        if upto is not None and i >= upto:
            break
        ry = y0 + head_h + i * rh
        if hr is None or i not in (hr, hr + 1):
            d.line([x0, ry, x1, ry], fill=T.GRID, width=1)
        lw_, lf = ("semibold" if i == hr else "medium"), (T.INK if i == hr else T.INK2)
        if row.get("sub"):                       # a name and a gray line under it (a configuration's parts route)
            if width(row["label"], px, lw_) > lab_w - 20 or width(row["sub"], 34, "regular") > lab_w - 20:
                raise ValueError(f"{_CUR['slide']}: row label too wide for its column: {row['label']!r}")
            put(d, (x0, ry + rh // 2 - px - 4), row["label"], px, lw_, fill=lf)
            put(d, (x0, ry + rh // 2 + 6), row["sub"], 34, "regular", fill=T.INK2)
        else:
            if width(row["label"], px, lw_) > lab_w - 20:
                raise ValueError(f"{_CUR['slide']}: row label too wide for its column: {row['label']!r}")
            put(d, (x0, ry + (rh - px) // 2 - 4), row["label"], px, lw_, fill=lf)
        for j, cell in enumerate(row["cells"]):
            txt, mark = (cell if isinstance(cell, (tuple, list)) else (cell, None))
            cx = x0 + lab_w + j * cw + cw // 2
            room = cw - (64 if mark else 28)
            cpx = fit_px(txt, "regular", room, (px, 35, 34))
            tw_ = width(txt, cpx, "regular")
            if tw_ > room:                       # never let a cell run into its neighbor: shorten it or split the slide
                raise ValueError(f"{_CUR['slide']}: cell too wide for its column by {tw_ - room} px: {txt!r}")
            tx = cx - tw_ // 2 + (14 if mark else 0)
            if mark:
                r = 9
                d.ellipse([tx - 30 - r, ry + rh // 2 - r - 2, tx - 30 + r, ry + rh // 2 + r - 2], fill=dot[mark])
            put(d, (tx, ry + (rh - cpx) // 2 - 4), txt, cpx, "regular")
    if spec.get("foot"):
        put(d, (x0, y0 + head_h + rh * len(rows) + 26), spec["foot"], 34, "regular", fill=T.INK2, max_w=x1 - x0)


def k_chart(img, spec):
    """A chart drawn by charts.py at 1920 x 900 on the slide's surface, or at 1200 x 820 beside a side panel (the
    reference line goes under it)."""
    import charts
    w, h = (CHART_BESIDE if spec.get("panel") else (T.PIC_W, (REF_Y - T.BAND) if spec.get("ref") else T.PIC_H))
    with charts.size(w, h):
        fig_img = getattr(charts, spec["fn"])(**spec.get("args", {}))
    img.paste(fig_img.convert("RGB"), (0, T.BAND))


def k_clip(img, spec):
    """An animation clip: compose.py pastes its frames into the picture area; this draws nothing but the band."""
    return None


def k_split(img, spec):
    """An image on the left (about 58 % of the width) and two or three large facts on the right."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box(spec)
    split = x0 + int((x1 - x0) * spec.get("ratio", 0.58))
    src = Image.open(spec["path"])
    if spec.get("crop"):
        src = src.crop(tuple(spec["crop"]))
    r = paste_fit(img, src, (x0, y0, split - 30, y1), border=spec.get("border", False), align="left")
    if spec.get("stage"):                        # the machine's stage, named on its render
        chip(d, (r[0] + 16, r[1] + 16), spec["stage"], px=36, fill=T.INK, ink=T.SURFACE, weight="semibold")
    y = y0 + spec.get("top", 60)
    for f in spec["facts"]:
        if f.get("label"):
            y = put(d, (split + 20, y), f["label"], 36, "medium", fill=T.INK2, max_w=x1 - split - 20)
        vpx = fit_px(f["value"], "semibold", x1 - split - 20, (72, 64, 56, 48, 44))
        y = put(d, (split + 20, y + 4), f["value"], vpx, "semibold", max_w=x1 - split - 20, leading=1.15)
        if f.get("note"):
            y = put(d, (split + 20, y + 6), f["note"], 34, "regular", fill=T.INK2, max_w=x1 - split - 20, leading=1.3)
        y += 44


def k_full(img, spec):
    """A plot that already carries its own title and labels (the simulation run's 1920 x 1080 figures): shown whole,
    under the title band, scaled to fit. Its own text must still be 24 pt or more after scaling."""
    src = Image.open(spec["path"]).convert("RGB")
    if spec.get("crop"):
        src = src.crop(tuple(spec["crop"]))
    paste_fit(img, src, (0, T.BAND + 6, T.W, T.H - 10), upscale=spec.get("upscale", 1.6))


KINDS = {"full": k_full, "hero": k_hero, "image": k_image, "images": k_images, "tiles": k_tiles, "table": k_table,
         "chart": k_chart, "clip": k_clip, "split": k_split}


def render(slide: dict, progress: float | None = None, ticks=(), beat: dict | None = None) -> Image.Image:
    """One frame of a slide. `beat` overrides keys of the slide's spec (for a second or third state of the slide)."""
    begin(slide["id"])
    spec = dict(slide.get("spec", {}))
    if beat:
        spec.update(beat)
    img = canvas()
    KINDS[slide["kind"]](img, spec)
    if spec.get("panel"):
        draw_panel(img, spec["panel"])
    if spec.get("ref"):
        draw_ref(img, spec["ref"])
    if slide["kind"] != "hero" or slide.get("title"):
        title_band(img, slide["title"], sub=spec.get("sub"), progress=progress, ticks=ticks)
    elif progress is not None:
        title_band(img, " ", progress=progress, ticks=ticks) if False else None
        d = ImageDraw.Draw(img)
        y = T.H - 6
        d.rectangle([0, y, T.W, T.H], fill=T.GRID)
        d.rectangle([0, y, int(T.W * progress), T.H], fill=T.ACCENT)
    return img


def save(img: Image.Image, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, optimize=False)
