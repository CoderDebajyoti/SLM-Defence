# Qwen2.5-0.5B-Instruct Deterministic Prediction Runner

This directory provides the reproducible prediction runner for the SLM-Defence base-model and LoRA-fine-tuned comparisons.

The runner is implemented in [`run_qwen_predictions.py`](./run_qwen_predictions.py). It:

- Loads `Qwen/Qwen2.5-0.5B-Instruct` from the local Hugging Face cache or a configured local model directory.
- Supports an unmodified `base` mode and a `finetuned` PEFT-LoRA mode.
- Uses deterministic greedy decoding: `do_sample=False` and `num_beams=1`.
- Uses `128` new tokens for Task 1 and `200` new tokens for Task 2.
- Applies the project system prompt and task instructions from `src/document_processing/sft_formatter.py`.
- Excludes reference answers and source-metadata labels from generated predictions.
- Refuses to overwrite an existing output unless `--force` is explicitly supplied.

No online model download is performed by this runner. Set up the local base model and adapter before execution.

## Supported Tasks

| Task | Default input | Maximum new tokens | Default output |
|---|---|---:|---|
| `task1` | `data/test/task1_test.jsonl` | 128 | `evaluation/results/base_task1_predictions.jsonl` or `evaluation/results/finetuned_task1_predictions.jsonl` |
| `task2` | `data/test/task2_test_v2_candidate.jsonl` | 200 | `evaluation/results/base_task2_predictions.jsonl` or `evaluation/results/finetuned_task2_predictions.jsonl` |

The Task 1 test set contains 50 locked examples. The project Task 2 test set contains 50 locked examples.

## Prerequisites

Install the local inference dependencies from the repository root:

```powershell
python -m pip install torch transformers peft accelerate huggingface_hub
python -m pip install -r requirements.txt
```

Ensure that one of the following base-model sources is available:

- The `Qwen/Qwen2.5-0.5B-Instruct` model cached locally by Hugging Face.
- A local model directory supplied through `SLM_DEFENCE_BASE_MODEL_DIR`.

For finetuned inference, provide a PEFT adapter directory containing `adapter_config.json` and `adapter_model.safetensors`. The default is `models/qwen2.5-0.5b-defence-lora/`.

## Local-Only Configuration

The runner sets `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` before loading Transformers components. It also requests `snapshot_download(..., local_files_only=True)` when using the default Hugging Face model ID.

Configure a local base-model directory on Windows PowerShell:

```powershell
$env:SLM_DEFENCE_BASE_MODEL_DIR = "C:\models\Qwen2.5-0.5B-Instruct"
```

The environment variable is optional when the model ID is already present in the Hugging Face local cache.

## Command-Line Interface

```text
--mode {base,finetuned}       Required model mode
--task {task1,task2}          Required evaluation task
--adapter-dir PATH            LoRA adapter directory (default: models/qwen2.5-0.5b-defence-lora)
--input-path PATH             Optional test JSONL input
--output-path PATH            Optional prediction JSONL output
--force                       Permit overwriting an existing output
```

## Windows PowerShell Usage

Run from the repository root.

## Colab Usage

The following commands also work in Google Colab after installing the training/inference dependencies and making the repository, test data, and adapter available to the runtime.

### 1. Generate Base-Model Predictions

```bash
python -m evaluation.baselines.run_qwen_predictions --mode base --task task1
python -m evaluation.baselines.run_qwen_predictions --mode base --task task2
```

### 2. Generate Fine-Tuned Predictions

Point `--adapter-dir` to the saved adapter directory. The completed model directory is preferred for final evaluation.

```bash
python -m evaluation.baselines.run_qwen_predictions --mode finetuned --task task1 --adapter-dir models/qwen2.5-0.5b-defence-lora
python -m evaluation.baselines.run_qwen_predictions --mode finetuned --task task2 --adapter-dir models/qwen2.5-0.5b-defence-lora
```

An intermediate checkpoint can be selected explicitly, for example:

```bash
python -m evaluation.baselines.run_qwen_predictions --mode finetuned --task task1 --adapter-dir models/qwen2.5-0.5b-defence-lora/checkpoint-56
```

Checkpoint-56 is not the completed three-epoch adapter and should not be substituted without documenting that scope.

### 3. Use Custom Inputs or Outputs

```powershell
python -m evaluation.baselines.run_qwen_predictions `
  --mode finetuned `
  --task task1 `
  --adapter-dir models/qwen2.5-0.5b-defence-lora `
  --input-path data/test/task1_test.jsonl `
  --output-path evaluation/results/finetuned_task1_predictions.jsonl `
  --force
```

Without `--force`, an existing output file raises `FileExistsError` and is not overwritten.

## Prompt Construction

### Task 1

The runner builds a Task 1 user message containing:

- The project acronym-expansion instruction
- The target acronym
- The surrounding passage

### Task 2

The runner builds a Task 2 user message containing:

- The project summarisation instruction
- The supplied source passage

Both tasks are rendered through `tokenizer.apply_chat_template()` with the system prompt and a generation prompt.

## Output Format

Each output is JSON Lines (`.jsonl`). One line is written per test record:

```json
{
  "id": "task1_001",
  "task_type": "acronym_expansion",
  "model_name": "Qwen/Qwen2.5-0.5B-Instruct+models/qwen2.5-0.5b-defence-lora",
  "prediction": "Expansion: ...\nMeaning: ...",
  "generation_settings": {
    "do_sample": false,
    "num_beams": 1,
    "max_new_tokens": 128,
    "eos_token_id": 151645,
    "pad_token_id": 151643,
    "model_mode": "finetuned",
    "adapter_path": "models/qwen2.5-0.5b-defence-lora"
  }
}
```

For Task 2, `task_type` is `summarisation`. The example IDs and token IDs are illustrative and may differ according to the locally loaded tokenizer.

Default prediction files:

- `evaluation/results/base_task1_predictions.jsonl`
- `evaluation/results/base_task2_predictions.jsonl`
- `evaluation/results/finetuned_task1_predictions.jsonl`
- `evaluation/results/finetuned_task2_predictions.jsonl`

Reference answers are intentionally not included in prediction output. Do not edit prediction files before scoring unless the change is documented and reproducible.

## Scoring

From the repository root:

```powershell
python -m evaluation.metrics.evaluate_task1
python -m evaluation.metrics.evaluate_task2
```

Task 1 reports normalized exact match and disaggregated ambiguous/unambiguous accuracy. Task 2 reports ROUGE-1, ROUGE-2, ROUGE-L, 120-word-limit compliance, and manual-review fields where available.

## Validation and Failure Behaviour

The runner:

- Rejects missing input files and empty datasets.
- Rejects missing or duplicate record IDs.
- Rejects unsupported task or mode values.
- Rejects missing local base-model or adapter directories.
- Requires an `adapter_config.json` for finetuned mode.
- Requires the tokenizer padding token to be distinct from the EOS token.
- Rechecks that the prediction count equals the input-record count.
- Raises an error for an empty generation.

## Related Documentation

- [Project README](../../../README.md)
- [Project model card](../../../reports/model_card.md)
- [Checkpoint-56 README](../../../models/qwen2.5-0.5b-defence-lora/checkpoint-56/README.md)
- [Training pipeline](../../../src/training/train_lora.py)
