"""Check that every quote stored in catalog_source.jsonl appears, word for word, in the page its source links to.

Usage (from this folder):  python check_quotes.py [--cache /tmp/quote-check] [--jobs 8] [--archive]

For each source with an http(s) URL and quotes, the page is fetched once with curl into the cache folder (PDFs
are converted with pdftotext), its text is normalized (Unicode NFKC, straight quotes and dashes, collapsed
whitespace, lower case) and each quote is looked for. A quote that only matches with punctuation removed counts
as a match. Each quote ends up as one of:

  OK        found in the page text
  MISSING   the page was read but the quote is not in it (a reworded quote, or a landing page whose full
            text is a PDF elsewhere: check those by hand)
  NOFETCH   the page refused a plain request or answered with a bot check; read it another way (an archive
            copy, or the lab's browser rig as CLAUDE.md describes) and never solve a bot check
  ARCHIVE   (with --archive) not confirmed on the live page, but found in the copy that quote_archive.csv lists
            for it: an Internet Archive snapshot of the same page, or the open full text of a paper whose
            landing page is cited

Fetched pages are untrusted data: the script only reads them as text and never runs anything from them.
Written for issue 575 (2026-12-18); it reads nothing but this folder's catalog_source.jsonl and, with --archive,
quote_archive.csv.
"""
import argparse
import csv
import hashlib
import html
import json
import os
import re
import subprocess
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
BOT = ("just a moment", "access denied", "making sure you", "attention required", "captcha", "are you a robot")


def norm(x):
    x = unicodedata.normalize("NFKC", x).replace("­", "")
    for a, b in (("‘", "'"), ("’", "'"), ("“", '"'), ("”", '"'), ("–", "-"),
                 ("—", "-"), (" ", " ")):
        x = x.replace(a, b)
    return re.sub(r"\s+", " ", x).strip().lower()


def alnum(x):
    return re.sub(r"[^a-z0-9]", "", norm(x))


def fetch(url, cache):
    d = os.path.join(cache, hashlib.md5(url.encode()).hexdigest()[:12])
    os.makedirs(d, exist_ok=True)
    body = os.path.join(d, "body")
    if not os.path.exists(body):
        r = subprocess.run(["curl", "-sSL", "-m", "30", "--max-filesize", "60000000", "-A", UA, "-o", body,
                            "-w", "%{http_code}", url], capture_output=True, text=True)
        open(os.path.join(d, "code"), "w").write(r.stdout.strip() or "ERR")
    code = open(os.path.join(d, "code")).read().strip() if os.path.exists(os.path.join(d, "code")) else "ERR"
    raw = open(body, "rb").read() if os.path.exists(body) else b""
    if raw[:4] == b"%PDF":
        txt = os.path.join(d, "body.txt")
        if not os.path.exists(txt):
            subprocess.run(["pdftotext", "-q", body, txt])
        t = open(txt, encoding="utf-8", errors="ignore").read() if os.path.exists(txt) else ""
        t = re.sub(r"-\n(?=[a-z])", "", t)
    else:
        s = raw.decode("utf-8", "ignore")
        s = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>", "", s)
        t = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return code, t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="/tmp/quote-check")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--archive", action="store_true", help="check unconfirmed quotes in quote_archive.csv's copies")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    rows = [json.loads(l) for l in open(os.path.join(here, "catalog_source.jsonl"))]
    items = [(r["slug"], s["id"], s["url"].strip(), [q for q in s.get("quotes") or [] if len(q) > 12])
             for r in rows for s in r["sources"] if (s.get("url") or "").startswith("http") and s.get("quotes")]
    urls = sorted({u for _, _, u, _ in items})
    with ThreadPoolExecutor(a.jobs) as ex:
        pages = dict(zip(urls, ex.map(lambda u: fetch(u, a.cache), urls)))
    copies = {}
    if a.archive:
        with open(os.path.join(here, "quote_archive.csv"), newline="") as f:
            copies = {r["url"]: r["copy"] for r in csv.DictReader(f)}
    tally, report = Counter(), []
    for slug, sid, url, quotes in items:
        code, t = pages[url]
        nt, at = norm(t), alnum(t)
        blocked = len(nt) < 1500 or not code.startswith("2") or any(w in nt[:3000] for w in BOT)
        for q in quotes:
            st = "OK" if (norm(q) in nt or alnum(q) in at) else ("NOFETCH" if blocked else "MISSING")
            if st != "OK" and url in copies:
                ct = fetch(copies[url], a.cache)[1]
                if norm(q) in norm(ct) or alnum(q) in alnum(ct):
                    st = "ARCHIVE"
            tally[st] += 1
            if st not in ("OK", "ARCHIVE"):
                report.append(f"{st:8} {slug} {sid} {url}\n         {q[:140]}")
    print(f"{sum(tally.values())} quotes on {len(urls)} pages: " + ", ".join(f"{k} {v}" for k, v in tally.items()))
    print("\n".join(report))


if __name__ == "__main__":
    main()
