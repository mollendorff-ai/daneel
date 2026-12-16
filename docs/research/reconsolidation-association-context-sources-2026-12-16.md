# Source check: reconsolidation, associative links, context-dependent retrieval (2026-12-16)

A subagent (Opus) tried to open each source. "Abstract via EPMC" means the PubMed record and abstract were read through the Europe PMC API (PubMed itself served a bot check; ScienceDirect, Springer, Wiley, APA PsycNet and Royal Society pages returned 403). "Not opened" means only a search snippet or metadata was seen: treat as **unverified**. Used by ADR-057, ADR-058, ADR-059 and ADR-060.

Two corrections to the brief that prompted this check: Lee, Nader & Schiller 2017 is in **Trends in Cognitive Sciences** 21:531-545 (not Trends in Neurosciences); Kindt & Soeter appeared online in 2011 (doi 10.1016/j.biopsycho.2011.09.016) and in print in Biol Psychol 92:43-50 (2013).

## A. Reconsolidation and re-encoding

| id | citation | URL | opened? | what it shows |
|---|---|---|---|---|
| A1 | Nader, Schafe & LeDoux 2000, Nature 406:722-726 | https://doi.org/10.1038/35021052 | abstract via EPMC | In rats, reactivated consolidated fear memories "return to a labile state"; a protein-synthesis inhibitor after reactivation causes amnesia; the same drug without reactivation leaves memory intact |
| A2 | Schiller et al. 2010, Nature 463:49-53 | https://doi.org/10.1038/nature08637 ; PMC3640262 | abstract via EPMC | Claims extinction inside the reconsolidation window updated old fear memories, lasting at least a year |
| A3 | Kindt & Soeter 2013, Biol Psychol 92:43-50 | https://doi.org/10.1016/j.biopsycho.2011.09.016 | abstract via EPMC | Conceptual replication failure: no prevention of fear recovery on startle, skin conductance, US-expectancy |
| A4 | Chalkia, Van Oudenhove & Beckers 2020, Cortex 129:510-525 (corrigendum Cortex 139:309, 2021) | https://doi.org/10.1016/j.cortex.2020.03.031 ; PMC7115860 | abstract via EPMC | Re-analysis of Schiller's data: group differences "were dependent on the qualitative exclusions"; results called "unreliable and flawed" |
| A4b | Chalkia et al. 2020, Cortex 129:496-509 | https://doi.org/10.1016/j.cortex.2020.04.017 ; PMC7115861 | abstract via EPMC | Registered replication: "could not observe any benefit of reactivation-extinction over regular extinction" |
| A5 | Lee, Nader & Schiller 2017, Trends Cogn Sci 21:531-545 | https://doi.org/10.1016/j.tics.2017.04.006 ; PMC5605913 | PMC full text | Proponent review; accepts boundary conditions (prediction error, memory strength) and some "seemingly unsuccessful" replications |
| A6 | Elsey, Van Ast & Kindt 2018, Psychol Bull 144:797-848 | https://doi.org/10.1037/bul0000152 | abstract via EPMC | "We cannot conclusively infer the presence of reconsolidation" in humans; "viable but hotly contested" |
| A6b | Schroyens, Beckers & Luyten 2023, Psychon Bull Rev 30:450-463 | https://pmc.ncbi.nlm.nih.gov/articles/PMC7614440 | PMC full text | Boundary conditions vague; clinical trials "mixed", often without placebo controls |
| A7 | Ecker, Ticic & Hulley 2012, *Unlocking the Emotional Brain*, Routledge | https://doi.org/10.4324/9780203804377 | publisher blurb only | Claims new learning can "erase, not just suppress"; case examples only, no controlled trial found. **Advocacy; unverified as evidence** |
| A8 | Lane, Ryan, Nadel & Greenberg 2015, BBS 38:e1 | https://doi.org/10.1017/S0140525X14000041 | abstract via EPMC | Theoretical target article; hypothesis, not demonstration |
| A9 | Bouton 2004, Learn Mem 11:485-494 | https://doi.org/10.1101/lm.78804 | abstract via EPMC | Extinction "does not destroy the original learning, but instead generates new learning that is especially context-dependent" |
| A10 | Hofmann et al. 2012, Cogn Ther Res 36:427-440 | https://doi.org/10.1007/s10608-012-9476-1 ; PMC3584580 | abstract via EPMC | 106 meta-analyses; evidence base for CBT "very strong", strongest for anxiety disorders |
| A11 | Craske et al. 2014, Behav Res Ther 58:10-23 | https://doi.org/10.1016/j.brat.2014.04.006 ; PMC4114726 | abstract via EPMC | Exposure is effective but fear often returns; inhibitory-learning model |
| A12 | Bliss & Collingridge 1993, Nature 361:31-39 | https://doi.org/10.1038/361031a0 | abstract via EPMC | LTP is the primary experimental model of the synaptic basis of memory; "Hebbian characteristics" |
| A13 | Holtmaat & Svoboda 2009, Nat Rev Neurosci 10:647-658 | https://doi.org/10.1038/nrn2699 | abstract via EPMC | Morphology "remarkably stable", but some adult cortical spines appear and disappear with experience |
| A14 | Abraham & Robins 2005, Trends Neurosci 28:73-78 | https://doi.org/10.1016/j.tins.2004.12.003 | abstract via EPMC | "A regulated balance of synaptic stability and synaptic plasticity is required" |

**Established:** in rodents, retrieval can destabilise a consolidated memory under some conditions (A1); extinction and exposure usually add a new, context-dependent inhibitory memory rather than erasing the old one (A9, A11); CBT and exposure reliably change learned responses at symptom level (A10); synapses are both plastic and partly stable (A12-A14).
**Contested:** whether reconsolidation happens in humans and whether behavioural retrieval-extinction can overwrite a memory (A2 versus A3, A4, A4b, A6); clinical claims that therapy erases emotional memories via reconsolidation (A7, A8) are theory or advocacy.
**Analogy only:** "frozen snapshot plus rare, deliberate re-tuning" is an engineering analogy. The best-supported mapping is "keep the original, add a new context-gated override", not "re-tune the snapshot in place".

## B. Graded, many-to-many links

| id | citation | URL | opened? | what it shows |
|---|---|---|---|---|
| B1 | Collins & Loftus 1975, Psychol Rev 82:407-428 | https://doi.org/10.1037/0033-295X.82.6.407 | abstract via OpenAlex | Activation spreads along links between concept nodes |
| B2 | Anderson 1974, Cogn Psychol 6:451-474 | https://doi.org/10.1016/0010-0285(74)90021-8 ; https://hdl.handle.net/2027.42/22267 | search snippet only (unverified) | Fan effect: more associated facts, slower retrieval |
| B3 | Hebb 1949, *The Organization of Behavior*, Wiley (reissue Erlbaum 2002) | https://doi.org/10.4324/9781410612403 ; 1950 review https://doi.org/10.2307/1418888 | record only | Cell assemblies; co-activity strengthens connections |
| B4 | Hopfield 1982, PNAS 79:2554-2558 | https://doi.org/10.1073/pnas.79.8.2554 ; PMC346238 | abstract via EPMC | Content-addressable memory recovered "from any subpart of sufficient size" |
| B5 | Anderson et al. 2004, Psychol Rev 111:1036-1060; Anderson & Lebiere 1998 | https://doi.org/10.1037/0033-295X.111.4.1036 ; https://doi.org/10.4324/9781315805696 | abstract; equation confirmed in Schneider & Anderson 2012 (PMC3259266) | ACT-R associative strength S_ji = S - ln(fan_j) |
| B6 | McClelland, McNaughton & O'Reilly 1995, Psychol Rev 102:419-457 | https://doi.org/10.1037/0033-295X.102.3.419 | abstract via EPMC | Fast hippocampal learning, slow interleaved neocortical learning |
| B7 | Howard & Kahana 2002, J Math Psychol 46:269-299 | https://doi.org/10.1006/jmps.2001.1388 ; https://people.bu.edu/marc777/docs/HowardKahana02-JMP.pdf | PDF unreadable; confirmed via Howard & Natu 2005 (PMC1444898) | Drifting temporal context binds items |
| B8 | Tse et al. 2007, Science 316:76-82 | https://doi.org/10.1126/science.1135935 | abstract via EPMC | New associations fitting a prior schema consolidate quickly (rats) |

**Established:** association strength is graded and shared (B1, B4, B5); more associates per cue means weaker per-link retrieval (B2, B5); co-activity-based strengthening underlies graded weights (B3, A12). **Model-dependent:** the exact equations (ACT-R log-fan, TCM drift) are fitted model choices. **Analogy only:** a software graph of weighted edges with spreading or decaying activation.

## C. Context as a bias, not a gate

| id | citation | URL | opened? | what it shows |
|---|---|---|---|---|
| C1 | Godden & Baddeley 1975, Br J Psychol 66:325-331 | https://doi.org/10.1111/j.2044-8295.1975.tb01468.x | abstract via Crossref; no open copy found | Divers' lists "learnt underwater were best recalled underwater, and vice versa" |
| C2 | Murre 2021, R Soc Open Sci 8:200724 | https://doi.org/10.1098/rsos.200724 ; PMC8568063 | PMC full text | n = 16 divers: "we did not find that recall in the same context... was better" |
| C3 | Murre 2022 addendum, R Soc Open Sci 9:211924 | https://doi.org/10.1098/rsos.211924 ; PMC8728159 | PMC full text | After correction the interaction is significant (p = .017) but "not a successful replication" |
| C4 | Tulving & Thomson 1973, Psychol Rev 80:352-373 | https://doi.org/10.1037/h0020071 | metadata only (unverified text) | Encoding specificity principle (standard description) |
| C5 | Tulving 1983, *Elements of Episodic Memory*, Oxford; précis Tulving 1984, BBS 7:223-238 | https://doi.org/10.1017/S0140525X0004440X | précis abstract opened; book not | Retrieval as the joint product of trace and cue ("synergistic ecphory") |
| C6 | Smith & Vela 2001, Psychon Bull Rev 8:203-220 | https://doi.org/10.3758/BF03196157 | abstract via EPMC | Context effects "reliable"; shrink with overshadowing, outshining and mental reinstatement. The pooled d of about 0.28 is **unverified** (not in the abstract) |
| C7 | Nairne 2002, Memory 10:389-395 | https://doi.org/10.1080/09658210244000216 | abstract via EPMC | Raising cue-trace match "can improve, have no effect, or even decrease retention"; diagnosticity matters |
| C8 | Herz & Schooler 2002, Am J Psychol 115:21-32 | https://doi.org/10.2307/1423672 | abstract via EPMC | Odour-cued memories "significantly more emotional"; the memory had already been retrieved by its verbal label |
| C9 | Chu & Downes 2000, Chem Senses 25:111-116 | https://doi.org/10.1093/chemse/25.1.111 | abstract via EPMC | "At least preliminary evidence" that odours cue autobiographical memories more effectively |

**Answer:** the evidence supports "bias, not gate", and a strong cue can retrieve memories encoded in another context (outshining, C6). "Smell unlocks hidden memories" goes beyond the data; what is supported is vivid, emotional recollection. **Contested:** the size of the diver effect (one direct replication failed). **Analogy only:** a retrieval score where context match boosts the weight and a strong cue can override it; the numbers are not derived from this literature.

## Not verified

Anderson 1974 text; Tulving & Thomson 1973 text; Howard & Kahana 2002 abstract (PDF unreadable); Ecker et al. 2012 book content; Hebb 1949 original; the Smith & Vela effect size.
