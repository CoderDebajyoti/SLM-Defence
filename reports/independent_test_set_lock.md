# Independent Test Set Lock Manifest

- **Locked on:** `2026-11-30`
- **Total locked evaluation items:** `100` (`50` Task 1 + `50` Task 2)
- **Governance rule:** These locked independent test datasets **must not** be used for training, prompt tuning, hyperparameter tuning, or checkpoint/model selection. They are reserved strictly for final held-out evaluation.

| Task name | Dataset filename | Dataset version | Record count | Unique IDs | SHA-256 hash | Validation report references |
| --- | --- | --- | ---: | ---: | --- | --- |
| Task 1: Context-Aware Acronym & Term Expansion | `data/test/task1_test.jsonl` | `v1` (with `AoN` `task1_test_0011` correction) | 50 | 50 (`task1_test_0001`–`task1_test_0050`) | `94a3aa9b44327e2f039425d914299a31151c3637327c099dacbe757d52e622ae` | `reports/test_set_labelling_notes.md`, `reports/test_set_contamination_report.md`, `reports/test_set_final_safety_audit.md` |
| Task 2: Source-Grounded Defence Document Summarisation | `data/test/task2_test_v2_candidate.jsonl` | `v2` (locked candidate) | 50 | 50 (`task2_test_v2_0001`–`task2_test_v2_0050`) | `387564e84e1d687b27fa0f277c2a29fa8600a5a3e4352c654c7127677f7e4114` | `reports/task2_test_v2_change_log.md`, `reports/task2_test_v2_validation.md`, `reports/task2_test_v2_manual_review.md` |

## Integrity & Isolation Verification

- Both files were confirmed to contain `50` records each with `50` unique IDs (`100` unique IDs total across both files, `0` cross-file ID collisions).
- Both files remain unmodified, unrenamed, and unregenerated; SHA-256 hashes were re-verified after generating this manifest.
