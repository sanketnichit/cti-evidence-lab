# Corrective audit regression report

[Audit findings and dispositions](EXTERNAL_AUDIT_RESPONSE.md) · [Compatibility](COMPATIBILITY_AND_MIGRATION.md) · [Benchmark data](QUERY_RESOURCE_BENCHMARK.json)

## Resource benchmark

The benchmark used two disjoint sets of edges with a shared middle technique label and different middle occurrences. The 1,000-relation input permits 250,000 incompatible joins. The 2,000-relation input permits 1,000,000. A Windows Job Object capped each child at 320 MiB of committed process memory. The watchdog allowed 15 seconds. Peak committed memory and wall time are single local observations, with interpreter and I/O overhead included.

| Relations | Mode | Peak committed memory | Wall time | Output |
| ---: | --- | ---: | ---: | ---: |
| 1,000 | Baseline | 303.3 MiB | 1.09 s | 0 B, MemoryError under cap |
| 1,000 | Bounded | 20.8 MiB | 0.16 s | 23,114 B |
| 1,000 | Summary | 21.1 MiB | 0.17 s | 912 B |
| 2,000 | Baseline | 320.0 MiB | 1.18 s | 0 B, MemoryError under cap |
| 2,000 | Bounded | 20.6 MiB | 0.17 s | 23,268 B |
| 2,000 | Summary | 20.9 MiB | 0.19 s | 914 B |

Both corrected modes returned the exact incompatible-join count and `NOT_SUPPORTED`. Failure under the cap does not measure the resource use of an uncapped successful baseline. The benchmark executed the original CLI copied from the baseline Git revision and the maintained CLI on identical constructed inputs. Large evidence IDs also have a regression control for the per-group byte budget.

## Verification commands

```sh
python -m unittest discover -s tests -v
python -m scripts.verify_corrective_pooling
python -m ruff check --select F63,F7,F82 src scripts tests
python scripts/build_investigation.py
python scripts/reproduce_study.py
python scripts/verify_study_archive.py outputs/submission/CTI_Evidence_Lab_Submission.zip --verify-git .
```

The Ruff baseline deliberately checks syntax and undefined references in maintained code. It leaves historical styles alone. The PR workflow runs the 11 Z3-dependent and related formal checks with a zero-skip requirement, three browser engines, and the compiled manuscript and archive checks. The external replay suites exercise the frozen inputs and deposit artifacts already published or locally available. They do not create new source judgments or rerun live systems.
