# Round 6: what to enter on JLCPCB's order form

Written by `order_form.py` on 2026-12-26 07:29 UTC from the files in this folder. Nothing has been ordered, and nobody signed in to
JLCPCB to write this: the settings come from the round log and the layout review, the numbers from the board file,
the BOM and the placement file.

Round 6 is round 4's board with one chip changed at the laser gate (U20 is a UCC5304DWVR, C2878299), so this form is
round 4's with round 6's files and counts. Every setting is the same. Where a row cites "adversarial pass N" or
"round 5", those are round 4's passes and round 5's reviews in `../../ROUNDS.md`.

## The three files to upload

| File | sha256 |
|---|---|
| [`scan-controller-gerbers.zip`](scan-controller-gerbers.zip) | `f55a3d2c3da51fc6284a5d51e64239b007b391cf4e08d9a43a3aeefb1e2ef443` |
| [`jlc/scan-controller-bom.csv`](jlc/scan-controller-bom.csv) | `f4cae1318882a814279f3879ba4c1ec9922af920d0d6610558a34b6a60d05a1d` |
| [`jlc/scan-controller-cpl.csv`](jlc/scan-controller-cpl.csv) | `5e19019fd29774c2c2330ecd2be2aa31690b741581299c5bcae421a70482d930` |

The board they were made from: `scan-controller.kicad_pcb`, sha256 `462ec1710ce0d94e70b3869af835f2c6339ded7f620085fe596541dfd4fe7749`. The sha256 of every file but this form and
`stock.csv` (whose hash is below) is in [`SHA256SUMS`](SHA256SUMS) (`sha256sum -c SHA256SUMS` in this folder). The zip's hash changes with every export,
because KiCad writes the time into each Gerber's header; the BOM and the placement file do not change.

## PCB

| Field | Enter | Where it comes from |
|---|---|---|
| Layers | 4 | board file |
| Dimensions | 166 x 100 mm | board outline (measured from the board file) |
| PCB thickness | 1.6 mm | board file |
| Surface finish | **ENIG** | round log No. 10: fine-pitch parts (0.5 mm) should not sit on HASL |
| Copper weight | 1 oz outer, 0.5 oz inner | as rev A; nothing on the board is impedance-controlled, so no stackup has to be specified (the models assume JLC04161H-7628) |
| Via covering | **Plugged**, with the via sentence in the remark below | the form turns "Tented" off for this board ("upgraded to Via Plugged for free"; same with ENIG and both HASL finishes, read live 17:09 UTC, Dec 25), and rev A was ordered and accepted as Plugged with vias closer to pads than these. JLCPCB's rule is that vias under 0.35 mm from a pad opening can't be ink-plugged, so the remark asks for mask only there. Copper-filled vias would add about $345. The vias are 0.3 mm holes with tented mask; 280 of the 355 are within 0.35 mm of a pad opening (`checks/TABLE.md`) |
| Smallest hole / track | 0.3 mm / 0.2 mm | measured from the board file (355 vias: 351 of 0.3 mm, 4 of 0.4 mm) |
| Remark for the PCB | "The 4 vias in U1's thermal pad are intended (thermal vias); leave them as drawn, no plugging or filling. No other via is in a surface-mount pad. Vias closer than 0.35 mm to a pad opening: cover them with solder mask only, do not plug them, and keep ink off the pads. Edge rails on the left and right (100 mm) edges only, none on the 166 mm edges: J1 to J4 sit on the bottom edge, and J2's shell stands about 4.6 mm past it." | counted from the board file: 4 vias in U1's heat pad, 4 vias in a surface-mount pad in all. JLCPCB paused the first order to ask about vias in pads. The rail sentence is from the edge-rail row below (adversarial pass 3, finding C1); if the form also has an assembly remark, put it there too |

## Assembly

| Field | Enter | Where it comes from |
|---|---|---|
| Assembly side | Top | placement file: 192 rows, 192 on Top |
| PCBA type | **Standard** | the Pico 2 (C41407547) is offered for Standard assembly only, with X-ray inspection: JLCPCB may add its fee for that |
| Edge rails / fiducials | **Added by JLCPCB, on the two 100 mm sides only**: say so in the remark (above) | Fitted parts stand past the lower 166 mm edge (fab outline / courtyard): J2 7.26 / 7.73 mm, J3 0.05 / 0.53 mm, J1 0.05 / 0.53 mm, J4 0.05 / 0.53 mm. J2's is the D-sub's shell: the part JLCPCB fits stands 4.62 mm past by JLCPCB's own body outline (about 4.7 mm by Connfly's drawing, round 5's board review, C-1; KiCad's outline is drawn for another D-sub), and J1's terminal block stands 1.16 mm past by JLCPCB's body outline (adversarial pass 3). A rail on that side would sit under them. Past the upper 166 mm edge: nothing. Past the 100 mm sides: the right one, A1 0.05 / 0.53 mm (the Pico's USB receptacle, on the module about 1 mm above a rail). The form's own setting puts the rails on the wrong sides: it changes the size to 166 x 110 mm, which is 5 mm on each 166 mm side (read live, Dec 25), so check the rail sides in the production file. The board has no fiducials of its own (adversarial passes 2 and 3, findings A4 and C1) |
| BOM | tick all 85 rows | 13 rows share 6 part numbers with another row (78 part numbers, 192 designators); the form may leave such rows unticked |
| Not fitted | nothing to enter | C12, C13, C51, C79, D24, J6, J7, U2, U37 are left off on purpose: none of them is in the BOM or the placement file; their pads have no paste opening, so the stencil leaves them bare |
| Confirm Parts Placement / Confirm Production file | **Yes** / **Yes** | so that the placement (D3, C5, C1, below) and the production files can be checked before the build (round 5's board review, C-4); JLCPCB confirms by itself after 48 h (production file) and 72 h (placement) unless "Do not confirm automatically" is ticked |
| Mark on PCB (JLCPCB's order number) | your choice: "Remove Mark" (a small fee), or JLCPCB's own place | the board has no `JLCJLCJLCJLC` text, so "Specify position" is not available (round 5's board review, C-4) |
| Quantity | your choice | stock is read for 5 boards (below) |
| Everything else | the form's defaults | FR-4, green mask, white silkscreen, 1 design, single pieces, no impedance control, no castellated holes, no edge plating |
| Placement preview | look at D3 and C5 (both are turned from rev A), and at C1's polarity (the order gate cannot verify pin 1 of that can). Look at U20, the one footprint new in round 6: its pin 1 (IN) is at the top right of the part, beside the printed triangle, with JLCPCB's footprint turned 180° (round 6's pass 1, L7). If the preview offers to turn D5, D6 or D9, decline: JLCPCB's library numbers those three LEDs anode first, and the placement file already puts the cathode on the ground pad (layout review, finding 10) | layout review; `jlc/ORDER-CHECKS.md` |

## Stock

[`stock.csv`](stock.csv) (sha256 `e2d9b7e6b5d85cbc94833330c6b1294e9815211fd70a84c4b7774a78b96bd14f`): JLCPCB's and LCSC's stock of every BOM line, read live from their public
part pages between 2026-12-26T06:53:13Z and 2026-12-26T06:57:55Z by `part-checks/stock_read.py`. 85 lines, 78 part numbers; need is for 5 boards, with JLCPCB's minimum and attrition per line.

**2 line(s) flagged:** L1 (C83451): no LCSC record; U20 (C2878299): under 200 pieces

| Under 1,000 at JLCPCB | Part number | JLCPCB stock | Needed | Stock over need |
|---|---|---|---|---|
| U20 (UCC5304DWVR) | C2878299 | 130 | 5 | 26 times |
| J2 (DB-25 female (XY2-100)) | C77838 | 404 | 5 | 81 times |
| U50 (74LVC1G02) | C2859595 | 481 | 5 | 96 times |
| L1 (33uH) | C83451 | 904 | 6 | 151 times |
| A1 (Raspberry Pi Pico 2) | C41407547 | 994 | 5 | 199 times |

The thinnest lines by stock over need: U20 (C2878299, 26 times); U10 and others (C77273, 58 times); J2 (C77838, 81 times).
Stock moves by the hour: read it again on the day, from `round6/`, with
`python3 part-checks/stock_read.py order/jlc/scan-controller-bom.csv /tmp/stock.csv --pages`. That touches no upload file;
`make_order.sh` would export the zip again, with a new hash (adversarial pass 6). The reader exits with 0 when every line is in stock;
2 when a line is short, unread or cannot be bought; and 3 when the site answers HTTP 403 twice: start the lab's tunnel and add
`--proxy 127.0.0.1:1080`. Add `--boards N` for a quantity other than 5, and read its last line ("N lines flagged, M of them
stop an order"), since a bad argument also exits with 2 (adversarial passes 7 and 8).

## Not on the form

- **JLCDFM has not seen round 6's files:** it needs a sign-in, and round 6 was built without one. Run its board check and its
  assembly check on this zip, BOM and placement file on the day, and look at U20 in the placement preview: it is the one
  footprint JLCDFM has not seen on this board (a wide SOIC-8; `out/jlc_footprint_check/` fits JLCPCB's own footprint to
  the pads, pin 1 on pad 1). JLCDFM ran twice on round 4 (Dec 25; checks only, nothing ordered), where all 85 BOM lines
  matched. The red results to expect, from those runs:
  "Lead to hole distance" at U1's four thermal vias; connectors at the board edge; the Pico's edge pads; and J1's leads read
  as 0.56 mm too short, a false alarm (JLCPCB's 3D model for J1 is of another part; the maker's drawing gives 4.10 mm pins
  through a 1.6 mm board). See `../../ROUNDS.md`, "Order files".
- The rails come attached. Take them off before the first USB connection, since the right one blocks the Pico's USB plug.
  Never clamp the top side at the right edge: the Pico's USB receptacle sits on the break line. Lay the board top side up
  with the break line on a bench edge (the underside is bare there), hold it down by hand away from the Pico, and press the
  rail down. Then look at R66 (0.99 mm from the edge), C8 (1.38 mm, in the buck's ripple-injection network) and the Pico's
  edge pads, and check continuity from C8 pad 2 to R1 pad 2 (C8 reaches the feedback node through a via 0.95 mm from the
  edge). JLCPCB also offers to remove the rails, for a fee (adversarial passes 4 and 5).
- The silkscreen still wants a person's look before the order: `out/silkscreen_top.png` draws the top side as JLCPCB would
  print it. Round 6 keeps round 4's texts and prints five references again (U20, D5, C81, C82, R39);
  `layout/build_log.json` says where each went.
