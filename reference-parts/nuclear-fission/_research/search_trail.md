# Search trail (nuclear fission, issue 576)

How the catalog was searched, what was left out and why, which sources could not be read, and the leads left for a
follow-up run. Written on 2026-12-18 from the run's working notes. The catalog rows cite the sources for every part
they keep; this file covers what is not in them.

## How the parts were found

- Five Edison literature runs (in `../edison/`).
- Web searches split by area: LWR fuel hardware; plant pumps, valves and spares (US utilities, EPRI and vendors;
  Europe; Russia, China, Korea, Japan and India); advanced reactors, national labs, research reactors and the fuel
  cycle. The run's shared web-search budget ran out partway through the gap searches. After that, only pages
  already found, the organizations' own news lists and site search, and local copies were used.
- NRC ADAMS documents from the December 2020 and October 2023 NRC AMT workshops, and the NRC slides at the April 2025
  LWRS meeting.
- Pages that refused the runner were retried through the lab's network on 2026-12-18 (see below).

## Left out on purpose

- **Naval and marine propulsion** (off-limits): the Curtiss-Wright EMD / Sintavia / Bechtel Plant Machinery AM pump
  impeller (US Navy submarine, December 2024); the Naval Nuclear Laboratory PBF condenser part (NRC ML20344A012);
  the reactor door hinges for an aircraft carrier shown in the Lincoln Electric deck (ML23324A242 p.2); the RITM-200
  printed impeller and terminal box (OKBM Afrikantov, Russian Maritime Register approval).
- **Space propulsion and fusion:** BWXT/ORNL EBM molybdenum parts for nuclear thermal propulsion designs; INEST/CAS SLM
  CLAM-steel blanket parts; KSB's fusion components.
- **Not metal AM, or not a part:** ceramic TRISO fuel forms (BWXT BANR); SiC TCR fuel elements (used as context only);
  printed sand molds for castings (many Chinese items); plastic and composite tooling at the Chepetsk plant; the
  RRCAT/BARC LAM-DED stainless-titanium transition joint (a research specimen); coupons in INL's chloride-salt loop;
  PM-HIP electroformed cans (PM-HIP, not AM).
- **Not documented as a printed part:** the NPIC/HBD-350 LPBF heat exchanger (no end use stated, and NPIC also designs
  naval reactors); the TVEL fuel-assembly anti-debris filter (named only as a planned reference part, November 2024);
  the KHNP/KINGS 2020-2022 pump impeller (material and process not stated; noted in the Saeul row); the KITECH utility
  pilot parts (thermal plants); Japan's METI FY2021 AM materials database (specimens only); eVinci heat pipes
  (conventionally made); TerraPower; MITR; Blykalla SEALER pumps.

## Withheld source

An Energiforsk-hosted Ringhals conference deck (November 2024) on a printed anti-vibration support for an
auxiliary-feedwater branch line carries a company confidentiality label on every slide. It was treated as
distribution-limited and not used. It would give the system, pipe size, printer and measured frequencies for the
Ringhals support if its owner confirms it is public.

## Sources that could not be read

Read through the lab's network on 2026-12-18 after refusing the runner, and checked against their rows: World Nuclear
News (Gösgen, StrongHold), Metal AM (Burloak, KHNP), Vattenfall (Ringhals), NEI Magazine (Forsmark), the NRC AMT page
and the ADAMS PDFs.

Still unread (no captcha was solved and no login used):

- Framatome's media pages (`framatome.com/medias/?p=2063` and `?p=2792`): 403, "Maintenance en cours", from the runner
  and through the lab's network.
- Cloudflare checks: NEI's thimble-plugging-device tip page, DirectIndustry's CNNC page, The Chemical Engineer
  (Krško), ORNL's Grade 91 impact page, gain.inl.gov.
- Others: the TopFuel 2018 paper on `old.euronuclear.org` (404); epj-n.org (NUCOBAM paper, DataDome captcha);
  ScienceDirect full texts (KAERI valve, HUST nozzle); nucnet.org (403); edf.fr R&D pages (bot wall).

## Leads for a follow-up

- **Advanced reactors:** Kairos (beyond the ORNL impeller), X-energy, Oklo, Terrestrial, Moltex, ARC, Radiant, newcleo
  (ENEA, LFR), Hexana, Copenhagen Atomics, Holtec SMR-300, Rolls-Royce SMR, Last Energy, Aalo, Deep Fission, Valar,
  China's TMSR (SINAP, GH3535), Russia's BREST and MBIR.
- **Research reactors:** BR2 (SCK CEN), Halden, JHR, OPAL, NIST NCNR, ILL, FRM II, university reactors, and HFIR or ATR
  hardware beyond the cataloged capsules.
- **Fuel cycle:** Sellafield, Orano La Hague and Melox, Springfields, SRS H Canyon, Hanford, INL MFC hot cells,
  Posiva/SKB; NWMO's Mark II used-fuel container (cold-spray copper over the closure weld, a coating, so it may not
  count). Urenco was skipped because of export control.
- **The rest of the 2023 NRC AMT workshop:** its other presentations (ADAMS ML23324A2xx) beyond those cited.
- **Existing rows:** Krško fire-pump data (flow, head, speed) and SNSA reports; the Dukovany impeller's planned
  re-inspection (about late 2024); Gösgen post-irradiation results; the date the Leibstadt bracket was installed.
- **Full texts that could raise grades:** the KAERI valve paper (J. Nucl. Mater. 547, 152812, CC BY-NC-ND); the HUST
  nozzle paper (Mater. Sci. Eng. A 820, 141539); the VVER-TOI baffle paper (Mater. Today Proc. 38, 1946,
  doi 10.1016/j.matpr.2020.09.090); the NUCOBAM paper (EPJ N 2025, doi 10.1051/epjn/2025031); the attachments of
  KAERI's 2022-02-24 release for its other three nickel-alloy prototypes.
- EPRI's DED brief (3002019764) Fig. 2 shows a GMA-DED 316L valve cage and body with no dimensions, plant or date; it
  could become a row if more is found.

## Decisions left to a person

- Whether to keep the patent-only Framatome graded debris filter row, and the representative Gösgen row (its parts are
  not named in any public source).
- Some source URLs (energy.gov slide files in the EPRI rows) carry a presenter's surname in the file name.
- Whether `pnnl-rpmi-ded-316l-marvel-full-scale-ihx-liner` stays its own row or merges into
  `ornl-am-316l-in718-marvel-ihx-liner` (same component, separate builds).
