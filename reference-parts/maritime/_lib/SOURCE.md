# Where these tools come from

Copied on 2026-12-17 from
[vertical-cloud-lab/aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts)
at commit [`561a5fa`](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts/tree/561a5fa56a93718f6a9e7147e54f46e1080f60ee)
(read only; nothing was pushed there). The interfaces (`Dim`, `Source`, `Part`, `finish()`, `ft1_fit()`, the
`part.yaml` layout, the FT-1 beds and thresholds, the 3-slot, 3 GB `runbuild.py`) are unchanged, so a maritime
`build.py` runs against the aerospace `_lib` and the other way round.

| File | Source | Changes |
|---|---|---|
| `_lib/refpart.py` | `_lib/refpart.py` | marine alloys added to `DENSITY` (NAB, CuNi, duplex, Monel, CP Ti, HSLA, 5xxx Al); `RECONSTRUCTION.md` links the release zip for STEP and STL (`RELEASE_ZIP_URL`), since they are not in git here, and links sources inside the field folder (Edison answers) relative to the part's folder |
| `_lib/runbuild.py` | `_lib/runbuild.py` | the systemd unit name carries the slot number, so two builds whose slugs share their first 40 characters and start in the same second no longer collide (one stopped the other on 2026-12-18) |
| `../build_catalog.py` | `build_catalog.py` | adds the `field` and `regulator` columns at the end of `catalog.csv` (every aerospace column kept, in order); maritime system order; material classes for bronze, copper-nickel, duplex and Monel; an `in service` status class for parts installed aboard |
| `../build_gallery.py` | `build_gallery.py` | maritime system order and titles |
| `../make_print_sections.py` | `make_print_sections.py` | the `SECTIONS` table holds the maritime parts |
| `../rank_print_candidates.py` | `rank_print_candidates.py` | status words for ships (installed aboard, in service, approved, class-approved) |
| `../edison/run_edison.py` | `edison/run_edison.py` | fetched text is scrubbed with this repo's `scripts/edison_redact.py` |
