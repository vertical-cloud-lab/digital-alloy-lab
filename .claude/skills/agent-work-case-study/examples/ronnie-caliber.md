# Ronnie Guymon: from asking how EDS parameters are chosen to Mg measured against his own standards

- **Who:** Ronnie Guymon, a student working on CALIBER, a method for choosing SEM-EDS acquisition parameters
so that minor elements come out right. The test case is Mg in laser-printed AlSi10Mg (spec 0.20–0.45 wt%).
- **Where:** [caliber #1](https://github.com/vertical-cloud-lab/caliber/issues/1) (EDS parameters),
PRs [#6](https://github.com/vertical-cloud-lab/caliber/pull/6), [#8](https://github.com/vertical-cloud-lab/caliber/pull/8),
[#11](https://github.com/vertical-cloud-lab/caliber/pull/11), [#13](https://github.com/vertical-cloud-lab/caliber/pull/13) and
[#20](https://github.com/vertical-cloud-lab/caliber/pull/20), issues [#12](https://github.com/vertical-cloud-lab/caliber/issues/12)
(standards) and [#35](https://github.com/vertical-cloud-lab/caliber/issues/35) (AlSi10Mg data), and
[byu-vcl #110](https://github.com/vertical-cloud-lab/byu-vcl/issues/110) (polishing SOP). Jul 16 – Nov 30, 2026.
- **Volume:** by [`../scripts/timeline.py`](../scripts/timeline.py), Ronnie wrote 267 issue bodies and comments in caliber
and byu-vcl #110 up to Dec 1; 165 of them tagged the agent, and 11 of the agent's replies were errors.
- **Agent:** Claude Code through `anthropics/claude-code-action@v1`. From Aug 20 the caliber workflow ran a bare
`@claude` as `--model claude-fable-5 --effort max` and let `@claude+opus` switch to Opus
([workflow at `5fe37b2`](https://github.com/vertical-cloud-lab/caliber/blob/5fe37b243e/.github/workflows/claude.yml);
the Sep 8 and Sep 11 run logs show the same). By November a bare `@claude` ran `--model opus --effort max` (log of run
[43966162373](https://github.com/vertical-cloud-lab/caliber/actions/runs/43966162373)). Edison Scientific did literature
tasks once its API key was set (Aug 19). The analysis software was NIST DTSA-II (Polaris, `dtsa2-15.1.50`) and eXSpy 0.3.2.

**Quote conventions.** Text in curly double quotes is verbatim and is checked against the linked comment by
[`../scripts/check_quotes.py`](../scripts/check_quotes.py). Square brackets inside a quote replace text (a GitHub
handle, a local file path, or the first names of campus microscopy facility staff, given here by role). Typos are
left as written. Xavier is a fellow student.

## The flow

Each phase reads left to right, and the phases run top to bottom. Node shapes: rectangle = ask, double-edged box
= agent did, slanted box = bench check or try, hexagon = someone looped in, flag = dead end or correction,
rounded = result.

```mermaid
flowchart TD
  subgraph P1["Jul 16 - Aug 19: how are EDS parameters chosen?"]
    direction LR
    A1["Ask: how were the parameters behind the standards chosen?"]:::ask
    X1>"Edison key empty; agent answers from physics"]:::fix
    X2>"Create a PR gets a branch; asked again, PR 6"]:::fix
    L1{{"Training with the SEM specialist; eXSpy picked from PR 8"}}:::loop
    B1[/"First EDS session with Gage: the report seems to say 2 pct Mg"/]:::bench
  end
  subgraph P2["Aug 19 - Sep 2: why does Mg read high?"]
    direction LR
    A3["Ask: get Mg from 2 to the expected 0.5"]:::ask
    G1[["Agent: will not tune to a target; eXSpy demo"]]:::agent
    B2[/"Runs the demo on his own spectrum"/]:::bench
    X3>"Ronnie: eXSpy is for TEM, and I said SEM"]:::fix
    G2[["Agent concedes; the 2 was a map legend; DTSA-II"]]:::agent
    B3[/"DTSA-II will not start; he finds the launch command"/]:::bench
    L2{{"Sterling: one PR per topic, zip the files"}}:::loop
    A4["Narrower asks: one question, old papers, the math"]:::ask
    X4>"Agent owns a misleading caption; units fixed"]:::fix
  end
  subgraph P3["Aug 31 - Nov 13: his own standards"]
    direction LR
    G3[["Agent: MgO not Mg; sources; Faraday cup; count target"]]:::agent
    L3{{"Facility staff, Xavier, ICP-MS faculty"}}:::loop
    B4[/"Buys, polishes and cleaves Al, Si and MgO"/]:::bench
    B5[/"Records standards at 5 to 25 kV with cup currents"/]:::bench
  end
  subgraph P4["Nov 16 - Nov 30: the Mg number"]
    direction LR
    B6[/"First standards-based quant: Mg 0.17 to 0.63, zero at 25 kV"/]:::bench
    A5["Ask: review my DTSA-II session video"]:::ask
    G4[["Agent: MgO entered as pure Mg; standards at high dead time"]]:::agent
    R1(["Re-run with MgO: 0.36 wt pct Mg, inside spec"]):::result
    X5>"Later trials: pure-Mg default again, amp-time mismatch"]:::fix
    R2(["Next: independent chemistry still pending"]):::result
  end
  A1 --> X1 --> X2 --> L1 --> B1
  A3 --> G1 --> B2 --> X3 --> G2 --> B3 --> L2 --> A4 --> X4
  G3 --> B4 --> B5
  L3 --> B4
  B6 --> A5 --> G4 --> R1 --> X5 --> R2
  P1 --> P2 --> P3 --> P4
  classDef ask fill:#dbeafe,stroke:#1d4ed8,color:#111
  classDef agent fill:#ede9fe,stroke:#6d28d9,color:#111
  classDef bench fill:#dcfce7,stroke:#15803d,color:#111
  classDef loop fill:#fef9c3,stroke:#a16207,color:#111
  classDef fix fill:#fee2e2,stroke:#b91c1c,color:#111
  classDef result fill:#e5e7eb,stroke:#374151,color:#111
```

## Node by node

Times are UTC, from the comment timestamps.

### Jul 16 – Aug 19: how are EDS parameters chosen?

**A1 · Ask · Jul 16 · Ronnie** opened caliber #1 with the question.
- “@claude using Edison Scientific, explain how parameters are decided for EDS.  I don't want an answer of "consult existing standards", I want to understand how the parameters for those standards were chosen.” ([issue body](https://github.com/vertical-cloud-lab/caliber/issues/1))
- Nothing ran: the issue was opened at 19:32 and the Claude workflow was added at 19:52 ([commit `3e90633`](https://github.com/vertical-cloud-lab/caliber/commit/3e906330da7ddbb4af8083f3b214baa86484dad9)). He posted the same text again as a comment at 20:59 ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-4996536040)).

**X1 · Dead end · Jul 16, 5 min** · the agent tried Edison and could not log in.
- “Edison Scientific could not run — the API key secret is empty” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-4996538120))
- It said so plainly and answered anyway: “Answered the question from established characterization physics” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-4996538120)). Edison first ran in this repo on Aug 19 ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5346095380)).

**X2 · Correction · Jul 23 · Ronnie**
- “@claude create a PR to understand more about DAQ during EDS” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5061601776)) got a document, [`docs/eds_daq.md`](https://github.com/vertical-cloud-lab/caliber/commit/446c7786addab494246c63551422f0d590a3011c), on a branch with a "Create PR" link, but no PR.
- “@claude no I just want you to create a pull request” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5061669260)) got PR #6 in 39 s.

**L1 · Loop-in · Jul 23 – Aug 12** · Ronnie prepared for EDS training with the campus SEM specialist and picked his tools.
- “I have a meeting with [a microscopy facility staff member] today to get trained for EDS using their EDAX system. I want to use eXSpy. What data should I ask to collect in order to use eXSpy” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/6#issuecomment-5093196163))
- He chose eXSpy from an agent comment that Sterling had asked for in PR #8 ([agent comment](https://github.com/vertical-cloud-lab/caliber/pull/8#issuecomment-5076136129)): “I'm gonna try eXSpy first” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5093033518))

**B1 · Bench · Aug 19 · Ronnie and Gage** ran their own EDS session.
- “We have an EDS session scheduled for Wednesday the 19th at 11:30am, after which we will spend time using claude and getting familiar with the software.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/6#issuecomment-5269718936))

### Aug 19 – Sep 2: why does Mg read high?

**A3 · Ask · Aug 19 19:42 · Ronnie**
- “help me learn how to code with those packages and show what I can do to manipulate the findings, specifically to get the Mg wt% from 2% to the expected 0.5%.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5347137497))

**G1 · Agent did · 10 min** · declined the framing and built a tested demo on a synthetic spectrum ([`scripts/eds_mg_quant_demo.py`](https://github.com/vertical-cloud-lab/caliber/commit/ef72e46db20c088ae011b0e48900b1cd1e87726c), eXSpy 0.3.2).
- “adjusting parameters until the answer matches expectation isn't measurement — and you don't need to do it.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5347139642))

**B2 · Bench · Aug 20 · Ronnie** ran the code on his own `.msa` file and reported what he had to change.
- “I had to use the s.axes_manager line to change the x-axis name since it was given in "EV", while the system only accepts "keV" or "eV".” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5358566070))
- He also corrected an input: “Also the 0.05-0.07% was a mistake, it was supposed to be 0.5-0.7%.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5358566070))

**X3 · Correction · Aug 20 17:11 · Ronnie** caught a wrong recommendation.
- “Did you not think about this before suggesting eXSpy?  Did I just not tell you we were using and SEM? I thought I did.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5359229037))

**G2 · Agent did · 11 min** · agreed, then ran his real spectrum (he attached it as CSV).
- “You're right about eXSpy, and yes, you told me it was SEM” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5359231847))
- “your report's "2% Mg" is a map-pixel fraction, not wt% — the vendor's own quant says 0.94 wt%” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5359231847))

**B3 · Bench · Aug 20–21 · Ronnie** could not start DTSA-II on his laptop.
- “When I open the .exe file, the loading screen opens up for a quick second then closes.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5360235170))
- The agent's first fix pointed at a folder that didn't exist: “I hardcoded an assumed install path; yours is [path]. That one's on me.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5360925051))
- Four tagged follow-ups on Aug 21 errored within seconds, ending with “@claude are you there?” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5371975549)). Those logs have expired (HTTP 410), so the cause is unknown.
- He found the launch command himself 80 min later: “java-runtime\bin\java.exe --add-opens java.base/java.lang=ALL-UNNAMED --add-opens java.base/java.util=ALL-UNNAMED --add-opens java.desktop/java.awt=ALL-UNNAMED -cp "dtsa2-15.1.50.jar;*" gov.nist.microanalysis.dtsa2.DTSA2” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5372807935)). He later reported that it also worked for another student with the same laptop model ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5768010844)).

**L2 · Loop-in · Aug 20 · Sterling** on how to work with the agent.
- “easiest of which is to zip it and then attach it” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5360744016))
- “I'd also recommend moving pings to the PR I just created so that it's fixed to the same branch (every claude ping on an issue creates a new branch)” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5360744016))

**A4 · Ask · Aug 21 – Sep 1 · Ronnie** narrowed and checked. These are the turns that moved the work.
- With his own number: “@claude+opus using the k-ratios from the EDS report, I got the Mg wt% to be about 0.9% as well.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5373657846)) Reply: “The 0.9 wt% number: better, but not yet in spec” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5373659985))
- On sources: “@claude+opus I want you to check make sure these papers are still relevant.  Some of them seem to be over 20 years old, one of them is from 1968.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5441794888)) Reply: “8 of the 10 old papers hold up” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5441797960))
- On length: “@claude+opus I think you are misunderstanding a lot of what I am saying, and giving me lots of extra info.  All I want to know is if having a greater interaction volume will have a negative impact on accuracy.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5443368102)) Reply in 48 s: “Short answer: no — not by itself.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5443370882))
- On trust: “I'm confused with what you are doing and saying that I can trust.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5497387630))
- On the math, the comment the MRS talk page links as Ronnie's session: “I assume you are talking about equation 10 from the K-O paper.  However when I did it, I 4.1578x10^-10cm^3/mol. I can't see where the kV cancel out either.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5498024364))

**X4 · Correction (by the agent) · Sep 1**
- “The genuine fault is mine: the "63%" caption described a material ruler, and it read like a statement about your measurement.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5497391049))
- “Your 4.1578×10⁻¹⁰ is the right answer in disguise: multiply it by exactly 10⁵ and it's 0.41578 µm.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5498027249))
- Ronnie then set his own test of the agent's recommendation: “From section 4 of [the PR 11 comment], claude said that using the CALIBER criteria, the ideal voltage would be 5kV for AlSi10Mg. Test this hypothesis and if CALIBER worked right.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5496243634))

### Aug 31 – Nov 13: his own standards

**G3 · Agent did · Aug 31 – Sep 29** · answered the questions that set up the standards.
- “@claude make list of options for standards for Mg as well.  If I remember right, I should use MgO for the standard instead of Mg, right?” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5484271150)) Reply: “Yes — MgO, not Mg metal.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5484274140))
- On the beam current he set: “No — 3.2 nA is a request, not a measurement. The cup and picoammeter turn it into one” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5484358376))
- He measured first (PR #13: 770k, 1.54M and 3.08M counts at 5 kV): “It doesn't seem like we have yet hit the point of diminishing returns yet between the count time and the greater noticeability of the Mg peak” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/13#issuecomment-5735303619))
- On how long to count: “set a count target rather than a time: about 8M counts, collected as 8 areas × 1M counts.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/12#issuecomment-5900877003))
- Sterling asked for a headless DTSA-II check: “@claude ensure that you can run DTSA-II programmatically” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5629975777)). The agent installed it on the runner and committed [`scripts/dtsa2_headless_setup.sh` and `scripts/dtsa2_headless_demo.py`](https://github.com/vertical-cloud-lab/caliber/commit/134dfa178ba8ed1bf2c2d834fb486dce9d3be172), a simulated-standards quant of a synthetic spectrum.
- Ronnie asked for one record of the reasoning: “@claude create a pdf compling all the ideas I have voiced and written down from #13 , #15 , and #11, or ideas that you have expressed and I have confirmed we want to do.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5691267937)) Result: [`docs/eds_parameter_ideas.pdf`](https://github.com/vertical-cloud-lab/caliber/commit/7c4710851590eb9da5813c3318e4e4061349bb7a), with each idea marked as his or the agent's.

**L3 · Loop-in · Sep 2 – Nov 28**
- The SEM specialist: “He also shared how there is a limit to what EDS can do, and agreed that the path we are taking seems to be the best way to achieve high-accuracy wt% measurements for elements with <1wt%” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5513720218)). Ronnie took these notes back to the agent the same day ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5515604222)).
- Facility staff: “After talking with [three microscopy facility staff members] today, they agreed that having a baseline of 1 million counts is a good idea.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/13#issuecomment-5609952233))
- A fellow student: “From my conversation with [Xavier], we are going to want to use ICP-MS just once on our tensile sample to get a standard "truth" that we measure our EDS measurements against.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5574532841))
- On Nov 28 another student reported that campus ICP-MS can't do the HF digestion needed for the Si: “BYU doesn't have capabilities to handle HF” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/12#issuecomment-7240596667)).

**B4 · Bench · Sep 18 – Oct 9 · Ronnie** made the samples and standards.
- He wrote the polishing SOP and had the agent check it: “@claude look at the above SOP, turn it into a readable PDF, and replace anywhere that says "petri dish" with "glass container".  Look to see if there are any confusing parts.” ([comment](https://github.com/vertical-cloud-lab/byu-vcl/issues/110#issuecomment-5736377062))
- He caught a conflict in the advice: “@claude didn't you say at some point to avoids using silica because it could affect the EDS results?” ([comment](https://github.com/vertical-cloud-lab/byu-vcl/issues/110#issuecomment-5839147182)) The final polish became 0.1 µm diamond film: “Yes: going from 1 µm alumina straight to 0.1 µm diamond film is a normal jump” ([comment](https://github.com/vertical-cloud-lab/byu-vcl/issues/110#issuecomment-5919683351))
- The MgO cube didn't cleave the way the agent described: “noting that it did not cleave when I tried placing a razor on the {1 0 0} plane and hitting it with a hammer.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/12#issuecomment-6048122510)) The agent moved this into [PR #20](https://github.com/vertical-cloud-lab/caliber/pull/20). Two days later: “I got the MgO crystal to cleave, I used the part of the blade that is located farther in the handle, so the blade was all the way extended.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/12#issuecomment-6090069989))

**B5 · Bench · Nov 11–16 · Ronnie** recorded the standards.
- MgO: “Collected data at 3.2nA (since that is what we will be using for our AlSi10Mg sample) at 5,10,15,20,25kV.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/12#issuecomment-6803490926)) Pure Al followed on Nov 13 ([comment](https://github.com/vertical-cloud-lab/caliber/issues/12#issuecomment-6865364302)).
- He stored the Faraday-cup current in each `.msa` header as the agent suggested: “I tried what claude suggested, and it worked! In the future, we should always edit the .msa file with the faraday cup amperage.” ([comment](https://github.com/vertical-cloud-lab/caliber/pull/20#issuecomment-6931108247))

### Nov 16 – Nov 30: the Mg number

**B6 · Bench · Nov 16 20:56 · Ronnie** ran standards-based quant in DTSA-II on the six Sobol seed spectra.
- “The Mg range was between 0.63% and 0.17% for the normalized mass fraction with voltages from 5kV to 20kV.  In both runs with 25kV, the Mg mass fraction was 0%.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-6929087563))

**A5 · Ask · Nov 16 22:02 · Ronnie**
- “@claude here's a video showing how I've been running quant, see if there's anything I'm doing wrong.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-6930725522))

**G4 · Agent did · 18 min** · read the 21 attached `.msa` files and the PDF report, checked the DTSA-II source, and recomputed the correction with DTSA-II's own XPP code.
- It could not watch the video: “YouTube blocks this runner, so I saw only its 3 auto-generated stills” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-6930731960)). The run log shows it trying `yt-dlp`, then fetching the thumbnails.
- “MgO is being quantified as pure Mg. That makes every Mg number 1.8× (5 kV) to 2.8× (25 kV) too high. With it fixed, the 5 kV run gives 0.35 wt% Mg, inside AlSi10Mg's 0.20–0.45% range.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-6930731960))
- “The 10–25 kV standards were collected at 60–99% dead time.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-6930731960))

**R1 · Result · Nov 16 23:07 · Ronnie**
- “I found that on the Mg standard it says it's for pure Mg instead of MgO, which can be changed by clicking on "Pure Mg" and then selecting "MgO".  Doing this, I got a Mg wt% of 0.36%, which is perfect!” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-6932102975))
- His Nov 18 report gives Sobol 1 as “Mg: 0.0036±0.0001” with “Sum: 1.0334±0.0023” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-6968567275)). Sobol 2–6 had sums of 1.13–1.34 in the same report, the dead-time problem G4 flagged for the 10–25 kV standards.

**X5 · Correction (by the agent) · Nov 30** · while answering a question about a peak near 3 keV, the agent checked the newer trials.
- Ronnie's ask set a length: “Use Edison, keep your answer to 5 sentences, but lmk if there is any VERY important info you cut out to keep that 5 sentence response.” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-7294201553))
- “The peak just under 3 keV is a detector artifact, not argon” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-7294211392))
- “Trials 11 and 14 have the Mg standard set to Pure magnesium again” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-7294239444))
- “Trials 6 and 8–14 (Nov 18) were recorded with Amp Time 0.96 µs. The standards and every other run used 7.68 µs” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-7294239444))

**R2 · Next · Nov 30 · Ronnie** opened [caliber #39](https://github.com/vertical-cloud-lab/caliber/issues/39).
- “Work on creating a system that uses AI (like Claude and Edison) to see what parameters would result in the highest EDS accuracy.” ([issue body](https://github.com/vertical-cloud-lab/caliber/issues/39))

## What the record shows about the prompts

- **Say what you don't want.** The first question ruled out “consult existing standards” ([issue body](https://github.com/vertical-cloud-lab/caliber/issues/1)), and the answer explained where the numbers come from (A1, X1).
- **A prompt that asked for a target number got pushed back, and that helped** (G1). The agent treated the gap between 2 % and 0.5 % as a processing error to find. The 2 % turned out to be a map legend (G2), and the 0.36 % came from fixing an input (R1), not from tuning.
- **Checking the agent's numbers by hand found its mistakes** (X3, X4). Both corrections started with Ronnie redoing a step himself.
- **Narrow prompts got short, usable answers.** “All I want to know is if having a greater interaction volume will have a negative impact on accuracy.” got a 48-second reply ([comment](https://github.com/vertical-cloud-lab/caliber/pull/11#issuecomment-5443368102)).
- Length limits held: “Give me a 4 sentence answer” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/35#issuecomment-6931589712)), and the 5-sentence limit with its request to flag what was cut (X5).
- **The data has to reach the runner.** Zipped `.msa` files, a CSV and the DTSA-II report PDF worked. YouTube links did not, because YouTube blocks the runner (G4).
- **Ask for a PR in so many words.** The first request got a pushed branch and a link, and the PR came only after “no I just want you to create a pull request” ([comment](https://github.com/vertical-cloud-lab/caliber/issues/1#issuecomment-5061669260)). Keeping one topic per PR stopped each ping from making a new branch (L2).
- **Errors had causes outside the prompt.** The run logs that survive show a usage limit on the default model (Sep 11, [run 34641938863](https://github.com/vertical-cloud-lab/caliber/actions/runs/34641938863): HTTP 429, `You've reached your Fable limit. Switch to another model to continue.`), an install failure (Sep 8, [run 34292016810](https://github.com/vertical-cloud-lab/caliber/actions/runs/34292016810): `Claude Code native binary not found`) and out of usage credits (Nov 6, [run 42273065143](https://github.com/vertical-cloud-lab/caliber/actions/runs/42273065143)). On Sep 8 he re-sent the request with full URLs 40 min later and it worked; the log shows the first failure had nothing to do with the wording. The Aug 21 logs have expired.
- **`@claude+opus`** appears in 14 of his tagged comments, 13 of them Aug 21–27, when a bare tag ran a different default model.

## The result, and what it is not

Against standards he bought, polished, cleaved and measured himself, with Faraday-cup currents in each file,
Ronnie's 5 kV AlSi10Mg spectrum gave 0.36 wt% Mg once MgO was entered as MgO (R1). That is inside the alloy's
0.20–0.45 wt% range. Earlier numbers were about 1.5 wt% from the vendor software's standardless quant and
0.9 wt% from his first k-ratio pass (A4). It is one spectrum at one voltage. The 10–25 kV standards still need re-collecting at
lower dead time, two later trials repeated the pure-Mg default, and the independent chemistry (ICP or WDXRF)
had not been done by Nov 30.
