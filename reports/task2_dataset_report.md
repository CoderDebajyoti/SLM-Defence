# Task 2 Summarisation Dataset Report

## 1. Overview & Split Counts

- **Total examples:** `47`
- **Train split (`data/processed/task2_train.jsonl`):** `40` examples
- **Dev split (`data/processed/task2_dev.jsonl`):** `7` examples
- **Verification status:** `verified=47`, `needs_review=0`

## 2. Source-Document Distribution

| Source document | Examples |
| --- | ---: |
| `data/raw/dap_2020.pdf` | 12 |
| `data/raw/mod_annual_report_2024_25.pdf` | 20 |
| `data/raw/pib/2026-11-26_ndc_66th_course_convocation.txt` | 1 |
| `data/raw/pib/2026-11-29_diat_pune_15th_convocation.txt` | 1 |
| `data/raw/standing_committee_defence_18ls_report_19.pdf` | 13 |

## 3. Word-Count, Safety & Overlap Validation

- **Passage word count range:** `523` – `1317` words (all within `500–1,500` target)
- **Summary word count range:** `53` – `114` words (all `<= 120` words)
- **Safety exclusions:** All `12` safety-flagged PDF pages, empty pages, and `1` bilingual/garbled candidate (`standing_committee_defence_18ls_report_19.pdf` pp. 30–32) were excluded.
- **Duplicate / overlap check:** `0` duplicate passages and `0` page overlaps between `train` and `dev`.
- **JSONL / Schema validation:** **PASSED** (exact 9-key schema on all `47` records).

## 4. Limitations & Source Coverage Notes

- **DRDO pages (`0` examples):** All `5` collected DRDO institutional pages (`data/raw/drdo/*.txt`) are under `500` words after boilerplate removal and therefore could not form 500–1,500-word passages without fabricating or concatenating unrelated pages.
- **PIB releases (`2` examples):** Only `2` of `10` PIB releases (`2026-11-26_ndc_66th_course_convocation.txt` and `2026-11-29_diat_pune_15th_convocation.txt`) fell within the `500–1,500`-word range.
- **Extractive reference summaries:** Reference summaries were constructed from verbatim factual sentences of each source passage to guarantee strict source grounding without introducing unsupported claims.
