# Jacob Marx (ARO): his feedback, the research menu and the feedstock pitches

Jacob Marx is the Army Research Office (ARO) program manager for **Synthesis and Processing of Materials** (topic
ARL-BAA-0013, in the Sciences of Extreme Materials Branch). The feedback summarized here is his. This folder holds what
the lab sent him and the menu it plans to send next, tied to the evidence in
[`feedstock-mechanisms/`](../../feedstock-mechanisms/README.md) (issue 456, PR 457).

## Timeline

- **Oct 6, 2026, at BYU.** His talk on the program, the Q&A, a one-on-one with Sterling and a 1:20 PM follow-up, where
  he said what his program funds ([`FEEDBACK.md`](FEEDBACK.md)).
- **Oct 13.** Sterling sent him pitch A, a two-page STIR white paper, "A Designed Particle Inventory in Every Powder
  Particle" ([`stir-white-papers/`](jacob-marx-aro/stir-white-papers/README.md)).
- **Dec 15.** He replied:

  > I've had a chance to review the STIR topic and do not believe it would be a good fit at this time.
  > I still think there are potential overlaps with the program and look forward to keeping the
  > conversation going if you had any additional ideas you'd like to discuss.

## What he said his program funds

From his Oct 6 talk and conversations, as Sterling's notes give them in [`FEEDBACK.md`](FEEDBACK.md):

- **Mechanisms, not processes.** AM should be "the tool in the pathway, but not the end-all, be-all", and metal AM itself
  is nearly out of his program ("a lot of it has matured so much"). His example of "what's currently being funded" is
  Allison Beese's CALPHAD, Scheil and cracking framework for printing dissimilar metals.
- **Maps across compositions.** "Problem statements that are more than just individual", "so much broader than just a
  single material system". On the feedstock side: "maybe there's a material we can't currently print, how do we make it
  printable? ... for a range of compositions", or "a reactive sintering type process" for metals.
- **Risk belongs in the science.** "What's an overarching, long-standing challenge ... that we could overcome? Because I
  think that's where you can introduce some risk."
- **A menu before a white paper:** three or four ideas on a few slides, two that fit the program and one or two high
  risk. He also asked for ideas for a 9 T hot press.

## The four-idea menu (December 2026)

Slides, details and routes: [`menu-2026-12/`](jacob-marx-aro/menu-2026-12/README.md). Each number below is from PR 457 and
matches its final data. Every idea uses the sieve cuts of one atomizer run as samples that froze at different rates.

| Idea | Question | Fit | Award | Evidence in `feedstock-mechanisms/` |
|---|---|---|---|---|
| 1 | Does the state a droplet froze into pick the path it takes on reheating, in more than one alloy family? | Core: phase transformations | ECP | [B](../../feedstock-mechanisms/README.md#b-phase-selection-predicted-for-each-powder-observed-only-at-the-surface-so-far): NAB's D10–D90 (35–72 µm) at 4×10⁴–1×10⁵ K/s, 40–100× the rate that keeps β′ (simulation); [S1](../../feedstock-mechanisms/README.md#s1-composition-within-specification-supplementary-simulation-only): Scheil α 0–0.3 within C63000 (simulation). No phase measured |
| 2 | What decides whether a powder's oxide skin dissolves, breaks up, reacts or persists in consolidation, across metals and routes? | Core: his "reactive sintering" | SI | [C](../../feedstock-mechanisms/README.md#c-the-oxide-skin-where-the-oxygen-would-come-from-and-why-it-matters-for-lpbf): chamber O₂ rose 7–10× in two of four pours (measured); film oxygen goes as 1/d, in-flight pickup is flat (simulation). No powder oxygen measured |
| 3 | Can a magnetic field's effect on a nucleation rate count the atoms in a critical nucleus? | High risk: his 9 T hot press | SI, with the press team | None yet; the menu's figure is a calculation |
| 4 | How much iron can fast freezing make harmless in scrap-grade aluminum, and can CALPHAD predict the boundary? | High risk: "a material we can't currently print" | STIR | [S1](../../feedstock-mechanisms/README.md#s1-composition-within-specification-supplementary-simulation-only): β-AlFeSi first in 3 of 24 AA 4047 compositions, at 0.72–0.79 wt % Fe (simulation); 6063 cuts at about 2×10³–2×10⁵ K/s ([droplet model](../../feedstock-mechanisms/data/droplet_model.csv)) |

The samples exist: the first NAB run put 91 % of its charge below 250 µm, and 89 % of its particles have b/l ≥ 0.9
([figure D](../../feedstock-mechanisms/README.md#d-yield-and-shape-without-a-parameter-study-against-published-powder),
measured). [Figure E](../../feedstock-mechanisms/README.md#e-evidence-map) maps what is still missing.

## Next steps on the lab side

The measurements that would back each idea, cheapest first, from PR 457's
[next-experiment list](../../feedstock-mechanisms/README.md#next-experiments-fastest-first):

| Idea | Measurements |
|---|---|
| 1 | XRD of the three NAB sieve cuts, β′ against α + κ (2 days); ICP-OES of the lot (about 1 week); cross-sections and EBSD (3–5 days); DSC (1–2 days) |
| 2 | Chamber O₂ at 1 Hz through every pour (no added time); O, N and H by inert gas fusion on sieve cuts (2–3 weeks); XPS depth profiles (1–2 days) |
| 3 | Ask him where the 9 T press is and who runs it; atomize supersaturated Cu–Co and Cu–Fe; XRD of their sieve cuts |
| 4 | Weigh every run (no added time); ICP-OES of the Al lots (about 1 week); the spec-window sweep at 500 compositions on ORC (about 1 hour); SEM, EDS and XRD of 4047 and 6063 cuts after the Al restart |

## Also in this folder

[`FEEDBACK.md`](FEEDBACK.md) (his feedback and why pitch A probably missed, which is inference) ·
[`jacob-marx-aro/`](jacob-marx-aro/): the white papers, the October concept deck, his 40-award
[portfolio](jacob-marx-aro/portfolio/README.md) and the feedstock-challenge search ·
[`DROP-README.md`](DROP-README.md) (what was left out) · [`STAGING-MANIFEST.md`](STAGING-MANIFEST.md) (sha256 and source
commit of every file).
