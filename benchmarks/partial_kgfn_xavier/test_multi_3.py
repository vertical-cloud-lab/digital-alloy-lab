from partial_kgfn.run_one_trial import run_one_trial
from partial_kgfn.test_functions.multi_test_problem_2 import MultiTest2

problem = MultiTest2([1, 45])
run_one_trial("MultiTest2", problem, "EIFN", 40, ["obs_val", "pos_mean"], 32, 1000, impose_assump=False, saasbo=True)