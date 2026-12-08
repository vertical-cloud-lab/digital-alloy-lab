# Full-field texture → modulus: DAMASK attempt and an FFT check

## DAMASK 3.1.0 (crystal mechanics, spectral solver): installs, but the solver would not run

* Installed from conda-forge with micromamba:
  `micromamba create -p /tmp/damask-env -c conda-forge damask-grid damask python=3.12`.
  `DAMASK_grid`, `DAMASK_mesh` and the `damask` Python library (3.1.0) all install and import.
* Every run stops at `result init`, before the first increment, with an HDF5 error on
  `H5Aexists_by_name` ("no attribute name", `HDF5_utilities.f90:422`; excerpt in
  `damask_error_excerpt.txt`). That includes the example shipped with the package
  (`20grains16x16x16.vti`, `tensionX.yaml`, `material.yaml`).
* Tried, all with the same error: build `hc84c03f_2` (HDF5 1.14.6 build 10, gfortran 16),
  build `hb303d46_2` (HDF5 2.2.0), and build `h4b91075_0` (gfortran 14) with HDF5 1.14.6 builds 10 and 5.
  The failing call passes a string attribute name from Fortran to HDF5, so this looks like a
  Fortran-string interface problem in the packaged build rather than in the input files. Not
  resolved here: the options are building DAMASK from source against a matching HDF5, using the
  project's container image, or reporting it upstream with this log.
* `damask_texture_modulus.py` is the intended test (100 Voronoi grains, 32³ cells, elastic Fe,
  uniaxial tension along the disk axis and in-plane). It is ready to run once the solver works.

## The same check with a 120-line FFT solver (`fft_homogenization.py`)

I wrote the Moulinec–Suquet (1998) basic scheme in numpy instead. It uses a periodic 32³ cell,
100 Voronoi grains and the experimental single-crystal constants of Fe (C11/C12/C44 = 231.4/134.7/116.4
GPa). Six unit macro-strains give C_eff, and inverting it gives Young's modulus along the disk axis (ND) and
in-plane (RD). Each run takes about 25 s per texture and seed on two threads. Two seeds per
texture; the Voigt and Reuss bounds are computed for the same sampled grains.

| texture (10° spread) | axis | FFT full field (GPa) | Voigt | Reuss | Hill | FFT vs Hill |
|---|---|---|---|---|---|---|
| random | axial | 207.7 | 223.3 | 190.8 | 207.0 | +0.3 % |
| random | in-plane | 214.3 | 229.0 | 196.7 | 212.9 | +0.7 % |
| ⟨111⟩∥ND fibre | axial | 274.5 | 277.3 | 269.7 | 273.5 | +0.4 % |
| ⟨111⟩∥ND fibre | in-plane | 233.5 | 245.3 | 218.0 | 231.6 | +0.8 % |
| ⟨100⟩∥ND fibre | axial | 139.9 | 143.2 | 137.1 | 140.2 | −0.2 % |
| ⟨100⟩∥ND fibre | in-plane | 181.5 | 191.6 | 169.7 | 180.7 | +0.5 % |

The "random" axial/in-plane difference (208 vs 214 GPa) comes from sampling only 100 grains, not
from the method. The full-field answer is within 1 % of the Hill average in every case,
so the Hill numbers in `../materials-models/` are good enough for frequency estimates: a 1 % modulus
error is a 0.5 % frequency error. Texture itself moves the in-plane modulus from 181 to 234 GPa and
the axial modulus from 140 to 275 GPa. That spread is far larger than any composition change in a
steel.
