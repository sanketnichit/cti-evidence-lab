# Unit 42 feed holdout results

The [protocol](PROTOCOL.md) was committed before retrieving the feed. The [15-item metadata frame](frame.json) was committed as `e501fa585fe8f2a2f1f3d306df0a299f7912833b` before opening the four selected articles. All four pages were available. The [assessment record](assessment.json) gives the section locators and SHA-256 of each retrieved page. Publisher HTML stays outside the repository.

| Selected article | Coverage outcome |
|---|---|
| [The AI Threat Horizon](https://unit42.paloaltonetworks.com/ai-threat-horizon/) | Defensive commentary. No separable incident sequence established. |
| [NGINX HTTP/2 vulnerability](https://unit42.paloaltonetworks.com/cve-2026-123633-nginx-http2-vulnerability/) | Laboratory investigation. No observed intrusion established. |
| [Recent Trends and Tactics of Agentic AI Attacks](https://unit42.paloaltonetworks.com/autonomous-ai-agent-threat-campaigns/) | One bounded episode assessed under “Cloud Platform Abuse.” The post contains other episodes outside the computed graph. |
| [Dialing for Data](https://unit42.paloaltonetworks.com/com-affiliate-vishing-attacks/) | Incident boundary uncertain. The Cinder passages give apparent order, but their cluster framing leaves the scope of the reported sequence open. |

## Source snapshot verification

Run `python -m examples.unit42_holdout --verify-sources /path/to/unit42` with the saved `feed.xml` and these four files:

- `ai-threat-horizon.html`
- `cve-2026-123633-nginx-http2-vulnerability.html`
- `autonomous-ai-agent-threat-campaigns.html`
- `com-affiliate-vishing-attacks.html`

The command checks the raw SHA-256 hashes, regenerates every metadata row from the RSS snapshot, and checks the four selected GUIDs under the declared UTC ordering and tie rule. The feed hash is in [frame.json](frame.json), and article hashes are in [assessment.json](assessment.json). Reproduction without these files checks the selection from the recorded metadata and marks it `RECORDED_FRAME_ONLY`. The raw inputs and reviewer snapshots stay outside the public archive. The audit verifies the original exploratory source snapshots. Equivalence with the copies the reviewers read remains unverified.

On 5 December 2026, the live feed and the article containing the assessed episode both returned HTTP 200 with bytes different from the frozen copies. This check establishes a byte mismatch. Whether the report's relevant prose changed was outside its scope. [Publisher feed](https://unit42.paloaltonetworks.com/feed/) · [Article containing the assessed episode](https://unit42.paloaltonetworks.com/autonomous-ai-agent-threat-campaigns/)

## Scoped query comparison

The cloud episode ties the failed first attempt and later acquisition to the same target and places service discovery after authentication. The primary reading assigns `T1552` to the first two actions and `T1526` to the reported service discovery. ATT&CK v12.1 places the metadata-access sub-technique under `T1552` and describes service enumeration under `T1526`. The second reading withholds the later acquisition mapping because the sentence may establish an intermediate token rather than the credential acquisition itself. It keeps the recorded chronology. [Pinned ATT&CK data](https://github.com/mitre-attack/attack-stix-data/blob/master/enterprise-attack/enterprise-attack-12.1.json)

Across eight ordered queries in the primary reading, distinct technique pairs miss the one supported query because they discard the edge between identically labeled actions. Loop-preserving pairs recover it and return one unsupported query by reusing that same projected edge. Requiring matching action IDs removes that unsupported return. Across both readings, pooling introduces zero additional known or possible witnesses under the declared completion rule. This separate holdout illustrates the v0.1 projection failure outside the original incident cases. The scoped reading and mapping sensitivity provide no independent estimate of error frequency or reviewer agreement.

```sh
python -m examples.unit42_holdout
```

Two reviewers subsequently completed the four-post packet separately. They agreed on coverage for two of three eligible posts. On the one post both found assessable, their aligned graphs shared three action sequences and zero fully mapped witnesses. The manuscript reports the aggregate results and the limits of the alignment. [Review results](../../PROFILE_COHERENCE_REPORT_v0.2.md#separately-completed-unit-42-source-reviews)

## Sensitivity of the frozen alignment

This post hoc analysis uses the two frozen returns for the one post that both reviewers found assessable. The reviewers submitted three and five ordered action paths respectively. The one-to-one alignment retains three from each return. The two excluded paths touch at least one action outside the common alignment. The calculation keeps original correspondence, directions and labels fixed.

Removing one of the 16 matched action pairs leaves one shared path in 2 cases, two in 5 cases and all three in 9 cases. Losing all three requires two omissions. Six different sets of two matched pairs suffice. These deletion controls measure dependence on the existing alignment. Alternative correspondences remain unassessed.

None of the three paths has matching known labels throughout in both returns. In all three, one return supplies a full assignment and the other supplies a compatible partial assignment. Here compatibility means no opposed known label at any aligned action in that path. Treating the supplied labels as admissible completions could recover all three matches. It gives no independent support to the missing labels. [Anonymized counts](alignment_sensitivity_aggregate.json)

The analyst can recompute these aggregates locally with `scripts/analyze_unit42_alignment.py`, the two frozen return directories in alignment order, the private alignment file and its recorded SHA-256. The procedure verifies the original return and form checksums, then counts paths directly. The public aggregate contains no action IDs, evidence excerpts, individual rationales or private file hashes.
