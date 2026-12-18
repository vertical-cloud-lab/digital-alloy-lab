#!/usr/bin/env python3
"""Notify Slack #lpbf-build of a new LPBF video, as the lab's LPBF bot.

The channel is a notification feed, not a place for discussion: each post is one
line with a 4-6 word description and three links (the video, the GitHub comment
that asked for it, and the run's reply). Feedback goes on YouTube or GitHub.

    python scripts/lpbf_slack.py check
    python scripts/lpbf_slack.py recent [--limit 30]
    python scripts/lpbf_slack.py notify --desc "Chamber door on shorter rails" \\
        --video https://youtu.be/<id> --response <comment id or URL> [--request URL] [--dry-run]

In an @claude run, --request defaults to the comment that started the run, and
--response takes the run's own comment id (claude_comment_id) or a full URL.
A video already in the channel is skipped. The token (`SLACK_LPBF_BOT_TOKEN`,
job env in claude.yml) has chat:write and channels:history only. Standard
library only. Never prints the token. See .claude/skills/lpbf-slack/SKILL.md.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request

CHANNEL = "C0CSLKDG204"  # #lpbf-build in the Vertical Cloud Lab workspace
API = "https://slack.com/api/"
MIN_WORDS, MAX_WORDS = 4, 6

# Text that must never reach the channel. The match itself is never printed.
BLOCKED = [
    (re.compile(r"xox[abposr]-[A-Za-z0-9-]+"), "Slack token"),
    (re.compile(r"\b(ghp|gho|ghs|ghu|github_pat)_[A-Za-z0-9_]{10,}"), "GitHub token"),
    (re.compile(r"\btskey-[A-Za-z0-9-]+"), "Tailscale key"),
    (re.compile(r"sk-ant-[A-Za-z0-9_-]+"), "Anthropic key"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "e-mail address"),
    (re.compile(r"X-Amz-Signature|[?&](sig|sv|se|token|code)=", re.I), "signed or private link"),
    (re.compile(r"\b[\w-]+\.ts\.net\b|\btail[0-9a-f]{4,}\b", re.I), "tailnet name"),
]
YOUTUBE = re.compile(r"^https://(youtu\.be/|(www\.)?youtube\.com/)")


def _token() -> str:
    tok = os.environ.get("SLACK_LPBF_BOT_TOKEN", "")
    if not tok:
        sys.exit("SLACK_LPBF_BOT_TOKEN is not set (it is a DAL repo secret, job env in claude.yml).")
    return tok


def _call(method: str, payload: dict | None = None, get: bool = False) -> dict:
    headers = {"Authorization": f"Bearer {_token()}"}
    if get:
        url = API + method + "?" + urllib.parse.urlencode(payload or {})
        req = urllib.request.Request(url, headers=headers)
    else:
        headers["Content-Type"] = "application/json; charset=utf-8"
        req = urllib.request.Request(API + method, data=json.dumps(payload or {}).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if not out.get("ok"):
        sys.exit(f"Slack {method} failed: {out.get('error')}")
    return out


def history(limit: int) -> list[dict]:
    return _call("conversations.history", {"channel": CHANNEL, "limit": limit}, get=True)["messages"]


def _event() -> dict:
    try:
        with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f:
            return json.load(f)
    except (KeyError, OSError, ValueError):
        return {}


def request_url(ev: dict) -> str | None:
    """The comment (or review, or issue) that started this run."""
    return (ev.get("comment") or ev.get("review") or ev.get("issue") or ev.get("pull_request") or {}).get("html_url")


def response_url(value: str, ev: dict) -> str:
    """A full URL as given, or a bare comment id turned into one on this run's thread."""
    if value.startswith("https://"):
        return value
    if not value.isdigit():
        sys.exit("--response must be a URL or the numeric id of the run's own comment.")
    server, repo = os.environ.get("GITHUB_SERVER_URL"), os.environ.get("GITHUB_REPOSITORY")
    number = (ev.get("issue") or ev.get("pull_request") or {}).get("number")
    if not (server and repo and number):
        sys.exit("Can't build the response link outside an @claude run; pass the full URL.")
    # issues/<n> redirects to pull/<n> for a PR, and the anchor works on both.
    return f"{server}/{repo}/issues/{number}#issuecomment-{value}"


def check_desc(desc: str) -> str:
    desc = " ".join(desc.split()).rstrip(".")
    n = len(desc.split())
    if not MIN_WORDS <= n <= MAX_WORDS:
        sys.exit(f"--desc has {n} words; use {MIN_WORDS}-{MAX_WORDS} (what the video is about, nothing more).")
    if re.search(r"https?://|[<>*_`|]|@", desc):
        sys.exit("--desc is plain words only: no links, formatting or @-mentions.")
    return desc


def cmd_check(_: argparse.Namespace) -> None:
    me = _call("auth.test")
    print(f"ok: bot {me.get('user')} in team {me.get('team')}")
    print(f"ok: can read #lpbf-build ({len(history(1))} message fetched)")


def cmd_recent(a: argparse.Namespace) -> None:
    for m in reversed(history(a.limit)):
        who = m.get("bot_profile", {}).get("name") or m.get("user_profile", {}).get("real_name") or m.get("user", "?")
        print(f"{m['ts']}  {who}: {(m.get('text') or '').replace(chr(10), ' ')[:160]}")


def cmd_notify(a: argparse.Namespace) -> None:
    ev = _event()
    desc = check_desc(a.desc)
    request = a.request or request_url(ev)
    if not request:
        sys.exit("No triggering comment found (not an @claude run?); pass --request URL.")
    response = response_url(a.response, ev)
    for url in (a.video, request, response):
        if not url.startswith("https://") or re.search(r"[\s<>|]", url):
            sys.exit(f"Not a clean https link: {url}")
    if not YOUTUBE.match(a.video):
        print("note: the video is not on YouTube; prefer a YouTube link when there is one.", file=sys.stderr)
    body = f"*{desc}*  <{a.video}|video> · <{request}|request> · <{response}|response>"
    for pat, what in BLOCKED:
        if pat.search(body):
            sys.exit(f"Refusing to post: found {what} in the text.")
    # One post per video: a new version is a new upload with a new link.
    pat = re.compile(re.escape(a.video) + r"(?![\w-])")
    for m in history(200):
        if pat.search(m.get("text") or ""):
            print(f"skipped: {a.video} was already posted at ts {m['ts']}")
            return
    if a.dry_run:
        print(body)
        return
    out = _call("chat.postMessage", {"channel": CHANNEL, "text": body, "unfurl_links": False, "unfurl_media": False})
    print(f"posted: ts {out['ts']}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="token works and can read the channel").set_defaults(fn=cmd_check)
    r = sub.add_parser("recent", help="list recent messages")
    r.add_argument("--limit", type=int, default=30)
    r.set_defaults(fn=cmd_recent)
    n = sub.add_parser("notify", help="post one notification line for a new video")
    n.add_argument("--desc", required=True, help=f"{MIN_WORDS}-{MAX_WORDS} plain words: what the video is about")
    n.add_argument("--video", required=True, help="the video link (YouTube preferred)")
    n.add_argument("--response", required=True, help="the run's own GitHub comment: numeric id or URL")
    n.add_argument("--request", help="the triggering comment URL (default: from the run's event)")
    n.add_argument("--dry-run", action="store_true", help="print the line, post nothing")
    n.set_defaults(fn=cmd_notify)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
