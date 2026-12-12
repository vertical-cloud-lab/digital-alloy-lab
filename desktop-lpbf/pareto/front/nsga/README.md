# Sobol + NSGA-II over the whole space (a check on the enumeration)

`search_nsga.py`: pymoo 0.6.2 NSGA-II, population 256, 100 generations, 3 seeds, each started from a scrambled Sobol sample. Every variable moves, including the six toggles that `run_front.py` holds (site=buy, handling=glove_bag, cylinder=wall, pump=yes, controls=rtc4_refurb_pc, monitoring=deferred). Constraints: `space.feasible()` and the strict safety gate. Assembled designs only: the bought machines (`family`) are few enough for `run_front.py` to enumerate.

**Reading:** every NSGA-II front point is an enumerated front point with toggles moved off the held level. The shape of the front is the same, so holding the toggles in `run_front.py` loses nothing but the toggles' own savings, listed here.

- Designs evaluated: 23,323 (13,672 feasible, 11,604 pass the strict gate), 29 s.
- Its front (non-dominated among all safe designs it evaluated): 18 designs.
- Of the 27 points on the enumerated front, NSGA-II evaluated 17.
- NSGA-II front points that the enumerated front does not contain and does not dominate: 17.

| Design | Function | Weeks | Price | Toggles off the held level |
|---|---:|---:|---:|---|
| `L1-box-d40-thor-slot3_as_drawn-g3-byu_shop-ophir-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.541 | 5.72 | $59,785 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g3-byu_shop-ophir-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.747 | 5.72 | $59,875 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g4b-byu_shop-ophir-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.779 | 5.72 | $60,335 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slot3_as_drawn-g3-byu_shop-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.541 | 6.14 | $56,536 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g3-byu_shop-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.747 | 6.14 | $56,626 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g4b-byu_shop-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.779 | 6.14 | $57,086 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slot3_as_drawn-g3-outside-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.541 | 6.22 | $56,347 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.747 | 6.22 | $56,437 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.779 | 6.22 | $56,898 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slot3_as_drawn-g3-byu_shop-eksma-d508-circC-fepre-c1-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.541 | 6.88 | $54,628 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g3-byu_shop-eksma-d508-circC-fepre-c1-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.747 | 6.88 | $54,718 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g4b-byu_shop-eksma-d508-circC-fepre-c1-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.779 | 6.88 | $55,178 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40_then_t3-xometry-zab-slit15-g4b-outside-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.812 | 7.29 | $67,526 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slot3_as_drawn-g3-outside-eksma-d508-circC-fepre-c1-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.541 | 7.38 | $54,439 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.747 | 7.38 | $54,529 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.779 | 7.38 | $54,990 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40_then_t3-xometry-zab-slit15-g4b-outside-eksma-d100-circC-fepre-c1-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.812 | 8.38 | $65,608 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
