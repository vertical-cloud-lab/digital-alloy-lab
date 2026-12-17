# Outreach drafts (for Sterling to send; nothing here has been sent)

These are drafts to paste into e-mail. They are addressed by role. Sterling adds the recipients from his own
contacts. The repository is public, so names of individual staff, e-mail addresses, phone numbers, and the hosts'
rates or terms stay out of it.

| File | To | Asks |
|---|---|---|
| [`mines-request.md`](mines-request.md) | Colorado School of Mines: the ADAPT center's facility manager for the FormAlloy X2 and the WAAM cobot | two days on the X2 and one to one and a half on the cobot in February 2027; questions M1–M10 |
| [`utah-request.md`](utah-request.md) | University of Utah, Department of Metallurgical Engineering: the faculty lead of the powder metallurgy group, who lists the InssTek DED unit | two days on the MX-Lab in late January to February 2027; questions U1–U9 |
| [`shipping-and-mta-questions.md`](shipping-and-mta-questions.md) | BYU EHS, BYU research administration (agreements), BYU shipping and receiving | questions E1–E6, R1–R3, S1–S2 |
| [`vendor-rfq-cuni-9010.md`](vendor-rfq-cuni-9010.md) | powder makers' sales teams (for example Continuum Powders and Heeger Materials) | a 2.5 kg custom gas-atomized CuNi 90/10 lot, plus stocked C71500 and Cu |

The question numbers match [`../machines.csv`](../machines.csv), [`../README.md`](../README.md) and the other plan
files. When answers come back, record each as a value in `machines.csv` with the date and "per the host's reply".
Then re-run `plan.py`, which re-centers the ladders on the answered spot size, power and heater.

Keep the replies' prices, rates and agreement terms out of the repo: CLAUDE.md treats them as partner business
specifics. Round any figure that must appear to the nearest $500.

Suggested order (see [`../schedule.md`](../schedule.md)):

1. BYU EHS and research administration first. Their answers set what the letters can promise about SDSs, shipping
   and agreements.
2. Then Utah and Mines in the same week.
3. Then the maker request, in parallel.
