#! /usr/bin/env python3

r"""
Gaussian Process Network.
Modified from https://github.com/RaulAstudillo06/BOFN/blob/main/bofn/models/gp_network.py 
"""

from __future__ import annotations

from typing import Any, List, Optional, Tuple

import torch
from botorch import fit_gpytorch_model
from botorch.acquisition.objective import PosteriorTransform
from botorch.logging import logger
from botorch.models import FixedNoiseGP, SingleTaskGP
from botorch.models.model import Model
from botorch.models.transforms import Standardize
from botorch.models.transforms.input import Normalize
from botorch.posteriors import TorchPosterior
from botorch.sampling import MCSampler
from botorch.test_functions import SyntheticTestFunction
from botorch.models import ModelListGP
from torch import Tensor
from botorch.fit import fit_fully_bayesian_model_nuts
import copy
# from botorch.models.transforms.outcome import StratifiedStandardize
from botorch.utils.multi_objective.box_decompositions.non_dominated import (
    NondominatedPartitioning,
)
from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
from partial_kgfn.models.dag import DAG
from partial_kgfn.test_functions.manufacter_gp import ManufacturingGPNetwork

tkwargs = {
    "dtype": torch.double,
    "device": torch.device("cpu"),
}


class MultiGaussianProcessNetworkSaasBO(Model):
    r"""A model class represented by a function network of Gaussian processes."""

    is_fully_bayesian = True

    def __init__(
        self,
        train_X: List[Tensor],
        train_Y: List[Tensor],
        dag: DAG,
        output_dim: int,
        active_input_indices: List[List[int]],
        node_groups: Optional[List[List[int]]] = None,
        node_dims: Optional[List[List[int]]] = None,
        train_Yvar: Optional[List[Tensor]] = None,
        node_GPs: Optional[List[Model]] = None,
        problem: Optional[SyntheticTestFunction] = None,
        noisy: Optional[bool] = False,
        num_samples: int = 128,
        thinning: int = 16
    ) -> None:
        r"""Initiate a Gaussian process network model.

        Args:
            train_X: A length-`n_nodes` list of training input data, where the `k`-th
                element is the training input for node `k`.
            train_Y: A length-`n_nodes` list of training output data, where the `k`-th
                element is the training output for node `k`.
            dag: An class object of directed acyclic graph (DAG) representing a
                function network.
            output: the label for the output node.
            active_input_indices: A length-`n-nodes` list of active input indices, where
                the `k`-th element is the indices of active inputs of `X` for node `k`.
            node_groups: A list of list of integers representing groups of nodes in function networks. 
                Nodes in the same group must have same types of inputs and must be evaluated simultaneously.
            node_dims: A list of integers representing inputs' dimension of each node
            train_Yvar: A length-`n_nodes` list of training output variance, where the
                `k`-th element is the trainint output for node `k` (Optional).
            node_GPs: A length-`n-nodes` list of GPs representing the function nodes
                in the function network (Optional).
            problem: A problem class representing the test case being considered

        Returns:
            None
        """
        self.train_X = train_X
        self.train_Y = train_Y
        self.dag = dag
        self.n_nodes = dag.get_n_nodes()
        self.node_dims = node_dims
        self.root_nodes = dag.get_root_nodes()
        self.active_input_indices = active_input_indices
        self.noisy = noisy
        self.output_dim = output_dim
        self.num_mcmc = int(num_samples / thinning)        
        
        if node_groups is None:
            self.node_groups = [[x] for x in range(self.n_nodes)]
        else:
            self.node_groups = node_groups
        if train_Yvar is not None:
            self.train_Yvar = train_Yvar
        else:
            self.train_Yvar = [
                torch.ones_like(self.train_Y[k]) * 1e-6 for k in range(self.n_nodes)
            ]  
        if isinstance(problem, ManufacturingGPNetwork):
            self.modify_prior = True
        else:
            self.modify_prior = False
        if node_GPs is not None:
            self.node_GPs = node_GPs
        else:
            self.node_GPs = [None for k in range(self.n_nodes)]

            for k in range(self.n_nodes):
                self.node_GPs[k] = initialize_GP_saasbo(train_X=self.train_X[k],
                    train_Y=self.train_Y[k],
                    train_Yvar=self.train_Yvar[k],
                    modified_prior=self.modify_prior,
                    noisy=self.noisy,
                    num_samples=num_samples,
                    thinning=thinning
                    )

        # self.create_baseline_X()

    @property
    def num_outputs(self) -> int:
        r"""The number of outputs of the model.

        Although the number of nodes in the network can be more than one, the number of
        outputs, i.e. the dimension of the objective is set to one.
        """
        return self.output_dim

    @property
    def num_nodes(self) -> int:
        r"""The number of nodes in the function network."""
        return self.n_nodes

    @property
    def batch_shape(self) -> torch.Size:
        """compute the batch shape of the GaussianProcessNetwork model."""
        # gp_batch_shapes = [gp.batch_shape for gp in self.node_GPs]
        # idx = torch.argmax(torch.Tensor([len(shape) for shape in gp_batch_shapes]))
        # gp_batch_shape = gp_batch_shapes[idx]
        gp_batch_shape = torch.broadcast_shapes(
            *[gp.batch_shape for gp in self.node_GPs]
        )
        return gp_batch_shape

    def posterior(
        self,
        X: Tensor,
        observation_noise: bool = False,
        posterior_transform: Optional[PosteriorTransform] = None,
    ) -> MultivariateNormalNetwork:
        r"""Computes the posterior over model outputs at the provided points.

        Args:
            X: A `(batch_shape) x q x d`-dim Tensor, where `d` is the dimension
                of the feature space and `q` is the number of points considered
                jointly.
            observation_noise: If True, add the observation noise from the
                likelihood to the posterior. If a Tensor, use it directly as the
                observation noise (must be of shape `(batch_shape) x q`).
            TODO: implement posterior_transform

        Returns:
            A `GPyTorchPosterior` object, representing a batch of `b` joint
            distributions over `q` points. Includes observation noise if
            specified.
        """
        return MultivariateNormalNetwork(
            self.node_GPs, self.dag, X, self.num_mcmc, self.active_input_indices, 
        )

    # def forward(self, X: Tensor) -> MultivariateNormalNetwork:
    #     return MultivariateNormalNetwork(
    #         node_GPs=self.node_GPs,
    #         dag=self.dag,
    #         X=X,
    #         indices_X=self.active_input_indices,
    #     )

    def condition_on_observations(
        self,
        X: List[Tensor],
        Y: List[Optional[Tensor]],
        Yvar: Optional[Optional[List[Tensor]]] = None,
        **kwargs: Any,
    ) -> Model:
        r"""Condition the model on new observations.

        Args:
            X: A length-`n_nodes` list of tensors containing new designs at each node to be
                conditioned on. For the node NOT to be updated, X at the index will be None.
            Y: A length-`n_nodes`list of tensors containing new outputs corresponding to new
                designs at each node to be conditioned on. For the node NOT to be updated,
                Y at the index will be None.
            Yvar: A length-`n_nodes` list of tensors containing variance of new outputs
                corresponding to new designs at each node to be conditioned on
            Note that: evaluation_mask can be extracted by locating all indices with None values.
            TODO: deal with kwargs

        Returns:
            An updated network `Model` object of the same type, representing the original model
            conditioned on the new observations.
        """
        fantasy_models = [None] * self.n_nodes

        for k in range(self.n_nodes):
            if Y[k] is not None:
                if Yvar is not None and Yvar[k] is None:
                    raise ValueError(f"Yvar for node {k} must be provided.")

                Yvar_node_k = (
                    Yvar[k]
                    if Yvar is not None
                    else torch.ones(Y[k].shape[1:]).to(Y[k]) * 1e-6  
                )
                fantasy_model = self.node_GPs[k].condition_on_observations(
                    X=self.node_GPs[k].transform_inputs(X[k]),
                    Y=Y[k],
                    noise=Yvar_node_k,
                )
                fantasy_models[k] = fantasy_model

            else:
                fantasy_models[k] = self.node_GPs[k]

        return MultiGaussianProcessNetworkSaasBO(
            dag=self.dag,
            train_X=self.train_X,
            train_Y=self.train_Y,
            output_dim=self.output_dim,
            train_Yvar=self.train_Yvar,
            active_input_indices=self.active_input_indices,
            node_GPs=fantasy_models,
        )
        # note that we do not update the train_X and train_Y here,
        # since we do not need to access them in the fantasy model.
        # TODO: clean up `train_X` and `train_Y` in the GaussianProcessNetwork model.

    def fantasize(
        self,
        X: List[Tensor],
        samplers: List[MCSampler],
        evaluation_mask: Tensor,
        **kwargs: Any,
    ) -> Model:
        r"""Construct the fantasy model.

        Args:
            X: A list of length `node_update` Tensors, where `node_update` is the number of
                function nodes in a network to be fantasized, i.e. the number of ones
                in evaluat\ion_mask. Each of which has dimension `n_data_node x d_node`,
                where `n_data_node` is a number of data points to be fantasized and `d_node`
                is the dimension of the feature space at a particular node.
            samplers: A list of MC samplers of legnth `node_update`.
            evaluation_mask: A binary list of length `n_node` where 1 means that a node is selected
                to be fantasized.
            TODO: deal with kwargs in the fantasize() function.

        Returns:
            An updated GP network.
        """
        if len(X) != sum(evaluation_mask):
            raise ValueError(
                f"Length of X does not math the number of nodes to be fantasized"
            )

        X_for_condition = [None] * self.n_nodes
        Y_for_condition = [None] * self.n_nodes
        list_idx = 0
        for k in range(self.n_nodes):
            if evaluation_mask[k] == 0:
                continue

            X_node_k = X[list_idx]
            X_for_condition[k] = X_node_k
            posterior_X_node_k = self.node_GPs[k].posterior(X_node_k)
            Y_node_k = samplers[list_idx](posterior_X_node_k)
            Y_for_condition[k] = Y_node_k
            list_idx = list_idx + 1

        fantasy_models = self.condition_on_observations(
            X=X_for_condition, Y=Y_for_condition
        )
        # print("fantasy models batch Shape", fantasy_models.batch_shape)
        return fantasy_models

    def create_baseline_X(self):
        r"""Compute the baseline input for the function network.

        Args:
            train_X: A length-`n_nodes` list of training input data, where the `k`-th
                element is the training input for node `k`."""
        parts = []
        for k in range(self.n_nodes):
            X = self.node_GPs[k].train_inputs[0]
            print("X shape: ", X.shape)
            if X.ndim == 3:          # batched multi-output node: copies are identical
                X = X[0]
            parts.append(X[..., -len(self.active_input_indices[k]):])
        self.baseline_X = torch.cat(parts, dim=-1)


class MultivariateNormalNetwork(TorchPosterior):
    r"""Posterior of the Gaussian process network."""

    def __init__(
        self,
        node_GPs: List[Model],
        dag: DAG,
        X: Tensor,
        num_mcmc: int,
        indices_X: List[List[int]] = None,
    ) -> None:
        r"""Initiate the posterior for a Gaussian process network.

        Args:
            node_GPs: A length-`n-nodes` list of GPs representing the function nodes
                in the function network.
            dag: A class object of directed acyclic graph (DAG) representing a
                function network.
            X: A `(batch_shape) x q x d`-dim Tensor, where `d` is the dimension
                of the feature space and `q` is the number of points considered
                jointly.
            indices_X: A length-`n-nodes` list of active input indices, where
                the `k`-th element is the indices of active inputs of `X` for node `k`.

        Returns:
            None
        """
        self.node_GPs = node_GPs
        self.dag = dag
        self.n_nodes = dag.get_n_nodes()
        self.root_nodes = dag.get_root_nodes()
        self.num_mcmc = num_mcmc
        self.X = X
        self.active_input_indices = indices_X

    @property
    def device(self) -> torch.device:
        r"""The torch device of the posterior."""
        return tkwargs["device"]

    @property
    def dtype(self) -> torch.dtype:
        r"""The torch dtype of the posterior."""
        return tkwargs["dtype"]

    @property
    def event_shape(self) -> torch.Size:
        r"""The event shape (i.e. the shape of a single sample) of the posterior."""
        n_outputs = sum(len(gp.models) for gp in self.node_GPs)
        shape = [self.X.shape[-2], n_outputs]
        shape = torch.Size(shape)
        return self.batch_shape + shape

    @property
    def batch_shape(self) -> torch.Size:
        """compute the batch shape of the GaussianProcessNetwork posterior."""
        # gp_batch_shapes = [gp.batch_shape for gp in self.node_GPs]
        # idx = torch.argmax(torch.Tensor([len(shape) for shape in gp_batch_shapes]))
        # gp_batch_shape = gp_batch_shapes[idx]
        gp_batch_shape = torch.broadcast_shapes(
            *[gp.batch_shape for gp in self.node_GPs]
        )
        X_batch_shape = self.X.shape[:-2] + torch.Size([1])
        return torch.broadcast_shapes(gp_batch_shape, X_batch_shape)

    # @property
    # def batch_shape(self) -> torch.Size:
    #     X_batch_shape = self.X.shape[:-2]
    #     # SAAS GPs add one MCMC batch dim, placed after the X batch dims
    #     mcmc_shapes = [gp.batch_shape for gp in self.node_GPs if len(gp.batch_shape) > 0]
    #     if mcmc_shapes:
    #         mcmc = torch.broadcast_shapes(*mcmc_shapes)  # e.g. [16]; check all nodes agree
    #         return X_batch_shape + mcmc
    #     return X_batch_shape

    # base_sample_shape now returns torch.Size([n_f, q, n_nodes])
    @property
    def base_sample_shape(self) -> torch.Size:
        """Compute the base sample shape of the GaussianProcessNetwork posterior."""
        return self.event_shape

    # _extended_shape return torch.Size([n_SAA, n_f, q, n_nodes])
    def _extended_shape(self, sample_shape: torch.Size = torch.Size()) -> torch.Size:
        return sample_shape + self.base_sample_shape

    @property
    def batch_range(self) -> Tuple[int, int]:
        r"""The t-batch range.

        This is used in samplers to identify the t-batch component of the
        `base_sample_shape`. The base samples are expanded over the t-batches to
        provide consistency in the acquisition values, i.e., to ensure that a
        candidate produces same value regardless of its position on the t-batch.
        """
        return (0, -2)

    def rsample(self):
        return None  # TODO

    def rsample_from_base_samples(
        self,
        sample_shape: torch.Size(),
        base_samples: Tensor,
    ) -> Tensor:
        """Sample from the posterior.

        Args:
            sample_shape: A `torch.Size` object specifying the sample shape.
            base_samples: A Tensor of `N(0, I)` base samples of shape
                `sample_shape x base_sample_shape`, typically obtained from
                an `MCSampler`. This is used for deterministic optimization.

        Returns:
            A `sample_shape x self.event_shape`-dim tensor of samples drawn from the posterior.
        """
        # print("Base Samples:", base_samples.shape)
        # print("Sample Shape:", sample_shape)
        # print("X Shape:", self.X.shape)
        node_num_outputs = [sum([m.num_outputs for m in self.node_GPs[i].models]) for i in range(self.n_nodes)]
        nodes_samples = torch.empty(
            base_samples.shape[:-1] + torch.Size([sum(node_num_outputs)])
        )  # sample_shape x batch_shape x MCMC x q x m
        nodes_samples = nodes_samples.to(self.device).to(self.dtype)
        
        batch_shape = base_samples.shape[len(sample_shape) : -2]
        
        if len(batch_shape) > 0:
            # self.X = self.X.unsqueeze(1)
            self.X = torch.broadcast_to(self.X, batch_shape[:-1] + self.X.shape[-2:])
            # self.X = self.X[(None,) * len(batch_shape)]
            # print(self.X.shape)
            # self.X = self.X.repeat(*list(batch_shape), 1, 1)

        starts = [sum(node_num_outputs[:i]) for i in range(self.n_nodes)]

        for idx in range(self.num_mcmc):
            nodes_samples_available = [False for k in range(self.n_nodes)]
            for k in self.root_nodes:
                col = starts[k]
                if self.active_input_indices is not None:
                    X_node_k = self.X[..., self.active_input_indices[k]]
                else:
                    X_node_k = self.X  # batch_shape x q x d
                model_i = [self.get_subsaas_model(m, idx) for m in self.node_GPs[k].models]
                multivariate_normal_at_node_k = [mi.posterior(X_node_k) for mi in model_i]
                # two cases:
                # case 1: node_GP has no fantasy dimension (i.e., input is q x d), then X_node_k is shape nf x q x d, posterior is nf x q x 1
                # case 2: node_GP has fantasy dimension (i.e., input is n_f x q x d), then X_node_k is shape nf x q x d, posterior is nf x q x 1
                data = torch.concatenate([mn_a_nk.rsample(
                    sample_shape, base_samples[..., idx:idx+1, :, col:col+j]  # sample_shape x n_f x q x 1
                )[..., 0, :, :] for j, mn_a_nk in enumerate(multivariate_normal_at_node_k)], dim=-1)
                nodes_samples[..., idx, :, col:col+node_num_outputs[k]] = data
                # base_sample: sample_shape x batch_shape x q x m
                # left: sample_shape x batch_shape x q
                # right: sample_shape x batch_shape x q
                nodes_samples_available[k] = True

            while not all(nodes_samples_available):
                for k in range(self.n_nodes):
                    parent_nodes = self.dag.get_parent_nodes(k)
                    if not nodes_samples_available[k] and all(
                        [nodes_samples_available[j] for j in parent_nodes]
                    ):
                        col = starts[k]
                        # parent_nodes_samples = nodes_samples[
                        #     ..., idx, :, parent_nodes
                        # ]  # n_SAA x nf x q x n_parents TODO: adjust for multioutput parent nodes

                        parent_cols = [c for p in parent_nodes for c in range(starts[p], starts[p] + node_num_outputs[p])]
                        parent_nodes_samples = nodes_samples[..., idx, :, parent_cols]
                        
                        X_node_k = self.X[
                            ..., self.active_input_indices[k]
                        ]  # n_f x q x d_k_active

                        aux_shape = [sample_shape[0]] + [1] * X_node_k.ndim  # n_SAA x 1 x 1 x 1
                        X_node_k = X_node_k.unsqueeze(0).repeat(*aux_shape)  

                        X_node_k = torch.cat(
                            [X_node_k, parent_nodes_samples], -1
                        )  

                        model_i = [self.get_subsaas_model(m, idx) for m in self.node_GPs[k].models]
                        multivariate_normal_at_node_k = [mi.posterior(X_node_k) for mi in model_i]
                        nodes_samples[..., idx, :, col:col + node_num_outputs[k]] = torch.concatenate([mn_a_nk.rsample(
                            sample_shape=torch.Size([1]),
                            base_samples=base_samples[..., idx:idx+1, :, col:col+j].unsqueeze(dim=0),
                            # base_samples=base_samples[..., [k]],
                        )[0, ..., 0, :, :] for j, mn_a_nk in enumerate(multivariate_normal_at_node_k)], -1)
                        nodes_samples_available[k] = True
        # print("Final nodes_samples shape:", nodes_samples.shape)
        # print("Event Shape:", self.event_shape)
        return nodes_samples

    def get_subsaas_model(self, model, idx): # Possible TODO: cache the copies so optimize_acqf works much better
        """A copy of a fitted SAAS GP whose batch element c holds draw idx[c]."""
        idx = torch.tensor([idx], dtype=torch.long).reshape(-1)
        ls = model.covar_module.base_kernel.lengthscale.detach()           # M x 1 x d
        draws = {
            "mean": model.mean_module.constant.detach().reshape(-1)[idx],
            "lengthscale": ls.squeeze(-2)[idx],
            "outputscale": model.covar_module.outputscale.detach()[idx],
            "noise": model.likelihood.noise.detach().reshape(len(ls), -1)[idx, 0],
        }
        new = copy.deepcopy(model)
        new.train()                    # clears mean_module, covar_module and likelihood
        new.load_mcmc_samples(draws)   # rebuilds them with batch shape len(idx)
        new.eval()
        return new


def fit_gp_network_saasbo(model: MultiGaussianProcessNetworkSaasBO, idx: Optional[int] = None) -> None:
    r"""Fit GP network model.

    Args:
        model: A GaussianProcessNetwork object.
        idx: The index of the node GP to be fixed. If None, all node GPs will be refitted.

    Returns:
        None.
    """
    if idx is None:
        for k in range(model.n_nodes):
            fit_fully_bayesian_model_nuts(model.node_GPs[k])
    else:
        fit_fully_bayesian_model_nuts(model.node_GPs[idx])


def initialize_GP_saasbo(
    train_X, train_Y, modified_prior: bool, train_Yvar=None, noisy=False, num_samples=128, thinning=16
) -> Model:
    r"""Initialize a GP model.

    Args:
        train_X: A `batch_shape x n x d` tensor of training inputs.
        train_Y: A `batch_shape x n x m` tensor of training targets.
        train_Yvar: Optional `batch_shape x n x m` tensor of training noise variances.

    Returns:
        A GP model
    """
    dim, batch_shape = train_X.shape[-1], train_X.shape[:-2]
    output_dim = train_Y.shape[-1]

    if train_Yvar is None:
        train_Yvar = torch.ones_like(train_Y) * 1e-6  
    if not noisy:
        models = [] 
        for k in range(output_dim):
            m = SaasFullyBayesianSingleTaskGP(
            train_X=train_X,
            train_Y=train_Y[..., k:k+1],
            train_Yvar=train_Yvar[..., k:k+1],
            outcome_transform=Standardize(m=1, batch_shape=batch_shape),
            input_transform=Normalize(d=dim),
            )
            fit_fully_bayesian_model_nuts(m, num_samples=num_samples, thinning=thinning)
            models.append(m)

        model = ModelListGP(*models)

        if modified_prior:
            model.covar_module.base_kernel.lengthscale_prior.concentration = (
                torch.Tensor([5]).to(torch.double)
            )
            model.covar_module.base_kernel.lengthscale_prior.rate = torch.Tensor(
                [2]
            ).to(torch.double)
    else:
        logger.info(f"Consider noisy observations: SingleTaskGP is used.")
        model = SingleTaskGP(
            train_X=train_X,
            train_Y=train_Y,
            outcome_transform=Standardize(m=output_dim, batch_shape=batch_shape),
            input_transform=Normalize(d=dim),
        )
        if modified_prior:
            model.covar_module.base_kernel.lengthscale_prior.concentration = (
                torch.Tensor([5]).to(torch.double)
            )
            model.covar_module.base_kernel.lengthscale_prior.rate = torch.Tensor(
                [2]
            ).to(torch.double)
    return model

