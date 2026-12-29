# FT-1 design fixes from the Dec 26 audits: what changed, how it was checked, what is still open

The eight audits (issues 660 to 667) list about 350 findings. This page covers the ones that need no measurement
and no decision. Each was confirmed at its source before it was changed. A fix to a file on this branch is made
here; a fix to a file that lives on another open PR is a patch under [`patches/`](patches/README.md), made and
tested against that PR's head, because this run does not push to other PRs' branches.

Findings that wait on a number are on the [measuring sheet](measuring-sheet.md); those that wait on a choice are on
the [decisions page](decisions.md); order-list changes are in [`shop/jan4-final/`](../../shop/jan4-final/README.md).

## 1. Fixed on this branch

| Finding | What was wrong | What changed | Check, before and after |
|---|---|---|---|
| Stop time on the Laser Safety Officer's sheet (audit 1 E-01; audit 5 F1) | The sheet gave 20 ms and 8 J, which is the safety relay alone | [`day0/lso_numbers.py`](../../day0/lso_numbers.py), [`lso-numbers.md`](../../day0/lso-numbers.md): up to 515 ms (206 J) from the makers' figures, 15 ms for the relay and 500 ms for the laser; up to 1,015 ms (406 J) with one of the laser's two channels failed; a row "measured on this laser: ___ ms" that fills in from `T_STOP_MEASURED_MS` (measuring sheet row S1); the scan controller's 20 µs gate marked "not a safety function" | The script runs and rewrites the sheet. IPG's 500 ms is a typical figure for the 24-pin interface, so the sheet calls both numbers makers' bounds until the time is measured |
| Hazard distances on the same sheet (audit 1 C-30a; audit 5 F3) | The 1/e² beam angle was put into a formula that takes the 1/e angle, so every distance was short by √2 | `nohd_gauss` in the same script: 15.0 km collimated (was 10.6), 229 m direct (162), 218 m specular (154), 32 m from a bare fiber end (23); a diffuse row for a reflectance of 1 (1.60 m) | Both audits' figures reproduced: 229 m, 218 m, 15.0 km, 32 m, 1.60 m |
| Stage motion before the laser is armed (audit 7 C-38) | With the laser unarmed the program ignored an open lid and a pressed E-stop: the stages kept moving and the plate kept heating | [`control/ftctl/supervisor.py`](../../control/ftctl/supervisor.py): the lid and the E-stop are checked in every state; a move stops its stage when the lid opens on the way; the heater contactor dropping with heat commanded is a fault. `commission.py`'s chain proof test is exempt while it runs. Ten new tests in `test_unarmed_stops.py` | Audit 7's own script ([`checks/c38-before-after.json`](checks/c38-before-after.json)): lid opened while homing, 15.5 mm and 28.7 mm of travel afterwards before the fix, none after; lid opened in heat-up, the plate went on to 202.5 °C before, fault at once after. Control tests 178 passed before, 188 after |
| Two Pi inputs on the MCC 128's own pins (audit 7 C-14; audit 6 E2) | `LASER_EMISSION` and `LIMIT_OK` were on GPIO 16 and 20, which MCC's library uses as that board's reset and interrupt (confirmed in `daqhats/lib/mcc128.c`: `RESET_GPIO 16`, `IRQ_GPIO 20`) | [`control/ftctl/hw/pinode.py`](../../control/ftctl/hw/pinode.py): the two inputs move to GPIO 5 and 6; the lit door sign and the gas loop's blower, which had those pins and are not in the machine as bought, have no pin (`SIGN_LIT` reads False, `BLOWER` can only be switched off); the Pi's watchdog no longer stops at a name with no pin. `make_tables.py`, `io-list.csv` and the README's pin map follow | New test: no signal on a HAT pin, no pin used twice. Control tests 188 before, 189 after. **The same two wires have to move in PR 506's wire list** (section 3) |
| The focus ladder cannot find the focus (audit 3 F3) | Five plate heights from −1 to +1 mm, against a Rayleigh range of 3.9 mm: the lines differ by 3 % | [`control/ftctl/commission.py`](../../control/ftctl/commission.py): heights 8 mm either side of the powder plane in 1 mm steps, as far as the piston reaches (−8 to +4 mm with the build start at 15.5 mm); `fit_focus` fits the measured widths and passes a focus within 1 mm of the plane | Three new tests (synthetic widths with ±3 µm of reading error: the focus found within 0.5 mm; the old ladder refused). Control tests 189 before, 191 after |
| S2's scan field named for a dump that was not bought (audit 1 C-08c) | `config.py` called Ø62.1 mm "the dump's aperture (EKSMA)" | The entry now says it is the calibration grid's field and not a limit for the Kentek dump. **Still open:** the dump list's own limit, in PR 508's builder (section 4) | Field tests pass (24) |
| The 80/20 order had totals and no piece lengths (audit 2 M-15; audit 1 C-45) | Whoever fills the cart could not order it | [`shop/frame_cut_list.py`](../../shop/frame_cut_list.py) writes [`frame-cut-list.md`](../../shop/out/frame-cut-list.md): 30 pieces of 30-3030 and four posts, the ends to tap in 117 EB, the posts 25 mm long. Decision 8's two options are a setting | The script checks piece counts and total lengths against the list's four lines: 12,519.4 mm in 30 pieces and 2,728.4 mm in 4, both matching |
| MK-22b, the first shop part (Sterling's Dec 29 follow-ups on PR 294; audit 2 P-04, O-8, P-19) | Two STEP files for one part, the older one an 80 x 67.5 x 25.4 clamp block; and the current piece's side boss, cross-drilled M4 and setup C (P-04's holder trap) | Redrawn as a plain Ø35 sleeve with one saw cut across both walls, closed by a bought collar (Climax GM2C-35-B, on the Jan 4 list): two mill setups and the saw. P-04 is moot, O-8's stop before the bore stays, and P-19's 4 in. of bar is on the list. Folder: [`shop/mk-22b/`](../../shop/mk-22b/README.md) | `mk22b.py` reads the STEP back against the drawing and checks that the cut leaves two fingers above z 10 and one ring below. The collar clears the M4 heads by 3.0 mm radially and a 3 mm key by 4.8 mm |
| MK-22b's bore fit (found while redrawing) | The old fit, barrel + 0.10 (+0.05/0), was set for an M4 across a slit. A collar closing a sleeve sawn into two fingers would need 4 to 6 kN per finger before it gripped, with 150 to 225 MPa at the finger's root | The bore is the barrel + 0.03 (+0.02/0), and row L8 asks for 0.01 mm. Collar torque by barrel diameter: set 1.25 to 1.75 N·m, never over 1.5 to 2.5 | [`sleeve_fea.py`](../../shop/mk-22b/sleeve_fea.py) (gmsh and CalculiX, a quarter model, the collar half rigid and free to rock). It agrees with the hand estimate (about 80 to 96 kN per mm a finger closes), and the 2 x 2 stiffness is symmetric to 0.001. [`fea.json`](../../shop/mk-22b/fea.json) |
| Outdated STEP files under the right part numbers (Sterling's Dec 29 follow-up) | 12 of the 27 files in `flat/out/step-machined/` don't match their drawings: older exports from Dec 11, or the flat study's simplified blanks | MK-22b's renamed `MK-22b-OUTDATED.step`. A [README](../../flat/out/step-machined/README.md) there names the file to cut from for each part. The cut order points rows 4 and 5 at the right files, and the old MK-22b programs, setup sheet and fab drawing are marked superseded | Each file compared with its drawing's numbers, with `fab/out/pieces.json`, and with the other STEPs of the same part by boolean subtraction ([`CHECK-dec29.csv`](../../flat/out/step-machined/CHECK-dec29.csv)) |

## 2. Numbers that drop in when they are known

| Where | Setting | Waits on |
|---|---|---|
| [`shop/mk-22b/mk22b.py`](../../shop/mk-22b/mk22b.py) lines 19 and 20 | `BLANK_A` (the collimator barrel: the bore, and the collar torque interpolated from `fea.json`), `BLANK_B` (the four M4 holes and the thread's depth) | Measuring sheet rows L8 and H1 |
| [`shop/mk-22b/sleeve_fea.py`](../../shop/mk-22b/sleeve_fea.py) | `PULL`, `MU` (the fiber snag and the friction the torque is set for), `BORE_OVER` | The fiber's routing; a first fit |
| `day0/lso_numbers.py` | `T_STOP_MEASURED_MS`; `D_COL` (5 mm assumed) | Rows S1 and L1 |
| `control/ftctl/config.py` | `BackReflection.r_min_mm` (15 mm; audit 1 C-22 asks for 30 until a tilt is fitted) | Decision 2 and IPG's answer |
| `control/ftctl/hw/pinode.py` | `DI_CHANNELS["SIGN_LIT"] = 6`, with `Config.door_sign = True` | Whether the Laser Safety Officer wants a lit sign |
| `control/ftctl/commission.py` | `FOCUS_SPAN_MM`, `FOCUS_STEP_MM`, `FOCUS_TOL_MM` | The first ladder's result |
| `shop/frame_cut_list.py` | `FEET`, `GANTRY_POST_EXTRA_MM`, `PORTAL_DIAGONALS_MM` | Decisions 8 and 18 |
| PR 556 patch 0001, `fieldcal.grid_points(..., r_min_mm=...)` | The keep-out the grid respects, taken from the config | The same number as `r_min_mm` above |

## 3. Patches for files on other open PRs

| Patch | Applies to | What it fixes | Checked how |
|---|---|---|---|
| [`pr-556/0001-calibration-grid-keep-out.patch`](patches/pr-556/0001-calibration-grid-keep-out.patch) | PR 556 at `6b4855a3` | **The calibration grid's mark on the lens axis** (audit 3 F14; audit 7 C-26): the grid leaves out every cross that would come within the back-reflection keep-out, the orientation L moves off the axis, and the layer builder and the XY2-100 driver refuse a stroke inside it | Audit 3's own script: 25 of 228 marks inside the keep-out before, 0 of 204 after ([`checks/pr556-grid-before-after.json`](checks/pr556-grid-before-after.json)). PR 556's control tests: 612 passed and 1 skipped with it, against 610 and 1 on a clean checkout |
| [`pr-556/0002-lid-and-estop-before-arming.patch`](patches/pr-556/0002-lid-and-estop-before-arming.patch) | PR 556 at `6b4855a3` | **C-38 on PR 556's copy of the control program:** the same fix as section 1 (the lid and the E-stop stop the stages and the heaters before the laser is armed), so the fix isn't lost when PR 556 merges over this branch's `control/` | Both patches applied together to a clean `6b4855a3`: 620 passed, 1 skipped, 2 failed. The patch adds four rules to PR 556's PR 510 join test, one for each place C-38 meets PR 510. The two failures are PR 510's "1a hold, lid" case: PR 510 holds a build whose lid opens and redoes the layer, and C-38 ends it. That is a choice for whoever joins PR 510 (section 4) |

Taking them is PR 556's call. Each patch says how to apply it in [`patches/README.md`](patches/README.md).

## 4. Confirmed, and not fixed in this run

| Finding | Why it isn't fixed here | What it waits on |
|---|---|---|
| MK-10a is drawn and programmed for a 3-3/4 x 0.125 in. tube, and the list buys 4 x 0.250 in. (audit 2 P-02, must-fix; audit 1 C-33) | The fab pack's generator fixes the tube's outside at 3.75 in., so it needs a change in `fab/parts.py` and a new post, not an edit to the drawing | Decision 2 (head tilt) for the tube's top end; then a fab-pack run |
| The lathe programs for MK-19b and MK-21a turn and part off at the chuck jaws (audit 2 P-01, must-fix) | Those parts come later (after the first coupons), and the shop programs them in Mastercam | Before those parts are cut |
| MK-06c's five lead notches leave one thin web (audit 2 M-11) | Redraw after MK-06a's length is settled; the rods share the end callout | Decision 3 |
| MK-06a's drawing fixes (top end square, length) | Its length is decision 3: 84.6 mm as drawn, about 160 mm on PR 562's layout | Decision 3 |
| S2's dump list limit in PR 508's builder (audit 1 C-08c) | The file is on PR 508's branch; only the config's naming was fixed here | A patch or a run on PR 508 |
| The keep-out in the RTC4 and RTC5 drivers' `load_layer`, and one calibration procedure across PR 508's check 7, PR 505's task A11 and `calibration.md` (audit 3 F14, second half) | Three PRs' wording, and the drivers aren't the XY2-100 path the audits flagged | A run on those PRs |
| `r_min_mm` 15 → 30 mm until a tilt is fitted (audit 1 C-22) | It is a setting that follows decision 2 and IPG's answer | Decision 2 |
| Pieces audit 2 lists as needed but not drawn: port plate S, the piston drive's plates and rod clamp, the Kentek dump's stand, three port blanks, two deck clamp cups, a lid stop, a threaded spacer ring if row H4 asks for one | New drawings, not fixes | Decisions 3, 8 to 10 and 16; rows B4 and H4 |
| MK-09f: strike "tap the housing" (audit 2 O-1) | MK-09f waits with the head plates for decision 2 and rows H1 to H4 | Decision 2 |
| A lid opened mid-layer, once PR 510 joins: hold the build or end it (C-38 against PR 510's hold, issue 490) | A design choice between two open PRs. PR 510's hold stops the beam and the stages at once, keeps the heaters on while the box's O₂ stays low, and redoes the layer after SAFETY RESET. C-38 ends the build with the heaters off. The two cases fail on the joined code until it is chosen | Sterling, or whoever joins PR 510 into PR 556 (the options are in [`patches/README.md`](patches/README.md)) |
| The every-step video (v2.1) is now wrong in places | Rendering is its own run once these fixes are in | [`../../video/every-step/v2.2-changes.md`](../../video/every-step/v2.2-changes.md) lists each step to change |

## 5. Where two audits disagreed

Each was taken back to the source. The longer write-ups are in [`shop/cut-order.md`](../../shop/cut-order.md) ("Where the audits disagree").

| Question | The audits | The source | Which is right |
|---|---|---|---|
| Does a head tilt change MK-10a? | Audit 2 M-17: yes, a 1.7 or 2.5 mm wedge at its top. Audit 3 F10: the tube doesn't change | The collar's lens bore is 121.2 +0.3/0 on a 119.8 mm lens over 30 mm; a lens leaning 1.5° needs 0.8 mm of that 1.4 mm | **Audit 3**, if MK-10c's redraw takes the lean in its bore |
| Does a head tilt change MK-02d? | Audit 3: no. Audit 2 M-17, O-6: its opening must move | The ray trace (`shop/duck/out/window_cone.json`): Ø92 at (0, −3) has +0.33 mm of margin level, −0.12 at 1°, −0.58 at 1.5° | **Audit 2.** The list holds MK-02d for decision 2 |
| MK-10a's length | Audit 1 C-01f: 109.7 mm. Audit 2 O-9: about 105, or leave the last facing cut. Audit 3 F7: wait for the lid | The collar slides on set screws: 0.8 mm longer only takes 0.8 mm off the head's 4.85 mm of travel | **Audit 2:** leave the last cut until row B4 and a focus test |
| MK-02e | Audit 1: order it and face it to the lid. Audits 2 and 3: hold | The order's DXF is the old 10.8 mm part; the drawing is 26.6 mm tall | **Hold.** The list holds it (`L118`) |
| The three Ø28 ports | Audit 1: leave them uncut. Audit 2 M-21: bore and blank them | No file settles it | Decision 10 |
| The head's ±15 V | Audit 6: two HDR-150-15 with capacitors at the head. Audit 7: an LC filter | Audit 6's two models: with 22 µH a rail, a 6 A pulse swings the head's supply 1.3 V | Decision 13 (audit 6's, with both rails scoped at the first power-up) |
| How the Wiegmann box sits on the frame | Audit 2: frame as drawn, the back feet's tabs sawn flush. Audit 1: keep the feet, change eight frame cuts | Both fit; it is a choice of which part to rework | Decision 8 |
| MK-22b's bore fit | The old drawing's + 0.10 against audit 2's optics helper's + 0.03 to 0.05 | Settled by the redraw: the collar can't close + 0.10 within the fingers' stress limit (`sleeve_fea.py`) | **+ 0.03 (+0.02/0)**, with a 0.01 mm micrometer on the barrel |
