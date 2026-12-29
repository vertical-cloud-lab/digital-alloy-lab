# The trace analyzer's sample pump: what the maker and one seller say (audit 8, last pass)

Read on Dec 29, 2026, about 01:52 UTC. Nothing was bought, and no seller was contacted.

## The maker's user manual

Alpha Omega Instruments, "Series 3000 Trace Oxygen Analyzer User Manual", Rev 4.0619, June 2018, 71 pages, as
hosted by a distributor: <https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Manual.pdf> (sha256 of the
file read: `81be100dbe821935722a0bfc88ee5dbb1509e4ee215fe7ad855a4d839940de43`). The file is not copied here.

| where | what it says |
|---|---|
| specifications, sample gas characteristics | "Flow Rate: 1.0 to 2.0 SCFH (0.5 to 1.0 liter/min)"; "Sample Gas Pressure: 0.1 to 1.5 psig (0.007 kg/cm² to 0.1 kg/cm²)" |
| 5.2.7 Gas System Pressure Limits | "Flow rates to the analyzer should be between 0.5 to 1.0 liters per minute, never to exceed 2.0 liters per minute. If the sample pressure is insufficient to move the gas through the sensor housing, a sample pump may be required (Alpha Omega Instruments P/N 3PMP or 3PMPH)." |
| 1.4.8 Sample Pump Option (P/N 3PMP) | "Sample pump designed for applications where the sample is under a slight vacuum (12 in. Hg) or at atmospheric pressure. In either case, the sample pressure is insufficient to transport the sample through the sensor housing." |
| 1.4.6 Flowmeter Option (P/N 3FLM) | "Durable one piece clear acrylic flowmeter with easy to read scale in liters per minute." |
| addendum 3 (block and bleed option), operation, step 3 | "establish the suggested 0.5 slpm (0.2 to 1.2 slpm) sample flow" |

The manual's pump options are 3PMP and 3PMPH, fitted in the analyzer. The repo's row G8 names the PMP-24.
Whether the used unit has a pump or a flow meter is not known until it is unpacked.

## One seller's page for the PMP-24

Instrumart, "AOI PMP-24 Sample Pump", <https://www.instrumart.com/products/45835/aoi-pmp-24-sample-pump>, read
through a page fetch (the lines below are as the fetch returned them; I did not see the page itself):

- "For use in applications with sample pressure from 12 to 14.9 psia (827 to 1027 mbar), 24 VDC."
- "Maximum sample line limit of 25ft (7.6m)."
- an accessory for the maker's Series 2000 and Series 3000 analyzers;
- "$791.00"; "Usually ships in 6-8 weeks."

One seller, one read. No other seller's page for the pump was read, and no stock pump was priced.

## The repo's own lines (PR 294's head, `499a3a4`)

- `budget-35k/decisions.csv`, row G8: later, "at commissioning, only if the box can't push the trace analyzer's
  sample"; gives up: "if the box's 5-10 mbar can't push the sample, the analyzer reads late until the pump is
  bought (1-5 days)".
- `parts.csv`, row G8: "Sample pump for the trace analyzer, if the box's +5-10 mbar can't push 0.1-1.5 psig
  through it", Alpha Omega PMP-24, $0 to $791.
- `control/README.md`: "The analyzer has no pump and wants 0.1-1.5 psig; the box runs at 0.07-0.15 psig, so a
  sample pump may be needed."
- `analysis/argon/README.md`, 3.1: "The blower's outlet (+30 to +45 mbar) can feed the trace O₂ analyzer's
  sample, which the box's pressure can't." No blower is on the Jan 4 list.
- The Jan 4 list, line 234: PTFE tube, 1/4 in. OD x 0.047 in. wall, 25 ft, "trace sample, CB75 tap to G-04".

The estimate of the flow is in `sample-line.md` (`checks/sample_line.py`).
