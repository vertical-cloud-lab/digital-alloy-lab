# QA review of the stills (#363)

`qa4.py` pulled a still every 2 s from 0:00 to 3:00 of the uploaded file ([`sheet-00.jpg`](sheet-00.jpg)) and from the
first 30 s of each chapter ([`sheet-01.jpg`](sheet-01.jpg) for chapter 0 to [`sheet-10.jpg`](sheet-10.jpg) for chapter 9).
[`stills.md`](stills.md) lists each still with the step on screen. Each was checked for perspective, order and realism
against [`PROCEDURE.md`](../../PROCEDURE.md).

The review was done twice. The first pass, on the first full render, found staged parts floating above full tables,
loose pieces kept at their assembled height, pieces carried together ending in the wrong place, FT-1V's hose laid on
the floor, and the calendar going backwards. Those were fixed, and chapters 1–6 and 8 were re-rendered. These notes
are from the second pass, on the re-rendered chapters, before the upload.

**Result:** in every sheet the order is `PROCEDURE.md`'s, the view is from a person's height, and nothing staged
floats. The open items are listed below and in the README's "Not done".

## 0:00 to 3:00 (sheet-00, 91 stills)

- **0:00–1:03, the Day 0 card:** what v4 is, then the mock orders' schedule (Mon Dec 14, 2026: the orders go out)
  with the OSH Cut pickup noted, the table of what arrives when (44 boxes and one pickup, rounded to $500), and the
  chapter list. The first still is the fade from black.
- **1:04–3:00, chapter 1:** the title, then S1-001 (Lab PC arrives; C1 unpacked), S1-002 (McMaster F1), S1-003
  (eBay f-theta lens, L4), S1-004 (Digi-Key), S1-005 (TRC Electronics), S1-006 (Thorlabs), S1-007/008 (OSH Cut's
  flat set picked up in Spanish Fork and unpacked), S1-009 (Solutions Direct: the control cabinet, 53 parts and
  bags), S1-010 (eBay RTC4 card), S1-011 (the laser, LTL). This is PROCEDURE.md's order. The calendar counts the
  boxes as they come: Mon Dec 14 with 1 box and about $500, then Tue Dec 15, Wed Dec 16 and Thu Dec 17.
- Perspective: the delivery zone and the two staging tables from a standing height, wide enough to follow each
  part from its box to its place. No cuts inside a step; a hold on each finished unpack.
- Realism: each box is drawn see-through on its day. Its packing comes out first, then each part goes to a table
  top or a lower shelf. Parts in mid-air are being carried.
- Open items: S1-002 (McMaster F1) has no box drawn, since none of the model's parts come in it. The panel names
  it while the camera holds on the tables (1:22–1:26). The chapter card gives S1's start, Mon Dec 21, the day the
  build starts, while the boxes come from Mon Dec 14 on.

## Chapter 0 (Day 0), first 30 s (sheet-01)

- What v4 is, then Day 0, Mon Dec 14, 2026: the orders go out, with the mock schedule's Gantt chart and the OSH Cut
  pickup in Spanish Fork noted. Cards only (`cards4.py`). The first still is the fade from black.

## Chapter 1 (S1, the boxes), first 30 s (sheet-02)

- The title, then S1-001 (the Lab PC arrives; C1 unpacked) and S1-002 (McMaster F1, no box drawn), as at 1:04–1:34
  in sheet-00. The calendar shows Mon Dec 14 with 1 box, about $500.

## Chapter 2 (S1, the frame), first 30 s (sheet-03)

- Order: S1-015 to S1-018 (the four base rails, one at a time), S1-019 (2 T-nuts into the slot), S1-020 (a corner
  bracket, inside face), S1-021 (2 × M6 button heads, hex key), S1-022, S1-023, as in PROCEDURE.md.
- Perspective: the bench from a person's height, three-quarter view, with the work centered; moves are slow enough
  to follow.
- Realism: each rail is carried in and set down on the bench. A part in mid-air is a part being carried, and nothing
  on the staging tables floats. The lower shelves in the background hold the rest of S1's parts.

## Chapter 3 (S1, the laser, the cabinet and the optics), first 30 s (sheet-04)

- Order: the title, then S1-183 (the IPG laser's chassis to the bench), S1-184 (the PC tower), S1-185 (the IPG
  labels), S1-186 (the RTC4 board into the PC, the tower drawn see-through), S1-187 (cabinet stand [1]), as in
  PROCEDURE.md.
- Perspective: the bench at a person's height; the camera moves in close for the RTC4 board going into its slot.
- Realism: the chassis and the tower are carried in and set on the bench, and the board goes into its PCIe slot. The
  pieces of the cabinet stand come from the floor stage behind the tables.

## Chapter 4 (S2), first 30 s (sheet-05)

- Order: title, then S2-003 and S2-004 (unpack C2 and C3), S2-005 (Edmund Optics arrives, L8b unpacked), as in
  PROCEDURE.md. The calendar goes Tue Dec 22 → Wed Dec 23 and stays there for the boxes that came in week 1 (their
  "why" gives the day each came).
- Perspective: the machine from the front at bench height while the panel names the C2 and C3 parts; the delivery
  zone from a standing height for the Edmund Optics box.
- Realism: **no box is drawn for the C2 (Adafruit) and C3 (Digilent) unpacks**. The camera holds on the machine
  while the panel names what is in them. Open item.

## Chapter 5 (FT-0), first 30 s (sheet-06)

- Order: the title, then FT-0-010 (AutomationDirect arrives; H2 H5 unpacked), FT-0-011 (the local gas supplier:
  G2 G2b, the argon cylinder), FT-0-012 (LulzBot arrives), as in PROCEDURE.md. The calendar holds at Mon Jan 4,
  the stage's first day; the boxes came on Dec 16, as their "why" says.
- Perspective: the delivery zone and the staging tables from a standing height.
- Realism: the argon cylinder is set down standing on the floor by the tables until FT-0 chains it into its stand.
  **The stand's two 1.8 m uprights stand on end on the floor next to it**, held by nothing (open item: only
  extrusions are laid down for staging).

## Chapter 6 (FT-1), first 30 s (sheet-07)

- Order: the title, then FT-1-022 (SendCutSend arrives; M3 unpacked), FT-1-023 (Tameson, M1e), FT-1-024 (Digi-Key,
  C5), as in PROCEDURE.md. The calendar holds at Wed Jan 6, the stage's first day. The boxes came on Dec 21, as
  their "why" says.
- Perspective: the delivery zone and the staging tables from a standing height, so each part can be followed from
  the box to its place on the table.
- Realism: see-through boxes, packing out first, then each part to the table. The argon cylinders stand chained
  beside the machine from FT-0.

## Chapter 7 (FT-1T3), first 30 s (sheet-08)

- Order: the title, then FT-1T3-001 to -016, taking FT-1's parts off before the T3 bed goes in: the exhaust hose to
  the HEPA, the silicone-cord blade, the arm screws, the hopper rivets, the cord-clamp screws, the layer camera's
  wedge, lens and post, the carriage bracket and arm, the hopper, the exhaust bulkhead and line. This is
  PROCEDURE.md's order. The calendar goes Fri Jan 15 → Sat Jan 16.
- Perspective: close on the box's interior at the height of the work, with the box's walls drawn see-through.
- Realism: each part comes off with the tool the panel names and goes back on the shelf, as its "why" says.

## Chapter 8 (FT-1V), first 30 s (sheet-09)

- Order: the title, then FT-1V-111 (McMaster arrives; E3 unpacked), FT-1V-112 (Edmund Optics, L8), as in
  PROCEDURE.md. The calendar holds at Fri Jan 29, the stage's first day; the "why" gives each box's own day
  (Jan 7, Jan 8).
- Perspective: the delivery zone and the staging tables from a standing height.
- Realism: a see-through box with the pump-purge kit inside; the packing out first, then 31 parts and bags to the
  table tops and lower shelves, none in the air once set down.

## Chapter 9 (milestones), first 30 s (sheet-10)

- The milestones from the mock schedule, mid case with the late case in brackets: S1 Dec 28 to FT-1V's first
  coupons Feb 5, which are the days the calendar panel reaches at the end of chapters 3 to 8. Also what was bought
  by each, rounded to $500. Then what the video still leaves open (the 19 accepted access items, the 24 parts with
  nothing within 1 mm, the hopper fix, the estimates, the fastener geometry).

## The camera gate (PR 266's `video_qa.py`)

On the uploaded file ([`video_qa.json`](video_qa.json)): **PASS**. Cuts per minute 4.7 (limit 10), jump frames 0.3%
(limit 3%), median shot 6.0 s (at least 4 s), no shots under 2 s, and p95 camera speed 0.015 frame widths a second
(limit 0.143). Each chapter checked on its own before the upload also passes: 3.6–5.4 cuts a minute and a median
shot of 6.0–8.0 s.
