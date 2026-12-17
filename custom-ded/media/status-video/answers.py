"""Collect the answers to the video's seven questions, and draft the follow-up each one feeds.

The video asks for answers in comments that start with the question's number ("Q3: ..."), on YouTube or on
issue 524. Some will come back as a timestamp instead ("6:57 we'd fund the panel"). This reads the comments on
issue 524 and PR 527, and on both uploads when a YouTube key is set; sorts each answer under its question (by its
number, or by the question on screen at its timestamp in that upload, rounded down as viewers see times); and
writes one markdown file to read and paste from. For each question: the answers, with who, where, when and a link,
and a draft comment for each ping issue the question feeds (questions.md's "Ping it feeds", via describe.QMAP).
Comments with a timestamp before the questions are listed under the scene they point at, as feedback on the
content; anything else is listed as unsorted, for a person to read, so no comment is dropped. Quoted lines
("> Q2: ...") are ignored, so a quote-reply doesn't count as the quoted answer. Bots, the channel's own comments
and anything before 2026-12-17 (v1's upload) are skipped. It posts nothing.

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
V2 = "R2FNKfitGIg"           # a GitHub comment's timestamp is read against the current upload
SINCE = "2026-12-17"          # v1 went up that day; earlier comments can't be answers
# A question marker at the start of a line, after an optional reply handle, bullet or emphasis: "Q3:", "**Q3:**",
# "Q 3,", "(Q3)", "Question 3 -", "@handle Q3:", "Q3/Q4:", "Q3 and Q4:". Not "Q30", not a range ("Q1-Q7"), not
# a calendar quarter ("Q3 2027"). Quoted lines ("> Q2: ...") are taken out before this runs.
MARK = re.compile(
    r"^[ \t]*(?:@[\w.\-]+[ \t]+)?[ \t*_#\-•(\[]*"
    r"(?:q|question)[ \t]*([1-7])(?![0-9])"
    r"((?:[ \t]*(?:/|,|&|\band\b)[ \t]*(?:q|question)?[ \t]*[1-7](?![0-9]))*)"
    r"(?![ \t]*[–—-][ \t]*(?:q|question)?[ \t]*\d)"
    r"(?![ \t]+\d{4})"
    r"[ \t*_\])]*(?:[:.)\-–—,;?!/]|[ \t]|$)",
    re.I | re.M)
STAMP = re.compile(r"(?<![\d:])(\d{1,2}):([0-5]\d)(?![\d:])")


def feeds(q: str) -> list[int]:
    """The ping issues a question feeds, read from describe.QMAP's "Ping it feeds" text."""
    pings: list[int] = []
    for a, b in re.findall(r"pings? (\d+)(?:[–-](\d+))?", D.QMAP[q][1], re.I):
        pings += range(int(a), int(b or a) + 1)
    return [D.ISSUES[p] for p in dict.fromkeys(pings)]


def unquoted(text: str) -> str:
    """The comment without its quoted lines: a quote-reply repeats someone else's answer."""
    return "\n".join(line for line in text.replace("\r\n", "\n").split("\n") if not line.lstrip().startswith(">"))


def segments(text: str) -> list[tuple[str, str]]:
    """Split a comment at each question marker: [(question, its text)], one row per question a marker names.
    Text before the first marker is dropped."""
    text = unquoted(text)
    marks = list(MARK.finditer(text))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        body = re.sub(r"^[\s*_]+", "", text[m.end():end]).strip()
        if body:
            for n in dict.fromkeys(m.group(1) + "".join(re.findall(r"[1-7]", m.group(2)))):
                out.append((f"Q{n}", body))
    return out


def scene_at(timeline: dict, t: int) -> dict | None:
    """The scene a viewer means by m:ss. Times are shown rounded down (the description, the chapters, YouTube's
    own clock), so a scene starting at 6:41.7 is "6:41": take the last scene whose start, rounded down, is at or
    before t. None past the end of the cut."""
    if t > timeline["seconds"]:
        return None
    hits = [sc for sc in timeline["scenes"] if int(sc["start"]) <= t]
    return hits[-1] if hits else None


def classify(c: dict, timelines: dict) -> list[tuple[str, str, str]]:
    """[(kind, key, text)]: ("q", "Q3", ...) for an answer, ("scene", scene id, ...) for feedback on a scene, and
    ("unsorted", "", ...) for anything else, so that no comment is dropped."""
    parts = segments(c["text"])
    if parts:
        return [("q", q, body) for q, body in parts]
    text = unquoted(c["text"]).strip()
    tl = timelines.get(c.get("video") or V2)
    m = STAMP.search(text)
    sc = scene_at(tl, int(m.group(1)) * 60 + int(m.group(2))) if tl and m else None
    if sc and sc.get("q"):
        return [("q", sc["title"], text)]
    if sc:
        return [("scene", sc["id"], text)]
    return [("unsorted", "", text)] if text else []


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
            for c in items if c["user"].get("type") != "Bot"]


def yt_comments(key: str) -> tuple[list[dict], list[str]]:
    """Every comment and reply on each upload, except the channel's own (a pinned list of the questions, say), and
    the labels of the uploads actually read."""
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    yt = build("youtube", "v3", developerKey=key, cache_discovery=False)
    out, read = [], []

    def row(vid, c):
        s = c["snippet"]
        # YouTube display names are handles ("@name"); without the "@" they can't mention a GitHub user.
        return {"where": f"YouTube {UPLOADS[vid][0]}", "who": s.get("authorDisplayName", "").lstrip("@"),
                "posted": s.get("publishedAt", ""), "link": f"https://www.youtube.com/watch?v={vid}&lc={c['id']}",
                "text": s.get("textOriginal") or s.get("textDisplay") or "", "video": vid,
                "channel": (s.get("authorChannelId") or {}).get("value", "")}

    for vid in UPLOADS:
        try:
            items = yt.videos().list(part="snippet", id=vid).execute().get("items", [])
            owner = items[0]["snippet"]["channelId"] if items else ""
            rows = []
            req = yt.commentThreads().list(part="snippet,replies", videoId=vid, maxResults=100, textFormat="plainText")
            while req:
                r = req.execute()
                for th in r["items"]:
                    top = th["snippet"]["topLevelComment"]
                    rows.append(row(vid, top))
                    replies = th.get("replies", {}).get("comments", [])
                    if th["snippet"]["totalReplyCount"] > len(replies):
                        replies, rq = [], yt.comments().list(part="snippet", parentId=top["id"], maxResults=100,
                                                             textFormat="plainText")
                        while rq:
                            rr = rq.execute()
                            replies += rr["items"]
                            rq = yt.comments().list_next(rq, rr)
                    rows += [row(vid, rc) for rc in replies]
                req = yt.commentThreads().list_next(req, r)
            out += [x for x in rows if not owner or x["channel"] != owner]
            read.append(UPLOADS[vid][0])
        except HttpError as e:
            # Comments off, or the video gone: say so and go on. Anything else (a bad or restricted key, quota) must
            # stop the run rather than look like "no answers".
            if not any(s in str(e.content) for s in ("commentsDisabled", "videoNotFound")):
                sys.exit(f"YouTube refused the request for {vid}: {e.reason}")
            print(f"skipped {vid}: {e.reason}", file=sys.stderr)
    return out, read


def quote(text: str, limit: int = 600) -> str:
    """One line, cut at `limit`, with "@name" written "(at)name": a pasted draft must not notify anyone, and any
    comment containing "@claude" would start a run."""
    t = re.sub(r"@(?=\w)", "(at)", re.sub(r"\s+", " ", text)).strip()
    return t if len(t) <= limit else t[:limit].rstrip() + " [...]"


def report(comments: list[dict], timelines: dict, youtube_read: list[str]) -> str:
    v2 = json.loads(UPLOADS[V2][1].read_text())
    qtext = {n: q.replace(" ", " ") for _, n, q in v2["questions"]}
    qtime = {n: t for t, n, _ in v2["questions"]}
    by_q: dict[str, list] = {q: [] for q in D.QMAP}
    by_scene: dict[str, list] = {}
    unsorted: list = []
    for c in sorted(comments, key=lambda c: c["posted"]):
        for kind, key, body in classify(c, timelines):
            if kind == "q":
                by_q.setdefault(key, []).append((c, body))
            elif kind == "scene":
                by_scene.setdefault(key, []).append((c, body))
            else:
                unsorted.append((c, body))
    n_ans = sum(map(len, by_q.values()))
    src = ", ".join(f"{'PR' if n == 527 else 'issue'} {n}" for n in THREADS)
    if youtube_read:
        yt = f" and YouTube ({', '.join(youtube_read)}; the channel's own comments skipped)."
        if len(youtube_read) < len(UPLOADS):
            yt += " **Not every upload could be read**; see the run's output."
    else:
        yt = ". **YouTube was not read** (no YOUTUBE_API_KEY), so answers posted there are missing."
    md = ["# Answers to the status video's seven questions", "",
          f"Read from {src}{yt} {n_ans} answer(s), {sum(map(len, by_scene.values()))} comment(s) on scenes and "
          f"{len(unsorted)} unsorted, from {len(comments)} comment(s). Written by `answers.py`; it posts nothing.", ""]

    def line(c, body, limit=600):
        return f"- **{quote(c['who'], 80)}**, {c['where']}, {c['posted'][:10]} ([link]({c['link']})): {quote(body, limit)}"

    for q in D.QMAP:
        dec, ping, change = D.QMAP[q]
        t = qtime[q]
        # QMAP's decision cell is either "4 (...)" or "none ...; ..." (Q6, Q7): say the second as prose.
        settles = (f"Settles decision {dec}" if not dec.startswith("none") else
                   "Settles no decision directly; it bears on " + dec.split("; ", 1)[1] if dec.startswith("none directly; ")
                   else f"Settles no decision{dec[4:]}")
        md += [f"## {q} ([{D.stamp(t)}](https://www.youtube.com/watch?v={V2}&t={int(t)}s)): {qtext[q]}", "",
               f"{settles}. Feeds {ping[0].lower() + ping[1:]}.", ""]
        rows = by_q[q]
        if not rows:
            md += ["No answers yet.", ""]
            continue
        md += [line(c, body) for c, body in rows]
        for issue in feeds(q):
            md += ["", f"Draft comment for issue {issue} (paste by hand; edit first):", "", "```markdown",
                   f"Answers to {q} of the copper DED status video "
                   f"(https://www.youtube.com/watch?v={V2}&t={int(t)}s), \"{qtext[q]}\":", ""]
            md += [f"- {quote(c['who'], 80)} ({c['where']}, {c['posted'][:10]}, {c['link']}): {quote(body, 300)}"
                   for c, body in rows]
            md += ["", f"What an answer changes here (questions.md): {change}", "```"]
        md.append("")
    if by_scene:
        md += ["## Feedback on the content, by scene", ""]
        order = [sc["id"] for sc in v2["scenes"]]
        for sid in sorted(by_scene, key=lambda s: order.index(s) if s in order else 99):
            title = next((sc["title"] for sc in v2["scenes"] if sc["id"] == sid), sid)
            md += [f"**{title}**", ""] + [line(c, body) for c, body in by_scene[sid]] + [""]
    if unsorted:
        md += ["## Unsorted: read these by hand", "",
               "No question number at the start of a line and no timestamp inside the cut. Some may still be "
               "answers (\"For Q3, ...\", a numbered list).", ""]
        md += [line(c, body) for c, body in unsorted] + [""]
    return "\n".join(md) + "\n"


def selftest() -> None:
    v1 = json.loads(UPLOADS["cHQ6MMo9KQU"][1].read_text())
    v2 = json.loads(UPLOADS[V2][1].read_text())
    tls = {V2: v2, "cHQ6MMo9KQU": v1}
    cases = [
        ("Q3: the panel, if Facilities can price it this month.", "", ["Q3"]),
        ("**Q1** yes.\n\nQ7) I'd take the head; buy the nozzle, build the mount.", "", ["Q1", "Q7"]),
        ("**Q3:** the panel", "", ["Q3"]),
        ("Q 3, the panel", "", ["Q3"]),
        ("Q3; the panel", "", ["Q3"]),
        ("(Q3) the panel", "", ["Q3"]),
        ("• Q3: the panel", "", ["Q3"]),
        ("@someone Q3: the panel", "cHQ6MMo9KQU", ["Q3"]),             # YouTube pre-fills the handle on replies
        ("Q3/Q4: yes to both", "", ["Q3", "Q4"]),
        ("Q2 and Q4: yes to both", "", ["Q2", "Q4"]),
        ("Question 2: CuNi is enough to start.", "", ["Q2"]),
        ("q5 - preheat first", "", ["Q5"]),
        ("> Q2: CuNi is enough to start.\n\nI disagree: pure copper matters.", "", ["unsorted"]),  # a quote-reply
        ("> Q2: CuNi is enough.\r\n\r\nQ2: no, pure copper matters.", "", ["Q2"]),
        ("Q30 is not a question here", "", ["unsorted"]),
        ("Q1–Q7: thoughts on all of them", "", ["unsorted"]),          # a range, not an answer to Q1
        ("Q3 2027 works for Facilities", "", ["unsorted"]),            # a calendar quarter
        ("For Q3, the panel.", "", ["unsorted"]),                      # listed for a person, not dropped
        ("6:58 we'd fund the panel", V2, ["Q3"]),
        ("6:45 yes, LPBF first", V2, ["Q1"]),
        ("6:45 CuNi is enough", "cHQ6MMo9KQU", ["Q2"]),                # the upload matters
        ("6:57 we'd fund the panel", "", ["Q3"]),                      # a GitHub comment: read against v2
        ("3:10 the cost range looks wide", V2, ["cost"]),
        ("9:30 is past the end", V2, ["unsorted"]),
        ("great video", V2, ["unsorted"]),
    ]
    # Every time a viewer is shown (the description and questions.md round down) lands on its own question.
    for vid, tl in tls.items():
        for t, n, _ in tl["questions"]:
            cases.append((f"{D.stamp(t)} my answer", vid, [n]))
    for text, vid, want in cases:
        got = [key or kind for kind, key, _ in classify({"text": text, "video": vid}, tls)]
        assert got == want, (text, vid, got, want)
    assert feeds("Q1") == [512, 513, 514], feeds("Q1")
    assert feeds("Q7") == [515, 516, 518, 519, 520, 521, 523], feeds("Q7")
    assert feeds("Q2") == [513, 522] and feeds("Q3") == [512, 515] and feeds("Q4") == [518, 522], \
        (feeds("Q2"), feeds("Q3"), feeds("Q4"))
    assert feeds("Q5") == [513] and feeds("Q6") == [514]
    fake = [{"where": "issue 524", "who": "someone", "posted": "2026-12-18T10:00:00Z", "video": "",
             "link": "https://example.invalid/1", "text": "Q3: the panel, then ask @claude to size it.\nQ6: no."},
            {"where": "YouTube v2", "who": "viewer", "posted": "2026-12-18T11:00:00Z", "video": V2,
             "link": "https://example.invalid/2", "text": "3:10 the cost range looks wide"},
            {"where": "issue 524", "who": "other", "posted": "2026-12-18T12:00:00Z", "video": "",
             "link": "https://example.invalid/3", "text": "For Q3, the panel."}]
    md = report(fake, tls, youtube_read=[])
    assert "@" not in md and "(at)claude" in md, "a mention would leak into a pasted draft"
    assert md.count("Draft comment for issue") == len(feeds("Q3")) + len(feeds("Q6")), md.count("Draft comment")
    assert "## Feedback on the content, by scene" in md and "**What it costs**" in md
    assert "## Unsorted: read these by hand" in md and "For Q3, the panel." in md
    print(f"selftest ok: {len(cases)} comments sorted as expected; each question feeds "
          + ", ".join(f"{q}->{feeds(q)}" for q in D.QMAP))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default="/tmp/cuv/answers.md")
    ap.add_argument("--since", default=SINCE, help=f"only comments posted on or after this date (default {SINCE})")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    timelines = {vid: json.loads(p.read_text()) for vid, (_, p) in UPLOADS.items()}
    comments = [c for n in THREADS for c in gh_comments(n)]
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    read: list[str] = []
    if key:
        yt, read = yt_comments(key)
        comments += yt
    comments = [c for c in comments if c["posted"][:10] >= a.since]
    text = report(comments, timelines, read)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print(f"wrote {out} ({len(comments)} comments since {a.since}; YouTube {'read: ' + ', '.join(read) if read else 'not read'})")


if __name__ == "__main__":
    main()
