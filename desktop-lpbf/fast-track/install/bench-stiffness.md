# Bench stiffness: decision 9's fix, modeled and priced, and the reel moved to the wall (#494)

This note closes two beats of the every-step video:

- **Beat 5.0030:** "Below the 60 Hz minimum on this bench (33.7 Hz). Decision 9's fix isn't priced."
- **Beat 5.0034:** "Not done: damping the reel or moving it to the wall (33.6 Hz, in the fans' band)."

The FE work follows the models in [`../analysis/out/fea/fixturing.md`](../analysis/out/fea/fixturing.md):

- `ft_fixture.py`, floor `pedestal`, new in this branch;
- `ft_mast.py`, cases `fixed409_noreel` and `reel_wall`.

Results land in the same `struct-fixture.json`, `struct-mast.json`, summary chart and tables. Every number is labeled
source, model (FE or a calculation) or estimate.

## Short answer

- **Decision 9's fix works, and it takes both of its halves:**
  - **a welded steel pedestal** from the slab up under the bench top, under the machine;
  - **a welded steel gantry frame** in place of the T-slot one.

  Together they put the first mode that moves the spot on the bed at **81.9 Hz** (model), or **80.9 Hz** with MK-09
  at its real 10.37 kg. That is over the 60 Hz minimum and above the 46–72 Hz band. Each half alone falls short:

  | What is built | First such mode (model) |
  |---|---:|
  | The pedestal under the T-slot frame as drawn | 41.6 Hz (39.0 Hz with MK-09 at 10.37 kg) |
  | The pedestal under welded or doweled aluminum | 48.5 Hz |
  | The welded steel frame on the Global bench, best case | 56.5 Hz |
- **Price (estimate):** about **$1,000–2,000 for the pedestal** and **$2,500–5,000 for the welded steel frame**, so
  $3,500–7,000 in all, plus 4–8 weeks.
  - The frame is the larger cost. Every T-nut mount on the T-slot frame (stages, box, head, braces) has to be
    redesigned as drilled-and-tapped pads or welded tabs.
- **The cooling skid moves.** Its drip tray sits under the bench's left half in the CAD (x −835 to 79 mm), across the
  pedestal's footprint (x −375 to 320). It goes beside the bench instead. Where depends on CB 154's layout, which
  isn't measured.
- **Recommendation:**
  - Keep decision 9's order: build the T-slot frame as drawn on the anchored bench for the first coupons, and
    tap-test it ([`../analysis/out/fea/struct.md`](../analysis/out/fea/struct.md) 4c).
  - If the spot rings, order the pedestal and the welded steel frame together. Neither one alone is worth buying.
  - What is worth doing now: put the skid beside the bench, not under it. Then the pedestal can go in later without
    replumbing.
- **The reel: move it to the wall.** Without the reel, the mast's first mode is the drop at **53.8 Hz** (model), out of
  the fans' and pump's 23–40 Hz band.
  - With the reel, the first mode was 33.6 Hz.
  - The reel on its own on the wall is at 294 Hz.
  - The mast's first two modes (53.8 and 68.2 Hz) sit in the 46–72 Hz band, as 47.1 and 67.2 Hz did with the reel.
    The mast carries the fiber, not the beam, so that matters little (fixturing.md §4).
  - Cost: about $20–40 (estimate) for four anchors and spring nuts. The two channel pieces come from the 10 ft
    Unistrut stick B5 already buys.

## 1. The pedestal

The pedestal isn't in the CAD yet. Its dimensions are `ft_fixture.PED`.

| Part | What | Mass (calc.) | Basis |
|---|---|---:|---|
| Top plate | 1 in. (25.4 mm) A36 plate, 695 × 453 mm, under the machine's footprint (`MPLATE_XY`: the front-post foot plates and the base frame, 12 mm over each), against the maple's underside | 62.8 kg | modeled |
| Legs | four 3 × 3 × 1/4 in. A500 square tubes, 832 mm, one under each corner, outer faces 10 mm in from the plate's edges | 46.3 kg | modeled |
| Bracing | an X of 2 × 2 × 1/4 in. A36 angles in each of the four faces, each end 60 mm from the legs' ends, welded on gussets: 930 mm in the long faces, 796 mm in the short | 32.8 kg | modeled (axial springs, their mass at their ends) |
| Base plates | four 6 × 6 × 1/2 in. plates, each on two 1/2 in. concrete anchors | 9.3 kg | modeled as each foot on 100 kN/mm and 10 kN m/rad (estimate, as the bench's B7) |
| Into the bench | the machine's foot plates (B2) and hold-downs (B3) bolt through the maple into the plate (their bolts get longer, about M8 × 120 and M6 × 90), plus eight 3/8-16 around the plate's edge, counterbored in the maple, tapped in the plate | – | estimate |
| **Total** | | **about 151 kg** | |

How it goes in, because the bench's lower rails, 6 in. above the floor, ring the floor space:

1. Set and anchor the pedestal first.
2. Build the bench's frame around it.
3. Shim the pedestal's base plates until its top plate is level with the bench's top rails, within the top's level
   tolerance ([`bench-assembly.md`](bench-assembly.md) §2). Then grout under the base plates.
4. Lower the maple onto both, and through-bolt it to the plate.

The plate's eight edge bolts and the machine's own bolts are what make the maple and the plate act together. The FE
bonds them over the whole face, so its numbers are an upper bound for a bolted joint (the same caveat as fixturing.md's
plate cases). A layer of epoxy grout between the maple and the plate comes closest to the model.

**The anchors.** These are two 1/2 in. anchors per base plate, eight in all, of the kind EHS confirms for B7
([`bench-assembly.md`](bench-assembly.md) §3). Like B7, they depend on the slab: its thickness, whether it is at grade,
and the edge distances are open with EHS and whoever measures CB 154.

## 2. What the model gives

`ft_fixture.py runs 12 25 g4b_pedestal_…` (C3D10, 12 mm on the frame, 25 mm on the bench, as every row of fixturing.md
§3). The equipment on the bench is as in the anchored cases: the laser, the cabinet on its stand, the PC, the gas panel
and the O₂ analyzer. The bench's legs stay anchored (B7).

| Support | Frame and fixturing | Modes 1-4 (Hz) | First mode with the spot moving >= half (share) | Machine modes in 23-40 Hz (share) | Machine modes in 46-72 Hz (share) |
|---|---|---|---|---|---|
| rigid bench top | **+ B10 knee braces (as the CAD draws)** | 32.2, 46.5, 59.3, 75.2 | **46.5** (0.78) | 32.2 (0.18) | 46.5 (0.78), 59.3 (1.68) |
| rigid bench top | welded steel (the same joints, steel members) | 52.1, 70.1, 102.1, 109.5 | **70.1** (0.74) | none | 52.1 (0.12), 70.1 (0.74) |
| Global bench | **anchored, + B10 (the design as drawn)** | 9.4, 10.4, 18.3, 24.8 | **33.7** (0.53) | 24.8 (0.30), 29.9 (0.26), 33.7 (0.53), 38.6 (0.61) | 46.5 (0.80), 59.2 (1.64), 70.9 (1.93) |
| Global bench | anchored, welded steel, 2 in. steel plate in the top | 7.5, 8.4, 17.8, 27.0 | **56.5** (0.61) | 27.0 (0.33), 37.6 (0.16) | 56.5 (0.61), 64.5 (0.15) |
| pedestal (#494) | T-slot as drawn (B10) | 25.4, 27.6, 36.8, 41.6 | **41.6** (0.61) | 25.4 (0.11), 27.6 (0.14), 36.8 (0.23) | 51.0 (0.75), 59.1 (1.67), 64.7 (1.71) |
| pedestal (#494) | the same, MK-09 at 10.37 kg | 24.5, 27.4, 35.9, 39.0 | **39.0** (0.66) | 24.5 (0.17), 27.4 (0.25), 35.9 (0.41), 39.0 (0.66) | 50.9 (1.05), 56.9 (1.56), 63.4 (1.90), 72.0 (1.38) |
| pedestal (#494) | welded or doweled aluminum | 26.7, 28.8, 45.4, 48.5 | **48.5** (0.54) | 26.7 (0.06), 28.8 (0.04) | 48.5 (0.54), 56.3 (0.29) |
| pedestal (#494) | **welded steel** | 26.1, 28.1, 45.2, 47.9 | **81.9** (0.68) | 26.1 (0.04), 28.1 (0.03) | 47.9 (0.35), 59.4 (0.17) |
| pedestal (#494) | **the same, MK-09 at 10.37 kg** | 25.9, 27.9, 44.6, 46.8 | **80.9** (0.98) | 25.9 (0.04), 28.0 (0.05) | 46.8 (0.38), 58.7 (0.24) |

The first four rows are fixturing.md's, for comparison. The baseline reproduced on this runner: rerunning the design
as drawn gave 33.7 Hz again (257,933 nodes against the repo's 258,385; the repo's entry is kept).

What the rows say:

- **The pedestal removes the bench's softness.**
  - The bench's own rocking modes (9.4 and 10.4 Hz on the anchored bench) rise to 25–28 Hz.
  - The design-as-drawn's first spot-moving mode rises from 33.7 to 41.6 Hz.
  - The T-slot frame then reaches no more than it does on a rigid top (46.5 Hz). From here on the frame is the
    limit, as fixturing.md's rigid-top rows already showed.
- **On the pedestal, welded steel goes past its rigid-top value**: 81.9 Hz against 70.1. That is not the frame
  getting stiffer.
  - Our reading of the mode lists: the rigid-top case's 70.1 Hz mode (the gantry swaying in x) becomes, on the
    pedestal, a sway that moves the bed with the head. The bed follows the bench top and the pedestal, and that mode's share falls under one half:
    59.4 Hz at 0.17.
  - The share cut (0.5, with the machine taking part) is fixturing.md's own metric.
  - The modes under 0.5 still move the spot somewhat: 45.2 Hz at 0.25, 47.9 at 0.35, 59.4 at 0.17. The 47.9 and
    59.4 Hz modes are in the 46–72 Hz band. A tap test on the built machine should look at them.
- **The 25–28 Hz modes in the fans' and pump's band** are the bench, the machine and the pedestal swaying together.
  Their spot shares are 0.03–0.05, so they don't move the spot on the bed. The pedestal's narrow side (453 mm,
  357 mm between leg centers) and its anchors set them. A wider base in y would raise them if a tap test shows them
  mattering.

## 3. The reel (beat 5.0034)

`ft_mast.py run fixed409_noreel 8 6` and `run reel_wall 8 6`:

| Case | Mesh (members / disc, mm) | Modes 1-4 (Hz) | Mode 1: where it moves most |
|---|---|---|---|
| **as drawn after #409: plate, the boom's end tied to the wall (two M6: yaw held), drop tie, 1/4 in. disc** | 8 / 6 | 33.6, 42.4, 47.1, 67.2 | reel |
| **the reel moved to the wall (#494): the mast as drawn after #409 without it** | 8 / 6 | 53.8, 68.2, 78.0, 117.1 | drop |
| **the reel on its own on the wall (#494): the 1/4 in. disc on four 1/4-20 at a 200 mm square, the wall rigid** | 8 / 6 | 293.7, 454.0, 454.1, 513.7 | reel |

- **Moving the reel takes its 33.6 Hz mode out of the 23–40 Hz band**, and the mast's 42.4 Hz mode with it. The
  mast's first mode is then the drop, at 53.8 Hz.
- **The 46–72 Hz band still holds two of the mast's modes** (53.8 and 68.2 Hz), as it held 47.1 and 67.2 Hz before.
  The mast carries the process fiber, and the fiber is slack from the reel to the head. So these shake the fiber's
  jacket, not the spot (fixturing.md §4).
- **The reel on the wall is at 294 Hz** on four screws into a rigid wall. A real wall and its anchors are softer, but
  they would have to be about 25 times softer to bring it down to 60 Hz (estimate: f ∝ √k).
- **Why not damp it in place?** A sorbothane pad under the disc adds damping, not stiffness. A modal model can't show
  damping, so we couldn't check it. A pad would also leave the reel on the mast's side at about 34 Hz, where the fans
  and pump drive it. Moving it costs less and is certain.

**The mount.**

- **Hardware:**
  - two 300 mm pieces of Unistrut P1000, horizontal, 200 mm apart, on the wall beside B5's boom tie, each on two
    3/8 in. anchors;
  - four 1/4-20 spring nuts and screws through the reel's 1/4 in. disc. The disc's four holes are already there,
    from its mast mount.
- **The fiber** comes off the reel onto the boom's back end at the wall tie, then along the boom and down the drop as
  before.
- **The reel's ring is unchanged** (12 in., 152 mm radius), so the fiber's bend radius doesn't change.
- **Cost:** the channel comes from B5's 10 ft stick, of which B5 uses 300 mm. Anchors, spring nuts and screws are
  about $20–40 (estimate).
- **The wall:** `WALL_Y = 700` is assumed, as for B5. If there's no wall there, the floor-anchored post that B5's note
  allows for takes these channels too.

## 4. Price (estimate)

| Item | Low | High | Basis |
|---|---:|---:|---|
| Pedestal steel: the plate cut and drilled, tube, angle, base plates | $450 | $800 | estimate (about 150 kg of steel; the plate's drilled and tapped holes) |
| Pedestal fabrication: fit-up and welding, gussets, primer and paint | $500 | $1,000 | estimate (a local shop, 6–10 h) |
| Pedestal anchors, shims, grout, the maple's eight bolts, longer B2/B3 bolts | $80 | $150 | estimate |
| **Pedestal** | **$1,030** | **$1,950** | about $1,000–2,000 |
| Welded steel gantry frame: 30 × 30 × 3 mm or 1-1/4 × 1/8 in. A500 tube in the T-slot frame's layout, jig-welded, stress-relieved, mounting pads machined after welding | $2,000 | $4,000 | estimate |
| Redesign of every T-nut mount (stages, box, head, braces) as tapped pads or tabs, and its drawings | $500 | $1,000 | estimate (or our own design time) |
| **Welded steel frame** | **$2,500** | **$5,000** | |
| **Decision 9's fix** | **about $3,500** | **about $7,000** | plus 4–8 weeks for fabrication |

These rows are in [`bom-rows.csv`](bom-rows.csv) at zero quantity, as an option, for PR 473's `bom-full/` to take in.
Quotes could come through Xometry (CLAUDE.md's Xometry section) once the welded frame is drawn. No drawing exists
yet, so none was asked for.

## 5. Open

- **The tap test on the built machine** (struct.md 4c) decides whether the fix is needed. The FE's shares are a
  model.
- **The welded steel frame isn't drawn.** Its FE is "the same sections in steel, every joint rigid" (fixturing.md §6),
  a bound. A drawn frame needs its own run.
- **The pedestal's anchors, the slab and the room's layout** (the skid's new place) are open with EHS and whoever
  measures CB 154.
- **The maple-to-plate joint** is bonded in the model; bolted, it is softer. Its effect wasn't run.
