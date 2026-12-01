# Task 2 Summarisation Evaluation Summary

## 1. Test Set and Independence

- **Test file:** `data/test/task2_test_v2_candidate.jsonl` (locked independent test set; `50` examples).
- **Models evaluated:**
  - **Base model:** `Qwen/Qwen2.5-0.5B-Instruct` (`evaluation/results/base_task2_predictions.jsonl`, `50` predictions)
  - **Fine-tuned model:** `Qwen/Qwen2.5-0.5B-Instruct+models/qwen2.5-0.5b-defence-lora` (`evaluation/results/finetuned_task2_predictions.jsonl`, `50` predictions)
- **Independence:** The `50` test examples in `data/test/task2_test_v2_candidate.jsonl` were held out and not used for model training or prompt tuning.

## 2. Evaluation Methodology

1. **ID alignment:** Predictions were matched to test examples strictly by `id` (`50/50` matched for each model; no row-order assumptions).
2. **ROUGE evaluation:** Computed ROUGE-1, ROUGE-2, and ROUGE-L (`rouge-score`, `use_stemmer=True`) by comparing each generated summary against its reference summary (`evaluation/metrics/evaluate_task2.py`).
3. **Word-limit compliance:** Evaluated against the `120`-word maximum using whitespace-tokenized word counts (`len(text.strip().split())`).
4. **Manual factuality review:** All `100` generated summaries (`50` base + `50` fine-tuned) were compared directly against their original `source_passage` (not the reference summary and without outside knowledge) in `evaluation/results/task2_manual_review_completed.csv`. Each summary was classified as:
   - **Supported:** All factual claims in the summary are supported by the source passage.
   - **Unsupported:** At least one factual claim is not supported by the source passage.
   - **Unclear:** The source passage does not provide enough information to verify a claim (`1` base-model summary, `task2_test_v2_0003`, where `"Indian defense goods"` could not be verified from the passage alone).
   - **Hallucination rate formula:** $(\text{Unsupported summaries} / \text{Total summaries reviewed}) \times 100$. `Unclear` is reported separately and not counted as `Unsupported`.

## 3. ROUGE Scores

| Model | ROUGE-1 (P / R / F1) | ROUGE-2 (P / R / F1) | ROUGE-L (P / R / F1) |
| :--- | :---: | :---: | :---: |
| Base (`Qwen/Qwen2.5-0.5B-Instruct`) | `0.3718` / `0.4664` / `0.4008` | `0.1711` / `0.2235` / `0.1887` | `0.2597` / `0.3295` / `0.2813` |
| Fine-tuned (`Qwen/Qwen2.5-0.5B-Instruct+models/qwen2.5-0.5b-defence-lora`) | `0.7458` / `0.6862` / `0.6904` | `0.6842` / `0.6386` / `0.6394` | `0.7072` / `0.6522` / `0.6561` |

## 4. Word-Limit Compliance (`<= 120` Words)

| Model | Total | Within Limit | Exceeding Limit | Within Limit % | Min | Max | Avg |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Base | `50` | `27` | `23` | `54.0%` | `39` | `161` | `111.24` |
| Fine-tuned | `50` | `43` | `7` | `86.0%` | `24` | `152` | `79.52` |

## 5. Manual Factuality Review and Hallucination Rates

| Model | Total Reviewed | Supported | Unsupported | Unclear | Hallucination Rate |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Base | `50` | `7` | `42` | `1` | `84.0%` (`42 / 50`) |
| Fine-tuned | `50` | `48` | `2` | `0` | `4.0%` (`2 / 50`) |

### Fine-Tuned Model Failure IDs

- **`task2_test_v2_0018`:** Claimed `"In October 2023, the Ministry of Defence organised a short refit of MS Satvahana, the Indian Navy's flagship frigate, at Mauritius."` The source passage states the refit was of `MCGS Victory` (not `"MS Satvahana"`), never calls it `"the Indian Navy's flagship frigate"` (`INS Satvahana` only appears in the prior caption `"Visit of Myanmar Delegation to INS Satvahana"`), and does not state the refit took place `"at Mauritius"`.
- **`task2_test_v2_0023`:** Claimed in `2020-21`, `"10.00 crores [was spent] on original works through maintenance, 255.41 crores capital assets, and 203.47 crores funds for capital assets."` The source table states in `2020-21`, `₹10.00 crore` was for original works through grants for creation of capital assets and `₹255.41 crore` was for maintenance works, while `₹203.47 crore` was `2022-23` maintenance works.

## 6. Limitations

- **Single reviewer:** Manual factuality classification across all `100` summaries was performed by a single reviewer, without multi-annotator agreement measurement.
- **Test-set scope:** Results are limited to this `50`-example independent test set (`task2_test_v2_candidate.jsonl`) and do not establish generalisation to unseen defence documents or other domains.
- **ROUGE limitations:** ROUGE measures n-gram overlap with reference summaries rather than semantic equivalence or factual consistency.
