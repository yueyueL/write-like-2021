# Human academic writing corpus (2010 to 2019)

Pre-LLM reference corpus built by `research/corpus/build_corpus.py`. Full texts and raw dataset files live only under `research/corpus/cache/` (gitignored). Tracked files hold only `manifest.csv`, summary counts, and short credited quotes.

## Sources and licenses

| Source | What it supplies | Dataset / text license | Shipped bank eligible? |
|---|---|---|---|
| OpenAlex (`https://api.openalex.org`) | Venues, years, institution country codes, abstracts (metadata CC0) | OpenAlex metadata CC0; publisher abstracts vary | Only rows with CC0/CC BY/US-PD license |
| arXiv metadata snapshots (`bluuebunny/arxiv_metadata_by_year`, 2010–2019) | arXiv IDs, CC0 abstracts, per-paper license URLs | Abstracts CC0; full texts per-paper license | Abstracts yes (CC0) |
| NSF Award Search API (`https://api.nsf.gov`) | 2010–2019 NSF award abstracts (mostly CAREER) | US Government Public Domain (`US-PD`) | Yes |
| WINGNUS/ACL-OCL (`acl-publication-info.74k.v2.parquet`) | Main-venue ACL, EMNLP, NAACL, TACL full texts | Dataset MIT; ACL Anthology papers from 2016 onward are CC BY 4.0 | 2016–2019 papers yes (CC BY 4.0); pre-2016 analysis only |
| NCBI PMC / Europe PMC JATS XML (`https://eutils.ncbi.nlm.nih.gov/entrez/eutils/` & `https://www.ebi.ac.uk/europepmc`) | Full-text XML for eLife, PLOS Biology, PLOS Medicine, RSOS, OA PNAS | Filtered strictly to CC BY 4.0 / CC0 / US-PD | Yes |
| ar5iv HTML (`https://ar5iv.labs.arxiv.org`) | Sectioned arXiv HTML full texts across ML, Vision, Security, SE/PL, Systems, HCI, Physics | Per-paper arXiv license recorded in manifest | Only CC BY / CC0 papers; non-CC papers analysis only |

## Selection method

- **Years:** strictly 2010 to 2019.
- **Venues:** top-tier venues across eight disciplinary groups plus NSF grant abstracts.
- **Institutions & region:** filtered via OpenAlex institution country codes (never inferred from author names). Accepted if both first and last authors, or at least half of affiliated authors, are at institutions in English-speaking countries (`US, GB, IE, CA, AU, NZ` -> `english`) or Europe (`EU-27, CH, NO` -> `europe`). Ranked by `cited_by_count` within each venue group.
- **Exclusions:** post-2019 and pre-2010 works; workshops, demos, posters, tutorials, errata, editorials, shared tasks; all 16 benchmark papers in `eval/human/SOURCES.md` (Rule 5); texts under 60 words or dominated by equations/lists.

## Counts

- **Total documents:** 26,441
- **Full papers with sections:** 3,998 (2,799 CC BY/CC0 eligible for shipped bank)
- **Bank-eligible abstracts (arXiv CC0, CC BY, or US-PD):** 11,352
- **Total cached words:** 15,580,640

### By group

| Group | Abstracts | Full papers |
|---|---|---|
| grant | 774 | 0 |
| hci | 3,000 | 78 |
| life_med | 4,640 | 1,327 |
| ml | 3,011 | 320 |
| nlp_vision | 3,728 | 1,548 |
| phys_soc | 3,119 | 318 |
| se_pl | 3,000 | 142 |
| security | 2,093 | 103 |
| systems_data | 3,076 | 162 |

### By region

| Region | Count |
|---|---|
| english | 20,936 |
| europe | 5,505 |

### By year

| Year | Count |
|---|---|
| 2010 | 2,080 |
| 2011 | 2,084 |
| 2012 | 1,946 |
| 2013 | 2,427 |
| 2014 | 2,344 |
| 2015 | 2,361 |
| 2016 | 2,718 |
| 2017 | 3,004 |
| 2018 | 3,411 |
| 2019 | 4,066 |

## Known gaps

- ECCV papers in OpenAlex sit under LNCS (`S106296714`) rather than a dedicated ECCV source, so `nlp_vision` vision coverage comes from CVPR and ICCV.
- Open-access full texts are naturally denser in NLP (ACL Anthology CC BY), life sciences (eLife, PLOS), and ML/Physics (arXiv/ar5iv) than in HCI, Security, and Systems/Data, where fewer 2010–2019 papers carry arXiv preprints or CC BY full-text licenses.
- Full-text section parsers skip equations, tables, and captions and cap each section at 850–900 words to keep prose clean and balanced across sections.
