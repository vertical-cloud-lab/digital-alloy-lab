# How a CubXL run goes, as a very generic picture

Asked for on [#306](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306) (2026-12-10):
"a VERY generic step process of how you communicate with the gantry and record and adjust steps",
the same size as the taller schematic in [`../schematic/`](../schematic/), to go under it in the
poster column.

![Ask, Plan, Run, Record, Check and adjust, then repeat](cubxl_workflow.png)

| File | What it is |
| --- | --- |
| [`cubxl_workflow.pdf`](cubxl_workflow.pdf) | Vector, 6.5 × 4.0 in (the schematic's size), Times New Roman embedded (TrueType) |
| [`cubxl_workflow.png`](cubxl_workflow.png) | 1950 × 1200 px, 300 dpi |
| [`draw_cubxl_workflow.py`](draw_cubxl_workflow.py) | Draws both: `python cubxl-poster/workflow/draw_cubxl_workflow.py` (matplotlib, numpy; Times New Roman must be installed). The words are in `STEPS` and `KEY` at the top and wrap to fit their boxes. |

The figure has no title, so the poster can give it its own heading ("How CubXL works").
The colors mark who does each step: amber for the researcher, green for the AI agent, and the
CubXL's own blue (its end plates in the schematic).

## What each box stands for

The figure leaves out names, file names and commands on purpose. This is what's behind each
box in byu-vcl, where the CubXL's runs are done. Links are pinned to byu-vcl `main` at
`9c49a13` unless noted.

| Box | What happens | Evidence |
| --- | --- | --- |
| **1 Ask** | A researcher comments `@claude` on a byu-vcl issue or PR, saying what to run. Ben's standing rule: "Don't run any protocols unless I ask you to." | [request, PR 269](https://github.com/vertical-cloud-lab/byu-vcl/pull/269#issuecomment-6671302852) · [the rule, PR 171](https://github.com/vertical-cloud-lab/byu-vcl/pull/171#issuecomment-5171515757) |
| **2 Plan** | The agent writes or edits three YAML files: the gantry file (motor-controller settings, travel, serial ports, each tool's offset), the deck file (vial and tip-rack coordinates) and the protocol (an ordered list of steps such as `home`, `decap`, `pick_up_tip`, `aspirate`, `cap`, `drop_tip`). It checks them offline with CubOS's `validate_setup`, a `run_protocol --mock` run and collision checks, posts the plan, and waits. The researcher replies "go ahead". | [gantry](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/configs/gantry/cub_xl_ben_3_instrument.yaml) · [deck](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/configs/deck/stir_module_trial.yaml) · [protocol](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/configs/protocol/vcl/stir_module_trial.yaml) · [offline checks](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/results/stir_module_trial_20261105/README.md#L16-L28) · ["go ahead"](https://github.com/vertical-cloud-lab/byu-vcl/pull/269#issuecomment-6671614782) |
| **3 Run** | The GitHub Actions runner joins the lab's tailnet (Tailscale), which lets it reach only SSH on the Raspberry Pi 5 on the CubXL's head. There, byu-vcl's `cubxl_run.py` checks again: step 0 must be `home`, the controller's settings must match the gantry file, nothing may be on the magnet, and the validate and mock runs must pass. Any failure stops the run before anything moves. Then CubOS sends G-code to the GRBL motor controller over USB, and commands to the tools' Arduino over a second serial link. A lock file keeps two sessions from driving the CubXL at once. | [how the runner reaches the Pi](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/CLAUDE.md#L343-L351) · [`cubxl_run.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/tools/cubxl_run.py#L1-L36) · [its gates](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/tools/cubxl_run.py#L347-L372) · [the lock](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/tools/cubxl_run.py#L62-L65) · [G-code log](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/results/stir_module_trial_20261105/run/gantry_mill_control.log) |
| **4 Record** | Each run gets one folder: logs, the G-code sent, step timings, IR cap-sensor reads, stir rpm, CubOS's CSVs and a `SUMMARY.md`, a deck-camera frame before the run, and head-camera frames taken between steps. The agent commits it to `cubos/results/<run>/` and reports in the thread. Videos are taken by people. | [camera capture](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/tools/run_with_camera_capture.py#L1-L23) · [a run folder](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/results/stir_module_trial_20261105/README.md) · [report on PR 269](https://github.com/vertical-cloud-lab/byu-vcl/pull/269#issuecomment-6671310430) |
| **5 Check and adjust** | The frames are judged by eye and a person confirms. Positions are set in person (CubOS's calibration for the tool offsets; jogging the gantry over each vial and tip for the deck file), and the agent turns those readings into the YAML, re-runs the checks and runs again. On 2026-11-17 the frame before the run showed vial 1 one slot off. Ben confirmed it, the agent moved it 25 mm in the deck file, checked again and ran. | [vial 1 moved](https://github.com/vertical-cloud-lab/byu-vcl/blob/70db555/cubos/results/stir_transfer_5x_20261117/README.md#L19-L30) (PR 348) · [calibration](https://github.com/vertical-cloud-lab/byu-vcl/issues/133#issuecomment-5209008324) · [positions re-jogged](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/results/pipette_test_20260926/README.md#L61-L84) |
| **Key: E-stop** | The hardware E-stop has stopped a protocol that had started with the wrong files. | [issue 169](https://github.com/vertical-cloud-lab/byu-vcl/issues/169#issuecomment-5960425984) |

**Not claimed:** no written rule was found that a person must be in the room during a run, or
that runs happen only in working hours, so the figure says only that the researcher "can hit the
E-stop".

## Caption (suggested)

> **Figure Y.** How a CubXL run goes. A researcher asks for an experiment in a GitHub issue. An
> AI agent (Claude) writes the protocol, tests it in a simulated run and waits for the
> researcher's go. Over the lab's private network it starts the run on the CubXL's Raspberry Pi,
> where CubOS drives the gantry and tools once its safety checks pass. Cameras, sensors and logs
> record the run, which is saved to GitHub. The agent and the researcher then check the record,
> correct positions or steps, and run again.
