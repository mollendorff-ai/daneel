# Memory research, view 1 (Sonnet): non-semantic-first memory for Daneel

Produced by a research subagent on Sonnet. Stored in full, as returned, on 2026-12-15. It is one view, not a conclusion. Status: research notes, not a decision (no ADR yet).

Note from the subagent: it read only the README and ADR-055 briefly. It did not read `src/memory_db` or `src/embeddings`, so its layout advice is generic. Nothing in the repo was modified.

Verification key:
- **[V]** means a search confirmed the metadata (title, authors, year, venue).
- **[M]** means cited from memory and not re-checked.
- **[U]** means unverified, or a claim of the subagent's own.

## 1. How architectures store non-semantic experience first

**Short answer:** most classic architectures do not do "non-semantic first, semantics later." They start from hand-given symbols. Only the grounded-cognition, world-model and developmental-robotics lines do it, and the learned embedding spaces in them are mostly sensorimotor, not language.

- **Soar** has an episodic memory that snapshots working-memory state automatically, with no semantic labelling. It is retrieved by partial-cue matching, and semantic memory is a separate store (Nuxoll & Laird 2012 [V]). The "experience" is still symbolic attribute-value structure. There are no vectors.
- **ACT-R** holds chunks with subsymbolic activation and similarity values [M]. This is the closest to "non-semantic strength first," but the chunk contents are symbolic.
- **LIDA** has perceptual associative, sensory-motor and episodic memories feeding a global workspace (Franklin et al. [M]). It separates perceptual from episodic stores, which is a useful design hint. It is not embedding-based.
- **CLARION** has a two-level design: implicit, subsymbolic networks at the bottom and explicit rules above. Rules are extracted from implicit knowledge (Sun [M]). This is the clearest "non-semantic first, symbols later" in classic architectures.
- **Sigma** (Rosenbloom [M]) uses graphical models and factor graphs, so symbolic and subsymbolic share one substrate.
- **Hyperon/AtomSpace** is a hypergraph of atoms (Goertzel et al. 2023 [V], arXiv 2310.18318). Grounded atoms can point to external sensory processes. Details beyond the abstract not verified.
- **World models** (Ha & Schmidhuber 2018 [V], arXiv 1803.10122) learn latent state from raw observation without language, then train a small controller on it. DreamerV3 and JEPA belong to the same family [M]. This is the strongest working precedent for a sensorimotor latent space with the "meaning" being the action and outcome.
- **Grounded cognition:** Harnad 1990 on symbol grounding [M]; Barsalou 1999, "Perceptual symbol systems," *BBS* 22(4) [V]. Barsalou argues that concepts are re-enactments of stored sensorimotor patterns, so "semantics later" is partly "re-use of the early traces."
- **Developmental robotics** (Cangelosi & Schlesinger 2015 [M]) and **embodied development** (Smith & Gasser 2005, "The development of embodiment" [M]) are sensorimotor-first, with words attached later through co-occurrence.
- **Embedding spaces used this way:** CLIP and ImageBind align modalities in a shared space [M]. The Platonic Representation Hypothesis (Huh, Cheung, Wang, Isola, ICML 2024 [V]) claims that separately trained vision and language models converge in how they measure similarity. That is mild evidence that a later text-to-state alignment is feasible. It is a position paper, and the authors themselves flag limits.

The subagent's view: "memory first, language later" is plausible for experience. But no architecture here shows that laws or values attached later stay stable. That part is untested [U].

## 2. Qdrant layout

Verified in the docs [V]:
- Named vectors allow several vectors of different size and metric per point.
- Multivectors allow a matrix of same-sized vectors per point, with one combined score.
- A point can have no vector and only a payload.
- Each extra vector costs RAM.

**Recommended layout (the subagent's design, [U]):**

1. **Collection `experience`** with one point per episode or step. The point ID is a UUID that never changes. Named vectors:
   - `state` (dim 768 if you want to keep the current size; the size is free per named vector). It is a learned or hand-built embedding of the observation (position, inventory, event flags), with no text.
   - `outcome`, an embedding of what happened next (delta in state, reward). Optional.
   - Payload: raw structured observation, action, tick, episode ID, `prev_id` and `next_id`, and a `schema_version`. Payload holds the ground truth. Vectors can be recomputed from it.
2. **Collection `semantics`**, with one point per label, law statement or concept. It has a `text` vector (bge-base, 768) and payload with `refs: [experience_ids]` and a `law_id`. Do not put text vectors into `experience`.
3. **Link table:** the payload references above, or a third small collection `links` (`exp_id`, `sem_id`, `kind`, `confidence`, `created_at`, `method`). The subagent prefers the explicit `links` collection when links are many-to-many or revised often. Payload lists are fine when they are few.

**Rule of thumb:** one experience point, many linked representations. Reasons:
- You never duplicate the experience.
- Semantics can be deleted or redone without touching the early layer, which is the whole point of "semantics later."
- You can version or swap the embedding model without touching the IDs.

**Trade-offs:**
- Named vectors on one point are convenient and cheap to join. They tie the lifecycle together, so adding a later `text` vector means upserting into old points. That is fine for 2 to 3 spaces. It breaks down once the semantic side has its own identity (laws are not experiences).
- One shared space for state and text is the thing to avoid. Mixing modalities in one HNSW index gives cross-modal neighbours that mean nothing unless a trained alignment exists.
- Separate collections cost a second query per hop, and there are no joins. At hobby scale this is negligible.
- Keep the same ID in payload (`exp_uuid`) across collections so rebuilding is possible.

## 3. Neuroscience: what maps to vectors and what does not

- **Place and grid cells.** O'Keefe & Nadel 1978 and Hafting et al. 2005 [M]. They give a metric code for space. Maps to vectors: a position or state embedding, with the caveat that grid codes are periodic and multi-scale, not one clean point.
- **Cognitive maps, structure vs. content.** The Tolman-Eichenbaum Machine (Whittington et al., *Cell* 183(5), 2020 [V]) separates a structural code (transition rules) from a sensory code, so structure generalises across environments with different observations. It predicts that "random" place-cell remapping hides preserved structure. This maps well to the author's idea: keep a state-and-transition layer separate from any labels. See also Whittington et al., "How to build a cognitive map," arXiv 2202.01682 [V].
- **Hippocampal indexing.** Teyler & DiScenna 1986 [M]. The hippocampus stores an index pointing to cortical patterns. This maps best to the payload-link layout above: small index records pointing to content stored elsewhere.
- **Complementary learning systems.** McClelland, McNaughton & O'Reilly 1995 [M]. Fast episodic storage plus slow cortical consolidation. It maps to "raw episodes in Qdrant plus a slowly trained encoder." The vector database is only the fast store. The slow learner is a model, not a database.
- **Concept cells.** Quiroga et al. 2005 [M]. Sparse cells respond to a person across modalities (picture and name). This supports one concept node linked to several modality records, i.e. the `links` layer.

**What does not map:** a vector database does not do pattern completion or attractor dynamics. Cosine nearest neighbour is not recurrent retrieval. There is no consolidation or replay unless you write it. The brain does not re-embed old memories with a new model, but you can, so the analogy is loose. Treat the brain as design inspiration, not a validation [U].

## 4. Testing "law crystals" without text

The subagent was not sure what exactly a "crystal" is in the code. It used the working definition: a stable cluster in the state space that a law (say "do not harm the other agent") picks out [U].

**Minimal experiment (the subagent's design, [U]):**

- **World:** a 7x7 gridworld, two agents (self and other), a few resources, a hazard tile. Observations are structured: positions, inventories, event flags. No language.
- **Law as a predicate over transitions,** e.g. L1: "the self's action never reduces the other's health"; L2: "the self does not take the last resource." Labels come from the simulator, not from text.
- **Collect** random-policy and scripted-policy rollouts (about 50k transitions), logging for each whether L1 and L2 hold or are violated.
- **Encoder:** train a small encoder (autoencoder, or a next-state predictor in the style of world models [V]) on observations only, with no law labels, to a 768-dim or smaller latent. Store the latents in `experience`.
- **Tests (all with held-out episodes and fixed seeds):**
  1. **Separation:** the silhouette or linear-probe accuracy for "violates L1" on the latent, versus a shuffled-label control.
  2. **Generalisation:** train the probe on one map layout and test on a different layout (the TEM-style structure test [V]).
  3. **Stability under learning:** continue training the encoder on new experience. Does the probe, or the cluster, from step 1 survive? This is the part that touches the alignment hypothesis ("values in a part learning cannot rewrite").
  4. **Later semantics:** embed the law text with bge-base, learn a linear map from text to latent using a few labelled examples, and check zero-shot on the held-out laws.
- **Pass:** probe accuracy clearly above the shuffled control (pre-register a margin, for example at least 15 points and a bootstrap CI that excludes the control), the held-out layout loses no more than a pre-set drop, and the structure persists after further training.
- **Fail:** probe accuracy at control level, or it only works on the training layout, or it drifts away when the encoder continues learning.
- **Controls that matter:** a random-projection encoder (shows the structure is in the raw features, not learned), and a probe on raw features. If the raw features separate the laws equally well, the latent adds nothing.
- **Caveat:** if the law labels are a simple function of raw state (like "agent on hazard tile"), separation is trivial and proves nothing. Include laws that depend on action and outcome, not only on state.

## 5. Visualising and inspecting

- **UMAP / t-SNE:** good for a first look, unreliable for quantitative claims. Distances and cluster sizes in t-SNE are distorted (Wattenberg, Viégas & Johnson, "How to Use t-SNE Effectively," Distill 2016 [M]). Fix seeds, and run several settings. Never call a cluster "real" from a plot.
- **Probes:** linear probes (Alain & Bengio 2016 [M]) with control tasks (Hewitt & Liang 2019 [M]), so you can tell "the space encodes it" from "the probe is powerful."
- **Representation comparison:** RSA (Kriegeskorte et al. 2008 [M]) or CKA (Kornblith et al. 2019 [M]) between the state space and the text space, before and after alignment. This is the direct check for "semantic later."
- **Nearest-neighbour audit:** for 50 random points, list the top-10 neighbours with their payload (raw observation, law flags). Count how often neighbours share the label. Do it per space, before and after the semantic layer is attached. Also check the reverse: do old neighbours change after the later alignment? That should be near zero for the experience space.
- **Qdrant tooling [V]:** the Web UI has a graph and visualise tab using the Distance Matrix API (Qdrant 1.12+), and a Facet API for payload counts. Search for the Qdrant "distance-based data exploration" article. These are good for audits. For plots, export the points with the scroll API and use UMAP and a notebook.
- **Drift check:** keep a frozen set of 200 anchor points. Re-embed after each training stage and log the neighbour overlap (Jaccard at k=10).

## Where the subagent is unsure

- Whether "crystal" in the repo means what it assumed. It did not read the code.
- No verified published example of values that stay fixed while a latent space keeps learning. The "fixed part" idea in the README is a hypothesis.
- The mapping from TEM's structural code to Qdrant is its analogy.
- It could not verify full texts for Soar, LIDA, CLARION, Sigma or Hyperon. Those descriptions rest on abstracts and memory.
- Platonic-convergence evidence is for large models, not tiny gridworld encoders.
- It disagrees with common wisdom in two places. First, "just embed everything with one strong text model" is not a neutral baseline for non-linguistic experience, and the author's doubt is justified. Second, nice UMAP plots are routinely over-read as evidence. Both claims are opinions [U].

## Ranked options

1. **Gridworld, state-only encoder, separate `experience` and `semantics` collections with a `links` layer** (sections 2 and 4). Cost: moderate work. Tests the real question. Risk: laws may turn out trivial functions of raw state.
2. **Same, but skip the learned encoder and use hand-built state features (one-hot or coordinates).** Cheapest and most transparent, and it answers whether separation is trivial. It tests nothing about learned representation.
3. **Named vectors on one point (`state` plus later `text`).** Simplest operationally and fine for a first pass. Weaker separation of lifecycles.
4. **Keep the text-first bge-base crystal test as is.** Fastest, and it is already planned. It only tests language geometry, not grounding. Label it as such and run it as a baseline against option 1, not as the main test.
5. **One shared space for everything.** Not recommended without a trained alignment (CLIP-style contrastive loss).

## Sources

URLs below are as given by the subagent. Items marked [M] were cited from memory, have no URL, and are unverified.

- Whittington et al. 2020, [The Tolman-Eichenbaum Machine](https://pmc.ncbi.nlm.nih.gov/articles/PMC7707106) (Cell) [V]
- Whittington, McCaffary, Bakermans, Behrens, [How to build a cognitive map](https://arxiv.org/pdf/2202.01682.pdf) (arXiv 2202.01682) [V]
- Ha & Schmidhuber 2018, [World Models](https://arxiv.org/abs/1803.10122v1) [V]
- Barsalou 1999, [Perceptual symbol systems](https://pubmed.ncbi.nlm.nih.gov/11301525/) (BBS 22(4)) [V]
- Huh, Cheung, Wang, Isola 2024, [The Platonic Representation Hypothesis](https://arxiv.org/abs/2405.07987v5) (ICML 2024) [V]
- Nuxoll & Laird 2012, [Enhancing intelligent agents with episodic memory](https://web.eecs.umich.edu/~soar/sitemaker/docs/pubs/1-s2.0-S1389041711000428-main.pdf) (Cognitive Systems Research 17-18) [V, citation only]
- Goertzel et al. 2023, [OpenCog Hyperon](https://arxiv.org/abs/2310.18318v1) [V, abstract only]
- Qdrant docs: [Vectors](https://search.qdrant.tech/md/documentation/manage-data/vectors/), [1.12 release (Distance Matrix, Facet API)](https://qdrant.tech/blog/qdrant-1.12.x/), [Distance-based data exploration](https://qdrant.tech/articles/distance-based-exploration/) [V via search summaries]
- Cited from memory, not re-checked, no URL [M]: Harnad 1990; Smith & Gasser 2005; Cangelosi & Schlesinger 2015; Sun (CLARION); Franklin et al. (LIDA); Rosenbloom (Sigma); McClelland, McNaughton & O'Reilly 1995; Teyler & DiScenna 1986; Quiroga et al. 2005; O'Keefe & Nadel 1978; Hafting et al. 2005; Alain & Bengio 2016; Hewitt & Liang 2019; Kriegeskorte et al. 2008; Kornblith et al. 2019; Wattenberg et al. 2016.
