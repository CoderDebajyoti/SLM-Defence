# Test Set Contamination Report

## 1. Contamination Check Method
- **Page-level isolation:** Every PDF page used in `task1_test.jsonl` was checked against all pages in `task1_train.jsonl`, `task1_dev.jsonl`, `task1_train_clean.jsonl`, and `task1_dev_clean.jsonl`. Every PDF page range in `task2_test.jsonl` was checked against all pages in `task2_train.jsonl`, `task2_dev.jsonl`, `task2_train_clean.jsonl`, and `task2_dev_clean.jsonl`.
- **Text-level deduplication & near-duplicate check:** All normalized test contexts/passages (`re.sub(r'\W+', ' ', s.lower()).strip()`) were compared against all existing train/dev records for exact equality and `difflib.SequenceMatcher` similarity (`>= 0.80` for Task 1 sentences, `>= 0.85` for Task 2 passages).

## 2. Results
- **Task 1 (`50` items):** `0` page overlaps, `0` exact context duplicates, `0` near-duplicates (`>= 0.80`) against all Task 1 train/dev files.
- **Task 2 (`50` items):** `0` page overlaps, `0` exact passage duplicates, `0` near-duplicates (`>= 0.85`) against all Task 2 train/dev files.
- **Validation status:** **PASSED (100 / 100 items)**.
