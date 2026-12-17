# Letter text, part by part

*DAL issue 573. Drafts in the signer's voice, following [`loi_template.md`](loi_template.md). Nothing here has
been sent or agreed: every bracket is for the signer to fill or strike, and no organization named below has seen
these words. Part facts come from the catalog in
[aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts); volumes come
from thread 1's `market/part_volumes.csv` ([issue 570](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/570))
once it lands. Each letter opens and closes like the template (letterhead, date, "To", "Re", and the non-binding
statement and signature); only the body is written out here.*

<!-- FITS lines name the top targets in loi_targets.csv; update them when the ranking changes. -->

## P1-injector: printed injector cores

**Fits:** propulsion makers that print their injectors (`launch-propulsion`, `in-space-propulsion`). For NASA
centers, use the variant at the end.

[Organization] designs and builds [liquid rocket engines / thrusters] whose injectors are printed in nickel
alloys. We have read the summary of "[proposal title]", in which BYU's Vertical Cloud Lab will print and qualify
injector cores on a desktop laser powder-bed fusion machine, using small lots of new alloys and in-situ monitoring.

**The part.** Our interest is printed Inconel 625 (and successor alloy) main-injector cores for LOX/hydrogen and
LOX/methane engines. NASA Marshall's 1.2K lbf PC020 shear-coax injector, a public design printed in one piece and
hot-fired for more than 7,000 s, is a fair reference. As a first article we would review the lab's 36 mm face
core: 12 coax elements with 2.2 mm posts, 1.0 mm oxidizer bores and 0.35 mm annular fuel gaps, the size at which
powder becomes hard to clear from printed passages.

**Why it matters to us.** [Injector faces drive many of our redesign loops, and each loop on a production
printer costs us about N weeks.] [We would use more alloys than IN625 and IN718 if the data existed.]

**Volume.** [VOLUME: P1-injector, from part_volumes.csv.] If printed cores meet the requirements below, we expect
to need about [N] a year for [engine], from about [year].

**Qualification route.** NASA-STD-6030 with NASA-STD-6033 machine and facility controls, and ASTM F3056 for the
IN625 material; CT to [flaw size], water flow within [x] % of the design flow coefficient, then [cold flow / hot
fire] on our stand at [site].

**What we would provide.** [Element requirements or a releasable reference geometry]; [acceptance criteria];
[N cold-flow or hot-fire tests on our stand]; [in-kind engineering, N hours].

*Variant for a NASA center:* replace the first and "Volume" paragraphs with "[Center] designed and tested the
PC020 injector, and its public geometry is a fair reference for small printed injector faces" and an offer of
technical review or test time, if the center can offer either. No purchase language.

## P2-tank: printed titanium tank walls and vanes

**Fits:** spacecraft bus builders and propulsion integrators (`smallsat-bus`, `in-space-propulsion`), and the
tank's own designers (`spacecraft-instrument`).

[Organization] builds [ESPA-class spacecraft / propulsion systems] that carry hydrazine or green-propellant
tanks. We have read the summary of "[proposal title]", in which BYU's Vertical Cloud Lab will print and test
titanium tank-wall coupons on a desktop laser powder-bed fusion machine, with small lots of new alloys.

**The part.** Our interest is printed Ti-6Al-4V conformal propellant tanks with integral vane propellant-management
devices. The half-ESPA tank that Space Dynamics Laboratory, Velo3D and ATI qualified in 2024 (600 psi proof,
burst to failure at 1,875 psi, 1,005 pressure cycles, 14.1 Grms random vibration) is the reference. As a first
article we would review the lab's coupon of the 3.2 mm wall with a 2 mm vane root: the fillet where that tank
yielded first in burst.

**Why it matters to us.** [A conformal tank in our envelope gives about N % more delta-V than spheres.] [Tank lead
time sets our schedule.]

**Volume.** [VOLUME: P2-tank, from part_volumes.csv.] If tanks of this kind meet the requirements below, we expect
to need about [N] a year for [bus or program], from about [year].

**Qualification route.** AIAA S-080 for metallic pressure vessels, NASA-STD-5019 fracture control and NASA-STD-6030,
with range-safety rules (AFSPCMAN 91-710 Vol. 3); ASTM F2924 for the material; coupon tensile, fatigue, toughness
and crack growth, then proof, burst, pressure cycling and GEVS random vibration.

**What we would provide.** [Tank requirements: MEOP, propellant, envelope]; [the vane-to-wall load cases];
[proof, burst or vibration test time at our site]; [in-kind engineering, N hours].

## P3-fuelnozzle: printed fuel-nozzle tips

**Fits:** fuel-nozzle makers and engine makers (`engine-component-supplier`, `engine-oem`), and engine depots.

[Organization] [makes fuel nozzles / builds gas-turbine engines / overhauls engines] for [engines or fleet]. We
have read the summary of "[proposal title]", in which BYU's Vertical Cloud Lab will print fine-featured
cobalt-chrome and nickel-alloy parts on a desktop laser powder-bed fusion machine and map where the features stop
printing true.

**The part.** Our interest is printed fuel-nozzle tips: the class of GE's FAA-certified LEAP tip, which replaced 20
welded parts with one. The exit end of the dual-fuel nozzle tip in Delavan's patent application US 2014/0367494
(swirl vanes, 0.6 mm ports, a fuel prefilmer) is a fair public stand-in, and it is the first article we would
review.

**Why it matters to us.** [Braze joints and machined passages set our cost and scrap rate.] [Coking or cracking
at the tip sets our overhaul interval.]

**Volume.** [VOLUME: P3-fuelnozzle, from part_volumes.csv.] A LEAP engine carries 18 or 19 nozzles. If printed
tips meet the requirements below, we expect to need about [N] a year for [engine], from about [year].

**Qualification route.** Our process specification under the engine's type certificate (14 CFR Part 33), SAE
AMS7003 for the laser powder-bed process and ASTM F3213 for the cobalt-chrome; flow number and spray pattern on our
bench, CT of the internal passages, then rig and engine test.

**What we would provide.** [Flow-number and spray requirements for a tip class]; [a releasable test geometry];
[flow-bench or spray-rig time]; [cost share, $ or hours].

## P4-pylonbracket: printed titanium airframe brackets

**Fits:** aerostructure suppliers and replacement-part makers (`aerostructure-supplier`, `aftermarket-pma`), and
airframers (`airframe-oem`).

[Organization] [machines / supplies / makes replacement] titanium brackets and fittings for [aircraft programs].
We have read the summary of "[proposal title]", in which BYU's Vertical Cloud Lab will print and test titanium
bracket sections on a desktop laser powder-bed fusion machine.

**The part.** Our interest is printed Ti-6Al-4V airframe and pylon brackets, the class of the bracket Arconic
printed for the Airbus A350 XWB pylon, installed on a series-production aircraft in 2017. As a first article we
would review the lab's full-size section of that bracket (or the whole bracket at 0.292x on its 40 mm plate).

**Why it matters to us.** [A machined bracket wastes most of its titanium billet.] [Forging lead times set our
schedule.]

**Volume.** [VOLUME: P4-pylonbracket, from part_volumes.csv.] If printed brackets meet the requirements below, we
expect to need about [N] a year for [program], from about [year].

**Qualification route.** [Our customer's process approval under 14 CFR Part 25 / an FAA Parts Manufacturer
Approval (14 CFR Part 21 subpart K) for a replacement part]; SAE AMS7003 for the process and ASTM F2924 for the
material; static and fatigue coupons, CT, and a part-level static test.

**What we would provide.** [A bracket drawing and load cases]; [allowables targets]; [static or fatigue test
support]; [cost share, $ or hours].

## P5-kickbracket: printed titanium sustainment spares

**Fits:** the depot and the offices that fund and approve its parts (`defense-depot`, `defense-program-office`),
and the prime that holds the design data (`airframe-oem`). For an Air Force signer, use the topic's own customer
memorandum format where it has one, and keep this text as its content.

[Office] [maintains / funds parts for / engineers] the [F-22 / fleet] at [Hill AFB / base]. We have read the
summary of "[proposal title]", in which BYU's Vertical Cloud Lab will print, test and document small titanium and
aluminum spares on a desktop laser powder-bed fusion machine in Utah.

**The need.** Small aircraft parts with long lead times, obsolete sources or corrosion problems. The titanium
F-22 cockpit kick-panel bracket that the 574th Aircraft Maintenance Squadron installed in December 2018, replacing
an aluminum part that was being replaced 80 percent of the time at depot, is the model. As a first article we
would review the lab's print of that bracket at 0.6 scale, and then [parts we name].

**Volume.** [VOLUME: P5-kickbracket, from part_volumes.csv.] The need covers [N] parts across [fleet], [N] of which
are titanium or aluminum brackets and fittings of this size. This states a need, not an order.

**Acceptance.** [Engineering authority] disposition under MIL-HDBK-516C airworthiness criteria for secondary,
non-safety-of-flight structure: stress analysis, Ti-6Al-4V coupons (ASTM F2924, E8, E466), a fit check, then
installation and inspection at the next depot visit, as was done in 2018.

**What we would provide.** [A list of candidate parts]; [drawings or a reverse-engineering data package];
[fit checks and installation at depot]; [a technical point of contact].

## P6-horn: printed aluminum feed horns and waveguides

**Fits:** RF hardware makers and instrument builders (`rf-component-maker`, `spacecraft-instrument`), and the
horn's designers (`university`). For NIST, use the P1 NASA variant's wording.

[Organization] [builds antennas, waveguides and feeds / builds microwave radiometers and payloads] for [missions
or products]. We have read the summary of "[proposal title]", in which BYU's Vertical Cloud Lab will print
fine-featured aluminum RF parts on a desktop laser powder-bed fusion machine, in AlSi10Mg first and then new
aluminum alloys for space.

**The part.** Our interest is printed corrugated feed horns and waveguide parts for small-satellite radiometers
and links. The PolarCube 118.75 GHz horn, printed in AlSi10Mg and measured at NIST in 2017 (20.3 dB gain, patterns
matching simulation), is the reference. As a first article we would review the lab's print of its aperture end:
0.28 mm corrugation teeth between 0.56 mm slots, built cone-up without supports.

**Why it matters to us.** [Machined or electroformed horns at these bands take N weeks.] [A one-piece horn with an
integral transition removes a flange and its alignment.]

**Volume.** [VOLUME: P6-horn, from part_volumes.csv.] If printed horns meet the requirements below, we expect to
need about [N] a year for [missions or product line], from about [year].

**Qualification route.** RF acceptance on an antenna range (gain, pattern, return loss), dimensional and
surface-roughness checks, GEVS random vibration and thermal vacuum; ASTM F3318 for AlSi10Mg; NASA-STD-6030 where the
mission requires it.

**What we would provide.** [RF requirements: band, gain, sidelobes, VSWR]; [a horn design to print];
[antenna-range time]; [in-kind engineering, N hours].
