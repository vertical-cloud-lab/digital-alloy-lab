# The Scene framework, copied from `atomizer-training/viz3d/`

`scene.py` is copied unchanged from `atomizer-training/viz3d/` at commit `7ec59ab` (PR #173, which brought byu-vcl
PR #255 over): the `Scene` framework the atomizer step animations are drawn with. [`../render.py`](../render.py),
[`../assembly.py`](../assembly.py) and [`../aim_views.py`](../aim_views.py) draw with it.

The machine is no longer copied here. `model.py`, the copy of atomizer-training/viz3d's CadQuery model that was here
until 2026-12-31, is gone: the machine now comes from the one refined model, byu-vcl's
`vertical-lab/repowder/export/`, read at the commit pinned in [`../refined.py`](../refined.py). `scene.load_machine()`
still imports a module named `model`; only `aim_views.py` calls it, with byu-vcl's live `repowder/model.py` at that
same commit (`refined.live_model()`).

| File | sha256 |
|---|---|
| `scene.py` | `a424794739ff07ffb993ff644f4353d71866a5bcaac8c613abe4aeb5caa37787` |
