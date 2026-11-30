"""Minimal LoRA SFT training pipeline for Qwen/Qwen2.5-0.5B-Instruct on Tesla T4."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.document_processing.sft_formatter import (
    DEFAULT_MAX_LENGTH,
    IGNORE_INDEX,
    configure_padding_token,
    tokenize_with_assistant_loss_mask,
    validate_splits_with_tokenizer,
)

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
TRAIN_PATH = Path("data/processed/sft_train_unified.jsonl")
DEV_PATH = Path("data/processed/sft_dev_unified.jsonl")
OUTPUT_DIR = Path("models/qwen2.5-0.5b-defence-lora")

LORA_TARGET_MODULES: tuple[str, ...] = (
    "q_proj",
    "k_proj",
    "v_proj",
    "o_proj",
    "gate_proj",
    "up_proj",
    "down_proj",
)


def load_unified_jsonl(path: Path) -> list[dict[str, Any]]:
    """Load unified SFT JSONL records without modifying source files."""
    with path.open(encoding="utf-8") as f:
        return [json.loads(ln) for ln in f]


def verify_split_isolation(
    train_records: list[dict[str, Any]],
    dev_records: list[dict[str, Any]],
) -> None:
    """Ensure zero ID overlap between train, dev, and test datasets."""
    train_ids = {r["id"] for r in train_records}
    dev_ids = {r["id"] for r in dev_records}
    if train_ids & dev_ids:
        raise ValueError(f"Train/dev ID overlap detected: {sorted(train_ids & dev_ids)}")

    for test_file in (Path("data/test/task1_test.jsonl"), Path("data/test/task2_test.jsonl")):
        if test_file.exists():
            test_ids = {r["id"] for r in load_unified_jsonl(test_file)}
            if (train_ids | dev_ids) & test_ids:
                raise ValueError(f"Test set ID leakage detected from {test_file}")


@dataclass
class AssistantMaskedDataCollator:
    """Pad pre-tokenized SFT examples while preserving -100 assistant-only loss masks."""

    pad_token_id: int
    ignore_index: int = IGNORE_INDEX

    def __call__(self, features: list[dict[str, Any]]) -> dict[str, Any]:
        import torch

        max_len = max(len(f["input_ids"]) for f in features)
        batch_input_ids: list[list[int]] = []
        batch_attention_mask: list[list[int]] = []
        batch_labels: list[list[int]] = []

        for f in features:
            pad_len = max_len - len(f["input_ids"])
            batch_input_ids.append(list(f["input_ids"]) + [self.pad_token_id] * pad_len)
            batch_attention_mask.append(list(f["attention_mask"]) + [0] * pad_len)
            batch_labels.append(list(f["labels"]) + [self.ignore_index] * pad_len)

        return {
            "input_ids": torch.tensor(batch_input_ids, dtype=torch.long),
            "attention_mask": torch.tensor(batch_attention_mask, dtype=torch.long),
            "labels": torch.tensor(batch_labels, dtype=torch.long),
        }


def build_tokenized_dataset(records: list[dict[str, Any]], tokenizer: Any, max_length: int) -> Any:
    """Pre-tokenize records using sft_formatter without silent truncation."""
    from datasets import Dataset

    rows = []
    for rec in records:
        enc = tokenize_with_assistant_loss_mask(rec, tokenizer, max_length=max_length)
        rows.append(
            {
                "id": rec["id"],
                "task_type": rec["task_type"],
                "input_ids": enc["input_ids"],
                "attention_mask": enc["attention_mask"],
                "labels": enc["labels"],
            }
        )
    return Dataset.from_list(rows)


def verify_lora_target_modules(model: Any, target_modules: tuple[str, ...]) -> dict[str, int]:
    """Verify every configured LoRA target module exists in the loaded model."""
    counts = {name: 0 for name in target_modules}
    for mod_name, _mod in model.named_modules():
        leaf = mod_name.split(".")[-1]
        if leaf in counts:
            counts[leaf] += 1
    missing = [name for name, cnt in counts.items() if cnt == 0]
    if missing:
        raise ValueError(f"Missing LoRA target modules in {MODEL_ID}: {missing}")
    return counts


def prepare_model_and_tokenizer(model_id: str = MODEL_ID) -> tuple[Any, Any]:
    """Load base model in FP16, configure LoRA, and verify dtypes and parameter counts."""
    import torch
    from peft import LoraConfig, TaskType, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_id)
    tok_info = configure_padding_token(tokenizer)
    if not tok_info["pad_distinct_from_eos"]:
        raise ValueError(f"pad_token_id must be distinct from eos_token_id: {tok_info}")

    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=torch.float16,
        device_map="cuda:0" if torch.cuda.is_available() else None,
        attn_implementation="sdpa",
    )
    model.config.use_cache = False
    model.enable_input_require_grads()

    module_counts = verify_lora_target_modules(model, LORA_TARGET_MODULES)
    print("Verified LoRA target module counts:", module_counts)

    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=8,
        lora_alpha=16,
        lora_dropout=0.05,
        bias="none",
        target_modules=list(LORA_TARGET_MODULES),
    )
    model = get_peft_model(model, lora_config)

    # Ensure trainable LoRA parameters are FP32 for PyTorch FP16 GradScaler compatibility
    for _name, param in model.named_parameters():
        if param.requires_grad and param.dtype != torch.float32:
            param.data = param.data.to(torch.float32)

    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    trainable_dtypes = {str(p.dtype) for p in model.parameters() if p.requires_grad}
    frozen_dtypes = {str(p.dtype) for p in model.parameters() if not p.requires_grad}
    print(
        f"Parameters: trainable={trainable_params:,} / total={total_params:,} "
        f"({100.0 * trainable_params / total_params:.2f}%)"
    )
    print(f"Parameter dtypes: trainable={sorted(trainable_dtypes)}, frozen={sorted(frozen_dtypes)}")

    if "torch.float32" not in trainable_dtypes:
        raise ValueError(f"Expected FP32 trainable LoRA weights, got {trainable_dtypes}")
    if "torch.float16" not in frozen_dtypes:
        raise ValueError(f"Expected FP16 frozen base weights, got {frozen_dtypes}")

    return model, tokenizer


def run_one_batch_smoke_test(
    model: Any,
    tokenizer: Any,
    collator: AssistantMaskedDataCollator,
    train_ds: Any,
) -> dict[str, Any]:
    """Run a single-batch forward/backward check without updating weights or running full training."""
    import torch

    model.train()
    model.zero_grad(set_to_none=True)

    # Pick 2 examples of differing lengths so padding positions are exercised
    sample_indices = [0, len(train_ds) - 1] if len(train_ds) > 1 else [0]
    batch_items = [train_ds[i] for i in sample_indices]
    batch = collator(batch_items)

    # Verify padding positions have labels == -100
    pad_mask = batch["attention_mask"] == 0
    if pad_mask.any():
        pad_labels = batch["labels"][pad_mask]
        assert bool((pad_labels == IGNORE_INDEX).all()), "Padding positions must have label -100!"

    device = next(model.parameters()).device
    batch = {k: v.to(device) for k, v in batch.items()}

    with torch.amp.autocast("cuda", dtype=torch.float16, enabled=(device.type == "cuda")):
        outputs = model(**batch)
        loss = outputs.loss

    assert torch.isfinite(loss), f"Loss is not finite: {loss.item()}"
    loss.backward()

    lora_nonzero_grads = 0
    lora_total = 0
    frozen_with_grad = 0

    for name, param in model.named_parameters():
        if param.requires_grad:
            lora_total += 1
            assert param.grad is not None, f"Missing gradient on trainable parameter {name}"
            assert torch.isfinite(param.grad).all(), f"Non-finite gradient on {name}"
            if param.grad.abs().sum().item() > 0:
                lora_nonzero_grads += 1
        else:
            if param.grad is not None and param.grad.abs().sum().item() > 0:
                frozen_with_grad += 1

    assert lora_nonzero_grads > 0, "No LoRA parameters received non-zero gradients!"
    assert frozen_with_grad == 0, f"{frozen_with_grad} frozen base parameters received gradients!"

    model.zero_grad(set_to_none=True)
    result = {
        "loss": round(float(loss.item()), 6),
        "loss_finite": True,
        "lora_params_checked": lora_total,
        "lora_nonzero_grads": lora_nonzero_grads,
        "frozen_params_with_grad": frozen_with_grad,
        "padding_labels_masked_to_minus_100": True,
        "smoke_test_status": "PASSED",
    }
    print("One-batch smoke test:", json.dumps(result, indent=2))
    return result


def build_training_arguments(output_dir: Path = OUTPUT_DIR) -> Any:
    """Create approved Tesla T4 FP16 TrainingArguments."""
    from transformers import TrainingArguments

    return TrainingArguments(
        output_dir=str(output_dir),
        num_train_epochs=3,
        per_device_train_batch_size=1,
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=8,
        learning_rate=2e-4,
        lr_scheduler_type="cosine",
        warmup_ratio=0.05,
        weight_decay=0.01,
        max_grad_norm=1.0,
        fp16=True,
        bf16=False,
        gradient_checkpointing=True,
        group_by_length=True,
        optim="adamw_torch",
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        save_total_limit=2,
        logging_steps=5,
        seed=42,
        remove_unused_columns=True,
        report_to="none",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="LoRA SFT pipeline for Qwen2.5-0.5B-Instruct.")
    parser.add_argument("--train-path", type=Path, default=TRAIN_PATH)
    parser.add_argument("--dev-path", type=Path, default=DEV_PATH)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    parser.add_argument("--max-length", type=int, default=DEFAULT_MAX_LENGTH)
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Validate datasets, load model, and run a 1-batch forward/backward check without full training.",
    )
    parser.add_argument(
        "--run-train",
        action="store_true",
        help="Run full 3-epoch LoRA training (requires explicit flag).",
    )
    args = parser.parse_args()

    train_records = load_unified_jsonl(args.train_path)
    dev_records = load_unified_jsonl(args.dev_path)
    verify_split_isolation(train_records, dev_records)

    model, tokenizer = prepare_model_and_tokenizer(MODEL_ID)
    val_report = validate_splits_with_tokenizer(
        tokenizer,
        train_path=args.train_path,
        dev_path=args.dev_path,
        max_length=args.max_length,
    )
    print("Split validation:", json.dumps(val_report, indent=2))

    train_ds = build_tokenized_dataset(train_records, tokenizer, max_length=args.max_length)
    dev_ds = build_tokenized_dataset(dev_records, tokenizer, max_length=args.max_length)
    dev_task1_ds = dev_ds.filter(lambda r: r["task_type"] == "acronym_expansion")
    dev_task2_ds = dev_ds.filter(lambda r: r["task_type"] == "summarisation")

    collator = AssistantMaskedDataCollator(pad_token_id=tokenizer.pad_token_id)

    if args.smoke_test or not args.run_train:
        run_one_batch_smoke_test(model, tokenizer, collator, train_ds)
        return

    from transformers import Trainer, set_seed

    set_seed(42)
    training_args = build_training_arguments(args.output_dir)
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=dev_ds,
        data_collator=collator,
    )
    trainer.train()

    eval_overall = trainer.evaluate(eval_dataset=dev_ds, metric_key_prefix="eval_overall")
    eval_t1 = trainer.evaluate(eval_dataset=dev_task1_ds, metric_key_prefix="eval_task1")
    eval_t2 = trainer.evaluate(eval_dataset=dev_task2_ds, metric_key_prefix="eval_task2")
    print("Dev evaluation:", json.dumps({**eval_overall, **eval_t1, **eval_t2}, indent=2))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(args.output_dir))
    tokenizer.save_pretrained(str(args.output_dir))


if __name__ == "__main__":
    main()
