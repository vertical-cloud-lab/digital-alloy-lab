"""Read one public web page through the lab Pi's SOCKS tunnel (the shared rig), one page at a time.

    python3 /tmp/dal-tools/pi_fetch.py URL --who heat-source [--wait 6] [--html] [--shot] [--plain]

- Browser mode (default): attaches to the rig's headed Chrome over CDP (127.0.0.1:9227), opens a new tab,
  loads URL, waits, saves the page text (and HTML with --html) under /tmp/dal-rig/pages/, closes the tab.
- --plain: a plain curl through the tunnel (for JSON endpoints such as a Shopify store's /products/<handle>.js).
- A lock makes every agent's reads go one at a time. Every read is logged to /tmp/dal-rig/fetch-log.csv.
- Bot checks (captcha, Cloudflare, Turnstile, slider, "unusual traffic", sign-in walls) are detected: the tool
  saves one screenshot, prints BOT-CHECK and exits 4. Do not retry that site in this session.
Never sign in, never fill a form, never click checkout. Public product and search pages only.
"""
import argparse, csv, fcntl, hashlib, os, re, subprocess, sys, time
from pathlib import Path

RIG = Path("/tmp/dal-rig")
PAGES = RIG / "pages"
LOCK = RIG / "fetch.lock"
LOG = RIG / "fetch-log.csv"
CDP = "http://127.0.0.1:9227"
SOCKS = "127.0.0.1:1087"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
BOT = re.compile(r"captcha|verify (that )?you are (a )?human|are you a robot|cf-challenge|just a moment\.\.\.|"
                 r"checking your browser|turnstile|unusual traffic|slide to verify|please slide|"
                 r"access denied|request blocked|pardon our interruption|punish|security check|"
                 r"verify you are human|bot detection|enable javascript and cookies", re.I)

def slug(url):
    s = re.sub(r"[^A-Za-z0-9]+", "-", url.split("://", 1)[-1])[:80].strip("-")
    return f"{s}-{hashlib.sha1(url.encode()).hexdigest()[:8]}"

def log(row):
    new = not LOG.exists()
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["utc", "who", "mode", "url", "result", "title", "chars", "file"])
        w.writerow(row)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--who", required=True, help="which study is reading (for the log)")
    ap.add_argument("--wait", type=float, default=6.0)
    ap.add_argument("--html", action="store_true")
    ap.add_argument("--shot", action="store_true")
    ap.add_argument("--plain", action="store_true")
    a = ap.parse_args()
    PAGES.mkdir(parents=True, exist_ok=True)
    base = PAGES / slug(a.url)
    utc = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    with open(LOCK, "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        if a.plain:
            r = subprocess.run(["curl", "-sL", "--max-time", "45", "--socks5-hostname", SOCKS, "-A", UA,
                                "-w", "\n__HTTP_STATUS__%{http_code}", a.url], capture_output=True, text=True)
            body, _, code = r.stdout.rpartition("\n__HTTP_STATUS__")
            out = base.with_suffix(".plain.txt")
            out.write_text(body)
            bot = bool(BOT.search(body[:20000])) and len(body) < 60000
            res = f"http {code}" + (" BOT-CHECK" if bot else "")
            log([utc, a.who, "plain", a.url, res, "", len(body), str(out)])
            print(f"{res}; {len(body)} chars -> {out}")
            time.sleep(1.5)
            sys.exit(4 if bot else (0 if code.startswith("2") else 5))
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            br = p.chromium.connect_over_cdp(CDP)
            ctx = br.contexts[0] if br.contexts else br.new_context()
            page = ctx.new_page()
            status = "?"
            try:
                resp = page.goto(a.url, timeout=45000, wait_until="domcontentloaded")
                status = resp.status if resp else "?"
                time.sleep(a.wait)
                title = page.title()
                text = page.evaluate("() => document.body ? document.body.innerText : ''")
                final = page.url
            except Exception as e:
                log([utc, a.who, "browser", a.url, f"error {type(e).__name__}", "", 0, ""])
                print(f"ERROR loading page: {type(e).__name__}: {str(e)[:200]}")
                page.close()
                sys.exit(5)
            txt = base.with_suffix(".txt")
            txt.write_text(f"URL: {a.url}\nFINAL: {final}\nTITLE: {title}\nHTTP: {status}\nREAD: {utc}\n\n{text}")
            if a.html:
                base.with_suffix(".html").write_text(page.content())
            bot = bool(BOT.search(title + "\n" + text[:3000])) and len(text) < 8000
            if bot or a.shot:
                page.screenshot(path=str(base.with_suffix(".png")))
            page.close()
            res = f"http {status}" + (" BOT-CHECK" if bot else "")
            log([utc, a.who, "browser", a.url, res, title[:80], len(text), str(txt)])
            print(f"{res}; title: {title[:100]!r}; {len(text)} chars -> {txt}")
            time.sleep(1.5)
            sys.exit(4 if bot else (5 if str(status)[:1] in "45" else 0))

if __name__ == "__main__":
    main()
