# Is ultrasonic atomization too mature for ARO Synthesis and Processing? (private issue 89)

Question from Sterling, 2026-10-06, during Jacob Marx's talk: does ultrasonic atomization
for metal AM count as too mature to be in scope for ARL-BAA-0013 (Synthesis and
Processing of Materials, TPOC Jacob C. Marx)?

## Short answer

It is in scope, but it can't be the pitch. As a way to make powder, ultrasonic
atomization is established: there is a commercial lab instrument, 200+ alloys have
been run, and the vendor sells an autonomous version. A white paper whose deliverable
is powder, or a better atomizer, reads as process development. The science is not
mature. The droplet-formation mechanism is still open (NSF funded a project on exactly
that in September 2026), and the materials side has barely been studied: what phases
and microstructures the ultrasonic, cavitation, and plasma history produces, and
whether they carry through into a bulk part. The BAA text covers this case
explicitly.

## What the BAA actually says

Live ARL-BAA-0013 text, read from the portal on 2026-10-06 and word-for-word identical
to the Dec 2024 PDF (see the issue-89 portal-check branch):

> Advanced Methods for Structural Materials Processing supports research focused on
> developing alternatives to conventional methods ... Potential research should involve
> exploring new means and forces in order to establish the technical foundation for new
> processing methods for structural materials, **or further exploring the underlying
> mechanisms of existing advanced manufacturing methods to enhance their capabilities.**
> Examples ... include but are not limited to: ultrasonic arrangement, plasma
> manipulation and interactions, biological and novel molecular precursors, and
> electromagnetic field interactions.

- The phrase after "or" is the answer: established AM methods are in scope when the
  work is about their mechanisms.
- **"Ultrasonic arrangement" most likely means acoustic patterning, not atomization.**
  That is ultrasound-directed self-assembly, where a standing wave arranges particles or
  fibers in a resin before curing. ARO funded this at Utah: Raeymaekers and Guevara
  Vasquez, contracts W911NF-14-1-0565 and W911NF-16-1-0457, still acknowledged in a
  2024 paper. Utah described it as work "with the Army to develop a scalable material
  synthesis technique". The acknowledgments don't name the ARO program. Marx's
  predecessor in this program, Michael Bakas, gave an ARO seminar at Utah ME in 2018.
  So "ultrasonic" in the BAA is not a pointer to atomization. It isn't a barrier
  either, since the list is "not limited to".
- The rePowder already has two of the four named examples built in: ultrasonic
  excitation, and plasma or arc melting ("plasma manipulation and interactions").
  Adding a field (Oliver Johnson's idea) brings in a third, "electromagnetic field
  interactions". Caveat: BYU's unit has only the induction module (Sterling,
  private issue 89), so today it brings ultrasonics only. Plasma needs AMAZEMET's
  plasma head, or a separate plasma jet through a chamber port as in the
  in-flight doping note (not in this copy).
- Marx's own slide 12 shows the pattern he likes. Under "Controlling Material
  Interfaces" his example is gas alloying of functionally graded Ti-6-4/TiN in DED
  (*Additive Manufacturing* 122, 2026). DED is a mature process. What is new there is a
  knob (reactive gas) and a mechanism question (gradients and interfaces), not the
  machine.

## How mature is it as technology?

- **Old idea, recent tool.** Molten-metal ultrasonic atomization dates to the 1960s
  (Lierke and Grießhammer, *Ultrasonics* 5, 224, 1967,
  [doi:10.1016/0041-624X(67)90066-2](https://doi.org/10.1016/0041-624X(67)90066-2)). The
  sonotrode-plate lab instrument came from AMAZEMET, a 2019 spin-off of Warsaw
  University of Technology, after founder Łukasz Żrodowski rebuilt the method in 2016
  for his PhD ([about](https://www.amazemet.com/about/)).
- **Commercial and widely installed.** rePowder comes in 20, 40, and 60 kHz versions
  (d50 about 35 to 100 µm), with induction, arc/plasma, and in-development laser
  melting. It makes batches from a few grams up to several kg per day, and AMAZEMET
  says it has run "more than 200 alloys"
  ([rePowder](https://www.amazemet.com/repowder/)). The customer logos include NASA,
  ORNL, Northwestern, and Georgia Tech, and JHU, TUM, Chemnitz, EMPA, and now BYU have
  units. Louisville bought "an ultrasonic atomization and alloying platform" on NSF MRI
  2216352 in 2022.
- **Autonomy is not new either.** AMAZEMET showed an AI-driven autonomous rePowder,
  with machine-vision melt control, at Formnext 2025
  ([3D Printing Industry](https://3dprintingindustry.com/news/amazemet-unveils-ai-driven-autonomous-ultrasonic-atomization-at-formnext-2025-246184/)).
  "Self-driving atomizer" is therefore not a differentiator.
- **Not an industrial production route.** Industrial powder is still gas, plasma, and
  water atomization. Ultrasonic atomization fills the niche of small batches and new
  alloys.

## How mature is it as science?

- **Small, young literature.** OpenAlex title search on 2026-10-06 for "ultrasonic
  atomization/atomisation" or "ultrasonic plasma atomization" combined with a
  metal/powder term found 119 papers in total. 32 are from before 2017, and the yearly
  count since then is 1, 2, 0, 3, 4, 2, 9, 15, 21, 30 (2026 is a partial year). The
  same query for gas atomization finds 1,231 papers, running at about 50 to 75 a year.
  The field is growing fast from a small base.
- **The droplet-formation mechanism is openly unresolved.**
  - NSF CBET award 2534221 (Fabien Evrard, UIUC, started 2026-09-01, $350k) states
    "the mechanisms responsible for droplet formation during ultrasonic atomization are
    still not fully understood." It tests three hypotheses: capillary waves,
    sub-surface cavitation, or both together
    ([award](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2534221)).
  - Priyadarshi et al., *Additive Manufacturing* 83, 104033 (2024) used synchrotron
    imaging at APS with AMAZEMET co-authors. They reported that "inertial cavitation
    events interfered with the capillary waves across the interphase boundary,
    puncturing and breaking the boundary to produce atomized mist", and that this was
    the first time cavitation had been seen during atomization
    ([OSTI](https://www.osti.gov/pages/biblio/2305770)).
- **Processing to microstructure is barely mapped.** The 2026 UCI work on 17-4 PH for
  cold spray found that process parameters "systematically influence powder
  impurities concentration and internal porosity", with gas content pointing to a
  cavitation-driven mechanism (Ross, Tran, Gavrilita, Mumm, Valdevit, WorldPM 2026,
  NSF DMREF 2522673, [PAR](https://par.nsf.gov/biblio/10703311)). Most other papers
  only characterize powder (PSD, sphericity, oxygen, flowability) one alloy at a time.

## Who already funds it, and for what

| Funder | Award | Framing |
|---|---|---|
| ONR | UCSB, Daniel Oropeza, July 2024, "Predictive Ultrasonic Atomization for Small-Batch, High-Yield Metal Powder Synthesis" ([news](https://oropeza.materials.ucsb.edu/news/onr-research-grant-award)) | Process to powder: "correlate metal powder characteristics with ultrasonic atomization process parameters" |
| NSF CBET | 2534221, UIUC, 2026 | Fluid mechanics of droplet formation, by simulation |
| NSF DMREF | 2522673, Lehigh/UCI/CMU, 2025 ($2.0M) | Materials for rotating detonation engines; the UCI ultrasonic-atomization powder paper above acknowledges it |
| NSF MRI | 2216352, Louisville, 2022 | Instrument purchase |

None of these is the ARO materials question. ONR has the process-to-powder map, and NSF
has the droplet physics. The open piece for Marx is processing to microstructure to bulk
properties.

## What reads as in scope for Marx, and what doesn't

**Likely out of scope**, or better sent to ONR, NSF CMMI, or the new ARL-BAA-0107
(applied, TRL 3 to 6):
- Powder yield, PSD, sphericity, or flowability optimization, even if autonomous.
- "First ultrasonically atomized powder of alloy X for LPBF."
- Atomizer engineering, such as a new sonotrode or melting module.
- Pure droplet fluid mechanics with no microstructure question.

**Likely in scope**, with the atomizer as the instrument:
1. **Size-resolved phase selection (thrust 1).** At a fixed frequency a sonotrode
   gives a fairly narrow droplet-size class, and changing frequency (20, 40, 60 kHz)
   changes the class. Droplets fall slowly through still gas, so cooling rate follows
   size and gas. That makes it a cleaner variable than gas atomization's broad
   size and velocity spread for asking how undercooling and cooling rate select
   metastable phases or supersaturated solid solutions. This matches "kinetic
   mechanisms governing phase transformations" and "new routes ... to phases".
2. **Cavitation and the ultrasonic field as a solidification knob (thrust 2,
   external fields).** Does cavitation in the melt film seed nucleation, refine
   droplet microstructure, or trap gas? Separate it from thermal effects with matched
   controls: same droplet size, different amplitude or melting mode.
3. **Coupled fields.** Add a magnetic or AC electric field to the plasma/arc plus
   ultrasonic system and ask whether it changes droplet chemistry, phase, or oxide
   shell (with Oliver Johnson). This covers "plasma ... interactions" and
   "electromagnetic field interactions" in one setup. On BYU's induction-only
   unit, start with the field alone; the plasma half waits for the plasma head.
4. **In-flight interfaces.** The reactive-gas nitride/oxide shell idea from the
   earlier issue-89 notes, matching his "Controlling Material Interfaces" slide.

**Watch the carry-through to bulk.** His program is about bulk structural materials,
and LPBF fully remelts the powder, so a metastable phase made in the droplet is erased
in an LPBF part (only chemistry and oxide content survive). If the claim is that the
droplet's microstructure matters, consolidate in the solid state: field-assisted
sintering/SPS, HIP, or cold spray. That also ties in his external-fields and sintering
interests. Use LPBF only when the question is about chemistry or interfaces that
survive melting.

## Worth asking him directly

- "Your BAA text says 'ultrasonic arrangement'. Did you mean acoustic patterning, or
  would ultrasonic atomization count?"
- "If the atomizer is the instrument and the deliverable is a phase-selection or
  field-effect mechanism, is that a better fit here or with ONR?"
