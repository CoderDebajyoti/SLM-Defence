# Task 2 Final Quality Report

## 1. Overview & Counts

- **Original examples:** `47` (`40` train + `7` dev)
- **Excluded examples:** `3` (`2` in initial cleaning + `1` post-tokenizer audit: `task2_train_0014`)
- **Corrected examples:** `10`
- **Final cleaned examples:** `44` (`37` train in `data/processed/task2_train_clean.jsonl` + `7` dev in `data/processed/task2_dev_clean.jsonl`)
- **Final faithfulness audit counts:** `faithful=44`, `needs_correction=0`, `unsupported_claim=0`, `needs_manual_review=0`

## 2. Validation Summary

- **JSONL / Schema Validation:** **PASSED** (exact 9-key schema on all `44` records).
- **Passage word count range:** `535` – `1317` words (all within `500–1,500`).
- **Summary word count range:** `31` – `114` words (all `<= 120`).
- **Source traceability:** `44 / 44` records retain `source_document` and exact `source_page_start` / `source_page_end`.
- **Exact & near-duplicate leakage across train/dev:** `0` exact duplicates, `0` near-duplicates, `0` page overlaps.

## 3. Source-Document Distribution

| Source document | Examples |
| --- | ---: |
| `data/raw/dap_2020.pdf` | 12 |
| `data/raw/mod_annual_report_2024_25.pdf` | 19 |
| `data/raw/pib/2026-11-26_ndc_66th_course_convocation.txt` | 1 |
| `data/raw/pib/2026-11-29_diat_pune_15th_convocation.txt` | 1 |
| `data/raw/standing_committee_defence_18ls_report_19.pdf` | 11 |

## 4. Safety Review Outcome for `task2_train_0013`

- **`task2_train_0013`:** **Excluded.** Excluded conservatively after safety/scope review (describes FIC-I naval platform escort roles and BDMR).

## 5. Excluded Examples (`3`)

| Original ID | Source document | Reason |
| --- | --- | --- |
| `task2_train_0013` | `data/raw/mod_annual_report_2024_25.pdf` | Excluded conservatively after safety/scope review (describes FIC-I naval platform escort roles and BDMR). |
| `task2_train_0033` | `data/raw/standing_committee_defence_18ls_report_19.pdf` | Excluded because passage consists primarily of a garbled Hindi oral-evidence transcript and budget table without sufficient clean English prose. |
| `task2_train_0014` | `data/raw/standing_committee_defence_18ls_report_19.pdf` (pp. `25–29`) | Excluded after Qwen tokenizer & source audit: (1) passage consists of 4 dense multi-year budget tables (`35.0%` digits, inflating sequence to `5,471` Qwen tokens > `3,072`); (2) table extraction introduced artefacts (e.g., `6r` on p. `26`, split `Air`/`Force` headers); (3) `reference_summary` is defective (ends mid-header `Def.`, repeats footnote `(ii)` twice, and omits Section `1.33` Services budget tables). |

## 6. Corrected Examples (10)

| Original ID | Source document | Updated summary words | Fix applied |
| --- | --- | ---: | --- |
| `task2_train_0006` | `data/raw/dap_2020.pdf` | 54 | Replaced carried-over sub-clause `(b)` with complete Tier Vendor foreign-content prose sentences. |
| `task2_train_0007` | `data/raw/standing_committee_defence_18ls_report_19.pdf` | 60 | Removed mid-sentence fragment; started cleanly at CSS Phase-II sentence. |
| `task2_train_0011` | `data/raw/dap_2020.pdf` | 71 | Removed mid-sentence fragment; started cleanly at AoN validity and RFP issuance sentences. |
| `task2_train_0016` | `data/raw/standing_committee_defence_18ls_report_19.pdf` | 48 | Restored explicit Border Roads Organisation (BRO) subject alongside BE 2026-27 allocations. |
| `task2_train_0020` | `data/raw/mod_annual_report_2024_25.pdf` | 56 | Removed mid-sentence fragment; started cleanly at DGNCC executive committee mission. |
| `task2_train_0024` | `data/raw/dap_2020.pdf` | 31 | Removed mid-sentence fragment; started cleanly at Paragraph 21 IC compliance sentence. |
| `task2_train_0025` | `data/raw/mod_annual_report_2024_25.pdf` | 83 | Replaced unresolved pronoun `this` with explicit Canteen Stores Department (CSD) e-Commerce & ERP sentences. |
| `task2_train_0032` | `data/raw/dap_2020.pdf` | 58 | Removed mid-sentence fragment; started cleanly at SQR formulation requirements. |
| `task2_dev_0002` | `data/raw/mod_annual_report_2024_25.pdf` | 42 | Stripped garbled doubled-letter department banner before DGDE summary. |
| `task2_dev_0005` | `data/raw/dap_2020.pdf` | 60 | Removed mid-sentence fragment; started cleanly at Ab-initio Single Vendor Cases. |
