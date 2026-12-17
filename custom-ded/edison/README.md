# Edison queries for the custom copper DED study (issue 469)

Five literature queries were written on 2026-12-16 and submitted at 21:12 UTC. Every submission
returned **HTTP 402 Payment Required** from `api.platform.edisonscientific.com`, so the lab's
Edison credits were used up and no task ran. The survey in this folder's parent was done with
manual web searches instead (see `../survey/`).

The queries are kept so a later run can submit them once credits are restored:

```bash
python custom-ded/edison/run_edison.py submit cu-ded-landscape LITERATURE_HIGH
python custom-ded/edison/run_edison.py submit cu-physics-wavelength LITERATURE_HIGH
python custom-ded/edison/run_edison.py submit cu-arc-waam LITERATURE_HIGH
python custom-ded/edison/run_edison.py submit cu-insitu-alloying LITERATURE
python custom-ded/edison/run_edison.py submit lowcost-ded-builds LITERATURE
python custom-ded/edison/run_edison.py wait cu-ded-landscape cu-physics-wavelength cu-arc-waam cu-insitu-alloying lowcost-ded-builds --max-minutes 45
```

`run_edison.py` is the desktop LPBF's script (`desktop-lpbf/edison/run_edison.py` on PR 294's
branch) with its folder path changed. It scrubs e-mail addresses and phone numbers with
`scripts/edison_redact.py` before anything is written.

| Folder | Topic |
|---|---|
| `cu-ded-landscape/` | Published copper DED results by route, machine and failure mode; commercial systems and prices |
| `cu-physics-wavelength/` | Absorptivity by wavelength and state, power thresholds, back reflection, oxygen |
| `cu-arc-waam/` | Arc wire DED of copper and copper alloys: windows, density, conductivity, low-cost rigs |
| `cu-insitu-alloying/` | Graded copper alloy libraries from blended powders; atomizer powder for DED |
| `lowcost-ded-builds/` | Lab-built and open-source DED machines: cost, parts, lessons |
