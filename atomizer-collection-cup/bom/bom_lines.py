"""The lines of each bill of materials, read by make_bom.py.

A line is (id, short name for the animation's parts panel, description, [components]). A component is
(vendor, part number, qty, buy-qty factor[, what it is]): the lookup in vendor-lookups.csv whose vendor starts with
`vendor` and whose part number is (or else contains) `part number`, newest first, gives its price and link, times
qty x factor (factor: inches of bar bought, where the price is per inch). A plain string is an unpriced component
(why it has no price; the panel shows the text before " (").
"""

# ----------------------------------------------------------------------------------- B': the build
BP_NOTE = (
    "One adapter turned from 4 in bar (KF-50 on top, 3 in tri-clamp underneath) stays on the cone. The pot (a 3 in "
    "ferrule, 136.0 mm of 3 in tube and a turned end cap, welded) comes off at the tri-clamp after each run.\n\n"
    "Speedy Metals lines (B'1, B4, B6, B18, B23) are its per-inch base price times the length bought: Speedy shows a "
    "custom length's total only in the cart. On round bar the base price is the 1 in rate and longer pieces cost a "
    "little less per inch. On the two flat bars (B18, B23) a 12 in piece costs 1.5x the base rate per inch, so those "
    "two are low estimates and may cost up to ~1.5x more. B14b's relief valve is $211.14 of the rig's $290.00; a "
    "$15.19 pneumatic one (Control Devices PR25-000, 0-20 psi, not listed for water) or a hand pump with the gauge "
    "alone would save most of that (`bom/README.md`)."
)

BP_LINES = [
    # stock for the turned parts and the pot
    ("B'1", "4 in 316 bar (adapter)",
     "4 in 316 round bar, 2-1/2 in (the adapter's blank: 39.7 mm part + chuck + parting)",
     [("Speedy", "p-2649", 1, 2.5)]),
    ("B3", "3 in 316 tube (pot)", "3 in OD x 0.065 316 tube, 12 in (the pot's tube, 136.0 mm + facing)",
     [("OnlineMetals", "4256", 1, 1)]),
    ("B4", "3-1/4 in 316 bar (end cap)",
     "3-1/4 in 316 round bar, 1.5 in (end cap blank: 20 mm part + chuck + parting)", [("Speedy", "p-2646", 1, 1.5)]),
    ("B5", "2-3/4 in tube (liners)", "2-3/4 in OD x 0.065 304 tube, 12 in (liners, 132.5 mm: two from one length)",
     [("McMaster", "11116N864", 1, 1)]),
    ("B6", "3 in 304 bar (puck)", "3 in 304 round bar, 1.5 in (catch puck 70 x 25, in the pot)",
     [("Speedy", "p-1872", 1, 1.5)]),
    # sanitary parts
    ("B24", "3 in weld ferrule, 316L", "3 in short weld ferrule (14WMP), 316/316L, 1/2 in long, for the pot's tube (W2b)",
     [("McMaster", "50485K215", 1, 1)]),
    ("B25", "3 in tri-clamp", "3 in tri-clamp, 304, single hinge, wing nut, 350 psi @ 72 F (the pot's joint)",
     [("McMaster", "4322K155", 1, 1)]),
    ("B26", "3 in PTFE gaskets", "3 in tri-clamp gaskets, PTFE, -73 to 260 C (the FEA's peak at the gasket is 129 C "
     "with all 816 g arriving as shot)", [("McMaster", "43315K57", 3, 1)]),
    ("B27", "3 in end cap", "3 in tri-clamp end cap, 304, plain (carries the pot to the glovebox or bench under argon)",
     [("McMaster", "4322K224", 1, 1)]),
    ("B13", "3 in cap + 1/4 NPT port", "3 in tri-clamp cap with a 1/4 NPT port (the pot's hydro-test closure; it uses "
     "the pot's own B25 clamp and a B26 gasket)",
     [("Brewers", "TC30F12", 1, 1, "3 in tri-clamp x 1/2 FNPT cap, 304"),
      ("McMaster", "4464K642", 1, 1, "Bushing, 1/2 NPT male x 1/4 NPT female, 304")]),
    # KF parts for the cone joint and the soap test
    ("B7", "KF-50 over-pressure ring", "Over-pressure ring for the cone's KF-50 joint, 304L, 50 psig",
     [("A&N", "4000076", 1, 1)]),
    ("B8", "KF-50 centring ring", "Spare KF-50 centring ring, stainless + FKM", [("MDC", "710003", 1, 1)]),
    ("B9", "KF-50 blank", "KF-50 blank (closes the adapter's top to soap-test the assembled cup)",
     [("Duniway", "KF50-FB", 1, 1)]),
    ("B10", "KF-50 clamp", "KF-50 clamp, Al, wing nut (for B9)", [("Duniway", "KF50-CP", 1, 1)]),
    # temperature watch
    ("B11", "Type K washer thermocouple", "Type K washer thermocouple, junction 900 C, 6 ft, mini-connector option",
     [("Auber", "TC-K-WS", 2, 1)]),
    ("B12", "Worm clamps (neck, rim)", "All-stainless worm clamps, 5/16 in band, that hold the thermocouples: one for "
     "the adapter's 58.6 mm neck, one for the end cap's 76.2 mm rim",
     [("McMaster", "54225K216", 1, 1, "Worm clamp 47-67 mm (neck)"),
      ("McMaster", "54225K217", 1, 1, "Worm clamp 62-82 mm (end cap rim)")]),
    ("B14", "2-ch type K meter", "2-channel type K meter with 2 alarm relays, 85-260 VAC",
     [("Auber", "SYL-2813AC", 1, 1)]),
    ("B15", "Panel buzzer", "Panel buzzer, 30-120 VAC", [("McMaster", "56965T26", 1, 1)]),
    ("B15b", "Meter box + wiring", "Meter box and wiring (fuse, IEC cord and wire from shop stock)",
     [("Auber", "Mbox16", 1, 1, "Aluminium box, order 'With 1/16DIN Precut'; earth it through the inlet"),
      ("McMaster", "1333N73", 1, 1, "IEC C14 snap-in inlet with fuse holder (2.5 mm panel)"),
      ("Auber", "TCFEMALE", 2, 1, "Type K mini panel jack")]),
    # welding and testing
    ("B16", "ER316L TIG rod", "ER316L TIG rod 1/16 in, 1 lb", [("McMaster", "7972A501", 1, 1)]),
    ("B17", "Snoop leak-check fluid", "Leak-check fluid, Snoop 8 oz", [("Keep Supply", "MS-SNOOP-8OZ", 1, 1)]),
    ("B18", "6061 bar (weld fixture)", "6061-T6511 flat bar 3 x 4-1/2 in, 5 in (weld fixture, 120 mm long; nobody "
     "stocks 2-1/2 x 4-1/2 in, so face 76.2 down to 60)", [("Speedy", "p-2378", 1, 5)]),
    ("B14b", "Hydro-test rig (7 parts)", "Hydro-test rig, in order from a garden hose: hose adapter, ball valve, "
     "nipple, tee + gauge, nipple, tee + relief valve set to ~21 psi (1.45 bar), nipple, B13",
     [("SupplyHouse", "PFQ802", 1, 1, "Test gauge 0-30 psi, 2-1/2 in, 1/4 NPT (Winters)"),
      ("McMaster", "9763K711", 1, 1, "Adjustable relief valve for water, 0-50 psi, 1/4 NPT"),
      ("McMaster", "4912K32", 1, 1, "Ball valve, 1/4 NPT"),
      ("McMaster", "4429K251", 2, 1, "Tee, 1/4 NPT"),
      ("McMaster", "4568K131", 3, 1, "Close nipple, 1/4 NPT"),
      ("McMaster", "70815T41", 1, 1, "Hose adapter 3/4 GHT x 1/4 NPT (pack of 2)")]),
    ("B23", "Copper (chill ring)", "Copper chill ring for the ferrule's flange during W2b (110 OD x 92 ID); bridge "
     "straps and M6 screws for the fixture from shop stock",
     [("Speedy", "p-2905", 1, 4.5, "C110 copper flat 1/2 x 6 in, 4-1/2 in"),
      "Strap clamps x2: shop stock (not priced: ~6 x 25 x 120 mm bars on four M6 x ~75 screws)"]),
    # installing and running
    ("B21", "Cone shields", "AMAZEMET cone shields",
     ["in the lab (AMAZEMET: 'you should have the replacements')"]),
    ("B22", "Eye bolt + lanyard", "Secondary restraint: eye bolt on the frame and a stainless lanyard to the pot",
     [("McMaster", "8891T72", 1, 1, "Eye bolt, 316, 1/4-20, 500 lb"),
      ("McMaster", "30345T259", 1, 1, "Wire-rope lanyard, 18 in, carabiners (20 lb, 'not for lifting': keep the "
       "slack short)")]),
]

# ----------------------------------------------------------------------------------- repairing the stock cup
REPAIR_NOTE = (
    "The spares kit first (training video 9: spare glass and the seal under the glass), then AMAZEMET, which offered "
    "replacement seals and a whole glass container (#269, 2026-12-05). The generic parts below are the fallback and "
    "a price check, and each fits only once the measurements in [`repair.md`](repair.md) match: the glass's OD, wall "
    "and length; the grooves; the valve's size and seat. R1 has to be cut and its ends ground flat (a glass shop or a "
    "diamond saw: no vendor found publishes a price for it). Borosilicate tube, FKM seal sheet and other valve seats "
    "are in `bom/README.md`."
)

REPAIR_LINES = [
    ("R1", "Glass tube (2 pieces)", "Glass: fused quartz tube, 100 OD x 92 ID x 300, one end closed: cut two ~110 mm "
     "pieces (one spare) and grind the ends. Quartz takes thermal shock far better than borosilicate, but it does "
     "not keep the seals cooler", [("MTI", "HQT100", 1, 1)]),
    ("R2", "Glass seal sheet (2 rings)", "Glass seals: silicone sheet 1/16 in (1.59 mm), 12 x 12 in, -62 to 232 C; "
     "cut two rings to the grooves (the 1/8 in sheet, 8525T43, if the old seal is ~3 mm thick)",
     [("McMaster", "8525T41", 1, 1)]),
    ("R3", "Valve seat 2.5 in, FKM", "Seat for a 2.5 in sanitary butterfly valve, FKM (Glacier's economy valve), if "
     "the old seat's size matches; the EPDM ($5.95) and silicone ($6.93) seats are cheap test fits",
     [("Glacier", "BTFY-SEAL-ECON-250-FKM-SEAT", 1, 1)]),
    ("R5", "KF-50 centring ring", "KF-50 centring ring, stainless + FKM (the cone joint; replace if its O-ring is "
     "hard, flattened or cracked)", [("MDC", "710003", 1, 1)]),
    ("R6", "Cone shields", "AMAZEMET cone shields", ["in the lab (AMAZEMET: 'you should have the replacements')"]),
]

# Only if the seat isn't a standard size; not in the repair total.
REPAIR_FALLBACK = [
    ("R4", "Valve, 2-1/2 in butt-weld", "Whole valve, if the seat isn't a standard size: 2-1/2 in sanitary butterfly "
     "valve, 304L, butt-weld ends (cut the old one out, weld this in; the photos suggest the stock valve is welded). "
     "With clamp ends: Glacier BTH-G250-EPDM, $74.84, which adds ~23-30 mm to the stack",
     [("G.W. Kent", "91-25", 1, 1)]),
]

# ----------------------------------------------------------------------------------- A: interim catalogue cup
A_LINES = [
    ("A1", "KF-50 nipple 160 mm", "KF-50 full nipple, 160 mm, 304", [("Duniway", "KF50-NP", 1, 1)]),
    ("A2", "KF-50 blank", "KF-50 blank", [("Duniway", "KF50-FB", 1, 1)]),
    ("A3", "KF-50 centring ring", "KF-50 centring ring, stainless + FKM (bottom joint)", [("MDC", "710003", 1, 1)]),
    ("A4", "KF-50 clamp", "KF-50 clamp, Al, wing nut (bottom joint)", [("Duniway", "KF50-CP", 1, 1)]),
    ("A5", "Over-pressure rings", "Over-pressure rings (bottom joint and the cone's joint)",
     [("A&N", "4000076", 2, 1)]),
    ("A6", "1-3/4 in tube (liner)", "1-3/4 in OD x 0.049 304 tube, 1 ft (liner)", [("McMaster", "11116N835", 1, 1)]),
    ("A7", "2 in 304 bar (puck)", "2 in 304 round bar, 2 in (puck)", [("Speedy", "p-1866", 1, 2)]),
    ("A8", "Snoop leak-check fluid", "Leak-check fluid, Snoop 8 oz", [("Keep Supply", "MS-SNOOP-8OZ", 1, 1)]),
]

# B's welded upper part, replaced by B'1 (for reference only)
B_OLD_LINES = [
    ("B1", "KF-50 weld stub", "KF-50 x 2 in butt-weld stub, 304L, 19.05 mm", [("A&N", "4000126", 1, 1)]),
    ("B2", "3 x 2 in reducer", "3 x 2 in concentric butt-weld reducer, 316L, 0.065 wall, 101.6 long",
     [("McMaster", "5237K471", 1, 1)]),
]
