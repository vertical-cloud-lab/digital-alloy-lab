"""Compose the fast-track progression video, version 2 (#363): the rendered 3-D frames of v3/render3.py, the panel, the
cards (the mock schedule's Gantt chart on day 0, the milestones at the end), one H.264 MP4.

    FT_VIDEO=/tmp/ft-video3 /tmp/venv/bin/python desktop-lpbf/fast-track/video/v3/compose3.py [--stills]

Layout (1920 x 1080) as round 1: the 3-D picture on the left (1440 x 1080) with a caption bar along its top; a 480 px
panel on the right with the date (the mock schedule of ../../orders/, from the order day), the state, the running spend
(each box counted when it arrives, list prices low-high, to the nearest $500), what is going in or out, and how fast the
picture runs; a progress bar with a tick per chapter. Writes v2/out/fast-track-progression-v3.mp4, chapters.txt,
compose.json, and with --stills ../../img/video-v3/*.jpg and the contact sheet.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

os.environ.setdefault("FT_VIDEO", "/tmp/ft-video3")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import engine as E  # noqa: E402

FR = Path(os.environ["FT_VIDEO"]) / "frames"
OUT = HERE / "out"
SEG = Path(os.environ.get("FT_VIDEO", "/tmp/ft-video3")) / "seg"
IMG = HERE.parents[1] / "img" / "video-v3"
ORD = HERE.parents[1] / "orders" / "out"
W, H = 1920, 1080
PW = W - E.W3
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
INK, MUTED, PANEL, ACCENT = "#f2f5f8", "#a9b6c3", "#1f2a36", "#f0a63a"
# One series per chart, so one hue: the dataviz skill's dark categorical slot 1, run through its validate_palette.js
# (--mode dark --surface #1f2a36): all checks pass, contrast >= 3:1. Rows are named and values written as text.
BAR, GRID = "#338ced", "#3a4856"
F = {}
STAGES = {r["stage"]: r for r in csv.DictReader(open(ORD / "stages.csv"))}
BOXES = list(csv.DictReader(open(ORD / "boxes.csv")))
DAY0 = min(dt.date.fromisoformat(r["order_date"][:10]) for r in BOXES)
TOTAL = (sum(float(r["cost_low"] or 0) for r in BOXES), sum(float(r["cost_high"] or 0) for r in BOXES))


def font(size, bold=False):
    k = (size, bold)
    if k not in F:
        F[k] = ImageFont.truetype(BOLD if bold else FONT, size)
    return F[k]


def wrap(d, text, f, width):
    out, line = [], ""
    for w_ in str(text).split():
        t = (line + " " + w_).strip()
        if d.textlength(t, font=f) <= width:
            line = t
        else:
            if line:
                out.append(line)
            line = w_
    if line:
        out.append(line)
    return out


def r500(x):
    return int(round(float(x) / 500.0) * 500)


def money(x):
    return f"${r500(x):,}"


def rng(lo, hi):
    a, b = r500(lo), r500(hi)
    if b == 0:
        return "$0"
    return f"${a:,}-{b:,}" if a != b else f"${a:,}"


def D(s):
    return dt.date.fromisoformat(str(s)[:10])


def wk(d):
    return (d - DAY0).days / 7.0


def panel(ov):
    im = Image.new("RGB", (PW, H), PANEL)
    d = ImageDraw.Draw(im)
    x0, y = 24, 22
    bw = PW - 2 * x0
    d.text((x0, y), "DESKTOP LPBF FAST TRACK, VERSION 3", font=font(15, True), fill=MUTED)
    y += 30
    for ln in wrap(d, ov.get("state") or "", font(19, True), bw)[:3]:
        d.text((x0, y), ln, font=font(19, True), fill=INK)
        y += 26
    y += 12
    d.line((x0, y, PW - x0, y), fill=GRID, width=1)
    y += 12
    d.text((x0, y), "CALENDAR (mock schedule, from the order day)", font=font(13, True), fill=MUTED)
    y += 24
    cal = ov.get("calendar")
    today = None
    if cal:
        iso, day, note = cal
        today = D(iso)
        d.text((x0, y), f"{today:%a %b} {today.day}, {today.year}", font=font(32, True), fill=ACCENT)
        y += 44
        d.text((x0, y), f"day {day} from the order ({day / 7:.1f} weeks)", font=font(14), fill=INK)
        y += 20
        for ln in wrap(d, note or "", font(13), bw)[:2]:
            d.text((x0, y), ln, font=font(13), fill=MUTED)
            y += 18
    # the stages, start to finish (early case), weeks from the order day; today as a line
    y += 8
    wmax = 10.0
    lab_w = 70

    def X(w_):
        return x0 + lab_w + (bw - lab_w - 8) * min(max(w_, 0.0), wmax) / wmax
    rows = [k for k in ("S1", "S2", "FT-0", "FT-1", "FT-1T3", "FT-1V") if k in STAGES]
    for i, k in enumerate(rows):
        a, b = wk(D(STAGES[k]["start"])), wk(D(STAGES[k]["finish"]))
        yy = y + i * 14
        d.text((x0, yy - 2), k, font=font(11), fill=MUTED)
        d.rounded_rectangle((X(a), yy, max(X(b), X(a) + 4), yy + 9), radius=3, fill=BAR)
    yb = y + len(rows) * 14 + 2
    for k in range(0, int(wmax) + 1, 2):
        d.line((X(k), yb, X(k), yb + 4), fill=MUTED)
        d.text((X(k) - 4, yb + 5), str(k), font=font(10), fill=MUTED)
    d.text((X(wmax) - 34, yb + 18), "weeks", font=font(10), fill=MUTED)
    if today is not None:
        d.line((X(wk(today)), y - 4, X(wk(today)), yb), fill=ACCENT, width=2)
    y = yb + 36
    # spend
    d.line((x0, y, PW - x0, y), fill=GRID, width=1)
    y += 12
    d.text((x0, y), "BOUGHT SO FAR (list prices, low-high, to $500)", font=font(13, True), fill=MUTED)
    y += 24
    lo, hi, recent = ov.get("spend") or (0, 0, [])
    d.text((x0, y), rng(lo, hi), font=font(28, True), fill=INK)
    y += 40
    d.rectangle((x0, y, x0 + bw, y + 10), fill="#334250")
    d.rectangle((x0, y, x0 + bw * min(1.0, hi / TOTAL[1]), y + 10), fill="#6f8aa3")
    d.rectangle((x0, y, x0 + bw * min(1.0, lo / TOTAL[1]), y + 10), fill="#9fc2e0")
    y += 14
    d.text((x0, y), f"of {rng(*TOTAL)} for S1 to FT-1V, in {len(BOXES)} boxes", font=font(12), fill=MUTED)
    y += 22
    for (vendor, channel, cost) in (recent or [])[-4:]:
        t = f"{vendor} ({channel})"
        ln = wrap(d, t, font(12), bw - 120)[:1]
        d.text((x0, y), (ln[0] if ln else t), font=font(12), fill=INK)
        d.text((PW - x0 - d.textlength(cost, font=font(12)), y), cost, font=font(12), fill=MUTED)
        y += 17
    y += 8
    d.line((x0, y, PW - x0, y), fill=GRID, width=1)
    y += 12
    ad = ov.get("adding")
    if ad:
        verb, items = ad
        if isinstance(items, str):                     # #364: a swing's overlay gives one label, not (name, pid) pairs
            items = [(items, "")]
        for ln in wrap(d, verb.upper(), font(13, True), bw)[:3]:   # v2.1: a fade's reason can run long
            d.text((x0, y), ln, font=font(13, True), fill=ACCENT)
            y += 18
        y += 4
        for (name, pid) in items[:3]:
            for ln in wrap(d, name, font(15), bw)[:2]:
                d.text((x0, y), ln, font=font(15), fill=INK)
                y += 20
            if pid:
                d.text((x0, y), f"[{pid[:48]}]", font=font(13, True), fill=MUTED)
                y += 19
            y += 2
    for ln in (ov.get("panel") or [])[:6]:
        for l2 in wrap(d, ln, font(14), bw)[:2]:
            if y > H - 150:
                break
            d.text((x0, y), l2, font=font(14), fill=INK)
            y += 19
    sp = wrap(d, ov["speed"], font(14, True), bw)[:2] if ov.get("speed") else []
    sc = wrap(d, "scan vectors: " + ov["scan"], font(11), bw)[:3] if ov.get("scan") else []
    yb = min(H - 104, H - 46 - 19 * len(sp) - 15 * len(sc))   # a third scan line moves the block up, clear of the note
    for ln in sp:
        d.text((x0, yb), ln, font=font(14, True), fill="#ffd27a")
        yb += 19
    for ln in sc:
        d.text((x0, yb), ln, font=font(11), fill=MUTED)
        yb += 15
    d.text((x0, H - 42), "Mock schedule (orders/): lead times, not real orders", font=font(11), fill=MUTED)
    d.text((x0, H - 24), "Model: PR 364, fidelity wave 2 merged (#363)", font=font(11), fill=MUTED)
    return im


def top_bar(im, ov, title_alpha):
    bar = Image.new("RGBA", (E.W3, 92), (18, 26, 34, 205))
    d = ImageDraw.Draw(bar)
    ch = ov.get("chapter") or (0, "")
    d.text((20, 10), f"{ch[0]}  {ch[1]}", font=font(16, True), fill=MUTED)
    cap = ov.get("caption") or ("", "")
    d.text((20, 32), cap[0], font=font(28, True), fill=INK)
    if cap[1]:
        sub = cap[1] if d.textlength(cap[1], font=font(16)) < E.W3 - 44 else wrap(d, cap[1], font(16), E.W3 - 60)[0] + " ..."
        d.text((22, 66), sub, font=font(16), fill="#c9d4de")
    im.paste(bar, (0, 0), bar)
    if title_alpha > 0:
        card = Image.new("RGBA", (E.W3, 120), (18, 26, 34, int(215 * title_alpha)))
        d = ImageDraw.Draw(card)
        a = int(255 * title_alpha)
        d.text((40, 22), f"Chapter {ch[0]}", font=font(22, True), fill=(240, 166, 58, a))
        d.text((40, 54), ch[1], font=font(40, True), fill=(242, 245, 248, a))
        im.paste(card, (0, E.H3 - 200), card)


def range_chart(d, x, y, w, rows, xmax, ticks, tick_txt, title, sub="", label_w=330, row_h=30, val_w=170):
    d.text((x, y), title, font=font(18, True), fill=INK)
    y += 26
    if sub:
        d.text((x, y), sub, font=font(13), fill=MUTED)
        y += 22
    y += 6
    xa, xb = x + label_w, x + w - val_w
    ya, yb = y, y + len(rows) * row_h

    def X(v):
        return xa + (xb - xa) * v / xmax
    for t in ticks:
        d.line((X(t), ya, X(t), yb), fill=GRID, width=1)
        tw = d.textlength(tick_txt(t), font=font(12))
        d.text((X(t) - tw / 2, yb + 5), tick_txt(t), font=font(12), fill=MUTED)
    for i, (lab, lo, hi, val) in enumerate(rows):
        cy = ya + i * row_h + row_h / 2
        lab = lab if d.textlength(lab, font=font(14)) <= label_w - 14 else wrap(d, lab, font(14), label_w - 30)[0] + " ..."
        d.text((x, cy - 9), lab, font=font(14), fill=INK)
        a, b = X(lo), X(hi)
        if b - a < 10:
            d.ellipse((a - 5, cy - 5, a + 5, cy + 5), fill=BAR)
            b = a + 5
        else:
            d.rounded_rectangle((a, cy - 7, b, cy + 7), radius=4, fill=BAR)
        d.text((b + 10, cy - 9), val, font=font(13), fill=INK)
    return yb + 26


_GANTT = {}


def card(ov):
    if ov.get("gantt"):
        p = ov["gantt"]
        if p not in _GANTT:
            g = Image.open(p).convert("RGB")
            wmax, hmax = 1360, 860
            sc = min(wmax / g.width, hmax / g.height)
            g = g.resize((int(g.width * sc), int(g.height * sc)), Image.LANCZOS)
            c = Image.new("RGBA", (g.width + 24, g.height + 24), (31, 42, 54, 245))
            c.paste(g, (12, 12))
            _GANTT[p] = c
        c = _GANTT[p]
        return c, ((E.W3 - c.width) // 2, max(100, (E.H3 - c.height) // 2 + 40))
    sm = ov["summary"]
    w, h = 1320, 640
    im = Image.new("RGBA", (w, h), (31, 42, 54, 246))
    d = ImageDraw.Draw(im)
    x, y = 36, 28
    rows = []
    for (m, a, b, bought) in sm["rows"]:
        ea, la = wk(D(a)), wk(D(b))
        rows.append((m.replace(" (< 100 ppm)", ", < 100 ppm"), ea, la, f"{D(a):%b %d} to {D(b):%b %d}"))
    xmax = max(16.0, float(np.ceil(max(r[2] for r in rows))))
    y = range_chart(d, x, y, w - 2 * x, rows, xmax, range(0, int(xmax) + 1, 2), lambda t: f"{t}",
                    "Milestones: weeks from the order day", f"early case to late case, mock schedule from "
                    f"{DAY0:%a %b} {DAY0.day}, {DAY0.year}", label_w=400, row_h=34, val_w=200)
    y += 30
    rows = []
    for (m, a, b, bought) in sm["rows"]:
        t = bought.replace("$", "").replace(",", "")
        lo_, hi_ = (t.split("-") + [t])[:2]
        rows.append((m.split(" ")[0] + " built", float(lo_) / 1000, float(hi_) / 1000, f"${bought.lstrip('$')}"))
    y = range_chart(d, x, y, w - 2 * x, rows, 70.0, range(0, 71, 10), lambda t: f"${t}k",
                    "Bought through each stage (US$)", "list prices low and high, to the nearest $500; shop time extra",
                    label_w=400, row_h=34, val_w=200)
    return im, ((E.W3 - w) // 2, 130)


def chapters():
    out = []
    for d in sorted(FR.glob("ch*")):
        if (d / "meta.jsonl").exists() and d.name[2:].isdigit():   # #364: not a second draw's folder (ch7-from4300)
            n = int(d.name[2:])
            out.append((n, d))
    return sorted(out)


def main():
    if "--concat" in sys.argv:
        return concat()
    stills = "--stills" in sys.argv
    seg = [int(x) for x in sys.argv[sys.argv.index("--seg") + 1:] if x.isdigit()] if "--seg" in sys.argv else None
    chs = chapters()
    if seg is not None:
        # one MP4 per chapter, joined by --concat: every chapter's frame count from its plan.json (each must be planned)
        nfr = {n: json.loads((d / "plan.json").read_text())["frames"] for n, d in chs}
        order = [n for n, _ in chs]
        total = sum(nfr.values())
        ticks = list(np.cumsum([0] + [nfr[n] for n in order])[1:-1])
        for n in seg:
            d = dict(chs)[n]
            rows = [json.loads(x) for x in open(d / "meta.jsonl")]
            assert len(rows) == nfr[n], (n, len(rows), nfr[n])
            k0 = int(sum(nfr[m] for m in order if m < n))
            _compose([(n, d, rows)], total, ticks, k0, SEG / f"ch{n}.mp4", stills=True, segment=True)
        return
    metas = []
    for n, d in chs:
        rows = [json.loads(x) for x in open(d / "meta.jsonl")]
        metas.append((n, d, rows))
    total = sum(len(r) for _, _, r in metas)
    ticks = list(np.cumsum([0] + [len(r) for _, _, r in metas])[1:-1])      # where each chapter after the first starts
    _compose(metas, total, ticks, 0, OUT / "fast-track-progression-v3.mp4", stills=stills, segment=False)


def _compose(metas, total, ticks, k0, mp4, stills=False, segment=False):
    OUT.mkdir(parents=True, exist_ok=True)
    mp4.parent.mkdir(parents=True, exist_ok=True)
    ff = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(E.FPS), "-i", "-",
          "-c:v", "libx264", "-preset", os.environ.get("PRESET", "medium"), "-crf", os.environ.get("CRF", "24"),
          "-pix_fmt", "yuv420p", "-threads", os.environ.get("THREADS", "2"), "-movflags", "+faststart", str(mp4)]
    p = subprocess.Popen(ff, stdin=subprocess.PIPE)
    k = k0
    chap_txt, starts = [], []
    pcache, ccache = {}, {}
    shots = []
    t0 = time.time()
    last_img = (None, None)
    sheet = []
    for n, d, rows in metas:
        starts.append(k)
        title = rows[0]["ov"].get("chapter", (n, ""))[1]
        s = k / E.FPS
        chap_txt.append(f"{int(s // 60)}:{int(s % 60):02d} {title}")
        prev_shot = None
        for i, r in enumerate(rows):
            if r["img"] != last_img[0] or d != last_img[1]:
                src = d / f"{r['img']:05d}.jpg"
                base = Image.open(src).convert("RGB")
                last_img = (r["img"], d, base)
            base = last_img[2]
            ov = r["ov"]
            key = hashlib.blake2b(json.dumps({x: ov.get(x) for x in ("state", "calendar", "spend", "adding", "panel", "speed",
                                                                     "scan")}, sort_keys=True).encode(),
                                  digest_size=8).hexdigest()
            if key not in pcache:
                if len(pcache) > 200:
                    pcache.clear()
                pcache[key] = panel(ov)
            frame = Image.new("RGB", (W, H))
            frame.paste(base, (0, 0))
            frame.paste(pcache[key], (E.W3, 0))
            tt = r["t"]
            ta = 1.0 if tt < 2.5 else max(0.0, 1.0 - (tt - 2.5) / 0.7)
            top_bar(frame, ov, ta)
            if ov.get("gantt") or ov.get("summary"):
                ck = json.dumps([ov.get("gantt"), ov.get("summary")], sort_keys=True)
                if ck not in ccache:
                    ccache[ck] = card(ov)
                cim, cpos = ccache[ck]
                frame.paste(cim, cpos, cim)
            dd = ImageDraw.Draw(frame)
            if ov.get("section"):                         # v3: a step inside a housing is drawn with it cut away
                tw_ = dd.textlength("SECTION VIEW", font=font(15, True))
                dd.rounded_rectangle((18, H - 58, 18 + tw_ + 24, H - 28), radius=6, fill=(18, 26, 34))
                dd.text((30, H - 52), "SECTION VIEW", font=font(15, True), fill="#ffd27a")
            dd.rectangle((0, H - 6, int(W * (k + 1) / total), H), fill="#f0a63a")
            for tk in ticks:
                dd.rectangle((int(W * tk / total) - 1, H - 12, int(W * tk / total) + 1, H), fill=MUTED)
            p.stdin.write(frame.tobytes())
            if r["shot"] != prev_shot:
                shots.append(dict(chapter=n, shot=r["shot"], start_s=round(k / E.FPS, 2)))
                prev_shot = r["shot"]
            if stills and (i in (len(rows) // 5, 2 * len(rows) // 5, 3 * len(rows) // 5, 4 * len(rows) // 5 - 1)):
                sheet.append((n, i, frame.copy()))
            k += 1
            if k % 600 == 0:
                print(f"  {k}/{total} frames, {time.time() - t0:.0f} s", flush=True)
    p.stdin.close()
    p.wait()
    if segment:
        n = metas[0][0]
        for j, (cn, i, fr) in enumerate(sheet):
            fr.save(SEG / f"sheet-ch{cn}-{j}.jpg", quality=90)
        (SEG / f"ch{n}.json").write_text(json.dumps(dict(chapter=n, chap_txt=chap_txt, shots=shots, k0=k0, k1=k,
                                                         total=total, composed_s=round(time.time() - t0, 1)), indent=1))
        print(f"segment ch{n}: frames {k0}-{k}, {time.time() - t0:.0f} s", flush=True)
        return
    _finish(mp4, k, chap_txt, shots, round(time.time() - t0, 1), sheet if stills else None)


def _finish(mp4, k, chap_txt, shots, composed_s, sheet):
    (OUT / "chapters.txt").write_text("\n".join(chap_txt) + "\n")
    for i, sh in enumerate(shots):
        sh["seconds"] = round((shots[i + 1]["start_s"] if i + 1 < len(shots) else k / E.FPS) - sh["start_s"], 2)
    durs = [s["seconds"] for s in shots]
    t0 = time.time() - composed_s
    stills = sheet is not None
    info = dict(file=str(mp4.relative_to(HERE.parents[3])), frames=k, fps=E.FPS, seconds=round(k / E.FPS, 1),
                bytes=mp4.stat().st_size, chapters=chap_txt, shots=shots,
                shot_median_s=float(np.median(durs)) if durs else 0, shot_min_s=min(durs) if durs else 0,
                composed_s=round(time.time() - t0, 1))
    (OUT / "compose.json").write_text(json.dumps(info, indent=1))
    print(f"{mp4}: {k} frames, {k / E.FPS:.1f} s, {mp4.stat().st_size / 1e6:.1f} MB; shots: median {info['shot_median_s']:.1f} s, "
          f"min {info['shot_min_s']:.1f} s", flush=True)
    if stills:
        IMG.mkdir(parents=True, exist_ok=True)
        tw, th = 480, 270
        cols = 4
        rows_ = (len(sheet) + cols - 1) // cols
        cs = Image.new("RGB", (cols * tw, rows_ * th), "#ffffff")
        for j, (n, i, fr) in enumerate(sheet):
            cs.paste(fr.resize((tw, th), Image.LANCZOS), ((j % cols) * tw, (j // cols) * th))
        cs.save(IMG / "contact-sheet.jpg", quality=85)
        picks = {}
        for n, i, fr in sheet:
            picks.setdefault(n, []).append((i, fr))
        for n, lst in picks.items():
            i, fr = lst[min(2, len(lst) - 1)]
            fr.save(IMG / f"still-ch{n}.jpg", quality=86)
        print("wrote stills and contact sheet", flush=True)


def concat():
    """Join the per-chapter MP4s (--seg) into the video, without re-encoding, and write chapters.txt, compose.json,
    the stills and the contact sheet from the segments' records."""
    infos = [json.loads(p.read_text()) for p in sorted(SEG.glob("ch*.json"), key=lambda p: int(p.stem[2:]))]
    # v2.1: a segment carries its first frame and the video's length (the time bar, the chapter list's times), so one
    # composed before another chapter changed length is stale (v2.1's first segments started up to 2,148 frames off)
    nfr = {n: json.loads((d / "plan.json").read_text())["frames"] for n, d in chapters()}
    want, stale = 0, []
    for i in infos:
        if (i["k0"], i["k1"], i.get("total")) != (want, want + nfr.get(i["chapter"], -1), sum(nfr.values())):
            stale.append(i["chapter"])
        want += nfr.get(i["chapter"], 0)
    if stale or [i["chapter"] for i in infos] != sorted(nfr):
        sys.exit(f"segments stale or missing (chapters {stale}; rendered {sorted(nfr)}): "
                 f"compose3.py --seg {' '.join(map(str, stale or sorted(nfr)))}, then --concat")
    lst = SEG / "list.txt"
    lst.write_text("".join(f"file '{SEG / ('ch%d.mp4' % i['chapter'])}'\n" for i in infos))
    mp4 = OUT / "fast-track-progression-v3.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    "-movflags", "+faststart", str(mp4)], check=True)
    chap_txt = [c for i in infos for c in i["chap_txt"]]
    shots = [s for i in infos for s in i["shots"]]
    k = infos[-1]["k1"]
    sheet = []
    for i in infos:
        for p in sorted(SEG.glob(f"sheet-ch{i['chapter']}-*.jpg"), key=lambda p: int(p.stem.split("-")[-1])):
            sheet.append((i["chapter"], 0, Image.open(p).convert("RGB")))
    _finish(mp4, k, chap_txt, shots, sum(i["composed_s"] for i in infos), sheet)
    # v2.1 (#363 item 4): the exact chapter starts for video_qa.py --compose-json (chapters.txt rounds them down to whole
    # seconds, so a chapter's window there opens on the last fraction of a second of the chapter before)
    yt = [dict(at=c.split(" ", 1)[0], title=c.split(" ", 1)[1]) for i in infos for c in i["chap_txt"][:1]]
    qa = dict(fps=E.FPS, youtube_chapters=yt, chapters=[dict(frames=i["k1"] - i["k0"]) for i in infos])
    (OUT / "qa_chapters.json").write_text(json.dumps(qa, indent=1) + "\n")


if __name__ == "__main__":
    main()
