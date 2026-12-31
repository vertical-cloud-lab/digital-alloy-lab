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

The schedule then goes into v4's `procedure.yaml`, so the next cut of the video shows it. Its parts go into the full
BOM ([`../bom-full/`](../bom-full/README.md)).

| File | What it holds |
|---|---|
| [`schedule.py`](schedule.py) | The data and the checks: torque classes, joints, answers to the banners. Writes the four CSVs below and `out/check.json`. |
| [`torques.csv`](torques.csv) | 74 torque classes: the value and its label (35 model, 15 source, 24 estimate), how it is made up, the drag a nylon-insert nut may add, the tool, the basis and the source URL. |
| [`schedule.csv`](schedule.csv) | 126 joints: screw, washer, nut or thread, count on FT-1, class, torque, tool, drive, the full BOM's lines (`bom_id` at `BOM_REF`, and each line's vendor and part number, which don't move), the holes they fill, v4's steps, new steps. |
| [`holes.csv`](holes.csv) | The full BOM's 183 empty holes in 49 groups, each with the joint that fills it. |
| [`ch3-banners.csv`](ch3-banners.csv) | Each of chapter 3's 51 banners with its answer and status. |
| [`fold_bom.py`](fold_bom.py) | Puts the schedule's parts into the full BOM's line files and its hole table, logged in [`out/bom-fold.csv`](out/bom-fold.csv) (see "The full BOM" below). |
| [`apply_procedure.py`](apply_procedure.py) | Puts the schedule into [`../video/v4/procedure.yaml`](../video/v4/procedure.yaml) and logs every change in [`out/procedure-changes.csv`](out/procedure-changes.csv). |
| [`gate_v4.py`](gate_v4.py) | v4's render gate on the patched procedure, with v4's own model units ([`out/render-gate.json`](out/render-gate.json)), and the video's planned length ([`out/video-plan.json`](out/video-plan.json)). |
| [`out/check.json`](out/check.json) | The checks, all passing. Every hole group, v4 fastener step, FT-1 screw line in the full BOM and banner has a joint or an answer. Every BOM id a joint cites exists. No fastener step from S1 to FT-1 says "snug". |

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
  leak check with water on), the rivet nuts, and the fan's nylon lock nuts (0.5 N·m above their drag). Ten more come
  from the model but on a preload that is a judgment rather than a limit: a T-slot's lips (80/20 gives no pull-out
  load), the Macor standoffs, the hot well block, threads of unknown depth in bought units, the cube's O-ring plates and
  a few light joints (`EST_CAP` in `schedule.py`).

Some examples (all model unless marked):

| Joint | Torque | Tool |
|---|---|---|
| M6 into the frame's T-nuts (brackets, pivots) | 4.5 N·m | TD-4 |
| B3's hold-downs, maple-limited | 4.0 N·m | TD-4 |
| B2's, B5's and B9's M8 × 80 through the maple, maple-limited | 3.5 N·m above the nut's drag | TW-1 |
| M8 into the braces' end taps | 13 N·m | TW-1 |
| B2's M12 flat heads | 48 N·m | TW-2 |
| The window's M3 × 20 flat heads | 0.6 N·m | TD-2 |
| The substrate discs' M2 × 8 flat heads, set cold and not re-torqued hot | 0.15 N·m | TD-1 |
| The hinge screws | 2.0 N·m | TD-3 |
| Swagelok fittings (source) | finger-tight, then 1-1/4 turns | gap gage |

### Nylon-insert lock nuts

A nylon-insert nut drags on the thread before it seats, and the drag adds to what the tool must reach: "The
prevailing torque should be added to the target torque" ([Hobson's DIN 985 class 8 sheet](https://cdn.hobson.com.au/documents/htd-tightening-torque-din985-class8-231012.pdf)).
These joints' values are therefore "above the nut's running torque". To make one up:

1. Run the nut down. Before it seats, read its drag with the torque tool itself: set the tool low, then raise the
   setting a step at a time until it turns the nut without clicking or slipping.
2. Set the tool to the drag plus the value, and tighten.

The tool has to reach the value plus the most a new nut may drag. That limit is the source value from ISO 2320:2008
at a nut's first fitting: M3 0.43, M4 0.9, M5 1.6, M6 3.0 and M8 6.0 N·m (tables 1 and 3, in
[iTeh's free preview](https://cdn.standards.iteh.ai/samples/42184/37976beb29034e989833bb7ab118686d/ISO-2320-2008.pdf)).
Hobson's sheet gives the same values for M5 to M8. ISO 2320 covers steel nuts; the stainless nuts here are taken to
drag no more (estimate). `class_tool()` picks the tool from the value plus that drag (`drag_max_Nm` in `torques.csv`):

| Class | Joint | Value above the drag | Setting up to | Tool |
|---|---|---|---|---|
| MP-M8-HEX | B2's, B5's and B9's M8 × 80 through the maple | 3.5 N·m (model) | 9.5 N·m | TW-1 on the 13 mm socket. A drag under its 2.5 N·m is read with TD-3 on the hex-to-square adapter. |
| SH-M4-NUT | the key bracket | 1.5 N·m (model) | 2.4 N·m | TD-3 |
| SH-M3-NUT | the light and camera port blocks | 0.65 N·m (model) | 1.08 N·m | TD-2 |
| OM-D4DS-KEY | the D4DS keys | 2.4 N·m (source: Omron) | 3.3 N·m | TD-3, or TD-4 once the setting passes 3.0 |
| OM-D4NS-NUT | the lid switch | 0.6 N·m (source: Omron) | 1.5 N·m | TD-2, or TD-3 once the setting passes 1.2 |
| PL-M4-FAN | the fan | 0.5 N·m (estimate) | 1.4 N·m | TD-2, or TD-3 once the setting passes 1.2 |

Before this, the maple bolts had TD-4 (3.0-6.0 N·m), which can't reach 3.5 N·m above a 6 N·m drag. The fan, the lid
switch and the keys were set as if their nuts didn't drag at all. The D4NS's screws into the lens collar's taps keep
plain OM-D4NS.

## Tools

All six are Wera. Ranges and part numbers are from wera.de and its distributors, read 2026-12-17. A value goes to the
first tool whose range reaches it, so it sits in the upper part of that tool's range. A nylon-insert nut's value goes to
the tool that reaches it plus the nut's drag (above).

| Tool | What | Range (N·m) | Wera part | Classes |
|---|---|---|---|---|
| TD-1 | 7430 adjustable torque screwdriver, 1/4 in. hex bits | 0.10-0.34 | 05074770001 | 4 |
| TD-2 | 7440 adjustable torque screwdriver | 0.3-1.2 | 05074700001 | 19 |
| TD-3 | 7441 adjustable torque screwdriver | 1.2-3.0 | 05074701001 | 19 |
| TD-4 | 7442 adjustable torque screwdriver | 3.0-6.0 | 05074702001 | 9 |
| TW-1 | Click-Torque A 5, 1/4 in. square drive | 2.5-25 | 05075604001 | 5 |
| TW-2 | Click-Torque B 2, 3/8 in. square drive | 20-100 | 05075611001 | 3 |

The other 15 classes are made up without a torque tool: turns, by hand, drop-in T-nuts or a rivet. Three classes move
to the next tool up when their nut drags hard: two from TD-2 to TD-3, one from TD-3 to TD-4.

A bit set and a few sockets go with them. They include a 1/4 in. hex-to-square adapter, so the torque screwdrivers can
drive a socket, and a 13 mm crowfoot for the banjos. At 90° to the handle a crowfoot needs no correction. The kit is
about $1,000. That is an estimate from European and UK distributors' prices: no US list price was read. Its eight rows
are in the full BOM's `lines/stock-services.csv`, under the sub-assembly "Assembly tools".

## The size questions, settled

| Question | Answer | Why |
|---|---|---|
| B3: M6 × 60 or × 55 into the 30-3030? | **× 55**, on 30 mm OD fender washers at least 1.6 mm thick (Bolt Depot 2966); 4.0 N·m | An × 60's tip bottoms on the profile's core (the full BOM's hole check: 13.95 mm into a 9.18 mm slot). An × 55 stops 0.2 mm short with a 1.6 mm washer. On the maple, the 30 mm washer carries 4 kN; the 18 mm one first listed carries 1.3 kN. If the top measures under 44.5 mm, add a washer. |
| MK-15c onto the X-VSR20A: M6 × 35 or × 40? | **× 40**; 3.5 N·m | 6.6 mm into the platform's 7 mm grid. MK-15c's own hole table still says × 35 (flag below); the full BOM orders × 40 (Bolt Depot 22525). |
| The 16 brace pivot screws: v4's 16 × M8, or E4's 8 × M8 + 8 × M6? | **8 × M8 × 25** (80/20 11-8525) into the braces' end taps, 13 N·m; **6 × M6 × 18** (11-6518) into 13129 T-nuts on the 45 posts and **2 × 75-3595** in the 30-series cross-beam, 4.5 N·m | Each 14014 pivot takes an M8 into the brace's end tap and an M6 into the face it sits on. |
| The front knee braces' T-nuts: 13049 or 13025? | **13049** (45 series) in the two 45 posts, **13025** (30 series) in the cross-beam; M8 × 16 from the 30-2565 kits, 9 N·m | Both are M8 slide-in T-nuts loaded from the profile's end; the series follows the profile. |
| The box's hinge screws (v4: "M?") | **#10-32 × 3/8 in. stainless button head Torx** (Saginaw 102483) into 10-32 nut plates (102140); 2.0 N·m; T25 | Saginaw's SCE-3918SS hinge kit list. |
| FT-1V's window flange: v4's 6 × M4 flat heads, or the drawing's? | **8 × M5 × 25 flat head** (ISO 10642), 18-8, into MK-13's M5 taps; 3.0 N·m | MK-02h's drawing (holes A) has 8 countersunk holes for M5, and the full BOM orders 8 × M5 × 25 (Bolt Depot 6677). v4's model draws 6 × M4 × 12, so its step shows 6 drawn screws for 8. |
| The heater plates' set screws (PR 473: M3 × 8 dog points for MK-04 and MK-29c, an M3 × 12 cup point for MK-25) | **M3 dog points, 18-8: × 10 for MK-04 and MK-25** (Bolt Depot 25701), **× 5 for MK-29c** (25699); MK-04 once hole D is tapped to the socket (flag below) | Each stops with its shoulder on the rod and its dog in the rod's Ø2.5 dimple (the Ø12.7 tube sits 0.25 mm off center in its Ø12.95 socket once pushed). Their tops then sit 4.5-5.5 mm below MK-04's OD, 1.5-2.5 mm below MK-25's side face and 2-3 mm below MK-29c's OD (estimates). MK-04 D's 9 mm thread can't reach the rod at all. An × 8 stands proud on MK-29c. A cup point seats on the dimple's edge about 0.3 mm in, so it sits higher: the × 12 cup point would stand about 0.9 mm proud of MK-25's side and jam it in its 112.20 × 51.20 bore (0.085-0.115 mm a side). |

## Parts that floated in the model (v4's `out/check.md`)

- **The cover-slide holder (MK-02d, MK-02e):**
  - 4 × M4 × 40 up into MK-02c's taps at 1.6 N·m, over 3 DIN 125 washers each, or one 2.5 mm spacer.
  - Base 5.6 + cover 26.6 = 32.2 mm under the washers, and MK-02c's taps are 6 mm deep, so the × 40 leaves 5.4 mm in the
    thread. The × 35 first ordered left 2.8 mm; an × 40 with no washers would reach the door.
  - The shop-programs run (PR 504) keeps MK-02e at 26.6 mm and gives the same screw, so the length is settled.
  - It now comes after the window stack, so MK-02c no longer waits on it.
- **The lead terminal bracket (MK-17b):** 2 × M3 × 6 into the gland plate's taps (MK-07), after the plate.
- **The LEDs:** each threads onto its SM1T2 coupler, after the coupler.
- **The photodiode branch's optics and cage:**
  - The SM1L15 goes into the cube's top port before the ST1XY-S closes it, because its Ø26.4 bore won't pass the tube.
  - The ER2s' own 4-40 studs go into the cube's cage taps.
  - Each rod is cut to 41 mm from one end; the cut end is drilled #43 and tapped 4-40. The ST1XY-S takes 4 × 4-40 × 1/4 into those ends, 0.35 N·m.
- **The cube to MK-22a (proposed):** 4 × 4-40 × 5/16 into the cube's +x face, 0.5 N·m. This needs MK-22a's holes A
  changed to Ø3.4 with Ø5.5 × 3.0 counterbores. Since #407 the rods stand on the cube, so those holes carry nothing.

## What changed in v4's procedure

[`apply_procedure.py`](apply_procedure.py) patches `procedure.yaml` from v4's copy as of PR 509 (`V4_REF`, commit
`c19d190c`), which already has PR 509's steps for B2's feet.

**Step IDs.** FT-0 to FT-1V keep v4's IDs. S1 and S2 are renumbered in their new order, because the box now goes on in
S1, before the scan head (the first row of the order table below; Sterling, Dec 31: "Move that step and renumber").
Each of the 194 renumbered steps keeps v4's ID as `v4_id` in `procedure.yaml`. The every-step video, its timeline and
the chapter READMEs cite v4's IDs, so they still line up through it. The `renumbered` rows of
[`out/procedure-changes.csv`](out/procedure-changes.csv) list every pair. Its other rows and the tables below give
v4's IDs, while `schedule.csv` and PROCEDURE.md give the new ones. For example, the box is v4's S2-033 and now S1-258,
and the scan head's plate goes on at S1-317 (v4's S1-312).

A fresh `procedure4.py` run would renumber everything: the model has changed since v4 was cut. `procedure4.py` now calls
the same label pass before it writes, so a regeneration keeps the torques and labels. The moves and new steps below are
keyed to v4's IDs and would have to be mapped by hand.

- **Torques:** 156 fastener steps get one. Each also gets its joint's ID and a `torque_tool`. No fastener step from S1
  to FT-1 says "snug". That includes S1-181 and S1-182, now that PR 509 has drawn B2's feet as plates on M8 bolts.
- **B2:** PR 509 gave B2's feet their own steps: the M12 flat heads, the brackets' T-nuts and plate screws, and the
  M8 × 80 bolts through the bench top. The schedule sets their torques and labels rather than adding steps of its own.
  It adds only each bracket's second screw, into the 45 post (S1-181a, S1-182a).
- **Labels (218 type fixes, plus 24 tools, 26 sources, 5 counts, 2 washers and 2 nuts):**
  - 118 add the length and material that v4 left out ("M6 button head (ISO 7380)" becomes "M6 x 12 button head (ISO 7380),
    18-8"). 60 add a T-nut's series. New and fixed screws are written the way v4 writes its own, so PROCEDURE.md's
    count by type lists each screw once (68 types).
  - The window flange's M3 × 20 flat heads were typed "washer", tool "hand".
  - The latch bezels and the 3/32 in. rivets were typed "nut", tool "wrench".
  - The hinge screws were typed "M?".
  - All 16 pivot screws were typed M8.
  - The T-nuts are now named by where they sit (13129 in the 45 posts, 13117 elsewhere; 13049 and 13025).
  - FT-1V's window flange said 6 × M4 flat heads; it is MK-02h's 8 × M5 × 25 (above).
  - Also fixed: the bracket screws' lengths, and the box screws' and banjos' counts.
- **PROCEDURE.md** said every screw was "snug". `procedure_md.py` now says where the torques come from whenever the
  steps carry a joint, and keeps the old note when they don't. Each step's fasteners now end with the torque tool
  (TD-4, say, or TD-2/TD-3 where a nylon nut's drag can take the setting into the next tool). That tool was only in
  `procedure.yaml` before.
- **Order (15 moves), where v4 drove a screw before the part it goes into, or bolted the box down after the scan
  head:**

  | Steps (v4's IDs) | Now after (v4's IDs) | Why |
  |---|---|---|
  | S2-033, then S2-009 to S2-012 | S1-257, so in S1: now S1-258 to S1-262 | The box is bolted to the frame before the scan head goes on ([`shop/box-feet`](../shop/box-feet/README.md) on `claude/desktop-lpbf-fast-track`, decision 8 (a)). With the head on, its lid opens only about 30°, and only an extra-long ball-end key reaches the back screws. The box comes after the frame is squared and leveled (S1-036, S1-180) and opens S1's optics, as in the break plan's Jan 8. Its screws go through its back, so they follow it. |
  | S2-008, S2-013 | S2-031 | The holder and cover slide hang from MK-02c. |
  | FT-0-040, FT-0-041 | FT-0-048 | The lead bracket goes into the gland plate. |
  | FT-0-067, FT-0-073 | FT-0-069, FT-0-074 | Each LED goes onto its coupler. |
  | FT-1V-259, FT-1V-266 | FT-1V-261, FT-1V-267 | The same, when the LEDs move to the cube. |
  | FT-1-031 | FT-1-040 | The bracket plate's screws go into the base rails. |
  | S1-285 | S1-283 | The tube goes in before the ST1XY-S. |

- **New steps (56):** each has a letter after the step it follows (S1-198a), `drawn: false` (no model units), and its
  joint. They cover:
  - #409's parts: B2's post-side bracket screws; B3's T-nuts and hold-downs; B4's chocks and B8's inserts; B9's plates;
    B10's knee braces; C6's tie bars and the cabinet's feet; C6b's table and the cabinet on it.
  - The floating parts' screws, as listed above.
  - The reel's disc, MK-09's support, MK-18's target stand, MK-31, the well block, the cassettes, the stages, the ports
    and the fan.

  `anim4.py` shows a step with no units as a captioned hold of the machine, with the tool, count, type, torque and
  source in its side panel. Each one is its own shot, and a shot is held at least 6 s (`SHOT_MIN`). Planned with v4's
  model (`gate_v4.py --plan`, every chapter), the video grows from 66.3 to 73.0 min (model). Most of the growth is in
  chapter 3 (+3.4 min), chapters 5 and 6 (+1.2 and +1.3 min) and chapter 2 (+0.7 min); chapter 4 loses 0.2 min to
  chapter 3 with the box's five steps. v4's S1 model has no box, so `anim4.py` shows those five as captioned holds too.
  Grouping the new steps, or letting a note share the shot before it, is the video run's call.

**v4's render gate passes on the patched procedure.** `render4.py` runs `check_procedure.gate()` before it draws a
frame. [`gate_v4.py`](gate_v4.py) runs the branch's own check on v4's model units (procedure.yaml's model,
`9b14865ba323`, built from v4's commit), for V4_REF's procedure and the patched one
([`out/render-gate.json`](out/render-gate.json)). Both pass with no hard failures:

- no step before a prerequisite;
- no unit placed twice or never;
- no cable or hose before either end;
- no blocked tool beyond the 19 that v4 already accepted.

The soft findings drop from 24 floats to 18, because the holder, the lead bracket and the four LEDs now come after what
holds them. Refit (3) and access (19) are unchanged. v4's own check files (`out/check.json`, `out/check.md`,
`out/gate.json`) now describe the patched procedure (`gate_v4.py --write-v4`), so PROCEDURE.md lists the 18.

The box's steps now sit in S1, but v4's model draws the box from S2. So `procedure4.check()` adds the units of a step
moved to an earlier stage to every stage from that step's on (`early_units`). The check sees the box from S1-258: on
the rails, holding up what rests on it, and in a tool's way. It judges a moved step's take-offs by the stage that draws
its units, as v4 did. The findings are the same as before the move, under their new IDs. v4's units for the check
are built from commit `014ee172`, whose CAD has the signature `9b14865ba323` (`132be95b`'s hashes differently).

The photodiode branch's cage and optics (S1-290, S1-289, FT-1V-420, FT-1V-421) still float: nothing in v4's model is
within 1 mm of them when they go in. The video will flag them on screen until it is cut from a model that draws them on
the cube. The other 14 floats are not fastener items: the Pi node, gas fittings and regulators, FT-1V's pump and
HEPA housing, the head's hoses, and the hurrySCAN's input mirror.

## Flags for other runs and drawings (not changed here)

- **MK-04 D** (`fab/parts.py`): tap the M3 to the socket, as MK-25 E and MK-29c D are. Drill 14.4 deep, into the
  socket. Today no set screw reaches the rod. Its note still says "M3 x 8 dog point"; it is an × 10 once tapped.
- **MK-25 E** (`fab/parts.py`): its note says M3 × 12; × 10 is right, because an × 12 stands proud of the side face.
  **MK-29c D**'s note gives no length: × 5.
- **MK-22a holes A:** change them to Ø3.4 with Ø5.5 × 3.0 counterbores if the 4-40 cube joint is taken.
- **MK-15c's hole table:** says M6 × 35; × 40 is right, and the full BOM already orders it.
- **MK-09d's table:** says M5 × 25 (B) and × 20 (C), while the full BOM orders × 16. Every one of those lengths leaves at
  least 6 mm of thread, so the torque doesn't change. The length is the BOM's to settle against the taps' depth.
- **B9's plates:** 15 of their 30 M6 go into taps the plate drawings lack.
- **MK-09f:** the head's far-face holes are unknown; the pattern is estimated.
- **The box fan's bracket:** the CAD draws no wall holes. Closed-end M4 rivet nuts are proposed, because they keep the
  purged box sealed.
- **parts.csv L12** (not this run's row) says the drop's top takes "a 30-7059 end tap and an M6 SHCS". 30-7059 is an
  M8 × 1.25 end tap, and the CAD (`lo_parts.fiber_supports`) holds the drop's top with a 30-4302 bracket. The schedule
  follows the CAD (L12-BRK). The same row gives the reel's disc 2 × M6, while the disc has 4 holes (the full BOM's hole
  check); the schedule uses 4 (L12-REEL).
- **The written-procedures run:** owns the substrate disc's fitting order and flatness check. Only its torque is set
  here.
- **The every-step video run:** `ch3/build_storyboard.py` runs on the patched procedure; in a dry run, 765 fields change,
  among them the hinge, latch, banjo and new steps' facts. 77 of them come from the box's move to S1: S1's and S2's
  step counts, S2's fastener table, and a box section in S1. Two things in it are written by hand and need updating from
  [`ch3-banners.csv`](ch3-banners.csv): its gap banners, and the "estimate" tag it puts on every torque. `storyboard.json`
  itself is not changed here. Its beats, v4's `out/timeline.json` and `out/qa/` cite v4's step IDs, so the builder now
  reads the procedure and its check through `v4_id` (it stopped at a renumbered ID otherwise). In chapter 4, v4's
  animation still stages the box as new and never places it, since the box now goes on in S1.
- **The deck plate in S1 (S1-321, v4's S1-316):** v4 sets it on the support rails, where the box now stands, and the
  guide laser's target stand (S1-322 to S1-325a) sits on it. With the box on first, the plate can only go into the box
  on its collar studs, as S2-079 (v4's S2-084, "Move: Deck plate") does later. The procedure's owner should merge the
  two. Nothing else placed in S1 after the box touches it, and the check finds no new blocked tool.
- **The box steps against `shop/box-feet`:** the procedure still mounts v4's Saginaw box with 4 × M6 × 12 inside on
  bonded washers (4.5 N·m), not decision 8 (a)'s Wiegmann layout (2 × M6 × 16 inside on bonded seals, 2 × M6 × 12
  outside through the front tabs). It has no shim check, and its T-nuts go in with the screws rather than into the
  rails before the box. S1-260 and S1-262, which take off and refit a frame bracket screw, were in v4 before the move:
  its model reads the T-nuts as screws along the slot.

## The full BOM (`../bom-full/`)

PR 473 merged into `claude/desktop-lpbf-fast-track` on 2026-12-17, so the schedule's parts go straight into its
sources. [`fold_bom.py`](fold_bom.py) edits 4 lines and adds 17 in `lines/<area>.csv`, and sets the three set-screw rows of
`holes-resolved.csv`, which `gaps.py` checks against the lines. Nothing else in a line file moves. Then bom-full's own
scripts regenerate it ("Re-running" below), and `check.py` finds no errors.

- **Changed lines:** B3's hold-downs move from the 18 mm washer line to their own 30 mm line (Bolt Depot 2966). The
  holder's screws go from M4 × 35 to × 40 (6402). The heater plates' set screws become real dog points: 25701 (× 10)
  for MK-25 and MK-04, and 25699 (× 5) for MK-29c.
- **New lines:** B3's washers; the holder's spacers; the fan's feet (proposed: M4 × 8, washers, closed-end M4 rivet nuts
  and a hand rivet-nut tool); MK-22's 4-40 screws, #43 drill and 4-40 tap; the torque kit (six tools, bits and
  sockets) under "Assembly tools", a sub-assembly added to `lines.py`.
- **Prices:** Bolt Depot's from its pages as read in `reads.csv`. The tools, bits, sockets, 4-40 screws, rivet nuts and
  their tool are estimates, labeled in `price_source`.
- **The effect:** FT-1 is now 459 unique parts (446 before) and about $73,000 on the shop route (about $72,000
  before). The torque kit, about $1,000 (estimate), is most of the rise.

`schedule.py` reads bom-full at a pinned commit (`BOM_REF`, now `9f3f781e`). Its line IDs are positional and move
when lines are added or re-sorted, so `schedule.csv` also gives each line's vendor and part number (`bom_parts`). After
a regeneration, commit it, bump `BOM_REF`, and remap the joints' IDs by part number.

## Re-running

```bash
cd desktop-lpbf/fast-track/fasteners
python schedule.py                    # torques.csv, schedule.csv, holes.csv, ch3-banners.csv, out/check.json
python fold_bom.py                    # the full BOM's line files and hole table (--check: exit 1 if a change is missing)
(cd ../bom-full && python check.py lines/frame.csv lines/enclosure-optics.csv lines/bed-recoater.csv \
    lines/monitoring-safety.csv lines/stock-services.csv --quiet && python bom_full.py && python reconcile.py \
    && python orders.py && python gaps.py && python report.py)
python apply_procedure.py             # v4's procedure.yaml from V4_REF's copy (--check: exit 1 if it is stale)
(cd ../video/v4 && python procedure_md.py)
python gate_v4.py --write-v4 --plan   # needs cadquery and v4's model units (see its docstring)
```

`apply_procedure.py` starts from v4's procedure as committed at `V4_REF`. If another run has edited `procedure.yaml`
since, it stops and names the steps that would change; `--force` writes anyway. `schedule.py` reads bom-full through
git at `BOM_REF`, so a change to the line files reaches the schedule only once it is committed and `BOM_REF` moves.

## Done and not done

Done:

- A torque, labeled, for every joint S1 to FT-1, in 74 classes, with a tool from a six-tool kit. No fastener step from
  S1 to FT-1 in v4's procedure says "snug".
- Each nylon-insert nut's tool reaches its value plus the nut's drag.
- A screw for all 183 holes, in 49 groups, each in a joint.
- The hinge screws' size.
- A joint for each floating part. The holder's screw is settled, as PR 504 has it. The cube-to-plate joint is
  proposed, pending a drawing change.
- The size questions: B3, MK-15c, the pivots, the T-nuts, the hinge, the set screws, FT-1V's window flange.
- #409's B2 (on PR 509's own steps), B3, B4, B8, B9, B10, C6 and C6b in v4's procedure.
- v4's label and order errors.
- The box and its mounting screws go on in S1, after the frame is leveled and before the scan head (S1-258 to S1-262;
  v4's S2-033 and S2-009 to S2-012). S1 and S2 are renumbered, and each changed step keeps v4's ID in `v4_id`.
- v4's render gate passes on the patched procedure (no hard failures; floats 24 → 18), and v4's check files say so.
- An answer for every one of chapter 3's 51 banners.
- In `parts.csv`: B3, E4's pivots, and a note on MON4.
- The full BOM: the schedule's parts folded into `bom-full/`, and the BOM regenerated.
- `procedure4.py` keeps the fixes on a regeneration.

Not done:

- The photodiode branch's cage and optics still float in v4's model (see "v4's render gate" above). Drawing them on
  the cube is a CAD change, not this run's.
- The hand-operations and interference check on FT-1 (banners 3.0007 and 3.0186) is not this run's.
- The drawing flags above are left to the drawings' owners: MK-04 D, MK-25 E's and MK-29c D's notes, MK-22a A,
  MK-15c, MK-09d, B9's taps, MK-09f, and the fan bracket's wall holes.
- `parts.csv` L12's end tap and reel screw count are flagged, not edited: the row isn't this run's.
- The hurrySCAN's mounting pattern (banner 3.0066) is not a fastener item.
- The deck plate's S1 step (S1-321) and the box steps' layout, shim check and T-nuts are flagged above, not redesigned.
- The new BOM lines' tools, bits, sockets, 4-40 screws and rivet nuts are priced by estimate, not vendor reads, and the
  4-40 screws have no part number yet.
