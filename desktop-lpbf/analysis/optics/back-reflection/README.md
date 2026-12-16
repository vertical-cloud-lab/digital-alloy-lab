# Can aluminum's reflection damage the laser or the optics?

Issue [#451](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/451). When the beam hits shiny aluminum,
light can come back up the beam path into the fiber laser, its collimator, the scan head, the f-theta lens and the
windows. This folder works out how much comes back on this machine, what it can damage, how real the risk is, and what
protects against it.

Everything here is for the fast-track machine at 400 W unless stated: the LINOS F-Theta-Ronar f = 254.4 mm, the SCANLAB
hurrySCAN 25, IPG's affixed 5 mm collimator, and the lens axis 30 mm in front of the plate, with nothing scanned within
16 mm of it (FT-1T3). Every number has a source link, comes from [`return_model.py`](return_model.py) (sections C–I,
results in [`out/return_model.md`](out/return_model.md)), or is labeled *estimate*.

**Second study (December 2026, [§10](#10-second-study-december-2026-the-whole-beam-path-the-melt-pool-and-stray-light)).**
A ray trace of the whole beam path, the melt pool, the keyhole, stray light in the box and the window ghosts:

- **Worst cases left at 400 W, with every change made** (including the planned V-coated slide, which passes about
  6.6 % more light each way, so 13.5 % more on every return): the melt pool gives 4.65 W into the fiber core and 18 W into the cladding at the worst
  point. A rippled pool gives the same core return within the noise, and up to 23 W into the cladding (ripples
  are estimates). A moving keyhole gives 0.6 / 3.9 W, a blasted plate 0.06 / 0.8 W, and powder 0.02 / 0.35 W.
  Before the changes, the worst was a parked keyhole at 150 W. Tilting the head 1° the right way (proposed), turned
  about the bed rather than its seat, brings the pool to 1.3 W into the core and 9.2 W into the cladding (up to 2.4 W
  and 13 W rippled); 3° brings it to 1.4 W (1.6 W rippled) and 6.7 W (up to 15 W rippled). Tilted the wrong way, 1°
  returns 12 W into the core and 3° 188–313 W, so 1° is the proposal (§10.4). The design search, re-run with both
  tilts, ranks 1° above 3° once a sign error is counted, behind only the level head (§10.8). A window wedged 2° acts
  like a 0.5° tilt, and its ghosts stay as they are.
- **Made:**
  - in `ftctl`: a 15 mm keep-out about the lens axis, a 100 mm/s speed floor, hatch turned toward the axis by
    default, ladders marked toward the axis, and no arming with STA bit 3 set;
  - glass-bead-blasted substrates with a slope criterion;
  - a bare beam tube;
  - the focus-ladder and head-tilt rules in the fast-track README;
  - the box's heat budget now counts the reflected light (another 54–95 W averaged over a layer). If all of it
    heats the box air, the air reaches 44 °C with the fan, 1 K under `ftctl`'s 45 °C hold (an upper bound).
- **Proposed:**
  - a 1° head tilt, turned about the bed (a shim, and the head moved back 6 mm), once its sign and pivot are checked;
  - thermocouples and a return photodiode;
  - a return ring under the collimator, to take the light that now lands on its housing;
  - asking IPG for its core and cladding return limits.
- **It corrects §1–§9 in seven places:**
  - the melt pool returns up to 29 W into the core when scanned outward, not 0.2–2 W;
  - tilting the slide doesn't help, while the V-coat does;
  - a parked beam's keyhole is a 150 W cat's eye;
  - a polished ladder plate tilted 10° toward the axis returns 217–225 W, not 320–330 W (the rule stands);
  - a ladder plate tilted 10° sideways still returns 23 W from the melt pool: of the tilts tried, only leaning away
    is safe;
  - the wrong-sign head tilt returns 236–276 W, not 302 W (the rule stands);
  - putting the offset on galvo 1 costs 5–10 mm more gap, not 2 mm.

  Each place is marked below with a note in parentheses that starts with §10 (list in §10.10).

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
     [figure](img/tilted_ladder_plate.png); §10.3: 217–225 W in the full trace). The plan says "a plate tilted 10–15°" without a direction. Tilting about
     the other axis, leaning away from the lens axis, or tilting 15° all avoid it. (§10.3: of the 10° tilts tried on
     the melt pool, only leaning away helped; tilted sideways, the pool still returns 23 W.)
  2. **The fallback 3° head tilt must lean the chief ray further outward.** Tilted the other way, it puts 302 W into
     the core at the nearest point (k 0.86; F1; §10.3: 236–276 W in the full trace. §10.4: a 1° tilt keeps most of
     the gain, and the other way it returns 10 W into the core.)
  3. **The offset must lie along galvo 2.** Along galvo 1, k may be as low as 0.48. The nearest scanned point would
     then have to be 18 mm from the lens axis, not 16 (E2; §10.3: the full trace needs 5–10 mm more gap).
  4. **An as-machined or ground plate is worse here than a polished one.** Its gentle slopes scatter the return into a
     lobe a few degrees wide, and the offset does not escape that lobe. At the 16 mm point this gives about 0.2–2 W
     into the core, 0.5–6 W into the cladding and 4–46 W onto the mirrors (G2; the slope is an *estimate*). Bead
     blasting cuts it to about 0.04 W.

  Even on a blasted plate, the smooth, curved melt pool returns up to about 0.2–2 W into the core in conduction mode
  (H, an *estimate* with the beam on the pool's apex; §10: with the beam on the pool's front wall, up to 29 W when the hatch runs outward
  and 4.1 W when it runs toward the axis). Once a keyhole forms, the return scatters widely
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
  - Add an ftctl geofence around the lens axis (§10: done, with a speed floor and an inward hatch rule).
  - Use a V-coated slide, tilted or wedged 1–2° (§10.6: the tilt only moves the ghost; the V-coat lowers it).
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
[Lane 2020](https://doi.org/10.1016/j.addma.2020.101504)). (§10.4: on this machine the front wall can send it back
into the fiber. Scanned outward, the pool returns up to 29 W into the core, so these are not an upper bound.)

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
be V-coated, tilted or wedged 1–2°, and why the lens-ghost check stays on the S2 list. (§10.6: the tilt moves the
ghost without lowering it; the V-coat cuts it from 567 to 42 kW/cm².)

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
| **V-coated slide, window tilted or wedged 1–2°** | Ghosts miss the lens nose (§1.5; §10.6: the tilt doesn't make them miss, the V-coat lowers them 13×) | $50–300 (*estimate*) | A tilted window shifts the beam slightly (fixed, calibrated out). |
| **ftctl geofence** | Software refuses vectors inside r_min, and tilted jobs that fail the tilt check | code only | Needs k measured. (§10: in `ftctl` as a 15 mm keep-out, with a speed floor and a hatch-direction rule.) |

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

With those in place, every laser above sees under 0.05 W into the core from the plate. The melt-pool estimate (H) still
allows up to ~2 W. (§10.4: 4.1 W with the hatch run toward the lens axis, 29 W if it runs outward.)

### 5.4 Design changes

1. **Keep the 30 mm offset along galvo 2 and the r ≥ 16 mm rule.** Re-check it once k is measured at S2:
   r_min = 17.5 mm / (2k) for under 0.01 W on the mirrors, so 15.1 mm at k 0.58 (E). If the head is ever turned so
   the offset lies along galvo 1 (k ~0.48), r_min becomes 18.1 mm (E2). (§10.3: the full trace gives galvo 1 a
   larger penalty, about 5–10 mm more gap for the same return.)
2. **Tilted focus-ladder plate:** tilt it about the Y axis (normal leaning along ±x), or with its normal leaning
   *away from* the lens axis (+y), or by ≥ 15°. Never tilt it 10° toward the axis (F2). (§10.3: that returns 217–225 W
   in the full trace, not 320–330 W. Of the 10° tilts tried on the melt pool, only leaning away helped; tilted
   sideways, the pool returns 23 W into the core.)

   General rule, for every scanned point and every k in 0.48–0.86:
   |k·r⃗/F + τ⃗| ≥ 0.035 rad (Δ ≥ 17.5 mm). Here r⃗ is the point's position from the lens axis and τ⃗ the plate
   normal's tilt, pointing the way it leans (§1.2).

   ![A 10° tilted plate over the T3 field: toward the lens axis it brings the retroreflection onto the plate](img/tilted_ladder_plate.png)
3. **3° head tilt** (fast track, fallback): only in the direction that makes the minimum chief ray 4.4–4.9°, as the
   fast-track text implies. Write the direction into the procedure and check it with the guide beam. The other sign
   puts 302 W into the core at k 0.86 (F1). (§10.3: the full trace gives 236–276 W at k 0.58–0.86. §10.4: 1° gets
   the pool's core return where 3° does, and its wrong sign costs 10 W; either only if the head turns about the bed,
   not about its seat.)
4. **Plates and blanks are bead-blasted** (matte, with no mirror image of a lamp). Polished and as-machined or ground
   faces are both out (G2).
5. **Collimator:** affixed IPG collimator, or for QBH/HLC-8 units one rated and cooled for returned power, as IPG's
   guide asks.
6. **Slide and window:** V-coated slide, and the slide or window tilted or wedged 1–2° so ghosts miss the lens nose.
   (§10.6: the tilt doesn't make them miss; the V-coat is what lowers them.)
7. **Parts where a polished plate's return would land** (cover-slide holder, clamp ring, top plate): no polymers.
   Blasted aluminum scatters a parked return at low irradiance. Black anodize, which the fast track suggests, absorbs
   most of it, and its dye can char at ~13 kW/cm² (*estimate*). Either is fine if no polished plate is ever scanned.
   (§10.6: the slide's ghost focuses on the beam tube, so the tube is now bare inside.)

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
   polished, lapped or as-machined plates. (§10.4: the pool gives up to 4.1 W with the hatch toward the axis, which
   `ftctl` now does by default.)
7. **First layers:** always on powder.
8. **No parked beams above 50 W on bare-plate jobs.** A parked return heats whatever it lands on: up to about
   13 kW/cm² on the slide holder from a polished plate (*estimate*). (§10.4: a parked beam's keyhole is a cat's eye,
   150 W into the core, so `ftctl` now refuses marks slower than 100 mm/s at any power.)
9. **If bit 3 ever trips:** stop, note the plate, the position and the power, and work out the geometry with
   `return_model.py` before resetting (RERR). Don't reach for the head tilt until its direction is checked.

### 5.6 Interlocks

- **Keep** ftctl's stop on STA bit 3 and on Error/Ready low, polled at 5 Hz while scanning
  ([control README](../../../fast-track/control/README.md)).
- **Add** a pre-arm check that bit 3 is 0. (§10: done.)
- **Add** two thermocouples, on the collimator body and at the head entrance. Trip at +10 K over the run's starting
  value. *Estimate*: 150 W absorbed in a 100 g aluminum housing heats it about 1.7 K/s, so it trips in about 6 s.
- **Add** an ftctl geofence that refuses vectors within r_min of the lens axis. For jobs flagged as tilted, it
  checks |k·r⃗/F + τ⃗| ≥ 0.035 rad over the job's vectors, for k 0.48–0.86. (§10: done as a 15 mm keep-out; the
  tilt check is not in.)
- **Add** a refusal of zero-length vectors or dwells over 10 ms above 50 W on bare-plate jobs. (§10: done as a
  100 mm/s speed floor at every power.)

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
  from the literature, not modeled. (§10.4 models both. With the beam on the pool's front wall the pool returns more,
  up to 29 W, so these are not an upper bound.)
- **k is not published for the LINOS lens.** The model brackets it with 0.48–0.86, and S2 measures it.

## 7. Files

- [`return_model.py`](return_model.py): the model. Results are in [`out/`](out/).
- [`sim/`](sim/README.md): the second study's scripts, with their tables in [`out/`](out/) and figures in [`img/`](img/) (§10.11).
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
  owners. (§10: the second study made several of them.)

## 10. Second study (December 2026): the whole beam path, the melt pool and stray light

Issue [#451](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/451), second request: simulate the
return and the stray light in enough detail to push the safety and damage risks as low as they can go, and turn the
results into design changes. The scripts are in [`sim/`](sim/README.md), their tables in [`out/`](out/) and the
figures in [`img/`](img/). Everything is at 400 W on the T3 plate (the three tensile-bar blanks, which start 16 mm
from the lens axis) with k 0.58–0.86, unless stated. Every return scales with the power, so 200 W halves it. Numbers
come from the scripts named, from a linked source, or are labeled *estimate*.

### 10.1 What was simulated

- **The beam path as a 3D ray tracer** ([`sim/beamline.py`](sim/beamline.py)): the fiber end, the collimator, the
  input fold mirror, the turret, the head's entrance, both galvo mirrors at their drawn positions, the LINOS
  f-theta lens, the cover slide and the window (refracting at their real heights, with their coatings), the plate,
  and back. Positions come from the CAD and the makers' drawings. LINOS doesn't publish the lens's prescription, so
  it is an ideal f-theta lens with the measured working distance, whose telecentricity k is the unknown the first
  study bracketed. The mirrors' outlines, the lens's entrance aperture and the collimator's focal length and aperture
  are *estimates*. "Fiber end" is the first study's conservative bin: every ray through the collimator's Ø10
  aperture.
- **Surfaces** ([`sim/surfaces.py`](sim/surfaces.py)). Smooth and moderately rough surfaces use physical optics
  (Kirchhoff) on height maps under the focused beam:
  - polished (Rq 0.02 µm);
  - surface-ground (Rq 0.3 µm, lay along x or y);
  - face-milled or fly-cut (cusps from a 0.15 mm feed and a 0.8 mm nose radius, 3.5 µm peak to valley);
  - glass-bead blasted (Rq 2 µm, correlation length 10 µm, RMS slope 0.40 rad);
  - the conduction-mode melt pool: a dimple 1–20 µm deep and 40–60 µm wide, lagging 0–40 µm behind the beam
    so the beam rides its front wall, in eight scan directions.

  Into the core, the share is the reversed beam's overlap with the fiber's own mode, by reciprocity. Everywhere else
  the reflected far field is traced back through the whole path by Monte Carlo ([`sim/returns.py`](sim/returns.py)).
  - **The keyhole** is a geometric ray trace: a paraboloid cavity 35–280 µm deep, its axis leaning 0–30° back
    against the scan as the front wall tilts ([Cunningham 2019](https://doi.org/10.1126/science.aav4687)), Fresnel
    reflection at each hit.
  - **The powder** is a particle-resolved ray trace ([`sim/powder.py`](sim/powder.py)): 20–63 µm spheres dropped
    onto a plate, Fresnel aluminum at each hit, after [Boley 2015](https://doi.org/10.1364/ao.54.002477).

  No measured BRDF at 1.07 µm exists for machined or blasted aluminum, and no angular measurement of a melt pool's
  reflection ([Edison, sim-brdf](edison/sim-brdf/answer.md) §1–3), so these surfaces are models. The blast's slope
  and the pool's shape are *estimates*; §10.3 and §10.4 show how the answer moves with them.
- **Where the light lands in the box** ([`sim/run_stray.py`](sim/run_stray.py)): every part between the plate and
  the lens, from the CAD (nozzle, collector, parked hopper, the slide holder, the window's clamp ring and seat, the
  flange and tube, the lens collar and nose, the door with the camera port, the walls). Also the ghosts of the four
  glass faces with their coatings.
- **The rest:**
  - [`sim/run_design.py`](sim/run_design.py): the design search;
  - [`sim/run_sensitivity.py`](sim/run_sensitivity.py): how matte the blast must be, and how the estimates move
    the answer;
  - [`sim/run_cladding.py`](sim/run_cladding.py): cladding, collimator housing and head interior for the
    mechanisms left;
  - [`sim/run_thermal.py`](sim/run_thermal.py): what the absorbed light does to the parts, as *estimates*;
  - [`sim/run_ring.py`](sim/run_ring.py): what a return ring under the collimator would take (rank 17);
  - [`sim/run_pivot.py`](sim/run_pivot.py): a head tilt turned about the bed against one turned about its seat (rank 9);
  - [`sim/figures.py`](sim/figures.py): the figures.
- **Literature:** three new Edison runs ([`edison/sim-brdf/`](edison/sim-brdf/answer.md),
  [`edison/sim-damage/`](edison/sim-damage/answer.md), [`edison/sim-stray/`](edison/sim-stray/answer.md)), each with
  its query, answer, references and trajectory.

### 10.2 The tracer against the first study

| Case | Tracer: core / cladding / collimator housing (W) | First study (W) |
|---|---|---|
| Polished plate on the lens axis, level | 341 / 1.0 / 0.1 | 342 / 0 / 0.1 |
| On the axis, tilted 0.25° | 156 / 180 / 6.9 | 155 / 179 / 7.1 |
| On the axis, tilted 0.5° | 14.8 / 198 / 129 | 14.6 / 199 / 129 |
| On the axis, tilted 1.0° | 0.001 / 0.26 / 342 | 0.001 / 0.24 / 341 |
| Level plate 13 mm from the axis, k 0.58: on the mirrors | 9.4 (333 inside the head beside them) | 6.0 |
| Level plate 16 mm from the axis, k 0.58: on the mirrors | 0.0 | 0.0002 |

The tracer reproduces the first study's closed forms ([`out/returns.json`](out/returns.json) `checks`). At 13 mm, the
plate's front edge, it puts a little more on the mirrors, because it uses their real positions and outlines. In both
studies a polished plate's return there lands inside the head next to the mirrors.

### 10.3 Power into the fiber from the plate

![Watts into the fiber core over the T3 plate for each surface](img/core_map.png)

Worst over the T3 blanks, k 0.58–0.86 ([`out/returns.json`](out/returns.json), [`out/cladding.json`](out/cladding.json);
the bins over the plate's front, where returns are largest):

| Surface | Core (W) | Core in 1 % of spots (W) | Cladding (W) | Collimator housing (W) | Inside the head (W) |
|---|---|---|---|---|---|
| Polished (on the lens axis: 276) | 0.24 | 0.24 | 0.53–0.56 | 1.2–2.1 | 3.3–283 |
| Face-milled, marks along x | 4.1 | 22 | 5.0–6.2 | 22–24 | 42 |
| Face-milled, marks along y | 0.58 | 4.1 | 1.8–2.0 | 7.6–10 | 21–60 |
| Surface-ground, lay along x | 5.9 | 22 | 12–14 | 40–45 | 57–61 |
| Surface-ground, lay along y | 0.00 | 0.007 | | | |
| **Glass-bead blasted** | **0.054** | **0.36** | **0.55–0.72** | **1.7** | **3.2–4.5** |
| Powder layer | 0.016 | 0.031 | 0.31 | 0.86–0.97 | 1.4–1.9 |

- **A machined plate is the worst solid surface on this machine.** Its tool marks are a grating of gentle slopes
  (up to 0.09 rad), which fans the return out to about ±11° across the marks. At the nearest blanks the chief ray's
  angle puts the retro direction only 4–6° from the specular one, inside the fan. Marks running along x, square to
  the offset, put 4 W into the core (22 W in 1 % of spots). Marks along y fan the light sideways and put 0.58 W. A
  polished plate returns less over the blanks (0.24 W), because its mirror beam does clear the fiber, but 276 W on
  the axis.
- **A blasted plate is the best solid surface,** at 1/60–1/80 of a machined plate's return, and close to a powder
  layer's. Its slopes (0.4 rad) spread the return over the hemisphere, and only about the Lambertian share lands on
  the fiber.
- **How matte is matte enough** ([`out/sensitivity.json`](out/sensitivity.json); random surfaces, 32 realizations):

  | Total RMS slope (rad) | Core, worst (W) | Core in 1 % of spots (W) |
  |---|---|---|
  | 0.40 or more (the model's blast, Rq 2 µm and lc 10 µm) | 0.02–0.05 | 0.10–0.39 |
  | 0.20 | 0.21–0.23 | 1.1–2.7 |
  | 0.10 | 0.6–0.8 | 3.3–6.2 |
  | 0.05 | 1.7–1.8 | 7.4–10.5 |

  A light blast that leaves a sheen (slope 0.05–0.1) is no better than a milled face. The drawings ask for an evenly
  matte face with no facing marks left, Ra about 1.5–3 µm. If a profilometer is at hand, they also ask for a profile
  slope Rdq of 0.2 or more, which is a total slope of 0.28 or more.
- **Offset, galvo, height, tilt** (polished unless stated; [`out/returns.json`](out/returns.json)):
  - **The offset.** With the lens axis at the plate's front edge (no gap), a polished plate returns 33 W
    (offset along galvo 2, k 0.58) or 71 W (along galvo 1). At the drawn 13 mm gap it returns 0.24 W, and at
    30 mm 0.006 W. Marks along x keep about 4 W until the gap reaches 30–40 mm, so the offset doesn't protect a
    machined plate. A blasted plate gives 0.05 W at every gap.
  - **Which galvo carries the offset.** Along galvo 1, a polished plate needs a gap about 5–10 mm larger for the
    same return: at k 0.58 it falls to 0.05 W at a 20 mm gap along galvo 2, but only at 25–30 mm along galvo 1
    (0.20 W at 20 mm). This agrees with the first study's E2 that galvo 2 should carry the offset, but the penalty is
    larger than E2's 2 mm (18 mm against 16 mm from the axis).
  - **Plate height ±2 mm:** 218–260 W on the axis, against 276 W at focus. Over the blanks it stays at or below the
    level plate's worst case (0.24 W): 0.04–0.24 W polished, 2.8–3.4 W machined. At one k it can rise a little
    (0.047 → 0.054 W at k 0.86, 2 mm low).
  - **Plate tilt.** Leaning its normal toward the lens axis by 3–5°, a polished plate returns 207–276 W; at 10°,
    0.3 W at k 0.58 and 217–225 W at k 0.72–0.86. Leaning away from the axis, it returns 0.24 W or less at every
    angle, about the level plate's worst case. About the y axis (leaning along ±x) it returns 0.24 W or less,
    and 0.15 W or less at 10°. A blasted plate stays at 0.06 W or less at every tilt. **The melt pool doesn't follow
    the polished plate:** on a ladder plate tilted 10° sideways (normal along +x) it returns 23 W into the core even
    with the hatch rule, against 3.2 W (0.46 W with the rule) leaning away ([`out/design.json`](out/design.json)
    `ladder`). So a tilted ladder plate must lean away from the axis, not sideways.
  - **Head tilt of 3°.** The wrong sign gives 236–276 W; the right sign 0.002 W or less (polished) and 1.8 W
    (marks along x).

### 10.4 The melt pool and the keyhole

![A melt pool's return against the angle between the hatch and straight outward from the lens axis](img/pool_direction.png)

- **The melt pool is a mirror whatever the plate's finish.** Liquid aluminum reflects about 0.88 (Drude
  *estimate*; up to 0.96). The beam rides the pool's front wall, whose normal leans back against the scan direction.
  If the hatch runs outward, away from the lens axis, that lean cancels the chief ray's angle and the wall faces the
  lens. Over the T3 blanks a pool scanned outward returns up to **29 W into the core, 32 W into the cladding and 212 W
  onto the collimator's housing** ([`out/pool_direction.json`](out/pool_direction.json),
  [`out/cladding.json`](out/cladding.json); worst over 40 pool shapes). Within 2–6 mm of the axis it returns up to
  167 W.
- **Hatching toward the axis** (at least 90° from straight outward) brings this to 4.1 W into the core, 16 W into
  the cladding and 58 W onto the housing over the blanks. By radius: 4.1 W at 16–20 mm, 2.2 W at 20–25 mm, 1.2 W at
  25–30 mm, and 0.9 W beyond. What is left comes from a pool centered under the beam (no lag), which is round, so
  the hatch's direction can't move it. Near the axis the rule isn't enough: 57 W at 0–2 mm, 23 W at 6–8 mm, 11.5 W
  at 10–12 mm and 6.7 W at 12–14 mm. Hence the 15 mm keep-out.
- **A parked beam digs a symmetric keyhole, an ideal cat's eye:** 150 W into the core with smooth walls, 1.6–2.4 W
  with rippled ones (0.03 rad, 35–140 µm deep). Once the beam moves and the front wall leans 5° or more, it returns
  0.02–0.55 W into the core and 1.4–3.4 W into the cladding ([`out/pool.json`](out/pool.json),
  [`out/cladding.json`](out/cladding.json)). Hence the speed floor.
- **Much of the pool's light lands inside the scan head.** With the hatch rule, a pool puts up to 258 W beside the
  Y mirror at one point (77 W averaged over the plate's front).
- **With the head tilted 3° the right way**, the same pools return 1.1–1.2 W into the core and 5.9 W into the
  cladding. They put 20 W on the collimator's housing and 32 W inside the head.
- **Most of the tilt's gain comes in its first degree, and a small tilt fails gently**
  ([`sim/run_wedge.py`](sim/run_wedge.py), [`out/wedge.json`](out/wedge.json) `pool`). The sweep below is on the
  ripple study's basis (a 2 mm grid from the blanks' front edge, 30 shapes, 400 rays a point), smooth pools,
  uncoated slide, worst with the hatch rule except where marked: the core over the blanks, the cladding, housing and
  head at `run_cladding.py`'s 60 points over the plate's front. "Lean" is the plate's tilt
  against the optics, or for the wedge the chief ray's extra lean on the bed:

  | Case | Lean (mrad) | Core | Core, any hatch direction | Cladding | Collimator housing | Inside the head |
  |---|---:|---:|---:|---:|---:|---:|
  | Head level | 0 | 4.1 | 29 | 16.6 | 54 | 260 |
  | Head tilted 0.5° the right way | 8.7 | 1.5 | 26 | 10.0 | 47 | 152 |
  | Head tilted 1° the right way | 17.5 | 1.1 | 24 | 9.9 | 34 | 88 |
  | Head tilted 3° the right way | 52 | 0.97 | 9.3 | 6.9 | 18 | 33 |
  | Head tilted 0.5° the wrong way | −8.7 | 4.3 | 69 | 21 | 95 | 277 |
  | Head tilted 1° the wrong way | −17.5 | 10.3 | 82 | 31 | 197 | 275 |
  | Window wedged 2°, thick edge away from the axis | 9.0 | 1.4 | 26 | 10.4 | 45 | 141 |
  | Window wedged 2°, thick edge toward the axis | −9.1 | 4.3 | 80 | 20 | 114 | 278 |

  ![The smooth pool's worst core and cladding watts against the head tilt, with the wedged window and the rippled pools' range](img/tilt_sweep.png)

  - **The tilt must turn about the bed, not about the head's seat.** The tracer turns the optics about the point where
    the lens axis meets the bed, so each bed point keeps its place in the field and its lean grows by the whole tilt.
    A shim alone turns the head about its seat on datum A, about 347 mm above the bed (`beamline.FLANGE_A`, 346.66 mm;
    348.1 in the process README's §5, which also allows a 3–5 mm spacer under the head), so the axis lands 6.05 mm
    nearer the plate at 1° (18.2 mm at 3°). The chief rays fan out from F/k = 296–439 mm above the bed, close to the
    seat, so each bed point's lean changes by only the tilt × (1 − 347 k/F): +0.21 of it at k 0.58, +0.02 at 0.72,
    −0.17 at 0.86 (geometry, to first order; `pivot.json`'s least leans give +0.22, +0.03 and −0.15). Traced that way
    (the core basis below, with the axis moved), the pool returns 3.0 W into the core at 1° and 1.5 W at 3°, against
    1.11 and 1.23 W turned about the bed, and 4.3 W at 1° the wrong way, against 10.3 W
    ([`sim/run_pivot.py`](sim/run_pivot.py), [`out/pivot.json`](out/pivot.json)). So the head must also move back
    toward −y by 6.05 mm at 1° (18.2 mm at 3°), until its axis meets the bed at (0, −30) again. The guide beam checks
    that (§10.8, "The pivot").
  - **1° gets the core where 3° does.** On the basis of the numbers elsewhere in §10 (`design_basis`: the core on
    `run_design.py`'s 1 mm grid with 40 shapes, whose level and 3° rows repeat `design.json`; the rest at
    `run_cladding.py`'s points with 600 rays), 1° gives 1.11 W into the core, 8.1 W into the cladding, 34 W on the
    housing and 86 W inside the head, against 1.23, 5.9, 20 and 32 W at 3° and 4.1, 16, 58 and 258 W level. At
    small tilts the worst point is a round pool (no lag) on the blanks' front edge, which the hatch rule can't
    turn; at 3° it moves elsewhere. The cladding, the housing and the head's interior keep falling all the way
    to 3°.
  - **A small tilt fails gently.** Tilted 1° the wrong way, the pool returns 10 W into the core and 34 W into the
    cladding (`design_basis`), and a polished plate 0.4 W ([`out/returns.json`](out/returns.json) `head_tilt`),
    against 166 W from the pool (`design.json` `head`) and 236–276 W from a polished plate (§10.3) into the core at
    3°. At 0.5° the wrong way the core is about the level head's.
  - **A wedged window acts like a small head tilt.** Wedged 2° with its thick edge away from the lens axis, the glass
    turns the beam by (n − 1) × 2° = 0.9°. The galvos make up the position, so what is left is a lean: every chief ray
    reaches the bed leaning 7.6–10.3 mrad further outward (0.44–0.59°: the means over the blanks at k 0.86–0.58, 9.0
    at k 0.72; [`out/wedge.json`](out/wedge.json) `field`), about what a 0.5° tilt gives. The pool returns 1.4 W,
    against 1.5 W for a 0.5° tilt. Its ghosts don't change (§10.6). Wedged the other way round, it acts as a 0.5° tilt
    the wrong way: 4.35 W into the core and 24 W into the cladding on the design search's basis (§10.8). Where the
    chief rays cross it, its thickness differs from the center's by −0.65 to +0.53 mm (k 0.58–0.86, either way round;
    −0.5 to +0.4 mm at k 0.72; `field`), which moves the focus by −0.20 to +0.17 mm (*estimate*: (1 − 1/n) × that, a
    plate's focal shift, against a 3.9 mm Rayleigh range), and the field calibration takes out the beam's shift. A
    Ø100 wedged window would be a custom part; a 1° shim under the head, with the head moved back 6 mm, is cheaper.
  - **A rippled pool at 1° holds up** ([`out/pool_ripple_tilt1.json`](out/pool_ripple_tilt1.json); the ripple
    table below): 1.1–2.1 W into the core and 7.0–11 W into the cladding over the seven ripples, against 1.1 W and
    9.9 W for the smooth pool on the same basis. The design search now includes 1° (§10.8).
- **A rippled pool** ([`sim/run_pool_ripple.py`](sim/run_pool_ripple.py), [`out/pool_ripple.json`](out/pool_ripple.json)).
  A real pool's surface moves, and Edison found no measurement of its roughness at the 10–60 µm scale that
  matters here, nor of a pool's reflected pattern ([sim-brdf](edison/sim-brdf/answer.md) §3). So the ripples are
  *estimates*: short waves (Rq 0.05–0.4 µm over 15 µm) and long ones (0.5–2 µm over 60 µm, which tilt the whole
  pool at random by 0.7–2.7° RMS an axis). Each core value is the mean over 6 ripples (short) or 48 (long) at each
  bed point, worst over the blanks. Taking the mean as a moving pool's return is an assumption: one frozen ripple
  can put several watts into the core at the one bed point it matches. The cladding, housing and head come from
  the mean far field of the first 12 ripples at `run_cladding.py`'s 60 points over the plate's front (k 0.58 and
  0.86, 400 rays a point), with no standard error. Uncoated slide:

  | Ripple (Rq over correlation length) | Core, any direction | Core, hatch rule (± standard error) | Cladding, hatch rule | Core, rule, head tilted 1° | Cladding, rule, 1° | Core, rule, head tilted 3° | Cladding, rule, 3° |
  |---|---|---|---|---|---|---|---|
  | none (smooth) | 28.8 | 4.1 | 16.6 | 1.11 | 9.9 | 0.97 | 6.9 |
  | 0.05 µm over 15 µm | 24.7 | 3.6 ± 0.9 | 17.6 | 1.08 ± 0.34 | 7.5 | 0.96 ± 0.17 | 6.9 |
  | 0.1 µm over 15 µm | 22.5 | 3.2 ± 1.1 | 12.9 | 1.13 ± 0.32 | 7.5 | 0.88 ± 0.20 | 5.5 |
  | 0.2 µm over 15 µm | 13.7 | 4.6 ± 2.2 | 11.7 | 2.1 ± 0.8 | 8.1 | 0.91 ± 0.28 | 6.1 |
  | 0.4 µm over 15 µm | 6.9 | 2.9 ± 1.2 | 10.2 | 1.5 ± 1.0 | 7.0 | 0.98 ± 0.69 | 4.5 |
  | 0.5 µm over 60 µm | 15.5 | 2.9 ± 0.4 | 13.3 | 1.21 ± 0.12 | 11.0 | 0.67 ± 0.07 | 5.8 |
  | 1 µm over 60 µm | 5.1 | 3.2 ± 1.7 | 19.9 | 1.5 ± 1.1 | 7.0 | 0.42 ± 0.07 | 5.3 |
  | 2 µm over 60 µm | 2.9 | 1.7 ± 0.8 | 12.9 | 1.5 ± 1.2 | 11.1 | 1.4 ± 1.2 | 13.4 |

  The 1° columns are a separate run (`run_pool_ripple.py --tilt1`, [`out/pool_ripple_tilt1.json`](out/pool_ripple_tilt1.json))
  on the same grid, shapes and realizations.

  ![The worst power into the core with the hatch rule for each ripple, head level and tilted 1° and 3°](img/pool_ripple.png)

  - **Ripples don't raise the hatch rule's worst case beyond the noise:** 1.7–4.6 W into the core against the
    smooth pool's 4.1 W. They lower the outward-scan case (29 → 3–25 W). So the rule doesn't depend on the pool
    being a mirror.
  - **The cladding may be less forgiving:** up to 20 W with the rule (17 W smooth), a rise not shown to be beyond
    the noise. With the head tilted 3°, the core stays at 0.4–1.4 W in every case, but a very rough pool (2 µm over
    60 µm) puts 13 W into the cladding (7 W smooth), a doubling that is probably real.
  - **At 1° the ripple moves neither the core nor the cladding beyond the noise.** The core stays at 1.1–2.1 W; the
    2.1 W, at 0.2 µm over 15 µm, has a standard error of 0.8 W, so it sits 1.4 standard errors above the smooth pool's
    1.1 W. The cladding stays at 7.0–11 W against 9.9 W smooth, and the roughest pool, which doubles the cladding at
    3°, gives 11 W at 1°. So with a rippled pool the two tilts end up about level: their worst cores (1.4 W at 3°, 2.1
    W at 1°) lie within the noise of each other, and the roughest pool takes 3°'s cladding to 13 W against 11 W at 1°.
    The smooth row's 9.9 W against `design_basis`'s 8.1 W is the same 60 points, with 30 pool shapes at 400 rays a
    point against 40 shapes at 600, so the cladding columns carry ray-sampling and shape-set differences of about that
    size (the smooth rows' cladding, housing and head differ from `run_cladding.py`'s basis by −11 to +23 %).
  - **A first pass with 6 samples of the long waves gave about 9 W with the rule. That was sampling noise.** With
    long waves each sample is one random tilt of the whole pool, and one sample in six can put several watts into
    the core at whichever bed point it happens to match. With 48 samples the noise shrinks, though the worst points'
    standard errors stay large (1.7 W on 3.2 W). The worst over about 1,100 bed points of a noisy mean sits high by
    a few standard errors, so the rippled rows lean high.
  - This run's smooth row differs a little from the numbers above. Its head-tilted core (0.97 W against 1.1–1.2 W)
    uses a 2 mm grid and 30 shapes, against `run_design.py`'s 1 mm grid and 40. Its cladding (16.6 W against 16 W)
    is at the same 60 points as `run_cladding.py`'s, with 30 shapes at 400 rays a point against 40 at 600, so that
    gap is ray sampling and the shape set.

### 10.5 Where the rest of the light lands

![Mean watts on each part over the T3 blanks, for four surfaces](img/stray_parts.png)

![Scattered light on the slide holder's and door's undersides](img/stray_map.png)

Mean watts on each part over the T3 blanks, k 0.58 ([`out/stray.json`](out/stray.json)). The melt pool here is a
2 µm dimple scanned toward the axis:

| Part | Polished | Machined (x) | Blasted | Powder | Melt pool |
|---|---|---|---|---|---|
| Door underside (painted steel) | 70 | 96 | 116 | 75 | 87 |
| Box walls | 0 | 0.07 | 40 | 43 | 0 |
| Slide holder underside (6061) | 94 | 68 | 22 | 11 | 89 |
| Slide holder bore | 8.8 | 10 | 6.4 | 3.5 | 11 |
| Flange and beam tube (6061) | 58 | 46 | 18 | 8.4 | 60 |
| Window clamp ring and seat (6061, FKM O-rings) | 27 | 20 | 6.2 | 3.0 | 25 |
| Lens nose | 44 | 20 | 3.1 | 1.3 | 26 |
| Lens collar (6061) | 14 | 8.7 | 1.9 | 0.8 | 11 |
| Into the lens | 7.8 | 15 | 4.0 | 1.8 | 3.6 |
| Exhaust collector, slot nozzle (6061 on PEEK) | 0 | 0.13 | 8–14 | 10–12 | 0 |
| Parked hopper (304) | 0.03 | 4.1 | 12 | 8.3 | 1.8 |
| Camera window (FESH1000 short-pass behind it) | 0 | 0.03 | 0.6 | 0.45 | 0 |
| **All the light the plate reflects** | 323 | 287 | 251 | 179 | 316 |
| Most on one part, at the worst bed point | 323 | 274 | 145 (the door) | 84 | 316 |
| Peak in any 4 mm cell (W/cm²) | 1,930 | 120 | 6 | 3 | 280 |

- **A polished plate's mirror beam walks over the holder, the clamp ring, the tube and the lens nose,** up to 320 W
  on one part at one point. A blasted plate spreads its light, nearly half of it (116 of 251 W) onto the door, at 6 W/cm² at most.
- **Part temperatures** ([`out/thermal.json`](out/thermal.json); all *estimates*). Inputs: absorptance 0.05–0.15 for
  bare 6061, 0.85 for black anodize, 0.5–0.9 for the box's paint; textbook steady-state upper bounds.
  - **With a blasted plate**, no aluminum part absorbs more than 3.3 W while the laser is on. A parked hot spot
    would rise under 0.1 K.
  - **The melt pool's return** puts 4.5–13 W into the slide holder while lasing, and a parked spot would rise 1–3 K.
    If the lens nose is black anodized, as lens barrels usually are, it absorbs about 22 W while lasing (8.5 W
    averaged over a layer).
  - **The FKM O-rings' clamp ring** absorbs 0.3–0.9 W (blasted plate) or 1.3–3.8 W (pool). FKM's service limit is
    204 °C (Grethlein 2004, via [Edison sim-damage](edison/sim-damage/answer.md) §3.1).
- **The O₂ analyzer** (Alpha Omega Series 3000) sits outside the box and samples through a line, so it sees no laser
  light.
- **No 3D-printed part sits inside the box** in the current CAD. The camera and light ports are black-anodized 6061
  (MK-19b, MK-21a). The planned doser line's printed flights run inside a stainless sleeve.
- **The camera's Ø23 port** gets 0.6 W from a blasted plate (3 W/cm² at most), and its FESH1000 short-pass filter
  blocks 1,070 nm (OD > 4 from 1,013 to 1,500 nm,
  [Thorlabs](https://www.thorlabs.com/hard-coated-edgepass-filters?pn=FESH1000), as read for
  [`optics_bom.py`](../optics_bom.py)). Keep the filter in. The only damage figure found for a silicon camera at 1,070 nm is 0.4 W/cm² for
  0.5 ms ([Westgate 2022](https://doi.org/10.3390/s22072526), a secondary report). No CW figure exists for the
  IMX477.
- **The box's heat budget left out the reflected light.** The fast-track README counted the laser heat the plate
  absorbs: 46–91 W averaged over a layer. The light the plate reflects is absorbed in the box too, about 90 % of it
  from a blasted plate or powder. That adds another **55–96 W averaged over a layer**, nearly half of it on the door, where
  it warms the door 9–33 K (painted steel sheet, natural convection on both faces, *estimate*).
  [`fast_track.py`](../../../fast-track/fast_track.py) `heat()` now adds it (54–95 W with its unrounded duty). If
  all of it heated the box air, the air would rise 18–19 K with the fan, to 44 °C: 1 K under `ftctl`'s 45 °C hold
  between layers and 6 K under the stages' 50 °C rating (61–63 K in still air). That is an upper bound: the door and
  walls shed part of what they absorb straight to the room, so the real rise lies between it and the 9–14 K
  (39 °C) without the reflected light. The thermal FEA, the purge CFD and the doser-line budget used 39 °C and were
  not re-run. In the FEA the recoater stage takes the box air's temperature (37 °C, 39 °C peak, with the fan;
  [`thermal.md`](../../../fast-track/analysis/out/fea/thermal.md)), so the upper bound's 5 K would put it near 42 °C (44 °C peak), still
  under its 50 °C rating, and the gland O-rings' 42–77 °C near 47–82 °C (*estimates*: the FEA's results shifted by
  the box air's rise, not re-run). Log the box thermocouple in the first builds.

### 10.6 Ghosts of the window stack

The forward beam reflects off each glass face and focuses at the mirror image of the plate's focus, above the
stack ([`out/stray.json`](out/stray.json) `ghosts`; [`out/thermal.json`](out/thermal.json) for the parked rise, an
upper bound):

| Face | Ghost power | Worst irradiance where it lands | Lands on | Parked rise, bare 6061 / black anodize |
|---|---|---|---|---|
| Uncoated slide (3.37 % a face), upper face | 12.9 W | 567 kW/cm² | beam tube (42 % of field points), lens nose (35 %), into the lens (13 %), collar (11 %) | +120 K / +690 K |
| V-coated slide (0.25 % a face) | 0.96 W | 42 kW/cm² | same as the uncoated slide | +9 K / +51 K |
| Window, NIR II (≤ 1 % a face), lower face | 3.9 W | 50 kW/cm² | lens nose (42 %), tube (27 %), into the lens (19 %), collar (13 %) | +20 K / +110 K |
| Window, upper face | 3.9 W | 9.5 kW/cm² | lens nose (44 %), tube (25 %), into the lens (19 %), collar (12 %) | |

- **An uncoated slide's ghost is a 13 W beam focused to a spot about 76 µm across,** the power of a small marking
  laser. It
  would mark an anodized lens nose or tube. Hence the bare tube (MK-10a/b, changed here) and the V-coated slide.
- **Tilting the slide 2° either way, or the slide 2° and the window 1°, moves the ghost without lowering it:**
  562–567 kW/cm² uncoated, 42 kW/cm² V-coated, 50–65 kW/cm² from the window. This corrects §4 and §5.4 (6).
- **A wedged window does the same** ([`sim/run_wedge.py`](sim/run_wedge.py), [`out/wedge.json`](out/wedge.json)
  `ghosts`, each ghost's chief ray traced through the glass; its level and tilted rows repeat the table's to within
  3.5 %). With the V-coated slide and the window wedged 1° or 2° either way, the window's lower face's ghost reaches
  49–54 kW/cm², its upper face's 10–13 kW/cm² and the slide's 41–42 kW/cm². A wedge does lean the beam on the bed,
  which acts on the returns like a small head tilt (§10.4). The slide wasn't wedged: at 1.0 mm thick and Ø101.6, a
  1–2° wedge would change its thickness by 1.8–3.5 mm across it.
- **No ghost reaches the core in any useful amount:** under 10⁻⁴⁰ W with the stack level, 9.4 × 10⁻⁶ W with the
  uncoated slide tilted 2° toward the axis (6.5 × 10⁻⁷ W V-coated), and 4.7 × 10⁻⁴ W with the window wedged 2°
  with its thick edge away from the axis (V-coated slide; 5 × 10⁻³¹ W the other way round; `wedge.json` `ghosts`).
- **The V-coat costs 13.5 % on every return,** because the slide then passes more light both ways: the pool's
  4.1 W becomes 4.65 W.

### 10.7 What the returned and stray light can damage

| Part | What reaches it, after the changes (400 W; the fiber, collimator and head rows with the V-coated slide, §10.9; the box rows uncoated, §10.5, which the V-coat raises by up to 13.5 %) | Limit | Known or estimate | Source |
|---|---|---|---|---|
| Fiber core and the laser behind it | 4.65 W worst (smooth melt pool), 1.9–5.2 W rippled, the same within the noise; 1.3 W with the head tilted 1° (up to 2.4 W rippled), 1.4 W with 3° (up to 1.6 W rippled); 0.06 W from a blasted plate | None published for any YLR. IPG's STA bit 3 trips at an unpublished level. | **Data gap** | §3; [Edison sim-damage](edison/sim-damage/answer.md) §2.6 |
| Single-mode fiber, fiber fuse | as above | Propagates from about 1 W at 1.064 µm (1.63 MW/cm²). The delivery fiber already carries 400 W, so a fuse needs a hot spot to start it, not more power. | Measured and modeled | [Shuto 2015](https://doi.org/10.5772/58959) |
| Cladding and its light stripper | 18 W worst (smooth pool), up to 23 W if it ripples; 9.2 W with the head tilted 1°, up to 13 W rippled; 6.7 W with 3°, up to 15 W rippled; 0.8 W from a blasted plate | Strippers demonstrated from 100 W to 2.16 kW; the YLR's own rating isn't published | Measured demos; **data gap** for the YLR | [Bansal 2015](https://doi.org/10.1117/12.2079181) |
| Fiber coating | heat from stripped light | Acrylate pyrolysis 77–177 °C; high-temperature acrylate about 150 °C (unverified) | Modeled range; *estimate* | [Shuto 2016](https://doi.org/10.1155/2016/2781392); Yu 2022 via Edison sim-damage §2.2 |
| Collimator housing and connector | 65 W worst at one point (smooth pool, 31 W averaged), up to 72 W rippled; 38 W with the head tilted 1°, up to 43 W rippled; 23 W with 3°, up to 35 W rippled; 1.9 W from a blasted plate. A Ø12 ring under the collimator would leave 9.6 W at the worst point, 6.4 W at 1°, if the collimator's clear aperture is the Ø10 assumed (rank 17, proposed) | None published | **Data gap** | Edison sim-damage §1.4 |
| Scan mirrors | 3.5 kW/cm² at most (a polished plate on the axis, first study C) | ≥ 10 MW/cm² CW for 60 s at 1,077 nm (good coatings) | Measured lower bound | [Negres 2022](https://doi.org/10.1117/12.2641371) |
| Inside the scan head, beside the mirrors | 293 W at one point (smooth pool), 87 W averaged; 98 W with the head tilted 1°, up to 107 W rippled; 36 W with 3°, up to 64 W rippled | None published (SCANLAB) | **Data gap** | |
| Window, cover slide, f-theta lens | ghosts and scatter, as §10.6 | No CW LIDT published for these parts, clean or sooted. For the lens LINOS lists only a pulsed coating threshold (up to 40 J/cm² at 1,064 nm, 12 ns, 100 Hz) and absorption ≤ 20 ppm at 1,064 nm | **Data gap** for CW | Edison sim-damage §1.2–1.3; [Excelitas, F-Theta-Ronar](https://www.excelitas.com/product/f-theta-ronar-lenses-1030-1080-and-1064-nm) (read 2026-12-15) |
| Lens nose, tube, holder, clamp ring (6061) | §10.5–10.6 | Bare 6061: fine at these fluxes. Black anodize: no 1.07 µm data. | *Estimate*; **data gap** | Edison sim-damage §1.5 |
| FKM O-rings (window) | 1.3–3.8 W into their ring (pool) | 204 °C service; EPDM 149 °C | Published service limits | Grethlein 2004, via Edison sim-damage §3.1 |
| 3D-printed parts (none in the box now) | up to 6 W/cm² on the door or holder (blasted), 280 W/cm² for moments (pool) | Tg: PLA 69 °C, PETG 73 °C (measured); ABS about 105 °C; PEEK HDT 150–160 °C | Measured; maker values | [Martins 2024](https://doi.org/10.3390/polym16131868); Edison sim-damage §3.2 |
| Electrochemical O₂ sensor | none (outside the box) | about 50 °C operating | Maker values | Edison sim-damage §3.3 |
| Camera (IMX477 behind a FESH1000) | 0.6 W on the port | 0.4 W/cm² for 0.5 ms at 1,070 nm (one report); no CW value | Secondary report; **data gap** | [Westgate 2022](https://doi.org/10.3390/s22072526); Edison sim-damage §3.4 |

**Two points stand out.** The mirrors and bare aluminum have orders of magnitude of margin. The laser itself does
not publish a limit. So the only way to know the 1–5 W left in the core and the 7–23 W in the cladding are safe is
to ask IPG, with the serial number, for the core and cladding return limits. Until IPG answers, the speed floor, the hatch rule and blasted plates keep the
return as low as this study can make it without the head tilt. Thermocouples and a return photodiode would catch
anything the models missed.

### 10.8 The design search and the ranked changes

![The worst power into the fiber core and cladding as the changes are added one at a time](img/design_steps.png)

[`sim/run_design.py`](sim/run_design.py) ranks 200 combinations, lowest core first (in 0.5 W steps), then
cladding, stray light, ghost and cost ([`out/design.json`](out/design.json)). The options are:

- the plate's finish: polished, machined along x or y, ground, or blasted;
- the hatch-direction rule: on or off;
- the speed floor: on or off;
- the head tilt: none, 1° or 3° the right way, or 1° or 3° the wrong way (a setup error, kept to show its cost;
  the 1° pools come from `run_wedge.py`'s `design_basis`, whose level and 3° rows the search checks against its
  own);
- the slide: uncoated or V-coated.

The best combination is blasted plates, both rules and the head tilted 3° the right way: **1.2 W into the core and
5.9 W into the cladding**, from the melt pool. A polished plate ties it on both (the pool sets them) but puts
321 W of stray light on one part. Next comes blasted with 1°: 1.1 W into the core (the same 0.5 W step) and 8.1 W
into the cladding. Without the head tilt it is 4.1 / 16 W. The search ranks the uncoated slide first because it
returns 12 % less (the V-coated one 13.5 % more), but the plan keeps the V-coated one for its ghost (rank 8): with
it, 1.4 / 6.7 W at 3°, 1.26 / 9.2 W at 1°, and 4.65 / 18 W level.

**A tilt only pays if its sign is right.** Ranked by the worse of each design's two signs (`top_with_sign_error`;
blasted plates, both rules, uncoated slide, from `head_options`), the level head comes first at 4.1 / 16 W, 1° next at
10 / 34 W, and 3° last at 166 W into the core. A sign error at 1° returns 2.5 times the level head's core return; at
3°, 40 times. So 1° matches 3° in the core, gives up part of its cladding gain (8.1 W against 5.9 W), and has far less
to lose. A window wedged 2° fails more gently still, but not for free: the right way round it gives 1.4 / 10.7 W, and
installed the wrong way round 4.35 W into the core, about the level head's, but 24 W into the cladding and 122 W onto
the collimator housing, against 16 and 58 W level ([`out/wedge.json`](out/wedge.json) `design_basis`, uncoated;
outside the search, and a custom part). The search uses the smooth pool. With a rippled one, the core returns stay
where they are within the noise at every tilt (1°'s worst, 2.1 W against 1.1 W, is 1.4 standard errors up); the
cladding rises to 13 W at 3°, but not beyond the noise at 1° (§10.4).

| Rank | Change | Effect (400 W, worst over the blanks) | Cost (*estimates*) | Drawbacks | Status |
|---:|---|---|---|---|---|
| 1 | **No parked or crawling beam:** `ftctl` refuses marks slower than 100 mm/s | core 150 → 29 W (the parked keyhole goes; the pool is left) | none (code) | No spot welds or dwell marks; the 100 mm/s floor is an estimate | **Made** (ec06d522) |
| 2 | **Hatch toward the lens axis:** `ftctl`'s `direction` defaults to "inward" and turns the recipe's hatch as it loads | pool: core 29 → 4.1 W, cladding 32 → 16 W, housing 212 → 58 W | none (code) | Some vectors reversed or split, so more jumps; less freedom in the hatch's direction (texture and stress effects not studied) | **Made** (ec06d522, d5959d7e) |
| 3 | **15 mm keep-out about the lens axis** in `ftctl` | removes the near-axis pool (57 W at 0–2 mm, 6.7 W at 12–14 mm) and a polished plate's 276 W | none | None for the T3 or Ø40 beds; it sets the field for others | **Made** (ec06d522) |
| 4 | **Glass-bead-blasted substrates** (MK-05, MK-26, MK-29b; [`fab/parts.py`](../../../fast-track/fab/parts.py)) | plate: core 4.1 → 0.054 W (22 → 0.36 W in 1 % of spots), cladding 6.2 → 0.7 W; most on one part near the optics 170 → 32 W | about $50 (media and cabinet time) | Blast again after each skim; clean the media off before powder; first-layer wetting changes a little | **Made** (1757b28f) |
| 5 | **Focus-ladder plate leans its normal away from the lens axis,** never toward it or sideways | polished plate 225 W → 10⁻⁸ W; pool 165 → 3.2 W (0.46 W with rule 2). Sideways (normal along x) the pool still returns 23 W | none | None | **Made**: `ftctl` marks ladders toward the axis (ec06d522); the rule is in the fast-track README. `ftctl` can't see a plate's tilt, so the rule is procedural |
| 6 | **STA bit 3 read before arming** | refuses to start a laser that has already seen a return | none | None | **Made** (ec06d522) |
| 7 | **Beam tube bare inside, not black-anodized** (MK-10a/b), baffle strip bare aluminum | a slide ghost's focus, parked: +120 K on bare 6061 against +690 K on anodize | saves the anodize | Bright bore (no stray-light suppression for the camera, which looks through its own port) | **Made** (this PR) |
| 8 | **V-coated cover slide** (the fast track already calls for one) | ghost 567 → 42 kW/cm² | about $300 | +13.5 % on every return (pool 4.1 → 4.65 W); tilting it doesn't help (§10.6) | Already in the plan; confirmed |
| 9 | **Head tilted 1° the right way** (or 3°) | pool: core 4.1 → 1.1 W, cladding 16 → 8.1 W, housing 58 → 34 W, inside the head 258 → 86 W; with a rippled pool 1.1–2.1 W into the core and up to 11 W into the cladding. 3° gives 1.2, 5.9, 20 and 32 W, and with a rippled pool 0.4–1.4 W into the core and up to 13 W into the cladding (§10.4) | a shim or wedge, the head's mount moved 6 mm toward −y (slots or an adapter), and an alignment, $0–100 | Only turned about the bed: a shim alone turns the head about its seat and gets 3.0 W into the core at 1° (1.5 W at 3°; §10.4). ±0.4–0.45 mm defocus at the T3 plate's front and back edges at 1° (±1.2–1.3 mm at 3°; half the blanks' 45 mm or the plate's 51 mm depth × tan(tilt), geometry). **The wrong sign returns 10 W into the core at 1°, 166–276 W at 3°**: check it with the guide beam before any power. A window wedged 2° does what a 0.5° tilt does but is a custom part | **Proposed**: 1°. In the 200-design search it ranks just behind 3° as built, and is the best tilt once a sign error is counted (10 W against 166 W) |
| 10 | **Thermocouples on the collimator and head entrance,** tripping at +10 K (a set point to fix at commissioning) | catches the cladding and housing paths in seconds | about $200: the Pi's MCC 134 has its four channels taken (window ring, beam tube, box air, stage body), so a second one ($149, [`reads.csv`](../../../pareto/controls/reads.csv)) and two type K thermocouples | Slow; a backup, not a guard | **Proposed** |
| 11 | **Return photodiode** (a pick-off on the MON4 branch) | sees the return directly, in microseconds | about $1,000 | Alignment; needs a threshold from tests | **Proposed** |
| 12 | **Bare-plate power cap** (`ftctl` `bare_max_W`, off by default) | every return scales with power: 50 W returns an eighth | none | Slows commissioning; set it to 50 W for first light | **Option made, proposed for commissioning** |
| 13 | **Ask IPG for the core and cladding return limits,** with the serial number | turns the 1–5 W into the core and 7–23 W into the cladding into a known margin | a message | None | **Proposed** (not sent) |
| 14 | **A dump or baffle beside the Y mirror** | the pool's 258 W at one point inside the head | unknown (the head's interior isn't drawn) | Needs SCANLAB's interior; the head tilt is cheaper | **Proposed**, after 9 |
| 15 | **More offset** (lens axis further from the plate) | beyond 30 mm the pool gives under 1 W with rule 2 | a new window stack and tube | Larger scan angles; redesign | **Proposed** only if 9 is ruled out |
| 16 | **Re-run the box's heat budget** with the reflected light | §10.5: +54–95 W averaged, nearly half of it on the door; box air up to 44 °C with the fan, 1 K under `ftctl`'s hold (upper bound) | analysis only | None | **Made** (`fast_track.py` `heat()`; the FEA, CFD and doser line not re-run) |
| 17 | **A return ring under the collimator:** an annular aluminum plate on the port face, bore Ø12, sunk into the port block, with an absorbing (black-anodized) or coned underside, carrying rank 10's collimator thermocouple | takes most of the "port and collimator housing" light off IPG's collimator face, onto a lab part we can size, cool and watch ([`sim/run_ring.py`](sim/run_ring.py), [`out/ring.json`](out/ring.json); uncoated, hatch rule). The worst point on the collimator's face falls from 58 to 8.5 W with the head level (28 → 3.7 W averaged over the plate's front), from 34 to 5.7 W at 1° and from 20 to 3.8 W at 3°. A Ø10 bore takes all of it; Ø15 leaves 18 W (level). The core and cladding don't change: no light bound for the fiber end crosses the port face outside Ø10. The ring acts as an aperture at the collimator (the returning light runs parallel to the axis above the port, so its radius on the port face is its radius at the collimator), and these numbers rest on the Ø10 clear aperture the model assumes (an *estimate*): size the bore to the real one, from IPG's drawing, plus about 1 mm on the radius (2 mm on the diameter) | about $50 for a turned ring (*estimate*) | One more part in the input path, to center on the forward beam: a Ø12 bore clips 0.004 W of a centered 5 mm (1/e²) beam at 400 W and 0.03 W at 1 mm off center; a Ø10 bore 0.13 W and 0.66 W (`ring.json` `forward_clip`). The ring takes up to 56 W at one point while lasing (31 W at 1°; 26 W averaged over the plate's front, level). The trace counts what the ring intercepts, not where its own reflection goes. Black-anodized (absorptance about 0.85, §10.5's *estimate*) it would absorb up to 47 W at one point, so it must be sunk into the port block. Bare 6061 (0.05–0.15) absorbs 3–8 W and sends the rest on: a flat, polished face straight back down the path to the plate, a coned or tilted one into the port's wall, where it bounces on (neither modeled) | **Proposed**, with rank 10 |

**How to check the head tilt's sign (rank 9), before any power.** "The right way" leans every chief ray further toward
+y (outward over the whole plate), the plate's side, away from the nozzle (the lens axis sits 30 mm toward −y). This
follows from how the tracer applies a head tilt (`beamline.Config.head_tilt`: the optics turned against the plate), by
geometry rather than a new run:

- **The head:** traced downward, its lens axis leans toward the plate (+y), so its top leans toward the nozzle (−y)
  over its lens exit. A digital angle gauge on a face square to the lens axis (the head's mounting face) reads the
  tilt, falling toward the nozzle. Judge it by that lean, not by where the head ends up: turned about the bed, the
  whole head moves toward the nozzle, its lens exit by 298 mm × tan(tilt), 5.2 mm at 1° (15.6 mm at 3°), and its top
  by about 9 mm (28 mm), and the beam's footprint on the window by about 2.7 mm (8 mm), which the CAD hasn't checked
  against the tube.
- **The guide beam:** hold one galvo command over the plate (its center, say) for the whole check, and don't re-aim it
  after tilting the head: the lean belongs to the command, and changes by k/F, 2.3–3.4 mrad per mm along y. Mark the
  red spot on a card with a fine scale lying on the plate, raise the card 50 mm on a block against a fence so it can't
  shift sideways, and mark the spot again. With the head level, the spot on the plate sits further toward +y than the
  one on the raised card, by the field's own lean: 36–203 mrad over the blanks (k 0.58–0.86, `returns.geometry`), or
  1.8–10 mm per 50 mm. Tilted the right way, that offset must grow by 50 mm × tan(tilt): 0.87 mm at 1°, 2.6 mm at 3°
  (up to 5 % more where the field's lean is large). If it shrinks, the sign is wrong. The offset alone can't tell the
  sign, as k isn't known; only its change can. Galvo zero, where the lean is the head's tilt alone, lands on the lens
  axis at (0, −30), over the slot nozzle rather than the plate. The slide is 130 mm up, so a 100 mm block fits and
  doubles the offset's change.
- **The pivot:** at galvo zero, mark the spot on a card on the nozzle's top with the head level, then tilted. Turned
  about the bed, the tilted head's spot lands 14 mm × tan(tilt) toward −y of the level one: 0.24 mm at 1°, 0.73 mm at
  3°. About 6 mm nearer the plate (17 mm at 3°; 332.7 mm × tan(tilt)) means the head turned about its seat (§10.4). If
  the spot sits further toward +y than it should, move the head toward −y; if further toward −y, toward +y. The sign
  check above can't see this, since it measures only the turn.

### 10.9 Worst cases left (400 W, watts)

With every change made, including the V-coated slide the plan calls for. It passes about 6.6 % more light each way than
an uncoated slide, so every return here is 13.5 % above the uncoated numbers in §10.3–10.4 (`design.json` `steps`):

| Mechanism | Core | Cladding | Collimator housing | Inside the head |
|---|---|---|---|---|
| **Melt pool, smooth, hatch toward the axis, r ≥ 15 mm** | **4.65** (1.35 averaged over the front) | **18** (7.7 averaged) | 65 | 293 |
| Melt pool, rippled (*estimates*, §10.4) | 1.9–5.2, the same as smooth within the noise | up to 23 | up to 72 | up to 262 |
| The same pools, head tilted 1° the right way about the bed (proposed) | 1.26 smooth; 1.2–2.4 rippled | 9.2 smooth; up to 13 rippled | 38 smooth; up to 43 rippled | 98 smooth; up to 107 rippled |
| The same pools, head tilted 3° the right way | 1.3–1.4 smooth; 0.5–1.6 rippled | 6.7 smooth; up to 15 rippled | 23 smooth; up to 35 rippled | 36 smooth; up to 64 rippled |
| Moving keyhole | 0.63 | 3.9 | 17 | 97 |
| Blasted plate | 0.061 (0.41 in 1 % of spots) | 0.82 | 1.9 | 5.1 |
| Powder | 0.018 | 0.35 | 1.1 | 2.2 |
| V-coated slide's ghost | none | none | none | 42 kW/cm² on the tube or nose |

With an uncoated slide, divide by 1.135: the smooth pool's 4.1 W and 16 W, 1.1 W and 8.1 W with the head tilted
1°, and 1.1–1.2 W and 5.9 W with it tilted 3°.

- **Before the changes,** the worst cases were:
  - a parked keyhole, 150 W into the core;
  - a pool scanned outward, 29 W into the core and 32 W into the cladding;
  - a polished plate on the axis, 276 W;
  - the head tilted the wrong way, 166–276 W;
  - a ladder plate tilted toward the axis, 165–225 W;
  - machined-plate bursts, 22 W.
- **What can still bring the big numbers back is a procedure error, not the design:**
  - a mark made outside `ftctl` (a parked beam);
  - a head tilted the wrong way;
  - a ladder plate leaning toward the axis or sideways;
  - a polished or machined plate.

  The startup steps in §5.5 and the fast-track README's commissioning list cover each.
- **How the estimates move these numbers** ([`out/sensitivity.json`](out/sensitivity.json)):
  - liquid aluminum's reflectance at 0.96 instead of 0.88 raises every pool number by 9 %;
  - a blasted plate's total reflectance at 0.9 instead of 0.7 raises its numbers by 29 %;
  - a rippled pool leaves the core where it is, within the noise, but can raise the cladding from 17 to 20 W with
    the head level and from 7 to 13 W with it tilted 3° (uncoated; §10.4). At 1° the worst core (2.1 W against 1.1 W)
    and cladding (11 W against 9.9 W) both stay within the noise;
  - the V-coated slide's 13.5 % is already in the table.

### 10.10 What the second study corrects in §1–§9

1. **The melt pool returns more than §1.4 and §5.3 said.** The first study put the beam on the pool's apex and
   found 0.2–2 W. With the beam on the front wall, a pool scanned outward returns up to 29 W into the core and
   32 W into the cladding over the blanks. The hatch rule brings a smooth pool to 4.1 W and 16 W (4.65 W and 18 W
   with the V-coated slide); a rippled one can return more (§10.4).
2. **Tilting the slide or window 1–2° doesn't keep the ghosts off the lens nose** (§4, §5.4 (6)). The ghost
   lands elsewhere at the same irradiance, and a wedged window does the same (§10.6). The V-coat is what lowers it.
3. **A parked beam is worse than §5.5 (8) said.** Its keyhole is a cat's eye, so `ftctl` now refuses slow marks at
   every power, not only on bare plates above 50 W.
4. **A ladder plate tilted sideways isn't safe for the melt pool** (the Short answer's item 1, §5.4 (2)). Tilted
   about the y axis, a polished plate's return still clears the fiber (0.1–0.15 W), but the pool returns 23 W into the
   core. Of the 10° tilts tried, only leaning the normal away from the axis is safe for both.
5. **The wrong-sign head tilt returns 236–276 W, not 302 W** (the Short answer's item 2, §5.4 (3)): the full trace,
   with the mirrors where they are drawn. The rule (tilt it only the right way) stands.
6. **Putting the offset on galvo 1 costs 5–10 mm more gap, not 2 mm** (the Short answer's item 3, §5.4 (1)). Keeping
   it on galvo 2 stands.
7. **A polished ladder plate tilted 10° toward the axis returns 217–225 W, not 320–330 W** (the Short answer's item 1,
   §5.4 (2); F2): the full trace, at k 0.72–0.86 (0.3 W at k 0.58). The rule (never toward the axis) stands.

Also:

- the pool's cladding share, not the core, is now the largest return, so ask IPG about the cladding too;
- the fallback head tilt can be 1° rather than 3° (§10.4): it keeps most of the gain, and its wrong sign returns
  10 W into the core rather than 166–276 W. The design search, re-run with both, ranks 1° above 3° once a sign
  error is counted, behind only the level head (§10.8);
- §1.4's "bead blasting cuts it to about 0.04 W" stands (0.05 W), now with a slope criterion (§10.3);
- §5.6's geofence and pre-arm check are now in `ftctl`
  ([control README](../../../fast-track/control/README.md), back-reflection rules), and the substrates are blasted
  in [`fab/`](../../../fast-track/fab/).

### 10.11 Files

- [`sim/`](sim/README.md): the scripts, and how to run them;
- [`out/`](out/): their tables:
  - `returns.json`, `powder.json`, `pool.json`, `pool_direction.json`, `pool_ripple.json`,
    `pool_ripple_tilt1.json`, `core_maps.npz`, `cladding.json`;
  - `stray.json`, `stray_map_*.npz`, `thermal.json`, `wedge.json`, `ring.json`, `pivot.json`;
  - `sensitivity.json`, `design.json`;
- [`img/`](img/): `core_map.png`, `pool_direction.png`, `pool_ripple.png`, `tilt_sweep.png`, `stray_parts.png`,
  `stray_map.png`, `design_steps.png`;
- [`edison/sim-brdf/`](edison/sim-brdf/answer.md), [`edison/sim-damage/`](edison/sim-damage/answer.md),
  [`edison/sim-stray/`](edison/sim-stray/answer.md): the literature runs, with their queries, answers, references
  and trajectories.

### 10.12 Done and not done (second study)

**Done**

- A 3D ray trace of the real beam path, checked against the first study (§10.2).
- Surface models for polished, ground, milled, blasted, powder (particle-resolved), the melt pool (40 shapes, 8
  directions) and the keyhole (parked and moving). Each is mapped into the core, the cladding, the collimator
  housing and the head, over the scan field. The maps run against plate tilt, height, the head's offset, which
  galvo carries it, and the head tilt (§10.3, §10.4).
- The melt pool with its surface rippled, 7 ripples and the smooth pool, from short capillary waves to random tilts
  of the whole pool, with the head level and tilted 1° and 3° (§10.4).
- Independent checks of §10's numbers against the output tables and the code, four in all, and the fixes they
  called for.
- Stray light on every part in the box, the ghosts of all four glass faces with their coatings, and part
  temperatures as estimates (§10.5, §10.6).
- A wedged window: its ghosts traced through the glass, its lean of the beam over k (§10.6), and its pool returns
  both ways round on the design search's basis (§10.8). Head tilts of 0.5°, 1°
  and 3° both ways, against the smooth pool (§10.4).
- A damage table that separates known limits from data gaps (§10.7).
- A return ring under the collimator, traced through the same pools: a Ø12 bore cuts the worst light on IPG's
  collimator face from 58 to 8.5 W and touches neither the core's nor the cladding's share (§10.8, rank 17), with
  the Ø10 clear aperture assumed and counting interception only. Where a head tilt must turn: about the bed, as
  traced, since a shim alone (about the head's seat) keeps little of the gain ([`sim/run_pivot.py`](sim/run_pivot.py),
  §10.4). And guide-beam checks of the head tilt's sign, tilted against level, and of its pivot (§10.8).
- A search over 200 design combinations, with head tilts of 1° and 3° both ways, ranked as built and by the
  worse of the two tilt signs; a ranked list of 17 changes (§10.8); and the worst cases left (§10.9).
- **Changes made:**
  - `ftctl`: the 15 mm keep-out, the 100 mm/s speed floor, hatch turned toward the axis by default, ladders marked
    toward the axis, and no arming with STA bit 3 set;
  - blasted substrates with a slope criterion;
  - a bare beam tube;
  - the fast-track README's procedure (ladder tilt, head-tilt sign, commissioning), and the same ladder rule in
    the reliability README and maintenance plan;
  - the box's heat budget in `fast_track.py`, with the reflected light added (§10.5).
- Three Edison runs, fetched and committed.

**Not done**

- **No measurements.** The models' biggest unknowns need S2:
  - k;
  - the blasted plates' real slope;
  - the pool's real reflection pattern;
  - the head's interior.

  A return photodiode or a camera at the fiber end would check §10.4.
- **No maker limits.** IPG's core and cladding return limits, its stripper's rating and the connector's rating
  are not published, and nobody has asked IPG yet. CW damage thresholds for the windows, the slide and the f-theta
  lens are not published either.
- **The head tilt (rank 9), the thermocouples, the photodiode, a head-interior dump and the return ring were not drawn** into the
  CAD. They stay proposals, as does the IPG question. The thermal FEA, the purge CFD and the doser-line budget
  were not re-run with the reflected light's heat; §10.5 only shifts the FEA's stage and O-ring temperatures by the
  box air's rise, as an estimate.
- **Model limits:**
  - the lens is an ideal f-theta (LINOS's prescription isn't public);
  - the light that misses the mirrors is binned, not traced further inside the head;
  - the part temperatures are textbook upper bounds, not FE;
  - the melt pool is a Gaussian dimple, and its ripple is an estimate (§10.4): the core return held within the
    noise over every ripple tried; the cladding rose, with no standard error to judge it by;
  - the rippled rows are means over 6 or 48 samples, with standard errors up to about half the value with the head
    level and 0.8 of it tilted;
  - the wedged window and the return ring were run with smooth pools only, outside the design search, and the
    ring's own reflection isn't traced;
  - a head turned about its seat was traced for the core only, and the head's move toward the nozzle when turned
    about the bed (5.2 mm at its lens exit at 1°) wasn't checked against the beam tube in the CAD.
- **Manual source checks (2026-12-15).** LINOS's product page blocks the runner, so it was read through the lab's
  Pi tunnel: it gives only a pulsed coating threshold and the coating's absorption, no CW rating (§10.7). MatWeb's
  ASM pages didn't answer, even through the tunnel. 6061-T6's 167 W/m·K and 0.896 J/g·°C match a supplier's copy of
  the Aluminum Association sheet ("AA; Typical at 77°F",
  [Aerospace Metals](https://www.aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T6-6061-T651.pdf)).
  The parked rises in §10.5–10.6 scale as 1/k, so a conductivity 10 % off moves them about 10 % the other way. Thorlabs's
  FESH1000 page doesn't render on the runner; its OD > 4 at 1,013–1,500 nm is the optics BOM's earlier reading. The
  rest of the sources come from the three new Edison runs and the first study's.
