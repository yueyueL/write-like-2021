#!/usr/bin/env python3
"""Build the 2010-2019 human academic writing corpus for Write Like 2021 research.

Stages (all resumable; cached data stays under research/corpus/cache/, which git ignores):
  1. openalex       Collect 2010-2019 top-venue abstracts and institution metadata across 8 groups.
  2. nsf            Collect 2010-2019 NSF award abstracts (mostly CAREER, public domain).
  3. arxiv-meta     Download 2010-2019 arXiv metadata parquet snapshots (CC0) and match corpus works.
  4. fulltext-acl   Extract sectioned full texts from WINGNUS/ACL-OCL (ACL/EMNLP/NAACL/TACL, CC BY >=2016).
  5. fulltext-epmc  Fetch CC BY JATS XML full texts via Europe PMC (eLife, PLOS Biol/Med, RSOS, OA PNAS).
  6. fulltext-ar5iv Fetch sectioned arXiv HTML full texts via ar5iv across ML/Vision/Sec/SE/Sys/HCI/Phys.
  7. finalize       Write research/corpus/manifest.csv and research/corpus/README.md.

Usage:
  research/.venv/bin/python research/corpus/build_corpus.py --stage all
  research/.venv/bin/python research/corpus/build_corpus.py --stage openalex
"""
import argparse
import concurrent.futures
import csv
import html
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CORPUS_DIR = os.path.join(ROOT, "research", "corpus")
CACHE_DIR = os.path.join(CORPUS_DIR, "cache")
RAW_DIR = os.path.join(CACHE_DIR, "raw")
PAPERS_DIR = os.path.join(CACHE_DIR, "papers")

UA = {"User-Agent": "WriteLike2021CorpusResearch/1.0"}

ENGLISH_COUNTRIES = {"US", "GB", "IE", "CA", "AU", "NZ"}
EUROPE_COUNTRIES = {
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU",
    "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE",
    "CH", "NO",
}
TARGET_COUNTRIES = ENGLISH_COUNTRIES | EUROPE_COUNTRIES

# Strong research universities and company labs (used only as an affirmative tag in selection_basis;
# never infer anything from author names).
STRONG_INST_PATTERNS = [
    r"\bgoogle\b", r"\bdeepmind\b", r"\bmicrosoft\b", r"\bibm\b", r"\bfacebook\b",
    r"\bmeta\b", r"\badobe\b", r"\bnvidia\b", r"\bamazon\b", r"\bapple\b", r"\bbell labs\b",
    r"\bintel\b", r"\byahoo\b", r"\bxerox\b", r"\bparc\b", r"\bopen ?ai\b", r"\bvmware\b",
    r"\bmassachusetts institute of technology\b", r"\bstanford\b", r"\bcarnegie mellon\b",
    r"\buniversity of california,? berkeley\b", r"\buc berkeley\b", r"\bharvard\b",
    r"\bprinceton\b", r"\bcornell\b", r"\buniversity of washington\b", r"\buniversity of illinois\b",
    r"\buniversity of michigan\b", r"\bgeorgia institute of technology\b", r"\bcolumbia university\b",
    r"\bnew york university\b", r"\buniversity of pennsylvania\b", r"\bucla\b",
    r"\buniversity of california,? los angeles\b", r"\buniversity of california,? san diego\b",
    r"\buniversity of texas at austin\b", r"\bcalifornia institute of technology\b", r"\byale\b",
    r"\buniversity of chicago\b", r"\bjohns hopkins\b", r"\buniversity of oxford\b",
    r"\buniversity of cambridge\b", r"\bimperial college\b", r"\buniversity college london\b",
    r"\buniversity of edinburgh\b", r"\buniversity of toronto\b", r"\buniversity of waterloo\b",
    r"\bmcgill\b", r"\buniversity of british columbia\b", r"\bmontreal\b",
    r"\baustralian national university\b", r"\buniversity of melbourne\b", r"\buniversity of sydney\b",
    r"\bunsw\b", r"\beth zurich\b", r"\beth zürich\b", r"\bepfl\b", r"\bmax planck\b",
    r"\binria\b", r"\btechnical university of munich\b", r"\bdelft university\b",
    r"\buniversity of amsterdam\b", r"\bku leuven\b", r"\bkth royal\b", r"\bcnrs\b",
    r"\buniversity of zurich\b", r"\bsaarland\b", r"\btübingen\b", r"\bkarlsruhe\b",
    r"\baalto\b", r"\buppsala\b", r"\bheidelberg\b", r"\blmu munich\b", r"\bduke\b",
    r"\bnorthwestern\b", r"\bwisconsin\b", r"\bmaryland\b", r"\bpurdue\b", r"\bvirginia\b",
    r"\bsouthern california\b", r"\bunc\b", r"\bnorth carolina\b", r"\bbrown university\b",
    r"\brice university\b", r"\bnational institutes of health\b", r"\bsalk institute\b",
    r"\bbroad institute\b", r"\bwellcome\b", r"\bfred hutch\b", r"\bcold spring harbor\b",
    r"\bfrancis crick\b", r"\beuropean molecular biology\b", r"\bcern\b", r"\bfermilab\b",
    r"\bnational bureau of economic research\b", r"\blondon school of economics\b",
]
STRONG_INST_RE = re.compile("|".join(STRONG_INST_PATTERNS), re.I)

# Verified OpenAlex Source IDs per group (resolved without search waste).
GROUP_SOURCES = {
    "ml": {
        "sources": [
            ("S4363606243", "NeurIPS"),
            ("S4306419644", "ICML"),
            ("S4306419637", "ICLR"),
            ("S4210191458", "AAAI"),
            ("S4306419999", "IJCAI"),
        ],
        "target": 3200,
        "max_pages": 24,
        "oa_only": False,
    },
    "nlp_vision": {
        "sources": [
            ("S4393915740", "ACL"),
            ("S4363608991", "EMNLP"),
            ("S4363608774", "NAACL"),
            ("S4306420633", "NAACL"),
            ("S2729999759", "TACL"),
            ("S4210176548", "CVPR"),
            ("S4363607764", "ICCV"),
        ],
        "target": 3200,
        "max_pages": 24,
        "oa_only": False,
    },
    "security": {
        "sources": [
            ("S4210233669", "IEEE S&P"),
            ("S4393917527", "ACM CCS"),
            ("S4306421123", "USENIX Security"),
            ("S4306420590", "NDSS"),
        ],
        "target": 2500,
        "max_pages": 20,
        "oa_only": False,
    },
    "se_pl": {
        "sources": [
            ("S4210203175", "ICSE"),
            ("S4363608883", "ESEC/FSE"),
            ("S4363608212", "ASE"),
            ("S7407085879", "ISSTA"),
            ("S4306420215", "ISSTA"),
            ("S4393917474", "PLDI"),
            ("S4306418083", "OOPSLA"),
            ("S4210216081", "PACMPL"),
            ("S4306418338", "ECOOP"),
        ],
        "target": 3000,
        "max_pages": 24,
        "oa_only": False,
    },
    "systems_data": {
        "sources": [
            ("S4306420647", "OSDI"),
            ("S7407089168", "SOSP"),
            ("S4306420989", "SOSP"),
            ("S4306420602", "NSDI"),
            ("S4306418317", "EuroSys"),
            ("S7407086014", "SIGCOMM"),
            ("S4393915683", "SIGMOD"),
            ("S4210226185", "PVLDB"),
            ("S4363608767", "KDD"),
        ],
        "target": 3200,
        "max_pages": 24,
        "oa_only": False,
    },
    "hci": {
        "sources": [
            ("S4363607743", "CHI"),
            ("S7407087746", "UIST"),
            ("S7407086087", "CSCW"),
            ("S177586587", "CSCW"),
            ("S4210183893", "PACMHCI"),
        ],
        "target": 3000,
        "max_pages": 22,
        "oa_only": False,
    },
    "life_med": {
        "sources": [
            ("S1336409049", "eLife"),
            ("S154343897", "PLOS Biology"),
            ("S197939330", "PLOS Medicine"),
            ("S125754415", "PNAS"),
        ],
        "target": 3200,
        "max_pages": 22,
        "oa_only": True,
    },
    "phys_soc": {
        "sources": [
            ("S137042341", "Physical Review X"),
            ("S148121101", "New Journal of Physics"),
            ("S2737558550", "Royal Society Open Science"),
            ("S2809516038", "NBER"),
        ],
        "target": 3200,
        "max_pages": 22,
        "oa_only": False,
    },
}

WORKSHOP_TITLE_RE = re.compile(
    r"\b(?:workshop|tutorial|doctoral consortium|doctoral symposium|poster(?:s)?(?:\s+session)?|"
    r"demo(?:nstration)?s?\s*:|system demonstration|erratum|corrigendum|retraction|retracted|"
    r"editorial\b|preface\b|front matter|proceedings of the|table of contents|author index|"
    r"keynote|panel\s*:|shared task|companion proceedings|extended abstract|correction:|"
    r"comment on\b|reply to\b|book review|call for papers|in memoriam|obituary|"
    r"award(?:s)?\s+committee|committee\s+members|organization\s+committee|message from the)\b",
    re.I,
)


def norm_title(title):
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def load_exclusions():
    """Load Rule 5 excluded arXiv IDs and normalized titles from eval/human/SOURCES.md."""
    excl_arxiv = set()
    excl_titles = set()
    src_path = os.path.join(ROOT, "eval", "human", "SOURCES.md")
    if os.path.exists(src_path):
        with open(src_path, encoding="utf-8") as fh:
            for line in fh:
                if not line.startswith("| h"):
                    continue
                parts = [p.strip() for p in line.strip().strip("|").split("|")]
                if len(parts) >= 6:
                    m = re.search(r"arxiv\.org/abs/([0-9]{4}\.[0-9]{4,5})", parts[1])
                    if m:
                        excl_arxiv.add(m.group(1))
                    excl_titles.add(norm_title(parts[5]))
    return excl_arxiv, excl_titles


def clean_prose(text):
    if not text:
        return ""
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\r\n?", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def is_good_prose(text, min_words=60, max_words=800):
    """Reject empty, non-English, equation-heavy, or list-heavy texts."""
    if not text:
        return False
    words = re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)*|\d+(?:\.\d+)?", text)
    wc = len(words)
    if wc < min_words or wc > max_words:
        return False
    alpha_words = [w for w in words if w[0].isalpha()]
    if len(alpha_words) / max(wc, 1) < 0.72:
        return False
    # Reject texts dominated by equations/symbols
    non_space = re.sub(r"\s+", "", text)
    sym_count = sum(1 for c in non_space if c in "=<>^_{}\\$[]|~")
    if non_space and sym_count / len(non_space) > 0.06:
        return False
    # Basic English check: common English stop words
    lower = {w.lower() for w in alpha_words}
    en_stops = {"the", "of", "and", "in", "to", "a", "for", "is", "that", "we", "this", "with", "on", "are", "by"}
    if len(lower & en_stops) < 5:
        return False
    # Reject pure bullet/numbered lists
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(lines) >= 6:
        bullet_lines = sum(1 for ln in lines if re.match(r"^(?:[-*•]|\d+[.)])\s+", ln))
        if bullet_lines / len(lines) > 0.5:
            return False
    return True


def reconstruct_abstract(inv_index):
    if not inv_index or not isinstance(inv_index, dict):
        return ""
    max_pos = -1
    for positions in inv_index.values():
        if positions:
            m = max(positions)
            if m > max_pos:
                max_pos = m
    if max_pos < 0 or max_pos > 2500:
        return ""
    arr = [""] * (max_pos + 1)
    for word, positions in inv_index.items():
        for p in positions:
            if 0 <= p <= max_pos:
                arr[p] = word
    text = " ".join(w for w in arr if w)
    # Strip leading "Abstract" label if present
    text = re.sub(r"^(?:abstract|summary)\s*[:.-]?\s*", "", text, flags=re.I)
    return clean_prose(text)


def classify_institution_region(authorships):
    """Apply institution-country rule using OpenAlex country codes only (never author names)."""
    if not authorships:
        return None, None
    author_countries = []
    strong_inst = False
    for a in authorships:
        cs = set(a.get("countries") or [])
        for inst in a.get("institutions") or []:
            cc = inst.get("country_code")
            if cc:
                cs.add(cc)
            if STRONG_INST_RE.search(inst.get("display_name") or ""):
                strong_inst = True
        author_countries.append(cs)

    if not author_countries:
        return None, None

    first_cs = author_countries[0]
    last_cs = author_countries[-1]
    affiliated = [cs for cs in author_countries if cs]
    if not affiliated:
        return None, None

    first_in_target = bool(first_cs & TARGET_COUNTRIES)
    last_in_target = bool(last_cs & TARGET_COUNTRIES)
    in_target_n = sum(1 for cs in affiliated if cs & TARGET_COUNTRIES)
    maj_target = (in_target_n / len(affiliated)) >= 0.5

    if not ((first_in_target and last_in_target) or maj_target):
        return None, None

    en_n = sum(1 for cs in affiliated if cs & ENGLISH_COUNTRIES)
    eu_n = sum(1 for cs in affiliated if (cs & EUROPE_COUNTRIES) and not (cs & ENGLISH_COUNTRIES))
    first_en = bool(first_cs & ENGLISH_COUNTRIES)
    last_en = bool(last_cs & ENGLISH_COUNTRIES)
    first_eu = bool(first_cs & EUROPE_COUNTRIES) and not first_en
    last_eu = bool(last_cs & EUROPE_COUNTRIES) and not last_en

    if first_en and last_en:
        region = "english"
        basis = "first_and_last_EN"
    elif first_eu and last_eu:
        region = "europe"
        basis = "first_and_last_EU"
    elif first_in_target and last_in_target:
        region = "english" if (en_n > eu_n or (en_n == eu_n and first_en)) else "europe"
        basis = "first_and_last_EN_EU_mix"
    else:
        region = "english" if (en_n > eu_n or (en_n == eu_n and first_en)) else "europe"
        basis = "majority_%s" % ("EN" if region == "english" else "EU")

    if strong_inst:
        basis += ";strong_institution"
    return region, basis


def http_get(url, timeout=30, retries=3, sleep_on_retry=2.0):
    for attempt in range(retries):
        req = urllib.request.Request(url, headers=UA)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read(), dict(r.headers)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(sleep_on_retry * (attempt + 1))
                continue
            raise
        except Exception:
            if attempt < retries - 1:
                time.sleep(sleep_on_retry * (attempt + 1))
                continue
            raise


def extract_arxiv_id_from_oa(work):
    ids = work.get("ids") or {}
    ax = ids.get("arxiv") or ""
    m = re.search(r"([0-9]{4}\.[0-9]{4,5})", ax)
    if m:
        return m.group(1)
    for loc in work.get("locations") or []:
        for fld in ("landing_page_url", "pdf_url"):
            u = loc.get(fld) or ""
            m = re.search(r"arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5})", u)
            if m:
                return m.group(1)
    return ""


def normalize_license(raw_lic):
    if not raw_lic:
        return "unknown"
    s = raw_lic.lower().strip()
    if "zero" in s or "cc0" in s:
        return "CC0"
    if "cc-by-nc" in s or "by-nc" in s:
        return "CC-BY-NC"
    if "cc-by-sa" in s or "by-sa" in s:
        return "CC-BY-SA"
    if "cc-by-nd" in s or "by-nd" in s:
        return "CC-BY-ND"
    if "cc-by" in s or "/by/" in s:
        return "CC-BY"
    if "nonexclusive" in s:
        return "arXiv-nonexclusive"
    if "public-domain" in s or "us-pd" in s:
        return "US-PD"
    return raw_lic[:40]


def stage_openalex():
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(PAPERS_DIR, exist_ok=True)
    out_meta = os.path.join(RAW_DIR, "openalex_records.jsonl")
    excl_arxiv, excl_titles = load_exclusions()

    # Resume support: load already fetched groups
    existing_by_group = defaultdict(list)
    seen_ids = set()
    if os.path.exists(out_meta):
        with open(out_meta, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                existing_by_group[rec["group"]].append(rec)
                seen_ids.add(rec["id"])

    select_fields = (
        "id,doi,ids,title,publication_year,cited_by_count,primary_location,"
        "locations,authorships,abstract_inverted_index,open_access,type"
    )
    last_rem = None

    with open(out_meta, "a", encoding="utf-8") as out_fh:
        for grp, cfg in GROUP_SOURCES.items():
            have = len(existing_by_group[grp])
            if have >= min(cfg["target"], 2000):
                print(f"[openalex] {grp}: already have {have}, skipping")
                continue

            src_map = dict(cfg["sources"])
            src_filter = "|".join(src_map.keys())
            filt = f"primary_location.source.id:{src_filter},publication_year:2010-2019,has_abstract:true"
            if cfg["oa_only"]:
                filt += ",open_access.is_oa:true"

            kept = have
            pages = 0
            start_page = 2 if have >= 100 else 1
            max_p = min(cfg["max_pages"], 20)
            print(f"[openalex] fetching group={grp} (have={have}, target={cfg['target']}, start_page={start_page}, max_p={max_p})")
            for page_num in range(start_page, max_p + 1):
                if kept >= cfg["target"]:
                    break
                url = (
                    "https://api.openalex.org/works?"
                    f"filter={urllib.parse.quote(filt, safe=':|,-')}"
                    f"&sort=cited_by_count:desc&per-page=200&page={page_num}"
                    f"&select={select_fields}"
                )
                try:
                    raw, headers = http_get(url, timeout=30)
                    last_rem = headers.get("X-RateLimit-Remaining", last_rem)
                    data = json.loads(raw.decode("utf-8"))
                except Exception as e:
                    print(f"  [openalex] error on {grp} page {page_num}: {e}")
                    break

                results = data.get("results") or []
                if not results:
                    break
                pages += 1

                for w in results:
                    if kept >= cfg["target"]:
                        break
                    oa_id = (w.get("id") or "").split("/")[-1]
                    if not oa_id:
                        continue
                    rec_id = f"{grp}_{oa_id}"
                    if rec_id in seen_ids:
                        continue
                    year = w.get("publication_year")
                    if not isinstance(year, int) or year < 2010 or year > 2019:
                        continue
                    title = clean_prose(w.get("title") or "")
                    if not title or len(title) < 12 or WORKSHOP_TITLE_RE.search(title):
                        continue
                    nt = norm_title(title)
                    if nt in excl_titles:
                        continue
                    arxiv_id = extract_arxiv_id_from_oa(w)
                    if arxiv_id and arxiv_id in excl_arxiv:
                        continue

                    region, basis = classify_institution_region(w.get("authorships"))
                    if not region:
                        continue

                    abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
                    if not is_good_prose(abstract, min_words=60, max_words=650):
                        continue

                    src_obj = (w.get("primary_location") or {}).get("source") or {}
                    src_id = (src_obj.get("id") or "").split("/")[-1]
                    venue = src_map.get(src_id) or src_obj.get("display_name") or grp
                    # For PNAS, enforce OA strictly
                    oa_info = w.get("open_access") or {}
                    if venue == "PNAS" and not oa_info.get("is_oa"):
                        continue

                    # Extract license & PMCID
                    raw_lic = (w.get("primary_location") or {}).get("license") or ""
                    if not raw_lic:
                        for loc in w.get("locations") or []:
                            if loc.get("license"):
                                raw_lic = loc["license"]
                                break
                    lic = normalize_license(raw_lic)
                    ids = w.get("ids") or {}
                    pmcid = ""
                    if ids.get("pmcid"):
                        m = re.search(r"(PMC\d+)", str(ids["pmcid"]))
                        if m:
                            pmcid = m.group(1)
                    doi = (w.get("doi") or "").replace("https://doi.org/", "").strip()

                    # Save abstract file
                    pdir = os.path.join(PAPERS_DIR, rec_id)
                    os.makedirs(pdir, exist_ok=True)
                    with open(os.path.join(pdir, "abstract.txt"), "w", encoding="utf-8") as afh:
                        afh.write(abstract + "\n")

                    rec = {
                        "id": rec_id,
                        "oa_id": oa_id,
                        "group": grp,
                        "venue": venue,
                        "year": year,
                        "title": title,
                        "norm_title": nt,
                        "doi": doi,
                        "arxiv_id": arxiv_id,
                        "pmcid": pmcid,
                        "cited_by_count": w.get("cited_by_count") or 0,
                        "region": region,
                        "selection_basis": f"{basis};top_venue;cited={w.get('cited_by_count') or 0}",
                        "license": lic,
                        "abstract_license": lic,
                        "abstract_words": len(abstract.split()),
                        "sections": ["abstract"],
                    }
                    out_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    seen_ids.add(rec_id)
                    kept += 1

                time.sleep(0.25)
            out_fh.flush()
            print(f"  [openalex] {grp}: kept={kept} after {pages} pages (credits_rem={last_rem})")


def stage_nsf():
    """Collect 2010-2019 NSF award abstracts (mostly CAREER, public domain)."""
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(PAPERS_DIR, exist_ok=True)
    out_meta = os.path.join(RAW_DIR, "nsf_records.jsonl")

    seen = set()
    if os.path.exists(out_meta):
        with open(out_meta, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    seen.add(json.loads(line)["id"])
    if len(seen) >= 600:
        print(f"[nsf] already have {len(seen)} awards, skipping")
        return

    queries = [
        ("CAREER computing", "01/01/2010", "12/31/2014", "CISE", 5),
        ("CAREER computing", "01/01/2015", "12/31/2019", "CISE", 5),
        ("CAREER machine learning", "01/01/2010", "12/31/2019", "CISE", 5),
        ("CAREER software", "01/01/2010", "12/31/2019", "CISE", 5),
        ("CAREER security", "01/01/2010", "12/31/2019", "CISE", 5),
        ("CAREER biology", "01/01/2010", "12/31/2014", "BIO", 5),
        ("CAREER biology", "01/01/2015", "12/31/2019", "BIO", 5),
        ("CAREER genomics", "01/01/2010", "12/31/2019", "BIO", 5),
        ("CAREER neuroscience", "01/01/2010", "12/31/2019", "BIO", 4),
        ("CAREER physics", "01/01/2010", "12/31/2019", "MPS", 4),
        ("CAREER algorithms", "01/01/2010", "12/31/2019", "CISE", 4),
        ("CAREER networks", "01/01/2010", "12/31/2019", "CISE", 6),
        ("CAREER systems", "01/01/2010", "12/31/2019", "CISE", 6),
        ("CAREER data", "01/01/2010", "12/31/2019", "CISE", 6),
        ("CAREER robotics", "01/01/2010", "12/31/2019", "CISE", 6),
        ("CAREER ecology", "01/01/2010", "12/31/2019", "BIO", 6),
        ("CAREER evolution", "01/01/2010", "12/31/2019", "BIO", 6),
        ("CAREER molecular", "01/01/2010", "12/31/2019", "BIO", 6),
        ("CAREER materials", "01/01/2010", "12/31/2019", "MPS", 6),
        ("CAREER chemistry", "01/01/2010", "12/31/2019", "MPS", 6),
        ("CAREER", "01/01/2010", "12/31/2013", "ALL", 10),
        ("CAREER", "01/01/2014", "12/31/2019", "ALL", 12),
    ]
    kept = len(seen)
    target = 750
    with open(out_meta, "a", encoding="utf-8") as out_fh:
        for kw, d1, d2, label_dir, max_pages in queries:
            if kept >= target:
                break
            for page in range(max_pages):
                if kept >= target:
                    break
                offset = page * 25 + 1
                params = urllib.parse.urlencode({
                    "keyword": kw,
                    "dateStart": d1,
                    "dateEnd": d2,
                    "rpp": 25,
                    "offset": offset,
                    "printFields": "id,title,abstractText,date,fundProgramName,awardeeName,dirAbbr",
                })
                url = f"https://api.nsf.gov/services/v1/awards.json?{params}"
                try:
                    raw, _ = http_get(url, timeout=25)
                    data = json.loads(raw.decode("utf-8"))
                except Exception as e:
                    print(f"  [nsf] error ({kw} {d1} offset={offset}): {e}")
                    break
                awards = (data.get("response") or {}).get("award") or []
                if not awards:
                    break
                for a in awards:
                    aid = str(a.get("id") or "").strip()
                    if not aid:
                        continue
                    rec_id = f"grant_NSF{aid}"
                    if rec_id in seen:
                        continue
                    title = clean_prose(a.get("title") or "")
                    date_str = a.get("date") or ""
                    ym = re.search(r"(201\d)", date_str)
                    if not ym:
                        continue
                    year = int(ym.group(1))
                    if year < 2010 or year > 2019:
                        continue
                    abs_txt = clean_prose(a.get("abstractText") or "")
                    abs_txt = re.sub(r"\b(?:NON-TECHNICAL SUMMARY|TECHNICAL SUMMARY|INTELLECTUAL MERIT|BROADER IMPACTS)\b\s*:?\s*", "", abs_txt)
                    abs_txt = clean_prose(abs_txt)
                    if not is_good_prose(abs_txt, min_words=100, max_words=750):
                        continue

                    pdir = os.path.join(PAPERS_DIR, rec_id)
                    os.makedirs(pdir, exist_ok=True)
                    with open(os.path.join(pdir, "abstract.txt"), "w", encoding="utf-8") as afh:
                        afh.write(abs_txt + "\n")

                    dir_abbr = (a.get("dirAbbr") or label_dir).strip()
                    is_career = "career" in title.lower() or "career" in (a.get("fundProgramName") or "").lower()
                    venue = f"NSF CAREER ({dir_abbr})" if is_career else f"NSF ({dir_abbr})"
                    rec = {
                        "id": rec_id,
                        "group": "grant",
                        "venue": venue,
                        "year": year,
                        "title": title,
                        "norm_title": norm_title(title),
                        "doi": f"NSF-{aid}",
                        "arxiv_id": "",
                        "pmcid": "",
                        "region": "english",
                        "selection_basis": f"NSF_{dir_abbr}_{'CAREER' if is_career else 'award'};US_public_domain",
                        "license": "US-PD",
                        "abstract_license": "US-PD",
                        "abstract_words": len(abs_txt.split()),
                        "sections": ["abstract"],
                    }
                    out_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    seen.add(rec_id)
                    kept += 1
                time.sleep(0.4)
    print(f"[nsf] total kept NSF award abstracts: {kept}")


def stage_arxiv_meta():
    """Download 2010-2019 arXiv metadata parquet files (CC0) and match against OpenAlex records."""
    import pyarrow.parquet as pq

    os.makedirs(RAW_DIR, exist_ok=True)
    matched_path = os.path.join(RAW_DIR, "arxiv_matches.json")

    # Download 10..19 parquet files if missing
    for yy in range(10, 20):
        fp = os.path.join(RAW_DIR, f"arxiv_{yy}.parquet")
        if os.path.exists(fp) and os.path.getsize(fp) > 100_000:
            continue
        url = f"https://huggingface.co/datasets/bluuebunny/arxiv_metadata_by_year/resolve/main/data/{yy}.parquet"
        print(f"[arxiv-meta] downloading {yy}.parquet ...")
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=120) as r, open(fp, "wb") as fh:
            while True:
                chunk = r.read(1024 * 1024)
                if not chunk:
                    break
                fh.write(chunk)
        print(f"  saved {fp} ({os.path.getsize(fp) / 1e6:.1f} MB)")

    # Load OpenAlex records to match by arxiv_id, doi, and normalized title
    oa_path = os.path.join(RAW_DIR, "openalex_records.jsonl")
    if not os.path.exists(oa_path):
        print("[arxiv-meta] openalex_records.jsonl missing; run openalex stage first")
        return

    excl_arxiv, excl_titles = load_exclusions()
    by_ax = {}
    by_doi = {}
    by_title = {}
    with open(oa_path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            rid = r["id"]
            if r.get("arxiv_id"):
                by_ax[r["arxiv_id"]] = rid
            if r.get("doi"):
                by_doi[r["doi"].lower()] = rid
            nt = r.get("norm_title") or norm_title(r.get("title", ""))
            if len(nt) >= 20:
                by_title[nt] = rid

    matches = {}
    for yy in range(10, 20):
        fp = os.path.join(RAW_DIR, f"arxiv_{yy}.parquet")
        if not os.path.exists(fp):
            continue
        tbl = pq.read_table(fp, columns=["id", "title", "doi", "license", "abstract", "categories"])
        ids = tbl["id"].to_pylist()
        titles = tbl["title"].to_pylist()
        dois = tbl["doi"].to_pylist()
        lics = tbl["license"].to_pylist()
        abss = tbl["abstract"].to_pylist()
        cats = tbl["categories"].to_pylist()
        for ax_id, title, doi, lic, ab, cat in zip(ids, titles, dois, lics, abss, cats):
            if not ax_id or ax_id in excl_arxiv:
                continue
            nt = norm_title(title or "")
            if nt in excl_titles:
                continue
            rid = by_ax.get(ax_id)
            if not rid and doi:
                for d in str(doi).split():
                    rid = by_doi.get(d.lower().strip())
                    if rid:
                        break
            if not rid and nt:
                rid = by_title.get(nt)
            if rid and rid not in matches:
                clean_ab = clean_prose(ab or "")
                if is_good_prose(clean_ab, min_words=50, max_words=650):
                    pdir = os.path.join(PAPERS_DIR, rid)
                    os.makedirs(pdir, exist_ok=True)
                    with open(os.path.join(pdir, "arxiv_abstract.txt"), "w", encoding="utf-8") as afh:
                        afh.write(clean_ab + "\n")
                    matches[rid] = {
                        "arxiv_id": ax_id,
                        "arxiv_license": normalize_license(lic),
                        "categories": cat or "",
                        "arxiv_abstract_words": len(clean_ab.split()),
                    }
        print(f"[arxiv-meta] scanned 20{yy}: cumulative matches={len(matches)}")

    with open(matched_path, "w", encoding="utf-8") as fh:
        json.dump(matches, fh, indent=1)
    ccby = sum(1 for v in matches.values() if v["arxiv_license"] in ("CC-BY", "CC0"))
    print(f"[arxiv-meta] total matched={len(matches)}, CC-BY/CC0 full-text eligible={ccby}")


# Section heading mapping to standard slots
SECTION_PATTERNS = [
    ("introduction", re.compile(r"^(?:\d+(?:\.\d+)*\.?\s+)?(?:introduction|overview|background\s+and\s+motivation)\b", re.I)),
    ("related_work", re.compile(r"^(?:\d+(?:\.\d+)*\.?\s+)?(?:related\s+work|prior\s+work|previous\s+work|literature\s+review|background\s+and\s+related\s+work)\b", re.I)),
    ("method", re.compile(r"^(?:\d+(?:\.\d+)*\.?\s+)?(?:methods?|methodology|materials?\s+and\s+methods?|approach|our\s+approach|model|framework|architecture|algorithm|system\s+design|design|proposed\s+method|experimental\s+(?:design|procedures?|setup))\b", re.I)),
    ("results", re.compile(r"^(?:\d+(?:\.\d+)*\.?\s+)?(?:results?|experiments?|evaluation|experimental\s+results?|empirical\s+evaluation|findings|main\s+results?|results?\s+and\s+analysis)\b", re.I)),
    ("discussion", re.compile(r"^(?:\d+(?:\.\d+)*\.?\s+)?(?:discussion|limitations?|threats?\s+to\s+validity|discussion\s+and\s+limitations?|error\s+analysis|analysis\s+and\s+discussion)\b", re.I)),
    ("conclusion", re.compile(r"^(?:\d+(?:\.\d+)*\.?\s+)?(?:conclusions?|concluding\s+remarks?|summary\s+and\s+conclusions?|conclusion\s+and\s+future\s+work|summary)\b", re.I)),
]


def map_section_name(heading):
    h = clean_prose(heading or "").strip(" .:-#")
    if not h or len(h) > 90:
        return None
    for slot, rx in SECTION_PATTERNS:
        if rx.search(h):
            return slot
    return None


def clean_section_paragraphs(paras, max_words=900):
    """Keep clean prose paragraphs up to max_words, dropping equation/table/caption noise."""
    kept = []
    total = 0
    for p in paras:
        p = clean_prose(p)
        if not p:
            continue
        # Remove common grobid/ar5iv citation artifacts while keeping readable markers
        p = re.sub(r"\s+", " ", p).strip()
        wc = len(p.split())
        if wc < 25:
            continue
        if not is_good_prose(p, min_words=25, max_words=600):
            continue
        kept.append(p)
        total += wc
        if total >= max_words:
            break
    return "\n\n".join(kept)


def split_acl_fulltext(full_text):
    """Parse section blocks from ACL-OCL full_text string (which flattens newlines)."""
    if not full_text or len(full_text) < 1500:
        return {}
    # Headings in ACL-OCL full_text appear right after a sentence boundary: ". Introduction We..."
    heading_pat = re.compile(
        r"(?:(?<=[.!?])\s+|^)"
        r"(?:(?:\d+(?:\.\d+)?)\s+)?"
        r"(Introduction|Related Work|Prior Work|Previous Work|Background and Related Work|"
        r"Methods?|Methodology|Our Approach|Approach|Proposed Method|Model|Framework|System Design|"
        r"Experiments?|Experimental Setup|Evaluation|Results?|Experimental Results?|Main Results|"
        r"Discussion|Limitations?|Error Analysis|Conclusions?|Conclusion and Future Work|"
        r"Concluding Remarks|Acknowledgments?|Acknowledgements?|References|Appendix)\s+(?=[A-Z])"
    )
    matches = list(heading_pat.finditer(full_text))
    if len(matches) < 2:
        return {}

    sections = defaultdict(list)
    for i, m in enumerate(matches):
        h = m.group(1)
        hl = h.lower()
        if hl.startswith(("acknowledg", "reference", "appendix")):
            break
        slot = map_section_name(h)
        if not slot:
            continue
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(full_text)
        chunk = clean_prose(full_text[start:end])
        if len(chunk.split()) < 60:
            continue
        # Keep up to ~850 words per section (clean prose check on whole chunk)
        words_list = chunk.split()
        if len(words_list) > 900:
            # Cut cleanly at last sentence boundary before 900 words
            prefix = " ".join(words_list[:900])
            last_dot = max(prefix.rfind(". "), prefix.rfind("? "), prefix.rfind("! "))
            if last_dot > 300:
                chunk = prefix[:last_dot + 1]
            else:
                chunk = prefix
        if is_good_prose(chunk, min_words=60, max_words=1000):
            sections[slot].append(chunk)

    out = {}
    for slot, chunks in sections.items():
        merged = "\n\n".join(chunks[:2])
        if len(merged.split()) >= 60:
            out[slot] = merged
    return out


def stage_fulltext_acl():
    """Extract structured sections from WINGNUS/ACL-OCL parquet for 2010-2019 main-venue NLP papers."""
    import pyarrow.parquet as pq

    os.makedirs(RAW_DIR, exist_ok=True)
    pq_path = os.path.join(RAW_DIR, "acl_ocl_v2.parquet")
    if not os.path.exists(pq_path) or os.path.getsize(pq_path) < 10_000_000:
        url = "https://huggingface.co/datasets/WINGNUS/ACL-OCL/resolve/main/acl-publication-info.74k.v2.parquet"
        print("[fulltext-acl] downloading acl-publication-info.74k.v2.parquet (~514 MB)...")
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=300) as r, open(pq_path, "wb") as fh:
            while True:
                chunk = r.read(2 * 1024 * 1024)
                if not chunk:
                    break
                fh.write(chunk)
        print(f"  saved {pq_path} ({os.path.getsize(pq_path) / 1e6:.1f} MB)")

    oa_path = os.path.join(RAW_DIR, "openalex_records.jsonl")
    by_title = {}
    if os.path.exists(oa_path):
        with open(oa_path, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    r = json.loads(line)
                    by_title[r["norm_title"]] = r

    excl_arxiv, excl_titles = load_exclusions()
    tbl = pq.read_table(pq_path)
    cols = set(tbl.column_names)
    print(f"[fulltext-acl] parquet rows={tbl.num_rows}, cols={sorted(cols)}")

    acl_ids = tbl["acl_id"].to_pylist()
    titles = tbl["title"].to_pylist()
    years = tbl["year"].to_pylist() if "year" in cols else [None] * tbl.num_rows
    full_texts = tbl["full_text"].to_pylist() if "full_text" in cols else [None] * tbl.num_rows
    abstracts = tbl["abstract"].to_pylist() if "abstract" in cols else [None] * tbl.num_rows

    # Main conference ACL Anthology ID prefixes (2010-2019):
    # P10-P19 (-1 long, -2 short), D10-D19 (-1 main), N10-N19 (-1 long, -2 short), Q13-Q19 (TACL)
    main_id_re = re.compile(r"^([PDNQ])(1[0-9])-([12])\d{3}$")
    saved_map = {}
    count_matched = 0
    count_ccby = 0
    target_total = 1500

    for acl_id, title, yr, ft, ab in zip(acl_ids, titles, years, full_texts, abstracts):
        if len(saved_map) >= target_total:
            break
        if not acl_id or not ft:
            continue
        m = main_id_re.match(str(acl_id).strip())
        if not m:
            continue
        prefix, yy_str, vol = m.group(1), m.group(2), m.group(3)
        if prefix == "D" and vol != "1":
            continue  # D*-2 are demos
        year = 2000 + int(yy_str)
        if year < 2010 or year > 2019:
            continue
        if not title or WORKSHOP_TITLE_RE.search(title):
            continue
        nt = norm_title(title)
        if nt in excl_titles:
            continue

        # Prefer OpenAlex-matched papers (so we have exact institution region); prioritize 2016-2019 (CC BY 4.0)
        oa_rec = by_title.get(nt)
        if not oa_rec:
            continue

        secs = split_acl_fulltext(ft)
        if len(secs) < 2:
            continue

        rid = oa_rec["id"]
        pdir = os.path.join(PAPERS_DIR, rid)
        os.makedirs(pdir, exist_ok=True)
        for slot, txt in secs.items():
            with open(os.path.join(pdir, f"{slot}.txt"), "w", encoding="utf-8") as sfh:
                sfh.write(txt + "\n")

        # ACL Anthology papers from 2016 onward are CC BY 4.0
        ft_lic = "CC-BY" if year >= 2016 else "ACL-pre2016"
        saved_map[rid] = {
            "source": "ACL-OCL",
            "acl_id": acl_id,
            "fulltext_license": ft_lic,
            "sections": sorted(secs.keys()),
            "words": sum(len(t.split()) for t in secs.values()),
        }
        count_matched += 1
        if ft_lic == "CC-BY":
            count_ccby += 1

    with open(os.path.join(RAW_DIR, "fulltext_acl.json"), "w", encoding="utf-8") as fh:
        json.dump(saved_map, fh, indent=1)
    print(f"[fulltext-acl] saved {count_matched} full papers ({count_ccby} CC-BY 2016-2019)")


def parse_jats_xml(xml_bytes):
    """Parse JATS XML (Europe PMC) into standard section files."""
    try:
        root = ET.fromstring(xml_bytes)
    except Exception:
        return {}
    body = root.find(".//body")
    if body is None:
        return {}
    sections = defaultdict(list)
    for sec in body.findall("sec"):
        title_el = sec.find("title")
        heading = "".join(title_el.itertext()).strip() if title_el is not None else ""
        slot = map_section_name(heading)
        if not slot:
            # Check sec-type attribute
            st = (sec.attrib.get("sec-type") or "").lower()
            if "intro" in st:
                slot = "introduction"
            elif "method" in st or "material" in st:
                slot = "method"
            elif "result" in st:
                slot = "results"
            elif "discuss" in st:
                slot = "discussion"
            elif "conclu" in st:
                slot = "conclusion"
        if not slot:
            continue
        paras = []
        for p in sec.findall(".//p"):
            # Skip table/figure caption paragraphs inside floats
            txt = " ".join("".join(p.itertext()).split())
            if txt:
                paras.append(txt)
        if paras:
            sections[slot].extend(paras)

    out = {}
    for slot, paras in sections.items():
        cleaned = clean_section_paragraphs(paras, max_words=900)
        if len(cleaned.split()) >= 60:
            out[slot] = cleaned
    return out


def stage_openalex_lifemed_ccby():
    """Top up eLife, PLOS Biology, and PLOS Medicine (CC BY 4.0) so life_med is balanced beyond PNAS."""
    out_meta = os.path.join(RAW_DIR, "openalex_records.jsonl")
    excl_arxiv, excl_titles = load_exclusions()
    seen_ids = set()
    venue_counts = Counter()
    if os.path.exists(out_meta):
        with open(out_meta, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    r = json.loads(line)
                    seen_ids.add(r["id"])
                    if r["group"] == "life_med":
                        venue_counts[r["venue"]] += 1

    targets = [
        ("S1336409049", "eLife", 700),
        ("S154343897", "PLOS Biology", 650),
        ("S197939330", "PLOS Medicine", 550),
    ]
    select_fields = (
        "id,doi,ids,title,publication_year,cited_by_count,primary_location,"
        "locations,authorships,abstract_inverted_index,open_access,type"
    )
    last_rem = None
    with open(out_meta, "a", encoding="utf-8") as out_fh:
        for sid, venue, target in targets:
            have = venue_counts[venue]
            if have >= target:
                print(f"[openalex-lifemed] {venue}: already have {have}, skipping")
                continue
            filt = f"primary_location.source.id:{sid},publication_year:2010-2019,has_abstract:true"
            kept = have
            for page_num in range(1, 6):
                if kept >= target:
                    break
                url = (
                    "https://api.openalex.org/works?"
                    f"filter={urllib.parse.quote(filt, safe=':|,-')}"
                    f"&sort=cited_by_count:desc&per-page=200&page={page_num}"
                    f"&select={select_fields}"
                )
                try:
                    raw, headers = http_get(url, timeout=30)
                    last_rem = headers.get("X-RateLimit-Remaining", last_rem)
                    data = json.loads(raw.decode("utf-8"))
                except Exception as e:
                    print(f"  [openalex-lifemed] err {venue} p{page_num}: {e}")
                    break
                results = data.get("results") or []
                if not results:
                    break
                for w in results:
                    if kept >= target:
                        break
                    oa_id = (w.get("id") or "").split("/")[-1]
                    rec_id = f"life_med_{oa_id}"
                    if not oa_id or rec_id in seen_ids:
                        continue
                    year = w.get("publication_year")
                    if not isinstance(year, int) or year < 2010 or year > 2019:
                        continue
                    title = clean_prose(w.get("title") or "")
                    if not title or len(title) < 12 or WORKSHOP_TITLE_RE.search(title):
                        continue
                    nt = norm_title(title)
                    if nt in excl_titles:
                        continue
                    arxiv_id = extract_arxiv_id_from_oa(w)
                    if arxiv_id and arxiv_id in excl_arxiv:
                        continue
                    region, basis = classify_institution_region(w.get("authorships"))
                    if not region:
                        continue
                    abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
                    if not is_good_prose(abstract, min_words=60, max_words=650):
                        continue
                    raw_lic = (w.get("primary_location") or {}).get("license") or ""
                    if not raw_lic:
                        for loc in w.get("locations") or []:
                            if loc.get("license"):
                                raw_lic = loc["license"]
                                break
                    lic = normalize_license(raw_lic)
                    doi = (w.get("doi") or "").replace("https://doi.org/", "").strip()
                    pdir = os.path.join(PAPERS_DIR, rec_id)
                    os.makedirs(pdir, exist_ok=True)
                    with open(os.path.join(pdir, "abstract.txt"), "w", encoding="utf-8") as afh:
                        afh.write(abstract + "\n")
                    rec = {
                        "id": rec_id,
                        "oa_id": oa_id,
                        "group": "life_med",
                        "venue": venue,
                        "year": year,
                        "title": title,
                        "norm_title": nt,
                        "doi": doi,
                        "arxiv_id": arxiv_id,
                        "pmcid": "",
                        "cited_by_count": w.get("cited_by_count") or 0,
                        "region": region,
                        "selection_basis": f"{basis};top_venue;cited={w.get('cited_by_count') or 0}",
                        "license": lic,
                        "abstract_license": lic,
                        "abstract_words": len(abstract.split()),
                        "sections": ["abstract"],
                    }
                    out_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    seen_ids.add(rec_id)
                    kept += 1
                time.sleep(0.25)
            out_fh.flush()
            print(f"  [openalex-lifemed] {venue}: kept={kept} (credits_rem={last_rem})")


def stage_openalex_acl():
    """Top up ACL/EMNLP/NAACL/TACL (2016-2019 CC BY 4.0) so ACL-OCL full-text matching yields 1,200+ papers."""
    out_meta = os.path.join(RAW_DIR, "openalex_records.jsonl")
    excl_arxiv, excl_titles = load_exclusions()
    seen_ids = set()
    if os.path.exists(out_meta):
        with open(out_meta, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    seen_ids.add(json.loads(line)["id"])

    acl_sources = {
        "S4393915740": "ACL",
        "S4363608991": "EMNLP",
        "S4363608774": "NAACL",
        "S4306420633": "NAACL",
        "S2729999759": "TACL",
    }
    src_filter = "|".join(acl_sources.keys())
    filt = f"primary_location.source.id:{src_filter},publication_year:2016-2019,has_abstract:true"
    select_fields = (
        "id,doi,ids,title,publication_year,cited_by_count,primary_location,"
        "locations,authorships,abstract_inverted_index,open_access,type"
    )
    added = 0
    last_rem = None
    with open(out_meta, "a", encoding="utf-8") as out_fh:
        for page_num in range(1, 13):
            url = (
                "https://api.openalex.org/works?"
                f"filter={urllib.parse.quote(filt, safe=':|,-')}"
                f"&sort=cited_by_count:desc&per-page=200&page={page_num}"
                f"&select={select_fields}"
            )
            try:
                raw, headers = http_get(url, timeout=30)
                last_rem = headers.get("X-RateLimit-Remaining", last_rem)
                data = json.loads(raw.decode("utf-8"))
            except Exception as e:
                print(f"  [openalex-acl] err p{page_num}: {e}")
                break
            results = data.get("results") or []
            if not results:
                break
            for w in results:
                oa_id = (w.get("id") or "").split("/")[-1]
                rec_id = f"nlp_vision_{oa_id}"
                if not oa_id or rec_id in seen_ids:
                    continue
                year = w.get("publication_year")
                if not isinstance(year, int) or year < 2016 or year > 2019:
                    continue
                title = clean_prose(w.get("title") or "")
                if not title or len(title) < 12 or WORKSHOP_TITLE_RE.search(title):
                    continue
                nt = norm_title(title)
                if nt in excl_titles:
                    continue
                arxiv_id = extract_arxiv_id_from_oa(w)
                if arxiv_id and arxiv_id in excl_arxiv:
                    continue
                region, basis = classify_institution_region(w.get("authorships"))
                if not region:
                    continue
                abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
                if not is_good_prose(abstract, min_words=60, max_words=650):
                    continue
                src_obj = (w.get("primary_location") or {}).get("source") or {}
                src_id = (src_obj.get("id") or "").split("/")[-1]
                venue = acl_sources.get(src_id) or src_obj.get("display_name") or "ACL"
                doi = (w.get("doi") or "").replace("https://doi.org/", "").strip()
                pdir = os.path.join(PAPERS_DIR, rec_id)
                os.makedirs(pdir, exist_ok=True)
                with open(os.path.join(pdir, "abstract.txt"), "w", encoding="utf-8") as afh:
                    afh.write(abstract + "\n")
                rec = {
                    "id": rec_id,
                    "oa_id": oa_id,
                    "group": "nlp_vision",
                    "venue": venue,
                    "year": year,
                    "title": title,
                    "norm_title": nt,
                    "doi": doi,
                    "arxiv_id": arxiv_id,
                    "pmcid": "",
                    "cited_by_count": w.get("cited_by_count") or 0,
                    "region": region,
                    "selection_basis": f"{basis};top_venue;cited={w.get('cited_by_count') or 0}",
                    "license": "CC-BY",
                    "abstract_license": "CC-BY",
                    "abstract_words": len(abstract.split()),
                    "sections": ["abstract"],
                }
                out_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                seen_ids.add(rec_id)
                added += 1
            time.sleep(0.25)
        out_fh.flush()
    print(f"[openalex-acl] added={added} (credits_rem={last_rem})")


def parse_jats_article_el(article_el):
    """Parse a single JATS <article> XML element into standard section dict."""
    body = article_el.find(".//body")
    if body is None:
        return {}
    sections = defaultdict(list)
    for sec in body.findall("sec"):
        title_el = sec.find("title")
        heading = "".join(title_el.itertext()).strip() if title_el is not None else ""
        slot = map_section_name(heading)
        if not slot:
            st = (sec.attrib.get("sec-type") or "").lower()
            if "intro" in st:
                slot = "introduction"
            elif "method" in st or "material" in st:
                slot = "method"
            elif "result" in st:
                slot = "results"
            elif "discuss" in st:
                slot = "discussion"
            elif "conclu" in st:
                slot = "conclusion"
        if not slot:
            continue
        paras = []
        for p in sec.findall(".//p"):
            txt = " ".join("".join(p.itertext()).split())
            if txt:
                paras.append(txt)
        if paras:
            sections[slot].extend(paras)

    out = {}
    for slot, paras in sections.items():
        cleaned = clean_section_paragraphs(paras, max_words=900)
        if len(cleaned.split()) >= 60:
            out[slot] = cleaned
    return out


def stage_fulltext_epmc():
    """Batch-fetch CC BY / US-PD JATS XML full texts via NCBI PMC E-utilities (20 articles/request)."""
    oa_path = os.path.join(RAW_DIR, "openalex_records.jsonl")
    out_path = os.path.join(RAW_DIR, "fulltext_epmc.json")
    saved = json.load(open(out_path, encoding="utf-8")) if os.path.exists(out_path) else {}

    by_venue = defaultdict(list)
    with open(oa_path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            if r["id"] in saved:
                continue
            if not r.get("doi"):
                continue
            if r["license"] not in ("CC-BY", "CC0", "US-PD"):
                continue
            if r["venue"] in ("eLife", "PLOS Biology", "PLOS Medicine", "Royal Society Open Science", "PNAS"):
                by_venue[r["venue"]].append(r)

    quotas = {
        "eLife": 500,
        "PLOS Biology": 450,
        "PLOS Medicine": 320,
        "Royal Society Open Science": 230,
        "PNAS": 80,
    }
    selected = []
    for v, q in quotas.items():
        cands = by_venue[v]
        cands.sort(key=lambda r: -(r.get("cited_by_count") or 0))
        selected.extend(cands[:q])

    # Batch convert DOIs -> PMCIDs via NCBI PMC ID Converter API
    doi_to_pmcid = {}
    for i in range(0, len(selected), 150):
        batch = selected[i:i + 150]
        ids_param = ",".join(r["doi"] for r in batch)
        url = (
            "https://www.ncbi.nlm.nih.gov/pmc/utils/idconv/v1.0/?"
            + urllib.parse.urlencode({"ids": ids_param, "format": "json", "tool": "WriteLike2021Research"})
        )
        try:
            raw, _ = http_get(url, timeout=30)
            data = json.loads(raw.decode("utf-8"))
            for item in data.get("records") or []:
                if item.get("pmcid") and item.get("doi"):
                    doi_to_pmcid[item["doi"].lower()] = item["pmcid"]
        except Exception as e:
            print(f"  [fulltext-epmc] idconv batch error: {e}")
        time.sleep(0.35)

    # Map PMCID / DOI -> record
    pmcid_to_rec = {}
    doi_to_rec = {}
    pmcids_list = []
    for r in selected:
        pmcid = doi_to_pmcid.get(r["doi"].lower(), "")
        if pmcid:
            pmcid_to_rec[pmcid.upper()] = r
            pmcid_to_rec[pmcid.upper().replace("PMC", "")] = r
            doi_to_rec[r["doi"].lower()] = r
            pmcids_list.append(pmcid)

    print(f"[fulltext-epmc] existing={len(saved)}, pmcids_resolved={len(pmcids_list)}, batch-fetching via NCBI efetch (20/req)...")
    batch_size = 20
    for i in range(0, len(pmcids_list), batch_size):
        batch = pmcids_list[i:i + batch_size]
        url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
            + urllib.parse.urlencode({"db": "pmc", "id": ",".join(batch), "retmode": "xml", "tool": "WriteLike2021Research"})
        )
        try:
            raw, _ = http_get(url, timeout=45, retries=2)
            root = ET.fromstring(raw)
            for art in root.findall(".//article"):
                rec = None
                pmcid_found = ""
                for aid in art.findall(".//article-meta/article-id"):
                    ptype = (aid.attrib.get("pub-id-type") or "").lower()
                    val = (aid.text or "").strip()
                    if ptype in ("pmc", "pmcid") and val:
                        pmcid_found = val if val.upper().startswith("PMC") else f"PMC{val}"
                        rec = pmcid_to_rec.get(pmcid_found.upper()) or pmcid_to_rec.get(val)
                        if rec:
                            break
                    if ptype == "doi" and val and not rec:
                        rec = doi_to_rec.get(val.lower())
                if not rec:
                    continue
                secs = parse_jats_article_el(art)
                if len(secs) < 2:
                    continue
                rid = rec["id"]
                pdir = os.path.join(PAPERS_DIR, rid)
                os.makedirs(pdir, exist_ok=True)
                for slot, txt in secs.items():
                    with open(os.path.join(pdir, f"{slot}.txt"), "w", encoding="utf-8") as sfh:
                        sfh.write(txt + "\n")
                saved[rid] = {
                    "source": "PMC-JATS",
                    "pmcid": pmcid_found or doi_to_pmcid.get(rec["doi"].lower(), ""),
                    "fulltext_license": rec["license"],
                    "sections": sorted(secs.keys()),
                    "words": sum(len(t.split()) for t in secs.values()),
                }
        except Exception as e:
            print(f"  [fulltext-epmc] batch {i} err: {e}")
        if (i // batch_size + 1) % 5 == 0 or i + batch_size >= len(pmcids_list):
            with open(out_path, "w", encoding="utf-8") as fh:
                json.dump(saved, fh, indent=1)
            print(f"  [fulltext-epmc] processed {min(i + batch_size, len(pmcids_list))}/{len(pmcids_list)}, saved={len(saved)}")
        time.sleep(0.5)
    print(f"[fulltext-epmc] DONE total saved={len(saved)}")


def parse_ar5iv_html(html_bytes):
    """Extract clean sectioned prose from ar5iv/LaTeXML HTML without external HTML parsers."""
    text = html_bytes.decode("utf-8", "replace")
    # Strip mathml / script / style / bibliography / figures / tables
    text = re.sub(r"<(?:script|style|math|figure|table|nav|footer|header)\b[^>]*>.*?</(?:script|style|math|figure|table|nav|footer|header)>", " ", text, flags=re.S | re.I)
    # Match <section ...> blocks with <h2/h3 ...> titles
    sections = defaultdict(list)
    sec_re = re.compile(r"<section\b[^>]*>(.*?)</section>", re.S | re.I)
    # Nested sections exist; instead split on <h2 ...>...</h2> headings!
    h2_re = re.compile(r"<h2\b[^>]*>(.*?)</h2>", re.S | re.I)
    matches = list(h2_re.finditer(text))
    for i, m in enumerate(matches):
        heading = clean_prose(m.group(1))
        slot = map_section_name(heading)
        if not slot:
            continue
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        chunk = text[start:end]
        # Extract <p ...> blocks
        paras = []
        for pm in re.finditer(r"<p\b[^>]*>(.*?)</p>", chunk, flags=re.S | re.I):
            p = clean_prose(pm.group(1))
            if p:
                paras.append(p)
        if paras:
            sections[slot].extend(paras)

    out = {}
    for slot, paras in sections.items():
        cleaned = clean_section_paragraphs(paras, max_words=900)
        if len(cleaned.split()) >= 60:
            out[slot] = cleaned
    return out


def stage_fulltext_ar5iv():
    """Fetch sectioned arXiv HTML full texts via ar5iv for OpenAlex+arXiv matched papers."""
    oa_path = os.path.join(RAW_DIR, "openalex_records.jsonl")
    ax_path = os.path.join(RAW_DIR, "arxiv_matches.json")
    acl_path = os.path.join(RAW_DIR, "fulltext_acl.json")
    epmc_path = os.path.join(RAW_DIR, "fulltext_epmc.json")
    out_path = os.path.join(RAW_DIR, "fulltext_ar5iv.json")

    if not os.path.exists(ax_path):
        print("[fulltext-ar5iv] arxiv_matches.json missing; run arxiv-meta stage first")
        return

    ax_matches = json.load(open(ax_path, encoding="utf-8"))
    acl_done = json.load(open(acl_path, encoding="utf-8")) if os.path.exists(acl_path) else {}
    epmc_done = json.load(open(epmc_path, encoding="utf-8")) if os.path.exists(epmc_path) else {}
    saved = json.load(open(out_path, encoding="utf-8")) if os.path.exists(out_path) else {}

    by_group = defaultdict(list)
    with open(oa_path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            rid = r["id"]
            if rid in saved or rid in acl_done or rid in epmc_done:
                continue
            m = ax_matches.get(rid)
            if not m:
                continue
            r["arxiv_id"] = m["arxiv_id"]
            r["arxiv_license"] = m["arxiv_license"]
            by_group[r["group"]].append(r)

    # Prioritize CC-BY / CC0 first, then highest cited, balanced across groups
    quotas = {
        "ml": 350,
        "nlp_vision": 200,
        "security": 160,
        "se_pl": 180,
        "systems_data": 200,
        "hci": 100,
        "phys_soc": 300,
        "life_med": 60,
    }
    selected = []
    for grp, q in quotas.items():
        cands = by_group[grp]
        cands.sort(key=lambda r: (0 if r["arxiv_license"] in ("CC-BY", "CC0") else 1, -(r.get("cited_by_count") or 0)))
        selected.extend(cands[:q])

    print(f"[fulltext-ar5iv] existing={len(saved)}, fetching {len(selected)} ar5iv HTML papers...")
    lock = threading.Lock()
    rate_lock = threading.Lock()
    last_req = [0.0]

    def worker(rec):
        with rate_lock:
            now = time.time()
            wait = max(0.0, 0.35 - (now - last_req[0]))
            if wait > 0:
                time.sleep(wait)
            last_req[0] = time.time()
        ax_id = rec["arxiv_id"]
        url = f"https://ar5iv.labs.arxiv.org/html/{ax_id}"
        try:
            raw, _ = http_get(url, timeout=25, retries=2)
            secs = parse_ar5iv_html(raw)
            if len(secs) < 2:
                return None
            rid = rec["id"]
            pdir = os.path.join(PAPERS_DIR, rid)
            os.makedirs(pdir, exist_ok=True)
            for slot, txt in secs.items():
                with open(os.path.join(pdir, f"{slot}.txt"), "w", encoding="utf-8") as sfh:
                    sfh.write(txt + "\n")
            return rid, {
                "source": "ar5iv",
                "arxiv_id": ax_id,
                "fulltext_license": rec["arxiv_license"],
                "sections": sorted(secs.keys()),
                "words": sum(len(t.split()) for t in secs.values()),
            }
        except Exception:
            return None

    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(worker, rec) for rec in selected]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            done += 1
            if res:
                rid, info = res
                with lock:
                    saved[rid] = info
            if done % 100 == 0:
                with lock:
                    with open(out_path, "w", encoding="utf-8") as fh:
                        json.dump(saved, fh, indent=1)
                print(f"  [fulltext-ar5iv] processed {done}/{len(selected)}, saved={len(saved)}")

    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(saved, fh, indent=1)
    ccby = sum(1 for v in saved.values() if v["fulltext_license"] in ("CC-BY", "CC0"))
    print(f"[fulltext-ar5iv] total saved={len(saved)} ({ccby} CC-BY/CC0)")


def stage_finalize():
    """Merge metadata and full-text records into research/corpus/manifest.csv and README.md."""
    oa_path = os.path.join(RAW_DIR, "openalex_records.jsonl")
    nsf_path = os.path.join(RAW_DIR, "nsf_records.jsonl")
    ax_path = os.path.join(RAW_DIR, "arxiv_matches.json")
    acl_path = os.path.join(RAW_DIR, "fulltext_acl.json")
    epmc_path = os.path.join(RAW_DIR, "fulltext_epmc.json")
    ar5iv_path = os.path.join(RAW_DIR, "fulltext_ar5iv.json")

    ax_matches = json.load(open(ax_path, encoding="utf-8")) if os.path.exists(ax_path) else {}
    ft_sources = {}
    for p in (acl_path, epmc_path, ar5iv_path):
        if os.path.exists(p):
            ft_sources.update(json.load(open(p, encoding="utf-8")))

    records = []
    for p in (oa_path, nsf_path):
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    records.append(json.loads(line))

    manifest_path = os.path.join(CORPUS_DIR, "manifest.csv")
    fields = [
        "id", "group", "venue", "year", "title", "doi_or_arxiv", "region",
        "selection_basis", "license", "sections", "words",
    ]
    by_group = Counter()
    by_year = Counter()
    by_region = Counter()
    ft_by_group = Counter()
    ft_total = 0
    licensed_abstracts = 0
    licensed_fulltexts = 0
    total_words = 0

    with open(manifest_path, "w", newline="", encoding="utf-8") as csv_fh:
        w = csv.DictWriter(csv_fh, fieldnames=fields)
        w.writeheader()
        for r in records:
            rid = r["id"]
            secs = ["abstract"]
            words = r.get("abstract_words", 0)
            lic = r.get("license", "unknown")
            doi_or_ax = r.get("doi") or r.get("arxiv_id") or ""

            ax = ax_matches.get(rid)
            if ax:
                doi_or_ax = f"arXiv:{ax['arxiv_id']}" + (f";{doi_or_ax}" if doi_or_ax else "")
                secs.append("arxiv_abstract")
                if lic == "unknown":
                    lic = f"arXiv-abs:CC0;full:{ax['arxiv_license']}"
                else:
                    lic = f"arXiv-abs:CC0;{lic}"
                licensed_abstracts += 1
            elif lic == "US-PD":
                licensed_abstracts += 1
            elif lic in ("CC-BY", "CC0"):
                licensed_abstracts += 1

            ft = ft_sources.get(rid)
            if ft:
                secs.extend(ft["sections"])
                words += ft["words"]
                ft_lic = ft["fulltext_license"]
                if ft_lic in ("CC-BY", "CC0"):
                    licensed_fulltexts += 1
                lic = f"{lic}|ft:{ft['source']}:{ft_lic}"
                ft_total += 1
                ft_by_group[r["group"]] += 1

            by_group[r["group"]] += 1
            by_year[r["year"]] += 1
            by_region[r["region"]] += 1
            total_words += words

            w.writerow({
                "id": rid,
                "group": r["group"],
                "venue": r["venue"],
                "year": r["year"],
                "title": r["title"],
                "doi_or_arxiv": doi_or_ax,
                "region": r["region"],
                "selection_basis": r["selection_basis"],
                "license": lic,
                "sections": ";".join(secs),
                "words": words,
            })

    # Write research/corpus/README.md
    readme_lines = [
        "# Human academic writing corpus (2010 to 2019)",
        "",
        "Pre-LLM reference corpus built by `research/corpus/build_corpus.py`. Full texts and raw dataset files live only under `research/corpus/cache/` (gitignored). Tracked files hold only `manifest.csv`, summary counts, and short credited quotes.",
        "",
        "## Sources and licenses",
        "",
        "| Source | What it supplies | Dataset / text license | Shipped bank eligible? |",
        "|---|---|---|---|",
        "| OpenAlex (`https://api.openalex.org`) | Venues, years, institution country codes, abstracts (metadata CC0) | OpenAlex metadata CC0; publisher abstracts vary | Only rows with CC0/CC BY/US-PD license |",
        "| arXiv metadata snapshots (`bluuebunny/arxiv_metadata_by_year`, 2010–2019) | arXiv IDs, CC0 abstracts, per-paper license URLs | Abstracts CC0; full texts per-paper license | Abstracts yes (CC0) |",
        "| NSF Award Search API (`https://api.nsf.gov`) | 2010–2019 NSF award abstracts (mostly CAREER) | US Government Public Domain (`US-PD`) | Yes |",
        "| WINGNUS/ACL-OCL (`acl-publication-info.74k.v2.parquet`) | Main-venue ACL, EMNLP, NAACL, TACL full texts | Dataset MIT; ACL Anthology papers from 2016 onward are CC BY 4.0 | 2016–2019 papers yes (CC BY 4.0); pre-2016 analysis only |",
        "| Europe PMC JATS XML (`https://www.ebi.ac.uk/europepmc`) | Full-text XML for eLife, PLOS Biology, PLOS Medicine, RSOS, OA PNAS | Filtered strictly to CC BY 4.0 / CC0 | Yes |",
        "| ar5iv HTML (`https://ar5iv.labs.arxiv.org`) | Sectioned arXiv HTML full texts across ML, Vision, Security, SE/PL, Systems, HCI, Physics | Per-paper arXiv license recorded in manifest | Only CC BY / CC0 papers; non-CC papers analysis only |",
        "",
        "## Selection method",
        "",
        "- **Years:** strictly 2010 to 2019.",
        "- **Venues:** top-tier venues across eight disciplinary groups plus NSF grant abstracts.",
        "- **Institutions & region:** filtered via OpenAlex institution country codes (never inferred from author names). Accepted if both first and last authors, or at least half of affiliated authors, are at institutions in English-speaking countries (`US, GB, IE, CA, AU, NZ` -> `english`) or Europe (`EU-27, CH, NO` -> `europe`). Ranked by `cited_by_count` within each venue group.",
        "- **Exclusions:** post-2019 and pre-2010 works; workshops, demos, posters, tutorials, errata, editorials, shared tasks; all 16 benchmark papers in `eval/human/SOURCES.md` (Rule 5); texts under 60 words or dominated by equations/lists.",
        "",
        "## Counts",
        "",
        f"- **Total documents:** {len(records):,}",
        f"- **Full papers with sections:** {ft_total:,} ({licensed_fulltexts:,} CC BY/CC0 eligible for shipped bank)",
        f"- **Bank-eligible abstracts (arXiv CC0, CC BY, or US-PD):** {licensed_abstracts:,}",
        f"- **Total cached words:** {total_words:,}",
        "",
        "### By group",
        "",
        "| Group | Abstracts | Full papers |",
        "|---|---|---|",
    ]
    for grp in sorted(by_group):
        readme_lines.append(f"| {grp} | {by_group[grp]:,} | {ft_by_group[grp]:,} |")

    readme_lines += [
        "",
        "### By region",
        "",
        "| Region | Count |",
        "|---|---|",
    ]
    for reg, cnt in sorted(by_region.items()):
        readme_lines.append(f"| {reg} | {cnt:,} |")

    readme_lines += [
        "",
        "### By year",
        "",
        "| Year | Count |",
        "|---|---|",
    ]
    for yr in sorted(by_year):
        readme_lines.append(f"| {yr} | {by_year[yr]:,} |")

    readme_lines += [
        "",
        "## Known gaps",
        "",
        "- ECCV papers in OpenAlex sit under LNCS (`S106296714`) rather than a dedicated ECCV source, so `nlp_vision` vision coverage comes from CVPR and ICCV.",
        "- Open-access full texts are naturally denser in NLP (ACL Anthology CC BY), life sciences (eLife, PLOS), and ML/Physics (arXiv/ar5iv) than in HCI, Security, and Systems/Data, where fewer 2010–2019 papers carry arXiv preprints or CC BY full-text licenses.",
        "- Full-text section parsers skip equations, tables, and captions and cap each section at 850–900 words to keep prose clean and balanced across sections.",
        "",
    ]

    with open(os.path.join(CORPUS_DIR, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(readme_lines))
    print(f"[finalize] wrote manifest.csv ({len(records):,} rows, {ft_total:,} full papers, {licensed_fulltexts:,} CC-BY/CC0 full papers, {licensed_abstracts:,} licensed abstracts) and README.md")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument(
        "--stage",
        choices=["all", "openalex", "openalex-lifemed", "openalex-acl", "nsf", "arxiv-meta", "fulltext-acl", "fulltext-epmc", "fulltext-ar5iv", "finalize"],
        default="all",
    )
    args = ap.parse_args()
    stages = {
        "openalex": stage_openalex,
        "openalex-lifemed": stage_openalex_lifemed_ccby,
        "openalex-acl": stage_openalex_acl,
        "nsf": stage_nsf,
        "arxiv-meta": stage_arxiv_meta,
        "fulltext-acl": stage_fulltext_acl,
        "fulltext-epmc": stage_fulltext_epmc,
        "fulltext-ar5iv": stage_fulltext_ar5iv,
        "finalize": stage_finalize,
    }
    order = ["openalex", "openalex-lifemed", "openalex-acl", "nsf", "arxiv-meta", "fulltext-acl", "fulltext-epmc", "fulltext-ar5iv", "finalize"]
    if args.stage == "all":
        for name in order:
            stages[name]()
    else:
        stages[args.stage]()


if __name__ == "__main__":
    main()
