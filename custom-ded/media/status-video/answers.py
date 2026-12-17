"""Collect the answers to the video's seven questions, and draft the follow-up each one feeds.

The video asks for answers in comments that start with the question's number ("Q3: ..."), on YouTube or on
issue 524. Some will come back as a timestamp instead ("6:57 we'd fund the panel"). This reads the comments on
issue 524 and PR 527, and on both uploads when a YouTube key is set; sorts each answer under its question (by its
number, or by the question on screen at its timestamp in that upload); and writes one markdown file to read and
paste from. For each question: the answers, with who, where, when and a link, and a draft comment for each ping
issue the question feeds (questions.md's "Ping it feeds", via describe.QMAP). Comments with a timestamp before the
questions are listed under the scene they point at, as feedback on the content. It posts nothing.

    GH_TOKEN=$DEFAULT_WORKFLOW_TOKEN python3 answers.py            # /tmp/cuv/answers.md
    python3 answers.py --out answers.md --since 2026-12-17
    python3 answers.py --selftest                                 # the parser on made-up comments, offline

YouTube comments need YOUTUBE_API_KEY, a read-only Data API key, as scripts/yt_feedback.py uses: listing comments
with OAuth needs the youtube.force-ssl scope, which the upload token doesn't have. Without the key, only GitHub is
read, and the file says so. The output quotes people, so it goes to /tmp by default; paste from it rather than
committing it. Never put a key or token in the file.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import describe as D  # noqa: E402  (QMAP, ISSUES, stamp)

GH_REPO = "vertical-cloud-lab/digital-alloy-lab"
THREADS = [524, 527]          # the issue the video names, and this folder's PR
UPLOADS = {                   # video id -> (label, its timeline record)
    "R2FNKfitGIg": ("v2", HERE / "out" / "timeline.json"),
    "cHQ6MMo9KQU": ("v1", HERE / "out" / "timeline_v1.json"),
}
BOTS = {"claude[bot]", "vcl-bot[bot]", "github-actions[bot]"}
# A question marker at the start of a line: "Q3:", "**Q3**", "> q3)", "Question 3 -", "Q3 and ..." (not "Q30").
MARK = re.compile(r"^[\s>*_#\-]*(?:q|question\s*)([1-7])(?![0-9])[\s*_]*(?:[:.)\-–—]|\s|$)", re.I | re.M)
STAMP = re.compile(r"(?<![\d:])(\d{1,2}):([0-5]\d)(?![\d:])")


def feeds(q: str) -> list[int]:
    """The ping issues a question feeds, read from describe.QMAP's "Ping it feeds" text."""
    pings: list[int] = []
    for a, b in re.findall(r"pings? (\d+)(?:[–-](\d+))?", D.QMAP[q][1], re.I):
        pings += range(int(a), int(b or a) + 1)
    return [D.ISSUES[p] for p in dict.fromkeys(pings)]


def segments(text: str) -> list[tuple[str, str]]:
    """Split a comment at each question marker: [(question, its text)]. Text before the first marker is dropped."""
    marks = list(MARK.finditer(text))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        body = text[m.end():end].strip()
        if body:
            out.append((f"Q{m.group(1)}", body))
    return out


def scene_at(timeline: dict, t: float) -> dict | None:
    for sc in timeline["scenes"]:
        if sc["start"] <= t < sc["start"] + sc["seconds"]:
            return sc
    return None


def classify(c: dict, timelines: dict) -> list[tuple[str, str, str]]:
    """[(kind, key, text)]: ("q", "Q3", ...) for an answer, ("scene", scene id, ...) for feedback on a scene."""
    parts = segments(c["text"])
    if parts:
        return [("q", q, body) for q, body in parts]
    tl = timelines.get(c.get("video", ""))
    m = STAMP.search(c["text"])
    if tl and m:
        sc = scene_at(tl, int(m.group(1)) * 60 + int(m.group(2)))
        if sc and sc.get("q"):
            return [("q", sc["title"], c["text"].strip())]
        if sc:
            return [("scene", sc["id"], c["text"].strip())]
    return []


def gh_comments(n: int) -> list[dict]:
    raw = subprocess.run(["gh", "api", "--paginate", f"repos/{GH_REPO}/issues/{n}/comments"], check=True,
                         text=True, stdout=subprocess.PIPE).stdout
    items, i, dec, raw = [], 0, json.JSONDecoder(), raw.strip()
    while i < len(raw):
        page, i = dec.raw_decode(raw, i)  # --paginate prints one JSON array per page, back to back
        items += page
        while i < len(raw) and raw[i].isspace():
            i += 1
    return [{"where": f"{'PR' if n == 527 else 'issue'} {n}", "who": c["user"]["login"], "posted": c["created_at"],
             "link": c["html_url"], "text": c["body"] or "", "video": ""}
            for c in items if c["user"]["login"] not in BOTS]


def yt_comments(key: str) -> list[dict]:
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    yt = build("youtube", "v3", developerKey=key, cache_discovery=False)
    out = []

    def row(vid, c):
        s = c["snippet"]
        # YouTube display names are handles ("@name"); without the "@" they can't mention a GitHub user.
        return {"where": f"YouTube {UPLOADS[vid][0]}", "who": s.get("authorDisplayName", "").lstrip("@"),
                "posted": s.get("publishedAt", ""), "link": f"https://www.youtube.com/watch?v={vid}&lc={c['id']}",
                "text": s.get("textOriginal") or s.get("textDisplay") or "", "video": vid}

    for vid in UPLOADS:
        try:
            req = yt.commentThreads().list(part="snippet,replies", videoId=vid, maxResults=100, textFormat="plainText")
            while req:
                r = req.execute()
                for th in r["items"]:
                    top = th["snippet"]["topLevelComment"]
                    out.append(row(vid, top))
                    replies = th.get("replies", {}).get("comments", [])
                    if th["snippet"]["totalReplyCount"] > len(replies):
                        replies = yt.comments().list(part="snippet", parentId=top["id"], maxResults=100,
                                                     textFormat="plainText").execute()["items"]
                    out += [row(vid, rc) for rc in replies]
                req = yt.commentThreads().list_next(req, r)
        except HttpError as e:
            # Comments off, or the video gone: say so. Anything else (key, quota) must not look like "no answers".
            if not any(s in str(e.content) for s in ("commentsDisabled", "videoNotFound", "forbidden")):
                sys.exit(f"YouTube refused the request for {vid}: {e.reason}")
            print(f"skipped {vid}: {e.reason}", file=sys.stderr)
    return out


def quote(text: str, limit: int = 600) -> str:
    """One line, cut at `limit`, with "@name" written "(at)name": a pasted draft must not notify anyone, and any
    comment containing "@claude" would start a run."""
    t = re.sub(r"@(?=\w)", "(at)", re.sub(r"\s+", " ", text)).strip()
    return t if len(t) <= limit else t[:limit].rstrip() + " [...]"


def report(comments: list[dict], timelines: dict, youtube_read: bool) -> str:
    v2 = json.loads(UPLOADS["R2FNKfitGIg"][1].read_text())
    qtext = {n: q.replace(" ", " ") for _, n, q in v2["questions"]}
    qtime = {n: t for t, n, _ in v2["questions"]}
    by_q: dict[str, list] = {q: [] for q in D.QMAP}
    by_scene: dict[str, list] = {}
    for c in sorted(comments, key=lambda c: c["posted"]):
        for kind, key, body in classify(c, timelines):
            (by_q.setdefault(key, []) if kind == "q" else by_scene.setdefault(key, [])).append((c, body))
    n_ans = sum(map(len, by_q.values()))
    src = ", ".join(f"{'PR' if n == 527 else 'issue'} {n}" for n in THREADS)
    md = ["# Answers to the status video's seven questions", "",
          f"Read from {src}" + (" and both uploads on YouTube (v2 and v1)." if youtube_read else
                                 ". **YouTube was not read** (no YOUTUBE_API_KEY), so answers posted there are "
                                 "missing."),
          f"{n_ans} answer(s) in {len(comments)} comment(s). Written by `answers.py`; it posts nothing.", ""]
    for q in D.QMAP:
        dec, ping, change = D.QMAP[q]
        t = qtime[q]
        md += [f"## {q} ([{D.stamp(t)}](https://www.youtube.com/watch?v=R2FNKfitGIg&t={int(t)}s)): {qtext[q]}", "",
               f"Settles decision {dec}. Feeds {ping[0].lower() + ping[1:]}.", ""]
        rows = by_q[q]
        if not rows:
            md += ["No answers yet.", ""]
            continue
        md += [f"- **{quote(c['who'], 80)}**, {c['where']}, {c['posted'][:10]} ([link]({c['link']})): {quote(body)}"
               for c, body in rows]
        for issue in feeds(q):
            md += ["", f"Draft comment for issue {issue} (paste by hand; edit first):", "", "```markdown",
                   f"Answers to {q} of the copper DED status video "
                   f"(https://www.youtube.com/watch?v=R2FNKfitGIg&t={int(t)}s), \"{qtext[q]}\":", ""]
            md += [f"- {quote(c['who'], 80)} ({c['where']}, {c['posted'][:10]}, {c['link']}): {quote(body, 300)}"
                   for c, body in rows]
            md += ["", f"What an answer changes here (questions.md): {change}", "```"]
        md.append("")
    if by_scene:
        md += ["## Feedback on the content, by scene", ""]
        order = [sc["id"] for sc in v2["scenes"]]
        for sid in sorted(by_scene, key=lambda s: order.index(s) if s in order else 99):
            title = next((sc["title"] for sc in v2["scenes"] if sc["id"] == sid), sid)
            md += [f"**{title}**", ""]
            md += [f"- **{quote(c['who'], 80)}**, {c['where']}, {c['posted'][:10]} ([link]({c['link']})): {quote(body)}"
                   for c, body in by_scene[sid]]
            md.append("")
    return "\n".join(md) + "\n"


def selftest() -> None:
    v1 = json.loads(UPLOADS["cHQ6MMo9KQU"][1].read_text())
    v2 = json.loads(UPLOADS["R2FNKfitGIg"][1].read_text())
    tls = {"R2FNKfitGIg": v2, "cHQ6MMo9KQU": v1}
    cases = [
        ("Q3: the panel, if Facilities can price it this month.", "", [("q", "Q3")]),
        ("**Q1** yes.\n\nQ7) I'd take the head; buy the nozzle, build the mount.", "", [("q", "Q1"), ("q", "Q7")]),
        ("> q5 - preheat first", "", [("q", "Q5")]),
        ("Question 2: CuNi is enough to start.", "", [("q", "Q2")]),
        ("Q30 is not a question here", "", []),
        ("6:58 we'd fund the panel", "R2FNKfitGIg", [("q", "Q3")]),      # v2: Q3 is on screen 6:57-7:12
        ("6:45 yes, LPBF first", "R2FNKfitGIg", [("q", "Q1")]),          # v2: Q1 runs 6:41-6:50
        ("6:45 CuNi is enough", "cHQ6MMo9KQU", [("q", "Q2")]),           # v1: Q2 ran 6:41-6:49, so the upload matters
        ("3:10 the cost range looks wide", "R2FNKfitGIg", [("scene", "cost")]),
        ("great video", "R2FNKfitGIg", []),
        ("Q2 and Q4: yes to both", "", [("q", "Q2")]),                  # one marker per line; the rest is its text
    ]
    for text, vid, want in cases:
        got = [(k, key) for k, key, _ in classify({"text": text, "video": vid}, tls)]
        assert got == want, (text, vid, got, want)
    assert feeds("Q1") == [512, 513, 514], feeds("Q1")
    assert feeds("Q7") == [515, 516, 518, 519, 520, 521, 523], feeds("Q7")
    assert feeds("Q2") == [513, 522] and feeds("Q3") == [512, 515] and feeds("Q4") == [518, 522], \
        (feeds("Q2"), feeds("Q3"), feeds("Q4"))
    assert feeds("Q5") == [513] and feeds("Q6") == [514]
    fake = [{"where": "issue 524", "who": "someone", "posted": "2026-12-18T10:00:00Z", "video": "",
             "link": "https://example.invalid/1", "text": "Q3: the panel, then ask @claude to size it.\nQ6: no."},
            {"where": "YouTube v2", "who": "viewer", "posted": "2026-12-18T11:00:00Z", "video": "R2FNKfitGIg",
             "link": "https://example.invalid/2", "text": "3:10 the cost range looks wide"}]
    md = report(fake, tls, youtube_read=False)
    assert "@" not in md and "(at)claude" in md, "a mention would leak into a pasted draft"
    assert md.count("Draft comment for issue") == len(feeds("Q3")) + len(feeds("Q6")), md.count("Draft comment")
    assert "## Feedback on the content, by scene" in md and "**What it costs**" in md
    print(f"selftest ok: {len(cases)} comments sorted as expected; each question feeds "
          + ", ".join(f"{q}->{feeds(q)}" for q in D.QMAP))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default="/tmp/cuv/answers.md")
    ap.add_argument("--since", default="", help="only comments posted on or after this date (YYYY-MM-DD)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    timelines = {vid: json.loads(p.read_text()) for vid, (_, p) in UPLOADS.items()}
    comments = [c for n in THREADS for c in gh_comments(n)]
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if key:
        comments += yt_comments(key)
    if a.since:
        comments = [c for c in comments if c["posted"][:10] >= a.since]
    text = report(comments, timelines, bool(key))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    n = text.count("\n- **")
    print(f"wrote {out} ({len(comments)} comments read, {n} sorted; YouTube {'read' if key else 'not read'})")


if __name__ == "__main__":
    main()
