# Source pilot

The sampling protocol selected r-1117 and r-dfir-5. The byte digests and numbered lines below refer to the evaluation snapshots in the pinned Figshare archive, under `Datasets/Dataset/CTI Reports/curated CTI report sets for evaluation/`. The study checked the linked publisher narratives as well. The evidence records contain line hashes and no copied publisher passages. These are unblinded document interpretations for this study. The ChronoCTI authors' annotations remain in a separate workbook. No independent human ratings or agreement estimate are available.

## r-1117 · Ryuk Speed Run

| Study occurrence anchor | Source locator | Finding |
| --- | --- | --- |
| R1 · Intrusion operators initiate remote access from the initial host to domain controllers | Lateral Movement, snapshot line 55 | The report explicitly places executable placement after those remote sessions. This is a candidate T1021 anchor. |
| R2 · Operators transfer a separate executable and execute it through a service | Execution and Lateral Movement, lines 17 and 57 | The narrative describes service execution after transfer, with repeated use at the incident level. The actions are not uniquely bound to the report's individual remote sessions. |
| R3 · A process establishes persistence on the initial host | Persistence, line 23 | The reported artifacts are scheduled tasks and a Run key. They do not establish a named service-creation occurrence for the selected graph pair. |

The native reciprocal NEXT pair is T1021 ↔ T1543. The author annotation workbook records OVERLAP for T1021 → T1543 (Sheet1 row 764), and has no reciprocal row for this pair. Our source assessment leaves both NEXT directions **unresolved**. The narrative supports distinct remote-access occurrences and repeated service execution, but service execution and service creation or modification have different technique definitions. The report does not bind the two native edges to particular T1543 occurrences. Splitting the techniques into time-indexed occurrences is formally possible. This establishes neither a source-supported explanation of the cycle nor incorrect extraction. [Publisher record](https://thedfirreport.com/2020/11/05/ryuk-speed-run-2-hours-to-ransom/) · [T1543](https://attack.mitre.org/techniques/T1543/) · [T1569.002](https://attack.mitre.org/techniques/T1569/002/)

## r-dfir-5 · Unwrapping Ursnif's Gifts

| Study occurrence anchor | Source locator | Finding |
| --- | --- | --- |
| U1 · A process accesses LSASS on the initial host | Credential Access, snapshot line 76 | The report distinguishes an initial-host observation from a second observation on a domain controller. The publisher lists LSASS Memory under T1003. |
| U2 · Operators pivot from the initial-host episode to a domain controller using WMI | Case summary and Lateral Movement, lines 8 and 92 | Both passages describe the WMI action after prior LSASS access. The detailed passage qualifies the inference that the earlier access supplied the credentials. |
| U3 · A process accesses LSASS on a domain controller | Credential Access, line 76 | This is another occurrence candidate, with its order relative to U2 left open by that passage. |

The native NEXT edge is T1003 → T1047, which also appears in the author annotation workbook (Sheet1 row 1064). Separately, our U1 → U2 reading is **supported** as an occurrence-level source interpretation of the earlier access and subsequent pivot. It does not establish successful credential recovery or uniquely bind the deposited technique edge. The alternate U3 endpoint has **insufficient order evidence**. This retains representation-induced ambiguity even for a supported type-pair reading. [Publisher record](https://thedfirreport.com/2023/01/09/unwrapping-ursnifs-gifts/)

The report-level sample is too small for rates. No sampled case is classified as incorrect extraction. Unobserved steps, ambiguous endpoints and uncertain causal links remain open.
