"""Bill of materials for the twist-collar cup: python robot/bom_r.py -> robot/BOM.md.

Not the current plan (PR 647, 2026-12-28): the all-catalog cup in catalog/ replaced the twist collar.

Public catalog prices, one unit as listed, before shipping, tax and cut fees. "Checked" is the day the price was
read: 2026-12-05 lines are B''s (../BOM.md, read through a lab Pi); 2026-12-23 lines were read for this folder,
McMaster's through a lab Pi again (it blocks datacenter addresses). Speedy Metals bar is its per-inch base price
times the length bought, as in ../BOM.md (longer pieces cost a little less per inch). Nothing was ordered or quoted.
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent

SM = "Speedy Metals"
MC = "McMaster-Carr"
B5, D = "2026-12-05", "2026-12-23"

# (line, item, vendor, part no., url, qty, unit USD or None, checked, note)
MANUAL = [
    ("R1", "4 in 316 round bar, 6-1/2 in: the adapter (56.5 mm) and the pot's spigot ring (50 mm), with chuck and "
           "parting for both", SM, "p-2649",
     "https://www.speedymetals.com/p-2649-4-rd-316-stainless-steel-cold-finished-annealed.aspx", 6.5, 46.40, B5,
     "B′1's per-inch price ($116.00 for 2-1/2 in)"),
    ("R2", "3 in OD x 0.065 316 tube, 12 in (the pot's tube, 99 mm between W2b and W3, + facing)", "OnlineMetals", "4256",
     "https://www.onlinemetals.com/en/buy/stainless-steel/3-od-x-0-065-wall-x-2-87-id-stainless-round-tube-316-welded/pid/4256",
     1, 48.43, B5, "as B′'s B3"),
    ("R3", "3-1/4 in 316 round bar, 1.5 in (the end cap, as B′'s)", SM, "p-2646",
     "https://www.speedymetals.com/p-2646-3-14-rd-316-stainless-steel-cold-finished-annealed.aspx", 1, 47.42, B5,
     "as B′'s B4"),
    ("R4", "2-3/4 in OD x 0.065 304 tube, 12 in (liners, 132.5 mm: two from one length)", MC, "11116N864",
     "https://www.mcmaster.com/11116N864/", 1, 52.88, B5, "as B′'s B5"),
    ("R5", "3 in 304 round bar, 1.5 in (catch puck 70 x 25)", SM, "p-1872",
     "https://www.speedymetals.com/p-1872-3-rd-304-stainless-steel-cold-finished-annealed.aspx", 1, 28.16, B5,
     "as B′'s B6"),
    ("R6", "4-1/2 in C954 aluminum bronze round bar, 2-1/2 in (the twist collar, 111 x 35, with chuck and parting)",
     SM, "p-1994", "https://speedymetals.com/p-1994-4-12-rd-ca-954-aluminum-bronze.aspx", 2.5, 95.42, D,
     "by the inch"),
    ("R7", "5 in 6061-T6511 round bar, 2-1/2 in (the lid, Ø125 x 39.5 with its port boss, with facing and chuck)",
     SM, "p-2478", "https://speedymetals.com/p-2478-5-rd-6061-t6511-aluminum-extruded.aspx", 2.5, 19.24, D,
     "by the inch"),
    ("R8", "O-ring AS568-235, FKM 75A (78.97 x 3.53): adapter, lid and two spares", "KSC Industrial (Global O-Ring)",
     "V75235", "https://kscdirect.com/itemDetail/6836443/235-viton-o-ring-75-durometer", 4, 6.93, D, ""),
    ("R9", "Dowel pins, 416 stainless, hardened, Ø6 x 12 mm, pack of 10 (3 in the adapter, 3 in the lid, spares; "
           "grind to 10 mm)", "Zoro (Zoro Select)", "MDP18-2",
     "https://www.zoro.com/zoro-select-dowel-pin-416ss-6-diax12mm-l-pk10-mdp18-2/i/G2011107", 1, 15.45, D,
     "search listing; Zoro blocks page reads"),
    ("R10", "Spiral retaining ring for an 82 mm shaft, 2 turns, carbon steel (groove 79.3, 1.73 thick): one and a "
            "spare. Stainless: Smalley WSM-82-S02, no public price", MC, "92623A326", "https://www.mcmaster.com/92623A326/",
     2, 3.54, D, ""),
    ("R11", "Check valve, 316 body, FKM seal, 1/8 NPT female x male, 1 psi cracking (the lid's argon purge port)", MC,
     "7768K811", "https://www.mcmaster.com/7768K811/", 1, 30.53, D, ""),
    ("R12", "PFPE grease, Krytox GPL 205, 2 oz (the O-rings: halves the collar's torques; no hydrocarbons in the powder)",
     "Zoro", "GPL-205", "https://www.zoro.com/krytox-2-oz-tube-white-gpl-205/i/G1578897/", 1, 49.99, D,
     "search listing"),
    ("R13", "Grounding cable, insulated, 3 ft, C-clamp to alligator clip (bond the pot to the bench while it is "
            "emptied)", MC, "6955K5", "https://www.mcmaster.com/6955K5/", 1, 47.44, D, ""),
    # B''s lines that the twist-collar cup keeps as they are
    ("R14", "Over-pressure ring for the cone's KF-50 joint, 304L, 50 psig", "A&N Corporation", "4000076",
     "https://ancorp.com/product/4000076/", 1, 13.25, B5, "B′'s B7"),
    ("R15", "Spare KF-50 centering ring, stainless + FKM", "MDC Precision", "710003",
     "https://www.mdcprecision.com/parts/centering-ring-standard-nw50-dn50kf-fkm-elastomer-stainless-steel-1-per-pack-includes-one-elastomer-gasket-seal",
     1, 18.48, B5, "B′'s B8"),
    ("R16", "KF-50 blank and clamp (close the cone's KF-50 while the cup is off; B′ used it to soap-test its "
            "assembled cup, which this cup does through the lid's port instead)", "Duniway Stockroom",
     "KF50-FB + KF50-CP", "https://www.duniway.com/part/kf50-fb", 1, 30.00, B5, "B′'s B9 + B10"),
    ("R17", "Type K washer thermocouples, 900 C, 6 ft (adapter neck; pot bottom)", "Auber Instruments", "TC-K-WS",
     "https://www.auberins.com/index.php?main_page=product_info&cPath=20_3&products_id=307", 2, 15.85, B5,
     "B′'s B11"),
    ("R18", "Worm clamps for the thermocouples (47-67 mm neck, 62-82 mm end cap rim)", MC, "54225K216 + 54225K217",
     "https://www.mcmaster.com/54225K216/", 1, 25.16, B5, "B′'s B12"),
    ("R19", "2-channel type K meter with 2 alarm relays (the top and bottom alarms)",
     "Auber Instruments", "SYL-2813AC",
     "https://www.auberins.com/index.php?main_page=product_info&cPath=17&products_id=587", 1, 69.99, B5, "B′'s B14"),
    ("R20", "Panel buzzer, meter box, inlet and jacks", "McMaster-Carr, Auber", "B15 + B15b", "", 1, 65.48, B5,
     "B′'s B15 + B15b"),
    ("R21", "ER316L TIG rod 1/16 in, 1 lb (welds W2b and W3)", MC, "7972A501", "https://www.mcmaster.com/7972A501/", 1,
     27.13, B5, "B′'s B16"),
    ("R22", "Leak-check fluid, Snoop 8 oz", "Keep Supply", "MS-SNOOP-8OZ",
     "https://www.keepsupply.com/ms-snoop-8oz-swagelok-snoop-liquid-leak-detector-8-oz-236-ml-bottle", 1, 12.84, B5,
     "B′'s B17"),
    ("R23", "6061 flat bar 3 x 4-1/2 in, 5 in (the weld fixture, as B′'s)", SM, "p-2378",
     "https://speedymetals.com/p-2378-3-x-4-12-6061-t6511-aluminum-extruded.aspx", 1, 76.00, B5, "B′'s B18"),
    ("R24", "Hydro-test rig (gauge, relief valve, ball valve, tees, nipples, hose adapter); the lid closes the pot, "
            "with a 1/4 x 1/8 NPT bushing from shop stock", "SupplyHouse, McMaster-Carr", "B14b", "", 1, 290.00, B5,
     "B′'s B14b"),
    ("R25", "Secondary restraint: eye bolt and stainless lanyard to the pot (by hand only; the robot holds the pot)",
     MC, "8891T72 + 30345T259", "https://www.mcmaster.com/8891T72/", 1, 37.19, B5, "B′'s B22"),
]

ROBOT = [
    ("T1", "Vented-chamber interlock: pressure/vacuum switch, -1 to +1 bar g, 2 outputs (to a UR digital input: "
           "unlock only when vented)", "AutomationDirect (ProSense)", "EPS25-V14-1001",
     "https://www.automationdirect.com/adc/shopping/catalog/process_control_-a-_measurement/pressure_sensors/pressure_switches/eps25-v14-1001",
     1, 360.00, D, "check its proof pressure against +1.2 bar"),
    ("T2", "Locked check: inductive sensor M12, PNP N.O., 3 mm, 0-150 C, on a bracket off the machine's frame (not "
           "the adapter's neck, which reaches 346 C in a 100 g hang-up), looking at a ferritic (430) screw in the "
           "collar's OD that faces it only at 45 deg; the collar's outside peaks at 93 C", "AutomationDirect "
           "(Contrinex)", "DW-HD-603-M12-200", "https://www.automationdirect.com/pn/DW-HD-603-M12-200", 1, 226.00, D,
     "the bracket's fixing point is measurement 28"),
    ("T3", "Bottom thermocouples that stay on the machine: two washer thermocouples on a spring-plunger bracket "
           "behind the pot (they touch the end cap; the pot slides away from them). One goes to R19's second alarm "
           "in place of the pot's own; the other to T3b", "Auber Instruments", "TC-K-WS",
     "https://www.auberins.com/index.php?main_page=product_info&cPath=20_3&products_id=307", 2, 15.85, B5,
     "the bracket and plunger from shop stock"),
    ("T3b", "The 'cool' check: type K to 4-20 mA transmitter, 0-1000 F, on the second T3 thermocouple, into one of "
            "the UR control box's analog inputs (24 V from the box), so the robot reads the pot's temperature itself "
            "before it unlocks; in R20's meter box", "AutomationDirect (ProSense)", "XTH2-01000F-K",
     "https://www.automationdirect.com/pn/XTH2-01000F-K", 1, 102.00, D, "head-mount; R19's two relays stay the alarms"),
    ("T4", "Bonding cables: the lid station and the pot stand, each to the atomizer's bonding point (the arm's "
           "pedestal is bonded through its own ground, sheet item F6)", MC, "6955K5",
     "https://www.mcmaster.com/6955K5/", 2, 47.44, D, ""),
    ("T5", "Fingertips (pair); the lid station (the fork's three plates, welded, with a 6 mm dowel at the back that "
           "keys the lid's notch, on an arm, a 30 x 40 post and a 200 x 200 foot); the pot stand (a plate with two "
           "nests, on a post): 6061 and a dowel from shop stock, after PETG fit prints of the fingertips and the "
           "fork on the lab's printers", "shop stock", "", "", 1, None, "", "not priced"),
    ("T9", "The arm's pedestal: steel tube about 200 x 200 x 6, welded to a 450 x 450 x 20 foot plate and a top plate "
           "drilled to the UR10e's base pattern, with four concrete anchors sized to the loads in the README (the "
           "slab is sheet item F4)", "shop-built", "", "", 1, None, "", "not priced; no quote asked"),
]
OPTIONAL = [
    ("T6", "Tool changer, robot side, only if the arm swaps tools (manual release)", "Vention (OnRobot)",
     "Quick Changer", "https://vention.com/parts/onrobot-tool-changer-robot-side-1242", 1, 622.00, D, ""),
    ("T7", "Tool changer, tool side", "Vention (OnRobot)", "Quick Changer",
     "https://vention.com/parts/onrobot-tool-changer-tool-side-2741", 1, 622.00, D, ""),
    ("T8", "Robotiq 2F-85: byu-vcl's cell has one; buying another", "Robotiq", "2F-85",
     "https://palletizing.robotiq.com/buy-robotiq-grippers-direct-adaptive-plug-and-play-cobot-grippers", 1, 5240.00,
     D, "MSRP 'from', on a promotion page"),
]


def table(rows):
    out = ["| Line | Item | Vendor | Part no. | Qty | Unit (USD) | Ext. (USD) | Checked | Note |",
           "|---|---|---|---|---:|---:|---:|---|---|"]
    tot = 0.0
    for ln, item, ven, pn, url, q, u, chk, note in rows:
        ext = None if u is None else round(q * u, 2)
        tot += ext or 0.0
        pn_s = f"[{pn}]({url})" if url and pn else pn
        q_s = f"{q:g}" + (" in" if ven == SM and q != 1 else "")
        out.append(f"| {ln} | {item} | {ven} | {pn_s} | {q_s} | {'' if u is None else f'{u:,.2f}'} | "
                   f"{'' if ext is None else f'{ext:,.2f}'} | {chk} | {note} |")
    out.append(f"| | **Total** | | | | | **{tot:,.2f}** | | |")
    return out, round(tot, 2)


def main():
    m, tm = table(MANUAL)
    r, tr = table(ROBOT)
    o, to = table(OPTIONAL)
    L = ["# Twist-collar cup: bill of materials (not the current plan)", "",
         "**Not the current plan** (PR 647, 2026-12-28): the all-catalog cup replaced the twist collar. Its parts "
         "list is [`catalog/BOM.md`](catalog/BOM.md).", "",
         "Generated by `robot/bom_r.py`. Public catalog prices, one unit as listed, before shipping, tax and cut fees. "
         "The Checked column is the day each price was read: 2026-12-05 lines are B′'s (`../BOM.md`, through a lab "
         "Pi), and 2026-12-23 lines were read for this folder (McMaster's through a lab Pi again). Speedy Metals bar "
         "is its per-inch base price times the length bought; a cut piece's total shows only in the cart. Two lines "
         "are search-listing prices, because Zoro blocks page reads. Nothing was ordered or quoted. The machining is "
         "the lab's own shop, as for B′, and is not priced: the collar's three helical slots need a 4th axis or a "
         "rotary table on the mill.", "",
         f"## Manual now: the cup, by hand, ${tm:,.2f}", "",
         "Everything for the cup on the machine, used by hand from January: adapter, pot, collar, lid, seals, and "
         "B′'s alarms, test gear and fixture. Lines R14-R25 are B′'s own lines, unchanged. B′'s 3 in ferrule, "
         "tri-clamp, gaskets, tri-clamp caps and copper chill ring drop out: the spigot ring, collar and lid replace "
         "them.", ""] + m + [
         "", f"## Robot later: what the UR10e adds, ${tr:,.2f}", "",
         "The interlocks, the sensors that let the robot check its work, bonding for the fixed stands, the "
         "tooling, and the arm's pedestal. "
         "The adapter and pot don't change; the collar gets one tapped hole in its OD for T2's target, a 430 "
         "stainless set screw from shop stock.", ""] + r + [
         "", f"## Optional, not in either total: ${to:,.2f}", ""] + o + [
         "", f"**Cup by hand ${tm:,.2f}; with the robot's additions ${tm + tr:,.2f}.** For comparison, B′ is "
         "$1,228.15 (`../BOM.md`).", ""]
    (HERE / "BOM.md").write_text("\n".join(L))
    print(f"manual {tm:.2f}, robot {tr:.2f}, optional {to:.2f}")


if __name__ == "__main__":
    main()
