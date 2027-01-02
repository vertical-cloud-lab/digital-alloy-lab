# FT-1 materials audit, part by part (Jan 2, 2027)

This audit checks whether each part of FT-1 is made of the right material for what it touches, how hot it gets and
how it is made. The request is in [PR 294's comment of Jan 2](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294).
The audit starts from `claude/desktop-lpbf-fast-track` at 27653343 (PR 693 merged) and takes in the open PRs that
change parts: 680 (`MK-10a` on 4 x 0.250 in. tube), 684 (`MK-22b`'s bought collar), 692 (`MK-25`'s second
thermocouple hole) and 694 (the slow-release knob).

Method:

1. **The list of parts.** Every made piece and every Jan 4 line gets a material, where it sits, what it touches and
   its temperature. That is [`inventory.md`](inventory.md) and [`inventory.csv`](inventory.csv), 628 rows.
2. **The checks, area by area.** Each is run against our own FE temperatures
   ([`thermal.md`](../../analysis/out/fea/thermal.md), [`thermal_t3.md`](../../analysis/out/fea/thermal_t3.md)).
   Anything near a limit gets a quick calculation: [`calcs.md`](calcs.md), sections 1-10.
3. **A second reviewer.** A separate agent was given the code and the top eight claims and asked to knock them down.
   Two stood, five came out weaker than stated, one was right but left things out, and it found two things this
   audit had missed. What it changed is listed [below](#what-the-second-reviewer-changed).

Nothing here was ordered, sent or merged. The screw callouts on three drawings were fixed on this branch, where
the drawing was plainly wrong and the list was already right. Everything that is a real choice is left to Sterling.

## For Mon Jan 4 and the week after

Nothing here needs to hold up the Jan 4 order. `L287` and `L289` aren't due to be ordered until Jan 19-21, and
`L015` until Jan 8. Row 2's felt and PTFE braid are at MSC, in the same cart as `L094` and `L095` (order by Jan 6);
the felt ships in about 2 weeks, so order it with them or by about Jan 12.

| | Line or part | Problem | Change | Cost |
|---|---|---|---|---|
| 1 | **`MK-06a` piston rod (cut in 117 EB from Jan 6) and the new rod clamp (decision 3, wanted by Jan 8)** | Nothing centers the heater plate in its bore. `MK-04`'s socket is 12.95 +0.05/0 and is already at Xometry. The rod is 1/2 in. tube, 12.70 ± 0.13 (ASTM A269), and the plate's set screw pushes it sideways. That can put the plate 0.06-0.21 mm off center, as much as the whole 0.100-0.125 mm gap. If it touches, it is 6061 on 6061 at 200 °C, a pair that galls ([calcs 1](calcs.md#1-the-plate-in-its-bore-clearance-left-at-the-worst-fe-case)) | Cut `MK-06a` from the fattest length of tube. Give the new rod clamp about ±0.3 mm of sideways adjustment. At assembly, center the plate with shim strips (`M10-SHIMS` is on the list), then check that it travels its full 20 mm freely, cold and at 200 °C, and the gap all round. Center the T3's plate hot: it grows about its rod, 8.5 mm off its center, and moves 37 µm in its bore at 200 °C | $0 |
| 2 | `L287`, the fiberglass rope wiper round the plates | Glass fibers shed into the powder (Freemelt US 11214004 and Boeing US 11897032, both in `feed-piston/precedents/`). PTFE isn't a sure fix. It grows about 2 mm round the Ø40 ring when hot, charges strongly against aluminum powder, and leaves AlF₃ in the melt if it sheds | Keep `L287`. Add two candidates and try all three on a plate at FT-0's first heat: a high-temperature felt strip (the usual powder-bed platform seal), such as MSC 88025515 (aramid, 1 in. x 1/8 in. x 10 ft, rated 425 °F, $19.52), and a 1/8 in. PTFE braid, such as MSC 31939903 (sanitary, 35 ft, $131.22) or 31951817 (soft filament, 35 ft, $89.13). Both read Jan 2 | $108.65-150.74 |
| 3 | `L289`, polyester lacing tape with a wax finish (A-A-52081 finish B, 15-32 % wax) | Within about 100 mm of the block the leads run 55-160 °C, so the wax melts and can drip into the gap under the block ([calcs 3](calcs.md#3-how-hot-the-well-blocks-leads-run-and-where-the-lacing-and-splices-sit)). It doesn't fog the optics: its vapor pressure is too low. **Don't substitute the Kapton tape (`L172`).** 3M 5413's silicone adhesive outgasses TML 1.50 %, CVCM 0.50 % | Lace only 150 mm or more from the block ($0), or swap it for a waxless tape: Techflex LT4-S2-FD-NT750, fiberglass with a PTFE finish ($121.87 at Digi-Key) | $0, or +$47.72 |
| 4 | Optional: an M2 helical insert kit for `MK-04`'s substrate taps | An M2 x 8 through the 6.00 disc engages only about 2.1 mm of `MK-04`'s 3.0 mm tap. Hot and overaged, that thread holds about what the clamp puts on it, 0.77 kN ([calcs 4-5](calcs.md#4-screw-clamp-force-when-the-cassette-heats)). It will be the first thing to wear | Recoil 35028, M2 x 0.4, 15 inserts ($57.99 at Zoro, read from a search listing), or Fastenal's 15-piece M2 x 0.4 304 kit with drill, tap and tools (SKU 11544339, $112.69, read Jan 2). Fit them from the start or at the first loose thread. To use them from the start, add the kit to the Jan 4 order | $57.99-112.69 |
| 5 | For reference: `MK-05` at Xometry, on hold over a DFM question (countersinks in the drawing, plain holes in the STEP) | The drawing called for M2 x 4 flat heads, which can't reach the plate through a 6.00 disc | **Fixed on this branch:** M2 x 8 (as `L061` buys). The countersinks stand: 90° to Ø4.4 | - |
| 6 | `L015`, the loop inhibitor (ONLY IF), order by Jan 8 | If the laser's or the head's manual lists aluminum wetted parts, copper from the loop's brass plates out on the aluminum and pits it even where they don't touch ([calcs 8](calcs.md#8-dissimilar-metals-anodic-index-in-volts-from-mil-f-14072s-table-as-reprinted-in-machinerys-handbook)) | Read both manuals' wetted-materials lists before Jan 8, and buy `L015` if either has aluminum (unless the manual forbids additives) | $120 if bought |
| 7 | **`MK-24-S` from Xometry (due about Jan 8-11), when BYU drills its holes A to C** | Its tap E, for the T3 nozzle's M2 x 16, has 4.0 mm of thread, but the screw reaches 4.4 mm and can jam on the incomplete threads before it clamps. Its heater holes, drilled 6.10, leave the cartridges' hottest line at about 415-565 °C at full power in argon ([calcs 10](calcs.md)) | Run an M2 bottoming tap to 5.0 in holes E (the drawing is fixed on this branch). Measure the cartridges and ream the heater holes to their largest OD + 0.03-0.05 instead of drilling 6.10 (Sterling's call) | $0 |

## Ranked findings

Ranked by what goes wrong and how likely it is. The date is when the decision is needed, from the list's order-by
dates and the cut order.

| | Part | Problem | Fix | Cost | By |
|---|---|---|---|---|---|
| 1 | `MK-04`, `MK-25`, `MK-29c` plates in their bores; `MK-03`, `MK-24` on their standoffs | Nothing centers the plate: the socket and set screw allow 0.06-0.21 mm, the whole gap. The standoff screws are all that locate each block, and they bend and slip a little every heat (calcs 9). The T3 plate also moves 37 µm in y at 200 °C. 6061 on 6061 galls | Fattest tube, a rod clamp with sideways adjustment, centering with shims at assembly, a free-travel check cold and hot, the gap checked all round at 200 °C after the first heats. When plates and blocks are next drawn: sockets bored to their measured rods + 0.02-0.04, and the blocks located on the rod axis with radial pins and slots | $0 | Jan 8 (decision 3); FT-0's first heats |
| 2 | `MK-27a` to `d`, the T3 nozzle and collector | The block under the PEEK grows 0.38-0.48 mm more than the cooler bodies across their two M2 x 16 screws (x ±64). Each screw is bent about 3-4.3 times past its elastic limit every heat, and one fitted centered touches its hole wall and kinks at the block face. The PEEK also shears its RTV seal about 0.27 mm at the ends ([calcs 9](calcs.md#9-screws-that-tie-a-hot-block-to-a-cooler-part-the-sideways-misfit)) | Fit the screws at the inner edge of their holes (0.4 mm of travel) and torque them lightly (100-150 N of clamp) so the heads slide, or fix one end and slot the other. Don't retighten after heats: that forces another bend. A DIN 6796 M2 spring washer won't fit the Ø4.4 counterbores. If there is headroom, an M2 x 30 over a 13 mm sleeve flexes the misfit elastically | $0, or a redraw | before `MK-27a` to `d` are cut ("later") |
| 3 | `L378`, the RTV on `MK-27b` and `d` | It lines the T3 gas channels, so it is the largest silicone source in the gas that crosses the bed, and the PEEK tears it every heat (row 2) | Leave it off this joint: the faces are flat to 0.03 and clamped, and a leak there is argon into argon. Keep the line: the drawings use the same tube on the hopper seams (`MK-08a`, `b`, `MK-28a`, `b`), the recoater cord's clamps (`MK-08c`, `MK-28c`) and the hopper outlet inserts (`MK-29d`), all at box temperature. If it does go on the T3 joint, bake the bonded plates at 200 °C before the first T3 build and change the cover slide | $0 | when `MK-27a` to `d` are assembled |
| 4 | `MK-04`'s M2 taps (`L061` screws) | 2.1 mm of thread; hot and overaged it holds about what the clamp puts on it; it creeps and wears | 0.15 N·m, retorque after the first heats; helical inserts | $57.99-112.69 | Jan 4 order, if from the start |
| 5 | `L287`, the wiper rope | Sheds glass fibers into the powder | Test a felt and a PTFE braid beside it at FT-0 (MSC 88025515 and 31939903 or 31951817) | $108.65-150.74 | Jan 12 (the felt ships in about 2 weeks) |
| 6 | Cooling loop (`L015`) | Aluminum wetted parts with brass in the same water get pitted | Read the manuals' wetted materials; inhibitor if aluminum | $120 | Jan 8 |
| 7 | `L289`, the waxed lacing | Wax melts and drips near the block | Lace 150 mm or more away, or Techflex LT4-S2-FD-NT750 | $0 or +$47.72 | Jan 21 |
| 8 | `MK-27b`, `d`, unfilled PEEK above its Tg | Creeps a little under the M2s (2-5 MPa): the slot moves 15 µm or less of its ± 50 µm | Nothing more once row 2's light-torque fit is used, since that joint doesn't rely on clamp. GF30 PEEK isn't needed | $0 | first T3 heat |
| 9 | `MK-03s`, `MK-24s` screws | The same sideways misfit as row 2, milder: 1.9-2.6 times the M3's elastic limit. They also locate the bore (row 1) | Check the gap all round at 200 °C after the first three heats, and re-torque once. Radial pins and slots when the blocks are next drawn (row 1) | $0 | FT-0's first heats |
| 10 | Heater cartridges in Ø6.10 drilled bores | In argon, at full power, the sheath's hottest line runs about 215-365 K over the bore wall: about 415-565 °C once the block nears 200 °C, and 270-305 °C on hold ([calcs 10](calcs.md)). Within an Incoloy or stainless sheath's rating, but it shortens heater life | `MK-03` and `MK-04` (Xometry, 6.10): leave them. The ones BYU drills (`MK-24`'s holes A, `MK-25`): ream to the measured cartridges' largest OD + 0.03-0.05, which cuts the rise to about 130 K. Or boron nitride paste (bake its binder out). Not nickel anti-seize | $0 | when `MK-24-S` arrives |
| 11 | `L401` (mPPE, 80 °C), `L400` (PUR, about 80 °C), `L402` (vibration motor) | The still-air box reaches 71 °C, within 9 K of the cables' rating, and small motors are often rated at 60 °C | Keep the box fan on (or the 45 °C box-air hold); read `L402`'s rating when it is picked | $0 | S2 |
| 12 | `MK-27f`, a hardened 416 dowel in the T3 plenum | 416 is the stainless that rusts most readily, and it sits upstream of the slot | A 316 Ø4 x 12 m6 pin when convenient; hardness isn't needed | about $6 (est.) | before the T3 is built |
| 13 | `L172`, Kapton 5413 | Not a problem where it is used. It becomes one if it goes on hot parts inside the box | Keep it off them | $0 | now |
| 14 | `L13-BRUSH`, a nylon strip brush (HOLD) | Nylon charges against aluminum powder and holds fines | A stainless-bristle strip brush when it comes off hold, such as MSC 09301060 (36 in., 1 in. bristles, backordered on Jan 2; check its backing fits the 3/16 in. holder) | about $100, against $13.55 | when un-held |

Also found, and fixed on this branch (commits e1a818b6, a2169c21 and b293879d):

- **`MK-01` holes A and A2, and `MK-01c` hole A, said "M3 x 35 SHCS up through the Macor standoff".** Under the head
  the stack is 6.6 mm of deck plus 12.7 mm of Macor, so an M3 x 35 would need 15.7 mm of thread in the block's
  M3 x 6 tap and would bottom out before it clamped. Audit 2 F-03b fixed the list (`L280`, Bolt Depot 22474,
  M3 x 25, 5.7 mm of thread) but not the drawings. `parts.py`, `pieces.json` and both PDFs now say M3 x 25.
- **`MK-05` said "M2 x 4 flat head".** It is now M2 x 8, as `L061` and bom-full buy and as `MK-29b` already says.
- **`MK-24`'s tap E, for the T3 nozzle, was 4 deep.** `MK-27a`'s M2 x 16 reaches 4.4 mm (12 mm body less its
  2.4 mm counterbore, plus 2 mm of PEEK), so it is now 5 deep with a bottoming tap. `MK-24-S` comes from Xometry
  with the old 4.0: tap it to 5.0 at BYU (top table, row 7). The collector's tap F stays at 4 (its screw reaches
  3.4).
- In each case only the callout changed. The page text and a pixel diff of the PDFs confirm nothing else moved.
  The rest of the rebuild's output (`bought.csv`, DXF timestamps) was left out of the commits.
- **Not fixed: bom-full** (a Dec 17 snapshot) still carries the M3 x 35 on H4/B0183 and in its hole tables.
  The Jan 4 list's `L280` is right, and the Jan 4 list is what gets ordered. Rebuilding bom-full would churn
  hundreds of unrelated prices, so it was left alone.

## The checks, area by area

### Heat and expansion

Temperatures are the FE's. Limits are makers' numbers where cited, otherwise the usual handbook values.

| Part | Temperature | Limit | Verdict |
|---|---|---|---|
| Cassette, 6061 (`MK-03`, `MK-04`, `MK-05`, `MK-24`, `MK-25`) | 195-202 °C held; block TC to 216 °C; substrate top +40 to +106 K in no-dwell builds (to about 306 °C) | 6061-T6 overages at 200 °C: after 10,000 h at 204 °C, yield 103 MPa and UTS 130 MPa at temperature (Matmatch) | right. Stiffness and flatness are fine; what it costs is thread strength and wear (calcs 5) |
| Macor standoffs (`MK-03s`, `MK-24s`) | 200 °C top, about 37 °C bottom | 800 °C continuous (Corning) | right |
| PEEK plates (`MK-27b`, `d`) | 197-199 °C on the block face, 38-69 °C on the other | Tg 143 °C (Victrex 450G); continuous use about 250 °C | watch (row 8) |
| RTV (`L378`, Permatex 81630) | to about 199 °C | −54 to 343 °C intermittent (Fastenal) | watch (row 3) |
| Rod seals, FKM (`L096`) | 42-51 °C with the fan; 77/65 °C in still air at the end of a build | FKM about 200 °C (Parker) | right |
| Heater leads' fiberglass braid, splices' heat-shrink (`L294`), PTFE extensions (`L292`) | 55-160 °C within 100 mm of the block; splices at 150 mm or more stay under 100 °C | glass braid well over 200 °C; polyolefin 125 °C; PTFE 200 °C (M16878/4) | right, with the splices kept 150 mm out |
| Lacing (`L289`) | 55-160 °C near the block | wax melts at 60-90 °C | change (row 7) |
| Cables in the box (`L400`, `L401`) | box air 39 °C with the fan, 71 °C in still air | 80 °C | watch (row 11) |
| X-LSM100B | 37-39 °C with the fan, 59-71 °C without | Zaber rates 50 °C | keep the fan on (already the plan) |
| Window and cover slide (fused silica) | lid about 30 °C, 42 °C without the fan | - | right |

- **The piston and its bore.** The plate and block are the same alloy, so only the plate running hotter than the
  block closes the gap: at worst 54 µm (Ø40) and 61 µm (T3). From the smallest clearance the drawings allow
  (100 µm a side on both beds), that leaves 46 and 39 µm, but only if the plate starts centered. See row 1.
- **The heater plate.** The rod sits in its socket on a dog-point set screw, not a press fit. So when the aluminum
  grows 0.014 mm more than the 304 across the socket at 200 °C, the rod is still held. The cartridges sit in
  plain Ø6.10 bores (row 10).
- **The window mount.** The fused silica window sits in a 6061 seat (`MK-02a`, Ø100.5 for a Ø100 window), with
  knife-cut FKM gaskets. At 42 °C the seat grows about 0.05 mm, so it gets looser, not tighter. At 0 °C, in a
  cold truck, it still has about 0.2 mm a side. FKM at these temperatures takes no compression set worth the
  name. Right.
- **Screws.** The hot clamp is in calcs 4, the hot threads in calcs 5, and the sideways misfit in calcs 9.
  316 screws in 6061 don't gall, and the overaged 6061 threads are the weak link only on the M2 substrate screws
  (row 4).

### Aluminum powder

- **Sparking pairs.** The pair to keep apart is rusty steel and aluminum fines: struck together, they give thermite
  sparks (NFPA 484). Nothing in the box is plain steel that can rust, with three small exceptions:
  - the 416 dowel `MK-27f` (row 12);
  - the black-oxide collar on `MK-22b`, which is outside the box on the head (oil it once);
  - the galvanized band of the `L285` loop clamp, where zinc on aluminum is harmless dry.

  The powder cans (`L398`) are tinplate: keep them dry, because a scratched can rusts. The tools are right: an
  aluminum bronze scoop (`L369`, HOLD), the non-sparking pan in `D1-KIT`, and a horsehair brush (`L397`).
- **Static.** The insulators that touch powder are:
  - the silicone blade (`L405`);
  - the PEEK plates' edges (T3);
  - the nylon strip brush (`L13-BRUSH`, row 14);
  - the polyethylene glove bag (`L371`);
  - a PTFE braid, if it is chosen (PTFE charges most strongly against aluminum).

  In argon none of them can ignite anything. In air, the risk is fines clinging to the insulators. Ground the can,
  the scoop and the funnel, not the bag (`L327`, `L368`), and pour slowly. Metal touching powder is 304 or 6061
  and grounded through the frame (`E8-BOND`). Right.
- **Iron and other contamination, and wear into the powder.** What could get into the powder:
  - glass fibers from the rope (row 5);
  - wear from the silicone blade (look at the first sieve);
  - aluminum galled off the bore if the plate touches (row 1);
  - aluminum from the M2 taps as they wear. That is the same alloy family as the powder, so it matters little.

  No metallic iron gets near the bed except the 416 pin. Iron oxide does, bound in rubber: the maker's SDS for
  `L378` (Permatex 81630, Ultra Red) lists 10-30 % iron oxide, and the red cord (`L405`) is probably pigmented
  the same way. It could only come off as rubber crumbs, which the sieve catches, and AlSi10Mg allows up to
  0.55 % iron (EN 1706), so milligrams in a kilogram of powder don't matter.
- **Cleaning.**
  - Bare 6061, 304 sheet (2B) and PEEK clean with the horsehair brush and IPA wipes (`L170`, `L173`).
  - Decision 9's bead-blasted deck holds fines: brush it, wipe it, and never use compressed air.
  - The rope, a felt or a braid can't be cleaned: replace it (cents a plate for the rope, about $1-4 for felt or
    PTFE).
  - Powder that passes the rope falls down the bore onto the gland. Look there at each substrate change.
  - Degrease every piece that goes into the box after machining (`L093`, Tap Magic, is a cutting oil that bakes
    onto the window).

### The laser: 400 W at 1070 nm, and its reflections

- **What the beam can reach.** The scan field is larger than the bed. It takes in:
  - the deck (bead-blasted 6061, which scatters);
  - the nozzle and collector (6061);
  - the T3's PEEK plates;
  - the hopper walls (304, 2B);
  - the silicone blade when parked.

  The scan software's field limit, set to the bed's outline, is what protects these parts. Check it at S2, with
  burn paper on the deck round the bed. Park the blade outside the field.
- **Bare and anodized aluminum.**
  - Bare 6061 reflects most of 1070 nm, specularly if machined bright. The bead blast on the deck and the
    substrates turns that into scatter, which is what's wanted.
  - Black anodize doesn't absorb 1070 nm the way it looks like it should. The dyes are clear in the near IR, and
    black anodized samples reflect more above 700 nm than undyed anodize does (Marshall et al., Texas A&M,
    arXiv:1407.8265). So don't count on "black" to stop a stray beam.
  - `MK-18b` (black anodized target plate) is right for burn marks, but its dye ablates to fume. Burn with the gas
    flowing and look at the cover slide afterwards.
  - `MK-20c` is printed now (flag below). `MK-19b` and `MK-21a` are outside the box.
- **Plastics, seals and elastomers.** None of the following is in the beam path by design:
  - FKM and PTFE, which give off hydrogen fluoride if burned;
  - PEEK, which smokes;
  - silicone, which leaves silica on the optics;
  - polyolefin and PVC, which smoke (PVC gives off hydrogen chloride).

  The window's FKM gaskets sit outside the clear aperture. The rod seals are under the deck. The rope sits below
  the substrate's top and is shadowed by metal except for the 0.1 mm gap. The field limit is what keeps these
  parts out of the beam.
- **What could fog the optics.** In order:
  1. the RTV in the T3 gas path (row 3);
  2. machining oil left on parts (`L093`);
  3. silicone adhesive tape if it goes on hot parts (row 13);
  4. the PEEK's first-heat water (about 9 ppm for an hour, calcs 7);
  5. the Zaber stages' grease and the cable jackets at 39-71 °C (slow).

  The cover slide is one of the coolest surfaces over the bed, so it collects whatever gets through. Before the
  first build, run one bake-out: cassette at 200 °C for a few hours with the gas flowing. Then change the cover
  slide.

### Argon and purity

- **Oxygen through hoses and seals** ([calcs 6](calcs.md#6-oxygen-through-hoses-tubes-and-seals)):
  - The PTFE sample line `L234` adds 4-38 ppm at the analyzer's 0.15-1 L/min, and it adds it to the reading, not
    the box, so the analyzer reads high. Only the length outside the box counts, and the compression fittings on
    a PTFE tube usually let in more than its wall does. It matters only below about 100 ppm: then cap the inlet to
    check the analyzer's zero, or use `L299`'s 316 tube.
  - The EPDM supply hose (`L298`) adds 0.07 ppm at 86 L/min, and the FKM seals add nothing measurable.
  - In flow-through mode the box's oxygen is set by the purge and by leaks, not by any elastomer here.
- **Moisture.**
  - PEEK gives up about 38 mg of water on its first heat (calcs 7).
  - FKM and EPDM hold little.
  - Nylon ties (`L200`) and PVC hose (`L226`) stay outside the box once powder is in. The dump's glands are
    blanked from FT-0 on (`L275`).
- **Outgassing at temperature.**
  - The 200 °C zone: the RTV (row 3) and the PEEK (one-time water).
  - The leads: the wax (row 7).
  - The gland: the silicone grease (`L095`) at 42-77 °C. It is high-vacuum grade, a thin film, right.
  - Keep nickel anti-seize (`L169`) off the build area and the substrate screws: it carries graphite and nickel
    into the powder.
  - Keep Loctite 243 (`L171`, rated to 180 °C) off the cassette's screws.
  - UHP argon (`L243`): right.

### Contact between parts

- **Galling.**
  - The plate in the bore is the one place it can happen (row 1).
  - Stainless nuts on stainless screws (`L216`, the M4 rivet nuts): run them on by hand, or with a dab of `L169`.
  - 316 in 6061 doesn't gall.
  - The 304 rod runs on FKM with a film of `L095`: right.
- **Galvanic pairs near the cooling water** ([calcs 8](calcs.md#8-dissimilar-metals-anodic-index-in-volts-from-mil-f-14072s-table-as-reprinted-in-machinerys-handbook)).
  - The loop already mixes brass barbs and bronze reliefs with a 316 strainer: 0.10 V apart, fine in water.
  - Aluminum anywhere in that water is 0.50 V from the brass, and copper ions pit it without contact. So: no wetted
    aluminum, or `L015` (row 6). Nothing of ours is wetted aluminum; the question is the laser's and the head's
    own wetted parts.
  - Aluminum with stainless or zinc in the dry argon box (0.30-0.40 V): fine.
- **Seal compatibility.**
  - FKM with silicone grease: compatible.
  - EPDM hose with water and argon: right. Keep petroleum grease and anti-seize off EPDM.
  - FKM in the loop at room temperature: fine.
  - PTFE with everything.
- **Wear on sliding parts.**
  - The rod in its seals (polish Ra 0.4 in the gland zone, per `MK-06a`).
  - The wiper on the bore (row 5).
  - The silicone blade on the deck and the substrate.
  - The M2 threads at each substrate change (row 4).

### Structure, and making it in 117 EB

- **Stiffness.** The frame and the gantry are 6105-T5 (80/20) and 6061. The structural FE is in
  [`struct.md`](../../analysis/out/fea/struct.md), and no material there is near a limit.
- **Flatness after machining.**
  - The deck (`MK-01`, 6061-T651 faced from 12.7 to 10.0) and the plates and blocks (T6511 bar) are
    stress-relieved tempers, so they stay flat when machined.
  - The 2 mm PEEK sheet (`L338`, extruded) will bow once routed (`MK-27b`, `d` on the Pro 404). Clamped between
    body and block it flattens, but its thickness tolerance sets the nozzle's height over the block. Measure it
    before the slot height is checked.
- **Can 117 EB cut it with the tools it has.** Every made piece has a route on the listed machines, and every step
  fits its machine and takes its material ([`../../shop/out/checks.md`](../../shop/out/checks.md)). By material:
  - 6061 is easy throughout.
  - PEEK cuts clean with sharp tools, dry.
  - Macor (`MK-03s`) needs carbide, slow, with coolant, and the shop's yes for the ST-25Y. The fallback is a diamond
    saw and a drill press (cut order row 2). Macor dust needs wet cutting and cleanup, not compressed air.
  - The 304 sheet pieces are cut and bent outside.
  - `MK-24`'s bore is wire EDM outside.
- **Stock and lead times**, from the Jan 4 list's reads:
  - Macor rod `L113`, McMaster, next day;
  - 304 tube `L044`, Speedy Metals, order by Jan 4;
  - PEEK sheet `L338`, BeePlastic, order by Jan 15;
  - FKM sheet `L094`, MSC, order by Jan 6;
  - 6061 bar and plate as listed.

  No material here is long-lead.

## Alternatives, where the current choice is wrong, weak or more than needed

| Now | Option 1 | Option 2 | What changes | Verdict |
|---|---|---|---|---|
| `L287` E-glass rope ($0.84) | High-temperature felt strip: MSC 88025515, aramid, 1 in. x 1/8 in. x 10 ft, rated 425 °F (218 °C), $19.52, ships in about 2 weeks. That rating is at the plate's 200-216 °C, as Nomex's is (DuPont: about 200 °C continuous); a P84 (polyimide, about 240 °C) or PTFE needle felt offcut has more margin. McMaster's Nomex felt asks for a login | Pure PTFE braided packing, 1/8 in. square: MSC 31939903 (sanitary, 35 ft, 500 °F, $131.22) or 31951817 (soft filament, 35 ft, $89.13). Neither page says whether it carries a lubricant; the sanitary (food-grade) kind is the likelier to be plain PTFE | Felt is what powder-bed machines use (the platform seal of EOS's P 110, a polymer machine; NIST's AMMT). Nomex is at its limit, and PTFE grows and cold-flows. Cut either to length hot, not cold | buy both; test all three at FT-0 |
| `L289` waxed polyester ($74.15) | Lace only 150 mm or more from the block ($0) | Techflex LT4-S2-FD-NT750, fiberglass, PTFE finish ($121.87, Digi-Key, 4 in stock on Dec 29's read), or 304 ties (HellermannTyton MBT14S-S, $121.66 a bag of 100, 2,700 in stock) | No wax near the block. Not 3M 5413 | change |
| `MK-27b`, `d` unfilled PEEK (`L338`, $50.87) | PEEK GF30 sheet (stiffer above Tg, creeps less; about 2-3 times the price, est.) | Glass-mica or Macor plates (no Tg; brittle, harder to machine thin) | Only the joint's clamp changes, and with the light-torque fit (row 2) the joint doesn't rely on clamp | keep unfilled |
| `L378` RTV on `MK-27b`, `d` | Leave it off that joint: flat faces clamped (the tube stays for the hoppers, the cord clamps and `MK-29d`) | Bake it out (free) | No silicone in the T3 gas channels, and no seal for the PEEK to tear | leave it off the T3 joint (Sterling's call) |
| `MK-04`'s M2 taps | Recoil 35028 inserts ($57.99), or Fastenal's M2 kit (11544339, $112.69) | A counterbored countersink in `MK-05` so an M2 x 8 uses the tap's full 3.0 mm (a redraw; `MK-05` is at Xometry, on hold) | Thread capacity up about 40 % (option 2) or a steel thread (option 1) | inserts |
| `MK-27f` 416, hardened (`L361`, $8.99) | 316 Ø4 x 12 m6 dowel | - | No rust upstream of the slot | when convenient |
| `L405` red silicone | The same cord, uncolored, if McMaster lists it (red high-temperature silicone is usually iron-oxide pigmented, not stated here) | - | A nit | optional |

**Printed parts (issue 445).** Every printed part is outside the box, at 41-50 °C at most with the box fan on
(`MK-17b`, beside the gland, up to about 77 °C in still air), and the H2D's PC
(`L049`) is right for all of them. Issue 445's calls stand. PPS-CF inside the box adds cost and solves nothing
that 6061 doesn't. Flame-retardant PC is not needed where nothing burns. As for resin: the Form 4 in 117 EB
runs Grey V5, Clear V5 and Tough 2000, whose heat deflection temperatures at 0.45 MPa are 71, 74 and 70 °C
(63 °C for Tough 2000 V1; Formlabs' data as copied in `shop/machines.csv`). That is above these parts' 50 °C with
the fan, but below `MK-17b`'s 77 °C still-air bound, and a part under steady load creeps below its HDT.
Formlabs' High Temp resin would take the heat, but it is brittle and would be one more resin to buy. PC stays.
`MK-17b` (the lead terminal bracket under the gland) sees about 50 °C, 77 °C at worst in still air, far below
PC's heat deflection temperature. `MK-18a`, printed, must be used with the guide laser only; label it.

**More than needed.** Little. 316 screws where 18-8 would do cost cents more. Three FKM sheets (`L094`,
$265.68) make a dozen or more Ø105 gaskets; count the window stacks before ordering, as one or two sheets may do.
The rest is sized to its job.

## Where the current choice is right

Most of the machine: 528 of 628 rows are "right" and 38 more "right, with a note". The ones that matter most:

- **The cassette:** 6061 throughout, with plate and bore the same alloy so the 0.1 mm gap holds. Macor standoffs
  under it. A 304 tube rod as the thermal break through FKM seals with silicone grease.
- **316 screws in the hot zone.** The M16878/4 PTFE extensions and the fiberglass-braided leads.
- **The window stack:** fused silica window and cover slide, with FKM gaskets.
- **The Wiegmann box,** 304: paint would outgas and plain steel would rust.
- **The gas lines:** an EPDM supply hose and UHP argon, plus the PTFE sample tube with its caveat.
- **The powder-side hardware:** 304 sheet, tinplate cans, the aluminum bronze scoop and a horsehair brush.
- **Outside the box:** PC for every printed part, black anodize only outside or as a burn target, and EPO-TEK
  353ND in the rods' potted plugs.
- **The open PRs:** PR 680's 6061 tube with bonded aluminum strips, PR 684's steel collar (oil it), and PR 694's
  knob parts (all outside the box).

## Where the sources disagree

From [`inventory.md`](inventory.md):

- `MK-10a` in `pieces.json` is still the 3-3/4 x 0.125 in. tube; the list buys 4 x 0.250 in. (`L043`). PR 680
  redraws it.
- `MK-17b`, `MK-18a`, `MK-20a` and `MK-20c` are printed per the cut order and `printed/README.md`, but `parts.py`
  and their drawings still say aluminum. Changing them is a design edit for the owners of those parts, so it was
  left.
- The block thermocouple is KMTXL-062U-6 in the model and `PROCEDURE.md`, but KMTSS-062U-6 on the list (`L290`,
  `L303`). Both suit 200 °C.
- `L293` and `L334`, the solenoid valves, don't state their seal elastomer on the list. AutomationDirect's page gives
  `L293`'s as Viton (FKM); `L334`'s McMaster page needs a login. NBR or FKM are both fine for dry argon at room
  temperature.
- bom-full's H4/B0183 still says M3 x 35 (see above).
- `L378`'s line says its RTV is for `MK-27b` and `MK-27d`. The drawings also call for RTV on the hopper end seams
  (`MK-08a`, `b`, `MK-28a`, `b`), the recoater cord in its clamps (`MK-08c`, `MK-28c`), the hopper outlet inserts
  (`MK-29d`, "removable") and, as the alternative to a flat FKM gasket, `MK-02a`'s face on the door. One 3 oz tube
  covers them all, so only the line's wording is short. It is copied into about 20 generated files (the storyboard
  among them), so it was left. On `MK-02a`, use the FKM gasket (`L094`, already bought in surplus): it keeps silicone
  off the window's ring.
- Fastenal's page for `L378` (0610144, read Jan 2 through the lab's rig) gives the maker's part as Permatex 81630,
  −54 to 343 °C intermittent, 24 h full cure, but its description (MIL-A-46106B, "first generation gasket maker")
  is the older Hi-Temp Red's. MIL-A-46106 covers acetic-acid-cure RTVs. Permatex's SDS for 81630 (rev. Jan 7,
  2020) names it Ultra Red, with a mild odor, and lists only calcium carbonate and iron oxide (10-30 % each). So
  the tube is probably not an acetic-acid cure, but neither source says which cure it is. It changes nothing
  here: the advice is the same either way (a full 24 h cure before powder, and none on the T3 joint).

## What the second reviewer changed

| Claim | Verdict | What changed here |
|---|---|---|
| Glass rope scores the bore; PTFE is better | weaker | Scoring dropped to "lesser risk". PTFE's length growth, static and AlF₃ added. Felt added as the third candidate |
| Waxed lacing evaporates onto the optics; use Kapton 5413 | weaker, and the replacement was worse | Wax melts and drips but doesn't fog the optics. 5413 outgasses more (TML 1.50 %, CVCM 0.50 %). Replacement changed |
| M2 substrate screws stretch past proof hot | right number, wrong mechanism | The screw takes a small set and stops. The 2.1 mm aluminum thread is the weak link. Inserts added. `MK-05`'s M2 x 4 fixed |
| PEEK creep takes the clamp | direction right, overstated | The slot moves 15 µm or less. RTV film added to the stack. Spring washers added |
| PTFE sample line adds O₂ to the reading | stands | Added: only the outside length counts; check the fittings |
| Keep silicone grease, not PFPE | conclusion stands, reasoning wrong | Now: keep it because it runs cold, suits FKM and is bought |
| Galvanic pairs | stands, understated | Added: copper ions pit aluminum without contact, so isolating it doesn't help |
| Gap margins 46 and 24 µm | arithmetic right, stack incomplete | T3 clearance corrected (100 µm, not 85; 39 µm left). Centering added as finding 1 |
| (missed) | - | The M2 thread engagement; the RTV in the T3 gas path |

The sideways misfit (calcs 9) and the heater bores (calcs 10) came after that review, and went back to the same
reviewer:

| Claim | Verdict | What changed here |
|---|---|---|
| The T3 nozzle's and collector's M2s bend 3-4.5 times past yield each heat | arithmetic right, the screws do bend; one temperature wrong | The collector body is 79 °C, not 63 (that is the argon leaving it), so its ratio is about 3. The M2 minor diameter is now 1.509 |
| Slip at the PEEK might spare the screws | no | Slip there runs alongside the screws, so only head slip or the hole wall relieves them |
| (missed) The PEEK tears its RTV seal | new | 0.27 mm of shear at the ends each heat: the RTV's likely first failure. Leave it out |
| (missed) The shank reaches its hole wall | new | Fit the screws at the inner edge of their holes |
| (missed) The nozzle's M2 x 16 is longer than `MK-24`'s 4.0 mm thread | new | `MK-24` tap E fixed to 5 deep |
| Fixes: retighten; conical spring washers; a pin at x = 0 | two of three don't work | Retightening forces another bend; DIN 6796 M2 is Ø5 against Ø4.4 counterbores; x = 0 is the slot channel. Now: light torque so the heads slide, or one end fixed |
| Macor standoffs' screws: losing clamp costs only a re-torque | wrong | They locate the bore; the T3 plate also moves 37 µm in y at 200 °C. Check the gap hot, and pin the blocks radially when redrawn |
| Heater sheath 150-290 K over the bore at full power | low at the hot end | The hottest line runs about 215-365 K; "touching one side" lowers it only about 15 %. Ream the bores BYU drills |

## Sources

- 6061-T6 at temperature: Matmatch, 6061-T6 elevated-temperature properties (after 0.5-10,000 h at 100-371 °C).
  ASM Handbook vol. 2 for CTE.
- 304 and 316 CTE: AK Steel product data bulletins, 304/304L and 316/316L (mean CTE 0-100 °C and 0-315 °C).
- Macor: Corning, MACOR machinable glass ceramic data sheet (CTE 9.3e-6/K 25-300 °C, 800 °C continuous).
- PEEK: Victrex 450G data sheet (Tg 143 °C onset; CTE 45e-6/K below Tg, about 120e-6/K above).
- FKM and EPDM temperature ranges and compatibility: Parker O-Ring Handbook ORD 5700.
- Lacing tape finishes: A-A-52081 (finish B, 15-32 % microcrystalline wax). Techflex LT2 and LT4 listings at
  Digi-Key, read Dec 29.
- 3M Polyimide Film Tape 5413 technical data (silicone adhesive; TML 1.50 %, CVCM 0.50 %):
  https://multimedia.3m.com/mws/media/136011O/3m-polyimide-film-tape-5413-tds.pdf (read through a search listing;
  the PDF refuses the runner).
- Black materials' reflectance: J. L. Marshall et al., "Characterization of the Reflectivity of Various Black
  Materials", SPIE 2014, arXiv:1407.8265, and the Texas A&M catalog https://instrumentation.tamu.edu/reflectance-black.
- Anodic index: MIL-F-14072's table as reprinted in Machinery's Handbook, with its 0.15/0.25/0.50 V guidance.
- Combustible metal dusts: NFPA 484.
- Piston seals in powder beds: Freemelt US 11214004 and Boeing US 11897032 (in `feed-piston/precedents/`); EOS P 110
  platform seal (EOS store); NIST AMMT.
- Oxygen permeability of fluoropolymers: PFA and FEP values (4.5-5.9 barrer); Curbell's table puts PTFE near
  2.3 barrer, so the audit's number errs high.
- Argon thermal conductivity: E. W. Lemmon and R. T. Jacobsen, Int. J. Thermophys. 25 (2004) 21 (0.0266 W/mK at
  500 K, 0.0305 at 600 K); air from Incropera, Table A.4.
- Thread and washer sizes: ISO 724 (M2 d3 1.509, M3 d3 2.387); DIN 6796 (M2 conical spring washer Ø5).
- ASTM A269 for the 1/2 in. tube's OD tolerance (±0.005 in.).
- Fastenal 0610144 (`L378`) and 11544339 (an M2 insert kit), and MSC 88025515, 31939903 and 31951817 (the felt and PTFE braids) and 09301060 (a
  stainless strip brush), read Jan 2 through
  the lab's browser rig (AS6510, BYU). Permatex SDS for 81630, Ultra Red 3 oz tube, rev. Jan 7, 2020 (a copy hosted
  by Purdue Physics: https://www.physics.purdue.edu/primelab/safety/MSDS/SDS/Ultra%20Red%20Gasket%20Maker%2081630.pdf).
- AlSi10Mg composition limits: EN 1706 (EN AC-43000, Fe 0.55 % max).
- Prices and stock: each line's seller page as read in `shop/out/jan4-final.csv`; Digi-Key pages for
  LT4-S2-FD-NT750, MBT14S-S and MLT1S-CP read Jan 2; Zoro's Recoil 35028 from a search listing (Zoro and McMaster
  refuse the runner; through the rig, McMaster asks for a login and Zoro shows a blank page).

## What's not done

- The laser's and the hurrySCAN's wetted materials aren't known until their manuals are read (row 6).
- McMaster (the Nomex felt, `L405`, `L13-BRUSH`) now asks for a login to show product detail, even through the
  lab's rig, and Zoro (the Recoil kit) shows a blank page there, so those stay unread. The felt and the PTFE braid
  were priced at MSC instead, through the rig, on Jan 2.
- `L378`'s exact cure chemistry isn't stated by either source (see below); its SDS lists no acetic acid.
- `L378`'s line text still names only `MK-27b` and `MK-27d` (see [Where the sources disagree](#where-the-sources-disagree)).
- The sideways misfit and heater-bore results are hand calculations, not FE runs. The light-torque fit for the T3
  nozzle and collector should be tried on the first T3 heat, with the slot height measured before and after.
- bom-full isn't rebuilt (see above).
- The `MK-17b`, `MK-18a`, `MK-20a` and `MK-20c` material fields in `parts.py` are left for the owners of those
  parts.

## Files

- [`inventory.md`](inventory.md), [`inventory.csv`](inventory.csv), [`inventory.py`](inventory.py): every part and
  its material, with a verdict. Run `python3 desktop-lpbf/fast-track/audit-dec26/materials/inventory.py`.
- [`calcs.md`](calcs.md), [`calcs.json`](calcs.json), [`calcs.py`](calcs.py): the ten hand calculations. Run
  `python3 desktop-lpbf/fast-track/audit-dec26/materials/calcs.py`.
