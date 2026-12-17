# FT-1's fastener schedule and torques (issue 485)

Chapter 3 of the every-step video ([`../video/every-step/GAPS.md`](../video/every-step/GAPS.md), 51 banners) showed
these gaps:

- no torque for any joint ("snug" everywhere in v4's procedure);
- 183 holes in our own parts with no screw in the model;
- hinge screws with no size;
- five kinds of part that float in the assembly model;
- a handful of size questions nobody had settled.

This folder closes them. Every joint from S1 to FT-1 (and FT-1T3 and FT-1V, where the same joint comes back) gets:

- a screw, a washer, and a nut or thread;
- a drive and a torque tool;
- a torque labeled **source**, **model** or **estimate**.

The schedule then goes into v4's `procedure.yaml`, so the next cut of the video shows it.

| File | What it holds |
|---|---|
| [`schedule.py`](schedule.py) | The data and the checks: torque classes, joints, answers to the banners, BOM rows. Writes everything below. |
| [`torques.csv`](torques.csv) | 74 torque classes: the value, its label (36 model, 14 source, 24 estimate), how it was set, the tool, and the source URL. |
| [`schedule.csv`](schedule.csv) | 129 joints: screw, washer, nut or thread, count on FT-1, class, torque, tool, drive, PR 473 lines, the holes they fill, v4's steps, new steps. |
| [`holes.csv`](holes.csv) | PR 473's 183 empty holes in 49 groups, each with the joint that fills it. |
| [`ch3-banners.csv`](ch3-banners.csv) | Each of chapter 3's 51 banners with its answer and status. |
| [`bom-changes.csv`](bom-changes.csv), [`bom-rows.csv`](bom-rows.csv) | BOM changes for PR 473 to take in (see "PR 473" below). |
| [`apply_procedure.py`](apply_procedure.py) | Puts the schedule into [`../video/v4/procedure.yaml`](../video/v4/procedure.yaml) and logs every change in [`out/procedure-changes.csv`](out/procedure-changes.csv). |
| [`out/check.json`](out/check.json) | The checks (all pass): every hole group, v4 fastener step, PR 473 FT-1 screw line and banner has a joint or an answer, and no fastener step from S1 to FT-1 says "snug". |

## How a torque is set

Each joint gets a class. A class's torque comes from one of three places, and its label says which:

- **source**: the maker's own value, with its URL. These are IDEC (operator rings and boxes), Omron (D4NS and its
  keys), Simpson (Titen HD), Unistrut (1/2 in. channel nut, 68 N·m) and Swagelok (turns past finger-tight, then the
  gap gage).
- **model**: VDI 2230-1 (2015), M_A = F (0.16 P + 0.58 d2 µ_G + r_b µ_K), with a flat head's cone taking µ / cos 45°.
  The preload F is the smallest of the joint's limits:
  - the screw: 60 % of its 0.2 % proof stress on the stress area, 48 % for button and flat heads;
  - half the strip load of the internal thread over its engagement;
  - the bearing stress under the head or washer;
  - a cap the joint sets. The maple top's cap is 6 MPa, half its ~12 MPa perpendicular-to-grain limit (USDA FPL-GTR-282).
    The other caps worked out from the parts are the window gaskets' squeeze, the substrate's M2 screws when hot, and
    half of E-Z Lok's insert pull-out.

  µ is 0.12 for stainless and 0.14 for zinc-plated steel. The value set is the model's rounded down: 0.05 N·m steps
  below 1, 0.1 to 2, 0.5 to 10, then 1. As a cross-check, Fastenal's A2-70 table (K 0.16, 75 % of yield) sits
  10-15 % above the screw-limited values here.
- **estimate**: a judgment, said as such. These are the set screws, plastic parts, the latch, the banjos (8 N·m, then a
  leak check with water on), the rivet nuts, and the nylon lock nuts' "above running torque". Ten more come from the
  model but on a preload that is a judgment rather than a limit: a T-slot's lips (80/20 gives no pull-out load), the
  Macor standoffs, the hot well block, threads of unknown depth in bought units, the cube's O-ring plates and a few
  light joints (`EST_CAP` in `schedule.py`).

Some examples (all model unless marked):

| Joint | Torque | Tool |
|---|---|---|
| M6 into the frame's T-nuts (brackets, pivots) | 4.5 N·m | TD-4 |
| B3's hold-downs, maple-limited | 4.0 N·m | TD-4 |
| M8 into the braces' end taps | 13 N·m | TW-1 |
| B2's M12 flat heads | 48 N·m | TW-2 |
| The window's M3 × 20 flat heads | 0.6 N·m | TD-2 |
| The substrate discs' M2 × 8 flat heads, set cold and not re-torqued hot | 0.15 N·m | TD-1 |
| The hinge screws | 2.0 N·m | TD-3 |
| Swagelok fittings (source) | finger-tight, then 1-1/4 turns | gap gage |

## Tools

All six are Wera. Ranges and part numbers are from wera.de and its distributors, read 2026-12-17. A value goes to the
first tool whose range reaches it, so it sits in the upper part of that tool's range.

| Tool | What | Range (N·m) | Wera part | Classes |
|---|---|---|---|---|
| TD-1 | 7430 adjustable torque screwdriver, 1/4 in. hex bits | 0.10-0.34 | 05074770001 | 4 |
| TD-2 | 7440 adjustable torque screwdriver | 0.3-1.2 | 05074700001 | 18 |
| TD-3 | 7441 adjustable torque screwdriver | 1.2-3.0 | 05074701001 | 19 |
| TD-4 | 7442 adjustable torque screwdriver | 3.0-6.0 | 05074702001 | 11 |
| TW-1 | Click-Torque A 5, 1/4 in. square drive | 2.5-25 | 05075604001 | 4 |
| TW-2 | Click-Torque B 2, 3/8 in. square drive | 20-100 | 05075611001 | 3 |

The other 15 classes are made up without a torque tool: turns, by hand, drop-in T-nuts or a rivet.

A bit set and a few sockets go with them, including a 13 mm crowfoot for the banjos. At 90° to the handle a crowfoot
needs no correction. The set is about $1,000 (estimate). Its rows are in `bom-rows.csv`.

## The size questions, settled

| Question | Answer | Why |
|---|---|---|
| B3: M6 × 60 or × 55 into the 30-3030? | **× 55**, on 30 mm OD fender washers at least 1.6 mm thick; 4.0 N·m | An × 60's tip bottoms on the profile's core (PR 473's hole check: 13.95 mm into a 9.18 mm slot). An × 55 stops 0.2 mm short with a 1.6 mm washer. On the maple, the 30 mm washer carries 4 kN; the 18 mm one first listed carries 1.3 kN. If the top measures under 44.5 mm, add a washer. |
| MK-15c onto the X-VSR20A: M6 × 35 or × 40? | **× 40**; 3.5 N·m | 6.6 mm into the platform's 7 mm grid. MK-15c's own hole table still says × 35 (flag below). |
| The 16 brace pivot screws: v4's 16 × M8, or E4's 8 × M8 + 8 × M6? | **8 × M8 × 25** (80/20 11-8525) into the braces' end taps, 13 N·m; **6 × M6 × 18** (11-6518) into 13129 T-nuts on the 45 posts and **2 × 75-3595** in the 30-series cross-beam, 4.5 N·m | Each 14014 pivot takes an M8 into the brace's end tap and an M6 into the face it sits on. |
| The front knee braces' T-nuts: 13049 or 13025? | **13049** (45 series) in the two 45 posts, **13025** (30 series) in the cross-beam; M8 × 16 from the 30-2565 kits, 9 N·m | Both are M8 slide-in T-nuts loaded from the profile's end; the series follows the profile. |
| The box's hinge screws (v4: "M?") | **#10-32 × 3/8 in. stainless button head Torx** (Saginaw 102483) into 10-32 nut plates (102140); 2.0 N·m; T25 | Saginaw's SCE-3918SS hinge kit list. |
| FT-1V's window flange: v4's 6 × M4 flat heads, or the drawing's? | **8 × M5 × 25 flat head** (ISO 10642), 18-8, into MK-13's M5 taps; 3.0 N·m | MK-02h's drawing (holes A) has 8 countersunk holes for M5, and PR 473 orders 8 × M5 × 25 (B0130). v4's model draws 6 × M4 × 12, so its step shows 6 drawn screws for 8. |
| The dog points (PR 473: M3 × 8 for MK-04 and MK-29c) | MK-04: **× 12**, once hole D is tapped to the socket (flag below). MK-29c: **× 6**. MK-25: **× 12**. | MK-04 D's 9 mm thread and a dog of 1.5 mm at most can't reach the rod 13.5 mm in. MK-29c has 5.9 mm of wall, so an × 8 or longer stands proud and jams the plate in its bore. |

## Parts that floated in the model (v4's `out/check.md`)

- **The cover-slide holder (MK-02d, MK-02e):**
  - 4 × M4 up into MK-02c's taps at 1.6 N·m, over 3 DIN 125 washers each.
  - It now comes after the window stack, so MK-02c no longer waits on it.
  - The length is open until MK-02e's height is fixed. PR 473's × 35 leaves 2.8 mm of thread; an × 40 with the washers leaves 5.4 mm of the 6 mm tap.
- **The lead terminal bracket (MK-17b):** 2 × M3 × 6 into the gland plate's taps (MK-07), after the plate.
- **The LEDs:** each threads onto its SM1T2 coupler, after the coupler.
- **The photodiode branch's optics and cage:**
  - The SM1L15 goes into the cube's top port before the ST1XY-S closes it, because its Ø26.4 bore won't pass the tube.
  - The ER2s' own 4-40 studs go into the cube's cage taps.
  - Each rod is cut to 41 mm from one end; the cut end is drilled #43 and tapped 4-40. The ST1XY-S takes 4 × 4-40 × 1/4 into those ends, 0.35 N·m.
- **The cube to MK-22a (proposed):** 4 × 4-40 × 5/16 into the cube's +x face, 0.5 N·m. This needs MK-22a's holes A
  changed to Ø3.4 with Ø5.5 × 3.0 counterbores. Since #407 the rods stand on the cube, so those holes carry nothing.

## What changed in v4's procedure

[`apply_procedure.py`](apply_procedure.py) patches `procedure.yaml` from v4's own copy (commit `132be95b`). Every step
keeps its ID, so the every-step video's timeline and the chapter READMEs still line up.

A fresh `procedure4.py` run would renumber everything: the model has changed since v4 was cut. `procedure4.py` now calls
the same label pass before it writes, so a regeneration keeps the torques and labels. The moves and new steps below are
keyed to v4's IDs and would have to be mapped by hand.

- **Torques:** 154 fastener steps get one. Each also gets its joint's ID and a `torque_tool`. Only S1-181 and S1-182
  still say "snug": with S1-031, they are v4's round-3 L feet and belong to the self-inconsistency run, so they were
  left alone.
- **Labels (218 type fixes, plus 24 tools, 24 sources and 5 counts):**
  - 132 add the length and material that v4 left out ("M6 button head (ISO 7380)" becomes "M6 x 12 button head (ISO 7380),
    18-8"), and 48 add a T-nut's series. New and fixed screws are written the way v4 writes its own, so PROCEDURE.md's
    count by type lists each screw once (71 types).
  - The window flange's M3 × 20 flat heads were typed "washer", tool "hand".
  - The latch bezels and the 3/32 in. rivets were typed "nut", tool "wrench".
  - The hinge screws were typed "M?".
  - All 16 pivot screws were typed M8.
  - The T-nuts are now named by where they sit (10 × 13129 and 42 × 13117; 13049 and 13025).
  - FT-1V's window flange said 6 × M4 flat heads; it is MK-02h's 8 × M5 × 25 (above).
  - Also fixed: the bracket screws' lengths, and the box screws' and banjos' counts.
- **PROCEDURE.md** said every screw was "snug". `procedure_md.py` now says where the torques come from whenever the
  steps carry a joint, and keeps the old note when they don't. Each step's fasteners now end with the torque tool
  (TD-4, say), which was only in `procedure.yaml`.
- **Order (14 moves), where v4 drove a screw before the part it goes into:**

  | Steps | Now after | Why |
  |---|---|---|
  | S2-009 to S2-012 | S2-033 | The box screws go through the box's back. |
  | S2-008, S2-013 | S2-031 | The holder and cover slide hang from MK-02c. |
  | FT-0-040, FT-0-041 | FT-0-048 | The lead bracket goes into the gland plate. |
  | FT-0-067, FT-0-073 | FT-0-069, FT-0-074 | Each LED goes onto its coupler. |
  | FT-1V-259, FT-1V-266 | FT-1V-261, FT-1V-267 | The same, when the LEDs move to the cube. |
  | FT-1-031 | FT-1-040 | The bracket plate's screws go into the base rails. |
  | S1-285 | S1-283 | The tube goes in before the ST1XY-S. |

- **New steps (58):** each has a letter after the step it follows (S1-041a), `drawn: false` (no model units), and its
  joint. They cover:
  - #409's parts: B2's M12 flat heads, brackets and through-bolts; B3; B4's chocks and B8's inserts; B9's plates;
    B10's knee braces; C6's tie bars; C6b's table and the cabinet on it.
  - The floating parts' screws, as listed above.
  - MK-09's support, MK-18's target stand, MK-31, the well block, the cassettes, the stages, the ports and the fan.

  `anim4.py` shows a step with no units as a captioned hold of the machine, with the tool, count, type, torque and
  source in its side panel. Each one is its own shot, and a shot is held at least 6 s (`SHOT_MIN`). Planned with v4's
  model (`anim4.py plan 1 2 3 4 5 6 7 8`, every chapter plans), the video grows from 67.2 to 73.9 min. Most of the
  growth is in chapter 3 (+3 min) and chapters 5 and 6 (+1.3 min each). Grouping the new steps, or letting a note share
  the shot before it, is the video run's call.

**v4's render gate passes on the patched procedure.** `render4.py` runs `check_procedure.gate()` before it draws a
frame. This was run with v4's own model units, rebuilt from the CAD at commit `014ee172`, whose signature
(`9b14865ba323`) matches v4's. It finds no hard failures, the same as for v4:

- no step before a prerequisite;
- no unit placed twice or never;
- no cable or hose before either end;
- no blocked tool beyond the 19 that v4 already accepted.

The soft findings drop from 24 floats to 18, because the holder, the lead bracket and the four LEDs now come after what
holds them. Refit (3) and access (19) are unchanged.

The photodiode branch's cage and optics (S1-284, S1-285, FT-1V-420, FT-1V-421) still float: nothing in v4's model is
within 1 mm of them when they go in. The video will flag them on screen until it is cut from a model that draws them on
the cube.

## Flags for other runs and drawings (not changed here)

- **MK-04 D** (`fab/parts.py`): tap the M3 to the socket, as MK-25 E and MK-29c D are. Drill 14.4 deep, into the
  socket. Today no dog point reaches the rod.
- **MK-22a holes A:** change them to Ø3.4 with Ø5.5 × 3.0 counterbores if the 4-40 cube joint is taken.
- **MK-15c's hole table:** says M6 × 35; × 40 is right, and PR 473 already orders it.
- **MK-09d's table:** says M5 × 25 (B) and × 20 (C), while PR 473 orders × 16. Every one of those lengths leaves at
  least 6 mm of thread, so the torque doesn't change. The length is PR 473's to settle against the taps' depth.
- **MK-02e's height** (owned by the shop-programs run): sets the holder's screw length.
- **B9's plates:** 15 of their 30 M6 go into taps the plate drawings lack (PR 473).
- **MK-09f:** the head's far-face holes are unknown; the pattern is estimated.
- **The box fan's bracket:** the CAD draws no wall holes. Closed-end M4 rivet nuts are proposed, because they keep the
  purged box sealed.
- **The written-procedures run:** owns the substrate disc's fitting order and flatness check. Only its torque is set
  here.
- **The every-step video run:** `ch3/build_storyboard.py` runs on the patched procedure; in a dry run, 736 fields change,
  among them the hinge, latch, banjo and new steps' facts. Two things in it are written by hand and need updating from
  [`ch3-banners.csv`](ch3-banners.csv): its gap banners, and the "estimate" tag it puts on every torque. `storyboard.json`
  itself is not changed here.

## PR 473 (the fastener-level BOM)

PR 473 hasn't merged into `claude/desktop-lpbf-fast-track`, so its changes are written here for it to take in. `schedule.py`
reads PR 473 at its commit `910ca490` (`BOM_REF`). PR 473's line IDs are positional and moved while this ran: only 270 of
548 kept their ID. The schedule's 102 IDs were remapped by description, vendor and part number, so match on the part
number when taking these in.

- [`bom-changes.csv`](bom-changes.csv) has 8 changes to existing lines, each with its old and new quantities per
  configuration:
  - B3's 6 washers move from B0021 (18 mm) to B0412 (30 mm);
  - B0189's dog point becomes MK-04's × 12;
  - the holder's 4 screws move from B0097 (M4 × 35) to B0438 (M4 × 40), with 12 DIN 125 spacers on B0413;
  - one more M6 × 20 (B0037) for the fiber drop;
  - 4 more M4 × 8 (B0190) for the fan's feet (proposed).
- [`bom-rows.csv`](bom-rows.csv) has 15 new lines in PR 473's own `lines/<area>.csv` format, plus the file each belongs
  in:
  - the six torque tools, the bits and the sockets;
  - MK-22's 4-40 screws, drill and tap;
  - MK-29c's M3 × 6 dog point;
  - the fan's rivet nuts and their tool.

  Prices are estimates. PR 473's vendor reads would replace them.

## Re-running

```bash
python desktop-lpbf/fast-track/fasteners/schedule.py            # needs: git fetch origin claude/full-bom-ft1-20261216
python desktop-lpbf/fast-track/fasteners/apply_procedure.py     # v4's procedure.yaml from its committed copy
(cd desktop-lpbf/fast-track/video/v4 && python procedure_md.py) # PROCEDURE.md
python desktop-lpbf/fast-track/fasteners/apply_procedure.py --check   # exit 1 if procedure.yaml is stale
```

`apply_procedure.py` starts from v4's procedure as committed at `V4_REF`. If another run has edited `procedure.yaml`
since, it stops and names the steps that would change; `--force` writes anyway. When PR 473 moves, point `BOM_REF` at its
new commit and check `out/check.json`. Its IDs may have moved again.

## Done and not done

Done:

- A torque, labeled, for every joint S1 to FT-1, in 74 classes, with a tool from a six-tool kit. No fastener step in v4's
  procedure says "snug" except S1-181 and S1-182, which were left to their owner.
- A screw for all 183 holes, in 49 groups, each in a joint.
- The hinge screws' size.
- A joint for each floating part. The cube-to-plate joint is proposed, pending a drawing change.
- The size questions: B3, MK-15c, the pivots, the T-nuts, the hinge, the dog points, FT-1V's window flange.
- #409's B2, B3, B4, B8, B9, B10 and C6b in v4's procedure.
- v4's label and order errors.
- v4's render gate passes on the patched procedure (no hard failures; floats 24 → 18).
- An answer for every one of chapter 3's 51 banners.
- In `parts.csv`: B3, E4's pivots, and a note on MON4.
- BOM rows for PR 473.
- `procedure4.py` keeps the fixes on a regeneration.

Not done:

- The photodiode branch's cage and optics still float in v4's model (see "v4's render gate" above). Drawing them on
  the cube is a CAD change, not this run's.
- The hand-operations and interference check on FT-1 (banners 3.0007 and 3.0186) is not this run's.
- The drawing flags above are left to the drawings' owners: MK-04 D, MK-22a A, MK-15c, MK-09d, B9's taps, MK-09f.
- These lengths and holes are still open:
  - the holder screws' length, until MK-02e's height is fixed;
  - the fan bracket's wall holes;
  - the hurrySCAN's mounting pattern (banner 3.0066 is not a fastener item).
- Prices for the new BOM lines are estimates, not vendor reads.
