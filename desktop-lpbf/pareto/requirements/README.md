# Sterling's requirements as tests for the desktop LPBF Pareto front

> **Where this is used.** The synthesis (issue 294's Pareto ping) applies these tests to every front point in [`../front/requirements_check.py`](../front/requirements_check.py), with the results in [`../front/requirements.md`](../front/requirements.md) and [`../front/requirements.csv`](../front/requirements.csv). The smoke test at the end of this file is against the 12:00 front (`45d776f7`, 42 points), before the synthesis. [`splits_lpbf.md`](splits_lpbf.md) is the audit's note on which desktop LPBF branches haven't merged back.

Built 2026-12-12 (about 19:15 UTC) from `docs/requirements/` on `origin/claude/issue-401-20261212-0746` (PR 402, not
merged), commit `ceec512b`. The `source` column of `requirements_front.csv` gives `file:line` at that commit plus the
comment link the file gives. The wording of the six PR 294 pings most tests rest on was checked against the comments
themselves: the Pareto ping (7644314465), the lean ping (7643824017), the PRC lift (7626071357), the 120 V search
(7627057235), the laser spec (7625374645) and the video ping (7628442853, card limits and Gantt).

**Counts.** 129 rows: 110 current (two of them partly superseded, marked `partly:`) and 19 superseded. Current rows
by kind: 23 hard thresholds (7 of them full-machine rows applied only as carry-over checks), 15 goals,
17 preferences, 38 process rules, 11 open questions, 6 not machine-related. `open question` is a sixth `kind` added
to the five asked for: these are his unanswered questions, and each `test` says what changes if he answers one way.

**Row ids.** `R-` = fast track or both machines (desktop-lpbf.md); `FM-` = listed under the full machine (PR 266).
An FM row is a test on the front only where its `test` says so (FM-LASER-LEAD, FM-NO-INHOUSE-LASER, FM-EXPORT-2B910,
FM-FASTEST); the others say "not applied to the FT-1 front" and give a carry-over check. `A-` = atomizer.md,
`C-` = alloy-campaign.md, `P-` = proposals.md, `OQ-` = open questions.

## Test variables

Tests use these names. The front's own columns are from `desktop-lpbf/pareto/front/front.csv` at `45d776f7`.

| Variable | Values | Attribute | front.csv |
|---|---|---|---|
| `family` | `diy`, `commercial` | family | `family` (`diy` or a maker id) |
| `laser_id`, `laser_w` | id, rated W | laser id and power | `laser` |
| `laser_new_used`, `laser_returns` | `new`/`used`/`refurb`; return window or guarantee | new/used | laser row in `parts.csv` |
| `laser_country` | e.g. `US`, `DE`, `PRC` | country of manufacture | laser row |
| `laser_cooling`, `laser_mains` | `air`/`water`; `120V`/`208-240V` | cooling, mains | laser row |
| `chamber`, `o2_ppm` | `box` (100-1000), `cube` (< 100) | chamber | `chamber` |
| `bed`, `coupon`, `bars_per_build` | `d40`, `d25`, `t3`, `d40_then_t3`; `e8_subsize`, `mini_bar`, `cube` | bed | `bed` |
| `alsi10mg_in_window`, `alloys_printable` | bool; alloys with status | alloys printable | process run |
| `hopper` | `slot3_as_drawn`, `slit15`, `shutter`, `t3_hopper` | recoater/hopper | `powder` |
| `frame_hz` | first mode, full head, as fixed, worst mesh | frame first mode | `frame`: g3 43.1, g4b 55.4, welded 74.7 Hz |
| `shear_pa_max` | peak bed shear, worst mesh | gas shear | `t3_gas` and the CFD files |
| `route`, `byu_shop_h` | `outside`, `outside_rush`, `byu_shop`, `byu_shop_rush`; h | made-parts route | `route`, `byu_shop_h_expected` |
| `crew` | 1, 2 | crew | `crew` |
| `circuits` | `existing`, `new` | circuit plan | `circuits`: C and BORROW existing; A, A-PC, C2, D new |
| `monitoring`, `ports_fitted` | `deferred`, `full`; mounts, ports, cables in | monitoring | `monitoring` |
| `price_low`, `price_exp`, `price_high` | USD all-in | price | `price_*_usd` |
| `weeks_low`, `weeks_exp`, `weeks_high` | working weeks, Monday order to first coupons, holidays out | weeks | `weeks_*` |
| `safety_pass`, `safety_laser`, `safety_gas_o2`, `safety_powder`, `safety_elec` | bool, fail closed | safety gate | strict gate (front.csv holds passes only) |
| `byu_hours` | BYU-side work, h | BYU-side work hours | `byu_labor_h_expected`, `byu_shop_h_expected` |
| `orders[]` | vendor, `pay` (`card`/`po`), total with tax and shipping, month | vendors, card/PO | `bom/*.md` |

## Summary by kind

**Hard thresholds** (a fail takes the design off the front):

| Id | Test |
|---|---|
| R-SAFE-GATE, with -LASER, -GAS-O2, -POWDER, -ELEC | `safety_pass == True`, failing closed on anything unconfirmed: Class 1 enclosure of the Class 4 beam with a hardware interlock chain; chamber and room O2 monitoring; powder under argon with Class D; circuits loaded <= 80 % (16 A on 120 V 20 A) |
| R-SAFETY-KIT | eyewear rated at 1070 nm, a barrier over CB 154's strip doors and a do-not-enter sign, in the BOM and the price |
| A-INERT-CYL | <= 2 argon cylinders, not manifolded, no dewar, unless the industrial hygienist is asked (a task in the weeks) |
| R-WEEKS-6 | `weeks_exp <= 6` (report `weeks_high` too) |
| R-PRICE-35K | `price_exp < 35000`, all-in, facility work out (report `price_high` too) |
| R-BYU-ASSEMBLES | `route in {outside, outside_rush}`; BYU machining only minor |
| R-D40-OVERDOSE-FIX | Ø40 beds: `hopper in {slit15, shutter}`, never `slot3_as_drawn` |
| R-CLOSED-LOOP | `monitoring == 'full'` or (`deferred` and `ports_fitted`) |
| R-CARDS-POS | each card order <= $3,500 with tax and shipping, <= $10,000 a card a month; the rest on POs, with PO time in the weeks |
| R-SIEVE | hopper evidence at the 20-63 um cut |
| R-NO-GONOGO | a commercial point is a comparator, never a fallback |
| FM-NO-INHOUSE-LASER | the laser is bought (every design passes) |

**Goals** (scored or reported): R-WEEKS-3 (`weeks_exp <= 3`); "prints a real part" as R-PART-POWER
(`alsi10mg_in_window`), R-PART-GAS (`shear_pa_max <= 0.118` on every mesh) and R-PART-SPREAD (no flooding hopper);
R-FRAME-60HZ (`frame_hz >= 60`, not his number); A-KNOWN-GOOD and C-BASELINES (AlSi10Mg, Scalmalloy, Al5X1 or
Al-HS1 on the same machine); C-STRENGTH-GOAL (coupons that measure strength); C-PROCESS-DIMS (open process
parameters); R-EVEN-DOSING; FM-FASTEST; R-SHARED-UNIT; FM-RECORD, FM-SEALS and FM-DESIGN-PRIORITIES (carry-over).

**Preferences:** R-PRIORITY (safety, then real part, then weeks, then price: price gives first); R-LASER-DEFAULT
(120 V, 300 W YLR-300-AC on an existing CB 154 circuit unless shown wrong); R-COOLING (air); R-SPECIMEN (sub-size E8
bars; smaller only if absolutely necessary); R-E8-3BARS; R-SMALL-PLATES (keep Ø40 and Ø25); R-MADE-PARTS (OSH Cut,
SendCutSend, Xometry); R-H2D; R-STAGED; R-BOX-FAN; R-BUY-PRINTER and R-VENDOR-ASKS (commercial points); A-USED-SAFETY,
A-INERT-DISPENSING, A-EXPLOSION-VAC (safety kit new, powder moved under argon, explosion-proof cleanup).

**Process rules** define the numbers the tests read: R-ALLIN (what the price includes), R-FACILITY-APART (CB 154
work outside it), R-GANTT (the weeks clock runs from a Monday order to first coupons), R-OSHCUT-PICKUP (no transit),
R-USED-OK (used items need a return window and a fallback), R-REAL-VALIDATED, R-HONEST-STATUS, R-DONT-SKIMP,
R-OPEN-CONVERGED and R-DEM-FIDELITY (every number simulated, quoted or from a datasheet, or labeled estimate; threshold
tests on the worst mesh), R-LASER-RECORDS, R-LISTINGS, R-RECORD-OPTIONS, R-PUBLIC-PRICES, R-ROUND-500, R-QUOTES-ONLY,
R-NO-CONTACT, R-COMPETING-QUOTES, and the scope rules R-PARETO-FREES and R-STUDY-BINDS.

**Open questions:** OQ-PURGE-O2, OQ-FT0-FT1V, OQ-35K-COVERS, OQ-120V-CIRCUIT, OQ-CHILLED-WATER, OQ-COMMERCIAL,
OQ-EXPORT, OQ-DAY0, OQ-SELLER-QS, OQ-GATED-SITES, OQ-CONFIG-PICK.

**Not machine-related:** the YouTube and video rules (R-YOUTUBE, R-OLD-UPLOADS, R-CHARTS-SOURCED, R-NAME-MACHINE),
R-FT-FIRST, C-PAPER-DEADLINE (Feb 28, 2027, context only).

## Conflicts and supersessions

1. **PRC-made parts.** Excluded on Dec 9 ("Used is fine, no PRC"; "Yes, no PRC optics/control", applied to FT-1 on
   Dec 11). Lifted on Dec 11 at 15:48 UTC ("Prc parts can be considered"), and restated 35 minutes later: "PRC-made
   units are allowed now; record the country". So no design is excluded for its origin, but every part's country is
   recorded. Two stale "no PRC-made laser, new or used" lines remain on the fast-track branch
   (`fast-track/README.md:609`, `day0/README.md:152` at `45d776f7`). The strict gate failing lasers whose interlock
   input isn't documented is an evidence gap, not an origin rule.
2. **120 V and the laser.** The used 400 W IPG (Dec 9) lost its listing. Then came a 400 or 500 W replacement on
   "single-phase 200-240 V at about 10 A, or 120 V" (Dec 11, 15:28), a 120 V search to avoid a new 208/240 V circuit
   (Dec 11, 16:23) and the cheapest passing unit, 200 W included (lean ping, Dec 12, 03:52). The Pareto ping (Dec 12,
   04:22) set the default: the 120 V, 300 W YLR-300-AC on CB 154's existing circuit "unless the work shows that's
   wrong" (his words: "probably assume the 120V option (300 W?) since that's what's currently available in CB 154").
   Three tensions:
   - CB 154's six 120 V circuits are all assigned (OQ-120V-CIRCUIT).
   - His own "10-12 week lead time" for a new laser (Nov 18), and the study's 55-75 working days for a new
     YLR-300-AC, both overrun the 6-week threshold.
   - All 42 front points use L1 or L1c, not the default, so the synthesis has to give the evidence that overrides it.
3. **Weeks.** "3-6 weeks from start to finish" (Nov 26), then "within 3 weeks" (Dec 11), then "goal 3 weeks,
   threshold 6, not counting holidays" (Dec 12). The clock runs from a Monday order to first coupons (R-GANTT).
   Ø40-first designs reach E8 bars only after their first-print date.
4. **Price, $35,000.**
   - The history: "calendar time is the constraint, not money" (Dec 11, Claude's wording), then "$35,000 or less at
     the expected prices", all-in (lean ping), then "goal under $35,000; treat it as a threshold", ranked fourth
     (Pareto ping, 30 minutes later). The Genesis proposal had budgeted "a desktop LPBF (about $40,000)" (Apr 2026).
   - What it covers is open (OQ-35K-COVERS): the lean FT-1 came to about $48,500 all-in, and reached $35,000 only with
     about 255 h of labor uncharged and a tax-exempt buyer. Rerun on 2026-12-13 with the lines merged on 2026-12-12
     (#412's safety kit, as trimmed for a sealed Class 1 machine; #408's table; #409's bench and fixturing), it is
     about $58,500, and its seven cuts reach $41,400 ([`../../fast-track/lean/README.md`](../../fast-track/lean/README.md)).
   - The price definition doesn't match. R-FACILITY-APART keeps CB 154 work (circuit, exhaust, argon plumbing, LSO,
     EHS) out of the all-in total, but the study's evaluator adds circuit work, the exhaust run and the field
     evaluation to every price.
   - So report `price_exp` with and without the facility lines, the labor line and sales tax.
   - Price ranks last, so it is the threshold to give if nothing safe meets both.
5. **BYU shop vs "BYU only assembles".** The lean ping (03:52) costed BYU shop time at $65/h as a variant. The Pareto
   ping (04:22) limits BYU to "assembly, installation and at most minor machining". 'Minor' has no number.
6. **Build or buy.** On Dec 9 he said "No go/no-go" and "We build our own machines; drop the commercial-unit
   fallback". The study's approved plan (issue 393) still prices commercial machines as points, and whether buying is
   live is unanswered (OQ-COMMERCIAL). Commercial points are comparators, never a fallback (R-NO-GONOGO).
7. **Beds and specimens.** "Ø40 and 15 mm builds enough?" (README Q8, Nov 27, never answered), then sub-size E8, three
   a build, and the T3 hardware ordered now (Dec 9), then the Ø40 bed only with T3 later (lean ping), then "Tensile
   specimens if possible; smaller than sub-size only if absolutely necessary", with the plate size free (Pareto ping).
   Ø25 (cubes only) can't give the campaign's strength data.
8. **Oxygen and argon.**
   - Two questions from Nov 26 are unanswered: is a purge-only 100-1000 ppm chamber acceptable for the first coupons
     (OQ-PURGE-O2), and should the build go straight to FT-1V if below 100 ppm is required (OQ-FT0-FT1V)? A "no"
     removes every box design.
   - The CB 154 booth rule allows at most two cylinders, not manifolded, no dewar, without the industrial hygienist
     (A-INERT-CYL, set for the atomizer). A flow purge at 86 L/min uses about 15 m3 a build, more than one standard
     cylinder (estimate). Check whether the rule covers the machine's spot.
9. **Monitoring.** "Open-loop" (Dec 5) became "closed-loop capable" (Dec 9). FT-1 may defer the monitoring set but
   fits its mounts, ports and cables now (Dec 12). Closed-loop sensors meet ECCN 2B910's elements, and the
   export-control question is his to send before coaxial sensors are ordered. So `monitoring == 'full'` carries an
   approval step that deferring avoids.
10. **Powder handling.**
    - The full machine moves powder by robot, "not a person" (Dec 9), but every FT-1 design has a person loading
      powder in a glove bag or glovebox.
    - The lean all-in price names "the glovebox", while the study holds a glove bag as its default.
    - On the atomizer side he prefers the whole dispensing process under argon, in a glovebox with an interlock; he
      picked the Terra Series 100 and it hasn't been bought.
11. **The 60 Hz frame target isn't his.** It is the fast-track README's design minimum (Q9, Nov 28), never answered.
    His own asks are FEA ("Don't skimp") and fixturing (issue 409). R-FRAME-60HZ is therefore a goal.
12. **Alloys.** AlSi10Mg is anchored twice: the atomizer's "known-good alloys first", and the campaign's baselines
    printed "on the same machine". 316L is in no requirement file. It appears only in the 120 V ping's body (Claude's
    elaboration of a one-line prompt) and as the M2 pilot's control, so report it as an estimate, not a requirement.
13. **Quotes.** The atomizer rule "Don't request quotes or order anything" (Oct) differs from the fast track's
    "instant quotes yes, never checkout" (Dec 11-12). They cover different projects; the fast track follows the later
    one. Nothing is ever bought by a run.
14. **YouTube.** "Unlisted for me to review" (Oct 3) became public by default (Nov 19), then "public without notifying
    if it's a major change and unlisted if it's more of a trivial or partial change" (Nov 27). Videos are never
    private and never deleted; a replaced version goes private, and Sterling does that.

## Bears on the front, but the listed attributes can't test it

These need the design's BOM, laser record or plan, not its attributes:

| Requirement | What it needs |
|---|---|
| R-SAFETY-KIT, A-CLASS-D, A-USED-SAFETY | the safety BOM lines, and whether each is new |
| A-INERT-CYL | cylinder count and argon use a build |
| R-CANTILEVER, R-FIXTURED | the enclosure FEA, and how the machine is fixed to its table and the room |
| R-CLOSED-LOOP | `ports_fitted`, from the BOM and CAD |
| R-USED-OK | `laser_returns` |
| R-CARDS-POS | order totals per card per month |
| R-COMPETING-QUOTES | the number of quotes for each item |
| R-LASER-RECORDS | interlock input, M2, back-reflection protection |
| C-PROCESS-DIMS, R-VENDOR-ASKS, R-BUY-PRINTER | for commercial machines: open parameters, programmatic control, build length |
| R-SMALL-PLATES | for commercial machines: a reduction kit |
| C-PROVENANCE | per-build logging |
| R-SIEVE, R-QUAL-SPEC | the PSD behind the DEM, and the powder spec |
| R-REAL-VALIDATED, R-HONEST-STATUS | a status label on every number |
| R-FACILITY-PRIVATE | where each facility cost comes from |
| OQ-DAY0 | who sends each approval |
| R-SHARED-UNIT | external use, a use goal |

**Crew** has no requirement of its own: it acts only through `weeks_exp` and the labor line in the price.

## Which requirements each attribute can fail

Current rows with a real test only (superseded, not-machine and no-test rows left out). Generated from the CSV.

| Attribute | Hard thresholds it can fail | Goals and preferences it can miss | Process rules (evidence) | Open questions that could flip it |
|---|---|---|---|---|
| family | R-SAFE-LASER, R-NO-GONOGO | C-BASELINES, C-PROCESS-DIMS, R-SMALL-PLATES, R-BUY-PRINTER, R-VENDOR-ASKS | R-PUBLISHED-FIRST, R-VET-MAKER | OQ-COMMERCIAL |
| laser | R-SAFE-LASER, FM-NO-INHOUSE-LASER | R-PART-POWER, R-LASER-DEFAULT | R-LASER-RECORDS | OQ-SELLER-QS |
| laser new/used | - | A-USED-SAFETY | R-USED-OK, FM-LASER-LEAD, R-LASER-RECORDS, R-LISTINGS | - |
| laser country | - | - | R-LASER-RECORDS, R-PRC-ALLOWED | - |
| laser cooling | - | R-COOLING | R-LASER-RECORDS | OQ-CHILLED-WATER |
| laser mains | R-SAFE-ELEC | R-LASER-DEFAULT, R-VENDOR-ASKS | R-LASER-RECORDS | OQ-SELLER-QS, OQ-120V-CIRCUIT |
| chamber | R-SAFE-GAS-O2, A-INERT-CYL | R-PART-GAS, R-STAGED, R-BOX-FAN | - | OQ-FT0-FT1V, OQ-PURGE-O2 |
| bed | R-D40-OVERDOSE-FIX | C-STRENGTH-GOAL, R-SPECIMEN, R-E8-3BARS, R-SMALL-PLATES, R-STAGED, R-BUY-PRINTER | - | - |
| alloys printable | R-SIEVE | R-PART-POWER, A-KNOWN-GOOD, C-BASELINES, C-STRENGTH-GOAL | R-REAL-VALIDATED, R-DONT-SKIMP, R-HONEST-STATUS | - |
| recoater/hopper | R-SAFE-POWDER, R-D40-OVERDOSE-FIX, R-SIEVE | R-PART-SPREAD, R-EVEN-DOSING | R-REAL-VALIDATED, R-DONT-SKIMP, R-DEM-FIDELITY | - |
| frame first mode | - | R-FRAME-60HZ | R-FIXTURED, R-REAL-VALIDATED, R-DONT-SKIMP, R-OPEN-CONVERGED, R-HONEST-STATUS | - |
| gas shear | - | R-PART-GAS | R-REAL-VALIDATED, R-DONT-SKIMP, R-OPEN-CONVERGED, R-HONEST-STATUS | - |
| made-parts route | R-BYU-ASSEMBLES | FM-FASTEST, R-MADE-PARTS, R-H2D | R-OSHCUT-PICKUP, R-RECORD-OPTIONS, R-DONT-SKIMP | OQ-GATED-SITES |
| crew | - | - | - | OQ-DAY0 |
| circuit plan | R-SAFE-ELEC | R-LASER-DEFAULT, R-COOLING, R-VENDOR-ASKS | R-FACILITY-APART, R-FACILITY-PRIVATE | OQ-120V-CIRCUIT, OQ-CHILLED-WATER |
| monitoring | R-CLOSED-LOOP | C-PROCESS-DIMS | C-PROVENANCE, FM-EXPORT-2B910 | OQ-EXPORT |
| price all-in | R-SAFETY-KIT, R-PRICE-35K | A-INERT-DISPENSING, R-PRIORITY, R-COOLING, R-H2D | A-CLASS-D, R-USED-OK, R-ALLIN, R-FACILITY-APART, R-ROUND-500, R-PUBLIC-PRICES, R-RECORD-OPTIONS, R-REAL-VALIDATED, R-FACILITY-PRIVATE | OQ-CHILLED-WATER, OQ-35K-COVERS |
| weeks to first print | A-INERT-CYL, R-WEEKS-6, R-CARDS-POS | R-WEEKS-3, FM-FASTEST, R-PRIORITY, R-COOLING | R-SAFE-APPROVALS, R-GANTT, R-OSHCUT-PICKUP, R-USED-OK, FM-LASER-LEAD, R-RECORD-OPTIONS, R-REAL-VALIDATED | OQ-DAY0, OQ-EXPORT |
| safety gate | R-SAFE-GATE, R-SAFE-LASER, R-SAFE-GAS-O2, R-SAFE-POWDER, R-SAFE-ELEC, R-SAFETY-KIT, A-INERT-CYL | A-USED-SAFETY, A-INERT-DISPENSING, A-EXPLOSION-VAC, R-PRIORITY | R-SAFE-APPROVALS, A-CLASS-D, R-CANTILEVER, R-FIXTURED, R-LASER-RECORDS | - |
| BYU-side work hours | R-BYU-ASSEMBLES | - | R-ALLIN, R-EACH-POINT | OQ-35K-COVERS |
| vendors (card/PO) | R-CARDS-POS | R-MADE-PARTS | R-PUBLIC-PRICES, R-PRC-ALLOWED, FM-EXPORT-2B910, R-NO-CONTACT, R-QUOTES-ONLY, R-COMPETING-QUOTES, R-LISTINGS, R-EACH-POINT | OQ-SELLER-QS, OQ-GATED-SITES |

## Smoke test against front.csv (45d776f7, 42 points)

The front uses the strict gate, so every point passes R-SAFE-GATE by construction, and all 42 are DIY. Against the
other tests:

| Test | Result |
|---|---|
| R-PRICE-35K | 0 of 42 pass; the lowest expected price is about $58,500 |
| R-WEEKS-6 | 4 of 42 pass at the expected value, 0 at the high end |
| R-WEEKS-3 | 0 of 42 pass |
| Both thresholds together | 0 of 42 pass |
| R-BYU-ASSEMBLES | 21 of 42 fail (route `byu_shop`, up to 42 shop hours) |
| R-D40-OVERDOSE-FIX | 5 of 42 fail (`slot3_as_drawn`) |
| R-LASER-DEFAULT | 0 of 42 use the default (41 use L1, 1 uses L1c) |
| R-FRAME-60HZ | 27 of 42 fall short (g3 at 43.1 Hz, g4b at 55.4 Hz) |
| R-SPECIMEN | 22 of 42 make sub-size E8 bars |
| OQ-PURGE-O2 | all 42 are box designs |
| R-CLOSED-LOOP | all 42 defer monitoring, so each needs `ports_fitted` checked in its BOM |

## Left out

- Run mechanics: six-hour plans, branches and pushes, the token re-mint, foreground waits, the Pi rig and bot checks,
  Edison, fidelity levels, animation and slide rules, and Xometry's EAR99 answer.
- LPBF access: the Crabtree M2, the Utah MIDI, the M2 insert and the M2 pilot.
- The full machine's layout: height, the VLM tray, the Modula bay, the robots, multi-laser and the logos.
- Atomizer operations, and proposal and paper items other than those cited.
