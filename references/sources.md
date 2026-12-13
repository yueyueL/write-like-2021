# Sources

## Evidence on AI-assisted academic writing

- Kobak, D., González-Márquez, R., Horvát, E.-Á., and Lause, J. (2025). Delving into LLM-assisted writing in biomedical publications through excess vocabulary. Science Advances 11(27). https://doi.org/10.1126/sciadv.adt3813. Preprint: arXiv:2406.07016. Word list: https://github.com/berenslab/llm-excess-vocab
- Juzek, T. S., and Ward, Z. B. (2025). Why does ChatGPT "delve" so much? Exploring the sources of lexical overrepresentation in large language models. COLING 2025, 6397-6411. https://aclanthology.org/2025.coling-main.426
- Liang, W., Izzo, Z., Zhang, Y., et al. (2024). Monitoring AI-modified content at scale: A case study on the impact of ChatGPT on AI conference peer reviews. ICML 2024. arXiv:2403.07183
- Liang, W., Zhang, Y., Wu, Z., et al. (2024). Mapping the increasing use of LLMs in scientific papers. COLM 2024. arXiv:2404.01268
- Reinhart, A., Markey, B., Laudenbach, M., et al. (2025). Do LLMs write like humans? Variation in grammatical and rhetorical styles. PNAS. arXiv:2410.16107
- Jiang, F. K., and Hyland, K. (2025). Does ChatGPT write like a student? Engagement markers in argumentative essays. Written Communication. And: Rhetorical distinctions: Comparing metadiscourse in essays by ChatGPT and students. English for Specific Purposes.
- Matsui, K. (2025). Delving into PubMed records: How AI-influenced vocabulary has transformed medical writing since ChatGPT. Perspectives on Medical Education 14(1), 882-890. https://doi.org/10.5334/pme.1929
- Galpin, A., Anderson, C., and Juzek, T. S. (2025). Beyond isolated words: Semantic and pragmatic shifts in LLM-assisted scientific writing. arXiv:2506.21817
- Gray, A. (2024). ChatGPT "contamination": Estimating the prevalence of LLMs in the scholarly literature. arXiv:2403.16887
- Geng, M., and Trotta, R. (2024). Is ChatGPT transforming academics' writing style? arXiv:2404.08627
- Muñoz-Ortiz, A., Gómez-Rodríguez, C., and Vilares, D. (2024). Contrasting linguistic patterns in human and LLM-generated news text. Artificial Intelligence Review 57, 265. https://doi.org/10.1007/s10462-024-10903-2
- Terčon, L., and Dobrovoljc, K. (2025). Syntactic differences between human and LLM-generated prose. arXiv:2510.05136
- Berber Sardinha, T. (2024). AI-generated vs human-authored texts: A multidimensional comparison. Applied Corpus Linguistics 4(1), 100083. https://doi.org/10.1016/j.acorp.2024.100083
- Herbold, S., Hautli-Janisz, A., Heuer, U., Kikteva, Z., and Trautsch, A. (2023). A large-scale comparison of human-written versus ChatGPT-generated essays. Scientific Reports 13, 18617. https://doi.org/10.1038/s41598-023-45644-9
- Monroe, B. L., Colaresi, M. P., and Quinn, K. M. (2008). Fightin' words: Lexical feature selection and evaluation for identifying the content of political conflict. Political Analysis 16(4), 372-403. (Informative-Dirichlet log-odds method used in our corpus analysis.)

## Detectors

- GPTZero support center: "How does GPTZero detect AI paraphrasing and AI bypassers?" and "How do I interpret burstiness or perplexity?" https://support.gptzero.me
- Adam, G. A., et al. (2026). GPTZero: Robust detection of LLM-generated texts. arXiv:2602.13042
- GPTZero AI vocabulary page: https://gptzero.me/ai-vocabulary
- Schmalz and Tack (2025). Can GPTZero's AI vocabulary distinguish between LLM-generated and student-written essays? BEA 2025. https://aclanthology.org/2025.bea-1.71
- Liang, W., Yuksekgonul, M., Mao, Y., Wu, E., and Zou, J. (2023). GPT detectors are biased against non-native English writers. Patterns 4(7). arXiv:2304.02819
- Saha, S., and Feizi, S. (2025). Almost AI, almost human: The challenge of detecting AI-polished writing. Findings of ACL 2025, 25414-25431. https://aclanthology.org/2025.findings-acl.1303. (Twelve detectors, about 15,000 polished samples: detectors frequently flag even minimally polished text as AI-generated.)
- Napier, E. (2025, June 5). Behind the scenes: Introducing "AI Polished". GPTZero. https://gptzero.me/news/behind-the-scenes-introducing-lightly-edited-by-ai/ (The tag sits under the Mixed class; trained on texts a model was asked to polish or rewrite.)
- Hans, A., Schwarzschild, A., Cherepanova, V., et al. (2024). Spotting LLMs with Binoculars: Zero-shot detection of machine-generated text. ICML 2024. arXiv:2401.12070
- Dugan, L., et al. (2024). RAID: A shared benchmark for robust evaluation of machine-generated text detectors. ACL 2024. arXiv:2405.07940
- Lu, N., Liu, S., He, R., et al. (2024). Large language models can be guided to evade AI-generated text detection. TMLR. arXiv:2305.10847. (Shows that in-context examples of human writing change detector outcomes; the basis for voice anchors.)
- desklib/ai-text-detector-v1.01, a DeBERTa-v3-large classifier trained on RAID. https://huggingface.co/desklib/ai-text-detector-v1.01

## Writing craft

- Ng, H. T., Wu, S. M., Wu, Y., Hadiwinoto, C., and Tetreault, J. (2013). The CoNLL-2013 shared task on grammatical error correction. CoNLL 2013: Shared Task, 1-12. https://aclanthology.org/W13-3601. (Five error types in essays by non-native students at the National University of Singapore: articles and determiners, prepositions, noun number, verb form, subject-verb agreement.)
- Morley, J. Academic Phrasebank. The University of Manchester (2015 enhanced PDF edition). https://www.phrasebank.manchester.ac.uk/
- Swales, J. (1990). Genre Analysis: English in Academic and Research Settings. Cambridge University Press.
- Hopkins, A., and Dudley-Evans, T. (1988). A genre-based investigation of the discussion sections in articles and dissertations. English for Specific Purposes 7(2), 113-122.
- Davis, M., and Morley, J. (2015). Phrasal intertextuality: The responses of academics from different disciplines to students' re-use of phrases. Journal of Second Language Writing 28, 20-35.
- Gopen, G. D., and Swan, J. A. (1990). The science of scientific writing. American Scientist 78(6), 550-558.
- Sword, H. (2012). Stylish Academic Writing. Harvard University Press. (On "zombie nouns", that is, nominalizations.)
- Pinker, S. (2014). The Sense of Style. Viking.
- Hyland, K. (2005). Metadiscourse: Exploring Interaction in Writing. Continuum.
- Widom, J. Tips for writing technical papers. https://cs.stanford.edu/people/widom/paper-writing.html
- Mensh, B., and Kording, K. (2017). Ten simple rules for structuring papers. PLOS Computational Biology 13(9): e1005619.

## Policies

- NIH (2025). Supporting fairness and originality in NIH research applications. Notice NOT-OD-25-132. https://grants.nih.gov/grants/guide/notice-files/NOT-OD-25-132.html

## Related projects

- blader/humanizer (MIT). General-purpose humanizer built on Wikipedia's "Signs of AI writing"; this skill follows its pattern format. https://github.com/blader/humanizer
- matsuikentaro1/humanizer_academic (MIT). Humanizer for medical papers; its rebuild-mode test notes are the main published evidence on what moves a commercial detector. https://github.com/matsuikentaro1/humanizer_academic
- AIScientists-Dev/academic-humanizer (MIT). Claim-evidence discipline and a mode for NSF and NIH proposals. https://github.com/AIScientists-Dev/academic-humanizer
- hardikpandya/stop-slop (MIT). Structural anti-filler patterns, subject-verb agency checks, and rhythm variation notes. https://github.com/hardikpandya/stop-slop
- jpeggdev/humanize-writing (MIT). Pattern-stacking prioritization and hyphenated modifier checks. https://github.com/jpeggdev/humanize-writing
- Wikipedia: Signs of AI writing. https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
