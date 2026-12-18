# Source check of the PR #9 memory research (2026-12-16)

A subagent (Sonnet) opened every cited URL in `memory-research-opus.md` and `memory-research-sonnet.md` (PR #9) and checked the Qdrant claims against Qdrant's docs. "Opened" means the page or PDF text was read. "Search only" means the page could not be opened and a search snippet was used, so the entry is **not verified**. This file records the corrections; the ADRs (057-060) and the test plan rely on it.

## Corrections to the research files

1. **Hyperon (arXiv 2310.18318):** the abstract has no mention of AtomSpace, hypergraphs or grounded atoms. Sonnet's claim is not supported by the page it cites; Opus's "Atomspace metagraph, MeTTa" is not on the page either. [Page](https://arxiv.org/abs/2310.18318).
2. **Qdrant "a point can have no vector and only a payload":** not supported by the pages read. The points page defines a point as "a vector and an optional payload".
3. **Qdrant "adding named vectors later":** true, but marked **v1.18.0 or later**. Named vectors themselves date from v0.10.0.
4. **Qdrant `has_vector`:** exists since v1.13.0. **Distance Matrix API:** since v1.12.0. **Points may lack some named vectors:** yes ("Named vectors are optional").
5. **Opus "Qdrant advises one collection with payload partitioning":** not found on the pages read. Unverified.
6. **How search and HNSW behave when points lack a named vector:** not described in the pages read; test on the deployed version.
7. **Smith & Gasser 2005:** correct title is "The Development of Embodied Cognition: Six Lessons from Babies" (Artificial Life 11, 2005). Sonnet's "The development of embodiment" was wrong.
8. **Sigma:** the cited arXiv 2101.02231 is Ustun et al. with Rosenbloom second, "Controlling Synthetic Characters in Simulations: A Case for Cognitive Architectures and Sigma". "Rosenbloom et al." was loose.
9. **Kanerva 2009** is about hyperdimensional computing, not sparse distributed memory itself (Kanerva 1988). Support for "SDM in LIDA" is indirect. The LIDA paper does say: "LIDA employs variants of sparse distributed memory to computationally model declarative and transient episodic memory" ([Franklin et al. 2007 PDF](https://ccrg.cs.memphis.edu/assets/papers/LIDA%20paper%20Fall%20AI%20Symposium%20Final.pdf), opened).
10. **Venue claims not on the pages:** Minigrid "NeurIPS 2023"; Platonic Representation Hypothesis "ICML 2024" and "position paper". Unverified.
11. **Steels, Loetzsch & Spranger "grounded naming game, 2007":** could not be opened (auth redirect); author list and title unconfirmed. Treat as **unverified**.
12. **Behrens et al. 2018:** the bioRxiv preprint is titled "What is a cognitive map? Organising knowledge for flexible behaviour"; the Neuron 2018 version differs slightly in title.
13. **Nuxoll & Laird 2007 page** does not name Soar.

## Sources opened and matching (title, authors, year, claim)

Nuxoll & Laird 2007; Franklin et al. 2007 (LIDA PDF); Ha & Schmidhuber 2018; Hafner et al. (DreamerV3); Pierce & Kuipers 1997; Kuipers et al. 2006; Teyler & Rudy 2007 (record page, no abstract); Kumaran, Hassabis & McClelland 2016; Whittington et al. 2020 (TEM) and 2022; George et al. 2021; Constantinescu et al. 2016; Alain & Bengio 2016; Hewitt & Liang 2019; UMAP; Wattenberg et al. 2016; Nuxoll & Laird 2012; Qdrant collections, vectors, 1.12, 1.13 and distance-based-exploration pages.

## Could not be opened (not verified)

Anderson et al. 2004 (403); Sun, Merrill & Peterson 2001 (503); Steels et al. (auth redirect); Barsalou 1999 and 2008 and Mandler 1992 (PubMed bot check); Smith & Gasser 2005 (host unreachable); Kanerva 2009 (auth redirect); Behrens et al. bioRxiv PDF (429).

## Cited without a URL: URLs found by search, pages not opened

| Source | URL (search only) |
|---|---|
| Harnad 1990, "The Symbol Grounding Problem", Physica D 42:335-346 | https://eprints.soton.ac.uk/id/eprint/250382/ |
| Quian Quiroga et al. 2005, Nature 435:1102-1107 | https://www.nature.com/articles/nature03687 |
| Kornblith et al. 2019, ICML | https://arxiv.org/abs/1905.00414 |
| Cangelosi & Schlesinger 2015, *Developmental Robotics* | https://mitpressbookstore.mit.edu/book/9780262028011 |
| O'Keefe & Nadel 1978 | https://discovery-pp.ucl.ac.uk/id/eprint/10103569 |
| Hafting et al. 2005, Nature 436:801-806 | https://pubmed.ncbi.nlm.nih.gov/15965463/ |
| McClelland, McNaughton & O'Reilly 1995 | https://stanford.edu/~jlmcc/papers/McCMcNaughtonOReilly95.pdf |
| Kriegeskorte, Mur & Bandettini 2008 | https://pmc.ncbi.nlm.nih.gov/articles/PMC2605405 |
| Modayil & Kuipers 2008 | https://web.eecs.umich.edu/~kuipers/papers/Modayil-ras-08.pdf |
| Radford et al. 2021 (CLIP) | https://arxiv.org/abs/2103.00020 |
| Girdhar et al. 2023 (ImageBind) | https://arxiv.org/abs/2305.05665 |

**Not found:** the primary paper for Teyler & DiScenna 1986 (only a catalog record); JEPA as a single cited paper in the Opus file (see Assran et al. 2023 in the test plan, which was opened).

## Other checks

- The "two DOIs" remark about Sun et al. 2001 was not checked.
- Everything cited from memory in the PR #9 files has a findable record, but none of those pages were opened.
