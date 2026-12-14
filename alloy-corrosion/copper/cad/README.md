# CAD: the copper electrode cap, well lid and coupon tray

Printable CAD for one copper corrosion station on the CubXL, and the force and fit checks that
the [copper protocol](../protocol.md) §2 asked for before anything is built. Nothing here has
been printed or bench-tested. Every number below comes from [`cad_check.py`](cad_check.py) →
[`cad_check.json`](cad_check.json); every dimension from [`cad_cu_cell.py`](cad_cu_cell.py).

**Print the v2 well lid, not `well_lid.step`** (found 2026-10-19, making the [BOM](../../bom/README.md)).
Here the AS568-006 seals against a 0.2 mm printed ledge between the counterbore and the 8 mm
bore. As an annular plate that ledge sees about 200 MPa at the nominal 23.6 N, four times PETG's
yield, and would lift 0.66 mm, more than the ring's 0.38 mm squeeze.
[`well_lid_v2_006.step`](../../bom/cad/well_lid_v2_006.step) adds a 0.4 mm step under the bore,
so the ceiling is 0.6 mm thick (about 24 MPa). It still clears the carrier's legs, by 0.2 mm. The files in this
folder are unchanged, so the simulations and the animation still match them.

![Station S1 in section with the cap seated, and the parts exploded](cad_preview.png)

![The seated station cut through the well axis, with dimensions](cad_section.png)

| File | What it is |
| --- | --- |
| [`cad_cu_cell.py`](cad_cu_cell.py) | Parametric CadQuery 2.8 model of every part. Writes the STEP and STL files, `assembly.step` and [`cad_parts.json`](cad_parts.json) |
| [`ref_b19_cap.py`](ref_b19_cap.py) → [`ref_b19_cap.json`](ref_b19_cap.json) | **The cap for B19's replacement** (bent; tip leg 16 mm, wire leg 6.7 mm): `electrode_cap_bent90`, the electrode as measured (`ag_agcl_ref_bent90`), the checks and `ref-b19-cap.png` ([below](#the-cap-for-b19s-replacement-2026-12-14)) |
| [`ref_bent90.py`](ref_bent90.py) → [`ref_bent90.json`](ref_bent90.json) | A bent reference in the cap, as first drawn (2026-11-11) for a 17 mm tip leg and a 6 mm wire leg: the checks and `ref-bent90.png` ([below](#a-bent-reference-the-vendors-lf-2-bent90-checked-2026-11-11)). Its cap is kept in memory only since 2026-12-14 |
| [`ref_received.py`](ref_received.py) → [`ref_received.json`](ref_received.json) | B19 as it arrived (2026-12-09), in the bent cap and with its tip at 3.0 mm, and what holds the Pt coil on the v2 carrier; the figure `ref-received.png` ([below](#the-reference-as-it-arrived-and-what-holds-the-coil-2026-12-09)) |
| [`ref_stock_concept.py`](ref_stock_concept.py) → [`ref_stock_concept.json`](ref_stock_concept.json) | A concept: the cap for a stock LF-2, with the steel disc on a platform beside it, under the PAW-V2 mount; the checks and `ref-stock-concept.png` ([below](#a-stock-reference-with-the-disc-on-a-side-platform-concept-2026-11-19)) |
| [`cad_check.py`](cad_check.py) → [`cad_check.json`](cad_check.json) | O-ring loads, friction, magnet pull, vapour loss, press-on pressure, masses, clearances |
| [`carrier_check.py`](carrier_check.py) → [`carrier_check.json`](carrier_check.json) | The electrode carrier, v1 against v2: fits, the legs' stiffness, the liquid level and the print; the figure `carrier-v2.png` ([below](#the-electrode-carrier-v2-2026-12-07)) |
| [`plot_cad_preview.py`](plot_cad_preview.py), [`plot_cad_section.py`](plot_cad_section.py) | The two figures above |
| `*.step`, `*.stl` | One per part. `*_section.stl` is the same part with the 90° wedge facing −y cut away, for section views |
| `assembly.step` | The tray with all four stations, S1 with the cap seated |

```bash
pip install cadquery            # 2.8.0
python cad_cu_cell.py           # parts, about 10 s
python cad_check.py             # numbers
xvfb-run -a python plot_cad_preview.py && python plot_cad_section.py
```

## Two findings to act on first

**1. Drop the radial O-ring from the cap. Seal by clearance and hold the cap down with two
small magnets.** The protocol's cap sealed with an AS568-016 O-ring on a 16 mm boss, pressed on
by the gantry and pulled off by the electromagnet. The extraction force is too close to what the
magnet can pull:

- The ring's radial load at the nominal 12.9 % squeeze is 36.8 N (75 A FKM, Lindley's formula).
  With the AS568 cross-section tolerance and ±0.05 mm on the printed gland, it is 11–71 N.
  Friction at µ 0.2–0.6, with up to 2× breakaway after an hour's dwell, gives **2.3–85 N to pull
  the cap off**, and 7–22 N for the gantry to push it on (nominal squeeze).
- The P25/20 electromagnet is rated "5 kg minimum" holding force, which needs a thick armature
  and full contact. The same-size Eclipse M52172 loses two thirds of its pull at a 0.09 mm gap.
  A thin disc saturates: a 0.5 mm disc carries at most 11 % of the rated flux² (5.7 N), a 1.0 mm
  disc 46 % (22.8 N), and only ≥ 1.5 mm reaches the full 50 N.
- So the pull margin (available ÷ needed, at µ 0.4 and 1.5× breakaway) is **1.03 with a 1.0 mm
  disc at full contact, 0.77 at a 0.09 mm gap**, and 0.07–0.59 at the worst case. Not usable.

The recommended cap (`electrode_cap`) instead slides over the boss with **0.12 mm radial
clearance** and no O-ring. Over the 3.2 mm land, water vapour escapes at **1.6 µL/h** (1.0–2.5 µL/h
for 0.07–0.22 mm clearance): **1.1 % of the 150 µL in a 63 min spot**, against 6.1 µL/h with no
cap. The headspace sits at about 89 % RH, and the liquid surface stays in contact with room air,
so it stays air-saturated as [`sim_well.py`](../sim_well.py) assumes. Air escapes through the gap
as the cap goes on at 8–33 Pa, so no vent is needed.

With no friction, something must keep the cap down against its two pogo pins. Two 4 × 2 mm N45
magnets sit in the lid under a 0.4 mm printed skin and pull on two 3 × 2 mm steel slugs in the
skirt: an estimated **1.6–2.3 N** (4.12 N each at contact per the supplier, derated for the skin
and the small slug; the derating is a guess until measured). That sets the rule for the pins:
**at most 0.4 N each at the seated stroke**. P75-class pins can be 1 N or more, so measure them.
The electromagnet then has to lift about 2.4 N: a margin of 9.4 at contact, 7.0 at 0.09 mm and
3.0 at 0.18 mm with a 1.0 mm disc. The two magnets also clock the cap, so its pins land on the
±30° pads. Both 0° and 180° are stable, and 180° swaps the reference and counter pads, so set
the cap's index mark by hand at the park cup; the protocol's OCP window at cap-on (step 3)
catches a cap put down backwards. The cost is approach tolerance:
the decap height has to be jogged to the disc top within about ±0.15 mm, not PANDA-film's ±3 mm,
which works because its vial caps rest almost free on their vials.

The O-ring cap is still built (`electrode_cap_oring`), if a bench test shows the clearance cap
loses too much water. If it is used: it **must have its 0.3 mm vent**. Without it, the
headspace trapped once the ring meets the boss (877 µL squeezed to 261 µL) rises 2.4 bar,
which is 49 N on the cap: the cap springs back off. With the vent, the rise is 0.57 kPa at
5 mm/s and 3.8 kPa at 20 mm/s. To make it workable, use a PTFE-encapsulated or lubricated ring
(µ near 0.1), a disc of at least 1.5 mm, and full contact.

**2. The wetted spot is 1.5–1.9 times the area the O-ring's ID suggests.** Squeezed 21 % in the
counterbore, the AS568-006 touches the metal only from **r ≈ 1.8–2.0 mm** outward (the ring's
centre radius is 2.34 mm; the contact half-width is 0.34–0.55 mm by three estimates). Inside
that, the liquid reaches the metal everywhere, including a thin crevice under the ring's curved
inner face. The wetted area is **0.101–0.126 cm², not 0.0661 cm²**. The ring can also sit up
to 0.27 mm off the bore's axis. The protocol already says to measure the real area from the
attack ring after the test. This makes that step essential, and it changes the current
densities in the protocol and in `sim_well.py` by the same factor. If a well-defined area
matters more than the O-ring's simplicity, use a punched flat FKM or PTFE gasket instead. Its
hole edge, not a curved face, then sets the area. An FEA of the squeeze would narrow the range; it was not done.

## The parts

| Part | Material | Key dimensions |
| --- | --- | --- |
| `well_lid` | PETG, one per station | 24 × 35 × 6 mm plate on the coupon face. Face-seal counterbore Ø7.30 × 1.40 underneath for the AS568-006; Ø2.90 throat to z 1.60; Ø8.0 bore. Ø16.0 boss, 4.0 tall, 0.8 mm lead-in chamfer. M3 clamp holes at y ±14 with Ø6.5 head counterbores. Ø1.6 eyelet holes at (±10, 15). Two Ø4.1 × 2.1 magnet pockets at r 10.3, 60° and 240°, under a 0.4 mm skin |
| `lid_pads`, `lid_eyelets` | copper foil (3M 1181), brass eyelets | Pads at r 10–12, ±30° about +x (counter) and −x (reference), 0.07 mm. A tail along y to an eyelet, which carries the pad through the lid to a spring pin in the tray |
| `face_oring_006` | FKM 75 A, AS568-006 | Drawn squeezed to 1.40 mm, area conserved |
| `electrode_cap` (recommended) | PETG | Ø25 body; Ø28 flange from z 12 with a 45° underside; disc recess Ø25.4 × 0.5 and rim as on `VialCap16mm.step`. Skirt bore Ø16.24 × 4.3 with a 0.8 mm chamfer. Ø6.0 socket for the carrier. Ø2.05 reference bore and a Ø0.6 coil-lead hole up to the recess floor. Pogo pins at (±11, 0); 0.6 mm wire grooves in the recess floor, under the disc. Two Ø3.05 × 2 mm pockets for steel slugs in the skirt underside, at r 10.3 |
| `electrode_cap_oring` | PETG | As above, without the steel slugs, plus an internal groove for the AS568-016: Ø19.10 bottom (1.55 mm gland depth, 12.9 % squeeze on Ø16.00), 2.40 mm wide, z 0.9–3.3, 45° roof. 0.3 mm vent through the ceiling into a 1 mm side channel |
| `electrode_carrier` (v2, 2026-12-07) | PETG | Press-fit plug Ø5.95 × 3.0 with a Ø7.6 flange. A Ø4.0 sleeve guides the reference. Three 50° legs (centred on 60°, 180°, 300°) out to r 3.3 hold the coil inside them, down to 2.2 mm above the metal: r 2.8–3.3 along the coil, a 45° seat over its top turn, r 2.4–3.3 above it, merged into the sleeve over the top 3.2 mm ([below](#the-electrode-carrier-v2-2026-12-07)). Replaceable, so the Pt coil can be cleaned or swapped between alloys (protocol §2) |
| `steel_disc` | low-carbon steel | Ø25.3 × 1.0 on 0.13 mm 3M 468MP. Its top is the magnet contact, 16.0 mm above the skirt underside |
| `ag_agcl_ref` | leak-free Ag/AgCl | Ø2.0, tip 3.0 mm above the metal, top 13.6 mm above the skirt underside: **16.6 mm**, the longest that fits under the disc, and what the CAD draws. Being quoted as a 15.5 mm barrel with a bare silver-wire lead, the vendor's only option this short (2026-11-10). Its top then sits 12.5 mm above the skirt underside, about 1.8 mm under the groove floor, so the wire has room to bend into the −x groove ([BOM B19](../../bom/README.md#electrodes)) |
| `pt_coil` | Pt, 0.25 mm | Five turns at r 2.625, 2.4–4.0 mm above the metal, as in `sim_well.py` |
| `cap_pogo_pins` | spring pins | Ø1.02 barrel, 1.0 mm stroke out when free; ≤ 0.5 N each at the seated stroke |
| `coupon_tray` | PETG | 105 × 55 × 21.5 mm, deck x 170–275, y 220–275 (2 mm taller since 2026-11-09, for the 16 mm P75 pins; 15 mm deeper since 2026-12-01, for a second pair of deck keys). Four 20.6 mm square pockets, floor at deck z 16.0, corner reliefs, pry slots. A WE spring pin up through each floor. Ø4.0 × 6 holes for M3 heat-set inserts at y ±14. Pad spring pins at (±10, 15). Bus channels 4 × 3 mm in the underside, 5 mm deep under each pad pin, out at the back edge at x 222.5. Two deck-key pockets under the front edge, at (187.5, 225) and (262.5, 225) ([`../../bom/deck-keys.md`](../../bom/deck-keys.md)) |
| `ptfe_blank` | PTFE | Ø20 × 6 disc for S4 |
| `shim_1mm`, `shim_3mm` | PETG | Under thinner pieces, so the face stays at deck z 22 |

**Heights, for placing the parts** (all in [`cad_parts.json`](cad_parts.json)): coupon face deck
z 22; lid top 28; boss top 32; cap seated: skirt underside 28, flange 40, disc top (magnet contact)
44. All are 2 mm higher than before 2026-11-09, when the tray grew for the 16 mm pins. The renders
and the animation still show the old tray. Carried, the cap's lowest points are the carrier legs at 35.8 mm below the carriage, the coil
at 35.7 and the reference tip at 35.0, with the magnet face 16 below the carriage.
`../deck_cu.py` uses 35.0, so the copper deck check should add 0.8 mm. Its margin is 14.5 mm.

**It fits as a vial cap does.** The flange is the vial cap's 28 mm, which clears the PAW-V2
mount's IR housings by 3.0 mm a side, the same as a vial cap. The cap's body is solid where the
break beam crosses below the magnet face (PANDA-film Fig. 2B), so the beam sees it as a cap.
The 25 mm body clears the next station's lid and pads by 0.5 mm at the 25 mm pitch. The
reference tip sits 3.0 mm above the metal. The cap weighs 13.5 g: 8.5 g of PETG and a 3.95 g disc.

## The face seal and the clamp

- AS568-006 in the 1.40 mm counterbore: **21.3 % squeeze** (14.9–27.3 % with tolerances), gland
  fill 80.8 %, no stretch (the ring is free inside the Ø7.30 counterbore).
- Load (Lindley; E from Shore A by Gent's relation, 5.5 / 7.1 / 9.4 MPa at 70 / 75 / 80 A):
  **23.6 N** nominal at 75 A, 10–51 N across hardness and tolerances.
- Two M3 screws into heat-set inserts: 51 N preload each covers twice the worst case. That is
  about 30 mN·m at K = 0.2, finger-tight with a hex key.
- The lid bows at most 0.09 mm under that load (0.18 mm if the PETG creeps to half its modulus
  overnight), against 0.38 mm of squeeze. This is a simply supported upper bound; the lid also
  bears on the coupon face around the counterbore.

## Printing and assembly

- **PETG**, 0.12–0.16 mm layers, 100 % infill for the lid and the cap (no porous infill near
  the liquid), slow outer walls. Calibrate the printer's hole and boss diameters on a test
  coupon first; the cap's 0.12 mm clearance depends on it.
- **Lid: bottom face on the bed.** That face and the coupon must be flat: it is the face seal's
  hard stop. The counterbore's ceiling is a short bridge, and the O-ring seals against it, so
  inspect it and face it flat with a 7 mm counterbore tool if it is rough. Pause the print at
  the top of the magnet pockets (z 5.6), drop in the two magnets with the same pole up, and resume.
  The boss's outside is the cap's guide: no seam on it.
- **Cap: skirt down on the bed.** The ceiling bridges 16 mm. Press the two steel slugs (3 mm
  drill rod cut to 2 mm) into the skirt underside with a drop of cyanoacrylate.
- **Carrier: turned over, plug on the bed** (the plates' "flange down"), so its legs print upright. Use v2 ([below](#the-electrode-carrier-v2-2026-12-07)); the printer has trouble with v1's thin legs.
- **Post-process:** ream the reference bore to 2.05 mm. Drill the 0.3 mm vent (O-ring cap only).
  Melt in the M3 inserts. Set the brass eyelets and lay the copper-foil pads over them.
- **Assemble the cap:** wind exactly five turns of 0.25 mm Pt on a 5.0 mm mandrel, with the lead leaving the
  top turn straight up, then bring the bottom end up the outside of the coil and twist it round the lead
  just above the top turn ([below](#the-reference-as-it-arrived-and-what-holds-the-coil-2026-12-09)).
  Slide the coil up between the carrier's legs, the lead through the carrier's 0.6 mm
  hole. Push the coil up level onto the three seats and draw the lead taut. Press in the carrier, pull the
  lead taut through the cap and bend it into the +x groove at once. Push
  in the reference to its 3.0 mm protrusion and seal its top with a dab of silicone. Solder the
  reference and coil leads to the pins' tops, routed in the floor grooves. Glue the steel disc
  on last.
- **Load a station:** piece face up in the pocket (shims under thin pieces), O-ring in the lid's
  counterbore, lid on, two M3 screws.

## The electrode carrier, v2 (2026-12-07)

Ben reported on [PR 264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7498039895)
that the printer had trouble with the carrier's legs: too long and thin. v1's legs
(`electrode_carrier_v1()`) were 0.5 × 0.8 mm posts standing 7.5 mm free of everything but the
flange. [`carrier_check.py`](carrier_check.py) compares them with v2 and draws the figure.

![v1 and v2, and a cut through one leg of each with the cap seated](carrier-v2.png)

- **The same interfaces:** the plug, flange, sleeve, reference bore and lead hole, the coil where
  `sim_well.py` has it, and the legs' bottom at 2.2 mm above the metal, 0.2 mm over the v2 lid's ledge.
- **Each leg is a 50° arc** out to r 3.3, 0.7 mm inside the bore (v1: 0.75). It is 0.5 mm thick along
  the coil (1.8 mm), 0.9 mm above it (2.1 mm), and merged into the sleeve over the top 3.2 mm.
- **A 45° seat** over the coil holds its top turn 4.0 mm above the metal, as drawn, and centres it.
  Push the coil up level onto them and draw its lead taut; it isn't tied on any more. The lead pulls
  at +x only, so a coil loose between the legs (0.05 mm a side) could tilt up to about 3° and drop
  about 0.25 mm at −x; it still can't reach the metal. *Corrected 2026-12-09:* tying its tail to the −x
  leg, suggested here before, can't be done: a 0.25 mm wire can't pass inside a leg (0.05 mm) or under
  one (0.2 mm above the lid's ledge). The twist [below](#the-reference-as-it-arrived-and-what-holds-the-coil-2026-12-09)
  does the job instead.
- **The legs are centred on 60°, 180° and 300°,** so the lead at +x runs up the middle of a 70° gap.
- **Stiffness:** one leg as a cantilever from the flange, 0.1 N at its tip, PETG at 2 GPa: 0.84 mm (v1)
  against 0.012 mm (v2) toward the axis, 0.33 against 0.0014 mm sideways.
- **Fits:** no overlap with the cap, the bent-reference cap, the v2 lid, the coil or the reference. No new
  overhang in the print. The coil has 0.05 mm of clearance along the legs.
- **The liquid:** with the cap seated on 150 µL, the top of the liquid rises from 4.94 to 5.18 mm above the
  metal, and the PETG under it from 3.3 to 14.6 mm³. The simulations never drew the legs, and v2's extra
  plastic is outside and above the coil, out of the path from the coil to the throat.
- **Print it** from [`../../bom/h2d/carrier-v2/`](../../bom/h2d/carrier-v2/): four on the H2D's left nozzle, no
  supports, 25 min with the 0.4 mm nozzle or 37 min with the 0.2 mm.

## The cap for B19's replacement (2026-12-14)

B19's replacement came on 2026-12-14, bent like the first one. Ben measured its legs, each from its
end to the other leg's outer edge: **a 16 mm tip leg and a 6.7 mm wire leg**
([PR 264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264)). The cap of 2026-11-11
wanted 17.0 ± 0.5 mm and 6 mm (7 at most). The wire leg fits its slot, but the tip leg is 1 mm short,
so in that cap the tip would sit 4.0 mm above the metal, only 1.2 mm under the liquid.
[`ref_b19_cap.py`](ref_b19_cap.py) redraws **[`electrode_cap_bent90.step`](electrode_cap_bent90.step)
/ `.stl`** for the electrode as measured, and draws the electrode seated in it
(`ag_agcl_ref_bent90`, with a 0.5 mm wire). It writes [`ref_b19_cap.json`](ref_b19_cap.json) and the
figure below. The print files are in [`../../bom/h2d/bent-cap/`](../../bom/h2d/bent-cap/).

![The cap for B19's replacement: seated, the slot with four bend radii, and the slot from above](ref-b19-cap.png)

- **The seat is 1.0 mm lower,** at C z 11.0, 3.87 mm under the recess floor. The 16 mm tip leg then
  puts the tip **3.0 mm above the metal, 2.2 mm under the liquid** (150 µL, v2 carrier). A tip leg
  of 15.5 or 16.5 mm puts it at 3.5 or 2.5 mm.
- **The slot is 0.7 mm longer.** It runs from x −6.7 to 1.1, so it takes a wire leg up to 7.7 mm.
  The silver wire runs 4.5 mm along the deepened −x groove to the mouth of the −x pin's hole.
- **Two changes let the seat, not the bend, set the tip's height:**
  - **Under the bend,** the slot goes 1.5 mm deeper (to C z 9.5), from x −2.6 to the reference
    bore. In the model, the leg seats with no overlap for any bend from a sharp inside corner
    (1.05 mm on the centreline) to 2.5 mm (3.5 mm outside). The vendor's photo shows about 1.2.
  - **Past the seat** (x −4.0 to the slot's end), the floor drops 0.5 mm, so a leg bent short of
    90° rests on its root, not its end. Its end stays clear up to 16° short, and each degree short
    raises the tip about 0.05 mm. A leg bent past 90° has 31° before its end meets the disc.
- **Checks** ([`ref_b19_cap.json`](ref_b19_cap.json)): no overlap between the electrode or wire and
  the cap, carrier, coil, disc or lid, at all four bend radii (0.000 mm³ each).
  - Walls: 1.23 mm to the coil's lead hole and 3.5 mm to the −x pin's hole. The bend relief is
    2.2 mm above the carrier's socket.
  - The leg's top is 2.0 mm under the disc. The slot and groove take 4.4 % of the disc's glue area.
  - The cap is one solid, 72 mm³ less than `electrode_cap` (8.4 g of PETG, solid).
- **It prints skirt down, as `electrode_cap` does.** Every new cut opens upward into the slot, so
  nothing in it needs support. In the sliced G-code, nothing is printed in the slot. The seat's top
  layer is at z 11.0 with the 0.2 mm nozzle, and at 10.88 with the 0.4 mm one (0.12 mm layers),
  which puts the tip 0.12 mm lower.
- **Fitting it** is in the [build guide, §2 step 5](../../build-guide.md#the-electrode-cap-p01-and-p02):
  press the leg onto its seat, check that the tip stands 3.0 mm below the skirt (2.5–3.5), and fill
  the slot round the leg with RTV silicone, no higher than the recess floor.
- `ref_bent90.py` keeps the 2026-11-11 cap in memory, for its own record and for `ref_received.py`,
  and no longer writes the STEP and STL.

## The reference as it arrived, and what holds the coil (2026-12-09)

B19 arrived on 2026-12-09, labelled *LF-2-22-BENT, 2 mm OD, 22 mm Barrel*. Ben
[measured](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7567320663) its legs,
each from its end to the outer edge of the other leg: **the wire leg is 16 mm and the tip leg 9 mm.**
We asked for a 17.0 ± 0.5 mm tip leg and a 6 mm wire leg ([below](#a-bent-reference-the-vendors-lf-2-bent90-checked-2026-11-11)),
so the legs are about the other way round. [`ref_received.py`](ref_received.py) puts it in the cap with
`ref_bent90.py`'s own geometry and writes [`ref_received.json`](ref_received.json) and the figure.

![B19 as it arrived, in the bent cap (A) and with its tip at 3.0 mm (B); the coil on the v2 carrier (C)](ref-received.png)

**It fits no cap.**
- **In the bent cap (A),** its leg sits on the slot's floor, which puts the tip **11 mm above the metal,
  5.8 mm above the liquid's top** (5.18 mm with the cap seated on 150 µL). The 16 mm leg also runs
  past the 7 mm slot, through the cap and 1.0 mm past the flange, 2–4 mm under the magnet face, in the
  capper's IR band.
- **With its tip 3.0 mm above the metal (B),** the leg lies at C z 4.0–6.0, right on the lid's boss top. It
  runs through the carrier's plug (6.7 mm³ of overlap) and the cap (27 mm³), through the −x spring pin
  along −x, and ends 15 mm from the axis, **2.5 mm outside the cap's Ø25 body.** Turned to −y it misses
  the pin, but not the rest.
- **The highest the tip can be with the leg clear of the carrier's plug** (C z 7.3) is 6.3 mm above the
  metal, still 1.1 mm above the liquid, with no plastic at all between the leg and the plug.
- **The bent cap takes a tip leg of 16.5–17.5 mm** for a tip 2.5–3.5 mm above the metal, as asked for.

**A cap could be drawn around it, but not a good one.** It would need a slot through the carrier's plug,
a tunnel through the cap just above the boss, which opens the well's headspace past the skirt's
labyrinth and would have to be sealed with silicone, a lobe on the cap over the 2.5 mm that sticks out,
and the silver wire led back in to the −x pin. That's a new cap and carrier for one electrode. So the
first step is to ask the vendor for one made to the drawing, or the straight 15.5 mm barrel, which the
printed caps already take ([`../../build-log.md`](../../build-log.md), 2026-12-09).

**What holds the Pt coil on the v2 carrier (C).** Ben asked the same day: the coil is wound and sits
inside the legs, so what keeps it there?
- **Up:** the three 45° seats, on the top turn.
- **Sideways:** the legs, 0.05 mm a side.
- **Down: only the lead.** It is pulled taut through the carrier's and the cap's 0.6 mm holes and
  soldered at the recess floor, so the coil hangs from it, pressed up onto the seats. Nothing is under
  the coil.
- **That is enough in use.** The five turns weigh 0.087 g (0.85 mN), and the liquid pulls a few mN as
  the coil leaves a well. As a spring (G 61 GPa, mean Ø5.25, five turns), a coil hanging from its lead
  alone gives 0.024 mm per mN.
- **The risks are a slack lead and a knock.** The coil is a loose slide between the legs and only
  2.3 mm above the metal, so if the lead is soldered slack the coil slides down to it. Annealed Pt is
  soft, so a knock can stretch it.
- **No room to tie it to a leg:** a 0.25 mm tail can't pass inside a leg (0.05 mm) or under one (0.2 mm
  to the v2 lid's ledge). v1's coil was tied on; v2's can't be.
- **So, with the v2 carrier as printed:** wind exactly five turns, bring the bottom end up the outside of
  the coil beside the lead, and twist it two or three times round the lead just above the top turn. The
  coil can't stretch then. The lead and the twist share the 70° gap at +x, 1.3 mm clear each side. Bend
  the lead flat into the +x groove as soon as it is through the cap, so it holds before it is soldered,
  and check the bottom turn is level with the legs' ends (0.075 mm above them)
  ([`../../build-guide.md`](../../build-guide.md) §2, step 4).

## A bent reference (the vendor's LF-2-Bent90), checked 2026-11-11

The vendor sent a photo of their LF-2-Bent90: the 2 mm leak-free reference bent 90°, with the
usual strain relief and gold pin ([PR 180](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180)).
Read off the ruler in the photo, its tip leg is **about 17 mm** (16.9–17.2) to the outside of the
other leg. The other leg is about 34 mm, then about 15.5 × 5.7 mm of strain relief and 7 mm of
1 mm pin. [`ref_bent90.py`](ref_bent90.py) draws it in the cap, with the leg pointing to −x, the
reference pin's side. It writes [`ref_bent90.json`](ref_bent90.json) and the figure below.

![The photographed electrode and a custom one in the seated cap](ref-bent90.png)

- **As photographed, it doesn't fit.** The tip leg is fine, but the other leg has to leave
  through the cap's side. Its pin ends 55.5 mm from the axis, 41.5 mm past the flange, 0.2–6 mm
  under the magnet face. The pin then needs a cable that the head drags between wells, cups and
  the park cup, or a jumper back into the cap.
- **A custom one fits, and is easier to fit than the straight 15.5 mm barrel.** Keep the
  photographed tip leg: **17.0 ± 0.5 mm** from the tip to the top of the other leg. Cut the other
  leg to **6 mm** from the outside of the tip leg, with no strain relief or pin, and a bare silver
  wire out of its end.
  - The leg lies in a **2.2 mm slot under the steel disc**, which replaces the 0.6 mm reference
    groove: [`electrode_cap_bent90.step`](electrode_cap_bent90.step) / `.stl`. The slot's floor
    is 2.87 mm below the recess floor.
  - **The leg seats on the slot's floor, and that sets the tip at 3.0 mm above the metal.** A
    tip leg at the ± 0.5 mm limits puts the tip at 3.5 or 2.5 mm. Anything up to 17.87 mm fits
    under the disc with the tip at 3.0.
  - The leg's top is 0.87 mm under the recess floor, 1.0 mm under the disc.
  - The silver wire runs straight 5.2 mm along the deepened groove to the mouth of the −x
    pin's hole. Nothing has to bend at the barrel's seal, which the straight barrel needs.
  - [`ag_agcl_ref_bent90.step`](ag_agcl_ref_bent90.step) is the electrode as drawn, seated, with
    0.5 mm wire (the real diameter is still to ask).
  - **Checks:** no overlap between the electrode or wire and the cap, carrier, coil, disc or lid
    (0.000 mm³ each). The slot leaves 1.23 mm of wall to the coil's lead hole and 4.2 mm to the
    −x pin's hole. The electrode clears the coil by 1.5 mm. The slot takes 3.1 % of the disc's
    glue area.
- *Superseded 2026-12-14:* no electrode was made to these legs. `electrode_cap_bent90` is now drawn
  for B19's replacement ([above](#the-cap-for-b19s-replacement-2026-12-14)), so the numbers in this
  section are for a 17 mm tip leg and a 6 mm wire leg.

## A stock reference with the disc on a side platform (concept, 2026-11-19)

Ben asked ([PR 264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7023569457)) whether the cap could take a standard-length reference if the steel
disc moved to a platform beside the cap, so the electrode could stand out of the top.
[`ref_stock_concept.py`](ref_stock_concept.py) draws that cap around the vendor's stock LF-2 and
puts it under the PAW-V2 mount from the mount's STEP file. It writes
[`ref_stock_concept.json`](ref_stock_concept.json) and the figure below. It's a concept for the
decision, not a part to print.

![The concept cap carried by the capper, and cut through both axes with the magnet on its disc](ref-stock-concept.png)

- **It clears the capper.** The cap's axis is 24 mm from the magnet's.
  - The electrode stands beside the mount, 6.6 mm from it at the strain relief and 8.5 mm at the
    barrel.
  - The platform is a vial cap's top: Ø28 mm, with the same disc recess and the disc's top at the
    same height as now. So every carried height stays the same, and the IR beam sees the
    platform as it sees a vial cap.
  - Where the cap body passes under the mount's open end, it is cut down to 1.5 mm below it.
  - No part overlaps another (`interference_mm3`, all 0).
- **What it costs in the design:**
  - **Height.** The stock LF-2 is 63 mm long. With its tip 3.0 mm above the metal, it stands
    44 mm above the magnet face. Its pin ends 1.5 mm above the top of the mount, or 4.5 mm with a
    socket on it. Nothing on the head may sit over the cap within about 50 mm of the magnet face.
    That needs checking on the real head, because the STEP file has only the mount.
  - **Footprint.** The cap grows from Ø28 to 28 × 52 mm. The reference has to stand on a side of
    the mount with nothing on it, which the animation puts at the front. The platform then points
    back. At the stations it reaches deck y 278, 18 mm past the tray's back edge, 8.4 mm above the
    lid. The cup block and the deck's back edge need checking, and every cap position needs
    teaching again with the 24 mm offset.
  - **An off-axis lift.** The 2.44 N the magnet lifts acts 24 mm from the magnet's axis, a 59 N·mm
    moment that tries to peel the disc off. Measure the pick-off on the bench before anything else.
  - **A jumper.** The gold pin needs a 1 mm socket and a lead back down to the cap's −x spring pin.
    The custom electrode's silver wire solders straight to the pin.
  - **Mass.** About 12.9 g of PETG instead of 8.5 g.
  - **One gain.** The platform fixes the cap's orientation on the magnet, so the cap can't be set
    down at 180° with RE and CE swapped.
- **It saves no money.** The vendor quoted $235 plus $15 shipping for the custom electrode, with no
  charge for the custom length (Ben, 2026-11-19). A stock LF-2 costs the same, and Warner sells the
  same 2 × 65 mm electrode for $261. The cheaper stock 2 mm references are WPI's Dri-Refs ($158, or
  $219 for the leak-free SDR2). WPI's manuals say they are "not intended for long-term measurements
  beyond a few minutes", are meant for 100–200 mM KCl, and can be ruined by 15 min in air
  ([Dri-Ref](https://cdn.shopify.com/s/files/1/0662/7993/1994/files/DriRef_IM.pdf),
  [SDR2](https://cdn.shopify.com/s/files/1/0662/7993/1994/files/SDR2_IM.pdf)). A spot keeps the
  reference in seawater for about an hour.
- **So keep `electrode_cap` and order the custom 15.5 mm one.** Build this concept only if the
  custom electrode can't be had, or to use a stock LF-2 as a spare.

## Still needs a bench test

1. The pull needed to lift the clearance cap off a lid against its pins and hold-down magnets, and the
   electromagnet's pull on the real disc, measured at shimmed gaps of 0–0.4 mm with a force gauge. These two
   numbers replace the derated estimates above.
2. The clearance cap's water loss: weigh a filled, capped well over 2 h.
3. The real spring force of the chosen pogo pins at a 0.93 mm stroke, and their contact
   resistance on the foil pads.
4. The wetted area: a dye or an attack ring under the squeezed AS568-006 on a polished coupon.
5. Leak check of the face seal on each alloy's finish, with the printed counterbore.
6. Whether the IR beam sees the electrode cap, and the decap height that touches the disc.

Sources: Lindley's load formula and Gent's E–Shore relation are standard O-ring and rubber
references; the electromagnet's specification is from Adafruit's product 3873 page (P25/20,
5 kg minimum, 0.3 A at 5 V, 12 mm centre pole); the gap curve shape is from Eclipse Magnetics'
electromagnet datasheet, M52172 (25 × 20 mm, 15 kg at zero gap on a 3 mm armature); the
hold-down magnet's pull is supermagnete's S-04-02-N page (4.12 N); the vial cap's top and the
mount's geometry are measured from the STEP files in
[`modules/electromagnetic-capper/cad/`](../../../modules/electromagnetic-capper/cad/).
