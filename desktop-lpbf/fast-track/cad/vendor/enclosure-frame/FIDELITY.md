# Enclosure, frame and gantry: how true each part is (#350)

Each part of this subsystem is graded by its best source:

| Grade | Source |
|---|---|
| **A** | the vendor's CAD (STEP), measured, redrawn in our code, and checked against the file (`ef_verify.py`) |
| **B** | the vendor's dimensioned drawing or datasheet |
| **C** | scaled photos (the photo and the known dimension named) |
| **D** | an envelope (a box or cylinder of about the right size) |

Every source was read on **2026-12-10**. None of the vendor files may be redistributed (see [Licenses](#licenses)),
so none is committed. `fetch_vendor.py` downloads them into `/tmp/ef-vcad` and checks each one's sha256, and
`ef_verify.py` compares our models with them.

## The vacuum cube (FT-1V): `ef_cube.py`

| Part | Grade | Source | Check against the vendor file |
|---|---|---|---|
| Frame P107540, 12 × 12 × 12 in. | **A** | [P107540.step](https://www.idealvac.com/files/cad/P107540.step) | ours − theirs 0.12 %, theirs − ours 2.22 % |
| Blank plate P108171 (×5, and the door) | **A** | [P108171.step](https://www.idealvac.com/files/cad/P108171.step) | 0.44 % / 0.04 % |
| Hinge P106868 (×2 on the door) | **A** | [P106868.step](https://www.idealvac.com/files/cad/P106868.step), placed as in [P109184.step](https://www.idealvac.com/files/cad/P109184.step) | 3.9 % / 3.6 % (theirs turned shut, below) |
| Quick knob P107936 (×4 on the door) | **A** | [P107936.step](https://www.idealvac.com/files/cad/P107936.step), placed as in P109184 | volume +38 % (the knob's moulded underside is simplified) |
| O-ring P108428 (one per plate) | **A** | P109184 (its position and size: 3.53 mm cord, 265.76 mm outside) | drawn as the vendor draws it |
| 1/4-20 × 5/16 in. SHCS (16 per plate) | **A** | P106868 and P109184 (head 9.53 × 6.35, 3/16 hex) | |
| KF-25 bulkhead U-clamp P108102 | **A** | [P108102.step](https://www.idealvac.com/files/cad/P108102.step) | volume −9.5 % |
| KF-25 bulkhead port (bored in a plate) | **A** | [P108174.step](https://www.idealvac.com/files/cad/P108174.step) | |

What the vendor files told us that the old model had wrong:

- **The opening is 256.54 mm (10.10 in) square with R11.43 corners**, not 266 mm. Each face has a 45° lead-in from
  274.32 mm (R20.32) at the face to the opening 8.89 mm deep. The cassette clears it by 5.77 mm a side.
- **A plate is 7.62 mm of flange plus a 7.62 mm boss**, so the inside of the frame starts 15.24 mm below a
  plate's outer flange face, not 22.9 mm. Four grip ribs and four corner bosses stand 7.62 mm proud of the flange.
- **Every edge of the frame carries four T-pockets** (at ±44.5 and ±108.0 mm along it, each milled from one of the
  edge's two faces, alternating), 48 in all. They take 0.24 litre of aluminum out of the frame.
- **Ideal Vacuum's hinge file draws its second leaf 23.0° open.** Turned shut about the pin, the leaf's two screws
  land on the next plate's screw line (139.7 mm from its centre) to within 0.01 mm, so the closed pose is certain.
  Shut, that leaf is a 6.35 mm plate (its screw heads 1.27 mm more) on the next plate's flange, from the edge to
  17.5 mm in. On a bottom hinge it would sit exactly where the bottom plate rests on the front T-slot rail, so FT-1V
  hinges its door on the left edge instead.
- **The door has no screws.** Its 16 counterbored holes are the plate's, but only four take the quick knobs' studs,
  into the frame's inserts; the knobs' links pivot on screws in the flange's 1/4-20 taps, 25.4 mm away.
- **The O-ring** sits round the boss's root, its cord's centre 3.3 mm under the frame's face, as Ideal Vacuum's own
  assembly places it. Uncompressed it overlaps the plate's boss by up to 0.95 mm; we draw it as they do.
- **The grips are in the way of a window on the top plate.** P108171's four grips and their finger pockets
  (7.62 mm proud of the flange, the pockets down to 1.27 mm above the boss) take a band 99-109 mm from the centre on
  every side. FT-1V's window ring (Ø100, centred 66 mm off the plate's centre) lands on one of them and its pocket, with
  no flat face to seal on. So the top plate is ours (MK-13): P108171's outline, boss, screw holes and taps, machined
  from 3/4 in. 6061 without the grips (`ef_parts.cube_parts(flat=("top",))`).
- **The plates' counterbores were missing** from our first plate: one boolean with overlapping tools (through holes
  and counterbores) left the counterbores uncut, so every screw head sat in solid metal (225 mm³ each). They are now
  cut on their own. Before the fix the plate compared at 0.87 % / 0.04 %; after it, 0.44 % / 0.04 %.

Not drawn: the 0.5 mm features that take the frame's bounding box to 305.82 mm, a small relief at each of the
frame's eight inside corners (0.3 cm³ each), and the threads.

## The box (S2, FT-0, FT-1): `ef_saginaw.py`

| Part | Grade | Source | Check against the vendor file |
|---|---|---|---|
| Saginaw SCE-16EL1208SSLP body: 14 ga 304, the formed collar (9.50 × 13.50 in. inside, 18.0 mm off the flange, rolled edge), the flange, the back's four Ø11.1 mounting holes (10.50 × 14.50 in.) | **A** | [Saginaw's CAD package](https://www.saginawcontrol.com/wczip/sce-16el1208sslp.zip) (STEP, IGES, Parasolid, sales drawing) | ours − theirs 0.65 %, theirs − ours 0.41 % |
| Door: the formed pan with 20.96 mm returns, offset 2.35 mm toward the hinges, its latch cutout | **A** | same | volume +0.9 % (the door's booleans fail in OCC) |
| Poured-in-place gasket: a 15.5 × 7.1 mm bead on the door, landing on the collar's top | **A** | same | 3.6 % / 3.5 % |
| Quarter-turn latch SCE-DLSBB: bezel and slot, insert, nut, spring, the cam hooked under the flange | **A** | same (each piece measured; drawn as its outline: round bezel and insert, the cam a hooked bar) | not compared piece by piece |
| Concealed hinges SCE-3918SS (2): housing, leaf, knuckle, bracket, the L-pin, two screws each | **A** | same (as the latch) | not compared piece by piece |
| Panel studs: 3/8-16 collar studs (neck Ø8.39, collar Ø15.87 × 2.8 chamfered 0.9 underneath, its top 12.7 mm off the back, 15.9 mm of thread) | **A** | same | 1.36 % / 0.76 % (the first drawing was 66 % heavy; the second had a Ø13.09 collar and was 6.9 % light, so the collar was sliced off Saginaw's STEP) |
| Ground studs, 1/4 in. (door, hinge wall), the 2 × 3 in. label | **A** | same | |

What Saginaw's STEP told us that the old builder (`ft_vendor.saginaw_16el1208sslp`, from the sales drawing's outside
sizes) had wrong, and what it broke:

- **The door's inner face is 226.5 mm off the inside floor, not 210.8.** The opening is a formed collar standing
  18.0 mm off the flange, and the poured bead lands on its top, so the door stands 27.1 mm proud of the flange. The
  catalogue's "usable depth" of 8.30 in. is not the door's height. The lid, and the window stack on it, rise 15.7 mm
  in S2, FT-0 and FT-1 (`levels()["roof_in"]`).
- **The door turns about the hinges' L-pins**, at 143.0 mm from the centre line and 217.3 mm off the floor
  (`ft_model.door_hinge()`), not about the door's back top edge.
- **Saginaw's one latch is 57 mm in from the door's front edge, at the middle of its length:** on our layout that is
  44 mm from the window's centre, under the Ø120 window stack and inside the door's window bore. The door can't carry
  both. We use two of the same latch, SCE-DLSBB, at -160 and +120 mm along the latch edge (#363's merge moved the -x one out from -120, clear of the layer camera's post foot), each in a 20.1 mm square cutout we
  make in the door (Saginaw's own cutout falls in the window bore). The cams turn a quarter turn before the lid opens
  (`ft_model.open_door`).
- **The panel studs are 3/8-16 collar studs**, the collar Ø15.87 with its top 12.7 mm off the floor and the thread to
  28.6 mm, not #10 studs flush in the deck's counterbores. The two back studs sit under the X-LSM150B's ends, so they
  are cut off flush with the floor. The deck clears the front two (Ø18) and is held by two clamp cups (our 6061, MK-01)
  and 3/8-16 nuts.

## The frame and gantry: `ef_tslot.py`

| Part | Grade | Source | Check |
|---|---|---|---|
| 80/20 30-3030 profile (rails, cross members, support posts, cross-beams, braces) | **B** | [80/20's drawing](https://8020.net/30-3030.html) | section 314.5 mm², 80/20 states 314.4 |
| 80/20 45-4545 profile (the four gantry posts) | **B** | [80/20's drawing](https://8020.net/45-4545.html) | section 769.9 mm², 80/20 states 758.7 (+1.5 %) |
| 30-4302 inside corner bracket (×26) | **B** | 80/20's part pages | |
| M6 button head screws: × 12 (×42), × 16 into the 45 posts (×10) | **B** | 80/20's part pages | |
| 13117 drop-in T-nuts (×42), 13129 for the 45 posts (×10) | **B** | [80/20's part pages](https://8020.net/13129.html) | |
| Braces: 30-3030; the side diagonals and back knee braces cut square on 14014 pivots | **B** | as the profile | |
| Front knee braces: 80/20 30-2565 45° supports (×2), 160 mm on the long edge, mitred both ends; an M8 × 16 SHCS and an 8.51 mm washer in a counterbore at each end, square into the member's slot | **A** for the counterbores, **B** for the outline and hardware | [80/20's page](https://8020.net/30-2565.html) ($27.23 with the screws, washers and two 13025s); the counterbores from 80/20's own model of the part, the eDrawings preview its CAD tab loads (`ef_support45.py` fetches it and checks its sha256; not committed): Ø19.05, the seat 6.35 below the mitre face, a Ø8.33 hole, on the mitre face's center | circle fits to the model's vertices: counterbore Ø19.045 (576 vertices, worst 0.07 off the circle), hole Ø8.327 (0.03), seat 6.350, axis 0.001 off the face's center; both ends alike. Each of the model's 7,126 vertices to our surface: median 0.000, p95 0.29, max 0.51 mm (with the estimate 0.015, 0.23, 0.84). A tessellated cylinder's vertices lie on its edges, mostly where it crosses the profile's slots, so the p95 measures our profile's inside (sized to the section area) more than the counterbores; `../../out/ef-support45.json` |
| M8 self-aligning slide-in T-nuts: 13025 (30 series, in the beam) and 13049 (45 series, in the posts) | **B** | [13025](https://8020.net/13025.html), [13049](https://8020.net/13049.html) (A, B, D, E, F from the pages; the bodies' corners chamfered by us to clear the slots' webs) | |
| 14014 pivot joint (×8): two 30 × 30 × 7 plates with Ø8.30 holes, the arms and pin; an M8 × 25 SHCS into the brace's end tap, an M6 SHCS and T-nut on the face | **B** | [80/20's page and drawing](https://8020.net/14014.html) | about 22 cm³ drawn; 80/20 lists 0.311 kg, about 45 cm³ of zinc, so the real hinge body is fuller |

The profiles' cavities are not dimensioned on 80/20's drawings; we sized them to the stated section areas. 

**The braces' ends.** A 14014 stands the brace's square end 45 mm out along the joint: the pivot sits 22.5 mm
off the face on the brace's centre line, and the brace's end 22.5 mm beyond it. So each pivot takes
22.5 / cos θ + 22.5 mm of the brace: 68.1 mm on the side diagonals (60.4°), 54.3 mm on the 45° knee braces. The
side diagonals are 439.8 mm of profile, the back knee braces 61.1 mm. **#364's integration lowered the left diagonal's top pivot 70 mm** on the front post (`P['diag_top_drop']`: it crossed MON4's fold cube in S1, 3,495 mm³), so the left one is 516 mm between pivots at 56.6° and 389.5 mm of profile (63.3 mm a pivot); the right one is unchanged. The frame's FEA was run with both diagonals at 60.4° and was not re-run. A front knee brace (kept short to clear the
collimator) would keep only a few mm between two pivots, so the bill has 8 pivots, not 12. Each pivoted end needs an
M8 end tap (80/20 30-7059).

**The front knee braces** are 80/20's 45° support, 30-2565, the shortest 30-series one: 160 mm on the long edge,
so its centre line ends 91.9 mm from the inside corner (the mitred 80 mm brace it replaces had no fastening). At the
beam it stops at x −152.4, and the collimator starts at −152.3; the collimator's Ø40 body is 16.5 mm off the
support's edge. Each end's M8 × 16 goes square into the member's slot from a counterbore in the support's outer
face. 80/20's page gives no counterbore, but its CAD tab shows 80/20's own model of the part in eDrawings, and
the preview needs no captcha (the native download does, so we don't use it). `ef_support45.py` reads the
model's faces out of the preview's HOOPS stream: the counterbore is Ø19.05 (3/4 in.), its seat 6.35 (1/4 in.)
below the mitre face, the hole Ø8.33 (21/64 in.), both on the mitre face's center. We had estimated Ø17, a seat
8 mm down and a Ø8.5 hole. The kit's parts are in the same model, and their sizes are the ones we drew: the
13025 16 × 16 × 6, the screw's head Ø13 × 8 on its 16 mm shank, the washer 16 × 1.6. With the seat 1.65 mm
higher, the screw's tip now reaches 8.05 mm past the member's face. Every vertex of 80/20's model is within
0.51 mm of our support. The kit's 13025 T-nuts fit the beam's 30 slot; the post ends take 45-series 13049s. The structural FEA
(`analysis/fea/ft_struct.py`, `ft_joints.py`) builds its braces from these solids and pushes each end 20 mm into
the posts; with the pivots, the ends stop 68.1 / 54.3 mm short of the faces, so the FEA has to reach through the
pivots (or model them) before it is re-run. The posts stand at the
rails' ends: the support posts' outer faces are flush with them, and the back posts stand 7.5 mm in. A bracket
outside them would hang past the rail's end (the first layout had 12 30-4302s and both 30-4336s doing that; the
render showed it, the clash check could not). So the brackets go on the inner faces only: three per support post
(on the base rail, on the base cross member's top, under the support rail), one inside each back post, between
it and the box. The fans' strip sits on the left one's post above it (2.6 mm clear). A leg on a 45 post takes
80/20's 45-series T-nut (13129) and an M6 × 16, so the screw reaches through the 6 mm lips into the nut.

The posts were also too short for the cross-beams' top brackets. They ended 10 mm above FT-1V's cross-beam (the
highest one), so in FT-1V the top brackets' 30 mm legs stood 20 mm proud of the posts with their screws in the
air, and in FT-1 by 5 mm. The bigger 45-series nut gave this away: it reached the emission lamp on the back
right post's top. The posts are now 20 mm taller (`z_up_top` in `ft_model.py` and `fab/parts.py`: FT-1V's beam
top + 30), so the back posts are 561 mm and the front ones 760 mm, and the side diagonals 576 mm at 60.4°.

## The interlocks: `ef_safety.py`

| Part | Grade | Source |
|---|---|---|
| Omron D4NS-2CF safety door switch (×2: the box's lid, the cube's door): body, head, key slots, mounting holes, G1/2 conduit hub | **B** | [Omron's datasheet](https://www.fa.omron.co.jp/data_pdf/cat/d4ns_d4ns-sk_ds_e_9_9_csm1235.pdf) |
| Omron D4DS-K1 operation key (×2) | **B** | same |

The beam tube's own D4NS-2CF (on the lens collar, MK-10) is still drawn as an envelope by the optics subsystem.

## Our parts in this subsystem

Drawn to their design, not to a vendor's file:

| Part | What |
|---|---|
| Front-post foot plates (2, B2; #409) | 5/8 in. 6061-T651, 150 × 130, under each 45-4545 front post: four M8 × 80 bolts through the bench top (heads on the plate, fender washers and nylon-insert nuts under the top), an M12 flat head (ISO 10642) countersunk in the plate's underside, up into the post's end tap, and two 30-4302 brackets on the post's side faces into M6 taps in the plate (`ef_fixture.py`). Round 3's 3/8 in. L feet on #10 wood screws (`ef_parts.py`) are no longer drawn (issue 493). |
| Key brackets (2) | 3 mm L-brackets carrying each D4DS-K1 on its door |
| Deck clamp cups (2, MK-01) | turned 6061: Ø30, a Ø18 bore over the stud's Ø15.87 collar, the nut on top |
| Top plate MK-13 | P108171's outline without the grips (above) |
| Door latch cutouts | two 20.1 mm square cutouts, R5, in the box's door |

## The enclosure fan (E7): `ef_parts.fan_120`

| Part | Grade | Source |
|---|---|---|
| Noctua NF-F12 industrialPPC-24V-2000 SP IP67 PWM (one fan, on a strip on the back left post, blowing on the box's left wall in FT-1 and on the cube's left plate in FT-1V): 120 × 120 × 25 mm, four Ø4.3 holes at 105 × 105 mm | **B** for the outline and holes | Noctua's spec page for the Q100 model, read 2026-12-10 through a search (noctua.at rate-limited this runner): [Q100](https://www.noctua.at/en/products/nf-f12-industrialppc-24v-2000-q100-ip67-pwm/specifications). The Q100 is discontinued; the SP is its successor, assumed to share the NF-F12 frame |

The bore (Ø116), hub (Ø38), seven blades and the outlet's four struts are drawn as a 120 mm fan has them; Noctua doesn't dimension them.

**The mount (`ef_parts.fan_on_post`, ours).** The 45-4545 back left post has one slot per face, on its centre line. With
the fan's centre 52.5 mm in front of that line, its two back corner holes sit on the slot. So a 3 mm 6061 strip, 30 ×
167 mm, lies on the post's inner face:

- two M6 × 16 button heads into 13129 T-nuts hold the strip, above the fan;
- two M4 × 30 pan heads go through the fan's back corner holes and thread into the strip, their tips in the slot's
  mouth;
- in FT-1 the strip's foot is 2.6 mm above the post's inside base bracket.

The fan is held on one side, by two of its four holes; at 180 g that is enough. In FT-1 it blows on the box's left
wall from 6.3 mm, in FT-1V on the cube's left plate from 40 mm, its centre 30 mm above the cube's. At the cube's
centre height it met the pump's KF-25 hose (880 mm³, found by the full interference run), and it stood in front of one
of the left ports' clamp screws; raised, it blocks none (`out/ef-checks.md`: 22 of 30 with a straight driver, as
without it). Before, the fan floated where the envelope was: on the box's wall in FT-1, behind the cube's back plate
in FT-1V. Two M4s take it off.

## Grade D left in this subsystem

None, and no C either. The last C, the 30-2565's counterbores, which 80/20's page does not give, is now read off
80/20's own model of the part (#363 child 8, `ef_support45.py`).

## Licenses

| Vendor | Terms | So |
|---|---|---|
| Ideal Vacuum | The site's [Terms & Conditions](https://www.idealvac.com/tcs.pdf) (sha256 `3c8e09ba…`) license its software only; the CAD files carry no license. | Nothing grants redistribution: fetch script plus our own models |
| Saginaw Control & Engineering | The CAD package downloads without a login from the part's page; neither it nor the site states a license. | Fetch script plus our own models |
| 80/20 | [Terms and conditions](https://8020.net/terms-conditions/): the drawings and CAD stay 80/20's; STEP only behind a form (and a captcha). | The two profile drawings and the 30-2565's eDrawings preview fetched (not committed); our sections from their numbers, our counterbores from the preview's |
| Noctua | Spec pages only; nothing downloaded. | Our outline from the published sizes |
| Omron | The datasheet is Omron's copyright; Omron's CAD terms forbid disclosing the CAD data (and the STEP needs a login). | The datasheet fetched (not committed; Omron refuses scripted clients, so it may be "blocked"); our drawing from its dimensions |
