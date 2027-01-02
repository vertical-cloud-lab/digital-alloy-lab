# How the lab's last two instruments were developed, and how this study copies it

One page, written 2026-12-16 at the start of the issue 469 run, from issue 260, PRs 266 and 294 with their
children (desktop LPBF, this repo), and issues 9, 17–26, PRs 27–38 of
[`vertical-cloud-lab/autonomous-cnt-growth`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth).

## The pattern

Both machines went through the same five stages:

1. **A one-line ask.**
2. **A full design that tries everything.**
3. **A pivot to the cheapest machine that works.**
4. **Parallel children that each own one subsystem's paths.**
5. **An integration pass that merges the branches and re-runs every check.**

Sterling's comments, a recorded student chat and timestamped YouTube comments then became the next pings. Every
number carries a source link, a model or the label "estimate". Each README opens with the answer and ends with
"not done" and "how to re-run".

## Desktop LPBF (issue 260 → PR 266 → PR 294)

- **The first run (2026-11-13).** It found a gantry 10–30× too slow for LPBF, so the design moved to a galvo
  scanner. It also wrote a $21k–96k BOM.
- **PR 266 (the full machine): about 10 rounds over a month.** Each round worked through the previous round's
  "not done" list. Open choices went into one `decisions.md`, which Sterling answered on 12-09.
- **PR 294 (the fast track).** Sterling asked for "a working product in 3–6 weeks". The full design couldn't do
  it: a new laser takes 12–15 weeks to arrive, and the made parts need 287 shop hours. So the fast track picked
  used parts and stock enclosures.
- **Gates.**
  - Each bought part is graded A–D for CAD fidelity in `FIDELITY.md`, and vendor files are recorded by URL and
    sha256.
  - Exact-boolean and python-fcl clash and motion sweeps run in every machine state.
  - A safety gate fails closed.
  - Live prices were read through the lab Pi, with read times.
  - Used-market searches.
  - A requirements audit: 828 requirements, each linked to where Sterling asked for it.
- **Children.**
  - Six reconstruction children ran in parallel (348–353), then one integration pass (363/364).
  - The super-Claude workflow then ran nine subsystem Pareto studies (386–394) with a shared `options.csv`
    format. The pick was $75,500 all-in, with first tensile bars at 6.7 weeks.
  - Then came a $35k study (435), reliability (448), the 200 W study (450) and back reflection (451).
- **CB 154 checks.** These found the binding facility facts:
  - about 8 kVA spare on the atomizer's 30 kVA transformer, with no panel on that side to take a circuit from;
  - every 120 V circuit already assigned;
  - building chilled water through a brazed-plate heat exchanger;
  - argon O₂-depletion limits.
- **Videos.**
  - PyVista renders offscreen, checked by a visibility rule before they render.
  - Narrated cuts with Kokoro TTS and a Whisper round-trip check.
  - Uploaded to YouTube.

## CNT growth instrument (issue 9 → issues 17–26 → PRs 27–36 → PR 38)

- **Kickoff.** One kickoff fanned out to **ten children**, each on its own issue and PR. Each got a shared
  "context for every child" block and its own paths and `bom.csv`. The rules: add new files rather than rewrite
  shared ones, and note cross-task needs as open questions.
- **Integration (PR 38).** It merged 11 branches in dependency order. The real work was consolidation:
  - one de-duplicated list of questions, risks and decisions;
  - a BOM roll-up;
  - an interface check;
  - a collision-checked assembly animation;
  - `check_all.py`, passing 36 of 36 checks.
- **Later waves.**
  - A CAD fidelity gate with numeric tolerances against the makers' STEP files.
  - Vendor CAD fetched through the Pi.
  - A BOM audit with live prices: plain fetch, headed Chrome, then the Pi for blocked sites.
  - Used-market sourcing.
  - A simulation wave in which every run had to show convergence and validation, and name the decision it
    affects.
  - A SimPy digital twin of a year of experiments.
  - Narrated status videos for the PIs.

## What went wrong, and the guard this run adds

| What went wrong before | Guard in this run |
|---|---|
| "There's a free circuit" claims were refuted late (LPBF) | The power budget is a gate from the first hour: every configuration is checked against one 20 A two-pole circuit (`design/power_budget.py`) |
| Back-reflection study corrected in 7 places (LPBF); damage cases were copper | Back reflection is in the first wave (`survey/physics.md`, `safety/`) |
| Edison returned 402/403, credits ran out | Queries committed in `edison/`; literature done by hand |
| Pushes landed on the wrong branch | Push only `git push origin HEAD:claude/custom-ded-cu-20261216` |
| Runner out of memory | At most 2 heavy jobs, about 3 GB caps |
| Used listings ended before purchase | Used-market rows carry the date seen; the BOM prices new parts as the baseline |

## How this run maps onto that process

| Stage in LPBF/CNT | This run |
|---|---|
| Kickoff fan-out with a shared context block, one owner per path | Wave 1: seven workers in their own worktrees (`survey/`, `sim/meltpool/`, `routes/`, `lab-fit/`, `safety/`, `design/`, `cad/`) |
| Full design, then the cheapest machine that works | `design/` (CuDED-1), then `fast-track/` with a Pareto over cost, weeks, density and risk |
| Fidelity grades, clash, motion and reach sweeps | `cad/FIDELITY.md`, `cad/checks.py` |
| Live prices and used market | `design/bom.csv`, `design/used-market.csv`, `survey/component-prices.csv` |
| Simulation wave with validation; cluster specs not run | `sim/` and `sim/cluster/` |
| Integration with one list of decisions and questions, re-running every check | `decisions.md`, `check_all.py`, this folder's README |
| Text-free and narrated videos | `media/` (text-free; the narrated cut is a drafted ping) |
| Children like 348–353 and 386–394 | `pings/` (drafted, not posted) |
