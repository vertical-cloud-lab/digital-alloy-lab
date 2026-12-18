# Ten defense and land reference parts to print first on FT-1

Issue 575. These are the ten reconstructions in [`catalog.md`](catalog.md) that we'd print first on FT-1
([`desktop-lpbf/fast-track/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track)).
Each one is a real part:
- provisioned or approved for use (#1, #2, #9);
- run on or installed in a vehicle or its equipment (#3, #6, #7);
- in use in a test facility (#4, #5);
- moving to production (#10);
- printed in the field during an exercise (#8).

All ten are grade B or C: their shapes come from photos, figures or stated dimensions. Every piece fits an FT-1
bed: at full size, or as a whole part at the scale given.

**This field's parts are mostly chunky.** Most documented metal AM parts in land defense are field and depot spares:
- cold spray (SPEE3D's trailer and container printers);
- wire-arc and wire-laser DED;
- binder jetting;
- a few LPBF parts.

They are tools, handles, covers, mounts and brackets, so few pieces come near FT-1's resolution limits. No piece below
has a wall under 0.4 mm or a channel under 0.8 mm. The closest are the cable guard's tube wall at 0.17x (about
0.5 mm) and the flameholder plate's (#5) features: 0.8 mm fuel injectors, 1.0 mm pressure taps and hollow cooling
volumes behind 1.27 mm skins. What these pieces test instead:
- whole small steel parts at full size: flatness, hole size and position;
- thick sections, for distortion;
- inclined thin blades;
- internal hollow volumes that must be cleared of powder (#5);
- the steels the real parts were made in.

**Materials.** FT-1's first powder is AlSi10Mg and its second is 316L.
- **Stainless:** #1 and #3 are stainless, so FT-1's 316L is the matching alloy family. #7 was printed by LPBF in
  maraging or stainless steel (the source names both for its batch of five parts).
- **17-4PH:** #2 (binder-jetted). #9's alloy is not published; its gray as-printed flange and machined spigot read
  as steel, and 17-4PH is assumed for its mass.
- **Nickel:** #5 was printed by LPBF in Inconel 718. In 316L the piece tests the geometry; an IN718 or IN625 powder
  from the lab's nickel work would match the real part, process and alloy.
- **Aluminum:** #8 was cold sprayed in aluminum; for it, AlSi10Mg tests the geometry, not the cold-sprayed metal's
  properties.
- **Geometry only:** #4 is a refractory metal, #6 cold-sprayed aluminum bronze and #10 Ti-6Al-4V.

**Beds** (from `_lib/refpart.py`, with a 2 mm margin at each edge):
- The T3 plate is 112 x 51 mm with 11 mm builds.
- The D40 plate is 39.8 mm across with 15 mm builds.

The FT-1 thresholds are our estimates from the 76 um spot and common LPBF practice, not FT-1 measurements. A wall
under 0.4 mm or a channel under 0.8 mm is near the limit.

**Files.** [`make_print_sections.py`](make_print_sections.py) cuts the pieces from the models. Each part's `print/`
folder in git holds:
- a preview `.png`;
- a `.json` record of the cut, the size and the FT-1 fit.

The pieces' STEP and STL files are in the release zip with every model (see the field [README](README.md)), at the
same paths: `<slug>/print/<piece>.step` and `.stl`. The cut faces are flat.

| # | Part | Grade | Status | Piece (full size unless noted) | Bed | What it tests |
|---|---|---|---|---|---|---|
| 1 | [M249 sight adjustment tool (Rock Island Arsenal JMTC)](ria-jmtc-m249-sight-adjustment-tool/RECONSTRUCTION.md) | C | qualified and provisioned for unit ordering (July 2020), the Army's first AM part to get there | [whole part, 37 x 8 x 44 mm](ria-jmtc-m249-sight-adjustment-tool/print/whole-part.png) | T3 | a whole provisioned stainless part at full size, lying flat: the T-handle's 1.8 mm slots and the 1.6 mm tip slot |
| 2 | [MTVR/LVSR steering wheel removal device (Marine Corps)](usmc-mtvr-lvsr-steering-wheel-removal-tool-metal-am/RECONSTRUCTION.md) | C | approved as a "green bin" item for use and production across the Marine Corps (June 2021); made 36 per batch | [center strip, 86 x 47 x 11 mm](usmc-mtvr-lvsr-steering-wheel-removal-tool-metal-am/print/center-strip-88x47x11.png) | T3 | the puller plate's hub, center hole and both bolt-boss bores; the real part is binder-jetted 17-4PH, so an LPBF 316L copy compares two processes on one geometry |
| 3 | [M1A1 Abrams air-cleaner impeller (Marine Corps)](usmc-m1a1-abv-air-cleaner-impeller/RECONSTRUCTION.md) | C | about 100 h on M1A1 tanks (Dec 2018 to Jan 2019); qualification data package in progress (2019) | [blade slice, 106 x 47 x 11 mm](usmc-m1a1-abv-air-cleaner-impeller/print/blade-slice-108x47x11.png) | T3 | twisted thin blades leaning out from the hub, cut across at mid-height; stainless, like the real impeller |
| 4 | [AEDC Tunnel 9 petal orifice liner](aedc-tunnel9-refractory-petal-orifice-liner/RECONSTRUCTION.md) | B | in use in Tunnel 9's high-Mach runs (2021 to 2022) | [petal-flare wall, 20 x 47 x 11 mm](aedc-tunnel9-refractory-petal-orifice-liner/print/petal-flare-wall-29x47x11.png) | T3 | a dimensioned (grade B) part: the liner wall and its sloped four-lobed flare (geometry only; FT-1 does not print refractory metals) |
| 5 | [UVa scramjet cavity flameholder insert (University of Virginia)](uva-scramjet-am-inconel718-cavity-flameholder-insert/RECONSTRUCTION.md) | B | held an ethylene flame at Mach 5 enthalpy for repeated cycles of up to an hour (2018), then used for laser diagnostics through 2020 | [cavity plate, 60 x 38 x 10 mm](uva-scramjet-am-inconel718-cavity-flameholder-insert/print/cavity-plate-60x38x10.png) | T3 | the dimensioned flow surface at full size (step, 3 x 18 mm cavity, 22.5 degree ramp), four 0.8 mm injectors, and three hollow cooling volumes behind 1.27 mm skins that must be cleared of powder; the real part is LPBF Inconel 718 |
| 6 | [Bulk fuel module hinge (Australian Army, 1CSSB)](au-army-bulk-fuel-module-hinge-spee3d-mount-bundey-2020/RECONSTRUCTION.md) | C | designed, printed and fitted to the bulk fuel support module in the field at Mount Bundey (2020); the part was not in the supply system | [top flange, 45 x 45 x 11 mm](au-army-bulk-fuel-module-hinge-spee3d-mount-bundey-2020/print/top-flange-47x47x11.png), and a [base strip, 70 x 47 x 11 mm](au-army-bulk-fuel-module-hinge-spee3d-mount-bundey-2020/print/base-strip-70x47x11.png) | T3 | the pump flange face down at full size, with its four corner holes, the seal recess, the blind bore and the root of the tongue; the strip holds the base plate's bolt holes and the feet of both lugs (geometry only: the real hinge is cold-sprayed aluminum bronze) |
| 7 | [MT-LB fastener (Finnish Defence Forces)](fdf-mt-lb-fastener-lpbf/RECONSTRUCTION.md) | C | printed by LPBF in a batch of 20, examined and installed on an MT-LB (2018 study, reported 2022) | [back wall, 42 x 11 x 40 mm](fdf-mt-lb-fastener-lpbf/print/back-wall-42x11x40.png) | T3 | an LPBF field spare at full size, lying on its back: the upright wall with its two small holes and rounded corners, and the root of the rib |
| 8 | [M109 specialist bolt tool (Project Convergence 2022)](spee3d-pc22-m109-specialist-bolt-tool/RECONSTRUCTION.md) | C | designed, printed and heat treated in the field at Project Convergence 2022 | [socket ring segment, 31 x 47 x 11 mm](spee3d-pc22-m109-specialist-bolt-tool/print/ring-segment-55x47x11.png) | T3 | a thick aluminum section with two hex flats: distortion and flatness |
| 9 | [BDR&F four-lug bearing cover (Rock Island Arsenal JMTC)](ria-jmtc-bdrf-four-lug-bearing-cover/RECONSTRUCTION.md) | C | a Battle Damage Repair and Fabrication part for temporary use, made at RIA-JMTC (photographed 2024) | [lug strip, 47 x 57 x 11 mm](ria-jmtc-bdrf-four-lug-bearing-cover/print/lug-strip-47x57x11.png) | T3 | a full-size radial strip: the bore's edge, the flange with the foot of the machined spigot, and a lug with its bolt hole |
| 10 | [Titanium cable guard (GDLS with GE Additive)](gdls-titanium-cable-guard-ebm/RECONSTRUCTION.md) | C | transitioned to production for a US ground combat vehicle (2019) | [whole part at 0.17x, 29 x 14 x 16 mm](gdls-titanium-cable-guard-ebm/print/whole-part-0.17x.png) | D40 | a bent thin-walled tube (about 0.5 mm wall at this scale) on a flanged base, built with no internal supports |

Also cut and ready:
- the [Land Rover alternator mount's foot slice, 108 x 45 x 11 mm](land-rover-alternator-mount-xspee3d-9-reme-steadfast-defender-2024/print/foot-slice-108x45x11.png)
  (grade C), printed by the British Army's REME during Steadfast Defender 2024 and fitted in a Land Rover's engine
  bay. It was #10 until the UVa flameholder insert came in: it is cold-sprayed aluminum, which the M109 tool (#8)
  already covers;
- the [Eaton vane-pump port plate's pressure-face strip, 47 x 105 x 11 mm](eaton-gvsc-amocc-lpbf-alsi10mg-vane-pump-port-pressure-plate-859339/print/pressure-face-strip-47x105x11.png)
  (grade D). The real plate is LPBF AlSi10Mg, FT-1's own alloy and process, and passed 141,246 low-cycle fatigue
  cycles under a GVSC-sponsored project. It would be on the list if its shape were better documented;
- the [BDR&F eye link rod's lettered shank, 108 x 14 x 11 mm](ria-jmtc-bdrf-tacom-12505999-004-am-eye-link-rod/print/shank-108x14x11.png)
  (grade C), the bearing cover's sibling from the same program;
- the [M113 road-wheel bearing cover's flange corner](m113-wheel-bearing-cover-spee3d-australian-army-2021/print/flange-corner-46x46x11.png)
  (grade C), cold sprayed, certified in the field and installed on an M113 in Exercise Koolendong 2021. It was #6
  until the Finnish fastener, which was printed by LPBF, replaced it;
- the [MRAP Battle Lock Handle at 0.58x](tnarng-mrap-battle-lock-handle-cold-spray/print/whole-part-0.58x.png)
  (grade D), a long thin stainless bar that shows warping over 107 mm. It was #8 until the grade C bearing cover
  replaced it;
- the [AAV yoke shifter at 0.27x](usmc-aav-steel-yoke-shifter-dmls/print/whole-part-0.27x.png) (grade D). It was the
  Marine Corps' first printed steel part, installed and driven on an AAV in 2017.
- the [M113A3 fuel shut-off arm, whole at 0.68x](ria-jmtc-m113a3-fuel-shutoff-arm-lpbf/print/whole-part-0.68x.png)
  (grade D), printed by LPBF at Rock Island in a 2025 training trial to replace a cast aluminum arm (the printed
  alloy is not stated). It was #5 until the hinge replaced it: no photo of it is public, so its shape is a generic
  lever;
- the ASLAV gunner's ratchet's [jaw end, 78 x 46 x 10 mm](aslav-m242-gunners-ratchet-spee3d-1cssb-2020/print/jaw-end-78x47x10.png)
  and [ratchet head, 51 x 46 x 10 mm](aslav-m242-gunners-ratchet-spee3d-1cssb-2020/print/ratchet-head-51x46x10.png)
  (grade C). The 1st Combat Service Support Battalion cold sprayed this M242 maintenance tool in 2020;
- WIWeB's diesel generator valve cover's [gasket corner, 47 x 47 x 11 mm](bundeswehr-wiweb-diesel-generator-valve-cover-slm-alsi10mg/print/gasket-corner-47x47x11.png)
  (grade D). It was printed by LPBF in AlSi10Mg, FT-1's own process and alloy, from a scan of a worn cast
  original. Its size is an estimate;
- RBSL's three Metal Paste Deposition parts in 17-4PH (grade D, sizes estimated from photos):
  - the Challenger 3 counterbored block's [center, 47 x 47 x 11 mm](rbsl-challenger-3-counterbored-block-metal-paste-17-4ph/print/center-47x47x11.png);
  - the Challenger 3 bossed plate, [whole at 0.7x](rbsl-challenger-3-bossed-plate-metal-paste-17-4ph/print/whole-part-0.7x.png)
    and a [full-size boss corner](rbsl-challenger-3-bossed-plate-metal-paste-17-4ph/print/boss-corner-25x25x14.png) on D40;
  - the prototype Land Rover brake pedal's [pad corner, 46 x 27 x 10 mm](rbsl-land-rover-brake-pedal-metal-paste-17-4ph-four-sections/print/pad-corner-46x27x10.png).

  RBSL's photo captions call the two Challenger 3 parts prototype production parts.
- BAE Systems Hägglunds' WAAM-built obsolete cast spare: a [seal-plate corner with one square boss, 45 x 46 x 11 mm](bae-hagglunds-waam-obsolete-cast-spare-pipe-bracket/print/plate-boss-corner-45x46x11.png)
  (grade D). A 2026 thesis rebuilt the 4 kg steel part in one piece by WAAM and made its bosses square for the
  process. The thesis describes the part only in words, so the layout and sizes are estimates.
- the Zucrow Laboratories hypersonic test-combustor injector's [swirler slice, 47 x 47 x 11 mm](purdue-zucrow-velo3d-hastelloy-x-hypersonic-test-combustor-injector/print/swirler-slice-47x47x11.png)
  (grade D): ten 1.6 mm vanes inclined 35 degrees between a center tube and a thin shroud ring, a test of fine
  inclined features without supports. Purdue printed the real injector in Hastelloy X with Velo3D and tested five
  flow-passage variants in 2022. Its size is estimated from a photo with no scale.
- Nurol Makina's WAAM connection component: an [ear strip, 11 x 47 x 107 mm](nurol-makina-metalworm-waam-armored-vehicle-connection-component/print/ear-strip-11x47x107.png)
  (grade D), with the rounded top and the stepped hole of the part's bored ear. The real 8.5 kg steel part was tested
  and then ran eight months on an armored vehicle without damage. Its size comes from that mass, and its layout from
  a small company graphic.
- the CV90 final-gear hub's [radial slice, 107 x 47 x 11 mm](bae-hagglunds-cv90-final-gear-hub-am/print/radial-slice-108x47x11.png)
  (grade C): the splined sleeve, the annular groove and its floor, and the stepped outer wall left near-net. BAE
  Systems Hägglunds built the 25 kg hub by wire-arc DED and runs it on a Swedish Army CV90 beside a conventional
  one. Its alloy is not published;
- Meltio's tank track wrench, the [head face with its 36 mm cross bore, 47 x 70 x 11 mm](meltio-eda-am-village-tank-track-wrench-17-4ph/print/head-face-47x70x11.png)
  (grade C), printed by wire-laser DED in 17-4PH on demand at the European Defence Agency's AM Village in 2026;
- Rock Island's boiler water-pump valve cover: a [strip of the flange face, 108 x 47 x 10 mm](ria-jmtc-boiler-water-pump-valve-cover/print/face-strip-19204-108x47x10.png)
  (grade C), with the CAGE code '19204' raised 1.5 mm in a recessed as-printed band (the preview looks at that face
  from below). The cover was printed, machined and tested in under a week in 2025; its alloy is not published;
- two Project Convergence 2022 cold spray spares in Al 6061 (grade C): one [tooth of the CVR(T) drive sprocket ring,
  90 x 47 x 11 mm](spee3d-pc22-cvrt-main-drive-sprocket/print/tooth-90x47x11.png), and the [top of a HEMTT
  tie-down shackle's leg and eye, 108 x 47 x 11 mm](spee3d-pc22-hemtt-tie-down-bow-shackle/print/eye-leg-top-108x47x11.png),
  with its 30 mm pin bore.
- the other four Finnish Defence Forces MT-LB spares (grade D, sizes estimated), cut on 2026-12-18. Like the
  fastener (#7), each was printed by LPBF, FT-1's process, in maraging or stainless steel, then examined and installed
  on an MT-LB in a 2018 feasibility study. Each piece is full size:
  - the fuel valve handle's [hub and arms, 108 x 28 x 8 mm](fdf-mt-lb-fuel-valve-handle-lpbf/print/hub-arms-108x28x8.png),
    with its square drive socket;
  - the rear door handle's [hub and arm roots, 70 x 47 x 11 mm](fdf-mt-lb-rear-door-interior-handle-lpbf/print/hub-arm-roots-72x47x11.png),
    with its keyed bore;
  - the air firing hatch retainer's [bent end, 75 x 46 x 11 mm](fdf-mt-lb-air-firing-hatch-retainer-lpbf/print/bent-end-75x46x11.png),
    with its small hole and catch tooth;
  - a [slab of the pulley, 98 x 46 x 11 mm](fdf-mt-lb-pulley-lpbf/print/rim-slice-98x46x11.png), cut just outside the
    bore, with the grooved rim, the dished web and the hub tube's wall in section.

  With the fastener's piece, they make a set of five field spares that FT-1 can print by the process they were
  made by in service, one piece per T3 plate.
- ARL's AF-96 Abrams impeller fan: a [hub slice, 108 x 47 x 11 mm](arl-m1-abrams-af96-turbine-impeller-fan/print/hub-slice-108x47x11.png)
  (grade D, a generic fan), with the keyed 25 mm bore and the roots of the blades cut where they lean at 50 degrees.
  ARL printed the real fan by LPBF in AF-96 steel as a 2019 proof of concept. It is the first geometry for anchor 2's
  AF-96-like powders ([`ANCHORS.md`](ANCHORS.md)).

Four grade B and C models have no piece, because an 11 mm slice of them is a plain plate or block: ARL's Stryker
armor panel (a flat 7.3 mm plate), the Humvee lift baseplate (its floor, rim, ribs and hub are all thicker than
11 mm), and the wire-arc Willys Jeep bumper and Mastiff carrier (their slices are plates with holes).

## Why these ten

1. **M249 sight adjustment tool.** TACOM's five-step process (identify, certify, print, qualify, deliver) made it
   the Army's first additively manufactured part qualified and provisioned for unit ordering (July 2020).
   - Rock Island printed about 50 in stainless steel for armorers at Fort Benning to qualify.
   - It fits FT-1 whole at full size in the matching alloy family.
   - The model is scaled from the Army's close-up photo, taking the sight's hood ring as 23 mm (an estimate).
2. **MTVR/LVSR steering wheel removal device.** Marine Corps Systems Command approved it as a "green bin" item
   under MCO 4700.4, so any unit can make and use it.
   - It replaced a slide hammer that often broke the wheel and had a 25-day lead time.
   - DVIDS photos show the green binder-jet parts, which the model is scaled from.
   - A full-size strip holds every feature that matters (bores, hub, center hole).
3. **M1A1 air-cleaner impeller.** The Marine Corps had a stainless replacement printed for the Abrams'
   dust-scavenging impeller. It ran about 100 hours on M1A1 tanks, and a qualification data package with JHU APL
   and DLA followed.
   - Its twisted blades are the field's best test of thin inclined walls at full size.
4. **AEDC Tunnel 9 liner.** AEDC states the liner's diameter, bore and length, which makes it one of the field's
   three dimensioned (grade B) parts. It sits in a hypersonic test facility, the field's link to the refractory work.
   - FT-1 cannot print the refractory alloy. The piece tests the sloped flare geometry.
5. **UVa scramjet cavity flameholder insert.** The University of Virginia had it printed in Inconel 718 on an EOS
   M290 for the direct-connect scramjet combustor of its Supersonic Combustion Facility, where it holds a 3 x 18 mm
   cavity on a strut in the middle of a Mach 5 enthalpy flow (1200 K, 300 kPa).
   - Two single-piece prints with round 1.0 and 1.14 mm cooling lines failed: powder blocked the lines and the plate
     melted near the ramp. The third design, with hollow volumes behind 1.27 mm skins, held a flame for repeated
     cycles of up to an hour (2018).
   - A 2018 dissertation dimensions the flow surface, so the model is grade B. It was printed by LPBF, FT-1's own
     process, in a nickel alloy that FT-1's first two powders don't match.
   - The full-size cavity plate tests what failed in the real prints: small internal passages and hollow volumes
     that must be cleared of powder, under a flow surface that must hold its shape.
6. **Bulk fuel module hinge.** The Australian Army's 1st Combat Service Support Battalion designed this two-piece
   pump-mounting hinge in the field, printed it in aluminum bronze on a WarpSPEE3D and fitted it to the bulk fuel
   support module at Mount Bundey in 2020, because the part was not in the supply system.
   - SPEE3D's photos give the shape and the stated 700 g sets the size, so the model is grade C.
   - Both pieces are full size: a machined flange face with holes and a recess, and a bolted base with two lug
     roots.
   - It replaced the M113A3 fuel shut-off arm (grade D), whose shape is a generic lever because no photo of the
     printed arm is public. The arm's piece is still cut (below).
7. **MT-LB fastener.** In a 2018 feasibility study, the Finnish Defence Forces printed five MT-LB spares by LPBF,
   examined them and installed them on the vehicle. This angle bracket was printed 20 to a batch in 33 h, with no
   supports. Its stated volume (20.6 cm³) sets the model's size.
   - The back-wall piece holds the wall's two small holes and rounded corners at full size. The real part was
     LPBF, FT-1's own process.
8. **M109 specialist tool.** Designed, printed and heat treated at Project Convergence 2022, for a large hex fastener
   on an M109's road-wheel hub.
   - A full-size ring segment is a thick aluminum section, which tests distortion and flatness rather than
     resolution.
9. **BDR&F bearing cover.** A Battle Damage Repair and Fabrication part from Rock Island's AM Center of
   Excellence: printed, then machined on its spigot and bore. TACOM approves BDR&F parts for temporary use.
   - The lug strip is full size: flange, spigot foot, lug and bolt hole. The model is scaled from the thumb of the
     soldier holding it in DVIDS's photo.
10. **GDLS titanium cable guard.** One EBM part replaced an 18-piece welded steel assembly and weighs 85 % less;
    GDLS said in 2019 that it had moved the guard to production.
    - At 0.17x its tube wall comes down to about 0.5 mm.

## What was left out, and why

The list starts from [`rank_print_candidates.py`](rank_print_candidates.py)'s scores (grade, status, FT-1 fit,
material), then picks so the ten pieces test different things. Four parts that score in the top ten are left out:
- **Babcock's Titan and Trojan periscope clamp:** the sources name it but show it only in gloved hands, so its
  model is a plain stepped block, which would test nothing.
- **ARL's Stryker armor panel repair (grade B):** the AM content is a cold spray deposit on a flat armor plate, so
  it belongs with the depot repairs below.
- **The BDR&F eye link rod:** it ties with its sibling, the bearing cover (#9), and its shank is cut too (above).
- **The M113 road-wheel bearing cover:** it was cold sprayed, probably in copper, which FT-1 does not print. The
  LPBF fastener (#7) took its place, and its flange corner is cut too (above).

Three picks score just below the top ten but stay in for what they test:
- the impeller (#3): thin inclined blades;
- the M109 tool (#8): a thick aluminum section;
- the cable guard (#10): a thin bent tube.

**The newest models,** added on 2026-12-18, were scored the same way. Their pieces are cut and listed above:
- **The bulk fuel module hinge (C)** ties for fourth and takes #6.
- **The UVa scramjet cavity flameholder insert (B)** ties for third with the AEDC liner and takes #5; the Land Rover
  alternator mount drops to the list of pieces also cut.
- **The ASLAV gunner's ratchet (C)** ties with #8 and #10. It is a second cold-sprayed field tool, after the M109
  tool (#8).
- **WIWeB's generator valve cover and RBSL's three Metal Paste Deposition parts** are grade D: their sizes are
  estimates, read from photos with nothing of known size in them.

- **The large cold spray spares:** the CVR(T) sprocket ring, the Warrior towing eye, the HEMTT shackle and the
  Bradley mount. They are 200 to 500 mm across, so a whole part on FT-1 is about 0.1x and tests nothing.
  Full-size pieces of them are mostly thick aluminum, which #8 already covers; the sprocket's tooth and the
  shackle's eye are cut anyway (above).
- **The depot repairs:** the Anniston final drive saddle, the Letterkenny actuator, the HIMARS roof and the ASCOD rear
  door axis. There, the AM content is a deposit on an existing part. They are better used as repair-substrate
  coupons for cold spray or DED trials than as FT-1 prints; each part's `section_suggestion` gives one.
- **Other hypersonic hardware:** the Purdue scramjet is drawn as an envelope only, the Zucrow injector is grade D
  (its piece is cut, above), and the remaining hypersonic rows are catalog-only under the weapons rule.
- **Weapon and munition components:** the catalog lists them from public sources but has no model of them (the
  weapons rule).
