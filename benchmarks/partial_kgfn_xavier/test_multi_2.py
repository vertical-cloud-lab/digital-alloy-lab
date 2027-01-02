from groups.LAB_GROUP.BOFN.partial_kgfn.run_one_trial import run_one_trial
from groups.LAB_GROUP.BOFN.partial_kgfn.test_functions.multi_test_problem import MultiTest

problem = MultiTest([10, 15, 13])
run_one_trial("MultiTest", problem, "fast_pKGFN", 14, ["obs_val", "pos_mean"], 10, 1000, impose_assump=False)