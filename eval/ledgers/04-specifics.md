SECTION: discussion section, ending in a run-in limitations paragraph, of a controlled user study of an AI coding assistant (HCI and software engineering; top-tier HCI or software engineering conference); American spelling
MODE: specifics
LENGTH: about 290 words, never more than 319 words
FROZEN: run-in label Limitations; GitHub Copilot (May 2025 release); 24 participants per condition; four tasks; 31 minutes; 42; 26%; 19 of the 24; Task 3; SQL injection; login handler; 7 of 24; 15 of 24; Fisher's exact test, p = 0.02; five assistant users; two cases; verifiers; 10 of 24; six of the 10; 1 of the other 14; median 33 vs. 30 minutes; 48; 31 of the 48

LEDGER:
P1 | result | participants with the assistant, GitHub Copilot (May 2025 release), 24 participants per condition | median time for the four tasks 31 minutes, which is 26% faster | vs. 42 minutes without the assistant | hedge: none | rel: - | cite: - | num: 24; four; 31; 42; 26%
P1 | result | assistant users | 19 of the 24 said it took the tedium out of boilerplate | - | hedge: none | rel: adds to P1-1 | cite: - | num: 19 of the 24
P1 | result | flaw planted in Task 3, an SQL injection in a login handler | found by 7 of 24 assistant users | vs. 15 of 24 controls; Fisher's exact test, p = 0.02 | hedge: none | rel: the cost that comes with P1-1 and P1-2 | cite: - | num: Task 3; 7 of 24; 15 of 24; p = 0.02
P1 | result | five assistant users | told us in exit interviews they had accepted a suggestion without fully understanding it; in two cases that suggestion was the query holding the injection | - | hedge: none | rel: adds to P1-3 | cite: - | num: five; two
P2 | interpretation | value of an AI assistant | depends on suggestion quality and also on how well users calibrate their trust | - | hedge: "suggests" | rel: explains the contrast in P1 | cite: - | num: -
P2 | definition | verifiers | assistant users who ran, tested, or edited at least half of the suggestions they accepted: 10 of 24 | - | hedge: none | rel: - | cite: - | num: 10 of 24
P2 | result | verifiers | six of the 10 found the injection | vs. 1 of the other 14 | hedge: none | rel: supports P2-1 | cite: - | num: six of the 10; 1 of the other 14
P2 | result | verifiers | only slightly slower than the other assistant users | median 33 minutes (verifiers) vs. 30 minutes (other assistant users) | hedge: "only slightly" | rel: with P2-3, verifiers stayed fast while being more often correct | cite: - | num: 33; 30
P3 | implication | design of coding assistants | could steer users toward verification instead of maximizing acceptance rate alone; e.g. mark code the model is unsure about, show relevant tests, explain why a suggestion was made | - | hedge: "could" | rel: follows from P2 | cite: - | num: -
P4 (label: Limitations) | limitation | the 48 participants, 31 of them graduate students | similar in size to earlier studies, but may not fully reflect developers at large | - | hedge: "may not fully" | rel: - | cite: none in draft | num: 48; 31 of the 48 | note: the earlier studies are not cited; the direction of any bias is not stated
P4 (label: Limitations) | limitation | setting | lab-based, controlled tasks may not reflect the complexity of everyday development | - | hedge: "may not" | rel: - | cite: - | num: -
P4 (label: Limitations) | limitation | tool coverage | GitHub Copilot (May 2025 release) was the only assistant tested; other assistants may give different results | - | hedge: "may" | rel: - | cite: - | num: -
