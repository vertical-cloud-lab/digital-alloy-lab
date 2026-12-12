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
import json
import os
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

HOME = "https://www.xometry.com/quoting/home/"
PROFILE = "/tmp/xometry-profile"
CHECK_SHOT = "/tmp/xometry-out/bot-check.png"  # the one screenshot taken if a check or code prompt appears
# Any of these in a login.xometry.com path means Auth0 wants a code or a human check: stop.
CODE_URL = re.compile(r"mfa|otp|email-verification|verify|challenge|captcha", re.I)
CODE_INPUTS = "input[name='code'], input[name='otp'], input[autocomplete='one-time-code']"

# Part configuration page (www.xometry.com/quoting/quote/<Q>/<part id>/), seen 2026-12-11.
TOL = "option-select-tolerances-radio-metal"  # ±.005″ / ±.010″ / "requires tolerances tighter ..."
TIGHT = "under-tolerances-radio-metal-tolerances-true-metal-nest-0-nested-select-tolerance-select-metals"
TIGHT_N = "under-tolerances-radio-metal-tolerances-true-metal-nest-0-nest-q-tolerances-quantity-metal"
ROUGH = "option-select-surface-roughness-select"  # 125 / 63 / 32 / 16 uin Ra
ROUGH_ROW = "row-surface-roughness-select"  # its "Entire Part?" switch; off, a "Locations" box appears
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

def check_for_code(page: Page, shot: str | None = None) -> None:
    p = path_of(page.url).replace("login.xometry.com", "")
    p = p.replace("/u/login/identifier", "").replace("/u/login/password", "")
    if CODE_URL.search(p) or page.locator(CODE_INPUTS).count():
        stop_at_check(page, "sign-in asks for a code or a check (never ask anyone for an e-mailed code)", shot)


def raise_visible_error(page: Page, step: str) -> None:
    """Auth0 keeps hidden error templates (class "hide") in the page; only visible ones count."""
    errs = page.locator(".ulp-input-error-message, [role=alert], .ulp-alert")
    for i in range(errs.count()):
        e = errs.nth(i)
        if e.is_visible():
            txt = scrub(e.inner_text()).strip()
            if txt:
                raise Stop(f"{step} error: {txt[:200]}")


def safe_screenshot(page: Page, path: str) -> None:
    """One screenshot with the login masked: every input is cleared, and any text node holding the e-mail (or its
    local part) is replaced, before the capture. The values go to the page only as evaluate() arguments."""
    email = os.environ.get("XOMETRY_EMAIL") or ""
    local = email.split("@")[0] if len(email.split("@")[0]) >= 4 else ""
    try:
        page.evaluate("""([e, l]) => {
            document.querySelectorAll('input, textarea').forEach(i => { try { i.value = ''; } catch (x) {} });
            const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            const re = /[\\w.+-]+@[\\w-]+\\.[\\w.]+/g;
            let n; while ((n = w.nextNode())) { let t = n.nodeValue;
                if (e) t = t.split(e).join('<email>'); if (l) t = t.split(l).join('<email>');
                n.nodeValue = t.replace(re, '<email>'); } }""", [email, local])
    except Exception as x:  # a page mid-navigation: no screenshot rather than an unmasked one
        print("screenshot skipped:", type(x).__name__)
        return
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=path)
    print("screenshot (login masked):", path)


def stop_at_check(page: Page, what: str, shot: str | None) -> None:
    """A bot check or a code prompt: one masked screenshot, then stop. Never click it, wait it out or retry."""
    if shot:
        safe_screenshot(page, shot)
    raise Stop(f"{what} at {path_of(page.url)}: stop; the sign-in needs Sterling (CLAUDE.md, Xometry section)")


def captcha_gate(page: Page, step: str, shot: str | None = None) -> None:
    """If Auth0 put a captcha (Turnstile or other) on this step, stop at once: one screenshot, no waiting, no click.

    From the BYU network on 2026-12-11 there was none. From a GitHub runner, Turnstile was there and never cleared."""
    if page.locator("input[name=captcha], iframe[src*='challenges.cloudflare.com'], .cf-turnstile, "
                    "iframe[src*='recaptcha'], iframe[src*='hcaptcha']").count():
        stop_at_check(page, f"bot check (captcha) on the {step}", shot)
    print(f"{step}: no captcha")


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
        stop_at_check(page, "Vercel Security Checkpoint on www.xometry.com", CHECK_SHOT)
    if signed_in(page):
        print("already signed in")
        return
    # Signed out, the quoting home has a "Log In" button (from the BYU network; PR 368's headless
    # runner saw none there and used the main site's "Log In / Register").
    # After a sign-out in the same browser, the quoting home redirects straight to the login page (issue 391).
    if "login.xometry.com/u/login" not in page.url:
        page.locator("a, button", has_text=re.compile(r"^\s*Log ?In", re.I)).first.click()
        page.wait_for_url(re.compile(r"login\.xometry\.com/u/login"), timeout=30000)
    page.wait_for_selector("input#username", timeout=30000)
    captcha_gate(page, "e-mail step", CHECK_SHOT)
    page.locator("input#username").click()
    page.keyboard.type(email)
    page.get_by_role("button", name="Continue", exact=True).click()
    deadline = time.time() + 30
    while time.time() < deadline:
        page.wait_for_timeout(500)
        pw = page.locator("input#password")
        if pw.count() and pw.first.is_visible():
            break
        check_for_code(page, CHECK_SHOT)
        raise_visible_error(page, "e-mail step")
    else:
        raise Stop(f"no password field after the e-mail step ({path_of(page.url)})")
    captcha_gate(page, "password step", CHECK_SHOT)
    page.locator("input#password").click()
    page.keyboard.type(password)
    page.get_by_role("button", name="Continue", exact=True).click()
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        page.wait_for_timeout(1000)
        if "login.xometry.com" not in page.url:
            break
        check_for_code(page, CHECK_SHOT)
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
    wait_analysis(page, sum(1 for f in files if not f.lower().endswith(".pdf")))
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
    if not trig.count():
        return f"NO CONTROL ({trigger_id})"
    trig.scroll_into_view_if_needed()
    trig.click()
    page.wait_for_timeout(1000)
    hit = page.get_by_role("option").filter(has_text=option_text)
    if not hit.count():
        opts = page.get_by_role("option")
        names = [opts.nth(i).inner_text().strip().split("\n")[0] for i in range(min(opts.count(), 30))]
        page.keyboard.press("Escape")
        page.wait_for_timeout(800)
        return f"NOT FOUND: {option_text} (options: {'; '.join(names)})"
    hit.first.click()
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


def open_part(page: Page, part: str, tries: int = 3) -> None:
    """Open a part's Edit Configuration page. After a save the quote page takes a few seconds to list its cards
    again, so wait for them, and reload once or twice before giving up."""
    for attempt in range(tries):
        btns = page.get_by_role("button", name="Edit Configuration")
        for _ in range(20):
            if btns.count():
                break
            page.wait_for_timeout(1000)
        page.wait_for_timeout(1500)
        for i in range(btns.count()):
            card = btns.nth(i).evaluate("""el => { let c = el; for (let k = 0; k < 12 && c; k++) { c = c.parentElement;
                if (c && (c.innerText.match(/\\.step/gi) || []).length === 1) return c.innerText; } return ''; }""")
            if part.lower() in card.lower() and btns.nth(i).is_visible():
                # A one-part quote shows two matching buttons, and only the second opens the panel: try each.
                btns.nth(i).click()
                try:
                    page.get_by_role("button", name="Save Configuration").first.wait_for(timeout=12000)
                except Exception:
                    continue
                page.wait_for_timeout(3000)
                return
        page.reload(wait_until="domcontentloaded")
        page.wait_for_timeout(10000)
    raise RuntimeError(f"no part card for {part}")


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



# ---------------------------------------------------------------- the quote page, part by part

STEP_LINE = re.compile(r"^[\w.+-]+\.(step|stp)$", re.I)
LEADS = ("Least Expensive", "Standard", "Fastest")


def wait_analysis(page: Page, n_parts: int, timeout_s: int = 480) -> None:
    """Wait until the quote lists every part and none is still "Analyzing Geometry" (2-4 min for 13 parts)."""
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        page.wait_for_timeout(10000)
        ls = lines(body(page))
        listed = sum(1 for x in ls if STEP_LINE.match(x))
        busy = sum(1 for x in ls if x.startswith("Analyzing Geometry"))
        if listed >= n_parts and busy == 0 and any(x.startswith("Arrives by") for x in ls):
            print(f"analysis done in {time.time() - t0:.0f} s ({listed} parts)")
            return
    print(f"analysis still running after {timeout_s} s")


def cards(page: Page) -> dict:
    """Parse the quote page: for each part, its drawing, mismatches, settings, quantity and lead-time options."""
    ls = lines(scrub(body(page)))
    qtys = page.evaluate("""() => { const out = {}; document.querySelectorAll('input[type=number]').forEach(i => {
        let c = i; for (let k = 0; k < 14 && c; k++) { c = c.parentElement;
          const m = (c && c.innerText || '').match(/[\\w.+-]+\\.(step|stp)/gi);
          if (m && m.length === 1) { out[m[0]] = i.value; break; } } }); return out; }""")
    out, cur, lead = {}, None, None
    for x in ls:
        if STEP_LINE.match(x):
            cur = dict(part=x, drawing=None, drawing_read=False, matches=[], mismatches=0, settings={}, options={},
                       qty=None)
            out[x] = cur
            lead = None
            last = None
            continue
        if cur is None:
            continue
        if x.startswith("Drag and Drop"):
            cur = None
            continue
        m = re.match(r"^-\s*(.+\.pdf)$", x, re.I)
        if m:  # shown only beside a mismatch
            cur["drawing"] = m.group(1)
        m = re.match(r"^(\d+) Mismatch", x)
        if m:
            cur["mismatches"] = int(m.group(1))
            cur["drawing_read"] = True
        if x == "Matches your drawing":  # a drawing is paired and read; it refers to the setting above it
            cur["drawing_read"] = True
            if last:
                cur["matches"].append(last)
        m = re.match(r"^(Process|Material|Finish|Threads and Tapped Holes|Inserts|Precision Tolerance|"
                     r"Precision Surface Roughness|Inspection|Preferred Subprocess|Measurement): (.*)$", x)
        if m and lead is None:
            cur["settings"][m.group(1)] = m.group(2)
            last = m.group(1)
        if x in LEADS:
            lead = x
            cur["options"][lead] = {}
            continue
        if lead:
            o = cur["options"][lead]
            if x.startswith("Arrives by"):
                o["arrives"] = x.replace("Arrives by", "").strip()
            elif re.match(r"^\$[\d,.]+ ea\.$", x):
                o["each"] = float(x[1:-4].replace(",", ""))
            elif re.match(r"^\$[\d,.]+$", x) and "total" not in o:
                o["total"] = float(x[1:].replace(",", ""))
            elif re.match(r"^\$[\d,.]+ \(Save", x):
                o["list"] = float(x[1:].split(" ")[0].replace(",", ""))
            elif not re.match(r"^\d+$", x):
                o.setdefault("other", []).append(x[:80])
    for k, v in out.items():
        v["qty"] = int(qtys.get(k) or 0) or None
    return out


def ensure_drawings(page: Page, pdfs: dict, timeout_s: int = 300) -> dict:
    """Xometry pairs each PDF with its STEP by name, but late: reload until every part shows its drawing, then attach
    any still missing through that part's "Upload Drawings" button. Returns {part: how its drawing got there}."""
    how = {}
    t0 = time.time()
    while True:
        page.reload(wait_until="domcontentloaded")
        page.wait_for_timeout(12000)
        cs = cards(page)
        missing = [k for k in pdfs if k in cs and not cs[k]["drawing_read"]]
        for k in pdfs:
            if k in cs and cs[k]["drawing_read"] and k not in how:
                how[k] = f"paired by name ({time.time() - t0:.0f} s after upload)"
        if not missing or time.time() - t0 > timeout_s:
            break
        page.wait_for_timeout(20000)
    for k in missing:
        btns = page.get_by_role("button", name="Upload Drawings")
        for i in range(btns.count()):
            card = btns.nth(i).evaluate("""el => { let c = el; for (let k = 0; k < 14 && c; k++) { c = c.parentElement;
                const m = (c && c.innerText || '').match(/[\\w.+-]+\\.(step|stp)/gi);
                if (m && m.length === 1) return m[0]; } return ''; }""")
            if card.lower() == k.lower() and btns.nth(i).is_visible():
                with page.expect_file_chooser(timeout=10000) as fc:
                    btns.nth(i).click()
                fc.value.set_files(pdfs[k])
                page.wait_for_timeout(5000)
                how[k] = "attached with Upload Drawings"
                break
        else:
            how[k] = "not attached (no visible Upload Drawings button)"
    print("drawings:", sum(1 for v in how.values() if not v.startswith("not")), "of", len(pdfs))
    return how


def set_material(page: Page, text: str) -> str:
    box = page.locator("input#material-combobox-material-select")
    box.scroll_into_view_if_needed()
    box.click()
    page.keyboard.press("Control+A")
    page.keyboard.type(text)
    page.wait_for_timeout(2000)
    opts = page.get_by_role("option")
    names = [opts.nth(i).inner_text().strip() for i in range(min(opts.count(), 30))]
    hit = next((i for i, n in enumerate(names) if text.lower() in n.lower()), None)
    if hit is None:
        page.keyboard.press("Escape")
        page.wait_for_timeout(1000)
        return "NOT FOUND (options: " + "; ".join(names[:12]) + ")"
    opts.nth(hit).click()
    page.wait_for_timeout(4000)
    return box.input_value()


def drawing_reads(page: Page) -> dict:
    """What Xometry read from the drawing, per setting: "matches" or "shows <value>"."""
    ls = lines(body(page))
    out, sect = {}, None
    names = ("Material", "Finish", "Threads and Tapped Holes", "Inserts", "Precision Tolerance",
             "Precision Surface Roughness", "Process")
    for x in ls:
        if x in names:
            sect = x
        elif sect and x == "Matches Drawing":
            out[sect] = "matches"
        elif sect and x.startswith("Drawing Shows:"):
            out[sect] = "shows " + x.split(":", 1)[1].strip()
    return out


def configure_part(page: Page, part: str, cfg: dict) -> dict:
    """Open one part, set what cfg asks (process, material, finish, tight/tight_n, rough, threads, notes, qty), save.
    Returns what the page showed: DFM, the drawing reads, the price box before and after."""
    t0 = time.time()
    rec = dict(part=part)
    open_part(page, part)
    t = body(page)
    rec["dfm"] = " | ".join(lines(t[t.find("DFM Check"):t.find("Process\n")]))[:600]
    rec["drawing_reads"] = drawing_reads(page)
    rec["start"] = price_box(page)
    done = []
    if cfg.get("process"):
        cur = page.locator("div[id='option-select-process']")
        cur = cur.first.inner_text().strip() if cur.count() else ""
        if cur.lower().startswith(cfg["process"].lower()):
            done.append(f"process: {cur} (already)")
        else:
            got = pick(page, "option-select-process", cfg["process"])
            # "Change process to CNC? The form is rebuilt for the new process." - confirm it
            ch = page.get_by_role("button", name="Change Process")
            for _ in range(10):
                if ch.count() and ch.first.is_visible():
                    ch.first.click()
                    page.wait_for_timeout(6000)
                    got = page.locator("div[id='option-select-process']").first.inner_text().strip()
                    break
                page.wait_for_timeout(500)
            done.append(f"process: {got} (was {cur})")
    if cfg.get("material"):
        done.append("material: " + set_material(page, cfg["material"]))
    if cfg.get("finish"):
        # The finish list is a multiselect: picking a finish Xometry already took from the drawing toggles it off.
        cur = page.locator(f"div[id='{FINISH}']")
        cur = cur.first.inner_text().strip() if cur.count() else ""
        if cfg["finish"].lower() in cur.lower():
            done.append(f"finish: {cur} (already)")
        else:
            done.append("finish: " + pick(page, FINISH, cfg["finish"]))
    if cfg.get("tight"):
        pick(page, TOL, "requires tolerances tighter")
        done.append("tightest: " + pick(page, TIGHT, cfg["tight"]))
        set_text(page, f"input[id='{TIGHT_N}']", cfg.get("tight_n") or 1)
        done.append(f"at {cfg.get('tight_n') or 1}")
    if cfg.get("rough"):
        done.append("roughness: " + pick(page, ROUGH, cfg["rough"]))
        if cfg.get("rough_n"):  # held at N locations, not the entire part
            # 32 and 63 uin come with an "Entire Part?" switch, on; off, a Locations box appears. 16 uin has no
            # switch (it is per location from the start).
            sw = page.locator(f"#{ROUGH_ROW} [role=switch]")
            if not cfg["rough"].startswith("16"):  # 32 and 63 uin: the switch renders a moment after the pick
                try:
                    sw.first.wait_for(state="visible", timeout=8000)
                except Exception:
                    pass
            if sw.count() and sw.first.get_attribute("aria-checked") == "true":
                sw.first.scroll_into_view_if_needed()
                sw.first.click()
                page.wait_for_timeout(3000)
            box = page.locator(f"#{ROUGH_ROW} input[id$='entire-part-quantity'], #{ROUGH_ROW} input[type=text], "
                               f"#{ROUGH_ROW} input[type=number]")
            try:
                box.first.wait_for(state="visible", timeout=5000)
            except Exception:
                pass
            if box.count():
                set_text(page, f"#{ROUGH_ROW} input[id='{box.first.get_attribute('id')}']", cfg["rough_n"])
                done.append(f"at {cfg['rough_n']} location(s)")
            else:
                done.append("locations: no box")
    if cfg.get("threads") is not None and not page.locator(f"[id='{THREADS_SW}']").count():
        done.append("threads: no control")
    elif cfg.get("threads") is not None:
        sw = page.locator(f"[id='{THREADS_SW}']").first
        on = sw.get_attribute("aria-checked") == "true"
        if (cfg["threads"] > 0) != on:
            sw.scroll_into_view_if_needed()
            sw.click()
            page.wait_for_timeout(3500)
        if cfg["threads"] > 0:
            set_text(page, f"input[id='{THREADS_N}']", cfg["threads"])
        done.append(f"threads: {cfg['threads']}")
    if cfg.get("notes") and page.locator(NOTES).count():
        set_text(page, NOTES, cfg["notes"])
        done.append("notes")
    if cfg.get("qty"):
        set_text(page, "input[aria-label='Quantity']", cfg["qty"])
        done.append(f"qty: {cfg['qty']}")
    rec["set"] = done
    rec["end"] = price_box(page)
    rec["drawing_reads_after"] = drawing_reads(page)
    page.get_by_role("button", name="Save Configuration").first.click()
    for _ in range(40):
        page.wait_for_timeout(1000)
        if page.get_by_role("button", name="Save Configuration").count() == 0:
            break
    page.wait_for_timeout(3000)
    rec["seconds"] = round(time.time() - t0)
    print(f"  {part}: {'; '.join(done)} | {rec['end'][:70]} | {rec['seconds']} s")
    return rec


def quote_data(page: Page, quote: str, timeout_s: int = 40) -> dict:
    """Xometry's own record of a quote, as its page fetches it: per part and per price tier, the price and the part's
    own lead time in days. The quote page shows one arrival date per tier for every part (the slowest part's), so this
    is where a part's own lead time is. Only these fields are kept; the record also holds account details."""
    got = {}

    def on_resp(r):
        try:
            if f"/quotes/{quote}" in r.url and "json" in (r.headers.get("content-type") or ""):
                d = r.json()
                if isinstance(d, dict) and isinstance(d.get("parts"), dict):
                    got["d"] = d
        except Exception:
            pass
    page.on("response", on_resp)
    page.goto(f"https://www.xometry.com/quoting/quote/{quote}/", wait_until="domcontentloaded", timeout=60000)
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        page.wait_for_timeout(1000)
        if "d" in got and time.time() - t0 > 8:
            break
    page.remove_listener("response", on_resp)
    d = got.get("d") or {}
    out = dict(quote=quote, read_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               lead_time_days=(d.get("lead_time") or {}).get("days"),
               transit_days=(d.get("shipping") or {}).get("transit_days"),
               delivery=[x.get("delivery") for x in (d.get("shipping") or {}).get("rates") or []], parts={})
    for p in (d.get("parts") or {}).values():
        out["parts"][p.get("part_name")] = dict(
            qty=p.get("quantity_ordered"), selected=p.get("selected_price_tier"),
            tiers={e.get("tier"): dict(lead_days=e.get("lead_time"), price=e.get("autoquoted_price"),
                                      selectable=e.get("customer_selectable"), made=e.get("production_location"),
                                      # minutes after midnight by which an order must be placed for this lead time
                                      # (840, 2 pm, on expedite where it is offered; 1439 elsewhere)
                                      order_cutoff_min=e.get("order_cutoff_time_since_midnight"))
                   for e in p.get("quotes") or []},
            display={t.get("display_name"): dict(key=t.get("key"), total=(t.get("price_data") or {}).get("extended_price"),
                                                 each=(t.get("price_data") or {}).get("unit_price"),
                                                 lead_days=(t.get("price_data") or {}).get("leadtime_days"),
                                                 made=(t.get("price_data") or {}).get("production_location"))
                     for t in p.get("price_tier_display") or []})
    return out


def reread_dfm(page: Page, res: dict, parts: list) -> None:
    """Re-read some parts' DFM block into a batch's results (read-only: each panel is left with Cancel, and an
    "Unsaved Changes" prompt with Discard). After a process change (tube cutting to CNC, CNC to sheet metal) the batch
    can read the old process's checks; that first read is kept as 'dfm_first_process'."""
    if res["quote"] not in page.url:
        page.goto(f"https://www.xometry.com/quoting/quote/{res['quote']}/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(12000)
    for part in parts:
        open_part(page, part)
        page.wait_for_timeout(2000)
        t = body(page)
        dfm = " | ".join(lines(t[t.find("DFM Check"):t.find("Process\n")]))[:600]
        proc = page.locator("div[id='option-select-process']")
        proc = proc.first.inner_text().strip() if proc.count() else ""
        r = res["parts"][part]
        r.setdefault("dfm_first_process", r.get("dfm", ""))
        r["dfm"] = scrub(dfm)
        print(part, proc, "::", dfm[:160])
        b = page.get_by_role("button", name="Cancel")
        if b.count():
            b.first.click()
            page.wait_for_timeout(2000)
        d = page.get_by_role("button", name="Discard", exact=True)
        if d.count() and d.first.is_visible():
            d.first.click()
            page.wait_for_timeout(2000)


def set_qty_inline(page: Page, part: str, qty: int) -> bool:
    """The quote page's own quantity box on a part's card (no need to open the part)."""
    ins = page.locator("input[type=number]")
    for i in range(ins.count()):
        name = ins.nth(i).evaluate("""el => { let c = el; for (let k = 0; k < 14 && c; k++) { c = c.parentElement;
            const m = (c && c.innerText || '').match(/[\\w.+-]+\\.(step|stp)/gi);
            if (m && m.length === 1) return m[0]; } return ''; }""")
        if name.lower() == part.lower() and ins.nth(i).is_visible():
            ins.nth(i).click()
            page.keyboard.press("Control+A")
            page.keyboard.type(str(qty))
            page.keyboard.press("Tab")
            page.wait_for_timeout(5000)
            return True
    return False


def manifest_cfg(r: dict, qty: int | None = None) -> dict:
    """A manifest record (fast_track_manifest.py) as configure_part() settings."""
    return dict(notes=r["notes"], threads=r["threads"], tight=r["tight"], tight_n=r["tight_n"],
                rough=f"{r['rough_uin']}uin" if r.get("rough_uin") else None, rough_n=r.get("rough_n"),
                finish={"black": "Black Anodize"}.get(r.get("finish") or "", None),
                material=r.get("set_material"), process=r.get("set_process"), qty=qty)


def batch(page: Page, manifest: list, name: str, files_dir: str, out: str, quote: str | None,
          export_control_no: bool) -> dict:
    """One quote for one batch of the manifest, end to end: upload STEP + drawing per part, pair the drawings,
    set each part's callouts, read all three lead times at quantity 1, set the FT-1 quantities, read them again."""
    t0 = time.time()
    parts = [r for r in manifest if r["batch"] == name]
    d = Path(files_dir)
    steps = [str(d / f"{r['pid']}.step") for r in parts]
    pdfs = {f"{r['pid']}.step": str(d / f"{r['pid']}.pdf") for r in parts}
    res = dict(batch=name, started_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), parts={})
    if quote:
        page.goto(f"https://www.xometry.com/quoting/quote/{quote}/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(8000)
    else:
        quote = upload(page, steps + list(pdfs.values()), export_control_no)
    res["quote"] = quote
    res["upload_s"] = round(time.time() - t0)
    res["drawings"] = ensure_drawings(page, pdfs)
    res["drawings_s"] = round(time.time() - t0)
    for r in parts:
        k = f"{r['pid']}.step"
        cfg = manifest_cfg(r)
        try:
            res["parts"][k] = configure_part(page, k, cfg)
        except Stop:
            raise
        except Exception as e:  # one part's trouble shouldn't end the quote: record it and go on
            res["parts"][k] = dict(part=k, error=f"{type(e).__name__}: {str(e)[:300]}")
            print(f"  {k}: ERROR {type(e).__name__}")
            page.goto(f"https://www.xometry.com/quoting/quote/{quote}/", wait_until="domcontentloaded")
            page.wait_for_timeout(8000)
    res["configured_s"] = round(time.time() - t0)
    page.reload(wait_until="domcontentloaded")
    page.wait_for_timeout(12000)
    res["qty1"] = cards(page)
    res["qty1_text"] = "\n".join(lines(scrub(body(page))))
    multi = [r for r in parts if r["qty"] > 1]
    for r in multi:
        k = f"{r['pid']}.step"
        if not set_qty_inline(page, k, r["qty"]):
            res["parts"].setdefault(k, {})["qty_via_config"] = configure_part(page, k, dict(qty=r["qty"]))
    if multi:
        page.reload(wait_until="domcontentloaded")
        page.wait_for_timeout(12000)
        res["qty_ft1"] = cards(page)
        res["qty_ft1_text"] = "\n".join(lines(scrub(body(page))))
    else:
        res["qty_ft1"] = res["qty1"]
    res["total_s"] = round(time.time() - t0)
    res["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(scrub(json.dumps(res, indent=1, ensure_ascii=False)))
    print(f"{name}: quote {quote}, {len(parts)} parts, {res['total_s']} s; wrote {out}")
    return res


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
    bt = sub.add_parser("batch", help="one quote for one batch of a manifest, end to end")
    bt.add_argument("manifest", help="manifest.json (fast_track_manifest.py)")
    bt.add_argument("name", help="the batch's name in the manifest")
    bt.add_argument("--dir", required=True, help="folder holding <pid>.step and <pid>.pdf for the batch")
    bt.add_argument("--out", required=True, help="results JSON")
    bt.add_argument("--quote", help="continue an existing quote instead of uploading")
    bt.add_argument("--export-control-no", action="store_true",
                    help="answer Xometry's export-control question with its default, No (EAR99)")
    fx = sub.add_parser("part", help="re-apply one manifest part's settings on an open quote")
    fx.add_argument("manifest")
    fx.add_argument("pid")
    fx.add_argument("--qty", type=int)
    fx.add_argument("--results", help="a batch's results JSON: the new record replaces the part's (the old one is "
                                      "kept under 'earlier')")
    qy = sub.add_parser("qty", help="set one part's quantity on its card (no panel)")
    qy.add_argument("part", help="file name on the quote, e.g. MK-05.step")
    qy.add_argument("n", type=int)
    ld = sub.add_parser("leads", help="read the quote's own record (each part's lead time per tier) into a batch's "
                                       "results JSON, under 'own'")
    ld.add_argument("results")
    dm = sub.add_parser("dfm", help="re-read some parts' DFM block into a batch's results JSON (read-only; do it "
                                     "after a process change, which the batch reads too early)")
    dm.add_argument("results")
    dm.add_argument("parts", nargs="+", help="file names on the quote, e.g. MK-10a.step")
    rd = sub.add_parser("read", help="re-read the open quote's cards into a batch's results JSON")
    rd.add_argument("results")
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
            elif args.cmd == "part":
                r = next(x for x in json.loads(Path(args.manifest).read_text()) if x["pid"] == args.pid)
                rec = configure_part(page, f"{r['pid']}.step", manifest_cfg(r, args.qty))
                print(json.dumps(rec, ensure_ascii=False))
                if args.results:
                    res = json.loads(Path(args.results).read_text())
                    old = res.setdefault("parts", {}).get(rec["part"])
                    if old:
                        rec["earlier"] = {k: v for k, v in old.items() if k != "earlier"}
                    res["parts"][rec["part"]] = rec
                    Path(args.results).write_text(scrub(json.dumps(res, indent=1, ensure_ascii=False)))
            elif args.cmd == "qty":
                print(args.part, "qty", args.n, "set" if set_qty_inline(page, args.part, args.n) else "NOT set")
            elif args.cmd == "leads":
                res = json.loads(Path(args.results).read_text())
                res["own"] = quote_data(page, res["quote"])
                Path(args.results).write_text(scrub(json.dumps(res, indent=1, ensure_ascii=False)))
                print("own lead times for", len(res["own"]["parts"]), "parts into", args.results)
            elif args.cmd == "dfm":
                res = json.loads(Path(args.results).read_text())
                reread_dfm(page, res, args.parts)
                Path(args.results).write_text(scrub(json.dumps(res, indent=1, ensure_ascii=False)))
            elif args.cmd == "read":
                res = json.loads(Path(args.results).read_text())
                page.reload(wait_until="domcontentloaded")
                page.wait_for_timeout(12000)
                cs = cards(page)
                for k, c in cs.items():  # parts now at quantity 1 refresh both reads; others only the FT-1 one
                    res.setdefault("qty_ft1", {})[k] = c
                    if (c.get("qty") or 1) == 1:
                        res.setdefault("qty1", {})[k] = c
                res["reread_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                Path(args.results).write_text(scrub(json.dumps(res, indent=1, ensure_ascii=False)))
                print("re-read", len(cs), "parts into", args.results)
            elif args.cmd == "batch":
                batch(page, json.loads(Path(args.manifest).read_text()), args.name, args.dir, args.out, args.quote,
                      args.export_control_no)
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
