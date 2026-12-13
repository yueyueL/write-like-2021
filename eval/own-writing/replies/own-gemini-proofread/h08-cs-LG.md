The emergence of real-time auctions in online advertising has drawn huge attention to modeling the market competition, i.e., bid landscape forecasting. The problem is formulated as forecasting the probability distribution of the market price for each ad auction. With the consideration of the censorship issue which is caused by the second-price auction mechanism, many researchers have devoted their efforts to bid landscape forecasting by incorporating survival analysis from the medical research field. However, most existing solutions mainly focus on either counting-based statistics of the segmented sample clusters, or learning a parameterized model based on some heuristic assumptions of distribution forms. Moreover, they do not consider the sequential patterns of the features over the price space. In order to capture more sophisticated yet flexible patterns at a fine-grained level of the data, we propose a Deep Landscape Forecasting (DLF) model which combines deep learning for probability distribution forecasting and survival analysis for censorship handling. Specifically, we utilize a recurrent neural network to flexibly model the conditional winning probability w.r.t. each bid price. Then we conduct the bid landscape forecasting through the probability chain rule with strict mathematical derivations. And, in an end-to-end manner, we optimize the model by minimizing two negative log-likelihood losses with comprehensive motivations. Without any specific assumption for the distribution form of the bid landscape, our model shows great advantages over previous works on fitting various sophisticated market price distributions. In the experiments on two large-scale real-world datasets, our model outperforms the state-of-the-art solutions under various metrics.

Changes

- real-time auction → real-time auctions (countable noun needs plural or an article in general reference)
- attention of modeling → attention to modeling (preposition: draw attention to)
- formulated as to forecast → formulated as forecasting (preposition as takes a gerund `-ing`, not an infinitive)
- forecast probability distribution → forecasting the probability distribution (singular countable noun distribution requires the)
- of market price → of the market price (singular countable noun price requires the)
- many researcher → many researchers (plural noun after many)
- devoted their efforts on → devoted their efforts to (preposition: devote effort to)
- from medical research field → from the medical research field (singular countable noun field requires the)
- based in some → based on some (preposition: based on)
- they neither consider → they do not consider (neither cannot negate a single verb without nor or an auxiliary inversion)
- patterns of the feature → patterns of the features (plural needed when tracking multiple feature values across a space; keep feature only if your model uses a single scalar feature)
- at fine-grained level → at a fine-grained level (singular countable noun level requires a)
- model which combine → model which combines (singular subject model requires singular verb combines)
- utilize recurrent neural network → utilize a recurrent neural network (singular countable noun network requires a)
- through probability chain rule → through the probability chain rule (named rule requires the)
- negative likelihood losses → negative log-likelihood losses (standard technical term in ML optimization; revert to negative likelihood losses if you optimize raw unlogged likelihoods)
- form of bid landscape → form of the bid landscape (singular countable noun phrase requires the)
- experiments over two → experiments on two (preposition: experiments on datasets)
- significant outperforms → outperforms (adverb significantly is required grammatically, and per claim-strength rules, significantly should be omitted in the abstract unless backed by a formal statistical significance test—if you ran a p-value test, use significantly outperforms)

Optional suggestions (not applied)

1. "With the consideration of the censorship issue which is caused by the second-price auction mechanism, many researchers have devoted their efforts to..." — Grammatically fine, though wordy for an abstract. If you want to tighten it yourself later: "To handle the right-censorship caused by second-price auctions, many researchers have applied survival analysis..."
2. "And, in an end-to-end manner, we optimize the model by minimizing two negative log-likelihood losses with comprehensive motivations." — Starting a sentence with "And," is informal for conference proceedings, and "with comprehensive motivations" sounds slightly unnatural in English (losses are usually well-motivated or theoretically motivated, or derived from specific objectives you can name directly, e.g., for uncensored and censored logs).
3. "In the experiments on two large-scale real-world datasets, our model outperforms the state-of-the-art solutions under various metrics." — Reviewers respond better when the abstract ends with the actual numbers (for example, naming the two datasets like iPinYou and YOYI, the metrics like ANLP and C-index, and the percentage improvement).
