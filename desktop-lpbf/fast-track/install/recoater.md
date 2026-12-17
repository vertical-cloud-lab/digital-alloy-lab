# The recoater: a breakaway cord flap, a cover over the stage and a stall-force limit (issue 494)

The every-step video's chapter 8 shows this gap at beat 8.0080: "Not designed yet: the breakaway blade mount and the
cover over the stage". The reliability study's change for its row R3 (`../../reliability/causes.csv`) reads: "a
breakaway blade mount (magnets or a shear pin), a sheet or bellows cover over the stage, and a low stall-current
limit". It estimates $150–450 for them. This note designs all three for FT-1's T3 bed. The numbers come from
[`recoater_calc.py`](recoater_calc.py) → [`out/recoater.json`](out/recoater.json). Each is labeled **source**,
**model** or **estimate**. Nothing here is in the CAD yet (§6).

![The breakaway cord flap and the brush-sealed slot](out/recoater-sketch.png)

## Under the cap

FT-1's hardware has a $35,000 cap with $32 left ([`../budget-35k/`](../budget-35k/README.md)). So the flap and the
brush wait for a later budget: about $103 in parts with spares (the midpoints of the rows below, estimate), plus
2–3 h of shop time for MK-28g. Until then:

- **Set the stall-force limit now (§4).** It is a setting, so it costs nothing, and it does most of the protecting:
  it cuts the crash moments from 2.4 and 0.75 N·m to 1.0 and 0.3 N·m (model). Set it with Zaber Launcher, and check
  that the stage keeps it through a power cycle.
- **A gauge isn't needed to set it.** The stage stalls at the same force in either direction. So a spring or luggage
  scale from the lab, hooked to the cord's middle and tied back to the frame, reads the stall force as the stage
  pulls away. Buy R3g ($45) only if the lab has no scale that reads 10 N to about 0.5 N.
- **MK-28c, the clamp, stays.** A crash can nick the cord or move its setting, so check the cord's contact after any
  crash, as chapter 8's restart does.
- **The stage's slot stays open.** Clean the MK-12 shield and its slot at each turnaround, with the box's other
  powder surfaces: powder in the slot is what harms the stage (§1).

## Short answer

- **A crash can't break FT-1's stage by force alone.**
  - The X-LSM150B pushes 25 N at most (source: Zaber, as recorded in `cad/ft_vendor.py`).
  - Stalled against a part at the cord, that puts 2.4 N·m of yaw and 0.75 N·m of pitch on its carriage (model). The
    cord's center is 97.5 mm from the stage's axis and about 30 mm above its guide.
  - That is 61 % of the 4 N·m pitch rating Zaber gives. The yaw rating isn't in the repo's record (§1).
- **What harms it is powder,** and a crash's real cost is elsewhere:
  - The stage's lead screw and guide sit under the MK-12 shield, whose 12 mm slot is open along all 196 mm of travel.
  - A crash nicks the cord or moves its setting, and usually scraps the part. That is what the video's chapter 8
    expects: what curled once will curl again.
- **Three changes:**
  1. **A stall-force limit (a setting).** Lower the stage's run current so it stalls at about 10 N (estimate). That
     is 2.6 times the 3.9 N a stroke needs (estimate), and it cuts the crash moments to 1.0 and 0.3 N·m. Set it with
     a force gauge (§4).
  2. **A breakaway cord flap, MK-28g, replacing the clamp MK-28c.**
     - The clamp is extended up wall A to z 70. It hangs on two M2 hinge pins at z 66, and two SmCo magnets at z 33
       hold it flat.
     - About 6 N at the cord swings it out to a stop at about 15°, lifting the cord about 2 mm over whatever it hit.
       Gravity and the magnets bring it back.
     - It stays seated against the dosing vibrator, which spins about 35 N (estimate), with a 3.5× margin. Against
       the spreading drag (1 N at most, estimate) the margin is 6×.
  3. **A brush-sealed slot over the stage, added to MK-12.** One strip brush lies on the shield with its bristles
     across the whole slot, their tips on the skirt's rim. The carriage bracket's upright parts them as it passes.
- **Cost (estimate):** about $70–150 in parts and 3–5 h of shop time, inside the study's $150–450.
- **Open:** the CAD and the flat patterns, which other runs are editing now. Also the Ø40 hopper's clamp (MK-08c),
  which takes the same flap, and the bench tests in §5.

## 1. What a crash does to FT-1

| Force at the cord | Yaw on the carriage (× 97.5 mm) | Pitch (× 30 mm) | Yaw as a share of the 4 N·m pitch rating | When |
|---|---:|---:|---:|---|
| 25 N | 2.44 N·m | 0.75 N·m | 61 % | the stage's maximum thrust (as drawn) |
| 10 N | 0.98 N·m | 0.30 N·m | 24 % | with the stall-force limit (§4) |
| 6 N | 0.58 N·m | 0.18 N·m | 15 % | the flap releases (§2) |

- **Basis.**
  - The lever arms are from the CAD (model: `cad/ft_model.py`, RC150 at y 106, the T3 plate's center at y 8.5).
  - The 30 mm height is an estimate: the 40 mm well block on the deck, with the carriage's top 21 mm over the deck.
  - The 4 N·m is the X-LSM100B's pitch rating. The X-LSM150B is the same family with a longer channel, but check
    its sheet. **Ask Zaber for the yaw and roll ratings,** which the repo's record lacks.
- **The thrust a stroke needs: about 3.9 N (estimate).** That is the cord leveling a dose (0.1–1 N), the brush's
  drag (0.2–2 N, §3) and accelerating the 0.45 kg that moves (0.9 N at 2 m/s²).
- **The stage's own protections stay.** Zaber's stall detection (`STAGE_FAULT`) stays as it is. PR 510's
  per-stroke log of position error and current stops on a jump.

## 2. The breakaway cord flap (MK-28g)

**What it replaces.** MK-28c is a 4 × 57 × 40.5 mm clamp on the outside of wall A, from z 1.5 to z 42. It holds the
Ø3 silicone cord in a slot along its bottom edge, and two M2 × 3 screws at z 36 fix it from inside the hopper
(`fab/parts.py` mk28). Wall A is 0.79 mm 304 sheet. The hopper's V starts at z 30.

**The flap:**

| Item | Value | Basis |
|---|---|---|
| Body | 6061, 4 × 57 × 70 mm (z 0 to 70), the same cord slot as MK-28c along its bottom, two 2.2 mm-wide windows to lighten it | proposal |
| Mass | 25–30 g | estimate |
| Hinge | two M2 × 8 SHCS from inside the hopper through wall A at z 66, y ±20, each with a Ø3 × 5 mm 304 sleeve as the pin, a washer and an M2 nylon-insert nut outside. Ø3.1 holes in the flap. The flap is captive, so it can't fall onto the plate. | proposal |
| Magnets | two Ø8 × 3 mm SmCo (Sm₂Co₁₇) discs bonded into pockets in the flap's inner face at z 33, y ±20 | proposal. SmCo because the hopper crosses the 200 °C plate: Sm₂Co₁₇ keeps its strength to about 300 °C, N42SH to 150 °C. |
| Striker | 430 stainless strip, 57 × 8 × 1.0 mm, bonded to wall A's outside at z 29–37. 304 isn't magnetic. | proposal |
| Lever arms | cord 64.5 mm below the hinge; magnets 33 mm below it | model |
| Release force at the cord | 6 N, set with Kapton shims between the magnets and the striker | target (estimate): 6× the spreading drag, a quarter of the stage's 25 N |
| Magnet pull this needs | 11.7 N for the pair at the seated gap | calc: 6 × 64.5 ÷ 33. Two Ø8 × 3 SmCo on 1 mm of 430 give roughly 10–18 N (estimate), so the shims trim it. |
| Against the vibrator | it holds 387 N·mm; the vibrator shakes 111 N·mm out of it: **3.5×** | calc. The QFF-130DHVZ's 6.9 g eccentric at 3.8 mm and 11,000 rpm spins about 35 N. On 0.30–0.45 kg of hopper that is 77–116 m/s² (estimate, rigid). Its axis is along y, so its force lies in x–z, the flap's release direction. |
| Stop | the 4 mm stub above the hinge meets wall A across the 1 mm striker gap at about 15° | calc |
| At the stop | the cord rises 2.0 mm and moves back 16 mm | calc. The hopper's lips are 1.0 mm above the powder plane (`fab/parts.py`), so any curl over 1 mm hits the lips first. The stall-force limit covers that case. |

**Direction.** The cord sits on the hopper's −x side and trails the slit as the stroke runs to +x from the left
park (`control/README.md` §1.5). So a curl the cord meets pushes it toward −x, away from wall A, which is the way the
flap opens. The return stroke only repositions, over the same layer, before the plate steps down
(`two-sided-recoat/`). A curl pushing the other way is stopped by the hopper and the stall-force limit.

**Self-resetting.** Once past the obstacle, gravity swings the flap back and the magnets snap it home. A small curl
costs one streak. A curl that stays up hits again on the next stroke. The camera's spread check and PR 510's
per-stroke current log then stop the build.

**The cord's height after a release** is set by the hinge pins, not by the magnets. The Ø3 sleeve in a Ø3.1 hole
lets it move 0.05 mm at most (estimate). The silicone cord is set with a little interference, so that is inside what
it absorbs. Check it with the restart's dry stroke, as chapter 8 does after a crash.

**What changes in the hopper set:**

- **MK-28a (wall A):** two more Ø2.2 holes at z 66, y ±20 in the flat pattern. The holes at z 36 are no longer used,
  and plugging them with RTV keeps powder in.
- **MK-28c becomes MK-28g:** machined, or cut flat as three stacked plates the way the flat route builds MK-28c
  (`flat/README.md`), with the magnet pockets in the inner plate.
- **The Ø40 hopper's clamp (MK-08c)** takes the same flap. It isn't sized here.

## 3. The cover over the stage

**Now:** MK-12 is a bent 304 sheet (0.91 mm) over the X-LSM150B, 50 mm wide and about 217 mm long. It has a skirt
down to the deck on the bed's side and a slot from yr − 24 to yr − 12 for the carriage bracket's upright, which is
8 mm thick (`cad/ft_model.py`). The slot is open over the lead screw and guide for its whole length. It sits 1 mm
inside the skirt's top edge, so the shield on the bed's side of it is just a 2 mm rim.

**Options:**

| Option | Verdict | Why |
|---|---|---|
| Bellows on both sides of the upright | doesn't fit as drawn | for a 152 mm stroke a bellows extends to about 154 mm and closes to 25–30 mm at best (estimate), while the slot leaves 2 mm at each end of travel. The shield would need about 30 mm more at each end, and the box's deck and the exhaust hoses are tight there. |
| A sliding plate on the upright | doesn't fit | to cover the slot at both ends of travel it would be about 350 mm long and stick out up to 250 mm past the shield |
| A steel band over the slot, lifted over the upright by rollers (the strip seal of a rodless cylinder) | works, but more parts | two rollers and a band guide on the bracket, and a band to tension |
| **A strip brush across the slot** | **chosen** | off the shelf. It fits MK-12 as drawn, its backing also works as a lip, and it costs about $20–40 (estimate). |

**The brush:**

- **The brush itself:** an aluminum-backed strip brush 8 in. (203 mm) long, with 3/4 in. (19 mm) trim. Use a
  conductive or static-dissipative nylon fill, or fine 304 wire, so it doesn't charge against the anodized upright.
- **How it lies:** on its side on the shield's top, its backing 6 mm back from the slot's far edge (yr − 12). Its
  bristles reach across the whole 12 mm slot to rest on the skirt's rim at yr − 25.
- **The holder:** an aluminum angle, 1/2 × 1/2 × 1/16 in., riveted to the shield with three 3/32 in. blind rivets
  (the hopper's rivet size), with the brush's backing bonded in it.
- **Height:** it stands about 7 mm proud of the shield, so powder sliding on the shield can't reach the slot. The
  arm is far above.
- **Where the bracket's corner meets it:** the bent bracket's inside corner comes within 0.93 mm of the slot's edge
  (`flat/out/flat_b.md`) and rises a few millimeters through the slot, so the bristles part there too.
- **Drag:** 0.2–2 N on the upright (estimate). Measure it on day 1 from the stage's current, with the brush and
  without (§5). It must stay well under the 10 N stall-force limit.
- **Fine powder** (15–45 µm) still gets through a bristle pack in small amounts. The brush cuts the open area and
  stops what slides along the shield. If the stage's current log shows rising friction between services, the band
  seal is the next step.

## 4. The stall-force limit

- **Setting:** lower the X-LSM150B's run current (Zaber's `driver.current.run`) until the carriage, pushing
  against a push-pull force gauge at the cord, stalls at about 10 N. Check that a normal stroke at the commanded
  speed still runs with the brush fitted and a dose on the plate.
- **Recording it:** keep the value in ftctl's stage settings, which belong to the supervisor run (PR 510), so a
  controller swap restores it. The value is set on the bench; nothing in the repo fixes it yet. ftctl already scales
  a stage's run current for the piston's stall-margin test (`ZaberAxis.set_run_current` in
  [`../control/ftctl/hw/zaber.py`](../control/ftctl/hw/zaber.py)), so the recoater's limit can use the same call
  at startup.
- **Why 10 N:** 2.6 times the 3.9 N a stroke needs (estimate). At 10 N the crash moments fall to a quarter of the
  pitch rating (§1).

## 5. Fitting and setting, on the bench

1. Fit the striker and the flap. With the hopper empty, hook a 0–10 N push-pull gauge on the cord's middle and pull
   it toward −x. The flap should release at 6 ± 1 N. Add shims to lower that, or remove them to raise it.
2. Fill the hopper and run 20 parked doses with the vibrator. The flap must not move: watch it with the camera, or
   put a dab of paint across the joint and check it afterward.
3. Push the cord back by hand to the stop and let go. It must return and seat. Then run a dry stroke and check the
   cord's contact along the plate, as the restart in chapter 8 does.
4. Measure the brush's drag (§3) and set the stall-force limit (§4).
5. Add the flap and the brush to the maintenance checks: wipe the seats at each turnaround, and replace the brush
   when it no longer reaches the rim.

## 6. Not done here

- **The CAD** (`cad/ft_model.py`'s recoater block), **`fab/parts.py` mk28 and mk12, and the flat patterns.** Other
  runs from issue 476's follow-ups are editing these now, so this note and the sketch carry the design for the next
  CAD pass.
- **The Ø40 hopper's flap (MK-08c)** and FT-1V's MK-12b shield.
- **Zaber's yaw and roll ratings** for the X-LSM150B (§1).
- **The bench tests in §5.**

## Parts (rows for [`bom-rows.csv`](bom-rows.csv), all `later`)

| Ref | Part | Qty | Price | Basis |
|---|---|---|---|---|
| MK-28g | Breakaway cord flap, 6061, 4 × 57 × 70 (machined, or three flat plates as MK-28c) | 1 | shop time, 2–3 h | estimate |
| R3a | SmCo (Sm₂Co₁₇) disc magnets, Ø8 × 3 mm | 2 (+2 spare) | $3–6 each | estimate |
| R3b | 430 stainless strip, 1.0 mm, cut 57 × 8 | 1 | $10–20 (shim stock) | estimate |
| R3c | Hinge: M2 × 8 SHCS, Ø3 × 5 mm 304 sleeves, M2 washers and nylon-insert nuts | 2 sets | $5–10 | estimate |
| R3d | High-temperature epoxy (rated ≥ 150 °C) for the magnets and the striker; Kapton shims | 1 | $15–25 | estimate |
| R3e | Strip brush, aluminum back, 3/4 in. trim, conductive fill, 8 in. long | 1 (+1 spare) | $10–25 each | estimate |
| R3f | Aluminum angle 1/2 × 1/2 × 1/16 in., 8 in.; 3 × 3/32 in. blind rivets | 1 | $5–10 | estimate |
| R3g | Push-pull force gauge, 0–10 N (if the lab has none) | 1 | $30–60 | estimate |

## Sources

- Zaber X-LSM-E series: 25 N continuous thrust, 4 N·m pitch, as recorded from Zaber's datasheet in
  [`../cad/ft_vendor.py`](../cad/ft_vendor.py); documents at <https://www.zaber.com/products/linear-stages/X-LSM-E/documents>
- The recoater's geometry: [`../cad/ft_model.py`](../cad/ft_model.py) and [`../fab/parts.py`](../fab/parts.py) (mk28,
  mk12), as of this branch
- The vibration motor (QFF-130DHVZ-12290, 11,000 rpm, R9 × 7.2 weight): row M3 of [`../parts.csv`](../parts.csv),
  and its vendor model in [`../cad/vendor/motion-powder/`](../cad/vendor/motion-powder/)
