from typing import Callable, List, Optional, Union

import numpy as np
import torch
from math import sqrt
from botorch.models import SingleTaskGP
from botorch.test_functions.synthetic import SyntheticTestFunction
from botorch.utils.gp_sampling import get_gp_samples
from botorch.utils.sampling import draw_sobol_samples
from torch import Tensor
from botorch.test_functions.multi_objective import BraninCurrin
from botorch.test_functions.synthetic import Ackley, EggHolder, HolderTable
# from partial_kgfn.models.multi_gp_network import MultiGaussianProcessNetwork
from botorch.sampling.pathwise.posterior_samplers import draw_matheron_paths
from partial_kgfn.models.dag import DAG


class MultiTest3(SyntheticTestFunction):
    n_nodes = 2
    impose_assumption = False
    node_groups = [[0], [1]]
    parent_nodes = [[], [0]]
    dag = DAG(parent_nodes=parent_nodes)

    
    # # f3 = BraninCurrin()
    # train_X_f1 = draw_sobol_samples(bounds=Tensor([[-5, -5, -5, -5, -5], [5, 5, 5, 5, 5]]), n=32, q=1, batch_shape=torch.Size([])).squeeze(1)
    # # print(train_X_f1.shape)
    # train_Y_1 = f1(train_X_f1).unsqueeze(1)
    # train_X_f2 = torch.cat((draw_sobol_samples(bounds=Tensor([[-15, -15, -15, -15, -15], [15, 15, 15, 15, 15]]), n=32, q=1, batch_shape=torch.Size([])).squeeze(1), train_Y_1.detach().clone()), dim=-1)
    # print(train_X_f2.shape)
    # train_Y_2 = f2(train_X_f2)
    # print(train_Y_2.shape)
    # # train_X_f3 = torch.cat(((10 + 10)*torch.rand(32, 1) - 10, train_Y_2.detach().clone()), dim=-1)
    # # train_Y_3 = f3(train_X_f3)

    # train_X = [train_X_f1.to(torch.double), train_X_f2.to(torch.double)]
    # train_Y = [train_Y_1.to(torch.double), train_Y_2.to(torch.double)]

    # # output = 2
    # active_input_indices = [[0, 1, 2, 3, 4], [5, 6, 7, 8, 9]]

    # model = MultiGaussianProcessNetwork(
    #     train_X=train_X,
    #     train_Y=train_Y,
    #     dag=dag,
    #     output=2,
    #     active_input_indices=active_input_indices,
    #     node_groups = None,
    #     node_dims = None,
    #     train_Yvar= None,
    #     node_GPs= None,
    #     problem= None,
    #     noisy=False
    # )
    # function0 = get_gp_samples(model=model.node_GPs[0], num_outputs=1, n_samples=1)
    # function1 = get_gp_samples(model=model.node_GPs[1], num_outputs=2, n_samples=1)
    # function2 = draw_matheron_paths(model=model.node_GPs[2], sample_shape=torch.Size([10, 3]))
    # function2 = get_gp_samples(model=model.node_GPs[2], num_outputs=2, n_samples=1)

    def __init__(self, node_costs: List[Union[float, int]], **kwargs) -> None:
        """Initialize the function network.

        Args:
            node_costs: cost of evaluating each of the nodes in the function network.

        Returns:
            None

        """
        self.dim = 3 # input dimensions of the model
        self.node_dims = [2, 2] # input dimensions of each node
        self._bounds = [(-100, 100), (-100, 100), (0, 1)]
        self.ref_point = Tensor([-14, -325]).to(torch.double)
        self.parent_bounds = [
            None,
            torch.Tensor([[0, 1]]),
            # torch.Tensor([[-1000, 1000]]),
        ]
        self.optimizers = tuple((0.4509, 0.4549, -1.0000))
        self.active_input_indices = [[0, 1], [2]]
        self.node_costs = node_costs
        super().__init__(**kwargs)
        self.f0 = lambda X: .5 + (torch.sin(X[..., 0].unsqueeze(1)**2 - X[..., 1].unsqueeze(1)**2) - .5) / (1 + .001*(X[..., 0].unsqueeze(1)**2 + X[..., 1].unsqueeze(1)**2))**2
        self.f1 = BraninCurrin(negate=True)

        # self.parent_bounds = None
        

    def evaluate_true(self, X: Tensor) -> None:
        return None

    def evaluate(
        self,
        X: Tensor,
        idx: Optional[int] = None,
    ) -> Tensor:
        """Evaluate the function network.

        Args:
            X: input tensor to evaluate the function network at.
            idx: index of the node to evaluate. If None, evaluate all nodes.

        Returns:
            A tensor of shape `X.shape[:-1] + torch.Size([self.n_nodes])` if `idx` is None,
            or a tensor of shape `X.shape[:-1] + torch.Size([1])` otherwise.
        """
        input_shape = X.shape

        if idx is None:
            if input_shape[-1] != self.dim:
                raise ValueError(
                    f"Mismatch dimension: Full eval dimension is {self.dim}, "
                    f"got {input_shape[-1]}"
                )
        else:
            if idx not in self.node_groups:
                raise ValueError(f"Invalid node index {idx}")
            else:
                if idx == [0]:
                    if input_shape[-1] != self.node_dims[0]:
                        raise ValueError(
                            f"Mismatch dimension: Node {idx} input dimension is "
                            f"{self.node_dims[0]}, got {input_shape[-1]}"
                        )
                elif idx == [1]:
                    if input_shape[-1] != self.node_dims[1]:
                        raise ValueError(
                            f"Mismatch dimension: Node {idx} input dimension is "
                            f"{self.node_dims[1]}, got {input_shape[-1]}"
                        )
                elif idx == [2]:
                    if input_shape[-1] != self.node_dims[2]:
                        raise ValueError(
                            f"Mismatch dimension: Node {idx} input dimension is "
                            f"{self.node_dims[2]}, got {input_shape[-1]}"
                        )

        def f_0(X):
            return self.f0(X)

        def f_1(X):
            return self.f1(X)

        # def f_2(X):
        #     return self.function2(X)

        if idx is None:
            output = torch.empty(input_shape[:-1] + torch.Size([self.n_nodes+1])).to(torch.double)
            output[..., [0]] = f_0(X[..., self.active_input_indices[0]]).to(torch.double)
            output[..., [1, 2]] = f_1(torch.cat((X[..., self.active_input_indices[1]], output[..., [0]]), dim=-1)).to(torch.double)
            # output[..., [2, 3]] = f_2(torch.cat((X[..., [11]], output[..., [1]]), dim=-1))
        elif idx == [0]:
            output = f_0(X)
        elif idx == [1]:
            output = f_1(X)
        # elif idx == [2]:
        #     output = f_2(X)

        return output
