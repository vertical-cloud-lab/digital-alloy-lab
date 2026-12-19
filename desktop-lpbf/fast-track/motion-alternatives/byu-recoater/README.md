# A BYU-built recoater for FT-1, and the January tests that decide it against the used Zaber (PR 484)

**Dec 19, 2026.** Sterling bought the used Zaber X-LSM150A (eBay 257294464067) on Dec 18 as the hedge. It lands
about Dec 29-30, and its 30-day return window closes about Jan 29 (`budget-35k/bought.csv` M1d). This folder
designs a BYU-built recoater that could replace it, and plans the bench tests that decide between them by Jan 20.
Every number is labeled published, model or estimate where it's first used; the tests turn the estimates into
measurements.

![The module in FT-1's box, T3 bed, left park](out/render_iso.png)

## Recommendation

**Zaber now, the BYU-built stage built in parallel: return the Zaber only if the BYU stage passes T1, T2 and T3 by
Wed Jan 20.** Of the three choices in the brief, this is "Zaber now and custom later", with January's tests setting
when "later" is.

- **On paper the BYU stage is as precise as the Zaber, and no more.**
  - Predicted blade-height scatter: 0.7-2.1 µm (one sigma) for the BYU stage, against 0.7-2.4 µm for the
    X-LSM150A ([`out/requirements.md`](out/requirements.md) §1, model).
  - Half of it is the arm and the powder's drag, which both stages share. The rest is the guide's running scatter,
    an estimate for both. Only T1 can say which stage is better, so T1 runs on both.
- **It does what the used Zaber can't:**
  - 40 mm/s spreading, where the used Zaber tops out at 26 mm/s;
  - a closed loop: the CL42T's encoder reads 2.5 µm a count, and the X-LSM150A has no encoder;
  - no motor or electronics inside the box.
  - If it passes, the base plan's later X-LSM150B upgrade ($3,004, `plan-rows.csv` B0227) isn't needed.
- **It is built for dry argon and powder, but not yet tested in them.**
  - The frame is metal, and the motor sits outside the box behind a sealed 304 housing.
  - The switches are inductive, and the covered pocket is swept with argon.
  - The review is in [`argon-review.md`](argon-review.md). What still breaks Sterling's materials rule as bought:
    - the MGN12H's plastic end caps;
    - the ball nut's plastic parts;
    - the PVC cordsets.
  - The BOM's `later` lines replace them (THK RSR12M1N, PTFE cordsets) if T3's moisture reading or a powder check
    asks for it.
- **Why not "custom" now:**
  - Nothing is tested yet.
  - The SFU1610 kit's only US seller has no feedback.
  - January's shop is already full; the stage fits only in the hours left over.
  - Returning the Zaber before the tests would bet the first coupons on an unproven stage.
- **Why not just keep the Zaber:**
  - It is slower (26 mm/s), has no encoder, and still leaves the $3,004 upgrade for later.
  - Holding it until Jan 20 keeps it as the fallback at the cost of some cap headroom. If it fails its own T1, it
    goes back either way.
- **The money:** see [Cost](#cost-and-the-35000-cap). Holding both through January is the tight point. A return
  brings back $873-1,172, not the $1,390 the stage cost, because the import fee and the return shipping stay spent.

## Pass marks

From [`tests/README.md`](tests/README.md), which has the steps as a checklist. Every mark is this plan's, set from
[`requirements.csv`](requirements.csv); the analysis script [`tests/analyze.py`](tests/analyze.py) applies them.

| Test | Pass mark |
|---|---|
| T0, indicator floor | sigma ≤ 0.5 µm; for an indicator with 1 µm counts, all 20 readings on two adjacent digits |
| T1, blade-height repeatability: 20 strokes at each of L, C, R (x = -45, 0, +45) and both ends of the cord | at every point: sigma ≤ 1.5 µm; every stroke within ±5 µm of the point's mean (goal ±3 µm); the last five strokes' mean within 2 µm of the first five's. Straightness is recorded and flagged over 30 µm, not gated |
| T2, 3,000 strokes in AlSi10Mg (or the surrogate) | no CL42T alarm; every home edge within ±0.05 mm of the first homing; the spread current's median over the last 100 strokes ≤ 1.2 times the first 100's; then T1 passes again, with each point's height moved ≤ 5 µm |
| T3, the box with the module (B) against FT-0's purge (A) | to 1000 ppm O₂: ≤ A + 1 min and ≤ 1.3 A; idle floor ≤ A + 50 ppm and < 500 ppm; O₂ rise in a 30 min hold ≤ 1.5 times A's; water at the end of the purge no higher than A's within the sensor's resolution |
| Seal check (proposed) | the turning shaft's seal leaks ≤ 0.02 mbar·L/s more than a blank flange |

**Rule:** return the Zaber only if the BYU stage passes T1, T2 (with T1 after it) and T3 by Wed Jan 20. If the
Zaber fails its own T1, return it whatever the BYU result. If a BYU test is late or unclear, keep the Zaber.

## Dates

From [`schedule.md`](schedule.md), a draft for the people named to confirm.

| Date | What |
|---|---|
| by Mon Dec 21 | Sterling orders `bom.csv`'s `now` and `tool` lines on the card |
| by about Dec 22 | The recoater's step/direction channel goes onto the piston and hopper board before its JLC order |
| Dec 22-30 | Parts arrive; the screw kit is measured and `SCREW_EXTRA` set; CAM (Audrey, Brandon reviews) |
| Dec 30 (or Jan 4-5) | T0 and T1 on the Zaber at 26/26 mm/s (Josh, Audrey) |
| Jan 6-11 | Made parts in 117 EB in the hours the shop plan leaves free: 18 h of machine time (one of Jacob, Carl or Gage; Ronnie on Jan 8) |
| Tue Jan 12 | Bench work, seal check, assembly (Ronnie and the helper) |
| Wed Jan 13 | T0 again; T1 at 40/104 and 26/26 mm/s |
| Thu-Fri Jan 14-15 | T2, 3,000 strokes; T1 after T2 |
| Tue Jan 19 | T3: the module goes into FT-1's box as its recoater (Chris, Josh) |
| **Wed Jan 20** | **Decision; Sterling opens the eBay return if the BYU stage passed** |
| about Fri Jan 29 | The return window closes |

- **First tracks (about Jan 14) don't move.** FT-0 is spread by hand, without stages.
- **First coupons (about Jan 26-27) move 0-1 working day.** That covers half a day to commission the recoater as
  ftctl's second step/direction axis. If the BYU stage fails, the Zaber goes into its drawn place on Jan 20 instead.

## The design

The base design's recoater ([`fast-track/cad/`](../../cad/)) carries the X-LSM150B behind the bed. The box is a
bought 16 x 12 x 8 in. enclosure, so redrawing it wasn't needed: the BYU module fits in the same place, at the same
volume, with two new holes in the left wall. CAD: [`cad/byu_recoater.py`](cad/byu_recoater.py) (CadQuery 2.8). Fit
check: [`out/fit_check.md`](out/fit_check.md).

![Section through the module](out/render_section.png)

- **Guide (beside the bed, not under it):**
  - Two MGN12 rails, one above the other, on the back face of a vertical 416 stainless rail plate MK-41.
  - Its front face is a solid wall 42 mm behind the T3 plate's back edge (56 mm behind the Ø40's) and 22.5 mm
    behind the T3 well block.
  - 416's expansion is close to the rails', so the rails barely bow. The plate is held at its left end and slides in
    x-slots elsewhere, so what bow is left goes sideways, not up and down
    ([`out/review_calcs.md`](out/review_calcs.md) F1/F2).
- **Carriage MK-43:** one 6061 piece. Its top carries a magnetic kinematic seat:
  - three 440C balls in the arm's foot sit in three pairs of pins;
  - two pot magnets set the release force, 8-10 N at the blade, tuned with 304 shims.
  - Each bed keeps its own arm and hopper: MK-46 for the T3, MK-47 for the Ø40. Both keep the base arm's front end,
    so the hoppers bolt on as drawn.
  - In a crash the arm tips off the seat. It doesn't drive the blade into the plate.

  ![The breakaway seat and the arm's foot](out/render_breakaway.png)
- **Screw:** an SFU1610 (16 mm, 10 mm lead, C7) on a BK12, floating in a 440C 6000-2Z at the right.
  - The piston's SFU1204 is the drawn fallback, and it also fits (`python fit_check.py sfu1204`).
  - The kits are sold 300 mm overall, and the drawing has 280.5 mm. Measure the kit and set `SCREW_EXTRA`: the
    floating bearing moves into a block MK-42d past the right end plate. 26.5 mm fits with no clashes
    ([`out/fit_check_extra26.5.md`](out/fit_check_extra26.5.md)).
- **Motor, outside the box:**
  - A second 1-CL42T-S05-V41 kit, the piston's own model: one driver type, and ftctl's step/direction backend for
    both axes.
  - It turns the screw through a 1:1 GT2 belt and a Ø10 h6 chrome shaft. The shaft runs in a turned 304 housing
    MK-48 through the left wall, with two 440C bearings, two FKM lip seals and an FKM face O-ring.
  - The belt is there because FT-1's gantry has a brace pivot right in line with the screw outside the wall.
  - An all-metal bellows coupling joins the shaft to the screw inside.
- **Sensors:** inductive M8 home and over-travel sensors (no contacts in the box), on a 304 bar above the nut,
  facing 430 flags on the carriage. Their cordsets leave through the box's existing M20 gland.
- **Covers:**
  - bent 304 sheet in two halves, with PTFE lips over the carriage's slot;
  - FKM wipers in 304 retainers on both ends of each block;
  - an end cap over the floating bearing.
- **Purge:** the covered pocket holds 0.92 L of gas (CAD). A 1/8 in. 316 branch from a new left-wall bulkhead
  sweeps it at 1.5 L/min. The box then reaches 100 ppm O₂ in 4.7 min, against 4.4 min with no stage
  ([`out/purge_model.md`](out/purge_model.md), model).
- **Grounding (S17):** a braid from the carriage to the fixed holder bar, and a jumper across the breakaway (not
  drawn).
- **Lubricant:** flush the factory grease, then a thin film of Krytox GPL 205 (PFPE in PTFE, to 204 °C) on the
  rails, screw and bearings. The module runs at 35-39 °C with the box fan (71 °C without). The T3 block's 200 °C
  face puts about 0.5 W on the rail plate (model).

**What changes in FT-1:**
- two holes in the box's left wall (Ø40 for the housing, Ø12 for the purge bulkhead);
- ten M5 tapped holes in the deck MK-01;
- the well-block leads re-routed over the module's left end to their gland;
- the vibration motor's cable re-routed over the back cover;
- the Zaber, its shield MK-12 and its bracket out.

If the Zaber stays, the Ø40 hole gets the blank flange and the Ø12 hole a plug.

**Inside the box:**
- 6061, 416, 304, 316, 430 and 440C;
- NdFeB magnets in plated steel cups;
- FKM, PTFE, PFPE grease;
- as bought, also the MGN12H's end caps, the ball nut's parts and the PVC cordset jackets (the `later` lines).

The hopper's vibration motor (QFF-130DHVZ-12290, the base design's) is a brushed DC motor by every sign. That breaks
the no-brushes rule for FT-1 whichever stage carries it. It belongs to the hopper, not to this module.

**Drawings** for every made part (DXF profiles and STEP solids): [`cad/drawings/`](cad/drawings/README.md).

![Drawings 1](out/drawings_1.png)

### Checks

- **Fit in FT-1, 0 clashes:**
  - checked at both hard stops, both soft ends, both parks, the middle and between the parks;
  - for both beds and both screws, and with the longer screw;
  - the drive outside the wall clears the gantry's brace pivot and back upright.
- **Crash, model ([`out/requirements.md`](out/requirements.md) §3):**
  - A hard hit at the return speed peaks at F = v·√(m·k). That is about 36 N with the BYU stage's 10 mm lead, 33-70 N
    for the X-LSM150A, and about 8 N once the breakaway lets go.
  - The crash limit is 20 N at the blade, set by the breakaway, not by motor current.
- **A 50 N hit with the seat jammed (hand calc, this README):**
  - Load: 50 N in x at the blade, about 91 mm below the T3 arm's top. That is 4.6 N·m on the arm.
  - On the arm's 50 x 8 mm section it gives about 5 MPa in torsion and under 2 MPa in bending.
  - 6061-T6 yields at 276 MPa, so nothing yields.
  - The MGN12H blocks see about 5 N·m; HIWIN rates their static moments in the tens of N·m.
- **Thermal ([`out/review_calcs.md`](out/review_calcs.md)):**
  - 416 plate sliding on the base plate: 0.0 µm/K in z, 1.6 µm/K sideways over 300 mm.
  - Bolted along its foot, as first drawn, it would be 1.0 µm/K in z.
  - The motor outside: the seal's 2-6.5 W per return stroke goes into the housing and the wall.

## Cost and the $35,000 cap

From [`bom.csv`](bom.csv) and [`cost.py`](cost.py) → [`out/cost.md`](out/cost.md). It reads the base branch's
`budget-35k` without changing it, and the cap check (`bom-full/check.py --cap`) still passes:
$33,685 now, $1,315 of headroom.

The scenario table is in [`out/cost.md`](out/cost.md). Lines still being priced are marked `pending` in `bom.csv`.

## Not done, and open risks

- **No FE.** The rail plate's curl and the arm's 50 N hit are hand calculations and beam models.
- **The screw kit's journals are unknown** until it arrives. The CAD adapts (`SCREW_EXTRA`), but the drawings of
  MK-40, MK-42b and MK-42d wait for the measurement.
- **The ten new M5 holes in MK-01:** checked against the deck's DXF (`flat/out/dxf/MK-01.dxf` on the base branch).
  - The nearest existing hole is the Zaber's M3 tap at (103.7, 96), 5.4 mm edge to edge from the new one at
    (112, 93).
  - The deck's Ø5.5 back-right corner hole at (114.9, 137.1) sits under the base plate, just as it sits under the
    Zaber. Whatever goes in it must stay flush with the deck.
- **Materials as bought** break the rule in three places (the guide's end caps, the nut's plastics, the PVC
  cordsets). The THK guides have no price or lead time yet.
- **PFPE breakdown on fresh aluminum** (Nye: "Lewis acid sites ... on metal surfaces"). Check the grease's color at
  each powder change.
- **The vibration motor's brushes** (a base-design issue, flagged here).
- **The piston and hopper board** needs the recoater's channel before its JLC order (about Dec 22). Otherwise the
  recoater runs from a bare Pico 2.
- **January's people:** the plan needs one of Jacob, Carl or Gage from Jan 6. Ronnie alone moves the decision to
  about Jan 26.

## Files

| File | What it is |
|---|---|
| [`requirements.py`](requirements.py), [`requirements.csv`](requirements.csv), [`out/requirements.md`](out/requirements.md) | the requirements, from the recoater and powder studies, ftctl and the loop simulation |
| [`cad/byu_recoater.py`](cad/byu_recoater.py) | the module (CadQuery 2.8): `python byu_recoater.py` writes `cad/step/` |
| [`cad/fit_check.py`](cad/fit_check.py), [`out/fit_check*.md`](out/fit_check.md) | the fit check in FT-1's model (both beds; `sfu1204`; `BYU_SCREW_EXTRA`) |
| [`cad/drawings.py`](cad/drawings.py), [`cad/drawings/`](cad/drawings/README.md) | the made parts: DXF profiles, STEP solids, an index |
| [`cad/render.py`](cad/render.py), `out/render_*.png`, `out/drawings_*.png` | renders and drawing sheets |
| [`argon-review.md`](argon-review.md), [`review_calcs.py`](review_calcs.py), [`purge_model.py`](purge_model.py) | the dry-argon and powder review and its arithmetic |
| [`bom.csv`](bom.csv), [`cost.py`](cost.py), [`out/cost.md`](out/cost.md), [`reads/`](reads/) | the BOM with live prices, the cap scenarios, the reads behind them |
| [`schedule.md`](schedule.md) | the build and test dates, shop hours, who |
| [`tests/`](tests/README.md) | the January test checklist, the Pico stroke program, the Zaber script and the analysis |
