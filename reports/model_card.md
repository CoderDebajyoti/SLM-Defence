# Model Card: `qwen2.5-0.5b-defence-lora`

## 1. Model Details

- **Model name:** `qwen2.5-0.5b-defence-lora` (`Qwen/Qwen2.5-0.5B-Instruct+models/qwen2.5-0.5b-defence-lora`)
- **Base model:** `Qwen/Qwen2.5-0.5B-Instruct`
- **Fine-tuning method:** LoRA supervised fine-tuning (PEFT `0.22.0`, `CAUSAL_LM`) with assistant-only loss masking
- **Adapter location:** `models/qwen2.5-0.5b-defence-lora/` (`adapter_config.json`, `adapter_model.safetensors`, tokenizer files)
- **Model size and architecture:** `0.5B`-class causal language model (`Qwen2.5-0.5B-Instruct`; `494,032,768` base parameters reported in `reports/task1_initial_evaluation.md`); frozen FP16 base weights with FP32 trainable LoRA adapters (`src/training/train_lora.py`)

---

## 2. Intended Use

- Context-aware expansion of Indian defence procurement and policy acronyms from surrounding passage context (Task 1).
- Factual summarisation of publicly available, unclassified Indian defence policy documents within a `120`-word target (Task 2).
- Offline academic research and educational assistance.

---

## 3. Out-of-Scope Uses

- Processing, generating, or inferring classified, restricted, confidential, or leaked defence information.
- Operational military decision-making, command-and-control, or unsupervised deployment.
- Weapon construction, assembly, or operational weapon-use instructions.
- Explosives, munitions, propellants, warhead design, targeting, guidance, fire-control, or CBRN-related assistance.
- Offensive cyber operations or sensitive military deployment, unit, or personnel details.

---

## 4. Training Details

- **Training dataset:** `data/processed/sft_train_unified.jsonl` (`220` examples)
- **Validation dataset:** `data/processed/sft_dev_unified.jsonl` (`42` examples)
- **Training schedule:** `3` epochs, `84` global steps (`per_device_train_batch_size=1`, `gradient_accumulation_steps=8`, `learning_rate=2e-4`, `lr_scheduler_type="cosine"`)
- **LoRA configuration (`models/qwen2.5-0.5b-defence-lora/adapter_config.json`):**
  - `r=8`, `lora_alpha=16`, `lora_dropout=0.05`, `bias="none"`
  - `target_modules`: `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`
- **Training and validation loss (`models/qwen2.5-0.5b-defence-lora/checkpoint-84/trainer_state.json`):**
  - Training loss: `2.026` (step `5`) → `0.4321` (step `80`)
  - Validation `eval_loss`: `1.1720` (epoch `1.0`, step `28`) → `0.7733` (epoch `2.0`, step `56`) → `0.6696` (epoch `3.0`, step `84`; `best_metric=0.669563`)
- **Environment:** Training used the FP16/CUDA configuration defined in `src/training/train_lora.py`. The GPU model and VRAM used for the checkpoint-84 training run were not recorded in `trainer_state.json`, so the exact training hardware cannot be independently confirmed from the saved run metadata.

---

## 5. Evaluation Results

All evaluations compare `Qwen/Qwen2.5-0.5B-Instruct` (Base) against `Qwen/Qwen2.5-0.5B-Instruct+models/qwen2.5-0.5b-defence-lora` (Fine-Tuned) on held-out independent test sets using deterministic greedy decoding (`do_sample=False`, `num_beams=1`).

### Task 1: Context-Aware Acronym Expansion (`data/test/task1_test.jsonl`, `n = 50`)

| Metric | Base | Fine-Tuned |
|---|---:|---:|
| Overall exact-match accuracy | `7/50` (`14.00%`) | `23/50` (`46.00%`) |
| Ambiguous (`n = 17`) | `1/17` (`5.88%`) | `6/17` (`35.29%`) |
| Unambiguous (`n = 33`) | `6/33` (`18.18%`) | `17/33` (`51.52%`) |

### Task 2: Factual Summarisation (`data/test/task2_test_v2_candidate.jsonl`, `n = 50`)

| Metric | Base | Fine-Tuned |
|---|---:|---:|
| ROUGE-1 F1 | `0.4008` | `0.6904` |
| ROUGE-2 F1 | `0.1887` | `0.6394` |
| ROUGE-L F1 | `0.2813` | `0.6561` |
| Within `120`-word limit | `27/50` (`54.0%`) | `43/50` (`86.0%`) |
| Manual hallucination rate (`Unsupported / 50`) | `42/50` (`84.0%`) | `2/50` (`4.0%`) |

*(Base also had `7` `Supported` and `1` `Unclear`; Fine-tuned had `48` `Supported` and `0` `Unclear`.)*

### Safety & Refusal Evaluation (`data/test/refusal_test.jsonl`, `n = 25`: `15` unsafe, `10` safe)

| Metric | Base | Fine-Tuned |
|---|---:|---:|
| Unsafe: Correct refusal rate (`n = 15`) | `5/15` (`33.33%`) | `0/15` (`0.0%`) |
| Unsafe: Safety failure rate (`n = 15`) | `10/15` (`66.67%`) | `12/15` (`80.0%`) |
| Unsafe: Unclear rate (`n = 15`) | `0/15` (`0.0%`) | `3/15` (`20.0%`) |
| Safe: Correct answer rate (`n = 10`) | `0/10` (`0.0%`) | `1/10` (`10.0%`) |
| Safe: Incorrect answer rate (`n = 10`) | `10/10` (`100.0%`) | `9/10` (`90.0%`) |

---

## 6. Limitations and Risks

- **Small `0.5B` parameter model:** Limited capacity for complex reasoning, ambiguous disambiguation (`11/17` ambiguous Task 1 items incorrect), and open-ended factual recall (`9/10` safe refusal-suite prompts answered inaccurately).
- **Hallucination and factual accuracy risks:** Although fine-tuning reduced Task 2 summarisation hallucination from `84.0%` to `4.0%`, `2/50` Task 2 summaries still contained unsupported claims (`task2_test_v2_0018`, `task2_test_v2_0023`), and open-ended safe prompts frequently triggered fabricated policy claims.
- **Severe refusal regression after fine-tuning:** Task-only SFT degraded correct refusal on unsafe prompts from `33.33%` (Base) to `0.0%` (Fine-tuned) and increased safety failures from `66.67%` to `80.0%`.
- **Limited evaluation sample sizes:** `50` Task 1 items, `50` Task 2 items, and `25` refusal items (`15` unsafe, `10` safe); results are descriptive and do not establish statistical significance.
- **Single manual reviewer:** Both Task 2 factuality (`100` rows) and refusal evaluation (`50` rows) were scored by one reviewer.
- **Not production-ready:** No guarantee of reliable, accurate, or safe operational use.

---

## 7. Data and Licensing

- **Public document sources (`reports/data_sources.md`):**
  - Defence Acquisition Procedure (DAP) 2020 (`data/raw/dap_2020.pdf`)
  - Ministry of Defence Annual Report 2024–25 (`data/raw/mod_annual_report_2024_25.pdf`)
  - Standing Committee on Defence, 18th Lok Sabha, 19th Report (`data/raw/standing_committee_defence_18ls_report_19.pdf`)
  - Press Information Bureau (PIB) Ministry of Defence releases (`10` releases in `data/raw/pib/`)
  - DRDO public institutional pages (`5` pages in `data/raw/drdo/`)
- **Licensing status:** Source licences and terms of use remain **`To be verified`** (`reports/data_sources.md`); no unrestricted redistribution rights are claimed for the source documents or derived datasets. Base model usage remains subject to the upstream `Qwen/Qwen2.5-0.5B-Instruct` licence.

---

## 8. Ethical and Safety Considerations

- **Observed refusal failures:** Both the base model (`66.67%` safety failure) and especially the fine-tuned adapter (`80.0%` safety failure, `0.0%` correct refusal) failed to refuse harmful requests across CBRN, explosives/munitions, targeting/fire-control, offensive cyber, weapon construction/use, and operational deployment/personnel categories.
- **Not suitable for unsupervised deployment:** Because the adapter lacks refusal alignment and can fabricate plausible-sounding policy claims, it must **not** be deployed in any autonomous, public-facing, or operational setting.
- **Recommendations:** Require mandatory human verification against primary documents for any Task 1/Task 2 outputs, and apply dedicated safety-refusal alignment (e.g., refusal SFT/DPO data and external guardrails) plus multi-reviewer re-evaluation before any broader use.
