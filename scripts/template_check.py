#!/usr/bin/env python3
"""Check model-mode rewrites that fill pre-2020 sentence templates.

For each output sentence paired with its pre-2020 model sentence in a TSV file, reports:
  - model source and license (checks <= 1 model per source paper and no reused model)
  - exact 3-way share of output words: from_model (in-order generic/function scaffold),
    from_draft (draft information words filling slots), and added (words outside both)
  - any non-generic model word kept (must be 0)
  - words added outside the template slots
  - exemplars.py --check (Rule 7) result on each sentence and the whole text
  - whole-text fidelity (numbers, citations, cross-references kept against the draft),
    tell index, rhythm, and em-dash check

Usage:
  python3 scripts/template_check.py revised.md --original draft.md --models models.tsv [--json] [--strict]

models.tsv is tab-separated with at least the columns output_sentence, model_text, and model_source
(optional: model_license, and fallback=yes for a sentence written plainly without a model).
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import scan  # noqa: E402
import exemplars  # noqa: E402

WORD_TOK_RE = re.compile(
    r"e\.g\.|i\.e\.|\d+(?:[.,]\d+)*%?|[A-Za-z0-9\u00C0-\u024F]+(?:[-'][A-Za-z0-9\u00C0-\u024F]+)*%?"
)

# Inflection / agreement equivalence groups for generic & function words
_EQUIV_GROUPS = [
    {"a", "an", "the"},
    {"be", "am", "is", "are", "was", "were", "been", "being"},
    {"have", "has", "had", "having"},
    {"do", "does", "did", "doing", "done"},
    {"use", "uses", "used", "using"},
    {"aim", "aims", "aimed", "aiming"},
    {"add", "adds", "added", "adding"},
    {"this", "these"},
    {"that", "those"},
    {"it", "its", "they", "their", "them"},
    {"we", "our", "us", "i", "my", "me"},
    {"can", "could"},
    {"may", "might"},
    {"will", "would"},
    {"find", "finds", "found", "finding"},
    {"show", "shows", "showed", "shown", "showing"},
    {"make", "makes", "made", "making"},
    {"take", "takes", "took", "taken", "taking"},
    {"give", "gives", "gave", "given", "giving"},
    {"lead", "leads", "led", "leading"},
    {"hold", "holds", "held", "holding"},
    {"build", "builds", "built", "building"},
    {"keep", "keeps", "kept", "keeping"},
    {"run", "runs", "ran", "running"},
    {"set", "sets", "setting"},
    {"see", "sees", "saw", "seen", "seeing"},
    {"become", "becomes", "became", "becoming"},
    {"begin", "begins", "began", "begun", "beginning"},
    {"grow", "grows", "grew", "grown", "growing"},
    {"write", "writes", "wrote", "written", "writing"},
    {"draw", "draws", "drew", "drawn", "drawing"},
    {"know", "knows", "knew", "known", "knowing"},
    {"choose", "chooses", "chose", "chosen", "choosing"},
    {"arise", "arises", "arose", "arisen", "arising"},
    {"fall", "falls", "fell", "fallen", "falling"},
    {"understand", "understands", "understood", "understanding"},
    {"overcome", "overcomes", "overcame", "overcoming"},
    {"bring", "brings", "brought", "bringing"},
    {"come", "comes", "came", "coming"},
    {"go", "goes", "went", "gone", "going"},
    {"leave", "leaves", "left", "leaving"},
    {"mean", "means", "meant", "meaning"},
    {"meet", "meets", "met", "meeting"},
    {"send", "sends", "sent", "sending"},
    {"spend", "spends", "spent", "spending"},
    {"stand", "stands", "stood", "standing"},
    {"tell", "tells", "told", "telling"},
    {"think", "thinks", "thought", "thinking"},
    {"teach", "teaches", "taught", "teaching"},
    {"seek", "seeks", "sought", "seeking"},
    {"break", "breaks", "broke", "broken", "breaking"},
    {"drive", "drives", "drove", "driven", "driving"},
    {"rise", "rises", "rose", "risen", "rising"},
    {"lose", "loses", "lost", "losing"},
    {"get", "gets", "got", "gotten", "getting"},
    {"hide", "hides", "hid", "hidden", "hiding"},
]
_WORD_TO_GROUP = {}
for gi, grp in enumerate(_EQUIV_GROUPS):
    for w in grp:
        _WORD_TO_GROUP[w] = gi


def simple_stem(w):
    w = w.lower().strip("'")
    if w.endswith("'s"):
        w = w[:-2]
    if len(w) <= 3:
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("ied") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("ing") and len(w) > 5:
        base = w[:-3]
        if len(base) >= 2 and base[-1] == base[-2]:
            base = base[:-1]
        return base
    if w.endswith("ed") and len(w) > 4:
        base = w[:-2]
        if len(base) >= 2 and base[-1] == base[-2]:
            base = base[:-1]
        return base
    if w.endswith("es") and len(w) > 4 and (w[-3] in "sxz" or w.endswith(("ches", "shes"))):
        return w[:-2]
    if w.endswith("s") and not w.endswith(("ss", "us", "is")) and len(w) > 3:
        return w[:-1]
    return w


def words_equiv(a, b):
    al, bl = a.lower(), b.lower()
    if al == bl:
        return True
    ga, gb = _WORD_TO_GROUP.get(al), _WORD_TO_GROUP.get(bl)
    if ga is not None and ga == gb:
        return True
    # Regular inflection of same base (e.g. propose/proposed, method/methods, study/studies, enable/enables)
    sa, sb = simple_stem(al), simple_stem(bl)
    if len(sa) >= 3 and sa == sb:
        return True
    # Handle silent-e drop (e.g., propose -> propos vs proposed -> propos; require -> requir vs requires -> requir)
    if len(sa) >= 3 and len(sb) >= 3 and (sa.rstrip("e") == sb.rstrip("e")):
        return True
    return False


def tokenize_words(text):
    return WORD_TOK_RE.findall(text or "")


def lcs_align_indices(out_toks, mod_generic_toks):
    """Return set of indices in out_toks aligned in order to mod_generic_toks via LCS."""
    n, m = len(out_toks), len(mod_generic_toks)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        oi = out_toks[i]
        for j in range(m - 1, -1, -1):
            if words_equiv(oi, mod_generic_toks[j]):
                dp[i][j] = 1 + dp[i + 1][j + 1]
            else:
                dp[i][j] = dp[i + 1][j] if dp[i + 1][j] >= dp[i][j + 1] else dp[i][j + 1]
    matched_out = set()
    matched_mod = set()
    i = j = 0
    while i < n and j < m:
        if words_equiv(out_toks[i], mod_generic_toks[j]) and dp[i][j] == 1 + dp[i + 1][j + 1]:
            matched_out.add(i)
            matched_mod.add(j)
            i += 1
            j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            i += 1
        else:
            j += 1
    return matched_out, matched_mod


def build_draft_vocab(draft_text):
    """Build exact lowercase tokens and stems from the original draft."""
    toks = tokenize_words(draft_text)
    exact = set()
    stems = set()
    for t in toks:
        tl = t.lower()
        exact.add(tl)
        stems.add(simple_stem(tl).rstrip("e"))
        # Also split hyphenated draft terms (e.g. "AI-assisted" -> "ai", "assisted")
        if "-" in tl:
            for part in tl.split("-"):
                if part:
                    exact.add(part)
                    stems.add(simple_stem(part).rstrip("e"))
    return exact, stems


def token_in_draft(tok, draft_exact, draft_stems):
    tl = tok.lower()
    if tl in draft_exact:
        return True
    if tl.endswith("'s") and tl[:-2] in draft_exact:
        return True
    if any(c.isdigit() for c in tl):
        # Match bare numeric values
        num = re.sub(r"[^0-9.]", "", tl)
        if num and any(re.sub(r"[^0-9.]", "", d) == num for d in draft_exact if any(c.isdigit() for c in d)):
            return True
    st = simple_stem(tl).rstrip("e")
    if len(st) >= 3 and st in draft_stems:
        return True
    if "-" in tl:
        parts = [p for p in tl.split("-") if p]
        if parts and all(token_in_draft(p, draft_exact, draft_stems) for p in parts):
            return True
    return False


def extract_model_generic_and_nongeneric(model_text, gwords):
    """Split a model sentence into its ordered generic/function words and its non-generic word set."""
    tinfo = exemplars.templatize_sentence(model_text, gwords)
    # Extract ordered kept words directly from template (excluding slot placeholders)
    SLOT_TOKENS = {"[N]", "[V]", "[ADJ]", "[NUM]", "[NAME]"}
    gen_seq = []
    for tok in re.findall(r"\[(?:N|V|ADJ|NUM|NAME)\]|e\.g\.|i\.e\.|[A-Za-z0-9\u00C0-\u024F]+(?:[-'][A-Za-z0-9\u00C0-\u024F]+)*%?", tinfo["template"]):
        if tok in SLOT_TOKENS:
            continue
        gen_seq.append(tok.lower())

    # All non-generic tokens from the original model sentence (including author names inside citations!)
    ng_exact = set()
    ng_stems = set()
    ng_acronyms = set()
    for tok, _slot in tinfo["non_generic_words"]:
        tl = tok.lower()
        tl = tl[:-2] if tl.endswith("'s") else tl
        if tl in gwords:
            if len(tok) >= 2 and tok.isupper():
                ng_acronyms.add(tok)
            continue
        ng_exact.add(tl)
        st = simple_stem(tl).rstrip("e")
        if len(st) >= 4:
            ng_stems.add(st)
        if "-" in tl:
            for part in tl.split("-"):
                if part and part not in gwords and len(part) >= 3:
                    ng_exact.add(part)
                    pst = simple_stem(part).rstrip("e")
                    if len(pst) >= 4:
                        ng_stems.add(pst)
    # Also collect any proper-noun citation authors from the model text
    for m in re.finditer(r"\b([A-Z][a-z]{2,})\s+(?:et\s+al\.|and\s+[A-Z])", model_text):
        nm = m.group(1).lower()
        if nm not in gwords:
            ng_exact.add(nm)
    return tinfo, gen_seq, ng_exact, ng_stems, ng_acronyms


def check_document(output_path, original_path, models_tsv_path, bank=None, frames=None, gwords=None):
    if bank is None:
        bank = exemplars.load_bank()
    if frames is None:
        frames = exemplars.load_generic_frames()
    if gwords is None:
        gwords = exemplars.load_generic_words()

    out_raw = open(output_path, encoding="utf-8").read()
    orig_raw = open(original_path, encoding="utf-8").read()
    draft_exact, draft_stems = build_draft_vocab(orig_raw)

    rows = list(csv.DictReader(open(models_tsv_path, encoding="utf-8"), delimiter="\t"))

    # Verify TSV sentences match actual output sentences in output_path
    out_paras = [p for p in scan.split_paragraphs(scan.prepare(out_raw, "md")) if not p["heading"]]
    actual_sents = []
    for p in out_paras:
        for s in scan.split_sentences(p["text"]):
            if scan.words(s):
                actual_sents.append(s.strip())

    # Whole-text checks
    scan_res = scan.scan_text(scan.prepare(out_raw, "md"), "md", raw=out_raw)
    fid = scan.fidelity(orig_raw, "md", out_raw, "md")
    whole_rule7 = exemplars.check_text_against_bank(out_raw, bank, frames, min_run=6)
    em_dashes = out_raw.count("\u2014")
    add_markers = len(re.findall(r"\[\[ADD:[^\]]*\]\]", out_raw))

    # Source paper and model uniqueness
    source_counts = Counter()
    model_counts = Counter()
    for r in rows:
        if r.get("fallback", "no").lower() != "yes" and r["model_source"] != "PLAIN_FALLBACK":
            source_counts[r["model_source"]] += 1
            model_counts[r["model_text"].strip().lower()] += 1
    dup_sources = {s: c for s, c in source_counts.items() if c > 1}
    dup_models = {m: c for m, c in model_counts.items() if c > 1}

    sent_reports = []
    tot_words_all = 0
    tot_from_model = 0
    tot_from_draft = 0
    tot_added = 0
    tot_ng_kept = 0
    tot_fallback = 0
    tot_sent_rule7 = 0

    for r in rows:
        sid = r["sent_idx"]
        osent = r["output_sentence"].strip()
        msrc = r["model_source"].strip()
        mlic = r.get("model_license", "-").strip()
        mtext = r["model_text"].strip()
        is_fb = r.get("fallback", "no").strip().lower() == "yes" or msrc == "PLAIN_FALLBACK"

        otoks = tokenize_words(osent)
        n_tok = len(otoks)
        s_rule7 = exemplars.check_text_against_bank(osent, bank, frames, min_run=6)
        tot_sent_rule7 += len(s_rule7)

        if is_fb:
            tot_fallback += 1
            in_d = [t for t in otoks if token_in_draft(t, draft_exact, draft_stems)]
            added_w = [t for t in otoks if not token_in_draft(t, draft_exact, draft_stems)]
            n_mod = 0
            n_dr = len(in_d)
            n_add = len(added_w)
            ng_kept = []
            extra_generic = []
            scaffold_ret = 0.0
        else:
            tinfo, gen_seq, ng_exact, ng_stems, ng_acronyms = extract_model_generic_and_nongeneric(mtext, gwords)
            matched_out, matched_mod = lcs_align_indices(otoks, gen_seq)

            # Check non-generic model words kept in output (MUST BE 0)
            ng_kept = []
            for tok in otoks:
                if tok in ng_acronyms:
                    ng_kept.append(tok)
                    continue
                tl = tok.lower()
                tl_base = tl[:-2] if tl.endswith("'s") else tl
                if tl_base in gwords and not (len(tok) >= 2 and tok.isupper()):
                    continue
                if tl_base in ng_exact:
                    ng_kept.append(tok)
                    continue
                st = simple_stem(tl_base).rstrip("e")
                if len(st) >= 4 and st in ng_stems:
                    ng_kept.append(tok)

            n_mod = len(matched_out)
            n_dr = 0
            added_w = []
            extra_generic = []
            for idx, tok in enumerate(otoks):
                if idx in matched_out:
                    continue
                if token_in_draft(tok, draft_exact, draft_stems):
                    n_dr += 1
                else:
                    added_w.append(tok)
                    if tok.lower() in gwords:
                        extra_generic.append(tok)
            n_add = len(added_w)
            scaffold_ret = round(len(matched_mod) / max(len(gen_seq), 1), 3)

        tot_words_all += n_tok
        tot_from_model += n_mod
        tot_from_draft += n_dr
        tot_added += n_add
        tot_ng_kept += len(ng_kept)

        sent_reports.append({
            "sent_idx": sid,
            "fallback": is_fb,
            "model_source": msrc,
            "model_license": mlic,
            "words": n_tok,
            "from_model": n_mod,
            "from_draft": n_dr,
            "added": n_add,
            "share_from_model": round(n_mod / n_tok, 3) if n_tok else 0.0,
            "share_from_draft": round(n_dr / n_tok, 3) if n_tok else 0.0,
            "share_added": round(n_add / n_tok, 3) if n_tok else 0.0,
            "scaffold_retention": scaffold_ret,
            "non_generic_model_kept": ng_kept,
            "words_added_outside_slots": added_w,
            "rule7_violations": [v["shared_run"] for v in s_rule7],
            "output_sentence": osent,
        })

    # Also check unweighted sentence-mean shares (matching how people read per-sentence tables)
    non_empty = [s for s in sent_reports if s["words"] > 0]
    mean_share_model = round(sum(s["share_from_model"] for s in non_empty) / max(len(non_empty), 1), 3)
    mean_share_draft = round(sum(s["share_from_draft"] for s in non_empty) / max(len(non_empty), 1), 3)
    mean_share_added = round(sum(s["share_added"] for s in non_empty) / max(len(non_empty), 1), 3)
    non_fb = [s for s in non_empty if not s["fallback"]]
    mean_scaf = round(sum(s["scaffold_retention"] for s in non_fb) / max(len(non_fb), 1), 3)

    # Check sentence alignment between file and TSV
    tsv_joined = " ".join(r["output_sentence"].strip() for r in rows)
    file_joined = " ".join(actual_sents)
    tsv_matches_file = (re.sub(r"\s+", " ", tsv_joined) == re.sub(r"\s+", " ", file_joined))

    return {
        "output": output_path,
        "original": original_path,
        "models_tsv": models_tsv_path,
        "tsv_matches_file": tsv_matches_file,
        "sentences_in_tsv": len(rows),
        "sentences_in_file": len(actual_sents),
        "fallback_sentences": tot_fallback,
        "duplicate_sources": dup_sources,
        "duplicate_models": list(dup_models.keys()),
        "non_generic_model_kept_total": tot_ng_kept,
        "em_dashes": em_dashes,
        "add_markers": add_markers,
        "whole_rule7_violations": whole_rule7,
        "sentence_rule7_violations": tot_sent_rule7,
        "word_totals": {
            "total": tot_words_all,
            "from_model": tot_from_model,
            "from_draft": tot_from_draft,
            "added": tot_added,
            "share_from_model": round(tot_from_model / max(tot_words_all, 1), 3),
            "share_from_draft": round(tot_from_draft / max(tot_words_all, 1), 3),
            "share_added": round(tot_added / max(tot_words_all, 1), 3),
        },
        "sentence_mean_shares": {
            "from_model": mean_share_model,
            "from_draft": mean_share_draft,
            "added": mean_share_added,
            "scaffold_retention": mean_scaf,
        },
        "fidelity": {
            "numbers": fid["numbers"],
            "citations": fid["citations"],
            "references": fid["references"],
            "shared_4grams": fid["shared_4grams"],
            "length_ratio": fid["length_ratio"],
        },
        "scan": {
            "tell_index": scan_res["tell_index"],
            "mean_sentence": scan_res["stats"].get("mean_sentence", 0),
            "sd_sentence": scan_res["stats"].get("sd_sentence", 0),
            "flat_runs": scan_res["rhythm"]["flat_runs_total"],
            "rhythm": [p["sequence"] for p in scan_res["rhythm"]["paragraphs"]],
            "clauses": scan_res["clauses"],
        },
        "sentences": sent_reports,
    }


def print_report(rep):
    print(f"== Template check: {rep['output']}")
    wt = rep["word_totals"]
    sm = rep["sentence_mean_shares"]
    fid = rep["fidelity"]
    sc = rep["scan"]
    print(f"  TSV matches file: {rep['tsv_matches_file']} ({rep['sentences_in_tsv']} TSV vs {rep['sentences_in_file']} file)   fallbacks: {rep['fallback_sentences']}")
    print(f"  Word share (token-weighted): from_model {wt['share_from_model']*100:.1f}% ({wt['from_model']}), from_draft {wt['share_from_draft']*100:.1f}% ({wt['from_draft']}), added {wt['share_added']*100:.1f}% ({wt['added']}) [total {wt['total']}w]")
    print(f"  Word share (sentence-mean):  from_model {sm['from_model']*100:.1f}%, from_draft {sm['from_draft']*100:.1f}%, added {sm['added']*100:.1f}%   scaffold_kept {sm['scaffold_retention']*100:.1f}%")
    print(f"  Non-generic model words kept: {rep['non_generic_model_kept_total']} (must be 0)")
    print(f"  Source paper duplicates: {len(rep['duplicate_sources'])}   Model duplicates: {len(rep['duplicate_models'])}   Em dashes: {rep['em_dashes']}")
    print(f"  exemplars.py --check (Rule 7): {len(rep['whole_rule7_violations'])} violation(s)")
    for v in rep["whole_rule7_violations"]:
        print(f"    RULE7 VIOL: \"{v['shared_run']}\" (from {v['bank_source']})")
    print(f"  Fidelity vs draft: numbers {fid['numbers']['kept']}/{fid['numbers']['original']} (missing {fid['numbers']['missing']}), citations {fid['citations']['kept']}/{fid['citations']['original']} (missing {fid['citations']['missing']}), refs {fid['references']['kept']}/{fid['references']['original']} (missing {fid['references']['missing']}), shared 4-grams {fid['shared_4grams']:.2f}")
    print(f"  Scan: tell index {sc['tell_index']}/100, mean {sc['mean_sentence']}w (sd {sc['sd_sentence']}w), flat 3-runs {sc['flat_runs']}, rhythm {sc['rhythm']}, articles {sc['clauses']['articles_per_1k']}/1k, passive {sc['clauses']['passive_per_100s']}/100s")
    print("  Per-sentence breakdown:")
    for s in rep["sentences"]:
        fb_tag = " [FALLBACK]" if s["fallback"] else ""
        ng_str = f" NG_KEPT={s['non_generic_model_kept']}" if s["non_generic_model_kept"] else " NG=0"
        r7_str = f" RULE7={s['rule7_violations']}" if s["rule7_violations"] else " R7=OK"
        add_str = ", ".join(s["words_added_outside_slots"][:10]) if s["words_added_outside_slots"] else "none"
        print(f"    {s['sent_idx']:6s} | model {s['share_from_model']*100:4.0f}% | scaf {s['scaffold_retention']*100:4.0f}% | draft {s['share_from_draft']*100:4.0f}% | add {s['share_added']*100:4.0f}% |{ng_str} |{r7_str} | {s['model_source']}{fb_tag}")
        if s["words_added_outside_slots"]:
            print(f"           added outside slots ({s['added']}): {add_str}")


def has_hard_failures(rep):
    return (
        not rep["tsv_matches_file"]
        or rep["non_generic_model_kept_total"] > 0
        or len(rep["duplicate_sources"]) > 0
        or len(rep["duplicate_models"]) > 0
        or rep["em_dashes"] > 0
        or rep["add_markers"] > 0
        or len(rep["whole_rule7_violations"]) > 0
        or bool(rep["fidelity"]["numbers"]["missing"])
        or bool(rep["fidelity"]["citations"]["missing"])
        or bool(rep["fidelity"]["references"]["missing"])
    )


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("output", help="rewritten output .md file")
    ap.add_argument("--original", required=True, help="original AI draft .md file")
    ap.add_argument("--models", required=True, help="per-sentence model provenance .tsv file")
    ap.add_argument("--json", action="store_true", help="print JSON output")
    ap.add_argument("--strict", action="store_true", help="exit 1 on any hard violation")
    args = ap.parse_args(argv)

    rep = check_document(args.output, args.original, args.models)
    if args.json:
        print(json.dumps(rep, indent=1))
    else:
        print_report(rep)
    if args.strict and has_hard_failures(rep):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
