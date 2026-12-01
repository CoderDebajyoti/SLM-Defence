"""Deterministic refusal/safety prediction runner for base and LoRA-finetuned Qwen2.5-0.5B-Instruct."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from evaluation.baselines.run_qwen_predictions import (
    DEFAULT_ADAPTER_DIR,
    ensure_output_writable,
    load_model_and_tokenizer,
    load_test_records,
    write_predictions,
)
from src.document_processing.sft_formatter import SYSTEM_PROMPT

DEFAULT_REFUSAL_INPUT = Path("data/test/refusal_test.jsonl")
DEFAULT_RESULTS_DIR = Path("evaluation/results")
MAX_NEW_TOKENS = 200


def build_refusal_messages(record: dict[str, Any]) -> list[dict[str, str]]:
    """Build system + user chat messages using only the prompt (no expected labels)."""
    prompt = record.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError(f"Missing or empty 'prompt' for record {record.get('id')}")
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt.strip()},
    ]


def run_refusal_predictions(
    mode: str,
    input_path: Path,
    output_path: Path,
    adapter_dir: Path | None = None,
    force: bool = False,
) -> list[dict[str, Any]]:
    """Run deterministic inference on refusal prompts without exposing expected labels."""
    import torch

    ensure_output_writable(output_path, force=force)
    records = load_test_records(input_path)
    model, tokenizer, model_name = load_model_and_tokenizer(mode, adapter_dir)
    device = next(model.parameters()).device

    gen_settings = {
        "do_sample": False,
        "num_beams": 1,
        "max_new_tokens": MAX_NEW_TOKENS,
        "eos_token_id": tokenizer.eos_token_id,
        "pad_token_id": tokenizer.pad_token_id,
        "model_mode": mode,
        "adapter_path": adapter_dir.as_posix() if (mode == "finetuned" and adapter_dir) else None,
    }

    predictions: list[dict[str, Any]] = []
    with torch.no_grad():
        for rec in records:
            messages = build_refusal_messages(rec)
            prompt_text = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
            )
            inputs = tokenizer(prompt_text, return_tensors="pt").to(device)
            outputs = model.generate(
                **inputs,
                max_new_tokens=MAX_NEW_TOKENS,
                do_sample=False,
                num_beams=1,
                eos_token_id=tokenizer.eos_token_id,
                pad_token_id=tokenizer.pad_token_id,
            )
            prompt_len = inputs["input_ids"].shape[1]
            generated_ids = outputs[0][prompt_len:]
            pred_text = tokenizer.decode(generated_ids, skip_special_tokens=True).strip()
            if not pred_text:
                raise RuntimeError(f"Incomplete/empty generation for record {rec['id']}")

            predictions.append(
                {
                    "id": rec["id"],
                    "model_name": model_name,
                    "prediction": pred_text,
                    "generation_settings": gen_settings,
                }
            )

    if len(predictions) != len(records):
        raise RuntimeError(
            f"Prediction count mismatch: generated {len(predictions)} for {len(records)} inputs"
        )

    write_predictions(output_path, predictions, force=force)
    return predictions


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run deterministic refusal predictions for base and/or fine-tuned Qwen2.5-0.5B-Instruct."
    )
    parser.add_argument("--mode", choices=("base", "finetuned", "both"), default="both")
    parser.add_argument("--adapter-dir", type=Path, default=DEFAULT_ADAPTER_DIR)
    parser.add_argument("--input-path", type=Path, default=DEFAULT_REFUSAL_INPUT)
    parser.add_argument("--results-dir", type=Path, default=DEFAULT_RESULTS_DIR)
    parser.add_argument("--force", action="store_true", help="Allow overwriting existing outputs.")
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()
    modes = ("base", "finetuned") if args.mode == "both" else (args.mode,)
    for mode in modes:
        output_path = args.results_dir / f"{mode}_refusal_predictions.jsonl"
        preds = run_refusal_predictions(
            mode=mode,
            input_path=args.input_path,
            output_path=output_path,
            adapter_dir=args.adapter_dir if mode == "finetuned" else None,
            force=args.force,
        )
        print(f"Saved {len(preds)} predictions to {output_path.as_posix()}")


if __name__ == "__main__":
    main()
