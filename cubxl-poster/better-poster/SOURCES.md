# Where every word, number and picture on the poster comes from

The poster carries no references, so they are all here. Links are pinned to commits where they can be.

## Billboard and funnel (left column)

| On the poster | Source |
|---|---|
| "Automated corrosion screening could help get 3D-printed copper alloys onto Navy ships sooner" | Sterling's suggestion on [#306](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306): "automated corrosion screening helps get novel metal alloys 3D printed onto Navy ships". Made conditional ("could help") because no alloy has been screened on the CubXL yet. Other options: [`billboard-options.png`](billboard-options.png) |
| "Screen many alloys fast, soak only the best" and the funnel | The plan of the ONR YIP proposal in one picture (`onr-yip-technical-proposal-cu-ded.tex` on `claude/onr-yip-fy27` @ `d1ca727`): every candidate gets the electrochemical screen, the best few get the 30-day immersion, and "Tests in flowing seawater, which take months, are left to Navy laboratories, such as the marine corrosion laboratories at NSWC Carderock, for the final candidates". The counts of squares (24, 4, 1) are a picture, not the plan's numbers. It replaces the 30-squares pictograph, which Sterling called weak on [PR 365](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/365) (11 Dec) |
| "1 hour a spot, about 8 spots a night" | The copper protocol: OCP 20 min, EIS at OCP 10 min, LPR ±10 mV, rest 5 min, +50 mV hold 10 min, OCP 5 min, so about an hour of measurement; about 67 min of deck time per spot; one night holds 8 wells, 2 of them blanks ([`alloy-corrosion/copper/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/77e5022/alloy-corrosion/copper/README.md) §4 and [`keyframes/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/77e5022/alloy-corrosion/copper/keyframes/README.md), DAL PR 264). Plan estimates ("about"); nothing has been timed on the CubXL |
| "30 days in seawater for the best few" | The copper plan's long test is a 30-day immersion with mass loss (ONR YIP proposal, Task 2; `near-term-submissions/onr-yip/cubxl-electrochemistry.md`, same branch). Edison's literature check: immersion with mass loss (ASTM G31/G1) "commonly warrants 30–90+ days" ([`edison/literature-1-corrosion-tests/answer.md`](edison/literature-1-corrosion-tests/answer.md), item 2; Sarfraz et al. 2024, [doi:10.3390/ma17163940](https://doi.org/10.3390/ma17163940), ran Cu–Ni to 150 days). 30 days is the short end |
| "Months of Navy tests for the best, then the ship" | The flowing-seawater sentence of the YIP proposal, above. The proposal leaves Navy qualification "beyond this project", so the ship is drawn at the end of a dashed line |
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
| Predict: minutes; make powder: a day; print it: days; soak: 30 days | ONR YIP abstract: "A thermodynamic calculation takes minutes, a powder lot a day, a DED session days, and a seawater immersion test weeks"; 30 days as above |
| Picture 1, predict | The lab's own pycalphad calculation of the phase fractions of nickel-aluminum bronze (C95800) against temperature, from the YIP proposal's `pycalphad-cu/nab_phase_fractions.csv` (same branch), drawn as colored bands by `make_images.py` (`predict_tile`). Decorative at this size: no axes |
| Picture 2, make powder | The lab's atomizer's crucible melting a charge, `figures/al-melting-rods.png` from the YIP branch, cropped |
| Picture 3, print it | Firstcomer, "Лазерная наплавка запорной арматуры" (laser cladding of valve parts, a blown-powder DED head), [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:%D0%9B%D0%B0%D0%B7%D0%B5%D1%80%D0%BD%D0%B0%D1%8F_%D0%BD%D0%B0%D0%BF%D0%BB%D0%B0%D0%B2%D0%BA%D0%B0_%D0%B7%D0%B0%D0%BF%D0%BE%D1%80%D0%BD%D0%BE%D0%B9_%D0%B0%D1%80%D0%BC%D0%B0%D1%82%D1%83%D1%80%D1%8B.jpg), CC BY-SA 4.0; cropped above the photographer's watermark. Not the lab's machine: the lab prints on a partner's DED system |
| Picture 4, soak | Sarfraz, Abbas and Ahmad, *Materials* 17, 3940 (2024), Fig. 2(c), a Cu–Ni 90/10 coupon in natural seawater, [doi:10.3390/ma17163940](https://doi.org/10.3390/ma17163940), CC BY 4.0; cropped to the coupon |
| The bar, "One experiment, to scale in time (1–3 in gray)" | Linear in time: 0.36 in a day, so 30 days = 10.8 in; "days" is drawn as 3 days; minutes are drawn at the 0.12 in minimum so they show |
| "The fast electrochemical test, by hand: 1 hour" | The protocol's hour, as above. Edison: OCP, LPR, polarization and EIS take "minutes to hours after stabilization" and need careful surface preparation and manual handling (item 2) |

## Bottom left: the CubXL runs it

| On the poster | Source |
|---|---|
| Four frames: fill with seawater, cap it and measure 1 h, save the liquid, photograph the spot | Crops (`make_images.py`) of the text-free keyframes of the copper-spot animation, panels (ii), (iii), (vi), (vii): [`alloy-corrosion/copper/keyframes/frames/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/77e5022/alloy-corrosion/copper/keyframes/frames), rendered at the CubXL's real coordinates from `render_cubxl_cu.py`. The whole animation is on YouTube: [youtu.be/CTQMzOfOmBI](https://youtu.be/CTQMzOfOmBI). Labeled on the poster as frames from the 3D animation of the plan |
| "We're setting up the CubXL" | Build log, 2026-12-10: parts printed, 13 of 22 ordered lines arrived, nothing assembled or tested yet ([`build-log.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/77e5022/alloy-corrosion/build-log.md)) |

## Bottom right: what the test reads

| On the poster | Source |
|---|---|
| "The test nudges the voltage of a spot; the current shows how fast it corrodes: less current means a better alloy" | Linear polarization resistance (ASTM G59): the potential is swept ±10 mV around the open-circuit potential, the slope of current against potential is 1/R<sub>p</sub>, and the corrosion current is B/R<sub>p</sub> (Stern–Geary). It is step 3 of the copper protocol (copper README §4, as above) |
| The plot ("Simulated") | Made up, to explain the test, by `make_images.py` (`lpr_sim_plot`): two alloys on one 4 mm spot, corrosion current densities 15 and 1.5 µA/cm², B = 26 mV, so R<sub>p</sub> = 14 and 138 kΩ, nine points from −10 to +10 mV like the real check C1 sweep, with a little noise (seed 306). Rates from Faraday's law for copper, 0.0116 mm a year per µA/cm²: 0.17 and 0.017 mm a year, written "≈ 0.2" and "≈ 0.02". The two rates were picked to be ten times apart, not to match any real alloy |
| "Why: a metal that dissolves gives up electrons, so faster corrosion means more current" | Faraday's law: Cu → Cu²⁺ + 2e⁻, so the dissolution rate is the anodic current divided by 2F |
| "Robots already run these tests on thin films and steel; we found none on printed copper alloys" | Edison's precedent search, 18 Oct 2026 ([`c1-08-precedent-automated-cu-corrosion.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/77e5022/alloy-corrosion/copper-ded-edison/batch1/c1-08-precedent-automated-cu-corrosion.md)): "not a verified publication that combines robotic or gantry-based electrochemical corrosion screening of an additively manufactured or weld-repaired Cu–Ni, nickel-aluminum bronze (NAB), aluminum bronze, or brass specimen" with analysis of the electrolyte. The same gap is argued in the ONR YIP proposal (same branch). Sterling asked for it on PR 365 (11 Dec): electrochemical corrosion screening isn't new |
| "DeCost et al., *JOM* 2022; Persaud et al., *npj Mater. Degrad.* 2026" (gray) | DeCost et al., "Towards Automated Design of Corrosion Resistant Alloy Coatings with an Autonomous Scanning Droplet Cell", [doi:10.1007/s11837-022-05367-0](https://doi.org/10.1007/s11837-022-05367-0): copper electrodeposited on a gold thin film. Persaud et al., "Materials Acceleration Platform for Electrochemistry", [doi:10.1038/s41529-026-00822-8](https://doi.org/10.1038/s41529-026-00822-8): eight robotic flat cells, stainless steel. Both are items 2 and 3 of the precedent search |

## Footer

| On the poster | Source |
|---|---|
| QR code | `https://vertical-cloud-lab.github.io/digital-alloy-lab/#corrosion`, the section this PR adds to `docs/index.html`. It opens the top of the page until the PR is merged to `main`. `build.py` decodes it from the PDF |
| Headshots | Each author's GitHub profile photo (jarrettshupe, benwhitney5463; Sterling's is robot-arms' copy) |
| Logos | The lab's and BYU's, from robot-arms PR 102 |
| Layout of the footer | Sterling's note on robot-arms PR 102 (11 Dec): a bigger QR code, short gray credits such as "Credit: HIYER, BYU Mech Eng" to the left of larger logos |
| "Credit: HIYER, BYU Mech Eng" | HIYER's acknowledgment, shortened as on the robot-arms poster ([`HIYER-REQUIREMENTS.md`](https://github.com/vertical-cloud-lab/robot-arms/blob/f33242e/posters/2026-12-robot-arm/HIYER-REQUIREMENTS.md)) |
| "Potentiostat on loan: Dr. Jason Porter" | byu-vcl #231 and PR 291 |
| "CubXL: Alex Chan, Ursa Laboratories" | Sterling asked on PR 365 (11 Dec) to acknowledge Alex Chan of Ursa Laboratories, which makes the CubXL and its software, CubOS ([byu-vcl #133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133)) |
