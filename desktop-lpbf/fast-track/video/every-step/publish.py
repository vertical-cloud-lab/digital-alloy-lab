#!/usr/bin/env python3
"""The every-step video (#476): its YouTube title and description, and the upload (unlisted, as Sterling asked).

    python publish.py describe [--max-sections 60]    out/youtube.json from /tmp/es/out/ch*.json
    python publish.py upload /tmp/es/out/every-step.mp4
    python publish.py collect       out/: the SRT, chapter list, beat timings and every-step-beats.csv (time -> beat)

The chapter list in the description is the chapters plus their sections (each at least 12 s after the one before,
as YouTube needs at least 10 s per chapter), so the player's chapter bar steps through the sections.
Uses `youtube/yt_service.py` with YOUTUBE_UPLOAD_TOKEN_PICKLE_B64 (upload and read only: it can't add captions or
playlists). The result goes in out/youtube_upload.json; a second upload of the same file is refused.

Each chapter as its own video (issue 496), from the chapter MP4s `es.py render` writes:

    python publish.py check-chapters [N ...]      compare /tmp/es/out/chN.json with the full video's out/chN.json
    python publish.py describe-chapters [N ...]   out/youtube_chapters.json: each chapter's title and description
    python publish.py upload-chapter N            /tmp/es/out/chN.mp4, unlisted, through yt_service.py's CLI
    python publish.py collect-chapters [N ...]    out/chapters/chN.srt: each chapter's captions, timed to its video

A chapter's description has its sections as YouTube chapters (from 0:00) and a link to the full video at the
chapter's start (out/every-step-offsets.json). Uploads go in out/youtube_upload.json under "chN"; an upload stops at
the first error, and a quota error says so.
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
    total, rows, nb, ng, nup = 0.0, [], 0, 0, 0
    for n in sorted(int(k) for k in offs):
        m = json.loads((OUTD / f"ch{n}.json").read_text())
        gaps = sum(1 for b in m["beats"] if b.get("gap"))
        t = offs[str(n)]
        when = stamp(t, True)
        if vid:
            when = f"[{when}](https://youtu.be/{vid}?t={int(t)})"
        name_ = m["title"] if n == 0 else f"{n}. {m['title']}"
        link = f"[{name_}](ch{n}/STORYBOARD.md)"
        own = recs.get(f"ch{n}", {}).get("url", "")       # the chapter as its own video (issue 496)
        nup += bool(own)
        own = f"[{own.replace('https://', '')}]({own})" if own else ("" if n == 0 else "not yet")
        rows.append(f"| {when} | {link} | {own} | {len(m['beats'])} | {m['seconds'] / 60:.1f} min | {gaps} |")
        total += m["seconds"]
        nb += len(m["beats"])
        ng += gaps
    head = (f"**The video:** {url} (unlisted, {stamp(total, True)})." if url else
            f"**Rendered, not uploaded yet** ({stamp(total, True)}).")
    if nup:
        head += (f" **Each chapter on its own:** {nup} of {NCH} chapters are also up as their own unlisted videos "
                 "(column *On its own*), with their sections as YouTube chapters.")
    block = [head, "", "| Starts at | Chapter (storyboard) | On its own | Beats | Length | Gap banners |",
             "|---|---|---|---|---|---|",
             *rows, f"| | **Total** | | **{nb}** | **{total / 3600:.2f} h** | **{ng}** |", "",
             "Captions: [`out/every-step.srt`](out/every-step.srt) (one caption per sentence, timed from the "
             "narration). Chapter list: [`out/every-step-chapters.txt`](out/every-step-chapters.txt)."]
    if nup:
        block.append("Captions for each chapter's own video: [`out/chapters/`](out/chapters/) (not on YouTube yet: "
                     "the upload token can't add captions).")
    rp = HERE / "README.md"
    txt = rp.read_text()
    txt = _re.sub(r"<!-- results -->.*?<!-- /results -->", "<!-- results -->\n" + "\n".join(block) +
                  "\n<!-- /results -->", txt, flags=_re.S)
    rp.write_text(txt)
    print("\n".join(block))


# ------------------------------------------------------------------------------------- each chapter on its own (#496)
REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"
# the commit the chapter videos were rendered from (claude/desktop-lpbf-fast-track after PR 477 and PR 466)
RENDERED_FROM = "4582bad38f8d4946c6c43651b4e2181570aef328"
CH_TREE = f"{REPO}/tree/{RENDERED_FROM}/desktop-lpbf/fast-track/video/every-step"
CH_README = f"{REPO}/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track/video/every-step#readme"
NCH = 8
CH_GAP_S = 11                      # YouTube needs 10 s per chapter; 1 s of margin on the whole-second stamps

CH_INTRO = """Chapter {n} of {nch} of the every-step video of FT-1, the fast-track desktop laser powder bed fusion \
machine: {title}. It is the full video's chapter {n} on its own, for reviewers who take one chapter at a time.

Full video ({full_len}): {full_url}
This chapter in the full video, from {start}: {full_url}?t={start_s}

How to review: when a step is missing, wrong or out of order, pause and leave a YouTube comment with the time stamp. \
Every number on screen is labeled: source (read from a file, datasheet, quote or manual), model (computed in the \
repository), estimate (a judgment, allowance or mock value) or gap (not known or not designed yet). Gaps are shown \
with a red banner rather than skipped{gaps}. Narration: Kokoro-82M (voice af_heart), a synthetic voice. Nothing \
here has been built yet; the schedule and arrivals are mock.

Sections:"""

CH_OUTRO = """
Every beat of this chapter (what is on screen, what is said, the panel): {tree}/ch{n}/STORYBOARD.md
Sources, gaps and estimates: {tree}/ch{n}/README.md
All chapters and their videos: {readme}
Issue: {repo}/issues/476 · chapter videos: {repo}/issues/496"""


def ch_title(n: int, title: str) -> str:
    t = f"Desktop LPBF FT-1, every step, chapter {n} of {NCH}: {title} (review cut)"
    assert len(t) <= 100 and "<" not in t and ">" not in t, t
    return t


def ch_sections(m: dict) -> list[tuple[int, str]]:
    """(whole second, text) for the chapter's own video: its title at 0:00, then each section where it starts."""
    rows = [(0, m["title"])]
    last = None
    for b in m["beats"]:
        sec = (b.get("section") or "").strip()
        if sec and sec != last and int(b["start"]) > 0 and sec != m["title"]:
            rows.append((int(b["start"]), sec))
        last = sec or last
    keep = []
    for r in rows:
        if keep and r[0] - keep[-1][0] < CH_GAP_S:
            continue                       # too close to the one before for YouTube: the earlier one stays
        keep.append(r)
    return keep


def _full_record():
    recs = json.loads((OUTD / "youtube_upload.json").read_text())
    return recs["full"]


def describe_chapters(chs: list[int]):
    """out/youtube_chapters.json: for each chapter, the title and description of its own video."""
    offs = json.loads((OUTD / "every-step-offsets.json").read_text())
    full = _full_record()
    full_len = sum(json.loads((OUTD / f"ch{k}.json").read_text())["seconds"] for k in map(int, offs))
    p = OUTD / "youtube_chapters.json"
    allrec = json.loads(p.read_text()) if p.exists() else {}
    for n in chs:
        m = json.loads((SCR / f"ch{n}.json").read_text())
        secs = ch_sections(m)
        long_ = m["seconds"] >= 3600
        start = offs[str(n)]
        ngap = sum(1 for b in m["beats"] if b.get("gap"))
        desc = CH_INTRO.format(n=n, nch=NCH, title=m["title"], full_len=stamp(full_len, True), full_url=full["url"],
                               start=stamp(start, True), start_s=int(start),
                               gaps=f" ({ngap} in this chapter)" if ngap else "")
        desc += "\n" + "\n".join(f"{stamp(t, long_)} {s}" for t, s in secs) + "\n"
        desc += CH_OUTRO.format(tree=CH_TREE, n=n, readme=CH_README, repo=REPO)
        for a, b_ in (("<", "under "), (">", "over ")):
            desc = desc.replace(a, b_)
        # yt_service.py appends "Requested in <comment link>" (about 110 bytes) in Actions
        assert len(desc.encode()) <= 4700, (n, len(desc.encode()))
        assert len(secs) >= 3, (n, secs)
        allrec[f"ch{n}"] = {"title": ch_title(n, m["title"]), "description": desc, "length_s": m["seconds"],
                            "full_start_s": round(start, 3), "full_start_url": f"{full['url']}?t={int(start)}",
                            "chapter_lines": len(secs), "beats": len(m["beats"]), "gap_banners": ngap}
        print(f"--- ch{n}: {allrec[f'ch{n}']['title']}\n{desc}\n({len(desc.encode())} bytes, {len(secs)} sections, "
              f"{m['seconds'] / 60:.1f} min)\n")
    p.write_text(json.dumps(dict(sorted(allrec.items(), key=lambda kv: int(kv[0][2:]))), indent=1,
                            ensure_ascii=False) + "\n")


def check_chapters(chs: list[int]) -> bool:
    """Does each re-rendered chapter keep the full video's timing? Compares /tmp/es/out/chN.json (this render) with
    out/chN.json (the render that became the full video): the same beats, starts and lengths frame for frame."""
    ok = True
    for n in chs:
        new = json.loads((SCR / f"ch{n}.json").read_text())
        old = json.loads((OUTD / f"ch{n}.json").read_text())
        ob = {b["id"]: b for b in old["beats"]}
        diff = []
        if [b["id"] for b in new["beats"]] != [b["id"] for b in old["beats"]]:
            diff.append("beat ids differ")
        for b in new["beats"]:
            o = ob.get(b["id"])
            if o and (o["frames"] != b["frames"] or abs(o["start"] - b["start"]) > 0.01):
                diff.append(f"{b['id']}: {o['start']:.2f}+{o['dur']:.2f} s -> {b['start']:.2f}+{b['dur']:.2f} s")
        same = not diff and new["frames"] == old["frames"]
        ok &= same
        print(f"ch{n}: {new['seconds']:.3f} s (full video's ch{n}: {old['seconds']:.3f} s), "
              f"{'same timing' if same else f'{len(diff)} differences'}")
        for d in diff[:12]:
            print("   ", d)
    return ok


def collect_chapters(chs: list[int]):
    """out/chapters/chN.srt: each chapter's captions, timed to its own video (for a later caption upload)."""
    import shutil
    d = OUTD / "chapters"
    d.mkdir(parents=True, exist_ok=True)
    for n in chs:
        shutil.copy(SCR / f"ch{n}.srt", d / f"ch{n}.srt")
        print(d / f"ch{n}.srt")


def upload_chapter(n: int, privacy="unlisted"):
    """Upload /tmp/es/out/chN.mp4 with `python youtube/yt_service.py upload ... --privacy unlisted` (subscribers are
    never notified), and record it in out/youtube_upload.json under chN."""
    import re as _re
    import subprocess
    meta = json.loads((OUTD / "youtube_chapters.json").read_text())[f"ch{n}"]
    rec_p = OUTD / "youtube_upload.json"
    recs = json.loads(rec_p.read_text())
    key = f"ch{n}"
    if key in recs:
        raise SystemExit(f"already uploaded: {recs[key]['url']}")
    path = SCR / f"ch{n}.mp4"
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    yt = HERE.parents[3] / "youtube" / "yt_service.py"
    cmd = [sys.executable, str(yt), "upload", str(path), "--title", meta["title"], "--description",
           meta["description"], "--privacy", privacy]
    t0 = dt.datetime.now(dt.timezone.utc)
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    m = _re.search(r"watch\?v=([\w-]{11})", r.stdout or "")
    if r.returncode != 0 or not m:
        tail = out.strip()[-1500:]
        if _re.search(r"quotaExceeded|uploadLimitExceeded|rateLimitExceeded|dailyLimitExceeded", out):
            print(f"ch{n}: QUOTA error, nothing uploaded:\n{tail}", file=sys.stderr)
            sys.exit(3)                    # exit 3: out of quota; stop uploading for today
        raise SystemExit(f"ch{n}: upload failed ({r.returncode}): {tail}")
    vid = m.group(1)
    recs[key] = dict(video_id=vid, url=f"https://youtu.be/{vid}", title=meta["title"], privacy=privacy,
                     notify_subscribers=False, uploaded_utc=t0.strftime("%Y-%m-%dT%H:%M:%SZ"),
                     file=path.name, bytes=path.stat().st_size, sha256=h.hexdigest(),
                     length_s=meta["length_s"], full_start_s=meta["full_start_s"])
    rec_p.write_text(json.dumps(recs, indent=1) + "\n")
    print(recs[key]["url"])


def _chs(args: list[str]) -> list[int]:
    return [int(a) for a in args] or list(range(1, NCH + 1))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "readme":
        readme()
    elif sys.argv[1] == "check-chapters":
        sys.exit(0 if check_chapters(_chs(sys.argv[2:])) else 1)
    elif sys.argv[1] == "describe-chapters":
        describe_chapters(_chs(sys.argv[2:]))
    elif sys.argv[1] == "collect-chapters":
        collect_chapters(_chs(sys.argv[2:]))
    elif sys.argv[1] == "upload-chapter":
        upload_chapter(int(sys.argv[2]))
    elif sys.argv[1] == "describe":
        describe(int(sys.argv[3]) if len(sys.argv) > 3 else 60)
    elif sys.argv[1] == "upload":
        upload(sys.argv[2])
    elif sys.argv[1] == "collect":
        collect()
