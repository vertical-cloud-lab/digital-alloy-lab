"""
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
from botorch.acquisition import ExpectedImprovement
from botorch.acquisition import PosteriorMean as GPPosteriorMean
from botorch.acquisition import qExpectedImprovement
from botorch.acquisition import qKnowledgeGradient as vanillaKG
from botorch.acquisition import qSimpleRegret
from botorch.acquisition.objective import GenericMCObjective, MCAcquisitionObjective
from botorch.acquisition.multi_objective.objective import GenericMCMultiOutputObjective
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
from botorch.acquisition.multi_objective.monte_carlo import qExpectedHypervolumeImprovement, qNoisyExpectedHypervolumeImprovement
# from botorch.acquisition.multi_objective.logei import qLogNoisyExpectedHypervolumeImprovement
from botorch.utils.multi_objective.box_decompositions.non_dominated import (
    NondominatedPartitioning,
)
from botorch.acquisition.objective import ScalarizedPosteriorTransform

from partial_kgfn.models.decoupled_gp_network import (
    GaussianProcessNetwork,
    fit_gp_network,
    initialize_GP,
)
from partial_kgfn.optim.discrete_kgfn_optim import (
    optimize_discrete_acqf_for_function_network,
)
from partial_kgfn.models.saasbo_multi_gp_network import initialize_GP_saasbo
from partial_kgfn.utils.construct_obs_set import construct_obs_set
from partial_kgfn.utils.EIFN_optimize_acqf import optimize_acqf_and_get_suggested_point
from partial_kgfn.utils.gen_batch_x_fantasies import GenbatchXFantasiesFN
from partial_kgfn.utils.posterior_mean import PosteriorMean
from partial_kgfn.models.multi_gp_network import MultiGaussianProcessNetwork
from partial_kgfn.models.saasbo_multi_gp_network import MultiGaussianProcessNetworkSaasBO
from partial_kgfn.test_functions.multi_test_problem import MultiTest
from partial_kgfn.test_functions.multi_test_problem_2 import MultiTest2
from partial_kgfn.test_functions.multi_test_problem_3 import MultiTest3
from partial_kgfn.test_functions.flaime_surrogate import FiveNodeMOFunctionNetwork

tkwargs = {
    "dtype": torch.double,
    "device": torch.device("cpu"),
}

def run_trial(
    problem_name: str,
    problem: SyntheticTestFunction,
    trial: int,
    metrics: List[str],
    n_init_evals: int,
    budget: Union[float, int],
    options: Optional[Dict] = None,
    force_restart: Optional[bool] = False,
    impose_assump: Optional[bool] = True,
    noisy: Optional[bool] = False,
    saasbo: bool = False
) -> None:
    results_dir = f"./flaime_results/{problem_name}_{'_'.join(str(x) for x in problem.node_costs)}/"
    os.makedirs(results_dir, exist_ok=True)
    objective = GenericMCMultiOutputObjective(lambda Y: Y[..., -2:])


    if os.path.exists(results_dir + f"trial_{trial}.pt") and not force_restart:
        logger.info(
            f"============================Resume Experiment=================================\n"
            f"Experiment: {problem_name}_{'_'.join(str(x) for x in problem.node_costs)}\n"
            f"Trial: {trial}"
        )
        res = torch.load(results_dir + f"trial_{trial}.pt",weights_only=False)
        # reset the random seed
        torch.set_rng_state(res["random_states"]["torch"])
        np.random.set_state(res["random_states"]["numpy"])
        random.setstate(res["random_states"]["random"])
        # Get data
        train_X = res["train_X"]
        train_Y = res["train_Y"]
        best_obs_vals = res["best_obs_vals"]
        best_obs_val = best_obs_vals[-1]
        best_post_means = res["best_post_means"]
        best_design_post_mean = res["best_design_post_mean"]
        obj_at_best_designs = res["obj_at_best_designs"]
        best_post_mean = best_post_means[-1]
        runtimes = res["runtimes"]
        cumulative_costs = res["cumulative_costs"]
        node_indices = res["node_selected"]
        acqf_vals = res["acqf_val_list"]
        node_inputs = res["node_input_selected"]
        node_evals = res["node_eval_val"]
        node_candidates = res["node_candidates"]
        total_cost = cumulative_costs[-1]
        count = res["node_eval_counts"]
        network_output_at_X = res[
            "network_output_at_X"
        ]  # comment this out for old results as we did not store this
        modified_prior = False
        if saasbo:
            model = MultiGaussianProcessNetworkSaasBO(
                        train_X=train_X,
                        train_Y=train_Y,
                        dag=problem.dag,
                        active_input_indices=problem.active_input_indices,
                        output_dim=2,
                        node_groups=problem.node_groups,
                        problem=problem,
                        noisy=noisy,
                    )
        else:
            model = MultiGaussianProcessNetwork(
                train_X=train_X,
                train_Y=train_Y,
                dag=problem.dag,
                active_input_indices=problem.active_input_indices,
                node_groups=problem.node_groups,
                problem=problem,
                noisy=noisy,
            )
            fit_gp_network(model)
        best_design, best_post_mean = optimize_posterior_mean(
            model=model, problem=problem, objective=objective
        )
    else:
        logger.info(
            f"============================Start New Experiment=================================\n"
            f"Experiment: {problem_name}_{'_'.join(str(x) for x in problem.node_costs)}\n"
            f"Trial: {trial}"
        )

        # Set manual seed
        torch.manual_seed(trial)
        np.random.seed(trial)
        random.seed(trial)
        modified_prior = False
        # Generate initial design using SobolSampler
        X = (
            draw_sobol_samples(
                bounds=torch.Tensor(problem.bounds).to(**tkwargs),
                n=n_init_evals,
                q=1,
            )
            .squeeze(-2)
            .to(**tkwargs)
        )
        print("Initial Inputs for seeding: ", X)
        # Initialize GP network model
        network_output_at_X = problem.evaluate(X)
        print("Initial Outputs for seeding:", network_output_at_X)
        if noisy:
            network_output_at_X = network_output_at_X + torch.normal(
                0, 1, size=network_output_at_X.shape
            )
        if problem_name == "FiveNodeMOFunctionNetwork":
            train_X = [
                X[..., :20],                                                         # node 1: x1..x20
                torch.cat((X[..., :10], network_output_at_X[..., [0]]), dim=-1),     # node 2: x1..x10, node 1
                torch.cat((X[..., :20], network_output_at_X[..., [1, 2]]), dim=-1),  # node 3: x1..x20, node 2
                torch.cat((X[..., :20], network_output_at_X[..., [3]]), dim=-1),     # node 4: x1..x20, node 3
                network_output_at_X[..., [4, 5]],                                    # node 5: node 4
            ]
            train_Y = [
                network_output_at_X[..., [0]],     # node 1
                network_output_at_X[..., [1, 2]],  # node 2
                network_output_at_X[..., [3]],     # node 3
                network_output_at_X[..., [4, 5]],  # node 4
                network_output_at_X[..., [6, 7]],  # node 5: the 2 objectives
            ]
        elif problem_name == "MultiTest":
            train_X = [X[..., [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]], torch.cat((network_output_at_X[...,[0]], X[..., [10]]), dim=-1), torch.cat((network_output_at_X[..., [1]], X[..., [11]]), dim=-1)]
            train_Y = [network_output_at_X[..., [0]], network_output_at_X[..., [1]], network_output_at_X[..., [2, 3]]]
        elif problem_name == "MultiTest2":
            train_X = [X[..., problem.active_input_indices[0]], torch.cat((X[..., problem.active_input_indices[1]], network_output_at_X[...,[0]]), dim=-1)]
            train_Y = [network_output_at_X[..., [0]], network_output_at_X[..., [1, 2]]]
        elif problem_name == "MultiTest3":
            train_X = [X[..., problem.active_input_indices[0]], torch.cat((X[..., problem.active_input_indices[1]], network_output_at_X[...,[0]]), dim=-1)]
            train_Y = [network_output_at_X[..., [0]], network_output_at_X[..., [1, 2]]]
        else:
            train_X, train_Y = construct_obs_set(
                X=X,
                Y=network_output_at_X,
                parent_nodes=problem.parent_nodes,
                active_input_indices=problem.active_input_indices,
            )
        if saasbo:
            model = MultiGaussianProcessNetworkSaasBO(
                        train_X=train_X,
                        train_Y=train_Y,
                        dag=problem.dag,
                        active_input_indices=problem.active_input_indices,
                        node_groups=problem.node_groups,
                        output_dim=2,
                        problem=problem,
                        noisy=noisy,
                    )
        else:
            model = MultiGaussianProcessNetwork(
                train_X=train_X,
                train_Y=train_Y,
                dag=problem.dag,
                output_dim=2,
                active_input_indices=problem.active_input_indices,
                node_groups=problem.node_groups,
                problem=problem,
                noisy=noisy,
            )
            fit_gp_network(model)

        if "obs_val" in metrics:
            best_obs_val = train_Y[-1].max().item()
            best_obs_vals = [best_obs_val]

        if "pos_mean" in metrics:
            best_design, best_post_mean = optimize_posterior_mean(
                model=model,
                problem=problem,
                objective=objective,
            )
            obj_at_best_designs = [objective(problem.evaluate(best_design)).numpy()]
            best_post_means = [best_post_mean.item()]
            best_design_post_mean = [best_design]
            logger.info(
                f"Initial best posterior mean for the objective: "
                f"{best_post_mean.item():4f} at {best_design}"
                f"(Exact obj evaluation {objective(problem.evaluate(best_design)).numpy()})"
            )

        runtimes = [None]
        cumulative_costs = [None]
        node_indices = [None]
        acqf_vals = [None]
        node_inputs = [None]
        node_evals = [None]
        node_candidates = [None]
        total_cost = 0
        count = torch.zeros(len(problem.parent_nodes), dtype=int)

    print("==========================================================================")

    while total_cost < budget:
        remaining_budget = budget - total_cost
        logger.info(f"Remaining budget: {remaining_budget}")
        t0 = time.time()
        (
            new_x,
            new_node,
            node_best_acq_vals,
            node_candidate,
        ) = get_suggested_node_and_input(
            problem=problem,
            model=model,
            best_obs_val=best_obs_vals[-1],
            objective=objective,
        )
        print("New X: ", new_x)
        print("Node to Evaluate: ", new_node)
        print("Acquisition Value: ", node_best_acq_vals)
        print("Node Candidate(Should be None): ", node_candidate)
        t1 = time.time()
        logger.info(f"Optimizing the acquisition takes {t1 - t0:.4f} seconds")
        # The following lines separate cases for algorithms that always compute full network and ones that compute partially.
        if total_cost + sum(problem.node_costs) > budget:
            break
        # Node evaluation
        print("Node Evaluation")
        new_y = problem.evaluate(X=new_x, idx=new_node)
        if noisy:
            new_y = new_y + torch.normal(0, 1, size=new_y.shape)
        print("new Y shape: ", new_y.shape)
        # Update training data and comparison metrics
        if new_node is None:
            logger.info(
                f"Evaluate the full network at input {new_x} (acqf val: {node_best_acq_vals:.4f}): {new_y}"
            )
            total_cost += sum(problem.node_costs)
            count = count + torch.ones(len(problem.parent_nodes), dtype=int)
            new_node = list(range(problem.n_nodes))
            new_obs_x, new_obs_y = construct_obs_set(
                X=new_x,
                Y=new_y,
                parent_nodes=problem.parent_nodes,
                active_input_indices=problem.active_input_indices,
            )
            i = 0
            new_obs_y = []
            for k in range(problem.n_nodes):
                if saasbo:
                    y = []
                    for m in model.node_GPs[k].models:
                        y.append(new_y[..., i:i+m.num_outputs])
                        i += m.num_outputs
                    new_obs_y.append(torch.concatenate(y, dim=-1))
                else:
                    new_obs_y.append(new_y[..., i:i+model.node_GPs[-1].num_outputs])
                    i += model.node_GPs[-1].num_outputs
            for idx in range(problem.n_nodes):
                print("Original trainX: ", train_X[idx].shape, "new_obs_x: ", new_obs_x[idx].shape)
                print("Original trainY: ", train_Y[idx].shape, "new_obs_y: ", new_obs_y[idx].shape)
                train_X[idx] = torch.cat((train_X[idx], new_obs_x[idx]), dim=0)
                train_Y[idx] = torch.cat((train_Y[idx], new_obs_y[idx]), dim=0)
                # Refit a selected node GP in Network
                if saasbo:
                    model.node_GPs[idx] = initialize_GP_saasbo(
                        train_X=train_X[idx],
                        train_Y=train_Y[idx],
                        modified_prior=modified_prior,
                        noisy=noisy,
                    )
                else:
                    model.node_GPs[idx] = initialize_GP(
                        train_X=train_X[idx],
                        train_Y=train_Y[idx],
                        modified_prior=modified_prior,
                        noisy=noisy,
                    )
                    fit_gp_network(model, idx=idx)
            # model.create_baseline_X()

        # Update comparison metrics
        if "obs_val" in metrics:
            best_obs_val = train_Y[-1].max().item()
            best_obs_vals.append(best_obs_val)
            # logger.info(f"Best observed objective value: {best_obs_val:.4f}")

        if "pos_mean" in metrics:
            best_design, best_post_mean = optimize_posterior_mean(
                model=model, problem=problem, objective=objective
            )
            obj_at_best_design = objective(problem.evaluate(best_design))
            obj_at_best_designs.append(obj_at_best_design.numpy())
            best_post_means.append(best_post_mean.item())
            best_design_post_mean.append(best_design)
            logger.info(
                f"Best posterior mean for the objective: "
                f"{best_post_mean.item():4f} at {best_design}"
                f"(Exact obj evaluation {obj_at_best_design.numpy()})"
            )

        logger.info(f"total cost used: {total_cost}")
        logger.info(
            "=========================================================================="
        )
        print(
            "=========================================================================="
        )
        gen_x_fantasies_count += 1
        # Store data
        runtimes.append(t1 - t0)
        cumulative_costs.append(total_cost)
        node_indices.append(new_node)
        node_inputs.append(new_x)
        node_evals.append(new_y)
        acqf_vals.append(node_best_acq_vals)
        node_candidates.append(node_candidate)

        BO_results = {
            "bo_budget": budget,
            "runtimes": runtimes,
            "cumulative_costs": cumulative_costs,
            "node_selected": node_indices,
            "node_input_selected": node_inputs,
            "node_eval_val": node_evals,
            "acqf_val_list": acqf_vals,
            "best_post_means": best_post_means,
            "best_design_post_mean": best_design_post_mean,
            "obj_at_best_designs": obj_at_best_designs,
            "best_obs_vals": best_obs_vals,
            "node_eval_counts": count,
            "node_candidates": node_candidates,
            "train_X": train_X,
            "train_Y": train_Y,
            "network_output_at_X": network_output_at_X,
            "random_states": {
                "torch": torch.get_rng_state(),
                "numpy": np.random.get_state(),
                "random": random.getstate(),
            },
        }
        print("We Did it!!")
        BO_model = {"model": model}
        torch.save(BO_results, results_dir + f"trial_{trial}.pt")
        torch.save(BO_model, results_dir + f"model_trial_{trial}.pt")  # dill


def get_suggested_node_and_input(
    problem: SyntheticTestFunction,
    model: Model,
    best_obs_val: Optional[float] = None,
    objective: Optional[MCAcquisitionObjective] = None,
) -> Tuple[
    Tensor, Optional[int], Optional[Union[List[Tensor], Tensor]], Optional[List[Tensor]]
]:
    """Optimize an acquisition function and return suggested node(s) and input to be evaluated

    Args:
        algo (str): A string representing the name of the algorithm.
        problem (SyntheticTestFunction): A function network test problem.
        model (Model): A GaussianProcessNetwork class model
        best_obs_val (Optional[Tensor], optional): A value of current best final node output found so far. Defaults to Float.

    Returns:
        Tuple[Tensor, Optional[int], Optional[Union[List[Tensor], Tensor]], Optional[List[Tensor]]]:
        A four-element tuple containing:
            - A tensor of suggested input to be evaluated;
            - A suggested node index to be evaluated;
            - A list of acquisition function values for the optimal candidate at each node;
            - A list of tensors of the optimal candidate for each node (for KGFN only, otherwise return None).
    """
    qmc_sampler = SobolQMCNormalSampler(sample_shape=torch.Size([256]))
    if model.output_dim > 1:
        ref_point = problem.ref_point.clone()
        partitioning = NondominatedPartitioning(ref_point, Y=model.train_Y[-1])
        # train_X = model.baseline_X
        acq_function = qExpectedHypervolumeImprovement(
            model=model,
            ref_point=ref_point,
            partitioning=partitioning,
            # X_baseline=train_X,
            sampler=qmc_sampler,
            objective=objective,
            # cache_root=False
        )
    else:
        acq_function = qExpectedImprovement(
            model=model,
            best_f=best_obs_val,
            sampler=qmc_sampler,
            objective=objective,
        )
    posterior_mean_function = PosteriorMean(
        model=model,
        sampler=qmc_sampler,
        objective=objective,
    )
    new_x, acqf_val = optimize_acqf_and_get_suggested_point(
        acq_func=acq_function,
        bounds=problem.bounds,
        batch_size=1,
        posterior_mean=posterior_mean_function,
    )
    return new_x, None, acqf_val, None

def optimize_posterior_mean(
    model: Model,
    problem: SyntheticTestFunction,
    objective: Optional[GenericMCObjective] = None,
):
    """Optimize the posterior mean of the model.

    Args:
        model: A Gaussian process network model.
        problem: A synthetic test function problem instance.

    Returns:
        A two-element tuple containing
        - The design that achieves the best posterior mean for the objective.
        - The best posterior mean for the objective
    """
    ref_point = problem.ref_point.clone()
    partition = NondominatedPartitioning(ref_point, model.train_Y[-1])
    qEHVI = qExpectedHypervolumeImprovement(
        model=model,
        partitioning=partition,
        ref_point=ref_point,
        sampler=SobolQMCNormalSampler(sample_shape=torch.Size([512])),
        objective=objective,
    )
    best_design, best_post_mean = optimize_acqf(
        acq_function=qEHVI,
        bounds=problem.bounds,
        q=1,
        num_restarts=15,
        raw_samples=256,
        return_best_only=True,
    )
    
    return best_design, best_post_mean