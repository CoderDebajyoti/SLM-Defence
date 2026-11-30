# Qwen2.5-0.5B-Instruct Deterministic Prediction Runner

`evaluation/baselines/run_qwen_predictions.py` generates deterministic predictions (`do_sample=False`, `num_beams=1`) for both `base` (`Qwen/Qwen2.5-0.5B-Instruct`) and `finetuned` (LoRA adapter) modes on Task 1 (`max_new_tokens=128`) and Task 2 (`max_new_tokens=200`).

## Colab Usage

1. Run **base** predictions:
```bash
python -m evaluation.baselines.run_qwen_predictions --mode base --task task1
python -m evaluation.baselines.run_qwen_predictions --mode base --task task2
```

2. Run **finetuned** predictions (pointing `--adapter-dir` to the saved LoRA checkpoint directory):
```bash
python -m evaluation.baselines.run_qwen_predictions --mode finetuned --task task1 --adapter-dir models/qwen2.5-0.5b-defence-lora
python -m evaluation.baselines.run_qwen_predictions --mode finetuned --task task2 --adapter-dir models/qwen2.5-0.5b-defence-lora
```

## Outputs

Predictions are saved without reference answers to:
- `evaluation/results/base_task1_predictions.jsonl`
- `evaluation/results/base_task2_predictions.jsonl`
- `evaluation/results/finetuned_task1_predictions.jsonl`
- `evaluation/results/finetuned_task2_predictions.jsonl`
