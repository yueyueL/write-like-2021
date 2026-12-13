# Corpus and linguistic findings: human (2010–2019) vs. AI academic writing

Empirical comparison produced by `research/analyze.py` across:
- **Human pre-LLM corpus (2010–2019):** 25,667 top-venue abstracts across 8 disciplinary groups, 774 NSF grant abstracts (US public domain), and 3,998 sectioned full papers (14,999 body sections; 632,038 human sentences; 20,936 `english` and 5,505 `europe` papers by OpenAlex institution country code).
- **Matched AI texts:** 296 abstracts, 100 two-paragraph introductions, and 50 related-work paragraphs (446 texts total) written in blind fresh contexts from non-copying fact sheets across two model tiers (`gemini-flash`, `gemini-pro`) and three prompt styles (`facts`, `topvenue`, `polish`).
- **2025–2026 LLM-era population (no country filter):** 13,200 abstracts from the same 8 venue groups and 2,308 sectioned full papers (8,732 sections), plus **68 verified papers explicitly disclosing LLM language editing/writing** (`disclosed_llm`, 277 body sections).
- **Benchmark drafts and rewrites (analysis only):** 17 AI drafts (`eval/samples/` + `eval/heldout/samples/`) and 7 rewrite conditions in `eval/outputs/`.
- **Deep syntax sample:** 12,272 documents parsed with spaCy `en_core_web_sm`.

All short human quotes below are <=30 words (at most two per paper) with their venue and year (Rule 6). All matched-pair comparisons report AI minus Human (within-pair median difference and Cohen's $d$).

---

## 1. The largest and most consistent differences

| # | Dimension | Human 2010–2019 | Matched AI | 2025–2026 pop. | Disclosed LLM | Effect (paired $d$) |
|---|---|---|---|---|---|---|
| 1 | **Function-word / article density** (`a/an/the` per 1k words) | **74.9** (EN 73.1, EU 81.4) | **46.0** | **59.2** | **42.5** | `the` $z=-16.6$, `of` $z=-19.7$ |
| 2 | **Passive voice** (spaCy passives per 100 sentences) | **22.2** (Method 31.4, RW 25.3) | **6.7** | **13.4** | **29.9** (biomed heavy) | $d=-0.72$ abs, $-1.58$ intro, $-1.85$ RW |
| 3 | **Sentence-length dispersion** (median SD / CV, abstracts) | **7.53w / 0.32** (Intro 11.3w / 0.43) | **5.49w / 0.26** (Intro 7.03w / 0.30) | **7.40w / 0.32** | **7.73w / 0.35** | $d=-0.81$ abs, $-1.01$ intro |
| 4 | **Mean sentence length & Long-sentence share** (L >= 28w) | **23.8w** (`L+L` 10.7/100; Intro 18.8) | **21.0w** (`L+L` 2.7/100) | **23.5w** (`L+L` 9.4) | **22.0w** (`L+L` 6.0) | $d=-0.76$ abs, $-0.62$ intro |
| 5 | **Lexical diversity (MATTR-100)** | **0.71** (Intro 0.72, RW 0.71) | **0.74** (Intro **0.78**, RW **0.80**) | **0.74** | **0.75** | $d=+0.53$ abs, $+1.50$ intro, $+1.82$ RW |
| 6 | **Fronted subordinate clauses** (% of sub. clauses fronted) | **9.9%** (`ADVCL+SUBJ+V+OBJ` 229/10k) | **20.4%** (`ADVCL+SUBJ+V+OBJ` 687/10k) | **11.6%** | **13.4%** | $z=+4.71$ (3.0x skeleton) |
| 7 | **Participial clauses & trailing `-ing`** (per 100 sents) | **37.1** part / **5.9** trailing `-ing` | **45.3** part (`topvenue` 53.1) / **6.0** | **48.7** part / **16.2** trailing `-ing` | **37.7** / **8.3** | 2.7x trailing `-ing` surge in 2025–26 |
| 8 | **Noun-phrase compression & stacked adjectives** | **10.1/1k** stacked adj; **12.6%** NP >= 4w | **15.3/1k** stacked adj; **17.1%** NP >= 4w | **9.8/1k**; **13.8%** NP >= 4w | **13.0/1k**; **14.3%** | +51% stacked adj in AI |
| 9 | **Nominalizations** (`-tion/-ment/-ity/...` per 1k words) | **64.3** (Intro 56.0, RW 56.6) | **73.3** (`topvenue` 81.3; Intro 71.9) | **73.2** | **74.7** | $d=+0.24$ abs, $+0.54$ intro, $+0.60$ RW |
| 10 | **Hedges & cautious framing** (per 1k words) | Intro **2.50**, RW **2.42**, Disc **10.49** | Intro **0.00**, RW **0.00** | `may/might be` 3.5% vs 6.7% | **3.71** | $d=-0.86$ intro, $-0.89$ RW |
| 11 | **Paragraph arc (first -> last sentence median)** | Abs **20w -> 24w**; Disc **24w -> 28w** | Abs **20w -> 20w** | Abs **20w -> 22w** | **22w -> 19.5w** | Human paragraphs expand; AI flattens/shrinks |
| 12 | **Exemplification & inline clarification (`e.g.`, `i.e.`)** | **8.1%** (`e.g.`), **5.4%** (`i.e.`) of abs | **0.0%** / **0.0%** | **9.1%** / **5.4%** | — | Absent in raw blind AI drafts |
| 13 | **Tell index & gap/framing boilerplate (population drift)** | Median **14** (`to bridge/address this gap` 0.47%) | **0** (constrained fact-only prompts) | Median **33** (`to bridge/address this gap` **4.65%**) | **12** | 2.4x tell index; 9.9x gap-bridge phrase |

### Short side-by-side examples (matched facts, same paper)

1. **Analytic copula/passive vs. telegraphic active compression:**
   - Human (*ACM CCS 2018*, `security_W2963704216`): *"State-of-the-art website fingerprinting attacks have been shown to be effective even against Tor."* (13 words; passive + clear subject)
   - Matched AI: *"Website fingerprinting (WF) against encrypted Tor traffic faces a major challenge from recent lightweight defenses, because WTF-PAD and Walkie-Talkie severely degrade existing hand-crafted WF attacks."* (25 words; inanimate subject *"faces a major challenge"*, stacked modifiers *"recent lightweight"*, *"existing hand-crafted"*)
2. **Rhythm dispersion & long detail sentences vs. flat medium run:**
   - Human (*Royal Society Open Science 2018*, `phys_soc_W2809281533`): sentence lengths `[30, 16, 27, 30, 11, 17]` (`L-S-M-L-S-S`, SD 7.4). *"This particularly applies to domains involving integer factorization and discrete logarithms, such as public key cryptography."* (16w following a 30w opener)
   - Matched AI: sentence lengths `[19, 18, 18, 18, 26]` (`S-S-S-S-M`, four consecutive sentences within 1 word of each other; 0 Long sentences).
3. **Fronted subordinate clause stacking vs. subject-first flow:**
   - Human (*eLife 2015*, `life_med_W2148594363`): *"A complex interplay of viral, host, and ecological factors shapes the spatio-temporal incidence and evolution of human influenza viruses."* (19w, subject-first, followed by 38w and 62w detail sentences)
   - Matched AI (three fronted clauses in a row): *"Despite causing a major disease burden, human influenza B viruses have lacked an integrated evolutionary and epidemiological framework. Whereas influenza A viruses are well studied, insufficient genomic and epidemiological data prevented resolving..."* -> *"To resolve how these two lineages circulate and evolve, we carried out..."*
4. **Plain opening with `e.g.,` vs. generic gap-opener + `"To address this gap"`:**
   - Human (*ICML 2019*, `ml_W2944815030`): *"Pre-training and fine-tuning, e.g., BERT, have achieved great success in language understanding by transferring knowledge from rich-resource pre-training task to the low/zero-resource downstream tasks."*
   - Matched AI: *"Pre-training and fine-tuning encoder-decoder architectures remain challenging for low-resource and zero-resource language generation tasks. ... To address this gap, we introduce..."*
5. **High-repetition term stability vs. synonym cycling (`MATTR-100` 0.71 vs. 0.80):**
   - Human (*PLDI 2015*, `se_pl_W2058503096`) repeats `SDN`, `updates`, `configurations` across consecutive sentences with plain verbs (`is`, `do not provide`, `presents`); matched AI rotates `approaches`, `mechanisms`, `frameworks`, `techniques` and strips `the`/`of`/`is`.

---

## 2. Detailed analysis by linguistic dimension

### 2.1 Rhythm and sentence length

Empirical tertile cut points across all **632,038** pre-2020 human sentences:
- **Short (S):** `<= 19` words
- **Medium (M):** `20–27` words
- **Long (L):** `>= 28` words

Section-specific human medians and tertiles (showing strong genre variation):
| Section | Sentences | S cut | L cut | Median | Mean | Paragraph median (words) | SD (median) | CV (median) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Abstract | 199,479 | <=19 | >=27 | 22 | 24.1 | 163 | 7.6 | 0.32 |
| Introduction | 105,141 | <=20 | >=30 | 24 | 26.5 | 138 | 11.3 | 0.43 |
| Related work | 38,303 | <=18 | >=27 | 22 | 24.4 | 113 | 10.5 | 0.43 |
| Method | 87,976 | <=18 | >=27 | 22 | 24.8 | 135 | 12.6 | 0.50 |
| Results | 125,612 | <=17 | >=26 | 21 | 23.6 | 136 | 11.4 | 0.48 |
| Discussion | 57,215 | <=21 | >=31 | 26 | 27.6 | 163 | 10.8 | 0.39 |
| Conclusion | 18,312 | <=18 | >=27 | 22 | 24.0 | 103 | 7.7 | 0.33 |
| Grant (NSF) | — | — | — | 27.3 | — | 143 | 9.9 | 0.37 |

**Two-sentence and three-sentence rhythm runs (per 100 runs within paragraphs):**

| Run | Human Abs | Human Intro | Human Disc | Matched AI Abs | AI Intro | 2025–26 Abs | Disclosed Abs | Eval Drafts | `ours-rebuild` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **S+L** | **10.19** | **10.88** | **10.97** | 7.93 | 9.15 | 9.50 | 8.48 | 12.24 | 4.26 |
| **L+S** | **8.84** | **9.87** | **9.46** | 7.87 | 10.00 | 8.83 | 10.20 | 8.67 | 10.64 |
| **M+L** | **10.39** | **11.69** | **12.95** | 7.28 | 11.13 | 10.35 | 10.34 | 4.59 | 2.13 |
| **L+M** | **9.39** | **10.80** | **12.09** | 6.45 | 9.15 | 9.44 | 8.76 | 5.10 | 2.13 |
| **L+L** | **10.69** | **18.77** | **22.14** | 2.66 | 9.30 | 9.36 | 6.03 | 4.08 | 2.13 |
| **S+M** | 12.75 | 9.40 | 8.17 | **18.28** | **14.23** | 12.93 | 13.65 | **18.37** | **17.02** |
| **M+S** | 11.74 | 8.88 | 7.47 | **18.28** | **13.66** | 12.70 | 12.79 | 13.27 | **23.40** |
| **M+M** | 11.28 | 8.59 | 8.54 | **13.37** | **12.96** | **12.76** | 9.63 | **13.27** | **14.89** |
| **S+S+L** | **3.71** | **3.29** | **3.07** | 2.58 | 2.94 | 3.31 | 3.50 | 2.29 | 4.35 |
| **L+S+L** | **2.80** | **4.06** | **4.51** | 1.15 | 3.14 | 2.60 | 2.71 | 3.82 | 0.00 |
| **S+M+M** | 4.41 | 2.95 | 2.69 | **6.60** | **4.90** | 4.68 | 3.98 | **8.40** | 4.35 |
| **M+M+M** | 3.84 | 2.63 | 2.56 | **4.45** | **3.92** | **4.69** | 2.71 | **6.87** | 4.35 |
| **Flat 3-runs / 100 win** | **11.80** | **9.12** | **8.40** | **14.42** | **10.20** | **13.31** | **12.26** | 11.45 | 13.04 |
| **% paras with flat run** | **39.1%** | **22.8%** | **24.3%** | **42.6%** | 21.0% | **47.0%** | **61.8%** | 22.8% | 25.0% |

**Key rhythm findings (including the four named runs):**
- **`S+L` and `S+S+L` ARE supported by the corpus:** Human papers use `S+L` (10.2–11.0/100) and `S+S+L` (3.1–3.7/100) more than matched AI abstracts (`7.93` and `2.58`) and far more than `ours-rebuild` (`S+L` 4.26). Even stronger human discriminators are `L+S+L` (**2.8–4.5** vs. 1.15 AI), `M+L` (**10.4–13.0** vs. 7.28 AI), `L+M` (**9.4–12.1** vs. 6.45 AI), and `L+L` (**10.7–22.1** vs. 2.66 AI).
- **`S+M` and `S+M+M` are NOT human-favoring under empirical tertiles:** Because AI starves long (`>=28w`) sentences and crowds into the 15–25w middle band, AI actually uses `S+M` (**18.28** vs. 12.75 human), `M+S` (**18.28** vs. 11.74 human), `S+M+M` (**6.60** vs. 4.41 human; eval drafts **8.40**), and `M+M+M` (**4.45** vs. 3.84 human; 2025–26 **4.69**; eval drafts **6.87**) MORE often than human papers! Per Phase 6 Rule 3 ("Use only patterns the corpus supports"), the skill's rhythm rule must push **Long (`>=28w`) sentences paired with Short (`<=19w`) anchors** (`S+L`, `L+S`, `S+S+L`, `L+S+L`, `M+L`), NOT `S+M` or `S+M+M` loops.
- **Paragraph arc:** Human paragraphs lengthen from opener to closer (Abstract 20w -> 24w; Intro 24w -> 26w; Discussion 24w -> 28w). AI paragraphs stay flat (20w -> 20w) or shrink (`disclosed_llm` 22w -> 19.5w; `ours-rebuild` 21.5w -> 18.0w).
- **Region invariance (`english` vs. `europe`):** Virtually identical (mean 23.86 vs. 23.50w; SD 7.57 vs. 7.37w; CV 0.32 vs. 0.32).

### 2.2 Clauses, subordination, and voice

From 12,272 spaCy dependency-parsed texts:
- **Clauses per sentence & sentence types:** Both human abstracts (`2.50` clauses/sent; `22.3%` simple, `5.0%` compound, `61.6%` complex, `11.1%` compound-complex) and matched AI (`2.40` clauses/sent; `20.3%` simple, `6.4%` compound, `61.1%` complex, `12.2%` compound-complex) build complex sentences — **the sharp split is in WHICH subordinate clauses they use and WHERE they put them:**
  - **Fronted adverbial / participial clauses:** Human abstracts front only **9.9%** of subordinate clauses (`83.5%` are final). Matched AI fronts **20.4%** (**2.1x higher**; `gemini-pro` 22.9%, `topvenue` 21.8%, `facts` 21.5%).
  - **Subordinate clause types (per 100 sentences, abstracts):**
    - Human favors **relative clauses** (**29.0** vs. 19.8 AI), **complement `that`-clauses** (**24.2** vs. 20.0 AI; `that` subordinator 27.3 vs. 21.1), and **infinitival clauses** (**34.2** vs. 21.8 AI).
    - AI favors **adverbial clauses** (**14.4** vs. 9.3 human — led by `while` 4.80 vs. 2.56, `because` 3.08 vs. 0.79, `whereas` 1.62 vs. <0.3) and **participial clauses** (**45.3** vs. 37.1 human; `topvenue` **53.1**; `gemini-flash` **49.1**; 2025–2026 population **48.7**).
  - **Trailing `-ing` phrases (per 100 sentences):** Human 2010–2019 baseline is **5.9** in abstracts (**3.4** in Methods, **3.8** in Related Work, **3.9** in Results, **4.9** in Discussion). In the **2025–2026 LLM-era population**, trailing `-ing` phrases jumped to **16.2/100 sentences (2.7x!)**; `gemini-flash` hit **8.7** and `eval_drafts` **8.5**.
  - **Passive voice & tense by human section (spaCy):**
    - Abstracts: 70.2% present, 7.4% past, 4.9% pres. perf., **22.2** passives/100s.
    - Introduction: 68.2% present, 4.4% past, 7.4% pres. perf., **23.8** passives/100s.
    - Related Work: 54.8% present, 11.4% past, 10.5% pres. perf., **25.3** passives/100s.
    - Method: 61.7% present, 15.9% past, **31.4** passives/100s.
    - Results: 71.4% present, 12.8% past, **21.1** passives/100s.
    - Discussion: 53.4% present, 15.1% past, 4.0% pres. perf., **24.2** passives/100s.
    - Conclusion: 59.0% present, 17.8% past, 6.0% pres. perf., **18.5** passives/100s.
    - Matched AI abstracts drop passive voice to **6.7/100s** (3.3x below human!), and 2025–2026 abstracts dropped to **13.4/100s**.

### 2.3 Phrases and Academic Phrasebank audit

**Size-balanced Monroe et al. (2008) log-odds (3–5 word phrases):**
- **Matched AI favored over paired Human (exact same 296 papers):** `"results show that"` ($z=+2.83$), `"we evaluate this"` ($+2.79$), `"evaluation shows that"` ($+2.76$), `"our evaluation shows that"` ($+2.62$), `"we evaluate our"` ($+2.44$), `"at the same time"` ($+2.34$), `"experiments show that"` ($+2.32$), `"we address this"` ($+2.18$), `"we conduct a"` ($+1.67$).
- **Human favored over paired AI (exact same 296 papers):** `"in this paper"` ($z=-4.74$), `"in this paper we"` ($-4.40$), `"we show that"` ($-3.88$), `"in this work we"` ($-2.65$), `"we demonstrate that"` ($-2.61$), `"in order to"` ($-2.48$), `"in terms of"` ($-2.27$), `"the problem of"` ($-2.08$), `"have been proposed"` ($-1.98$), `"in addition to"` ($-1.98$), `"the number of"` ($-1.93$), `"based on the"` ($-1.92$), `"that can be"` ($-1.87$).
- **2025–2026 LLM-era drift (12,000 vs. 12,000 same-venue abstracts):**
  - *Surging non-topic framing phrases:* `"to address this"` ($z=+17.83$, 3.2x), `"to address these"` ($+16.96$, 5.3x), `"this gap we"` ($+13.40$, 16x), `"address these challenges"` ($+12.02$, 7.4x), `"these challenges we"` ($+11.98$, 9.3x), `"to address this we"` ($+11.69$, 8.8x). (Also `"code is available at https github com"`, reflecting genuine open-science norms.)
  - *Plunging pre-LLM phrases:* `"in this paper we"` ($z=-24.01$, cut in half), `"we show that"` ($-22.05$, -58%), `"we present a"` ($-20.20$, -67%), `"the problem of"` ($-18.92$, -86%), `"in order to"` ($-17.71$, -82%), `"a set of"` ($-17.27$), `"can be used"` ($-15.92$), `"a number of"` ($-15.62$), `"is able to"` ($-15.06$), `"is based on"` ($-14.01$).

**Academic Phrasebank verification across 25,667 abstracts + 14,999 full sections:**
- Every single one of our 12 Phrasebank sections has strong corpus-verified frames (>=3 corpus papers; most used in hundreds to thousands of papers!).
- **High-frequency human frames (safe when filled with facts/citations):** `"in this paper/study/work, we"` (6,788 abs / 2,972 full secs), `"however,"` (4,532 / 5,743), `"based on [X]"` (4,551 / 5,571), `"as a result / therefore / thus"` (3,923 / 7,158), `"leads to / results in"` (3,736 / 5,301), `"we observe/found that"` (2,524 / 2,750), `"suggests/indicates that"` (2,440 / 3,535), `"compared to/with"` (1,939 / 3,115), `"may/might/could be"` (1,718 / 4,200), `"e.g.,"` (2,067 / 4,413), `"i.e.,"` (1,379 / 3,283), `"Table/Figure N shows"` (1,960 full secs), `"was/were performed/conducted"` (2,048 full secs), `"as shown/described by/in"` (1,770 full secs).
- **Phrasebank frames rare in 2010–2019 human papers but surging in AI / 2025–2026:** `"to bridge/address this gap"` (0.47% -> 4.65% in 2025–26, **9.9x**), `"this highlights/underscores the importance/need"` (0.10% -> 0.67%, **6.7x**), `"however, [existing/prior] [methods]"` (0.69% -> 3.08%, **4.5x**), `"remains [ADV] unexplored/unclear/challenging"` (1.62% -> 6.05% / 5.41% AI, **3.7x**), `"thereby [VBG]"` (1.29% -> 4.10%, **3.2x**), `"paves the way / opens new avenues / sheds light"` (0.97% -> 2.42%, **2.5x**), `"to evaluate/assess/test [X], we"` (1.18% -> 10.14% matched AI, **8.6x**), `"rather than"` (3.19% -> 11.15% AI, **3.5x**), `"relies/rely heavily on"` (5.40% -> 11.49% AI / 10.92% 2025–26, **2.1x**).

### 2.4 Wording

- **Function-word collapse (the single strongest unigram signal across both matched pairs and 2025–2026 drift!):**
  - Paired AI vs. Human: `of` ($z=-19.73$, 139 vs. 350/10k), `the` ($-16.56$, 245 vs. 449/10k), `is` ($-11.09$, 32 vs. 95/10k), `are` ($-8.44$), `be` ($-8.42$), `to` ($-7.91$), `in` ($-7.84$), `have` ($-7.20$), `not` ($-6.67$), `a` ($-6.55$), `but` ($-6.04$), `can` ($-5.99$).
  - 2025–2026 vs. 2010–2019: `#1` `the` ($-53.70$), `#2` `is` ($-49.61$), `#3` `of` ($-45.78$), `#4` `be` ($-40.46$), `#5` `a` ($-39.76$).
- **Words AI overuses (matched pairs):** `across` ($z=+13.18$, **9.4x** — also `#1` rising style word in 2025–2026 at $z=+39.36$!), `evaluate` ($+7.62$, 4.7x), `both` ($+6.77$), `and` ($+6.60$, also $+29.47$ in 2025–26), `prior` ($+6.11$), `because` ($+5.55$), `requires` ($+5.40$), `against` ($+5.22$), `under` ($+5.04$), `alongside` ($+4.86$, **31x**!), `remains` ($+4.73$, also $+23.43$ in 2025–26), `directly` ($+4.54$), `whereas` ($+4.34$), `while` ($+4.32$), `yet` ($+4.27$). In 2025–2026, `diverse` ($+26.86$), `through` ($+24.85$), `challenges` ($+23.26$), `enhance` ($+22.75$), and `findings` ($+27.92$) surged alongside Kobak et al.'s vocabulary words (`underscore` 16x, `highlight` 3.2x, `reveal` 2.2x, `enable` 2.1x).
- **Reporting verbs:** Human papers strongly favor `show` (3.43/1k), `propose` (2.22), `present` (1.94), `provide` (1.94), `find` (1.73 vs. 0.75 AI), `demonstrate` (1.49), `increase` (1.32), `suggest` (0.81 vs. 0.10 AI), and `obtain` (0.44). AI clusters on `evaluate` (3.65 vs. 0.83 human), `achieve` (1.88 vs. 0.98), `introduce` (1.69 vs. 0.88), `outperform` (0.94 vs. 0.50), and `establish` (0.87 vs. 0.27).
- **Lexical diversity (MATTR-100):** Contrary to popular intuition, AI has **higher** window-level lexical diversity than humans (abstracts 0.74 vs. 0.71; intros 0.78 vs. 0.72, $d=+1.50$; related work 0.80 vs. 0.71, $d=+1.82$) because human authors repeat defined nouns and function words (`the`, `of`, `is`, `a`) rather than cycling synonyms.
- **Noun compression:** AI writes **51% more stacked pre-nominal adjectives** (15.3 vs. 10.1/1k), longer noun chunks (mean 2.36 vs. 2.19w; 17.1% vs. 12.6% NPs >= 4 words), and higher nominalization density (73.3 vs. 64.3/1k; `topvenue` 81.3/1k).

### 2.5 Usage

- **Verb+preposition & verb+object pairs:** AI heavily overuses `evaluate across` (128.5 vs. 1.6/10k, **78x**), `pair with` (31x), `evaluate on` (4.5x), `compare against` (20x), `outperform across` (45x), `rely on` (2.2x), `achieve accuracy` (3.2x), `outperform baseline` (10x), `conduct study` (3.4x). Human papers use far broader everyday constructions (`base on`, `focus on`, `use ...`, `show ...`, `find ...`).
- **"We" vs. passive:** Human abstracts balance `we/our` (21.1/1k) with substantial passive voice (22.2/100s; Methods 31.4/100s, `we` drops to 10.9/1k). Matched AI introductions overuse `we` (10.9 vs. 3.5/1k, $d=+0.79$) while collapsing passive voice (6.7/100s in abstracts; $d=-1.58$ in intros, $-1.85$ in related work).
- **Punctuation & citations:** Human body sections carry heavy parenthetical citations (Intro 12.8/1k, Disc 9.8/1k, RW 9.5/1k) plus narrative citations (`X et al. showed/found`, 611 full sections) and dense inline exemplification (`e.g.,` 4,413 full sections; `i.e.,` 3,283). Numbers per 100 words are low in abstracts (median 0.50) and conclusions (0.51), and high in Methods (5.08), Results (5.04), and Related Work (5.00, largely citation indices). Em dashes are near-zero (median 0.00/1k across all human sections).
- **Abstract endings:** Human abstracts end mostly on concrete prose/results (34.9% result, 54.8% concrete concluding/method/domain statement, only 5.0% significance boilerplate, 4.0% artifact/code link). In 2025–2026 abstracts, significance endings rose to 8.0% and artifact links to 15.7% (`eval_drafts` had 11.8% significance endings).

### 2.6 Rhetorical moves (100 human vs. 100 matched AI abstracts and intros)

- **Abstract openings:** Human abstracts open with **background** (71.3%) or straight into the **aim** (16.8%), opening on a gap only **1.0%** of the time. Matched AI opens directly on a **gap** **22.8%** of the time (22.8x!) and on an aim only 5.9% of the time.
- **Move distribution:** AI inserts explicit `gap` sentences **3.2x** as often in abstracts (6.5% vs. 2.1%) and **4.2x** as often in introductions (7.8% vs. 1.9%), compressing genuine domain `background` (intros: 54.0% AI vs. 64.4% human) and premature-packing `result` sentences into the first two intro paragraphs (35.0% AI intro-2nd-para closers vs. 8.0% human!).
- **Move wording:** Human gaps name specific technical properties or prior work (`"do not provide automated mechanisms for updating global configurations"`); AI gaps use formulaic templates (`"remain challenging"`, `"faces a major challenge"`, `"To address this gap, we introduce..."`, `"However, prior approaches..."`).

### 2.7 Sentence skeletons and POS openings

- **POS-3 sentence openings:**
  - Human abstracts open most often with `PRON+VERB+DET` (5.35%, *"We propose a..."*), `ADP+DET+NOUN` (5.25%, *"In this paper..."*), `DET+NOUN+VERB` (5.17%), `DET+ADJ+NOUN` (4.07%), and `DET+NOUN+AUX` (3.85%, *"The system is..."* — **copula/passive!**).
  - Matched AI spikes on `PRON+VERB+DET` (6.97%), `PRON+VERB+PROPN` (3.63%), `PART+VERB+DET` (2.73%, *"To evaluate the..."* — **barely present in top-10 human openings!**), and bare-noun-stack openings `ADJ+NOUN+VERB` / `ADJ+NOUN+NOUN` (4.29% combined, dropping `the`/`a`!).
  - 2025–2026 population spikes on `ADV+PUNCT+PRON` (**6.27%** vs. 3.43% pre-2020 — *"However, we..."*, *"Furthermore, we..."*) and `PART+VERB+DET` (2.78%).
- **Dependency skeletons (ROOT child sequence):**
  - **AI-favored skeletons (all active, heavily fronted or `-ing`-tailed):**
    1. `ADVCL+SUBJ+V+OBJ` (686.5 vs. 228.7/10k, **3.0x**, $z=+4.71$)
    2. `ADVCL+SUBJ+V+OBJ+PP` (196.9 vs. 44.9/10k, **4.4x**, $z=+3.12$)
    3. `PP+SUBJ+V+OBJ` (626.0 vs. 466.3/10k) and `PP+SUBJ+V+OBJ+CONJ_V` (196.9 vs. 91.2/10k, **2.2x**)
    4. `SUBJ+V+OBJ+PP+ING` (116.1 vs. 40.9/10k, **2.8x**) and `PP+SUBJ+V+OBJ+ING` (116.1 vs. 41.8/10k, **2.8x**)
  - **Human-favored skeletons (analytic, passive, and copula/complement structures):**
    1. `SUBJ_P+V+PP` (285.7 vs. 40.4/10k, **7.1x human!**)
    2. `SUBJ_P+V+XCOMP` (113.0 vs. 5.1/10k, **22x human!**)
    3. `SUBJ_P+V` (117.0 vs. 30.3/10k, **3.9x human!**)
    4. `ADV+SUBJ_P+V+PP` (37.8 vs. 0/10k), `PP+SUBJ_P+V+PP` (40.5 vs. 5.1/10k), `SUBJ_P+V+ADVCL` (34.7 vs. 5.1/10k), `CCOMP+SUBJ+V+OBJ` (63.2 vs. 25.2/10k), `SUBJ+V+PP+CCOMP` (12.0 vs. 0/10k).

---

## 3. What `eval/outputs/` changed and what they left unchanged

Comparing the 7 benchmark drafts (`eval_drafts`) against the human 2010–2019 corpus and every rewrite condition (`ours-polish`, `ours-rebuild`, `ours-rebuild-specifics`, `blader`, `aisci`, `matsui`):

- **What Write Like 2021 v1.1.0 successfully changed:**
  - **Tell index:** dropped from **26** (eval drafts median; 76 on the 7 core samples) to **0** across `ours-polish`, `ours-rebuild`, and `ours-rebuild-specifics` (vs. 23 for `blader`, 6 for `aisci`, 27 for `matsui`).
  - **Trailing `-ing` clauses:** dropped from **8.5/100s** to **0.0/100s** (`ours-polish`, `ours-rebuild`) and **0.9/100s** (`ours-rebuild-specifics`).
  - **Nominalizations:** dropped from **50.0/1k** to **33.6–37.7/1k** in `ours-rebuild` / `ours-rebuild-specifics`.
- **What EVERY rewrite left unchanged — or pushed FURTHER from human prose:**
  1. **Starved Long sentences (`L >= 28w`) & flat short/medium ping-pong:** `ours-rebuild` had median mean length **19.4w** and SD **5.37w** (vs. human 23.8–26.8w, SD 7.5–11.3w!). Its `S+L` rate collapsed to **4.26/100** (human 10.2–11.0), `M+L` to **2.13** (human 10.4–13.0), `L+L` to **2.13** (human 10.7–22.1), and `L+S+L` to **0.00** (human 2.8–4.5), while `S+S` (23.4) and `M+S` (23.4) surged! `aisci` (18.1w, SD 5.41, flat3 11.1%) and `blader` (20.3w, SD 5.74) showed the exact same chopping/compression.
  2. **Article/function-word collapse:** `ours-rebuild` kept **45.5** articles/1k words (identical to raw matched AI's **46.0**, far below human **74.9**!). `ours-polish` (51.4), `aisci` (54.6), and `matsui` (58.1) also stayed well below human baseline.
  3. **Inflated lexical diversity (MATTR-100):** `ours-polish` (**0.79**), `ours-rebuild` (**0.79**), `blader` (**0.79**), and `aisci` (**0.80**) all stayed far above human **0.71**, showing continued synonym rotation and sparse function-word repetition.
  4. **Underused passive voice:** `ours-polish` (**11.2/100s**), `ours-rebuild` (**13.6**), `ours-rebuild-specifics` (**13.6**), and `blader` (**13.5**) remained nearly 2x below human academic prose (**22.2–31.4/100s**); only `matsui` (**23.9**) matched human passive rates.
  5. **Shrinking paragraph closer:** `ours-rebuild` shrank from **21.5w** first sentence to **18.0w** last sentence (opposite of human 20–24w -> 24–28w).
  6. **Unnaturally low fronted clauses in `ours-rebuild` (6.1%) vs. overly high in raw AI (20.4%)**, and over-reliance on compound coordinated clauses (`12.3%–13.5%` in `ours-rebuild`/`ours-polish` vs. `5.0%` human).

---

## 4. What this means for the skill *(authorial judgments marked explicitly)*

- **Judgment 1 — Surface tell cleanup is solved; deep syntactic & distributional mismatch is what remains.** Removing Tier 1/2 vocabulary and empty frames (v1.1.0) already drives the tell index to 0. What still separates LLM rewrites from 2010–2019 human papers are **five structural habits**: (a) starving long (`>=28w`) sentences and oscillating in flat S/M runs, (b) stripping articles/copulas/prepositions (`the`, `a`, `of`, `is`, `are`, `be`, `can`) in favor of dense pre-modified noun stacks, (c) avoiding passive voice where academic prose expects 20–31 passives/100s, (d) over-fronting adverbial/infinitival clauses (`To evaluate..., we`, `While...,`, `Because...,`) and trailing `-ing` clauses, and (e) rotating synonyms (MATTR 0.79–0.80 vs. 0.71) instead of repeating core terms plainly.
- **Judgment 2 — Rhythm rule must require Long (`>=28w`) sentences paired with Short (`<=19w`) anchors, not S+M loops.** Using the empirical tertiles (`S <= 19`, `M = 20–27`, `L >= 28`), every multi-sentence paragraph should include at least one `L` (>=28w) sentence and at least one `S` (<=19w) sentence, favor corpus-supported contrasts (`S+L`, `L+S`, `S+S+L`, `L+S+L`, `M+L`), avoid 3-sentence flat runs (all within 5 words), and avoid ending every paragraph on a clipped short closer.
- **Judgment 3 — Clause rule should restore analytic academic syntax.** Cap fronted adverbial/infinitival openers at <=1 per paragraph (human baseline ~10% of subordinate clauses); keep passive voice natural (~20–30% of sentences, especially in Methods/Results/Related Work); unpack 4+ word pre-modified noun stacks with `of`/`in`/`that`/`which` and normal articles (`a`/`the`); favor finite relative (`that`/`which`) and complement (`that`) clauses over trailing `, VBG` tails; keep `e.g.,` and `i.e.,` where helpful; and repeat defined terms plainly rather than inflating MATTR.
- **Judgment 4 — Model-sentence mode (`model`) directly transfers human skeletons and function-word texture.** Because prompting alone struggles to overcome an LLM's low-article, active-voice, fronted-clause priors, scaffolding each sentence from a verified pre-2020 human model sentence (matched on section, function, length class, and clause pattern) is the cleanest principled way to bring syntax, rhythm, and function-word ratios closer to published human prose — while enforcing Rule 7 (`exemplars.py --check`) to prevent patchwriting.
- **Judgment 5 — Coach mode remains essential whenever authorship/detectors matter.** Because no style rewrite has yet been shown to move GPTZero verdicts on LLM-drafted text, `coach` mode gives authors a structured paragraph plan (moves, rhythm, frames) so they write their own sentences and only run `proofread` afterward.
- **Model-sentence bank readiness (Phase 5 preview):** Our strictly licensed pre-2020 pool (`CC-BY-4.0`, `CC0`, `US-PD`) yields **133,539 deduplicated sentences** across all 8 sections (`abstract` 44,895; `introduction` 19,881; `method` 14,942; `discussion` 14,906; `results` 14,162; `related_work` 9,989; `conclusion` 9,203; `grant` 5,561), all 9 fields (`life_med` 49,787; `nlp_vision` 44,608; `phys_soc` 15,396; `ml` 9,958; `grant` 5,561; `se_pl` 3,255; `systems_data` 2,814; `security` 1,229; `hci` 931), and all 12 functions (`background` 35,509; `method` 27,386; `implication` 26,968; `result` 17,717; `prior_work` 10,631; `comparison` 6,608; `aim` 5,099; `gap` 1,617; `limitation` 784; `future_work` 777; `definition` 302; `transition` 141). Phase 5 will hand-audit 200 random tags to verify >=85% accuracy and size the shipped zip under 8 MB.
