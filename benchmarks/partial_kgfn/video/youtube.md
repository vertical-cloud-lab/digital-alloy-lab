# YouTube uploads

Written by [`youtube_meta.py`](youtube_meta.py) from the timeline; both go up **unlisted**
(Sterling's request for this video) with `youtube/yt_service.py`, which appends the link to
the comment that asked for them.

## Main video

Title: Which experiment next? Bayesian optimization on the lab's LPBF network (updated December 2026)

Uploaded: https://www.youtube.com/watch?v=coy_1guXIWY

```
This updated version replaces https://www.youtube.com/watch?v=Jq9rzjOhwKQ, because an audit of the write-ups and new runs in which EIFN reuses powder changed some results: on this test network, where powder barely matters, much of pKGFN's lead over EIFN came from not remaking powder, and a single best-fit (MAP) model with BoTorch's current priors ends with 2.5 times the regret of the full SAAS fit, not 4.9 times.

Which experiment should the lab run next, when the steps cost anywhere from $1 to $300? A narrated tour of two Bayesian optimization benchmark campaigns on the lab's laser powder bed fusion (LPBF) network: an alloy composition screened with CALPHAD, then powder, single tracks, pads, thermal monitoring, density and tensile tests.

Every result in this video comes from synthetic test functions, most of them shaped like the lab's network, not from lab data.

Issue 343: carrying SAAS Gaussian-process uncertainty through the network (aligned MCMC draws against the median model), and choosing batches while experiments run (MC pending points against fantasy models).
Issue 464: partial evaluations (pKGFN, the partial knowledge gradient) against whole passes (EIFN) over the full budget, on 48 seeds, including an EIFN that reuses the starting powders instead of making a new one each pass (pull request 468).

Chapters
0:00 Which experiment next?
0:16 1. The problem
1:00 2. Carrying the uncertainty
2:06 3. Batches
2:56 4. pKGFN against EIFN
4:42 5. Where the money goes
5:37 6. What to use now, and the data

Data (Zenodo, concept DOI): https://doi.org/10.5281/zenodo.25142878
Issue 343, pull request 381: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/381
Issue 464, pull request 468: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/468
Audit of both, with the MAP runs of scene 2 (commit 645d0ad): https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md
Scripts, storyboard, narration, subtitles (.srt) and checks: https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/383531ef8f163d7361bcc44c9379e9cc00d9b707/benchmarks/partial_kgfn/video

Every curve and count was drawn from the saved runs, and every number was checked against the committed tables. Narration: Kokoro TTS.
```

## Short version

Title: Which experiment next? pKGFN against EIFN, short version (updated December 2026)

Uploaded: https://www.youtube.com/watch?v=1hd9apD092M

```
This updated version replaces https://www.youtube.com/watch?v=Nnsntk9Onf4, because an audit of the write-ups and new runs in which EIFN reuses powder changed some results: on this test network, where powder barely matters, much of pKGFN's lead over EIFN came from not remaking powder, and a single best-fit (MAP) model with BoTorch's current priors ends with 2.5 times the regret of the full SAAS fit, not 4.9 times.

A short cut of "Which experiment next?" on the lab's laser powder bed fusion (LPBF) network: how pKGFN (the partial knowledge gradient for function networks, which buys one step at a time) compared with EIFN (expected improvement for function networks, which buys whole passes) over the full budget on 48 seeds, how much of the lead is left when EIFN reuses its starting powders, and how sure that result is. Regret is how far the true value of a method's best guess falls short of the best possible; lower is better. On these functions powder barely matters, so reusing it looks free; that may not hold for real alloys.

Every frame and word is taken from the full video; nothing was re-drawn or re-voiced, so the scene number (4) is the full video's. The full video also covers what each step costs, carrying the model's uncertainty through the network, batches, where the money goes, and the comparisons that did not hold up.

Every result comes from synthetic functions shaped like the lab's network, not from lab data.

Chapters
0:00 The question
0:15 pKGFN against EIFN
1:04 EIFN that reuses powder

Full video (updated December 2026): https://www.youtube.com/watch?v=coy_1guXIWY
Data (Zenodo, concept DOI): https://doi.org/10.5281/zenodo.25142878
Pull requests: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/381 and https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/468
```
