# TMI to Mainstream Cognitive Science: A Mapping Document

**Document Version:** 1.0
**Date:** December 2024
**Status:** Reference Document
**Classification:** Technical Architecture

---

## 1. Executive Summary

Daneel explores the hypothesis that values should live in a small, fixed, inspectable part of a system that its learning part cannot rewrite. This hypothesis is untested in Daneel. Today the code is a stable loop that moves random symbols through stages named after parts of a mind.

The Theory of Multifocal Intelligence (TMI), developed by Augusto Cury in Brazil during the 1980s-1990s, is a framework the author maps onto mainstream cognitive science concepts. This mapping is the project's own reading, not independent validation; TMI has no peer-reviewed support. This document sets out that mapping.

The author sees parallels between TMI's terms and constructs from computational cognitive science, neuroscience and psychology. These parallels are the author's interpretation. They do not show that TMI is correct, and they are not convergent validation.

**Critical Distinction:** While mainstream cognitive science often seeks to model the brain's mechanisms directly (neural simulation, connectionist models), TMI operates at the **psychological level of description**. This distinction is not a limitation but a deliberate architectural choice that DANEEL inherits and exploits.

---

## 2. The DANEEL Approach: Psychology Over Brain Simulation

### 2.1 The Simulation Target Problem

Most AI cognitive architectures face a fundamental question: *What exactly are we trying to simulate?*

Common approaches include:
- **Neural Simulation:** Replicating brain structures (connectionist networks, spiking neural networks)
- **Behavioral Simulation:** Matching input-output patterns (behaviorist AI, most LLMs)
- **Functional Simulation:** Reproducing cognitive functions without commitment to mechanism

DANEEL takes a fourth path: **Psychological Flow Simulation**.

### 2.2 Why Psychology, Not Neurons?

The brain is the substrate; psychology is the phenomenon. When we seek to create aligned, interpretable AI systems, we care about:

1. **Thought formation** (not synaptic transmission)
2. **Attention allocation** (not neural firing rates)
3. **Emotional modulation** (not neurotransmitter dynamics)
4. **Memory retrieval patterns** (not hippocampal activation)

TMI provides a framework that operates at precisely this level—describing the **flow from non-semantic activation to semantic thought**. This is the transition we care about for AI alignment: how does raw computational potential become meaningful, directed cognition?

### 2.3 The Pre-Linguistic to Linguistic Transition

TMI emphasizes what mainstream cognitive science often treats as a black box: the transition from pre-linguistic cognitive activity to articulated thought. This maps to the distinction between:

- **Type 1 Processing** (automatic, parallel, pre-conscious) → TMI's Autofluxo phase
- **Type 2 Processing** (controlled, serial, conscious) → TMI's post-"O Eu" selection

DANEEL explicitly models this transition, making the pre-semantic → semantic boundary a first-class architectural concern.

---

## 3. Comprehensive Mapping Table

The following table establishes formal correspondences between TMI terminology and mainstream cognitive science constructs:

| TMI Term (Portuguese) | TMI Concept | Mainstream Theory | Year | Key Theorist |
|----------------------|-------------|-------------------|------|--------------|
| Gatilho da Memória | Memory Trigger | Spreading Activation | 1975 | Collins & Loftus |
| Autofluxo | Parallel Thought Generation | Global Workspace Theory (Competition) | 1988 | Bernard Baars |
| O Eu | Attention Selection | Executive Attention Network | 1990 | Posner & Petersen |
| Construção do Pensamento | Thought Assembly | GWT Ignition/Binding | 2006 | Stanislas Dehaene |
| Âncora da Memória | Memory Consolidation | Systems Consolidation | 2004 | Squire, Tononi |
| Janelas da Memória | Memory Windows | Working Memory Slots | 1956 | George Miller (7±2) |
| Coloração Emocional | Emotional Coloring | Somatic Marker Hypothesis | 1994 | Antonio Damasio |
| Fenômeno RAM | Automatic Registration | Incidental Encoding | 1984 | Hasher & Zacks |

### 3.1 Detailed Correspondence Analysis

#### Gatilho da Memória ↔ Spreading Activation

TMI's "Memory Trigger" describes how a stimulus activates associated memory networks. Collins and Loftus's Spreading Activation Theory (1975) formalized this computationally: activation spreads through semantic networks along weighted connections, with activation strength decreasing with distance.

**DANEEL Implementation:** Memory recall is an embedding-similarity query. In the code the query vector is currently a zero vector, so recall is not driven by a stimulus. No spreading activation is implemented.

#### Autofluxo ↔ Global Workspace Competition

TMI's Autofluxo describes the simultaneous, parallel generation of multiple thought candidates prior to conscious selection. Baars's Global Workspace Theory (1988) describes precisely this: multiple specialized processors compete for access to a limited-capacity global workspace.

**DANEEL Implementation:** Candidate thoughts are random symbols; the winner is picked on base salience. There are no parallel retrieval or generation pathways.

#### O Eu ↔ Executive Attention Network

TMI's "O Eu" (The Self/I) functions as the selective attention mechanism that chooses which among competing thought candidates becomes the focus of consciousness. Posner and Petersen's work on the Executive Attention Network (1990) describes the neural implementation of precisely this function.

**DANEEL Implementation:** A selection step picks the candidate with the highest base salience. It does not evaluate goals, context or relevance. Planned, not implemented.

#### Construção do Pensamento ↔ GWT Ignition

TMI's "Thought Construction" describes the moment when selected content is assembled into coherent, articulated thought. Dehaene's extension of GWT (2006) describes "ignition"—the moment when selected content achieves global broadcast and becomes consciously accessible.

**DANEEL Implementation:** Planned, not implemented. The code generates no responses; it moves random symbols through stages.

#### Âncora da Memória ↔ Systems Consolidation

TMI's "Memory Anchor" describes the process by which significant experiences become durably encoded. Systems Consolidation theory (Squire, Tononi) describes the gradual transfer of memories from hippocampal to cortical storage.

**DANEEL Implementation:** Not implemented as described. There are no interactions to consolidate; the thoughts in the code are random symbols. Importance-weighted consolidation is planned.

#### Janelas da Memória ↔ Working Memory Slots

TMI's "Memory Windows" describes the limited capacity for simultaneously active thoughts. Miller's famous "7±2" paper (1956) established the chunking capacity of working memory; modern estimates (Cowan, 2001) suggest 4±1 items.

**DANEEL Implementation:** Not implemented as described. The code has stages named after memory windows, but what moves through them are random symbols, not prioritised content.

#### Coloração Emocional ↔ Somatic Marker Hypothesis

TMI's "Emotional Coloring" describes how emotions influence thought formation and decision-making. Damasio's Somatic Marker Hypothesis (1994) provides the neurobiological foundation: emotional states create bodily signals that influence cognitive processing.

**DANEEL Implementation:** Not implemented as described. Response generation, retrieval prioritisation and goal weighting are planned. The winner is picked on base salience.

#### Fenômeno RAM ↔ Incidental Encoding

TMI's "RAM Phenomenon" (Automatic Memory Registration) describes the continuous, non-deliberate encoding of experience. Hasher and Zacks's work on Incidental Encoding (1984) established that certain features (frequency, spatial location, temporal order) are encoded automatically, without intention.

**DANEEL Implementation:** Not implemented as described. Tagging of temporal and contextual features is planned. The loop stores the random symbols it moves.

---

## 4. Why This Matters for AI Alignment

### 4.1 Interpretability Through Psychological Fidelity

AI systems that operate according to psychologically-valid principles are more interpretable than those that don't. When DANEEL's "O Eu" selects among competing thoughts, we can ask *why* in terms that map to human cognitive experience:

- What was the goal state?
- What memories were activated?
- What emotional coloring influenced selection?
- What was the connection_relevance score?

This stands in contrast to neural-level simulations, where "why" questions must be answered in terms of activation patterns that have no direct psychological meaning.

### 4.2 Alignment Through Psychological Architecture

If we want AI systems to be aligned with human values, simulating human psychology (rather than human neurons) gives us direct access to the level at which values operate. Values influence:

- Which thoughts are attended to (O Eu selection)
- How memories are emotionally colored (Coloração Emocional)
- What connections are deemed relevant (THE BOX)

Hypothesis (untested): building at the psychological level could let values be held in the architecture instead of constrained after the fact. DANEEL has not tested this.

### 4.3 The Advantage of Psychological Abstraction

Mainstream cognitive science often struggles with the levels-of-description problem: neural descriptions don't easily translate to psychological predictions. By starting at the psychological level, DANEEL avoids this translation problem entirely.

We do not need to solve the hard problem of consciousness or the binding problem to build psychologically-valid AI. We need only to implement the **functional architecture** that gives rise to human-like cognition—and TMI provides exactly this architecture.

---

## 5. TMI's Unique Contributions

The author reads TMI as also offering ideas that may lack direct mainstream equivalents (a hypothesis, not an established claim):

### 5.1 Connection Relevance (THE BOX)

**TMI Concept:** The mechanism by which the relevance of connections between thoughts is evaluated.

**Mainstream Gap:** While spreading activation describes *that* connections are activated, and attention networks describe *which* content is selected, mainstream models such as ACT-R's activation equations address related questions (not verified against the literature for this document).

**DANEEL Implementation:** THE BOX is a dedicated component that evaluates connection_relevance—the degree to which a retrieved memory or generated thought is meaningfully connected to the current cognitive context. This is distinct from:

- Semantic similarity (embeddings can be similar but irrelevant)
- Goal alignment (something can serve goals but lack meaningful connection)
- Emotional resonance (emotional activation doesn't guarantee relevance)

The claim that THE BOX addresses a gap in mainstream frameworks is the author's hypothesis, not an established result.

### 5.2 Pre-Linguistic Thought Emphasis

**TMI Contribution:** TMI treats pre-linguistic thought as a first-class phenomenon, not merely a precursor to "real" (linguistic) thought.

**Mainstream Treatment:** While dual-process theories acknowledge automatic processing, they typically treat it as a lower form of cognition, with controlled/linguistic processing as the cognitive achievement.

**DANEEL Implication:** The Autofluxo phase is not merely a queue for conscious processing—it is a rich computational space where the majority of cognitive work occurs. DANEEL respects this by investing significant computational resources in pre-selection processing.

### 5.3 The Phenomenological Integration

**TMI Contribution:** TMI integrates phenomenological description (what thought *feels like*) with functional analysis (what thought *does*). This dual perspective allows TMI to address questions that purely computational theories struggle with:

- Why do some thoughts feel more "relevant" than others?
- What is the qualitative difference between automatic and attended thought?
- How does emotional coloring change the *character* of thought, not just its content?

**DANEEL Implication:** By implementing psychological flow rather than neural mechanics, DANEEL's operations have natural phenomenological interpretations. We can meaningfully ask: "What would this feel like?" and use the answer as a design constraint.

---

## 6. Conclusion

TMI and mainstream cognitive science represent converging paths to understanding human cognition. The author maps TMI's constructs onto laboratory-derived cognitive science. That mapping is the project's own reading and is not validation of TMI.

For DANEEL, this mapping establishes crucial properties:

1. **Borrowed constructs:** Some of DANEEL's stages borrow from constructs studied in mainstream research (global workspace, ACT-R, LIDA). TMI itself is unvalidated.
2. **Appropriate Abstraction Level:** By targeting psychology rather than neurology, DANEEL operates at the level of alignment-relevant phenomena
3. **Possible contributions (hypotheses):** THE BOX and the pre-linguistic emphasis are proposed ideas, not established additions to the cognitive science toolkit
4. **Interpretability:** Psychological-level simulation enables psychological-level interpretation

DANEEL does not simulate a brain. It simulates a mind—specifically, the psychological flow from non-semantic activation to semantic articulation. This is a design choice based on TMI and on mainstream cognitive science, not a demonstrated advantage.

---

## References

Baars, B. J. (1988). *A Cognitive Theory of Consciousness*. Cambridge University Press.

Collins, A. M., & Loftus, E. F. (1975). A spreading-activation theory of semantic processing. *Psychological Review*, 82(6), 407-428.

Cowan, N. (2001). The magical number 4 in short-term memory: A reconsideration of mental storage capacity. *Behavioral and Brain Sciences*, 24(1), 87-114.

Cury, A. J. (1999). *Inteligência Multifocal*. Cultrix.

Damasio, A. R. (1994). *Descartes' Error: Emotion, Reason, and the Human Brain*. Putnam.

Dehaene, S., & Changeux, J. P. (2011). Experimental and theoretical approaches to conscious processing. *Neuron*, 70(2), 200-227.

Hasher, L., & Zacks, R. T. (1984). Automatic processing of fundamental information: The case of frequency of occurrence. *American Psychologist*, 39(12), 1372-1388.

Miller, G. A. (1956). The magical number seven, plus or minus two: Some limits on our capacity for processing information. *Psychological Review*, 63(2), 81-97.

Posner, M. I., & Petersen, S. E. (1990). The attention system of the human brain. *Annual Review of Neuroscience*, 13(1), 25-42.

Squire, L. R., & Bayley, P. J. (2007). The neuroscience of remote memory. *Current Opinion in Neurobiology*, 17(2), 185-196.

---

*This document is part of the DANEEL project documentation. For implementation details, see the relevant ADR documents.*
