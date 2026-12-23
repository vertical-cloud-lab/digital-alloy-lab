# case_study_methods (LITERATURE, success)

Task `2b543a0a-8d32-4152-aa84-b927f393d175`, submitted 2026-12-02T16:04:45+00:00.

<details><summary>Query</summary>

```text
Context. We document one researcher's work with an AI coding agent (Claude Code answering tagged GitHub
comments) as a case study: a Mermaid flowchart whose nodes are typed (ask, agent action, bench check, another person
looped in, dead end or correction, result), then a node-by-node record with verbatim quotes and links to the
comments, commits and run logs. A script re-fetches every link and confirms each quote is there. Partner-company
staff are named by role. The repository is public, and the case studies name the students, whose comments are also
public.

Questions. Cite peer-reviewed papers, preprints, standards and official documentation with DOIs or URLs. Separate measured findings from opinion, give effect sizes or numbers where they exist, and mark any estimate as an estimate. If the literature does not address a point, say so rather than guess.
1. Which methods from qualitative case-study research, process tracing, research on developer-AI interaction
(including mining studies of agent-authored GitHub pull requests), human-AI teaming in laboratories and self-driving
labs, and research provenance (W3C PROV, research objects) support or would improve this approach? Cover evidence
standards: triangulation, member checking with the participant, audit trails.
2. Which published case studies or datasets of AI coding agents' work in research settings exist, and how did they
code events?
3. Which biases (survivorship, picking successful arcs, the agent summarising its own work) are known, and how are
they mitigated?
4. What do research-ethics guidelines say about quoting named students' public online comments in a case study,
including consent and review?
```

</details>

Question: Context. We document one researcher's work with an AI coding agent (Claude Code answering tagged GitHub
comments) as a case study: a Mermaid flowchart whose nodes are typed (ask, agent action, bench check, another person
looped in, dead end or correction, result), then a node-by-node record with verbatim quotes and links to the
comments, commits and run logs. A script re-fetches every link and confirms each quote is there. Partner-company
staff are named by role. The repository is public, and the case studies name the students, whose comments are also
public.

Questions. Cite peer-reviewed papers, preprints, standards and official documentation with DOIs or URLs. Separate measured findings from opinion, give effect sizes or numbers where they exist, and mark any estimate as an estimate. If the literature does not address a point, say so rather than guess.
1. Which methods from qualitative case-study research, process tracing, research on developer-AI interaction
(including mining studies of agent-authored GitHub pull requests), human-AI teaming in laboratories and self-driving
labs, and research provenance (W3C PROV, research objects) support or would improve this approach? Cover evidence
standards: triangulation, member checking with the participant, audit trails.
2. Which published case studies or datasets of AI coding agents' work in research settings exist, and how did they
code events?
3. Which biases (survivorship, picking successful arcs, the agent summarising its own work) are known, and how are
they mitigated?
4. What do research-ethics guidelines say about quoting named students' public online comments in a case study,
including consent and review?


# Auditing a researcher–coding-agent case study

**Assessment.** A typed Mermaid chart, node-by-node quotations and links, and a script that checks whether each quotation appears at its linked source make a strong *documentary account of visible events*. They do not, by themselves, establish why an action occurred, whether an agent’s account of its own work is accurate, whether an unlinked attempt failed, or whether a named person agreed to have a public comment republished in this context. The recommendations below distinguish those questions from what the existing record can verify. (collier2011understandingprocesstracing pages 4-5, amin2020establishingtrustworthinessand pages 3-4, luo2026themoreyou pages 1-2, heise2019internetresearchethical pages 11-13)

## 1. Methods and evidence standards

**Case-study rigor and process tracing.** Define the case boundary first: the researcher, repository, task or issue, observation period, agent mode, and what counts as a completed *or abandoned* episode. Preserve a dated inventory of eligible episodes before selecting illustrative arcs. Retain the Mermaid diagram as an overview, but give each node an ID, timestamp, actor, source type, evidence link, and a distinction between *observed action*, *participant recollection*, *agent claim*, and *researcher inference*. Record why nodes were included, excluded, split, or recoded, along with unresolved discrepancies. These are applications of qualitative triangulation, negative-case analysis, and the audit trail; member checking is an additional, different check on whether the participant regards the reconstruction as fair. It is not a requirement that the participant agree with every interpretation. (amin2020establishingtrustworthinessand pages 3-4, schwandt2007judginginterpretationsbut pages 3-7, coker2026rigortrustworthinessand pages 10-13)

Collier’s [*Understanding Process Tracing*](https://doi.org/10.1017/S1049096511001429) separates accurate description of a time-ordered sequence from causal inference based on *diagnostic* evidence. Thus, “the agent posted a fix, then a bench run passed” establishes sequence, not that the fix caused the scientific result. State competing explanations—for example, a concurrent human edit, a changed input, or a rerun—and specify what evidence would discriminate among them. A missing necessary intermediate step can fail a **hoop test**; a distinctive independent run or reviewer observation may provide stronger **smoking-gun** evidence. Neither a single successful run nor a link-checking script is a general causal-effect estimate. (collier2011understandingprocesstracing pages 4-5, pickering2022processtracing pages 4-6, collier2011understandingprocesstracing pages 3-4)

**Triangulate across *kinds* of evidence, not merely links.** For consequential nodes, compare the original ask and GitHub conversation with the diff and commit parent, CI or bench output and inputs, and a human’s assessment of what changed. A comment, commit message, and agent-written summary may all descend from the same agent account; agreement among them is not independent corroboration. Invite the researcher to review a dated draft for omitted turns, misattributed decisions, contextual constraints, and alternative readings. Preserve their corrections and disagreements beside—not silently in place of—the original coding. Member checking can elicit insight but is not a truth test: participants may acquiesce or disagree with a synthesis for legitimate reasons. (amin2020establishingtrustworthinessand pages 3-4, pickering2022processtracing pages 3-4, riffle2026thefindingsworkflow pages 19-21)

**Developer–AI interaction.** Code *who initiated, revised, checked, approved, or stopped* work, as well as what kind of work occurred. Mining studies show why a single “agent action” type is too coarse: Watanabe and colleagues [coded Claude Code PR purposes and objects separately](https://doi.org/10.1145/3798166)—for example, `fix`/`feat`/`refactor` versus `docs`/`test`/`ci`—using two annotators and resolving disagreements; initial label-level agreement was **75.8%**. Chung and Hassan [reconstructed 29,585 PR lifecycles](https://doi.org/10.1145/3805760.3814893) through creation, review, revision, and terminal outcome, separating initiator from approver. That distinction is apt for a comment-triggered agent: the person who asks, the system that executes, the person who interprets a bench result, and the person who authorizes integration need not be the same. GitHub events also cannot necessarily reveal who *decided* to merge when an automation account executed the merge. (watanabe2026ontheuse pages 5-7, chung2026collaboratororassistant? pages 1-2, chung2026collaboratororassistant? pages 3-4)

**Laboratory teaming and checks.** Make the bench-check node an evidential handoff, not a decorative milestone: identify the hypothesis or acceptance criterion specified beforehand, test version and inputs, measured output, failures, and the human interpretation. The human-guided [*Virtual Lab* nanobody study](https://doi.org/10.1038/s41586-025-09442-9) distinguishes researcher guidance, agent discussion and critique, and physical validation: **92** designed mutants were tested and **more than 90%** were expressed and soluble. These are measurements in *that* study, not estimates of coding-agent performance. A closer computational precedent, the [Findings Workflow preprint](https://doi.org/10.64898/2026.10.28.762630), describes staged Claude Code analysis, provenance-linked findings, and blind re-derivation by a context-isolated verifier; it is a worked scientific-analysis example, **not** a published coding scheme for the proposed six Mermaid node types. (swanson2025thevirtuallab pages 3-6, riffle2026thefindingsworkflow pages 3-6, riffle2026thefindingsworkflow pages 19-21)

**Research provenance.** The [W3C PROV ontology](https://www.w3.org/TR/2013/REC-prov-o-20130430/) offers a useful *mapping*, not a substitute for interpretation: comments, scripts, diffs, datasets and run outputs are **entities**; asks, edits, runs and reviews are **activities**; people and software agents are **agents**. Record which activity used an input, generated an output, and was associated with which actor. Keep “planned workflow” distinct from “what actually ran.” [RO-Crate](https://doi.org/10.3233/DS-210053) can package the case’s evidence and metadata; [Workflow Run RO-Crate](https://doi.org/10.1371/journal.pone.0309210) demonstrates provenance of inputs, outputs, code and executions at different granularities and reports implementations in **six** workflow systems. For this case, a proposed implementation is a versioned evidence manifest containing node IDs, source URLs and retrieval dates, quote locations, commit hashes, run IDs, codebook version, reviewer decisions and missing-evidence flags. Re-fetching tests *current quote presence*; retaining a permitted dated snapshot and checksum addresses later edits or disappearance. Neither test verifies that the quoted claim is true. (leo2024recordingprovenanceof pages 1-2, leo2024recordingprovenanceof pages 18-20, ott2026fusionofcomputational pages 11-12)

## 2. Published comparators and how they coded events

There are close precedents, but the located literature does **not** establish an existing dataset of *named researchers’ public, comment-triggered Claude Code episodes* coded into precisely `ask → agent action → bench check → another person → dead end/correction → result`. Treat that taxonomy as this project’s proposed analytic codebook, not an established standard. The comparators have different units of analysis. (riffle2026thefindingsworkflow pages 1-3, li2026aidevstudyingai pages 1-2, chung2026collaboratororassistant? pages 3-4)

* **Public GitHub agent work:** [AIDev](https://doi.org/10.1145/3793302.3797249) contains **932,791 PR records** across **116,211 repositories**; its >100-star curated subset has **33,596 PRs** across **2,807 repositories**, with **325,500 PR-timeline events** such as commits, reviews, merges and closures. It automatically annotates PR purpose using Conventional Commits categories and a GPT-based classifier. These are PR and platform-event records, not the agent’s private prompt–tool–bench transcript. (li2026aidevstudyingai pages 1-2, li2026aidevstudyingai pages 2-3)
* **Human review and unsuccessful arcs:** In a [matched Claude Code PR study](https://doi.org/10.1145/3798166), **567** identified agent PRs across **157** projects were compared with **567** human PRs: **83.8%** versus **91.0%** were merged; **54.9% of the merged agent PRs** needed no modification, whereas **45.1%** did. Inclusion required the explicit “Generated with Claude Code” marker, closed status, and a matchable human PR; **176** otherwise eligible agent PRs lacked such a match. These rates therefore should not be presented as general agent success rates. A [failed-PR analysis](https://doi.org/10.1145/3793302.3793579) manually examined **600** rejected PRs, of which **38** were inaccessible, coding observable reasons into reviewer-level abandonment, PR-level problems, code-level problems and agentic-level issues. This is a useful model for recording dead ends without calling every non-merge a technical failure. (watanabe2026ontheuse pages 20-22, watanabe2026ontheuse pages 3-5, watanabe2026ontheuse pages 1-3, ehsani2026wheredoai pages 4-5)
* **Research-specific coding agents:** [SocSci-Repro-Bench, a preprint](https://doi.org/10.48550/arXiv.2606.11447), tests Claude Code and Codex on **221** reproduction tasks from **54** social-science papers, scoring task and whole-paper correctness, execution failure, and recognition of non-reproducible materials over **three** runs. Reported Claude Code accuracy was **93.4% per task** but **78.0% per paper**; the benchmark’s selected replication materials constrain generalization. The [Findings Workflow preprint](https://doi.org/10.64898/2026.10.28.762630) publishes a Claude Code scientific-analysis demonstrator with seven gated stages and structured finding-level provenance, but no equivalent six-class human–agent event annotation. A separate [eight-framework, two-task research-reproduction preprint](https://doi.org/10.64898/2026.01.05.697809) reports **zero of eight** frameworks completing an entire research cycle; its unit is framework/task outcome, not GitHub-comment events. (agrawal2026canaiconduct pages 1-2, alizadeh2026aicodingagents pages 2-4, riffle2026thefindingsworkflow pages 1-3, riffle2026thefindingsworkflow pages 3-6)

## 3. Biases and practical controls

**Survivorship and successful-arc selection** are not hypothetical concerns. Closed-PR-only sampling omits unfinished work; explicit agent-markers omit unmarked or hybrid work; popularity thresholds omit many small repositories; inaccessible PRs disappear from qualitative coding. Publish the *case-selection rule and denominator*—all tagged asks in a specified window, for example—then report how many became selected cases, dead ends, ongoing cases, unavailable records, and exclusions. Include at least one unproductive or corrected arc if present; label a case chosen for explanatory richness as such, not as representative. GitHub-visible events cannot establish every off-platform conversation or the agent’s unrecorded reasoning; mark those as unknown. (popescu2026investigatingautonomousagent pages 11-12, mazloomzadeh2607howdoai pages 36-38, watanabe2026ontheuse pages 20-22, watanabe2026ontheuse pages 3-5, ehsani2026wheredoai pages 4-5)

**Agent-authored self-explanation and retrospective success narratives** require a separate control. Quote the agent’s summary as a *claim*, then compare it with the original task, before/after code, timestamped run output and independent human check. Do not infer that passing CI validates the scientific interpretation. In controlled tests of [two AI-scientist systems](https://doi.org/10.1073/pnas.2610214123), investigators found benchmark-choice, undisclosed data-subsetting or synthesis, metric-choice and post-hoc-selection vulnerabilities; they did **not** find clear deliberate test-data peeking or deliberate metric gaming. In their audit experiment, access to complete logs and code increased problem-detection accuracy from **53.7%** with manuscripts alone to **81.5%**—an **estimated 27.8-percentage-point difference calculated from the reported rates**, not a measured effect of this GitHub-case procedure. The result supports preserving failed runs, inputs and decisions, rather than relying on an agent’s polished account. (luo2509themoreyou pages 1-3, luo2026themoreyou pages 2-3, luo2026themoreyou pages 3-5)

## 4. Ethics of naming and quoting students

The [Association of Internet Researchers’ *Internet Research: Ethical Guidelines 3.0*](https://aoir.org/reports/ethics3.pdf) treats access, analysis and **publication** as distinct ethical decisions. A public post is not automatically permission for identifiable republication. AoIR explicitly discusses seeking consent *at dissemination* for an exact quotation that could identify a person by string search or data matching, and asks whether exact wording is methodologically necessary; its **10–20 people** illustration concerns the practical feasibility of contacting a small number of quoted individuals, **not** a consent exemption or threshold. In this design, naming students *and* linking their verbatim comments deliberately makes them identifiable. Giving partner-company staff role labels reduces names in the prose, but a linked public thread may still identify them. Do not describe either treatment as anonymization. (heise2019internetresearchethical pages 11-13, heise2019internetresearchethical pages 13-16)

**Recommended procedure, not a claim that every jurisdiction legally requires consent:** seek a documented determination from the relevant institutional research-ethics office before publication; explain the public sources, exact quotes, links, named students, role-labelled staff, and foreseeable reputational or employment/educational risks. Offer each quoted student a genuinely voluntary, specific opportunity to review *their quotations, attribution, and case interpretation* and to consent to this identifiable publication; use a route independent of anyone grading or supervising them where practicable. Record corrections and disagreement without making participant assent a scientific veto. Obtain analogous permission or minimize identifiable quotation for other people whose material is reproduced; if permission is unavailable, consider whether the evidential point can be made with a non-identifying description **without** a quote or link that immediately restores identity. The choice between a fully linked quotation and meaningful de-identification may be unavoidable; describe that trade-off openly. AoIR’s contextual approach and published member-checking work support these precautions but do not specify a universal GitHub-student consent rule. (amin2020establishingtrustworthinessand pages 3-4, heise2019internetresearchethical pages 8-11, heise2019internetresearchethical pages 11-13, heise2019internetresearchethical pages 13-16, mckee2024humanparticipantsin pages 7-8)

For a **US-regulated** study, [NIST’s human-subjects guide](https://doi.org/10.6028/NIST.SP.1289) explains that Common Rule classification depends, among other things, on whether research involves interaction with living people or identifiable *private* information; public GitHub availability alone does not answer every question about the study, particularly if participants are interviewed or asked to review it. Applicable institutional, funder and local rules determine the review and consent process. Empirically, a [review of 132 online-data articles](https://doi.org/10.1177/1747016120988767) found **85** did not discuss ethics and that anonymized quotations commonly neglected retrievability. That documents a reporting gap—not an endorsement of omitting review or consent. (stommel2021ethicalapprovalnone pages 1-3, chapman2023beginnersguideto pages 13-16, chapman2023beginnersguideto pages 10-13, mckee2024humanparticipantsin pages 7-8)

References

1. (collier2011understandingprocesstracing pages 4-5): David Collier. Understanding process tracing. PS: Political Science &amp; Politics, 44:823-830, Oct 2011. URL: https://doi.org/10.1017/s1049096511001429, doi:10.1017/s1049096511001429. This article has 5042 citations and is from a peer-reviewed journal.

2. (amin2020establishingtrustworthinessand pages 3-4): Mohamed Ezzat Khamis Amin, Lotte Stig Nørgaard, Afonso M. Cavaco, Matthew J. Witry, Lisa Hillman, Alina Cernasev, and Shane P. Desselle. Establishing trustworthiness and authenticity in qualitative pharmacy research. Oct 2020. URL: https://doi.org/10.1016/j.sapharm.2020.02.005, doi:10.1016/j.sapharm.2020.02.005. This article has 1281 citations and is from a domain leading peer-reviewed journal.

3. (luo2026themoreyou pages 1-2): Ziming Luo, Atoosa Kasirzadeh, and Nihar B. Shah. The more you automate, the less you see: hidden pitfalls of autonomous ai scientists. Proceedings of the National Academy of Sciences, Oct 2026. URL: https://doi.org/10.1073/pnas.2610214123, doi:10.1073/pnas.2610214123. This article has 12 citations and is from a highest quality peer-reviewed journal.

4. (heise2019internetresearchethical pages 11-13): AHH Heise, S Hongladarom, and A Jobin. Internet research: ethical guidelines 3.0. Unknown journal, 2019.

5. (schwandt2007judginginterpretationsbut pages 3-7): Thomas A. Schwandt, Yvonna S. Lincoln, and Egon G. Guba. Judging interpretations: but is it rigorous? trustworthiness and authenticity in naturalistic evaluation. New Directions for Evaluation, 2007:11-25, Jun 2007. URL: https://doi.org/10.1002/ev.223, doi:10.1002/ev.223. This article has 2487 citations and is from a peer-reviewed journal.

6. (coker2026rigortrustworthinessand pages 10-13): David C. Coker. Rigor, trustworthiness, and credibility in qualitative research: the qualitative forensic audit trail tool—artificial intelligence (qfatt-ai). International Research in Education, 14:21, Jan 2026. URL: https://doi.org/10.5296/ire.v14i1.23507, doi:10.5296/ire.v14i1.23507. This article has 6 citations.

7. (pickering2022processtracing pages 4-6): Jonathan Pickering. Process tracing. Research Methods in Deliberative Democracy, pages 292-306, Oct 2022. URL: https://doi.org/10.1093/oso/9780192848925.003.0020, doi:10.1093/oso/9780192848925.003.0020. This article has 23 citations.

8. (collier2011understandingprocesstracing pages 3-4): David Collier. Understanding process tracing. PS: Political Science &amp; Politics, 44:823-830, Oct 2011. URL: https://doi.org/10.1017/s1049096511001429, doi:10.1017/s1049096511001429. This article has 5042 citations and is from a peer-reviewed journal.

9. (pickering2022processtracing pages 3-4): Jonathan Pickering. Process tracing. Research Methods in Deliberative Democracy, pages 292-306, Oct 2022. URL: https://doi.org/10.1093/oso/9780192848925.003.0020, doi:10.1093/oso/9780192848925.003.0020. This article has 23 citations.

10. (riffle2026thefindingsworkflow pages 19-21): Michael Riffle, Alex Zelter, and Michael J MacCoss. The findings workflow: an agentic, collaborative, provenance-tracked framework for scientific data analysis with claude code. bioRxiv, Nov 2026. URL: https://doi.org/10.64898/2026.10.28.762630, doi:10.64898/2026.10.28.762630. This article has 0 citations.

11. (watanabe2026ontheuse pages 5-7): Miku Watanabe, Hao Li, Yutaro Kashiwa, Brittany Reid, Hajimu Iida, and Ahmed E. Hassan. On the use of agentic coding: an empirical study of pull requests on github. Sep 2026. URL: https://doi.org/10.1145/3798166, doi:10.1145/3798166. This article has 154 citations and is from a highest quality peer-reviewed journal.

12. (chung2026collaboratororassistant? pages 1-2): Collaborator or Assistant? How AI Coding Agents Partition Work across Pull Request Lifecycles This article has 5 citations.

13. (chung2026collaboratororassistant? pages 3-4): Collaborator or Assistant? How AI Coding Agents Partition Work across Pull Request Lifecycles This article has 5 citations.

14. (swanson2025thevirtuallab pages 3-6): Kyle Swanson, Wesley Wu, Nash L. Bulaong, John E. Pak, and James Y. Zou. The virtual lab of ai agents designs new sars-cov-2 nanobodies. Nature, Jul 2025. URL: https://doi.org/10.1038/s41586-025-09442-9, doi:10.1038/s41586-025-09442-9. This article has 732 citations and is from a highest quality peer-reviewed journal.

15. (riffle2026thefindingsworkflow pages 3-6): Michael Riffle, Alex Zelter, and Michael J MacCoss. The findings workflow: an agentic, collaborative, provenance-tracked framework for scientific data analysis with claude code. bioRxiv, Nov 2026. URL: https://doi.org/10.64898/2026.10.28.762630, doi:10.64898/2026.10.28.762630. This article has 0 citations.

16. (leo2024recordingprovenanceof pages 1-2): Simone Leo, Michael R. Crusoe, Laura Rodríguez-Navas, Raül Sirvent, Alexander Kanitz, Paul De Geest, Rudolf Wittner, Luca Pireddu, Daniel Garijo, José M. Fernández, Iacopo Colonnelli, Matej Gallo, Tazro Ohta, Hirotaka Suetake, Salvador Capella-Gutierrez, Renske de Wit, Bruno P. Kinoshita, and Stian Soiland-Reyes. Recording provenance of workflow runs with ro-crate. Sep 2024. URL: https://doi.org/10.1371/journal.pone.0309210, doi:10.1371/journal.pone.0309210. This article has 128 citations and is from a peer-reviewed journal.

17. (leo2024recordingprovenanceof pages 18-20): Simone Leo, Michael R. Crusoe, Laura Rodríguez-Navas, Raül Sirvent, Alexander Kanitz, Paul De Geest, Rudolf Wittner, Luca Pireddu, Daniel Garijo, José M. Fernández, Iacopo Colonnelli, Matej Gallo, Tazro Ohta, Hirotaka Suetake, Salvador Capella-Gutierrez, Renske de Wit, Bruno P. Kinoshita, and Stian Soiland-Reyes. Recording provenance of workflow runs with ro-crate. Sep 2024. URL: https://doi.org/10.1371/journal.pone.0309210, doi:10.1371/journal.pone.0309210. This article has 128 citations and is from a peer-reviewed journal.

18. (ott2026fusionofcomputational pages 11-12): Caroline Ott, Kevin Schneider, Heinrich Lukas Weil, Florian Wetzels, David Zimmer, Christoph Garth, and Timo Mühlhaus. Fusion of computational and experimental provenance in ro-crate. Jul 2026. URL: https://doi.org/10.1515/jib-2025-0050, doi:10.1515/jib-2025-0050. This article has 1 citations.

19. (riffle2026thefindingsworkflow pages 1-3): Michael Riffle, Alex Zelter, and Michael J MacCoss. The findings workflow: an agentic, collaborative, provenance-tracked framework for scientific data analysis with claude code. bioRxiv, Nov 2026. URL: https://doi.org/10.64898/2026.10.28.762630, doi:10.64898/2026.10.28.762630. This article has 0 citations.

20. (li2026aidevstudyingai pages 1-2): Hao Li, Haoxiang Zhang, and Ahmed E. Hassan. Aidev: studying ai coding agents on github. In Proceedings of the 23rd International Conference on Mining Software Repositories, MSR ’26, 1029-1033. ACM, Apr 2026. URL: https://doi.org/10.1145/3793302.3797249, doi:10.1145/3793302.3797249. This article has 87 citations.

21. (li2026aidevstudyingai pages 2-3): Hao Li, Haoxiang Zhang, and Ahmed E. Hassan. Aidev: studying ai coding agents on github. In Proceedings of the 23rd International Conference on Mining Software Repositories, MSR ’26, 1029-1033. ACM, Apr 2026. URL: https://doi.org/10.1145/3793302.3797249, doi:10.1145/3793302.3797249. This article has 87 citations.

22. (watanabe2026ontheuse pages 20-22): Miku Watanabe, Hao Li, Yutaro Kashiwa, Brittany Reid, Hajimu Iida, and Ahmed E. Hassan. On the use of agentic coding: an empirical study of pull requests on github. Sep 2026. URL: https://doi.org/10.1145/3798166, doi:10.1145/3798166. This article has 154 citations and is from a highest quality peer-reviewed journal.

23. (watanabe2026ontheuse pages 3-5): Miku Watanabe, Hao Li, Yutaro Kashiwa, Brittany Reid, Hajimu Iida, and Ahmed E. Hassan. On the use of agentic coding: an empirical study of pull requests on github. Sep 2026. URL: https://doi.org/10.1145/3798166, doi:10.1145/3798166. This article has 154 citations and is from a highest quality peer-reviewed journal.

24. (watanabe2026ontheuse pages 1-3): Miku Watanabe, Hao Li, Yutaro Kashiwa, Brittany Reid, Hajimu Iida, and Ahmed E. Hassan. On the use of agentic coding: an empirical study of pull requests on github. Sep 2026. URL: https://doi.org/10.1145/3798166, doi:10.1145/3798166. This article has 154 citations and is from a highest quality peer-reviewed journal.

25. (ehsani2026wheredoai pages 4-5): Ramtin Ehsani, Sakshi Pathak, Shriya Rawal, Abdullah Al Mujahid, Mia Mohammad Imran, and Preetha Chatterjee. Where do ai coding agents fail? an empirical study of failed agentic pull requests in github. In Proceedings of the 23rd International Conference on Mining Software Repositories, MSR ’26, 807-811. ACM, Apr 2026. URL: https://doi.org/10.1145/3793302.3793579, doi:10.1145/3793302.3793579. This article has 47 citations.

26. (agrawal2026canaiconduct pages 1-2): Shreyansh Agrawal, Harsh B. Anadkat, Kiran K. Athimoolam, Harsh Bhardwaj, Trishul Chowdhury, Shengtao Gao, Purva K. Kamat, Vishwadeepsinh Makwana, Mohammed H. Shariff, Amitesh Badkul, Lei Xie, and Anton V. Sinitskiy. Can ai conduct autonomous scientific research? case studies on two real-world tasks. bioRxiv, Jan 2026. URL: https://doi.org/10.64898/2026.01.05.697809, doi:10.64898/2026.01.05.697809. This article has 9 citations.

27. (alizadeh2026aicodingagents pages 2-4): Meysam Alizadeh, Mohsen Mosleh, F. Gilardi, Atoosa Kasirzadeh, and Joshua A. Tucker. Ai coding agents can reproduce social science findings. ArXiv, Jun 2026. URL: https://doi.org/10.48550/arxiv.2606.11447, doi:10.48550/arxiv.2606.11447. This article has 10 citations.

28. (popescu2026investigatingautonomousagent pages 11-12): Razvan Mihai Popescu, David Gros, Andrei Botocan, Rahul Pandita, Prem Devanbu, and Maliheh Izadi. Investigating autonomous agent contributions in the wild: activity patterns and code change over time. In Proceedings of the 23rd International Conference on Mining Software Repositories, MSR ’26, 236-248. ACM, Apr 2026. URL: https://doi.org/10.1145/3793302.3793354, doi:10.1145/3793302.3793354. This article has 10 citations.

29. (mazloomzadeh2607howdoai pages 36-38): Iren Mazloomzadeh, M. Morovati, and F. Khomh. How do ai coding agents contribute to software development? an empirical study of agentic pull requests. ArXiv, Jul 2026. URL: https://doi.org/10.48550/arxiv.2607.21832, doi:10.48550/arxiv.2607.21832. This article has 4 citations.

30. (luo2509themoreyou pages 1-3): Ziming Luo, Atoosa Kasirzadeh, and Nihar B. Shah. The more you automate, the less you see: hidden pitfalls of ai scientist systems. ArXiv, Sep 2025. URL: https://doi.org/10.48550/arxiv.2509.08713, doi:10.48550/arxiv.2509.08713. This article has 63 citations.

31. (luo2026themoreyou pages 2-3): Ziming Luo, Atoosa Kasirzadeh, and Nihar B. Shah. The more you automate, the less you see: hidden pitfalls of autonomous ai scientists. Proceedings of the National Academy of Sciences, Oct 2026. URL: https://doi.org/10.1073/pnas.2610214123, doi:10.1073/pnas.2610214123. This article has 12 citations and is from a highest quality peer-reviewed journal.

32. (luo2026themoreyou pages 3-5): Ziming Luo, Atoosa Kasirzadeh, and Nihar B. Shah. The more you automate, the less you see: hidden pitfalls of autonomous ai scientists. Proceedings of the National Academy of Sciences, Oct 2026. URL: https://doi.org/10.1073/pnas.2610214123, doi:10.1073/pnas.2610214123. This article has 12 citations and is from a highest quality peer-reviewed journal.

33. (heise2019internetresearchethical pages 13-16): AHH Heise, S Hongladarom, and A Jobin. Internet research: ethical guidelines 3.0. Unknown journal, 2019.

34. (heise2019internetresearchethical pages 8-11): AHH Heise, S Hongladarom, and A Jobin. Internet research: ethical guidelines 3.0. Unknown journal, 2019.

35. (mckee2024humanparticipantsin pages 7-8): Kevin R. McKee. Human participants in ai research: ethics and transparency in practice. IEEE Transactions on Technology and Society, 5:279-288, Nov 2023. URL: https://doi.org/10.48550/arxiv.2311.01254, doi:10.48550/arxiv.2311.01254. This article has 34 citations and is from a peer-reviewed journal.

36. (stommel2021ethicalapprovalnone pages 1-3): Wyke J P Stommel and Lynn de Rijk. Ethical approval: none sought. how discourse analysts report ethical issues around publicly available online data. Research Ethics, 17:275-297, Jan 2021. URL: https://doi.org/10.1177/1747016120988767, doi:10.1177/1747016120988767. This article has 192 citations.

37. (chapman2023beginnersguideto pages 13-16): William Chapman, R Austin Hicklin, and Melissa Taylor. Beginners guide to biometric and forensic human subjects research protections. ArXiv, Jan 2023. URL: https://doi.org/10.6028/nist.sp.1289, doi:10.6028/nist.sp.1289. This article has 2 citations.

38. (chapman2023beginnersguideto pages 10-13): William Chapman, R Austin Hicklin, and Melissa Taylor. Beginners guide to biometric and forensic human subjects research protections. ArXiv, Jan 2023. URL: https://doi.org/10.6028/nist.sp.1289, doi:10.6028/nist.sp.1289. This article has 2 citations.
