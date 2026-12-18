# P-07d The substrate disc: fitting, flatness check, reconditioning and reuse limit

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18
> (independent review fixes, issue 491).
> Closes the every-step video's gaps at 2:45:06 (beat 7.0025: "Not written: the disc's screw torque, fitting order
> and flatness check") and 2:56:30 (beat 7.0069: "Not written: the reuse limit for a disc").
> **The torque value is the fasteners run's** (issue 476's follow-up 4; issue 485, PR 498, still open on 2026-12-17).
> PR 498's schedule sets it at 0.15 N·m for the Ø40 disc's three M2 flat heads and 0.45 N·m for the T3 substrate's
> four M3 socket heads; this draft uses those values (§3.5, §5) and should be checked against PR 498 when it merges.
> Reviewers: the fasteners run (torque, tool), the shop (reconditioning), the commissioning run (§3's limit).

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked).

## 1. The disc

- **Ø40 bed:** a 6061 disc, Ø39.8 × 6 mm, held to the heater plate by three countersunk M2 screws at r = 17.1 mm,
  outside the Ø30 mm build area; it lifts out with the coupons after a build, so the design says make several
  (*source*: README §3.3). Ten come from one bar (GAPS.md 2.0096; their ST-25Y program and the M2 holes are the shop
  programs run's).
- **Top face:** glass-bead blasted until evenly matte, Ra about 1.5-3 µm, flat to 0.02 mm after blasting; no mirror
  image of a lamp in it (*source*: beat 7.0024 and the back-reflection analysis it cites). A polished or freshly
  machined face sends far more laser light back toward the fiber: about 0.04 W blasted against 0.2-2 W as machined
  (*model*, beat 8.0014).
- **T3 bed:** a 112 × 51 × 6 mm 6061 substrate held from below by two dowels and four M3 screws; the bars come out with
  the plate and the rod, and the substrate is unscrewed on the bench (*source*: README §3.3). §5 covers it.

## 2. Before it goes in: blast, clean, measure (in the shop)

1. **Blast** the top face with fine glass beads at about 2-3 bar (*source*: beat 7.0024) until evenly matte. The bead
   blaster is the shop's (*gap* 7.0024: none in parts.csv; question for the shop, not EHS).
2. **Clean the media off before the disc meets powder** (*source*: beat 7.0069): brush, then wipe with isopropanol
   and lint-free wipes, both faces and the three countersunk holes. A bead left under the disc tilts it.
3. **Check the face:** hold it under a lamp; no mirror image of the lamp (*source*: beat 7.0024).
4. **Measure** on the shop's surface plate: the thickness at three points with a micrometer, and the flatness of the
   top face with the shop's dial indicator on a stand. Feeler gauges can't show 0.02 mm here: the thinnest leaf in a
   metric set sold in the US is 0.03 mm (*source*: Mitutoyo's Series 184 list at Penn Tool, read 2026-12-17). Pass:
   flat to 0.02 mm (*source*: beat 7.0024) and above the reuse limit's thickness (§4).
5. **Mark its id** on the underside (D01, D02, ...) with an etching pen, never a punch: a raised burr would tilt it.
6. **Log** the id, thickness, flatness and reuse count in the disc log ([`forms/disc-log.csv`](forms/disc-log.csv)),
   and bag it until it is fitted.

## 3. Fitting it in FT-1 (Ø40)

**Preconditions:** the laser key out; `ftctl` in IDLE (or SAFE TO OPEN) with no motion command queued or running; the
heaters off and the plate under 60 °C (*estimate*: `ftctl`'s open-plate limit, beat 7.0057); the lid open
([P-07a](07a-hopper-fill.md) §5.3). Powder PPE is needed only if there is loose powder in the box (after a build,
[P-07e](07e-depowder.md) has already cleared it). **The piston is moved only with hands out of the box** (steps 1 and
7), and hands go back in only once it has stopped. Anything beyond these steps (a piston that sticks, the rod's gland)
is [P-06f](06f-lockout-tagout.md)'s lockout of the stages (E4).

**The piston** in the `now` set is the BYU-built screw piston (issue 435); the Zaber X-VSR20A (M2) is `later`
(`budget-35k/README.md`, "Motion"). The steps below move it with `ftctl` (*gap*: `ftctl` has only a Zaber backend,
`control/ftctl/hw/zaber.py`, and still carries the X-VSR20A's 20 mm travel in `config.py`; the screw piston's
step/direction backend isn't written yet).

1. **Hands out of the box, raise the piston** with `ftctl` so the heater plate's face is reachable through the lid
   (*source*: beat 7.0025).
2. **Clean the heater plate's face and its three M2 holes:** brush, then a lint-free wipe with isopropanol. A 63 µm
   grain under the disc tilts its face by about two layers (*estimate*: 63 µm against 30 µm layers).
3. **Check the screws:** three M2 × 8 flat heads, 316 stainless, ISO 10642 (*source*: PR 498's
   `fasteners/schedule.csv`, joint SUB40), threads clean and undamaged. Replace any screw that doesn't run in freely
   by hand. Don't force a screw: the heater plate's M2 threads are in 6061.
4. **Set the disc on,** its countersinks over the holes.
5. **Fitting order,** cold (the plate under 60 °C): number the screws 1, 2, 3 round the disc.
   1. Start all three by hand, two turns each.
   2. Run each down until its head just touches, in the order 1-2-3, with the 1.3 mm hex key held by its short arm
      (ISO 10642's socket for M2; *source*: PR 498's `fasteners/schedule.csv`, SUB40. Bolt Depot's page for the screw,
      24863, refused the runner's read on 2026-12-18, so the delivered screws are checked, below).
   3. Tighten to 0.10 N·m, 1-2-3: the torque screwdriver's lowest setting, about two-thirds of the final.
   4. Tighten to the final torque, 1-2-3, then go round once more at the final torque: a screw that still turns was
      not seated.
   - **Final torque: 0.15 N·m, set cold and never re-torqued hot** (*model*: PR 498's `fasteners/torques.csv`, class
     AL-M2-FH-HOT, VDI 2230's short form with the preload capped for the M2 thread at 200 °C; PR 498 is still open).
     **Tool:** TD-1, a Wera 7430 adjustable torque screwdriver, 0.10-0.34 N·m, with a 1/4 in. hex-shank bit of
     1.27 mm (0.050 in.) (*source*: PR 498's bit set, `bom-full` B0584; its `bom-rows.csv` was folded into `bom-full`).
     Until PR 498 merges, check the value there; the flatness check below still decides whether the disc is fitted well.
   - **The bit is 0.03 mm under the 1.3 mm socket** (*model*), and a loose bit at 0.15 N·m can cam out and round a
     316 screw's small socket. When the screws arrive (Bolt Depot 24863, PR 498's B0193), measure one's socket and try
     the bit in it. **If the bit rocks in the socket, stop:** fit no disc until a 1.3 mm bit for the 1/4 in. holder is
     found (*gap*: PR 498's set has none).
6. **Heads below the face:** lay the straightedge across each head. A head standing above the face catches the
   blade's cord, which runs over it on every stroke. Each head should sit 0.05-0.2 mm below the face (*estimate*); one
   that is proud means the countersink needs recutting (§4). Log the shallowest head (disc log, `head_below_mm`).
7. **Level and flatness check, in the well:**
   1. Hands out of the box, bring the disc's face level with the well top with `ftctl` (its build start, 15.5 mm, is
      an estimate set at commissioning, *source* `control/ftctl/config.py`), **then lower it 0.05 mm** (*estimate*),
      so every gap falls on the feeler set's 0.03-0.10 mm leaves, which step by 0.01 mm (Mitutoyo 184-307S, *source*:
      Penn Tool's page, read 2026-12-17; borrowed from BYU's shops, a row in
      [`tools-and-supplies.csv`](tools-and-supplies.csv)).
   2. Lay the straightedge across the well top over the disc, along x and then along y.
   3. With the feeler gauges, find the gap at the center and near each edge of the Ø30 build area: the thickest leaf
      that slides in with a light drag. If the straightedge rocks on the disc, the face is proud: hands out, lower it
      another 0.05 mm and count that in step 5.
   4. **Pass if every gap is within ±0.02 mm of their mean** (*estimate*: two-thirds of a 30 µm layer, and the blasted
      disc's own 0.02 mm, *source* beat 7.0024). If not, take the disc off, clean both faces again, and refit. If it
      fails twice, check it on the surface plate (§2.4).
   5. **The build start:** the mean gap less the amount lowered is how far the face sits below flush at 15.5 mm (a
      thinner, reconditioned disc sits lower). If that is more than 0.01 mm (*estimate*: one leaf step), move the
      start by it and use that as this build's start. Today that is a value typed into `ftctl`'s
      `Motion.piston_build_start_mm`; a per-disc setting is a request for the supervisor-features run.
8. **Log** the disc's id against the build.

## 4. After the build: recondition, and the reuse limit

Once the coupons are off ([P-07g](07g-coupon-removal.md)):

1. **Measure the bow** of the used disc on the surface plate, before anything else, and log it: it is the only record
   of how much the build stressed the disc.
2. **Skim the top face** on the ST-25Y or a mill, taking off the coupons' stubs and the fused layer under them: about
   0.3 mm below the old face (*estimate*: the first layers melt into the disc; measure the fusion depth on the first
   sectioned coupons and correct this). Hold the face flat to 0.02 mm and parallel to the underside. Log the depth taken
   off (disc log, `skimmed_mm`).
3. **Recut the three countersinks** so the heads sit 0.05-0.2 mm below the new face (§3.6). Skimming the face makes
   the heads stand proud by the depth removed.
4. **Blast, clean, check, measure and log** (§2).

**Reuse limit (draft): retire a disc at the first of these.**

| Limit | Value | Why |
|---|---|---|
| Thickness after skimming | under 5.0 mm (*estimate*) | The plate stack's heat capacity and the build start were modeled with a 6 mm disc (20 g, *source* `control/ftctl/config.py`); 5.0 mm keeps the disc's bending stiffness above about 58 % of a new one's (*model*: stiffness goes as thickness cubed) and its start 1 mm higher at most |
| Bow after a build | over 0.1 mm (*estimate*) | A disc that bows that much has yielded; skimming hides it until the next build |
| Flatness after skimming | can't be brought to 0.02 mm | §2.4's pass mark |
| Cracks, or countersinks and threads that recutting can't clean up | any | - |
| Alloy | one alloy per disc | A disc used under one alloy stays with that alloy, so no powder or fused metal carries over (*estimate*) |

At about 0.3 mm a skim (*estimate*), a new 6.0 mm disc takes three skims before the 5.0 mm limit
(6.0, 5.7, 5.4, 5.1 mm), so **about four builds a disc**, and ten discs from one bar give about forty builds
(*estimate*). Revisit both numbers after the first ten discs: the log ([`forms/disc-log.csv`](forms/disc-log.csv))
has what's needed.

## 5. T3 substrate (summary)

The plate and the rod come out together, lifted 104 mm out of the bore (*source*: README §3.3; the CAD's bed swap
lifts them clear with the cover-slide holder on, which beat 7.0071 has off: only the T3 block needs it off), and the
substrate is unscrewed from below on the bench ([P-07e](07e-depowder.md) §3, the T3 bed). Fit it on the bench, cold, in
the same order as §3.5 (by hand; seated; part torque; full torque, crosswise over the four), over its two dowels:
four M3 × 25 socket heads, 316, at 0.45 N·m with TD-2, a Wera 7440 (0.3-1.2 N·m), and a 2.5 mm hex bit; the part
torque is 0.3 N·m, TD-2's lowest setting (*estimate*, as PR 498 labels it: `fasteners/torques.csv`, class
AL-M3-SH-HOT, joint T3-SUB; still open). The level check (§3.7) and the reuse limit (§4) are the same, over the
104 × 13 mm bar blanks instead of the Ø30 area.
