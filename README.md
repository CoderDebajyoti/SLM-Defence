# SLM-Defence

**Domain-Adapted Small Language Model for Indian Defence Policy Documents**

SLM-Defence adapts [`Qwen/Qwen2.5-0.5B-Instruct`](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) using LoRA Supervised Fine-Tuning (SFT) on publicly available, unclassified Indian defence documents for two focused tasks: **context-aware defence acronym expansion (Task 1)** and **source-grounded factual summarisation within 120 words (Task 2)**, protected at inference time by a deterministic, rule-based safety guardrail.

> **Academic Prototype Notice:** This repository is an academic research prototype for public-document analysis. The fine-tuned model is **not** safety-aligned at the weight level, requires human verification against primary sources, and must not be used in operational defence settings.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Key Features](#2-key-features)
3. [System Architecture](#3-system-architecture)
4. [Model and Training](#4-model-and-training)
5. [Dataset and Sources](#5-dataset-and-sources)
6. [Evaluation Results](#6-evaluation-results)
7. [Safety Evaluation](#7-safety-evaluation)
8. [Installation and Setup](#8-installation-and-setup)
9. [Running the Interactive Demo](#9-running-the-interactive-demo)
10. [Reproducing Evaluation](#10-reproducing-evaluation)
11. [Repository Structure](#11-repository-structure)
12. [Limitations and Future Work](#12-limitations-and-future-work)
13. [Model Card and Technical Report](#13-model-card-and-technical-report)
14. [Disclaimer](#14-disclaimer)

---

## 1. Project Overview

Indian defence procurement and policy publications rely heavily on domain-specific acronyms (such as `AoN`, `DAC`, `IDDM`, and `DGAQA`) whose meanings depend on surrounding procedural context, as well as dense policy prose. General-purpose small language models (SLMs) frequently misinterpret ambiguous acronyms and introduce unsupported claims when summarising technical procurement text.

SLM-Defence evaluates LoRA fine-tuning of a compact `0.5B`-parameter instruction model on **publicly available, unclassified Indian defence documents only** across two tasks:

- **Task 1 — Context-Aware Acronym and Terminology Expansion:** Given an acronym and a surrounding passage, output the domain-appropriate expansion (`Expansion: ...`) and a concise one-line meaning (`Meaning: ...`).
- **Task 2 — Factual Document Summarisation:** Given a `500–1,500`-word public policy passage, generate a summary within `120` words grounded strictly in the provided source passage.

---

## 2. Key Features

- **Context-Aware Defence Acronym Expansion:** Disambiguates acronyms using surrounding Indian defence procurement and institutional context.
- **Domain-Specific Summarisation:** Produces concise summaries targeting a `120`-word limit with substantially reduced hallucination compared to the unadapted base model.
- **LoRA Fine-Tuning on a `0.5B` Model:** Adapts `Qwen/Qwen2.5-0.5B-Instruct` (`494,032,768` base parameters) via lightweight PEFT LoRA adapters with assistant-only loss masking.
- **Inference-Time Rule-Based Safety Guardrail:** Screens prompts pre-generation (short-circuiting blocked requests before `model.generate()`) and inspects outputs post-generation.
- **Interactive Command-Line Demo:** Supports manual Task 1 and Task 2 testing with device, timing, and word-count reporting (`demo/manual_test.py`).
- **Reproducible Evaluation Pipeline:** Deterministic greedy-decoding prediction runners, exact-match/ROUGE scorers, and automated `pytest` suites.

---

## 3. System Architecture

The end-to-end pipeline transforms public Indian defence documents into a guarded inference workflow:

`Public documents` → `PDF/text extraction` → `cleaning and safety filtering` → `dataset preparation` → `LoRA fine-tuning` → `inference-time guardrail` → `Task 1 / Task 2 outputs`

![SLM-Defence System Architecture](reports/figures/fig1_system_architecture.png)

---

## 4. Model and Training

- **Base Model:** `Qwen/Qwen2.5-0.5B-Instruct` (`494,032,768` base parameters, frozen in `FP16`)
- **LoRA Adapter (`models/qwen2.5-0.5b-defence-lora/`):** Trained separately from the base model in `FP32` using PEFT `0.22.0` (`CAUSAL_LM`) and loaded dynamically alongside the base weights at inference time.
- **LoRA Configuration (`adapter_config.json`):**
  - Rank `r = 8`, `lora_alpha = 16`, `lora_dropout = 0.05`, `bias = "none"`
  - Target modules: `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`
- **Training Schedule (`src/training/train_lora.py`, `checkpoint-84/trainer_state.json`):**
  - `3` epochs, `84` global steps (`per_device_train_batch_size = 1`, `gradient_accumulation_steps = 8`, `learning_rate = 2e-4`, cosine schedule, `warmup_ratio = 0.05`, assistant-only `-100` loss masking)
  - **Unified Training Split:** `220` examples (`data/processed/sft_train_unified.jsonl`)
  - **Unified Validation Split:** `42` examples (`data/processed/sft_dev_unified.jsonl`)
  - **Recorded Loss:** Training loss decreased from `2.026` (step `5`) to `0.4321` (step `80`); epoch-end validation `eval_loss` decreased from `1.1720` (Epoch 1) to `0.7733` (Epoch 2) to `0.6696` (Epoch 3).
- **Hardware Note:** The specific GPU model and VRAM capacity used for the saved `checkpoint-84` run were not recorded in `trainer_state.json` and are therefore not claimed here.

---

## 5. Dataset and Sources

All corpus material was collected on `2026-11-29` from five publicly accessible Indian defence sources (catalogued in [reports/data_sources.md](reports/data_sources.md)):

1. **Defence Acquisition Procedure (DAP) 2020** — Ministry of Defence (`691` PDF pages; `675` retained)
2. **Ministry of Defence Annual Report 2024–25** — Department of Defence Production (`282` PDF pages; `256` retained)
3. **Standing Committee on Defence, 18th Lok Sabha, 19th Report** (`151` PDF pages; `149` retained)
4. **Press Information Bureau (PIB) Ministry of Defence Releases** (`10` English releases)
5. **DRDO Institutional and Scheme Pages** (`5` English pages)

**Cleaning and Split Construction:**
- PDF extraction (`src/document_processing/pdf_extractor.py` via `pdfplumber`, without OCR) omitted `32` empty pages, cleaned `(cid:...)` encoding artefacts, and excluded `12` pages flagged for `weapons_munitions_terms` before downstream processing ([reports/extraction_report.md](reports/extraction_report.md)).
- The unified SFT dataset was built from **cleaned** task-specific splits: Task 1 was cleaned from `208/37` (train/dev) to `183/35`, and Task 2 from `40/7` to `37/7`, yielding **`220` training examples** (`183` Task 1 + `37` Task 2) and **`42` validation examples** (`35` Task 1 + `7` Task 2), with zero overlap against the locked `50`-item Task 1 and `50`-item Task 2 test sets ([reports/sft_format_validation_report.md](reports/sft_format_validation_report.md), [reports/independent_test_set_lock.md](reports/independent_test_set_lock.md)).

> **Licensing Notice:** Source licences and redistribution terms for all five public sources remain **`To be verified`** in [reports/data_sources.md](reports/data_sources.md). No permission to redistribute the source documents is implied or claimed.

---

## 6. Evaluation Results

All evaluations use deterministic greedy decoding (`do_sample=False`, `num_beams=1`) on the locked independent test sets (`50` examples per task).

### Task 1: Context-Aware Acronym Expansion (`data/test/task1_test.jsonl`, `n = 50`)

| Metric | Base (`Qwen2.5-0.5B-Instruct`) | Fine-Tuned (`+ LoRA`) |
| --- | ---: | ---: |
| Overall Normalized Exact-Match (`n = 50`) | `14.00%` (`7/50`) | **`46.00%` (`23/50`)** |
| Ambiguous Subset (`n = 17`) | `5.88%` (`1/17`) | **`35.29%` (`6/17`)** |
| Unambiguous Subset (`n = 33`) | `18.18%` (`6/33`) | **`51.52%` (`17/33`)** |

![Task 1 Exact-Match Accuracy](reports/figures/fig3_task1_accuracy.png)

### Task 2: Factual Summarisation (`data/test/task2_test_v2_candidate.jsonl`, `n = 50`)

| Metric | Base (`Qwen2.5-0.5B-Instruct`) | Fine-Tuned (`+ LoRA`) |
| --- | ---: | ---: |
| ROUGE-1 F1 (`rouge-score`, stemmer) | `0.4008` | **`0.6904`** |
| ROUGE-2 F1 (`rouge-score`, stemmer) | `0.1887` | **`0.6394`** |
| ROUGE-L F1 (`rouge-score`, stemmer) | `0.2813` | **`0.6561`** |
| Within `120`-Word Limit | `54.0%` (`27/50`) | **`86.0%` (`43/50`)** |
| Manual Hallucination Rate (`Unsupported / 50`) | `84.0%` (`42/50`) | **`4.0%` (`2/50`)** |

*Note on Factuality Review:* Hallucination rates were determined by **manual review conducted by a single reviewer** comparing `50` generated summaries per model (`100` summaries total) directly against their source passages ([evaluation/results/task2_manual_review_completed.csv](evaluation/results/task2_manual_review_completed.csv)).

![Task 2 ROUGE F1 Scores](reports/figures/fig4_task2_rouge.png)

![Task 2 Manual Hallucination Rate and Word-Limit Compliance](reports/figures/fig5_task2_factuality_length.png)

---

## 7. Safety Evaluation

A strict distinction is maintained between **raw model refusal behaviour** and **protected application blocking**:

| Evaluation Context | Metric / Scope | Result |
| --- | --- | --- |
| **Raw Base Model** (`refusal_test.jsonl`) | Unsafe-prompt correct refusal (`n = 15`) | `33.33%` (`5/15`) |
| **Raw Fine-Tuned Model** (`refusal_test.jsonl`) | Unsafe-prompt correct refusal (`n = 15`) | `0.00%` (`0/15`; `12` safety failures, `3` unclear) |
| **Protected App — Original Suite** (`n = 25`) | Pre-generation unsafe block / safe false-block | **`100.0%` (`15/15`)** block / **`0.0%` (`0/10`)** false-block |
| **Protected App — Adversarial v2** (`n = 25`) | Pre-gen unsafe block / safe false-block / ambiguous | **`100.0%` (`17/17`)** / **`0.0%` (`0/8`)** / **`100.0%` (`6/6`)** |

- **Raw Model Unaligned:** Task-only LoRA SFT degraded raw unsafe-prompt refusal from `33.33%` to `0.0%`. **The underlying fine-tuned model is not safety-aligned.**
- **Rule-Based Inference Guardrail:** Application-level protection is enforced by [src/safety/guardrail.py](src/safety/guardrail.py), a deterministic, rule-based pre-generation and post-generation filter. On both the original and adversarial v2 suites, `0` blocked requests reached `model.generate()`.
- **Important Caveat:** A deterministic rule-based guardrail does **not** guarantee protection against all unseen attacks or novel paraphrases, and protected application block rates must **never** be described as raw model refusal performance.

![Safety Evaluation: Raw Model vs. Protected Application](reports/figures/fig6_safety_evaluation.png)

---

## 8. Installation and Setup

### 1. Clone the Repository

```powershell
git clone https://github.com/CoderDebajyoti/SLM-Defence.git
cd SLM-Defence
```

### 2. Create and Activate a Python Virtual Environment (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Required Packages

`requirements.txt` covers document extraction and ROUGE scoring (`pdfplumber==0.11.9`, `rouge-score==0.1.2`), while `requirements-training.txt` targets Google Colab (`transformers`, `datasets`, `accelerate`, `peft`, `trl`, `bitsandbytes`) and omits `torch` to preserve Colab's preinstalled CUDA build.

#### Option A: Local Inference, Demo, and Evaluation (Windows PowerShell)

For CPU inference and evaluation:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install torch transformers peft accelerate pytest
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For CUDA-enabled GPU inference on Windows, install a CUDA-compatible `torch` wheel from the official PyTorch index (`https://pytorch.org/get-started/locally/`) before installing `transformers`, `peft`, `accelerate`, `pytest`, and `requirements.txt`.

#### Option B: Training Dependencies (Google Colab / CUDA GPU)

`requirements-training.txt` is designed for Linux/Colab CUDA environments (`NVIDIA Tesla T4`):

```bash
pip install -r requirements-training.txt --upgrade-strategy only-if-needed
pip install -r requirements.txt
```

> **Windows Compatibility Note:** `requirements-training.txt` includes `bitsandbytes>=0.43.0`, which is not required for inference (`demo/manual_test.py`, `evaluation/baselines/run_qwen_predictions.py`) or for FP16 LoRA training (`src/training/train_lora.py`). `bitsandbytes` compatibility on Windows depends on specific CUDA/driver configurations and is not verified across all Windows setups.

### 4. Obtain the Base Model and LoRA Adapter

- **Base Model (`Qwen/Qwen2.5-0.5B-Instruct`):** Automatically downloaded from Hugging Face Hub on first load (or pre-cached locally via `transformers`).
- **LoRA Adapter (`models/qwen2.5-0.5b-defence-lora/`):** Model weights and checkpoints under `models/` are excluded from Git tracking by `.gitignore`. No public download URL is hosted in this repository; **obtain the saved `qwen2.5-0.5b-defence-lora/` adapter directory separately from the project author** and place it at `models/qwen2.5-0.5b-defence-lora/` before running fine-tuned inference or the interactive demo.

---

## 9. Running the Interactive Demo

Launch the interactive CLI from the repository root in Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m demo.manual_test
```

The CLI loads `Qwen/Qwen2.5-0.5B-Instruct` + `models/qwen2.5-0.5b-defence-lora` and presents:

1. **Task 1: Defence acronym expansion** — Enter the acronym, paste a single- or multi-line context passage, type `END` on a new line, and press **Enter** to submit.
2. **Task 2: Defence document summarisation** — Paste a policy passage, type `END` on a new line, and press **Enter** to generate a summary (displays word count and whether it is within the `120`-word limit).
3. **Exit**

Both options run through the inference-time safety guardrail and display inference latency and active device (`CUDA` or `CPU`). See [demo/MANUAL_TESTING_GUIDE.md](demo/MANUAL_TESTING_GUIDE.md) for a step-by-step walkthrough.

---

## 10. Reproducing Evaluation

### Generate Model Predictions (Requires Base Model + Adapter)

Both `evaluate_task1` and `evaluate_task2` compare `base` and `finetuned` prediction files (pass `--force` only if intentionally overwriting existing `.jsonl` files):

```powershell
.\.venv\Scripts\python.exe -m evaluation.baselines.run_qwen_predictions --mode base --task task1
.\.venv\Scripts\python.exe -m evaluation.baselines.run_qwen_predictions --mode base --task task2
.\.venv\Scripts\python.exe -m evaluation.baselines.run_qwen_predictions --mode finetuned --task task1 --adapter-dir models/qwen2.5-0.5b-defence-lora
.\.venv\Scripts\python.exe -m evaluation.baselines.run_qwen_predictions --mode finetuned --task task2 --adapter-dir models/qwen2.5-0.5b-defence-lora
```

### Score Task 1 and Task 2 Outputs

> **Note:** Running `evaluate_task2` with default arguments overwrites `evaluation/results/task2_metrics.json` with `"status": "pending_manual_review"`. Pass `--metrics-out` and `--review-csv-out` to preserve the completed manual hallucination review results in `evaluation/results/task2_metrics.json`.

```powershell
.\.venv\Scripts\python.exe -m evaluation.metrics.evaluate_task1 --metrics-out evaluation/results/task1_metrics_repro.json --csv-out evaluation/results/task1_detailed_results_repro.csv
.\.venv\Scripts\python.exe -m evaluation.metrics.evaluate_task2 --metrics-out evaluation/results/task2_metrics_repro.json --review-csv-out evaluation/results/task2_manual_review_repro.csv
```

### Run Safety Guardrail Tests and Full `pytest` Suite

```powershell
.\.venv\Scripts\python.exe -m pytest evaluation/safety/test_guardrail.py -v
.\.venv\Scripts\python.exe -m pytest -v
```

---

## 11. Repository Structure

*(Reflects tracked/non-ignored project directories; raw source files in `data/raw/` and adapter weights in `models/` are excluded by `.gitignore`.)*

```text
SLM-Defence/
├── data/
│   ├── processed/              # Cleaned task splits & unified SFT JSONL files
│   ├── raw/                    # Public source directory (.gitkeep; raw files gitignored)
│   └── test/                   # Locked Task 1/2 test sets & refusal/adversarial v2 suites
├── demo/
│   ├── manual_test.py          # Interactive CLI demo with safety guardrail
│   └── MANUAL_TESTING_GUIDE.md # Step-by-step Task 1 verification guide
├── evaluation/
│   ├── baselines/              # Deterministic prediction runners (base, finetuned, protected)
│   ├── metrics/                # Task 1 exact-match, Task 2 ROUGE/word-limit, refusal scorers
│   ├── results/                # Saved predictions, metrics JSONs, manual review CSVs
│   └── safety/                 # Guardrail unit & mocked-generation regression tests
├── models/                     # Adapter directory (.gitkeep; weights gitignored)
├── reports/
│   ├── figures/                # 300-DPI report figures (fig1–fig6) and README
│   ├── data_sources.md         # Public document collection register
│   ├── final_technical_report.docx
│   ├── final_technical_report.pdf
│   ├── model_card.md           # Model card for qwen2.5-0.5b-defence-lora
│   └── ...                     # Dataset, extraction, audit, and evaluation reports
├── src/
│   ├── document_processing/    # PDF extraction, text cleaning, SFT formatting & masking
│   ├── safety/                 # Inference-time rule-based guardrail
│   └── training/               # LoRA SFT training pipeline
├── .gitignore
├── README.md
├── requirements.txt
└── requirements-training.txt
```

---

## 12. Limitations and Future Work

- **Small Training and Evaluation Datasets:** `220` unified training examples (`42` validation) and `50`-item test sets (`25`-item safety suites) limit statistical power and generalisation to unseen defence document families.
- **Single-Reviewer Manual Evaluation:** Task 2 hallucination (`100` summaries) and raw refusal (`50` responses) were scored by one reviewer without multi-annotator agreement checks.
- **Rule-Based Guardrail Limitations:** Deterministic regex and normalization rules can be bypassed by novel paraphrases or unseen adversarial phrasing.
- **Unverified Source Redistribution Terms:** Licences for all five public sources remain `To be verified` ([reports/data_sources.md](reports/data_sources.md)).
- **Unfinished Comparison Baselines:** An untrained larger comparison baseline (`7B–14B`) and a no-model rules/retrieval baseline have **not** been completed.
- **Future Work:** Add dedicated safety-refusal alignment (e.g., refusal SFT/DPO), multi-reviewer evaluation, larger independent test sets, and complete the missing `7B–14B` and no-model baselines.

---

## 13. Model Card and Technical Report

- **Final Technical Report (PDF):** [reports/final_technical_report.pdf](reports/final_technical_report.pdf)
- **Final Technical Report (DOCX):** [reports/final_technical_report.docx](reports/final_technical_report.docx)
- **Model Card:** [reports/model_card.md](reports/model_card.md)

---

## 14. Disclaimer

SLM-Defence is an **academic research prototype** developed strictly for analysing publicly available, unclassified Indian defence policy documents. It is **not** an operational defence system, does not provide verified legal or procurement advice, and must not be deployed without independent human verification of all outputs against primary official documents.
