# Task 2 Factual Faithfulness Audit Report

- **Audited files (unmodified):**
  - `data/processed/task2_train.jsonl` (`40` examples)
  - `data/processed/task2_dev.jsonl` (`7` examples)
  - `reports/task2_dataset_report.md`
- **Total examples audited:** `47`

---

## 1. Audit Outcome Counts

| Audit outcome | Train | Dev | Total |
| --- | ---: | ---: | ---: |
| `faithful` | 30 | 5 | 35 |
| `needs_correction` | 9 | 2 | 11 |
| `unsupported_claim` | 0 | 0 | 0 |
| `needs_manual_review` | 1 | 0 | 1 |
| **Total** | **40** | **7** | **47** |

- **Word-count compliance:** `47 / 47` summaries are `<= 120` words (`53–114` words).
- **Outside knowledge / hallucination check:** `0` unsupported claims or external facts introduced (`47 / 47` summaries consist of verbatim sentences from their `source_passage`).
- **Distortion / coherence issues:** `11` examples (`needs_correction`) suffer from mid-sentence starts, unresolved pronouns/antecedents, table-header fragments, or doubled-letter heading artefacts; `1` example (`needs_manual_review`) warrants scope review.

---

## 2. Problematic Examples (`12` IDs)

### 2.1 `needs_correction` (`11` examples)

1. **`task2_train_0006`** (`data/raw/dap_2020.pdf`, pp. `26–28`)
   - **Issue:** Starts mid-list with `"(b) Base Contract price of the Tier Vendor is greater than 5%..."` without the parent clause defining Tier Vendor IC computation.
   - **Source evidence:** Page 26 begins with sub-clause `(b)` carried over from page 25.
   - **Recommended correction:** Start the passage/summary from a complete sentence or include the parent clause from page 25 so the 5% threshold rule has its subject.

2. **`task2_train_0007`** (`data/raw/standing_committee_defence_18ls_report_19.pdf`, pp. `53–56`)
   - **Issue:** Summary starts mid-sentence in lowercase: `"around the area of high sensitivity and high traffic density along the Indian coast."`
   - **Source evidence:** Page 53 begins mid-sentence; the next complete sentence is `"Further, in order to achieve near gap free electronic surveillance of the entire coastline, a contract for establishment of CSS project Phase-II was concluded..."`
   - **Recommended correction:** Drop the leading fragment and begin the summary at the complete sentence `"In order to achieve near gap free electronic surveillance of the entire coastline..."` (or start passage on a complete sentence).

3. **`task2_train_0011`** (`data/raw/dap_2020.pdf`, pp. `23–25`)
   - **Issue:** Summary starts mid-sentence in lowercase: `"versions will automatically be deemed to be issued under provisions of DAP 2020..."`
   - **Source evidence:** Page 23 begins mid-sentence; the next complete sentences cover AoN validity and RFP issuance under DAP 2020.
   - **Recommended correction:** Remove the leading fragment `"versions will automatically..."` and start with `"AoN validity will automatically be increased by three months..."` or align the passage boundary to a complete paragraph.

4. **`task2_train_0016`** (`data/raw/standing_committee_defence_18ls_report_19.pdf`, pp. `37–39`)
   - **Issue:** Summary starts with `"Further, in BE 2026-27, the allocation under Revenue Budget is ₹ 5,994.38 crore..."` without naming the Border Roads Organisation (BRO) in that first sentence.
   - **Source evidence:** The passage (pp. 37–39) concerns BRO budget allocations (`2.5 The Director General, Border Roads...`).
   - **Recommended correction:** Begin the summary with the sentence identifying Border Roads Organisation (`2.5 The Director General, Border Roads...`) or explicitly state the subject from the passage.

5. **`task2_train_0020`** (`data/raw/mod_annual_report_2024_25.pdf`, pp. `30–32`)
   - **Issue:** Summary starts mid-sentence in lowercase: `"of New India', has rapidly grown into a vibrant platform for nation-building."`
   - **Source evidence:** Page 30 begins mid-sentence from page 29 (NCC Alumni Association).
   - **Recommended correction:** Drop the leading fragment and start with `"Over 2.7 lakh alumni, including distinguished leaders, public figures and professionals from various fields, have joined its ranks."` (or include the preceding sentence from page 29).

6. **`task2_train_0024`** (`data/raw/dap_2020.pdf`, pp. `17–19`)
   - **Issue:** Summary starts mid-sentence in lowercase: `"control the management or policy decisions including by virtue of their shareholding..."`
   - **Source evidence:** Page 17 begins mid-sentence from the definition of control/Indian vendor on page 16.
   - **Recommended correction:** Start the summary at `"For IC referred to in Paragraphs 8–12(Chapter I)..."` or align the passage to a complete paragraph boundary.

7. **`task2_train_0025`** (`data/raw/mod_annual_report_2024_25.pdf`, pp. `80–83`)
   - **Issue:** Summary starts with unresolved pronoun `"On 01 April 1977, this was converted from a Government undertaking to a full-fledged Government Department."` without naming the Canteen Stores Department (CSD).
   - **Source evidence:** Page 80 begins with `"On 01 April 1977, this was converted..."`; later sentences on pp. 80–83 refer to CSD.
   - **Recommended correction:** Select a sentence from pp. 80–83 that explicitly names Canteen Stores Department (CSD) as the lead sentence.

8. **`task2_train_0032`** (`data/raw/dap_2020.pdf`, pp. `39–40`)
   - **Issue:** Summary starts mid-sentence in lowercase: `"need to lay down the fundamental user requirements in a comprehensive manner."`
   - **Source evidence:** Page 39 begins mid-sentence; the next sentence explicitly introduces SQRs (`"The SQRs need to be realistic, achievable and verifiable..."`).
   - **Recommended correction:** Drop the leading fragment and start with `"The SQRs need to be realistic, achievable and verifiable and must avoid ambiguity of any type."`

9. **`task2_train_0033`** (`data/raw/standing_committee_defence_18ls_report_19.pdf`, pp. `23–24`)
   - **Issue:** Summary ends with a partial table header fragment: `"Exp % Year Total CGE GDP Expendit..."`
   - **Source evidence:** Page 23 contains an inline budget table (`Exp % Year Total CGE GDP...`) immediately after paragraph `1.29`.
   - **Recommended correction:** Trim the trailing table-header fragment and summarize the prose observation in paragraph `1.29–1.30`.

10. **`task2_dev_0002`** (`data/raw/mod_annual_report_2024_25.pdf`, pp. `59–61`)
    - **Issue:** Summary starts with a garbled InDesign doubled-letter header: `"DDEEPPAARRTTMMEENNTT OOff DDEEffEENNccEE DIRECTORATE GENERAL DEFENCE ESTATES..."`
    - **Source evidence:** Page 59 begins with the doubled-letter department banner before `"The Directorate General Defence Estates (DGDE), New Delhi..."`.
    - **Recommended correction:** Strip the doubled-letter prefix so the summary begins cleanly with `"The Directorate General Defence Estates (DGDE), New Delhi, has advisory and executive functions..."`.

11. **`task2_dev_0005`** (`data/raw/dap_2020.pdf`, pp. `45–47`)
    - **Issue:** Summary starts mid-sentence in lowercase: `"continue to remain valid, as long as the original decision and categorisation remain unchanged..."`
    - **Source evidence:** Page 45 begins mid-sentence from page 44 (AoN validity upon RFP retraction).
    - **Recommended correction:** Start the summary from a complete sentence within pp. `45–47` rather than the carryover fragment on page 45.

### 2.2 `needs_manual_review` (`1` example)

12. **`task2_train_0013`** (`data/raw/mod_annual_report_2024_25.pdf`, pp. `54–56`)
    - **Issue:** Describes Fast Interceptor Craft-Indigenous (FIC-I) vessels and their roles (`"escorting of frontline warships and submarines of the Indian Navy"`). While derived from a public MoD Annual Report, it mentions naval platform roles and should be manually reviewed for assignment scope preference (institutional/policy vs platform-level descriptions).
    - **Recommended action:** Retain if public MoD Annual Report procurement/indigenous-construction descriptions are in scope; otherwise replace with a purely administrative/policy passage.
