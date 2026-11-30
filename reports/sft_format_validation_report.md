# Unified SFT Format & Validation Report

## 1. Output Files & Record Counts

- **Formatter & loss-masking module:** `src/document_processing/sft_formatter.py`
- **Unified train split (`data/processed/sft_train_unified.jsonl`):** `220` records (`183` `acronym_expansion` + `37` `summarisation`; `task2_train_0014` excluded after Qwen tokenizer & source audit)
- **Unified dev split (`data/processed/sft_dev_unified.jsonl`):** `42` records (`35` `acronym_expansion` + `7` `summarisation`, unchanged)
- **Original clean datasets:** `task1_train_clean.jsonl` (`183`), `task1_dev_clean.jsonl` (`35`), `task2_dev_clean.jsonl` (`7`) unchanged; `task2_train_clean.jsonl` (`37`) has `task2_train_0014` removed.

## 2. Schema & Metadata Validation

- **Required 9-key schema:** `id`, `task_type`, `instruction`, `input`, `output`, `source_document`, `source_page_start`, `source_page_end`, `verification_status` — **PASSED** on all `262` records (`220` train + `42` dev).
- **`verification_status` preservation:** `262 / 262` records preserve `verification_status` (`"verified"`).
- **Null page handling:** Missing PDF page numbers are preserved as JSON `null` (`18` train records: `16` Task 1 + `2` Task 2; `2` dev records: `2` Task 1). For Task 1, `source_page` is mapped identically to both `source_page_start` and `source_page_end`.
- **Exact text preservation:**
  - Task 1 `expected_expansion` and `expected_meaning` match `task1_*_clean.jsonl` verbatim (`100%`).
  - Task 2 `source_passage` and `reference_summary` match `task2_*_clean.jsonl` verbatim (`100%`).
- **Train / Dev / Test separation:** `0` ID or record overlap between `sft_train_unified.jsonl`, `sft_dev_unified.jsonl`, and `data/test/task{1,2}_test.jsonl`.

## 3. Assistant-Only Loss Masking Verification

- Implemented `tokenize_with_assistant_loss_mask(unified_record, tokenizer, max_length=2048)` in `src/document_processing/sft_formatter.py`.
- Masks all `system`, `user`, and assistant-header prefix tokens with `-100` (`IGNORE_INDEX`) after verifying exact token-prefix alignment between `apply_chat_template(messages[:-1], add_generation_prompt=True)` and `apply_chat_template(messages, add_generation_prompt=False)`.
- **Offline verification:** **PASSED** across sample Task 1 and Task 2 train/dev records using `OfflineMockChatTokenizer` — decoded unmasked label tokens equal `f"{record['output']}<|im_end|>\n"` with `0` unmasked prompt tokens.

## 4. AoN Factual Correction & Verification (`DAP 2020` pp. `42–43`, `166`, `351`)

- **Verified distinction in `data/raw/dap_2020.pdf`:**
  - **Pages `42–43` (Chapter II, Paras 21–23):** `Acceptance of Necessity (AoN)` is accorded by the **SPB** (`<= ₹300 crore`), **DPB** (`> ₹300 crore` up to `₹500 crore`), or **DAC** (`> ₹500 crore`) for operational necessity and categorisation (with estimated AoN cost).
  - **Pages `166` & `351` (Chapter III, Para 36):** **Financial sanction** / CFA approval is a separate subsequent step under delegated financial powers.
- **Correction applied:** Updated `AoN` meaning to `"Formal approval of operational necessity and acquisition categorisation (with estimated AoN cost) accorded by the SPB, DPB, or DAC to initiate a capital acquisition case."` in:
  - `data/processed/acronym_candidates_final.jsonl` (`AoN`)
  - `data/processed/task1_train_clean.jsonl` (`task1_train_0001`, `task1_train_0002`)
  - `data/processed/task1_dev_clean.jsonl` (`task1_dev_0009`)
  - `data/test/task1_test.jsonl` (`task1_test_0011`)
  - Regenerated `data/processed/sft_train_unified.jsonl` and `data/processed/sft_dev_unified.jsonl` via `python -m src.document_processing.sft_formatter` and re-verified all schema, verbatim, separation, and assistant-only loss masking checks.
