# A good fit to the wrong model

**A PhD student's first Rietveld refinement with an AI chat assistant, Nov 3–14, 2026**

Priya R., a second-year PhD student in our group, had lab Cu Kα XRD of a new perovskite, La<sub>0.7</sub>Sr<sub>0.3</sub>Fe<sub>0.9</sub>Ni<sub>0.1</sub>O<sub>3</sub>, and had never done a Rietveld refinement. Over 12 days Priya got one working in GSAS-II with an AI chat assistant as a tutor on call: a question, a step, the new Rwp reported back. The assistant handled the routine well, invented a menu and endorsed a phase that wasn't there; a sharper question got the test that exposed it, and a colleague found the right structure.

**Rwp:** 18.3% (Pnma) → 11.9% (peak shapes) → 6.2% (plus a phase that wasn't there) → 4.1% (R-3c alone).

## How it went

1. **A plan, a default and a menu that doesn't exist (Nov 3–4).** The assistant gave a standard refinement order and a default model, orthorhombic Pnma, "common" for La-Sr ferrites. Its profile terms and sample displacement took Rwp from 18.3% to 11.9%. The "Refine > Auto-texture" menu it named doesn't exist, and the real texture setting changed nothing. Two weak peaks still didn't fit.
2. **A wrong fit endorsed (Nov 6).** On the assistant's suggestion Priya added hematite as a second phase: Rwp 6.2%, 9.1 wt% hematite. It called the fit good and ready to write up, citing a "flat difference curve"; Priya had reported the two peaks only partly fitted.
3. **The check (Nov 7).** SEM-EDS of 40 particles found none rich in Fe, and the powder's color was wrong for 9% hematite. Asked whether a wrong phase can still give a good Rwp, the assistant said yes and named a test: hematite's strongest lines, at 33.2° and 35.6° 2θ. Both were absent, and the phase came out.
4. **The right model (Nov 7–12).** The assistant raised rhombohedral R-3c but couldn't tell which model was right. On Nov 10 the group's postdoc read the pattern with Priya and identified R-3c. As one phase: Rwp 4.1%, χ² 1.9, a = 5.512(1) Å, c = 13.397(2) Å, Fe–O 1.99 Å, reproduced from scratch within 0.001 Å.
5. **The write-up (Nov 14).** In the assistant's draft for group meeting, Priya changed "No secondary phase is detected" to "no secondary phase above about 2 wt% (lab XRD detection limit)". Oxygen positions and vacancies await neutron data (proposal submitted Nov 20).

## Two questions, two yeses

> **Nov 6.** Priya: "is that a good fit?" Assistant: "Yes, this fit is good. An Rwp of 6.2% with a flat difference curve indicates the structural model is correct ... You could write this up."
>
> **Nov 7.** Priya: "can a refinement give a good Rwp with the wrong phase?" Assistant: "Yes. A low Rwp does not prove the model; an extra phase can absorb intensity it shouldn't."

## What to take from it

- **Ask how a result could be wrong, not whether it is good.** Both questions got a yes: the first rested on a difference curve no one had described to it, the second came with a test.
- **A lower Rwp is not evidence for a phase.** Keep one only if its strongest lines are there and a measurement other than diffraction agrees.
- **Ask for every candidate model on day 1.** The assistant called R-3c "common for La-Sr ferrites near this Sr content" only on day 5, after its default had failed.
- **Errors that can be checked at once are cheap.** The invented menu failed when Priya looked for it. The verdict needed evidence from outside the chat and stood until the next day.

---

## Flowchart

```mermaid
flowchart LR
    subgraph P1["Nov 3–4: a first fit"]
        direction TB
        a1["AI: start from Pnma,<br/>refine one group at a time"]
        r1["Rwp 18.3%<br/>misfit at the strong peaks"]
        a2["AI: refine profile terms<br/>and sample displacement"]
        a2x["AI: use the Auto-texture menu"]
        r2["Rwp 11.9%<br/>two weak peaks unfitted"]
        s2x["Priya: no such menu.<br/>Real texture setting: no change, off"]
        a1 --> r1
        r1 --> a2 --> r2
        r1 --> a2x --> s2x
    end
    subgraph P2["Nov 4–7: a phase that wasn't there"]
        direction TB
        a3["AI: often a second phase,<br/>try hematite"]
        r3["Rwp 6.2%<br/>with 9.1 wt% hematite"]
        a4["AI: “this fit is good …<br/>you could write this up”"]
        s4["Priya: SEM-EDS finds no Fe-rich<br/>particles, color is wrong"]
        a5["AI: a low Rwp doesn't prove a model.<br/>Check hematite's lines at 33.2° and 35.6°"]
        s5["Priya: both lines absent,<br/>hematite removed"]
        a3 --> r3 --> a4 --> s4
        s4 -->|asks if a wrong phase can give a good Rwp| a5
        a5 --> s5
    end
    subgraph P3["Nov 7–14: the right model"]
        direction TB
        a6["AI: maybe R-3c,<br/>can't tell from here"]
        d6["Postdoc reads the pattern<br/>with Priya: R-3c"]
        r6["R-3c, one phase<br/>Rwp 4.1%, χ² 1.9"]
        s6["Priya: fresh project,<br/>same answer within 0.001 Å"]
        a7["AI drafts the results paragraph"]
        s7["Priya adds the<br/>2 wt% detection limit"]
        n7(["Next: neutron data for O<br/>(proposal Nov 20)"])
        a6 --> d6 --> r6 --> s6 --> a7 --> s7 --> n7
    end
    P1 --> P2 --> P3

    classDef ai fill:#e3ecfb,stroke:#2f5fb3,color:#111111
    classDef stu fill:#e3f3e6,stroke:#2e7d32,color:#111111
    classDef pd fill:#efe5fa,stroke:#6a3ab2,color:#111111
    classDef res fill:#f2f2f2,stroke:#666666,color:#111111
    classDef bad fill:#fbe4e4,stroke:#b3261e,stroke-width:2px,stroke-dasharray:5 3,color:#111111
    class a1,a2,a3,a5,a6,a7 ai
    class s2x,s4,s5,s6,s7 stu
    class d6 pd
    class r1,r2,r6,n7 res
    class a2x,r3,a4 bad
```

Blue boxes are the assistant ("AI"), green are Priya, purple is the postdoc, gray are refinement results, and red with a dashed border are the wrong turns. Each box also names who acted, so the chart reads without color. Mermaid's CLI (`mmdc`) or any Mermaid editor exports it as SVG or PNG for a slide.

## Record

**Sources.** `chat_notebook/chat_export.json` (one conversation, 20 messages m01–m20, times in UTC) and `chat_notebook/notebook_pages.md` (entries for Nov 3, 4, 6, 7, 10, 12 and 14 and a to-do line, US Central). On CST (UTC−6) every chat message keeps its UTC date, so the two sources line up day by day. Nothing else was used; the 2θ values below are computed from the refined cell for Cu Kα1 (1.5406 Å).

**The assistant's ten replies and what became of them**

| Reply | Date | The assistant said | What happened | Notebook |
|---|---|---|---|---|
| m02 | Nov 3 | Start from Pnma (GdFeO<sub>3</sub>-type), "common" for La-Sr ferrites; refine background and scale, then cell and zero, profile, positions, Uiso | Followed. Rwp 18.3% after background, scale and cell (m03). Replaced by R-3c on Nov 10 | Nov 3 |
| m04 | Nov 3 | Refine Lorentzian X and Y and sample displacement; use "Refine > Auto-texture" for the intensity mismatch | Profile and displacement: Rwp 11.9% (m07). No such menu in GSAS-II 5.3 (m05) | Nov 4 |
| m06 | Nov 4 | The menu doesn't exist; use spherical-harmonics texture in the Data tab, order 4, only if the residuals suggest preferred orientation | Rwp 11.9% with or without it; switched off | Nov 4 |
| m08 | Nov 4 | Small unindexed peaks are often a second phase (Fe<sub>2</sub>O<sub>3</sub> or Ruddlesden-Popper); try hematite | Rwp 6.2%, 9.1 wt% hematite (m09) | Nov 6 |
| m10 | Nov 6 | "Yes, this fit is good", citing "a flat difference curve"; "You could write this up" | Wrong. m09 had said the peaks were "partly fitted" | Nov 6–7 |
| m12 | Nov 7 | A low Rwp does not prove the model; check hematite's lines at 33.2° and 35.6° | 104 absent (m13); the notebook adds 110. Phase removed | Nov 7 |
| m14 | Nov 7 | R-3c is common near this Sr content; can't tell which; compare both with the same parameters refined | R-3c adopted Nov 10 on the postdoc's reading (m15). No same-parameters comparison recorded | Nov 10 |
| m16 | Nov 10 | R-3c setup: La/Sr on 6a, Fe/Ni on 6b, O on 18e (x only), occupancies fixed at nominal | Rwp 4.1%, χ² 1.9, one phase (m17). Fresh-project repeat within 0.001 Å | Nov 12 |
| m18 | Nov 12 | Cell and Fe–O of 1.99 Å are reasonable; lab Cu Kα is weak on O, and O x and vacancies need neutron data | Neutron beamtime proposal submitted Nov 20 | to-do |
| m20 | Nov 14 | Draft results paragraph, including "No secondary phase is detected" | Edited to "no secondary phase above about 2 wt% (lab XRD detection limit)" | Nov 14 |

**Notes**

- **Agreement.** Every number the two sources share matches: the four Rwp values, 9.1 wt%, a, c and Fe–O. Only the chat records the powder color, the "partly fitted" remark and the assistant's own R-3c suggestion; the notebook credits the postdoc alone, and the page gives both. Only the notebook has the scan settings, the texture result, the particle count, the second missing hematite line, χ², the uncertainties, the repeat, the edit to the paragraph and the proposal date.
- **The verdict (m10).** Its "flat difference curve" appears nowhere in what Priya wrote; m09 says the peaks were "partly fitted". The notebook says the two-phase fit "looked great on screen", so the yes matched a first impression rather than testing it.
- **Check the peak indexing before the talk.** m15 and the Nov 10 entry call the peaks at 19.4° and 31.9° (d = 4.57 and 2.80 Å) R-3c superlattice reflections, and m17 and the Nov 12 entry say R-3c indexed every peak. With the refined cell, R-3c has no reflection at either angle. (101) and (003), at 19.73° and 19.87°, are forbidden by the c-glide; the first allowed line is (012) at 22.86°; nothing falls between it and the (110)/(104) pair at 32.46°/32.63°; and the first superlattice line, (113), is at 38.35°. Either the angles were mistyped or those two peaks don't come from this phase. Look at the GSAS-II project before putting angles on a slide; the page and the flowchart leave them out.
- **What the R-3c call rests on:** the postdoc's reading, a one-phase fit with Rwp 4.1% and χ² 1.9, a plausible Fe–O distance, and the repeat, which tests the procedure rather than the model. The same-parameters comparison with Pnma that m14 suggested isn't recorded, nor is Rwp after the hematite came out. The neutron data will be the independent test.
- **Left out.** The student's e-mail address, which the export carries in its account block and in m15. The postdoc, named in m15, appears by role. The student appears as the notebook is signed, "Priya R."
