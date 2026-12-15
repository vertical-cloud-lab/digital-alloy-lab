# Can aluminum's reflection damage the laser or the optics?

Issue [#451](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/451). When the beam hits shiny aluminum,
light can come back up the beam path into the fiber laser, its collimator, the scan head, the f-theta lens and the
windows. This folder works out how much comes back on this machine, what it can damage, how real the risk is, and what
protects against it.

Everything here is for the fast-track machine at 400 W unless stated: the LINOS F-Theta-Ronar f = 254.4 mm, the SCANLAB
hurrySCAN 25, IPG's affixed 5 mm collimator, and the lens axis 30 mm in front of the plate, with nothing scanned within
16 mm of it (FT-1T3). Every number has a source link, comes from [`return_model.py`](return_model.py) (sections C–I,
results in [`out/return_model.md`](out/return_model.md)), or is labeled *estimate*.

## Short answer

- **The risk is real, but only from smooth bare metal close to the retroreflection condition.** A polished aluminum
  plate at focus, square to the beam, sends **309–357 W of 400 W back into the lens** (C). That is reflectance 0.85–0.94
  times round-trip transmission 0.91–0.95. In the cat's-eye geometry nearly all of it reaches the fiber end, landing
  in one of three places:
  - the fiber core, within 0.3° of normal;
  - the fiber cladding and the collimator housing, out to about 1.5°;
  - the scan mirrors, out to 1.9° (D).

  This is how unprotected fiber lasers fail. Returned light burns polymer parts inside the laser
  ([Rivera 2018](https://doi.org/10.1117/12.2292271)), and "even a few watts sustained for seconds" can melt glass and
  plastic fiber parts (Stellwag 2012, via [this repo's Edison review](../../../edison/ft-round2-review/answer.md)).
  Printing on powder or on a bead-blasted plate returns about 0.02–0.04 W to the core (G, *estimate*). That is about
  four orders of magnitude less.
- **The fast-track layout already removes the main case.** The 30 mm offset makes the chief ray hit the plate at an
  angle. The return from a level polished plate then comes back 18.6 mm off the input beam at the scan mirrors, and
  under 0.001 W lands on them, at the nearest scanned point (16 mm, k 0.58; E). This confirms the fast-track analysis
  ([process README](../../../fast-track/process/README.md) §1.5 and §R3.1). The **~340 W figure stands**: 342 W in the fast-track form,
  309–357 W across the reflectance and transmission range.
- **Three ways around that protection, and one surface finish that undoes it:**
  1. **A focus-ladder plate tilted 10° with its normal leaning toward the lens axis puts the retroreflection point back
     on the plate.** That gives 320–330 W into the core at k 0.72–0.86 (F2,
     [figure](img/tilted_ladder_plate.png)). The plan says "a plate tilted 10–15°" without a direction. Tilting about
     the other axis, leaning away from the lens axis, or tilting 15° all avoid it.
  2. **The fallback 3° head tilt must lean the chief ray further outward.** Tilted the other way, it puts 302 W into
     the core at the nearest point (k 0.86; F1).
  3. **The offset must lie along galvo 2.** Along galvo 1, k may be as low as 0.48. The nearest scanned point would
     then have to be 18 mm from the lens axis, not 16 (E2).
  4. **An as-machined or ground plate is worse here than a polished one.** Its gentle slopes scatter the return into a
     lobe a few degrees wide, and the offset does not escape that lobe. At the 16 mm point this gives about 0.2–2 W
     into the core, 0.5–6 W into the cladding and 4–46 W onto the mirrors (G2; the slope is an *estimate*). Bead
     blasting cuts it to about 0.04 W.

  Even on a blasted plate, the smooth, curved melt pool returns up to about 0.2–2 W into the core in conduction mode
  (H, an upper-bound *estimate*). Once a keyhole forms, the return scatters widely
  ([Simonds 2024](https://doi.org/10.1007/s40192-023-00336-0), [Zhao 2022](https://doi.org/10.1103/revmodphys.94.045002)).
- **What is at risk is the laser and its fiber end, not the scan mirrors.** A full return is 3.5 kW/cm² on the
  mirrors (C), and good dielectric coatings survive 10 MW/cm² CW ([Negres 2022](https://doi.org/10.1117/12.2641371)).
  The delivery fiber, by contrast, already runs far above the ~1 W fiber-fuse threshold of single-mode fiber
  ([Shuto 2015](https://doi.org/10.5772/58959)), so a hot spot made by returned light can start a fuse. The closest
  published analog, aluminum welding with a 300 W single-mode fiber laser, fitted an optical isolator
  ([Tu 2010](https://doi.org/10.5772/9857)).
- **No maker publishes a returned-power limit** for any of the five lasers asked about. IPG's YLR guides document a
  "High Back Reflection" status bit that switches emission off. SPI's QUBE sheets say "Patented back reflection
  protection". TRUMPF says "a patented technology diverts back-reflections". No used-laser listing states protection;
  the earlier finding stands. Ask IPG with the serial number, and ask SPI/TRUMPF for the limit in writing.
- **No documented back-reflection damage was found for aluminum LPBF.** Damage is documented for:
  - copper LPBF: sustained returns at 600–800 W damaged the machine's optical mirror
    ([Jadhav 2020](https://doi.org/10.1002/mdp2.94));
  - copper and brass welding and cutting, at multi-kW powers on solid plates;
  - a NIST testbed fold mirror, which failed from heating while scatter and back reflection heated its mount
    ([Grantham 2016](https://doi.org/10.1117/12.2214246)).

  AlSi10Mg is a standard material on commercial machines such as the EOS M 290
  ([Baroutaji 2023](https://doi.org/10.3390/ma16010430)).
- **Safest lasers, judged on back reflection alone:**
  1. SPI redPOWER QUBE AC 300/500 (L1v4/L1v5). Protection is documented, with return monitoring.
  2. A new IPG YLR-300-AC (L1v1), if IPG states the protection in the quote.
  3. The YLR-400/200-SM-EOS units (L1, L1d, L1b), once IPG confirms them by serial number.
  4. Last: as-is imports and units with no maker statement.
- **Changes:**
  - Bead-blast every plate and blank, and never print on polished or as-machined plates.
  - Put powder down for first layers.
  - Fix the tilt direction for focus ladders, and the sign of the head tilt.
  - Check STA bit 3 before arming.
  - Put thermocouples on the collimator and the head entrance.
  - Add an ftctl geofence around the lens axis.
  - Use a V-coated slide, tilted or wedged 1–2°.
  - Start each test with 50 W lines, with no parked beams.

  Details are in [§5](#5-our-design).

## 1. Physics

### 1.1 Reflectance at 1,070 nm

| Surface | Absorptance | Reflectance | Specular? | Source |
|---|---:|---:|---|---|
| Ideal polished pure Al, room temperature | 4.5–4.7 % (calculated) | 95.3–95.5 % | yes | [Boley 2015](https://doi.org/10.1364/ao.54.002477), [Brandau 2022](https://doi.org/10.1016/j.matdes.2022.110591) |
| Real bulk Al (oxide, alloying) | ≈20 % | ≈80 % | partly | [King 2017](https://doi.org/10.1201/9781315119106-26) |
| As-machined 6061, Ra 1.2 µm, at 1,064 nm | ≈20 % | ≈80 % total | scattered into a lobe (§1.4) | [Sonawane 2021](https://doi.org/10.70675/b76c3001z60daz4747zb50bzf30f70232dcd) |
| Engineering-grade Al at 780 nm, 20–450 °C | ≈35 %, nearly constant with temperature | ≈65 % | — | [Rubenchik 2014](https://doi.org/10.1117/1.oe.53.12.122506) (780 nm, for the temperature trend) |
| Liquid Al just above melting | no measurement at 1.07 µm found in three Edison runs; a Drude estimate from its resistivity gives 10–15 % | 85–90 % (*estimate*) | yes (smooth, curved) | [gaps answer](edison/gaps/answer.md) §1.3 |
| Al alloy powder bed (AlSi10Mg, 10 mm deep) | 61.2 % | 38.8 % | no: diffuse | [Brandau 2022](https://doi.org/10.1016/j.matdes.2022.110591) |
| Ideal close-packed Al powder (ray trace) | 22 % | 78 % | no | [Boley 2015](https://doi.org/10.1364/ao.54.002477) |
| AlSi10Mg powder layer, conduction regime | 41–49 % | 51–59 % | no | [Leis 2020](https://doi.org/10.1016/j.procir.2020.09.033) |
| AlSi10Mg as-built, melted smooth | 28–31 % (minimum) | 69–72 % | partly | [Leis 2020](https://doi.org/10.1016/j.procir.2020.09.033) |
| Polished Al 5182, 501 W stationary spot, before the keyhole | ≈5–15 % (Edison's reading of the paper's Fig. 2) | ≈85–95 % | yes | [Simonds 2024](https://doi.org/10.1007/s40192-023-00336-0), [gaps answer](edison/gaps/answer.md) §1.4 |
| Same, after keyhole onset (about 0.19 ms in) | ≈50–80 %: about three times higher | falls | no: trapped and scattered | [Simonds 2024](https://doi.org/10.1007/s40192-023-00336-0) |
| 6061 spot weld at 974 W, keyhole regime | 72 % (mean) | 28 % | no | [Allen 2022](https://doi.org/10.1016/j.procir.2022.08.041) |

Two measurements show how strong and tightly directed the return from flat aluminum is before a keyhole forms. Allen
2022 had to drop the pre-keyhole part of their 6061 data because the specular return escaped their integrating sphere.
NIST tilted its plates 7° so the sphere would catch it ([Simonds 2024](https://doi.org/10.1007/s40192-023-00336-0)).

The model takes 0.85–0.94 for a polished alloy plate and 0.90 as the central value, as the fast track does. It takes
0.80 for an as-machined plate. On Al 1100 at 1.5 m/s, melting starts at about 100 W and the keyhole at about 265 W
([Trapp 2017](https://doi.org/10.1016/j.apmt.2017.08.006)). So a 400 W, 76 µm spot can sit in either regime depending
on speed. The conduction regime is the one that keeps a smooth, reflecting pool.

### 1.2 When the return goes straight back: the cat's eye

A lens with a flat mirror at its focus is a cat's-eye retroreflector. The reflected cone is re-collimated by the same
lens, antiparallel to the incoming beam, and focused back onto the fiber end however far it is displaced. At the scan
mirrors, the return is displaced Δ = 2F(u + τ), where F = 254.4 mm, u = k·r/F is the chief ray's angle on the plate at
a distance r from the lens axis (k is the ratio of chief-ray angle to scan angle), and τ is the tilt of the plate's
normal. As vectors, τ⃗ points the way the normal leans, and retroreflection happens where u⃗ = −τ⃗.

- **Telecentric lens (k ≈ 0):** chief rays are normal everywhere, so a level plate is a cat's eye over the whole field.
  That is the worst case.
- **Our LINOS lens is not telecentric.** The fast track takes k 0.58–0.86 (process README §R3.1).
  [telecentricity.md](../../../pareto/process/out/telecentricity.md) reads the lens's telecentric error as k 0.58–0.81
  along galvo 2 and 0.48–0.70 along galvo 1.
  The cat's eye exists only near the lens axis, which is why the fast track moved the axis 30 mm in front of the plate.
- **Tolerance:** the return leaves the core mode within a fraction of the beam's own cone. The cone's half-angle is
  9.8 mrad (0.56°) in image space, so the core sees exp(−(2(u+τ)/9.8 mrad)²).

![Where a polished plate's return lands as the plate tilts on the lens axis](img/tilt_on_axis.png)

| Plate tilt on the lens axis (400 W, 342 W back) | Into the core | Cladding | Collimator housing | On the mirrors |
|---|---:|---:|---:|---:|
| 0° | 342 W | 0 | 0.1 W | 342 W |
| 0.25° | 155 W | 179 W | 7.1 W | 342 W |
| 0.5° | 14.6 W | 199 W | 129 W | 342 W |
| 1.0° | 0.001 W | 0.24 W | 341 W | 341 W |
| 1.5° | 0 | 0 | 82 W | 82 W |
| 2.0° | 0 | 0 | 0.004 W | 0.004 W |

Thresholds (D):

- **Core:** under 1 W from 0.68°, under 0.1 W from 0.80°.
- **Collimator:** under 0.1 W enters it from 1.03°.
- **Scan mirrors:** under 1 W from 1.79°, under 0.1 W from 1.89°.
- **Head entrance:** with the Ø18 entrance of the T3 CAD, under 1 W gets past it from 1.39°.

The **IPG/Eriksson 7° tilt** ([Eriksson 2013](https://doi.org/10.1016/j.phpro.2013.03.059)) and the **10° head
inclination** used in copper welding ([Petring 2011](https://doi.org/10.1016/j.phpro.2011.03.013)) are far beyond
these limits. A few degrees is enough when the surface is flat.

**Curved melt pool.** A curved mirror at focus spreads the return. Overlap with the core falls by 1/(1 + (z_R/R_c)²),
and the tilt tolerance widens by √(1 + (z_R/R_c)²). Pool curvature radii of 0.1–3 mm (*estimate*: a 120 µm wide pool
with 18–0.6 µm of sag) give the following (H, specular, R 0.9):

| Pool curvature radius | On axis: core / cladding / mirrors | At the 16 mm point (k 0.58): core / cladding / mirrors |
|---|---|---|
| 0.1 mm | 0.23 / 0.23 / 2.8 W | 0.22 / 0.23 / 2.8 W |
| 0.3 mm | 2.0 / 2.0 / 25 W | 1.5 / 2.0 / 21 W |
| 1 mm | 21 / 21 / 191 W | 0.7 / 7.1 / 57 W |
| 3 mm | 128 / 93 / 341 W | 0 / 0.008 / 10.7 W |

Treat these as an upper bound. They assume the beam is centered on the pool's apex. A beam riding the pool's inclined
front wall, or a keyhole, sends the light elsewhere ([Zhao 2022](https://doi.org/10.1103/revmodphys.94.045002),
[Lane 2020](https://doi.org/10.1016/j.addma.2020.101504)).

**Correction to fast-track §1.5.** Its melt-pool row multiplies the flat-plate result by the curvature factor ("multiplies
the above"). That understates the off-axis case by many orders of magnitude, because curvature also widens the angular
tolerance. Off axis, the corrected numbers above are the ones to use. A 2D numerical overlap integral in `return_model.py` checks
the corrected form.

### 1.3 How much couples back into the fiber

The model follows the return through each opening in turn. It takes them as coaxial, the worst case:

- the scan mirrors: 25 mm aperture;
- the head entrance: Ø35 as drawn, or Ø18 in the T3 CAD estimate;
- the collimator: Ø10 clear aperture at f_c ≈ 35.7 mm, both *estimates* from IPG's 130–150 mrad fiber divergence.

What gets through each opening goes to one of four places:

- **Core:** Gaussian mode overlap, as above.
- **Cladding:** anything that passes the collimator focuses on the fiber end, tilted by Δ/f_c. Through a Ø10
  collimator that tilt is at most 0.14 rad. That is inside the cladding's acceptance (NA 0.22–0.46, *estimate*) but
  outside the core's (I). So a return displaced 1.5–5 mm misses the core and is guided down the cladding instead.
  Up to **243 W** goes there at a 0.4° tilt (D). The laser's cladding-mode stripper then has to dump it. That is the
  failure mode nLIGHT describes in legacy lasers: overheated and burning polymer
  ([Rivera 2018](https://doi.org/10.1117/12.2292271)).
- **Collimator housing:** a return displaced 5–13 mm gets past the mirrors and lands on the collimator's front face.
  That is up to 341 W at 1° (D).
- **Laser's own sensor:** what it sees depends on where it taps the light. Light that lands on the collimator housing
  never reaches it. Hence the thermocouples in §5.6.

The fast track's earlier tables, and `beam_path.py` section G, count only the core (the repo's "1 µW line"). The cladding
and collimator-housing paths are new here. They matter only within about 14 mm of the lens axis at k 0.58 (E), which is
inside the region the T3 layout already excludes.

### 1.4 Rough surfaces: diffuse, lobed and specular

- **Polished (Rq ≲ 0.05 µm):** the specular share is exp(−(4πRq/λ)²)
  ([Bennett & Porteus 1961](https://doi.org/10.1364/JOSA.51.000123)). That is 0.71 at Rq 0.05 µm, 0.25 at 0.1 µm,
  0.004 at 0.2 µm and 3 × 10⁻¹⁰ at 0.4 µm (G).
- **Diffuse (bead-blasted, powder, anodized):** a Lambertian return couples about R_d·P·θ₀² into the core. On the lens
  axis at 400 W (G) this gives:

  | Surface | Core | Into the collimator | On the mirrors |
  |---|---:|---:|---:|
  | Blasted plate, R_d 0.7 (*estimate*) | 0.026 W | 0.10 W | 0.64 W |
  | Powder, R_d 0.5 | 0.018 W | 0.073 W | 0.46 W |
  | Black anodize, R_d 0.2 | 0.007 W | 0.029 W | 0.18 W |

- **Lobed (ground, lapped, as-machined):** these are rough by the scalar test, with almost no specular share. Their
  slopes are gentle, though, typically RMS 0.03–0.15 rad (*estimate*). So they scatter into a lobe a few degrees wide
  rather than a hemisphere. A facet model (G2: each facet sends the return off by twice its slope) gives, at the 16 mm
  point, 0.16–1.9 W into the core, 0.5–5.8 W into the cladding and 3.9–46 W on the mirrors. On the lens axis the core
  gets 0.16–4.0 W. **The offset does not protect against this, and bead blasting does** (RMS slope ~0.3: 0.04 W core,
  1 W on the mirrors).

![Surface finish at the plate's nearest scanned point: W into the core and onto the mirrors](img/surface_finish_16mm.png)

### 1.5 Ghosts from the window and slide

Each flat face reflects part of the outgoing beam back toward the head.

- **NIR II-coated slide:** at ≤ 1 % per face, that is about 4 W per face at 400 W. It focuses 7–14 mm above the lens
  exit, at 12–39 kW/cm² on the lens nose ([ft1t3-optics.md](../../../fast-track/process/out/ft1t3-optics.md)).
- **Into the core:** a ghost is far out of focus at the fiber, so core coupling is about 10⁻⁴: milliwatts
  ([`beam_path.py`](../beam_path.py) section G, [output](../../out/optics/beam_path.md)).
- **Inside the lens:** fast-track §1.5 lists a LINOS back-reflex ghost focused 52.6 mm from the first surface, which
  could sit 0.3 mm from mirror 1 with a spot of tens of µm and about 1 W. It says to measure that and, if so, space
  the head 3–5 mm up.

So ghosts don't threaten the laser. They do threaten the lens nose and possibly mirror 1, which is why the slide should
be V-coated, tilted or wedged 1–2°, and why the lens-ghost check stays on the S2 list.

## 2. Damage: what breaks, and how often

| Part | How returned light damages it | Evidence | Here |
|---|---|---|---|
| Fiber laser: pump diodes, gratings, gain fiber, cladding strippers, polymer coatings | Returned 1 µm light reaches the diodes, destabilizes the cavity, or is absorbed in polymers. Damage depends on power and duration. | Legacy lasers burn polymers ([Rivera 2018](https://doi.org/10.1117/12.2292271)). "A few watts sustained for seconds" melts glass and plastic fiber parts; other mechanisms are cladding damage, bubbles traveling toward the source, and dead pump diodes (Stellwag 2012, via [this repo's Edison review](../../../edison/ft-round2-review/answer.md)). Patents: pump-diode damage, fiber fuse, and up to ~90 % reflected from copper ([US 7,839,902](https://patents.google.com/patent/US7839902B2/en)); pump modules that keep returned light off the diodes ([IPG US 7,764,723](https://patents.google.com/patent/US7764723B2/en)). Returned light at the laser's wavelength is amplified on its way back through the gain fiber: in a modeled 30 W amplifier, 10 mW of feedback cut the output to 28 W and 500 mW raised the hot spot to 141 °C ([Bai 2023](https://doi.org/10.3390/photonics10040437)). | Only a near-normal smooth surface reaches the core or cladding with watts (§1). |
| Isolator | These lasers' output is unpolarized, so a Faraday isolator needs two rotators and two polarizers ([Naeem 2013](https://doi.org/10.1002/latj.201390001)). None of the five makers' sheets mentions one. The protection they document is mode stripping, diversion and monitoring. | [US 8,213,753](https://patents.google.com/patent/US8213753B2/en): cladding-mode stripper >99 %, angled capillary. | Don't count on an isolator unless the maker says there is one. |
| Fiber connector or collimator | Returned light lands on the housing or the end cap. | IPG: "If the back reflection is expected, please, provide optical output termination (collimator or fiber connector) with sufficient cooling" ([YLR-200-AC guide](https://manualshive.com/en/manual/ipg/ylr-200-ac/2088956), read through search excerpts). | Up to 341 W on the housing for Δ 5–13 mm (§1.3). Excluded at r ≥ 16 mm. |
| Galvo mirrors | Absorbed power heats the coating and substrate. The return passes them a second time. | NIST AMMT: SiC scan mirrors stayed at 59–83 °C. A protected-silver fold mirror on fused silica failed at about 275 °C, and scatter and back reflection heated its anodized mount ([Grantham 2016](https://doi.org/10.1117/12.2214246)). Copper LPBF at 600–800 W damaged a machine's mirror ([Jadhav 2020](https://doi.org/10.1002/mdp2.94), [Jadhav 2019](https://doi.org/10.13140/rg.2.2.23795.55848)). Back reflections "can create new focal points" in the optics ([Sinico 2019](https://doi.org/10.26153/tsw/17303)). | Not the weak point. A full return is 3.5 kW/cm² peak on the mirrors (C), while dense dielectric high reflectors survived 10 MW/cm² CW at 1,077 nm for 60 s and weaker ones failed at 4 MW/cm² or less ([Negres 2022](https://doi.org/10.1117/12.2641371)). The hurrySCAN 25 is listed "for 1064nm up to 1500W" ([fast-track README](../../../fast-track/README.md)), so a full return (742 W total) is within its rating, and it is water-cooled. |
| f-theta lens, window, slide | A second pass through the glass. Ghosts focus near the lens nose (§1.5). Soot or spatter absorbs. | No aluminum LPBF failure found ([physics answer](edison/physics-failures/answer.md)). No CW damage data found for f-theta lenses, AR-coated windows or collimators ([gaps answer](edison/gaps/answer.md) §3.4). | V-coated slide, 1–2° tilt or wedge. |
| Chamber parts in the return's path | A polished plate's return is a beam. It lands on the cover-slide holder (36–39 % of the plate area) and on the clamp ring or top plate (22–42 %) ([fast-track §1.5](../../../fast-track/process/README.md)). | At 130 mm the return has a radius of about 1.3 mm: about 13 kW/cm² peak from 342 W (*estimate*, from the model's 9.8 mrad cone). | Bare or blasted metal there, no polymers. Black anodize chars at that level when the beam is parked (*estimate*). |

**Why a few watts can matter.** The delivery fiber already carries hundreds of watts forward, far above the fiber-fuse
threshold: about 1 W, or 1.6 MW/cm², in standard single-mode fiber at 1,064 nm
([Shuto 2015](https://doi.org/10.5772/58959), [Todoroki 2012](https://doi.org/10.5772/26390)). A fuse then needs only
a hot spot to start, and it travels back toward the laser (about 0.4 m/s in Shuto's 4–11 W simulations). Returned light absorbed at a splice, an end cap or a polymer coating can make that hot
spot. Coating ignition is one modeled route ([Tian 2022](https://doi.org/10.1364/prj.465896)). No maker or paper
gives a returned-power limit for CW ytterbium fiber lasers ([gaps answer](edison/gaps/answer.md) §2.5).

**How often.** Three Edison literature runs and the manual searches found **no documented back-reflection failure in
aluminum LPBF**, and no published measurement of the power returned into the fiber or onto the mirrors during it
([gaps answer](edison/gaps/answer.md) §4.3). Edison calls LPBF damage reports "remarkably scarce"
([physics answer](edison/physics-failures/answer.md) §3). The documented cases are elsewhere:

- copper LPBF ([Jadhav 2020](https://doi.org/10.1002/mdp2.94), [Colopi 2019](https://doi.org/10.1007/s00170-019-04015-3));
- copper and brass welding and cutting, where nLIGHT says copper welding "has caused significant damage to other fiber
  lasers" ([Laser Focus World](https://www.laserfocusworld.com/industrial-laser-solutions/article/14216489/fiber-laser-allows-processing-of-highly-reflective-materials),
  read through search excerpts).

The closest documented analog to this machine is aluminum welding with a 300 W single-mode fiber laser. There, Tu and
Paleocrassas fitted an optical isolator to keep the reflected light off the collimator. It widened the beam from 5 to
7 mm and raised M² from 1.08 to 1.15 ([Tu 2010](https://doi.org/10.5772/9857)). In laser metal deposition of AlSi10Mg,
the reflected-laser photodiode needed a hundredth of the gain of the other channels
([Li 2021](https://doi.org/10.3390/cryst11060589)).

Welding and cutting use multi-kW on solid, smooth metal. LPBF of aluminum runs at hundreds of watts on powder, which
returns little (§1.4). Commercial machines print AlSi10Mg routinely
([Baroutaji 2023](https://doi.org/10.3390/ma16010430), EOS M 290).

The exposed cases on a research machine are the ones LPBF normally avoids: bare plates, single tracks and focus tests.

## 3. What the makers say

| Laser (lasers.py rows) | Published protection | Published returned-power limit | Checking a used unit |
|---|---|---|---|
| IPG YLR-300-AC (L1v1, L1v2), YLR-200-AC (L1v3), YLR-500-AC (L1c, L1e) | The datasheets don't mention reflection ([YLR datasheet](https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf)). The user guides describe a back-reflection error: emission switches off when "the back reflected power exceeded the preinstalled maximal applicable level", with status bit 3 "High Back Reflection" and reset by RERR ([YLR user guide P21-010078](https://manualedistruzioni.it/ipg/measuring-instrument/ylr-series/user-manual/20cai); [YLR-200-AC guide](https://manualshive.com/en/manual/ipg/ylr-200-ac/2088956)). | None. The "preinstalled" level is not stated. | Ask IPG with the serial number: is the protection fitted, at what level does it trip, and is the collimator rated for returned power? Read STA at power-up: bit 3 should be 0. |
| IPG YLR-200-SM-EOS (L1b), YLR-400-SM-EOS (L1, L1d) | Not on the sheet ([YLR-200-SM-EOS sheet](https://www.artisantg.com/info/IPG_Photonics_YLR_200_SM_EOS_Datasheet_2026310131237.pdf)). The same YLR status interface, bit 3 ([control README](../../../fast-track/control/README.md)). | None. | As above. Built for EOS machines, which print AlSi10Mg. |
| SPI redPOWER QUBE AC 300 / 500 = TRUMPF TruFiber 300 / 500 P compact (L1v4, L1v5) | "Patented back reflection protection" ([QUBE AC sheet](https://lasphotonics.com/wp-content/uploads/2019/06/redPOWER_QUBE-AC-Datasheet.pdf), [QUBE 300 W–2 kW sheet](https://www.laserlabsource.com/files/pdfs/solidstatelasersource_com/1450/SM_S00472_8_redPOWER_QUBE_300W_2kW-1573124261.pdf)). TRUMPF: "a patented technology diverts back-reflections … This protects the laser from damage" ([TruFiber P compact](https://www.trumpf.com/en_US/products/lasers/fiber-laser/trufiber-p-compact/)). Internal photodiodes measure the return ([Keller 2017](https://doi.org/10.1002/latj.201700024), [Richmond 2018](https://doi.org/10.1002/latj.201800027)). The PIPA-Q connector's angled capillary steers returned light out of the connector ([Richmond 2018](https://doi.org/10.1002/latj.201800027), [US 8,213,753](https://patents.google.com/patent/US8213753B2/en)). | None ([TruFiber P compact data sheet](https://www.lasphotonics.com/wp-content/uploads/2022/09/TRUMPF-technical-data-sheet-TruFiber-P-compact.pdf) gives none). | New units carry it as standard. Ask TRUMPF for the limit in writing. |
| SPI redPOWER R4 (L1j, 2009), SP-400C-W HS (L1f, 2010) | Not read: the R4/HS sheet link returns a web page, not the PDF. | Unknown. | Ask TRUMPF (SPI's owner) with the serial number. |
| Raycus RFL-C500AM (L1p8) | "anti-reflection" on the distributor's sheet ([PRC sourcing](../../../fast-track/sourcing/2026-12-11-prc-candidates.md)). | None. | Ask Raycus. |
| Other PRC units (L1p1–L1p7, L1v8, L1v9), IPG YLM-400-AC (L1v6) | Not stated. | None. | Ask the maker. |

Other approaches: nLIGHT's "hardware isolation converts the back-reflected power to heat"
([nLIGHT](https://www.nlight.net/back-reflection-protection)). Its 1 kW laser ran 112 h with 100 % of its power
returned, and made 4,900 copper pierces ([Rivera 2018](https://doi.org/10.1117/12.2292271)). JK Lasers diverts the
return to a dump and shuts down above a limit ([Naeem 2013](https://doi.org/10.1002/latj.201390001)). The Colopi group
picked a 1 kW nLIGHT single-mode laser for copper LPBF because it is "robust against back-reflections"
([Colopi 2019](https://doi.org/10.1007/s00170-019-04015-3)). The Edison answers
([physics](edison/physics-failures/answer.md), [protection](edison/protection-mitigations/answer.md),
[gaps](edison/gaps/answer.md) §2.5) found no numeric limit for any named model either.

## 4. Mitigations

| Mitigation | What it buys (this machine) | Cost (*estimates*) | Drawbacks |
|---|---|---|---|
| **Lens axis offset from the plate, scan ≥ r_min from the axis** (in the design) | A level polished plate's return misses the mirrors: < 0.01 W from r 15.1 / 12.1 / 10.2 mm at k 0.58 / 0.72 / 0.86 (E) | none (done) | Sets the field. r_min depends on k, which is measured at S2. |
| **Tilt the plate or the beam a few degrees** | 1.9° on the lens axis clears the mirrors for a flat plate (D). In welding, a 5–10° sideways head tilt was the most effective fix, and a lag angle made it worse (Stellwag 2012, via [fast-track §1.5](../../../fast-track/process/README.md)) | none for the plate; head tilt ±1.05 mm of focus at the plate edges (fast track) | The direction matters: the wrong way brings the retro point into the field (§5.4). No help on lobed or curved surfaces. |
| **Bead-blast plates and blanks** | Specular share → 0 and a near-Lambertian return: 0.026 W core on the axis, 0.04 W at r 16 (G, G2) | a few minutes per plate in a blast cabinet | Clean the blast media off before powder. Changes the first-layer wetting a little. |
| **First layers on powder** (standard LPBF practice) | Powder returns 0.018 W to the core (G) | none | The first-layer parameters still need a single-track study. |
| **Low power on bare plates (50 W first)** | Scales every return: 50 W returns about 43 W, against 342 W (fast-track form, C) | none | The study needs full power in the end, so only blasted plates. |
| **Back-reflection sensor and trip** (IPG STA bit 3; SPI photodiodes) | Stops emission in milliseconds once the internal sensor sees it | in the laser; ftctl polls at 5 Hz | Its threshold isn't published, and it may not see light that lands on the collimator housing. |
| **Free-space Faraday isolator** | Blocks the core return | $5,000–15,000 (*estimate*) | Unpolarized output needs two rotators and two polarizers ([Naeem 2013](https://doi.org/10.1002/latj.201390001)). Loss: a fiber-integrated one at 336 W had under 1.5 dB ([Hochheim 2022](https://doi.org/10.1109/jlt.2021.3133814)). Tu and Paleocrassas fitted one for aluminum with a 300 W single-mode laser; the beam went from 5 to 7 mm and M² from 1.08 to 1.15 ([Tu 2010](https://doi.org/10.5772/9857)). Bulky and heats up. Not needed here if the rest of this table is in place. |
| **Thermocouples on the collimator and head entrance** | Catches the cladding and housing paths that the internal sensor may miss | ~$50 for two type-K and a converter board | Slow (seconds), so it backs up the other measures rather than replacing them. |
| **Beam dump or bare metal where the return lands** | Absorbs a polished plate's return without charring | ~$0: leave the holder and clamp ring bare or blasted | Only matters if a polished plate is ever scanned. |
| **V-coated slide, window tilted or wedged 1–2°** | Ghosts miss the lens nose (§1.5) | $50–300 (*estimate*) | A tilted window shifts the beam slightly (fixed, calibrated out). |
| **ftctl geofence** | Software refuses vectors inside r_min, and tilted jobs that fail the tilt check | code only | Needs k measured. |

## 5. Our design

### 5.1 The ~340 W figure

- **Fast-track §1.5:** 400 W × R 0.90 × T 0.95 = **342 W** back at the lens. The model reproduces it (asserted in
  `return_model.py`).
- **`beam_path.py` section G** (the earlier f = 160 mm design, 500 W): 500 W × 0.9 × 0.98 = 441 W at r = 0
  ([output](../../out/optics/beam_path.md)), which is 353 W at 400 W.

Both sit inside the model's 309–357 W at 400 W (R 0.85–0.94, T 0.91–0.95; C). For other powers: 155–179 W at 200 W,
232–268 W at 300 W, 387–446 W at 500 W.

### 5.2 The listing check

The used-laser listings state no back-reflection protection for any unit
([laser and used parts](../../../fast-track/sourcing/2026-12-11-laser-and-used-parts.md)). That finding stands. Neither
do IPG's YLR datasheets. Only SPI/TRUMPF's QUBE sheets and Raycus's RFL-C500AM sheet mention it, and neither gives a
limit (§3).

### 5.3 Which lasers are safest (back reflection only)

| Rank | Rows | Why | Caveats |
|---|---|---|---|
| 1 | **L1v4, L1v5**: SPI redPOWER QUBE AC 300 / 500 (TruFiber P compact), new | The only candidates with maker-documented protection: diverted return plus internal photodiodes. A 300 W unit returns 75 % of the 400 W case. | New SPI backend for ftctl. 1,080 nm. Needs a collimator, which must be cooled and rated for returned power. No published limit. |
| 2 | **L1v1**: IPG YLR-300-AC, new | Same interface and STA bit 3 as L1. Known history. Lower power (232–268 W bound). | Ask IPG to state the protection and its level in the quote. |
| 3 | **L1, L1d, L1b**: IPG YLR-400 / 200-SM-EOS, used | Built for EOS machines that print AlSi10Mg. Affixed collimator. The 200 W unit returns half as much. | Unknown history. Confirm with IPG by serial number. L1d shows no fiber in its photos. |
| 4 | **L1c**: YLR-500-AC, used, and **L1g, L1h, L1i**: YLR-400/500-WC | Same family and alarm. | The HLC-8 or unknown end needs a separate collimator; pick one rated and cooled for return. Cap at 400 W. |
| 5 | **L1j, L1f**: SPI redPOWER R4 / HS (2009–2010) | SPI's line later carried protection. | Not confirmed for these years. Ask TRUMPF. |
| 6 | **L1p1–L1p8, L1v8, L1v9, L1v6** | Raycus RFL-C500AM lists "anti-reflection". | No limits from any maker. A QBH collimator to choose. |
| 7 | **L1e, L1v2**: as-is imports | Same family as rows 2–4. | Can't be checked before purchase, and no returns. |

Settings that matter more than the model chosen:

- Blasted plates.
- Powder for first layers.
- r ≥ r_min.
- The tilt rules in §5.4.
- 50 W first lines.

With those in place, every laser above sees under 0.05 W into the core from the plate. The melt-pool bound (H) still
allows up to ~2 W.

### 5.4 Design changes

1. **Keep the 30 mm offset along galvo 2 and the r ≥ 16 mm rule.** Re-check it once k is measured at S2:
   r_min = 17.5 mm / (2k) for under 0.01 W on the mirrors, so 15.1 mm at k 0.58 (E). If the head is ever turned so
   the offset lies along galvo 1 (k ~0.48), r_min becomes 18.1 mm (E2).
2. **Tilted focus-ladder plate:** tilt it about the Y axis (normal leaning along ±x), or with its normal leaning
   *away from* the lens axis (+y), or by ≥ 15°. Never tilt it 10° toward the axis (F2).

   General rule, for every scanned point and every k in 0.48–0.86:
   |k·r⃗/F + τ⃗| ≥ 0.035 rad (Δ ≥ 17.5 mm). Here r⃗ is the point's position from the lens axis and τ⃗ the plate
   normal's tilt, pointing the way it leans (§1.2).

   ![A 10° tilted plate over the T3 field: toward the lens axis it brings the retroreflection onto the plate](img/tilted_ladder_plate.png)
3. **3° head tilt** (fast track, fallback): only in the direction that makes the minimum chief ray 4.4–4.9°, as the
   fast-track text implies. Write the direction into the procedure and check it with the guide beam. The other sign
   puts 302 W into the core at k 0.86 (F1).
4. **Plates and blanks are bead-blasted** (matte, with no mirror image of a lamp). Polished and as-machined or ground
   faces are both out (G2).
5. **Collimator:** affixed IPG collimator, or for QBH/HLC-8 units one rated and cooled for returned power, as IPG's
   guide asks.
6. **Slide and window:** V-coated slide, and the slide or window tilted or wedged 1–2° so ghosts miss the lens nose.
7. **Parts where a polished plate's return would land** (cover-slide holder, clamp ring, top plate): no polymers.
   Blasted aluminum scatters a parked return at low irradiance. Black anodize, which the fast track suggests, absorbs
   most of it, and its dye can char at ~13 kW/cm² (*estimate*). Either is fine if no polished plate is ever scanned.

### 5.5 Startup procedure: first light, single tracks, first layers

1. **Before or at delivery,** ask the maker with the serial number:
   - Is back-reflection protection fitted?
   - At what returned power does it trip?
   - Is the collimator rated for returned power?

   Keep the answer with the laser's records.
2. **At every power-up,** read STA and log it. Don't arm with bit 3 set.
3. **Measure k** at S2 with 50 W marks on a blasted or anodized plate. Mark the same points with the plate at two
   heights a few mm apart: the shift divided by the height change is the chief ray's angle u, and k = u·F/r. Then set
   the geofence radius from §5.4 (1).
4. **Rung 1:**
   - 50 W lines on a blasted plate, as planned;
   - watch STA bit 3 and the collimator thermocouple;
   - then ramp.

   A 50 W line returns about 43 W even in the worst geometry (C).
5. **Focus ladders:** on a blasted plate, with the tilt direction from §5.4 (2). Put them on the back half of the
   plate margin, as fast-track §1.5 says.
6. **Single tracks:** preferably on one spread powder layer over a blasted plate. On a bare blasted plate is
   acceptable: 0.04 W to the core at the nearest point (G2), plus up to ~2 W from the melt pool (H). Never on
   polished, lapped or as-machined plates.
7. **First layers:** always on powder.
8. **No parked beams above 50 W on bare-plate jobs.** A parked return heats whatever it lands on: up to about
   13 kW/cm² on the slide holder from a polished plate (*estimate*).
9. **If bit 3 ever trips:** stop, note the plate, the position and the power, and work out the geometry with
   `return_model.py` before resetting (RERR). Don't reach for the head tilt until its direction is checked.

### 5.6 Interlocks

- **Keep** ftctl's stop on STA bit 3 and on Error/Ready low, polled at 5 Hz while scanning
  ([control README](../../../fast-track/control/README.md)).
- **Add** a pre-arm check that bit 3 is 0.
- **Add** two thermocouples, on the collimator body and at the head entrance. Trip at +10 K over the run's starting
  value. *Estimate*: 150 W absorbed in a 100 g aluminum housing heats it about 1.7 K/s, so it trips in about 6 s.
- **Add** an ftctl geofence that refuses vectors within r_min of the lens axis. For jobs flagged as tilted, it
  checks |k·r⃗/F + τ⃗| ≥ 0.035 rad over the job's vectors, for k 0.48–0.86.
- **Add** a refusal of zero-length vectors or dwells over 10 ms above 50 W on bare-plate jobs.

## 6. The model and its limits

[`return_model.py`](return_model.py) uses Gaussian beams in the fast-track's optics. It imports
`fast-track/process/optics.py` for the lens, head, spot and Rayleigh length. Run it with
`python desktop-lpbf/analysis/optics/back-reflection/return_model.py`. It writes [`out/return_model.md`](out/return_model.md),
[`out/return_model.json`](out/return_model.json) and the three figures in [`img/`](img/). It asserts the closed forms,
the fast-track's 342 W, and the curved-pool overlap against a direct 2D integral.

Limits:

- **Estimates in the inputs:** the collimator's clear aperture and focal length; the fiber's cladding NA; the
  ground-plate slopes (G2); the pool curvature (H); the diffuse reflectances of blasted and anodized plates.
- **Openings taken coaxial and circular.** Real mirrors are elliptical, and a return that misses them lands somewhere
  in the head that the model doesn't track.
- **What happens inside the laser is not modeled.** The model stops at the fiber end, because no maker publishes how
  much its stripper, sensor or pump combiner can take.
- **The melt-pool numbers are an upper bound** with the beam on the pool's apex. Keyhole-mode scattering is described
  from the literature, not modeled.
- **k is not published for the LINOS lens.** The model brackets it with 0.48–0.86, and S2 measures it.

## 7. Files

- [`return_model.py`](return_model.py): the model. Results are in [`out/`](out/).
- [`img/tilt_on_axis.png`](img/tilt_on_axis.png): where the return lands against plate tilt on the lens axis.
- [`img/tilted_ladder_plate.png`](img/tilted_ladder_plate.png): a 10° tilted plate over the T3 field, toward and away
  from the lens axis.
- [`img/surface_finish_16mm.png`](img/surface_finish_16mm.png): polished, ground, blasted, powder and the melt pool at
  the plate's nearest scanned point.
- [`edison/`](edison/): the Edison literature runs. Each holds its query, answer, references and the full trajectory:
  - `physics-failures/`: reflectance, the cat's eye, coupling, documented failures;
  - `protection-mitigations/`: maker protection and mitigations;
  - `gaps/`: liquid-Al reflectance, damage thresholds, Al-specific accounts.

  [`edison/run.py`](edison/run.py) submits and fetches them.

## 8. Sources

Literature (most found through the three Edison runs; each claim was checked against the answer text that cites it):

1. Boley, Khairallah, Rubenchik, Calculation of laser absorption by metal powders in AM, Appl. Opt. 54:2477 (2015). [doi:10.1364/ao.54.002477](https://doi.org/10.1364/ao.54.002477)
2. Brandau et al., Absorbance study of powder conditions for laser AM, Mater. Des. 216:110591 (2022). [doi:10.1016/j.matdes.2022.110591](https://doi.org/10.1016/j.matdes.2022.110591)
3. King et al., LPBF of metals: physics, computational and materials challenges, CRC (2017). [doi:10.1201/9781315119106-26](https://doi.org/10.1201/9781315119106-26)
4. Sonawane, Structural aluminum alloy processed by L-PBF (thesis, 2021). [doi:10.70675/b76c3001z60daz4747zb50bzf30f70232dcd](https://doi.org/10.70675/b76c3001z60daz4747zb50bzf30f70232dcd)
5. Trapp, Rubenchik, Guss, Matthews, In situ absorptivity of metallic powders during LPBF, Appl. Mater. Today 9:341 (2017). [doi:10.1016/j.apmt.2017.08.006](https://doi.org/10.1016/j.apmt.2017.08.006)
6. Leis, Weber, Graf, Absorptance during LPBF of AlSi10Mg, Procedia CIRP 94:173 (2020). [doi:10.1016/j.procir.2020.09.033](https://doi.org/10.1016/j.procir.2020.09.033)
7. Simonds et al., Absorption and melt pool dynamics for laser melting of bare aluminum plate (AM-Bench 2022), IMMI (2024). [doi:10.1007/s40192-023-00336-0](https://doi.org/10.1007/s40192-023-00336-0)
8. Zhao et al., Laser melting modes in metal powder bed fusion, Rev. Mod. Phys. 94:045002 (2022). [doi:10.1103/revmodphys.94.045002](https://doi.org/10.1103/revmodphys.94.045002)
9. Lane et al., Transient laser energy absorption and co-axial melt pool monitoring, Addit. Manuf. 36:101504 (2020). [doi:10.1016/j.addma.2020.101504](https://doi.org/10.1016/j.addma.2020.101504)
10. Rivera et al. (nLIGHT), Next-generation fiber lasers enabled by high-performance components, Proc. SPIE 10513 (2018). [doi:10.1117/12.2292271](https://doi.org/10.1117/12.2292271)
11. Naeem, Laser processing of reflective materials, Laser Technik Journal 10:18 (2013). [doi:10.1002/latj.201390001](https://doi.org/10.1002/latj.201390001)
12. Petring, Nazery Goneghany, Copper welding with multi-kW lasers at 1 µm, Phys. Procedia 12:95 (2011). [doi:10.1016/j.phpro.2011.03.013](https://doi.org/10.1016/j.phpro.2011.03.013)
13. Keller, Processing of highly reflective materials, Laser Technik Journal 14:30 (2017). [doi:10.1002/latj.201700024](https://doi.org/10.1002/latj.201700024)
14. Richmond, Integrated pierce detection in fiber lasers (2018). [doi:10.1002/latj.201800027](https://doi.org/10.1002/latj.201800027)
15. Hochheim et al., Single-frequency 336 W spliceless all-fiber amplifier, J. Lightwave Technol. (2022). [doi:10.1109/jlt.2021.3133814](https://doi.org/10.1109/jlt.2021.3133814)
16. Eriksson, Powell, Kaplan, Guidelines for hybrid laser arc welding with fiber lasers, Phys. Procedia 41:119 (2013). [doi:10.1016/j.phpro.2013.03.059](https://doi.org/10.1016/j.phpro.2013.03.059)
17. Colopi et al., Processing pure Cu via SLM with a high-power single-mode fiber laser, IJAMT 104:2473 (2019). [doi:10.1007/s00170-019-04015-3](https://doi.org/10.1007/s00170-019-04015-3)
18. Jadhav et al., SLM parts from surface-oxidized copper powder, Mater. Design Process. Commun. (2020). [doi:10.1002/mdp2.94](https://doi.org/10.1002/mdp2.94)
19. Jadhav, Vanmeensel, SLM of copper and copper alloys: issues and remedies (2019). [doi:10.13140/rg.2.2.23795.55848](https://doi.org/10.13140/rg.2.2.23795.55848)
20. Sinico et al., Powder size distribution and printability of pure copper for SLM (2019). [doi:10.26153/tsw/17303](https://doi.org/10.26153/tsw/17303)
21. Grantham et al., Optical design and initial results from NIST's AMMT/TEMPS facility, Proc. SPIE 9738:97380S (2016). [doi:10.1117/12.2214246](https://doi.org/10.1117/12.2214246)
22. Baroutaji et al., AlSi10Mg on an EOS M 290 at 100 and 1,000 ppm O₂, Materials 16:430 (2023). [doi:10.3390/ma16010430](https://doi.org/10.3390/ma16010430)
23. Bennett, Porteus, Relation between surface roughness and specular reflectance at normal incidence, JOSA 51:123 (1961). [doi:10.1364/JOSA.51.000123](https://doi.org/10.1364/JOSA.51.000123)
24. Rubenchik et al., Temperature-dependent 780-nm laser absorption by engineering grade aluminum, titanium and steel alloy surfaces, Opt. Eng. 53:122506 (2014). [doi:10.1117/1.oe.53.12.122506](https://doi.org/10.1117/1.oe.53.12.122506)
25. Allen, Fleming, Krause, Fraser, Simultaneous high-speed keyhole depth and absorptance measurements in laser spot welding of dissimilar metals, Procedia CIRP 111:5 (2022). [doi:10.1016/j.procir.2022.08.041](https://doi.org/10.1016/j.procir.2022.08.041)
26. Tu, Paleocrassas, Low speed laser welding of aluminium alloys using single-mode fiber lasers (2010). [doi:10.5772/9857](https://doi.org/10.5772/9857)
27. Li, Wang, Huang, Analysis of in situ optical signals during laser metal deposition of aluminum alloys, Crystals 11:589 (2021). [doi:10.3390/cryst11060589](https://doi.org/10.3390/cryst11060589)
28. Shuto et al., Simulation of fiber fuse phenomenon in single-mode optical fibers (2015). [doi:10.5772/58959](https://doi.org/10.5772/58959)
29. Todoroki, Fiber fuse propagation behavior (2012). [doi:10.5772/26390](https://doi.org/10.5772/26390)
30. Tian et al., On the initiation of fiber fuse damage in high-power ytterbium-doped fiber lasers, Photonics Res. (2022). [doi:10.1364/prj.465896](https://doi.org/10.1364/prj.465896)
31. Bai et al., Thermal distribution and waveform evolution in a pulsed ytterbium-doped fiber amplifier with external feedback, Photonics 10:437 (2023). [doi:10.3390/photonics10040437](https://doi.org/10.3390/photonics10040437)
32. Negres et al., 1077-nm, CW mirror thin film damage competition, Proc. SPIE (2022). [doi:10.1117/12.2641371](https://doi.org/10.1117/12.2641371)
33. Stellwag, Fiber laser welding of 304 stainless steel and the effects of various parameters on materials coupling and back-reflection (thesis, 2012). No link found. Cited through [this repo's Edison review](../../../edison/ft-round2-review/answer.md) §1.

Makers and patents:

34. IPG YLR series data sheet. [cdn.ipgphotonics.com](https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf)
35. IPG YLR user guide P21-010078 rev. A (mirror). [manualedistruzioni.it](https://manualedistruzioni.it/ipg/measuring-instrument/ylr-series/user-manual/20cai)
36. IPG YLR-200-AC user guide (mirror; behind a bot check, so read through search excerpts). [manualshive.com](https://manualshive.com/en/manual/ipg/ylr-200-ac/2088956)
37. IPG YLR-200-SM-EOS data sheet. [artisantg.com](https://www.artisantg.com/info/IPG_Photonics_YLR_200_SM_EOS_Datasheet_2026310131237.pdf)
38. SPI redPOWER QUBE AC data sheet. [lasphotonics.com](https://lasphotonics.com/wp-content/uploads/2019/06/redPOWER_QUBE-AC-Datasheet.pdf)
39. SPI redPOWER QUBE 300 W–2 kW data sheet. [laserlabsource.com](https://www.laserlabsource.com/files/pdfs/solidstatelasersource_com/1450/SM_S00472_8_redPOWER_QUBE_300W_2kW-1573124261.pdf)
40. TRUMPF TruFiber P compact. [trumpf.com](https://www.trumpf.com/en_US/products/lasers/fiber-laser/trufiber-p-compact/); [technical data sheet](https://www.lasphotonics.com/wp-content/uploads/2022/09/TRUMPF-technical-data-sheet-TruFiber-P-compact.pdf)
41. nLIGHT, Back-reflection protection. [nlight.net](https://www.nlight.net/back-reflection-protection)
42. Laser Focus World, Fiber laser allows processing of highly reflective materials (read through search excerpts). [laserfocusworld.com](https://www.laserfocusworld.com/industrial-laser-solutions/article/14216489/fiber-laser-allows-processing-of-highly-reflective-materials)
43. US 7,839,902, Fibre laser system (SPI, now TRUMPF Laser UK). [Google Patents](https://patents.google.com/patent/US7839902B2/en)
44. US 8,213,753, System for delivering the output from an optical fibre (SPI): cladding-mode stripper and angled capillary. [Google Patents](https://patents.google.com/patent/US8213753B2/en)
45. US 7,764,723, High brightness laser module (IPG). [Google Patents](https://patents.google.com/patent/US7764723B2/en)
46. US 10,310,201, Back-reflection protection and monitoring in fiber and fiber-delivered lasers (nLIGHT). [Google Patents](https://patents.google.com/patent/US10310201)

This repo: fast-track [process README §1.5](../../../fast-track/process/README.md) and
[ft1t3-optics.md](../../../fast-track/process/out/ft1t3-optics.md);
[`beam_path.py`](../beam_path.py); [telecentricity.md](../../../pareto/process/out/telecentricity.md);
[control README](../../../fast-track/control/README.md);
[lasers.py](../../../fast-track/analysis/configurations/lasers.py); the sourcing notes
([used units](../../../fast-track/sourcing/2026-12-11-laser-and-used-parts.md),
[PRC](../../../fast-track/sourcing/2026-12-11-prc-candidates.md),
[120 V](../../../fast-track/sourcing/2026-12-11-120v-lasers.md)).

## 9. Done and not done

**Done**

- A return model ([`return_model.py`](return_model.py)) covering:
  - the on-axis bound for 200–500 W;
  - tilt;
  - the level plate over the T3 field, split into core, cladding, collimator housing and mirrors;
  - leveling errors and the head tilt in both directions;
  - tilted ladder plates in four orientations;
  - surface finish (specular, diffuse, and lobed ground plates);
  - the curved melt pool, with a numerical check;
  - the fiber end.
- Checks of the 342 W figure (it stands, within 309–357 W) and of the listing finding (it stands).
- Three new hazards in the current plan: the tilted ladder plate's direction, the head tilt's sign, and as-machined
  plates. Plus the cladding and collimator-housing paths that the core-only line missed.
- A correction to the fast-track's melt-pool row.
- A maker table for IPG, SPI/TRUMPF, Raycus and the other PRC units, and a laser ranking over the lasers.py rows.
- Design, startup-procedure and interlock changes, including how to run single tracks and first layers.
- Three Edison literature runs (fetched and committed): physics and failures, protection and mitigations, and the
  gaps (temperature and liquid reflectance, damage thresholds, Al-specific accounts). Plus manual searches of maker
  sheets, manuals and patents.

**Not done**

- **No returned-power limit from any maker.** None is published, so this needs IPG (serial numbers for L1, L1b, L1d)
  and TRUMPF to answer. No message was sent.
- **Two blocked pages stayed blocked through the Pi tunnel.** ManualsHive (IPG's YLR-200-AC guide) served its Anubis
  proof-of-work check there too, and DirectIndustry (a TRUMPF data sheet) its Cloudflare check (HTTP 403). Both stopped
  there, as instructed. The manuals.online SPI QUBE manual no longer exists. So the IPG guide was read only through
  search excerpts, and the SPI PIPA-Q manual section was not read. The TRUMPF sheet was read from another copy.
- **Not read:** the SPI redPOWER R4/HS data sheet (the link returns a web page), and the Stellwag thesis itself.
- **Liquid-aluminum reflectance at 1.07 µm was not found as a measurement.** The README uses a Drude estimate. No CW
  damage data were found for f-theta lenses, windows or collimators, and no measurement of the power returned in
  aluminum LPBF.
- **No measurements.** k, the slope of our plates, the collimator's real aperture, and the laser's response are all
  for S2 to measure. Nothing in `ftctl` or the CAD was changed here; the changes above are recommendations for those
  owners.
