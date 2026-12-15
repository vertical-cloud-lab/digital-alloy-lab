# Edison literature runs for the 200 W + induction study

Eight Edison Scientific `LITERATURE_HIGH` runs behind [`../README.md`](../README.md) (issue 450). Each folder holds
the query (`query.txt`), the task id and submission time (`_task_id.json`), the formatted answer (`answer.md`), its
tables (`artifact-NN.md`), the reference list (`references.txt`) and the full trajectory (`task_verbose.json`).

| Folder | Submitted (UTC, 2026-12-15) | Topic | Used in |
|---|---|---|---|
| [`lsr-surrogate`](lsr-surrogate/answer.md) | 04:13 | Laser surface remelting of cast Al as an LPBF screen, and how well it predicted LPBF | §5.1 |
| [`preheat-induction`](preheat-induction/answer.md) | 04:13 | What preheat does for Al LPBF; induction-heated systems; Al LPBF at 200 W or less | §5.2, §5.4 |
| [`preplaced-thin-layers`](preplaced-thin-layers/answer.md) | 04:13 | Pre-placed powder layers; single- and few-layer pads | §3.1, §5.3 |
| [`small-melt-casting`](small-melt-casting/answer.md) | 04:40 | Melting and casting 10–30 g Al buttons in this furnace | §4, §5.1 |
| [`absorptivity-calorimetry`](absorptivity-calorimetry/answer.md) | 04:40 | Al absorptivity at 1070 nm by calorimetry; cooling rates and cell spacing; a calorimetry protocol | §3, §6 |
| [`crack-indices`](crack-indices/answer.md) | 05:17 | Published Kou-index values for reference Al alloys; how they ranked LPBF cracking; single-track and pad crack metrics | §5.1, §6 |
| [`mg-zn-recovery`](mg-zn-recovery/answer.md) | 05:18 | Mg, Zn and Li losses in small melts under argon and vacuum; overcharges; composition checks | §4 |
| [`low-power-thin-layers`](low-power-thin-layers/answer.md) | 08:02 | Al LPBF at 200 W or less with 15–25 µm layers; minimum power against layer thickness; how evenly recoaters lay thin Al layers; the same alloy at 200 W and 400 W | §3.2 |

**How the answers were used.** Numbers in the main README that come from these runs say so and link the answer.
DOIs the README cites were resolved at doi.org and their Crossref titles checked. The papers themselves weren't
re-read, so their numbers are as Edison extracted them.

**Corrections.**
- The three 04:13 queries said the lab "has" a 200 W laser and a gas atomizer making 0.5–2 kg batches. It owns no
  laser yet, and its atomizer is the AMAZEMET rePOWDER ultrasonic unit. Neither error changes what the answers
  found in the literature.
- `small-melt-casting` gave 5–20 % Mg and 10–50 % Zn losses under argon without a source. `mg-zn-recovery` looked
  for measurements at this scale, found none, and extrapolated much smaller losses (Zn under 1 %, Mg 1–5 %). The
  main README uses the second.
- `lsr-surrogate` and `crack-indices` described Hyer et al. 2021 differently. The paper's abstract and the text
  Edison extracted settle it: six binaries (0.5, 1, 2, 4, 12.6 and 16 % Si) were printed; 1 % and 2 % Si cracked,
  0.5 % showed hairline cracks, and 4 % and up didn't.
- `crack-indices` leans on a 2026 validation study that Edison read but for which no public copy was found. The main
  README labels its numbers that way.
- `lsr-surrogate` called Bogdanova et al. 2024's substrate comparison powder-layer tracks and said the spot wasn't
  reported. In the paper the tracks were on bare, ground plates, with an 80 µm spot. The main README had repeated
  "powder-layer" and now follows the paper.
- `absorptivity-calorimetry` put Boley et al. 2016's powder values (0.53 for Al, 0.58 for 6061) at 1070 nm and
  called them integrating-sphere reflectometry. The paper measured them by calorimetry, heating a 1 cm cup of powder
  slowly with 970 nm diode lasers ([OSTI 1342030](https://www.osti.gov/biblio/1342030), the accepted manuscript). The
  main README now says so.
- `low-power-thin-layers` closes by listing 6061 among the alloys that need more than 200 W, and says it needs both a
  500 °C plate and grain refiners and that 7075 typically needs more than 300 W. The sources in `preheat-induction`
  show that either remedy worked for 6061 (Uddin et al. 2018's unmodified 6061 on a 500 °C plate; Rosito et al. 2023's
  refined 6061 at 80–95 W), and the 300 W figure has no source. The main README uses none of these.

**Checked against the papers.** Ten sources behind numbers the main README uses were read in their open-access
versions: Kou 2021 (Figure 7), Del Guercio et al. 2024 (text and Table 1), Bogdanova et al. 2024, Pourkhorshid et al.
2025, Hu et al. 2022, Velikajne et al. 2026, Casati et al. 2018, Wimmer et al. 2023, Boley et al. 2016 and Martucci et
al. 2022 (its PMC copy). Apart from the Bogdanova and Boley entries above, what Edison extracted from them held. Open
copies of some other sources (the Sonawane thesis on HAL, Riener et al. 2022 on mediaTUM) sit behind Anubis, a bot
wall those sites set up against AI crawlers, and others behind Cloudflare checks. They weren't read.

**Redaction.** The trajectories quote paper text, including corresponding authors' e-mail addresses. Those were
replaced with `[email removed]` before commit (inside JSON strings, so the files still parse).

**Rerun.** From the repo root, with `EDISON_PLATFORM_API_KEY` set:

```bash
python desktop-lpbf/200w-induction/edison/run_edison.py submit <folder> LITERATURE_HIGH
python desktop-lpbf/200w-induction/edison/run_edison.py wait <folder> [<folder> ...]   # one foreground call
python desktop-lpbf/200w-induction/edison/run_edison.py fetch <folder>
```
