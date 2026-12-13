340 rows, 330 after keeping the last row per condition, sample and run.

| Condition | Texts | Scans | Mean ai | Median | Human | Mixed | AI |
|---|---|---|---|---|---|---|---|
| human | 16 | 32 | 0.00 | 0.00 | 16 | 0 | 0 |
| samples | 7 | 14 | 1.00 | 1.00 | 0 | 0 | 7 |
| blader-humanizer | 7 | 14 | 1.00 | 1.00 | 0 | 0 | 7 |
| aiscientists-academic-humanizer | 7 | 14 | 1.00 | 1.00 | 0 | 0 | 7 |
| matsui-humanizer-academic | 7 | 14 | 1.00 | 1.00 | 0 | 0 | 7 |
| ours-polish | 7 | 21 | 1.00 | 1.00 | 0 | 0 | 7 |
| ours-rebuild | 7 | 21 | 1.00 | 1.00 | 0 | 0 | 7 |
| ours-rebuild-specifics | 7 | 21 | 1.00 | 1.00 | 0 | 0 | 7 |
| claude-web-rebuild | 7 | 21 | 1.00 | 1.00 | 0 | 0 | 7 |
| claude-web-rebuild-specifics | 7 | 21 | 1.00 | 1.00 | 0 | 0 | 7 |
| claude-web-blind-writer-alt | 7 | 21 | 1.00 | 1.00 | 0 | 0 | 7 |
| heldout-samples | 10 | 20 | 1.00 | 1.00 | 0 | 0 | 10 |
| heldout-rebuild | 10 | 20 | 1.00 | 1.00 | 0 | 0 | 10 |
| heldout-rebuild-specifics | 10 | 20 | 1.00 | 1.00 | 0 | 0 | 10 |
| ab-new | 12 | 24 | 1.00 | 1.00 | 0 | 0 | 12 |
| ab-old | 12 | 24 | 1.00 | 1.00 | 0 | 0 | 12 |
| ab-paste-old | 4 | 8 | 0.89 | 1.00 | 0 | 0 | 4 |

| Sample | human |
|---|---|
| h01-cs-CR | 0.00 H |
| h02-cs-CR | 0.00 H |
| h03-cs-CR | 0.00 H |
| h04-cs-CR | 0.00 H |
| h05-cs-LG | 0.00 H |
| h06-cs-LG | 0.00 H |
| h07-cs-LG | 0.00 H |
| h08-cs-LG | 0.00 H |
| h09-cs-SE | 0.00 H |
| h10-cs-SE | 0.00 H |
| h11-cs-SE | 0.00 H |
| h12-cs-SE | 0.00 H |
| h13-q-bio-PE | 0.00 H |
| h14-q-bio-PE | 0.00 H |
| h15-q-bio-PE | 0.00 H |
| h16-q-bio-PE | 0.00 H |

| Sample | samples | blader-humanizer | aiscientists-academic-humanizer | matsui-humanizer-academic | ours-polish | ours-rebuild | ours-rebuild-specifics | claude-web-rebuild | claude-web-rebuild-specifics | claude-web-blind-writer-alt |
|---|---|---|---|---|---|---|---|---|---|---|
| 01-abstract-se | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A |
| 02-introduction-security | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A |
| 03-related-work-fuzzing | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A |
| 04-discussion-hci | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A |
| 05-grant-significance | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A |
| 06-fellowship-statement | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A |
| 07-abstract-biomed | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A |

| Sample | heldout-samples | heldout-rebuild | heldout-rebuild-specifics |
|---|---|---|---|
| 01-ml-abstract | 1.00 A | 1.00 A | 1.00 A |
| 02-security-introduction | 1.00 A | 1.00 A | 1.00 A |
| 03-public-health-discussion | 1.00 A | 1.00 A | 1.00 A |
| 04-education-review | 1.00 A | 1.00 A | 1.00 A |
| 05-history-introduction | 1.00 A | 1.00 A | 1.00 A |
| 06-nih-specific-aims | 1.00 A | 1.00 A | 1.00 A |
| 07-fellowship-statement | 1.00 A | 1.00 A | 1.00 A |
| 08-reviewer-response | 1.00 A | 1.00 A | 1.00 A |
| 09-materials-results | 1.00 A | 1.00 A | 1.00 A |
| 10-cover-letter | 1.00 A | 1.00 A | 1.00 A |

| Sample | ab-new | ab-old |
|---|---|---|
| 1-02-introduction-security | 1.00 A | 1.00 A |
| 1-04-discussion-hci | 1.00 A | 1.00 A |
| 1-06-fellowship-statement | 1.00 A | 1.00 A |
| 2-02-introduction-security | 1.00 A | 1.00 A |
| 2-03-related-work-fuzzing | 1.00 A | 1.00 A |
| 2-04-discussion-hci | 1.00 A | 1.00 A |
| 3-02-introduction-security | 1.00 A | 1.00 A |
| 3-04-discussion-hci | 1.00 A | 1.00 A |
| 3-06-fellowship-statement | 1.00 A | 1.00 A |
| 4-02-introduction-security | 1.00 A | 1.00 A |
| 4-03-related-work-fuzzing | 1.00 A | 1.00 A |
| 4-04-discussion-hci | 1.00 A | 1.00 A |

| Sample | ab-paste-old |
|---|---|
| 0-02-introduction-security | 1.00 A |
| 0-03-related-work-fuzzing | 0.56 A |
| 0-04-discussion-hci | 1.00 A |
| 0-06-fellowship-statement | 1.00 A |
