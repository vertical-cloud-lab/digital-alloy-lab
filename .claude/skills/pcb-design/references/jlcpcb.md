# JLCPCB

**Files.** Gerber and drill zip, BOM (Comment, Designator, Footprint, LCSC part number) and CPL (Designator, Mid X, Mid Y, Layer, Rotation). JLCPCB's part library often uses a different zero rotation from KiCad's, so rotations usually need corrections per part. Common errors: off by 90° or 180° (a SOT-23 can look fine at 180°), Y with the wrong sign or offset, a connector placed by pin 1 instead of its center, and LEDs whose pad 1 is the anode.

**Check placement** by laying the EasyEDA/LCSC footprint of each ordered part on the pads using the CPL. If those records are blocked, use the placement preview in the checker or the order page, or say this wasn't done.

**Stock and price.** Check stock for boards × quantity on the order day. Extended parts each add a loading fee. Economic assembly is cheaper but excludes some parts and options. Tariff and shipping can add half again to a small order, so compare totals, not merchandise.

**JLCDFM** (jlcdfm.com), the free checker. If a terms prompt appears, leave it to the user.
- *PCB DFM:* upload the zip, then "DFM check".
- *SMT DFM:* "BOM match" opens a new window. If a browser tool can't follow it, open `https://jlcdfm.com/bomMatch?pcbUploadFileId=<id from the viewer URL>`. Upload BOM and CPL, Process, Next, look over the placement, Save & Close, reload the viewer, then "DFM check". It offers to "re-analyze" even the first time: Confirm.
- Lists show at most 50 results per layer or item, so read the total in the note.
- *Usually serious:* "Via placed within a pad", "Lead to hole distance" at 0 mm, collision warnings.
- *Often harmless, but look:* vias in mounting-hole rings, a via close to its own pad, square pins measured corner to corner (compare with the maker's recommended hole first), thermal pads compared with one of several paste openings, castellated modules, connectors that overhang the edge on purpose, silkscreen over pads.

**Hold emails.** JLCPCB pauses an order when its engineers find a problem and usually offers "accept the risk" or "cancel and resubmit". Give the user the cost, delay and risk of each, and draft the reply for them to send.
