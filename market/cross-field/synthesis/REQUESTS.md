# Follow-up requests to the five threads (ready to post, not posted)

*Part of the [synthesis of DAL issue 569](README.md). One block per thread that needs a fix, from the checks in
[`CONSISTENCY.md`](CONSISTENCY.md). Each names the files and the exact change. Nothing here has been posted, and
nobody has been contacted. To send one, copy the block into a comment on the thread's PR and start it with the
Claude handle. The commits named are the ones this synthesis read.*

| Thread | Post on | Checks | What it asks |
|---|---|---|---|
| 2. Assemblies and test animations | [PR #641](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/641) | C1, C6, C8 | E2's alloy wording everywhere, re-voice and re-render E2; the FT-1 caveat; I3's alloy (Ti-6Al-4V when printed) |
| 1. Market volumes | [PR #643](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/643) | C2, C3, C6 | E2's stand-in label; I1's state table; the FT-1 caveat in six labels |
| 4. Letters of intent | [PR #640](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/640) | C2, C3, C6 | First-article lines in 58 letters; E2's trailing-edge coupon; one README sentence |
| 3. Qualification | [PR #642](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/642) | C2, C5 | Size `E2-T01` on the rebuilt vane; one sentence on what the days count |
| 5. Twin campaigns | [byu-vcl PR 589](https://github.com/vertical-cloud-lab/byu-vcl/pull/589) | C2, C7, and the README's "What it would take" | A rerun on thread 3's head, 4 arms × 12 seeds × 6 parts, plus two labeled variants |

## Thread 2: assemblies and test animations (PR #641, read at `95775af`)

```text
From the issue 569 synthesis (market/cross-field/synthesis/CONSISTENCY.md on PR #645, checks C1, C6 and C8). Please:

1. E2's alloy (C1). GT2023-102648 never says what PSM's printed row-1 vanes are made of; it calls ABD-900AM "a
   potential candidate material", and the Combined Cycle Journal says PSM's vane uses "a proprietary nickel-based
   superalloy". Thread 3 (E2-T07) and thread 4 already say so. Replace "the part PSM's GTOP7 (upgrade) prints in
   ABD-900AM" with "... prints in its own (proprietary) nickel superalloy" and drop ABD-900AM as the vane's material in:
   - README.md lines 61, 94-96 and 131 (component label "Printed row-1 vane, nickel superalloy (anchor)");
   - scripts/narration.py line 53 ("...upgrade prints in its own nickel superalloy"), then re-voice the E2 clip and
     the full cut and regenerate E2-cooled-vane.srt (caption 3) and cross-field-six-parts-full-cut.srt (caption 61,
     3:36), the chapters file and SHA256SUMS on the draft release anchors-cross-field-assemblies;
   - scripts/e2_vane.py lines 1, 15 and 80 (the exploded-view label), then re-render the E2 stills and the glTF;
   - scripts/compose.py line 45 (mat="nickel superalloy (proprietary), powder bed fusion");
   - vane/psm-gtop7-abd900-am-row1-vane/part.yaml lines 2, 16, 39 and 209, RECONSTRUCTION.md lines 1, 3, 5, 16, 75
     and 90, and build.py lines 1, 30, 48, 217, 219, 241 and 272: material "nickel superalloy (PSM; not public)";
     drop "about 35 % gamma prime" (that is ABD-900AM's); give the mass as "about 6.9 kg at 8.2 g/cm3, a typical
     gamma-prime superalloy (est.)". Rebuild the STEP, STL and RECONSTRUCTION.md.
   Optional: rename the folder to vane/psm-gtop7-row1-vane/ (slug and catalog id in part.yaml and build.py, paths in
   scripts/lib.py line 28 and scripts/bundle.py lines 21 and 26-27) and the material key "abd900" (scripts/lib.py
   313, tests.py 37, stations.py 171). Keep ABD-900AM where it is cited as a published candidate alloy. Don't change
   the geometry.
2. FT-1 (C6). FT-1's powders are AlSi10Mg first and 316L second. Where the README suggests printing a part on FT-1
   (E1, I1, E2, I3, N1), say it prints the geometry in 316L as a check, and that the alloy part comes from a partner's
   machine, as thread 3 plans. E2's suggestion is the trailing-edge coupon; N2's stays (316L, 316H from the atomizer).
3. I3's alloy (C8). K163579 covers machined CP titanium and laser-sintered Ti-6Al-4V (ASTM F136 powder), so the
   printed plate is Ti-6Al-4V, as thread 3 says. Change "commercially pure titanium" in scripts/narration.py line 101
   (then re-voice the I3 clip and the full cut and regenerate I3-patient-specific.srt, caption 2, and the full cut's
   captions near line 519), "CP titanium, laser sintered or machined" in scripts/compose.py line 51 (for example
   "Ti-6Al-4V, laser sintered (CP titanium when machined)"), and "CP Ti" in README.md line 63. The size needs no
   change: 100 x 8 x 2.5 mm on a 120 degree arc is the same plate as the 89.6 x 29.9 x 2.5 mm that threads 1 and 4
   give (its bounding box).
```

## Thread 1: market volumes (PR #643, read at `9eb8c20`)

```text
From the issue 569 synthesis (market/cross-field/synthesis/CONSISTENCY.md on PR #645, checks C2, C3 and C6). No
volume, price or value needs to change. Please:

1. I1's regional makers (C3), in i1_cage_makers.py and data/i1_cage_by_state.csv:
   - count holders by company: "Innovasis, Inc." (K231899) and "INNO Holdings Inc. DBA Innovasis" (K262025) are one,
     so Utah is 5 products from 4 holders;
   - Addivation Medical (K190291) is filed under Monmouth Beach, NJ, from its 2019 clearance; FDA's registration and
     listing data (openFDA registration 3023434937, listed 2023) put it in Reno, NV;
   - the Fortilink cages with TiPlus (K201453, K213493; your row P133, filed under Paradigm Spine, Germany) are sold
     today by Xtant Medical (Belgrade, MT), which thread 4 counts.
   Either add a column for the company's current site from FDA's registration data and count the region on it
   (Utah 4, Arizona 2, Colorado 1, Nevada 2, Montana 1: 10 companies, as thread 4 has), or keep the clearance
   address and say so in the README beside the table. Either way, fix the Innovasis double count.
2. E2's stand-in (C2), market_data.py line 578 and the README's E2 stand-in line: thread 2 rebuilt PSM's 501F-class
   row-1 vane to grade C (166 mm span, 247 mm chord, 838.5 cm3), about twice the SGT-800 vane's chord and too big for
   FT-1 even as a slice. Name it beside the SGT-800 and replace "full-size slice on FT-1" with "trailing-edge coupon
   (geometry on FT-1 in 316L)".
3. FT-1 (C6), market_data.py lines 392, 498, 578, 672, 758 and 850: FT-1 prints AlSi10Mg and 316L only. Change
   "prints whole on FT-1" to "geometry prints whole on FT-1 in 316L; the IN718 (Ti-6Al-4V, titanium, Alloy 718,
   superalloy) part on a partner machine" for E1, I1, I3, E2 and N1. N2: "prints whole on FT-1 lying down, in 316L
   today and 316H from the atomizer". Rebuild part_volumes.csv and the README.
```

## Thread 4: letters of intent (PR #640, read at `0b9c9e1`)

```text
From the issue 569 synthesis (market/cross-field/synthesis/CONSISTENCY.md on PR #645, checks C2, C3 and C6). No
volume or ranking changes. Please:

1. FT-1 (C6). FT-1 prints AlSi10Mg and 316L only; IN718, Ti-6Al-4V, CP titanium and the superalloy aren't on it. The
   first-article clause of every E1, I1, E2, I3 and N1 letter (58 of 65 rows in loi_targets.csv; the per-part
   ft1_piece and first-article text in loi/loi_targets.yaml) offers parts "printed on FT-1" in those alloys. Change it
   to what thread 3 plans, for example E1: "a 316L geometry check of the whole micro-injector on FT-1, and IN718 tips
   from a partner's open-parameter machine (the University of Utah's Aconity MIDI)"; I1: "lattice coupons and cages
   from a finer-spot partner machine, with FT-1 for 316L geometry checks". N2's seven letters already say "in 316L
   and in a 316H lot from the lab's atomizer" and can stay. Check the three templates for the same phrase. Rebuild
   loi_targets.csv.
2. E2's first article (C2). Thread 2's rebuilt vane is too big for FT-1 even as a full-size slice. Replace "a
   full-size slice of the in-wall cooling (0.6-1 mm channels) printed on FT-1" with "a trailing-edge coupon with the
   in-wall cooling channels, in 316L on FT-1 as a geometry check, and superalloy crack coupons on a partner machine".
3. I1 (C3), loi/README.md lines 155-158: thread 1's nine count Innovasis twice and file Xtant's TiPlus cages under
   Paradigm Spine, Germany, so "matches thread 1's 510(k) lookup" is a coincidence of totals. Say that your ten
   count companies by their current site (FDA registration data), and thread 1's nine count clearance addresses.
```

## Thread 3: qualification (PR #642, read at `2a570c9`)

```text
From the issue 569 synthesis (market/cross-field/synthesis/CONSISTENCY.md on PR #645, checks C2 and C5). Please:

1. E2-T01 (C2). The row builds 3 test vanes and 1 for cut-up in 2 builds, $11K-$44K and 30-75 days, "the geometry
   rebuilt to grade C or better first". Thread 2 has rebuilt it: 176.4 x 305.0 x 244.2 mm and 838.5 cm3 a vane
   (about 6.9 kg at 8.2 g/cm3, est.), so four are about 3.4 L of superalloy. Check the row's builds, cost and days
   against that size on the production machine you name (how many fit a build), and say what you assumed in
   estimate_method. Change the numbers only if they don't hold.
2. What the days count (C5). In the README's reading notes, one sentence: gates.csv counts days from the start of
   qualification (G1 at day 20), as one pass at each row's mid duration (the mean of low and high) with no failures,
   repeats or wait for money; the twin counts from funding, adds discovery (D1-D3) and retries, and draws each seed's
   pace geometrically between low and high.
```

## Thread 5: twin campaigns (byu-vcl PR 589, read at `e64cc79`)

```text
From the issue 569 synthesis in digital-alloy-lab (market/cross-field/synthesis/ on PR #645: CONSISTENCY.md checks
C2 and C7, and the README's "What it would take"). Please rerun the parts6-beyond campaigns:

1. Inputs: thread 3's test_matrix.csv at its head 2a570c9a (you ran 2b3bc42; I1-M05 and I3-T02 changed, see C7) and
   thread 1's part_volumes.csv at 9eb8c200 (the values the summary already uses; the campaign records will then name
   it). Update E2's labels in twin/parts6/beyond.py: the stand-in is PSM's 501F-class row-1 vane, rebuilt to grade C
   in DAL PR 641 (166 mm span, 247 mm chord), beside the SGT-800 vane 1; the first article is "a trailing-edge coupon
   with the in-wall cooling (0.6-1 mm channels) and crack coupons". The alloy stays "not stated". I3's anchor label
   "CP Ti plate (K163579)" becomes "Ti-6Al-4V plate (K163579's printed version)", which is what the truth model uses.
2. Arms and seeds: pKGFN, BOFN, the standard GP and the conventional lab; all six parts; 12 seeds per arm and part
   (seeds 0-11, as at e64cc79c), 288 campaigns, the 1,826-day horizon. Report every gate per arm (median seed, 25th-
   75th percentile, seeds reaching it), the paired change against e64cc79c, and programs, first articles (failed) and
   design-value failures per part and arm.
3. Two labeled variants, beside the main grid and not replacing it, 12 seeds each:
   - I1, pKGFN only: a knowledge gradient that knows a set failing its tensile yields no downstream data (your
     README's own suggestion), to see whether pKGFN's stall on I1 is the acquisition or the powder.
   - E2, all four arms: the same campaigns with a ten-year horizon (3,652 days), to show how many seeds reach G4 and
     G5 when time is not the limit.
   Keep every requirement as it is: the design-value rule (mean less one standard deviation), E2's 500 h at 900 C and
   200 MPa with three lots and the lot effect, I1's 0.13 wt% oxygen after ten reuses, and thread 3's specimen counts.
```
