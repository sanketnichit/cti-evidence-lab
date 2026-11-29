# Unit 42 independent source review

Open the four publisher links in `sources.csv`. Read the article prose in order. Use the supplied packet and the linked ATT&CK release. Complete your first pass independently before comparing answers. Do not open linked indicators, run examples or use linked articles, images or code blocks as primary evidence.

## Review each post

Use the assigned row in `reviews.csv`. Keep the post IDs and row order.

- Use `COMPLETE` if you read the full article prose, `PARTIAL` if you read only part, or `INACCESSIBLE` if you could not read it. Partial and inaccessible reports use `UNASSESSED` for coverage.
- Record prior exposure as `NONE`, `SOURCE_SEEN`, `INTERPRETATION_SEEN` or `UNSURE`. The third option includes seeing proposed answers, project results, or another review.
- For a complete post, use `NO_SEPARABLE_INCIDENT` when the prose provides no episode with attributable reported actions. Use `INCIDENT_BOUNDARY_UNCERTAIN` when it is unclear whether candidate actions belong to a single episode. Use `NO_EXPLICIT_CHAIN` when there is a separable episode but no three-action chain with both steps explicitly ordered. Use `CHAIN_ESTABLISHED` if at least one such chain is supported. A chain can be established while one or more mappings remain unresolved.
- For complete reviews, give the heading and prose paragraph that best support your decision in `scope_locator`. In notes, record the access date, source changes or omissions you noticed, and why you chose that coverage status.

## Record actions and order

Give each separable episode a local ID such as `E1`. Use `actions.csv` to record concrete actions in or near a candidate chain. Briefly paraphrase the action and explain why it is distinct. Record `REPORTED`, `SUCCEEDED`, `ATTEMPTED` or `UNCERTAIN` as its outcome. Record a parent ATT&CK identifier when the prose supports it, and leave the field blank if the label is unresolved. [Enterprise ATT&CK v12.1](https://github.com/mitre-attack/attack-stix-data/blob/master/enterprise-attack/enterprise-attack-12.1.json)

In `relations.csv`, refer to two existing action IDs in the same episode. Use `BEFORE` for an explicit ordering assertion or strict order supported by stated, comparable times. Use `UNCERTAIN` when identity, timing or scope is ambiguous, and `EXCLUDE` for an examined pair outside the question. Paragraph order and tactic order alone provide no temporal evidence. Write the rationale for each decision.

For each action and ordering decision, give the heading and prose paragraph number within that section, starting at 1. If a heading repeats, include its parent heading. Keep other plausible readings in notes with their locators. A review can retain zero actions or relations.

## Return

Return `packet.json`, `reviews.csv`, `actions.csv` and `relations.csv` with their original filenames and UTF-8 encoding. Use your assigned reviewer ID. Leave names and contact information out of the files.
