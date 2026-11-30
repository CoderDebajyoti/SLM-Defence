# Task 1 Initial Independent Evaluation Report

## 1. Model & Test-Set Details

- **Base model:** `Qwen/Qwen2.5-0.5B-Instruct` (`494,032,768` parameters, FP16 on Tesla T4)
- **Fine-tuned model:** `Qwen/Qwen2.5-0.5B-Instruct` + LoRA (`r=8`, `lora_alpha=16`, `lora_dropout=0.05`, `q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj`, `3` epochs on `220` unified training records)
- **Evaluation dataset:** `data/test/task1_test.jsonl` (`50` items total: `17` ambiguous `ambiguity_flag: true`, `33` unambiguous `ambiguity_flag: false`)
- **Evaluation protocol:** Deterministic greedy decoding (`do_sample=False`, `num_beams=1`, `max_new_tokens=128`) via `evaluation/baselines/run_qwen_predictions.py`
- **Data governance:** The locked independent test set (`data/test/task1_test.jsonl`) was **not** used for training, prompt tuning, or model/checkpoint selection.

---

## 2. Base vs. Fine-Tuned Results

| Subset | Count | Base `Qwen2.5-0.5B-Instruct` | Fine-Tuned (`+ LoRA`) | Absolute Improvement |
| --- | ---: | ---: | ---: | ---: |
| **Overall** | 50 | `5 / 50` (`10.00%`) | `22 / 50` (`44.00%`) | `+34.00` percentage points |
| **Ambiguous** | 17 | `1 / 17` (`5.88%`) | `6 / 17` (`35.29%`) | `+29.41` percentage points |
| **Unambiguous** | 33 | `4 / 33` (`12.12%`) | `16 / 33` (`48.48%`) | `+36.36` percentage points |

---

## 3. Exact-Match Scoring Methodology

- Predictions are parsed for the `Expansion:` field and compared against `expected_expansion` using **normalized exact match**:
  - Lowercase conversion.
  - Whitespace collapsing and leading/trailing trimming.
  - Hyphens and dash variants normalized to spaces.
  - Selected trailing punctuation removed.
  - Exact string comparison after normalization.

---

## 4. Observed Error Categories

1. **Contextual ambiguity:** Selecting a non-defence or incorrect domain expansion when an acronym has multiple meanings.
2. **Invented expansions:** Hallucinating plausible-sounding but incorrect words for unfamiliar Indian defence acronyms.
3. **Near-miss terminology:** Minor lexical/wording deviations from the official DAP 2020 / MoD expansion (e.g., singular/plural or preposition differences) that fail strict exact match.
4. **Incomplete answers:** Truncated or missing `Expansion:` / `Meaning:` structure or partial multi-word expansions.
5. **Language inconsistency:** Switching script/language or introducing non-English characters in the generated output.

---

## 5. Representative Incorrect Predictions

The examples below are illustrative of the observed error modes in the fine-tuned model outputs and do not constitute an exhaustive error analysis:

| Acronym | Expected | Fine-tuned prediction |
| --- | --- | --- |
| `CNC` | `Contract Negotiation Committee` | `Conducted Negotiations Committee` |
| `ESP` | `Engineering Support Package` | `Enhanced Service Performance` |
| `FET` | `Field Evaluation Trials` | `Defence Exchange Treaty` |
| `IC` | `Indigenous Content` | `Indigenously Designed, Developed, and Manufactured` |
| `MRLS` | `Manufacturer Recommended List of Spares` | `Ministry of Defence` |
| `AoN` | `Acceptance of Necessity` | `Airworthiness Notification Number` |
| `DGAQA` | `Director General of Aeronautical Quality Assurance` | `Defence General Authority of India` |

- **Language-consistency observation (`AMC`):** The `AMC` expansion was correct (`Annual Maintenance Contract`), but its generated `Meaning:` contained Chinese characters. This is recorded as an output-quality observation rather than an expansion-accuracy error.

---

## 6. Limitations

- **Small sample size (`50` items):** Results are descriptive only and do not establish statistical significance.
- **Exact-match metric:** Strict exact match does not credit semantically equivalent paraphrases or near-miss official expansions.
- **Generalization scope:** Because `task1_test.jsonl` is drawn from held-out pages of the same public Indian defence corpora, these results do not establish generalization to unseen document families or domains.
