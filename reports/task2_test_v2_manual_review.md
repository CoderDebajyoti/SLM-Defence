# Task 2 Test Set v2 Manual Review Report

- **Reviewed candidate file (unmodified):** `data/test/task2_test_v2_candidate.jsonl` (`50` items)
- **Reviewed supporting reports (unmodified):**
  - `reports/task2_test_v2_change_log.md`
  - `reports/task2_test_v2_validation.md`
- **Overall recommendation:** **READY TO LOCK**

---

## Replacement Verification Results (`6 / 6 PASS`)

| Candidate ID | Source (`dap_2020.pdf`) | Passage words | Summary words | Source accuracy & verbatim support | Safety & train/dev overlap | Outcome |
| --- | --- | ---: | ---: | --- | --- | --- |
| `task2_test_v2_0001` | pp. `99–100` | 559 | 85 | Passage matches pp. `99–100`; summary (`85`w) covers RFP spares/training planning verbatim (`0` unsupported claims). | Clean procurement prose; `0` train/dev overlap. | **PASS** |
| `task2_test_v2_0002` | pp. `102–103` | 1,061 | 84 | Passage matches pp. `102–103`; summary (`84`w) covers validation/QA acceptance trial principles verbatim (`0` unsupported claims). | Clean QA/trials policy prose; `0` train/dev overlap. | **PASS** |
| `task2_test_v2_0003` | pp. `106–107` | 894 | 90 | Passage matches pp. `106–107`; summary (`90`w) covers payment terms & delivery scenarios verbatim (`0` unsupported claims). | Clean contract/payment prose; `0` train/dev overlap. | **PASS** |
| `task2_test_v2_0004` | pp. `110–112` | 820 | 83 | Passage matches pp. `110–112`; summary (`83`w) covers Appendix D decision flow & in-service equipment criteria verbatim (`0` unsupported claims). | Clean categorisation prose; `0` train/dev overlap. | **PASS** |
| `task2_test_v2_0009` | pp. `121–122` | 816 | 104 | Passage matches pp. `121–122`; summary (`104`w) covers Appendix E Defence Offset Policy objectives & `₹2,000 crore` threshold verbatim (`0` unsupported claims). | Clean offset policy prose; `0` train/dev overlap. | **PASS** |
| `task2_test_v2_0012` | pp. `123–125` | 951 | 86 | Passage matches pp. `123–125`; summary (`86`w) covers DRDO critical-tech ToT & Indian Offset Partner (IOP) rules verbatim (`0` unsupported claims). | Clean offset/IOP prose; `0` train/dev overlap. | **PASS** |

---

## Supporting Report Check

- `reports/task2_test_v2_change_log.md` accurately accounts for all `6` replacements and `12` boundary/heading repairs.
- `reports/task2_test_v2_validation.md` confirms `50/50` schema compliance, `521–1,213` passage words, `44–113` summary words, `0` safety/artefact hits, and `0` train/dev contamination.
- **Conclusion:** All `6` replacement items pass independent manual verification. The v2 candidate is **READY TO LOCK** as the final Task 2 independent test set.
