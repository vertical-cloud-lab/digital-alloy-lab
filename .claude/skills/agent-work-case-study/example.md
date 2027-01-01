# Gage: two bronze atomizer runs, the agent's post-mortem, and the runs after it

**Contents:** [The flow](#the-flow) · [Node by node](#node-by-node) · [The result, and what it is not](#the-result-and-what-it-is-not) · [How this page was made](#how-this-page-was-made)

The agent first checked the run plan for the wrong alloy, because the plan named it, and Sterling, the PI, caught the mistake after run 1. Run 2 then failed, with most of the melt in the catch crucible. The agent's post-mortem, from Gage's video, the room livestream and the literature, concluded that the plate never got going, listed five other changes it couldn't separate, and corrected its own advice to keep the plate. Gage then found the plate's tungsten worn away and sieved run 1 to 91 %; with a new plate, the Nov 10 run went well.

## The flow

Each phase reads left to right, phases top to bottom. Rectangle = ask, double box = agent did, slanted box = check, flag = dead end or correction, rounded = result.

```mermaid
flowchart TD
  subgraph P1["Oct 27-28: two bronze runs"]
    direction LR
    A1["Ask, Ronnie: literature check of the run plan"]:::ask
    G1[["Agent: plan review, for the wrong alloy"]]:::agent
    C1[/"Gage, run 1: 97 percent by eye"/]:::check
    X1>"Sterling: the alloy was bronze, not Cu-30Ni"]:::fix
    G2[["Agent: bronze re-check, advice for run 2"]]:::agent
    C2[/"Gage, run 2: most melt in the catch crucible"/]:::check
  end
  subgraph P2["Oct 29-30: post-mortem"]
    direction LR
    A2["Ask, Sterling: post-mortem from video, stream, literature"]:::ask
    G3[["Agent: the plate never got going; corrects its advice"]]:::agent
    C3[/"Gage: tungsten worn off; 91 percent sieved"/]:::check
    G4[["Agent: yield check agrees; replace the 97"]]:::agent
  end
  subgraph P3["Nov 10-11: the runs after"]
    direction LR
    R1(["New plate: a good run, about 75 percent by eye"]):::result
    X2>"Analysis PR left for students to trigger; not triggered"]:::fix
  end
  A1 --> G1 --> C1 --> X1 --> G2 --> C2
  A2 --> G3 --> C3 --> G4
  R1 --> X2
  P1 --> P2 --> P3
  classDef ask fill:#dbeafe,stroke:#1d4ed8,color:#111
  classDef agent fill:#ede9fe,stroke:#6d28d9,color:#111
  classDef check fill:#dcfce7,stroke:#15803d,color:#111
  classDef fix fill:#fee2e2,stroke:#b91c1c,color:#111
  classDef result fill:#e5e7eb,stroke:#374151,color:#111
```

## Node by node

### Oct 27–28: two bronze runs
- **A1 · Ask · Oct 27 20:20 · Ronnie**, Gage's lab partner, before run 1: “Using Edison scientific, find any problems or complications that may occur with the parameters we have set.” The plan said “1.1kg 70% copper, 30% nickel”. ([issue body](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219))
- **G1 · Agent did · 44 min** · two literature tasks, both for the alloy the plan named: “Edison found no published ultrasonic atomization of 70/30 cupronickel, so this run would be a first.” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6452617451))
- **C1 · Check · run 1, posted Oct 28 01:06 · Gage**: “Today's run of the 630 or Nickel Aluminum bronze was incredible! I estimate 97% yield.” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6457884447))
- **X1 · Correction · Oct 28 03:54 · Sterling**, the PI, who had ordered the alloy; all five agent runs on Oct 27 had answered for the wrong one: “noting that for all of this, we were using nickel aluminum bronze (NAB)” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6460235121))
- **G2 · Agent did · 41 min** · re-checked for the bronze and advised on run 2: “For run 2, raise the graining pressure and use the turbo only to start the flow.” For the plate: “Keep. Photograph and weigh the plate before and after.” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6460239409))
- **C2 · Check · run 2, posted Oct 28 23:28 · Gage**: “I turned up the graining pressure to 0.23 from 0.19.”, “kept the ultrasonic plate as that also appeared to be in good working order” and “We got some, but the majority of it is in the catch crucible.” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6483417674))
  - “I also moved the plate up a little bit as with [the vendor's trainer] he was letting the aluminum roll down about a third of the plate for it to atomize” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6483417674))
  - The changes match G2's advice; the record doesn't say whether Gage read it first.
  - A note left with the video, “For Claude, the current PSI on the argon tank is 1150.”, had no mention tag, so it started nothing ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6483756041)). G3 answered it.

### Oct 29–30: post-mortem
- **A2 · Ask · Oct 29 01:56 · Sterling**, about Gage's runs, after asking the agent to read the thread, Gage's video and the room livestream and to search the literature: “What seemed to be the difference or trouble here?” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6485744205))
- **G3 · Agent did · 72 min** · transcripts, frames, literature results and a run record, in five commits on the [post-mortem PR](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/230): “Short answer: the plate never got going. The melt flowed fine, and the crucible drained in about 3.7 min.” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6485749381))
  - “Five other things changed at the same time, and each one makes starting harder, so I can't put it all on one cause” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6485749381))
  - It corrected its own run-2 advice: “And "keep the plate" should have said **same type, new plate**.” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6485749381))
- **C3 · Check · Oct 29 21:56 · Gage** sieved and weighed both runs: “we can see that the Tungsten has been "eaten" away from the carbon fiber.” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6509252104)) and “984.585g / 1079.886g = 91.17% Useable Yield from the first run!” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6509485831))
- **G4 · Agent did · 1 min 26 s, medium effort** · a yield spot-check Sterling asked for before the number went into a manuscript; no files changed: “Gage's weighings are consistent, and his 91.2 % for run 1 is sound.” The manuscript “still says "an estimated 97 % yield", which should be replaced.” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6517044293))

### Nov 10–11: the runs after
- **R1 · Result · Nov 10 run · Gage**, with a new plate: “Okay we had a really good run today hallelujah! I estimate 75% yield. Maybe more.” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6782720747))
- **X2 · Dead end · Nov 11 · Sterling** had the agent open a draft PR to analyze the new runs, but left the trigger to the students: “Don't actually do the analysis. Just create the PR. I'd rather Gage, Ronnie, or Audrey trigger that.” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6807863335)) The draft still had no comments on Dec 2, so by then those runs had not been analyzed.

## The result, and what it is not

The post-mortem's diagnosis (no strong turbo start, a reused plate and nozzle) fits what Gage then found at the bench, worn tungsten on the plate (C3). For the manuscript, G4 backed 91 % sieved and weighed for run 1 in place of 97 % by eye; the 75 % on Nov 10 is by eye.
Runs stayed unpredictable: on Nov 13 the bronze came out as pellets, not powder ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6869334131)), and Gage opened [an issue](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/269) for a post-mortem of his own, from whose frames he found that “the splash plate was installed backwards.” ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/269#issuecomment-6996075424))
This is one instrument and a few runs, in sequence: it doesn't show that the agent's advice made the Nov 10 run work.

## How this page was made

- **Who:** Gage Erickson, a student who runs the lab's ultrasonic atomizer; Ronnie Guymon, his lab partner; Sterling Baird, the PI.
- **Where:** one public [issue thread](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219) of 54 comments, Oct 27 – Nov 25, 2026, the agent's [post-mortem PR](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/230), and Gage's [follow-up issue](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/269).
- **Agent:** Claude Code (`anthropics/claude-code-action`) answering mentions in the thread, Opus at max effort or at medium when the mention asked for it; literature searches through Edison Scientific.
- **Selection:** one of the two arcs the method was worked out on, not a sample. Condensed: most failed agent runs, loop-ins and later runs are left out.
- **Times** are UTC, from comment timestamps. **Quotes** are verbatim, typos kept. **Names:** people appear by name, as in the thread; the vendor's trainer appears by role, under the lab's rule for partner staff.
