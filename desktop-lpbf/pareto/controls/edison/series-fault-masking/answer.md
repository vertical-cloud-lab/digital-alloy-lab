Question: Rubber-duck check on fault masking in a laser safety interlock chain for a small lab-built laser powder bed fusion machine (a 300 W Class 4 fiber laser in an enclosure), built by a university team. Please answer with sources (standards guidance, safety-component makers' application notes, IFA/BGIA reports, papers), and separate what a source states from estimates.

The chain: one two-channel safety relay with cross-monitoring and manual reset (Omron G9SE-201, or a Dold LG5925), whose two input channels each run through the NC contacts of every device in series (potential-free contacts): an E-stop, a key switch, one lid tongue switch (direct opening), a beam-tube tongue switch, and two NC bimetal temperature switches used as a stray-beam backstop. A glovebox version adds three more tongue switches: a steel cover over the viewing window and two glove-port caps. That makes 7 or 10 devices in series. In use the lid opens a few times a day; the caps, cover and E-stop are opened rarely (the caps only when the gloves are used, less than once a day, often both caps together). Our exhaustive model of the chain shows every single fault is safe, and a stuck contact is caught only when its device opens alone; opening two devices together hides it.

1. ISO/TR 24119:2015 (fault masking, serial connection of interlocking devices with potential-free contacts): what does its simplified method give as the maximum diagnostic coverage (DC) for such a series chain, as a function of the number of frequently operated movable guards and the number of additional guards, and what operating frequency counts as "frequently" (for example, more than once an hour)? Many makers' guides (Pilz, Schmersal, Euchner, Sick, Rockwell, IFA) reproduce the table; please quote the values and give the source.
2. For our chain (7 or 10 devices, at most one opened frequently), what DC and hence what Performance Level (ISO 13849-1, Category 3 or 4) can the guard function claim? Which measures raise it: giving each guard its own input on a configurable safety relay (e.g. Banner SC10-2roe), a daily proof test of each device opened alone, a procedure to open the two caps one at a time, or devices with integrated monitoring (coded electronic switches with OSSD outputs)?
3. Do NC bimetal temperature switches used as a stray-beam backstop count as interlocking devices in this sense, and is it accepted practice to put them in the same series chain as the guard switches?

Keep to these three questions, cite sources, and say where nothing published exists.

## 1. ISO/TR 24119:2015 simplified method

ISO/TR 24119 addresses **fault masking in serially connected, potential-free contacts of interlocking devices associated with guards**. Its simplified method gives a *maximum achievable diagnostic-coverage (DC) class*, not the measured DC of a particular installation. Kasprzyczak (2023), Table 1, reproduces the following values from the report. (kasprzyczak2023commonerrorsin pages 4-9, kasprzyczak2023commonerrorsin pages 9-12, kasprzyczak2023commonerrorsin media 27543639)

| Frequently used movable guards | Additional movable guards | Maximum achievable DC |
|---:|---:|:---|
| 0 | 2–4 | Medium |
| 0 | 5–30 | Low |
| 0 | >30 | None |
| 1 | 1 | Medium |
| 1 | 2–4 | Low |
| 1 | ≥5 | None |
| >1 | ≥0 | None |


*Table: A guard is “frequently used” when operated more than once per hour; if more than one operator can open separate guards, increase that count by one. The additional-guard count may be reduced by one where minimum separation exceeds 5 m or no additional guard is directly reachable; notwithstanding the table, foreseeable simultaneous opening during normal operation or servicing limits DC to **None**. (kasprzyczak2023commonerrorsin pages 4-9, kasprzyczak2023commonerrorsin pages 9-12, kasprzyczak2023commonerrorsin media 27543639)*

The definition is **more than once per hour**, not merely a few openings per day. The table also says to increase the frequent-guard count by one if more than one operator can open separate guards; it permits a specified one-guard reduction in the additional-guard count for separation exceeding 5 m or lack of direct reachability. Most importantly, its footnote overrides *every* tabulated value: if masking is foreseeable—for example, multiple guards are open together in normal operation or servicing—DC is **None**. These are source-stated conditions, not estimates of failure probability. (kasprzyczak2023commonerrorsin pages 9-12, kasprzyczak2023commonerrorsin media 27543639)

## 2. Applying it to this chain and the proposed changes

**Count guards, not all contacts.** On the stated description, the base machine has **two** tongue-switched guards; the glovebox has **five** if the window cover and both caps are in fact movable guards. The E-stop, key and two temperature switches do not become guard interlocks merely by sharing their series wiring. Because a lid opened a few times daily does not meet the report’s *more-than-hourly* definition, the conditional table results are **Medium** for two guards and **Low** for five guards, with zero frequently operated guards. Even *if* the lid were reclassified as frequently used, one frequent plus one additional guard is **Medium**, and one frequent plus four additional guards is **Low**. Thus treating **7 or 10 total contacts** as **7 or 10 guards** and reading **None** directly from the guard-count rows would misapply this table. The non-guard contacts still present real, separately unquantified masking opportunities; these table entries do **not** rate the complete mixed chain. (kasprzyczak2023commonerrorsin pages 4-9, kasprzyczak2023commonerrorsin pages 9-12)

There is a more decisive condition in the described glovebox use: **both caps are often opened together**. If they are movable guards, this is foreseeable simultaneous opening, and footnote (d) limits the *guard-interlock* DC to **None**, irrespective of the Low entry above. Whether opening the beam tube together with another guard during service likewise triggers the footnote requires the actual operating procedure. If the caps are removable *fixed* guards rather than movable guards, their classification and the simplified-method count need reassessment; their contacts do not thereby acquire independent diagnostics. (kasprzyczak2023commonerrorsin pages 9-12, kasprzyczak2023commonerrorsin media 27543639)

**DC is not a Performance Level.** The BGIA/IFA machinery-control report requires at least Low *average* DC (DCavg) for its Category 3 architecture and High DCavg for Category 4, alongside the respective fault-behaviour, reliability and common-cause requirements. It explicitly notes, in a Category 4 circuit example, that multiple mechanical position switches for different protective devices must **not be cascaded**, because switch faults otherwise cannot be detected. A single-fault-safe exhaustive model therefore does not establish Category 4: an undetected first fault can remain until a second fault defeats the function. Where the foreseeable-simultaneous-opening rule assigns **None**, this simplified guard assessment does not support a Category 3 or 4 diagnostic claim. Where its ceiling is Medium or Low, that ceiling *alone* proves neither Category 3 nor a particular PL; the complete input–logic–output safety function, including the laser-disable elements, needs validation. No numerical PL for this machine follows from the stated facts or from the safety relay’s own rating. (annex2009safetyrelatedblockdiagram pages 63-66, annex2009safetyrelatedblockdiagram pages 69-72, annex2009safetyrelatedblockdiagram pages 266-269, annex2009safetyrelatedblockdiagram pages 77-79)

The proposed measures have different evidential weight:

- **Separate monitored input per guard:** removes the particular ambiguity in which opening one guard hides another guard’s contact transition, *provided* each guard’s channels are independently evaluated and a detected fault inhibits restart. This is an architectural recommendation, not a demonstrated PL for the named Banner model or an assertion that its input capacity suffices; controller configuration, wiring, common-cause faults and outputs still require validation. BGIA’s non-cascaded Category 4 example supports the underlying distinction. (annex2009safetyrelatedblockdiagram pages 266-269, annex2009safetyrelatedblockdiagram pages 69-72)
- **Daily, one-at-a-time proof test:** may expose a stuck contact *if the test actually checks each channel and rejects a discrepancy*. It does not by itself alter the series wiring or establish a DC percentage or category. BGIA says demand-triggered detection depends on demand frequency and that effective manual tests require substantial organisational discipline; it gives one test per shift as a practical two-channel example, **not** as a blanket certification of this procedure. (annex2009safetyrelatedblockdiagram pages 77-79)
- **Open caps one at a time:** could avoid the *specified simultaneous-opening scenario* if it is reliably followed in normal use **and service**. It cannot make the five-guard Low ceiling High, and a written instruction does not demonstrate that other simultaneous-opening scenarios are unforeseeable. This is an application-specific inference from footnote (d), not a published DC credit for cap sequencing. (kasprzyczak2023commonerrorsin pages 9-12, kasprzyczak2023commonerrorsin media 27543639)
- **Individually diagnostic, appropriately certified coded electronic interlocks with OSSD outputs:** can avoid relying on a series string of undiagnosed mechanical contacts, subject to their specified wiring, fault response and validated system architecture. Kasprzyczak notes that integrated-diagnostic interlocks can support PL d/e in suitable series applications, but explicitly requires checking the manufacturer’s documentation. **OSSD labeling or coding alone does not assign PL e to this machine.** (kasprzyczak2023commonerrorsin pages 4-9)

## 3. The bimetal switches

**No:** an NC bimetal temperature switch sensing a thermal backstop is not a guard-position interlocking device for purposes of the ISO/TR 24119 **guard-count table**. Nor does that table establish DC for the key or E-stop. **That is a scope distinction, not an exemption from fault analysis.** In the proposed wiring, an open thermal contact can conceal a guard’s transition—and vice versa—at the relay’s common inputs; a thermal contact stuck closed also needs a credible test that makes the sensor reach its trip condition. Those consequences follow from the stated series-circuit model, rather than from a published ISO/TR percentage for bimetals. The BGIA report calls for assessing the actual safety function and its components, diagnostics and fault behaviour, rather than transferring a component or illustrative circuit’s PL to another design. (kasprzyczak2023commonerrorsin pages 9-12, annex2009safetyrelatedblockdiagram pages 77-79, annex2009safetyrelatedblockdiagram pages 131-133)

I found **no published standard provision, IFA example, or safety-component application note in the retrieved material that validates—or categorically prohibits—two NC bimetal stray-beam switches in this same undifferentiated series string with the guards**. Nor did I find published trip-time, thermal-coupling or dangerous-failure data for *these* switches as a 300 W laser stray-beam detector. Consequently it would be unsound to call the arrangement established accepted practice, or to assign its thermal-protection function a DC or PL. Treat thermal detection as a separately specified and validated safety function, preferably with individually observable inputs, and establish sensor suitability, trip response and the complete laser shut-off path for the actual hazard. That last design direction is an **engineering recommendation**, not a source-stated requirement that every temperature device must have its own relay. (annex2009safetyrelatedblockdiagram pages 131-133, annex2009safetyrelatedblockdiagram pages 197-201, trojanek2019laserfacilitysafety pages 1-2)

References

1. (kasprzyczak2023commonerrorsin pages 4-9): Leszek Kasprzyczak. Common errors in machine safety-related control systems and methods of their elimination. Journal of Konbin, 53:141-151, Sep 2023. URL: https://doi.org/10.5604/01.3001.0053.9063, doi:10.5604/01.3001.0053.9063. This article has 1 citations.

2. (kasprzyczak2023commonerrorsin pages 9-12): Leszek Kasprzyczak. Common errors in machine safety-related control systems and methods of their elimination. Journal of Konbin, 53:141-151, Sep 2023. URL: https://doi.org/10.5604/01.3001.0053.9063, doi:10.5604/01.3001.0053.9063. This article has 1 citations.

3. (kasprzyczak2023commonerrorsin media 27543639): Leszek Kasprzyczak. Common errors in machine safety-related control systems and methods of their elimination. Journal of Konbin, 53:141-151, Sep 2023. URL: https://doi.org/10.5604/01.3001.0053.9063, doi:10.5604/01.3001.0053.9063. This article has 1 citations.

4. (annex2009safetyrelatedblockdiagram pages 63-66): B Annex. Safety-related block diagram and fmea. Unknown journal, 2009.

5. (annex2009safetyrelatedblockdiagram pages 69-72): B Annex. Safety-related block diagram and fmea. Unknown journal, 2009.

6. (annex2009safetyrelatedblockdiagram pages 266-269): B Annex. Safety-related block diagram and fmea. Unknown journal, 2009.

7. (annex2009safetyrelatedblockdiagram pages 77-79): B Annex. Safety-related block diagram and fmea. Unknown journal, 2009.

8. (annex2009safetyrelatedblockdiagram pages 131-133): B Annex. Safety-related block diagram and fmea. Unknown journal, 2009.

9. (annex2009safetyrelatedblockdiagram pages 197-201): B Annex. Safety-related block diagram and fmea. Unknown journal, 2009.

10. (trojanek2019laserfacilitysafety pages 1-2): P TROJANEK, M REHAKOVA, and P CRHA. Laser facility safety control system. Unknown journal, 2019.
