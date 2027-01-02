#!/usr/bin/env python3
#
# This source code is licensed under the MIT license found in the
# LICENSE file in the root directory of this source tree.

r"""
Run an experiment for a function network test problem.
"""
import argparse
import gc
import os
import random
import time
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
import torch
from botorch import fit_gpytorch_model
from botorch.logging import logger
from botorch.models.model import Model
from botorch.optim import optimize_acqf as botorch_optimize_acqf
from botorch.optim.optimize import optimize_acqf
from botorch.sampling.normal import SobolQMCNormalSampler
from botorch.test_functions import SyntheticTestFunction
from botorch.utils.sampling import draw_sobol_samples
from gpytorch.mlls import ExactMarginalLogLikelihood
from torch import Tensor, normal
from torch.distributions.multivariate_normal import MultivariateNormal
from botorch.acquisition.multi_objective.monte_carlo import qExpectedHypervolumeImprovement
from botorch.models import SingleTaskGP
from botorch.utils.multi_objective.box_decompositions.non_dominated import (
    NondominatedPartitioning,
)
from botorch.models.transforms.outcome import Standardize
from botorch.models.transforms.input import Normalize
# from botorch.acquisition.objective import ScalarizedPosteriorTransform

# from partial_kgfn.models.decoupled_gp_network import (
#     GaussianProcessNetwork,
#     fit_gp_network,
#     initialize_GP,
# )
# from partial_kgfn.optim.discrete_kgfn_optim import (
#     optimize_discrete_acqf_for_function_network,
# )

# from partial_kgfn.utils.gen_batch_x_fantasies import GenbatchXFantasiesFN
# from partial_kgfn.utils.posterior_mean import PosteriorMean
# from partial_kgfn.models.multi_gp_network import MultiGaussianProcessNetwork
# from partial_kgfn.test_functions.multi_test_problem import MultiTest
from groups.LAB_GROUP.BOFN.partial_kgfn.test_functions.multi_test_problem_2 import MultiTest2
import matplotlib.pyplot as plt

bounds = Tensor([[-5, -5, -5, -5, -5, -20], [5, 5, 5, 5, 5, 20]])

train_X = draw_sobol_samples(bounds=bounds, n=32, q=1, batch_shape=torch.Size([])).squeeze(1).to(torch.double)
print(train_X.shape)
problem = MultiTest2([1, 45])
train_Y = problem.evaluate(train_X)[..., [1, 2]].to(torch.double)
print(train_Y)
# train_X = train_X.unsqueeze(1)
print(train_Y.shape)
model = SingleTaskGP(train_X=train_X, train_Y=train_Y, outcome_transform=Standardize(m=2), input_transform=Normalize(d=6, bounds=bounds))
mll = ExactMarginalLogLikelihood(model.likelihood, model)
fit_gpytorch_model(mll)
ref_point = Tensor([0, 0])
budget = 600
while budget > 46:
    partition = NondominatedPartitioning(ref_point=ref_point, Y=train_Y)
    acqf = qExpectedHypervolumeImprovement(model=model, ref_point=ref_point, partitioning=partition)
    candidate, _ = optimize_acqf(acq_function=acqf, bounds=bounds, q=1, num_restarts=10*6, raw_samples=50*6)
    solution = problem.evaluate(candidate)[..., [1, 2]]
    train_X, train_Y = torch.cat([train_X, candidate], dim=0), torch.cat([train_Y, solution], dim=0)
    print(train_X.shape, train_Y.shape)
    model = SingleTaskGP(train_X, train_Y, outcome_transform=Standardize(m=2), input_transform=Normalize(d=6, bounds=bounds))
    mll = ExactMarginalLogLikelihood(model.likelihood, model)
    fit_gpytorch_model(mll=mll)
    budget -= 46

X = train_X.numpy()
Y = train_Y.numpy()

plt.title("qEHI Solution attempt: MultiTest2_1_45")
print(Y)
plt.scatter(Y[:32, 0], Y[:32, 1], label="Initial")
plt.scatter(Y[32:, 0], Y[32:, 1], label="Candidates")
plt.legend()
plt.savefig("qEHI_pareto_front.png")

