# Round 4: what to enter on JLCPCB's order form

Written by `order_form.py` on 2026-12-25 13:27 UTC from the files in this folder. Nothing has been ordered, and nobody signed in to
JLCPCB to write this: the settings come from the round log and the layout review, the numbers from the board file,
the BOM and the placement file.

## The three files to upload

| File | sha256 |
|---|---|
| [`scan-controller-gerbers.zip`](scan-controller-gerbers.zip) | `3f1ca6e29475cb2640ab4d5050f9b1b9109d71b8c3d99c540b40395ec3dfa8ba` |
| [`jlc/scan-controller-bom.csv`](jlc/scan-controller-bom.csv) | `640b53920b6db98a2b4694da518009ff8d2085096a88a17dd1e7eab3e22b435a` |
| [`jlc/scan-controller-cpl.csv`](jlc/scan-controller-cpl.csv) | `bd2d94d8c24133cb5249a9cd236cf91fe86bbd90556a073c6b43a600550d3989` |

The board they were made from: `scan-controller.kicad_pcb`, sha256 `dee7a5f9a176583c0e1ac6eb92aaf6667ee68f991c89c63c9f4d77a073a79bef`. Every file's sha256 is in
[`SHA256SUMS`](SHA256SUMS) (`sha256sum -c SHA256SUMS` in this folder). The zip's hash changes with every export,
because KiCad writes the time into each Gerber's header; the BOM and the placement file do not change.

## PCB

| Field | Enter | Where it comes from |
|---|---|---|
| Layers | 4 | board file |
| Dimensions | 166 x 100 mm | board outline (measured from the board file) |
| PCB thickness | 1.6 mm | board file |
| Surface finish | **ENIG** | round log No. 10: fine-pitch parts (0.5 mm) should not sit on HASL |
| Copper weight | 1 oz outer, 0.5 oz inner | as rev A; nothing on the board is impedance-controlled, so no stackup has to be specified (the models assume JLC04161H-7628) |
| Via covering | **Tented** (not plugged, not filled) | the vias are 0.3 mm holes with tented mask; most stand within 0.35 mm of a pad opening, which rules out "Plugged" (the count is in `checks/TABLE.md`) |
| Smallest hole / track | 0.3 mm / 0.2 mm | measured from the board file (354 vias: 350 of 0.3 mm, 4 of 0.4 mm) |
| Remark for the PCB | "The 4 vias in U1's thermal pad are intended (thermal vias). No other via is in a pad." | counted from the board file: 4 vias in U1's heat pad, 4 vias in a surface-mount pad in all. JLCPCB paused the first order to ask about vias in pads |

## Assembly

| Field | Enter | Where it comes from |
|---|---|---|
| Assembly side | Top | placement file: 190 rows, 190 on Top |
| PCBA type | **Standard** | the Pico 2 (C41407547) is offered for Standard assembly only |
| BOM | tick all 85 rows | 13 rows share 6 part numbers with another row (78 part numbers, 190 designators); the form may leave such rows unticked |
| Not fitted | nothing to enter | C12, C13, C51, C79, D24, J6, J7, U2, U37 are left off on purpose: none of them is in the BOM or the placement file |
| Placement preview | look at D3 and C5 (both are turned from rev A), and at C1's polarity (the order gate cannot verify pin 1 of that can). If the preview offers to turn D5, D6 or D9, decline: JLCPCB's library numbers those three LEDs anode first, and the placement file already puts the cathode on the ground pad (layout review, finding 10) | layout review; `jlc/ORDER-CHECKS.md` |

## Stock

No live read in this folder yet: `bash make_order.sh --stock` writes `stock.csv` and this section.

## Not on the form

- JLCDFM has not been run on this zip (it needs a sign-in). The layout review ran it on round 2 and got four results, all
  under U1: its thermal vias.
- The silkscreen still wants a person's look before the order: `layout/build_log.json` lists every text and where it went.
