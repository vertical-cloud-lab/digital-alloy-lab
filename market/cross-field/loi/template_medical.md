# Letter of intent: medical template (I1 interbody cages, I3 patient-specific implants)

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

[Organization] [designs and sells / makes / plans and prints / tests] [the device family] for [product line or
service]. We have read the summary of "[proposal title]", in which your team will print and qualify [the device] on a
desktop laser powder-bed fusion machine (FT-1) and on partners' machines, with new alloys from small powder lots,
in-situ monitoring and a digital twin of each build.

<!-- PART:I1-interbody-cage -->
*For `I1-interbody-cage`, porous titanium interbody cages:*

**The part.** Our interest is printed porous Ti-6Al-4V ELI interbody fusion cages, lumbar and cervical. As first
articles we would review lattice coupons and whole cages the size of Stryker's public Tritanium PL reference (28 x 9 x
9.9 mm), printed on a finer-spot partner machine, with strut size and porosity measured against the design, and
316L geometry checks printed on FT-1.

**Why it matters to us.** [In the signer's words: lattice consistency from lot to lot, supplier capacity, cost per
cage, cleaning of the lattice, or a new size that needs new tests.]

**Qualification route.** We would add a cage from this process through an FDA 510(k) (21 CFR 888.3080), argued from
a worst-case device and build orientation under FDA's 2017 guidance on additively manufactured devices: ASTM F3001
material, F2077 static and dynamic tests, F2267 subsidence, F1854 porosity, cleaning validation and ISO 10993.
<!-- /PART -->

<!-- PART:I3-patient-specific -->
*For `I3-patient-specific`, patient-specific implants:*

**The part.** Our interest is patient-specific titanium plates and implants designed from each patient's CT, such as
KLS Martin's public IPS mandible plate. As first articles we would review Ti-6Al-4V plates printed on a partner's
machine from a de-identified geometry, with the per-part checks the proposal describes, and 316L geometry checks
printed on FT-1.

**Why it matters to us.** [In the signer's words: turnaround per case, inspection cost per part, or how far a new
geometry may move inside the cleared design envelope.]

**Qualification route.** We would accept parts within a cleared design envelope (510(k), as for KLS Martin's
K163579 or Walter Reed's K253116) or under a humanitarian device exemption, with ASTM F3001 or F67 material, ASTM
F382 bending tests on worst-case plates, and a check that each new geometry stays inside the envelope.
<!-- /PART -->

**Volume.** If the device meets these requirements, we expect to need about [N] [devices or cases] a year for
[product line or service], from about [year]. This estimate is for planning only and is not a commitment to buy.
<!-- VOL:I1-interbody-cage -->[Drafter's note, delete before sending: Per year, metal interbody cages, US, any route: 250,000-450,000 (mid 330,000); spine device makers, printed porous titanium cages sold a year in the US (the printed share of the total): 100,000-360,000 (mid 181,500); contract manufacturers, printed cages made a year for spine makers by contract printers (share of the printed cages): 40,000-250,000 (mid 91,000) [thread 1's part_volumes.csv @9eb8c200, DAL issue 636; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL -->
<!-- VOL:I3-patient-specific -->[Drafter's note, delete before sending: Per year, patient-specific metal implants, US: 850-5,650 (mid 2,250); hospitals: mandible reconstruction, patient-specific mandible reconstruction plates a year (US): 500-3,000 (mid 1,200); hospitals: cranial plates, printed patient-specific titanium cranial plates a year (US): 100-750 (mid 300); hospitals: talus replacement (HDE), printed total talus replacements a year (US): 50-400 (mid 150) [thread 1's part_volumes.csv @9eb8c200, DAL issue 636; estimates]. Size the signer's own need against this and the target's own figure, if any, in the CSV's `letter_volume` column.]<!-- /VOL -->

**What we would provide.** During the project we intend to provide:

- [design requirements and acceptance criteria: lattice, strut size, porosity, or design-envelope limits]
- [a releasable or de-identified reference geometry, under NDA where needed; no patient information]
- [test support: mechanical testing, cleaning validation or inspection]
- [matching funds or in-kind hours, if the program asks for cost share]
- [a technical point of contact for project reviews]

This letter states our interest and intent only. It is not a contract, a commitment to buy, or an endorsement.
[Add any statement the signer's office requires.]

Sincerely,

[Name]
[Title], [Organization]

---

### Before sending a medical letter

- **Read the call's letter rules first, and use its wording.** NIH, NSF, DoD medical and DOE calls differ in which
  letters they accept. NSF's PAPPG (24-1, II.D.2.i(iii)) limits letters of collaboration to the intent to
  collaborate and returns proposals with letters of support the solicitation did not ask for
  ([PAPPG](https://www.nsf.gov/policies/pappg/24-1/ch-2-proposal-preparation)). For a DOE call like the lab's Genesis
  Mission application, which took only two-sentence letters of collaboration (Appendix 7 of
  `genesis-mission-proposal/flaime-genesis-proposal.tex`), cut the letter to its "What we would provide" sentence.
- **The letter is about research, not a cleared device.** It must not suggest that FDA has cleared anything made by
  the process. A maker states that it would evaluate cages or plates from the process through its own design
  controls and 510(k); it does not promise to buy them.
- **FT-1 prints AlSi10Mg and 316L today.** Its prints are 316L geometry checks. Titanium cages, lattice coupons and
  plates come from a partner's machine: a finer-spot machine for the cage lattices, whose struts (0.16-0.37 mm) are
  below FT-1's estimated 0.4 mm limit. Keep the signer's edits from moving them onto FT-1.
- **Contract manufacturers** (Zigg Design, and 3D Systems for I1) don't hold the 510(k). Write the qualification
  paragraph as what their customers' 510(k)s would need, and what the contract maker would check on printed
  blanks or cages it receives.
- **No patient information.** Geometry for I3 must be de-identified or synthetic before it leaves the hospital or
  maker, and no case details go in the letter.
- **Federal medical signers** (Walter Reed's 3D Medical Applications Center, the VA) can state an interest and an
  intent to collaborate, but not an endorsement
  ([5 CFR 2635.702(c)](https://www.ecfr.gov/current/title-5/chapter-XVI/subchapter-B/part-2635/subpart-G/section-2635.702)).
  Shared work usually needs an agreement such as a CRADA, so allow time for it.
- **Clinicians** may need their hospital's approval or a conflict-of-interest disclosure before signing for a device
  maker's or a lab's project; ask before drafting.
- **Keep it true.** No volume, test or money the signer hasn't agreed to; leave a bracket empty before guessing.
- **Nothing private goes in this public repo.** Signed letters, contact details, quotes and partner terms stay in the
  proposal's private folder (see CLAUDE.md).
