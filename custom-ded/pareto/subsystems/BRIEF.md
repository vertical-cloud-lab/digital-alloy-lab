# Brief for the six CuDED-1 subsystem Pareto studies (issue 522)

You are one of six parallel sub-agents in one GitHub Actions session (issue 522 of the public repo
`vertical-cloud-lab/digital-alloy-lab`, started 2026-12-17 03:58 UTC). Each of you owns one subsystem of CuDED-1, the
copper directed-energy-deposition (DED) machine designed in issue 469 / PR 471. Read this whole brief before you start.

## 1. The ask (from the issue, verbatim in substance)

> Each study reads `custom-ded/fast-track/options.csv` and writes its own
> `custom-ded/pareto/subsystems/<subsystem>/options.csv` in the same columns, with a short README that says which
> option wins and why. [...] Each study confirms or refutes the fast track's assumption for its subsystem
> (`custom-ded/fast-track/README.md`) with live prices and lead times, read through the Pi rig where the runner is
> blocked. [...] Don't edit `custom-ded/fast-track/` or `bom.csv` yourself; list proposed BOM changes in your README
> for the integration step.

The lead session (not you) merges the six studies and writes the roll-up `custom-ded/pareto/subsystems/README.md`:
what changes in CuDED-1's pick and its expected cost. Make that easy (section 4, `pick.json`).

## 2. Where you work (strict)

- Your git worktree is `/tmp/wt/<subsystem>` on local branch `sub/<subsystem>`. Work ONLY there, with absolute paths.
  Never touch `/home/runner/work/digital-alloy-lab/digital-alloy-lab` (the lead's checkout) or another worktree.
- Write ONLY inside `/tmp/wt/<subsystem>/custom-ded/pareto/subsystems/<subsystem>/`. Do not edit any other file in
  the repo (not `fast-track/`, not `design/bom.csv`, not `check_all.py`/`check_all.md`, not `requirements.csv`, not
  the CAD). Anything you'd change elsewhere goes in your README as a proposal.
- Commit in your worktree after each finished piece:
  `git -C /tmp/wt/<subsystem> add custom-ded/pareto/subsystems/<subsystem>` then
  `git -C /tmp/wt/<subsystem> commit -m "custom-ded: <subsystem> Pareto: <what> (#522)" -m "<the attribution trailer>"`.
  Never push, merge, rebase, reset or change branches; the lead merges your branch.
- After each checkpoint commit (section 6), call SendMessage with `to: "main"` and a first line
  "<subsystem> checkpoint N committed: <short sha>", then 2-4 lines of what it says. Keep working afterwards.
- Read-only context you can use: everything under `custom-ded/` in your worktree; PR 294's aluminum LPBF material
  with `git -C /tmp/wt/<subsystem> show be8d2944:<path>` (for example `desktop-lpbf/pareto/controls/README.md`,
  `desktop-lpbf/pareto/chamber/README.md`, `desktop-lpbf/pareto/README.md`, `desktop-lpbf/fast-track/day0/cb154-facility.md`).
  Do not edit that branch.

## 3. Context to read first (about 15 minutes, no more)

- `custom-ded/README.md` (the answer and CuDED-1), `custom-ded/decisions.md` (11 open decisions).
- `custom-ded/fast-track/README.md`: section 1 (answer), the goal 3 pick and its order list (section 3), section 4
  (risks), section 5 (how the model works: gates, cost, weeks, risk multipliers), section 7 (what is an estimate).
- `custom-ded/fast-track/options.csv` (70 rows, 18 columns) and `custom-ded/pareto/README.md` (per-area notes).
- `custom-ded/design/architecture.md`, `custom-ded/design/bom.csv` (75 lines) and the price audit
  `custom-ded/design/audit/README.md`, `bom_audited.csv`, `totals-audited.md` (which sellers blocked what).
- `custom-ded/survey/component-prices.csv`, `custom-ded/survey/used-market.csv`, `custom-ded/survey/systems.md`
  (prior price reads and failure modes; reuse a prior read only with its original date, and re-read it live if
  you can).
- Your subsystem's own pointers in your prompt.

CuDED-1 in the fast-track model is `IR1000/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400`: about $73,500 expected
($41,500-153,500), of which $57,500 is the machine with 10 % contingency and $16,000 facility work and approvals,
first wall 22.3 weeks, risk 0.36. The goal 3 pick is the same with an 800 W air-cooled source and a torch radiator
(`IR800AC/.../RAD/...`), about $68,000. The audited BOM is $25,000 / $54,500 / $171,500 (machine, first month, 10 %
contingency). CB 154's power: 1PA-3,5 is 3.3 kW continuous (if free); a new 208 V 40 A circuit gives 6.66 kW; the
atomizer-transformer panel (interlocked) gives up to 7.6 kVA on one 231 V phase.

## 4. What you deliver (in `custom-ded/pareto/subsystems/<subsystem>/`)

1. **`options.csv`** with exactly these 18 columns in this order (the fast track's):
   `option_id,area,label,cost_low,cost_expected,cost_high,lead_weeks_low,lead_weeks_expected,lead_weeks_high,build_hours,wall_kw,compat,function_metrics,safety_pass,status,source_url,read_utc,notes`
   - Include the fast track's own rows for your subsystem, **re-read live**, under their original `option_id` and
     with the same `compat` and `function_metrics` keys, so the lead can drop them into a scratch copy of the fast
     track and re-run `pareto.py`. Put the fast track's original numbers in `notes` ("fast track had $X/$Y/$Z, N
     weeks") when you change them.
   - Add the new options your study finds, with new ids in the same style (prefix by area: H- heat source, F- feed,
     D- head, M- motion, E- enclosure, C- cooling, S- safety, P- preheat, X- derived lines; for areas the fast track
     doesn't have, use `area=monitoring` with prefix Q-, or `area=controls` with prefix K-).
   - `cost_*` in USD for the whole option as installed: list price plus shipping, and for imports the duty (state
     the rate you assume, as an estimate). Exact prices stay exact in the CSV.
   - `lead_weeks_*`: order to arrival. Use the seller's stated lead or shipping time where shown; otherwise label it
     an estimate in `status`.
   - `function_metrics`: JSON. Keep the fast track's keys for its areas; add the metrics your study ranks on (for
     example `heel_g`, `response_s`, `p_max_w`, `o2_ppm`, `argon_m3_per_h`, `payload_kg`, `repeatability_um`,
     `trip_ms`, `pl`).
   - `status`: `listing`, `listing (via lab Pi)`, `used listing`, `catalog`, `data sheet`, `quote only`,
     `estimate`, or combinations like `listing (low, expected); estimate (high)`.
   - `source_url`: every URL you used for the row, each with the item, price and read date in parentheses, as in
     the fast track's rows. Repo paths for model results.
   - `read_utc`: `2026-12-17 HH:MM UTC` for live reads this session; the original date for reused reads.
2. **`README.md`**, short (aim for 80-200 lines), in this order:
   - **Answer first:** which option wins for CuDED-1 and why, in 3-6 bullets, and the runner-up.
   - **The fast track's assumption, confirmed or refuted:** what it assumed (option ids, cost, lead, function) and
     what the live reads say, with numbers and links. Say plainly: confirmed, refuted, or partly.
   - **The options table** (cost expected (low-high), lead, function metrics, status), and your small front (below).
   - **Proposed BOM changes** for the integration step, as a table: BOM line (or "new"), what changes, old, new,
     source. Do not edit `bom.csv`.
   - **Open questions** for Sterling, for Facilities/LSO/EHS, and for the other children (11 other sessions are
     editing `custom-ded/` in parallel: the facility check, the Mines/Utah trial, back reflection, the six CAD
     reconstructions, the build plan, the video).
   - **Done / not done**, each "not done" with the command or step that resumes it.
   - **Reads:** how many pages were read and how (plain fetch, WebSearch, the lab Pi), and what stayed blocked.
3. **`reads.csv`**: one row per live read: `utc,url,method,what,result` (method: `webfetch`, `websearch`, `curl`,
   `pi-browser`, `pi-plain`; result: `ok`, `blocked`, `bot-check`, `no price`, ...).
4. **A small Pareto front**: a script (`front.py`, Python 3, pandas/numpy/matplotlib are installed) that reads your
   `options.csv`, scores the options on 3-5 objectives that matter for your subsystem (always expected cost and
   expected lead weeks, plus function and risk measures you define and justify in the README), applies hard gates
   (safety, CB 154 power, fit with CuDED-1), and writes `out/front.csv` and one figure `out/front.png` (follow the
   `dataviz` skill's advice if you can load it: plain labeled axes, no chartjunk, colorblind-safe colors). Keep it
   simple and deterministic; it must run in under a minute.
5. **`pick.json`**, machine-readable, for the lead's roll-up:
   ```json
   {"subsystem": "<subsystem>",
    "fast_track_assumption": {"rows": ["..."], "cost_expected": 0, "lead_weeks_expected": 0, "summary": "..."},
    "verdict": "confirmed | partly confirmed | refuted", "verdict_why": "...",
    "pick": {"rows": ["..."], "cost_low": 0, "cost_expected": 0, "cost_high": 0, "lead_weeks_expected": 0, "why": "..."},
    "runner_up": {"rows": ["..."], "cost_expected": 0, "why": "..."},
    "delta_vs_fast_track_expected_usd": 0,
    "replaces_fast_track_rows": {"<fast-track option_id>": "<your option_id>"},
    "adds_rows": ["<option_id of a line the fast track lacks but CuDED-1 needs>"],
    "bom_changes": [{"line": "L01", "change": "...", "old": "...", "new": "...", "source": "..."}],
    "open_questions": ["..."]}
   ```

## 5. Rules (the repo is public; these are not optional)

- **Every number needs a source link, a model in the repo, or the label "estimate".**
- **Prices:** in README prose, round prices over $1,000 to the nearest $500 ("about $4,500"); table rows and CSVs keep
  exact prices. **US spelling** everywhere (color, aluminum, modeling, fiber, center, gray, liter, meter, analyze).
- **Public-repo rules (CLAUDE.md):** never write names of individual staff at companies or national labs (use their
  role), personal phone numbers, e-mail addresses or home addresses, quotes or rates from a named partner, license
  terms, or credentials. Public list prices from public web pages are fine. Don't request quotes or contact anyone.
  Don't commit vendor PDFs or third-party files (link them).
- **Lint before each commit:** `python3 /tmp/dal-tools/lint.py /tmp/wt/<subsystem>/custom-ded/pareto/subsystems/<subsystem>`
  must report 0 / 0 / 0.
- **Never print a token, password, hostname or IP.** Don't run `env`, `printenv` or `tailscale status`.

## 6. Reading prices live

1. Try the plain way first: `WebFetch`, or `curl -sL -A "<desktop UA>"` for JSON endpoints (Shopify stores answer
   `/products/<handle>.js`; many US distributors render prices in HTML). Use `WebSearch` sparingly (the quota is
   shared by six agents and ran out in the previous run): at most about 20 searches each, and prefer a seller's own
   search URL.
2. **If the runner is blocked** (403, a bot page, an empty script-rendered page), read the page through the lab Pi
   with the shared tool, which queues reads one at a time:
   `python3 /tmp/dal-tools/pi_fetch.py "<url>" --who <subsystem> [--wait 8] [--html]`
   It saves the page text under `/tmp/dal-rig/pages/` and prints the path; read that file. `--plain` does a plain
   curl through the tunnel. Exit 4 means a bot check (captcha, Cloudflare, Turnstile, slider): it saved one
   screenshot; **do not retry that site** this session, note it as blocked. Known results this morning: Alibaba
   product pages load through the Pi; eBay answers 403 through the Pi and from the runner; Made-in-China shows a
   Cloudflare check through the Pi; Amazon says automated access violates its terms, so never use Amazon.
   **Never start, stop or restart the rig yourself** (`rig.sh`), never sign in anywhere, never fill a form other than
   a site search passed in the URL, never add to a cart. Public product and search pages only.
3. Alibaba/AliExpress listings are often reused for different products: check that the page's title and attributes
   match the item before taking its price. Record quantity-break prices as listed.
4. Log every read in your `reads.csv`.

## 7. Heavy jobs

The runner has 4 vCPUs shared by six agents. Any simulation or model run that takes more than about 20 seconds
(the stream-gas or purge sims, the melt-pool models, CAD checks, the fast track's `pareto.py`) must go through the
shared two-slot queue: `python3 /tmp/dal-tools/heavy.py -- <command>`. Run model scripts from copies inside your own
folder or with output paths inside your folder; never let a script rewrite files outside your folder (several of the
repo's scripts write their own `out/` or a README: copy the script into your folder or into `/tmp` first, and check
what it writes before running it). Use `python3 -c "import time; time.sleep(N)"` if you must wait; the shell `sleep`
builtin is blocked, and don't use `run_in_background` or Monitor.

## 8. Timeline (UTC, 2026-12-17)

- **By 05:30: checkpoint 1.** A complete first pass: `options.csv` with every option (live reads for the leading
  options at least), the README with the verdict on the fast track's assumption, `pick.json`, `reads.csv`. Lint,
  commit, SendMessage.
- **By 07:00: checkpoint 2.** The study complete: `front.py` with `out/front.csv` and `out/front.png`, more live
  reads (aim to re-read every fast-track row of your subsystem and every option on your front), the BOM proposals,
  the open questions. Lint, commit, SendMessage.
- **07:00-08:15: extensions** (your prompt lists them). Commit after each.
- **08:20 hard stop:** final lint and commit, then end with a reply of at most 15 lines: the pick, the verdict, the
  change in expected cost against the fast track, the commit sha, and what is not done.
- Check the time with `date -u` now and then. If the lead sends you a message (for example a follow-up from the
  issue), fold it in.
