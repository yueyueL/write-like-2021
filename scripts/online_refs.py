#!/usr/bin/env python3
"""Fetch abstracts of papers published before a cutoff year from open scholarly indexes. Standard library only.

exemplars.py --online uses this module to add online reference sentences after the bank's. It sends only the
words it is given: exemplars.py picks at most eight topic words that already occur in the bank, never numbers,
never the draft sentence. Nothing is sent unless --online is used.

Sources:
  crossref   Crossref metadata search (no key). Abstracts deposited by publishers; all fields.
  europepmc  Europe PMC (no key). Biomedicine and life sciences; can be slow.
  arxiv      arXiv API (no key). Rate-limited at times; papers revised after the cutoff are skipped,
             because their abstract may be newer than the cutoff.
  openalex   OpenAlex (set OPENALEX_API_KEY for reliable access; anonymous searches may be rate-limited).
  semanticscholar  Semantic Scholar, searched only when S2_API_KEY is set (free key; searches abstracts too).

Results are cached for a day in the system temp folder, so a repeated search is instant.

Usage (for testing; normal use goes through exemplars.py --online):
  python3 scripts/online_refs.py --field security android apps permissions
"""
import argparse
import hashlib
import html
import json
import os
import re
import socket
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

USER_AGENT = "write-like-2021 (+https://github.com/yueyueL/write-like-2021)"
ALL_SOURCES = ["crossref", "europepmc", "arxiv", "openalex"]
SOURCES_BY_FIELD = {
    "life_med": ["europepmc", "crossref", "openalex"],
    "phys_soc": ["crossref", "arxiv", "openalex", "europepmc"],
    "grant": ["crossref", "openalex"],
}
DEFAULT_SOURCES = ["crossref", "arxiv", "openalex"]
# Sources that join words with AND get fewer words, so a search still finds papers.
WORDS_PER_SOURCE = {"crossref": 6, "openalex": 6, "semanticscholar": 6, "europepmc": 4, "arxiv": 3}
CACHE_DIR = os.path.join(tempfile.gettempdir(), "write-like-2021-online")
CACHE_TTL = 24 * 3600
DOWN_TTL = 600  # a source that failed is skipped for 10 minutes, so later searches do not wait for it

TAG_RE = re.compile(r"<[^>]+>")
SPACE_RE = re.compile(r"\s+")
LEAD_RE = re.compile(r"^(?:abstract|summary)\s*[:.]?\s+", re.I)
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV = "{http://arxiv.org/schemas/atom}"


def clean(text):
    text = TAG_RE.sub(" ", text or "")
    text = html.unescape(text)
    text = SPACE_RE.sub(" ", text).strip()
    return LEAD_RE.sub("", text)


def _get(url, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def _paper(origin, title, abstract, year, venue, ident, url):
    return {"origin": origin, "title": clean(title), "abstract": clean(abstract), "year": int(year),
            "venue": clean(venue), "id": ident, "url": url}


def crossref(words, before, timeout, limit):
    params = urllib.parse.urlencode({
        "query.bibliographic": " ".join(words),
        "filter": f"until-pub-date:{before - 1}-12-31,has-abstract:true,"
                  "type:journal-article,type:proceedings-article,type:posted-content",
        "rows": limit,
        "select": "DOI,title,abstract,issued,container-title",
    })
    data = json.loads(_get("https://api.crossref.org/works?" + params, timeout))
    out = []
    for it in data.get("message", {}).get("items", []):
        parts = (it.get("issued") or {}).get("date-parts") or [[None]]
        year = parts[0][0] if parts and parts[0] else None
        doi = it.get("DOI", "")
        if not year or year >= before or not doi:
            continue
        out.append(_paper("crossref", (it.get("title") or [""])[0], it.get("abstract", ""), year,
                          (it.get("container-title") or [""])[0], f"doi:{doi}", f"https://doi.org/{doi}"))
    return out


def europepmc(words, before, timeout, limit):
    query = f"({' '.join(words)}) AND PUB_YEAR:[1800 TO {before - 1}] AND HAS_ABSTRACT:y"
    params = urllib.parse.urlencode({"query": query, "resultType": "core", "format": "json", "pageSize": limit})
    data = json.loads(_get("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + params, timeout))
    out = []
    for it in data.get("resultList", {}).get("result", []):
        year = int(it.get("pubYear") or 0)
        if not year or year >= before:
            continue
        if it.get("doi"):
            ident, url = "doi:" + it["doi"], "https://doi.org/" + it["doi"]
        elif it.get("pmid"):
            ident, url = "PMID:" + it["pmid"], "https://europepmc.org/article/MED/" + it["pmid"]
        else:
            continue
        venue = ((it.get("journalInfo") or {}).get("journal") or {}).get("title", "")
        out.append(_paper("europepmc", it.get("title", ""), it.get("abstractText", ""), year, venue, ident, url))
    return out


def arxiv(words, before, timeout, limit):
    terms = " AND ".join(f"abs:{w}" for w in words)
    query = f"{terms} AND submittedDate:[199101010000 TO {before - 1}12312359]"
    params = urllib.parse.urlencode({"search_query": query, "max_results": limit, "sortBy": "relevance"})
    root = ET.fromstring(_get("https://export.arxiv.org/api/query?" + params, timeout))
    out = []
    for e in root.findall(ATOM + "entry"):
        published = (e.findtext(ATOM + "published") or "")[:4]
        updated = (e.findtext(ATOM + "updated") or "")[:4]
        if not published.isdigit() or int(published) >= before:
            continue
        if updated.isdigit() and int(updated) >= before:
            continue  # revised after the cutoff: the abstract we get is the newest version
        aid = re.sub(r"v\d+$", "", (e.findtext(ATOM + "id") or "").rsplit("/abs/", 1)[-1])
        venue = e.findtext(ARXIV + "journal_ref") or "arXiv"
        out.append(_paper("arxiv", e.findtext(ATOM + "title"), e.findtext(ATOM + "summary"), published, venue,
                          f"arXiv:{aid}", f"https://arxiv.org/abs/{aid}"))
    return out


def openalex(words, before, timeout, limit):
    params = {
        "search": " ".join(words),
        "filter": f"publication_year:<{before},has_abstract:true",
        "per-page": limit,
        "select": "id,doi,display_name,publication_year,primary_location,abstract_inverted_index",
    }
    if os.environ.get("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    data = json.loads(_get("https://api.openalex.org/works?" + urllib.parse.urlencode(params), timeout))
    out = []
    for it in data.get("results", []):
        year = it.get("publication_year")
        if not year or year >= before:
            continue
        positions = {}
        for word, idxs in (it.get("abstract_inverted_index") or {}).items():
            for i in idxs:
                positions[i] = word
        abstract = " ".join(positions[i] for i in sorted(positions))
        doi = (it.get("doi") or "").replace("https://doi.org/", "")
        ident = f"doi:{doi}" if doi else it.get("id", "")
        url = f"https://doi.org/{doi}" if doi else it.get("id", "")
        venue = ((it.get("primary_location") or {}).get("source") or {}).get("display_name", "")
        out.append(_paper("openalex", it.get("display_name", ""), abstract, year, venue, ident, url))
    return out


def semanticscholar(words, before, timeout, limit):
    params = urllib.parse.urlencode({"query": " ".join(words), "year": f"-{before - 1}", "limit": limit,
                                     "fields": "title,abstract,year,venue,externalIds"})
    req = urllib.request.Request("https://api.semanticscholar.org/graph/v1/paper/search?" + params,
                                 headers={"User-Agent": USER_AGENT, "x-api-key": os.environ.get("S2_API_KEY", "")})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8", "replace"))
    out = []
    for it in data.get("data") or []:
        year = it.get("year")
        if not year or year >= before or not it.get("abstract"):
            continue
        ext = it.get("externalIds") or {}
        if ext.get("DOI"):
            ident, url = "doi:" + ext["DOI"], "https://doi.org/" + ext["DOI"]
        elif ext.get("ArXiv"):
            ident, url = "arXiv:" + ext["ArXiv"], "https://arxiv.org/abs/" + ext["ArXiv"]
        else:
            ident, url = "S2:" + it["paperId"], "https://www.semanticscholar.org/paper/" + it["paperId"]
        out.append(_paper("semanticscholar", it.get("title", ""), it["abstract"], year, it.get("venue", ""), ident, url))
    return out


FETCHERS = {"crossref": crossref, "europepmc": europepmc, "arxiv": arxiv, "openalex": openalex,
            "semanticscholar": semanticscholar}


def pick_sources(field=None, sources=None):
    if sources:
        return [s for s in sources if s in FETCHERS]
    names = list(SOURCES_BY_FIELD.get(field) or (DEFAULT_SOURCES if field else ALL_SOURCES))
    if os.environ.get("S2_API_KEY"):
        names.append("semanticscholar")
    return names


def _reason(exc):
    if isinstance(exc, urllib.error.HTTPError):
        return "rate-limited (HTTP 429)" if exc.code == 429 else f"HTTP {exc.code}"
    if isinstance(exc, (TimeoutError, socket.timeout)) or "timed out" in str(exc):
        return "timed out"
    if isinstance(exc, urllib.error.URLError):
        return f"unreachable ({exc.reason})"
    return type(exc).__name__


def _cache_path(key):
    return os.path.join(CACHE_DIR, hashlib.sha256(key.encode("utf-8")).hexdigest()[:32] + ".json")


def _cache_get(key):
    path = _cache_path(key)
    try:
        if time.time() - os.path.getmtime(path) < CACHE_TTL:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
    except (OSError, ValueError):
        pass
    return None


def _cache_put(key, papers):
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        with open(_cache_path(key), "w", encoding="utf-8") as fh:
            json.dump(papers, fh)
    except OSError:
        pass


class SourceDown(Exception):
    """The source failed within the last DOWN_TTL seconds."""


def _down_path(name):
    return os.path.join(CACHE_DIR, f"{name}.down")


def _is_down(name):
    try:
        return time.time() - os.path.getmtime(_down_path(name)) < DOWN_TTL
    except OSError:
        return False


def _mark_down(name):
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        with open(_down_path(name), "w", encoding="utf-8") as fh:
            fh.write(str(int(time.time())))
    except OSError:
        pass


def fetch_papers(words, before=2022, field=None, sources=None, timeout=15.0, limit=30, use_cache=True):
    """Search each source with its share of `words`, in parallel. Returns (papers, notes).

    `words` should be ordered most topical first. Papers published in or after `before` are dropped.
    A source that fails (no network, timeout, rate limit) adds a note and is skipped for DOWN_TTL seconds.
    """
    names = pick_sources(field, sources)
    if not words:
        return [], ["no topic words to send"]

    def run(name):
        sent = words[:WORDS_PER_SOURCE.get(name, 6)]
        key = json.dumps([name, sent, before, limit])
        if use_cache:
            hit = _cache_get(key)
            if hit is not None:
                return hit, True
            if _is_down(name):
                raise SourceDown()
        got = FETCHERS[name](sent, before, timeout, limit)
        if use_cache:
            _cache_put(key, got)
        return got, False

    papers, notes = [], []
    with ThreadPoolExecutor(max_workers=len(names)) as pool:
        futures = [(name, pool.submit(run, name)) for name in names]
        for name, fut in futures:
            try:
                got, cached = fut.result(timeout=timeout + 10)
                papers.extend(got)
                notes.append(f"{name} {len(got)}" + (" (cached)" if cached else ""))
            except SourceDown:
                notes.append(f"{name} skipped (failed in the last {DOWN_TTL // 60} minutes)")
            except Exception as exc:  # network errors, timeouts, rate limits, bad responses
                notes.append(f"{name} {_reason(exc)}")
                _mark_down(name)

    seen, unique = set(), []
    for p in papers:
        title_key = re.sub(r"[^a-z0-9]", "", p["title"].lower())[:80]
        if not p["abstract"] or p["id"] in seen or (title_key and title_key in seen):
            continue
        seen.update({p["id"], title_key})
        unique.append(p)
    return unique, notes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="+", help="topic words to send, most topical first")
    ap.add_argument("--before", type=int, default=2022, help="keep papers published before this year (default 2022)")
    ap.add_argument("--field", help="field, to pick sources (life_med uses Europe PMC first)")
    ap.add_argument("--sources", help="comma-separated: " + ",".join(FETCHERS))
    ap.add_argument("--timeout", type=float, default=15.0, help="seconds per source (default 15)")
    ap.add_argument("--no-cache", action="store_true", help="always ask the sources again")
    args = ap.parse_args(argv)
    sources = args.sources.split(",") if args.sources else None
    papers, notes = fetch_papers([w.lower() for w in args.words], args.before, args.field, sources,
                                 args.timeout, use_cache=not args.no_cache)
    print("sources: " + "; ".join(notes))
    for p in papers:
        print(f"- [{p['origin']}] {p['year']} {p['id']} | {p['title'][:90]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
