# Voice profile template

A voice profile tells the writer how this author writes. Build it once from two to five pages of the author's own prose, ideally written before 2023 and in the same genre (a paper introduction for papers, a past funded proposal for proposals). Save it as `voice-profile.md` in the project, or paste it at the top of a chat or into a ChatGPT or Claude project's instructions.

Measure the numbers with:

```
python3 scripts/scan.py --profile my_2021_paper.tex my_2022_paper.tex
```

Then fill in the template. Describe habits in plain words; the writer needs to act on them.

---

```markdown
# Voice profile: [name], [field], built from [sources and years]

## Numbers
- Sentences: mean [..] words, sd [..]; [..]% have 10 words or fewer; [..]% have 35 or more
- Paragraphs: about [..] words
- Sentences opening with a connective: [..]%; most common: [however, thus, for example, ...]
- "we/our" per 1,000 words: [..]; "I/my": [..]; passives per 100 sentences: [..]
- Hedges per 1,000 words: [..] (usually: [may, suggests, likely]); boosters: [..]
- Per 1,000 words: semicolons [..], colons [..], parentheses [..], dashes [..]
- Citation style: [numeric "[12]" as noun / "Smith et al. [12] show" / author-year]

## Habits
- Opens sections with: [a concrete example / a definition / a claim about the field]
- Introduces prior work by: [name and verb: "Chen et al. show"; or "[12] proposes"]
- States contributions as: [numbered list / prose / research questions]
- Favorite verbs: [show, find, use, propose, ...]
- Avoids: [contractions, "I", rhetorical questions, ...]
- Quirks to keep: [uses "i.e." often; starts some sentences with "But"; British spelling; ...]

## Anchor paragraphs (verbatim, each under 150 words)
1. [an introduction paragraph]
2. [a results or method paragraph]
3. [a discussion or conclusion paragraph]
```

---

## How the profile is used

- In polish and rebuild, the profile overrides the default writing rules where they conflict. If the author uses dashes or semicolons, keep them at about the author's rate.
- The anchors show style, not content. The writer must not reuse their sentences or facts.
- For non-native writers, keep the profile's sentence patterns and plain vocabulary. Correct errors, but do not replace the author's plain words with fancier ones; that pushes the text toward model prose.
- Update the profile when the author's style changes or when they write in a new genre.
