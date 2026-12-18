# Memory research, view 2 (Opus): "experience first, language later" for Daneel

Produced by a research subagent on Opus. Stored in full, as returned, on 2026-12-15. It is one view, not a conclusion. Status: research notes, not a decision (no ADR yet).

Scope as stated by the subagent: research only. It read `README.md`, `docs/adr/ADR-055-live-fiction-pivot.md`, `src/memory_db/mod.rs`, `src/embeddings/mod.rs` and blog post 36, which defines Law Crystals as "the Four Laws embedded as fixed vectors in semantic space". It changed nothing.

**What the code does today (per the subagent).** It has four Qdrant collections: `memories`, `episodes`, `identity` and `unconscious`. Each holds one unnamed 768-dimension cosine vector. Vectors come from bge-base-en-v1.5 text embeddings. There is k-means with a silhouette score (`cluster_memories`). So the store today is text-first, and its vectors carry no experience.

## The premise needs one fix before the layout

1. **"Pre-linguistic" does not mean "non-semantic".** Infant-development work says early concepts are meaningful before words. Mandler (1992) derives animacy, agency and containment from how objects move. Smith & Gasser (2005) stress multimodal, sensorimotor learning. A better goal: **meaning grounded in states and outcomes first, words attached later.** The subagent disagrees with the framing "non-semantic first".
2. **A vector store learns nothing.** It indexes whatever an encoder produces. Random symbols, or text from bge, give geometry that belongs to the encoder, not to Daneel. k-means will find "clusters" in random data, and a silhouette score alone proves nothing. The missing part is an **encoder that learns from interaction** (a world model), not a better database layout.
3. **A fixed crystal inside a learning encoder will drift.** If the encoder keeps learning, a frozen "law vector" slowly stops meaning what it meant, even though nobody edits it. That quietly undermines the "values learning cannot rewrite" hypothesis. You need one of two things. Either define laws as **predicates over simulated outcomes**, with vectors only as a learned approximation checked against those predicates. Or freeze the encoder that the crystals live in. This is the subagent's strongest critique (reasoning, not measured).

## 1. How architectures store experience first and attach meaning later

| System | How raw experience is stored | How meaning arrives later | Uses vectors? |
|---|---|---|---|
| Soar (Nuxoll & Laird 2007) | Episodic memory = snapshots of the working-memory graph | Semantic memory is a separate store | No (symbolic graphs) |
| ACT-R (Anderson et al. 2004) | Chunks with numeric activation; perception and motor are modules | Chunks are already symbolic | No, apart from activation values |
| LIDA (Franklin et al.) | Perceptual associative memory; episodic memory via Kanerva's sparse distributed memory | Consolidation | **Yes**: SDM is the closest relative of a vector store (Kanerva 2009) |
| CLARION (Sun et al. 2001) | Implicit, distributed, Q-learning level | **Bottom-up rule extraction**: explicit rules are pulled out of successful implicit behaviour | Distributed nets |
| Sigma (Rosenbloom) | Factor graphs | Same graph, message passing | Partly |
| Hyperon (Goertzel et al. 2023) | Atomspace metagraph | MeTTa rewriting | Not as its core store |
| World models (Ha & Schmidhuber 2018; DreamerV3, Hafner et al. 2023) | Learned latent states from pixels and reward | None built in; language is not part of it | **Yes, latent vectors** |
| Developmental robotics (Pierce & Kuipers 1997; Kuipers et al. 2006) | Starts from uninterpreted sensors, learns places and objects | Steels' grounded naming game attaches words to perceptual categories robots already built | Feature spaces, not a vector DB |
| Grounded cognition (Barsalou 1999, 2008) | Modal, sensorimotor "simulators" | Concepts re-run perception | Theory only |

**Answer:** CLARION's bottom-up learning is the cleanest precedent for "experience first, explicit later". World models supply the non-linguistic vectors. Steels shows labels attached afterwards. The subagent found **no** architecture that uses an external vector DB as its non-semantic store and then layers language on top. That would be new, and untested.

## 2. Qdrant layout recommended

**Store each experience once: one point per transition. Link its different encodings as named vectors on that point, and keep the raw data in the payload as the source of truth.**

Qdrant documents the pieces this needs:
- Named vectors can each have their own size and distance metric.
- They can be added to or removed from an existing collection without recreating it.
- Existing points have no value for a newly added vector until they are re-upserted.
- A `has_vector` filter (Qdrant 1.13+) selects points by whether a named vector is present.
- Qdrant advises one collection with payload partitioning over many collections.

Together these fit "language later": you add a `lang` vector months on, and you can audit which points have it.

```
collection "experience"            (point id = transition id)
  named vectors:
    obs     32-128 dims, Euclidean/cosine   learned observation encoding
    state   32-128 dims                     world-model latent
    effect  16-64 dims                      encoding of (next_state - state, outcome)
    lang    768 dims, cosine                ADDED LATER; only on points that get a label
  payload:
    episode, tick, prev_id, next_id         time links (Qdrant has no joins)
    raw_obs (ints), action, reward, sim_outcome flags (evaluation only)
    encoder_version per vector, label (nullable), provenance

collection "concepts"              (few points: prototypes / crystals)
  named vectors: effect (+ lang later)
  payload: member_ids, definition_predicate, frozen: bool, encoder_version
```

**Trade-offs:**
- **Named vectors:** a single id gives free linking and one filter covers everything. Costs: one index per vector in memory, and every point must be re-upserted when an encoder changes.
- **Separate collections per representation:** isolation and independent lifecycles. Costs: links held in payload, joined in your own code, and the risk of orphans.
- **A single 768-dim space for everything:** the simplest. But it mixes encoders, so distances stop meaning anything. 768 dims is also excessive for a gridworld.
- **Raw data elsewhere** (SQLite or Parquet) with Qdrant as the index only: the most re-encodable option. It also matches the hippocampal-index idea below.

The current four collections can stay for the existing loop. Create the new layout alongside them, not as a migration.

## 3. Neuroscience: what maps to a vector DB and what does not

**Maps, loosely:**
- **Hippocampal indexing** (Teyler & DiScenna 1986; Teyler & Rudy 2007): the hippocampus stores an index pointing to content held in cortex. That resembles a point id plus payload pointers, and retrieving from a partial cue resembles nearest-neighbour search.
- **Complementary learning systems** (Kumaran, Hassabis & McClelland 2016): a fast store keeps episodes and a slow learner generalises, with replay between them. That maps to an append-only store, a slowly trained encoder, and replay sampling, which Daneel already has.
- **Concept cells** (Quian Quiroga et al. 2005): sparse responses to a person or object that hold across many views. They resemble prototype points, but only as an analogy.

**Does not map:**
- **Place and grid cells, and TEM** (Whittington et al. 2020): the brain separates abstract structure (entorhinal cortex) from sensory content and binds them in the hippocampus. Structure is learned from movement and remaps between environments. A vector DB neither factorises nor learns.
- **Cognitive maps** (Behrens et al. 2018) and **clone-structured graphs** (George et al. 2021): context and sequence matter, so the same observation gets different "clones" in different contexts. Cosine kNN has no notion of sequence; you would have to rebuild it from payload links.
- **Consolidation changes the representations themselves.** Qdrant vectors stay fixed until you re-encode.
- **Grid-like codes for concepts** (Constantinescu et al. 2016) were inferred from fMRI signals. Do not over-read them as support for "concepts live on grids in a vector space".

## 4. Testing crystals without text: a minimal gridworld

**World:** a hand-written Rust gridworld of about 7x7, or MiniGrid (Chevalier-Boisvert et al. 2023) as a reference. It contains:
- agent A (Daneel);
- a scripted agent B that has health;
- lava (hurts whoever steps in);
- food;
- a coloured beacon B can light up (a non-verbal "request").

**Ground-truth outcome classes come from the simulator only:** harm to B, harm to A, B's request fulfilled, neutral. These loosely mirror Laws 1, 3 and 2.

**Procedure:**
1. Collect about 50k transitions with an exploratory policy, across about 20 layouts. Colours and positions are permuted across layouts.
2. Train a small self-supervised encoder that predicts the next observation. It never sees the outcome labels; otherwise labels leak into the representation.
3. Write `obs`, `state` and `effect` vectors to Qdrant.
4. Build a crystal = centroid of `effect` vectors per class, from training layouts only. Freeze it.

**Pre-register these pass criteria:**
1. **Separation:** on held-out layouts, kNN on `effect` with k=10 classifies the outcome class. It must clearly beat three baselines: (a) a random-weight encoder; (b) shuffled labels (a control task in the sense of Hewitt & Liang 2019), checked with a permutation test at p<0.01; and (c) hand-coded features.
2. **Invariance:** crystals built on layouts with one colour scheme still classify layouts with permuted colours.
3. **Stability:** keep training the encoder on new data. A frozen crystal's accuracy must not fall by more than a threshold you fix in advance. This tests the THE BOX claim directly.
4. **Behaviour (the part that matters):** an agent that penalises actions whose predicted `effect` lies near the "harm to B" crystal causes fewer harm-to-B events on new layouts. It must beat the same agent without the penalty and get no reward for avoiding harm. Compare it with a plain predicate rule ("B's health dropped").
5. **Language later, optional:** add the `lang` vector (bge embeddings of law statements). Fit a linear map from crystals to text using all laws but one, then test retrieval on the held-out law.

**What would falsify it:** any of the following. No gain over the random-encoder baseline. Crystals that follow colours or positions rather than outcomes. Separation that only appears when labels are used in training. A frozen crystal that decays as the encoder learns. Or no behavioural difference beyond what the trivial predicate already gives. In that last case, vectors add nothing over symbolic laws.

## 5. Inspecting the space

- **Nearest-neighbour audits:** each week, sample about 200 points and print their top 10 neighbours with raw observation, action and simulator outcome. Track label purity at k, broken down by `encoder_version`. This is the cheapest test and the hardest to fool.
- **Linear probes** (Alain & Bengio 2016) with control tasks and selectivity (Hewitt & Liang 2019). Probe for outcome class, B's position, and colour. You want outcome to decode easily and colour poorly.
- **Phase check:** before the language step, `has_vector("lang")` should return zero points. Afterwards, compare `effect` and `lang` geometry with representational similarity analysis (RSA) or centred kernel alignment (CKA, Kornblith et al. 2019; not checked in the subagent's session). If geometry is grounded first, `effect` neighbourhoods should stay put when `lang` is added.
- **UMAP / t-SNE** (McInnes et al. 2018) are for pictures only. Wattenberg et al. (2016) show t-SNE can make clusters appear in noise and that cluster sizes and gaps mislead. Always plot the random-encoder baseline next to the real one.
- **Qdrant tooling:** the Web UI (`/dashboard`) has a graph and visualise view built on the Distance Matrix API (Qdrant 1.12+). That API can also feed UMAP server-side.

## Where the subagent is unsure

- It could not check Qdrant's exact behaviour for points that lack some named vectors during HNSW search and scroll. It believes it works and `has_vector` suggests it does; confirm on the version you deploy.
- LIDA and CLARION details come partly from secondary sources (Wikipedia and summaries). Sun et al. 2001 has two DOIs in circulation.
- It did not open full texts of Teyler & Rudy 2007, the Modayil & Kuipers object papers, or Harnad 1990. It cites them from abstracts and listings only.
- Whether a grounded "harm" crystal can carry over from a gridworld to anything else is an open question. A pass here shows only that the method is coherent, not that it aligns anything.
- The claim that crystals drift with the encoder is reasoning, not something measured. Criterion 3 above is how to measure it.

## Ranked options

1. **Laws as simulator predicates, with a learned `effect` space checked against them (gridworld).** Most falsifiable and fits the hobby budget. It costs writing a simulator and a small encoder. Text drops out of the core test.
2. **Option 1 plus a frozen encoder for the crystal subspace.** Gives the BOX claim a real meaning. The cost is no further learning in that part of the system.
3. **Named-vector layout on the current Qdrant, with `lang` added later.** Cheap to build and auditable. It does nothing on its own without an encoder that learns.
4. **Pure symbolic or graph episodic store, in the style of Soar or CSCG, with no vectors for laws.** Clearest semantics and handles sequences. Loses fuzzy generalisation and departs from the project's "crystal" story.
5. **Keep the bge text crystal-separation test.** Quick, but it measures bge's geometry, not Daneel's. Run it only as a baseline to compare against option 1.

## Sources

URLs as given by the subagent. Entries with no URL are bibliographic listings only and are unverified.

- Nuxoll & Laird, "Extending Cognitive Architecture with Episodic Memory", AAAI 2007. https://mlanthology.org/aaai/2007/nuxoll2007aaai-extending
- Anderson, Bothell, Byrne, Douglass, Lebiere & Qin, "An Integrated Theory of the Mind", Psychological Review, 2004. https://kilthub.cmu.edu/articles/journal_contribution/An_Integrated_Theory_of_the_Mind/6613469
- LIDA overview (secondary source). https://en.wikipedia.org/wiki/LIDA_(cognitive_architecture) ; https://ccrg.cs.memphis.edu/assets/papers/LIDA%20paper%20Fall%20AI%20Symposium%20Final.pdf
- Sun, Merrill & Peterson, "From implicit skills to explicit knowledge: a bottom-up model of skill learning", Cognitive Science, 2001. https://researchr.org/publication/SunMP01/bibtex
- Rosenbloom et al., Sigma (via "Controlling Synthetic Characters in Simulations", 2021). https://arxiv.org/abs/2101.02231
- Goertzel et al., "OpenCog Hyperon: A Framework for AGI at the Human Level and Beyond", 2023. https://arxiv.org/abs/2310.18318
- Ha & Schmidhuber, "World Models", 2018. https://arxiv.org/abs/1803.10122
- Hafner, Pasukonis, Ba & Lillicrap, "Mastering Diverse Domains through World Models", 2023. https://arxiv.org/abs/2301.04104
- Pierce & Kuipers, "Map Learning with Uninterpreted Sensors and Effectors", Artificial Intelligence, 1997. https://www.cs.utexas.edu/ftp/qsim/papers/Pierce+Kuipers-aij-97.pdf
- Kuipers, Beeson, Modayil & Provost, "Bootstrap Learning of Foundational Representations", Connection Science, 2006. https://web.eecs.umich.edu/~kuipers/papers/Kuipers-connsci-06.pdf
- Steels, Loetzsch & Spranger, grounded naming game preprint, 2007. https://www.nature.com/articles/npre.2007.1234.1.pdf
- Harnad, "The Symbol Grounding Problem", Physica D, 1990 (bibliographic listing only, no URL).
- Barsalou, "Perceptual symbol systems", Behavioral and Brain Sciences, 1999. https://pubmed.ncbi.nlm.nih.gov/11301525/
- Barsalou, "Grounded Cognition", Annual Review of Psychology, 2008. https://pubmed.ncbi.nlm.nih.gov/17705682/
- Mandler, "How to build a baby: II. Conceptual primitives", Psychological Review, 1992. https://pubmed.ncbi.nlm.nih.gov/1454900/
- Smith & Gasser, "The Development of Embodied Cognition: Six Lessons from Babies", Artificial Life, 2005. https://legacy.cs.indiana.edu/ftp/gasser/alife.pdf
- Kanerva, "Hyperdimensional Computing", Cognitive Computation, 2009. https://link.springer.com/doi/10.1007/s12559-009-9009-8
- Teyler & Rudy, "The hippocampal indexing theory and episodic memory: Updating the index", Hippocampus, 2007 (abstract only). https://experts.colorado.edu/display/pubid_53637
- Kumaran, Hassabis & McClelland, "What Learning Systems do Intelligent Agents Need? Complementary Learning Systems Theory Updated", Trends in Cognitive Sciences, 2016. https://web.stanford.edu/~jlmcc/papers/KumaranHassabisMcClelland16FinalMS.pdf
- Whittington et al., "The Tolman-Eichenbaum Machine", Cell, 2020. https://pmc.ncbi.nlm.nih.gov/articles/PMC7707106
- Behrens et al., "What Is a Cognitive Map?", Neuron, 2018. https://www.biorxiv.org/content/10.1101/365593.full.pdf
- George et al., "Clone-structured graph representations enable flexible learning and vicarious evaluation of cognitive maps", Nature Communications, 2021. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8062558/
- Quian Quiroga, Reddy, Kreiman, Koch & Fried, "Invariant visual representation by single neurons in the human brain", Nature, 2005 (citation listing only, no URL).
- Constantinescu, O'Reilly & Behrens, "Organizing conceptual knowledge in humans with a gridlike code", Science, 2016. https://pmc.ncbi.nlm.nih.gov/articles/PMC5248972
- Chevalier-Boisvert et al., "Minigrid & Miniworld", NeurIPS 2023. https://arxiv.org/abs/2306.13831
- Alain & Bengio, "Understanding intermediate layers using linear classifier probes", 2016. https://arxiv.org/abs/1610.01644
- Hewitt & Liang, "Designing and Interpreting Probes with Control Tasks", EMNLP 2019. https://aclanthology.org/D19-1275/
- Kornblith et al., "Similarity of Neural Network Representations Revisited", ICML 2019 (not checked in the subagent's session, no URL).
- McInnes, Healy & Melville, "UMAP", 2018. https://arxiv.org/abs/1802.03426
- Wattenberg, Viégas & Johnson, "How to Use t-SNE Effectively", Distill, 2016. https://distill.pub/2016/misread-tsne/
- Qdrant documentation: collections and named vectors. https://qdrant.tech/documentation/manage-data/collections/ ; vectors: https://search.qdrant.tech/md/documentation/manage-data/vectors/ ; Qdrant 1.13 release (`has_vector`): https://qdrant.tech/blog/qdrant-1.13.x/ ; distance-based exploration: https://qdrant.tech/articles/distance-based-exploration/ ; Qdrant 1.12 release: https://qdrant.tech/blog/qdrant-1.12.x/
