# Memory in vector space for Daneel: combined research report

Date: 2026-12-15. Status: research notes for LC to read and decide on. This is not a decision, and no ADR has been written. ADRs come later, from these files, after LC decides.

Method: two independent subagents each browsed the web and answered the same five questions. One ran on Sonnet, one on Opus. Both reports are stored in full next to this file:

- [memory-research-sonnet.md](memory-research-sonnet.md) (Sonnet, view 1)
- [memory-research-opus.md](memory-research-opus.md) (Opus, view 2)

The coordinating session did not re-check the sources. Source status is as the subagents marked it ([V] verified by a search, [M] cited from memory, [U] unverified or the subagent's own claim). Entries with no URL are unverified.

## Bottom line

Both views agree that a text-embedding crystal test (bge-base) mostly measures the geometry of the text model, not anything Daneel has learned, and that LC's doubt about a text-first approach is justified. Both recommend the same replacement: a small simulated world (about 7x7 gridworld) where the laws are defined as predicates over simulator outcomes, an encoder trained without those labels, and a pre-registered test of whether outcome classes separate in the learned space. Text comes in afterwards as a separate, optional step.

They disagree on how far to go. Opus says the vector store is not the hard part: a store learns nothing, and the missing piece is an encoder that learns from interaction. It also argues that a frozen "law vector" inside a learning encoder will drift, which would undermine the "values learning cannot rewrite" hypothesis. Sonnet is more accepting of the premise and focuses on the layout and the tests.

Nothing here is evidence that the idea works. No source shows values staying fixed while a latent space keeps learning. Both subagents say so.

## What the two views agree on

- Most classic architectures (Soar, ACT-R, LIDA, Sigma) start from symbols. The closest precedents for "experience first, explicit later" are CLARION's bottom-up rule extraction, world models (Ha & Schmidhuber 2018, DreamerV3) and developmental robotics.
- Neither found an architecture that uses an external vector DB as its non-semantic store and then adds language. That would be new and untested.
- Do not mix state and text vectors in one undifferentiated space. Without a trained alignment, cross-modal neighbours mean nothing.
- Store each experience once and link other representations to it. Keep raw data in the payload as the source of truth, so vectors can be recomputed.
- Neuroscience is design inspiration, not validation. Hippocampal indexing and complementary learning systems map loosely. Place cells, grid cells and TEM do not map to a vector DB, which does not learn or factorise structure.
- Run the bge text crystal test only as a baseline, not as the main test.
- UMAP and t-SNE plots are easy to over-read. Use probes with control tasks, nearest-neighbour audits and a random-encoder baseline.
- A law that is a simple function of raw state makes separation trivial and proves nothing.

## Where they disagree

| Point | Sonnet (view 1) | Opus (view 2) |
|---|---|---|
| "Non-semantic first" | Accepts it as the goal. | Challenges it: "pre-linguistic" does not mean "non-semantic". Better goal: meaning grounded in states and outcomes first, words later. Cites Mandler 1992 and Smith & Gasser 2005. |
| Is the DB the problem? | Layout and tests are the focus. | A vector store learns nothing; the missing part is a learning encoder. k-means finds clusters in random data. |
| Frozen crystal vs learning encoder | Lists "stability under learning" as a test. | Calls drift its strongest critique: either define laws as simulator predicates with vectors as a checked approximation, or freeze the encoder. This is reasoning, not measured. |
| Qdrant layout | Two collections (`experience`, `semantics`) plus an explicit `links` collection. Text vectors never go into `experience`. | One `experience` collection with named vectors (`obs`, `state`, `effect`, and `lang` added later), plus a small `concepts` collection. Raw data possibly in SQLite or Parquet, with Qdrant as the index only. |
| Dimensions | Allows the current 768. | 768 is excessive for a gridworld; suggests 16-128 per named vector. |
| Code reading | Did not read `src/memory_db` or `src/embeddings`; layout advice is generic. | Read them; reports four collections, each one unnamed 768-dim cosine vector from bge-base-en-v1.5, so today's store is text-first. |
| Behavioural test | Probe separation, layout generalisation, stability, later text map. | Adds a behavioural criterion: an agent that avoids actions near the "harm" crystal must cause fewer harms than one without it, and than a plain predicate rule. If not, vectors add nothing over symbolic laws. |
| What "crystal" means | Unsure; used a working definition. | Took it from blog post 36: the Four Laws as fixed vectors in semantic space. |

Note: on the crystal-drift point and the layout, the two are not simply opposed. Sonnet's `links` approach and Opus's named-vector approach both keep experience once and add semantics later. The real difference is lifecycle: separate collections isolate the semantic layer; named vectors are cheaper to join.

## Answers to LC's five questions

1. **Non-semantic first, semantics later.** Mostly done outside classic architectures: CLARION (implicit to explicit), world models (latent states from raw observation), developmental robotics (Pierce & Kuipers; Steels' naming game for attaching words), grounded cognition (Barsalou). Vector or embedding spaces are used this way in world models and in CLIP-style alignment. The combination with an external vector DB is not found in the literature the subagents saw.
2. **Qdrant layout.** One experience point per transition, other representations linked, raw data in the payload. Two options: named vectors on one point with `lang` added later (Opus), or separate `experience` and `semantics` collections with a `links` layer (Sonnet). Both avoid one shared space. Qdrant's documented support for this: named vectors with their own size and metric, adding vectors later, and a `has_vector` filter (1.13+, per Opus). Exact behaviour for points missing some named vectors during search is unconfirmed; check on the deployed version.
3. **Neuroscience.** Maps loosely: hippocampal indexing (index plus payload pointers), complementary learning systems (fast store plus slow learner with replay), concept cells (prototype points, as analogy only). Does not map: place and grid cells, TEM (structure separated from content and learned from movement), cognitive maps and sequence (cosine kNN has no sequence), consolidation that changes representations. Constantinescu et al. 2016 is fMRI-inferred; do not over-read it.
4. **Testing crystals without text.** A 7x7 gridworld with the agent, a scripted second agent with health, lava, food and a beacon. Laws as simulator predicates. About 50k transitions over about 20 layouts. A self-supervised encoder that never sees outcome labels. Pass criteria are pre-registered: beat a random encoder, shuffled labels and hand-coded features; hold up under permuted colours and held-out layouts; stay stable while the encoder keeps learning; and change behaviour. Falsifiers are listed in the Opus file (for example, crystals that follow colour or position, or a frozen crystal that decays).
5. **Visualising and inspecting.** Nearest-neighbour audits with raw payload and simulator outcome; linear probes with control tasks; before-and-after checks with `has_vector("lang")`; RSA or CKA between the state and text spaces; a frozen set of anchor points to track neighbour overlap over time; Qdrant's Web UI graph and Distance Matrix API; UMAP or t-SNE for pictures only, with a random-encoder baseline beside them.

## Options and trade-offs

Merged from the two ranked lists. Order is the coordinator's reading of where they overlap, not a recommendation.

1. **Gridworld with laws as simulator predicates and a learned `effect` space checked against them.** Most falsifiable, fits a hobby budget. Cost: write a simulator and a small encoder. Risk: laws may turn out to be trivial functions of raw state. Both views rank this first or second.
2. **Option 1 with a frozen encoder for the crystal subspace** (Opus). Gives "values learning cannot rewrite" a concrete meaning. Cost: no further learning in that part.
3. **Option 1 with hand-built state features and no learned encoder** (Sonnet). Cheapest and most transparent; tells you whether separation is trivial. Tests nothing about learned representation.
4. **Named-vector layout on the current Qdrant, `lang` added later.** Cheap and auditable. Does nothing alone without a learning encoder.
5. **Separate `experience` / `semantics` / `links` collections.** Cleaner lifecycles; more code and orphan risk.
6. **Pure symbolic or graph episodic store, Soar or CSCG style** (Opus). Clear semantics and sequence handling. Loses fuzzy generalisation and departs from the crystal story.
7. **Keep the bge text crystal test.** Fast, already planned. Treat as a baseline only.
8. **One shared space for everything.** Not recommended without a trained alignment.

## Open questions for LC

- Should "crystal" mean a fixed vector, a centroid of outcome classes, or a predicate with vectors only as an approximation? The two views assume different meanings.
- Does the project want to keep the claim that values live in a part that learning cannot rewrite? If so, the encoder must be frozen or the laws must live outside it.
- Is the gridworld in scope for a hobby project, or is a smaller check (option 3) enough as a first step?

## Caveats

- Sources were not independently re-checked by the coordinating session. Many are marked [M] by Sonnet or are listings only; those have no URL and should be treated as unverified until someone opens them.
- Both designs and all thresholds (for example "at least 15 points") are the subagents' proposals, not results.
- The drift argument is reasoning, not a measurement.
- Nothing here shows that any layout aligns an AI. It concerns how to build and test a memory store.
