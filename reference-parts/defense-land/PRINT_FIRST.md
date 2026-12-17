# Ten defense and land reference parts to print first on FT-1

Issue 575. These are the ten reconstructions in [`catalog.md`](catalog.md) that we'd print first on FT-1
([`desktop-lpbf/fast-track/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track)).
Each one is a real part:
- provisioned or approved for use (#1, #2);
- run on a vehicle (#3, #6, #8, #10);
- in use in a test facility (#4);
- printed in a depot trial or moving to production (#5, #9);
- printed in the field during an exercise (#7).

Eight are grade B or C. The two grade D parts (#5 and #8) are here for what they test: #5 is the one LPBF aluminum
part in the field, and #8 is a stainless field spare. Every piece fits an FT-1 bed: at full size, or as a whole part
at the scale given.

**This field's parts are mostly chunky.** Most documented metal AM parts in land defense are field and depot spares:
- cold spray (SPEE3D's trailer and container printers);
- wire-arc and wire-laser DED;
- binder jetting;
- a few LPBF parts.

They are tools, handles, covers, mounts and brackets, so few pieces come near FT-1's resolution limits. No piece below
has a wall under 0.4 mm or a channel under 0.8 mm, except the cable guard's tube wall at 0.17x (about 0.5 mm). What
these pieces test instead:
- whole small steel parts at full size: flatness, hole size and position;
- thick sections, for distortion;
- inclined thin blades;
- the steels the real parts were made in.

**Materials.** FT-1's first powder is AlSi10Mg and its second is 316L.
- **Stainless:** #1, #3 and #8 are stainless, so FT-1's 316L is the matching alloy family.
- **17-4PH:** #2 (binder-jetted).
- **Aluminum:** #5 was printed by LPBF in an aluminum alloy (AlSi10Mg assumed). #7 and #10 were cold sprayed in
  aluminum; for these, AlSi10Mg tests the geometry, not the cold-sprayed metal's properties.
- **Geometry only:** #4 is a refractory metal, #6 copper (as cataloged) and #9 Ti-6Al-4V.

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
| 4 | [AEDC Tunnel 9 petal orifice liner](aedc-tunnel9-refractory-petal-orifice-liner/RECONSTRUCTION.md) | B | in use in Tunnel 9's high-Mach runs (2021 to 2022) | [petal-flare wall, 20 x 47 x 11 mm](aedc-tunnel9-refractory-petal-orifice-liner/print/petal-flare-wall-29x47x11.png) | T3 | the field's only grade B part: the liner wall and its sloped four-lobed flare (geometry only; FT-1 does not print refractory metals) |
| 5 | [M113A3 fuel shut-off arm (Rock Island Arsenal JMTC)](ria-jmtc-m113a3-fuel-shutoff-arm-lpbf/RECONSTRUCTION.md) | D | printed by LPBF in a July 2025 trial at Rock Island, from a scan of the cast original | [whole part at 0.68x, 71 x 35 x 11 mm](ria-jmtc-m113a3-fuel-shutoff-arm-lpbf/print/whole-part-0.68x.png) | T3 | a whole LPBF vehicle part in FT-1's own first powder (the real alloy is assumed): split clamp boss, arm and two lugs with cross holes |
| 6 | [M113 road-wheel bearing cover (Australian Army)](m113-wheel-bearing-cover-spee3d-australian-army-2021/RECONSTRUCTION.md) | C | printed, certified in the field and installed on an M113 (Exercise Koolendong, 2021) | [flange corner, 46 x 46 x 11 mm](m113-wheel-bearing-cover-spee3d-australian-army-2021/print/flange-corner-46x46x11.png) | T3 | the bolted flange, a corner bolt hole and the foot of the raised boss |
| 7 | [M109 specialist bolt tool (Project Convergence 2022)](spee3d-pc22-m109-specialist-bolt-tool/RECONSTRUCTION.md) | C | designed, printed and heat treated in the field at Project Convergence 2022 | [socket ring segment, 31 x 47 x 11 mm](spee3d-pc22-m109-specialist-bolt-tool/print/ring-segment-55x47x11.png) | T3 | a thick aluminum section with two hex flats: distortion and flatness |
| 8 | [MRAP (M-ATV) Battle Lock Handle (Tennessee Army National Guard)](tnarng-mrap-battle-lock-handle-cold-spray/RECONSTRUCTION.md) | D | printed and installed on a deadlined MRAP (Feb 2026) | [whole part at 0.58x, 107 x 22 x 8 mm](tnarng-mrap-battle-lock-handle-cold-spray/print/whole-part-0.58x.png) | T3 | a long, thin stainless bar across the whole plate: warping over 107 mm, the joggle and the rounded-square drive hole |
| 9 | [Titanium cable guard (GDLS with GE Additive)](gdls-titanium-cable-guard-ebm/RECONSTRUCTION.md) | C | moving from prototype to production for a US ground combat vehicle (2019) | [whole part at 0.17x, 29 x 14 x 16 mm](gdls-titanium-cable-guard-ebm/print/whole-part-0.17x.png) | D40 | a bent thin-walled tube (about 0.5 mm wall at this scale) on a flanged base, built with no internal supports |
| 10 | [Land Rover alternator mount (British Army REME)](land-rover-alternator-mount-xspee3d-9-reme-steadfast-defender-2024/RECONSTRUCTION.md) | C | printed during Steadfast Defender 2024 and fitted in a Land Rover's engine bay | [foot slice, 108 x 45 x 11 mm](land-rover-alternator-mount-xspee3d-9-reme-steadfast-defender-2024/print/foot-slice-108x45x11.png) | T3 | the mount's foot and bolt holes, using the whole length of the T3 plate |

Also cut and ready: the [AAV yoke shifter at 0.27x](usmc-aav-steel-yoke-shifter-dmls/print/whole-part-0.27x.png)
(grade D). It was the Marine Corps' first printed steel part, installed and driven on an AAV in 2017.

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
4. **AEDC Tunnel 9 liner.** AEDC states the liner's diameter, bore and length, which makes it the one dimensioned
   (grade B) part in the field. It sits in a hypersonic test facility, the field's link to the refractory work.
   - FT-1 cannot print the refractory alloy. The piece tests the sloped flare geometry.
5. **M113A3 fuel shut-off arm.** Rock Island reverse engineered it from a cast-aluminum original and printed it by
   LPBF in a 2025 training trial: the closest match in the field to FT-1's own process and first powder.
   - The shape is a typical clamp lever (grade D). The real alloy is not published.
6. **M113 bearing cover.** The Australian Army cold sprayed it, certified it in the field and installed it on an
   M113 during Exercise Koolendong 2021.
   - The corner piece checks the flange, the boss wall and a bolt hole at full size.
7. **M109 specialist tool.** Designed, printed and heat treated at Project Convergence 2022, for a large hex fastener
   on an M109's road-wheel hub.
   - A full-size ring segment is a thick aluminum section, which tests distortion and flatness rather than
     resolution.
8. **MRAP Battle Lock Handle.** A Tennessee Army National Guard team printed it in stainless steel in the field and
   fitted it to a deadlined MRAP.
   - Whole at 0.58x it spans the T3 plate, which shows how a long thin bar warps.
9. **GDLS titanium cable guard.** One EBM part replaced an 18-piece steel assembly; GDLS said it was moving to
   production in 2019.
   - At 0.17x its tube wall comes down to about 0.5 mm.
10. **Land Rover alternator mount.** The British Army's REME printed it in the field during NATO's Steadfast
    Defender 2024 and fitted it to a vehicle.
    - The foot slice is a full-size bolted foot the length of the T3 plate.

## What was left out, and why

The list follows [`rank_print_candidates.py`](rank_print_candidates.py)'s scores (grade, status, FT-1 fit,
material) with one exception: Babcock's Titan and Trojan periscope part scores fifth but is left out, because the
sources do not identify the part and its model is a plain stepped block, which would test nothing.

- **The large cold spray spares:** the CVR(T) sprocket ring, the Warrior towing eye, the HEMTT shackle and the
  Bradley mount. They are 200 to 500 mm across, so a whole part on FT-1 is about 0.1x and tests nothing.
  Full-size pieces of them are just thick aluminum, which #7 already covers.
- **The depot repairs:** the Anniston final drive saddle, the Letterkenny actuator, the HIMARS roof and the CV90
  door axis. There, the AM content is a deposit on an existing part. They are better used as repair-substrate
  coupons for cold spray or DED trials than as FT-1 prints; each part's `section_suggestion` gives one.
- **Hypersonic hardware:** the Purdue scramjet is drawn as an envelope only, and the other hypersonic rows are
  catalog-only under the weapons rule. None tells us anything about FT-1.
- **Weapon and munition components:** the catalog lists them from public sources but has no model of them (the
  weapons rule).
