# Export control (ITAR and EAR) across the Vertical Cloud Lab

Requested in [#305](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/305): "look into this
from whole byu-vcl and DAL". Written 2026-11-30 by Claude from the public VCL repositories (files,
issues, PRs and comments) and the regulation text on eCFR, up to date as of 2026-11-25.

> **Not legal advice.** BYU's export-control office decides how an item is classified and whether a
> licence or a technology control plan is needed. This file is the map to take to that meeting.

## Short answer

- **ITAR barely touches the lab's work.** Nothing found in the 22 public VCL repos is on the US
  Munitions List (USML). The nearest candidate, fine spherical aluminium powder, is no longer
  on the USML. It sits on the EAR's Commerce Control List (CCL) as ECCN 1C111.a.1. ITAR would come in
  through someone else's material, such as:
  - a Navy, shipyard or rocket-company drawing or data set;
  - a DoD report under a distribution statement;
  - a powder grade made to a military energetics specification (one US seller lists its MIL-DTL-512C
    aluminium powder as ITAR);
  - work on armour or energetics.
- **The EAR applies in a few specific places.** All of them are physical items or vendor know-how,
  not the lab's own results:
  - **Fine aluminium powder.** Spherical powder from the rePOWDER that is at least 97 % aluminium is
    1C111.a.1, a missile-technology control, when its mean size is under 200 µm and 10 % or more of it
    is under 63 µm. That covers pure
    Al from the 5N charges and dilute alloys such as Al-Zr; byu-vcl PR 371 puts the share under 63 µm at
    17 %. Shipping it to almost any country needs a BIS licence, Poland and Sweden included.
  - **The atomizer.** The rePOWDER may itself be 1B102, which names "equipment usable for the
    production of spherical aluminum powders by powdering a melt in an inert medium".
  - **High-strength alloy powders.** Gas-atomized aluminium-alloy powders such as AlSi10Mg and
    Scalmalloy may be 1C002.c, a national-security control.
  - **Metal AM machines.** A machine with co-axial or paraxial in-process monitoring *and* closed-loop
    control is 2B910, a control new in September 2024. That is very likely why Xact Metal raised
    "internationals" in [#133](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/133#issuecomment-6353368469).
  - **Induction furnaces.** The custom induction furnace meets the parameters of 2B226, a
    nuclear-nonproliferation control, and the rePOWDER's induction module might too. This matters only
    if one ever ships.
- **The lab's own research is outside both regimes while it stays fundamental research.** That means
  results meant for publication, no sponsor approval of what gets published, and no limit on who can
  work on it ([15 CFR 734.8](https://www.ecfr.gov/current/title-15/section-734.8);
  [22 CFR 120.34(a)(8)](https://www.ecfr.gov/current/title-22/section-120.34)).
  - Publishing openly, as the lab does, fits this.
  - The exclusion does not reach vendor manuals and software, sponsor documents, or physical items such
    as powder, parts and equipment.
- **The lab's tooling can't hold controlled material.** Public repos, `@claude` runs, Edison, Bambu's
  cloud, Onshape and the YouTube stream are all fine for fundamental research. The likely failure is an
  agent or a student moving a controlled document into one of them without noticing, and there are near
  misses already ([Things to fix](#things-to-fix)).

**Do now:**
1. Meet BYU's export-control office before the Xact Metal purchase and before any DoD award. The ONR
   YIP, submitted Oct 30, is pending. AFOSR declined the YIP white paper on Oct 14.
2. Get ECCNs from vendors in writing.
3. Ship nothing abroad except through the office.
4. Add a "no controlled material" rule to each repo's `CLAUDE.md`. This PR adds one here.

## How the two regimes reach a university lab

| | ITAR (State Department, DDTC) | EAR (Commerce Department, BIS) |
| --- | --- | --- |
| Covers | Defense articles on the USML ([22 CFR 121.1](https://www.ecfr.gov/current/title-22/section-121.1)), their technical data, and defense services | Everything else in the US or of US origin. Most lab items are EAR99; a few have an ECCN on the CCL |
| "Export" includes | Releasing technical data to a foreign person in the US, a *deemed export* ([120.50](https://www.ecfr.gov/current/title-22/section-120.50)) | The same, counted as an export to the person's most recent citizenship or permanent residency ([734.13](https://www.ecfr.gov/current/title-15/section-734.13)) |
| A release happens by | Visual inspection, or an oral or written exchange ([120.56](https://www.ecfr.gov/current/title-22/section-120.56)) | The same ([734.15](https://www.ecfr.gov/current/title-15/section-734.15)) |
| Not controlled | Public-domain information, including fundamental research at US universities ([120.34(a)(8)](https://www.ecfr.gov/current/title-22/section-120.34)); general principles taught in universities ([120.33(b)](https://www.ecfr.gov/current/title-22/section-120.33)) | Published information ([734.7](https://www.ecfr.gov/current/title-15/section-734.7)), fundamental-research results ([734.8](https://www.ecfr.gov/current/title-15/section-734.8)), catalog-course teaching ([734.3(b)(3)](https://www.ecfr.gov/current/title-15/section-734.3)) |
| Posting online | Posting technical data that hasn't been approved for release is itself an export that needs authorization ([DDTC, 80 FR 31528](https://www.federalregister.gov/documents/2015/06/03/2015-12844)) | Making information public takes it out of the EAR ([81 FR 35589](https://www.federalregister.gov/documents/2016/06/03/2016-12734); [BIS FAQ](https://media.bis.gov/media/documents/090116-ear-definitions-faqs.pdf) Q.5, Q.16). The exceptions are encryption source code and firearm print files ([734.7(c)](https://www.ecfr.gov/current/title-15/section-734.7)). An NDA still binds |
| Registration | Needed to manufacture USML items, unless solely for R&D ([122.1(b)(4)](https://www.ecfr.gov/current/title-22/section-122.1)). A licence still requires registration | None |

**What takes work outside fundamental research** (734.8 and 120.34(a)(8)):
- **Limits on publication.** Accepting limits on publication, or sponsor approval of what is published,
  ends the exclusion.
  - A sponsor review only for its own proprietary information or patent rights is allowed, if it causes
    no more than a temporary delay (734.8(b)).
- **Limits on access.** So does accepting limits on which foreign nationals may work on the project, or
  government access and dissemination controls.
- **What the lab receives.** Technology received in order to do the research was never covered (734.8,
  Note 1). That includes vendor manuals, licensed software, and sponsor or Navy documents, and each
  keeps whatever status it had.

BYU already treats the first two as exceptions. Sponsored work with publication restrictions or limits
on foreign-national access escalates through RAO, General Counsel and the Executive Risk Committee to
the President's Council (BYU policy as quoted in
[byu-vcl PR 156](https://github.com/vertical-cloud-lab/byu-vcl/pull/156#issuecomment-5094216608)).

## The entries that matter

Text and control columns from the CCL
([Supplement No. 1 to Part 774](https://www.ecfr.gov/current/title-15/subtitle-B/chapter-VII/subchapter-C/part-774/appendix-Supplement%20No.%201%20to%20Part%20774))
and the Country Chart
([Supplement No. 1 to Part 738](https://www.ecfr.gov/current/title-15/subtitle-B/chapter-VII/subchapter-C/part-738/appendix-Supplement%20No.%201%20to%20Part%20738)),
as of 2026-11-25.

| Entry | What it covers | Licence to ship to Poland or Sweden? | Technology and deemed exports |
| --- | --- | --- | --- |
| **1C111.a.1** (MT) | "Spherical or spheroidal aluminum powder … less than 200 µm and an aluminum content of 97% by weight or more, if at least 10% of the total weight is made up of particles of less than 63 µm" | **Yes.** MT licences are required for every destination except Australia, Canada and the UK ([742.5](https://www.ecfr.gov/current/title-15/section-742.5)) | Development and production technology (1E001) and use technology (1E101) are MT-controlled too |
| **1B102** (MT) | Powder "production equipment" usable for 1C111.a.1 powder. Its note names "equipment usable for the 'production' of spherical aluminum powders by powdering a melt in an inert medium" | Yes | "Use" technology (1E101) counts only when it covers all six elements: operation, installation, maintenance, repair, overhaul and refurbishing ([772.1](https://www.ecfr.gov/current/title-15/section-772.1); BIS policy) |
| **1C002.c** (NS2) | Al-Mg-X, Al-Zn-X or Al-Fe-X powder that is (1) made by gas, vacuum, rotary or plasma atomization, or a few listed quench routes, and (2) "capable of forming" an alloy of ≥ 415 MPa UTS at 25 °C or ≥ 240 MPa at 200 °C (1C002.b.4). Ultrasonic atomization is not on the process list | No | Technology for it (1E001) is NS1, so a licence is needed even for Poland or Sweden unless License Exception TSR fits |
| **2B910**, **2D910**, **2E910** (NS, worldwide) | Metal AM equipment with *all* of: laser, e-beam or arc; inert gas or vacuum; co-axial or paraxial in-process monitoring (camera, pyrometer, radiometer or spectrometer); and "a closed loop control system designed to modify the consolidation source parameters, build path, or equipment settings during the build cycle in response to feedback from 'in-process monitoring' equipment". Then its software and technology | Yes, worldwide. License Exception IEC covers a short list of countries that doesn't include Poland or Sweden | Software and technology are excluded from the deemed-export licence requirement, except for people whose most recent citizenship or permanent residency is in Country Group D:1 or D:5, which includes China and Russia ([742.4(a)(5)(ii)](https://www.ecfr.gov/current/title-15/section-742.4)) |
| **2B226** (NP) | "Controlled atmosphere (vacuum or inert gas) induction furnaces" capable of operation above 850 °C, with induction coils 600 mm or less in diameter, "designed for power inputs of 5 kW or more", and power supplies "specially designed" for them | No | Technology (2E001, 2E002, 2E201) is NP too |
| **1C011.a**; **USML V(c)(4)** | Mg or Zr of ≥ 99 % purity below 60 µm (EAR). In fuel or pyrotechnic mixtures, USML Category V | — | — |

Further notes on these entries:
- **Fine Mg powder.** The lab already avoids fine Mg powder for safety
  ([#146](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/146#issuecomment-6353381062)),
  which also keeps it clear of 1C011 and Category V.
- **Nuclear.** If a proposal ever goes nuclear, add 10 CFR 810 to the BYU conversation. It does not
  apply to "publicly available information, publicly available technology, or the results of fundamental
  research" ([810.2](https://www.ecfr.gov/current/title-10/section-810.2)).
- **Not on the lists.** I found no CCL or USML entry for copper alloys such as NAB and CuNi. The USML's
  materials category (XIII) covers ablatives, carbon/carbon and armour, with nothing for structural
  alloys or powders. Additive manufacturing appears nowhere in the USML.

## DAL

| Thread | What it is | Entry | What it means in practice |
| --- | --- | --- | --- |
| [#133](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/133#issuecomment-6353368469) | Xact Metal said it can't give "full programmatic access" to the printer if international students work on it | 2B910 / 2D910 / 2E910 | The access package is the vendor's technology, which fundamental research doesn't cover. We don't know which part Xact treats as controlled. Before buying, ask in writing for the ECCN of the machine, its software and the access package. If it is 2D910 or 2E910, people whose most recent citizenship or residency is in a D:1 or D:5 country need a licence to receive it |
| [#260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260), [#266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) | The desktop LPBF the lab is designing: fibre laser, argon after a vacuum pump-down, a co-axial photodiode, and a co-axial camera proposed | 2B910 if closed-loop control is added | The lab's own published design is not subject to the EAR. A built machine with closed-loop control would likely be 2B910: fine to build and run in Provo, but it needs a licence to ship anywhere. Keep vendor SDKs and licensed controller code out of the public repo |
| byu-vcl [#367](https://github.com/vertical-cloud-lab/byu-vcl/issues/367#issuecomment-7047016487), [PR 371](https://github.com/vertical-cloud-lab/byu-vcl/pull/371); DAL [#152](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/152#issuecomment-6353386494), [#143](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/143#issuecomment-6353376784) | Charges are machined 5N Al cups; pure-Al runs and re-atomized pure Al are discussed; 17 % of a charge comes out under 63 µm | 1C111.a.1 for any powder that is ≥ 97 % Al, which includes pure Al and dilute alloys (Al-Zr, lean Al-Mn-Cr-Zr) | Making, using and publishing results about it is fine. Shipping it abroad, hand-carrying it to a conference, or giving it to a visitor to take home needs a licence first. AlSi10Mg, 4047 and Al-6Mg alloys are below 97 % Al and fall outside this entry |
| [#285](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/285), [#275](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/275#issuecomment-7184529836), [#146](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/146#issuecomment-6353382076) | AlSi10Mg datasheets give 450–470 MPa UTS; the lab's Al-Mg-X candidates print at 448–484 MPa; powders come from Valimet and other vendors | 1C002.c (NS2) for gas-atomized powders | Ask each powder vendor for the ECCN. If it is 1C002.c, samples to Poland or Sweden need no licence but samples to D:1 countries such as China do. In-house ultrasonic powders probably fall outside 1C002.c, because the process isn't listed |
| AMAZEMET rePOWDER | The ultrasonic atomizer | Possibly 1B102 (MT) | It stays in Provo, so day-to-day use isn't an export. Ask AMAZEMET for its EU and US classification. Shipping the unit or its modules out for repair would be an export to check first |
| [#117](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/117), [#119](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/119), [#114](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/114), [#118](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/118) | ONR YIP (naval corrosion and copper DED, submitted Oct 30), AFOSR YIP (white paper declined Oct 14), DARPA DSO and ARO drafts | Award terms, not a list entry | DoD counts basic research (budget activity 1, formerly 6.1) as fundamental research wherever it's done, and applied research (6.2) when it's done on campus. The exception is "rare and exceptional circumstances" where 6.2 work "presents a high likelihood of disclosing performance characteristics of military systems or manufacturing technologies that are unique and critical to defense" and the award records restrictions ([USD(AT&L) memo, May 2010](https://www.ou.edu/content/dam/exportcontrol/documents/DoD%20Memo%20Re%20Fundamental%20Research%2005.2010.pdf), a university copy). The YIPs are basic research, so check DARPA's budget activity. In every case the award is what to check: a publication-approval clause, a foreign-national restriction or a CUI requirement would take the work out. Have BYU read the terms before accepting |
| [#123](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/123#issuecomment-6238600373), [#280](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/280#issuecomment-7184279461), [#117](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/117#issuecomment-6228185233) | NAVSEA's draft CuNi AM specifications, NSWC Carderock's NAB reports, NAVSEA technical publications | DoD distribution statements, sometimes with the Arms Export Control Act warning | Public notices and Distribution A papers are fine. Anything marked B to F, or behind a login, stays out of the repos and the AI tools |
| [#280](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/280#issuecomment-7184279461) | An agent reached navy.mil, NAVSEA, NAVAIR and SERDP through the CubXL Pi's tunnel; DTIC refused | Same | Public DoD pages are fine. A login page, a refusal or a distribution statement means stop, not try another route |
| [#57](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/57) | Worldwide validation-printing contacts, including Relativity, Ursa Major, Rocket Lab and L3Harris | Their parts and build data are often ITAR (Category IV) or EAR 9x515 / 600-series | Send powder and publishable results. Don't take in their part files or build data, and classify powder before it ships to a printer abroad (1C111 rules out anything ≥ 97 % Al without a licence) |
| [`proposal-checklist.md`](genesis-mission-proposal/proposal-checklist.md) line 229 | The open item "verify no EAR/ITAR restrictions on data/technology sharing with AMAZEMET (Poland) and Thermo-Calc (Sweden)" | — | The lab's own results can be shared freely. Physical samples to Poland need classifying, and anything ≥ 97 % Al needs a licence. Third-party technology for 1C002 or 1B102 items needs a licence even for Poland or Sweden. Thermo-Calc's software comes in, not out |
| [#146](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/146#issuecomment-6353385682) | China's export controls on rare earths: Sc has needed a Chinese export licence since April 2025, and the Er control was suspended until 2026-11-10 | China's rules, not ours | This is a supply question, not a compliance one. Check the current status before relying on Chinese-origin Sc or Er |

DOE's Genesis Mission is the cleanest of the sponsors on this point. Its RFA says "All work proposed
under this RFA must be for research of which results may be published in scholarly literature" and
asks applicants not to include export-controlled information ([`narrative.txt`](narrative.txt) around
lines 2810 and 5447). It adds a separate research-security review, and vetting for anyone who needs
access to DOE computing facilities.

## byu-vcl

1. **Aluminium-alloy powder went to Poland without an export check.** In February 2026 AlSi10Mg powder
   (15–45 µm), silicon powder and 1100 aluminium wire went to AMAZEMET through BYU Mail. The only review
   was an air-freight hazmat check
   ([byu-vcl #16](https://github.com/vertical-cloud-lab/byu-vcl/issues/16#issuecomment-3922330283)).
   - It was probably fine. AlSi10Mg is below 1C111's 97 % line, the wire and silicon are most likely
     EAR99, and 1C002 (if it applies) needs no licence for Poland.
   - Nobody classified the items, though, and the same route with pure-Al or Al-Zr powder would have
     needed a BIS licence.
   - From now on, international shipments should go through BYU's export-control office, which
     classifies the items, screens the recipient and files with the government when that is required.
2. **AMAZEMET's material is public.** Each of these needs checking against AMAZEMET's purchase terms:
   - the branch of closed [PR 255](https://github.com/vertical-cloud-lab/byu-vcl/pull/255) holds
     transcripts of 26 vendor training videos and STEP files of the measured ultrasonic stack;
   - [PR 276](https://github.com/vertical-cloud-lab/byu-vcl/pull/276)'s branch holds extracts from the
     operating manual;
   - `main` holds the installation-call transcript.

   Under the EAR, publishing it is not itself a violation, but AMAZEMET's terms and copyright still
   apply. If the atomizer is 1B102, an unpublished manual covering all six "use" elements would have been
   controlled technology. Ask AMAZEMET, and delete the stale branches if they object.
   - The transcript also carries a Tactiq share link and the names of AMAZEMET staff. DAL's
     public-repo rules keep both out, but byu-vcl's `CLAUDE.md` has no such rules yet.
3. **An end-use promise is drafted for vendors.** `vertical-lab/procurement/lab_answers.md` on
   [PR 331](https://github.com/vertical-cloud-lab/byu-vcl/pull/331)'s branch answers vendors with
   "Academic research use only, no re-export, no military end use".
   - End-use statements are legal certifications. Only BYU's export-control office should make them.
   - "No military end use" sits badly next to an ONR proposal for naval applications.
   - Replace the line with "BYU's export-control office answers end-use questions and signs any
     end-user statement".
4. **Remote access for outside users.** The recharge-model drafts on
   [PR 107](https://github.com/vertical-cloud-lab/byu-vcl/pull/107)'s branch already list
   "export-control screening … for any non-US external user … including deemed-export review for remote
   cloud-lab access".
   - That is the right question. Before the first outside user, settle with the office what screening
     to run (at least the [Consolidated Screening List](https://www.trade.gov/data-visualization/csl-search))
     and what a remote user may see.
5. **The ONR copper/DED proposal and Genesis appear here too**
   ([#307](https://github.com/vertical-cloud-lab/byu-vcl/issues/307),
   [#324](https://github.com/vertical-cloud-lab/byu-vcl/issues/324)). The DAL notes above apply.
   Words like "aerospace" or "naval" in abstracts don't change any classification. What would change it
   is designing a part for a specific military system, or taking in that system's data.
6. **The atomizer-room camera streams publicly to YouTube** (`docs/stream-cams.md`). It has run at
   144p and pixelated since 2026-10-01. Keep it that way, and keep sponsor hardware and documents out of
   view of it and of the other cameras. Visual inspection is a release under both regimes.
7. **Some equipment is Chinese-made and cloud-connected.** The Bambu printers send every print through
   Bambu's cloud, and the AgileX arm is Chinese-made. This is fine for the lab's own designs. Never send a
   controlled design through that cloud. Bambu and its operations team are in China, a prohibited
   destination under ITAR §126.1 and in EAR Country Group D:5.
8. **Unrelated, but found on the way:** a shared SEM login is posted in a comment on
   [byu-vcl #48](https://github.com/vertical-cloud-lab/byu-vcl/issues/48). Delete it and ask the SEM
   facility to change the password.

## The other VCL repos

**The alloy-side repos** are caliber, powder-doser, custom-induction-furnace,
structural-alloy-sdl-workshop, robot-arms and the CubOS fork. None of them discusses export control, and
none of their `CLAUDE.md` files has DAL's public-repo rules. What matters:
- **The custom induction furnace matches 2B226 on paper.** `custom-induction-furnace/paper/paper.tex`
  publishes a "6 kW solid-state induction generator", a 2.5 in coil, high vacuum, and work up to 2500 °C.
  - That meets all three 2B226.a parameters, which makes it a nuclear-nonproliferation (NP) control.
  - The published design isn't subject to the EAR. The furnace itself would need a licence to ship to
    many countries, though not to Poland or Sweden.
  - The rePOWDER's induction module could meet 2B226 too, if its generator is 5 kW or more. Add both to
    the classification list.
- **The planned alloy families include the 1C002 systems.**
  [caliber #12](https://github.com/vertical-cloud-lab/caliber/issues/12#issuecomment-5496886807) lists
  Al–Zn–Mg–Cu (7xxx-like) and Al–Li–Cu, plus Al–Zr–Er–Sc on a 99.99 % base.
  - Gas-atomized 7xxx powder is the clearest 1C002.c case the lab could buy.
  - Lean alloys on a 4N base can stay at 97 % Al or more, which makes them 1C111.a.1 when fine.
- **Rocket-propellant wording.** An unfunded NASA Space Grant proposal in powder-doser
  (`proposals/byu-nasa-space-grant-2026/proposal.tex`) offers the doser for "solid and hybrid rocket
  propellant formulation".
  - It is wording only today.
  - Energetics is the one application that would bring in USML Category V and the MT propellant-equipment
    entries. Check with BYU before taking that direction.
- **Powder moving around.**
  - The NAB plan sends 0.5 kg to Utah and 2 kg to Mines. These are domestic moves, so not exports.
  - Labman, in the UK, offered to test the lab's powders. The UK is one of the three destinations exempt
    from MT licences, but the powder still needs classifying first.
- **More material made public by mistake.** None of these is export-controlled, but DAL's rules would keep
  all of them out:
  - Tactiq and ChatGPT share links;
  - a public Box folder link;
  - a personal e-mail address in a data-log filename;
  - Chinese vendor invoices with staff names, prices and bank details in `custom-induction-furnace/docs/quotes/`;
  - restated AMAZEMET manual pages on a robot-arms branch;
  - a committed session transcript on a powder-doser branch that lists the lab's private repos.
- **Status recorded on a robot-arms branch.** A survey there (`docs/update-2026-11/surveys/dal.md`)
  records that AFOSR declined the YIP white paper, and that the ONR YIP was submitted and is pending.
  It is the only place in these six repos that names DoD sponsors.
- **The CubOS fork** has nothing lab-specific.

The other 15 repos have no ITAR or EAR material, no CUI or contract markings, and no defense or NASA
award. They are tensegrity-optimization, digital-wetlab, electrolysis-ast, streamingLambda, vclv,
discussion-4, `.github`, and the forks CADSmith, PCBSchemaGen, LaMAGIC, ot2, opentrons, BambuStudio,
partial_kgfn and MaterialsInformatics. What is worth knowing:
- **The alloy proposals reach into digital-wetlab.** On
  [PR 83](https://github.com/vertical-cloud-lab/digital-wetlab/pull/83)'s branch,
  `grants/ot2-new-directions/README.md` plans to list the OT-2 in the ONR and AFOSR YIP equipment pages.
  It plans NAB corrosion tests for the ONR YIP, and targets a DoD MURI topic, an ONR naval-corrosion BAA
  and DLA strategic-materials BAAs.
  - The same DoD award-terms check applies to whatever of that is funded.
  - Foreign partners are under discussion: a University of Jena group, with NSF and DFG paying each side
    ([digital-wetlab #4](https://github.com/vertical-cloud-lab/digital-wetlab/issues/4)), and an
    AFOSR–Taiwan route noted as a weak fit.
  - Fundamental research can be shared with partners abroad. Samples and third-party technology follow
    the rules above.
- **tensegrity-optimization is BYU-funded and makes ~50 mm plastic specimens.** Its proposal lists
  "protective equipment (helmets, body armor)" as an application.
  - That wording doesn't change anything.
  - The line is ballistic protection: body armour and helmets at NIJ RF3 or above are USML Category X(a)
    ([121.1](https://www.ecfr.gov/current/title-22/section-121.1)), and lower levels are EAR 1A005 or
    1A613. If a sponsor ever asks for ballistic helmet or armour designs, check with BYU first.
- **Bambu printing.** `claude-print.yml` in tensegrity-optimization and digital-wetlab drives Bambu's
  cloud the same way. What gets printed there is test specimens, vial holders and camera mounts.
- **More public livestreams.** The powder-doser camera streams publicly through streamingLambda
  ([issue 8](https://github.com/vertical-cloud-lab/streamingLambda/issues/8#issuecomment-5135263452)).
- **Found on the way, not export control:**
  - a Tactiq "private transcript" link in
    [tensegrity PR 76](https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/76#issuecomment-5499997650);
  - "public, non-expiring" Box folder links in tensegrity PRs 84 and 86 and
    [digital-wetlab PR 84](https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-7200675376);
  - CVs committed in tensegrity-optimization.

  DAL's public-repo rules would keep all of these out.

## Where controlled material can't go

None of the lab's everyday tools can hold ITAR technical data, controlled EAR technology, CUI, or a
sponsor's or vendor's restricted documents. Most of their providers say so themselves.

| Tool | What the provider or BYU says |
| --- | --- |
| GitHub, public and private repos | "The cloud-hosted service offering available at GitHub.com has not been designed to host data subject to the ITAR" ([GitHub and trade controls](https://docs.github.com/en/site-policy/other-site-policies/github-and-trade-controls)). Hosted Actions runners have no published US-only guarantee ([runners](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners)). The lab's `private/` clones are for budgets and letters, not controlled files |
| Claude, including the `@claude` runs | "Claude Enterprise… isn't designed for export-controlled data. For ITAR-controlled data, use Claude through Amazon Bedrock in AWS GovCloud (US)" ([Anthropic](https://claude.com/solutions/government)) |
| ChatGPT and the OpenAI API | "Input may not include material or information that requires a government license for release or export" ([OpenAI terms](https://openai.com/policies/terms-of-use/)) |
| Onshape | Its terms bar content that is "Controlled Unclassified Information, ITAR or EAR controlled" ([terms](https://www.onshape.com/en/legal/terms-of-use)). Onshape Government is the separate ITAR offering |
| Bambu Lab cloud | The company is "headquartered in Shenzhen, China". Its operations team runs the cloud, and data for users outside China is stored on AWS in the US ([security white paper](https://cdn1.bambulab.com/trust-center/file/bambulab-security-whitepaper-en.pdf)). China is a prohibited destination under ITAR [§126.1](https://www.ecfr.gov/current/title-22/section-126.1) and in Country Group D:5 |
| Box | BYU's Box terms: "The following Data shall not be stored in the Box Service: … Data subject to and protected by export control laws (e.g., OFAC, ITAR, EAR)" ([BYU Box terms](https://web.archive.org/web/20261106001007/https://box.byu.edu/byu-box-com-terms-of-service-and-user-agreement)) |
| Slack, Tactiq, YouTube, Edison, Hugging Face, Zenodo | Standard commercial services with no ITAR offering. Slack's is the separate GovSlack ([GovSlack](https://slack.com/solutions/govslack)) |
| AI tools at BYU in general | BYU's ChatGPT Edu guidance says "export-controlled data (ITAR, EAR, and others)" should not be entered without approval from its AI Executive Committee ([BYU AI](https://web.archive.org/web/20261110170119/https://ai.byu.edu/chatgpt-edu-data-restrictions-page)) |
| Cameras | The livestream, the Pi cameras and photos posted in issues: anything in view is released to whoever watches |

More on these tools:
- **Encrypted storage.** ITAR's carve-out for end-to-end encrypted storage
  ([120.54(a)(5)](https://www.ecfr.gov/current/title-22/section-120.54)) needs encryption the user
  controls and no storage in a §126.1 country. None of the services above offers that.
- **A separate issue from export control.** BYU lists approved AI services and asks for a security
  review of any tool that handles non-public data
  ([BYU AI resources](https://web.archive.org/web/20260812143858/https://ai.byu.edu/resources)). Claude
  wasn't on that list in August 2026. That is worth raising with BYU's Office of Information
  Technology on its own.

If the lab ever takes on controlled work, BYU already has the route.
- **The project:** it goes under a technology control plan from the Research Administration Office (RAO
  has a [template](https://web.archive.org/web/20260114224703/https://spo.byu.edu/0000018e-c41e-dbed-afaf-e6ffc8bd0002/byu-technology-control-plan-12-7-2023-doc)).
- **The data:** it goes to the Office of Research Computing, "the only campus-level entity that is
  currently able to work with export-controlled data"
  ([ORC](https://rc.byu.edu/wiki/?id=Protected+Data)).
- **The people:** "Every person who has access to export-controlled data MUST be screened in advance by
  the director of RAO".

None of that would touch these repos or the agents.

## Things to fix

1. **byu-vcl [PR 331](https://github.com/vertical-cloud-lab/byu-vcl/pull/331)'s end-use line.**
   Replace the promise with a pointer to the office (byu-vcl item 3).
2. **The Tactiq link and AMAZEMET staff names** in byu-vcl's `rePowder-BYU-Installation-Details.txt`.
   Remove both, and turn off sharing for that transcript in Tactiq.
3. **The stale byu-vcl branches** with AMAZEMET's manual extracts and training transcripts. Ask
   AMAZEMET what they allow (byu-vcl item 2).
4. **The SEM login** in a comment on byu-vcl #48.
5. **A rule for agents in every repo's `CLAUDE.md`.** This PR adds it to DAL's (below). byu-vcl's
   `CLAUDE.md` has no public-repo section at all, so it needs DAL's whole list (share links, partner
   staff names, credentials) as well as this rule. The other repos need the same, from a run in each.

The proposed rule, now in DAL's `CLAUDE.md` under "This repository is public":

> - export-controlled or access-limited material: anything marked ITAR, "export controlled", CUI, OUO
>   or ECI, or with a DoD distribution statement other than A; vendor manuals, software, firmware or
>   data received under an NDA or licence; anything a sponsor, Navy or national-lab contact shared
>   that isn't already public. Don't upload it to Edison or another outside service, and don't fetch it
>   from DTIC or another login-gated DoD site, through a lab Pi or otherwise. If a request needs it,
>   stop, say why, and point to BYU's export-control office (see `export-control-review.md`).

## Recommended steps

1. **Meet BYU's export-control office**, before the Xact Metal purchase and before any ONR award. That is the Research Administration
   Office (Sponsored Projects). Its [policies page](https://web.archive.org/web/20260611002213/https://spo.byu.edu/policies)
   lists the "Export Control and Fundamental Research Policy", its procedures, the TCP template and an
   ITAR-EAR information sheet. The policy itself is behind BYU sign-in. Bring this file and ask for:
   - a fundamental-research determination for the lab's current projects (Genesis, ONR, AFOSR,
     internal);
   - classifications for:
     - the rePOWDER (1B102?) and its induction module (2B226?);
     - the custom induction furnace (2B226);
     - the lab's ≥ 97 % Al powders (1C111.a.1);
     - the desktop LPBF if it gets closed-loop control (2B910);
     - the Xact Metal access package;
   - whether anything needs a technology control plan. The likely candidate is Xact's access package,
     if any lab member's most recent citizenship or permanent residency is in a D:1 or D:5 country;
   - whether BYU is registered with DDTC. It only matters if an ITAR licence is ever needed;
   - the office's review of any DoD award terms before acceptance.
2. **Ask vendors for ECCNs in writing:**
   - Xact Metal: the machine, the software, and the programmatic-access package;
   - AMAZEMET: the rePOWDER and its modules;
   - Valimet and the other powder suppliers: each grade;
   - Aconity, for any SDK or data access the lab gets through Utah.

   Some sellers already publish this. Micron Metals (Atlantic Equipment Engineers), which quoted the lab
   its AL-111 granules ([#146](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/146#issuecomment-6353385254)), lists its
   spherical AL 104 powder as [ECCN 1C111](https://micronmetals.com/product/aluminum-powder-spherical)
   and its [MIL-DTL-512C powder as ITAR](https://micronmetals.com/product/aluminum-metal-powderiaw-mil-dtl-512c/).
   Ames Lab's powder facility, a Phase II atomization option, says "All gas atomized powders are subject
   to export license under… ECCN 1C002.c.2.b"
   ([PSD FAQ](https://www.ameslab.gov/dmse/powder-synthesis-and-development-capability/faq-about-psd)).
   Read the classification on each grade before buying, and keep it with the order.
3. **Send everything that leaves the US through the office.** That includes powder, printed coupons,
   samples for round-robins, conference hand-carries, and equipment going back for repair.
4. **Keep sponsor and vendor material out of the pipeline.** No marked documents, NDA material or
   login-gated DoD files go in the repos, the AI tools, the cameras' view or Slack.
5. **Tell new lab members in one paragraph:**
   - the lab does fundamental research and publishes it;
   - what comes in from vendors and sponsors is not the lab's to publish;
   - nothing physical leaves the country without the office.

## Not covered

- **Private repos.** `digital-alloy-lab-private` and any other private repos weren't visible to this
  run.
- **Other channels:** Slack, Box, e-mail, and the physical lab.
- **Award documents.** The ONR, AFOSR and DARPA award terms don't exist yet.
- **Branches and attachments.** 359 of byu-vcl's 368 branches weren't opened. Images and videos weren't
  inspected anywhere, and byu-vcl's PDFs weren't read.
- **Classification.** Every classification here is a reading of the CCL text, not a determination.
