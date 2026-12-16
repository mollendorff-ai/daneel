# Infant learning, sleep, simulated senses and caregiver: research notes (2026-12-16)

Research behind the guided re-tuning proposal in ADR-058 and ADR-059 and the staged additions to `one-crystal-gridworld-test-plan.md`. Three subagents (Opus on infant learning, Sonnet on senses and caregiver design, Sonnet on sleep) searched the web. **Opened** means the abstract or full text was read. **Snippet / UNVERIFIED** means only a search excerpt or metadata was seen. All hypotheses below are design ideas, not findings. Effect sizes are as reported in the opened abstract or text only.

## 1. What the repo's sleep cycle actually does today

Checked in the code on 2026-12-16 (read, not run):

- `src/actors/sleep/mod.rs`, `src/actors/sleep/types.rs`: the `SleepActor` and `SleepConfig`. It decides when to sleep, tracks a queue estimate and returns consolidation parameters per sleep phase. It does not itself touch the database.
- `src/main.rs` (spawned near line 394 with `SleepConfig::mini_dream()`; the cycle runs near lines 560-660): the loop asks for up to 10 replay candidates (`get_replay_candidates`), raises each memory's consolidation strength by a delta (0.15 times a phase multiplier, `update_consolidation`), strengthens associations between every co-replayed pair (`strengthen_association`, with a dual write to the optional RedisGraph), records the dream in identity, and **every 5th dream runs k-means clustering with a silhouette score** (`cluster_memories(10)`).
- `mini_dream()` config: triggered when 50 activities are queued, not by idleness; target cycle 5 seconds; replay batch 10; fully interruptible; consolidation delta 0.15; association delta 0.05.
- Design intent: ADR-023 (sleep and dream consolidation), which cites sharp-wave ripples, NREM and REM roles and synaptic homeostasis.

What it does **not** do today: it does not train or update an encoder, does not replay generatively, does not build a frozen crystal, and acts on random-symbol thoughts embedded by bge-base text vectors. "Sleep" here is a scheduled consolidation pass over stored points, not a learning phase for a model.

## 2. Preverbal infant learning and relearning (Opus subagent)

| id | citation | URL | opened? | what it shows |
|---|---|---|---|---|
| A1 | Saffran, Aslin & Newport 1996, Science 274 | https://doi.org/10.1126/science.274.5294.1926 | abstract | 8-month-olds segmented "words" from a syllable stream using transitional probabilities after 2 minutes |
| A2 | Black & Bergmann 2017, CogSci 39 | https://escholarship.org/uc/item/8nr3v125 | full text | Replications: small effect (Hedges' g about 0.21, 95% CI 0.02-0.4); not significant pooled over all TP studies (g about 0.09). Real but fragile |
| A3 | Baillargeon, Spelke & Wasserman 1985, Cognition 20 | https://www.harvardlds.org/wp-content/uploads/2017/01/Object-permanence-in-five-month-old-infants-1.pdf | UNVERIFIED | Violation-of-expectation: longer looking at impossible events |
| A4 | Bogartz, Shinskey & Schilling 2000 | https://repository.royalholloway.ac.uk/items/2311a455-f0fe-6428-1aa0-34d93e2a33eb/1/2000_Bogartz_Shinskey_&_Schilling.pdf | UNVERIFIED | Looking time can reflect familiarity or novelty preference, so interpretation is contested |
| A5 | Stahl & Feigenson 2015, Science 348 | https://doi.org/10.1126/science.aaa3799 | abstract | 11-month-olds (N = 110) learned better about objects that had just violated an expectation |
| A6 | Kidd, Piantadosi & Aslin 2012, PLOS ONE 7 | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0036399 | full text | "Goldilocks effect": infants look away from very predictable or very surprising sequences; small effect |
| A7 | Goldstein & Schwade 2008, Psych Sci 19 | https://doi.org/10.1111/j.1467-9280.2008.02117.x | abstract | Contingent maternal responses restructured 9.5-month-olds' babbling; yoked non-contingent speech did not |
| A8 | Kuhl, Tsao & Liu 2003, PNAS 100 | https://pmc.ncbi.nlm.nih.gov/articles/PMC166444 | full text | Live Mandarin (about 5 hours) recovered a speech contrast; the same material on DVD or audio did not |
| A9 | Mesman et al. 2009, Dev Review 29 (still-face meta-analysis) | https://escholarship.org/uc/item/3bs6s73z | UNVERIFIED (empty page) | When a caregiver stops responding, infant affect and gaze drop; partial recovery |
| A10 | Meltzoff & Moore 1977, Science 198 | https://doi.org/10.1126/science.198.4312.75 | abstract | Reported imitation by 12-21-day-olds |
| A11 | Oostenbroek et al. 2016, Curr Biol (secondary summary) | https://bps.org.uk/research-digest/classic-finding-about-newborn-babies-imitation-skills-probably-wrong | UNVERIFIED | N = 106 longitudinal: no neonatal imitation beyond controls; re-analysis disputes. Contested |
| A12 | Carpenter, Nagell & Tomasello 1998, Monogr SRCD 63(4) | https://doi.org/10.2307/1166214 | UNVERIFIED | Joint attention emerges 9-15 months; some links reportedly not replicated later |
| A13 | Bahrick & Lickliter 2000, Dev Psych 36 | https://doi.org/10.1037/0012-1649.36.2.190 | abstract | 5-month-olds told rhythms apart after synchronous audio-visual exposure, not after single-sense exposure |
| A14 | Gómez, Bootzin & Nadel 2006, Psych Sci 17 | https://doi.org/10.1111/j.1467-9280.2006.01764.x | abstract | 15-month-olds who napped showed the abstract rule; those who did not showed memory for specific strings |
| A15 | Friedrich, Wilhelm, Born & Friederici 2015, Nat Commun 6 | https://doi.org/10.1038/ncomms7004 | abstract | Only infants who napped kept specific word-object links and generalised to new category members; gain correlated with spindle activity |
| A16 | Suss, Gaylord & Fagen 2012, Infant Behav Dev 35 | https://pmc.ncbi.nlm.nih.gov/articles/PMC3409305 | full text | Mobile task: infant memory fades in days; a brief reminder recovers it; at day 6 the reminder worked only with the original odour present (N = 49) |
| A17 | Rovee-Collier 1999, Curr Dir Psych Sci 8 | https://www.psychologicalscience.org/journals/current-directions/1467-8721.00019/ | UNVERIFIED | Review of reminders and infant memory |
| A18 | Smith, Jayaraman, Clerkin & Yu 2018, Trends Cogn Sci 22 | https://pmc.ncbi.nlm.nih.gov/articles/PMC5866780 | full text | Head-camera data: infant input is highly skewed and changes with the body (under 3 months, about 15 minutes of faces per hour; around 1 year about 6 minutes) |

**Adult relearning versus infants**

| id | citation | URL | opened? | what it shows |
|---|---|---|---|---|
| B1 | Craske et al. 2014, Behav Res Ther 58 | https://pmc.ncbi.nlm.nih.gov/articles/PMC4114726 | full text | In extinction the original fear association is left intact; a competing "no longer dangerous" association is added; fear can return (spontaneous recovery, renewal, reinstatement) |
| B2 | Bouton 2004, Learn Mem 11 | https://bibbase.org/network/publication/bouton-contextandbehavioralprocessesinextinction-2004 | UNVERIFIED here (opened in the earlier source check) | Extinction is new, context-dependent learning |
| B3 | Nader, Schafe & LeDoux 2000, Nature 406 | https://doi.org/10.1038/35021052 | abstract (earlier check) | Rats: reactivated memories become labile |
| B4 | Chalkia et al. 2020, Cortex 129 | https://pmc.ncbi.nlm.nih.gov/articles/PMC7115861 | full text | Registered replication (N = 124): no benefit of extinction right after recall |
| B5 | Hensch 2005, Nat Rev Neurosci 6 | https://doi.org/10.1038/nrn1787 | UNVERIFIED | Critical periods in animal cortex controlled by maturing inhibitory circuits |
| B6 | Werker & Tees 1984 (2002 reprint) | https://sites.socsci.uci.edu/~lpearl/courses/readings/WerkerTees2002_FunctionalReorganization.pdf | UNVERIFIED | Infants lose non-native speech contrasts between about 6 and 12 months |
| B7 | Nelson et al. 2007, Science 318 (Bucharest Early Intervention Project) | https://pubmed.ncbi.nlm.nih.gov/18096809/ | UNVERIFIED (snippet) | Randomised foster care vs institution: younger placement, better recovery; still below never-institutionalised controls |
| B8 | Hartshorne, Tenenbaum & Pinker 2018, Cognition 177 | https://dspace.mit.edu/handle/1721.1/126641 | UNVERIFIED | Grammar learning ability stays intact to about 17.4 years; re-analyses dispute sharpness |
| B9 | Akers et al. 2014, Science 344 | https://doi.org/10.1126/science.1248903 | UNVERIFIED | Mice: hippocampal neurogenesis drives forgetting, incl. infantile amnesia |

**Easier or harder to change?** The evidence points both ways. Harder to undo once set: early perceptual narrowing (B6), early deprivation (B7), closing critical periods (B5). Easier to lose: individual infant memories fade within days (A16); infantile amnesia has a neurogenesis-linked account (B9). "Infants rarely unlearn because there is little to overwrite" is **not established** by anything opened. A better-supported framing: infants build structure fast through committing and narrowing, while particular episodes stay fragile. Adult relearning is well described as adding inhibitory, context-bound learning (B1, B2), not erasing the old learning; erasure through reconsolidation is weak in humans (B4).

**Developmental AI analogues**

| id | citation | URL | opened? | what it shows / does not show |
|---|---|---|---|---|
| C1 | Bengio et al. 2009, "Curriculum learning", ICML | https://mlanthology.org/icml/2009/bengio2009icml-curriculum | UNVERIFIED | Ordering examples easy to hard |
| C2 | Wu, Dyer & Neyshabur 2021, "When do curricula work?" | https://arxiv.org/abs/2012.03107 | UNVERIFIED | Curricula give marginal benefit on standard benchmarks; help under tight budgets or noisy labels |
| C3 | Oudeyer & Kaplan 2007, Front Neurorobotics 1 | https://www.frontiersin.org/articles/10.3389/neuro.12.006.2007/full | full text | Typology of intrinsic motivation (novelty, prediction error, learning progress) |
| C4 | Oudeyer, Kaplan & Hafner 2007, IEEE TEC 11 | https://infoscience.epfl.ch/record/115468 | UNVERIFIED | Self-organised staging on a robot playmat, no caregiver |
| C5 | Pathak et al. 2017, ICML | https://arxiv.org/abs/1705.05363 | abstract | Curiosity as prediction error in a learned feature space |
| C6 | Burda et al. 2018 | https://arxiv.org/abs/1808.04355 | abstract | Curiosity-only agents work across 54 environments; prediction-error rewards break down in random environments |
| C7 | Orhan & Lake 2024, Nat Mach Intell 6 | https://arxiv.org/abs/2305.15372 | abstract | About 200 hours of one child's headcam video, no labels: about 70% of an ImageNet-trained model; does not show children learn this way |
| C8 | Vong et al. 2024, Science 383 | https://Gwern.net/doc/ai/nn/cnn/2024-vong.pdf | full text (mirror) | 61 hours of headcam video with 37,500 utterances: 61.6% 4-way word-image matching (chance 25%); shuffled: 26.7%; one child, text not speech |
| C9 | Long et al., BabyView dataset | https://arxiv.org/abs/2406.10447 | abstract | 868 hours; models trained on it stay below curated-data models |
| C10 | Kirkpatrick et al. 2017, PNAS | https://arxiv.org/abs/1612.00796 | abstract | Catastrophic forgetting; EWC slows learning on important weights |

Gap: no opened source on developmental robotics with real caregiver interaction.

**Established** (replicated or meta-analysed in what was opened, effect sizes often small): infants pick up statistical regularities from brief exposure (A1, A2); contingent, live social input drives early phonetic and vocal learning where identical non-contingent or recorded input does not (A7, A8); synchronous multi-sense input helps young infants (A13; one lab line); naps favour generalisation over specific memories (A14, A15; two labs, small samples); infant memories fade in days and reminders recover them mainly in the original context (A16); adult extinction adds context-bound inhibitory learning (B1); networks forget catastrophically (C10).
**Contested:** violation-of-expectation (A3, A4); newborn imitation (A10, A11); reconsolidation updating in humans (B3, B4); critical-period sharpness (B8); joint attention links (A12); generality of surprise and Goldilocks effects (A5, A6); curricula in ML (C1, C2); whether early learning is easier to change.
**Analogy only:** curiosity agents (C3-C6); headcam models (C7-C9) show what is learnable from data, not how children learn it; EWC (C10) as consolidation; any mapping from crystals to infant memories.

## 3. Sleep and consolidation (Sonnet subagent)

| id | citation | URL | opened? | what it shows |
|---|---|---|---|---|
| S1 | Diekelmann & Born 2010, Nat Rev Neurosci 11 | https://doi.org/10.1038/nrn2762 | abstract | Benefit depends on learning conditions and timing; slow-wave sleep supports systems consolidation; REM proposed for local synaptic consolidation |
| S2 | Cordi & Rasch 2021, Curr Opin Neurobiol 67 | https://doi.org/10.1016/j.conb.2020.06.002 | abstract | Key SWS-consolidation findings failed to replicate or hold under specific conditions; effects may be weaker and more task-dependent |
| S3 | Hu, Cheng, Chiu & Paller 2020, Psychol Bull 146 | https://doi.org/10.1037/bul0000223 | abstract | Targeted memory reactivation meta-analysis: 91 experiments, N = 2,004; overall Hedges' g = 0.29 [0.21, 0.38]; SWS g = 0.27; no effect in REM or wake |
| S4 | Friedrich et al. 2015, Nat Commun 6 | https://doi.org/10.1038/ncomms7004 | abstract | Same as A15 |
| S5 | Tononi & Cirelli 2014, Neuron 81 | https://doi.org/10.1016/j.neuron.2013.12.025 | abstract | Synaptic homeostasis hypothesis: sleep rescales synapses; a perspective (hypothesis) paper |
| S6 | Tadros, Krishnan, Ramyaa & Bazhenov 2022, Nat Commun 13 | https://doi.org/10.1038/s41467-022-34938-7 | abstract | A sleep-like phase of unsupervised local plasticity with noisy input recovered old tasks in artificial networks; shown in networks only |

Not opened, named from background knowledge (UNVERIFIED; open before citing): Wilson & McNaughton 1994 (Science 265:676-679); Rasch & Born 2013 (Physiol Rev 93:681-766); Rasch et al. 2007 (Science 315:1426-1429); Oudiette & Paller 2013; Walker & van der Helm 2009 (Psychol Bull 135:731-748) and critiques of REM-emotion claims; Gómez et al. 2006 (see A14, opened by the Opus subagent); Seehagen et al. 2015 (PNAS); McClelland et al. 1995 and Kumaran et al. 2016 (opened in the earlier source check); Shin et al. 2017 (deep generative replay); Hinton et al. 1995 (wake-sleep).

**Established:** TMR in NREM has a small effect (g about 0.3) in human memory tasks (S3); sleep-linked generalisation is shown in infants in at least two labs (S4/A15, A14); a sleep-like phase reduced forgetting in artificial networks (S6; networks only).
**Contested:** robustness of SWS-dependent benefits (S2); synaptic homeostasis as a general rule (S5); REM and emotional memory (critiques not read); how much adult sleep research transfers to infants.
**Analogy only:** replay and interleaving protect old knowledge in machine learning; none of it shows a "new frozen copy beside an old one".

## 4. Simulated senses and caregiver (Sonnet subagent)

| id | citation | URL | opened? | what it shows |
|---|---|---|---|---|
| D1 | Bahrick & Lickliter 2000 | https://pmc.ncbi.nlm.nih.gov/articles/PMC2704001 | opened | Same as A13 |
| D2 | Bahrick & Lickliter 2014, Curr Dir Psych Sci | https://digitalcommons.fiu.edu/psychology_fac/111 | UNVERIFIED | Redundancy helps amodal properties and can interfere with other information |
| D3 | Arandjelović & Zisserman 2017, "Look, Listen and Learn" | https://arxiv.org/abs/1705.08168 | abstract | Audio-visual correspondence alone learns useful features without labels |
| D4 | Owens & Efros 2018 | https://arxiv.org/abs/1804.03641 | abstract | Temporal-alignment prediction gives fused multisensory features |
| D5 | Neverova et al. 2014/15, ModDrop | https://arxiv.org/abs/1501.00102 | abstract | Dropping whole input channels in training gives robustness to missing modalities |
| D6 | Elman 1993, Cognition 48 | https://www.coli.uni-saarland.de/~crocker/Teaching/Connectionist/Cognition93-Elman.pdf | UNVERIFIED | "Starting small"; later disputed by Rohde & Plaut 1999 |
| D7 | Goldstein & Schwade 2008 | https://pubmed.ncbi.nlm.nih.gov/18466414/ | snippet (the abstract was opened by the Opus subagent, A7) | Contingent vs yoked responses |
| D8 | Thomaz & Breazeal 2008, Artif Intell | https://www.media.mit.edu/publications/teachable-robots-understanding-human-teaching-behavior-to-build-more-effective-robot-learners | UNVERIFIED | Human teachers use the reward channel for guidance and bias it positive |
| D9 | Asada et al. 2009, IEEE TAMD | https://www.ece.uvic.ca/~bctill/papers/ememcog/Asada_etal_2009.pdf | UNVERIFIED | Cognitive developmental robotics survey |
| D10 | Kaplan & Hafner 2006, Interaction Studies | https://bits.informatik.hu-berlin.de/~hafner/pub/papers/kaplan-hafner-IS06.pdf | UNVERIFIED | Joint attention is more than gaze following |
| D11 | Matiisen et al. 2017, teacher-student curriculum | https://arxiv.org/abs/1707.00183 | abstract | A teacher choosing subtasks by learning progress matches hand-built curricula |
| D12 | Omidshafiei et al. 2018 | https://arxiv.org/abs/1805.07830 | abstract | Learning to teach in cooperative multi-agent RL |
| D13 | Hadfield-Menell et al. 2016, cooperative IRL | https://arxiv.org/abs/1606.03137 | abstract | Teaching and learning as a cooperative game; assumes a reward the teacher knows |
| D14 | Jaques et al. 2018/19, social influence | https://arxiv.org/abs/1810.08647 | abstract | Counterfactual measurement of one agent's causal influence on another |
| D15 | Rolnick et al. 2019, experience replay for continual learning | https://arxiv.org/abs/1811.11682 | abstract | Replay reduces forgetting |

Gaps: no opened work on caregiver channels in small label-free encoders; no source for diffusing smell fields in gridworlds (that option is the subagent's own idea).

## 5. What this implies (hypotheses only; each needs its own experiment)

- **H1 New crystal on top is inhibitory-learning-like.** Adult relearning adds a competing association instead of erasing (B1, B2). Log which crystal wins in which context, as a counterpart to renewal and spontaneous recovery.
- **H2 Trigger on surprise, not on a calendar.** Infants learn more after expectation violations (A5); therapy targets violated expectations (B1). A re-tuning candidate could require sustained prediction error against the existing crystal in one region. Use the Goldilocks idea (A6) to ignore trivially predictable or pure-noise inputs (C6).
- **H3 "Guided" means contingent.** Contingent feedback beat identical non-contingent input in infants (A7, A8). The caregiver or operator signal should be timed to Daneel's own outputs. Whether this carries to software is unknown.
- **H4 Sleep pass between candidate and frozen.** Sleep favoured abstraction in infants (A14, A15). Build the candidate crystal during the software sleep cycle with replay of old material, and judge it on generalisation to held-out variants, not on fit to recent samples.
- **H5 Reminders before re-tuning.** Infant memories are recovered by context-matched reminders (A16). Before a new crystal, check whether re-presenting the old crystal's context restores its fit; if it does, the problem was retrieval, not knowledge.
- **H6 Synchrony across senses.** Once there is more than one sense, require temporally synchronous evidence before forming or re-tuning a crystal (A13, D1).
- **H7 Early commitment costs.** Early narrowing (B6) and early adversity (B7) suggest the first crystals may bias everything after; keep the base encoder snapshot.
- **H8 Do not over-engineer curricula.** Curricula help mainly under tight budgets or noisy data (C2); the infant curriculum comes from the body and environment (A18).

**What cannot be inferred for software:** that a small encoder behaves like an infant; thresholds from infant effect sizes (g about 0.2); that "sleep", "contingency" or "surprise" have software mechanisms equivalent to spindles, neurogenesis or GABA maturation; the duration, timing or number of replay passes in a sleep cycle; that the TMR effect (g about 0.3) carries over; that headcam machine-learning studies show how infants learn.

## 6. Staged design from the Sonnet subagent (proposal; estimates not measured)

See the test plan, "Stages 1-3" section, for the stages, arms, metrics and falsifiers. Cost estimate: roughly 4-6 extra CPU days if every arm uses 10 seeds; under 2 extra days if Stage 1 and 2 use 5 seeds and 10 only for the confirmatory arm.
