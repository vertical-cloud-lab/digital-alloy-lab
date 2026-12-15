# The four ideas, reworked around what Marx said: what happens to a powder, from the liquid to the part

Sterling asked on private PR 90 (2026-10-07) to "pay attention to what he says and refine (or even completely change) your
ideas accordingly". The first two versions of the [concept deck](../concept-deck/README.md) pitched two ODS routes
on the rePowder and two LPBF add-ons (an AC field and a fluidized bed). At the 1:20 PM follow-up
(corrected transcript, not in this copy), Marx said, in effect, that this was the wrong
shape of idea for his program. This note says what he said, what changed, and the four ideas that replace the old
ones. The deck, the animations and the speaker notes now carry the new set.

## What he said, and what it rules in and out

| He said (follow-up unless marked) | What it means for the ideas |
|---|---|
| "I think the ODS alloys have a lot going on right now ... I don't think it's a good fit for the program right now, for my side. But ... using that same framework, could you answer some other ones as well?" (3:10 to 4:36) | ODS can't be the goal. It can be one case of something broader |
| "With ODS alloys, what's an equivalent that people just haven't thought of, because the process doesn't exist yet? ... [is it] solving the ODS problem through interactions, [or] is it a process-based solution? ... problem statements that are more than just individual" (1:37 to 2:42) | Pitch the interaction (particle and freezing front), not the process (a better ODS powder) |
| "So much broader than just a single material system ... foundational understanding that we're able to leverage" (8:36) | Every idea has to be a law or map across alloy families, with the alloys as test cases |
| "There's a little bit left in my program, but not much ... [metal AM] has matured so much ... Why do we need this answer now?" (8:36 to 9:22); AM "lives in this half-engineered world ... it's a challenge of making the case for why it's fundamental" (10:11) | Ideas whose subject is an AM machine (the coil pair, the recoater) are out as the subject. AM can stay as one test of a general answer |
| Beese: "CALPHAD plus a [Scheil] model plus crack formation ... enabled through AM, because she's able to dose the powders ... thinking about AM either as the tool, but not necessarily the end product ... what would really be that big shift?" (16:58 to 18:03); "hers is mapping [phase] formation" (18:15) | The model to copy: thermodynamics plus kinetics plus a failure criterion, tested with an instrument that can dose composition. The atomizer is our dosing instrument |
| "We've always been targeting sphere morphology for powders, and what about other alternatives?" (4:45); "could you couple it? ... starting from how you're making your powder, to form a specific morphology, towards that [end] state that we can't currently process ... for LPBF ... you're already going through melt, so I'm not sure how much it matters" (6:40 to 7:34) | His own question, with his own doubt. Keep the fluidized bed only as the instrument for asking it, and make his doubt the null hypothesis |
| One-on-one: melt-pool fields read as "incremental improvement around the melt pool interaction" (Weilong Cong already does ultrasonic DED mixing); "what are the things that exist as leaps and hurdles now that we could use from an external field?" (Part 3, 0:01 to 1:43) | The LPBF AC-field idea goes. A field idea has to be about a driving force no thermal knob gives |
| One-on-one, unprompted: "a hot press system that has a 9 Tesla magnet ... like 2000 °C ... an inch or so [in] diameter ... if you had ideas of what you'd want to do with something like that, what would you do?" (Part 3a, 10:47) | A field idea he is actively asking for, outside the melt pool |
| One-on-one: "you're thinking down the right pathway as far as how we might pre-treat a powder ... your feedstock matters in that integration" (Part 3a, 14:42) | The feedstock side is where he sees room. Keep the atomizer at the center |

His funded portfolio says the same thing ([`../portfolio/`](../portfolio/README.md)): award titles name a mechanism, a
map or a design rule, and the process is the setting. AM appears in one title (Beese's), as the tool. The other
recurring themes are grain boundaries as something processing can design, and fields applied during processing.

## The overarching challenge, in one sentence

**There is no transferable law for what a freezing liquid captures, which phase it selects, what the powder passes on
through consolidation, and when the particle's shape stops mattering.** The six Edison follow-ups after the meeting
reached the first three of those independently (overarching challenges, not in this copy; ranks 1
to 3, scores 94, 92 and 90), as did the earlier feedstock set ([feedstock challenges](../feedstock-challenges/README.md)).
The fourth is his sphere question, recast as a law. In all four, the rePowder (with a hot press for idea 3 and a powder
bed for idea 4) is the instrument, and the alloys are test cases.

## What changed

| Before (deck at `262f949`) | Now | Why |
|---|---|---|
| 1. ODS route A: oxide packed into the charge | **1. Capture: what a freezing droplet captures.** Merged with route B | "Through interactions", for every metal–particle pair; ODS becomes one point on the map |
| 2. ODS route B: oxide fed at the plate (carrier gas or the gravity doser) | The doser module is idea 1's instrument | Same hardware, a broader question |
| 3. LPBF with a uniform AC magnetic field | **3. Inheritance: what the powder passes on**, with a 9 T hot-press arm | Melt-pool fields read as incremental; he asked for 9 T ideas; fields during processing run through his portfolio |
| 4. A fluidized bed instead of the recoater | **4. Shape: when a powder's shape stops mattering**, with the fluidized bed as the instrument | His sphere question; the bed alone reads as AM optimization (Edison overarching 03 and 00, rank 7) |
| (none) | **2. Selection: which phase a freezing droplet selects** | Beese's "mapping phase formation", generalized from composition paths to thermal histories; the second-ranked challenge |

## The four ideas

### 1. Capture: what does a freezing droplet capture?

- **Challenge.** ODS alloys, metal-matrix nanocomposites, printability inoculants, reinforced castings and in-situ
  composites all need a second phase to survive the liquid and end up inside the solid, spread out. A particle in a
  freezing liquid can be pushed to the last liquid, engulfed, clustered, or dissolved. Pushing–engulfment theory treats
  one particle at a flat front and "can only make qualitative predictions" (Asthana and Tewari 1993). The AM-ODS
  literature is "isolated ... studies of individual matrix/oxide combinations" (Wilms 2023).
- **Question.** Can one dimensionless map (front speed over a critical speed, contact time over dissolution time, a
  wetting term) predict a particle's fate in a freezing droplet, for any metal and any particle? Where it fails, which
  property breaks it?
- **Instrument.** The lab's doser, folded into a steel module on the chamber door, its auger narrowed into a nose that
  ends beside the stream, meters granulated particles into the melt stream 8 mm above the plate (the GIF notes' "The
  nose" section, not in this copy).
  Droplet size classes give a front-speed series, and entry height gives contact time. The old route A (oxide in the
  charge) becomes the long-contact arm.
- **Falsified if** a map fit on one matrix (Al) misplaces the fates in another (Cu or Mg) with the same particles.
- **Why now.** One 100 g pour is thousands of separate fast-freezing droplets, and the particle chemistry, size and
  loading are now knobs.
- **Prior work it has to beat.** Agarwal's ultrasonic-cavitation processing maps for nanotube-reinforced Al, in Marx's
  own portfolio (W911NF-19-1-0097), and Jedynak 2024 on a rePowder (20 vol% SiC in the charge, about 3.5 % in the
  powder).

### 2. Selection: which phase does a freezing droplet select?

- **Challenge.** Which phase forms when a liquid freezes fast is still calibrated one alloy family at a time. CALPHAD
  and Scheil assume local equilibrium at the front; at 10³ to 10⁶ K/s solute trapping and the race between nucleation
  and growth decide. Selection maps now reach ternary Fe–Cr–Ni and IN625, but each is fit to its own alloys and
  process; Jones (1994) asked for "generic predictive modeling", and Rodgers et al. (2026) still list multicomponent
  extension as open.
- **What the novelty check changed (Edison 02, below).** Mapping phases against droplet size is decades old, and a 2026
  Alberta thesis already puts impulse-atomized and laser data on one map. So the question is no longer "build the
  map". It is the blind transfer test nobody has run.
- **Question.** Trained only on calibrated droplet outcomes and then frozen, can one CALPHAD-plus-nucleation and
  interface-response model predict the first solid phase in held-out compositions and in composition-matched LPBF
  tracks and a wedge casting, without refitting?
- **Instrument.** Size-sorted droplets from the rePowder, calibrated (a droplet heat balance checked against
  shadowgraphy and two-colour pyrometry, dendrite arm spacing against an independent calibration, single-particle fast
  scanning calorimetry for undercooling). A closed loop picks the next composition where the boundary is least
  certain. This is Beese's framework with thermal history as the measured axis, and the autonomy serves a
  phase-selection question, the way he said autonomy should be pitched.
- **First alloy.** Al–Fe near 2 to 4 wt% Fe (equilibrium Al₁₃Fe₄ against metastable Al₆Fe), after a feasibility screen.
  The drop-tube papers report a change in constitution near 150 to 212 µm. It is not a clean Al₁₃Fe₄-to-Al₆Fe switch,
  which Edison's sources put at only 1 to 3 K/s in castings. The preliminary heat balance
  (the selection-CALPHAD run, not in this copy) puts the drop-tube change at
  about 210 to 300 µm on the rePowder, so every sieve class below 90 µm sits on one side of it. Keep the coarse tail,
  or start with an alloy whose transition falls at 10⁴ to 10⁵ K/s. Al–Si is the fallback; a second alloy family is
  planned from the start.
- **Falsified if** the frozen model does no better than CALPHAD and Scheil plus cooling rate on the held-out
  compositions, tracks and castings. That failure is itself a result: droplet knowledge does not transfer without G, V
  and nucleation.

### 3. Inheritance: what does the powder pass on?

- **Challenge.** Rapid solidification writes states into powder (supersaturation, metastable phases, dispersoids,
  fine cells, surface films). Sintering, hot pressing, HIP, SPS, cold spray and laser remelting each keep some and
  reset others, and retention has been shown one alloy and one route at a time (Gutmanas 1990; Hesselmann 2022 found
  LPBF re-forms phases rather than inheriting them).
- **Question.** Which particle states survive, transform or reset along a measured temperature, pressure and field
  history, across alloy families? Does a 9 T field change the outcome at a matched thermal history, and only where
  theory says it should?
- **Instrument.** The split-melt test: one melt, one powder, split by size class into identical lots, consolidated by
  hot pressing at 0 T and 9 T, SPS, and laser remelting (cold spray as the route that keeps the powder's
  microstructure).
- **The 9 T arm, as Edison 01 framed it:** a controlled perturbation of the transfer law, not the reason to use a new
  press. The boundary pressure from susceptibility anisotropy scales as Δχ·B²/(2μ₀): Molodov and Bozzolo (2010) estimated
  2.0 kJ/m³ in Zr at 17 T, about 0.6 to 0.7 kJ/m³ at 9 T, against about 16 kJ/m³ of curvature pressure for 5 µm
  grains. So the field can bias which grains grow; it won't drive densification. At ORNL, 9 T raised a steel's
  austenite start by about 55 to 60 °C while pure Al's melting point moved 1 °C (Kesler 2022).
- **Powders for the field arm.** Cubic Al as the null (no orientation-selective force), hcp Zn as the positive control,
  then a Cu-rich Cu–Co powder if a magnetic second phase can be made. The preliminary field-pressure numbers favour Bi
  (about 5× Zn's push, melting at 271 °C) as the positive control, compared on texture or on coarsened grains. Mn–Al and Mn–Bi respond strongly but are a
  stretch for the induction module.
- **Falsified if** the retained state depends only on time at temperature, whatever the powder carried in; for the
  field, if 9 T moves the cubic null or leaves the Zn control unchanged. A well-powered null is a result.
- **Novelty.** Melt-spun MnBi has been compacted and then field-annealed (Gabay 2020), so "first field treatment of
  consolidated rapid-solidification feedstock" is out. Matched 0 T and 9 T hot pressing of the same atomized powder,
  with each state variable's inheritance measured, was not found.
- **To confirm with Marx:** which lab has the press, whether outside users can get time on it, and its real
  specifications (both transcripts heard "2000 MPa", which seems too high for a hot press).

### 4. Shape: when does a powder's shape stop mattering?

- **Challenge.** Powder is made spherical because blades spread spheres, not because consolidation needs them
  (Edison: sphericity is "a useful default for dry, mechanically recoated powder, not a physical requirement for making
  dense metal"). Every published comparison also changed size, oxide or spreading, so shape alone has rarely been
  tested.
- **Question.** Which shape descriptors predict packing, contacts, absorption and fusion, and at what energy does
  melting erase them? Do solid-state routes keep them?
- **Instrument.** A fluidized layer removes the blade, so rePowder spheres and the same spheres milled into flakes can be
  laid down the same way, at matched size and oxide. A sintered twin layer shows what solid-state routes keep.
- **Null hypothesis: his.** "For LPBF ... you're already going through melt, so I'm not sure how much it matters." If
  shape changes nothing at matched packing, that still frees non-spherical feedstock for fully melted routes.
- **Risk.** Fine, cohesive (Geldart C) powders channel unless vibrated or sonicated (Xu and Zhu 2006).

## The two Edison checks for this pass

Sent at 04:26 UTC on 2026-10-07 and fetched at 04:58: [`edison/queries.json`](edison/queries.json),
[`edison/tasks.json`](edison/tasks.json), answers with reference lists in [`edison/results/`](edison/results/). Both
carry his words as context.

**01, strong magnetic fields during consolidation of rapidly solidified powder** (for idea 3):
[`01-magnetic-field-consolidation-of-rapidly-solidified-powder.md`](edison/results/01-magnetic-field-consolidation-of-rapidly-solidified-powder.md).

- What strong static fields do is established, case by case: they drive boundaries in non-cubic crystals (Bi and Zn
  bicrystals; Zr at 17 T), shift transformations in ferromagnetic systems (ORNL, 9 T), change diffusion (Co into Cu at
  6 T, through the prefactor) and precipitation (Fe–1Cu: more at 5 T, not at 10 T), and align anisotropic particles
  before sintering (Suzuki and Sakka, alumina at up to 10 T).
- Nothing shows that 9 T generally preserves supersaturation or nanoscale dispersoids during hot pressing.
- The closest precedent is melt-spun MnBi, compacted and then field-annealed (Gabay 2020): the field came after
  densification. A matched 0 T and 9 T hot pressing of the same atomized powder was not found, as a bounded search.
- No public record of an Army 9 T hot press turned up. The 9 T equipment it found is ORNL's thermomagnetic and thermal
  analysis systems, not a press. Treat Marx's description as a lead to confirm with him.
- Its first comparison: cubic Al (null), hcp Zn (positive), then Cu-rich Cu–Co if a magnetic phase can be made; Mn–Al
  and Mn–Bi as high-risk extras.

**02, phase selection from size-sorted droplets, and transfer to other processes** (for idea 2):
[`02-phase-selection-from-size-sorted-droplets-and-transfer.md`](edison/results/02-phase-selection-from-size-sorted-droplets-and-transfer.md).

- Verdict: "the broad idea has substantially been done". Drop tubes, impulse atomization and gas-atomized size classes
  have mapped phases against droplet size since the 1990s (Norman 1997; Henein; Ilbagi 2011), and Sahoo's 2026 Alberta
  thesis puts impulse-atomized Al–10Si–0.4Sc and laser data on process-unified maps.
- It is "incorrect" to say the maps are only binary: Fukumoto and Kurz (1999) did ternary Fe–Cr–Ni, and Mohammadpour
  and Phillion (2020) did IN625 against LPBF. The narrower and true point: each map is calibrated to its own alloys
  and process. The deck now says that.
- Autonomous mapping of non-equilibrium phase boundaries also exists (Ament 2021, Bi₂O₃ by laser spike annealing).
- Not found: a model trained only on calibrated droplet outcomes, frozen, and used to predict held-out compositions
  and composition-matched LPBF tracks and castings without refitting. That is the defensible question, and idea 2 is
  now pitched as that test.
- Cautions it adds: matching cooling rate is not enough to transfer (a melt pool has a substrate, varying G and V, and
  remelting); keep cooling history and undercooling separate; read the first solid phase, not later transformations.

## What was dropped, and what stays in the private source repo

- **The LPBF AC-field idea** is out of the deck. Its animation (`lpbf_field`) and
  the Edison 03 digest stay in the private source repo. The useful core, a field as a non-thermal knob, moved to idea 3's 9 T arm,
  where the driving force is calculable and the thermal control is easy to match.
- **ODS as the goal** is out. The ODS animations (`ods_a_charge`,
  `ods_b_inflight`, `ods_c_gravity`)
  stay in the private source repo, and the in-chamber doser module from `ods_c_gravity` is idea 1's instrument.
- **The fluidized bed** stays, as idea 4's instrument rather than the idea.

## Theory, simulation and experiment (preliminary runs, 2026-10-07)

Each idea is answered the same way: theory sets the axes and the null, simulation turns it into predictions for this
instrument with error bars, and the experiment decides; the frozen model's failures are the transferable result. Sterling
asked for Edison to pick the methods and for simple open-source runs, with the commercial tools noted. The runs, their
assumptions and an Edison cross-check are in the simulation notes, which are not in this copy. The runs already change the
plan:

- **Capture.** For 50 nm oxides the four sieve classes straddle the predicted pushed/engulfed boundary, and the two
  classic models disagree exactly there. The Cu and Mg runs are what tell them apart. SiC and TiC react in Al, and Y₂O₃
  in Al may react, so check particle stability with CALPHAD (Thermo-Calc TCOX or FactSage) before buying particles.
- **Selection.** Basilisk CFD of the film reproduces Lang's wavelength (179 µm) and drop size (54–56 µm against 61 µm).
  In 2-D, though, drops only left at 20 µm plate amplitude, so the plate's real amplitude needs measuring (laser
  vibrometer). CALPHAD puts the two Al–Fe eutectics 1.6 K apart, so the race is kinetic. The heat balance moves the
  Al–Fe screen from a worry to a number (above).
- **Inheritance.** A supersaturated Al–Sc powder spends its supersaturation on every heating path. What it passes on is
  a precipitate population set by the path: at the same 450 °C hold, a ramp leaves 14× more, 2.6× smaller Al₃Sc than
  instant heating. At 9 T the field's pressure is 40 to 10,000 times below curvature and pinning in fine powder. So the
  field arm should compare texture or coarsened grains, and Bi (about 5× Zn's push) may be the better positive control.
- **Shape.** Shape changes packing (0.60, 0.49 and 0.53 for spheres, flakes and rods) but not laser absorptance (0.68
  to 0.70 for 316L). Marx's null holds for optics, so the test should look at melting and sintering, at equal metal
  mass and matched porosity.

Each animation now ends with these results as "Preliminary" steps, and the deck carries a theory, simulation and
experiment strip under each question plus a closing slide.

## The animations

Each idea has one full-screen animation in the deck, made for this version
(the GIFs and their scripts are not in this copy; the YouTube links play them):

| Idea | Animation | Length | YouTube (unlisted) | Script |
|---|---|---|---|---|
| 1. Capture | `capture_map` | 54 s | https://youtu.be/tbzfOFQb9Ow | `capture_gifs.py` |
| 2. Selection | `phase_map` | 57 s | https://youtu.be/zvGsxNYv9k4 | `phase_gifs.py` |
| 3. Inheritance | `split_melt` | 53 s | https://youtu.be/NUcfQLVd_A4 | `consolidation_gifs.py` |
| 4. Shape | `shape_memory` | 57 s | https://youtu.be/kHODl_lU9-0 | `lpbf_gifs.py` (the fluidized-bed scene, retold) |

Each ends with two or three "Preliminary" steps showing the open-source results above. No caption names Marx, since
the videos are on YouTube; the speaker notes and this note do.

## Questions to take back to Marx

1. Does "one law for what the liquid captures" read as the "through interactions" answer he was after, or still too
   close to ODS?
2. The 9 T hot press: which lab, outside access, and the real temperature, pressure and die size.
3. For idea 2: does a blind test of a droplet-trained phase-selection model on laser tracks and castings read as
   fundamental to him, and how does he see it next to Beese's composition-path work?
4. For idea 4: is a law about when shape stops mattering fundamental enough, given that it is tested on a powder bed?
