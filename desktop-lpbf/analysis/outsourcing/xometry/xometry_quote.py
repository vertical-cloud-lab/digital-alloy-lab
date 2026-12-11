"""Xometry instant quotes from Chrome: sign in, upload STEP files, save the page text.

Status 2026-12-11 (issue 367): from a GitHub-hosted runner, sign-in is blocked by bot checks.
Headless Chrome gets no Cloudflare Turnstile token on login.xometry.com, and headed Chrome under
Xvfb gets Vercel's "Failed to verify your browser" on www.xometry.com. Run it where a normal
browser passes, e.g. `--headed` on a person's own computer. `upload` is untested past the file
input. See README.md here and desktop-lpbf/fast-track/fab/out/xometry-test.md.

Quotes only (CLAUDE.md, "Xometry instant quotes"): never check out, order, pay, add a payment
method, billing contact, tax exemption or shipping account, apply a promo code, or change account
settings. Upload only geometry already public in this repo. If Xometry asks for an e-mailed code,
stop and say so in the thread; never ask anyone to post a code.

The login is read from XOMETRY_EMAIL and XOMETRY_PASSWORD inside this script and is never printed,
passed on a command line or screenshotted. Page text saved by `text` has both values scrubbed.

Two ways to run it:

    # 1. attach to a Chrome you started yourself (one browser, many short steps)
    google-chrome --remote-debugging-address=127.0.0.1 --remote-debugging-port=9222 \
        --user-data-dir=/tmp/xometry-profile --window-size=1600,1000 about:blank &
    python xometry_quote.py --cdp http://127.0.0.1:9222 signin
    python xometry_quote.py --cdp http://127.0.0.1:9222 upload a.step b.step c.step
    python xometry_quote.py --cdp http://127.0.0.1:9222 text --out /tmp/xometry-out/quote.txt

    # 2. let the script launch its own Chrome (headless, or --headed; profile under /tmp, delete it after)
    python xometry_quote.py --headed signin

Needs `pip install playwright` and Google Chrome (or `playwright install chromium`).
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

HOME = "https://www.xometry.com/quoting/home/"
PROFILE = "/tmp/xometry-profile"
# Any of these in the URL or the page means Xometry (Auth0) wants a code or a human check: stop.
CODE_URL = re.compile(r"mfa|otp|email-verification|verify|challenge|captcha", re.I)
CODE_INPUTS = "input[name='code'], input[name='otp'], input[autocomplete='one-time-code']"


class Stop(RuntimeError):
    """Sign-in needs a person (a code, a captcha, an error). Report it; do not retry."""


def scrub(text: str) -> str:
    """Replace the login values (and the e-mail's local part) wherever they appear."""
    for key in ("XOMETRY_EMAIL", "XOMETRY_PASSWORD"):
        val = os.environ.get(key) or ""
        if val:
            text = text.replace(val, f"<{key}>")
    email = os.environ.get("XOMETRY_EMAIL") or ""
    local = email.split("@")[0]
    if len(local) >= 4:
        text = re.sub(re.escape(local), "<email-local-part>", text, flags=re.I)
    return text


def path_of(url: str) -> str:
    """URL without its query string (Auth0 state tokens stay out of logs)."""
    return url.split("?")[0].split("#")[0]


def check_for_code(page: Page) -> None:
    url = path_of(page.url)
    if CODE_URL.search(url.replace("login.xometry.com", "")) or page.locator(CODE_INPUTS).count():
        raise Stop(f"sign-in asks for a code or a check at {url}: stop and tell the thread "
                   "(never ask for an e-mailed code)")


def raise_visible_error(page: Page, step: str) -> None:
    """Auth0 keeps hidden error templates (class "hide") in the page; only visible ones count."""
    errs = page.locator(".ulp-input-error-message, [role=alert], .ulp-alert")
    for i in range(errs.count()):
        e = errs.nth(i)
        if e.is_visible():
            txt = scrub(e.inner_text()).strip()
            if txt:
                raise Stop(f"{step} error: {txt[:200]}")


def wait_for_captcha(page: Page, timeout_s: int = 60) -> None:
    """If the form has a captcha, wait for its token; stop if it never comes."""
    box = page.locator("input[name=captcha]")
    if not box.count():
        return
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if box.first.input_value():
            print("captcha token present")
            return
        page.wait_for_timeout(1000)
    raise Stop(f"the Cloudflare Turnstile check on {path_of(page.url)} gave no token in {timeout_s} s "
               "(it does not pass in this browser): stop, a person has to sign in or the route has to change")


def login_button(page: Page):
    # Text match, not get_by_role(name=regex): a "/" in the regex breaks Playwright's selector.
    return page.locator("button", has_text=re.compile(r"Log ?In", re.I))


def signed_in(page: Page) -> bool:
    """True when the main site's header shows no 'Log In / Register' button.

    The quoting home has no header, so this checks www.xometry.com."""
    page.goto("https://www.xometry.com/", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(5000)
    body = page.evaluate("() => document.body ? document.body.innerText : ''")
    if "Security Checkpoint" in body or "Failed to verify your browser" in body:
        # Vercel's bot check in front of www.xometry.com (seen 2026-12-11 on headed Chrome under
        # Xvfb from a GitHub-hosted runner: "Failed to verify your browser, Code 11").
        raise Stop("www.xometry.com shows the Vercel Security Checkpoint: "
                   + " / ".join(x for x in body.split("\n")[:3] if x.strip()))
    return login_button(page).count() == 0


def sign_in(page: Page, timeout_s: int = 60) -> None:
    email, password = os.environ.get("XOMETRY_EMAIL"), os.environ.get("XOMETRY_PASSWORD")
    if not email or not password:
        raise Stop("XOMETRY_EMAIL or XOMETRY_PASSWORD is not set")
    if signed_in(page):
        print("already signed in")
        return
    login_button(page).first.click()
    page.wait_for_url(re.compile(r"login\.xometry\.com/u/login"), timeout=30000)
    # 1. e-mail. Auth0 runs a Cloudflare Turnstile check here (provider auth0_v2): wait for its
    #    token in the hidden "captcha" input before Continue. It passes on its own in a normal
    #    (headed) browser; if it doesn't, stop: don't click challenges or retry in a loop.
    page.wait_for_selector("input#username", timeout=30000)
    page.fill("input#username", email)
    wait_for_captcha(page)
    page.click("button._button-login-id")
    # 2. password (or a code prompt, or an error)
    deadline = time.time() + 30
    while time.time() < deadline:
        if page.locator("input#password").count() and page.locator("input#password").first.is_visible():
            break
        check_for_code(page)
        raise_visible_error(page, "e-mail step")
        page.wait_for_timeout(500)
    else:
        raise Stop(f"no password field after the e-mail step ({path_of(page.url)})")
    wait_for_captcha(page)
    page.fill("input#password", password)
    page.click("button[type=submit][name=action]:not([data-provider])")
    # 3. back on www.xometry.com
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        page.wait_for_timeout(1000)
        if "login.xometry.com" not in page.url:
            break
        check_for_code(page)
        raise_visible_error(page, "password step")
    else:
        raise Stop(f"still on the login site after {timeout_s} s ({path_of(page.url)})")
    print("signed in; now at", path_of(page.url))


def upload(page: Page, files: list[str]) -> None:
    """Upload STEP files on the quoting home; Xometry opens one quote with them all."""
    paths = [str(Path(f).resolve()) for f in files]
    for p in paths:
        if not Path(p).is_file():
            raise SystemExit(f"missing file: {p}")
    if "/quoting/home" not in page.url:
        page.goto(HOME, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(4000)
    page.locator("input[type=file]").first.set_input_files(paths)
    # UNTESTED (2026-12-11): sign-in never got this far, so the quote page's URL is a guess.
    # Check it, and the part-configuration controls (process, material, finish, tolerance,
    # quantity), with `text` on the first run that gets here.
    page.wait_for_url(re.compile(r"/quoting/quote"), timeout=180000)
    print("quote page:", path_of(page.url))


def page_text(page: Page) -> str:
    return scrub(page.evaluate("() => document.body.innerText"))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cdp", help="attach to a running Chrome, e.g. http://127.0.0.1:9222")
    ap.add_argument("--headed", action="store_true", help="launch headed (needs a display)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("signin")
    up = sub.add_parser("upload")
    up.add_argument("files", nargs="+")
    tx = sub.add_parser("text")
    tx.add_argument("--out")
    args = ap.parse_args()

    with sync_playwright() as p:
        if args.cdp:
            browser = p.chromium.connect_over_cdp(args.cdp)
            ctx = browser.contexts[0]
        else:
            # A plain Chrome: no user-agent override or anti-detection flags (see README).
            ctx = p.chromium.launch_persistent_context(
                PROFILE, channel="chrome", headless=not args.headed,
                viewport={"width": 1600, "height": 1000}, accept_downloads=True,
                downloads_path="/tmp/xometry-dl")
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            if args.cmd == "signin":
                sign_in(page)
            elif args.cmd == "upload":
                sign_in(page)
                upload(page, args.files)
            elif args.cmd == "text":
                t = page_text(page)
                if args.out:
                    Path(args.out).write_text(t)
                    print("wrote", args.out, len(t), "chars")
                else:
                    print(t)
        except Stop as e:
            print("STOP:", e)
            sys.exit(2)


if __name__ == "__main__":
    main()
