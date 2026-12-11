# Where every word, number and picture on the poster comes from

The poster carries no references, so they are all here. Links are pinned to commits where they can be.

## Billboard and pictograph (left column)

| On the poster | Source |
|---|---|
| "Automated corrosion screening could help get 3D-printed copper alloys onto Navy ships sooner" | Sterling's suggestion on [#306](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306): "automated corrosion screening helps get novel metal alloys 3D printed onto Navy ships". Made conditional ("could help") because no alloy has been screened on the CubXL yet. Other options: [`billboard-options.png`](billboard-options.png) |
| "The standard seawater soak: 30 days" | The copper plan's long test is a 30-day immersion with mass loss (ONR YIP proposal, Task 2; `near-term-submissions/onr-yip/cubxl-electrochemistry.md` on `claude/onr-yip-fy27` @ `d1ca727`). Edison's literature check: immersion with mass loss (ASTM G31/G1) "commonly warrants 30–90+ days" ([`edison/literature-1-corrosion-tests/answer.md`](edison/literature-1-corrosion-tests/answer.md), item 2; Sarfraz et al. 2024, [doi:10.3390/ma17163940](https://doi.org/10.3390/ma17163940), ran Cu–Ni to 150 days). 30 days is the short end |
| "The CubXL's one-hour test, about 8 spots a night" / "Goal: 1 night" | The copper protocol: OCP 20 min, EIS at OCP 10 min, LPR ±10 mV, rest 5 min, +50 mV hold 10 min, OCP 5 min, so about an hour of measurement; about 67 min of deck time per spot; one night holds 8 wells, 2 of them blanks ([`alloy-corrosion/copper/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/77e5022/alloy-corrosion/copper/README.md) §4 and [`keyframes/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/77e5022/alloy-corrosion/copper/keyframes/README.md), DAL PR 264). These are plan estimates, hence "Goal"; nothing has been timed on the CubXL |
| "Next: does the hour predict the month?" | Hypothesis H5 of the ONR YIP proposal: whether a one-hour electrochemical screen predicts 30-day immersion results (`abstract-cu-ded.txt`, same branch) |

## Top left: why copper, why print it

| On the poster | Source |
|---|---|
| Navy seawater systems use copper-nickel; propellers are nickel-aluminum bronze, cast | ONR YIP abstract: "Navy seawater systems depend on 70-30 copper-nickel and nickel-aluminum bronze (NAB), alloys developed for casting and wrought processing"; "Copper alloys carry seawater through Navy ships and form their propellers". Edison: Cu–Ni 90/10 and 70/30 for seawater piping and heat-exchanger tubing, NAB for propellers, valves and pumps (literature answer, item 1) |
| "3D printing could replace their castings" | ONR YIP abstract: DED "can build large parts and repair damaged ones without a foundry", letting shipyards "make and repair parts that now wait on castings". Edison found an additively manufactured propeller installed on an active naval minehunter, and a wire-arc NAB blade reported at six weeks from design to installation against several months conventionally (Tang et al. 2026, [doi:10.3390/met16060596](https://doi.org/10.3390/met16060596)); not on the poster, but a good talking point |
| "but printed alloys need new corrosion tests" | ONR YIP abstract: DED's "fast, repeated heating and cooling give microstructures these alloys were not designed for. Printed NAB can retain a phase that corrodes selectively in seawater unless heat treated". Edison: blown-powder DED NAB keeps retained β′ martensite, and cast-versus-DED seawater comparisons are still missing (item 4; [doi:10.1016/j.addma.2020.101825](https://doi.org/10.1016/j.addma.2020.101825), [doi:10.3390/jmmp8020054](https://doi.org/10.3390/jmmp8020054)) |
| The drawing (ship, pipes, propeller, a laser melting powder onto a blade) | Drawn for this poster in SVG (in `poster.html`): a schematic, not a particular ship |

## Top right: the slow step

| On the poster | Source |
|---|---|
| Predict what forms in the alloy: minutes; make a batch of powder: a day; print it: days; soak it in seawater: 30 days | ONR YIP abstract: "A thermodynamic calculation takes minutes, a powder lot a day, a DED session days, and a seawater immersion test weeks"; 30 days as above. Bars are linear in time: 30 days = 12.2 in; "days" is drawn as 3 days; minutes and an hour are drawn at the 0.12 in minimum so they show |
| "The fast electrochemical test, by hand: about 1 hour a spot" | As above (the protocol's hour). Edison: OCP, LPR, polarization and EIS take "minutes to hours after stabilization" and need careful surface preparation and manual handling (item 2) |

## Bottom left: the CubXL runs it

| On the poster | Source |
|---|---|
| Four frames: fill with seawater, cap it and measure 1 h, save the liquid, photograph the spot | Crops (`make_images.py`) of the text-free keyframes of the copper-spot animation, panels (ii), (iii), (vi), (vii): [`alloy-corrosion/copper/keyframes/frames/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/77e5022/alloy-corrosion/copper/keyframes/frames), rendered at the CubXL's real coordinates from `render_cubxl_cu.py`. The whole animation is on YouTube: [youtu.be/CTQMzOfOmBI](https://youtu.be/CTQMzOfOmBI). Labeled on the poster as frames from the 3D animation of the plan |
| "We're setting up the CubXL" | Build log, 2026-12-10: parts printed, 13 of 22 ordered lines arrived, nothing assembled or tested yet ([`build-log.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/77e5022/alloy-corrosion/build-log.md)) |

## Bottom right: what Jarrett did

| On the poster | Source |
|---|---|
| "Found a potentiostat to borrow" | Jarrett opened and led the potentiostat search ([byu-vcl #231](https://github.com/vertical-cloud-lab/byu-vcl/issues/231)), wrote down the requirements, narrowed it to two options and arranged to borrow Dr. Porter's NuVant EZstat-Pro, posting his answers to the prep questions ([comment](https://github.com/vertical-cloud-lab/byu-vcl/issues/231#issuecomment-6273249484)). DAL's citation credits him for it ([PR 316](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/316#issuecomment-7388348493)) |
| "it reads a 10 kΩ test resistor as 10.0 kΩ" and the plot | Check C1, 26 Oct 2026: LPR ±10 mV on a 10 kΩ resistor through the EZstat-Pro, nine points, fitted 10.000 kΩ ([byu-vcl PR 291](https://github.com/vertical-cloud-lab/byu-vcl/pull/291), [run data](https://github.com/vertical-cloud-lab/byu-vcl/tree/2e28398/potentiostat/ezstat-pro/results/20261026_c1-10k), copied to [`data/20261026-C1-lpr.csv`](data/20261026-C1-lpr.csv)). Ben wired it; the run was remote. The plot is `figures/lpr-10k.png` from `make_images.py` |
| "Poured the silicone seals of the robot’s magnetic vial caps" and the picture | Test pour and final pour of Sylgard 184 in the caps, 11–19 Aug 2026 ([byu-vcl PR 174](https://github.com/vertical-cloud-lab/byu-vcl/pull/174#issuecomment-5337711489)); the picture is the thumbnail of the lab's video "Final Cap Pouring" ([youtube.com/watch?v=OxRVhRIHlFQ](https://www.youtube.com/watch?v=OxRVhRIHlFQ)) |
| "Tested the E-stop: it stopped the robot in 4 of 4 runs" and the picture | E-stop tests during protocol runs, jogs and homing, 25–26 Aug 2026 ([byu-vcl #182](https://github.com/vertical-cloud-lab/byu-vcl/issues/182#issuecomment-5432413901); 4 of 4 stops in the [run log](https://github.com/vertical-cloud-lab/byu-vcl/issues/182#issuecomment-5432049994)). The picture is Jarrett's 11 Sep photo of the CubXL with the E-stop box in front ([byu-vcl #200](https://github.com/vertical-cloud-lab/byu-vcl/issues/200#issuecomment-5638412375)) |
| "next, a first spot on a known alloy" | [#277](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7226073050): "Validate corrosion on a reference", Ben and Jarrett, due 15 Jan 2027; the first copper data planned is check C4, C63000 bronze in 3.5% NaCl in the bench cell |

## Footer

| On the poster | Source |
|---|---|
| QR code | `https://vertical-cloud-lab.github.io/digital-alloy-lab/#corrosion`, the section this PR adds to `docs/index.html`. It opens the top of the page until the PR is merged to `main`. `build.py` decodes it from the PDF |
| Headshots | Each author's GitHub profile photo (jarrettshupe, benwhitney5463; Sterling's is robot-arms' copy) |
| Logos | The lab's and BYU's, from robot-arms PR 102 |
| HIYER sentence | The wording the robot-arms poster uses for the HIYER acknowledgment ([`HIYER-REQUIREMENTS.md`](https://github.com/vertical-cloud-lab/robot-arms/blob/f33242e/posters/2026-12-robot-arm/HIYER-REQUIREMENTS.md)) |
| "The potentiostat is on loan from Dr. Jason Porter. The CubXL and its software come from Ursa Laboratories." | byu-vcl PR 291 and #133 |
