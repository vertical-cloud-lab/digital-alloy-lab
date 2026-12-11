# Xometry instant quotes: sign-in, upload and configuration script

[`xometry_quote.py`](xometry_quote.py) drives Xometry's quoting app in Chrome with Playwright. It
signs in, uploads STEP files and their PDF drawings as one quote, and sets each part's
tolerance, roughness, threads, finish, material, process, notes and quantity. It then reads the
prices and signs out. Its `batch` command does one whole quote from a manifest, end to end.

**Status (2026-12-11, issue 367):**

- **Third run: every fast-track piece, end to end from the BYU network.** 73 pieces in 8
  quotes, 71 priced (Xometry has no Macor). PR 364's integration then merged into the base
  mid-run, so the 25 pieces it changed or added went up again on 3 more quotes: 76 pieces at the
  merged design, 74 priced. Four small check quotes tested the expedite tier.
  [`fast_track_manifest.py`](fast_track_manifest.py) turns `fab/out/pieces.json` into
  `fab/out/xometry/manifest.json` (each piece's STEP, drawing, FT-1 quantity and the callouts read
  from its drawing, in 8 batches by process), and `xometry_quote.py batch` quotes one batch per
  call. `leads` then reads each quote's own record of every part's lead time per tier.
  [`fast_track_tables.py`](fast_track_tables.py) writes the per-piece CSV, the tables and the
  make-or-buy calls. The results are in `desktop-lpbf/fast-track/fab/out/xometry-quotes.md` and
  `.csv` on the fast-track branch.
- **Second run: it works from the BYU network.** The Onshape rig from `CLAUDE.md` (headed Chrome
  on Xvfb, sent through the CubXL Pi's SOCKS tunnel, exit AS6510, Brigham Young University),
  driven over CDP with plain clicks and typing. No Vercel checkpoint, no captcha on Auth0's pages
  and no code prompt, on either run. Quote `Q99-3073-1666` for MK-22b, MK-19 and MK-20c.
  `CLAUDE.md`'s Xometry section now covers this route (PR 370).
- **From a GitHub-hosted runner's own network, it is blocked** (first run, PR 368). Headless
  Chrome got no Cloudflare Turnstile token on `login.xometry.com`. Headed Chrome under Xvfb got
  Vercel's "Failed to verify your browser. Code 11" on `www.xometry.com`.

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
- **Stop at any bot check.** If Turnstile, the Vercel checkpoint, any captcha or a code prompt
  appears, the script stops at once (no waiting for it to clear, no click, no retry) and takes one
  screenshot with the login masked: every input is cleared and any text holding the e-mail is
  replaced before the capture. Use no captcha solvers or stealth plugins. The script uses a plain
  Chrome, with no user-agent override and no anti-detection flags.
- **The tunnel through a lab Pi:** `CLAUDE.md`'s Xometry section says to use the Onshape rig.
  Nothing is installed or written on the Pi, and the browser opens only Xometry.

## Use (with the rig from `CLAUDE.md`, "Onshape: signing in through the browser")

```bash
pip install playwright cadquery shapely     # attaches to the rig's Google Chrome; no browser download
/tmp/onshape-rig/record/rig.sh start && /tmp/onshape-rig/record/rig.sh check
python fast_track_manifest.py --export      # STEP exports + manifest.json (fast-track branch)
X="python xometry_quote.py --cdp http://127.0.0.1:9222"
M=../../../fast-track/fab/out/xometry/manifest.json
$X signin
# stage <pid>.step and <pid>.pdf for the batch in one folder (same base names, so Xometry pairs them)
$X batch $M 2-cnc-beds-gas-stage --dir /tmp/xq/batches/2-cnc-beds-gas-stage \
    --out ../../../fast-track/fab/out/xometry/results/2-cnc-beds-gas-stage.json --export-control-no
R=../../../fast-track/fab/out/xometry/results
$X part $M MK-02a --results $R/1-cnc-frame-window-optics.json   # re-apply one part's settings on the open quote
$X qty MK-05.step 10                        # set one part's quantity on its card
$X read $R/1-cnc-frame-window-optics.json   # re-read the open quote's cards into the batch's results
$X leads $R/1-cnc-frame-window-optics.json  # each part's own lead time and price per tier, under "own"
$X dfm $R/9c-current-later.json MK-06b.step MK-15d.step   # re-read DFM after a process change (read-only)
python fast_track_tables.py                 # xometry-quotes.csv, tables.md, totals.json
$X signout
/tmp/onshape-rig/record/rig.sh stop         # in a Bash call of its own (see CLAUDE.md)
```

The older one-step commands still work: `upload`, `configure`, `prices`, `text`.

On a person's own computer, where a normal browser passes, start Chrome with
`--remote-debugging-port=9222 --user-data-dir=/tmp/xometry-profile` and use the same commands.
You can also leave out `--cdp` and add `--headed`. Then delete `/tmp/xometry-profile`.

## The batch command, step by step (third run, 2026-12-11)

1. **Upload** the batch's STEP files and drawings in one "Start a New Quote" dialog, answer the
   export-control question with its default "No" (EAR99) only with `--export-control-no`, and
   wait until every part has left "Analyzing Geometry..." (80-120 s for 10-14 parts).
2. **Drawings.** Xometry pairs each PDF with the STEP of the same base name, but the quote page
   shows it only after a reload: a paired drawing adds "Matches your drawing" or "N Mismatch(es)"
   beside the settings. The script reloads until every part has one, and attaches any it misses
   with that part's **Upload Drawings** button.
3. **Each part:** **Edit Configuration**, read the DFM check and what Xometry read from the drawing
   ("Matches Drawing", or "Drawing Mismatch ... Drawing Shows: N"), then set process, material,
   finish, the tightest tolerance band and its feature count, roughness (with **Entire Part?**
   switched off and the number of **Locations** set), the real thread count, and a note; save.
   30-55 s a part. A process change asks first ("Change process to CNC? The form is rebuilt for
   the new process"), and the script confirms with **Change Process**. Process and finish are
   left alone when they already match, since picking black anodize again turns it off. On a
   one-part quote there are two **Edit Configuration** buttons, and only the second opens the
   panel, so the script tries each.
4. **Prices at quantity 1:** reload the quote and parse each part's card: settings, drawing reads,
   and the three lead-time options (arrival date, each, total, list price).
5. **FT-1 quantities:** type each part's quantity into its card's own quantity box, reload, and
   parse again.
6. Write everything (with the login scrubbed) to the results JSON.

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

## What the third run found (2026-12-11, 76 pieces)

- **Xometry picks the process, and sometimes the wrong one.** Tube pieces came in as Laser Tube
  Cutting (A513 DOM steel or extruded 6061), which has no tolerance or roughness settings and
  asked for a manual quote for one of them. The 2 mm PEEK pieces came in as Sheet Cutting in
  5052. Sheet Metal sets every part to 5052-H32 and takes the thickness from the model. The
  manifest names the process and material for each, and the script changes them.
- **Materials.** CNC offers 62 materials, with no Macor, ceramic or glass ("Other" covers metal
  and plastic only). Sheet Metal offers 30, including "Stainless Steel 304, 2B/HRAP Finish" and
  "Aluminum 6061-T6". There is no wire EDM subprocess, so MK-24 went up as CNC with no
  preference and the EDM features in the note.
- **DFM:** 8 checks for CNC, 15 for Sheet Metal, 5 for Laser Tube Cutting.
- **The three cards are not always the same three tiers.** Xometry's record of a quote (fetched
  by the page itself, and read by `leads`) lists five tiers per part: economy, domestic
  economy, standard, expedite and super expedite, each with its lead time in production days, its
  price, whether it can be chosen and where it is made. On 10-14-part CNC quotes the cards are
  economy (made outside the US), domestic economy and standard, and expedite can't be chosen. On
  1-8-part quotes they are usually economy, standard and expedite, but not always: the S1 and S2
  pieces at the merged design got the big quotes' set on a 6-part and a 5-part quote, while
  MK-09e, one of them, got expedite on a quote of its own. So a quote seems to offer expedite
  only when every part on it qualifies. A quote keeps the tiers it was made with (re-read an hour
  later).
- **Expedite's order cutoff is 2 pm Eastern.** Its record has 840 minutes after midnight, against
  1439 on the other tiers (`leads` saves it as `order_cutoff_min`). Cards read after 19:00 UTC
  date expedite one business day later, and `fast_track_tables.py` allows for that.
- **A piece's price can depend on its quote:** MK-09d's tiers were 7-9% dearer on a 1-part quote
  than on its 13- and 8-part quotes, while MK-09e's matched its 6-part quote to the cent.
- **The cards' dates are quote-wide:** every part shows the slowest part's date for each card.
  Each part's own date is its production days plus the tier's shipping days (1 for expedite, 2
  for standard, 3 for domestic economy, 3-4 for economy), in business days from the order.
- **A repeat part keeps its configuration:** the same CAD file uploaded again brings back its
  earlier quantity and finish (MK-20c, from `Q99-3073-1666`).
- **The batch reads the DFM before a process change settles.** Re-read it afterwards for the
  pieces moved, with `xometry_quote.py dfm <results> <part> ...` (read-only). The results keep
  the re-read as `dfm` and the first as `dfm_first_process`.
- **The design can move under a long run.** PR 364's integration merged into the base after the
  first eight quotes. Check the base for new commits before writing up, compare each piece's
  solid (volume, bounding box, faces) and callouts, and quote again what changed.
  `fast_track_manifest.py` lists a piece in every batch it went up in, takes the last as its
  quote and keeps the others as `superseded`; `fast_track_tables.py` uses each piece's latest.
- **Dialogs:** **Remove Part** asks "Confirm Removal" (**Remove**). Leaving the panel with
  **Cancel** after a change asks about "Unsaved Changes" (**Discard**, **Keep Editing**, **Save
  Changes**). At 16 µin the roughness **Locations** box renders a few seconds late, so the script
  waits for it.

## Timing (2026-12-11, three pieces)

Sign-in took 11 s, and upload to priced quote about 1 min (about 15 s of clicks, then the
analysis). Each part took 30-60 s of scripted configuration once the control ids were known. The
whole run took 17 min, from the first page load to signed out, including finding the controls.
For a long list, the time goes into reading each drawing for its tightest tolerance, roughness and
real thread count, not into the browser.
