# Letter of intent: one-page template

*DAL issue 573. Fill the brackets from the target's row in [`loi_targets.csv`](loi_targets.csv) (columns
`letter_part`, `letter_volume`, `letter_qualification_route`, `letter_they_provide`) and the part's draft in
[`loi_letters.md`](loi_letters.md). We draft it, the signer edits it and puts it on their letterhead. Keep it to one
page: with this opening and closing, each part's letter runs 292 to 346 words and fills about three quarters of a
page at 11 pt with 1-inch margins (rendered 18 Dec), and the build fails if one passes 400 words.*

---

[Organization letterhead]

[Date]

To: [Proposal lead], [proposing organization], [city, state]
Re: Letter of intent for "[proposal title]", [agency, program and topic number]

Dear [Dr./Mr./Ms. last name],

[Organization] [makes / buys / sustains / tests] [the part family] for [program, product or fleet]. We have
read the summary of "[proposal title]", in which your team will print and qualify [the part] on a desktop laser
powder-bed fusion machine, with [new alloys from small powder lots / in-situ monitoring and closed-loop control /
a digital-twin campaign from alloy discovery to qualification].

**The part.** Our interest is [letter_part]. As a first article we would review [the FT-1 piece, e.g. "the
36 mm injector face core"], built and inspected as described in the proposal.

**Why it matters to us.** [One or two sentences in the signer's words: lead time, cost, a part that corrodes
or cracks, an alloy that limits the design, too few qualified suppliers.]

**Volume.** If the part meets the requirements below, we expect to need about [N] units a year for [program],
from about [year]. This estimate is for planning only and is not a commitment to buy. [Drafter: agree N with the
signer, using the market estimate and target-specific figures in `letter_volume`; delete this note.]

**Qualification route.** We would accept the part through [letter_qualification_route]. Before we would install
or fly it, we would need [the tests and specimen counts that matter to the signer].

**What we would provide.** During the project we intend to provide:

- [drawings, or a releasable reference geometry, under NDA where needed]
- [requirements and acceptance criteria]
- [test support: facility, hours or test slots]
- [matching funds or in-kind support, $ or hours, if the program asks for cost share]
- [a technical point of contact for the project reviews]

This letter states our interest and intent only. It is not a contract, a commitment to buy, or an endorsement
[for government signers: "by the U.S. Government"]. [Add any export-control or release statement the signer's
office requires.]

Sincerely,

[Name]
[Title], [Organization]

---

### Before sending a draft

- **Check the solicitation's letter rules first.** Programs differ: some want letters of support, some accept
  only letters of commitment, and some have a form of their own. Use their wording when there is one.
- **AFWERX and SpaceWERX SBIR/STTR** (checked 2026-12-17 and 18): a Phase I open-topic proposal expects no particular
  customer, and letters are not required
  ([Phase I FAQ, July 2025](https://afwerx.com/wp-content/uploads/20250702_Ventures_Open_Topic_Phase_I_FAQs_update_CLEARED_AFRL-2025-3235.pdf));
  the May 2025 memorandum FAQ adds that support letters are not graded.
  For Phase II, the last form we read (the 25.5 Release 9 Direct-to-Phase-II open topic) is a Government
  Engagement Memorandum in AFWERX's own format. It is mandatory, it names an Air Force or Space Force "primary
  customer organization" that would manage any Phase III, and it takes one CAC-enabled digital signature from a
  DAF or DoD civilian or military member; submissions without that signature are not accepted
  ([form](https://afwerx.com/wp-content/uploads/AFWERX-SpaceWERX-Gov-Engagement-Memorandum_AFRL-2025-2801-2-1.pdf);
  it replaced a three-signature customer memorandum, per the
  [May 2025 FAQ](https://afwerx.com/wp-content/uploads/20250512_Ventures_Cust_Memo_FAQs_update_CLEARED_AFRL-2025-2477.pdf)).
  The form says it is for that release only, so use the current release's form. The April 2026 Q&A expects no
  format changes to proposal packages after the 2026 reauthorization, and says current DAF topics come with
  program-office support built in
  ([Q&A](https://afwerx.com/wp-content/uploads/26-0423-SBIR_STTR-Reauthorization-Webinar-QA-_Final-1.pdf)).
  AFWERX's Apr 2026 slides ask for market-based evidence of a specific customer problem, and say the
  reauthorization (through FY2031) lets agencies take STTR applicants straight to Phase II, so a university-partnered
  STTR may need the memorandum from the start
  ([slides](https://afwerx.com/wp-content/uploads/Post-Reauth-Webinar_CLEARED_AFRL-2026-1966-2.pdf)). Its
  Strategic Breakthrough awards (its PY26.3.2 FAQ, Aug 2026) are follow-on Phase II awards of up to $30M over at
  most 48 months, for a small business that has completed a Phase II. They need 1:1 matching funds (at least 20% of
  the match from new DoW funds outside SBIR/STTR), market research, and a written commitment of acquisition or
  follow-on funding from an official with Program Acquisition Executive (PAE) authority or higher, confirming a
  high-priority operational need and that the technology will enter the component's planning and budgeting
  ([FAQ](https://afwerx.com/wp-content/uploads/00b-Final-PA-Approved-PY26.3.2-SBT-FAQs.pdf)). A customer's letter
  of need is the market evidence AFWERX asks for; only such an official can give that commitment.
  For P5 the natural signer is the F-22 program office at Hill or the Ogden ALC: this template's text becomes
  the memo's content, and company letters count only as support. AFLCMC's Fighters and Advanced Aircraft
  Directorate page now shows a Portfolio Acquisition Executive above the F-22 Division (read Dec 2026); ask AFWERX
  whether that office is the PAE its FAQ means.
- **NSF and DOE calls may allow only short letters.** NSF's PAPPG (24-1, II.D.2.i(iii)) limits letters of
  collaboration to the intent to collaborate, with no endorsement, and returns proposals with letters of support the
  solicitation did not ask for ([PAPPG](https://www.nsf.gov/policies/pappg/24-1/ch-2-proposal-preparation)). NSF
  says its Guidance on Financial Assistance replaces PAPPG 24-1 in early 2027
  ([NSF](https://nsf.gov/policies/pappg), read 18 Dec 2026); for later calls, check its letter rules. The
  lab's Genesis Mission application (DOE, DE-FOA-0003612, Apr 2026) could include only letters of commitment from
  team members and two-sentence letters of collaboration or access ("If your application ... is selected for
  funding ..., it is my intent to collaborate in this research by [one sentence]. Thank you for the opportunity to
  participate."), and no endorsements (Appendix 7 of `genesis-mission-proposal/flaime-genesis-proposal.tex`). For
  such a call, cut the letter to its "What we would provide" sentence.
- **Government signers** can state a need and an intent to evaluate, but not a purchase or an endorsement:
  federal employees may not use their position or title to endorse any product, service or enterprise
  ([5 CFR 2635.702(c)](https://www.ecfr.gov/current/title-5/chapter-XVI/subchapter-B/part-2635/subpart-G/section-2635.702)).
  Leave the volume as the program's need, not an order.
- **Keep it true.** No volume, test or money the signer hasn't agreed to. Leave a bracket empty before
  guessing.
- **Nothing private goes in this public repo.** Signed letters, contact details, quotes and partner terms stay in
  the proposal's private folder (see CLAUDE.md).
