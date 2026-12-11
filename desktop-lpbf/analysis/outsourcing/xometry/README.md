# Xometry instant quotes: sign-in, upload and configuration script

[`xometry_quote.py`](xometry_quote.py) drives Xometry's quoting app in Chrome with Playwright. It
signs in, uploads STEP files and their PDF drawings as one quote, and sets each part's
tolerance, roughness, threads, notes and quantity. It then reads the prices and signs out.

**Status (2026-12-11, issue 367):**

- **From the BYU network, it works end to end.** The second try used the Onshape rig from
  `CLAUDE.md`: headed Chrome on Xvfb, sent through the CubXL Pi's SOCKS tunnel (exit AS6510,
  Brigham Young University), and driven over CDP with plain clicks and typing. There was no
  Vercel checkpoint, no captcha on Auth0's pages and no code prompt. It made quote
  `Q99-3073-1666` for MK-22b, MK-19 and MK-20c. Sterling approved the tunnel for Xometry for
  that run only.
- **From a GitHub-hosted runner's own network, it is blocked** (first try, PR 368). Headless
  Chrome got no Cloudflare Turnstile token on `login.xometry.com`. Headed Chrome under Xvfb got
  Vercel's "Failed to verify your browser. Code 11" on `www.xometry.com`.
- **This file gathers steps that were each run as a small separate script on 2026-12-11.** It
  uses the same selectors, but it has not been run end to end in this form. Run it one command
  at a time the first time, and check each step's output.

Results: [`desktop-lpbf/fast-track/fab/out/xometry-test.md`](../../../fast-track/fab/out/xometry-test.md)
on the fast-track branch.

## Rules (from `CLAUDE.md`, "Xometry instant quotes")

- **Quotes only.** Never check out, order or pay. Never add a payment method, billing contact,
  tax exemption or shipping account, apply a promo code (the site's banner offers one), or
  request payment terms. The quote page's **Continue to Checkout**, **Forward to Purchaser** and
  **Apply Credits or Codes** stay unclicked.
- **Upload only geometry already public in this repo.** Xometry's suppliers see the files.
- **If Xometry asks for an e-mailed code, stop** and say so in the thread. Never ask anyone to
  post a code.
- **Keep the login out of logs.** The script reads `XOMETRY_EMAIL` and `XOMETRY_PASSWORD` from
  the environment. It never prints them, passes them as arguments or takes a screenshot while
  the form is filled in. `text` and `prices` scrub both values, the e-mail's local part and any
  e-mail address from saved page text.
- **Don't work around bot checks.** Use no captcha solvers or stealth plugins, and don't click a
  challenge or retry sign-in in a loop. If a check appears and doesn't clear by itself, stop and
  report what the page showed. The script uses a plain Chrome, with no user-agent override and
  no anti-detection flags.
- **The tunnel through a lab Pi is for Onshape.** Using it for Xometry needs Sterling's OK for
  that run, as on 2026-12-11. The tunnel's other rules apply: nothing is installed or written on
  the Pi, and the browser opens only Xometry.

## Use (with the rig from `CLAUDE.md`, "Onshape: signing in through the browser")

```bash
pip install playwright                      # attaches to the rig's Google Chrome; no browser download
/tmp/onshape-rig/record/rig.sh start && /tmp/onshape-rig/record/rig.sh check
X="python xometry_quote.py --cdp http://127.0.0.1:9222"
$X signin
$X upload --export-control-no MK-22b.step MK-19.step MK-20c.step MK-22b.pdf MK-19.pdf MK-20c.pdf
$X configure MK-22b.step --tight "±.001″" --tight-n 1 --threads 1 --notes "bore 40.10 +0.05/-0 ..."
$X configure MK-19.step --tight "±.0005″" --tight-n 2 --rough 16uin --threads 0 --qty 3 --notes "..."
$X configure MK-20c.step --qty 3 --notes "three wedge angles ..."
$X prices --out /tmp/xometry-out/prices.txt
$X signout
/tmp/onshape-rig/record/rig.sh stop         # in a Bash call of its own (see CLAUDE.md)
```

On a person's own computer, where a normal browser passes, start Chrome with
`--remote-debugging-port=9222 --user-data-dir=/tmp/xometry-profile` and use the same commands.
You can also leave out `--cdp` and add `--headed`. Then delete `/tmp/xometry-profile`.

## What each step does, and what it found on 2026-12-11

1. **`signin`:** opens `www.xometry.com/quoting/home/`. Signed out, that page has a **Log In**
   button, which goes to Auth0's `login.xometry.com/u/login/identifier`. The script types the
   e-mail into `input#username`, clicks **Continue**, types the password into `input#password`
   and clicks **Continue**. If Auth0 puts a captcha on a step (a hidden `captcha` input), the
   script waits up to 60 s for it to clear by itself and otherwise stops. From the BYU network
   there was none, and the sign-in took 11 s. The script stops on a code prompt or a visible
   error.
2. **`upload`:** **Get an Instant Quote** opens a "Start a New Quote" dialog with one file input.
   STEP files and PDF drawings go in together, and Xometry pairs each drawing with its model by
   file name ("3 parts ready · 3 supporting files"). **Start Instant Quote** then asks whether any
   parts are export-controlled (ITAR, EAR, CUI). The default is **No** ("EAR99"). The script
   continues only with `--export-control-no`, because the answer is a declaration a person makes.
   The quote opens at `/quoting/quote/Q99-3073-1666/`. "Analyzing Geometry..." clears in about
   30 s, and each part then has three prices. A "Something bad happened! Please try again."
   dialog showed once after the analysis. **Cancel** closed it, and the prices were fine.
3. **Xometry reads the drawings.** It filled in material ("6061-T6x (Best Available)"), finish
   (black anodize for MK-20c) and a thread count, each marked "Matches your drawing". **The thread
   counts were wrong:** it counted MK-19's four M3 clearance holes as 4 threads, and gave MK-22b
   3 threads where the drawing has one tapped M5. Setting the right count marks the part "1
   Mismatch" ("Drawing Shows: 4"). Tolerance (±.005″) and roughness (125 µin Ra) stay at the
   defaults unless set.
4. **`configure`:** **Edit Configuration** opens a page for one part. The controls are listed by
   their element ids at the top of the script. The tolerance options are ±.005″, ±.010″, or
   "This part requires tolerances tighter than ±.005″". The last one asks for the tightest band
   (±.004″, .003″, .002″, .001″, .0005″, or tighter) and how many features have it. Roughness can
   be 125, 63, 32 or 16 µin Ra. The thread switch is a `role=switch` button, and clicking its label
   does nothing. **Get Volume Discounts** shows unit prices at quantities 1-5, 10, 15, 20 and 25
   for the lead time in the price box. The page also shows Xometry's DFM check: 8 checks, all
   passed for these three parts. **Save Configuration** goes back to the quote.
5. **`prices`:** reloads the quote and prints each part's settings and its three lead-time
   options (Least Expensive, Standard, Fastest: arrival date, each, total, list price).
   Xometry shows every price as a cut (31-43 %) from a struck-through list price, without saying
   why. No code was applied.
6. **`signout`:** **My Account** → **Logout**. Signed out, `/quoting/home/` redirects to the
   login page.

## Timing (2026-12-11, three pieces)

Sign-in took 11 s, and upload to priced quote about 1 min (about 15 s of clicks, then the
analysis). Each part took 30-60 s of scripted configuration once the control ids were known. The
whole run took 17 min, from the first page load to signed out, including finding the controls.
For a long list, the time goes into reading each drawing for its tightest tolerance, roughness and
real thread count, not into the browser.
