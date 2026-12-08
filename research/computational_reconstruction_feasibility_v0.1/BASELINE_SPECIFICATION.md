# Baselines and comparison boundaries

| Method | Data and decision contract |
| --- | --- |
| Projected pair traversal | On retained named rows, an affirmative projected join uses matching middle types. This is a graph-level path assertion and has no occurrence-identity guarantee. Missing target rows are withheld. |
| Free incidence splitting | Drop mention and identity constraints while retaining the observed typed row incidences. Each incidence can begin in its own occurrence slot. For any two distinct type-compatible nominated rows, splitting all incidences gives a false counterworld; joining only the compatible middle pair gives a possible true world. Even repeated types can occupy separate slots. This analytic baseline is deliberately coarser than finite pinned mention inventory and cannot detect contradictions caused by required shared anchors. |
| Generic exact SMT | Keep fixed inventory, visible identity constraints, disjunctive anchor domains and strict acyclicity; test q and ¬q. Independent enumeration of canonical partitions and allowed endpoint bindings is the bounded reference. Compare exact status counts and technical unknown. |
| Minimum-slot SMT | Use the same evidence as generic exact SMT and report status over all optimum worlds, not a single chosen partition. Compare any excluded possible witness or induced necessity explicitly. |
| Full annotation binding | Confirm the original incidence wiring and cluster membership separately, within the slice. Reference witness truth is one nominated join in that binding. It is a ceiling with more evidence. |

Equal-input comparisons are the min/all-world ablation and solver versus enumeration. The graph-only and free variants intentionally discard information present in the observable view. Report those as finer/coarser representations rather than crediting an inference technique for access differences. Model soundness checks and consistency handling are distinct from reference utility. This pilot includes no proposed method.

