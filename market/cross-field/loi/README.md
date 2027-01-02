# Letters of intent outside aerospace, part by part

*DAL issue 639, thread 4 of 5 under [issue 569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569).
Research only: nobody has been contacted, and nothing has been sent or signed. Drafted 2026-12-23.*

This folder covers the six anchor parts outside aerospace. For each one it lists who could write a part-specific
letter of intent and what each letter would ask for. Targets buy, make, install or test the part or its family.
They are ordered Utah first, then the rest of the Intermountain West (AZ, CO, ID, MT, NV, NM, WY), then the rest of
the US.

The six parts come from the cross-field synthesis
([PR 630](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/630),
`reference-parts/cross-field/ANCHORS_NEXT.md`):

| ID | Part | Field |
|---|---|---|
| `E1-h2-burner` | Hydrogen-ready premix burner tips; stand-in: Stuttgart micro-injector pilot (IN718) | energy |
| `I1-interbody-cage` | Porous titanium interbody fusion cage; stand-in: Stryker Tritanium PL (Ti-6Al-4V) | medical implants |
| `E2-cooled-vane` | Cooled first-stage vanes and nozzle sectors; stand-in: Siemens SGT-800 vane 1 (nickel superalloy) | energy |
| `N2-irradiation-capsule` | Irradiation-test capsules; stand-in: ORNL LPBF 316H HFIR rabbit | nuclear fission |
| `I3-patient-specific` | Patient-specific implants; stand-in: KLS Martin IPS mandible plate (Ti) | medical implants |
| `N1-debris-filter` | Debris-filtering bottom nozzles; stand-in: Westinghouse AMBN (IN718) | nuclear fission |

The layout follows the aerospace wave's letter-of-intent thread
([issue 573](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/573),
[PR 626](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/626)). The CSV has the same 28 columns, so the
two lists can be stacked.

The other threads of this wave:

- market volumes: [#636](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/636)
  ([PR 643](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/643))
- assemblies: [#637](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/637)
  ([PR 641](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/641))
- qualification: [#638](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/638)
  ([PR 642](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/642))
- the twin: [byu-vcl #588](https://github.com/vertical-cloud-lab/byu-vcl/issues/588)
  ([byu-vcl PR 589](https://github.com/vertical-cloud-lab/byu-vcl/pull/589))

## Files

| File | What it holds |
|---|---|
| [`../loi_targets.csv`](../loi_targets.csv) | The ranked list, one row per target and part, with the aerospace file's 28 columns |
| [`loi_targets.yaml`](loi_targets.yaml) | The source: the letter text for each part, and one entry per target with its reasons and links. Edit this file, not the CSV |
| [`build_loi_targets.py`](build_loi_targets.py) | Ranks the targets and writes the CSV. Fills this README's tables and the templates' volume notes. Checks every file here for what a public repo must not hold |
| [`template_energy.md`](template_energy.md), [`template_medical.md`](template_medical.md), [`template_nuclear.md`](template_nuclear.md) | One-page letters, one per sector, each with paragraphs for its two parts and that sector's rules on letters |
| [`outreach.md`](outreach.md) | Ten outreach e-mails, one per target type, each under 170 words, and questions for the first call |
| [`coverage.md`](coverage.md) | Who was checked and left out, and why no alternate anchor is proposed |
| [`link_check.csv`](link_check.csv) | The result for every link in the source and the documents |

To rebuild, first read thread 1's volumes from its branch:

```bash
git fetch origin claude/issue-636-20261223-0210   # thread 1's branch (PR 643)
git show 9eb8c200:market/cross-field/part_volumes.csv > /tmp/part_volumes.csv
python market/cross-field/loi/build_loi_targets.py --volumes /tmp/part_volumes.csv --volumes-ref 9eb8c200
python market/cross-field/loi/build_loi_targets.py --volumes /tmp/part_volumes.csv --volumes-ref 9eb8c200 --check
```

Once thread 1's PR is merged, `--volumes` can be dropped: it defaults to `market/cross-field/part_volumes.csv`.
Without a volumes file the build writes labeled placeholders. `--check` writes nothing. It fails if any file here is
out of date or breaks a rule.

## The ranked list

<!-- BEGIN:top -->
65 targets at 56 organizations, 47 of the rows at companies; 35 in Utah or the Intermountain West (14 in Utah); 21 with a named public speaker; 5 with a volume figure of their own; volumes from thread 1's `part_volumes.csv` at commit 9eb8c200 (estimates). Score in brackets is likelihood x value; the CSV has every row, with roles and reasons.

| Part | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| `E1-h2-burner` (11) | University of Utah (hydrogen flashback), UT (15) | Intermountain Power Agency (IPP Renewed), UT (12) | NIST Boulder (materials testing in hydrogen), CO (12) | Colorado School of Mines (ADAPT), CO (12) | Solar Turbines (Caterpillar), CA (12) |
| `I1-interbody-cage` (18) | Nexus Spine, UT (25) | Reliance Medical Systems, UT (25) | Innovasis, UT (20) | Vy Spine, UT (20) | Additive Implants, AZ (20) |
| `E2-cooled-vane` (11) | Xcel Energy (Rocky Mountain Energy Center), CO (20) | Colorado School of Mines (ADAPT), CO (16) | EPRI (materials for gas turbines), NC (16) | Utah State University (high-throughput creep), UT (15) | PSM (Hanwha), printed row-1 vanes, FL (15) |
| `N2-irradiation-capsule` (7) | Utah State University (high-throughput creep), UT (15) | Idaho National Laboratory (ATR experiments), ID (15) | Oak Ridge National Laboratory (HFIR and printed capsules), TN (15) | Kairos Power (Albuquerque campus), NM (12) | NSUF, ID (12) |
| `I3-patient-specific` (9) | ATS Colorado Springs (formerly Empirical Technologies), CO (16) | 3D Systems (Littleton), CO (15) | Paragon 28 (Zimmer Biomet), CO (15) | Carlsmed (aprevo personalized cages), CA (15) | MedCAD (AccuPlate 3DTi), TX (15) |
| `N1-debris-filter` (9) | NovaTech (printed bottom nozzles), VA (16) | Arizona Public Service (Palo Verde), AZ (15) | Utah State University (Experimental Fluid Dynamics Lab), UT (12) | NSUF (irradiation of printed 718 and 316L), ID (12) | Southern Nuclear (Farley), AL (12) |

Regional only (Utah and the Intermountain West), best three per part:

| Part | 1 | 2 | 3 |
|---|---|---|---|
| `E1-h2-burner` | University of Utah (hydrogen flashback), UT (15) | Intermountain Power Agency (IPP Renewed), UT (12) | NIST Boulder (materials testing in hydrogen), CO (12) |
| `I1-interbody-cage` | Nexus Spine, UT (25) | Reliance Medical Systems, UT (25) | Innovasis, UT (20) |
| `E2-cooled-vane` | Xcel Energy (Rocky Mountain Energy Center), CO (20) | Colorado School of Mines (ADAPT), CO (16) | Utah State University (high-throughput creep), UT (15) |
| `N2-irradiation-capsule` | Utah State University (high-throughput creep), UT (15) | Idaho National Laboratory (ATR experiments), ID (15) | Kairos Power (Albuquerque campus), NM (12) |
| `I3-patient-specific` | ATS Colorado Springs (formerly Empirical Technologies), CO (16) | 3D Systems (Littleton), CO (15) | Paragon 28 (Zimmer Biomet), CO (15) |
| `N1-debris-filter` | Arizona Public Service (Palo Verde), AZ (15) | Utah State University (Experimental Fluid Dynamics Lab), UT (12) | NSUF (irradiation of printed 718 and 316L), ID (12) |
<!-- END:top -->

## How targets are scored

**score = likelihood × value**, each from 1 to 5, the same rule as the aerospace list.

- **Likelihood** is the chance of a signed, non-binding letter within about three months:
  - 5: regional, with a BYU or Utah AM link, or the target publicly invites partners
  - 4: regional, or keen on outside AM partners
  - 3: needs a warm introduction
  - 2: a large OEM that makes the part in-house, or an office limited in what it can sign
  - 1: a competitor, or no link
- **Value** is what the letter is worth to a proposal:
  - 5: the target owns or buys the anchor part
  - 4: it buys or makes the family in volume, or owns the qualifying test
  - 3: a credible user or integrator
  - 2: indirect
  - 1: minimal

Ties are broken in this order:

1. the regional target first (Utah, then the rest of the Intermountain West, then national)
2. the higher value
3. the higher likelihood
4. part order
5. name

Each row gives its reasons in `likelihood_reason` and `value_reason`.

`confidence` says how far the row's claims were checked:

- **verified:** every claim in the row was read in a source it links (for a paper, at least its abstract). What a
  target says about its own work is written as its statement ("says").
- **partly verified:** some claim rests on a secondary source, on a fact no public source gives, or on the
  target's own word where an independent record should exist (a certificate, an FDA record). The row's `notes`
  say which.

## What the research found

- **E2 has a regional buyer that already runs printed vanes.** Xcel Energy's Rocky Mountain Energy Center in
  Keenesburg, Colorado has two 501F units. PSM's upgrade of both units included "the additive manufactured R1 vane"
  as its key hot-gas-path change, and Xcel wants to be ready for hydrogen co-firing. PSM reports printed vanes in more
  than 13 machines, and the fleet leader has passed 25,000 hours
  ([CCJ, 2024](https://www.ccj-online.com/2024-psm-asset-managers-conference-users-share-experience-with-501f-and-7ea-projects/);
  [EPRI 2025 talk](https://studio.m-anage.com/asm/epri24/webprogram/Paper63134.html)).
  - PacifiCorp's Lake Side plant in Vineyard, Utah runs the same frame: all four of its gas turbines are 501F class
    (two 501F from 2007, two SGT6-5000F from 2014).
  - The alloy of PSM's printed vanes is not public. EPRI and PSM's 2020 paper tested a printed IN939-derivative
    alloy for guide vanes, with printed and cast vanes in engine trials past 4,000 hours
    ([GT2020-14808](https://doi.org/10.1115/GT2020-14808)). Their 2023 paper presents ABD-900AM as a candidate for
    later parts ([GT2023-102648](https://www.osti.gov/biblio/1999065)). CCJ's report of PSM's 2024 talk calls the
    R1 vane an Inconel 939 component that PSM had long reconditioned, without naming the printed vanes' alloy
    ([CCJ, 2024](https://www.ccj-online.com/2024-psm-asset-managers-conference-additive-manufacturing-delivers-exciting-results/)).
    Thread 2's README still calls the vanes ABD-900AM; thread 3's `E2-T07` now says only "a proprietary nickel
    superalloy powder".
  - The synthesis's only regional tie for E2 was IPA's ownership of the IPP Renewed units.
  - Baker Hughes has redesigned stage 1 nozzles for laser powder-bed printing: the Frame 5/1's in an in-house alloy
    (GT2024) and a PGT5A nozzle as an alternative to casting (GT2025). It has a national row.
  - The creep-testing partners in the region are Utah State's series creep rigs, the Colorado School of Mines, and
    INL's high-temperature testing (role only).
- **I1 has more regional makers than the synthesis named.** Seven companies in Utah, Arizona and Nevada hold
  510(k)s for printed Ti-6Al-4V ELI cages (ASTM F3001):
  - Innovasis, Nexus Spine, Reliance Medical Systems and Vy Spine in Utah
  - Additive Implants and Foundation Surgical Group in Arizona
  - Spinepoint in Nevada

  Highridge Medical (Colorado) and Xtant Medical (Montana) bring the regional count to nine, and FDA's registration
  data add a tenth, Addivation Medical in Reno, whose electron-beam-melted titanium cage is K190291.
  - **These ten count companies, each once, at their current sites.** Eight sites come from FDA's registration and
    listing data ([openFDA](https://open.fda.gov/apis/device/registrationlisting/), queried 2026-12-23), among them
    Addivation in Reno, Xtant in Belgrade and Innovasis (registered as INNO Holdings). Reliance Medical Systems and
    Spinepoint are not registered under their own names, so their sites come from their clearances (2022 and 2026).
    Xtant counts for the Fortilink TiPlus cages, which it sells.
  - **Thread 1's nine count 510(k) holders at the address on each clearance**
    (`data/i1_cage_by_state.csv` on its branch). That counts Innovasis twice (Innovasis, Inc. and INNO Holdings DBA
    Innovasis), files the TiPlus cages under Paradigm Spine in Germany and Addivation under New Jersey, and leaves
    Xtant out. The two nines match only in total, not company by company (the issue 569 synthesis, check C3,
    [PR 645](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/645)).
  - **Nexus Spine ranks first overall.** Its devices grew out of BYU's compliant-mechanisms research, and a member
    of that BYU team works there
    ([Deseret News, 2021](https://www.deseret.com/2021/11/11/22291329/how-utah-born-research-went-from-almost-disrupting-cellphone-business-to-advancing-spinal-repairs)).
    BYU's spine biomechanics lab lists alumni at Nexus Spine and Reliance Medical Systems
    ([BABEL](https://babel.byu.edu/alumni)), and Reliance and Vy Spine share a co-founder
    ([FAMU-FSU](https://eng.famu.fsu.edu/node/16768)), so one introduction may reach both Bountiful makers.
  - **Two regional labs cover the qualification tests:** ATS Colorado Springs (formerly Empirical Technologies;
    ATS is now part of SGS) for the mechanical tests, and Nelson Labs (Salt Lake City) for residue (cleaning
    validation) and biocompatibility tests. A2LA's directory lists the Colorado Springs lab's ISO/IEC 17025
    accreditation (certificate 2142.01, valid to January 2028), whose scope names ASTM F2077 and F2267 for cages
    and ASTM F382 for bone plates, so the lab also has an I3 row
    ([A2LA](https://customer.a2la.org/index.cfm?event=directory.detail&labPID=18031DD8-326B-4A93-81B6-3528C2875E5E)).
    Empirical's consulting group was FDA's correspondent on two printed-cage clearances (Foundation Surgical
    Group's K241487 and Carlsmed's K202034), so it may be able to introduce the lab to makers.
  - **Who makes the cages:** FDA's registration data list Nexus Spine, Additive Implants and Foundation Surgical
    Group as specification developers that do not manufacture at their own sites, and Innovasis's Utah site as
    the manufacturer of its cage lines. They name Zigg Design, a contract manufacturer in Nibley, Utah, as the maker
    of Vy Spine's printed FortiVy cage and most of Vy Spine's line; Zigg is now a target. 3D Systems' Littleton site
    is listed as contract manufacturer of interbody devices for other companies. None of these records says who
    does the printing itself. Spinepoint's own release does: Oaktree Additive in Tampa, Florida, prints the Flex-Z's
    porous titanium ([orthoworld](https://www.orthoworld.com/spinepoint-receives-fda-clearance-for-flex-z-cervical-cage/)).
    For the other makers, who prints is the first question on each call. [`coverage.md`](coverage.md) lists the
    other establishments found.
- **N2: NSUF's rapid-turnaround call cannot fund the capsule's irradiation.** NSUF's 2026 program slides say
  irradiations that need ATR, MITR, TREAT or HFIR do not qualify for rapid-turnaround experiments "due to
  expense/duration" ([NRDS](https://nrds.inl.gov/dataset/ae5f9832-9b89-4809-892c-39e0ba2f30a5)).
  - **What an RTE can fund:** ion irradiation or post-irradiation examination of printed coupons.
  - **What a capsule irradiation needs:** an NSUF award through DOE-NE's annual CINR call, under its NSUF-2 "Access
    Only" topic, which is open to university-, laboratory- or industry-led teams and carries no R&D money
    ([NSUF, 2026](https://nrds.inl.gov/dataset/d8790f41-cbdd-438a-89f1-5c2158bdfd45/resource/846661fa-0806-4917-8366-c27b809b78e2/download/nsuf-user-access-opportunities-foundations-of-irradiations-2026.pdf)).
  - The same RTE slides list, as a common issue, proposals found infeasible because the investigator had not talked
    to the facility before submitting.
  - ORNL has printed capsules and ATR corrosion liners for INL (ORNL/TM-2026/4722), which ties the two laboratories'
    rows.
  - Thread 3's test matrix first listed a rapid-turnaround experiment as one route to the first HFIR irradiation
    (commit `bdcf240a`, row `N2-T09`). Its current version (`26918c86`) cites the same slides and routes reactor
    time through the CINR call, as the letters here do.
- **I3: Walter Reed's 3D Medical Applications Center is outside the region.** The issue listed it as a regional
  starting point, but it is in Bethesda, Maryland. Its cranial plate (K253116, June 2026) is printed by electron-beam
  powder-bed fusion from Ti-6Al-4V, and it is the first clearance of its kind for a point-of-care institution. 3D
  Systems (Littleton, Colorado) says it provided expertise in process controls, design optimization, AM workflows
  and regulatory strategy for it; DHA's own article names no company.
  - No Utah hospital was found making printed titanium implants at the point of care.
  - The regional I3 makers are Paragon 28 (now Zimmer Biomet) and 3D Systems. FDA's 510(k) and registration data
    show no other regional maker of patient-specific devices; the region's other plate makers sell standard
    plates (see [`coverage.md`](coverage.md)). ATS Colorado Springs, accredited for the ASTM F382 plate bending
    test that KLS Martin's IPS clearance (K163579) used, is I3's regional test lab and its top-scoring target.
  - FDA's records show Paragon 28's titanium talus spacer is made at FIT Production in Germany and DOT America in
    Indiana. In 2024 FDA approved moving its inspection, labeling and packaging to Englewood, Colorado
    ([HDE supplements](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfhde/hde.cfm?id=H200001S006)). A
    regional printer could offer it a nearby second source.
  - FDA's registration data also list, at Paragon 28's Englewood site, patient-specific printed lattice plates of
    Ti-6Al-4V ELI designed from each patient's CT ([K183011](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K183011.pdf),
    2019), first cleared by Additive Orthopaedics. They are closer to this part than the cobalt-chromium talus
    spacer, so the Paragon 28 letter opens with them.
- **E1: the region's hydrogen plant is real, but its burners come from the turbine maker.** IPP Renewed's two
  M501JAC units were delivered in 2023 and began commercial operation in 2025, built for a start on a 30 % hydrogen
  blend. A project spokesperson, citing Mitsubishi, said they could burn 100 % hydrogen once their fuel nozzles are
  replaced ([Industrial Info, January
  2026](https://www.industrialinfo.com/news/article/new-energyai-ecosystem-takes-shape-in-utah--352263)), which is
  the burner-tip change this part stands for. Mitsubishi's own 2025 Technical Review paper says it applied metal
  additive manufacturing to a modified nozzle that lowers backfire risk in the prototype 100 % hydrogen combustor
  for its large JAC turbines ([MHI Technical Review
  62(3)](https://www.mhi.com/technology/review/sites/g/files/jwhtju2326/files/2025-09/e623020_1.pdf)). Sources
  disagree on the 100 % date: 2045 according to Mitsubishi Power and POWER Engineering, 2035 according to a January
  2026 trade article. Regional research partners exist: the University of Utah's flashback modeling and the Colorado
  School of Mines. NIST in Boulder runs hydrogen fatigue tests (role only).
- **N1: Palo Verde loads about 204 bottom nozzles a year (190 to 220, thread 1).** Westinghouse supplies its fuel,
  and APS asked in 2018 to load Framatome fuel as well (the NRC exempted its cladding in 2020). No source tied Palo
  Verde to debris failures. Utah State's Experimental Fluid Dynamics Laboratory is the closest regional flow-test
  partner. NovaTech has tested printed nozzle designs for debris capture and pressure drop, and NSUF has irradiated
  printed 718 and 316L in ATR to about 1 dpa at 280-300 C with General Electric; those 2024 results set the
  baseline for a printed filter's in-reactor data. For BWR fuel, Global Nuclear Fuel's new GNF4 uses its Defender+
  debris filter, and its 2024 patent on such filters says they may be printed, so it has a national row.
- **No alternate anchor.** No regional buyer was found for D1 or T2, and no second one for T3, so N1 keeps its
  slot. E2 also stays over its named alternate, E3: its top targets are a utility and labs rather than the turbine
  makers E1 shares, and Xcel Energy (20) is the highest-scoring target outside I1 (see [`coverage.md`](coverage.md)).

## First articles: what FT-1 prints

FT-1 prints AlSi10Mg and 316L today; IN718, Ti-6Al-4V, CP titanium and gamma-prime superalloys aren't on it. Each
letter therefore offers FT-1's prints as 316L geometry checks and the alloy pieces from a partner's machine, as
thread 3 plans ([PR 642](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/642) at `2a570c9`; the issue
569 synthesis, checks C2 and C6, [PR 645](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/645)). The
build fails if a letter for E1, I1, E2, I3 or N1 names FT-1 without saying 316L.

| Part | On FT-1 | On a partner's machine |
|---|---|---|
| `E1-h2-burner` | the whole micro-injector in 316L, as a geometry check | IN718 tips (the University of Utah's open-parameter Aconity MIDI) |
| `I1-interbody-cage` | 316L geometry checks | Ti-6Al-4V ELI lattice coupons and cages on a finer-spot machine: the cage struts (0.16-0.37 mm) are below FT-1's estimated 0.4 mm limit |
| `E2-cooled-vane` | a full-size trailing-edge coupon with the in-wall cooling channels, in 316L as a geometry check | superalloy crack coupons and creep specimens |
| `N2-irradiation-capsule` | end caps, and whole housings lying down (FT-1 is 11-15 mm tall), in 316L and in a 316H lot from the lab's atomizer | the qualification sets' housings (the Aconity MIDI or a qualified printer) |
| `I3-patient-specific` | 316L geometry checks | Ti-6Al-4V plates and meshes (the Aconity MIDI, then a contract manufacturer's ISO 13485 line) |
| `N1-debris-filter` | the full-size 8 x 3-cell filter strip and 0.3-1.0 mm strut coupons, in 316L | 718 strut and mesh coupons (the Aconity MIDI) |

E2's coupon follows thread 2 ([PR 641](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/641)), which
rebuilt PSM's 501F-class row-1 vane to grade C: a 247 mm chord and a 166 mm span, too big for FT-1 even as a
full-size slice. The coupon is the aft 100 mm of its section, 11 mm of span.

## Volumes

Each row's `letter_volume` comes from thread 1's `part_volumes.csv` at commit `9eb8c200` (DAL issue 636, a draft dated
2026-12-23). It gives three figures:

- the yearly total for the part family
- the exact-part rows
- the printed share

Where a target has a figure of its own, it follows after "Target-specific", for example Palo Verde's nozzles a year or
Xcel's two units. The templates' drafter's notes carry the same figures. A letter states the signer's own need, sized
against these, and never a number the signer has not agreed to.

## Rules followed

- **Public sources only.** Nothing CUI, ITAR, distribution-limited or export-controlled, and nothing on naval
  nuclear propulsion.
- **People.** A person is named only where a public source shows them speaking on the part or its family, and the
  row links that source. Every other row gives a role. No one is named at a national laboratory, at NIST or at the
  lab's partner companies. None of the targets is a partner company.
- **No contact details.** No e-mail addresses, phone numbers or street addresses appear in any file here.
- **No business details.** No quotes, prices for a named partner, or company plans and finances.
- **The build checks all of this.** It fails on e-mail addresses, phone numbers, street addresses, a list of
  banned financing terms and a named person at a national laboratory. It also fails on an e-mail at or over 170
  words with any target's hook in place, a letter over 400 words, or a letter for E1, I1, E2, I3 or N1 that names
  FT-1 without saying 316L.

## Links

All 190 source links in `loi_targets.yaml` were checked on 2026-12-23, along with the links in the templates, e-mails
and coverage notes. [`link_check.csv`](link_check.csv) has the result for each.

- **Fixed:** three dead links (a patent gazette page, a removed brochure and a mistyped conference URL) were replaced.
  The brochure's pore-size figures were dropped with it.
- **Replaced or backed up:** claims that rested on pages refusing automated requests now cite readable copies or
  records: INL's own slides on the ATR capsule for Kairos, FDA's records for the talus spacer and Vy Spine's PEKK
  cage, the Federal Register for Palo Verde's Framatome fuel, NSUF's slides for MITR, BioSpace's copy of VB Spine's
  release, and the Mines thesis record.
- **Markings:** every cited PDF was searched for proprietary, export-control and distribution markings. Two sets
  of slides that DOE posts publicly carry a company's proprietary marking: NovaTech's program-review slides, and UC
  Irvine's 2023 and 2024 workshop slides (Collins Aerospace). The rows that used them now cite DOE's own summaries,
  UC Irvine's unmarked 2021 slides and a 2022 UC Irvine thesis instead, and drop the details only the marked slides
  gave.
- **How each link was read:** most loaded from the runner. Pages that refused the runner were retried through the
  lab's network (BYU, through the CubXL Pi), then in a browser, then with a fetch tool. DOIs were checked against
  their DOI metadata.
- **Final re-check (05:00 UTC):** every link answered as recorded, except the Mines thesis record, which loaded
  earlier the same day and now refuses automated requests. Links added after it were read when they were added.
- **Still unchecked:** 2 pages refused every automated request: NSUF's MITR page and a DOE Idaho environmental review.
  Each sits beside a readable source for the same claim, and a person can open them in a browser. APS's 2019 letter
  in NRC's ADAMS was read from the fetch tool's download. Nexus Spine's October 2022 release, which also refused,
  was replaced by orthoworld's report of the same milestone.

## How to use this

1. **Pick a target.** Choose from the ranked CSV, or from the tables above for one part.
2. **Read its row.** Check `relation_to_part`, `role_to_approach`, `gain`, `letter_they_provide` and the sources.
   Re-check anything older than a few months.
3. **Send the e-mail.** Use the draft named in `outreach_email`, with the row's `email_hook` as its second
   paragraph. Send it from a lab or BYU address.
4. **Hold the call.** Use the questions in `outreach.md`. Ask who signs, and whether their office has its own letter
   rules.
5. **Draft the letter.** Start from the sector template and keep only the target's part. Check the call's own letter
   rules before sending the draft.
6. **Keep it private.** Signed letters, contact details and anything the target shares stay in the proposal's
   private folder, never in this repo (see CLAUDE.md).

## Open questions

- Who prints the regional makers' cages and plates, in-house or through a contract printer? This decides whether
  the letter offers a second source or only lattice data. FDA's records name the makers of Paragon 28's talus
  spacer (FIT Production, Germany, and DOT America, Indiana) and of Xtant's TiPlus cages (Paradigm Spine GmbH,
  Germany), and Highridge's page names Nexxt Spine (Indiana) as TrellOss's legal manufacturer. The Utah, Arizona and
  Nevada makers' FDA summaries name no printer. FDA's registration data show which of them make their own devices
  and name Zigg Design as Vy Spine's contract manufacturer, but no record found says who prints the lattice. Of the
  regional makers, only Spinepoint names its printer (Oaktree Additive, Florida), in its own release.
- Does Xcel want more printed hot-section parts, and does PacifiCorp plan any for Lake Side? Both are calls, not
  searches.
- Did IPP Renewed start hydrogen blending in 2026? Its units have run since 2025. In January 2026 the ACES Delta
  hydrogen plant was still finishing (Industrial Info), and blending was planned for the second quarter of 2026
  (Turbomachinery Magazine). In February 2026 HydrogenPro said all 40 of its electrolyzers there had run at 100 %
  load during commissioning, but no source read says whether blending at the turbines began.
- Which FY2027 CINR deadlines apply to an NSUF-2 proposal for a printed capsule? The FY2026 cycle took letters of
  intent in January and full applications in June, but the FY2027 call was not found (searched 2026-12-23).
