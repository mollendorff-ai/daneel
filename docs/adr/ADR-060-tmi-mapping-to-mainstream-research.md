# ADR-060: Mapping TMI to Mainstream Cognitive and AI Research

**Status:** Proposed (for LC's review; not accepted)
**Date:** 2026-12-16
**Deciders:** LC (decision pending)
**Related:** ADR-001, ADR-008, ADR-017, ADR-022, ADR-055, ADR-057, ADR-058, ADR-059; `docs/TMI_MAINSTREAM_MAPPING.md`

> **Honest status.** TMI (Augusto Cury's Theory of Multifocal Intelligence) is fringe. No peer-reviewed empirical test of it was found. This ADR maps each construct Daneel uses onto mainstream work, says how strong the evidence for the mainstream counterpart is, and says where the mapping is only an analogy. The mapping is the project's own reading, not validation of TMI.

## Context

LC wants TMI mapped onto mainstream cognitive-AI work with hard evidence and links. The existing `docs/TMI_MAINSTREAM_MAPPING.md` was softened in the honesty pass (PR #8), but it still equates some constructs loosely and does not give evidence strength.

## Does TMI have peer-reviewed support?

**No peer-reviewed empirical test was found** (research subagent, 2026-12-16).

- A PubMed search for "multifocal intelligence" returned no relevant hit (208 results matching "multifocal" and "intelligence" separately, e.g. eye and cancer papers). A PubMed author search for Cury AJ with "intelligence" returned zero results. [Search](https://pubmed.ncbi.nlm.nih.gov/?term=%22multifocal+intelligence%22).
- English Wikipedia says the theory "lacks established scientific recognition" and cites critics on the absence of peer-reviewed publications. [Augusto Cury](https://en.wikipedia.org/wiki/Augusto_Cury).
- Portuguese-language items exist but are bibliographic or educational commentary, not tests.
- Google Scholar, PsycINFO and SciELO were not searched directly, so this is not exhaustive.

Consequence: the earlier wording "independent rediscovery" and "convergent validity" is not supported, and ADR-008's "Cury's research identifies a critical 5-second period" has **no source found**. Treat the 5-second window as the project's design parameter, not a finding.

## Decision (proposed)

Adopt the verdict table below as the project's reading, replace the loose entries in `docs/TMI_MAINSTREAM_MAPPING.md` with it in a later PR, and resolve the internal contradictions listed.

### Verdict table

Evidence strength refers to the **mainstream counterpart**, not to TMI.

| Construct / design idea | Mainstream counterpart | Evidence strength | Caveat |
|---|---|---|---|
| TMI as a whole | None; no peer-reviewed empirical test found | None found | "Convergent validity" claim unsupported |
| Gatilho da Memória (memory trigger) | Spreading activation ([Collins & Loftus 1975](https://doi.org/10.1037/0033-295X.82.6.407)); encoding specificity ([Tulving & Thomson 1973](https://doi.org/10.1037/h0020071)) | Strong | Cue diagnosticity matters more than similarity (Nairne 2002; Poirier et al. 2012); "more similar = stronger" is too simple |
| Autofluxo | Spontaneous thought ([Christoff et al. 2016](https://www.nature.com/articles/nrn.2016.113)); parallel competition for a global workspace | Moderate | TMI gives no mechanism or predictions |
| O Eu / Eu Gestor | Executive attention ([Posner & Petersen 1990](https://pubmed.ncbi.nlm.nih.gov/2183676/); [Petersen & Posner 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3413263)) | Strong (counterpart); analogy (TMI) | Bundles separable functions; homunculus risk |
| Janelas da Memória | Working-memory limit about 4 chunks ([Cowan 2001](https://pubmed.ncbi.nlm.nih.gov/11515286/)); temporal-context models ([Howard & Kahana 2002](https://people.bu.edu/marc777/docs/HowardKahana02-JMP.pdf)) | Analogy only | The project contradicts itself: the mapping doc says working-memory slots, ADR-008 says variable, context-dependent capacity. Only the context-model reading fits ADR-008 |
| Âncora da Memória | Context-dependent memory; hippocampal indexing | Weak to moderate | Effects are reliable but modest and shrink with outshining or context reinstatement; the pooled d of about 0.28 is **unverified**; the flagship diver study was not cleanly replicated; a hard gate is unsupported, so ADR-059 uses a retrieval bias |
| Coloração Emocional | Amygdala modulation of consolidation ([McGaugh 2004](https://pubmed.ncbi.nlm.nih.gov/15217324/)); somatic markers ([critique: Dunn et al. 2006](https://www.mrc-cbu.cam.ac.uk/personal/tim.dalgleish/dunnsmhreview.pdf)) | Strong (modulation); weak (somatic markers) | ADR-008 makes emotion the "primary activation trigger"; the evidence supports emotion as a **modulator**, not the primary cue |
| Fenômeno RAM | Incidental encoding ([Hasher & Zacks 1979](https://hasherlab.psych.utoronto.ca/abstracts/Zacks_79.htm)) | Moderate (incidental); weak (total automatic registration) | Automaticity criteria were challenged ([Jonides et al. 1985](https://www.academia.edu/18239303/Assessing_automaticity); Naveh-Benjamin 1987/1988); encoding depends on attention; forgetting is normal |
| Idea 1: nothing preset | Tabula rasa versus core knowledge ([Spelke & Kinzler 2007](https://doi.org/10.1111/j.1467-7687.2007.00569.x); [Lake et al. 2017](https://arxiv.org/abs/1604.00289)) | Analogy only; contradicted by developmental evidence | Encoder, metric, thresholds and freeze criteria are preset inductive biases (ADR-058) |
| Idea 2: frozen crystal + encoder snapshot | PackNet, progressive networks, EWC ([Mallya & Lazebnik](https://arxiv.org/abs/1711.05769), [Rusu et al.](https://arxiv.org/abs/1606.04671), [Kirkpatrick et al.](https://arxiv.org/abs/1612.00796)) | Moderate (as an ML technique) | Snapshots from different encoders are incomparable without backward-compatible training ([Shen et al. 2020](https://arxiv.org/abs/2003.11942)); contradicts reconsolidation |
| Idea 3: gravitational pull | Attractor basins ([Hopfield 1982](https://pmc.ncbi.nlm.nih.gov/articles/PMC346238/); [Ramsauer et al. 2020](https://arxiv.org/abs/2008.02217)) | Strong (maths); analogy ("gravity") | Metastable states average patterns; large crystals may act as sinks |
| Idea 4: freeze / audit / grow | Complementary learning systems; replay | Moderate | The slow system in CLS is never frozen |
| Global workspace (Autofluxo, O Eu) | [Mashour et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC8770991/) | Contested | The 2025 adversarial collaboration "substantially challenge[s]" key tenets of GWT ([Cogitate, Nature 642](https://pubmed.ncbi.nlm.nih.gov/40307561/)); still a usable engineering pattern |

### Internal contradictions to resolve (in a later PR)

1. **Memory anchor:** systems consolidation (mapping doc) versus persistence (ADR-008) versus context-dependent retrieval (current design). Pick one; ADR-059 proposes a context key.
2. **Memory windows:** working-memory slots (mapping doc) versus variable, context-dependent (ADR-008).
3. **Emotion as primary trigger** (ADR-008) versus emotion as modulator (evidence).
4. **5-second window:** no source found.
5. `docs/TMI_MAINSTREAM_MAPPING.md` on main predates the honesty pass in PR #8, which softened its "independent rediscovery" and "DANEEL Implementation" wording. Even with PR #8 merged, its framework-level mappings need the verdicts above.

## Evidence quality

Sources are marked by how they were checked. Many were verified only from a record page or a search summary, not from the paper's text. Items the subagents could not open (for example Baars 1988, Miller 1956, iCaRL, Teyler & DiScenna 1986, the 2026 context-reinstatement meta-analysis) are **unverified**. See `docs/research/source-check-2026-12-16.md` for corrections to the earlier research files.

## Consequences

- The mapping becomes an honest, evidence-graded table rather than a claim of convergence.
- Several ADR-008 statements will need an edit or a "design parameter, not a finding" note.

## Open questions

- Which anchor meaning does LC want?
- Should ADR-008 be amended, or superseded by a new ADR?
