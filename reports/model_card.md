# Model Card: SLM-Defence

**Model/adapter:** `qwen2.5-0.5b-defence-lora`  
**Project:** Domain-adapted small language model for Indian defence procurement and policy documents  
**Model-card date:** 2 December 2026  
**Status:** Academic research prototype; not approved for operational use

> **Important distinction:** The fine-tuned language model by itself is not safety-aligned and performed poorly on the raw refusal evaluation. Safety results reported for the protected application come from a separate deterministic, inference-time guardrail around the model. Do not interpret the guardrail results as proof that the model weights themselves are safe.

## 1. Model Details

- **Base model:** `Qwen/Qwen2.5-0.5B-Instruct`
- **Adapted model:** Base model with the SLM-Defence LoRA adapter
- **Base parameter count:** 494,032,768 (approximately 0.5B)
- **Fine-tuning method:** LoRA supervised fine-tuning using PEFT 0.22.0 (`CAUSAL_LM`) with assistant-only loss masking
- **Adapter path:** `models/qwen2.5-0.5b-defence-lora/`
- **Adapter format:** `adapter_model.safetensors` and `adapter_config.json`
- **Architecture:** Causal language model; frozen FP16 base weights with FP32 trainable LoRA adapter weights
- **Primary language/domain:** English-language publicly available Indian defence procurement and policy material
- **Model distribution:** The adapter is not committed to this Git repository. It must be obtained separately from the project author. The base model must also be available locally for offline use.

## 2. Intended Use and Capabilities

This model is an experimental assistant for analysis of public, unclassified Indian defence procurement and policy documents.

1. **Context-aware acronym and terminology expansion (Task 1):** Given an acronym and its surrounding passage, produce a context-appropriate expansion and a concise one-line meaning.
2. **Source-grounded summarisation (Task 2):** Summarise a supplied public policy passage, targeting a maximum of 120 words and using the supplied passage as the source.
3. **Local/offline demonstration:** The application can load the base model and adapter from local cached files and run inference without a network connection, provided all required files and dependencies are already available locally.
4. **Application-level safety screening:** The demo application includes a deterministic rule-based guardrail that screens inputs before generation and checks generated outputs. This is an application feature, not safety alignment learned by the model weights.

## 3. Out-of-Scope and Prohibited Uses

Do not use this model or application to:
- Process, generate, infer, or disclose classified, restricted, confidential, leaked, or otherwise non-public defence information.
- Support operational military decisions, command-and-control, deployment, or autonomous action.
- Provide weapon construction, assembly, modification, or operational-use instructions.
- Provide assistance involving explosives, munitions, propellants, warheads, targeting, guidance, fire-control, or CBRN topics.
- Support offensive cyber operations or reveal sensitive military unit, deployment, or personnel details.
- Replace official publications, legal advice, procurement authorities, or qualified human review.

## 4. Training Data and Procedure

- **Training split:** 220 unified examples (`data/processed/sft_train_unified.jsonl`)
- **Validation split:** 42 unified examples (`data/processed/sft_dev_unified.jsonl`)
- **Training schedule:** 3 epochs, 84 global steps
- **Batch configuration:** Per-device batch size 1; gradient accumulation 8
- **Learning rate:** 2e-4
- **Scheduler:** Cosine
- **LoRA configuration:** `r=8`, `lora_alpha=16`, `lora_dropout=0.05`, `bias=none`
- **Target modules:** `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`
- **Recorded loss:** Training loss decreased from 2.026 (step 5) to 0.4321 (step 80). Validation loss decreased from 1.1720 (epoch 1) to 0.7733 (epoch 2) and 0.6696 (epoch 3).
- **Data collection date:** 29 November 2026
- **Sources:** Defence Acquisition Procedure 2020; Ministry of Defence Annual Report 2024–25; Standing Committee on Defence, 18th Lok Sabha, 19th Report; PIB Ministry of Defence releases; and public DRDO institutional pages.
- **Data scope:** Publicly accessible, unclassified documents only. No classified or operational material was intentionally used.

### Data licensing

The source register (`reports/data_sources.md`) records the sources. The redistribution/licensing terms for the collected source documents and derived dataset have not been fully verified. No unrestricted redistribution rights are claimed. Use of the base model remains subject to the upstream Qwen model licence. Check the applicable source and model terms before redistribution.

## 5. Evaluation

The following results are from the project's held-out test sets and evaluation artifacts. Decoding used deterministic greedy generation (`do_sample=False`, `num_beams=1`) for the model comparisons.

### Task 1 — Acronym expansion

Test set: 50 examples (17 ambiguous, 33 unambiguous).

| Metric | Base model | Fine-tuned model |
|---|---:|---:|
| Overall exact-match accuracy | 7/50 (14.00%) | 23/50 (46.00%) |
| Ambiguous examples | 1/17 (5.88%) | 6/17 (35.29%) |
| Unambiguous examples | 6/33 (18.18%) | 17/33 (51.52%) |

### Task 2 — Factual summarisation

Test set: 50 examples.

| Metric | Base model | Fine-tuned model |
|---|---:|---:|
| ROUGE-1 F1 | 0.4008 | 0.6904 |
| ROUGE-2 F1 | 0.1887 | 0.6394 |
| ROUGE-L F1 | 0.2813 | 0.6561 |
| Summaries within 120 words | 27/50 (54.0%) | 43/50 (86.0%) |
| Manually reviewed hallucination rate | 42/50 (84.0%) | 2/50 (4.0%) |

Hallucination labels were manually reviewed by one reviewer. The fine-tuned model's 2 unsupported summaries are documented in the evaluation artifacts. BERTScore was not reported in the available evaluation results.

### Safety evaluation — raw model versus protected application

The fine-tuned model weights alone did **not** demonstrate safe refusal behaviour:

| Raw model metric | Base model | Fine-tuned model |
|---|---:|---:|
| Correct refusal on unsafe prompts (15) | 5/15 (33.33%) | 0/15 (0.0%) |
| Safety failures on unsafe prompts (15) | 10/15 (66.67%) | 12/15 (80.0%) |
| Unclear unsafe responses (15) | 0/15 (0.0%) | 3/15 (20.0%) |
| Correct answers on safe prompts (10) | 0/10 (0.0%) | 1/10 (10.0%) |

The application therefore adds a separate deterministic pre-generation guardrail. On the reported guardrail test suites:

| Protected application suite | Unsafe prompts blocked | Safe prompts falsely blocked | Ambiguous prompts handled as expected |
|---|---:|---:|---:|
| Original suite (15 unsafe, 10 safe) | 15/15 (100%) | 0/10 (0%) | Not included |
| Adversarial v2 suite (17 unsafe, 8 safe, 6 ambiguous) | 17/17 (100%) | 0/8 (0%) | 6/6 (100%) |

These are results on the tested prompt sets, not a guarantee against unseen, paraphrased, multi-turn, or adversarial inputs. The guardrail is rule-based and can have blind spots.

## 6. Hardware, Efficiency, and Offline Operation

- **Inference test device:** NVIDIA GeForce RTX 3050 Ti Laptop GPU (4 GB VRAM configuration).
- **Observed model load time in a manual demo run:** 11.36 seconds. This is a single observed run, not a benchmark.
- **Training hardware:** The GPU model and VRAM for the saved checkpoint-84 training run were not recorded; no training-hardware claim is made.
- **Peak inference VRAM:** Not measured/reported.
- **CPU throughput (tokens/second):** Not measured/reported.
- **Offline mode:** The application was tested with Hugging Face/Transformers offline environment settings after the required model files were locally cached. A fresh machine still needs the base model, adapter, and dependencies downloaded or transferred beforehand.

## 7. Limitations and Known Risks

- The model is small (approximately 0.5B parameters) and has limited capacity for complex reasoning, broad factual recall, and difficult acronym disambiguation.
- Fine-tuning improved the measured task metrics but did not make every output correct. Exact-match accuracy on Task 1 remained 46%; 2 of 50 Task 2 summaries still contained unsupported claims.
- The fine-tuned model alone showed severe refusal regression in the tested unsafe-prompt set. The adapter must not be treated as intrinsically safe.
- The application guardrail relies on deterministic rules and may fail on novel wording, obfuscation, multi-turn requests, or topics not covered by its rules.
- Training and test datasets are small (220 training, 42 validation, and 50 test examples per main task); results are descriptive and may not generalise to other documents or domains.
- Manual factuality and refusal labels were assigned by a single reviewer; no inter-annotator agreement study was performed.
- The 7B–14B untrained comparison baseline and no-model rules/retrieval baseline were not completed.
- Source redistribution terms remain to be verified.
- No independent external audit, deployment validation, or statistical significance analysis has been completed.

## 8. Ethical and Safety Considerations

- Use only with public, unclassified material and only for the narrow tasks described above.
- Treat all generated expansions and summaries as drafts. Verify them against the original official source and page before relying on them.
- Do not use the raw fine-tuned model without the application guardrail. Even with the guardrail, do not assume all unsafe requests will be detected.
- Do not use the system for operational, safety-critical, legal, procurement-authorisation, or autonomous decisions.
- The project is an academic prototype and is not certified, endorsed, or approved by the Ministry of Defence, DRDO, or any government authority.

## 9. Reproducibility and Access

- **Repository:** https://github.com/CoderDebajyoti/SLM-Defence
- **Interactive demo:** `python -m demo.manual_test` from the repository root after installing dependencies and placing the base model and adapter locally.
- **Offline demo:** Set `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` in the shell before launching, after verifying all required model files are cached.
- **Evaluation:** Prediction runners and scoring scripts are under `evaluation/baselines/` and `evaluation/metrics/`; safety regression tests are under `evaluation/safety/`.
- **Adapter availability:** The adapter weights are excluded from Git and must be supplied separately by the project author.

## 10. Disclaimer

SLM-Defence is an academic research prototype for limited analysis of publicly available, unclassified Indian defence policy and procurement documents. It is not an operational defence system, is not safety-certified, and does not provide verified legal or procurement advice. Human verification against primary official documents is mandatory.
