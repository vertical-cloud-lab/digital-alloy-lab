#!/usr/bin/env python3
"""List one person's activity across GitHub issues and PRs, sorted by time.

This is the raw material for an agent-work case study. For each thread it
lists the issue or PR the person opened, every comment they wrote, and,
with --bot-replies, the agent's reply to each of their agent mentions (run
status, duration, job-run link, branch, headline). With --commits it adds
the commits on each PR. Every row carries its URL.

Needs: the GitHub CLI (`gh`) logged in with read access to the repos,
and Python 3.9+ (standard library only).

Examples:
  # Find the threads with the search API, then list the person's events.
  python timeline.py --login ronnie-guymon --search-repo vertical-cloud-lab/caliber

  # Or name the threads yourself (issue and PR numbers both work).
  python timeline.py --login gage-erickson --bot-replies --commits \
      --thread vertical-cloud-lab/digital-alloy-lab#219 \
      --thread vertical-cloud-lab/digital-alloy-lab#269

The output is a Markdown table on stdout (or --format tsv / json). It holds
unredacted excerpts, so treat it as working material, not as something to
publish.
"""
import argparse
import json
import re
import subprocess
import sys
import urllib.parse

AGENT_TAG_DEFAULT = r"(?<![\w/@])@claude[\w.+:-]*"


def gh_api(path):
    """Call `gh api --paginate` and return a list of the JSON values it printed."""
    out = subprocess.run(
        ["gh", "api", "--paginate", "-H", "Accept: application/vnd.github+json", path],
        check=True, capture_output=True, text=True,
    ).stdout
    dec, pos, vals = json.JSONDecoder(), 0, []
    while pos < len(out):
        while pos < len(out) and out[pos].isspace():
            pos += 1
        if pos >= len(out):
            break
        val, pos = dec.raw_decode(out, pos)
        vals.append(val)
    return vals


def gh_list(path):
    """Paginated list endpoint -> one flat list."""
    items = []
    for page in gh_api(path):
        items.extend(page if isinstance(page, list) else [page])
    return items


def search_threads(repo, login):
    found = {}
    for qual in ("commenter", "author"):
        q = urllib.parse.quote(f"repo:{repo} {qual}:{login}")
        for page in gh_api(f"search/issues?q={q}&per_page=100"):
            for it in page.get("items", []):
                found[it["number"]] = it
    return [(repo, n) for n in sorted(found)]


def excerpt(text, n):
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "[image]", text or "")
    text = re.sub(r"<img[^>]*>", "[image]", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def bot_summary(body):
    status = "replied"
    if "encountered an error" in body:
        status = "ERROR"
    elif "Claude finished" in body:
        status = "finished"
    m = re.search(r"task in ([0-9hms ]+)\*\*", body)
    dur = m.group(1).strip() if m else ""
    run = re.search(r"https://github\.com/[\w.-]+/[\w.-]+/actions/runs/\d+", body)
    branch = re.search(r"tree/(claude/[\w./-]+?)\)", body)
    head = re.search(r"^#{2,4} (.+)$", body, re.M)
    credits = "out of usage credits" if "Out of usage credits" in body else ""
    parts = [status, dur, credits, head.group(1) if head else ""]
    return " | ".join(p for p in parts if p), (run.group(0) if run else ""), (branch.group(1) if branch else "")


def thread_events(repo, num, login, bot, tag_re, want_bot, want_commits):
    issue = gh_api(f"repos/{repo}/issues/{num}")[0]
    is_pr = "pull_request" in issue
    ref = f"{repo}#{num}"
    posts = [{
        "time": issue["created_at"], "who": issue["user"]["login"], "kind": "opened PR" if is_pr else "opened issue",
        "url": issue["html_url"], "text": f"{issue['title']} :: {issue.get('body') or ''}",
    }]
    for c in gh_list(f"repos/{repo}/issues/{num}/comments?per_page=100"):
        posts.append({"time": c["created_at"], "who": c["user"]["login"], "kind": "comment",
                      "url": c["html_url"], "text": c.get("body") or ""})
    if is_pr:
        for c in gh_list(f"repos/{repo}/pulls/{num}/comments?per_page=100"):
            posts.append({"time": c["created_at"], "who": c["user"]["login"], "kind": "review comment",
                          "url": c["html_url"], "text": c.get("body") or ""})
        for r in gh_list(f"repos/{repo}/pulls/{num}/reviews?per_page=100"):
            if r.get("body"):
                posts.append({"time": r.get("submitted_at") or "", "who": r["user"]["login"], "kind": "review",
                              "url": r["html_url"], "text": r["body"]})
    posts.sort(key=lambda p: p["time"])
    events = []
    for i, p in enumerate(posts):
        if p["who"] != login:
            continue
        tags = sorted(set(tag_re.findall(p["text"])))
        ev = dict(p, thread=ref, tags=" ".join(tags), run="", branch="")
        events.append(ev)
        if want_bot and tags:
            reply = next((q for q in posts[i + 1:] if q["who"] == bot), None)
            if reply:
                summ, run, branch = bot_summary(reply["text"])
                events.append({"time": reply["time"], "who": bot, "kind": "agent reply", "url": reply["url"],
                               "text": summ, "thread": ref, "tags": "", "run": run, "branch": branch})
    if want_commits and is_pr:
        for c in gh_list(f"repos/{repo}/pulls/{num}/commits?per_page=100"):
            who = (c.get("author") or {}).get("login") or c["commit"]["author"]["name"]
            events.append({"time": c["commit"]["author"]["date"], "who": who, "kind": "commit",
                           "url": c["html_url"], "text": c["commit"]["message"].splitlines()[0],
                           "thread": ref, "tags": "", "run": "", "branch": ""})
    return events


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--login", required=True, help="GitHub login of the person")
    ap.add_argument("--thread", action="append", default=[], help="OWNER/REPO#N (issue or PR); repeatable")
    ap.add_argument("--search-repo", action="append", default=[], help="OWNER/REPO to search for threads the person opened or commented on")
    ap.add_argument("--bot", default="claude[bot]", help="login of the agent's GitHub app (default: claude[bot])")
    ap.add_argument("--agent-tag", default=AGENT_TAG_DEFAULT, help="regex for an agent mention")
    ap.add_argument("--bot-replies", action="store_true", help="add the agent's reply to each mention")
    ap.add_argument("--commits", action="store_true", help="add the commits on each PR")
    ap.add_argument("--since", default="", help="ISO date; drop earlier events")
    ap.add_argument("--until", default="", help="ISO date; drop later events")
    ap.add_argument("--excerpt", type=int, default=220, help="characters of text per row")
    ap.add_argument("--format", choices=["md", "tsv", "json"], default="md")
    a = ap.parse_args()

    threads = []
    for t in a.thread:
        repo, _, n = t.partition("#")
        threads.append((repo, int(n)))
    for repo in a.search_repo:
        threads.extend(search_threads(repo, a.login))
    threads = sorted(set(threads))
    if not threads:
        sys.exit("No threads: give --thread or --search-repo")

    tag_re = re.compile(a.agent_tag)
    events = []
    for repo, n in threads:
        print(f"reading {repo}#{n}", file=sys.stderr)
        events.extend(thread_events(repo, n, a.login, a.bot, tag_re, a.bot_replies, a.commits))
    events = [e for e in events if (not a.since or e["time"] >= a.since) and (not a.until or e["time"] <= a.until)]
    events.sort(key=lambda e: e["time"])

    if a.format == "json":
        json.dump(events, sys.stdout, indent=1)
        return
    cols = ["time", "who", "kind", "thread", "tags", "text", "url", "run", "branch"]
    if a.format == "tsv":
        print("\t".join(cols))
        for e in events:
            print("\t".join(excerpt(str(e[c]), a.excerpt if c == "text" else 400) for c in cols))
        return
    print("| " + " | ".join(cols) + " |")
    print("|" + "---|" * len(cols))
    for e in events:
        row = [excerpt(str(e[c]), a.excerpt if c == "text" else 400).replace("|", "\\|") for c in cols]
        print("| " + " | ".join(row) + " |")


if __name__ == "__main__":
    main()
