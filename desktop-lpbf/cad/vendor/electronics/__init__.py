"""Electrical parts of the fast-track machines, reconstructed from the makers' CAD, drawings and photos (#352).

Modules: geom (helpers, the Item container, cables routed with true bend radii), catalog (the numbers and where they
come from), din (DIN rail and modular devices), supplies (Mean Well and Zaber power supplies), panel_devices (22 mm
operator devices, 1/16 DIN controllers, the stack light), idec (the interlock station: IDEC's FB box and its XW and
HW operators), enclosures (the control cabinet),
computing (the PC, the RTC4 card, the Pi I/O node), fan (the box fan, its guard and bracket), connectors (D-subs,
IEC, RJ45, USB, M8, cable glands), vendor_cad (the makers' own files, by URL, size and sha256, swapped in from a
local cache). FIDELITY.md grades every part; fetch_vendor.py fetches and checks the makers' files that can't be
committed here; README.md says how to use them.
"""
