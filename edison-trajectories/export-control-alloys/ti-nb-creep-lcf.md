# Edison LITERATURE: ti-nb-creep-lcf

Task `ed48d7f4-7a6f-44b8-85e2-03021d00758c`, submitted 2026-11-30T19:43:16+00:00, status success. Full trajectory in [`ti-nb-creep-lcf.json`](ti-nb-creep-lcf.json) (e-mail addresses removed).

## Query

Titanium and niobium alloys made from powder (laser or electron-beam powder bed fusion, or HIP of gas-atomized powder) compared with wrought: (1) For Ti-6Al-4V, Ti-6Al-2Sn-4Zr-2Mo and gamma-TiAl (e.g. Ti-48Al-2Cr-2Nb), what creep or stress-rupture lives are reported at about 450 C under about 200 MPa, and is a 10,000-hour rupture life at 450 C / 200 MPa reached or extrapolated (for example by Larson-Miller)? (2) What low-cycle fatigue lives are reported at about 450 C with a maximum stress near 400 MPa and zero-to-tension loading (R about 0)? (3) For niobium alloy C-103 (Nb-10Hf-1Ti), including AM C-103, what stress-rupture life is reported at 800 C under 400 MPa, and what tensile strength at 800 C? Give numbers, test conditions and citations, and say plainly when no data exist.

## Answer

Question: Titanium and niobium alloys made from powder (laser or electron-beam powder bed fusion, or HIP of gas-atomized powder) compared with wrought: (1) For Ti-6Al-4V, Ti-6Al-2Sn-4Zr-2Mo and gamma-TiAl (e.g. Ti-48Al-2Cr-2Nb), what creep or stress-rupture lives are reported at about 450 C under about 200 MPa, and is a 10,000-hour rupture life at 450 C / 200 MPa reached or extrapolated (for example by Larson-Miller)? (2) What low-cycle fatigue lives are reported at about 450 C with a maximum stress near 400 MPa and zero-to-tension loading (R about 0)? (3) For niobium alloy C-103 (Nb-10Hf-1Ti), including AM C-103, what stress-rupture life is reported at 800 C under 400 MPa, and what tensile strength at 800 C? Give numbers, test conditions and citations, and say plainly when no data exist.

## Evidence at the specified test conditions

**No verified, directly measured rupture life at 450 °C/200 MPa, fatigue life at 450 °C with σmax ≈ 400 MPa and R ≈ 0, or C-103 rupture life at 800 °C/400 MPa was found in the sources examined.** The numerical results below are at *different* test conditions; they should not be presented as answers measured at the requested conditions. A hot-isostatic-pressing (HIP) temperature or pressure is a *processing* condition, not a creep-test condition. (bruno2025creepbehaviorand pages 3-5, bulmer2008themicrostructuresand pages 69-77, alegre2022effectofhip pages 5-7, brizes2026adispersionstrengthenedlowdensity pages 18-21)

### 1. Titanium-alloy creep and stress rupture

| Alloy and route | Reported rupture evidence | What it establishes at 450 °C/200 MPa |
|---|---|---|
| **Ti-6Al-4V, electron-beam powder-bed fusion (EB-PBF)** | Bruno *et al.* measured **519 h at 550 °C/200 MPa**, **376 h at 500 °C/320 MPa**, and **92.7 h at 500 °C/400 MPa**. Their 650 °C/60 MPa test was stopped at **603 h without rupture**. | None is a measurement at 450 °C/200 MPa. The authors fit rupture-time data using a Larson–Miller parameter (LMP), but did **not report a verified 10,000-h rupture at the requested condition**. (bruno2025creepbehaviorand pages 3-5, bruno2025creepbehaviorand pages 5-9) |
| **Ti-6Al-4V, as-built laser powder-bed fusion (L-PBF)** | Viespoli *et al.* tested at **450, 550 and 650 °C**; the eight creep tests had failure times spanning **120 s–655 h**. They describe LMP-versus-stress performance as analogous to forged Ti-6Al-4V. | Their text does not identify a **450 °C/200 MPa** rupture point or give a 10,000-h prediction there. The comparison with forged material is not a matched-condition rupture-life measurement. (viespoli2020creepandhigh pages 5-10, viespoli2020creepandhigh media 74f4346b) |
| **Ti-6Al-2Sn-4Zr-2Mo (Ti-6242), powder-derived or wrought** | An EB-PBF/post-HIP study reports microstructure and tensile properties; a separate wrought-processing comparison concerns **0.2% creep**. | Neither supplies a verified rupture time at **450 °C/200 MPa**, or an evidenced **10,000-h rupture** at that condition. A time to a specified creep strain is not time to fracture. (peterson2008acombinatorialapproacha pages 28-33) |
| **γ-TiAl, Ti-48Al-2Cr-2Nb, gas-atomized powder consolidated by HIP** | Bulmer HIP-consolidated pre-alloyed powder at **1200 °C/200 MPa for 2 h**, then creep-tested the **0%-W base alloy at 760 °C/276 MPa**. Its measured *total creep lives to rupture* were **82.17 h** (unaged), **185.33 h** (aged 8 h), **169.00 h** (stepped-aged), and **246.14 h** (aged 144 h). These are four microstructural conditions, **not** four results at 450 °C. | No measurement or validated 10,000-h extrapolation at **450 °C/200 MPa** follows from those tests. The **200 MPa** in the powder-production procedure is the HIP pressure, not the creep load. (bulmer2008themicrostructuresand pages 69-77, bulmer2008themicrostructuresand pages 148-152, bulmer2008themicrostructuresand pages 155-162) |
| **γ-TiAl, EB-PBF or conventional material** | Published γ-TiAl creep work includes higher-temperature testing; for example, a *different* EB-PBF TiAl alloy, RNT650, reportedly ruptured after **372 h at 800 °C/200 MPa** and **23 h at 800 °C/300 MPa**. | Neither those results nor their alloy identity establishes a Ti-48Al-2Cr-2Nb result at **450 °C/200 MPa**. (baudana2018γtitaniumaluminidealloys pages 266-274) |

**10,000-hour qualification:** None of these sources documents a specimen actually surviving to rupture at **10,000 h, 450 °C/200 MPa**. Bruno *et al.* publish an LMP fit for EB-PBF and L-PBF Ti-6Al-4V, but using that fit outside its measured temperature–stress range would be a **model extrapolation**, not an observed life or a validated 10,000-h rating. No corresponding defensible 10,000-h rupture estimate was established here for Ti-6242 or Ti-48Al-2Cr-2Nb. (viespoli2020creepandhigh pages 5-10, bruno2025creepbehaviorand pages 3-5, bruno2025creepbehaviorand pages 5-9, bulmer2008themicrostructuresand pages 155-162)

### 2. Fatigue near 450 °C, σmax ≈ 400 MPa, R ≈ 0

**No cycles-to-failure value meeting all three conditions was verified for any of the three titanium alloys, whether powder-derived or wrought.** The apparent near matches have materially different loading: Viespoli’s L-PBF Ti-6Al-4V high-temperature fatigue tests were at **600 °C**, under **strain-controlled, fully reversed displacement**, not 450 °C tension-only loading. Alegre *et al.* compared L-PBF, L-PBF-plus-HIP and wrought Ti-6Al-4V at **20 °C, R = 0.1, 15 Hz**; their **850 °C/200 MPa** refers to the *HIP treatment*. Cho *et al.* tested EB-PBF Ti-48Al-2Cr-2Nb at room temperature and **1023 K (750 °C)**, **R = −1, 10 Hz**, reporting applied stress as an **amplitude**. These lives or strengths cannot be relabelled as lives at 450 °C, σmax = 400 MPa, R = 0. (viespoli2020creepandhigh pages 5-10, cho2018influenceofunique pages 6-10, alegre2022effectofhip pages 5-7)

For Ti-6242, a laser-*shock-peening* fatigue study used wrought specimens at **room temperature and R = 0.1**; laser shock peening is not laser powder-bed fusion, and that study does not supply the requested high-temperature life. (ramakrishnan2012astudyof pages 49-54)

### 3. C-103 (Nb–10Hf–1Ti): 800 °C strength versus 800 °C/400 MPa rupture

**Stress rupture:** No measured time to rupture at **800 °C/400 MPa** was verified for either wrought or additively manufactured C-103. A NASA rapid-rupture comparison instead tested at **1093 °C** and stresses beginning at **20.7 MPa**; its cited **21.4 h** result belongs to a *different, oxide-dispersion-strengthened low-density Nb alloy*, not C-103. That nonstandard, oxidation-sensitive result cannot supply a C-103 life at 800 °C/400 MPa. (brizes2026adispersionstrengthenedlowdensity pages 15-18, brizes2026adispersionstrengthenedlowdensity pages 18-21)

**Tensile strength:** Fayyazi *et al.* compare L-PBF and conventionally rolled C-103 by electrically heated tensile tests in **argon**, at approximately **10⁻⁴ s⁻¹**. Their published **800 °C values are graphical, not tabulated**: Figure 17 supports only rough readings of **L-PBF ultimate tensile strength (UTS) ≈ 400 MPa and rolled UTS ≈ 240 MPa**; corresponding yield-strength readings are approximately **350 and 120 MPa**, respectively. Treat these as *low-precision plot estimates*, not certified design allowables. Their explicitly tabulated **557 MPa AM UTS versus 420 MPa conventional UTS** are **room-temperature** comparisons and must not be used as 800 °C strengths. An independent compilation plots conventional C-103 near **300 MPa UTS around 850 °C**; differences between sources and processing conditions reinforce the uncertainty of assigning a single exact 800 °C value. Crucially, **a short-duration UTS near 400 MPa is not evidence of any positive long-term life under a sustained 400-MPa load**. (fayyazi2025niobium(nb)base pages 8-9, fayyazi2025niobium(nb)base pages 9-11, fayyazi2025niobium(nb)base media c82e039e, brizes2026adispersionstrengthenedlowdensity pages 18-21, brizes2026adispersionstrengthenedlowdensity media 74b30058)

References

1. (bruno2025creepbehaviorand pages 3-5): M. Bruno, L. Esposito, I. di Criscio, R. Borrelli, and S. Franchitti. Creep behavior and model comparison for ti–6al–4v alloy produced via electron beam powder bed fusion. Metallurgical and Materials Transactions A, 56:5006-5015, Sep 2025. URL: https://doi.org/10.1007/s11661-025-07953-8, doi:10.1007/s11661-025-07953-8. This article has 2 citations.

2. (bulmer2008themicrostructuresand pages 69-77): Scott Bulmer. The microstructures and mechanical properties of powder metallurgy (pm) ti-48a1-2cr-2nb-(0-1)w. Unknown journal, 2008. URL: https://doi.org/10.22215/etd/2008-07713, doi:10.22215/etd/2008-07713.

3. (alegre2022effectofhip pages 5-7): J.M. Alegre, A. Díaz, R. García, L.B. Peral, and I.I. Cuesta. Effect of hip post-processing at 850 °c/200 mpa in the fatigue behavior of ti-6al-4v alloy fabricated by selective laser melting. International Journal of Fatigue, 163:107097, Oct 2022. URL: https://doi.org/10.1016/j.ijfatigue.2022.107097, doi:10.1016/j.ijfatigue.2022.107097. This article has 99 citations and is from a domain leading peer-reviewed journal.

4. (brizes2026adispersionstrengthenedlowdensity pages 18-21): Eric Brizes, Timothy Smith, Christopher Kantzos, Justin Milner, Rebekah Webster, Aurelia Moriyama-Gurish, and Doyle Weishar. A dispersion-strengthened low-density niobium alloy and its elevated temperature mechanical performance. Unknown journal, Sep 2026. URL: https://doi.org/10.64631/zcym1460, doi:10.64631/zcym1460.

5. (bruno2025creepbehaviorand pages 5-9): M. Bruno, L. Esposito, I. di Criscio, R. Borrelli, and S. Franchitti. Creep behavior and model comparison for ti–6al–4v alloy produced via electron beam powder bed fusion. Metallurgical and Materials Transactions A, 56:5006-5015, Sep 2025. URL: https://doi.org/10.1007/s11661-025-07953-8, doi:10.1007/s11661-025-07953-8. This article has 2 citations.

6. (viespoli2020creepandhigh pages 5-10): Luigi Mario Viespoli, Stefano Bressan, Takamoto Itoh, Noritake Hiyoshi, Konda Gokuldoss Prashanth, and Filippo Berto. Creep and high temperature fatigue performance of as build selective laser melted ti-based 6al-4v titanium alloy. Engineering Failure Analysis, 111:104477, Apr 2020. URL: https://doi.org/10.1016/j.engfailanal.2020.104477, doi:10.1016/j.engfailanal.2020.104477. This article has 79 citations and is from a peer-reviewed journal.

7. (viespoli2020creepandhigh media 74f4346b): Luigi Mario Viespoli, Stefano Bressan, Takamoto Itoh, Noritake Hiyoshi, Konda Gokuldoss Prashanth, and Filippo Berto. Creep and high temperature fatigue performance of as build selective laser melted ti-based 6al-4v titanium alloy. Engineering Failure Analysis, 111:104477, Apr 2020. URL: https://doi.org/10.1016/j.engfailanal.2020.104477, doi:10.1016/j.engfailanal.2020.104477. This article has 79 citations and is from a peer-reviewed journal.

8. (peterson2008acombinatorialapproacha pages 28-33): BH Peterson. A combinatorial approach to the development of a creep resistant beta titanium alloy. Unknown journal, 2008.

9. (bulmer2008themicrostructuresand pages 148-152): Scott Bulmer. The microstructures and mechanical properties of powder metallurgy (pm) ti-48a1-2cr-2nb-(0-1)w. Unknown journal, 2008. URL: https://doi.org/10.22215/etd/2008-07713, doi:10.22215/etd/2008-07713.

10. (bulmer2008themicrostructuresand pages 155-162): Scott Bulmer. The microstructures and mechanical properties of powder metallurgy (pm) ti-48a1-2cr-2nb-(0-1)w. Unknown journal, 2008. URL: https://doi.org/10.22215/etd/2008-07713, doi:10.22215/etd/2008-07713.

11. (baudana2018γtitaniumaluminidealloys pages 266-274): G Baudana. Γ-titanium aluminide alloys for aircraft and automotive engine components applications processed by electron beam melting. Unknown journal, 2018.

12. (cho2018influenceofunique pages 6-10): Ken Cho, Ryota Kobayashi, Jong Yeong Oh, Hiroyuki Y. Yasuda, Mitsuharu Todai, Takayoshi Nakano, Ayako Ikeda, Minoru Ueda, and Masao Takeyama. Influence of unique layered microstructure on fatigue properties of ti-48al-2cr-2nb alloys fabricated by electron beam melting. Intermetallics, 95:1-10, Apr 2018. URL: https://doi.org/10.1016/j.intermet.2018.01.009, doi:10.1016/j.intermet.2018.01.009. This article has 99 citations and is from a peer-reviewed journal.

13. (ramakrishnan2012astudyof pages 49-54): G Ramakrishnan. A study of thermal stability of residual stresses and fatigue life of laser shock peened ti-6al-2sn-4zr-2mo alloy. Unknown journal, 2012.

14. (brizes2026adispersionstrengthenedlowdensity pages 15-18): Eric Brizes, Timothy Smith, Christopher Kantzos, Justin Milner, Rebekah Webster, Aurelia Moriyama-Gurish, and Doyle Weishar. A dispersion-strengthened low-density niobium alloy and its elevated temperature mechanical performance. Unknown journal, Sep 2026. URL: https://doi.org/10.64631/zcym1460, doi:10.64631/zcym1460.

15. (fayyazi2025niobium(nb)base pages 8-9): B Fayyazi, S Lenka, T Wagstaff, and A Rapoport. Niobium (nb) base alloy powders for high-temperature additive manufacturing. Unknown journal, 2025.

16. (fayyazi2025niobium(nb)base pages 9-11): B Fayyazi, S Lenka, T Wagstaff, and A Rapoport. Niobium (nb) base alloy powders for high-temperature additive manufacturing. Unknown journal, 2025.

17. (fayyazi2025niobium(nb)base media c82e039e): B Fayyazi, S Lenka, T Wagstaff, and A Rapoport. Niobium (nb) base alloy powders for high-temperature additive manufacturing. Unknown journal, 2025.

18. (brizes2026adispersionstrengthenedlowdensity media 74b30058): Eric Brizes, Timothy Smith, Christopher Kantzos, Justin Milner, Rebekah Webster, Aurelia Moriyama-Gurish, and Doyle Weishar. A dispersion-strengthened low-density niobium alloy and its elevated temperature mechanical performance. Unknown journal, Sep 2026. URL: https://doi.org/10.64631/zcym1460, doi:10.64631/zcym1460.
