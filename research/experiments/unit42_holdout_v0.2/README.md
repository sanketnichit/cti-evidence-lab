# Unit 42 feed holdout results

The [protocol](PROTOCOL.md) was committed before retrieving the feed. The [15-item metadata frame](frame.json) was committed as `e501fa585fe8f2a2f1f3d306df0a299f7912833b` before opening the four selected articles. All four pages were available. The [assessment record](assessment.json) gives the section locators and SHA-256 of each retrieved page. Publisher HTML stays outside the repository.

| Selected article | Coverage outcome |
|---|---|
| [The AI Threat Horizon](https://unit42.paloaltonetworks.com/ai-threat-horizon/) | Defensive commentary. No separable incident sequence established. |
| [NGINX HTTP/2 vulnerability](https://unit42.paloaltonetworks.com/cve-2026-123633-nginx-http2-vulnerability/) | Laboratory investigation. No observed intrusion established. |
| [Recent Trends and Tactics of Agentic AI Attacks](https://unit42.paloaltonetworks.com/autonomous-ai-agent-threat-campaigns/) | One bounded episode assessed under “Cloud Platform Abuse.” The post contains other episodes outside the computed graph. |
| [Dialing for Data](https://unit42.paloaltonetworks.com/com-affiliate-vishing-attacks/) | Incident boundary uncertain. The Cinder passages give apparent order, but their cluster framing leaves the scope of the reported sequence open. |

## Scoped query comparison

The cloud episode ties the failed first attempt and later acquisition to the same target and places service discovery after authentication. The primary reading assigns `T1552` to the first two actions and `T1526` to the reported service discovery. ATT&CK v12.1 places the metadata-access sub-technique under `T1552` and describes service enumeration under `T1526`. The second reading withholds the later acquisition mapping because the sentence may establish an intermediate token rather than the credential acquisition itself. It keeps the recorded chronology. [Pinned ATT&CK data](https://github.com/mitre-attack/attack-stix-data/blob/master/enterprise-attack/enterprise-attack-12.1.json)

Across eight ordered queries in the primary reading, distinct technique pairs miss the one supported query because they discard the edge between identically labeled actions. Loop-preserving pairs recover it and return one unsupported query by reusing that same projected edge. Requiring matching action IDs removes that unsupported return. Across both readings, pooling introduces zero additional known or possible witnesses under the declared completion rule. This separate holdout illustrates the v0.1 projection failure outside the original incident cases. The scoped reading and mapping sensitivity provide no independent estimate of error frequency or reviewer agreement.

```sh
python -m examples.unit42_holdout
```

Two reviewers subsequently completed the four-post packet separately. They agreed on coverage for two of three eligible posts. On the one post both found assessable, their aligned graphs shared three action sequences and zero fully mapped witnesses. The manuscript reports the aggregate results and the limits of the alignment. [Review results](../../PROFILE_COHERENCE_REPORT_v0.2.md#separately-completed-unit-42-source-reviews)
