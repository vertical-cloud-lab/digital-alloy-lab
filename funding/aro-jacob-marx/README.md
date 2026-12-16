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
- **Oct 24 and Dec 5.** Sterling followed up. The Dec 5 note asked which he preferred: the STIR, an Early Career
  Program white paper on the same question, or neither for now.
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
- **Award types, as he gave them:** Single Investigator (SI), about $150k–$175k a year for three years; Short-Term
  Innovative Research (STIR), $60k for nine months of preliminary data; Early Career Program (ECP), $120k a year.

## The four-idea menu (December 2026)

Slides, details and routes: [`menu-2026-12/`](jacob-marx-aro/menu-2026-12/README.md). Each number below is from PR 457 and
matches its final data. Every idea uses the sieve cuts of one atomizer run as samples that froze at different rates.

| Idea | Question | Fit | Award | Evidence in `feedstock-mechanisms/` |
|---|---|---|---|---|
| 1 | When does the state a droplet froze into decide the path it takes on reheating, and can one kinetic model predict it across alloy families? | Core: his thrust 1, prior phase → transformed phase | ECP | [B](../../feedstock-mechanisms/README.md#b-phase-selection-predicted-for-each-powder-observed-only-at-the-surface-so-far): NAB's D10–D90 (35–72 µm) at 4×10⁴–1×10⁵ K/s, 40–100× the rate that keeps β′ (simulation); [S1](../../feedstock-mechanisms/README.md#s1-composition-within-specification-supplementary-simulation-only): Scheil α 0–0.3 within C63000 (simulation). No phase measured |
| 2 | What decides whether a powder's native oxide film dissolves, breaks up, reacts or persists during consolidation, across metals and routes? | Core: interactions during processing; his "reactive sintering" | SI (or ECP) | [C](../../feedstock-mechanisms/README.md#c-the-oxide-skin-where-the-oxygen-would-come-from-and-why-it-matters-for-lpbf): chamber O₂ rose 7–10× in two of four pours (measured); film oxygen goes as 1/d, in-flight pickup is flat (simulation). No powder oxygen measured |
| 3 | Can the field dependence of a nucleation rate count the atoms in a critical nucleus? | High risk: field interactions; his 9 T hot press | SI, with the press team | None yet; the menu's figure is a calculation |
| 4 | How much of a harmful impurity can fast freezing make harmless, and can CALPHAD plus nucleation kinetics predict the boundary across compositions? First case: iron in 6063 aluminum | High risk: his "material we can't currently print ... range of compositions" | STIR | [S1](../../feedstock-mechanisms/README.md#s1-composition-within-specification-supplementary-simulation-only): β-AlFeSi first in 3 of 24 AA 4047 compositions, at 0.72–0.79 wt % Fe (simulation); 6063 droplets of 20–250 µm at about 2×10³–2×10⁵ K/s ([droplet model](../../feedstock-mechanisms/data/droplet_model.csv), simulation) |

The samples exist: the first NAB run put 91 % of its charge below 250 µm, and 89 % of its particles have b/l ≥ 0.9
([figure D](../../feedstock-mechanisms/README.md#d-yield-and-shape-without-a-parameter-study-against-published-powder),
measured). [Figure E](../../feedstock-mechanisms/README.md#e-evidence-map) maps what is still missing.

## Next steps on the lab side

The measurements that would back each idea, in the order and with the time estimates of PR 457's
[next-experiment list](../../feedstock-mechanisms/README.md#next-experiments-fastest-first) ("fastest first"):

| Idea | Measurements |
|---|---|
| 1 | XRD of the three NAB sieve cuts, β′ against α + κ (2 days); ICP-OES of the lot (about 1 week); SEM and EDS by sieve class (1 day sieving, 3 days SEM); cross-sections and EBSD (3–5 days); DSC (1–2 days) |
| 2 | Chamber O₂ at 1 Hz through every pour (no added time); O, N and H by inert gas fusion on sieve cuts (2–3 weeks); XPS depth profiles (1–2 days) |
| 3 | Ask him where the 9 T press is and who runs it; atomize supersaturated Cu–Co and Cu–Fe; XRD of their sieve cuts |
| 4 | Weigh every run (no added time); ICP-OES of the Al lots (about 1 week); SEM and EDS by sieve class, then cross-sections, of the 4047 and 6063 cuts after the Al restart; the spec-window Scheil sweep at 500 compositions per alloy on ORC (about 1 hour) |

## Also in this folder

[`FEEDBACK.md`](FEEDBACK.md) (his feedback and why pitch A probably missed, which is inference) ·
[`jacob-marx-aro/`](jacob-marx-aro/): the white papers, the October concept deck, his 40-award
[portfolio](jacob-marx-aro/portfolio/README.md) and the feedstock-challenge search ·
[`DROP-README.md`](DROP-README.md) (what was left out) · [`STAGING-MANIFEST.md`](STAGING-MANIFEST.md) (sha256 and source
commit of every file).
