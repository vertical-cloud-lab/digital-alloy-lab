#!/usr/bin/env python3
"""The every-step video (#476): its YouTube title and description, and the upload (unlisted, as Sterling asked).

    python publish.py describe [--max-sections 60]    out/youtube.json from /tmp/es/out/ch*.json
    python publish.py upload /tmp/es/out/every-step.mp4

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
OUTD = HERE / "out"
SCR = Path(os.environ.get("ES_SCRATCH", "/tmp/es")) / "out"
REPO_TREE = "https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/every-step-video-20261216/desktop-lpbf/fast-track/video/every-step"

TITLE = "Desktop LPBF FT-1, every step: ordering to maintenance (review cut)"

INTRO = """Every step of building and running FT-1, the fast-track desktop laser powder bed fusion machine: ordering, \
making the parts, assembly, wiring and gas, installation in CB 154, testing and commissioning, one full build, and \
maintenance and failure recovery. It is for in-depth reviews by the build team.

How to review: work through one chapter at a time, and when something is missing, wrong or out of order, leave a \
YouTube comment with the time stamp.

Every number on screen is labeled: source (read from a file, datasheet, quote or manual), model (computed in the \
repository), estimate (a judgment, allowance or mock value) or gap (not known or not designed yet). Gaps are shown \
on screen with a red banner rather than skipped. Narration: Kokoro-82M (voice af_heart), a synthetic voice. Nothing \
here has been built yet; the schedule and arrivals are mock.

Chapters:"""

OUTRO = f"""
Storyboards, render scripts and captions (SRT): {REPO_TREE}
Issue: https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/476 · PR: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/477"""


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


if __name__ == "__main__":
    if sys.argv[1] == "describe":
        describe(int(sys.argv[3]) if len(sys.argv) > 3 else 60)
    elif sys.argv[1] == "upload":
        upload(sys.argv[2])
