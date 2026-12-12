# Procedure check

**Render gate ([`check_procedure.py`](../check_procedure.py), run before every chapter is drawn): PASS.** Steps before a prerequisite: 0; units placed twice: 0; never placed: 0; cables and hoses before either end: 0; blocked hex keys not accepted: 0.

The full check below also lists the soft findings, which are open items rather than render failures:
- **refit: 3**: a part taken off and put back so a tool can reach a screw (the take-off and refit steps are in the procedure)
- **floats: 24**: nothing within 1 mm in the model: flagged on screen as an open item (what holds it up isn't drawn)
- **access: 19**: a hex key's axis blocked by a part already in place: each accepted with its reason in out/access_known.md, to be checked on the real parts

## refit: 3

- S2-011 Box mounting screws: 4 x M6 x 12 button heads on sealing wa…: take off Drop-in T-nuts, 80/20 13117 (42) and 13129 in the 45 posts… first
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [28/6…: take off T-slot base and support rails [2/10] first
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [32/6…: take off T-slot base and support rails [2/10] first

## floats: 24

- S1-284 Photodiode branch cage: ER2 rods cut to 45 (4), ST1XY-S (MON4): nothing in place within 1.0 mm
- S1-285 Photodiode branch optics: SM1L15 with AC254-050-B, FESH1000, FBH700-40 (MON4): nothing in place within 1.0 mm
- S1-305 hurrySCAN input mirror (in the block): nothing in place within 1.0 mm
- S2-008 Cover-slide holder, Ø92 opening (MK-02): nothing in place within 1.0 mm
- FT-0-040 FT-0 lead terminal bracket (MK-17): nothing in place within 1.0 mm
- FT-0-067 Raking light from -x, 15 deg: Thorlabs MCWHL7 LED (MON2): nothing in place within 1.0 mm
- FT-0-073 Raking light from -y, 30 deg: Thorlabs MCWHL7 LED (MON3): nothing in place within 1.0 mm
- FT-0-100 Pi node: Raspberry Pi 5, MCC 134, MCC 128: nothing in place within 1.0 mm
- FT-0-208 Gas panel: inlet fitting, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS): nothing in place within 1.0 mm
- FT-0-226 Argon supply: flowmeter regulator, 0-70 SCFH, CGA 580 (McMaster 78595A5): nothing in place within 1.0 mm
- FT-0-233 Exhaust line: SS-810-6-6 reducing union, 3/8 x 1/2 in.: nothing in place within 1.0 mm
- FT-1-115 Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): nothing in place within 1.0 mm
- FT-1V-259 Raking light from -x, 15 deg: Thorlabs MCWHL7 LED (MON2): nothing in place within 1.0 mm
- FT-1V-266 Raking light from -y, 30 deg: Thorlabs MCWHL7 LED (MON3): nothing in place within 1.0 mm
- FT-1V-282 FT-1V rotary-vane pump on the floor, 1/2 hp, 3/8 in. flare intake: nothing in place within 1.0 mm
- FT-1V-328 Gas panel: inlet fitting, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS): nothing in place within 1.0 mm
- FT-1V-336 Argon supply: flowmeter regulator, 0-70 SCFH, CGA 580 (McMaster 78595A5): nothing in place within 1.0 mm
- FT-1V-340 Exhaust HEPA housing and element, lying, outlet toward -x: nothing in place within 1.0 mm
- FT-1V-354 Head cooling water in hose, Ø6 PU (L7): nothing in place within 1.0 mm
- FT-1V-355 Head cooling water out hose, Ø6 PU (L7): nothing in place within 1.0 mm
- FT-1V-356 Head purge air hose, Ø6 PU (L7): nothing in place within 1.0 mm
- FT-1V-397 hurrySCAN input mirror (in the block): nothing in place within 1.0 mm
- FT-1V-420 Photodiode branch optics: SM1L15 with AC254-050-B, FESH1000, FBH700-40 (MON4): nothing in place within 1.0 mm
- FT-1V-421 Photodiode branch cage: ER2 rods cut to 45 (4), ST1XY-S (MON4): nothing in place within 1.0 mm

## access: 19

- S2-071 Dump banjos, Parker 34982-8-4 on 3 mm spacers and M8 x 1.25…: Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) on its axis
- S2-071 Dump banjos, Parker 34982-8-4 on 3 mm spacers and M8 x 1.25…: Dump stand (MK-31) on its axis
- FT-1V-214 Deck screws into the bottom plate, M6 (4) [1/4]: Ideal Vacuum 12 in. Cube frame P107540 on its axis
- FT-1V-214 Deck screws into the bottom plate, M6 (4) [4/4]: Ideal Vacuum 12 in. Cube frame P107540 on its axis
- FT-1V-287 KF-25 bulkhead U-clamps P108102 with their #10 screws [23/6…: Door interlock: Omron D4NS-2CF safety switch (S5), on the c… on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [2/66]: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [10/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [13/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [21/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [24/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [26/6…: Door interlock: Omron D4NS-2CF safety switch (S5), on the c… on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [35/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [43/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [46/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [54/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [57/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [59/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [61/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis
- FT-1V-423 KF-25 bulkhead U-clamps P108102 with their #10 screws [65/6…: KF-25 ports: centering rings P101243 and mating flanges on its axis

## order: 0


## Fastener counts against parts.csv

| Row | Item | parts.csv | Model | Match |
|---|---|---|---|---|
| E4 | 30-4302 corner brackets | 26 | 26 | True |
| E4 | M6 button heads | 52 | 52 | True |
| E4 | drop-in T-nuts at the brackets (13117 and 13129) | 52 | 52 | True |
| E4 | 14014 pivots | 8 | 8 | True |
| E4 | 30-2565 supports | 2 | 2 | True |
| L12 | 30-4302 brackets | 5 | 5 | True |
| L12 | 13117 T-nuts | 8 | 8 | True |
| L12 | MS21919 loop clamps | 5 | 5 | True |
| E2 | 1/4-20 plate screws (P108176) | None | 80 | None |
