# First e-mails to AI organizations

One short e-mail per kind of organization. Each target's row in [`ai_users.csv`](ai_users.csv) names its draft
(`email_draft`) and gives an opening sentence written for it (`email_hook`), which replaces
`[Opening sentence]`. With that sentence in place, every e-mail stays under 170 words; `build_ai_users.py`
checks this.

Before sending:

- Check that the opening sentence's facts are still current (each row's sources are dated).
- Send it to the role the row names. Only use a person's name where the row names one with a public link.
- Attach nothing confidential. Send a short public one-pager or a link to this repo; don't send the proposal's
  private files.

## Draft 1: science teams at frontier AI labs (OpenAI, Google DeepMind, Anthropic)

**Subject:** A metals lab for testing your model's materials ideas

> Hello [Name or team],
>
> [Opening sentence]
>
> I run the Vertical Cloud Lab at BYU. Our digital alloy lab turns a few hundred grams of a new aluminum alloy
> into powder, prints it, and measures density and tensile strength, so a model's idea ends as a tested part.
> We plan and log our runs on GitHub, where AI agents already work alongside us.
>
> Would you run a small campaign with us? Your model proposes compositions, we make and test one to three a
> day, and the data goes back after each round. We would publish the results, failed runs included, and write
> them up with you.
>
> We'd ask for API credits and a short letter of collaboration we can cite in proposals.
>
> Could we have 20 minutes in the next few weeks?
>
> [Name], Vertical Cloud Lab, Brigham Young University

## Draft 2: science platforms (Microsoft Discovery, Amazon and AWS, NVIDIA)

**Subject:** A metals lab your platform's agents can run

> Hello [Name or team],
>
> [Opening sentence]
>
> The Vertical Cloud Lab at BYU runs a small digital alloy lab: an ultrasonic atomizer that makes powder from a
> few hundred grams of a new aluminum alloy, laser powder bed fusion printing, and density and tensile tests.
> We plan open drivers for each instrument (MCP, and the Model Hardware Standard when it opens), so an agent on
> your platform could send a composition and get measured results back.
>
> We'd like to build that link as a pilot: your platform plans the campaign, our lab runs it, and the results
> come back as data. In return we'd ask for credits for the agents and a letter of collaboration.
>
> Could we show you a working demonstration in a 20-minute call?
>
> [Name], Vertical Cloud Lab, Brigham Young University

## Draft 3: AI-for-science companies with their own labs (Lila Sciences, Periodic Labs, Radical AI)

**Subject:** Printing your best alloy leads

> Hello [Name or team],
>
> [Opening sentence]
>
> The Vertical Cloud Lab at BYU makes the bulk, printed version of a new alloy: an ultrasonic atomizer turns a
> few hundred grams into powder, we print it by laser powder bed fusion, and we measure density and tensile
> strength. That answers a question discovery labs often leave open: does a promising composition still work
> as a printed part?
>
> Would you send us two or three of your leads as a pilot? We would return the powder's size distribution and
> the printed density and tensile results, failures included. If the results help your programs, a letter of
> collaboration would help ours.
>
> Could we talk for 20 minutes in the next few weeks?
>
> [Name], Vertical Cloud Lab, Brigham Young University

## Draft 4: computational materials AI and AI scientists (SandboxAQ, CuspAI, QuesTek, Edison, Prometheus, Meta)

**Subject:** Testing your alloy predictions in printed metal

> Hello [Name or team],
>
> [Opening sentence]
>
> The Vertical Cloud Lab at BYU tests alloy predictions in metal. An ultrasonic atomizer turns a few hundred
> grams of a new composition into powder, we print it by laser powder bed fusion, and we measure density and
> tensile strength: one to three compositions a day, with CALPHAD and Bayesian optimization in the loop.
>
> We'd like to run a small validation pilot with you. You pick the compositions, we make and test them, and the
> data comes back in a form your models can train on. We publish our data openly, and we can agree on a delay
> before release.
>
> Could we have 20 minutes to see whether this fits your plans?
>
> [Name], Vertical Cloud Lab, Brigham Young University

## Draft 5: the Model Hardware Standard research preview (Anthropic's interest form)

**Form answer or e-mail:** why the lab should join the preview

> Hello [Name or team],
>
> [Opening sentence]
>
> The Vertical Cloud Lab at BYU is building a metals line that AI agents can run: an ultrasonic atomizer, a
> desktop laser powder bed fusion printer now in build, Universal Robots arms, and Raspberry Pi cameras that
> read instruments whose software is closed. Our plan already calls for one open driver per instrument,
> compatible with MHS once it opens.
>
> We'd like to join the research preview as a metals and additive-manufacturing site. We would start with the
> camera and robot-arm drivers, then the atomizer and printer. Fine metal powder, inert gas, molten metal and a
> laser are hazards the current partners don't cover, and we would share what we learn for your safety
> evaluations.
>
> We can start in January and report back publicly.
>
> [Name], Vertical Cloud Lab, Brigham Young University

## Questions for the first call

- **What would you want to test?** A model's alloy proposals, a screen's top candidates, or an agent operating
  real instruments?
- **How many compositions, and how fast?** The atomizer makes one to three a day; is fidelity (printed parts,
  tensile data) worth more to you than volume?
- **What data format and access?** Raw instrument files, a summary table, or an API your agents can call?
- **Open or delayed?** The lab publishes its data, failed runs included; would a short delay before release
  matter?
- **What would you put in?** Credits, a grant, a paid pilot, or staff time, and what a letter of collaboration
  from you could say.
