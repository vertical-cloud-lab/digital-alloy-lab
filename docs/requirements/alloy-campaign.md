# New alloy discovery campaign, composition space and characterization: Sterling's requirements

As of 2026-12-12, compiled for [issue 401](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/401). Sources and format: [README](README.md).

## Hard constraints

- **Element palette:** Al plus Mn, Cr, Zr, Mg, Si, Cu, Ti, Fe, Ni, Ce, Sc, Li, Er, Zn, Sn. ([issue 71, 2026-04-30](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/71), [issue 87, 2026-05-13](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/87))
- **Bounds:** only Al has a real lower bound; every other element's lower bound is 0, with the others summing to 1 minus the Al fraction. ([issue 71, 2026-04-30](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/71))
- **Powder-only feedstock:** every feedstock must arrive at BYU as powder, with no ingot machining or remelt step. ([PR 88, 2026-05](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/88), "per PI direction")
- **Supplier route:** off-the-shelf research-grade catalog powders by default; Valimet toll atomization is a contingency only. ([PR 88, 2026-06](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/88), "per PI direction")
- **Al matrix:** high-purity 4N (1199-equivalent) Al powder, keeping Fe, Si and Cu impurities out of the alloy chemistry. ([PR 88, 2026-06](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/88), "per PI direction")
- **In-house atomization:** elemental and master-alloy powders are feedstock dosed into the Al melt and atomized in-house on the rePOWDER; this is the immediate procurement goal. ([PR 88, 2026-06](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/88), "per PI direction")
- **Round-1 spend:** immediate precursor spend capped at about $2,000–$5,000 of startup funds, in research quantities, not the full award budget. ([PR 88, 2026-06](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/88), "per PI direction")
- **Clean between runs:** thoroughly clean out the atomizer for each run. ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277))

## Objectives

### Goal and deadline

- **Paper deadline:** "PAPER DUE DATE: Feb 28, 2027". ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277))
- **Goal:** for aluminum, an alloy stronger than AlSi10Mg and/or with less critical minerals than Scalmalloy: "Either of those options are preferable. If we can do both, even better." ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277), [transcript cross-check, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7123432962))
- **Ideal:** better performance and fewer critical minerals than Scalmalloy, "unlikely" but "the region of interest". ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277), [issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7123432962))
- **Critical minerals:** counted by overall amount, not number of elements: "the more that there is, that also is expensive". ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7123432962))
- **New baselines:** EOS Al5X1 and/or Höganäs Al-HS1 as baselines on the Pareto front to expand, measured in-house to "show that we are improving" and that results are "on par" with industry. ([issue 277, 2026-11-27](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7228299314))
- **One-to-one comparison:** buy baseline powders and print and test them on the same machine, parameters and tests as the candidates, AlSi10Mg and Scalmalloy. ([issue 277, 2026-11-27](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7228299314))
- **Paper now:** start the campaign paper now so the campaign fills it as it runs. ([issue 277, 2026-11-27](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7226063500))

### Campaign scope

- **Run budget:** 40 atomizer runs over three months: 36 for the aluminum family, 4 for copper. ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277))
- **Chronology:** Thermo-Calc modeling picks alloys; atomize, print, characterize and measure against benchmarks; take high performers to independent verification. ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277))
- **Areas:** desktop 3D printing, mechanical and corrosion testing, atomization; explore buying a 3D printer and Thermo-Calc. ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277))
- **Pareto front:** map AM Al alloys across many properties in scope for Pareto optimality. ([issue 50, 2026-04-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/50))
- **Measure Thermo-Calc quantities:** measure what Thermo-Calc calculates, to check Thermo-Calc, pycalphad and cheaper models against reality. ([issue 262, 2026-11-14](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/262))
- **Search-space count:** should reflect each element's bounds and the NChooseK constraint. ([issue 92, 2026-06-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/92))
- **Processing dimensions:** define the 24 or more parameters that bound feasible LPBF regions (layer thickness, powder condition, etc.), "not just laser power and scan speed" (Adam Clare's point); PR 20 answers it, still open. ([issue 19, 2026-03-16](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/19))

### Testing

- **PIP testing:** probably 3–5 characteristic samples; high-temperature tests on the same samples are of particular interest; pricey, so perhaps an infrastructure grant. ([issue 134, 2026-03-05](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/134))
- **Cryo testing:** why cryogenic testing matters for aerospace alloys, aluminum specifically. ([issue 254, 2026-11-12](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/254))
- **Beyond room-temperature tensile:** elevated-temperature testing with the same rigor, mechanical tests beyond simple tensile, and tensile at different strain rates. ([issue 254, 2026-11-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/254#issuecomment-7236785659))

## Process rules

### Provenance and data

- **Provenance chain:** stock powder of known properties, set atomizing settings, set sieving, humidity kept below a threshold, set LPBF parameters, set tensile procedure; "doing justice to provenance" before expensive validation. ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7123432962))
- **Preliminary data:** per dataset, the raw files, a stress-strain plot or image, and a table against EOS and Nikon SLM datasheets; if a dataset isn't in the repo, say where and stop. ([issue 282, 2026-11-25](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/282))
- **Weekly meetings:** 30 minutes weekly, 10 of them spent on computers triggering prompts and recording. ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277))

### Paper and sourcing runs

- **Paper runs:** first establish where it stands (thread, PRs, branches, journal guidelines, recent comments); check references against Crossref; end with status, blockers with owners, and a realistic date. ([issue 277, 2026-11-27](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7226063500))
- **No outward actions:** don't submit, email anyone, publish a Zenodo record or preprint, contact vendors or place orders. ([issue 277, 2026-11-27](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7226063500), [issue 277, 2026-11-27](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7228299314))
- **Long runs:** plan for the full six hours, fan out without running out of memory, push often. ([issue 277, 2026-11-27](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7226063500), [PR 263, 2026-11-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/263#issuecomment-7236672326))
- **Sourcing:** vendors, price and lead time from public pages through the Pi, plus who to ask for a quote. ([issue 277, 2026-11-27](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7228299314))
- **Shopping lists:** validate all links, include prices, present multiple options and suppliers. ([issue 87, 2026-05-13](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/87))
- **Quote drafts:** vendor address from its own site, never guessed (form URL if none); formal quote to BYU for a PO; lead time, shipping to Provo, UT 84602, validity, handling notes. ([issue 277, 2026-11-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7244371885))
- **Quote draft form:** brief, polite, signed "Sterling Baird, Assistant Professor, Mechanical Engineering, Brigham Young University"; no budget figures; `outlook-drafts/<slug>.txt` with To, Cc, Subject. ([issue 277, 2026-11-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7244371885))

### Literature and visualizations

- **Literature:** use Edison extensively, plus the Pi's headed Chromium for Edison's articles and Google Scholar; cover vendors, manufacturers and industry use; give a few representative links. ([issue 254, 2026-11-12](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/254))
- **SOP animations:** animate every SOP step with realistic, validated CAD built from images, videos and published specs; review similar byu-vcl and DAL work first. ([PR 263, 2026-11-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/263#issuecomment-7236672326))

## Open questions

- **Freeze before ranking:** burden metric (B_NIR), front rule, 0.90 on-par threshold, dropping S1, O1 slot for an Al5X1 twin; approve buying Al5X1 and AlSi10Mg (Al-HS1, Scalmalloy?). Asked by Claude ([issue 277, 2026-11-27](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7228308921)), due Dec 1; unanswered.
- **Paper version and date:** version A, B or C; Feb 28 or about Mar 31; split with the Adv. Mater. article (#120); author order and CRediT; name the outside-chemistry contacts. Asked by Claude ([issue 277, 2026-11-27](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7226073050)); unanswered.
- **Baseline purchase terms:** do EOS's terms of sale allow outside analysis, publication and an in-house Al5X1 twin (patent check)? Add AlSi10Mg and Scalmalloy lines; Cc; 10 kg or 5 kg. Asked by Claude ([issue 277, 2026-11-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7244378733)); unanswered.
- **Gate G3:** he asked whether G3 still means "better than AlSi10Mg"; Claude found it asks only parity. Keep or revise? ([issue 277, 2026-11-25](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7175734334), [reply](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7175741369)); no decision.
- **Copper benchmark:** neither the issue nor the kickoff names a benchmark for the 4 copper runs. Asked by Claude ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7123432962)); unanswered.
- **Silicon:** avoid Si unless composition measurement of Si alloys (ICP-MS) is solved? Raised at the kickoff, speaker unclear ([issue 277, 2026-11-24](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7123432962)); unresolved.
