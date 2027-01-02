# Letter text, part by part

*DAL issue 573. Drafts in the signer's voice, following [`loi_template.md`](loi_template.md). Nothing here has been
sent or agreed: every bracket is for the signer to fill or strike, and no organization named below has seen these
words. Part facts come from the catalog in
[aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts); each letter's
volume note is filled by `build_loi_targets.py` from thread 1's `market/part_volumes.csv` ([issue
570](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/570)) and is for the drafter, not the signer.
Each letter opens and closes like the template (letterhead, date, "To", "Re", and the non-binding statement and
signature); only the body is written out here.*

<!-- FITS lines name the top targets in loi_targets.csv; update them when the ranking changes. -->

## P1-injector: printed injector cores

**Fits:** rocket engine and thruster makers that print engine hardware, and launch companies that buy their engines. Top
targets: Ursa Major (Berthoud, CO), Sierra Space (Louisville, CO), Phantom Space (Tucson, AZ; it buys its engines, so
pick "buys" in the first paragraph, and ask whose it will fly: it ordered Ursa Major's in 2022, but a Cape Canaveral
filing lists Vast/Launcher E2s), Agile Space Industries (Durango, CO; it prints its own injectors, per its site and a
2024 patent application, but its stands burn hypergolic propellants, so ask for CT or cold-flow checks rather than a
hot-fire). Whether Ursa Major and Sierra Space print their injectors is not public; ask on the call. For Ursa Major,
mention its 2022 finding that identical printed fluid holes flow differently from machine to machine, which is what the
lab's monitoring addresses. Sierra Space also sells hot-fire time on LOX and hydrogen test cells. For NASA Marshall,
which made the PC020, use the variant at the end. If a signer asks why alloys beyond IN625 matter, NASA's GRX-810 slides
(Jun 2026) report an Inconel 625 injector heavily eroded after 10 starts, while printed GRX-810 injectors ran up to 84
starts on LOX/methane. No Utah maker of liquid-engine injectors was found; in Utah, USU's Propulsion Research Laboratory
(Logan) could sign as a test partner for cold flow and subscale hot fire.

[Organization] [designs and builds / buys] [liquid rocket engines / thrusters] whose injectors are [printed in
nickel alloys / candidates for printing]. We have read the summary of "[proposal title]", in which BYU's Vertical
Cloud Lab will print and qualify injector cores on a desktop laser powder-bed fusion machine, using small lots of
new alloys and in-situ monitoring.

**The part.** Our interest is printed Inconel 625 (and successor alloy) main-injector cores for LOX/hydrogen and
LOX/methane engines. NASA Marshall's 1.2K lbf PC020 shear-coax injector, a public design printed in one piece and
hot-fired for more than 7,000 s, is a fair reference. As a first article we would review the lab's 36 mm face
core: 12 coax elements with 2.2 mm posts, 1.0 mm oxidizer bores and 0.35 mm annular fuel gaps, the size at which
powder becomes hard to clear from printed passages.

**Why it matters to us.** [Injector faces drive many of our redesign loops, and each loop on a production
printer costs us about N weeks.] [We would use more alloys than IN625 and IN718 if the data existed.]

**Volume.** <!-- VOL:P1-injector -->[Drafter's note, delete before sending: main injectors built a year (one per engine), Western launch industry, any route; 40-70% printed today (est.): 500-1,300 (mid 900); government and university test programs, subscale LOX/H2 or LOX/CH4 workhorse injectors a year: 1-20 (mid 5) [thread 1's part_volumes.csv @d9b69bc6, DAL issue 570; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL --> If printed cores meet the requirements below, we expect
to need about [N] a year for [engine], from about [year].

**Qualification route.** For flight hardware, NASA-STD-6030 Class A1 (fracture critical under NASA-STD-5019A) with
NASA-STD-6033 machine and facility controls, NASA-STD-5012C engine margins, and ASTM F3056 for the IN625 material.
For the first articles: CT to [flaw size], water flow within [x]% of the design flow coefficient, then [cold flow
/ hot fire] on our stand at [site].

**What we would provide.** [Element requirements or a releasable reference geometry]; [acceptance criteria];
[N cold-flow or hot-fire tests on our stand]; [in-kind engineering, N hours].

*Variant for a NASA center:* replace the first and "Volume" paragraphs with "[Center] designed and tested the
PC020 injector, and its public geometry is a fair reference for small printed injector faces" and an offer of
technical review or test time, if the center can offer either. No purchase language.

## P2-tank: printed titanium tank walls and vanes

**Fits:** tank makers and buyers. Top targets: Space Dynamics Laboratory (North Logan, UT; it co-designed and qualified
the reference tank with Velo3D, so open with "[Organization] designed and qualified the half-ESPA tank with Velo3D",
name the two items its paper left for later (vane expulsion, and a hydrazine compatibility test, for which printed
coupons can serve) as follow-on work, and drop the "Volume" paragraph unless SDL builds tanks for others), Agile Space
Industries (Durango, CO; it sells piston tanks, aluminum on its products page, and said in 2024 that it had developed
printed titanium tanks with NASA, so ask which it still builds and offer wall-and-vane coupon data), Astroscale U.S.
(Denver, CO; its Space Force refueler carries a refillable hydrazine tank, so ask with Orbit Fab, its depot partner),
Orbit Fab (Lafayette, CO), True Anomaly (Centennial, CO). Nationally, Moog (which has printed and tested a one-piece
titanium diaphragm tank) and L3Harris's ARDE (which welds its PMDs) can state how many tanks a year they build; offer
them data on where a printed feature joins the shell.

[Organization] builds [ESPA-class spacecraft / propulsion systems] that carry hydrazine or green-propellant
tanks. We have read the summary of "[proposal title]", in which BYU's Vertical Cloud Lab will print and test
titanium tank-wall coupons on a desktop laser powder-bed fusion machine, with small lots of new alloys.

**The part.** Our interest is printed Ti-6Al-4V conformal propellant tanks with integral vane propellant-management
devices. The half-ESPA tank that Space Dynamics Laboratory and Velo3D qualified in 2024 (600 psi proof, burst to
failure at 1,875 psi, 1,005 pressure cycles, 14.1 Grms random vibration), with ATI printing a full-ESPA version, is
the reference. As a first article we would review the lab's coupon of the 3.2 mm wall with a 2 mm vane root: the
fillet where that tank failed, as predicted, when it was burst to failure.

**Why it matters to us.** [A conformal tank in our envelope gives about N% more delta-V than spheres.] [Tank lead
time sets our schedule.]

**Volume.** <!-- VOL:P2-tank -->[Drafter's note, delete before sending: liquid-propellant tanks a year for ESPA-class and smaller spacecraft (CubeSats to about 180 kg), any route: 46-136 (mid 85); satellite makers, half-ESPA-class printed tanks a year (exact design and close variants): 2-20 (mid 5) [thread 1's part_volumes.csv @d9b69bc6, DAL issue 570; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL --> If tanks of this kind meet the requirements below, we expect
to need about [N] a year for [bus or program], from about [year].

**Qualification route.** AIAA S-080 for metallic pressure vessels, NASA-STD-5019 fracture control and NASA-STD-6030,
with range-safety rules (SSCMAN 91-710 Vol. 3); ASTM F2924 for the material; coupon tensile, fatigue, toughness
and crack growth, then proof, burst, pressure cycling and GEVS random vibration.

**What we would provide.** [Tank requirements: MEOP, propellant, envelope]; [the vane-to-wall load cases];
[proof, burst or vibration test time at our site]; [in-kind engineering, N hours].

## P3-fuelnozzle: printed fuel-nozzle tips

**Fits:** fuel-nozzle and engine makers, and engine depots. Top targets: Beehive Industries (Centennial, CO), which
prints its Frenzy turbojets' fuel nozzles and manifold into one center-frame part (Aug 2026), so for Beehive the part
is a printed fuel nozzle for a small expendable engine, whose volume follows engine output (it expects 3,000 to 5,000
engines in 2027); Parker Aerospace's fuel-nozzle division and AA TECH, its joint venture with GE, which builds LEAP
nozzles around GE's printed tips (Parker's 2023 patent claims an airblast nozzle printed in one piece); regionally,
Williams International (Ogden, UT), Woodward (Fort Collins, CO), Boom Supersonic (Denver, CO), which rig-tests its
own prototype fuel nozzle (its 42 MW Superpower turbine is built on the same technology as its Symphony engine), and
Honeywell Aerospace (Phoenix, AZ); and Solar Turbines, which engine-tested a printed injector interchangeable with
its production one (2024), for a DOE proposal. Williams's FJ44 uses a rotating fuel nozzle, so for Williams widen
"fuel-nozzle tips" to printed combustor and fuel-system parts. If a signer asks why new alloys matter for nozzles,
NASA developed its GRX-810 alloy for a printed combustor fuel nozzle and dome running above 1,093 °C (NASA's GRX-810
slides, Jun 2026, also cited in Marshall's row).

[Organization] [makes fuel nozzles / builds gas-turbine engines / overhauls engines] for [engines or fleet]. We
have read the summary of "[proposal title]", in which BYU's Vertical Cloud Lab will print fine-featured
cobalt-chrome and nickel-alloy parts on a desktop laser powder-bed fusion machine and map where the features stop
printing true.

**The part.** Our interest is printed fuel-nozzle tips: the class of GE's FAA-certified LEAP tip, which replaced 20
welded parts with one. The exit end of the dual-fuel nozzle tip in Delavan's patent application US 2014/0367494
(swirl vanes, 0.6 mm ports, a fuel prefilmer) is a fair public stand-in, and it is the first article we would
review.

**Why it matters to us.** [Braze joints and machined passages set our cost and scrap rate.] [Coking or cracking
at the tip sets our overhaul interval.] [The finest fuel passage we can print true limits our designs.]

**Volume.** <!-- VOL:P3-fuelnozzle -->[Drafter's note, delete before sending: LEAP fuel nozzle tips made a year (new engines plus spares and work in progress); all printed: 27,300-57,800 (mid 42,000) [thread 1's part_volumes.csv @d9b69bc6, DAL issue 570; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL --> A LEAP engine carries 18 or 19 nozzles. If printed
tips meet the requirements below, we expect to need about [N] a year for [engine], from about [year].

**Qualification route.** [Our process specification under the engine's type certificate (14 CFR Part 33), following
FAA AC 33.15-3 (powder bed fusion for aircraft engine parts, 2023) / For an expendable military engine, the Air
Force's qualification for the program, with L-PBF material allowables of the JMADD type]; SAE AMS7003 for the laser
powder-bed process and ASTM F3213 for the cobalt-chrome; flow number and spray pattern on our bench, CT of the
internal passages, then rig and engine test.

**What we would provide.** [Flow-number and spray requirements for a tip class]; [a releasable test geometry];
[flow-bench or spray-rig time]; [cost share, $ or hours].

## P4-pylonbracket: printed titanium airframe brackets

**Fits:** titanium aerostructure suppliers, replacement-part makers and the institute that sets L-PBF titanium
allowables. Top targets: Barnes Aerospace (Ogden, UT; titanium pylon fairing assemblies, and formed titanium 737 MAX
nacelle parts under a 2018 agreement with Boeing, so the 737 MAX rate in its row is a starting point for the volume
talk), Wichita State's NIAR (use the "What we would provide" paragraph for specs and equivalency testing), Norsk
Titanium, PCC Aerostructures (Spanish Fork, UT). Hill's Ogden ALC also ranks first here; ask it once, with the P5
letter.

[Organization] [machines / supplies / makes replacement] titanium brackets and fittings for [aircraft programs].
We have read the summary of "[proposal title]", in which BYU's Vertical Cloud Lab will print and test titanium
bracket sections on a desktop laser powder-bed fusion machine.

**The part.** Our interest is printed Ti-6Al-4V airframe and pylon brackets, the class of the bracket Arconic
printed for the Airbus A350 XWB pylon, installed on a series-production aircraft in 2017. As a first article we
would review the lab's full-size section of that bracket (or the whole bracket at 0.292x on its 40 mm plate).

**Why it matters to us.** [A machined bracket wastes most of its titanium billet.] [Forging lead times set our
schedule.]

**Volume.** <!-- VOL:P4-pylonbracket -->[Drafter's note, delete before sending: printed titanium brackets and fittings installed a year on the A350 and 787 (documented part types only): 291-1,356 (mid 530); airframers, A350 pylon brackets a year: 57-576 (mid 120) [thread 1's part_volumes.csv @d9b69bc6, DAL issue 570; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL --> If printed brackets meet the requirements below, we
expect to need about [N] a year for [program], from about [year].

**Qualification route.** [Our customer's process approval under 14 CFR Part 25 / an FAA Parts Manufacturer Approval
(14 CFR Part 21 subpart K) for a replacement part]; SAE AMS7003 for the process and ASTM F2924 or SAE AMS7028 (HIPed
L-PBF Ti-6Al-4V) for the material, design values per 14 CFR 25.613, and EASA CM-S-008 Issue 04 where EASA certifies
the aircraft; static and fatigue coupons, CT, and a part-level static test.

**What we would provide.** [A bracket drawing and load cases]; [allowables targets]; [static or fatigue test
support]; [cost share, $ or hours].

## P5-kickbracket: printed titanium sustainment spares

**Fits:** the depot and the offices that fund and approve its parts, and the prime that holds the design data. Top
targets: Ogden ALC's 574th AMXS (the F-22 depot) and RAPID lab, the AFLCMC F-22 Division (its program director and
product support manager positions moved to Hill in 2020), KIHOMAC (Layton, UT) and Kitco Defense (Provo, UT). For an
AFWERX Phase II proposal, the signer's office fills in AFWERX's Government Engagement Memorandum (see
`loi_template.md`) and this text is its content; a Phase I needs no memo. KIHOMAC and Kitco would sign as suppliers,
not as the customer: open with the P4 letter's first paragraph ("[Organization] [machines / supplies / makes
replacement] ..."), keep this part, and name an Air Force Source Approval Request as the route for parts they build
to drawing. The fleet's horizon: both chambers' FY2027 defense bills (Dec 2026, not yet law) would bar retiring any
F-22 through fiscal 2032.

[Office] [maintains / funds parts for / engineers] the [F-22 / fleet] at [Hill AFB / base]. We have read the
summary of "[proposal title]", in which BYU's Vertical Cloud Lab will print, test and document small titanium and
aluminum spares on a desktop laser powder-bed fusion machine in Utah.

**The need.** Small aircraft parts with long lead times, obsolete sources or corrosion problems. The titanium F-22
cockpit kick-panel bracket that the 574th Aircraft Maintenance Squadron installed in December 2018, replacing an
aluminum part that was being replaced 80 percent of the time during maintenance, is the model. As a first article we
would review the lab's print of that bracket at 0.6 scale, and then [parts we name].

**Volume.** <!-- VOL:P5-kickbracket -->[Drafter's note, delete before sending: printed metal spare parts a year for US military aircraft (est.): 1,300-20,000 (mid 5,000); depots and MRO shops, F-22 kick-panel brackets a year: 10-60 (mid 24) [thread 1's part_volumes.csv @d9b69bc6, DAL issue 570; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL --> The need covers [N] parts across [fleet], [N] of which
are titanium or aluminum brackets and fittings of this size. This states a need, not an order.

**Acceptance.** The substitution path in Airworthiness Bulletin AWB-1015, with [engineering authority] classing
each part under the structures bulletins EZ-SB-13-001A and EZ-SB-19-01 (for secondary, non-safety-of-flight
structure, normal controls) and the MIL-HDBK-516C criteria: stress analysis, Ti-6Al-4V coupons (ASTM F2924, E8,
E466), a fit check, then installation and inspection at the next depot visit, as was done in 2018.

**What we would provide.** [A list of candidate parts]; [drawings or a reverse-engineering data package];
[fit checks and installation at depot]; [a technical point of contact].

## P6-horn: printed aluminum feed horns and waveguides

**Fits:** microwave-sounder builders and RF hardware makers. Top targets: Weather Stream (Orbital Micro Systems,
Boulder, CO; flew a printed MiniRad feedhorn from the anchor's batch on IOD-1 GEMS in 2019, builds 118 and 183 GHz
sounders in-house, NOAA award in Aug 2026), Optisys (Salt Lake City, UT; prints aluminum horn arrays for
constellations, says its process holds RF tolerances to 110 GHz, and holds a 2025 patent on one-piece printed
dual-band feeds), Custom Microwave (Longmont, CO; its published printed feeds stop at about Ka band, so the horn's
band would be new to it). For sounder constellations, Tomorrow.io (15 TROPICS-derived sounders launched by Oct 2026,
each with seven channels near 118.75 GHz) and MDA Space USA (formerly Blue Canyon, whose Boulder factory took
Tomorrow.io's order for 18) can state a horn count per satellite (TROPICS uses two). For the horn's own team (CU
Boulder) and for NIST, use the P1 NASA variant's wording: a useful reference, and what they could offer (drawings,
range time). NIST's letter can state an intent to collaborate but not an endorsement (5 CFR 2635.702(c)). For NASA
JPL, Custom Microwave and Frontgrade, lead with the one-piece horn: for INCUS (2025), JPL found printed AlSi10Mg
horns met its requirements but chose a feed cast in one piece from a printed wax model, with less mass, no fasteners,
roughness better than 5 µm and accuracy better than 20 µm. If a signer asks why alloys beyond AlSi10Mg matter,
Lockheed Martin qualified its printed GPS III omni antenna in a 6061-based aluminum with repeatable RF properties
(Feb 2023) and flew it on SV10 in Apr 2026 (see its row).

[Organization] [builds antennas, waveguides and feeds / builds microwave radiometers and payloads] for [missions
or products]. We have read the summary of "[proposal title]", in which BYU's Vertical Cloud Lab will print
fine-featured aluminum RF parts on a desktop laser powder-bed fusion machine, in AlSi10Mg first and then new
aluminum alloys for space.

**The part.** Our interest is printed corrugated feed horns and waveguide parts for small-satellite radiometers and
links. The PolarCube 118.75 GHz horn, printed in AlSi10Mg and measured at NIST in 2017 (20.3 dB gain against 22.2 dB
simulated, with patterns matching simulation within 30 degrees of the main beam), is the reference, and a horn from
the same manufacturing batch flew in 2019. As a first article we would review the lab's print of its aperture end:
0.28 mm corrugation teeth between 0.56 mm slots, built cone-up without supports and bead-blasted, as the reference
horn was (from Ra about 7.6 to 3.2 µm).

**Why it matters to us.** [Machined or electroformed horns at these bands take N weeks.] [A one-piece horn with an
integral transition removes a flange and its alignment.]

**Volume.** <!-- VOL:P6-horn -->[Drafter's note, delete before sending: feed horns built a year for satellites, any route (Starlink-type phased arrays excluded): 1,170-4,880 (mid 2,440); government and university test programs, mm-wave horns for cubesat radiometers a year: 1-20 (mid 5) [thread 1's part_volumes.csv @d9b69bc6, DAL issue 570; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL --> If printed horns meet the requirements below, we expect to
need about [N] a year for [missions or product line], from about [year].

**Qualification route.** RF acceptance on an antenna range (gain, pattern, return loss), dimensional and
surface-roughness checks, GEVS random vibration and thermal vacuum; ASTM F3318 for AlSi10Mg; NASA-STD-6030 Class C
where the mission requires it.

**What we would provide.** [RF requirements: band, gain, sidelobes, VSWR]; [a horn design to print];
[antenna-range time]; [in-kind engineering, N hours].
