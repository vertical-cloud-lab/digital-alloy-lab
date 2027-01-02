#!/usr/bin/env python3
"""The every-step video (#476): its YouTube title and description, and the upload (unlisted, as Sterling asked).

    python publish.py describe [--max-sections 60]    out/youtube.json from /tmp/es/out/ch*.json
    python publish.py upload /tmp/es/out/every-step.mp4
    python publish.py collect       out/: the SRT, chapter list, beat timings and every-step-beats.csv (time -> beat)

The chapter list in the description is the chapters plus their sections (each at least 12 s after the one before,
as YouTube needs at least 10 s per chapter), so the player's chapter bar steps through the sections.
Uses `youtube/yt_service.py` with YOUTUBE_UPLOAD_TOKEN_PICKLE_B64 (upload and read only: it can't add captions or
playlists). The result goes in out/youtube_upload.json; a second upload of the same file is refused.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSION = os.environ.get("ES_VERSION", "v2.1")   # each cut keeps its own folder: out/v1, out/v2.1
OUTD = HERE / "out" / VERSION
SCR = Path(os.environ.get("ES_SCRATCH", "/tmp/es")) / "out"
REPO_TREE = "https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/every-step-v2-20261218/desktop-lpbf/fast-track/video/every-step"

TITLE = "Desktop LPBF FT-1, every step, v2.1: ordering to running smoothly (review cut)"

INTRO = """Every step a person takes with FT-1's parts, from the first order to running smoothly, as the design stood \
on Dec 18, 2026, updated with the orders placed that day and the Dec 19 rubber-duck review: ordering, receiving and \
incoming tests, making the parts, assembly, wiring and gas, installation in CB 154, testing and commissioning, the \
first build, normal runs, swapping build modules, and maintenance and failure recovery. It is for in-depth reviews by \
the build team. Version 2.1: it replaces v2, https://youtu.be/OJ2m_4qL7kQ (Dec 18), with the twelve orders bought on \
Dec 18 and what the review changed: the Kentek beam dump and its lens, a planned 1.5 degree head tilt, no RTC4 (a \
fallback, with the board's Jan 12 bench gate), port plate S in place of MK-07, the chiller loop and pick (not bought), \
the laser's 15 A C13 cord, new gap banners (the window, the door latch, MK-05's countersinks, the used head and lens), \
and the review's middle case: first tracks about Jan 28, first coupons about Feb 8. Steps that v2.1 changed or added \
carry a blue marker.

How to review: work through one chapter at a time, and when something is missing, wrong or out of order, leave a \
YouTube comment with the time stamp.

Every number on screen is labeled: source (read from a file, datasheet, quote or manual), model (computed in the \
repository), estimate (a judgment, allowance or mock value) or gap (not known or not designed yet). Gaps are shown \
on screen with a red banner rather than skipped. A step marked "rests on open PR" uses work not merged yet. \
Narration: Kokoro-82M (voice af_heart), a synthetic voice. Nothing here has been built yet. Twelve orders were bought \
on Dec 18 and land on the vendors' estimated dates; every other arrival is planned.

Chapters:"""

OUTRO = f"""
Storyboards, render scripts and captions (SRT): {REPO_TREE}
Issue: https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/476 · PR: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/620"""


def stamp(t: float, long: bool) -> str:
    s = int(t)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if long else f"{s // 60}:{s % 60:02d}"


def describe(max_sections=60):
    chs = sorted(SCR.glob("ch*.json"), key=lambda p: int(p.stem[2:]))
    t = 0.0
    rows = []                      # (time, text, is_chapter)
    for p in chs:
        m = json.loads(p.read_text())
        n = m["chapter"]
        name = m["title"] if n == 0 else f"{n}. {m['title']}"
        rows.append((t, name, True))
        last = None
        for b in m["beats"]:
            sec = b.get("section") or ""
            if sec and sec != last and b["start"] > 0:
                rows.append((t + b["start"], f"{n}. {sec}" if n else sec, False))
            last = sec or last
        t += m["seconds"]
    total = t
    long = total >= 3600
    keep = []
    for r in rows:
        if keep and r[0] - keep[-1][0] < 12:
            if r[2]:                         # a chapter start wins over a section just before it
                keep[-1] = r
            continue
        keep.append(r)
    secs = [r for r in keep if not r[2]]
    if len(secs) > max_sections:             # thin the sections evenly, keep every chapter
        step = len(secs) / max_sections
        pick = {id(secs[int(i * step)]) for i in range(max_sections)}
        keep = [r for r in keep if r[2] or id(r) in pick]
    # a section that repeats the line before it (the one between them was thinned out) adds nothing
    keep = [r for i, r in enumerate(keep) if i == 0 or r[1] != keep[i - 1][1]]
    lines = [f"{stamp(tt, long)} {txt}" for tt, txt, _ in keep]
    desc = INTRO + "\n" + "\n".join(lines) + "\n" + OUTRO
    for a, b in (("<", "under "), (">", "over ")):
        desc = desc.replace(a, b)
    OUTD.mkdir(exist_ok=True)
    rec = {"title": TITLE, "description": desc, "length_s": round(total, 1), "chapter_lines": len(lines)}
    (OUTD / "youtube.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    print(desc)
    print(f"\n{len(desc.encode())} bytes, {len(lines)} chapter lines, {total / 3600:.2f} h")
    return rec


def yt_module():
    for d in (os.environ.get("YT_SERVICE", ""), str(HERE.parents[3] / "youtube"), "/tmp/yt"):
        if d and os.path.exists(os.path.join(d, "yt_service.py")):
            sys.path.insert(0, os.path.abspath(d))
            import yt_service
            return yt_service
    raise SystemExit("yt_service.py not found")


def upload(path: str, privacy="unlisted", key="full"):
    meta = json.loads((OUTD / "youtube.json").read_text())
    title, desc = meta["title"], meta["description"]
    assert len(title) <= 100, len(title)
    assert "<" not in desc and ">" not in desc
    assert len(desc.encode()) <= 4800, len(desc.encode())
    rec_p = OUTD / "youtube_upload.json"
    recs = json.loads(rec_p.read_text()) if rec_p.exists() else {}
    if key in recs:
        raise SystemExit(f"already uploaded: {recs[key]['url']}")
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    yt = yt_module()
    vid = yt.upload_video(path, title, desc, privacy=privacy, notify=False)
    recs[key] = dict(video_id=vid, url=f"https://youtu.be/{vid}", title=title, privacy=privacy,
                     notify_subscribers=False,
                     uploaded_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                     file=os.path.basename(path), bytes=os.path.getsize(path), sha256=h.hexdigest())
    rec_p.write_text(json.dumps(recs, indent=1))
    print(recs[key]["url"])


def collect(name="every-step"):
    """Copy what a reviewer or a later run needs from the scratch folder into out/ (all small text): the SRT, the
    chapter list, the chapter offsets, each chapter's beat timings (without the scratch segment paths), and
    out/every-step-beats.csv, which maps a time in the full video to its beat (for turning a timestamped YouTube
    comment into the storyboard line to fix)."""
    import csv
    import shutil
    OUTD.mkdir(exist_ok=True)
    for f in (f"{name}.srt", f"{name}-chapters.txt", f"{name}-offsets.json"):
        if (SCR / f).exists():
            shutil.copy(SCR / f, OUTD / f)
    offs = json.loads((SCR / f"{name}-offsets.json").read_text())
    rows = []
    for p in sorted(SCR.glob("ch*.json"), key=lambda p: int(p.stem[2:])):
        m = json.loads(p.read_text())
        m.pop("segments", None)
        (OUTD / p.name).write_text(json.dumps(m, indent=1, ensure_ascii=False))
        off = offs.get(str(m["chapter"]))
        if off is None:
            continue
        for b in m["beats"]:
            t = off + b["start"]
            rows.append([stamp(t, True), round(t, 2), round(b["dur"], 2), m["chapter"], b["id"], b.get("section", ""),
                         b.get("heading", ""), b.get("visual", ""), b.get("gap", "")])
    with open(OUTD / f"{name}-beats.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "t_s", "dur_s", "chapter", "beat", "section", "heading", "visual", "gap"])
        w.writerows(rows)
    print(f"out/: {len(rows)} beats indexed")


def readme(name="every-step"):
    """Fill README.md's results block: the video, and a table of chapters with their start (a link into the video),
    beats, length and gap banners. Reads out/ (run `collect` first) and out/youtube_upload.json if it exists."""
    import re as _re
    offs = json.loads((OUTD / f"{name}-offsets.json").read_text())
    recs = json.loads((OUTD / "youtube_upload.json").read_text()) if (OUTD / "youtube_upload.json").exists() else {}
    url = recs.get("full", {}).get("url", "")
    vid = recs.get("full", {}).get("video_id", "")
    total, rows = 0.0, []
    for n in sorted(int(k) for k in offs):
        m = json.loads((OUTD / f"ch{n}.json").read_text())
        gaps = sum(1 for b in m["beats"] if b.get("gap"))
        t = offs[str(n)]
        when = stamp(t, True)
        if vid:
            when = f"[{when}](https://youtu.be/{vid}?t={int(t)})"
        name_ = m["title"] if n == 0 else f"{n}. {m['title']}"
        link = f"[{name_}](ch{n}/STORYBOARD.md)"
        rows.append(f"| {when} | {link} | {len(m['beats'])} | {m['seconds'] / 60:.1f} min | {gaps} |")
        total += m["seconds"]
    nb = sum(int(r.split("|")[3]) for r in rows)
    ng = sum(int(r.split("|")[5]) for r in rows)
    head = (f"**The video:** {url} (unlisted, {stamp(total, True)})." if url else
            f"**Rendered, not uploaded yet** ({stamp(total, True)}).")
    block = [head, "", "| Starts at | Chapter (storyboard) | Beats | Length | Gap banners |", "|---|---|---|---|---|",
             *rows, f"| | **Total** | **{nb}** | **{total / 3600:.2f} h** | **{ng}** |", "",
             f"Captions: [`out/{VERSION}/every-step.srt`](out/{VERSION}/every-step.srt) (one caption per sentence, timed "
             f"from the narration). Chapter list: [`out/{VERSION}/every-step-chapters.txt`]"
             f"(out/{VERSION}/every-step-chapters.txt)."]
    rp = HERE / "README.md"
    txt = rp.read_text()
    txt = _re.sub(r"<!-- results -->.*?<!-- /results -->", "<!-- results -->\n" + "\n".join(block) +
                  "\n<!-- /results -->", txt, flags=_re.S)
    rp.write_text(txt)
    print("\n".join(block))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "readme":
        readme()
    elif sys.argv[1] == "describe":
        describe(int(sys.argv[3]) if len(sys.argv) > 3 else 60)
    elif sys.argv[1] == "upload":
        upload(sys.argv[2])
    elif sys.argv[1] == "collect":
        collect()
