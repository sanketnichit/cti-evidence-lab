# Unit 42 feed holdout

The sampling unit is a post in the public [Unit 42 RSS feed](https://unit42.paloaltonetworks.com/feed/). The target is the feed snapshot retrieved after this protocol is committed. This publisher feed is outside the v0.2 recorded profile groups. The frame covers only posts exposed in the captured feed.

## Selection

Save the feed bytes locally and record their SHA-256, retrieval date and URL. During selection, read only each item's GUID, title, link and timezone-aware publication date. Require these fields and unique GUIDs. Keep every item in the manifest. Order by publication time in UTC, newest first, breaking ties by GUID in ascending Unicode order. Select the first four posts. Freeze the manifest and selected IDs before opening article bodies. If the feed lacks four valid records, stop and report the frame failure.

Retain all selected records. An inaccessible page, non-incident discussion, campaign aggregate without separable incident actions, or insufficient ordering evidence is an observed coverage outcome. Do not substitute a different post.

## Source and query assessment

- Read the published article text. Record whether it describes an executed or attempted incident in a separable setting, and whether two explicit ordering relations connect three distinct occurrences in that setting. Retain borderline decisions with passage locators. Exclude code blocks, images and linked articles from the primary text analysis.
- Record event IDs, parent ATT&CK v12.1 mappings and explicit ordering evidence using the [chronological holdout procedure](../incident_holdout_v0.1/PROTOCOL.md). Keep uncertain mappings withheld. Report cases without an assessable chain separately from evaluated queries.
- For assessable cases compare occurrence-level, loop-preserving technique-pair and distinct technique-pair answers on the same supplied graph. Enumerate ordered triples over the case's declared vocabulary. Count disagreements and unsupported projected witnesses separately from unresolved mappings.
- Compare profile coherence only where the text admits a specific alternative reading that changes identity, order or mapping. Describe the alternative and its citation before running queries. Report the count of cases with multiple plausible profiles and retain single-reading cases in the coverage table.
- Report counts by post before any aggregate counts. This small convenience frame measures coverage and supports case illustrations. Source judgments require independent review before they can be treated as reference annotations.

## Independent follow-up

This follow-up was specified after the exploratory reading and before collecting independent returns. Give each reviewer only their assigned blank ZIP. Ask them to work separately and record source access and exposure. Preserve originals and keep raw returns private.

```sh
python scripts/unit42_source_review.py --build outputs/unit42-review --reviewer R01
python scripts/unit42_source_review.py --build outputs/unit42-review --reviewer R02
python scripts/unit42_source_review.py --validate /path/to/unpacked/return
```

1. Validate both returns and freeze them before comparing. Report completion and exposure per post. The primary denominator is the selected posts both reviewers completed with either no exposure or source-only exposure. Report partial, inaccessible, interpretation-exposed and uncertain-exposure decisions separately. Keep all four post IDs in the coverage table.
2. Compare the primary coverage categories exactly and give the matching count and denominator. Show each disagreement by post, even when one reviewer found no separable incident. Compare each return with the exploratory assessment only after the independent comparison is fixed.
3. Align episodes and actions by overlapping source evidence and reference to the same concrete occurrence. Record one-to-one matches, splits, merges and unaligned actions separately. Freeze alignment before examining technique labels or query results. Compare explicit BEFORE edges and mapped labels only among aligned endpoints. Report the number of submitted actions and edges outside the aligned universe, and count unresolved labels separately.
4. Enumerate three-action witnesses in each returned graph. Within the common aligned universe, report witness counts by reviewer and the count supported by both. Keep ordered occurrence triples separate from mapped technique triples. If both reviews yield no comparable episode, mark witness comparison unassessed. Report descriptive counts for this four-post sample and preserve the original outcomes through any later reconciliation.

For future applications, code a laboratory demonstration or author reproduction separately from an observed incident. If a post describes both, assess the separately reported incident on its own evidence. This clarification follows the scope disagreement in the first Unit 42 comparison. Preserve the original decisions and denominator for that comparison.
