# Nitrogen manifold: how it is built today

Supply today: a nitrogen cylinder with a two-stage regulator (REG0) set to 30 psig. REG0 has a built-in relief
valve that opens at 60 psig. REG0 and the cylinder go away when we move to the house line.

New supply: a drop from the building's house nitrogen line, which runs from the liquid-nitrogen tank outside.
Facilities says the line is held at 80 psig nominal; their tank relief is set at 120 psig. The same line feeds two
other labs on our floor.

Flow path (all 1/4 in. OD tubing unless noted):

    supply -> V1 (shutoff) -> F1 (filter) -> tee
        branch A: SV1 (solenoid, glovebox purge) -> FM1 (flowmeter) -> glovebox purge inlet
        branch B: MFC1 (mass flow controller) -> sample line to the tube furnace (0.2 to 2 L/min)
        branch C: NV1 (needle valve) -> FM2 (flowmeter) -> gas-sensor purge (0.5 L/min)

Glovebox purge needs up to 20 L/min for about 2 h after maintenance, normally 0 to 2 L/min. The glovebox's own
pressure limits are +/- 15 mbar (it has an oil bubbler relief on the exhaust).

The room: 4 m x 5 m x 3 m high, about 6 air changes per hour from the building system. No oxygen monitor today.
The manifold sits on the wall behind the glovebox; the tubing runs along the bench at up to about 40 C near the
tube furnace.
