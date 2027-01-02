#!/usr/bin/env python3
#
# This source code is licensed under the MIT license found in the
# LICENSE file in the root directory of this source tree.

r"""
An implementation of the Thompson sampling acquisition function for function networks.
"""
from typing import Optional

import torch
from botorch.acquisition import AcquisitionFunction
from botorch.acquisition.objective import GenericMCObjective
from botorch.models.model import Model
from botorch.utils.gp_sampling import get_gp_samples
from torch import Tensor
from botorch.acquisition.multi_objective import qExpectedHypervolumeImprovement
from botorch.utils.multi_objective.box_decompositions.non_dominated import (
    NondominatedPartitioning,
)

class ThompsonSamplingFN(AcquisitionFunction):
    def __init__(
        self,
        model: Model,
        objective: Optional[GenericMCObjective] = None,
        ref_point: Tensor = None,
        partition: NondominatedPartitioning = None
    ) -> None:
        r"""The Thompson sampling acquisition function for function networks.

        Args:
            model: A fitted GP network model.
            objective: An objective for the problem.
            
        Returns:
            None.
        """
        super(AcquisitionFunction, self).__init__()
        self.model = model
        self.GP_samples = [None for i in range(model.n_nodes)]
        self.objective = objective
        for i in range(model.n_nodes):
            self.GP_samples[i] = get_gp_samples(
                model=model.node_GPs[i], num_outputs=model.node_GPs[i].num_outputs, n_samples=1
            )
        self.ref_point = ref_point
        self.partition = partition

    def forward(self, X: Tensor) -> Tensor:
        """Evaluate the acquisition value for function network on the candidate set `X`.

        Args:
            X: input tensor of shape `batch_shape x q x d` to evaluate the function network at.
        
        Returns:
            A  `batch_shape`-dim tensor of acquisition values.
        """
        nodes_samples = torch.empty(
            (X.shape[:-1] + torch.Size([sum([self.model.node_GPs[i].num_outputs for i in range(self.model.n_nodes)])])), dtype=torch.double
        )
        print("X: ", X.shape)
        print("node_samples_storage: ", nodes_samples.shape)
        nodes_samples_available = [False for k in range(self.model.n_nodes)]
        for k in self.model.root_nodes:
            if self.model.active_input_indices is not None:
                X_node_k = X[..., self.model.active_input_indices[k]]
            else:
                X_node_k = X
            nodes_samples[..., k:k + self.model.node_GPs[k].num_outputs] = self.GP_samples[k].posterior(X_node_k).mean
            nodes_samples_available[k] = True

        while not all(nodes_samples_available):
            for k in range(self.model.n_nodes):
                parent_nodes = self.model.dag.get_parent_nodes(k)
                if not nodes_samples_available[k] and all(
                    [nodes_samples_available[j] for j in parent_nodes]
                ):
                    print("node_K:",  k)
                    print(self.model.active_input_indices[k])
                    parent_nodes_samples = nodes_samples[..., parent_nodes]
                    X_node_k = X[..., self.model.active_input_indices[k]]
                    print("X_node_K:", X_node_k.shape)
                    print("parent_nodes_samples: ", parent_nodes_samples.shape)
                    X_node_k = torch.cat([X_node_k, parent_nodes_samples], -1)
                    nodes_samples[..., k:k + self.model.node_GPs[k].num_outputs] = (
                        self.GP_samples[k].posterior(X_node_k).mean
                    )
                    nodes_samples_available[k] = True
        output = self.objective(nodes_samples)
        if self.model.node_GPs[-1].num_outputs == 1:
            if output.ndim != 1:
                output = output.squeeze(-1)
            return output
        else:
        # Add Noisy Expected Hypervolume Improvement
            # self.partition.
            return output
