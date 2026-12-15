> 1. **Prepare specimens.** Make 10 mm-diameter aluminum-alloy discs, preferably 0.5–0.6 mm thick, by laser cutting or EDM. Measure each disc’s mass and thickness. For powder tests, machine an integral shallow cup whose rim sets a nominal 100 µm powder layer. (pqac-00000002, pqac-00000004)
>
> 2. **Control surface condition.** Apply one documented grinding grit and direction to every bare specimen; ultrasonically clean with a suitable solvent, dry, and minimize storage before testing. Record roughness and preparation-to-test time because native oxide, roughness, and defects can substantially increase aluminum absorption. (pqac-00000007, pqac-00000023, pqac-00000027)
>
> 3. **Thermally isolate the disc.** Support it at minimal contact points in a porous-alumina holder; Trapp et al. used material with thermal conductivity about 0.14 W·m⁻¹·K⁻¹ at 25 °C. Operate under controlled argon flow and use the same flow for every run. (pqac-00000002, pqac-00000004)
>
> 4. **Attach sensors.** Spot-weld two fine, bare-wire Type-K thermocouples—about 76 µm wire—to the rear face: one at the center and one approximately 3 mm off-center. Use thin, long leads to minimize conductive loss and verify that both channels agree after equilibration. (pqac-00000002, pqac-00000003)
>
> 5. **Acquire baseline data.** Record both temperatures at ≥14 Hz for a total window of approximately 60 s, including a stable pre-laser baseline. Record a hardware trigger defining the laser-event time, \(t_0\). (pqac-00000005)
>
> 6. **Scan the specimen.** Calibrate delivered power at the work plane, spot size, and galvo speed. Produce a centered 5–6 mm single track at the selected power and speed; incident energy is \(E_{in}=P L/v\). Keep acceleration and laser-on/off transients outside the analyzed track where possible. (pqac-00000002, pqac-00000003)
>
> 7. **Correct for equilibration and losses.** After the rear-face temperatures converge at \(t_1\), fit the post-heating decay for \(t>t_1\) with an exponential model and extrapolate it backward to \(t_0\). Use the extrapolated equilibrated temperature \(T_{1,corr}\), not the raw thermocouple maximum. Thin-disc equilibration can take several seconds; Trapp et al. reported as much as 12 s for low-conductivity steel. (pqac-00000002, pqac-00000005)
>
> 8. **Calculate absorbed energy and effective absorptivity.** Evaluate \(Q_{abs}=m\int_{T_0}^{T_{1,corr}} C_p(T)\,dT\), then \(A_{eff}=Q_{abs}/E_{in}=Q_{abs}/(P L/v)\). Use alloy-specific, temperature-dependent heat capacity and include the uncertainties of mass, power, speed, length, thermocouples, heat capacity, and fit extrapolation. (pqac-00000002, pqac-00000003)
>
> 9. **Treat heat losses consistently.** With the porous holder and fine wires, holder and lead conduction are normally negligible compared with convective and radiative cooling. Correct cooling during thermal equilibration through the backward exponential extrapolation; keep gas flow, chamber geometry, and specimen mounting unchanged. (pqac-00000002, pqac-00000003)
>
> 10. **Measure bare surfaces first.** At each speed, sweep power from nonmelting/conduction conditions toward the 200 W system limit, using a fresh track area for every exposure. Report absorptivity together with the observed regime—unmelted, conduction melting, transition, or keyhole—rather than as one material constant. (pqac-00000001, pqac-00000007, pqac-00000008)
>
> 11. **Measure powder layers separately.** Fill the cup with the alloy powder, level it flush with the 100 µm rim without intentional compaction, and record powder mass or apparent packing fraction. Compare powder-coated and bare discs at identical power, speed, spot, atmosphere, and substrate preparation. Unmelted powder may absorb about twice as strongly as a bare polished surface, but absorptivity can fall sharply when the layer consolidates and then rise again with keyholing. (pqac-00000001, pqac-00000008)
>
> 12. **Validate repeatability.** Repeat every parameter set at least twice. Run one to five tracks at different disc positions and patterns; calculated absorptivity should be insensitive to track number and position after normalization by total incident energy. Trapp et al. reported practical independence from those variables, while a later implementation estimated approximately 8% overall uncertainty. (pqac-00000003, pqac-00000005)


*Blockquote: A build-and-analysis protocol for measuring effective 1070 nm absorptivity of bare aluminum-alloy surfaces and nominal 100 µm powder layers using thermocouple-instrumented, thermally isolated microcalorimeter discs.*
