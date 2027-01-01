# ADR-062: When in doubt, look to TMI first

**Status:** Decided by LC on 2027-01-01, in the code session ("let's do TMI", and then: document it, and put it in the rules). The wording below is the code session's, for LC's review.
**Date:** 2027-01-01
**Deciders:** LC
**Related:** ADR-055, ADR-060, ADR-061; `research/TMI_Memory_Model_Research.md`; `research/TMI_TO_DANEEL_MAPPING.md`

> **Honest status.** TMI (the Theory of Multifocal Intelligence) is fringe. No peer-reviewed test of it was found (ADR-060). This ADR says where the project looks first for design ideas. It does not say that TMI is true, and a design taken from TMI is tested like any other.

## Context

Daneel's architecture was mapped from TMI by LC. The encoder of the crystal test was not: it was taken from mainstream machine learning, and it learned the room and not the event (ADR-061). Asked what the encoder rests on, LC said that the project's bet is TMI, and that an open question should first be put to TMI.

## Decision

1. **TMI first.** When a design question is open, look first at what TMI says about it: the repo's TMI notes, and the books.
2. **Write down what was found and what it would mean here,** in plain words, before designing from it.
3. **Say how it was checked:** read in a book (which one, and where), taken from the repo's notes, or recalled by a model and not verified. How the repo's TMI notes were sourced was not checked for this ADR.
4. **A TMI answer is a hypothesis for a design.** It gets limits set beforehand and fresh readers, like any other. `AGENTS.md` rule 1 is unchanged: building on TMI validates nothing about TMI.
5. **Where TMI is silent, vague, or against what a test showed, say so,** use mainstream work, and record the departure.

## First use

The repair of the crystal encoder (a later ADR; nothing is built). Two constructs are the starting point, as the repo's notes give them (sections 2.1 and 2.2 of the research file; not checked against the books here):

- **Fenômeno RAM, automatic registration:** every experience is recorded, more strongly the stronger the feeling. For an encoder: moments weigh by what was felt, and not all alike.
- **Gatilho da Memória, the memory trigger:** a stimulus opens a memory window before any thinking. For an encoder: a new event should land beside past events of its kind, wherever they happened.

Open for LC: whose feeling sets the weight, the learner's own body only, or the other agent's too. The second puts the value in by hand.

## Consequences

- `AGENTS.md` gets rule 8, which points here.
- ADR-060 stays as it is: proposed, and the place where each TMI construct is set beside mainstream work and its evidence.
- Feeling that is built in is a preset. A result that rests on it must say so.

Claude Fable 5.2, after R. Daneel Olivaw, Daneel code session
