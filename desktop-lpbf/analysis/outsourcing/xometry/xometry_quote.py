"""Xometry instant quotes from Chrome: sign in, upload STEP files and drawings as one quote,
configure each part, read the prices, sign out.

Status 2026-12-11 (issue 367, second try): works end to end from the BYU network. The run used
headed Chrome on Xvfb, sent through a lab Pi's SOCKS tunnel (the Onshape rig in CLAUDE.md), and
Playwright over CDP. There was no Vercel checkpoint, no captcha on Auth0's login pages and no
code prompt. From a GitHub-hosted runner's own network, sign-in is blocked (first try: Turnstile
gave headless Chrome no token, and Vercel's checkpoint turned away headed Chrome). Each step here
was run on 2026-12-11 as a separate small script. This file gathers those steps, with the same
selectors, but has not been run end to end in this form. See README.md and
desktop-lpbf/fast-track/fab/out/xometry-test.md.

Quotes only (CLAUDE.md, "Xometry instant quotes"): never check out, order, pay, add a payment
method, billing contact, tax exemption or shipping account, apply a promo code, or change account
settings. Upload only geometry already public in this repo. If Xometry asks for an e-mailed code,
stop and say so in the thread; never ask anyone to post a code. Don't click a bot check, and
don't retry sign-in in a loop.

The login is read from XOMETRY_EMAIL and XOMETRY_PASSWORD inside this script. It is never
printed, passed on a command line or screenshotted. Page text saved by `text` has both values
scrubbed.

    # attach to the rig's Chrome (DevTools on 127.0.0.1:9222), one short step per call
    X="python xometry_quote.py --cdp http://127.0.0.1:9222"
    $X signin
    $X upload --export-control-no MK-22b.step MK-19.step MK-20c.step MK-22b.pdf MK-19.pdf MK-20c.pdf
    $X configure MK-22b.step --tight "±.001″" --tight-n 1 --threads 1 --notes "..."
    $X configure MK-19.step --tight "±.0005″" --tight-n 2 --rough 16uin --threads 0 --qty 3
    $X prices --out /tmp/xometry-out/prices.txt
    $X signout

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
# Any of these in a login.xometry.com path means Auth0 wants a code or a human check: stop.
CODE_URL = re.compile(r"mfa|otp|email-verification|verify|challenge|captcha", re.I)
CODE_INPUTS = "input[name='code'], input[name='otp'], input[autocomplete='one-time-code']"

# Part configuration page (www.xometry.com/quoting/quote/<Q>/<part id>/), seen 2026-12-11.
TOL = "option-select-tolerances-radio-metal"  # ±.005″ / ±.010″ / "requires tolerances tighter ..."
TIGHT = "under-tolerances-radio-metal-tolerances-true-metal-nest-0-nested-select-tolerance-select-metals"
TIGHT_N = "under-tolerances-radio-metal-tolerances-true-metal-nest-0-nest-q-tolerances-quantity-metal"
ROUGH = "option-select-surface-roughness-select"  # 125 / 63 / 32 / 16 uin Ra
FINISH = "finish-select-finish-multiselect"
THREADS_SW = "binary-sw-threads-and-tapped-holes-checkbox"  # a role=switch button; its label doesn't toggle it
THREADS_N = "binary-nest-threads-and-tapped-holes-checkbox-nest-0-nest-q-threads-and-tapped-holes-quantity"
NOTES = "textarea#ta-notes-textarea"


class Stop(RuntimeError):
    """Needs a person (a code, a bot check, an error, a declaration). Report it; do not retry."""


def scrub(text: str) -> str:
    """Replace the login values (and the e-mail's local part, and any e-mail address)."""
    for key in ("XOMETRY_EMAIL", "XOMETRY_PASSWORD"):
        val = os.environ.get(key) or ""
        if val:
            text = text.replace(val, f"<{key}>")
    local = (os.environ.get("XOMETRY_EMAIL") or "").split("@")[0]
    if len(local) >= 4:
        text = re.sub(re.escape(local), "<email-local-part>", text, flags=re.I)
    return re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<email>", text)


def path_of(url: str) -> str:
    """URL without its query string (Auth0 state tokens stay out of logs)."""
    return url.split("?")[0].split("#")[0]


def lines(text: str) -> list[str]:
    return [x.strip() for x in text.split("\n") if x.strip() and x.strip() != "‌"]


def body(page: Page) -> str:
    return page.evaluate("() => document.body ? document.body.innerText : ''")


# ---------------------------------------------------------------- sign in / out

def check_for_code(page: Page) -> None:
    p = path_of(page.url).replace("login.xometry.com", "")
    p = p.replace("/u/login/identifier", "").replace("/u/login/password", "")
    if CODE_URL.search(p) or page.locator(CODE_INPUTS).count():
        raise Stop(f"sign-in asks for a code or a check at {path_of(page.url)}: stop and tell the thread "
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


def captcha_gate(page: Page, step: str, timeout_s: int = 60) -> None:
    """If Auth0 put a captcha on this step, wait for it to clear by itself; never touch it.

    From the BYU network on 2026-12-11 there was none. From a GitHub runner, Turnstile was there
    and never gave a token."""
    box = page.locator("input[name=captcha]")
    if not box.count():
        print(f"{step}: no captcha")
        return
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if box.first.input_value():
            print(f"{step}: captcha cleared by itself")
            return
        page.wait_for_timeout(1000)
    raise Stop(f"bot check on {path_of(page.url)} gave no token in {timeout_s} s: stop; this route doesn't work")


def signed_in(page: Page) -> bool:
    return "My Account" in body(page)


def sign_in(page: Page, timeout_s: int = 60) -> None:
    email, password = os.environ.get("XOMETRY_EMAIL"), os.environ.get("XOMETRY_PASSWORD")
    if not email or not password:
        raise Stop("XOMETRY_EMAIL or XOMETRY_PASSWORD is not set")
    page.goto(HOME, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(6000)
    text = body(page)
    if "Security Checkpoint" in text or "Failed to verify your browser" in text:
        raise Stop("Vercel Security Checkpoint on www.xometry.com: stop; this route doesn't work")
    if signed_in(page):
        print("already signed in")
        return
    # Signed out, the quoting home has a "Log In" button (from the BYU network; PR 368's headless
    # runner saw none there and used the main site's "Log In / Register").
    page.locator("a, button", has_text=re.compile(r"^\s*Log ?In", re.I)).first.click()
    page.wait_for_url(re.compile(r"login\.xometry\.com/u/login"), timeout=30000)
    page.wait_for_selector("input#username", timeout=30000)
    captcha_gate(page, "e-mail step")
    page.locator("input#username").click()
    page.keyboard.type(email)
    page.get_by_role("button", name="Continue", exact=True).click()
    deadline = time.time() + 30
    while time.time() < deadline:
        page.wait_for_timeout(500)
        pw = page.locator("input#password")
        if pw.count() and pw.first.is_visible():
            break
        check_for_code(page)
        raise_visible_error(page, "e-mail step")
    else:
        raise Stop(f"no password field after the e-mail step ({path_of(page.url)})")
    captcha_gate(page, "password step")
    page.locator("input#password").click()
    page.keyboard.type(password)
    page.get_by_role("button", name="Continue", exact=True).click()
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        page.wait_for_timeout(1000)
        if "login.xometry.com" not in page.url:
            break
        check_for_code(page)
        raise_visible_error(page, "password step")
    else:
        raise Stop(f"still on the login site after {timeout_s} s ({path_of(page.url)})")
    page.wait_for_timeout(5000)
    print("signed in:", signed_in(page), "| at", path_of(page.url))


def sign_out(page: Page) -> None:
    page.get_by_text("My Account").first.click()
    page.wait_for_timeout(1500)
    page.locator("a, button, [role=menuitem]").filter(has_text=re.compile(r"(sign|log) ?out", re.I)).first.click()
    page.wait_for_timeout(6000)
    page.goto(HOME, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(6000)
    # Signed out, /quoting/home/ redirects to login.xometry.com.
    print("signed out:", not signed_in(page), "| quoting home now at", path_of(page.url))


# ---------------------------------------------------------------- upload

def upload(page: Page, files: list[str], export_control_no: bool) -> str:
    """Upload STEP files (and PDF drawings, which Xometry pairs with them by file name) as one quote."""
    paths = [str(Path(f).resolve()) for f in files]
    for p in paths:
        if not Path(p).is_file():
            raise SystemExit(f"missing file: {p}")
    if "/quoting/home" not in page.url:
        page.goto(HOME, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000)
    page.get_by_role("button", name="Get an Instant Quote").first.click()  # opens "Start a New Quote"
    page.wait_for_timeout(2000)
    page.locator("input[type=file]").first.set_input_files(paths)
    page.wait_for_timeout(5000)
    print(" | ".join(x for x in lines(page.get_by_role("dialog").first.inner_text()) if "ready" in x))
    page.get_by_role("button", name="Start Instant Quote").click()
    page.wait_for_timeout(5000)
    # Next: "Are any parts in this quote subject to export control regulations?" "No" (EAR99) is
    # selected by default. Answering it is a declaration, so only go on when the person running
    # this says so for these parts.
    dlg = page.get_by_role("dialog")
    if dlg.count() and "export control" in dlg.first.inner_text():
        if not export_control_no:
            raise Stop("Xometry asks whether the parts are export-controlled; rerun with "
                       "--export-control-no only if they are not (EAR99, no ITAR/EAR/CUI)")
        dlg.first.get_by_role("button", name="Continue", exact=True).click()
    page.wait_for_url(re.compile(r"/quoting/quote/Q[\d-]+"), timeout=120000)
    quote = re.search(r"/quoting/quote/(Q[\d-]+)", page.url).group(1)
    print("quote:", quote)
    deadline = time.time() + 180
    while time.time() < deadline and "Analyzing Geometry" in body(page):
        page.wait_for_timeout(3000)
    # Once seen on 2026-12-11: a "Something bad happened! Please try again." dialog after the
    # analysis. Cancel closed it and the prices were fine.
    d = page.get_by_role("dialog")
    if d.count() and "Something bad happened" in d.first.inner_text():
        d.first.get_by_role("button", name="Cancel").click()
    return quote


# ---------------------------------------------------------------- configure one part

def price_box(page: Page) -> str:
    t = page.evaluate("""() => { const el = [...document.querySelectorAll('div')].find(d => /Arrives by/.test(d.innerText||'')
        && (d.innerText||'').length < 400 && /\\$/.test(d.innerText||'')); return el ? el.innerText : ''; }""")
    return " | ".join(lines(t))[:120]


def pick(page: Page, trigger_id: str, option_text: str) -> str:
    trig = page.locator(f"div[id='{trigger_id}'][aria-haspopup=listbox]")
    trig.scroll_into_view_if_needed()
    trig.click()
    page.wait_for_timeout(1000)
    page.get_by_role("option").filter(has_text=option_text).first.click()
    page.wait_for_timeout(800)
    if page.get_by_role("option").count():
        page.keyboard.press("Escape")
    page.wait_for_timeout(3500)
    return trig.inner_text().strip()


def set_text(page: Page, selector: str, value) -> None:
    el = page.locator(selector).first
    el.scroll_into_view_if_needed()
    el.click()
    page.keyboard.press("Control+A")
    page.keyboard.type(str(value))
    page.keyboard.press("Tab")
    page.wait_for_timeout(3500)


def open_part(page: Page, part: str) -> None:
    btns = page.get_by_role("button", name="Edit Configuration")
    for i in range(btns.count()):
        card = btns.nth(i).evaluate("""el => { let c = el; for (let k = 0; k < 12 && c; k++) { c = c.parentElement;
            if (c && (c.innerText.match(/\\.step/gi) || []).length === 1) return c.innerText; } return ''; }""")
        if part.lower() in card.lower():
            btns.nth(i).click()
            page.get_by_role("button", name="Save Configuration").first.wait_for(timeout=30000)
            page.wait_for_timeout(3000)
            return
    raise SystemExit(f"no part card for {part}")


def configure(page: Page, part: str, a: argparse.Namespace) -> None:
    open_part(page, part)
    t = body(page)
    print(part, "| DFM:", " | ".join(lines(t[t.find("DFM Check"):t.find("Process\n")]))[:400])
    print("  start:", price_box(page))
    if a.finish:
        print("  finish:", pick(page, FINISH, a.finish))
    if a.tight:
        print("  tolerance:", pick(page, TOL, "requires tolerances tighter"))
        print("  tightest:", pick(page, TIGHT, a.tight))
        set_text(page, f"input[id='{TIGHT_N}']", a.tight_n)
    if a.rough:
        print("  roughness:", pick(page, ROUGH, a.rough))
    if a.threads is not None:
        sw = page.locator(f"[id='{THREADS_SW}']").first
        on = sw.get_attribute("aria-checked") == "true"
        if (a.threads > 0) != on:
            sw.scroll_into_view_if_needed()
            sw.click()
            page.wait_for_timeout(3500)
        if a.threads > 0:
            set_text(page, f"input[id='{THREADS_N}']", a.threads)
        print("  threads:", a.threads)
    if a.notes:
        set_text(page, NOTES, a.notes)
    # Volume table for the lead time shown in the price box (before the quantity changes).
    page.get_by_text("Get Volume Discounts").first.click()
    page.wait_for_timeout(3000)
    vt = page.evaluate("""() => { const el = [...document.querySelectorAll('div')].find(d => /^Quantity\\s*\\n?\\s*Discount/.test((d.innerText||'').trim())
        && (d.innerText||'').length < 800); return el ? el.innerText : ''; }""")
    print("  volume:", " | ".join(lines(vt)))
    page.keyboard.press("Escape")
    page.wait_for_timeout(500)
    if a.qty:
        set_text(page, "input[aria-label='Quantity']", a.qty)
    print("  price:", price_box(page))
    page.get_by_role("button", name="Save Configuration").first.click()
    for _ in range(40):
        page.wait_for_timeout(1000)
        if page.get_by_role("button", name="Save Configuration").count() == 0:
            break
    page.wait_for_timeout(3000)
    print("  saved; at", path_of(page.url))


def prices(page: Page) -> str:
    """Each part's settings and its three lead-time prices, as the quote page shows them."""
    page.reload(wait_until="domcontentloaded")
    page.wait_for_timeout(10000)
    ls = lines(scrub(body(page)))
    i = next(k for k, x in enumerate(ls) if re.match(r"Q\d\d-", x))
    j = next(k for k, x in enumerate(ls) if x.startswith("Drag and Drop"))
    return "\n".join(ls[i:j])


# ---------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cdp", help="attach to a running Chrome, e.g. http://127.0.0.1:9222")
    ap.add_argument("--headed", action="store_true", help="launch headed (needs a display)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("signin")
    sub.add_parser("signout")
    up = sub.add_parser("upload")
    up.add_argument("files", nargs="+", help="STEP files, plus PDF drawings with the same base names")
    up.add_argument("--export-control-no", action="store_true",
                    help="answer Xometry's export-control question with its default, No (EAR99)")
    cf = sub.add_parser("configure")
    cf.add_argument("part", help="the part's file name on the quote, e.g. MK-19.step")
    cf.add_argument("--finish", help="finish option text, e.g. 'Black Anodize'")
    cf.add_argument("--tight", help="tightest tolerance option text, e.g. '±.001″'")
    cf.add_argument("--tight-n", type=int, default=1, help="number of features at that tolerance")
    cf.add_argument("--rough", help="roughness option text, e.g. 16uin")
    cf.add_argument("--threads", type=int, help="threads and tapped holes (0 = none)")
    cf.add_argument("--notes")
    cf.add_argument("--qty", type=int)
    pr = sub.add_parser("prices")
    pr.add_argument("--out")
    tx = sub.add_parser("text")
    tx.add_argument("--out")
    args = ap.parse_args()

    with sync_playwright() as p:
        if args.cdp:
            browser = p.chromium.connect_over_cdp(args.cdp)
            ctx = browser.contexts[0]
        else:
            # A plain Chrome: no user-agent override or anti-detection flags.
            ctx = p.chromium.launch_persistent_context(
                PROFILE, channel="chrome", headless=not args.headed,
                viewport={"width": 1600, "height": 1000}, accept_downloads=True,
                downloads_path="/tmp/xometry-dl")
        page = ctx.pages[-1] if ctx.pages else ctx.new_page()
        try:
            if args.cmd == "signin":
                sign_in(page)
            elif args.cmd == "signout":
                sign_out(page)
            elif args.cmd == "upload":
                upload(page, args.files, args.export_control_no)
            elif args.cmd == "configure":
                configure(page, args.part, args)
            elif args.cmd in ("prices", "text"):
                t = prices(page) if args.cmd == "prices" else scrub(body(page))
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
