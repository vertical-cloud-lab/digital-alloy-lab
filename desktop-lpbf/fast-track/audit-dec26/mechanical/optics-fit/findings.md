<!-- Saved by the lead run of the Dec 26 mechanical audit (issue 661) from the optics-fit helper's final report,
     2026-12-29. The helper worked cold: it did not open the earlier reviews. Its ratings are its own; the lead
     run's ratings and re-checks are in ../README.md (M-05, M-13, M-16, M-17 and the optics table) and
     lead_recheck.py. Two corrections from the lead run's re-read of the makers' sheets:
     (1) the LINOS lens's M85 x 1 thread is 6.7 mm long (the sheet's detail Y), not about 9 mm, so a plain 4.4 mm
         spacer ring would leave about 2 turns, not 5: use a threaded extension ring;
     (2) "T3 far corners at 0.977 of the field ellipse" is the blanks' corners (52, 61 mm from the lens axis), as a
         sum of squares; as a radius it is 0.989. The plate's own corners (56, 64) are outside the ellipse (1.055)
         but are not scanned. -->

# FT-1 optics hardware fit: independent mechanical audit (optics-fit helper)

Design read at 499a3a4 (PR 294 head), shop programs at cf54bf0 (PR 504), fasteners at fe653cc (PR 498), newer MK-10a and MK-31 drawings at 4395741 (PR 517). I changed no tracked file and committed, pushed and posted nothing. I did not open any of the excluded review files.

**Verdict:** the optical train does not yet go together as drawn. The head's plates are drawn to a guessed hole pattern, one drawing tells the builder to tap the used head, the lens may sit too close to the head's mirror, and neither the tilt nor the Kentek dump has any hardware drawn. The window stack, lid hole, beam tube, fiber radius and the Wiegmann swap's height effects are fine.

## Findings

| ID | Rating | Finding | Act by |
|---|---|---|---|
| O-1 | MUST-FIX | MK-09f's drawing says to tap the used head's far face | Jan 4 order |
| O-2 | MUST-FIX (a measurement) | Y mirror to lens clearance is 4.4 mm less than LINOS asks; contact is possible | before the lens is first screwed in |
| O-3 | SHOULD-FIX | No lid stop: the lid swings into the collar at about 25° and the lens at about 29° | before the lens hangs over the box |
| O-4 | SHOULD-FIX | MK-09a's head pattern is a guess and matches none of SCANLAB's holes; connector window missing | Jan 4 order |
| O-5 | SHOULD-FIX | The tilt has no hardware, cannot be made with a shim as the head is hung, and changes six pieces | decision before Jan 4 |
| O-6 | SHOULD-FIX | Cover-slide holder bore is the thinnest aperture and depends on an unmeasured pivot; MK-02e's stock is unresolved | Jan 4 order |
| O-7 | SHOULD-FIX | Kentek stand and lens holder not drawn; the README's spacing cannot be built | before the S2 power steps |
| O-8 | SHOULD-FIX | MK-22b's bore is cut to a collimator diameter read off a photo; the program has no hold | Jan 6 cut |
| O-9 | LATER | Beam tube butts with zero gap and the focus range is lopsided (−4 / +10 mm) | Jan 6 cut |
| O-10 | LATER | Collar's two set screws are on one side | Jan 6 cut |
| O-11 | LATER | MK-22a's pattern is estimated; MK-22b's flange holes are tight for a ±0.5 photo measurement | Jan 6 cut |
| O-12 | LATER | Changing the window frees the inner ring and the slide holder into the box | any time |
| O-13 | LATER | The model's lens solid is drawn 4.6 mm too high | any time |
| O-14 | LATER | The Ø6 diverging lens clips about 2 W in the position that works | Jan 4 order |

### O-1 (MUST-FIX): MK-09f tells the builder to tap the head
- **Place:** `fab/out/pieces.json` MK-09f hole A and `fab/drawings/MK-09f.pdf` (499a3a4); `fasteners/schedule.csv` MK09F-A (fe653cc); `shop/out/jan4.csv` row 116; programs O10961/O10962.
- **What goes wrong:** the callout reads "into the head's far face: PATTERN EST. (no holes known there: tap the housing or use its cover screws; check with SCANLAB)". Drilling a galvo housing puts chips on the mirrors, and cover screws are not structural.
- **How I know:** read on the drawing; SCANLAB's sheets show no far-face holes and say the head mounts by its entrance-side flange (3 x M6 and two 6h6 pins).
- **Second confirmation:** PR 498's fastener row says "no holes known there". SCANLAB's bottom view has free M6 holes at x 132, y ±36, about 18 mm from the far face.
- **Smallest fix:** delete holes A and the "tap the housing" words. Hang the head from the entrance flange as the maker intends, with MK-09f as an unbolted steady or picking up the two bottom-face M6.
- **Who and when:** the CAD owner, before MK-09f is ordered on Jan 4.

### O-2 (MUST-FIX, a measurement gate): mirror to lens clearance
- **Place:** `cad/ft_model.py` `P["head_in_z"]=30.0`; `cad/vendor/laser-optics/lo_parts.py` lines 386-388 and 396 (`obj_plate=(65.0, 4.6)`).
- **What goes wrong:** the head's input axis (the Y mirror's axis) is 30.0 mm above its bottom face and the lens seats on a plate 4.6 mm proud, so the mirror axis is 34.6 mm above the lens's flange. The lens's nose stands 20.5 mm above that flange, leaving 14.1 mm; LINOS recommends 18.5 mm to the mechanical edge and 23.0 mm to the first glass. The lens is calculated for a 20 mm beam and 25.6 mm mirror spacing, and this head has a 25 mm aperture, 29.88 mm spacing and larger mirrors. An unpowered galvo swings freely to its stops.
- **How I know:** calculated from the two makers' sheets; suspected, not measured.
- **Second confirmation:** my mirror-swing estimate (`head_checks.py`) gives +3.5 to −4.6 mm clearance for mirror half-lengths of 20 to 25 mm (est.) at 45° to 65°. With a 4.4 mm ring every case but the largest mirror at 65° clears.
- **Smallest fix:** before the lens goes in, look up the M85 bore with the head unpowered. Measure from the objective seat to the lowest mirror edge at both stops, without touching the coating; it should exceed about 22 mm. If it does not, turn a plain spacer ring (4.4 mm restores LINOS's spacing; about 5 turns of thread remain) and raise the cross-beams by the same amount.
- **Who and when:** whoever unpacks the head, before the lens is first fitted; the CAD owner adds the ring to the stack.

### O-3 (SHOULD-FIX): no lid stop
- **Place:** nothing in `ft_model.py`, `pieces.json` or `jan4.csv` (grep for stay, stop, tether); the model only carries `door_open_deg=21`, `door_free_deg=25`.
- **What goes wrong:** with the tube halves off, the Wiegmann lid meets the head group at the angles in section 6. The collar hangs on the lens by two nylon-tip screws, so a lid swung up by hand loads the lens and the head.
- **How I know:** simulated (`lid_swing.py`, point-sampled shapes about the given hinge axis).
- **Second confirmation:** hand calculation of the flange's front top edge (radius 259.4 mm from the pin) reaching the spigot's underside gives 25.3°; the model's own Saginaw figure is 25°.
- **Smallest fix:** a stay or tether that stops the lid at 20°.
- **Who and when:** the CAD owner and whoever fits the box, before the lens is on the head above it.

### O-4 (SHOULD-FIX): MK-09a's hole pattern is wrong
- **Place:** `pieces.json` MK-09a holes A ("PATTERN EST.") and `fab/drawings/MK-09a.pdf`; `jan4.csv` rows 114-116; programs O10911 to O10913; `schedule.csv` MK09A-A.
- **What goes wrong:** MK-09a's four M6 sit at (y, z) = (−95.85, 366.29), (−23.85, 366.29), (−85.85, 426.29), (−35.85, 426.29). SCANLAB's three M6 are at (−2.73, 416.22), (−97.98, 416.22), (−97.98, 501.22), with pins at (−2.73, 381.29) and (−97.98, 381.29). The nearest pairs are 15.8, 34.6 and 75.9 mm apart, and the third M6 is above the plate's top edge (456.29). The fab plate also has no window for the POWER IN socket, whose shell overlaps the plate's top 19.5 mm, so it cannot seat. The drawing itself lists the window and the input stack's holes as "not here yet". The fab MK-09d lacks the POWER IN slot and the notch over MK-22b that the model has.
- **How I know:** calculated (`head_checks.py`) from `pieces.json` against the repo's own table of SCANLAB's drawing (`lo_parts.py` `HS25_ENTRANCE`).
- **Second confirmation:** SCANLAB's sheet states three M6 and two pins, not four M6; the drawing marks its own pattern as estimated.
- **Smallest fix:** measure the entrance face of the head now in hand, including M6 thread depth (not on the sheets; M6 x 12 gives about 6.5 mm in the head). Redraw MK-09a with three M6, two Ø6 pin holes, the connector window and the stack's holes; carry the slot and notch into MK-09d.
- **Who and when:** the CAD owner, before Jan 4.

### O-5 (SHOULD-FIX): the tilt is not drawn and a shim cannot make it
- **Place:** `README.md` lines 234-236 and 783-790; `jan4.csv` rows 69 and 118 (the only tilt note on any piece).
- **What goes wrong:** no shim, plate or collar for the tilt is drawn. Details and the list of pieces that change are in section 4.
- **How I know:** calculated (`envelope.py`): the collar's spigot ends up 5.03 mm (1°) or 7.55 mm (1.5°) off the tube's center against 0.95 mm radial play.
- **Second confirmation:** the README itself says a shim alone moves the axis 6 mm; grep of `pieces.json` and `ft_model.py` finds no tilt hardware.
- **Smallest fix:** decide 0, 1 or 1.5° before Jan 4. Since MK-09a must be redrawn anyway (O-4), draw its head and input-stack pattern rotated about the bed point, or as slots along that arc covering 0 to 1.5°. Redraw MK-10c with a skirt over the tube instead of the inside spigot.
- **Who and when:** Sterling decides; the CAD owner redraws before Jan 4 (MK-09, MK-02d/e) and Jan 6 (MK-10c).

### O-6 (SHOULD-FIX): cover-slide holder bore and MK-02e's stock
- **Place:** `pieces.json` MK-02d and MK-02e; `jan4.csv` rows 69 and 118; programs O10241, O10251/2.
- **What goes wrong:** the Ø92 opening is the thinnest aperture in the train (section 3). For the full T3 plate outline it has 0.4 to 1.9 mm of margin at the repo's pivot height and fails by 1.0 to 1.6 mm if the pivot is at 460 mm. The proposed redraw (Ø94 at (0, −5)) gives 2.3 to 2.8 mm, and −0.9 to +0.3 mm at 460. Separately, MK-02e carries its own "NOT RESOLVED" note: 26.6 mm tall from 1/2 in. plate, and the M4 x 25 no longer reach MK-02c, yet it is on the Jan 4 list as a flat piece.
- **How I know:** calculated (`envelope.py`, `extra_checks.py`); the note is read from `pieces.json`.
- **Second confirmation:** the smallest-circle search gives Ø91.6 with 2 mm to spare at pivot 394.3 and Ø97.2 at 460 (Ø99.1 with a 7.5 mm beam). The Jan 4 list's own WATCH note says the bore needs redrawing for 1.5°.
- **Smallest fix:** measure the pivot height on the real head and lens (guide beam at two field points, spot on a card at two heights). Open the bore as far as the Ø102.2 slide pocket allows (about Ø96 leaves a 2.8 mm ledge if the bore and pocket are concentric, which I did not check). Settle MK-02e's stock and screw length.
- **Who and when:** the CAD owner, before Jan 4.

### O-7 (SHOULD-FIX): Kentek stand and lens holder
- **Place:** `README.md` lines 722-771; `ft_model.py` 1318-1381 (still the EKSMA on MK-31); MK-31 drawings at 499a3a4 and 4395741.
- **What goes wrong:** confirmed, neither a Kentek stand nor a lens holder is drawn, and the README says so. MK-31 cannot be adapted. The README's spacing cannot be built; a layout that works is in section 5.
- **How I know:** calculated (`dump_fit.py`) from Kentek's drawing and the model's levels.
- **Second confirmation:** a hand thin-lens calculation reproduces the README's 137 mm (a 26 mm beam for a 150 W/cm² peak), so its requirement is right; only the room is missing.
- **Smallest fix:** draw a stand and a lens plate for the section 5 layout; add two elbow fittings; ask Kentek whether 150 W/cm² is peak or average.
- **Who and when:** the CAD owner, before the S2 power steps.

### O-8 (SHOULD-FIX): collimator bore
- **Place:** `pieces.json` MK-22b; `O12222_MK-22b_B.nc`; `FIDELITY.md` line 29.
- **What goes wrong:** the bore is 27.10 +0.05/0, but the collimator's diameter is "Ø27.4 +2.1/−1.8" from a photo, and IPG publishes no drawing of the affixed collimator. The program helix-bores 27.10 with no operator hold. The 1.5 mm slit can close the bore by at most 0.48 mm on diameter. What the 3 mm lip (Ø18 hole) bears on is unknown.
- **How I know:** read on the files; the clamp range is a hand calculation.
- **Second confirmation:** my ring estimate has about 380 N of the screw's roughly 560 N (at 0.45 N·m) spent closing 0.3 mm of slit. The clamp cannot crush the barrel, but it grips only if the bore is within about 0.05 mm.
- **Smallest fix:** caliper the collimator in three places and look at its front face; set the bore to the measurement plus 0.03 to 0.05 mm; put a hold before the bore; check that the lip lands on metal.
- **Who and when:** the lab measures now; the shop program owner edits before Jan 6.

### LATER items
- **O-9:** MK-10a (108.87 ±0.2) "butts on the flange and the collar". Give the joint about 1 mm of axial gap (the 3 mm spigots keep it light-tight). Cut the tube to about 105 mm for a focus range near −9 / +10 mm, or hold the final facing cut until the real box and a focus test.
- **O-10:** both M4 nylon-tip screws are on +x and land on the Ø118 body, while the 121.2 bore guides only on the Ø119.8 knurled ring. The collar can cock by about 3° (est.). Three screws at 120° would center it. At 0.2 N·m the load on the barrel is harmless.
- **O-11:** MK-22a's 4 x M4 on 44 x 44 is "PATTERN EST." from listing photos, and it is a Jan 6 cut (O12211/2); measure the block first. MK-22b's Ø4.5 flange holes sit on a circle measured ±0.5 mm from photos; open them to 5.0.
- **O-12:** the same 8 x M3 hold flange, ring, lid and inner clamp ring. Removing them to change the window frees MK-02c and the hanging slide holder into the box and breaks the ring-to-lid seal.
- **O-13:** `ft_model.py` line 1085 places the lens with flange A at the head's bottom (351.29), while the levels, collar and tube use 346.69. Hardware heights are right; clearance checks on the lens solid are 4.6 mm off.
- **O-14:** see section 5; order the Ø9 lens as well if the window-seat position is used.

## 1. Joints, one by one

| Joint | Dimensions and source | Fit | Unmeasured dependency |
|---|---|---|---|
| Head to MK-09a | SCANLAB: 3 x M6, 2 x 6H7; MK-09a: 4 x M6, est. | does not match (O-4) | yes: Jan 4 rows 114-116 |
| Head to MK-09f | no holes on the maker's sheet | none (O-1) | yes: Jan 4 row 116 |
| Lens to head | LINOS: M85 x 1, about 9 mm of thread (est. from the drawing); head thread not on SCANLAB's sheets (repo assumes M85 x 1) | about 9 turns to the flange; nose 15.9 mm inside the head | spacer ring may be needed (O-2) |
| Collar MK-10c to lens | bore 121.2 +0.3/0 x 34; lens ring Ø119.8, body Ø118 (LINOS nominal, no tolerance) | 1.4 to 1.7 mm loose on the ring | lens is in hand: measure before Jan 6 |
| Tube to collar | spigot Ø87 x 3 in tube ID 88.9 (stock) | 0.95 mm radial play, zero axial gap | tube length (O-9); tilt (O-5) |
| Tube to flange MK-02b | counterbore Ø92 x 3.5 over spigot Ø91 x 3 | 0.5 mm radial play | no |
| Window in seat | cavity 5.5 + 0.7 = 6.2; window Ø100 +0/−0.2 x 5.00 ±0.10 (Edmund) plus 2 x 0.8 gaskets | squeeze 0.4 mm nominal, 0.1 to 0.7 over tolerances (gasket ±0.1 est.); 0.25 to 0.35 radial | MK-02a/b already bought |
| Window stack through the lid | hole Ø94, 8 x M3 on r 55; lid 1.88 (unconfirmed) | M3 x 20 engage 4.6 mm of MK-02c's 6 mm; 6.3 mm web | lid gauge; a ring gasket costs 0.8 mm |
| Slide holder to MK-02c | 4 x M4; MK-02e 26.6 tall | unresolved (O-6) | yes: Jan 4 rows 69, 118 |
| Collimator in MK-22b | bore 27.10; collimator est. | unknown (O-8) | yes: Jan 6 |
| Fiber | model R 145, 150 mm straight lead; IPG minimum 100 unstressed, 200 stressed (the repo's citation; I did not re-read it) | fine | cable OD (Ø5.7 assumed for the 1/4 in. loop clamps) |
| MK-22a to mirror block | 4 x M4, est. | unknown (O-11) | yes: Jan 6 |

- The window flange's Ø88 bore is 3.5 mm off the window's center, so the top gasket land narrows to 2.5 mm on the −y side. The bottom land is 5 mm all round.
- The Ø120 rings sit about 4 mm inside the Wiegmann lid's gasket band at the front, so the stack cannot move more than about 2 mm toward the front.
- MK-10b and MK-10d belong to the cube variant; I did not audit them.

## 2. Height stack

| Level | Model z (Saginaw) | With the Wiegmann | Tolerance (est. unless noted) |
|---|---|---|---|
| Inside floor | −62.70 | same | ±0.5 |
| Powder plane | 0 | 0 | datum |
| Lid inner / outer skin | 163.82 / 165.72 | 162.99 / 164.87 | ±1 (sheet metal, gasket squeeze) |
| MK-02a top | 173.22 | 172.37 | ±0.1 |
| MK-02b top (tube seat) | 179.22 | 178.37 | ±0.1 |
| Tube top (collar floor underside) | 288.09 | 287.24 | ±0.2 (drawing) |
| Collar floor top | 294.09 | 293.24 | ±0.1 |
| Lens bottom | 298.09 | 298.09 (set by focus) | ±3 |
| Lens flange A | 346.69 | same | LINOS nominal |
| Head bottom | 351.29 | same, plus any ring | plate 4.6 from photos |
| Input axis | 381.29 | same | SCANLAB 30.0 |
| Cross-beam top | 456.29 | same to the powder plane; +3.18 to the frame | set by hand |

- **Focus:** the lens bottom is LINOS's working distance 296.2 plus 1.86 for 6 mm of fused silica. The only adjustment is sliding the two cross-beams on the posts. The Rayleigh range is about 4 mm, so ±1 mm changes the spot by 3%. Set the height from the powder plane with a gauge, not from the frame.
- **Telescoping:** the collar slides on the lens; nothing else moves. The head can come down 4.0 mm (4.85 on the Wiegmann) before the lens lands on the collar floor, and go up about 10 mm.
- **+3.18 mm feet:** the whole stack is box-referenced, so only the beam clamp height changes; the posts have 40 mm above the beams. A head left at the model's frame height would focus 3.18 mm low (spot about 29% larger) and still clear the collar floor by 1.7 mm. Raising the head group 3.18 mm widens every gap to the braces (`extra_checks.py`).
- **Lower lid (0.83 inner, 0.85 outer):** absorbed by the collar's slide.
- **Lid not flat:** a 1 mm bow tilts the tube 0.44° and moves its top 0.84 mm, just inside the 0.95 mm play. A simply supported 1.9 mm lid would bulge about 0.6 mm at 20 mbar and 1.4 mm at 50 mbar; the zero-gap tube then pushes the collar up the lens.
- **Must wait for the real box:** MK-10a's length, the lid hole's position (after the tilt decision), and the M3 screw length (after the lid gauge).

## 3. Beam clearance

The lens is not telecentric: LINOS's sheet gives ±17.7° for a 157 x 157 mm field and no exit-pupil figure. I bracketed the pivot height H above the focus at 293 (thin lens), 394.3 (the repo's value) and 460 mm (most the lens exit allows). Margin = aperture radius − (chief ray + 1.5 x the 1/e² radius), for a 5 mm beam (IPG's standard for single-mode units up to 400 W) and the full T3 plate outline of 112 x 51 mm. The other plate, the Ø40 disc, has 15 mm or more everywhere.

| Aperture | H 394.3: 0° / 1° / 1.5° | H 460: 0° / 1° / 1.5° |
|---|---|---|
| Slide holder Ø92 at (0, −3) | 1.9 / 0.9 / 0.4 | −1.0 / −1.1 / −1.6 |
| Holder redraw Ø94 at (0, −5) | 2.7 / 2.8 / 2.3 | −0.9 / 0.1 / 0.3 |
| Inner clamp ring Ø90 | 5.6 / 4.3 / 3.6 | 1.4 / 1.8 / 1.2 |
| Lid hole Ø94 | 8.2 / 6.8 / 6.1 | 4.4 / 4.3 / 3.6 |
| Window bottom, Ø90 | 6.3 / 5.0 / 4.2 | 2.7 / 2.4 / 1.7 |
| Window top, Ø90 | 6.9 / 5.4 / 4.7 | 3.5 / 2.8 / 2.1 |
| Flange Ø88 | 5.9 / 6.2 / 5.5 | 1.0 / 2.4 / 2.7 |
| Tube bore Ø88 | 7.0 / 6.7 / 6.0 | 1.9 / 3.4 / 3.2 |
| Collar floor Ø80 | 13.1 | 9.6 |
| Lens exit (Ø100, est.) | 24.5 | 15.4 |

- For the 104 x 45 blanks alone, the Ø92 holder has 3.8 to 5.2 mm at H 394.3 and 2.0 to 2.5 mm at H 460.
- A 7.5 mm beam costs about 1 mm at the holder and up to 2 mm higher up.
- At H 293 every aperture has at least 4.8 mm.
- The lid hole passes in every case.

## 4. The tilt

**The premise needs correcting:** README lines 231-236 propose the tilt to cut the melt pool's return into the fiber core (1.3 W at 1°), not to move the window's reflection.

**Where the window reflections go** (`ghosts.py`; straight rays above the ghost focus, so the lens's upper elements are not modeled):

- A level surface returns the beam to a focus at its mirror-image height: 343.6 mm (window top) and 336.7 mm (window bottom), both inside the f-theta lens. The cover slide's are at 263.2 and 261.9 mm, in the tube 35 mm below the lens.
- For field points within about 50 mm of the lens axis (the near half of the T3 plate), the window reflection goes back into the lens; for the far part it hits the tube wall or collar floor.
- Tilting the head moves the reflection by only 7.4 mm (1°) or 11 mm (1.5°) at the mirror plane. It never misses the lens aperture.

| Field point | Distance from the lens axis at mirror height: 0° / 1° / 1.5° | Lands |
|---|---|---|
| Galvo zero (0, −30) | 0.0 / 7.3 / 11.0 | on the Y mirror at all three |
| D40 nearest (0, −20) | 11.0 / 18.3 / 21.9 | on the mirror level; beside it tilted |
| T3 near edge (0, −14) | 17.5 / 24.9 / 28.5 | beside the mirror (footprint ±16, est.) |

- **Power:** the NIR II coat is at most 1.0% a face, so 4.0 W a face at 400 W (2.8 W at the 0.7% average). An uncoated face is 13.5 W (16 W at 4%); the 1 mm cover slide is uncoated.
- Tilting the window by about 7.5° or more would throw its reflections clear of the lens with one remade ring, but does nothing for the melt-pool return.

**Making the tilt:**

- About the bed means rotating about x through (0, −30, 0). The lens exit moves 5.2 mm, the head bottom 6.1 mm and the beam-top level 8.0 mm toward −y at 1° (7.8 / 9.2 / 11.9 mm at 1.5°). This matches the README's sign test (0.87 mm per 50 mm at 1°).
- The README says "moved back"; in the model frame the move is toward the front. Settle the wording before anything is cut.
- MK-09a and MK-09f lie in the y-z plane, so a shim between head and plate cannot make this rotation.
- Raising the back cross-beam (5.75 mm at 1°, 8.62 mm at 1.5°, over the 329.2 mm span) gives the angle only. The plates are captive between the beams, so the 8 to 12 mm shift is not available, the axis lands 6 to 8 mm toward the plate (the README's 3.0 W case), and MK-09d seats on a line (0.52 mm across each 30 mm face).
- **Pieces that change:**
  - MK-09a and MK-09f: pattern rotated; about 7.3 mm at z 416 for 1°.
  - MK-09d: slot and notch move 8 to 12 mm.
  - MK-10c: the bore offset would go from 20 to 25.0 or 27.6 mm, putting the Ø87 spigot past the Ø136 body.
  - MK-10a: its top end meets the collar on a wedge of 1.66 or 2.49 mm.
  - MK-02d/e: bore.
  - Lid hole: the best window center moves from −7.75 to −10.5 (1°) or −12.0 (1.5°), but the lid's gasket band allows only about 2 mm.
- MK-02a and MK-02b are already bought.
- **Drawn:** nothing.

## 5. The dump

- **Path:** there is no dump port. For S2 the dump stands inside the box on the deck at the field center, and the beam takes the normal path down through the tube and window. Water goes through M25 glands in the right wall.
- **Kentek ABD-2CNP:** body Ø69.8 x 114.3 mm, 137.9 mm over the two fittings on its back, aperture Ø50.8. It has 4-40 holes on a 57.1 mm circle in the front face and an 8-32 thread in the side. Ratings: 1,000 W, "maximum damage threshold 150 watts/cm²", 50 psi, 3/4 gpm for 201 to 500 W. No weight is given.
- **MK-31:** it bolts an M6 into the EKSMA's back, where the Kentek has its fittings. It cannot be adapted.
- **The README's plan fails:** a lens at 120 mm with the absorber 137 mm below puts the dump's back at about z −115, through the floor at −62.7.
- **Without the lens:** the beam at the absorber's tip is 1.44 mm across, about 49 kW/cm². The lens is not optional.

| Layout (5 mm beam, f −12.24 mm at 1070 nm) | Beam at face / tip / cone base, mm | Peak at the tip, W/cm² |
|---|---|---|
| Elbow fittings, holder in, lens at z 122 | 8.2 / 11.1 / 23.1 | 824 |
| Elbow fittings, holder out, lens at z 155 | 18.0 / 21.7 / 37.2 | 216 |
| Elbow fittings, lens in the window seat, z 168 | 23.1 / 27.2 / 44.2 | 138 |
| Straight fittings | face lands 4.7 mm above the holder's lip | does not fit |

- The cone's 9° half-angle (scaled from the drawing, ±2 mm) spreads these to about a sixth on its surface.
- **Workable layout:** window and slide out (as the README already says), the lens in a Ø100 x 5 plate in the window seat, and the dump low on elbow fittings (28 mm under the back, est.).
- At that height the Ø6 lens clips about 1.9 W. The Ø9 x −13.5 alternative clips nothing but gives about 175 W/cm².
- **Not drawn:** the stand, the lens holder and its 2 to 3° tilt, and the elbow fittings.

## 6. Access and service

- **Lens:** comes off without taking the head down. Remove the tube halves, slide the collar off, unscrew about 9 turns; 109 mm is clear below. Grip the Ø118 body, not the knurled ring, which retains the protective glass.
- **Window:** the top face can be wiped through the flange with the tube off. Changing it has the O-12 problem. The bottom face needs the slide holder off, with the lid open.
- **Collimator:** lifts 33 mm out of the sleeve on the fiber's 150 mm lead once the drop's tie is released; it needs MK-09d's notch.
- **Tube:** the halves split on the y-z plane and come off sideways with the lid closed. They must come off before the lid opens at all.
- **Lid:** it never opens fully under the head.

| What is off | First contact | Angle |
|---|---|---|
| Tube halves | layer camera (bounding box, conservative) meets the input mirror block | 23.5° |
| Camera too | window flange meets the collar's spigot | 25.25° |
| Collar and switch too | window flange meets the lens; the pan meets it at 29.0° | 28.75° |
| Lens too | lid pan meets the scan head | 41.75° |

At 23° the front edge is up about 109 mm.

## 7. What could damage the used head or laser

- Tapping the head (O-1), and a mirror striking the lens (O-2).
- **Screws into the head:** M6 x 12 reach about 6.5 mm; the tap depth is not on the sheets, so measure before choosing a length.
- **Connectors:** the POWER IN socket is under the fab MK-09a and beside the unslotted MK-09d (O-4).
- **Lid:** swings into the collar and lens (O-3).
- **Clamping:** the collar's screws and the collimator clamp are harmless at their listed torques. The risk at the collimator is over-tightening a loose bore (O-8).
- **Weight on the M85 thread:** lens 1.34 kg plus collar and switch 0.53 kg; trivial. The tube stands on the lid, not on the lens.
- **Fiber:** R 145 against 100 minimum; mast, boom, drop and five loop clamps are drawn. The collimator is affixed, so fiber damage is a factory repair.

## Checked and found fine
- Lid hole Ø94 clears in every case; the screw web and M3 engagement are adequate for a 1.88 to 2.0 mm lid.
- Window seat diameter and nominal squeeze.
- The rings fit inside the Wiegmann's gasket band and tub lip.
- Tube and collar bores for both plates, level.
- The feet and lower lid need no new piece.
- The T3 far corners sit at 0.977 of the head's field ellipse (±66.1 x ±101.8 mm at f 254.4), with the long axis the right way.
- Fiber bend radius and support.

## Could not check
- The collimator's diameter, front face and cable OD; the fiber's length.
- The head's objective thread and M6 depths (not on SCANLAB's sheets), and the mirror's size and travel.
- The lens's exit-pupil height and its exit clear aperture.
- The Kentek's weight and inner cone.
- Reflection paths through the lens's upper elements.
- The real lid's flatness and gauge.
- The lid swing uses sampled bounding shapes, not exact solids.
- The model shows MK-09f only about 1.2 mm from a diagonal brace (mesh estimate, ±1 mm); one for the frame audit.

## Needed but not drawn
1. Tilt hardware: MK-09a/f pattern for the angle, MK-09d's moved slot and notch, a tilt-tolerant MK-10c, and the MK-02d/e redraw.
2. MK-09a's real pattern, pin holes, connector window and input-stack holes; the slot and notch on the fab MK-09d.
3. A Kentek stand, the diverging-lens holder, and elbow fittings.
4. A lid stay at about 20°.
5. A lens spacer ring, if O-2's measurement asks for one.
6. The lid hole's position and program for the stainless Wiegmann lid, and a ring-to-lid seal.
7. Something that keeps MK-02c and the slide holder on the lid when the flange is off.
8. MK-02e in real stock, with screws that reach.

## For the other audits
- **Optics / laser safety:** the window reflection of a beam parked at galvo zero returns onto the mirrors at any tilt up to 1.5°. Up to 27 W from the uncoated slide goes back into the lens and head for the near half of the plate. The tube is bare aluminum inside. A tilted head leaves a 1.7 to 2.5 mm wedge gap at the tube's top.
- **Process:** the tilt's purpose and which way "back" is; the lens is 4.4 mm closer to the mirror than its design pupil distance; the used head's input turret holds a focusing lens of unknown function.
- **Cooling:** the Kentek's ports are 1/4 in. BSPP with push-ins for 10 mm tube.
- **Software:** `ftctl`'s S2 field is still set for the EKSMA's mouth.
- **Box:** the lid hole is now in stainless.

## Sources
- **LINOS 4401-288-000-20:** data sheet O-LM_DS-4401-288-000-20 (2021.12-V4), Digi-Key's copy at `mm.digikey.com/Volume0/opasdata/d220001/medias/docus/1068/4401-288-000-20_2021.12-V4.pdf`.
- **SCANLAB hurrySCAN 25:** the 06/2002 and 08/2003 sheets on the Wayback Machine (`web.archive.org/web/20030518015208id_/http://www.scanlab.de:80/frontend/media/PDF/06_hurrySCAN25_e.pdf` and `web.archive.org/web/20050302182518id_/http://scanlab.de:80/frontend/media/produkte/hurrySCAN20_hurrySCAN25_EN.pdf`). SCANLAB's current brochure no longer lists the 25.
- **Edmund #29-606:** `edmundoptics.com/Catalog/Specsheet/Specsheet/55525`.
- **Kentek:** Kentek's own store returned HTTP 403 to every request. The figures come from the European distributor's copy of Kentek's drawing and sheet (`lasercomponents.com/fileadmin/user_upload/home/Datasheets/kentek/beam-dumps/lc-abd-2c-beam-dumps-drawing.pdf` and `.../laser-beam-dumps.pdf`).
- **IPG:** the 5 mm collimator figure is from a search summary of IPG's YLR datasheet, not the sheet itself. I found no published drawing of the affixed collimator.

Files are in `/tmp/audit/desktop-lpbf/fast-track/audit-dec26/mechanical/optics-fit/`:
- `envelope.py`, `envelope.csv`, `envelope_inputs.json`
- `ghosts.py`, `ghosts.csv`
- `lid_swing.py`, `lid_swing.json`
- `dump_fit.py`, `dump_fit.csv`
- `head_checks.py`, `head_checks.json`
- `extra_checks.py`, `extra_checks.json`