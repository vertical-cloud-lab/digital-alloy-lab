# Xometry login test: three fast-track pieces (2026-12-11)

Issue 367 asked for one Xometry instant quote for three small pieces from PR 294: **MK-22b**
(the collimator clamp block), **MK-19** (the port ring) and **MK-20c** (the Scheimpflug wedges).
It also asked for a comparison with the fab plan's in-house hours and with SendCutSend's quotes
for similar parts.

**Short answer: from the BYU network, the login, upload and quote worked end to end.** The
second try sent a headed Chrome through a lab Pi. It signed in with no bot check and no code,
and made quote **`Q99-3073-1666`** (2026-12-11) for all three pieces, each with its drawing
attached and the drawing's tolerance, finish and roughness callouts set. All three passed
Xometry's DFM checks. At the cheapest lead time (arrives Jan 4) the three come to about $500,
against about $1,000 of in-house time at $65/h. Standard (Dec 28) is about $1,000, and Fastest
(Dec 18) about $2,000. Prose figures here are rounded to the nearest $500, per `CLAUDE.md`. Exact
prices are in the tables and in [`xometry-test.csv`](xometry-test.csv). The first try, from the
GitHub runner's own network, was stopped by bot checks (see the end).

**Re-quote MK-22b before ordering it (#363, 2026-12-11).** `Q99-3073-1666` priced round 3's
MK-22b, the collimator clamp block with the 40.10 bore. #348 replaced it with an adapter on the
hurrySCAN's input plate (a 56 mm flange, its holes on an estimated 44 mm square), and #363 with
`lo_parts`' 84 × 84 × 8 flange (4 × M4 on the measured Ø70 circle, a Ø42 slit sleeve bored
27.10, from 3-1/2 in. square bar): see [`../drawings/MK-22b.pdf`](../drawings/MK-22b.pdf). The
MK-22b prices below are for a piece that is no longer built. MK-19 has since become MK-19b, a
different piece, so its prices are only a guide too.

## How the second try got in

- **Route:** the Onshape rig from `CLAUDE.md`. That is headed Chrome 158 on a virtual display
  (Xvfb), with its traffic sent through an SSH SOCKS tunnel out through the CubXL Pi.
  `rig.sh check` said the tunnel exits via **AS6510, Brigham Young University**. Sterling
  approved the tunnel for Xometry for this run. Nothing was installed or written on the Pi, and
  the browser opened only Xometry.
- **Automation:** Playwright attached over CDP, with plain clicks and typing (`click()`, then
  `keyboard.type()`). There were no stealth plugins, no user-agent change and no simulated
  mouse movement. The login was read from the environment inside the script. It was never
  printed, and no screenshot was taken with it in the form.

| UTC | Page | What happened |
|---|---|---|
| 08:01:02 | `www.xometry.com/quoting/home/` | Loaded with no Vercel checkpoint. Signed out, the page has a **Log In** button |
| 08:01:16 | **Log In** → `login.xometry.com/u/login/identifier` | Auth0's e-mail step. **No captcha:** no Turnstile widget, no `captcha` field and no challenge iframe, watched for 10 s before typing |
| 08:02:01 | e-mail, **Continue** → `/u/login/password` | Password step, again with no captcha |
| 08:02:11 | password, **Continue** → `/quoting/home/` | Signed in ("My Account", "No Quotes Yet"). **No code prompt.** 11 s from typing the e-mail |
| 08:03:30 | **Get an Instant Quote** → "Start a New Quote" | 3 STEP files and 3 PDF drawings dropped in together: "3 parts ready · 3 supporting files" |
| 08:03:45 | **Start Instant Quote** | Xometry asks whether any parts are export-controlled (ITAR, EAR, CUI). The default, **No** ("EAR99"), was kept. These are lab parts whose drawings and models are public in this repo |
| 08:07:14 | `/quoting/quote/Q99-3073-1666/` | Quote created. (The gap from 08:03:45 is the script waiting on a dialog it didn't expect.) "Analyzing Geometry..." cleared within about 30 s, and each part then had three prices. A "Something bad happened! Please try again." dialog showed once. **Cancel** closed it, and nothing was lost |
| 08:08-08:17 | each part's **Edit Configuration** | Callouts set (below). Each part took 30-60 s once the control ids were known |
| 08:17:57 | **My Account** → **Logout** | Signed out. `/quoting/home/` now redirects to the login page |
| 08:18:28 | `rig.sh stop` | Chrome, tunnel and Xvfb stopped; browser profile deleted |

Nothing on the quote's checkout side was touched: no **Continue to Checkout**, **Forward to
Purchaser** or **Apply Credits or Codes**. The site's banner advertises a holiday promo code,
and it was not used.

## What Xometry returned

Every part was quoted as CNC machining in "Aluminum 6061-T6x (Best Available)", with Standard
Inspection and Manufacturing Origin "Global" (the default; parts may be made outside the US).
Xometry pairs each drawing with its model by file name, and it read the drawings itself. It
marked material, finish and thread count "Matches your drawing", and set MK-20c's finish to
black anodize on its own.

**With the drawing callouts set** (the quote as saved):

| Piece | Settings on the quote | Qty 1, Least Expensive | FT-1 qty | Least Expensive, arrives Jan 4 | Standard, arrives Dec 28 | Fastest, arrives Dec 18 | DFM |
|---|---|---|---|---|---|---|---|
| MK-22b | as machined; **tighter than ±.005″: ±.001″ (±0.03 mm) at 1 feature** (the 40.10 +0.05/0 bore); 1 thread (the hand-tapped M5); Ra 125 µin; note on the bore | $200.68 | 1 | $200.68 | $324.23 | $519.24 | 8/8 passed |
| MK-19 | as machined; **±.0005″ (±0.013 mm) at 2 features** (the two 0.02 flatness callouts); **Ra 16 µin (0.4 µm) at 1 location** (the face inside the O-ring groove); no threads; note on both | $179.59 | 3 | $213.89 ($71.30 ea.) | $439.91 ($146.64 ea.) | $642.42 ($214.14 ea.) | 8/8 passed |
| MK-20c | **black anodize**; ±.005″; 2 threads (C-mount inside and out); Ra 125 µin; note on the three wedge angles | $159.51 | 3 | $179.51 ($59.84 ea.) | $403.06 ($134.35 ea.) | $684.54 ($228.18 ea.) | 8/8 passed |
| **Total** | | | | **$594.08** | **$1,167.20** | **$1,846.20** | |

The dates are arrival dates for an order placed on 2026-12-11, with free shipping. Each price is
shown as a cut from a struck-through list price, without a reason given. The cuts were 31-38 %
at Least Expensive and 40-43 % at Standard and Fastest. The FT-1-quantity list prices were
$291.61, $343.26 and $287.18 at Least Expensive. No code was applied. The DFM check is 8 items:
void check, large part dimension, wall thickness, model fidelity, floating parts, file type,
shell count, and part size for the finish. It raised no warnings for any of the three pieces.

**Xometry's first read of the drawings** (quantity 1 each, before any change: ±.005″, Ra 125
µin, and its own thread counts):

| Piece | Its read | Least Expensive (Jan 4) | Standard (Dec 28) | Fastest (Dec 18) |
|---|---|---|---|---|
| MK-22b | 3 threads | $187.57 | $268.87 | $417.05 |
| MK-19 | 4 threads | $163.53 | $172.94 | $245.79 |
| MK-20c | 2 threads, black anodize | $159.51 | $235.04 | $382.49 |
| **Total** | | **$510.61** | **$676.85** | **$1,045.33** |

So at quantity 1 and the cheapest lead time, MK-22b's ±.001″ bore added about 7 %, and MK-19's
flatness and Ra 0.4 µm about 10 %. At Standard lead time MK-19's callouts cost more, about 45 %
at quantity 1 (read on its configuration page before the threads were switched off).

**Unit prices at other quantities** (Least Expensive, from **Get Volume Discounts**, final
settings):

| Piece | 1 | 2 | 3 | 4 | 5 | 10 | 25 |
|---|---|---|---|---|---|---|---|
| MK-22b | $200.68 | $122.66 | $93.52 | $77.83 | $67.96 | $46.19 | $31.08 |
| MK-19 | $179.59 | $99.67 | $71.30 | $56.17 | $46.76 | $26.84 | $13.68 |
| MK-20c | $159.51 | $85.54 | $59.84 | $46.56 | $38.42 | $21.20 | $10.06 |

Most of the price at quantity 1 is setup. A second copy of a part costs much less than the
first.

## Against the in-house plan and SendCutSend

In house is the expected hours from [`hours.csv`](hours.csv) (FT-1T3 build) × $65/h. That covers
CAM, setup, run and deburr, but not stock. Xometry includes material, finish and shipping.
SendCutSend figures are its CNC instant quotes from 2026-11-22 for the full machine's closest
6061 parts ([`should_cost.csv`](../../../analysis/out/outsourcing/should_cost.csv)), one each,
delivered in 6 to 8 days.

| Piece | FT-1 qty | In-house h (expected) | In house at $65/h | Xometry, Least Expensive (Jan 4) | Xometry, Standard (Dec 28) | Nearest SendCutSend (×1) |
|---|---|---|---|---|---|---|
| MK-22b | 1 | 6.61 | $430 | $201 | $324 | carriage block $376; viewport adapter $379 |
| MK-19 | 3 | 4.67 (all 3) | $304 ($101 a ring) | $214 ($71 a ring) | $440 ($147 a ring) | window flange $395; field stop $156 |
| MK-20c | 3 | 3.41 (all 3) | $222 ($74 a wedge) | $180 ($60 a wedge) | $403 ($134 a wedge) | f-theta ring $388; retaining ring $292 |
| **Total** | | **14.7** | **$956** | **$594** | **$1,167** | |

- **At the cheapest lead time, Xometry is under the in-house cost for all three pieces.**
  MK-22b, a one-off with four setups, has the widest gap. MK-19 and MK-20c are closer, because
  in house their hours are shared over a batch of three.
- **At Standard lead time, only MK-22b is cheaper outside.** Fastest is dearer than in house
  for all three.
- **Against SendCutSend's quotes for similar 6061 parts,** Xometry's cheapest option is lower,
  but it takes about 3.5 weeks against SendCutSend's 6 to 8 days. Xometry's Fastest (7 days) is
  about the same or higher. These are different parts, so this is only a rough comparison.
- **Lead time is the catch.** MK-19 and MK-20c are first needed in FT-0, and MK-22b in S1. The
  cheapest option arrives Jan 4, Standard Dec 28 and Fastest Dec 18. Check those against PR
  294's schedule before choosing: in its two-person plan, FT-1's first coupons are on Wed Jan 6.
- **The in-house side leaves out the people.** The hours are lab time that could go elsewhere,
  and $65/h is the plan's rate, not a cash cost.

## What the quote carries beyond "standard tolerances, as-machined"

These are the callouts PR 368 found on the drawings, and how each went into the quote. Each
drawing is attached to its part, and each part has a note pointing to its drawing.

- **MK-22b:** the collimator bore is 40.10 +0.05/0. That band is 0.05 mm wide, so it was entered
  as **±.001″ (±0.03 mm) at 1 feature**. Xometry counted 3 threads, but the drawing has two M6
  clearance counterbores and one M5 tapped by hand across the slit. It was set to **1 thread**.
  The slit is in the model.
- **MK-19:** the face inside the O-ring groove is flat to 0.02 at **Ra 0.4 µm**, and the window
  seat's floor is flat to 0.02. Those went in as **Ra 16 µin (0.4 µm) at 1 location** and
  **±.0005″ (±0.013 mm) at 2 features**. That is the tightest band Xometry offers short of
  "tighter than ±.0005″" (a 0.026 mm band against the 0.02 mm flatness zone). The note states
  the flatness outright. Xometry read the four 3.4 mm M3 *clearance* holes as 4 threads, so
  threads were switched **off**.
- **MK-20c:** **black anodize** (Xometry set it from the drawing) and **2 threads** (the C-mount
  1-32 UN inside and out). The STEP is the plain ring, with no wedge face or threads modeled. The
  three wedge angles (1.67°, 3.39°, 2.34°, one wedge each) are only in the drawing and the note.
  **So the instant price is for three plain threaded rings, and a reviewer may re-price the
  wedge cuts.** For a firm price, model the three wedges as three parts.

**Correcting a thread count marks the part "1 Mismatch".** MK-19 and MK-22b both carry it
("Drawing Shows: 4" for MK-19). Xometry's own reviewer would see it before an order, and the
notes explain it.

## What a later run needs to quote all 76 pieces this way

- **The route.** The BYU network works: sign-in took 11 s with no check. `CLAUDE.md` allows the
  lab-Pi tunnel for Onshape only, and Sterling approved it for Xometry for this run. A later run
  needs the same OK, or a `CLAUDE.md` change, or Sterling's own machine (the same script, without
  the tunnel). A GitHub runner's own network does not get through.
- **Time per piece.** Browser time is short. Sign-in took 11 s. Upload to priced quote took
  about 1 min for three parts, mostly Xometry's geometry analysis. Configuration took 30-60 s a
  part, scripted. The whole three-piece run took 17 min, sign-in to sign-out, including finding
  the controls. For about 67 CNC pieces, expect roughly an hour of browser time. Reading each
  drawing for its callouts will take longer than that.
- **Per piece, before the run:** a piece-to-file map (STEP and PDF with the same base name; PR 368
  lists where they are). The FT-1 quantity, and the finish if not as-machined. The tightest
  tolerance band and how many features have it. Any roughness better than Ra 3.2 µm, and the
  **real thread count**, because Xometry counts clearance holes for screws as threads. A
  one-line note pointing to the drawing.
- **Parts the STEP doesn't fully show** (MK-20c's wedges, unmodeled threads) need either a
  modeled STEP or a note, and their instant price is a floor.
- **Export control.** Every new quote asks once. The script answers with the default **No**
  (EAR99) only when run with `--export-control-no`. Whoever runs it confirms that for the parts.
- **Batch size.** Three parts in one quote worked. The upload dialog has a "This is a large or
  assembly order" box, which was left unchecked. For 67 parts, split them into quotes of about
  10-20, one subsystem each, to keep each quote readable.
- **Nothing blocked the automation from the BYU network.** The two snags were the export-control
  step after **Start Instant Quote**, and the thread switch, which is a `role=switch` button whose
  label doesn't toggle it. Both are handled in
  [`xometry_quote.py`](../../../analysis/outsourcing/xometry/xometry_quote.py), which now has
  `signin`, `upload`, `configure`, `prices`, `signout` and `text`. Each step was run on
  2026-12-11 as a separate small script, and the file gathers them. It has not been run end to
  end in this form.

## First try (PR 368, earlier the same day): blocked from the GitHub runner's network

Each attempt used a fresh profile and clicked nothing on a challenge.

| UTC | Browser | What happened |
|---|---|---|
| 07:24-07:26 | Headless Chrome 158 | Reached `login.xometry.com/u/login/identifier`. The e-mail step ran a **Cloudflare Turnstile** check (`data-captcha-provider="auth0_v2"`) that never produced a token |
| 07:28 | Headed Chrome on Xvfb | `www.xometry.com` showed **"Failed to verify your browser. Code 11. Vercel Security Checkpoint."** |
| 07:33 | Headless Chrome | Waited 60 s at the e-mail step for a Turnstile token; none came, so it stopped without pressing **Continue** |

The same Chrome on the BYU network met neither check, and Auth0 didn't put a captcha on the
login page at all. Both checks weigh the network the browser comes from, and the runner sits in
a datacenter.

## Not done

- **MK-20c's wedge faces are not in the priced geometry** (plain-ring STEP). The price is for
  three threaded, anodized rings, and the three angles are only in the note and drawing.
- **No US-only price.** Manufacturing Origin stayed "Global".
- **Standard and Fastest prices at quantity 1** were not read for MK-19 with its final settings.
  Its volume table is for Least Expensive only.
- **The reason for the "Save 31-43 %" discounts** isn't given on the page.
- **`xometry_quote.py` has not been run end to end as one file.** Its steps ran as separate
  scripts with the same selectors.
