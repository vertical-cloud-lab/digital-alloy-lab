from partial_kgfn.run_flaime_trial import run_trial
from partial_kgfn.test_functions.flaime_surrogate import FiveNodeMOFunctionNetwork

problem = FiveNodeMOFunctionNetwork([2, 5, 10, 20, 20])
run_trial("FiveNodeMOFunctionNetwork", problem, 42, ["obs_val", "pos_mean"], 3, 1000, impose_assump=False, saasbo=True)