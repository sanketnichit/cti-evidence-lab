# Minimum occurrence expansion

This post hoc extension treats native NEXT edges as strict precedence between selected occurrences. Each technique starts with one slot. Adding a slot costs one unit. Each edge may choose its two slots independently. OVERLAP and CONCURRENT are outside the model.

The preserved Batch 04 verifier and the independent cycle-branching search agree on the complete optimal split sets for 18 ChronoCTI v3 graphs, with 308 vertices, 156 unique NEXT edges, and 16 cyclic strongly connected components. The sum of report-level minimum costs is 17 additional slots. All ten cyclic graphs have alternative optimal split sets. Eight have two, r-dfir-8 has six, and r-dfir-3 has eight. Across every optimum of the corresponding report, three identities must split.

| Report | Mandatory technique identity |
| --- | --- |
| r-1177 | T1082 |
| r-992 | T1059 |
| r-dfir-3 | T1219 |

The r-1017 graph has four technique vertices and zero NEXT edges. It therefore contributes no strict precedence constraint. Seven other graphs have at least one NEXT edge and are acyclic. Each of these eight graphs has the empty set as its unique optimum.

## Equivalence with directed feedback vertex sets

Let $G=(V,E)$ be the directed NEXT graph. A directed feedback vertex set is a set $S\subseteq V$ for which the induced graph $G[V\setminus S]$ is acyclic. Each vertex $v$ receives $k_v\ge 1$ slots. The expansion cost is $\sum_{v\in V}(k_v-1)$. Each edge independently binds its source and target to particular slots, whose ranks must be strictly increasing.

In any feasible expansion, take $S=\{v:k_v>1\}$. Every edge between vertices outside $S$ uses their only slots. A directed cycle among those vertices would require a strict chain of times returning to its starting time. Thus $S$ is a feedback vertex set and the cost is at least $|S|$.

Conversely, take any feedback vertex set $S$. Give each of its vertices an early and a late slot. Order all early slots before the singleton slots of $V\setminus S$, and order those singletons topologically. Place all late slots last. For an edge leaving a split vertex choose its early slot. For an edge entering a split vertex choose its late slot. Edges between singletons follow the topological order. Every binding has strictly increasing time, including a self-loop on a split vertex. This costs exactly $|S|$.

The minimum cost equals the minimum feedback vertex set size. For an optimal expansion both lower bounds are equalities, so every split vertex uses exactly two slots. Conversely every minimum feedback vertex set attains that cost through the construction. Every directed cycle lies within one strongly connected component. Thus component costs add and complete optimal sets are Cartesian products of the component alternatives. Intersection across optima identifies mandatory report-specific split identities.

These mathematical results do not establish actual incident occurrence counts. Free endpoint selection can assign different occurrences to adjacent edges that share a technique. Source evidence is required to establish occurrence identity and temporal order.

## Evidence and replay

Run from the repository root with Python 3.11 or later. Download [ChronoCTI Figshare v3](https://doi.org/10.6084/m9.figshare.26039518.v3) separately and pass its local ZIP. The replay checks the full ZIP digest and reports every optimal split set per graph using only the standard library. It defaults to the prior local deposit path if omitted.

```text
python research/experiments/external_temporal_verification_v0.1/minimum_splits/replay.py --archive /path/to/ChronoCTI-v3.zip
python -m unittest discover -s research/experiments/external_temporal_verification_v0.1/minimum_splits -v
```

The public replay enumerates minimum directed feedback vertex sets by branching on an observed cycle. The reference search checks all subsets in each cyclic strongly connected component. The two searches agreed on the full alternatives, including the unique empty sets. The Batch 04 verifier also checked ZIP membership, member digests, unique NEXT edge coverage, slot counts, and every supplied strict edge binding. The new public unit test independently checks all 512 three-vertex digraphs (including self-loops) by enumerating subsets and topological orders.

The extracted Batch 04 package supplied Batch 03's exact results and certificates. All seven entries of the supplied package manifest verified during integration. The supplied verified output was outside that manifest, and rerunning the archived verifier against the raw ZIP reproduced it byte for byte. The original Batch 03 optimizer and its tests were unavailable in the searched Downloads, temporary and workspace locations. **The original Batch 03 code was not reproduced.** Cycle branching is the separate implementation used to cross-check the supplied results.

The original Batch 04 verifier, tests, both JSON artifacts and the input for the older replay stay in local ignored storage. Redistribution terms for the supplied code and graph-level data remain unconfirmed. The raw deposit, publisher text, raw EXTRACTOR logs and DOT, checkpoint files, original evidence packages, and duplicate audit exports remain in local storage. The following SHA-256 hashes identify the verified local evidence.

| Evidence | SHA-256 |
| --- | --- |
| ChronoCTI v3 ZIP | `74ac4d12aa723887225b7815f90c8aae87d8ef1a43edbfd435ca8a54e9dc8237` |
| Prior deposit audit | `c13382229bcb5fd7d1e4cdbe690888c92497ae82b7b2a566e2d1564d8618f30a` |
| Supplied exact results and certificates | `aa0fad8a7b92cddee7d7c1e67a9cef9626fc680be2dd0ba71d7172bede8b97ed` |
| Supplied verified results | `b17d24f0657533b12064c1986dda6f133d81b1cd1d1adfc5311edf6e5a577c1f` |
| Batch 04 verifier | `2c9c1f76388b76eb8bf129782899a91ef5a40232d9a6ddcd3a934b99c810b316` |
| Batch 04 tests | `c9318e1cdf0260c2f5f86b627b9d513942e892dc402189da4bea861d0ad2b8cf` |
