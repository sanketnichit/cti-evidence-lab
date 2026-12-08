# Threshold sensitivity

The SAGE command passes `--state_count=4 --symbol_count=2`, while the official INI lists 5 for state, symbol and sink. The official Dockerfile selects FlexFringe short revision `1a87e3b`. The pinned implementation uses CLI11, which only applies an INI option if it has no parsed value. The standalone [parser probe](probe_thresholds.cpp), compiled against that revision's bundled header using the same option registrations, returned `(5,5,5)` for the INI alone, `(4,2,5)` with SAGE's overrides, and `(5,5,5)` with the paper thresholds explicitly set. Tuples are (state, symbol, sink). The actual learner argv and successful exits were captured for both replay profiles. [SAGE main](https://github.com/tudelft-cda-lab/SAGE/blob/707a190e7ace8ebbe0800c68f3bd934e58006b50/sage.py#L308-L315) · [SAGE INI](https://github.com/tudelft-cda-lab/SAGE/blob/707a190e7ace8ebbe0800c68f3bd934e58006b50/spdfa-config.ini) · [FlexFringe CLI11 config handler](https://github.com/tudelft-cda-lab/FlexFringe/blob/1a87e3b90d8fa48efd452e01bad541cfd99c5fbb/source/utility/CLI11.hpp#L6880-L6910)

| Measured item | Implementation 4/2/5 | Paper thresholds 5/5/5 |
| --- | --- | --- |
| Input records and retained records | 216 / 214 | 216 / 214 |
| Training traces | 24, byte-identical between profiles | 24, byte-identical between profiles |
| Final main-model nodes / transitions | 5 / 5 | 5 / 5 |
| Native DOT graphs / observed edges | 1 / 48 | 1 / 48 |
| Native retained attempts / decoded appearance blocks | 24 / 24 | 24 / 24 |
| Distinct contiguous / subsequence label queries | 2 / 2 | 2 / 2 |
| Edge-instance queries / unresolved reference | 288 / 72 | 288 / 72 |
| Raw DOT and model equality between profiles | Both SHA-256 digests match | Both SHA-256 digests match |

The comparison uses the same synthetic capture, port mapping, stage mappings, one-second filter, 150-second window, learner binary and input trace bytes. Each profile had a control and a read-only capture invocation with identical DOT bytes. Separate control and capture wall times, disk samples and the exact seeds are in [the results](RESULTS.json) and [the environment manifest](ENVIRONMENT_MANIFEST.json). The observed null result applies to the frozen two-pattern constructed cohort. The small number of distinct traces gives limited sensitivity to changes in the merging cutoffs. It provides no estimate of graph-size or performance sensitivity in the competition corpus.

Changing thresholds to match the paper is a separate configuration experiment. It does not recreate the original publication environment or establish its historical configuration.
