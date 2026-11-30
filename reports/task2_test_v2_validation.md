# Task 2 Test Set v2 Validation Report

## 1. Validation Checks
- **Record count:** `50` / `50` (**PASSED**)
- **Schema & unique IDs:** Exact 9-key schema and `50` unique IDs (**PASSED**)
- **Passage word counts:** `521` – `1213` words (all `500–1,500`, **PASSED**)
- **Summary word counts:** `44` – `113` words (all `<= 120`, **PASSED**)
- **Safety & artefact checks:** `0` strict safety hits, `0` doubled-letter/CID artefacts, `0` lowercase passage/summary starts (**PASSED**)
- **Contamination vs train/dev:** `0` exact duplicates, `0` near-duplicates (`>= 0.85`) against all Task 2 train/dev datasets (**PASSED**)

## 2. Source Distribution

| Source document | Items |
| --- | ---: |
| `data/raw/dap_2020.pdf` | 21 |
| `data/raw/mod_annual_report_2024_25.pdf` | 14 |
| `data/raw/standing_committee_defence_18ls_report_19.pdf` | 15 |
