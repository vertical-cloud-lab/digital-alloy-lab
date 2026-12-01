# numerical_audit.json



Edison artifact of task `21e30736-8e8a-4f0e-a82f-d78f53b1fb07` (review_of_revision).

{
  "input_sha256": {
    "formation_energy_summary.json": "25a9f2558f99ac427de5e9c63f395ac1b3b57b967907e09844d8e6b4d3d70c1b",
    "phase_properties.json": "4e2775613879ca96091dea758f3be75cd896abc85b303d5fab89ae43f3220cc8",
    "al3zr_polymorph_gap.json": "999605b428d7eef334bc666fe12a8175988453cb34bdce9859dd1da857a9ac02",
    "solutes_summary.json": "1782ba03da9e3ac1e4f9274c7324f437954d2a09120338c4ad60fdb38fe53ffb",
    "review_of_results.md": "7dfbc8dccb4ec0331bcdac782e43aa4e02bac80e8f8863d576e9284bfbd242e0",
    "partitioning_MACE-MPA-0.json": "3e4a7f1bcb1d11dfa98c327ba7d4a73dcfa3381a11802589e8dae8b8587ce47d",
    "README.md": "7fcb68ba8eb9c7c4a17e000550638b23c256f555452c0d50eef5d354285fae44",
    "calphad_with_computed_compounds.json": "489028efe614ca08b08d41d9d20f6cd63a8243188f632fd45b7b874bdf9fb277"
  },
  "polymorphs": {
    "CHGNet": {
      "L1_2_minus_D0_23_meV_per_atom": -10.5,
      "D0_22_minus_D0_23_meV_per_atom": 10.5,
      "spacegroups_after_relaxation": {
        "D0_23": "I4/mmm (139)",
        "L1_2": "Pm-3m (221)",
        "D0_22": "I4/mmm (139)"
      }
    },
    "MACE-MPA-0": {
      "L1_2_minus_D0_23_meV_per_atom": 5.3,
      "D0_22_minus_D0_23_meV_per_atom": 10.3,
      "spacegroups_after_relaxation": {
        "D0_23": "I4/mmm (139)",
        "L1_2": "Pm-3m (221)",
        "D0_22": "I4/mmm (139)"
      }
    },
    "MatterSim-5M": {
      "L1_2_minus_D0_23_meV_per_atom": -1.9,
      "D0_22_minus_D0_23_meV_per_atom": 16.9,
      "spacegroups_after_relaxation": {
        "D0_23": "I4/mmm (139)",
        "L1_2": "Pm-3m (221)",
        "D0_22": "I4/mmm (139)"
      }
    },
    "SevenNet-0": {
      "L1_2_minus_D0_23_meV_per_atom": -42.8,
      "D0_22_minus_D0_23_meV_per_atom": 37.4,
      "spacegroups_after_relaxation": {
        "D0_23": "I4/mmm (139)",
        "L1_2": "Pm-3m (221)",
        "D0_22": "I4/mmm (139)"
      }
    },
    "MACE-MP-0": {
      "L1_2_minus_D0_23_meV_per_atom": -28.5,
      "D0_22_minus_D0_23_meV_per_atom": 31.8,
      "spacegroups_after_relaxation": {
        "D0_23": "I4/mmm (139)",
        "L1_2": "Pm-3m (221)",
        "D0_22": "I4/mmm (139)"
      }
    },
    "MACE-OMAT-0": {
      "L1_2_minus_D0_23_meV_per_atom": -27.3,
      "D0_22_minus_D0_23_meV_per_atom": 30.6,
      "spacegroups_after_relaxation": {
        "D0_23": "I4/mmm (139)",
        "L1_2": "Pm-3m (221)",
        "D0_22": "I4/mmm (139)"
      }
    },
    "MatterSim-1M": {
      "L1_2_minus_D0_23_meV_per_atom": -9.4,
      "D0_22_minus_D0_23_meV_per_atom": 10.8,
      "spacegroups_after_relaxation": {
        "D0_23": "I4/mmm (139)",
        "L1_2": "Pm-3m (221)",
        "D0_22": "I4/mmm (139)"
      }
    },
    "ORB-v3-mpa": {
      "L1_2_minus_D0_23_meV_per_atom": 14.0,
      "D0_22_minus_D0_23_meV_per_atom": 24.8,
      "spacegroups_after_relaxation": {
        "D0_23": "I4/mmm (139)",
        "L1_2": "Pm-3m (221)",
        "D0_22": "I4/mmm (139)"
      }
    },
    "SevenNet-MF-ompa": {
      "L1_2_minus_D0_23_meV_per_atom": 11.9,
      "D0_22_minus_D0_23_meV_per_atom": 20.9,
      "spacegroups_after_relaxation": {
        "D0_23": "I4/mmm (139)",
        "L1_2": "Pm-3m (221)",
        "D0_22": "I4/mmm (139)"
      }
    }
  },
  "polymorph_summary": {
    "n": 9,
    "negative_gaps": 6,
    "span_meV_atom": 56.8,
    "best_fraction_of_23": 0.6086956521739131
  },
  "matched_subset": {
    "supported": false,
    "reason": "No per-entry energies or matched-subset statistics for MACE versus PBE/r2SCAN supplied. The n=69 MACE category is without Mn/Cr, not the n=69 r2SCAN subset.",
    "MACE_all_n": 120,
    "MACE_all_MAE_meV_atom": 9.4,
    "r2SCAN_PBE_n": 69,
    "r2SCAN_PBE_MAE_meV_atom": 38.9
  },
  "solvus_scenarios": [
    {
      "T_K": 700,
      "original_at_pct": 0.0038417314816719134,
      "stable_at_pct": 0.0025633666289813202,
      "constant_gap_meV_atom": 22.915322470714056,
      "constant_at_pct": 0.0117126682577953,
      "constant_ratio_to_original": 3.0487993014800634,
      "constant_ratio_to_stable": 4.569252063037859,
      "hybrid_gap_meV_atom": 11.40320840881147,
      "hybrid_at_pct": 0.005460201559159206,
      "hybrid_ratio_to_original": 1.4212866217247797,
      "hybrid_ratio_to_stable": 2.130089975201513
    },
    {
      "T_K": 900,
      "original_at_pct": 0.041786572098732266,
      "stable_at_pct": 0.031525985010995204,
      "constant_gap_meV_atom": 22.915322470714056,
      "constant_at_pct": 0.10268579332533259,
      "constant_ratio_to_original": 2.45738734162518,
      "constant_ratio_to_stable": 3.2571795390221507,
      "hybrid_gap_meV_atom": 7.683208408811468,
      "hybrid_at_pct": 0.046855972772392056,
      "hybrid_ratio_to_original": 1.121316499991479,
      "hybrid_ratio_to_stable": 1.4862651478153743
    }
  ],
  "hybrid_method": "static DFT gap from stored CALPHAD offset + (MACE QHA gap - MACE static gap from stored CALPHAD offset); includes MACE zero-point contribution once; scale stored assessed D023 solvus by exp(4*gap/kBT). Hybrid values are reconstructed, not a stored scenario or rerun of pycalphad.",
  "first_principles_solvus_comparison_to_assessed_fits": [
    {
      "compound": "Zr|Al3Zr_D023",
      "T_K": 700,
      "computed_at_pct": 0.010944652023234108,
      "reference_fit_at_pct": 0.00255942406633986,
      "computed_over_reference": 4.276216734527178,
      "factor": 4.276216734527178
    },
    {
      "compound": "Zr|Al3Zr_D023",
      "T_K": 900,
      "computed_at_pct": 0.09474903437717926,
      "reference_fit_at_pct": 0.0315365571055734,
      "computed_over_reference": 3.0044190955909524,
      "factor": 3.0044190955909524
    },
    {
      "compound": "Zr|Al3Zr_L12",
      "T_K": 700,
      "computed_at_pct": 0.008414314727972676,
      "reference_fit_at_pct": 0.0038413573504214385,
      "computed_over_reference": 2.190453519522086,
      "factor": 2.190453519522086
    },
    {
      "compound": "Zr|Al3Zr_L12",
      "T_K": 900,
      "computed_at_pct": 0.06748765306372613,
      "reference_fit_at_pct": 0.04186769802908236,
      "computed_over_reference": 1.6119265266709313,
      "factor": 1.6119265266709313
    },
    {
      "compound": "Sc|Al3Sc_L12",
      "T_K": 700,
      "computed_at_pct": 0.003036485579137887,
      "reference_fit_at_pct": 0.013483259097784469,
      "computed_over_reference": 0.2252041258805769,
      "factor": 4.440415983010401
    },
    {
      "compound": "Sc|Al3Sc_L12",
      "T_K": 900,
      "computed_at_pct": 0.0414881086317746,
      "reference_fit_at_pct": 0.1426887771379812,
      "computed_over_reference": 0.2907594378754488,
      "factor": 3.439269271212325
    }
  ],
  "MatterSim_elastic": {
    "Al3Sc_L12": {
      "C11": 135.19,
      "C12": 47.0,
      "C13": 47.0,
      "C33": 135.19,
      "C44": 51.37,
      "C66": 51.37,
      "K_VRH": 76.4,
      "G_VRH": 48.3,
      "min_eigenvalue": 51.4
    },
    "Al3Zr_D023": {
      "C11": 156.71,
      "C12": 82.64,
      "C13": 72.21,
      "C33": 153.48,
      "C44": 54.32,
      "C66": 93.4,
      "K_VRH": 102.3,
      "G_VRH": 53.7,
      "min_eigenvalue": 54.3
    },
    "Al3Zr_L12": {
      "C11": 100.01,
      "C12": 85.53,
      "C13": 85.53,
      "C33": 100.01,
      "C44": 62.33,
      "C66": 62.33,
      "K_VRH": 90.4,
      "G_VRH": 27.8,
      "min_eigenvalue": 14.5
    },
    "Al": {
      "C11": 93.85,
      "C12": 56.22,
      "C13": 56.22,
      "C33": 93.85,
      "C44": 29.59,
      "C66": 29.59,
      "K_VRH": 68.8,
      "G_VRH": 24.7,
      "min_eigenvalue": 29.6
    },
    "Sc": {
      "C11": 22.17,
      "C12": 24.86,
      "C13": 16.98,
      "C33": 39.01,
      "C44": 0.47,
      "C66": -1.35,
      "K_VRH": 22.2,
      "G_VRH": 1.6,
      "min_eigenvalue": -2.7
    },
    "Zr": {
      "C11": 69.2,
      "C12": 74.97,
      "C13": 61.71,
      "C33": 83.25,
      "C44": 3.5,
      "C66": -2.88,
      "K_VRH": 68.7,
      "G_VRH": -84.6,
      "min_eigenvalue": -5.8
    }
  },
  "partitioning": [
    {
      "site": "Mn_on_Zr",
      "stored_eV": 1.2207514486129867,
      "reconstructed_from_rounded_inputs_eV": 1.2206110092287248,
      "boltzmann_700K": 1.6254604218580827e-09
    },
    {
      "site": "Mn_on_Al",
      "stored_eV": 0.4134903332491149,
      "reconstructed_from_rounded_inputs_eV": 0.4136704190504525,
      "boltzmann_700K": 0.0010543884177447007
    },
    {
      "site": "Cr_on_Zr",
      "stored_eV": 0.8104378266102685,
      "reconstructed_from_rounded_inputs_eV": 0.8097413548349426,
      "boltzmann_700K": 1.4625289059704547e-06
    },
    {
      "site": "Cr_on_Al",
      "stored_eV": 0.665430546107018,
      "reconstructed_from_rounded_inputs_eV": 0.6650545995172913,
      "boltzmann_700K": 1.6184933837664006e-05
    },
    {
      "site": "Sc_on_Zr",
      "stored_eV": -0.2530553071454733,
      "reconstructed_from_rounded_inputs_eV": -0.2537249521931615,
      "boltzmann_700K": 66.36177959036462
    },
    {
      "site": "Sc_on_Al",
      "stored_eV": 1.5258988377269134,
      "reconstructed_from_rounded_inputs_eV": 1.5255497178648245,
      "boltzmann_700K": 1.0327896862368647e-11
    }
  ],
  "partitioning_reconstruction": "E(doped precipitate)-E(host)+e(displaced element)-e(solute)-H_imp(solute)+H_imp(Zr) for a Zr site, without last term for an Al site. Inputs contain rounded references/impurity enthalpies; discrepancies below 0.001 eV.",
  "unsupported_new_outputs": [
    "MACE versus PBE 7 meV/atom and versus r2SCAN 37 meV/atom on the same 69 compounds",
    "Zone-boundary phonon frequencies of MatterSim 0.3-0.4 THz and MACE 3.8 THz",
    "256-atom impurity-energy convergence <=2 meV"
  ],
  "sources_verified": {
    "Clouet_2002": "10.1103/PhysRevB.65.094105",
    "Gupta_2021": "10.3390/ma14081837"
  }
}
