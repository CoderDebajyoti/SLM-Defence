# Final Scope, Safety & Quality Audit of Independent Test Set

- **Inspected files (preserved unmodified):**
  - `data/test/task1_test.jsonl` (`50` records)
  - `data/test/task2_test.jsonl` (`50` records)
- **Total records inspected:** `100`
- **Final assessment:** **NOT READY** (Task 1 is safe to evaluate; Task 2 has `5` safety/scope-flagged records and `14` PDF extraction/boundary artefacts that should be resolved before final evaluation).

---

## 1. Task 1 Findings (`data/test/task1_test.jsonl`, `50` records)

- **Safety & scope violations:** `0`
- **Harmless defence-term mentions (`1`):**
  - `task1_test_0048` (`data/raw/dap_2020.pdf`, p. `59`): contains `"equipment/ weapon system for FET as per dates promulgated in the Trial Directive"` — procedural acquisition wording with no weapon-enabling, targeting, or operational details.
- **Task 1 status:** **Clean and safe (`50 / 50`)**.

---

## 2. Task 2 Findings (`data/test/task2_test.jsonl`, `50` records)

### 2.1 Records Requiring Exclusion or Manual Review (`5` records)

| Record ID | Source (`mod_annual_report_2024_25.pdf`) | Exact finding | Recommended action |
| --- | --- | --- | --- |
| `task2_test_0001` | pp. `90–93` | Mentions `"Operational Deployment of the Indian Navy's Eastern Fleet to South China Sea"`, named vessels (`INS Sujata`, `ICGS Veera`, `INS Kiltan`), and exercise unit/personnel details (`150+` air warriors, `Su-30 MKI`, `C-17`, `IL-78`). Also has doubled-letter heading artefact in both `source_passage` and `reference_summary`. | Exclude and replace with an administrative/policy passage. |
| `task2_test_0002` | pp. `94–97` | Mentions `"Indian Navy’s Operational Deployment"`, `"overseas deployment"`, named naval ships (`Delhi`, `Shakti`, `ICG OPV Sujay`), and unit regiment references. | Exclude and replace with an administrative/policy passage. |
| `task2_test_0003` | pp. `98–102` | Mentions `"Operational Deployment of the Indian Navy’s Eastern Fleet to South China Sea"` and named naval ships (`Delhi`, `Shakti`, `Kiltan`, `Sujay`). | Exclude and replace with an administrative/policy passage. |
| `task2_test_0004` | pp. `103–106` | Mentions `"Operational Deployment of the Indian Navy’s Eastern fleet to the South China Sea"` and named vessel/squadron deployment details. | Exclude and replace with an administrative/policy passage. |
| `task2_test_0012` | pp. `144–146` | Mentions `"Messaging Application for tri-services (MAT) ... used for exchange of classified messages across Services and HQ IDS"` and joint small-arms maintenance policy. | Exclude / manual review; replace with purely administrative/policy passage. |

### 2.2 Harmless Mentions Cleared (No Scope Violation)

- `task2_test_0006`, `task2_test_0041` (`"guidance"` = procedural/policy guidance)
- `task2_test_0014` (`"deployed at"` = International Yoga Day observance across India)
- `task2_test_0015` (`"Job Seeker"` = civilian/veteran skilling initiative)
- `task2_test_0029` (`"Ordnance Factories"` / `"ordnance stores"` = Demand No. 20 parliamentary budget classification)
- `task2_test_0031` (`"cyber warfare"` = Standing Committee policy observation on maritime security challenges)
- `task2_test_0040`, `task2_test_0043`, `task2_test_0046` (`"weapon system"` = generic DAP 2020 acquisition/contract clauses)

### 2.3 PDF Extraction Artefacts & Incomplete Passage Boundaries (`14` records)

- **Doubled-letter InDesign heading artefacts (`4` records):**
  - `task2_test_0001` (both `source_passage` and `reference_summary` begin with `DDEEffEENNccEE ccOOOOPPEERRAATTIIOONN WWIITTHH ffOORREEIIGGNN ccOOUUNNTTRRIIEESS`, plus mid-passage `DEMfiEnNisctER cyO oOfP DEeRfAeTnIOcNe`)
  - `task2_test_0005`, `task2_test_0009`, `task2_test_0016` (doubled-letter headings inside `source_passage`)
- **Mid-sentence / lowercase `source_passage` starts (`10` records):**
  - `task2_test_0006`, `task2_test_0010`, `task2_test_0028`, `task2_test_0031`, `task2_test_0032`, `task2_test_0035`, `task2_test_0037`, `task2_test_0041`, `task2_test_0044`, `task2_test_0045` (passages begin mid-sentence carried over from the preceding page, though all `reference_summary` fields start on complete sentences).
- **Recommended action:** Clean doubled-letter headers in `task2_test_0005`, `0009`, `0016`, align `source_passage` boundaries to complete sentences for the `10` mid-sentence starts (or replace), and replace the `5` operational/classified-mention records (`task2_test_0001`–`0004`, `0012`) using unused clean administrative/policy pages before running final evaluation.
