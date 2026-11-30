# Test Set Labelling Notes (100 Items)

## 1. Composition
- **Task 1 (`data/test/task1_test.jsonl`):** `50` items (`17` ambiguous `ambiguity_flag: true`, `33` unambiguous).
- **Task 2 (`data/test/task2_test.jsonl`):** `50` items (passage words `521–1267`, summary words `44–113`).
- **Total:** `100` independently labelled items; `0` synthetic examples.

## 2. Labelling Protocol
- **Task 1:** Expansions and one-line meanings are taken strictly from `data/processed/acronym_candidates_final.jsonl` (`OTE` excluded). Context sentences were selected from unused safe source pages/documents and disambiguated for defence-specific usage.
- **AoN label correction (`task1_test_0011`):** Updated `one_line_meaning` to `"Formal approval of operational necessity and acquisition categorisation (with estimated AoN cost) accorded by the SPB, DPB, or DAC to initiate a capital acquisition case."` per **DAP 2020** pages `42–43`, `166`, and `351` (distinguishing AoN from subsequent CFA financial sanction); all other `49` Task 1 test items were left untouched.
- **Task 2:** Passages of `500–1,500` words were extracted from contiguous, non-overlapping safe prose pages. Reference summaries (`<= 120` words) consist of verbatim complete factual sentences from each passage, checked for coherence and zero outside facts.
- **Safety:** All `12` safety-flagged PDF pages and any weapon/operational-sensitive sections were excluded.

## 3. Source Distribution

### Task 1
- `data/raw/dap_2020.pdf`: 34
- `data/raw/mod_annual_report_2024_25.pdf`: 12
- `data/raw/pib/2026-11-29_diat_pune_15th_convocation.txt`: 1
- `data/raw/standing_committee_defence_18ls_report_19.pdf`: 3

### Task 2
- `data/raw/dap_2020.pdf`: 15
- `data/raw/mod_annual_report_2024_25.pdf`: 20
- `data/raw/standing_committee_defence_18ls_report_19.pdf`: 15
