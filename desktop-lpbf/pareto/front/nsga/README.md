# Sobol + NSGA-II over the whole space (a check on the enumeration)

`search_nsga.py`: pymoo 0.6.2 NSGA-II, population 256, 100 generations, 3 seeds, each started from a scrambled Sobol sample. Every variable moves, including the six toggles that `run_front.py` holds (site=buy, handling=glove_bag, cylinder=wall, pump=yes, controls=rtc4_refurb_pc, monitoring=deferred). Constraints: `space.feasible()` and the strict safety gate. Assembled designs only: the bought machines (`family`) are few enough for `run_front.py` to enumerate.

**Reading:** every NSGA-II front point is an enumerated front point with toggles moved off the held level. The shape of the front is the same, so holding the toggles in `run_front.py` loses nothing but the toggles' own savings, listed here.

- Designs evaluated: 29,656 (11,117 feasible, 9,487 pass the strict gate), 23 s.
- Its front (non-dominated among all safe designs it evaluated): 42 designs.
- Of the 42 points on the enumerated front, NSGA-II evaluated 35.
- NSGA-II front points that the enumerated front does not contain and does not dominate: 42.

| Design | Function | Weeks | Price | Toggles off the held level |
|---|---:|---:|---:|---|
| `L1-box-d40-thor-slot3_as_drawn-g3-byu_shop-ophir-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.541 | 5.72 | $63,228 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g3-byu_shop-ophir-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.747 | 5.72 | $63,318 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g4b-byu_shop-ophir-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.779 | 5.72 | $63,778 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-welded-byu_shop-ophir-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.788 | 5.72 | $65,213 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slot3_as_drawn-g3-byu_shop-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.541 | 6.14 | $59,979 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g3-byu_shop-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.747 | 6.14 | $60,069 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g4b-byu_shop-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.779 | 6.14 | $60,530 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-welded-byu_shop-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.788 | 6.14 | $61,964 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-byu_shop-ophir-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.904 | 6.18 | $72,220 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-byu_shop-ophir-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.944 | 6.18 | $72,680 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-welded-byu_shop-ophir-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.955 | 6.18 | $74,115 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slot3_as_drawn-g3-outside-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.541 | 6.22 | $59,791 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.747 | 6.22 | $59,881 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.779 | 6.22 | $60,341 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.788 | 6.22 | $61,776 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1c-box-t3-mix_fast-gasbo-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.963 | 6.44 | $87,004 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.912 | 6.56 | $71,964 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.952 | 6.56 | $72,424 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-t3-mix_fast-gasbo-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.963 | 6.56 | $73,858 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-byu_shop-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.904 | 6.60 | $68,971 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-byu_shop-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.944 | 6.60 | $69,431 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-welded-byu_shop-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.955 | 6.60 | $70,866 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.904 | 6.68 | $68,783 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.944 | 6.68 | $69,243 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.955 | 6.68 | $70,678 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slot3_as_drawn-g3-byu_shop-eksma-d508-circC-fepre-c1-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.541 | 6.88 | $58,071 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g3-byu_shop-eksma-d508-circC-fepre-c1-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.747 | 6.88 | $58,161 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-g4b-byu_shop-eksma-d508-circC-fepre-c1-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.779 | 6.88 | $58,622 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-d40-thor-slit15-welded-byu_shop-eksma-d508-circC-fepre-c1-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.788 | 6.88 | $60,056 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
| `L1-box-t3-xometry-gasbo-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2-handling=cb154_glovebox-controls=rtc4_lab_pc` | 0.963 | 7.06 | $72,304 | {"handling": "cb154_glovebox", "controls": "rtc4_lab_pc"} |
