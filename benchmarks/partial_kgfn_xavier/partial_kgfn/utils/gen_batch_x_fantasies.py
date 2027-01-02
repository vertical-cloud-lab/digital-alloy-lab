#!/usr/bin/env python3
#
# This source code is licensed under the MIT license found in the
# LICENSE file in the root directory of this source tree.

r"""
Generate batch of X_fantasies candidate for knowledge gradient discrete-type acquisition functions
"""
from typing import Callable, List, Optional, Union

import torch
from botorch.acquisition import AcquisitionFunction
from botorch.acquisition.objective import GenericMCObjective
from botorch.models.model import Model
from botorch.utils.gp_sampling import get_gp_samples
from botorch.sampling.pathwise.posterior_samplers import draw_matheron_paths
from botorch.utils.transforms import t_batch_mode_transform
from torch import Tensor
from botorch.models.multitask import MultiTaskGP

from itertools import product

from botorch.acquisition.multi_objective.monte_carlo import MultiObjectiveMCAcquisitionFunction
from botorch.acquisition.objective import PosteriorTransform
from botorch.models.model import Model
from botorch.utils.multi_objective.box_decompositions.non_dominated import (
    NondominatedPartitioning,
)

from partial_kgfn.utils.multi_qEHVI import Multi_qExpectedHypervolumeImprovement

class GenbatchXFantasiesFN(AcquisitionFunction):
    def __init__(
        self,
        model: Model,
        num_samples: Optional[int] = 5,
        objective: Optional[GenericMCObjective] = None,
        ref_point: Tensor = None
    ) -> None:
        r"""Thompson Sampling Acquisition Function.

        Args:
            model: A model class approximating a function network
            num_samples: number of sampled functions at each node from its posterior distributions.
        """
        super(AcquisitionFunction, self).__init__()
        self.model = model
        self.GP_samples = [None for i in range(model.n_nodes)]
        self.objective = objective
        self.num_samples = num_samples
        for i in range(model.n_nodes):
            # print(type(model.node_GPs[i]))
            # if isinstance(model.node_GPs[i], MultiTaskGP):
            #     print("Here making a smapler with get_gp_samples")
            #     self.GP_samples[i] = draw_matheron_paths(model=model.node_GPs[i], sample_shape=torch.Size([num_samples]))
            # else:
            self.GP_samples[i] = get_gp_samples(
                model=model.node_GPs[i], num_outputs=model.node_GPs[i].num_outputs, n_samples=num_samples
            )
        self.ref_point = torch.zeros((self.model.node_GPs[-1].train_targets.shape[0],)) if ref_point == None else ref_point
        self.partition = NondominatedPartitioning(self.ref_point, self.model.node_GPs[-1].train_targets.transpose(0, 1))
        self.qehvi = Multi_qExpectedHypervolumeImprovement(self.model, self.ref_point, self.partition)

    @t_batch_mode_transform()
    def forward(self, X: Tensor) -> Tensor:
        """Sample from the posterior.

        Args:
            X: input tensor "batch x q x d" to evaluate the function network at.
        Returns:
            A tensor "batch"-dim of final node function values
        """
        # print("X: ", X.shape)
        nodes_samples = torch.empty(
            (
                torch.Size([self.num_samples])
                + X.shape[:-1]
                + torch.Size([sum([self.model.node_GPs[i].num_outputs for i in range(self.model.n_nodes)])])
            ),
            dtype=torch.double,
        )
        # print("Node_samples: ", nodes_samples.shape)
        nodes_samples_available = [False for _ in range(self.model.n_nodes)]
        for k in self.model.root_nodes:
            if self.model.active_input_indices is not None:
                X_node_k = X[..., self.model.active_input_indices[k]]
            else:
                X_node_k = X
            nodes_samples[..., [k]] = torch.cat(
                [
                    self.GP_samples[k]
                    .posterior(X_node_k[[i], ...])
                    .mean.transpose(1, -1)
                    for i in range(X_node_k.shape[0])
                ],
                dim=1,
            ).unsqueeze(-1)
            nodes_samples_available[k] = True

        while not all(nodes_samples_available):
            for k in range(self.model.n_nodes):
                parent_nodes = self.model.dag.get_parent_nodes(k)
                if not nodes_samples_available[k] and all(
                    [nodes_samples_available[j] for j in parent_nodes]
                ):
                    parent_nodes_samples = nodes_samples[..., parent_nodes] # get the samples generated from the parent nodes
                    X_node_k = X[..., self.model.active_input_indices[k]].unsqueeze(0) # get the samples from the original input vector
                    repeat_size = (self.num_samples,) + torch.Size(
                        [1] * len(X_node_k.shape[1:])
                    ) 
                    # print("Repeat_size: ", repeat_size)
                    X_node_k = X_node_k.repeat(repeat_size) # make as many repeats as needed of the input vector
                    X_node_k = torch.cat([X_node_k, parent_nodes_samples], -1) # create the input vector for the GP
                    # print("GP we are on: ", k)
                    # print("X_node_k: ", X_node_k.shape)
                    if self.model.node_GPs[k].num_outputs == 1:  
                        nodes_samples[..., [k]] = torch.cat(
                            [
                                self.GP_samples[k]
                                .posterior(X_node_k[:, i, ...])
                                .mean.transpose(1, -1)
                                for i in range(X_node_k.shape[1])
                            ],
                            dim=1,
                        ).unsqueeze(-1)
                        # print("Node 1 shape: ", nodes_samples[..., [k]].shape)
                    else:
                        temp = [
                                self.GP_samples[k]
                                .posterior(X_node_k[:, i, ...])
                                .mean  #.transpose(1, -1)
                                for i in range(X_node_k.shape[1])
                            ]
                        # for x in temp:
                        #     print("Shape of the multioutput mean: ", x.shape)
                        nodes_samples[..., [k, k+1]] = torch.cat(
                            temp,
                            dim=1,
                        ).unsqueeze(1)
                    #     # print("X_node_k: ", X_node_k.shape)
                    #     # print("mean of posterior: ", self.GP_samples[k]
                    #     #         .posterior(X_node_k[:, 0, ...])
                    #     #         .mean.shape)
                    #     temp = torch.cat(
                    #         [                                                 Testing for MultiTaskGP which we might consider in the future when we do not have all the tests
                    #             self.GP_samples[k]                            If we do have all the tests it is better to just assume independent GPs
                    #             .posterior(X_node_k[:, i, ...])
                    #             .mean.transpose(1, -1)
                    #             for i in range(X_node_k.shape[1])
                    #         ],
                    #         dim=1,
                    #     )
                    #     # print("temp: ", temp.shape)
                    #     nodes_samples[..., [k, k+1]] = temp
                    nodes_samples_available[k] = True
        if self.model.node_GPs[-1].num_outputs != 1:
            output = nodes_samples[..., -2:]
            vals = torch.cat([self.qehvi(output[i, ...]).unsqueeze(0) for i in range(output.shape[0])], dim=0)
            # print(vals)
            # print("vals shape: ", vals.shape)
            vals = torch.mean(vals.unsqueeze(0), dim=1)
            # print(vals.shape)
            return vals
        else:
            output = self.objective(nodes_samples)
            # print("Output shape: ", output.shape)
            if output.ndim != 1:
                output = output.squeeze(-1)
            output, _ = torch.max(output, dim=-1)
            output = torch.mean(output, dim=0)
            print("Final output shape:", output.shape)
            return output