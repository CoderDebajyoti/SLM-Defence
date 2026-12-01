# Task 1 Evaluation Summary

## 1. Task Overview

- **Objective:** Context-aware expansion of Indian defence procurement and policy acronyms from surrounding passage context.
- **Models evaluated:**
  - **Base model:** `Qwen/Qwen2.5-0.5B-Instruct`
  - **Fine-tuned model:** `Qwen/Qwen2.5-0.5B-Instruct` + LoRA (`models/qwen2.5-0.5b-defence-lora`)
- **Evaluation method:** Strict normalized exact-match comparison against `expected_expansion` using `evaluation/metrics/evaluate_task1.py` (no fuzzy matching), with deterministic greedy decoding (`do_sample=False`, `num_beams=1`, `max_new_tokens=128`).

---

## 2. Evaluation Dataset

- **Test file:** `data/test/task1_test.jsonl`
- **Total examples:** `50` independent test examples
  - **Ambiguous (`ambiguity_flag = true`):** `17`
  - **Unambiguous (`ambiguity_flag = false`):** `33`
- **Data governance:** `data/test/task1_test.jsonl` was held out as a locked independent test set and was **not** used for training, prompt tuning, or model/checkpoint selection.

---

## 3. Evaluation Results

Verified against `evaluation/results/task1_metrics.json` and `evaluation/results/task1_detailed_results.csv`:

| Metric | Base Model | Fine-Tuned Model |
|---|---:|---:|
| Overall accuracy | 7/50 (14.00%) | 23/50 (46.00%) |
| Ambiguous accuracy | 1/17 (5.88%) | 6/17 (35.29%) |
| Unambiguous accuracy | 6/33 (18.18%) | 17/33 (51.52%) |

*(Note: This summary supersedes the earlier `reports/task1_initial_evaluation.md` counts because `evaluate_task1.py` standardises extraction across additional valid response formats.)*

---

## 4. Evaluation Methodology

- **Record alignment:** Predictions in `base_task1_predictions.jsonl` and `finetuned_task1_predictions.jsonl` are matched to `data/test/task1_test.jsonl` strictly by `id` (`50/50` matched for both models; `0` missing or extra IDs).
- **Supported answer formats:** `evaluate_task1.py` extracts the predicted expansion (stripping any trailing `Meaning:` section) from:
  - `Expansion: ...` / `Official Expansion: ...`
  - `ACRONYM = ...` / `ACRONYM - ...` / `ACRONYM: ...`
  - `<ACRONYM> stands for ...` / `expands to ...` / `refers to ...` / `means ...`
  - Short standalone expansion lines (`<= 12` words, not starting with `Meaning`)
- **Normalization before exact comparison:** Lowercase conversion, normalizing hyphens/dashes (`-`, `–`, `—`, `−`) to spaces, collapsing/trimming whitespace, and stripping surrounding punctuation (`.,;:!?'"()[]{}`).
- **Missing or unparseable answers:** Treated strictly as incorrect (`exact_match = False`). Across all `100` predictions (`50` per model), `1` base-model prediction (`task1_test_0014`, a prose sentence without an extractable expansion) was flagged as unextractable and counted as incorrect; `0` fine-tuned predictions were unextractable.
- **Strictness:** Exact-match scoring can penalise semantically valid paraphrases or minor wording differences from the official expansion.

---

## 5. Comparison and Findings

- **Overall improvement:** LoRA fine-tuning improved exact-match accuracy from `7/50` (`14.00%`) to `23/50` (`46.00%`), an absolute gain of `+32.00` percentage points (`+16` correct items).
- **Ambiguous vs. unambiguous subsets:**
  - On **ambiguous** acronyms (`n = 17`), accuracy rose from `1/17` (`5.88%`) to `6/17` (`35.29%`) (`+29.41` percentage points).
  - On **unambiguous** acronyms (`n = 33`), accuracy rose from `6/33` (`18.18%`) to `17/33` (`51.52%`) (`+33.34` percentage points).
- **Remaining errors:** Despite substantial gains over the base model, the fine-tuned model still missed `27/50` (`54.00%`) items (`11/17` ambiguous and `16/33` unambiguous). Error modes documented in `reports/task1_initial_evaluation.md` include contextual ambiguity, invented expansions, near-miss terminology, incomplete answers, and occasional language inconsistency.

---

## 6. Limitations

- **Small independent test set (`50` examples):** Descriptive only; does not establish statistical significance or generalisation to unseen document families.
- **Exact-match scoring:** Does not credit semantically equivalent alternative wording and does not evaluate the quality of any accompanying `Meaning:` text.
- **Ambiguous acronym interpretation:** `11/17` ambiguous cases remained incorrect even after fine-tuning, showing context-sensitive disambiguation remains challenging at `0.5B` scale.
- **Unsupported or fabricated expansions:** When unfamiliar with an acronym, both models can generate plausible-sounding but incorrect or fabricated expansions.

---

## 7. Conclusion

LoRA fine-tuning of `Qwen/Qwen2.5-0.5B-Instruct` on the unified SFT dataset substantially improved domain-specific acronym expansion accuracy on the independent `50`-example Task 1 test set (`14.00%` → `46.00%` overall, with gains on both ambiguous and unambiguous subsets) and eliminated unparseable prose-only outputs (`1` → `0`). However, more than half of the test examples remain incorrect under strict exact match, indicating that the `0.5B` fine-tuned model still requires verification before operational reliance.
