# Aerospace reference parts made by metal AM (issue 430)

A catalog of real aerospace parts made by laser powder bed fusion (LPBF) and other metal additive
manufacturing processes, with what each part does in its system, what it must withstand, how it was
qualified, and a CAD reconstruction of each so the lab can print its own test versions on FT-1
(`desktop-lpbf/fast-track/` on the `claude/desktop-lpbf-fast-track` branch, PR 294).

Work in progress (2026-12-13). Layout:

| Path | What |
|---|---|
| `catalog.csv`, `catalog.md` | one row per part: maker, system role, process, material, size, savings, requirements, qualification, status, sources, FT-1 fit |
| `<slug>/` | one folder per reconstructed part: `build.py` (CadQuery), STEP and STL, `part.yaml`, `RECONSTRUCTION.md`, `render.png` |
| `gallery.md` | every render, with its sources |
| `edison/` | the Edison literature searches (queries, answers, references, full trajectories) |

Copyright: only public-domain (US government works, US patent drawings) or openly licensed images are committed,
with their license recorded. Everything else is cited by link and figure number; copies kept for reference live in
the lab's private vendor cache under `reference/aerospace-am/<slug>/`.
