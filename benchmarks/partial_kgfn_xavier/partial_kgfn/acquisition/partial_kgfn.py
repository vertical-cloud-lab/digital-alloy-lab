#!/usr/bin/env python3
#
# This source code is licensed under the MIT license found in the
# LICENSE file in the root directory of this source tree.

r"""
An implementation of the knowledge gradient for function networks with partial evaluations 
using discretization approach.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Callable, Dict, List, Optional, Tuple, Type

import torch
from botorch.acquisition.cost_aware import CostAwareUtility
from botorch.acquisition.monte_carlo import MCAcquisitionFunction
from botorch.acquisition.objective import MCAcquisitionObjective, PosteriorTransform
from botorch.exceptions.errors import UnsupportedError
from botorch.logging import logger
from botorch.models.deterministic import GenericDeterministicModel
from botorch.models.model import Model
from botorch.sampling import ListSampler, MCSampler, SobolQMCNormalSampler
from botorch.utils.sampling import draw_sobol_samples
from botorch.utils.transforms import t_batch_mode_transform
from torch import Tensor

from itertools import product

from botorch.acquisition.multi_objective.monte_carlo import MultiObjectiveMCAcquisitionFunction
from botorch.acquisition.objective import PosteriorTransform
from botorch.models.model import Model
from botorch.utils.multi_objective.box_decompositions.non_dominated import (
    NondominatedPartitioning,
)

from torch import Tensor
from torch.distributions import Normal


class PartialKnowledgeGradientFN(MCAcquisitionFunction):
    r"""Batch Discrete Knowledge Gradient for Function Network.

    This computes the batch Discrete Knowledge Gradient for function network
    using fantasies for the outer expectation and MC-sampling for
    the inner expectation calculated only on discretized X_fantasies candidates.

    Discretized candidates for X_fantasies for fantasy models have been provided.
    """

    def __init__(
        self,
        model: Model,
        d: int,
        q: int,
        node_dim: int,
        problem_bounds: Tensor,
        X_fantasies_candidates: Optional[Tensor] = None,
        X_evaluation_mask: Optional[Tensor] = None,
        num_fantasies: Optional[int] = None,
        sampler: Optional[MCSampler] = None,
        use_posterior_mean: bool = True,
        objective: Optional[MCAcquisitionObjective] = None,
        posterior_transform: Optional[PosteriorTransform] = None,
        inner_sampler: Optional[MCSampler] = None,
        current_value: Optional[Tensor] = None,
        cost_aware_utility: Optional[CostAwareUtility] = None,
        cost_sampler: Optional[MCSampler] = None,
        **kwargs: Any,
    ) -> None:
        r"""Discrete Knowledge Gradient for function network.

        Args:
            model: A fitted GP network model. Must support fantasizing.
            d: The original problem dimension.
            q: The number of points to be fantasized.
            node_dim: An input dimension at the node of interest.
            problem_bounds: A 2xd tensor of bounds for each dimension.
            X_fantasies_candidates: A n_grid x d tensor of discretized candidates for inner optimization.
            X_evaluation_mask: A `n_nodes`-dim binary tensor with only one 1's element
                indicating the node index which the q points will be fantasized.
            num_fantasies: The number of fantasy points to use. More fantasy
                points result in a better approximation, at the expense of
                memory and wall time. Unused if `sampler` is specified.
            sampler: The sampler used to sample fantasy observations. Optional
                if `num_fantasies` is specified.
            objective: The MC objective under which the samples are evaluated.
            posterior_transform: An optional PosteriorTransform. If given, this
                transforms the posterior before evaluation. If `objective is None`,
                then the analytic posterior mean of the transformed posterior is
                used. If `objective` is given, the `inner_sampler` is used to draw
                samples from the transformed posterior, which are then evaluated under
                the `objective`.
            inner_sampler: The sampler used for inner sampling.
            current_value: The current value, i.e. the expected best objective
                given the observed points `D`. If omitted, forward will not
                return the actual KG value, but the expected best objective
                given the data set `D u X`.
        """

        if sampler is None:
            if num_fantasies is None:
                raise ValueError(
                    "Must specify `num_fantasies` if no `sampler` is provided."
                )
            # base samples should be fixed for joint optimization over X, X_fantasies
            sampler = [
                SobolQMCNormalSampler(sample_shape=torch.Size([num_fantasies]))
                for _ in range(sum(X_evaluation_mask))
            ]
        elif num_fantasies is not None:
            sample_shape = (
                sampler.samplers[0].sample_shape
                if isinstance(sampler, ListSampler)
                else sampler.sample_shape
            )
            if sample_shape != torch.Size([num_fantasies]):
                raise ValueError(
                    f"The sampler shape must match num_fantasies={num_fantasies}."
                )
        else:
            num_fantasies = sampler[0].sample_shape[0]
        super().__init__(model=model, objective=objective)
        # if not explicitly specified, we use the posterior mean for linear objs
        if isinstance(objective, MCAcquisitionObjective) and inner_sampler is None:
            inner_sampler = SobolQMCNormalSampler(sample_shape=torch.Size([128]))
        elif objective is not None and not isinstance(
            objective, MCAcquisitionObjective
        ):
            # TODO: clean this up after removing AcquisitionObjective.
            if posterior_transform is None:
                posterior_transform = self._deprecate_acqf_objective(
                    posterior_transform=posterior_transform,
                    objective=objective,
                )
                objective = None
            else:
                raise RuntimeError(
                    "Got both a non-MC objective (DEPRECATED) and a posterior "
                    "transform. Use only a posterior transform instead."
                )
        if objective is None and model.num_outputs != 1:
            if posterior_transform is None:
                raise UnsupportedError(
                    "Must specify an objective or a posterior transform when using "
                    "a multi-output model."
                )
            elif not posterior_transform.scalarize:
                raise UnsupportedError(
                    "If using a multi-output model without an objective, "
                    "posterior_transform must scalarize the output."
                )
        if X_fantasies_candidates is None:
            # If a set of discretized X_fantasies_candidates is not provided, randomly generate one.
            self.X_fantasies_candidates = draw_sobol_samples(
                bounds=problem_bounds,
                n=50 * d,
                q=1,
            ).squeeze(-2)
        else:
            self.X_fantasies_candidates = X_fantasies_candidates
        self.objective = objective
        self.posterior_transform = posterior_transform
        self.inner_sampler = inner_sampler
        self.num_fantasies = num_fantasies
        self.current_value = current_value
        self.cost_aware_utility = cost_aware_utility
        self.use_posterior_mean = use_posterior_mean
        self.cost_sampler = cost_sampler
        self.sampler = sampler
        self.X_evaluation_mask = X_evaluation_mask
        self.d = d
        self.q = q
        self.node_dim = node_dim
        self.normal = Normal(0, 1)

    @t_batch_mode_transform()
    def forward(self, X: Tensor, verbose=False) -> Tensor:
        r"""Evaluate qKnowledgeGradient on the candidate set `X`.

        Args:
            X: A `b x q x d_k` Tensor with `b` t-batches of
                `q` design points to be fantasized at a selected node k.
                Note: Current version only allows q=1.
                `d_k` is the dimension of z, the input for node k

        Returns:
            A Tensor of shape `b`. For t-batch b, the q-KGFN value of the design
                `X_actual[b]` is averaged across the fantasy models, where
                `X_fantasies[b, i]` is chosen as the final selection for the
                `i`-th fantasy model from the set of X_fantasies_candidates previously provided.
                NOTE: If `current_value` is not provided, then this is not the
                true KG value of `X_actual[b]`, and `X_fantasies[b, : ]` must be
                maximized at fixed `X_actual[b]`.
        """
        print("Begin to Fantasize!")
        print("X Shape: ", X.shape)
        # We can do the following lines as now we consider nodes in a group that take the same input
        if sum(self.X_evaluation_mask) > 1:
            k = (self.X_evaluation_mask == 1).nonzero().squeeze()[0]
        else:
            k = (self.X_evaluation_mask == 1).nonzero().squeeze()
        if isinstance(self.model.node_GPs[k], GenericDeterministicModel):
            fantasy_model = self.model
        else:
            # print("X Eval Mask: ", self.X_evaluation_mask)
            fantasy_model = self.model.fantasize(
                X=[X] * sum(self.X_evaluation_mask),
                samplers=self.sampler,
                observation_noise=True,
                evaluation_mask=self.X_evaluation_mask,
            )  # n_f x b
        fantasy_post_at_X = fantasy_model.posterior(
            X=self.X_fantasies_candidates
        )  # num_fantasies x b x 1 x d
        # print("fantasy posterior at X: ", fantasy_post_at_X.batch_shape, [x.num_outputs for x in fantasy_post_at_X.node_GPs])
        values = self.inner_sampler(
            fantasy_post_at_X
        )  # n_SAA x num_fantasies x b x n_grid x n_node_outputs, where n_grid is a number of discretized X_fantasies candidates
        # print("Sampled values from the fantasy posteriors: ", values.shape)
        sigma = values.std(dim=0).clamp_min(1e-9).unsqueeze(dim=-2)
        mu = values.mean(dim=0).unsqueeze(dim=-2)
        # print("Values before objective: ", values.shape)
        if self.objective is not None:
            # print("Our objective!")
            mu = mu[..., -2:]
            sigma = sigma[..., -2:]
        else:
            mu = mu[..., -1]  # values now has shape num_fantasies x b x n_grid or num_fantasies x b x n_grid x m if multioutput
            sigma = sigma[..., -1:]
        # print("Values after objective: ", values.shape)
        # print("mu shape", mu.shape)
        # print("sigma shape", sigma.shape)
        # init stuff
        ref_point = torch.zeros((self.model.node_GPs[-1].train_targets.shape[0],))
        
        partition = NondominatedPartitioning(ref_point, self.model.node_GPs[-1].train_targets.transpose(0, 1))
        cell_bounds = partition.get_hypercell_bounds()
        _cross_product_indices = torch.tensor(
                    list(product(*[[0, 1] for _ in range(ref_point.shape[0])])),
                    dtype=torch.long,
                    device=ref_point.device,
                )

        # mu = values # here each fantasy has a grid point representing the mean over the candidate points X
        # sigma = values.variance.clamp_min(1e-9).sqrt() # this should have shape num_fantasies x b x n_grid
        # clamp here, since upper_bounds will contain ``inf``s, which
        # are not differentiable
        
        cell_upper_bounds = cell_bounds[1].clamp_max(
            1e10 if X.dtype == torch.double else 1e8
        )
        # print("cell_upper_bounds shape: ", cell_upper_bounds.shape)
        # print("cell_lower bounds shape: ", cell_bounds[0].shape)
        # Compute psi(lower_i, upper_i, mu_i, sigma_i) for i=0, ... m-2
        # print("Mu: ", mu.shape)
        # print("Sigma: ", sigma.shape)
        psi_lu = self.psi(
            lower=cell_bounds[0], upper=cell_upper_bounds, mu=mu, sigma=sigma
        )
        # Compute psi(lower_m, lower_m, mu_m, sigma_m)
        psi_ll = self.psi(
            lower=cell_bounds[0],
            upper=cell_bounds[0],
            mu=mu,
            sigma=sigma,
        )
        # Compute nu(lower_m, upper_m, mu_m, sigma_m)
        nu = self.nu(
            lower=cell_bounds[0], upper=cell_upper_bounds, mu=mu, sigma=sigma
        )
        # compute the difference psi_ll - psi_lu
        psi_diff = psi_ll - psi_lu

        # this is batch_shape x num_cells x 2 x (m-1)
        stacked_factors = torch.stack([psi_diff, nu], dim=-2)

        # Take the cross product of psi_diff and nu across all outcomes
        # e.g. for m = 2
        # for each batch and cell, compute
        # [psi_diff_0, psi_diff_1]
        # [nu_0, psi_diff_1]
        # [psi_diff_0, nu_1]
        # [nu_0, nu_1]
        # this tensor has shape: ``batch_shape x num_cells x 2^m x m``
        all_factors_up_to_last = stacked_factors.gather(
            dim=-2,
            index=_cross_product_indices.expand(
                stacked_factors.shape[:-2] + _cross_product_indices.shape
            ),
        )
        # compute product for all 2^m terms,
        # sum across all terms and hypercells
        # print("Hypervolume shapes", all_factors_up_to_last.shape)
        vals = all_factors_up_to_last.prod(dim=-1).sum(dim=-1).sum(dim=-1)
        # print("Vals shape: ", vals.shape)
        volumes, max_points = torch.max(vals, dim=-1)
        # print("Volumes: ", volumes.shape)
        # print("Hopefully the expected hypervolume of the points: ", volumes.shape)
        return volumes.mean(dim=0)
        # values = values.mean(dim=0)
        # if self.objective is not None:
        #     print("Our objective!")
        #     values = self.objective(values)
        # else:
        #     values = values[..., -1]

        # # This is where we want to use the Noisy expected Hypervolume increase
        # values, max_points = torch.max(
        #     values, dim=-1
        # )  # taking maximum of posterior mean for each fantasy model out of n_grid candidate points


        # if verbose:
        #     print(f"Points attain max value: {max_points}")
        # # values now has shape num_fantasies x b
        # values = values.mean(dim=0)  # averaging over fantasies points
        # # values now has shape b
        # if self.current_value is not None:
        #     values = values - self.current_value
        # logger.debug(f"This is X: {X}")
        # logger.debug(f"This is value {values}")
        # print("Values: ", values.shape)
        # return values

    def get_augmented_q_batch_size(self, q: int) -> int:
        r"""Get augmented q batch size for one-shot optimization.

        Args:
            q: The number of candidates to consider jointly.

        Returns:
            The augmented size for one-shot optimization (including variables
            parameterizing the fantasy solutions).
        """
        # TODO: to update this function
        # return q + self.num_fantasies
        # it is always one!
        return 1

    def psi(self, lower: Tensor, upper: Tensor, mu: Tensor, sigma: Tensor) -> Tensor:
            r"""Compute Psi function.
    
            For each cell i and outcome k:
    
                Psi(lower_{i,k}, upper_{i,k}, mu_k, sigma_k) = (
                sigma_k * PDF((upper_{i,k} - mu_k) / sigma_k) + (
                mu_k - lower_{i,k}
                ) * (1 - CDF(upper_{i,k} - mu_k) / sigma_k)
                )
    
            See Equation 19 in [Yang2019]_ for more details.
    
            Args:
                lower: A ``num_cells x m``-dim tensor of lower cell bounds
                upper: A ``num_cells x m``-dim tensor of upper cell bounds
                mu: A ``batch_shape x 1 x m``-dim tensor of means
                sigma: A ``batch_shape x 1 x m``-dim tensor of standard
                    deviations (clamped).
    
            Returns:
                A ``batch_shape x num_cells x m``-dim tensor of values.
            """
            u = (upper - mu) / sigma
            return sigma * self.normal.log_prob(u).exp() + (mu - lower) * (
                1 - self.normal.cdf(u)
            )
    
    def nu(self, lower: Tensor, upper: Tensor, mu: Tensor, sigma: Tensor) -> Tensor:
        r"""Compute Nu function.

        For each cell i and outcome k:

            nu(lower_{i,k}, upper_{i,k}, mu_k, sigma_k) = (
            upper_{i,k} - lower_{i,k}
            ) * (1 - CDF((upper_{i,k} - mu_k) / sigma_k))

        See Equation 25 in [Yang2019]_ for more details.

        Args:
            lower: A ``num_cells x m``-dim tensor of lower cell bounds
            upper: A ``num_cells x m``-dim tensor of upper cell bounds
            mu: A ``batch_shape x 1 x m``-dim tensor of means
            sigma: A ``batch_shape x 1 x m``-dim tensor of standard
                deviations (clamped).

        Returns:
            A ``batch_shape x num_cells x m``-dim tensor of values.
        """
        return (upper - lower) * (1 - self.normal.cdf((upper - mu) / sigma))

# #!/usr/bin/env python3
# # Copyright (c) Meta Platforms, Inc. and affiliates.
# #
# # This source code is licensed under the MIT license found in the
# # LICENSE file in the root directory of this source tree.

# r"""
# Analytic Acquisition Functions for Multi-objective Bayesian optimization.

# References

# .. [Yang2019]
#     Yang, K., Emmerich, M., Deutz, A. et al. Efficient computation of expected
#     hypervolume improvement using box decomposition algorithms. J Glob Optim 75,
#     3–34 (2019)

# """

# class ExpectedHypervolumeImprovement(MultiObjectiveAnalyticAcquisitionFunction):
#     def __init__(
#         self,
#         model: Model,
#         ref_point: list[float],
#         partitioning: NondominatedPartitioning,
#         posterior_transform: PosteriorTransform | None = None,
#     ) -> None:
#         r"""Expected Hypervolume Improvement supporting m>=2 outcomes.

#         This computes EHVI using the algorithm from [Yang2019]_, but
#         additionally computes gradients via auto-differentiation as proposed by
#         [Daulton2020qehvi]_.

#         Note: this is currently inefficient in two ways due to the binary partitioning
#         algorithm that we use for the box decomposition:

#             - We have more boxes in our decomposition
#             - If we used a box decomposition that used ``inf`` as the upper bound for
#                 the last dimension *in all hypercells*, then we could reduce the number
#                 of terms we need to compute from 2^m to 2^(m-1). [Yang2019]_ do this
#                 by using DKLV17 and LKF17 for the box decomposition.

#         TODO: Use DKLV17 and LKF17 for the box decomposition as in [Yang2019]_ for
#         greater efficiency.

#         TODO: Add support for outcome constraints.

#         Example:
#             >>> model = SingleTaskGP(train_X, train_Y)
#             >>> ref_point = [0.0, 0.0]
#             >>> EHVI = ExpectedHypervolumeImprovement(model, ref_point, partitioning)
#             >>> ehvi = EHVI(test_X)

#         Args:
#             model: A fitted model.
#             ref_point: A list with ``m`` elements representing the reference point
#                 (in the outcome space) w.r.t. to which compute the hypervolume.
#                 This is a reference point for the outcome values (i.e., after
#                 applying ``posterior_transform`` if provided).
#             partitioning: A ``NondominatedPartitioning`` module that provides the non-
#                 dominated front and a partitioning of the non-dominated space in hyper-
#                 rectangles.
#             posterior_transform: A ``PosteriorTransform``.
#         """
#         # TODO: we could refactor this __init__ logic into a
#         # HypervolumeAcquisitionFunction Mixin
#         if len(ref_point) != partitioning.num_outcomes:
#             raise ValueError(
#                 "The length of the reference point must match the number of outcomes. "
#                 f"Got ref_point with {len(ref_point)} elements, but expected "
#                 f"{partitioning.num_outcomes}."
#             )
#         ref_point = torch.tensor(
#             ref_point,
#             dtype=partitioning.pareto_Y.dtype,
#             device=partitioning.pareto_Y.device,
#         )
#         better_than_ref = (partitioning.pareto_Y > ref_point).all(dim=1)
#         if not better_than_ref.any() and partitioning.pareto_Y.shape[0] > 0:
#             raise ValueError(
#                 "At least one pareto point must be better than the reference point."
#             )
#         super().__init__(model=model, posterior_transform=posterior_transform)
#         self.register_buffer("ref_point", ref_point)
#         self.partitioning = partitioning
#         cell_bounds = self.partitioning.get_hypercell_bounds()
#         self.register_buffer("cell_lower_bounds", cell_bounds[0])
#         self.register_buffer("cell_upper_bounds", cell_bounds[1])
#         # create indexing tensor of shape ``2^m x m``



#     @t_batch_mode_transform()
#     @average_over_ensemble_models
#     def forward(self, X: Tensor) -> Tensor:
#         posterior = self.model.posterior(
#             X, posterior_transform=self.posterior_transform
#         )
#         mu = posterior.mean
#         sigma = posterior.variance.clamp_min(1e-9).sqrt()
#         # clamp here, since upper_bounds will contain ``inf``s, which
#         # are not differentiable
#         cell_upper_bounds = self.cell_upper_bounds.clamp_max(
#             1e10 if X.dtype == torch.double else 1e8
#         )
#         # Compute psi(lower_i, upper_i, mu_i, sigma_i) for i=0, ... m-2
#         psi_lu = self.psi(
#             lower=self.cell_lower_bounds, upper=cell_upper_bounds, mu=mu, sigma=sigma
#         )
#         # Compute psi(lower_m, lower_m, mu_m, sigma_m)
#         psi_ll = self.psi(
#             lower=self.cell_lower_bounds,
#             upper=self.cell_lower_bounds,
#             mu=mu,
#             sigma=sigma,
#         )
#         # Compute nu(lower_m, upper_m, mu_m, sigma_m)
#         nu = self.nu(
#             lower=self.cell_lower_bounds, upper=cell_upper_bounds, mu=mu, sigma=sigma
#         )
#         # compute the difference psi_ll - psi_lu
#         psi_diff = psi_ll - psi_lu

#         # this is batch_shape x num_cells x 2 x (m-1)
#         stacked_factors = torch.stack([psi_diff, nu], dim=-2)

#         # Take the cross product of psi_diff and nu across all outcomes
#         # e.g. for m = 2
#         # for each batch and cell, compute
#         # [psi_diff_0, psi_diff_1]
#         # [nu_0, psi_diff_1]
#         # [psi_diff_0, nu_1]
#         # [nu_0, nu_1]
#         # this tensor has shape: ``batch_shape x num_cells x 2^m x m``
#         all_factors_up_to_last = stacked_factors.gather(
#             dim=-2,
#             index=self._cross_product_indices.expand(
#                 stacked_factors.shape[:-2] + self._cross_product_indices.shape
#             ),
#         )
#         # compute product for all 2^m terms,
#         # sum across all terms and hypercells
#         return all_factors_up_to_last.prod(dim=-1).sum(dim=-1).sum(dim=-1)