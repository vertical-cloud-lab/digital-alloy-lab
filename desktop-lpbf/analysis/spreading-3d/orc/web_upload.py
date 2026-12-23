"""Upload files to the lab's upload-only ORC data folders (CLAUDE.md, "ORC provenance and archiving") from the runner.

    python web_upload.py box FILE ...        Box file request page (BOX_ORC_UPLOAD_LINK)
    python web_upload.py onedrive FILE ...   OneDrive "Request files" page (ONEDRIVE_ORC_UPLOAD_LINK)

One page load per file, in headless Chrome (Playwright). The link is read from the environment and is never printed,
logged or saved; logs print only the page's host. On Box, the upload needs the "I agree to Box's Terms of Service"
box ticked, which Sterling authorized for these uploads to his "VCL ORC data" folder (2026-12-12, recorded in
autonomous-cnt-growth's CLAUDE.md); nothing else is agreed to. A captcha, a sign-in page or an "unusual traffic"
page stops the run. Screenshots of each step go to --shots (default /tmp/web_upload), outside the repo.
"""
import argparse
import os
import re
import sys
import time

from playwright.sync_api import sync_playwright

VARS = {"box": "BOX_ORC_UPLOAD_LINK", "onedrive": "ONEDRIVE_ORC_UPLOAD_LINK"}
STOP = re.compile(r"captcha|unusual traffic|verify you are human|sign in to|are you a robot", re.I)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def shot(pg, shots, name):
    try:
        pg.screenshot(path=os.path.join(shots, name + ".png"), full_page=True)
    except Exception as e:  # a screenshot is only for the record
        log("screenshot failed:", type(e).__name__)


def guard(pg):
    txt = pg.inner_text("body")[:20000]
    if STOP.search(txt):
        raise SystemExit("stopped: the page asks for a check or a sign-in (" + STOP.search(txt).group(0) + ")")
    return txt


def box(pg, path, shots, timeout_s):
    pg.set_input_files("input[type=file]", path)
    pg.wait_for_timeout(3000)
    guard(pg)
    name = os.path.basename(path)
    if name not in pg.inner_text("body"):
        shot(pg, shots, "box_nofile")
        raise SystemExit(f"box: {name} did not appear in the file list")
    cb = pg.get_by_role("checkbox")
    if cb.count():
        cb.first.check(force=True)
    else:
        pg.get_by_text("By checking this box", exact=False).first.click()
    pg.wait_for_timeout(1000)
    shot(pg, shots, "box_ready")
    pg.get_by_role("button", name="Submit").click()
    return wait_done(pg, shots, "box", timeout_s,
                     re.compile(r"success|submitted|thank you|uploaded", re.I))


def onedrive(pg, path, shots, timeout_s, first, last):
    with pg.expect_file_chooser(timeout=60000) as fc:
        pg.get_by_role("button", name=re.compile("select files", re.I)).first.click()
    fc.value.set_files(path)
    pg.wait_for_timeout(4000)
    guard(pg)
    shot(pg, shots, "onedrive_selected")
    boxes = pg.locator("input[type=text]:visible")
    if boxes.count() >= 2:
        boxes.nth(0).fill(first)
        boxes.nth(1).fill(last)
    elif boxes.count() == 1:
        boxes.nth(0).fill(f"{first} {last}")
    pg.wait_for_timeout(1000)
    shot(pg, shots, "onedrive_ready")
    pg.get_by_role("button", name=re.compile(r"^upload$", re.I)).first.click()
    return wait_done(pg, shots, "onedrive", timeout_s,
                     re.compile(r"you uploaded|files? (were|was) uploaded|upload(ed)? successfully|successfully uploaded|"
                                r"upload more files|uploaded \d+ file", re.I))


def wait_done(pg, shots, tag, timeout_s, ok, stall_s=240):
    """True when the page confirms; False on an error, a stall (the percent unchanged for stall_s) or the timeout."""
    t0, last, t_last = time.time(), "", time.time()
    while time.time() - t0 < timeout_s:
        pg.wait_for_timeout(15000)
        txt = guard(pg)
        if re.search(r"error|failed|went wrong|try again", txt, re.I) and not ok.search(txt):
            shot(pg, shots, f"{tag}_error")
            log(f"{tag}: the page reports an error:", " ".join(txt.split())[:200])
            return False
        if ok.search(txt):
            shot(pg, shots, f"{tag}_done")
            log(f"{tag}: done after {time.time() - t0:.0f} s:", " ".join(ok.search(txt).group(0).split()))
            return True
        pct = re.findall(r"\b\d{1,3}\s?%", txt)
        now = pct[-1] if pct else ""
        if now != last or int(time.time() - t0) % 300 < 15:
            log(f"{tag}: {time.time() - t0:.0f} s, {now or 'no percent shown'}")
        if now != last:
            last, t_last = now, time.time()
        elif now and time.time() - t_last > stall_s:
            shot(pg, shots, f"{tag}_stalled")
            log(f"{tag}: stalled at {now} for {stall_s} s")
            return False
    shot(pg, shots, f"{tag}_timeout")
    log(f"{tag}: no confirmation after {timeout_s} s")
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("where", choices=sorted(VARS))
    ap.add_argument("files", nargs="+")
    ap.add_argument("--shots", default="/tmp/web_upload")
    ap.add_argument("--timeout", type=float, default=3600, help="seconds to wait for each file")
    ap.add_argument("--first", default="Claude")
    ap.add_argument("--last", default="ORC issue 502")
    ap.add_argument("--tries", type=int, default=3, help="attempts per file (a stalled upload is retried)")
    a = ap.parse_args()
    url = os.environ.get(VARS[a.where], "")
    if not url:
        raise SystemExit(f"{VARS[a.where]} is not set")
    os.makedirs(a.shots, exist_ok=True)
    bad = 0
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
        for f in a.files:
            for attempt in range(1, a.tries + 1):
                ctx = b.new_context(viewport={"width": 1280, "height": 1000})
                pg = ctx.new_page()
                r = pg.goto(url, wait_until="load", timeout=120000)
                pg.wait_for_timeout(8000)
                log(f"{a.where}: page {r.status if r else '?'} on {pg.url.split('/')[2]}; {os.path.basename(f)} "
                    f"({os.path.getsize(f) / 1e9:.2f} GB), attempt {attempt}")
                guard(pg)
                ok = box(pg, f, a.shots, a.timeout) if a.where == "box" else \
                    onedrive(pg, f, a.shots, a.timeout, a.first, a.last)
                ctx.close()
                if ok:
                    break
            bad += not ok
        b.close()
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
