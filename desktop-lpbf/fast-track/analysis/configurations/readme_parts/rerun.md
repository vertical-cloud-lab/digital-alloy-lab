## Running it again

Python 3.12 with numpy, scipy, matplotlib, gmsh, cadquery and meshio; CalculiX (`ccx`) on the path; Docker with the
image `opencfd/openfoam-run:2406`. From `desktop-lpbf/fast-track/analysis/configurations/`:

```bash
python lasers.py                      # lasers.csv
python machines_ref.py                # machines/ and its three plots
python process_window.py && python process_plots.py
python powder_table.py && python powder_plots.py
python power_table.py && python power_plots.py

# thermal: finite-element cases by name or by group (stage1 is about an hour on one core)
python thermal_fe.py list
python thermal_fe.py run stage1 && python thermal_fe.py run stage2 && python thermal_fe.py run conv
python thermal_window.py && python thermal_table.py && python thermal_plots.py

# structure: CalculiX cases, minutes each at 12 mm; the conv* stages are the mesh checks
python struct_cfg.py baseline flat gusset loads tnut fullhead conv conv16x conv9x conv_fh conv16y conv16s
python struct_report.py all

# gas: one OpenFOAM case at a time (box, cube or t3; coarse, medium, fine or xfine), solved in Docker
python gas_table.py                                    # the cases already in the repo
python gas_cases.py case box fine                      # writes /tmp/cfg-gas/box-fine
./gas_run_case.sh /tmp/cfg-gas/box-fine mesh solve
python gas_post.py case /tmp/cfg-gas/box-fine          # needs pyvista on PYTHONPATH
python gas_spatter.py --help                           # spatter through a solved case
python gas_post.py study && python gas_plots.py        # mesh study, results.json, plots

python build_table.py                 # configurations.csv, configurations_long.csv, metrics.csv
python readme_build.py                # this file
```

The finite-element and CFD scripts keep their scratch files under `/tmp` (`/tmp/cfg-struct`, `/tmp/cfg-thermal`,
`/tmp/cfg-gas`) and copy each finished case's numbers into this folder, so a run that is cut short keeps what it
finished.
