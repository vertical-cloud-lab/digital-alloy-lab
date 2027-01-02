# How BoTorch 0.17.2 handles SAASBO's MCMC dimension

Part of issue 343. Every claim below cites BoTorch at the `v0.17.2` tag (the version installed for
this work, with GPyTorch 1.15.2 and Pyro 1.9.2); the line numbers were checked against the tag. The
claims are checked by [`extras/mcmc_shapes_probe.py`](extras/mcmc_shapes_probe.py), whose output is committed in
[`extras/mcmc_shapes_probe_output.txt`](extras/mcmc_shapes_probe_output.txt) (sections A to F below refer to it).
`MCMC_DIMENSION.md` uses this note to answer the question in issue 343.

Shorthand: `M` MCMC draws, `n` MC samples, `b` t-batch (candidates), `q` points per candidate batch,
`d` inputs, `F` fantasies, `K` nodes. `bt` links to `https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/`.

## 1. Posterior and sample shapes

A fitted `SaasFullyBayesianSingleTaskGP` is one batched GP with one batch element per draw:

- `batch_shape` returns `torch.Size([self.num_mcmc_samples])`
  ([`models/fully_bayesian.py:906-911`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/fully_bayesian.py#L906-L911)),
  and the class sets `_is_ensemble = True`
  ([`:811`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/fully_bayesian.py#L811)).
- `posterior(X)` inserts the draw dimension at `MCMC_DIM = -3`
  ([`posteriors/fully_bayesian.py:16`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/posteriors/fully_bayesian.py#L16))
  by calling the batched GP's posterior on `X.unsqueeze(MCMC_DIM)`
  ([`models/fully_bayesian.py:1009`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/fully_bayesian.py#L1009)),
  and wraps the result in a `GaussianMixturePosterior`
  ([`:1015`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/fully_bayesian.py#L1015)).
- The mixture moments average over `MCMC_DIM`: `mixture_mean`, `mixture_variance` (law of total
  variance) and `mixture_covariance_matrix`
  ([`posteriors/fully_bayesian.py:115-145`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/posteriors/fully_bayesian.py#L115-L145)).
  They describe the mixture; they are not used by the MC acquisition functions.
- `GaussianMixturePosterior.batch_range` is `(0, -1)`
  ([`posteriors/fully_bayesian.py:152-160`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/posteriors/fully_bayesian.py#L152-L160)),
  and the sampler collapses every dimension in the batch range to 1
  ([`sampling/base.py:98-116`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/sampling/base.py#L98-L116)).
  So one set of base samples is shared by all t-batches **and all draws**: common random numbers
  across draws (probe A).

```
X                          b x q x d
X.unsqueeze(MCMC_DIM)      b x 1 x q x d        broadcasts against the model's M draws
posterior.mean             b x M x q x 1
base samples           n x 1 x 1 x q            collapsed over b and M
samples                n x b x M x q x 1
objective              n x b x M x q
utility (q-reduction)  n x b x M                e.g. max over q, then improvement
acquisition value          b                    mean over n AND M
```

## 2. Where the MCMC dimension is reduced: utilities are averaged, not samples

`SampleReducingMCAcquisitionFunction` (the base of `qEI`, `qNEI`, `qLogEI`, `qPI`, `qUCB`, ...) adds
the last dimension to the sample reduction when the model is an ensemble:

```python
sample_dim = tuple(range(len(self.sample_shape)))
if is_ensemble(model):            # the ensemble dimension is assumed to be the last dimension
    sample_dim = sample_dim + (-1,)
```

([`acquisition/monte_carlo.py:257-262`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/acquisition/monte_carlo.py#L257-L262)).
`forward` returns `self._sample_reduction(self._q_reduction(non_reduced_acqval))`
([`:290`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/acquisition/monte_carlo.py#L290)).
After the q reduction the tensor is `n x b x M`, so dimension `-1` is the draw dimension: the utility
is computed for every (MC sample, draw) pair and then **averaged over both**. `qLogEI` uses
`logmeanexp` as the sample reduction
([`acquisition/logei.py:134`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/acquisition/logei.py#L134)),
so it is the log of the same average. `is_ensemble` is true for a `ModelList` if any of its models is
an ensemble
([`utils/transforms.py:223-236`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/utils/transforms.py#L223-L236)).

This is the right fully Bayesian value: the predictive is the equal-weight mixture over draws, and the
expected utility under a mixture is the average of the per-draw expected utilities. Averaging the
samples over draws first (and then taking the utility) gives a different, wrong number: probe B finds
relative differences of up to 1.0 for qEI and 3.0 for qLogEI at the same points.

## 3. `X_pending` versus fantasy models

**`X_pending` is joint sampling.** `concatenate_pending_points` appends `X_pending` to every candidate
batch before `forward`
([`utils/transforms.py:378-401`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/utils/transforms.py#L378-L401),
the `torch.cat` at
[`:398-399`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/utils/transforms.py#L398-L399)),
and `SampleReducingMCAcquisitionFunction.forward` is decorated with it
([`acquisition/monte_carlo.py:268-269`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/acquisition/monte_carlo.py#L268-L269)).
So `acqf(X)` with pending points equals `acqf([X, X_pending])` (probe C): the pending points are
sampled jointly with the candidate from the same posterior, and no model is conditioned. With a SAAS
model each draw samples its own `[X, X_pending]` jointly, and the draws are averaged as in section 2.

**Sequential greedy.** `optimize_acqf(..., sequential=True)` runs `_optimize_acqf_sequential_q`
([`optim/optimize.py:262-321`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/optim/optimize.py#L262-L321)):
it picks one point, sets `X_pending` to the original pending points plus the points picked so far
([`:304-308`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/optim/optimize.py#L304-L308)),
picks the next, and restores `X_pending` at the end
([`:319-320`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/optim/optimize.py#L319-L320)).
This is Appendix F.2 of the BoTorch paper (Balandat et al. 2020).

**Knowledge gradient with pending points is a joint fantasy.** `qKnowledgeGradient` concatenates
`X_pending` into the fantasy points
([`acquisition/knowledge_gradient.py:182-186`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/acquisition/knowledge_gradient.py#L182-L186))
and fantasizes all of them in one call
([`:189`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/acquisition/knowledge_gradient.py#L189)).

**Fantasy models.** `FantasizeMixin.fantasize` samples `Y` at `X` from the posterior
([`models/model.py:394`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/model.py#L394))
and returns `condition_on_observations(X, Y)`
([`:397`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/model.py#L397)): one
conditioned GP per fantasy, batch `F x batch_shape`. Constant liar and kriging believer are the
one-fantasy shortcuts of this idea.

**The fully Bayesian GP cannot fantasize.** `AbstractFullyBayesianSingleTaskGP` derives from
`ExactGP, BatchedMultiOutputGPyTorchModel, ABC`
([`models/fully_bayesian.py:798`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/fully_bayesian.py#L798)),
not from `FantasizeMixin`, so it has no `fantasize()`, and neither `qKnowledgeGradient` nor any other
lookahead acquisition works with it. `ModelList.fantasize`
([`models/model.py:595-674`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/model.py#L595-L674))
calls each model's `fantasize` and raises `AttributeError` on a SAAS model. Calling the unbound
`FantasizeMixin.fantasize(saas, ...)` fails too (probe D): the fantasies come back as
`F x b x M x q x 1`, and the SAAS `condition_on_observations` tiles `X` (`b x q x d`) with
`X.repeat(*(Y.shape[:-2] + (1, 1)))`
([`models/fully_bayesian.py:1045-1048`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/fully_bayesian.py#L1045-L1048)),
which multiplies `b` by `M` instead of inserting a draw dimension. `fantasize_fully_bayesian` in
[`batch/mcmc_network.py`](batch/mcmc_network.py) inserts it (`X.unsqueeze(MCMC_DIM)` expanded to `Y`'s shape),
conditions draw `m` on the fantasies drawn from draw `m`, and matches conditioning each draw by
hand (probe D).

**Issue 104 (the extra dimension).** A multi-output `SingleTaskGP` keeps its outputs in a hidden batch
dimension (`_aug_batch_shape`,
[`models/gpytorch.py:402-451`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/gpytorch.py#L402-L451)),
and `fantasize` handles it: the fantasy posterior is `F x b x q' x m` (probe F). The extra dimension
comes from `posterior.rsample()` with no argument, whose default `sample_shape` is `torch.Size([1])`
([`posteriors/gpytorch.py:141-142`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/posteriors/gpytorch.py#L141-L142)).
Passing that `1 x q x m` sample as `Y` to `condition_on_observations` gives the conditioned model a
batch dimension of size 1 (probe F). Our `partial_kgfn.py` did exactly this (fixed in this PR). A
second bug sat next to it: `GPyTorchModel.condition_on_observations` applies the input transform itself
([`models/gpytorch.py:253`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/gpytorch.py#L253)),
so `GaussianProcessNetwork.condition_on_observations` transformed the inputs twice (probe F: after
conditioning on `y = 2` at `x_new`, the mean at `x_new` was 1.554 instead of 1.987; also fixed here).

## 4. Why the MCMC dimension multiplies in `GaussianProcessNetwork`

A node's input is the concatenation of its active inputs and its parents' samples. A SAAS parent's
samples carry the parent's draw dimension at `-3` (`n x b x M x q`). The child's `posterior` calls
`X.unsqueeze(MCMC_DIM)` again
([`models/fully_bayesian.py:1009`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/models/fully_bayesian.py#L1009)),
so an input of shape `n x b x M_parent x q x d` becomes `n x b x M_parent x 1 x q x d` and broadcasts
against the child's own draws: the output is `n x b x M_parent x M_child x q`. Every node on a path
adds one dimension of size `M`: probe E finds a final shape `(8, 2, 8, 8, 8, 1)` for a three-node
chain with `M = 8`. For the four-node Manu network (`0 -> 1 -> 3 <- 2`) the final node carries
`M^4` combinations of draws. This full outer product is exact for the given draws (every combination
gets equal weight), but its size grows as `M` to the number of nodes.

Two more problems in our port's `MultivariateNormalNetwork.rsample_from_base_samples` (probe E): it
passes `base_samples[..., [k]]`, one trailing dimension too many, at the root nodes
([`port/gp_network.py:286-289`](port/gp_network.py#L286-L289)), which raises; and it draws non-root nodes with
`rsample()`, ignoring the base samples ([`port/gp_network.py:304-306`](port/gp_network.py#L304-L306)), so the
network's samples are not a deterministic function of `X` even when the root is fixed. (The probe
output cites these lines as they were before this PR's fix to `condition_on_observations`, 281-284
and 299-301.) `mcmc_network.propagate` uses `base_samples[..., k]` at every node.

## 5. Why one configuration dimension is enough

Each node GP is fitted on its own data, so the posterior over all nodes' hyperparameters factorizes:
`p(theta_0, ..., theta_K | D) = prod_k p(theta_k | D_k)`. This holds for full and for partial
evaluations, because node `k`'s likelihood involves only `theta_k`. The fully Bayesian prediction of
the network is the expectation of the GP-network prediction over this product posterior. The outer
product of the per-node draws estimates it with all `M^K` combinations. Any set of configurations
(one draw per node) whose node marginals are that node's draws, and whose pairing does not depend on
the draws' values, estimates the same expectation without bias:

- **(a) aligned** pairs draw `i` of every node (`C = M`). The chains are independent, so draw `i` of
  node 0 and draw `i` of node 1 are a draw from the product posterior. Averaging the aligned estimate
  over all cyclic re-pairings gives the outer product exactly (test
  `test_aligned_averaged_over_cyclic_pairings_equals_outer`).
- **(b) per sample** gives each MC sample its own random configuration (`C = n`), which folds the
  hyperparameters into the Monte Carlo integration.

Both are unbiased, with more variance than the outer product, at a cost linear in `M` (a) or
independent of `M` (b). The moment-matched mixture (c) and the point estimate (d) are biased by
construction. `MCMC_DIMENSION.md` measures all of this.

## 6. One sampler per node correlates the nodes' samples

Each `MCSampler` gets its own seed, a random one if none is given
([`sampling/base.py:64-66`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/sampling/base.py#L64-L66)).
`SobolQMCNormalSampler` draws its base samples as one scrambled Sobol sequence of dimension `q * o`
([`sampling/normal.py:204-210`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/sampling/normal.py#L204-L210)),
through `NormalQMCEngine`, which wraps `SobolEngine(dimension, scramble=True, seed=seed)`
([`sampling/qmc.py:57`](https://github.com/meta-pytorch/botorch/blob/v0.17.2/botorch/sampling/qmc.py#L57)).
Scrambling randomizes the digits, but which half of the unit interval point `i` lands in follows the
same pattern in `i` for every seed (`0110 0110 ...` or its flip, in the Gray-code order
`SobolEngine` uses), and the finer strata are tied to `i` up to a relabeling. So draws from two
sequences with different seeds, paired by index, are strongly correlated: |corr| about 0.65 between
the first coordinates (median over 200 random seed pairs) at 8, 64 and 256 points alike, and 0.63
for two default `SobolQMCNormalSampler`s, against 0.013 between two coordinates of one sequence at
64 points (`mcmc_batch.py sobol-check`,
[`results/mcmc_batch/sobol_pairing.json`](results/mcmc_batch/sobol_pairing.json)).

`GaussianProcessNetwork.fantasize(X, samplers, evaluation_mask)` takes one sampler per fantasized
node and pairs their fantasies by index
([`port/gp_network.py:147-173`](port/gp_network.py#L147-L173)), so fantasizing more than one node at once, as
a pKGFN batch with pending evaluations at other nodes would, gives correlated fantasies. Draw the normals for all nodes from one sequence instead
(`mcmc_network.draw_base_samples`, `mcmc_batch.fantasy_normals`).
