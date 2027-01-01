#!/usr/bin/env python3
"""Check every verbatim quote in a case-study Markdown file against its source.

Convention the checker relies on:
  - A verbatim quote is wrapped in curly double quotes: “like this”.
  - The same line (table row or list item) carries its source: the GitHub URL
    of the comment, issue body or PR body it came from, a permalink to a file
    (.../blob/<40-character commit SHA>/<path>), or a Markdown link to a local
    file, e.g. ([m09](sources/chat_export.json)). Local paths are resolved
    against --root (default: the page's folder); a #fragment is ignored. JSON
    files are searched in all their string values. The checker uses the first
    source after the quote, or else the last one before it.
  - [square brackets] inside a quote mark replaced text, for example a
    partner-staff name swapped for a role. They match any text between the
    pieces on either side.
  - An ellipsis (… or ...) inside a quote marks an omission; the pieces on
    either side must appear in the source in that order.

Quotes inside fenced code blocks are skipped. Markdown emphasis (**, __ and
*word*), backticks, blockquote markers, backslash escapes, link targets,
whitespace and straight/curly quote differences are ignored. Everything else
must match exactly, including case.

Needs: Python 3.9+; for GitHub sources, the GitHub CLI (`gh`) with read access.
Usage:  python check_quotes.py [--root DIR] page.md [more.md ...]
Exit status 1 if any quote is not found or has no source URL.
"""
import json
import os
import re
import subprocess
import sys

URL_RE = re.compile(
    r"https://github\.com/(?P<repo>[\w.-]+/[\w.-]+)/(?:issues|pull)/(?P<num>\d+)"
    r"(?:#(?:issuecomment-(?P<cid>\d+)|pullrequestreview-(?P<rid>\d+)|discussion_r(?P<did>\d+)|issue-\d+))?"
    r"(?![\w/#-])"
)
BLOB_RE = re.compile(r"https://github\.com/(?P<repo>[\w.-]+/[\w.-]+)/blob/(?P<sha>[0-9a-f]{40})/(?P<path>[^\s)#|]+)")
LOCAL_RE = re.compile(r"\]\((?!https?://|mailto:|#)(?P<path>[^)\s#]+)(?:#[^)\s]*)?\)")
QUOTE_RE = re.compile(r"“(.+?)”")
_cache = {}
ROOT = None


def json_strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from json_strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from json_strings(v)


def read_local(path, page):
    full = os.path.normpath(os.path.join(ROOT or os.path.dirname(os.path.abspath(page)), path))
    if full not in _cache:
        text = open(full, encoding="utf-8").read()
        if full.endswith(".json"):
            try:
                text = "\n".join(json_strings(json.loads(text)))
            except ValueError:
                pass
        _cache[full] = text
    return _cache[full]


def fetch(m, page):
    if "path" in m.re.groupindex and "repo" not in m.re.groupindex:
        return read_local(m.group("path"), page)
    if "sha" in m.re.groupindex:
        key = f"repos/{m.group('repo')}/contents/{m.group('path')}?ref={m.group('sha')}"
        if key not in _cache:
            _cache[key] = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw", key],
                                         check=True, capture_output=True, text=True).stdout
        return _cache[key]
    repo, num = m.group("repo"), m.group("num")
    if m.group("cid"):
        path = f"repos/{repo}/issues/comments/{m.group('cid')}"
    elif m.group("rid"):
        path = f"repos/{repo}/pulls/{num}/reviews/{m.group('rid')}"
    elif m.group("did"):
        path = f"repos/{repo}/pulls/comments/{m.group('did')}"
    else:
        path = f"repos/{repo}/issues/{num}"
    if path not in _cache:
        out = subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout
        _cache[path] = json.loads(out).get("body") or ""
    return _cache[path]


def norm(s, source=False):
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\r", "")
    if source:
        s = re.sub(r"(?m)^\s*>\s?", "", s)                       # blockquote markers
        s = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", s)               # images
        s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)           # links -> link text
    s = s.replace("**", "").replace("__", "").replace("`", "")
    s = re.sub(r"(?<![\w*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])", r"\1", s)  # *emphasis*
    s = re.sub(r"\\(?=[^\w\s])", "", s)                          # markdown escapes
    s = re.sub(r"\s+", " ", s).strip()
    return s


def pieces(quote):
    """Split a quote into literal pieces at [replacements] and ellipses."""
    parts = re.split(r"\[[^\]]*\]|…|\.\.\.", quote)
    return [norm(p) for p in parts if norm(p).strip(" .,;:")]


def check_file(path):
    bad, fence = 0, ""
    for ln, line in enumerate(open(path, encoding="utf-8"), 1):
        m = re.match(r"\s*(`{3,}|~{3,})", line)
        if m and not fence:
            fence = m.group(1)
            continue
        if fence:
            if m and m.group(1) == fence and not line.strip()[len(fence):]:
                fence = ""
            continue  # examples inside code fences are not checked
        quotes = list(QUOTE_RE.finditer(line))
        if not quotes:
            continue
        urls = list(URL_RE.finditer(line)) + list(BLOB_RE.finditer(line))
        urls += [u for u in LOCAL_RE.finditer(line)
                 if os.path.exists(os.path.join(ROOT or os.path.dirname(os.path.abspath(path)), u.group("path")))]
        urls.sort(key=lambda u: u.start())
        for q in quotes:
            after = [u for u in urls if u.start() > q.end()]
            before = [u for u in urls if u.end() < q.start()]
            src = after[0] if after else (before[-1] if before else None)
            label = q.group(1)[:70]
            if not src:
                print(f"NO-SOURCE {path}:{ln}: “{label}”")
                bad += 1
                continue
            body = norm(fetch(src, path), source=True)
            pos, ok = 0, True
            for p in pieces(q.group(1)):
                i = body.find(p, pos)
                if i < 0:
                    ok, missing = False, p
                    break
                pos = i + len(p)
            if ok:
                print(f"ok        {path}:{ln}: “{label}”")
            else:
                bad += 1
                print(f"MISSING   {path}:{ln}: “{label}”\n          not found: {missing[:120]!r}\n          in {src.group(0)}")
    return bad


def main():
    global ROOT
    args = sys.argv[1:]
    if args[:1] == ["--root"] and len(args) > 1:
        ROOT, args = os.path.abspath(args[1]), args[2:]
    if not args:
        sys.exit(__doc__)
    bad = sum(check_file(p) for p in args)
    print(f"\n{bad} problem(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
