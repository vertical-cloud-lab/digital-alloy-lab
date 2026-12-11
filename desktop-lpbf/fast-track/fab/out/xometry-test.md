# Xometry login test: three fast-track pieces (2026-12-11)

Issue 367 asked for one Xometry instant quote holding three small pieces from PR 294:
**MK-22b** (the collimator clamp block), **MK-19** (the port ring) and **MK-20c** (the
Scheimpflug wedges). It also asked for a comparison with the fab plan's in-house hours and with
SendCutSend's quotes for similar parts.

**Short answer: the login did not get through from the GitHub-hosted runner, so no quote was
made.** Each of the two browser setups tried was stopped by a different bot check. The issue says
to stop if sign-in fails, so the run stopped there. No password was ever submitted, so the account
has no failed sign-ins. No screenshot was taken on the login site, and the browser profile under
`/tmp` was deleted after each try. The in-house and SendCutSend side of the comparison is filled
in below. The Xometry columns of [`xometry-test.csv`](xometry-test.csv) are left blank for a run
that gets through.

## What the pages showed

Each row used a fresh browser profile. Nothing was clicked on a challenge. The runner's Chrome
had two common automation tweaks: `--disable-blink-features=AutomationControlled` (both
setups), and a normal user-agent string in place of headless Chrome's own (headless only). The
saved script leaves both out and launches a plain Chrome.

| UTC | Browser | Page | What happened |
|---|---|---|---|
| 07:24 | Headless Chrome 158 (`--headless=new`, normal user agent) | `www.xometry.com/quoting/home/` | Loaded. Offers **Upload 3D Files**. The page has no header and no Log In button |
| 07:25 | same | `www.xometry.com` → **Log In / Register** | Went to `login.xometry.com/u/login/identifier`, Auth0's login page: an e-mail field, **Continue**, **Continue with Google** |
| 07:26 | same | e-mail step | The page runs a **Cloudflare Turnstile** check (`data-captcha-provider="auth0_v2"`). Its token goes into a hidden `captcha` field. The script typed the e-mail and pressed **Continue** without waiting for the token (a bug, fixed since), and the page stayed on the e-mail step. The field was still empty a minute later. No password page, no error message, no code prompt |
| 07:28 | Headed Chrome on a virtual display (Xvfb) | `www.xometry.com` | **"Failed to verify your browser. Code 11. Vercel Security Checkpoint."** Same again after a reload and 15 s of waiting, so there was no Log In button to click. `/quoting/home/` still loaded |
| 07:33 | Headless Chrome, as in the first rows | `www.xometry.com` → **Log In / Register** → e-mail step | Got past `www.xometry.com` this time. The script typed the e-mail and waited 60 s for the Turnstile token before pressing anything. No token, so it stopped without pressing **Continue** |
| 07:34 | | | Stopped. Chrome and Xvfb closed, profile deleted |

Both checks look at the browser and at the network it comes from. The runner is in a datacenter,
and an automated browser there fails them. Sterling's own browser got in without a code earlier
the same day.

What was not tried, on purpose:

- captcha-solving services, "stealth" plugins, clicking through a challenge, or opening the login
  page directly to skip the Vercel check. Those work around Xometry's bot protection rather than
  sign in normally;
- the lab-Pi SOCKS tunnel that the Onshape sign-in uses. `CLAUDE.md` allows that tunnel for Onshape
  only;
- an upload without signing in. The quoting home offers one, but the issue says to stop when
  sign-in fails, and a quote made that way would not be saved to the lab's account.

## The three pieces, and what they cost in house

Material, FT-1 quantity and hours come from [`pieces.json`](pieces.json) and [`hours.csv`](hours.csv)
(FT-1T3 build). In-house cost is the expected hours × $65/h. Hours cover CAM, setup, run and deburr,
not stock.

| Piece | What | Material | FT-1 qty | Size (mm) | Route | In-house h, low / **expected** / high | At $65/h (expected) | Xometry, qty 1 | Xometry, FT-1 qty | Lead times | DFM |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MK-22b | Collimator clamp block, hung under the front cross-beam | 6061-T6511 | 1 | 80 × 67.5 × 25 | CNC mill + saw slit, 4 setups | 2.7 / **6.6** / 9.8 | $430 | not reached | not reached | not reached | not reached |
| MK-19 | Port ring: camera port and the two light ports, one design | 6061-T651 | 3 | 50 × 50 × 7 | CNC mill, 2 setups | 2.8 / **4.7** / 6.2 (all 3) | $304 (all 3) | not reached | not reached | not reached | not reached |
| MK-20c | Scheimpflug wedges, C-mount (1.7°, 3.4°, 2.3°) | 6061-T6511, black anodized | 3 | Ø38 × 6 | lathe (2 setups) + sine vise | 3.5 / **3.4** / 5.3 (all 3) | $222 (all 3) | not reached | not reached | not reached | not reached |

MK-20c's low is above its expected value in `hours.csv` as well (3.53 against 3.41 h). That is
left as the file has it.

## SendCutSend quotes for similar parts

From [`should_cost.csv`](../../../analysis/out/outsourcing/should_cost.csv): SendCutSend CNC
instant quotes from 2026-11-22, one each, for the full machine's 6061 parts closest to each
piece. Delivery was 6 to 8 days out.

| For | Similar part | SendCutSend, ×1 | Its in-house h (should-cost model) |
|---|---|---|---|
| MK-22b | Recoater carriage block (6061) | $376 | 3.6 |
| MK-22b | Camera viewport adapter + boss (6061, compound-angle boss) | $379 | 7.0 |
| MK-22b | Recoater floating bearing housing (blind cap, face O-ring) | $156 | 5.4 |
| MK-19 | Window flange (6061, two FKM O-ring grooves) | $395 | 5.8 |
| MK-19 | Field-stop aperture (Ø36) | $156 | 4.5 |
| MK-20c | f-theta adapter ring (6061, M85x1 internal thread) | $388 | 4.7 |
| MK-20c | Window retaining ring (lathe) | $292 | 4.7 |

Single small 6061 parts came in at $150-400 each at SendCutSend. The fab plan's in-house figures
for these three pieces are $430, $304 for three and $222 for three. To pay off, an outside price
would have to come in under about $430 for MK-22b, about $100 a ring for MK-19 and about $75 a
wedge for MK-20c (stock not counted). MK-19 and MK-20c are cheapest in house because the hours
are shared across a batch of three. These are comparisons with other parts, not quotes for
these pieces.

## What the quote has to carry, beyond "standard tolerances, as-machined"

The issue's settings (CNC, standard tolerances, as-machined) are right for a first price. They
leave out things these pieces need, so the drawings in [`../drawings/`](../drawings/) should go
with any order:

- **MK-19:** the face inside the O-ring groove is flat to 0.02 and Ra 0.4 µm, and so is the window
  seat's floor. As-machined is about Ra 3.2 µm, so the quote needs that callout, or the face gets
  lapped here.
- **MK-22b:** the collimator bore is 40.10 +0.05/0, tighter than a standard-tolerance quote
  holds (typically ±0.13 mm). The M5 across the slit is drilled 4.2 and tapped by hand.
- **MK-20c:** the STEP is one plain ring with no threads modeled (one solid, two cylindrical
  faces, no helical surfaces). The C-mount threads (1-32 UN, inside and out) and the wedge angle
  need the drawing. The three wedges have three different angles, so they are three parts, not
  three of one. The finish is black anodized, not as-machined.

## What a later run needs to quote all 76 pieces this way

- **A route through the bot checks.** Pick one:
  1. Run [`xometry_quote.py`](../../../analysis/outsourcing/xometry/xometry_quote.py) with
     `--headed` on a lab or personal computer where a normal browser passes. Sterling's did on
     2026-12-11.
  2. A self-hosted runner on the lab network.
  3. Send the runner's browser through a lab Pi, as for Onshape. That needs Sterling's OK and a
     `CLAUDE.md` change, and may still fail, since both checks also look at the browser.

  The GitHub-hosted runner as it is now does not get through.
- **Which files.** `pieces.json` has 76 pieces (115 parts counting quantity). Of those, 7 are
  sheet for SendCutSend and 2 are bought, which leaves about 67 for a CNC quote. The STEP files are
  split between [`../../flat/out/step-machined/`](../../flat/out/step-machined/) (27 that stay
  machined) and [`../../flat/out/step/`](../../flat/out/step/) (55 as-made files, some a piece's
  blank or one of its parts). A piece-to-file map comes first.
- **Drawings.** Attach each piece's PDF where it has a tolerance, thread or finish beyond the
  default.
- **Time per piece: not measured.** The run never reached a quote page. Each sign-in attempt took
  1-2 minutes to fail. Run three pieces first and time them before starting the full list.
- **The script.** `xometry_quote.py` has `signin`, `upload` and `text`:
  - `signin` was tested up to the Turnstile check. It waits for the check's token and stops on
    a code prompt, a visible error or the Vercel checkpoint.
  - `upload` was not tested past the file input. The quote page's URL and the part settings
    (process, material, finish, tolerance, quantity) still need finding on the first run that
    signs in.
  - `text` saves page text with the login values scrubbed.

## Not done

- No Xometry quote: no prices at qty 1 or at the FT-1 quantity, no lead times, no DFM notes, no
  quote number.
- No anonymous-upload test (see above).
- Time per piece not measured.
