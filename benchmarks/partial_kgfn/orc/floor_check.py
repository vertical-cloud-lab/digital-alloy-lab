"""The regret floor of mcmc_batch.recommend's 1024-point grid on Manu (issue 343).

Run on the ORC login node (1024 network evaluations, a second) as
``python floor_check.py CODE_SNAPSHOT out/step3/optimum.json``. Output on 2026-12-12:

    f_star 1.24166 grid max 1.18156 floor 0.06011
    top-5 grid regrets [0.0601, 0.1138, 0.1144, 0.1266, 0.1936]
"""

import json, sys, torch
sys.path.insert(0, sys.argv[1])
torch.set_num_threads(1)
import benchmarks.partial_kgfn.batch.mcmc_batch as mb
from botorch.utils.sampling import draw_sobol_samples
prob = mb.problem()
opt = json.load(open(sys.argv[2]))
f_star = opt["f"]
G = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
y = mb.true_final(prob, G)
print("f_star", round(f_star, 5), "grid max", round(float(y.max()), 5), "floor", round(f_star - float(y.max()), 5))
top = torch.topk(y, 5).values
print("top-5 grid regrets", [round(f_star - float(v), 4) for v in top])
