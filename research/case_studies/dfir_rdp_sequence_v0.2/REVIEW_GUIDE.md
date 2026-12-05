# Source review of a reported account sequence

Read the publisher report linked in `review.json`. Assess what its narrative establishes about the four proposed actions and four proposed orderings. A reported connection attempt may qualify even when the report does not establish a successful connection. Whether the report describes a removal and what purpose the removal served are separate judgments.

Work independently before reading the project analysis or other returns. Set `prior_exposure` to `YES` if you have already seen the project's interpretations of this case, `NO` if you have not, or `UNSURE`.

## Fill in the JSON form

Keep the reviewer ID, row IDs, prompts and row order intact. Edit only `prior_exposure`, `decision`, `parent_technique`, `locator` and `rationale`. Use double quotes for text and unquoted `null` for blank decisions or mappings.

- **Actions.** Use `REPORTED` when the narrative identifies the proposed action as a distinct occurrence. Use `NOT_ESTABLISHED` after review if the available evidence does not establish it. Use `UNCERTAIN` if you cannot settle the reading. If two prompts describe the same action, explain that in the rationale.
- **Technique mapping.** For a reported action, record one parent technique ID from Enterprise ATT&CK v12.1 if the evidence justifies it. Leave `parent_technique` as `null` if the mapping remains unresolved, including where a technique would require a purpose the source does not establish. Cite the definition you relied on and explain the mapping or why it remains open. [Pinned taxonomy](https://github.com/mitre-attack/attack-stix-data/blob/master/enterprise-attack/enterprise-attack-12.1.json)
- **Ordering.** The `first` and `second` fields identify actions, not their chronological positions. Use `BEFORE` or `AFTER` when the narrative establishes that direction for those two actions. Use `NOT_ESTABLISHED` if you assess the pair and find no supported direction. Use `UNCERTAIN` if you cannot decide. Assess each pair directly. A temporal phrase or explicit timestamp can establish the order. Paragraph order alone or transitive inference through another task row does not qualify.
- **Evidence.** For each decision, explain your reading in `rationale`. For a reported occurrence or accepted ordering, give the source heading and an identifiable phrase or paragraph position in `locator`. Paraphrase the relevant evidence in the rationale. Leave unvisited rows blank.

Return your completed JSON and, if available, the publisher HTML snapshot you read. Keep an original copy of your first pass. The source review records what the report supports and does not require access to incident telemetry.
