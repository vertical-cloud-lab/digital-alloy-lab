# Letter of intent: nuclear template (N2 irradiation capsules, N1 debris filters)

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

[Organization] [designs / buys / irradiates / tests] [the part family] for [reactor, fleet or program]. We have read
the summary of "[proposal title]", in which your team will print and qualify [the part] on a desktop laser
powder-bed fusion machine (FT-1) and on partners' machines, with new alloys from small powder lots, in-situ
monitoring and a digital twin of each build.

<!-- PART:N2-irradiation-capsule -->
*For `N2-irradiation-capsule`, irradiation-test capsules:*

**The part.** Our interest is printed stainless-steel (316L or 316H) housings and parts for irradiation-test
capsules, such as Oak Ridge National Laboratory's printed 316H rabbit capsule for HFIR. As a first article we would
review a whole capsule housing and end cap printed on FT-1, with dimensional, weld and burst checks.

**Why it matters to us.** [In the signer's words: lead time and cost per capsule, or custom shapes for instrumented
or high-temperature experiments.]

**Qualification route.** Capsule hardware would be accepted through the reactor's experiment safety basis under
NQA-1: material certification, dimensional and weld inspection, burst tests, then a first irradiation of a capsule
with low-risk specimens. An irradiation in ATR or HFIR would be proposed through NSUF's CINR access-only topic.
<!-- /PART -->

<!-- PART:N1-debris-filter -->
*For `N1-debris-filter`, debris-filtering bottom nozzles:*

**The part.** Our interest is printed debris-filter strips and bottom-nozzle plates for light-water-reactor fuel
(316L, Alloy 718 or low-cobalt 718), like Westinghouse's public AMBN. As first articles we would review a full-size
8 x 3-cell filter strip and strut coupons from 0.3 to 1.0 mm, printed in 316L on FT-1, then 718 strut coupons from a
partner's open-parameter machine.

**Why it matters to us.** [In the signer's words: debris-related fuel failures, cobalt limits, or a finer filter at
the same pressure drop.]

**Qualification route.** Through the fuel vendor's design and material specifications under 10 CFR 50 Appendix B:
debris-capture and pressure-drop tests in a flow loop, strength and handling tests, ASTM F3055 for printed 718,
autoclave corrosion and irradiated tensile tests, then a 10 CFR 50.59 evaluation with lead use assemblies and
post-irradiation examination.
<!-- /PART -->

**Volume.** If the part meets these requirements, we expect to need about [N] [capsules or assemblies] a year for
[reactor, fleet or program], from about [year]. This estimate is for planning only and is not a commitment to buy.
<!-- VOL:N2-irradiation-capsule -->[Drafter's note, delete before sending: Per year, test-reactor capsules, US, any route: 192-810 (mid 455); test-reactor operators: ORNL (HFIR), HFIR rabbits a year (hydraulic-tube and target-region): 150-600 (mid 350); AM makers of capsules, printed capsules and liners a year: 40-200 (mid 100) [thread 1's part_volumes.csv @9eb8c200, DAL issue 636; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL -->
<!-- VOL:N1-debris-filter -->[Drafter's note, delete before sending: Per year, bottom nozzles and lower tie plates, world: 16,900-21,200 (mid 19,030); utilities: US PWR, PWR bottom nozzles loaded a year in the US: 3,000-3,300 (mid 3,130); AM suppliers, printed nozzles, filters and flow plates a year: 300-1,000 (mid 600) [thread 1's part_volumes.csv @9eb8c200, DAL issue 636; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL -->

**What we would provide.** During the project we intend to provide:

- [requirements and acceptance criteria: capsule envelope and safety-basis checks, or filter strut size, alloy and
  cobalt limit]
- [a releasable reference geometry, or agreement that a public one is representative]
- [test support: flow-loop or burst tests, an irradiation slot through an NSUF award, or post-irradiation examination]
- [matching funds or in-kind hours, if the program asks for cost share]
- [a technical point of contact for project reviews]

This letter states our interest and intent only. It is not a contract, a commitment to buy, or an endorsement. It
contains no export-controlled information. [Add any statement the signer's office requires.]

Sincerely,

[Name]
[Title], [Organization]

---

### Before sending a nuclear letter

- **Pick the NSUF route before asking for a capsule letter.** NSUF's rapid-turnaround calls (about two a year,
  executed within 9 months; a Super RTE call once a year, within 12) do not cover irradiations in ATR, MITR, TREAT or
  HFIR "due to expense/duration" (NSUF's RTE program slides, 2026 annual program review,
  [NRDS](https://nrds.inl.gov/dataset/ae5f9832-9b89-4809-892c-39e0ba2f30a5)). An RTE fits ion irradiation or
  post-irradiation examination of printed coupons. A capsule irradiation in a test reactor goes through the annual
  CINR call's NSUF-2 topic, "NSUF Access Only", open to university-, laboratory- or industry-led proposals, with no
  R&D funding
  ([NSUF user access opportunities, 2026](https://nrds.inl.gov/dataset/d8790f41-cbdd-438a-89f1-5c2158bdfd45/resource/846661fa-0806-4917-8366-c27b809b78e2/download/nsuf-user-access-opportunities-foundations-of-irradiations-2026.pdf)).
  The RTE slides list, as a common issue, proposals found infeasible after submission because the investigator had
  not contacted the facility first, so talk to the facility before asking for the letter.
- **National laboratories and DOE offices** can state an interest and an intent to collaborate, but not an
  endorsement
  ([5 CFR 2635.702(c)](https://www.ecfr.gov/current/title-5/chapter-XVI/subchapter-B/part-2635/subpart-G/section-2635.702)).
  Their letters go through the laboratory's partnerships office. Name no laboratory staff in this repo.
- **Utilities and fuel vendors** are NRC licensees and suppliers under 10 CFR 50 Appendix B. A letter of interest does
  not commit them to a 50.59 evaluation or to loading anything; ask for a statement of need, the strut-size range and
  alloys to screen, and test criteria they can release.
- **Public information only.** Use only public geometry and data; nothing export-controlled, nothing restricted
  under 10 CFR Part 810, and nothing on naval nuclear propulsion.
- **Read the call's letter rules first.** NSF's PAPPG (24-1, II.D.2.i(iii)) limits letters of collaboration to the
  intent to collaborate ([PAPPG](https://www.nsf.gov/policies/pappg/24-1/ch-2-proposal-preparation)); for a DOE call
  that takes only two-sentence letters of collaboration (as the lab's Genesis Mission application did, Appendix 7 of
  `genesis-mission-proposal/flaime-genesis-proposal.tex`), cut the letter to its "What we would provide" sentence.
- **FT-1 prints AlSi10Mg and 316L today.** Capsule parts in 316L, and in 316H from the lab's atomizer, print on it;
  FT-1 is 11-15 mm tall, so the 64 mm capsule prints whole only lying down. The 718 filter coupons come from a
  partner's open-parameter machine (the University of Utah's Aconity MIDI). Keep the signer's edits from moving
  them onto FT-1.
- **Keep it true, and keep private material out of this public repo** (see CLAUDE.md).
