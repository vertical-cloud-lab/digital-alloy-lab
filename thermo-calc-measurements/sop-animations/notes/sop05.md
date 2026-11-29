# SOP 05 video: composition (ICP-OES) and O/N/H (inert gas fusion)

Script: [`sop05_composition.py`](../sop05_composition.py), one SOPScene per chapter (`sop05_c1` … `sop05_c6`),
joined into `out/mp4/sop05.mp4` (`python sop05_composition.py join`). The models it adds are in
[`models_chem.py`](../models_chem.py), with notes [icp_oes.md](icp_oes.md), [onh_analyzer.md](onh_analyzer.md),
[microwave_digester.md](microwave_digester.md) and [heat_sealer.md](heat_sealer.md). It reuses `riffle_splitter` (SOP 01's
`models_dsc.py`), byu-vcl's Labconco fume hood, the A&D HR-202i analytical balance (`labware.py`), and `people.Person`.

The SOP is [`sops/05-composition-interstitials.md`](../../sops/05-composition-interstitials.md). Every panel carries a
badge: **synthetic example**, **computed** or **illustrative**. None of it is a measurement.

## Every SOP line, and where the video shows it

Times are in the joined video (m:ss) and come from `out/sop05.json`.

| SOP line | Shown at (m:ss) |
|---|---|
| Why it comes first: every Thermo-Calc and pycalphad number needs the measured composition | 0:09 |
| EDS isn't accurate enough at 0.2-0.5 wt% (#255 transcript, 10:36-11:29) | 0:15 |
| It also checks the AM Module's evaporation mode (Mg, Zn, Li) | 0:22 |
| ... and the powder's oxide, which drives lack of fusion and balling | 0:28 |
| Draft; a send-out procedure (#256 plans "O/ICP batch 1") | 0:00 |
| Powder, every run, 20-63 µm: 2-5 g, riffle-split, ICP-OES (all elements + Fe, Si) | 0:46, 1:07, 1:20 |
| Powder sealed under Ar within 48 h: 1-2 g, O, N, H by inert gas fusion | 1:38, 1:44, 1:51 |
| Printed cube, one per alloy per build: ~1 g of dry-cut chips, ICP-OES (Mg, Zn) | 2:12, 2:17 |
| Feedstock (bar and master alloys): 2 g, ICP-OES, mass balance | 2:28 |
| A certified reference material: the lab's accuracy check | 2:40 |
| Tools and containers: plastic or stainless tools; new vials or Ar-flushed sealed bags | 2:56 |
| No paper envelopes | 3:02 |
| Labels: run ID, sieve cut, date atomized, date sealed, analytes | 3:08 |
| Log each sample in the run record (#159) with its chain of custody | 3:15 |
| A blind duplicate of every tenth sample | 3:25 |
| Ask the lab: method (ASTM E3061), detection limits, digestion (HF or fusion for Si), uncertainty | 3:32 |
| (At the lab, typical) digestion with HF or a fusion; ICP-OES | 3:55, 4:09, 4:39 |
| (At the lab, typical) O, N, H by inert gas fusion | 5:29, 6:26 |
| Recalculate equilibrium and Scheil at the measured composition; store both | 6:49, 6:57 |
| Evaporation loss ΔX/X against the AM Module at the same P, v, hatch | 7:04 |
| Oxygen against the surface-area estimate (D50, ~4 nm oxide, XPS); a large excess means melt oxides | 7:13, 7:21 |
| Open: an on-campus ICP-OES with HF/fusion digestion? Else a commercial lab | 7:27 |
| Open: spark-OES or XRF for routine checks, validated against ICP-OES on 3-4 alloys | 7:35 |

## Sources for what the video shows at the contract lab

The SOP is a send-out procedure, so the lab's steps (chapters 4 and 5) are shown as *typical*. The captions say the
lab's own method sets them. Where a number appears, it comes from these sources:

- **Edison, `edison/v3-hardness-eddy-icp-onh/answer.md`** (ICP-OES and inert gas fusion sections):
  - Yamani et al. 2021, [doi:10.1016/j.arabjc.2021.103174](https://doi.org/10.1016/j.arabjc.2021.103174): 150 mg of Al
    alloy, 3.0 mL HNO3 and 5.0 mL HCl, microwave digestion, made up to 100 mL. The video's "~0.15 g" and "HCl and
    HNO3".
  - Robinson 2025, [doi:10.1111/ggr.12555](https://doi.org/10.1111/ggr.12555): HF in closed PTFE/PFA vessels for
    Si-bearing residues, boric acid to complex the fluoride, and lithium-borate fusion as the alternative. The
    video's "with HF for Si, or a fusion" and "boric acid ties up the fluoride".
  - The instrument path, about 6,000–10,000 K, and the radial and axial views: Lotter 2014; Uemoto 2011,
    [doi:10.5772/13727](https://doi.org/10.5772/13727).
  - Liu et al. 2025, [doi:10.1088/1742-6596/2959/1/012001](https://doi.org/10.1088/1742-6596/2959/1/012001):
    80–100 mg of powder in a tin capsule; the ONH836 degasses the crucible at 5.5 kW for 20 s and analyses at 5.0 kW
    for 45 s; NDIR for CO/CO2. The video's outgassing and fusion captions.
  - Paplewski: seal powders airtight under argon, and open them only to weigh. The video's argon flush and heat
    seal.
  - Rezaei 2026, [doi:10.3390/app16136822](https://doi.org/10.3390/app16136822): virgin gas-atomized AlSi10Mg has
    about 500–600 ppm O. The synthetic powder in the oxygen panel (520 ppm) is in that range.
- **LECO**: the ONH836 measures H as H2O by NDIR and N by thermal conductivity (LECO's 736/836 model comparison);
  application notes 203-821-459 and 203-821-427. The video's detection caption follows LECO rather than Edison's
  general "N2 and H2 by TCD".
- **ASTM E3061-24**: *Standard Test Method for Analysis of Aluminum and Aluminum Alloys by Inductively Coupled Plasma
  Atomic Emission Spectrometry (Performance Based)*, the method the SOP names (from Edison q2).

## The computed panel

The oxygen panel draws `w_O = 6/(ρ_Al·D50) · t · ρ_ox · 3M_O/M_Al2O3`: spheres of diameter D50 carrying a uniform
Al2O3 skin of thickness t. It uses ρ_Al = 2.70 g/cm³, ρ_ox = 3.05 g/cm³ (amorphous alumina, an assumption) and
t = 4 nm (the SOP's "~4 nm native oxide, an assumption to check against XPS"). At D50 = 38 µm that gives **336 ppm**.
The synthetic run A1 at 520 ppm is about 1.5 × the skin estimate. The SOP reads an excess like that as oxide from the
melt. The Scheil panel uses the repo's own `analysis/dsc_solidification.scheil_fs`, with the liquidus moved by 1.2 K
for the "measured" curve. It is illustrative, not a Thermo-Calc or pycalphad result.

## Collision audit (`audit.py`, every 3rd rendered frame, deeper than 1.5 mm)

| Chapter | Length | Frame rate | Frames checked (every 3rd) | Frames in collision |
|---|---|---|---|---|
| sop05_c1 | 39.5 s | 30 fps | 395 | 0 |
| sop05_c2 | 136.5 s | 30 fps | 1365 | 1 |
| sop05_c3 | 59.5 s | 30 fps | 595 | 0 |
| sop05_c4 | 90.8 s | 15 fps | 454 | 12 |
| sop05_c5 | 79.8 s | 30 fps | 798 | 0 |
| sop05_c6 | 56.0 s | 30 fps | 560 | 0 |

What the rendered frames still contain (found after the 02:15 cut-off for re-renders, so not re-rendered):
- **c2, 1 frame:** the printed cube fading out while the feedstock bar fades in at the same spot in the vise. It is
  a deliberate cut, like the sealed and unsealed bag; the pair is now in c2's allow list.
- **c4, 11 frames (up to 5.5 mm):** the glove's fingers touch the inside of the SPS 4's clear side cover while the
  tube goes into rack 0.
- **c4, 1 frame (5.1 mm):** the SPS 4's arm passes its own badge on the beam as it starts to move (a model defect in
  `models_chem.icp_oes`: the badge sits in the arm's travel).
- **c5:** after the drop, the tweezers are left in the air near the loading head for the rest of the chapter. The
  script now lays them on the loading head beside the port (an extra second in that sub-step); the video predates
  that fix.
- **c1** was rendered before the shipper moved 120 mm forward (so the vial can be reached), so the box sits further
  back in c1 than in c2, c3 and c6.
- c4 was rendered at 15 fps to finish in time; `stage.join` repeats its frames in the 30 fps joined video.

Allowed contacts are listed in each chapter's `audit.Audit(..., allow=...)`. They are:
- a glove on what it holds or presses: the jar, spatula, boat, cap, vial, nozzle, bag, the sealer's arm, the drill's
  feed handle, the tongs, tweezers, tube and CRM;
- a tool on what it works: the spatula in the pan, the needle in the bag, the drill's bit in the cube or bar, the
  tweezers on the capsule;
- a sample in its seat: the bag between the sealer's jaws, a vial in the foam, the tube in the SPS 4's rack;
- the drill's quill sliding inside its head;
- the sealed and unsealed bag drawn crossfading in one place;
- the argon hose. It is re-drawn every frame to follow the nozzle, which the audit's cached geometry can't track.

## Left out, and why

- **The lab's own numbers.** The SOP says to ask the lab for its method, detection limits, digestion and uncertainty,
  so the video shows the question (chapter 3) and marks the lab-side steps as typical.
- **Prices and turnaround.** The SOP doesn't quote them, and the repo is public.
- **Names of lab staff.** People appear only by role (in the chain-of-custody panel too).
- **Microwave vessel loading.** The vessel doesn't visibly travel from the hood to the rotor, which is shown already
  loaded.
- **The bag in the shipper.** Only the vial is packed on screen; the caption covers every container.
