## Running it again

Python 3.12 with numpy, scipy, matplotlib, gmsh, cadquery and meshio; CalculiX (`ccx`) on the path; Docker with the
image `opencfd/openfoam-run:2406`. From `desktop-lpbf/fast-track/analysis/configurations/`:

```bash
python lasers.py                      # lasers.csv
python machines_ref.py                # machines/
python process_window.py && python process_plots.py
python powder_table.py && python powder_plots.py
python power_table.py && python power_plots.py
python thermal_fe.py run stage1       # finite-element cases, about an hour on one core; then stage2, conv, xcheck
python thermal_window.py && python thermal_table.py && python thermal_plots.py
python struct_cfg.py baseline flat gusset loads tnut conv   # CalculiX cases, minutes each at 12 mm
python struct_report.py
python gas_cases.py --help            # builds an OpenFOAM case; gas_run_case.sh runs it in Docker
python gas_table.py
python build_table.py                 # configurations.csv, configurations_long.csv, metrics.csv
python readme_build.py                # this file
```

The finite-element and CFD scripts keep their scratch files under `/tmp` (`/tmp/cfg-struct`, `/tmp/cfg-thermal`,
`/tmp/cfg-gas`) and copy each finished case's numbers into this folder, so a run that is cut short keeps what it
finished.
