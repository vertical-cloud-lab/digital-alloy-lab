## Edison's review of the order, and what changed

Edison (Analysis, task `ec9a8515-3e82-4b7c-a645-a4b3d560ea6f`, 2026-12-12) read the condensed procedure
([`out/edison/procedure_for_edison.md`](edison/procedure_for_edison.md)) and returned 40 numbered fixes
([`out/edison/artifacts/assembly_order_review.md`](edison/artifacts/assembly_order_review.md); its summary is
[`out/edison/critique.md`](edison/critique.md)). Its verdict: release S1 for de-energized mechanical assembly only, and
make the safety checks hold points rather than placement steps. The account e-mail that Edison's notebook printed has
been redacted from the committed task files.

**Changed in `procedure4.py` (the order the video shows):**

| Edison fix | What was wrong | Change |
|---|---|---|
| 1 | The frame was anchored to the bench before it was squared, and leveled only at the very end of S1, after the head and fiber | The frame goes together with its bracket screws snug, is squared, then leveled right after the frame (S1-180), and only then screwed to the bench (the #10 wood screws wait for the level step). The foot's three fastener kinds are told apart by their heads (M12 flat head, M6 button head, #10 wood screw) |
| 3 | Knee braces and brace pivots were installed before the cross-beams they fasten to | Every brace, knee brace and pivot waits for both cross-beams. This also cleared the four S1 (and four FT-1V) bracket screws the 30-2565 supports used to block |
| 5 | The scan head went on before its far-side support and top flange; the lens before the head | The supports first, then the head module, then the LINOS lens |
| 6 | The detector branch's cage and optics went on before the plate, the plate before its standoffs | Standoffs, plate, fold and cage, then the optics and detector |
| 4 | The mains cord went into the cabinet before its gland | The gland first |
| 16 | Plate heaters before their heater plate; the rod collar before the rod; the gland tightened before its seals | The cassette is built heater plate, then its heaters; the collar waits for the rod; the gland and its three O-rings are a table build (seals seated first) |
| 17 | Camera lens before the camera; the window's filter before the window | The camera and its lens are a table build; the filter waits for the window; the camera waits for its wedge and post |
| 18, 26 | The gas panel was installed before its stand; regulators before the cylinder was strapped; hoses before regulators | Stand, cylinders (strapped), header, regulator, hoses; the gas panel after the stand; the feed line after the panel |
| 19 | The HEPA housing went on before its cradle; the "filter on its cradle" module held only the cradle | The module is the cradle, then the housing with its element |
| 20 | Sample lines before their tap fitting | The fittings first |
| 25 | The stage shield (MK-12) went on before the four carriage screws it covers (FT-1, FT-1V) | The shield waits for the hopper and its carriage screws. When the support graph has a cycle, the generator now picks the first part whose explicit order is met, instead of simply the lowest |
| 1, 14, 15, 22, 24, 36, 40 | Safety checks were placement steps, with no test before power, gas or motion | A hold point ends every stage (S1-335, S2-102, FT-0-285, FT-1-136, FT-1T3-101, FT-1V-424): the frame square and level under load; protective earth and the interlock chain with emission inhibited (guide laser only); gas leak check, O2 monitors and heater cutout; powder-free motion; the same after each swap; pump-down and leak rate |

Before these changes the check found 35 blocked screws; after them, 19 (the 16 that went were the 8 bracket screws
behind the front knee braces and the 8 carriage screws under the shield).

**Not changed (still open items):**

- **Hardware naming (fix 2):** the model's T-nut parts name 13117 (30 series M6) and 13129 (45 series M6); Edison notes
  13049 is an end-loading M8 nut and 30-2565 ships with 13025 slide-in nuts. The procedure keeps the model's names; a
  slot-and-fastener map is not written.
- **The S2 takeoff of a bracket screw for the hex key (fix 10)** and the **dump banjos (fix 13)** stay as the check
  reports them.
- **Cube build (fixes 33 to 36):** the cube is still built closed on the table and installed as one; Edison would leave
  a face open for the internals. The KF-25 U-clamp screws and the cube's deck screws stay blocked (17 findings).
- **Removals in reverse functional order (fixes 23, 28, 32, 38):** removals are grouped lines first, fasteners next,
  highest first; utilities are not disconnected and capped as separate steps.
- **Connection versus routing (fixes 7, 8, 21):** a cable or hose is laid once both ends exist; capping, labeling and
  the fitting make-up (Swagelok MS-13-151: 1-1/4 turns past finger-tight) are captions, not steps.
- **Purchased assemblies (fix 5):** the hurrySCAN's input turret, mirror block and lens cell are drawn from listing
  photos and still go on as separate parts.
