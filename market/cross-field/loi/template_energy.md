# Letter of intent: energy template (E1 burner tips, E2 cooled vanes)

*DAL issue 639. Fill the brackets from the target's row in [`loi_targets.csv`](../loi_targets.csv) (columns
`letter_part`, `letter_volume`, `letter_qualification_route` and `letter_they_provide`). Keep the paragraphs for the
target's part, delete the other part's paragraphs and the italic labels, and delete the drafter's note. We draft the
letter; the signer edits it and puts it on their letterhead. Each part's letter is checked to stay at or under 400
words, about one page at 11 pt with 1-inch margins (`python market/cross-field/loi/build_loi_targets.py`).*

---

[Organization letterhead]

[Date]

To: [Proposal lead], [proposing organization], [city, state]
Re: Letter of intent for "[proposal title]", [agency, program and topic number]

Dear [Dr./Mr./Ms. last name],

[Organization] [owns / designs / services / tests] [the part family] for [plant, fleet or product]. We have read the
summary of "[proposal title]", in which your team will print and qualify [the part] on a desktop laser powder-bed
fusion machine (FT-1) and on partners' machines, with new alloys from small powder lots, in-situ monitoring and a
digital twin of each build.

<!-- PART:E1-h2-burner -->
*For `E1-h2-burner`, hydrogen-ready burner tips:*

**The part.** Our interest is printed nickel-alloy burner tips and premixer inserts for gas-turbine combustors that
burn hydrogen blends. As first articles we would review the University of Stuttgart's public micro-injector pilot
burner (342 holes of 250 µm), printed whole in 316L on FT-1 as a geometry check, and IN718 tips from a partner's
open-parameter machine, each checked by CT and flow test.

**Why it matters to us.** [In the signer's words: each step toward 100 % hydrogen raises flame speed and flashback
risk at the burner tip; tip life, oxidation or too few qualified suppliers limits us.]

**Qualification route.** We would accept the part through [our / our turbine maker's] material and process
specifications: ASTM F3055 or our own specification for the alloy, hydrogen-embrittlement tests for the fuel side
(ASTM G142), CT and flow checks of the holes, atmospheric and high-pressure rig tests for flashback, dynamics and
metal temperature at each hydrogen blend, then an engine test.
<!-- /PART -->

<!-- PART:E2-cooled-vane -->
*For `E2-cooled-vane`, cooled first-stage vanes:*

**The part.** Our interest is printed nickel-superalloy first-stage vanes and nozzle segments with internal cooling,
like the printed row-1 vanes now running in SGT-800 and 501F units. As first articles we would review a
trailing-edge coupon with its in-wall cooling channels, printed in 316L on FT-1 as a geometry check, and superalloy
crack coupons from a partner machine.

**Why it matters to us.** [In the signer's words: casting lead times, cooling air, inspection intervals (for
example from 24,000 to 32,000 hours), or alloys that crack when printed.]

**Qualification route.** We would accept the part through [our / the turbine maker's] material specification:
crack-free builds, heat treatment and HIP, tensile, low-cycle fatigue and creep-rupture tests (ASTM E139) to
[hours] at [temperature], then one unit run through a full inspection interval.
<!-- /PART -->

**Volume.** If the part meets these requirements, we expect to need about [N] [parts or vane sets] a year for
[plant, fleet or product], from about [year]. This estimate is for planning only and is not a commitment to buy.
<!-- VOL:E1-h2-burner -->[Drafter's note, delete before sending: Per year, premix burners, any route: 12,605-32,760 (mid 20,920); university and national-lab burner rigs, printed research burners and injectors a year (rig articles like the stand-in): 5-60 (mid 20) [thread 1's part_volumes.csv @9eb8c200, DAL issue 636; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL -->
<!-- VOL:E2-cooled-vane -->[Drafter's note, delete before sending: Per year, row-1 vane segments, any route: 19,800-65,600 (mid 33,800); foundries and AM suppliers, printed row-1 segments a year (the printed share of the rows above): 50-1,500 (mid 300) [thread 1's part_volumes.csv @9eb8c200, DAL issue 636; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL -->

**What we would provide.** During the project we intend to provide:

- [requirements and acceptance criteria: metal temperature, oxidation and creep life, flashback margin]
- [a releasable reference geometry, or agreement that a public one is representative, under NDA where needed]
- [test support: rig time, retired hardware for sectioning, or inspection findings]
- [matching funds or in-kind hours, if the program asks for cost share]
- [a technical point of contact for project reviews]

This letter states our interest and intent only. It is not a contract, a commitment to buy, or an endorsement.
[Add any statement the signer's office requires.]

Sincerely,

[Name]
[Title], [Organization]

---

### Before sending an energy letter

- **Read the call's letter rules first, and use its wording.** Some calls take letters of support, some only
  letters of commitment or collaboration, and some have their own form. NSF's PAPPG (24-1, II.D.2.i(iii)) limits
  letters of collaboration to the intent to collaborate and returns proposals with letters of support the
  solicitation did not ask for ([PAPPG](https://www.nsf.gov/policies/pappg/24-1/ch-2-proposal-preparation)). The
  lab's Genesis Mission application (DOE, DE-FOA-0003612) allowed only letters of commitment from team members and
  two-sentence letters of collaboration or access, with no endorsements (Appendix 7 of
  `genesis-mission-proposal/flaime-genesis-proposal.tex`). For a call like that, cut the letter to its "What we
  would provide" sentence.
- **Plant owners state a need, not an order.** A utility's parts are bought through its turbine maker or an
  aftermarket supplier under service agreements, and a public power agency (such as IPA) may need its management
  or board to approve any letter. Ask for a statement of need, operating data it can release and access to retired
  hardware, and leave purchase language out.
- **Turbine makers and aftermarket suppliers** usually answer through a technology or university-relations office
  and may want an NDA before naming requirements. A letter naming a public geometry they accept as representative is
  worth more than one promising drawings that never arrive.
- **Government signers** (a national laboratory's creep-testing group, a DOE office) can state an interest and an
  intent to collaborate, but not a purchase or an endorsement: federal employees may not use their position to
  endorse any product, service or enterprise
  ([5 CFR 2635.702(c)](https://www.ecfr.gov/current/title-5/chapter-XVI/subchapter-B/part-2635/subpart-G/section-2635.702)).
  National-laboratory letters go through the laboratory's partnerships office.
- **FT-1 prints AlSi10Mg and 316L today.** Its prints are 316L geometry checks; IN718 tips and superalloy coupons
  come from a partner's machine (the University of Utah's open-parameter Aconity MIDI, or a production machine).
  Keep the signer's edits from moving them onto FT-1.
- **Keep it true.** No volume, test or money the signer hasn't agreed to; leave a bracket empty before guessing.
- **Nothing private goes in this public repo.** Signed letters, contact details, quotes and partner terms stay in the
  proposal's private folder (see CLAUDE.md).
