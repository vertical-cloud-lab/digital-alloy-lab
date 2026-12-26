# YouTube uploads

Written by [`youtube_meta.py`](youtube_meta.py) from the timeline; both go up **unlisted**
(Sterling's request for this video) with `youtube/yt_service.py`, which appends the link to
the comment that asked for them.

## Main video

Title: Which experiment next? Bayesian optimization benchmarks on the lab's LPBF network (issues 343, 464)

Uploaded: https://www.youtube.com/watch?v=Jq9rzjOhwKQ

```
Which experiment should the lab run next, when the steps cost anywhere from $1 to $300? A narrated tour of two Bayesian optimization benchmark campaigns on the lab's laser powder bed fusion (LPBF) network: an alloy composition screened with CALPHAD, then powder, single tracks, pads, thermal monitoring, density and tensile tests.

Every result in this video comes from synthetic functions shaped like the lab's network, not from lab data.

Issue 343: carrying SAAS Gaussian-process uncertainty through the network (aligned MCMC draws against the median model), and choosing batches while experiments run (MC pending points against fantasy models).
Issue 464: partial evaluations (pKGFN, the partial knowledge gradient) against whole passes (EIFN) over the full budget, on 48 seeds.

Chapters
0:00 Which experiment next?
0:18 1. The problem
1:03 2. Carrying the uncertainty
2:01 3. Batches
2:51 4. pKGFN against EIFN
4:11 5. Where the money goes
5:09 6. What to use now, and the data

Data (Zenodo, concept DOI): https://doi.org/10.5281/zenodo.25142878
Issue 343, pull request 381: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/381
Issue 464, pull request 468: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/468
Scripts, storyboard, narration, subtitles (.srt) and checks: https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/ed9122c156c7fa105dab5c01744656b8a824970e/benchmarks/partial_kgfn/video

Every curve and count was drawn from the saved runs, and every number was checked against the committed tables. Narration: Kokoro TTS.
```

## Short version

Title: Which experiment next? pKGFN against EIFN on the lab's LPBF network (short version)

Uploaded: https://www.youtube.com/watch?v=Nnsntk9Onf4

```
A short cut of "Which experiment next?": the question, the lab's laser powder bed fusion (LPBF) network and what each step costs, and how pKGFN (the partial knowledge gradient for function networks, which buys one step at a time) compared with EIFN (expected improvement for function networks, which buys whole passes) over the full budget on 48 seeds, and how sure that result is. Regret is how far the true value of a method's best guess falls short of the best possible; lower is better.

Every frame and word is taken from the full video; nothing was re-drawn or re-voiced, so the scene numbers (1 and 4) are the full video's. The full video also covers carrying the model's uncertainty through the network, batches, where the money goes, and the comparisons that did not hold up.

Every result comes from synthetic functions shaped like the lab's network, not from lab data.

Chapters
0:00 The question
0:13 The steps and their costs
0:33 pKGFN against EIFN, and the data

Full video: https://www.youtube.com/watch?v=Jq9rzjOhwKQ
Data (Zenodo, concept DOI): https://doi.org/10.5281/zenodo.25142878
Pull requests: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/381 and https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/468
```
