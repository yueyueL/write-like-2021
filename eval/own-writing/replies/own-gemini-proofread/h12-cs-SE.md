Intelligent services provide the power of AI to developers via simple RESTful API endpoints, abstracting away many complexities of machine learning. However, most of these intelligent services-such as computer vision-continually learn over time. When the internals within the abstracted 'black box' are hidden and evolve, pitfalls emerge in the robustness of applications that depend on these evolving services. Without adapting the way developers plan and construct projects reliant on intelligent services, significant gaps and risks arise in both project planning and development. Therefore, how can software engineers best mitigate software evolution risk moving forward, thereby ensuring that their own applications maintain quality? Our proposal is an architectural tactic designed to improve intelligent service-dependent software robustness. The tactic involves creating an application-specific benchmark dataset baselined against an intelligent service, enabling evolutionary behaviour changes to be mitigated. A technical evaluation of our implementation of this architecture demonstrates how the tactic can identify 1,054 cases of substantial confidence evolution and 2,461 cases of substantial changes to response label sets using a dataset consisting of 331 images sent to an evolving service.

Changes

- learn with time → learn over time (idiomatic preposition with learn / evolve)
- become hidden → are hidden (the internals do not turn hidden later; they are already hidden behind the API)
- depend of → depend on (required preposition after depend)
- result in both → arise in both (result in X means "cause X", which inverted your meaning; arise in keeps planning and development as the location of the gaps and risks)
- is architectural tactic → is an architectural tactic (singular countable noun requires an)
- The tactic involve → The tactic involves (singular subject–verb agreement)
- 2,461 case → 2,461 cases (plural noun after 2,461)
- 331 images that evolve when sent to a service → 331 images sent to an evolving service (relative clause attached evolve to images rather than the service's responses over time; verify this matches your experimental setup—if you instead mutated the images themselves, use 331 mutated images sent to a service)

Optional suggestions (not applied, to preserve your wording)

1. Sentence 2 punctuation: `services-such as computer vision-continually` uses single hyphens with no spaces. In LaTeX, write `services---such as computer vision---continually` (or commas: `services, such as computer vision, continually`) so typesetters do not render it as a compound word.
2. Sentence 4 ("significant"): In empirical software engineering venues, reviewers occasionally read significant as implying a statistical test. If you want to avoid that reading, serious gaps and risks or substantial gaps and risks is safer, though significant is grammatically fine here.
3. Sentence 7 ("enabling ... to be mitigated"): Identifying drift on a benchmark detects evolutionary changes rather than mitigating them by itself. If reviewers might press on that distinction, consider `enabling evolutionary behaviour changes to be detected early` (only if accurate to what the tactic itself does).
