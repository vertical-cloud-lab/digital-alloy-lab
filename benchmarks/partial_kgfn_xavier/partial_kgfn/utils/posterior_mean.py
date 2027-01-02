#! /usr/bin/env python3

r"""
Helper function for sampling the posterior mean of a function network.
Pasted from https://github.com/RaulAstudillo06/BOFN/blob/main/bofn/utils/posterior_mean.py
"""


from typing import Optional

from botorch.acquisition import MCAcquisitionFunction
from botorch.acquisition.objective import MCAcquisitionObjective
from botorch.models.model import Model
from botorch.sampling.base import MCSampler
from botorch.utils.transforms import concatenate_pending_points, t_batch_mode_transform
from torch import Tensor
# from botorch.acquisition.objective import ScalarizedPosteriorTransform

class PosteriorMean(MCAcquisitionFunction):
    r"""
    """

    def __init__(
        self,
        model: Model,
        sampler: Optional[MCSampler] = None,
        objective: Optional[MCAcquisitionObjective] = None,
        X_pending: Optional[Tensor] = None,
    ) -> None:
        r"""
        """
        super().__init__(
            model=model, sampler=sampler, objective=objective, X_pending=X_pending
        )
        # self.posterior_transform = posterior_transform

    @concatenate_pending_points
    @t_batch_mode_transform()
    def forward(self, X: Tensor) -> Tensor:
        r"""
        """
        # print("X: ", X.shape)
        posterior = self.model.posterior(X)
        samples = self.sampler(posterior)
        # print("Samples: ", samples.shape)
        obj = self.objective(samples)
        obj = obj.mean(dim=0)
        if sum([m.num_outputs for m in self.model.node_GPs[-1].models]) > 1:
            obj = obj.sum(dim=-1).squeeze(-1)
        else:
            obj = obj[..., 0]
        # print("Objectives: ", obj.shape)
        return obj