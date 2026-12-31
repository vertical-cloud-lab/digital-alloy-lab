# Kestrel Pressure Systems: MD-02 magnetic stirrer drive, datasheet excerpt (rev. D, 2025)

Magnetically coupled stirrer drive for MR-series reactors. The inner rotor sits in a pressure
housing on the head; the outer magnet ring and motor sit outside it.

| Spec | Value |
|------|-------|
| Coupling torque | 0.25 N·m |
| Speed | 0-1,500 rpm |
| Motor | 24 V DC, 40 W, external supply included |
| Magnets | NdFeB, maximum magnet temperature 120 °C |
| Pressure housing | 316L (HC and TI versions match the vessel), rated to vessel MAWP |
| Bearings | PTFE-graphite, 250 °C with cooling |
| Price | $1,980 |

## Cooling

The drive sits on the head, and the head heats up with the vessel (see the head temperature
table on the MR-100 sheet). NdFeB magnets lose strength above 120 °C and are permanently
demagnetized at higher temperature; the coupling then slips and stirring stops.

- **The CS-02 cooling sleeve is required whenever the vessel is operated above 150 °C.**
- CS-02: water jacket around the drive housing, 1/4 in. hose barbs. Water flow at least
  0.5 L/min at no more than 25 °C, from house water or a recirculating chiller (about 150 W of
  heat removal at 280 °C).
- FS-02 flow switch (closes above 0.3 L/min) for the cooling line; wire it to the HLM-1
  interlock input so that loss of cooling water cuts heater power.

Prices: CS-02 $540 · FS-02 $260
