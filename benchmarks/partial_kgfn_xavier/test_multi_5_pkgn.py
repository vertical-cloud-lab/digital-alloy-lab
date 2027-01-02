from partial_kgfn.run_one_trial import run_one_trial
from partial_kgfn.test_functions.multi_test_problem import MultiTest

problem = MultiTest([10, 15, 13])
run_one_trial("MultiTest", problem, "pKGFN", 14, ["obs_val", "pos_mean"], 16, 16, impose_assump=False)