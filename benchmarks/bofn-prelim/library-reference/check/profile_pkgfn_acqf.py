"""Time and memory of one evaluation of the authors' pKGFN acquisition, per node group and batch size.

    PKGFN_EFFORT=reduced PKGFN_TS_RESTARTS=2 PKGFN_TS_RAW=16 /tmp/pkgfn-venv/bin/python check/profile_pkgfn_acqf.py
"""
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402

from bench_pkgfn_search import acqf, build  # noqa: E402
import pkgfn_authors as pa  # noqa: E402
from botorch.acquisition.fixed_feature import FixedFeatureAcquisitionFunction  # noqa: E402

torch.set_num_threads(1)
truth, problem, d, model = build(1.0, 0)
bd, bpm = pa.rot.optimize_posterior_mean(model=model, problem=problem, objective=pa.OBJECTIVE)
Xf = torch.cat([pa.rot.generate_X_fantasies_candidates_TS(no_points=10, model=model, problem=problem, objective=pa.OBJECTIVE),
                pa.rot.generate_X_fantasies_candidates_RaLo(radius=0.2, no_random=0, no_local=10, problem=problem, best_design=bd, include_best=True)])
print("discretization set", tuple(Xf.shape), flush=True)
for group, name in (([0, 1, 2], "C"), ([3], "A"), ([4], "L")):
    acq = acqf(model, problem, group, Xf, bpm)
    k = group[0]
    nd = problem.node_dims[k]
    if name == "C":
        f, dim = acq, nd
    else:
        Z = pa.available_parent_outputs(model, k)
        nfix = Z.shape[-1]
        f = FixedFeatureAcquisitionFunction(acq_function=acq, d=nd, columns=list(range(nd - nfix, nd)), values=Z[0])
        dim = nd - nfix
    for b in (1, 4, 8):
        X = torch.rand(b, 1, dim, dtype=torch.double)
        t0 = time.time()
        with torch.no_grad():
            f(X)
        t_f = time.time() - t0
        X.requires_grad_(True)
        t0 = time.time()
        f(X).sum().backward()
        t_fb = time.time() - t0
        print(f"{name} b={b}: forward {t_f * 1e3:.0f} ms, forward+backward {t_fb * 1e3:.0f} ms, peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.0f} MB", flush=True)
