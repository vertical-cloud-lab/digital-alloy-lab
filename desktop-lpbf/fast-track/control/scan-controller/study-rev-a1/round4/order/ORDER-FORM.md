# Round 4: what to enter on JLCPCB's order form

Written by `order_form.py` on 2026-12-25 14:57 UTC from the files in this folder. Nothing has been ordered, and nobody signed in to
JLCPCB to write this: the settings come from the round log and the layout review, the numbers from the board file,
the BOM and the placement file.

## The three files to upload

| File | sha256 |
|---|---|
| [`scan-controller-gerbers.zip`](scan-controller-gerbers.zip) | `8edd1ae9d3c51b8dddd41074b5ca49a4e4ee9933a5cbc050eb4fce42ac772c02` |
| [`jlc/scan-controller-bom.csv`](jlc/scan-controller-bom.csv) | `640b53920b6db98a2b4694da518009ff8d2085096a88a17dd1e7eab3e22b435a` |
| [`jlc/scan-controller-cpl.csv`](jlc/scan-controller-cpl.csv) | `bd2d94d8c24133cb5249a9cd236cf91fe86bbd90556a073c6b43a600550d3989` |

The board they were made from: `scan-controller.kicad_pcb`, sha256 `bd74dd59f3a95f7ac8bc34a3aa88fbdd9e2cf03c41b98d27895b140aa835e4dd`. Every file's sha256 is in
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
| Edge rails / fiducials | **Added by JLCPCB** (the form's default) | if JLCPCB asks which sides: the two 100 mm sides. J1's terminal block stands 0.63 mm past the bottom edge and J2, J3 and J4 come within 0.08 to 0.73 mm of it, so a rail on that side meets them; no part is closer than 1.06 mm to a 100 mm side (R66, right). The board has no fiducials of its own (adversarial pass 2, finding A4; measured with JLCPCB's body outlines at the placement rows) |
| BOM | tick all 85 rows | 13 rows share 6 part numbers with another row (78 part numbers, 190 designators); the form may leave such rows unticked |
| Not fitted | nothing to enter | C12, C13, C51, C79, D24, J6, J7, U2, U37 are left off on purpose: none of them is in the BOM or the placement file; their pads have no paste opening, so the stencil leaves them bare |
| Placement preview | look at D3 and C5 (both are turned from rev A), and at C1's polarity (the order gate cannot verify pin 1 of that can). If the preview offers to turn D5, D6 or D9, decline: JLCPCB's library numbers those three LEDs anode first, and the placement file already puts the cathode on the ground pad (layout review, finding 10) | layout review; `jlc/ORDER-CHECKS.md` |

## Stock

[`stock.csv`](stock.csv) (sha256 `2dae082e227b2ca3f42d72b5f731afa7d1096a840a483bf49dc993cc8b9ea4a2`): JLCPCB's and LCSC's stock of every BOM line, read live from their public
part pages between 2026-12-25T14:50:42Z and 2026-12-25T14:55:26Z by `part-checks/stock_read.py`. 85 lines, 78 part numbers; need is for 5 boards, with JLCPCB's minimum and attrition per line.

**1 line(s) flagged:** L1 (C83451): no LCSC record

| Under 1,000 at JLCPCB | Part number | JLCPCB stock | Needed | Stock over need |
|---|---|---|---|---|
| J2 (DB-25 female (XY2-100)) | C77838 | 460 | 5 | 92 times |
| U50 (74LVC1G02) | C2859595 | 581 | 5 | 116 times |
| L1 (33uH) | C83451 | 915 | 6 | 152 times |
| A1 (Raspberry Pi Pico 2) | C41407547 | 994 | 5 | 199 times |

The thinnest lines by stock over need: U10 and others (C77273, 58 times); J2 (C77838, 92 times); U50 (C2859595, 116 times).
Stock moves by the hour: read it again on the day (`bash make_order.sh --stock`).

## Not on the form

- JLCDFM has not been run on this zip (it needs a sign-in). The layout review ran it on round 2 and got four results, all
  under U1: its thermal vias.
- The silkscreen still wants a person's look before the order: `layout/build_log.json` lists every text and where it went.
