# numerical_audit.json



Edison artifact of task `88bff186-9de2-4d79-a7ef-5b79cf6d6075` (review_of_dft_addition).

{
  "inputs_sha256": {
    "README.md": "2ab817064f9233a681c12e7dba903f2e1ba01e13975a3a78c16b80a5a6a5cdfd",
    "review_of_revision.md": "1ec37c58e00eeef416e24e24051a60d9ac1823caef2f7235b1ca292b1f9ddd3d",
    "gpaw_static.py": "4e24b2c53050161a4ecd2806416fbccf6b9c6c57813166f3369089a26539bef2",
    "dft_al3zr_gap.py": "e3e9c49e215b2d8d91d5086bb39dfc2c77dd649c344dd1da19a9882642f10edf",
    "dft_gpaw_al3zr.json": "585f57f95439a74bb53e806f086c6d8e3ba5f46e81a55dd69028d345bcd9e6ac",
    "dft_gpaw_al3sc.json": "cd328b56c72031d96ab09d294c57ee1f85ea0fe29583e91abeb0005c03e52991",
    "formation_energy_summary.json": "03edf6cc82c9946617ed4ae7a82dcf73e448f31d5ebc6a64d5819f29d18b282d"
  },
  "runs": {
    "ecut 500 eV, k-point density 6 per inverse Angstrom": {
      "gap_meV_per_atom": 26.79,
      "D022_gap_meV_per_atom": 26.11,
      "D023_formation_meV_per_atom": -486.7,
      "seconds_sum": 773.4,
      "minutes_sum": 12.889999999999999,
      "D023_time_fraction": 0.8110938712179984,
      "max_BZ_phase": "Al_fcc",
      "max_IBZ_phase": "Al3Zr_D022"
    },
    "ecut 500 eV, k-point density 8 per inverse Angstrom": {
      "gap_meV_per_atom": 27.19,
      "D022_gap_meV_per_atom": 25.83,
      "D023_formation_meV_per_atom": -486.6,
      "seconds_sum": 1604.0,
      "minutes_sum": 26.733333333333334,
      "D023_time_fraction": 0.816708229426434,
      "max_BZ_phase": "Al_fcc",
      "max_IBZ_phase": "Al3Zr_D022"
    }
  },
  "from_rounded_dense_energies": {
    "D023_formation_meV_per_atom": -486.5699999999995,
    "L12_Al3Sc_formation_meV_per_atom": -456.1574999999998,
    "Al3Sc_D022_minus_L12_meV_per_atom": 89.33999999999997
  },
  "grid_changes_meV_per_atom": {
    "L1_2_minus_D0_23_meV_per_atom": 0.40000000000000213,
    "D0_22_minus_D0_23_meV_per_atom": -0.28000000000000114,
    "formation_energy_D0_23_meV_per_atom": 0.0999999999999659
  },
  "scope": "Arithmetic and code inspection only; no DFT rerun. Raw GPAW logs, PAW files and input geometries were not attached. External MP reference energies were not independently reconstructed.",
  "relative_workdir_path_check": {
    "cwd_requested": "/workspace/dft",
    "input_argument": "dft/Al3Zr_D023_ecut500_k6.traj",
    "effective_input_path": "/workspace/dft/dft/Al3Zr_D023_ecut500_k6.traj"
  },
  "matched_subset_now_supplied": {
    "vs_pbe": {
      "n": 69,
      "mae_meV": 7.2,
      "rmse_meV": 9.2,
      "bias_meV": -1.2,
      "max_abs_meV": 25.7
    },
    "vs_r2scan": {
      "n": 69,
      "mae_meV": 37.2,
      "rmse_meV": 57.3,
      "bias_meV": 4.3,
      "max_abs_meV": 209.3
    },
    "vs_pbe_with_Mn_or_Cr": {
      "n": 20,
      "mae_meV": 7.9,
      "rmse_meV": 9.5,
      "bias_meV": 2.9,
      "max_abs_meV": 21.2
    }
  }
}

