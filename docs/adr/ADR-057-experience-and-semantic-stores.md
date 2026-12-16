# ADR-057: Experience and Semantic Stores, Linked

**Status:** Proposed (for LC's review; not accepted)
**Date:** 2026-12-16
**Deciders:** LC (decision pending)
**Related:** ADR-021, ADR-022, ADR-033, ADR-052, ADR-055, ADR-058, ADR-059, ADR-060

> **Honest status.** Everything below is a design proposal and hypothesis. Nothing here has been built or tested. Today the code is a stable loop that moves random symbols through stages named after parts of a mind, and every stored vector is a bge-base text embedding (ADR-052). Evidence is separated from hypothesis in each section.

## Context

Today Daneel has four Qdrant collections (`memories`, `episodes`, `identity`, `unconscious`), each with one unnamed 768-dimension cosine vector from `bge-base-en-v1.5` text embeddings (read from `src/memory_db` and `src/embeddings` by a research subagent, 2026-12-15). The store is text-first: its geometry belongs to the text model, not to anything Daneel learned.

LC's design goal: begin with experience that has no language, learn everything from it, and attach semantics later. A text-first crystal test (ADR-055 calls Law Crystals "unproven, likely false") would measure the text model's geometry, not grounding.

## Decision (proposed; LC's answers of 2026-12-16 folded in)

LC decided the shape: **two linked records, experience and meaning.**

1. **Experience record (non-semantic).** One point per transition (state, action, next state). The raw structured observation lives in the payload and is the source of truth; vectors can be recomputed from it. Vectors come from a small, learned, versioned encoder (ADR-058), not from text.
2. **Meaning record (semantic).** Labels, law statements and concepts, with text vectors (bge-base). Each points to experience ids through links.
3. **Links are many-to-many and weighted, not binary.** One experience can link to many meanings and one meaning to many experiences. Each link carries a weight (strength), a method, a time and a count of co-activations. Weights can be raised or lowered by use, and a link can be revised or deleted without touching the experience record.
4. **An experience is stored once.** Its other representations hang off it as links, not copies.
5. **Never one shared space** for state and text vectors, unless a trained alignment exists and has its own held-out test.
6. The existing four collections stay for the current loop. The new layout is created alongside them, not as a migration.

### Layout, sized to the Qdrant version in the repo

Checked in the repo on 2026-12-16:
- `deploy/macos/Makefile` pins **Qdrant 1.16.3** for the native macOS deployment.
- `compose.yaml` uses `qdrant/qdrant:latest` (**unpinned**).
- `Cargo.toml` asks for `qdrant-client = "1.16"`; `Cargo.lock` has **1.16.0**.

Consequences:
- The `has_vector` filter (**v1.13.0**) and named vectors are available.
- Adding a named vector to an **existing** collection is documented as **v1.18.0 or later**, so it is **not available at 1.16.3**. Do not depend on adding a `lang` vector to old points later. Either create every named vector up front (points may omit vectors, so unused ones cost nothing per point) or use separate collections.
- Whether `qdrant-client` 1.16.0 exposes the `has_vector` condition was **not checked**.
- `:latest` in compose means a Docker deployment could run a different version than the native one. Pin it before the build starts.

**Recommended layout (a design proposal):** separate collections, matching "two linked records":
- `experience`: named vectors per encoder version, created up front; raw observation, action, tick, episode id, `prev_id`, `next_id` and the encoder version in the payload.
- `meaning`: text vector (bge-base) plus label, law id and notes.
- `links`: one point per link (payload only; a dummy vector or none, **not verified** whether Qdrant 1.16 allows vector-less collections). Payload: `exp_id`, `meaning_id`, `weight`, `count`, `method`, `created_at`, `updated_at`. Many-to-many falls out because each link is its own point, and "all meanings of this experience" is a payload filter.

The alternative of named vectors on one point (adding `lang` later) stays documented but needs Qdrant 1.18+ to add the vector to existing points. Raw data in SQLite or Parquet with Qdrant only as an index remains an option.

## Evidence and hypothesis

### Evidence (sources opened or checked, 2026-12-16)

- Qdrant supports named vectors of different size and metric per point. [Qdrant vectors docs](https://search.qdrant.tech/md/documentation/manage-data/vectors/) (opened by a subagent).
- Points may lack some named vectors: "Named vectors are optional. When uploading points, some vectors may be omitted." (Qdrant points docs, as quoted by the subagent.)
- A `has_vector` filter exists since **v1.13.0**. [Qdrant 1.13 release](https://qdrant.tech/blog/qdrant-1.13.x/); [filtering docs](https://qdrant.tech/documentation/concepts/filtering/).
- Adding a named vector to an existing collection works but is marked **v1.18.0 or later** in the collections docs. [Collections docs](https://qdrant.tech/documentation/manage-data/collections/). Existing points get no value until they are upserted again. **Check the deployed Qdrant version** (ADR-056 era roadmap items mention Qdrant 1.16.3).
- The Distance Matrix API exists since **v1.12.0**. [Qdrant 1.12 release](https://qdrant.tech/blog/qdrant-1.12.x/); [distance-based exploration](https://qdrant.tech/articles/distance-based-exploration/).
- Nuxoll & Laird 2007, "Extending Cognitive Architecture with Episodic Memory", AAAI. The page states episodic memory is a critical component for cognitive architectures. [mlanthology.org](https://mlanthology.org/aaai/2007/nuxoll2007aaai-extending). The page does not name Soar.
- Ha & Schmidhuber 2018, "World Models": a compressed representation learned without labels, then a small policy on it. [arXiv:1803.10122](https://arxiv.org/abs/1803.10122).
- Pierce & Kuipers 1997 and Kuipers et al. 2006 start from uninterpreted sensors and learn structure. [Pierce & Kuipers](https://www.cs.utexas.edu/ftp/qsim/papers/Pierce+Kuipers-aij-97.pdf); [Kuipers et al.](https://web.eecs.umich.edu/~kuipers/papers/Kuipers-connsci-06.pdf).
- Complementary learning systems: a fast episodic store plus a slow learner with replay. [Kumaran, Hassabis & McClelland 2016](https://web.stanford.edu/~jlmcc/papers/KumaranHassabisMcClelland16FinalMS.pdf). Hippocampal indexing: Teyler & Rudy 2007 (record only; [page](https://experts.colorado.edu/display/pubid_53637)).

### Hypotheses (no evidence that they hold for Daneel)

- That a store with an experience layer first and a semantic layer later preserves the experience geometry when language is attached.
- That an external vector DB can serve as the non-semantic store. The research found **no** architecture that does this; it would be new and untested.
- That a later text-to-state alignment is feasible. The only support is that large separately trained models converge in how they measure similarity ([Huh et al. 2024](https://arxiv.org/abs/2405.07987); a position paper; the venue "ICML 2024" was not confirmed from the page).

### Source corrections found by checking

- The claim "a point can have no vector and only a payload" was **not supported** by the Qdrant pages read; the points page defines a point as "a vector and an optional payload". Do not rely on payload-only points.
- "Qdrant advises one collection with payload partitioning" was not found on the pages read. Unverified.
- How search and HNSW behave for points that lack some named vectors is not described in the pages read. Test on the deployed version.
- Payload size limits for storing weights in a point, and read-only API keys, are **unverified** (see ADR-058).

## Consequences

- A crystal test can run without text; language is a later, separate step with its own test.
- More code: encoders, links and a version field on every vector.
- Re-encoding the experience layer after an encoder change is a real cost.

## Open questions

- Option A, B or C?
- Which Qdrant version will be deployed (1.13 for `has_vector`, 1.18 for adding vectors)?
