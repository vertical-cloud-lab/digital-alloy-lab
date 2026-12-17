#!/usr/bin/env python3
"""Post to, and read from, Slack #lpbf-build as the lab's LPBF bot.

The bot token (`SLACK_LPBF_BOT_TOKEN`, job env in claude.yml) is a Slack bot
token with `chat:write` and `channels:history` only. This helper is pinned to
one channel and cleans every post first (GitHub-style links, bold, headings
and bullets become Slack mrkdwn; top-level posts are capped at 700 characters).
See .claude/skills/lpbf-slack/SKILL.md for when to post and what to say.

    python scripts/lpbf_slack.py check
    python scripts/lpbf_slack.py recent [--limit 30] [--thread TS]
    python scripts/lpbf_slack.py post --text "..." [--thread TS] [--skip-if-posted URL] [--dry-run]
    python scripts/lpbf_slack.py post --file msg.md ...
    python scripts/lpbf_slack.py post --file msg.md --thread TS --broadcast   # reply, also shown in channel
    python scripts/lpbf_slack.py edit --ts TS --file msg.md [--note "..."] [--dry-run]

Standard library only. Never prints the token.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

CHANNEL = "C0CSLKDG204"  # #lpbf-build in the Vertical Cloud Lab workspace
API = "https://slack.com/api/"

# Text that must never reach the channel. The match itself is never printed.
BLOCKED = [
    (re.compile(r"xox[abposr]-[A-Za-z0-9-]+"), "Slack token"),
    (re.compile(r"\b(ghp|gho|ghs|ghu|github_pat)_[A-Za-z0-9_]{10,}"), "GitHub token"),
    (re.compile(r"\btskey-[A-Za-z0-9-]+"), "Tailscale key"),
    (re.compile(r"sk-ant-[A-Za-z0-9_-]+"), "Anthropic key"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "e-mail address"),
    (re.compile(r"\+?1?[ (.-]*\d{3}[ ).-]+\d{3}[ .-]\d{4}\b"), "phone number"),
    (re.compile(r"X-Amz-Signature|[?&](sig|sv|se|token|code)=", re.I), "signed or private link"),
    (re.compile(r"\b[\w-]+\.ts\.net\b|\btail[0-9a-f]{4,}\b", re.I), "tailnet name"),
    (re.compile(r"/home/[a-z]|[A-Z]:\\Users\\", re.I), "home path"),
]

# Workflow trigger handles: harmless in Slack, but text copied back to GitHub
# would start a run, so they go out as inline code without the @.
TRIGGER = re.compile(r"(?<![`\w])@(claude(?:-[a-z]+)?(?:\+[\w.-]+)?)", re.I)
# No channel-wide pings from the bot.
BROADCAST = re.compile(r"<!(channel|here|everyone)[^>]*>|(?<!\w)@(channel|here|everyone)\b", re.I)

# A top-level post is a headline, a link, a few bullets and an ask; details go in
# the linked doc or a thread reply. --long overrides.
MAX_TOP_LEVEL = 700


def to_mrkdwn(text: str) -> str:
    """Turn the GitHub markdown runs tend to write into Slack mrkdwn."""
    text = re.sub(r"\[([^\]\n]+)\]\((https?://[^)\s]+)\)", r"<\2|\1>", text)  # [label](url)
    text = re.sub(r"\*\*([^*\n]+)\*\*", r"*\1*", text)  # **bold**
    text = re.sub(r"(?m)^#{1,6}\s+(.+)$", r"*\1*", text)  # headings
    text = re.sub(r"(?m)^(\s*)[-*]\s+", r"\1• ", text)  # bullets
    return text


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


def clean(text: str) -> str:
    """Strip broadcasts, defuse trigger handles, refuse anything on the block list."""
    for pat, what in BLOCKED:
        if pat.search(text):
            sys.exit(f"Refusing to post: found {what} in the text. Remove it and try again.")
    text = BROADCAST.sub("", text)
    text = TRIGGER.sub(lambda m: f"`{m.group(1)}`", text)
    return text.strip()


def run_footer() -> str:
    """Link the run and the comment that started it, so a reader can find the source."""
    server, repo, run = (os.environ.get(k) for k in ("GITHUB_SERVER_URL", "GITHUB_REPOSITORY", "GITHUB_RUN_ID"))
    if not (server and repo and run):
        return ""
    parts = [f"<{server}/{repo}/actions/runs/{run}|run>"]
    try:
        with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f:
            ev = json.load(f)
        src = (ev.get("comment") or ev.get("review") or ev.get("issue") or {}).get("html_url")
        if src:
            parts.insert(0, f"<{src}|request>")
    except (KeyError, OSError, ValueError):
        pass
    return "_Posted by a Claude run in digital-alloy-lab: " + " · ".join(parts) + "_"


def history(limit: int, thread: str | None = None) -> list[dict]:
    if thread:
        return _call("conversations.replies", {"channel": CHANNEL, "ts": thread, "limit": limit}, get=True)["messages"]
    return _call("conversations.history", {"channel": CHANNEL, "limit": limit}, get=True)["messages"]


def _find(ts: str, thread: str | None) -> dict:
    """The message at ts, top-level or (with thread) a reply."""
    if thread:
        msgs = history(200, thread)
    else:
        msgs = _call("conversations.history",
                     {"channel": CHANNEL, "latest": ts, "inclusive": "true", "limit": 1}, get=True)["messages"]
    for m in msgs:
        if m.get("ts") == ts:
            return m
    sys.exit(f"No message at ts {ts}" + ("" if thread else " (for a thread reply, pass --thread)") + ".")


def _body(text: str, top_level: bool, long: bool) -> str:
    body = clean(to_mrkdwn(text))
    if top_level and not long and len(body) > MAX_TOP_LEVEL:
        sys.exit(
            f"Too long for a top-level post ({len(body)} characters, limit {MAX_TOP_LEVEL}). Keep the "
            "headline, the link, at most four short bullets and the ask; move the rest to the linked "
            "doc or a thread reply. Pass --long only if it really can't be shorter."
        )
    return body


def cmd_check(_: argparse.Namespace) -> None:
    me = _call("auth.test")
    print(f"ok: bot {me.get('user')} in team {me.get('team')}")
    msgs = history(1)
    print(f"ok: can read #lpbf-build ({len(msgs)} message fetched)")


def cmd_recent(a: argparse.Namespace) -> None:
    msgs = history(a.limit, a.thread)
    # conversations.history is newest first; conversations.replies is already oldest first.
    for m in (msgs if a.thread else reversed(msgs)):
        who = m.get("bot_profile", {}).get("name") or m.get("user_profile", {}).get("real_name") or m.get("user", "?")
        replies = f" [{m['reply_count']} replies]" if m.get("reply_count") else ""
        first = (m.get("text") or "").replace("\n", " ")[: a.width]
        print(f"{m['ts']}  {who}{replies}: {first}")


def cmd_post(a: argparse.Namespace) -> None:
    text = a.text if a.text is not None else open(a.file, encoding="utf-8").read()
    if a.skip_if_posted:
        # The URL must not run on into more of a path (.../pull/46 vs .../pull/467);
        # a query string (?t=60) or closing > is fine. Thread replies count too.
        pat = re.compile(re.escape(a.skip_if_posted) + r"(?![\w-])")
        seen = history(200) + (history(200, a.thread) if a.thread else [])
        for m in seen:
            if pat.search(m.get("text") or ""):
                print(f"skipped: {a.skip_if_posted} was already posted at ts {m['ts']}")
                return
    if a.broadcast and not a.thread:
        sys.exit("--broadcast only applies to a thread reply (--thread).")
    body = _body(text, not a.thread, a.long)
    footer = "" if a.no_footer else run_footer()
    if footer:
        body += "\n" + footer
    if a.dry_run:
        print(body)
        return
    payload = {"channel": CHANNEL, "text": body, "unfurl_links": False, "unfurl_media": True}
    if a.thread:
        payload["thread_ts"] = a.thread
        payload["reply_broadcast"] = a.broadcast
    out = _call("chat.postMessage", payload)
    print(f"posted: ts {out['ts']}")


def cmd_edit(a: argparse.Namespace) -> None:
    """Edit one of the bot's own posts, only while nobody else has replied or reacted.

    An edit is silent: nobody is notified and Slack doesn't show what changed. Once a person
    has engaged, post a thread reply with --broadcast instead.
    """
    m = _find(a.ts, a.thread)
    me = _call("auth.test")
    if m.get("bot_id") != me.get("bot_id") and m.get("user") != me.get("user_id"):
        sys.exit("Refusing to edit: that message is not the bot's own.")
    others = [u for u in m.get("reply_users", []) if u != me.get("user_id")]
    if others or m.get("reactions"):
        sys.exit("Refusing to edit: people have already replied or reacted. Post a thread reply "
                 "with --broadcast so they see the change.")
    old = (m.get("text") or "").splitlines()
    footer = old[-1] if old and old[-1].startswith("_Posted by a Claude run") else ""
    text = a.text if a.text is not None else open(a.file, encoding="utf-8").read()
    body = _body(text, not a.thread, a.long)
    if a.note:
        # Slack renders <!date^...> in each reader's own time zone.
        body += f"\n_<!date^{int(time.time())}^Updated {{date_short}} {{time}}|Updated>: {clean(a.note)}_"
    if footer:
        body += "\n" + footer
    if a.dry_run:
        print(body)
        return
    _call("chat.update", {"channel": CHANNEL, "ts": a.ts, "text": body})
    print(f"edited: ts {a.ts}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="token works and can read the channel").set_defaults(fn=cmd_check)
    r = sub.add_parser("recent", help="list recent messages, or one thread's replies")
    r.add_argument("--limit", type=int, default=30)
    r.add_argument("--thread", help="ts of a top-level message")
    r.add_argument("--width", type=int, default=160)
    r.set_defaults(fn=cmd_recent)
    s = sub.add_parser("post", help="post a message (mrkdwn) to #lpbf-build")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--text")
    g.add_argument("--file")
    s.add_argument("--thread", help="reply in this thread (ts) instead of posting top-level")
    s.add_argument("--skip-if-posted", metavar="URL", help="do nothing if a recent message already has this URL")
    s.add_argument("--long", action="store_true", help=f"allow a top-level post over {MAX_TOP_LEVEL} characters")
    s.add_argument("--no-footer", action="store_true", help="leave off the run/request links")
    s.add_argument("--dry-run", action="store_true", help="print the cleaned message, post nothing")
    s.add_argument("--broadcast", action="store_true",
                   help="with --thread: also show the reply in the channel (for changes people must see)")
    s.set_defaults(fn=cmd_post)
    e = sub.add_parser("edit", help="edit one of the bot's own posts (only before anyone replies or reacts)")
    ge = e.add_mutually_exclusive_group(required=True)
    ge.add_argument("--text")
    ge.add_argument("--file")
    e.add_argument("--ts", required=True, help="ts of the message to edit")
    e.add_argument("--thread", help="parent ts, if the message is a thread reply")
    e.add_argument("--note", help='what changed, shown as "Updated <time>: <note>" (use it when the meaning changes)')
    e.add_argument("--long", action="store_true", help=f"allow a top-level post over {MAX_TOP_LEVEL} characters")
    e.add_argument("--dry-run", action="store_true", help="print the new text, change nothing")
    e.set_defaults(fn=cmd_edit)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
