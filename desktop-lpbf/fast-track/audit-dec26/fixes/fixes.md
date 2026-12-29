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

HELPER_ROWS

## 2. Numbers that drop in when they are known

| Where | Setting | Waits on |
|---|---|---|
| [`shop/mk-22b/mk22b.py`](../../shop/mk-22b/mk22b.py) lines 14 and 15 | `BLANK_A` (the collimator barrel), `BLANK_B` (the four M4 holes and the thread's depth) | Measuring sheet rows L8 and H1 |
| `day0/lso_numbers.py` | `T_STOP_MEASURED_MS`; `D_COL` (5 mm assumed) | Rows S1 and L1 |
| `control/ftctl/config.py` | `BackReflection.r_min_mm` (15 mm; audit 1 C-22 asks for 30 until a tilt is fitted) | Decision 2 and IPG's answer |
| `control/ftctl/hw/pinode.py` | `DI_CHANNELS["SIGN_LIT"] = 6`, with `Config.door_sign = True` | Whether the Laser Safety Officer wants a lit sign |
| `control/ftctl/commission.py` | `FOCUS_SPAN_MM`, `FOCUS_STEP_MM`, `FOCUS_TOL_MM` | The first ladder's result |
| `shop/frame_cut_list.py` | `FEET`, `GANTRY_POST_EXTRA_MM`, `PORTAL_DIAGONALS_MM` | Decisions 8 and 18 |
| PR 556 patch 0001, `fieldcal.grid_points(..., r_min_mm=...)` | The keep-out the grid respects, taken from the config | The same number as `r_min_mm` above |

## 3. Patches for files on other open PRs

PATCH_ROWS

## 4. Confirmed, and not fixed in this run

OPEN_ROWS

## 5. Where two audits disagreed

DISAGREE_ROWS
