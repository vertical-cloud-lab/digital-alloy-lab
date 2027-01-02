from partial_kgfn.run_one_trial import run_one_trial
from partial_kgfn.test_functions.multi_test_problem_3 import MultiTest3

problem = MultiTest3([1, 45])
run_one_trial("MultiTest3", problem, "fast_pKGFN", 8, ["obs_val", "pos_mean"], 32, 3000, impose_assump=False)