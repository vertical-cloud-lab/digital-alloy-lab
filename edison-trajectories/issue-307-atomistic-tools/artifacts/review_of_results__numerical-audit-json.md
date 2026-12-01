# numerical_audit.json



Edison artifact of task `092375a0-28e5-488d-95bb-306ba0739dae` (review_of_results).

{
  "scope": "Recalculation from the five attached summary JSON files; no atomistic or CALPHAD jobs were rerun. Hybrid offset sensitivity is my derived calculation, not a supplied simulation.",
  "input_sha256": {
    "calphad_reference.json": "3ffc0dd77523142b2e04549b54c91cd0016e346a5b69aa173440c85da3b7143f",
    "formation_energy_summary.json": "f508b4e827bb5fc6a70d50ae830ef4818fc210d7cf567960faaf4500b4763a98",
    "thermocalc_3b_calphad_strategy_full.md": "8c76a36912577fb8f1174f3fda3c1240c88e8fb3f72f1f4bdb389e97c97ad38b",
    "phase_properties.json": "1e0e8a80b81bca74b74b13ba3544d67143285f236dd1790cf2a851be5e5eef5a",
    "calphad_with_computed_compounds.json": "e5ddf8570e0447214c3e932ec15ee6267858b1ff9e019d87c0ea76fa06f18905",
    "solutes_summary.json": "1782ba03da9e3ac1e4f9274c7324f437954d2a09120338c4ad60fdb38fe53ffb",
    "README.md": "8355e075114b5e9268e6591048465be3eda5d04a4d60ea99bd9e02fa1f28715b"
  },
  "constants": {
    "kB_eV_per_K": 8.617333262145e-05,
    "R_J_per_mol_K": 8.31446261815324,
    "eV_atom_to_J_mol": 96485.33212331
  },
  "calphad_comparison": [
    {
      "case": "MatCalc mc_al as assessed",
      "x_D023_700_at_percent": 0.0025633666289813202,
      "reference_over_case_D023_700": 1.0,
      "x_L12_700_at_percent": 0.0038417314816719134,
      "reference_over_case_L12_700": 1.0,
      "L12_over_D023_700": 1.49870542833688,
      "x_D023_900_at_percent": 0.031525985010995204,
      "reference_over_case_D023_900": 1.0,
      "x_L12_900_at_percent": 0.041786572098732266,
      "reference_over_case_L12_900": 1.0,
      "L12_over_D023_900": 1.3254644409733276
    },
    {
      "case": "DFT-PBE (Materials Project)",
      "x_D023_700_at_percent": 2.894945692001191e-06,
      "reference_over_case_D023_700": 885.4627691510649,
      "x_L12_700_at_percent": 1.3225532189606402e-05,
      "reference_over_case_L12_700": 290.478403938333,
      "L12_over_D023_700": 4.568490602828539,
      "x_D023_900_at_percent": 6.278300224649314e-05,
      "reference_over_case_D023_900": 502.14204295647784,
      "x_L12_900_at_percent": 0.00020446900399500166,
      "reference_over_case_L12_900": 204.36629162508052,
      "L12_over_D023_900": 3.256757349580597
    },
    {
      "case": "MACE-MPA-0, 0 K",
      "x_D023_700_at_percent": 5.94288727336934e-06,
      "reference_over_case_D023_700": 431.3335439606969,
      "x_L12_700_at_percent": 8.428706382127566e-06,
      "reference_over_case_L12_700": 455.79135249247906,
      "L12_over_D023_700": 1.4182847485425856,
      "x_D023_900_at_percent": 0.00010984656192793924,
      "reference_over_case_D023_900": 287.0001978912791,
      "x_L12_900_at_percent": 0.00014403018666334154,
      "reference_over_case_L12_900": 290.1237099442554,
      "L12_over_D023_900": 1.3111943071812042
    },
    {
      "case": "MACE-MPA-0, with quasi-harmonic entropy for Al3Zr",
      "x_D023_700_at_percent": 0.0007952472921035635,
      "reference_over_case_D023_700": 3.223357884313925,
      "x_L12_700_at_percent": 0.0005313566501372225,
      "reference_over_case_L12_700": 7.230043099450791,
      "L12_over_D023_700": 0.6681653058279449,
      "x_D023_900_at_percent": 0.014274887758221872,
      "reference_over_case_D023_900": 2.2084926722339557,
      "x_L12_900_at_percent": 0.008705730951205734,
      "reference_over_case_L12_900": 4.799892430967542,
      "L12_over_D023_900": 0.6098633557515376
    },
    {
      "case": "MatterSim-5M, 0 K",
      "x_D023_700_at_percent": 1.3082015041399247e-06,
      "reference_over_case_D023_700": 1959.4585550232966,
      "x_L12_700_at_percent": 1.1563393772776856e-06,
      "reference_over_case_L12_700": 3322.3217657054265,
      "L12_over_D023_700": 0.8839153399673847,
      "x_D023_900_at_percent": 3.384818330618387e-05,
      "reference_over_case_D023_900": 931.3937095476432,
      "x_L12_900_at_percent": 3.0724413723410226e-05,
      "reference_over_case_L12_900": 1360.0445715549429,
      "L12_over_D023_900": 0.907712341471427
    },
    {
      "case": "SevenNet-0, 0 K",
      "x_D023_700_at_percent": 2.0537649326557784e-06,
      "reference_over_case_D023_700": 1248.130488656539,
      "x_L12_700_at_percent": 1.203845760241047e-07,
      "reference_over_case_L12_700": 31912.15692700268,
      "L12_over_D023_700": 0.058616531088800015,
      "x_D023_900_at_percent": 4.8071030729019184e-05,
      "reference_over_case_D023_900": 655.8208661825888,
      "x_L12_900_at_percent": 5.2881733763073e-06,
      "reference_over_case_L12_900": 7901.891470871476,
      "L12_over_D023_900": 0.11000748883703408
    },
    {
      "case": "assessed D0_23 + L1_2 offset from DFT-PBE (Materials Project)",
      "x_D023_700_at_percent": 0.0025633666289813202,
      "reference_over_case_D023_700": 1.0,
      "x_L12_700_at_percent": 0.0117126682577953,
      "reference_over_case_L12_700": 0.32799797596205893,
      "L12_over_D023_700": 4.569252063037859,
      "x_D023_900_at_percent": 0.031525985010995204,
      "reference_over_case_D023_900": 1.0,
      "x_L12_900_at_percent": 0.10268579332533259,
      "reference_over_case_L12_900": 0.4069362542327802,
      "L12_over_D023_900": 3.2571795390221507
    },
    {
      "case": "assessed D0_23 + L1_2 offset from MACE-MPA-0, 0 K",
      "x_D023_700_at_percent": 0.0025633666289813202,
      "reference_over_case_D023_700": 1.0,
      "x_L12_700_at_percent": 0.0036354130830525324,
      "reference_over_case_L12_700": 1.0567523948189521,
      "L12_over_D023_700": 1.4182181518440236,
      "x_D023_900_at_percent": 0.031525985010995204,
      "reference_over_case_D023_900": 1.0,
      "x_L12_900_at_percent": 0.041335182402059474,
      "reference_over_case_L12_900": 1.0109202299455753,
      "L12_over_D023_900": 1.3111464205684027
    },
    {
      "case": "assessed D0_23 + L1_2 offset from MatterSim-5M, 0 K",
      "x_D023_700_at_percent": 0.0025633666289813202,
      "reference_over_case_D023_700": 1.0,
      "x_L12_700_at_percent": 0.002265661476121507,
      "reference_over_case_L12_700": 1.6956334925411787,
      "L12_over_D023_700": 0.883861656973306,
      "x_D023_900_at_percent": 0.031525985010995204,
      "reference_over_case_D023_900": 1.0,
      "x_L12_900_at_percent": 0.028615173905814646,
      "reference_over_case_L12_900": 1.4602941864435488,
      "L12_over_D023_900": 0.907669463645137
    },
    {
      "case": "assessed D0_23 + L1_2 offset from SevenNet-0, 0 K",
      "x_D023_700_at_percent": 0.0025633666289813202,
      "reference_over_case_D023_700": 1.0,
      "x_L12_700_at_percent": 0.00015024440644993424,
      "reference_over_case_L12_700": 25.569880253426202,
      "L12_over_D023_700": 0.058612141061398323,
      "x_D023_900_at_percent": 0.031525985010995204,
      "reference_over_case_D023_900": 1.0,
      "x_L12_900_at_percent": 0.0034678924228658168,
      "reference_over_case_L12_900": 12.049558349390907,
      "L12_over_D023_900": 0.11000108074835195
    },
    {
      "case": "assessed D0_23 + L1_2 offset from MACE-MPA-0, quasi-harmonic",
      "x_D023_700_at_percent": 0.0025633666289813202,
      "reference_over_case_D023_700": 1.0,
      "x_L12_700_at_percent": 0.001687501057424973,
      "reference_over_case_L12_700": 2.2765801922128386,
      "L12_over_D023_700": 0.6583143582920031,
      "x_D023_900_at_percent": 0.031525985010995204,
      "reference_over_case_D023_900": 1.0,
      "x_L12_900_at_percent": 0.018986122246456915,
      "reference_over_case_L12_900": 2.2009008241022068,
      "L12_over_D023_900": 0.6022372414322723
    }
  ],
  "solute_solvus_comparison": {
    "MACE-MPA-0": {
      "Zr|Al3Zr_D023": {
        "700": {
          "computed_at_percent": 0.010944652023234108,
          "reference_fit_at_percent": 0.00255942406633986,
          "computed_over_reference": 4.276216734527178
        },
        "900": {
          "computed_at_percent": 0.09474903437717926,
          "reference_fit_at_percent": 0.0315365571055734,
          "computed_over_reference": 3.0044190955909524
        }
      },
      "Zr|Al3Zr_L12": {
        "700": {
          "computed_at_percent": 0.008414314727972676,
          "reference_fit_at_percent": 0.0038413573504214385,
          "computed_over_reference": 2.190453519522086
        },
        "900": {
          "computed_at_percent": 0.06748765306372613,
          "reference_fit_at_percent": 0.04186769802908236,
          "computed_over_reference": 1.6119265266709313
        }
      },
      "Sc|Al3Sc_L12": {
        "700": {
          "computed_at_percent": 0.003036485579137887,
          "reference_fit_at_percent": 0.013483259097784469,
          "computed_over_reference": 0.2252041258805769
        },
        "900": {
          "computed_at_percent": 0.0414881086317746,
          "reference_fit_at_percent": 0.1426887771379812,
          "computed_over_reference": 0.2907594378754488
        }
      }
    },
    "MatterSim-5M": {
      "Zr|Al3Zr_D023": {
        "700": {
          "computed_at_percent": 0.005218573144234273,
          "reference_fit_at_percent": 0.00255942406633986,
          "computed_over_reference": 2.038963848494699
        },
        "900": {
          "computed_at_percent": 0.15819759770407074,
          "reference_fit_at_percent": 0.0315365571055734,
          "computed_over_reference": 5.016324298637938
        }
      },
      "Zr|Al3Zr_L12": {
        "700": {
          "computed_at_percent": 0.0006777639494929503,
          "reference_fit_at_percent": 0.0038413573504214385,
          "computed_over_reference": 0.1764386615628437
        },
        "900": {
          "computed_at_percent": 0.021267016852561434,
          "reference_fit_at_percent": 0.04186769802908236,
          "computed_over_reference": 0.5079576344939917
        }
      },
      "Sc|Al3Sc_L12": {
        "700": {
          "computed_at_percent": 0.0001259335897484954,
          "reference_fit_at_percent": 0.013483259097784469,
          "computed_over_reference": 0.009339996275024373
        },
        "900": {
          "computed_at_percent": 0.005795828189584497,
          "reference_fit_at_percent": 0.1426887771379812,
          "computed_over_reference": 0.04061866886685758
        }
      }
    }
  },
  "hybrid_offset_sensitivity": {
    "equation": "gap_hybrid(T) = gap_ML_QHA(T) + gap_DFT_static - gap_ML_static; x_L12 = x_D023_assessed * exp(4*gap_hybrid/kBT)",
    "DFT_static_gap_eV_atom": 0.02291532247071406,
    "ML_static_gap_eV_atom": 0.005272114061902588,
    "values": {
      "700": {
        "hybrid_gap_meV_per_atom": 11.403208408811473,
        "L12_over_D023": 2.1300899752015137,
        "x_L12_at_percent": 0.005460201559159208,
        "increase_over_assessed_L12": 1.4212866217247802
      },
      "900": {
        "hybrid_gap_meV_per_atom": 7.683208408811472,
        "L12_over_D023": 1.4862651478153746,
        "x_L12_at_percent": 0.04685597277239207,
        "increase_over_assessed_L12": 1.1213164999914793
      }
    }
  },
  "formation_entropy_sensitivity": {
    "equation": "0.75*(S_Al_model-S_Al_handbook)+0.25*(S_Zr_model-S_Zr_handbook)",
    "weighted_element_entropy_excess_J_mol_atom_K": 3.85,
    "note": "Sensitivity only: does not correct the compound entropy or establish a measured formation entropy."
  },
  "new_Cr2Zr_reference": {
    "doi": "10.1016/j.jallcom.2024.175186",
    "experimental_298K_kJ_mol_atoms": -3.3,
    "reported_uncertainty_kJ_mol_atoms": 3.8,
    "experimental_meV_atom": -34.20208986566519,
    "reported_uncertainty_meV_atom": 39.38422469379626,
    "DFT_C15_0K_kJ_mol_atoms": -4.241,
    "DFT_C15_0K_meV_atom": -43.95486761220789
  },
  "limitations": [
    "No source scripts, TDB, per-entry energies, raw phonons, partitioning output, runtime logs or CI provenance were supplied.",
    "The supplied CALPHAD solubility fit differs slightly from stored equilibrium points; ratios identify which reference is used.",
    "Hybrid sensitivity uses the exact dilute-limit approximation with unchanged assessed matrix and D023.",
    "Literature comparisons distinguish 0 K static energies, 298-300 K enthalpies, elemental formation entropies, and dissolution entropies."
  ],
  "partition_Boltzmann_checks_700K": {
    "Mn_Al_site": {
      "energy_eV": 0.41,
      "exp_minus_E_over_kBT": 0.0011171974095188773
    },
    "Mn_Zr_site": {
      "energy_eV": 1.22,
      "exp_minus_E_over_kBT": 1.6458361276778692e-09
    },
    "Cr_Al_site": {
      "energy_eV": 0.67,
      "exp_minus_E_over_kBT": 1.5004181476246396e-05
    },
    "Cr_Zr_site": {
      "energy_eV": 0.81,
      "exp_minus_E_over_kBT": 1.473182907205852e-06
    },
    "Sc_Zr_site": {
      "energy_eV": -0.25,
      "exp_minus_E_over_kBT": 63.08422622412326
    }
  },
  "reference_Zr_solvus_fit_at_934K_at_percent": 0.04342859871909384
}
