# Xometry instant quotes: sign-in and upload script

[`xometry_quote.py`](xometry_quote.py) signs in to Xometry's quoting app in Chrome, uploads STEP
files into one quote, and saves the page text with the login values scrubbed. It drives the
browser with Playwright.

**Status (2026-12-11, issue 367):** the script does not get through from a GitHub-hosted runner,
because bot checks stop it. Headless Chrome reaches Auth0's login page, `login.xometry.com`, but
the Cloudflare Turnstile check there never gives it a token. Headed Chrome under Xvfb doesn't get
that far: the Vercel Security Checkpoint in front of `www.xometry.com` rejects it ("Failed to
verify your browser. Code 11"). `upload` has not been tested past the file input. Details are in
[`desktop-lpbf/fast-track/fab/out/xometry-test.md`](../../../fast-track/fab/out/xometry-test.md)
on the fast-track branch.

## Rules (from `CLAUDE.md`, "Xometry instant quotes")

- **Quotes only.** Never check out, order or pay. Never add a payment method, billing contact,
  tax exemption or shipping account, apply a promo code, or request payment terms.
- **Upload only geometry already public in this repo.** Xometry's suppliers see the files.
- **If Xometry asks for an e-mailed code, stop** and say so in the thread. Never ask anyone to
  post a code.
- **Keep the login out of logs.** The script reads `XOMETRY_EMAIL` and `XOMETRY_PASSWORD` from
  the environment. It never prints them, passes them as arguments or takes a screenshot while
  the form is filled in. `text` scrubs both values (and the e-mail's local part) from saved page
  text.
- **Don't work around the bot checks** with captcha solvers, stealth plugins or clicks on a
  challenge. If a check fails, stop and report what the page showed. The script launches a plain
  Chrome, with no user-agent override and no anti-detection flags.

## Use

```bash
python -m venv /tmp/xvenv && /tmp/xvenv/bin/pip install playwright   # uses the installed Google Chrome

# On a computer where a normal browser passes Xometry's checks (a person's own machine):
/tmp/xvenv/bin/python xometry_quote.py --headed signin
/tmp/xvenv/bin/python xometry_quote.py --headed upload MK-22b.step MK-19.step MK-20c.step

# Or attach to a Chrome you started with --remote-debugging-port=9222 and run short steps:
/tmp/xvenv/bin/python xometry_quote.py --cdp http://127.0.0.1:9222 signin
/tmp/xvenv/bin/python xometry_quote.py --cdp http://127.0.0.1:9222 text --out /tmp/xometry-out/quote.txt
```

Without `--cdp`, the script launches its own Chrome with a profile in `/tmp/xometry-profile`.
Delete that folder afterward with `rm -rf /tmp/xometry-profile`.

## What `signin` does

1. Opens `www.xometry.com`. If the Vercel Security Checkpoint shows, it stops.
2. Clicks **Log In / Register**, which goes to `login.xometry.com/u/login/identifier`.
3. Types the e-mail into `input#username`, waits up to 60 s for the Turnstile token in the hidden
   `captcha` field, and clicks **Continue** (`button._button-login-id`). With no token, it stops.
4. Types the password into `input#password` and clicks **Continue**.
5. Waits to leave `login.xometry.com`. It stops on a code prompt (`mfa`, `otp`,
   `email-verification` in the URL, or a `code` field) or on a visible error.

Auth0 keeps hidden error templates in the page (class `hide`). Only visible ones count as
errors.

## Still to find on the first run that signs in

- The quote page's URL after an upload (the script waits for `/quoting/quote`, which is a guess).
- The controls for process (CNC machining), material (6061-T6/T651), finish (as-machined),
  tolerance (standard) and quantity on each part.
- Where the price, lead-time options, DFM notes and the quote number appear.
- How long one piece takes, from upload to a price.
